"""
tests/test_field_journal.py — the net and the field journal (V4.13, F329).

What the journal says (``src/field_journal.py``) from a ledger and a
catalogue made here; its hooks; ``html/scene3d/28d-journal.js``'s line under
a name and ``html/scene3d/20-walker.js``'s bag, run under Node word for word.
The window's side is in tests/test_scene3d_window.py; how both look was
measured in the real viewer (the plan's pictures).
"""

import datetime
import json
import os
import pathlib
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_NOW = datetime.datetime(2026, 7, 20, 15, 0)

_FAUNA = [
    {"id": 1, "common_name": "Hunt's Bumble Bee",
     "scientific_name": "Bombus huntii", "taxon": "bee"},
    {"id": 2, "common_name": "Monarch",
     "scientific_name": "Danaus plexippus", "taxon": "lepidoptera"},
]


def _rec(name, how="inspected", day=20, kind="fauna", times=1,
         where="design"):
    stamp = datetime.datetime(2026, 7, day, 12).isoformat()
    return {"kind": kind, "name": name, "first_seen_at": stamp,
            "last_seen_at": stamp, "how": how, "times_seen": times,
            "where_seen": where}


class WhatTheJournalSays(unittest.TestCase):

    def _build(self, ledger, **kw):
        from src import field_journal
        return field_journal.build(ledger, _FAUNA, now=_NOW, **kw)

    def test_caught_then_seen_in_the_ledgers_order(self):
        out = self._build([_rec("Monarch", day=19),
                           _rec("Bombus huntii", how="caught", day=18)])
        self.assertEqual([e["name"] for e in out["caught"]],
                         ["Hunt's Bumble Bee"])
        self.assertEqual([e["name"] for e in out["seen"]], ["Monarch"])
        self.assertEqual(out["head"], "2 creatures met · 1 caught")
        self.assertEqual(out["empty"], "")

    def test_a_name_is_looked_up_both_ways(self):
        """The viewer records an animal by its common name (in a column
        called scientific_name); other callers by the scientific name."""
        out = self._build([_rec("Monarch"), _rec("Bombus huntii")])
        names = {e["name"]: e["scientific"] for e in out["seen"]}
        self.assertEqual(names, {"Monarch": "Danaus plexippus",
                                 "Hunt's Bumble Bee": "Bombus huntii"})
        self.assertEqual(out["seen"][0]["group"], "lepidoptera")

    def test_one_animal_recorded_by_both_names_is_one_entry(self):
        out = self._build([_rec("Hunt's Bumble Bee", how="caught"),
                           _rec("Bombus huntii")])
        self.assertEqual(len(out["caught"]) + len(out["seen"]), 1)
        self.assertEqual(out["head"], "1 creature met · 1 caught")

    def test_a_name_the_catalogue_lost_is_still_listed(self):
        """A record somebody made is never dropped (P9)."""
        out = self._build([_rec("Bombus nevadensis", how="caught")])
        self.assertEqual(out["caught"][0]["name"], "Bombus nevadensis")
        self.assertNotIn("photo", out["caught"][0])

    def test_plants_are_counted_not_listed(self):
        out = self._build([_rec("Liatris punctata", kind="plant"),
                           _rec("Monarch")])
        self.assertEqual(len(out["seen"]), 1)
        self.assertEqual(out["plants"],
                         "And 1 plant planted or looked at closely.")

    def test_an_empty_journal_says_how_to_fill_it(self):
        from src import field_journal
        out = self._build([])
        self.assertEqual(out["head"], "")
        self.assertEqual(out["empty"], field_journal.EMPTY_WORDS)
        self.assertIn("Net", out["empty"])

    def test_a_photograph_is_the_cards_or_none(self):
        out = self._build(
            [_rec("Monarch"), _rec("Bombus huntii")],
            photo=lambda row: ({"key": "k", "credit": "c"}
                               if row["id"] == 2 else None))
        by = {e["name"]: e for e in out["seen"]}
        self.assertEqual(by["Monarch"]["photo"], {"key": "k", "credit": "c"})
        self.assertNotIn("photo", by["Hunt's Bumble Bee"])

    def test_a_photo_lookup_that_fails_is_no_photo(self):
        def boom(_row):
            raise RuntimeError("cache gone")
        out = self._build([_rec("Monarch")], photo=boom)
        self.assertNotIn("photo", out["seen"][0])

    def test_when_and_where(self):
        from src import field_journal as fj
        self.assertEqual(fj.date_words("2026-07-20T09:00:00", _NOW), "today")
        self.assertEqual(fj.date_words("2026-07-19T09:00:00", _NOW),
                         "yesterday")
        self.assertEqual(fj.date_words("2026-07-04T09:00:00", _NOW), "4 Jul")
        self.assertEqual(fj.date_words("2025-08-02T09:00:00", _NOW),
                         "2 Aug 2025")
        self.assertEqual(fj.date_words("not a date", _NOW), "")
        self.assertEqual(fj.where_words("design"), "in your garden")
        self.assertEqual(fj.where_words("aspen_parkland"),
                         "in a reference planting")
        self.assertEqual(fj.where_words(""), "")

    def test_from_the_database_never_raises(self):
        from src import field_journal
        out = field_journal.from_database()
        self.assertIn("caught", out)
        self.assertIn("seen", out)


