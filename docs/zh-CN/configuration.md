### 发送到群组或频道（可选）

* 先**把机器人加入群组**（群组设置 → 加入成员）。频道则须将机器人设为**管理员**才能发文。
* **群组 ID 为负数**（如 `-1001234567890`）。获取方式：
  * 临时把 `@userinfobot` 拉进群组，转发一条群组消息给它即可查得；**或**
  * 先在 @BotFather 执行 `/setprivacy` → 选择你的机器人 → **Disable**（关闭隐私模式），在群组内发一条消息后，再以 `getUpdates` 查询。
* 机器人一旦成为群组／频道成员，即可直接发送消息，无需额外配置。

### 运行时发送到任意 Chat

`TELEGRAM_DEFAULT_CHAT_ID` 只是**默认收件人**。发送工具接受可选的 `chat_id` 参数，你可以直接对 AI 代理说「把这条消息发到 chat ID -1001234567890」：

* **未提供** `chat_id` → 消息送到配置文件中的 `TELEGRAM_DEFAULT_CHAT_ID`。
* **有提供** `chat_id` → 消息改送到指定的用户／群组／频道。
* 前提：机器人必须已在该群组／频道内（或该用户已对机器人按过 Start）。

### 客户端配置示例

各客户端使用的 MCP 配置结构不同：通用格式读取顶层 `mcpServers` 对象，OpenCode V2 则读取 `mcp.servers`，且**不兼容 V1 的 MCP 顶层 `mcpServers` 格式**。请依你使用的客户端选择对应区块。

#### 📋 共用说明
`TELEGRAM_RECEIVE_SCOPE=default` 在未指定 `chat_id` 时使用默认聊天室。`allowlist` 移除此额外筛选，可接收多个聊天室。明确指定聊天室会缩小范围。发送行为不变。

* `TELEGRAM_BOT_TOKEN` — 你的 Bot Token，所有发送类工具的必要凭证。
* `TELEGRAM_DEFAULT_CHAT_ID` — 默认收件人；工具调用未提供 `chat_id` 时的目标。
* `TELEGRAM_ALLOWED_CHAT_IDS`／`TELEGRAM_ALLOWED_USER_IDS` — 互动接收白名单，让 AI 代理能「读回」你的回复（文字消息、内联按钮点击、投票作答），详见[互动接收](interactive.md)。省略时互动接收关闭，`get_updates` / `wait_for_reply` 会返回设置提示。
* `TELEGRAM_STATE_DIR`（未列入示例的进阶选项）— `getUpdates` offset 持久化文件的存放目录，未设置时默认写入系统临时目录下的 `mcp-telegram-agent` 子目录。

> 💡 想先进行不带凭证的试运行，可整段省略 `env` 区块（OpenCode V2 为 `environment` 区块），之后依工具返回的错误提示逐项补齐即可。

#### 🅰️ 通用 `mcpServers` 格式

在 MCP 配置文件（例如 `claude_desktop_config.json`）中加入以下内容；也支持 Cline（`cline_mcp_settings.json`）。

##### ✅ 推荐配置（启用全部功能）

一个区块同时启用**发送**与**互动接收**——填入你的令牌、chat_id 与白名单即可：

```json
{
  "mcpServers": {
    "Telegram": {
      "command": "uvx",
      "args": ["mcp-telegram-agent@latest"],
      "env": {
        "TELEGRAM_BOT_TOKEN": "你的_BOT_TOKEN",
        "TELEGRAM_DEFAULT_CHAT_ID": "你的_CHAT_ID",
        "TELEGRAM_ALLOWED_CHAT_IDS": "你的_CHAT_ID,你的第二个_CHAT_ID",
        "TELEGRAM_ALLOWED_USER_IDS": "你的_USER_ID"
      }
    }
  }
}
```

<details>
<summary>🖥️ 命令行参数与免明文 Token 示例（可选）</summary>

所有 CLI 参数均为选填，且优先于对应的环境变量；全部省略时，行为与仅靠环境变量启动完全相同。若不想在配置文件中放明文 Token，可使用以下写法。

