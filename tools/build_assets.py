"""Builds the site's images once: WebP photos/screenshots, the link-preview image and the favicon.

Run from the site folder:  python3 tools/build_assets.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

SRC = Path(__file__).resolve().parent.parent / "source"
OUT = Path(__file__).resolve().parent.parent / "assets"
FONTS = Path("/usr/share/fonts/opentype/inter")

CREAM = (237, 243, 222)
AQUA = (159, 214, 220)
MUTED = (184, 205, 211)


PHOTO_GLOW = [(0.0, (74, 147, 161)), (0.48, (30, 84, 104)), (1.0, (11, 50, 64))]  # same stops as --photo-bg in index.html


def to_webp(src: Path, dest: Path, max_width: int, keep_alpha: bool = False) -> None:
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGBA" if keep_alpha else "RGB")
        if im.width > max_width:
            im = im.resize((max_width, round(im.height * max_width / im.width)), Image.LANCZOS)
        im.save(dest, "WEBP", quality=80, method=6)


def radial_glow(size, stops, center=(0.5, 0.22), radii=(1.2, 0.85)):
    """Like CSS radial-gradient(120% 85% at 50% 22%, ...): drawn small, then scaled up."""
    w, h = 80, 100
    g = Image.new("RGB", (w, h))
    px = g.load()
    for y in range(h):
        for x in range(w):
            t = min(1.0, (((x / (w - 1) - center[0]) / radii[0]) ** 2 + ((y / (h - 1) - center[1]) / radii[1]) ** 2) ** 0.5)
            for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
                if p0 <= t <= p1:
                    k = (t - p0) / (p1 - p0)
                    px[x, y] = tuple(round(a + (b - a) * k) for a, b in zip(c0, c1))
                    break
    return g.resize(size, Image.BICUBIC)


def diagonal_gradient(size, stops):
    """stops: list of (position 0..1, rgb). Drawn small, then scaled up."""
    w, h = 120, 63
    g = Image.new("RGB", (w, h))
    px = g.load()
    for y in range(h):
        for x in range(w):
            t = (x / (w - 1) * 0.55 + y / (h - 1) * 0.45)
            for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
                if p0 <= t <= p1:
                    k = (t - p0) / (p1 - p0)
                    px[x, y] = tuple(round(a + (b - a) * k) for a, b in zip(c0, c1))
                    break
    return g.resize(size, Image.BICUBIC)


def gradient_text(text: str, font: ImageFont.FreeTypeFont, c0, c1) -> Image.Image:
    box = font.getbbox(text)
    w, h = box[2] - box[0] + 20, box[3] - box[1] + 20
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((10 - box[0], 10 - box[1]), text, font=font, fill=255)
    fill = Image.new("RGB", (w, h))
    fp = fill.load()
    for x in range(w):
        k = x / max(1, w - 1)
        col = tuple(round(a + (b - a) * k) for a, b in zip(c0, c1))
        for y in range(h):
            fp[x, y] = col
    out = Image.new("RGBA", (w, h))
    out.paste(fill, (0, 0), mask)
    return out


def build_og(dest: Path) -> None:
    W, H = 1200, 630
    og = diagonal_gradient((W, H), [(0.0, (95, 140, 156)), (0.35, (30, 84, 104)), (1.0, (4, 32, 43))]).convert("RGBA")

    # Photo panel on the right, 4:5, rounded, with a cream border: the cut-out photo on the site's teal glow.
    pw, phh = 400, 500
    with Image.open(SRC / "bangwid-profil-cutout.png") as cut:
        cut = ImageOps.fit(cut.convert("RGBA"), (pw, phh), Image.LANCZOS, centering=(0.5, 0.25))
    ph = radial_glow((pw, phh), PHOTO_GLOW).convert("RGBA")
    ph.alpha_composite(cut)
    mask = Image.new("L", (pw, phh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, phh - 1), radius=36, fill=255)
    border = Image.new("RGBA", (pw + 12, phh + 12), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle((0, 0, pw + 11, phh + 11), radius=42, fill=CREAM + (255,))
    og.alpha_composite(border, (H // 2 + 440 - 6 + 30, 65 - 6))
    og.paste(ph, (H // 2 + 470, 65), mask)

    d = ImageDraw.Draw(og)
    eyebrow = ImageFont.truetype(str(FONTS / "Inter-SemiBold.otf"), 24)
    d.text((72, 120), "JASA WEBSITE & LANDING PAGE", font=eyebrow, fill=AQUA, spacing=0)

    wm = gradient_text("BANGWID", ImageFont.truetype(str(FONTS / "InterDisplay-BlackItalic.otf"), 128), CREAM, AQUA)
    og.alpha_composite(wm, (60, 160))

    sub = ImageFont.truetype(str(FONTS / "InterDisplay-Bold.otf"), 44)
    d.text((72, 330), "Website & landing page", font=sub, fill=CREAM)
    d.text((72, 384), "untuk UMKM dan bisnis", font=sub, fill=CREAM)

    small = ImageFont.truetype(str(FONTS / "Inter-Medium.otf"), 26)
    d.text((72, 500), "bangwid.pages.dev  ·  WA 0858-8888-3091", font=small, fill=MUTED)

    og.convert("RGB").save(dest, "JPEG", quality=82, optimize=True, progressive=True)


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <circle cx="32" cy="32" r="32" fill="#EDF3DE"/>
  <text x="32" y="41" text-anchor="middle" font-family="'JetBrains Mono', ui-monospace, monospace" font-style="italic" font-weight="800" font-size="26" fill="#04202B">BW</text>
</svg>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    to_webp(SRC / "bangwid-profil-cutout.png", OUT / "bangwid-profil.webp", 900, keep_alpha=True)
    for name in ("karya-pratama", "karya-jatikarya", "karya-obdpr"):
        to_webp(SRC / f"{name}.jpg", OUT / f"{name}.webp", 1024)
    build_og(OUT / "og-bangwid.jpg")
    (OUT / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    for p in sorted(OUT.iterdir()):
        print(f"{p.name}: {p.stat().st_size} bytes")


if __name__ == "__main__":
    main()
