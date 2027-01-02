"""
tests/test_vocabulary.py — the glossary as a test (V3.21, WD-1;
docs/homeowner/09-words.md §2, the owner's W1).

Every prose string in ``src/`` (a string constant with a space in it, read
with ``ast``: not a docstring, not a log call, not SQL) is read for the
glossary's *Never* words, and every prose string in the modules that build
the simple app for its *Advanced only* words.

The rewrites are WD-2 to WD-6, increment by increment, so this is a ratchet,
as ``data_quality.KNOWN_NOMENCLATURE`` is: :data:`KNOWN` holds today's count
per module and word. A count above it is a new use and fails; a count below it
also fails, with the number to write in, so the list only ever shrinks.
"""

import ast
import os
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import vocabulary  # noqa: E402

_SRC = Path(__file__).resolve().parent.parent / "src"

#: Modules whose words no homeowner reads, with the reason.
EXEMPT = {
    "data_quality.py": "the catalogue's data gate, for the maintainer",
    "cli.py": "the command line, out of the product (part 03 §4)",
    "mcp_server.py": "Claude's way into the app, out of the product",
    "permadesign_api.py": "the scripting facade, out of the product",
    "vocabulary.py": "the glossary itself",
}

#: Module-name prefixes exempt the same way: the website is a separate
#: product (grownativeplants.ca), frozen by the owner's G5.
EXEMPT_PREFIXES = ("static_site",)

#: The modules that build what the simple app shows (09 §2: "the Advanced
#: column only in the modules that build simple surfaces"), grown as the
#: rewrites land.
SIMPLE_MODULES = (
    "first_step_bar.py", "onboarding.py", "start_screen.py", "start_rows.py",
    # V3.72: the Yard tab, and the table its words come from.
    "yard_palette.py", "yard_kinds.py", "share_panel.py", "community_page.py",
    # V3.76: the mulch rings' placing box, and the Water page's tap line.
    "mulch_rings_flow.py", "water_budget.py",
    # V3.83: where a downspout's water runs, and what a rain garden holds.
    "runoff.py", "runoff_flow.py", "runoff_words.py",
    "rain_garden_planting.py",
    # V3.87: what the water goes round, is caught by and runs over.
    "runoff_ground.py",
    # V3.84: how the 3D view is drawn, and the question before a restart.
    "graphics_mode.py", "graphics_flow.py",
    "species_page.py", "plant_filters.py", "filter_area.py",
    "placement_bar.py", "landing_check.py", "plain_messages.py",
    "month_tasks.py", "advanced_tools_flow.py", "start_flow.py",
    # V3.44 (F261): the 3D preview opens from the simple app.
    "plan_bar.py", "scene3d_window.py", "scene3d_toolbar.py",
    "scene3d_named_groups.py", "scene3d_stops.py", "scene3d_creatures.py",
    # V3.46 (F263): what the 3D preview says about the season and the years.
    "scene_season.py",
    # V3.55 (F270): Design › Through the year is in the simple app.
    "food_page.py", "through_the_year.py",
    # V3.81 (F276, F278): a tree already here, said on the Yard tab.
    "existing_trees.py", "tree_details.py",
    # V4.03 (F327, F282): the 3D preview's three doors, the Walk door's
    # trowel and net (Advanced tools' until now), and the Fly door's list.
    "scene3d_doors.py", "scene3d_doors_flow.py", "scene3d_edit_flow.py",
    "scene3d_creature_list.py", "scene3d_picker.py", "scene3d_tour_flow.py",
    # V4.18 (F282): a creature's card beside the Fly as… list.
    "scene3d_creature_card.py",
    # V5.27 (F565): which of its flowers are lit while flying.
    "scene3d_lights_flow.py",
    # V5.43 (F284): the years and the seasons played through.
    "scene3d_play_flow.py",
    # V5.13 (F435): the year's rain and snow, under Site Info's four lines.
    "rain_picture.py",
    # V5.13 (F453): a yard found by its address, or by a click.
    "address_flow.py", "address_book.py",
    # V5.22 (F526, F534): what a bed or a path is made of, and what it costs.
    "loose_ground.py", "option_form.py", "area_details.py",
    # V5.29 (F567): new beds, shown before a plan keeps any.
    "bed_preview.py", "bed_preview_flow.py",
)

