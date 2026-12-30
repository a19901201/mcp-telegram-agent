<div align="center">

# 📬 mcp-telegram-agent

让 AI 助手通过 Bot 发送 Telegram 通知、文件和按钮，无需登录个人账号。

[![PyPI Version](https://badge.fury.io/py/mcp-telegram-agent.svg)](https://pypi.org/project/mcp-telegram-agent/)
[![Python Versions](https://img.shields.io/pypi/pyversions/mcp-telegram-agent?logo=python)](https://pypi.org/project/mcp-telegram-agent/)
[![PyPI Downloads](https://static.pepy.tech/personalized-badge/mcp-telegram-agent?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=BLUE&left_text=downloads)](https://pepy.tech/projects/mcp-telegram-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/a19901201/mcp-telegram-agent/blob/main/LICENSE)

[English](https://github.com/a19901201/mcp-telegram-agent/blob/main/README.md) · [繁體中文](https://github.com/a19901201/mcp-telegram-agent/blob/main/README.zh-TW.md) · **简体中文**

</div>

## 🚀 快速开始

### 1️⃣ 申请 Telegram 机器人并获取 Token

1. 打开 Telegram 搜索 **@BotFather**（有蓝色勾勾认证）。
2. 发送 `/newbot`，按提示输入显示名称，再取一个以 `bot` 结尾的账号名（如 `my_alert_bot`）。
3. **重要**：打开新机器人的聊天窗口按下 **Start**（或发送 `/start`）。用户若从未与机器人开启过对话，机器人是无法主动发消息给他的。

### 2️⃣ 获取个人 Chat ID

私聊可向 @userinfobot 查询自己的数字 ID。将 BotFather 令牌存入客户端环境变量 `WSV_TELEGRAM_BOT_TOKEN`。安装 Python 3.10+ 与 [uv](https://docs.astral.sh/uv/)，选用以下一种配置，将 `123456789` 换成自己的 ID。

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

默认聊天室用于发送和接收。没有设置任何白名单时，接收功能停用。

## 试着对 AI 说

- 用 `check_connection` 检查 Telegram 设置。
- 通知我构建完成，并附上 PDF 报告。
- 发送确认和取消按钮，等待我的选择。

## 进阶文档

- [完整配置](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-CN/configuration.md)
- [多聊天室与交互接收](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-CN/interactive.md)
- [工具参数](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-CN/tools.md)
- [示例](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-CN/examples.md)
- [故障排除](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/zh-CN/troubleshooting.md)
- [Context7 AI 助手文档](https://context7.com/a19901201/mcp-telegram-agent)
- [安全政策与威胁模型](https://github.com/a19901201/mcp-telegram-agent/blob/main/SECURITY.md)
- [开发流程](https://github.com/a19901201/mcp-telegram-agent/blob/main/docs/development.md)

## 📄 授权条款

本项目采用 MIT 授权协议开源发布。

---

## MCP Registry 注册信息

[![mcp-telegram-agent MCP server – Glama 质量与维护评分](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent/badges/score.svg)](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent)
