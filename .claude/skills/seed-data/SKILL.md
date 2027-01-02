---
name: seed-data
description: Use when editing any shipped JSON under data/ (the plant, animal, edge, bee and butterfly files, the bird files, plant_photos.json, nurseries, sources, growth_sources.json, the range and fallback files, and a region pack under data/regions/), adding a plant or an animal, renaming, merging or removing a species, running the data-quality gate, or applying provenance, safety or sourcing tags. Covers which files the reseed loads and so need a schema-version bump and which are read at run time, required fields, the scripts that rename and remove, and the P12 Indigenous-knowledge hard rule with what is withheld today.
---

# Editing shipped seed data (Prairie Crocus)

## Purpose / when to use

Everything under `data/` is **shipped reference data**. Some files the app
reseeds into the SQLite DB (see the `schema-change` skill for the reseed
mechanics); the rest are read from disk at run time. The table below says
which. Editing it is how you add plants, fauna, and their relationships, or
fix a value everyone should get. Use this skill when adding/changing entries in
any of the files below, or when the data-quality gate fails.

**HARD RULE — P12 (read first).** The plant-use / traditions space is the
highest-risk area in this whole app. Do **not** encode, operationalize, or
redistribute Indigenous ecological knowledge, plant-use traditions, or
land-management frameworks in seed data, field labels, `notes`, or use tags
**without free, prior, and informed consent** from the relevant communities.
The project has renamed such content on purpose: the v16/v17 schema
changelog in `src/db/plants.py` records "First Nations Medicine Wheel" →
"Native Prairie Aromatics", "Medicinal Herb Circle" → "Aromatic Herb Circle",
and "Red Indian Paintbrush" → "Common Paintbrush". If a task
points toward encoding such knowledge, **stop and raise it with the user** —
treat any reference as directional only.

**What is still in the data, and how it is held (know this before touching
`notes`):**

- **About 43 free-text `notes` rows in `data/plants_master.json` still
  describe plant-use practice. They are withheld, not removed**: the plant
  page, the 3D card and the website leave `notes` out
  (`build-site --include-notes` is the guarded switch, off by default, and is
  never passed for anything published).
- **Do not add to those rows, and do not show `notes` on a new surface.**
- **The `medicinal` use tag is a horticultural category and is published**:
  the owner ruled so in V2.50 (`src/site_facets.py`, `WITHHELD_ROLES`). That
  is decided; do not reopen it. The free-text notes are a different artefact
  and are not published.
- **Two questions are the owner's and are open.** Whether the 43 rows are
  rewritten or deleted; and `src/polyculture_panel.py`, which shows a plant's
  `notes` in a community member's detail in the desktop app. Change neither
  on your own: raise it.

## Seed-data change ⇒ schema-version bump (non-negotiable)

Per CLAUDE.md, **any meaningful change to a seeded JSON file requires bumping
`_SCHEMA_VERSION` in `src/db/plants.py`.** The reseed only runs when the stored
version is older than `_SCHEMA_VERSION` (or the plant count is `< 100`), so
without a bump existing installs never pick up your rows. Do the bump and add a
one-line changelog comment above the constant (the file's history is full of
"no DDL — reseed to pick up …" entries). See the `schema-change` skill for the
full protocol. The value today: `_SCHEMA_VERSION = 130`.

**Nativity is the weakest claim in the seed data, and V2.75 retired the thing
that generated it.** `native_provinces` was written by
`scripts/tag_prairie_provenance.py` from a hand-authored `native_to_alberta`
boolean plus the plant's ecoregion tags — and V2.72/73 replaced that vocabulary
underneath it, so a re-run would have moved **237 of 431 species**. The script
now refuses to run without an explicit override, and
`data_quality.validate_provenance_generator` fails the build if its vocabulary
drifts again. Do not hand-edit `native_provinces` to "fix" a row.

