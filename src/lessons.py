"""
lessons.py — three lessons, a first draft for the owner to rewrite (F88, V3.41).

Design principle P5 (perception is constructed — a guided sequence builds the
model the tool assumes) and P7 (generalist knowledge — the lessons cross
ecology, site and design) — see docs/DESIGN_PHILOSOPHY.md.

The owner, on the four lessons they found: "incredibly basic … unclear what
'teaches against your design' means … a novice doesn't know who Tallamy is …
four one-paragraph AI-sounding lessons. Group the current ones into
'designing for biodiversity'. Add 'Site factors to consider in design' (sun,
shade, moisture, contour …) and 'Aesthetic considerations' (wildscape,
formal/structured, functional/thematic layouts; height; flower and plant
colours). I can rewrite the text but you do a version first."

**All the words are here**, in :data:`LESSONS`, so a rewrite touches nothing
else (D6). Each page is a few short paragraphs, one *Look at it* pointer to a
place in the app, its sources, and the key of a **readout about a landscape
the reader chooses** (a walk, or one of their saved designs), computed by the
functions below. That replaces "your design", which in the Learn window meant
the walk's sandbox.

Rules for the text, kept by ``tests/test_lessons.py``: plain words (the
glossary's: wildflower, not forb); no place typed in (``{place}`` is the
region's name, filled in when shown, as every module must); and nothing about
how anyone uses plants (P12). The old four-step track
(``src.lesson_track``) stays for the scripting API.

Qt-free; every database read is injectable.
"""

from __future__ import annotations

from typing import Callable, Optional

