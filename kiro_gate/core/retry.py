"""请求重试机制

参考 kirocc 项目的重试策略：
- 对 429 和 5xx 错误使用指数退避重试
- 基础延迟 1 秒，带随机抖动（±25%）
- 最多 5 次尝试（比 kirocc 的 3 次更多，因为 Kiro API 限流更频繁）
"""
import asyncio
import random
from typing import Callable, Any, Optional, Set
from functools import wraps

# 可重试的状态码
RETRYABLE_STATUS_CODES: Set[int] = {
    408,  # Request Timeout
    429,  # Too Many Requests (Rate Limited) - 重要！
    500,  # Internal Server Error
    502,  # Bad Gateway
    503,  # Service Unavailable
    504,  # Gateway Timeout
}

# 不可重试的状态码（直接返回错误）
NON_RETRYABLE_STATUS_CODES: Set[int] = {
    400,  # Bad Request
    401,  # Unauthorized
    403,  # Forbidden
    404,  # Not Found
    422,  # Unprocessable Entity
}

# 429 专用配置 - 更长的等待时间
RATE_LIMIT_BASE_DELAY = 2.0  # 429 基础延迟 2 秒
RATE_LIMIT_MAX_DELAY = 60.0  # 429 最大延迟 60 秒
RATE_LIMIT_MAX_RETRIES = 5   # 429 最多重试 5 次

# 普通错误配置
DEFAULT_BASE_DELAY = 1.0     # 普通错误基础延迟 1 秒
DEFAULT_MAX_DELAY = 10.0     # 普通错误最大延迟 10 秒
DEFAULT_MAX_RETRIES = 3      # 普通错误最多重试 3 次


def calculate_backoff_delay(attempt: int, base_delay: float, max_delay: float) -> float:
    """
    计算指数退避延迟，带随机抖动（±25%）

    参考 kirocc 的 backoffDelay 实现：
    - 指数退避: base_delay * 2^attempt
    - 随机抖动: ±25% 的范围
    """
    # 指数退避
    delay = base_delay * (2 ** attempt)
    delay = min(delay, max_delay)

    # 添加随机抖动 ±25%
    jitter_range = delay * 0.25
    jitter = random.uniform(-jitter_range, jitter_range)
    delay = delay + jitter

    return max(0.1, delay)  # 最小 0.1 秒


def is_rate_limit_error(status_code: Optional[int]) -> bool:
    """判断是否为速率限制错误"""
    return status_code == 429


def is_retryable_error(status_code: Optional[int], error: Optional[Exception] = None) -> bool:
    """判断是否为可重试的错误"""
    # 网络错误可重试
    if error:
        error_name = type(error).__name__.lower()
        if any(kw in error_name for kw in ['timeout', 'connect', 'network', 'reset']):
            return True

    # 特定状态码可重试（包括 429）
    if status_code and status_code in RETRYABLE_STATUS_CODES:
        return True

    return False


def is_non_retryable_error(status_code: Optional[int]) -> bool:
    """判断是否为不可重试的错误"""
    return status_code in NON_RETRYABLE_STATUS_CODES if status_code else False


def get_retry_config(status_code: Optional[int]) -> tuple:
    """
    根据状态码获取重试配置

    Returns:
        (base_delay, max_delay, max_retries)
    """
    if is_rate_limit_error(status_code):
        return (RATE_LIMIT_BASE_DELAY, RATE_LIMIT_MAX_DELAY, RATE_LIMIT_MAX_RETRIES)
    return (DEFAULT_BASE_DELAY, DEFAULT_MAX_DELAY, DEFAULT_MAX_RETRIES)


async def retry_async(
    func: Callable,
    max_retries: int = DEFAULT_MAX_RETRIES,
    base_delay: float = DEFAULT_BASE_DELAY,
    max_delay: float = DEFAULT_MAX_DELAY,
    on_retry: Optional[Callable[[int, Exception], None]] = None
) -> Any:
    """
    异步重试装饰器

    Args:
        func: 要执行的异步函数
        max_retries: 最大重试次数
        base_delay: 基础延迟（秒）
        max_delay: 最大延迟（秒）
        on_retry: 重试时的回调函数
    """
    last_error = None

    for attempt in range(max_retries + 1):
        try:
            return await func()
        except Exception as e:
            last_error = e

            # 检查是否可重试
            status_code = getattr(e, 'status_code', None)
            if is_non_retryable_error(status_code):
                raise

            if attempt < max_retries and is_retryable_error(status_code, e):
                # 使用带抖动的指数退避
                delay = calculate_backoff_delay(attempt, base_delay, max_delay)

                if on_retry:
                    on_retry(attempt + 1, e)
                else:
                    print(f"[Retry] 第 {attempt + 1} 次重试，延迟 {delay:.1f}s，错误: {type(e).__name__}")

                await asyncio.sleep(delay)
            else:
                raise

    raise last_error


