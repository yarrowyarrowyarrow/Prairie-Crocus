"""What the 3D window sends its page is fetched by the page (V4.88, F397;
docs/plans/V4.88-a-month-beside-the-one-that-stands.md).

The owner, 24 December 2026: "the sliders are not smooth whatsoever". Every step
of a slider handed the page four megabytes of text as a script, and the window's
handle and the picture both stood still while it went from one to the other. Now
it lies where the app's own server holds it, and the page fetches it and reads it
a few ms at a time. Held here:

  * it is the same scene, to the letter, and so are the plants' cards;
  * it is written and read in short pieces;
  * the newest that was asked for is the one that is shown, in the light and with
    the animals that were said meanwhile;
  * what has been read is not fetched again while the design is what it was;
  * one that cannot be fetched is said, and is sent whole.

The window's side: ``tests/test_scene3d_make.py``. The server's:
``tests/test_web_assets.py``.
"""

from __future__ import annotations

import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import scene_text  # noqa: E402
from tests._support import slow  # noqa: E402
from tests.test_quick_scene import _BUILT, _PAGE, live_yard  # noqa: E402


class WrittenInLines(unittest.TestCase):

    def test_it_reads_back_as_it_was(self):
        n = scene_text.PIECE
        for value, long in (({}, ("plants",)), ({"plants": []}, ("plants",)), ({"plants": None, "x": 1}, ("plants",)),
                            ({"a": "é\u2028\"\\</script>\n", "plants": [{"id": i, "at": [i, 0.1]} for i in range(2 * n + 7)], "z": [1.0, None, True]}, ("plants",)),
                            ({"plants": {str(i): {"name": i} for i in range(n + 1)}, "fauna": {"Bee": {}}, "would": {}}, ("plants", "fauna"))):
            data = scene_text.lines(value, *long)
            self.assertEqual(json.dumps(scene_text.read(data)), json.dumps(value), "the order of its members too")
        self.assertEqual(scene_text.scene({"plants": [1]}), b'{"plants":[]}\n{"plants":[1]}')
        with self.assertRaises(ValueError):
            scene_text.lines({"x": [1.0, float("nan")]})

    def test_two_that_say_the_same(self):
        """Every member counts, long or short, but those that are named."""
        many = [{"id": i} for i in range(2 * scene_text.PIECE + 3)]
        value = {"month": 7, "sun": {"azimuth": 180.0}, "plants": many, "terrain": {"heights": [[0.5]]}}

        def says(**but):
            return scene_text.says(scene_text.scene(dict(value, **but)), "sun", "is_night")
        self.assertEqual(says(), says(sun=None, is_night=True))
        for but in ({"month": 8}, {"terrain": {"heights": [[0.25]]}}, {"plants": many[:-1]},
                    {"plants": many[:-1] + [{"id": -1}]}, {"plants": [{"id": -1}] + many[1:]}, {"more": 1}):
            with self.subTest(but=list(but)):
                self.assertNotEqual(says(**but), says())
        self.assertEqual(says(plants=[]), says(plants=[]), "one line of it")

    def test_a_line_is_a_piece(self):
        n = scene_text.PIECE
        data = scene_text.cards({"plants": {str(i): i for i in range(3 * n)}, "fauna": {"a": 1}})
        first, *more = map(json.loads, data.split(b"\n"))
        self.assertEqual(first, {"plants": {}, "fauna": {}})
        self.assertEqual([len(m[k]) for m in more for k in m], [n, n, n, 1])