#: (key, title, pages). A page: title, paragraphs, a pointer, sources, and
#: the readout that says what the chosen landscape does.
LESSONS = (
    ("biodiversity", "Designing for biodiversity", (
        {"title": "Some plants feed far more than others",
         "text": (
             "A few native plants feed most of the caterpillars: willows, "
             "aspen, birches, native cherries, goldenrods and asters. Many "
             "garden flowers feed none.",
             "The entomologist Doug Tallamy calls these keystone plants. A "
             "few of them do more than a long list of others."),
         "look": ("In the walk, click a Trembling Aspen, then a grass, and "
                  "compare."),
         "sources": ("Tallamy 2007", "Tallamy 2019"),
         "readout": "keystone"},
        {"title": "Plant, caterpillar, bird",
         "text": (
             "Birds that eat seeds still raise their young on insects, mostly "
             "caterpillars. One brood of chickadees eats 6,000 to 9,000.",
             "So a yard feeds birds twice: with berries and seeds, and with "
             "the caterpillars its plants feed. Birds need both to stay and "
             "nest."),
         "look": ("In the walk, click a Chokecherry: its leaves feed "
                  "caterpillars, its fruit feeds birds."),
         "sources": ("Tallamy 2019",),
         "readout": "food_web"},
        {"title": "One plant, many neighbours",
         "text": (
             "Some animals can use only one or two kinds of plant. Monarch "
             "caterpillars eat only milkweeds. Take those away and the "
             "Monarch has nothing.",
             "Others use many plants, so losing one costs them little. Have "
             "several plants doing each job."),
         "look": ("In the walk, click an animal on a plant's card to see "
                  "which plants it uses."),
         "sources": ("Tallamy 2019",),
         "readout": "neighbours"},
        {"title": "Plants change over time",
         "text": (
             "Some plants flower in their first summer, then fade as others "
             "fill in. Shrubs, trees and many prairie grasses spend their "
             "first years growing roots.",
             "Gardeners say a native planting sleeps, then creeps, then "
             "leaps. Mix a few quick plants with ones that last."),
         "look": ("In the walk, move the year slider from 1 to 15."),
         "sources": ("Rainer & West 2015",),
         "readout": "over_time"},
        {"title": "Places to shelter",
         "text": (
             "Most bees here nest in bare, sunny ground. Many butterflies and "
             "moths spend the winter in fallen leaves.",
             "Leave the leaves on the beds, a patch of bare soil and a brush "
             "pile. A bee hotel helps some bees, but clean or replace its "
             "tubes every year, or they spread disease."),
         "look": ("In a design, Placement › Yard has brush piles, bee logs "
                  "and ponds."),
         "sources": ("Tallamy 2019", "MacIvor & Packer 2015"),
         "readout": "shelter"},
        {"title": "Ranges, not certainties",
         "text": (
             "Every number in this app is an estimate. It comes from people "
             "who saw an animal at a plant somewhere on the prairies, not in "
             "your yard.",
             "Use the numbers as a guide, then go outside and look. What "
             "visits your plants in July is the real answer."),
         "look": ("In a design, Site › Notes has a sheet to print and take "
                  "outside."),
         "sources": (),
         "readout": "ranges"},
    )),
    ("site", "Site factors to consider in design", (
        {"title": "Sun and shade",
         "text": (
             "Full sun is about six hours of direct sun in summer. Part shade "
             "is three to six, and shade is less than three.",
             "Look at breakfast, noon and late afternoon. Around {place} "
             "trees leaf out in May, so the ground under them is sunny in "
             "spring and shaded after."),
         "look": ("In a design, Site › Sun & Shade draws the shade through "
                  "the day."),
         "sources": (),
         "readout": "sun"},
        {"title": "Water",
         "text": (
             "Dig a hole 30 cm deep, fill it with water and time it. Empty "
             "within a day is well drained. Longer is a wet spot.",
             "Plants that like it moist do well where a downspout lets out. "
             "Under the eaves it stays dry."),
         "look": ("In a design, Site › Site Info says how much rain falls in "
                  "a year."),
         "sources": (),
         "readout": "water"},
        {"title": "Soil",
         "text": (
             "Squeeze a handful of damp soil. Sand feels gritty and falls "
             "apart, and drains fast. Clay is sticky, holds a shape, and "
             "holds water.",
             "Don't feed it. Compost and fertiliser help the weeds more than "
             "prairie plants, unless the ground was scraped down to subsoil."),
         "look": ("In a design, Site › Site Info has a line on the soil."),
         "sources": (),
         "readout": "soil"},
        {"title": "Slope",
         "text": (
             "The top of a slope dries out first and the bottom stays wet "
             "longest. Match the plants to that.",
             "On a steep slope, plant in rows across it, not up and down. "
             "Roots and stems slow the water and hold the soil."),
         "look": ("In a design, with View › Advanced tools on, Site › Slope "
                  "shows which way the water runs."),
         "sources": (),
         "readout": "slope"},
        {"title": "Wind and snow",
         "text": (
             "Wind dries plants out. It drops snow behind fences, shrubs and "
             "buildings, where a deep drift keeps the ground from freezing "
             "hard. Heavy, wet snow can break shrubs.",
             "The strip along a sidewalk or driveway gets salty snow all "
             "winter. Use plants that take salt there, or leave it bare."),
         "look": ("In a design, with View › Advanced tools on, Site › Wind "
                  "shows where the wind comes from."),
         "sources": (),
         "readout": "wind"},
        {"title": "Frost and cold",
         "text": (
             "Winters around {place} are cold and the growing season is "
             "short. Plants native here are used to both.",
             "Plant in spring after the last frost, or in early fall while "
             "the soil is warm. Water new plants all through their first "
             "summer."),
         "look": ("In a design, Site › Site Info gives your frost dates and "
                  "hardiness zone."),
         "sources": (),
         "readout": "frost"},
        {"title": "What is already there",
         "text": (
             "A big tree shades the ground and drinks the water around it. "
             "Dig gently there: most of its roots are in the top 30 cm. Where "
             "people and dogs already walk, keep a path.",
             "Before you dig anywhere, find the buried lines. In Alberta, "
             "Utility Safety Partners (Click Before You Dig) marks them for "
             "free, a few days ahead."),
         "look": ("In a design, Placement › Yard › Already here finds the "
                  "trees and buildings on your lot."),
         "sources": (),
         "readout": "already"},
    )),
    ("looks", "Aesthetic considerations", (
        {"title": "Three ways to lay a bed out",
         "text": (
             "A wild bed mixes its plants like a meadow. A structured bed "
             "uses clear shapes, with blocks of one plant. A themed bed has "
             "one job, like a rain garden.",
             "All three can be native. Many people put a neat edge around a "
             "wild middle."),
         "look": ("Placement › Communities has plantings of each kind to try."),
         "sources": ("Rainer & West 2015",),
         "readout": "layout"},
        {"title": "Height",
         "text": (
             "Seen from one side, a bed has its tall plants at the back and "
             "short ones in front. Seen from all sides, the tallest go in the "
             "middle.",
             "Airy plants like asters and blazingstars can stand near the "
             "front. Keep plants low at a corner or beside a driveway, so "
             "people can see."),
         "look": ("In a design, with View › Advanced tools on, View › 3D "
                  "Preview shows the planting's height in any year."),
         "sources": (),
         "readout": "height"},
        {"title": "Layers and filling the ground",
         "text": (
             "Shrubs and big grasses give a bed its shape all year. Showy "
             "plants flower in their season. Low plants cover the ground "
             "between them.",
             "Plant closer than you think you should. Bare ground fills with "
             "weeds."),
         "look": ("In a design, Design › Overview says how full the beds will "
                  "be."),
         "sources": ("Rainer & West 2015",),
         "readout": "layers"},
        {"title": "Drifts and repetition",
         "text": (
             "One of each plant looks like a collection. Groups of three, "
             "five or seven, repeated through the bed, look planned.",
             "In a real prairie a few grasses cover most of the ground, with "
             "flowers coming through. Choose a few plants to repeat and a few "
             "to stand out."),
         "look": ("In the walk, see how the wildflowers stand in drifts among "
                  "the grasses."),
         "sources": ("Rainer & West 2015",),
         "readout": "drifts"},
        {"title": "Colour through the year",
         "text": (
             "Plan something for every month: prairie crocus as the snow "
             "goes, golden bean in May, bergamot in July, asters and "
             "goldenrods into September.",
             "In winter, red osier dogwood has red stems and grasses stand "
             "gold. Leave stems and seed heads up: they feed birds and "
             "shelter insects."),
         "look": ("The plant list's Colour and Flowers in filters find plants "
                  "by colour and month."),
         "sources": (),
         "readout": "colour"},
        {"title": "Showing it is on purpose",
         "text": (
             "A native planting can look untidy beside cut lawns. Small signs "
             "of care show it is meant: a mown edge, a path, a low fence, a "
             "bench or a small sign.",
             "The landscape architect Joan Nassauer called this an orderly "
             "frame around a messy ecosystem."),
         "look": ("In a design, Placement › Yard draws a path, a fence or a "
                  "mown edge."),
         "sources": ("Nassauer 1995",),
         "readout": ""},
    )),
)

