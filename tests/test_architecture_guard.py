"""
tests/test_architecture_guard.py

Locks in the Chunk 4 + 5 decomposition (D2) and the Chunk 6 public-API
surface (D3) so they can't silently backslide.

Pure ast / inspect — no Qt, no DB.

--- D2: structural ceilings ---

The Chunk 5 decomposition used the SHIM pattern: each method extracted
to a controller left a one-line delegating shim on MainWindow, so the
public surface (signals, menu wiring, tests) kept working. That means
MainWindow's METHOD COUNT didn't drop — but its LINE COUNT did
(3,924 → ~2,250). So the meaningful regression signal here is line
count + a cap on fat-method regrowth, not the raw method count the
roadmap first sketched (50 methods / 1000 lines assumed a later
shim-removal cleanup that hasn't happened — and may never, since the
shims are cheap and keep Qt signal wiring stable).

Since V3.93 one line limit holds every file of the app's own, and the few
already past it may only shrink (``TestStructuralCeilings``' docstring says
why and what to do when it trips); MainWindow keeps a method ceiling of its
own.

--- D3: agent API contract ---

Snapshots the names + signatures of the public scripting facade
(src.permadesign_api) and the MCP tool surface. A change here is a
breaking change for agents / scripts / the CLI, so it must be a
deliberate, reviewed edit to the EXPECTED_* maps below — never an
accident.
"""

import ast
import inspect
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import parsed  # noqa: E402

_SRC = Path(__file__).resolve().parent.parent / "src"


def _line_count(path: Path) -> int:
    with open(path, encoding="utf-8") as f:
        return sum(1 for _ in f)


def _method_count(path: Path, class_name: str) -> int:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            return sum(
                1 for n in node.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            )
    raise AssertionError(f"class {class_name} not found in {path}")


