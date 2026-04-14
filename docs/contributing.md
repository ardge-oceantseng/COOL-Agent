# Contributing

## Dev setup

```bash
git clone <this-repo>
cd ntu-cool-skill
uv sync --all-extras
uv run playwright install chromium
```

## Running tests

Unit tests (fast, no network, no real NTU account):

```bash
uv run pytest -v
uv run ruff check src tests
```

Integration tests (require a real NTU COOL login):

```bash
uv run pytest -m integration -v
```

Integration tests are skipped by default (see `pyproject.toml`'s `addopts = "-m 'not integration'"`). Before running them, run `ntu-cool setup` to cache a session.

## Manual smoke test

After any significant change, run the full flow against your own account:

```bash
uv tool install --editable .
ntu-cool reset
ntu-cool setup
ntu-cool whoami
ntu-cool starred
ntu-cool todo --days 7
ntu-cool course <a-real-course-of-yours>
ntu-cool prep <a-real-course-of-yours>
```

## Code style

- English-only code comments
- Taiwan Traditional Chinese acceptable in user-facing CLI output (and in zh-TW docs)
- Prefer small functions; TDD-style: write the failing test first
- Conventional Commits in English

## Rate-limit discipline

Every new command that hits Canvas must go through `CanvasClient`, never `requests` directly. The client already throttles and injects cookies. Do not add parallel calls or loops that amplify request volume — NTU has suspended accounts for abusive automation in the past.
