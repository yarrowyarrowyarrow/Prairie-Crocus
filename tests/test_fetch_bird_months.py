"""
tests/test_fetch_bird_months.py — the months each bird is recorded near a
region pack and across its province (V4.06), with GBIF replaced: the check on
the bird seasons that the owner runs on a computer that can reach it.

V4.07 read the owner's first run (``data/fetched/bird_months.json``): a month
is read by the bird's share and its count at once, the province is asked by
its own outline, a bird GBIF may file under a second name is asked under
both, and every season the records can read ships as what they say
(:class:`TheShippedSeasons`).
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
ALBERTA = ("gadm", "CAN.1_1")
SUMMER = [0, 0, 0, 20, 400, 600, 700, 500, 200, 10, 0, 0]
ALL_YEAR = [100] * 12
BASE = [1000] * 12

#: The owner's first run, near Edmonton: all birds, and four birds whose
#: months the reading was set on (V4.07).
NEAR_ALL = [72081, 68032, 87381, 224604, 440263, 243371,
            157808, 182070, 154944, 114531, 67392, 64058]
ROBIN = [605, 354, 707, 7528, 14983, 8944, 5627, 4483, 5439, 3071, 463, 488]
HUMMINGBIRD = [0, 0, 0, 0, 328, 528, 556, 1276, 53, 1, 0, 0]
GROUSE = [223, 172, 146, 666, 934, 349, 73, 95, 287, 452, 277, 228]
BOHEMIAN = [2583, 2888, 3600, 3337, 307, 42, 22, 39, 49, 242, 637, 1556]


class _Failed(Exception):
    pass


class _Throttle:
    sleep = 0.0

    def wait(self):
        pass


def _species(key, accepted=None, species=None):
    """A GBIF match answer as GBIF gives it: an exact species, a synonym
    when ``accepted``, its ``speciesKey`` the species the name is in
    (``species``, when the accepted name is below a species)."""
    out = {"matchType": "EXACT", "usageKey": key, "rank": "SPECIES",
           "status": "SYNONYM" if accepted else "ACCEPTED",
           "speciesKey": species or accepted or key}
    if accepted:
        out["acceptedUsageKey"] = accepted
    return out


def _fake(answers, matches=None):
    """A stand-in for the seeder's GBIF machinery: ``answers`` maps a
    scientific name (``"Aves"`` for the baseline, ``"key:N"`` for a taxon
    key) to twelve counts, or to an exception to raise; ``matches`` maps a
    name to GBIF's species-match answer."""
    asked = []
    matches = matches or {}

    def get_json(url, timeout, throttle):
        u = urlparse(url)
        q = parse_qs(u.query)
        asked.append(q)
        if u.path.endswith("/species/match"):
            return matches.get(q["name"][0], {"matchType": "NONE"})
        if "scientificName" in q:
            key = q["scientificName"][0]
        elif q.get("taxonKey") == [str(fbm.AVES)]:
            key = "Aves"
        else:
            key = "key:" + q["taxonKey"][0]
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

    def test_a_province_is_its_own_outline_not_a_box(self):
        """V4.06 asked a box, 49-60 N by 110-120 W, which takes in the BC
        interior west of the divide. GBIF files every record under the GADM
        areas it falls in; Alberta is CAN.1_1."""
        q = parse_qs(urlparse(fbm.query(ALBERTA, taxon_key=fbm.AVES)).query)
        self.assertEqual(q["taxonKey"], ["212"])
        self.assertEqual(q["gadmGid"], ["CAN.1_1"])
        self.assertNotIn("decimalLatitude", q)
        self.assertNotIn("geoDistance", q)
        self.assertNotIn("scientificName", q)

    def test_the_places_are_each_pack_and_its_province(self):
        got = dict(fbm.places())
        self.assertEqual(got["edmonton"][0], "circle")
        self.assertEqual(got["AB"], ("gadm", "CAN.1_1"))

    def test_the_months_are_read_off_the_facet(self):
        mod, _ = _fake({"x": SUMMER})
        self.assertEqual(fbm.months(mod, fbm.query(EDMONTON, name="x"),
                                    _Throttle()), SUMMER)

    def test_records_with_no_months_are_a_failure_not_zeros(self):
        mod = mock.Mock(_get_json=lambda *a: {"count": 12, "facets": []},
                        FetchFailed=_Failed)
        with self.assertRaises(_Failed):
            fbm.months(mod, "u", _Throttle())

    def test_two_names_for_one_species_are_one_key(self):
        mod, _ = _fake({}, {"Setophaga petechia": _species(1),
                            "Setophaga aestiva": _species(9, accepted=1),
                            "Vireo gilvus": _species(3),
                            "Vireo swainsoni": _species(4)})
        t = _Throttle()
        self.assertEqual(fbm.species_keys(
            mod, ["Setophaga petechia", "Setophaga aestiva"], t), [1])
        self.assertEqual(fbm.species_keys(
            mod, ["Vireo gilvus", "Vireo swainsoni"], t), [3, 4])
        # A name GBIF matches only to its genus is not a species.
        genus, _ = _fake({}, {"Vireo swainsoni": {
            "matchType": "HIGHERRANK", "usageKey": 7, "rank": "GENUS"}})
        self.assertEqual(fbm.match(genus, "Vireo swainsoni", t),
                         (None, "matched only as a genus"))

    def test_a_synonym_of_a_subspecies_is_its_species_once(self):
        """What GBIF answered on 21 December 2026: *Vireo swainsoni* is a
        synonym accepted as the subspecies *Vireo gilvus swainsoni*
        (9086120), inside *Vireo gilvus* (2487446). Its records are already
        in the species' count, so the two names are one species, asked
        once."""
        real = {"Vireo gilvus": _species(2487446),
                "Vireo swainsoni": dict(
                    _species(2487419, accepted=9086120, species=2487446),
                    matchType="FUZZY")}
        mod, _ = _fake({}, real)
        t = _Throttle()
        self.assertEqual(fbm.species_keys(
            mod, ["Vireo gilvus", "Vireo swainsoni"], t), [2487446])
        self.assertEqual(fbm.match(mod, "Vireo swainsoni", t),
                         (2487446, "synonym, spelled differently"))


