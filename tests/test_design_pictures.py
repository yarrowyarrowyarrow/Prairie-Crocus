"""
tests/test_design_pictures.py — what the Design tab's pictures stand for (V5.03,
F408), without Qt.

A picture is believed sooner than a sentence, so each is held here to the
figures the rest of the app says: a month's column to the names in that month,
the yard from the side to the 3D's sizes, the yard from above to the area the
Overview measures, the score's bars to the score.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP = temp_db("design_pictures.db")
import src.db.plants as _plants_mod  # noqa: E402


def _yard(key=None):
    """One of the shipped examples, as it opens."""
    from src import onboarding
    _plants_mod.init_db()
    project, missing = onboarding.build_example_project(
        example=onboarding.example_for(key))
    assert not missing, missing
    return project


def _placed(project):
    from src.project_store import ProjectStore
    return ProjectStore(project).placed_plants


class TheYearsColumns(unittest.TestCase):
    """``season_picture``: the chart on the Overview and Through the year."""

    @classmethod
    def setUpClass(cls):
        from src import through_the_year
        cls.placed = _placed(_yard())
        cls.year = through_the_year.year(cls.placed)
        cls.rows = [_plants_mod.get_plant(i)
                    for i in {p["plant_id"] for p in cls.placed}]

    def test_a_column_is_as_tall_as_its_months_names(self):
        from src.season_picture import season
        months = season(self.year["months"], self.rows)
        self.assertEqual([m.month for m in months], list(range(1, 13)))
        for month, slot in zip(months, self.year["months"]):
            self.assertEqual(month.flowers, len(slot["flowering"]))
            self.assertEqual(sum(n for _c, n in month.colours), month.flowers)
            self.assertEqual(month.fruit, len(slot["fruit"]))
        self.assertGreater(max(m.flowers for m in months), 3)

    def test_a_plant_with_no_colour_recorded_is_grey_and_said_so(self):
        from src import season_picture as sp
        rows = {"A": {"common_name": "A", "flower_colours": "white, pink"},
                "B": {"common_name": "B", "flower_colours": ""}}
        self.assertEqual(sp.by_colour(["A", "B", "C"], rows),
                         (("", 2), ("white", 1)))
        june = sp.Month(6, (("", 2), ("white", 1)), 3)
        self.assertEqual(sp.month_words(june),
                         "June: 3 kinds in flower (1 white, 2 colour not "
                         "recorded).")
        for key in sp.ORDER:
            self.assertIn(key, sp.SWATCHES)
            self.assertIn(key, sp.WORDS)

    def test_a_gap_is_a_growing_month_with_nothing_out(self):
        from src import season_picture as sp
        plants = [{"common_name": "A", "flower_colours": "white"}]
        slots = [{"month": m, "flowering": ["A"] if m == 6 else []}
                 for m in range(1, 13)]
        gaps = [m.month for m in sp.season(slots, plants) if m.gap]
        self.assertEqual(gaps, [m for m in sp.GROWING_SEASON_MONTHS if m != 6])
        self.assertEqual(sp.month_words(sp.Month(1, (), 0)),
                         "January: resting.")
        self.assertIn("nothing in flower",
                      sp.month_words(sp.Month(5, (), 0, gap=True)))
        # An unplanted yard has no gap: it has nothing.
        self.assertFalse(any(m.gap for m in sp.season(slots, [])))


class TheYardFromTheSide(unittest.TestCase):
    """``growth_picture``: Over time's picture."""

    @classmethod
    def setUpClass(cls):
        cls.project = _yard()
        from src import growth_picture as gp
        cls.gp = gp
        cls.sides = gp.sides_of(cls.project)
        cls.side = cls.sides[0]

    def test_every_plant_is_in_it_inside_the_frame(self):
        self.assertEqual(len(self.side.stands), len(_placed(self.project)))
        for s in self.side.stands:
            self.assertTrue(0 <= s.along <= self.side.wide_m, s)
            self.assertTrue(-0.01 <= s.back <= self.side.deep_m + 0.01, s)
        backs = [s.back for s in self.side.stands]
        self.assertEqual(backs, sorted(backs, reverse=True),
                         "the near ones are drawn first, under the far")

    def test_the_sizes_are_the_3ds(self):
        from src.scene3d import plant_3d_state
        for year in (3, 12):
            for g in self.gp.grown(self.side, year)[::9]:
                state = plant_3d_state(
                    _plants_mod.get_plant(g.stand.plant_id), g.stand.lat,
                    g.stand.lng, year, planted_year=g.stand.first,
                    stood=self.side.stood)
                self.assertEqual((g.tall, g.wide),
                                 (state["height_m"], state["canopy_m"]))

    def test_it_grows_from_what_the_car_brings_home(self):
        from src.woody_growth import is_woody
        day = self.gp.grown(self.side, 0)
        for g in day:
            if not is_woody(_plants_mod.get_plant(g.stand.plant_id)):
                self.assertLessEqual(g.tall, self.gp.PLUG_M + 1e-6)
        tall = [self.gp.tallest(self.gp.grown(self.side, y))
                for y in (0, 2, 8, 20)]
        self.assertEqual(tall, sorted(tall))
        self.assertLess(tall[0], tall[-1] / 2)
        whole = self.gp.grown(self.side, None)
        self.assertGreaterEqual(self.gp.tallest(whole), tall[-1])
        self.assertLessEqual(self.gp.tallest(whole), self.side.tall_m + 1e-6)

    def test_a_plant_the_3d_leaves_out_is_left_out_here(self):
        """The 3D's own rule for a kind that lives a year or two: one answer
        to which plants are still there."""
        from src.project_store import plant_feature
        from src.scene3d import plant_3d_state
        from src.scene_contract import still_there
        gumweed = next(p for p in _plants_mod.search_plants("Gumweed")
                       if p["common_name"] == "Gumweed")
        near = _placed(self.project)[0]
        side = self.gp.sides_of(dict(self.project, features=(
            self.project["features"] + [plant_feature({
                "plant_id": gumweed["id"], "common_name": "Gumweed",
                "lat": near["lat"] + i * 2e-6, "lng": near["lng"]})
                for i in range(1, 13)])))[0]
        gone = 0
        for year in (20, 40):
            here = {(g.stand.lat, g.stand.lng) for g in
                    self.gp.grown(side, year)}
            for s in side.stands:
                state = plant_3d_state(_plants_mod.get_plant(s.plant_id),
                                       s.lat, s.lng, year)
                share = (state["presence_opacity"] if
                         state["successional_role"] == "pioneer" else 1.0)
                stands = still_there(s.plant_id, s.lat, s.lng, share)
                self.assertEqual((s.lat, s.lng) in here, stands)
                gone += not stands
        self.assertGreater(gone, 0, "nothing here ever lives out its time")

    def test_a_plant_of_a_later_year_waits_for_it(self):
        from src import planting_years as py
        from src.project_store import ProjectStore
        project = _yard()
        store = ProjectStore(project)
        py.apply(project, store, py.split(project, 3,
                                          get_plant=_plants_mod.get_plant))
        side = self.gp.sides_of(project)[0]
        firsts = [s.first or 1 for s in side.stands]
        self.assertEqual(set(firsts), {1, 2, 3})
        for year in (1, 2, 3):
            self.assertEqual(len(self.gp.grown(side, year)),
                             sum(f <= year for f in firsts))
        said = self.gp.words(side, 1, self.gp.grown(side, 1))
        self.assertIn(f"{sum(f > 1 for f in firsts)} more are planted in "
                      "later years", said)

    def test_a_size_that_is_not_one_is_what_most_are(self):
        """A file somebody sent says a tree is "tall": the page still opens."""
        import copy
        project = copy.deepcopy(self.project)
        odd = iter(("tall", None, -4, float("nan"), True) * 9)
        trees = [f["properties"] for f in project["features"]
                 if f["properties"].get("element_type") == "existing_tree"]
        for props in trees:
            props["height_m"] = props["canopy_radius_m"] = next(odd)
        self.assertGreater(len(trees), 2)
        there = [b for b in self.gp.sides_of(project)[0].blocks
                 if b.look != "building"]
        self.assertTrue(there)
        self.assertEqual({(b.tall, round(b.right - b.left, 6))
                          for b in there}, {(6.0, 6.0)})

    def test_a_house_in_the_way_gives_a_second_side(self):
        """The small yard's house stands between the street and its back
        beds, so it is drawn from the back as well, the clearer first."""
        self.assertTrue(any(b.look == "building" for b in self.side.blocks))
        self.assertEqual(len(self.sides), 2)
        self.assertLessEqual(self.sides[0].behind, self.sides[1].behind)
        self.assertNotEqual(self.sides[0].seen, self.sides[1].seen)

    def test_a_colour_in_it_is_a_flower_that_is_out(self):
        from src.habitat_score import parse_month_range
        out = [s for s in self.side.stands if s.colour]
        self.assertTrue(out)
        for s in out:
            plant = _plants_mod.get_plant(s.plant_id)
            self.assertIn(self.side.month,
                          parse_month_range(plant["bloom_period"]))
            self.assertNotIn(s.look, ("grass", "conifer"))

    def test_it_says_itself(self):
        said = self.gp.words(self.side, 5, self.gp.grown(self.side, 5))
        self.assertIn(self.side.seen, said)
        self.assertIn("In summer 5", said)
        self.assertRegex(said, r"the tallest \d+\.\d m; full grown, \d+ m\.")

    def test_nothing_placed_is_no_picture(self):
        self.assertEqual(self.gp.sides_of({}), [])
        self.assertTrue(self.gp.Side().empty)


