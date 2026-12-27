"""
tests/test_big_design_tick.py — a big design's year tick (V4.25, F338).

The 3D window builds its scene on the main thread at every tick of the Year
slider. On the example park (2,033 plants) a year tick took 0.24–0.35 s
(V4.24's measurement), almost all of it in two exact tests asked far more
often than they could matter: each plant's shade against every tree
(``SuccessionEngine.experienced_shade``) and which drawn area each plant is
in (``scene_timeline.place_of``). V4.25 puts a cheap test before each: a
caster's reach as a box, a grid of the casters, each area's box, and the
areas kept between ticks. The owner's rule for the change was that the
answers must not change. These tests hold it:

  * the park's scene at years 5, 6, 7, 8 and 10, built with the pre-filters
    and without them, is the same scene: the same plants standing, at the
    same spots, with the same health, and the same notes;
  * every plant's shade, unrounded, is the same number with and without, its
    candidates the same list in the same order, the tree said to shade it
    the same tree, and its health the sum from year one that V4.25 keeps
    year by year, asked in any order;
  * each plant is in the area it was, by the boxes as by every ring;
  * a ring's box and a crown's widest half-width are bounds, never inside
    what they bound;
  * a new year's shade with the pre-filters takes a fraction of what it
    takes without, and a year tick well under.

"Without" is the engine with ``SuccessionEngine._PREFILTER`` off and every
area's box endless: the exact tests asked of every pair, as V4.24 did.

The park takes about ten seconds to build and walk twice, so its class is in
the slow tier (CI runs it on every push). A small made-up design holds the
same promise for the engine in the everyday run.
"""

import gc
import json
import math
import os
import random
import sys
import time
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import slow, temp_db  # noqa: E402

temp_db()

from src import geometry, onboarding, scene_timeline, shade  # noqa: E402
from src import succession_engine as se  # noqa: E402
from src.project_store import plant_record_from_feature  # noqa: E402
from src.scene_contract import build_scene, standing_plants  # noqa: E402

_YEARS = (5, 6, 7, 8, 10)
_TICKS = (6, 7, 8)              # each a year the memo has not seen
_WHEN = datetime(2026, 7, 15, 15)
_ENDLESS = (-math.inf, -math.inf, math.inf, math.inf)


def _timed(fn) -> tuple:
    """``fn()`` and the seconds it took, the garbage collected before it and
    not during it: a collection that lands in one run and not the other is
    the process's, not the code's."""
    gc.collect()
    gc.disable()
    try:
        start = time.perf_counter()
        out = fn()
        return out, time.perf_counter() - start
    finally:
        gc.enable()


def _walk(project) -> tuple:
    """The 3D window's ticks over ``_YEARS`` with one memo: each year's
    scene and how long it took, and the memo."""
    memo, scenes, took = {}, {}, {}
    for year in _YEARS:
        scenes[year], took[year] = _timed(lambda: build_scene(
            project, year=year, when=_WHEN, memo=memo))
    return scenes, took, memo


def _best_new_year(*engines) -> tuple:
    """For each engine, the best of three years it has not seen, for the
    whole design: the work the pre-filters cut, without the scene around it.
    Turn about, a year of one and then of the other, so that whatever else
    the machine is at falls on both: timed one after the other, a suite with
    pictures being drawn beside it once put the ratio at 0.51 (V4.83)."""
    took = [[] for _ in engines]
    for year in (11, 12, 13):
        for engine, spent in zip(engines, took):
            spent.append(_timed(lambda: engine.evaluate_year(year))[1])
    return tuple(min(spent) for spent in took)


def _exactly(fn, *args):
    """``fn(*args)`` with every pre-filter off: the engine's, and every drawn
    area's box endless, so each plant is asked of every ring."""
    with mock.patch.object(se.SuccessionEngine, "_PREFILTER", False), \
            mock.patch.object(scene_timeline, "ring_box",
                              lambda ring, pad=0.0: _ENDLESS):
        return fn(*args)


def _standing(scene) -> list:
    return [(p.get("plant_id"), p.get("common_name"), p["x"], p["y"],
             p.get("health"), p.get("health_state"), p.get("opacity"))
            for p in standing_plants(scene)]


def _as_json(value) -> str:
    return json.dumps(value, sort_keys=True, default=repr)


