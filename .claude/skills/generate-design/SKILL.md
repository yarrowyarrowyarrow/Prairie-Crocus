---
name: generate-design
description: Use when touching the Generate Design pipeline — src/llm_design.py, src/design_critic.py, src/placement_score.py, src/habitat_score.py, src/design_goals.py, src/layout.py, src/zoning.py, src/exclusion.py, the generation controller/dialog/worker, or the offline generator. Covers the rank→place→repair pipeline, scored-cell placement and layer ordering, the plan's pieces (drifts, communities, mixes), the Habitat Value Score weights and its headline-stability rule, adding a design goal, and how to test the engine directly.
---

# Plan My Yard — the rule-based planner and its placement engine

## Purpose / when to use

*Plan my yard* (the code still says "Generate Design") is the app's
flagship and most complex subsystem. One click turns the yard, its goals
and its animals into a placed, scored, repaired starting design. Use this
skill when you: change what the generator selects or where it places;
add a design goal; touch the critic/repair loop; change the Habitat
Value Score or placement scoring; or debug "the generator placed
something weird".

## One planner, by rule

`generate_design_offline` in `src/llm_design.py` is the only planner: the
app's *Plan my yard*, `python -m src.cli generate` and the MCP
`generate_design` tool all call it. It ranks the catalogue against the yard
(`_rank_offline_plants`, `plan_layers`), picks communities and a meadow mix
(`_select_offline_communities`, `_offline_community_plan`,
`_offline_plant_mix`), trims to budget (`_trim_spec_to_budget`) and hands the
pieces to the placement engine. No model and no randomness; the ground's
heights are read over the network when they can be (cached), and the plan
is made without them when they cannot.

**The language-model planner was retired in V3.92**
(`docs/plans/V3.92-the-ai-planner-retired.md`): `generate_design(prompt, …)`
sent a brief to a local Ollama-style server, parsed the JSON plant list it
sent back, and laid it out with the same engine. The app never used it
(V3.22, RM-3); the CLI and MCP did, and now plan by rule like the app. The
module keeps its old name. Do not bring a model back into the pipeline
without the owner: `tests/test_no_ai_in_app.py` holds that no string in
`src/` names it.

## Pipeline in one page

```
GUI: src/generate_design_dialog.py  (goal checkboxes, budget, wildlife
  │                                  picker, density, match-site)
  ▼
src/controllers/generation.py  GenerationController.open_dialog
  │   persists goals → site_config["priorities"], hands over existing features (F5)
  ▼
src/generate_worker.py  GenerateWorker on a QThread
  ▼
src/llm_design.py  generate_design_offline(…)
  │ 1. zone context up front: elevation grid + wet/dry zones (src/zoning.py),
  │    keep-out areas + fill regions (src/exclusion.py), scored cell map
  │    (src/placement_score.py build_cell_env_map)
  │ 2. rank the site's plants, pick the kinds by layer, communities and a
  │    meadow mix; budget trim BEFORE placement (_trim_spec_to_budget)
  │ 3. split_water: water plants and pond communities wait for a drawn pond
  │ 4. _place_within_boundary: layer-ordered (_LAYER_ORDER: trees first,
  │    groundcover last), ScoredPositioner picks best-scoring free cells,
  │    dripline bonus pulls understory to new canopy, keep-out + fill-region
  │    clipping, per-plant catalogue spacing, layout patterns (src/layout.py)
  │ 5. seat_water into the person's pond; rain gardens; a back yard's
  │    brush pile and bee hotel (_seat_structures)
  │ 6. deterministic apply_repairs (≤3: keystone/host/bloom-gap fills) on
  │    open ground, goal + fauna top-ups, fill to cover, street band,
  │    notes → generation_warnings
  ▼
Project (facade dict)  →  GenerationController._render  (@undoable, ONE
placement_group_id, pattern_kind="generated", through src/project_store.py)
```

Headless callers: `python -m src.cli generate` and the MCP
`generate_design` tool call the same function (see `agent-api`).

## Placement engine facts (the deterministic half)

- The anchor pool is `grid_cells_in_boundary` at `_SPACING_M` = 6 m
  (row-major from the NW corner — see the spread rule below for why that
  ordering must never drive selection). Anchors inside keep-out circles
  (existing trees/buildings/water, `src/exclusion.py:keepout_circles`)
  are removed; when the user drew restoration/lawn-conversion fill
  zones, the pool is restricted to them (`fill_regions`) — guarded so an
  empty restriction falls back to the whole boundary rather than
  starving placement.
