"""
tests/test_rename_animal.py — filing an animal under another scientific name
(V4.07, F333): ``scripts/rename_animal.py``, and the catalogue it left.

The catalogue held the Aphrodite and Mormon Fritillaries twice, under
*Speyeria* and *Argynnis*; V4.07 merged them and moved the other two
*Argynnis* fritillaries to *Speyeria* (the owner: "Speyeria is fine").
"""

import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import rename_animal as ra  # noqa: E402

HEADER = {"_comment": "Plant <-> fauna relationships."}

FAUNA = [
    {"scientific_name": "Speyeria aphrodite",
     "common_name": "Aphrodite Fritillary", "taxon": "lepidoptera",
     "ab_native": 1, "description": "Caterpillars feed only on violets."},
    {"scientific_name": "Argynnis aphrodite",
     "common_name": "Aphrodite Fritillary", "taxon": "lepidoptera",
     "ab_native": 1, "native_provinces": "AB,SK",
     "description": "Aphrodite Fritillary — prairie and parkland.",
     "image_url": "https://example.org/a.jpg", "image_license": "cc-by"},
    {"scientific_name": "Argynnis hydaspe", "common_name": "Argynnis hydaspe",
     "taxon": "lepidoptera", "ab_native": 1},
]
EDGES = [
    HEADER,
    {"plant": "Early Blue Violet", "fauna": "Speyeria aphrodite",
     "relationship": "larval_host", "source": "acorn", "notes": "Violets."},
    {"plant": "Early Blue Violet", "fauna": "Argynnis aphrodite",
     "relationship": "larval_host", "source": "globi", "notes": "GloBI."},
    {"plant": "Wild Bergamot", "fauna": "Argynnis aphrodite",
     "relationship": "nectar", "source": "globi"},
    {"plant": "Canada Goldenrod", "fauna": "Argynnis hydaspe",
     "relationship": "nectar", "source": "globi"},
]
LEPS = [
    {"_comment": "Per-species attributes."},
    {"scientific_name": "Speyeria aphrodite", "flight_season": "June-September"},
    {"scientific_name": "Argynnis aphrodite", "flight_season": "unknown"},
    {"scientific_name": "Argynnis hydaspe", "flight_season": "unknown"},
]
NEAR = {"packs": {"edmonton": {"animals": {
    "Argynnis aphrodite": 43, "Argynnis hydaspe": 0, "Speyeria aphrodite": 43,
    "Speyeria atlantis": 287}}}, "version": 1}
NATIVITY = {"Argynnis aphrodite": {"ab_records": 683},
            "Argynnis hydaspe": {"ab_records": 1096},
            "Speyeria aphrodite": {"ab_records": 683},
            "Speyeria zerene": {"ab_records": 1163}}
PHOTOS = {"_about": "Photographs.", "none": ["Speyeria aphrodite"],
          "photos": {"Argynnis aphrodite": {"url": "https://example.org/a.jpg"}}}


