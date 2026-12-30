"""
rust_hosts.py — junipers beside saskatoons (F169, V3.79).

Design principle P3 (relationships matter more than components) and P13 (a
planting has to be loved to survive) — see docs/DESIGN_PHILOSOPHY.md. Not
every edge between two species is one to want.

A juniper is the alternate host of the *Gymnosporangium* rusts that spot a
saskatoon's and a hawthorn's leaves and fruit: the rust spends one part of its
life on each, and its spores from a juniper's galls travel hundreds of metres.
So a yard cannot keep them apart by spacing (the companion table's "enemy"
pairs only push two plants a combined spacing apart), and a saskatoon whose
berries are spotted orange is a saskatoon a person pulls out. Found in V2.87,
when Rocky Mountain Juniper reached every changed yard beside a saskatoon.

The owner's answer to V3.77's decisions: **Plan My Yard never puts both in one
design; when the person places both, the design says why that is a risk.**

* :func:`part` runs before the plan is filled, and again after the shade,
  which may choose either: when the plan's plants and the person's own include
  both, the plan's plants of one side become a kind of the same layer, size and
  sun **where they stand** (as ``plan_shade`` trades a shaded plant), or are
  left out where nothing fits. The side traded is the juniper, because the
  saskatoon and the hawthorns are recorded as food for far more (their berries,
  their caterpillars), unless the person planted a juniper themselves and no
  saskatoon or hawthorn: then the plan's saskatoons and hawthorns go, since the
  person chose the juniper.
* :func:`refused` keeps the fill off the side the plan has ruled out, so what
  :func:`part` left out is planted again with something else (V5.25: it was
  the plan's last step, and what it took stayed bare).
* :func:`risk` is the sentence the Overview and the bar over the map say when
  the design holds both, whoever planted them. It never refuses (F198).

The two sides are genera, written once here. *Sorbus* (mountain-ash) and
*Malus* are rust hosts too and are not listed: the owner was asked about
saskatoons and hawthorns.

Qt-free.
"""

from __future__ import annotations

from typing import Callable, Iterable, Optional

JUNIPER, HOST = "juniper", "host"
#: The genera on each side.
GENERA = {JUNIPER: ("Juniperus",), HOST: ("Amelanchier", "Crataegus")}

#: Why the two do not go together, said once.
RISK = ("Junipers carry a rust that spots saskatoon and hawthorn leaves and "
        "berries, and its spores travel hundreds of metres, so one yard cannot "
        "keep them apart")


def side(row: Optional[dict]) -> str:
    """:data:`JUNIPER`, :data:`HOST` or ``""`` for a catalogue row."""
    genus = ((row or {}).get("scientific_name") or "").strip().split(" ")[0]
    for name, genera in GENERA.items():
        if genus in genera:
            return name
    return ""


def sides(rows: Iterable[dict]) -> set:
    return {s for s in (side(r) for r in rows or ()) if s}


def both(rows: Iterable[dict]) -> bool:
    return sides(rows) == {JUNIPER, HOST}


def names(rows: Iterable[dict], which: str) -> list:
    """The common names on one side, each once, in order."""
    return list(dict.fromkeys(
        (r.get("common_name") or "") for r in rows or ()
        if side(r) == which and r.get("common_name")))


def risk(rows: Iterable[dict]) -> str:
    """The sentence for a design holding both, or ``""``: "Common Juniper and
    Saskatoon Berry: junipers carry a rust ..."."""
    rows = list(rows or ())
    if not both(rows):
        return ""
    pair = names(rows, JUNIPER)[:1] + names(rows, HOST)[:1]
    return " and ".join(pair) + ": " + RISK[0].lower() + RISK[1:] + "."


def traded(person_rows: Iterable[dict]) -> str:
    """The side a plan does not plant, given the person's own plants: the
    hosts when the person has a juniper and no host, else the junipers."""
    have = sides(person_rows)
    return HOST if have == {JUNIPER} else JUNIPER


def _layer(row: dict) -> str:
    from src.substitution import _layer_of
    return _layer_of(row)


def _sun_ok(row: dict, original: dict) -> bool:
    """A replacement takes at least the shade the original was planted in."""
    from src.succession_engine import shade_ceiling
    if not (row.get("sun_requirement") or "").strip():
        return False
    return shade_ceiling(row.get("sun_requirement")) >= shade_ceiling(
        original.get("sun_requirement"))