class TheYardFromAbove(unittest.TestCase):
    """``yard_sketch``: the Overview's cover, and what a hose reaches."""

    @classmethod
    def setUpClass(cls):
        from src.yard_sketch import sketch
        cls.project = _yard()
        cls.at = sketch(cls.project)

    @staticmethod
    def _area(ring):
        return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2)
                       in zip(ring, ring[1:] + ring[:1]))) / 2

    def test_the_ground_is_the_area_the_overview_measures(self):
        try:
            from src.yard_overview import local_area
            _proj, area = local_area(self.project)
        except ImportError:                                # pragma: no cover
            self.skipTest("no shapely")
        drawn = sum(self._area(outer) - sum(self._area(h) for h in holes)
                    for outer, *holes in self.at.ground)
        self.assertAlmostEqual(drawn, area.area, delta=area.area * 0.01)

    def test_every_plant_and_the_lot_are_on_it(self):
        self.assertEqual(len(self.at.discs), len(_placed(self.project)))
        self.assertGreater(len(self.at.lot), 2)
        for x, y in self.at.lot:
            self.assertTrue(-0.6 <= x <= self.at.width_m + 0.6)
            self.assertTrue(-0.6 <= y <= self.at.height_m + 0.6)

    def test_a_hoses_reach_is_the_figure_the_words_say(self):
        from src.water_budget import tap_reach
        from src.yard_sketch import from_taps
        drawn = sorted(from_taps(self.at))
        said = sorted(tap_reach(self.project)["metres"])
        self.assertEqual(len(drawn), len(said))
        for a, b in zip(drawn, said):
            self.assertAlmostEqual(a, b, delta=0.15)

    def test_nothing_drawn_is_an_empty_sketch(self):
        from src.yard_sketch import Sketch, from_taps, sketch
        self.assertTrue(sketch({}).empty)
        self.assertEqual(from_taps(Sketch()), [])


