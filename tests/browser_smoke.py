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


def check_gallery_layout():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
            page.goto(f"{origin}/gallery.html")
            gallery_images = set(page.locator("main img[src]").evaluate_all("(images) => images.map(img => img.getAttribute('src'))"))
            for width in [320, 390, 768, 1440]:
                page.set_viewport_size({"width": width, "height": 900})
                for path in ROOT.glob("*.html"):
                    page.goto(f"{origin}/{path.name}", wait_until="load")
                    assert page.locator('.header-inner nav a[href="gallery.html"]').inner_text() == "Gallery"
                    assert page.locator(".header-inner nav a").all_text_contents() == ["Home", "About", "Music", "Performances", "Teaching", "Gallery", "Contact"]
                    assert all(not text.strip().endswith(".") for text in page.locator("main h1, main h2, main h3, main h4, main h5, main h6").all_text_contents()), path.name
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (path.name, width)
                    if path.name not in ["gallery.html", "music.html"]:
                        images = set(page.locator("main img").evaluate_all("(images) => images.map(img => img.getAttribute('src'))"))
                        assert not images.intersection(gallery_images), path.name
                    else:
                        assert page.locator('.header-inner nav a[aria-current="page"]').inner_text() == ("Gallery" if path.name == "gallery.html" else "Music")
                    if path.name == "music.html":
                        assert page.locator(".music-stage > img").count() == 1
                        assert page.locator(".music-picture-link h2").inner_text() == "Live performances"
                        assert page.locator(".music-picture-link img").count() == 1
                        assert page.locator("main h1").inner_text() == "Music"
                        assert page.locator(".music-note").count() == 0
                        assert page.locator("main [data-player-open]").count() == 1
            page.goto(f"{origin}/performances.html")
            assert page.locator(".performance-gallery-preview").count() == 0
            assert page.locator(".booking-details, .performances-stage").count() == 0
            assert page.locator('main a[href="contact.html?type=performance"]').count() == 1
            assert page.locator(".performance-wall .performance-poster").count() == 8
            assert page.locator("main > section").count() == 2
            assert page.locator("main h1").get_attribute("class") == "sr-only"
            assert page.locator(".performance-enquiry").evaluate("(el) => getComputedStyle(el).paddingBottom") == "0px"
            assert page.locator(".performance-enquiry + .concert-section").evaluate("(el) => getComputedStyle(el).paddingTop") == "0px"
            button_box = page.locator(".performance-enquiry .button").bounding_box()
            title_box = page.locator(".concert-section-heading h2").bounding_box()
            assert 0 <= title_box["y"] - button_box["y"] - button_box["height"] <= 8
            page.locator('.header-inner nav a[href="gallery.html"]').click()
            page.wait_for_url("**/gallery.html")
            assert page.locator('.header-inner nav a[aria-current="page"]').inner_text() == "Gallery"
            page.goto(f"{origin}/contact.html")
            assert "anindita-blue-stage" not in page.locator(".contact-atmosphere").evaluate("(el) => getComputedStyle(el).backgroundImage")
            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(f"{origin}/gallery.html", wait_until="load")
            last_two = page.locator(".gallery figure").all()[-2:]
            for figure in last_two:
                figure.scroll_into_view_if_needed()
            page.wait_for_function("Array.from(document.querySelectorAll('.gallery img')).every(img => img.complete && img.naturalWidth > 0)")
            boxes = [figure.bounding_box() for figure in last_two]
            assert abs(boxes[0]["y"] - boxes[1]["y"]) < 1
            assert boxes[1]["x"] > boxes[0]["x"]
            assert abs(boxes[0]["width"] - boxes[1]["width"]) < 1
            featured = page.locator(".gallery .gallery-featured").first.bounding_box()
            assert abs(featured["width"] - page.locator(".gallery").bounding_box()["width"]) < 1
            assert page.locator(".gallery figcaption, .gallery .photo-number").count() == 0
            assert page.locator(".gallery-stage .eyebrow").count() == 0
            assert page.locator(".gallery-stage h1").inner_text() == "On Stage"
            assert page.locator(".gallery-stage h1").is_visible()
            photo = page.locator(".gallery-photo").first
            photo.focus()
            page.keyboard.press("Enter")
            viewer = page.locator("#gallery-viewer")
            assert viewer.evaluate("(el) => el.open")
            assert viewer.locator("[data-photo-count]").inner_text() == "Photo 1 of 8"
            viewer.locator("[data-photo-next]").click()
            assert viewer.locator("[data-photo-count]").inner_text() == "Photo 2 of 8"
            viewer.locator("[data-photo-prev]").click()
            assert viewer.locator("[data-photo-count]").inner_text() == "Photo 1 of 8"
            page.keyboard.press("ArrowLeft")
            assert viewer.locator("[data-photo-count]").inner_text() == "Photo 8 of 8"
            page.keyboard.press("ArrowRight")
            assert viewer.locator("[data-photo-count]").inner_text() == "Photo 1 of 8"
            assert viewer.locator("img").get_attribute("alt") == photo.locator("img").get_attribute("alt")
            page.keyboard.press("Escape")
            assert not viewer.evaluate("(el) => el.open")
            assert photo.evaluate("(el) => el === document.activeElement")
            page.set_viewport_size({"width": 390, "height": 900})
            photo.click()
            assert viewer.evaluate("(el) => el.open")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            viewer.locator("[data-photo-close]").click()
            assert not viewer.evaluate("(el) => el.open")
            page.locator('.header-inner nav a[href="index.html"]').click()
            page.wait_for_url("**/index.html")
            page.locator('.header-inner nav a[href="gallery.html"]').click()
            page.wait_for_url("**/gallery.html")
            page.locator(".gallery-photo").last.click()
            assert page.locator("#gallery-viewer").evaluate("(el) => el.open")
            assert page.locator("[data-photo-count]").inner_text() == "Photo 8 of 8"
            browser.close()
            print("PASS: editorial gallery; lightbox/keyboard/mobile/navigation; ten pages at four widths; Music/Performances content.")
    finally:
        server.shutdown()
        server.server_close()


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
