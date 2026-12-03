# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.50"]
# ///
"""Download every file from a public Frame.io (next.frame.io) share link.

Usage:  uv run frameio_dl.py <share-url> <out-dir> [--headed] [--list] [--match TEXT]

Drives the installed Google Chrome through the share page's own
"Download All" > "Download in Browser" buttons and saves each download.
"""

import argparse
import sys
import time
from pathlib import Path

from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

QUIET_SECONDS = 45  # stop once no new download has started for this long


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url")
    ap.add_argument("out", type=Path)
    ap.add_argument("--headed", action="store_true", help="show the browser window")
    ap.add_argument("--list", action="store_true", help="only print the offered file names")
    ap.add_argument("--match", default="", help="only save files whose name contains this text")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=not args.headed)
        context = browser.new_context(accept_downloads=True, viewport={"width": 1400, "height": 900})
        page = context.new_page()

        downloads = []

        def on_download(d):
            downloads.append(d)

        page.on("download", on_download)  # registered before popups appear
        context.on("page", lambda new: new.on("download", on_download))

        page.goto(args.url, wait_until="domcontentloaded")
        button = page.get_by_role("button", name="Download All")
        button.wait_for(timeout=60_000)
        page.wait_for_timeout(6000)  # clicking before the asset list loads does nothing
        for label in ("Reject All", "Decline"):  # cookie banner, if shown
            banner = page.get_by_role("button", name=label)
            if banner.count() and banner.first.is_visible():
                banner.first.click()
        button.click()
        try:
            page.get_by_text("Download in Browser").click(timeout=15_000)
        except PWTimeout:
            pass  # no chooser dialog: downloads start directly

        saved, failed, handled = [], [], 0
        last_new = time.monotonic()
        while time.monotonic() - last_new < QUIET_SECONDS:
            if handled == len(downloads):
                page.wait_for_timeout(1000)
                continue
            d = downloads[handled]
            handled += 1
            name = d.suggested_filename
            target = args.out / name
            if args.list:
                print(f"offered        {name}", flush=True)
                d.cancel()
            elif args.match not in name:
                d.cancel()
            elif target.exists():
                print(f"skip (exists)  {name}", flush=True)
                d.cancel()
            else:
                print(f"downloading    {name}", flush=True)
                part = target.with_name(name + ".part")
                try:
                    d.save_as(part)  # blocks until this file is complete
                    part.replace(target)
                    saved.append(name)
                    print(f"saved          {name}  {target.stat().st_size / 1e6:.1f} MB", flush=True)
                except Exception as exc:
                    failed.append(name)
                    print(f"FAILED         {name}: {exc}", flush=True)
            last_new = time.monotonic()

        browser.close()

    print(f"done: {handled} offered, {len(saved)} saved, {len(failed)} failed -> {args.out}")
    return 1 if failed or not handled else 0


if __name__ == "__main__":
    sys.exit(main())
