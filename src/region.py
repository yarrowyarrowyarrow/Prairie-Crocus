"""
region.py — everything true of one place, read from its pack (V3.24, ED-1;
docs/homeowner/08-edmonton-edition.md §4).

Design principle P2 — see docs/DESIGN_PHILOSOPHY.md.

The app was local to Edmonton by literals scattered through the code: a
50 km circle in ``local_flora``, "Edmonton native" in the picker, two nursery
lists that disagreed, "Edmonton, Alberta" under every PDF's title whatever
the pin. A **region pack** (``data/regions/<key>/``) holds what is true of one
place, its manifest ``region.json`` and the reviewed list of its native plants,
and this module is the only code that opens ``data/regions/`` or
``data/edition.json``. The pin chooses the pack; a pin outside every pack is
told so plainly (``coverage`` and ``message``) rather than given borrowed
numbers. Calgary is then a second folder, a derivation run and a person's
review, with no code (§5).

There is deliberately no field for plant uses, cultural knowledge or land
management (P12): the validation rejects unknown fields, so one cannot be
added in passing.

Qt-free.
"""

from __future__ import annotations

import functools
import json
import os
import re
from dataclasses import dataclass, field
from typing import Mapping, Optional

#: The manifest's fields: required, then optional (§4.2).
REQUIRED = ("schema", "key", "name", "short", "province", "area",
            "local_flora", "ecoregion", "map", "address_search", "climate",
            "nurseries", "nursery_note", "example", "defaults")
OPTIONAL = ("communities", "overview", "elevation", "scan", "examples",
            "fruit_trees", "ground_prices")
SCHEMA = 1

#: The worked example's fields (V3.24, ED-1; richer since V3.38, F254, written
#: by ``scripts/make_example.py`` from a design the owner made). Everything is
#: metres from the plot's south-west corner, and plants are names, never ids.
#: Unknown fields are refused here as at the top.
EXAMPLE_REQUIRED = ("centre", "name", "width_m", "depth_m", "planting")
EXAMPLE_OPTIONAL = ("own_place", "outline", "features", "notes",
                    "street_side")
#: A pack's other worked examples (V4.24, F337): each is an ``example`` block
#: and the start screen's words for its row, which name the place and so live
#: here, not in a module. ``key`` names its row's choice and its file.
EXAMPLE_ROW = ("key", "title", "line", "tooltip")
#: The compass sides a street can be on (V3.54: the example says which).
STREET_SIDES = ("north", "south", "east", "west")
#: What the example may draw besides plants, and the properties each kind may
#: carry: a polygon kind has a ``ring``, a point kind an ``at``.
#: Since V3.72 a drawn area or line carries its Yard palette ``kind`` and
#: options, and an object which way it faces (``src/yard_kinds.py``); since
#: V5.13 a bed what is there now, which its work is counted from, and a
#: downspout how far its water is led; since V5.22 a path of gravel how much of
#: it to add, and a bed what covers it; since V5.42 a deck how high it stands.
EXAMPLE_POLYGONS = {
    "custom_shape": ("label", "shape_type", "fill_color", "stroke_color",
                     "fill_opacity", "dash_array", "kind", "raised_cm",
                     "surface", "now", "depth_cm", "covered", "deck_cm"),
    "canopy_footprint": ("label", "shape_type", "fill_color", "stroke_color",
                         "fill_opacity", "dash_array", "height_m",
                         "cast_shade", "caster_kind", "tree_foliage", "kind",
                         "building"),
}
EXAMPLE_POINTS = {
    "existing_tree": ("label", "height_m", "canopy_radius_m", "tree_foliage",
                      "tree_species", "tree_like", "to_plant"),
    "existing_building": ("label", "height_m", "canopy_radius_m"),
    # A pergola's and a cabana's width is asked for with their length (V5.21).
    "structure": ("struct_id", "name", "size_m", "width_m", "bearing_deg",
                  "extension_m"),
}
#: A line kind has ``points`` (V3.54): a fence or a hedge, as Placement › Yard
#: stores one (V3.72; Draw › Shape before it).
EXAMPLE_LINES = {
    "hedgerow": ("style", "species", "color", "width_m", "spacing_m",
                 "length_m", "kind", "fence_kind"),
}
_KEY = re.compile(r"^[a-z_]+$")