class TheHabitatScore(unittest.TestCase):
    """``habitat_words``: the parts, the records, what a plant holds up."""

    @classmethod
    def setUpClass(cls):
        from src.habitat_score import compute_habitat_score
        cls.placed = _placed(_yard())
        cls.result = compute_habitat_score(cls.placed, [])

    def test_the_seven_parts_are_the_score(self):
        from src import habitat_words as hw
        parts = hw.parts(self.result)
        self.assertEqual(len(parts), 7)
        self.assertEqual(sum(p.most for p in parts), 100)
        self.assertEqual(round(sum(p.score for p in parts)),
                         self.result.total)
        for p in parts:
            self.assertLessEqual(p.score, p.most, p.name)
            self.assertIn(p.count, p.words)
            self.assertNotIn("_", p.name + p.count)

    def test_a_layer_begun_says_so(self):
        """Half a layer's points with *0 of 4* beside them had no reason."""
        from types import SimpleNamespace
        from src import habitat_words as hw
        thin = SimpleNamespace(
            as_dict=self.result.as_dict, layer_basis="a grassland's layers",
            layer_detail={"grass": {"have": 1, "present": False},
                          "forb": {"have": 5, "present": True},
                          "shrub": {"have": 0, "present": False}},
            **{k: getattr(self.result, k) for k in (
                "native_species", "n_species", "bloom_months",
                "keystone_species", "host_species", "bird_species",
                "habitat_struct_types", "layers_present")})
        layers = next(p for p in hw.parts(thin) if p.key == "layers")
        self.assertEqual(layers.count, "1 of 3, 1 thin")
        line = hw._layers_line(thin)
        self.assertIn("Thin: grasses", line)
        self.assertIn("Absent: shrubs", line)

    def test_the_records_are_shares_of_the_kinds(self):
        """A design whose kinds are nearly all recorded here had read *Barely
        recorded here*: the band of the thinnest was shown for them all."""
        from src import habitat_words as hw
        rows = hw.records({"known": True, "counts": {
            "high": 90, "medium": 10, "low": 6, "unknown": 0}})
        self.assertEqual(rows, [("high", "well recorded", 90),
                                ("medium", "recorded", 10),
                                ("low", "barely recorded", 6)])
        self.assertEqual(hw.records({"known": False}), [])
        self.assertEqual(hw.records({}), [])

    def test_the_animals_come_a_group_at_a_time(self):
        from src import habitat_words as hw

        def animal(name, taxon, n):
            return {"name": name, "taxon": taxon, "food": True,
                    "common_name": name, "scientific_name": "Genus species",
                    "plants": {str(i): ("nectar",) for i in range(n)}}
        best = hw.best_fed([animal("Bee one", "bee", 9),
                            animal("Bee two", "bee", 8),
                            animal("Robin", "bird", 2),
                            animal("Monarch", "lepidoptera", 3)])
        self.assertEqual([a["name"] for a in best],
                         ["Monarch", "Robin", "Bee one", "Bee two"])

    def test_a_pulled_plant_says_who_is_left_with_nothing(self):
        from src import habitat_words as hw
        lead, score, rows = hw.pulled({
            "score_before": 90, "score_after": 88, "species_lost": 3,
            "chain_snaps": True, "verdict": "",
            "species_lost_by_taxon": {"bee": ["A", "B"], "bird": ["C"]},
            "lost_in_english": {"bee": ["Bumble bee"], "bird": ["Robin"]}})
        self.assertIn("3 kinds of wildlife have no plant here", lead)
        self.assertIn("caterpillars to birds", lead)
        self.assertEqual(score, "The score goes from 90 to 88.")
        self.assertEqual([t for t, _w in rows], ["bee", "bird"])
        self.assertIn("Bumble bee and others", rows[0][1])
        self.assertNotIn("others", rows[1][1])

    def test_a_plant_nobody_misses_says_why(self):
        from src import habitat_words as hw

        def lead(left, fed):
            return hw.pulled({
                "score_before": 90, "score_after": 90, "species_lost": 0,
                "common_name": "Fireweed", "remaining_copies": left,
                "species_supported": fed})
        self.assertEqual(lead(2, 9), (
            "Nothing is lost: 2 more Fireweed feed the same animals.",
            "The score stays 90.", []))
        self.assertIn("1 more Fireweed feeds", lead(1, 9)[0])
        self.assertIn("each of the 9 kinds recorded on it has another plant",
                      lead(0, 9)[0])
        self.assertIn("the one kind recorded on it has", lead(0, 1)[0])
        self.assertIn("No animal is recorded", lead(0, 0)[0])

    def test_a_pulled_plants_figures_are_the_pages(self):
        """The card had worked its score out with no site, so it began at a
        number the dial above it did not say."""
        from src.habitat_score import compute_habitat_score
        from src.plant_impact import pull_plant_impact
        pin = {"latitude": 53.5461, "longitude": -113.4938}
        whole = compute_habitat_score(self.placed, [],
                                      ecoregion="aspen_parkland",
                                      site_config=pin)
        r = pull_plant_impact(self.placed, [], self.placed[0]["plant_id"],
                              ecoregion="aspen_parkland", site_config=pin)
        self.assertEqual(r["score_before"], whole.total)


