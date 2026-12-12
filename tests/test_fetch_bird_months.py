"""
tests/test_fetch_bird_months.py — the months each bird is recorded near a
region pack and across its province (V4.06), with GBIF replaced: the check on
the drafted bird seasons that the owner runs on a computer that can reach it.
"""

import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import fetch_bird_months as fbm  # noqa: E402

EDMONTON = ("circle", ((53.5461, -113.4938), 50.0))
ALBERTA = ("box", (49.0, 60.0, -120.0, -110.0))
SUMMER = [0, 0, 0, 2, 40, 60, 70, 50, 20, 1, 0, 0]
ALL_YEAR = [100] * 12
BASE = [1000] * 12


class _Failed(Exception):
    pass


class _Throttle:
    sleep = 0.0

    def wait(self):
        pass


def _fake(answers):
    """A stand-in for the seeder's GBIF machinery: ``answers`` maps a
    scientific name (or ``"Aves"`` for the baseline) to twelve counts, or to
    an exception to raise."""
    asked = []

    def get_json(url, timeout, throttle):
        q = parse_qs(urlparse(url).query)
        asked.append(q)
        key = q["scientificName"][0] if "scientificName" in q else "Aves"
        got = answers[key]
        if isinstance(got, Exception):
            raise got
        return {"count": sum(got), "results": [], "facets": [
            {"field": "MONTH", "counts": [{"name": str(m + 1), "count": n}
                                          for m, n in enumerate(got) if n]}]}

    return mock.Mock(_get_json=get_json, _Throttle=_Throttle,
                     FetchFailed=_Failed,
                     GBIF_SEARCH="https://api.gbif.org/v1/occurrence/search"), asked


class TheQuery(unittest.TestCase):

    def test_a_bird_near_the_pack_by_month(self):
        q = parse_qs(urlparse(fbm.query(EDMONTON, name="Spinus tristis")).query)
        self.assertEqual(q["geoDistance"], ["53.5461,-113.4938,50km"])
        self.assertEqual(q["facet"], ["month"])
        self.assertEqual(q["limit"], ["0"])
        self.assertEqual(q["occurrenceStatus"], ["PRESENT"])
        self.assertNotIn("FOSSIL_SPECIMEN", q["basisOfRecord"])
        self.assertNotIn("LIVING_SPECIMEN", q["basisOfRecord"])

    def test_every_bird_is_the_baseline_and_a_province_is_a_box(self):
        q = parse_qs(urlparse(fbm.query(ALBERTA, taxon_key=fbm.AVES)).query)
        self.assertEqual(q["taxonKey"], ["212"])
        self.assertNotIn("scientificName", q)
        self.assertEqual(q["decimalLatitude"], ["49.0,60.0"])
        self.assertNotIn("geoDistance", q)

    def test_the_places_are_each_pack_and_its_province(self):
        got = dict(fbm.places())
        self.assertEqual(got["edmonton"][0], "circle")
        self.assertEqual(got["AB"][0], "box")

    def test_the_months_are_read_off_the_facet(self):
        mod, _ = _fake({"x": SUMMER})
        self.assertEqual(fbm.months(mod, fbm.query(EDMONTON, name="x"),
                                    _Throttle()), SUMMER)

    def test_records_with_no_months_are_a_failure_not_zeros(self):
        mod = mock.Mock(_get_json=lambda *a: {"count": 12, "facets": []},
                        FetchFailed=_Failed)
        with self.assertRaises(_Failed):
            fbm.months(mod, "u", _Throttle())