class ReadingTheCounts(unittest.TestCase):

    def test_a_summer_bird_is_about_in_summer(self):
        self.assertEqual(fbm.about(SUMMER, BASE), [5, 6, 7, 8, 9])

    def test_the_reading_leans_neither_to_may_nor_to_winter(self):
        """A share runs high in winter, when few birds share the records,
        and a count in May, when the birders are out. Read by the share
        alone (V4.06), Edmonton's robins were about in its January."""
        self.assertEqual(fbm.about(ROBIN, NEAR_ALL), list(range(3, 11)))
        self.assertNotIn(1, fbm.about(ROBIN, NEAR_ALL))
        # 328 records in its late May, 53 in a September it leaves early in.
        self.assertEqual(fbm.about(HUMMINGBIRD, NEAR_ALL), [5, 6, 7, 8])
        # A winter bird: in by November, gone in May.
        self.assertEqual(fbm.about(BOHEMIAN, NEAR_ALL), [1, 2, 3, 4, 11, 12])

    def test_a_resident_gone_quiet_is_still_about(self):
        """A grouse's July reads below the line (it stops drumming), but a
        bird recorded every month, its quietest month 8% of its busiest,
        is about all year."""
        r = fbm.readings(GROUSE, NEAR_ALL)
        self.assertLess(r[6], fbm.ABOUT)
        self.assertTrue(fbm.resident(GROUSE))
        self.assertEqual(fbm.about(GROUSE, NEAR_ALL), list(range(1, 13)))
        # Robins winter in Edmonton too, a few: 354 in February is 2% of
        # May's, a summer bird's stragglers, not a resident.
        self.assertFalse(fbm.resident(ROBIN))

    def test_the_bar_says_which_months(self):
        b = fbm.bar(HUMMINGBIRD, NEAR_ALL)
        self.assertEqual(len(b), 12)
        self.assertEqual(b[:4], "....")
        self.assertTrue(all(c >= "1" for c in b[4:8]), b)
        self.assertEqual(b[8], "0", "September is read, and is not about")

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
                                   "Pipilo maculatus": [0] * 12,
                                   "Lagopus leucura": [0] * 12}},
            "AB": {"where": ["gadm", "CAN.1_1"], "all": BASE,
                   "birds": {"Pipilo maculatus": ALL_YEAR,
                             "Lagopus leucura": ALL_YEAR}}}}
        drafts = [
            {"scientific_name": "Spinus tristis", "common_name": "Goldfinch",
             "months": [5, 6, 7, 8, 9]},
            {"scientific_name": "Turdus migratorius", "common_name": "Robin",
             "months": [4, 5, 6, 7, 8, 9, 10]},
            {"scientific_name": "Pipilo maculatus", "common_name": "Towhee",
             "months": list(range(1, 13))},
            {"scientific_name": "Lagopus leucura", "common_name": "Ptarmigan",
             "months": list(range(1, 13))},
            {"scientific_name": "Pica hudsonia", "common_name": "Magpie",
             "months": list(range(1, 13))}]
        rows = {r[0]: r for r in fbm.compare(blob, drafts)}
        self.assertEqual(rows["Goldfinch"][-1], "agrees")
        self.assertIn("records add Nov-Mar", rows["Robin"][-1])
        self.assertEqual(rows["Towhee"][1], "AB",
                         "none near the pack: the province is read")
        self.assertEqual(rows["Towhee"][-1], "agrees")
        # The same counts for a bird recorded when people go to it (V4.47).
        self.assertEqual(rows["Ptarmigan"][1], "AB")
        self.assertEqual(rows["Ptarmigan"][-1], fbm.VISITED)
        self.assertEqual(rows["Magpie"][-1], "not asked yet")

    def test_what_the_records_cannot_read_says_why(self):
        blob = {"places": {
            "edmonton": {"where": ["circle", [[53.5, -113.5], 50.0]],
                         "province": "AB", "all": BASE,
                         "birds": {"Setophaga petechia": SUMMER,
                                   "Lagopus leucura": [0] * 12}},
            "AB": {"where": ["box", [49.0, 60.0, -120.0, -110.0]],
                   "all": BASE, "birds": {"Lagopus leucura": ALL_YEAR}}}}
        drafts = [
            {"scientific_name": "Setophaga petechia",
             "common_name": "Yellow Warbler", "months": [5, 6, 7, 8, 9]},
            {"scientific_name": "Lagopus leucura", "common_name": "Ptarmigan",
             "months": list(range(1, 13))}]

        def verdicts():
            return {r[0]: r[-1] for r in fbm.compare(blob, drafts)}

        got = verdicts()
        self.assertEqual(got["Yellow Warbler"], "asked under one name: run again")
        self.assertEqual(got["Ptarmigan"],
                         "the province was asked as a box: run again")
        blob["places"]["AB"] = {"where": ["gadm", "CAN.1_1"], "all": BASE,
                                "birds": {"Lagopus leucura": [5] * 12}}
        blob["places"]["edmonton"]["asked_as"] = {"Setophaga petechia": {
            "names": fbm.asked_as("Setophaga petechia"), "keys": [1, 2]}}
        got = verdicts()
        self.assertEqual(got["Ptarmigan"], "too few records")
        self.assertEqual(got["Yellow Warbler"], "agrees")
        self.assertTrue(all(v in fbm.UNREAD for v in (
            "too few records", "asked under one name: run again",
            "the province was asked as a box: run again", "not asked yet")))


