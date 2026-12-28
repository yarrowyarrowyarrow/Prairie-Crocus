"""
scripts/build_address_list.py — the address list a region pack's search box
reads (F453, V5.13).

    python scripts/build_address_list.py edmonton

OpenStreetMap knows about half of Edmonton's houses by number, so a pack can
carry its city's own list. This downloads the one the pack's manifest names
(``address_search.addresses``: its address and which column is which) and
writes ``data/regions/<key>/<file>``, which ``src/address_book.py`` reads and
describes. Everything in it is what the city publishes: a number, a street and
a point; no owner, no unit, nothing about anybody.

One point an address: a lot's own where there is one, else a unit's (a row of
townhouses on one lot), and of several the one nearest their middle.

About a minute, one download of 60 MB. Run it again when new
neighbourhoods should be found; the same list gives the same file to the byte.
Needs the network; writes nothing else.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import gzip
import io
import json
import math
import os
import statistics
import sys
import urllib.parse
import urllib.request
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import address_book  # noqa: E402
from src.http_utils import _USER_AGENT  # noqa: E402


def download(block: dict) -> str:
    """The city's list as CSV, only the columns read."""
    columns = block["columns"]
    query = urllib.parse.urlencode({
        "$select": ",".join(columns[k] for k in
                            ("number", "street", "lat", "lng", "kind")),
        "$limit": "2000000"})
    req = urllib.request.Request(f"{block['url']}?{query}",
                                 headers={"User-Agent": _USER_AGENT})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return resp.read().decode("utf-8")


def _middle(points: list) -> tuple:
    """Of several points of one address, the one nearest their middle: the
    middle itself can be nobody's (one address of a long road was 3 km from
    its other)."""
    lat = statistics.median(p[0] for p in points)
    lng = statistics.median(p[1] for p in points)
    return min(points, key=lambda p: math.hypot(p[0] - lat, p[1] - lng))


def streets_of(text: str, block: dict) -> dict:
    """``{street: {number: (lat, lng)}}``."""
    c = block["columns"]
    whole, parts = defaultdict(list), defaultdict(list)
    for row in csv.DictReader(io.StringIO(text)):
        try:
            key = (row[c["street"]].strip().upper(),
                   int(float(row[c["number"]])))
            place = (float(row[c["lat"]]), float(row[c["lng"]]))
        except (TypeError, ValueError):
            continue                         # a row with no number or place
        if key[0] and key[1] > 0:
            (whole if row[c["kind"]] == c["whole"] else parts)[key].append(
                place)
    out: dict = defaultdict(dict)
    for key in set(whole) | set(parts):
        out[key[0]][key[1]] = _middle(whole.get(key) or parts[key])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pack", help="the region pack's key, e.g. edmonton")
    args = ap.parse_args(argv)
    folder = os.path.join(ROOT, "data", "regions", args.pack)
    with open(os.path.join(folder, "region.json"), encoding="utf-8") as fh:
        block = json.load(fh)["address_search"]["addresses"]
    streets = streets_of(download(block), block)
    count = sum(len(h) for h in streets.values())
    if count < 1000:
        raise SystemExit(f"only {count} addresses came back: nothing written")
    header = {"town": block["town"], "province": block["province"],
              "source": block["source"], "licence": block["licence"],
              "taken": datetime.date.today().isoformat(),
              "streets": len(streets), "addresses": count,
              "about": "Written by scripts/build_address_list.py, read by "
                       "src/address_book.py. A street a line: its name, "
                       "numbers, latitudes and longitudes (1e-5 degrees), "
                       "each the difference from the one before, the odd "
                       "side first."}
    path = os.path.join(folder, block["file"])
    raw = address_book.packed(header, streets).encode("utf-8")
    with open(path, "wb") as fh:             # no name, no time: the same bytes
        with gzip.GzipFile("", "wb", 9, fh, mtime=0) as gz:
            gz.write(raw)
    print(f"{count:,} addresses on {len(streets):,} streets to "
          f"{os.path.relpath(path, ROOT)}, {os.path.getsize(path):,} bytes",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
