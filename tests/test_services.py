"""
tests/test_services.py — every outside service is credited, the app says who it
is (FN-5, FN-6; V3.31; docs/homeowner/10-finishing.md §4), and the promise about
what leaves the computer is the owner's and names everyone it goes to (F423,
V5.06). That each public page says the same words is
tests/test_public_pages.py's.
"""

import glob
import html
import os
import re
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tests._support import temp_db  # noqa: E402

temp_db()                               # the list of sources counts the plants

from src import services  # noqa: E402

_HOST = re.compile(r"https?://([A-Za-z0-9.-]+)")


def _code_hosts() -> dict:
    """``{host: [file]}`` for every URL in ``src/`` and the map's scripts."""
    out: dict = {}
    roots = [os.path.join(ROOT, "src"), os.path.join(ROOT, "html", "map")]
    for root in roots:
        for dirpath, _dirs, files in os.walk(root):
            if "__pycache__" in dirpath:
                continue
            for name in files:
                if not name.endswith((".py", ".js")):
                    continue
                path = os.path.join(dirpath, name)
                with open(path, encoding="utf-8") as fh:
                    for host in _HOST.findall(fh.read()):
                        out.setdefault(host.rstrip("."), []).append(
                            os.path.relpath(path, ROOT))
    html_map = os.path.join(ROOT, "html", "map.html")
    with open(html_map, encoding="utf-8") as fh:
        for host in _HOST.findall(fh.read()):
            out.setdefault(host, []).append("html/map.html")
    return out


class EveryServiceIsCredited(unittest.TestCase):

    def test_every_host_in_the_code_is_a_service_or_said_why_not(self):
        known = services.hosts() | set(services.NOT_ASKED)
        missing = {h: f for h, f in _code_hosts().items()
                   if h not in known
                   and not any(h.startswith(k) for k in known)}
        self.assertEqual(missing, {}, "credit it in src/services.py, or say "
                                      "in NOT_ASKED why the app never asks it")

    def test_each_service_says_what_it_is_sent(self):
        for s in services.SERVICES:
            self.assertTrue(s.used_for and s.sent, s.name)

    def test_the_credits_providers_ask_for(self):
        """Help › Data sources prints each service's ``credit`` as it stands
        (``data_sources_flow``)."""
        text = " ".join(s.credit for s in services.SERVICES if s.credit)
        for words in ("Weather data by Open-Meteo.com",
                      "© OpenStreetMap contributors", "SoilGrids by ISRIC"):
            self.assertIn(words, text)


class ThePrivacyWords(unittest.TestCase):

    def test_what_they_promise(self):
        for words in ("address you type", "no analytics", "location removed"):
            self.assertIn(words, services.PRIVACY)

    def test_they_name_everyone_who_is_sent_something(self):
        for s in services.SERVICES:
            with self.subTest(s.name):
                if s.said_as:
                    self.assertIn(s.said_as, services.PRIVACY)
                else:
                    self.assertTrue(
                        s.sent.startswith("nothing about you"),
                        "say in said_as what the privacy words call it; if "
                        "they do not name it, the owner has to approve that")

    def test_who_measures_the_ground_and_who_a_scan_asks(self):
        """V5.09: the words of V5.06 left out two the app asks a second thing:
        Open-Meteo, for the height of the ground (every pin), and Esri, for
        the satellite photo a scan tells the evergreens from."""
        said = [s.lstrip("- ") for s in
                services.PRIVACY.replace("**", "").splitlines()]
        ground = [s for s in said if "the height of its ground" in s]
        scan = [s for s in said if s.startswith("Scan this area")]
        self.assertEqual((len(ground), len(scan)), (1, 1))
        for name in ("City of Edmonton", "Natural Resources Canada",
                     "Open-Meteo"):
            self.assertIn(name, ground[0])
        for name in ("OpenFreeMap", "Overpass", "Meta's canopy map",
                     "Esri's satellite photos"):
            self.assertIn(name, scan[0])

    def test_a_word_changes_only_with_the_owners_yes(self):
        """The words as they stand are quoted in a note of the owner's."""
        words = " ".join(
            f"**{services.PRIVACY_TITLE}.** {services.PRIVACY}".split())
        notes = []
        for path in glob.glob(os.path.join(ROOT, "docs", "feedback", "*.txt")):
            with open(path, encoding="utf-8") as fh:
                notes.append(" ".join(fh.read().split()))
        self.assertTrue(any(words in note for note in notes),
                        "services.PRIVACY is the owner's promise: ask them, "
                        "and keep their answer in docs/feedback/")

    def test_a_window_shows_them_with_their_bold(self):
        shown = services.privacy_html()
        for words in ("What leaves your computer.", "Scan this area",
                      "Check for Updates"):
            self.assertIn(f"<b>{words}</b>", shown)
        self.assertEqual(shown.count("<li>"), services.PRIVACY.count("\n- "))

        def said(text):
            return re.sub(r"\s+", "", text)
        self.assertEqual(
            said(html.unescape(re.sub("<[^>]+>", "", shown))),
            said(f"{services.PRIVACY_TITLE}. " + re.sub(
                "(?m)^- ", "", services.PRIVACY.replace("**", ""))))

    def test_about_and_the_list_of_sources_show_them(self):
        try:
            from src import data_sources_flow
            from src.controllers import update_flow
        except ImportError as exc:
            self.skipTest(f"needs PyQt6: {exc}")
        self.assertIn(services.privacy_html(), data_sources_flow._body_html())
        with mock.patch.object(update_flow.QMessageBox, "information") as box:
            update_flow.UpdateFlowController(None)._on_about()
        self.assertIn(services.privacy_html(), box.call_args.args[2])


class TheAppSaysWhoItIs(unittest.TestCase):
    """FN-6: one identity, with the version, on every request."""

    def test_one_user_agent(self):
        from src import http_utils
        ua = http_utils.user_agent()
        self.assertTrue(ua.startswith("PrairieCrocus/"), ua)
        self.assertIn(http_utils.APP_URL, ua)
        for name in ("osm_features", "tree_detect", "canopy_tiff",
                     "soil_downloader", "terrain_downloader", "image_cache"):
            mod = __import__(f"src.{name}", fromlist=["_USER_AGENT"])
            self.assertEqual(mod._USER_AGENT, http_utils._USER_AGENT, name)

    def test_no_old_identity_left(self):
        for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "src")):
            if "__pycache__" in dirpath:
                continue
            for name in files:
                if name.endswith(".py") and name != "http_utils.py":
                    with open(os.path.join(dirpath, name),
                              encoding="utf-8") as fh:
                        said = fh.read()
                    self.assertNotIn("PermaDesign/1.0", said, name)
                    self.assertNotIn('"User-Agent": "', said, name)

    def test_the_address_search_is_asked_once_per_query(self):
        from unittest import mock
        from src import property_data
        property_data.clear_geocode_cache()
        reply = [{"display_name": "10423 81 Ave NW, Edmonton, Alberta",
                  "lat": "53.52", "lon": "-113.50",
                  "address": {"state": "Alberta"}}]
        with mock.patch.object(property_data, "_http_get_json",
                               return_value=reply) as get:
            property_data.geocode_address("10423 81 Ave")
            property_data.geocode_address("10423 81 Ave")
        self.assertEqual(get.call_count, 1)
        property_data.clear_geocode_cache()


if __name__ == "__main__":
    unittest.main()
