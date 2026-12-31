"""
tests/test_image_cache.py

I1 — the local flora/fauna image cache/resolver. Stdlib-only (no Qt, no real
network): the fetch path is exercised against a ``file://`` URL so it runs
offline, and the schema test confirms plants/fauna carry the image columns.
"""

import http.client
import io
import json
import os
import socket
import sys
import tempfile
import threading
import time
import unittest
import pathlib
import urllib.error
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.db.plants as _plants_mod  # noqa: E402
import src.image_cache as ic         # noqa: E402

# A 1x1 PNG (valid header + minimal body).
_PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00"
        b"\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82")


class TestImageCache(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_imgcache_")
        # Redirect the cache into a temp user-data dir.
        cls._orig = _plants_mod._user_data_dir
        _plants_mod._user_data_dir = lambda: pathlib.Path(cls._tmp)

    @classmethod
    def tearDownClass(cls):
        _plants_mod._user_data_dir = cls._orig

    def test_cache_dir_created(self):
        d = ic._cache_dir()
        self.assertTrue(os.path.isdir(str(d)))

    def test_local_file_resolves_directly(self):
        f = os.path.join(self._tmp, "local.png")
        with open(f, "wb") as fh:
            fh.write(_PNG)
        self.assertEqual(ic.get_cached_image(f), f)
        self.assertEqual(ic.resolve_image(f), f)

    def test_absent_and_empty(self):
        self.assertIsNone(ic.get_cached_image(""))
        self.assertIsNone(ic.get_cached_image("https://example.invalid/x.jpg"))
        self.assertIsNone(
            ic.resolve_image("https://example.invalid/x.jpg",
                             fetch_if_missing=False))

    def test_fetch_caches_and_records_attribution(self):
        # Serve the PNG from a file:// URL so the fetch path runs offline.
        src_png = os.path.join(self._tmp, "src.png")
        with open(src_png, "wb") as fh:
            fh.write(_PNG)
        url = pathlib.Path(src_png).as_uri()   # file:///...

        path = ic.fetch_and_cache_image(
            url, attribution="© Tester, CC0", license_str="CC0")
        self.assertIsNotNone(path)
        self.assertTrue(os.path.exists(path))
        # cached on a second call (no re-fetch needed)
        self.assertEqual(ic.get_cached_image(url), path)
        # attribution/license travel with the cached file
        meta = ic._load_meta().get(url)
        self.assertEqual(meta["attribution"], "© Tester, CC0")
        self.assertEqual(meta["license"], "CC0")


class TestAConnectionThatHangs(unittest.TestCase):
    """One photograph in some thousands hung for the whole ten seconds, and
    stayed a drawing for a minute after, where asking again at once took a
    fifth of a second (V5.10)."""

    HUNG = urllib.error.URLError(TimeoutError("the handshake timed out"))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="permadesign_imghang_")
        self.addCleanup(tmp.cleanup)
        redirected = mock.patch.object(_plants_mod, "_user_data_dir",
                                       lambda: pathlib.Path(tmp.name))
        redirected.start()
        self.addCleanup(redirected.stop)

    def _asked(self, *answers, url="https://x/1.png"):
        """``(what came, how long each ask waited)``."""
        waits, left = [], list(answers)

        def urlopen(_request, timeout):
            waits.append(timeout)
            answer = left.pop(0)
            if isinstance(answer, Exception):
                raise answer
            answer.headers = {"Content-Type": "image/png"}
            return answer
        with mock.patch("src.image_cache.urllib.request.urlopen", urlopen):
            return ic.resolve_image(url), waits

    def test_it_is_asked_once_more_and_comes(self):
        class Dropped(io.BytesIO):
            def read(self, *_):
                raise http.client.IncompleteRead(b"half of it")
        for name, first in (("hung", self.HUNG), ("dropped", Dropped())):
            with self.subTest(name):
                came, waits = self._asked(first, io.BytesIO(_PNG),
                                          url=f"https://x/{name}.png")
                self.assertTrue(came and os.path.exists(came))
                self.assertEqual(waits, list(ic.WAITS))

    def test_once_more_and_no_oftener(self):
        came, waits = self._asked(self.HUNG, TimeoutError("again"))
        self.assertIsNone(came)
        self.assertEqual(len(waits), 2)

    def test_where_nothing_answers_it_is_not_asked_again(self):
        """The store has eight addresses and each is waited for, so on a
        network where none answers the first try alone is half a minute."""
        with mock.patch("src.image_cache.time.monotonic",
                        side_effect=(0.0, 0.0, 32.0)):
            came, waits = self._asked(self.HUNG)
        self.assertEqual((came, len(waits)), (None, 1))

    def test_offline_or_refused_it_is_asked_once(self):
        for why in (urllib.error.URLError(socket.gaierror(-2, "no such name")),
                    urllib.error.HTTPError("https://x/1.png", 404, "gone",
                                           {}, None)):
            came, waits = self._asked(why)
            self.assertEqual((came, len(waits)), (None, 1), why)


