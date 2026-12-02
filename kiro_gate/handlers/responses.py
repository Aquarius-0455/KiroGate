"""OpenAI Responses API 处理 - /v1/responses

Codex CLI 使用的 API 端点，深度适配 Codex 源码
"""
import json
import uuid
import time
import asyncio
import httpx
from fastapi import Request, HTTPException
from fastapi.responses import StreamingResponse

from ..config import KIRO_API_URL, map_model_name
from ..core import state, is_retryable_error, stats_manager
from ..core.state import RequestLog
from ..core.history_manager import HistoryManager, get_history_config
from ..core.error_handler import classify_error, ErrorType, format_error_log
from ..core.rate_limiter import get_rate_limiter
from ..core.upstream import KiroRetry, UpstreamError, post_kiro
from ..converters import shorten_tool_name, build_tool_name_map, restore_tool_names
from ..stream_utils import EventStreamDecoder, text_from_event, estimate_responses_input_tokens, estimate_output_tokens
from ..kiro_api import build_headers, build_kiro_request, parse_event_stream, parse_event_stream_full, is_quota_exceeded_error


def _convert_responses_input_to_kiro(input_data, instructions: str = None):
    """将 Responses API 的 input 转换为 Kiro 格式
    
    Codex 发送的 input 格式:
    - message (role=user): 用户消息
    - message (role=assistant): 助手回复
    - function_call: 工具调用
    - function_call_output: 工具调用结果
    
    Kiro API 期望的格式:
    - history: [userInputMessage, assistantResponseMessage, ...] 交替
    - 当 assistant 有 toolUses 时，下一条 userInputMessage 必须包含对应的 toolResults
    - 当前请求的 userInputMessage 只包含最新一轮的 toolResults
    """
    history = []
    user_content = ""
    tool_results = []
    model_id = "claude-sonnet-4.5"
    first_user_msg_added = False
    pending_images = []
    
    if isinstance(input_data, str):
        if instructions:
            return f"{instructions}\n\n{input_data}", history, tool_results, None
        return input_data, history, tool_results, None
    
    if not isinstance(input_data, list):
        return user_content, history, tool_results, None
    
    # 线性处理消息，跟踪状态
    pending_user_texts = []
    pending_tool_uses = []
    pending_tool_outputs = []
    last_was_assistant_with_tools = False
    
    for i, item in enumerate(input_data):
        item_type = item.get("type", "")
        is_last = (i == len(input_data) - 1)
        
        if item_type == "message":
            role = item.get("role", "user")
            content_list = item.get("content", [])
            
            # 提取文本和图片
            text_parts = []
            images = []
            for c in content_list:
                if isinstance(c, str):
                    text_parts.append(c)
                elif isinstance(c, dict):
                    c_type = c.get("type", "")
                    if c_type in ("input_text", "output_text", "text"):
                        text_parts.append(c.get("text", ""))
                    elif c_type == "input_image":
                        image_url = c.get("image_url", "")
                        if image_url.startswith("data:"):
                            import re
                            match = re.match(r'data:image/(\w+);base64,(.+)', image_url)
                            if match:
                                images.append({
                                    "format": match.group(1),
                                    "source": {"bytes": match.group(2)}
                                })
            
            text = "\n".join(text_parts) if text_parts else ""
            
            if role == "user":
                if images:
                    pending_images.extend(images)
                pending_user_texts.append(text)
            
            elif role == "assistant":
                # 遇到 assistant 消息，先处理之前的 user 消息
                if pending_user_texts:
                    combined_user = "\n\n".join(pending_user_texts)
                    if not first_user_msg_added and instructions:
                        combined_user = f"{instructions}\n\n{combined_user}"
                        first_user_msg_added = True
                    
                    user_msg = {
                        "userInputMessage": {
                            "content": combined_user,
                            "modelId": model_id,
                            "origin": "AI_EDITOR"
                        }
                    }
                    # 如果上一个 assistant 有工具调用，这个 user 消息需要带 toolResults
                    if pending_tool_outputs:
                        user_msg["userInputMessage"]["userInputMessageContext"] = {
                            "toolResults": pending_tool_outputs
                        }
                        pending_tool_outputs = []
                    
                    history.append(user_msg)
                    pending_user_texts = []
                elif pending_tool_outputs:
                    # 没有 user 消息，但有工具结果，创建一个带 toolResults 的 user 消息
                    user_msg = {
                        "userInputMessage": {
                            "content": "Tool execution completed.",
                            "modelId": model_id,
                            "origin": "AI_EDITOR",
                            "userInputMessageContext": {
                                "toolResults": pending_tool_outputs
                            }
                        }
                    }
                    history.append(user_msg)
                    pending_tool_outputs = []
                
                # 添加 assistant 消息
                assistant_msg = {
                    "assistantResponseMessage": {
                        "content": text or "I understand."
                    }
                }
                if pending_tool_uses:
                    assistant_msg["assistantResponseMessage"]["toolUses"] = pending_tool_uses
                    pending_tool_uses = []
                    last_was_assistant_with_tools = True
                else:
                    # 没有 toolUses 时不添加这个字段
                    last_was_assistant_with_tools = False
                
                history.append(assistant_msg)
        
        elif item_type == "function_call":
            try:
                args = json.loads(item.get("arguments", "{}")) if isinstance(item.get("arguments"), str) else item.get("arguments", {})
            except:
                args = {}
            
            tool_use = {
                "toolUseId": item.get("call_id", ""),
                "name": shorten_tool_name(item.get("name", "")),
                "input": args
            }
            
            # 如果上一条是 assistant 消息，添加 toolUses
            if history and "assistantResponseMessage" in history[-1]:
                if "toolUses" not in history[-1]["assistantResponseMessage"]:
                    history[-1]["assistantResponseMessage"]["toolUses"] = []
                history[-1]["assistantResponseMessage"]["toolUses"].append(tool_use)
                last_was_assistant_with_tools = True
            else:
                pending_tool_uses.append(tool_use)
        
        elif item_type == "function_call_output":
            call_id = item.get("call_id", "")
            output = item.get("output", {})
            
            # 跳过没有 call_id 的 tool output
            if not call_id:
                print(f"[Responses] Warning: function_call_output without call_id, skipping")
                continue
            
            if isinstance(output, str):
                output_str = output
                status = "success"
            elif isinstance(output, dict):
                output_str = output.get("content", json.dumps(output))
                status = "success" if output.get("success", True) is not False else "error"
            else:
                output_str = str(output)
                status = "success"
            
            pending_tool_outputs.append({
                "content": [{"text": output_str}],
                "status": status,
                "toolUseId": call_id
            })
    
    # 处理剩余的消息
    if pending_user_texts:
        user_content = "\n\n".join(pending_user_texts)
        if not first_user_msg_added and instructions:
            user_content = f"{instructions}\n\n{user_content}"
    elif pending_tool_outputs:
        user_content = "Please continue based on the tool results."
    
    if pending_tool_outputs:
        tool_results = pending_tool_outputs
    
    # 验证并修复 history 中的 toolUses/toolResults 配对
    # Kiro API 规则：当 assistant 有 toolUses 时，下一条 user 必须有对应的 toolResults
    for i in range(len(history) - 1):
        if "assistantResponseMessage" in history[i]:
            assistant = history[i]["assistantResponseMessage"]
            has_tool_uses = bool(assistant.get("toolUses"))
            
            if i + 1 < len(history) and "userInputMessage" in history[i + 1]:
                user = history[i + 1]["userInputMessage"]
                ctx = user.get("userInputMessageContext", {})
                has_tool_results = bool(ctx.get("toolResults"))
                
                # 确保配对一致
                if has_tool_uses and not has_tool_results:
                    # assistant 有 toolUses 但 user 没有 toolResults，清除 toolUses
                    print(f"[Responses] Warning: history[{i}] has toolUses but history[{i+1}] has no toolResults, removing toolUses")
                    assistant.pop("toolUses", None)
                elif not has_tool_uses and has_tool_results:
                    # assistant 没有 toolUses 但 user 有 toolResults，清除 toolResults
                    print(f"[Responses] Warning: history[{i}] has no toolUses but history[{i+1}] has toolResults, removing toolResults")
                    user.pop("userInputMessageContext", None)
    
    # 调试日志
    print(f"[Responses] Converted: history={len(history)}, tool_results={len(tool_results)}")
    for i, h in enumerate(history):
        if "userInputMessage" in h:
            has_tr = "toolResults" in h.get("userInputMessage", {}).get("userInputMessageContext", {})
            print(f"[Responses]   history[{i}]: userInputMessage, has_toolResults={has_tr}")
        elif "assistantResponseMessage" in h:
            arm = h.get("assistantResponseMessage", {})
            has_tu_field = "toolUses" in arm
            tu_count = len(arm.get("toolUses", []) or []) if has_tu_field else 0
            print(f"[Responses]   history[{i}]: assistantResponseMessage, has_toolUses_field={has_tu_field}, toolUses_count={tu_count}")
    
    images = pending_images if pending_images else None
    return user_content, history, tool_results, images


