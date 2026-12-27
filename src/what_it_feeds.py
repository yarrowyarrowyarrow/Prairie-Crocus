"""
what_it_feeds.py — who a design feeds, when, and what people can harvest from
it (V3.08).

Design principle P3 — see docs/DESIGN_PHILOSOPHY.md.

The owner's answer to the V3.05 surface audit merged three pages into one
"what it feeds" page: Analysis › Bees ("I do want a per species analysis but
not one limited to just bees") and Planning's Wildlife and Harvest calendars
("in such a way that it is clear and distinct what is human forage and what is
animal forage"). This module is the page's arithmetic, Qt-free:

  * :func:`animals_fed` — every animal the design's plants feed or shelter,
    from the edges layer (``src/db/relationships.py``), most plants first;
  * :func:`animal_plan` — one animal, any animal: which of the design's plants
    serve it and how, which others in the catalogue would, and the months it
    finds food here;
  * :func:`month_by_month` — the year in three groups a month, for pollinators,
    for birds and **for people**, kept apart because a harvest is not forage;
  * :func:`eaters_line` — one line for a planted species: what eats it, and
    when ("feeds 12: 5 bees, 4 butterflies and moths, 3 birds · flowers
    Jul–Aug · fruit Sep"), the owner's "what eats this when", from
    :func:`plant_food` (one plant) or :func:`together` (a community, each
    animal once).

**When an animal eats** is read off the plant, because the catalogue records the
plant's season and not the animal's: nectar and pollen when it flowers, fruit
and seed when it fruits, a larval host while it is in leaf (May to September
here), except a bee's host plant, which is a flower record. Shelter (a nest
site, cover) is not food and adds no months.
Nothing is inferred from taxonomy that the edges layer does not already say.
"""

from __future__ import annotations

from typing import Callable, Iterable, Optional

from src.habitat_score import GROWING_SEASON_MONTHS, parse_month_range
from src.poison_words import edible_parts

#: Edge kinds that are food, in the order a row names them.
FOOD_KINDS = ("nectar", "pollen", "larval_host", "fruit_food", "seed_food")
#: Edge kinds that are shelter.
SHELTER_KINDS = ("nesting", "cover")

#: How each kind reads after a plant's name ("Wild Bergamot: nectar, pollen").
#: ``larval_host`` depends on the animal: :func:`kind_words`.
KIND_WORDS = {
    "nectar": "nectar", "pollen": "pollen", "larval_host": "larval host",
    "fruit_food": "fruit", "seed_food": "seed", "nesting": "nest site",
    "cover": "cover",
}

#: ``larval_host`` for the groups where it means something narrower. A bee's
#: is a host record (GloBI's *hostOf*, from a specimen's label), the flowers it
#: was collected from, not a plant its young eat the leaves of.
_LARVAL_WORDS = {"lepidoptera": "caterpillar host", "bee": "host plant"}

#: The catalogue's animal groups, in the order the page lists them.
GROUPS = (
    ("bee", "bee", "bees"),
    ("lepidoptera", "butterfly or moth", "butterflies and moths"),
    ("bird", "bird", "birds"),
    ("other_insect", "other insect", "other insects"),
    ("mammal", "mammal", "mammals"),
)
_PLURAL = {taxon: plural for taxon, _one, plural in GROUPS}
_ONE = {taxon: one for taxon, one, _plural in GROUPS}

#: A caterpillar eats leaves: the months a host here is in leaf.
LEAF_MONTHS = (5, 6, 7, 8, 9)

MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _connect(connect: Optional[Callable]):
    if connect is not None:
        return connect()
    from src.db.plants import get_connection
    return get_connection()


def group_words(taxon: str, n: int) -> str:
    """'1 bee', '3 butterflies and moths'."""
    if n == 1:
        return f"1 {_ONE.get(taxon, 'animal')}"
    return f"{n} {_PLURAL.get(taxon, 'animals')}"


def span(months: Iterable[int]) -> str:
    """'Jul–Aug', 'May', 'Apr–May, Aug' — runs of months, in order."""
    ms = sorted({int(m) for m in months if 1 <= int(m) <= 12})
    if not ms:
        return ""
    runs, start, prev = [], ms[0], ms[0]
    for m in ms[1:]:
        if m != prev + 1:
            runs.append((start, prev))
            start = m
        prev = m
    runs.append((start, prev))
    return ", ".join(MONTH_ABBR[a - 1] if a == b
                     else f"{MONTH_ABBR[a - 1]}–{MONTH_ABBR[b - 1]}"
                     for a, b in runs)


