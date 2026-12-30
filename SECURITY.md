# Security Policy

## Supported Versions

Security fixes are provided for the latest released version (`0.5.x`). Please upgrade to the latest release via PyPI or `uvx mcp-telegram-agent@latest`.

## Threat Model and Trust Boundary

`mcp-telegram-agent` is a **local `stdio` MCP server** designed to be run on a user's own machine by a **trusted local MCP client** (such as Claude Desktop, OpenCode, Cline, or Cursor).

- **Supported deployment:** Local process communication over `stdio` (`mcp.run()`). The server does not listen on a network port and does not include built-in multi-tenant authentication.
- **Unsupported deployment:** Exposing this server directly over a network or to untrusted/shared clients without external sandboxing and authentication.

## Local File Sending Behavior (CWE-22 Reports)

The following tools intentionally accept local file paths provided by the connected MCP client and upload them directly to the Telegram Bot API (`https://api.telegram.org`):

- `send_local_document` (`file_path`)
- `send_local_photo` (`photo_path`)
- `send_local_video` (`video_path`)
- `send_local_audio_or_voice` (`file_path`)
- `send_media_album` (`file_paths`)

To preserve compatibility with workflows that send reports, screenshots, logs, or archives from arbitrary project and temporary directories, these tools do **not** enforce a fixed root directory or filename allowlist. They validate that the target exists, is a regular non-empty file, and stays within Telegram Bot API size limits (plus media type checks for `send_media_album`).

Because the server operates over local `stdio`, unauthenticated remote exploitation assumptions (`AV:N/PR:N`) do not apply to the default architecture. Static-analysis reports flagging these five tools solely for lacking a hardcoded directory restriction are therefore considered **by design (`not_planned`)** under the documented trust boundary.

## Real Risks and Recommended Mitigations

Even in a local `stdio` setup, an AI assistant exposed to untrusted external content (prompt injection) could be induced to call a `send_local_*` tool on sensitive files accessible to the server process (such as `.env`, credentials, or private keys) and send them to a chat the bot can access.

Recommended precautions:

- **Require confirmation in your MCP host:** Keep tool-approval prompts enabled for `send_local_*`, `send_media_album`, and other sending tools before files leave your machine.
- **Protect the bot token:** Store `TELEGRAM_BOT_TOKEN` in your OS environment rather than plaintext config files (see [`docs/en/configuration.md`](docs/en/configuration.md)). If a token leaks, revoke it via `@BotFather` (`/revoke`).
- **Keep bot exposure minimal:** A bot can only post to chats it has joined or users who pressed Start. Use a dedicated bot and join only the chats it needs.
- **Restrict incoming updates:** Configure `TELEGRAM_ALLOWED_CHAT_IDS` and/or `TELEGRAM_ALLOWED_USER_IDS` when enabling `get_updates` or `wait_for_reply`.
- **Isolate untrusted workloads:** If you run agents with untrusted inputs or in automated environments, run them under a least-privilege OS account or container so the MCP process can only access intended files.

## Reporting a Vulnerability

If you discover a security issue that violates the trust boundary above (for example, token leakage in logs/errors, receive-allowlist bypass, or unintended code execution):

- **Do not** post bot tokens, private keys, personal chat IDs, or sensitive file contents in public issues.
- Submit a private report via [GitHub Private Vulnerability Reporting](https://github.com/a19901201/mcp-telegram-agent/security/advisories/new) (**Security → Advisories → Report a vulnerability**), describing the affected version, component, and reproduction steps.
