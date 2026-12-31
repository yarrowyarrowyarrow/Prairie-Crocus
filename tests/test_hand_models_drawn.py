"""
tests/test_hand_models_drawn.py — the plants made by hand, drawn by the real
viewer: each of them near and far, a duckweed on a yard's own pond, and four of
the far pictures beside the plants they are of.

What needs no browser is in ``tests/test_hand_models.py``. These two classes
were at its end until V4.93: together they were stopped at the twenty minutes
that a module has on GitHub's machine, on its slow days, with no test failed
(V4.88, V4.92). With 215 plants this one was at 973 of those 1,200 seconds, so it
draws every other plant, and ``tests/test_hand_models_drawn_too.py`` the rest (V4.96).
"""

import json
import os
import pathlib
import re
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import pixels_changed, slow  # noqa: E402
from tests.test_hand_models import _js, _models  # noqa: E402


@slow("draws every plant made twice in headless Chromium")
class TheRealViewer(unittest.TestCase):

    #: Which of the made plants are drawn here: one in so many, by name, from this one on.
    SHARE = (0, 2)

    @classmethod
    def ours(cls) -> list:
        """The names of the made plants drawn here."""
        first, of = cls.SHARE
        return sorted(_models())[first::of]

    @classmethod
    def setUpClass(cls):
        import model_references as mr
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        rows = {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in json.loads(
            (pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}
        from src.scene_contract import _bloom_months
        routes, shots = {}, []
        for i, key in enumerate(cls.ours()):
            row = rows[key]
            start, end = _bloom_months(row.get("bloom_period"))
            # A plant with no flowering recorded (V4.75: the duckweed) is
            # drawn when the reference page draws one: there is no middle.
            scene = mr.scene_for(row, i, mr._middle(start, end) or mr.months(row)["main"])
            url = f"/__yard/hand{i}.json"
            routes[url] = scene
            h = float(mr._subject(scene, row).get("height_m") or 0.3)
            shots.append({"name": f"{i}__near", "scene": url, "quality": 2, "sheets": False,
                          "view": {"at": [0.5, h + 0.3, 0.7], "looks_at": [0, h * 0.6, 0]}})
            shots.append({"name": f"{i}__far", "scene": url, "quality": 2,
                          "view": {"at": [6, 3, 9], "looks_at": [0, h * 0.5, 0]}})
        cls.wanted = [s["name"] for s in shots]
        # A yard's own pond, with a bed of duckweed on it and without (V4.75).
        for name in ("pond", "bare") if cls.PONDSIDE else ():
            routes[f"/__yard/{name}.json"] = cls._a_yards_pond(ry, name == "pond")
            for view, (at, _more, moments) in cls.PONDSIDE.items():
                shots += [{"name": f"{name}_{view}_{s}", "scene": f"/__yard/{name}.json", "quality": 2, "moment": s,
                           "view": {"at": at, "looks_at": [0, 0, 0]}} for s in moments]
        # A page of them at a time (V4.86). All in one took the whole of the
        # quarter of an hour a page may, on GitHub's machine, for V4.85.
        import html
        parts = [shots[k:k + cls.A_PAGE] for k in range(0, len(shots), cls.A_PAGE)]
        for k, part in enumerate(parts):
            routes[f"/__yard/shots{k}.json"] = {"width": 320, "height": 320, "keep_shots": True, "hand": True,
                                                "still": True, "once": True, "grass": False, "shots": part}
        cls.dom, cls.pictures, cls.hand = "", {}, {}
        srv = ry.Server(routes)

        def draw(k):
            # A picture needs about half a second of page time. The page is
            # given three times that and no more: where headless Chromium goes
            # on drawing frames for the whole of its budget (it does on some
            # runs and not on others, whatever the plant: V4.52's plan), every
            # second of it is thirty frames drawn in software.
            return ry.run_probe(srv.url(f"/yard_probe.html?shots=/__yard/shots{k}.json"),
                                budget_ms=30000 + 1500 * len(parts[k]))
        try:
            # Two pages at a time (V4.93): what a plant costs is its own half
            # second of being grown and photographed, whatever the picture's size.
            with ThreadPoolExecutor(2) as two:
                doms = list(two.map(draw, range(len(parts))))
            for dom in doms:
                cls.dom += dom
                cls.pictures.update(ry.images(dom, "shot"))
                said = re.search(r'<pre id="hand">(.*?)</pre>', dom, re.S)
                cls.hand.update(json.loads(html.unescape(said.group(1))) if said else {})
        finally:
            srv.stop()

    #: How many pictures a page takes.
    A_PAGE = 80

    #: Where a pond is looked at from, what share of the picture duckweed must
    #: change, and the seconds its water is held at. While the water hid what lay
    #: low on it it changed nothing from either; it is 0.0014 of the picture from
    #: the bank and 0.2 from over it. (Counted in pixels since V4.83. It was the
    #: bytes the picture grew by, and water with ripples in it has bytes of its own.
    #: From the bank its fronds are a pixel or two each and nearly as light as the
    #: water: 0.0018 until V4.84, and 0.0009 while they were lightened for a shade
    #: that what floats has not.) The ripple under a frond says whether it is told
    #: from the water, and the page had stopped them at another moment in every run:
    #: 0.00105 to 0.00127, for one scene. At these five it is 0.00119, and 0.00081
    #: with that fault put back (V5.03).
    PONDSIDE = {"bank": ([0, 1.7, 6], 0.0011, (0, 1, 2, 4, 8)), "over": ([0, 0.75, 0.75], 0.1, (0,))}

    @staticmethod
    def _a_yards_pond(ry, planted: bool) -> dict:
        """The scene of a design with a pond, as the window opens it."""
        from src import yard_upgrade
        from src.permadesign_api import Project, query_plants
        lat, lng, m = 53.55, -113.5, 1 / 111320
        yard = Project.create("Pond", boundary=[(lat + a * 6 * m, lng + b * 10 * m)
                                                for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
        yard.place_structure("pond", lat, lng)
        weed = query_plants(query="Ivy-leaved Duckweed")[0]["id"]
        for k in range(49 if planted else 0):
            yard.place_plant(weed, lat + (k // 7 - 3) * 0.16 * m, lng + (k % 7 - 3) * 0.27 * m)
        design = yard.as_dict()
        yard_upgrade.upgrade(design)
        return ry.scene(design, 5, 7, 13)

    def test_a_duckweed_is_seen_on_a_yards_pond(self):
        """V4.75: it lay under the water of every pond a yard has. Drawn still,
        a picture it is not in is the same picture as one of the pond without it."""
        for view, (_at, share, moments) in self.PONDSIDE.items():
            with self.subTest(view):
                changed = []
                for s in moments:
                    pond, bare = f"pond_{view}_{s}", f"bare_{view}_{s}"
                    self.assertEqual(self.hand[pond]["now"]["plants"], 49)
                    self.assertIsNone(self.hand[bare]["now"])
                    changed.append(pixels_changed(self.pictures[pond], self.pictures[bare]))
                self.assertGreater(sum(changed) / len(changed), share, changed)

    def test_every_picture_was_drawn(self):
        self.assertNotIn("3D viewer error", self.dom)
        for name in self.wanted:
            with self.subTest(name):
                self.assertIn(name, self.pictures)
                self.assertGreater(len(self.pictures[name]), 3000)

    def test_near_the_eye_a_plant_is_whole_and_beyond_it_is_its_cards(self):
        """V4.54: from 11 m every made plant is pictures of its whole model on
        cards and none is whole; from under a metre the plant is whole."""
        self.assertTrue(self.hand, "the probe said nothing of the made plants")
        afloat = {str(i) for i, key in enumerate(self.ours()) if "afloat: true" in _js(_models()[key])}
        for name in self.wanted:
            now = self.hand[name]["now"]
            with self.subTest(name):
                self.assertGreaterEqual(now["plants"], 1)
                # What floats is its light plant instead (V4.75): a card faces
                # the eye, and half of it would be under the water.
                self.assertEqual(now["cards"], 0 if name.split("__")[0] in afloat else now["plants"])
                if name.endswith("__far"):
                    self.assertEqual(now["whole"], 0)
                else:
                    self.assertGreaterEqual(now["whole"], 1)

    def test_every_sheet_of_pictures_holds_a_plant(self):
        """A sheet that is all clear is a plant that vanishes at a distance,
        and one that is all covered is a plant drawn as a square."""
        sheets = {}
        for said in self.hand.values():
            for sheet in said["sheets"] or []:
                sheets[sheet["key"]] = sheet
        self.assertGreaterEqual(len(sheets), len([k for k in self.ours() if "afloat: true" not in _js(_models()[k])]))
        for key, sheet in sheets.items():
            with self.subTest(key):
                self.assertGreater(sheet["cover"], 0.004)
                self.assertLess(sheet["cover"], 0.75)
                self.assertIn(sheet["side"], (128, 192, 256, 384))
        # V4.56: one canvas, one way of drawing them (soft where it keeps
        # several samples a pixel: the headless viewer's keeps four).
        self.assertEqual(len({sheet["soft"] for sheet in sheets.values()}), 1)


#: A mat, a wand, a tussock and a table of flowers: what a far picture gets
#: wrong shows on one of them.
FAR = ("Antennaria neglecta", "Chamaenerion angustifolium", "Festuca saximontana", "Achillea borealis")


@slow("draws four plants whole and as their far pictures in headless Chromium")
class TheFarPicturesBesideThePlants(unittest.TestCase):
    """V4.61: what a far picture ought to look like is the whole plant from the
    same place, so the two are drawn and compared (tools/hand_models/far.py),
    as a walker sees them, as a yard looked over shows them, and from above.
    With V4.60's pictures all four failed: the mat thinned to a line, the
    fireweed's leaves lay over its flowers, and up to half of what each showed
    was in the wrong place."""

    @classmethod
    def setUpClass(cls):
        sys.path[:0] = [os.path.join(ROOT, "tools", "hand_models")]
        import far
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        cls.got = far.measure(list(FAR), up=(9, 38, 88), around=(10, 135))
        cls.said = {sci: [far.verdict(row) for row in cls.got[sci]["rows"]] for sci in FAR if sci in cls.got}

    def test_the_viewer_complained_of_nothing(self):
        self.assertEqual(self.got["faults"], [])
        self.assertEqual(sorted(self.said), sorted(FAR))

    def test_the_air_was_still(self):
        """V4.67: the wind was held before each scene was handed over, and a
        scene brings its own. The fireweed was measured in mid sway, 0.14 to
        0.32 beside itself by the moment, and failed on a busy machine."""
        for sci in FAR:
            with self.subTest(sci):
                self.assertEqual(self.got[sci]["wind"], 0)

    def _each(self):
        for sci, rows in self.said.items():
            for up, row in zip((9, 38, 88), rows):
                yield f"{sci}, {up} degrees up", row

    def test_it_covers_what_the_plant_covers(self):
        for name, row in self._each():
            with self.subTest(name):
                self.assertGreater(row["cover"], 0.8, "the plant has thinned out")
                self.assertLess(row["cover"], 1.25, "the plant is drawn thicker than it is, or twice")

    def test_it_is_where_the_plant_is(self):
        for name, row in self._each():
            with self.subTest(name):
                self.assertLess(row["apart"], 0.25)

    def test_it_is_as_bright_and_of_the_same_colour(self):
        for name, row in self._each():
            with self.subTest(name):
                self.assertGreater(row["light"], 0.8)
                self.assertLess(row["light"], 1.2)
                self.assertLess(row["colour"], 20)
                self.assertGreater(row["contrast"], 0.5, "washed out: read over more of a pixel than it should be")


if __name__ == "__main__":
    unittest.main()
