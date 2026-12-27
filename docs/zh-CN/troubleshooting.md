# 故障排除

`check_connection` — 检查 Bot 身份、聊天室访问和轮询设置，不发送消息。

- `TOKEN_CONFIGURATION` / `INVALID_BOT_TOKEN`：核对环境变量与 BotFather 令牌，不要将令牌贴到对话。
- `CHAT_UNAVAILABLE`：核对 ID、在私聊发送 `/start` 或将 Bot 加入群组。查询成功不保证能发送。
- `WEBHOOK_ACTIVE` / 409：请用专属 Bot 并只开一个轮询实例。工具会保留现有 Webhook。
- `NETWORK_ERROR` / `RATE_LIMITED`：检查网络或稍后重试，此时令牌有效性未确定。
- `CHECK_STATE_DIRECTORY`：确认 `TELEGRAM_STATE_DIR` 读写权限。
