#!/usr/bin/env python3
"""
where_facts_stand.py: which facts of the catalogue have a source, counted from
the data (V5.24, F547; docs/plans/V5.24-facts-with-a-source.md).

    python scripts/where_facts_stand.py            # the two tables and the lists
    python scripts/where_facts_stand.py --write    # puts them in docs/DATA_GAPS.md

It reads files and asks nobody: no database, no network. docs/DATA_GAPS.md held
these numbers by hand until V5.24, and had fallen far behind the data ("36 of
395 coloured species are checkable" when 350 were). So **no number between its
two marks is typed**: change the data, run this with ``--write``, and
``tests/test_data_gaps.py`` fails until you have. A claim in words that the
data could contradict is counted too.

"A source" is somebody a reader can look up: a flora, a dataset, a dated and
credited photograph, a named authority. A value marked as an estimate has none,
and neither has one that says nothing. What would settle a row is written here
by hand, with whose move it is.

Below the tables are two lists of single values that somebody's evidence
disagrees with. They are to be looked at, never corrected from the list alone:
a height or a month can be right and the other party wrong.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from typing import NamedTuple

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))

from src.habitat_score import parse_month_range              # noqa: E402
from src.taxon_names import binomial                         # noqa: E402

PAGE = os.path.join(_ROOT, "docs", "DATA_GAPS.md")
START = "<!-- counted: python scripts/where_facts_stand.py --write -->"
END = "<!-- end of what is counted -->"

#: More than so many times apart before a height is listed (a foot against two
#: feet is no disagreement); so many photographs before a month is.
HEIGHT_TIMES, PHOTOS = 2.0, 2
#: Taken here by the words of its place. Not by its ``where``, which is a
#: rectangle round both provinces with British Columbia's interior in it.
HERE = re.compile(r"\b(AB|SK|Alberta|Saskatchewan)\b")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _load(*parts):
    with open(os.path.join(_ROOT, "data", *parts), encoding="utf-8") as f:
        return json.load(f)


class Row(NamedTuple):
    fact: str
    recorded: int
    sourced: int
    who: str
    rest: str


def _n(rows, test) -> int:
    return sum(1 for r in rows if test(r))


def _has(key):
    return lambda row: str(row.get(key) or "").strip() != ""


def _looked_up(page: str) -> set:
    """The scientific names in the tables of one of V5.24's pages of sources."""
    with open(os.path.join(_ROOT, "docs", "plans", "V5.24", page), encoding="utf-8") as f:
        return set(re.findall(r"\(\*([A-Z][^*]+)\*\)", f.read()))


