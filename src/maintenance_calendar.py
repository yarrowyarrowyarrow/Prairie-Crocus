"""
maintenance_calendar.py — what this design asks of you, year by year (F42).

Design principle P4 (time is the most undervalued design variable — the whole
point of a native planting is that the work *falls*, and a calendar that hides
that curve sells the design short) and P9 (ranges, never false precision — hours
here are estimates with a stated spread, not a quote) — see
docs/DESIGN_PHILOSOPHY.md.

Two things this says that a generic garden calendar does not.

**Year one is the one that kills plantings, and it is about water.** Not
fertiliser, not pruning — deep weekly watering through the first summer while
roots go down. Native plantings fail overwhelmingly in their first season, to
owners who were told natives need no water and took that to mean *never*, rather
than *not once established*.

**Cut back in spring, not fall.** The tidy-up-in-October reflex removes exactly
the overwintering habitat the rest of this app spends its time modelling: stem-
nesting bees inside hollow and pithy stems, lepidoptera eggs and pupae on and
under standing growth, seed heads for winter birds. The calendar says why, and
names the species in *your* design it applies to.

The hour figures are Design › Over time's hours too (it calls
:func:`build_maintenance_calendar` and :func:`year1_by_type`), so the two
surfaces cannot drift into quoting different numbers for the same design.
Since V3.80 they come from the bed's ground, not the plant count (the block
below says what they were set against).

Qt-free, dependency-injectable, JSON-serialisable.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Callable, Optional

from src import succession

# ── The shared effort model ──────────────────────────────────────────────────
# Hours from the ground, not the plant count (V3.80; the owner chose it, docs/
# plans/V3.80-more-kinds-fewer-plants.md). Until V3.80 a plant cost hours by
# its type (a wildflower 1.5 h a year, twice that in year 1), a figure from the
# early permaculture Effort tab that no source backed: 80 m² of beds read 680 to
# 1,400 hours in the first year, and every plant the Overview asked for to fill
# the gaps added hours, where filling the gaps is what takes the weeding away.
#
# Now the work is the bed's: weeding and mulching its bare ground, cutting back
# and editing what the plants cover, a weekly soak through the first summer,
# and putting the plants in. Every rate is an estimate, stated here, and the
# result keeps its ±35% spread. What the rates were set against, none of them
# a measured study (none was found):
#
#   * Diblik, *The Know Maintenance Perennial Garden* (Timber Press, 2014): a
#     planted module takes 15 to 25 minutes every two weeks once established.
#   * The rule of thumb in North American garden writing: about an hour a
#     month per 100 sq ft (9.3 m²) of perennial bed through the season.
#   * A UK designer's comparison: 18 to 25 hours a year for 30 m² of
#     plant-community border, 38 to 45 for a traditional one.
#
# They put an established, filled-in bed at about 0.3 to 0.8 hours per m² a
# year; a native one, cut back once in spring, at the low end. The first year is
# about twice the established figure on bare ground, as every native-planting
# guide says, because the weeds have the ground until the plants close over it.

#: Hours a year per m² the plants have covered: the spring cut-back, editing,
#: a walk round. A cultivated plant (not native here) is deadheaded, divided
#: and watered, and keeps costing about three times as much.
COVERED_RATE = {"native": 0.2, "cultivated": 0.6}
#: Hours a year per m² of bare bed, by band: weeding and topping up mulch.
BARE_RATE = {"establish": 1.0, "fill": 0.6, "close": 0.45, "mature": 0.4}
#: How far the plants have grown into the cover they will have once grown, by
#: band: about a third in the first summer, nearly all of it by year 5.
GROWN_SHARE = {"establish": 0.3, "fill": 0.7, "close": 1.0, "mature": 1.0}
#: The first summer's weekly deep soak, hours per m² of bed for the season:
#: about 15 seconds a m² a week, by hose or can, for 22 weeks.
WATER_RATE = 0.1
#: Minutes to put one plant in, by type: a plug or a small pot a few minutes,
#: a shrub's hole more, a tree's most. Year 1 only.
PLANTING_MINUTES = {"tree": 45.0, "shrub": 20.0, "vine": 15.0}
PLANTING_MINUTES_DEFAULT = 5.0
#: The bare ground counted is at most this many times what the plants will
#: cover once grown: five plants in a 600 m² outline are not 595 m² of beds to
#: weed, and the Overview says so in its cover line.
MAX_BARE_PER_COVERED = 3.0

#: An estimate is a spread, not a figure. ±35% is wide enough to be honest about
#: how much this varies with the weather, the weeds and the gardener.
_HOURS_SPREAD = 0.35


def ground_of(project: dict, *, get_plant=None) -> Optional[dict]:
    """``{"area_m2", "covered_m2"}``: the planting area and what the placed
    plants cover once grown, as Design › Overview measures them
    (``yard_overview.cover``), or ``None`` with no area or no shapely; the
    hours then take the plants' own grown spread as their ground. ``gravel``
    and ``chips`` say whether any of the ground is under either, paths
    included (V5.22, ``loose_ground``)."""
    try:
        from src.yard_overview import cover                    # noqa: PLC0415
        c = cover(project or {}, get_plant=get_plant)
    except ImportError:
        return None
    if not c:
        return None
    from src import loose_ground                              # noqa: PLC0415
    laid = loose_ground.of(project, get_plant=get_plant)
    return {"area_m2": float(c["area_m2"]),
            "covered_m2": float(c["covered_m2"]),
            "gravel": laid.of(loose_ground.GRAVEL)[1] > 0,
            "chips": laid.of(loose_ground.WOOD_CHIPS)[1] > 0}


#: Gravel is not topped up, and is not left: what falls on it feeds seedlings.
GRAVEL_CARE = (4, "Lift the leaves off the gravel, rake it level and pull the "
                  "seedlings")
#: Asked only where there are wood chips to top up (V5.22).
_TOP_UP = ("Top the mulch up if it has thinned, keeping it off the stems.",
           "Top up mulch every 2–3 years, or let leaf litter take over the "
           "job.")
_CHECK_MULCH = " Check mulch depth."


# ── The bands ────────────────────────────────────────────────────────────────
# Year ranges chosen to line up with succession.restoration_stage, so the
# calendar and the 3D year slider tell the same story about the same years.

_BANDS = (
    {
        "key": "establish", "years": (1, 1), "label": "Year 1",
        "headline": "Establishment — the year that decides it",
        "tasks": (
            "Water DEEPLY once a week through the first summer — about 15–20 mm "
            "at a time, at the base, not a daily sprinkle. This is the single "
            "thing that decides whether a native planting survives; \"natives "
            "don't need water\" is true of an established planting and false of "
            "a new one.",
            "Weed hard and often. Young natives are slower than the weed seed "
            "bank you just exposed; the first two seasons are when you win or "
            "lose that race.",
            _TOP_UP[0],
            "Do not fertilise. It feeds the weeds and makes the natives leggy.",
            "Walk it monthly and write down what you see — Site → Notes. "
            "Year-one observations are the most useful ones you will ever take.",
        ),
    },
    {
        "key": "fill", "years": (2, 4), "label": "Years 2–4",
        "headline": "Filling in — taper the water, keep weeding",
        "tasks": (
            "Water only in a genuine drought, and deeply when you do. By the "
            "end of year 3 most of this should be on its own.",
            "Keep weeding, but less: as the planting closes up, the gaps for "
            "weeds close with it.",
            _TOP_UP[1],
            "Cut back in SPRING, not fall — see the note below.",
            "Expect gaps and losses. Replace from the same species list rather "
            "than substituting; a hole that fills itself is the design working.",
        ),
    },
    {
        "key": "close", "years": (5, 9), "label": "Years 5–9",
        "headline": "Editing, not maintaining",
        "tasks": (
            "No irrigation in a normal year.",
            "Cut back the herbaceous layer in spring, in patches rather than "
            "all at once, so something is always standing.",
            "Thin or prune woody plants only where they crowd a path or a "
            "window — the crowding between plants is the design.",
            "Edit the self-seeders: this is when the plants start deciding the "
            "layout, and your job becomes choosing which volunteers to keep.",
        ),
    },
    {
        "key": "mature", "years": (10, None), "label": "Year 10+",
        "headline": "Grown in — mostly watching",
        "tasks": (
            "An annual spring cut-back and a walk-through is close to the whole "
            "job.",
            "No water, no fertiliser, no mulch except where you disturb the "
            "ground.",
            "Keep taking notes. By now the planting knows things about your "
            "site that the app doesn't.",
        ),
    },
)

#: The first season, month by month, for the app's Alberta / prairie range.
#: Deliberately coarse — a frost date is not a calendar entry (P9).
_FIRST_YEAR_MONTHS = (
    (5, "Plant after your last frost date; water each plant in as you go."),
    (6, "Weekly deep watering begins. Weed weekly — small weeds pull easy."),
    (7, "Keep watering weekly through the heat." + _CHECK_MULCH),
    (8, "Keep watering. Note what is flowering and what isn't."),
    (9, "Taper watering as nights cool. Last good month for planting woody "
        "stock."),
    (10, "Water everything deeply once before freeze-up, then stop."),
    (11, "LEAVE THE STEMS STANDING. Do not tidy. See the overwintering note."),
)

def structure_care(structures) -> list:
    """``[{"month", "task"}]``: the yearly jobs of the habitat features in
    ``structures`` (definitions or ids), each once, by month (F256, V3.79;
    each kind's ``care`` in ``src/yard_kinds.py``: a bee hotel's fresh tubes,
    the owner's "note ... about yearly cleaning")."""
    from src import fruit_trees                              # noqa: PLC0415
    from src.yard_kinds import habitat_care                  # noqa: PLC0415
    jobs = dict(habitat_care(), **fruit_trees.care())
    seen, out = set(), []
    for s in structures or ():
        sid = s if isinstance(s, str) else ((s or {}).get("id")
                                            or (s or {}).get("struct_id"))
        if sid in jobs and sid not in seen:
            seen.add(sid)
            month, task = jobs[sid]
            out.append({"month": month, "task": task})
    return sorted(out, key=lambda c: c["month"])


#: The months a prune agrees with this calendar: late winter and spring,
#: before growth. The planting calendar's pruning rows are mostly March and
#: April shrubs (17 of 21); the four in September and October are the autumn
#: tidy-up the overwintering note argues against, so no page says them
#: (V3.20, OV-8).
PRUNING_MONTHS = (1, 2, 3, 4, 5)


def says_prune(month) -> bool:
    """Whether a planting-calendar pruning row for ``month`` is said at all."""
    try:
        return int(month) in PRUNING_MONTHS
    except (TypeError, ValueError):
        return False


def first_year_task(month: int) -> str:
    """The first-year job for ``month`` (1–12), or ``""`` for a month the
    first year asks nothing of (V3.20, OV-8)."""
    return dict(_FIRST_YEAR_MONTHS).get(int(month), "")


OVERWINTERING_NOTE = (
    "Cut back in spring, not fall. Hollow and pithy stems are where stem-nesting "
    "native bees spend the winter; lepidoptera overwinter as eggs and pupae on "
    "and under standing growth; seed heads feed birds through the cold. Leave "
    "the growth standing until things are reliably moving in spring, then cut "
    "to 20–40 cm and leave the stubble — the previous year's residents are "
    "still in there. Fall tidying removes most of the winter habitat this "
    "design exists to provide."
)


@dataclass
class MaintenanceBand:
    key: str
    label: str
    headline: str
    year_from: int
    year_to: Optional[int]
    stage: str                 # succession.restoration_stage for the band
    tasks: list = field(default_factory=list)
    hours_low: float = 0.0
    hours_high: float = 0.0


@dataclass
class MaintenanceCalendar:
    bands: list = field(default_factory=list)
    first_year_months: list = field(default_factory=list)
    structure_hours: float = 0.0
    structure_detail: list = field(default_factory=list)
    #: The habitat features' yearly jobs (:func:`structure_care`).
    structure_care: list = field(default_factory=list)
    overwintering_note: str = OVERWINTERING_NOTE
    #: Species in THIS design whose stems shelter something over winter — the
    #: reason the spring-cut-back rule is not generic advice.
    overwintering_species: list = field(default_factory=list)
    caveats: list = field(default_factory=list)

    def as_dict(self) -> dict:
        return asdict(self)

    def band_for_year(self, year: int) -> Optional[MaintenanceBand]:
        for band in self.bands:
            if year >= band.year_from and (band.year_to is None
                                           or year <= band.year_to):
                return band
        return None


def _stage_span(year_from: int, year_to) -> str:
    """The restoration stage(s) a band covers.

    A band can straddle two stages (years 2–4 spans the first wildflowers and
    the flowers and grasses); naming only the first would quietly disagree with the
    3D year slider halfway through the band.
    """
    start = succession.restoration_stage(year_from)
    end = succession.restoration_stage(year_to if year_to is not None
                                       else year_from)
    return start if start == end else f"{start} → {end}"


def _hours_range(low: float, high: float) -> tuple[float, float]:
    return (round(max(0.0, low * (1 - _HOURS_SPREAD)), 1),
            round(high * (1 + _HOURS_SPREAD), 1))


def _structure_hours(structures, get_structure=None) -> tuple[float, list]:
    """Annual structure upkeep, from the hard-coded structure catalogue."""
    total, detail = 0.0, []
    if not structures:
        return 0.0, []
    if get_structure is None:
        try:
            from src.db.structures import get_structure as _gs   # noqa: PLC0415
            get_structure = _gs
        except Exception:                                        # noqa: BLE001
            get_structure = None
    counts: dict = {}
    for s in structures:
        sid = (s or {}).get("id") or (s or {}).get("struct_id")
        rec = s
        if get_structure is not None and sid:
            rec = get_structure(sid) or s
        name = (rec or {}).get("name") or str(sid or "structure")
        hours = float((rec or {}).get("maintenance_hours_year") or 0.0)
        # By size (V3.72): a drawn pond twice the catalogue's takes twice the
        # hours, as the buy list costs it (src/yard_kinds.scale).
        from src.yard_kinds import scale                         # noqa: PLC0415
        hours_here = hours * scale(s)
        slot = counts.setdefault(name, {"qty": 0, "hours": hours,
                                        "total": 0.0})
        slot["qty"] += 1
        slot["total"] += hours_here
        total += hours_here
    for name, slot in sorted(counts.items()):
        detail.append({"name": name, "qty": slot["qty"],
                       "hours_each": slot["hours"],
                       "hours_total": round(slot["total"], 1)})
    return round(total, 1), detail


def overwintering_species(placed_plants, get_plant=None,
                          fauna_edges=None) -> list[str]:
    """Species in the design that documented fauna use for nesting or cover.

    This is what turns "cut back in spring" from received wisdom into a fact
    about the user's own bed. Documented edges only — nothing inferred (P9).
    """
    pids = sorted({int(p["plant_id"]) for p in (placed_plants or [])
                   if p.get("plant_id") is not None})
    if not pids:
        return []
    if fauna_edges is None:
        try:
            from src.db.fauna import fauna_for_plants as fauna_edges  # noqa: PLC0415
        except Exception:                                        # noqa: BLE001
            return []
    try:
        rows = list(fauna_edges(pids))
    except Exception:                                            # noqa: BLE001
        return []
    names: dict = {p["plant_id"]: p.get("common_name", "")
                   for p in (placed_plants or []) if p.get("plant_id")}
    out = set()
    for r in rows:
        if (r.get("relationship") or "") in ("nesting", "cover"):
            pid = r.get("plant_id")
            if pid in names and names[pid]:
                out.add(names[pid])
    return sorted(out)


def _plant_parts(placed_plants, get_plant):
    """``(plant type, grown spread m², native)`` for each placed plant."""
    from src.yard_overview import canopy_m                     # noqa: PLC0415
    import math
    rows: dict = {}
    for p in placed_plants or []:
        pid = p.get("plant_id")
        if pid not in rows:
            rows[pid] = (get_plant(pid) or {}) if pid is not None else {}
        plant = rows[pid]
        ptype = (p.get("plant_type") or plant.get("plant_type")
                 or "herb").strip().lower()
        native = p.get("native", p.get("native_to_alberta"))
        if native is None:
            native = plant.get("native_to_alberta")
        yield ptype, math.pi * (canopy_m(plant) / 2.0) ** 2, bool(native)


def _effort(placed_plants, get_plant, ground: Optional[dict]) -> dict:
    """``{band key: hours}`` for the plants and their ground, and
    ``{"by_type": {type: {"count", "native", "share", "planting"}}}``: what
    :func:`build_maintenance_calendar` and :func:`year1_by_type` share."""
    by_type: dict = {}
    grown = native_grown = planting = 0.0
    for ptype, disc, native in _plant_parts(placed_plants, get_plant):
        slot = by_type.setdefault(ptype, {"count": 0, "native": 0,
                                          "grown": 0.0, "planting": 0.0})
        mins = PLANTING_MINUTES.get(ptype, PLANTING_MINUTES_DEFAULT) / 60.0
        slot["count"] += 1
        slot["native"] += 1 if native else 0
        slot["grown"] += disc
        slot["planting"] += mins
        grown += disc
        native_grown += disc if native else 0.0
        planting += mins
    if ground and ground.get("area_m2"):
        covered = min(float(ground.get("covered_m2") or 0.0),
                      float(ground["area_m2"]))
        area = min(float(ground["area_m2"]),
                   covered * (1.0 + MAX_BARE_PER_COVERED))
    else:
        covered = area = grown           # the plants are their own ground
    native_share = (native_grown / grown) if grown else 1.0
    covered_rate = (COVERED_RATE["native"] * native_share
                    + COVERED_RATE["cultivated"] * (1.0 - native_share))
    hours = {}
    for key, bare_rate in BARE_RATE.items():
        now = covered * GROWN_SHARE[key]
        h = now * covered_rate + max(0.0, area - now) * bare_rate
        if key == "establish":
            h += area * WATER_RATE + planting
        hours[key] = h if placed_plants else 0.0
    for slot in by_type.values():
        slot["share"] = (slot["grown"] / grown) if grown else 0.0
    return {"hours": hours, "by_type": by_type, "planting": planting}


def year1_by_type(placed_plants, *, get_plant: Optional[Callable] = None,
                  ground: Optional[dict] = None) -> dict:
    """``{plant type: {"count", "native", "low", "high"}}``: each type's share
    of the Year 1 band, so the rows of Design › Over time's hours add up to the
    band the PDF prints (V3.20, OV-6). Since V3.80 the band is the ground's
    (:func:`_effort`): a type takes the share of it its plants will cover once
    grown, and its own planting time. Structures are not in it: their hours are
    the same every year."""
    if get_plant is None:
        from src.db.plants import get_plant as _gp                # noqa: PLC0415
        get_plant = _gp
    e = _effort(placed_plants, get_plant, ground)
    ground_hours = e["hours"].get("establish", 0.0) - e["planting"]
    out: dict = {}
    for ptype, slot in e["by_type"].items():
        h = ground_hours * slot["share"] + slot["planting"]
        lo, hi = _hours_range(h, h)
        out[ptype] = {"count": slot["count"], "native": slot["native"],
                      "low": lo, "high": hi}
    return out


#: The weeks a year's garden work falls in: May to September (V3.20, OV-6).
#: "Per week" had divided a year's hours by 52, as if weeding went on in
#: January.
GROWING_WEEKS = 22


def build_maintenance_calendar(placed_plants, structures=None, *,
                               get_plant: Optional[Callable] = None,
                               get_structure: Optional[Callable] = None,
                               fauna_edges: Optional[Callable] = None,
                               ground: Optional[dict] = None,
                               ) -> MaintenanceCalendar:
    """Assemble the year-by-year cadence for a placed design. ``ground`` is
    :func:`ground_of` the design (the planting area and its cover once grown,
    and whether gravel or wood chips lie on it); without it the plants' own
    grown spread is the ground, under wood chips."""
    if get_plant is None:
        from src.db.plants import get_plant as _gp                # noqa: PLC0415
        get_plant = _gp

    effort = _effort(placed_plants, get_plant, ground)["hours"]
    struct_hours, struct_detail = _structure_hours(structures, get_structure)
    chips = (ground or {}).get("chips", True)
    care = structure_care(structures)
    if (ground or {}).get("gravel"):
        month, task = GRAVEL_CARE
        care = sorted(care + [{"month": month, "task": task}],
                      key=lambda c: c["month"])

    bands = []
    for spec in _BANDS:
        y_from, y_to = spec["years"]
        hours = effort.get(spec["key"], 0.0) + struct_hours
        lo, hi = _hours_range(hours, hours)
        bands.append(MaintenanceBand(
            key=spec["key"], label=spec["label"], headline=spec["headline"],
            year_from=y_from, year_to=y_to,
            stage=_stage_span(y_from, y_to),
            tasks=[t for t in spec["tasks"] if chips or t not in _TOP_UP],
            hours_low=lo, hours_high=hi))

    cal = MaintenanceCalendar(
        bands=bands,
        first_year_months=[
            {"month": m, "task": t if chips else t.replace(_CHECK_MULCH, "")}
            for m, t in _FIRST_YEAR_MONTHS],
        structure_hours=struct_hours,
        structure_detail=struct_detail,
        structure_care=care,
        overwintering_species=overwintering_species(
            placed_plants, get_plant, fauna_edges),
    )
    cal.caveats.append(
        "Hours are estimates with a wide spread — how weedy the ground was, "
        "how the summer goes and how fussy you are all move them more than the "
        "plant list does. They come from the bed, not the plant count: bare "
        "ground is what takes the weeding, so the work falls as the plants "
        "close over it, and filling the gaps lowers it after the first year. "
        "Set against published rules of thumb for perennial beds (about 0.3 "
        "to 0.8 hours per m² a year once established), not a measured study."
    )
    if not any(b.hours_low for b in bands):
        cal.caveats.append("No plants placed yet, so there is nothing to cost.")
    return cal


_MONTH_NAME = ["", "January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]


def render_maintenance_text(cal: MaintenanceCalendar) -> str:
    """Plain-text section for the Planting Plan export."""
    lines = ["MAINTENANCE — YEAR BY YEAR", "=" * 44, ""]
    for band in cal.bands:
        span = (f"{band.label}" if band.year_to is not None
                else f"{band.label}")
        lines.append(f"{span}  ·  {band.stage}")
        lines.append(f"  {band.headline}")
        lines.append(f"  About {band.hours_low:.0f}–{band.hours_high:.0f} "
                     f"hours/year")
        for task in band.tasks:
            for i, chunk in enumerate(_wrap(task, 66)):
                lines.append(("    • " if i == 0 else "      ") + chunk)
        lines.append("")

    lines.append("FIRST SEASON, MONTH BY MONTH")
    lines.append("-" * 44)
    for entry in cal.first_year_months:
        name = _MONTH_NAME[entry["month"]]
        chunks = _wrap(entry["task"], 58)
        lines.append(f"  {name:<10} {chunks[0]}")
        for chunk in chunks[1:]:
            lines.append(f"  {'':<10} {chunk}")
    lines.append("")

    lines.append("WHY SPRING AND NOT FALL")
    lines.append("-" * 44)
    for chunk in _wrap(cal.overwintering_note, 68):
        lines.append(f"  {chunk}")
    if cal.overwintering_species:
        shown = ", ".join(cal.overwintering_species[:8])
        more = (f" +{len(cal.overwintering_species) - 8} more"
                if len(cal.overwintering_species) > 8 else "")
        lines.append("")
        for chunk in _wrap(
                f"In this design, documented nesting or cover for wildlife: "
                f"{shown}{more}.", 68):
            lines.append(f"  {chunk}")
    lines.append("")

    if cal.structure_detail:
        lines.append("STRUCTURE UPKEEP")
        lines.append("-" * 44)
        for s in cal.structure_detail:
            lines.append(f"  {s['name']} ×{s['qty']}  —  "
                         f"{s['hours_total']:.1f} h/year")
        lines.append("")
    if cal.structure_care:
        lines.append("EVERY YEAR")
        lines.append("-" * 44)
        for entry in cal.structure_care:
            name = _MONTH_NAME[entry["month"]]
            chunks = _wrap(entry["task"] + ".", 58)
            lines.append(f"  {name:<10} {chunks[0]}")
            for chunk in chunks[1:]:
                lines.append(f"  {'':<10} {chunk}")
        lines.append("")

    if cal.caveats:
        lines.append("HOW SURE IS THIS?")
        lines.append("-" * 44)
        for caveat in cal.caveats:
            for chunk in _wrap(caveat, 68):
                lines.append(f"  {chunk}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _wrap(text: str, width: int) -> list[str]:
    words, lines, cur = (text or "").split(), [], ""
    for word in words:
        if cur and len(cur) + len(word) + 1 > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines or [""]
