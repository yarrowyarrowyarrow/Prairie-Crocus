"""
tests/test_skill_library.py — keep the .claude/skills library honest.

The skill library (V2.19) is the project's institutional memory: procedural
playbooks that let a fresh session — human or model — debug, extend, and
release this project without a senior engineer in the room. Like
test_architecture_guard.py and test_philosophy.py, this test freezes the
contract so the library can't silently rot:

  1. Every expected skill exists and has a well-formed SKILL.md
     (frontmatter ``name`` matching its directory, a non-empty
     ``description`` that says when to use it).
  2. Every backticked repo-relative path mentioned in a skill body points
     at a file or directory that actually exists — a refactor that moves
     or deletes a module must update the skills that reference it.
     (Placeholder paths use angle brackets, e.g. ``src/db/<module>.py``,
     and glob examples use ``*`` — both are exempt.)
  3. The library index (.claude/skills/README.md) mentions every skill,
     so the router can't drift from the shelves.

Pure file reads — no Qt, no DB.
"""

import re
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
_SKILLS = _ROOT / ".claude" / "skills"

# Lost-skill guard: additions are free, deletions/renames must be deliberate
# edits here (same discipline as the EXPECTED_* maps in
# test_architecture_guard.py).
EXPECTED_SKILLS = {
    # data layer
    "schema-change", "seed-data", "offline-packs", "external-data",
    # architecture
    "codebase-map", "add-feature", "placed-plants", "agent-api",
    "generate-design",
    # frontend / geo / 3D
    "map-frontend", "geo-projection", "scene-3d", "hand-models",
    # quality
    "testing", "debugging", "verify", "run",
    # process
    "start-work", "philosophy-check", "release-packaging", "legacy-lessons",
}

# Backticked tokens that look like repo paths. Anchored to the top-level
# dirs/files skills legitimately reference; ``:symbol`` suffixes are split
# off before the existence check.
_PATH_RE = re.compile(
    r"`((?:src|docs|data|tests|html|scripts|examples|tools|\.claude|\.github)"
    r"/[^`\s]+|main\.py|CLAUDE\.md|README\.md|INSTALL\.md|pyproject\.toml|"
    r"requirements(?:-optional)?\.txt)`"
)

_FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def _skill_dirs():
    return sorted(p for p in _SKILLS.iterdir()
                  if p.is_dir() and not p.name.startswith("."))


def _frontmatter(text: str) -> dict:
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return {}
    fields = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^(\w[\w-]*):\s*(.*)$", line)
        if km:
            fields[km.group(1)] = km.group(2).strip().strip("'\"")
    return fields


class TestLibraryShape(unittest.TestCase):
    def test_skills_dir_exists(self):
        self.assertTrue(_SKILLS.is_dir(), ".claude/skills/ is missing")

    def test_expected_skills_present(self):
        present = {p.name for p in _skill_dirs()}
        missing = EXPECTED_SKILLS - present
        self.assertFalse(
            missing,
            f"skill(s) disappeared from .claude/skills/: {sorted(missing)} — "
            f"restore them or deliberately update EXPECTED_SKILLS.",
        )

    def test_every_skill_has_skill_md(self):
        offenders = [p.name for p in _skill_dirs()
                     if not (p / "SKILL.md").is_file()]
        self.assertFalse(offenders,
                         f"skill dirs without SKILL.md: {offenders}")


class TestFrontmatter(unittest.TestCase):
    def test_name_matches_directory(self):
        offenders = []
        for d in _skill_dirs():
            md = d / "SKILL.md"
            if not md.is_file():
                continue
            fields = _frontmatter(md.read_text(encoding="utf-8"))
            if not fields:
                offenders.append(f"{d.name}: no YAML frontmatter block")
            elif fields.get("name") != d.name:
                offenders.append(
                    f"{d.name}: frontmatter name {fields.get('name')!r} "
                    f"!= directory name")
        self.assertFalse(offenders, "\n".join(offenders))

    def test_description_present_and_bounded(self):
        offenders = []
        for d in _skill_dirs():
            md = d / "SKILL.md"
            if not md.is_file():
                continue
            fields = _frontmatter(md.read_text(encoding="utf-8"))
            desc = fields.get("description", "")
            if len(desc) < 40:
                offenders.append(
                    f"{d.name}: description missing or too thin to trigger "
                    f"on ({len(desc)} chars)")
            elif len(desc) > 1024:
                offenders.append(
                    f"{d.name}: description over 1024 chars ({len(desc)})")
        self.assertFalse(offenders, "\n".join(offenders))


class TestPathsResolve(unittest.TestCase):
    """A skill that points at a moved/deleted file is worse than no skill."""

    def test_backticked_paths_exist(self):
        offenders = []
        for d in _skill_dirs():
            for md in sorted(d.glob("*.md")):
                text = md.read_text(encoding="utf-8")
                for token in _PATH_RE.findall(text):
                    if "<" in token or "*" in token or "..." in token:
                        continue  # placeholder / glob examples
                    path_part = token.split(":", 1)[0].rstrip("/")
                    if not (_ROOT / path_part).exists():
                        offenders.append(
                            f"{md.relative_to(_ROOT)}: `{token}` does not "
                            f"exist")
        self.assertFalse(
            offenders,
            "dead path reference(s) in skill docs — update the skill(s) to "
            "match the tree:\n" + "\n".join(offenders),
        )


