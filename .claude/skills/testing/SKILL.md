---
name: testing
description: Use when running the test suite, writing a new test, or when a guard test tripped and you need to know whether to fix your code or update a snapshot. Covers scripts/run_tests.py and its RESULT: line (the suite, the slow tier, one module, one test), the skip count, what the offline guard does and does not block, the temp-DB redirection template, offscreen-Qt and optional-dependency skips, and a catalogue of every guard test with the correct response when it fails.
---

# Testing

The suite is **stdlib `unittest` only** — there is no `pytest` config. Every
test module redirects the DB to a temp directory (`tests._support.temp_db()`),
so tests never touch the real user DB.

## Running

```bash
# The suite (from the repo root): each module in its own process, several at
# a time, the slow tier left out. Read the RESULT: line. The same report is
# saved in test-results.txt (UTF-8, gitignored): the file to share.
python3 scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25

# Everything, the slow tier too (what CI runs)
python3 scripts/run_tests.py --all --exclude tests.test_undo_redo --max-skips 25

# One module
python3 -m unittest tests.test_project_store -v

# One class or one test
python3 -m unittest tests.test_architecture_guard.TestAgentApiContract -v
python3 -m unittest tests.test_philosophy.TestBranding.test_app_name_is_prairie_crocus -v
```

### What the suite does (V3.90)

- **About 7,000 tests; the fast tier takes a few minutes on four cores**, the
  whole suite about five. Until V3.90 a run took 25 minutes in one process, a
  third of it asleep in the elevation fetch's retries.
- **The slow tier**: a test or class that takes 10 s or more is marked
  `@slow("why")` from `tests/_support.py` and skips unless `--all` or
  `RUN_SLOW=1`. Its skips are counted apart, so `--max-skips` still catches a
  missing dependency. Mark a new slow test; take the mark off one made fast.
- **A crash ends one module, not the run**: the runner names how the process
  ended, the test it was in, and the end of its output.
- **13 skips with every dependency present under `--all`, 12 without**; a missing Qt runtime adds ~156,
  WebEngine 47, rasterio 42 (below). A skipped test proves nothing.
- **GitHub's machine skips 25, the most it is allowed, so one more test that
  skips there fails the run** (V5.05: none failed, and it was red). Eight of
  those wanted `pdftotext` until V5.11, which it does not have and a session
  does. To read a printed page ask what was written on it: `printed(project)`,
  `section(said, title)` and `faults(said)` in `tests/_support.py`.
- `python3 -m unittest discover -s tests -t .` still works, in one process,
  without the slow tier. It excludes nothing, so it runs `tests.test_undo_redo`
  too.
- **`tests/test_undo_redo.py` is still excluded in CI and in the documented
  command until a CI trial confirms it.** It used to crash a container; it
  passed three times in a Linux container on 18 December 2026 (37 of 37, about
  52 s). Run it alone after touching anything undoable:
  `python3 scripts/run_tests.py tests.test_undo_redo`.
- **The offline guard covers Python's fetches only** (`tests/__init__.py`). A
  page a test opens in Chromium can still ask the map-tile servers, unless the
  test passes the flags that stop it (`tests/test_boundary_press.py`,
  `_run_probe`).

### Fast, dep-light guard-only pass

These are pure file/AST/DB reads — fast, and they need no Qt:

```bash
python3 -m unittest tests.test_architecture_guard tests.test_philosophy \
  tests.test_project_store tests.test_imports_resolved \
  tests.test_skill_library -v
```

### The suite is green on Linux and that is evidence about Linux (V2.78)

The author ran the full suite on Windows and got **seven errors nobody here
could see**: `Path.read_text()` and the builtin `open()` decode with the
*locale* codec, which is cp1252 on Windows, and `data/plants_master.json`
carries 966 non-ASCII bytes that cp1252 cannot decode. Every one passed on
every Linux machine.

Python ships the instrument for this. Run it before believing a green suite:

```bash
PYTHONWARNDEFAULTENCODING=1 python3 -W error::EncodingWarning \
  -m unittest discover -s tests -t .
```

`PYTHONWARNDEFAULTENCODING=1` makes every locale-default text operation emit
`EncodingWarning`; `-W error::EncodingWarning` turns those into hard errors, so
a latent Windows crash fails here instead of on the author's machine. It found
**three separate shapes** of the same bug — bare `read_text`/`open`,
`subprocess(text=True)`, and `tempfile.NamedTemporaryFile(mode="w")` — of which
only the first was actually crashing.

