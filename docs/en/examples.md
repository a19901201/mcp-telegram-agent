## 💬 Usage Examples

Once configured, simply talk to your AI agent in natural language — it picks the right tool automatically. Below are typical requests together with the tool calls the agent makes:

### Diagnose a bot without sending a message

Run these calls separately. A successful lookup does not prove delivery. Selected fields from two possible `check_connection` responses:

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

### Send a long report as plain text

```json
{"tool":"send_text_message","arguments":{"text":"build_log: a < b","parse_mode":"Plain","show_part_numbers":true}}
```

Replace the sample text with the report. For a partial failure, check delivery before retrying. For example, part 1 succeeded and part 2 failed:

```json
{"ok":false,"total_parts":3,"message_ids":[101],"last_message_id":101,"failed_part":2,"error":"Connection Error (sendMessage): timeout"}
```

### 📢 Send a formatted notification

> "Tell me in Telegram that the nightly build succeeded, with a button linking to https://example.com"

```json
{
  "tool": "send_text_message",
  "arguments": {
    "text": "✅ *Nightly build succeeded!*",
    "parse_mode": "Markdown",
    "inline_buttons": [[{"text": "Dashboard", "url": "https://example.com"}]]
  }
}
```

### 📁 Share local files

> "Upload `logs/app.log` to my Telegram and summarize the errors"

```json
{
  "tool": "send_local_document",
  "arguments": {
    "file_path": "logs/app.log",
    "caption": "Error log summary: 3 timeout warnings"
  }
}
```

### 🖼️ Send an album

> "Send the three screenshots in `screenshots/` to my Telegram as one album"

```json
{
  "tool": "send_media_album",
  "arguments": {
    "file_paths": ["screenshots/1.png", "screenshots/2.png", "screenshots/3.png"],
    "caption": "Latest UI screenshots"
  }
}
```

### 🗳️ Run a quiz in a group

> "Post a quiz to chat ID -1001234567890: which port does HTTPS use? Options 80 / 443 / 8080, the answer is 443, with a short explanation"

```json
{
  "tool": "send_poll",
  "arguments": {
    "chat_id": "-1001234567890",
    "question": "Which port does HTTPS use?",
    "options": ["80", "443", "8080"],
    "type": "quiz",
    "correct_option_id": 1,
    "explanation": "HTTPS defaults to port 443."
  }
}
```

### ♻️ Update or clean up messages

> "Change that deployment notice to 'finished', then delete the old reminder (ID 120)"

```json
{
  "tool": "edit_message_text",
  "arguments": { "message_id": 123, "text": "🚀 Deployment **finished**" }
}
```

```json
{
  "tool": "delete_message",
  "arguments": { "message_id": 120 }
}
```

### 📨 Wait for a reply and confirm a button click

> "Ask me a yes/no question with inline buttons, wait for my answer, and tell me what I clicked"

```json
{
  "tool": "send_text_message",
  "arguments": {
    "text": "Deploy to production now?",
    "chat_id": "123456789",
    "inline_buttons": [[{"text": "Yes", "callback_data": "deploy:yes"}, {"text": "No", "callback_data": "deploy:no"}]]
  }
}
```

Replace the sample chat and user IDs and use the message ID returned by the send call (for multiple parts, `last_message_id`). Wait for either choice. Only `updates[0].text` equal to `deploy:yes` confirms the request. A timeout or any other result gives no approval.

```json
{
  "tool": "wait_for_reply",
  "arguments": { "chat_id": "123456789", "target_message_id": 9527, "user_id": "123456789", "types": ["callback_query"], "timeout": 25, "auto_answer": false }
}
```

```json
{
  "tool": "answer_callback_query",
  "arguments": { "callback_query_id": "<updates[0].payload.callback_query_id>", "text": "Choice received" }
}
```

> 💡 Requires the [configuration](configuration.md) allowlist. Use `get_updates` for a one-shot, non-blocking check (add `mark_read: false` to peek without consuming updates) and `wait_for_reply` to long-poll until something arrives. Callback clicks are auto-answered the moment they are fetched; pass `auto_answer: false` only when you need a custom prompt, alert, or URL via `answer_callback_query`.

> 💡 When `chat_id` is omitted, messages go to `TELEGRAM_DEFAULT_CHAT_ID`; pass it explicitly to reach any user, group, or channel — see [configuration](configuration.md) above.