class TheRun(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="bird_months_")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.out = os.path.join(self.dir, "bird_months.json")
        self.birds = [("Spinus tristis", "American Goldfinch"),
                      ("Pica hudsonia", "Black-billed Magpie")]

    def _run(self, answers, argv=(), matches=None,
             where=(("edmonton", EDMONTON),)):
        mod, asked = _fake(answers, matches)
        with mock.patch.object(fbm.near, "gbif", return_value=mod), \
                mock.patch.object(fbm, "OUT", self.out), \
                mock.patch.object(fbm, "birds", return_value=self.birds), \
                mock.patch.object(fbm, "places", return_value=list(where)), \
                redirect_stdout(io.StringIO()) as out:
            fbm.main(list(argv))
        return asked, out.getvalue()

    def _saved(self, key):
        with open(self.out, encoding="utf-8") as fh:
            return json.load(fh)["places"][key]

    def test_counts_are_kept_and_a_failure_is_not_twelve_zeros(self):
        self._run({"Aves": BASE, "Spinus tristis": SUMMER,
                   "Pica hudsonia": _Failed("HTTP 503")})
        place = self._saved("edmonton")
        self.assertEqual(place["all"], BASE)
        self.assertEqual(place["birds"], {"Spinus tristis": SUMMER})
        self.assertEqual(place["province"], "AB")
        asked, _ = self._run({"Pica hudsonia": ALL_YEAR})
        self.assertEqual([q.get("scientificName") for q in asked],
                         [["Pica hudsonia"]], "only what was not answered")

    def test_a_province_asked_as_a_box_is_asked_again_by_its_outline(self):
        with open(self.out, "w", encoding="utf-8") as fh:
            json.dump({"version": 1, "places": {"AB": {
                "where": ["box", [49.0, 60.0, -120.0, -110.0]], "all": BASE,
                "birds": {"Spinus tristis": SUMMER,
                          "Pica hudsonia": ALL_YEAR}}}}, fh)
        asked, said = self._run({"Aves": BASE, "Spinus tristis": SUMMER,
                                 "Pica hudsonia": ALL_YEAR},
                                where=(("AB", ALBERTA),))
        self.assertEqual(len(asked), 3, "all birds and both birds again")
        self.assertTrue(all(q.get("gadmGid") == ["CAN.1_1"] for q in asked))
        self.assertEqual(self._saved("AB")["where"], ["gadm", "CAN.1_1"])
        self.assertIn("asking again", said)
        # Asked by its outline, it is not asked again.
        asked, _ = self._run({}, where=(("AB", ALBERTA),))
        self.assertEqual(asked, [])

    def test_a_second_name_is_matched_and_each_species_counted_once(self):
        self.birds = [("Setophaga petechia", "Yellow Warbler")]
        split = {"Setophaga petechia": _species(1),
                 "Setophaga aestiva": _species(2)}
        self._run({"Aves": BASE, "key:1": [1] * 12, "key:2": SUMMER},
                  matches=split)
        place = self._saved("edmonton")
        self.assertEqual(place["birds"]["Setophaga petechia"],
                         [n + 1 for n in SUMMER])
        self.assertEqual(place["asked_as"]["Setophaga petechia"],
                         {"names": ["Setophaga petechia", "Setophaga aestiva"],
                          "keys": [1, 2]})
        # GBIF counting the two names as one species: asked once.
        os.remove(self.out)
        same = {"Setophaga petechia": _species(1),
                "Setophaga aestiva": _species(9, accepted=1)}
        asked, _ = self._run({"Aves": BASE, "key:1": SUMMER}, matches=same)
        keys = [q["taxonKey"] for q in asked
                if q.get("taxonKey") and q["taxonKey"] != ["212"]]
        self.assertEqual(keys, [["1"]])
        self.assertEqual(self._saved("edmonton")["birds"]["Setophaga petechia"],
                         SUMMER)

    def test_a_bird_asked_under_one_name_is_asked_again(self):
        """The first run asked the Yellow Warbler under one name; the next
        asks it under both, and nothing else near the pack."""
        self.birds = [("Setophaga petechia", "Yellow Warbler"),
                      ("Pica hudsonia", "Black-billed Magpie")]
        with open(self.out, "w", encoding="utf-8") as fh:
            json.dump({"version": 1, "places": {"edmonton": {
                "where": fbm.stored(EDMONTON), "province": "AB", "all": BASE,
                "birds": {"Setophaga petechia": [5] * 12,
                          "Pica hudsonia": ALL_YEAR}}}}, fh)
        asked, _ = self._run({"key:1": SUMMER, "key:2": SUMMER},
                             matches={"Setophaga petechia": _species(1),
                                      "Setophaga aestiva": _species(2)})
        self.assertNotIn(["Pica hudsonia"],
                         [q.get("scientificName") for q in asked])
        self.assertEqual(self._saved("edmonton")["birds"]["Setophaga petechia"],
                         [2 * n for n in SUMMER])

    def test_the_probe_writes_nothing(self):
        answers = {name: SUMMER for name, _e in fbm.PROBE}
        answers["Aves"] = BASE
        mod, _ = _fake(answers, {"Setophaga aestiva": _species(2)})
        with mock.patch.object(fbm.near, "gbif", return_value=mod), \
                mock.patch.object(fbm, "OUT", self.out), \
                mock.patch.object(fbm, "places",
                                  return_value=[("edmonton", EDMONTON),
                                                ("AB", ALBERTA)]), \
                redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fbm.main(["--probe"]), 0)
        self.assertFalse(os.path.exists(self.out))
        said = out.getvalue()
        self.assertIn("all birds", said)
        self.assertIn("AB by its outline (CAN.1_1): 12000 bird records", said)
        self.assertIn("GBIF species 2 (accepted)", said)
        self.assertIn("not matched", said)

    def test_compare_needs_no_network(self):
        with mock.patch.object(fbm.near, "gbif",
                               side_effect=AssertionError("no network")), \
                mock.patch.object(fbm, "OUT", self.out), \
                redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fbm.main(["--compare"]), 1)
        self.assertIn("Nothing to compare yet", out.getvalue())

    def test_every_catalogue_bird_has_a_season(self):
        with open(fbm.SEASONS, encoding="utf-8") as fh:
            drafted = {e["scientific_name"] for e in json.load(fh)}
        self.assertEqual(drafted, {s for s, _c in fbm.birds()})


