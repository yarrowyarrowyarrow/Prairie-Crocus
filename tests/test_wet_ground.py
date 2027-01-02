"""
tests/test_wet_ground.py — a community that wants wet ground, only where the
ground is wet (F422, V5.48).

With plants known to spread and to poison pets left out, the first plan of a
200 m² yard in Edmonton held the Wet Meadow Asters, fifteen plants recorded for
wet ground, in the middle of a lawn nobody had called wet; with *Easy to buy*
alone the second *Try another* held the Easy Rain Garden. A community was picked
by the words in its name and description. It is its own plants' records that say
what ground it wants.

The plans here are whole ones, made by ``generate_design_offline`` with the
yard's heights given or withheld (the suite is offline). What a community wants
is counted again in this file, off the catalogue, so these tests can be run
against the planner as it was: they fail there.
"""

from __future__ import annotations

import math
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db      # noqa: E402
temp_db()

from src import llm_design, terrain, yard_kinds, zoning            # noqa: E402
from src.db import polycultures                                    # noqa: E402
from src.db.plants import get_plant, init_db, search_plants        # noqa: E402
from src.projection import Projector                               # noqa: E402
from src.yard_overview import canopy_m                             # noqa: E402

_LAT, _LNG = 53.5461, -113.4938
_SW = Projector(_LAT, _LNG)
_SITE = {"latitude": _LAT, "longitude": _LNG}
#: The simple app's goals: native here, food for pollinators, and the boxes.
PETS, STAYS, CHEAP = "pet_friendly", "well_behaved", "low_cost"
#: How far from wet ground a community that wants it may stand, and how many of
#: its plants make it one: what ``planting_rules`` says, read by one test below.
REACH_M, SHARE = 2.0, 0.75
W, D = 20.0, 10.0


def _at(e, n):
    """``(lat, lng)`` of a point ``e`` m east and ``n`` m north of the corner."""
    return _SW.to_latlng(e, n)


def _ring(x0, y0, x1, y1):
    pts = [[_at(e, n)[1], _at(e, n)[0]]
           for e, n in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return pts + [pts[0]]


def _area(kind, box):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [_ring(*box)]},
            "properties": dict(yard_kinds.drawn_props(kind), kind=kind,
                               shape_id=f"s_{kind}")}


def _swale(x0, x1, n):
    ends = [_at(x0, n), _at(x1, n)]
    return {"type": "Feature",
            "geometry": {"type": "LineString",
                         "coordinates": [[p[1], p[0]] for p in ends]},
            "properties": {"element_type": "hedgerow", "kind": "swale",
                           "style": "swale", "hedgerow_id": "h1"}}


def _barrel(e, n):
    at = _at(e, n)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [at[1], at[0]]},
            "properties": {"element_type": "structure",
                           "struct_id": "rain_barrel",
                           "struct_def": {"id": "rain_barrel"}}}


def _heights(hollow=None, slope=0.02, fine=True, around=15.0):
    """Made-up ground every metre, ``slope`` rising north, with a hollow
    ``(east, north, deep, radius)`` in it."""
    sw, ne = _at(-around, -around), _at(W + around, D + around)
    cols, rows = int(W + 2 * around) + 1, int(D + 2 * around) + 1
    grid = []
    for r in range(rows):
        n = D + around - r
        row = []
        for c in range(cols):
            z = 670.0 + slope * n
            if hollow:
                away = math.hypot(c - around - hollow[0], n - hollow[1])
                if away < hollow[3]:
                    z -= hollow[2] * (1 - (away / hollow[3]) ** 2)
            row.append(z)
        grid.append(row)
    out = {"grid": grid, "rows": rows, "cols": cols, "resolution_m": 1.0,
           "bbox": {"south": sw[0], "north": ne[0],
                    "west": sw[1], "east": ne[1]}}
    if fine:
        out.update(fine=True, source=terrain.CONTOUR_GRID_SOURCE)
    return out


def _plan(*boxes, variant=0, drawn=(), heights=None, site=None, ring=None,
          **kw):
    with mock.patch.object(zoning, "plan_elevation_grid",
                           return_value=heights):
        return llm_design.generate_design_offline(
            site_config=dict(_SITE, **(site or {})),
            boundary=ring or [list(_at(*c))
                              for c in ((0, 0), (W, 0), (W, D), (0, D))],
            goals=["local_native", "pollinator", *boxes], cover=0.70,
            setting="back", variant=variant, existing_features=list(drawn),
            **kw)


