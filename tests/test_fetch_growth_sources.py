"""
tests/test_fetch_growth_sources.py — the growth-rate fetch script (V4.19,
F326), offline.

**These fixtures are the session's assumption of the USDA's answers**, not a
real answer: the addresses were written from memory where they could not be
reached (the script's docstring). The tests hold the script's own logic (the
names matched, a failure never written down, a stopped run carrying on); the
owner's ``--probe`` output is what checks the shapes, and these fixtures are
to be replaced by a real answer when it comes back.
"""

import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "scripts"))

import fetch_growth_sources as G  # noqa: E402

CHECKLIST = (
    '"Symbol","Synonym Symbol","Scientific Name with Author",'
    '"Common Name","Family"\n'
    '"QUMA2","","Quercus macrocarpa Michx.","bur oak","Fagaceae"\n'
    '"POTR5","","Populus tremuloides Michx.","quaking aspen","Salicaceae"\n'
    '"ANGE","","Andropogon gerardii Vitman","big bluestem","Poaceae"\n'
    '"ANGE","ANGE3","Andropogon gerardi Vitman","","Poaceae"\n'
    '"SYLA6","","Symphyotrichum laeve (L.) Á. Löve & D. Löve","smooth blue '
    'aster","Asteraceae"\n'
    '"ASLA","SYLA6x","Aster laevis L.","","Asteraceae"\n')


def _usda(answers, asked=None):
    """A fake ``get``: the URL's answer, as bytes, or FetchFailed."""
    def get(url):
        if asked is not None:
            asked.append(url)
        if url not in answers:
            raise G.FetchFailed(f"{url}: refused")
        a = answers[url]
        return a if isinstance(a, bytes) else json.dumps(a).encode()
    return get


OAK = {G.PROFILE_URL.format("QUMA2"): {"Id": 101, "Symbol": "QUMA2"},
       G.CHARACTERISTICS_URL.format(101): [
           {"PlantCharacteristicName": "Growth Rate",
            "PlantCharacteristicValue": "Slow"},
           {"PlantCharacteristicName": "Lifespan",
            "PlantCharacteristicValue": "Long"},
           {"PlantCharacteristicName": "Height, Mature (feet)",
            "PlantCharacteristicValue": "80.0"}]}


class TheNames(unittest.TestCase):

    def test_a_binomial_without_its_author(self):
        self.assertEqual(G.binomial("Quercus macrocarpa Michx."),
                         "quercus macrocarpa")
        self.assertEqual(G.binomial("Mentha × piperita L."), "mentha xpiperita")
        self.assertEqual(G.binomial("Carex"), "carex")

    def test_the_checklist_finds_accepted_names_and_synonyms(self):
        symbols = G.read_checklist(CHECKLIST)
        self.assertEqual(symbols["quercus macrocarpa"], "QUMA2")
        self.assertEqual(symbols["andropogon gerardii"], "ANGE")
        self.assertEqual(symbols["andropogon gerardi"], "ANGE",
                         "a synonym leads to the accepted plant")
        self.assertEqual(symbols["aster laevis"], "ASLA")

    def test_a_checklist_without_its_columns_says_so(self):
        with self.assertRaises(G.ChecklistUnreadable):
            G.read_checklist("a,b\n1,2\n")

    def test_a_web_page_is_not_a_checklist(self):
        """The owner's second probe: the address served the site's page."""
        with self.assertRaises(G.ChecklistUnreadable) as caught:
            G.read_checklist("<!doctype html>\n<html><body></body></html>")
        self.assertIn("web page", str(caught.exception))

    def test_a_bad_download_is_never_cached_and_a_bad_cache_is_dropped(self):
        tmp = tempfile.mkdtemp()
        cache = os.path.join(tmp, "plantlst.txt")
        old = G.CHECKLIST_CACHE
        G.CHECKLIST_CACHE = cache
        try:
            with open(cache, "w", encoding="utf-8") as f:
                f.write("<!doctype html>")
            page = _usda({G.CHECKLIST_URL: b"<!doctype html><html>"})
            with self.assertRaises(G.ChecklistUnreadable):
                G.checklist(get=page)
            self.assertFalse(os.path.exists(cache))
            good = _usda({G.CHECKLIST_URL: CHECKLIST.encode()})
            self.assertEqual(G.checklist(get=good)["quercus macrocarpa"],
                             "QUMA2")
            self.assertTrue(os.path.exists(cache))
        finally:
            G.CHECKLIST_CACHE = old

    def test_the_probe_can_go_on_without_the_checklist(self):
        for name, _ in G.PROBE:
            self.assertIn(G.binomial(name), G.PROBE_SYMBOLS)


