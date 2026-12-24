# The test environment, in full (moved from CLAUDE.md, V3.90)

CLAUDE.md keeps the short version. This is everything it said before V3.90:
what each dependency unlocks, and the process aborts that ended runs with no
summary, with what each one means.

```bash
python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25
```

**Each module runs in its own process, `-j` at a time** (default: the cores, at most 8;
V3.90), longest first by the times it keeps in `.test-times.json`, and each writes every test's
outcome as it happens: **a module that crashes is reported with how it ended, the test it was in
and the end of its output, and the others' results stand.** Until V3.90 one abort lost the whole
run (Chromium losing its graphics context on the owner's Windows PC printed no summary at all).
`--one-process` runs them in one process as before, for a debugger.

**The slow tier (V3.90).** A test or class that takes 10 s or more is marked `@slow("why")`
(`tests/_support.py`) and skips unless `--all` or `RUN_SLOW=1`: the website builds, the
point-cache re-derivations, the 3D render probes. **CI runs `--all`**; at a desk the default leaves
them out. Their skips are counted apart, so `--max-skips` still catches a missing dependency
(13 skip here with every dependency present under `--all`, 12 without it; a missing Qt runtime adds ~156). Mark a new slow test
rather than letting the everyday run absorb it. Read the `RESULT:` line. **Every run also writes
`test-results.txt`** (gitignored; `--report FILE`), in UTF-8 with a heading naming the branch and
commit: the file to ask the owner for. Never ask for the console redirected instead: on Windows
redirected output is in the code page, and the first failure with an arrow in it ended the report.

`tests/__init__.py` gives the suite's QtWebEngine `--disable-gpu`, and `--no-sandbox` as root on
Linux (V3.90): no test needs the graphics card, and a driver fault inside the in-process GPU
thread ends the test process. **Under it Qt WebEngine offers a page no WebGL**, even with
SwiftShader's switches, and the 3D viewer's chunks throw at load. A test that needs the 3D page
running inside Qt runs its window in a child process with `--disable-gpu` taken out and
`_support.SWIFTSHADER` put in, so no other test's process sees either switch:
`tests/test_scene3d_round_trip.py` is the pattern (V4.08). To open a design in the app's own 3D
window with no screen, run `python tools/app_3d_window.py DESIGN OUT` (V4.81): it names the shaders a
second driver refuses and keeps a picture of each view; its docstring says what to install. **Each test process also gets its own data folder and settings, and
on Windows fonts** (V3.90; `tests/test_suite_setup.py`): `APPDATA` / `XDG_DATA_HOME` and
QSettings (as INI) point at a temp folder, because the owner's PC had read the app's real data
folder and a Windows QSettings with no organisation name saves nothing; `QT_QPA_FONTDIR` points
Qt's offscreen platform at a copy of Segoe UI, because on Windows it has no fonts otherwise and
draws every character as a box an em wide (20 tests of what fits failed there and nowhere else).
The render tests find Chrome, then Edge, where Windows installs them. `python -m unittest discover -s tests -t .` still works (every
tier but the slow one, in one process). There is no `pytest` configuration. **A module written as
bare `test_*` functions runs only through a `load_tests` hook** (`tests/_function_tests.py`,
V3.78): five such modules, 166 tests, had never run in CI. Write new tests as `TestCase`s.

**CI runs it (V2.83).** `.github/workflows/tests.yml` runs on every push to a `V*.*` branch and
on pull requests, with the whole Qt stack and rasterio/pyproj installed, then `validate-data`.
Until then the suite ran only inside sessions, most without PyQt6, and a widget test was red from
V2.80 to V2.82 with nobody able to see it. Every process leaves before interpreter teardown, so the
WebEngine segfault described below cannot turn a green run into exit 139.

**The `-t .` is load-bearing (V2.38).** Without it `unittest discover` makes
`tests/` the top-level directory, its modules import as top-level names, and
`tests/__init__.py` is **never imported** — which is where the suite's offline
guard lives. Run it bare and the guard silently does not install, so the tests
go back to reaching the internet. `tests/test_ecoregion_ranges.py` fails loudly
with the right command when that happens.

**`rasterio` and `pyproj` unlock 42 more (found V2.38).** Without them the
raster paths — HRDEM elevation sampling, the offline soil pack — skip. That is
how `hrdem._rasterio_sampler` shipped unable to open a *local* GeoTIFF: it
prefixed GDAL's `/vsicurl/` HTTP reader onto file paths, so its test failed on
every machine with rasterio and skipped, therefore passed, on every machine
without.

```bash
pip install rasterio pyproj    # +42 tests actually run
```

**The suite is offline.** A measured run made **771 live requests** — 465 to
`api.open-meteo.com` from the design generator fetching a real elevation grid,
306 to iNaturalist from the photo warmer — and *nothing needed any of them*:
every fetcher already degrades gracefully. It made the suite slow, flaky and
dependent on somebody else's uptime, and a user on Windows started getting
`HTTP 429` back mid-run. `tests/__init__.py` now raises `URLError` for anything
past the machine (`file://` and localhost still work, since neither is the
internet). `SITEANDPATTERN_ALLOW_NETWORK=1` lifts it; nothing needs it today.

**The guard covers Python's fetches only.** It patches Python's own URL
opening, so a page a test opens in Chromium (the map, the 3D viewer) is a
separate program and can still ask the map-tile servers. A probe test keeps
its page offline with Chromium's own flags (`--no-proxy-server` and
`--host-resolver-rules`, as `_run_probe` in `tests/test_boundary_press.py`
does); a new test that boots `html/map.html` must do the same.

