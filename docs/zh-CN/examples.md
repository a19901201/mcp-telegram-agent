## 💬 使用示例

完成配置后，直接用自然语言对 AI 代理下指令，代理会自动挑选合适的工具。以下列出常见指令与代理实际调用的工具参数：

### 不发消息也能诊断 Bot

请分别调用以下工具。查询成功无法保证送达。以下节选两种 `check_connection` 响应：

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

### 发送纯文本长报告

```json
{"tool":"send_text_message","arguments":{"text":"build_log: a < b","parse_mode":"Plain","show_part_numbers":true}}
```

以完整报告替换示例文字。部分失败时，重发前先确认送达情况。例如第一段成功、第二段失败：

```json
{"ok":false,"total_parts":3,"message_ids":[101],"last_message_id":101,"failed_part":2,"error":"Connection Error (sendMessage): timeout"}
```

### 📢 发送格式化通知

> 「在 Telegram 通知我今晚的构建成功了，并附上一个连到 https://example.com 的按钮」

```json
{
  "tool": "send_text_message",
  "arguments": {
    "text": "✅ *今晚构建成功！*",
    "parse_mode": "Markdown",
    "inline_buttons": [[{"text": "仪表板", "url": "https://example.com"}]]
  }
}
```

### 📁 传送本机文件

> 「把 `logs/app.log` 传到我的 Telegram，并摘要错误内容」

```json
{
  "tool": "send_local_document",
  "arguments": {
    "file_path": "logs/app.log",
    "caption": "错误日志摘要：3 次超时警告"
  }
}
```

### 🖼️ 发送相册

> 「把 `screenshots/` 里的三张截图以一则相册传到我的 Telegram」

```json
{
  "tool": "send_media_album",
  "arguments": {
    "file_paths": ["screenshots/1.png", "screenshots/2.png", "screenshots/3.png"],
    "caption": "最新 UI 截图"
  }
}
```

### 🗳️ 在群组发起测验

> 「在 chat ID -1001234567890 发一则测验：HTTPS 使用哪个端口？选项 80／443／8080，正解 443，并附简短解析」

```json
{
  "tool": "send_poll",
  "arguments": {
    "chat_id": "-1001234567890",
    "question": "HTTPS 使用哪个端口？",
    "options": ["80", "443", "8080"],
    "type": "quiz",
    "correct_option_id": 1,
    "explanation": "HTTPS 默认使用端口 443。"
  }
}
```

### ♻️ 更新或清理消息

> 「把那条部署通知改成『已完成』，然后删除旧的提醒（ID 120）」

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

### 📨 等待回复并确认按钮点击

> 「传给我一个是/否问题的内联按钮，等我点击后回报我选了什么」

```json
{
  "tool": "send_text_message",
  "arguments": {
    "text": "现在部署到正式环境？",
    "chat_id": "123456789",
    "inline_buttons": [[{"text": "好", "callback_data": "deploy:yes"}, {"text": "不要", "callback_data": "deploy:no"}]]
  }
}
```

请替换聊天室及用户 ID，并使用发送结果的消息 ID，多段时使用 `last_message_id`。等待两种选项，仅 `updates[0].text` 等于 `deploy:yes` 才代表确认。超时或其他结果均未获授权。

```json
{
  "tool": "wait_for_reply",
  "arguments": { "chat_id": "123456789", "target_message_id": 9527, "user_id": "123456789", "types": ["callback_query"], "timeout": 25, "auto_answer": false }
}
```

```json
{
  "tool": "answer_callback_query",
  "arguments": { "callback_query_id": "<updates[0].payload.callback_query_id>", "text": "已收到选择" }
}
```

> 💡 需先于[設定](configuration.md)设置白名单。`get_updates` 适合一次性非阻塞查看（可加 `mark_read: false` 先查看不消耗更新）；`wait_for_reply` 则是长轮询直到收到回复。按钮点击会在取回当下自动应答；仅当需要自定义提示、弹窗或网址时才传 `auto_answer: false` 并改用 `answer_callback_query`。

> 💡 未提供 `chat_id` 时，消息送到 `TELEGRAM_DEFAULT_CHAT_ID`；明确传入 `chat_id` 即可发送给任何用户、群组或频道——见上方[設定](configuration.md)。
