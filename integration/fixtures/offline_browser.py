"""Playwright I/O only. Render locally, never accept HTML or a remote URL."""
import os
import re
from contextlib import chdir
from unittest.mock import patch

from playwright.sync_api import sync_playwright

import native_viewer


URL = "https://offline.invalid/pull/777/artifacts/1"


def drive(browser, html, case):
    page = browser.new_page(offline=True, viewport={"width": case["width"], "height": 840})
    result = {"errors": []}

    def offline(route):
        url = route.request.url
        if route.request.is_navigation_request() and url == URL:
            route.fulfill(content_type="text/html", body=(
                '<style>body{margin:0}iframe{width:100%;height:100vh;border:0}</style>'
                '<iframe sandbox="allow-scripts" src="/native"></iframe>'))
        elif route.request.is_navigation_request() and url == "https://offline.invalid/native":
            route.fulfill(body=html, content_type="text/html")
        else:
            result["errors"].append(url)
            route.abort()

    page.route("**/*", offline)
    page.on("pageerror", lambda error: result["errors"].append(str(error)))
    page.goto(URL)
    report = page.frame_locator("iframe")
    targets = {"report": report, "graph": report.frame_locator("iframe")}
    for key, (parent, role, name) in case["controls"].items():
        label = re.compile(name) if name.startswith("^") else name
        targets[key] = targets[parent].get_by_role(role, name=label, exact=isinstance(label, str))
    for control, action, *args in case["steps"]:
        node = targets[control]
        if action == "click":
            node.click()
        elif action == "wait":
            node.nth(args[0]).wait_for(state=args[1], timeout=30_000)
        elif action == "count":
            result[args[0]] = node.count()
        elif action == "attribute":
            result[args[0]] = node.get_attribute(args[1])
        elif action == "visible":
            result[args[0]] = node.is_visible()
        elif action == "text":
            result[args[0]] = node.text_content()
        else:
            raise KeyError(action)
    page.close()
    return result


def call(root, data):
    with chdir(root):
        html = native_viewer.render(native_viewer.comparison(data["base"], data["head"]))
    keys = ("PATH", "HOME", "TMPDIR", "CHROMIUM", "PLAYWRIGHT_BROWSERS_PATH",
            "PLAYWRIGHT_NODEJS_PATH", "XDG_CACHE_HOME", "LANG", "LC_ALL")
    env = {k: os.environ[k] for k in keys if k in os.environ}
    with patch.dict(os.environ, env, clear=True), sync_playwright() as api:
        browser = api.chromium.launch(executable_path=os.environ.get("CHROMIUM"), headless=True)
        try:
            return [drive(browser, html, case) for case in data["cases"]]
        finally:
            browser.close()