def kind_words(kind: str, taxon: str = "") -> str:
    """How an edge reads for this animal: a butterfly's larval host is a
    caterpillar host, a bee's is a host plant, a beetle's or a fly's is a
    larval host."""
    if kind == "larval_host":
        return _LARVAL_WORDS.get(taxon, KIND_WORDS[kind])
    return KIND_WORDS.get(kind, kind)


def months_for(kind: str, bloom: Iterable[int], fruit: Iterable[int],
               taxon: str = "") -> set:
    """The months a plant is food of this ``kind``: its bloom for nectar and
    pollen (and for a bee's host plant, which is its flowers), its fruit for
    fruit and seed, its leaves for larvae that eat the plant; none for
    shelter, which is not food."""
    if kind in ("nectar", "pollen") or (kind == "larval_host"
                                        and taxon == "bee"):
        return set(bloom)
    if kind in ("fruit_food", "seed_food"):
        return set(fruit)
    if kind == "larval_host":
        return set(LEAF_MONTHS)
    return set()


# ── Who is out in a month: one rule (V4.06, the owner's YD19) ───────────────
# The Design tab's *Through the year*, the 3D view's *In this garden* and the
# animals the 3D view draws all ask :func:`out_in`. Before V4.06 the tab asked
# only the plant (it named a Monarch at Smooth Aster in October, two months
# after its last flight) and the 3D view only the animal (birds had no season,
# so a Ruby-throated Hummingbird sipped nectar in January).

#: An animal with no season of its own on record is about April to October:
#: absence of a season is not evidence of a winter one (P9). The 3D view's
#: rule for an insect since V2.63; everyone's since V4.06.
WARM_MONTHS = frozenset(range(4, 11))


def animal_seasons() -> dict:
    """``{fauna_id: frozenset(months)}``: each animal's own recorded season,
    a bee's, butterfly's or moth's flight season and a bird's season (schema
    v111). Read once per answer, never once per animal. Empty when the
    catalogue cannot be read, which leaves everyone to the warm months."""
    try:
        from src.db.fauna import (bee_flight_seasons, bird_seasons,
                                  lep_activity_seasons)
        out = {}
        for fid, text in bee_flight_seasons().items():
            months = frozenset(parse_month_range(text or ""))
            if months:
                out[fid] = months
        for fid, (_activity, text) in lep_activity_seasons().items():
            months = frozenset(parse_month_range(text or ""))
            if months:
                out[fid] = months
        out.update(bird_seasons())
        return out
    except Exception:                                      # noqa: BLE001
        return {}


def own_months(fauna_id, seasons: dict) -> frozenset:
    """The months an animal is about: its own season, else the warm months."""
    return seasons.get(fauna_id) or WARM_MONTHS


def held_months(fruit: Iterable[int], held_until) -> set:
    """The months a plant's fruit hangs on after it ripens, through
    ``fruit_held_until`` (schema v104), across the new year: Highbush
    Cranberry fruits August to October and holds to March, so November to
    March. Nothing when nothing is held or no fruiting is recorded."""
    fruit = set(fruit or ())
    try:
        m = int(held_until or 0)
    except (TypeError, ValueError):
        return set()
    if not fruit or not 1 <= m <= 12:
        return set()
    out: set = set()
    while m not in fruit and len(out) < 12:
        out.add(m)
        m = 12 if m == 1 else m - 1
    return out if len(out) < 12 else set()


def out_in(kind: str, bloom: Iterable[int], fruit: Iterable[int],
           taxon: str = "", own: Iterable[int] = WARM_MONTHS, *,
           adults: bool = False, held: Iterable[int] = ()) -> set:
    """The months an animal is at a plant for this ``kind``: the plant's
    months for it (:func:`months_for`) within the animal's own (``own``, from
    :func:`own_months`).

    Fruit still hanging after it ripens (``held``, from :func:`held_months`)
    is fruit to eat, so a Bohemian Waxwing, about October to April, is at a
    Highbush Cranberry all winter. A caterpillar on its host eats the leaves
    whatever months its parents fly, so a host's leaf months are the answer
    for it; ``adults=True`` asks about the adult instead, as the 3D view,
    which draws the adult, does. A bee's host plant is its flowers, which the
    adult provisions. Shelter (a nest site, cover) is not food: the animal
    uses it while it is about."""
    own = set(own or WARM_MONTHS)
    if kind in SHELTER_KINDS:
        return own
    months = months_for(kind, bloom, fruit, taxon)
    if kind == "fruit_food":
        months |= set(held or ())
    if kind == "larval_host" and taxon != "bee" and not adults:
        return months
    return months & own


