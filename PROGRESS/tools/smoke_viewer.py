"""Optional offline Chromium smoke test. Accepts no HTML or PR artifact inputs."""
import argparse
from contextlib import chdir
import os
import re
import tempfile

from playwright.sync_api import expect, sync_playwright
from test_viewer import GROUPS, HEAD, MERGE, fixture, viewer

URL = "https://offline.invalid/projections/pr-777/"


def smoke(browser, html, width, *, native=False):
    errors = []
    page = browser.new_page(offline=True,
                            viewport={"width": width, "height": 840})

    def offline(route):
        if native and route.request.url == URL and route.request.is_navigation_request():
            # A local opaque-origin sandbox, not a simulation of GitHub's entire UI.
            route.fulfill(content_type="text/html", body=(
                '<style>body{margin:0}iframe{width:100%;height:100vh;border:0}</style>'
                '<iframe sandbox="allow-scripts" src="/native"></iframe>'))
        elif (route.request.url == ("https://offline.invalid/native" if native else URL)
              and route.request.is_navigation_request()):
            route.fulfill(body=html, content_type="text/html")
        else:
            errors.append(route.request.url)
            route.abort()

    page.route("**/*", offline)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(URL)
    report = page.frame_locator("iframe") if native else page
    graph = report.frame_locator("iframe")
    cards = graph.get_by_role("button", name=re.compile("^Inspect "))
    modified = graph.get_by_role("button", name=re.compile("^Inspect RENDER-SNAP-777, Modified"))

    def scope(all_entries):
        if width >= 1000:
            report.get_by_role("radio", name="All" if all_entries else "Changes", exact=True).click()
        else:
            report.get_by_role("button", name="Settings").click()
            report.get_by_role("menuitem", name=re.compile("^Show (Changes|Everything)$")).click()
            report.get_by_role("menuitemradio", name="Everything" if all_entries else "Changes").click()

    expect(cards).to_have_count(3, timeout=30000)
    expect(modified).to_contain_text("Silver Airlock")
    expect(modified).to_contain_text("Amber Airlock")
    modified.click()
    expect(modified).to_have_attribute("aria-pressed", "true")
    if native:
        details = report.get_by_role("complementary", name=re.compile("^RENDER-SNAP-777"))
        expect(details).to_contain_text("Silver Airlock")
        expect(details).to_contain_text("Amber Airlock")
        details.get_by_role("button", name="Close details").click()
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="store_true", help="Check the PR artifact in a sandboxed frame")
    args = parser.parse_args()
    if args.native:
        from test_native_viewer import renderer, synthetic_history
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            base, _, head = synthetic_history()
            document = renderer.render(renderer.comparison(base, head, (1, 1, 1)))
    else:
        document = viewer.render(MERGE, HEAD, *fixture(), GROUPS)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"), headless=True)
        try:
            print("Chromium", browser.version)
            for width in (1280, 390):
                smoke(browser, document, width, native=args.native)
        finally:
            browser.close()
