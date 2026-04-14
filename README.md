# ntu-cool

A Claude Code skill that queries NTU COOL (Canvas LMS) from the command line.

Not affiliated with National Taiwan University. Use responsibly: NTU COOL has banned accounts for abusive automation. This tool rate-limits to one request every 200ms and caches where it can.

## Features

- `ntu-cool starred` — list your starred courses
- `ntu-cool todo [--days N]` — upcoming tasks across all starred courses
- `ntu-cool course <name>` — latest announcements, unread inbox, upcoming assignments for one course (fuzzy-matched by name)
- `ntu-cool prep <name> [--week N]` — structured data (syllabus, modules, assignments) for pre-class prep; a companion agent turns it into a summary
- `ntu-cool setup` / `reset` / `whoami` — session management

## Install

macOS only (first release). Requires `uv`:

```bash
uv tool install git+https://github.com/<your-fork>/ntu-cool-skill
uv run playwright install chromium
```

Install as a Claude Code skill:

```bash
git clone https://github.com/<your-fork>/ntu-cool-skill ~/.claude/skills/ntu-cool
```

## Quickstart

```bash
ntu-cool setup          # one-time: log in via the headed browser
ntu-cool whoami         # verify session
ntu-cool todo --days 7  # see the week ahead
```

## How auth works

The first run of `ntu-cool setup` opens a Chromium window with its own isolated profile (no interference with your real Chrome). You log in through NTU ADFS SSO once; the CLI captures the Canvas session cookies into macOS Keychain. Subsequent commands hit Canvas REST API directly over HTTP — no browser, no password, no MFA dance.

When the session expires (Canvas default: a few weeks), any command exits with code 2 and tells you to run `ntu-cool setup` again.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Generic failure |
| 2 | Session expired — run `ntu-cool setup` |
| 3 | Setup cancelled |
| 4 | Course name ambiguous |
| 5 | Course not found |
| 6 | Rate limited |
| 7 | Network error |

## Privacy

- Cookies: macOS Keychain only
- Cache: `~/.ntu-cool/cache/` (course list, syllabus — no grades, no messages)
- Playwright profile: `~/.ntu-cool/chromium/`
- `ntu-cool reset` clears everything

See `docs/privacy.md` for details.

## Development

```bash
uv sync --all-extras
uv run pytest -v
uv run ruff check src tests
```

## License

MIT
