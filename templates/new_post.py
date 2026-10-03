"""
new_post.py - scaffold a new carousel post package.

Creates the folder layout, a starter render script wired to carousel_engine, and
the three markdown files the pipeline expects. Run it, then fill in the copy.

    python new_post.py --slug 7-tools-vibe-coding --date 2026-10-20
    python new_post.py --slug my-topic --slides 8 --out ../posts

Output:

    posts/2026-10-20-7-tools-vibe-coding/
        brief.md               copy, caption, hashtags
        posting-checklist.md   what the human does at post time
        render_carousel.py     your slide definitions
        carousel_engine.py     vendored so the post renders standalone
        assets/
"""

from __future__ import annotations

import argparse
import shutil
from datetime import date
from pathlib import Path

ENGINE = Path(__file__).resolve().parent / "carousel_engine.py"

BRIEF = """# Brief: {slug}

Status: draft
Slides: {slides}
Canvas: 1080x1350 (renders at 2160x2700, downsampled by the engine)

## Audience

Who this is for, in one line.

## Core promise

The single sentence the cover slide must deliver.

## Angle

Why this topic, why now. What the reader leaves with.

## Slides

| # | Role | Copy |
| --- | --- | --- |
| 1 | Cover | |
| 2 | | |
| {last} | CTA | |

## Copy constraints

- No emojis anywhere.
- No em dashes. Use colons, commas, or separate sentences.
- Every sentence carries value. Cut anything decorative.
- One idea per slide.

### Caption

Opening hook:

Body:

Takeaway:

Question:

### Hashtags

5 to 8, specific over broad. Mix one wide, several narrow.

## Assets

- Logo: `assets/logo.png`
- Avatar: `assets/avatar.png`
"""

CHECKLIST = """# Posting Checklist: {slug}

## Before posting

- [ ] `python render_carousel.py` runs clean
- [ ] All slides present: {slides} expected
- [ ] Every PNG is 2160x2700
- [ ] Caption copied from `brief.md` into the Instagram composer
- [ ] Hashtags placed in the caption, not the first comment
- [ ] PDF exported for the archive

## Posting

- [ ] Carousel: upload slides in numbered order, 1 to {slides}
- [ ] Confirm the app did not reorder on mobile
- [ ] Verify the first slide is legible at thumbnail size
- [ ] Post, then record the permalink here

## After posting

- [ ] Permalink:
- [ ] Notes for next time:

## Delivery

- [ ] Synced to Drive with `upload_to_drive.py`
"""

RENDER = '''"""
Render the {slug} carousel.

    python render_carousel.py

Edit the copy below, not the engine. Engine lives in carousel_engine.py.
"""

from pathlib import Path

from carousel_engine import Brand, Deck

HERE = Path(__file__).resolve().parent
TOTAL = {slides}

brand = Brand(
    logo=HERE / "assets" / "logo.png",
    avatar=HERE / "assets" / "avatar.png",
    handle="@yourhandle",
)

deck = Deck(brand, total=TOTAL, out_dir=HERE / "assets" / "slides", pdf=HERE / "{slug}.pdf")


def build() -> None:
    # ---- Slide 1: cover -------------------------------------------------
    deck.save(deck.cover(
        kicker="FOR BEGINNERS",
        headline=["Your headline", "goes here"],
        accent="And the accent.",
        pills=["Short proof", "Another proof"],
    ))

    # ---- Slides 2 to {last}: content ------------------------------------
    # Repeat this block per slide. icon= takes any name from carousel_engine.ICONS
    # or a callable draw_fn(draw, cx, cy, size, color).
    for i in range(2, {last}):
        deck.save(deck.content(
            index=f"STEP {{i - 1:02d}} / {content_steps}",
            title="One idea per slide",
            body=["Two short lines of support copy.", "Keep it scannable on mobile."],
            code=["your-command --flag value"],
            icon="terminal",
        ))

    # ---- Final slide: CTA -----------------------------------------------
    deck.save(deck.cta(
        line1="Save this for later",
        line2="then follow for more",
        handle_line="FOLLOW @YOURHANDLE FOR MORE",
    ))


if __name__ == "__main__":
    build()
    deck.close()
    print(f"done: {{TOTAL}} slides in {{HERE}}")
'''


def main() -> None:
    ap = argparse.ArgumentParser(description="Scaffold an Instagram carousel post package")
    ap.add_argument("--slug", required=True, help="kebab-case topic slug")
    ap.add_argument("--date", default="", help="YYYY-MM-DD (defaults to today)")
    ap.add_argument("--slides", type=int, default=9, help="total slides including cover and CTA")
    ap.add_argument("--out", default="posts", help="directory to create the package in")
    args = ap.parse_args()

    if args.slides < 3:
        ap.error("--slides must be at least 3 (cover, content, CTA)")

    day = args.date or date.today().isoformat()
    root = Path(args.out).resolve()
    post = root / f"{day}-{args.slug}"

    if post.exists():
        ap.error(f"already exists: {post}")

    (post / "assets").mkdir(parents=True)
    shutil.copy2(ENGINE, post / "carousel_engine.py")

    last = args.slides
    content_steps = max(1, args.slides - 2)

    (post / "brief.md").write_text(
        BRIEF.format(slug=args.slug, slides=args.slides, last=last), encoding="utf-8"
    )
    (post / "posting-checklist.md").write_text(
        CHECKLIST.format(slug=args.slug, slides=args.slides), encoding="utf-8"
    )
    (post / "render_carousel.py").write_text(
        RENDER.format(slug=args.slug, slides=args.slides, last=last, content_steps=content_steps),
        encoding="utf-8",
    )

    print(f"created {post}")
    print("next:")
    print(f"  1. add assets/logo.png and assets/avatar.png to {post / 'assets'}")
    print(f"  2. set Brand(handle=...) in {post / 'render_carousel.py'}")
    print(f"  3. fill in {post / 'brief.md'}")
    print(f"  4. python {post / 'render_carousel.py'}")


if __name__ == "__main__":
    main()
