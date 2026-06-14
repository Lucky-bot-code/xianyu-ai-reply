"""AI auto-reply agent powered by DeepSeek API (OpenAI-compatible)."""
import time
from collections import defaultdict
from openai import OpenAI

from config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_MODEL,
    SYSTEM_PROMPT,
    MAX_REPLIES_PER_USER_PER_HOUR,
    MIN_REPLY_INTERVAL_SECONDS,
    IGNORE_SYSTEM_MESSAGES,
)

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com",
)

_user_reply_timestamps: dict[str, list[float]] = defaultdict(list)
_user_conversations: dict[str, list[dict]] = defaultdict(list)
MAX_HISTORY = 6

_SYSTEM_KEYWORDS = [
    "拍下了", "已拍下", "已付款", "待付款", "已发货",
    "申请退款", "已退款", "已评价", "系统消息",
    "拍下后", "已购买", "下单了", "订单",
    "reminder", "已取消", "交易关闭",
]


def _is_system_message(text: str) -> bool:
    if not text or len(text.strip()) < 2:
        return True
    for kw in _SYSTEM_KEYWORDS:
        if kw in text:
            return True
    return False


def _rate_limited(user_id: str) -> bool:
    now = time.time()
    timestamps = _user_reply_timestamps[user_id]
    timestamps[:] = [t for t in timestamps if now - t < 3600]

    if len(timestamps) >= MAX_REPLIES_PER_USER_PER_HOUR:
        return True

    if timestamps and now - timestamps[-1] < MIN_REPLY_INTERVAL_SECONDS:
        return True

    return False


def _record_reply(user_id: str):
    _user_reply_timestamps[user_id].append(time.time())


def should_reply(user_id: str, message_text: str) -> tuple[bool, str]:
    if IGNORE_SYSTEM_MESSAGES and _is_system_message(message_text):
        return False, "system_message"
    if _rate_limited(user_id):
        return False, "rate_limited"
    return True, "ok"


def generate_reply(user_id: str, user_name: str, message_text: str) -> str | None:
    should, reason = should_reply(user_id, message_text)
    if not should:
        return None

    history = _user_conversations[user_id]
    history.append({"role": "user", "content": message_text})

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history[-MAX_HISTORY:])

    try:
        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=messages,
            max_tokens=300,
            temperature=0.7,
        )
        reply = response.choices[0].message.content.strip()
    except Exception:
        return None

    history.append({"role": "assistant", "content": reply})
    if len(history) > MAX_HISTORY * 2:
        _user_conversations[user_id] = history[-MAX_HISTORY * 2:]

    _record_reply(user_id)
    return reply


def clear_user_history(user_id: str):
    _user_conversations.pop(user_id, None)
    _user_reply_timestamps.pop(user_id, None)