def _health_from_year_one(engine, i, year) -> tuple:
    """V4.24's ``health_at``, word for word: the stress summed from year one
    on every call."""
    pl = engine._plants[i]
    if pl is None:
        return 1.0, 0.0, False
    ceiling = pl["ceiling"]
    if year <= 0 or ceiling >= 1.0 or not engine._cands[i]:
        return 1.0, 0.0, False
    inv = 1.0 / (1.0 - ceiling)
    stress = 0.0
    overtopped = False
    for y in range(1, int(year) + 1):
        over = engine.experienced_shade(i, y) - ceiling
        if over > 0:
            overtopped = True
            stress += over * inv if over * inv < 1.0 else 1.0
            if stress >= engine._lethal:
                stress = engine._lethal
                break
    health = max(0.0, 1.0 - stress / engine._lethal)
    if pl.get("is_tree"):
        health = max(health, se._TREE_HEALTH_FLOOR)
    return health, engine.experienced_shade(i, int(year)), overtopped


def _area_by_every_ring(x, y, surfaces):
    """V4.24's ``place_of``, word for word: the last drawn area whose ring
    holds the spot."""
    found = None
    for i, s in enumerate(surfaces or []):
        if s.get("base") or len(s.get("ring") or []) < 3:
            continue
        if geometry.in_ring(x, y, s["ring"]):
            found = i
    return found


@slow("builds the 2,033-plant example park and walks it twice, with the "
      "pre-filters and without: about 10 s")
