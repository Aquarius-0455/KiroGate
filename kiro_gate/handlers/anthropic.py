"""Anthropic 协议处理 - /v1/messages"""
import json
import uuid
import time
import asyncio
import httpx
from fastapi import Request, HTTPException
from fastapi.responses import StreamingResponse

from ..config import KIRO_API_URL, map_model_name
from ..core import state, RetryableRequest, is_retryable_error, is_rate_limit_error, calculate_backoff_delay, RATE_LIMIT_MAX_RETRIES, RATE_LIMIT_BASE_DELAY, RATE_LIMIT_MAX_DELAY, DEFAULT_MAX_RETRIES, stats_manager, flow_monitor, TokenUsage
from ..core.retry import DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY, classify_nonstream_200, is_eventstream_content_type
from ..core.state import RequestLog
from ..stream_utils import EventStreamDecoder, text_from_event, estimate_input_tokens, estimate_output_tokens
from ..core.history_manager import HistoryManager, get_history_config, is_content_length_error, TruncateStrategy
from ..core.error_handler import classify_error, ErrorType, format_error_log
from ..core.rate_limiter import get_rate_limiter
from ..credential import quota_manager
from ..kiro_api import build_headers, build_kiro_request, parse_event_stream_full, parse_event_stream, is_quota_exceeded_error
from ..converters import (
    generate_session_id,
    convert_anthropic_tools_to_kiro,
    convert_anthropic_messages_to_kiro,
    convert_kiro_response_to_anthropic,
    extract_images_from_content,
    build_tool_name_map,
    restore_tool_names,
)


def _handle_kiro_error(status_code: int, error_text: str, account):
    """处理 Kiro API 错误，返回 (http_status, error_type, error_message)"""
    error = classify_error(status_code, error_text)
    
    # 打印友好的错误日志
    print(format_error_log(error, account.id if account else None))
    
    # 账号封禁 - 禁用账号
    if error.should_disable_account and account:
        account.enabled = False
        from ..credential import CredentialStatus
        account.status = CredentialStatus.SUSPENDED
        print(f"[Account] 账号 {account.id} 已被禁用 (封禁)")
    
    # 配额超限 - 标记冷却
    elif error.type == ErrorType.RATE_LIMITED and account:
        account.mark_quota_exceeded(error.message[:100])
    
    # 映射错误类型
    error_type_map = {
        ErrorType.ACCOUNT_SUSPENDED: (403, "authentication_error"),
        ErrorType.RATE_LIMITED: (429, "rate_limit_error"),
        ErrorType.CONTENT_TOO_LONG: (400, "invalid_request_error"),
        ErrorType.AUTH_FAILED: (401, "authentication_error"),
        ErrorType.SERVICE_UNAVAILABLE: (503, "api_error"),
        ErrorType.MODEL_UNAVAILABLE: (503, "overloaded_error"),
        ErrorType.UNKNOWN: (500, "api_error"),
    }
    
    http_status, err_type = error_type_map.get(error.type, (500, "api_error"))
    if status_code == 402:
        # 402 不在 Claude Code 的重试列表里，原样返回，避免客户端无意义地重试 10 次
        http_status, err_type = 402, "permission_error"
    user_message = error.user_message
    if error.type == ErrorType.UNKNOWN:
        # 未知错误：保留上游 4xx 状态码（否则客户端会把坏请求当 5xx 反复重试），并带上原文方便排查
        if 400 <= status_code < 500:
            http_status, err_type = status_code, "invalid_request_error"
        snippet = (error_text or "").strip()[:300]
        if snippet:
            user_message = f"{user_message}: {snippet}"
    return http_status, err_type, user_message, error


async def handle_count_tokens(request: Request):
    '''Handle /v1/messages/count_tokens requests.'''
    body = await request.json()
    messages = body.get("messages", [])
    system = body.get("system", "")
    if not messages and not system:
        raise HTTPException(400, "messages required")
    return {"input_tokens": estimate_input_tokens(messages, system, body.get("tools"))}


async def _call_kiro_for_summary(prompt: str, account, headers: dict) -> str:
    """调用 Kiro API 生成摘要（内部使用）"""
    creds = account.get_credentials()
    kiro_request = build_kiro_request(
        prompt, "claude-haiku-4.5", [],
        profile_arn=creds.profile_arn if creds else None
    )  # 用快速模型生成摘要
    try:
        async with httpx.AsyncClient(verify=False, timeout=60) as client:
            resp = await client.post(KIRO_API_URL, json=kiro_request, headers=headers)
            if resp.status_code == 200:
                return parse_event_stream(resp.content)
    except Exception as e:
        print(f"[Summary] API 调用失败: {e}")
    return ""


