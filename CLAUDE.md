# CLAUDE.md — Working Notes for Claude Code Sessions

This file is read automatically at the start of every Claude Code session
in this repository. It documents conventions and context that are easy to
miss otherwise. **It is kept short on purpose (V3.90)**: what a module does,
and how it got that way, live in its docstring, its plan in `docs/plans/` and
its row in `.claude/skills/codebase-map/modules.md`. Add here only what every
session needs.

## Project at a glance

**Prairie Crocus** is a PyQt6 desktop app (Python 3.10+) for designing
landscapes with native plants — focused on lawn-to-habitat conversion,
pollinator gardens, and ecological restoration in Alberta and the
Canadian prairies. Local SQLite storage; Leaflet inside QWebEngineView
for the map; PyInstaller + NSIS for the Windows installer.

Entry point: `python main.py` → `src.app.MainWindow`.

The product was named **PermaDesign** until V1.69 and **Site & Pattern** until V3.68;
user-facing surfaces now read **Prairie Crocus** (`src/branding.py`), while internal
identifiers keep older names on purpose (see the Database-path note below and
`docs/plans/V3.68-prairie-crocus.md`). The GitHub repository was renamed from
`Site-and-Pattern` to `Prairie-Crocus` (found during V3.90; the app's links follow it
since V3.91); GitHub redirects the old address, which copies installed before V3.91
still use, and a clone's folder may keep the old name. The design philosophy that
drives the app lives in `docs/DESIGN_PHILOSOPHY.md` — strongly-aligned modules carry a
one-line `Design principle P#` anchor pointing back to it, guarded by
`tests/test_philosophy.py`.

## Design philosophy (read this first — weave it through your work)

This project is not a generic plant-placement tool; it is built on a coherent philosophy, and
work that ignores it tends to be technically fine but spiritually off. Before designing a
feature, skim where it sits in that philosophy. The sources of truth:

- [`docs/DESIGN_PHILOSOPHY.md`](docs/DESIGN_PHILOSOPHY.md) — the thirteen principles, each with a
  "Where this lives in the code" note and an honest **State** marker (*strong / partial / gap*).
- [`docs/homeowner/`](docs/homeowner/README.md) — **the plan to finish the app (V3.17)**: the
  homeowner's path made the strongest part, simple by default with advanced tools behind one
  switch, Edmonton as a region pack Calgary can copy, and what finishing means for a free app.
  Fifteen increments from V3.18 (part 11) and every owner decision with a recommendation (part
  12). **Before starting an increment, read its part and check its decisions are answered.**
- [`docs/BACKLOG.md`](docs/BACKLOG.md) — **everything not yet built, in one place**, with the
  owner's pending decisions in one table at its top. It lists only what is open (V3.77): a row
  that ships moves, as it stood, to [`docs/BACKLOG_ARCHIVE.md`](docs/BACKLOG_ARCHIVE.md), and a
  row partly shipped is cut to what is left.
- [`docs/ID_LEDGER.md`](docs/ID_LEDGER.md) — **every feature ID and the next free one.** IDs
  have collided four times: take the next free ID from it, never from memory, and move its
  pointer when you take one.
- [`docs/REFERENCES.md`](docs/REFERENCES.md) — the full bibliography.
- [`docs/archive/`](docs/archive/README.md) — the two old roadmaps (the reasoning per feature,
  F1–F171, and the release record to V2.x) and reviews of a moment that has passed. History,
  not instructions.
- **Before any 3D work**, read `.claude/skills/scene-3d/models.md`: the 3D preview's review
  (V3.43) and its increments, and every plant model read against its photographs, with what is
  still wrong.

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

**Keep the weave intact.** When you build something strongly aligned with a principle, add the
`Design principle P# — see docs/DESIGN_PHILOSOPHY.md` anchor at the top of the file, and keep the
doc's State markers honest. `tests/test_philosophy.py` guards
that the doc documents all thirteen themes and that every anchor names a real principle (1–13).

## Branch naming convention (READ FIRST)

**Release branches are named `V<major>.<minor>`** — for example `V1.31`,
`V1.32`, `V1.33`. Each release branch contains a single increment of work.

When starting a new piece of work:
- Inspect the existing branches (local + `origin/`) to find the highest
  numbered `V<major>.<minor>`.