class TheShippedSeasons(unittest.TestCase):
    """``data/bird_seasons_master.json`` against the owner's run,
    ``data/fetched/bird_months.json`` (V4.07): every season the records can
    read is what they say, marked verified, its source the records; one they
    cannot read yet stays a draft, never marked from the records."""

    def test_every_season_the_records_read_is_theirs(self):
        with open(fbm.SEASONS, encoding="utf-8") as fh:
            seasons = json.load(fh)
        with open(fbm.OUT, encoding="utf-8") as fh:
            blob = json.load(fh)
        verdict = {r[0]: r[-1] for r in fbm.compare(blob, seasons)}
        read = 0
        for e in seasons:
            with self.subTest(e["common_name"]):
                said = verdict[e["common_name"]]
                if said in fbm.UNREAD or said == "no records":
                    self.assertFalse(e["verified"])
                    self.assertEqual(e["season_source"], "draft")
                    continue
                read += 1
                self.assertEqual(said, "agrees")
                self.assertTrue(e["verified"])
                self.assertEqual(e["season_source"], "records")
                self.assertIn("data/fetched/bird_months.json",
                              e["season_citation"])
        self.assertGreaterEqual(read, 46, "the two runs read 46 birds")

    def test_a_bird_recorded_when_people_go_to_it_stays_a_draft(self):
        """The ptarmigans' records follow the hikers (V4.47): the second run
        counted 1,328 White-tailed Ptarmigan records in Alberta, most in July
        and August. However many there are, they never verify a season."""
        with open(fbm.SEASONS, encoding="utf-8") as fh:
            seasons = {e["scientific_name"]: e for e in json.load(fh)}
        with open(fbm.OUT, encoding="utf-8") as fh:
            blob = json.load(fh)
        verdict = {r[0]: r[-1] for r in fbm.compare(blob, list(
            seasons.values()))}
        self.assertEqual(verdict["White-tailed Ptarmigan"], fbm.VISITED)
        for sci in fbm.RECORDED_WHEN_VISITED:
            with self.subTest(sci):
                self.assertFalse(seasons[sci]["verified"])
                self.assertEqual(seasons[sci]["months"], list(range(1, 13)))
        # Without the list, the same counts would have read as a season.
        e = seasons["Lagopus leucura"]
        counts = blob["places"]["AB"]["birds"]["Lagopus leucura"]
        self.assertNotEqual(fbm.about(counts, blob["places"]["AB"]["all"]),
                            e["months"])


if __name__ == "__main__":
    unittest.main()
