import pytest

SLIDE = "[data-slide]"


def active(page) -> int:
    return page.eval_on_selector_all(SLIDE, "els => els.findIndex(e => e.getAttribute('aria-hidden') === 'false')")


def wait_active(page, i: int):
    page.wait_for_function(
        "i => document.querySelectorAll('[data-slide]')[i].getAttribute('aria-hidden') === 'false'", arg=i, timeout=3000
    )


def release_pointer_and_focus(page):
    page.mouse.move(0, 0)
    page.evaluate("document.activeElement && document.activeElement.blur()")


def test_starts_on_first_slide(browser_page):
    page = browser_page
    hidden = page.eval_on_selector_all(SLIDE, "els => els.map(e => e.getAttribute('aria-hidden'))")
    assert hidden == ["false", "true", "true"]
    assert page.get_attribute('button[data-thumb="0"]', "aria-current") == "true"


def test_next_prev_wrap(browser_page):
    page = browser_page
    page.click("[data-next]")
    wait_active(page, 1)
    page.click("[data-prev]")
    page.click("[data-prev]")
    wait_active(page, 2)


def test_thumbnail_jumps(browser_page):
    page = browser_page
    page.click('button[data-thumb="2"]')
    wait_active(page, 2)
    assert "OB-DPR" in page.text_content("[data-status]")
    assert page.get_attribute('button[data-thumb="2"]', "aria-current") == "true"


def test_hidden_slide_links_not_tabbable(browser_page):
    tabindexes = browser_page.eval_on_selector_all(
        SLIDE, "els => els.map(e => [...e.querySelectorAll('a')].map(a => a.getAttribute('tabindex')))"
    )
    assert all(t != "-1" for t in tabindexes[0])
    assert all(t == "-1" for t in tabindexes[1] + tabindexes[2])


def test_manual_scroll_updates_active(browser_page):
    page = browser_page
    page.evaluate("() => { const t = document.querySelector('[data-track]'); t.scrollLeft = t.clientWidth * 2; }")
    wait_active(page, 2)
    assert page.get_attribute('button[data-thumb="2"]', "aria-current") == "true"


@pytest.mark.parametrize("browser_page", [{"clock": True}], indirect=True)
def test_autoplay_advances_after_6s(browser_page):
    page = browser_page
    assert active(page) == 0
    page.clock.fast_forward(6100)
    wait_active(page, 1)


@pytest.mark.parametrize("browser_page", [{"clock": True, "reduced_motion": "reduce"}], indirect=True)
def test_reduced_motion_no_autoplay(browser_page):
    page = browser_page
    page.clock.fast_forward(13000)
    assert active(page) == 0
    assert page.text_content("[data-toggle]").strip() == "Putar otomatis"


@pytest.mark.parametrize("browser_page", [{"clock": True}], indirect=True)
def test_toggle_pauses(browser_page):
    page = browser_page
    assert page.text_content("[data-toggle]").strip() == "Jeda"
    page.click("[data-toggle]")
    assert page.text_content("[data-toggle]").strip() == "Putar otomatis"
    release_pointer_and_focus(page)
    page.clock.fast_forward(13000)
    assert active(page) == 0


@pytest.mark.parametrize("browser_page", [{"js": False}], indirect=True)
def test_works_without_js(browser_page):
    page = browser_page
    titles = page.eval_on_selector_all("[data-slide] h3", "els => els.map(e => e.textContent.trim())")
    assert titles == ["CV. Pratama Grouting", "Jati Karya Konstruksi", "OB-DPR"]
    assert page.evaluate("() => { const t = document.querySelector('[data-track]'); return t.scrollWidth > t.clientWidth; }")
    assert not page.is_visible("[data-next]")
    assert page.is_visible('[data-slide] a[href="https://pratama-grouting.pages.dev/"]')


def test_touch_swipe_pauses_autoplay(_browser):
    from conftest import INDEX
    ctx = _browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    page = ctx.new_page()
    page.route(lambda url: not url.startswith("file:"), lambda route: route.abort())
    page.clock.install()
    page.goto(INDEX.as_uri())
    try:
        page.evaluate("window.scrollTo({top: document.querySelector('[data-track]').getBoundingClientRect().top + scrollY - 100, behavior: 'instant'})")
        page.clock.fast_forward(5000)
        box = page.locator("[data-track]").bounding_box()
        cdp = ctx.new_cdp_session(page)
        x0, y = box["x"] + 300, box["y"] + 150
        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y}]})
        for s in range(1, 16):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 - 260 * s / 15, "y": y}]})
            page.wait_for_timeout(16)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        wait_active(page, 1)
        page.wait_for_timeout(600)
        page.clock.fast_forward(7000)
        assert active(page) == 1
        assert page.text_content("[data-toggle]").strip() == "Putar otomatis"
    finally:
        ctx.close()


@pytest.mark.parametrize("browser_page", [{"clock": True}], indirect=True)
def test_toggle_resumes_rotation_after_mouse_click(browser_page):
    page = browser_page
    page.click("[data-toggle]")
    page.click("[data-toggle]")
    assert page.text_content("[data-toggle]").strip() == "Jeda"
    page.mouse.move(0, 0)  # pointer leaves; Chrome keeps focus on the clicked button
    page.clock.fast_forward(6500)
    assert active(page) == 1


def test_live_region_announces_while_focus_pauses_rotation(browser_page):
    page = browser_page
    page.focus("[data-next]")
    page.keyboard.press("Enter")
    wait_active(page, 1)
    assert page.get_attribute("[data-status]", "aria-live") == "polite"