#: Kinds of :class:`Coverage`.
REGION, PROVINCE, OUTSIDE, NO_PIN = "region", "province", "outside", "no_pin"


@dataclass(frozen=True)
class Region:
    """One pack's manifest. Nested blocks are plain dicts, as written."""
    key: str
    name: str
    short: str
    province: str
    centre: tuple
    radius_km: float
    min_collections: int
    ecoregion: str
    map: dict = field(default_factory=dict)
    address_search: dict = field(default_factory=dict)
    climate: dict = field(default_factory=dict)
    nurseries: tuple = ()
    nursery_note: str = ""
    example: dict = field(default_factory=dict)
    #: The other worked examples (V4.24, F337), each an ``example`` block with
    #: its row's ``key``, ``title``, ``line`` and ``tooltip``.
    examples: tuple = ()
    defaults: dict = field(default_factory=dict)
    communities: dict = field(default_factory=dict)
    overview: dict = field(default_factory=dict)
    elevation: dict = field(default_factory=dict)
    #: What *Scan this area* reads here besides the map (V3.95, F306): the
    #: city's LiDAR (``lidar``, read by ``city_lidar``), its tree inventory
    #: and canopy map (``trees``, ``canopy``, read by ``city_trees``).
    scan: dict = field(default_factory=dict)
    #: The kinds of apple, pear, plum and cherry that are hardy here, by
    #: ``fruit_trees``' own keys (V5.21, F527): the names a nursery sells.
    fruit_trees: dict = field(default_factory=dict)
    #: What the landscape yards here ask for gravel (V5.22, F534), read by
    #: ``loose_ground.prices``: dollars a cubic metre, and to bring a load.
    ground_prices: dict = field(default_factory=dict)
    folder: str = ""

    def place(self) -> dict:
        """The place as :mod:`src.local_flora` derives a list for it."""
        return {"name": self.name, "short": self.short,
                "province": self.province, "centre": tuple(self.centre),
                "radius_km": float(self.radius_km)}


@dataclass(frozen=True)
class Coverage:
    kind: str                       # REGION | PROVINCE | OUTSIDE | NO_PIN
    region: Optional[Region]        # the pack holding the pin (REGION only)
    province: str                   # "AB" | "SK" | ""
    nearest: Region                 # the nearest pack, for messages
    distance_km: Optional[float]    # to the nearest pack's centre


def validate(doc: Mapping, folder_key: str) -> list[str]:
    """What is wrong with a manifest, as sentences; ``[]`` when nothing is."""
    errs = []
    if not isinstance(doc, Mapping):
        return ["the manifest is not an object"]
    missing = [k for k in REQUIRED if k not in doc]
    unknown = sorted(set(doc) - set(REQUIRED) - set(OPTIONAL))
    if missing:
        errs.append(f"missing {', '.join(missing)}")
    if unknown:
        errs.append(f"unknown fields {', '.join(unknown)} (P12: a pack "
                    "carries no field this module does not name)")
    if doc.get("schema") != SCHEMA:
        errs.append(f"schema must be {SCHEMA}")
    key = doc.get("key", "")
    if not _KEY.match(str(key)) or key != folder_key:
        errs.append(f"key {key!r} must be [a-z_]+ and equal the folder name "
                    f"{folder_key!r}")
    if doc.get("province") not in ("AB", "SK"):
        errs.append("province must be AB or SK")
    area = doc.get("area") or {}
    if len(area.get("centre") or ()) != 2:
        errs.append("area.centre must be [lat, lng]")
    if not 10 <= float(area.get("radius_km") or 0) <= 150:
        errs.append("area.radius_km must be 10 to 150")
    precip = (doc.get("climate") or {}).get("monthly_precip_mm") or []
    if len(precip) != 12:
        errs.append("climate.monthly_precip_mm needs 12 values")
    for k in ("last_spring_frost", "first_fall_frost"):
        if not re.match(r"^\d\d-\d\d$",
                        str((doc.get("climate") or {}).get(k) or "")):
            errs.append(f"climate.{k} must be MM-DD")
    if "example" in doc:
        errs.extend(example_errors(doc["example"]))
    if "examples" in doc:
        errs.extend(examples_errors(doc["examples"]))
    if "scan" in doc:
        errs.extend(scan_errors(doc["scan"]))
    if "fruit_trees" in doc:
        errs.extend(fruit_errors(doc["fruit_trees"]))
    if "ground_prices" in doc:
        errs.extend(ground_errors(doc["ground_prices"]))
    if "addresses" in (doc.get("address_search") or {}):
        errs.extend(addresses_errors(doc["address_search"]["addresses"]))
    return errs


