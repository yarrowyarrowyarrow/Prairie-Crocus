"""
pdf_export.py — the printed plan: what is in it, and in what order (F415, V5.11;
docs/plans/V5.11-a-plan-to-read-outdoors.md).

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

The document reads in the order the work happens: the yard and how it is doing,
the walk, the yard place by place, the ground, what to buy, where each plant
goes, the years after, the upkeep, and how tall it all stands once grown. The
three that are carried away by themselves (the walk, the shopping list, the
drawings of the beds) start on a sheet of their own; everything else follows on.

This module decides which parts there are and hands each what it needs. Each
part is drawn by a module of its own on ``pdf_sheet``'s paper, which holds how
small type may be and that nothing runs off a page. **A part that cannot be
drawn is left out, and said** (``Paper.without``): a person who asked for their
plan gets the rest of it, and is told what it is without.
"""

from __future__ import annotations

import functools
from typing import Iterator

from src.pdf_sheet import SMALL, Paper


def export_pdf(path: str, project: dict, placed_plants: list,
               structures: list = (), notes: str = "", map_pixmap=None,
               still_pixmap=None, still_caption: str = "", before_after=None,
               before_after_caption: str = "", seen=None) -> Paper:
    """Write ``project`` to ``path`` as a document to print. Returns its paper,
    closed: how many pages it has (``page``), the words on them (``said``) and
    what could not be drawn (``lacking``).

    ``map_pixmap`` is the map as the screen shows it, used only where the design
    has nothing on it to draw. ``still_pixmap`` (F69) and ``before_after`` (F76,
    ``[(title, pixmap, caption), …]``, two at least: one panel compares nothing)
    are the 3D window's, rendered before this is called: drawing the document is
    one call and the viewer answers later. ``seen`` is the Overview's items
    where the caller has worked them out, and ``structures`` what stands in the
    yard (``yard_kinds.structure_defs``); without them the project is asked."""
    props = project.get("properties") or {}
    paper = Paper(path, props.get("project_name") or "Untitled Design")
    document = _Document(paper, project, placed_plants or [], notes,
                         map_pixmap, (still_pixmap, still_caption),
                         (before_after, before_after_caption), seen,
                         [sd for sd in structures or () if sd])
    try:
        for what, draw in document.parts():
            try:
                draw()
            except Exception:                              # noqa: BLE001
                paper.without(what)
    finally:
        paper.close()
    return paper


def export_field_sheet(path: str, project: dict) -> None:
    """The walk's sheet alone, for a walk before there is any design (F32): the
    same sheet as the whole document's, from the same rows."""
    from src import pdf_work
    from src.field_notes import get_field_notes, walk_sheet
    name = (project.get("properties") or {}).get("project_name") or ""
    paper = Paper(path, name)
    try:
        pdf_work.walk(paper, walk_sheet(get_field_notes(project)))
    finally:
        paper.close()


