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
  "arguments": { "types": ["callback_query"], "timeout": 25, "auto_answer": false }
}
```

```json
{
  "tool": "answer_callback_query",
  "arguments": { "callback_query_id": "<點擊事件中的 callback_query.id>", "text": "🚀 部署中…" }
}
```

> 💡 需先於[設定](configuration.md)設定白名單。`get_updates` 適合一次性非阻塞查看（可加 `mark_read: false` 先偷看不消耗更新）；`wait_for_reply` 則是長輪詢等到回覆為止。按鈕點擊會在取回當下自動應答；僅當需要自訂提示、彈窗或網址時才傳 `auto_answer: false` 並改用 `answer_callback_query`。

> 💡 未提供 `chat_id` 時，訊息送到 `TELEGRAM_DEFAULT_CHAT_ID`；明確傳入 `chat_id` 即可發送給任何使用者、群組或頻道——見上方[設定](configuration.md)。
