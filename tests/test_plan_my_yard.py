"""
tests/test_plan_my_yard.py — the planner keeps out what is drawn and replaces
its own last plan (V3.18, docs/homeowner/07-plan-my-yard.md).

PY-3: a drawn path, patio or building was kept out as one circle about its
centre reaching its farthest corner, so a 1 x 10 m path through a 15 x 10 m
yard took the plan from 42 plants to 18. ``docs/homeowner/prototypes/
plan_my_yard_probe.py`` measured it; the first test here is that probe's path
row, held.

PY-5: running the planner twice stacked a second identical plan on the first,
every plant on its own twin (the first-pass review's R2). Each run now stamps
its plants and structures with a ``plan_run``, and the next run removes that
run's features inside the same undo checkpoint it adds its own in.
"""

import contextlib
import json
import math
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.db.plants as _plants_mod  # noqa: E402

_TMP = tempfile.mkdtemp(prefix="permadesign_plan_test_")


def _use_our_db():
    _plants_mod._DATA_DIR = _TMP
    _plants_mod._DB_PATH = os.path.join(_TMP, "t.db")
    _plants_mod.init_db()


from tests._support import qapp  # noqa: E402
from src.project_store import (  # noqa: E402
    ProjectStore, laid, laid_beds, last_plan, without_plan,
)

# The probe's yard: 15 x 10 m in south Edmonton.
LAT0, LNG0 = 53.5232, -113.5263
KX = 111320 * math.cos(math.radians(LAT0))
KY = 111320.0
BOUNDARY = [[LAT0 + n / KY, LNG0 + e / KX]
            for e, n in ((0, 0), (15, 0), (15, 10), (0, 10))]
SITE = {"latitude": LAT0 + 5 / KY, "longitude": LNG0 + 7 / KX}