#: The works the pages cite, in full (also in docs/REFERENCES.md).
SOURCES = {
    "Tallamy 2007": ("Doug Tallamy, Bringing Nature Home: How You Can Sustain "
                     "Wildlife with Native Plants (Timber Press, 2007)"),
    "Tallamy 2019": ("Doug Tallamy, Nature's Best Hope: A New Approach to "
                     "Conservation That Starts in Your Yard (Timber Press, "
                     "2019)"),
    "Rainer & West 2015": ("Thomas Rainer and Claudia West, Planting in a "
                           "Post-Wild World (Timber Press, 2015)"),
    "Nassauer 1995": ("Joan Iverson Nassauer, Messy Ecosystems, Orderly "
                      "Frames, Landscape Journal 14(2), 161–170 (1995)"),
    "MacIvor & Packer 2015": ("J. Scott MacIvor and Laurence Packer, 'Bee "
                              "Hotels' as Tools for Native Pollinator "
                              "Conservation: A Premature Verdict?, PLOS ONE "
                              "10(3): e0122126 (2015)"),
}


def lesson(key: str) -> dict:
    """``{key, title, pages}`` with ``{place}`` filled in."""
    for k, title, pages in LESSONS:
        if k == key:
            place = _place()
            return {"key": k, "title": title,
                    "pages": [dict(p, text=tuple(t.replace("{place}", place)
                                                 for t in p["text"]))
                              for p in pages]}
    raise KeyError(key)