async def handle_messages(request: Request):
    """处理 /v1/messages 请求"""
    start_time = time.time()
    log_id = uuid.uuid4().hex[:8]
    
    body = await request.json()
    model = map_model_name(body.get("model", "claude-sonnet-4.5"))
    messages = body.get("messages", [])
    system = body.get("system", "")
    stream = body.get("stream", False)
    tools = body.get("tools", [])
    
    # 调试：打印原始请求的关键信息
    print(f"[Anthropic] Request: model={body.get('model')} -> {model}, messages={len(messages)}, stream={stream}, tools={len(tools)}")
    
    if not messages:
        raise HTTPException(400, "messages required")
    
    session_id = generate_session_id(messages)
    account = state.get_available_account(session_id)
    
    if not account:
        raise HTTPException(503, "All accounts are rate limited or unavailable")
    
    # 创建 Flow 记录
    flow_id = flow_monitor.create_flow(
        protocol="anthropic",
        method="POST",
        path="/v1/messages",
        headers=dict(request.headers),
        body=body,
        account_id=account.id,
        account_name=account.name,
    )
    
    # 检查 token 是否即将过期，尝试刷新
    if account.is_token_expiring_soon(5):
        print(f"[Anthropic] Token 即将过期，尝试刷新: {account.id}")
        success, msg = await account.refresh_token()
        if not success:
            print(f"[Anthropic] Token 刷新失败: {msg}")
    
    token = account.get_token()
    if not token:
        flow_monitor.fail_flow(flow_id, "authentication_error", f"Failed to get token for account {account.name}")
        raise HTTPException(500, f"Failed to get token for account {account.name}")
    
    # 使用账号的动态 Machine ID（提前构建，供摘要使用）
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
        print(f"[Anthropic] 限速: {reason}")
        await asyncio.sleep(wait_seconds)
    
    # 转换消息格式
    user_content, history, tool_results = convert_anthropic_messages_to_kiro(messages, system)
    
    # 历史消息预处理
    history_manager = HistoryManager(get_history_config(), cache_key=session_id)
    
    # 检查是否需要智能摘要或错误重试预摘要
    async def api_caller(prompt: str) -> str:
        return await _call_kiro_for_summary(prompt, account, headers)
    if history_manager.should_summarize(history) or history_manager.should_pre_summary_for_error_retry(history, user_content):
        history = await history_manager.pre_process_async(history, user_content, api_caller)
    else:
        history = history_manager.pre_process(history, user_content)
    
    # 摘要/截断后再次修复历史交替和 toolUses/toolResults 配对
    from ..converters import fix_history_alternation
    history = fix_history_alternation(history)
    
    if history_manager.was_truncated:
        print(f"[Anthropic] {history_manager.truncate_info}")
    
    # 提取最后一条消息中的图片
    images = []
    if messages:
        last_msg = messages[-1]
        if last_msg.get("role") == "user":
            _, images = extract_images_from_content(last_msg.get("content", ""))
    
    # 构建 Kiro 请求
    kiro_tools = convert_anthropic_tools_to_kiro(tools) if tools else None
    tool_name_map = build_tool_name_map(tools)  # long tool names: short -> original
    # 按客户端实际发送的内容估算（messages + system + tools），Claude Code 据此判断何时自动压缩
    input_tokens = estimate_input_tokens(messages, system, tools)
    kiro_request = build_kiro_request(
        user_content, model, history, kiro_tools, images, tool_results,
        profile_arn=creds.profile_arn if creds else None
    )
    
    if stream:
        return await _handle_stream(kiro_request, headers, account, model, log_id, start_time, session_id, flow_id, history, user_content, kiro_tools, images, tool_results, history_manager, tool_name_map, input_tokens)
    else:
        return await _handle_non_stream(kiro_request, headers, account, model, log_id, start_time, session_id, flow_id, history, user_content, kiro_tools, images, tool_results, history_manager, tool_name_map, input_tokens)


class _UpstreamFailure:
    """流式请求在输出任何内容前失败。由外层转换成真实的 HTTP 错误响应。"""
    def __init__(self, status: int, err_type: str, message: str, retry_after: int = None):
        self.status = status
        self.err_type = err_type
        self.message = message
        self.retry_after = retry_after


