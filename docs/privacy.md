# Privacy

## What is stored

### macOS Keychain (encrypted)

Service name `ntu-cool`:
- Your NTU login ID (e.g. `b12345678`)
- Canvas session cookies (`canvas_session`, `_csrf_token`, `log_session_id`, `_normandy_session`)

Cookies are obtained only through the Playwright browser session during `ntu-cool setup`. No password is ever captured or stored.

### Local disk

Under `~/.ntu-cool/`:
- `cache/starred_courses.json` — your starred courses (name, code, term, teachers). 24h TTL.
- `chromium/` — Playwright user-data-dir for the isolated setup browser. Contains standard browser artefacts (cookies, localStorage, cache) for the independent `ntu-cool` Chromium profile. Independent from your real Chrome profile.

### What is never stored

- Grades
- Message bodies from `/conversations`
- Assignment submission contents
- Any file downloads
- Your NTU password (never requested, never captured)

## Network traffic

All requests go to `https://cool.ntu.edu.tw`. No telemetry, no analytics, no third-party calls.

## How to wipe

```bash
ntu-cool reset
```

Clears the Keychain entries and deletes `~/.ntu-cool/` entirely.

## Open source

All code is MIT-licensed; audit the source yourself. Particularly:
- `src/ntu_cool/session.py` — what goes into Keychain
- `src/ntu_cool/auth.py` — Playwright flow and cookie extraction
- `src/ntu_cool/client.py` — HTTP requests