#: The page of the app, told where its scenes lie.
_NAMED = _BUILT + """
const out = {}, told = { shown: 0, foreseen: 0, missed: 0 };
_bridge = { sceneShown: () => told.shown++, sceneForeseen: () => told.foreseen++, sceneMissed: () => told.missed++ };
const said = [], warn = console.warn; console.warn = (...a) => { said.push(a.join(' ').slice(0, 300)); };
const asked = [], fetched = window.fetch;                // every address, in order
window.fetch = function (at) { if (String(at).startsWith('/__text/')) asked.push(String(at).slice(8)); return fetched.apply(this, arguments); };
const all = {}; for (const name of ['july', 'august', 'october']) all[name] = await get(name);
const note = (name, more) => { const sc = all[name.replace(/\\d$/, '')]; return Object.assign({ fetch: '/__text/' + name, of: 1, origin: sc.origin, sun: sc.sun, is_night: sc.is_night, ease_growth: false }, more); };
const there = (month, what) => until(() => lastSceneObj && lastSceneObj.month === month && !permaQuick().waiting && !programsWanted(), what || 'month ' + month);
const landed = []; const set = window.permaSetScene; window.permaSetScene = function (sc) { landed.push(sc.month); return set.apply(this, arguments); };

// 1. To the letter, and in pieces.
const plain = async (name) => (await fetched('/__yard/' + name + '.json')).text();
const parse = JSON.parse; let longest = 0, pieces = 0; JSON.parse = function (t) { pieces++; longest = Math.max(longest, t.length); return parse.apply(this, arguments); };
const read = {}; for (const [name, ms] of [['july', 3], ['cards', 3], ['july', 0]]) { pieces = 0; const g = await _nmRead('/__text/' + name, new AbortController(), ms); read[name + ms] = { same: JSON.stringify(g.is) === JSON.stringify(parse(await plain(name))), size: g.size, pieces }; }
JSON.parse = parse; out.read = read; out.longest = longest;

// 2. The window has just opened: what wants the yard waits for one that is on its way, as for one that has come.
asked.length = 0;
permaOfferScene(note('july'));
permaLookAtPlant(all.july.plants[0]);
permaMoveLight({ sun: all.october.sun, is_night: false });
permaSetWildlife([], { bees: 7 });
out.waits = { after: _qkAfter.length, busy: quickBusyAt() === Infinity, waiting: permaQuick().waiting, stands: !!lastSceneObj, asked: asked.slice() };
await there(7, 'the first yard'); await until(() => told.shown, 'its being said');
out.came = { after: _qkAfter.length, sun: JSON.stringify(lastSceneObj.sun) === JSON.stringify(all.october.sun), wild: WILD_SUMMARY, plants: lastSceneObj.plants.length === all.july.plants.length, busy: quickBusyAt() === Infinity };

// 3. A slider dragged on: the last of them, and nothing of the ones before it.
asked.length = landed.length = 0;
permaOfferScene(note('august')); permaOfferScene(note('october'));
permaSetWildlife([], { bees: 10 });
await there(10); out.drag = { landed: landed.slice(), asked: asked.slice(), wild: WILD_SUMMARY, of: lastSceneObj.of };
// Back to one that has been read: it is not fetched again, and is in the light that is said now.
asked.length = landed.length = 0;
permaOfferScene(note('july')); await there(7, 'July again');
out.back = { asked: asked.slice(), landed: landed.slice(), sun: JSON.stringify(lastSceneObj.sun) === JSON.stringify(all.july.sun), same: lastSceneObj.plants === _nmKept.get('/__text/july').sc.plants };

// 4. One a slider could ask for next is fetched while it rests, and is there when it does.
asked.length = 0;
permaForesee(note('august')); await until(() => told.foreseen, 'August made ready');
out.ahead = { asked: asked.slice(), stands: lastSceneObj.month };
asked.length = 0; permaOfferScene(note('august')); await there(8); out.ahead.again = asked.slice();

// 5. Something asked for at once is later than one on its way.
asked.length = landed.length = 0;
permaOfferScene(note('october2')); window.permaSetScene(Object.assign({}, all.july));
await until(() => !permaQuick().waiting && !programsWanted(), 'July at once'); await new Promise((ok) => setTimeout(ok, 300));
out.at_once = { stands: lastSceneObj.month, landed: landed.slice(), asked: asked.slice() };
// A change of the design: nothing that was read of the last is kept.
permaOfferScene(note('october3', { of: 2 })); await there(10, 'October of the next');
out.next = [..._nmKept.keys()];

// 6. One that is not there.
said.length = 0;
permaOfferScene(note('october4')); await until(() => told.missed, 'its being missed');
out.missed = { told: told.missed, waiting: permaQuick().waiting, stands: lastSceneObj.month, said: said.slice() };
permaOfferScene(all.august); await there(8, 'August sent whole');

// 7. The cards.
permaSetDossier({ fetch: '/__text/cards2' }); permaSetDossier({ fetch: '/__text/cards' });
await until(() => Object.keys(DOSSIER.plants).length, 'the cards');
out.cards = { same: JSON.stringify(DOSSIER) === JSON.stringify(JSON.parse(await plain('cards'))) };
permaSetDossier({ plants: { 1: {} }, fauna: {} }); out.cards.whole = Object.keys(DOSSIER.plants);
permaSetDossier({ fetch: '/__text/none' }); await until(() => told.missed > 1, 'the cards missed');
out.cards.after = Object.keys(DOSSIER.plants);
console.warn = warn;
return out;
"""

