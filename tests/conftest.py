from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parent.parent
INDEX = SITE / "index.html"


@pytest.fixture
def soup() -> BeautifulSoup:
    return BeautifulSoup(INDEX.read_text(encoding="utf-8"), "html.parser")


@pytest.fixture(scope="session")
def _browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--disable-background-networking", "--disable-component-update", "--no-first-run", "--disable-sync"])
        yield browser
        browser.close()


@pytest.fixture
def browser_page(request, _browser):
    """Opens index.html. Options via indirect param dict:
    width (1280), reduced_motion ("no-preference"), js (True), clock (False: install a fake clock before load).
    External requests (web fonts) are blocked so tests run offline."""
    opts = {"width": 1280, "reduced_motion": "no-preference", "js": True, "clock": False}
    opts.update(getattr(request, "param", {}) or {})
    ctx = _browser.new_context(
        viewport={"width": opts["width"], "height": 900},
        reduced_motion=opts["reduced_motion"],
        java_script_enabled=opts["js"],
    )
    page = ctx.new_page()
    page.route(lambda url: not url.startswith("file:"), lambda route: route.abort())
    if opts["clock"]:
        page.clock.install()
    page.goto(INDEX.as_uri())
    yield page
    ctx.close()
