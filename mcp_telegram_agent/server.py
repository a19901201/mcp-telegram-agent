"""mcp-telegram-agent 伺服器主體邏輯。

全功能 Telegram Bot 控制協議伺服器：文字通知、行內鍵盤、本機檔案與
多媒體相簿、互動元件、訊息生命週期維護，以及透過長輪詢
（long polling，不使用 webhook）接收使用者回覆的互動工具。
"""

import argparse
import asyncio
import hashlib
import json
import logging
import os
import re
import sys
import tempfile
from contextvars import ContextVar
from functools import wraps
from inspect import signature
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple, Union
from urllib.parse import quote
from weakref import WeakValueDictionary

import httpx

try:  # mcp >= 2.0
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as MCPServer

from pydantic import BaseModel, Field

from mcp_telegram_agent.segments import split_text

mcp = MCPServer("TelegramAgentMCP")


def _safe_http_record(record: logging.LogRecord) -> bool:
    # HTTPX records the full request URL even on success. Telegram puts the
    # credential in the path. Drop these records before any handler sees them.
    message = record.getMessage().lower()
    return 'api.telegram.org' not in message and not re.search(r'/bot[0-9]+(?::|%3a)', message)


for _logger in ('httpx', 'httpcore', 'httpcore.http11', 'httpcore.http2',
                'httpcore.connection', 'httpcore.proxy', 'httpcore.socks'):
    logging.getLogger(_logger).addFilter(_safe_http_record)

# 所有設定皆為選填：未設定時伺服器仍可正常啟動，
# 僅在實際呼叫需要權杖、預設 chat_id 或白名單的工具時回傳錯誤說明。
# 優先順序一律為：CLI 參數 > 環境變數。
_CLI_TOKEN: Optional[str] = None
_CLI_DEFAULT_CHAT_ID: Optional[str] = None
_CLI_ALLOWED_CHAT_IDS: Optional[str] = None
_CLI_ALLOWED_USER_IDS: Optional[str] = None

_BOT_TOKEN_ENV = "TELEGRAM_BOT_TOKEN"
_DEFAULT_CHAT_ID_ENV = "TELEGRAM_DEFAULT_CHAT_ID"
_ALLOWED_CHAT_IDS_ENV = "TELEGRAM_ALLOWED_CHAT_IDS"
_ALLOWED_USER_IDS_ENV = "TELEGRAM_ALLOWED_USER_IDS"

# Telegram Bot Token 格式：<數字>:<英數與底線、連字號>
_BOT_TOKEN_RE = re.compile(r"^\d+:[A-Za-z0-9_-]+$")
# 環境變數名稱格式；純字母、底線或數字（不可數字開頭）
_ENV_VAR_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
# 未展開的宿主佔位符，例如 ${env:MY_TELEGRAM_BOT_TOKEN}
_PLACEHOLDER_RE = re.compile(r"\$\{[^}]*\}")
# 完整且單一的 ${env:變數名稱} 佔位符，由套件自身解析
_ENV_PLACEHOLDER_RE = re.compile(r"^\$\{env:([A-Za-z_][A-Za-z0-9_]*)\}$")


def configure(
    token: Optional[str] = None,
    chat_id: Optional[str] = None,
    allowed_chat_ids: Optional[str] = None,
    allowed_user_ids: Optional[str] = None,
) -> None:
    """套用 CLI 參數覆寫值；未提供者傳 None 表示回到環境變數來源。"""
    global _CLI_TOKEN, _CLI_DEFAULT_CHAT_ID, _CLI_ALLOWED_CHAT_IDS, _CLI_ALLOWED_USER_IDS
    _CLI_TOKEN = token
    _CLI_DEFAULT_CHAT_ID = chat_id
    _CLI_ALLOWED_CHAT_IDS = allowed_chat_ids
    _CLI_ALLOWED_USER_IDS = allowed_user_ids


def reset_config() -> None:
    """清除所有 CLI 覆寫值（測試與重新初始化用）。"""
    configure()


def _has_placeholder(value: str) -> bool:
    """是否含未展開的宿主佔位符（如 ${env:...}）。"""
    return "${" in value or bool(_PLACEHOLDER_RE.search(value))


def _extract_env_placeholder(value: str) -> Optional[str]:
    """若 value 是完整的 `${env:NAME}` 形式，回傳 NAME；否則回傳 None。"""
    match = _ENV_PLACEHOLDER_RE.match(value)
    return match.group(1) if match else None


def _windows_user_env(name: str) -> Optional[str]:
    r"""從 Windows 使用者環境變數登錄檔 HKCU\Environment 讀取指定變數。"""
    if sys.platform != "win32":
        return None
    try:
        import winreg
    except ImportError:
        return None
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            value, _value_type = winreg.QueryValueEx(key, name)
    except OSError:
        return None
    return value if isinstance(value, str) else None


def _lookup_env_value(name: str) -> Optional[str]:
    """讀取環境變數值：先查行程環境，Windows 再備援查使用者環境變數登錄檔。"""
    value = os.environ.get(name)
    if value is not None and value.strip():
        return value
    fallback = _windows_user_env(name)
    if fallback is not None and fallback.strip():
        return fallback
    return None


def _redact_token(message: str, token: Optional[str]) -> str:
    """從錯誤訊息中遮罩所有可能出現的 Token 字串（含 URL 編碼形式）。"""
    if not token:
        return message
    redacted = message.replace(token, "***")
    encoded = quote(token, safe="")
    if encoded != token:
        redacted = redacted.replace(encoded, "***")
    return redacted


def _placeholder_error(source: str, env_hint: str) -> str:
    """產生未支援或未展開佔位符的錯誤訊息（不輸出實際佔位符內容）。"""
    return (
        f"Error: {source} contains an unsupported or unexpanded placeholder (`${{...}}`). "
        "No API request was sent; use a single `${env:VARIABLE_NAME}` placeholder "
        f"or a plain environment variable name, for example `--token {env_hint}`. / "
        f"錯誤：{source} 含未支援或未展開的佔位符（`${{...}}`），未發出 API 請求；"
        f"請改用單一 `${{env:環境變數名稱}}` 或純環境變數名稱，例如 `--token {env_hint}`。"
    )


def _resolve_named_token(env_name: str, source: str) -> Tuple[Optional[str], Optional[str]]:
    """從指定的環境變數讀取實際 Bot Token；失敗時回傳明確錯誤且不 fallback。"""
    value = _lookup_env_value(env_name)
    if value is None or not value.strip():
        return None, (
            f"Error: Environment variable {env_name} referenced by {source} is not set or empty. "
            f"Do not fall back to {_BOT_TOKEN_ENV}; set {env_name} or pass the token directly. / "
            f"錯誤：{source} 指定的環境變數 {env_name} 未設定或為空；"
            f"不會改用 {_BOT_TOKEN_ENV}，請設定 {env_name} 或直接傳入 Token。"
        )
    value = value.strip()
    if _has_placeholder(value):
        return None, _placeholder_error(
            f"environment variable {env_name}", "MY_TELEGRAM_BOT_TOKEN"
        )
    if not _BOT_TOKEN_RE.match(value):
        return None, (
            f"Error: Environment variable {env_name} does not contain a valid Telegram Bot Token format. / "
            f"錯誤：環境變數 {env_name} 的內容不符合 Telegram Bot Token 格式。"
        )
    return value, None


def resolve_bot_token() -> Tuple[Optional[str], Optional[str]]:
    r"""解析最終生效的 Bot Token；回傳 (token, error_message)。

    優先順序：--token CLI 參數 > 環境變數 TELEGRAM_BOT_TOKEN。
    --token 與 TELEGRAM_BOT_TOKEN 皆可為明文 Token、純環境變數名稱，
    或單一 `${env:變數名稱}` 佔位符；具名變數未設定時不 fallback 到其他變數。
    Windows 上行程環境讀不到時會備援讀取 HKCU\Environment。
    任何錯誤訊息皆不包含 Token 或佔位符實際內容。
    """
    if _CLI_TOKEN is not None:
        raw = _CLI_TOKEN.strip()
        if not raw:
            return None, (
                "Error: --token value is empty. / 錯誤：--token 的值不可為空"
            )
        placeholder_name = _extract_env_placeholder(raw)
        if placeholder_name is not None:
            return _resolve_named_token(placeholder_name, "CLI --token")
        if _has_placeholder(raw):
            return None, _placeholder_error("--token value", "MY_TELEGRAM_BOT_TOKEN")
        if _BOT_TOKEN_RE.match(raw):
            return raw, None
        if _ENV_VAR_NAME_RE.match(raw):
            return _resolve_named_token(raw, "CLI --token")
        return None, (
            "Error: --token value is neither a valid Telegram Bot Token "
            "(`<digits>:<alphanumeric...>`) nor a valid environment variable name. / "
            "錯誤：--token 的值既不符合 Telegram Bot Token 格式，也不是有效的環境變數名稱。"
        )

    raw = os.environ.get(_BOT_TOKEN_ENV)
    if raw is None or not raw.strip():
        return None, MISSING_BOT_TOKEN
    raw = raw.strip()
    placeholder_name = _extract_env_placeholder(raw)
    if placeholder_name is not None:
        return _resolve_named_token(placeholder_name, _BOT_TOKEN_ENV)
    if _has_placeholder(raw):
        return None, _placeholder_error(
            _BOT_TOKEN_ENV, "MY_TELEGRAM_BOT_TOKEN"
        )
    if not _BOT_TOKEN_RE.match(raw):
        return None, (
            f"Error: {_BOT_TOKEN_ENV} does not match Telegram Bot Token format "
            "(`<digits>:<alphanumeric...>`). / "
            f"錯誤：{_BOT_TOKEN_ENV} 不符合 Telegram Bot Token 格式。"
        )
    return raw, None