class ReadingTheCounts(unittest.TestCase):

    def test_a_summer_bird_is_about_in_summer(self):
        self.assertEqual(fbm.about(SUMMER, BASE), [5, 6, 7, 8, 9])

    def test_its_share_follows_the_bird_not_the_birders(self):
        # Twice the birders in May: the bird's count doubles, its share does not.
        busy_may = list(BASE)
        busy_may[4] *= 2
        doubled = list(ALL_YEAR)
        doubled[4] *= 2
        self.assertEqual(fbm.about(doubled, busy_may), list(range(1, 13)))
        self.assertEqual(len(set(fbm.bar(doubled, busy_may))), 1)

    def test_a_winter_run_wraps_the_year_end(self):
        self.assertEqual(fbm.span([1, 2, 3, 10, 11, 12]), "Oct-Mar")
        self.assertEqual(fbm.span([4, 5, 9, 10]), "Apr-May, Sep-Oct")
        self.assertEqual(fbm.span(range(1, 13)), "all year")

    def test_the_draft_beside_the_records(self):
        blob = {"places": {
            "edmonton": {"where": ["circle", [[53.5, -113.5], 50.0]],
                         "province": "AB", "all": BASE,
                         "birds": {"Spinus tristis": SUMMER,
                                   "Turdus migratorius": ALL_YEAR,
                                   "Lagopus leucura": [0] * 12}},
            "AB": {"where": ["box", [49, 60, -120, -110]], "all": BASE,
                   "birds": {"Lagopus leucura": ALL_YEAR}}}}
        drafts = [
            {"scientific_name": "Spinus tristis", "common_name": "Goldfinch",
             "months": [5, 6, 7, 8, 9]},
            {"scientific_name": "Turdus migratorius", "common_name": "Robin",
             "months": [4, 5, 6, 7, 8, 9, 10]},
            {"scientific_name": "Lagopus leucura", "common_name": "Ptarmigan",
             "months": list(range(1, 13))},
            {"scientific_name": "Pica hudsonia", "common_name": "Magpie",
             "months": list(range(1, 13))}]
        rows = {r[0]: r for r in fbm.compare(blob, drafts)}
        self.assertEqual(rows["Goldfinch"][-1], "agrees")
        self.assertIn("records add Nov-Mar", rows["Robin"][-1])
        self.assertEqual(rows["Ptarmigan"][1], "AB",
                         "none near the pack: the province is read")
        self.assertEqual(rows["Ptarmigan"][-1], "agrees")
        self.assertEqual(rows["Magpie"][-1], "not asked yet")


class TheRun(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="bird_months_")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.out = os.path.join(self.dir, "bird_months.json")
        self.birds = [("Spinus tristis", "American Goldfinch"),
                      ("Pica hudsonia", "Black-billed Magpie")]

    def _run(self, answers, argv=()):
        mod, asked = _fake(answers)
        with mock.patch.object(fbm.near, "gbif", return_value=mod), \
                mock.patch.object(fbm, "OUT", self.out), \
                mock.patch.object(fbm, "birds", return_value=self.birds), \
                mock.patch.object(fbm, "places",
                                  return_value=[("edmonton", EDMONTON)]), \
                redirect_stdout(io.StringIO()) as out:
            fbm.main(list(argv))
        return asked, out.getvalue()

    def test_counts_are_kept_and_a_failure_is_not_twelve_zeros(self):
        self._run({"Aves": BASE, "Spinus tristis": SUMMER,
                   "Pica hudsonia": _Failed("HTTP 503")})
        with open(self.out, encoding="utf-8") as fh:
            place = json.load(fh)["places"]["edmonton"]
        self.assertEqual(place["all"], BASE)
        self.assertEqual(place["birds"], {"Spinus tristis": SUMMER})
        self.assertEqual(place["province"], "AB")
        asked, _ = self._run({"Pica hudsonia": ALL_YEAR})
        self.assertEqual([q.get("scientificName") for q in asked],
                         [["Pica hudsonia"]], "only what was not answered")

    def test_the_probe_writes_nothing(self):
        answers = {name: SUMMER for name, _e in fbm.PROBE}
        answers["Aves"] = BASE
        mod, _ = _fake(answers)
        with mock.patch.object(fbm.near, "gbif", return_value=mod), \
                mock.patch.object(fbm, "OUT", self.out), \
                mock.patch.object(fbm, "places",
                                  return_value=[("edmonton", EDMONTON)]), \
                redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fbm.main(["--probe"]), 0)
        self.assertFalse(os.path.exists(self.out))
        self.assertIn("all birds", out.getvalue())

    def test_compare_needs_no_network(self):
        with mock.patch.object(fbm.near, "gbif",
                               side_effect=AssertionError("no network")), \
                mock.patch.object(fbm, "OUT", self.out), \
                redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fbm.main(["--compare"]), 1)
        self.assertIn("Nothing to compare yet", out.getvalue())

    def test_every_catalogue_bird_has_a_drafted_season(self):
        with open(fbm.SEASONS, encoding="utf-8") as fh:
            drafted = {e["scientific_name"] for e in json.load(fh)}
        self.assertEqual(drafted, {s for s, _c in fbm.birds()})


if __name__ == "__main__":
    unittest.main()
