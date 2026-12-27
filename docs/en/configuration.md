### Send to Groups or Channels (Optional)

* **Add the bot to the group** first (via group settings → *Add members*). For channels, the bot must be added as an **administrator** to post.
* **Group IDs are negative numbers** (e.g. `-1001234567890`). To find one:
  * Temporarily add `@userinfobot` to the group and forward a group message to it, **or**
  * Disable the bot's *Group Privacy* via @BotFather (`/setprivacy` → select your bot → *Disable*), post a message in the group, then check `getUpdates` via the Bot API.
* Once the bot is a member of the group/channel, it can send messages there — no extra configuration needed.

### Sending to Any Chat at Runtime

`TELEGRAM_DEFAULT_CHAT_ID` is only the **fallback target**. Sending tools accept an optional `chat_id` parameter, so you can simply ask your AI agent to *"send this to chat ID -1001234567890"*:

* `chat_id` **omitted** → the message goes to the `TELEGRAM_DEFAULT_CHAT_ID` from your config.
* `chat_id` **provided** → the message goes to that user/group/channel instead.
* Requirement: the bot must be a member of that group/channel (or the target user must have pressed Start on the bot).

### Configuration for AI Clients

Clients use different MCP schemas: the generic format reads a top-level `mcpServers` object, while OpenCode V2 reads `mcp.servers` and does **not** accept the V1 top-level `mcpServers` format. Pick the block that matches your client.

#### 📋 Shared Notes
`TELEGRAM_RECEIVE_SCOPE=default` uses the default chat when `chat_id` is omitted. `allowlist` removes this extra filter. Explicit chat IDs narrow the result. Sending is unchanged.

* `TELEGRAM_BOT_TOKEN` — your Bot Token; required by all sending tools.
* `TELEGRAM_DEFAULT_CHAT_ID` — the default recipient used when a tool call omits `chat_id`.
* `TELEGRAM_ALLOWED_CHAT_IDS` / `TELEGRAM_ALLOWED_USER_IDS` — interactive-receive allowlists so your agent can *read back* your replies (text messages, inline button clicks, poll answers); see [interactive receive](interactive.md). Omitting them disables receive: `get_updates` / `wait_for_reply` return a setup hint instead.
* `TELEGRAM_STATE_DIR` (advanced, not shown in the examples) — directory for the persisted `getUpdates` offset file; defaults to a `mcp-telegram-agent` subfolder under the system temp directory.

