---
name: codebase-map
description: Use when deciding where new code goes (Qt-free core vs _flow glue vs widget vs controller vs db layer), or to find a module's notes. Holds the where-does-my-code-go decision tree, the onboarding reading order, a docs index and a router to the other skills, and says how to use its two reference files (modules.md, grepped by file name and never read whole; reference.md). The subsystem table itself is CLAUDE.md's "Where things are".
---

# Codebase Map

## Purpose

Prairie Crocus is a PyQt6 desktop app for designing native-plant landscapes
(lawn-to-habitat conversion, Alberta/prairies focus). This skill is the router:
read it to know where things live and where your change belongs, then jump to
the specialist skill (see "Deeper dives" at the bottom).

## Where things are: three places, in this order

1. **CLAUDE.md's *Where things are* table** is the subsystem map. It is loaded
   every session and kept current, so this skill does not copy it.
2. **[modules.md](modules.md) holds the notes on a module**: what it is for,
   the rules it carries and why. **Grep it for the module's file name and read
   the row; never read the file whole** (it is 216 KB, and a row is one line):

   ```bash
   grep -n "bed_composition.py" .claude/skills/codebase-map/modules.md
   ```

   Not every module has a row. No row does not mean no rules: read the
   module's docstring. A new module that carries a rule its docstring does not
   gets a row in the same commit.
3. **[reference.md](reference.md)** lists about half the modules by one line
   each, by subsystem. It is a partial list and goes stale silently; the
   module's own docstring wins.

## The app in 30 seconds

- Entry: `main.py` → `src/app.py` `MainWindow`. Left: Leaflet map in
  QWebEngineView (`src/map_widget.py` + `html/map.html` + `html/map/`). Right:
  the side panel's tabs (`src/side_panel_layout.py`).
- Reference data (plant catalogue, fauna, communities) lives in a per-user
  SQLite DB seeded from `data/*.json` — never in the repo tree
  (`src/user_paths.py` is the single source of truth for the directory).
- A design is a single GeoJSON file (`*.perma.geojson`) — a FeatureCollection
  with `element_type`-tagged features (`src/project.py`,
  `docs/PROJECT_FILE_FORMAT.md`).
- Everything headless is deliberately Qt-free and testable under bare `python`
  with stdlib `unittest` (no pytest). The GUI is a thin shell over those cores.
- The product was named **PermaDesign** pre-V1.69; internal identifiers
  (DB filename `permadesign.db`, `src/permadesign_api.py`, the QSettings org)
  keep the legacy name on purpose. User-facing strings come from
  `src/branding.py`.

## Where does my new code go? (decision tree)

1. **Pure computation, data shaping, geometry, scoring, HTTP fetch?**
   → New Qt-free module `src/<feature>.py`. No PyQt6 import, ever. Inject
   fetchers/clients for tests (see `src/wind.py`).
2. **Orchestration that touches MainWindow, threads, or several widgets?**
   → `src/<feature>_flow.py`: free functions taking `main`, wired from
   `src/app.py` `_connect_signals` (see `src/wind_flow.py`,
   `src/wind_shadow_flow.py`). Do NOT add MainWindow methods: it has a
   method ceiling.
3. **New visual element?** → A widget module (`src/<feature>_widget.py`) that
   only paints, or a new tab inside an existing panel. Self-managing windows
   get their own `src/<feature>_window.py` opened via a lambda from the menu.
4. **Reacting to a map gesture / new MapBridge signal?** → Handler belongs
   conceptually to `src/controllers/map_events.py`, but that file is held at
   its number in `OVER_THE_LIMIT` (`tests/test_architecture_guard.py`): write a 2–4 line handler that delegates to a flow
   module, or wire the signal straight to the flow via lambda in `app.py`.
5. **New reference data / query?** → `src/db/schema.sql` + `src/db/<domain>.py`
   + seed JSON in `data/` + `_SCHEMA_VERSION` bump (see the `schema-change`
   and `seed-data` skills).
6. **New map visual?** → JS in the right numbered `html/map/` script (the
   `map-frontend` skill says which owns what) + a typed builder in `src/map_js.py` + a method
   on `src/map_widget.py`. Mind the line limit (1,000; the big files only shrink).
7. **Mutating placed plants?** → Only through `src/project_store.py`
   (`placed-plants` skill). Mutating any feature? Decorate with `@undoable`.
8. **Headless/agent access?** → Extend `src/permadesign_api.py` AND the
   contract snapshots (`agent-api` skill).

## Docs index (`docs/`)

