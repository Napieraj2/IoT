"""Optional Chromium check of the exported template, with no network traffic."""
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

flow = Path(__file__).resolve().parents[1] / "LABS" / "LAB5" / "flows.json"
nodes = json.loads(flow.read_text())
page_html = next(n["template"] for n in nodes if n.get("format") == "html")
stamp = "2026-01-02 03:04:05"
receipt = "a" * 32


def check(page):
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=page_html)
               if route.request.url == "https://lab.invalid/attendence" else route.abort())
    page.add_init_script("""
        window.sockets = {};
        window.WebSocket = class {
            constructor(url) { sockets[url] = this; }
            close() { this.onclose(); }
        };
    """)
    page.goto("https://lab.invalid/attendence")
    page.wait_for_function("Object.keys(sockets).length === 2", timeout=5000)

    def send(channel, value):
        page.evaluate("([key, data]) => sockets[key].onmessage({data})",
                      ["wss://lab.invalid/ws/" + channel, value])

    rows = page.locator("#table1 tbody tr")
    send("uid", "1#table1#" + receipt)
    for frame in ["bad", "1##" + stamp, "1#test#bad", "1#test#" + stamp + "#extra"]:
        send("timestamp", frame)
    assert rows.count() == 0
    send("timestamp", "1#table1#" + stamp)
    send("uid", "2#table1#" + receipt)
    assert rows.locator("td").last.text_content() == ""
    send("uid", "1#table1#" + receipt)
    assert rows.locator("td").last.text_content() == receipt
    send("timestamp", "3#table1#" + stamp)
    assert rows.count() == 1 and rows.locator("td").last.text_content() == ""
    send("timestamp", "2#<b>Sample</b>#" + stamp)
    assert rows.last.locator("td").nth(1).text_content() == "<b>Sample</b>"
    assert rows.locator("b").count() == 0
    assert page.locator("#total_count").text_content() == "Total: 2"
    page.locator("#table1 th").first.click()
    assert rows.first.locator("td").first.text_content() == "2"
    page.locator("#table1 th").first.click()
    assert rows.first.locator("td").first.text_content() == "3"
    page.evaluate("""() => {
        window.firstSocket = sockets["wss://lab.invalid/ws/uid"];
        firstSocket.close();
    }""")
    page.wait_for_function('sockets["wss://lab.invalid/ws/uid"] !== firstSocket', timeout=6000)
    send("uid", "3#table1#" + receipt)
    assert rows.first.locator("td").last.text_content() == receipt
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        try:
            check(browser.new_page(service_workers="block"))
        finally:
            browser.close()