class TheHooks(unittest.TestCase):

    def test_guarded_calls(self):
        from src import map3d_js as m3
        js = m3.set_journal({"head": "x"})
        self.assertTrue(js.startswith(
            "window.permaSetJournal && window.permaSetJournal("))
        self.assertEqual(m3.show_journal(True),
                         "window.permaShowJournal && "
                         "window.permaShowJournal(true);")

    def test_a_name_cannot_break_out_of_the_call(self):
        from src import map3d_js as m3
        js = m3.set_journal({"caught": [{"name": "x\"); alert(1); (\""}]})
        payload = js[js.index("(", js.index("permaSetJournal(")) + 1:-2]
        self.assertEqual(json.loads(payload)["caught"][0]["name"],
                         "x\"); alert(1); (\"")

    def test_the_chunk_is_loaded_after_the_garden(self):
        chunks = (_ROOT / "html" / "scene3d" / "chunks.js").read_text(
            encoding="utf-8")
        def at(name):
            return chunks.index(f"'scene3d/{name}'")
        self.assertLess(at("28b-garden.js"), at("28d-journal.js"))
        self.assertLess(at("28d-journal.js"), at("29-camera.js"))


@skip_without_node
class TheLineUnderAName(unittest.TestCase):

    def _when(self, entry):
        code = (_ROOT / "html" / "scene3d" / "28d-journal.js").read_text(
            encoding="utf-8")
        start = code.index("function journalWhen")
        end = code.index("\n}\n", start) + 3
        return run_node(code[start:end] + "\nconsole.log(JSON.stringify("
                        f"journalWhen({json.dumps(entry)})));")

    def test_first_met_not_caught_on(self):
        """The ledger keeps the first meeting and the last, not the day of
        the catch: the line never says "caught" with a date."""
        line = self._when({"caught": True, "first": "8 Jul", "last": "11 Jul",
                           "times": 4, "where": "in your garden"})
        self.assertEqual(line, "first met 8 Jul · met 4 times, last 11 Jul · "
                               "in your garden")

    def test_once_is_said_once(self):
        self.assertEqual(self._when({"first": "today", "last": "today",
                                     "times": 1, "where": ""}),
                         "first met today")


_VEC = """
function V3(x, y, z) { this.x = x || 0; this.y = y || 0; this.z = z || 0; }
V3.prototype.clone = function () { return new V3(this.x, this.y, this.z); };
V3.prototype.add = function (v) { this.x += v.x; this.y += v.y; this.z += v.z; return this; };
V3.prototype.sub = function (v) { this.x -= v.x; this.y -= v.y; this.z -= v.z; return this; };
V3.prototype.multiplyScalar = function (k) { this.x *= k; this.y *= k; this.z *= k; return this; };
V3.prototype.dot = function (v) { return this.x * v.x + this.y * v.y + this.z * v.z; };
function G() { this.a = {}; }
G.prototype.setAttribute = function (n, a) { this.a[n] = a; };
G.prototype.setIndex = function (i) { this.index = i; };
G.prototype.computeVertexNormals = function () {};
function A(arr, n) { this.array = arr; this.n = n; }
const THREE = { Vector3: V3, BufferGeometry: G, Float32BufferAttribute: A };
"""