#: What a pack's own address list must say of itself (V5.13, F453): the file,
#: the town it is of, whose it is, and what the script that makes it reads.
ADDRESSES_NEED = ("file", "town", "province", "source", "licence", "url",
                  "columns")


def addresses_errors(block) -> list[str]:
    """What is wrong with ``address_search.addresses``, as sentences."""
    if not isinstance(block, Mapping):
        return ["address_search.addresses must be an object"]
    errs = []
    missing = [k for k in ADDRESSES_NEED if not block.get(k)]
    if missing:
        errs.append(f"address_search.addresses is missing "
                    f"{', '.join(missing)}")
    if block.get("url") and not str(block["url"]).startswith("https://"):
        errs.append("address_search.addresses.url must be an https address")
    return errs


#: What each of a pack's ``scan`` sources must name (V3.95, F306).
SCAN_NEEDS = {
    "lidar": ("name", "surface", "ground", "index", "grid", "tiles"),
    "trees": ("name", "url", "point", "fields"),
    "canopy": ("name", "url", "shape", "kind", "foliage"),
}


def fruit_errors(kinds) -> list[str]:
    """What is wrong with a pack's ``fruit_trees``, as sentences: each is one
    of the app's fruit trees and the names of kinds that are hardy there."""
    from src import fruit_trees                              # noqa: PLC0415
    if not isinstance(kinds, Mapping):
        return ["fruit_trees must be an object"]
    known = {t["key"] for t in fruit_trees.trees()}
    errs = [f"fruit_trees has no {k!r}: it is one of "
            f"{', '.join(sorted(known))}" for k in kinds if k not in known]
    return errs + [f"fruit_trees.{k} must be a list of names"
                   for k, names in kinds.items()
                   if not (isinstance(names, list) and names
                           and all(isinstance(n, str) and n for n in names))]


#: A pack's ``ground_prices``: ``[low, high]`` dollars for each of these, how
#: much one load holds, and a note that says whose prices they are.
GROUND_PRICES = ("road_crush", "gravel", "wood_chips", "delivery")


def ground_errors(prices) -> list[str]:
    """What is wrong with a pack's ``ground_prices``, as sentences."""
    if not isinstance(prices, Mapping):
        return ["ground_prices must be an object"]
    known = GROUND_PRICES + ("load_m3", "note")
    errs = [f"ground_prices has no {k!r}: it is one of {', '.join(known)}"
            for k in sorted(set(prices) - set(known))]
    for k in GROUND_PRICES:
        try:
            low, high = (float(v) for v in prices[k])
        except (KeyError, TypeError, ValueError):
            low, high = 0.0, 0.0
        if not 0 < low <= high:
            errs.append(f"ground_prices.{k} must be [low, high] dollars")
    if not isinstance(prices.get("load_m3"), (int, float)) \
            or prices["load_m3"] <= 0:
        errs.append("ground_prices.load_m3 must be how many m³ a load holds")
    if not str(prices.get("note") or "").strip():
        errs.append("ground_prices.note must say whose prices they are")
    return errs