def _months_of(p: dict) -> dict:
    """A plant row's ``{"bloom", "fruit", "held"}`` months, the one reading
    of when a plant is food that :func:`out_in`'s callers share."""
    fruit = parse_month_range(p.get("fruit_period") or "")
    return {"bloom": parse_month_range(p.get("bloom_period") or ""),
            "fruit": fruit,
            "held": sorted(held_months(fruit, p.get("fruit_held_until")))}


def plant_months(plant_ids: Iterable[int], *,
                 connect: Optional[Callable] = None) -> dict:
    """``{plant_id: {"bloom": [m…], "fruit": [m…], "held": [m…]}}``: when
    each plant flowers and fruits, and holds its fruit after, by the
    catalogue's own periods (the 3D scene's bloom window falls back to summer
    to draw a flower that has no record; this does not)."""
    return {pid: _months_of(p)
            for pid, p in _plant_rows(plant_ids, connect).items()}


def _plant_rows(plant_ids, connect) -> dict:
    ids = sorted({int(p) for p in plant_ids})
    if not ids:
        return {}
    conn = _connect(connect)
    try:
        ph = ",".join("?" * len(ids))
        rows = conn.execute(
            f"SELECT id, common_name, scientific_name, plant_type, flower_form, "
            f"bloom_period, fruit_period, fruit_held_until, edible_parts, "
            f"toxicity_humans, native_provinces "
            f"FROM plants "
            f"WHERE id IN ({ph})",
            ids).fetchall()
        return {r["id"]: dict(r) for r in rows}
    finally:
        conn.close()


def _fauna_rows(fauna_ids, connect) -> dict:
    ids = sorted({int(f) for f in fauna_ids})
    if not ids:
        return {}
    conn = _connect(connect)
    try:
        ph = ",".join("?" * len(ids))
        rows = conn.execute(
            f"SELECT id, common_name, scientific_name, taxon, icon "
            f"FROM fauna WHERE id IN ({ph})", ids).fetchall()
        return {r["id"]: dict(r) for r in rows}
    finally:
        conn.close()


def _animal_edges(plant_ids, connect) -> list:
    from src.db import relationships
    return [e for e in relationships.edges_among(
                plant_ids, kinds=FOOD_KINDS + SHELTER_KINDS,
                include_derived=False, connect=connect)
            if e.b_type == "fauna"]


def animals_fed(plant_ids: Iterable[int], *,
                connect: Optional[Callable] = None) -> list[dict]:
    """Every animal the plants feed or shelter: ``[{fauna_id, name,
    scientific_name, taxon, icon, plants: {plant_id: [kinds]}, food: bool}]``,
    most plants first, then by name. ``food`` is False for an animal the design
    only shelters."""
    by_animal: dict = {}
    for e in _animal_edges(plant_ids, connect):
        kinds = by_animal.setdefault(e.b_id, {}).setdefault(e.a_id, [])
        if e.kind not in kinds:
            kinds.append(e.kind)
    fauna = _fauna_rows(by_animal, connect)
    out = []
    for fid, plants in by_animal.items():
        row = fauna.get(fid)
        if row is None:
            continue
        out.append({
            "fauna_id": fid, "name": row["common_name"],
            "scientific_name": row["scientific_name"], "taxon": row["taxon"],
            "icon": row.get("icon") or "",
            "plants": plants,
            "food": any(k in FOOD_KINDS for ks in plants.values() for k in ks),
        })
    out.sort(key=lambda a: (-len(a["plants"]), a["name"].lower()))
    return out


