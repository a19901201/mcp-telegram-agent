## 🧰 工具列表

`send_text_message` 默认自动分段，可用 `auto_split: false` 关闭，或用 `show_part_numbers: true` 显示编号。按钮只附在末段。多段返回 JSON，含 `message_ids`、`last_message_id`，失败时附 `failed_part`；重发前先确认送达情况。请保持格式成对，避免超长链接。

- `send_text_message` — 发送 Markdown 与 HTML 格式化文字，支持内联按钮；亦可清除残留的底部键盘。
- `send_local_document` — 传送各类本机报告、CSV、ZIP 或源代码文件，单档上限 50 MB。
- `send_local_photo` — 发送图片文件并支持即时全屏预览，单档上限 10 MB。
- `send_local_video` — 发送本机视频并支持内嵌播放器，单档上限 50 MB。
- `send_local_audio_or_voice` — 发送音频或语音留言，单档上限 50 MB。
- `send_media_album` — 批量发送 2 至 10 张图片或视频组成相册轮播；照片单档 10 MB、视频单档 50 MB、总和上限 50 MB。
- `send_poll` — 创建互动式单选、多选投票或附带解析的标准测验。
- `send_location` — 传送经纬度地理位置坐标地图。
- `send_contact` — 传送名片联系人信息。
- `send_dice` — 发送随机动画表情，如骰子与老虎机等。
- `send_chat_action` — 向客户端显示当前操作状态，如输入中与上传文件中。
- `edit_message_text` — 动态更新既有消息的文字与内联按钮（不支持底部键盘）；省略 `inline_buttons` 会清空既有按钮。
- `delete_message` — 清理特定暂存或历史消息。
- `get_updates` — 一次性拉取待处理更新（消息、按钮点击、投票作答），不等待新消息。
- `wait_for_reply` — 长轮询等待用户下一条回复，超时自动返回。
- `answer_callback_query` — 回应内联按钮点击以关闭加载动画，可附提示文字或打开网址。
- `check_connection` — 检查 Bot 身份、聊天室访问和轮询设置，不发送消息。
- `get_bot_info` — Bot 身份与能力
- `get_chat_info` — 聊天室信息

> ℹ️ **按钮简写与文件限制：** 内联按钮可传完整对象（`text` 搭配 `url` 或 `callback_data`），也可直接传字符串简写（文字与 `callback_data` 同值）；`callback_data` 超过 64 字节会自动安全截断。本机文件在上传前会先验证，0 字节或超过上限会直接返回错误，不会产生失败的上传；`edit_message_text` 仅能操作内联按钮，无法设置或移除底部回复键盘。

### `send_text_message`

纯文本请用 `parse_mode: "Plain"`。不同操作若截断至 64 字节后相同，会在发送前返回错误，请改用简短且唯一的按钮识别值。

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
