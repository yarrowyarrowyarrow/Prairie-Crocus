"""
yard_overview_items.py — how your yard is doing, in six plain items (OV-1,
V3.27; docs/homeowner/06-yard-overview.md §4–§6).

Design principle P6 — see docs/DESIGN_PHILOSOPHY.md.

The Design tab had six pages and two thousand words, two habitat scores for one
design and no line saying how much of the bed would be planted. The overview
answers the questions a homeowner brings, always in this order (O7, amended by
the owner in V3.55): when it flowers, who it feeds, whether the plants belong
here, how full it will be, how it will look from the street, and what it will
take. Each item has a status word, a few lines and one action.

**One number, one source** (§4 rule 5): every figure is computed by the function
the advanced page and the PDF use (``what_it_feeds``, ``design_native``,
``cues_to_care``, ``sourcing``, ``maintenance_calendar``, ``water_budget``,
``yard_overview``), never restated here. **No score** (O1): the 0–100 number
stays on the advanced pages. **Records, not claims** (O4, P9): "recorded as
food for", with the fixed caveat, and an animal is named only by an English
name (WD-7). Since V3.55 (F270) the food item names a few animals rather than
counting them by group, says whether the plants grow enough caterpillars for a
nest of chickadees, and has no "few birds" flag, which the catalogue's 104
fruit and seed records set off for nearly every design (the owner: "drop the
flag"). No bylaw sentence (O5): a pack may carry ``overview.street_rule``
and Edmonton's does not.

Qt-free. ``overview(project)`` returns :class:`Item` rows; the page, the PDF and
the API draw them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

GOOD, LOOK, PLAN = "good", "look", "plan"
#: The status words (§4 rule 7): never a symbol alone.
STATUS_WORDS = {GOOD: "Looks good", LOOK: "Worth a look", PLAN: "To plan for"}

TITLE = "How your yard is doing"
EMPTY = ("Add some plants, or use Plan my yard, to see how your yard is "
         "doing.")
CAVEAT = ("Records from across Alberta and Saskatchewan: what visits depends "
          "on what lives nearby.")
#: Inside a region pack the count is the animals recorded near the yard, or
#: too thinly recorded to tell (F190, V3.79).
NEAR_CAVEAT = ("Counting animals recorded near {place}, and the ones too "
               "rarely recorded to tell: what visits depends on what lives "
               "nearby.")


def caveat(records) -> str:
    """What the food count rests on: the pack's place, or the provinces."""
    if records is None:
        return CAVEAT
    try:
        from src import region
        place = region.regions()[records.key].short
    except Exception:                                      # noqa: BLE001
        return CAVEAT
    return NEAR_CAVEAT.format(place=place)
FILL_LINE = ("Weeds move into bare ground: fill the gaps, or keep them "
             "mulched while the plants spread.")
#: The page the flowers and food items open: Design › Through the year, in
#: the simple app since V3.55 (it had turned the Advanced tools on).
YEAR = "page:year"

MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")
#: The flowering strip's months, April to October.
STRIP = tuple(range(4, 11))

#: The street item's door to the 3D preview (the owner's M2, V3.44): the
#: picture from where a neighbour stands. It does not turn Advanced tools on.
SEE_3D = ("See it in 3D", "view3d:street")

#: The street cues: (what is there, the next step, the action, its target).
#: Only a drawn kind has an action, which begins drawing it (V5.09, F417; it
#: opened Placement › Yard on it); the order is ``cues_to_care``'s.
_CUES = {
    "mown_edge": ("a mown strip", "a mown strip about a metre wide along the "
                  "street", "Draw a mown strip", "draw:lawn"),
    "crisp_border": ("a clear edge", "a clear edge around the bed",
                     "Draw the bed's edge", "draw:bed"),
    "height_graded": ("tall plants at the back", "the tallest plants toward "
                      "the back", "", ""),
    "visible_path": ("a path", "a path or a way in", "Draw a path",
                     "draw:path"),
    "showy_repeat": ("a repeated showy flower", "one showy flower repeated "
                     "three or more times", "", ""),
}