def animal_plan(fauna_id: int, plant_ids: Iterable[int], *,
                elsewhere: int = 8,
                connect: Optional[Callable] = None) -> dict:
    """One animal against one design.

    ``{fauna: row, here: [{plant_id, name, kinds}], elsewhere: [...],
    months_here: [m…], gaps: [m…], no_host: bool}``: the design's plants that
    serve it and how, up to ``elsewhere`` catalogue plants that would (food
    first, a butterfly's or moth's caterpillar hosts first among them,
    documented records before derived ones, then the plants recorded as food
    for the most animals), the months it finds food here, the
    growing-season months it does not, and, for a butterfly or moth, whether
    the design lacks the caterpillar host it needs while the catalogue has
    one. :func:`animal_plans` for one animal: one answer, wherever it is
    asked."""
    return animal_plans([fauna_id], plant_ids, elsewhere=elsewhere,
                        connect=connect).get(int(fauna_id), {})


def animal_plans(fauna_ids: Iterable[int], plant_ids: Iterable[int], *,
                 elsewhere: int = 8, prefer: Iterable[int] = (),
                 province: str = "", would: int = 0,
                 counts_native: Optional[Callable] = None,
                 connect: Optional[Callable] = None) -> dict:
    """:func:`animal_plan` for many animals at once (V3.39): ``{fauna_id:
    plan}``, from four queries however many animals, because a walk's card
    data covers every animal its plants are recorded with, four hundred and
    more, and is rebuilt on every edit.

    ``prefer`` puts those plants first among a plan's elsewhere after food
    (the walk offers its own community's plants); ``province`` keeps the
    elsewhere to plants native there (the walks are Alberta's), and
    ``counts_native`` (``design_native.rule``) keeps it to the design's own
    natives where it is given.

    ``would`` (V4.09, F335): each plan also says, for each of its ``gaps``,
    up to that many plants not in the design that would feed it then by the
    one rule (:func:`out_in`), as ``would: {month: [plant_id…]}`` with
    ``would_names: {plant_id: name}``: the plants
    that would fill the most of its gaps first, then the documented records,
    the plants recorded as food for the most animals, and the name."""
    present = {int(p) for p in plant_ids}
    preferred = {int(p) for p in prefer}
    fids = sorted({int(f) for f in fauna_ids})
    if not fids:
        return {}
    kinds = FOOD_KINDS + SHELTER_KINDS
    conn = _connect(connect)
    try:
        fph = ",".join("?" * len(fids))
        frows = conn.execute(
            f"SELECT id, common_name, scientific_name, taxon, icon, "
            f"description FROM fauna WHERE id IN ({fph})", fids).fetchall()
        kph = ",".join("?" * len(kinds))
        rows = conn.execute(
            f"SELECT kind, a_id, b_id, evidence FROM relationship_edges "
            f"WHERE b_type = 'fauna' AND b_id IN ({fph}) AND kind IN ({kph})",
            [*fids, *kinds]).fetchall()
        food_ph = ",".join("?" * len(FOOD_KINDS))
        fed = {r[0]: r[1] for r in conn.execute(
            f"SELECT a_id, COUNT(DISTINCT b_id) FROM relationship_edges "
            f"WHERE b_type = 'fauna' AND kind IN ({food_ph}) "
            f"AND COALESCE(evidence, '') != 'derived' GROUP BY a_id",
            list(FOOD_KINDS)).fetchall()}
    finally:
        conn.close()
    edges: dict = {}
    documented: dict = {}
    for r in rows:
        ks = edges.setdefault(r["b_id"], {}).setdefault(r["a_id"], [])
        if r["kind"] not in ks:
            ks.append(r["kind"])
        if (r["evidence"] or "") != "derived":
            documented.setdefault(r["b_id"], set()).add(r["a_id"])
    plants = _plant_rows({pid for by in edges.values() for pid in by},
                         connect)
    order = {k: i for i, k in enumerate(kinds)}
    seasons = animal_seasons()
    native_memo: dict = {}
    months_memo: dict = {}

    def months_of(pid):
        # Each plant's months parsed once a call, not once an animal it feeds
        # (V4.23): the design's cards plan for hundreds of animals at once,
        # and the same plants' periods were parsed for each of them.
        if pid not in months_memo:
            months_memo[pid] = _months_of(plants.get(pid) or {})
        return months_memo[pid]

    out = {}
    for frow in frows:
        fid = frow["id"]
        by_plant = edges.get(fid, {})
        docs = documented.get(fid, set())

        def entry(pid):
            p = plants.get(pid) or {}
            return {"plant_id": pid, "name": p.get("common_name", f"#{pid}"),
                    "kinds": sorted(by_plant[pid], key=order.get)}

        def native(pid):
            if pid not in native_memo:
                row = plants.get(pid) or {}
                ok = True
                if counts_native is not None:
                    ok = bool(row) and bool(counts_native(row))
                if ok and province:
                    have = row.get("native_provinces") or ""
                    ok = province in [v.strip() for v in str(have).split(",")]
                native_memo[pid] = ok
            return native_memo[pid]

        here = sorted((entry(pid) for pid in by_plant if pid in present),
                      key=lambda e: e["name"].lower())
        others = [entry(pid) for pid in by_plant
                  if pid not in present and native(pid)]
        # A butterfly's or moth's caterpillar host first: the plant it
        # relies on, where a nectar plant is one of many (V3.39).
        host_first = frow["taxon"] == "lepidoptera"
        others.sort(key=lambda e: (
            not any(k in FOOD_KINDS for k in e["kinds"]),
            host_first and "larval_host" not in e["kinds"],
            e["plant_id"] not in preferred,
            e["plant_id"] not in docs,
            -fed.get(e["plant_id"], 0),
            e["name"].lower()))
        # The months it finds food here by the one rule (V4.06): the plant's
        # months within its own, so a gap is a month it is about and finds
        # nothing, never a month it is not here at all.
        own = own_months(fid, seasons)
        months: set = set()
        for e in here:
            f = months_of(e["plant_id"])
            for k in e["kinds"]:
                if k in FOOD_KINDS:
                    months |= out_in(k, f["bloom"], f["fruit"], frow["taxon"],
                                     own, held=f["held"])
        gaps = ([m for m in GROWING_SEASON_MONTHS
                 if m in own and m not in months] if here else [])
        hosts_here = any("larval_host" in e["kinds"] for e in here)
        hosts_known = any("larval_host" in ks for ks in by_plant.values())
        out[fid] = {
            "fauna": dict(frow), "here": here,
            "elsewhere": others[:elsewhere],
            "elsewhere_total": len(others), "months_here": sorted(months),
            "gaps": gaps,
            "no_host": (frow["taxon"] == "lepidoptera" and hosts_known
                        and not hosts_here),
        }
        if would and gaps:
            out[fid]["would"] = _would_feed(others, gaps, plants, frow["taxon"],
                                            own, would, months_of=months_of)
            out[fid]["would_names"] = {
                pid: (plants.get(pid) or {}).get("common_name") or ""
                for ids in out[fid]["would"].values() for pid in ids}
    return out