class TestFetchedInTheBackground(unittest.TestCase):
    """``Fetches``: four at a time, the latest asked for first, and never a
    reason for the app to stay open (V5.10)."""

    def setUp(self):
        self.fetches = ic.Fetches()
        self.asked, self.came = [], []
        self.gate = threading.Event()
        self.addCleanup(self.gate.set)

    def _start(self, urls, resolve=None):
        def held(url, *_):
            self.asked.append(url)
            self.gate.wait(20)
            return f"/here/{url}"
        patched = mock.patch("src.image_cache.resolve_image", resolve or held)
        patched.start()
        self.addCleanup(patched.stop)
        for url in urls:
            self.fetches.ask(url, "", "", self.came.append)

    def _until(self, true):
        for _ in range(2000):
            if true():
                return
            time.sleep(0.005)
        self.fail("it never happened")

    def test_the_latest_asked_for_comes_first(self):
        """Someone who has scrolled past two hundred waits for the eight they
        are looking at, not for the two hundred."""
        self.fetches.AT_ONCE = 1
        with mock.patch("src.image_cache.time.monotonic") as now:
            now.return_value = 100.0
            self._start(["first"])
            self._until(lambda: self.asked)
            for now.return_value, url in (
                    (101.0, "passed"), (101.05, "passed too"),
                    (105.0, "looked at"), (105.05, "looked at too")):
                self.fetches.ask(url, "", "", self.came.append)
            self.gate.set()
            self._until(lambda: not self.fetches.busy())
        # And one painting's keep the order they were drawn in.
        self.assertEqual(self.asked, ["first", "looked at", "looked at too",
                                      "passed", "passed too"])
        self.assertEqual(self.came, [f"/here/{u}" for u in self.asked])

    def test_four_at_a_time(self):
        self._start([f"p{i}" for i in range(9)])
        self._until(lambda: len(self.asked) == 4)
        time.sleep(0.05)
        self.assertEqual(len(self.asked), 4)
        self.gate.set()
        self._until(lambda: not self.fetches.busy())
        self.assertEqual(len(self.came), 9)

    def test_the_app_closes_without_waiting_for_one(self):
        self._start([f"p{i}" for i in range(9)])
        self._until(lambda: len(self.asked) == 4)
        self.assertTrue(all(t.daemon for t in threading.enumerate()
                            if t.name == "photographs"))
        self.fetches.forget()
        self.gate.set()
        self._until(lambda: not self.fetches.busy())
        self.assertEqual((len(self.asked), self.came), (4, []),
                         "one was fetched, or spoken of, after the app closed")

    def test_one_that_goes_wrong_does_not_stop_the_rest(self):
        def broken(url, *_):
            if url != "last":
                raise OSError("the disk is full")
            return "/here/last"
        with self.assertLogs(ic._log, "WARNING"):
            self._start([f"p{i}" for i in range(6)] + ["last"], broken)
            self._until(lambda: not self.fetches.busy())
        self.assertEqual(self.came.count(None), 6)
        self.assertIn("/here/last", self.came)


