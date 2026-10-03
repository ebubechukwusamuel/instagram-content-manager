"""
carousel_engine.py - reusable Instagram carousel rendering engine (Pillow).

Brand-agnostic. Import it, describe your slides, get PNGs plus a PDF.

    from carousel_engine import Brand, Carousel

    brand = Brand(logo="assets/logo.png", handle="@yourhandle")
    deck = Carousel(brand, total=9, out_dir="assets/slides", pdf="my-post.pdf")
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
        code=["claude mcp add chrome-devtools", "-- npx -y chrome-devtools-mcp"],
        icon="browser",
    ))
    deck.close()

Every slide is 1080x1350 by default, drawn at 2x and downsampled for clean
edges. Supply `icon=` a name from ICONS, or pass `draw_fn(draw, cx, cy, size,
color)` for anything custom.

CLI: `python carousel_engine.py --demo` renders a sample deck to ./demo_out.
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Sequence

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Canvas geometry. Feed carousels are 4:5; stories and reels are 9:16.
FEED = (1080, 1350)
VERTICAL = (1080, 1920)

# Windows-bundled faces keep the engine dependency-free. Swap in Brand.fonts to
# use your own files.
SYSTEM_FONTS = {
    "sans_bold": "segoeuib.ttf",
    "sans": "segoeui.ttf",
    "sans_semibold": "seguisb.ttf",
    "serif_italic": "georgiaz.ttf",
    "mono": "consola.ttf",
    "mono_bold": "consolab.ttf",
}


def _hex(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


@dataclass
class Brand:
    """Design tokens for one account. Override anything; defaults are neutral."""

    logo: str | Path | None = None
    avatar: str | Path | None = None
    handle: str = ""

    paper: str = "#F8F3ED"
    ink: str = "#0D0F12"
    night: str = "#0D0F12"
    accent: str = "#D97757"
    accent_deep: str = "#C85A32"
    accent_bright: str = "#FF6A00"
    accent_soft: str = "#E8927C"
    muted: str = "#8B949E"
    muted_light: str = "#57606A"
    rule: str = "#E5DDD3"
    panel: str = "#161B22"
    on_dark: str = "#F0F6FC"

    fonts_dir: str | Path = Path(r"C:\Windows\Fonts")
    fonts: dict[str, str] = field(default_factory=lambda: dict(SYSTEM_FONTS))
    scale: int = 2

    def font(self, role: str, size: int) -> ImageFont.FreeTypeFont:
        name = self.fonts.get(role, "sans")
        for candidate in (name, "arial.ttf"):
            try:
                return ImageFont.truetype(str(Path(self.fonts_dir) / candidate), size)
            except OSError:
                continue
        return ImageFont.load_default()


class Deck:
    """A canvas plus the recurring chrome every slide shares."""

    def __init__(
        self,
        brand: Brand,
        total: int,
        out_dir: str | Path = "assets/slides",
        pdf: str | Path | None = None,
        size: tuple[int, int] = FEED,
    ) -> None:
        self.b = brand
        self.total = total
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.pdf = Path(pdf) if pdf else None
        self.W, self.H = size[0] * brand.scale, size[1] * brand.scale
        self.pages: list[Image.Image] = []
        self.n = 0

    # -- units -------------------------------------------------------------
    def s(self, n: float) -> int:
        return int(n * self.b.scale)

    # -- grounds -----------------------------------------------------------
    def ground(self, theme: str = "cream", glow: str = "center") -> Image.Image:
        b = self.b
        base = _hex(b.night if theme == "dark" else b.paper)
        im = Image.new("RGBA", (self.W, self.H), base + (255,))

        halo = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        rgb = _hex(b.accent)
        if theme == "dark":
            spots = {
                "center": (self.W / 2, self.H * 0.55, self.s(500)),
                "top_right": (self.W * 0.95, self.s(200), self.s(420)),
            }
            cx, cy, r = spots.get(glow, spots["center"])
            hd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgb + (48,))
            halo = halo.filter(ImageFilter.GaussianBlur(self.s(85)))
        else:
            hd.ellipse(
                (
                    self.W / 2 - self.s(520),
                    self.s(120),
                    self.W / 2 + self.s(520),
                    self.s(880),
                ),
                fill=(255, 240, 230, 110),
            )
            halo = halo.filter(ImageFilter.GaussianBlur(self.s(90)))
        im.alpha_composite(halo)

        d = ImageDraw.Draw(im)
        dot = (38, 44, 54, 120) if theme == "dark" else (214, 204, 194, 120)
        step, rad = self.s(24), max(1, self.s(1.2))
        for x in range(step // 2, self.W, step):
            for y in range(step // 2, self.H, step):
                d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=dot)
        return im

    # -- chrome ------------------------------------------------------------
    def logo(self, im: Image.Image, where: str = "bottom", width: int = 320, y: int = 1075) -> None:
        if not self.b.logo or not Path(self.b.logo).exists():
            return
        mark = Image.open(self.b.logo).convert("RGBA")
        if box := mark.getbbox():
            mark = mark.crop(box)
        w = self.s(width)
        h = int(mark.height * (w / mark.width))
        x = self.W // 2 if where == "bottom" else self.W - self.s(70) - w
        im.alpha_composite(mark.resize((w, h), Image.Resampling.LANCZOS), (x, self.s(y)))

    def identity(self, im: Image.Image, x: int, y: int, size: int = 64, dark: bool = False) -> None:
        """Circular avatar plus handle, the way a post proves authorship."""
        b = self.b
        d = ImageDraw.Draw(im)
        if b.avatar and Path(b.avatar).exists():
            face = Image.open(b.avatar).convert("RGBA")
            side = self.s(size)
            face = face.resize((side, side), Image.Resampling.LANCZOS)
            mask = Image.new("L", (side, side), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, side, side), fill=255)
            im.paste(face, (self.s(x), self.s(y)), mask)
            tx = self.s(x) + side + self.s(20)
        else:
            tx = self.s(x)
        if b.handle:
            d.text(
                (tx, self.s(y) + self.s(size) // 2),
                b.handle,
                font=b.font("sans_bold", 28),
                fill=b.on_dark if dark else b.ink,
                anchor="lm",
            )

    def progress(self, d: ImageDraw.ImageDraw, current: int, dark: bool = False) -> None:
        b = self.b
        y = self.H - self.s(65)
        x0, x1 = self.s(70), self.W - self.s(140)
        d.rounded_rectangle(
            (x0, y, x1, y + self.s(5)), radius=self.s(3), fill=b.rule if not dark else "#30363D"
        )
        filled = int((x1 - x0) * (current / max(1, self.total)))
        if filled > 0:
            d.rounded_rectangle((x0, y, x0 + filled, y + self.s(5)), radius=self.s(3), fill=b.accent)
        d.text(
            (self.W - self.s(70), y + self.s(2)),
            f"{current}/{self.total}",
            font=b.font("mono_bold", 17),
            fill=b.muted if dark else "#8C827A",
            anchor="rm",
        )

    # -- primitives --------------------------------------------------------
    def pill(
        self,
        d: ImageDraw.ImageDraw,
        xy: tuple[int, int],
        text: str,
        fill: str,
        fg: str,
        size: int = 17,
        pad: int = 26,
        outline: str | None = None,
        height: int = 50,
    ) -> int:
        f = self.b.font("mono_bold", size)
        tw = d.textbbox((0, 0), text, font=f)[2]
        w, h = tw + self.s(pad * 2), self.s(height)
        x, y = self.s(xy[0]), self.s(xy[1])
        d.rounded_rectangle(
            (x, y, x + w, y + h), radius=h // 2, fill=fill, outline=outline, width=self.s(2)
        )
        d.text((x + w // 2, y + h // 2), text, font=f, fill=fg, anchor="mm")
        return w

    def card(
        self,
        d: ImageDraw.ImageDraw,
        box: tuple[int, int, int, int],
        fill: str,
        outline: str | None = None,
        radius: int = 26,
        border: int = 2,
    ) -> None:
        d.rounded_rectangle(
            tuple(self.s(v) for v in box),
            radius=self.s(radius),
            fill=fill,
            outline=outline,
            width=self.s(border),
        )

    def lines(
        self,
        d: ImageDraw.ImageDraw,
        xy: tuple[int, int],
        rows: Sequence[str],
        role: str = "sans",
        size: int = 34,
        fill: str | None = None,
        gap: int = 52,
    ) -> int:
        f = self.b.font(role, size)
        x, y = self.s(xy[0]), self.s(xy[1])
        for i, row in enumerate(rows):
            d.text((x, y + i * self.s(gap)), row, font=f, fill=fill or self.b.ink)
        return y + len(rows) * self.s(gap)

    def code_box(
        self, d: ImageDraw.ImageDraw, xy: tuple[int, int], commands: Sequence[str], tag: str = "SETUP COMMAND"
    ) -> int:
        """Near-black terminal panel. Max one per slide; it carries the proof."""
        x, y = self.s(xy[0]), self.s(xy[1])
        w = self.W - 2 * x
        h = self.s(190) if len(commands) == 1 else self.s(140 + 44 * len(commands))
        self.card(d, (xy[0], xy[1], xy[0] + w // self.b.scale, xy[1] + h // self.b.scale), self.b.panel)

        f_tag = self.b.font("mono_bold", 19)
        tag_y = y + self.s(40)
        d.rounded_rectangle(
            (x + self.s(38), tag_y - self.s(14), x + self.s(58), tag_y + self.s(8)),
            radius=self.s(4),
            outline=self.b.accent,
            width=self.s(2),
        )
        d.text((x + self.s(70), tag_y), tag, font=f_tag, fill=self.b.accent, anchor="lm")

        f_code = self.b.font("mono_bold", 23)
        for i, cmd in enumerate(commands):
            d.text(
                (x + self.s(38), tag_y + self.s(52) + i * self.s(44)),
                cmd,
                font=f_code,
                fill="#FFFFFF",
            )
        return h // self.b.scale

    # -- output ------------------------------------------------------------
    def save(self, im: Image.Image) -> Path:
        self.n += 1
        flat = im.convert("RGB")
        path = self.out / f"slide-{self.n:02d}.png"
        flat.save(path, "PNG", optimize=True)
        self.pages.append(flat)
        print(f"  slide-{self.n:02d}.png  {flat.width}x{flat.height}")
        return path

    def close(self) -> Path | None:
        if self.pdf and self.pages:
            self.pdf.parent.mkdir(parents=True, exist_ok=True)
            self.pages[0].save(
                self.pdf, "PDF", resolution=150.0, save_all=True, append_images=self.pages[1:]
            )
            print(f"  {self.pdf.name}  ({len(self.pages)} pages)")
            return self.pdf
        return None


# ---------------------------------------------------------------------------
# Vector icon set. Each draws with primitives, so no asset downloads and no
# dependency on any icon font. Add your own with draw_fn=.
# ---------------------------------------------------------------------------


def icon_browser(d, cx, cy, size, color):
    bw, bh, lw = int(size * 1.05), int(size * 0.72), max(2, int(size * 0.02))
    x, y = cx - bw // 2, cy - bh // 2
    d.rounded_rectangle((x, y, x + bw, y + bh), radius=int(size * 0.07), outline=color, width=lw)
    head = int(bh * 0.28)
    d.line([(x, y + head), (x + bw, y + head)], fill=color, width=lw)
    for i in range(3):
        r = int(size * 0.018)
        dx = x + int(size * 0.09) + i * int(size * 0.07)
        d.ellipse((dx - r, y + head // 2 - r, dx + r, y + head // 2 + r), fill=color)
    my = y + head + (bh - head) // 2
    for dx in (0.32, 0.52):
        px = x + int(bw * dx)
        arm = int(size * 0.13)
        d.line([(px, my - arm), (px - arm, my), (px, my + arm)], fill=color, width=lw)
        d.line([(px, my - arm), (px + arm, my), (px, my + arm)], fill=color, width=lw)


def icon_layers(d, cx, cy, size, color):
    lw = max(2, int(size * 0.02))
    cw, ch = int(size * 0.65), int(size * 0.68)
    for dx, dy in ((-0.42, -0.18), (-0.14, -0.38)):
        x, y = cx + int(size * dx), cy + int(size * dy)
        d.rounded_rectangle((x, y, x + cw, y + ch), radius=int(size * 0.07), outline=color, width=lw)
    x, y = cx - int(size * 0.14), cy - int(size * 0.38)
    d.rounded_rectangle((x, y, x + cw, y + ch), radius=int(size * 0.07), fill="#F8F3ED", outline=color, width=lw)
    for i, ratio in enumerate((1.0, 0.75, 0.5)):
        d.rounded_rectangle(
            (x + int(size * 0.08), y + int(size * 0.12) + i * int(size * 0.1),
             x + int(size * 0.08) + int((cw - int(size * 0.16)) * ratio),
             y + int(size * 0.12) + i * int(size * 0.1) + max(2, int(size * 0.025))),
            radius=max(1, int(size * 0.015)), fill=color,
        )


def icon_grid(d, cx, cy, size, color):
    lw = max(2, int(size * 0.02))
    tile, gap = int(size * 0.38), int(size * 0.055)
    x0, y0 = cx - tile - gap // 2, cy - tile - gap // 2
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        d.rounded_rectangle(
            (x0 + dx * (tile + gap), y0 + dy * (tile + gap),
             x0 + dx * (tile + gap) + tile, y0 + dy * (tile + gap) + tile),
            radius=int(size * 0.08), outline=color, width=lw,
        )


def icon_book(d, cx, cy, size, color):
    lw = max(2, int(size * 0.02))
    w, h = int(size * 0.9), int(size * 0.72)
    x, y = cx - w // 2, cy - h // 2
    d.line([(cx, y), (cx, y + h)], fill=color, width=lw)
    for side in (-1, 1):
        ex = cx + side * w // 2
        d.line([(cx, y), (ex, y + int(h * 0.08))], fill=color, width=lw)
        d.line([(ex, y + int(h * 0.08)), (ex, y + h)], fill=color, width=lw)
        for i in range(3):
            ly = y + int(h * (0.28 + i * 0.18))
            d.line([(cx + side * int(w * 0.08), ly), (ex - side * int(w * 0.08), ly)], fill=color, width=lw)


def icon_terminal(d, cx, cy, size, color):
    lw = max(2, int(size * 0.02))
    bw, bh = int(size * 1.05), int(size * 0.78)
    x, y = cx - bw // 2, cy - bh // 2
    d.rounded_rectangle((x, y, x + bw, y + bh), radius=int(size * 0.07), outline=color, width=lw)
    a = int(size * 0.16)
    d.line([(x + int(size * 0.18), y + int(bh * 0.36)), (x + int(size * 0.18) + a, y + int(bh * 0.55))],
           fill=color, width=lw)
    d.line([(x + int(size * 0.18) + a, y + int(bh * 0.55)), (x + int(size * 0.18), y + int(bh * 0.74))],
           fill=color, width=lw)
    d.line([(x + int(size * 0.44), y + int(bh * 0.72)), (x + int(size * 0.82), y + int(bh * 0.72))],
           fill=color, width=lw)


def icon_bolt(d, cx, cy, size, color):
    w = int(size * 0.42)
    pts = [
        (cx + int(w * 0.35), cy - int(size * 0.5)),
        (cx - int(w * 0.55), cy + int(size * 0.08)),
        (cx - int(w * 0.05), cy + int(size * 0.08)),
        (cx - int(w * 0.35), cy + int(size * 0.5)),
        (cx + int(w * 0.55), cy - int(size * 0.08)),
        (cx + int(w * 0.05), cy - int(size * 0.08)),
    ]
    d.polygon(pts, fill=color)


def icon_graph(d, cx, cy, size, color):
    lw = max(2, int(size * 0.022))
    r = int(size * 0.09)
    pts = {
        "a": (cx - int(size * 0.36), cy + int(size * 0.32)),
        "b": (cx - int(size * 0.36), cy - int(size * 0.32)),
        "c": (cx + int(size * 0.36), cy - int(size * 0.04)),
    }
    for src in ("a", "b"):
        d.line([pts[src], pts["c"]], fill=color, width=lw)
        d.line([pts[src], pts["b" if src == "a" else "a"]], fill=color, width=lw)
    for (px, py) in pts.values():
        d.ellipse((px - r, py - r, px + r, py + r), fill="#F8F3ED", outline=color, width=lw)


def icon_heart(d, cx, cy, size, color):
    d.ellipse((cx - int(size * 0.48), cy - int(size * 0.4), cx, cy + int(size * 0.1)), fill=color)
    d.ellipse((cx, cy - int(size * 0.4), cx + int(size * 0.48), cy + int(size * 0.1)), fill=color)
    d.polygon(
        [(cx - int(size * 0.46), cy - int(size * 0.1)),
         (cx + int(size * 0.46), cy - int(size * 0.1)),
         (cx, cy + int(size * 0.48))], fill=color,
    )


def icon_comment(d, cx, cy, size, color):
    w, h = int(size * 0.8), int(size * 0.65)
    x, y = cx - w // 2, cy - h // 2 - int(size * 0.08)
    d.rounded_rectangle((x, y, x + w, y + h), radius=int(size * 0.2), outline=color, width=max(2, int(size * 0.02)))
    d.polygon(
        [(x + int(w * 0.25), y + h), (x + int(w * 0.15), y + h + int(size * 0.2)), (x + int(w * 0.45), y + h)],
        fill=color,
    )


def icon_repost(d, cx, cy, size, color):
    lw = max(2, int(size * 0.02))
    hw, hh = int(size * 0.35), int(size * 0.25)
    d.arc((cx - hw, cy - hh, cx + hw, cy + hh), 180, 360, fill=color, width=lw)
    d.arc((cx - hw, cy - hh, cx + hw, cy + hh), 0, 180, fill=color, width=lw)
    for sgn in (-1, 1):
        d.polygon(
            [(cx + sgn * hw, cy - int(hh * 0.4)), (cx + sgn * (hw + int(size * 0.02)), cy),
             (cx + sgn * hw, cy + int(hh * 0.4))], fill=color,
        )


def icon_share(d, cx, cy, size, color):
    w = int(size * 0.75)
    x, y = cx - w // 2, cy - w // 2
    lw = max(2, int(size * 0.02))
    d.polygon(
        [(x + w, y), (x, y + int(w * 0.45)), (x + int(w * 0.4), y + int(w * 0.55)),
         (x + int(w * 0.45), y + w), (x + w, y)], outline=color, width=lw,
    )
    d.line([(x + int(w * 0.4), y + int(w * 0.55)), (x + w, y)], fill=color, width=lw)


def icon_bookmark(d, cx, cy, size, color):
    w, h = int(size * 0.65), int(size * 0.85)
    x, y = cx - w // 2, cy - h // 2
    d.polygon([(x, y), (x + w, y), (x + w, y + h), (cx, y + h - int(h * 0.3)), (x, y + h)], fill=color)


ICONS: dict[str, Callable[..., None]] = {
    "browser": icon_browser, "layers": icon_layers, "grid": icon_grid, "book": icon_book,
    "terminal": icon_terminal, "bolt": icon_bolt, "graph": icon_graph, "heart": icon_heart,
    "comment": icon_comment, "repost": icon_repost, "share": icon_share, "bookmark": icon_bookmark,
}




# ---------------------------------------------------------------------------
# Slide archetypes. One per post role. Each returns a finished RGBA image.
# ---------------------------------------------------------------------------


def slide_cover(
    deck: Deck,
    kicker: str = "",
    headline: Sequence[str] = (),
    accent: str = "",
    pills: Sequence[str] = (),
    sub: str = "",
    theme: str = "dark",
) -> Image.Image:
    """Slide 1. Stops the scroll: promise up front, swipe cue, brand signal."""
    b = deck.b
    im = deck.ground(theme, "center")
    d = ImageDraw.Draw(im)
    ink = b.on_dark if theme == "dark" else b.ink

    if kicker:
        deck.pill(d, (70, 95), kicker, "#121824" if theme == "dark" else "#FFFFFF",
                  b.accent_soft if theme == "dark" else b.accent_deep, outline=b.accent if theme == "dark" else b.rule)
    deck.logo(im, "top", 300, 85)

    size = 86 if max((len(h) for h in headline), default=0) < 26 else 74
    y = deck.s(330)
    f = b.font("sans_bold", size)
    for row in headline:
        d.text((deck.s(70), y), row, font=f, fill=ink)
        y += deck.s(112)

    if accent:
        fa = b.font("serif_italic", size - 4)
        tw = d.textbbox((0, 0), accent, font=fa)[2]
        bw, bh = tw + deck.s(75), deck.s(118)
        deck.card(d, (70, y // deck.b.scale, 70 + bw // deck.b.scale, y // deck.b.scale + 118), b.accent, radius=24)
        d.text((deck.s(70) + bw // 2, y + bh // 2 - deck.s(2)), accent, font=fa, fill="#FFFFFF", anchor="mm")

    if pills:
        pf = b.font("sans_bold", 26)
        px, py, ph = deck.s(70), y + deck.s(170), deck.s(76)
        for p in pills:
            pw = d.textbbox((0, 0), p, font=pf)[2] + deck.s(64)
            if px + pw > deck.W - deck.s(70):
                px, py = deck.s(70), py + ph + deck.s(24)
            deck.card(d, (px // deck.b.scale, py // deck.b.scale,
                          (px + pw) // deck.b.scale, (py + ph) // deck.b.scale),
                      "#181D26" if theme == "dark" else "#FFFFFF",
                      outline="#4B5668" if theme == "dark" else b.rule, radius=38)
            d.text((px + pw // 2, py + ph // 2), p, font=pf, fill=ink, anchor="mm")
            px += pw + deck.s(24)

    if sub:
        d.text((deck.s(70), deck.H - deck.s(210)), sub, font=b.font("mono_bold", 22),
               fill=b.muted if theme == "dark" else b.muted_light, anchor="lm")

    d = ImageDraw.Draw(im)
    deck.progress(d, deck.n + 1, dark=theme == "dark")
    return im


def slide_content(
    deck: Deck,
    index: str = "",
    title: str = "",
    body: Sequence[str] = (),
    code: Sequence[str] = (),
    icon: str | Callable[..., None] | None = None,
    theme: str = "cream",
    avatar: bool = True,
) -> Image.Image:
    """The workhorse. One idea, one proof: a command, a diagram, or a metric."""
    b = deck.b
    im = deck.ground(theme, "center")
    d = ImageDraw.Draw(im)
    ink = b.on_dark if theme == "dark" else b.ink
    body_ink = b.muted if theme == "dark" else b.muted_light

    if avatar and (b.avatar or b.handle):
        deck.identity(im, 70, 75, 60, dark=theme == "dark")

    y = deck.s(170)
    if index:
        f = b.font("sans_bold", 22)
        d.text((deck.s(70), y), index, font=f, fill=b.accent, anchor="lm")
        iw = d.textbbox((0, 0), index, font=f)[2]
        d.line([(deck.s(70) + iw + deck.s(25), y), (deck.W - deck.s(70), y)],
               fill=b.rule if theme != "dark" else "#30363D", width=deck.s(2))
        y += deck.s(55)

    if title:
        d.text((deck.s(70), y), title, font=b.font("sans_bold", 56), fill=ink)
        y += deck.s(92)

    if body:
        y = deck.lines(d, (70, y // deck.b.scale), body, "sans_semibold", 33, body_ink, gap=50)

    if icon:
        fn = ICONS.get(icon) if isinstance(icon, str) else icon
        if fn:
            fn(d, deck.W // 2, deck.s(600), deck.s(280), b.accent)

    if code:
        deck.code_box(d, (70, 745), code)

    deck.logo(im, "bottom", 320, 1065)
    d = ImageDraw.Draw(im)
    deck.progress(d, deck.n + 1, dark=theme == "dark")
    return im


def slide_cta(
    deck: Deck,
    line1: str = "Save this for later",
    line2: str = "",
    handle_line: str = "",
    theme: str = "cream",
) -> Image.Image:
    """Final slide. Exactly one action, framed, with the engagement cue."""
    b = deck.b
    im = deck.ground(theme, "center")
    d = ImageDraw.Draw(im)

    deck.card(d, (70, 100, 1010, 950), None, outline=b.accent_soft, radius=40, border=18)
    deck.card(d, (88, 118, 992, 932), "#FFFFFF", radius=26)

    if b.avatar or b.handle:
        deck.identity(im, 345, 168, 72)

    bx, by, bs = 452, 283, 135
    deck.card(d, (bx, by, bx + bs, by + bs), b.paper, radius=30)
    icon_bookmark(d, bx + bs // 2, by + bs // 2, deck.s(56), b.panel)

    f = b.font("sans_bold", 48)
    y = by + bs + deck.s(60)
    tw = d.textbbox((0, 0), line1, font=f)[2]
    d.text((deck.W // 2 - tw // 2, y), line1, font=f, fill=b.ink)
    if line2:
        d.text((deck.W // 2, y + deck.s(78)), line2, font=f, fill=b.ink, anchor="mm")

    row = y + deck.s(230)
    for i, (name, col) in enumerate((("heart", b.accent_soft), ("comment", b.panel),
                                     ("repost", b.panel), ("share", b.panel))):
        ICONS[name](d, deck.W // 2 + (i - 1.5) * deck.s(95), row, deck.s(46), col)

    if handle_line:
        d.text((deck.W // 2, deck.s(1000)), handle_line, font=b.font("mono_bold", 22),
               fill=b.muted_light, anchor="mm")

    deck.logo(im, "bottom", 320, 1075)
    d = ImageDraw.Draw(im)
    deck.progress(d, deck.n + 1, dark=theme == "dark")
    return im


# Convenience aliases so post scripts read cleanly: deck.cover(...), deck.content(...).
Deck.cover = slide_cover      # type: ignore[attr-defined]
Deck.content = slide_content  # type: ignore[attr-defined]
Deck.cta = slide_cta          # type: ignore[attr-defined]


def demo(out: str | Path = "demo_out") -> None:
    """Render a throwaway deck so you can eyeball the defaults before branding."""
    out = Path(out)
    deck = Deck(Brand(handle="@yourhandle"), total=4, out_dir=out / "slides", pdf=out / "demo.pdf")
    deck.save(deck.cover(kicker="FOR BEGINNERS", headline=["How to Build", "a Second Brain"],
                         accent="With Claude.", pills=["No Setup", "Works Offline"]))
    deck.save(deck.content(index="STEP 01 / 03", title="Give it your files",
                           body=["Drop in notes, PDFs and past", "posts. It reads all of it."],
                           code=["claude --add-dir ./notes"], icon="book"))
    deck.save(deck.content(index="STEP 02 / 03", title="State the rules",
                           body=["Voice, format and topic lanes", "in one config file."],
                           icon="layers"))
    deck.save(deck.cta(line1="Save this for later", line2="then follow for more",
                       handle_line="FOLLOW @YOURHANDLE FOR MORE"))
    deck.close()
    print(f"demo written to {out.resolve()}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Instagram carousel engine")
    ap.add_argument("--demo", action="store_true", help="render the sample deck")
    ap.add_argument("--out", default="demo_out", help="demo output directory")
    args = ap.parse_args()
    if args.demo:
        demo(args.out)
    else:
        ap.print_help()
