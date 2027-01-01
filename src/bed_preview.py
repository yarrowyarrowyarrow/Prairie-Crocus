"""
bed_preview.py — the beds a plan would lay, shown before any is kept (F567,
V5.29).

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

``bed_layout`` lays beds by what is drawn. A driveway, a gate or a side door
that nobody drew it cannot know, and the person standing there can. So the beds
are shown first, dashed and numbered over the satellite picture, and nothing is
kept until *Plant these*. This is what is being shown: the yard, how much bed,
which set of beds and which of them are left out (:class:`Preview`); what its
line says; and the calls the page is sent (``html/map/15-bed-preview.js``).
``bed_preview_flow`` is the window's half.

**A bed left out stays out.** Asked for bigger beds, or others, they are laid
clear of it (``bed_layout.Yard.less``), and it stays to be put back: the
driveway it covers is still there. With every one left out it is others that
are wanted, wherever they go.

**A design is read as it will be**: a plan that replaces another takes that
one's beds with it (``project_store.laid_beds``), so the new ones may lie where
those are.

Qt-free.
"""

from __future__ import annotations

import json
import uuid
from typing import NamedTuple, Optional

from src import bed_layout, plan_cover, yard_kinds
from src.geometry import point_in_ring
from src.project_store import laid_beds, without_plan

#: *Bigger* or *Smaller* is offered when it changes the beds by this much, m².
WORTH_IT_M2 = 1.0
#: The last plan is in the yard answered when this much of it is: a bed drawn
#: round the corner of the house is still the front yard's.
IN_IT = 0.2


class Asked(NamedTuple):
    """The answers in the plan window that say how big, and what it costs."""
    cover: float = 0.70             #: once grown, as *How full?* says
    budget: Optional[float] = None  #: dollars, or no limit
    food: bool = False              #: *Food for people*