def _convert_tools_to_kiro(tools: list) -> list:
    """将 Responses API 的 tools 转换为 Kiro 格式
    
    Codex Responses API 工具格式:
    {
        "type": "function",
        "name": "...",
        "description": "...",
        "strict": true,
        "parameters": {...}
    }
    
    或特殊工具:
    {
        "type": "web_search",
        "external_web_access": true/false
    }
    {
        "type": "local_shell"
    }
    
    Kiro API 期望的格式:
    {
        "toolSpecification": {
            "name": "...",
            "description": "...",
            "inputSchema": {"json": {...}}
        }
    }
    或
    {
        "webSearchTool": {"type": "web_search"}
    }
    """
    if not tools:
        return None
    
    MAX_TOOLS = 50  # Kiro API 工具数量限制
    kiro_tools = []
    function_count = 0
    
    for tool in tools:
        tool_type = tool.get("type", "")
        
        # 特殊工具类型
        if tool_type == "web_search":
            # Kiro 支持 web_search
            kiro_tools.append({
                "webSearchTool": {
                    "type": "web_search"
                }
            })
            continue
        elif tool_type == "local_shell":
            # local_shell 是 OpenAI 原生工具，Kiro 不支持，跳过
            continue
        
        # 限制工具数量
        if function_count >= MAX_TOOLS:
            continue
        
        # Responses API 格式：字段直接在工具对象上
        # Chat Completions API 格式：字段嵌套在 function 里
        if tool_type == "function":
            # 检查是否是 Chat Completions 格式（有 function 嵌套）
            if "function" in tool:
                func = tool["function"]
                name = func.get("name", "")
                description = func.get("description", "")[:500]
                parameters = func.get("parameters", {"type": "object", "properties": {}})
            else:
                # Responses API 格式
                name = tool.get("name", "")
                description = tool.get("description", "")[:500]
                parameters = tool.get("parameters", {"type": "object", "properties": {}})
        elif tool_type == "custom":
            # 自定义工具格式
            name = tool.get("name", "")
            description = tool.get("description", "")[:500]
            # custom 工具可能有不同的 schema 格式
            fmt = tool.get("format", {})
            if fmt.get("type") == "json_schema":
                parameters = fmt.get("schema", {"type": "object", "properties": {}})
            else:
                parameters = {"type": "object", "properties": {}}
        else:
            name = tool.get("name", "")
            description = tool.get("description", "")[:500]
            parameters = tool.get("parameters", tool.get("input_schema", {"type": "object", "properties": {}}))
        
        if not name:
            continue
        
        function_count += 1
        
        # 转换为 Kiro 格式
        kiro_tools.append({
            "toolSpecification": {
                "name": shorten_tool_name(name),
                "description": description or f"Tool: {name}",
                "inputSchema": {
                    "json": parameters
                }
            }
        })
    
    return kiro_tools if kiro_tools else None