**V2.80: the replacement ran.** The author downloaded VASCAN's Darwin Core
Archive and `scripts/fetch_flora_nativity.py --from-archive <path>` read it with
no network; `scripts/ingest_flora_nativity.py` reports, and `--apply` writes.
414 of 434 species now carry `native_provinces_source = "flora"` and 34 province
lists were narrowed where a published flora disagreed with the ecoregion
inference. Three things it deliberately does not touch, and each has its own
route: removals go through `data/excluded_taxa.json` with an authority (V2.74),
renames are their own increment (they move plant ids, `plant_fauna_master.json`
keys and public URLs), and `undetermined` is the archive reader failing to
follow a lineage rather than a finding about a plant -- run
`--explain "<species>"` on those before deciding anything. Those ~20 keep **no**
source and go on naming the heuristic, which for them is still true.

**Narrowing `native_provinces` means correcting `native_to_alberta` too.** They
are separate columns and the second is what the native filter and the Habitat
Value Score actually read; changing one alone leaves two fields in a row
contradicting each other, with the score reading the stale one. The gate
accepts only `0`, `1`, `"0"` and `"1"` (`data_quality.NATIVE_TO_ALBERTA`).
For a *design*, neither column decides what is native: `design_native.rule`
does (CLAUDE.md, *Rules that cross modules*).

**Removing a species is a seed-data change too (V2.74, and again in V2.75).** *Rudbeckia hirta*
came out because VASCAN and Moss's *Flora of Alberta* both record it as
introduced in Alberta, and a removal has a wider blast radius than an
addition: it took 150 documented edges, a `plant_ecoregions` entry, two seeded
polyculture memberships, a worked-example fallback, and **six animals whose
only documented edge was to that plant** — leaving those in `fauna` trips
`test_derived_edges`' orphan ceiling, and the answer is to remove them, not to
raise it. Record the call in `data/excluded_taxa.json` with its authority;
`data_quality.validate_excluded_taxa` then fails the build if the species
reappears in either plant file or as the `plant` of an edge.

## Renaming, merging or removing a species: use the script

**The common name is the foreign key here**: edges in
`plant_fauna_master.json` join on it, community members resolve by it, and
public URLs on the website are slugged from it. So a rename or a removal is
never one row, and never a find-and-replace. Each script **reports by default
and applies nothing without `--apply`**; read its docstring, run the report,
read it, then apply.

| To do this | Use |
|---|---|
| Correct the name a species is published under | `scripts/rename_common_name.py "<scientific>" "<new common name>"` |
| File a plant under the scientific name its flora uses | `scripts/rename_taxon.py "<old>" "<new>"` (`--authority` with `--apply`) |
| Take a plant out, or fold it into another | `scripts/remove_taxon.py "<scientific>"`, with `--merge-into "<other>"` to re-point its edges instead of deleting them (plants only) |
| File an animal under another scientific name | `scripts/rename_animal.py "<old>" "<new>"` (an animal joins by its scientific name) |

- Compare names with `taxon_names.binomial()`, never by eye: an authored name
  carries its authority.
- A common-name change **moves a public URL**. Say so in the hand-back.
- Sixteen newer names the site has not adopted stay as the owner chose in
  V3.77, shown beneath the familiar one (`src/newer_names.py`); the data gate
  fails on any new synonym.
- Then the schema bump, the data gate and the suite, as for any seeded change.
- Before touching range maps, the site build or nativity, read **Handing this
  over** in `docs/plans/V2.79-the-range-stops-being-ecoregions.md`: its
  decisions are the author's and are not to be reopened.

**Sourcing is enforced (V2.42).** Every `source` field in
`plant_fauna_master.json`, `bee_attributes_master.json` and
`lepidoptera_attributes_master.json` must resolve to a key in
`data/sources_master.json` — a free-text citation is now a build error, not a
style preference. A claim resting on several works uses a comma-separated key
list. Adding an edge without a source, or with a name that does not resolve
against the catalogues, fails `validate_plant_fauna`; the seeder used to drop
unresolvable names silently. Do not invent bibliographic detail to satisfy the
gate: entries carry `record_confidence: unverified` precisely so nobody has to.