class TheParksAnswersDoNotChange(unittest.TestCase):
    """The example park, walked year by year as the 3D window does, with the
    pre-filters and without them."""

    @classmethod
    def setUpClass(cls):
        from src.db.plants import init_db
        init_db()
        cls.project, missing = onboarding.build_example_project(
            example=onboarding.example_for("ravine_park"))
        cls.missing = missing
        cls.exact, cls.exact_took, memo = _exactly(_walk, cls.project)
        cls.exact_engine = memo["succession"][2]
        # Kept exact after the switch goes back: it is asked again below.
        cls.exact_engine._PREFILTER = False
        cls.fast, cls.fast_took, memo = _walk(cls.project)
        cls.fast_engine = memo["succession"][2]
        cls.new_year = _best_new_year(cls.fast_engine, cls.exact_engine)
        # (key, get_plant): what the scene built its engine from.
        cls.made_from = memo["succession"][:2]

    def test_it_is_the_big_design_it_was_measured_on(self):
        """The park is what made this slow: if it shrank, the timing below
        would prove nothing."""
        self.assertEqual(self.missing, [])
        self.assertGreater(len(self.fast_engine._plants), 2000)
        self.assertTrue(any(p.get("gone") == "shade"
                            for p in self.fast[10]["plants"]),
                        "nothing is shaded out by year 10: the shade is not "
                        "being tested")

    def test_the_same_plants_stand_where_they_stood(self):
        for year in _YEARS:
            self.assertEqual(_standing(self.fast[year]),
                             _standing(self.exact[year]), f"year {year}")

    def test_the_same_notes(self):
        for year in _YEARS:
            self.assertEqual(_as_json(self.fast[year].get("timeline_notes")),
                             _as_json(self.exact[year].get("timeline_notes")),
                             f"year {year}")
        self.assertTrue(self.fast[10].get("timeline_notes"),
                        "no notes by year 10: the areas are not being tested")

    def test_the_same_scene(self):
        for year in _YEARS:
            self.assertEqual(_as_json(self.fast[year]),
                             _as_json(self.exact[year]), f"year {year}")

    def test_a_year_first_asked_out_of_order_is_the_same_scene(self):
        """The memo kept nothing that a year asked alone does not make."""
        self.assertEqual(
            _as_json(build_scene(self.project, year=7, when=_WHEN, memo={})),
            _as_json(self.fast[7]))

    def test_every_plants_shade_is_the_same_number(self):
        fast, exact = self.fast_engine, self.exact_engine
        self.assertEqual(fast._cands, exact._cands)
        for year in range(1, 11):
            got = [fast.experienced_shade(i, year)
                   for i in range(len(fast._plants))]
            want = [exact.experienced_shade(i, year)
                    for i in range(len(exact._plants))]
            self.assertEqual(got, want, f"year {year}")
        self.assertTrue(any(exact.experienced_shade(i, 10) > 0
                            for i in range(len(exact._plants))))

    def test_the_same_tree_or_building_is_said_to_shade_each(self):
        fast, exact = self.fast_engine, self.exact_engine
        named = 0
        for i in range(len(fast._plants)):
            want = exact.main_shader(i, 10)
            self.assertEqual(fast.main_shader(i, 10), want, i)
            named += want is not None
        self.assertGreater(named, 100)

    def test_health_is_the_sum_from_year_one_asked_in_any_order(self):
        key, get_plant = self.made_from
        placed = [r for r in (plant_record_from_feature(f)
                              for f in self.project["features"]) if r]
        engine = se.SuccessionEngine(
            placed, get_plant=get_plant,
            static_casters=se.static_casters_from_project(self.project),
            origin=key[2])
        dead = 0
        for year in (10, 3, 7, 1, 10, 5, 2):
            for i in range(len(engine._plants)):
                want = _health_from_year_one(self.exact_engine, i, year)
                self.assertEqual(engine.health_at(i, year), want, (i, year))
                dead += want[0] < se._DEAD_BELOW
        self.assertGreater(dead, 0, "nothing died: the sum's end is untested")

    def test_each_plant_is_in_the_area_it_was(self):
        """Asked through ``places`` (the boxes, kept between ticks) and of
        every ring, the same area for every plant of the park."""
        seen = {}
        real = scene_timeline.places

        def spy(placed, surfaces):
            got = real(placed, surfaces)
            seen["args"], seen["got"] = (placed, surfaces), got
            return got
        with mock.patch.object(scene_timeline, "places", spy):
            build_scene(self.project, year=6, when=_WHEN, memo={})
        placed, surfaces = seen["args"]
        want = {i: _area_by_every_ring(p["x"], p["y"], surfaces)
                for i, p in placed.items()}
        self.assertEqual(seen["got"], want)
        self.assertGreater(sum(a is not None for a in want.values()), 1000)

    def test_a_new_years_shade_takes_a_fraction_of_what_it_took(self):
        """The work the pre-filters cut, timed alone: a year the engine has
        not seen, for all 2,033 plants, with them and without, on the same
        machine. A ratio, since a number of seconds is the machine's as
        much as the code's. About 0.27 here (0.06 s against 0.2 s), 0.22 to
        0.33 with three more runs beside it; 1 if they did nothing."""
        fast, exact = self.new_year
        self.assertLess(fast, 0.5 * exact,
                        f"a new year's shade took {fast:.3f} s with the "
                        f"pre-filters and {exact:.3f} s without")

    def test_five_years_worked_ahead_are_the_same_step_sooner(self):
        """V4.38 (F340): the Year slider's step from 10 to 15, with the five
        years worked out while the window rested (``scene_memo.work_ahead``)
        and without. The same scene, and a fraction of the time: 0.21 to
        0.23 here over three runs (0.075 s against 0.33 s), 1 if the work
        ahead did nothing."""
        from src import scene_memo
        years = (1, 2, 3, 4, 5, 7, 10, 15, 20)
        took = {False: [], True: []}
        scenes = {}
        # The best of three each, turn about, as ``_best_new_year`` is: one
        # reading of each came to 0.501 on GitHub (V5.08's first run), where
        # it is 0.24 to 0.32 here.
        for _turn in range(3):
            for ahead in (False, True):
                memo = {}
                build_scene(self.project, year=10, when=_WHEN, memo=memo)
                if ahead:
                    self.assertFalse(scene_memo.work_ahead(memo, years, 600.0))
                scenes[ahead], spent = _timed(lambda: build_scene(
                    self.project, year=15, when=_WHEN, memo=memo))
                took[ahead].append(spent)
        self.assertEqual(_as_json(scenes[True]), _as_json(scenes[False]))
        with_it, without = min(took[True]), min(took[False])
        self.assertLess(with_it, 0.5 * without,
                        f"the step took {with_it:.3f} s with the years "
                        f"worked ahead and {without:.3f} s without")

    def test_a_year_tick_takes_well_under_what_it_took(self):
        """The best of three year ticks, the window's own step, against the
        same without the pre-filters. A month tick's 0.09 s, which they do
        not touch, is in both, so the ratio is looser: about 0.5 here, 0.39
        to 0.64 with three more runs beside it (the plan has the seconds)."""
        fast = min(self.fast_took[y] for y in _TICKS)
        exact = min(self.exact_took[y] for y in _TICKS)
        self.assertLess(fast, 0.8 * exact,
                        f"a year tick took {fast:.3f} s with the pre-filters "
                        f"and {exact:.3f} s without")


