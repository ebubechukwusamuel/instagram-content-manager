---
name: instagram-content-manager
description: Plan, design, render and deliver Instagram carousel posts as repeatable packages. Handles topic selection, slide copy, brand-consistent rendering with a reusable Pillow engine, QA, and Google Drive delivery. Use when planning or producing Instagram posts, carousels, or a weekly content batch, or when asked to turn a topic into a designed carousel. Posting to Instagram stays manual.
---

# Instagram Content Manager

Turn a topic into a delivered, on-brand carousel package. One repeatable pipeline:

**topic -> brief -> slides -> render -> QA -> deliver to Drive -> human posts**

This skill never publishes to Instagram. It produces files and a checklist; a
human opens the app and posts. If an auto-publish path exists in the project,
leave it alone unless explicitly asked, and always confirm before it runs.

## Setup before the first post

The engine ships with neutral defaults so it renders immediately. Ask the user
for these once, then store them in the post's `Brand(...)` call:

| Input | Where it goes |
|---|---|
| Logo file (PNG with transparency) | `Brand(logo=...)`, and copy to `assets/logo.png` |
| Avatar or headshot | `Brand(avatar=...)`, and copy to `assets/avatar.png` |
| Handle | `Brand(handle="@...")` |
| Palette | `Brand(paper=, night=, accent=, ...)` |
| Drive folder ID | `DRIVE_PARENT_ID` env var |

If the user has no brand assets yet, run the demo, show it, and ask. Do not
invent a logo.

Run `python templates/carousel_engine.py --demo` to render a sample deck and
confirm Pillow is installed.

## Workflow

### 1. Topic and hook

Pick one topic with one promise. Write the promise as a single sentence that
could sit on the cover. If it needs a comma-spliced clause, the promise is not
clear enough yet.

Confirm before building: topic, angle, slide count.

### 2. Scaffold

```bash
python templates/new_post.py --slug my-topic --date 2026-10-20 --slides 9 --out posts
```

Creates `posts/2026-10-20-my-topic/` with `brief.md`, `posting-checklist.md`,
`render_carousel.py`, a vendored `carousel_engine.py`, and `assets/`.

### 3. Brief

Fill in `brief.md` before writing any render code. This is where the thinking
happens, so the render script stays mechanical. See `references/copy-rules.md`.

### 4. Slides

Edit the `build()` function in the post's `render_carousel.py`. Use the
archetypes: `deck.cover(...)`, `deck.content(...)`, `deck.cta(...)`.

```python
deck.save(deck.cover(
    kicker="FOR BEGINNERS",
    headline=["7 Tools to Use for", "Vibe Coding in"],
    accent="Claude.",
    pills=["7 MCP Servers", "Copy and Paste"],
))
deck.save(deck.content(
    index="TOOL 1 / 7",
    title="Chrome DevTools MCP",
    body=["Give Claude live eyes", "inside your browser."],
    code=["claude mcp add chrome-devtools"],
    icon="browser",
))
deck.save(deck.cta(line1="Save this for later", line2="then follow for more"))
```

For anything the archetypes do not cover, call `deck.ground()` and draw with
Pillow primitives, then finish with `deck.progress(draw, deck.n + 1)`. Never
skip the progress bar; it is how a reader knows the deck continues.

Pick the right archetype per slide in `references/slide-patterns.md`.

### 5. Render

```bash
python posts/2026-10-20-my-topic/render_carousel.py
```

Writes `assets/slides/slide-01.png` onward plus a multi-page PDF. Each slide is
drawn at 2x (2160x2700) and downsampled, which is what keeps text edges clean.
Instagram wants 1080x1350; the 2x source is deliberate, do not "fix" it.

### 6. QA

Run the checklist in `references/qa-checklist.md` before delivering. Do not skip
it because the render succeeded. A clean exit code means no exception, not a
good post.

### 7. Deliver

```bash
export DRIVE_PARENT_ID=1AbCdEf...
python templates/upload_to_drive.py --post-dir posts/2026-10-20-my-topic --dry-run
python templates/upload_to_drive.py --post-dir posts/2026-10-20-my-topic
```

Idempotent, so re-running after edits updates in place. Use `--dry-run` first;
it makes no network calls.

### 8. Hand off

Give the user the slide count, the Drive link, and the caption from `brief.md`.
`posting-checklist.md` is theirs to work through.

## Rules that do not bend

- No emojis in slide copy, captions, or files.
- No em dashes. Use colons, commas, or two sentences.
- One idea per slide.
- Every slide carries the progress bar and a brand lockup.
- Max one near-black panel per slide.
- No lorem ipsum, no placeholder text in a delivered package.
- Never publish to Instagram.

## Cadence

Three to four posts a week. Mix two educational, one build-in-public, one
wildcard. See `references/delivery.md` for the weekly rhythm and Drive layout.

## Reference

| File | Read it when |
|---|---|
| `references/brand-system.md` | Setting tokens, type scale, logo and margin rules |
| `references/slide-patterns.md` | Choosing an archetype per slide |
| `references/copy-rules.md` | Writing hooks, captions, and hashtags |
| `references/qa-checklist.md` | Before every delivery |
| `references/delivery.md` | Weekly cadence, Drive structure, handoff |
| `templates/carousel_engine.py` | Extending the engine or adding an icon |