- **Anchors spread by farthest-point sampling (V2.20).** Each anchor
  after the first prefers the free cell farthest from everything
  already placed. In `ScoredPositioner.take_best` this is a 20% score
  term saturating at a quarter of the pool diagonal (`_spread_score`);
  the FIRST anchor stays with ecology + composition (a tall tree still
  goes to the north edge — `tests/test_aesthetics.py` pins it) with
  only an epsilon centrality tie-break so flat sites start from the
  middle. In the no-terrain `_Positioner`, farthest-point *is* the
  selection (`_pop_spread`, centre-first). Before this, cells were
  consumed in row-major order and every design crammed along the
  boundary's north edge (see `legacy-lessons`).
- **A species repeats as modest drifts, not one blob.**
  `_split_into_drifts` caps members per group (`_DRIFT_MAX`: tree 3,
  shrub 6, default 9) so a qty-18 wildflower becomes two-plus drifts
  that the spread term pushes apart and the rhythm aesthetic rewards —
  the Rainer/West "masses repeated in rhythm" pattern. Each group gets
  a distinct layout seed so repeated drifts aren't identical stamps.
- Plants place in **ecological layer order** — `_LAYER_ORDER` maps
  plant_type tree→0 … groundcover→6 — so canopy anchors first and a
  **dripline bonus** attracts understory into the zone around freshly
  placed trees. Stable sort keeps the ranked order within a layer.
- `ScoredPositioner.take_best` scores every free cell **65% ecological
  fit** (`src/placement_score.py:score_cell_for_plant` over the
  pre-computed `cell_env_map` — shade, moisture, slope, edge), **15%
  composition** (`aesthetic_score` — tall-north gradient, bed cohesion,
  rhythm), **20% spread**. Ecology stays dominant by construction: a
  wet-obligate still beats the pull to unused dry ground. **No DB or
  network calls at score time** — everything environmental is
  pre-computed once per design pass; keep it that way, it's the perf
  contract. When terrain data is absent the zone-routing `_Positioner`
  (wet/dry/shaded buckets from `src/zoning.py`) is the fallback.
- Density: `_DENSITY_FRACTION` = sparse 0.30 / balanced 0.60 / full 0.90
  of the boundary's plantable capacity, with an absolute cap
  `_MAX_GENERATED_PLANTS = 300` — a generated design is a workable seed
  the user refines, not thousands of markers that stall the map. The
  expansion is **habit-weighted** (herbaceous 4 : shrub 2 : tree 1) so
  density fills the lot with the matrix/drift ground layer, not equal
  numbers of every habit.
- The offline selector ranks candidates before capping
  (`_rank_offline_plants`): keystone/host/pollinator/bird-food value
  first, round-robin across habit buckets for vertical layers, and
  moisture-extreme specialists (aquatic / high-water) demoted to a
  second tier — without site moisture data the design must not gamble
  on a bog (P9). Pre-V2.20 it took the first N alphabetical rows, which
  led generic yards with "B…" wetland plants.
- Layout patterns (`src/layout.py`): row/grid/circle/scatter/drift.
  `scatter_positions` and `drift_positions` use `random.Random(seed)` —
  **deterministic for a given seed**. Never introduce unseeded
  randomness anywhere in placement; "the same answers give the same
  plan" is what *Try another* (`variant`) and the tests rely on
  (`tests/test_llm_design.py:TestPlacementSpread` pins spread, drift
  splitting, and determinism).
- Per-plant spacing comes from the catalogue (`_plant_spacing_m`),
  falling back to 6 m. Community placement checks `community_fits`
  before anchoring.
- **The plan's pieces drive every manual placement mode (V2.23).** A
  community group's `count` repeats a community and its `layout` arranges
  the repeats (row/grid/circle/scatter); `community_mixes` places N pockets,
  each pocket one community chosen by `weight` via the SAME
  `assign_species("even_split")` the Communities-tab mix handler uses —
  a 2:1 mix over six pockets is exactly 4 + 2, deterministically.
  `plant_mixes` interleaves 2–4 species through one stand (weights →
  even-split rotation, spacing = `resolve_spacing(members, "max")`,
  default layout drift). Budget maths expands counts and
  expected pocket splits, and drops whole plant mixes (never trims
  inside one — that would skew its ratios). Facade-placed community
  members carry the instance's `polyculture_center_*` anchor (V2.23),
  so generated communities select/delete as units exactly like
  GUI-placed ones. Tests: `tests/test_generation_mixes.py`.

