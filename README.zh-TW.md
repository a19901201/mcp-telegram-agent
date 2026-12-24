<div align="center">

# 📬 mcp-telegram-agent

**讓你的 AI 代理直接擁有 Telegram 機器人的全部能力——零登入風險、零環境設定。**

專為 AI 代理與自動化流程設計的全功能 Telegram 機器人控制協議（MCP）伺服器。採用純 Python 實作，相容 mcp SDK 1.x（FastMCP）與 2.x（MCPServer），原生支援 `uvx` 隨選即用，完美相容 VS Code Cline、Claude Desktop 與 OpenCode V2 等開發環境。同時支援超短指令別名 `tg-agent`。

[![PyPI Version](https://img.shields.io/pypi/v/mcp-telegram-agent?color=blue&logo=pypi)](https://pypi.org/project/mcp-telegram-agent/)
[![Python Versions](https://img.shields.io/pypi/pyversions/mcp-telegram-agent?logo=python)](https://pypi.org/project/mcp-telegram-agent/)
[![PyPI Downloads](https://static.pepy.tech/personalized-badge/mcp-telegram-agent?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=BLUE&left_text=downloads)](https://pepy.tech/projects/mcp-telegram-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[English](README.md) · **繁體中文** · [简体中文](README.zh-CN.md)

</div>

> 🔐 **別再把你的個人 Telegram 帳號憑證交給 AI。**
>
> **mcp-telegram-agent** 是輕量、零登入風險的通知與檔案遞送工具——只需一組 Bot Token，就能把本機檔案、報表、互動鍵盤與豐富通知直接送到你的手機。

---

## ✨ 專案亮點

* **純機器人架構** — 僅需 Bot Token 與 Chat ID，無需輸入電話驗證碼登入個人帳號，零帳號被封風險。
* **雙命令列進入點** — 同時支援標準 `mcp-telegram-agent` 與精簡 `tg-agent` 別名指令。
* **完整鍵盤支援** — 原生支援行內按鈕（超連結與回傳識別碼）以及手機底部回覆鍵盤。
* **實體本機檔案與相簿** — 輕鬆發送日誌、報表、原始碼、圖片、語音、影片，以及 2 至 10 個項目的多媒體相簿。
* **豐富互動元件** — 支援即時投票、測驗、地圖經緯度座標、電話名片及官方動畫表情符號。
* **狀態與訊息生命週期維護** — 支援即時廣播機器人打字狀態，並能動態更新或刪除指定訊息。
* **互動接收** — 以 `get_updates` / `wait_for_reply` 拉取或長輪詢使用者回覆（訊息、行內按鈕點擊、投票作答），並用 `answer_callback_query` 回應按鈕點擊。
* **uvx 極速啟動** — 免除手動建立虛擬環境與安裝依賴的繁瑣步驟。

---

## 🚀 快速開始

### 1️⃣ 申請 Telegram 機器人並取得 Token

1. 開啟 Telegram 搜尋 **@BotFather**（有藍色勾勾認證）。
2. 傳送 `/newbot`，依提示輸入顯示名稱，再取一個以 `bot` 結尾的帳號名（如 `my_alert_bot`）。
3. BotFather 會回覆你的 **Bot Token**，格式如 `123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`。請妥善保管——取得此 Token 的人就能完全控制你的機器人。
4. **重要**：開啟新機器人的聊天視窗按下 **Start**（或傳送 `/start`）。使用者若從未與機器人開啟對話，機器人是無法主動傳訊給他的。

### 2️⃣ 取得個人 Chat ID

1. 傳送任一訊息（如「hi」）給你的新機器人。
2. 用瀏覽器開啟下列網址，將 `<YOUR_BOT_TOKEN>` 換成你的 Token：
   `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
3. 在回傳的 JSON 中找到 `"chat":{"id": 123456789, ...}`，該數值即是你的 **Chat ID**。
   * 替代做法：傳送任一訊息給 `@userinfobot`，它會直接回覆你的 ID。

### 3️⃣ 發送到群組或頻道（選用）

* 先**把機器人加入群組**（群組設定 → 加入成員）。頻道則須將機器人設為**管理員**才能發文。
* **群組 ID 為負數**（如 `-1001234567890`）。取得方式：
  * 暫時把 `@userinfobot` 拉進群組，轉發一則群組訊息給它即可查得；**或**
  * 先在 @BotFather 執行 `/setprivacy` → 選擇你的機器人 → **Disable**（關閉隱私模式），在群組內發一則訊息後，再以 `getUpdates` 查詢。
* 機器人一旦成為群組／頻道成員，即可直接發送訊息，無需額外設定。

### 4️⃣ 執行時發送到任意 Chat

`TELEGRAM_DEFAULT_CHAT_ID` 只是**預設收件人**。所有工具都接受選用的 `chat_id` 參數，你可以直接對 AI 代理說「把這則訊息發到 chat ID -1001234567890」：

* **未提供** `chat_id` → 訊息送到設定檔中的 `TELEGRAM_DEFAULT_CHAT_ID`。
* **有提供** `chat_id` → 訊息改送到指定的使用者／群組／頻道。
* 前提：機器人必須已在該群組／頻道內（或該使用者已對機器人按過 Start）。

### 5️⃣ 用戶端配置範例

各用戶端使用的 MCP 設定結構不同：標準用戶端（Cline、Claude Desktop 等）讀取頂層 `mcpServers` 物件，OpenCode V2 則讀取 `mcp.servers`，且**不相容 V1 的 MCP 頂層 `mcpServers` 格式**。請依你使用的用戶端選擇對應區塊。

#### 📋 共用說明

> ℹ️ **啟動參數請固定使用 `@latest`。** 直接寫 `uvx mcp-telegram-agent` 時，uv 會重用既有快取的建置，伺服器可能永遠停留在舊版；改用 `mcp-telegram-agent@latest` 會在每次啟動時重新向 PyPI 解析最新版本（首次冷啟動會多花幾秒）。

> 💡 **四個環境變數皆為選填。** 缺少任一變數時伺服器仍會正常啟動，只在實際呼叫相關工具時，回傳清楚的錯誤說明。各變數作用：

* `TELEGRAM_BOT_TOKEN` — 你的 Bot Token，所有發送類工具的必要憑證。
* `TELEGRAM_DEFAULT_CHAT_ID` — 預設收件人；工具呼叫未提供 `chat_id` 時的目標。
* `TELEGRAM_ALLOWED_CHAT_IDS`／`TELEGRAM_ALLOWED_USER_IDS` — 互動接收白名單，讓 AI 代理能「讀回」你的回覆（文字訊息、行內按鈕點擊、投票作答），行為細節見第 6️⃣ 步。省略時互動接收關閉，`get_updates` / `wait_for_reply` 會回傳設定提示。
* `TELEGRAM_STATE_DIR`（未列入範例的進階選項）— `getUpdates` offset 持久化檔案的存放目錄，未設定時預設寫入系統暫存目錄下的 `mcp-telegram-agent` 子目錄。

> 💡 想先進行不帶憑證的試運行，可整段省略 `env` 區塊（OpenCode V2 為 `environment` 區塊），之後依工具回傳的錯誤提示逐項補齊即可。

#### 🅰️ 標準 `mcpServers` 用戶端（Cline／Claude Desktop 及其他）

在 MCP 設定檔（例如 VS Code 的 `cline_mcp_settings.json` 或 `claude_desktop_config.json`）中加入以下內容。

##### ✅ 推薦配置（啟用全部功能）

一個區塊同時啟用**發送**與**互動接收**——填入你的權杖、chat_id 與白名單即可：

```json
{
  "mcpServers": {
    "Telegram": {
      "command": "uvx",
      "args": ["mcp-telegram-agent@latest"],
      "env": {
        "TELEGRAM_BOT_TOKEN": "你的_BOT_TOKEN",
        "TELEGRAM_DEFAULT_CHAT_ID": "你的_CHAT_ID",
        "TELEGRAM_ALLOWED_CHAT_IDS": "你的_CHAT_ID,你的第二個_CHAT_ID",
        "TELEGRAM_ALLOWED_USER_IDS": "你的_USER_ID"
      }
    }
  }
}
```

<details>
<summary>🖥️ 命令列參數與免明文 Token 範例（選用）</summary>

所有 CLI 參數皆為選填，且優先於對應的環境變數；全部省略時，行為與僅靠環境變數啟動完全相同。若不想在設定檔中放明文 Token，可使用以下寫法。

* `--token <TOKEN_OR_ENV_NAME>` — 可傳明文 Token、純環境變數名稱，或單一 `${env:變數名稱}` 佔位符（優先於 `TELEGRAM_BOT_TOKEN`）：
  * `--token 123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx` — 直接作為明文 Token；不建議寫在共用設定檔。
  * `--token MY_TELEGRAM_BOT_TOKEN` — 從該環境變數讀取 Token，適合宿主會把環境變數傳入 MCP 子行程的情況。
  * `--token ${env:MY_TELEGRAM_BOT_TOKEN}` — 同樣從該環境變數解析；若宿主沒有展開 `${env:...}`，伺服器會自行解析。
  * `env` 區塊中的 `TELEGRAM_BOT_TOKEN` 也可填單一 `${env:變數名稱}`。Windows 上若行程環境讀不到該變數，會備援讀取使用者環境變數登錄檔 `HKCU\Environment`。
  * 具名變數未設定或為空時，伺服器會明確回報該變數，**不會**退回其他變數，也不發出 API 請求；其他 `${...}` 形式（如 `${FOO}` 或夾雜其他文字的佔位符）與無效值同樣會被拒絕且不發請求，錯誤訊息不會輸出 Token 內容。
* `--chat-id <CHAT_ID>` — 預設目標聊天室 ID，工具未提供 `chat_id` 時使用；優先於 `TELEGRAM_DEFAULT_CHAT_ID`。
* `--allowed-chat-ids <IDS>` — 互動接收工具的聊天室白名單（逗號分隔）；優先於 `TELEGRAM_ALLOWED_CHAT_IDS`。
* `--allowed-user-ids <IDS>` — 互動接收工具的使用者白名單（逗號分隔）；優先於 `TELEGRAM_ALLOWED_USER_IDS`。

若想讓 Token 不出現在設定檔，可把 `${env:...}` 佔位符放在 `env` 區塊，`args` 只放非機密參數（推薦給會過濾子行程環境變數的宿主，例如 VS Code 類擴充套件）：

```json
{
  "mcpServers": {
    "Telegram": {
      "command": "uvx",
      "args": [
        "mcp-telegram-agent@latest",
        "--chat-id", "你的_CHAT_ID",
        "--allowed-chat-ids", "你的_CHAT_ID,你的第二個_CHAT_ID",
        "--allowed-user-ids", "你的_USER_ID"
      ],
      "env": {
        "TELEGRAM_BOT_TOKEN": "${env:MY_TELEGRAM_BOT_TOKEN}"
      }
    }
  }
}
```

> ℹ️ 請把 `MY_TELEGRAM_BOT_TOKEN` 換成你環境中實際存放 Token 的變數名稱。若宿主會自行展開 `${env:...}`，伺服器會收到展開後的 Token；若不會，伺服器會自行讀取該變數。可執行 `mcp-telegram-agent --help`（或 `tg-agent --help`）查看所有選項。正常啟動與工具執行期間不會向 `stdout` 印出任何文字，確保 MCP stdio JSON-RPC 串流不受污染。

</details>

#### 🅱️ OpenCode V2

> ⚠️ **OpenCode V2 不相容 V1 的 MCP 頂層格式。** 請勿複製上方的 `mcpServers` 區塊。OpenCode V2 需在 `opencode.json(c)` 的 `mcp.servers` 下設定伺服器——全域設定檔為 `~/.config/opencode/opencode.json(c)`，專案設定檔為 `opencode.json(c)` 或 `.opencode/opencode.json(c)`。

##### ✅ 推薦配置（啟用全部功能）

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "Telegram": {
        "type": "local",
        "command": ["uvx", "mcp-telegram-agent@latest"],
        "environment": {
          "TELEGRAM_BOT_TOKEN": "你的_BOT_TOKEN",
          "TELEGRAM_DEFAULT_CHAT_ID": "你的_CHAT_ID",
          "TELEGRAM_ALLOWED_CHAT_IDS": "你的_CHAT_ID,你的第二個_CHAT_ID",
          "TELEGRAM_ALLOWED_USER_IDS": "你的_USER_ID"
        }
      }
    }
  }
}
```

<details>
<summary>🔑 免明文 Token 配置（選用）</summary>

OpenCode V2 的 `{env:變數名稱}` 會由 OpenCode 宿主端展開後再傳入 MCP 程序環境。這與伺服器端可自行解析的 `${env:變數名稱}` 語法不同；請把 `{env:...}` 放在 `environment` 欄位，交由 OpenCode 展開。

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "Telegram": {
        "type": "local",
        "command": [
          "uvx",
          "mcp-telegram-agent@latest",
          "--chat-id", "你的_CHAT_ID",
          "--allowed-chat-ids", "你的_CHAT_ID,你的第二個_CHAT_ID",
          "--allowed-user-ids", "你的_USER_ID"
        ],
        "environment": {
          "TELEGRAM_BOT_TOKEN": "{env:MY_TELEGRAM_BOT_TOKEN}"
        }
      }
    }
  }
}
```

> ℹ️ 請把 `MY_TELEGRAM_BOT_TOKEN` 換成你環境中實際存放 Token 的變數名稱。`{env:...}` 由 OpenCode 宿主端展開，並非伺服器端解析；除非宿主也會展開命令參數，否則請勿寫入 `--token`。若該變數不存在，Token 解析會失敗，工具呼叫會回傳錯誤且不發出 API 請求。

</details>

### 6️⃣ 互動接收（白名單）行為

推薦配置已同時填入兩份白名單，`get_updates` / `wait_for_reply` 因此可拉取或長輪詢你的回覆。行為細節：

* `TELEGRAM_ALLOWED_CHAT_IDS` — Chat ID 白名單（逗號分隔）；已設定時，來自其他聊天室的更新一律過濾（群組 ID 為負數）。`poll_answer` 事件沒有 `chat_id`，無法與此名單比對。
* `TELEGRAM_ALLOWED_USER_IDS` — User ID 白名單（逗號分隔）；已設定時，更新也會以 User ID 過濾。更新只要命中**任一**已設定的名單即放行（未設定的名單不參與判定）。
* 首次呼叫注意：第一次呼叫 `get_updates`（尚無狀態檔）時，Telegram 會回傳全部未確認的 pending updates，且 `mark_read` 預設 true 會將其讀取推進；若不想消耗歷史積壓，第一次呼叫請先用 `mark_read: false` 預覽。
* limit 只限制單次回傳筆數：offset 僅推進到實際回傳的最後一筆，被截斷的其餘符合項目會留待下次呼叫。未符合白名單或 types 條件的更新仍會被讀取推進（offset 為單一串流，無法單獨保留某個型別或某間聊天室的更新）。
* 未設定白名單時，`get_updates` / `wait_for_reply` 只會回傳設定提示。修改 `env` 後請重啟 MCP 伺服器。

> ⚠️ **時間是關鍵：** Telegram 的 callback_query 只有數秒有效。`get_updates` 與 `wait_for_reply` 預設開啟 `auto_answer`，取回按鈕點擊的當下就會自動應答；僅當關閉該選項時，才需要在收到按鈕點擊後立刻呼叫 `answer_callback_query`——間隔過長會收到 `query is too old`（平台限制，並非程式錯誤）。

---

## 🏪 Cline Marketplace

本專案已提交上架 [Cline Marketplace](https://github.com/cline/marketplace)（entry：`registry/mcps/mcp-telegram-agent`，PR [#768](https://github.com/cline/marketplace/pull/768)）。合併後即可直接安裝：

* **Cline 介面** — 開啟 MCP Marketplace，搜尋 **Telegram Agent** 後安裝。
* **命令列** — 執行：

```bash
cline mcp install mcp-telegram-agent -- uvx mcp-telegram-agent@latest
```

安裝完成後填入 `TELEGRAM_BOT_TOKEN`；若需要使用互動接收，再補上 `TELEGRAM_DEFAULT_CHAT_ID` 與白名單（見第 5️⃣ 步）。

---

## 🔐 安全性說明

* **只需 Bot Token，無須登入帳號。** 伺服器只呼叫 Telegram Bot API，不會要求手機號碼、登入驗證碼、兩步驟密碼或個人帳號 session 檔，因此無法藉此接管你的個人 Telegram 帳號。Bot Token 等同機器人密碼，取得者即可控制機器人；一旦外洩請透過 @BotFather 執行 `/revoke` 撤銷。
* **避免在共用設定檔放明文 Token。** 標準 `mcpServers` 用戶端建議在 `env` 使用 `${env:MY_TELEGRAM_BOT_TOKEN}` 佔位符（如 `cline_mcp_settings.json`／`claude_desktop_config.json`，見第 5️⃣ 步）；OpenCode V2 則在 `opencode.json(c)`（全域 `~/.config/opencode/opencode.json(c)` 或專案 `opencode.json(c)`）的 `mcp.servers.Telegram.environment` 使用 `{env:MY_TELEGRAM_BOT_TOKEN}`，讓真實 Token 留在作業系統環境變數而非設定檔中。
* **接收功能受白名單管制。** `get_updates` / `wait_for_reply` 只回傳 `TELEGRAM_ALLOWED_CHAT_IDS`／`TELEGRAM_ALLOWED_USER_IDS` 名單內的訊息；未設定白名單時接收功能關閉，僅回傳設定提示。
* **本機執行、不經第三方中繼。** `uvx` 在你自己的機器上啟動伺服器，檔案由本機直接上傳至 Telegram，不經過第三方伺服器。
* **最小權限暴露。** 機器人只能對已加入的群組／頻道（或按過 Start 的使用者）發送訊息，請只加入必要的聊天室。
* **傳送前先確認。** 透過代理送出的內容都會離開本機，敏感文件請讓 AI 先確認檔案路徑與內容。

---

## 🧰 提供之工具列表

| 工具 | 說明 |
| --- | --- |
| `send_text_message` | 發送 Markdown 與 HTML 格式化文字，支援行內按鈕；亦可清除殘留的底部鍵盤。 |
| `send_local_document` | 傳送各類本機報告、CSV、ZIP 或原始碼檔案，單檔上限 50 MB。 |
| `send_local_photo` | 發送圖片檔案並支援即時全螢幕預覽，單檔上限 10 MB。 |
| `send_local_video` | 發送本機影片並支援內嵌播放器，單檔上限 50 MB。 |
| `send_local_audio_or_voice` | 發送音訊或語音留言，單檔上限 50 MB。 |
| `send_media_album` | 批次發送 2 至 10 張圖片或影片組成相簿輪播；照片單檔 10 MB、影片單檔 50 MB、總和上限 50 MB。 |
| `send_poll` | 建立互動式單選、多選投票或附帶解析之標準測驗。 |
| `send_location` | 傳送經緯度地理位置座標地圖。 |
| `send_contact` | 傳送名片聯絡人資訊。 |
| `send_dice` | 發送隨機動畫表情，如骰子與拉霸機等。 |
| `send_chat_action` | 向用戶端顯示當前操作狀態，如打字中與上傳檔案中。 |
| `edit_message_text` | 動態更新既有訊息的文字與行內按鈕（不支援底部鍵盤）；省略 `inline_buttons` 會清空既有按鈕。 |
| `delete_message` | 清理特定暫存或歷史訊息。 |
| `get_updates` | 一次性拉取待處理更新（訊息、按鈕點擊、投票作答），不等待新訊息。 |
| `wait_for_reply` | 長輪詢等待使用者下一則回覆，逾時自動返回。 |
| `answer_callback_query` | 回應行內按鈕點擊以關閉載入動畫，可附提示文字或開啟網址。 |

> ℹ️ **按鈕簡寫與檔案限制：** 行內按鈕可傳完整物件（`text` 搭配 `url` 或 `callback_data`），也可直接傳字串簡寫（文字與 `callback_data` 同值）；`callback_data` 超過 64 位元組會自動安全截斷。本機檔案在上傳前會先驗證，0 位元組或超過上限會直接回傳錯誤，不會產生失敗的上傳；`edit_message_text` 僅能操作行內按鈕，無法設定或移除底部回覆鍵盤。

---

## 💬 使用範例

完成配置後，直接用自然語言對 AI 代理下指令，代理會自動挑選合適的工具。以下列出常見指令與代理實際呼叫的工具參數：

### 📢 發送格式化通知

> 「在 Telegram 通知我今晚的建置成功了，並附上一個連到 https://example.com 的按鈕」

```json
{
  "tool": "send_text_message",
  "arguments": {
    "text": "✅ *今晚建置成功！*",
    "parse_mode": "Markdown",
    "inline_buttons": [[{"text": "儀表板", "url": "https://example.com"}]]
  }
}
```

### 📁 傳送本機檔案

> 「把 `logs/app.log` 傳到我的 Telegram，並摘要錯誤內容」

```json
{
  "tool": "send_local_document",
  "arguments": {
    "file_path": "logs/app.log",
    "caption": "錯誤日誌摘要：3 次逾時警告"
  }
}
```

### 🖼️ 發送相簿

> 「把 `screenshots/` 裡的三張截圖以一則相簿傳到我的 Telegram」

```json
{
  "tool": "send_media_album",
  "arguments": {
    "file_paths": ["screenshots/1.png", "screenshots/2.png", "screenshots/3.png"],
    "caption": "最新 UI 截圖"
  }
}
```

### 🗳️ 在群組發起測驗

> 「在 chat ID -1001234567890 發一則測驗：HTTPS 使用哪個連接埠？選項 80／443／8080，正解 443，並附簡短解析」

```json
{
  "tool": "send_poll",
  "arguments": {
    "chat_id": "-1001234567890",
    "question": "HTTPS 使用哪個連接埠？",
    "options": ["80", "443", "8080"],
    "type": "quiz",
    "correct_option_id": 1,
    "explanation": "HTTPS 預設使用連接埠 443。"
  }
}
```

### ♻️ 更新或清理訊息

> 「把那則部署通知改成『已完成』，然後刪除舊的提醒（ID 120）」

```json
{
  "tool": "edit_message_text",
  "arguments": { "message_id": 123, "text": "🚀 部署**已完成**" }
}
```

```json
{
  "tool": "delete_message",
  "arguments": { "message_id": 120 }
}
```

### 📨 等待回覆並確認按鈕點擊

> 「傳給我一個是否問題的行內按鈕，等我點選後回報我選了什麼」

```json
{
  "tool": "send_text_message",
  "arguments": {
    "text": "現在部署到正式環境？",
    "inline_buttons": [[{"text": "好", "callback_data": "deploy:yes"}, {"text": "不要", "callback_data": "deploy:no"}]]
  }
}
```

```json
{
  "tool": "wait_for_reply",
  "arguments": { "types": ["callback_query"], "timeout": 25 }
}
```

```json
{
  "tool": "answer_callback_query",
  "arguments": { "callback_query_id": "<點擊事件中的 callback_query.id>", "text": "🚀 部署中…" }
}
```

> 💡 需先於第 5️⃣ 步設定白名單。`get_updates` 適合一次性非阻塞查看（可加 `mark_read: false` 先偷看不消耗更新）；`wait_for_reply` 則是長輪詢等到回覆為止。按鈕點擊會在取回當下自動應答；僅當需要自訂提示、彈窗或網址時才傳 `auto_answer: false` 並改用 `answer_callback_query`。

> 💡 未提供 `chat_id` 時，訊息送到 `TELEGRAM_DEFAULT_CHAT_ID`；明確傳入 `chat_id` 即可發送給任何使用者、群組或頻道——見上方第 4️⃣ 步。

---

## 🛠️ 開發與發布流程

* 功能開發一律先進 **`main`** 分支（PR 合併至 main）。
* 發布**僅**透過 **`release`** 分支：自 `main` 建立 PR 指向 `release`，在 PR 中調升 `pyproject.toml` 的 `version` 後合併，CI 即自動建置並發布至 PyPI，同時自動建立對應的 GitHub Release（`v*` 標籤與自動生成的 release notes）。
* 若未調升版本，workflow 會明確警告並跳過發布——純文件 PR 不會讓 CI 失敗。
* `release` 分支已啟用分支保護，禁止直接 push，一律經 PR 發布。

---

## 📄 授權條款

本專案採用 MIT 授權協議開源發布。

---

## MCP Registry 註冊資訊

[![mcp-telegram-agent MCP server – Glama 品質與維護評分](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent/badges/score.svg)](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent)
