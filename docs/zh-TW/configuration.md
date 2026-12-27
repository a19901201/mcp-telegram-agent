### 發送到群組或頻道（選用）

* 先**把機器人加入群組**（群組設定 → 加入成員）。頻道則須將機器人設為**管理員**才能發文。
* **群組 ID 為負數**（如 `-1001234567890`）。取得方式：
  * 暫時把 `@userinfobot` 拉進群組，轉發一則群組訊息給它即可查得；**或**
  * 先在 @BotFather 執行 `/setprivacy` → 選擇你的機器人 → **Disable**（關閉隱私模式），在群組內發一則訊息後，再以 `getUpdates` 查詢。
* 機器人一旦成為群組／頻道成員，即可直接發送訊息，無需額外設定。

### 執行時發送到任意 Chat

`TELEGRAM_DEFAULT_CHAT_ID` 只是**預設收件人**。發送工具接受選用的 `chat_id` 參數，你可以直接對 AI 代理說「把這則訊息發到 chat ID -1001234567890」：

* **未提供** `chat_id` → 訊息送到設定檔中的 `TELEGRAM_DEFAULT_CHAT_ID`。
* **有提供** `chat_id` → 訊息改送到指定的使用者／群組／頻道。
* 前提：機器人必須已在該群組／頻道內（或該使用者已對機器人按過 Start）。

### 用戶端配置範例

各用戶端使用的 MCP 設定結構不同：通用格式讀取頂層 `mcpServers` 物件，OpenCode V2 則讀取 `mcp.servers`，且**不相容 V1 的 MCP 頂層 `mcpServers` 格式**。請依你使用的用戶端選擇對應區塊。

#### 📋 共用說明
`TELEGRAM_RECEIVE_SCOPE=default` 在未指定 `chat_id` 時套用預設聊天室。`allowlist` 移除此額外篩選，可接收多個聊天室。明確指定聊天室會縮小範圍。發送行為不變。

* `TELEGRAM_BOT_TOKEN` — 你的 Bot Token，所有發送類工具的必要憑證。
* `TELEGRAM_DEFAULT_CHAT_ID` — 預設收件人；工具呼叫未提供 `chat_id` 時的目標。
* `TELEGRAM_ALLOWED_CHAT_IDS`／`TELEGRAM_ALLOWED_USER_IDS` — 互動接收白名單，讓 AI 代理能「讀回」你的回覆（文字訊息、行內按鈕點擊、投票作答），詳見[互動接收](interactive.md)。省略時互動接收關閉，`get_updates` / `wait_for_reply` 會回傳設定提示。
* `TELEGRAM_STATE_DIR`（未列入範例的進階選項）— `getUpdates` offset 持久化檔案的存放目錄，未設定時預設寫入系統暫存目錄下的 `mcp-telegram-agent` 子目錄。

> 💡 想先進行不帶憑證的試運行，可整段省略 `env` 區塊（OpenCode V2 為 `environment` 區塊），之後依工具回傳的錯誤提示逐項補齊即可。

#### 🅰️ 通用 `mcpServers` 格式

在 MCP 設定檔（例如 `claude_desktop_config.json`）中加入以下內容；也支援 Cline（`cline_mcp_settings.json`）。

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
  * `--token WSV_TELEGRAM_BOT_TOKEN` — 從該環境變數讀取 Token，適合宿主會把環境變數傳入 MCP 子行程的情況。
  * `--token ${env:WSV_TELEGRAM_BOT_TOKEN}` — 同樣從該環境變數解析；若宿主沒有展開 `${env:...}`，伺服器會自行解析。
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
        "TELEGRAM_BOT_TOKEN": "${env:WSV_TELEGRAM_BOT_TOKEN}"
      }
    }
  }
}
```

> ℹ️ 請把 `WSV_TELEGRAM_BOT_TOKEN` 換成你環境中實際存放 Token 的變數名稱。若宿主會自行展開 `${env:...}`，伺服器會收到展開後的 Token；若不會，伺服器會自行讀取該變數。可執行 `mcp-telegram-agent --help`（或 `tg-agent --help`）查看所有選項。正常啟動與工具執行期間不會向 `stdout` 印出任何文字，確保 MCP stdio JSON-RPC 串流不受污染。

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
          "TELEGRAM_BOT_TOKEN": "{env:WSV_TELEGRAM_BOT_TOKEN}"
        }
      }
    }
  }
}
```

> ℹ️ 請把 `WSV_TELEGRAM_BOT_TOKEN` 換成你環境中實際存放 Token 的變數名稱。`{env:...}` 由 OpenCode 宿主端展開，並非伺服器端解析；除非宿主也會展開命令參數，否則請勿寫入 `--token`。若該變數不存在，Token 解析會失敗，工具呼叫會回傳錯誤且不發出 API 請求。

</details>

## 🔐 安全性說明

* **只需 Bot Token，無須登入帳號。** 伺服器只呼叫 Telegram Bot API，不會要求手機號碼、登入驗證碼、兩步驟密碼或個人帳號 session 檔，因此無法藉此接管你的個人 Telegram 帳號。Bot Token 等同機器人密碼，取得者即可控制機器人；一旦外洩請透過 @BotFather 執行 `/revoke` 撤銷。
* **避免在共用設定檔放明文 Token。** 通用 `mcpServers` 格式建議在 `env` 使用 `${env:WSV_TELEGRAM_BOT_TOKEN}` 佔位符（如 `claude_desktop_config.json`，見第 5️⃣ 步）；OpenCode V2 則在 `opencode.json(c)`（全域 `~/.config/opencode/opencode.json(c)` 或專案 `opencode.json(c)`）的 `mcp.servers.Telegram.environment` 使用 `{env:WSV_TELEGRAM_BOT_TOKEN}`，讓真實 Token 留在作業系統環境變數而非設定檔中。
* [TELEGRAM_RECEIVE_SCOPE / TELEGRAM_ALLOWED_CHAT_IDS / TELEGRAM_ALLOWED_USER_IDS](interactive.md)
* **本機執行、不經第三方中繼。** `uvx` 在你自己的機器上啟動伺服器，檔案由本機直接上傳至 Telegram，不經過第三方伺服器。
* **最小權限暴露。** 機器人只能對已加入的群組／頻道（或按過 Start 的使用者）發送訊息，請只加入必要的聊天室。
* **傳送前先確認。** 透過代理送出的內容都會離開本機，敏感文件請讓 AI 先確認檔案路徑與內容。

### 同一台電腦使用兩個 Bot

兩個 MCP 伺服器分別從宿主環境取得不同權杖，各自記錄接收進度。每個 Bot 只啟動一個輪詢程序。設定 `TELEGRAM_RECEIVE_SCOPE=allowlist` 時，Bot A 的聊天室 `100` 或使用者 `888` 任一命中即可接收。確認操作時請再指定使用者、聊天室及訊息。

```json
{
  "mcpServers": {
    "BotA": {
      "command": "uvx",
      "args": ["mcp-telegram-agent@latest", "--token", "WSV_BOT_A_TOKEN"],
      "env": {"TELEGRAM_RECEIVE_SCOPE":"allowlist", "TELEGRAM_ALLOWED_CHAT_IDS":"100", "TELEGRAM_ALLOWED_USER_IDS":"888"}
    },
    "BotB": {
      "command": "uvx",
      "args": ["mcp-telegram-agent@latest", "--token", "WSV_BOT_B_TOKEN"],
      "env": {"TELEGRAM_ALLOWED_USER_IDS":"999"}
    }
  }
}
```
