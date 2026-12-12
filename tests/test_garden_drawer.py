"""
tests/test_garden_drawer.py — *In this garden* in the real viewer (V4.06,
F321; planned in docs/plans/V4.05-the-list-and-the-month.md).

``html/garden_probe.html`` pushes the worked example's July into the viewer
in headless Chromium, built by the functions the 3D window calls, opens the
drawer as the 🌼 button does and works it as a person would; this reads back
what it found. What the drawer *says* is ``tests/test_garden_list.py``'s; the
window's side (the button, the bridge) is ``tests/test_scene3d_window.py``'s.

* Its rows are the month's plants in flower, under the year's twelve bars.
* Hovering a row lights that kind's plants, every one standing and no other
  (YD16's "only those"), and leaving it puts them out.
* A click opens the card in the drawer's place, its back link returns.
* The animals are the picture's, each once (YD18); hovering one rings it.
* A creature's card lights all its plants here and puts them out again, and
  the Fly door's ✨ *Show its plants* opens that card with that light on
  (YD17), the one light, in the card's count.
* × closes it and tells the window, whose button follows.
* Beside the map it is a sheet over the top half of the picture.
"""

import json
import os
import re
import subprocess
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import slow, temp_db  # noqa: E402
_TMP = temp_db("garden_drawer.db")

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: The worked example's site (*Help › Open the Example Design*).
_EXAMPLE_SITE = (53.4874917, -113.5426451)


def _garden_probe_data() -> bytes:
    """What the 3D window pushes for the worked example in July of its fifth
    summer (``Scene3DWindow._push_scene``), and the creature the Fly door's
    ✨ would light (``scene3d_garden_flow.show_its_plants``)."""
    from src import garden_list, walk_cards
    from src import scene3d_creatures as creatures
    from src.onboarding import build_example_project
    from src.scene_contract import build_scene, standing_plants
    from src.scene_wildlife import support_by_taxon, wildlife_for_scene
    from src.what_it_feeds import yard_records
    project = build_example_project()[0]
    scene = build_scene(project, year=5, when=datetime(2025, 7, 15, 13, 0))
    pids = [p["plant_id"] for p in standing_plants(scene) if p.get("plant_id")]
    origin = scene.get("origin") or {}
    records = yard_records(origin.get("lat"), origin.get("lng"))
    rows = creatures.rows()
    first = creatures.default_row(rows, sorted(set(pids)), records=records)
    creature = rows[first][1]
    return json.dumps({
        "scene": scene, "wildlife": wildlife_for_scene(scene),
        "support": support_by_taxon(pids),
        "dossier": walk_cards.build(scene),
        "garden": garden_list.build(scene, records=records),
        "creature": {"name": creature["name"],
                     "plant_ids": sorted({int(p) for p in
                                          creatures.plant_ids_for(creature)})},
    }).encode("utf-8")


def _run_garden_probe():
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    import threading
    from tests.test_scene3d_render import _find_chromium, fail_on_viewer_errors

    payload = _garden_probe_data()

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):                                   # noqa: N802
            if self.path.split("?")[0] == "/garden_probe_data.json":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return
            super().do_GET()

        def log_message(self, *args):
            pass

    try:
        httpd = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Handler, directory=os.path.join(_ROOT, "html")))
    except OSError as exc:
        raise unittest.SkipTest(f"cannot bind a local port: {exc}")
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{httpd.server_address[1]}/garden_probe.html"
        proc = subprocess.run(
            [_find_chromium(), "--headless", "--no-sandbox",
             "--disable-gpu-sandbox", "--enable-unsafe-swiftshader",
             "--use-angle=swiftshader", "--virtual-time-budget=45000",
             "--dump-dom", url],
            capture_output=True, text=True, timeout=240, encoding="utf-8")
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise unittest.SkipTest(f"Chromium would not run headlessly: {exc}")
    finally:
        httpd.shutdown()
        httpd.server_close()
    fail_on_viewer_errors(proc.stdout)
    import html as _html
    fail = re.search(r"GARDEN_FAIL (\{.*?\})</title>", proc.stdout, re.S)
    if fail:
        raise AssertionError("the garden probe threw: "
                             + _html.unescape(fail.group(1)))
    match = re.search(r"GARDEN (\{.*?\})</title>", proc.stdout, re.S)
    if not match:
        raise unittest.SkipTest(
            "the probe never reported — no WebGL in this environment "
            f"(chromium exit {proc.returncode})")
    return json.loads(_html.unescape(match.group(1))), json.loads(payload)


