"""Kiro 上游请求的统一重试逻辑（OpenAI / Gemini / Responses 共用）

合并了三方的做法：
- kirocc：429/5xx 指数退避 + ±25% 抖动；403 先刷新 token；识别 "200 但返回 JSON 异常"（ThrottlingException 等）
- claude-code-router：429/402 换账号时每个账号只试一次，且不占用重试次数；400 不换账号、不重试
- 本项目：多账号切换、内容过长时截断/摘要历史后重试

最终失败时抛出 UpstreamError，带真实状态码和 retry-after，
调用方应在向客户端输出任何内容之前把它转成 HTTP 错误响应。
"""
import asyncio
from typing import Awaitable, Callable, Optional

import httpx

from .retry import (
    DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY, DEFAULT_MAX_RETRIES,
    RATE_LIMIT_BASE_DELAY, RATE_LIMIT_MAX_DELAY, RATE_LIMIT_MAX_RETRIES,
    calculate_backoff_delay, classify_nonstream_200, is_eventstream_content_type,
    is_retryable_error,
)
from .error_handler import classify_error, ErrorType, format_error_log

# 内容过长时最多截断重试几次
MAX_TRUNCATE_RETRIES = 2
# 安全上限，防止任何分支出现死循环
MAX_ITERATIONS = 40


class UpstreamError(Exception):
    """上游最终失败。status 是应返回给客户端的 HTTP 状态码。"""

    def __init__(self, status: int, err_type: str, message: str,
                 retry_after: Optional[int] = None, kiro_error=None):
        super().__init__(message)
        self.status = status
        self.err_type = err_type
        self.message = message
        self.retry_after = retry_after
        self.kiro_error = kiro_error

    def headers(self) -> dict:
        h = {}
        if self.retry_after is not None:
            h["retry-after"] = str(self.retry_after)
        if self.status in (408, 429, 500, 502, 503, 504, 529):
            h["x-should-retry"] = "true"
        return h


ContentTooLongHandler = Callable[[int], Awaitable[Optional[dict]]]


