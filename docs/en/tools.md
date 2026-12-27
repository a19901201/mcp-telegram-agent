## 🧰 Available Tools

`send_text_message` splits long text by default (`auto_split: false` disables it). Set `show_part_numbers: true` for numbering. Buttons appear on the final part only. Multiple parts return JSON with `message_ids`, `last_message_id` and, on failure, `failed_part`. Check delivery before resending. Keep markup balanced and avoid oversized links.

- `send_text_message` — Send Markdown/HTML text with inline buttons; can also clear a stale reply keyboard.
- `send_local_document` — Send any local file (PDF, CSV, code, logs, archives); 50 MB per file.
- `send_local_photo` — Send image files with captions and inline buttons; 10 MB per file.
- `send_local_video` — Send video files as native players; 50 MB per file.
- `send_local_audio_or_voice` — Send music tracks or native voice notes; 50 MB per file.
- `send_media_album` — Deliver 2 to 10 photos or videos as a grouped carousel; 10 MB per photo, 50 MB per video, 50 MB total.
- `send_poll` — Create interactive single/multiple choice polls or scored quizzes.
- `send_location` — Broadcast map location points via coordinates.
- `send_contact` — Share phone contact cards.
- `send_dice` — Send animated dice, basketball, football, or slot machines.
- `send_chat_action` — Display temporary bot statuses (typing, uploading).
- `edit_message_text` — Update the text or inline buttons of a sent message (reply keyboards excluded); omitting `inline_buttons` clears them.
- `delete_message` — Clean up or remove specific messages.
- `get_updates` — Fetch pending updates once (messages, button clicks, poll answers) without waiting.
- `wait_for_reply` — Long-poll until the next user reply arrives, with a timeout.
- `answer_callback_query` — Acknowledge a button press to stop its loading spinner; optional alert text or URL.
- `check_connection` — Check bot identity, chat access and polling configuration. No messages are sent.
- `get_bot_info` — Bot identity and capabilities
- `get_chat_info` — Chat details

> ℹ️ **Button shorthand & file limits:** each inline button may be a full object (`text` plus `url` or `callback_data`) or a plain string shorthand (label and `callback_data` share the same value); `callback_data` longer than 64 bytes is safely truncated. Local files are validated before upload — a 0-byte or oversized file returns an error instead of a failed upload. `edit_message_text` only manages inline buttons and cannot set or clear the bottom reply keyboard.

### `send_text_message`

Use `parse_mode: "Plain"` for literal text. Distinct actions that collide after 64-byte truncation are rejected before sending. Use short, unique callback values.

- `text`: `required`
- `chat_id`: `null`
- `parse_mode`: `"Markdown"`
- `disable_notification`: `false`
- `protect_content`: `false`
- `inline_buttons`: `null`
- `remove_keyboard`: `false`
- `auto_split`: `true`
- `show_part_numbers`: `false`

### `send_chat_action`

- `action`: `"typing"`
- `chat_id`: `null`

### `send_local_document`

- `file_path`: `required`
- `caption`: `""`
- `chat_id`: `null`
- `parse_mode`: `"Markdown"`
- `disable_notification`: `false`
- `inline_buttons`: `null`

### `send_local_photo`

- `photo_path`: `required`
- `caption`: `""`
- `chat_id`: `null`
- `parse_mode`: `"Markdown"`
- `inline_buttons`: `null`

### `send_local_video`

- `video_path`: `required`
- `caption`: `""`
- `duration`: `null`
- `width`: `null`
- `height`: `null`
- `supports_streaming`: `true`
- `chat_id`: `null`
- `inline_buttons`: `null`

### `send_local_audio_or_voice`

- `file_path`: `required`
- `mode`: `"audio"`
- `caption`: `""`
- `title`: `""`
- `performer`: `""`
- `duration`: `null`
- `chat_id`: `null`
- `inline_buttons`: `null`

### `send_media_album`

- `file_paths`: `required`
- `caption`: `""`
- `chat_id`: `null`
- `disable_notification`: `false`
- `protect_content`: `false`

### `send_poll`

- `question`: `required`
- `options`: `required`
- `type`: `"regular"`
- `is_anonymous`: `true`
- `allows_multiple_answers`: `false`
- `correct_option_id`: `null`
- `explanation`: `""`
- `chat_id`: `null`

### `send_location`

- `latitude`: `required`
- `longitude`: `required`
- `chat_id`: `null`

### `send_contact`

- `phone_number`: `required`
- `first_name`: `required`
- `last_name`: `""`
- `chat_id`: `null`

### `send_dice`

- `emoji`: `"🎲"`
- `chat_id`: `null`

### `edit_message_text`

- `message_id`: `required`
- `text`: `required`
- `chat_id`: `null`
- `parse_mode`: `"Markdown"`
- `inline_buttons`: `null`

### `delete_message`

- `message_id`: `required`
- `chat_id`: `null`

### `get_updates`

- `chat_id`: `null`
- `types`: `null`
- `limit`: `20`
- `mark_read`: `true`
- `auto_answer`: `true`

### `wait_for_reply`

- `chat_id`: `null`
- `types`: `null`
- `timeout`: `25`
- `poll_interval`: `2`
- `target_message_id`: `null`
- `user_id`: `null`
- `callback_data`: `null`
- `answer_deferred`: `false`
- `auto_answer`: `true`

### `answer_callback_query`

- `callback_query_id`: `required`
- `text`: `""`
- `show_alert`: `false`
- `url`: `null`
- `cache_time`: `0`

### `get_bot_info`


### `get_chat_info`

- `chat_id`: `null`

### `check_connection`

- `chat_id`: `null`
