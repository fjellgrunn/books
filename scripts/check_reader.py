"""Exercise the web edition with and without JavaScript in a real browser."""

import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urljoin

from library import OUT, ROOT
from playwright.sync_api import expect, sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(browser, base):
    catalog = json.loads((OUT / "catalog.json").read_bytes())
    original = json.loads((ROOT / "docs/first-edition.json").read_bytes())
    errors = []
    requests = []
    for enabled, width in [(True, 375), (False, 320)]:
        page = browser.new_page(
            java_script_enabled=enabled, viewport={"width": width, "height": 800}
        )
        if enabled:
            page.context.grant_permissions(["clipboard-write", "clipboard-read"])
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("request", lambda r: requests.append(r.url))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        for book in catalog["volumes"]:
            key = book["id"]
            url = urljoin(base, book["files"]["html"]["href"])
            page.goto(url)
            expect(page.locator("h1")).to_have_text(book["title"])
            expect(page.locator(".old:visible")).to_have_count(0)
            prompts = page.locator("[data-prompt]")
            assert prompts.count() >= 2
            if enabled:
                expect(prompts.locator("button")).to_have_count(prompts.count())
                for target in [prompts.first, prompts.last]:
                    expect(target.locator("button")).to_have_text("Copy prompt")
                    target.locator("button").click()
                    expect(page.locator("#notice")).to_have_text("Copied to clipboard")
                    assert (
                        page.evaluate("navigator.clipboard.readText()")
                        == target.locator("p").text_content()
                    )
            else:
                expect(prompts.locator("button")).to_have_count(0)
            page.locator(".read").focus()
            page.keyboard.press("Enter")
            expect(page.locator("#introduction")).to_be_in_viewport()
            page.locator("a.example").click()
            expect(page.locator("#task-1")).to_be_in_viewport()
            if key in {"overview", "quickstart"}:
                expect(page.locator("#task-1 table")).to_contain_text("1250")
                if enabled:
                    demo = page.locator("[data-lookup]")
                    demo.locator("summary").click()
                    for account, number, expected in [
                        ("A", 0, "1250 cents"),
                        ("B", 0, "900 cents"),
                        ("B", 1, "missing"),
                        ("A", 1, "missing"),
                        ("A", 0, "1250 cents"),
                    ]:
                        demo.get_by_label("Account").select_option(account)
                        demo.get_by_label("Entry").select_option(str(number))
                        expect(demo.locator("output")).to_have_text(expected)
                        assert json.loads(
                            demo.locator(".entry-key").text_content()
                        ) == {
                            "kt": "entry",
                            "pk": number,
                            "loc": [{"kt": "account", "lk": account}],
                        }
                else:
                    expect(page.locator("[data-lookup]")).to_be_hidden()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if key == "quickstart":
                for n, language in enumerate(("Node.js", "Python", "Rust"), 2):
                    page.locator(".languages").get_by_text(language, exact=True).click()
                    expect(page.locator("section:target")).to_have_id(f"task-{n}")
                    page.goto(url + "#task-1")
            for chapter in book["chapters"]:
                page.goto(urljoin(base, chapter["href"]))
                expect(page.locator("section:target h2")).to_have_text(chapter["title"])
            if not enabled:
                for n, old in enumerate(original["chapters"][key], 1):
                    page.goto(f"{url}#chapter-{n}")
                    panel = page.locator(".old:visible")
                    expect(panel).to_have_count(1)
                    expect(panel).to_contain_text(old["title"])
                    expect(panel).to_be_in_viewport()
                panel.locator('a[href="#task-1"]').click()
                expect(page.locator(".old:visible")).to_have_count(0)
                expect(page.locator("section:target")).to_have_id("task-1")
        if enabled:
            page.evaluate("Object.defineProperty(navigator,'clipboard',{value:null})")
            prompt = page.locator("[data-prompt]").first
            prompt.locator("button").click()
            expect(page.locator("#notice")).to_contain_text("Prompt selected")
            assert (
                page.evaluate("getSelection().toString()")
                == prompt.locator("p").text_content()
            )
        page.close()
    assert not errors, errors
    assert all(url.startswith(base) for url in requests), requests
    print("Browser lookup, offline assets, all current and archived links verified")


def main():
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    handler = partial(Quiet, directory=OUT)
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), handler) as server,
        sync_playwright() as pw,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = pw.chromium.launch(
                executable_path=os.getenv("FJELL_BROWSER_CHROMIUM")
            )
            check(browser, f"http://127.0.0.1:{server.server_port}/")
            browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