def _would_feed(others: list, gaps: list, plants: dict, taxon: str,
                own: Iterable[int], limit: int, *,
                months_of: Optional[Callable] = None) -> dict:
    """``{month: [plant_id…]}`` for each gap month: up to ``limit`` of
    ``others`` (the plants it uses that are not in the design, already
    native and already in :func:`animal_plans`' order) that would feed it in
    that month by :func:`out_in`. A plant with no recorded period feeds it in
    no month: the scene's summer fallback is a drawing, not a record (P9).
    ``months_of(plant_id)`` is :func:`animal_plans`' memo of
    :func:`_months_of` (V4.23); without it each plant is read from ``plants``."""
    if months_of is None:
        def months_of(pid):
            return _months_of(plants.get(pid) or {})
    feeds = []
    for e in others:
        f = months_of(e["plant_id"])
        months: set = set()
        for k in e["kinds"]:
            if k in FOOD_KINDS:
                months |= out_in(k, f["bloom"], f["fruit"], taxon, own,
                                 held=f["held"])
        hit = months & set(gaps)
        if hit:
            feeds.append((e["plant_id"], hit))
    # Python's sort is stable: within the same number of gaps filled, the
    # plan's own order stands.
    feeds.sort(key=lambda t: -len(t[1]))
    return {m: [pid for pid, hit in feeds if m in hit][:limit] for m in gaps}