def _drawn(kind, x0, y0, x1, y1):
    ring = [[LNG0 + e / KX, LAT0 + n / KY]
            for e, n in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": {"element_type": "custom_shape", "shape_type": kind}}


class TestAPathCostsOnlyItsOwnGround(unittest.TestCase):
    """The probe's path row: within 10% of the plan with nothing drawn, and
    nothing on the path."""

    @classmethod
    def setUpClass(cls):
        _use_our_db()

    def _plants(self, features):
        from src.llm_design import generate_design_offline
        from src.onboarding import FIRST_RUN_GOALS
        project = generate_design_offline(
            site_config=SITE, boundary=BOUNDARY, goals=list(FIRST_RUN_GOALS),
            density="balanced", existing_features=features).as_dict()
        out = []
        for f in project["features"]:
            if f["properties"].get("plant_id"):
                lng, lat = f["geometry"]["coordinates"]
                out.append(((lng - LNG0) * KX, (lat - LAT0) * KY))
        try:
            from src import yard_overview
            whole = {"features": project["features"] + list(features)}
            cover = (yard_overview.cover(whole) or {}).get("share", 0.0)
        except ImportError:
            cover = None
        return out, cover

    def test_a_one_metre_path_keeps_the_plan(self):
        open_yard, open_cover = self._plants([])
        with_path, path_cover = self._plants([_drawn("Pathway", 7, 0, 8, 10)])
        # Per m2 of ground left (V3.28): a plan fills to a cover, so 10 m2
        # of path is 10 m2 fewer to fill, not half the yard. Since V3.80 the
        # plan aims at that cover from the start, and how many plants make it
        # depends on the kinds, so the rule is the cover (as the probe's).
        if open_cover is not None:
            self.assertGreaterEqual(path_cover, open_cover - 0.05,
                                    f"{path_cover:.0%} with the path, "
                                    f"{open_cover:.0%} without")
        else:
            self.assertGreaterEqual(len(with_path),
                                    0.9 * len(open_yard) * (140 / 150))
        on_path = [p for p in with_path if 7 <= p[0] <= 8]
        self.assertEqual(on_path, [])


# ── replace, not stack ──────────────────────────────────────────────────────

def _plant(pid, lat, lng, **props):
    p = {"element_type": "plant", "plant_id": pid, "common_name": f"P{pid}"}
    p.update(props)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": p}


def _pond(lat, lng, **props):
    p = {"element_type": "structure", "struct_id": "pond", "size_m": 4.0,
         "struct_def": {"id": "pond", "size_m": 4.0}}
    p.update(props)
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": p}


def _in_yard(pid, x, y, **props):
    """A plant so many metres into the yard."""
    return _plant(pid, LAT0 + y / KY, LNG0 + x / KX, **props)


class TestTheLastPlan(unittest.TestCase):

    def test_none_without_a_generated_plant(self):
        self.assertEqual(last_plan([_plant(1, 53.5, -113.5)]), ("", 0))
        self.assertEqual(last_plan([]), ("", 0))

    def test_the_most_recent_run_and_its_plants(self):
        feats = [_plant(1, 53.5, -113.5, plan_run="a"),
                 _plant(2, 53.5, -113.6, plan_run="b"),
                 _plant(3, 53.6, -113.5, plan_run="b"),
                 _pond(53.6, -113.6, plan_run="b"),
                 _plant(4, 53.7, -113.5)]                 # by hand, later
        self.assertEqual(last_plan(feats), ("b", 2))

    def test_a_plan_from_before_v3_18_is_known_by_its_group(self):
        feats = [_plant(1, 53.5, -113.5, pattern_kind="generated",
                        placement_group_id="g1"),
                 _plant(2, 53.5, -113.6, pattern_kind="generated",
                        placement_group_id="g2"),
                 _plant(3, 53.6, -113.5, pattern_kind="generated",
                        placement_group_id="g2"),
                 _plant(4, 53.7, -113.5, placement_group_id="g2")]
        self.assertEqual(last_plan(feats), ("legacy:g2", 2))
        kept = without_plan(feats, "legacy:g2")
        self.assertEqual([f["properties"]["plant_id"] for f in kept], [1, 4])

    def test_removing_a_plan_takes_its_structures_and_leaves_the_rest(self):
        project = {"features": [
            _plant(1, 53.5, -113.5, plan_run="a"),
            _pond(53.6, -113.6, plan_run="a"),
            _pond(53.6, -113.7),                           # placed by hand
            _plant(2, 53.7, -113.5)]}                      # placed by hand
        store = ProjectStore(project)
        self.assertEqual(store.remove_plan("a"), 2)
        self.assertEqual([f["properties"].get("plan_run")
                          for f in project["features"]], [None, None])
        self.assertEqual([r["plant_id"] for r in store.placed_plants], [2])
        self.assertEqual(store.check_consistency(), [])
        self.assertEqual(store.remove_plan(""), 0)

    def test_the_beds_a_plan_laid_go_with_it_or_stay(self):
        """F567 (V5.29). They outlive its plants where the next plan is for
        them, and one a person has had a hand in is theirs."""
        def design():
            beds = [_drawn("Garden Bed", x, 1, x + 4, 4) for x in (0, 5, 10)]
            for i, bed in enumerate(beds):
                bed["properties"].update(kind="bed", shape_id=f"b{i}",
                                         label="")
                laid(bed, "a")
            return beds, {"features": beds + [
                _in_yard(1, 1, 2, plan_run="a"), _drawn(
                    "Garden Bed", 0, 6, 4, 9)]}
        beds, project = design()
        feats = project["features"]
        self.assertEqual(laid_beds(feats, "a"), beds)
        self.assertEqual(laid_beds(feats, "b") + laid_beds(feats, ""), [])
        self.assertEqual(without_plan(feats, "a"), beds + feats[-1:])
        self.assertEqual(without_plan(feats, "a", beds=True), feats[-1:])
        # A design opened again is as it was saved.
        again = json.loads(json.dumps(feats))
        self.assertEqual(len(laid_beds(again, "a")), 3)
        # Named, reshaped, moved, and planted in by hand: each a person's.
        beds[0]["properties"]["label"] = "Mum's bed"
        self.assertEqual(laid_beds(feats, "a"), beds[1:])
        beds[0]["properties"]["label"] = ""
        beds[1]["geometry"]["coordinates"][0][2][1] += 1.0 / KY
        self.assertEqual(laid_beds(feats, "a"), [beds[0], beds[2]])
        for corner in beds[2]["geometry"]["coordinates"][0]:
            corner[0] += 0.5 / KX
        self.assertEqual(laid_beds(feats, "a"), beds[:1])
        feats.append(_in_yard(9, 2, 3))
        self.assertEqual(laid_beds(feats, "a"), [])
        # The store takes them in the same breath as the plants.
        beds, project = design()
        store = ProjectStore(project)
        self.assertEqual(store.remove_plan("a", beds=True), 4)
        self.assertEqual(len(project["features"]), 1)

    def test_the_run_rides_on_the_plant_and_its_index_entry(self):
        store = ProjectStore({"features": []})
        rec = store.add_plant(7, "P7", 53.5, -113.5, plan_run="r1")
        self.assertEqual(rec["plan_run"], "r1")
        self.assertEqual(store.features[0]["properties"]["plan_run"], "r1")
        self.assertEqual(store.records_from_features()[0]["plan_run"], "r1")


class _Generated:
    """What the worker hands ``_render``: two plants and a pond."""

    def __init__(self, shift=0.0):
        # One dict, as ``permadesign_api.Project`` keeps: the controller
        # leaves a note of its own in it (V5.29).
        self._project = {"features": [
            _plant(11, 53.50 + shift, -113.50),
            _plant(12, 53.50 + shift, -113.5001),
            _pond(53.5002 + shift, -113.50)], "properties": {}}

    def as_dict(self):
        return self._project


class TestRunningItTwice(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        try:
            import src.controllers.generation as gen  # PyQt6 at import
        except Exception as exc:  # noqa: BLE001
            raise unittest.SkipTest(f"generation controller needs PyQt6: {exc}")
        cls.gen = gen

    def setUp(self):
        self.main = mock.MagicMock()
        self.main._project = {"type": "FeatureCollection", "properties": {},
                              "features": [_plant(99, 53.6, -113.6)]}
        self.main._placed_plants = []
        self.main._store = ProjectStore(self.main._project,
                                        self.main._placed_plants)
        self.main._store.rebuild_index()
        self.main._plant_info.return_value = (0.5, "wildflower", None)
        self.checkpoints = []

        @contextlib.contextmanager
        def checkpoint(label=""):
            before = json.dumps(self.main._project["features"], sort_keys=True)
            yield
            self.checkpoints.append(
                (before, json.dumps(self.main._project["features"],
                                    sort_keys=True)))

        self.main._persistence.checkpoint = checkpoint
        self.ctl = self.gen.GenerationController(self.main)

    def _run(self, shift, *, replace):
        self.ctl._replacing = (last_plan(self.main._project["features"])[0]
                               if replace else "")
        with mock.patch.object(self.gen, "QMessageBox"):
            self.ctl._render(_Generated(shift))
        self.ctl._finish_ui()

    def _kinds(self):
        # A plan's pond lands as the Yard palette draws one since V3.72, an
        # area of the pond kind (src/yard_upgrade.py), and the plan owns it.
        from src import yard_kinds
        out = {"generated": 0, "by_hand": 0, "ponds": 0}
        for f in self.main._project["features"]:
            p = f["properties"]
            kind = yard_kinds.kind_of(f)
            if kind is not None and kind.key == "pond":
                out["ponds"] += 1
            elif p.get("plan_run"):
                out["generated"] += 1
            else:
                out["by_hand"] += 1
        return out

    def test_twice_is_one_plan(self):
        self._run(0.0, replace=False)
        self._run(0.001, replace=True)
        self.assertEqual(self._kinds(),
                         {"generated": 2, "by_hand": 1, "ponds": 1})
        self.assertEqual(self.main._store.check_consistency(), [])
        self.main._persistence.redraw.assert_called_once()

    def test_add_to_it_instead_keeps_both(self):
        self._run(0.0, replace=False)
        self._run(0.001, replace=False)
        self.assertEqual(self._kinds(),
                         {"generated": 4, "by_hand": 1, "ponds": 2})

    def test_a_replace_is_one_undo_step_back_to_the_first_plan(self):
        self._run(0.0, replace=False)
        first = json.dumps(self.main._project["features"], sort_keys=True)
        self._run(0.001, replace=True)
        before, after = self.checkpoints[-1]
        self.assertEqual(before, first)       # undo restores exactly this
        self.assertNotEqual(after, first)

    def test_each_plan_keeps_where_it_was_asked_for(self):
        """F471 (V5.13): the Overview, the mulch and the printed plan measure
        the ground a plan was asked for, a design opened again too."""
        from src import yard_overview
        self.ctl._answers = {"where": "yard"}
        self._run(0.0, replace=False)
        first = json.loads(json.dumps(self.main._project["features"]))
        self.assertTrue(yard_overview.whole_yard(self.main._project))
        self.ctl._answers = {"where": "beds"}
        self._run(0.001, replace=True)
        self.assertFalse(yard_overview.whole_yard(self.main._project))
        run, _n = last_plan(self.main._project["features"])
        self.assertEqual(
            yard_overview.where_asked(self.main._project, run), "beds")
        self.main._project["features"][:] = first              # an undo
        self.assertTrue(yard_overview.whole_yard(self.main._project))
        # *About this plan* asks the design first, not the last run's answers.
        with mock.patch("src.plan_notes.summary") as summary, \
                mock.patch("src.plan_about.AboutPlan"):
            self.ctl.show_about()
        self.assertEqual(summary.call_args.kwargs["where"], "yard")

    def test_anywhere_opens_the_beds_and_a_plan_for_them_does_not(self):
        """F471 (V5.13). Taken out of what the planner is handed, a bed drawn
        on a lawn was lawn to it, and stayed bare."""
        from src import exclusion
        lawn = _drawn("Lawn Area", 0, 0, 9, 9)
        bed, garden = _drawn("Garden Bed", 2, 2, 6, 5), _drawn(
            "Custom", 7, 7, 9, 9)
        garden["properties"]["kind"] = "rain_garden"
        self.main._project["features"] += [lawn, bed, garden]
        for where in ("yard", "beds"):
            with mock.patch.object(self.ctl, "_start") as start:
                self.ctl._run({"where": where, "goals": []})
            said = start.call_args.kwargs
            self.assertNotIn("where", said)
            self.assertFalse(said["own_only"])
            given = said["existing_features"]
            self.assertIn(lawn, given)
            self.assertIn(garden, given, "planted by a rule of its own")
            self.assertEqual(bed in given, where == "beds")
            self.assertEqual(exclusion.opened_rings(given), (
                [] if where == "beds" else bed["geometry"]["coordinates"]))
        self.assertIn(bed, self.main._project["features"])

    # ── New beds (F567, V5.29) ───────────────────────────────────────────

    def _new_beds(self, *corners):
        """What ``bed_preview.Preview`` hands over: beds 4 m by 3."""
        class Beds:
            replacing = last_plan(self.main._project["features"])[0]
            laid = [_drawn("Garden Bed", x, y, x + 4, y + 3)
                    for x, y in corners]

            def features(self):
                return self.laid
        for i, bed in enumerate(Beds.laid):
            bed["properties"].update(kind="bed", label="",
                                     shape_id=f"new{corners[i]}")
        return Beds()

    def _plant_beds(self, beds, shift=0.0, **answers):
        """*Plant these*, with the planner's answer made up; what it was
        handed."""
        with mock.patch.object(self.ctl, "_start") as start:
            self.ctl._plant_beds(beds, dict({"where": "new", "goals": []},
                                            **answers))
        with mock.patch.object(self.gen, "QMessageBox"):
            self.ctl._render(_Generated(shift))
        self.ctl._finish_ui()
        return start.call_args.kwargs

    def _beds(self):
        return [f["properties"]["shape_id"]
                for f in self.main._project["features"]
                if f["properties"].get("kind") == "bed"]

    def test_the_beds_come_in_with_their_plants_in_one_step(self):
        mine = _drawn("Garden Bed", 0, 6, 4, 9)
        mine["properties"].update(kind="bed", shape_id="mine")
        self.main._project["features"].append(mine)
        before = json.dumps(self.main._project["features"], sort_keys=True)
        beds = self._new_beds((0, 0), (6, 0))
        said = self._plant_beds(beds)
        self.assertEqual(
            [f["properties"].get("shape_id")
             for f in said["existing_features"]],
            [None, "new(0, 0)", "new(6, 0)"], "a bed of one's own is let be")
        self.assertFalse(set(said) & {"where", "beds", "mulch"})
        self.assertEqual(self._beds(), ["mine", "new(0, 0)", "new(6, 0)"])
        run, plants = last_plan(self.main._project["features"])
        self.assertEqual((plants, len(laid_beds(
            self.main._project["features"], run))), (2, 2))
        self.assertEqual(self.main.map_widget.load_shape.call_count, 3,
                         "each bed, and the plan's pond")
        self.assertEqual(len(self.checkpoints), 1)
        self.assertEqual(self.checkpoints[0][0], before, "one Undo")
        notes = self.main._project["properties"]["generation_notes"]
        self.assertEqual([n["code"] for n in notes], ["beds_laid"])
        self.assertIn("laid 2 beds, placed 2 plants", self.main.statusBar()
                      .showMessage.call_args.args[0])

    def test_try_another_plants_the_same_beds(self):
        self._plant_beds(self._new_beds((0, 0), (6, 0)))
        with mock.patch.object(self.ctl, "_start") as start:
            self.ctl.try_another()
        self.assertEqual(start.call_args.kwargs["variant"], 1)
        given = start.call_args.kwargs["existing_features"]
        self.assertEqual([f["properties"].get("shape_id") for f in given
                          if f["properties"].get("kind") == "bed"],
                         ["new(0, 0)", "new(6, 0)"])
        with mock.patch.object(self.gen, "QMessageBox"):
            self.ctl._render(_Generated(0.0001))
        self.ctl._finish_ui()
        self.assertEqual(self._beds(), ["new(0, 0)", "new(6, 0)"])
        run, plants = last_plan(self.main._project["features"])
        self.assertEqual((plants, len(laid_beds(
            self.main._project["features"], run))), (2, 2),
            "they are the new plan's now")
        self.assertIn("beds_laid", [
            n["code"] for n in
            self.main._project["properties"]["generation_notes"]])

    def test_new_beds_take_the_place_of_the_last_ones(self):
        self._plant_beds(self._new_beds((0, 0), (6, 0)))
        first = json.dumps(self.main._project["features"], sort_keys=True)
        said = self._plant_beds(self._new_beds((3, 5)), 0.0001)
        self.assertEqual([f["properties"].get("shape_id")
                          for f in said["existing_features"]],
                         [None, "new(3, 5)"])
        self.assertEqual(self._beds(), ["new(3, 5)"])
        self.assertEqual(self.checkpoints[-1][0], first)

    def test_a_plan_for_anywhere_takes_them_and_one_for_beds_does_not(self):
        for where, kept in (("beds", ["new(0, 0)"]), ("yard", [])):
            self.setUp()
            self._plant_beds(self._new_beds((0, 0)))
            self.ctl._answers = {"where": where}
            self._run(0.0001, replace=True)
            self.assertEqual(self._beds(), kept, where)

    def test_with_its_beds_gone_another_is_asked_for_again(self):
        self._plant_beds(self._new_beds((0, 0)))
        self.main._project["features"] = [
            f for f in self.main._project["features"]
            if f["properties"].get("kind") != "bed"]
        with mock.patch.object(self.ctl, "open_dialog") as asked, \
                mock.patch.object(self.ctl, "_start") as start:
            self.ctl.try_another()
        asked.assert_called_once()
        start.assert_not_called()

    def test_a_plan_of_no_plants_leaves_the_beds_on_show(self):
        class _Empty:
            def as_dict(self):
                return {"features": [], "properties": {}}
        before = json.dumps(self.main._project["features"], sort_keys=True)
        with mock.patch.object(self.ctl, "_start"):
            self.ctl._plant_beds(self._new_beds((0, 0)), {"goals": []})
        with mock.patch.object(self.gen, "QMessageBox"), \
                mock.patch.object(self.gen, "bed_preview_flow") as flow:
            self.ctl._render(_Empty())
            self.ctl._finish_ui()
        self.assertEqual(json.dumps(self.main._project["features"],
                                    sort_keys=True), before)
        flow.put_away.assert_not_called()
        flow.set_busy.assert_called_once_with(self.main, False)
        self.assertEqual(self.ctl._beds, [])

    def test_a_plan_lands_in_the_design_it_was_asked_for(self):
        """V5.29: File › New while one was made, and it was planted there."""
        self.ctl._thread = mock.Mock()
        self.ctl.forget()
        before = json.dumps(self.main._project["features"], sort_keys=True)
        self.ctl._on_finished(_Generated())
        self.assertEqual(json.dumps(self.main._project["features"],
                                    sort_keys=True), before)
        with mock.patch("src.plain_messages.tell_plan_failed") as told:
            self.ctl._thread = mock.Mock()
            self.ctl.forget()
            self.ctl._on_failed("no")
        told.assert_not_called()
        self.ctl.forget()                   # none being made: the next counts
        self.ctl._on_finished(_Generated())
        self.assertEqual(self._kinds()["generated"], 2)

    def test_an_empty_result_replaces_nothing(self):
        self._run(0.0, replace=False)
        kept = json.dumps(self.main._project["features"], sort_keys=True)

        class _Empty:
            def as_dict(self):
                return {"features": [], "properties": {}}

        self.ctl._replacing = last_plan(self.main._project["features"])[0]
        with mock.patch.object(self.gen, "QMessageBox"):
            self.ctl._render(_Empty())
        self.assertEqual(json.dumps(self.main._project["features"],
                                    sort_keys=True), kept)


class TestTheDialogSaysSo(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        try:
            from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
        except Exception as exc:  # noqa: BLE001
            raise unittest.SkipTest(f"needs PyQt6: {exc}")
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = qapp()

    def _dialog(self, last):
        from src.generate_design_dialog import GenerateDesignDialog
        return GenerateDesignDialog(has_boundary=True, has_pin=True,
                                    last_plan=last)

    def _ok_text(self, dlg):
        from PyQt6.QtWidgets import QDialogButtonBox
        box = dlg.findChild(QDialogButtonBox)
        return box.button(QDialogButtonBox.StandardButton.Ok).text()

    def test_a_first_plan_replaces_nothing(self):
        dlg = self._dialog(0)
        self.assertFalse(dlg.replace_last())
        self.assertEqual(self._ok_text(dlg), "Plan my yard")

    def test_a_second_plan_says_it_replaces_the_first(self):
        from PyQt6.QtWidgets import QLabel
        dlg = self._dialog(42)
        self.assertTrue(dlg.replace_last())
        self.assertEqual(self._ok_text(dlg), "Replace my plan")
        words = " ".join(w.text() for w in dlg.findChildren(QLabel))
        self.assertIn("Your last plan (42 plants) will be replaced", words)
        self.assertIn("Plants you placed yourself stay", words)

    def test_add_to_it_instead(self):
        dlg = self._dialog(42)
        dlg._add_check.setChecked(True)
        self.assertFalse(dlg.replace_last())
        self.assertEqual(self._ok_text(dlg), "Add to my plan")


if __name__ == "__main__":
    unittest.main()