> 💡 For a credential-free trial run, omit the whole `env` block (or OpenCode V2's `environment` block) and fill in the pieces as the tool error messages instruct.

#### 🅰️ Generic `mcpServers` Format

Add the configuration below to your MCP settings file (e.g., `claude_desktop_config.json`); Cline (`cline_mcp_settings.json`) is also supported.

##### ✅ Recommended Configuration (All Features Enabled)

This single block enables both **sending** and **interactive receive** — just fill in your token, chat ID and allowlists:

```json
{
  "mcpServers": {
    "Telegram": {
      "command": "uvx",
      "args": ["mcp-telegram-agent@latest"],
      "env": {
        "TELEGRAM_BOT_TOKEN": "YOUR_TELEGRAM_BOT_TOKEN",
        "TELEGRAM_DEFAULT_CHAT_ID": "YOUR_CHAT_ID",
        "TELEGRAM_ALLOWED_CHAT_IDS": "YOUR_CHAT_ID,YOUR_SECOND_CHAT_ID",
        "TELEGRAM_ALLOWED_USER_IDS": "YOUR_USER_ID"
      }
    }
  }
}
```

<details>
<summary>🖥️ Command-Line Options &amp; No-Plaintext Token Example (Optional)</summary>

Every CLI option is optional and takes precedence over the matching environment variable. Omitting all options keeps the environment-variable-only startup behavior unchanged. If you prefer not to put the plaintext token in this file, use the forms below.

* `--token <TOKEN_OR_ENV_NAME>` — accepts a plaintext Bot Token, a plain environment variable name, or a single `${env:VARIABLE_NAME}` placeholder (overrides `TELEGRAM_BOT_TOKEN`):
  * `--token 123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx` — plaintext token; avoid this in shared settings files.
  * `--token WSV_TELEGRAM_BOT_TOKEN` — reads the token from that environment variable; useful when the host passes environment variables to the MCP process.
  * `--token ${env:WSV_TELEGRAM_BOT_TOKEN}` — resolves the same way; if the host does not expand `${env:...}`, the server resolves it itself.
  * `TELEGRAM_BOT_TOKEN` in the `env` block also accepts a single `${env:VARIABLE_NAME}` value. On Windows, if the variable is missing from the process environment, the server falls back to the user environment registry (`HKCU\Environment`).
  * If the named variable is unset or empty, the server reports that variable and does **not** fall back to another variable or send an API request. Other `${...}` forms (e.g. `${FOO}` or embedded placeholders) and invalid values are rejected without sending an API request; error messages never echo token contents.
* `--chat-id <CHAT_ID>` — default target chat ID used when a tool omits `chat_id`; overrides `TELEGRAM_DEFAULT_CHAT_ID`.
* `--allowed-chat-ids <IDS>` — comma-separated chat allowlist for receive tools; overrides `TELEGRAM_ALLOWED_CHAT_IDS`.
* `--allowed-user-ids <IDS>` — comma-separated user allowlist for receive tools; overrides `TELEGRAM_ALLOWED_USER_IDS`.

To keep the token out of the settings file, put the `${env:...}` placeholder in the `env` block and keep only non-secret options in `args` (recommended for hosts such as VS Code extensions that filter environment variables passed to child processes):

```json
{
  "mcpServers": {
    "Telegram": {
      "command": "uvx",
      "args": [
        "mcp-telegram-agent@latest",
        "--chat-id", "YOUR_CHAT_ID",
        "--allowed-chat-ids", "YOUR_CHAT_ID,YOUR_SECOND_CHAT_ID",
        "--allowed-user-ids", "YOUR_USER_ID"
      ],
      "env": {
        "TELEGRAM_BOT_TOKEN": "${env:WSV_TELEGRAM_BOT_TOKEN}"
      }
    }
  }
}
```

> ℹ️ Replace `WSV_TELEGRAM_BOT_TOKEN` with the name of the environment variable that holds your token. If your host expands `${env:...}` itself, the server receives the expanded token; if not, the server reads that variable directly. Run `mcp-telegram-agent --help` (or `tg-agent --help`) to see all options. The CLI never prints anything to `stdout` during normal startup or tool execution, so the MCP stdio JSON-RPC stream stays clean.

</details>

#### 🅱️ OpenCode V2

> ⚠️ **OpenCode V2 is not compatible with V1's top-level MCP format.** Do not copy the `mcpServers` block above. OpenCode V2 configures servers under `mcp.servers` in `opencode.json(c)` — global `~/.config/opencode/opencode.json(c)`, or project `opencode.json(c)` / `.opencode/opencode.json(c)`.

##### ✅ Recommended Configuration (All Features Enabled)

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "Telegram": {
        "type": "local",
        "command": ["uvx", "mcp-telegram-agent@latest"],
        "environment": {
          "TELEGRAM_BOT_TOKEN": "YOUR_TELEGRAM_BOT_TOKEN",
          "TELEGRAM_DEFAULT_CHAT_ID": "YOUR_CHAT_ID",
          "TELEGRAM_ALLOWED_CHAT_IDS": "YOUR_CHAT_ID,YOUR_SECOND_CHAT_ID",
          "TELEGRAM_ALLOWED_USER_IDS": "YOUR_USER_ID"
        }
      }
    }
  }
}
```

<details>
<summary>🔑 No-Plaintext Token Configuration (Optional)</summary>

OpenCode V2 expands `{env:VARIABLE_NAME}` on the host side before passing the value to the MCP process. This differs from the `${env:VARIABLE_NAME}` syntax the server resolves itself; keep `{env:...}` in `environment` and let OpenCode expand it.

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
          "--chat-id", "YOUR_CHAT_ID",
          "--allowed-chat-ids", "YOUR_CHAT_ID,YOUR_SECOND_CHAT_ID",
          "--allowed-user-ids", "YOUR_USER_ID"
        ],
        "environment": {
          "TELEGRAM_BOT_TOKEN": "{env:WSV_TELEGRAM_BOT_TOKEN}"
        }
      }
    }
  }
}
```

> ℹ️ Replace `WSV_TELEGRAM_BOT_TOKEN` with the name of the environment variable that holds your token. `{env:...}` is expanded by OpenCode, not by the server; do not put it in `--token` unless the host expands command arguments too. If the variable is missing, token resolution fails and tool calls return an error without sending API requests.

</details>

## 🔐 Security Notes

* **Bot Token only — no account login.** The server only calls the Telegram Bot API. It never asks for your phone number, login code, 2FA password, or a personal-account session file, so your personal Telegram account cannot be taken over through it. Treat the Bot Token as the bot's password: anyone holding it controls the bot, and a leaked token should be revoked with @BotFather (`/revoke`).
* **Keep the token out of shared settings.** For the generic `mcpServers` format, prefer the `${env:WSV_TELEGRAM_BOT_TOKEN}` placeholder in `env` (e.g. `claude_desktop_config.json`; see step 5️⃣). For OpenCode V2, use `{env:WSV_TELEGRAM_BOT_TOKEN}` in `mcp.servers.Telegram.environment` in `opencode.json(c)` (global `~/.config/opencode/opencode.json(c)` or project `opencode.json(c)`), so the real token stays in your OS environment rather than in the settings file.
* [TELEGRAM_RECEIVE_SCOPE / TELEGRAM_ALLOWED_CHAT_IDS / TELEGRAM_ALLOWED_USER_IDS](interactive.md)
* **Local execution, no relay.** `uvx` runs the server on your own machine; files are uploaded straight from your disk to Telegram and never pass through a third-party server.
* **Least exposure.** A bot can only post to chats it has joined (or to users who pressed Start), so keep its group/channel membership minimal.
* **Review before sending.** Anything sent through the agent leaves your machine — have the AI confirm file paths and contents before sending sensitive documents.

### Two bots on one machine

Start two MCP servers with distinct bot tokens inherited from the host. Each bot keeps its own offset. Run one poller per bot. With `TELEGRAM_RECEIVE_SCOPE=allowlist`, chat `100` or user `888` matches for Bot A, even if the other ID differs. For approvals, narrow the wait to a specific user, chat and message.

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