* `--token <TOKEN_OR_ENV_NAME>` — 可传明文 Token、纯环境变量名称，或单一 `${env:变量名称}` 占位符（优先于 `TELEGRAM_BOT_TOKEN`）：
  * `--token 123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx` — 直接作为明文 Token；不建议写在共用配置文件中。
  * `--token WSV_TELEGRAM_BOT_TOKEN` — 从该环境变量读取 Token，适合宿主会把环境变量传入 MCP 子进程的情况。
  * `--token ${env:WSV_TELEGRAM_BOT_TOKEN}` — 同样从该环境变量解析；若宿主未展开 `${env:...}`，服务器会自行解析。
  * `env` 区块中的 `TELEGRAM_BOT_TOKEN` 也可填单一 `${env:变量名称}`。Windows 上若进程环境读不到该变量，会回退读取用户环境变量注册表 `HKCU\Environment`。
  * 具名变量未设置或为空时，服务器会明确回报该变量，**不会**回退到其他变量，也不发出 API 请求；其他 `${...}` 形式（如 `${FOO}` 或夹杂其他文字的占位符）与无效值同样会被拒绝且不发请求，错误信息不会输出 Token 内容。
* `--chat-id <CHAT_ID>` — 默认目标聊天室 ID，工具未提供 `chat_id` 时使用；优先于 `TELEGRAM_DEFAULT_CHAT_ID`。
* `--allowed-chat-ids <IDS>` — 互动接收工具的聊天室白名单（逗号分隔）；优先于 `TELEGRAM_ALLOWED_CHAT_IDS`。
* `--allowed-user-ids <IDS>` — 互动接收工具的用户白名单（逗号分隔）；优先于 `TELEGRAM_ALLOWED_USER_IDS`。

若想让 Token 不出现在配置文件中，可把 `${env:...}` 占位符放在 `env` 区块，`args` 只放非机密参数（推荐给会过滤子进程环境变量的宿主，例如 VS Code 类扩展）：

```json
{
  "mcpServers": {
    "Telegram": {
      "command": "uvx",
      "args": [
        "mcp-telegram-agent@latest",
        "--chat-id", "你的_CHAT_ID",
        "--allowed-chat-ids", "你的_CHAT_ID,你的第二个_CHAT_ID",
        "--allowed-user-ids", "你的_USER_ID"
      ],
      "env": {
        "TELEGRAM_BOT_TOKEN": "${env:WSV_TELEGRAM_BOT_TOKEN}"
      }
    }
  }
}
```

> ℹ️ 请把 `WSV_TELEGRAM_BOT_TOKEN` 换成你环境中实际存放 Token 的变量名称。若宿主会自行展开 `${env:...}`，服务器会收到展开后的 Token；若不会，服务器会自行读取该变量。可执行 `mcp-telegram-agent --help`（或 `tg-agent --help`）查看所有选项。正常启动与工具执行期间不会向 `stdout` 打印任何文字，确保 MCP stdio JSON-RPC 流不受污染。

</details>

#### 🅱️ OpenCode V2

> ⚠️ **OpenCode V2 不兼容 V1 的 MCP 顶层格式。** 请勿复制上方的 `mcpServers` 区块。OpenCode V2 需在 `opencode.json(c)` 的 `mcp.servers` 下配置服务器——全局配置文件为 `~/.config/opencode/opencode.json(c)`，项目配置文件为 `opencode.json(c)` 或 `.opencode/opencode.json(c)`。