@dataclass
class Item:
    """One card: its title, status, lines and one action (``target`` is what
    ``yard_overview_flow.run_action`` does). ``more`` is a link beside it:
    MD-4's to the advanced page that explains the item (an ``advanced:``
    target), or the street item's door to the 3D preview (``view3d:``,
    V3.44); ``strip`` the flowering months' counts.

    ``figure`` is what the page draws (V5.03, F408): the very numbers the
    lines are written from, by name, and never a figure of its own. The PDF
    and the API print the lines; the page says them to a screen reader."""
    key: str
    title: str
    status: str
    lines: list
    action: str = ""
    target: str = ""
    more: tuple = ()
    strip: list = field(default_factory=list)
    figure: dict = field(default_factory=dict)

    @property
    def status_word(self) -> str:
        return STATUS_WORDS.get(self.status, "")


@dataclass
class Design:
    """What the items read, gathered once."""
    project: dict
    placed: list
    ids: list
    rows: dict
    site: dict
    structures: list
    get_plant: Callable
    #: What its paths and beds are covered with (V5.22, ``loose_ground.of``).
    ground: object = None


def _gather(project: dict, get_plant: Optional[Callable]) -> Design:
    from src.design_plants import told_apart
    from src.project_store import ProjectStore
    if get_plant is None:
        from src.db.plants import get_plant                   # noqa: PLC0415
    placed = told_apart(ProjectStore(project).placed_plants)
    rows: dict = {}
    for p in placed:
        pid = p.get("plant_id")
        if pid not in rows:
            rows[pid] = get_plant(pid) or {}
    site = ((project or {}).get("properties") or {}).get("site_config") or {}
    # A drawn pond is a pond to the cost and the hours (V3.71, yard_kinds).
    from src.yard_kinds import structure_defs
    structures = structure_defs(project or {})
    from src import loose_ground
    return Design(project, placed, list(rows), rows, site, structures,
                  get_plant, loose_ground.of(project, get_plant=get_plant))