def plant_rows() -> list:
    from src.native_here import native_around                # noqa: PLC0415
    import apply_safety_tags                                 # noqa: PLC0415
    import seed_growing_facts                                # noqa: PLC0415
    plants = _load("plants_master.json")
    grows = _load("growth_sources.json")["plants"]
    sold = {binomial(name) for one in
            _load("regions", "edmonton", "stock.json")["lists"] for name in one["species"]}
    colour = Counter(p.get("flower_colour_source") or "" for p in plants)
    built = Counter(p.get("flower_data_source") or "" for p in plants)
    rated = [p for p in plants if p.get("toxicity_pets") in ("low", "high")
             or p.get("toxicity_humans") in ("low", "high")]
    n = len(plants)
    bare_leaf = [p for p in plants if not _has("leaf_data_source")(p)]
    guessed = {p["plant_type"] for p in plants if p.get("flower_colour_source") == "estimated"}
    waiting = len(apply_safety_tags._SPREAD_WAITING)
    spread = [p for p in plants if _has("spread_habit")(p)]
    addressed = _n(rated, lambda p: "https://" in (p.get("safety_source") or ""))
    usda = "The USDA's should be in the file below"
    return [
        Row("Where it is native", n, _n(plants, _has("native_provinces_source")),
            "VASCAN, the database of Canada's plants", ""),
        Row("A photograph", _n(plants, _has("image_url")),
            _n(plants, lambda p: _has("image_url")(p) and _has("image_attribution")(p)),
            "its photographer, on iNaturalist", ""),
        Row("Flower colour", colour["photo"] + colour["flora"] + colour["checked"]
            + colour["estimated"], colour["photo"] + colour["flora"] + colour["checked"],
            f"{colour['photo']} read off photographs, {colour['flora']} from a flora, "
            f"{colour['checked']} from two web pages",
            f"{colour['estimated']} have their genus's usual colour, marked as a guess"
            + (": all grasses, sedges and rushes"
               if guessed <= {"grass", "sedge", "rush"} else "")),
        Row("Leaves", n, _n(plants, _has("leaf_data_source")), "read off photographs",
            f"{len(bare_leaf)} are drawn as their kind's usual; "
            f"{_n(bare_leaf, lambda p: native_around(p, 'edmonton'))} of them are native "
            "around Edmonton"),
        Row("How the flower is built (for the 3D)", built["photo"] + built["estimated"],
            built["photo"], "read off photographs",
            f"{built['estimated']} have their genus's usual build"),
        Row("How fast it grows", n, _n(plants, lambda p: p["scientific_name"] in grows),
            "the USDA's PLANTS database", "The USDA gives no rate for the others (F326)"),
        Row("Light and soil moisture", n, len(seed_growing_facts.ROWS),
            "two or more for each, in [the table](plans/V5.24/light-soil-and-months.md)",
            usda + ". F549"),
        Row("Poison", len(rated), addressed, "its address beside it",
            f"The sources of the other {len(rated) - addressed} are in "
            "[the table](plans/V5.24/poison-and-thorns.md), not beside them. "
            f"{n - len(rated)} plants say *Not checked for poison*"),
        Row("Which plants spread", len(spread),
            _n(spread, lambda p: p["scientific_name"] in _looked_up("spread.md")),
            "[the table](plans/V5.24/spread.md)",
            "The others go by their genus." + (
                f" {waiting} more are looked up in the table and wait for the owner's "
                "yes (F542)" if waiting else "")),
        Row("Sold near Edmonton", _n(plants, lambda p: binomial(p["scientific_name"]) in sold),
            _n(plants, lambda p: binomial(p["scientific_name"]) in sold),
            "a grower's and a society's own lists of 2026", ""),
        Row("Price", _n(plants, _has("price_low_cad")), 0, "",
            "Estimates by kind of plant, from Edmonton prices of 2025 and 2026"),
        Row("Height", _n(plants, _has("mature_height_m")), 0, "",
            "Compared with the USDA's below. F549"),
        Row("Cold zone", _n(plants, _has("hardiness_zone_min")), 0, "", usda + ". F549"),
        Row("Soil acidity", _n(plants, _has("soil_ph_min")), 0, "", usda + ". F201"),
        Row("Flowering months", _n(plants, _has("bloom_period")), len(seed_growing_facts.MONTHS),
            "dated photographs and a published source, in "
            "[the table](plans/V5.24/light-soil-and-months.md)",
            "Compared with dated photographs below. F549"),
        Row("Fruiting months", _n(plants, _has("fruit_period")), 0, "",
            "Compared with nothing yet. F549"),
        Row("What to do in which month", _n(plants, _has("cal_may")), 0, "",
            "A gardener's usual calendar, by kind of plant"),
        Row("Parts that are eaten", _n(plants, _has("edible_parts")), 0, "",
            "Which source would be right is the owner's to say, asked on its own (P12)"),
    ]


def animal_rows() -> list:
    def records(name):
        return [r for r in _load(name) if "scientific_name" in r]
    animals = records("fauna_master.json")
    links = [r for r in _load("plant_fauna_master.json") if "plant" in r]
    works = {s["key"]: s for s in _load("sources_master.json")["sources"]}
    placeholder = _n(links, lambda r: "unattributed" in r["source"])
    mute = _n(links, lambda r: not (r.get("notes") or "").strip())
    bees, moths = records("bee_attributes_master.json"), records("lepidoptera_attributes_master.json")
    looks = [r for r in bees + moths if _has("morph_data_source")(r)]
    sizes, months = records("bird_morphology_master.json"), records("bird_seasons_master.json")
    checked = _n(works.values(), lambda s: s["record_confidence"] == "verified")
    return [
        Row("A photograph", len(animals), _n(animals, _has("image_url")),
            "its photographer, on iNaturalist",
            f"{len(animals) - _n(animals, _has('image_url'))} have none: iNaturalist can "
            "be asked by whoever can reach it (F257)"),
        Row("Which plant it uses", len(links), len(links) - placeholder,
            f"{len(works)} works, {checked} of them found in a catalogue",
            f"{placeholder} name no work, and wait for the owner's yes to go. {mute} "
            "name the book and not what it says"),
        Row("How a bee or a butterfly looks (for the 3D)", len(looks),
            _n(looks, lambda r: r["morph_data_source"] != "estimated"), "",
            "The seeder's estimates; none is read off a photograph"),
        Row("A bird's size", len(sizes), _n(sizes, lambda r: r.get("verified") is True), "",
            "Said to be from Dunning's handbook of 2008, and never checked against it"),
        Row("The months a bird is here", len(months),
            _n(months, lambda r: r.get("season_source") == "records"),
            "GBIF's records around Edmonton",
            f"{len(months) - _n(months, lambda r: r.get('season_source') == 'records')} "
            "birds of the mountains and the north are drafts"),
    ]


