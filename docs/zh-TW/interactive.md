# 互動接收（白名單）行為

`TELEGRAM_RECEIVE_SCOPE=default` 在未指定 `chat_id` 時套用預設聊天室。`allowlist` 移除此額外篩選，可接收多個聊天室。明確指定聊天室會縮小範圍。發送行為不變。

例如預設聊天室為 `100`，聊天室白名單為 `100,200`。未傳 `chat_id` 時，`default` 只收 100，`allowlist` 可收兩者。篩掉的事件也可能被消耗。

* 自 0.3.4 起各 Bot 分開記錄 offset，舊共用檔不再讀取。升級後可用 `mark_read: false` 預覽。事件完全沒有可比對的 ID 時會放行，例如僅設聊天室名單時的投票回答；請設定使用者名單以限制回答者。
* `TELEGRAM_ALLOWED_CHAT_IDS` 比對聊天室 ID，群組為負數。`poll_answer` 沒有聊天室 ID。
* `TELEGRAM_ALLOWED_USER_IDS` — User ID 白名單（逗號分隔）；已設定時，更新也會以 User ID 過濾。更新只要命中**任一**已設定的名單即放行（未設定的名單不參與判定）。
* 使用 `mark_read: false` 預覽最早的一批待處理事件，不推進 offset。
* limit 只限制單次回傳筆數：offset 僅推進到實際回傳的最後一筆，被截斷的其餘符合項目會留待下次呼叫。未符合白名單或 types 條件的更新仍會被讀取推進（offset 為單一串流，無法單獨保留某個型別或某間聊天室的更新）。
* 未設定白名單時，`get_updates` / `wait_for_reply` 只會回傳設定提示。修改 `env` 後請重啟 MCP 伺服器。

> ⚠️ **時間是關鍵：** Telegram 的 callback_query 只有數秒有效。`get_updates` 與 `wait_for_reply` 預設開啟 `auto_answer`，取回按鈕點擊的當下就會自動應答；僅當關閉該選項時，才需要在收到按鈕點擊後立刻呼叫 `answer_callback_query`——間隔過長會收到 `query is too old`（平台限制，並非程式錯誤）。
