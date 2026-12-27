"""
tests/test_public_pages.py: the README, the install page, the guides and the
page every download comes from say only what is so (F413, V5.05).

The review of V5.04 found "250 plants" where the app offers 233, a step on the
download page that named a button gone for eighty releases, and an installer
file by a name it no longer has. None of them had a test: a page nobody runs
goes stale quietly, and it is the first one a stranger reads.
"""

import os
import re
import sys
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tests._support import parsed, temp_db  # noqa: E402

temp_db()

from src import guide, services  # noqa: E402

LATEST = ("https://github.com/yarrowyarrowyarrow/Prairie-Crocus/releases/"
          "latest")
WORKFLOWS = (".github/workflows/release-windows.yml",
             ".github/workflows/release-macos.yml")
PAGES = ("README.md", "INSTALL.md", "data/guide.md", "docs/USER_GUIDE.md")


def read(name):
    with open(os.path.join(ROOT, *name.split("/")), encoding="utf-8") as fh:
        return fh.read()


def release_notes(name):
    """The body a workflow gives its release, as the page shows it."""
    text = read(name)
    block = text[text.index("body: |\n") + len("body: |\n"):]
    lines = []
    for line in block.splitlines():
        if line.strip() and not line.startswith(" " * 12):
            break
        lines.append(line)
    return textwrap.dedent("\n".join(lines))


