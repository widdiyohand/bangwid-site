import re

WA_PREFIX = "https://wa.me/6285888883091?text="


def meta(soup, **attrs):
    tag = soup.find("meta", attrs=attrs)
    assert tag is not None, attrs
    return tag.get("content")


def test_head_meta(soup):
    assert soup.html.get("lang") == "id"
    assert soup.title.string.strip() == "Bangwid · Jasa Website & Landing Page untuk UMKM"
    assert soup.find("meta", attrs={"name": "description"})["content"].strip()
    assert "width=device-width" in soup.find("meta", attrs={"name": "viewport"})["content"]
    assert meta(soup, property="og:title")
    assert meta(soup, property="og:description")
    assert meta(soup, property="og:type") == "website"
    assert meta(soup, property="og:url") == "https://bangwid.pages.dev/"
    assert meta(soup, property="og:image") == "https://bangwid.pages.dev/assets/og-bangwid.jpg"
    assert soup.find("link", rel="canonical")["href"] == "https://bangwid.pages.dev/"
    icon = soup.find("link", rel="icon")
    assert icon is not None and icon["href"] == "assets/favicon.svg"


def test_single_h1_has_wordmark_and_visible_keywords(soup):
    h1s = soup.find_all("h1")
    assert len(h1s) == 1
    assert h1s[0].select_one(".wm").get_text(strip=True) == "BANGWID"
    text = h1s[0].get_text(" ", strip=True)
    assert "Jasa website & landing page" in text and "UMKM" in text
    assert not h1s[0].select(".sr-only"), "keywords must be visible, not hidden"


def test_whatsapp_links(soup):
    links = soup.select('a[href*="wa.me"]')
    assert len(links) >= 3
    for a in links:
        assert a["href"].startswith(WA_PREFIX), a["href"]
        assert len(a["href"]) > len(WA_PREFIX)


def test_hero_bento_tiles(soup):
    top = soup.find(id="top")
    text = top.get_text(" ", strip=True)
    assert "Halo, saya Bangwid" in text
    assert "Widiyo Handono, S.Kom, A.Pr.Par." in text
    price_tiles = [a for a in top.find_all("a", href="#layanan") if "Rp750.000" in a.get_text()]
    assert price_tiles, "price tile linking to #layanan with Rp750.000"
    karya_tiles = [a for a in top.find_all("a", href="#portofolio") if "karya sudah online" in a.get_text()]
    assert karya_tiles and re.search(r"\b3\b", karya_tiles[0].get_text())
    assert "Bisa dibantu" in text


def test_footer_contacts(soup):
    footer = soup.find(id="kontak")
    text = footer.get_text(" ", strip=True)
    for item in ["widdiyohand91@gmail.com", "yohandilia_creator", "Widdi Yohand Handono", "widdiyohand91", "0858-8888-3091"]:
        assert item in text, item
    hrefs = [a["href"] for a in footer.find_all("a", href=True)]
    assert "https://instagram.com/yohandilia_creator" in hrefs
    assert "https://www.tiktok.com/@yohandilia_creator" in hrefs
    assert "mailto:widdiyohand91@gmail.com" in hrefs


def test_images_have_alt(soup):
    for img in soup.find_all("img"):
        assert img.has_attr("alt"), img
        if img["alt"] == "":
            assert img.find_parent("button", attrs={"data-thumb": True}) is not None, img


FAQ_QUESTIONS = [
    "Berapa lama website selesai?",
    "Apa saja yang perlu saya siapkan?",
    "Apakah sudah termasuk domain dan hosting?",
    "Berapa kali boleh revisi?",
    "Bagaimana sistem pembayarannya?",
    "Kalau nanti mau ganti isi atau harga?",
    "Apakah website saya bisa ditemukan di Google?",
    "Bagaimana cara mulai?",
]


def test_package_prices(soup):
    sec = soup.find(id="layanan")
    assert sec is not None
    struck = [s.get_text(" ", strip=True) for s in sec.find_all("s")]
    assert any("Rp1.500.000" in s for s in struck)
    assert any("Rp3.500.000" in s for s in struck)
    text = sec.get_text(" ", strip=True)
    for value in ["Rp750.000", "Rp2.500.000", "Rp5.000.000", "Hemat 50%", "Hemat Rp1 juta", "Rp300.000 per fitur"]:
        assert value in text, value


def test_whatsapp_links_with_packages(soup):
    assert len(soup.select('a[href*="wa.me"]')) >= 6
    assert len(soup.find(id="layanan").select('a[href*="wa.me"]')) == 3


def test_faq_has_eight_exact_questions(soup):
    questions = [h.get_text(strip=True) for h in soup.find(id="faq").find_all("h3")]
    assert questions == FAQ_QUESTIONS


def test_no_testimonial_section(soup):
    assert soup.find(id="testimoni") is None
    assert "Kata klien" not in soup.body.get_text(" ")


def test_no_visible_placeholders(soup):
    assert "[" not in soup.body.get_text(" ")


def test_four_steps(soup):
    items = soup.find(id="cara-kerja").find_all("li")
    assert [li.find("h3").get_text(strip=True) for li in items] == ["Ngobrol dulu", "Susun isi & desain", "Cek & revisi", "Online"]


def test_footer_copyright_is_short(soup):
    assert soup.select_one("footer .copy").get_text(strip=True) == "© 2026 Bangwid"


def test_profile_alt_text_has_no_blue_background(soup):
    alts = [img["alt"] for img in soup.select('img[src="assets/bangwid-profil.webp"]')]
    assert len(alts) == 2
    assert not any("latar biru" in a for a in alts), alts