def _stream_fail(started: bool, status: int, err_type: str, message: str, retry_after: int = None):
    """已开始输出：只能发 SSE error 事件；未开始：返回 _UpstreamFailure 让外层回真实状态码。"""
    if started:
        return f'data: {json.dumps({"type": "error", "error": {"type": err_type, "message": message}})}\n\n'
    return _UpstreamFailure(status, err_type, message, retry_after)


def _anthropic_error_response(status: int, err_type: str, message: str, retry_after: int = None):
    """Anthropic 格式的错误响应。真实状态码 + retry-after 让 Claude Code 正确退避/压缩。"""
    from fastapi.responses import JSONResponse
    resp_headers = {}
    if retry_after is not None:
        resp_headers["retry-after"] = str(retry_after)
    if status in (429, 500, 502, 503, 504, 529):
        resp_headers["x-should-retry"] = "true"
    return JSONResponse(
        status_code=status,
        content={"type": "error", "error": {"type": err_type, "message": message}},
        headers=resp_headers,
    )


def _prompt_too_long_message(history_manager, history, user_content) -> str:
    """Claude Code 识别 'prompt is too long' 后会自动压缩对话，所以必须用这个格式。"""
    try:
        _, _, total_chars = history_manager.estimate_request_chars(history, user_content)
        est_tokens = max(int(total_chars / 3), 200001)
    except Exception:
        est_tokens = 200001
    return f"prompt is too long: {est_tokens} tokens > 200000 maximum"


async def _handle_stream(kiro_request, headers, account, model, log_id, start_time, session_id=None, flow_id=None, history=None, user_content="", kiro_tools=None, images=None, tool_results=None, history_manager=None, tool_name_map=None, input_tokens=0):
    """Handle streaming responses with auto-retry on quota exceeded and network errors."""
    gen = _stream_generator(kiro_request, headers, account, model, log_id, start_time, session_id, flow_id, history, user_content, kiro_tools, images, tool_results, history_manager, tool_name_map, input_tokens)

    # 先在服务端完成所有重试，拿到第一块输出再决定返回什么：
    # - 第一块就是失败：返回真实 HTTP 状态码（Claude Code 才能正确退避/自动压缩）
    # - 否则：正常流式返回
    try:
        first = await gen.__anext__()
    except StopAsyncIteration:
        return _anthropic_error_response(502, "api_error", "Empty response from upstream", retry_after=1)

    if isinstance(first, _UpstreamFailure):
        await gen.aclose()
        print(f"[Stream] 返回 HTTP {first.status} {first.err_type}: {first.message[:200]}")
        return _anthropic_error_response(first.status, first.err_type, first.message, first.retry_after)

    async def body():
        yield first
        async for chunk in gen:
            if isinstance(chunk, _UpstreamFailure):
                yield _stream_fail(True, chunk.status, chunk.err_type, chunk.message)
                return
            yield chunk

    return StreamingResponse(body(), media_type="text/event-stream")