`sources_master.json` is **an object with a `sources` list of records**, not a
key→citation map. A new work is a dict appended to that list carrying at least
`key`, `authors`, `year`, `title`, `kind`, `covers` and `record_confidence` — see
`_SOURCE_RECORD` in `scripts/ingest_fauna_edges.py` for a filled-in example.
V2.59 added `globi` as a top-level `{key, citation}` pair instead and every one
of its 2,439 new edges was rejected for citing a work that was not in the
bibliography. `validate_plant_fauna` was right; read the file before appending.

## Which file goes where, and which need a schema bump

**The test: does the reseed load it?** `grep -n 'resource_path("data"' src/db/*.py`
lists the files the seeders read (`src/db/plants.py` and
`src/db/seed_birds.py`). Change one of those and you **bump
`_SCHEMA_VERSION`**, or no install sees it. A file read from disk at run time
ships with the next build and needs no bump. Row counts are left out on
purpose (they went stale here): `python -m src.cli validate-data` and
`python -c "import json; print(len(json.load(open('data/<file>'))))"` count
them.

**Seeded: bump the schema version.**

| File | Loaded by | Table(s) |
|---|---|---|
| `data/plants_master.json` | `plants._seed_from_master_json` → `_seed_from_json_file` | `plants`, `planting_calendar` (from `cal_*`), `plant_uses` (from `permaculture_uses`) |
| `data/garden_plants.json` | `plants._seed_from_json_file` | the same; **the file is an empty list today**. The loader still reads it and skips a name already present. |
| `data/fauna_master.json` | `plants._seed_fauna` (phase 1) | `fauna` |
| `data/plant_fauna_master.json` | `plants._seed_fauna` (phase 2) | `plant_fauna` |
| `data/bee_attributes_master.json` | `plants._seed_bee_attributes` | `bee_attributes` (keyed to `fauna.id`) |
| `data/lepidoptera_attributes_master.json` | `plants._seed_lepidoptera_attributes` | `lepidoptera_attributes` (keyed to `fauna.id`) |
| `data/bird_morphology_master.json` | `seed_birds.morphology` | `bird_morphology` |
| `data/bird_seasons_master.json` | `seed_birds.seasons` | `bird_seasons` |
| `data/plant_photos.json` | `plants._seed_plant_photos` | `plant_photos`, rows with `origin='seed'` only: a person's own photographs are never wiped |
| `data/nurseries_master.json` | `plants._seed_nurseries` (an object with a `nurseries` list) | `nurseries` |
| `data/plant_ecoregions.json` | `plants._seed_plant_ecoregions` | `plant_ecoregions` (keyed by scientific name in the file, resolved to ids at seed time) |

The seeded communities are not JSON: they are `EXAMPLE_POLYCULTURES` in
`src/db/polycultures.py`, and the companions are `SEED_COMPANIONS` in
`src/db/seed_data.py`. Changing either is a seeded change too.

**Read at run time: no bump.** Still shipped, still gated where a validator
names them, and still a change every install gets with the next build.

| File | Read by |
|---|---|
| `data/regions/<key>/` (for Edmonton: `region.json`, `local_flora.json`, `local_flora_rulings.json`, `stock.json`, `animal_records.json`, `lidar_index.json`, `addresses.txt.gz`) | `src/region.py` and the modules behind it (`src/local_flora.py`, `src/local_stock.py`, `src/fauna_fit.py`, `src/city_lidar.py`, `src/address_book.py`). The address list is written by `scripts/build_address_list.py` and never by hand. **What is true of one place lives here**, never in a module (`tests/test_region_guard.py`). |
| `data/edition.json` | `src/region.py`, `src/native_here.py` |
| `data/growth_sources.json` | `src/growth_sources.py` |
| `data/plant_ranges.json` | `src/site_fit.py`, the website |
| `data/plant_occurrence_points.json` | the website's maps (`src/static_site_points.py`) |
| `data/plants_pending_flora.json` | `src/pending_species.py` |
| `data/sources_master.json` | `src/citations.py`, and the gate (every `source` must resolve to a key in it) |
| `data/community_words.json` | `src/db/polycultures.py` (the reseed: bump the schema), and Plan My Yard reads its `plan_words` |
| `data/excluded_taxa.json` | the gate (`data_quality.validate_excluded_taxa`), `src/db/polycultures.py` |
| `data/flower_colour_checks.json` | `src/colour_checks.py` |
| `data/hardiness_zones.json` | `src/climate.py`, `src/property_data.py` |
| `data/rainfall_fallback_prairie.json`, `data/soil_fallback_prairie.json` | `src/property_data.py` (nearest-centroid fallbacks) |
| `data/wind_fallback_prairie.json` | `src/wind_flow.py` |
| `data/food_plants_pack.json` | nothing in `src/`: the four fruit cultivars held out of the catalogue in V2.80 |

