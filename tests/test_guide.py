import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
GUIDE = (SITE / "CARA-ONLINE.md").read_text(encoding="utf-8")
HTML = (SITE / "index.html").read_text(encoding="utf-8")


def section(heading_pattern: str) -> str:
    m = re.search(r"^## [^\n]*" + heading_pattern + r"[^\n]*\n(.*?)(?=^## |\Z)", GUIDE, re.M | re.S | re.I)
    assert m, f"no section matching {heading_pattern!r}"
    return m.group(1)


def test_guide_place_counts_match_the_page():
    claims = re.findall(r"`([^`]+)` \(ada (\d+) tempat\)", GUIDE)
    texts = [t for t, _ in claims]
    for needed in ["Rp750.000", "750000", "2500000", "5000000", "6285888883091", "0858-8888-3091", "https://bangwid.pages.dev"]:
        assert needed in texts, f"guide does not say where {needed} appears"
    for text, n in claims:
        assert HTML.count(text) == int(n), f"{text}: guide says {n}, page has {HTML.count(text)}"


def test_guide_explains_a_different_pages_dev_address():
    body = section("bukan bangwid.pages.dev")
    assert "https://bangwid.pages.dev" in body and "robots.txt" in body and "sitemap.xml" in body


def test_guide_explains_google_search_console():
    body = section("Search Console")
    for needed in ["URL prefix", "HTML tag", "sitemap.xml", "Request indexing"]:
        assert needed in body, needed


def test_guide_explains_moving_to_own_domain_later():
    body = section("punya domain sendiri")
    assert "https://bangwid.pages.dev" in body and "Custom domains" in body


def test_guide_connects_cloudflare_to_github():
    body = section("Cloudflare ke GitHub")
    for needed in ["Import an existing Git repository", "bangwid-site", "`bangwid`", "Build output directory", "main", "sudah tersambung", "workers.dev"]:
        assert needed in body, needed


def test_guide_explains_that_saved_changes_go_online():
    body = section("menyimpan perubahan")
    assert "Commit changes" in body and "Deployments" in body
    assert "zip" not in GUIDE.lower()
