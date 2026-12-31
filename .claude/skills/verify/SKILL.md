---
name: verify
description: Use before committing a nontrivial change to prove it actually works end-to-end, not just that tests pass. Covers a recipe per kind of change (pure logic, schema and seed, a widget, the map, the 3D preview, the website, the PDF, the API and CLI), how to make a picture of anything drawn and look at it (scripts/render_yard.py for 3D, the probe pages for the map, build-site for the website), the runnable probes (facade one-liners, a temp-DB reinit, the offscreen smoke test), and recording what only a real screen can settle for the owner.
---

# Verify a change end-to-end

This is the project-level verify skill. The goal is to **observe the changed
behaviour**, not just to see green tests. Match the recipe to what you
changed.

## Golden rule

> A green suite is **necessary but not sufficient** for anything a person
> sees. **For anything drawn, make a picture and look at it.**

A session can render the map, the 3D preview, the website and the PDF without
a desktop: the recipes are below. What it cannot do is see them on a graphics
card, on Windows or macOS, or on paper (the pictures here are drawn in
software, which changes light and edges and not shapes or sizes). So:

- say in the hand-back **which of these you did and what you saw**;
- **what you could not see on a real screen goes into docs/OWNER_CHECKS.md,
  the owner's tick-list**, as a click path with what should be seen and what
  would be wrong. A session adds to that file and never ticks it.

The form of the hand-back itself is CLAUDE.md's (*Hand back a test plan*).

## By change type

### Pure logic / scoring / analysis (Qt-free core module)

1. Run the module's own test(s): `python3 -m unittest tests.test_<module> -v`.
2. Drive it through the facade to see real numbers:

   ```bash
   python3 -c "
   from src.permadesign_api import Project, query_plants, run_analysis
   proj = Project.create('Verify', boundary=[(53.55,-113.50),(53.55,-113.49),(53.54,-113.49),(53.54,-113.50)])
   proj.place_plant(query_plants(query='yarrow')[0]['id'], 53.545, -113.495)
   print(run_analysis(proj))
   "
   ```
3. Run the suite once before pushing (see *Validation* below).

### Schema / seed-data change

Prove the reseed actually produces what you intended, in a throwaway DB
(never your real one):

```bash
python3 -c "
import tempfile, os
import src.db.plants as p
d = tempfile.mkdtemp(prefix='verify_schema_')
p._DATA_DIR = d; p._DB_PATH = os.path.join(d, 'v.db')
p.init_db()
c = p.get_connection()
print('schema version =', c.execute('SELECT version FROM _schema_version').fetchone()[0])
print('plants =', c.execute('SELECT COUNT(*) FROM plants').fetchone()[0])
print('tables =', sorted(r[0] for r in c.execute(
    \"SELECT name FROM sqlite_master WHERE type='table'\")))
c.close()
"
```

Check: the schema version (the `_schema_version` table, not `PRAGMA
user_version`, which stays 0) equals your new `_SCHEMA_VERSION`; your new
table/column is present; row counts look right. Then run
`python3 -m src.cli validate-data` and your temp-DB test module. See
`schema-change` / `seed-data`.

### UI / widget change (PyQt6)

The offscreen smoke test instantiates `MainWindow` headlessly. When PyQt6 is
installed:

```bash
QT_QPA_PLATFORM=offscreen python3 -m unittest tests.test_app_smoke tests.test_plant_panel_smoke -v
```

This confirms construction, signal wiring, and that panels/tabs register —
but **not** that the widget looks or behaves right. Check that Qt is there
first (`python3 -c "import PyQt6"`; `.claude/skills/testing/environment.md`
says how to install it). A widget can be looked at without a desktop: build it
offscreen and save `widget.grab()` to a PNG, then read the PNG. If you did not,
say in the hand-back that you verified construction and not appearance, and
add the look to the owner's tick-list.

### Map change (`html/map/*.js`, `html/map.html`)

1. `python3 -m unittest tests.test_map_js tests.test_bridge_contract tests.test_map_features -v`
   checks the JS and the bridge contract statically.