class TestStructuralCeilings(unittest.TestCase):
    """D2 — keep the decomposed modules from regrowing.

    **One limit since V3.93** (C7 of the V3.90 plan). Until then each file had
    a ceiling of its own, 151 of them, most a few lines above the file's size,
    so ordinary growth tripped them and the fix was often a split by length:
    where code lived was decided by how long a file was, not by what it did.

    Now every file of the app's own (``src/**/*.py``, and ``html/``'s JavaScript
    and pages, not ``html/vendor/``) stays at or under ``LINE_LIMIT``. The files
    already over it are held at their size in ``OVER_THE_LIMIT``, and those
    numbers only come down. When a file trips:

    - **Extract by what the code does,** a piece that is one thing, to a module
      (or a chunk, for the viewers' JavaScript) named for it. Never raise a
      number in ``OVER_THE_LIMIT``, and never split a file at an arbitrary line
      to get under the limit.
    - In the map and the 3D viewer, JavaScript draws what Python decides:
      ecology, placement, the season and the flight model's numbers belong in
      ``src/``, not in a chunk that grew.
    """

    #: Lines in any one file of the app's own.
    LINE_LIMIT = 1000

    #: How far a file in ``OVER_THE_LIMIT`` may sit under its number before the
    #: number must come down to it: a small edit need not touch this table, and
    #: a file can regrow no more than this.
    SLACK = 20

    #: The files over ``LINE_LIMIT``, at their size on V3.93. Only down.
    OVER_THE_LIMIT = {
        "src/db/plants.py": 3154,
        "src/llm_design.py": 3346,
        "src/db/polycultures.py": 2486,
        "src/polyculture_panel.py": 2447,
        "src/site_panel.py": 2331,
        "src/data_quality.py": 2422,
        "src/app.py": 2335,
        "src/controllers/map_events.py": 1877,
        "src/terrain.py": 1548,
        "src/plant_panel.py": 1446,
        "src/pdf_export.py": 1232,
        "src/map_widget.py": 1242,
        "src/tree_detect.py": 1220,
        "src/yard_kinds.py": 1020,
        "html/map/06-overlays.js": 1290,
        "html/map/05-features.js": 1029,
    }

    @staticmethod
    def _app_files():
        root = _SRC.parent
        for path in sorted(_SRC.rglob("*.py")):
            if "__pycache__" not in path.parts:
                yield path
        html = root / "html"
        for path in sorted(html.rglob("*")):
            if (path.suffix in (".js", ".html")
                    and "vendor" not in path.relative_to(html).parts):
                yield path

    def test_a_page_is_emptied_in_one_way(self):
        """``qt_safety.put_away``: a widget taken off a page that Qt has not
        shown yet opens as a window of its own unless it is hidden first."""
        pair = re.compile(r"(\w+)\.setParent\(None\)\s+\1\.deleteLater\(\)")
        self.assertEqual(
            [p.name for p in sorted(_SRC.rglob("*.py"))
             if pair.search(p.read_text(encoding="utf-8"))], ["qt_safety.py"])

    def test_no_file_grows_past_its_limit(self):
        root = _SRC.parent
        offenders = []
        for path in self._app_files():
            rel = path.relative_to(root).as_posix()
            limit = self.OVER_THE_LIMIT.get(rel, self.LINE_LIMIT)
            n = _line_count(path)
            if n > limit:
                offenders.append(
                    f"{rel}: {n} lines > {limit}. Move a piece that is one "
                    f"thing to a module named for it; never raise the number "
                    f"(see this class's docstring).")
        if offenders:
            self.fail("\n".join(offenders))

    def test_the_big_files_numbers_only_come_down(self):
        root = _SRC.parent
        stale = []
        for rel, number in self.OVER_THE_LIMIT.items():
            path = root / rel
            if not path.exists():
                stale.append(f"{rel}: gone; take it out of OVER_THE_LIMIT")
                continue
            n = _line_count(path)
            if n <= self.LINE_LIMIT:
                stale.append(f"{rel}: {n} lines, under the limit; take it "
                             f"out of OVER_THE_LIMIT")
            elif n < number - self.SLACK:
                stale.append(f"{rel}: {n} lines, {number - n} under its "
                             f"number; write {n} in")
        if stale:
            self.fail("\n".join(stale))

    def test_the_scope_sees_the_app(self):
        """A scope that silently found nothing would pass everything."""
        rels = {p.relative_to(_SRC.parent).as_posix()
                for p in self._app_files()}
        for rel in ("src/app.py", "html/map/01-core.js",
                    "html/scene3d.html", "html/scene3d/chunks.js"):
            self.assertIn(rel, rels)
        self.assertFalse(any(r.startswith("html/vendor/") for r in rels))

    def test_mainwindow_method_ceiling(self):
        # Shims keep the count ~stable; a jump means fat methods landed
        # back on MainWindow instead of in a controller. V2.22: reset from
        # 135 (which the class sat AT, forcing new wiring into lambdas) to
        # the post-updater-deletion count + real headroom — the ceiling
        # should catch regrowth, not ration every addition.
        n = _method_count(_SRC / "app.py", "MainWindow")
        self.assertLessEqual(
            n, 140,
            f"MainWindow has {n} methods (>140). New behaviour should go "
            f"in a controller/flow module, not as a fat method here.",
        )

    def test_controllers_still_exist(self):
        # The four Chunk 5 controllers must remain present + constructed.
        controllers = ["update_flow", "mode", "persistence", "map_events"]
        for name in controllers:
            self.assertTrue(
                (_SRC / "controllers" / f"{name}.py").exists(),
                f"controller src/controllers/{name}.py disappeared",
            )
        app_src = (_SRC / "app.py").read_text(encoding="utf-8")
        for ctor in ["UpdateFlowController(self)", "ModeController(self)",
                     "PersistenceController(self)", "MapEventRouter(self)"]:
            self.assertIn(
                ctor, app_src,
                f"MainWindow.__init__ no longer constructs {ctor}",
            )

    def test_plant_panel_split_modules_exist(self):
        # The Chunk 4 split must stay split.
        for name in ["plant_list_view", "on_this_design_panel"]:
            self.assertTrue(
                (_SRC / f"{name}.py").exists(),
                f"src/{name}.py (Chunk 4 split) disappeared",
            )