async def handle_responses(request: Request):
    """处理 /v1/responses 请求"""
    start_time = time.time()
    log_id = uuid.uuid4().hex[:12]
    
    body = await request.json()
    model = map_model_name(body.get("model", "gpt-4o"))
    input_data = body.get("input", "")
    instructions = body.get("instructions", "")
    stream = body.get("stream", True)
    tools = body.get("tools", [])
    
    if not input_data:
        raise HTTPException(400, "input required")
    
    import hashlib
    session_str = json.dumps(input_data[:3] if isinstance(input_data, list) else str(input_data)[:100], sort_keys=True, default=str)
    session_id = hashlib.sha256(session_str.encode()).hexdigest()[:16]
    account = state.get_available_account(session_id)
    
    if not account:
        raise HTTPException(503, "All accounts are rate limited or unavailable")
    
    if account.is_token_expiring_soon(5):
        await account.refresh_token()
    
    token = account.get_token()
    if not token:
        raise HTTPException(500, f"Failed to get token for account {account.name}")
    
    creds = account.get_credentials()
    headers = build_headers(
        token,
        machine_id=account.get_machine_id(),
        profile_arn=creds.profile_arn if creds else None,
        client_id=creds.client_id if creds else None
    )
    
    rate_limiter = get_rate_limiter()
    can_request, wait_seconds, _ = rate_limiter.can_request(account.id)
    if not can_request:
        await asyncio.sleep(wait_seconds)
    
    user_content, history, tool_results, images = _convert_responses_input_to_kiro(input_data, instructions)
    
    # 修复历史消息交替
    from ..converters import fix_history_alternation
    history = fix_history_alternation(history)
    
    history_manager = HistoryManager(get_history_config(), cache_key=session_id)
    
    # 对于 Responses API，强制启用自动截断（Codex CLI 的历史可能很长）
    from ..core.history_manager import TruncateStrategy
    if TruncateStrategy.AUTO_TRUNCATE not in history_manager.config.strategies:
        history_manager.config.strategies.append(TruncateStrategy.AUTO_TRUNCATE)
    
    # 创建摘要 API 调用函数
    async def api_caller(prompt: str) -> str:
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
            print(f"[Responses] Summary API 调用失败: {e}")
        return ""
    
    # 检查是否需要智能摘要或错误重试预摘要
    if history_manager.should_summarize(history) or history_manager.should_pre_summary_for_error_retry(history, user_content):
        history = await history_manager.pre_process_async(history, user_content, api_caller)
    else:
        history = history_manager.pre_process(history, user_content)
    
    # 摘要/截断后再次修复历史交替和 toolUses/toolResults 配对
    history = fix_history_alternation(history)
    
    if history_manager.was_truncated:
        print(f"[Responses] {history_manager.truncate_info}")
    
    kiro_tools = _convert_tools_to_kiro(tools)
    
    # 调试：打印 input 结构
    if isinstance(input_data, list):
        for i, item in enumerate(input_data):
            item_type = item.get("type", "?")
            role = item.get("role", "?")
            print(f"[Responses] input[{i}]: type={item_type}, role={role}")
        print(f"[Responses] history len: {len(history)}, tool_results len: {len(tool_results)}, images: {len(images) if images else 0}")
        print(f"[Responses] user_content len: {len(user_content)}")
    
    # 验证 tool_results 与 history 的一致性
    if tool_results and history:
        # 找到最后一个 assistant 消息
        last_assistant = None
        last_assistant_idx = -1
        for i, msg in enumerate(reversed(history)):
            if "assistantResponseMessage" in msg:
                last_assistant = msg["assistantResponseMessage"]
                last_assistant_idx = len(history) - 1 - i
                break
        
        if last_assistant:
            tool_use_ids = set()
            for tu in last_assistant.get("toolUses", []) or []:
                tu_id = tu.get("toolUseId")
                if tu_id:
                    tool_use_ids.add(tu_id)
            
            print(f"[Responses] Last assistant at idx={last_assistant_idx}, toolUse_ids={tool_use_ids}")
            print(f"[Responses] tool_results ids={[tr.get('toolUseId') for tr in tool_results]}")
            
            # 过滤 tool_results，只保留有对应 toolUse 的
            if tool_use_ids:
                filtered_results = [tr for tr in tool_results if tr.get("toolUseId") in tool_use_ids]
                if len(filtered_results) != len(tool_results):
                    print(f"[Responses] Filtered tool_results: {len(tool_results)} -> {len(filtered_results)}")
                    tool_results = filtered_results
            else:
                # 如果最后一个 assistant 没有 toolUses，清空 tool_results
                print(f"[Responses] Warning: Last assistant has no toolUses, clearing tool_results")
                tool_results = []
        else:
            print(f"[Responses] Warning: No assistant message in history, clearing tool_results")
            tool_results = []
    
    # 确保所有消息都有非空的 content
    for i, msg in enumerate(history):
        if "userInputMessage" in msg:
            uim = msg["userInputMessage"]
            if not uim.get("content"):
                uim["content"] = "Continue"
        elif "assistantResponseMessage" in msg:
            arm = msg["assistantResponseMessage"]
            if not arm.get("content"):
                arm["content"] = "I understand."
    
    kiro_request = build_kiro_request(
        user_content, model, history,
        tools=kiro_tools,
        images=images,
        tool_results=tool_results if tool_results else None,
        profile_arn=creds.profile_arn if creds else None
    )
    
    # 调试：打印完整的 Kiro 请求（使用深拷贝避免修改原始请求）
    if tool_results:
        import copy
        # 打印请求结构（不包括 tools，因为太长）
        debug_request = copy.deepcopy({
            "conversationState": {
                "history_len": len(kiro_request.get("conversationState", {}).get("history", [])),
                "currentMessage": kiro_request.get("conversationState", {}).get("currentMessage", {}),
            }
        })
        # 移除 tools 以便打印（只在 debug_request 中）
        if "userInputMessageContext" in debug_request["conversationState"]["currentMessage"].get("userInputMessage", {}):
            ctx = debug_request["conversationState"]["currentMessage"]["userInputMessage"]["userInputMessageContext"]
            if "tools" in ctx:
                ctx["tools_count"] = len(ctx["tools"])
                del ctx["tools"]
        print(f"[Responses] Kiro request structure: {json.dumps(debug_request, indent=2)}")
    
    tool_name_map = build_tool_name_map(tools)
    # 按客户端实际发送的内容估算，Codex 据此判断上下文占用和自动压缩
    input_tokens = estimate_responses_input_tokens(input_data, instructions, tools)

    async def on_too_long(attempt: int):
        nonlocal history
        truncated, should_retry = await history_manager.handle_length_error_async(history, attempt, api_caller)
        if not should_retry:
            return None
        print(f"[Responses] 内容长度超限，{history_manager.truncate_info}")
        history = truncated
        return build_kiro_request(
            user_content, model, history,
            tools=kiro_tools,
            images=images,
            tool_results=tool_results if tool_results else None,
            profile_arn=creds.profile_arn if creds else None
        )

    if stream:
        return await _handle_stream(kiro_request, headers, account, model, log_id, start_time, tool_name_map, on_too_long, input_tokens)

    # 非流式
    try:
        resp, used_account = await post_kiro(
            kiro_request, headers, account, "Responses", KIRO_API_URL,
            timeout=120, on_content_too_long=on_too_long,
        )
    except UpstreamError as ue:
        return _openai_error_response(ue)

    result = parse_event_stream_full(resp.content)
    restore_tool_names(result.get("tool_uses"), tool_name_map)
    used_account.request_count += 1
    used_account.last_used = time.time()
    get_rate_limiter().record_request(used_account.id)

    return _build_response(result, model, log_id, input_tokens)


