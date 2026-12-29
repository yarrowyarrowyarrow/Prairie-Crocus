"""
tests/test_more_examples.py — a pack's other worked examples (V4.24, F337).

The owner asked for a second example, designed with the app itself on a real
lot, offered from the start screen beside the first. A pack holds it under
``examples`` (``src/region.py``), each entry an ``example`` block with its
Learn row's words; ``src/onboarding.py`` builds it, ``src/start_screen.py``
lists it after the first example and ``src/onboarding_flow.py`` opens it into
a file of its own. These tests hold that round trip:

  * the pack's format refuses an entry with no row words, a bad or repeated
    key, or a broken example inside;
  * each example has its own choice, its own row (after the first example's)
    and its own file, so opening one never overwrites the other;
  * every plant it names is in the shipped catalogue and native around the
    pack, and lands inside its outline, as the first example's must
    (``tests/test_onboarding.py``);
  * a choice from the start screen reaches ``open_example`` with its key.

Generic over the default pack's ``examples``: a pack may add more without a
change here, and the one test that needs at least one says so.
"""

import json
import os
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import temp_db  # noqa: E402

temp_db()

from src import geometry, onboarding, region  # noqa: E402
from src import start_flow, start_screen  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent


def _examples() -> tuple:
    return region.default().examples


def _keys() -> list:
    return [e["key"] for e in _examples()]


class ThePackHoldsThem(unittest.TestCase):

    def test_the_default_pack_offers_at_least_one_more(self):
        """The owner's second example ships: without one the Learn card
        quietly goes back to a single example and nothing else fails."""
        self.assertTrue(_examples(), "the default pack has no examples")

    def test_every_pack_file_validates(self):
        for folder in sorted((_ROOT / "data" / "regions").iterdir()):
            path = folder / "region.json"
            if not path.is_file():
                continue
            doc = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(region.validate(doc, folder.name), [],
                             folder.name)

    def test_each_has_a_name_of_its_own(self):
        """Its project opens under this name. ``make_example``'s default is
        the first example's old name, and V4.24 shipped the park under it
        until a run of the real window caught it."""
        sys.path.insert(0, str(_ROOT / "scripts"))
        import make_example
        names = [region.default().example["name"]] + [
            e["name"] for e in _examples()]
        self.assertEqual(len(set(names)), len(names), names)
        for entry in _examples():
            self.assertNotEqual(entry["name"], make_example.DEFAULT_NAME,
                                entry["key"])

    def test_each_entry_is_an_example_with_its_rows_words(self):
        for entry in _examples():
            for k in region.EXAMPLE_ROW:
                self.assertTrue(str(entry.get(k) or "").strip(), (k, entry))
            body = {k: v for k, v in entry.items()
                    if k not in region.EXAMPLE_ROW}
            self.assertEqual(region.example_errors(body), [], entry["key"])


class TheFormatIsChecked(unittest.TestCase):

    def _entry(self, **change):
        entry = {**region.default().example, "key": "a_park",
                 "title": "Look at an example park", "line": "A park",
                 "tooltip": "A park. Opens as a copy you can change."}
        entry.update(change)
        return entry

    def test_a_good_entry_passes(self):
        self.assertEqual(region.examples_errors([self._entry()]), [])

    def test_it_must_be_a_list(self):
        self.assertEqual(region.examples_errors({"a": 1}),
                         ["examples must be a list"])

    def test_an_entry_needs_its_rows_words(self):
        entry = self._entry()
        del entry["tooltip"]
        errs = region.examples_errors([entry, self._entry(key="b", line="")])
        self.assertTrue(any("examples[0] is missing tooltip" in e
                            for e in errs), errs)
        self.assertTrue(any("examples[1] is missing line" in e
                            for e in errs), errs)

    def test_a_key_is_small_letters_and_used_once(self):
        errs = region.examples_errors([self._entry(key="Park-2")])
        self.assertTrue(any("must be [a-z_]+" in e for e in errs), errs)
        errs = region.examples_errors([self._entry(), self._entry()])
        self.assertTrue(any("examples[1].key" in e for e in errs), errs)

    def test_the_example_inside_is_checked_too(self):
        entry = self._entry()
        del entry["centre"]
        errs = region.examples_errors([entry])
        self.assertTrue(any(e.startswith("examples[0]: ") for e in errs),
                        errs)

    def test_a_pack_with_bad_examples_does_not_validate(self):
        key = region.default().key
        doc = json.loads((_ROOT / "data" / "regions" / key
                          / "region.json").read_text(encoding="utf-8"))
        doc["examples"] = "a park"
        self.assertIn("examples must be a list", region.validate(doc, key))