class TestUpdaterStaysNonDestructive(unittest.TestCase):
    """V2.22 deleted the updater's 'Discard & update' path (`git reset
    --hard` from a dialog box); V2.25 restored one-click updating WITHOUT
    it. Local changes may be stashed — recoverable by design — but the
    updater must never be able to destroy work."""

    # V2.29: version_branch.py joined the list. It is where the updater's git
    # commands actually live, and it gained a `git reset --merge` (to clear the
    # conflicted index a failed stash-pop leaves behind) — one keystroke from the
    # `--hard` this guard exists to keep out. `--merge` refuses rather than
    # clobbering unrelated local edits; `--hard` does not, which is the whole
    # difference and why only one of them is allowed.
    _FILES = [("controllers", "update_flow.py"), (None, "version_branch.py")]

    # Exact-match, not substring: both files legitimately *discuss* `reset
    # --hard` in prose (the module comment records that the path stays dead, and
    # abort_conflicted_state explains why it uses --merge instead). A git
    # argument is exactly the token; a sentence mentioning it never is. Banning
    # the substring would force the code to stop documenting its own history.
    _BANNED = {"--hard", "clean", "-f", "--force"}

    def _command_strings(self, src):
        """Every string literal the module could pass to a subprocess, i.e. all
        of them except docstrings."""
        tree = ast.parse(src)
        docstrings = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef,
                                 ast.AsyncFunctionDef)):
                doc = ast.get_docstring(node, clean=False)
                if doc is not None:
                    docstrings.add(doc)
        return [n.value for n in ast.walk(tree)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)
                and n.value not in docstrings]

    def test_no_destructive_git_in_the_update_path(self):
        for subdir, name in self._FILES:
            path = (_SRC / subdir / name) if subdir else (_SRC / name)
            for literal in self._command_strings(path.read_text(
                    encoding="utf-8")):
                self.assertNotIn(
                    literal.strip(), self._BANNED,
                    f"{name} passes {literal!r} to git — the one-click updater "
                    "must stay non-destructive (stash, never discard).")

    def test_both_update_paths_check_for_conflicts_first(self):
        """V2.29 — a field report: "Merging is not possible because you have
        unmerged files", from a checkout the updater itself had left conflicted.

        git refuses to merge, switch branches OR stash while the index holds
        unmerged entries, so an update attempted in that state cannot succeed,
        and the failure text pointed at `git pull --ff-only`, which fails
        identically. Both paths must therefore establish a clean index BEFORE
        touching the repo. AST-only — the flow needs Qt to run, and this is
        exactly the wiring a refactor drops silently.
        """
        tree = ast.parse((_SRC / "controllers" / "update_flow.py").read_text(
            encoding="utf-8"))
        found = {}
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef):
                continue
            if node.name not in ("_on_check_for_updates",
                                 "_perform_source_update"):
                continue
            found[node.name] = any(
                isinstance(c.func, ast.Attribute)
                and c.func.attr == "_clear_conflicts_if_any"
                for c in ast.walk(node) if isinstance(c, ast.Call))
        self.assertEqual(sorted(found), ["_on_check_for_updates",
                                         "_perform_source_update"],
                         "an update path went missing from update_flow.py")
        for name, checks in found.items():
            self.assertTrue(
                checks,
                f"{name} no longer calls _clear_conflicts_if_any — a checkout "
                "with unmerged files would strand the user again, with advice "
                "that fails the same way.")


class TestAnalysisPanelTabsRegistered(unittest.TestCase):
    """V1.54 — guard the regression where the 'Habitat Value' tab vanished:
    its ``addTab`` had slipped past a ``return`` in a sibling method, so the tab
    was never registered. AST-only (the panel needs Qt to instantiate).
    V2.25: also covers the Learn panel, which uses the same builder pattern."""

    # (file, class) pairs whose _build_*_tab methods must each call addTab.
    _PANELS = [("analysis_panel.py", "AnalysisPanel"),
               ("learn_panel.py", "LearnPanel")]

    def _func(self, class_name, method_name, filename="analysis_panel.py"):
        tree = ast.parse((_SRC / filename).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                for n in node.body:
                    if isinstance(n, ast.FunctionDef) and n.name == method_name:
                        return n
        raise AssertionError(f"{class_name}.{method_name} not found")

    def _calls_addtab(self, node) -> bool:
        for n in ast.walk(node):
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr == "addTab"):
                return True
        return False

    def _builders(self, filename):
        tree = ast.parse((_SRC / filename).read_text(encoding="utf-8"))
        return [n.name for n in ast.walk(tree)
                if isinstance(n, ast.FunctionDef)
                and n.name.startswith("_build_") and n.name.endswith("_tab")]

    def test_every_build_tab_registers_a_tab(self):
        # Each _build_*_tab must actually call self._tabs.addTab(...).
        self.assertIn("_build_habitat_tab", self._builders("analysis_panel.py"))
        self.assertIn("_build_field_study_tab",
                      self._builders("learn_panel.py"))
        for filename, class_name in self._PANELS:
            for name in self._builders(filename):
                fn = self._func(class_name, name, filename)
                self.assertTrue(
                    self._calls_addtab(fn),
                    f"{class_name}.{name} no longer calls addTab — its tab "
                    f"won't appear. Did an addTab slip past a return into "
                    f"another method?",
                )