def _place() -> str:
    try:
        from src import region
        return region.default().short
    except Exception:                                       # noqa: BLE001
        return "here"


# ── The landscape a lesson talks about ──────────────────────────────────────

def landscape(placed: list[dict], *, structures: Optional[list] = None,
              site_config: Optional[dict] = None, features=None,
              name: str = "", get_plant: Optional[Callable] = None) -> dict:
    """What the readouts read: the placed plants, a row per kind of plant,
    the structures, the site and the features (a saved design's existing
    trees and buildings)."""
    if get_plant is None:
        from src.db.plants import get_plant
    rows: dict = {}
    for p in placed or []:
        pid = p.get("plant_id")
        if pid is None or pid in rows:
            continue
        rows[pid] = get_plant(pid) or dict(p)
    return {"name": name, "placed": list(placed or []),
            "rows": list(rows.values()),
            "structures": list(structures or []),
            "site": dict(site_config or {}),
            "features": list(features or [])}


def from_project(project: dict, *, name: str = "",
                 get_plant: Optional[Callable] = None) -> dict:
    """:func:`landscape` for a saved design or a walk's project."""
    from src.project_store import ProjectStore
    project = project or {}
    feats = project.get("features") or []
    # A drawn pond is a pond to the lessons too (V3.71, yard_kinds).
    from src.yard_kinds import structure_defs
    structures = structure_defs(feats)
    props = project.get("properties") or {}
    return landscape(ProjectStore(project).placed_plants,
                     structures=structures,
                     site_config=props.get("site_config") or {},
                     features=feats,
                     name=name or props.get("name") or "",
                     get_plant=get_plant)


# ── Readouts ────────────────────────────────────────────────────────────────

def readout(key: str, land: dict, **kw) -> str:
    """One or two sentences on what the chosen landscape does, for the page's
    readout key, or ``""`` when there is nothing to say about it."""
    fn = _READOUTS.get(key)
    if fn is None or not land:
        return ""
    if not land.get("placed") and key not in ("frost",):
        return "Nothing is planted here yet."
    try:
        return fn(land, **kw)
    except Exception:                                       # noqa: BLE001
        return ""