class WhatItAsksFor(unittest.TestCase):

    def test_json_only_from_the_json_service(self):
        """The owner's first probe: the checklist asked for as JSON was 406."""
        self.assertEqual(G.accept_for(G.PROFILE_URL.format("QUMA2")),
                         "application/json")
        self.assertNotIn("json", G.accept_for(G.CHECKLIST_URL))


class OnePlant(unittest.TestCase):

    def test_found_with_its_characteristics(self):
        got = G.ask("Quercus macrocarpa", G.read_checklist(CHECKLIST),
                    _usda(OAK))
        self.assertEqual((got["status"], got["symbol"], got["id"]),
                         ("ok", "QUMA2", 101))
        self.assertEqual(G.value(got, "growth rate"), "Slow")
        self.assertEqual(G.value(got, "Lifespan"), "Long")

    def test_not_in_the_usda_asks_nothing(self):
        asked = []
        got = G.ask("Penstemon albidus", G.read_checklist(CHECKLIST),
                    _usda({}, asked))
        self.assertEqual((got, asked), ({"status": "not_in_usda"}, []))

    def test_a_profile_with_no_id_is_a_failure_not_an_absence(self):
        with self.assertRaises(G.FetchFailed):
            G.ask("Quercus macrocarpa", G.read_checklist(CHECKLIST),
                  _usda({G.PROFILE_URL.format("QUMA2"): {"Nope": 1}}))

    def test_a_page_that_is_not_json_says_how_it_began(self):
        with self.assertRaises(G.FetchFailed) as caught:
            G.ask("Quercus macrocarpa", G.read_checklist(CHECKLIST),
                  _usda({G.PROFILE_URL.format("QUMA2"): b"<html>moved"}))
        self.assertIn("<html>moved", str(caught.exception))

    def test_other_likely_shapes_are_read_too(self):
        self.assertEqual(G.characteristics_of(
            {"Characteristics": [{"name": "Growth Rate", "value": "Rapid"}]}),
            [["Growth Rate", "Rapid"]])
        self.assertEqual(G.characteristics_of(None), [])


