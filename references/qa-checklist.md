# QA Checklist

A clean render means no exception was raised. It does not mean the post is good.
Run this before every delivery.

## Automated

```bash
python -c "from PIL import Image; import glob,sys; [print(p.split('\\\\')[-1], Image.open(p).size) for p in sorted(glob.glob('posts/*/assets/slides/*.png'))]"
```

- [ ] Every PNG is 2160x2700
- [ ] Slide count matches `TOTAL` and the brief
- [ ] Numbering is contiguous from `slide-01.png`
- [ ] PDF exists at the post root with the same page count
- [ ] No `assets/slides/slide-00.png` or gaps from a deleted slide

## Mechanical

- [ ] No emojis in any `.md` or in the render script
- [ ] No em dashes (`grep -n "—" posts/<slug>/*.md posts/<slug>/*.py`)
- [ ] No `lorem`, `TODO`, `placeholder`, `Your headline here`, `xxx`
- [ ] `Brand(handle=...)` is the real handle, not `@yourhandle`
- [ ] Logo and avatar paths resolve, or are deliberately `None`

## Visual, per slide

- [ ] Nothing crosses the 70px margin
- [ ] Nothing sits in the bottom 65px except the progress bar
- [ ] Text is the right color for its ground (see the contrast table in `brand-system.md`)
- [ ] Cover headline is legible at 150px wide
- [ ] Code is legible at thumbnail size, not just at full size
- [ ] Progress bar present, and the counter matches the position
- [ ] Logo lockup present, not overlapping text or the code panel
- [ ] One idea only. No second argument trying to fit.
- [ ] No orphaned single word on its own line
- [ ] No dark panel unless the slide is meant to be dark

## Deck level

- [ ] Cover promise is answered by the slides
- [ ] Count in the promise matches the number of item slides
- [ ] Index format is consistent across every slide
- [ ] Theme rhythm is deliberate, not alternating at random
- [ ] Icon style is consistent, outline or filled, never mixed
- [ ] CTA asks for one action

## Package

- [ ] `brief.md` has filled `### Caption` and `### Hashtags`
- [ ] `posting-checklist.md` has the real slide count
- [ ] Every file in the package is for this post, no leftovers

## Delivery

- [ ] `--dry-run` lists exactly the expected files
- [ ] Google Drive folder is the right one

## Sign-off

A post ships only when every box is checked or consciously waived. If a visual
item cannot be verified without eyes on it, say so explicitly rather than
reporting the deck as clean.
