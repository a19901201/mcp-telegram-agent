# Development and releases

- Keep local tests in the ignored `tests/` directory. Run `uv run pytest` and `uv build` before submitting a PR to `main`.
- Documentation-only changes stop at `main`. For releases, align `pyproject.toml`, `uv.lock`, `server.json` and `lhm.plugin.json` before merging to `main`.
- Merge `main` into `release` by PR. Verify PyPI, GitHub Release and MCP Registry separately. Re-running the release workflow on `release` can repair missing releases.
- Kilo sync runs separately after publication. From `main`, dispatch it with a published stable version and dry run enabled to verify generation without pushing. The listing must already exist upstream. Only the final push needs `KILO_MARKETPLACE_TOKEN`.
