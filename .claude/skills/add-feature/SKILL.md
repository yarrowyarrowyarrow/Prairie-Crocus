---
name: add-feature
description: End-to-end playbook for adding a feature to Prairie Crocus. Use when adding a feature, extending MainWindow, adding a menu item, panel tab, overlay, analysis, or background fetch. Covers the philosophy-fit check, the Qt-free core + _flow + widget triad, the controller shim pattern, the architecture guard's line limit and method ceiling (and what to do when one trips), signal/menu wiring from app.py, tests to add, and the docs to update.
---

# Adding a Feature

## Purpose / when to use

Any new user-visible behaviour: a new analysis, overlay, data fetch, panel
section, menu action, import, or generator improvement. The repo enforces its
architecture with tests — a feature built "the obvious PyQt way" (fat method on
MainWindow, logic in a widget) will FAIL the build. Follow this playbook and
the guards work for you instead.

## Step 0 — Philosophy fit (before designing anything)

This app is opinionated. Work that ignores the philosophy is "technically fine
but spiritually off" and tends to get reworked.

1. Skim `docs/DESIGN_PHILOSOPHY.md` — find which of the thirteen principles your
   feature serves. If none, question the feature.
2. Check `docs/BACKLOG.md` and `docs/ID_LEDGER.md` — your feature may already
   exist as an F-number with its reasoning written down. Use it; if it is new,
   take the next free ID from the ledger.
3. **HARD RULE (P12):** never encode Indigenous ecological knowledge into data,
   recommendations, or UI without documented free, prior, and informed
   consent. If the task drifts that way, stop and raise it with the user.
4. Ship ranges and confidence, not false precision (P9) — e.g.
   `src/chickadee_scenario.py` reports a capacity *range* against a need range.

## The architecture in one picture

```
Qt-free core          orchestration/glue         Qt display
src/<feature>.py  →   src/<feature>_flow.py  →   src/<feature>_widget.py
(pure math, fetch,    (free functions taking     (paints only; zero maths)
 parse, geometry;      `main`; threads; pushes
 injectable fetchers)  results into panels/map)
        ↑ wired together from src/app.py:_connect_signals / _build_menu
```

Exemplar to copy — the wind feature (V1.67/68):

- `src/wind.py` — Qt-free: Open-Meteo fetch (`fetch_historical_wind`), pure
  aggregation (`compute_wind_rose`), DB-cached `get_wind_summary(…, _fetcher=…)`
  with an injectable fetcher, and `wind_rose_geometry` which pre-computes
  wedges **so the widget stays dumb**.
- `src/wind_flow.py` — free functions taking `main`: `fetch_wind_for_site`
  has a worker fetch beside the window, applies results to `main.analysis_panel`,
  persists to `site_config`, falls back to `data/wind_fallback_prairie.json`
  offline. Note the `_HAVE_QT` guard so the module still imports Qt-free.
- `src/wind_rose_widget.py` — a small QPainter widget; `set_block(dict)` +
  `paintEvent`. No network, no math beyond bearing→angle.
- Wiring in `src/app.py` `_connect_signals`:
  `page.wind_data_requested.connect(events._on_fetch_wind_requested)`
  — and that controller method is 2 lines: import `wind_flow`, delegate.
- JS-overlay variant: `src/wind_shadow.py` (shapely geometry, Qt-free) +
  `src/wind_shadow_flow.py` (pushes casters/angle to the map; live scrub is
  JS-only, Python recomputes the authoritative merge on commit). Since V5.13
  the flow **wires itself**: `install(main)` holds every connection of its page
  and `app.py` has the one line that calls it, because both MainWindow and
  `src/controllers/map_events.py` are full.
- Tests: `tests/test_wind.py` (temp-DB + monkeypatched `wind._http_get_json`),
  `tests/test_wind_shadow.py`.

## The procedure

1. **Branch and plan**: work happens on the next `V<major>.<minor>` branch,
   never a `claude/*` one (CLAUDE.md, *Branch naming convention*; the
   `start-work` skill). Then write `docs/plans/V<n>-<slug>.md` and its index
   row in `docs/plans/README.md` first, before the code, and amend it as
   you learn (CLAUDE.md, *Save the plan*).