All three are now guarded statically by
`TestEveryTextFileReadPinsItsEncoding`, so the strict run should stay clean;
reach for it when adding code that touches files or spawns processes.


**The whole test environment** (what each optional dependency unlocks, how to
install it, and the table of process aborts that end a run with no summary) is
[environment.md](environment.md), moved from CLAUDE.md in V3.90.

## The temp-DB pattern (copy-paste template)

Every DB-touching test points `src.db.plants` at a temp folder **before**
`init_db()` runs, so nothing hits `~/.local/share/Site & Pattern/`.
`tests/_support.py` does it (V3.93), with a catalogue this run has already
seeded copied in, so `init_db()` finds it current and returns in milliseconds
instead of seeding for 0.8 s:

```python
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Point the DB at a temp folder BEFORE importing anything that opens it.
from tests._support import temp_db      # noqa: E402
_TMP_DIR = temp_db()                    # or temp_db("my.db")

from src.db.plants import init_db, get_connection   # noqa: E402

class TestThing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()                              # finds the copy current
    # ... tests use get_connection() etc.
```

The ordering (point the database, *then* import the things that open it) is
load-bearing. **Not `temp_db()`** for a module that changes what is seeded
before `init_db()` (a fixture file in place of a shipped one): the copy would
be found current and the fixture never read; redirect by hand there, as
`_support.temp_db` does, with an empty folder. `tests/test_suite_setup.py`
counts the modules that redirect by hand (`OWN_DATABASE`), and that number only
falls. `tests/test_polycultures.py` also asserts the DB never lands inside the
source tree; don't defeat that.