class Refiling(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="rename_animal_")
        self.addCleanup(shutil.rmtree, self.dir, True)
        os.makedirs(os.path.join(self.dir, "fetched"))
        for name, data, width in (
                (ra.FAUNA, FAUNA, 1), (ra.EDGES, EDGES, 1),
                (ra.ATTRIBUTES[0], LEPS, 1), (ra.NEAR, NEAR, 1),
                (ra.NATIVITY, NATIVITY, 1), (ra.PHOTOS, PHOTOS, 1)):
            with open(self._p(name), "w", encoding="utf-8") as fh:
                fh.write(json.dumps(data, indent=width, ensure_ascii=False)
                         + ("\n" if name != ra.NATIVITY else ""))

    def _p(self, name):
        return os.path.join(self.dir, name)

    def _apply(self, old, new):
        changes, report = ra.refile(self.dir, old, new, "a test")
        for path, (data, layout) in changes.items():
            ra.write(path, data, layout)
        return report

    def _load(self, name):
        return json.loads(self._text(name))

    def _text(self, name):
        with open(self._p(name), encoding="utf-8") as fh:
            return fh.read()

    def test_a_merge_keeps_one_row_with_what_only_the_old_one_had(self):
        self._apply("Argynnis aphrodite", "Speyeria aphrodite")
        rows = self._load(ra.FAUNA)
        self.assertEqual([r["scientific_name"] for r in rows],
                         ["Speyeria aphrodite", "Argynnis hydaspe"])
        kept = rows[0]
        self.assertEqual(kept["description"], "Caterpillars feed only on violets.")
        self.assertEqual(kept["native_provinces"], "AB,SK")
        self.assertEqual(kept["image_url"], "https://example.org/a.jpg")
        self.assertEqual(kept["renamed_from"], "Argynnis aphrodite")
        self.assertEqual(kept["renamed_authority"], "a test")

    def test_a_merge_makes_each_claim_once_with_both_sources(self):
        self._apply("Argynnis aphrodite", "Speyeria aphrodite")
        edges = self._load(ra.EDGES)
        self.assertEqual(edges[0], HEADER)
        violet = [e for e in edges if e.get("plant") == "Early Blue Violet"]
        self.assertEqual(len(violet), 1, "one claim, not two")
        self.assertEqual(violet[0]["source"], "acorn,globi")
        self.assertIn("GloBI.", violet[0]["notes"])
        self.assertEqual(violet[0]["renamed_from"], "Argynnis aphrodite")
        bergamot = [e for e in edges if e.get("plant") == "Wild Bergamot"][0]
        self.assertEqual((bergamot["fauna"], bergamot["renamed_from"]),
                         ("Speyeria aphrodite", "Argynnis aphrodite"))
        self.assertFalse([e for e in edges if e.get("fauna") == "Argynnis aphrodite"])

    def test_a_merge_keeps_the_new_names_attributes_counts_and_takes_the_photo(self):
        self._apply("Argynnis aphrodite", "Speyeria aphrodite")
        leps = {r.get("scientific_name"): r for r in self._load(ra.ATTRIBUTES[0])}
        self.assertNotIn("Argynnis aphrodite", leps)
        self.assertEqual(leps["Speyeria aphrodite"]["flight_season"],
                         "June-September")
        near = self._load(ra.NEAR)["packs"]["edmonton"]["animals"]
        self.assertNotIn("Argynnis aphrodite", near)
        self.assertEqual(near["Speyeria aphrodite"], 43)
        self.assertNotIn("Argynnis aphrodite", self._load(ra.NATIVITY))
        photos = self._load(ra.PHOTOS)
        self.assertEqual(photos["photos"]["Speyeria aphrodite"]["url"],
                         "https://example.org/a.jpg")
        self.assertNotIn("Speyeria aphrodite", photos["none"])

    def test_a_rename_moves_every_key_and_keeps_alphabetical_order(self):
        report = self._apply("Argynnis hydaspe", "Speyeria hydaspe")
        self.assertIn(f"{ra.FAUNA}: renamed", report)
        row = [r for r in self._load(ra.FAUNA)
               if r["scientific_name"] == "Speyeria hydaspe"][0]
        self.assertEqual(row["common_name"], "Speyeria hydaspe",
                         "a row with no common name keeps its binomial")
        self.assertEqual(row["renamed_from"], "Argynnis hydaspe")
        edge = [e for e in self._load(ra.EDGES)
                if e.get("plant") == "Canada Goldenrod"][0]
        self.assertEqual(edge["fauna"], "Speyeria hydaspe")
        self.assertIn("Speyeria hydaspe",
                      [r.get("scientific_name") for r in self._load(ra.ATTRIBUTES[0])])
        near = self._load(ra.NEAR)["packs"]["edmonton"]["animals"]
        self.assertEqual(list(near), sorted(near))
        self.assertEqual(near["Speyeria hydaspe"], 0, "a count of none is kept")
        nat = self._load(ra.NATIVITY)
        self.assertEqual(list(nat), sorted(nat))
        self.assertEqual(nat["Speyeria hydaspe"]["ab_records"], 1096)

    def test_the_report_writes_nothing_and_each_file_keeps_its_layout(self):
        before = {n: self._text(n) for n in (ra.FAUNA, ra.EDGES, ra.NATIVITY)}
        ra.refile(self.dir, "Argynnis hydaspe", "Speyeria hydaspe")
        for n, text in before.items():
            self.assertEqual(self._text(n), text)
        self._apply("Argynnis hydaspe", "Speyeria hydaspe")
        after = self._text(ra.NATIVITY)
        self.assertFalse(after.endswith("\n"), "no newline added at the end")
        self.assertTrue(after.startswith('{\n "Argynnis aphrodite"'))

    def test_a_file_from_windows_keeps_its_line_endings(self):
        """``animals_near.json`` came from the owner's PC ending its lines
        CRLF; writing it back LF made the whole file a diff."""
        path = self._p(ra.NEAR)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(json.dumps(NEAR, indent=1).replace("\n", "\r\n"))
        self._apply("Argynnis hydaspe", "Speyeria hydaspe")
        with open(path, encoding="utf-8", newline="") as fh:
            raw = fh.read()
        self.assertEqual(raw.count("\n"), raw.count("\r\n"))
        self.assertIn('"Speyeria atlantis": 287,\r\n    "Speyeria hydaspe": 0\r\n',
                      raw)

    def test_a_second_rename_keeps_the_first(self):
        self._apply("Argynnis hydaspe", "Speyeria hydaspe")
        self._apply("Speyeria hydaspe", "Speyeria hydaspe hydaspe")
        row = [r for r in self._load(ra.FAUNA)
               if r["scientific_name"].endswith("hydaspe hydaspe")][0]
        self.assertEqual(row["renamed_from"], "Argynnis hydaspe, Speyeria hydaspe")

    def test_a_name_not_in_the_catalogue_is_refused(self):
        with self.assertRaises(SystemExit):
            ra.refile(self.dir, "Argynnis coronis", "Speyeria coronis")

    def test_a_file_whose_layout_cannot_be_kept_is_not_written(self):
        with open(self._p(ra.FAUNA), "w", encoding="utf-8") as fh:
            fh.write('[{"scientific_name": "Argynnis hydaspe"},\n'
                     '  {"scientific_name": "x"}]\n')
        with self.assertRaises(SystemExit):
            ra.refile(self.dir, "Argynnis hydaspe", "Speyeria hydaspe")

    def test_the_months_layout_is_kept(self):
        """``bird_seasons_master.json`` writes its months on one line."""
        text = ('[\n {\n  "scientific_name": "x",\n  "months": [5, 6, 7]\n }\n]\n')
        path = self._p("seasons.json")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        data, layout = ra.read(path)
        ra.write(path, data, layout)
        self.assertEqual(self._text("seasons.json"), text)