## The critic (P8/P9 made executable)

`src/design_critic.py`:

1. `evaluate_design` scores the placed project with the **same** Habitat
   Value Score the Analysis panel shows — one metric, no private critic
   scale.
2. `apply_repairs` is the deterministic mend: missing keystone → add one,
   missing host plant → add one, bloom-gap months → add natives flowering
   then — capped at `_MAX_REPAIRS = 3` because the critic mends gaps, it
   doesn't take over the design. Each addition goes on open ground
   (`src/open_ground.py`) and says why on its plant page (`why_here`).

(Until V3.92 a `critique_lines` step turned the score into issue lines for
the language-model planner's revision round; it went with that planner.)

Everything the planner did to the user's request is reported in
`properties.generation_warnings` (budget trims, goal/fauna top-ups,
unbacked goals, water plants left out for want of a pond). The GUI shows
them in a "Design notes" dialog, sorted by `src/plan_notes.py`. **This is
the P9 honesty channel — when your change alters or drops something the
user asked for, append a warning; never adjust silently.**

## Habitat Value Score (`src/habitat_score.py`)

The 0–100 headline is the sum of seven components (max points):

| Component | Max | Full marks at |
|---|---|---|
| % native species | 20 | 100% native |
| Keystone species | 15 | 5 distinct |
| Larval-host species | 10 | see code |
| Bird-food species | 10 | see code |
| Vertical layers | 15 | canonical layers present |
| Habitat structures | 10 | distinct structure types |
| Bloom continuity | 20 | no growing-season gap months |

**The stability rule:** fields like `n_lepidoptera_supported`,
`fauna_by_taxon`, and `food_web` are reported alongside but deliberately
**NOT summed into the headline**, so existing designs' scores stay
stable as the fauna dataset grows. If you add a metric, default to
informational/un-summed; changing the headline weighting is a
philosophy-level decision (P6) — flag it, update
`tests/test_habitat_score.py` deliberately, and expect every generated
design and the critic's adoption threshold to feel it. Species count
once toward diversity regardless of duplicates; `habitat_nudges`
(tested in `tests/test_habitat_nudges.py`) turns headroom into the
On-This-Design tips.

## Adding a design goal

Goals live in `GOALS` in `src/design_goals.py` — a `Goal` dataclass:
`key` (stable id, stored in `site_config["priorities"]`, a CLI choice),
`label` (checkbox text), `filters` (hard `query_plants` filters),
`community_hints` (substring match against seeded community names for the
planner's community pick), `backed` (False = no data backs it yet: the
dialog does not offer it, and `unbacked_goals` → a generation warning
when the CLI or MCP asks for it), `caveat` (shown when the goal is honoured by a denylist — e.g.
pet-safe excludes *known*-toxic plants, which is not a safety
guarantee; see `seed-data` on why empty ≠ "none").

The dialog, CLI (`--goal` choices) and offline selector all read the
registry — adding a `Goal` is one edit. List order = checkbox order.
Add coverage in `tests/test_design_goals.py`. A goal whose filter has no
data backing yet should ship `backed=False` (the honest state) rather than
a filter that silently matches nothing —
`docs/DATA_GAPS.md` tracks what data each unbacked goal awaits.

## Pitfalls & gotchas (real ones)

- **The GUI render path is sacrosanct**: `GenerationController._render`
  places through `store_for(main).add_plant(...)` under **one**
  `placement_group_id` with `pattern_kind="generated"`, wrapped in
  `@undoable("generate design")` — the whole design is one undo step and
  deletes as a unit. Bypassing the store trips
  `tests/test_project_store.py` (see `placed-plants`).
- **Determinism is load-bearing.** *Try another* is a different
  `variant`, the same every time it is asked for; the tests compare
  placements coordinate for coordinate.
- **Budget trims before placement**, not after — there is deliberately
  no "remove placed plant" API in the generator. A community that alone
  blows the budget is dropped only when individual plants remain to
  carry the design.
- **Everything degrades**: zone context, critic evaluation, fauna
  are all wrapped in broad try/excepts that fall back to
  simpler behaviour. A bug here often *looks* like "planner works but
  placement is dumber than expected" — check stderr, not just output.
- **`quantity` is real data**: a generated placement can represent
  several plants (`quantity` on the feature). Count totals via
  quantities, not feature count, when reporting.
- The `generate` CLI honours `--goal` (repeat), `--density`, `--budget`,
  `--fauna`, `--variant`, `--setting`, `--street-side`, `--lat/--lng`, and
  still accepts (hidden, unread) the brief, `--no-llm`, `--endpoint` and
  `--model` of V3.91; MCP has a `generate_design` tool whose `prompt`,
  `endpoint` and `model` are likewise accepted and unread. Their surfaces
  are frozen by the contract test — see `agent-api` before renaming
  anything.
- **P12 applies to the plan's words.** Goal labels, caveats and the
  design notes are recommendation surfaces — do not add framing that
  operationalizes Indigenous knowledge (see `philosophy-check`).

## Key files

| Path | What |
|---|---|
| `src/llm_design.py` | The planner: ranking, the plan's pieces, positioners, placement, water, top-ups (~3,500 lines since V3.92, still the app's largest module; the name is from the AI planner it held until then). |
| `src/design_critic.py` | evaluate → deterministic repairs. |
| `src/placement_score.py` | Per-cell env map + plant-fit scoring + aesthetic terms + companion-proximity checks. |
| `src/habitat_score.py` | The 0–100 Habitat Value Score + nudges (shared GUI/critic/API). |
| `src/design_goals.py` | The `Goal` registry (single source for dialog/CLI/offline). |
| `src/layout.py` / `src/zoning.py` / `src/exclusion.py` | Patterns; wet/dry/shaded micro-zones; keep-out + fill regions. |
| `src/sourcing.py` | Price estimates + `trim_to_budget`. |
| `src/controllers/generation.py` + `src/generate_worker.py` + `src/generate_design_dialog.py` | Qt orchestration (dialog → thread → render). |
| `src/design_api.py` | `DesignGenerator` — the programmatic builder the facade wraps. |
| `src/pattern_language.py`, `src/succession.py`, `src/planting_spacing.py`, `src/lawn_zones.py`, `src/conversion_plan.py`, `src/polyculture.py` | Sibling Qt-free cores the generator draws on. |
| `tests/test_llm_design.py` | The planner end to end, and the engine driven directly (`TestPlacementSpread`). |

