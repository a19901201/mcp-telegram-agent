<!-- mcp-name: io.github.a19901201/mcp-telegram-agent -->


<div align="center">

# 📬 mcp-telegram-agent

Send Telegram notifications, files and buttons from your AI assistant using a bot. No personal account login required.

[![PyPI Version](https://badge.fury.io/py/mcp-telegram-agent.svg)](https://pypi.org/project/mcp-telegram-agent/)
[![Python Versions](https://img.shields.io/pypi/pyversions/mcp-telegram-agent?logo=python)](https://pypi.org/project/mcp-telegram-agent/)
[![PyPI Downloads](https://static.pepy.tech/personalized-badge/mcp-telegram-agent?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=BLUE&left_text=downloads)](https://pepy.tech/projects/mcp-telegram-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/a19901201/mcp-telegram-agent/blob/main/LICENSE)

**English** · [繁體中文](https://github.com/a19901201/mcp-telegram-agent/blob/main/README.zh-TW.md) · [简体中文](https://github.com/a19901201/mcp-telegram-agent/blob/main/README.zh-CN.md)

</div>

## 🚀 Quick Start

### 1️⃣ Create a Telegram Bot & Get the Token

1. Open Telegram and search for **@BotFather** (verified blue check).
2. Send `/newbot` and follow the prompts: choose a display name, then a username ending in `bot` (e.g. `my_alert_bot`).
3. **Important**: open your new bot's chat and press **Start** (or send `/start`). A bot cannot message a user who has never started a conversation with it.

### 2️⃣ Get Your Personal Chat ID

For a private chat, ask @userinfobot for your numeric user ID. Store the BotFather token in `WSV_TELEGRAM_BOT_TOKEN` in the client environment. Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Choose one example below and replace `123456789` with your ID.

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

The default chat is used for sending and receiving. Without an allowlist, receiving is disabled.

## Try asking

- Check my Telegram connection with `check_connection`.
- Send a build notification and the PDF report.
- Send confirmation buttons and wait for my choice.

## Guides

- [Configuration](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/en/configuration.md)
- [Multiple chats and replies](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/en/interactive.md)
- [Tools](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/en/tools.md)
- [Examples](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/en/examples.md)
- [Troubleshooting](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/en/troubleshooting.md)
- [Context7 documentation for AI agents](https://context7.com/a19901201/mcp-telegram-agent)
- [Security policy](https://github.com/a19901201/mcp-telegram-agent/blob/main/SECURITY.md)
- [Development](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/development.md)

## 📄 License

This project is licensed under the MIT License.


---

## MCP Registry

[![mcp-telegram-agent MCP server – quality and maintenance score on Glama](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent/badges/score.svg)](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent)