@skip_without_node
class TheBagHangs(unittest.TestCase):
    """The owner: *"The net should look like a bug net."* Its bag hangs from
    the hoop on gravity's side, deep, closed at the bottom."""

    def _bag(self):
        code = (_ROOT / "html" / "scene3d" / "20-walker.js").read_text(
            encoding="utf-8")
        start = code.index("const NET_HOOP_R")
        end = code.index("// A net that looks like a net")
        start2 = code.index("const NET_BAG_PROFILE")
        end2 = code.index("// A pale grid")
        # The pose the net is held in, as makeNet works gravity out for it:
        # x by -1.05, then z by -0.18, world down into the net's frame.
        return run_node(_VEC + code[start:end] + code[start2:end2] + """
          const ax = -1.05, az = -0.18;
          // R = Rx(ax) * Rz(az); its inverse applied to (0,-1,0).
          const ca = Math.cos(ax), sa = Math.sin(ax), cz = Math.cos(az), sz = Math.sin(az);
          // R^T * d, with R = [[cz,-sz,0],[ca*sz,ca*cz,-sa],[sa*sz,sa*cz,ca]]
          const d = [0, -1, 0];
          const down = new V3(
            cz * d[0] + ca * sz * d[1] + sa * sz * d[2],
            -sz * d[0] + ca * cz * d[1] + sa * cz * d[2],
            -sa * d[1] + ca * d[2]);
          const centre = new V3(0, NET_HANDLE_L + NET_HOOP_R, 0);
          const g = netBagGeometry(centre, down);
          const p = g.a.position.array, per = 29, rings = p.length / 3 / per;
          const ring = (i) => { let x = 0, y = 0, z = 0;
            for (let k = 0; k < per - 1; k++) { const j = (i * per + k) * 3;
              x += p[j]; y += p[j + 1]; z += p[j + 2]; }
            return [x / (per - 1), y / (per - 1), z / (per - 1)]; };
          const mouth = ring(0), tip = ring(rings - 1);
          let rmax = 0;
          for (let k = 0; k < per; k++) { const j = k * 3;
            rmax = Math.max(rmax, Math.hypot(p[j] - centre.x, p[j + 1] - centre.y, p[j + 2] - centre.z)); }
          const t = [tip[0] - mouth[0], tip[1] - mouth[1], tip[2] - mouth[2]];
          console.log(JSON.stringify({ R: NET_HOOP_R, L: NET_HANDLE_L, rmax,
            mouth, centre: [centre.x, centre.y, centre.z],
            fall: t[0] * down.x + t[1] * down.y + t[2] * down.z,
            depth: Math.hypot(t[0], t[1], t[2]),
            lastR: NET_BAG_PROFILE[NET_BAG_PROFILE.length - 1] }));
        """)

    def test_sized_to_a_real_aerial_net(self):
        out = self._bag()
        self.assertAlmostEqual(out["R"] * 2, 0.40, places=2)
        self.assertAlmostEqual(out["L"], 1.0, places=1)

    def test_its_mouth_is_the_hoop(self):
        out = self._bag()
        self.assertAlmostEqual(out["rmax"], out["R"], places=4)
        for a, b in zip(out["mouth"], out["centre"]):
            self.assertAlmostEqual(a, b, places=4)

    def test_it_hangs_deep_on_gravitys_side_and_is_closed(self):
        out = self._bag()
        self.assertGreater(out["fall"], 0.3, "the bottom hangs below the mouth")
        self.assertGreater(out["depth"], 2 * out["R"],
                           "deeper than the hoop is wide, as a net's bag is")
        self.assertEqual(out["lastR"], 0.0, "closed at the bottom")


if __name__ == "__main__":
    unittest.main()
