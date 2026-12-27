# 互动接收（白名单）行为

`TELEGRAM_RECEIVE_SCOPE=default` 在未指定 `chat_id` 时使用默认聊天室。`allowlist` 移除此额外筛选，可接收多个聊天室。明确指定聊天室会缩小范围。发送行为不变。

例如默认聊天室为 `100`，聊天室白名单为 `100,200`。未传 `chat_id` 时，`default` 只收 100，`allowlist` 可收两者。过滤掉的事件也可能被消耗。

* 自 0.3.4 起各 Bot 分开记录 offset，不再读取旧共享文件。升级后可用 `mark_read: false` 预览。事件完全没有可比对的 ID 时会放行，例如仅设聊天室名单时的投票回答；请设置用户名单以限制回答者。
* `TELEGRAM_ALLOWED_CHAT_IDS` 匹配聊天室 ID，群组为负数。`poll_answer` 没有聊天室 ID。
* `TELEGRAM_ALLOWED_USER_IDS` — User ID 白名单（逗号分隔）；已设置时，更新也会以 User ID 过滤。更新只要命中**任一**已设置的名单即放行（未设置的名单不参与判定）。
* 使用 `mark_read: false` 预览最早的一批待处理事件，不推进 offset。
* limit 只限制单次返回笔数：offset 仅推进到实际返回的最后一笔，被截断的其余符合项目会留待下次调用。未符合白名单或 types 条件的更新仍会被读取推进（offset 为单一数据流，无法单独保留某个类型或某间聊天室的更新）。
* 未设置白名单时，`get_updates` / `wait_for_reply` 只会返回设置提示。修改 `env` 后请重启 MCP 服务器。

> ⚠️ **时机是关键：** Telegram 的 callback_query 只有数秒有效。`get_updates` 与 `wait_for_reply` 预设开启 `auto_answer`，取回按钮点击的当下就会自动应答；仅当关闭该选项时，才需要在收到按钮点击后立刻调用 `answer_callback_query`——间隔过长会收到 `query is too old`（平台限制，并非程序错误）。