async def _stream_generator(kiro_request, headers, account, model, log_id, start_time, session_id=None, flow_id=None, history=None, user_content="", kiro_tools=None, images=None, tool_results=None, history_manager=None, tool_name_map=None, input_tokens=0):
    """真正的流式处理。输出前失败时 yield _UpstreamFailure。"""
    if True:
        current_account = account
        retry_count = 0
        rate_limit_retries = 0
        max_retries = DEFAULT_MAX_RETRIES
        started = False  # 已向客户端输出内容后，不能再重试（否则会重复 message_start）
        auth_refreshed = False
        tried_accounts = {account.id}
        full_content = ""
        
        while retry_count <= max_retries:
            try:
                async with httpx.AsyncClient(verify=False, timeout=300) as client:
                    async with client.stream("POST", KIRO_API_URL, json=kiro_request, headers=headers) as response:
                        
                        # 处理配额超限
                        if response.status_code == 429 or is_quota_exceeded_error(response.status_code, ""):
                            # 尝试切换账号（参考 CCR：每个账号只试一次，切换不占用重试次数）
                            next_account = state.get_next_available_account(current_account.id, tried_accounts)
                            if next_account:
                                current_account.mark_quota_exceeded("Rate limited (stream)")
                                print(f"[Stream] 配额超限，切换账号: {current_account.id} -> {next_account.id}")
                                current_account = next_account
                                tried_accounts.add(next_account.id)
                                token = current_account.get_token()
                                headers["Authorization"] = f"Bearer {token}"
                                continue
                            
                            # 没有其他可用账号：指数退避后重试当前账号
                            if rate_limit_retries < RATE_LIMIT_MAX_RETRIES:
                                delay = calculate_backoff_delay(rate_limit_retries, RATE_LIMIT_BASE_DELAY, RATE_LIMIT_MAX_DELAY)
                                rate_limit_retries += 1
                                print(f"[Stream] 429 限流，{delay:.1f}s 后重试 {rate_limit_retries}/{RATE_LIMIT_MAX_RETRIES}")
                                await asyncio.sleep(delay)
                                continue
                            
                            current_account.mark_quota_exceeded("Rate limited (stream)")
                            if flow_id:
                                flow_monitor.fail_flow(flow_id, "rate_limit_error", "All accounts rate limited", 429)
                            yield _stream_fail(started, 429, "rate_limit_error", "All accounts rate limited", retry_after=10)
                            return

                        # 403：多数是 token 过期，刷新后重试一次（封禁则走下面的账号切换）
                        if response.status_code == 403 and not auth_refreshed:
                            auth_refreshed = True
                            body_403 = (await response.aread()).decode("utf-8", errors="ignore")
                            if "suspended" not in body_403.lower():
                                ok, msg = await current_account.refresh_token()
                                if ok:
                                    print(f"[Stream] 403，token 已刷新，重试: {current_account.id}")
                                    headers["Authorization"] = f"Bearer {current_account.get_token()}"
                                    continue
                                print(f"[Stream] 403，token 刷新失败: {msg}")

                        # 状态码 200 但返回 JSON 异常（如 ThrottlingException）：不能当事件流解析
                        if response.status_code == 200 and not is_eventstream_content_type(response.headers.get("content-type")):
                            exc_info = classify_nonstream_200(response.headers.get("content-type"), await response.aread())
                            if exc_info:
                                exc_name, exc_retryable, exc_message = exc_info
                                print(f"[Stream] 200 但返回异常 {exc_name}: {exc_message[:200]}")
                                if exc_retryable:
                                    next_account = state.get_next_available_account(current_account.id, tried_accounts)
                                    if next_account:
                                        current_account = next_account
                                        tried_accounts.add(next_account.id)
                                        headers["Authorization"] = f"Bearer {current_account.get_token()}"
                                        continue
                                    if rate_limit_retries < RATE_LIMIT_MAX_RETRIES:
                                        delay = calculate_backoff_delay(rate_limit_retries, RATE_LIMIT_BASE_DELAY, RATE_LIMIT_MAX_DELAY)
                                        rate_limit_retries += 1
                                        await asyncio.sleep(delay)
                                        continue
                                if flow_id:
                                    flow_monitor.fail_flow(flow_id, "api_error", f"{exc_name}: {exc_message}", 502)
                                yield _stream_fail(started, 529 if exc_retryable else 502, "overloaded_error" if exc_retryable else "api_error", f"{exc_name}: {exc_message}", retry_after=10 if exc_retryable else None)
                                return

                        # 处理可重试的服务端错误
                        if is_retryable_error(response.status_code):
                            if retry_count < max_retries:
                                print(f"[Stream] 服务端错误 {response.status_code}，重试 {retry_count + 1}/{max_retries}")
                                retry_count += 1
                                await asyncio.sleep(calculate_backoff_delay(retry_count - 1, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY))
                                continue
                            if flow_id:
                                flow_monitor.fail_flow(flow_id, "api_error", "Server error after retries", response.status_code)
                            yield _stream_fail(started, response.status_code if response.status_code >= 500 else 503, "api_error", "Server error after retries", retry_after=3)
                            return

                        if response.status_code != 200:
                            error_text = await response.aread()
                            error_str = error_text.decode()
                            print(f"=== Kiro API Error ===")
                            print(f"Status: {response.status_code}")
                            print(f"Response: {error_str[:500]}")
                            print(f"Request model: {model}")
                            print(f"History len: {len(history) if history else 0}")
                            print(f"Tool results: {len(tool_results) if tool_results else 0}")
                            # 对于 400 错误，打印更多请求细节
                            if response.status_code == 400:
                                print(f"Kiro request keys: {list(kiro_request.keys())}")
                                if 'conversationState' in kiro_request:
                                    cs = kiro_request['conversationState']
                                    print(f"  conversationState keys: {list(cs.keys())}")
                                    if 'currentMessage' in cs:
                                        cm = cs['currentMessage']
                                        print(f"  currentMessage keys: {list(cm.keys())}")
                                        if 'userInputMessage' in cm:
                                            uim = cm['userInputMessage']
                                            print(f"  userInputMessage keys: {list(uim.keys())}")
                                            content = uim.get('content', '')
                                            print(f"  content (first 200 chars): {str(content)[:200]}")
                                    if 'history' in cs:
                                        hist = cs['history']
                                        print(f"  history count: {len(hist) if hist else 0}")
                                        if hist:
                                            for i, h in enumerate(hist[:3]):
                                                print(f"    history[{i}] keys: {list(h.keys()) if isinstance(h, dict) else type(h)}")
                            print(f"======================")
                            
                            # 使用统一的错误处理
                            http_status, error_type, error_msg, error_obj = _handle_kiro_error(
                                response.status_code, error_str, current_account
                            )
                            
                            # 账号封禁 - 尝试切换账号
                            if error_obj.should_switch_account:
                                next_account = state.get_next_available_account(current_account.id, tried_accounts)
                                if next_account:
                                    print(f"[Stream] 切换账号: {current_account.id} -> {next_account.id}")
                                    current_account = next_account
                                    tried_accounts.add(next_account.id)
                                    headers["Authorization"] = f"Bearer {current_account.get_token()}"
                                    continue
                            
                            # 检查是否为内容长度超限错误，尝试截断重试
                            if error_obj.type == ErrorType.CONTENT_TOO_LONG:
                                history_chars, user_chars, total_chars = history_manager.estimate_request_chars(
                                    history, user_content
                                )
                                print(f"[Stream] 内容长度超限: history={history_chars} chars, user={user_chars} chars, total={total_chars} chars")
                                async def api_caller(prompt: str) -> str:
                                    return await _call_kiro_for_summary(prompt, current_account, headers)
                                truncated_history, should_retry = await history_manager.handle_length_error_async(
                                    history, retry_count, api_caller
                                )
                                if should_retry:
                                    print(f"[Stream] 内容长度超限，{history_manager.truncate_info}")
                                    history = truncated_history
                                    # 重新构建请求
                                    current_creds = current_account.get_credentials()
                                    kiro_request = build_kiro_request(
                                        user_content, model, history, kiro_tools, images, tool_results,
                                        profile_arn=current_creds.profile_arn if current_creds else None
                                    )
                                    retry_count += 1
                                    continue
                            
                            if flow_id:
                                flow_monitor.fail_flow(flow_id, error_type, error_msg, response.status_code, error_str)
                            if error_obj.type == ErrorType.CONTENT_TOO_LONG and history_manager:
                                error_msg = _prompt_too_long_message(history_manager, history, user_content)
                            retry_after = 5 if http_status in (429, 503) else None
                            yield _stream_fail(started, http_status, error_type, error_msg, retry_after)
                            return

                        # 标记开始流式传输
                        if flow_id:
                            flow_monitor.start_streaming(flow_id)

                        # 正常处理响应
                        started = True
                        msg_id = f"msg_{log_id}"
                        yield f'data: {{"type":"message_start","message":{{"id":"{msg_id}","type":"message","role":"assistant","content":[],"model":"{model}","stop_reason":null,"stop_sequence":null,"usage":{{"input_tokens":{input_tokens},"output_tokens":1}}}}}}\n\n'
                        yield f'data: {{"type":"content_block_start","index":0,"content_block":{{"type":"text","text":""}}}}\n\n'

                        full_response = b""
                        decoder = EventStreamDecoder()  # 帧可能跨 chunk，必须缓冲后再解析

                        async for chunk in response.aiter_bytes():
                            full_response += chunk
                            for event_type, payload in decoder.feed(chunk):
                                content = text_from_event(event_type, payload)
                                if content:
                                    full_content += content
                                    if flow_id:
                                        flow_monitor.add_chunk(flow_id, content)
                                    yield f'data: {{"type":"content_block_delta","index":0,"delta":{{"type":"text_delta","text":{json.dumps(content)}}}}}\n\n'

                        result = parse_event_stream_full(full_response)
                        restore_tool_names(result.get("tool_uses"), tool_name_map)

                        # 兜底：增量输出和完整解析不一致时，补发缺失的尾部文本
                        final_text = "".join(result.get("content", []))
                        if final_text != full_content:
                            if final_text.startswith(full_content):
                                tail = final_text[len(full_content):]
                                print(f"[Stream] 增量输出缺少 {len(tail)} 字符，已补发")
                                yield f'data: {{"type":"content_block_delta","index":0,"delta":{{"type":"text_delta","text":{json.dumps(tail)}}}}}\n\n'
                                full_content = final_text
                            else:
                                print(f"[Stream] 增量输出与完整解析不一致: streamed={len(full_content)} full={len(final_text)}")
                        if decoder.pending or decoder.resync_bytes:
                            print(f"[Stream] 事件流残留 {decoder.pending} 字节，重新同步丢弃 {decoder.resync_bytes} 字节")

                        yield f'data: {{"type":"content_block_stop","index":0}}\n\n'

                        if result["tool_uses"]:
                            for i, tool_use in enumerate(result["tool_uses"], 1):
                                yield f'data: {{"type":"content_block_start","index":{i},"content_block":{{"type":"tool_use","id":"{tool_use["id"]}","name":"{tool_use["name"]}","input":{{}}}}}}\n\n'
                                yield f'data: {{"type":"content_block_delta","index":{i},"delta":{{"type":"input_json_delta","partial_json":{json.dumps(json.dumps(tool_use["input"]))}}}}}\n\n'
                                yield f'data: {{"type":"content_block_stop","index":{i}}}\n\n'

                        stop_reason = result["stop_reason"]
                        output_tokens = estimate_output_tokens(full_content, result.get("tool_uses"))
                        yield f'data: {{"type":"message_delta","delta":{{"stop_reason":"{stop_reason}","stop_sequence":null}},"usage":{{"input_tokens":{input_tokens},"output_tokens":{output_tokens}}}}}\n\n'
                        yield f'data: {{"type":"message_stop"}}\n\n'

                        # 完成 Flow
                        if flow_id:
                            flow_monitor.complete_flow(
                                flow_id,
                                status_code=200,
                                content=full_content,
                                tool_calls=result.get("tool_uses", []),
                                stop_reason=stop_reason,
                                usage=TokenUsage(
                                    input_tokens=input_tokens,
                                    output_tokens=output_tokens,
                                ),
                            )

                        current_account.request_count += 1
                        current_account.last_used = time.time()
                        get_rate_limiter().record_request(current_account.id)
                        return

            except httpx.TimeoutException:
                if retry_count < max_retries and not started:
                    print(f"[Stream] 请求超时，重试 {retry_count + 1}/{max_retries}")
                    retry_count += 1
                    await asyncio.sleep(calculate_backoff_delay(retry_count - 1, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY))
                    continue
                if flow_id:
                    flow_monitor.fail_flow(flow_id, "timeout_error", "Request timeout after retries", 408)
                yield _stream_fail(started, 504, "api_error", "Request timeout after retries", retry_after=2)
                return
            except httpx.ConnectError:
                if retry_count < max_retries and not started:
                    print(f"[Stream] 连接错误，重试 {retry_count + 1}/{max_retries}")
                    retry_count += 1
                    await asyncio.sleep(calculate_backoff_delay(retry_count - 1, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY))
                    continue
                if flow_id:
                    flow_monitor.fail_flow(flow_id, "connection_error", "Connection error after retries", 502)
                yield _stream_fail(started, 502, "api_error", "Connection error after retries", retry_after=2)
                return
            except Exception as e:
                # 检查是否为可重试的网络错误
                if is_retryable_error(None, e) and retry_count < max_retries and not started:
                    print(f"[Stream] 网络错误，重试 {retry_count + 1}/{max_retries}: {type(e).__name__}")
                    retry_count += 1
                    await asyncio.sleep(calculate_backoff_delay(retry_count - 1, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY))
                    continue
                if flow_id:
                    flow_monitor.fail_flow(flow_id, "api_error", str(e), 500)
                yield _stream_fail(started, 500, "api_error", f"{type(e).__name__}: {e}", retry_after=2)
                return


