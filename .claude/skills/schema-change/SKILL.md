---
name: schema-change
description: Use when changing src/db/schema.sql, adding a table/column, bumping _SCHEMA_VERSION in src/db/plants.py, editing the reseed wipe list, writing a _migrate_to_vNN helper, or changing seeded data that must reach existing installs. Covers the migration-vs-reseed distinction, FK-off-during-reseed, the junction-backed permaculture_uses read synthesis, updating docs/DATABASE_SCHEMA.md, and the temp-DB test pattern.
---

# Changing the SQLite schema (Prairie Crocus)

## Purpose / when to use

The plant catalogue and communities live in a per-user SQLite DB
(`permadesign.db`) created and reseeded by `src/db/plants.py:init_db`. It is a
**shipped, seeded reference DB**, not project data. Any change to its shape
(`src/db/schema.sql`) or to the seed data it loads from `data/*.json` must be
propagated to existing installs, or those users silently keep the old DB.

Use this skill when you:
- add/remove/rename a table or column in `src/db/schema.sql`;
- change seeded rows meaningfully (see the companion `seed-data` skill);
- need a value change to reach users who already have a DB;
- are writing a `_migrate_to_vNN` helper or editing the reseed block.

**From here down to *The mental model* is history, not instructions:** what
each schema version was for, newest first. Skip it unless you need to know why
a version exists; the comments above the constant in `src/db/plants.py` carry
the same record.

**Current version (verify before quoting):**
`_SCHEMA_VERSION = 130` (in `src/db/plants.py`; V5.51 reseeds for five animals' photographs, chosen by eye, F593; V5.28 for what each community
says of itself, F566; V5.25 reseeds for how 77 more plants spread, each from a named source, for the 12 links no source was found for, taken out, for the parts of the Chokecherry and the Pin Cherry that poison, and for the 19 plants VASCAN has as native in Saskatchewan too; V5.24 reseeds for the thorns and poison ratings of 39 plants, each from a named authority, for 20 links that called a flower a bee's or a wasp's nursery, for 65 links whose source is one collection and not seventy works, for the photographs of the 51 plants that had none, for the light and soil of 39 plants and the flowering months of 19 (F548, F550), for the shops of *Where to buy*, and for the Highbush Cranberry's native name; V5.19 reseeds for the habit and leaves of the last eight shrubs and the Wild Clematis's leaves, V5.18 for those of eight of wood and mountain, V5.17 for the crowns of two cottonwoods, a willow and the Manitoba Maple and the habit of the Douglas Maple, and V5.16 for the crowns of the last four conifers and the habit of three mountain and prairie shrubs, read off photographs (F402); V5.13 reseeds for the Canada Anemone's poison rating, lost when it was filed as *Anemonastrum* (F450); V5.11 reseeds for the Trembling Aspen's lead photograph, its leaves and not its catkins (F427); V5.09 reseeds for the communities' own words: plainer ones, and thirteen that named a plant the community does not hold (F418); V5.08 reseeds for nine more colours read off photographs: the flowers of the Western Canada Violet, the Common Alumroot, the Bracted Honeysuckle and the Tall Cinquefoil, the Creeping Spikerush's head, and the fruit of the Black Hawthorn, the Rough-fruited Fairy Bells, the Strawberry Spinach and the Creeping Juniper; V5.07 reseeds for the flower colours of the Saline Shooting Star and the Northern Gentian and the fruit colours of the Wild Sarsaparilla, the Water Arum and the Bastard Toadflax, read off photographs; V5.02 reseeds for the American Elm's and the Bur Oak's crowns, read off photographs, and lets a tree's `crown_shape` be `vase` (F402); V4.99 reseeds for the years to full size of the 20 trees and 18 of the shrubs, worked out from the 20-year heights their sources give (F407); V4.47 reseeds twice: v114 for the birds' second GBIF run (eight more seasons read, F332), and v115 for 675 animals' first photographs (F257), its own bump because v114 had already gone out in an interim build; V4.39 reseeds for the 20 seeded communities that held a species the owner ruled not native around Edmonton (F384); V4.07 reseeds for the 38 bird seasons read off the owner's GBIF run and the fritillaries merged under *Speyeria* (F333); V4.06 added `bird_seasons` and reseeds for the 49 birds' drafted seasons (F321's rule, YD19); V3.79 reseeds to remove the German Yellowjacket and its edges (F159); V3.76 reseeds for the 237 animal photographs folded in (F270); V3.67 reseeds twice, for the 39 models at 4 or less read again and then three values of the six still there; V3.65 reseeds for the flower-cluster sizes of 40 wildflowers (`head_length_cm`, `head_width_cm`, read off photographs); V3.64 reseeds for the leaf colours of the 169 natives that had none; V3.63 added `plants.fruit_held_until` and reseeds for the 34 native shrubs read again (leaf colour and surface, crown outline, fruit held into winter, seven fruit colours); V3.61 brings back the Edmonton natives' photographs V3.55 folded in; V3.59 reseeds the communities as Edmonton's, laid out in drifts; V3.51 added `leaf_color` and a graminoid's blades and seed head (`blade_width_mm`, `blade_habit`, `head_length_cm`, `head_width_cm`, `head_count`, `head_color`, `head_attitude`) and reseeds for the 47 grass-like natives read; V3.50 added `crown_shape`, `crown_clear` and `limb_habit` and reseeds for the 10 native trees and 5 vines read; V3.49 added `plants.woody_stems` and reseeds for the 34 native shrubs read off their photographs; V3.48 added `plants.stem_leaf_nodes` and reseeds for the leaf and habit numbers read off the reference photographs; V3.34 folded in the owner's 343 flower colour answers, each now `photo`; V3.26 renamed the Edmonton Native Plant Group to the Edmonton Native Plant Society; V3.18 renamed Green Milkweed Oval-leaf Milkweed, the row being *Asclepias ovalifolia*; V3.14 re-ranked availability and added five "Easy" communities; V3.12 added the seven Edmonton
communities and corrected five notes that contradicted VASCAN, F221/F222, with
no DDL).