**Every headless Chromium is started with `--disk-cache-size=1` (V4.78)**, and
`tests/test_suite_setup.py` fails on one that is not. Without it each run leaves
a 36 MB profile in `~/.cache/google-chrome-for-testing-headless` that nothing
takes away: two days of tests and pictures filled 54 GB, and tests then failed
for want of disk. With it a run leaves under 1 MB and takes as long. If a
machine's disk is full, look there first; what is in it is only cache.

**A failure it causes must cost nothing (V3.90)**: `terrain` asked each failed
elevation request four times with 3.5 s of pauses, so the suite spent 560 s of
its 25 minutes asleep. Retry only through `http_utils.get_json`, which says why
a request failed, and never on `unreachable`.

**The suite needs PyQt6 *and* the Qt runtime libs**, or ~156 widget tests skip
*silently* — which is how a `NameError` on every PDF export survived four minor
versions behind a green suite. On a bare container:

```bash
pip install PyQt6
apt-get update && apt-get install -y --no-install-recommends libegl1
```

The wheel alone is not enough (`ImportError: libEGL.so.1`), and the apt install
404s without the `update` first. A skipped test proves nothing — check the skip
count, not just the OK.

**And that is still not everything (found V2.38).** Without `PyQt6-WebEngine`
*every* test that drives a real `MainWindow` skips — 47 of them across
`test_undo_redo.py` and `test_app_smoke.py`, including the whole undo/redo
characterisation suite and the only tests that execute `app.py`'s signal
wiring. They skip with a message that reads like an environment limitation
(`No module named 'PyQt6.QtWebEngineWidgets'`) rather than a gap:

```bash
pip install PyQt6-WebEngine        # +47 tests actually run
```

**When no WebEngine wheel matches the installed PyQt6** (V3.76: PyQt6 6.12 had none), build the
window in a side environment rather than skip it: `python -m venv --system-site-packages <dir>`,
then `<dir>/bin/pip install "PyQt6==6.11.*" "PyQt6-WebEngine==6.11.0"`, and run the suite with
`<dir>/bin/python`. V3.76 shipped a signal connected on the wrong object, which stopped the app
opening, because every test that builds the window had skipped.