async def _handle_non_stream(kiro_request, headers, account, model, log_id, start_time, session_id=None, flow_id=None, history=None, user_content="", kiro_tools=None, images=None, tool_results=None, history_manager=None, tool_name_map=None, input_tokens=0):
    """Handle non-streaming responses with auto-retry on quota exceeded and network errors."""
    error_msg = None
    status_code = 200
    current_account = account
    max_retries = DEFAULT_MAX_RETRIES
    retry_ctx = RetryableRequest(max_retries=DEFAULT_MAX_RETRIES)
    rate_limit_retries = 0
    auth_refreshed = False
    tried_accounts = {account.id}

    # 429 退避重试和账号切换都不占用常规重试次数，所以循环上限要把它们加上
    total_attempts = max_retries + 1 + RATE_LIMIT_MAX_RETRIES + len(state.accounts)
    for retry in range(total_attempts):
        try:
            async with httpx.AsyncClient(verify=False, timeout=300) as client:
                response = await client.post(KIRO_API_URL, json=kiro_request, headers=headers)
                status_code = response.status_code

                # 处理配额超限
                if response.status_code == 429 or is_quota_exceeded_error(response.status_code, response.text):
                    # 尝试切换账号（参考 CCR：每个账号只试一次，切换不占用重试次数）
                    next_account = state.get_next_available_account(current_account.id, tried_accounts)
                    if next_account:
                        current_account.mark_quota_exceeded("Rate limited")
                        print(f"[NonStream] 配额超限，切换账号: {current_account.id} -> {next_account.id}")
                        current_account = next_account
                        tried_accounts.add(next_account.id)
                        token = current_account.get_token()
                        creds = current_account.get_credentials()
                        headers["Authorization"] = f"Bearer {token}"
                        continue
                    
                    # 没有其他可用账号：指数退避后重试当前账号
                    if rate_limit_retries < RATE_LIMIT_MAX_RETRIES:
                        delay = calculate_backoff_delay(rate_limit_retries, RATE_LIMIT_BASE_DELAY, RATE_LIMIT_MAX_DELAY)
                        rate_limit_retries += 1
                        print(f"[NonStream] 429 限流，{delay:.1f}s 后重试 {rate_limit_retries}/{RATE_LIMIT_MAX_RETRIES}")
                        await asyncio.sleep(delay)
                        continue
                    
                    current_account.mark_quota_exceeded("Rate limited")
                    if flow_id:
                        flow_monitor.fail_flow(flow_id, "rate_limit_error", "All accounts rate limited", 429)
                    raise HTTPException(429, "All accounts rate limited", headers={"retry-after": "10", "x-should-retry": "true"})

                # 403：多数是 token 过期，刷新后重试一次（封禁则走下面的账号切换）
                if response.status_code == 403 and not auth_refreshed:
                    auth_refreshed = True
                    if "suspended" not in response.text.lower():
                        ok, msg = await current_account.refresh_token()
                        if ok:
                            print(f"[NonStream] 403，token 已刷新，重试: {current_account.id}")
                            headers["Authorization"] = f"Bearer {current_account.get_token()}"
                            continue
                        print(f"[NonStream] 403，token 刷新失败: {msg}")

                # 状态码 200 但返回 JSON 异常（如 ThrottlingException）：不能当事件流解析
                if response.status_code == 200:
                    exc_info = classify_nonstream_200(response.headers.get("content-type"), response.content)
                    if exc_info:
                        exc_name, exc_retryable, exc_message = exc_info
                        print(f"[NonStream] 200 但返回异常 {exc_name}: {exc_message[:200]}")
                        status_code = 502
                        if exc_retryable:
                            next_account = state.get_next_available_account(current_account.id, tried_accounts)
                            if next_account:
                                current_account = next_account
                                tried_accounts.add(next_account.id)
                                headers["Authorization"] = f"Bearer {current_account.get_token()}"
                                continue
                            if rate_limit_retries < RATE_LIMIT_MAX_RETRIES:
                                delay = calculate_backoff_delay(rate_limit_retries, RATE_LIMIT_BASE_DELAY, RATE_LIMIT_MAX_DELAY)
                                rate_limit_retries += 1
                                await asyncio.sleep(delay)
                                continue
                        error_msg = f"{exc_name}: {exc_message}"
                        if flow_id:
                            flow_monitor.fail_flow(flow_id, "api_error", error_msg, 502)
                        raise HTTPException(502, error_msg)

                # 处理可重试的服务端错误
                if is_retryable_error(response.status_code):
                    if retry < max_retries:
                        print(f"[NonStream] 服务端错误 {response.status_code}，重试 {retry + 1}/{max_retries}")
                        await asyncio.sleep(calculate_backoff_delay(retry, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY))
                        continue
                    if flow_id:
                        flow_monitor.fail_flow(flow_id, "api_error", f"Server error after {max_retries} retries", response.status_code)
                    raise HTTPException(response.status_code, f"Server error after {max_retries} retries")

                if response.status_code != 200:
                    error_msg = response.text
                    print(f"[NonStream] Kiro API Error {response.status_code}: {error_msg[:500]}")
                    
                    # 使用统一的错误处理
                    status, error_type, error_message, error_obj = _handle_kiro_error(
                        response.status_code, error_msg, current_account
                    )
                    
                    # 账号封禁或配额超限 - 尝试切换账号
                    if error_obj.should_switch_account:
                        next_account = state.get_next_available_account(current_account.id, tried_accounts)
                        if next_account:
                            print(f"[NonStream] 切换账号: {current_account.id} -> {next_account.id}")
                            current_account = next_account
                            tried_accounts.add(next_account.id)
                            headers["Authorization"] = f"Bearer {current_account.get_token()}"
                            continue
                    
                    # 检查是否为内容长度超限错误，尝试截断重试
                    if error_obj.type == ErrorType.CONTENT_TOO_LONG and history_manager:
                        history_chars, user_chars, total_chars = history_manager.estimate_request_chars(
                            history, user_content
                        )
                        print(f"[NonStream] 内容长度超限: history={history_chars} chars, user={user_chars} chars, total={total_chars} chars")
                        async def api_caller(prompt: str) -> str:
                            return await _call_kiro_for_summary(prompt, current_account, headers)
                        truncated_history, should_retry = await history_manager.handle_length_error_async(
                            history, retry, api_caller
                        )
                        if should_retry:
                            print(f"[NonStream] 内容长度超限，{history_manager.truncate_info}")
                            history = truncated_history
                            current_creds = current_account.get_credentials()
                            kiro_request = build_kiro_request(
                                user_content, model, history, kiro_tools, images, tool_results,
                                profile_arn=current_creds.profile_arn if current_creds else None
                            )
                            continue
                        else:
                            print(f"[NonStream] 内容长度超限但未重试: retry={retry}/{max_retries}")
                        error_message = _prompt_too_long_message(history_manager, history, user_content)
                    
                    if flow_id:
                        flow_monitor.fail_flow(flow_id, error_type, error_message, status, error_msg)
                    raise HTTPException(status, error_message)

                result = parse_event_stream_full(response.content)
                restore_tool_names(result.get("tool_uses"), tool_name_map)
                current_account.request_count += 1
                current_account.last_used = time.time()
                get_rate_limiter().record_request(current_account.id)

                response_text = "".join(result.get("content", []))
                output_tokens = estimate_output_tokens(response_text, result.get("tool_uses"))

                # 完成 Flow
                if flow_id:
                    flow_monitor.complete_flow(
                        flow_id,
                        status_code=200,
                        content=response_text,
                        tool_calls=result.get("tool_uses", []),
                        stop_reason=result.get("stop_reason", ""),
                        usage=TokenUsage(
                            input_tokens=input_tokens,
                            output_tokens=output_tokens,
                        ),
                    )

                anthropic_resp = convert_kiro_response_to_anthropic(result, model, f"msg_{log_id}")
                anthropic_resp["usage"] = {"input_tokens": input_tokens, "output_tokens": output_tokens}
                return anthropic_resp

        except HTTPException:
            raise
        except httpx.TimeoutException as e:
            error_msg = f"Request timeout: {e}"
            status_code = 408
            if retry < max_retries:
                print(f"[NonStream] 请求超时，重试 {retry + 1}/{max_retries}")
                await asyncio.sleep(calculate_backoff_delay(retry, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY))
                continue
            if flow_id:
                flow_monitor.fail_flow(flow_id, "timeout_error", "Request timeout after retries", 408)
            raise HTTPException(408, "Request timeout after retries")
        except httpx.ConnectError as e:
            error_msg = f"Connection error: {e}"
            status_code = 502
            if retry < max_retries:
                print(f"[NonStream] 连接错误，重试 {retry + 1}/{max_retries}")
                await asyncio.sleep(calculate_backoff_delay(retry, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY))
                continue
            if flow_id:
                flow_monitor.fail_flow(flow_id, "connection_error", "Connection error after retries", 502)
            raise HTTPException(502, "Connection error after retries")
        except Exception as e:
            error_msg = str(e)
            status_code = 500
            # 检查是否为可重试的网络错误
            if is_retryable_error(None, e) and retry < max_retries:
                print(f"[NonStream] 网络错误，重试 {retry + 1}/{max_retries}: {type(e).__name__}")
                await asyncio.sleep(calculate_backoff_delay(retry, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY))
                continue
            if flow_id:
                flow_monitor.fail_flow(flow_id, "api_error", str(e), 500)
            raise HTTPException(500, str(e))
        finally:
            if retry == total_attempts - 1 or status_code == 200:
                duration = (time.time() - start_time) * 1000
                state.add_log(RequestLog(
                    id=log_id,
                    timestamp=time.time(),
                    method="POST",
                    path="/v1/messages",
                    model=model,
                    account_id=current_account.id if current_account else None,
                    status=status_code,
                    duration_ms=duration,
                    error=error_msg
                ))
                # 记录统计
                stats_manager.record_request(
                    account_id=current_account.id if current_account else "unknown",
                    model=model,
                    success=status_code == 200,
                    latency_ms=duration
                )
    
    raise HTTPException(503, "All retries exhausted")
