# CLAUDE.md — Working Notes for Claude Code Sessions

Read whole at the start of every session, so **everything here has to earn its
place in every session**. What a module does, and how it got that way, lives in
its docstring, its plan in `docs/plans/` and its row in
`.claude/skills/codebase-map/modules.md`; how to do a kind of work lives in a
skill (`.claude/skills/README.md` routes to them). Add here only what every
session needs, and prefer a pointer to a paragraph (rewritten V3.94).

## Project at a glance

**Prairie Crocus** is a PyQt6 desktop app (Python 3.10+) for designing
landscapes with native plants: lawn-to-habitat conversion, pollinator gardens and
ecological restoration in Alberta and the Canadian prairies. Local SQLite
storage; Leaflet inside QWebEngineView for the map; a three.js 3D preview;
PyInstaller + NSIS (Windows) and a DMG (macOS). Entry point: `python main.py` →
`src.app.MainWindow`.

- **Names.** It was **PermaDesign** until V1.69 and **Site & Pattern** until
  V3.68. Every string a person reads says `branding.APP_NAME`; internal names
  (the data folder, `permadesign.db`, `permadesign_api`, QSettings,
  `SiteAndPattern.exe`, `SITEANDPATTERN_ALLOW_NETWORK`) keep the old ones on
  purpose, and renaming them loses people's designs or breaks the updater.