def get_default_chat_id() -> Optional[str]:
    """取得預設 chat_id（CLI --chat-id 優先於 TELEGRAM_DEFAULT_CHAT_ID）。

    兩端空白會去除；空白字串視為未設定（CLI 若明確傳入空白，視為空值而非回退環境變數）。
    """
    raw = (
        _CLI_DEFAULT_CHAT_ID
        if _CLI_DEFAULT_CHAT_ID is not None
        else os.environ.get(_DEFAULT_CHAT_ID_ENV)
    )
    if raw is None:
        return None
    raw = raw.strip()
    return raw or None


def get_allowed_chat_ids() -> Optional[str]:
    """取得聊天室白名單（CLI --allowed-chat-ids 優先於環境變數）。"""
    if _CLI_ALLOWED_CHAT_IDS is not None:
        return _CLI_ALLOWED_CHAT_IDS
    return os.environ.get(_ALLOWED_CHAT_IDS_ENV)


def get_allowed_user_ids() -> Optional[str]:
    """取得使用者白名單（CLI --allowed-user-ids 優先於環境變數）。"""
    if _CLI_ALLOWED_USER_IDS is not None:
        return _CLI_ALLOWED_USER_IDS
    return os.environ.get(_ALLOWED_USER_IDS_ENV)

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
VIDEO_EXTS = {".mp4", ".avi", ".mkv", ".mov", ".webm"}

# 本伺服器固定呼叫 https://api.telegram.org，因此採用官方 Bot API 上傳上限。
PHOTO_MAX_BYTES = 10 * 1024 * 1024  # sendPhoto 單檔上限
FILE_MAX_BYTES = 50 * 1024 * 1024  # sendDocument / sendVideo / sendAudio / sendVoice 單檔上限
ALBUM_MAX_BYTES = 50 * 1024 * 1024  # sendMediaGroup 整組檔案總和上限
CALLBACK_DATA_MAX_BYTES = 64  # inline 按鈕 callback_data 上限（UTF-8 位元組）

# 超過上限或空檔案時一併回傳的處置指引：避免 agent 反覆重試同一個檔案。
LOCAL_FILE_FIX_HINT = (
    "Do not retry the same file. Compress it, split it into smaller parts, or "
    "upload it to cloud storage and send the link instead. / "
    "請勿重試同一個檔案：請先壓縮、切割，或上傳到雲端硬碟後改傳連結。"
)

MISSING_CHAT_ID = "Error: Missing chat_id / 錯誤：缺少目標 chat_id"
MISSING_ALLOWED_CHAT_IDS = (
    "Error: TELEGRAM_ALLOWED_CHAT_IDS is not set. / 錯誤：尚未設定 "
    "TELEGRAM_ALLOWED_CHAT_IDS。請在 MCP 設定檔 env 區塊加入 "
    "TELEGRAM_ALLOWED_CHAT_IDS=你的_CHAT_ID（多個以逗號分隔，如 "
    "123456789,-1001234567890），重啟 MCP 伺服器後再呼叫接收工具。\n"
    "Action required: add TELEGRAM_ALLOWED_CHAT_IDS to the MCP server env "
    "and restart the server before calling get_updates / wait_for_reply. / "
    "請提示使用者補上 TELEGRAM_ALLOWED_CHAT_IDS 後重試。"
)
MISSING_BOT_TOKEN = (
    "Error: TELEGRAM_BOT_TOKEN is not set. / 錯誤：未設定 TELEGRAM_BOT_TOKEN"
)


class InlineButton(BaseModel):
    text: str = Field(
        ...,
        description="Button label text / 按鈕顯示文字",
    )
    url: Optional[str] = Field(
        None,
        description="URL opened when clicked / 點擊後開啟的外部網址",
    )
    callback_data: Optional[str] = Field(
        None,
        description=(
            "Data sent back to the bot / 點擊後回傳機器人的資料字串"
            "（未提供時同 text；超過 64 位元組會安全截斷）"
        ),
    )


def _truncate_utf8(value: str, limit: int = CALLBACK_DATA_MAX_BYTES) -> str:
    """把字串截到不超過指定 UTF-8 位元組上限，且不切斷多位元組字元。"""
    encoded = value.encode("utf-8")
    if len(encoded) <= limit:
        return value
    truncated = encoded[: max(0, limit)]
    while truncated:
        try:
            return truncated.decode("utf-8")
        except UnicodeDecodeError:
            # 尾端正好落在多位元組字元中間，去掉被截斷的最後一個位元組再試
            truncated = truncated[:-1]
    return ""


class _InvalidButton(ValueError):
    pass