`data/fetched/` holds what the owner's fetch scripts brought back, before a
fold script writes it into the files above. It is not read by the app.

`data/plant_ecoregions.json` is the one file here you **do not hand-edit**. It is
generated by `scripts/seed_ecoregion_ranges.py` from GBIF occurrence records
(dev-time, run-once, commit the result), and every row carries the record count
and confidence band behind its claim. Writing a range in by hand would put an
unsourced number in the one table whose whole purpose is that its numbers are
sourced. A species with no entry keeps the tags in `plants.ecoregion`.

`data/plants_master.json`'s **flower colour** is likewise authored by a script
rather than by hand: `scripts/seed_flower_colour.py` is both the tool and the
provenance record, and every correction in it carries its reason. Read it before
editing a `flower_color` value. The cautionary tale is short: the column was
seeded per GENUS, which nobody noticed while it only tinted a floret in the 3D
preview, and the moment V2.47 made colour filterable it started answering "show
me the blue ones" with a red columbine. Anything you change there needs
`flower_colour_source` set alongside it, or the gate
(`data_quality.validate_flower_colour`) will treat it as an unchecked genus
default. A colour word in a common name is **not** sufficient evidence on its
own: it is very often the berry, the seed head or the foliage, and the five
species that trip that trap are listed in the script's `KEEP` table with the
reason each one is already correct. **A flower in
`data/flower_colour_checks.json` (every showy one, since V3.34) is corrected
there and not in the script**, which skips it: its `colours`, primary first,
and a `hex` of its own where its group's swatch is far from it, then
`colour_checks.apply` (V5.07). **A grass, a sedge or a rush is the exception**:
no check can hold one, being filed under straw whatever its colour, so one whose
recorded colour is wrong is a row of `HEADS` in the script (V5.08). A fruit's
colour and shape are rows of `scripts/seed_fruit_morphology.py`. A test runs
both scripts over the catalogue and expects them to change nothing.

The three `*_fallback_prairie.json` files are **offline regional approximations**
read at runtime by nearest-centroid lookup, not reseeded into the DB. Editing
them does **not** require a schema bump (no reseed involved), but they are still
gated: their shape is validated by the fetchers and their tests. See the
`external-data` skill for that side.

## Field reference (the required + load-bearing ones)

Grounded in `_seed_from_json_file` and `src/data_quality.py`.

**`plants_master.json` / `garden_plants.json`** — top-level JSON list of objects:
- **Required (else `data_quality` errors):** `common_name`,
  `scientific_name` (must look binomial — regex `_SCI_NAME_RE`), `plant_type`.
- **Strict enums (typo = ERROR):** `plant_type` ∈ {tree, shrub, herb,
  wildflower, groundcover, vine, grass, sedge, rush, fern, aquatic};
  `sun_requirement` ∈ {full_sun, partial_shade, full_shade} (may be a
  comma-list); `water_needs` ∈ {low, medium, high, moderate} (comma-list ok);
  `perennial_annual` ∈ {perennial, annual, biennial}; `deciduous_evergreen` ∈
  {deciduous, evergreen, herbaceous, semi-evergreen}; `growth_rate` ∈ {slow,
  moderate, fast}; `toxicity_pets` / `toxicity_humans` ∈ {none, low, high}
  (empty = unassessed, allowed); `spread_habit` ∈ {clumping, slow_spreader,
  aggressive_rhizomatous, self_seeding}; `availability_class` ∈ {big_box,
  garden_centre, native_specialist, seed_or_plug, rare}; `flower_form` ∈ the
  `FLOWER_FORMS` set (daisy, rays, spike, plume, umbel, globe, cluster, bell,
  trumpet, cattail, pea, whorl, star, cross, lily, none).
