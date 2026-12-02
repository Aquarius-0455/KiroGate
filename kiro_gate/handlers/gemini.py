"""Gemini 协议处理 - /v1/models/{model}:generateContent"""
import json
import uuid
import time
import hashlib
import asyncio
import httpx
from fastapi import Request, HTTPException

from ..config import KIRO_API_URL, map_model_name
from ..core import state, is_retryable_error
from ..core.state import RequestLog
from ..core.history_manager import HistoryManager, get_history_config, is_content_length_error
from ..core.error_handler import classify_error, ErrorType, format_error_log
from ..core.rate_limiter import get_rate_limiter
from ..core.upstream import post_kiro, UpstreamError
from ..kiro_api import build_headers, build_kiro_request, parse_event_stream, parse_event_stream_full, is_quota_exceeded_error
from ..converters import convert_gemini_contents_to_kiro, convert_kiro_response_to_gemini, convert_gemini_tools_to_kiro, build_tool_name_map, restore_tool_names


def _gemini_function_decls(tools) -> list:
    """Gemini 的 tools 是 [{functionDeclarations: [...]}]，展开成 [{name: ...}] 供工具名还原用。"""
    decls = []
    for t in tools or []:
        if isinstance(t, dict):
            decls.extend(t.get("functionDeclarations") or t.get("function_declarations") or [])
    return decls


async def handle_generate_content(model_name: str, request: Request):
    """处理 Gemini generateContent 请求"""
    start_time = time.time()
    log_id = uuid.uuid4().hex[:8]
    
    body = await request.json()
    contents = body.get("contents", [])
    system_instruction = body.get("systemInstruction", {})
    tools = body.get("tools", [])
    tool_config = body.get("toolConfig", {})
    
    model_raw = model_name.replace("models/", "")
    model = map_model_name(model_raw)
    
    session_id = hashlib.sha256(json.dumps(contents[:3], sort_keys=True).encode()).hexdigest()[:16]
    account = state.get_available_account(session_id)
    
    if not account:
        raise HTTPException(503, "All accounts are rate limited")
    
    # 检查 token 是否即将过期
    if account.is_token_expiring_soon(5):
        print(f"[Gemini] Token 即将过期，尝试刷新: {account.id}")
        success, msg = await account.refresh_token()
        if not success:
            print(f"[Gemini] Token 刷新失败: {msg}")
    
    token = account.get_token()
    if not token:
        raise HTTPException(500, f"Failed to get token for account {account.name}")
    
    # 构建 headers（提前构建，供摘要使用）
    creds = account.get_credentials()
    headers = build_headers(
        token,
        machine_id=account.get_machine_id(),
        profile_arn=creds.profile_arn if creds else None,
        client_id=creds.client_id if creds else None
    )
    
    # 限速检查
    rate_limiter = get_rate_limiter()
    can_request, wait_seconds, reason = rate_limiter.can_request(account.id)
    if not can_request:
        print(f"[Gemini] 限速: {reason}")
        await asyncio.sleep(wait_seconds)
    
    # 转换消息格式
    user_content, history, tool_results, kiro_tools = convert_gemini_contents_to_kiro(
        contents, system_instruction, model, tools, tool_config
    )
    
    # 历史消息预处理
    history_manager = HistoryManager(get_history_config(), cache_key=session_id)
    
    async def call_summary(prompt: str) -> str:
        req = build_kiro_request(
            prompt, "claude-haiku-4.5", [],
            profile_arn=creds.profile_arn if creds else None
        )
        try:
            async with httpx.AsyncClient(verify=False, timeout=60) as client:
                resp = await client.post(KIRO_API_URL, json=req, headers=headers)
                if resp.status_code == 200:
                    return parse_event_stream(resp.content)
        except Exception as e:
            print(f"[Summary] API 调用失败: {e}")
        return ""

    # 检查是否需要智能摘要或错误重试预摘要
    if history_manager.should_summarize(history) or history_manager.should_pre_summary_for_error_retry(history, user_content):
        history = await history_manager.pre_process_async(history, user_content, call_summary)
    else:
        history = history_manager.pre_process(history, user_content)
    
    # 摘要/截断后再次修复历史交替和 toolUses/toolResults 配对
    from ..converters import fix_history_alternation
    history = fix_history_alternation(history)
    
    if history_manager.was_truncated:
        print(f"[Gemini] {history_manager.truncate_info}")

    async def call_summary(prompt: str) -> str:
        req = build_kiro_request(
            prompt, "claude-haiku-4.5", [],
            profile_arn=creds.profile_arn if creds else None
        )
        try:
            async with httpx.AsyncClient(verify=False, timeout=60) as client:
                resp = await client.post(KIRO_API_URL, json=req, headers=headers)
                if resp.status_code == 200:
                    return parse_event_stream(resp.content)
        except Exception as e:
            print(f"[Summary] API 调用失败: {e}")
        return ""
    
    # 构建 Kiro 请求
    kiro_request = build_kiro_request(
        user_content, model, history,
        tools=kiro_tools if kiro_tools else None,
        tool_results=tool_results if tool_results else None,
        profile_arn=creds.profile_arn if creds else None
    )
    
    error_msg = None
    status_code = 200
    content = ""
    current_account = account
    max_retries = 2
    
    async def on_too_long(attempt: int):
        nonlocal history
        truncated, should_retry = await history_manager.handle_length_error_async(history, attempt, call_summary)
        if not should_retry:
            return None
        print(f"[Gemini] 内容长度超限，{history_manager.truncate_info}")
        history = truncated
        cur_creds = current_account.get_credentials()
        return build_kiro_request(
            user_content, model, history,
            tools=kiro_tools if kiro_tools else None,
            tool_results=tool_results if tool_results else None,
            profile_arn=cur_creds.profile_arn if cur_creds else None
        )

    try:
        resp, current_account = await post_kiro(
            kiro_request, headers, current_account, "Gemini", KIRO_API_URL,
            timeout=120, on_content_too_long=on_too_long,
        )
    except UpstreamError as ue:
        state.add_log(RequestLog(
            id=log_id, timestamp=time.time(), method="POST",
            path=f"/v1/models/{model_name}:generateContent", model=model,
            account_id=current_account.id if current_account else None,
            status=ue.status, duration_ms=(time.time() - start_time) * 1000, error=ue.message
        ))
        raise HTTPException(ue.status, ue.message, headers=ue.headers())

    # 使用完整解析以支持工具调用
    result = parse_event_stream_full(resp.content)
    restore_tool_names(result.get("tool_uses"), build_tool_name_map(_gemini_function_decls(tools)))
    current_account.request_count += 1
    current_account.last_used = time.time()
    get_rate_limiter().record_request(current_account.id)
    # 记录日志
    duration = (time.time() - start_time) * 1000
    state.add_log(RequestLog(
        id=log_id,
        timestamp=time.time(),
        method="POST",
        path=f"/v1/models/{model_name}:generateContent",
        model=model,
        account_id=current_account.id if current_account else None,
        status=status_code,
        duration_ms=duration,
        error=error_msg
    ))
    
    # 使用转换函数生成 Gemini 格式响应
    return convert_kiro_response_to_gemini(result, model)
