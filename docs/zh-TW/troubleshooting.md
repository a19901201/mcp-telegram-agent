# 故障排除

`check_connection` — 檢查 Bot 身分、聊天室存取與輪詢設定，不發送訊息。

- `TOKEN_CONFIGURATION` / `INVALID_BOT_TOKEN`：核對環境變數與 BotFather 權杖，不要將權杖貼到對話。
- `CHAT_UNAVAILABLE`：核對 ID、在私聊傳送 `/start` 或將 Bot 加入群組。查詢成功不保證能發送。
- `WEBHOOK_ACTIVE` / 409：請用專屬 Bot 並只開一個輪詢實例。工具會保留現有 Webhook。
- `NETWORK_ERROR` / `RATE_LIMITED`：檢查網路或稍後重試，此時權杖有效性未確定。
- `CHECK_STATE_DIRECTORY`：確認 `TELEGRAM_STATE_DIR` 讀寫權限。