## Testing your change

Two patterns, both with a temp-DB redirect (copy the
`tests/test_llm_design.py` header):

- **The whole plan:** call `generate_design_offline(site_config=…,
  boundary=…)` and assert an invariant (inside the boundary, every plant
  says why, a water plant only in a pond). Check the result is not
  vacuous: a count, a named kind.
- **Exactly these plants:** to place a list you choose, drive the engine
  the way the planner does — `_apply_density` (optional), then
  `_place_within_boundary(project, items, groups, boundary, center, …)`,
  then whichever later step you are testing (`seat_water`,
  `apply_repairs` on `_open_ground(...).spot_for`,
  `_note_vines_without_support`). `tests/test_vine_seating.py`,
  `tests/test_pond_planting.py` and `tests/test_generation_mixes.py` do
  this.

For critic tests, inject synthetic `query_plants` / `position_for`
callables (`tests/test_design_critic.py`). Placement/scoring have their
own suites.

## Validation

```bash
# The generation test spine:
python3 -m unittest tests.test_llm_design tests.test_design_critic \
  tests.test_design_placement tests.test_placement_score \
  tests.test_habitat_score tests.test_habitat_nudges \
  tests.test_design_goals tests.test_exclusion tests.test_layout \
  tests.test_generate_dialog tests.test_agent_generation_loop -v

# Observe a real generated design headlessly (offline path, temp output):
python3 -m src.cli generate --goal native_only --goal pollinator \
  --lat 53.5461 --lng -113.4938 --out /tmp/gen_check.perma.geojson

python3 -m unittest discover -s tests -t .   # full suite before pushing
```

The Qt dialog/controller layer only gets offscreen smoke coverage — for
anything user-visible in the dialog or render path, see `verify`.