class Preview:
    """Beds laid in a design, and which of them are ticked."""

    def __init__(self, project: dict, *, setting: str = "", street: str = "",
                 replacing: str = "", asked: Asked = Asked()):
        self.setting, self.street = setting, street
        self.replacing = replacing
        self.asked = asked
        self.share, self.variant = bed_layout.SHARE, 0
        self.beds: list = []            #: shapely, in the yard's metres
        self.on: list = []              #: whether each is ticked
        self._ground: dict = {}
        self._seen = self._feats = None
        self.yard = None
        self.read(project)

    # ── The yard ─────────────────────────────────────────────────────────

    def read(self, project: dict) -> bool:
        """The design as it is now. Returns whether the beds were laid again:
        a plant moved changes nothing."""
        feats = [f for f in without_plan(
            project.get("features"), self.replacing, beds=True)
            if (f.get("properties") or {}).get("element_type") != "plant"]
        seen = json.dumps(feats, sort_keys=True, default=str)
        if seen == self._seen:
            return False
        self._seen, self._feats = seen, feats
        old, left = self.yard, self._left()
        self.yard = bed_layout.Yard.read(
            dict(project, features=feats), setting=self.setting,
            street=self.street)
        # What was left out for a thing since drawn has its answer.
        left = [b for b in (_moved(b, old.proj, self.yard.proj) for b in left)
                if b.difference(self.yard.room).area < 0.1 * b.area] \
            if self.yard is not None else []
        self.beds, self.on = [], []
        self._lay(left)
        return True

    def ask(self, asked: Asked) -> None:
        """The answers, and beds no bigger than the budget in them fills."""
        self.asked = asked
        share = bed_layout.SHARE
        if asked.budget and self.yard is not None and not self.yard.whole:
            fills = plan_cover.area_for(asked.budget, asked.cover, asked.food)
            share = max(self._least(), share * min(
                1.0, fills / self.yard.wanted()))
        if abs(share - self.share) > 1e-6:
            self.share = share
            self._lay(self._left())

    @property
    def cut(self) -> bool:
        """Whether the budget made the beds smaller, to what it fills."""
        return self.yard is not None and (
            self._least() + 1e-6 < self.share < bed_layout.SHARE - 1e-6)

    def _left(self) -> list:
        """The beds left out, or none once all of them are."""
        return [b for b, on in zip(self.beds, self.on)
                if not on] if any(self.on) else []

    def _lay(self, left: list) -> None:
        """Beds clear of those ``left`` out; where none fit, what there was
        stays."""
        laid = (self.yard.less(left).lay(self.share, self.variant).beds
                if self.yard is not None else [])
        if laid or not self.beds:
            both = [(b, True) for b in laid] + [(b, False) for b in left]
            both.sort(key=lambda b: b[0].centroid.x)
            self.beds = [b for b, _on in both]
            self.on = [on for _bed, on in both]
        self._ground = {}

    @property
    def drive(self) -> bool:
        """Whether a driveway is drawn, which the beds then keep off (V5.37)."""
        return any(getattr(yard_kinds.kind_of(f), "key", "") == "driveway"
                   for f in self._feats or ())

    # ── What a person can ask of it ──────────────────────────────────────

    def tick(self, i: int, on: bool) -> None:
        """Keep the ``i``th bed, or leave it out."""
        self.on[i] = bool(on)

    def other(self) -> None:
        """Other beds, as big."""
        self.variant += 1
        self._lay(self._left())

    def size(self, bigger: bool) -> None:
        """The next size up, or down."""
        self.share = self._next(bigger)
        self._lay(self._left())

    def can(self, bigger: bool) -> bool:
        """Whether there is a next size: up, to half the yard and to what one
        plan fills."""
        if self.yard is None or self.yard.whole:
            return False
        yard = self.yard.less(self._left())
        now, then = (yard.wanted(s) for s in
                     (self.share, self._next(bigger)))
        if abs(then - now) < WORTH_IT_M2:
            return False
        return not bigger or (
            self.asked.cover - plan_cover.estimate(then, self.asked.cover)[
                "cover"] < plan_cover.SHORT_BY)

    def can_differ(self) -> bool:
        """Whether *Other beds* can be other than these."""
        return self.yard is not None and not self.yard.whole

    def _next(self, bigger: bool) -> float:
        by = bed_layout.STEP if bigger else 1.0 / bed_layout.STEP
        return min(bed_layout.MOST, max(self._least(), self.share * by))

    def _least(self) -> float:
        return min(bed_layout.SHARE, bed_layout.LEAST_M2
                   / max(self.yard.m2, 1.0))

    # ── What it comes to ─────────────────────────────────────────────────

    def kept(self) -> list:
        return [b for b, on in zip(self.beds, self.on) if on]

    @property
    def m2(self) -> float:
        """The ground of the ticked beds."""
        return float(sum(b.area for b in self.kept()))

    def ground(self):
        """The ticked beds as a price reads them: ``plan_cover.Ground``."""
        from shapely.ops import unary_union
        key = tuple(self.on)
        if key not in self._ground:
            kept = self.kept()
            self._ground[key] = plan_cover.ground_for(
                self.yard.proj, unary_union(kept), self._feats) if kept else 0.0
        return self._ground[key]

    def words(self) -> str:
        """The line above the map: "3 new beds, about 60 m²: about 180 plants,
        $1,500–$3,000."."""
        from src.yard_overview import about_m2
        n = sum(self.on)
        if not n:
            return "No bed is ticked."
        ground = self.ground()
        est = plan_cover.estimate(ground, self.asked.cover, self.asked.food)
        fewer = plan_cover.plants_for(ground, self.asked.cover,
                                      self.asked.budget, self.asked.food)
        cost = (f"about ${self.asked.budget:,.0f}" if fewer
                else f"${est['low']:,}–${est['high']:,}")
        return (f"{n} new bed{'s' if n != 1 else ''}, {about_m2(self.m2)}: "
                f"about {fewer or est['plants']:,} plants, {cost}.")

    # ── Keeping them ─────────────────────────────────────────────────────

    def features(self) -> list:
        """The ticked beds as a design keeps them."""
        return [bed_layout.feature_of(self.yard.ring(b),
                                      f"shape_bed_{uuid.uuid4().hex[:12]}")
                for b in self.kept()]

    # ── The page ─────────────────────────────────────────────────────────

    def spots(self) -> list:
        """What the page draws: each bed's number, the place of it, its ring
        ``[lat, lng]`` and whether it is ticked."""
        from shapely.ops import polylabel
        out = []
        for i, (bed, on) in enumerate(zip(self.beds, self.on)):
            at = polylabel(bed, 0.2)
            lat, lng = self.yard.proj.to_latlng(at.x, at.y)
            out.append({"n": i + 1, "lat": round(lat, 8),
                        "lng": round(lng, 8), "on": bool(on),
                        "ring": [[b, a] for a, b in self.yard.ring(bed)]})
        return out