def _pockets(project) -> list:
    """``(name, east, north)`` of each community a plan placed."""
    out = []
    for f in project.as_dict()["features"]:
        p = f.get("properties") or {}
        if p.get("polyculture_name") and \
                p.get("polyculture_center_lat") is not None:
            e, n = _SW.to_xy(p["polyculture_center_lat"],
                             p["polyculture_center_lng"])
            spot = (p["polyculture_name"], round(e, 2), round(n, 2))
            if spot not in out:
                out.append(spot)
    return out


def _covered(project, spots) -> float:
    """The share of ``spots``, ``(east, north)``, under a grown crown."""
    crowns = [(_SW.to_xy(*reversed(f["geometry"]["coordinates"])),
               canopy_m(get_plant(f["properties"]["plant_id"])) / 2)
              for f in project.as_dict()["features"]
              if f["properties"].get("element_type") == "plant"]
    return sum(any(math.dist(at, c) <= r for c, r in crowns)
               for at in spots) / len(spots)


def _community(name: str) -> dict:
    return polycultures.get_polyculture_by_id(
        polycultures.get_polyculture_by_name(name)["id"])


def _wants_wet(name: str) -> bool:
    """Whether three quarters or more of a community's plants are recorded for
    wet ground and not for dry: counted here, off the catalogue."""
    members = _community(name)["members"]
    n = 0
    for m in members:
        needs = zoning.condition_tokens(
            get_plant(m["plant_id"]).get("water_needs"))
        n += "high" in needs and "low" not in needs
    return n >= SHARE * len(members)


def _radius(name: str) -> float:
    return polycultures.community_natural_radius(_community(name))


def _from_box(box, e, n) -> float:
    return math.hypot(max(box[0] - e, 0.0, e - box[2]),
                      max(box[1] - n, 0.0, n - box[3]))


def _made(name: str, plants: list) -> int:
    """A community of ``plants`` (catalogue rows) of a person's own."""
    cid = polycultures.create_polyculture(name, "", plants[0]["id"])
    for i, row in enumerate(plants):
        a = 2 * math.pi * i / len(plants)
        polycultures.add_polyculture_member(
            cid, row["id"], "", 1.2 * math.cos(a), 1.2 * math.sin(a))
    return cid


def _rows(wet: bool, n: int = 8) -> list:
    """``n`` low flowers native here recorded for wet ground, or for dry."""
    out = []
    for r in search_plants(native_near="edmonton", plant_type="wildflower"):
        needs = zoning.condition_tokens(r.get("water_needs"))
        if ((("high" in needs and "low" not in needs) if wet
             else ("low" in needs and "high" not in needs))
                and not zoning.needs_standing_water(r)
                and not r.get("toxicity_human")
                and float(r.get("mature_height_meters") or 9) < 1.0):
            out.append(r)
    return out[:n]


class _Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()