2. **Drive the real map in headless Chromium through a probe page.** The pages
   are `html/*_probe.html`; each boots `html/map.html` or the viewer, does
   something, and writes what it measured into its title. Find the one for the
   thing you changed (`grep -l probe.html tests/*.py` lists the tests that
   drive them), and run its test, for example
   `python3 -m unittest tests.test_yard_map -v`. For a new behaviour, add to a
   probe or write one, and read it with `tests/_support.py`'s
   `headless_dom(page)`; `tests/test_boundary_press.py` (`_run_probe`) is the
   pattern, including the flags that keep the page offline.
3. These tests skip with no Chromium: **read the skip count**. A skipped probe
   verified nothing.
4. What a probe cannot settle (how a drag feels, a tile layer on a real
   connection) goes to the owner's tick-list.

### 3D change (`html/scene3d/`, `src/scene_*.py`, a plant body)

```bash
python scripts/render_yard.py --still --out <dir>
```

It plans a whole lot, builds its scene with the app's own `build_scene` and
draws it with the app's own viewer, into two contact sheets: `yard.jpg` (the
yard from the window's named views) and `time.jpg` (one view through the
years, the seasons and the day). **Read both.** `python tools/app_3d_window.py <design> <dir>` opens a design in
the app itself and names any shader a second driver refuses (V4.81); how things
look is for these two sheets. `--design <file.perma.geojson>`
renders a saved design instead, `--tiles` also saves each picture on its own,
`--light` writes the measured light sheet, and `--viewer-root <another
checkout's html/>` draws the same scenes with an older viewer for a
before-and-after. It needs Chromium (`CHROME=` names one), takes about five minutes
(hours, on some runs, without `--still`: the page goes on drawing frames),
uses a throwaway database and stays offline unless given `--online`. Every 3D
increment ends by running it; the `scene-3d` skill has the rest.

### Website change (`src/static_site*.py`, `html/site/`)

```bash
python -m src.cli build-site <dir>
```

Then open the pages you changed (`<dir>/index.html` and a species page) and
read them. `--no-photos` builds without the photographs. Never pass
`--include-notes` for anything that will be published (P12).

### PDF or printout change

Print one and look at every page (`pdftoppm -r 100 -png plan.pdf page`).
`export_pdf(path, project, placed_plants)` returns the paper, whose `said` is
every word on it with its page, place and size: `tests/_support.py`'s `faults`
reads that for type under 9 points, words off a page and words over words. Try
it on more than the example yard: a first plan with one bed and no outline, the
example park, a long narrow lot, one plant, and a bed of a hundred kinds. How it
prints on paper is the owner's to tick.

### Agent / API / CLI / MCP change

```bash
python3 -m unittest tests.test_architecture_guard tests.test_permadesign_api tests.test_cli tests.test_mcp_server -v
python3 examples/agent_session.py          # full create→place→analyze→save round-trip
python3 -m src.cli list-structures         # or the subcommand you touched
```

If you changed the public surface, the guard test's `EXPECTED_*` snapshot
must be a deliberate edit — see `agent-api`.

## The honest-summary discipline

When you report a change as verified, say **what you actually observed** and
**what you couldn't**. "Suite `RESULT: OK`; the facade run shows the habitat
score going 29 to 34 as intended; `render_yard.py`'s sheets show the new bench
on the ground in all five views; not seen on a graphics card, added to the
owner's checks" is a correct, useful summary. "Verified ✓" with nothing behind
it is not.

## Pitfalls

- **Don't verify a schema change against the real user DB** — always a temp
  dir, or you mutate your own data and can't repeat the test.
- **Tests green ≠ it looks right.** Make the picture, or flag the gap.
- **A skipped test proves nothing.** The render and probe tests skip with no
  Chromium, the widget tests with no Qt.
- During iteration verify the touched modules and guards; run the whole suite
  once before pushing.
- If a fetch-touching change "works," confirm it also works **offline**
  (fallback path) — see `external-data`.

## Validation

Minimum bar before commit:

```bash
python3 -m unittest tests.test_<the_module_you_touched> -v   # targeted
```

The suite: see CLAUDE.md, *Running tests* (`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`; read its `RESULT:` line).

Plus the recipe above for the kind of change.