- **Hex-validated:** `flower_color`, `fruit_color` — empty or `#rrggbb`.
- **Numeric coherence (ERROR):** `soil_ph_min ≤ soil_ph_max`, both in [0,14];
  `hardiness_zone_min ≤ hardiness_zone_max`; `spacing_m` in [0,50];
  `mature_height_m` in [0,80].
- **Soft (WARNING, not blocking):** `growth_curve` ∈ {slow_start, steady,
  fast_early}; `native_to_alberta` ∈ {0, 1, "0", "1"}; `cal_*` statuses;
  `bloom_period`/`fruit_period` month tokens; unknown `permaculture_uses` tags;
  unknown `ecoregion`/`ab_ecoregion` keys; unknown `native_provinces` codes;
  duplicate `scientific_name`.
- **Calendar:** `cal_jan`…`cal_dec` → `planting_calendar` rows (anything not
  `""`/`"dormant"`). Status must match the schema CHECK (dormant, start_indoors,
  direct_sow, transplant, growing, harvest, pruning).
- **Uses:** `permaculture_uses` — comma-string or list of canonical keys from
  `_USE_DEFINITIONS` in `plants.py` (keystone_species, host_plant, bird_food,
  pollinator, nitrogen_fixer, …). Feeds the `plant_uses` junction. Unknown
  tokens are silently dropped at seed and warned by `data_quality`.
- **Province/ecoregion:** `native_provinces` (e.g. `"AB,SK"` or a list),
  `ecoregion`/`ab_ecoregion` (comma-list of ecoregion keys). If
  `native_provinces` is absent it's derived from `native_to_alberta`.
- Column name aliases the loader accepts: `spacing_m`↔`spacing_meters`,
  `mature_height_m`↔`mature_height_meters`, `perennial_annual`↔
  `perennial_or_annual`.

**`fauna_master.json`** — list; each entry needs `scientific_name`,
`common_name`, `taxon` (∈ lepidoptera, bird, bee, other_insect, mammal). Optional
`ab_native`, `native_provinces`, `range_notes`, `icon`, `description`,
`image_url`/`image_attribution`/`image_license`. Idempotent on
`scientific_name` (`INSERT OR IGNORE`).

**`plant_fauna_master.json`** — list of link objects with `plant` (a plant
`common_name`), `fauna` (a fauna `scientific_name`), `relationship` (∈
larval_host, nectar, pollen, seed_food, fruit_food, nesting, cover), optional
`specificity` (specialist/generalist), `source`, `notes`. Records **without**
`plant`+`fauna` keys (e.g. `{"_comment": …, "_sources": …}`) are metadata and
skipped. A link is dropped silently if either name doesn't resolve — so a
misspelled `plant`/`fauna` just disappears, it doesn't error. **Verify links land
by count** (see `check_community_coverage.py` idea; for fauna, assert a `SELECT
COUNT(*) FROM plant_fauna` in a temp-DB test).

**`bee_attributes_master.json`** — list keyed by `scientific_name` (must exist
as a `taxon='bee'` row in `fauna_master.json`). Fields: `genus`, `nesting_habit`
(∈ ground, cavity, pithy_stem, social_ground, cleptoparasite, unknown),
`host_genus`, `tongue_length` (∈ short, medium, long, unknown), `flight_season`
(free text), `floral_host_genera`, `pollen_specialist` (0/1/null),
`conservation_status`, `source`, `notes`. **Honesty invariant (P9, enforced by
`data_quality.validate_bee_attributes`):** a graded `tongue_length`
(short/medium/long) is only allowed for `Bombus ...` — use `unknown` elsewhere.

**`lepidoptera_attributes_master.json`** — list keyed by `scientific_name` (must
exist as `taxon='lepidoptera'`). Fields: `kind` (butterfly/moth/skipper),
`activity` (day/night/day_dusk/unknown), `flight_season`, `overwintering_stage`
(egg/larva/pupa/adult/migrant/unknown), `voltinism`, `nectar_flower_genera`
(NULL for non-feeding adults — do not fake a generalist default),
`larval_host_note`, `conservation_status`, `source`, `notes`. Larval host
*edges* live in `plant_fauna` (relationship=`larval_host`), not here.

