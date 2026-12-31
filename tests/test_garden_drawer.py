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
* Its twelve bars, and a card's months, are buttons where a window listens
  for a month (V4.08, F322): a click asks for the month, the drawer waits for
  it dimmed (and gives up after four seconds), a card's month opens the drawer
  on it with a line about the card's plant or animal and a way back, and the
  arrow keys stay in a row of months. Where none listens, plain cells.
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
    # The design's own window sends the would-lists since V4.09 (F335).
    dossier = walk_cards.build(scene, plant_would=True)
    garden = garden_list.build(scene, records=records)
    # June, as the window would push it when a month asks for it (V4.08).
    june = build_scene(project, year=5, when=datetime(2025, 6, 15, 13, 0))
    return json.dumps({
        "scene": scene, "wildlife": wildlife_for_scene(scene),
        "support": support_by_taxon(pids),
        "dossier": dossier,
        "garden": garden,
        "creature": {"name": creature["name"],
                     "plant_ids": sorted({int(p) for p in
                                          creatures.plant_ids_for(creature)})},
        "june": {"garden": garden_list.build(june, records=records),
                 "wildlife": wildlife_for_scene(june), "scene": june},
        "month_subject": _month_subject(dossier, garden),
        "would": _would_subject(project, dossier, records),
    }).encode("utf-8")


def _would_subject(project, dossier, records) -> dict:
    """V4.09 (F335): an animal with a flying row whose month, in its own
    season, nothing here feeds it, and natives named that would; with the
    drawer's block for that month."""
    from src import garden_list
    from src.scene_contract import build_scene
    names = dossier.get("would_names") or {}
    for name, e in sorted(dossier["fauna"].items()):
        rows = [r for r in e.get("year") or () if r["row"] == "flying"]
        for m in e.get("gaps") or ():
            ids = [i for i in (e.get("would") or {}).get(str(m), ())
                   if str(i) in names]
            if rows and m in rows[0]["months"] and ids:
                scene = build_scene(project, year=5,
                                    when=datetime(2025, m, 15, 13, 0))
                return {"name": name, "month": m, "ids": ids,
                        "names": [names[str(i)] for i in ids],
                        "garden": garden_list.build(scene, records=records)}
    raise AssertionError("no animal in the example has a month to plant for")


