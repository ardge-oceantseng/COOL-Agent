---
name: ntu-cool
description: |
  Query NTU COOL (Canvas LMS) from the command line. List starred courses,
  upcoming tasks, per-course announcements, and pre-class prep data for
  National Taiwan University students. Triggers on: "NTU COOL", "cool",
  "課程", "作業", "DDL", "下週要準備什麼", "webapp hw", "未交作業".
allowed-tools:
  - Bash(ntu-cool:*)
---

# NTU COOL

Use the `ntu-cool` CLI to answer questions about the user's NTU COOL courses.

## Before anything else

Run `ntu-cool whoami`. If it exits non-zero (most likely exit 2), tell the user:

> NTU COOL session 尚未建立或已過期。請執行 `ntu-cool setup`，會跳出瀏覽器讓你登入一次，登入完成後再重試你的請求。

Do NOT retry on their behalf. Setup requires human action.

## Output style

The user is a student, not a developer. Their response MUST NOT contain CLI commands, code blocks with `ntu-cool …` invocations, or "you can run X next" suggestions. Give the answer directly: dates, links, summary, action items. The only exception is `ntu-cool setup` when the session is expired (they genuinely need to type it).

When the next step requires more data (e.g. viewing an attached PDF), just offer to do it — "要我幫你打開看內容嗎？" — never show the command you would run.

## Commands

Always prefer `--json` for structured parsing. Fall back to human output only if the user asked for it.

- `ntu-cool starred --json` — all starred courses
- `ntu-cool todo --days N --json` — upcoming tasks (default 3 days)
- `ntu-cool course <name> --json` — latest announcements + unread inbox for one course
- `ntu-cool assignments <name> --json` — list every assignment in a course (id, due, points, published)
  - **Default filter:** when presenting to the user, only show assignments where `due` is in the future AND `has_submitted_submissions` is false. Past-due and already-submitted ones are noise — drop them silently. Only include them if the user explicitly asks (e.g. "全部作業", "歷史作業", "已交的").
- `ntu-cool assignment <course> <name> --json` — full description (markdown), due, points, submission types for one assignment
  - If `has_submitted_submissions` is true, just say it's already submitted and stop — don't dump the full description. The user is asking because they forgot; confirming "已交" is the answer.
- `ntu-cool prep <name> --week N --json` — raw data for pre-class prep (syllabus markdown, modules, due assignments)
- `ntu-cool download <url-or-id> [--out PATH]` — download a Canvas file (PDF/zip/etc) by URL or numeric file ID

For `prep`, YOU synthesize the natural-language "here is what to prepare" summary from the JSON. The CLI does not do this.

## Exit codes

| Code | Meaning | Action |
|------|---------|--------|
| 0 | Success | Parse stdout |
| 2 | Session expired | Ask user to run `ntu-cool setup` |
| 4 | Course or assignment name ambiguous | Read `candidates` from stdout, ask user which |
| 5 | Course or assignment not found | Tell user, list available items from stderr |
| 6 | Rate limited | Wait the suggested time; do not auto-retry |
| 8 | Permission denied (instructor hides tab) | Tell user the resource is unavailable |

## Examples

**User:** "我 webapp hw3 有沒有交？"

```
$ ntu-cool course webapp --json
```

Read `upcoming_assignments`; if HW3 listed, it is not yet submitted. If missing, look at `announcements` for confirmation.

**User:** "webapp 作業四在幹嘛？" / "HW4 要做什麼？"

```
$ ntu-cool assignment webapp "作業四" --json
```

Read `assignment.description_markdown` and summarize the brief in 台灣繁體中文. Mention `due`, `points_possible`, `submission_types`, and any deliverable structure spelled out in the description.

**User:** "下週 webapp 上課前要準備什麼？"

```
$ ntu-cool prep webapp --week 1 --json
```

Read `syllabus_markdown`, `modules`, `assignments_due_in_window` and synthesize: readings, deliverables, exam prep.

**User:** "這三天有什麼要交的？"

```
$ ntu-cool todo --days 3 --json
```

Group by course, sort by `hours_left`, bold anything with < 24h.

## Rate limiting

Do NOT loop commands. Each call already throttles to 200ms/request inside the CLI. If you need data for multiple courses, the CLI already caches the starred list for 24h.

## Privacy

Cookies live in macOS Keychain only. Cache files in `~/.ntu-cool/cache/` contain only course metadata (no grades, no messages). `ntu-cool reset` clears everything.
