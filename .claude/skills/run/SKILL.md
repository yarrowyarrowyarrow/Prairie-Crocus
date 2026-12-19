---
name: run
description: Use when launching the app or a satellite entry point — the PyQt6 GUI (python main.py), the headless CLI (python -m src.cli), the MCP server, examples/agent_session.py, or the packaging scripts. Covers local GUI launch and its dependencies, how to check what a container has installed and launch offscreen, first-launch DB creation and seeding in the per-OS data folder, and how to get a clean first launch without touching anyone's saved designs.
---

# Running the app and its entry points

## Entry points at a glance

| Command | What it starts | Needs a display? | Needs PyQt6? |
|---|---|---|---|
| `python3 main.py` | The full GUI (`src.app.MainWindow`) | Yes (or offscreen) | Yes |
| `python3 -m src.cli <sub>` | Headless CLI over the facade | No | No |
| `python3 -m src.mcp_server` | MCP stdio server | No | No (needs `mcp` SDK) |
| `python3 examples/agent_session.py` | Worked facade example | No | No |
| `python3 -m src.permadesign_api` (import) | Scripting facade | No | No |

## Local GUI launch

```bash
python3 -c "import PyQt6"   # silent means Qt is installed; an error means it is not
python3 main.py
```

`main.py` installs a Qt warning-message filter, then constructs
`MainWindow`. It requires the deps in `requirements.txt` — notably PyQt6 and
PyQt6-WebEngine (the map is Leaflet inside `QWebEngineView`). On first launch
the app creates and seeds the user DB (see "First launch" below).

### `requirements.txt` vs `requirements-optional.txt`

- **`requirements.txt`** — everything the GUI and both installers need: PyQt6 +
  WebEngine, `python-docx`, `certifi` (HTTPS certs, see `debugging`),
  `shapely` (footprint shadows; `src/shade.py` falls back to circles without
  it, but it is a required install) and `numpy`.
- **`requirements-optional.txt`** — `rasterio` and `pyproj` only (soil GeoTIFF
  sampling, NRCan HRDEM terrain). They pull in native GDAL/PROJ, which broke
  the frozen DMG/EXE builds, so they stay out of the installers. Modules that
  use them import lazily and skip the feature when absent — mirror that pattern
  if you add one (see `offline-packs` / `geo-projection`).

## Headless / offscreen launch (remote containers)

A fresh container may have no Qt. **Check, do not assume**:

```bash
python3 -c "import PyQt6"
```

`ModuleNotFoundError` means install what CI installs
(`.claude/skills/testing/environment.md` has the `pip` and `apt-get` lines).
With PyQt6 installed and no display, launch offscreen:

```bash
QT_QPA_PLATFORM=offscreen python3 main.py     # constructs; no visible window
```

Even offscreen, `QWebEngineView` (Chromium) may need a sandbox flag in some
containers; if the map subprocess crashes, run from a terminal to see the
Chromium error and consult `docs/BUILD.md`. An offscreen window shows nobody
anything: to *look* at the map, the 3D preview, the website or the PDF, use the
recipes in the `verify` skill. **For domain work, prefer the CLI / facade** —
they need neither a display nor PyQt6, and they exercise the same domain logic
(see `agent-api`).

## The CLI (headless, no Qt)

```bash
python3 -m src.cli list-structures            # the habitat structures, with a count
python3 -m src.cli query yarrow --native      # search the catalogue
python3 -m src.cli validate-data --quiet      # data-quality gate (exit 0, warns)
python3 -m src.cli analyze path/to.perma.geojson
python3 -m src.cli export-catalogue out.docx  # needs python-docx
python3 -m src.cli generate --goal pollinator --lat 53.5461 --lng -113.4938 --out design.perma.geojson
python3 -m src.cli build-site <dir>           # the public website, as static pages
```

Subcommands: `query`, `list-communities`, `list-structures`, `analyze`,
`export-catalogue`, `generate`, `build-site`, `validate-data`
(`python3 -m src.cli --help` is the list that cannot go stale). Most take `--json` for
machine output; process exit code is non-zero on failure. It's a thin shell
over `src/permadesign_api.py` — no domain logic duplicated.

## The MCP server

```bash
pip install mcp            # SDK not bundled; build_server() imports it lazily
python3 -m src.mcp_server  # runs over stdio; point an MCP client at it
```

The tool *functions* (`tool_*` in `src/mcp_server.py`) are unit-testable
without the SDK; only the running server needs it. See `agent-api`.

## First-launch behaviour

On first GUI launch (and on the first facade/CLI call), `init_db()`
(`src/db/plants.py`):

