# Slide Patterns

Pick one archetype per slide. The engine ships three; the table below covers
what each is for and when to compose a custom slide instead.

## Cover

`deck.cover(...)`, `theme="dark"` by default.

```python
deck.cover(
    kicker="FOR BEGINNERS",
    headline=["7 Tools to Use for", "Vibe Coding in"],
    accent="Claude.",
    pills=["7 MCP Servers", "Copy and Paste"],
)
```

| Arg | Purpose |
|---|---|
| `kicker` | Uppercase mono tag, 17px. Names the audience or the mode. Optional. |
| `headline` | Two or three lines, 86px bold. The promise. |
| `accent` | One word, serif italic, in a filled box. The thing being promised. |
| `pills` | Two or three short proofs. Wraps to a second row automatically. |
| `sub` | Mono line above the footer. Optional. |

Covers are the only slide that get a dark ground by default. A light cover
works when the deck that follows is dark, so the cover does not give away the
visual turn.

Rules:

- The headline must be readable as a thumbnail. Test by shrinking to 150px wide.
- `accent` is one word. If it needs two, it is a second headline line.
- Pills are proofs, not topics. "Copy and Paste" beats "Setup".

## Content

`deck.content(...)` is the workhorse and covers most of a deck.

```python
deck.content(
    index="TOOL 1 / 7",
    title="Chrome DevTools MCP",
    body=["Give Claude live eyes", "inside your browser."],
    code=["claude mcp add chrome-devtools"],
    icon="browser",
)
```

| Arg | Purpose |
|---|---|
| `index` | Bold 22px label on a hairline rule. Carries the sequence. |
| `title` | 56px bold. One line. |
| `body` | Two or three lines at 33px. Support copy, never a second idea. |
| `code` | Terminal panel with a tag. The proof. |
| `icon` | Name from `ICONS`, or a `draw_fn` callable. |
| `theme` | `cream` or `dark`. |
| `avatar` | Avatar and handle lockup. Defaults on. |

Every slide needs exactly one of: a command, a number, a diagram, or a named
consequence. A slide with a title and two lines of body and nothing else is a
wasted frame.

Icons available: `browser`, `layers`, `grid`, `book`, `terminal`, `bolt`,
`graph`, `heart`, `comment`, `repost`, `share`, `bookmark`.

**Code panel.** `deck.code_box(d, (70, 745), commands, tag=...)`. Near-black
`panel` fill, mono bold at 23px, accent tag. It sizes itself to the number of
lines. Position it yourself if a slide needs more vertical room. One code
panel per slide.

## CTA

`deck.cta(...)`. Always the last slide.

```python
deck.cta(
    line1="Save this for later",
    line2="then follow for more",
    handle_line="FOLLOW @YOURHANDLE FOR MORE",
)
```

Thick accent frame, white inner card, bookmark badge, engagement icon row,
centered avatar and handle.

Rules:

- One action. "Save this" and "follow for more" is the ceiling.
- The bookmark icon is not decoration; it names the action.
- The engagement row is a visual cue for the algorithm, not a promise.

## Choosing a sequence

**Listicle** (n tools, n steps, n terms): cover, then one content slide per item
with the index carrying the count, then CTA. 8 to 12 slides is normal. The
count in the cover promise must match the number of item slides exactly.

**Problem and shift**: cover naming the pain, one content slide on the cost,
one on the new approach, then two or three on execution, then CTA.

**Single deep idea**: cover, three or four content slides that each advance one
argument, CTA. Five to seven slides total. Resist padding it.

**Build in public**: cover, context slide, the artifact itself with a command
or screenshot region, the result with a number, CTA.

## Composing a custom slide

When the three archetypes do not fit, build the image directly:

```python
from PIL import ImageDraw
from carousel_engine import Brand, Deck

def slide_two_column(deck, left_title, left_body, right_title, right_body):
    im = deck.ground("cream", "center")
    d = ImageDraw.Draw(im)
    half = deck.W // 2 - deck.s(100)

    deck.card(d, (70, 260, 70 + half // deck.b.scale, 1080), deck.b.paper, radius=32)
    deck.card(d, (70 + half // deck.b.scale + 60, 260, 1010, 1080), "#FFFFFF", radius=32)

    d.text((deck.s(110), deck.s(320)), left_title, font=deck.b.font("sans_bold", 48), fill=deck.b.ink)
    deck.lines(d, (110, 400), left_body, "sans_semibold", 32, deck.b.muted_light)

    deck.logo(im, "bottom", 320, 1065)
    d = ImageDraw.Draw(im)
    deck.progress(d, deck.n + 1)
    return im

deck.save(slide_two_column(deck, "Before", ["Manual", "repetitive"], "After", ["One prompt", "reviewed"]))
```

Four obligations for any custom slide:

1. Start from `deck.ground()` so the texture and halo match.
2. Respect the margins from `references/brand-system.md`.
3. End with `deck.progress(d, deck.n + 1)`.
4. Draw units through `deck.s(n)`, never raw pixels. Raw pixels ignore the 2x
   scale and the slide comes out half-sized.

## Continuity across a deck

- Cover dark, content light, CTA light is the reliable default.
- One inverted slide mid-deck reads as a deliberate emphasis. Two in a row
  reads as a mistake.
- The index label format must not change mid-deck. `TOOL 1 / 7` on slide 2 and
  `Step 2` on slide 3 breaks the reader's sense of position.
- Same icon style throughout. Outline or filled, never mixed.