class TheBoundsHold(unittest.TestCase):
    """What the pre-filters stand on: a box that never leaves out a point
    the exact test would take."""

    def test_a_crowns_widest_is_never_narrower_than_it_anywhere(self):
        for r in (0.05, 0.1, 0.15, 0.2, 0.5, 1.0, 1.3333, 2.0, 4.7, 12.0,
                  31.5):
            widest = shade._tree_halfwidth_max(r)
            for k in range(2001):
                t = k / 2000
                self.assertLessEqual(shade._tree_halfwidth(t, r), widest,
                                     (t, r))
            self.assertLess(widest, max(r, 0.2) * 1.001)

    def test_a_point_outside_a_rings_box_is_outside_the_ring(self):
        rnd = random.Random(338)
        for _ in range(200):
            cx, cy = rnd.uniform(-60, 60), rnd.uniform(-60, 60)
            ring = [(cx + rnd.uniform(1, 9) * math.cos(a),
                     cy + rnd.uniform(1, 9) * math.sin(a))
                    for a in sorted(rnd.uniform(0, 2 * math.pi)
                                    for _ in range(rnd.randint(3, 9)))]
            a0, b0, a1, b1 = geometry.ring_box(ring)
            for x, y in ring:
                self.assertTrue(a0 < x < a1 and b0 < y < b1)
            for _ in range(60):
                x, y = rnd.uniform(-75, 75), rnd.uniform(-75, 75)
                if not (a0 <= x <= a1 and b0 <= y <= b1):
                    self.assertFalse(geometry.in_ring(x, y, ring), (x, y))

    def test_a_ring_with_no_points_has_no_box(self):
        with self.assertRaises(ValueError):
            geometry.ring_box([])

    def test_the_area_by_its_box_is_the_area_by_every_ring(self):
        """Overlapping areas, the outline's lawn (``base``), a ring too short
        to be an area, and spots on corners and edges, where a box is most
        likely to be wrong."""
        rnd = random.Random(2033)
        surfaces = []
        for k in range(40):
            cx, cy = rnd.uniform(-40, 40), rnd.uniform(-40, 40)
            ring = [[cx + rnd.uniform(2, 14) * math.cos(a),
                     cy + rnd.uniform(2, 14) * math.sin(a)]
                    for a in sorted(rnd.uniform(0, 2 * math.pi)
                                    for _ in range(rnd.randint(3, 10)))]
            surfaces.append({"ring": ring, "base": k == 0})
        surfaces.append({"ring": [[0, 0], [5, 5]]})
        surfaces.append({"ring": []})
        spots = [(rnd.uniform(-60, 60), rnd.uniform(-60, 60))
                 for _ in range(3000)]
        for s in surfaces:
            ring = s["ring"]
            spots += [tuple(p) for p in ring]
            spots += [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                      for p, q in zip(ring, ring[1:])]
            if len(ring) >= 3:
                a0, b0, a1, b1 = geometry.ring_box(ring, pad=0.0)
                spots += [(a0, b0), (a1, b1), (a0, b1), (a1, b0)]
        areas = scene_timeline.drawn_areas(surfaces)
        inside = 0
        for x, y in spots:
            want = _area_by_every_ring(x, y, surfaces)
            self.assertEqual(scene_timeline.place_of(x, y, surfaces), want,
                             (x, y))
            self.assertEqual(
                scene_timeline.place_of(x, y, surfaces, areas), want, (x, y))
            inside += want is not None
        self.assertGreater(inside, 500)


# ── a small design, for the everyday run ─────────────────────────────────────

_LAT, _LNG = 53.5, -113.5
_M = 111320.0                   # metres per degree of latitude

_CATALOGUE = {
    1: {"plant_type": "tree", "years_to_maturity": 12,
        "growth_curve": "fast_early", "mature_height_meters": 11.0,
        "mature_canopy_m": 8.0, "deciduous_evergreen": "deciduous",
        "common_name": "Aspen"},
    2: {"plant_type": "tree", "years_to_maturity": 20, "growth_curve": "steady",
        "mature_height_meters": 18.0, "mature_canopy_m": 6.0,
        "deciduous_evergreen": "evergreen", "common_name": "Spruce"},
    3: {"plant_type": "shrub", "years_to_maturity": 5, "growth_curve": "steady",
        "mature_height_meters": 2.5, "mature_canopy_m": 2.0,
        "sun_requirement": "full_sun,partial_shade",
        "common_name": "Saskatoon"},
    4: {"plant_type": "wildflower", "years_to_maturity": 2,
        "growth_curve": "steady", "mature_height_meters": 0.6,
        "mature_canopy_m": 0.4, "sun_requirement": "full_sun",
        "spread_habit": "self_seeding", "common_name": "Sun forb"},
    5: {"plant_type": "wildflower", "years_to_maturity": 2,
        "growth_curve": "steady", "mature_height_meters": 0.5,
        "mature_canopy_m": 0.5, "sun_requirement": "partial_shade",
        "deciduous_evergreen": "herbaceous", "common_name": "Shade forb"},
}


