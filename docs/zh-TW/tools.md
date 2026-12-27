## 🧰 提供之工具列表

`send_text_message` 預設自動分段，可用 `auto_split: false` 關閉，或用 `show_part_numbers: true` 顯示編號。按鈕只附在末段。多段回傳 JSON，含 `message_ids`、`last_message_id`，失敗時附 `failed_part`；重送前先確認送達狀況。請保持格式成對，避免超長連結。

- `send_text_message` — 發送 Markdown 與 HTML 格式化文字，支援行內按鈕；亦可清除殘留的底部鍵盤。
- `send_local_document` — 傳送各類本機報告、CSV、ZIP 或原始碼檔案，單檔上限 50 MB。
- `send_local_photo` — 發送圖片檔案並支援即時全螢幕預覽，單檔上限 10 MB。
- `send_local_video` — 發送本機影片並支援內嵌播放器，單檔上限 50 MB。
- `send_local_audio_or_voice` — 發送音訊或語音留言，單檔上限 50 MB。
- `send_media_album` — 批次發送 2 至 10 張圖片或影片組成相簿輪播；照片單檔 10 MB、影片單檔 50 MB、總和上限 50 MB。
- `send_poll` — 建立互動式單選、多選投票或附帶解析之標準測驗。
- `send_location` — 傳送經緯度地理位置座標地圖。
- `send_contact` — 傳送名片聯絡人資訊。
- `send_dice` — 發送隨機動畫表情，如骰子與拉霸機等。
- `send_chat_action` — 向用戶端顯示當前操作狀態，如打字中與上傳檔案中。
- `edit_message_text` — 動態更新既有訊息的文字與行內按鈕（不支援底部鍵盤）；省略 `inline_buttons` 會清空既有按鈕。
- `delete_message` — 清理特定暫存或歷史訊息。
- `get_updates` — 一次性拉取待處理更新（訊息、按鈕點擊、投票作答），不等待新訊息。
- `wait_for_reply` — 長輪詢等待使用者下一則回覆，逾時自動返回。
- `answer_callback_query` — 回應行內按鈕點擊以關閉載入動畫，可附提示文字或開啟網址。
- `check_connection` — 檢查 Bot 身分、聊天室存取與輪詢設定，不發送訊息。
- `get_bot_info` — Bot 身分與能力
- `get_chat_info` — 聊天室資訊

> ℹ️ **按鈕簡寫與檔案限制：** 行內按鈕可傳完整物件（`text` 搭配 `url` 或 `callback_data`），也可直接傳字串簡寫（文字與 `callback_data` 同值）；`callback_data` 超過 64 位元組會自動安全截斷。本機檔案在上傳前會先驗證，0 位元組或超過上限會直接回傳錯誤，不會產生失敗的上傳；`edit_message_text` 僅能操作行內按鈕，無法設定或移除底部回覆鍵盤。

### `send_text_message`

純文字請用 `parse_mode: "Plain"`。不同操作若截斷至 64 位元組後同值，會在發送前回報錯誤，請改用簡短且唯一的按鈕識別值。

- `text`: `必填`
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

- `file_path`: `必填`
- `caption`: `""`
- `chat_id`: `null`
- `parse_mode`: `"Markdown"`
- `disable_notification`: `false`
- `inline_buttons`: `null`

### `send_local_photo`

- `photo_path`: `必填`
- `caption`: `""`
- `chat_id`: `null`
- `parse_mode`: `"Markdown"`
- `inline_buttons`: `null`

### `send_local_video`

- `video_path`: `必填`
- `caption`: `""`
- `duration`: `null`
- `width`: `null`
- `height`: `null`
- `supports_streaming`: `true`
- `chat_id`: `null`
- `inline_buttons`: `null`

### `send_local_audio_or_voice`

- `file_path`: `必填`
- `mode`: `"audio"`
- `caption`: `""`
- `title`: `""`
- `performer`: `""`
- `duration`: `null`
- `chat_id`: `null`
- `inline_buttons`: `null`

### `send_media_album`

- `file_paths`: `必填`
- `caption`: `""`
- `chat_id`: `null`
- `disable_notification`: `false`
- `protect_content`: `false`

### `send_poll`

- `question`: `必填`
- `options`: `必填`
- `type`: `"regular"`
- `is_anonymous`: `true`
- `allows_multiple_answers`: `false`
- `correct_option_id`: `null`
- `explanation`: `""`
- `chat_id`: `null`

### `send_location`

- `latitude`: `必填`
- `longitude`: `必填`
- `chat_id`: `null`

### `send_contact`

- `phone_number`: `必填`
- `first_name`: `必填`
- `last_name`: `""`
- `chat_id`: `null`

### `send_dice`

- `emoji`: `"🎲"`
- `chat_id`: `null`

### `edit_message_text`

- `message_id`: `必填`
- `text`: `必填`
- `chat_id`: `null`
- `parse_mode`: `"Markdown"`
- `inline_buttons`: `null`

### `delete_message`

- `message_id`: `必填`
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

- `callback_query_id`: `必填`
- `text`: `""`
- `show_alert`: `false`
- `url`: `null`
- `cache_time`: `0`

### `get_bot_info`


### `get_chat_info`

- `chat_id`: `null`

### `check_connection`

- `chat_id`: `null`
