from pathlib import Path

import pytest

SITE = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("browser_page", [{"width": 360}, {"width": 390}], indirect=True)
def test_no_horizontal_scroll_on_phone(browser_page):
    width = browser_page.viewport_size["width"]
    assert browser_page.evaluate("document.documentElement.scrollWidth") <= width


@pytest.mark.parametrize("browser_page", [{"width": 390}], indirect=True)
def test_hero_tiles_stack_on_phone(browser_page):
    main_bottom = browser_page.evaluate("document.querySelector('.tile-main').getBoundingClientRect().bottom")
    photo_top = browser_page.evaluate("document.querySelector('.tile-photo').getBoundingClientRect().top")
    assert photo_top >= main_bottom - 1


@pytest.mark.parametrize("browser_page", [{"width": 390}], indirect=True)
def test_tap_targets(browser_page):
    small = browser_page.evaluate(
        """() => [...document.querySelectorAll('a[href*="wa.me"], button')]
              .filter(el => el.offsetParent !== null)
              .map(el => [el.textContent.trim().slice(0, 40) || el.getAttribute('aria-label'), el.getBoundingClientRect().height])
              .filter(([, h]) => h < 44)"""
    )
    assert small == []


def test_page_weight():
    total = (SITE / "index.html").stat().st_size + sum(p.stat().st_size for p in (SITE / "assets").iterdir())
    assert total < 700 * 1024, total


def test_images_keep_design_aspect(browser_page):
    ratios = browser_page.evaluate(
        """() => {
            const r = el => { const b = el.getBoundingClientRect(); return b.width / b.height; };
            return { shot: r(document.querySelector('.browser img')), about: r(document.querySelector('.about img')) };
        }"""
    )
    assert 1.55 <= ratios["shot"] <= 1.65, ratios
    assert 0.78 <= ratios["about"] <= 0.82, ratios


def _luminance(rgb: str) -> float:
    import re
    r, g, b = [int(v) / 255 for v in re.findall(r"\d+", rgb)[:3]]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = sorted([_luminance(a), _luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_focus_ring_visible_on_featured_card(browser_page):
    page = browser_page
    page.focus("#layanan .card-featured .btn")
    info = page.evaluate(
        """() => { const el = document.querySelector('#layanan .card-featured .btn');
                   return { visible: el.matches(':focus-visible'), style: getComputedStyle(el).outlineStyle,
                            outline: getComputedStyle(el).outlineColor,
                            bg: getComputedStyle(el.closest('.card-featured')).backgroundColor }; }"""
    )
    assert info["visible"] and info["style"] != "none"
    assert contrast(info["outline"], info["bg"]) >= 3


@pytest.mark.parametrize("browser_page", [{"width": 390, "reduced_motion": "reduce"}, {"width": 1280, "reduced_motion": "reduce"}], indirect=True)
def test_anchor_jump_clears_sticky_header(browser_page):
    page = browser_page
    for sec in ["layanan", "portofolio", "cara-kerja", "tentang", "faq"]:
        page.evaluate("s => { location.hash = s; }", sec)
        page.wait_for_timeout(150)
        gap = page.evaluate(
            """s => { const hd = document.querySelector('.site-header').getBoundingClientRect();
                      const first = document.getElementById(s).querySelector('.eyebrow, h2');
                      return first.getBoundingClientRect().top - hd.bottom; }""",
            sec,
        )
        assert gap >= 8, f"#{sec} heading sits {gap}px from the header"


def test_photo_backgrounds_match_site_colours(browser_page):
    import io
    from PIL import Image, ImageStat
    page = browser_page
    for sel in [".tile-photo", ".about img"]:
        el = page.locator(sel).first
        el.evaluate("e => e.scrollIntoView({block: 'center'})")
        page.wait_for_timeout(100)
        im = Image.open(io.BytesIO(el.screenshot())).convert("RGB")
        box = (int(im.width * 0.08), int(im.height * 0.06), int(im.width * 0.18), int(im.height * 0.14))
        r, g, b = ImageStat.Stat(im.crop(box)).mean
        assert b - g < 40, f"{sel} corner is blue: {(r, g, b)}"


@pytest.mark.parametrize("browser_page", [{"width": 390}, {"width": 900}, {"width": 1280}], indirect=True)
def test_hero_photo_head_is_not_cut_off(browser_page):
    import io
    from PIL import Image, ImageStat
    page = browser_page
    tile = page.locator(".tile-photo")
    tile.evaluate("e => e.scrollIntoView({block: 'center'})")
    page.wait_for_timeout(100)
    im = Image.open(io.BytesIO(tile.screenshot())).convert("L")
    band = im.crop((int(im.width * 0.3), 3, int(im.width * 0.7), 10))
    darkest = ImageStat.Stat(band).extrema[0][0]
    assert darkest > 45, f"hair or suit touches the top edge of the photo tile (darkest {darkest})"