class TestIndex(unittest.TestCase):
    def test_readme_lists_every_skill(self):
        readme = _SKILLS / "README.md"
        self.assertTrue(readme.is_file(), ".claude/skills/README.md missing")
        text = readme.read_text(encoding="utf-8")
        unlisted = [p.name for p in _skill_dirs() if p.name not in text]
        self.assertFalse(
            unlisted,
            f".claude/skills/README.md does not mention: {unlisted}",
        )


class TestQuotedFactsCurrent(unittest.TestCase):
    """Volatile facts quoted in skills must match the code they describe.

    A skill that states a stale fact is worse than one that says nothing:
    the reader trusts it. Where a skill quotes a value the code owns, this
    guard makes the quote part of the change — bump the code, and the test
    points you at the skills to update (the same discipline as the dead-path
    check above)."""

    def test_quoted_schema_version_matches_code(self):
        src_text = (_ROOT / "src" / "db" / "plants.py").read_text(
            encoding="utf-8")
        m = re.search(r"^_SCHEMA_VERSION\s*=\s*(\d+)", src_text, re.M)
        self.assertIsNotNone(m, "_SCHEMA_VERSION not found in src/db/plants.py")
        actual = int(m.group(1))
        offenders = []
        for d in _skill_dirs():
            for md in sorted(d.glob("*.md")):
                text = md.read_text(encoding="utf-8")
                for q in re.finditer(r"_SCHEMA_VERSION\s*=\s*(\d+)", text):
                    if int(q.group(1)) != actual:
                        offenders.append(
                            f"{md.relative_to(_ROOT)}: quotes "
                            f"_SCHEMA_VERSION = {q.group(1)}, code says "
                            f"{actual}")
        self.assertFalse(
            offenders,
            "stale schema version quoted in skill(s) — update them as part "
            "of the schema change:\n" + "\n".join(offenders),
        )


class TestWhatWentStale(unittest.TestCase):
    """The kinds of sentence the V4.32 review found stale in a third of the
    skills while every path in them still resolved (V4.33)."""

    def _lines(self, skip=()):
        for d in _skill_dirs():
            for md in sorted(d.glob("*.md")):
                if md.parent.name in skip:
                    continue
                for n, line in enumerate(
                        md.read_text(encoding="utf-8").splitlines(), 1):
                    yield f"{md.relative_to(_ROOT)}:{n}", line
        readme = _SKILLS / "README.md"
        for n, line in enumerate(
                readme.read_text(encoding="utf-8").splitlines(), 1):
            yield f"{readme.relative_to(_ROOT)}:{n}", line

    def test_the_suite_command_is_claude_mds(self):
        """Twelve skills gave the one-process ``unittest discover`` run as the
        full suite. The command is ``scripts/run_tests.py`` (CLAUDE.md,
        *Running tests*); only the testing skill explains the other."""
        offenders = [where for where, line in self._lines(skip=("testing",))
                     if "unittest discover" in line]
        self.assertFalse(
            offenders, "point at CLAUDE.md's *Running tests* instead of "
            "copying a suite command:\n" + "\n".join(offenders))

    def test_no_skill_describes_the_session_that_wrote_it(self):
        """"PyQt6 is not installed in this container" was true once. A skill
        says how to check, not what one session found."""
        stale = re.compile(r"\b(in this container|this session's|"
                           r"observed in this|as in this container)\b", re.I)
        offenders = [f"{where}: {line.strip()[:80]}"
                     for where, line in self._lines() if stale.search(line)]
        self.assertFalse(offenders, "\n".join(offenders))

    def test_no_skill_tells_anyone_to_delete_the_data_folder(self):
        """Two skills' reset advice would have deleted every saved design:
        designs live in ``saves/`` inside the data folder."""
        danger = re.compile(
            r"(remove|delete|rm)\b[^.\n]*\b(the whole|entire)\b[^.\n]*folder",
            re.I)
        offenders = [f"{where}: {line.strip()[:80]}"
                     for where, line in self._lines()
                     if danger.search(line) and "never" not in line.lower()
                     and "do not" not in line.lower()]
        self.assertFalse(offenders, "\n".join(offenders))

    def test_claude_md_points_at_real_files(self):
        """CLAUDE.md is read by every session, and nothing held its paths."""
        text = (_ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        offenders = []
        for token in _PATH_RE.findall(text):
            if "<" in token or "*" in token or "…" in token or "..." in token:
                continue
            path_part = token.split(":", 1)[0].rstrip("/")
            if not (_ROOT / path_part).exists():
                offenders.append(token)
        self.assertFalse(offenders, f"CLAUDE.md names what is not there: "
                                    f"{offenders}")


if __name__ == "__main__":
    unittest.main()