v79 adds `plants.native_provinces_source` (V2.80) and reseeds. It is the worked
example of the half of a seed change that fails **silently**: the apply wrote
the field into `data/plants_master.json` for 414 species, the report said so,
the JSON diff looked right -- and with no column behind it the value is dropped
on load, so `nativity.provenance` saw nothing and all 430 published pages went
on saying the claim was inferred. Nothing raised. The column, the migration,
the seed INSERT and the version bump are one change, not four, and
`tests/test_nativity_source_column.py` asserts it through a real reseed rather
than against the JSON.

v78 is a reseed only. The GBIF harvest is capped at 6,000 records per species
and GBIF orders newest-first, so for a common plant that window was recent
observations and nothing before them; sixteen species held 89,964 records and
**thirty-one herbarium specimens between them**. A separate
`--specimen-pass` query reached what the cap cut, and the result is **purely
additive**: 15 new region rows, none dropped, 13 confidence bands up and none
down. **Every new region is northern**, because specimen share runs 90%+ in the
remote north (Athabasca Plain 92.4%) against 3-5% in the settled south
(Fescue Grassland 2.7%) — the observation layer maps where people live, so a
newest-first cap was dropping the north rather than merely dropping old
material.

v77 before it was a reseed only, and the
first time this catalogue has **corrected** a number rather than added one.
Species ranges were re-derived after V2.75 found that `ranges_for_species` had
inherited a 5 km proximity buffer meant for site detection: attributed records
489,546 → **361,447**, and the error was **concentrated in one region** rather
than scattered (`western_continental_ranges` is clipped to 0.02% of the mapped
area inside Alberta and went from 135 species to 15). Note the shape of a good
boundary fix: interior regions barely moved.