With it installed the process **exits 139 (segfault) at teardown**, after the
summary — `Release of profile requested but WebEnginePage still not deleted`.
It fires even on a run where zero tests execute, so it is WebEngine shutdown,
not test code. **Read the `Ran N tests … OK` line, not the exit code** — and do
not confuse it with the V2.37 segfault, which was a real use-after-free
(worker threads emitting into deleted widgets, fixed in `src/qt_safety.py`) and
appeared *mid*-run.

**As root, Chromium needs `--no-sandbox`** or QtWebEngine's zygote refuses to start and takes
the process with it, with no summary line. `tests/__init__.py` adds it since V3.90; a test that
starts Python or Chromium with an environment of its own does not inherit it.

## When the run dies with no summary at all (V2.40)

Three distinct process aborts hid behind each other here, and V2.98 found a
fourth, each printing in a *later* module than the one at fault and naming no
test. Three are now guarded by
`tests/test_architecture_guard.py:TestTheTestSuiteCanReachItsOwnSummary` — when
one fires, read the guard, not the abort.

| What you see | Cause |
|---|---|
| `Argument list is empty, the program name is not passed to QCoreApplication` | Some module built `QApplication([])`. The first one wins for the whole process, and the next `QWebEngineView` anywhere aborts. Build it with `tests._support.qapp()`, which names it (guarded since V3.93: no module builds its own). |
| `Running as root without --no-sandbox is not supported` | The flag above, missing from an environment a test built itself. |
| `Fatal Python error: Aborted` in a widget test on Windows, after Chromium logs a lost D3D11 context (V3.90) | The graphics driver failed inside QtWebEngine's in-process GPU thread. `tests/__init__.py`'s `--disable-gpu` keeps the suite off the graphics card; a run that set its own `QTWEBENGINE_CHROMIUM_FLAGS` still gets it added. |
| `QThread: Destroyed while thread '' is still running` | A teardown called `deleteLater()` on a window without `close()`, so `closeEvent` never stopped its workers. Nothing happens until the *next* event loop runs — some unrelated later test opening a dialog. |
| `Fatal Python error: Segmentation fault` with a bare `processEvents()` as the top Python frame; native frame `QMetaObjectPublisher::classInfoForObject` (V2.98) | An object registered on a `QWebChannel` was freed while its page lived on. `deleteLater()` hands a window to C++, the deferred delete never runs outside an event loop, and a garbage-collection pass then frees anything the window's wrappers were the only owner of. Give it a Qt parent. Guarded. |

`python -X faulthandler -m unittest …` is what actually locates these: it prints
the Python frame the abort came from, including the parked worker's stack. When
that frame is only `processEvents()`, the fault is in Qt: run the reproduction
under `gdb -batch -ex run -ex bt --args python …` (gdb is in the container) for
the native frame. A subset that includes `test_app_smoke` needs
`import PyQt6.QtWebEngineWidgets` before any `QApplication`, or its tests skip.

**`tests/test_undo_redo.py`: excluded, and no longer known to crash.** With the
aborts above cleared, it used to segfault (139) *mid-run* in its own `tearDown`,
at `processEvents()` after `deleteLater()`: Chromium tearing a `QWebEngineView`
down in a GPU-less, dbus-less container, once per test, identically on a
stashed tree. **It passed three times in a Linux container on 18 December 2026
(37 of 37, about 52 s)**, with `tests/__init__.py` setting `--disable-gpu` for
every module; which change settled it has not been established. So: it is
still excluded in CI and in the documented command until a CI trial confirms
it; run it alone with `python scripts/run_tests.py tests.test_undo_redo` after
touching anything undoable. If it does crash, the runner ends only that
module's process and reports it as crashed (V3.90).

Each test module redirects the DB to a temp directory (`tests._support.temp_db()`)
so tests never touch the real user DB at `~/.local/share/Site & Pattern/`.

Some tests create temporary git repos via subprocess and disable
`commit.gpgsign` locally in those repos — this is test infrastructure
only, doesn't affect real commits.
