# Interactive Receive (Allowlist) Behavior

`TELEGRAM_RECEIVE_SCOPE=default` uses the default chat when `chat_id` is omitted. `allowlist` removes this extra filter. Explicit chat IDs narrow the result. Sending is unchanged.

Example: default chat `100`, allowed chats `100,200`. With no explicit `chat_id`, `default` selects 100; `allowlist` accepts both. Filtering may consume skipped events.

* Since 0.3.4 each bot tracks its own offset. The old shared file is ignored; preview pending updates with `mark_read: false` after upgrading. If no configured list can be evaluated (e.g. a poll answer with only a chat list), the event passes. Configure a user list for poll answers.
* `TELEGRAM_ALLOWED_CHAT_IDS` matches chat IDs, including negative group IDs. `poll_answer` has no chat ID.
* `TELEGRAM_ALLOWED_USER_IDS` — comma-separated user allowlist; when set, updates are also filtered by user ID. An update passes if it hits **any** configured list (each unset list is simply ignored).
* Use `mark_read: false` to preview the oldest pending batch without advancing the offset.
* `limit` only caps how many matching updates are returned per call: the offset advances only past the last returned update, so the remaining matches stay queued for the next call. Updates that don't match the allowlist or `types` are still consumed — the offset is a single stream, so a single type or chat cannot be held back.
* Without an allowlist, `get_updates` / `wait_for_reply` return a setup hint instead of updates. Restart the MCP server after editing `env`.

> ⚠️ **Timing matters:** Telegram keeps a callback query valid for only a few seconds. `get_updates` and `wait_for_reply` answer button clicks automatically right when they are received (default `auto_answer: true`); only if you disable it must you call `answer_callback_query` immediately after a click is returned — long gaps are rejected with `query is too old` (a platform limit, not a bug).