v76 was the **second** species removal in as many releases: *Helianthus giganteus* is an
eastern plant (VASCAN records it from Ontario eastward; Moss does not treat
it) that shipped `native_provinces = "AB,SK"`. It took 11 documented edges and
one seeded polyculture membership, and orphaned no animal.
**The two removals have different evidence shapes and the difference is the
lesson**: v75's *Rudbeckia hirta* was removed *against* 215 georeferenced
occurrence records, because presence is not nativity; v76's had no occurrence
entry at all, which is weaker than it looks — the derived file records only
species WITH rows, so an absence there means either no records or a fetch GBIF
refused, and it cannot tell them apart afterwards. `data/excluded_taxa.json`
carries that distinction per entry.
v75 was the first removal ever, and note what one exercises that an addition
does not — `_remap_user_polyculture_plants` dropping user community members
whose plant no longer ships, a branch that had existed unexercised since v46. v71 is a reseed only: 26
recovered `larval_host` edges and the 9 animals they connect (F131), plus 80
species gaining a `host_plant` or `bird_food` use tag the cited edges already
justified (F120). v70 is a reseed only too: the
980-species tail of the same F127 review, 820 more animals and 2,227 more
edges. v69 is a reseed only too: the first 159 curated animals and 2,639
edges (F127). v68 is a reseed only as well, for the
first two rows `data/plant_photos.json` has ever carried. v67 is a reseed
only as well: 37 more
curated birds (F127a) plus a repair of v66's bird edges, which had read GloBI's
`eatenBy` as `fruit_food` and so claimed fruit on plants that bear none. v66 is
a reseed only too, carrying the 2,439 GloBI-sourced plant↔animal edges (F125)
that took documented fauna coverage from 99 of 437 species to 271. v65 is also
a reseed only, to carry the merged duplicate species rows. v64 adds
`plants.flower_colour_source`, which records whether a species' flower colour
was checked against its own common name or Latin epithet or is the genus-level
default it was seeded as. Additive and empty in the migration: the version bump
forces the reseed that carries the corrected values in. v63 adds `bird_morphology`
(mass, wingspan and flight style for the 24 birds, feeding `src/flight_model.py`;
child of `fauna`, so it IS wiped and re-seeded with the other attribute tables,
unlike the v62 pair below). v62 adds `discovered_species`
and `learn_state`, the Learn-mode species ledger. Both are **user-authored and
must never be added to the reseed wipe list**: a reseed rebuilds the catalogue,
and rebuilding the catalogue must not delete the record of what somebody found
in it. They are keyed by `scientific_name`, never by id, because ids are not
stable across a reseed. v61 adds `plant_fauna_derived`
(genus-level host records expanded onto the catalogue, taking plant↔fauna
coverage 22.6% → 46.5%), `fauna_fauna` (cleptoparasite edges, reaching 24 cuckoo
bees a plant-only graph could never connect), `source`/`notes` on both companion
tables, and a three-state `evidence` column on the `relationship_edges` view.
Note `_migrate_to_v61`: `CREATE TABLE IF NOT EXISTS` does not add columns to an
existing table, so the companion columns need a real `ALTER` — a fresh install
passed while every existing install would have broken on "no such column".
v60 was a data-only bump: no DDL,
reseed to pick up `data/plant_ecoregions.json`, 427 species of GBIF-derived range.
v59 added the
`plant_ecoregions` table: per-species ecoregion range **with the evidence
behind it** (georeferenced record count, confidence band, source), because the
tags in `plants.ecoregion` were generated heuristically and never sourced.
Note the shape, since it is not the v37 `permaculture_uses` move: the column
**stays**, because a species the GBIF derivation has not covered keeps its
existing tags, and because `riparian`/`wet_meadow` are site-scale moisture
niches no coordinate can assert;
v58 added fauna morphology to
`bee_attributes` + `lepidoptera_attributes` (band pattern, wingspan range, wing
shape/pattern, flight style … plus a `morph_data_source`/`citation` pair), which
took creature appearance out of the name-substring tables in
`src/scene_wildlife.py`;
v57 added `leaf_data_source` + `leaf_data_citation` (the flower provenance pair,
for the leaf and habit characters the bench can now edit);
v56 added `flower_data_citation`; v55 added the
`plant_photos` table and `flower_data_source`; v54 added
`flowering_stems`; v53 added ten
flower-morphology columns; v52 added three
renderer-facing morphology columns in one bump (`bark_texture`,
`leaf_surface`, `inflorescence_form`; F63/F66), which is the pattern to copy
when several columns land together: one migration, one reseed, one version.
Note `inflorescence_form` sits BESIDE `flower_form` rather than extending it,
because `flower_form` feeds pollinator logic and must stay `plume` for the
wind-pollinated grasses — a column's consumers decide whether you may widen its
vocabulary. v51 added the `relationship_edges` VIEW (F7, the unified edges
layer; a view rather than a table, so no seeder and no reseed-wipe entry, and
`schema.sql` DROPs/recreates it on every `init_db`); v50 was a reseed-only bump
for the garden-plant morphology; v49 added `fruit_form`, the shape half of
`fruit_color`; v47/v48 added the botanical morphology columns.
`scripts/seed_surface_morphology.py`,
`scripts/seed_inflorescence_morphology.py`, `scripts/seed_fruit_morphology.py`
and `scripts/seed_woody_morphology.py` are the worked examples of authoring
seed values alongside a bump. The code always wins over the docs; the
inline changelog comments in `plants.py` lag the constant. `tests/test_skill_library.py`
fails the build when a skill quotes a stale version, so update this line as part
of your bump (see step 6).

