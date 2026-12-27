"""
tests/test_colour_checks.py — flower colours checked against photographs
(V3.33, F172): the list to look at, the answers, and the fold-in.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import node  # noqa: E402
from src import colour_checks as cc  # noqa: E402
from src import flower_colour  # noqa: E402

import fetch_colour_evidence as fetch  # noqa: E402
import fold_colour_answers as fold  # noqa: E402


def _row(sci, common, hexval="", source="", ptype="wildflower", colours=""):
    return {"scientific_name": sci, "common_name": common, "plant_type": ptype,
            "flower_color": hexval, "flower_colour_source": source,
            "flower_colours": colours}


ROWS = [
    _row("Ratibida columnifera", "Prairie Coneflower", "#8e6fc4", "flora"),
    _row("Solidago a", "Goldenrod A", "#f2c11e", "estimated"),
    _row("Solidago b", "Goldenrod B", "#f2c11e", "estimated"),
    _row("Aster c", "Aster C", "#8e6fc4", "estimated"),
    _row("Aquilegia flavescens", "Yellow Columbine", "#f2c11e", "epithet"),
    _row("Picea glauca", "White Spruce", "", "", "tree"),
    _row("Bouteloua gracilis", "Blue Grama", "#cbbd80", "estimated", "grass"),
    _row("Geum triflorum", "Prairie Smoke", "#e58fb0", "flora"),
    _row("Asclepias ovalifolia", "Oval-leaf Milkweed", "#f2f2ea", "checked"),
]


class TheList(unittest.TestCase):

    def test_each_answer_colour_reads_back_as_itself(self):
        for key, hexval in cc.HEX.items():
            self.assertEqual(flower_colour.classify_hex(hexval), key)
        self.assertNotIn("straw", cc.ANSWER_COLOURS)

    def test_order_and_who_is_left_off(self):
        names = [i["scientific_name"] for i in cc.worklist(ROWS)]
        self.assertEqual(names[0], "Ratibida columnifera", "flagged first")
        self.assertNotIn("Bouteloua gracilis", names, "a grass has no bloom")
        self.assertNotIn("Asclepias ovalifolia", names, "already checked")
        self.assertEqual(names[1:3], ["Solidago a", "Solidago b"],
                         "the most shared guess next")
        self.assertLess(names.index("Aquilegia flavescens"),
                        names.index("Picea glauca"))
        self.assertEqual(names[-1], "Geum triflorum", "flora last")
        self.assertNotIn("Geum triflorum", [
            i["scientific_name"] for i in cc.worklist(ROWS,
                                                     include_flora=False)])

    def test_an_answer_takes_a_plant_off_unless_it_was_cant_tell(self):
        checks = {"Solidago a": {"colours": ["yellow"]},
                  "Solidago b": {"verdict": cc.CANT_TELL}}
        names = [i["scientific_name"] for i in cc.worklist(ROWS, checks)]
        self.assertNotIn("Solidago a", names)
        self.assertIn("Solidago b", names)

    def test_a_flagged_plant_once_looked_at_leaves_the_list(self):
        """With or without the checks file: the row's own ``photo`` says so."""
        rows = ROWS + [_row("Silene acaulis", "Moss Campion", "#e58fb0",
                            "photo")]
        self.assertNotIn("Silene acaulis",
                         [i["scientific_name"] for i in cc.worklist(rows)])

    def test_every_flowering_plant_in_the_catalogue_was_looked_at(self):
        """V3.34 folded in the owner's 343 answers: nothing is left to look
        at. A plant added later with a guessed colour reappears here, which
        is the list working, not this test breaking: its message names it."""
        left = [i["scientific_name"] for i in cc.worklist(cc.load_master())]
        self.assertEqual(left, [], "not yet looked at in photographs")


