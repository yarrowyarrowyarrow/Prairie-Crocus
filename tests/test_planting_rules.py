"""
tests/test_planting_rules.py — the rules Plan My Yard plans by, in one place
(F23, V4.42).

Design principle P1 — see docs/DESIGN_PHILOSOPHY.md

``src/planting_rules.py`` holds the planner's own numbers and a sentence for
every rule a plan follows, its numbers filled in from the code. These tests
hold the sentences to the code and the list a reader reads
(``docs/PLANTING_RULES.md``) to the sentences, and keep the planner from
growing a number of its own again where nobody would see it.

Pure imports and file reads: no Qt, no database.
"""

from __future__ import annotations

import ast
import unittest
from pathlib import Path
from unittest import mock

from src import planting_rules as rules
from src import planting_rules_list as written
from tests._support import parsed

_ROOT = Path(__file__).resolve().parent.parent
_DOC = _ROOT / "docs" / "PLANTING_RULES.md"

#: The modules whose numbers moved to planting_rules, which may bind no
#: number at their top again.
_PLANNERS = ("src/llm_design.py", "src/placement_score.py")
#: A number one of them binds at its top that is machinery, not a rule, with
#: why. Empty since V4.42: every number they bound there was a rule.
MACHINERY: dict = {}


def _has_number(node: ast.AST) -> bool:
    return any(isinstance(n, ast.Constant)
               and isinstance(n.value, (int, float))
               and not isinstance(n.value, bool)
               for n in ast.walk(node))


def _targets(node) -> list:
    if isinstance(node, ast.AnnAssign):
        return [node.target]
    return list(node.targets)


class TestTheList(unittest.TestCase):
    def test_the_list_is_the_code(self):
        """docs/PLANTING_RULES.md is exactly what the rules say now."""
        self.assertTrue(_DOC.exists(), "docs/PLANTING_RULES.md is missing")
        self.assertEqual(
            _DOC.read_text(encoding="utf-8"), written.markdown(),
            "docs/PLANTING_RULES.md differs from src/planting_rules.py: run "
            "python -m src.planting_rules > docs/PLANTING_RULES.md")

    def test_every_sentence_is_written_out(self):
        keys = [r.key for r in rules.RULES]
        self.assertEqual(len(keys), len(set(keys)), "two rules share a key")
        for rule in rules.RULES:
            with self.subTest(rule=rule.key):
                self.assertIn(rule.group, rules.GROUPS)
                text = written.say(rule)
                self.assertNotIn("{", text)
                self.assertNotIn("}", text)
                self.assertTrue(rule.since and rule.why)
                self.assertTrue(written.names(rule),
                                "a rule names where its numbers live")
        for group in rules.GROUPS:
            self.assertTrue(any(r.group == group for r in rules.RULES), group)

    def test_every_name_a_rule_reads_exists(self):
        for rule in rules.RULES:
            for name in written.names(rule):
                with self.subTest(rule=rule.key, name=name):
                    short = name.split(".", 1)[0]
                    self.assertIn(short, rules.MODULES)
                    written.resolve(name)          # raises if it is gone

    def test_a_sentence_follows_its_number(self):
        """The words are read from the code, not copied from it."""
        meadow = next(r for r in rules.RULES if r.key == "meadow")
        self.assertIn(f"the {rules.MEADOW_POOL} best-ranked",
                      written.say(meadow))
        with mock.patch.object(rules, "MEADOW_POOL", 99):
            self.assertIn("the 99 best-ranked", written.say(meadow))


class TestTheNumbers(unittest.TestCase):
    def test_every_number_here_is_named_by_a_rule(self):
        named = {n for r in rules.RULES for n in written.names(r)}
        loose = [k for k, v in vars(rules).items()
                 if k.isupper() and k not in ("MODULES", "GROUPS", "RULES")
                 and isinstance(v, (int, float, tuple, dict))
                 and f"rules.{k}" not in named]
        self.assertEqual(loose, [], "a number in planting_rules no rule "
                                    "names: name it in a rule's sentence or "
                                    "its also")

    def test_the_planner_binds_no_number_of_its_own(self):
        for path in _PLANNERS:
            _text, tree = parsed(_ROOT / path)
            for node in tree.body:
                if not isinstance(node, (ast.Assign, ast.AnnAssign)):
                    continue
                if node.value is None or not _has_number(node.value):
                    continue
                for target in _targets(node):
                    name = getattr(target, "id", ast.dump(target))
                    with self.subTest(module=path, name=name):
                        self.assertIn(
                            name, MACHINERY,
                            f"{path} binds {name} to a number: move it to "
                            "src/planting_rules.py and name it in a rule, or, "
                            "if it only makes the search work, add it to "
                            "MACHINERY here with why")

    def test_the_planner_reads_these_very_objects(self):
        """The old names are the same objects, never copies that could be
        changed apart."""
        from src import llm_design, placement_score
        pairs = {
            "_SPACING_M": "ANCHOR_SPACING_M", "_DRIFT_MAX": "DRIFT_MAX",
            "_DRIFT_MAX_DEFAULT": "DRIFT_MAX_DEFAULT",
            "_LAYER_ORDER": "LAYER_ORDER",
            "_DENSITY_FRACTION": "DENSITY_FRACTION",
            "_MAX_GENERATED_PLANTS": "MAX_GENERATED_PLANTS",
            "_OFFLINE_BUCKETS": "OFFLINE_BUCKETS",
            "_COMPOSED_WEIGHTS": "COMPOSED_WEIGHTS",
            "_WOODY_TYPES": "WOODY_TYPES",
            "_MIN_ANCHOR_SPACING_M": "MIN_ANCHOR_SPACING_M",
        }
        for old, new in pairs.items():
            with self.subTest(name=old):
                self.assertIs(getattr(llm_design, old), getattr(rules, new))
        self.assertIs(placement_score._SPACING_M, rules.ANCHOR_SPACING_M)
        self.assertIs(placement_score.TALL_HEIGHT_M, rules.BORDER_TALL_M)
        self.assertIs(placement_score.LOW_HEIGHT_M, rules.BORDER_LOW_M)

    def test_it_imports_nothing_of_the_app_when_it_loads(self):
        """The planner imports it first, so it may import none of the app at
        its top (the modules a sentence reads come in when it is said)."""
        _text, tree = parsed(_ROOT / "src" / "planting_rules.py")
        for node in tree.body:
            if isinstance(node, ast.ImportFrom):
                self.assertFalse((node.module or "").startswith("src"),
                                 node.module)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertFalse(alias.name.startswith("src"), alias.name)


if __name__ == "__main__":
    unittest.main()