def _chromium():
    try:
        from tests.test_scene3d_render import _find_chromium
        return _find_chromium()
    except Exception:                                      # noqa: BLE001
        return None


@slow("the garden's probe renders the example for 45 s of page time in "
      "software WebGL")
@unittest.skipIf(_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class TheDrawerInTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.r, cls.data = _run_garden_probe()
        cls.g = cls.data["garden"]

    def test_it_opens_on_the_month_and_its_flowers(self):
        r, g = self.r, self.g
        self.assertTrue(r["open"])
        self.assertEqual(r["head"], "In this garden · July")
        self.assertEqual((r["bars"], r["now"]), (12, 7))
        self.assertEqual(r["rows"], [x["name"] for x in g["flowering"]])
        self.assertEqual(r["tabs"][0], f"Plants · {g['kinds']} kinds")
        self.assertIn("later", [f.split(":")[0] for f in r["folds"]])
        self.assertNotIn("later:open", r["folds"], "folded until opened")

    def test_hover_lights_that_kind_and_no_other(self):
        self.assertTrue(self.r["hover"])
        counts = {x["plant_id"]: x["count"] for x in self.g["flowering"]}
        for row in self.r["hover"]:
            with self.subTest(plant_id=row["pid"]):
                self.assertEqual(row["lit"], row["standing"])
                self.assertEqual(row["lit"], counts[row["pid"]])
                self.assertEqual(row["out"], 0, "leaving the row puts it out")

    def test_a_click_opens_the_card_and_back_returns(self):
        r, g = self.r, self.g
        self.assertTrue(r["card_open"])
        self.assertEqual(r["card_name"], g["flowering"][0]["name"])
        self.assertTrue(r["drawer_under_card"])
        self.assertEqual(r["lit_with_card"], g["flowering"][0]["count"],
                         "its plants stay lit while its card is open")
        self.assertEqual(r["back"], "← back to In this garden")
        self.assertTrue(r["back_to_drawer"])
        self.assertEqual(r["lit_after_back"], 0)

    def test_the_animals_are_the_picture_s_each_once(self):
        r = self.r
        self.assertEqual(len(r["animal_rows"]), len(set(r["animal_rows"])))
        self.assertEqual(len(r["animal_rows"]), r["drawn"])
        self.assertEqual(r["recorded_rows"], len(self.g["recorded"]))
        self.assertTrue(r.get("ringed"), "hovering an animal rings it")
        self.assertTrue(r["unringed"])

    def test_a_creature_s_card_lights_its_plants(self):
        r = self.r
        self.assertTrue(r["fauna_card"])
        self.assertRegex(r["light_words"],
                         r"^🌼 Light its plants here · \d+ kinds?, \d+ plants?$")
        self.assertEqual(r["light_pressed"], "true")
        self.assertGreater(r["light_lit"], 0)
        self.assertEqual(r["light_lit"], r["light_want"])
        self.assertEqual(r["light_off"], 0)

    def test_show_its_plants_opens_the_card_lit(self):
        """✨ presses the card's own light: what is lit is the card's count,
        the button says it is on, and pressing it puts them out (it lit the
        Fly door's list at first, 74 plants beside the card's 73, and left
        the card's button saying off)."""
        r = self.r
        self.assertEqual(r["show_card"], self.data["creature"]["name"])
        self.assertEqual(r["show_pressed"], "true")
        self.assertGreater(r["show_lit"], 0)
        self.assertEqual(r["show_lit"], r["show_want"])
        self.assertTrue(r["show_words"].endswith(f"{r['show_lit']} plants"),
                        r["show_words"])
        self.assertEqual(r["show_pressed_again"], 0)
        self.assertEqual(r["show_off"], 0, "closing the card puts them out")

    def test_the_cross_closes_it_and_tells_the_window(self):
        self.assertTrue(self.r["closed"])
        self.assertIs(self.r["told"], False)

    def test_beside_the_map_it_is_a_sheet_over_the_top_half(self):
        r = self.r
        w, h = r["sheet_vp"]
        self.assertEqual((w, h), (446, 531))
        sheet = r["sheet"]
        self.assertLessEqual(sheet["left"], 12.5)
        self.assertGreaterEqual(sheet["right"], w - 12.5)
        self.assertLessEqual(sheet["bottom"], h / 2 + 1)
        self.assertEqual(sorted(r["sheet_hides"]), ["bee-hint", "hud"])


if __name__ == "__main__":
    unittest.main()