def _month_subject(dossier, garden) -> str:
    """An animal whose card has a row of flying months, June and July in it,
    recorded eating these plants in July, so the drawer has it to mark."""
    recorded = {r["name"] for r in garden["recorded"]}
    return next(name for name, e in sorted(dossier["fauna"].items())
                if name in recorded
                for row in e.get("year") or ()
                if row["row"] == "flying" and {6, 7} <= set(row["months"]))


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
            [_find_chromium(), "--headless", "--no-sandbox", "--disk-cache-size=1",
             "--disable-gpu-sandbox", "--enable-unsafe-swiftshader",
             "--use-angle=swiftshader", "--virtual-time-budget=45000",
             "--dump-dom", url],
            # (240 s until V4.86. GitHub's machine took longer over it for
            # V4.85, and what runs out of time here is a skip, one over the limit.)
            capture_output=True, text=True, timeout=600, encoding="utf-8")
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

    def test_the_insects_can_be_switched_off_and_on(self):
        """V5.22 (F535). *"Include a toggle in the 3d preview to turn insects
        on/off"*: they leave the picture and its list, the birds stay, another
        month stays without them, and they come back as they were."""
        i = self.r["insects"]
        rest = [k for k in i["on"]["kinds"] if k in ("bird", "mammal")]
        self.assertGreater(len(i["on"]["kinds"]), len(rest) + 5,
                           "the worked example draws insects in July")
        self.assertEqual(i["off"]["kinds"], rest)
        self.assertEqual(i["off"]["say"]["none"],
                         ["Insects are switched off: ⚙, then Insects."])
        self.assertEqual(i["off"]["say"]["rows"], len(rest))
        self.assertEqual(i["off"]["say"]["head"],
                         f"In the picture now · {len(rest)}")
        self.assertEqual(len(i["june"]["kinds"]), i["june"]["birds"],
                         "another month came with its insects")
        self.assertEqual(i["back"], i["on"])

    def test_an_animals_photograph_fits_its_row(self):
        """V5.22. The drawer never said how large one is, so a downloaded
        photograph came in at its own size and pushed the list sideways."""
        self.assertEqual(self.r["insects"]["photo"], [[34, 34], [34, 34]])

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

    # ── a month you can open (V4.08, F322) ──────────────────────────────────

    def test_the_bars_are_buttons_named_for_their_months(self):
        m = self.r["months"]
        self.assertEqual(m["bars"], 12)
        self.assertTrue(m["bar_labels"][5].startswith("June: "), m["bar_labels"][5])
        self.assertEqual(m["bar_current"], [7])
        self.assertEqual(m["bar_stops"], [7], "one stop for Tab: the month shown")

    def test_a_bar_asks_for_its_month_and_the_drawer_waits_for_it(self):
        """No old list under a new month's name: from the click until the
        window's push the month asked for is named and ringed, and the lists
        below are dimmed and marked busy, the animals' count with them."""
        m = self.r["months"]
        self.assertEqual(m["asked"], [6])
        self.assertEqual(m["wait_head"], "In this garden · June")
        self.assertEqual(m["wait_ring"], [6])
        self.assertTrue(m["wait_busy"])
        self.assertEqual(m["wait_tab"], "Animals")
        self.assertEqual(m["wait_focus"], "6", "the focus stays on the month")
        june = self.data["june"]["garden"]
        self.assertEqual(m["came_head"], "In this garden · June")
        self.assertFalse(m["came_busy"])
        self.assertEqual(m["came_rows"], [x["name"] for x in june["flowering"]])
        self.assertEqual(m["came_focus"], "6", "a push keeps the focus where it was")

    def test_the_arrow_keys_move_along_the_bars_and_ask_for_nothing(self):
        m = self.r["months"]
        self.assertEqual(m["bar_key"], "7")
        self.assertEqual(m["bar_key_asked"], 1)

    def test_a_month_that_never_comes_is_given_up(self):
        m = self.r["months"]
        self.assertEqual(m["wanted"], 5)
        self.assertEqual(m["gave_up_head"], "In this garden · June")
        self.assertFalse(m["gave_up_busy"])

    def test_a_card_s_months_are_buttons_named_for_what_they_say(self):
        m, name = self.r["months"], self.data["month_subject"]
        year = self.data["dossier"]["fauna"][name]["year"]
        self.assertEqual(m["card_buttons"], 12 * len(year))
        self.assertEqual(m["card_words"], [r["words"] for r in year])
        months = ("January", "February", "March", "April", "May", "June", "July",
                  "August", "September", "October", "November", "December")
        flying = set(year[0]["months"])
        self.assertEqual(m["card_labels"][:12], [
            f"{months[i]}: {'flying' if i + 1 in flying else 'not flying'}"
            + (", shown now" if i + 1 == 7 else "") for i in range(12)])
        self.assertEqual(m["card_stops"], [7] * len(year),
                         "one stop for Tab in each row: the month on screen")

    def test_a_card_s_arrow_keys_stay_in_its_row(self):
        """The walker and the flight read the arrows on the window: a month
        with the focus is not a step."""
        m = self.r["months"]
        self.assertEqual((m["key_right"], m["key_end"], m["key_past_end"],
                          m["key_home"]), ("8", "12", "12", "1"))
        self.assertEqual(m["key_heard"], 0)
        self.assertEqual(m["key_stops"], 1)

    def test_a_card_s_month_opens_the_drawer_on_it_with_a_way_back(self):
        m, name = self.r["months"], self.data["month_subject"]
        self.assertFalse(m["cf_card_shown"])
        self.assertTrue(m["cf_open"])
        self.assertEqual(m["cf_tab"], "animals", "a flying month opens the animals")
        self.assertEqual(m["cf_back"], f"← back to {name}")
        self.assertEqual(m["cf_asked"], 7)
        self.assertTrue(m["cf_busy"])
        self.assertEqual(m["cf_line_waiting"], "", "nothing said of a month on its way")
        self.assertEqual(m["cf_focus"], "7", "the focus goes to the month")
        self.assertEqual(m["cf_back_card"], name)
        self.assertTrue(m["cf_drawer_under_card"])

    def test_the_drawer_says_where_the_card_s_animal_is(self):
        """At the head of its tab, the card's animal in the month: its season
        by the card's row, what it is recorded eating here, and whether the
        picture draws it; marked wherever the lists name it."""
        m, name, g = self.r["months"], self.data["month_subject"], self.g
        drawn = name in {c.get("name") for c in self.data["wildlife"]}
        rec = next((r for r in g["recorded"] if r["name"] == name), None)
        want = (f"{name} flies in July" + (f": {rec['what']}" if rec else "")
                + (" · in the picture now" if drawn
                   else " · not drawn in the picture now"))
        self.assertEqual(m["cf_line"], want)
        self.assertIsNotNone(rec, "the subject is chosen recorded in July")
        self.assertEqual(m["cf_marked"], [name] * (int(drawn) + 1))

    def test_a_plant_s_month_in_flower_needs_no_wait(self):
        m, first = self.r["months"], self.g["flowering"][0]
        pid = first["plant_id"]
        self.assertEqual(m["pf_asked"], 7)
        self.assertFalse(m["pf_busy"], "the month shown: nothing to wait for")
        self.assertEqual(m["pf_tab"], "plants")
        # Its rows are marked in each list that names it: in flower, and in
        # fruit if it is that too.
        in_fruit = any(x["plant_id"] == pid for x in self.g["fruit"])
        held = next((r.get("held", []) for r in
                     self.data["dossier"]["plants"][str(pid)]["year"]
                     if r["row"] == "fruit"), [])
        fruit = ("" if not in_fruit else " · fruit held on the plant" if 7 in held
                 else " · in fruit")
        self.assertEqual(m["pf_line"], f"{first['name']}: in flower in July{fruit}")
        self.assertEqual(m["pf_marked"], [pid] * (1 + in_fruit))
        self.assertEqual(m["pf_current"], 1 + in_fruit)

    def test_with_no_window_listening_the_months_are_plain_cells(self):
        m, name = self.r["months"], self.data["month_subject"]
        rows = len(self.data["dossier"]["fauna"][name]["year"])
        self.assertEqual((m["ref_buttons"], m["ref_cells"]), (0, 12 * rows))
        self.assertTrue(m["ref_hidden"])

    def test_beside_the_map_it_is_a_sheet_over_the_top_half(self):
        r = self.r
        w, h = r["sheet_vp"]
        self.assertEqual((w, h), (446, 531))
        sheet = r["sheet"]
        self.assertLessEqual(sheet["left"], 12.5)
        self.assertGreaterEqual(sheet["right"], w - 12.5)
        self.assertLessEqual(sheet["bottom"], h / 2 + 1)
        self.assertEqual(sorted(r["sheet_hides"]), ["bee-hint", "hud"])

    # ── V4.09 ────────────────────────────────────────────────────────────

    def test_a_month_with_nothing_here_offers_natives_to_plant(self):
        """F335: from the card's month, the drawer says nothing here feeds
        it then, names the natives that would, each with a Plant one of
        24 px or more, and a click asks the window for that plant."""
        p, w = self.r["plant_one"], self.data["would"]
        self.assertTrue(p["card_month"])
        self.assertEqual(p["asked"], w["month"])
        self.assertEqual(p["waiting"], 0, "nothing named of a month on its way")
        self.assertIn(f"{w['name']} flies in ", p["line"])
        self.assertIn(": nothing here feeds it then", p["line"])
        self.assertEqual(p["names"], w["names"])
        self.assertEqual(p["buttons"], w["ids"])
        for width, height in p["sizes"]:
            self.assertGreaterEqual(min(width, height), 24)
        self.assertEqual(p["chosen"], w["ids"][:1])
        self.assertEqual(p["after"], ["On the trowel: click the ground", True])

    def test_the_threads_labels_do_not_overlap(self):
        """F314: on the plant with the most creatures, every thread's label
        measured on screen, and no two of those shown overlap; one shown at
        the least."""
        t = self.r["threads"]
        self.assertGreaterEqual(t["labels"], 2)
        self.assertEqual(t["measured"], t["labels"])
        self.assertGreaterEqual(t["shown"], 1)
        self.assertEqual(t["overlapping_after"], 0)
        self.assertGreaterEqual(t["least_px"], 17.99,
                                "18 px of box: 12 px of text, or more")
        print(f"\n  threads on plant {t['pid']}: {t['labels']} labels, "
              f"{t['overlapping_before']} overlapping pairs before, "
              f"{t['shown']} shown")

    def test_the_card_stays_where_it_was_read(self):
        """V4.23: the window sends the cards only when what they say changes,
        so June's scene and creatures mark June on the open card themselves;
        and the card is drawn again where it was scrolled, with the fold it
        had open. Every push drew it afresh at its top, its folds shut."""
        c = self.r["redraw"]
        self.assertGreater(c["folds"], 0)
        self.assertGreater(c["scrolled"], 0, "the card never scrolled")
        self.assertEqual(c["now_before"], [7])
        self.assertEqual(c["now_june"], [6])
        self.assertTrue(c["open_june"])
        self.assertEqual(c["scroll_june"], c["scrolled"])
        self.assertTrue(c["fold_june"])
        self.assertEqual(c["scroll_cards"], c["scrolled"])
        self.assertTrue(c["fold_cards"])
        self.assertEqual(c["now_july"], [7])

    def test_the_card_marks_the_year_on_screen(self):
        """V4.45 (F383): the cards no longer come with each year, so the
        viewer marks the year's row of a card's size over time from the
        scene, and a year moved under an open card draws it again where it
        was read. Year 2 is no row of the four (1, 5, 15, 25): none marked."""
        from src.scene_dossier import TIMELINE_YEARS
        c = self.r["redraw"]
        self.assertEqual(c["grow_rows"], len(TIMELINE_YEARS))
        self.assertEqual(c["grown_before"], [5])
        self.assertEqual(c["grown_15"], [15])
        self.assertTrue(c["open_15"])
        self.assertTrue(c["scroll_15"])
        self.assertTrue(c["fold_15"])
        self.assertEqual(c["grown_2"], [])
        self.assertEqual(c["grown_back"], [5])


if __name__ == "__main__":
    unittest.main()
