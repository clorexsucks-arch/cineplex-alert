#!/usr/bin/env python3
"""Check cineplexbd.com for 'Avengers: Doomsday' and ping @everyone on Discord."""
import os
import re
import sys
from pathlib import Path

import cloudscraper

URL = "https://cineplexbd.com"
PATTERN = re.compile(r"avengers\W*doomsday", re.IGNORECASE)
WEBHOOK = os.environ.get("DISCORD_WEBHOOK")
STATE_FILE = Path(os.environ.get("STATE_FILE", ".state/notified"))
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}


def movie_found() -> bool:
    scraper = cloudscraper.create_scraper()
resp = scraper.get(URL, timeout=30)
    resp.raise_for_status()
    return bool(PATTERN.search(resp.text))


def notify() -> None:
    payload = {
        "content": f"@everyone 🎬 **Avengers: Doomsday** is now listed on Cineplex BD! {URL}",
        "allowed_mentions": {"parse": ["everyone"]},
    }
    r = cloudscraper.create_scraper().post(WEBHOOK, json=payload, timeout=30)
    r.raise_for_status()


def main() -> int:
    if not WEBHOOK:
        print("DISCORD_WEBHOOK environment variable is not set.", file=sys.stderr)
        return 1

    if STATE_FILE.exists():
        print("Already notified earlier; skipping.")
        return 0

    try:
        found = movie_found()
    except Exception as e:
        print(f"Request failed: {e}", file=sys.stderr)
        return 1

    if not found:
        print("Not found yet.")
        return 0

    print("Found! Sending Discord notification...")
    notify()
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text("notified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