class _Document:
    """The design, and its parts in order. What several parts read is worked out
    once, when the first of them asks."""

    def __init__(self, paper, project, placed, notes, map_pixmap, still,
                 before_after, seen, things):
        from src.design_plants import told_apart
        self.paper, self.project = paper, project
        self.placed = told_apart(placed)
        self.notes, self.map_pixmap = notes or "", map_pixmap
        self.still, self.before_after, self.seen = still, before_after, seen
        self.site = (project.get("properties") or {}).get("site_config") or {}
        self.given = things
        #: ``[(what it is called or its number, row)]`` of every photograph.
        self.photographs: list = []

    def parts(self) -> Iterator[tuple]:
        """``(what it is, its drawing)``, in the document's order."""
        yield "its first page", self._cover
        yield "the 3D picture", self._still
        yield "the before and after", self._before_after
        yield "the walk", self._walk
        yield "the yard place by place", self._keyed
        yield "the ground", self._ground
        yield "the shopping list", self._buy
        yield "the drawings of the beds", self._beds
        yield "the years", self._years
        yield "the upkeep", self._upkeep
        yield "the heights", self._heights
        yield "the notes", self._notes
        yield "the photographs' credits", self._credits

    # ── What more than one part reads ────────────────────────────────────

    @functools.cached_property
    def lawn(self) -> dict:
        from src.lawn_zones import summary_of
        return summary_of(self.project)

    @functools.cached_property
    def things(self) -> list:
        """What stands in the yard; a drawn pond is bought as a pond (V3.71)."""
        from src.yard_kinds import structure_defs
        return self.given or [sd for sd in structure_defs(self.project) if sd]

    @functools.cached_property
    def covers(self):
        """What the paths and the beds are covered with (V5.22), the ground
        under wood chips with the mulch rings (V3.76)."""
        from src import loose_ground
        return loose_ground.of(self.project)

    @functools.cached_property
    def plan(self):
        """The buy-it, plant-it plan (F40)."""
        from src.planting_plan import build_planting_plan
        return build_planting_plan(
            self.placed, structures=self.things,
            bed_area_m2=self.covers.beds_m2, site_config=self.site,
            ground=self.covers)

    @functools.cached_property
    def numbered(self):
        """Every plant with its kind's number and colour (F41), coloured as the
        map's legend is set: by type, or by species (V3.85, F287)."""
        from src.planting_map import build_planting_map
        return build_planting_map(self.placed, self.project, plan=self.plan,
                                  colour_by=_legend_plants())

    # ── The parts ────────────────────────────────────────────────────────

    def _cover(self) -> None:
        from src import pdf_cover
        props = self.project.get("properties") or {}
        self.photographs += pdf_cover.draw(
            self.paper, self.project, self.placed,
            zone=props.get("hardiness_zone"), place=place_line(self.site),
            map_pixmap=self.map_pixmap, seen=self.seen)

    def _still(self) -> None:
        """The design as a picture, at the year it has become itself: the page a
        spouse or a board reads (F69, P13)."""
        pixmap, caption = self.still
        if pixmap is not None and not pixmap.isNull():
            from src import pdf_work
            pdf_work.picture(self.paper, pixmap, caption or "")

    def _before_after(self) -> None:
        panels = [p for p in (self.before_after[0] or [])
                  if p and p[1] is not None and not p[1].isNull()]
        if len(panels) >= 2:
            from src import pdf_work
            pdf_work.before_after(self.paper, panels, self.before_after[1]
                                  or "")

    def _walk(self) -> None:
        """The first job of all (F32): the site knows things the screen does
        not."""
        from src import pdf_work
        from src.field_notes import get_field_notes, walk_sheet
        pdf_work.walk(self.paper, walk_sheet(get_field_notes(self.project)))

    def _keyed(self) -> None:
        from src import pdf_plan_drawing
        pdf_plan_drawing.draw(self.paper, self.project)

    def _ground(self) -> None:
        """Ahead of the shopping list on purpose: this work comes first."""
        from src import pdf_work
        from src.site_prep import build_site_prep
        prep = build_site_prep(self.site, self.placed,
                               bed_area_m2=self.covers.beds_m2,
                               lawn_summary=self.lawn, ground=self.covers)
        if prep.steps:
            pdf_work.ground(self.paper, prep)

    def _buy(self) -> None:
        from src import pdf_planting_plan
        from src.planting_plan import buy_heading, sources_near
        if (self.plan.items or self.plan.structures_detail
                or self.covers.besides_mulch):
            self.photographs += pdf_planting_plan.draw(
                self.paper, self.plan, site_config=self.site,
                sources=sources_near(self.site),
                heading=buy_heading(self.site),
                colours={e.plant_id: e.color for e in self.numbered.key})

    def _beds(self) -> None:
        """The drawings that go outside with a tape measure."""
        from src import pdf_places, planting_places
        found = planting_places.places(self.project, self.numbered,
                                       self.placed)
        if found:
            pdf_places.draw(self.paper, found, self.numbered)

    def _years(self) -> None:
        from src import pdf_work
        from src.conversion_plan import build_conversion_schedule
        schedule = build_conversion_schedule(self.placed, summary=self.lawn)
        if self.placed or schedule.has_zones:
            pdf_work.years(self.paper, schedule, self.project)

    def _upkeep(self) -> None:
        from src import pdf_work
        from src.maintenance_calendar import (
            build_maintenance_calendar, ground_of,
        )
        if self.placed:
            pdf_work.upkeep(self.paper, build_maintenance_calendar(
                self.placed, self.things, ground=ground_of(self.project)))

    def _heights(self) -> None:
        from src import pdf_height_map
        from src.height_map import build_height_map
        hm = build_height_map(self.project)
        if hm.discs:
            pdf_height_map.draw(self.paper, hm)

    def _notes(self) -> None:
        if self.notes.strip():
            from src import pdf_work
            pdf_work.notes(self.paper, self.notes)

    def _credits(self) -> None:
        """Whose the photographs are, said once, at the end."""
        from src import pdf_photos
        said = pdf_photos.credits(self.photographs)
        if said:
            self.paper.section("Photographs", "Each number is a plant on the "
                               "shopping list.", need=30)
            self.paper.para(said, SMALL)


def _legend_plants() -> str:
    """"type" or "species": how the map's legend lists plants (View ›
    Legend, ``legend_flow``), which the drawings of the beds follow."""
    try:
        from src import legend_flow
        return legend_flow.state()[0]
    except Exception:                                      # noqa: BLE001
        return "type"


def place_line(site_config) -> str:
    """Where the design is, for the PDF's first page (V3.18, EDF-2).

    Until V3.18 every PDF said "Edmonton, Alberta", wherever the pin was. Now
    it is the design's own pin: its address as the pin's reverse lookup or
    search returned it, without the postal code and the country, else the
    coordinates, else nothing at all (a design with no pin claims no place).
    """
    import re
    sc = site_config or {}
    label = str(sc.get("pin_label") or "").strip()
    if label:
        parts = [p.strip() for p in label.split(",") if p.strip()]
        parts = [p for p in parts
                 if p.lower() != "canada"
                 and not re.fullmatch(r"[A-Za-z]\d[A-Za-z] ?\d[A-Za-z]\d", p)]
        line = ", ".join(parts)
        if len(line) > 80:                 # keep the most local parts
            line = ", ".join(parts[:3])
        return line
    # No address: the region the pin is in, else its coordinates (V3.24,
    # ED-5: src/region.py says which).
    from src import region
    try:
        return region.place_line(sc.get("latitude"), sc.get("longitude"))
    except (TypeError, ValueError):
        return ""