**`nurseries_master.json`** — an **object** (not a bare list) with a `nurseries`
key plus `_comment`/`_disclaimer`/`_provenance` metadata. Each nursery: `name`
(required), `kind` (native_nursery/seed_house/garden_centre/society),
`province`, `city`, `lat`, `lng`, `url`, `sells` (mirrors `availability_class`),
`ships` (bool→0/1), `notes`.

## Adding a new plant end-to-end

1. Append the object to `data/plants_master.json` with at minimum
   `common_name`, `scientific_name`, `plant_type`, plus as many strict-enum
   fields as you can fill correctly. Use `""` for unassessed safety/sourcing
   (the filters treat empty as "no known toxicity / unassessed", a denylist —
   never invent a value to look complete).
2. If it hosts/nectars fauna, add the fauna to `data/fauna_master.json` (if new)
   and the edges to `data/plant_fauna_master.json` — matching `common_name` and
   `scientific_name` **exactly** (resolution is by exact string; a typo silently
   drops the row).
3. Optionally run the provenance/safety/sourcing scripts to stamp derived tags
   (below) rather than hand-filling — they are idempotent and auditable.
4. **Bump `_SCHEMA_VERSION`** and add a changelog line.
5. `python scripts/check_plant_data.py` must show **0 errors** (warnings ok).
6. Add/extend a temp-DB test asserting the plant (and any fauna links) seed in.
7. The suite: see CLAUDE.md, *Running tests* (`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`; read its `RESULT:` line).

## Provenance / safety / sourcing scripts

These curate derived tags in the JSON with their reasoning captured in-script —
**idempotent** (re-running reproduces the same result), so prefer them over
hand-edits for bulk classification. Run from the repo root; they rewrite the
JSON in place (review the diff, then bump the schema version).

| Script | What it stamps |
|---|---|
| `scripts/apply_safety_tags.py` | `toxicity_pets`/`toxicity_humans`/`has_thorns`/`spread_habit`/`safety_source` from a curated denylist (ASPCA + poison-control sources). Denylist model: tags only *known*-toxic plants; unassessed stay empty. |
| `scripts/seed_growing_facts.py` | `sun_requirement`, `water_needs` and `bloom_period` of the plants that were looked up, with who says so beside each (V5.24, F548 and F550). Change such a value **there, with its source**, never in the JSON: a test runs it and expects no change. `scripts/where_facts_stand.py` counts what has a source (`docs/DATA_GAPS.md`; `--write` after any change, or its test fails). |
| `scripts/photos_still_up.py` | Nothing: asks iNaturalist's store about every photograph the app shows (half a minute) and names those their owners have taken down, with what to do about each (V5.24: four of 2,572 were gone). |
| `scripts/apply_sourcing_data.py` | `price_low_cad`/`price_high_cad`/`availability_class`/`sourcing_notes` — Alberta retail ESTIMATES, defaults from `src/sourcing.py:TYPE_PRICE_DEFAULTS`. |
| `scripts/tag_prairie_provenance.py` | Adds `moist_mixedgrass` ecoregion + `native_provinces` (e.g. `"AB,SK"`) by ecoregion continuity across the AB/SK border (P9 — a coarse, transparent inference, not a per-species range map). |
| `scripts/check_community_coverage.py` | Read-only: reports which retail-native plants are missing from seeded communities and flags any community member name that won't resolve. |
| `scripts/expand_fauna.py`, `scripts/expand_fauna_sk.py`, `scripts/expand_prairie_flora.py` | Bulk roster expanders for fauna / prairie flora. |

## Correcting a morphology value by hand (the bench)

`scripts/tune_morphology.py` (plants) and `scripts/tune_fauna.py` (animals) are
the benches. **A correction there is refused unless it says where it came
from** — and understanding why saves a confusing afternoon:

