# COOL Agent

> Ask Claude Code about your NTU courses, like you'd ask a friend who reads your COOL page for you.

COOL Agent is a Claude Code skill plus a CLI (`ntu-cool`) that lets an AI agent query [NTU COOL](https://cool.ntu.edu.tw) (the Canvas-based LMS used at National Taiwan University) on your behalf. Starred courses, upcoming deadlines, course announcements, what to prep for next week — all through natural conversation in Claude Code.

*Not affiliated with National Taiwan University. Use responsibly.*

[繁體中文說明 →](./README.zh-TW.md)

---

## What you can do

Ask Claude things like:

- *"What's due in the next three days?"*
- *"Any new announcements for my web programming class?"*
- *"What should I prepare before next week's logic class?"*
- *"Have I submitted HW3 for webapp yet?"*

Claude will call the `ntu-cool` CLI, parse the JSON, and answer you in plain language. You never leave your terminal.

## Install (macOS)

You need [uv](https://docs.astral.sh/uv/) and [Claude Code](https://docs.claude.com/claude-code). Then:

```bash
# 1. Install the CLI
uv tool install git+https://github.com/ardge-oceantseng/COOL-Agent
uv run playwright install chromium

# 2. Install the Claude Code skill
git clone https://github.com/ardge-oceantseng/COOL-Agent ~/.claude/skills/ntu-cool

# 3. Log in once
ntu-cool setup
```

`setup` opens an isolated Chromium window for NTU SSO login. It does not touch your real Chrome profile. After login, session cookies live in macOS Keychain.

That's it. Open Claude Code and ask anything about your courses.

## What the CLI does

You mostly won't call these directly — Claude does. But if you want:

| Command | What it does |
|---|---|
| `ntu-cool setup` | Log in once via a headed browser, capture session cookies |
| `ntu-cool whoami` | Verify the session is valid |
| `ntu-cool starred` | List starred courses |
| `ntu-cool todo [--days N]` | Upcoming tasks across starred courses (default 3 days) |
| `ntu-cool course <name>` | Announcements, unread inbox, upcoming assignments for one course (fuzzy name match) |
| `ntu-cool files <name>` | All files uploaded to a course, newest first |
| `ntu-cool prep <name> [--week N]` | Structured data for pre-class prep (syllabus + modules + due assignments) |
| `ntu-cool reset` | Clear session and cache |

All commands take `--json` for structured output.

## How authentication works

1. `ntu-cool setup` launches a **separate** Chromium with its own profile directory (`~/.ntu-cool/chromium/`). Your real Chrome is untouched.
2. You log in through NTU's ADFS SSO inside that window.
3. COOL Agent captures the Canvas session cookies via the Playwright context API.
4. Cookies go straight into **macOS Keychain** — never stored on disk in plaintext, never logged.
5. Subsequent commands send HTTP requests directly to `cool.ntu.edu.tw/api/v1/*` with those cookies. No browser, no password.

Canvas sessions last a few weeks. When yours expires, any command exits with code 2 and tells you to rerun `ntu-cool setup`.

## Privacy

- **Cookies:** macOS Keychain only.
- **Cache:** `~/.ntu-cool/cache/` — course list metadata (names, codes, teachers). No grades. No message bodies. No file contents.
- **Never stored:** your NTU password (never requested), grades, submission contents, file downloads.
- **Nuke:** `ntu-cool reset` deletes everything.

See [docs/privacy.md](./docs/privacy.md) for full details.

## Rate limiting — please don't get your account banned

NTU COOL has [suspended accounts for abusive automation](https://www.threads.com/@ad.gdk.h/post/C8UGClDv8zq). COOL Agent is conservative by default:

- Minimum 200 ms between requests
- Browser-like `User-Agent`
- 24 h cache for your starred course list
- 1 h cache for syllabus content
- **No** write operations (submit, upload, delete) in v1 by design

Do not wrap this tool in a polling loop. Do not parallelize it across courses. Both habits have burned students before.

## Exit codes

| Code | Meaning | What to do |
|------|---------|------------|
| 0 | Success | — |
| 1 | Generic failure | Read stderr |
| 2 | Session expired | Run `ntu-cool setup` |
| 3 | Setup cancelled | — |
| 4 | Course name ambiguous | Pick from the candidate list |
| 5 | Course not found | Check spelling or use exact course code |
| 6 | Rate limited | Wait, then retry |
| 7 | Network error | Check connection |
| 8 | Permission denied on resource | The instructor hid this tab from students; not a bug |

## Contributing

Issues and PRs welcome. See [docs/contributing.md](./docs/contributing.md) for dev setup and test instructions.

The v1 roadmap keeps things minimal. Ideas welcomed for v1.1:
- Linux / Windows keyring backends
- `ntu-cool watch` integration with Claude Code's `schedule` skill
- Per-course Files support for courses that have the tab enabled (already works — this is about making it visible to the agent)
- Submission workflows (cautiously)

## License

[MIT](./LICENSE)

---

Built because remembering which DDL is in 18 hours is a solved problem, and because six tabs in one Chrome window is too many.