def _openai_error_code(ue: UpstreamError) -> str:
    if ue.status == 429:
        return "rate_limit_exceeded"
    if "too long" in ue.message.lower() or "context_length" in ue.message.lower():
        return "context_length_exceeded"
    if ue.status == 402:
        return "insufficient_quota"
    if ue.status in (401, 403):
        return "authentication_error"
    return "server_error" if ue.status >= 500 else "invalid_request_error"


def _openai_error_response(ue: UpstreamError):
    """OpenAI 格式的错误响应，带真实状态码和 retry-after（Codex 据此退避重试）。"""
    from fastapi.responses import JSONResponse
    print(f"[Responses] 返回 HTTP {ue.status}: {ue.message[:200]}")
    return JSONResponse(
        status_code=ue.status,
        content={"error": {"message": ue.message, "type": ue.err_type, "code": _openai_error_code(ue)}},
        headers=ue.headers(),
    )


def _build_response(result: dict, model: str, response_id: str, input_tokens: int = 0) -> dict:
    """构建非流式响应"""
    text = "".join(result.get("content", []))
    output = []
    
    if text:
        output.append({
            "type": "message",
            "id": f"msg_{response_id}",
            "role": "assistant",
            "content": [{"type": "output_text", "text": text, "annotations": []}]
        })
    
    for tool_use in result.get("tool_uses", []):
        output.append({
            "type": "function_call",
            "id": tool_use.get("id", f"call_{uuid.uuid4().hex[:12]}"),
            "call_id": tool_use.get("id", f"call_{uuid.uuid4().hex[:12]}"),
            "name": tool_use.get("name", ""),
            "arguments": json.dumps(tool_use.get("input", {}))
        })
    
    return {
        "id": f"resp_{response_id}",
        "object": "response",
        "created_at": int(time.time()),
        "status": "completed",
        "model": model,
        "output": output,
        "usage": _usage(input_tokens, estimate_output_tokens(text, result.get("tool_uses")))
    }


