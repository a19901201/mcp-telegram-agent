# Troubleshooting

`check_connection` — Check bot identity, chat access and polling configuration. No messages are sent.

- `TOKEN_CONFIGURATION` / `INVALID_BOT_TOKEN`: verify the environment variable and token with BotFather. Never paste it into chat.
- `CHAT_UNAVAILABLE`: check the ID, start the private chat or add the bot to the group. Lookup alone cannot verify delivery.
- `WEBHOOK_ACTIVE` / 409: choose a dedicated bot with one poller. The tool leaves webhooks intact.
- `NETWORK_ERROR` / `RATE_LIMITED`: check connectivity or retry later. Token validity is unknown.
- `CHECK_STATE_DIRECTORY`: check permissions for `TELEGRAM_STATE_DIR`.
