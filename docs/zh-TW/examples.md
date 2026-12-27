## 💬 使用範例

完成配置後，直接用自然語言對 AI 代理下指令，代理會自動挑選合適的工具。以下列出常見指令與代理實際呼叫的工具參數：

### 不發訊息也能診斷 Bot

請分別呼叫以下工具。查詢成功無法保證送達。以下節錄兩種 `check_connection` 回應：

```json
{"tool":"get_bot_info","arguments":{}}
```

```json
{"tool":"get_chat_info","arguments":{"chat_id":"123456789"}}
```

```json
{"tool":"check_connection","arguments":{"chat_id":"123456789"}}
```

```json
{"ok":true,"status":"healthy","token":{"configured":true,"valid":true},"chat":{"configured":true,"accessible":true}}
```

```json
{"ok":false,"status":"error","errors":["INVALID_BOT_TOKEN"],"token":{"configured":true,"valid":false}}
```

### 傳送純文字長報告

```json
{"tool":"send_text_message","arguments":{"text":"build_log: a < b","parse_mode":"Plain","show_part_numbers":true}}
```

以完整報告替換範例文字。部分失敗時，重送前先確認送達狀況。例如第一段成功、第二段失敗：

```json
{"ok":false,"total_parts":3,"message_ids":[101],"last_message_id":101,"failed_part":2,"error":"Connection Error (sendMessage): timeout"}
```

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
    "chat_id": "123456789",
    "inline_buttons": [[{"text": "好", "callback_data": "deploy:yes"}, {"text": "不要", "callback_data": "deploy:no"}]]
  }
}
```

請替換聊天室及使用者 ID，並使用發送結果的訊息 ID，多段時使用 `last_message_id`。等待兩種選項，僅 `updates[0].text` 等於 `deploy:yes` 才代表確認。逾時或其他結果均未獲授權。

```json
{
  "tool": "wait_for_reply",
  "arguments": { "chat_id": "123456789", "target_message_id": 9527, "user_id": "123456789", "types": ["callback_query"], "timeout": 25, "auto_answer": false }
}
```

```json
{
  "tool": "answer_callback_query",
  "arguments": { "callback_query_id": "<updates[0].payload.callback_query_id>", "text": "已收到選擇" }
}
```

> 💡 需先於[設定](configuration.md)設定白名單。`get_updates` 適合一次性非阻塞查看（可加 `mark_read: false` 先偷看不消耗更新）；`wait_for_reply` 則是長輪詢等到回覆為止。按鈕點擊會在取回當下自動應答；僅當需要自訂提示、彈窗或網址時才傳 `auto_answer: false` 並改用 `answer_callback_query`。

> 💡 未提供 `chat_id` 時，訊息送到 `TELEGRAM_DEFAULT_CHAT_ID`；明確傳入 `chat_id` 即可發送給任何使用者、群組或頻道——見上方[設定](configuration.md)。