The `seed_*_morphology.py` seeders overwrite any species whose `*_data_source`
still reads `estimated`. That is deliberate — it stops a genus-level default
from erasing the only real numbers in the catalogue. The corollary is easy to
miss: **changing a number and leaving the source at `estimated` produces an edit
the next seeder run deletes.** It happened (a `florets_per_head` corrected 24 →
1) and surfaced only weeks later, as `test_the_seeder_is_idempotent` failing
with a message that names neither the species nor the cause.

So the save endpoint now refuses it, while the person is still looking at the
screen (`_provenance_gap`). To make a correction stick, set **in the same
save**:

| field | value |
|---|---|
| `flower_data_source` / `leaf_data_source` | `photo`, `flora` or `measured` — never leave `estimated` |
| `flower_data_citation` / `leaf_data_citation` | *which* source: `FNA vol. 21`, `Budd's 442`, `my yard 2026-08-03` |

The refusal is deliberately not an auto-fill: inventing a source would assert
provenance nobody supplied, which is worse than the bug (P9).

## Data-quality validation gate

`src/data_quality.py:validate_all()` is the gate. It returns `(errors,
warnings)`; **tests assert `errors == []`** while warnings are the visible
data-debt backlog (uncertainty markers like `"August?"`, known duplicate sci
names with `NOTE:`/`FLAG:` markers, unpromoted use tags). The split is
deliberate: errors are things the running app actively mis-parses (a typo in a
strict enum silently falls back to a default and breaks a score); warnings are
gracefully handled.

Two extra fauna validators run inside `validate_all`, not just in isolation:
`validate_bee_attributes` (the Bombus-only tongue invariant, fauna
cross-reference) and `validate_fauna_images` (bee photos must be **CC0 or
CC-BY** — commercial-safe, no NC/SA — and any non-CC0 photo needs a non-empty
attribution). If you add a bee photo, mind the licence.

`validate_all` only covers `plants_master.json` + `garden_plants.json` + the
fauna spine. **If you ship a NEW seeded data file, add it to the `files` list in
`validate_all()`** (and to the reseed wipe list per the `schema-change` skill).

## Pitfalls & gotchas

- **Forgetting the schema bump** is the #1 failure: your rows never reach
  existing installs. The reseed also fires on `count < 100`, so a local dev DB
  might mask the bug.
- **Silent drops on name mismatch.** `plant_fauna`, companions
  (`SEED_COMPANIONS` in `src/db/seed_data.py`), and community members all
  resolve by exact `common_name` / `scientific_name`. A typo doesn't error — the
  row just vanishes. Assert counts in a test.
- **`garden_plants.json` is empty, and is skipped by name.** Were it filled
  again, `_seed_from_json_file` drops any entry whose `common_name`
  (lowercased) already exists from `plants_master.json`. It cannot *override*
  a native entry.
- **Empty string ≠ `"none"` for safety.** The pet/kid-safe filters are a
  denylist: `""` (unassessed) passes and is surfaced with a "no known toxicity,
  not a guarantee" caveat. Don't backfill `"none"` to look thorough — you'd be
  asserting a safety claim you didn't verify.
- **`bee_attributes` / `lepidoptera_attributes` seed AFTER `fauna`.** They
  resolve `scientific_name → fauna_id`; a bee/lep whose species isn't in
  `fauna_master.json` is skipped. Add the fauna row first.
- **`nurseries_master.json` is an object, not a list** — the loader reads
  `payload["nurseries"]`. Adding entries at the top level (as a bare list) would
  seed zero rows.
- **P12** — restated because it matters most here: never operationalize
  Indigenous plant-use knowledge in `permaculture_uses`, `notes`, or community
  names without FPIC, never add to the withheld `notes` rows, and never show
  `notes` on a new surface. When in doubt, stop.

## Validation (run these)

From the repo root:

```bash
# The seed-data gate — must exit 0 (warnings are allowed):
python scripts/check_plant_data.py --quiet

# The unit-test wrapper of the same gate + junction seeding invariants:
python -m unittest tests.test_data_quality tests.test_uses_junction tests.test_fauna tests.test_nurseries -v
```

The suite: see CLAUDE.md, *Running tests* (`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`; read its `RESULT:` line).

`check_plant_data.py --quiet` should exit 0 (warnings are allowed) and the
modules report `OK`.