The other shared pieces in `tests/_support.py`: `qapp()` (the one
`QApplication`, named; `test_architecture_guard` fails a module that builds its
own), `node()` / `run_node(script)` / `skip_without_node` (the map's and the
viewers' JavaScript under Node), `headless_dom(page, *flags)` and
`SWIFTSHADER` (one of `html/`'s probe pages in headless Chromium), and
`@slow("why")`. **`headless_dom` serves the map and the 3D viewer with the
app's Content-Security-Policy** (V4.44), plus `'unsafe-eval'` for the probes'
frame `eval`, and raises on any report: *"<page> broke the page's
Content-Security-Policy: csp: … refused …"* means the page did something the
app would refuse (an inline handler, an outside host), so fix the page or the
probe, never the policy. `scripts/render_yard.py` does the same for the yard
sheets. **A test that holds the viewer's clock in its own hands** has its eased
movements begin by that clock too (`addTween` notes `performance.now()`):
GitHub's machine is four times slower at a page, and there the computer's own
clock overtook the test's (V5.30, `tests/test_come_to_it.py`).

## Offscreen Qt tests

Qt-touching tests set the platform to offscreen **before importing Qt**:

```python
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")   # before any Qt import
```

and gate the class on Qt being importable:

```python
@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestAppSmoke(unittest.TestCase):
    ...
```

See `tests/test_app_smoke.py` and `tests/test_plant_panel_smoke.py`. When
PyQt6 *is* installed, run a Qt smoke test with:

```bash
QT_QPA_PLATFORM=offscreen python3 -m unittest tests.test_app_smoke -v
```

Optional-dependency gates follow the same shape with a module capability
flag, e.g. `@unittest.skipUnless(sg._HAVE_SHAPELY, "shapely not installed")`
in `tests/test_shadow_geometry.py`.

## Conventions for new tests

- One file per subsystem, named `tests/test_<subsystem>.py`; mirror the
  temp-DB header if it reads the DB.
- Prefer Qt-free assertions on core logic; reserve offscreen-Qt tests for
  widget wiring you can't check any other way.
- If your change adds a table/column or seed rows, the test belongs
  alongside a `_SCHEMA_VERSION` bump — see the `schema-change` skill.
- If your change edits `data/*.json`, add/extend a `data_quality` check —
  see `seed-data`.

## Guard-test catalogue — what trips and the correct response

Guard tests encode institutional decisions. When one fails, the default is
**fix your code**; only occasionally is the right move a *deliberate* edit
to the snapshot the test defends.

| Guard test | Protects | When it fails, you… |
|---|---|---|
| `tests/test_architecture_guard.py` `TestEveryTextFileReadPinsItsEncoding` | Every text file read/write, `subprocess(text=True)` and text-mode `tempfile` pins `encoding="utf-8"` | …**add the encoding**, never suppress. The locale codec is never the right answer here: it is UTF-8 on Linux and cp1252 on Windows, and the seed JSON and this repo's own commit subjects both break cp1252. Note the guard is tree-wide on purpose — V1.95 fixed this in one file with a one-file guard and it came back in V2.75. |
| `tests/test_architecture_guard.py` `TestStructuralCeilings` | One 1,000-line limit for the app's own files, the 18 bigger ones (19 until `src/scene_contract.py` came under in V4.25) held at their V3.93 size and only shrinking, + MainWindow method cap (V3.93) | Over the limit: **extract** a piece that is one thing into a module/controller — see `add-feature`; never raise a number in `OVER_THE_LIMIT`. *"N under its number; write N in"*: a big file shrank, so bring its number down. |
| `tests/test_geometry.py` `NoCopyGrowsBack`, `tests/test_projection.py` `TestTheConstantIsWrittenOnce` | One point-in-polygon loop (`src/geometry.py`) and one literal `111320` (`src/projection.py`) in `src/` (V3.93) | Call `geometry.in_ring` / `point_in_ring` / `signed_area`, and read `projection.M_PER_DEG_LAT` or use `Projector`; never copy the loop or the number. |
| `tests/test_architecture_guard.py` `TestAgentApiContract` | The frozen scripting/MCP surface (`EXPECTED_*` maps) | …if the API change was intended, **deliberately** update the map; if not, you broke the surface — revert. See `agent-api`. |
| `tests/test_architecture_guard.py` `TestAnalysisPanelTabsRegistered` | Every `_build_*_tab` actually calls `addTab` (a real regression where a tab vanished) | …make your `_build_*_tab` register its tab; don't move `addTab` into a setter. |
| `tests/test_philosophy.py` | Doc documents all thirteen themes; every `Design principle P#` anchor names a real principle; app name flows from `src/branding.py` | …fix the anchor/doc/branding. See `philosophy-check`. |
| `tests/test_project_store.py` | Single write path — no direct `_placed_plants` mutation in `src/` | …route the mutation through `ProjectStore`. See `placed-plants`. |
| `tests/test_controller_shims.py` | Controllers stay wired to MainWindow via shims | …keep the shim; put behaviour in the controller/module. |
| `tests/test_imports_resolved.py` | Every `src/` module imports cleanly (catches typos, bad lazy imports) | …fix the import; often a missing optional-dep guard. |
| `tests/test_safety_filters.py` | Plant safety-tag filtering behaves | …fix the data/filter; never weaken a safety filter to pass. |
| `tests/test_resource_path.py` | Frozen-build resource resolution via `resource_path` | …resolve bundled files through `src/resources.py`, not `__file__` joins. |
| `tests/test_js_names.py` | Every function the 3D viewer's and the map's chunks call by bare name is declared in some chunk or the page (V3.37: V3.22 deleted `buildStructures` and every 3D scene push threw for fifteen releases) | …declare the function, or fix the call. A browser built-in it does not know goes in `BROWSER`, never a project function. |
| `html/probe_watch.js` + `tests/test_scene3d_render.py` `fail_on_viewer_errors` | A 3D probe whose viewer throws **fails** instead of skipping as "no WebGL" (the V3.22–V3.37 masking) | …read the error it names: it is the viewer's. Only `permaBootError` (no WebGL) still skips. |
| `tests/test_page_policy.py` `WhatThePagesKeepToTest`, and any `headless_dom` probe of the map or the 3D viewer | The pages' Content-Security-Policy (V4.44): no inline handler, no string evaluated, every tile host the map's scripts name in `web_assets._POLICY_HOSTS` and credited in `src/services.py` | …**change the page, not the policy**: an `onclick=` becomes a listener (see `12-legend.js`, `01-core.js`); a new tile host goes in `_POLICY_HOSTS` and `services.py` together. Never add `'unsafe-inline'` or `'unsafe-eval'` to the app's `script-src`. |
| `tests/test_advanced_tools.py` `test_a_sentence_that_points_somewhere_points_at_something_there` | Every "Site → Notes" and "the Notes page" in the app's prose names a control of the real window, and one the simple app hides says so (V5.09: a message named a button gone for thirty releases) | …name the control as it is called now, or say *with Advanced tools on*. A module whose words are met only with the tools on goes in `WITH_THE_TOOLS`, with the reason. |
| `tests/test_community_words.py` | A ready-made community names only the plants it holds, in the simple app's words (V5.09) | …change its words with its plants, and bump the schema. A plant it may name without holding (what it grows under) goes in `NOT_ITS_OWN`. |
| `tests/test_skill_library.py` | This skill library (frontmatter, dead paths, index) | …fix the skill: update a moved path, add the missing `SKILL.md`, or list it in `.claude/skills/README.md`. **It reads the tree, so it passes here on a folder this session made and git ignores** (anything under `data/fetched/` a script wrote), and fails in CI's clone (V4.35): never name such a folder as a path in a skill, and before a push re-run it with those folders moved aside. |

## Pitfalls

- **A green suite is necessary but not sufficient** for UI-visible changes —
  many widgets only get an offscreen smoke test, and the map/3D pages are
  exercised only by the headless-Chromium probe tests, which need a Chromium
  (`_find_chromium`). See the `verify` skill for the gap.
- **A module has 20 minutes, and on GitHub it shares four processors with
  three others: what takes a minute here has taken seven there.** V4.88's and
  V4.92's Tests jobs went red with no test failed: the module that takes a
  picture of every made plant was stopped at its 20 minutes. So a module that
  takes over two minutes here is divided, or draws its pages two at a time
  (`tests/test_hand_models_drawn.py`, V4.93; in two halves since V4.96, by one
  `SHARE`). A page that takes pictures with
  nobody watching says `alone: true` to `permaSnapshot` (V4.90), or the viewer
  draws its whole window again after each one: five times the picture. A test
  that waits for the viewer to settle need not draw the frames meanwhile
  (`tests/test_kept_months.py`: `settled`; `tests/test_waves.py`: `looked`).
- **The viewer's own loop draws only a corner on a test's page, and stops when
  the title says what the page found** (V5.12, `html/probe_watch.js`, and `_PAGE`
  in `tests/test_quick_scene.py`; those frames were half of what the 3D tests
  took, and on some runs ten times a page's own work). **So a page draws what it
  reads itself**: `permaSnapshot`, or `renderer.render` and the read in one go,
  never what the loop left on the canvas. A page of plants says `grass: false`
  (`html/yard_probe.html`): at Lifelike the lawn is 370,000 triangles a picture.
- **A test that fails only sometimes waits for something it has not named**
  (V5.03, twice). Turning Qt's loop four times is not "settled" in a window
  that holds the map: Chromium's messages can take every turn, and a widget just
  added to a page on screen is shown by an event of its own. Follow
  `processEvents()` with `sendPostedEvents()` (`tests/test_design_tab.py`:
  `_settle`). A picture of wind or water names the `moment` it is held at
  (`html/yard_probe.html`). Run a new module several times before the push.
- **GitHub's letters are wider than a session's**: DejaVu Sans there, Inter
  here. V5.03's Tests job went red for two pages some 10 px too wide, and a
  V5.10 test would have for a name that folds elsewhere. After changing a
  widget's size or words, run its modules that way too:
  `FONTCONFIG_FILE=$PWD/tests/fonts/dejavu.conf python scripts/run_tests.py
  tests.test_list_photos`. A test asks its own lettering how much room a word
  needs (`QFontMetrics`) and never assumes a number.
- **Don't add a real network call to a test.** The slow tests are a known
  tax; new tests must stub the fetch (see `external-data` for how existing
  tests inject a fake `fetch_json`).
- **Patch the DB globals before importing DB-openers**, or your test writes
  to the real user DB.
- Skips are green, and **a skip reason is a claim to check**, not a fact. "the
  probe never reported — no WebGL" skipped three render gates on every CI run
  from V3.22 to V3.37 while the viewer threw on every scene push; "no Chromium
  binary" skipped every browser test in sessions because the finder did not
  know `chrome-linux64`. Read the runner's skip reasons, and install the dep
  (or point `CHROME=` at a browser) when one names something you have.

## Key files

| Path | What |
|---|---|
| `tests/test_uses_junction.py` | Cleanest temp-DB header to copy. |
| `tests/test_polycultures.py` | Temp-DB + "DB not in source tree" assertion. |
| `tests/test_app_smoke.py` | Offscreen-Qt MainWindow smoke; `_qt_available()` gate. |
| `tests/test_plant_panel_smoke.py` | Offscreen-Qt widget smoke. |
| `tests/test_architecture_guard.py` | The line limit, the method ceiling + frozen API contract. |
| `tests/test_philosophy.py` | Philosophy anchors, themes, branding. |
| `tests/test_project_store.py` | Placed-plant single-write-path guard. |
| `tests/test_skill_library.py` | Skill-library guard. |

## Validation

```bash
python3 scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25   # RESULT: OK
```