class TheAnswers(unittest.TestCase):
    LISTED = {"Solidago a", "Aster c", "Picea glauca"}

    def test_problems_are_named(self):
        bad = cc.validate({
            "Nope nope": {"colours": ["yellow"]},
            "Solidago a": {"colours": ["yellow"], "verdict": cc.CANT_TELL},
            "Aster c": {"colours": ["mauve"]},
            "Picea glauca": {"verdict": "maybe"},
        }, self.LISTED)
        self.assertEqual(len(bad), 4, bad)
        self.assertEqual(cc.validate({"Aster c": {"colours": ["purple",
                                                              "white"]}},
                                     self.LISTED), [])

    def test_apply_record_and_agree(self):
        rows = json.loads(json.dumps(ROWS))
        answers = {
            "Ratibida columnifera": {"colours": ["yellow", "red"],
                                     "observations": [11, 12]},
            "Solidago a": {"verdict": cc.LOOKS_RIGHT},
            "Picea glauca": {"verdict": cc.LOOKS_RIGHT},
            "Aster c": {"verdict": cc.NO_SHOWY_FLOWER},
            "Solidago b": {"verdict": cc.CANT_TELL},
        }
        checks = cc.record(answers, made="2026-10-18", rows=rows)
        self.assertEqual(checks["Ratibida columnifera"]["was"], "flora")
        self.assertEqual(checks["Ratibida columnifera"]["observations"],
                         [11, 12])
        self.assertEqual(checks["Solidago a"]["colours"], ["yellow"])
        self.assertEqual(checks["Picea glauca"]["verdict"],
                         cc.NO_SHOWY_FLOWER)
        cc.apply(rows, checks)
        by = {r["scientific_name"]: r for r in rows}
        rat = by["Ratibida columnifera"]
        self.assertEqual((rat["flower_color"], rat["flower_colours"],
                          rat["flower_colour_source"]),
                         (cc.HEX["yellow"], "yellow,red", "photo"))
        self.assertEqual(flower_colour.colours(rat), ("yellow", "red"))
        self.assertEqual(by["Solidago a"]["flower_colour_source"], "photo")
        self.assertEqual(by["Aster c"]["flower_color"], "")
        self.assertEqual(by["Solidago b"]["flower_colour_source"],
                         "estimated", "can't tell changes nothing")
        self.assertEqual(cc.agrees(rows, checks), [])
        by["Ratibida columnifera"]["flower_colours"] = ""
        self.assertTrue(cc.agrees(rows, checks), "a hand edit is caught")

    def test_a_colour_of_its_own(self):
        """V5.07: one bucket runs from pale pink to magenta and has one
        swatch, so a check may hold the plant's own colour. A fold keeps it."""
        sci, magenta = "Geum triflorum", "#c855c0"
        rows = json.loads(json.dumps(ROWS))
        geum = next(r for r in rows if r["scientific_name"] == sci)
        checks = cc.record({sci: {"colours": ["pink", "purple"]}},
                           made="2026-10-19", rows=rows)
        cc.apply(rows, checks)
        self.assertEqual(geum["flower_color"], cc.HEX["pink"])

        geum["flower_color"] = magenta
        self.assertTrue(cc.agrees(rows, checks),
                        "typed into the catalogue alone, the next fold undoes it")
        checks[sci]["hex"] = magenta
        cc.apply(rows, checks)
        self.assertEqual((geum["flower_color"], geum["flower_colours"]),
                         (magenta, "pink,purple"))
        self.assertEqual(cc.agrees(rows, checks), [])

        def answered(colour):
            return cc.record({sci: {"colours": [colour]}}, made="2027-01-01",
                             existing=checks, rows=rows)[sci]
        self.assertEqual(answered("pink")["hex"], magenta)
        self.assertNotIn("hex", answered("white"))

        checks[sci]["hex"] = cc.HEX["purple"]
        cc.apply(rows, checks)
        self.assertIn("is not pink", cc.agrees(rows, checks)[0])