## The mental model: two independent mechanisms

`init_db` does **two different things** to bring a DB up to date. Know which one
your change needs — mixing them up loses user data or fails to ship your change.

1. **ALTER migrations (`_migrate_to_vNN`)** — *additive, data-preserving.* Run
   once, guarded by `if current_version < NN:`. They `ALTER TABLE ... ADD
   COLUMN` (each wrapped in `try/except sqlite3.OperationalError` so a
   fresh install where `schema.sql` already created the column is a no-op).
   They **keep every existing row.** Use for new columns and for any table that
   holds *user-created* data (communities, photos, discovered species), which
   the reseed must never wipe.

2. **The reseed block** — *destructive wipe + repopulate from shipped JSON.*
   Triggered when `count < 100 OR current_version < _SCHEMA_VERSION`. It
   `DELETE`s the seeded tables and re-inserts them from `data/*.json`. Use to
   ship new/changed **seed data** and new **derived/cache** tables. It
   **destroys anything in the wiped tables** — never put user-authored data in a
   wiped table.

A single change often needs both: a `_migrate_to_vNN` to add the column to old
DBs, **and** the `_SCHEMA_VERSION` bump so the reseed fills that column from the
JSON. `_migrate_to_v79` / `_migrate_to_v98` / `_migrate_to_v100` in `plants.py`
are the canonical examples.

**The chain starts at v46 (V3.94).** A database older than that is set aside as
`permadesign.db.before-v46` and rebuilt, and the communities and plant mixes a
person made in it are copied across by plant name (`src/db/migration_floor.py`);
the twelve migrations up to v46 were deleted. Raising the floor later is the same
move: check which user tables existed below the new floor, and copy them in
`migration_floor._copy`.

## When a bump is needed vs not

Bump `_SCHEMA_VERSION` (in `src/db/plants.py`) when **any** of these is true:
- you changed `src/db/schema.sql` (new/changed table or column);
- you changed seeded data (`data/plants_master.json`, `garden_plants.json`,
  `fauna_master.json`, `plant_fauna_master.json`, `bee_attributes_master.json`,
  `lepidoptera_attributes_master.json`, `nurseries_master.json`) meaningfully;
- you changed the seeded polycultures/companions/uses vocabulary in
  `src/db/polycultures.py` / `src/db/seed_data.py` / `_USE_DEFINITIONS`.

You do **not** need a bump for pure query-layer or read-side changes that don't
alter stored bytes. Note the historical pattern: many bumps are "no DDL — reseed
to pick up new seed values" (v25, v28–v30, v32–v36, v38, v41). A bump with no
DDL is legitimate and common — it exists purely to *re-run the reseed* on
existing installs.

## The procedure (checklist)

1. **Edit `src/db/schema.sql`** (if the shape changes). It is the authoritative
   DDL, applied via `conn.executescript` on **every** `init_db`, so it must stay
   idempotent — always `CREATE TABLE IF NOT EXISTS` / `CREATE INDEX IF NOT
   EXISTS`. A fresh install gets the whole shape from here; migrations only fix
   *old* DBs. Document new columns with an inline `-- schema vNN` comment as the
   existing columns do.

2. **Write a migration helper if you added a column/table to an existing
   table.** Follow `_migrate_to_v98`:
   ```python
   def _migrate_to_v47(conn):
       for col_name, col_def in (("my_col", "TEXT DEFAULT ''"),):
           try:
               conn.execute(f"ALTER TABLE plants ADD COLUMN {col_name} {col_def}")
           except sqlite3.OperationalError:
               pass  # column already present (fresh install got it from schema.sql)
       conn.commit()
   ```
   Then wire it into `init_db`: `if current_version < 47: _migrate_to_v47(conn)`.
   (Mind the variable name — it is `current_version`, not `current`.)
   A brand-new `CREATE TABLE IF NOT EXISTS` needs **no** migration helper — the
   `executescript(schema.sql)` at the top of `init_db` creates it. (That is why
   `shade_zone_cache`/`wind_cache` had "no ALTER migration needed" — see the v21
   / v26 changelog comments.)

