"""Responsive functional smoke test in standard Chromium (no external services)."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1] / "index.html").as_uri()
with sync_playwright() as pw:
    opts = {"args": ["--no-sandbox", "--disable-dev-shm-usage"]}
    if os.getenv("CHROMIUM_PATH"): opts["executable_path"] = os.environ["CHROMIUM_PATH"]
    browser = pw.chromium.launch(**opts)
    for width in [320, 390, 768, 1024, 1440, 1920, 2560, 3840]:
        p = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
        p.route("https://fonts.googleapis.com/**", lambda route: route.abort())
        p.route("https://fonts.gstatic.com/**", lambda route: route.abort())
        errors = []
        p.on("pageerror", lambda exc: errors.append(str(exc)))
        p.goto(url, wait_until="domcontentloaded")
        p.locator(".jubilee-top").wait_for()
        p.wait_for_function("document.querySelector('.hero-logo').complete && document.querySelector('.hero-logo').naturalWidth===512")
        assert p.locator(".report-stat").count() == 4, width
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        assert p.locator(".press-entry").count() == 35, width
        assert p.locator("a[href='#rendezvenyek-2026']").is_visible(), width
        p.locator("a[href='#rendezvenyek-2026']").click()
        assert p.evaluate("location.hash") == "#rendezvenyek-2026", width
        p.locator(".year-details").first.locator("summary").click()
        assert p.locator(".year-details").first.get_attribute("open") is not None, width
        assert p.locator(".year-details").first.locator("li").count() > 0, width
        p.locator(".year-details").first.locator("summary").click()
        assert p.locator(".year-details").first.get_attribute("open") is None, width
        p.evaluate("window.scrollTo(0,0)")
        p.wait_for_function("scrollY < 2")
        support = p.locator("a.school-support")
        assert support.count() == 1 and support.is_visible(), width
        assert support.get_attribute("href") == "https://www.magyariskola.at/donate", width
        assert support.get_attribute("rel") == "noreferrer", width
        rect = support.bounding_box()
        assert rect["height"] >= 44 and rect["x"] >= 0 and rect["x"] + rect["width"] <= width, width
        assert rect["y"] >= 0 and rect["y"] + rect["height"] <= 900, width
        launcher=p.locator("#orbitaLauncher")
        assert launcher.is_visible() and launcher.get_attribute("href")=="https://orbita.magyariskola.at/", width
        lr=launcher.bounding_box()
        assert lr["height"]>=44 and lr["x"]>=0 and lr["x"]+lr["width"]<=width, width
        assert lr["y"]>=0 and lr["y"]+lr["height"]<=900, width
        assert lr["x"]+lr["width"]<=rect["x"]+1, width
        assert launcher.evaluate("el=>el.closest('.mast26') !== null")
        assert support.evaluate("el=>el.closest('.mast26') !== null")
        assert p.locator("#orbitaIntro").is_hidden(), width
        launcher.click()
        modal=p.locator("#orbitaIntro")
        assert modal.is_visible() and p.locator("#orbitaAppLink").get_attribute("href")=="https://orbita.magyariskola.at/", width
        mr=modal.bounding_box()
        assert mr["x"]>=0 and mr["x"]+mr["width"]<=width and mr["y"]>=0 and mr["y"]+mr["height"]<=900, width
        if width == 390:
            p.screenshot(path="/tmp/bmi-orbita-modal-390.png")
        assert p.locator("#orbitaIntroClose").evaluate("(el) => document.activeElement===el"), width
        p.keyboard.press("Escape")
        assert modal.is_hidden() and launcher.evaluate("(el) => document.activeElement===el"), width
        launcher.click()
        p.route("https://orbita.magyariskola.at/",lambda route:route.fulfill(status=200,body="Verified ORBITA destination"))
        p.locator("#orbitaAppLink").click()
        assert p.url=="https://orbita.magyariskola.at/", width
        p.go_back(wait_until="domcontentloaded")
        support.focus()
        assert support.evaluate("(el) => document.activeElement === el"), width
        # Intercept the authorized destination in the test: navigation, not a payment.
        p.route("https://www.magyariskola.at/donate", lambda route: route.fulfill(status=200, body="Official support destination"))
        support.click()
        assert p.url == "https://www.magyariskola.at/donate", width
        p.go_back(wait_until="domcontentloaded")
        assert not errors, (width, errors)
        if width in (390,1440):
            p.evaluate("window.scrollTo(0,0)")
            p.screenshot(path=f"/tmp/bmi-report-{width}.png")
        p.close()
        print(f"{width}px: responsive navigation, logo, disclosure, no JS exception or document overflow")
    browser.close()