class _AsDrawn(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = {r["scientific_name"]: r for r in cc.load_master()}

    def _drawn(self, sci, row):
        """The colour a card's months are drawn in, which is what is seen."""
        from src.card_months import plant_rows
        return next(r["color"] for r in plant_rows(self.rows[sci])
                    if r["row"] == row)


class TheFiveOfV507(_AsDrawn):
    """The owner, 26 December 2026: "Correct the colours". Two flowers wore
    one pale pink, and three plants bore berries of no recorded colour."""

    def test_the_two_flowers(self):
        star, gentian = "Primula pauciflora", "Gentianella amarella"
        self.assertEqual(flower_colour.colours(self.rows[star]),
                         ("pink", "purple"))
        self.assertEqual(flower_colour.colours(self.rows[gentian]),
                         ("purple", "pink"))
        hue, strength, _v = flower_colour._hsv(self._drawn(star, "bloom"))
        self.assertTrue(300 <= hue <= 318 and strength > 0.45, "magenta")
        hue, strength, _v = flower_colour._hsv(self._drawn(gentian, "bloom"))
        self.assertTrue(255 <= hue <= 290 and strength > 0.25, "violet")

    def test_the_three_fruits(self):
        for sci, reads in (("Calla palustris", "red"),
                           ("Comandra umbellata", "brown"),
                           ("Aralia nudicaulis", "purple")):
            drawn = self._drawn(sci, "fruit")
            self.assertEqual(drawn, self.rows[sci].get("fruit_color"), sci)
            self.assertEqual(flower_colour.classify_hex(drawn), reads, sci)
        self.assertLess(flower_colour._hsv(
            self._drawn("Aralia nudicaulis", "fruit"))[2], 0.25, "near black")


class TheNineOfV508(_AsDrawn):
    """The owner, 27 December 2026: "Correct nine colours"."""

    def test_the_four_flowers(self):
        for sci, want in (("Viola rugulosa", ("white", "pink")),
                          ("Heuchera richardsonii", ("green", "red")),
                          ("Lonicera involucrata", ("yellow", "red")),
                          ("Drymocallis arguta", ("cream", "white"))):
            self.assertEqual(flower_colour.colours(self.rows[sci]), want, sci)
            self.assertEqual(flower_colour.classify_hex(
                self._drawn(sci, "bloom")), want[0], sci)
        hue, _s, value = flower_colour._hsv(
            self._drawn("Heuchera richardsonii", "bloom"))
        self.assertTrue(hue < 80 and value > 0.7, "yellow-green, not leaf green")

    def test_the_sedge(self):
        """It is cream where its own colour is drawn, and still filed under
        straw. No check can hold it, so its row is seed_flower_colour's."""
        import seed_flower_colour as seed
        sci = "Eleocharis palustris"
        self.assertEqual(self._drawn(sci, "bloom"), seed.HEADS[sci][0])
        self.assertEqual(flower_colour.classify_hex(seed.HEADS[sci][0]), "cream")
        self.assertEqual(flower_colour.classify(self.rows[sci]), "straw")

    def test_the_four_fruits(self):
        for sci, reads in (("Prosartes trachycarpa", "red"),
                           ("Blitum capitatum", "red"),
                           ("Juniperus horizontalis", "blue")):
            drawn = self._drawn(sci, "fruit")
            self.assertEqual(drawn, self.rows[sci].get("fruit_color"), sci)
            self.assertEqual(flower_colour.classify_hex(drawn), reads, sci)
        self.assertLess(flower_colour._hsv(
            self._drawn("Crataegus douglasii", "fruit"))[2], 0.25, "near black")


class TheCatalogueAgrees(unittest.TestCase):

    def test_every_check_is_in_the_catalogue(self):
        self.assertEqual(cc.agrees(cc.load_master(), cc.load_checks()), [])

    def test_a_name_read_never_undoes_a_check(self):
        import seed_flower_colour as seed
        rows = [_row("Aquilegia flavescens", "Yellow Columbine",
                     cc.HEX["cream"], "photo")]
        with mock.patch.object(cc, "load_checks",
                               return_value={"Aquilegia flavescens": {}}):
            seed.apply(rows)
        self.assertEqual(rows[0]["flower_color"], cc.HEX["cream"])
        self.assertEqual(rows[0]["flower_colour_source"], "photo")

    def test_that_script_changes_nothing_in_the_catalogue(self):
        import seed_flower_colour as seed
        rows = cc.load_master()
        before = json.loads(json.dumps(rows))
        self.assertEqual(seed.apply(rows)[2], [], "a row names no plant here")
        self.assertEqual([b["common_name"] for a, b in zip(rows, before)
                          if a != b], [])

    def test_a_flora_read_never_undoes_a_photograph(self):
        """The flora's worksheet may still be on a computer, and its command is
        in docs/DATA_GAPS.md: run again, it wrote over the owner's answers."""
        import fetch_flower_colour as flora
        from pathlib import Path
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        (root / "data").mkdir()
        rows = [_row("Eleocharis palustris", "Creeping Spikerush", "#e8dabc",
                     "photo"),
                _row("Juncus vaseyi", "Big-head Rush", "#cbbd80", "estimated")]
        master = root / "data" / "plants_master.json"
        master.write_text(json.dumps(rows), encoding="utf-8")
        sheet = root / "review.tsv"
        sheet.write_text("scientific_name\tcolour\tcheck\tmatched_on\n"
                         "Eleocharis palustris\tred\t\tname\n"
                         "Juncus vaseyi\tbrown\t\tname\n", encoding="utf-8")
        with mock.patch.object(flora, "PROJECT_ROOT", root), \
                mock.patch("builtins.print"):
            self.assertEqual(flora.apply_review(sheet, True), 0)
        got = [(r["flower_color"], r["flower_colour_source"])
               for r in json.loads(master.read_text(encoding="utf-8"))]
        self.assertEqual(got, [("#e8dabc", "photo"),
                               (flower_colour.COLOUR_SWATCHES["brown"], "flora")])


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class TheFoldIn(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.master = os.path.join(self.dir, "plants_master.json")
        self.checks = os.path.join(self.dir, "checks.json")
        with open(self.master, "w", encoding="utf-8") as f:
            json.dump(ROWS, f)

    def _fold(self, answers, write):
        from pathlib import Path
        with mock.patch("builtins.print"):
            return fold.fold({"made": "2026-10-18T20:00:00Z",
                              "answers": answers}, write=write,
                             master=Path(self.master),
                             checks_path=Path(self.checks))

    def test_check_writes_nothing_and_write_is_repeatable(self):
        answers = {"Aster c": {"colours": ["white"]}}
        before = _read(self.master)
        self.assertEqual(self._fold(answers, False), 0)
        self.assertEqual(_read(self.master), before)
        self.assertFalse(os.path.exists(self.checks))
        self.assertEqual(self._fold(answers, True), 0)
        once = _read(self.master)
        self.assertEqual(self._fold(answers, True), 0)
        self.assertEqual(_read(self.master), once)
        saved = json.loads(_read(self.checks))["checks"]
        self.assertEqual(saved["Aster c"]["colours"], ["white"])

    def test_one_bad_answer_writes_nothing(self):
        before = _read(self.master)
        self.assertEqual(self._fold({"Aster c": {"colours": ["white"]},
                                     "Nope nope": {"colours": ["red"]}},
                                    True), 1)
        self.assertEqual(_read(self.master), before)


class TheFetchAndThePage(unittest.TestCase):
    """The API's shape is assumed here, as the script assumes it; --probe is
    what checks it against the real thing (the V2.79 lesson)."""

    def test_names(self):
        self.assertEqual(fetch.query_name("Oxytropis campestris var. gracilis"),
                         "Oxytropis campestris gracilis")
        results = [{"name": "Ratibida columnifera", "id": 1},
                   {"name": "Ratibida tagetes", "id": 2}]
        self.assertEqual(fetch.pick_taxon(results, "Ratibida columnifera")["id"],
                         1)
        renamed = [{"name": "Symphyotrichum ericoides", "id": 3,
                    "matched_term": "Aster ericoides"}]
        self.assertEqual(fetch.pick_taxon(renamed, "Aster ericoides")["id"], 3)
        self.assertEqual(fetch.pick_taxon(results, "Nope nope"), {})

    def test_one_plant_with_a_stubbed_service(self):
        obs = [{"id": i, "uri": f"https://inat/obs/{i}", "observed_on": "2024-06-01",
                "place_guess": "Edmonton",
                "photos": [{"url": f"https://img/{i}/square.jpg",
                            "license_code": "cc-by", "attribution": "(c) x"}]}
               for i in range(1, 4)]

        def get(path, params, **_k):
            if path == "/taxa":
                return {"results": [{"name": "Ratibida columnifera", "id": 9,
                                     "preferred_common_name": "Prairie coneflower"}]}
            return {"results": obs}
        with mock.patch.object(fetch, "get", get):
            entry = fetch.fetch_one("Ratibida columnifera", delay=0)
        self.assertTrue(entry["found"])
        self.assertEqual(len(entry["photos"]), 3)
        self.assertEqual(entry["photos"][0]["url"], "https://img/1/medium.jpg")
        self.assertTrue(entry["photos"][0]["flowering"])
        self.assertEqual(entry["photos"][0]["where"], "Alberta and Saskatchewan")

    def test_the_page_carries_every_plant_and_its_script_parses(self):
        items = cc.worklist(ROWS)
        page = fetch.build_page(items, {"Aster c": {"photos": [
            {"url": "https://img/1/medium.jpg", "page": "https://x",
             "observation": 1, "flowering": True, "where": "anywhere"}]}},
            made="2026-10-18T00:00:00Z")
        data = json.loads(re.search(r"const DATA = (\{.*?\});\n", page,
                                    re.S).group(1))
        self.assertEqual([i["scientific_name"] for i in data["items"]],
                         [i["scientific_name"] for i in items])
        self.assertEqual(len(data["colours"]), len(cc.HEX))
        self.assertIn("Save my answers", page)
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        exe = node()
        if exe is None:
            self.skipTest("node is not installed")
        path = os.path.join(tempfile.mkdtemp(), "page.js")
        with open(path, "w", encoding="utf-8") as f:
            f.write(script)
        done = subprocess.run([exe, "--check", path], capture_output=True,
                              text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
