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
                    assert page.locator(".header-inner .brand").evaluate("(el) => el.firstChild.textContent") == "Anindita Das", path.name
                    assert page.locator(".header-inner .brand > span").inner_text() == "VOCALIST & PERFORMER", path.name
                    assert page.locator(".header-inner nav a").all_text_contents() == ["Home", "About", "Music", "Performances", "Gallery", "Teaching", "Contact"], path.name
                    if path.name == "gallery.html":
                        assert page.locator('.header-inner nav a[aria-current="page"]').inner_text() == "Gallery"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (path.name, width)
                    assert "One voice" not in page.locator("body").inner_text(), path.name
                    assert "30–45" not in page.locator("body").inner_text(), path.name
                    if path.name == "teaching.html":
                        for outline in page.locator(".course-outline").all():
                            outline.locator("summary").click()
                            assert outline.locator("li").first.is_visible()
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), ("expanded outlines", width)
                    if path.name.startswith("curriculum-"):
                        href = page.locator(".lesson-outline .concert-link").get_attribute("href")
                        target = href.split("#")[1] if "#" in href else None
                        page.locator(".lesson-outline .concert-link").click()
                        page.wait_for_url(f"**/teaching.html#{target}" if target else "**/teaching.html")
                        if target:
                            assert page.locator(f"#{target} .course-outline summary").is_visible()
                        assert page.locator('.header-inner nav a[aria-current="page"]').inner_text() == "Teaching"
                    for href in page.locator('a[href]').evaluate_all("(links) => links.map(a => a.getAttribute('href'))"):
                        if href and not href.startswith(("#", "http", "mailto:", "/")):
                            assert (ROOT / href.split("?")[0].split("#")[0]).is_file(), (path.name, href)
            page.goto(f"{origin}/index.html")
            assert page.locator(".home-artist-story").count() == 0
            assert page.locator(".home-about p").count() == 1
            assert page.locator('.home-about a').get_attribute("href") == "biography.html"
            assert page.locator(".home-teaching .eyebrow").count() == 0
            assert page.locator(".home-teaching .button").inner_text() == "Lesson details ↗"
            assert page.locator(".home-listen > div").count() == 1
            page.locator('.header-inner nav a[href="music.html"]').click()
            page.wait_for_url("**/music.html")
            assert page.title() == "Music | Anindita Das"
            assert page.locator('.header-inner nav a[aria-current="page"]').inner_text() == "Music"
            assert page.locator(".music-stage").count() == 1
            assert page.locator("main [data-player-open]").count() == 2
            assert page.locator("main h1").inner_text() == "Recordings."
            assert "Bhalobasha" in page.locator(".album-copy h2").inner_text()
            assert page.locator('.music-note a').get_attribute("href") == "performances.html"
            assert page.locator('.music-picture-link a').get_attribute("href") == "performances.html"
            page.goto(f"{origin}/performances.html")
            assert page.locator(".performances-stage a").count() == 1
            assert page.locator(".performance-wall .performance-poster").count() == 8
            assert "45 minutes" in page.locator(".booking-details").inner_text()
            assert page.locator(".performance-gallery-preview").count() == 0
            page.locator('.header-inner nav a[href="gallery.html"]').click()
            page.wait_for_url("**/gallery.html")
            assert page.locator('.header-inner nav a[aria-current="page"]').inner_text() == "Gallery"
            page.goto(f"{origin}/contact.html?type=lesson&course=bollywood")
            assert page.locator(".music-dock").evaluate("(el) => getComputedStyle(el).position") == "static"
            assert page.locator("#course-select").input_value() == ""
            assert page.locator('#course-select option[value="guidance"]').count() == 0
            assert page.locator('#course-select option[value="other"]').inner_text() == "Other"
            assert page.locator('#course-select option[value="bollywood"]').count() == 0
            assert page.locator("#age-group option").all_text_contents() == ["Choose an age group", "6-12", "12-18", "18+"]
            assert page.locator("#age-group").evaluate("(el) => el.required")
            assert page.locator("#class-format option").all_text_contents() == ["Choose a class format", "In-person (Redmond, WA)", "Online"]
            assert page.locator('[data-enquiry-fields="lesson"]').is_visible()
            assert page.locator('#enquiry-form input:not([name="website"]):visible, #enquiry-form select:visible, #enquiry-form textarea:visible').count() == 7
            assert page.locator('#enquiry-form [name="phone"], #enquiry-form [name="venue"], #enquiry-form [name="budget"], #enquiry-form [name="availability"]').count() == 0
            sent = []
            response = {"status": 502, "body": {"error": "Provider failure"}}

            def api(route):
                sent.append(json.loads(route.request.post_data))
                route.fulfill(status=response["status"], content_type="application/json", body=json.dumps(response["body"]))

            page.route("**/api/contact", api)
            page.locator('[name="name"]').fill("Browser Test")
            page.locator('[name="email"]').fill("browser@example.com")
            page.locator('[name="message"]').fill("Lesson enquiry")
            assert not page.locator("#enquiry-form").evaluate("(el) => el.checkValidity()")
            page.locator("#age-group").select_option("12-18")
            page.locator("#course-select").select_option("classical")
            page.locator("#class-format").select_option("in-person")
            page.locator("#send-enquiry").click()
            page.wait_for_function("document.querySelector('#enquiry-status').textContent.includes('could not be sent')")
            assert page.locator('[name="message"]').input_value() == "Lesson enquiry"
            assert "lesson@aninditamusic.com" in page.locator("#enquiry-status").inner_text()
            assert page.locator("#enquiry-email").get_attribute("href") == "mailto:lesson@aninditamusic.com"
            assert sent[-1]["course"] == "classical"
            assert sent[-1]["ageGroup"] == "12-18"
            assert sent[-1]["lessonMode"] == "in-person"
            assert page.locator("#class-format").input_value() == "in-person"
            assert page.locator("#age-group").input_value() == "12-18"
            assert "venue" not in sent[-1]
            response.update(status=503, body={"error": "Not configured"})
            page.locator("#send-enquiry").click()
            page.wait_for_function("document.querySelector('#enquiry-status').textContent.includes('not configured yet')")
            assert page.locator('[name="message"]').input_value() == "Lesson enquiry"
            response.update(status=200, body={"ok": True})
            page.locator("#class-format").select_option("online")
            page.locator("#send-enquiry").click()
            page.wait_for_function("document.querySelector('#enquiry-status').textContent.includes('has been sent')")
            assert page.locator('[name="message"]').input_value() == ""
            assert sent[-1]["lessonMode"] == "online"
            page.goto(f"{origin}/contact.html?type=lesson&course=other")
            assert page.locator("#course-select").input_value() == "other"
            for kind in ["performance", "other"]:
                page.locator("#enquiry-type").select_option(kind)
                assert not page.locator('[data-enquiry-fields="lesson"]').is_visible()
                assert page.locator('#enquiry-form input:not([name="website"]):visible, #enquiry-form select:visible, #enquiry-form textarea:visible').count() == 4
                page.locator('[name="name"]').fill("Browser Test")
                page.locator('[name="email"]').fill("browser@example.com")
                page.locator('[name="message"]').fill(f"{kind} enquiry")
                page.locator("#send-enquiry").click()
                page.wait_for_function("document.querySelector('#enquiry-status').textContent.includes('has been sent')")
                assert sent[-1]["type"] == kind
                assert "course" not in sent[-1]
                assert "ageGroup" not in sent[-1]
                assert "lessonMode" not in sent[-1]
                if kind == "other":
                    assert "venue" not in sent[-1]
            page.goto(f"{origin}/teaching.html")
            assert "30 minutes–1 hour" in page.locator(".lesson-facts").inner_text()
            assert page.locator('.header-inner nav a[aria-current="page"]').inner_text() == "Teaching"
            assert page.locator('main a[href="contact.html?type=lesson"]').count() == 1
            assert page.locator("#bollywood").count() == 0
            assert page.locator(".course-grid .course").count() == 2
            assert page.locator("#classical .course-outline h3").all_text_contents() == ["Beginner", "Intermediate"]
            assert page.locator("#classical .course-outline ul").nth(0).locator("li").count() == 4
            assert page.locator("#classical .course-outline ul").nth(1).locator("li").count() == 2
            assert page.locator('main a[href^="curriculum-"]').count() == 0
            for course in ["classical", "bengali"]:
                card = page.locator(f"#{course}")
                outline = card.locator(".course-outline")
                assert not outline.evaluate("(el) => el.open")
                outline.locator("summary").focus()
                page.keyboard.press("Enter")
                assert outline.evaluate("(el) => el.open")
                assert outline.locator("li").first.is_visible()
                assert outline.locator("summary").inner_text() == "Learning outline"
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                card.locator(".text-link").click()
                page.wait_for_url(f"**/contact.html?type=lesson&course={course}")
                assert page.locator("#course-select").input_value() == course
                page.goto(f"{origin}/teaching.html")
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
            plain.goto(f"{origin}/teaching.html")
            plain.locator("#classical summary").click()
            assert plain.locator("#classical li").first.is_visible()
            browser.close()
            print("PASS: 10 pages at 4 widths; simplified structure; keyboard/no-JS outlines; course enquiries; mocked email success/failure; legacy links; navigation/player.")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