def _validate_keyboard(func):
    @wraps(func)
    async def checked(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except _InvalidButton as exc:
            return f'Error: {exc}'
    return checked


def _build_reply_markup(
    inline_buttons: Optional[List[List[Union[str, InlineButton]]]] = None,
    remove_keyboard: bool = False,
) -> Optional[str]:
    """統整建構 Telegram 的 reply_markup JSON 字串。

    inline_buttons 每個按鈕可傳 InlineButton 物件，或直接傳字串簡寫
    （文字與 callback_data 同值）；callback_data 一律檢查 64 位元組上限，
    超長時以不切斷多位元組字元的方式截斷，避免 Telegram 直接回錯。
    Telegram 一則訊息僅能帶一種 reply_markup，因此同時提供 inline_buttons
    與 remove_keyboard 時以 inline_buttons 為優先。
    """
    if inline_buttons:
        keyboard = []
        originals = {}
        for row in inline_buttons:
            row_btns = []
            for btn in row:
                if not isinstance(btn, str) and btn.url:
                    item = {'text': btn.text, 'url': btn.url}
                else:
                    label = btn if isinstance(btn, str) else btn.text
                    raw = label if isinstance(btn, str) else btn.callback_data or label
                    data = _truncate_utf8(raw)
                    if not data.strip():
                        raise _InvalidButton('Callback data cannot be blank.')
                    if originals.setdefault(data, raw) != raw:
                        raise _InvalidButton('Different actions share the first 64 bytes. Use distinct short callback_data values.')
                    item = {'text': label, 'callback_data': data}
                row_btns.append(item)
            keyboard.append(row_btns)
        return json.dumps({"inline_keyboard": keyboard})

    if remove_keyboard:
        return json.dumps({"remove_keyboard": True})

    return None


def _format_mb(num_bytes: int) -> str:
    """把位元組數換算成易讀的 MB 字串（保留兩位小數）。"""
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def _check_local_file(
    file_path: str, label_en: str, label_zh: str, limit_bytes: int
) -> Optional[str]:
    """檢查本機檔案存在、為一般檔案、非空且不超過指定的上傳上限。

    回傳雙語錯誤字串；通過時回傳 None。上傳前先擋掉必然失敗的檔案，
    避免把整個檔案讀進記憶體後才被 Telegram 拒絕。
    """
    path = Path(file_path)
    if not path.exists():
        return (
            f"Error: {label_en} not found: {file_path} / "
            f"錯誤：找不到{label_zh} {file_path}"
        )
    if not path.is_file():
        return (
            f"Error: Not a regular file: {file_path} / "
            f"錯誤：路徑不是一般檔案 {file_path}"
        )
    try:
        size = path.stat().st_size
    except OSError as exc:
        return (
            f"Error: Cannot read {label_en} size: {file_path} ({exc}) / "
            f"錯誤：無法讀取{label_zh}大小 {file_path}（{exc}）"
        )
    if size <= 0:
        return (
            f"Error: {label_en} is empty (0 bytes): {file_path} / "
            f"錯誤：{label_zh}是空檔案（0 bytes） {file_path}\n{LOCAL_FILE_FIX_HINT}"
        )
    if size > limit_bytes:
        return (
            f"Error: {label_en} too large: {file_path} is {_format_mb(size)}, "
            f"limit is {_format_mb(limit_bytes)} / "
            f"錯誤：{label_zh}過大 {file_path} 為 {_format_mb(size)}，"
            f"上限為 {_format_mb(limit_bytes)}\n{LOCAL_FILE_FIX_HINT}"
        )
    return None


async def _execute_post(
    endpoint: str, payload: dict, files: Optional[dict] = None, *,
    sent_ids: Optional[List[int]] = None, retry_limit: bool = False,
) -> str:
    """發送請求至 Telegram API 並回傳標準結果。"""
    token, token_err = resolve_bot_token()
    if not token:
        return token_err or MISSING_BOT_TOKEN

    url = f"https://api.telegram.org/bot{token}/{endpoint}"
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            if files:
                resp = await client.post(url, data=payload, files=files)
            else:
                resp = await client.post(url, json=payload)
                if retry_limit and resp.status_code == 429:
                    delay = resp.json().get('parameters', {}).get('retry_after')
                    if type(delay) is int and 0 < delay <= 30:
                        await asyncio.sleep(delay)
                        resp = await client.post(url, json=payload)

            result = resp.json()
            if resp.status_code == 200 and result.get("ok"):
                raw_result = result.get("result")
                # sendChatAction、answerCallbackQuery 等回傳 true，僅文字/檔案類回傳物件
                if isinstance(raw_result, dict):
                    message_id = raw_result.get("message_id")
                    if sent_ids is not None and isinstance(message_id, int):
                        sent_ids.append(message_id)
                    return (
                        f"Success ({endpoint}), message ID: {message_id}"
                        if message_id
                        else f"Success ({endpoint})"
                    )
                return f"Success ({endpoint})"
            error_text = result.get("description", resp.text)
            return f"Telegram API Error ({endpoint}): {_redact_token(str(error_text), token)}"
        except Exception as e:
            return f"Connection Error ({endpoint}): {_redact_token(str(e), token)}"


# =====================================================================
# 接收層（getUpdates 長輪詢，不使用 webhook）
# =====================================================================

ReceiveType = Literal["message", "callback_query", "poll_answer"]

_ALLOWED_UPDATES = ["message", "callback_query", "poll_answer"]

# 自動應答 callback_query 時送出的通用提示（消除手動應答超窗競態）
AUTO_ANSWER_TEXT = "✓ Received"


def _parse_id_list(raw: Optional[str]) -> List[str]:
    """把逗號分隔的 ID 字串解析成字串清單（保留負號，去除空白）。"""
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def _state_file() -> Path:
    """取得 offset 持久化檔案路徑；預設寫在使用者暫存目錄。"""
    state_dir = os.environ.get("TELEGRAM_STATE_DIR")
    base = (
        Path(state_dir)
        if state_dir
        else Path(tempfile.gettempdir()) / "mcp-telegram-agent"
    )
    token, _ = resolve_bot_token()
    if not token:
        raise ValueError("Bot identity unavailable")
    identity = hashlib.sha256(token.partition(":")[0].encode()).hexdigest()[:24]
    return base / f"updates_state_{identity}.json"


def _load_offset() -> int:
    """讀取上次處理到的 update_id；檔案不存在或格式異常時回 0。"""
    try:
        path = _state_file()
        data = json.loads(path.read_text(encoding="utf-8"))
        value = data.get("offset") if isinstance(data, dict) else None
        if type(value) is not int or value < 0:
            raise ValueError("Invalid offset")
        return value
    except FileNotFoundError:
        return 0
    except (OSError, ValueError) as exc:
        logging.warning("Cannot read update state (%s); restarting at 0", type(exc).__name__)
        return 0


def _save_offset(offset: int) -> None:
    """把最新 offset 寫回狀態檔，避免 MCP 重啟後重複讀取舊訊息。"""
    tmp = None
    try:
        path = _state_file()
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False, encoding='utf-8') as f:
            tmp = Path(f.name)
            json.dump({"offset": offset}, f)
        tmp.replace(path)
    except (OSError, ValueError) as exc:
        logging.warning("Cannot save update state (%s); updates may repeat", type(exc).__name__)
        if tmp:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                logging.warning("Cannot remove temporary update state")