def scan_errors(scan) -> list[str]:
    """What is wrong with a pack's ``scan`` block, as sentences: a source
    missing what its reader needs fails the pack's load, not a person's
    scan."""
    if not isinstance(scan, Mapping):
        return ["scan must be an object"]
    errs = []
    unknown = sorted(set(scan) - set(SCAN_NEEDS))
    if unknown:
        errs.append(f"scan has unknown sources {', '.join(unknown)}")
    for source, block in scan.items():
        needs = SCAN_NEEDS.get(source)
        if needs is None:
            continue
        if not isinstance(block, Mapping):
            errs.append(f"scan.{source} must be an object")
            continue
        missing = [k for k in needs if not block.get(k)]
        if missing:
            errs.append(f"scan.{source} is missing {', '.join(missing)}")
        for k in ("surface", "ground", "url"):
            if k in block and not str(block[k]).startswith("https://"):
                errs.append(f"scan.{source}.{k} must be an https address")
    tiles = (scan.get("lidar") or {}).get("tiles") or {}
    if "lidar" in scan and not all(k in tiles for k in (
            "west", "south", "size_m", "pixels")):
        errs.append("scan.lidar.tiles needs west, south, size_m and pixels")
    fields = (scan.get("trees") or {}).get("fields") or {}
    if "trees" in scan and not ("lat" in fields and "lng" in fields):
        errs.append("scan.trees.fields needs lat and lng")
    foliage = (scan.get("canopy") or {}).get("foliage") or {}
    if set(foliage.values()) - {"evergreen", "deciduous"}:
        errs.append("scan.canopy.foliage says evergreen or deciduous only")
    return errs


def example_errors(example) -> list[str]:
    """What is wrong with a pack's ``example``, as sentences."""
    if not isinstance(example, Mapping):
        return ["example must be an object"]
    errs = []
    missing = [k for k in EXAMPLE_REQUIRED if k not in example]
    unknown = sorted(set(example) - set(EXAMPLE_REQUIRED)
                     - set(EXAMPLE_OPTIONAL))
    if missing:
        errs.append(f"example is missing {', '.join(missing)}")
    if unknown:
        errs.append(f"example has unknown fields {', '.join(unknown)}")
    side = example.get("street_side")
    if side is not None and side not in STREET_SIDES:
        errs.append(f"example.street_side must be one of "
                    f"{', '.join(STREET_SIDES)}")
    outline = example.get("outline")
    if outline is not None and len(outline) < 3:
        errs.append("example.outline needs three corners or more")
    for feature in example.get("features") or []:
        kind = (feature or {}).get("kind")
        allowed = (EXAMPLE_POLYGONS.get(kind) or EXAMPLE_POINTS.get(kind)
                   or EXAMPLE_LINES.get(kind))
        if allowed is None:
            errs.append(f"example feature {kind!r} is not one of "
                        + ", ".join(sorted({**EXAMPLE_POLYGONS,
                                            **EXAMPLE_POINTS,
                                            **EXAMPLE_LINES})))
            continue
        extra = sorted(set(feature.get("props") or {}) - set(allowed))
        if extra:
            errs.append(f"example {kind} carries unknown properties "
                        f"{', '.join(extra)}")
        shape = ("ring" if kind in EXAMPLE_POLYGONS
                 else "points" if kind in EXAMPLE_LINES else "at")
        if shape == "points" and len(feature.get("points") or []) < 2:
            errs.append(f"example {kind} needs two points or more")
        elif shape not in feature:
            errs.append(f"example {kind} needs {shape!r}")
    return errs