def _and(names: list) -> str:
    names = [n for n in names if n]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _kinds(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


# ── 1. Food for wildlife ────────────────────────────────────────────────────

def english_name(animal: dict) -> str:
    """The animal's English name, or ``""`` when the catalogue has only its
    Latin name or a generic one ("A Leafcutter Bee") (WD-7)."""
    name = (animal.get("name") or animal.get("common_name") or "").strip()
    if (not name or name == (animal.get("scientific_name") or "").strip()
            or name.split(" ", 1)[0] in ("A", "An")):
        return ""
    return name


def item_food(d: Design) -> Item:
    """A few animals by name (``through_the_year.named_animals``: recorded
    eating these plants and, inside a pack, recorded near the yard), the one
    count, and the caterpillars (``through_the_year.caterpillars``). Worth a
    look when nothing is recorded eating the plants, or the caterpillars are
    short of a nest."""
    from src import fauna_fit, through_the_year
    from src import what_it_feeds as w
    title = "Food for wildlife"
    records = fauna_fit.for_point(d.site.get("latitude"),
                                  d.site.get("longitude"))
    # Only animals recorded near the yard, or too thinly recorded to tell
    # (F190, V3.79).
    counts = w.food_counts(d.ids, records=records)
    if not counts:
        return Item("food", title, LOOK,
                    ["No animal is recorded eating these plants yet.",
                     caveat(records)],
                    "Find a plant for caterpillars", "plants:caterpillars")
    animals = through_the_year.named_rows(d.placed, records=records)
    names = [a["name"] for a in animals]
    words = w.food_words(counts)
    lines = [f"{words[0].upper()}{words[1:]}"
             + (f", among them the {_and(names)}." if names else ".")]
    nest = through_the_year.caterpillars(d.placed)
    lines.append(nest["headline"])
    lines.append(caveat(records))
    figure = {"kinds": sum(counts.values()), "animals": animals,
              "nest": nest["status"], "caveat": caveat(records)}
    if nest["status"] in ("none", "short"):
        return Item("food", title, LOOK, lines,
                    "Find a plant for caterpillars", "plants:caterpillars",
                    ("See who it feeds", YEAR), figure=figure)
    return Item("food", title, GOOD, lines, "See who it feeds ▸", YEAR,
                figure=figure)


# ── 2. Flowers through the season ───────────────────────────────────────────

def item_flowers(d: Design) -> Item:
    from src.season_picture import season
    from src.what_it_feeds import month_by_month
    months = month_by_month(d.ids)["months"]
    figure = {"months": season(months, d.rows.values())}
    counts = {m["month"]: len(m["pollinators"]) for m in months}
    flowering = [m for m in range(1, 13) if counts[m]]
    strip = [(MONTHS[m - 1][:3], counts[m]) for m in STRIP]
    if not flowering:
        return Item("flowers", "Flowers through the season", LOOK,
                    ["None of these plants has a recorded flowering time "
                     "for pollinators."],
                    "Find a flower", "plants:blooms_in=6", strip=strip,
                    figure=figure)
    gaps = [m for m in STRIP if not counts[m]]
    ones = [m for m in STRIP if counts[m] == 1]
    first, last = MONTHS[flowering[0] - 1], MONTHS[flowering[-1] - 1]
    line = (f"In flower from {first} to {last}." if first != last
            else f"In flower in {first}.")
    notes = []
    if gaps:
        notes.append(f"Nothing in {_and([MONTHS[m - 1] for m in gaps])}")
    if ones:
        notes.append(f"only one kind in {_and([MONTHS[m - 1] for m in ones])}")
    if notes:
        text = ", and ".join(notes) if len(notes) == 2 else notes[0]
        line += " " + text[0].upper() + text[1:] + "."
    if gaps:
        month = MONTHS[gaps[0] - 1]
        article = "an" if month[0] in "AEIOU" else "a"
        return Item("flowers", "Flowers through the season", LOOK, [line],
                    f"Find {article} {month} flower",
                    f"plants:blooms_in={gaps[0]}",
                    ("See what flowers when", YEAR), strip, figure)
    return Item("flowers", "Flowers through the season", GOOD, [line],
                "See what flowers when ▸", YEAR, strip=strip, figure=figure)


# ── 3. Right plants for here ────────────────────────────────────────────────

def item_native(d: Design) -> Item:
    from src import design_native
    title = "Right plants for here"
    if d.site.get("latitude") is None or d.site.get("longitude") is None:
        return Item("native", title, LOOK,
                    ["Put a pin on your address to check the plants against "
                     "the ones native where you are."],
                    "Find my address", "site:pin")
    is_native = design_native.rule(d.site)
    where = design_native.words(d.site)
    names = {p.get("plant_id"): str(p.get("common_name") or "A plant")
             for p in d.placed}
    names.update((pid, r.get("common_name") or "")
                 for pid, r in d.rows.items() if r)
    away = sorted((pid for pid, r in d.rows.items() if r and not is_native(r)),
                  key=lambda pid: names[pid].lower())
    # A plant the catalogue does not have is not known to be anything (P9): it
    # goes by its design's name, and is never said to come from elsewhere.
    lost = sorted((names[pid] for pid, r in d.rows.items() if not r),
                  key=str.lower)
    total = len(d.rows)
    native = total - len(away) - len(lost)
    # Junipers beside saskatoons or hawthorns (F169, V3.79): said, never
    # refused, with a swap for the juniper.
    from src import rust_hosts
    rust = rust_hosts.risk(d.rows.values())
    figure = {"native": native, "kinds": total, "where": where,
              "away": [names[p] for p in away], "lost": lost, "rust": rust}
    kinds = _kinds(total, "kind of plant", "kinds of plant")
    line = (f"{native} of {kinds} are {where}." if native < total
            else f"All {kinds} are {where}." if total != 1
            else f"The one kind of plant is {where}.")
    for some, what in ((figure["away"], "not"),
                       (lost, "not in the catalogue")):
        if some:
            more = len(some) - 3
            tail = _and(some[:3] + ([f"{more} more"] if more > 0 else []))
            line += f" {tail} {'is' if len(some) == 1 else 'are'} {what}."
    swap = away or [pid for pid, r in sorted(d.rows.items())
                    if rust and rust_hosts.side(r) == rust_hosts.JUNIPER]
    do = ((f"Swap {names[swap[0]]}", f"swap:{swap[0]}") if swap
          else ("See the plant list", "page:planted"))
    return Item("native", title, GOOD if native == total and not rust else LOOK,
                [line] + ([rust] if rust else []), *do, figure=figure)


# ── 4. How full it will be ──────────────────────────────────────────────────

def item_cover(d: Design) -> Item:
    from src import yard_overview as yo
    title = "How full it will be"
    try:
        c = yo.cover(d.project, get_plant=d.get_plant)
    except ImportError:                       # no shapely: say nothing wrong
        c = None
    if c is None:
        return Item("cover", title, LOOK,
                    ["Outline your yard, or the beds you are planting, to see "
                     "how much of it the plants will cover."],
                    "Outline my yard", "draw")
    words = yo.share_words(c["share"])
    line = (f"Once grown, the plants will cover {words} of the area you "
            f"outlined ({c['covered_m2']:.0f} of {c['area_m2']:.0f} m²).")
    lines = [line]
    parts = yo.parts_words(yo.yard_parts(d.project))
    if parts:
        lines.append(parts)
    from src.yard_sketch import sketch
    figure = {"words": words, "share": c["share"], "parts": parts,
              "covered_m2": c["covered_m2"], "area_m2": c["area_m2"],
              "enough": yo.WELL_FILLED,
              "sketch": sketch(d.project, get_plant=d.get_plant)}
    if c["share"] >= yo.WELL_FILLED:
        return Item("cover", title, GOOD, lines, figure=figure)
    lines.append(FILL_LINE)
    figure["caveat"] = " ".join(lines[1:])
    return Item("cover", title, LOOK, lines, "Ways to fill the gaps",
                "fill_gaps", figure=figure)


# ── 5. How it will look from the street ─────────────────────────────────────

def item_street(d: Design) -> Item:
    from src import cues_to_care, region
    title = "How it will look from the street"
    cues = [c for c in cues_to_care.assess(d.project, get_plant=d.get_plant)
            if c.key in _CUES and c.present is not None]
    have = [_CUES[c.key][0] for c in cues if c.present]
    lacking = [c for c in cues if c.present is False]
    figure = {"cues": [(c.key, bool(c.present), _CUES[c.key][0])
                       for c in cues]}
    lines = []
    if cues:
        verb = "is" if len(have) == 1 else "are"
        first = f"{len(have)} of {len(cues)} signs of care {verb} in place"
        lines.append(first + (f": {_and(have)}." if have else "."))
    pack = region.for_site(d.site) or region.default()
    rule = ((pack.overview or {}).get("street_rule") or "").strip()
    if not lacking:
        if rule:
            lines.append(rule)
        return Item("street", title, GOOD, lines or [
            "Signs of care are in place."], more=SEE_3D, figure=figure)
    nxt = lacking[0]
    _have, step, action, target = _CUES[nxt.key]
    text = f"Most useful next: {step}"
    if nxt.key == "mown_edge":
        side = cues_to_care.frontage_for(d.project)
        if not side.known:
            text += f" (taken to be the {side.side} side)"
    lines.append(text + ".")
    figure["next"] = text + "."
    if rule:
        lines.append(rule)
    return Item("street", title, LOOK, lines, action, target, SEE_3D,
                figure=figure)


# ── 6. What it will take ────────────────────────────────────────────────────

COST = "What it will take"


def _range(lo: float, hi: float, unit: str = "") -> str:
    lo_s, hi_s = f"{lo:,.0f}", f"{hi:,.0f}"
    return f"{lo_s}{unit}" if lo_s == hi_s else f"{lo_s}–{hi_s}{unit}"


def _dollars(lo: float, hi: float) -> str:
    from src.sourcing import format_cost
    return format_cost(lo, hi) if round(lo) != round(hi) else f"${lo:,.0f}"


def item_cost(d: Design) -> Item:
    """What it costs and the hours it asks. With nothing planted yet it is the
    money alone: a gravel path has a price before the plants are chosen
    (V5.22, F534)."""
    from src import loose_ground, sourcing, water_budget, region
    pack = region.for_site(d.site) or region.default()
    note = ((pack.overview or {}).get("price_note") or "").strip()
    n, said, money, chips = len(d.placed), [], [], ()
    if n:
        lo, hi = sourcing.estimate_cost(d.placed, get_plant=d.get_plant)
        said.append(f"Plants: about {_dollars(lo, hi)} for "
                    f"{_kinds(n, 'plant', 'plants')}"
                    + (f" {note}." if note else "."))
        money.append(("Plants", lo, hi))
    # The beds under wood chips and any mulch rings outside them (V3.76), and
    # a path of wood chips (V5.22).
    v_lo, v_hi = d.ground.of(loose_ground.WOOD_CHIPS)
    if v_hi > 0:
        m_lo, m_hi = loose_ground.chips_cost(d.ground.cubic)
        said.append(f"Mulch: {_range(max(1, v_lo), max(1, v_hi))} m³ of wood "
                    f"chips (often free; {_dollars(m_lo, m_hi)} bought).")
        money.append(("Mulch, often free", m_lo, m_hi))
        chips = (max(1, v_lo), max(1, v_hi))
    gravel = loose_ground.cost(d.ground.cubic, loose_ground.prices(d.site))
    if gravel.rows:
        said.append(loose_ground.sentence(gravel))
        money.append(("Gravel, delivered", gravel.low, gravel.high))
    s_lo, s_hi = sourcing.structure_cost(d.structures)
    if s_hi > 0:
        said.append(f"Structures: {_dollars(s_lo, s_hi)}.")
        money.append(("Structures", s_lo, s_hi))
    line = " ".join(said)
    figure = {"money": money, "note": note if n else "", "chips_m3": chips,
              "gravel_note": gravel.note if gravel.rows else "",
              "hours": [], "litres": "", "caveat": line}
    if not n:
        return Item("cost", COST, PLAN, [line], "Print the plan (PDF)",
                    "export:pdf", figure=figure)
    from src.maintenance_calendar import build_maintenance_calendar, ground_of
    enriched = [dict(p, **{k: d.rows.get(p.get("plant_id"), {}).get(k)
                           for k in ("plant_type", "water_needs")},
                     native=bool(d.rows.get(p.get("plant_id"), {})
                                 .get("native_to_alberta")))
                for p in d.placed]
    cal = build_maintenance_calendar(
        d.placed, d.structures, get_plant=d.get_plant,
        ground=ground_of(d.project, get_plant=d.get_plant))
    first, last = cal.bands[0], cal.bands[-1]
    work = (f"First year: {_range(first.hours_low, first.hours_high)} hours "
            "of work, mostly weeding")
    litres = water_budget.first_summer_weekly_litres(enriched)
    if litres > 0:
        work += (", and a deep soak once a week in any week without a good "
                 f"rain (about {water_budget.round_litres(litres)} L)")
    lines = [line, work + ".",
             f"Once it has filled in: {_range(last.hours_low, last.hours_high)}"
             " hours a year."]
    figure.update(
        hours=[("First year", first.hours_low, first.hours_high),
               ("Once filled in", last.hours_low, last.hours_high)],
        litres=water_budget.round_litres(litres) if litres else "",
        caveat=" ".join(lines[:2]))
    return Item("cost", COST, PLAN, lines,
                "Print the plan (PDF)", "export:pdf",
                ("See the hours", "advanced:over_time"), figure=figure)


BUILDERS = (item_flowers, item_food, item_native, item_cover, item_street,
            item_cost)


def overview(project: dict, *, get_plant: Optional[Callable] = None) -> list:
    """The six items in their fixed order (O7), or with nothing planted one
    empty-state item, and what a path of gravel or wood chips costs."""
    d = _gather(project, get_plant)
    if not d.placed:
        empty = [Item("empty", TITLE, LOOK, [EMPTY], "Plan my yard", "plan")]
        return empty + ([item_cost(d)] if d.ground.besides_mulch else [])
    return [build(d) for build in BUILDERS]


def heading(project: dict) -> str:
    """"Example — Front Yard · 19 plants, 14 kinds"."""
    from src.design_plants import told_apart
    from src.project_store import ProjectStore
    placed = told_apart(ProjectStore(project).placed_plants)
    props = (project or {}).get("properties") or {}
    name = (props.get("project_name") or "").strip()
    kinds = len({p.get("plant_id") for p in placed})
    count = (f"{_kinds(len(placed), 'plant', 'plants')}, "
             f"{_kinds(kinds, 'kind', 'kinds')}") if placed else ""
    return " · ".join(p for p in (name, count) if p)


def as_text(items: list) -> str:
    """The items as plain text, for the PDF and the API."""
    out = []
    for it in items:
        out.append(f"{it.title}: {it.status_word}" if it.key != "empty"
                   else it.title)
        out.extend(it.lines)
        if it.strip:
            out.append(" · ".join(f"{m} {n}" for m, n in it.strip))
        out.append("")
    return "\n".join(out).strip()


def word_count(items: list) -> int:
    words = 0
    for it in items:
        words += len(f"{it.title} {it.status_word} {it.action}".split())
        words += sum(len(line.split()) for line in it.lines)
    return words
