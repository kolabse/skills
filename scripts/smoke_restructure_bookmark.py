"""Open a saved deep link before and after restructuring a local documentation site."""

import os
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import Browser, expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "skills/restructure-project-documentation/scripts/write_alias.py"
OLD_PAGE = "retries.html"
NEW_PAGE = "operations/queue-handover.html"
OLD_ID = "check-queued-retries"
NEW_ID = "review-pending-retries"


def document(heading_id: str, heading_text: str) -> str:
    # Place the heading below the fold so a missing fragment scroll fails the check.
    return f"""<!doctype html>
<html lang="en"><title>Queue operations</title>
<h1 style="height: 150vh">Queue operations</h1>
<h2 id="{heading_id}">{heading_text}</h2>
<p style="height: 150vh">Check work awaiting another attempt.</p>
</html>"""


def open_bookmark(browser: Browser, bookmark: str, expected_url: str, heading: str) -> None:
    # A fresh browser context mimics reopening a bookmark without a cached old page.
    page = browser.new_page()
    try:
        page.goto(bookmark, wait_until="commit")
        expect(page).to_have_url(expected_url)
        target = page.locator("h2:target")
        expect(target).to_have_text(heading)
        expect(target).to_be_visible()
        expect(target).to_be_in_viewport()
    finally:
        page.close()


def main() -> None:
    with TemporaryDirectory() as directory, sync_playwright() as playwright:
        site = Path(directory)
        old_file = site / OLD_PAGE
        old_file.write_text(document(OLD_ID, "Check queued retries"), encoding="utf-8")
        handler = partial(SimpleHTTPRequestHandler, directory=directory)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}/"
                bookmark = f"{base}{OLD_PAGE}#{OLD_ID}"
                browser = playwright.chromium.launch(channel=os.getenv("BOOKMARK_BROWSER_CHANNEL"))
                open_bookmark(browser, bookmark, bookmark, "Check queued retries")

                new_file = site / NEW_PAGE
                new_file.parent.mkdir()
                old_file.rename(new_file)
                new_file.write_text(document(NEW_ID, "Review pending retries"), encoding="utf-8")
                subprocess.run(
                    [
                        sys.executable, str(GENERATOR), "--site-dir", directory,
                        "--old-page", OLD_PAGE, "--new-page", NEW_PAGE,
                        "--old-id", OLD_ID, "--new-id", NEW_ID,
                    ],
                    check=True,
                )
                open_bookmark(browser, bookmark, f"{base}{NEW_PAGE}#{NEW_ID}", "Review pending retries")
                browser.close()
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