2. **Philosophy fit** (Step 0 above). Note the principle number(s).
3. **Write the Qt-free core** `src/<feature>.py`. Rules:
   - No `PyQt6` import. Network via `src/http_utils.py:http_get_json`, always
     returning `None` on failure (network-graceful, never raising into the UI).
   - Make external effects injectable (`_fetcher=…` parameter) for tests.
   - Cache expensive fetches in the DB (see `wind_cache` usage in
     `src/wind.py`) or fall back to a bundled `data/*fallback*.json`.
   - If strongly aligned with a principle, put the anchor in the module
     docstring: `Design principle P# — see docs/DESIGN_PHILOSOPHY.md`
     (`tests/test_philosophy.py` validates the number is 1–13).
4. **Write the flow module** `src/<feature>_flow.py` if the feature touches
   MainWindow state, threads, or multiple widgets. Free functions taking
   `main` as first arg. Off-thread work = a worker object with a `run` and a
   `done` signal (copy `src/wind_flow.py:_WindFetchWorker`), handed to
   `qt_safety.thread_for(worker, main).start()`, which keeps it while it runs
   and lets go of it after. Never `moveToThread` or a `QThread` of your own.
5. **Write the widget/UI**, if any: a paint-only widget module, a new sub-tab
   on an existing panel (panels emit signals; they never reach into `main`),
   or a self-managing `src/<feature>_window.py` opened from the menu via
   lambda.
6. **Wire it from `src/app.py`** (see next section). Prefer, in order:
   lambda → flow function; signal → existing controller method; only lastly a
   new MainWindow shim (the method ceiling is close — see Pitfalls).
7. **Feature mutates `project["features"]`?** Route placed-plant writes
   through `src/project_store.py` (see the `placed-plants` skill) and decorate
   the mutating handler with `@undoable("label")` from
   `src/controllers/undo_support.py` — that alone makes it undoable.
8. **Tests** (stdlib `unittest`, no pytest):
   - Core: pure unit tests. If it touches the DB, `from tests._support
     import temp_db` and call `temp_db()` **before** importing consumers (the
     header of `tests/test_wind.py` shows it). Do not hand-roll the redirect.
   - If you added a MainWindow shim: nothing to do —
     `tests/test_controller_shims.py` statically checks every
     `self._<controller>.<method>()` in `MainWindow` resolves to a real
     controller method.
   - Qt widgets: AST-level or smoke tests that skip headless (pattern in
     `tests/test_app_smoke.py`).
9. **Docs**: mark the F-number shipped in `docs/ID_LEDGER.md` and move its
   `docs/BACKLOG.md` row to `docs/BACKLOG_ARCHIVE.md` (see `philosophy-check`), and
   upgrade the principle's **State** marker in `docs/DESIGN_PHILOSOPHY.md` if
   your feature genuinely moved it (gap → partial → strong). Keep these honest
   — an inflated State marker is worse than none. **A new module gets a row
   in `.claude/skills/codebase-map/modules.md` in the same commit when it
   carries a rule its docstring does not** (grep that file, never read it
   whole).
10. **Validate** (see Validation) and run the app end-to-end before declaring
    done.
11. **Hand back a test plan**: end the reply with *How to test this*, as
    CLAUDE.md's *Hand back a test plan* sets out (click path, preconditions,
    what to see, what broken looks like, what you could not test).

## Wiring from app.py

- **Menu**: add to `MainWindow._build_menu`. For self-managing windows use a
  lambda, not a method — existing comment in `src/app.py`: *"Lambda (not a
  MainWindow method) on purpose: the window manages itself in
  src/scene3d_window.py and the architecture guard's method ceiling"*.
- **Signals**: in the feature's own `install(main)`, called once from
  `MainWindow._connect_signals`. Three sanctioned shapes, all in
  `src/wind_shadow_flow.py:install` and `src/follow_design.py`:
  1. panel signal → existing controller method:
     `page.wind_data_requested.connect(events._on_fetch_wind_requested)`
  2. panel signal → lambda → flow function:
     `page.wind_angle_changed_live.connect(lambda d: on_angle_live(main, d))`
  3. any edit → flow reaction: a call in `src/follow_design.py`, which hears
     every change to the design, however it was made
     (`wind_shadow_flow.request(main)`); not a map signal of your own, which
     hears only a dragged plant
- **New map JS?** Add the function in the right `html/map/0*.js` file, a typed
  builder in `src/map_js.py`, and a thin method on `src/map_widget.py`. Never
  format JS strings inline elsewhere (see the `map-frontend` skill).

## The architecture guard: one line limit, one method ceiling

`tests/test_architecture_guard.py:TestStructuralCeilings` (V3.93):

- **Every file of the app's own stays at or under 1,000 lines** (`LINE_LIMIT`:
  `src/**/*.py`, and `html/`'s JavaScript and pages but `vendor/`).