class ADryYardTest(_Base):
    """Nothing wet is drawn and no height is known: the plans of F422."""

    def none_wants_it(self, plan, said):
        names = [p[0] for p in _pockets(plan)]
        self.assertTrue(names, f"{said}: a plan without a community at all")
        self.assertEqual([n for n in names if _wants_wet(n)], [], said)

    def test_the_first_plan(self):
        for boxes in ((PETS, STAYS), (PETS, STAYS, CHEAP)):
            with self.subTest(boxes=boxes):
                self.none_wants_it(_plan(*boxes), boxes)

    def test_try_another(self):
        for boxes, variant in (((CHEAP,), 2), ((CHEAP,), 5), ((PETS, STAYS), 1)):
            with self.subTest(boxes=boxes, variant=variant):
                self.none_wants_it(_plan(*boxes, variant=variant), boxes)

    def test_heights_that_say_nothing_of_water(self):
        """A plain slope has no wet spot, and the coarse model's "wet" is only
        its lowest quarter."""
        for said, heights in (("a slope", _heights()),
                              ("the coarse model", _heights(fine=False))):
            with self.subTest(heights=said):
                self.none_wants_it(_plan(PETS, STAYS, heights=heights), said)

    def test_a_rain_barrel_is_not_wet_ground(self):
        self.none_wants_it(_plan(PETS, STAYS, drawn=[_barrel(15, 5)]),
                           "a barrel")

    def test_its_place_is_not_left_bare(self):
        """What it leaves is the other plants' to fill: as much of the ground
        within 2 m of its old middle lies under their grown crowns as of the
        yard, near enough, and nothing of it is another community's."""
        from src import wet_ground
        for boxes, variant in (((PETS, STAYS), 0), ((CHEAP,), 2)):
            with self.subTest(boxes=boxes):
                new = _plan(*boxes, variant=variant)
                with mock.patch.object(wet_ground, "settle",
                                       side_effect=lambda p, *_a: p):
                    old = _pockets(_plan(*boxes, variant=variant))
                left = [p[1:] for p in old if _wants_wet(p[0])]
                self.assertEqual(len(left), 1, old)
                self.assertEqual(_pockets(new),
                                 [p for p in old if p[1:] not in left])
                yard = [(e / 2, n / 2) for e in range(1, int(2 * W))
                        for n in range(1, int(2 * D))]
                there = [at for at in yard if math.dist(at, left[0]) <= 2.0]
                self.assertGreater(_covered(new, there),
                                   0.75 * _covered(new, yard))


class WhatIsWetTest(_Base):
    """``wet_ground.of``: what the things in a yard and its heights say."""

    def of(self, drawn=(), heights=None):
        """The yard's wet ground, and the spots its zones call wet."""
        from src import wet_ground
        ring = [_at(*c) for c in ((0, 0), (W, 0), (W, D), (0, D))]
        zones = zoning.classify_zones(heights)
        return (wet_ground.of(list(drawn), heights, zones, ring),
                zoning.zone_positions(heights, zones, ring)[zoning.WET])

    def test_the_fine_heights_say_and_the_coarse_model_does_not(self):
        """The coarse model calls the lowest quarter of any grid wet."""
        for fine in (True, False):
            ground, low = self.of(heights=_heights((4, 5, 0.6, 3.0), fine=fine))
            with self.subTest(fine=fine):
                self.assertTrue(low)
                self.assertEqual({ground.at(c, 0.0) for c in low}, {fine})

    def test_what_is_drawn(self):
        box, by_it = (14, 2, 18, 5), _at(16, 6.5)        # 1.5 m north of it
        for thing, wet in ((_area("pond", box), True),
                           (_area("rain_garden", box), True),
                           (_swale(14, 18, 5), True),
                           (_area("bed", box), False),
                           (_barrel(16, 6), False)):
            with self.subTest(thing["properties"].get("kind")
                              or thing["properties"]["struct_id"]):
                self.assertTrue(yard_kinds.footprint_rings(thing))
                self.assertEqual(self.of([thing])[0].at(by_it, 0.0), wet)

    def test_how_near(self):
        ground = self.of([_area("pond", (14, 2, 18, 5))])[0]
        for north, radius, near in ((6.9, 0.0, True), (7.1, 0.0, False),
                                    (8.9, 2.0, True), (9.1, 2.0, False)):
            with self.subTest(north=north, radius=radius):
                self.assertEqual(ground.at(_at(16, north), radius), near)