3. **Bump `_SCHEMA_VERSION`** in `src/db/plants.py` to the next integer, and add
   a changelog comment above the constant in the established style (`# vNN
   (V2.x): what changed and why`). This one line is what makes existing installs
   reseed — forgetting it means your change never ships.

4. **If you added a NEW dependent (seeded or derived) table, add it to the
   reseed wipe list** in `init_db`'s `needs_reseed` block, or it accumulates
   stale rows across reseeds. **Read the list in `init_db`; do not trust a
   copy of it** (this skill carried one until V4.33, and it was six tables
   short). Two rules:
   - **A child before its parent** (the wipe runs under
     `PRAGMA foreign_keys = OFF`, so nothing will stop a wrong order; the
     orphans show up later).
   - **A table that holds what a person made is wiped only
     `WHERE origin = 'seed'`** (`polycultures`, their `polyculture_members`,
     `plant_photos`) **or never** (`discovered_species`, `learn_state`,
     `polyculture_recipes` and `polyculture_recipe_members`). Plant ids are not
     stable across a reseed, so anything a person made that holds a plant id
     must be re-pointed by name afterwards, as their community members are.

5. **Add or extend a seeding helper** following the `_seed_*` pattern (see the
   `seed-data` skill for field-level detail). Wire the call into the reseed
   block **after its dependencies**: `_seed_uses_lookup` must run before
   `_seed_from_json_file` (which populates `plant_uses` per plant);
   `_seed_fauna` before `_seed_bee_attributes` / `_seed_lepidoptera_attributes`
   (they resolve `scientific_name → fauna_id` against the seeded `fauna` table).

6. **Update the docs.** `docs/DATABASE_SCHEMA.md` (the "Current schema version"
   line, the table list, the reseed wipe list) and — if you find them stale —
   the inline changelog block above `_SCHEMA_VERSION`. State the real
   version, not a copied-forward number.

7. **Write a temp-DB test** (next section) and run the suite (Validation).

## Key files

| Path | What it holds |
|---|---|
| `src/db/plants.py` | `init_db`, `_SCHEMA_VERSION`, all `_migrate_to_vNN`, the reseed wipe list, the `_seed_*` helpers, `get_connection` (FK pragma), read-side `_attach_permaculture_uses`. |
| `src/db/schema.sql` | Authoritative DDL, applied every `init_db`. Must stay idempotent. |
| `src/db/seed_data.py` | `SEED_COMPANIONS`, `reseed()`. |
| `src/db/polycultures.py` | `EXAMPLE_POLYCULTURES`, `seed_example_polycultures` (seeded after plants). |
| `src/db/fauna.py` | Read-side query API for `fauna` / `bee_attributes` / `lepidoptera_attributes`. |
| `src/db/nurseries.py` | Read-side query API for the `nurseries` table (schema v44). |
| `docs/DATABASE_SCHEMA.md` | Human schema doc: its version line, table list and wipe rules change with yours. |
| `tests/test_uses_junction.py` | Canonical temp-DB test; junction + read-synthesis invariants. |
| `tests/test_polycultures.py` | Temp-DB CRUD test; also asserts the DB never lives in the source tree. |
| `tests/test_climate_cache.py` | Temp-DB cache test; shows the `assertGreaterEqual(_SCHEMA_VERSION, N)` guard style. |

## Pitfalls & gotchas (mined from the code/tests)

- **FK enforcement is ON at runtime, OFF during the bulk reseed.**
  `get_connection` sets `PRAGMA foreign_keys = ON`. The reseed block explicitly
  flips it `OFF` before wiping/inserting and back `ON` after, because **Python
  3.14 enforces FK constraints at statement time rather than at commit**, so
  parent+child rows inserted in the same transaction would otherwise fail. If
  you add seed inserts to the reseed, they run with FK OFF — the data must be
  internally consistent on its own (resolve names→ids yourself, as the helpers
  do). `tests/test_polycultures.py::test_add_member_invalid_plant_id_raises`
  confirms FK violations *do* raise at normal runtime.