class EachHasItsOwnDoor(unittest.TestCase):

    def test_example_for_finds_each_by_key(self):
        self.assertEqual(onboarding.example_for(None),
                         region.default().example)
        for entry in _examples():
            self.assertEqual(onboarding.example_for(entry["key"]), entry)
        with self.assertRaises(KeyError):
            onboarding.example_for("no_such_example")

    def test_each_opens_into_a_file_of_its_own(self):
        names = [onboarding.example_filename()] + [
            onboarding.example_filename(k) for k in _keys()]
        self.assertEqual(len(set(names)), len(names), names)
        self.assertEqual(onboarding.example_filename(),
                         "example-front-yard-conversion.perma.geojson",
                         "the first example keeps its file")
        for name in names:
            self.assertTrue(name.endswith(".perma.geojson"), name)

    def test_its_choice_carries_its_key_to_the_dispatch(self):
        for key in _keys():
            self.assertEqual(
                start_flow.split_choice(start_screen.example_choice(key)),
                (start_screen.EXAMPLE, key))
        self.assertEqual(start_flow.split_choice(start_screen.EXAMPLE),
                         (start_screen.EXAMPLE, ""))

    def test_the_rows_follow_the_first_example_in_the_packs_order(self):
        rows = start_screen.learn_rows()
        keys = [r[0] for r in rows]
        self.assertEqual(keys[0], start_screen.EXAMPLE)
        n = len(_keys())
        self.assertEqual(keys[1:1 + n],
                         [start_screen.example_choice(k) for k in _keys()])
        for row, entry in zip(rows[1:1 + n], _examples()):
            self.assertEqual(row[1:], (entry["title"], entry["line"],
                                       entry["tooltip"]))

    def test_an_unreadable_pack_leaves_the_card_as_it_was(self):
        with mock.patch.object(region, "default",
                               side_effect=RuntimeError("no pack")):
            self.assertEqual(start_screen._more_examples(), ())

    def test_the_dispatch_opens_the_example_the_row_names(self):
        from src import onboarding_flow
        main = SimpleNamespace()
        for choice, key in ([(start_screen.EXAMPLE, None)]
                            + [(start_screen.example_choice(k), k)
                               for k in _keys()]):
            with mock.patch.object(onboarding_flow, "open_example") as op, \
                    mock.patch.object(onboarding_flow, "refresh"):
                onboarding_flow._dispatch(main, choice)
            op.assert_called_once_with(main, key)

    def test_each_opens_where_it_says(self):
        """An example made from a real lot opens on that lot whatever the
        person's pin; one that is not follows a pin inside the pack."""
        from src import onboarding_flow
        inside = tuple(region.default().centre)
        main = SimpleNamespace(site_panel=SimpleNamespace(
            current_coords=lambda: inside))
        for entry in _examples():
            want = (None, None) if entry.get("own_place") else inside
            self.assertEqual(
                onboarding_flow.example_position(main, entry), want,
                entry["key"])
        with mock.patch.object(onboarding, "EXAMPLE_OWN_PLACE", False):
            self.assertEqual(onboarding_flow.example_position(main), inside,
                             "the first example still reads its own flag")