def _ll(east: float, north: float) -> tuple:
    return (_LAT + north / _M,
            _LNG + east / (_M * math.cos(math.radians(_LAT))))


def _small_design(seed: int) -> dict:
    """150 plants in a 40 m square, mostly forbs under a few trees, beside
    a tree and a house already there: the engine's every case, small."""
    rnd = random.Random(seed)
    placed = []
    for _ in range(150):
        lat, lng = _ll(rnd.uniform(-20, 20), rnd.uniform(-20, 20))
        placed.append({"plant_id": rnd.choice((1, 2, 3, 4, 4, 4, 5, 5)),
                       "lat": lat, "lng": lng})
    lat, lng = _ll(-12, 9)
    house = [list(reversed(_ll(e, n)))
             for e, n in ((6, -18), (16, -18), (16, -10), (6, -10), (6, -18))]
    static = [{"lat": lat, "lng": lng, "height_m": 14.0, "radius_m": 4.0,
               "kind": "tree", "foliage": "deciduous"},
              {"lat": _ll(11, -14)[0], "lng": _ll(11, -14)[1],
               "height_m": 7.0, "radius_m": 6.0, "kind": "building",
               "footprint": house, "what": "house"}]
    return {"placed": placed, "static_casters": static,
            "get_plant": _CATALOGUE.get, "origin": (_LAT, _LNG)}


class _Exact(se.SuccessionEngine):
    """The engine with its pre-filters off: every pair asked."""
    _PREFILTER = False


class ASmallDesignToo(unittest.TestCase):
    """The same promise as the park's, on a design small enough for every
    run: with the pre-filters and without, the same answers to the last
    digit, every year to 20."""

    def _pair(self, design: dict) -> tuple:
        args = dict(design)
        placed = args.pop("placed")
        return (se.SuccessionEngine(placed, **args), _Exact(placed, **args))

    def test_the_same_answers_every_year(self):
        for seed in (1, 2, 3):
            fast, exact = self._pair(_small_design(seed))
            self.assertIsNotNone(fast._grid(fast._casters(1.0)))
            self.assertEqual(fast._cands, exact._cands, seed)
            n = len(fast._plants)
            for year in (20, 1, 7, 3, 12, 20, 15):
                self.assertEqual(
                    [fast.experienced_shade(i, year) for i in range(n)],
                    [exact.experienced_shade(i, year) for i in range(n)],
                    (seed, year))
                self.assertEqual(
                    [fast.health_at(i, year) for i in range(n)],
                    [_health_from_year_one(exact, i, year)
                     for i in range(n)], (seed, year))
                self.assertEqual(
                    [fast.main_shader(i, year) for i in range(n)],
                    [exact.main_shader(i, year) for i in range(n)],
                    (seed, year))
            self.assertEqual(fast.evaluate_year(20), exact.evaluate_year(20))
            self.assertEqual(fast.recruits(20), exact.recruits(20))
            self.assertTrue(fast.evaluate_year(20)["counts"]["dead"],
                            "nothing died: the test proves too little")
            self.assertTrue(any(fast._wall_cache.values()),
                            "the house shades nothing")

    def test_a_spot_that_is_not_a_number_asks_every_caster(self):
        """A plant with no finite spot leaves the grid out, as before it."""
        design = _small_design(4)
        design["placed"].append({"plant_id": 4, "lat": _LAT,
                                 "lng": float("nan")})
        fast, exact = self._pair(design)
        self.assertIsNone(fast._grid(fast._casters(1.0)))
        self.assertEqual(fast._cands, exact._cands)
        n = len(fast._plants)
        self.assertEqual([fast.experienced_shade(i, 9) for i in range(n)],
                         [exact.experienced_shade(i, 9) for i in range(n)])


if __name__ == "__main__":
    unittest.main()