- Create the next branch by **incrementing the minor version by 1**
  (e.g. if `V1.32` is the latest, start `V1.33`).
- Push the new branch to `origin` when work is committed.

**Do not** create branches with the FleetView-style codename pattern
(`claude/wizardly-goldberg-Ntd5l`, etc.), and do not push to such a
branch even if the harness suggests one as the default. If the system
default branch is a codename, override it and use the next `V*.*`.

**Releases up to V2.79 also have a TAG of the same name, and that is a trap
(V2.72; fixed for new releases in V2.80).** `V2.71` names both
`refs/heads/V2.71` and `refs/tags/V2.71`. If both are in a clone, git refuses to
guess: `git push -u origin V2.71` fails with *"src refspec V2.71 matches more
than one"*. Worse, **`git pull origin V2.71` does not refuse** — it silently
resolves the tag, rebases your branch onto it, and rewinds you to whatever
commit that tag points at. That happened during V2.80 and undid a pushed fix
without a single error message.

**New releases tag `release-V<major>.<minor>`** (both workflows'
`tag_name:`), which collides with nothing. `github_releases._TAG_RE` accepts
both spellings and **must keep accepting the old one**: ~102 remote tags use it
and each anchors a GitHub Release the in-app updater reads by `tag_name`.

The old tags are still out there, so a clone that has fetched them still has the
collision for those versions. Fix a clone once with:

```bash
git config remote.origin.tagOpt --no-tags   # or a bare fetch drags all 102 back
git tag -d $(git tag)                       # local refs only; remote untouched
```

and prefer `git switch <V>` (branches only) over `git checkout <V>`, and
`git push -u origin HEAD` over naming the branch.

**To get a release branch that is not in the clone yet** — the case that bites
first, because the obvious command is the broken one:

```bash
git fetch origin refs/heads/V2.78:refs/remotes/origin/V2.78
git switch V2.78
```

Both halves of that refspec are load-bearing. `refs/heads/` says *the branch,
not the tag*, and without it git may resolve the tag instead. The
`:refs/remotes/origin/...` half says where to put it, and without it even a
correctly resolved branch lands only in `FETCH_HEAD`, leaving `git switch`
nothing to find. Two failure messages, so the next person can match rather than
re-diagnose:

| message | what happened |
|---|---|
| `fatal: invalid reference: V2.78` | no local ref of that name at all; the fetch went to `FETCH_HEAD` only. Use the refspec above. |
| `fatal: a branch is expected, got tag 'V2.78'` | a local tag of that name exists. Run the `git tag -d` cleanup above. |
| `* tag V2.78 -> FETCH_HEAD` then `Successfully rebased` | **the silent one.** `git pull origin V2.78` took the tag, and your branch is now at the tag's commit — behind the branch, with pushed work missing and no error. Recover with the refspec fetch above plus `git switch -C V2.78 origin/V2.78`. |

**Cut the next branch from the server's tip of the last one (V3.61).** A session's copy of a V-branch can be behind the server: another session may have pushed to it since. V3.56 was cut from a V3.55 that stopped before V3.55's photograph fold, so five releases shipped without the photographs, and V3.55 had lost V3.54's last two commits the same way. Before cutting, fetch the last branch by the refspec below and check `git merge-base --is-ancestor origin/<last> HEAD`; if it says no, merge or cherry-pick what is missing first. A test failure that "was already there" on a new branch is worth that check.

**Never use `git pull` for a V-branch.** Always the two-line refspec fetch, then
`git switch`. The tag/branch collision means `pull` has no safe form here for
any release up to V2.79.

**Never delete the remote tags**: each anchors a GitHub Release, and
`github_releases.parse_release_version` reads `tag_name` off those releases to
drive the in-app updater.

**One branch, one version: V2.81 and V2.82 are the cautionary case.** Both were
committed on the `V2.80` branch, so each push re-ran the release workflows
against the existing `release-V2.80` release, whose tag still points at the
25 Aug commit (schema v78). The updater compares `(major, minor)` only, so an
install from 25 Aug believes it is current and never received v78 → v85.
Their plan files keep their numbers; **the next branch after them is V2.83**.
The hook below proposes newest-on-origin + 1, which reads V2.81 until V2.83 is
pushed, so check `docs/plans/` for a higher number before accepting it.

