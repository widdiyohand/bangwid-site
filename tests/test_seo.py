import json
import xml.etree.ElementTree as ET
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
BASE = "https://bangwid.pages.dev/"


def test_robots_txt_allows_the_site_and_names_the_sitemap():
    text = (SITE / "robots.txt").read_text(encoding="utf-8")
    lines = [l.strip() for l in text.splitlines()]
    assert "User-agent: *" in lines
    assert "Disallow: /" not in lines
    assert f"Sitemap: {BASE}sitemap.xml" in lines
    for private in ["/source/", "/tests/", "/tools/"]:
        assert f"Disallow: {private}" in lines


def test_sitemap_lists_the_home_page():
    root = ET.parse(SITE / "sitemap.xml").getroot()
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [e.text for e in root.findall("s:url/s:loc", ns)]
    assert locs == [BASE]
    assert root.find("s:url/s:lastmod", ns).text == "2026-12-26"


def _graph(soup):
    tag = soup.find("script", type="application/ld+json")
    assert tag, "no structured data"
    data = json.loads(tag.string)
    assert data["@context"] == "https://schema.org"
    return {node["@type"]: node for node in data["@graph"]}


def test_structured_data_describes_the_business(soup):
    g = _graph(soup)
    org = g["Organization"]
    assert org["name"] == "Bangwid" and org["url"] == BASE
    assert org["telephone"] == "+6285888883091"
    assert org["areaServed"] == {"@type": "Country", "name": "Indonesia"}
    page_links = {a["href"] for a in soup.find_all("a", href=True)}
    assert org["sameAs"] and set(org["sameAs"]) <= page_links
    prices = {o["name"]: o for o in org["makesOffer"]}
    assert prices["Landing page"]["price"] == "750000" and prices["Landing page"]["priceCurrency"] == "IDR"
    assert prices["Website company profile"]["price"] == "2500000"
    assert prices["Website custom"]["priceSpecification"]["minPrice"] == "5000000"
    person = g["Person"]
    assert person["name"] == "Widiyo Handono" and "Widdi Yohand" in person["alternateName"]
    assert g["WebSite"]["url"] == BASE and g["WebSite"]["inLanguage"] == "id"


def test_web_fonts_do_not_block_first_paint(soup):
    link = soup.find("link", href=lambda h: h and "fonts.googleapis.com/css2" in h)
    assert link.get("media") == "print" and "this.media='all'" in link.get("onload", "")
    assert "fonts.googleapis.com/css2" in str(soup.find("noscript"))
