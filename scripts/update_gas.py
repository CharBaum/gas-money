"""Fetch the AAA Dallas metro average regular gas price and write gas.json.

Runs from GitHub Actions. If the fetch or parse fails, the old gas.json is
left untouched so the app keeps showing the last good price.
"""
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://gasprices.aaa.com/?state=TX"
OUT = Path(__file__).resolve().parent.parent / "gas.json"


def fetch() -> str:
    req = urllib.request.Request(URL, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/131.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def parse(html: str):
    m = re.search(r"<h3[^>]*>\s*Dallas\s*</h3>", html, re.I)
    if not m:
        raise ValueError("Dallas section not found")
    section = html[m.end():m.end() + 4000]
    row = re.search(r"Current Avg\.?.*?\$\s*(\d+\.\d+)", section, re.S | re.I)
    if not row:
        raise ValueError("Current Avg. price not found")
    price = float(row.group(1))
    if not 1.0 < price < 10.0:
        raise ValueError(f"Price out of range: {price}")
    date = re.search(r"Price as of\s*(\d{1,2})/(\d{1,2})/(\d{2,4})", html)
    if date:
        mo, d, y = (int(x) for x in date.groups())
        as_of = f"{2000 + y if y < 100 else y:04d}-{mo:02d}-{d:02d}"
    else:
        as_of = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return price, as_of


def main() -> int:
    try:
        price, as_of = parse(fetch())
    except Exception as e:  # keep the last good value
        print(f"Could not update gas price: {e}", file=sys.stderr)
        return 0
    data = {"price": round(price, 3),
            "source": "AAA Dallas metro average, regular",
            "asOf": as_of}
    OUT.write_text(json.dumps(data, indent=2) + "\n")
    print(f"Dallas regular: ${price:.3f} as of {as_of}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