class TestCacheKeyAddressing(unittest.TestCase):
    """The key is how a cached photo reaches the 3D viewer without its URL
    leaving the app (src/web_assets.py `/__image`)."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_imgkey_")
        cls._orig = _plants_mod._user_data_dir
        _plants_mod._user_data_dir = lambda: pathlib.Path(cls._tmp)
        src_png = os.path.join(cls._tmp, "keyed.png")
        with open(src_png, "wb") as fh:
            fh.write(_PNG)
        cls.url = pathlib.Path(src_png).as_uri()
        cls.path = ic.fetch_and_cache_image(cls.url, "© Tester", "CC0")

    @classmethod
    def tearDownClass(cls):
        _plants_mod._user_data_dir = cls._orig

    def test_key_round_trips_to_the_cached_file(self):
        self.assertEqual(ic.cached_path_for_key(ic.cache_key(self.url)),
                         self.path)

    def test_key_is_stable_and_opaque(self):
        key = ic.cache_key(self.url)
        self.assertEqual(key, ic.cache_key(self.url))
        self.assertTrue(key.isalnum() and len(key) == 16)
        self.assertNotIn("/", key)

    def test_unknown_or_hostile_keys_resolve_to_nothing(self):
        # Anything that isn't a known cache stem must return None — the route
        # that serves these is the only thing standing between a URL parameter
        # and the filesystem.
        for bad in ("", "nope", "../../etc/passwd", "a/b", "..",
                    os.path.basename(self.path)):
            self.assertIsNone(ic.cached_path_for_key(bad), bad)

    def test_credit_line_needs_no_placeholder_when_half_the_data_is_missing(self):
        self.assertEqual(ic.credit_line("© A", "cc-by"), "© A · cc-by")
        self.assertEqual(ic.credit_line("© A", ""), "© A")
        self.assertEqual(ic.credit_line("", "cc-by"), "cc-by")
        self.assertEqual(ic.credit_line("", ""), "")

    def test_credit_line_does_not_state_the_licence_twice(self):
        """Every seeded iNaturalist attribution already names its licence in
        prose, so pasting the slug after it says the same thing in two
        notations."""
        inat = ("(c) Rob Foster, some rights reserved (CC BY), "
                "uploaded by Rob Foster")
        self.assertEqual(ic.credit_line(inat, "cc-by"), inat)
        for attribution, licence in (
                ("(c) X, some rights reserved (CC BY-SA)", "cc-by-sa"),
                ("(c) X, some rights reserved (CC BY-NC)", "cc-by-nc"),
                ("Public domain, via Wikimedia Commons", "cc0"),
                ("Creative Commons Attribution 4.0", "cc-by")):
            self.assertEqual(ic.credit_line(attribution, licence), attribution)

    def test_a_licence_that_is_not_already_stated_is_still_appended(self):
        """Broad on purpose: a doubled credit is cosmetic, a missing one is a
        licence violation, so anything uncertain keeps the slug."""
        self.assertEqual(ic.credit_line("Photo by A. Person", "cc-by-sa"),
                         "Photo by A. Person · cc-by-sa")
        self.assertEqual(ic.credit_line("© Someone 2019", "GFDL"),
                         "© Someone 2019 · GFDL")


class TestConcurrentMetadataWrites(unittest.TestCase):
    """The index is written from worker threads by four different surfaces.

    Before V2.37 it was read-modify-write with no lock and `open(path, "w")`
    with no atomic replace, which cost two things: warmed entries vanished
    (last writer wins), and a reader arriving mid-write got an unparseable file
    and therefore "no photo" — non-deterministically, for a photo that was in
    fact cached.
    """

    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="permadesign_imgrace_")
        self._orig = _plants_mod._user_data_dir
        _plants_mod._user_data_dir = lambda: pathlib.Path(self._tmp)
        ic._memo = ic._NOTHING_READ

    def tearDown(self):
        _plants_mod._user_data_dir = self._orig
        ic._memo = ic._NOTHING_READ

    def test_concurrent_writers_all_survive(self):
        n = 40
        barrier = threading.Barrier(n)

        def write(i):
            barrier.wait()          # maximise overlap
            ic._remember(f"https://example.invalid/{i}.jpg",
                         {"filename": f"{i}.jpg",
                          "attribution": "© Sigitas Juzėnas", "license": "CC0"})

        threads = [threading.Thread(target=write, args=(i,)) for i in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        ic._memo = ic._NOTHING_READ  # force a real re-read from disk
        meta = ic._load_meta()
        self.assertEqual(len(meta), n,
                         "concurrent writers lost entries — the index is "
                         "still read-modify-write without a lock")

    def test_reader_never_sees_a_torn_index(self):
        """Non-ASCII attributions are what turn a torn read into a crash, so
        write them while a reader hammers the same file."""
        stop = threading.Event()
        failures = []

        def reader():
            while not stop.is_set():
                try:
                    ic._memo = ic._NOTHING_READ  # defeat the memo, hit the file
                    ic._load_meta()
                except Exception as exc:       # noqa: BLE001 — that's the point
                    failures.append(exc)
                    return

        r = threading.Thread(target=reader, daemon=True)
        r.start()
        try:
            for i in range(60):
                ic._remember(f"https://example.invalid/{i}.jpg",
                             {"filename": f"{i}.jpg",
                              "attribution": "© Étienne Lacroix-Carignan, "
                                             "nekatere pravice pridržane",
                              "license": "CC BY-NC"})
        finally:
            stop.set()
            r.join(timeout=5)
        self.assertEqual(failures, [], f"reader saw a torn index: {failures}")

    def test_a_painting_does_not_wait_for_the_disk(self):
        """A list looks up every photograph it paints, and stood still while
        one that had landed was being synced to a slow disk (V5.10)."""
        ic._remember("https://example.invalid/a.jpg", {"filename": "a.jpg"})
        (ic._cache_dir() / "a.jpg").write_bytes(_PNG)
        syncing, done = threading.Event(), threading.Event()
        self.addCleanup(done.set)

        def slow(_fd):
            syncing.set()
            done.wait(20)
        with mock.patch("src.image_cache.os.fsync", slow):
            landed = threading.Thread(target=ic._remember, args=(
                "https://example.invalid/b.jpg", {"filename": "b.jpg"}))
            landed.start()
            self.assertTrue(syncing.wait(10))
            got = []
            looked = threading.Thread(target=lambda: got.append(
                ic.get_cached_image("https://example.invalid/a.jpg")))
            looked.start()
            looked.join(5)
            self.assertTrue(got and got[0], "it waited for the disk")
            done.set()
            landed.join(10)
        self.assertEqual(len(ic._load_meta()), 2)

    def test_load_meta_degrades_on_an_unreadable_index(self):
        """Any unparseable index must read as "no cache", never propagate — the
        readers run on paint paths and inside Qt slots, where an escaping
        exception aborts the process rather than printing a traceback."""
        ic._remember("https://example.invalid/a.jpg",
                     {"filename": "a.jpg", "attribution": "© Sigitas Juzėnas",
                      "license": "CC0"})
        p = ic._meta_path()
        for corrupt in (p.read_bytes()[: len(p.read_bytes()) // 2],   # truncated
                        b"\xff\xfe\x00 not json at all",              # undecodable
                        b"[]"):                                       # wrong shape
            with open(p, "wb") as fh:
                fh.write(corrupt)
            ic._memo = ic._NOTHING_READ
            self.assertEqual(ic._load_meta(), {})   # must not raise

    def test_index_is_parsed_once_per_revision(self):
        """The read path is called once per plant per quiz question; it must
        not re-parse the whole file every time."""
        ic._remember("https://example.invalid/a.jpg", {"filename": "a.jpg"})
        parses = []
        real_load = json.load

        def counting_load(fh, **kw):
            parses.append(1)
            return real_load(fh, **kw)

        json.load = counting_load
        try:
            for _ in range(50):
                ic.get_cached_image("https://example.invalid/a.jpg")
        finally:
            json.load = real_load
        self.assertLessEqual(len(parses), 1,
                             f"re-parsed the index {len(parses)} times")


class TestImageSchema(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.mkdtemp(prefix="permadesign_imgschema_")
        _plants_mod._DATA_DIR = cls._tmp
        _plants_mod._DB_PATH = os.path.join(cls._tmp, "t.db")
        from src.db.plants import init_db
        init_db()

    def test_plants_and_fauna_have_image_columns(self):
        from src.db.plants import get_connection
        conn = get_connection()
        try:
            need = {"image_url", "image_attribution", "image_license"}
            pcols = {r[1] for r in conn.execute("PRAGMA table_info(plants)")}
            fcols = {r[1] for r in conn.execute("PRAGMA table_info(fauna)")}
            self.assertTrue(need <= pcols)
            self.assertTrue(need <= fcols)
        finally:
            conn.close()

    def test_get_plant_exposes_image_fields(self):
        from src.db.plants import get_plant, search_plants
        rec = get_plant(search_plants()[0]["id"])
        self.assertIn("image_url", rec)
        self.assertIn("image_attribution", rec)

    def test_has_image_only_filter(self):
        """The 'Photo' browser filter narrows to plants with an image_url.

        Every plant has had one since V5.24, so the test takes one away: a
        filter that let everything through would otherwise pass."""
        from src.db.plants import get_connection, search_plants
        all_plants = search_plants()
        conn = get_connection()
        try:
            conn.execute("UPDATE plants SET image_url = '' WHERE id = ?",
                         (all_plants[0]["id"],))
            conn.commit()
        finally:
            conn.close()
        with_photo = search_plants(has_image_only=True)
        self.assertTrue(0 < len(with_photo) < len(all_plants))
        self.assertTrue(
            all((p.get("image_url") or "").strip() for p in with_photo))


if __name__ == "__main__":
    unittest.main()