class TestAgentApiContract(unittest.TestCase):
    """D3 — freeze the public scripting + MCP surface."""

    # Public facade: function name → (positional/keyword param names).
    # Update DELIBERATELY when you intend an API change.
    EXPECTED_API_FUNCTIONS = {
        "query_plants": ["filters"],            # **filters
        "list_polycultures": ["top_level_only"],
        "list_structures": [],
        "run_analysis": ["project"],
        "yard_overview": ["project"],                   # OV-1 (V3.27)
        "pull_plant_impact": ["project", "plant_id"],   # F46 (V2.13)
        "chickadee_provision": ["project"],             # F47 (V2.13)
        "relationship_web": ["project", "kinds"],       # F5  (V2.31)
        "plant_relationships": ["plant_id"],            # F7  (V2.31)
        "phenology": ["project", "month"],              # F51 (V2.13)
        "lesson_track": ["project"],                    # F53 (V2.13)
        "reference_community": ["ecoregion"],           # F50 (V2.13)
        "reference_fidelity": ["project", "ecoregion"],  # F13 (V2.53)
        "establishment": ["project", "ecoregion"],      # F14 (V2.53)
        "docent_script": ["project"],                   # F52 (V2.13)
        "export_plant_catalogue_docx": ["out_path"],
    }

    EXPECTED_PROJECT_METHODS = {
        "create", "load", "save", "set_boundary", "place_plant",
        "place_polyculture", "place_structure", "as_dict", "validate",
        "analyze", "name", "placed_plants", "structures",
        # V3.72 (F280): the Yard palette's areas and lines, a deliberate
        # change to the snapshot; place_structure keeps its signature.
        "draw_area", "draw_line",
    }

    EXPECTED_MCP_TOOLS = {
        "query_plants", "list_communities", "list_structures",
        "create_project", "place_plant", "place_community",
        "place_structure", "analyze_project", "project_summary",
        "export_catalogue", "generate_design",
    }

    def test_facade_exports_stable(self):
        import src.permadesign_api as api
        for name in self.EXPECTED_API_FUNCTIONS:
            self.assertTrue(hasattr(api, name),
                            f"public API lost function {name}()")
        # __all__ should advertise exactly the intended surface.
        self.assertEqual(
            set(api.__all__),
            set(self.EXPECTED_API_FUNCTIONS) | {"Project"},
            "src.permadesign_api.__all__ changed — update the contract "
            "snapshot if this is intentional.",
        )

    def test_facade_function_params_stable(self):
        import src.permadesign_api as api
        for name, expected in self.EXPECTED_API_FUNCTIONS.items():
            sig = inspect.signature(getattr(api, name))
            params = list(sig.parameters)
            self.assertEqual(
                params, expected,
                f"{name}{sig} params changed; expected {expected}. Update "
                f"the contract snapshot deliberately if intended.",
            )

    def test_project_public_methods_stable(self):
        from src.permadesign_api import Project
        public = {n for n in dir(Project) if not n.startswith("_")}
        missing = self.EXPECTED_PROJECT_METHODS - public
        self.assertFalse(missing, f"Project lost public members: {missing}")

    def test_mcp_tool_surface_stable(self):
        import src.mcp_server as mcp
        names = {spec["name"] for spec in mcp.TOOL_SPECS}
        self.assertEqual(
            names, self.EXPECTED_MCP_TOOLS,
            "MCP tool surface changed — update EXPECTED_MCP_TOOLS "
            "deliberately if intended.",
        )