def month_by_month(plant_ids: Iterable[int], *,
                   connect: Optional[Callable] = None) -> dict:
    """The year for one design, each month in three groups kept apart:
    ``{"months": [{month, pollinators: [names], birds: [names],
    people: [(name, part)]}], "gaps": [m…]}``.

    *Pollinators* are the plants in flower whose flowers are forage (a grass,
    sedge or rush flowers for the wind, ``forage_calendar.is_pollinator_forage``);
    *birds* the plants in fruit; *people* the plants with an edible part
    recorded, in their harvest months (the planting calendar's where it has
    them, else the fruit period). ``gaps`` are the growing-season months with
    no pollinator bloom."""
    from src.forage_calendar import is_pollinator_forage
    plants = _plant_rows(plant_ids, connect)
    harvest: dict = {}
    if plants:
        conn = _connect(connect)
        try:
            ph = ",".join("?" * len(plants))
            for r in conn.execute(
                    f"SELECT plant_id, month FROM planting_calendar "
                    f"WHERE status = 'harvest' AND plant_id IN ({ph})",
                    sorted(plants)):
                harvest.setdefault(r["plant_id"], set()).add(r["month"])
        except Exception:                                  # noqa: BLE001
            harvest = {}
        finally:
            conn.close()
    months = [{"month": m, "pollinators": [], "birds": [], "people": []}
              for m in range(1, 13)]
    for pid, p in plants.items():
        name = p["common_name"]
        bloom = parse_month_range(p.get("bloom_period") or "")
        fruit = parse_month_range(p.get("fruit_period") or "")
        if bloom and is_pollinator_forage(p):
            for m in bloom:
                months[m - 1]["pollinators"].append(name)
        for m in fruit:
            months[m - 1]["birds"].append(name)
        part = ", ".join(edible_parts(p))
        if part:
            for m in sorted(harvest.get(pid) or fruit):
                months[m - 1]["people"].append((name, part))
    for month in months:
        month["pollinators"] = sorted(set(month["pollinators"]), key=str.lower)
        month["birds"] = sorted(set(month["birds"]), key=str.lower)
        month["people"] = sorted(set(month["people"]),
                                 key=lambda np: np[0].lower())
    gaps = [m for m in GROWING_SEASON_MONTHS
            if not months[m - 1]["pollinators"]]
    return {"months": months, "gaps": gaps}


def plant_food(plant_ids: Iterable[int], *,
               connect: Optional[Callable] = None) -> dict:
    """``{plant_id: {"animals": {taxon: n}, "bloom": [m…], "fruit": [m…],
    "held": [m…]}}``: for each plant, how many animals of each group it feeds
    (food edges only), when it flowers and fruits, and the months its fruit
    hangs on after (:func:`held_months`)."""
    plants = _plant_rows(plant_ids, connect)
    out = {pid: {"animals": {}, **_months_of(p)} for pid, p in plants.items()}
    fed: dict = {}
    for e in _animal_edges(plants, connect):
        if e.kind in FOOD_KINDS:
            fed.setdefault(e.a_id, set()).add(e.b_id)
    fauna = _fauna_rows({f for fs in fed.values() for f in fs}, connect)
    for pid, fids in fed.items():
        if pid not in out:
            continue
        counts: dict = {}
        for fid in fids:
            taxon = (fauna.get(fid) or {}).get("taxon")
            if taxon:
                counts[taxon] = counts.get(taxon, 0) + 1
        out[pid]["animals"] = counts
    return out


def together(plant_ids: Iterable[int], *,
             connect: Optional[Callable] = None) -> dict:
    """What a group of plants feeds between them, in :func:`plant_food`'s
    shape: each animal counted once however many members feed it, and the
    months any member flowers or fruits. A community's line on Planted."""
    plants = _plant_rows(plant_ids, connect)
    bloom: set = set()
    fruit: set = set()
    for p in plants.values():
        bloom.update(parse_month_range(p.get("bloom_period") or ""))
        fruit.update(parse_month_range(p.get("fruit_period") or ""))
    fed = {e.b_id for e in _animal_edges(plants, connect)
           if e.kind in FOOD_KINDS}
    counts: dict = {}
    for row in _fauna_rows(fed, connect).values():
        taxon = row.get("taxon")
        if taxon:
            counts[taxon] = counts.get(taxon, 0) + 1
    return {"animals": counts, "bloom": sorted(bloom), "fruit": sorted(fruit)}


