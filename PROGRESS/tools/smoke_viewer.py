"""Optional offline Chromium smoke test. Accepts no HTML or PR artifact inputs."""
import os
import re

from playwright.sync_api import expect, sync_playwright
from test_viewer import GROUPS, HEAD, MERGE, fixture, viewer

URL = "https://offline.invalid/projections/pr-777/"


def smoke(browser, html, width):
    errors = []
    page = browser.new_page(offline=True,
                            viewport={"width": width, "height": 840})

    def offline(route):
        if route.request.url == URL and route.request.is_navigation_request():
            route.fulfill(body=html, content_type="text/html")
        else:
            errors.append(route.request.url)
            route.abort()

    page.route("**/*", offline)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(URL)
    graph = page.frame_locator("iframe")
    cards = graph.get_by_role("button", name=re.compile("^Inspect "))
    modified = graph.get_by_role("button", name=re.compile("^Inspect RENDER-SNAP-777, Modified"))

    def scope(all_entries):
        if width >= 1000:
            page.get_by_role("radio", name="All" if all_entries else "Changes", exact=True).click()
        else:
            page.get_by_role("button", name="Settings").click()
            page.get_by_role("menuitem", name=re.compile("^Show (Changes|Everything)$")).click()
            page.get_by_role("menuitemradio", name="Everything" if all_entries else "Changes").click()

    expect(cards).to_have_count(3, timeout=30000)
    expect(modified).to_contain_text("Silver Airlock")
    expect(modified).to_contain_text("Amber Airlock")
    modified.click()
    expect(modified).to_have_attribute("aria-pressed", "true")
    scope(True)
    expect(cards).to_have_count(5)
    expect(graph.get_by_role("button", name=re.compile("^Inspect SVC-UI-001"))).to_have_count(1)
    scope(False)
    expect(cards).to_have_count(3)
    expect(modified).to_be_visible()
    page.close()
    if errors:
        raise RuntimeError(errors)
    print(f"{width}px: Changes → Everything → Changes, 3 → 5 → 3 cards, no external requests")


if __name__ == "__main__":
    document = viewer.render(MERGE, HEAD, *fixture(), GROUPS)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"), headless=True)
        try:
            print("Chromium", browser.version)
            for width in (1280, 390):
                smoke(browser, document, width)
        finally:
            browser.close()
