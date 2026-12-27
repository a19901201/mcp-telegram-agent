# 互动接收（白名单）行为

`wait_for_reply(chat_id="100", target_message_id=9527, user_id="888", callback_data="go")` 只等指定用户点击该消息的指定按钮。省略 `callback_data` 也接受直接回复。条件叠加于白名单；指定来源消息时须明确提供或从默认值取得数字聊天室 ID。

精准等待会在内存暂存其他符合白名单的事件，每个 Bot 最多 100 条，满时停止等待。请用 `get_updates` 指定相关聊天室及类型取回；重启会清空暂存，延迟处理的按钮可能过期。下方一般消耗规则适用于未指定精准条件的读取。

`TELEGRAM_RECEIVE_SCOPE=default` 在未指定 `chat_id` 时使用默认聊天室。`allowlist` 移除此额外筛选，可接收多个聊天室。明确指定聊天室会缩小范围。发送行为不变。

例如默认聊天室为 `100`，聊天室白名单为 `100,200`。未传 `chat_id` 时，`default` 只收 100，`allowlist` 可收两者。过滤掉的事件也可能被消耗。

* 自 0.3.4 起各 Bot 分开记录 offset，不再读取旧共享文件。升级后可用 `mark_read: false` 预览。事件完全没有可比对的 ID 时会放行，例如仅设聊天室名单时的投票回答；请设置用户名单以限制回答者。
* `TELEGRAM_ALLOWED_CHAT_IDS` 匹配聊天室 ID，群组为负数。`poll_answer` 没有聊天室 ID。
* `TELEGRAM_ALLOWED_USER_IDS` — User ID 白名单（逗号分隔）；已设置时，更新也会以 User ID 过滤。更新只要命中**任一**已设置的名单即放行（未设置的名单不参与判定）。
* 使用 `mark_read: false` 预览最早的一批待处理事件，不推进 offset。
* limit 只限制单次返回笔数：offset 仅推进到实际返回的最后一笔，被截断的其余符合项目会留待下次调用。未符合白名单或 types 条件的更新仍会被读取推进（offset 为单一数据流，无法单独保留某个类型或某间聊天室的更新）。
* 未设置白名单时，`get_updates` / `wait_for_reply` 只会返回设置提示。修改 `env` 后请重启 MCP 服务器。

> ⚠️ **时机是关键：** Telegram 的 callback_query 只有数秒有效。`get_updates` 与 `wait_for_reply` 预设开启 `auto_answer`，取回按钮点击的当下就会自动应答；仅当关闭该选项时，才需要在收到按钮点击后立刻调用 `answer_callback_query`——间隔过长会收到 `query is too old`（平台限制，并非程序错误）。

同一服务器会依次处理同一 Bot 的收件，请只启动一个轮询进程。`check_connection` 会提示无效或重复的 ID，并在 `receive.deferred` 显示暂存数量、类型及聊天室 ID。只有同时设置 `answer_deferred: true` 和 `auto_answer: true` 才会提前应答暂存按钮；需要手动应答时请保持提前应答关闭。