- **`permaculture_uses` is a junction, synthesized on read (schema v37+).** The
  denormalized `plants.permaculture_uses` column was **dropped**. Do not add it
  back or `SELECT` it. The comma-string still visible to read-side consumers is
  built in `_attach_permaculture_uses` (called from `get_all_plants`, which
  `get_plant` reads through its cache, and `search_plants`) from the `plant_uses`
  junction. Tag filters in `search_plants` (`keystone_only`, `host_plant_only`,
  …) go through an `EXISTS`-on-`plant_uses` subquery, not a string LIKE. The
  JSON seed field `permaculture_uses` stays — it feeds both the junction
  (`_populate_plant_uses`) and `data_quality` validation.
  `tests/test_uses_junction.py::test_permaculture_uses_column_dropped` guards the
  drop.

- **Reseed triggers on `count < 100` too, not only a version bump.** Any test or
  path that leaves fewer than 100 plants will silently trigger a full reseed on
  the next `init_db`. Keep that in mind when writing tests that insert a handful
  of dummy rows into a fresh DB.

- **`ecoregion` was `ab_ecoregion` before v42.** The column was renamed
  (province-neutral) and `_row_to_dict` re-exposes `ab_ecoregion` as a
  synthesized alias for the frozen MCP/`permadesign_api` contract. If you touch
  ecoregion, keep both the column (`ecoregion`) and the alias working; the seed
  loader accepts either JSON key.

- **Migrations must be idempotent and order-independent going forward.** They
  run in ascending `if current_version < NN` order every launch until the stored
  version catches up. Never assume a prior migration's *data* state — only its
  *shape*. Every one also runs on a fresh install (stored version 0), against
  tables `schema.sql` has already built whole, so each must be a no-op there.

- **Don't renumber or reuse a version.** `_SCHEMA_VERSION` only ever increases.
  A user's stored version gates which migrations run; reusing a number strands
  installs mid-range.

- **P12 (Indigenous knowledge) — HARD RULE.** Do **not** add columns, tables,
  seed rows, or vocabulary that operationalize Indigenous ecological knowledge,
  plant-use traditions, or land-management frameworks without free, prior, and
  informed consent from the relevant communities. The v16/v17 changelog entries
  show the project has already *removed* such framing (medicine-wheel →
  "Aromatic Herb Circle"; "Red Indian Paintbrush" → "Common Paintbrush"). If a
  schema/seed task pushes that way, stop and raise it with the user.

## Writing the temp-DB test

Every DB test points the DB at a temp folder **before importing anything
that opens it**, so the real user DB at `~/.local/share/Site & Pattern/` is
never touched. `tests._support.temp_db()` does it (V3.93) and copies in a
catalogue this run seeded, from this run's `schema.sql` and data, so a schema
change is in it:

```python
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db                 # noqa: E402
_TMP_DIR = temp_db()                               # before the API is imported

from src.db.plants import init_db, get_connection  # now safe to import the API

class TestMyChange(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()                            # finds the seeded copy current

    def test_new_column_present(self):
        conn = get_connection()
        try:
            cols = {r[1] for r in conn.execute("PRAGMA table_info(plants)")}
        finally:
            conn.close()
        self.assertIn("my_col", cols)
```

Assert what your change guarantees: column present (`PRAGMA table_info`), new
table populated (`SELECT COUNT(*)`), a seeded value reachable through the read
API, and — for junction/derived tables — that the read-side synthesis matches
the stored rows (see `test_get_plant_synthesizes_uses_from_junction`). Use
`assertGreaterEqual(_SCHEMA_VERSION, NN)` rather than equality if you only care
that the feature exists from vNN onward (see `test_climate_cache`).

The DB is **never** stored in the source tree — `tests/test_polycultures.py`
asserts `_DB_PATH` resolves under the user-data dir. `src/user_paths.py` is the
single source of truth for that directory.

## Validation (run these)

From the repo root:

```bash
# The DB/seed test spine — fastest signal your change is coherent:
python -m unittest tests.test_uses_junction tests.test_data_quality tests.test_polycultures tests.test_climate_cache -v

# Seed-data schema/en/ reference validation (must exit 0):
python scripts/check_plant_data.py --quiet
```

The suite: see CLAUDE.md, *Running tests* (`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`; read its `RESULT:` line).

The first command should report `OK` and the second exit 0 (warnings are
allowed). If you add a new seeded data file, also append it to
`data_quality.validate_all()` and to the reseed wipe list per step 4.
