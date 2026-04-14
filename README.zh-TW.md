# COOL Agent

> 用自然語言問 Claude Code 你 NTU COOL 上的事，就像問一個會幫你看頁面的朋友。

COOL Agent 是一個 Claude Code skill 加上一支 CLI（`ntu-cool`），讓 AI agent 代你查 [NTU COOL](https://cool.ntu.edu.tw)（台大採用的 Canvas LMS）。加星課程、即將到期作業、課程公告、下週要準備什麼 — 全部用對話方式問 Claude 即可。

*非 NTU 官方工具，請節制使用。*

[English →](./README.md)

---

## 你可以問 Claude 什麼

- *「這三天有什麼要交？」*
- *「webapp 課最近有什麼公告？」*
- *「下週邏輯課上課前要準備什麼？」*
- *「我 webapp 作業三交了嗎？」*

Claude 會呼叫 `ntu-cool` CLI、解析 JSON、用自然語言回答。整個流程在你的 terminal 裡。

## 安裝（macOS）

需要 [uv](https://docs.astral.sh/uv/) 與 [Claude Code](https://docs.claude.com/claude-code)。然後：

```bash
# 1. 安裝 CLI
uv tool install git+https://github.com/ardge-oceantseng/COOL-Agent
uv run playwright install chromium

# 2. 安裝 Claude Code skill
git clone https://github.com/ardge-oceantseng/COOL-Agent ~/.claude/skills/ntu-cool

# 3. 一次性登入
ntu-cool setup
```

`setup` 會跳出獨立 Chromium 視窗讓你跑 NTU SSO 登入流程，**完全不影響你的 Chrome**。登入完 cookie 存進 macOS Keychain，之後打開 Claude Code 就可以開始問。

## CLI 指令一覽

平常你不會直接打這些（Claude 會幫你打），但這是完整參考：

| 指令 | 用途 |
|---|---|
| `ntu-cool setup` | 第一次登入，擷取 session cookies |
| `ntu-cool whoami` | 驗證 session 有效 |
| `ntu-cool starred` | 列加星課程 |
| `ntu-cool todo [--days N]` | 未來 N 天所有課程的待辦（預設 3 天） |
| `ntu-cool course <名稱>` | 該課最新公告、未讀訊息、即將到期作業（模糊匹配） |
| `ntu-cool assignments <名稱>` | 該課全部作業（含 draft、已過期） |
| `ntu-cool files <名稱>` | 該課所有檔案，最新優先 |
| `ntu-cool prep <名稱> [--week N]` | 課前準備的結構化資料 |
| `ntu-cool reset` | 清除 session 與 cache |

每個指令都支援 `--json` 輸出結構化資料。

## 認證原理

1. `ntu-cool setup` 啟動一個**獨立**的 Chromium，profile 在 `~/.ntu-cool/chromium/`，**不碰你平常用的 Chrome**
2. 你在那個視窗用 NTU ADFS SSO 登入
3. COOL Agent 透過 Playwright context API 擷取 Canvas session cookies
4. Cookies 直接寫入 **macOS Keychain**，磁碟上不留明文、log 不記錄
5. 後續所有指令直接打 `cool.ntu.edu.tw/api/v1/*`，無瀏覽器、無密碼

Canvas session 通常撐幾週。過期時任何指令會以 exit code 2 結束並提示重跑 `ntu-cool setup`。

## 隱私

- **Cookies**：僅 macOS Keychain
- **Cache**：`~/.ntu-cool/cache/` — 課程清單 metadata（名稱、代碼、教師）。不含成績，不含訊息內容，不含檔案
- **永不儲存**：你的 NTU 密碼（從未要求）、成績、繳交內容、檔案下載
- **一鍵清除**：`ntu-cool reset`

詳見 [docs/privacy.md](./docs/privacy.md)。

## Rate limiting — 不要讓你帳號被停權

NTU COOL 曾[因自動化濫用停用過學生帳號](https://www.threads.com/@ad.gdk.h/post/C8UGClDv8zq)。COOL Agent 預設保守：

- 任兩個請求間至少 200 ms
- 用瀏覽器標準 `User-Agent`
- 加星課程清單快取 24 小時
- Syllabus 快取 1 小時
- v1 **不做**任何寫入操作（繳交、上傳、刪除）

請不要把這個工具放進 polling loop。請不要對多門課平行打。前人都被燒過。

## Exit codes

| Code | 意義 | 該怎麼辦 |
|------|------|----------|
| 0 | 成功 | — |
| 1 | 一般錯誤 | 看 stderr |
| 2 | Session 過期 | 跑 `ntu-cool setup` |
| 3 | setup 被取消 | — |
| 4 | 課程名模糊（多候選） | 從候選清單選 |
| 5 | 課程名找不到 | 確認拼字或用課程代碼 |
| 6 | Rate limit | 等一下再試 |
| 7 | 網路錯誤 | 檢查連線 |
| 8 | 該資源被老師關閉 | 例如 Files tab 被隱藏；不是 bug |

## 貢獻

歡迎 issue 與 PR。dev 環境見 [docs/contributing.md](./docs/contributing.md)。

v1 刻意精簡，v1.1 想做的：
- Linux / Windows keyring 支援
- `ntu-cool watch` 搭配 Claude Code `schedule` skill
- 繳交作業 workflow（要極度小心）

## 授權

[MIT](./LICENSE)

---

做這個是因為「現在距離 DDL 還有幾小時」是已解決的問題，而且一個 Chrome 視窗開六個分頁太多了。