1. Resolves the per-user data dir via `src/user_paths.py` (creates it;
   migrates a pre-V1.69 `PermaDesign` folder to `Site & Pattern` once).
2. Creates `permadesign.db` there and seeds it from the shipped
   `data/*.json` (plants, fauna, junctions, nurseries, communities).
3. Records the schema version in the `_schema_version` table.

A database older than schema v46 is not migrated (V3.94,
`src/db/migration_floor.py`): it is set aside, never deleted, as
`permadesign.db.before-v46` beside the new one, the catalogue is rebuilt, and
the person's communities and plant mixes are copied across.

Per-OS DB path (from `src/user_paths.py`):

- Linux: `~/.local/share/Site & Pattern/permadesign.db`
- macOS: `~/Library/Application Support/Site & Pattern/permadesign.db`
- Windows: `%APPDATA%\Site & Pattern\permadesign.db`

Seeding is idempotent; a reseed only re-fires when `_SCHEMA_VERSION` bumps
or the DB is near-empty (see `debugging` §2, `schema-change`).

## A clean first launch, and what "reset" may touch

**NEVER remove the whole `Site & Pattern` folder to reset, and never tell
anyone to: it holds every saved design.** Designs are files in
`<data folder>/saves/` (`src/saves.py`), not rows in the database.

**In a source checkout, use a scratch data folder instead of deleting
anything.** On Linux the data folder follows `XDG_DATA_HOME`
(`src/user_paths.py`), so this gives a true first launch, with its own freshly
seeded database, and leaves the real folder alone:

```bash
XDG_DATA_HOME="$(mktemp -d)" python3 main.py
```

(On Windows the base is `%APPDATA%`; on macOS the path is fixed and cannot be
redirected this way.) The test suite does the same thing for each of its
processes.

When the real folder is the one in question:

- Deleting `permadesign.db` loses the communities, plant mixes, photographs
  and Learn record a person made; the catalogue reseeds on the next launch.
  Designs in `saves/` are not touched.
- To clear downloaded data, delete only `buildings.db`, `terrain.db`, `soil/`,
  `lidar/` and `image_cache/` inside the folder. Each is fetched again when
  wanted.
- **Ask the owner before any of this on their machine, and offer a copy of the
  folder first.** Editing `data/*.json` never needs a reset: bump the schema
  version (`schema-change`).
- Never delete the source-tree `data/` — that is the shipped seed, not user
  data.

## Satellite scripts

`scripts/` holds one-off data tools, runnable with `python3 scripts/<name>.py`:
`check_plant_data.py`, `check_community_coverage.py`, `apply_safety_tags.py`,
`apply_sourcing_data.py`, `export_plant_docx.py`, `expand_fauna.py`,
`expand_prairie_flora.py`, `tag_prairie_provenance.py`, and more. The
packaging scripts live under `scripts/packaging/` — see `release-packaging`.

## Pitfalls

- **Don't assume either way about the GUI in a remote container.** Check
  with `python3 -c "import PyQt6"`, and reach for the CLI/facade for anything
  that doesn't strictly need the window.
- **First launch writes to the user data dir, not the repo.** If your edits
  to `data/*.json` don't show up, that's the reseed-trigger issue, not a
  launch problem (see `debugging` §2).
- **`generate`** plans as Plan My Yard does, with no model and no key; it
  needs `--lat/--lng` (or it exits 2). Since V3.92 a brief, `--no-llm`,
  `--endpoint` and `--model` are accepted and not read (the AI planner they
  steered was retired).
- Offscreen ≠ headless-safe for the map subprocess; WebEngine may still need
  flags.

## Key files

| Path | What |
|---|---|
| `main.py` | GUI entry: Qt warning filter → `MainWindow`. |
| `src/cli.py` | Headless CLI (`python -m src.cli`). |
| `src/mcp_server.py` | MCP stdio server (lazy SDK import). |
| `examples/agent_session.py` | Facade worked example / smoke. |
| `requirements.txt` | Core deps (PyQt6, WebEngine, certifi, shapely, numpy, …). |
| `requirements-optional.txt` | `rasterio` and `pyproj`, which the installers leave out. |
| `src/user_paths.py` | Per-OS data dir + first-launch migration. |
| `src/saves.py` | `saves_dir()`: where designs are kept, inside the data folder. |
| `scripts/` | One-off data/maintenance scripts. |

## Validation

```bash
python3 -m src.cli list-structures          # headless sanity check (exit 0)
python3 examples/agent_session.py           # facade round-trip
```