def _normalize_update(update: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """把 Telegram update 原始物件歸一化成單一格式。

    回傳 dict 一律含：type、update_id、chat_id、user_id、text、payload。
    不屬於三種支援型別時回 None。
    """
    update_id = update.get("update_id")
    if update_id is None:
        return None

    if "message" in update and isinstance(update["message"], dict):
        msg = update["message"]
        chat = msg.get("chat", {})
        return {
            "type": "message",
            "update_id": update_id,
            "chat_id": chat.get("id"),
            "user_id": (msg.get("from") or {}).get("id"),
            "text": msg.get("text") or msg.get("caption") or "",
            "payload": {
                "message_id": msg.get("message_id"),
                "reply_to_message_id": (msg.get("reply_to_message") or {}).get("message_id"),
                "date": msg.get("date"),
            },
        }

    if "callback_query" in update and isinstance(update["callback_query"], dict):
        cb = update["callback_query"]
        msg = cb.get("message") or {}
        chat = msg.get("chat") or {}
        return {
            "type": "callback_query",
            "update_id": update_id,
            "chat_id": chat.get("id"),
            "user_id": (cb.get("from") or {}).get("id"),
            "text": cb.get("data") or "",
            "payload": {
                "callback_query_id": cb.get("id"),
                "message_id": msg.get("message_id"),
            },
        }

    if "poll_answer" in update and isinstance(update["poll_answer"], dict):
        pa = update["poll_answer"]
        return {
            "type": "poll_answer",
            "update_id": update_id,
            "chat_id": None,  # poll_answer 沒有 chat_id，僅能以 user_id 或 poll_id 對應
            "user_id": (pa.get("user") or {}).get("id"),
            "text": "",
            "payload": {
                "poll_id": pa.get("poll_id"),
                "option_ids": pa.get("option_ids"),
            },
        }

    return None


def _filter_updates(
    normalized: List[Dict[str, Any]],
    allowed_chat_ids: List[str],
    allowed_user_ids: List[str],
    wanted_types: List[str],
    chat_id_hint: Optional[str],
) -> List[Dict[str, Any]]:
    """依白名單（聊天室／使用者）與型別過濾歸一化後的更新。

    語意為「已設定的名單中，至少一個命中即放行」（OR）：
    - 僅設 chat 名單 → 只依 chat_id 過濾；
    - 僅設 user 名單 → 只依 user_id 過濾；
    - 兩份都設 → 任一命中即放行（未設定的名單不參與判定）。
    兩者皆未設定時不過濾（由 _validate_receive_env 擋下此情況）。
    poll_answer 沒有 chat_id，無法與 chat 名單比對；僅設 chat 名單時
    其不受 chat 名單影響，需靠 user 名單過濾。
    """
    result: List[Dict[str, Any]] = []
    for item in normalized:
        if item["type"] not in wanted_types:
            continue
        chat_id = item.get("chat_id")
        user_id = item.get("user_id")
        evaluable = 0  # 已設定且可與此事件比對的名單數
        passed = 0  # 其中命中的名單數
        for allowed, id_val in (
            (allowed_chat_ids, chat_id),
            (allowed_user_ids, user_id),
        ):
            if not allowed or id_val is None:
                continue  # 名單未設定或事件無此維度 ID，皆不適用
            evaluable += 1
            if str(id_val) in allowed:
                passed += 1
        # 有可評估名單時必須命中其一；完全無法評估時放行
        if evaluable and not passed:
            continue
        if chat_id_hint and chat_id is not None and str(chat_id) != chat_id_hint:
            continue
        result.append(item)
    return result


class PollError(str):
    def __new__(cls, message: str, code: int, retry_after: int = 0):
        error = super().__new__(cls, message)
        error.code = code if isinstance(code, int) else 502
        error.retry_after = retry_after if isinstance(retry_after, int) else 0
        return error


async def _get_updates_once(
    offset: int,
    timeout_s: int,
    allowed_updates: List[str],
) -> tuple[Optional[List[Dict[str, Any]]], Optional[PollError]]:
    """呼叫一次 getUpdates；回傳原始 updates 清單與結構化錯誤。

    長輪詢 timeout 上限 50 秒（Telegram API 限制）。
    """
    token, token_err = resolve_bot_token()
    if not token:
        return None, PollError(token_err or MISSING_BOT_TOKEN, 401)

    url = f"https://api.telegram.org/bot{token}/getUpdates"
    payload = {
        "offset": offset if offset > 0 else None,
        "timeout": min(timeout_s, 50),
        "allowed_updates": allowed_updates,
    }
    payload = {k: v for k, v in payload.items() if v is not None}

    try:
        async with httpx.AsyncClient(timeout=timeout_s + 10.0) as client:
            resp = await client.post(url, json=payload)
    except Exception as exc:
        return None, PollError(f"Connection Error (getUpdates): {_redact_token(str(exc), token)}", 0)
    try:
        result = resp.json()
    except ValueError:
        result = None
    if not isinstance(result, dict):
        result = {}
    if resp.status_code == 200 and result.get('ok') and isinstance(result.get('result'), list):
        return result['result'], None
    code = result.get('error_code') or resp.status_code
    params = result.get('parameters') or {}
    delay = params.get('retry_after', 0) if isinstance(params, dict) else 0
    desc = _redact_token(str(result.get('description', 'Invalid response')), token)
    return None, PollError(f"Telegram API Error (getUpdates, {code}): {desc}", code, delay)


async def _inspect(method: str, chat_id: Optional[str] = None) -> dict:
    token, _ = resolve_bot_token()
    if not token:
        return {'ok': False, 'code': 'TOKEN_CONFIGURATION'}
    if method == 'getChat' and not chat_id:
        return {'ok': False, 'code': 'MISSING_CHAT_ID'}
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            resp = await client.post(f'https://api.telegram.org/bot{token}/{method}',
                                     json={'chat_id': chat_id} if chat_id else {})
        data = resp.json()
    except httpx.RequestError:
        return {'ok': False, 'code': 'NETWORK_ERROR'}
    except ValueError:
        return {'ok': False, 'code': 'INVALID_RESPONSE'}
    if not isinstance(data, dict):
        return {'ok': False, 'code': 'INVALID_RESPONSE'}
    if not data.get('ok') or resp.status_code != 200:
        status = data.get('error_code', resp.status_code)
        code = {401: 'INVALID_BOT_TOKEN', 403: 'FORBIDDEN', 429: 'RATE_LIMITED'}.get(status, 'API_ERROR')
        if method == 'getChat' and status == 400:
            code = 'CHAT_UNAVAILABLE'
        return {'ok': False, 'code': code}
    result = data.get('result')
    if not isinstance(result, dict) or (method != 'getWebhookInfo' and not result.get('id')):
        return {'ok': False, 'code': 'INVALID_RESPONSE'}
    if method == 'getWebhookInfo':
        return {'ok': True, 'active': bool(result.get('url'))}
    fields = ('id', 'username', 'first_name', 'can_join_groups', 'can_read_all_group_messages') if method == 'getMe' else ('id', 'type', 'title', 'first_name', 'username')
    return {'ok': True, **{k: result[k] for k in fields if k in result}}


@mcp.tool()
async def get_bot_info() -> str:
    """Check the configured bot's identity and capabilities without sending a message."""
    return json.dumps(await _inspect('getMe'), ensure_ascii=False)


@mcp.tool()
async def get_chat_info(chat_id: Optional[str] = None) -> str:
    """Look up the specified or default chat. Successful lookup does not verify delivery."""
    return json.dumps(await _inspect('getChat', chat_id or get_default_chat_id()), ensure_ascii=False)


@mcp.tool()
async def check_connection(chat_id: Optional[str] = None) -> str:
    """Diagnose bot, chat, allowlists, offset storage and webhook without sending or polling."""
    bot = await _inspect('getMe')
    target = chat_id or get_default_chat_id()
    chats = _parse_id_list(get_allowed_chat_ids())
    users = _parse_id_list(get_allowed_user_ids())
    scope = _receive_scope()
    receive = {'configured': bool(chats or users), 'chat_allowlist_count': len(chats),
               'user_allowlist_count': len(users), 'scope': scope if scope in ('default', 'allowlist') else None}
    errors, warnings, suggestions = [], [], []
    for kind, ids, pattern in [('CHAT', chats, r'-?[1-9][0-9]*'), ('USER', users, r'[1-9][0-9]*')]:
        if any(not re.fullmatch(pattern, value) for value in ids):
            warnings.append(f'INVALID_{kind}_ALLOWLIST')
            suggestions.append(f'Check TELEGRAM_ALLOWED_{kind}_IDS for nonnumeric IDs or unresolved placeholders.')
        if len(set(ids)) != len(ids):
            warnings.append(f'DUPLICATE_{kind}_IDS')
    if scope == 'default' and target and chats and target not in chats and not users:
        warnings.append('CHAT_OUTSIDE_ALLOWLIST')
        suggestions.append('Use an allowed numeric chat_id when receiving messages.')
    chat = {'configured': bool(target), 'accessible': None}
    if not bot['ok']:
        errors.append(bot['code'])
        suggestions.append('Verify the configured token with BotFather.' if bot['code'] in ('INVALID_BOT_TOKEN', 'TOKEN_CONFIGURATION') else 'Check connectivity and retry later.')
    else:
        if target:
            info = await _inspect('getChat', target)
            if info['ok']:
                chat.update(info, accessible=True)
            else:
                errors.append(info['code'])
                if info['code'] in ('CHAT_UNAVAILABLE', 'FORBIDDEN'):
                    chat['accessible'] = False
                suggestions.append('Check the chat ID and bot membership or send /start in private.')
        else:
            warnings.append('MISSING_CHAT_ID')
            suggestions.append('Set TELEGRAM_DEFAULT_CHAT_ID or pass chat_id.')
        webhook = await _inspect('getWebhookInfo')
        receive['webhook_active'] = webhook.get('active')
        if not webhook['ok']:
            warnings.append('WEBHOOK_CHECK_FAILED')
        elif webhook['active']:
            warnings.append('WEBHOOK_ACTIVE')
            suggestions.append('Use a dedicated polling bot if you need to receive updates.')
        try:
            path = _state_file()
            pending = _deferred.get(path, {})
            receive['deferred'] = _queue_info(pending)
            if len(pending) >= _QUEUE_LIMIT:
                warnings.append('DEFERRED_QUEUE_FULL')
                suggestions.append('Drain deferred chats with get_updates(mark_read=True).')
            parent = path.parent if path.parent.exists() else path.parent.parent
            if not parent.is_dir() or not os.access(parent, os.W_OK) or (path.exists() and not path.is_file()):
                warnings.append('CHECK_STATE_DIRECTORY')
        except OSError:
            warnings.append('CHECK_STATE_DIRECTORY')
    if not receive['configured']:
        warnings.append('RECEIVE_DISABLED')
        suggestions.append('Set an allowlist only if replies are needed.')
    if not receive['scope']:
        errors.append('INVALID_RECEIVE_SCOPE')
        suggestions.append('Use default or allowlist for TELEGRAM_RECEIVE_SCOPE.')
    return json.dumps({'ok': not errors, 'status': 'error' if errors else 'warning' if warnings else 'healthy',
                       'token': {'configured': bool(_CLI_TOKEN or os.getenv(_BOT_TOKEN_ENV)),
                                 'valid': True if bot['ok'] else False if bot['code'] == 'INVALID_BOT_TOKEN' else None},
                       'bot': bot, 'chat': chat, 'receive': receive,
                       'delivery': {'verified': False, 'test_message_sent': False},
                       'errors': errors, 'warnings': warnings, 'suggestions': suggestions}, ensure_ascii=False)


def _receive_scope() -> str:
    return os.getenv('TELEGRAM_RECEIVE_SCOPE', 'default').strip().lower() or 'default'


def _receive_chat(chat_id: Optional[str]) -> Optional[str]:
    return chat_id or (get_default_chat_id() if _receive_scope() == 'default' else None)


def _validate_receive_env() -> Optional[str]:
    """接收工具的前置檢查：回傳錯誤訊息或 None（通過）。"""
    _token, token_err = resolve_bot_token()
    if token_err:
        return token_err
    if _receive_scope() not in ('default', 'allowlist'):
        return 'Error: TELEGRAM_RECEIVE_SCOPE must be default or allowlist.'
    if not _parse_id_list(get_allowed_chat_ids()) and not _parse_id_list(
        get_allowed_user_ids()
    ):
        return MISSING_ALLOWED_CHAT_IDS
    return None


_QUEUE_LIMIT = 100
_deferred: Dict[Path, Dict[int, dict]] = {}
_receive_locks = WeakValueDictionary()
_wait_deadline = ContextVar('wait_deadline', default=None)


def _queue_info(queue):
    return {'count': len(queue), 'capacity': _QUEUE_LIMIT,
            'types': sorted({item['type'] for item in queue.values()}),
            'chat_ids': sorted({str(item['chat_id']) for item in queue.values() if item['chat_id'] is not None})}


def _serialize_receive(func):
    # Keep the read/poll/commit transaction together for each bot in this MCP server.
    params = signature(func)

    @wraps(func)
    async def receive(*args, **kwargs):
        error = _validate_receive_env()
        if error:
            return error
        lock = _receive_locks.setdefault(_state_file(), asyncio.Lock())
        if 'timeout' not in params.parameters:
            async with lock:
                return await func(*args, **kwargs)
        bound = params.bind(*args, **kwargs)
        bound.apply_defaults()
        timeout = max(1, bound.arguments['timeout'])
        deadline = asyncio.get_running_loop().time() + timeout
        try:
            await asyncio.wait_for(lock.acquire(), timeout)
        except asyncio.TimeoutError:
            return f'Timeout: receiver busy for {timeout}s.'
        key = _wait_deadline.set(deadline)
        try:
            return await func(*args, **kwargs)
        finally:
            _wait_deadline.reset(key)
            lock.release()
    return receive


def _buffered(chats, users, types, hint, limit, consume, predicate=None):
    queue = _deferred.get(_state_file(), {})
    eligible = _filter_updates(list(queue.values()), chats, users, types, hint)
    items = [i for i in eligible if predicate is None or predicate(i)][:max(1, limit)]
    if consume:
        for item in items:
            del queue[item['update_id']]
    return items


async def _reply_batch(items, offset, answer):
    if answer:
        await _auto_answer_callbacks(items)
    return json.dumps({'count': len(items), 'next_offset': offset, 'updates': items},
                      ensure_ascii=False, indent=2)


@mcp.tool()
@_serialize_receive
async def get_updates(
    chat_id: Optional[str] = None,
    types: Optional[List[ReceiveType]] = None,
    limit: int = 20,
    mark_read: bool = True,
    auto_answer: bool = True,
) -> str:
    """Fetch pending user updates (messages, button clicks, poll answers) once without waiting.

    一次性拉取待處理的更新並歸一化回傳，不等待新訊息。
    chat_id 未傳時依 TELEGRAM_RECEIVE_SCOPE 決定是否限定預設聊天室；未設定白名單時回傳設定提示。
    types 可選 message、callback_query、poll_answer，預設全部。
    mark_read=False 時不移動 offset，同一批訊息下次仍會回傳（預設會讀取並推進）。
    auto_answer=True（預設，僅 mark_read=True 時生效）時，回傳的 callback_query
    會當下立即以通用提示應答，payload 標記 auto_answered=True，消除取回後
    手動應答超過有效窗口（query is too old）的競態；應答失敗時改標記
    auto_answer_error，不影響更新回傳。需要自訂提示文字、show_alert 或 url
    時設 auto_answer=False，改以 answer_callback_query 手動應答。
    limit 只限制單次回傳筆數：offset 僅推進到實際回傳的最後一筆，
    截斷的其餘符合項目會留待下次呼叫（因此其應答也延後到下一頁取回時）；
    無符合項時整批消耗（含白名單外與 types 以外的更新）以免積壓堆積——
    offset 為單一串流，無法單獨保留某個型別或某間聊天室的更新。
    注意：首次呼叫（尚無狀態檔）時 Telegram 會回傳全部未確認的 pending
    updates，且 mark_read 預設 true 會將其讀取推進；若不想消耗歷史積壓，
    第一次呼叫請先以 mark_read=False 預覽。
    """
    allowed_chat_ids = _parse_id_list(get_allowed_chat_ids())
    allowed_user_ids = _parse_id_list(get_allowed_user_ids())
    wanted_types = types or ["message", "callback_query", "poll_answer"]
    chat_hint = _receive_chat(chat_id)

    offset = _load_offset()
    buffered = _buffered(allowed_chat_ids, allowed_user_ids, wanted_types, chat_hint,
                         limit, mark_read)
    if buffered:
        return await _reply_batch(buffered, offset, mark_read and auto_answer)
    raw_updates, err = await _get_updates_once(
        offset=offset, timeout_s=2, allowed_updates=_ALLOWED_UPDATES
    )
    if err:
        return str(err)

    normalized: List[Dict[str, Any]] = []
    max_id = offset
    for u in raw_updates:
        if not isinstance(u, dict) or type(u.get('update_id')) is not int or u['update_id'] < offset:
            continue
        max_id = max(max_id, u['update_id'] + 1)
        item = _normalize_update(u)
        if item:
            normalized.append(item)

    filtered = _filter_updates(
        normalized, allowed_chat_ids, allowed_user_ids, wanted_types, chat_hint
    )
    filtered = filtered[: max(1, limit)]

    next_offset = offset
    if mark_read:
        if filtered:
            # offset 只推進到實際回傳的最後一筆：limit 截斷的其餘符合
            # 項目留待下次呼叫，不會因截斷而被靜默消耗；其前的非符合
            # 項與不支援型別會依 Telegram offset 語意一併確認
            next_offset = max(item["update_id"] for item in filtered) + 1
            _save_offset(next_offset)
        else:
            # 無符合項時整批消耗，避免白名單外訊息無限堆積
            _save_offset(max_id)
            next_offset = max_id

    if not filtered:
        return (
            f"No pending updates matching filter. / 沒有符合條件的待處理更新"
            f"（offset={next_offset}）"
        )

    return await _reply_batch(filtered, next_offset, mark_read and auto_answer)


@mcp.tool()
@_serialize_receive
async def wait_for_reply(
    chat_id: Optional[str] = None,
    types: Optional[List[ReceiveType]] = None,
    timeout: int = 25,
    poll_interval: int = 2,
    auto_answer: bool = True,
    target_message_id: Optional[int] = None,
    user_id: Optional[str] = None,
    callback_data: Optional[str] = None,
    answer_deferred: bool = False,
) -> str:
    """Wait for the next user reply (message, button click, or poll answer) via long polling.

    target_message_id matches a direct reply or a button on that message in a numeric chat.
    user_id and callback_data are exact additional filters. Targeted waits defer up to
    100 other allowed events per bot in this process for get_updates or another wait.
    Set answer_deferred=True with auto_answer=True to acknowledge buffered clicks immediately.

    長輪詢等待使用者下一則回覆（訊息／按鈕點擊／投票作答）。
    連續長輪詢（每段最長 10 秒）直到 timeout 秒內出現符合項目或逾時；
    poll_interval 僅用於網路錯誤後的退避等待（至少 1 秒），正常情況下不會隔段輪詢。
    auto_answer=True（預設）時，回傳的 callback_query 會當下立即以通用提示
    應答，payload 標記 auto_answered=True，不需也切勿再用 answer_callback_query
    重複應答（將收到 query is too old）；應答失敗時改標記 auto_answer_error。
    需要自訂提示文字、show_alert 或 url 時設 auto_answer=False。
    未設定白名單時回傳設定提示，請 AI 提醒使用者補上 TELEGRAM_ALLOWED_CHAT_IDS 後重啟。
    注意：
    - 首次呼叫（尚無狀態檔）時會先撈回全部 pending updates，最舊的先被
      比對回傳；建議先以 get_updates(mark_read=False) 預覽確認沒有積壓。
    - 未指定精準條件時，types 以外的更新仍會被讀取推進；
      若等待訊息期間按鈕被點擊，該 callback_query 會被消耗而不回傳，
      需要接收點擊事件時請讓 types 涵蓋 callback_query。
    """
    allowed_chat_ids = _parse_id_list(get_allowed_chat_ids())
    allowed_user_ids = _parse_id_list(get_allowed_user_ids())
    wanted_types = types or ["message", "callback_query", "poll_answer"]
    chat_hint = _receive_chat(chat_id)
    precise = any(v is not None for v in (target_message_id, user_id, callback_data))
    if target_message_id is not None:
        if target_message_id <= 0 or not re.fullmatch(r'-?[0-9]+', chat_hint or ''):
            return 'Error: target_message_id requires a positive message ID and numeric chat_id.'
        if not {'message', 'callback_query'}.intersection(wanted_types):
            return 'Error: target_message_id cannot match poll answers.'
    if callback_data is not None and 'callback_query' not in wanted_types:
        return 'Error: callback_data requires callback_query in types.'

    def matches(item):
        if user_id is not None and str(item['user_id']) != user_id:
            return False
        if callback_data is not None and (item['type'] != 'callback_query' or item['text'] != callback_data):
            return False
        if target_message_id is None:
            return True
        field = 'reply_to_message_id' if item['type'] == 'message' else 'message_id'
        return str(item['chat_id']) == chat_hint and item['payload'].get(field) == target_message_id

    deadline = _wait_deadline.get()

    offset = _load_offset()
    buffered = _buffered(allowed_chat_ids, allowed_user_ids, wanted_types, chat_hint, 1, True, matches)
    if buffered:
        return await _reply_batch(buffered, offset, auto_answer)
    queue = _deferred.setdefault(_state_file(), {}) if precise else None
    last_error = None
    backoff = max(1, poll_interval)
    while True:
        remaining = deadline - asyncio.get_event_loop().time()
        if remaining <= 0:
            if last_error:
                return str(last_error)
            return (
                f"Timeout: no matching reply within {timeout}s. / "
                f"逾時：{timeout} 秒內未收到符合的回覆"
            )

        slice_s = min(max(1, int(remaining)), 10)
        try:
            raw_updates, err = await asyncio.wait_for(_get_updates_once(
                offset=offset, timeout_s=slice_s, allowed_updates=_ALLOWED_UPDATES
            ), timeout=remaining)
        except asyncio.TimeoutError:
            continue
        last_error = err
        if err:
            if err.code not in (0, 429) and err.code < 500:
                return str(err)
            delay = max(backoff, err.retry_after)
            if delay >= deadline - asyncio.get_running_loop().time():
                return str(err)
            await asyncio.sleep(delay)
            backoff = min(backoff * 2, 30)
            continue

        backoff = max(1, poll_interval)
        for u in raw_updates:
            if not isinstance(u, dict) or type(u.get('update_id')) is not int:
                continue
            if u['update_id'] < offset:
                continue
            offset = max(offset, u['update_id'] + 1)
            item = _normalize_update(u)
            if not item:
                continue
            matched = _filter_updates(
                [item], allowed_chat_ids, allowed_user_ids, wanted_types, chat_hint
            )
            if matched and matches(item):
                _save_offset(offset)
                return await _reply_batch(matched, offset, auto_answer)
            if queue is not None and _filter_updates(
                [item], allowed_chat_ids, allowed_user_ids, _ALLOWED_UPDATES, None
            ):
                if len(queue) >= _QUEUE_LIMIT:
                    _save_offset(u['update_id'])
                    return 'Deferred queue full. Drain with get_updates: ' + json.dumps(_queue_info(queue))
                queue[u['update_id']] = item
                if auto_answer and answer_deferred and item['type'] == 'callback_query':
                    _save_offset(offset)
                    await _auto_answer_callbacks([item])
        # 這批沒有符合者，offset 已推進，存檔避免重複讀取
        _save_offset(offset)


async def _post_answer_callback(callback_query_id: str, text: str = "") -> str:
    """answerCallbackQuery 的底層 POST（供手動工具與自動應答共用）。"""
    return await _execute_post(
        "answerCallbackQuery",
        {
            "callback_query_id": callback_query_id,
            "show_alert": False,
            "cache_time": 0,
            "text": text,
        },
    )


async def _auto_answer_callbacks(items: List[Dict[str, Any]]) -> None:
    """對回傳的 callback_query 事件立即自動應答，消除取回後的計時競態。

    Telegram 的 callback_query 應答僅有數秒到數十秒有效窗口，取回後再
    手動應答經常已超窗（query is too old）。此函式在回傳前當下應答，
    並把結果記錄到 payload：成功為 auto_answered=True，失敗為
    auto_answer_error=<原因>；任何應答失敗都不會阻斷更新本身回傳。
    """
    for item in items:
        if item.get("type") != "callback_query" or item['payload'].get('auto_answered'):
            continue
        cb_id = (item.get("payload") or {}).get("callback_query_id")
        if not cb_id:
            continue
        try:
            result = await _post_answer_callback(str(cb_id), AUTO_ANSWER_TEXT)
        except Exception as exc:  # 防禦性：應答失敗不得影響 updates 回傳
            item["payload"]["auto_answer_error"] = type(exc).__name__
            continue
        if result.startswith("Success"):
            item['payload'].pop('auto_answer_error', None)
            item["payload"]["auto_answered"] = True
        else:
            item["payload"]["auto_answer_error"] = result[:200]


@mcp.tool()
async def answer_callback_query(
    callback_query_id: str,
    text: str = "",
    show_alert: bool = False,
    url: Optional[str] = None,
    cache_time: int = 0,
) -> str:
    """Acknowledge a callback button press so the loading spinner on the button stops.

    對使用者點擊的行內按鈕回應，關閉按鈕上的載入動畫；text 可顯示小提示。
    callback_query_id 來自 get_updates / wait_for_reply 的 callback_query 事件。

    url 傳入時以開啟網址取代 text 提示（須為 http/https 開頭），
    並與 text 互斥（兩者不可同時傳入）；cache_time 為結果快取秒數
    （0-604800），預設 0。
    show_alert=True 時必須帶 text，否則回傳錯誤。
    注意：callback_query 只有數秒有效，get_updates / wait_for_reply 回傳後
    應立刻呼叫本工具；輪詢架構下若間隔過長會收到 query is too old，
    建議搭配 wait_for_reply 的長輪詢，或背景常駐輪詢並立即應答。
    """
    _token, token_err = resolve_bot_token()
    if token_err:
        return token_err
    if not callback_query_id or not str(callback_query_id).strip():
        return (
            "Error: callback_query_id is required. / "
            "錯誤：callback_query_id 為必填"
        )
    if len(text) > 200:
        return (
            "Error: text must be at most 200 characters. / "
            "錯誤：text 長度不可超過 200 字"
        )
    if show_alert and not text:
        return (
            "Error: text is required when show_alert is True. / "
            "錯誤：show_alert=True 時 text 為必填"
        )
    if text and url:
        return (
            "Error: text and url are mutually exclusive. / "
            "錯誤：text 與 url 不可同時傳入"
        )
    if url is not None and not str(url).startswith(("http://", "https://")):
        return (
            "Error: url must start with http:// or https:// / "
            "錯誤：url 須以 http:// 或 https:// 開頭"
        )
    if not 0 <= cache_time <= 604800:
        return (
            "Error: cache_time must be between 0 and 604800. / "
            "錯誤：cache_time 須介於 0 與 604800 之間"
        )

    payload: Dict[str, Any] = {
        "callback_query_id": callback_query_id,
        "show_alert": show_alert,
        "cache_time": cache_time,
    }
    if text:
        payload["text"] = text
    if url:
        payload["url"] = url
    return await _execute_post("answerCallbackQuery", payload)


# =====================================================================
# 1. 訊息與對話控制
# =====================================================================


@mcp.tool()
@_validate_keyboard
async def send_text_message(
    text: str,
    chat_id: Optional[str] = None,
    parse_mode: Literal["Markdown", "HTML", "Plain"] = "Markdown",
    disable_notification: bool = False,
    protect_content: bool = False,
    inline_buttons: Optional[List[List[Union[str, InlineButton]]]] = None,
    remove_keyboard: bool = False,
    auto_split: bool = True,
    show_part_numbers: bool = False,
) -> str:
    """Send Markdown (default), HTML or Plain text with optional silent mode, protection or buttons.

    Long text splits by default. Optional part numbers; buttons on the final part only.
    Multiple parts return JSON with message_ids, last_message_id and first failed part if any.

    發送文字訊息。支援 Markdown 與 HTML 格式解析、靜音推播、內容保護與行內按鈕。
    inline_buttons 為二維陣列（每列一列按鈕）；按鈕可傳 InlineButton 物件，
    或直接傳字串簡寫（文字與 callback_data 同值）。callback_data 未提供時
    同 text，超過 64 位元組會自動安全截斷。
    remove_keyboard=True 會移除使用者端殘留的底部鍵盤；因 Telegram 一則訊息
    僅能帶一種 reply_markup，同時提供 inline_buttons 時以 inline_buttons 為優先。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    payload: Dict[str, Any] = {
        "chat_id": target,
        "text": text,
        "parse_mode": parse_mode,
        "disable_notification": disable_notification,
        "protect_content": protect_content,
    }

    if parse_mode == 'Plain':
        del payload['parse_mode']
    markup = _build_reply_markup(inline_buttons, remove_keyboard)
    if auto_split and len(text) > 4096:
        try:
            parts = split_text(text, parse_mode, show_part_numbers)
        except ValueError as exc:
            return f'Error: {exc}'
        if len(parts) == 1:
            payload['text'] = parts[0]
            if markup:
                payload['reply_markup'] = markup
            return await _execute_post('sendMessage', payload)
        ids: List[int] = []
        report = {'total_parts': len(parts), 'message_ids': ids, 'ok': True}
        for index, part in enumerate(parts, 1):
            if index > 1:
                await asyncio.sleep(1)
            chunk = dict(payload, text=part)
            if markup and index == len(parts):
                chunk['reply_markup'] = markup
            result = await _execute_post('sendMessage', chunk, sent_ids=ids, retry_limit=True)
            if len(ids) != index:
                report.update(ok=False, failed_part=index, error=result)
                break
        report['last_message_id'] = ids[-1] if ids else None
        return json.dumps(report, ensure_ascii=False)
    if markup:
        payload["reply_markup"] = markup

    return await _execute_post("sendMessage", payload)


@mcp.tool()
async def send_chat_action(
    action: Literal[
        "typing",
        "upload_document",
        "upload_photo",
        "record_video",
        "upload_video",
        "record_voice",
        "upload_voice",
        "find_location",
    ] = "typing",
    chat_id: Optional[str] = None,
) -> str:
    """Broadcast ongoing bot status to the user (e.g., typing, uploading document, recording).

    向使用者廣播機器人當前的操作狀態，如打字中、上傳檔案中等。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    payload = {"chat_id": target, "action": action}
    return await _execute_post("sendChatAction", payload)


# =====================================================================
# 2. 本地實體檔案與各類媒體
# =====================================================================


@mcp.tool()
@_validate_keyboard
async def send_local_document(
    file_path: str,
    caption: str = "",
    chat_id: Optional[str] = None,
    parse_mode: Literal["Markdown", "HTML"] = "Markdown",
    disable_notification: bool = False,
    inline_buttons: Optional[List[List[Union[str, InlineButton]]]] = None,
) -> str:
    """Send any local file (code, reports, logs, zip, pdf) as a general document.

    傳送本機任何檔案給使用者，涵蓋程式碼、日誌、PDF 與壓縮檔等。
    單檔上限 50 MB；空檔案或超限會直接回傳錯誤而不上傳。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    check_err = _check_local_file(file_path, "File", "檔案", FILE_MAX_BYTES)
    if check_err:
        return check_err
    path = Path(file_path)

    payload: Dict[str, Any] = {
        "chat_id": target,
        "caption": caption,
        "parse_mode": parse_mode,
        "disable_notification": disable_notification,
    }

    markup = _build_reply_markup(inline_buttons=inline_buttons)
    if markup:
        payload["reply_markup"] = markup

    with open(path, "rb") as f:
        files = {"document": (path.name, f)}
        return await _execute_post("sendDocument", payload, files)


@mcp.tool()
@_validate_keyboard
async def send_local_photo(
    photo_path: str,
    caption: str = "",
    chat_id: Optional[str] = None,
    parse_mode: Literal["Markdown", "HTML"] = "Markdown",
    inline_buttons: Optional[List[List[Union[str, InlineButton]]]] = None,
) -> str:
    """Send a local image file as a full-preview photo.

    發送本機圖片檔案，以照片預覽格式呈現。單檔上限 10 MB；
    空檔案或超限會直接回傳錯誤而不上傳。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    check_err = _check_local_file(photo_path, "Image", "圖片檔案", PHOTO_MAX_BYTES)
    if check_err:
        return check_err
    path = Path(photo_path)

    payload: Dict[str, Any] = {
        "chat_id": target,
        "caption": caption,
        "parse_mode": parse_mode,
    }

    markup = _build_reply_markup(inline_buttons=inline_buttons)
    if markup:
        payload["reply_markup"] = markup

    with open(path, "rb") as f:
        files = {"photo": (path.name, f)}
        return await _execute_post("sendPhoto", payload, files)


@mcp.tool()
@_validate_keyboard
async def send_local_video(
    video_path: str,
    caption: str = "",
    duration: Optional[int] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    supports_streaming: bool = True,
    chat_id: Optional[str] = None,
    inline_buttons: Optional[List[List[Union[str, InlineButton]]]] = None,
) -> str:
    """Send a local video file (MP4, etc.) as a playable streaming video.

    發送本機影片檔案，以內嵌播放器形式呈現，支援串流播放。
    單檔上限 50 MB；空檔案或超限會直接回傳錯誤而不上傳。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    check_err = _check_local_file(video_path, "Video", "影片檔案", FILE_MAX_BYTES)
    if check_err:
        return check_err
    path = Path(video_path)

    payload: Dict[str, Any] = {
        "chat_id": target,
        "caption": caption,
        "parse_mode": "Markdown",
        "supports_streaming": supports_streaming,
    }
    if duration is not None:
        payload["duration"] = duration
    if width is not None:
        payload["width"] = width
    if height is not None:
        payload["height"] = height

    markup = _build_reply_markup(inline_buttons=inline_buttons)
    if markup:
        payload["reply_markup"] = markup

    with open(path, "rb") as f:
        files = {"video": (path.name, f)}
        return await _execute_post("sendVideo", payload, files)


@mcp.tool()
@_validate_keyboard
async def send_local_audio_or_voice(
    file_path: str,
    mode: Literal["audio", "voice"] = "audio",
    caption: str = "",
    title: str = "",
    performer: str = "",
    duration: Optional[int] = None,
    chat_id: Optional[str] = None,
    inline_buttons: Optional[List[List[Union[str, InlineButton]]]] = None,
) -> str:
    """Send a local audio file as a music track or a native voice note (OGG/Opus recommended).

    發送本機音訊檔案：mode=audio 以音樂曲目呈現（可附標題與演出者）；
    mode=voice 以原生語音訊息呈現（建議使用 OGG/Opus 編碼）。
    單檔上限 50 MB；空檔案或超限會直接回傳錯誤而不上傳。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    check_err = _check_local_file(file_path, "Audio file", "音訊檔案", FILE_MAX_BYTES)
    if check_err:
        return check_err
    path = Path(file_path)

    payload: Dict[str, Any] = {
        "chat_id": target,
        "caption": caption,
        "parse_mode": "Markdown",
    }
    if duration is not None:
        payload["duration"] = duration

    markup = _build_reply_markup(inline_buttons=inline_buttons)
    if markup:
        payload["reply_markup"] = markup

    if mode == "voice":
        if title or performer:
            return "Error: title/performer are only supported in audio mode. / 錯誤：title 與 performer 僅支援 audio 模式"
        field = "voice"
        endpoint = "sendVoice"
    else:
        field = "audio"
        endpoint = "sendAudio"
        if title:
            payload["title"] = title
        if performer:
            payload["performer"] = performer

    with open(path, "rb") as f:
        files = {field: (path.name, f)}
        return await _execute_post(endpoint, payload, files)


@mcp.tool()
async def send_media_album(
    file_paths: List[str],
    caption: str = "",
    chat_id: Optional[str] = None,
    disable_notification: bool = False,
    protect_content: bool = False,
) -> str:
    """Send 2 to 10 local photos or videos as a single grouped album (carousel).

    批次發送 2 至 10 個本機圖片或影片，組合成輪播相簿。
    單檔照片上限 10 MB、影片上限 50 MB，整組總和上限 50 MB；
    任一檔案不存在、為空或超限都會直接回傳錯誤而不上傳。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    if len(file_paths) < 2 or len(file_paths) > 10:
        return "Error: Album must contain between 2 and 10 files. / 錯誤：相簿必須包含 2 至 10 個檔案"

    # 先完成所有檔案的檢查（存在、型別、大小、總和），全部通過後才開檔，
    # 避免中途回傳錯誤時留下未關閉的檔案描述子。
    total_bytes = 0
    album_entries: List[Dict[str, Any]] = []
    for fp in file_paths:
        path = Path(fp)
        if not path.is_file():
            return f"Error: File not found: {fp} / 錯誤：找不到檔案 {fp}"
        ext = path.suffix.lower()
        if ext in IMAGE_EXTS:
            media_type = "photo"
            check_err = _check_local_file(fp, "Photo", "圖片檔案", PHOTO_MAX_BYTES)
        elif ext in VIDEO_EXTS:
            media_type = "video"
            check_err = _check_local_file(fp, "Video", "影片檔案", FILE_MAX_BYTES)
        else:
            return f"Error: Unsupported album file type: {fp} / 錯誤：相簿不支援此檔案類型 {fp}"
        if check_err:
            return check_err
        total_bytes += path.stat().st_size
        album_entries.append({"path": path, "type": media_type})

    if total_bytes > ALBUM_MAX_BYTES:
        return (
            f"Error: Album total size {_format_mb(total_bytes)} exceeds limit "
            f"{_format_mb(ALBUM_MAX_BYTES)} / 錯誤：相簿總大小 "
            f"{_format_mb(total_bytes)} 超過上限 {_format_mb(ALBUM_MAX_BYTES)}\n"
            f"{LOCAL_FILE_FIX_HINT}"
        )

    files: Dict[str, Any] = {}
    media: List[Dict[str, Any]] = []
    for i, entry in enumerate(album_entries):
        path = entry["path"]
        field = f"file{i}"
        files[field] = (path.name, open(path, "rb"))
        media.append({"type": entry["type"], "media": f"attach://{field}"})

    media[0]["caption"] = caption
    media[0]["parse_mode"] = "Markdown"

    payload: Dict[str, Any] = {
        "chat_id": target,
        "media": json.dumps(media),
        "disable_notification": disable_notification,
        "protect_content": protect_content,
    }

    try:
        return await _execute_post("sendMediaGroup", payload, files)
    finally:
        for f in files.values():
            f[1].close()


# =====================================================================
# 3. 互動卡片與專用元件
# =====================================================================


@mcp.tool()
async def send_poll(
    question: str,
    options: List[str],
    type: Literal["quiz", "regular"] = "regular",
    is_anonymous: bool = True,
    allows_multiple_answers: bool = False,
    correct_option_id: Optional[int] = None,
    explanation: str = "",
    chat_id: Optional[str] = None,
) -> str:
    """Send a poll or quiz card with clickable options.

    發送投票或測驗卡片，供使用者點選。type=quiz 時可指定正確選項與解析說明。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    if not question.strip() or len(question) > 300:
        return 'Error: Poll question must contain 1-300 characters.'
    if not 1 <= len(options) <= 12 or any(not s.strip() or len(s) > 100 for s in options):
        return 'Error: Provide 1-12 nonblank options of at most 100 characters each.'
    if type == "quiz":
        if correct_option_id is None:
            return "Error: Quiz type requires correct_option_id. / 錯誤：測驗模式必須提供正確選項編號"
        if not 0 <= correct_option_id < len(options):
            return 'Error: correct_option_id must be a zero-based option index.'
        if len(explanation) > 200 or explanation.count('\n') > 2:
            return 'Error: Quiz explanation exceeds 200 characters or two line breaks.'
    elif correct_option_id is not None or explanation:
        return 'Error: Answers and explanations require quiz mode.'

    payload: Dict[str, Any] = {
        "chat_id": target,
        "question": question,
        "options": [{"text": option} for option in options],
        "type": type,
        "is_anonymous": is_anonymous,
    }
    payload["allows_multiple_answers"] = allows_multiple_answers
    if type == "quiz":
        payload["correct_option_ids"] = [correct_option_id]
        if explanation:
            payload["explanation"] = explanation

    return await _execute_post("sendPoll", payload)


@mcp.tool()
async def send_location(latitude: float, longitude: float, chat_id: Optional[str] = None) -> str:
    """Send a geographic location card that opens directly in the map app.

    發送地理位置卡片，可直接開啟地圖導航。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    payload = {"chat_id": target, "latitude": latitude, "longitude": longitude}
    return await _execute_post("sendLocation", payload)


@mcp.tool()
async def send_contact(phone_number: str, first_name: str, last_name: str = "", chat_id: Optional[str] = None) -> str:
    """Send a vCard contact so the user can save it to their address book.

    發送名片聯絡人，可儲存至通訊錄。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    payload: Dict[str, Any] = {
        "chat_id": target,
        "phone_number": phone_number,
        "first_name": first_name,
        "last_name": last_name,
    }
    return await _execute_post("sendContact", payload)


@mcp.tool()
async def send_dice(
    emoji: Literal["🎲", "🎯", "🏀", "⚽", "🎳", "🎰"] = "🎲", chat_id: Optional[str] = None
) -> str:
    """Send an animated random-value emoji (dice, dart, basketball, football, bowling, slot machine).

    發送擲骰子等動態隨機結果的動畫元件。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    payload = {"chat_id": target, "emoji": emoji}
    return await _execute_post("sendDice", payload)


# =====================================================================
# 4. 訊息生命週期維護
# =====================================================================


@mcp.tool()
@_validate_keyboard
async def edit_message_text(
    message_id: int,
    text: str,
    chat_id: Optional[str] = None,
    parse_mode: Literal["Markdown", "HTML"] = "Markdown",
    inline_buttons: Optional[List[List[Union[str, InlineButton]]]] = None,
) -> str:
    """Edit the text or inline keyboard of a previously sent message (does not work for media albums).

    編輯先前已發送的文字訊息內容或行內按鈕；未提供 inline_buttons 時會清空
    既有行內鍵盤。按鈕可傳字串簡寫（文字與 callback_data 同值），
    callback_data 超過 64 位元組會自動安全截斷。
    Telegram 的 editMessageText 無法設定或移除底部回覆鍵盤，
    因此本工具僅提供 inline_buttons 一種按鈕形式。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    payload: Dict[str, Any] = {
        "chat_id": target,
        "message_id": message_id,
        "text": text,
        "parse_mode": parse_mode,
    }

    markup = _build_reply_markup(inline_buttons)
    payload["reply_markup"] = markup if markup else json.dumps({"inline_keyboard": []})

    return await _execute_post("editMessageText", payload)


@mcp.tool()
async def delete_message(message_id: int, chat_id: Optional[str] = None) -> str:
    """Delete a specific message by ID (can only delete messages sent by the bot).

    刪除指定 ID 的訊息（僅能刪除機器人自己發送的訊息）。
    """
    target = chat_id or get_default_chat_id()
    if not target:
        return MISSING_CHAT_ID

    payload = {"chat_id": target, "message_id": message_id}
    return await _execute_post("deleteMessage", payload)


def _build_arg_parser() -> argparse.ArgumentParser:
    """建立 CLI 參數解析器（全部選填，預設 None 以向下相容環境變數模式）。"""
    parser = argparse.ArgumentParser(
        prog="mcp-telegram-agent",
        description=(
            "Telegram Bot MCP server. CLI options take precedence over "
            "environment variables."
        ),
    )
    parser.add_argument(
        "--token",
        default=None,
        metavar="TOKEN_OR_ENV_NAME",
        help=(
            "Telegram Bot Token, or the name of an environment variable that "
            "holds it (recommended in MCP configs to avoid plaintext tokens). "
            "Overrides TELEGRAM_BOT_TOKEN."
        ),
    )
    parser.add_argument(
        "--chat-id",
        default=None,
        metavar="CHAT_ID",
        help=(
            "Default target chat ID used when a tool omits chat_id. "
            "Overrides TELEGRAM_DEFAULT_CHAT_ID."
        ),
    )
    parser.add_argument(
        "--allowed-chat-ids",
        default=None,
        metavar="IDS",
        help=(
            "Comma-separated chat allowlist for receive tools. "
            "Overrides TELEGRAM_ALLOWED_CHAT_IDS."
        ),
    )
    parser.add_argument(
        "--allowed-user-ids",
        default=None,
        metavar="IDS",
        help=(
            "Comma-separated user allowlist for receive tools. "
            "Overrides TELEGRAM_ALLOWED_USER_IDS."
        ),
    )
    return parser


_VALUE_OPTIONS = (
    "--token",
    "--chat-id",
    "--allowed-chat-ids",
    "--allowed-user-ids",
)


def _normalize_cli_argv(argv: List[str]) -> List[str]:
    """把 `--opt value` 正規化為 `--opt=value`。

    避免 argparse 把以負號開頭的值（例如負數群組 ID 清單
    `-1001234567890,123456789`）誤判為未知旗標。
    """
    normalized: List[str] = []
    i = 0
    while i < len(argv):
        token = argv[i]
        if token in _VALUE_OPTIONS and i + 1 < len(argv):
            normalized.append(f"{token}={argv[i + 1]}")
            i += 2
            continue
        normalized.append(token)
        i += 1
    return normalized


def _parse_cli_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """解析命令列參數（--help 由 argparse 輸出後正常結束）。"""
    parser = _build_arg_parser()
    raw_argv = list(argv) if argv is not None else list(sys.argv[1:])
    return parser.parse_args(_normalize_cli_argv(raw_argv))


def main(argv: Optional[List[str]] = None) -> None:
    """套用 CLI 參數後啟動 MCP 伺服器（絕不向 stdout 輸出額外文字）。"""
    args = _parse_cli_args(argv)
    configure(
        token=args.token,
        chat_id=args.chat_id,
        allowed_chat_ids=args.allowed_chat_ids,
        allowed_user_ids=args.allowed_user_ids,
    )
    mcp.run()


if __name__ == "__main__":
    main()
