# ntu-cool

一個讓 Claude Code agent 查詢 NTU COOL（Canvas LMS）的 skill。

非 NTU 官方工具。請節制使用：NTU COOL 曾因自動化濫用停用帳號。本工具預設每個請求間隔 200ms，並對穩定資料做快取。

## 功能

- `ntu-cool starred` — 列出加星課程
- `ntu-cool todo [--days N]` — 未來 N 天所有課程的待辦（預設 3 天）
- `ntu-cool course <名稱>` — 指定課程的最新公告、未讀訊息、即將到期作業（模糊匹配）
- `ntu-cool prep <名稱> [--week N]` — 課前準備的結構化資料（syllabus、modules、到期作業），由 agent 合成為自然語言敘述
- `ntu-cool setup` / `reset` / `whoami` — session 管理

## 安裝

僅 macOS（v1）。需要 `uv`：

```bash
uv tool install git+https://github.com/<your-fork>/ntu-cool-skill
uv run playwright install chromium
```

安裝為 Claude Code skill：

```bash
git clone https://github.com/<your-fork>/ntu-cool-skill ~/.claude/skills/ntu-cool
```

## 快速開始

```bash
ntu-cool setup          # 第一次：跳出瀏覽器登入 NTU
ntu-cool whoami         # 驗證 session 有效
ntu-cool todo --days 7  # 看這週要交什麼
```

## 認證原理

首次執行 `ntu-cool setup` 會開一個獨立 Chromium 視窗（自己的 profile，不干擾你平常用的 Chrome）。你透過 NTU ADFS SSO 登入一次，CLI 擷取 Canvas session cookies 存進 macOS Keychain。後續所有指令直接打 Canvas REST API，無瀏覽器、無密碼、無 MFA 重複驗證。

當 Canvas session 過期（預設數週），任何指令會以 exit code 2 結束並提示你重跑 `ntu-cool setup`。

## Exit codes

| Code | 意義 |
|------|------|
| 0 | 成功 |
| 1 | 一般錯誤 |
| 2 | Session 過期 — 跑 `ntu-cool setup` |
| 3 | setup 被取消 |
| 4 | 課程名模糊（多個候選） |
| 5 | 課程名找不到 |
| 6 | Rate limit |
| 7 | 網路錯誤 |

## 隱私

- Cookies：僅存 macOS Keychain
- Cache：`~/.ntu-cool/cache/`（課程清單、syllabus — 無成績、無私訊）
- Playwright profile：`~/.ntu-cool/chromium/`
- `ntu-cool reset` 一鍵清除

詳細說明見 `docs/privacy.md`。

## 開發

```bash
uv sync --all-extras
uv run pytest -v
uv run ruff check src tests
```

## 授權

MIT