def examples_errors(examples) -> list[str]:
    """What is wrong with a pack's other ``examples``, as sentences: each is
    an ``example`` block with its row's words, and no two share a key."""
    if not isinstance(examples, list):
        return ["examples must be a list"]
    errs, seen = [], set()
    for i, entry in enumerate(examples):
        if not isinstance(entry, Mapping):
            errs.append(f"examples[{i}] must be an object")
            continue
        missing = [k for k in EXAMPLE_ROW if not str(entry.get(k) or "")]
        if missing:
            errs.append(f"examples[{i}] is missing {', '.join(missing)}")
        key = str(entry.get("key") or "")
        if key and (not _KEY.match(key) or key in seen):
            errs.append(f"examples[{i}].key {key!r} must be [a-z_]+ and "
                        "used once")
        seen.add(key)
        errs.extend(f"examples[{i}]: {e}" for e in example_errors(
            {k: v for k, v in entry.items() if k not in EXAMPLE_ROW}))
    return errs


def _from_doc(doc: Mapping, folder: str) -> Region:
    area = doc["area"]
    return Region(
        key=doc["key"], name=doc["name"], short=doc["short"],
        province=doc["province"], centre=tuple(area["centre"]),
        radius_km=float(area["radius_km"]),
        min_collections=int(doc["local_flora"]["min_collections"]),
        ecoregion=doc["ecoregion"], map=dict(doc["map"]),
        address_search=dict(doc["address_search"]),
        climate=dict(doc["climate"]), nurseries=tuple(doc["nurseries"]),
        nursery_note=doc["nursery_note"], example=dict(doc["example"]),
        examples=tuple(dict(e) for e in doc.get("examples") or ()),
        defaults=dict(doc["defaults"]),
        communities=dict(doc.get("communities") or {}),
        overview=dict(doc.get("overview") or {}),
        elevation=dict(doc.get("elevation") or {}),
        scan=dict(doc.get("scan") or {}),
        fruit_trees={k: tuple(v) for k, v in
                     (doc.get("fruit_trees") or {}).items()},
        ground_prices=dict(doc.get("ground_prices") or {}), folder=folder)


def _data_dir() -> str:
    from src.resources import resource_path                  # noqa: PLC0415
    return resource_path("data")


_override: Optional[dict] = None
_default_override: Optional[str] = None


@functools.lru_cache(maxsize=1)
def _shipped() -> dict:
    root = os.path.join(_data_dir(), "regions")
    out = {}
    try:
        names = sorted(os.listdir(root))
    except OSError:
        return {}
    for name in names:
        folder = os.path.join(root, name)
        path = os.path.join(folder, "region.json")
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        errs = validate(doc, name)
        if errs:
            raise ValueError(f"data/regions/{name}/region.json: "
                             + "; ".join(errs))
        out[name] = _from_doc(doc, folder)
    return out


def regions() -> dict:
    """Every pack, validated, by key."""
    return dict(_override) if _override is not None else _shipped()