**This is now auto-enforced** by `.claude/hooks/branch_policy.py` (wired in
`.claude/settings.json`), so it no longer depends on remembering:
- On **SessionStart** the hook computes the next V-branch
  (`src/version_branch.py:next_version_branch` = newest `origin/V*.*` + 1 minor,
  or the current branch if it's already a V-branch) and, when the session starts
  on a `claude/*` codename / `main` / detached HEAD, **switches to it**
  (`git checkout -B <V>` from the current commit, no-clobber) and injects a
  directive into context. This **overrides** any harness-supplied "Git
  Development Branch Requirements" that names a codename branch.
- A **PreToolUse** guard **blocks** any `git push`/branch-create to a `claude/*`
  branch (deletes of codename branches are allowed — that's cleanup). Both hooks
  fail open so a hook bug can never block real work.
- **Fetch the `V*` branches before trusting the hook's proposed branch**: it counts
  only refs the clone has, and proposed V3.50 when V3.50 and V3.51 were on the server.

The "Check for Updates" button in the app
(`src/controllers/update_flow.py:_on_check_for_updates`) relies on this
convention to detect new versions on the server. Breaking the convention
silently breaks that feature. (V2.25: source checkouts update in-app with
one click — a stash-aware `git checkout -B <V> origin/<V>` + restart
prompt; the destructive `reset --hard` path deleted in V2.22 stays dead
and is pinned out by `tests/test_architecture_guard.py`. Frozen builds
update via GitHub Releases.)

## Schema versioning

The SQLite schema version is at `src/db/plants.py:_SCHEMA_VERSION`. The
current value is the one shipped with the latest `V*.*` branch.

**Always bump `_SCHEMA_VERSION` when you change `src/db/schema.sql` or
when the seeded data (`data/plants_master.json`, `data/garden_plants.json`,
`data/fauna_master.json`, `data/plant_fauna_master.json`) changes
meaningfully.** A bump triggers a one-time reseed on the user's next
launch — without it, existing installs will not pick up new tables or
new rows.

The reseed path (`src/db/plants.py:init_db` → "needs_reseed" block)
wipes `plants`, `planting_calendar`, `companion_friends`,
`companion_enemies`, `uses`, `plant_uses`, `fauna`, `plant_fauna` (and
the attribute/nursery/cache tables) and re-seeds them from the shipped
JSON. **Add any new dependent tables to that wipe list** or they will
accumulate stale rows across reseeds. **Never wipe a table holding
user-authored rows**: `polycultures` / `polyculture_members` and `plant_photos` are wiped
only where `origin='seed'` (schema v46 / v55) so builder-authored communities
survive upgrades — user member `plant_id`s are re-pointed by name after
the plants wipe (`_remap_user_polyculture_plants`), because plant ids
are NOT stable across reseeds.

## Save the plan (READ THIS BEFORE STARTING WORK)

**Every increment leaves a plan behind**, in `docs/plans/`, named
`V<major>.<minor>-<short-slug>.md` — version first, matching the branch
convention above, so plans sort in release order and pair with the branch that
carried them out. Write it before the work, amend it as investigation changes
your mind, and commit it alongside the code.

A plan records the *reasoning*: what was measured, what was decided and why,
what was deliberately left alone, and what could not be verified. The commit log
already says what changed. See [`docs/plans/README.md`](docs/plans/README.md)
for the house style and the index of past plans — and **add a row to that index
table** when you add a plan.

## Hand back a test plan (DO THIS AT THE END OF EVERY INCREMENT)

A green test suite tells the *author* the code works. It tells the **user**
nothing, because they cannot see it, and "I added a relationship web" is not
something a person can go and check. Every increment therefore ends with a
short **How to test this** section in the final reply — not in a doc, in the
reply, where it will actually be read.

For each user-visible thing that was added or changed, give:

1. **Where it is.** The literal click path from a cold start.
   *"Open the app → right panel → Analysis tab → Relationships sub-tab →
   tick 'Relationship web'."* Not "in the analysis panel".
2. **What you need first.** The preconditions, stated plainly — a design with
   plants placed, a boundary drawn, a site pin, an internet connection. Most
   "it doesn't work" reports are an unmet precondition.
3. **What you should see** when it works, concretely enough to disagree with.
   *"A ring of animal chips appears outside the planting, with lines running
   to the plants that support them."*
4. **What tells you it is broken.** The failure mode that is easy to mistake
   for "working but empty" — an empty list, a stale list, a silent skip.
5. **The fastest way to check it without the GUI**, when one exists — a
   `python3 -c` one-liner against `src/permadesign_api.py`, a script in
   `scripts/`, a single test module. Give the command, ready to paste.

Also say plainly **what you could not test yourself** and why (no display, no
network, needs a real desktop, needs data nobody has yet). An untested claim
labelled as tested is worse than an admitted gap.

Keep it to the things a person can actually see. Internal refactors, schema
bumps and guard tests do not need a click path — say in one line what would
have broken if it went wrong, and move on.

## Explain every command you hand over (ADOPTED V2.61)

**The owner of this repo is learning the tooling by using it.** So a command
is never handed over bare. Whenever you give a shell command to run — git,
a fetch script, a one-liner probe — say **what it does, why that one, and what
its output will mean** before they run it, in a sentence or two each.

This is not padding. It has already paid for itself three times in one week:

- `--observations` typed as `-- observations` silently ran a *different mode*
  for two hours and produced an identical uncited file, because nobody had
  explained that the space made it two arguments.
- `git pull` alone could not fetch a new release branch, which is not obvious
  and cost a round trip to discover.
- A `git diff --stat` reading `24 insertions, 1 deletion` was unreadable
  without knowing the tracked file was a single `[]` line — and that one fact
  turned "some noise in a data file" into "those are photos you imported,
  keep them".

What to cover, briefly:

1. **What it does**, in plain words — not the man page, the intent.
2. **Why this command and not the obvious one.** `git pull --rebase` rather
   than `git pull` is a choice with a reason; say the reason.
3. **How to read the output.** What the numbers mean, and which one is the
   number that matters.
4. **What failure looks like**, when a wrong-but-plausible outcome exists —
   the run that appears to work and did not.
5. **Anything destructive, flagged before the command**, never after.
   `git restore` discards work with no undo; `--force` and `reset --hard`
   likewise. If a safe alternative exists (`git stash` over `git restore`),
   lead with it and explain the difference.

Prefer explaining a real command they are about to run over teaching git in
the abstract. The concrete case is what sticks.

## Running tests

```bash
python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25
```

Each module runs in its own process, several at a time (`-j`); a module that crashes is
reported with the test it was in and the end of its output, and the others' results stand.
**Read the `RESULT:` line**, not the exit code. **Every run writes `test-results.txt`** (UTF-8,
gitignored, headed with the branch and commit; `--report FILE`): the file to ask the owner for,
never a redirected console, which on Windows is in the code page.

- **The slow tier.** A test or class that takes 10 s or more is marked `@slow("why")`
  (`tests/_support.py`) and skips unless `--all` or `RUN_SLOW=1`: the website builds, the
  point-cache re-derivations, the 3D render probes. Their skips are counted apart, so
  `--max-skips` still catches a missing dependency. Mark a new slow test rather than let the
  everyday run absorb it.
- **CI runs `--all`** (`.github/workflows/tests.yml`, on every push to a `V*.*` branch and on
  pull requests, with the whole Qt stack, then `validate-data`).
- **The suite is offline.** `tests/__init__.py` raises `URLError` for anything past the machine
  (`file://` and localhost still work; `SITEANDPATTERN_ALLOW_NETWORK=1` lifts it, and nothing
  needs it). A failure it causes must cost nothing: retry only through `http_utils.get_json`,
  which says why a request failed, and never on `unreachable`.
- **Each test process gets its own data folder, settings and, on Windows, fonts**, and
  QtWebEngine runs with `--disable-gpu` (and `--no-sandbox` as root on Linux): all in
  `tests/__init__.py`, held by `tests/test_suite_setup.py`. A test that starts Python or Chromium
  with an environment of its own does not inherit them. Each module still redirects the plant
  database to a temp folder, so no test touches a person's own.
- **A skipped test proves nothing: check the skip count.** Without PyQt6 and the Qt runtime libs
  about 156 widget tests skip silently, without `PyQt6-WebEngine` every test that builds the
  window, without `rasterio` and `pyproj` 42 more. How to install each, and what to do when no
  WebEngine wheel matches the installed PyQt6, is in `.claude/skills/testing/environment.md`.
- `python -m unittest discover -s tests -t .` also works (one process, no slow tier). **The
  `-t .` is load-bearing**: without it `tests/__init__.py`, and so the offline guard, is never
  imported. Write new tests as `TestCase`s: a module of bare `test_*` functions runs only through
  a `load_tests` hook (`tests/_function_tests.py`).
- **`tests/test_undo_redo.py` crashes in a container** (Chromium tearing a view down with no GPU
  or dbus), so it is left out here and in CI, and run on a real desktop (the owner's: 37 OK,
  V3.90).
- **When a run dies with no summary**, or exits 139 after printing one, read the table in
  `.claude/skills/testing/environment.md` before suspecting the code under test: four distinct
  aborts have each printed in a later module than the one at fault.

## Where things are

- `main.py` → `src/app.py` (`MainWindow`). Behaviour lives in `src/controllers/` and in modules
  wired from `app.py` (the shim pattern, held by `tests/test_architecture_guard.py`).
- **The subsystem map** is the `codebase-map` skill (`.claude/skills/codebase-map/SKILL.md`, every
  module listed in its `reference.md`). **The notes on each module**, what it is for and the
  rules it carries, are `.claude/skills/codebase-map/modules.md`: find the module's row before
  changing it.
- The other skills (`.claude/skills/README.md` routes to them) are the playbooks for each kind of
  work: a schema change, the map, the 3D preview, a release. Pull the one the task needs.

Which modules to look up, by area:

| Area | Where |
|---|---|
| Placed plants and undo | `src/project_store.py` (the one write path), `src/controllers/persistence.py` |
| The map | `src/map_widget.py`, `html/map.html` and `html/map/*.js` (classic scripts sharing globals; load order matters), `src/controllers/map_events.py` |
| Things in a yard | `src/yard_kinds.py` (every kind, one table), `src/yard_palette.py`, `src/yard_upgrade.py` |
| The catalogue and its database | `src/db/schema.sql`, `src/db/plants.py`, `data/*.json`, `src/data_quality.py` |
| A place's own data | `src/region.py` and `data/regions/<key>/`, `src/native_here.py`, `src/local_stock.py`, `src/region_climate.py`, `src/design_native.py` |
| Plan My Yard | `src/llm_design.py` (`generate_design_offline`), `src/bed_composition.py`, `src/sight_lines.py`, `src/plan_layers.py`, `src/plan_cover.py`, `src/open_ground.py`, `src/exclusion.py`, `src/placement_score.py`, `src/design_critic.py` |
| Water | `src/runoff.py`, `src/runoff_ground.py`, `src/hydrology.py`, `src/rain_garden_planting.py`, `src/pond_planting.py`, `src/water_budget.py` |
| Sun, shade, terrain, wind, soil | `src/shade.py`, `src/terrain.py`, `src/site_heights.py`, `src/wind.py`, `src/soil_grid.py`, `src/property_data.py` |
| How the yard is doing | `src/yard_overview.py` and `src/yard_overview_*.py`, `src/through_the_year.py`, `src/what_it_feeds.py`, `src/habitat_score.py`, `src/maintenance_calendar.py` |
| Plant pages and the picker | `src/species_page.py`, `src/plant_page_sections.py`, `src/plant_picker.py`, `src/plant_filters.py`, `src/filter_area.py`, `src/plant_priority.py` |
| Records, ranges, nativity | `src/site_fit.py`, `src/fauna_fit.py`, `src/ecoregion_ranges.py`, `src/occurrence_points.py`, `src/nativity.py`, `src/confidence.py` |
| The 3D preview | `src/scene_contract.py` (`build_scene`), the other `src/scene_*.py`, `src/scene3d_window.py`, `html/scene3d/` (its chunks listed in `html/scene3d/chunks.js`), the `src/*_habit.py` bodies |
| The PDF and printouts | `src/pdf_export.py`, `src/planting_plan_export.py`, `src/planting_map.py`, `src/height_map.py` |
| The side panel | `src/side_panel_layout.py`, `src/advanced_tools.py` (the one switch), `src/vocabulary.py` (the words) |
| The website | `src/static_site.py` and `src/static_site_*.py`, `src/site_facets.py`, `html/site/` (`python -m src.cli build-site <dir>`) |
| Scripting | `src/permadesign_api.py`, `src/cli.py`, `src/mcp_server.py` (a frozen contract) |
| Updates and releases | `src/github_releases.py`, `src/controllers/update_flow.py`, `src/app_version.py`, `.github/workflows/`, `scripts/packaging/` |
| Outside services | `src/services.py` (credit every one there), `src/http_utils.py` |

## Rules that cross modules

Each has bitten once and most are held by a test. The module named owns the rule; its row in
`modules.md` says why.

- **Placed plants are written only through `src/project_store.py`**
  (`tests/test_project_store.py` greps the tree for anything else).
- **What is true of one place lives in its region pack.** Never type a place's name, a pack's
  coordinates or a literal `native_near` into a module (`tests/test_region_guard.py` is a
  ratchet). What "native" means for a design is `design_native.rule`: never read
  `native_to_alberta` for a design.
- **Ask `yard_kinds`, never a list of your own,** what a drawn or placed thing is, and never
  decide what an area is from its `shape_type` (`kind_of`, `look_of`).
- **One number, one source.** A figure the Overview, a page and the PDF all show comes from one
  function: count animals through `what_it_feeds.food_counts(…, lat=, lng=)` or `counted`, score
  through `habitat_score.score_for_project`, read shade casters through
  `shade.casters_from_project`, water through `runoff.ground`, and hours from the ground
  (`maintenance_calendar.ground_of`), never per plant.
- **Unknown is not absent (P9).** A plant or animal with no record near a yard ranks level with
  one recorded elsewhere and is never filtered out (`site_fit`, `fauna_fit`); a blank field is
  not an estimate (`src/confidence.py`); nothing recorded draws nothing.
- **The free-text notes reach no page, card or website (P12).**
- **Nothing `build_scene` calls may reach the network**: it runs on the main thread on every
  slider tick (`wind_scene` reads the cache and never fetches).
- **In 3D, read `standing_plants(scene)`, never `scene["plants"]`,** for what is in the yard this
  year. Anything lying on the ground asks `terrainHeightAt` or `onGround`; never place a camera
  from `bounds`; the season never changes a plant's `height_m` (read `up` beside it).
- **A plant's `flower_form` is the pollinator logic's**: never change it to make a flower draw.
  A flower layer never steps through anchors by a fixed stride (`tests/test_bloom_anchors.py`).
- **A widget over the map is the map's sibling, never a child of the web view** (a child is
  invisible to screen readers). A new map layer that takes clicks must stop them or be
  interactive, or its clicks read as the boundary's.
- **Address a side-panel page by its widget, never by its index** (`keyboard_help.show_panel`).
  A surface the advanced tools hide goes in `advanced_tools`' registry, never in a flow.
- **Bind a key once**: Qt fires neither of two bindings. No text under 12 px, 4.5:1 contrast for
  text, 24 px for every control (`src/target_size.py`; read off the real window by
  `tests/test_app_smoke.py`).
- **The app plans with `generate_design_offline`** and says nothing about AI
  (`tests/test_no_ai_in_app.py`).
- **Write the app's name as `branding.APP_NAME`**, and credit every outside service in
  `src/services.py`, which also owns the one User-Agent.
- **Never end a push on a commit that changes `.github/workflows/`**: the release is tagged on
  the push's last commit, and GitHub refuses that tag to a workflow's own token.

## Architectural conventions worth knowing

- **Database path:** `~/.local/share/Site & Pattern/permadesign.db` (Linux),
  `%APPDATA%/Site & Pattern/` (Windows), `~/Library/Application Support/Site & Pattern/` (macOS).
  Never put the DB inside the source tree — `tests/test_polycultures.py`
  has an assertion that enforces this.
  - **The data folder was `PermaDesign` before the V1.69 rebrand** and is renamed
    to `Site & Pattern` once, in place, on first launch — `src/user_paths.py` is the
    single source of truth (`user_data_dir` / `data_dir_path` / `migrate_legacy_into`);
    all stores (`plants`, `building_store`, `terrain_store`, `soil_grid`, `image_cache`)
    go through it. The DB *filename* stays `permadesign.db` (internal). The display
    name lives in `src/branding.py` (`APP_NAME`); the QSettings org/app name, the repo,
    and the frozen `permadesign_api`/MCP symbols deliberately keep the legacy name.
  - **The V3.68 rename to Prairie Crocus left the folder as `Site & Pattern`** (it
    holds every design; a half-failed move would show an empty start screen), and
    the Windows program `SiteAndPattern.exe`, the installer's registry keys, the
    autosave file, the review pages' storage keys and `SITEANDPATTERN_ALLOW_NETWORK`.
    Renamed: every string a person reads, the download files
    (`PrairieCrocus-V*-Setup.exe`, `PrairieCrocus-V*.dmg`; the updater picks an asset
    by extension, so this is safe), the Mac bundle (`Prairie Crocus.app`), the
    shortcuts and the User-Agent. **Write the name as `branding.APP_NAME`**, not as
    a literal, in any new user-facing string.
- **FK constraints are ON at runtime** (`plants.py:get_connection`) but
  disabled temporarily during the bulk reseed (Python 3.14 enforces FKs
  at statement time rather than transaction-commit time).
- **`permaculture_uses` is junction-backed (schema v37, V2.2):** the
  denormalized comma-blob column was dropped from `plants`; the
  `plant_uses` junction (seeded from the JSON `permaculture_uses` field)
  is the single source of truth. Read-side consumers still see a
  `permaculture_uses` comma-string, but it is *synthesized on read* from
  the junction in `get_plant` / `get_all_plants` / `search_plants` /
  `get_companions` (via `_attach_permaculture_uses`). The keyword filter
  in `search_plants` matches use tags through an EXISTS-on-`plant_uses`
  subquery. The JSON seed field stays — it feeds both the junction and
  `data_quality` validation.
- **The map only stores `(lat, lon)`.** Distance/area math goes through
  `src/projection.py` — default backend is the legacy cosLat metric
  (~1% error at <2 km — centimetres at yard scale, the app's real domain).
  A parallel UTM backend existed until V2.22 but no code path ever enabled
  it; it was deleted. A future accurate backend belongs behind the same
  `Projector` interface.
- **Placed-plant state has ONE write path:** `src/project_store.py`
  (V1.62). The project dict's plant features and the `_placed_plants`
  index are kept in sync by the store; `tests/test_project_store.py`
  fails the build on any new direct mutation in `src/`.
- **Taxon names (V2.80–V2.82).** **The common name is the foreign key here and
  the scientific name is not**: edges in `plant_fauna_master.json` join on it and
  public URLs are slugged from it. Change one only with
  `scripts/rename_common_name.py`; rename a binomial with `scripts/rename_taxon.py`;
  merge two rows with `scripts/remove_taxon.py --merge-into`. Compare names with
  `src/taxon_names.binomial()`, never by eye: V2.80 read four renames off the
  wrong end of an authority string. Every row's `native_provinces` is read from
  VASCAN (`native_provinces_source = 'flora'`), and the 18 recombinations the site
  has not adopted (*Galium* → *Trichogalium* and the like) keep their familiar names on the owner's
  V3.77 answer, with the newer name shown under it on the plant page and the website since V3.79
  (`src/newer_names.py`, 16 of them; two suspect matches held back), allowlisted in
  `data_quality.KNOWN_NOMENCLATURE`, which fails the gate on any
  new synonym. Before touching the range maps, the site build or nativity, read
  the **Handing this over** section of
  [`V2.79-the-range-stops-being-ecoregions.md`](docs/plans/V2.79-the-range-stops-being-ecoregions.md):
  the decisions listed there are the author's and are not to be reopened.

## When making schema/data changes

1. Edit `src/db/schema.sql`.
2. Bump `_SCHEMA_VERSION` in `src/db/plants.py`.
3. If you added a dependent table, also add a `DELETE FROM <table>` to
   the reseed block in `init_db`.
4. Update or add a seeding helper following the
   `_seed_uses_lookup` / `_seed_fauna` pattern.
5. Add tests under `tests/` using the temp-DB pattern from
   `test_polycultures.py` / `test_uses_junction.py`.
6. Run `python -m unittest discover -s tests -t .`.

## Do not

- Push to `claude/*-Ntd5l` style branches. Use `V*.*` instead.
- Skip the schema version bump when changing schema or seed data.
- Hand-edit user data files outside of the seed JSON (they get
  overwritten on reseed anyway).
- Use `git commit --no-verify` or `--no-gpg-sign` on real commits
  unless explicitly asked.