class TheTables(unittest.TestCase):
    """Their cells are markup, so a name from a design is escaped (V4.32)."""

    def test_a_name_is_a_name(self):
        try:
            from src.hours_card import numbers_html
        except ImportError:                                # pragma: no cover
            self.skipTest("PyQt6 not installed in this env")
        from types import SimpleNamespace
        from src import result_tables as rt
        odd = "<img src=x>"
        said = numbers_html(SimpleNamespace(
            structure_detail=[{"name": odd, "qty": 2, "hours_total": 9.0}],
            bands=[]), {odd: {"count": 1, "native": 0, "low": 1, "high": 2}})
        self.assertNotIn("<img", said.lower())
        self.assertIn("&lt;img src=x&gt; × 2", said)
        self.assertEqual(rt.plural("wildflower"), "Wildflowers")


class OneColourAPlant(unittest.TestCase):
    """A flower is one colour on the year's chart and down the Planted list."""

    def test_every_plant_of_the_catalogue(self):
        try:
            from src.photo_tiles import plant_rows
            from src.planted_rows import colour_of
        except ImportError:                                # pragma: no cover
            self.skipTest("PyQt6 not installed in this env")
        from src.season_picture import SWATCHES, by_colour
        plants = _plants_mod.get_all_plants()
        rows = plant_rows([p["id"] for p in plants])
        for p in plants:
            (key, _n), = by_colour([p["common_name"]], {p["common_name"]: p})
            self.assertEqual(colour_of(rows[p["id"]]), SWATCHES[key],
                             p["common_name"])