def eaters_line(food: dict) -> str:
    """'flowers Jul–Aug · fruit Sep · food for 12 kinds: 5 bees, 4
    butterflies and moths, 3 birds'; the months first since V3.55 (the
    owner: when it flowers and fruits is "more useful than seeing the number
    of species they provide for"). Food, as recorded, not "feeds": the records say an
    animal was seen eating it somewhere in two provinces (V3.20, OV-5). A plant with nothing recorded says so ("no animal recorded"),
    which is a gap in the data more often than a fact about the plant (P9)."""
    counts = food.get("animals") or {}
    total = sum(counts.values())
    parts = []
    if food.get("bloom"):
        parts.append(f"flowers {span(food['bloom'])}")
    if food.get("fruit"):
        parts.append(f"fruit {span(food['fruit'])}")
    if total:
        groups = ", ".join(group_words(t, counts[t])
                           for t, _one, _plural in GROUPS if counts.get(t))
        parts.append(f"food for {total} kind{'s' if total != 1 else ''}: "
                     f"{groups}")
    else:
        parts.append("no animal recorded")
    return " · ".join(parts)


# ── One wildlife count (V3.20, OV-5) ────────────────────────────────────────
# The Report card counted every animal with any record on the design's plants
# (food or shelter, ``HabitatScore.fauna_by_taxon``) and called them "wildlife
# species supported"; Food counted food edges. One design read 263 on one and
# 271 on the other (OVF-4), and "supported" claims more than a record of an
# animal eating a plant somewhere in Alberta or Saskatchewan can (R15). Every
# page now counts food edges, here, and says "recorded as food for".

# ── By the yard (F190, V3.79) ───────────────────────────────────────────────
# The owner's answer to V3.77's decisions: the count takes only the animals
# recorded near the yard, plus those too thinly recorded to tell
# (``fauna_fit``'s *here* and *unrecorded*, the ones the 3D draws). A
# ptarmigan recorded on bearberry in the mountains is no longer one of an
# Edmonton yard's "kinds". Outside every region pack the app has no counts and
# borrows none, so every animal counts, as before.

_PIN = object()


def yard_records(lat=None, lng=None):
    """The region pack's animal counts for a yard (``fauna_fit.for_point``:
    the default pack with no pin), or ``None`` outside every pack."""
    try:
        from src import fauna_fit
        return fauna_fit.for_point(lat, lng)
    except Exception:                                      # noqa: BLE001
        return None


def counted(records, animal: dict) -> bool:
    """Whether an animal counts toward "recorded as food for N kinds" for a
    yard with ``records`` (:func:`yard_records`)."""
    if records is None:
        return True
    from src.fauna_fit import DRAWN
    return records.band(animal.get("scientific_name") or "") in DRAWN


def counted_ids(records, connect: Optional[Callable] = None):
    """The catalogue's fauna ids :func:`counted` for ``records``, or ``None``
    when every animal counts (no pack)."""
    if records is None:
        return None
    conn = _connect(connect)
    try:
        return {fid for fid, sci in conn.execute(
                    "SELECT id, scientific_name FROM fauna")
                if counted(records, {"scientific_name": sci})}
    finally:
        conn.close()


def food_counts(plant_ids: Iterable[int], *, lat=None, lng=None,
                records=_PIN, connect: Optional[Callable] = None) -> dict:
    """``{taxon: n}``: the animals these plants are recorded as food for, each
    counted once, in :data:`GROUPS` order, for a yard at ``lat, lng`` (or with
    the ``records`` already looked up): only animals :func:`counted` there.
    Shelter alone does not count."""
    if records is _PIN:
        records = yard_records(lat, lng)
    counts: dict = {}
    for animal in animals_fed(plant_ids, connect=connect):
        if animal["food"] and counted(records, animal):
            counts[animal["taxon"]] = counts.get(animal["taxon"], 0) + 1
    order = [t for t, _one, _plural in GROUPS]
    return dict(sorted(counts.items(),
                       key=lambda kv: (order.index(kv[0]) if kv[0] in order
                                       else len(order), kv[0])))


def food_words(counts: dict) -> str:
    """'recorded as food for 559 kinds of wildlife', or ``""`` for none."""
    total = sum((counts or {}).values())
    if not total:
        return ""
    return f"recorded as food for {total} kind{'s' if total != 1 else ''} " \
           "of wildlife"
