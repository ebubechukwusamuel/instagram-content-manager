# instagram-content-manager

Turn a topic into a designed, on-brand Instagram carousel package. Repeatable
enough that every post looks like it came from the same brand, and open source
enough that anyone can run it.

The assistant plans, writes, renders, and delivers. **A human posts.** The skill
never publishes to Instagram.

```
topic -> brief -> slides -> render -> QA -> Drive -> human posts
```

## Why this exists

Most Instagram carousels die from one of two things: every post gets designed
from scratch, so nothing looks related, or the designer stalls on layout for an
hour per slide. This removes both. A reusable Pillow engine holds the brand
tokens, margins, and recurring chrome. Each post is a short script that supplies
copy and calls a handful of archetypes.

## Install

Copy the folder into your skills directory:

```bash
git clone <this-repo> ~/.claude/skills/instagram-content-manager
```

Or drop `instagram-content-manager/` into `.claude/skills/` in an existing
project.

Requires Python 3.10+ and Pillow:

```bash
pip install Pillow
```

Google Drive delivery additionally needs the `gws` CLI authenticated.

## Quick start

```bash
cd instagram-content-manager
python templates/carousel_engine.py --demo
```

Renders a four-slide sample deck to `demo_out/`. This is the fastest way to see
what the defaults look like and confirm Pillow is installed.

Then scaffold a real post:

```bash
python templates/new_post.py --slug 7-tools-vibe-coding --date 2026-10-20 --slides 9 --out posts
```

```
posts/2026-10-20-7-tools-vibe-coding/
  brief.md               copy, caption, hashtags
  posting-checklist.md   what the human does at post time
  render_carousel.py     your slide definitions
  carousel_engine.py     vendored, renders standalone
  assets/
    logo.png
    avatar.png
```

Add your logo and avatar to `assets/`, set `Brand(handle=...)`, fill in the
brief, edit `build()`, then:

```bash
python posts/2026-10-20-7-tools-vibe-coding/render_carousel.py
```

Writes `assets/slides/slide-01.png` onward plus a multi-page PDF.

## Writing a post

Three archetypes cover most decks.

```python
from carousel_engine import Brand, Deck

brand = Brand(logo="assets/logo.png", avatar="assets/avatar.png", handle="@you")
deck = Deck(brand, total=9, out_dir="assets/slides", pdf="post.pdf")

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
deck.close()
```

Icons: `browser`, `layers`, `grid`, `book`, `terminal`, `bolt`, `graph`,
`heart`, `comment`, `repost`, `share`, `bookmark`. Pass a
`draw_fn(draw, cx, cy, size, color)` for anything custom. All icons are drawn
with Pillow primitives, so there are no asset downloads.

## Branding

Set tokens once on `Brand`. Every slide reads from it, so a change propagates.

```python
Brand(
    paper="#F8F3ED", night="#0D0F12", accent="#D97757",
    logo="assets/logo.png", avatar="assets/avatar.png", handle="@you",
)
```

Defaults are a warm editorial palette with a terracotta accent. Swap the hex
values and keep the roles. See `references/brand-system.md` for the full token
table, contrast pairs, margins, and how to point `fonts` at your own typefaces.

## Deliver to Drive

```bash
export DRIVE_PARENT_ID=1AbCdEf...
python templates/upload_to_drive.py --post-dir posts/2026-10-20-7-tools-vibe-coding --dry-run
python templates/upload_to_drive.py --post-dir posts/2026-10-20-7-tools-vibe-coding
```

Idempotent. Matches on filename, so re-running updates in place rather than
creating duplicates. `--dry-run` makes no network calls.

## Layout

```
instagram-content-manager/
  SKILL.md                     the workflow an agent follows
  README.md                    this file
  templates/
    carousel_engine.py         the engine: tokens, chrome, archetypes, icons
    new_post.py                scaffold a post package
    upload_to_drive.py         idempotent Drive sync
  references/
    brand-system.md            tokens, type scale, margins, contrast
    slide-patterns.md          choosing an archetype per slide
    copy-rules.md              hooks, captions, hashtags, voice
    qa-checklist.md            pre-delivery checks
    delivery.md                cadence, Drive layout, handoff
```

## Design notes

Slides render at 2160x2700 and Instagram displays them at 1080x1350. Pillow
does not antialias shape edges, so the engine draws at 2x and downsamples in
`Deck.save()`. That supersampling is what keeps type smooth. Do not "fix" the
dimensions.

Default fonts are Windows-bundled (`segoeuib`, `seguisb`, `georgiaz`,
`consolab`) so the engine has no font dependency. Override via `Brand.fonts`.

When composing a custom slide, draw units through `deck.s(n)` and finish with
`deck.progress(d, deck.n + 1)`. Raw pixels ignore the 2x scale and the slide
comes out half-sized.

## Rules

- No emojis in slide copy, captions, or files.
- No em dashes.
- One idea per slide.
- Every slide carries the progress bar and a brand lockup.
- Max one near-black panel per slide.
- No placeholder text in a delivered package.
- Never publish to Instagram.

## License

MIT. See `LICENSE`.