class KiroRetry:
    """一次客户端请求内的重试状态。headers 会被原地更新（换账号时）。"""

    def __init__(self, account, headers: dict, tag: str,
                 on_content_too_long: Optional[ContentTooLongHandler] = None):
        self.account = account
        self.headers = headers
        self.tag = tag
        self.on_content_too_long = on_content_too_long
        self.tried = {account.id}
        self.retries = 0              # 5xx / 网络错误
        self.rate_limit_retries = 0   # 单账号 429 退避
        self.truncate_retries = 0
        self.auth_refreshed = False
        self.iterations = 0
        self.new_request: Optional[dict] = None  # 截断后需要使用的新请求体

    # ---------- 工具方法 ----------

    def tick(self):
        self.iterations += 1
        if self.iterations > MAX_ITERATIONS:
            raise UpstreamError(503, "api_error", "Too many upstream retries", retry_after=5)

    @staticmethod
    def is_success(status: int, content_type: Optional[str]) -> bool:
        return status == 200 and is_eventstream_content_type(content_type)

    def _switch_account(self, mark_quota: bool = False, reason: str = "") -> bool:
        from .state import state
        from ..kiro_api import build_headers

        nxt = state.get_next_available_account(self.account.id, self.tried)
        if not nxt:
            return False
        if mark_quota:
            self.account.mark_quota_exceeded(reason or "Rate limited")
        print(f"[{self.tag}] 切换账号: {self.account.id} -> {nxt.id} ({reason})")
        self.account = nxt
        self.tried.add(nxt.id)
        creds = nxt.get_credentials()
        self.headers.clear()
        self.headers.update(build_headers(
            nxt.get_token(),
            machine_id=nxt.get_machine_id(),
            profile_arn=creds.profile_arn if creds else None,
            client_id=creds.client_id if creds else None,
        ))
        return True

    async def _rate_limit_backoff(self) -> bool:
        if self.rate_limit_retries >= RATE_LIMIT_MAX_RETRIES:
            return False
        delay = calculate_backoff_delay(self.rate_limit_retries, RATE_LIMIT_BASE_DELAY, RATE_LIMIT_MAX_DELAY)
        self.rate_limit_retries += 1
        print(f"[{self.tag}] 限流，{delay:.1f}s 后重试 {self.rate_limit_retries}/{RATE_LIMIT_MAX_RETRIES}")
        await asyncio.sleep(delay)
        return True

    async def _server_backoff(self) -> bool:
        if self.retries >= DEFAULT_MAX_RETRIES:
            return False
        delay = calculate_backoff_delay(self.retries, DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY)
        self.retries += 1
        print(f"[{self.tag}] {delay:.1f}s 后重试 {self.retries}/{DEFAULT_MAX_RETRIES}")
        await asyncio.sleep(delay)
        return True

    # ---------- 决策 ----------

    async def handle_failure(self, status: int, content_type: Optional[str], body: bytes) -> None:
        """处理一次非成功响应。返回 = 应该重试；抛 UpstreamError = 放弃。"""
        from ..kiro_api import is_quota_exceeded_error
        text = (body or b"").decode("utf-8", errors="ignore")

        # 1. 429 / 配额类
        if status == 429 or (status != 200 and is_quota_exceeded_error(status, text)):
            if self._switch_account(mark_quota=True, reason=f"HTTP {status}"):
                return
            if await self._rate_limit_backoff():
                return
            self.account.mark_quota_exceeded("Rate limited")
            raise UpstreamError(429, "rate_limit_error", "All accounts rate limited", retry_after=10)

        # 2. 403：先刷新 token 再试一次（封禁走下面的分类处理）
        if status == 403 and not self.auth_refreshed and "suspended" not in text.lower():
            self.auth_refreshed = True
            ok, msg = await self.account.refresh_token()
            if ok:
                print(f"[{self.tag}] 403，token 已刷新，重试: {self.account.id}")
                self.headers["Authorization"] = f"Bearer {self.account.get_token()}"
                return
            print(f"[{self.tag}] 403，token 刷新失败: {msg}")

        # 3. 200 但不是事件流：AWS 异常信封
        if status == 200:
            info = classify_nonstream_200(content_type, body)
            name, retryable, message = info if info else ("UnknownException", False, text[:300])
            print(f"[{self.tag}] 200 但返回异常 {name}: {message[:200]}")
            if retryable:
                if self._switch_account(reason=name):
                    return
                if await self._rate_limit_backoff():
                    return
                raise UpstreamError(529, "overloaded_error", f"{name}: {message}", retry_after=10)
            raise UpstreamError(502, "api_error", f"{name}: {message}")

        # 4. 5xx / 408：退避重试
        if is_retryable_error(status):
            if await self._server_backoff():
                return
            if self._switch_account(reason=f"HTTP {status}"):
                self.retries = 0
                return
            raise UpstreamError(status if status >= 500 else 503, "api_error",
                                f"Upstream error {status} after retries: {text[:200]}", retry_after=3)

        # 5. 其他错误：分类处理
        print(f"[{self.tag}] Kiro API error {status}: {text[:500]}")
        err = classify_error(status, text)
        print(format_error_log(err, self.account.id))

        if err.should_disable_account:
            from ..credential import CredentialStatus
            self.account.enabled = False
            self.account.status = CredentialStatus.SUSPENDED
            print(f"[{self.tag}] 账号 {self.account.id} 已被禁用 (封禁)")

        if err.should_switch_account and self._switch_account(
                mark_quota=err.type == ErrorType.RATE_LIMITED, reason=err.type.value):
            return

        if err.type == ErrorType.CONTENT_TOO_LONG:
            if self.on_content_too_long and self.truncate_retries < MAX_TRUNCATE_RETRIES:
                new_req = await self.on_content_too_long(self.truncate_retries)
                self.truncate_retries += 1
                if new_req is not None:
                    self.new_request = new_req
                    return
            raise UpstreamError(400, "invalid_request_error",
                                "prompt is too long: context_length_exceeded. " + err.user_message,
                                kiro_error=err)

        if err.type in (ErrorType.MODEL_UNAVAILABLE, ErrorType.SERVICE_UNAVAILABLE):
            if await self._server_backoff():
                return
            raise UpstreamError(529 if err.type == ErrorType.MODEL_UNAVAILABLE else 503,
                                "overloaded_error", err.user_message, retry_after=10, kiro_error=err)

        if status == 402:
            raise UpstreamError(402, "permission_error", err.user_message, kiro_error=err)
        if err.type == ErrorType.RATE_LIMITED:
            raise UpstreamError(429, "rate_limit_error", err.user_message, retry_after=10, kiro_error=err)
        if err.type in (ErrorType.ACCOUNT_SUSPENDED, ErrorType.AUTH_FAILED):
            raise UpstreamError(401 if err.type == ErrorType.AUTH_FAILED else 403,
                                "authentication_error", err.user_message, kiro_error=err)

        # 未知错误：保留上游 4xx（坏请求重试也没用），并带上原文
        out_status = status if 400 <= status < 500 else 500
        raise UpstreamError(out_status, "invalid_request_error" if out_status < 500 else "api_error",
                            f"{err.user_message}: {text.strip()[:300]}", kiro_error=err)

    async def handle_exception(self, exc: Exception) -> None:
        """处理网络异常。返回 = 应该重试；抛 UpstreamError = 放弃。"""
        if isinstance(exc, UpstreamError):
            raise exc
        if isinstance(exc, httpx.TimeoutException):
            status, msg = 504, "Request timeout after retries"
        elif isinstance(exc, httpx.ConnectError):
            status, msg = 502, "Connection error after retries"
        elif is_retryable_error(None, exc):
            status, msg = 502, f"Network error after retries: {type(exc).__name__}"
        else:
            raise UpstreamError(500, "api_error", f"{type(exc).__name__}: {exc}", retry_after=2)
        print(f"[{self.tag}] 网络异常 {type(exc).__name__}: {exc}")
        if await self._server_backoff():
            return
        raise UpstreamError(status, "api_error", msg, retry_after=2)


async def post_kiro(kiro_request: dict, headers: dict, account, tag: str, kiro_url: str,
                    timeout: float = 120,
                    on_content_too_long: Optional[ContentTooLongHandler] = None):
    """非流式请求 Kiro，带完整重试。

    Returns:
        (response, account)：成功的响应和最终使用的账号
    Raises:
        UpstreamError
    """
    rt = KiroRetry(account, headers, tag, on_content_too_long)
    while True:
        rt.tick()
        if rt.new_request is not None:
            kiro_request, rt.new_request = rt.new_request, None
        try:
            async with httpx.AsyncClient(verify=False, timeout=timeout) as client:
                resp = await client.post(kiro_url, json=kiro_request, headers=rt.headers)
        except Exception as e:
            await rt.handle_exception(e)
            continue
        if rt.is_success(resp.status_code, resp.headers.get("content-type")):
            return resp, rt.account
        await rt.handle_failure(resp.status_code, resp.headers.get("content-type"), resp.content)
