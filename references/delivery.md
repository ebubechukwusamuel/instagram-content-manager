# Delivery

## Boundary

This pipeline produces files. It does not publish to Instagram.

If the project contains an auto-publish script, leave it alone unless the user
asks for it in that session, and confirm before it runs. Publishing is
irreversible and the account is the user's.

## Cadence

Three to four posts a week.

| Mix | Count | Content |
|---|---|---|
| Educational | 2 | Tool breakdowns, explainers, news takes, guides |
| Build in public | 1 | Real builds, automations, decisions, results |
| Wildcard | 1 | Trending reaction, hot take, or a second educational |

## Rhythm

| When | What |
|---|---|
| Sunday | Scan the week. Pick 3 to 4 topics. Write the promise for each. Confirm with the user. |
| Monday to Tuesday | Scaffold, brief, slides, render, QA. |
| Wednesday | Deliver to Drive. Hand off the caption. |
| Rest of week | The user posts on their own schedule. Swap requests get re-rendered and re-synced. |

## Drive layout

Two workable layouts. Pick one and stay consistent.

**By week**

```
Instagram/
  2026-W43/
    2026-10-20-7-tools-vibe-coding/
      brief.md
      posting-checklist.md
      7-tools-vibe-coding.pdf
      slide-01.png ... slide-09.png
```

**By sequence**

```
Carousels/
  Carousel 13/
    slide-01.png ... slide-09.png
    13-topic.pdf
```

By week is better for planning and retrospectives. By sequence is better when
posts ship out of order.

Find a folder ID by opening it in Drive and copying the last segment of the URL.

```bash
export DRIVE_PARENT_ID=1AbCdEf...
python templates/upload_to_drive.py --post-dir posts/2026-10-20-my-topic --folder "2026-W43"
```

## Idempotency

`upload_to_drive.py` matches on filename. Re-running after a re-render updates
the existing file instead of creating `slide-01 (1).png`. Safe to run freely.

Always `--dry-run` first. It makes no network calls, so it costs nothing.

## Handoff

Give the user three things and stop:

1. Slide count and the cover promise.
2. The Drive link.
3. The caption text, ready to paste.

`posting-checklist.md` is theirs to work through. Do not walk them through
posting unless asked.

## After posting

Record the permalink in `posting-checklist.md`. Over time these are the only
record of what shipped, and they are the input to the next trend scan: formats
that worked get reused.

## Tracking

Keep a running log at `posts/README.md`. One line per post: date, slug, slides,
permalink, format. It is the cheapest way to answer "what did we publish, and
did it work" without opening twelve folders.