#: Today's uses, ``{(module, word): count}``: WD-2 to WD-6 take these out.
KNOWN = {
    ('controllers/persistence.py', '.perma.geojson'): 1,
    ('design_goals.py', 'pet friendly'): 1,
    ('feedback_flow.py', 'project'): 1,
    ('occurrence_points.py', 'project'): 2,
    ('plant_filters.py', 'canopy'): 1,
    ('plant_filters.py', 'early successional'): 1,
    ('plant_filters.py', 'keystone'): 1,
    ('plant_filters.py', 'larval host'): 1,
    ('plant_filters.py', 'species'): 1,
    ('polyculture.py', 'polyculture'): 1,
    ('range_map.py', 'spec'): 1,
    ('saves.py', 'project'): 1,
    # The file dialog's filter, moved from app.py with the dialog (V3.37).
    ('start_flow.py', '.perma.geojson'): 1,
}

#: Statements, in capitals as this code writes them. Until V5.09 any sentence
#: that began with one of the words passed as SQL, and "Drop a property pin or
#: draw a boundary first" was never read.
_SQL = re.compile(
    r"^\s*(SELECT\b|INSERT\s+(OR\s+\w+\s+)?INTO\b|UPDATE\s+\w+\s+SET\b|"
    r"DELETE\s+FROM\b|CREATE\s+(TEMP\s+|UNIQUE\s+|VIRTUAL\s+)*"
    r"(TABLE|INDEX|TRIGGER|VIEW)\b|DROP\s+(TABLE|INDEX|TRIGGER|VIEW)\b|"
    r"ALTER\s+TABLE\b|PRAGMA\b|WITH\s+(RECURSIVE\s+)?\w+(\([^)]*\))?\s+AS\b)|"
    r"\bFROM\b.*\bWHERE\b", re.S)
_LOG = {"debug", "info", "warning", "error", "exception", "critical", "log"}


