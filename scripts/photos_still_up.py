#!/usr/bin/env python3
"""
photos_still_up.py — is every photograph the app shows still where it says?
(V5.24, F545)

    python scripts/photos_still_up.py

The catalogue holds the addresses of photographs, not the photographs, and
whoever took one may take it down whenever they like. This asks iNaturalist's
photo store about each address (it downloads none of them: half a minute for
2,700) and names those that are gone, with the plant or the animal. It writes
nothing, and ends with 1 when it found any.

For one that is gone: a plant's goes into ``GONE`` in
``scripts/picks_from_model_review.py``, and that script and
``fold_photo_picks.py`` are run again, which puts the plant's next photograph
in its place. An animal's comes off its row in ``data/fauna_master.json`` and
out of ``data/fetched/animal_photos.json``, so the next fetch asks for another.
Then the schema bump, as for any change to a file the reseed loads.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import http_utils  # noqa: E402

DATA = ROOT / "data"
#: How many addresses are asked about at once, and how often one that does not
#: answer is asked again.
AT_ONCE, TRIES = 12, 3


def shown() -> dict:
    """Every photograph's address: who it is a photograph of."""
    out: dict = {}
    for name in ("plants_master", "fauna_master", "plant_photos"):
        with open(DATA / f"{name}.json", encoding="utf-8") as f:
            for row in json.load(f):
                url = (row.get("url") or row.get("image_url") or "").strip()
                if url:
                    out.setdefault(url, row["scientific_name"])
    return out


def ask(url: str):
    """The status the store gives for ``url`` (200: it is there; 404 or 403:
    it is gone), or ``None`` when nobody answered."""
    for _ in range(TRIES):
        request = urllib.request.Request(
            url, method="HEAD",
            headers={"User-Agent": http_utils.user_agent()})
        try:
            with urllib.request.urlopen(request, timeout=20) as answer:
                return answer.status
        except urllib.error.HTTPError as exc:
            return exc.code
        except OSError:
            time.sleep(0.5)
    return None


def gone(addresses: dict, ask_one=ask) -> tuple:
    """``(those that are gone, those nobody answered for)``, each a sorted
    list of ``(name, url)``. No answer is not *gone*: it is not known."""
    with ThreadPoolExecutor(AT_ONCE) as pool:
        said = dict(zip(addresses, pool.map(ask_one, addresses)))
    missing = sorted((addresses[u], u) for u, code in said.items()
                     if code in (403, 404, 410))
    unknown = sorted((addresses[u], u) for u, code in said.items()
                     if code is None or code >= 500)
    return missing, unknown


def main() -> int:
    addresses = shown()
    missing, unknown = gone(addresses)
    print(f"{len(addresses)} photographs asked about: {len(missing)} gone, "
          f"{len(unknown)} without an answer.")
    for what, rows in (("gone", missing), ("no answer", unknown)):
        for name, url in rows:
            print(f"  {what}: {name}  {url}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