def _n(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _keystone(land, *, get_keystone=None) -> str:
    if get_keystone is None:
        from src.db.fauna import keystone_rank_lepidoptera as get_keystone
    ranked = []
    for r in land["rows"]:
        n = int(get_keystone(r.get("id") or r.get("plant_id")) or 0)
        if n:
            ranked.append((n, r.get("common_name") or "a plant"))
    ranked.sort(reverse=True)
    if not ranked:
        return ("None of its plants is recorded as food for caterpillars. "
                "One willow, aspen, cherry, aster or goldenrod would change "
                "that.")
    top = ", ".join(f"{name} ({n})" for n, name in ranked[:3])
    return (f"The plants here recorded as food for the most kinds of "
            f"caterpillar: {top}.")


def _food_web(land, **_kw) -> str:
    from src.habitat_score import compute_habitat_score
    hs = compute_habitat_score(land["placed"], land["structures"])
    fw = (hs.food_web if hs else {}) or {}
    cats, birds = fw.get("n_caterpillars", 0), fw.get("n_birds", 0)
    status = fw.get("status")
    if status == "complete":
        return (f"Both ends are here: plants recorded as food for {cats} "
                f"kinds of caterpillar, and fruit or seed for {birds} kinds "
                "of bird.")
    if status == "no_birds":
        return (f"Food for {cats} kinds of caterpillar, but no fruit or seed "
                "recorded for birds. A berry or seed plant would close it.")
    if status == "no_hosts":
        return ("Fruit and seed for birds, but no plants recorded as food "
                "for caterpillars, so no food for their nestlings.")
    return "Not enough planted to say."


def _neighbours(land, *, fauna_edges=None) -> str:
    if fauna_edges is None:
        from src.db.fauna import fauna_for_plants as fauna_edges
    ids = sorted({r.get("id") or r.get("plant_id") for r in land["rows"]})
    users: dict = {}
    for e in fauna_edges(ids) or []:
        users.setdefault(e.get("id"), set()).add(e.get("plant_id"))
    if not users:
        return "No animal is recorded with these plants yet."
    one = sum(1 for ps in users.values() if len(ps) == 1)
    return (f"{len(users)} kinds of animal are recorded with its plants: "
            f"{one} with only one plant here, {len(users) - one} with two "
            "or more.")


def _over_time(land, **_kw) -> str:
    """How long its plants take to reach their size. Not ``succession``'s
    roles: those call a trembling aspen a pioneer, which it is in a forest's
    history and is not in a yard's first summers."""
    quick = middle = slow = 0
    for r in land["rows"]:
        try:
            years = float(r.get("years_to_maturity") or 0)
        except (TypeError, ValueError):
            years = 0.0
        if not years:
            continue
        if years <= 2:
            quick += 1
        elif years <= 5:
            middle += 1
        else:
            slow += 1
    return (f"Of its kinds of plant, {quick} reach their size in a year or "
            f"two, {middle} in three to five years, and {slow} take six "
            "years or more.")


def _shelter(land, **_kw) -> str:
    names = sorted({(s.get("name") or s.get("id") or "").strip()
                    for s in land["structures"]} - {""})
    if not names:
        return ("No shelter has been placed here. A brush pile or a "
                "patch of bare ground would be a start.")
    return "Placed here: " + ", ".join(names) + "."


def _ranges(land, **_kw) -> str:
    return (f"{len(land['placed'])} plants of {len(land['rows'])} kinds. "
            "Every count about them is a record, not a promise.")


def _share(land, field: str, words: dict) -> str:
    counts: dict = {}
    for r in land["rows"]:
        for v in str(r.get(field) or "").split(","):
            v = v.strip()
            if v in words:
                counts[v] = counts.get(v, 0) + 1
    if not counts:
        return ""
    parts = [f"{counts[k]} {w}" for k, w in words.items() if counts.get(k)]
    said = parts[0] if len(parts) == 1 else (
        ", ".join(parts[:-1]) + " and " + parts[-1])
    return (f"Of its {len(land['rows'])} kinds of plant, {said}; many take "
            "more than one.")


def _sun(land, **_kw) -> str:
    return _share(land, "sun_requirement", {
        "full_sun": "take full sun", "partial_shade": "part shade",
        "full_shade": "shade"})


def _water(land, **_kw) -> str:
    return _share(land, "water_needs", {
        "low": "take dry ground", "medium": "moist ground",
        "high": "wet ground"})


def _soil(land, **_kw) -> str:
    site = land["site"]
    for key in ("soil_texture", "soil_type", "soil"):
        if site.get(key):
            return f"The soil noted for this design: {site[key]}."
    if site.get("soil_ph"):
        return f"The soil pH noted for this design: {site['soil_ph']}."
    return ("No soil is noted for this landscape. In a design, Site › Site "
            "Info reads it for your pin.")


def _slope(land, **_kw) -> str:
    if land["site"].get("latitude") is None:
        return "A walk is drawn on flat ground."
    return ("With View › Advanced tools on, Site › Slope reads this "
            "design's slope from the elevation data.")


def _wind(land, **_kw) -> str:
    if land["site"].get("latitude") is None:
        return ""
    return ("With View › Advanced tools on, Site › Wind reads this "
            "design's winds for its pin.")


def _frost(land, **_kw) -> str:
    from src import region_climate
    dates = region_climate.frost_dates(land["site"])
    if not dates:
        return "No frost dates are known for this pin."
    return (f"Typical for the region: last frost {region_climate.date_words(dates['last'])}, "
            f"first frost {region_climate.date_words(dates['first'])}, about "
            f"{dates['free_days']} days between ({dates['label']}).")


def _already(land, **_kw) -> str:
    kinds = {"existing_tree": ("tree", "trees"),
             "existing_building": ("building", "buildings"),
             "canopy_footprint": ("tree crown", "tree crowns")}
    counts: dict = {}
    for f in land["features"]:
        props = f.get("properties") or {}
        k = "" if props.get("to_plant") else props.get("element_type")
        if k in kinds:
            counts[k] = counts.get(k, 0) + 1
    if not counts:
        return ("Nothing that was already there is marked here: no trees "
                "or buildings.")
    return "Marked as already there: " + ", ".join(
        _n(n, *kinds[k]) for k, n in counts.items()) + "."


def _layout(land, **_kw) -> str:
    return ""


def _height(land, **_kw) -> str:
    low = mid = tall = 0
    for r in land["rows"]:
        try:
            h = float(r.get("mature_height_m") or r.get("mature_height_meters")
                      or 0)
        except (TypeError, ValueError):
            h = 0.0
        if not h:
            continue
        if h < 0.5:
            low += 1
        elif h <= 1.5:
            mid += 1
        else:
            tall += 1
    return (f"Grown, {low} of its kinds of plant stay under half a metre, "
            f"{mid} reach up to a metre and a half, and {tall} grow taller.")


def _layers(land, **_kw) -> str:
    words = {"tree": ("tree", "trees"), "shrub": ("shrub", "shrubs"),
             "wildflower": ("wildflower", "wildflowers"),
             "grass": ("grass", "grasses"), "sedge": ("sedge", "sedges"),
             "groundcover": ("groundcover", "groundcovers")}
    counts: dict = {}
    for r in land["rows"]:
        t = (r.get("plant_type") or "").lower()
        if t in words:
            counts[t] = counts.get(t, 0) + 1
    return "Its kinds of plant: " + ", ".join(
        _n(n, *words[t]) for t, n in counts.items()) + "."


def _drifts(land, **_kw) -> str:
    per: dict = {}
    for p in land["placed"]:
        per[p.get("plant_id")] = per.get(p.get("plant_id"), 0) + 1
    groups = sum(1 for n in per.values() if n >= 3)
    singles = sum(1 for n in per.values() if n == 1)
    return (f"{groups} of its plants are planted three or more times, and "
            f"{singles} only once.")


def _colour(land, **_kw) -> str:
    import calendar
    from src.habitat_score import parse_month_range
    months: dict = {}
    for r in land["rows"]:
        for m in parse_month_range(r.get("bloom_period") or ""):
            months[m] = months.get(m, 0) + 1
    season = [m for m in range(4, 11)]
    gaps = [calendar.month_name[m] for m in season if not months.get(m)]
    busiest = max(months, key=months.get) if months else 0
    out = ""
    if busiest:
        out = (f"Most in flower in {calendar.month_name[busiest]} "
               f"({months[busiest]} kinds).")
    if gaps:
        out += " Nothing recorded in flower in " + ", ".join(gaps) + "."
    else:
        out += " Something in flower every month from April to October."
    return out.strip()


_READOUTS = {
    "keystone": _keystone, "food_web": _food_web, "neighbours": _neighbours,
    "over_time": _over_time, "shelter": _shelter, "ranges": _ranges,
    "sun": _sun, "water": _water, "soil": _soil, "slope": _slope,
    "wind": _wind, "frost": _frost, "already": _already, "layout": _layout,
    "height": _height, "layers": _layers, "drifts": _drifts,
    "colour": _colour,
}