@functools.lru_cache(maxsize=1)
def _edition() -> dict:
    try:
        with open(os.path.join(_data_dir(), "edition.json"),
                  encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def feedback_address() -> str:
    """The address *Send Feedback* shows (FN-8, V3.31): ``data/edition.json``'s
    ``feedback_email``, a mailbox kept for the app and never a person's own.
    ``""`` until the owner names one, and the dialog then offers GitHub and
    the copied message only."""
    address = str(_edition().get("feedback_email") or "").strip()
    return address if "@" in address and " " not in address else ""


def default() -> Region:
    """The pack the app uses before a pin exists (``data/edition.json``)."""
    packs = regions()
    key = _default_override or _edition().get("default_region") or ""
    if key in packs:
        return packs[key]
    return packs[sorted(packs)[0]]


def set_regions(packs: Optional[dict], default_key: Optional[str] = None) -> None:
    """Tests: use ``packs`` (``{key: Region}``) instead of the shipped ones;
    ``None`` goes back to the files."""
    global _override, _default_override
    _override = None if packs is None else dict(packs)
    _default_override = default_key
    try:
        from src import native_here                          # noqa: PLC0415
        native_here.set_document(None)
    except Exception:                                      # noqa: BLE001
        pass


def from_doc(doc: Mapping, folder: str = "") -> Region:
    """A :class:`Region` from a manifest dict, validated (tests and tools)."""
    errs = validate(doc, doc.get("key", ""))
    if errs:
        raise ValueError("; ".join(errs))
    return _from_doc(doc, folder)


def flora_path(key: str) -> str:
    """The pack's derived list of native plants."""
    return os.path.join(_data_dir(), "regions", key, "local_flora.json")


def rulings_path(key: str) -> str:
    """The owner's yes/no rulings for the pack's list."""
    return os.path.join(_data_dir(), "regions", key, "local_flora_rulings.json")


def animal_records_path(key: str) -> str:
    """How often each animal is recorded near the pack's place and across its
    province (``src.fauna_fit``, V3.37)."""
    return os.path.join(_data_dir(), "regions", key, "animal_records.json")


def addresses_path(key: str, name: str) -> str:
    """The pack's own list of addresses (``src.address_book``, V5.13)."""
    return os.path.join(_data_dir(), "regions", key, os.path.basename(name))


def _distance(a, b) -> float:
    from src.local_flora import distance_km                  # noqa: PLC0415
    return distance_km(a, b)


def at(lat, lng) -> Optional[Region]:
    """The pack whose circle holds the point, or ``None``."""
    try:
        point = (float(lat), float(lng))
    except (TypeError, ValueError):
        return None
    for r in regions().values():
        if _distance(r.centre, point) <= r.radius_km:
            return r
    return None


def coverage(lat=None, lng=None) -> Coverage:
    """Where a pin is, as far as the app's knowledge goes (§4.5)."""
    try:
        point = (float(lat), float(lng))
    except (TypeError, ValueError):
        return Coverage(NO_PIN, None, "", default(), None)
    from src.site_fit import province_at                     # noqa: PLC0415
    nearest = min(regions().values(),
                  key=lambda r: _distance(r.centre, point))
    km = _distance(nearest.centre, point)
    province = province_at(*point)
    if km <= nearest.radius_km:
        return Coverage(REGION, nearest, province, nearest, km)
    return Coverage(PROVINCE if province else OUTSIDE, None, province,
                    nearest, km)


def for_site(site_config: Optional[Mapping]) -> Region:
    """The pack for a design: the one holding its pin, else the default."""
    sc = site_config or {}
    return at(sc.get("latitude"), sc.get("longitude")) or default()


_PROVINCE_NAMES = {"AB": "Alberta", "SK": "Saskatchewan"}


def message(cov: Coverage) -> str:
    """What Site Info and Plan My Yard say about where the pin is (§4.5)."""
    from src.branding import APP_NAME                        # noqa: PLC0415
    if cov.kind == NO_PIN:
        return ""
    if cov.kind == REGION:
        return f"{cov.region.name}."
    near = cov.nearest
    if cov.kind == PROVINCE:
        prov = _PROVINCE_NAMES.get(cov.province, cov.province)
        return (f"This pin is {round(cov.distance_km):d} km from "
                f"{near.short}, outside the area {APP_NAME} is set up for. "
                f"You can still plan here, but plants are chosen from "
                f"everything native to {prov}, and the nurseries and "
                f"planting dates are {near.short}'s.")
    return (f"This pin is outside Alberta and Saskatchewan. {APP_NAME} knows "
            f"the plants, climate and nurseries of the {near.name} only, so "
            "it can't suggest plants for this yard.")


def place_line(lat=None, lng=None) -> str:
    """What an export prints under its title for where the yard is (ED-5,
    EDF-2): the region's name inside a pack, the coordinates outside one,
    nothing with no pin. It had printed "Edmonton, Alberta" whatever the pin."""
    cov = coverage(lat, lng)
    if cov.kind == NO_PIN:
        return ""
    if cov.kind == REGION:
        prov = _PROVINCE_NAMES.get(cov.region.province, cov.region.province)
        return f"{cov.region.name}, {prov}"
    return f"{float(lat):.4f}, {float(lng):.4f}"