async def _handle_stream(kiro_request, headers, account, model, log_id, start_time, tool_name_map=None, on_too_long=None, input_tokens=0):
    """流式处理 - Codex 期望的 SSE 格式"""
    
    # 保存完整请求用于调试
    import os
    debug_dir = "debug_requests"
    os.makedirs(debug_dir, exist_ok=True)
    debug_file = f"{debug_dir}/{log_id}_request.json"
    with open(debug_file, 'w', encoding='utf-8') as f:
        json.dump(kiro_request, f, indent=2, ensure_ascii=False)
    print(f"[Responses] Saved request to {debug_file}")
    
    async def generate():
        response_id = f"resp_{log_id}"
        item_id = f"msg_{log_id}"
        created_at = int(time.time())
        full_content = ""
        tool_uses = []
        error_occurred = False
        
        print(f"[Responses] Request: model={model}, log_id={log_id}")

        nonlocal kiro_request
        rt = KiroRetry(account, headers, "Responses", on_too_long)
        started = False  # 已向客户端输出后不能再重试

        while True:
            try:
                rt.tick()
                if rt.new_request is not None:
                    kiro_request, rt.new_request = rt.new_request, None
                async with httpx.AsyncClient(verify=False, timeout=300) as client:
                    async with client.stream("POST", KIRO_API_URL, json=kiro_request, headers=rt.headers) as response:
                        ct = response.headers.get("content-type")
                        if not rt.is_success(response.status_code, ct):
                            await rt.handle_failure(response.status_code, ct, await response.aread())
                            continue

                        started = True
                        # 1. response.created
                        yield _sse("response.created", {
                            "type": "response.created",
                            "response": {
                                "id": response_id,
                                "object": "response",
                                "created_at": created_at,
                                "status": "in_progress",
                                "model": model,
                                "output": []
                            }
                        })

                        # 2. response.output_item.added
                        yield _sse("response.output_item.added", {
                            "type": "response.output_item.added",
                            "output_index": 0,
                            "item": {
                                "id": item_id,
                                "type": "message",
                                "status": "in_progress",
                                "role": "assistant",
                                "content": []
                            }
                        })

                        # 3. 流式读取并发送 delta
                        full_response = b""
                        decoder = EventStreamDecoder()  # 帧可能跨 chunk，必须缓冲后再解析
                        async for chunk in response.aiter_bytes():
                            full_response += chunk
                            for event_type, payload in decoder.feed(chunk):
                                content = text_from_event(event_type, payload)
                                if content:
                                    full_content += content
                                    yield _sse("response.output_text.delta", {
                                        "type": "response.output_text.delta",
                                        "item_id": item_id,
                                        "output_index": 0,
                                        "content_index": 0,
                                        "delta": content
                                    })

                        # 解析完整响应获取工具调用
                        result = parse_event_stream_full(full_response)
                        tool_uses = restore_tool_names(result.get("tool_uses", []), tool_name_map or {})
                        final_text = "".join(result.get("content", []))
                        if final_text != full_content and final_text.startswith(full_content):
                            tail = final_text[len(full_content):]
                            print(f"[Responses] 增量输出缺少 {len(tail)} 字符，已补发")
                            yield _sse("response.output_text.delta", {
                                "type": "response.output_text.delta",
                                "item_id": item_id,
                                "output_index": 0,
                                "content_index": 0,
                                "delta": tail
                            })
                            full_content = final_text
                        elif final_text != full_content:
                            print(f"[Responses] 增量输出与完整解析不一致: streamed={len(full_content)} full={len(final_text)}")

                        rt.account.request_count += 1
                        rt.account.last_used = time.time()
                        get_rate_limiter().record_request(rt.account.id)
                        break

            except UpstreamError as ue:
                if not started:
                    yield ue
                    return
                yield _sse("response.failed", {
                    "type": "response.failed",
                    "response": {"id": response_id, "status": "failed",
                                 "error": {"code": _openai_error_code(ue), "message": ue.message[:200]}}
                })
                return
            except Exception as e:
                if not started:
                    try:
                        await rt.handle_exception(e)
                        continue
                    except UpstreamError as ue:
                        yield ue
                        return
                yield _sse("response.failed", {
                    "type": "response.failed",
                    "response": {"id": response_id, "status": "failed",
                                 "error": {"code": "internal_error", "message": str(e)[:200]}}
                })
                return

        # 4. response.output_item.done - 消息完成
        message_content = [{"type": "output_text", "text": full_content, "annotations": []}]
        yield _sse("response.output_item.done", {
            "type": "response.output_item.done",
            "output_index": 0,
            "item": {
                "id": item_id,
                "type": "message",
                "status": "completed",
                "role": "assistant",
                "content": message_content
            }
        })
        
        # 构建 output 列表
        output_items = [{
            "id": item_id,
            "type": "message",
            "status": "completed",
            "role": "assistant",
            "content": message_content
        }]
        
        # 5. 工具调用
        for i, tool_use in enumerate(tool_uses):
            tool_item_id = tool_use.get("id", f"call_{uuid.uuid4().hex[:12]}")
            tool_item = {
                "type": "function_call",
                "id": tool_item_id,
                "call_id": tool_item_id,
                "name": tool_use.get("name", ""),
                "arguments": json.dumps(tool_use.get("input", {}))
            }
            
            yield _sse("response.output_item.added", {
                "type": "response.output_item.added",
                "output_index": i + 1,
                "item": tool_item
            })
            
            yield _sse("response.output_item.done", {
                "type": "response.output_item.done",
                "output_index": i + 1,
                "item": tool_item
            })
            
            output_items.append(tool_item)
        
        # 6. response.completed - 必须发送!
        yield _sse("response.completed", {
            "type": "response.completed",
            "response": {
                "id": response_id,
                "object": "response",
                "created_at": created_at,
                "status": "completed",
                "model": model,
                "output": output_items,
                "usage": _usage(input_tokens, estimate_output_tokens(full_content, tool_uses))
            }
        })
    
    gen = generate()
    # 先在服务端完成重试；第一块就是失败时返回真实 HTTP 状态码
    try:
        first = await gen.__anext__()
    except StopAsyncIteration:
        return _openai_error_response(UpstreamError(502, "api_error", "Empty response from upstream", retry_after=1))
    if isinstance(first, UpstreamError):
        await gen.aclose()
        return _openai_error_response(first)

    async def body():
        yield first
        async for chunk in gen:
            yield chunk

    return StreamingResponse(body(), media_type="text/event-stream")


def _sse(event_type: str, data: dict) -> str:
    """生成 SSE 格式的事件"""
    return f"event: {event_type}\ndata: {json.dumps(data)}\n\n"


def _usage(input_tokens: int, output_tokens: int) -> dict:
    return {
        "input_tokens": input_tokens,
        "input_tokens_details": {"cached_tokens": 0},
        "output_tokens": output_tokens,
        "output_tokens_details": {"reasoning_tokens": 0},
        "total_tokens": input_tokens + output_tokens,
    }