def choose(original: dict, candidates: Iterable[dict], *,
           allowed: Optional[Callable] = None) -> Optional[dict]:
    """A kind to plant instead of ``original``: the first of ``candidates`` of
    its layer, on neither side, taking its sun, of a similar height
    (``plan_shade``'s rule) when one is, and ``allowed``."""
    from src.plan_shade import _fits_size
    layer = _layer(original)
    if not layer:
        return None
    for strict in (True, False):
        for row in candidates:
            if (row.get("id") == original.get("id") or side(row)
                    or _layer(row) != layer or not _sun_ok(row, original)):
                continue
            if strict and not _fits_size(row, original):
                continue
            if allowed is not None and not allowed(row):
                continue
            return row
    return None


#: What a traded plant's page says (``why_here``).
WHY = "Not a {what} here: " + RISK[0].lower() + RISK[1:]


def _stands(project, existing_features: Optional[list],
            get_plant: Optional[Callable]) -> tuple:
    """``(store, row_of, person, placed)``: the plan's store, a plant's row by
    its id, the rows of the person's own plants, and the plan's plants."""
    from src.project_store import ProjectStore
    if get_plant is None:
        from src.db.plants import get_plant
    rows: dict = {}

    def row_of(pid):
        if pid not in rows:
            rows[pid] = get_plant(pid) or {}
        return rows[pid]

    person = [row_of((f.get("properties") or {}).get("plant_id"))
              for f in existing_features or ()
              if (f.get("properties") or {}).get("plant_id") is not None]
    store = ProjectStore(project.as_dict())
    return store, row_of, person, [p for p in store.placed_plants
                                   if p.get("feature_id")]


def refused(project, existing_features: Optional[list],
            offered: Iterable[dict], *,
            get_plant: Optional[Callable] = None) -> set:
    """The ids among ``offered`` a plan may not add to what stands in the yard
    (V5.25, F551): the junipers once a saskatoon or a hawthorn does, and those
    once a juniper does and none of them. The fill plants the widest kinds
    first, and a creeping juniper is the widest it has: it planted 22 beside a
    hawthorn, :func:`part` took them out again, and a fifth of the bed was
    left bare."""
    _store, row_of, person, placed = _stands(project, existing_features,
                                             get_plant)
    there = sides(person + [row_of(p.get("plant_id")) for p in placed])
    if not there:
        return set()
    against = JUNIPER if HOST in there else HOST
    return {r["id"] for r in offered or () if side(r) == against}


def part(project, existing_features: Optional[list], pool: list, *,
         refuse: Optional[Callable] = None,
         get_plant: Optional[Callable] = None) -> dict:
    """Keep a plan from putting both sides in one design. ``project`` is the
    plan (a ``permadesign_api.Project``), ``existing_features`` the person's
    own design, ``pool`` the site's ranked list the plan drew from,
    ``refuse(lat, lng, row)`` the street band's rule. Returns ``{"traded":
    side, "swapped": {old: new}, "dropped": [names], "kept": [names]}``, or
    ``{}`` when nothing needed it; ``kept`` names the person's own plants
    when they hold both themselves."""
    from src.zoning import needs_standing_water
    store, row_of, person, placed = _stands(project, existing_features,
                                            get_plant)
    plan = [row_of(p.get("plant_id")) for p in placed]
    if not both(person + plan):
        return {}
    out: dict = {"traded": "", "swapped": {}, "dropped": [], "kept": []}
    if both(person):
        out["kept"] = names(person, JUNIPER)[:1] + names(person, HOST)[:1]
    which = traded(person)
    out["traded"] = which
    in_plan = [row_of(pid) for pid in dict.fromkeys(
        p.get("plant_id") for p in placed)]
    candidates = [r for r in in_plan + list(pool or []) if r.get("id")
                  and not needs_standing_water(r)]
    groups: dict = {}
    for p in placed:
        if side(row_of(p.get("plant_id"))) == which:
            groups.setdefault(p.get("plant_id"), []).append(p)
    what = "juniper" if which == JUNIPER else "saskatoon or hawthorn"
    for pid, members in groups.items():
        original = row_of(pid)

        def allowed(row, members=members):
            return refuse is None or not any(
                refuse(p["lat"], p["lng"], row) for p in members)
        new = choose(original, candidates, allowed=allowed)
        name = original.get("common_name") or ""
        if new is None:
            store.remove_plants_batch(
                [(p["plant_id"], p["lat"], p["lng"]) for p in members])
            out["dropped"].append(name)
            continue
        why = [WHY.format(what=what)]
        for p in members:
            store.change_species(p["feature_id"], new["id"],
                                 new.get("common_name") or "", why_here=why)
        out["swapped"][name] = new.get("common_name") or ""
    if not (out["swapped"] or out["dropped"] or out["kept"]):
        return {}
    return out