class TestTheNumbers(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from src.db.plants import get_connection, search_plants
        cls.readme = read("README.md")
        cls.plants = search_plants(native_near="edmonton")
        conn = get_connection()
        cls.links = conn.execute(
            "SELECT COUNT(*) FROM plant_fauna WHERE plant_id IN (%s)"
            % ",".join(str(p["id"]) for p in cls.plants)).fetchone()[0]
        conn.close()

    def _said(self, pattern):
        found = re.findall(pattern, self.readme)
        self.assertTrue(found, f"README.md no longer says {pattern!r}")
        return [int(n.replace(",", "")) for n in found]

    def test_how_many_plants(self):
        for pattern in (r"\*\*(\d+) plants native to Edmonton\.\*\*",
                        r"Each of the (\d+) plants is modelled"):
            self.assertEqual(self._said(pattern), [len(self.plants)])

    def test_how_many_links(self):
        """Between those plants and their animals, not the whole catalogue's."""
        said, = self._said(r"over ([\d,]+) documented links between these")
        self.assertGreater(self.links, said)
        self.assertLess(self.links, said * 1.1)

    def test_how_many_a_nursery_lists(self):
        """It had said every plant came with a nursery to buy it from."""
        from src import local_stock
        said, = self._said(r"For the (\d+) on a local nursery's list")
        self.assertEqual(said, sum(1 for p in self.plants
                                   if local_stock.suppliers(p, "edmonton")))

    def test_each_has_a_credited_photograph(self):
        import json
        with open(os.path.join(ROOT, "data", "plant_photos.json"),
                  encoding="utf-8") as fh:
            credited = {p["scientific_name"] for p in json.load(fh)
                        if p.get("attribution") and p.get("license")}
        self.assertEqual([p["common_name"] for p in self.plants
                          if p["scientific_name"] not in credited], [])


class TestTheDownload(unittest.TestCase):

    def test_the_link_is_the_promoted_release(self):
        """The list of releases puts a hundred unpromoted builds above it."""
        for name in ("README.md", "INSTALL.md"):
            with self.subTest(name):
                self.assertIn(f"({LATEST})", read(name))
        self.assertNotIn("Prairie-Crocus/releases)", read("README.md"))

    def test_the_files_are_named_as_they_are_built(self):
        for name, ending in zip(WORKFLOWS, ("-Setup.exe", ".dmg")):
            self.assertIn("files: dist/PrairieCrocus-${{ github.ref_name }}"
                          + ending, read(name))
            for page in ("README.md", "INSTALL.md"):
                with self.subTest(page):
                    self.assertIn("**`PrairieCrocus-V…" + ending + "`**",
                                  read(page))
        for page in PAGES:
            for old in ("PrairieCrocus-Installer.exe", "PrairieCrocus.dmg",
                        "SiteAndPattern-Windows.zip"):
                self.assertNotIn(old, read(page), page)

    def test_both_workflows_give_the_page_the_same_words(self):
        """Whichever finishes last sets them."""
        windows, mac = (release_notes(w) for w in WORKFLOWS)
        self.assertGreater(len(windows), 1000)
        self.assertEqual(windows, mac)

    def test_the_page_has_the_guides_five_steps(self):
        self.assertEqual(guide.numbered_steps(release_notes(WORKFLOWS[0])),
                         guide.numbered_steps(guide.guide_text()),
                         "the release workflows' five steps and "
                         "data/guide.md's have drifted apart: change both")

    def test_the_page_says_where_the_app_is_for(self):
        first = release_notes(WORKFLOWS[0]).splitlines()[0]
        self.assertIn("Edmonton", first)


class TestThePrivacyWords(unittest.TestCase):
    """What leaves the computer, in the words the owner approved, the same
    wherever a person reads them (F423, V5.06). The four places had four
    versions, and none named all that the app asks."""

    TOLD = f"**{services.PRIVACY_TITLE}.** {services.PRIVACY}"

    def test_the_readme_and_the_page_with_the_downloads(self):
        for name, text in (("README.md", read("README.md")),
                           *((w, release_notes(w)) for w in WORKFLOWS)):
            with self.subTest(name):
                said = [line for line in text.splitlines()
                        if services.PRIVACY_TITLE in line]
                self.assertEqual(len(said), 1)
                self.assertTrue(
                    said[0].startswith(self.TOLD + " "),
                    f"{name}'s privacy words are not services.PRIVACY's: the "
                    "owner approved one set, so change every copy or none")

    def test_the_guide(self):
        """Under a heading of its own, so they do not say the title again."""
        self.assertIn(f"\n## {services.PRIVACY_TITLE}\n\n"
                      f"{services.PRIVACY} ", read("data/guide.md"))

    def test_no_page_still_says_the_old_ones(self):
        for name in PAGES + WORKFLOWS:
            with self.subTest(name):
                self.assertNotIn("othing else leaves", read(name))


class TestTheMenus(unittest.TestCase):

    def test_every_menu_item_a_page_names_is_there(self):
        """In bold, as each page writes one: **File → Save As…**."""
        import ast

        def plain(words):
            return words.replace("&", "").rstrip("…").strip().lower()

        # An action is added by its words, or made first and added after.
        items = {plain(node.args[0].value)
                 for module in ("app.py", "edit_menu_flow.py")
                 for node in ast.walk(parsed(os.path.join(
                     ROOT, "src", module))[1])
                 if isinstance(node, ast.Call) and node.args
                 and getattr(node.func, "attr", getattr(
                     node.func, "id", "")) in ("addAction", "QAction")
                 and isinstance(node.args[0], ast.Constant)
                 and isinstance(node.args[0].value, str)}
        self.assertGreater(len(items), 20)
        named = 0
        for page in PAGES:
            for menu, item in re.findall(
                    r"\*\*(File|Edit|View|Help) → ([^*→]+)\*\*",
                    " ".join(read(page).split())):
                named += 1
                with self.subTest(page=page, item=f"{menu} → {item}"):
                    self.assertTrue(
                        plain(item) in items
                        # "Advanced tools" is the switch's own name.
                        or plain(item) == "advanced tools"
                        # A page may leave off what is in the brackets.
                        or any(i.startswith(plain(item) + " (")
                               for i in items))
        self.assertGreater(named, 12)


class TestTheGuidesNames(unittest.TestCase):
    """docs/USER_GUIDE.md calls each thing what the app calls it. Until V5.05
    it described the filters, the communities, the drawing tools and the 3D
    window of some sixty releases before."""

    @classmethod
    def setUpClass(cls):
        cls.text = " ".join(read("docs/USER_GUIDE.md").split())

    def _in_bold(self, names):
        self.assertGreater(len(names), 2)
        self.assertEqual([n for n in names if f"**{n}**" not in self.text],
                         [])

    def test_the_plant_filters(self):
        from src import plant_filters as pf
        self._in_bold([f.label for f in pf.FACETS + pf.QUALITIES
                       if f.key not in pf.SCOPED_OUT])

    def test_the_orders(self):
        from src import plant_filters as pf
        self._in_bold([label for key, label, _tip in pf.ORDERS
                       if key != "priority"])

    def test_the_3d_windows_doors(self):
        from src import scene3d_doors
        self._in_bold([words for _key, words, _name, _tip
                       in scene3d_doors.DOORS]
                      + [scene3d_doors.GARDEN[0]])

    def test_the_yards_groups(self):
        from src import yard_kinds
        self._in_bold([name for name, _kinds in yard_kinds.PALETTE])

    def test_the_outline(self):
        """The guide's first step told people to press *Boundary* after the
        button said *Outline* (V5.09)."""
        button = re.search(r'_act_boundary = QAction\("([^"]+)"',
                           read("src/toolbar.py")).group(1)
        self.assertIn(f"Click **{button}** in the toolbar", self.text)
        self.assertNotRegex(self.text, "(?i)boundar")

    def test_the_maps_letters(self):
        from src import keyboard_help
        said = re.findall(r"\| ([A-Z](?: · [A-Z])*) \|", self.text)
        self.assertEqual(sorted(" · ".join(said).split(" · ")),
                         sorted(k for k, _a, _w in keyboard_help.MAP_LETTERS))


class TestThePictures(unittest.TestCase):

    def test_the_readme_shows_the_app(self):
        shown = re.findall(r'(?:!\[([^\]]+)\]\(([^)]+)\)|'
                           r'<img src="([^"]+)"[^>]*alt="([^"]+)")',
                           read("README.md"))
        paths = [b or c for _a, b, c, _d in shown]
        self.assertGreaterEqual(len(paths), 2)
        for path, words in zip(paths, [a or d for a, _b, _c, d in shown]):
            with self.subTest(path):
                self.assertGreater(len(words), 20, "say what it shows")
                size = os.path.getsize(os.path.join(ROOT, *path.split("/")))
                self.assertLess(size, 600_000)


if __name__ == "__main__":
    unittest.main()
