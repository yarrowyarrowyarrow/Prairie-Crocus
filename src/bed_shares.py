"""
bed_shares.py — each drawn bed gets its share of a plan (F477, V5.13).

A plan is laid drift by drift, each where it fits best, until the ground it
plants is as full as asked. Over the whole ground: nothing asked how full one
bed was. Planned for *Over two or three summers*, a yard of six beds had 101 of
its 127 plants in the two at the front, a side strip of 21 m² at 5% and a back
bed at 4%. Of 120 beds of 44 light plans, 15 had less than half of what was
asked and four had nothing at all; the full plans hid it, since they go on until
every bed is full.

The rule: **no bed is planted past the cover asked for while another is short of
it.** Until its bed has its share a drift goes where it fits best, as before.
Then it goes to the beds that are short, and only where none of them has room
for it anywhere else. The plan as a whole holds what it held.

**A crown is at most half of a bed's share** (F484, V5.13), as shrubs and trees
are half of a plan's (``plan_layers.WOODY_COVER_SHARE``). Cover is counted once
grown, so one Chokecherry was all that a front bed of 30 m² was owed, and the bed
stood bare around a bush for its first ten years: so did the ground of 37 beds in
99 of 42 light plans, by half or more. What the flowers, grasses and groundcovers
cover past the crowns is the rest, and the next shrub goes to a bed whose crowns
have not had their half, or the second would stand beside the first.

It is asked wherever a plan looks for a place: where a drift may be anchored
(``llm_design.ScoredPositioner``), where the design review and the fill put what
they add (``open_ground.OpenGround``), when the fill may stop
(``plan_cover.fill_to_cover``), and whether the shade took so much of any one bed
that it is filled again.

A plan with one bed, or none, has nothing to share. Qt-free; needs shapely, as
the cover does.
"""

from __future__ import annotations

from typing import Callable, Optional


class BedShares:
    """How full each bed is while a plan is laid. ``due`` is the share of its
    ground each is owed; :meth:`count` reads the plants in the ground."""

    def __init__(self, project, fills: list, due: float,
                 get_plant: Optional[Callable] = None):
        from shapely.geometry import Polygon
        from src.projection import Projector
        if get_plant is None:
            from src.db.plants import get_plant               # noqa: PLC0415
        self.due = due
        self._project, self._get_plant = project, get_plant
        self._proj = Projector(fills[0][0][1], fills[0][0][0])
        self._rings, self._beds, taken = [], [], None
        for ring in fills:
            bed = Polygon([self._proj.to_xy(p[1], p[0]) for p in ring])
            bed = bed if bed.is_valid else bed.buffer(0)
            left = bed if taken is None else bed.difference(taken)
            taken = bed if taken is None else taken.union(bed)
            if left.area > 0:           # one bed drawn inside another
                self._rings.append(ring)
                self._beds.append(left)
        self._at: dict = {}
        self._settled = False
        self.count()

    @classmethod
    def of(cls, project, fills, due: float) -> Optional["BedShares"]:
        """For a plan in two beds or more; else ``None``: nothing to share."""
        fills = [r for r in fills or [] if r and len(r) >= 3]
        if len(fills) < 2:
            return None
        try:
            shares = cls(project, fills, due)
        except ImportError:
            return None
        return shares if len(shares._beds) > 1 else None

    # ── How full each is ────────────────────────────────────────────────────

    def count(self) -> list:
        """How much of its share each bed has: the ground under a plant's grown
        spread, that under crowns alone up to half of what it is owed. Read off
        the plants in the ground; from the first when any has been taken out.
        ``crowns`` is the plain share of each that is under a shrub or a tree."""
        from shapely.geometry import Point
        from src.open_ground import plants_in
        from src.plan_layers import WOODY_COVER_SHARE, layer_of
        from src.yard_overview import canopy_m
        placed = plants_in(self._project)
        seen = getattr(self, "_seen", None)
        if seen is None or placed[:len(seen)] != seen:
            self._covered, seen = [None] * len(self._beds), []
            self._crowns = [None] * len(self._beds)
        for lat, lng, pid in placed[len(seen):]:
            row = self._get_plant(pid) or {}
            disc = Point(*self._proj.to_xy(lat, lng)).buffer(
                canopy_m(row) / 2.0, 12)
            under = [self._covered] + ([self._crowns]
                                       if layer_of(row) == "woody" else [])
            for i, bed in enumerate(self._beds):
                if not disc.intersects(bed):
                    continue
                new = disc.intersection(bed)
                for of in under:
                    of[i] = new if of[i] is None else of[i].union(new)
        self._seen = placed
        whole, self.crowns = ([0.0 if c is None else c.area / b.area
                               for c, b in zip(of, self._beds)]
                              for of in (self._covered, self._crowns))
        self.full = [w - max(0.0, c - WOODY_COVER_SHARE * self.due)
                     for w, c in zip(whole, self.crowns)]
        return self.full

    def _short(self, lat: float, lng: float, row: Optional[dict] = None
               ) -> bool:
        """Whether the bed a spot is in is short of its share; for a shrub or
        a tree (``row``), of crowns."""
        from src.plan_layers import WOODY_COVER_SHARE, layer_of
        spot = (lat, lng)
        if spot not in self._at:
            from src.geometry import point_in_ring
            self._at[spot] = next((i for i, r in enumerate(self._rings)
                                   if point_in_ring(lat, lng, r)), None)
        bed = self._at[spot]
        if bed is None:
            return False
        return (self.crowns[bed] < WOODY_COVER_SHARE * self.due
                if layer_of(row or {}) == "woody"
                else self.full[bed] < self.due)

    def first(self, spots: list, row: Optional[dict] = None) -> list:
        """Of ``spots``, those in the beds short of their share for ``row``, or
        all of them where none is."""
        self.count()
        return [s for s in spots if self._short(*s, row)] or spots

    # ── The fill ────────────────────────────────────────────────────────────

    def begin(self) -> None:
        """A fill begins: in the beds that are short."""
        self._settled = False
        self.count()

    def wants(self, lat: float, lng: float, row: Optional[dict] = None
              ) -> bool:
        """Whether ``row`` may go there: its bed is short, or none is that
        takes any more. By the last :meth:`count`."""
        return (self._settled or min(self.full) >= self.due
                or self._short(lat, lng, row))

    def settle(self) -> bool:
        """The beds that are short take no more: the rest are open again.
        Whether that opened any: where all of them were short, all of them
        have been tried."""
        opened = (not self._settled
                  and min(self.full) < self.due <= max(self.full))
        self._settled = True
        return opened

    def hungry(self, by: float) -> bool:
        """Whether some bed is still short by ``by`` or more of its ground, and
        may take more: a shrub that fills one bed past its share is no reason
        to stop at another's edge."""
        return not self._settled and min(self.full) <= self.due - by

    def lost(self, had: list, by: float) -> bool:
        """Whether some bed now has less than it ``had``, by ``by`` or more of
        its ground, and is short of its share for it."""
        return any(min(was, self.due) - now >= by
                   for was, now in zip(had, self.count()))