class TestEveryTextFileReadPinsItsEncoding(unittest.TestCase):
    """Bare `read_text()` / `open()` use the *locale* codec, not UTF-8.

    On Windows that is cp1252, which cannot decode this repo's own data: the
    seed JSON is full of en dashes and accented names, and
    ``plants_master.json`` dies at byte 0x8f.

    **This project has now learned it twice.** V1.95 hit it in
    ``scripts/lib/sprite_gallery.py`` and answered with a guard --
    ``test_seed_reads_pin_utf8_encoding`` -- that reads exactly one file. So
    when V2.75's data-quality tests read the same seed JSON the same bare way,
    nothing objected, and **seven tests errored on the author's machine while
    passing on every Linux box** for two releases. A guard scoped to the file
    where the bug was found does not stop the bug; it stops that instance of it.

    Scoped precisely so it stays worth reading:

    * ``.read_text()`` / ``.write_text()`` are pathlib text I/O and always need
      an encoding.
    * the **builtin** ``open()`` in text mode needs one. ``rasterio.open``,
      ``Image.open``, ``fiona.open``, ``webbrowser.open`` and
      ``QIODevice.open`` are attribute calls on something else and are none of
      this test's business -- an earlier draft flagged all eleven of them and
      would have been switched off within a week.
    * binary mode is exempt: there is no encoding to pin.
    """

    #: Everything that ships or runs. Not `docs/` or the plans, which are data.
    ROOTS = ("src", "scripts", "tests", "tools")

    @staticmethod
    def _offenders(path: Path):
        """``[(lineno, source line)]`` for calls with no ``encoding=``."""
        try:
            text, tree = parsed(path)
        except (SyntaxError, UnicodeDecodeError):
            return []
        lines = text.splitlines()
        found = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            if "encoding" in {k.arg for k in node.keywords}:
                continue
            if isinstance(fn, ast.Attribute) and fn.attr in ("read_text",
                                                             "write_text"):
                found.append((node.lineno, lines[node.lineno - 1].strip()))
            elif isinstance(fn, ast.Name) and fn.id == "open":
                mode = ""
                if len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                    mode = str(node.args[1].value)
                for kw in node.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = str(kw.value.value)
                if "b" not in mode:
                    found.append((node.lineno, lines[node.lineno - 1].strip()))
        return found

    def test_no_bare_text_file_call_anywhere(self):
        root = _SRC.parent
        offenders = []
        for name in self.ROOTS:
            for path in sorted((root / name).rglob("*.py")):
                for lineno, line in self._offenders(path):
                    offenders.append(
                        f"{path.relative_to(root)}:{lineno}: {line[:90]}")
        if offenders:
            self.fail(
                "text file opened without encoding=\"utf-8\" — this is the "
                "cp1252 crash on Windows, and it passes on Linux:\n  "
                + "\n  ".join(offenders))

    @staticmethod
    def _subprocess_offenders(path: Path):
        """Text-mode ``subprocess`` calls with no ``encoding=``.

        The same bug wearing different clothes, and
        ``PYTHONWARNDEFAULTENCODING=1`` is what surfaced it while checking the
        fix for the first one. ``text=True`` decodes the child's output with the
        locale codec, so on Windows ``git log --format=%s`` over this repo's own
        history dies on the first em dash in a commit subject.
        """
        try:
            text, tree = parsed(path)
        except (SyntaxError, UnicodeDecodeError):
            return []
        lines = text.splitlines()
        found = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            if not isinstance(fn, ast.Attribute):
                continue
            if getattr(fn.value, "id", "") != "subprocess":
                continue
            if fn.attr not in ("run", "check_output", "Popen", "call",
                               "check_call"):
                continue
            kw = {k.arg: k.value for k in node.keywords}
            if "encoding" in kw:
                continue
            if any(isinstance(kw.get(flag), ast.Constant) and kw[flag].value
                   for flag in ("text", "universal_newlines")):
                found.append((node.lineno, lines[node.lineno - 1].strip()))
        return found

    def test_no_bare_subprocess_text_mode_anywhere(self):
        root = _SRC.parent
        offenders = []
        for name in self.ROOTS:
            for path in sorted((root / name).rglob("*.py")):
                for lineno, line in self._subprocess_offenders(path):
                    offenders.append(
                        f"{path.relative_to(root)}:{lineno}: {line[:90]}")
        if offenders:
            self.fail(
                "subprocess text=True with no encoding=\"utf-8\" — decodes "
                "the child's output with the locale codec:\n  "
                + "\n  ".join(offenders))

    #: stdlib helpers that open text with the locale codec unless told
    #: otherwise. `tempfile.NamedTemporaryFile(mode="w")` is the one that
    #: actually appeared here; the rest are listed because they are the same
    #: shape and cost nothing to hold.
    STDLIB_TEXT = {("tempfile", "NamedTemporaryFile"),
                   ("tempfile", "TemporaryFile"),
                   ("tempfile", "SpooledTemporaryFile"),
                   ("io", "TextIOWrapper"), ("io", "open")}

    @classmethod
    def _stdlib_offenders(cls, path: Path):
        try:
            text, tree = parsed(path)
        except (SyntaxError, UnicodeDecodeError):
            return []
        lines = text.splitlines()
        found = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            if not isinstance(fn, ast.Attribute):
                continue
            if (getattr(fn.value, "id", ""), fn.attr) not in cls.STDLIB_TEXT:
                continue
            kw = {k.arg: k.value for k in node.keywords}
            if "encoding" in kw:
                continue
            mode = kw.get("mode")
            mode = str(mode.value) if isinstance(mode, ast.Constant) else ""
            # tempfile defaults to binary; only an explicit text mode matters.
            if "b" in (mode or "b"):
                continue
            found.append((node.lineno, lines[node.lineno - 1].strip()))
        return found

    def test_no_bare_stdlib_text_helper_anywhere(self):
        root = _SRC.parent
        offenders = []
        for name in self.ROOTS:
            for path in sorted((root / name).rglob("*.py")):
                for lineno, line in self._stdlib_offenders(path):
                    offenders.append(
                        f"{path.relative_to(root)}:{lineno}: {line[:90]}")
        if offenders:
            self.fail(
                "stdlib text-mode helper with no encoding=\"utf-8\":\n  "
                + "\n  ".join(offenders))

    def test_our_own_commit_subjects_are_what_makes_that_bite(self):
        """Not hypothetical either: this repo's history is full of em dashes,
        and `scripts/retag_releases.py` reads commit subjects through exactly
        that call."""
        import subprocess                                   # noqa: PLC0415
        # The whole history, not the last 400: the subjects went ASCII after
        # V2.67, so by V3.67 the last 400 held none and this failed on any
        # full clone (the owner's PC); CI's shallow clone skips it. The old
        # subjects are still read by scripts/retag_releases.py.
        out = subprocess.run(
            ["git", "log", "--format=%s"],
            capture_output=True, text=True, encoding="utf-8",
            cwd=str(_SRC.parent), check=False)
        if out.returncode != 0:
            self.skipTest("not a git checkout")
        # A shallow clone is not a repo whose history went ASCII. Cloud
        # sessions land on `--depth 50`-ish checkouts, where this sampled 52
        # subjects, found none with an accent in them and failed -- a test
        # asserting a fact about the *clone*, which is the same shape as the
        # V2.79 ingest guard that was asserting a fact about the working tree.
        # Below the sample size the claim is not being tested, so say so.
        subjects = out.stdout.splitlines()
        if len(subjects) < 200 or (_SRC.parent / ".git" / "shallow").exists():
            self.skipTest(f"shallow clone: {len(subjects)} subjects is too "
                          f"small a sample to say the history is ASCII")
        self.assertTrue(any(ord(ch) > 0x7F for ch in out.stdout),
                        "no non-ASCII in any commit subject — check why")

    def test_the_seed_json_is_what_makes_this_bite(self):
        """Not hypothetical. If the seed data were ASCII this guard would be
        pedantry; it is not. The byte that killed seven tests (a photographer's
        Cyrillic name) left with the photo it credited in V3.55, and what is
        left is worse: Windows' cp1252 now reads the file without an error and
        gets the text wrong (a dash, an accent), so an unpinned read passes
        every test and garbles what the app shows."""
        blob = (_SRC.parent / "data" / "plants_master.json").read_bytes()
        self.assertTrue(any(b > 0x7F for b in blob),
                        "plants_master.json is pure ASCII — check why")
        self.assertNotEqual(blob.decode("cp1252", errors="replace"),
                            blob.decode("utf-8"))