class TheRun(unittest.TestCase):

    def setUp(self):
        self.out = os.path.join(tempfile.mkdtemp(), "growth.json")
        self.symbols = G.read_checklist(CHECKLIST)

    def test_a_failure_is_asked_again_and_a_stop_carries_on(self):
        blob = G.load(self.out)
        said = []
        got = G.run(["Quercus macrocarpa", "Populus tremuloides",
                     "Penstemon albidus"], self.symbols, blob,
                    get=_usda(OAK), out=self.out, say=said.append)
        self.assertEqual(got, {"asked": 2, "failed": 1})
        saved = G.load(self.out)
        self.assertEqual(sorted(saved["plants"]),
                         ["Penstemon albidus", "Quercus macrocarpa"],
                         "the aspen failed: not written down")
        self.assertEqual(saved["source"], G.SOURCE)
        asked = []
        G.run(["Quercus macrocarpa", "Populus tremuloides"], self.symbols,
              saved, get=_usda(OAK, asked), out=self.out, say=said.append)
        self.assertTrue(all("POTR5" in u for u in asked),
                        "only what is missing is asked again")

    def test_compare_reads_the_file_and_no_network(self):
        blob = {"plants": {"Quercus macrocarpa": G.ask(
            "Quercus macrocarpa", self.symbols, _usda(OAK))}}
        lines = []
        G.compare(blob, say=lines.append)
        oak = next(l for l in lines if l.startswith("Quercus macrocarpa"))
        self.assertIn("rate Slow", oak)
        self.assertIn("life Long", oak)
        self.assertIn("1 found", lines[-1])

    def test_the_probe_writes_a_file_to_send_and_no_growth_data(self):
        lines = []
        probe_out = os.path.join(os.path.dirname(self.out), "probe.txt")
        G.probe(self.symbols, _usda(OAK), say=lines.append, out=probe_out)
        text = "\n".join(lines)
        self.assertIn("Growth Rate: Slow", text)
        self.assertIn("FAILED", text, "the aspen's refusal is shown")
        self.assertIn("No growth data was written", text)
        self.assertFalse(os.path.exists(self.out))
        with open(probe_out, encoding="utf-8") as f:
            self.assertIn("Growth Rate: Slow", f.read())


class SpellingAndCultivars(unittest.TestCase):
    """The owner's fourth probe: our *gerardi* is the USDA's *gerardii*, and
    each row names its cultivar."""

    def test_an_i_ending_finds_its_ii_and_back(self):
        symbols = G.read_checklist(CHECKLIST)
        self.assertEqual(G.symbol_for("Andropogon gerardi", {
            "andropogon gerardii": "ANGE"}), "ANGE")
        self.assertEqual(G.symbol_for("Andropogon gerardii", {
            "andropogon gerardi": "ANGE"}), "ANGE")
        self.assertIsNone(G.symbol_for("Penstemon albidus", symbols))

    def test_the_species_rows_win_and_cultivars_are_kept_apart(self):
        rows = [{"CultivarName": "", "PlantCharacteristicName": "Height, "
                 "Mature (feet)", "PlantCharacteristicValue": "6.0"},
                {"CultivarName": "Kaw", "PlantCharacteristicName": "Height, "
                 "Mature (feet)", "PlantCharacteristicValue": "7.0"}]
        got = G.ask("Andropogon gerardi", {"andropogon gerardii": "ANGE"},
                    _usda({G.PROFILE_URL.format("ANGE"): {"Id": 7},
                           G.CHARACTERISTICS_URL.format(7): rows}))
        self.assertEqual(G.value(got, "Height, Mature (feet)"), "6.0")
        self.assertEqual(got["cultivars"], ["Kaw"])
        self.assertEqual(got["cultivar_characteristics"],
                         [["Height, Mature (feet)", "7.0"]])


class RepeatedRecords(unittest.TestCase):
    """The owner's third probe: big bluestem's 79 characteristics came back
    about ten times over, its mature height differing between them."""

    def test_a_repeat_is_kept_once_and_a_spread_is_kept_whole(self):
        rows = []
        for h in ("6.0", "6.0", "6.5", "7.0"):
            rows += [{"PlantCharacteristicName": "Growth Rate",
                      "PlantCharacteristicValue": "Moderate"},
                     {"PlantCharacteristicName": "Height, Mature (feet)",
                      "PlantCharacteristicValue": h}]
        got = G.ask("Andropogon gerardii", G.read_checklist(CHECKLIST),
                    _usda({G.PROFILE_URL.format("ANGE"): {"Id": 7},
                           G.CHARACTERISTICS_URL.format(7): rows}))
        self.assertEqual(got["rows"], 8)
        self.assertEqual(G.value(got, "Growth Rate"), "Moderate")
        self.assertEqual(G.value(got, "Height, Mature (feet)"), "6.0/6.5/7.0")
        self.assertIn("PlantCharacteristicName", got["row_keys"])

if __name__ == "__main__":
    unittest.main()
