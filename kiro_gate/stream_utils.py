"""流式响应工具

1. EventStreamDecoder：增量解析 AWS event-stream 帧。
   网络数据块（chunk）的边界和帧边界无关，一个帧可能跨多个 chunk。
   旧代码逐个 chunk 解析，跨 chunk 的帧会被丢弃，导致流式输出丢字。
   这里用缓冲区拼出完整帧后再解析。

2. 启发式 token 估算（不依赖 tiktoken）。
   Claude Code 根据响应里的 usage 判断上下文占用、决定何时自动压缩，
   所以 input_tokens 需要接近客户端实际发送的内容（messages + system + tools）。
   参考 jwadow/kiro-gateway PR #143：不要用 Kiro 的 contextUsagePercentage 反推，会严重高估。
"""
import json
from typing import Iterable, List, Optional, Tuple

# 单帧上限，超过视为数据错乱，丢弃 1 字节重新同步
_MAX_FRAME = 16 * 1024 * 1024
# 帧结构：total_len(4) + headers_len(4) + prelude_crc(4) + headers + payload + message_crc(4)
_PRELUDE = 12
_MIN_FRAME = 16

# 每张图片按约 1600 token 估算（Claude 对 ~1.1MP 图片的典型消耗）
IMAGE_TOKENS = 1600


def _parse_event_type(headers: bytes) -> Optional[str]:
    """解析 AWS event-stream 头里的 :event-type；解析失败时退回子串匹配。"""
    pos = 0
    try:
        while pos < len(headers):
            name_len = headers[pos]
            name = headers[pos + 1:pos + 1 + name_len].decode("utf-8", "ignore")
            pos += 1 + name_len
            vtype = headers[pos]
            pos += 1
            if vtype == 7:  # string
                vlen = int.from_bytes(headers[pos:pos + 2], "big")
                value = headers[pos + 2:pos + 2 + vlen].decode("utf-8", "ignore")
                pos += 2 + vlen
                if name == ":event-type":
                    return value
            elif vtype in (0, 1):  # bool true/false
                pass
            elif vtype == 2:
                pos += 1
            elif vtype == 3:
                pos += 2
            elif vtype == 4:
                pos += 4
            elif vtype in (5, 8):
                pos += 8
            elif vtype == 6:  # bytes
                vlen = int.from_bytes(headers[pos:pos + 2], "big")
                pos += 2 + vlen
            elif vtype == 9:  # uuid
                pos += 16
            else:
                break
    except Exception:
        pass
    text = headers.decode("utf-8", "ignore")
    for t in ("toolUseEvent", "assistantResponseEvent", "contextUsageEvent", "meteringEvent"):
        if t in text:
            return t
    return None


class EventStreamDecoder:
    """增量解析器：feed(chunk) 返回本次拼出的完整帧 [(event_type, payload_dict), ...]。"""

    def __init__(self):
        self._buf = bytearray()
        self.resync_bytes = 0  # 因数据错乱丢弃的字节数（正常应为 0）

    def feed(self, data: bytes) -> List[Tuple[Optional[str], dict]]:
        self._buf.extend(data)
        out = []
        buf = self._buf
        while len(buf) >= _PRELUDE:
            total = int.from_bytes(buf[0:4], "big")
            hlen = int.from_bytes(buf[4:8], "big")
            if total < _MIN_FRAME or total > _MAX_FRAME or hlen > total - _MIN_FRAME:
                del buf[0]
                self.resync_bytes += 1
                continue
            if len(buf) < total:
                break
            frame = bytes(buf[:total])
            del buf[:total]
            event_type = _parse_event_type(frame[_PRELUDE:_PRELUDE + hlen])
            payload = frame[_PRELUDE + hlen:total - 4]
            if not payload:
                continue
            try:
                obj = json.loads(payload.decode("utf-8"))
            except Exception:
                continue
            if isinstance(obj, dict):
                out.append((event_type, obj))
        return out

    @property
    def pending(self) -> int:
        """缓冲区里尚未凑成完整帧的字节数（流结束时应为 0）。"""
        return len(self._buf)


def text_from_event(event_type: Optional[str], payload: dict) -> Optional[str]:
    """从一个事件里取出可见文本；规则与 providers/kiro.py 的完整解析保持一致。"""
    if "assistantResponseEvent" in payload:
        c = payload["assistantResponseEvent"].get("content")
        return c if isinstance(c, str) and c else None
    if event_type == "toolUseEvent" or "toolUseId" in payload:
        return None
    c = payload.get("content")
    return c if isinstance(c, str) and c else None


# ==================== token 估算 ====================

def estimate_text_tokens(text: str) -> int:
    """ASCII 约 4 字符 = 1 token；中文等非 ASCII 字符约 1 字符 = 1 token。"""
    if not text:
        return 0
    non_ascii = sum(1 for ch in text if ord(ch) > 127)
    ascii_count = len(text) - non_ascii
    return (ascii_count + 3) // 4 + non_ascii


def _content_tokens(content) -> int:
    if content is None:
        return 0
    if isinstance(content, str):
        return estimate_text_tokens(content)
    if isinstance(content, list):
        return sum(_content_tokens(c) for c in content)
    if isinstance(content, dict):
        t = content.get("type")
        if t == "text":
            return estimate_text_tokens(content.get("text", ""))
        if t == "image" or t == "image_url" or "image_url" in content:
            return IMAGE_TOKENS
        if t == "tool_use":
            return estimate_text_tokens(content.get("name", "")) + estimate_text_tokens(
                json.dumps(content.get("input", {}), ensure_ascii=False))
        if t == "tool_result":
            return _content_tokens(content.get("content"))
        if t in ("thinking", "redacted_thinking"):
            return estimate_text_tokens(content.get("thinking", "") or content.get("data", ""))
        if "text" in content and isinstance(content["text"], str):
            return estimate_text_tokens(content["text"])
        if "content" in content:
            return _content_tokens(content["content"])
        return estimate_text_tokens(json.dumps(content, ensure_ascii=False))
    return 0


def estimate_input_tokens(messages: Iterable[dict], system=None, tools=None) -> int:
    """估算一次请求的输入 token：messages + system + tools（客户端视角的逻辑大小）。"""
    total = _content_tokens(system) if system else 0
    for msg in messages or []:
        total += 4  # 每条消息的角色/分隔开销
        total += _content_tokens(msg.get("content"))
    for tool in tools or []:
        total += estimate_text_tokens(json.dumps(tool, ensure_ascii=False))
    return total


def estimate_output_tokens(text: str, tool_uses: Optional[list] = None) -> int:
    total = estimate_text_tokens(text or "")
    for tu in tool_uses or []:
        total += estimate_text_tokens(tu.get("name", "")) + estimate_text_tokens(
            json.dumps(tu.get("input", {}), ensure_ascii=False))
    return max(total, 1)


def estimate_responses_input_tokens(input_data, instructions=None, tools=None) -> int:
    """OpenAI Responses API：input 可以是字符串或 item 列表（message / function_call / function_call_output）。"""
    total = _content_tokens(instructions) if instructions else 0
    if isinstance(input_data, list):
        for item in input_data:
            total += 4 + _content_tokens(item)
    else:
        total += _content_tokens(input_data)
    for tool in tools or []:
        total += estimate_text_tokens(json.dumps(tool, ensure_ascii=False))
    return total