- **The repository is `Prairie-Crocus` on GitHub** (renamed from
  `Site-and-Pattern`; the app's links follow it since V3.91). GitHub redirects
  the old address, and a clone's folder and remote may still say the old name.
- **The app plans gardens with `generate_design_offline` and has no AI in it.**
  The AI planner was removed in V3.92; `tests/test_no_ai_in_app.py` holds that.
- **A clone here is shallow** (about 50 commits, one branch, no tags), so
  `git log` cannot date an old release. The GitHub release can:
  `gh api repos/<owner>/<repo>/releases`. **In a cloud session only GitHub's
  REST API answers**: `gh api …` and `gh run list` work; `gh pr …` and
  `gh release …` return 403.
- **`main` is not where the work is.** It trails the newest `V` branch by
  dozens of commits (it sat at V3.98 in December 2026). Never cut a branch
  from it.
- **The 3D preview is active work**: the owner is perfecting it through
  January 2027. No session can see it on a graphics card, so each 3D change
  adds what to look at to `docs/OWNER_CHECKS.md` (below).

## Design philosophy (read this first — weave it through your work)

This is not a generic plant-placement tool, and work that ignores its philosophy
tends to be technically fine but spiritually off. The sources of truth:

- [`docs/DESIGN_PHILOSOPHY.md`](docs/DESIGN_PHILOSOPHY.md): the thirteen
  principles, each with where it lives in the code and an honest **State**
  marker (*strong / partial / gap*).
- [`docs/homeowner/`](docs/homeowner/README.md): the V3.17 plan that built the
  homeowner's path. Its fifteen increments shipped by V3.32;
  `13-after-the-plan.md` says what is left, all of it the owner's. Read a part
  before changing what it designed (the start screen, the simple app, the
  Edmonton pack). New work comes from the backlog and the owner's notes
  (`docs/feedback/`, kept word for word).
- [`docs/BACKLOG.md`](docs/BACKLOG.md): everything not yet built, with the
  owner's pending decisions in one table at its top. A row that ships moves to
  `docs/BACKLOG_ARCHIVE.md`.
- [`docs/ID_LEDGER.md`](docs/ID_LEDGER.md): **every feature ID and the next free
  one.** IDs have collided four times: take the next from the ledger, never from
  memory, and move its pointer.
- [`docs/OWNER_CHECKS.md`](docs/OWNER_CHECKS.md): **what only a real screen can
  settle**, as a list the owner ticks. A session adds to it and never ticks it.
- **Before any 3D work**, read the `scene-3d` skill and its `models.md`.
- [`docs/REFERENCES.md`](docs/REFERENCES.md): the bibliography.
- History, not instructions: `docs/archive/`, and every plan but the current
  one.

**The thirteen principles, in one line each:**

1. Living systems self-organize from the bottom up — encode generative rules, not fixed layouts.
2. The best designs disappear into their context — aim for "grown, not designed".
3. Relationships matter more than components — the edge between species is the unit of value.
4. Time is the most undervalued design variable — design the trajectory, not the install day.
5. Perception is constructed, not received — make invisible ecology *visible*.
6. Conventional value metrics miss ecological value — make ecological value legible.
7. Generalist knowledge produces the most original insights — cross domains deliberately.
8. Repair is more sophisticated than creation — restoration/conversion is first-class.
9. Uncertainty is a feature, not a bug — ship ranges and confidence, never false precision.
10. Design for relationships, not objects — plants are nodes in a network.
11. The body and the site know things the screen does not — drive the user outside.
12. Indigenous knowledge is honoured through relationship, not extraction.
13. A native planting has to be loved to survive — beauty is the mechanism the ecology
    survives contact with people by, not decoration on top of it (adopted V2.33).

**HARD RULE (P12):** Do **not** incorporate Indigenous ecological knowledge, land-management
practices, plant-use traditions, or design frameworks into the data model, recommendations, seed
data, or UI without explicit **free, prior, and informed consent** from the relevant communities.
Until that consent exists, treat any reference as *directional only* — point toward the knowledge,
never encode or operationalize it. If a task seems to push in that direction, stop and raise it
with the user rather than proceeding.
A go-ahead for something else is not an answer to a P12 question: ask it alone,
and record the answer word for word.

**Keep the weave intact.** A file strongly aligned with a principle carries
`Design principle P# — see docs/DESIGN_PHILOSOPHY.md` at its top, and the doc's
State markers stay honest; `tests/test_philosophy.py` holds both. The
`philosophy-check` skill is the pre-design check.

## A session, start to finish

1. **Branch.** A session usually starts on the **last shipped** branch, and
   the hook below keeps you there and says "develop and push here". That is
   right only for finishing that release. For a new increment ask the server
   for the newest branch:

   ```bash
   git ls-remote --heads origin 'refs/heads/V[0-9]*' | sed 's#.*refs/heads/##' | sort -V | tail -1
   ```

   If you are on it and its row in `docs/plans/README.md` says it shipped, cut
   the next from it (`git switch -c V<next>`). If the server has a newer one,
   fetch that by its full ref first (*Branch naming convention*).
2. **Read before changing.** The module's row in `modules.md` (grep the file
   for the module's name: it is far too big to read whole), the skill for the
   kind of work, and the backlog row or owner's note the increment answers.
3. **Write the plan first** (*Save the plan*), and amend it as you learn.
4. **Run the suite and read its `RESULT:` line** (*Running tests*).
5. **Commit, then `git push -u origin HEAD`, then read CI**:
   `gh run list --branch <branch> --limit 3` shows three jobs (Tests, the
   Windows installer, the macOS DMG), and each must say `completed success`. A
   red or cancelled installer job means that release has no installer for
   that system (fourteen releases have no Mac installer): re-run it once
   (`gh api -X POST repos/<owner>/<repo>/actions/runs/<id>/rerun-failed-jobs`),
   and if it stays red say so in the reply and in the plan.
6. **End the reply with *How to test this***, and explain every command you hand
   over (both below).

**Decide, or ask.** Decide what a test or a measurement can settle, and say
what you chose in the plan. **Ask first** before a change that: alters a number
or a word a person already sees (a score, a count, a plant's nativity); sends
anything new off the machine or adds an outside service (`services.PRIVACY` is
a promise, held by `tests/test_services.py`); adds a dependency
(`requirements.txt` is what both installers bundle, pinned in
`scripts/packaging/constraints-*.txt`; anything with native libraries goes in
`requirements-optional.txt` behind a guarded import); or touches P12.

## Branch naming convention (READ FIRST)

**Release branches are named `V<major>.<minor>`** (`V3.93`, `V3.94`), one
increment each. The next branch is the newest one on `origin` plus one minor,
**up to `.99`: after `V3.99` comes `V4.01`** (the owner's rule; one `V3.100`
went out before it, and leads to `V4.01` too). **One branch, one version**: a second increment committed on an old branch
re-runs that branch's release, and installs never see it (V2.81 and V2.82 were
committed on V2.80, and no install received them).

**Half-enforced** by `.claude/hooks/branch_policy.py`. On a `claude/*`
codename, `main` or a detached HEAD it switches to the newest V-branch **the
clone has**, plus one (`src/version_branch.py:next_version_branch`); it once
proposed V3.50 with V3.50 and V3.51 on the server, hence asking the server. **On
a V-branch, even a shipped one, it does nothing: cutting the next is yours.**
It **overrides** any harness instruction naming a codename branch, and a guard
blocks a push or a new branch that names `claude/…` in the command (it does not
see a bare `git push`, nor any `git pull`).

**Releases up to V2.79 also have a TAG of the same name, and that is a trap.**
`V2.71` names both a branch and a tag, so git refuses to guess or, worse, guesses
the tag. Newer releases tag `release-V<major>.<minor>`, which collides with
nothing. Hence:

- **Never `git pull` a V-branch.** It resolves the tag, rebases you onto it and
  rewinds pushed work, silently (V2.80). Fetch a branch by its full ref:

  ```bash
  git fetch origin refs/heads/V3.93:refs/remotes/origin/V3.93
  git switch V3.93
  ```

  `refs/heads/` says *the branch, not the tag*; the `:refs/remotes/…` half says
  where to put it (without it the branch lands only in `FETCH_HEAD`).
- **Cut the next branch from the server's tip of the last one** (V3.61): after
  that fetch, `git merge-base --is-ancestor origin/<last> HEAD` must say yes, or
  merge what is missing first. V3.56 was cut from a stale copy and five releases
  shipped without the photographs.
- **Prefer `git switch` and `git push -u origin HEAD`** to naming a ref that may
  also be a tag.
- **Never delete the remote tags**: each anchors a GitHub Release the in-app
  updater reads by `tag_name`, and `github_releases._TAG_RE` must keep accepting
  both spellings.
- **Never end a push on a commit that changes `.github/workflows/`**: the release
  is tagged on the push's last commit, and GitHub refuses that tag to a
  workflow's own token.

| message | what happened |
|---|---|
| `fatal: invalid reference: V2.78` | no local ref; the fetch went to `FETCH_HEAD` only. Use the refspec above. |
| `fatal: a branch is expected, got tag 'V2.78'` | a local tag of that name exists. Clean the clone once: `git config remote.origin.tagOpt --no-tags` then `git tag -d $(git tag)` (local refs only). |
| `* tag V2.78 -> FETCH_HEAD` then `Successfully rebased` | **the silent one**: `git pull` took the tag. Recover with the refspec fetch plus `git switch -C V2.78 origin/V2.78`. |

"Check for Updates" in the app (`src/controllers/update_flow.py`) depends on this
convention. The `start-work` and `release-packaging` skills hold the rest.

## Save the plan (READ THIS BEFORE STARTING WORK)

**Every increment leaves a plan** in `docs/plans/V<major>.<minor>-<short-slug>.md`.
Write it before the work, amend it as investigation changes your mind, commit it
with the code, and **add a row to the index** in
[`docs/plans/README.md`](docs/plans/README.md), which has the house style.

A plan records the *reasoning*: what was measured, what was decided and why,
what was deliberately left alone, and what could not be verified. The commit log
already says what changed.

## Hand back a test plan (DO THIS AT THE END OF EVERY INCREMENT)

A green suite tells the *author* the code works; the **owner** cannot see it.
Every increment ends with a short **How to test this** section **in the final
reply**. For each user-visible change:

1. **Where it is**: the literal click path from a cold start (*"Open the app →
   right panel → Analysis tab → Relationships sub-tab → tick 'Relationship
   web'"*), never "in the analysis panel".
2. **What you need first**: the preconditions (plants placed, a boundary, a site
   pin, an internet connection). Most "it doesn't work" reports are one unmet.
3. **What you should see**, concretely enough to disagree with.
4. **What tells you it is broken**, above all the failure that looks like
   "working but empty".
5. **The fastest check without the GUI**, when one exists: a `python3 -c`
   one-liner against `src/permadesign_api.py`, a script, one test module.

6. **Where the installs are**: the newest promoted release
   (`gh api repos/<owner>/<repo>/releases/latest --jq .tag_name`) and how many
   pre-releases sit after it. A person with the app installed sees nothing
   until one is promoted.

Say plainly **what you could not test yourself** and why. An untested claim
labelled as tested is worse than an admitted gap. **Whatever only a real screen
can settle (a graphics card, Windows, macOS, a printer) also goes into
[`docs/OWNER_CHECKS.md`](docs/OWNER_CHECKS.md)** under its section, as a click
path with what should be seen and what would be wrong. A line leaves that file
only with the owner's date on it; never tick one yourself. Internal refactors
need one line on what would have broken, not a click path.

## Explain every command you hand over (ADOPTED V2.61)

**The owner is learning the tooling by using it**, so a command is never handed
over bare. Before they run it, say briefly:

1. **What it does**, the intent, not the man page.
2. **Why this command and not the obvious one** (`git switch` rather than
   `git checkout`, the refspec rather than `git pull`).
3. **How to read the output**: which number is the one that matters.
4. **What failure looks like**, when a wrong-but-plausible outcome exists.
5. **Anything destructive, flagged before the command**, with the safe
   alternative first (`git stash` over `git restore`).

It has paid for itself: `-- observations` (a space) silently ran another mode
for two hours, and `git pull` could not fetch a new release branch.

## Running tests

```bash
python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25
```

**Read the `RESULT:` line**, not the exit code. Each module runs in its own
process, several at a time; name modules to run just those
(`python scripts/run_tests.py tests.test_runoff tests.test_exclusion`). Every run
writes **`test-results.txt`** (UTF-8, headed with branch and commit): the file to
ask the owner for, never a redirected console.

- **The slow tier**: a test of 10 s or more is marked `@slow("why")` and runs
  only with `--all` (CI runs `--all`, then `python -m src.cli validate-data`).
- **A skipped test proves nothing: read the skip count.** A fresh container
  has no Qt, and the run ends `RESULT: FAILED` on a thousand skips and some
  forty import errors, none of them the code's. Install what CI installs:
  `pip install -r requirements.txt -r requirements-optional.txt`, then the
  `apt-get` line in `.claude/skills/testing/environment.md` (the wheel alone
  fails on `libEGL.so.1`). With everything present about 13 skip.
- **Python's fetches are blocked** (`tests/__init__.py`), and each process gets
  its own data folder and settings on Windows and Linux, so no test touches a
  person's database there. Two holes: a page in Chromium can still ask the
  map-tile servers, and on a Mac the data folder is the real one.
- **Write tests with `tests/_support.py`**, not a copy of it: `temp_db()` (a
  database with this run's seeded catalogue copied in, so a module needs no
  seed of its own), `qapp()`, `parsed(path)` (one parse of a source file),
  `node()`/`run_node()`/`skip_without_node`, `headless_dom(page)` (Chromium over
  a page in `html/`), `SWIFTSHADER`, and `slow`. Write `TestCase`s.
- `python -m unittest discover -s tests -t .` also works, in one process. **The
  `-t .` is load-bearing**: without it the offline guard is never imported.
- **A page a test drives in Chromium waits for the whole viewer**
  (`w.document.readyState === 'complete'`), and writes an error after a timeout
  that the test fails on. Waiting for one function raced the viewer's later
  chunks (V3.93, V4.67; `tests/test_scene3d_render.py` holds it).
- **Loggers are named `sitepattern.<module path>`** (`src/log.py`): give
  `assertLogs` the module's `_log`, not its `__name__`.
- **`tests/test_undo_redo.py` is left out of the command and of CI** because it
  used to crash a container. It passed here three times in December 2026 (37
  tests, under a minute); until a CI trial settles it, run it alone after
  touching anything undoable: `python scripts/run_tests.py tests.test_undo_redo`.
  When a run dies with no summary, read the table in
  `.claude/skills/testing/environment.md` before suspecting the code: four aborts
  have each surfaced in a later module than the one at fault.

## Where things are

`main.py` → `src/app.py` (`MainWindow`); behaviour lives in `src/controllers/`
and in modules wired from `app.py` (the shim pattern, held by
`tests/test_architecture_guard.py`). The subsystem map is the `codebase-map`
skill; its `reference.md` lists about half the modules by one line. **Grep
`modules.md` for a module's file name before changing it**: where it has a row,
the row holds the rules its docstring does not. No row does not mean no rules:
read the docstring. A new module with a rule of its own gets a row in the same
commit.

| Area | Where |
|---|---|
| Placed plants and undo | `src/project_store.py` (the one write path), `src/controllers/persistence.py` |
| The map | `src/map_widget.py`, `html/map.html` and `html/map/*.js` (classic scripts sharing globals; load order matters), `src/controllers/map_events.py` |
| Things in a yard | `src/yard_kinds.py` (every kind, one table), `src/yard_palette.py`, `src/yard_rows.py`, `src/yard_upgrade.py`, `src/loose_ground.py` (what gravel and wood chips take and cost); their models `tools/yard_things/`, the list's pictures `scripts/make_yard_pictures.py` |
| The catalogue and its database | `src/db/schema.sql`, `src/db/plants.py`, `src/db/migration_floor.py`, `data/*.json`, `src/data_quality.py` |
| A place's own data | `src/region.py` and `data/regions/<key>/`, `src/native_here.py`, `src/local_stock.py`, `src/region_climate.py`, `src/design_native.py` |
| Plan My Yard | `src/llm_design.py` (`generate_design_offline`; the file keeps its old name), `src/planting_rules.py` (every number and rule a plan follows; `docs/PLANTING_RULES.md` lists them), `src/bed_layout.py` and `src/bed_preview.py` (new beds where none are drawn, shown first), `src/bed_composition.py`, `src/sight_lines.py`, `src/plan_layers.py`, `src/plan_cover.py`, `src/bed_shares.py`, `src/plan_leaves_out.py`, `src/open_ground.py`, `src/exclusion.py`, `src/placement_score.py`, `src/design_critic.py` |
| Water | `src/runoff.py`, `src/runoff_ground.py`, `src/hydrology.py`, `src/rain_garden_planting.py`, `src/pond_planting.py`, `src/water_budget.py` |
| Sun, shade, terrain, wind, soil | `src/shade.py`, `src/terrain.py`, `src/site_heights.py`, `src/wind.py`, `src/soil_grid.py`, `src/property_data.py` |
| Geometry | `src/geometry.py` (point in ring or polygon, ring area, pieces joined into lines), `src/projection.py` (lat/lng ↔ metres) |
| How the yard is doing | `src/yard_overview.py` and `src/yard_overview_*.py`, `src/through_the_year.py`, `src/what_it_feeds.py`, `src/habitat_score.py`, `src/maintenance_calendar.py` |
| The Design tab's six pages | `src/design_cards.py`, `src/pictures.py`, `src/photo_tiles.py`, `src/picture_style.py` (the kit: a picture first, one short line, the rest behind an ⓘ or a fold; `tests/test_design_tab.py` counts the words), then `src/yard_overview_page.py`, `src/year_cards.py`, `src/planted_rows.py`, `src/habitat_page.py`, `src/year_by_year.py`, `src/hours_card.py`, `src/water_page.py` |
| Plant pages, the picker and the lists | `src/species_page.py`, `src/plant_page_sections.py`, `src/plant_picker.py`, `src/list_photos.py`, `src/plant_list_view.py`, `src/community_rows.py`, `src/plant_filters.py`, `src/filter_area.py`, `src/plant_priority.py` |
| Records, ranges, nativity | `src/site_fit.py`, `src/fauna_fit.py`, `src/ecoregion_ranges.py`, `src/occurrence_points.py`, `src/nativity.py`, `src/confidence.py` |
| The 3D preview | `src/scene_contract.py` (`build_scene`), the other `src/scene_*.py`; the window and its parts `src/scene3d_*.py`, `src/map3d_widget.py`, `src/map3d_js.py`; `html/scene3d/` (chunks listed in `html/scene3d/chunks.js`); the `src/*_habit.py` bodies; a house's low parts, its doors, the driveways and the front walks `src/house_parts.py`, `src/house_doors.py`, `src/scene_drives.py`, `src/front_walk.py`; a raised deck `src/decks.py`; the insects' looks `src/insect_forms.py`, `src/lep_looks.py`, the birds' `src/bird_forms.py`, `src/bird_plumage.py` |
| The start screen and the worked examples | `src/start_screen.py`, `src/start_flow.py`, `src/onboarding.py`, `scripts/make_example.py`, the `examples` in `data/regions/<key>/region.json` |
| Growth and time | `src/woody_growth.py` (a tree's or a shrub's size in any summer), `src/succession_engine.py`, `src/timeline_growth.py`, `src/growth_sources.py` (`data/growth_sources.json`) |
| A real lot read from outside data | `src/osm_features.py`, `src/lidar_features.py`, `src/city_lidar.py`, `src/scan_sources.py`, `src/tree_detect.py`; its trees `src/city_trees.py`, `src/existing_trees.py`, `src/town_trees.py` (the trees a town plants, which the catalogue leaves out) |
| What a file or a page may do | `src/design_safety.py` (a design is checked at `load_project`), `src/map_js.py` (`_num`), `src/web_page.py` (`GuardedPage`), `src/web_assets.py` (the loopback server) |
| The printed plan | `src/print_flow.py`, `src/pdf_export.py` (its parts, in order), `src/pdf_sheet.py` (the paper: 9-point type at least), a `src/pdf_*.py` for each part, `src/planting_places.py` (each bed to plant from), `src/planting_map.py`, `src/height_map.py`, `src/plan_drawing.py`; as text, `src/planting_plan_export.py` |
| The side panel | `src/side_panel_layout.py`, `src/advanced_tools.py` (the one switch), `src/vocabulary.py` (the words) |
| The website | `src/static_site.py` and `src/static_site_*.py`, `src/site_facets.py`, `html/site/` (`python -m src.cli build-site <dir>`) |
| Scripting | `src/permadesign_api.py`, `src/cli.py`, `src/mcp_server.py` (a frozen contract) |
| Updates and releases | `src/github_releases.py`, `src/controllers/update_flow.py`, `src/app_version.py`, `.github/workflows/`, `scripts/packaging/` |
| Outside services | `src/services.py` (credit every one there), `src/http_utils.py` |

## Rules that cross modules

Each has bitten once, and most are held by a test. The module named owns the
rule; its row in `modules.md` says why.

- **Placed plants are written only through `src/project_store.py`**
  (`tests/test_project_store.py` greps the tree for anything else).
- **What is true of one place lives in its region pack.** Never type a place's
  name, a pack's coordinates or a literal `native_near` into a module
  (`tests/test_region_guard.py`). What "native" means for a design is
  `design_native.rule`: never read `native_to_alberta` for a design.
- **Ask `yard_kinds`, never a list of your own,** what a drawn or placed thing
  is, and never decide what an area is from its `shape_type`.
- **One number, one source.** A figure the Overview, a page and the PDF all show
  comes from one function: animals through `what_it_feeds.food_counts(…, lat=,
  lng=)` or `counted`, score through `habitat_score.score_for_project`, shade
  casters through `shade.casters_from_project`, water through `runoff.ground`,
  gravel and wood chips through `loose_ground`,
  hours from the ground (`maintenance_calendar.ground_of`), never per plant.
- **One geometry.** The map stores only `(lat, lng)`. Metres go through
  `src/projection.py`; point-in-ring, point-in-polygon and ring area through
  `src/geometry.py` (V3.93 folded thirteen copies into it). Watch the order: GeoJSON
  rings are `[lng, lat]`. The `geo-projection` skill has the traps.
- **No file of the app's own over 1,000 lines.** The files already over are held
  at their size in `OVER_THE_LIMIT` (`tests/test_architecture_guard.py`), only
  down: a file that shrinks more than 20 lines under its number fails until the
  number follows it. Split by meaning, never at an arbitrary line.
- **Unknown is not absent (P9).** A plant or animal with no record near a yard
  ranks level with one recorded elsewhere and is never filtered out
  (`site_fit`, `fauna_fit`); a blank field is not an estimate
  (`src/confidence.py`); nothing recorded draws nothing.
- **The free-text notes reach no plant page, 3D card, PDF or website (P12).**
  One older surface still shows them (a community member's detail,
  `src/polyculture_panel.py`), and whether it should is the owner's to rule
  on: add no other, and do not add to the notes.
- **Nothing `build_scene` calls may reach the network**: it runs on the main
  thread on every slider tick.
- **In 3D, read `standing_plants(scene)`, never `scene["plants"]`.** Anything on
  the ground asks `terrainHeightAt` or `onGround`; never place a camera from
  `bounds`; the season never changes a plant's `height_m`.
- **A plant's `flower_form` is the pollinator logic's**: never change it to make
  a flower draw (`tests/test_bloom_anchors.py`).
- **A JavaScript copy of a Python function is held to it by a test** that runs
  the JS under Node (`run_node`), word for word: the two drift otherwise (the 3D
  size label had, V3.94).
- **Work beside the window goes through `qt_safety.thread_for(worker, owner)`**,
  never a `QThread` or a `moveToThread` of your own: that wiring froze the app
  for good (V5.13, F505; `tests/test_qt_safety.py`).
- **A widget over the map is the map's sibling, never a child of the web view.**
  A new map layer that takes clicks must stop them, or they read as the
  boundary's.
- **Address a side-panel page by its widget, never its index**
  (`keyboard_help.show_panel`); a surface the advanced tools hide goes in
  `advanced_tools`' registry.
- **Bind a key once.** No text under 12 px, 4.5:1 contrast for text, 24 px for
  every control (`src/target_size.py`, read off the real window by
  `tests/test_app_smoke.py`).
- **Credit every outside service in `src/services.py`**, which owns the one
  User-Agent.
- **A design file is somebody else's JSON (V4.32).** It comes in only through
  `project.load_project`, which checks it (`src/design_safety.py`). A number
  written into the map's script goes through `map_js._num`, a string through
  `_jsstr`, an object through `_jsobj`; a file's words that reach markup go
  through `escH` (map) or `esc` (3D). A new web view gets a `GuardedPage`.
  `tests/test_hostile_design.py` and `tests/test_web_page.py` hold these.
  Both pages carry a Content-Security-Policy (`web_assets.policy_for`,
  V4.44): no inline handler, no string evaluated, no outside host the page's
  table does not name (`tests/test_page_policy.py`).

## The database and the seed data

The schema version is `src/db/plants.py:_SCHEMA_VERSION`. **Bump it whenever
`src/db/schema.sql` or a file the reseed loads changes meaningfully** (grep
`src/db/` for `resource_path("data"`: `plants.py` and `seed_birds.py` name them;
a file read at run time, such as a region pack or `growth_sources.json`, needs
no bump): a bump makes the next launch wipe and reseed the catalogue, and
without one, installs never see the change. The `schema-change` and `seed-data`
skills are the playbooks.

- **Add a new dependent table to the reseed's wipe list** in `init_db`.
- **Never wipe a table holding what a person made.** Communities and photos are
  wiped only where `origin='seed'`; discoveries and learn state never. **Plant
  ids are not stable across a reseed**: a person's community members, and since
  V4.79 a saved design's plants (`src/design_plants.py`), are re-pointed by
  name, and anything new that holds a plant id must be too.
- **A database older than v46 is set aside, not migrated** (V3.94,
  `src/db/migration_floor.py`): renamed `permadesign.db.before-v46`, rebuilt, and
  the person's communities and plant mixes copied across. Migrations from v47 on
  stay in `init_db`'s chain and run on a fresh install too, so each must be a
  no-op against a database `schema.sql` has just built.
- **`permaculture_uses` is a junction** (`plant_uses`), synthesized into a comma
  string on read by `get_all_plants` (which `get_plant` reads through) and
  `search_plants`. The column is gone; never add it back.
- **FK constraints are on at runtime** and off during the bulk reseed.
- **Taxon names.** The common name is the foreign key here (edges in
  `plant_fauna_master.json` join on it; public URLs are slugged from it). Rename
  with `scripts/rename_common_name.py` or `scripts/rename_taxon.py`, merge with
  `scripts/remove_taxon.py --merge-into` (plants only: an animal, which joins
  by its scientific name, with `scripts/rename_animal.py`), and compare names with
  `taxon_names.binomial()`, never by eye. Sixteen newer names the site has not
  adopted (*Galium* → *Trichogalium* and the like) stay as the owner chose in
  V3.77, shown beneath the familiar one (`src/newer_names.py`); the data gate
  fails on any new synonym. Before touching range maps, the site
  build or nativity, read **Handing this over** in
  [`V2.79-the-range-stops-being-ecoregions.md`](docs/plans/V2.79-the-range-stops-being-ecoregions.md):
  its decisions are the author's and are not to be reopened.
- **The database lives in the user's data folder**, never the source tree:
  `~/.local/share/Site & Pattern/permadesign.db` (Linux), `%APPDATA%/Site &
  Pattern/` (Windows), `~/Library/Application Support/Site & Pattern/` (macOS).
  `src/user_paths.py` is the one source of the path. The folder kept its old name
  through the rename because it holds every design.

## Do not

- Commit or push to a `claude/*` codename branch, or `git pull` a V-branch.
- Skip the schema bump when the schema or the seed data changes.
- Hand-edit a person's database or saved designs, or tell anyone to delete the
  data folder: it holds every design. To change what the app knows, change the
  seed JSON and bump the schema.
- Encode Indigenous knowledge without consent (P12, above).
- Use `--no-verify` or `--no-gpg-sign` on real commits unless asked.
