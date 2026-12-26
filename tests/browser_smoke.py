"""Run with Python and Playwright installed: python tests\\browser_smoke.py."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            pass


def run():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context()
            context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for width in [320, 390, 768, 1440]:
                page.set_viewport_size({"width": width, "height": 900})
                for path in ROOT.glob("*.html"):
                    page.goto(f"{origin}/{path.name}", wait_until="domcontentloaded")
                    assert page.locator("main h1").count() == 1, path.name
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (path.name, width)
                    for href in page.locator('a[href]').evaluate_all("(links) => links.map(a => a.getAttribute('href'))"):
                        if href and not href.startswith(("#", "http", "mailto:", "/")):
                            assert (ROOT / href.split("?")[0].split("#")[0]).is_file(), (path.name, href)
            page.goto(f"{origin}/contact.html?type=lesson&course=bollywood")
            assert page.locator(".music-dock").evaluate("(el) => getComputedStyle(el).position") == "static"
            assert page.locator("#course-select").input_value() == "bollywood"
            assert page.locator('[data-enquiry-fields="lesson"]').is_visible()
            assert not page.locator('[data-enquiry-fields="performance"]').is_visible()
            sent = []
            response = {"status": 502, "body": {"error": "Provider failure"}}

            def api(route):
                sent.append(json.loads(route.request.post_data))
                route.fulfill(status=response["status"], content_type="application/json", body=json.dumps(response["body"]))

            page.route("**/api/contact", api)
            page.locator('[name="name"]').fill("Browser Test")
            page.locator('[name="email"]').fill("browser@example.com")
            page.locator('[name="message"]').fill("Lesson enquiry")
            page.locator("#send-enquiry").click()
            page.wait_for_function("document.querySelector('#enquiry-status').textContent.includes('could not be sent')")
            assert page.locator('[name="message"]').input_value() == "Lesson enquiry"
            assert "lesson@aninditamusic.com" in page.locator("#enquiry-status").inner_text()
            assert page.locator("#enquiry-email").get_attribute("href") == "mailto:lesson@aninditamusic.com"
            assert sent[-1]["course"] == "bollywood"
            assert "venue" not in sent[-1]
            response.update(status=503, body={"error": "Not configured"})
            page.locator("#send-enquiry").click()
            page.wait_for_function("document.querySelector('#enquiry-status').textContent.includes('not configured yet')")
            assert page.locator('[name="message"]').input_value() == "Lesson enquiry"
            response.update(status=200, body={"ok": True})
            page.locator("#send-enquiry").click()
            page.wait_for_function("document.querySelector('#enquiry-status').textContent.includes('has been sent')")
            assert page.locator('[name="message"]').input_value() == ""
            for kind in ["performance", "other"]:
                page.locator("#enquiry-type").select_option(kind)
                page.locator('[name="name"]').fill("Browser Test")
                page.locator('[name="email"]').fill("browser@example.com")
                page.locator('[name="message"]').fill(f"{kind} enquiry")
                page.locator("#send-enquiry").click()
                page.wait_for_function("document.querySelector('#enquiry-status').textContent.includes('has been sent')")
                assert sent[-1]["type"] == kind
                assert "course" not in sent[-1]
                if kind == "other":
                    assert "venue" not in sent[-1]
            page.goto(f"{origin}/teaching.html")
            assert page.locator('.header-inner nav a[aria-current="page"]').inner_text() == "Teaching"
            page.locator("#player-toggle").click()
            page.evaluate("document.querySelector('#spotify-player').dataset.test = 'preserved'")
            page.locator('.header-inner nav a[href="biography.html"]').click()
            page.wait_for_url("**/biography.html")
            assert page.locator("#spotify-player").get_attribute("data-test") == "preserved"
            page.locator("#music-source").select_option("youtube")
            assert page.locator("#youtube-player").get_attribute("src")
            assert not page.locator("#spotify-player").get_attribute("src")
            page.locator("#player-close").click()
            assert not page.locator("#youtube-player").get_attribute("src")
            page.goto(f"{origin}/contact.html?type=lesson&course=hybrid")
            assert page.locator("#course-select").input_value() == "bengali"
            assert not errors, errors
            no_js = browser.new_context(java_script_enabled=False)
            no_js.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
            plain = no_js.new_page()
            plain.goto(f"{origin}/contact.html")
            assert plain.locator("#enquiry-form").is_visible()
            assert plain.locator('[name="message"]').is_visible()
            assert plain.locator("#enquiry-form").get_attribute("action") == "/api/contact"
            browser.close()
            print("PASS: 10 pages at 4 widths; local links; conditional forms; mocked email success/failure; legacy course links; navigation/player; no-JavaScript fallback.")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
