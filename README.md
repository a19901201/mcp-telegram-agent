<!-- mcp-name: io.github.a19901201/mcp-telegram-agent -->


<div align="center">

# 📬 mcp-telegram-agent

**Give your AI agent full Telegram Bot superpowers — zero login risk, zero setup.**

A Model Context Protocol (MCP) server empowering AI agents with Telegram Bot capabilities. Built with Python (SDK-compatible with both `mcp` 1.x FastMCP and 2.x MCPServer), designed to work seamlessly out-of-the-box with `uvx` and modern AI coding agents like VS Code Cline, Claude Desktop, and OpenCode V2. Also includes the ultra-short command alias `tg-agent`.

[![PyPI Version](https://img.shields.io/pypi/v/mcp-telegram-agent?color=blue&logo=pypi)](https://pypi.org/project/mcp-telegram-agent/)
[![Python Versions](https://img.shields.io/pypi/pyversions/mcp-telegram-agent?logo=python)](https://pypi.org/project/mcp-telegram-agent/)
[![PyPI Downloads](https://static.pepy.tech/personalized-badge/mcp-telegram-agent?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=BLUE&left_text=downloads)](https://pepy.tech/projects/mcp-telegram-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**English** · [繁體中文](README.zh-TW.md) · [简体中文](README.zh-CN.md)

</div>

> 🔐 **Stop giving AI your personal Telegram account credentials.**
>
> **mcp-telegram-agent** is a lightweight, zero-login-risk notification and delivery tool — just one Bot Token sends local files, reports, interactive keyboards, and rich notifications straight to your phone.

---

## ✨ Highlights

* **Pure Bot API Architecture** — Zero login session risk, no SMS codes or sensitive credential files needed.
* **Dual CLI Entry Points** — Call via standard `mcp-telegram-agent` or the compact `tg-agent` alias.
* **Full Keyboard Support** — Effortlessly construct dynamic Inline Keyboards (with URLs or callback data) and custom Reply Keyboards.
* **Rich Media & Local Files** — Deliver logs, reports, source code, images, audio, voice notes, videos, and multi-image albums (2–10 files).
* **Interactive Tooling** — Launch quizzes, single/multiple-choice polls, GPS coordinates, digital contact cards, and animated dice.
* **Message Lifecycle** — Broadcast bot statuses (typing, uploading) and edit or delete messages on the fly.
* **Interactive Receive** — Pull or long-poll user replies (text messages, inline button clicks, poll answers) with `get_updates` / `wait_for_reply`, and acknowledge button presses with `answer_callback_query`.
* **Instant uvx Execution** — Run directly with no virtual environments or manual package installs.

---

## 🚀 Quick Start

### 1️⃣ Create a Telegram Bot & Get the Token

1. Open Telegram and search for **@BotFather** (verified blue check).
2. Send `/newbot` and follow the prompts: choose a display name, then a username ending in `bot` (e.g. `my_alert_bot`).
3. BotFather replies with your **Bot Token**, e.g. `123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`. Keep it secret — anyone with this token can control your bot.
4. **Important**: open your new bot's chat and press **Start** (or send `/start`). A bot cannot message a user who has never started a conversation with it.

### 2️⃣ Get Your Personal Chat ID

1. Send any message (e.g. "hi") to your new bot.
2. Open this URL in a browser, replacing `<YOUR_BOT_TOKEN>` with your token:
   `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
3. In the JSON response, locate `"chat":{"id": 123456789, ...}` — that number is your **Chat ID**.
   * Alternative: send any message to `@userinfobot` and it replies with your ID.

### 3️⃣ Send to Groups or Channels (Optional)

* **Add the bot to the group** first (via group settings → *Add members*). For channels, the bot must be added as an **administrator** to post.
* **Group IDs are negative numbers** (e.g. `-1001234567890`). To find one:
  * Temporarily add `@userinfobot` to the group and forward a group message to it, **or**
  * Disable the bot's *Group Privacy* via @BotFather (`/setprivacy` → select your bot → *Disable*), post a message in the group, then check `getUpdates` as above.
* Once the bot is a member of the group/channel, it can send messages there — no extra configuration needed.

### 4️⃣ Sending to Any Chat at Runtime

`TELEGRAM_DEFAULT_CHAT_ID` is only the **fallback target**. Every tool accepts an optional `chat_id` parameter, so you can simply ask your AI agent to *"send this to chat ID -1001234567890"*:

* `chat_id` **omitted** → the message goes to the `TELEGRAM_DEFAULT_CHAT_ID` from your config.
* `chat_id` **provided** → the message goes to that user/group/channel instead.
* Requirement: the bot must be a member of that group/channel (or the target user must have pressed Start on the bot).

### 5️⃣ Configuration for AI Clients

Clients use different MCP schemas: standard clients (Cline, Claude Desktop, etc.) read a top-level `mcpServers` object, while OpenCode V2 reads `mcp.servers` and does **not** accept the V1 top-level `mcpServers` format. Pick the block that matches your client.

#### 📋 Shared Notes

> ℹ️ **Always launch with `@latest`.** Plain `uvx mcp-telegram-agent` lets uv reuse whatever build it already cached, so the server can silently stay on an old release forever; `mcp-telegram-agent@latest` re-resolves the newest PyPI version on every launch (the first cold start takes a few extra seconds).

> 💡 **All four environment variables are optional.** If one is missing, the server still starts normally — it returns a clear, human-readable error only when a tool call actually needs it. What each variable does:

* `TELEGRAM_BOT_TOKEN` — your Bot Token; required by all sending tools.
* `TELEGRAM_DEFAULT_CHAT_ID` — the default recipient used when a tool call omits `chat_id`.
* `TELEGRAM_ALLOWED_CHAT_IDS` / `TELEGRAM_ALLOWED_USER_IDS` — interactive-receive allowlists so your agent can *read back* your replies (text messages, inline button clicks, poll answers); see step 6️⃣ for details. Omitting them disables receive: `get_updates` / `wait_for_reply` return a setup hint instead.
* `TELEGRAM_STATE_DIR` (advanced, not shown in the examples) — directory for the persisted `getUpdates` offset file; defaults to a `mcp-telegram-agent` subfolder under the system temp directory.

> 💡 For a credential-free trial run, omit the whole `env` block (or OpenCode V2's `environment` block) and fill in the pieces as the tool error messages instruct.

#### 🅰️ Standard `mcpServers` Clients (Cline / Claude Desktop & Others)

Add the configuration below to your MCP settings file (e.g., `cline_mcp_settings.json` or `claude_desktop_config.json`).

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
  * `--token MY_TELEGRAM_BOT_TOKEN` — reads the token from that environment variable; useful when the host passes environment variables to the MCP process.
  * `--token ${env:MY_TELEGRAM_BOT_TOKEN}` — resolves the same way; if the host does not expand `${env:...}`, the server resolves it itself.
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
        "TELEGRAM_BOT_TOKEN": "${env:MY_TELEGRAM_BOT_TOKEN}"
      }
    }
  }
}
```

> ℹ️ Replace `MY_TELEGRAM_BOT_TOKEN` with the name of the environment variable that holds your token. If your host expands `${env:...}` itself, the server receives the expanded token; if not, the server reads that variable directly. Run `mcp-telegram-agent --help` (or `tg-agent --help`) to see all options. The CLI never prints anything to `stdout` during normal startup or tool execution, so the MCP stdio JSON-RPC stream stays clean.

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
          "TELEGRAM_BOT_TOKEN": "{env:MY_TELEGRAM_BOT_TOKEN}"
        }
      }
    }
  }
}
```

> ℹ️ Replace `MY_TELEGRAM_BOT_TOKEN` with the name of the environment variable that holds your token. `{env:...}` is expanded by OpenCode, not by the server; do not put it in `--token` unless the host expands command arguments too. If the variable is missing, token resolution fails and tool calls return an error without sending API requests.

</details>

### 6️⃣ Interactive Receive (Allowlist) Behavior

The recommended configuration already fills in both allowlists, so `get_updates` / `wait_for_reply` can fetch or long-poll your replies. Behavior details:

* `TELEGRAM_ALLOWED_CHAT_IDS` — comma-separated chat allowlist; when set, updates from other chats are filtered out (group IDs are negative). `poll_answer` events carry no `chat_id`, so they cannot be matched against this list.
* `TELEGRAM_ALLOWED_USER_IDS` — comma-separated user allowlist; when set, updates are also filtered by user ID. An update passes if it hits **any** configured list (each unset list is simply ignored).
* First-call note: the very first `get_updates` (no state file yet) fetches **all** pending updates from Telegram, and they are consumed when `mark_read` is `true` (the default). Use `mark_read: false` to preview without consuming them.
* `limit` only caps how many matching updates are returned per call: the offset advances only past the last returned update, so the remaining matches stay queued for the next call. Updates that don't match the allowlist or `types` are still consumed — the offset is a single stream, so a single type or chat cannot be held back.
* Without an allowlist, `get_updates` / `wait_for_reply` return a setup hint instead of updates. Restart the MCP server after editing `env`.

> ⚠️ **Timing matters:** Telegram keeps a callback query valid for only a few seconds. `get_updates` and `wait_for_reply` answer button clicks automatically right when they are received (default `auto_answer: true`); only if you disable it must you call `answer_callback_query` immediately after a click is returned — long gaps are rejected with `query is too old` (a platform limit, not a bug).

---

## 🏪 Cline Marketplace

This server has been submitted to the [Cline Marketplace](https://github.com/cline/marketplace) — entry `registry/mcps/mcp-telegram-agent`, PR [#768](https://github.com/cline/marketplace/pull/768). Once merged you can install it directly:

* **Cline UI** — open the MCP Marketplace, search for **Telegram Agent**, then install.
* **CLI** — run:

```bash
cline mcp install mcp-telegram-agent -- uvx mcp-telegram-agent@latest
```

After installing, fill in `TELEGRAM_BOT_TOKEN` — plus `TELEGRAM_DEFAULT_CHAT_ID` and the allowlists if you want interactive receive (see step 5️⃣).

---

## 🔐 Security Notes

* **Bot Token only — no account login.** The server only calls the Telegram Bot API. It never asks for your phone number, login code, 2FA password, or a personal-account session file, so your personal Telegram account cannot be taken over through it. Treat the Bot Token as the bot's password: anyone holding it controls the bot, and a leaked token should be revoked with @BotFather (`/revoke`).
* **Keep the token out of shared settings.** For standard `mcpServers` clients, prefer the `${env:MY_TELEGRAM_BOT_TOKEN}` placeholder in `env` (e.g. `cline_mcp_settings.json` or `claude_desktop_config.json`; see step 5️⃣). For OpenCode V2, use `{env:MY_TELEGRAM_BOT_TOKEN}` in `mcp.servers.Telegram.environment` in `opencode.json(c)` (global `~/.config/opencode/opencode.json(c)` or project `opencode.json(c)`), so the real token stays in your OS environment rather than in the settings file.
* **Receive is allowlist-gated.** `get_updates` / `wait_for_reply` only return messages from chats/users listed in `TELEGRAM_ALLOWED_CHAT_IDS` / `TELEGRAM_ALLOWED_USER_IDS`. Without an allowlist, receive stays disabled and returns a setup hint.
* **Local execution, no relay.** `uvx` runs the server on your own machine; files are uploaded straight from your disk to Telegram and never pass through a third-party server.
* **Least exposure.** A bot can only post to chats it has joined (or to users who pressed Start), so keep its group/channel membership minimal.
* **Review before sending.** Anything sent through the agent leaves your machine — have the AI confirm file paths and contents before sending sensitive documents.

---

## 🧰 Available Tools

| Tool | Description |
| --- | --- |
| `send_text_message` | Send Markdown/HTML text with inline buttons; can also clear a stale reply keyboard. |
| `send_local_document` | Send any local file (PDF, CSV, code, logs, archives); 50 MB per file. |
| `send_local_photo` | Send image files with captions and inline buttons; 10 MB per file. |
| `send_local_video` | Send video files as native players; 50 MB per file. |
| `send_local_audio_or_voice` | Send music tracks or native voice notes; 50 MB per file. |
| `send_media_album` | Deliver 2 to 10 photos or videos as a grouped carousel; 10 MB per photo, 50 MB per video, 50 MB total. |
| `send_poll` | Create interactive single/multiple choice polls or scored quizzes. |
| `send_location` | Broadcast map location points via coordinates. |
| `send_contact` | Share phone contact cards. |
| `send_dice` | Send animated dice, basketball, football, or slot machines. |
| `send_chat_action` | Display temporary bot statuses (typing, uploading). |
| `edit_message_text` | Update the text or inline buttons of a sent message (reply keyboards excluded); omitting `inline_buttons` clears them. |
| `delete_message` | Clean up or remove specific messages. |
| `get_updates` | Fetch pending updates once (messages, button clicks, poll answers) without waiting. |
| `wait_for_reply` | Long-poll until the next user reply arrives, with a timeout. |
| `answer_callback_query` | Acknowledge a button press to stop its loading spinner; optional alert text or URL. |

> ℹ️ **Button shorthand & file limits:** each inline button may be a full object (`text` plus `url` or `callback_data`) or a plain string shorthand (label and `callback_data` share the same value); `callback_data` longer than 64 bytes is safely truncated. Local files are validated before upload — a 0-byte or oversized file returns an error instead of a failed upload. `edit_message_text` only manages inline buttons and cannot set or clear the bottom reply keyboard.

---

## 💬 Usage Examples

Once configured, simply talk to your AI agent in natural language — it picks the right tool automatically. Below are typical requests together with the tool calls the agent makes:

### 📢 Send a formatted notification

> "Tell me in Telegram that the nightly build succeeded, with a button linking to https://example.com"

```json
{
  "tool": "send_text_message",
  "arguments": {
    "text": "✅ *Nightly build succeeded!*",
    "parse_mode": "Markdown",
    "inline_buttons": [[{"text": "Dashboard", "url": "https://example.com"}]]
  }
}
```

### 📁 Share local files

> "Upload `logs/app.log` to my Telegram and summarize the errors"

```json
{
  "tool": "send_local_document",
  "arguments": {
    "file_path": "logs/app.log",
    "caption": "Error log summary: 3 timeout warnings"
  }
}
```

### 🖼️ Send an album

> "Send the three screenshots in `screenshots/` to my Telegram as one album"

```json
{
  "tool": "send_media_album",
  "arguments": {
    "file_paths": ["screenshots/1.png", "screenshots/2.png", "screenshots/3.png"],
    "caption": "Latest UI screenshots"
  }
}
```

### 🗳️ Run a quiz in a group

> "Post a quiz to chat ID -1001234567890: which port does HTTPS use? Options 80 / 443 / 8080, the answer is 443, with a short explanation"

```json
{
  "tool": "send_poll",
  "arguments": {
    "chat_id": "-1001234567890",
    "question": "Which port does HTTPS use?",
    "options": ["80", "443", "8080"],
    "type": "quiz",
    "correct_option_id": 1,
    "explanation": "HTTPS defaults to port 443."
  }
}
```

### ♻️ Update or clean up messages

> "Change that deployment notice to 'finished', then delete the old reminder (ID 120)"

```json
{
  "tool": "edit_message_text",
  "arguments": { "message_id": 123, "text": "🚀 Deployment **finished**" }
}
```

```json
{
  "tool": "delete_message",
  "arguments": { "message_id": 120 }
}
```

### 📨 Wait for a reply and confirm a button click

> "Ask me a yes/no question with inline buttons, wait for my answer, and tell me what I clicked"

```json
{
  "tool": "send_text_message",
  "arguments": {
    "text": "Deploy to production now?",
    "inline_buttons": [[{"text": "Yes", "callback_data": "deploy:yes"}, {"text": "No", "callback_data": "deploy:no"}]]
  }
}
```

```json
{
  "tool": "wait_for_reply",
  "arguments": { "types": ["callback_query"], "timeout": 25 }
}
```

```json
{
  "tool": "answer_callback_query",
  "arguments": { "callback_query_id": "<callback_query.id from the click>", "text": "🚀 Deploying…" }
}
```

> 💡 Requires the step 5️⃣ allowlist. Use `get_updates` for a one-shot, non-blocking check (add `mark_read: false` to peek without consuming updates) and `wait_for_reply` to long-poll until something arrives. Callback clicks are auto-answered the moment they are fetched; pass `auto_answer: false` only when you need a custom prompt, alert, or URL via `answer_callback_query`.

> 💡 When `chat_id` is omitted, messages go to `TELEGRAM_DEFAULT_CHAT_ID`; pass it explicitly to reach any user, group, or channel — see step 4️⃣ above.

---

## 🛠️ Development & Release Flow

* Develop against **`main`** — all feature work and PRs land here.
* Publishing happens **only** from the **`release`** branch: open a PR `main` → `release`, bump `version` in `pyproject.toml` within the PR, then merge — CI builds and publishes to PyPI automatically, and creates a matching GitHub Release (`v*` tag + auto-generated notes).
* If the version was not bumped, the workflow skips publishing with a clear warning — docs-only PRs won't break CI.
* Direct pushes to `release` are blocked by branch protection; always go through a PR.

---

## 📄 License

This project is licensed under the MIT License.


---

## MCP Registry

[![mcp-telegram-agent MCP server – quality and maintenance score on Glama](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent/badges/score.svg)](https://glama.ai/mcp/servers/a19901201/mcp-telegram-agent)