class ThePlantedRows(unittest.TestCase):
    """``planted_rows.order``: four orders, nothing unknown thrown away."""

    ROWS = [(1, 5, "aster", {"bloom": [8, 9], "animals": {"bee": 4}}),
            (2, 9, "Willow", {"bloom": [4], "animals": {"bee": 2, "bird": 9}}),
            (3, 1, "Fern", None)]

    def test_the_orders(self):
        try:
            from src.planted_rows import SORTS, order
        except ImportError:                                # pragma: no cover
            self.skipTest("PyQt6 not installed in this env")

        def by(key):
            return [r[0] for r in order(self.ROWS, key)]
        self.assertEqual(by("most"), [2, 1, 3])
        self.assertEqual(by("first"), [2, 1, 3])     # not known goes last
        self.assertEqual(by("feeds"), [2, 1, 3])
        self.assertEqual(by("name"), [1, 3, 2])
        self.assertEqual({k for k, _w in SORTS},
                         {"most", "first", "feeds", "name"})
        for key, _words in SORTS:
            self.assertEqual(len(order(self.ROWS, key)), 3)


class TheWater(unittest.TestCase):
    """``water_words``: the sentences and the parts of the roof's rain."""

    def _roof(self, *ends):
        from src import runoff
        from src.runoff import Runoff
        from src.water_budget import roof_water
        out = []
        for i, end in enumerate(ends):
            r = Runoff(key=str(i), start=(0, 0), path=[], ends=end)
            r.roof_m2 = 50.0
            out.append(r)
        self.assertTrue(hasattr(runoff, "CAUGHT"))
        return roof_water(out, 300.0)

    def test_a_roof_nobody_drew_is_a_roof_of_so_many_metres(self):
        from src import runoff
        from src import water_words as ww
        given = ww.Given(200.0, 80.0, 0, 0, 0)
        self.assertEqual(ww.roof_line(self._roof(), given, 300.0),
                         "A roof of 80 m² sheds about 19,200 L of it.")
        self.assertRegex(ww.roof_line(self._roof(runoff.LEAVES), given, 300.0),
                         r"^The roof sheds about [\d,]+ L of it\.$")
        self.assertEqual(ww.roof_line(
            self._roof(), given._replace(roof_m2=0.0), 300.0), "")

    def test_the_parts_are_the_whole_of_the_roofs_water(self):
        from src import runoff
        from src import water_words as ww
        roof = self._roof(runoff.CAUGHT, runoff.POOLS, runoff.LEAVES,
                          runoff.UNKNOWN)
        parts = ww.fates(roof)
        self.assertEqual(len(parts), 4)
        self.assertAlmostEqual(sum(n for _w, n, _c in parts), roof["litres"])
        self.assertEqual(parts[-1][0], "Not known yet")

    def test_none_of_it_known_draws_nothing(self):
        """With the ground's heights not fetched, one grey bar of everything
        said nothing (P9)."""
        from src import runoff
        from src import water_words as ww
        self.assertEqual(ww.fates(self._roof(runoff.UNKNOWN,
                                             runoff.UNKNOWN)), [])
        self.assertEqual(ww.fates(self._roof()), [])

    def test_next_to_nothing_is_said_as_that(self):
        from src import water_words as ww
        self.assertEqual(ww.litres_words(0.4), "under 5 L")
        self.assertEqual(ww.litres_words(0), "0 L")
        self.assertRegex(ww.litres_words(16360), r"^16,\d+ L$")

    def test_the_key_counts_the_plants_and_leaves_out_none(self):
        from src import water_words as ww
        reach = {"taps": 1, "metres": [3, 9, 18, 40]}
        self.assertEqual([w for _c, w in ww.reach_key(reach, "abc")],
                         ["2 within a 15 m hose", "1 within 23 m",
                          "1 farther"])
        self.assertEqual(
            ww.reach_words({"taps": 1, "metres": [3, 9]}),
            "A 15 m hose reaches every plant.")
        self.assertIn("40 m", ww.reach_words(reach))

    def test_no_balance_is_said(self):
        """R38: rain a planting could not have used is not credited to it."""
        import inspect
        from src import water_page, water_words
        for module in (water_words, water_page):
            text = inspect.getsource(module).lower()
            for word in ("surplus", "deficit", "shortfall"):
                self.assertNotIn(word, text, module.__name__)