def far_heights() -> list:
    """``[(name, ours, the USDA's)]`` more than twice apart, in metres."""
    theirs = _load("growth_sources.json")["plants"]
    out = []
    for p in _load("plants_master.json"):
        usda = (theirs.get(p["scientific_name"]) or {}).get("height_mature_m")
        ours = float(p.get("mature_height_m") or 0)
        if usda and ours and max(ours / usda, usda / ours) > HEIGHT_TIMES + 0.01:
            out.append((p["common_name"], ours, float(usda)))
    return sorted(out, key=lambda r: -max(r[1] / r[2], r[2] / r[1]))


def in_flower_here(entry: dict) -> Counter:
    """``{month: photographs}`` of one plant filed as in flower and taken in
    Alberta or Saskatchewan."""
    return Counter(int(f["taken_on"][5:7])
                   for f in ((entry or {}).get("groups") or {}).get("flower", [])
                   if f.get("taken_on") and HERE.search(f.get("place") or ""))


def odd_months() -> tuple:
    """``([(name, months recorded, {month: photographs}, looked up)], compared)``:
    the plants with :data:`PHOTOS` or more dated photographs in flower, from
    around here, in one month the catalogue does not name."""
    from seed_growing_facts import LEFT_MONTHS              # noqa: PLC0415
    photos = _load("fetched", "photo_candidates.json")
    out, compared = [], 0
    for p in _load("plants_master.json"):
        taken = in_flower_here(photos.get(p["scientific_name"]))
        ours = set(parse_month_range((p.get("bloom_period") or "").replace("?", "")))
        if not taken or not ours:
            continue
        compared += 1
        outside = {m: c for m, c in sorted(taken.items()) if m not in ours and c >= PHOTOS}
        if outside:
            out.append((p["common_name"], p["bloom_period"], outside,
                        p["scientific_name"] in LEFT_MONTHS))
    return out, compared


def _table(title: str, head: str, rows: list) -> list:
    out = [f"**{title}**", "", f"| {head} | Recorded | With a source | Whose | The rest |",
           "|---|---|---|---|---|"]
    for r in rows:
        rest = r.rest if r.sourced < r.recorded else ""
        out.append(f"| {r.fact} | {r.recorded:,} | {r.sourced:,} | {r.who} | {rest} |")
    return out


def counted() -> str:
    """What stands between the page's two marks."""
    far = far_heights()
    odd, compared = odd_months()
    lines = _table("Plants", "Fact", plant_rows()) + [""]
    lines += _table("Animals", "Fact", animal_rows()) + [
        "",
        f"**Heights more than twice the USDA's, or less than half ({len(far)}).** Ours "
        "first, in metres: "
        + "; ".join(f"{name} {a:g} and {b:g}" for name, a, b in far) + ".",
        "",
        f"**Flowering months that dated photographs disagree with ({len(odd)} of {compared} "
        "compared).** The months recorded, then the photographs in flower from Alberta or "
        "Saskatchewan, two or more, in a month outside them: "
        + "; ".join(f"{name} ({ours}; " + ", ".join(
            f"{c} in {MONTHS[m - 1]}" for m, c in outside.items())
            + ("" if known else "; **not looked up yet**") + ")"
            for name, ours, outside, known in odd)
        + ". Those not marked were looked at and looked up, and stay as they are: "
        "[why](plans/V5.24/light-soil-and-months.md)."]
    return "\n".join(lines)


def page_with(block: str, text: str) -> str:
    """``text`` with what lies between its two marks replaced by ``block``."""
    if text.count(START) != 1 or text.count(END) != 1:
        raise SystemExit("docs/DATA_GAPS.md has lost one of its two marks")
    return re.sub(re.escape(START) + r".*?" + re.escape(END),
                  lambda _m: f"{START}\n\n{block}\n\n{END}", text, flags=re.S)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", action="store_true")
    if not ap.parse_args(argv).write:
        print(counted())
        return 0
    with open(PAGE, encoding="utf-8") as f:
        before = f.read()
    after = page_with(counted(), before)
    with open(PAGE, "w", encoding="utf-8", newline="\n") as f:
        f.write(after)
    print("docs/DATA_GAPS.md " + ("written" if after != before else "was up to date"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