#: Cards of the shape ``walk_cards.build`` gives.
_CARDS = {"plants": {str(i): {"name": f"plant {i}", "line": "é\u2028'\\\n"} for i in range(23)},
          "fauna": {f"animal {i}": {"plants": [i]} for i in range(9)}, "reach": {"bees": 1}}


@slow("the viewer opened by the clock on the wall, and eight scenes drawn in software")
class TheLivePage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("august", 8, 15), ("october", 10, 15)))
        with mock.patch.object(scene_text, "PIECE", 5):      # (a small yard: more than one line of it)
            for name in ("july", "august", "october"):
                routes[f"/__text/{name}"] = scene_text.scene(routes[f"/__yard/{name}.json"])
            routes["/__text/cards"] = scene_text.cards(_CARDS)
        routes["/__text/october2"] = routes["/__text/october3"] = routes["/__text/october"]
        routes["/__text/cards2"] = scene_text.cards({"plants": {"0": {}}, "fauna": {}})
        routes["/__yard/cards.json"] = _CARDS
        routes["/__yard/named.js"] = _NAMED.encode()
        routes["/__named.html"] = (_PAGE % ("?threads=1", "named")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__named.html")
        finally:
            srv.stop()
        cls.reports = srv.csp_reports
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_the_policy_lets_the_page_fetch_it(self):
        self.assertEqual(self.reports, [])

    def test_to_the_letter_and_in_pieces(self):
        for name, r in self.got["read"].items():
            with self.subTest(name):
                self.assertTrue(r["same"])
                self.assertGreater(r["pieces"], 4)
        self.assertLess(self.got["longest"], self.got["read"]["july3"]["size"] / 2)

    def test_a_window_that_opens(self):
        self.assertEqual(self.got["waits"], {"after": 1, "busy": True, "waiting": True, "stands": False, "asked": ["july"]})
        self.assertEqual(self.got["came"], {"after": 0, "sun": True, "wild": {"bees": 7}, "plants": True, "busy": False})

    def test_the_newest_is_shown(self):
        self.assertEqual(self.got["drag"], {"landed": [10], "asked": ["august", "october"], "wild": {"bees": 10}, "of": 1})

    def test_what_has_been_read_is_not_fetched_again(self):
        self.assertEqual(self.got["back"], {"asked": [], "landed": [7], "sun": True, "same": True})
        self.assertEqual(self.got["ahead"], {"asked": ["august"], "stands": 7, "again": []})

    def test_what_is_asked_for_at_once_is_later_than_what_is_on_its_way(self):
        self.assertEqual(self.got["at_once"], {"stands": 7, "landed": [7], "asked": ["october2"]})

    def test_another_state_of_the_design_forgets_the_last(self):
        self.assertEqual(self.got["next"], ["/__text/october3"])

    def test_one_that_is_not_there_is_said(self):
        m = self.got["missed"]
        self.assertEqual((m["told"], m["waiting"], m["stands"]), (1, False, 10))
        self.assertEqual(len(m["said"]), 1, m["said"])
        self.assertIn("404", m["said"][0])
        self.assertNotIn("october4", m["said"][0], "where a design lies is nobody else's to read")

    def test_the_cards(self):
        self.assertEqual(self.got["cards"], {"same": True, "whole": ["1"], "after": ["1"]})


if __name__ == "__main__":
    unittest.main()
