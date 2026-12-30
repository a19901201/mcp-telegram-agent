<div align="center">

# 📬 mcp-telegram-agent

讓 AI 助手透過 Bot 傳送 Telegram 通知、檔案和按鈕，無須登入個人帳號。

[![PyPI Version](https://badge.fury.io/py/mcp-telegram-agent.svg)](https://pypi.org/project/mcp-telegram-agent/)
[![Python Versions](https://img.shields.io/pypi/pyversions/mcp-telegram-agent?logo=python)](https://pypi.org/project/mcp-telegram-agent/)
[![PyPI Downloads](https://static.pepy.tech/personalized-badge/mcp-telegram-agent?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=BLUE&left_text=downloads)](https://pepy.tech/projects/mcp-telegram-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/a19901201/mcp-telegram-agent/blob/main/LICENSE)

[English](https://github.com/a19901201/mcp-telegram-agent/blob/main/README.md) · **繁體中文** · [简体中文](https://github.com/a19901201/mcp-telegram-agent/blob/main/README.zh-CN.md)

</div>

## 🚀 快速開始

### 1️⃣ 申請 Telegram 機器人並取得 Token

1. 開啟 Telegram 搜尋 **@BotFather**（有藍色勾勾認證）。
2. 傳送 `/newbot`，依提示輸入顯示名稱，再取一個以 `bot` 結尾的帳號名（如 `my_alert_bot`）。
3. **重要**：開啟新機器人的聊天視窗按下 **Start**（或傳送 `/start`）。使用者若從未與機器人開啟對話，機器人是無法主動傳訊給他的。

### 2️⃣ 取得個人 Chat ID

私聊可向 @userinfobot 查詢自己的數字 ID。將 BotFather 權杖存入用戶端環境變數 `WSV_TELEGRAM_BOT_TOKEN`。安裝 Python 3.10+ 與 [uv](https://docs.astral.sh/uv/)，選用以下一種配置，將 `123456789` 換成自己的 ID。

### 3️⃣ `mcpServers` · Claude Desktop / Cline

```json
{
  "mcpServers": {
    "Telegram": {
      "command": "uvx",
      "args": [
        "mcp-telegram-agent@latest"
      ],
      "env": {
        "TELEGRAM_BOT_TOKEN": "${env:WSV_TELEGRAM_BOT_TOKEN}",
        "TELEGRAM_DEFAULT_CHAT_ID": "123456789",
        "TELEGRAM_ALLOWED_USER_IDS": "123456789"
      }
    }
  }
}
```

### OpenCode V2 · `opencode.json`

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "Telegram": {
        "type": "local",
        "command": [
          "uvx",
          "mcp-telegram-agent@latest"
        ],
        "environment": {
          "TELEGRAM_BOT_TOKEN": "{env:WSV_TELEGRAM_BOT_TOKEN}",
          "TELEGRAM_DEFAULT_CHAT_ID": "123456789",
          "TELEGRAM_ALLOWED_USER_IDS": "123456789"
        }
      }
    }
  }
}
```

預設聊天室用於發送和接收。沒有設定任何白名單時，接收功能停用。

## 試著對 AI 說

- 用 `check_connection` 檢查 Telegram 設定。
- 通知我建置完成，並附上 PDF 報告。
- 傳送確認與取消按鈕，等待我的選擇。

## 進階文件

- [完整設定](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-TW/configuration.md)
- [多聊天室與互動接收](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-TW/interactive.md)
- [工具參數](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-TW/tools.md)
- [範例](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-TW/examples.md)
- [故障排除](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-TW/troubleshooting.md)
- [Context7 AI 助理文件](https://context7.com/a19901201/mcp-telegram-agent)
- [安全政策與威脅模型](https://github.com/a19901201/mcp-telegram-agent/blob/main/SECURITY.md)
- [開發流程](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/development.md)

## 📄 授權條款

本專案採用 MIT 授權協議開源發布。

---

## MCP Registry 註冊資訊

[![mcp-telegram-agent MCP server – Glama 品質與維護評分](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent/badges/score.svg)](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent)