def spot_at(spots: list, lat: float, lng: float) -> Optional[int]:
    """Which of ``spots`` the page's click is for: it sends a bed's own place,
    wherever in the bed it was pressed. ``None`` for a click of the map's."""
    for i, s in enumerate(spots):
        if abs(s["lat"] - lat) < 1e-9 and abs(s["lng"] - lng) < 1e-9:
            return i
    return None


def show(spots: list, *, look: bool = False, fade: bool = False) -> str:
    """Draw the beds. ``look``: bring the map to them if they are out of
    sight. ``fade``: what the design holds faintly under them, for a plan that
    is being replaced."""
    return (f"bedPreviewShow({json.dumps(spots)}, {json.dumps(bool(look))}, "
            f"{json.dumps(bool(fade))});")


def clear() -> str:
    return "bedPreviewClear();"


# ── What the plan window asks ────────────────────────────────────────────

class Offer:
    """New beds for a design, each yard's laid once: what *Where should the
    plants go?* offers, and what the design says of the likeliest answer."""

    def __init__(self, project: dict, last_run: str = ""):
        self._project, self._last = project, last_run
        self._laid: dict = {}
        self._stands: dict = {}
        #: How many beds go with the last plan.
        self.going = len(laid_beds(project.get("features"), last_run))

    def beds(self, setting: str, street: str,
             replace: bool) -> Optional[Preview]:
        """The beds for that yard, in place of the last plan or beside it;
        ``None`` when it has no room for one."""
        key = setting, street, replace
        if key not in self._laid:
            self._laid[key] = Preview(
                self._project, setting=setting, street=street,
                replacing=self._last if replace else "")
        return self._laid[key] if self._laid[key].beds else None

    def stands(self, setting: str, street: str) -> tuple:
        """Whether that yard has a bed already, and whether the last plan is in
        it: ``(True, True)`` when there is no telling."""
        key = setting, street
        if key not in self._stands:
            yard = bed_layout.Yard.read(self._project, setting=setting,
                                        street=street)
            feats = self._project.get("features") or []
            rest = {id(f) for f in without_plan(feats, self._last)}
            spots = [(at[1], at[0]) for at in (
                f["geometry"]["coordinates"] for f in feats
                if id(f) not in rest and f["geometry"]["type"] == "Point")]
            self._stands[key] = (True, True) if yard is None else (
                bool(yard.beds), yard.share_of(spots) >= IN_IT)
        return self._stands[key]


def only_beds(features, ids) -> list:
    """``features`` less every bed but those of ``ids``, which a plan is to
    leave as they are. A rain garden is planted by a rule of its own, with any
    plan, until it holds a plant."""
    features = list(features or [])
    plants = [f["geometry"]["coordinates"] for f in features
              if (f.get("properties") or {}).get("element_type") == "plant"]

    def left(f) -> bool:
        if yard_kinds.own_planting_of(f):
            ring = yard_kinds.footprint_ring(f) or []
            return any(point_in_ring(at[1], at[0], ring) for at in plants)
        return (yard_kinds.is_fill(f)
                and (f.get("properties") or {}).get("shape_id") not in ids)
    return [f for f in features if not left(f)]


# ── Shapes ───────────────────────────────────────────────────────────────

def _moved(shape, old, new):
    """``shape`` from one projector's metres to another's: the yard was read
    again, and its middle may have moved."""
    import numpy as np
    from shapely import transform
    return transform(shape, lambda corners: np.array(
        [new.to_xy(*old.to_latlng(x, y)) for x, y in corners]))
