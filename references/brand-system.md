# Brand System

Tokens are set once on `Brand` in the post's `render_carousel.py`. Everything
else reads from there, so a change propagates across every slide in the deck.

## Canvas

| Use | Size | Rendered at |
|---|---|---|
| Feed post, carousel | 1080 x 1350 (4:5) | 2160 x 2700 |
| Story, reel cover | 1080 x 1920 (9:16) | 2160 x 3840 |

Always draw at 2x. Pillow has no antialiasing on shape edges, so supersampling
and downsampling in `Deck.save()` is what produces smooth type. Rendering at
1x looks visibly rough.

Pass a non-default size to `Deck(size=VERTICAL)`. Slide archetypes read their
positions from `deck.W` / `deck.H`, but the vertical layouts are tuned for 4:5,
so check spacing on a 9:16 render before delivering.

## Color

Default tokens are a warm editorial palette with a terracotta accent. Override
what does not fit; keep the roles consistent.

| Token | Default | Role |
|---|---|---|
| `paper` | `#F8F3ED` | Light ground |
| `night` | `#0D0F12` | Dark ground |
| `ink` | `#0D0F12` | Body text on light |
| `on_dark` | `#F0F6FC` | Text on dark |
| `accent` | `#D97757` | Primary accent, progress fill, index text |
| `accent_deep` | `#C85A32` | Accent text on light grounds |
| `accent_bright` | `#FF6A00` | Rare high-energy accent |
| `accent_soft` | `#E8927C` | Frames, inactive engagement icons |
| `muted` | `#8B949E` | Secondary text on dark |
| `muted_light` | `#57606A` | Secondary text on light |
| `rule` | `#E5DDD3` | Hairlines, index rules |
| `panel` | `#161B22` | Code and terminal panels |

Rules:

- Light ground is the default. Dark grounds are for covers and code slides.
- One warm panel per slide at most. Two dark panels reads as an accident.
- Accent carries meaning: index numbers, progress, emphasis, the CTA badge.
- Never place `accent` text directly on `paper`. Use `accent_deep`.

## Contrast

Instagram renders in both light and dark mode. Check every text and background
pair at actual size, not zoomed out.

| Ground | Text |
|---|---|
| `paper` | `ink` |
| `night`, `panel` | `on_dark` |
| `accent` fill | `#FFFFFF` |
| `paper` fill | `ink` |

Muted text is for support copy only, never for the promise or the CTA.

## Typography

Default faces are Windows-bundled, so the engine has no font dependency. Point
`Brand.fonts` at your own files to change the pairing.

| Role | Default file | Use |
|---|---|---|
| `sans_bold` | `segoeuib.ttf` | Headlines, titles, pills |
| `sans_semibold` | `seguisb.ttf` | Body copy |
| `sans` | `segoeui.ttf` | Secondary text |
| `serif_italic` | `georgiaz.ttf` | The one accent word on a cover |
| `mono_bold` | `consolab.ttf` | Code, tags, counters |
| `mono` | `consola.ttf` | Secondary code |

Sizes are set by the archetypes, not passed in:

| Element | Size | Role |
|---|---|---|
| Cover headline | 86, or 74 when a line runs long | Largest thing on the deck |
| Cover accent word | 82, serif italic | One per cover |
| Content title | 56 | One per content slide |
| Content body | 33 | Two or three lines maximum |
| Code | 23 mono bold | Must be readable at thumbnail size |
| Index label | 22 bold | Sits on the hairline rule |
| Pill and tag | 17 to 26 mono bold | Small, uppercase |
| Progress counter | 17 mono bold | Bottom right |

Rules:

- One serif italic word per cover, maximum. It is the accent, not a font choice.
- Sentence case. No all-caps headlines. Tags and pills are the exception.
- If a headline needs a third line, shorten the copy rather than shrinking type.

## Logo and identity

Two independent lockups. Both are optional; a deck with neither still renders.

**Logo mark.** `Brand(logo=...)`, drawn by `deck.logo(im, where, width, y)`:

- `where="bottom"` centers it at `y=1065`, the footer safe zone.
- `where="top"` pins it right at `y=85`, used on covers.
- Keep width between 280 and 340 at 1080 wide. Below 240 it stops reading.
- The mark must have transparency. Crop it to its bounding box first; the
  engine does this, but a logo with a white matte will show a white box.

**Avatar and handle.** `Brand(avatar=..., handle=...)`, drawn by
`deck.identity(im, x, y, size)`. Circular crop, handle in `sans_bold` at 28.
Content slides pass `avatar=True` by default; the CTA slide places it centered
inside the frame.

Rules:

- One logo lockup per slide. Never both top and bottom on a content slide.
- Never place a lockup over text or inside the code panel.
- Clear space of at least half the logo height on all sides.

## Margins

| Edge | Value |
|---|---|
| Left and right | 70 |
| Top | 75 to 95 |
| Content start | 170 |
| Footer lockup | 1065 |
| Progress bar | 65 from the bottom |

70 is not decorative. Instagram crops 4:5 posts slightly in some feed contexts,
and the profile grid crops harder. Text at the margin survives both.

## Background

`deck.ground(theme, glow)` draws the ground, a blurred accent halo, and a dot
grid at 24px spacing. Themes are `cream` and `dark`; glow positions are
`center` and `top_right`.

The dot grid is a texture at roughly 5 percent opacity. It keeps large flat
areas from looking dead on a phone. If it interferes with small body copy,
increase the dot step rather than removing the grid.

## Extending

- **New icon:** add a `draw_fn(draw, cx, cy, size, color)` to `carousel_engine.py`
  and register it in `ICONS`. Primitives only, no external assets.
- **New archetype:** write a `slide_*(deck, ...) -> Image.Image` function that
  starts from `deck.ground()` and ends with `deck.progress(d, deck.n + 1)`.
- **New token:** add a field to `Brand`. Do not scatter hex literals through
  the archetypes; that is how decks drift off-brand.