class EachIsARealDesign(unittest.TestCase):
    """Built against this run's seeded catalogue, as the app builds it."""

    @classmethod
    def setUpClass(cls):
        from src.db.plants import init_db
        init_db()
        cls.built = {e["key"]: onboarding.build_example_project(example=e)
                     for e in _examples()}

    def test_every_name_it_plants_is_in_the_catalogue(self):
        for key, (_project, missing) in self.built.items():
            self.assertEqual(missing, [], f"{key}: not in the catalogue")

    def test_every_species_it_can_place_is_native_around_the_pack(self):
        from src import native_here
        rows = json.loads((_ROOT / "data" / "plants_master.json").read_text(
            encoding="utf-8"))
        sci = {r["common_name"]: r["scientific_name"] for r in rows}
        native = native_here.native_names()
        for entry in _examples():
            off = sorted({n for names, _ in entry["planting"] for n in names
                          if sci.get(n) not in native})
            self.assertEqual(off, [], f"{entry['key']}: not native here")

    def test_plants_and_structures_land_inside_the_outline(self):
        """Its own plants and things stand inside the lot. Trees the scan
        found just outside it (the setting a design is made in) may stand
        outside, as they do in a person's own design."""
        for key, (project, _missing) in self.built.items():
            ring = next(f for f in project["features"]
                        if f["properties"]["element_type"]
                        == "property_boundary")["geometry"]["coordinates"][0]
            for f in project["features"]:
                kind = f["properties"]["element_type"]
                if kind not in ("plant", "structure"):
                    continue
                lng, lat = f["geometry"]["coordinates"][:2]
                self.assertTrue(geometry.point_in_ring(lat, lng, ring),
                                (key, kind, f["properties"].get("label")))

    def test_a_bench_looks_at_something(self):
        """The owner, of the park, V4.94: *"there are some benches facing the
        wrong direction"*. Four had their backs to the path that people come
        along, one stood across a path and one half on another. A bench stands
        off the paths, looks over the path beside it or at the fire, and
        nothing grows under it. One that stands on a terrace, as under a
        pergola (V5.21), looks across it. Its front is to its bearing's right,
        on the map (html/map/05b-yard.js) and in 3D
        (html/scene3d/02e-furniture.js)."""
        import math
        from shapely.geometry import LineString, Point, Polygon
        from shapely.ops import nearest_points, unary_union
        from src import yard_kinds
        from src.projection import Projector
        for key, (project, _missing) in self.built.items():
            site = project["properties"]["site_config"]
            proj = Projector(site["latitude"], site["longitude"])
            ground = {}
            for f in project["features"]:
                kind = yard_kinds.kind_of(f)
                ring = kind and yard_kinds.footprint_ring(f)
                if ring:
                    ground.setdefault(kind.key, []).append(
                        (f, Polygon([proj.to_xy(la, ln) for ln, la in ring]).buffer(0)))
            paths = unary_union([g for _f, g in ground.get("path", [])])
            fires = [g.centroid for _f, g in ground.get("fire_pit", [])]
            floors = [g for _f, g in ground.get("patio", [])
                      if not any(g.contains(fire) for fire in fires)]
            plants = [Point(*proj.to_xy(*f["geometry"]["coordinates"][1::-1]))
                      for f in project["features"]
                      if f["properties"]["element_type"] == "plant"]
            for f, seat in ground.get("bench", []):
                at = seat.centroid
                with self.subTest(key, bench=f["geometry"]["coordinates"]):
                    self.assertLess(seat.intersection(paths).area, 0.02,
                                    "it stands on a path")
                    self.assertFalse([p for p in plants if seat.contains(p)],
                                     "a plant grows under it")
                    front = float(f["properties"].get("bearing_deg") or 0) + 90
                    ahead = LineString([at, (at.x + 1.5 * math.sin(math.radians(front)),
                                             at.y + 1.5 * math.cos(math.radians(front)))])
                    if any(g.contains(seat) for g in floors):
                        self.assertTrue(any(g.contains(ahead) for g in floors),
                                        "its back is to the terrace it stands on")
                        continue
                    beside = paths.distance(seat) <= 0.5
                    sights = ([nearest_points(paths, at)[0]] if beside else []) + fires
                    off = [abs((front - math.degrees(math.atan2(p.x - at.x, p.y - at.y)) + 180) % 360 - 180)
                           for p in sights]
                    self.assertTrue(off, "nothing for it to look at")
                    self.assertLess(min(off), 10, "it looks away")

    def test_it_completes_every_getting_started_step(self):
        for key, (project, _missing) in self.built.items():
            self.assertTrue(onboarding.first_step(project)["complete"], key)

    def test_placed_plants_go_through_the_store(self):
        from src.project_store import ProjectStore
        for key, (project, _missing) in self.built.items():
            store = ProjectStore(project)
            self.assertEqual(store.check_consistency(), [], key)
            self.assertEqual(len(store.placed_plants),
                             len(onboarding.example_for(key)["planting"]),
                             key)

    def test_it_carries_its_own_name_notes_and_street(self):
        for entry in _examples():
            project, _ = self.built[entry["key"]]
            props = project["properties"]
            self.assertEqual(props.get("project_name"), entry["name"])
            self.assertEqual(props["notes"], onboarding.example_notes(entry))
            # Required, not checked only when present: without it Plan My
            # Yard's front-yard band falls back to a guess (south). The park
            # once shipped without one: Project.create dropped the key until
            # V4.38 (src/design_api.py, F339), and make_example copies what
            # the design holds.
            self.assertIn(entry.get("street_side"), region.STREET_SIDES,
                          f"{entry['key']} says no side for its street")
            self.assertEqual(props["site_config"]["street_side"],
                             entry["street_side"])


if __name__ == "__main__":
    unittest.main()