class TheHours(unittest.TestCase):
    """``hours_card``: four bars that are the care calendar's."""

    @classmethod
    def setUpClass(cls):
        try:
            from src import hours_card
        except ImportError:                                # pragma: no cover
            raise unittest.SkipTest("PyQt6 not installed in this env")
        from src.maintenance_calendar import (build_maintenance_calendar,
                                              ground_of)
        cls.hc = hours_card
        project = _yard()
        cls.calendar = build_maintenance_calendar(
            _placed(project), get_plant=_plants_mod.get_plant,
            ground=ground_of(project))

    def test_a_bar_is_a_band_as_hours_a_week(self):
        from src.maintenance_calendar import GROWING_WEEKS
        spans = self.hc.spans(self.calendar)
        self.assertEqual(len(spans), len(self.calendar.bands))
        for span, band in zip(spans, self.calendar.bands):
            self.assertAlmostEqual(span.low * GROWING_WEEKS, band.hours_low)
            self.assertAlmostEqual(span.high * GROWING_WEEKS, band.hours_high)
            self.assertEqual(span.name, band.label)
            self.assertIn(f"{band.hours_low:,.0f}–{band.hours_high:,.0f} h a "
                          "year", span.words)

    def test_the_verdict_is_against_a_persons_own_hours(self):
        top = max(s.high for s in self.hc.spans(self.calendar)[:1])
        good = self.hc.verdict(self.calendar, top + 1)
        self.assertEqual(good, ("good", "Year 1 fits your time", ""))
        status, words, more = self.hc.verdict(self.calendar, top - 1)
        self.assertEqual((status, words), ("look", "Year 1 may not fit"))
        self.assertIn(f"{top:,.0f} h a week", more)

    def test_week_words_are_as_sure_as_the_estimate(self):
        self.assertEqual(self.hc.week_words(22 * 58.2, 22 * 120.9), "58–121 h")
        self.assertEqual(self.hc.week_words(22 * 0.9, 22 * 1.9), "0.9–1.9 h")
        self.assertEqual(self.hc.week_words(22 * 2, 22 * 2), "2.0 h")


class ThePlansStages(unittest.TestCase):
    """``conversion_plan``: a stage's jobs, each with a sign and a few
    words."""

    @classmethod
    def setUpClass(cls):
        from src.conversion_plan import build_conversion_schedule
        cls.schedule = build_conversion_schedule(
            _placed(_yard()), get_plant=_plants_mod.get_plant)

    def test_every_stage_has_jobs_said_shortly(self):
        from src.conversion_plan import SIGNS
        self.assertTrue(self.schedule.stages)
        for stage in self.schedule.stages:
            self.assertTrue(stage.jobs, stage.stage)
            for job in stage.jobs:
                self.assertIn(job.sign, SIGNS)
                self.assertLessEqual(len(job.words.split()), 14, job.words)

    def test_the_slider_and_the_strip_agree(self):
        from src.conversion_plan import MILESTONES, stage_index
        self.assertEqual(len(MILESTONES), len(self.schedule.stages))
        for i, (year, _label) in enumerate(MILESTONES):
            self.assertEqual(stage_index(year), i)
        years = [stage_index(y) for y in range(0, 61)]
        self.assertEqual(years, sorted(years))


if __name__ == "__main__":
    unittest.main()