def prose(path: Path):
    """The prose string constants of one module."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    skip = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef,
                             ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(
                    getattr(first, "value", None), ast.Constant):
                skip.add(id(first.value))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in _LOG):
            skip.update(id(n) for n in ast.walk(node))
    # An f-string whole, a figure for each value: in pieces, "The plants (" and
    # " species)" were each too short to read (V5.09).
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr) and id(node) not in skip:
            text = "".join(v.value if isinstance(v, ast.Constant) else "7"
                           for v in node.values)
            skip.update(id(v) for v in node.values)
            if " " in text.strip() and not _SQL.search(text):
                yield text
    for node in ast.walk(tree):
        if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                and id(node) not in skip and " " in node.value.strip()
                and not _SQL.search(node.value)):
            yield node.value


def _pattern(word: str):
    return re.compile(r"(?<![\w.])" + re.escape(word) + r"(?:s|es)?(?!\w)",
                      re.I)


def counts() -> Counter:
    """``{(module, word): n}`` over the tree, as the test reads it."""
    never = [(w, _pattern(w)) for w in vocabulary.NEVER]
    advanced = [(w, _pattern(w)) for w in vocabulary.ADVANCED_ONLY]
    out = Counter()
    for path in sorted(_SRC.rglob("*.py")):
        # as_posix: the table's keys are "db/polycultures.py" on every OS;
        # str() gave "db\\polycultures.py" on Windows, which matched no key.
        name = path.relative_to(_SRC).as_posix()
        if name in EXEMPT or name.startswith(EXEMPT_PREFIXES):
            continue
        words = never + (advanced if name in SIMPLE_MODULES else [])
        for text in prose(path):
            for word, pat in words:
                if pat.search(text):
                    out[(name, word)] += 1
    return out


#: Where "boundary" is not the yard's outline: a map's or a region's edge, an
#: ordinary word in a community's own text, or an error a script reads.
NOT_THE_OUTLINE = {
    "cues_to_care.py", "db/polycultures.py", "design_api.py",
    "ecoregion_map.py", "glossary.py",
}


class TheGlossaryHolds(unittest.TestCase):

    def test_a_yard_has_an_outline_and_never_a_boundary(self):
        """V5.09 (F418): the button said *Boundary* and the steps above it
        *Outline*; the map's menu, its legend, the undo line and the printed
        plan each had their own of the two."""
        word = re.compile(r"\bboundar(y|ies)\b", re.I)
        said = {}
        for path in sorted(_SRC.rglob("*.py")):
            name = path.relative_to(_SRC).as_posix()
            if name in EXEMPT or name.startswith(EXEMPT_PREFIXES):
                continue
            hits = [t for t in prose(path) if word.search(t)
                    # what a script is told, not a person
                    and "pass a boundary or site_config" not in t]
            if hits:
                said[name] = hits
        self.assertEqual({k: v for k, v in said.items()
                          if k not in NOT_THE_OUTLINE}, {})
        html = _SRC.parent / "html" / "map"
        labels = re.compile(r"""(?:label:|title:|\|\||')\s*'[^']*\bBoundar""")
        for path in sorted(html.glob("*.js")):
            self.assertIsNone(labels.search(path.read_text(encoding="utf-8")),
                              path.name)

    def test_the_pin_has_one_name_and_is_put_on_the_map(self):
        """V5.09 (F418): "your yard's pin", which the button *Click my yard
        on the map* puts there. Ten sentences said *site pin* or *property
        pin*, and told a person to drop one, for a button gone since V3.30."""
        old = re.compile(r"\b(site|property)[ -]pin\b"
                         r"|\b(re-?)?drop\b[^.]{0,24}\bpin\b", re.I)
        said = [(path.relative_to(_SRC).as_posix(), t)
                for path in sorted(_SRC.rglob("*.py"))
                if path.relative_to(_SRC).as_posix() not in EXEMPT
                for t in prose(path) if old.search(t)]
        self.assertEqual(said, [])

    def test_a_sentence_that_starts_like_sql_is_read(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.py"
            p.write_text('A = "Drop a pin or draw a boundary first."\n'
                         'B = "SELECT id, name FROM plants"\n'
                         'C = "Select a species from the list"\n'
                         'D = "DROP TABLE IF EXISTS plants"\n',
                         encoding="utf-8")
            self.assertEqual(list(prose(p)),
                             ["Drop a pin or draw a boundary first.",
                              "Select a species from the list"])

    def test_a_sentence_in_pieces_is_read_whole(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.py"
            p.write_text('A = f"The plants ({n} species)"\n'
                         'B = f"{n} species"\n'
                         'C = f"{n}m"\n', encoding="utf-8")
            self.assertEqual(list(prose(p)),
                             ["The plants (7 species)", "7 species"])

    def test_the_table_is_what_09_says(self):
        self.assertIn("polyculture", vocabulary.NEVER)
        self.assertIn("pioneer", vocabulary.NEVER)
        self.assertIn("climax", vocabulary.NEVER)       # the owner, V5.04
        self.assertIn("species", vocabulary.ADVANCED_ONLY)
        self.assertIn("boundary", vocabulary.ADVANCED_ONLY)
        self.assertFalse(set(vocabulary.NEVER) & set(vocabulary.ADVANCED_ONLY))

    def test_every_module_named_exists(self):
        for name in tuple(EXEMPT) + SIMPLE_MODULES:
            self.assertTrue((_SRC / name).exists(), name)

    def test_no_new_word_and_no_stale_count(self):
        found = counts()
        new = {k: n for k, n in found.items() if n > KNOWN.get(k, 0)}
        fewer = {k: n for k, n in found.items() if n < KNOWN.get(k, 0)}
        fewer.update({k: 0 for k in KNOWN if k not in found})
        self.assertEqual(new, {}, "words the glossary keeps out of this text "
                                  "(docs/homeowner/09-words.md §2)")
        self.assertEqual(fewer, {}, "fewer than KNOWN: write the new counts "
                                    "in, so the list shrinks")


if __name__ == "__main__":
    print(dict(sorted(counts().items())))
