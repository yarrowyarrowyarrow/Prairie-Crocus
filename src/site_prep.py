"""
site_prep.py — what to do to the ground BEFORE anything gets planted (F43).

Design principle P8 (repair is more sophisticated than creation — the ground is
the first thing being repaired, and the prep sequence is part of the design, not
a footnote), P9 (uncertainty is a feature — the app's soil figure is usually a
*regional estimate*, and a sheet that spends the user's money off a regional
estimate is lying with numbers) and P11 (drive the user outside — most of this
is decided by a jar of soil and your hands, not by the screen) — see
docs/DESIGN_PHILOSOPHY.md.

Two things make this sheet different from generic garden advice.

**It usually tells you not to amend.** The reflex — dig in compost, add
topsoil, fertilise — is imported from vegetable gardening and is actively wrong
for a native planting. Prairie and parkland natives evolved in these soils; a
fertility spike favours the weeds that outcompete them, and rich topsoil over a
compacted base gives roots a shallow layer to circle in. The default here is
*decompact, don't enrich*, which is the well-supported restoration position and
also the one that saves the user money.

**It says how sure it is.** ``fetch_soil`` returns pH and texture from a
downloaded raster where the pack is installed, and from a *regional
approximation* otherwise — and the `source` field says which. A sheet that turns
a regional guess into "add 5 cm of compost over 88 m²" has invented precision
worth real dollars. Where the reading is regional this sheet says so and points
at the two things that settle it: a jar test you can do this afternoon, and a
lab test for the price of one shrub.

Qt-free, dependency-injectable, JSON-serialisable.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Callable, Optional

# ── Texture → what it means for planting ─────────────────────────────────────
# Keyed off the USDA classes src.property_data._texture_class emits. The advice
# is about STRUCTURE (drainage, compaction, root penetration), not fertility —
# see the module docstring on why fertility advice is mostly wrong here.
_TEXTURE_ADVICE = {
    "Clay": ("heavy clay",
             "Holds water and packs hard. Loosen the top 20–30 cm with a fork, "
             "without turning it over, on a day it crumbles and doesn't "
             "smear.",
             ("dry_out", "deep_loosen")),
    "Silty clay": ("heavy clay", None, ("dry_out", "deep_loosen")),
    "Sandy clay": ("clay", None, ("deep_loosen",)),
    "Clay loam": ("clay loam",
                  "Fork the top 15–20 cm where it has been driven or walked "
                  "on. Leave the rest.",
                  ("deep_loosen",)),
    "Silty clay loam": ("clay loam", None, ("deep_loosen",)),
    "Sandy clay loam": ("sandy clay loam", None, ()),
    "Loam": ("loam",
             "The easy case: it needs nothing added.", ()),
    "Silt loam": ("silt loam", None, ()),
    "Silt": ("silt",
             "Packs down and crusts after rain. Loosen it where it is packed "
             "hard, and keep it mulched.",
             ("crust",)),
    "Sandy loam": ("sandy loam", None, ("drought",)),
    "Loamy sand": ("sandy",
                   "Drains and dries out fast. Choose plants that take dry "
                   "ground, and mulch the surface.", ("drought",)),
    "Sand": ("sand", None, ("drought",)),
}

#: Whose advice a class with none of its own reads. Six classes had no text and
#: no neighbour sharing their label, so the plan printed "None" as the advice
#: (V3.19 review of QF-11: the montane and Peace River atlas rows).
_BORROWS_ADVICE = {
    "Silty clay": "Clay", "Sandy clay": "Clay",
    "Silty clay loam": "Clay loam", "Sandy clay loam": "Clay loam",
    "Silt loam": "Loam",
    "Sandy loam": "Loamy sand", "Sand": "Loamy sand",
}

_TEXTURE_FALLBACK = (
    "",
    "Do the jar test first: it says how to loosen your soil.",
    (),
)

# Mulch depth, in centimetres — a range, because it depends on the material and
# how weedy the ground was.
MULCH_DEPTH_CM = (5, 8)

#: Lawn-removal methods, with their honest time cost. Ordered by how well they
#: serve the planting, not by speed.
LAWN_METHODS = (
    {
        "key": "sheet",
        "title": "Sheet mulch (smother)",
        "detail": "Mow low, water, and overlap plain cardboard with no tape "
                  "or glossy print. Top it with 8–10 cm of wood chip. Plant "
                  "through holes cut in it.",
        "timing": "Lay in fall to plant the next spring, or allow 3–6 months",
        "why": "The best result for the least work, if you can wait.",
    },
    {
        "key": "sod_cut",
        "title": "Cut and lift the sod",
        "detail": "Rent a sod cutter, or slice and roll by hand. Compost the "
                  "turf face-down.",
        "timing": "Plant the same week",
        "why": "The fast way. Some topsoil goes with the sod, and the first "
               "year is weedier.",
    },
    {
        "key": "solarize",
        "title": "Solarise",
        "detail": "Pin clear plastic tight over mown, watered turf in the "
                  "hottest part of summer.",
        "timing": "6–10 weeks of summer heat",
        "why": "Only for tough weeds like quackgrass: it kills the life in "
               "the soil too.",
    },
)


@dataclass
class PrepStep:
    """One thing to do, in order, before planting."""
    order: int
    title: str
    detail: str
    when: str = ""
    #: 'measured' — from real data for this site; 'regional' — from a regional
    #: approximation; 'general' — true anywhere in the app's range. The sheet
    #: never hides which it is (P9).
    basis: str = "general"


@dataclass
class SitePrep:
    steps: list = field(default_factory=list)
    soil_line: str = ""
    soil_basis: str = "unknown"        # measured | regional | unknown
    ph_line: str = ""
    ph_mismatch: list = field(default_factory=list)   # species that won't like it
    lawn_line: str = ""
    mulch_m3_low: float = 0.0
    mulch_m3_high: float = 0.0
    #: The gravel and the road crush to buy, in words; "" with none (V5.22).
    gravel_line: str = ""
    caveats: list = field(default_factory=list)

    def as_dict(self) -> dict:
        d = asdict(self)
        d["steps"] = [asdict(s) if not isinstance(s, dict) else s
                      for s in self.steps]
        return d


# ── Reading the site ─────────────────────────────────────────────────────────

def _soil_basis(site_config: dict) -> str:
    """How much the soil figures can be trusted.

    ``fetch_soil`` sets ``fallback: True`` and a ``source`` naming the regional
    atlas when it could not sample a real raster. That distinction is the whole
    basis of this sheet's honesty, so it is read explicitly rather than assumed.
    """
    soil = (site_config or {}).get("soil") or {}
    if not soil:
        # The flat fields are written by soil_flow from whatever source ran; with
        # no cached dict to check we cannot claim a measurement.
        if (site_config or {}).get("soil_texture") or \
                (site_config or {}).get("soil_ph") is not None:
            return "regional"
        return "unknown"
    if soil.get("fallback"):
        return "regional"
    return "measured"


def _texture_of(site_config: dict) -> str:
    sc = site_config or {}
    texture = (sc.get("soil_texture") or "").strip()
    if not texture:
        summary = ((sc.get("soil") or {}).get("summary") or {})
        texture = (summary.get("texture_class") or "").strip()
    return texture_class(texture)


def texture_class(raw) -> str:
    """The texture class a soil source names, spelled as the table above keys
    it ("Sandy loam"), whatever spelling the source used (V3.19, QF-11).

    The regional atlas writes ``loam`` and ``sandy_loam``; SoilGrids and the
    soil pack write ``Loam`` and ``Sandy loam``. Only the second matched, so on
    the regional reading every site's plan said "Soil: loam — unknown texture",
    calling loam, a texture, unknown (R24). A name the table does not hold
    comes back tidied rather than dropped, and nothing gives "".
    """
    text = " ".join(str(raw or "").replace("_", " ").split())
    if not text:
        return ""
    for name in _TEXTURE_ADVICE:
        if name.lower() == text.lower():
            return name
    return text[:1].upper() + text[1:].lower()


def _ph_of(site_config: dict) -> Optional[float]:
    sc = site_config or {}
    ph = sc.get("soil_ph")
    if ph is None:
        ph = ((sc.get("soil") or {}).get("summary") or {}).get("ph_top")
    try:
        return float(ph) if ph is not None else None
    except (TypeError, ValueError):
        return None


def ph_mismatches(placed_plants: list, ph: Optional[float],
                  get_plant: Optional[Callable] = None,
                  tolerance: float = 0.5) -> list[str]:
    """Species in the design whose recorded pH bracket doesn't contain ``ph``.

    Uses the same slack the plant search does (``_SOIL_PH_TOLERANCE``) — a
    regional pH estimate is coarse, and flagging a species over 0.1 of a pH unit
    would be noise dressed as advice. Species with no recorded bracket are not
    flagged: silence in the data is not evidence of a problem.
    """
    if ph is None:
        return []
    if get_plant is None:
        from src.db.plants import get_plant as _gp             # noqa: PLC0415
        get_plant = _gp
    out: list[str] = []
    seen = set()
    for p in placed_plants or []:
        pid = p.get("plant_id")
        if pid is None or pid in seen:
            continue
        seen.add(pid)
        plant = get_plant(pid) or {}
        lo, hi = plant.get("soil_ph_min"), plant.get("soil_ph_max")
        if lo is None or hi is None:
            continue
        try:
            lo, hi = float(lo), float(hi)
        except (TypeError, ValueError):
            continue
        if not (lo - tolerance) <= ph <= (hi + tolerance):
            name = plant.get("common_name") or p.get("common_name") or "?"
            out.append(f"{name} (prefers pH {lo:g}–{hi:g})")
    return sorted(out)


# ── The sheet ────────────────────────────────────────────────────────────────

def _path_step(surface: str, deep: float, m2: float, what: str) -> PrepStep:
    """Laying a path of gravel or of wood chips, or a patio of gravel, before
    the beds (V5.22); ``what`` says which."""
    from src import loose_ground as lg
    much = {material: lg.cubic_words(some) for material, some in
            lg.path_cubic(surface, deep, m2).items()}
    if surface == lg.WOOD_CHIPS:
        title = f"Lay the wood-chip {what}"
        detail = (f"Overlap plain cardboard on the ground over {m2:.0f} m² and "
                  f"put {deep:g} cm of wood chip on it, roughly "
                  f"{much[lg.WOOD_CHIPS]}. There is nothing to dig.  It breaks "
                  "down: top it up every year or two.")
    elif lg.ROAD_CRUSH not in much:
        title = f"Lay the gravel {what}"
        detail = (f"Rake {deep:g} cm of gravel level over {m2:.0f} m², roughly "
                  f"{much[lg.GRAVEL]}, on firm ground.")
    else:
        title = f"Lay the gravel {what}"
        detail = (f"Dig out {deep:g} cm over {m2:.0f} m². Spread "
                  f"{deep - lg.TOP_CM:g} cm of road crush, roughly "
                  f"{much[lg.ROAD_CRUSH]}, a layer at a time, damp each and "
                  f"tamp it hard. Rake {lg.TOP_CM:g} cm of gravel level on it, "
                  f"roughly {much[lg.GRAVEL]}.  An edge of stone, steel or "
                  "wood keeps it out of the beds.")
    return PrepStep(order=0, title=title, detail=detail,
                    when="Before the beds, so that nothing heavy crosses them "
                         "afterwards", basis="measured")


def build_site_prep(site_config: dict, placed_plants: Optional[list] = None, *,
                    bed_area_m2: float = 0.0,
                    lawn_summary: Optional[dict] = None,
                    get_plant: Optional[Callable] = None,
                    ground=None) -> SitePrep:
    """Assemble the do-this-first sheet for a site and its design. ``ground``
    is what its paths and beds are covered with (``loose_ground.of``, V5.22):
    the amounts here are then the ones that are priced, wood chips for the beds
    under them and gravel for the others; without it every bed is mulched with
    wood chips."""
    sc = site_config or {}
    basis = _soil_basis(sc)
    texture = _texture_of(sc)
    ph = _ph_of(sc)
    prep = SitePrep(soil_basis=basis)

    label, advice, flags = _TEXTURE_ADVICE.get(texture, (None, None, None)) \
        if texture else (None, None, None)
    if label is None:
        label, advice, flags = _TEXTURE_FALLBACK
    if advice is None:
        # A class that shares its advice with a neighbour (e.g. Silty clay →
        # Clay): reuse the neighbour's text rather than duplicating it, and
        # the jar test if even that is missing, so no step says "None".
        advice = (_TEXTURE_ADVICE.get(_BORROWS_ADVICE.get(texture, ""),
                                      (None, None, None))[1]
                  or _TEXTURE_FALLBACK[1])
    # What is known, plainly: "Soil: loam", or "Soil: not known yet" (V3.19,
    # QF-11). The advice below says what the texture means; this names it.
    # With a pH and no texture it is the texture that is not known, or the
    # line would call a soil unknown beside its own pH.
    if texture:
        prep.soil_line = texture.lower()
    else:
        prep.soil_line = ("texture not known yet" if ph is not None
                          else "not known yet")

    order = 1
    paths = [_path_step(*path) for path in ground.paths] if ground else []

    def lay_the_paths() -> None:
        nonlocal order
        while paths:
            step = paths.pop(0)
            step.order, order = order, order + 1
            prep.steps.append(step)

    # 1. Removing what's there. This is the step that actually converts lawn to
    #    habitat, so it leads (P8).
    lawn_m2 = float((lawn_summary or {}).get("lawn_remaining_m2") or 0.0)
    converted_m2 = float((lawn_summary or {}).get("converted_m2") or 0.0)
    # A bed on bare ground has nothing to clear (V3.82, F292: a bed says what
    # is there now); a bed with no answer, drawn before V3.82, is cleared as
    # every bed was.
    bare_m2 = float((lawn_summary or {}).get("bare_beds_m2") or 0.0)
    area = (max(lawn_m2, bed_area_m2 - bare_m2) if bed_area_m2
            else lawn_m2 + converted_m2)
    if area <= 0.5 and bare_m2 > 0:
        prep.lawn_line = "Nothing to clear: the beds are bare ground"
        prep.steps.append(PrepStep(
            order=order, title="Nothing to clear first",
            detail="Your beds are on bare ground. Pull any weeds before you "
                   "plant.",
            basis="general"))
        order += 1
    elif lawn_m2 > 0 or converted_m2 > 0 or bed_area_m2 > 0:
        prep.lawn_line = (
            f"About {area:.0f} m² to clear"
            if area > 0 else "Area not measured yet")
        for method in LAWN_METHODS:
            prep.steps.append(PrepStep(
                order=order, title=f"Clear the ground: {method['title'].lower()}",
                detail=f"{method['detail']}  {method['why']}",
                when=method["timing"], basis="general"))
            order += 1
    else:
        lay_the_paths()                  # with no bed, they are the work there is
        prep.steps.append(PrepStep(
            order=order,
            title="Clear what is growing there now",
            # The lawn and its conversion zones are drawn from Placement ›
            # Yard (V3.72; Draw › Shape from V3.07); this pointed at Site →
            # Features, which holds buildings and trees (V3.19, QF-11, R24).
            detail="Draw your beds on the map first, from Placement › Yard, "
                   "and say whether each is on lawn now. This page then says "
                   "how much there is to clear.",
            basis="general"))
        order += 1

    lay_the_paths()          # while a wheelbarrow may still go anywhere (V5.22)

    # 2. Structure, not fertility — the sheet's contrarian core.
    prep.steps.append(PrepStep(
        order=order,
        title="Loosen the soil, but don't feed it",
        detail=(f"{advice}  Don't add compost or topsoil: it helps the weeds "
                "more than the plants. Just loosen any ground that is packed "
                "hard."),
        when="Right before planting, when the soil is moist but not wet",
        basis="regional" if texture and basis != "measured" else
              ("measured" if texture else "general")))
    order += 1

    if "drought" in (flags or ()):
        prep.steps.append(PrepStep(
            order=order, title="Sandy ground: water deeply in the first summer",
            detail="Compost dug into sand is gone in a season or two. Plants "
                   "that take dry ground, and mulch, do more.",
            basis="general"))
        order += 1
    if "dry_out" in (flags or ()):
        prep.steps.append(PrepStep(
            order=order, title="Never dig heavy clay wet",
            detail="Squeeze a handful. If it smears, wait: digging it wet "
                   "spoils it for years.",
            when="Every day you plan to dig",
            basis="general"))
        order += 1

    # 3. Mulch — the one material worth buying, sized as a range.
    from src import loose_ground                                # noqa: PLC0415
    if ground is not None:
        area = ground.chips_m2 if ground.chips_m2 >= 0.05 else 0.0
    lo, hi = loose_ground.cover_cubic(area)
    chips = ground.of(loose_ground.WOOD_CHIPS) if ground else (lo, hi)
    prep.mulch_m3_low, prep.mulch_m3_high = (round(v, 1) for v in chips)
    if area > 0:
        prep.steps.append(PrepStep(
            order=order, title="Mulch the surface after planting",
            detail=(f"{MULCH_DEPTH_CM[0]}–{MULCH_DEPTH_CM[1]} cm of wood chip "
                    f"over {area:.0f} m², roughly {lo:.1f}–{hi:.1f} m³. Keep "
                    f"it off the stems. Tree services often give chips away. "
                    f"Don't use dyed bark or landscape fabric."),
            when="Right after planting, then top up every 2–3 years",
            basis="measured"))
        order += 1
    if ground is not None and ground.gravel_m2 >= 0.05:
        much = loose_ground.cubic_words(
            loose_ground.cover_cubic(ground.gravel_m2))
        prep.steps.append(PrepStep(
            order=order, title="Spread the gravel after planting",
            detail=(f"{MULCH_DEPTH_CM[0]}–{MULCH_DEPTH_CM[1]} cm of gravel over "
                    f"{ground.gravel_m2:.0f} m², roughly {much}, around the "
                    "plants and off their stems.  It suits dry, sunny ground, "
                    "and is hard to take out again. Under trees and in shade, "
                    "wood chips do better."),
            when="Right after planting. Rake it clean of leaves each spring",
            basis="measured"))
        order += 1
    if ground is not None:
        prep.gravel_line = " and ".join(
            f"{loose_ground.cubic_words(ground.of(material))} of {words}"
            for material, words in ((loose_ground.GRAVEL, "gravel"),
                                    (loose_ground.ROAD_CRUSH, "road crush"))
            if ground.of(material)[1] > 0)

    # 4. Ground-nesting bees need bare ground — the step every mulch guide
    #    forgets, and the app has the data to know it matters here.
    prep.steps.append(PrepStep(
        order=order, title="Leave some ground bare",
        detail="About 70% of native bees nest in bare soil. Leave them a "
               "sunny patch with no mulch, even one square metre on a "
               "south-facing edge.",
        basis="general"))
    order += 1

    # ── pH ───────────────────────────────────────────────────────────────────
    if ph is not None:
        prep.ph_line = f"pH {ph:.1f}"
        prep.ph_mismatch = ph_mismatches(placed_plants or [], ph, get_plant)
        if prep.ph_mismatch:
            n = len(prep.ph_mismatch)
            prep.steps.append(PrepStep(
                order=order,
                title=f"{n} plants may not suit this pH"
                      if n != 1 else "One plant may not suit this pH",
                detail=("Swap them. Changing a bed's pH costs a lot and doesn't "
                        "last. "
                        + "; ".join(prep.ph_mismatch[:6])
                        + ("…" if len(prep.ph_mismatch) > 6 else "")),
                basis="regional" if basis != "measured" else "measured"))
            order += 1
    elif texture:
        prep.ph_line = "pH not known for this site yet"
    # With neither known, "Soil: not known yet" has said it once (V3.19, QF-11).

    # ── Honesty about the numbers above ──────────────────────────────────────
    if basis == "regional":
        prep.caveats.append(
            "These soil figures are an average for your area and could be "
            "well off. Do the jar test before you spend money on soil. A lab "
            "test costs about as much as one shrub.")
    elif basis == "unknown":
        prep.caveats.append(
            "No soil data for this yard yet. Put your yard's pin on the map "
            "for an estimate, and do the jar test.")
    else:
        prep.caveats.append(
            "The soil figures are for your location, from the Gridded Soil "
            "Landscapes of Canada, and average a wide area. A jar test of your "
            "own soil is better.")
    return prep


def render_prep_text(prep: SitePrep) -> str:
    """Plain-text section for the Planting Plan export."""
    lines = ["SITE PREP: DO THIS FIRST", "=" * 44, ""]
    lines.append(f"Soil:  {prep.soil_line}")
    if prep.ph_line:
        lines.append(f"       {prep.ph_line}")
    if prep.lawn_line:
        lines.append(f"Area:  {prep.lawn_line}")
    if prep.mulch_m3_low:
        lines.append(f"Mulch: {prep.mulch_m3_low:.1f}–{prep.mulch_m3_high:.1f} m³ "
                     f"of wood chip")
    if prep.gravel_line:
        lines.append(f"Stone: {prep.gravel_line}")
    lines.append("")
    for step in prep.steps:
        lines.append(f"{step.order}. {step.title}")
        for chunk in _wrap(step.detail, 68):
            lines.append(f"   {chunk}")
        if step.when:
            lines.append(f"   When: {step.when}")
        lines.append("")
    if prep.caveats:
        lines.append("HOW SURE IS THIS?")
        lines.append("-" * 44)
        for caveat in prep.caveats:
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