class TheCatalogue(unittest.TestCase):
    """F333 as shipped: the fritillaries under one genus, each once."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ra.DATA, ra.FAUNA), encoding="utf-8") as fh:
            cls.fauna = json.load(fh)

    def test_a_re_filed_name_never_comes_back(self):
        """A data pass re-run under the names of the day (curate_new_fauna's
        tables still say *Argynnis*) would bring the old row back."""
        names = {r["scientific_name"] for r in self.fauna}
        for r in self.fauna:
            for old in filter(None, (t.strip() for t in
                                     (r.get("renamed_from") or "").split(","))):
                with self.subTest(old):
                    self.assertNotIn(old, names)

    def test_the_fritillaries_are_speyeria_each_once(self):
        frit = [r for r in self.fauna
                if r["scientific_name"].split()[0] in ("Argynnis", "Speyeria")]
        self.assertFalse([r for r in frit
                          if r["scientific_name"].startswith("Argynnis")])
        names = [r["common_name"] for r in frit]
        self.assertEqual(len(names), len(set(names)), names)
        aphrodite = [r for r in frit
                     if r["scientific_name"] == "Speyeria aphrodite"][0]
        self.assertTrue(aphrodite.get("image_url"),
                        "the photograph was on the Argynnis row")

    def test_every_edge_and_attribute_names_an_animal_the_catalogue_has(self):
        names = {r["scientific_name"] for r in self.fauna}
        with open(os.path.join(ra.DATA, ra.EDGES), encoding="utf-8") as fh:
            edges = [e for e in json.load(fh) if isinstance(e, dict)
                     and e.get("fauna")]
        self.assertFalse({e["fauna"] for e in edges} - names)
        for name in ra.ATTRIBUTES:
            with open(os.path.join(ra.DATA, name), encoding="utf-8") as fh:
                rows = [r for r in json.load(fh) if isinstance(r, dict)
                        and r.get("scientific_name")]
            with self.subTest(name):
                self.assertFalse({r["scientific_name"] for r in rows} - names)


if __name__ == "__main__":
    unittest.main()
