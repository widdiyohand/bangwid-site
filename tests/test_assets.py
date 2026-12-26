from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"
WEBP = ["bangwid-profil.webp", "karya-pratama.webp", "karya-jatikarya.webp", "karya-obdpr.webp"]


def test_webp_images_exist_and_are_small():
    for name in WEBP:
        path = ASSETS / name
        assert path.exists(), name
        assert path.stat().st_size < 150 * 1024, f"{name} is {path.stat().st_size} bytes"
        with Image.open(path) as im:
            assert im.format == "WEBP", name
            if name == "bangwid-profil.webp":
                assert im.width <= 900
            else:
                assert im.width == 1024, f"{name} width {im.width}"


def test_og_image_for_whatsapp():
    path = ASSETS / "og-bangwid.jpg"
    assert path.exists()
    assert path.stat().st_size < 300 * 1024
    with Image.open(path) as im:
        assert im.size == (1200, 630)
        assert im.mode == "RGB"
        assert im.format == "JPEG"


def test_favicon_svg():
    path = ASSETS / "favicon.svg"
    assert path.exists()
    root = ET.parse(path).getroot()
    assert root.tag.endswith("svg")
    assert root.get("viewBox")
    assert "BW" in "".join(root.itertext())


def mean_rgb(im, box):
    from PIL import ImageStat
    return ImageStat.Stat(im.convert("RGB").crop(box)).mean


def test_profile_photo_has_no_background():
    with Image.open(ASSETS / "bangwid-profil.webp") as im:
        assert im.mode == "RGBA"
        alpha = im.getchannel("A")
        assert alpha.getpixel((10, 10)) == 0 and alpha.getpixel((im.width - 10, 10)) == 0
        assert alpha.getpixel((im.width // 2, im.height // 3)) == 255


def test_og_photo_panel_is_not_blue():
    with Image.open(ASSETS / "og-bangwid.jpg") as im:
        r, g, b = mean_rgb(im, (810, 90, 860, 140))
    assert b - g < 40, (r, g, b)
