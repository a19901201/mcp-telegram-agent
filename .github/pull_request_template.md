## 變更摘要

<!-- 做了什麼、為什麼 -->

## 檢查清單

- [ ] **版本同步**：若本 PR 調升版本，`pyproject.toml`、`uv.lock`、`server.json`（`version` 與 `packages[].version`）、`lhm.plugin.json` 四處已一致（`guard-version-sync` workflow 會驗證）
- [ ] **非發版 PR**：未調整任何版本號；發版只透過 `main` → `release` 的 PR 進行
- [ ] **文件同步**：`README.md` / `README.zh-TW.md` / `README.zh-CN.md` 三語內容一致
- [ ] **介面同步**：工具、環境變數、CLI 選項變更已同步 `lhm.plugin.json`、`smithery.yaml`、`server.json` 與 README
- [ ] **測試**：本機已通過 `uv run pytest`（測試檔不入版控）
- [ ] **安全**：變更中無明文 Token、金鑰或其他機密

## 影響範圍

- [ ] 僅文件
- [ ] 程式行為
- [ ] 發布設定