- **The files already over it are each held at a number** in
  `OVER_THE_LIMIT`, and those numbers only come down. Read the table there,
  not a copy of it. `src/app.py` and `src/controllers/map_events.py` are
  among them: **a line added to one of these needs a line taken out of it.** A file that
  shrinks more than 20 lines under its number has the number brought down to
  it (the test says so), and one that falls under 1,000 leaves the table.
- **`MainWindow` is capped at 140 methods**
  (`test_mainwindow_method_ceiling`).

**When one trips: extract, don't raise.** The correct responses:

- MainWindow method ceiling → don't add the method. Use a lambda or wire the
  signal straight to a controller/flow function.
- A big file at its number (`map_events.py`, say) → new handlers are 2–4 lines
  delegating to a `src/<feature>_flow.py`; or bypass the controller entirely
  and wire the signal to the flow from `app.py`.
- A file reaching 1,000 → move a piece that is one thing (an overlay, a tool,
  a section of a page) to a module or numbered chunk named for it. Never split
  at an arbitrary line just to get under, and never raise a number.

## Pitfalls & gotchas (real ones)

- **`MainWindow` has a method ceiling.** Going
  past it fails
  `tests/test_architecture_guard.py:test_mainwindow_method_ceiling`. This is
  by design — it forces the flow-module pattern. Note the existing trick:
  `_project`/`_placed_plants` are `property(lambda …)` class attributes, not
  `@property` methods, precisely so they don't count.
- **`map_events.py` has no headroom**: it is held at its number in
  `OVER_THE_LIMIT`. A
  "small" handler there breaks the build. Delegate immediately (see `_on_fetch_wind_requested` — 2 lines).
- **Shim typos fail at click-time, not import-time.** That's why
  `tests/test_controller_shims.py` exists (the V1.40 fallout). If you rename a
  controller method, grep `src/app.py` for its shim.
- **Moved constants leave dangling references.** `tests/test_imports_resolved.py`
  catches `_UPPER_CASE` names referenced in function bodies but no longer
  defined/imported — the exact V1.40 `plant_panel` split regression. Run it
  after any move.
- **Qt import in a core module silently breaks headless tests + the agent
  API.** If a flow module must define a QObject worker, guard it like
  `src/wind_flow.py` (`try: from PyQt6… except ImportError`).
- **Work beside the window goes through `qt_safety.thread_for`** (F505). By
  hand it has gone wrong both ways: a worker nobody kept was collected mid-run
  and the app crashed, and one moved to its thread died there and froze the app.
- **`_mark_modified()`** after every project mutation, or Save/autosave and
  the title-bar `*` silently stop reflecting the change.
- **AnalysisPanel tabs:** every `_build_*_tab` must call `addTab` inside
  itself — a misplaced `addTab` once made the Habitat tab vanish; the guard
  (`TestAnalysisPanelTabsRegistered`) now enforces it.
- **Don't hand-edit the docs' State markers casually** —
  `tests/test_philosophy.py` checks structure, but honesty is on you: the doc
  explicitly tracks *strong / partial / gap* per principle.

## Key files

| Path | Why you'll open it |
|---|---|
| `src/app.py` | `_build_menu`, `_connect_signals`, controller construction, shim examples. |
| `src/wind.py` / `src/wind_flow.py` / `src/wind_rose_widget.py` | The canonical triad to copy. |
| `src/wind_shadow.py` / `src/wind_shadow_flow.py` | The JS-overlay + live/commit variant. |
| `src/controllers/undo_support.py` | `@undoable` — one decorator = exhaustive undo. |
| `src/controllers/map_events.py` | Where gesture handlers live (delegate-only now). |
| `tests/test_architecture_guard.py` | The line limit, the method ceiling + frozen API contract. |
| `tests/test_controller_shims.py` | Shim → controller-method resolution guard. |
| `docs/DESIGN_PHILOSOPHY.md` / `docs/ID_LEDGER.md` / `docs/BACKLOG.md` | Principle fit, F-numbers, what is open. |

## Validation

```bash
# The guards your feature is most likely to trip:
python -m unittest tests.test_architecture_guard tests.test_controller_shims tests.test_philosophy -v

# If you touched placed-plant state:
python -m unittest tests.test_project_store -v

```

The suite: see CLAUDE.md, *Running tests*
(`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`;
read its `RESULT:` line).

All must pass. Then actually run the feature (GUI or via the
headless facade — see the `agent-api` skill for driving features without a
display) before calling it shipped.