class RetryableRequest:
    """可重试的请求上下文，支持 429 特殊处理"""

    def __init__(
        self,
        max_retries: int = DEFAULT_MAX_RETRIES,
        base_delay: float = DEFAULT_BASE_DELAY,
        max_delay: float = DEFAULT_MAX_DELAY
    ):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.attempt = 0
        self.last_error = None
        self.last_status_code = None

    def should_retry(self, status_code: Optional[int] = None, error: Optional[Exception] = None) -> bool:
        """判断是否应该重试"""
        self.attempt += 1
        self.last_error = error
        self.last_status_code = status_code

        # 429 使用更多重试次数
        effective_max_retries = self.max_retries
        if is_rate_limit_error(status_code):
            effective_max_retries = max(self.max_retries, RATE_LIMIT_MAX_RETRIES)

        if self.attempt > effective_max_retries:
            return False

        if is_non_retryable_error(status_code):
            return False

        return is_retryable_error(status_code, error)

    async def wait(self):
        """等待重试延迟，429 使用更长的等待时间"""
        # 根据状态码选择延迟配置
        if is_rate_limit_error(self.last_status_code):
            base = RATE_LIMIT_BASE_DELAY
            max_d = RATE_LIMIT_MAX_DELAY
            error_type = "429 Rate Limited"
        else:
            base = self.base_delay
            max_d = self.max_delay
            error_type = f"Status {self.last_status_code}" if self.last_status_code else "Network Error"

        delay = calculate_backoff_delay(self.attempt - 1, base, max_d)
        print(f"[Retry] 第 {self.attempt} 次重试 ({error_type})，延迟 {delay:.1f}s")
        await asyncio.sleep(delay)

    def get_attempt_header(self) -> str:
        """返回 AWS SDK 风格的重试头，用于调试"""
        effective_max = RATE_LIMIT_MAX_RETRIES if is_rate_limit_error(self.last_status_code) else self.max_retries
        return f"attempt={self.attempt}; max={effective_max + 1}"


# ---------------------------------------------------------------------------
# 状态码 200 但返回 JSON 异常的识别（参考 kirocc）
#
# Kiro 有时会返回 HTTP 200，但 Content-Type 不是 eventstream，
# body 是 AWS 异常信封（例如 ThrottlingException / InternalServerException）。
# 如果不识别，会被当成事件流解析，用户看到的就是空回复或 "API 错误"。
# ---------------------------------------------------------------------------
RETRYABLE_AWS_EXCEPTIONS = (
    "throttl",                # ThrottlingException
    "toomanyrequests",
    "internalserver",         # InternalServerException
    "serviceunavailable",
    "servicequota",
    "model_temporarily_unavailable",
    "unexpectedly high load",
    "capacity",
)


def is_eventstream_content_type(content_type: Optional[str]) -> bool:
    """是否为事件流响应。缺失 Content-Type 时按事件流处理，避免误判。"""
    if not content_type:
        return True
    ct = content_type.lower()
    return not ("json" in ct or ct.startswith("text/") or "html" in ct)


def classify_nonstream_200(content_type: Optional[str], body: bytes) -> Optional[tuple]:
    """
    识别 200 响应里的 AWS 异常信封。

    Returns:
        None: 是正常事件流
        (exception_name, retryable, message): 是异常信封
    """
    if is_eventstream_content_type(content_type):
        return None

    text = (body or b"")[:8192].decode("utf-8", errors="ignore")
    name = "UnknownException"
    message = text.strip()
    try:
        import json
        data = json.loads(text)
        if isinstance(data, dict):
            raw = data.get("__type") or data.get("code") or data.get("Code") or name
            name = str(raw).split("#")[-1]
            message = str(data.get("message") or data.get("Message") or message)
    except Exception:
        pass

    haystack = f"{name} {text}".lower()
    retryable = any(kw in haystack for kw in RETRYABLE_AWS_EXCEPTIONS)
    return name, retryable, message[:500]