##### ✅ 推荐配置（启用全部功能）

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "Telegram": {
        "type": "local",
        "command": ["uvx", "mcp-telegram-agent@latest"],
        "environment": {
          "TELEGRAM_BOT_TOKEN": "你的_BOT_TOKEN",
          "TELEGRAM_DEFAULT_CHAT_ID": "你的_CHAT_ID",
          "TELEGRAM_ALLOWED_CHAT_IDS": "你的_CHAT_ID,你的第二个_CHAT_ID",
          "TELEGRAM_ALLOWED_USER_IDS": "你的_USER_ID"
        }
      }
    }
  }
}
```

<details>
<summary>🔑 免明文 Token 配置（可选）</summary>

OpenCode V2 的 `{env:变量名称}` 会由 OpenCode 宿主端展开后再传入 MCP 进程环境。这与服务器端可自行解析的 `${env:变量名称}` 语法不同；请把 `{env:...}` 放在 `environment` 字段，交由 OpenCode 展开。

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "Telegram": {
        "type": "local",
        "command": [
          "uvx",
          "mcp-telegram-agent@latest",
          "--chat-id", "你的_CHAT_ID",
          "--allowed-chat-ids", "你的_CHAT_ID,你的第二个_CHAT_ID",
          "--allowed-user-ids", "你的_USER_ID"
        ],
        "environment": {
          "TELEGRAM_BOT_TOKEN": "{env:WSV_TELEGRAM_BOT_TOKEN}"
        }
      }
    }
  }
}
```

> ℹ️ 请把 `WSV_TELEGRAM_BOT_TOKEN` 换成你环境中实际存放 Token 的变量名称。`{env:...}` 由 OpenCode 宿主端展开，并非服务器端解析；除非宿主也会展开命令参数，否则请勿写入 `--token`。若该变量不存在，Token 解析会失败，工具调用会返回错误且不发出 API 请求。

</details>

## 🔐 安全说明

* **只需 Bot Token，无需登录账号。** 服务器只调用 Telegram Bot API，不会要求手机号码、登录验证码、两步验证密码或个人账号 session 文件，因此无法借此接管你的个人 Telegram 账号。Bot Token 等同于机器人密码，取得者即可控制机器人；一旦泄露请通过 @BotFather 执行 `/revoke` 撤销。
* **避免在共享配置中放明文 Token。** 通用 `mcpServers` 格式建议在 `env` 使用 `${env:WSV_TELEGRAM_BOT_TOKEN}` 占位符（如 `claude_desktop_config.json`，见第 5️⃣ 步）；OpenCode V2 则在 `opencode.json(c)`（全局 `~/.config/opencode/opencode.json(c)` 或项目 `opencode.json(c)`）的 `mcp.servers.Telegram.environment` 使用 `{env:WSV_TELEGRAM_BOT_TOKEN}`，让真实 Token 留在操作系统环境变量而非配置文件中。
* [TELEGRAM_RECEIVE_SCOPE / TELEGRAM_ALLOWED_CHAT_IDS / TELEGRAM_ALLOWED_USER_IDS](interactive.md)
* **本地执行、不经第三方中转。** `uvx` 在你自己的机器上启动服务器，文件由本机直接上传至 Telegram，不经过第三方服务器。
* **最小权限暴露。** 机器人只能向已加入的群组／频道（或按过 Start 的用户）发送消息，请只加入必要的聊天室。
* **发送前先确认。** 通过代理发送的内容都会离开本机，敏感文件请让 AI 先确认文件路径与内容。

### 同一台电脑使用两个 Bot

两个 MCP 服务器分别从宿主环境取得不同令牌，各自记录接收进度。每个 Bot 只启动一个轮询进程。设置 `TELEGRAM_RECEIVE_SCOPE=allowlist` 时，Bot A 的聊天室 `100` 或用户 `888` 任一命中即可接收。确认操作时请再指定用户、聊天室及消息。

```json
{
  "mcpServers": {
    "BotA": {
      "command": "uvx",
      "args": ["mcp-telegram-agent@latest", "--token", "WSV_BOT_A_TOKEN"],
      "env": {"TELEGRAM_RECEIVE_SCOPE":"allowlist", "TELEGRAM_ALLOWED_CHAT_IDS":"100", "TELEGRAM_ALLOWED_USER_IDS":"888"}
    },
    "BotB": {
      "command": "uvx",
      "args": ["mcp-telegram-agent@latest", "--token", "WSV_BOT_B_TOKEN"],
      "env": {"TELEGRAM_ALLOWED_USER_IDS":"999"}
    }
  }
}
```