class WhereTheGroundIsWetTest(_Base):
    """Wet ground drawn, or read off the heights, still gets one: at it."""

    def there(self, plans, away):
        """Each plan's communities that want wet ground stand within reach of
        it, and some do; ``away(e, n, radius)`` is how far one stands."""
        found = 0
        for plan in plans:
            pockets = _pockets(plan)
            for i, (name, e, n) in enumerate(pockets):
                if not _wants_wet(name):
                    continue
                found += 1
                self.assertLessEqual(away(e, n, _radius(name)),
                                     REACH_M + 0.01, (name, e, n))
                for other, e2, n2 in pockets[:i] + pockets[i + 1:]:
                    self.assertGreaterEqual(
                        math.hypot(e2 - e, n2 - n) + 0.01,
                        _radius(name) + _radius(other), (name, other))
        self.assertGreater(found, 0, "none was planted at all")

    def test_beside_a_pond_and_a_rain_garden(self):
        box = (14, 2, 18, 5)
        for kind in ("pond", "rain_garden"):
            with self.subTest(kind=kind):
                self.there([_plan(PETS, STAYS, variant=v,
                                  drawn=[_area(kind, box)]) for v in (0, 1)],
                           lambda e, n, r: _from_box(box, e, n) - r)

    def test_beside_a_swale(self):
        strip = (2, 2.25, 18, 3.75)                  # 1.5 m wide, as drawn
        self.there([_plan(PETS, STAYS, variant=v, drawn=[_swale(2, 18, 3)])
                    for v in (0, 1)],
                   lambda e, n, r: _from_box(strip, e, n) - r)

    def test_where_the_water_gathers(self):
        """A hollow 3 m across its half: in it, or at its edge."""
        ground = _heights(hollow=(4, 5, 0.6, 3.0))
        self.there([_plan(PETS, STAYS, variant=v, heights=ground)
                    for v in (0, 1, 2)],
                   lambda e, n, _r: math.hypot(e - 4, n - 5) - 3.0)

    def test_no_room_beside_it(self):
        """A pond four metres past the lot line: nothing inside is at it."""
        plan = _plan(PETS, STAYS, drawn=[_area("pond", (W + 4, 2, W + 8, 5))])
        names = [p[0] for p in _pockets(plan)]
        self.assertTrue(names)
        self.assertEqual([n for n in names if _wants_wet(n)], [])

    def test_a_place_said_to_be_wet(self):
        """The command line may say the whole yard is a wet meadow."""
        names = [p[0] for p in _pockets(
            _plan(PETS, STAYS, site={"ecoregion_key": "wet_meadow"}))]
        self.assertTrue([n for n in names if _wants_wet(n)], names)


class TheNumbersTest(unittest.TestCase):
    def test_they_are_the_rules(self):
        from src import planting_rules
        self.assertEqual((planting_rules.WET_REACH_M,
                          planting_rules.WET_COMMUNITY), (REACH_M, SHARE))


class ThePocketsTest(unittest.TestCase):
    """What becomes of each pocket a plan has chosen a spot for. 1, 3 and 6 want
    no wet ground, 2 and 5 do, and 4 waits for a pond."""

    GROUND = {2: "WET", 4: "POND", 5: "WET"}

    def settled(self, pockets, at=(), stands=lambda _c, _s: True, free=(),
                wet=True):
        """``at`` the spots at the wet ground, ``free`` the cells still to be
        had, best first."""
        from src import wet_ground

        class Yard:
            def at(self, spot, _radius):
                return spot in at
        self.asked = []

        def best(cid, may):
            self.asked.append(cid)
            return next((c for c in free if may(c)), None)
        wants = {c: getattr(wet_ground, n) for c, n in self.GROUND.items()}
        with mock.patch.object(wet_ground, "ground_of",
                               lambda c: wants.get(c, "")):
            return wet_ground.settle(pockets, Yard() if wet else None,
                                     lambda _c: 2.0, stands, best)

    A, B, C, FAR = (_at(3, 5), _at(10, 5), _at(17, 5), _at(30, 5))

    def test_none_wants_it_and_nothing_moves(self):
        pockets = [(1, self.A), (3, self.B), (4, self.C)]
        self.assertEqual(self.settled(pockets), pockets)
        self.assertEqual(self.asked, [])

    def test_at_it_already(self):
        self.assertEqual(self.settled([(2, self.A)], at=[self.A]),
                         [(2, self.A)])
        self.assertEqual(self.asked, [])

    def test_to_the_wet_ground(self):
        self.assertEqual(
            self.settled([(1, self.A), (2, self.B)],
                         at=[self.FAR], free=[self.C, self.FAR]),
            [(1, self.A), (2, self.FAR)])

    def test_not_over_another_pocket(self):
        """3.9 m from one's middle is too near for two of 2 m."""
        near, clear = _at(6.9, 5), _at(7.1, 5)
        for free, there in (([near], []), ([near, clear], [(2, clear)])):
            with self.subTest(there=there):
                self.assertEqual(
                    self.settled([(1, self.A), (2, self.B)],
                                 at=[near, clear], free=free),
                    [(1, self.A)] + there)

    def test_none_there_and_it_is_left_out(self):
        """Its spot is nobody's: the others keep theirs, and no second one of
        them is put there."""
        self.assertEqual(
            self.settled([(2, self.A), (1, self.B), (5, self.C)],
                         free=[self.FAR]), [(1, self.B)])

    def test_one_that_had_no_room_is_as_it_was(self):
        """It was skipped, and a plan without it is not to change."""
        self.assertEqual(
            self.settled([(2, self.A)], stands=lambda c, _s: c != 2,
                         at=[self.FAR], free=[self.FAR]), [(2, self.A)])

    def test_a_place_that_is_wet_throughout(self):
        pockets = [(2, self.A), (1, self.B)]
        self.assertEqual(self.settled(pockets, wet=False), pockets)