class TestTheTestSuiteCanReachItsOwnSummary(unittest.TestCase):
    """Guards against three ways a module has aborted the whole run rather than
    failing a test. Each cost hours to find, because the abort happens in a
    *later* module than the one at fault and prints no test name."""

    def test_every_module_asks_for_the_one_qapplication(self):
        """``tests._support.qapp()`` builds the process's ``QApplication``.

        ``QApplication([])`` leaves Chromium without an ``argv[0]``. Whichever
        module constructs the QApplication first decides this for the whole
        process, and the next ``QWebEngineView`` anywhere in the run dies with
        *"Argument list is empty, the program name is not passed to
        QCoreApplication"* — a process abort, in a module that did nothing
        wrong. Until V3.93 each of 86 modules built its own and this checked
        that each passed a name; now one function builds it, named. (A child
        process a test starts builds its own, in a string this does not read.)
        """
        offenders = []
        for path in sorted(Path(__file__).resolve().parent.glob("test_*.py")):
            for node in ast.walk(parsed(path)[1]):
                if (isinstance(node, ast.Call)
                        and getattr(node.func, "id",
                                    getattr(node.func, "attr", None))
                        == "QApplication"):
                    offenders.append(f"{path.name}:{node.lineno}")
        self.assertEqual(
            offenders, [],
            "use tests._support.qapp(): one QApplication per process, built "
            "with a name, since QApplication([]) aborts any later "
            "QWebEngineView in the run")

    def test_every_window_teardown_closes_before_it_deletes(self):
        """A ``QThread`` destroyed while running is ``qFatal()``.

        Windows stop their workers in ``closeEvent``, so a teardown that calls
        ``deleteLater()`` without ``close()`` leaves live threads on the
        deferred-delete queue. Nothing happens until the next event loop runs —
        which is some unrelated later test opening a dialog, where the process
        aborts with ``QThread: Destroyed while thread '' is still running``.
        ``qt_safety.stop_threads`` is the alternative when a real ``close()``
        is not wanted.
        """
        offenders = []
        for path in sorted(Path(__file__).resolve().parent.glob("test_*.py")):
            lines = path.read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(lines):
                if ".deleteLater()" not in line:
                    continue
                target = line.strip().split(".deleteLater")[0]
                window = "\n".join(lines[max(0, i - 6):i])
                if (f"{target}.close()" in window
                        or f"stop_threads({target})" in window):
                    continue
                # Dialogs and plain widgets own no workers; only the window
                # variables that might.
                if any(w in target for w in ("win", "w1", "_win", "main")):
                    offenders.append(f"{path.name}:{i + 1}  {line.strip()}")
        self.assertEqual(
            offenders, [],
            "deleteLater() on a window without close() or stop_threads() "
            "first — its workers outlive it and abort the run later")

    def test_every_object_on_a_web_channel_has_a_qt_parent(self):
        """A ``QWebChannel`` keeps a bare pointer to each object registered on it.

        ``MapWidget`` built its bridge with no parent, so all that kept it
        alive was the view wrapper's Python attribute. PyQt's ``deleteLater()``
        hands the view to C++, and outside an event loop the deferred delete
        never runs; a garbage-collection pass then cleared the wrapper and
        freed the bridge under a page that was still loading. The page's first
        message to the channel read the freed object: a segfault in
        ``QMetaObjectPublisher::classInfoForObject``, in a later module that
        only pumped events (CI, V2.98). A parent ties the object to the view;
        measured, the view's page and channel are destroyed before it.
        """
        src_root = Path(__file__).resolve().parent.parent / "src"
        offenders, seen = [], 0
        for path in sorted(src_root.rglob("*.py")):
            tree = parsed(path)[1]
            built = {ast.unparse(n.targets[0]): n.value for n in ast.walk(tree)
                     if isinstance(n, ast.Assign) and len(n.targets) == 1
                     and isinstance(n.value, ast.Call)}
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Attribute)
                        and node.func.attr == "registerObject"
                        and len(node.args) == 2):
                    continue
                seen += 1
                obj = node.args[1]
                call = obj if isinstance(obj, ast.Call) else built.get(ast.unparse(obj))
                if call is None or not (call.args or any(
                        k.arg == "parent" for k in call.keywords)):
                    offenders.append(f"src/{path.relative_to(src_root)}:{node.lineno}")
        self.assertGreaterEqual(seen, 2, "the guard no longer finds the bridges")
        self.assertEqual(
            offenders, [],
            "an object registered on a QWebChannel is built without a Qt "
            "parent — Python garbage collection can free it under a live page")


if __name__ == "__main__":
    unittest.main()
