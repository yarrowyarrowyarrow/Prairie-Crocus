"""
src/conversion_plan.py — the year-by-year lawn → habitat conversion schedule (F17).

Design principle P8 (repair is more sophisticated than creation — restoration as a
staged plan, not a single install day) and P4 (time is the most undervalued design
variable) — see docs/DESIGN_PHILOSOPHY.md.

Pure / Qt-free and dependency-injectable so the planning panel, the Planting Plan
text export, the PDF and the tests share one definition. It crosses three things
the app already knows:

  * the drawn conversion zones (``lawn_zones.conversion_summary`` → how much lawn
    is being converted, and how much is already underway);
  * the restoration-stage timeline (``succession.restoration_stage`` → what each
    year looks like ecologically: first wildflowers → matrix → shrubs → climax);
  * the design's own plants, grouped by successional role (woody structure /
    pioneers / matrix / self-spreaders / climax),

into an ordered "remove this / plant that, when" task list. The cadence is
deliberately given as honest year *ranges*, never false day-precision (P9).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import NamedTuple

from src import succession


# Spread habits that mark a self-spreader (kept in step with planting_plan).
_SPREADERS = ("self_seeding", "slow_spreader", "aggressive_rhizomatous")

# Milestone years the schedule is anchored on — one per restoration_stage band
# (see succession.restoration_stage thresholds): planting, first wildflowers,
# flowers and grasses fill in, shrubs establishing, grown in.
MILESTONES = [
    (0, "Year 0"),
    (1, "Years 1–2"),
    (3, "Years 3–4"),
    (5, "Years 5–9"),
    (10, "Year 10+"),
]

_NAME_CAP = 4


#: The sign beside each kind of job (``glyphs.job``).
SIGNS = ("clear", "plant", "water", "dry", "weed", "cut", "look")


class Job(NamedTuple):
    """One of a stage's tasks as Design › Over time says it (V5.03): a sign, a
    few words, and the plants it is about, which the page names on asking and
    the printed plan in its sentence."""
    sign: str
    words: str
    names: tuple = ()


@dataclass
class ConversionStage:
    """One band of the schedule: a year range, its restoration stage, and the
    ordered tasks for that band, each said twice: a sentence for the printed
    plan (``tasks``) and a few words for the page (``jobs``)."""
    year_label: str
    stage: str
    tasks: list   # list[str]
    jobs: list = field(default_factory=list)     # list[Job], in step with it


@dataclass
class ConversionSchedule:
    """A whole lawn → habitat conversion as an ordered, staged task list."""
    stages: list           # list[ConversionStage]
    target_m2: float       # lawn ground being converted (lawn + restoration zones)
    converted_m2: float    # of that, the area already underway
    species_count: int
    total_plants: int
    ground_m2: float = 0.0  # what a plan for the whole yard clears (V5.13)

    @property
    def has_zones(self) -> bool:
        return self.target_m2 > 0 or self.ground_m2 > 0

    def said(self) -> str:
        """What the years turn into habitat, in a sentence."""
        lawn = _area_str(self.target_m2)
        if self.ground_m2 > self.target_m2:
            return (f"Planting about {_area_str(self.ground_m2)} of your yard"
                    + (f", {lawn} of it lawn now." if self.target_m2 else "."))
        begun = (f", {_area_str(self.converted_m2)} of it already begun"
                 if self.converted_m2 > 0 else "")
        return f"Turning about {lawn} of lawn into habitat{begun}."


def _names(names: list[str], cap: int = _NAME_CAP) -> str:
    """Compact a name list to ``a, b, c +N more``."""
    names = [n for n in names if n]
    if not names:
        return ""
    if len(names) <= cap:
        return ", ".join(names)
    return ", ".join(names[:cap]) + f" +{len(names) - cap} more"


def stage_index(year: int) -> int:
    """Which of :data:`MILESTONES` ``year`` falls in."""
    return max(i for i, (first, _w) in enumerate(MILESTONES)
               if i == 0 or year >= first)


def names_words(names, most: int = 12) -> str:
    """The plants a job is about, by name."""
    names = sorted(names)
    more = len(names) - most
    return ", ".join(names[:most]) + (f" and {more} more" if more > 0 else "")


def _area_str(m2: float) -> str:
    return f"{m2:,.0f} m²" if m2 < 10000 else f"{m2 / 10000:.2f} ha"


def _classify(placed_plants, get_plant) -> dict:
    """Group the design's distinct species by the role they play in the
    conversion: woody structure, pioneers, matrix, self-spreading fill, climax.
    A species can appear in more than one group (a slow climax tree is both
    'woody' — planted first — and 'climax' — defining the canopy later), but in
    one of the two that are planted in the first year: a Pussy Willow was on
    both lines, with the shrubs and as a quick starter (V5.13)."""
    woody: list[str] = []
    pioneer: list[str] = []
    brief: list[str] = []
    matrix: list[str] = []
    fill: list[str] = []
    climax: list[str] = []
    types: list[str] = []
    seen: set = set()
    for p in placed_plants or []:
        pid = p.get("plant_id") if isinstance(p, dict) else p
        if pid is None or pid in seen:
            continue
        seen.add(pid)
        plant = get_plant(pid) or {}
        name = plant.get("common_name") or (
            p.get("common_name") if isinstance(p, dict) else None) or "?"
        ptype = (plant.get("plant_type") or "").strip().lower()
        role = succession.successional_role(plant)
        spreader = (plant.get("spread_habit") or "").strip().lower() in _SPREADERS
        if ptype in ("tree", "shrub", "vine"):
            woody.append(name)
            types.append(ptype)
        elif role == "pioneer":
            pioneer.append(name)
        if role == "climax":
            climax.append(name)
        if succession.lives_briefly(plant):
            brief.append(name)
        if spreader:
            fill.append(name)
        elif ptype in ("herb", "groundcover", "root") and role != "pioneer":
            matrix.append(name)
    kinds = [f"{t}s" for t in ("tree", "shrub", "vine") if t in types]
    return {"woody": woody, "pioneer": pioneer, "brief": brief, "matrix": matrix,
            "fill": fill, "climax": climax,
            "woody_words": ", ".join(kinds[:-1]) + (
                " and " if len(kinds) > 1 else "") + "".join(kinds[-1:])}


def _job(sign: str, words: str, names=()) -> Job:
    """A job, with how many kinds it is about when it is about some."""
    n = len(names)
    if n:
        words += f": {n} kind{'' if n == 1 else 's'}"
    return Job(sign, words, tuple(names))


def build_conversion_schedule(placed_plants, summary=None,
                              get_plant=None) -> ConversionSchedule:
    """Build the year-by-year conversion schedule.

    ``placed_plants`` are placed-plant dicts (carrying ``plant_id``); ``summary``
    is an optional ``lawn_zones.summary_of`` result (its ``by_stage`` gives the
    lawn area being converted, its ``ground_m2`` what a plan for the whole yard
    clears). ``get_plant`` is injectable for tests.
    The schedule is always built — even with no drawn zones the plant-driven
    cadence is useful — but the lawn-removal step only appears when there is lawn
    ground to convert."""
    if get_plant is None:
        from src.db.plants import get_plant as _gp
        get_plant = _gp

    by_stage = (summary or {}).get("by_stage") or {}
    lawn = float(by_stage.get("lawn", 0.0))
    converted = float(by_stage.get("converted", 0.0))
    target = lawn + converted
    ground = float((summary or {}).get("ground_m2") or 0.0)

    groups = _classify(placed_plants, get_plant)
    woody, pioneer = groups["woody"], groups["pioneer"]
    matrix, fill, climax = groups["matrix"], groups["fill"], groups["climax"]
    woods = groups["woody_words"]

    distinct = {p.get("plant_id") for p in (placed_plants or [])
                if (p.get("plant_id") if isinstance(p, dict) else p) is not None}
    total_plants = sum(1 for p in (placed_plants or [])
                       if (p.get("plant_id") if isinstance(p, dict) else p) is not None)

    def stage_for(year: int) -> str:
        return succession.restoration_stage(year)

    stages: list[ConversionStage] = []

    # ── Year 0 — site prep & planting ─────────────────────────────────────
    y0: list[str] = []
    j0: list[Job] = []
    if ground > target:
        y0.append(f"Clear the ground you plant, ~{_area_str(ground)} "
                  "(sheet-mulch in fall, or strip / solarize in spring).")
        j0.append(Job("clear", f"Clear {_area_str(ground)} of ground"))
    elif target > 0:
        y0.append(
            f"Remove or smother the turf over ~{_area_str(target)} "
            f"(sheet-mulch in fall, or strip / solarize in spring)."
        )
        j0.append(Job("clear", f"Lift or smother {_area_str(target)} of turf"))
    if woody:
        y0.append(f"Plant the woody structure first: {_names(woody)}.")
        j0.append(_job("plant", f"Plant the {woods} first", woody))
    # The role is "pioneer" inside; a person reads "quick starters" (V3.19,
    # WD-6).
    if pioneer:
        y0.append(f"Plant quick starters to hold the soil: {_names(pioneer)}.")
        j0.append(_job("plant", "Then quick starters, to hold the soil",
                       pioneer))
    if total_plants and not woody and not pioneer:
        y0.append("Plant the design, working outward from the largest plants.")
        j0.append(Job("plant", "Plant the largest first, and work outward"))
    y0.append("Mulch the new beds and water everything in.")
    j0.append(Job("water", "Mulch the beds and water everything in"))
    stages.append(ConversionStage(MILESTONES[0][1], stage_for(0), y0, j0))

    # ── Years 1–2 — first wildflowers ─────────────────────────────────────
    y1 = [
        "Water through the first season or two to establish roots.",
        "Spot-weed as the planting knits together.",
    ]
    j1 = [Job("water", "Water through the first summer or two"),
          Job("weed", "Weed until the plants knit together")]
    # Only the ones that do (V5.13, F492): this said it of every quick starter,
    # and a fireweed or a goldenrod comes up first and stays.
    if groups["brief"]:
        one = len(groups["brief"]) == 1
        y1.append(
            f"{_names(groups['brief'])} {'lives' if one else 'live'} only a "
            f"year or two. Let {'it' if one else 'them'} seed about: there "
            f"will be fewer as the others fill in."
        )
        j1.append(_job("look", "Let the ones that live a year or two seed "
                       "about", groups["brief"]))
    stages.append(ConversionStage(MILESTONES[1][1], stage_for(1), y1, j1))

    # ── Years 3–4 — flowers and grasses fill in ───────────────────────────
    y3: list[str] = []
    j3: list[Job] = []
    if matrix:
        y3.append(f"Plant into the gaps between: {_names(matrix)}.")
        j3.append(_job("plant", "Plant into the gaps between", matrix))
    y3.append("Taper watering as the planting deepens its roots.")
    j3.append(Job("water", "Water less as the roots go deeper"))
    if fill:
        y3.append(f"Let self-spreaders ({_names(fill)}) seed into the gaps.")
        j3.append(_job("look", "Let the self-spreaders seed about", fill))
    stages.append(ConversionStage(MILESTONES[2][1], stage_for(3), y3, j3))

    # ── Years 5–9 — shrubs establishing ───────────────────────────────────
    y5 = [
        "Stop routine irrigation — the planting should now carry itself.",
        "Thin or divide only where plants crowd each other.",
    ]
    j5 = [Job("dry", "Stop watering, except in a drought"),
          Job("cut", "Thin only where plants crowd each other")]
    if woody:
        y5.append(f"Shrubs and young trees ({_names(woody)}) close in.")
        j5.append(_job("look", f"The {woods} close in", woody))
    stages.append(ConversionStage(MILESTONES[3][1], stage_for(5), y5, j5))

    # ── Year 10+ — grown in ───────────────────────────────────────────────
    y10: list[str] = []
    j10: list[Job] = []
    if climax:
        y10.append(f"The slow trees ({_names(climax)}) become the canopy.")
        j10.append(_job("look", "The slow trees become the canopy", climax))
    y10.append("Annual late-winter cut-back of perennials; no irrigation needed.")
    j10.append(Job("cut", "Cut back once a year, in late winter"))
    j10.append(Job("dry", "No watering needed"))
    stages.append(ConversionStage(MILESTONES[4][1], stage_for(10), y10, j10))

    return ConversionSchedule(
        stages=stages,
        target_m2=round(target, 1),
        converted_m2=round(converted, 1),
        species_count=len(distinct),
        total_plants=total_plants,
        ground_m2=round(ground, 1),
    )


def render_schedule_text(schedule: ConversionSchedule) -> str:
    """Render the schedule as the plain-text block used by the Planting Plan
    export and the planning panel."""
    lines = ["PHASED CONVERSION  (year by year)", ""]
    if schedule.has_zones:
        lines.append(schedule.said())
        lines.append("")
    for st in schedule.stages:
        lines.append(f"{st.year_label} · {st.stage}")
        for task in st.tasks:
            lines.append(f"  • {task}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