class ThePlansThatWereRightTest(_Base):
    def test_they_did_not_move(self):
        """Plant for plant, as if nobody asked: with the boxes that choose
        none, and in a yard of 48 m² where one was chosen and had no room."""
        from src import wet_ground

        def placed(plan):
            return [(f["properties"].get("common_name"),
                     f["geometry"]["coordinates"])
                    for f in plan.as_dict()["features"]
                    if f["properties"].get("element_type") == "plant"]
        small = [list(_at(*c)) for c in ((0, 0), (8, 0), (8, 6), (0, 6))]
        for said, kw in (("none chosen", {"boxes": (CHEAP, STAYS)}),
                         ("no room", {"boxes": (PETS, STAYS), "ring": small})):
            with self.subTest(said):
                new = placed(_plan(*kw["boxes"], ring=kw.get("ring")))
                with mock.patch.object(wet_ground, "settle",
                                       side_effect=lambda p, *_a: p) as asked:
                    old = placed(_plan(*kw["boxes"], ring=kw.get("ring")))
                self.assertTrue(asked.called)
                self.assertGreater(len(new), 20)
                self.assertEqual(new, old)


class ByItsPlantsNotItsNameTest(_Base):
    """Two communities of a person's own, the only ones on offer: one whose
    name says dry and whose plants want it wet, and the other way round."""

    WET, DRY = "Sunny Dry Pollinator Slope", "Pollinator Rain Garden, Marsh"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        wet, dry = _rows(True), _rows(False)
        assert len(wet) == len(dry) == 8, (len(wet), len(dry))
        cls.ids = [_made(cls.WET, wet), _made(cls.DRY, dry)]

    @classmethod
    def tearDownClass(cls):
        for cid in cls.ids:
            polycultures.delete_polyculture(cid)

    def names(self, **kw):
        from src import permadesign_api
        both = [c for c in permadesign_api.list_polycultures()
                if c["id"] in self.ids]
        self.assertEqual(len(both), 2)
        with mock.patch.object(permadesign_api, "list_polycultures",
                               return_value=both):
            return {p[0] for p in _pockets(_plan(**kw))}

    def test_nothing_wet(self):
        self.assertEqual(self.names(), {self.DRY})

    def test_a_pond(self):
        self.assertEqual(self.names(drawn=[_area("pond", (14, 2, 18, 5))]),
                         {self.DRY, self.WET})

    def test_three_quarters_of_them_and_a_blank_is_not_wet(self):
        """Six of eight want it, five do not, and a plant with no record
        counts among the eight (P9)."""
        from src import wet_ground
        wet, dry = _rows(True), _rows(False)
        blank = dict(wet[0], water_needs="")
        for many, rest, said in (
                (6, dry, wet_ground.WET), (5, dry, ""),
                (6, [blank] * 8, wet_ground.WET), (5, [blank] * 8, "")):
            rows = wet[:many] + rest[:8 - many]
            with self.subTest(wet=many, blank=rest[0] is blank), \
                    mock.patch.object(polycultures, "get_polyculture_by_id",
                                      return_value={"members": [
                                          {"plant_id": i} for i in range(8)]}), \
                    mock.patch("src.db.plants.get_plant", rows.__getitem__):
                self.assertEqual(wet_ground.ground_of(1), said)


if __name__ == "__main__":
    unittest.main()