| Doc | One line |
|---|---|
| `docs/DESIGN_PHILOSOPHY.md` | The thirteen principles + "where this lives in the code" + honest State markers. Read before designing features. |
| `docs/plans/` | One plan per release, indexed in `docs/plans/README.md`: the reasoning behind each increment. Write the next one before the work. |
| `docs/homeowner/` | The plan that built the homeowner's path; read a part before changing what it designed (CLAUDE.md says what it is now). |
| `docs/BACKLOG.md` | Everything not yet built, with the owner's pending decisions at its top; shipped rows move to `docs/BACKLOG_ARCHIVE.md`. |
| `docs/ID_LEDGER.md` | Every feature ID and the next free one. |
| `docs/README.md` | **Index of every document here and what it is for — start with this one.** |
| `docs/archive/` | The old roadmaps (`ROADMAP_NEXT.md`, `PHILOSOPHY_ROADMAP.md`, `ROADMAP.md`) and reviews of a passed moment: history, not instructions (V3.90). |
| `docs/REFERENCES.md` | Full bibliography behind the philosophy. Directional only — see the P12 hard rule in `CLAUDE.md`. |
| `docs/AGENT_API.md` | Scripting/CLI/MCP reference (lags the code slightly — the contract test is the truth). |
| `docs/PROJECT_FILE_FORMAT.md` | The `*.perma.geojson` format, feature `element_type`s, schema history. |
| `docs/DATABASE_SCHEMA.md` | SQLite catalogue schema narrative. |
| `docs/BUILD.md` | Run locally + build the 1-click installers. |
| `docs/USER_GUIDE.md` | 5-minute tour of the controls. |
| `docs/3D_SPRITES.md` | Catalogue of procedural 3D plant sprites/archetypes, the live gallery, and the flower-tuning bench. |
| `docs/review.md` | Priorities/history primer for deep-dive code reviews. |
| `docs/DATA_GAPS.md` | Which facts have a source and which do not: its first part is counted from the data (`python scripts/where_facts_stand.py --write`), the rest is how each gap was found. |

## Data, scripts, tests

- `data/` — shipped seed JSON (`plants_master.json`, `garden_plants.json`,
  `fauna_master.json`, `plant_fauna_master.json`, nurseries, bee/lep
  attributes, ecoregions GeoJSON, hardiness zones, prairie fallbacks for
  rainfall/soil/wind). Changing these meaningfully ⇒ `_SCHEMA_VERSION` bump.
- `scripts/` — offline data tooling (catalogue checks `check_plant_data.py`,
  flora/fauna expanders, sprite renderers, DOCX export) + `scripts/packaging/`.
- `tests/` — stdlib `unittest` only. The suite: see CLAUDE.md, *Running
  tests* (`python scripts/run_tests.py --exclude tests.test_undo_redo
  --max-skips 25`; read its `RESULT:` line). Qt-dependent tests skip
  headless, and a skipped test proves nothing. Every DB test points the database at a tempdir BEFORE importing
  consumers; `tests/_support.py` holds that (`temp_db()`), the `QApplication`,
  Node and headless Chromium. The suite doubles as the architecture's
  enforcement: guard tests fail builds on line-limit/contract/path violations.

## Onboarding reading order

1. `CLAUDE.md`, then skim `docs/DESIGN_PHILOSOPHY.md` (the thirteen principles).
2. `src/project.py` + `docs/PROJECT_FILE_FORMAT.md` — the data model.
3. `src/project_store.py` — the placed-plant invariant.
4. `src/app.py` down through `_connect_signals` — how everything is wired.
5. `tests/test_architecture_guard.py` — the line limit, the method ceiling and the frozen contracts.
6. One exemplar triad end-to-end: `src/wind.py` → `src/wind_flow.py` →
   `src/wind_rose_widget.py` → its wiring in `src/app.py`.
7. `src/permadesign_api.py` + `examples/agent_session.py` — the headless view.

## Deeper dives (skills in .claude/skills/)

- **add-feature** — end-to-end feature playbook (triad pattern, the line limit, wiring, docs).
- **generate-design** — Plan My Yard: rank → deterministic placement → critic pipeline + Habitat Score (one rule-based planner since V3.92).
- **placed-plants** — the ProjectStore single-write-path rule.
- **agent-api** — scripting facade / CLI / MCP and the frozen contract.
- **schema-change**, **seed-data** — DB schema and shipped JSON changes.
- **offline-packs** — terrain/building/soil pack pattern.
- **external-data** — Open-Meteo/OSM/SoilGrids fetchers + caching + fallbacks.
- **map-frontend** — Leaflet JS split, MapBridge, `src/map_js.py` builders.
- **geo-projection** — lat/lng math via `src/projection.py`.
- **scene-3d** — Scene JSON contract and the three.js viewer.
- **testing**, **debugging**, **verify**, **run** — proving and driving the app.
- **start-work** — branch convention (`V<major>.<minor>`) and session setup.
- **philosophy-check** — principle fit, anchors, State markers, the P12 rule.
- **release-packaging** — installers, GitHub Releases, in-app updater.
- **legacy-lessons** — the incident ledger: why each guard/convention exists.
