# Prairie Crocus — the backlog's archive

**What has left [`BACKLOG.md`](BACKLOG.md).** Every row that shipped, closed or was absorbed
into another, moved here **as it stood**, so the backlog itself lists only what is not yet
built. Split out in V3.77, on the owner's word that the backlog had become cumbersome: until
then shipped rows stayed in their tables, struck through, beside the open ones, and the file
carried the running totals of every release from V2.52 to V3.45 in one paragraph.

The reasoning behind each row is where it always was: [`ROADMAP_NEXT.md`](archive/ROADMAP_NEXT.md)'s
ID ledger for F63 and up, [`PHILOSOPHY_ROADMAP.md`](archive/PHILOSOPHY_ROADMAP.md) for F1–F62, and the
release plans under [`plans/`](plans/). **A row comes here when it ships**: add it under
*Shipped, by the group it was filed in*, with its version.

---

## Closed in the V3.77 rewrite

*Listed as open in the backlog, but finished, or one thing listed twice. Checked against the
ID ledger and the code on 27 November 2026.*

| Row | Why it closed |
|---|---|
| **F89** (group F) | What was left, the pollinator list typing cannot search, is the short picker of the region's pollinators in **F282** (V3.69): one row for one thing. |
| **F115** (group I) | Absorbed by **F268**: the shrubs are drawn from their own stems since V3.49, with a crown outline by species since V3.63 (`SHRUB_CROWN_SHAPES`). |
| **F116** (group I) | Absorbed by **F268**: fern fronds are drawn by their form since V3.67b (`03h-leafyforms.js`); the ostrich fern stays on F268's list. |
| **F180** (group O) | Absorbed by **F268** for the 250 Edmonton natives: grasses by their heads (V3.51), shrubs told apart (V3.63), a leaf colour for every native (V3.64), rosettes and tufts (V3.67b). The 174 plants outside the Edmonton list are unread, which F268's row says. |
| **F211** (group Q) | Taken into **F267** in V3.43 (the software path where Chromium blocks the driver). |
| **F234** (group S) | Complete: MD-1 to MD-3 and MD-5 in V3.21; MD-4 (*More detail* turns the Advanced tools on) with the Overview in V3.27 (`yard_overview_flow`). |
| **F237** (group S) | Complete: ED-1 to ED-5 and ED-11 in V3.24, ED-6 to ED-9 and ED-17 in V3.25, ED-10 in V3.26, ED-13 (`data/edition.json`, `data/fetched/` left out of the installer). ED-12 deferred and ED-14 cancelled in the plan. |
| **F238** (group S) | Complete as code: PR-1 to PR-4, PR-6, PR-9 in V3.26, PR-5 superseded. PR-7 and PR-8 are the data jobs F246 and F247, which stay open. The grades it added were taken off rows and pages in V3.58 (F273). |
| **F239** (group S) | Complete: OV-3 to OV-8 and OV-11 in V3.20; OV-1, OV-2, OV-9, OV-10, OV-12, OV-13 in V3.27. OV-14 was optional. |
| **F240** (group S) | Shipped in V3.29, as the row said. |
| **F241** (group S) | Complete on screen: WD-1 to WD-8 by V3.30. It left the word *pioneer* in 40 plants' free-text notes, which no screen shows (L8): a data job in group J. |
| **F254** (group T) | Complete: the tool in V3.38 (`scripts/make_example.py`), the owner's lot in V3.54 (F269). |
| **F264** (group U) | Shipped in V3.52. |
| **F265** (group U) | Shipped in V3.53. The owner's approval of the look from its sheet (D6) is in the backlog's owner table. |
| **F269** (group U) | Shipped in V3.54. Its question (is 399 plants and 680–1,400 first-year hours the right first impression) is in the backlog's owner table. |
| **F270** (group U) | Shipped in V3.55, and the animal photographs it waited on were fetched and folded in V3.76 (237 photographs). What is left, *who is eating here* by the animal's own season, stays open in group U. |
| **F280** (group V) | Complete across V3.71 to V3.76. |
| **Flower colour** (group J) | Done in V3.34: the owner answered all 343 flowering plants from photographs, recorded as `photo`. |
| **iNaturalist observation photos** (group J) | Built as F251's path in V3.35; every Edmonton native has photographs since V3.55. The 51 plants left without one are the photo job in group J. |
| **The last 46 uncited edges** (group J) | F128 shipped in V2.62; the 46 cannot be cited from GloBI. The life-stage thread it named is its own job in group J. |

### The rows as they stood

**F · Surface and sprawl**

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F89** | **The 3D preview's UX review.** Ten buttons over two rows, plus three sliders and two combos. V2.37 reordered row 2 and flipped the mouse buttons; the structural question is untouched. An honest retirement pass first. *(V3.05: the pass is in [`SURFACE_AUDIT.md`](SURFACE_AUDIT.md). Its sliders, 15 px wide at 1366 × 768, have their own row now: when, how you move, what you do. Left: Refresh from design is a manual sync; the creature list is the 721 rows typing cannot search, F196's other copy, waiting on the split `scene3d_window.py`'s ceiling asks for; the outputs' place; the light window.)* *(V3.08: the preview follows the design, its two outputs are on Share › Export as well, and the window is dark ([plan](plans/V3.08-design-and-share.md)). Left: the creature list.)* *(V3.43: the review counted the window again, sixteen controls in three rows; what is left of this row is F261's.)* *(V3.44: F261 shipped. A homeowner sees eight named controls in two rows; the other rows are the Advanced tools'. Left of this row: the pollinator list, 700 and more rows that typing cannot search, now an advanced tool that starts on an animal the design feeds.)* | S | Low | P5 |

**I · 3D fidelity leftovers**

| ID | Feature | Effort | Risk | Where it came from |
|----|---------|--------|------|---|
| **F115** | **Shrub aspect within a silhouette** — the within-class spread the herb and layer axes already got | M | Med — asset size | sprite audit |
| **F116** | **Fern density** | S | Low | sprite audit |

**J · Data work — startable today, no code required**

| Job | State, and the next step |
|---|---|
| **Flower colour** | *(Counts below are from V2.52. At V2.83, after V2.80 read 143 colours from a flora: **196 of 417** species are still `estimated`, 143 `flora`, 35 from the name or epithet, 43 blank.)* 359 species still carried a genus-level guess. 81 are grasses with no bloom colour and are excluded; of the 276 left, **110 sit in 25 genus groups sharing one hex** — the columbine bug's exact shape. `python scripts/colour_worklist.py --sheet colour-check.html` writes a contact sheet of the 199 that already have a photograph, worst group first, with the claimed colour as a swatch under each image. Two sittings. The 77 with no photograph need a flora, or a photo first |
| **iNaturalist observation photos** | The remaining lever for the 111 species with nothing: `/v1/observations?taxon_id=…&photo_license=…&quality_grade=research` for species whose taxon photo set is thin. Scoped in V2.36, not built. *(V3.34)* Measured: all 112 plants without a photo have three or more such observations, 109 have twelve or more; F251 builds it |
| **The last 46 uncited edges** | ✅ **F128 shipped in V2.62** — 2,406 of 2,452 GloBI edges now cite a named study, specimen collection or GBIF dataset, and the bibliography grew from 13 works to 46. The 46 that remain matched no observation record and no further fetch will change that; they still cite the aggregator, honestly. **Body part came back 0% across all 13,665 records**, so the sapsucker and mammal-browse edges V2.60 dropped are not recoverable from `/interaction` in any mode — a closed door rather than an open task. Life stage came back at 41%, which is a real shot at the 700 refused `larval_host` records and is not yet taken (**F128**) |

**O · Found by the 3D model audit (V2.87–V2.89)**

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F180** | **Telling species apart.** 80 grasses, sedges and rushes share three shapes; 51 rosette wildflowers look like one dark lettuce; the asters read as grass; 45 species on the smallest narrow-leaf variant read as bare stems. *(V2.96)* 40 of the 53 shrubs share one leaf green, the viewer's shrub default `#4f7a3a` (`scene_contract._FOLIAGE_BY_TYPE`): nothing records a shrub's leaf colour, and those shrubs are the darkest from a path. A colour per species needs a source per species, as F172's do. Ongoing: 10 to 20 species per sitting against reference photographs, on the tuning benches (`scripts/tune_morphology.py`). Shrub stretch is F115, fruit size F117, butterfly wing patterns F114 | L, ongoing | Low | P5, P13 |

**Q · From the owner's answers to the V3.05 surface audit**

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F211** | **3D on a machine whose graphics driver Chromium blocks.** QtWebEngine refuses WebGL on blocklisted drivers and the preview shows only its error message (V3.05 made that message plain). A software path, `--ignore-gpu-blocklist` or SwiftShader, would draw slowly rather than not at all; the owner said yes. The risk is a slow 3D view on a machine that should have used the hardware *(V3.43: part of F267.)* | M | Med | P5 |

**S · The homeowner's path (the V3.17 plan)**

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F234** | **Simple by default, advanced on request** (MD-1 to MD-5): one remembered switch that hides tools, never work. | M | Med (every guard runs in both modes) | P13 |
| **F237** | **The region pack** (ED-1 to ED-11, ED-13, ED-17): Edmonton as data, Calgary as a second folder; the score counts the Edmonton list (E5). | L | Med (touches twelve modules' nativity) | P9, P12 |
| **F238** | **Plants that lead** (PR-1 to PR-6, PR-9): ranked by impact and feasibility, best picks first. *PR-1 to PR-4, PR-6, PR-9 shipped V3.26; PR-7 and PR-8 are F246 and F247.* | L | Med (a ranking people will question) | P6, P13 |
| **F239** | **How your yard is doing** (OV-1 to OV-14): one overview, and the advanced pages made to agree. *OV-3 to OV-8 and OV-11 shipped V3.20; OV-1, OV-2, OV-9, OV-10, OV-12, OV-13 V3.27; OV-14 optional.* | L | Med | P5, P6, P9 |
| **F240** | **Plan My Yard** (PY-1 to PY-12): plants where the person drew, to a cover target, replace and try again. *PY-3, PY-5 shipped V3.18; PY-12 V3.27; PY-1, PY-2, PY-4, PY-9 to PY-11 V3.28; PY-6 to PY-8 V3.29: shipped.* | L | Med (the generator's tests) | P1, P13 |
| **F241** | **The words** (WD-1 to WD-8): one name for each thing, held by a test. *WD-4 V3.18, WD-6 V3.19, WD-1 V3.21, WD-3 and WD-8 V3.26, WD-7 V3.27, WD-2 and WD-5 V3.30.* | M | Low | P5 |

**T · The owner's test run of V3.37 (the V3.38 plan)**

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F254** | **The example yard, authored from a real design.** It opened on a downtown street, 19 plants covering 35% of an 88 m² rectangle. A tool turns a saved design into the pack's example; the lot is the owner's (D1). Planned V3.38 | M | Low | P2, P13 |

**U · The 3D preview, reviewed from real use (the V3.43 plan)**

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F264** | ✅ **V3.52**. **Plan My Yard reads the shade on the map** (3D-5): the planner trades a plant the house or a tree already there would shade out for a kind that takes the shade, where it stands, by the preview's own shade model. Review lot by the fifth summer: 14 lost, now 0. [Plan](plans/V3.52-a-plan-that-survives-its-preview.md) | M | Med | P9 |
| **F265** | ✅ **V3.53**, pending the owner's approval from its sheet (D6). **Light** (3D-6), takes F187. [Plan](plans/V3.53-light.md) | M | Med, every scene's look | P13 |
| **F269** | ✅ **V3.54**. **The example is the owner's lot.** [Plan](plans/V3.54-the-example-lot.md). Open: whether 399 plants and 680-1,400 first-year hours is the right first impression | S | Med | P13 |
| **F270** | **What is left of the Design tab's review (V3.55).** [Plan](plans/V3.55-the-year-and-who-it-feeds.md). The animal photo fetch on the owner's PC and its fold; *who is eating here* by the animal's own season (only bees record one; a month is the plant's) | S | Med | P10 |

**V · A new tester (the V3.69 plan)**

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F280** | **One way to put things on the map** ([plan](plans/V3.71-one-palette.md)): one table of kinds every reader asks; one palette of three verbs; old designs converted to what the map showed; a shed a building, a hedge real shrubs; path surfaces, decks, doors, downspouts, mulch rings. Five increments, V3.71 to V3.75; the first (one table) ✅ V3.71, the second (the Yard palette, conversion on open) ✅ V3.72, the third (the drawn kinds in 3D) ✅ V3.73, the fourth (hedges you can plant, solid fences' shade) ✅ V3.74, then the Yard tab tidied and the hedge made an existing one ✅ V3.75, and doors, downspouts, spigots and mulch rings ✅ V3.76: **complete**. | L | Med (file format) | P2, P9, P10 |

---

## Closed by the owner's answers (V3.77)

*Rows whose only open part was a decision, closed when the owner answered the
[decisions page](https://claude.ai/artifact/2bm9oj98vH8qGc3M4cR2cz) on 27 November 2026. The
answers to the rest are carried on their rows in the backlog.*

| Row | Answer |
|---|---|
| **F189 "Native Prairie Aromatics" and P12** (group J) | **Keep it as authored.** The owner's call under P12, made with the four plants' standing as Indigenous medicines and the grouping's shape in front of them. Nothing changes in the data |

| Job | What is left |
|---|---|
| **F189 "Native Prairie Aromatics" and P12** | Four of its seven are widely known on the prairies as Indigenous medicines; whether the grouping sits inside P12's hard rule is the owner's call. Left exactly as authored |

---

## Shipped, by the group it was filed in

### A · Confidence and provenance

> **✅ Shipped in V2.53** — F8, F12, F13, F14 and F28 together, over one shared
> vocabulary (`src/confidence.py`). Plan:
> [`V2.53-the-confidence-block`](plans/V2.53-the-confidence-block.md). One row
> survives, because the increment found a contradiction it deliberately did not
> resolve.

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F124**~~ | ✅ **Shipped in V2.60.** The layer map knew six of the catalogue's eleven `plant_type` values, so 311 of 437 species — `wildflower` alone is 210 — occupied no vegetation layer and a prairie meadow scored 0 of 15. Now complete and **height-aware**, because filing all 292 herbaceous-group species under one layer would have reached 3 of 15 and called it fixed; the 0.30 m groundcover boundary is read off the catalogue's own `groundcover` type. The meadow reaches 6 of 15. **The residual is bigger than the fix and is now F129** | S | Done | P6, P2 |
| ~~**F129**~~ | ✅ **Shipped in V2.65.** The layer component's denominator is now the **reference community's own layers**, not the five-layer forest-garden stack. `reference_ecosystem`'s specs were already honest (Mixedgrass Prairie and Wet Meadow declare no canopy genera) and `reference_fidelity` already dropped zero-count layers, so the fix reuses that judgement rather than copying it — a test reads the source to prove it. A prairie planting on prairie: 6.0 → **10.0 / 15**. The same planting in Aspen Parkland **drops to 3.8**, which is the point: a measurement that could only raise the number would be a compliment. The 12 callers that pass no ecoregion are unmoved, and the panel row names its basis | M | Done | P6, P2, P9 |
| ~~**F120**~~ | ✅ **Shipped in V2.65.** 117 contradictions by the time it was taken. The first pass proposed 101 species and was wrong: reading the relationship alone let a bumblebee, a grasshopper, a gall midge, a horntail and a **deer mouse** vote. 107 of 346 `larval_host` edges are not lepidoptera, and `host_plant` is what drives design_critic's butterfly/moth line — so `_TAG_BACKED_BY_EDGE` now names the taxon that has to be at the far end, and the gate and the fixer read the one table. **80 real corrections**: `host_plant` 30 → 95, `bird_food` 78 → 104, worked example **+7 points**. Additive only — absence of an edge is absence of evidence (P9) | S | Done | P9, P3 |

### B · WANT and SHOW — the argument the app doesn't make

*The app argues superbly that a native yard is ecologically valuable. Nobody
converts a lawn on ecological grounds alone, and nobody's spouse, neighbour or
HOA does. Principle 13 exists to name this.*

**✅ F76 and F75 shipped in V2.56** — before / after / in five years as one page,
and the cues-to-care checker. Plan:
[`V2.56-the-argument-never-made`](plans/V2.56-the-argument-never-made.md).
F77 (the neighbour's-eye view) shipped in V2.33 as the `sidewalk` camera preset.
One row survived, a bug the increment found rather than a feature it declined
to build, and it shipped in V3.05.

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F123**~~ | ✅ **Shipped in V3.05.** The 3D window keeps the last still it renders on the main window (`scene3d_window.keep_still`, as `before_after_flow` keeps F76's) and Export PDF passes it, so F69's page reaches the PDF; its status line says so. A new or opened design drops the last one's still and before/after, so one design's render cannot reach another's PDF | — | Done | — |

### F · Surface and sprawl

*Six side tabs, roughly twenty sub-tabs, three inner tabs under Plants, ten
buttons on the 3D toolbar. (V3.05 counted them from the real window: 6 tabs, 26
pages, 169 controls, 18 in the 3D window; [`SURFACE_AUDIT.md`](SURFACE_AUDIT.md).)
Every one was justified when it landed. Together they
are why a novice cannot find the thing they need and a designer cannot get to a
deliverable quickly. There is precedent for fixing this well: the Forage tab was
retired in V2.25 once Planning → Wildlife covered the same question, and nothing
was lost.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F94**~~ | ✅ **Shipped in V3.07–V3.08.** The retirement pass came first, as this row asked ([`SURFACE_AUDIT.md`](SURFACE_AUDIT.md), V3.05), then the owner's decision on every page, then the restructure: five side tabs by the question a person brings (Site, Placement, Design, Share, Learn), Planning merged away, one Share place for what leaves the app, and every jump to a page made by the page, not its index (`src/side_panel_layout.py`; [plan](plans/V3.07-placement-and-the-site-tab.md), [plan](plans/V3.08-design-and-share.md)) | L | High | P5 |

### G · Notes, and going outside

*P11 (the body and the site know things the screen does not) is the principle
this app has always been thinnest on in practice.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F32**~~ | ✅ **Shipped in V3.05.** Site › Field Notes › *Print this sheet…* prints the ten site-walk prompts in walking order on one page, each with a box to tick, what is already noted, and ruled lines to write on, then three lines for anything else; the ruling spaces itself to fill the page (`field_notes.walk_sheet`, `pdf_export.export_field_sheet`). The design PDF carries the same page as its first job, before Site prep. It was the last unbuilt item in the ACT/OUTPUT stage | — | Done | — |

### H · Depth and relationships

*Connoisseur depth. Ranked here by cost, cheapest first, because several got much
cheaper when F7 landed and nobody has re-read them since.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F19**~~ | ✅ **Shipped in V3.05.** The cell the generator chose is read back in words (`placement_score.explain_cell_for_plant`: "Full sun, as it likes", "…not its best: the closest fit left", slope, edge, a tree's drip line), and every other placing rule names itself (`src/why_here.py`: a vine at its host's foot, a mixed stand, a community, the design review's additions, the pond), carried on the plant's feature as `why_here` and shown first on its page: 108 of 108 plants in a probe design, from 71 of 102 when only scored cells said. **A click on a placed plant now opens that page**: the map had always sent the click, and nothing in Python listened. With no terrain or shade for the site the page says the plants were only spread out. Hand-placed plants carry none. Left: the 3D preview's card is per species and a reason is per plant, so it does not show there | — | Done | — |
| ~~**F23**~~ | ✅ **Shipped in V4.42.** **Placement rules you can read**: every number the planner plans by lives in `src/planting_rules.py` (48, moved unchanged from `llm_design` and `placement_score`, which import them under their old names), and every rule a plan follows is a sentence there whose numbers are read from the code: density per m² and the cover, native first, no one kind or genus taking over, the layers' shares, where a plant stands and how a drift is laid (38 rules in seven groups, each with when and why), written out as [`PLANTING_RULES.md`](PLANTING_RULES.md). `tests/test_planting_rules.py` fails on a number bound at the top of either planner, a number no rule names, a rule naming something gone, or the list differing from the code. Every plan the same, compared whole. Left: changing the rules per plan, and showing them in the app, wait on the owner's own rules (F380) ([plan](plans/V4.42-the-rules-in-one-place.md)) | M | Low | P1 |

### I · 3D fidelity

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F338**~~ | ✅ **Shipped in V4.25** ([plan](plans/V4.25-a-big-designs-year-tick.md)), short of its target. A caster's reach at a year as boxes (its crown and each moment's shadow), the crown's widest half-width asked before its width at a point (`shade._tree_halfwidth_max`), the candidates from a 4 m grid, each drawn area's box before its ring (`geometry.ring_box`) and each plant's area kept between ticks (`src/scene_memo.py`), each plant's stress kept year by year: on the park a year tick 0.40 → 0.15 s, opening the 3D 1.5 → 0.37 s, a tick at year 25 0.44 → 0.18 s, every answer the same to the last digit (`tests/test_big_design_tick.py`). "Well under 0.1 s" was not reached: a month tick, which does no shade work, is 0.09 s, and the Year slider's five-year steps are 0.4 s; both are F340. *As it stood:* **A big design's year tick.** `build_scene` measures each plant's shade against every tree (`succession_engine.experienced_shade`, `shade._tree_halfwidth`) and finds its ground against every drawn area (`scene_timeline.place_of`): on the example park's 2,033 plants a year tick is 0.24–0.35 s and opening the 3D 1.3 s ([V4.24](plans/V4.24-an-example-park.md#found-on-the-way)). A box test before each exact one, or a grid of the trees, should take most of it; the answers must not change | S–M | Low | P4 |
| ~~**F383**~~ | ✅ **Shipped in V4.45** ([plan](plans/V4.45-a-push-that-asks-once.md)). What was left of a big design's push in the 3D window, the part that asked again what it had been told: the cards follow the plants standing, not the year (a card read the year only to mark its row of *size over time*, which the viewer now marks from the scene), and a window keeps the catalogue's answers for the kinds standing (`src/catalogue_reads.py`: the creatures, the support counts and *In this garden* ask its `Reads`, the last six of each kind, nothing changed in place). On the park, in the window: a Season tick 0.15 → 0.12 s, a Year step to the same kinds 0.33–0.38 → 0.12–0.17 s, back to a year shown 0.28–0.32 → 0.11–0.15 s; a step where a kind goes unchanged (0.34 s). Every answer the same at 80 moments of the park. Left, and argued in the plan: `build_scene`'s record of every plant (0.065 s a tick) and the whole scene sent (0.025 s), which need a key over the design and the catalogue, and a change of contract | M | Med | P4 |

### J · Data work — startable today, no code required

*The bottleneck on several features above is data, not engineering. These are the
jobs that move it, with the tooling that already exists.*

| Job | State, and the next step |
|---|---|
| ~~**Name the 1,194 held animals**~~ | ✅ **Shipped across V2.63 (F127) and V2.64 (F130).** The naming question was answered by the author — *scientific name only for those without a common name* — and it unblocked everything: **998 animals admitted, 820 written in V2.64 alone**, fauna 167 → **1,147**, edges 2,813 → **7,714**, coverage 275 → **302 of 437**. 101 of the last 820 have an accepted English name and **719 keep their binomial**, which for a solitary bee is the name rather than a shortfall. What is still held is 120 species I could not place and 42 trinomials the catalogue cannot key on — neither is waiting on a decision. **The unfinished thread is elsewhere**: 18 admitted animals get no row because every one of their records is an adult nectaring observation GloBI files as `eatenBy`, and F128's 41% life-stage data is the untaken route to the ~700 refused `larval_host` edges behind them |
| ~~**Re-derive the ranges without the buffer**~~ | ✅ **Shipped V2.76.** Re-fetched from GBIF 2026-08-21 and derived by containment. Records 489,546 → **361,447**; region rows 4,215 → **3,643**; species with rows 422 → **420**. `--buffer-artefacts` put the error at **493 of 4,218 claims (11.7%)** and, more usefully, showed it was **concentrated in one region**: `western_continental_ranges` is the BC interior ranges clipped to a hairline inside Alberta (0.02% of the mapped area, 36× smaller than Northern Continental Divide), so its five-kilometre apron swept in nearly every montane record near the border — **135 species → 15**. Interior regions barely moved (Cypress Upland 231 → 228, Selwyn Lake Upland 10 → 8), which is what a boundary fix should look like. Two species lost every row (*Panicum virgatum* at 3 records, *Symphyotrichum campestre* at 6) and now band `unknown` rather than `unlikely`, because under-collected and absent are indistinguishable below the floor. The point cache means the next such question costs no network |
| ~~**Ask VASCAN about nativity and names**~~ | ✅ **Shipped in V2.80** (F137/F144/F149). The API could not be asked usefully, so the checklist was read from VASCAN's Darwin Core Archive instead; every one of 417 rows now carries `native_provinces_source = 'flora'`. Plans: [`V2.80-the-inference-gets-a-source`](plans/V2.80-the-inference-gets-a-source.md), [`V2.80-the-names-were-the-problem`](plans/V2.80-the-names-were-the-problem.md) |
| ~~**Merge the synonym duplicates**~~ | ✅ **Shipped across V2.80 and V2.82.** The Stiff Goldenrod pair was resolved by the archive (`KNOWN_NATIVITY_CONFLICTS` is empty), *Achillea millefolium* merged into *A. borealis*, and V2.82 merged five more pairs VASCAN showed to be one taxon (422 → 417). `validate_accepted_names` now fails the gate on a new one |
| ~~**Publish the occurrence points**~~ | ✅ **Shipped in V2.80 as F147**: 171,896 marks over 426 species, herbarium specimens and field observations as separate layers with a no-JavaScript toggle, CC-BY-NC admitted for a coordinate but not for a photograph on the author's V2.79 reasoning. Plan: [`V2.80-only-facts-backed-by-data`](plans/V2.80-only-facts-backed-by-data.md) |
| ~~**Promote the seven staged trees (F161)**~~ | ✅ **Done in V2.87** by the author's VASCAN and GBIF runs; all seven promoted, two widened to AB, SK. Plan: [`V2.87-the-trees-arrive`](plans/V2.87-the-trees-arrive.md) |
| ~~**Black Hawthorn's thorns (F167)**~~ | ✅ **Done in V2.87, closed in V3.05.** The row arrived with `has_thorns` set when F161 promoted it; the kid-safe filter leaves it out (checked: 375 kid-safe plants, no Black Hawthorn). The row stayed open here two releases after it was true |
| ~~**The five '1?' nativity flags (F199)**~~ | ✅ **Shipped in V3.05** (schema 92): the five are 1, and `data_quality.NATIVE_TO_ALBERTA` no longer allows '1?', so a native-only generated design includes them. *The row as it stood:* `native_to_alberta` still carries the seed's '1?' on False Box, Flat-topped White Aster, Round-leaved Alumroot, Stiff Sunflower and Tall Anemone, all five recorded in Alberta by VASCAN. The pickers read `native_province` since V3.00 and show them; the generator, its critic, the design goals and the API still filter on the flag (`native_only`), so a native-only design leaves them out. Set the five to 1 in `plants_master.json`, bump the schema, and `data_quality.NATIVE_TO_ALBERTA` can stop allowing '1?'. Found by V3.00 |
| ~~**The Edmonton review (F220)**~~ | ✅ **Done in V3.13.** The owner answered all 108 species on the [review page](https://claude.ai/artifact/VPeWXtdA1FFRD1n67MyNSg), yes or no with no reasons: 59 yes, 49 no, none left out. `derive_local_flora.py --merge` folded them in, and the list went from 193 to 250 species. The page stays the record: change an answer there and fold in again. Plan: [`V3.13-the-edmonton-answers`](plans/V3.13-the-edmonton-answers.md) |
| ~~**Peace River Parkland**~~ | ✅ **Arrived with the survey in V2.67**, as an Alberta natural subregion of Peace Lowland rather than as a hand-added polygon — which is why it was right to hold it in V2.51: drawing one more shape would have put a *guess* where a published boundary was available, in a layer that decides what real properties get recommended. Selectable in the filter since V2.68, along with the other 20 subregions |
| ~~**Real CEC ecoregion polygons**~~ | ✅ **Shipped in V2.66–V2.68.** `tools/ecoregions/` is a six-stage pipeline (fetch → inspect → harmonize → validate → render → export) and the layer is the **National Ecological Framework v2.2** rather than CEC: 24 ecoregions in 6 ecozones clipped to Alberta and Saskatchewan, with Alberta's 21 natural subregions joined **spatially, never by name**. Two of the three sources refuse a proxied session, so the author ran those stages. Adoption cost almost no code because V2.38 made the polygon file the vocabulary — but it did expose that `lookup_ecoregions` had never handled MultiPolygon, answering *you are in no ecoregion* rather than raising. The heuristic `ab_ecoregion` tags were re-derived by measured overlap in V2.68, and three of the six old regions turned out misplaced rather than coarse |
| ~~**F333 two fritillaries filed twice**~~ | ✅ **Shipped in V4.07** ([plan](plans/V4.07-the-birds-checked.md)), on the owner's *"Speyeria is fine"*: *Argynnis aphrodite* and *A. mormonia* merged into the catalogue's *Speyeria* rows (the Aphrodite's photograph and provinces kept; 18 edges re-pointed and 3 claims absorbed with their sources), *A. hydaspe* and *A. idalia* renamed, by `scripts/rename_animal.py`, the first script that re-files an animal. As it stood: *Speyeria aphrodite* (id 11, its season, 10 edges) and *Argynnis aphrodite* (id 192, 16 edges) were one Aphrodite Fritillary, *Speyeria mormonia* (8 edges) and *Argynnis mormonia* (5) one Mormon Fritillary |

### M · Found by the V2.83 review

*A review of the code and the published site in V2.83. The catalogue work of
V2.66–V2.82 held up; these are the places where it is not reaching the people it
is for, or is wrong in a way a reader can see. Reasoning per row in the
`ROADMAP_NEXT.md` ledger; evidence in
[`plans/V2.83-the-work-was-not-reaching-anyone`](plans/V2.83-the-work-was-not-reaching-anyone.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F158**~~ | ✅ **Released 24 Sep as V2.83** (`release-V2.83`), so an install from 25 Aug is offered it by Help → Check for Updates. Plan: [`V2.83-the-work-was-not-reaching-anyone`](plans/V2.83-the-work-was-not-reaching-anyone.md) | — | Done | — |
| ~~**F153**~~ | ✅ **Shipped in V2.84.** 43 rows to `other_insect`, the mapping fixed, `validate_bee_taxon` in the gate. Plan: [`V2.84-a-wasp-is-not-a-bee`](plans/V2.84-a-wasp-is-not-a-bee.md) | — | Done | — |
| ~~**F156**~~ | ✅ **Shipped in V2.84**, and reaches readers when the site is republished (F157). Plan: [`V2.84-a-wasp-is-not-a-bee`](plans/V2.84-a-wasp-is-not-a-bee.md) | — | Done | — |
| ~~**F154**~~ | ✅ **Shipped in V2.85.** Province-aware nativity, locality ranking from the 0.25° grid (`src/site_fit.py`), communities and repairs under the same rules. Plan: [`V2.85-recommend-for-the-yard`](plans/V2.85-recommend-for-the-yard.md) | — | Done | — |
| ~~**F155**~~ | ✅ **Shipped in V2.85.** 4–21 → 64–121 plants on a 216 m² yard, more species, no single species above a quarter. Plan: [`V2.85-recommend-for-the-yard`](plans/V2.85-recommend-for-the-yard.md) | — | Done | — |
| ~~**F159**~~ | ✅ **Shipped in V3.79** ([plan](plans/V3.79-the-numbers-move-once.md)). The row and its six edges removed, and the curation script rejects it by name; schema v110. *As it stood:* **The German yellowjacket is filed as native.** *Vespula germanica* has `ab_native = 1`; it is introduced in North America. **Decided V3.77:** it is introduced, so remove the row and its edges | S | Low (reseed) | P9 |

### N · Found by answering the Bur Oak question (V2.86)

*Which native trees can do what Bur Oak does, for Alberta and for small yards. The answer was a group of genera; asking it found four things wrong. Reasoning in [`plans/V2.86-trees-for-where-the-oak-is-not`](plans/V2.86-trees-for-where-the-oak-is-not.md). The data rows it opened (F161, F165, F167) are in J.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F162**~~ | ✅ **Shipped in V2.86.** Birch and oak join the keystone genera; `KEYSTONE_GENERA` gated both ways; schema v87 | — | Done | — |
| ~~**F163**~~ | ✅ **Shipped in V2.86.** A tree taller than the lot is wide is too big for it. Calgary's yard 64 → 119 plants once its Lodgepole Pine went | — | Done | — |
| ~~**F164**~~ | ✅ **Shipped in V2.86.** "Burr Oak" finds Bur Oak, desktop and website | — | Done | — |
| ~~**F169**~~ | ✅ **Shipped in V3.79** ([plan](plans/V3.79-the-numbers-move-once.md)). `src/rust_hosts.py`: Plan My Yard trades its junipers where they stand (8 of 72 plans had paired Creeping Juniper with Saskatoon, none do), and the bar over the map and the Overview say why when a person places both. *As it stood:* **Junipers beside saskatoons.** Juniper is the alternate host of the rusts that spot saskatoon and hawthorn fruit, and the spores travel far, so a spacing push does nothing. **Decided V3.77:** Plan My Yard never puts both in one design; when the person places both, the design notes say why that is a risk | S | Low (generator rule) | P3, P13 |

### O · Found by the 3D model audit (V2.87–V2.89)

*Every plant and animal the 3D preview draws, rendered through the real viewer and
checked against the species: 424 plants and 1,144 animals
([report](https://claude.ai/artifact/4DxfwtbLxQsLHWMdUkELXD), summarised in the
sixth pass of [`SPRITE_AUDIT.md`](archive/SPRITE_AUDIT.md)). Batch A, the code fixes,
shipped in V2.88 ([plan](plans/V2.88-reading-what-was-recorded.md)). These are the
batches that need a new model, a data decision or a flora. The audit's advice on
size: **one family per increment**, smallest first (horsetails, then the pond, then
succulents), because 5 to 20 species is what one contact sheet can show clearly.
F172's corrections can ride along with whichever increment touches those species.
V2.89 shipped the climbers and the horsetails ([plan](plans/V2.89-climbers-and-horsetails.md)) and found F181 and F182 on the way.
V2.90 shipped the pond and F181 ([plan](plans/V2.90-vines-find-hosts-and-the-pond.md)) and found F183.
V2.91 shipped F182 and F183 ([plan](plans/V2.91-additions-find-open-ground.md)) and found F184; F185 is the pond rule V2.90 left open, numbered.
V2.92 shipped F178, the trees ([plan](plans/V2.92-trees-with-their-own-shape.md)), and found F186.
V2.93 shipped F177, the succulents and cacti ([plan](plans/V2.93-succulents-and-cacti.md)).
V2.94 shipped F186, the dark crowns ([plan](plans/V2.94-leaves-let-light-through.md)), and found F187 and F188.
V2.95 shipped F185, water plants in the pond ([plan](plans/V2.95-water-plants-go-in-the-pond.md)).
V2.96 shipped F188, the shrubs' shade ([plan](plans/V2.96-shrubs-show-their-shade.md)).
V2.97 shipped F174, the birds' bodies and where they stand ([plan](plans/V2.97-birds-with-their-own-bodies.md)).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F174**~~ | ✅ **Shipped in V2.97.** Nine bird builds, each authored with its wings at its birds' real span and a folded pair shown at rest, picked by genus (`src/bird_body_plan.py`). **Every bird had been drawn about 2.4 times its length**, not only the twelve: the viewer sets a model's width to the wingspan and the old wings were paddles (robin 52 → 22 cm, crane three metres long → standing 1.07 m). Hawks and owls sit on a tall tree's top, a hawk soars over a young design, an owl with no tree is not drawn; grouse and cranes walk on the ground; the goose and duck float on a pond. Left: one span-to-length ratio per build draws long- and short-tailed birds 14-25% off (F119); the ptarmigans' range (F190); bird colours (F172); no dove build (no plant edge, never drawn) | — | Done | — |
| ~~**F175**~~ | ✅ **Shipped in V2.90.** Each wetland plant drawn by its own body from its recorded habit (`src/pond_habit.py`): floating leaves on a pond's water, submerged plants showing only what reaches the surface, broad leaves on stalks, mare's-tail's whorled stems. Four submerged plants and Water Parsnip recorded correctly | — | Done | — |
| ~~**F176**~~ | ✅ **Shipped in V2.89.** Horsetails drawn as jointed stems from a new `jointed` growth form: whorled, whorled above, or plain banded rods with a pointed tip. The two grass plumes they wore are gone | — | Done | — |
| ~~**F177**~~ | ✅ **Shipped in V2.93.** Each succulent drawn by its own body (`src/succulent_habit.py`, `24-succulents.js`): the prickly pears as chains of spiny pads with their flowers on the rims, the ball cactus as a cluster of spiny globes, soapweed yucca as blue-grey rosettes of sword leaves sending up flower stalks in their season, roseroot as leafy stems, and the stonecrop, which the audit had passed, as flowering stems over a mat. New growth forms `pads` and `globose` (schema v91) | — | Done | — |
| ~~**F178**~~ | ✅ **Shipped in V2.92.** Ten trees with models of their own at their species' proportions: the elm's vase, box elder's several trunks and three-leaflet leaves, both cottonwoods, Peach-leaved Willow, the juniper as a cone foliated to the ground, water birch and Bebb's willow as clumps of stems, and pines with whorls, a crooked trunk and dead stubs instead of bottle brushes. Black Spruce stays White Spruce's model (P9: nothing recorded tells them apart) | — | Done | — |
| ~~**F179**~~ | ✅ **Shipped in V2.89.** The owner's rule: a vine climbs the tree or shrub whose footprint touches its own, and with none it lies on the ground, 30 cm at most. Decided once in Python (`src/vine_habit.py`) and fitted to the host's drawn crown | — | Done | — |
| ~~**F181**~~ | ✅ **Shipped in V2.90.** The generator seats each vine at the base of a tree or shrub it planted, on the sunny side, and with none says so in the design notes (the owner's option c) | — | Done | — |
| ~~**F182**~~ | ✅ **Shipped in V2.91.** A grass, sedge or rush is never pollinator forage, bloom period or not (the owner's rule), in both forage calendars: the docent's and Planning → Wildlife. The docent's season beat, which had never played because its callers pass no bloom data, now does | — | Done | — |
| ~~**F183**~~ | ✅ **Shipped in V2.91.** What the design review adds goes in open ground, read from the plants actually placed (`src/open_ground.py`): free ground by the main pass's spacing, the ground that suits the plant, beside the planting; a vine at a shrub's foot. Never a plant that needs standing water; an animal fed only by such plants gets a note instead | — | Done | — |
| ~~**F185**~~ | ✅ **Shipped in V2.95.** A plant that needs standing water goes in a pond or is not placed (`src/pond_planting.py`): floating and submerged plants in the open water, emergents in the shallows of the north two-thirds of the shore, floating leaves on at most half the water; with no pond they are left out and named. A pond the design left bare is planted, the pond communities are seated in the pond, and the wildlife and goal top-ups use it. **In the app the generated pond had never reached the map at all**: the controller copied only plants, so generated structures now come too | — | Done | — |
| ~~**F186**~~ | ✅ **Shipped in V2.94.** Leaves let light through: a leaf seen from its shaded side takes the sun and sky falling on its far side, times the share a leaf passes (0.55 for broad leaves, 0.45 for herbs, 0.3 for needles), and the baked shade now falls on the sky, with only 30% of it on the sun. The crown bake stands on the ground, not on the crown's lowest leaf. Over the 20 trees from 1.6 m, near-black 57% → 38%; Trembling Aspen 39% → 2%. The evergreen conifers improve least: dark recorded colours, opaque needles and the shade between tiers, with the weak ground bounce (F187) adding a little | — | Done | — |
| ~~**F187**~~ | ✅ **Shipped in V3.53 with F265.** **The ground bounce is a seventh of what it should be.** A surface facing down is lit only by the hemisphere light's ground colour, `0x5d6e51` at 0.9 (0.13 in luminance). The viewer's own noon sun and sky, falling on the ground it draws, would reflect about 0.9. It keeps a spruce's tier undersides, trunks, walls and animals' bellies dark on their shaded side. It is not the main reason the evergreen conifers are still 45-74% near-black from a path after V2.94: two brighter ground colours were tried and the conifers gained only 0.02-0.03 in luma, where their dark recorded colours, opaque needles and the real shade between tiers weigh more. **A look for the whole viewer, so the owner's call**: every scene changes *(V3.43: the owner asked for the look to improve; this is part of F265, approved from a before/after sheet.)* | S | Med — every scene's look | P13 |
| ~~**F188**~~ | ✅ **Shipped in V2.96.** The shrub layer asked for its leaf material without saying its geometry carries colours, which reads as no, so no shrub had drawn its baked shade or Stylised's gradient. Turned on, the old bake put 35% of a shrub's pixels near-black from a path; the eight shrub models are rebaked with the trees' `CROWN_AO`. Over the 53 shrubs from 1.6 m, near-black 19% → 25%, still brighter than the trees; from above the shade between leaf clusters rises 19%. Every `surfaceMaterial` call must now state the argument | — | Done | — |
| ~~**F190**~~ | ✅ **Shipped in V3.37** ([plan](plans/V3.37-animals-recorded-near-the-yard.md)). Each animal is *here*, *stray*, *elsewhere* or *unrecorded* for a region pack (`src/fauna_fit.py`), from its GBIF records within the pack's circle against what its province records predict for its group; absence counts only past ten expected, or in a group recorded 1,000+ times an animal near the place (birds), so 464 of 1,144 read *unknown* and stay drawn (P9). The 3D preview draws no stray or elsewhere animal: 365 of 400 simulated Edmonton designs drew one, ptarmigans in 23; none do. The Overview names only an animal recorded near the yard. Left: "recorded as food for N kinds" still counts every animal (the owner's call), six sets of fauna rows that are one species | — | Done | — |
| ~~**F184**~~ | ✅ **Shipped in V3.79** ([plan](plans/V3.79-the-numbers-move-once.md)). A grass, sedge or rush adds no bloom month, by the forage calendars' list; most designs do not move, a grass-heavy mix 27 → 24. *As it stood:* **The habitat score counts grass bloom.** Bloom continuity reads every `bloom_period`, grasses included; a grass-heavy prairie mix scores 52 where it would score 46, with June and July a gap the score calls covered. **Decided V3.77:** leave grasses out, as the forage calendars do: a headline change, approved, made in the same increment as F256 and F190 so the number moves once | S | Low (moves the headline) | P6, P9 |
| ~~**F190**~~ | ✅ **Shipped in V3.79** ([plan](plans/V3.79-the-numbers-move-once.md)). `what_it_feeds.counted`: the Overview, Through the year, the Habitat page, the 3D cards, the plant page's reasons, the PDF and the API; 415 → 381 kinds on the worked example. *As it stood:* **The food counts by the yard** (the rest of F190). **Decided V3.77:** "recorded as food for N kinds" counts only animals recorded near the yard plus those too thinly recorded to tell (`fauna_fit`'s *here* and *unrecorded*), on the Overview, Through the year, the plant page, the PDF and the API alike; a headline change, approved, made with F184 and F256 | S | Med (one number in five places) | P9 |

### P · Found by the V2.98 review of picking and placing

*The app run on a virtual display (1440 × 900 and 1366 × 768, Arial-metric fonts,
the example design) and its accessibility tree read through AT-SPI, to answer the
owner's "it seems somewhat crowded and somewhat inaccessible". The review proposed
six steps in order, numbered here **F191–F196** so "step 3" and "F193" are one
thing; the owner chose step 3 first. Its report lives outside the repo, so the
findings each step answers are summarised in its row. V2.98 shipped F193
([plan](plans/V2.98-placing-moves-to-the-map.md)), V2.99 F191
([plan](plans/V2.99-looking-is-not-placing.md)), V3.00 F192 ([plan](plans/V3.00-one-picker-one-species-page.md)),
V3.01 F194 ([plan](plans/V3.01-filters-people-can-read.md)), V3.02 F195's keyboard and screen-reader half ([plan](plans/V3.02-keyboard-and-screen-reader.md)), V3.03 its visual half ([plan](plans/V3.03-what-can-be-seen.md)), V3.04 F197 ([plan](plans/V3.04-start-screen-filters-and-the-slope.md)), V3.05 F196, F198 and F200 ([plan](plans/V3.05-every-surface-counted.md)).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F191**~~ | ✅ **Shipped in V2.99.** Selecting only looks: it names the plant on a Place button under the list, or shows the community, and leaves the map alone. Measured on V2.98, a click, ▶, an arrow key and keyboard focus arriving in either list each armed the map. A Place action arms it (the button, Enter, a double-click, the context menu, which communities gained), and **once placing, choosing another plant switches to it**, so the V2.37 tester's "the last thing" still cannot be placed; a drag into the mix and ▶ do not switch. The map shows a footprint under the cursor: the plant, a Qty cluster as it will land, a pattern's first plant, a community's members at their offsets. Found on the way: a built mix rode along on any plant's Row/Grid/Circle and was planted instead; the pattern preview's rings had a 0.5 m floor, twice a forb's placed marker. Left: warnings after placing on other plants or over the boundary (F198); a keyboard way to put a plant down (F195) | — | Done | — |
| ~~**F192**~~ | ✅ **Shipped in V3.00.** Browse, the Plant Directory and the community builder are one picker (`plant_picker.py`) over one vocabulary (`plant_filters.py`): nine facets and nine qualities, the Directory's five role toggles folded into Role because they ran the same query. **The painted card is gone**: a plant's page, the Directory's widget page moved out of its window, opens beside the Browse list over the map's right edge on a click or an arrow, with Place and Add to mix; placing closes it. Each row badge has its own tooltip and a row reads its facts to a screen reader. The order is **Recorded near this site** when there is a pin (renamed from the review's "suits this site", which nothing here can know), then zone, pond plants last. The Directory's page can place when a design is open. Found on the way: the Native filter dropped five species VASCAN records in Alberta (F199), "Animals supported" had always sorted A–Z, and the page counted relationships as species (Boreal Yarrow 334, 296 animals). Left: Native follows Alberta wherever the pin is (F200) | — | Done | — |
| ~~**F193**~~ | ✅ **Shipped in V2.98.** A bar over the map while placing holds the pattern settings of both tabs and says what the next click does; it goes when placing stops, Esc in the map included, which Python could not see before: after Esc, one click on empty map planted a whole community outside the yard. The panels scroll instead of squeezing. Found and fixed on the way: community spacing did nothing for Row/Grid/Circle (16 communities in a 4.65 m row), a re-arm could fire after Esc, the spacing armed was the previous community's. Left: the habitat score live in Stats but behind Calculate in Analysis, the third bullet of the finding this step answered, which is not placing | — | Done | — |
| ~~**F194**~~ | ✅ **Shipped in V3.01.** A chosen filter reads its dimension and joins its values by its own rule ("Type: Tree or Shrub", "Role: Bird Food and Larval Host"), and each list opens on a line saying how ticked values combine, because Role keeps plants with *every* role and the rest keep plants with *any*. What is on is a row of chips, each removing its own filter, with Clear all; an empty result names the restriction that emptied it and offers to remove it, with the count that would bring back. The stale "● Shrub" had a cause: the wheel over a closed box, ↓, or Return in its list made Shrub the combo's current item, whose icon Qt draws and whose name Qt writes back when its tick changes; the combo now keeps no current item, the wheel scrolls the panel, and ↑, ↓ and Space open the list. The site's soil pH (hides 105 of 424 at pH 8.0) is a chip and a toggle, removable for the session, and leaves with the site, which it never had. Whether it should filter at all is the owner's call, raised; its ranges' provenance is F201 | M | Low | P9 |
| ~~**F195**~~ | ✅ **Shipped in V3.02 and V3.03.** *Keyboard and screen reader* (V3.02, [plan](plans/V3.02-keyboard-and-screen-reader.md)): focus visible everywhere, the map usable by keyboard, F6 between the map and the panel, the single letters scoped to the map, every control named, and Redo's Ctrl+Shift+Z, which never worked, fixed. *What can be seen* (V3.03, [plan](plans/V3.03-what-can-be-seen.md)): no text under 12 px (190 font sizes in the source, Plant Communities and Field Notes 90% under it), one muted grey at 5.5:1 for the four that failed, every control at least 24 px by one raise-only rule (`target_size.py`), and **plants coloured by type everywhere**: community members had been by layer until a reopen and the builder had five greens of its own. Each marker is outlined in its colour darkened 60% (grass 1.0:1 on the yard → 4.9:1; members on a canopy 1.0–1.8:1 → 4.5–6.7:1 on screen), and the legend is built from the markers' table: all eleven types, where it had six and no wildflower, and no "Community outline", which nothing drew (F202). Found on the way: Leaflet drew a sub-metre plant up to 44% out of round, and missed clicks on its top and bottom; every circle is round now. Also found: **an unticked checkbox's box was invisible** (1.11:1 under Fusion, 20 boxes on the window under 3:1), now drawn by one style (`indicator_style.py`, 6.3:1); and in DejaVu Sans, CI's font, Field Notes and Plant Communities scrolled sideways, now wrapping. Left: the edges of fields and buttons (F203), the satellite basemap, display scaling and high-contrast modes | — | Done | — |
| ~~**F196**~~ | ✅ **Shipped in V3.05.** Each community's row says its size, sun and moisture beside its name ("8 plants · Full Sun · Mesic"), a value left out when it is Unknown or Mixed; "For a creature…" has a find box that narrows its 721 rows and picks the first match (the Monarch was entry 446); the builder's Cancel asks before discarding a community laid out by hand, and closes at once when nothing was. Left: the sorts behind "No grouping" and "Sort: A–Z", and the builder's raw offsets and fixed-size dots | — | Done | — |
| ~~**F197**~~ | ✅ **Shipped in V3.04.** The start screen's Continue, Open a design, See a finished design and Recover waited for `map_ready`, which fires once per page load and had usually fired before anyone chose (traced in V2.98: ready at 1.92 s, Continue at 25.87 s, never loaded). The map now says whether it has loaded (`MapWidget.is_ready`) and a choice made after that is carried out at once, framed again when the map is first shown (`fitWhenShown`), since a map hidden behind the start screen is 0 × 0 | — | — | — |
| ~~**F198**~~ | ✅ **Shipped in V3.05.** The bar over the map says where each placement landed, with Undo beside it: "2 of 4 landed outside the boundary.", "It sits inside Blue Grama Grass's circle." (`src/landing_check.py`; inside means one plant's centre in the other's circle, half its spacing). It never refuses, since overlap is sometimes the design; it says nothing when the ground was clear, and nothing about a boundary when none is drawn. An undo clears it. Left: a tint on the markers that overlap | — | Done | — |
| ~~**F200**~~ | ✅ **Shipped in V3.05.** Native, the row badge and the Native toggle's tooltip follow the pin's province (`site_fit.province_at`): a Saskatoon yard's list keeps Saskatchewan's natives, as the generator beside it has since V2.85. No pin, or a pin outside the two provinces, keeps Alberta, as before | — | Done | — |
| ~~**F203**~~ | ✅ **Shipped in V3.78** ([plan](plans/V3.78-the-map-tells-the-truth.md)). 25 control blocks in 13 modules outlined at `#5a8a5a` (3.3–4.2:1), hovers `#81c784`; `tests/test_control_edges.py` holds it. *As it stood:* **Edges on fields and buttons.** 64 stylesheets outline fields and secondary buttons at 1.52:1; `#5a8a5a` (3.75:1) carries WCAG 1.4.11's 3:1. **Decided V3.77:** use it | S | Low | — |

### Q · From the owner's answers to the V3.05 surface audit

*The owner answered every page and question in [`SURFACE_AUDIT.md`](SURFACE_AUDIT.md)
on 2 October 2026. Most answers are moves inside F94 (the side panel), F89 (the 3D
preview) and F86 (notes); the asks that are features of their own are numbered here.
V3.07 enacted the first half of F94 ([plan](plans/V3.07-placement-and-the-site-tab.md));
V3.08 its merges, F89's answers, F209 and F210 ([plan](plans/V3.08-design-and-share.md)),
and opened F212; V3.09 is planned for F206, F207, F208 and F211.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~F208~~ | ~~**Field Study beyond a five-question quiz.**~~ ✅ **Shipped V3.40** ([plan](plans/V3.40-field-study-by-topic.md)): topics in three groups, a choice of plants and of length, best scores per topic. | M | Med | P5, P7 |
| ~~**F209**~~ | ✅ **Shipped in V3.08.** Every primary button is the app's green: three were not (Sun & Shade's orange, Wind's teal and blue; the audit's purple had gone by then), and Refresh wind data is grey now the pin brings the rose. The 3D preview and Growth Snapshots wear the app's stylesheet (`ui_style.WINDOW_STYLE`), and a test fails on any button filled in a colour of its own | S | Low | P13 |
| ~~**F210**~~ | ✅ **Shipped in V3.08.** Nineteen opening paragraphs cut to what the page cannot say by itself, 3,487 characters to 2,103: lists the page shows anyway, restated headings, advice and slogans went; anything a person needs to act stayed | M | Low | P2 |

### T · The owner's test run of V3.37 (the V3.38 plan)

*The owner used V3.37 as a first-time user would and sent what got in the way:
the example yard, the guide link and the Learn side. The evidence, the order and
the owner's decisions are in the [V3.38 plan](plans/V3.38-the-learn-side-and-the-example.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F253**~~ | ✅ **Shipped in V3.38.** Help › How to Plan Your Yard opens `data/guide.md` in a window, offline; the README's five steps are held equal to it by a test | S | Low | P13 |
| ~~**F258**~~ | ✅ **Shipped in V3.79** ([plan](plans/V3.79-the-numbers-move-once.md)). The page and `docent_widget.py` gone; `docent.py` stays for the stills and the API. *As it stood:* **Retire Share › Present.** **Decided V3.77:** the page goes; the narrated script stays for the 3D presentation stills and the scripting API | S | Low | P5 |

### U · The 3D preview, reviewed from real use (the V3.43 plan)

*The owner asked for a review of the 3D preview by actually testing a design, and a plan to make it a
useful, realistic and inspiring picture. A planned 15 x 37 m lot through the real viewer, 50 pictures:
the plants had years of care and the yard round them (house, ground, street, light, camera, timeline)
almost none. Fifteen findings, eight increments, nine decisions, all in the
[V3.43 plan](plans/V3.43-the-3d-preview-reviewed.md), which is the handover: start there. It lifts the G4 freeze.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F260**~~ | ✅ **Shipped in V3.43** (3D-1). Buildings solid, the camera on the yard, a street view at the real frontage, Walk past the house, year 0 as *fully grown*, short-lived plants as fewer plants, animals only on plants that stand, fruit at 3 to 16 cm, a frame-rate readout (Ctrl+Shift+F), and a gate that renders a whole yard | — | Done | — |
| ~~**F261**~~ | ✅ **Shipped in V3.44** (3D-2, [plan](plans/V3.44-getting-to-3d.md)). *See it in 3D* on the plan strip and the Overview's street item without the Advanced tools switch (M2, D1); two short rows with named moments and viewpoints, the rest behind the switch; opens on the fifth summer in July from the street (D5); a view from the house; sliders that keep up; card text at 12 px | — | Done | — |
| ~~**F262**~~ | ✅ **Shipped in V3.45** (3D-3, [plan](plans/V3.45-your-yard-not-a-green-field.md)). Every drawn area, hedge and fence reaches the 3D scene; lawn inside the outline and pale ground outside it (D3); the street where its side is known; houses with a roof inside their recorded height | — | Done | — |
| ~~**F263**~~ | ✅ **Shipped in V3.46** (3D-4, [plan](plans/V3.46-a-timeline-you-can-believe.md)). The season is decided once from the region's frost dates and drawn by one viewer chunk: herbs a hand high in April and dry stems from October through the snow, every deciduous woody plant bare alike (shrubs never were), a dormant meadow tawny instead of olive. The losses are said where and which (`scene.timeline_notes`, a button in the picture with a list and rings on the ground), and what shades them is the shade model's own answer. **Asking it found the model wrong twice**: a building was a circle out to its farthest corner with every plant inside it "under" it, and a wildflower shaded like a spruce all year. Both put right: the review lot's losses by the fifth summer went from 136 to 14 | M–L | Med | P4, P5, P9 |


### W · The owner on the slope and the Yard tab (the V3.77 plan)

*V3.78 shipped two rows whole and parts of five others ([plan](plans/V3.78-the-map-tells-the-truth.md)).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F289**~~ | ✅ **Shipped in V3.78** ([plan](plans/V3.78-the-map-tells-the-truth.md)). Every 5th line from round heights, labelled inside the boundary, else the area, else the view (`html/map/06b-contours.js`); the grid by the elevation source, said in the status line; the City's contours read between the two nearest levels. *As it stood:* **Slope you can read**: labels on every 5th line from round heights, inside the boundary or the ramp; the grid chosen by the elevation source and said, the *Slope grid* box gone. **Decided V3.77:** as written (D1, D2) | S | Low | P9 |
| ~~**F294**~~ | ✅ **Shipped in V3.78** ([plan](plans/V3.78-the-map-tells-the-truth.md)). A choice while placing re-arms with the new kind (`yard_palette._armed_mode`), following the map's reports. *As it stood:* **Choosing in the Yard list while placing switches what is placed.** The plant list does this since V2.99 (after the first tester placed "the last thing"); the Yard list does not, so the map stays armed with the previous object, which is how the owner's fire pit came down as the object before it. Choosing a kind while an object or area is armed re-arms with the new kind, and the bar over the map names it | S | Low | — |

### X · The 3D and UI polish review (the V3.98 plan)

*An outside review the owner passed on; [the V3.98 plan](plans/V3.98-the-3d-polish-review.md) gives each ask its verdict. V3.99 shipped the five small rows, judged on screenshots of the review lot.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F309**~~ | ✅ **Shipped in V3.99** ([plan](plans/V3.99-the-camera-moves-the-walker-stays.md)). Views, Reset view and leaving Walk or a flight move the camera over 450 to 650 ms (`moveCamera`, `html/scene3d/29-camera.js`), rising over the house on a long move, only when a person clicks; a hand on the camera ends a move; R is Reset view and Space pauses the Flyover (the window's storyboard with it, `Scene3DBridge.flyoverPaused`); a hand during the Flyover holds its orbit, which picks up from where the camera is; leaving it leaves the camera; Tour the year waits for the keys. *As it stood:* **The camera moves, it does not cut.** Views and *Reset view* eased over about half a second with `17-anim.js`'s tweens; *Reset view* on R (check `keyboard_help` first); the tour and flyover paused, and the camera taken back, without a snap | S–M | Low | P13 |
| ~~**F310**~~ | ✅ **Shipped in V3.99** ([plan](plans/V3.99-the-camera-moves-the-walker-stays.md)). Fences, walls and hedges 0.4 m or taller are walls to the walker, as wide as drawn; past the stage (bounds and 8 m) a spring draws the walker and the bee back, the bee under a ceiling; the walker starts at the nearest clear spot. *As it stood:* **Walk and fly that cannot get stuck or lost.** Fences, walls and hedges in `buildWalkObstacles` (today only trunks, tall shrubs and buildings); the stage's edge a soft bound for the walker and the bee; `walkSpawn`'s neighbour's spot checked for room, stepped clear if not | S–M | Low | P11, P13 |
| ~~**F312**~~ | ✅ **Shipped in V3.99** ([plan](plans/V3.99-the-camera-moves-the-walker-stays.md)). A halo, a thin ring facing the flyer, round a smaller core, in place of the 2.6 m beam; the glow halved. *As it stood:* **Softer markers in Fly as a bee.** The 2.6 m light beam over each nectar plant (`06-fly.js`) becomes a ring or halo at the flower, readable across a meadow without towering over it | S | Low | P13, P5 |
| ~~**F313**~~ | ✅ **Shipped in V3.99** ([plan](plans/V3.99-the-camera-moves-the-walker-stays.md)). The pale ground and the street's road and sidewalk get a little grain and fade into the fog's own colour from the stage's edge to four stages out (`stageGround`, 02-plants.js); nothing invented past the lot (D3). *As it stood:* **The ground past the lot fades.** A little grain and a soft fade to the fog past the stage, nothing invented (D3: pale outside, plain massing). Check curbs and walks for z-fighting while there | S | Low | P13 |
| ~~**F315**~~ | ✅ **Shipped in V3.99** ([plan](plans/V3.99-the-camera-moves-the-walker-stays.md)). Marks under the Advanced Year, Time of year and Time of day sliders (`src/scene3d_marks.py`, `src/scene3d_slider_marks.py`): the named years, the seasons, and a band for when the sun is up in this yard in the month shown, by the scene's own night rule, its ends to the quarter hour; words only where they fit; the moment in words over the handle while dragging. *As it stood:* **Sliders that say where you are.** Season marks on *Time of year*, dawn, noon and dusk on *Time of day*, the value over the handle while dragging | S | Low | P4 |
| ~~**F314**~~ | ✅ **Shipped in V4.09** ([plan](plans/V4.09-labels-and-plant-one.md)). One rule for every label in the 3D (`html/scene3d/10b-labels.js`): none drawn under 18 px of box on screen (12 px of text; the threads' labels measured 10–11 px, 7 px of text), the nearest of the same words kept and the count written on it (×3), then, nearest first, a label shown only where it overlaps none already shown; the rest hidden, never moved. The food-web threads of *Look closer* and *Identify*'s names both go through it each frame, after they are sized; on the example's busiest plant from a metre or two off, 5 labels with 6 overlapping pairs became 3 with none. *As it stood:* M | Low | P5 | | M | Low | P5 |

### Y · The owner's notes on the 3D preview (the V3.100 plan)

*The owner's notes after many sessions with the 3D preview ([the V3.100 plan](plans/V3.100-from-a-demo-to-a-place.md)). V4.01 shipped Y1, what felt broken, judged on screenshots of the worked example; V4.03 and V4.04 the doors; V4.06 *In this garden* and one rule for who is out in a month.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F317**~~ | ✅ **Shipped in V4.01** ([plan](plans/V4.01-what-feels-broken.md)). Fly as a bee starts where the street view's line of sight enters the outline (`frontOfYard`, `08-modes.js`), facing the flower in bloom nearest there, level with it and 2.5 m short; a building's walls stop it 0.5 m out below its roof, a roof (a gable falling from its ridge to the walls) is a floor, E climbs over and the HUD says so at a wall; the autopilot climbs at a wall, except at its own bed's; trees stay open. *As it stood:* **Fly starts on the front walk and stays out of buildings.** `beeSpawn` uses the stage's centre plus 6 m (in the example, 16 m outside the yard, nose to a garage); start at the street side the scene knows (`views.street`) or the front door, at flower height, facing the nearest flower in bloom. Walls stop the bee as they stop the walker; a roof is crossed by flying up (Y1) | S | Low | P11, P13 |
| ~~**F318**~~ | ✅ **Shipped in V4.01** ([plan](plans/V4.01-what-feels-broken.md)). The net reaches 5 m (the latch 6 m) and takes insects only: bees, butterflies, moths and the flies and beetles every other insect is drawn as; a bird aimed at goes free. A miss is said in the 3D window (`viewerSay`): the nearest insect, how far and which way, or that none is out; Python's lines reach it through `window.permaSay`. *As it stood:* **The net catches the nearest insect within 5 m.** Today 3 m and any creature, birds included. Never a bird or a mammal (YD3); a miss names the nearest insect and its direction, said **in the 3D window** (today in the main window's status bar, behind it) (Y1) | S | Low | P11, P13 |
| ~~**F319**~~ | ✅ **Shipped in V4.01** ([plan](plans/V4.01-what-feels-broken.md)). The viewer paces the tour (`html/scene3d/06b-tour.js`): one flower of each kind in bloom, nearest first, then it asks for the next month (`Scene3DBridge.tourNext`); only the flight months, starting in one (`src/scene3d_tour.py`, `src/scene3d_tour_flow.py`); a month with nothing says so for 5 s and names up to three natives not in the design that would flower then; an unrecorded season tours every month and says why; a one-month creature goes round again. "All the plants" read as every kind. Not done: *Plant one* from the tour (F322, which left it to F335). *As it stood:* **Tour the year visits every kind in flower for it.** One visit a kind, nearest planting first, before the month moves (a fixed 4 s today: 1 or 2 of August's 9 kinds for the Tricoloured Bumble Bee); only its flight months; a month with nothing for it here says so and names the plants that would, with *Plant one*; an unrecorded season said, and the warm months toured (Y1) | M | Low | P5, P8, P9 |
| ~~**F320**~~ | ✅ **Shipped in V4.01** ([plan](plans/V4.01-what-feels-broken.md)). The plant card opens on the plant: "Wildflower · native around Edmonton" (`design_native` at the pin), three lines in the plant page's words (`plant_page_sections`), the months, the size over the years, safety and price; then *animals recorded with it*. The badges, the list and *Pull it* count the sentences' animals (`counted`), the rest in a fold "recorded with it elsewhere, rarely or never near Edmonton" (Fireweed: 142 listed became 126 and 16 folded, 6 caterpillars became 5, *Pull it* 39 became 33). *As it stood:* **The plant card leads with the plant.** *About* first and rewritten: what it looks like, when it flowers, how it fills in over the years, sun and water, its care; then what it feeds. "Native around Edmonton" from `design_native.rule` in place of "native to AB,SK". The headline, the badges and the list count the same animals (Fireweed: 120 against 142, 6 caterpillars against 5) (Y1) | S–M | Low | P3, P9 |
| ~~**F327**~~ | ✅ **Shipped in V4.03–V4.04** ([V4.03 plan](plans/V4.03-the-three-doors-built.md), [V4.04 plan](plans/V4.04-beside-the-map.md)). Three doors in the 3D window, Look, Walk and Fly, in one strip with the moment after them; each door its own few tools; Fly as a bee and the trowel in the default app, Esc back to Look (V4.03, which built F308's strip and dark overlays with it). Look's *Beside the map* (◫) moves the 3D window itself into a splitter at the map's right, with its strip, and ⧉ takes it back to a window of its own: one view, replacing the V2.44 split view, which had a second 3D page of its own (`src/scene3d_dock.py`). Narrow, the strip makes its doors signs, folds the moment into one button and Look's and Fly's tools under » in the order they matter, and stacks the fine settings one to a row: every door fits 372 px where it needed 868, no control under 24 px. Found while measuring, on Qt WebEngine 6.14: the map page's own scripts refused once remote access was allowed, and the 3D page's `qrc:` channel script refused over http; both fixed, the installed apps' Qt unaffected. *In this garden* is F321's (Y3) | M–L | Med | P13 |
| ~~**F321**~~ | ✅ **Shipped in V4.06** ([plan](plans/V4.06-in-this-garden.md)). 🌼 *In this garden* in row 1 of every door opens a drawer at the picture's right (`html/scene3d/28b-garden.js`, its content `src/garden_list.py`): the year in twelve bars, the plants standing in flower with colour, count and months, the grasses, fruit (held fruit with how long it stays), later, done and unrecorded folded; the picture's animals each once with photographs, then the month's records near the yard folded. Hover rings a kind's plants on the ground (no labels, nothing that grows with nearness) or rings a creature with its name; a click opens the card, which leads back. A creature's card lights its plants here, and the Fly door's ✨ *Show its plants* presses that light, the flight going on. Beside the map, a sheet over the top half. Replaced V2.12's spotlight (74 labels in the example) and *Who's here*. *As planned:* one drawer of two lists, hover to light, click for the card ([V4.05 plan](plans/V4.05-the-list-and-the-month.md)) | M | Low | P5, P10 |
| ~~**F332**~~ | ✅ **Shipped in V4.06** ([plan](plans/V4.06-in-this-garden.md)). One rule for who is out in a month (`what_it_feeds.out_in`, YD19): the plant's months for that food within the animal's own season (a flight season, a bird's season, else April to October); a caterpillar the leaf months; held fruit counting. The Design tab's *Through the year*, the 3D picture and *In this garden* all ask it. Birds' seasons as data, schema v111 (`bird_seasons`), 49 drafted without network and unverified until `scripts/fetch_bird_months.py` is run (V4.07 read 38 of them off the owner's records, [plan](plans/V4.07-the-birds-checked.md); V4.47's second run, made in a session, read 8 more, [plan](plans/V4.47-the-animals-photographed-and-the-birds-read.md), and the three ptarmigans stay drafts). The first part of F323 | S–M | Med | P9, P4 |
| ~~**F323**~~ | ✅ **Shipped in V4.10** ([plan](plans/V4.10-creatures-with-somewhere-to-go.md)). A creature's round is every planting of every plant it uses this month by the one rule (`out_in`, the adult's: a butterfly's host in leaf while it flies), nearest of each kind first, flower head to flower head from its anchor, five stops at most, a walker or crawler within 4 m (`src/forage_round.py`); the V2.24 patrol went (in the example two of every three legs had gone to plants the animal has no record with; after, none). Each stop is named (`stops`); a 2.5 s trail fades behind every creature; a creature's card makes the camera follow it in Look and lists *its round here*, the plant it is at or flying to marked; the threads follow the rounds (`html/scene3d/10c-rounds.js`). *As it stood:* **Creatures with somewhere to go.** Routes from the creature's own plants in flower this month (in leaf for a caterpillar's host), flower head to flower head; the two patrol stops drawn from every plant go; a short fading trail; click a creature to follow it, its card listing the plants it is visiting (Y4). Its first part, one rule for who is out in a month, shipped in V4.06 as F332 ([plan](plans/V4.06-in-this-garden.md)): the Design tab's five out-of-season names are gone and January draws no summer bird | M | Med | P3, P5 |
| ~~**F324**~~ | ✅ **Shipped in V4.11** ([plan](plans/V4.11-time-where-things-happen.md)). The 3D window's Year slider walks `time_track.YEAR_TRACK`: the planting summer on the left, years 1 to 5 a step each, then 7, 10, 15 and 20, *Fully grown* (year 0 in the model) at the right, the owner's YD5. Half the track is the first five summers, in which the worked example grows (mean size 58% in year 1, 99% by year 3, every kind full by year 5). A year off the track (an old saving's 8) shows at the nearest stop. One slider class, `step_slider.StepSlider`, whose `value()` and `setValue()` speak in years, so the window's dozen readers did not change; the walk window's toolbar the same. Not done: F311's growth between the steps. *As it stood:* **The year slider by what changes.** Planting day on the left, *Fully grown* on the right; years 1 to 5 a step each, then 7, 10, 15, 20 (YD5). Today 0–25 in equal steps with year 0, fully grown, at the left, and 330 of 424 plants grown by year 3. With F311's growth between steps (Y5) | M | Med | P4 |
| ~~**F325**~~ | ✅ **Shipped in V4.11** ([plan](plans/V4.11-time-where-things-happen.md)). The Time of year slider's months are as wide as what flowers in them in this design (YD6, *this design's own*): 1 position for a month with nothing in flower, up to 6 for the most, by `what_it_feeds.month_by_month`, the drawer's and the Design tab's reading (`time_track.month_track`), laid again only when the kinds placed change. On the example November to March went from 42% of the track to 19%. One signal a month however wide, and the arrow keys move a month at a time. *As it stood:* **The season slider by what happens.** Months as wide as what flowers in them in this design (YD6), winter a sliver; today 1–12 in equal steps, November to March 42% of the track (Y5) | S–M | Low | P1, P4 |
| ~~**F311**~~ | ✅ **Shipped in V4.12** ([plan](plans/V4.12-the-plants-grow.md)). A push that follows a move of the year (`ease_growth`, set by the 3D window only then) draws each planting at the size it was shown and grows it to the new one over 450 ms, every instance scaled about its own planting's base (`html/scene3d/05b-grow.js`); the data is the new year's from the first frame; stills finish it first. On the example all 21 kinds end exactly at the new year and 16 of the 18 that grow start exactly at the old. The light build while dragging was left out: a year costs 10–40 ms since the memo. *As it stood:* **The year slider grows, it does not jump.** Sizes eased in the viewer between one year's scene and the next while dragging, the shade and ecology recomputed on release. The season still never changes `height_m` | M | Med | P4 |
| ~~**F329**~~ | ✅ **Shipped in V4.13** ([plan](plans/V4.13-a-net-and-a-journal.md)). The net rebuilt: a 40 cm hoop in the handle's plane, joined at the rim; a 78 cm bag hanging under it on gravity's side; a pale canvas mesh (`makeNet`, `netBagGeometry`, 20-walker.js). The Walk door's 📓 *Field journal* (`src/field_journal.py`, `src/scene3d_journal_flow.py`, `28d-journal.js`) shows the `discovered_species` ledger, caught then seen, with photographs and cards; a catch now raises a look to *caught* (`progress.record_seen`). *As it stood:* **A net that looks like a net, and a field journal.** A hoop of about 40 cm, a deep pale mesh bag, a handle of about a metre; the journal lists who you have caught and seen, with photographs and cards, from the `discovered_species` ledger the app has written since V2.43 and shown nowhere (Y6) |
| ~~**F328**~~ | ✅ **Shipped in V4.14** ([plan](plans/V4.14-a-gardener-in-the-garden.md)). One gardener (YD9), built in code (no Blender where it was made): a face, gloved hands, elbows, knees, boots and a sun hat (`20b-gardener.js`); a walk from the gait cycle (`poseWalker`) at 2.2 m/s with the feet at the ground's pace; plants lean away as he brushes past and spring back, insects resting on them lift and resettle (`20c-brush.js`). *As it stood:* **A walker who looks like a person and touches the garden.** A face, hands, a natural walk (a model, Blender); plants lean as the walker brushes past, insects lift off them and resettle (Y6) |
| ~~**F282**~~ | ✅ **Finished in V4.18** ([plan](plans/V4.18-the-flyover-presents.md)). Focus on start and the orbs' words (V3.78), the picker (V4.03), and now each row of *Fly as…* with its photograph where the cache has one, its credit as the row's second line, and the list's creature's card beside it (`src/scene3d_creature_card.py`: the design's own card where the design feeds it, else one read by id that says no plant here is recorded as its food). *As it stood:* **The bee game, refined**: a short picker of the region's known pollinators with photos and cards (the viewer's focus and the orbs' words shipped in V3.78). Also the 3D's pollinator list that typing cannot search (F89's last part). The animal photographs it waited on arrived in V3.76. Becomes the Fly door's one choice (F327, V3.100). **Shipped in V4.03** ([plan](plans/V4.03-the-three-doors-built.md)): a dozen of the design's own visitors by the Overview's rule, then *More…*, every creature in a list typing searches, and the chosen one's photograph with its credit. Open: a photograph in each row, and a card per creature | M | Low | P5 |
| ~~**F308**~~ (part) | ✅ **The presentation mode, V4.18** ([plan](plans/V4.18-the-flyover-presents.md)): the 🎬 Flyover hides the window's strip and every overlay by one CSS rule, keeps the letterbox, its caption and the shower's note, and carries *Leave the Flyover (Esc)* in its bar. The row stays in the backlog for its last idea. *As it stood:* **The 3D window's controls in one strip.** Three Qt rows (when, how you move, the trowel) plus the Advanced rows become one header in three groups: camera (the views, Reset), time (year, season, hour), display (detail, presentation). The `#hud` summary becomes a pill that opens on a click; the walk and bee hints one pill per mode; a presentation mode hides everything but its exit; the viewer's white overlays dark and held to 12 px, 4.5:1 and 24 px. Measure the canvas's share at 1366 × 768 first, and keep the sliders at 110 px (V3.05). Later: open 3D at the plant chosen on the map. **V3.100: built as F327's strip**, the modes first, then the moment. **V4.03 built the strip and the overlays** (dark, apart, held by a headless test at two sizes; [plan](plans/V4.03-the-three-doors-built.md)); the summary kept whole rather than folded, **the owner's choice** (V4.04); open: the presentation mode, which since V4.16 must not be a new button (the owner: *"I need less options not more"*): fold it into the Flyover or a key | M | Med | P13 |
| ~~**F326**~~ (part) | ✅ **The USDA's half, V4.19–V4.20** ([V4.19 plan](plans/V4.19-where-the-growth-rates-come-from.md), [V4.20 plan](plans/V4.20-the-growth-rates-sourced.md)): the owner ran `scripts/fetch_growth_sources.py` (four probes found three wrong addresses, a 406, a cached web page, an *-i*/*-ii* spelling and the cultivars), and `scripts/apply_growth_sources.py` read the species' own records into `data/growth_sources.json`. 200 of 424 plants have the USDA's rate: 112 agree with the catalogue, 88 differ and get a band (1.5 times the years for each step of rate), named on the plant page, the 3D card and the website. *As it stood:* `years_to_maturity` and `growth_curve` on all 424 rows carry no source, where flower colour, nativity and safety each have a `*_source` field. Give each a source (the owner's YD7, answered in V4.11: extension pages, floras and native growers' guides all count), and a slow, expected and fast band where the sources disagree, its sources named on the card, which F29 draws. Not done in V4.11: the sources are websites that session's network did not reach ([plan](plans/V3.100-from-a-demo-to-a-place.md)) | M | Low | P9, P4 |
| ~~**F29**~~ | ✅ **Shipped in V4.21** ([plan](plans/V4.21-ranges-on-the-timeline.md)). Design › Over time's Year slider: where a plant's growth sources leave a band (V4.20), a faint dashed ring at the size it would be if the USDA's rate holds, outside the marker where the USDA is faster, inside where slower; none at planting, at maturity or where the sources agree. The summary says what the rings are and gives the plants at maturity as a range (grown by both rates to grown by either). No control. The arithmetic left the map controller for `src/timeline_growth.py`. *As it stood:* **Ranges on the timeline.** A slow, expected and fast growth band from `years_to_maturity`, not one line; the numbers' sources are F326 (V3.100) | M | Low | P9, P4 |
| ~~**F308**~~ | ✅ **Finished in V4.22** ([plan](plans/V4.22-the-3d-at-the-chosen-plant.md)). A plant clicked on the map opens its page; while that page is open, opening the 3D (any way: View › 3D, the plan bar, Beside the map) sends its camera to that plant, the scene's nearest standing one of its kind, and opens its card, in Look. No button (`src/scene3d_chosen.py`). *As it stood:* **Open the 3D at the plant chosen on the map**, the last of F308. The strip and the dark overlays shipped in V4.03 ([plan](plans/V4.03-the-three-doors-built.md)), the summary kept whole (the owner, V4.04), and the presentation mode in V4.18, as the 🎬 Flyover itself with no button ([plan](plans/V4.18-the-flyover-presents.md)). By the V4.16 rule this too joins something there (the plant card's or the map's own way to the 3D), never a new button | S | Low | P13 |
| ~~**F331**~~ | ✅ **Shipped in V4.17** ([plan](plans/V4.17-houses-by-rule.md)). With nothing to choose (V4.16): a building inside the outline is yours and wears one of six quiet palettes, a stable rule of its shape (`scene_house.palette_for`), lap siding painted in code, corner boards and trim; the neighbours' pale and quiet; with no outline nobody's house is known. A scan reads each measured roof's form off the City's LiDAR (`lidar_features.roof_shape`: flat, a gable and its ridge's bearing, or a hip) and `scene_site.roof_for` honours it. *As it stood:* **Houses that look like houses, and nobody's photograph — with nothing to choose.** Roof forms from the City's LiDAR (V3.95); siding and trim painted by rule in code, no image files; **your own house dressed by rule, no choices** (the owner, V4.16: *"I need less options not more"*; the three choices of V3.100 are dropped); the neighbours drawn in a quieter tone automatically (the house inside your outline is yours), nothing recorded about them. Windows and doors by rule shipped in V4.15 (YD4) (Y7) | M | Med | P2, P13 |
| ~~**F330**~~ | ✅ **Shipped in V4.15** ([plan](plans/V4.15-the-house-working.md)). The owner answered YD4 yes (windows by rule, reopening D3) and asked for the example re-planted. Windows by rule on every house (`src/scene_house.py`: a storey per 2.7 m of wall, one every 3 m, none near a corner or over a door); an eavestrough on every gable and downspouts climbing to it; the example's front and back doors, four downspouts, the spigot on the back wall and a rain barrel; Look's 🌧 Rain runs the Water page's own traces (`src/scene_water.py`, `28e-rain.js`); the example re-planted, 141 plants of 20 kinds. *As it stood:* **The example yard with its house working.** A front and a back door, windows, the spigot on the back wall, eavestroughs and a downspout at each corner, one to a rain barrel, each downspout's water followed as the Water page does; a rain moment in Look that shows the water's way. Door, spigot and downspout are drawn since V3.76; windows and eavestroughs are new. With V3.89's open question, re-planting the example (Y7) | M | Low | P5, P8 |
| ~~**F322**~~ | ✅ **Shipped in V4.08** ([plan](plans/V4.08-a-month-you-can-open.md)). Every month on a card is a 24 px button, the row's words over its twelve (*in flower · Jun–Jul*, *fruit · Aug–Oct, held to Mar*, *flying · May–Sep*, *here · Apr–Oct*), filled in the row's colour with the letter in black or white, held fruit outlined, the month on screen ringed; the twelve bars at the head of *In this garden* are buttons too. A click asks the window (`Scene3DBridge.monthChosen`), which moves its own Season there; the drawer names the month at once and dims its lists until the push brings it (four seconds, then it gives up). From a card the drawer opens on that month, on *Plants* from a flower or fruit row and *Animals* from a flying or here row, the card's plant or animal said at its head ("flies in June: pollen from Wild Raspberry · not drawn in the picture now") and marked where listed, with ← back to the card. The months come from Python (`src/card_months.py`), the drawer's own reading; a bird's card has *here* (a draft said as one); a season recorded "unknown" draws no row (103 of the example's cards drew an empty *flying* row, P9). One tab stop a row, the arrows along it and never to the walker. *Plant one* from a month went to F335. *As it stood:* **A month you can open.** Every month on a card a 24 px button, and the year's twelve bars at the head of *In this garden* (drawn since V4.06, [plan](plans/V4.06-in-this-garden.md), but not yet pressable): a click takes the scene to that month (`Scene3DBridge.monthChosen`) and opens the drawer on it. The drawer's lists are already `through_the_year`'s rules over the plants standing, one source with the Design tab, and "in flight" is said only where a flight season is recorded (Y3). **Planned in V4.05** ([plan](plans/V4.05-the-list-and-the-month.md)), to be built in V4.08 (V4.07 checked the birds' seasons first) | M | Low | P4, P10 |
| ~~**F335**~~ | ✅ **Shipped in V4.09** ([plan](plans/V4.09-labels-and-plant-one.md)). A month of a creature's own season when nothing in the design feeds it (`what_it_feeds.animal_plans`' gaps) names, in *In this garden* opened from its card, up to three natives not in the design that would feed it then by the one rule (`_would_feed`), each with *Plant one*; the tour's empty month makes its three names *Plant one* buttons and waits while the pointer or focus is on them. *Plant one* in the design's window (never wired before: only the walks listened) puts the plant on the trowel and goes to Walk with 🌱 Plant on (`scene3d_edit_flow.on_plant_chosen`), refusing a plant the design's rule does not call native. *As it stood:* S–M | Low | P8, P4 | | S–M | Low | P8, P4 |

### Z · The owner's notes on the example park (the V4.27 plan)

*The owner's notes on the example park's versions, from 17 December 2026. A raised deck (F344) shipped in V5.42 and is under its heading; the fine heights on the bare ground (F386) shipped in V5.13 and are under its heading; the slope and water maps (F342) shipped in V4.38 and are under its heading; the contours joined whole (F387), which those maps found, shipped in V4.43 and are below.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F346**~~ | ✅ **Shipped in V4.28** ([plan](plans/V4.28-the-parks-third-version.md)). The park's third version: layout A, revised from the owner's notes of 18 December and planted on the owner's "Plant it with 20 beds". A whole half circle round the fire with 20 raised beds, a ring of native flowers by the fire with sweetgrass and prairie sage named among them, the overlook gone and the woodland edge carried through, and a path through the City's canopy to the nook. 2,147 plants of 110 kinds, in version 2's row on the start screen | S | Low | P13 |
| ~~**F343**~~ | ✅ **Shipped in V4.29** ([plan](plans/V4.29-benches-a-fire-ring-and-the-walkers-way.md#the-walker-faced-backwards-f343)). The walker faces the way he walks: his turn was the heading itself, a bearing clockwise from north, and three.js turns a figure the other way, so walking east he faced west. Now its negative (`walkerTurn`), held under Node with the real three.js at every heading and key, and seen in the real viewer walking east and west | S | Low | P11, P13 |
| ~~**F345**~~ | ✅ **Shipped in V4.29** ([plan](plans/V4.29-benches-a-fire-ring-and-the-walkers-way.md#benches-as-benches-f345)). Benches as benches: a Bench in the Yard palette's *Around the yard*, 1.8 × 0.6 m, facing to the right of the way it is turned, its back drawn heavier on the map; in the 3D a seat and a back of cedar slats on steel end frames with arms. The park's twelve bench areas placed again as benches, each facing within half a degree of what it was drawn to face | M | Low | P13 |
| ~~**F348**~~ | ✅ **Shipped in V4.29** ([plan](plans/V4.29-benches-a-fire-ring-and-the-walkers-way.md#the-fire-pit-as-a-steel-fire-ring-f348)). The fire pit as a steel fire ring: a rolled lip, ash and three logs, a grate on a post swung half over the fire, a metre across on its 2 m footprint and growing with it. The Blender model of a ring of stones and its builder removed | S | Low | P13 |
| ~~**F349**~~ | ✅ **Shipped in V4.30** ([plan](plans/V4.30-the-maps-labels-given-room.md)). The map's labels given room by rule, with no setting: a label shows where it fits (an area's name inside the area and no bigger than it, a side's length on a side 1.6 times as long, an object's name on an object as long as it, else its icon from 14 px), a name is said once in 280 px, no label covers another, every name stays in its tooltip; every label sized to its words and centred on what it names. The owner: "The labels are overwhelming." | M | Low | P13 |
| ~~**F351**~~ | ✅ **Shipped in V4.31** ([plan](plans/V4.31-the-plan-keyed.md)). The plan, keyed: a page of the design PDF, before the planting map, with the lot from above, plants as dots in greens by height, a number on each named place (said once in 15 m) and a key counting each place's size, plants and kinds. The owner, of the park's hand-drawn sheet: "would love if there was an option in the app to generate something like that." | M | Low | P5, P13 |
| ~~**F352**~~ | ✅ **Shipped in V4.32** ([plan](plans/V4.32-a-design-file-is-not-trusted.md)). A design file is not trusted: checked at the door (`src/design_safety.py`), every coordinate a number in the map's script, the page escaping what a file wrote, both web views held to their own page (`src/web_page.py`), a short update download refused. |
| ~~**F355**~~ | ✅ **Shipped in V4.33** ([plan](plans/V4.33-the-instructions-brought-up-to-the-code.md)). CLAUDE.md and the twenty skills brought up to the code; the skill guard widened; `docs/OWNER_CHECKS.md`, the owner's list of what only a real screen can settle. |
| ~~**F387**~~ | ✅ **Shipped in V4.43** ([plan](plans/V4.43-contours-joined-whole.md)). Contours joined whole on every source: one joiner, `geometry.join_lines` (`city_ground.join` moved there), and `terrain.marching_squares` names each crossing by the grid edge it lies on, as `city_ground` does, so the old one-way `_stitch_segments` is gone. A tilted ramp's one line had come back in 25 pieces and a made-up hill's 51 lines in 1,090; now one line a level, a ring closed whole, two hills apart, and more of the levels labelled when zoomed out (16: three unlabelled levels labelled). Found by the slope and water maps ([V4.38](plans/V4.38-the-planner-sees-the-lot.md#f342--the-slope-and-water-maps-drawn-by-the-app)) | S | Low | P5 |

### AA · Found by the whole-repo review (V4.32)

*A design file somebody sends could run script in the map and read the person's files. V4.32 closed the routes found (F352, under Z above); V4.40 took away the reason script could read files at all, and found F388; V4.44 gave both pages a Content-Security-Policy. F354 is still open in the backlog.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F353**~~ | ✅ **Shipped in V4.40** ([plan](plans/V4.40-the-map-off-file.md)). The map off `file://`: served by the app's loopback server, as the 3D viewer is (`web_assets.map_url()`), with Qt's `qwebchannel.js` put in by Python (`web_page.inject_channel_script`, moved from `map3d_widget`); `allow_local_page` gone from both views. The same probe in the real widget read a temporary file by `XMLHttpRequest` and `fetch` the old way and is refused both the new way, the page's own script read as the control, on Qt WebEngine 6.7.3 and 6.11.2 (the installers' pins, as Linux wheels) and the container's. The tiles' one `fetch` is answered by Esri with CORS; the map's own files stay out of the debug log. Found F388 | M | Med | – |
| ~~**F388**~~ | ✅ **Shipped in V4.44** ([plan](plans/V4.44-a-policy-for-the-pages.md)). A Content-Security-Policy for the map and the 3D viewer, sent by the loopback server (`web_assets.policy_for`): script only from the app's files and the page's inline scripts, each named by its hash at serve time (CRLF read as LF first, as Chromium hashes), and each page reaches only the server and the hosts named for it in `_POLICY_HOSTS` (the map's three tile hosts; the viewer none). What a page is refused goes to the debug log, the host only, each kind once (`/__csp`). The legend's two `onclick` and five handlers in the viewer's chunks became listeners; styles stay inline. Every probe that frames either page runs under it. Tried on Qt WebEngine 6.7.3 and 6.11.2 (the installers') and the container's; a refused request never reached the proxy. Mended on the way: a card's photo that failed wrote *3D viewer error* over the picture. Found by [V4.40](plans/V4.40-the-map-off-file.md#what-was-left-alone) | S–M | Med | – |

### AB · The road to 9.8 for flowers (the V4.35 programme)

*Step 1 (F360) and the reference page (F361) shipped with the programme in V4.35 and never had rows. The rest of the group is open in the backlog, held by the owner until their review (20 December 2026).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F363**~~ | ✅ **Shipped in V4.41** ([plan](plans/V4.41-a-flower-has-a-back.md)). **The green parts.** A back under every head and solitary flower (`15i-backs.js`): a composite's cup of bracts, a calyx for ten genera whose petals have green sepals behind them, a neck under all; a column, a cone and a ball for *Ratibida*, *Echinacea* and *Helenium*, held to the petals' budget. Every flower on what holds it: one head to a stem tip, the rest of a spray on stalks from the stem as the body drew it, scapes from the ground. By genus in the viewer, not recorded (F364 replaces the tables when the owner says yes). Left: F389 | M | Low | P5 |

### Shipped in V5.19

*Group I, 3D fidelity: the last trees and shrubs whose crowns nobody had read, by the owner's "Do the wild landscapes and the other crude trees". [The plan](plans/V5.19-the-last-eight-shrubs.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F402**~~ | ✅ **Shipped from V5.02 to V5.19**: the [American Elm and the Bur Oak](plans/V5.02-the-elm-and-the-oak.md) (V5.02), [four conifers and three shrubs](plans/V5.16-the-mountains-conifers-and-the-walks-shrubs.md) (V5.16), [four trees and the Douglas Maple](plans/V5.17-cottonwoods-a-willow-and-two-maples.md) (V5.17), [eight shrubs of wood and mountain](plans/V5.18-eight-shrubs-of-wood-and-mountain.md) (V5.18) and [the last eight](plans/V5.19-the-last-eight-shrubs.md) (V5.19), with the Meadowsweet, the Silver Buffaloberry and the Wild Clematis, which this count had missed. Every tree, shrub and vine in the catalogue is made from its photographs. *As it stood:* **The shrubs whose crowns were never read off photographs**: 8 of the catalogue's 74 woody plants, which keep the crude body of the first 3D view and are the least real things in a yard that has one. **The American Elm and the Bur Oak, which stand in the example park, were done in [V5.02](plans/V5.02-the-elm-and-the-oak.md)** (the owner, 26 December 2026: "Rebuild elms and oak"), and **the four conifers, the Low Bilberry, the Dwarf Birch and the Silver Sagebrush in [V5.16](plans/V5.16-the-mountains-conifers-and-the-walks-shrubs.md)** (the owner, 28 December: "Do the wild landscapes and the other crude trees"), and **the last four trees, with the Douglas Maple, in [V5.17](plans/V5.17-cottonwoods-a-willow-and-two-maples.md)**. Eight shrubs of wood and mountain were done in [V5.18](plans/V5.18-eight-shrubs-of-wood-and-mountain.md). Left: **eight shrubs**, mostly of dry country (V5.19: Big Sagebrush, Black Hawthorn, Broomweed, Golden Currant, Rabbitbrush, Short-capsuled Willow, Soapweed Yucca, Winterfat). None is on the Edmonton list, and none stands in a worked example or in a wild landscape. Each wants its crown's shape, how much of it is bare trunk, how its limbs go and its leaf measured off photographs (`scripts/leaf_readings.py`), recorded in the catalogue, with a schema bump; then a row each for its branching, bark, leaves and flowers, as the V5.02 plan shows | M | Low | P5, P13 |

### Shipped in V5.15

*The owner's "Do the wild landscapes and the other crude trees" (28 December 2026), to what grows on the ground V5.14 made. [The plan](plans/V5.15-the-plants-of-the-wild-landscapes.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F501**~~ | ✅ **Shipped in V5.15** ([plan](plans/V5.15-the-plants-of-the-wild-landscapes.md)), its twenty-one grasses, sedges and flowers; the six trees and shrubs stay open under F402. *As it stood:* **The crude plants that stand in the seven wild landscapes** (Learn → Walk a wild landscape), whose ground was made real in [V5.14](plans/V5.14-the-ground-of-a-wild-landscape.md): 27 kinds with no made model, 129 of the 636 plants. **Grasses and sedges**, most of them: Bluebunch Fescue (23 plants), Foothills Rough Fescue (22), Western Fescue and Spike Trisetum (8 each), Northern Wheat Grass (7), Sideoats Grama and Lakeshore Sedge (5 each), Alpine Bluegrass (4), Porcupine Sedge (3), Tufted Tall Manna Grass (2), Sandberg Bluegrass (1). **Flowers**: Heart-leaved Arnica (5), Yellow and White Mountain Avens (5 and 2), Dotted Blazingstar and Scarlet Globemallow (4 each), Leafy Aster, Sticky and Tall Goldenrod (2 each), Drummond's Milkvetch and Woolly Cinquefoil (1 each). **Trees and shrubs** (five of F402's): Lodgepole Pine (4), Low Bilberry (3), Douglas Fir and Dwarf Birch (2 each), Silver Sagebrush and Narrow-leaf Willow (1 each). Many are kin of a plant already made, and so a row of its model (`.claude/skills/hand-models/queue.md`) | M | Low | P5, P13 |

### Shipped in V5.51

*[The plan](plans/V5.51-five-photographs-replaced.md). On the owner's "Replace the photos"; it stood in a question's row under "Waiting on the owner" and had no ID.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F593**~~ | ✅ **Shipped in V5.51** ([plan](plans/V5.51-five-photographs-replaced.md)). *As it stood:* five photographs show something else than the animal they stand for: the **Meadow Vole** (an egret with a vole in its bill), the **Masked Shrew** (a dead one on its back), **Yellow Warbler** (a chestnut-headed one of the tropics), **Western Tanager** (a downy fledgling), **Great Horned Owl** (a feather in a hand); they are on the animals' cards as well | S | Low | P5 |

### Shipped in V5.50

*[The plan](plans/V5.50-the-days-a-tree-turns.md). On "take on some more 3d work"; the town's half of a row that had no ID.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F592**~~ | ✅ **Shipped in V5.50** ([plan](plans/V5.50-the-days-a-tree-turns.md)). Siberian Larch, Littleleaf Linden, both crabapples, Green Ash and Swedish Columnar Aspen turn when dated photographs near Edmonton show them turning, as V5.46's eight did. Until then all of them were gold on 21 September and bare on 21 October | S | Low | P4 |

### Shipped in V5.49

*[The plan](plans/V5.49-the-yard-at-night.md). On "take on some more 3d work"; F591 was on no list.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F591**~~ | ✅ **Shipped in V5.49** ([plan](plans/V5.49-the-yard-at-night.md)). By night lamps are on behind some of your own house's windows, put on one after another as the sun goes down, and their light falls on the snow, the bed, the walk and a deck. Until then a house was black from end to end | S | Low | P13 |
| ~~**F119**~~ | ✅ **The rest of it shipped in V5.49** ([plan](plans/V5.49-the-yard-at-night.md)). Each of the six mammals has its own body, size and colours, runs or flies as its kind does, and the two baked models went. *As it stood:* **Mammals from data, not name tables.** One bat and one mouse stand for all of theirs, in colours picked by a word in the name. The birds' half shipped in [V5.38](plans/V5.38-birds-with-feathers.md): a row for each in `src/bird_forms.py`, with the length of its kind | M | Med | P13 |

### Shipped in V5.48

*[The plan](plans/V5.48-five-small-faults.md). Five small faults a person meets, before the app is put in front of homeowners; by the one additional agent.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F589**~~ | ✅ **Shipped in V5.48** ([plan](plans/V5.48-five-small-faults.md#delete-takes-away-what-was-clicked-f589)). The key takes the one thing that was clicked last, a plant by itself, in one undo step; what marks what is really there stays. *As it stood:* ***Delete* takes away what was clicked.** A bed clicked shows its corners, a bench and a plant answer too, and *Delete* does nothing to any of them: it takes only what *Select* or a Shift-click picked, as the guide says. A right-click removes each. A person who draws on computers will press *Delete* first. What a plan's plant would take with it (itself, its drift, the plan) wants a ruling | S | Low | P5 |
| ~~**F430**~~ | ✅ **Shipped in V5.48** ([plan](plans/V5.48-five-small-faults.md#a-plant-the-catalogue-has-lost-has-its-name-f430)). Each lost kind has its own row, with its name and "not in the catalogue". *As it stood:* **A plant the catalogue has lost has its name on the *Planted* page.** Its row reads "Plant #0 ×5", and two such kinds are one row, because that list is counted by the plant's number and every lost plant is 0 (`on_this_design_panel.set_plants_counts`). The shopping list, the bed drawings and the Overview name each since V5.11 (`design_plants.told_apart`); here the row's own actions, find and remove, go by the number too | S | Low | — |
| ~~**F422**~~ | ✅ **Shipped in V5.48** ([plan](plans/V5.48-five-small-faults.md#a-community-that-wants-wet-ground-only-where-there-is-some-f422)). By what its own plants are recorded as wanting: beside a pond, a rain garden or a swale, or where the fine heights say water gathers; else it is left out, and the plan's other plants have its place. *As it stood:* **A community that wants wet ground, only where the ground is wet.** The second *Try another* of a 200 m² yard plants the *Easy Rain Garden*, sixteen plants that want it wet, where nothing says it is. A community is picked by the goal's and the region's words in its name and description, never by whether the ground suits it ([V5.05](plans/V5.05-four-fixes-before-it-is-shared.md)) | S | Low | P9 |
| ~~**F420**~~ | ✅ **Shipped in V5.48** ([plan](plans/V5.48-five-small-faults.md#outside-edmonton-a-plans-plants-can-be-found-f420)). A name typed into the list also finds the plants that stand in the design; whether the list itself follows the pin waits on the owner. *As it stood:* **Outside Edmonton the list and the plan agree.** A plan there draws on everything native to the province (415 kinds in Alberta) and the Plants list shows Edmonton's 233, so 3 to 5 kinds of a plan cannot be found in the list | S | Low | P9 |
| ~~**F424**~~ | ✅ **Shipped in V5.48** ([plan](plans/V5.48-five-small-faults.md#an-installed-copy-stops-asking-for-what-it-cannot-read-f424)). It asks first whether it could read the heights, and sends nothing if not. *As it stood:* **An installed copy stops asking Natural Resources Canada for what it cannot read.** Outside Edmonton a plan, the 3D and the Slope page send the yard's box to its catalogue of detailed heights, and only then find that the library which reads them (`rasterio`) is not in the installers. Ask first (`hrdem.fetch_hrdem_grid`): less is sent, and nothing a person sees changes ([V5.06](plans/V5.06-the-privacy-words.md#found-on-the-way)) | S | Low | P9 |

### Shipped in V5.47

*[The plan](plans/V5.47-close-up.md). From the list of 3D work the owner was given on 31 December, on "take on some more 3d work".*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F118**~~ | ✅ **The rest of it shipped in V5.47** ([plan](plans/V5.47-close-up.md)). The insect one flies as has a shadow in its own shape on whatever lies under it. *As it stood:* **A shadow under the flyer.** A soft one on the ground under the insect one flies as, so that its height over the plants can be judged (the V3.98 review). The other half of this row, better birds, shipped in [V5.38](plans/V5.38-birds-with-feathers.md): each of the 49 has the body, the feathers and the marks of its kind | S | Low | P13 |
| ~~**F570**~~ | ✅ **Shipped in V5.47** ([plan](plans/V5.47-close-up.md)). Thirteen plants have single hairs all round their stems. *As it stood:* **Hairs on a stem that read as white dashes.** A plant made by hand has its stem's hairs painted on strips beside the stem (`handFringe`, `html/scene3d/15j-byhand.js`), and close by they are white dashes: plain on Tall Cinquefoil, Three Flowered Avens and Wild Strawberry (photographed in July and May, [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md)). Blanketflower had the same and has standing hairs since (`wool` and `stand`, `15u-daisies.js`); the same for the others, each looked at from 30 cm before and after | S | Low | P13 |
| ~~**F590**~~ | ✅ **Shipped in V5.47** ([plan](plans/V5.47-close-up.md)). An animal in the shade of a house or a tree is in the shade: until then it was lit as in the sun | S | Low | P13 |

### Shipped in V5.46

*[The plan](plans/V5.46-the-flowering-trees-of-yards.md). The second half of V5.39, on the owner's "Can you break out one additional agent
to take on another task and use our usage up (efficiently but still)", 1 January 2027.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F588**~~ | ✅ **Shipped in V5.46** ([plan](plans/V5.46-the-flowering-trees-of-yards.md)). The five, and three more: Amur Cherry, Ohio Buckeye and Laurel-leaf Willow. Each has its own body, bark, leaves, flowers and fruit through the year, from photographs of it. 85.1 % of the City's trees are drawn as what they are, where 77.2 % were, and a yard scanned before shows them at once. What is left is in the backlog. *As it stood:* **The flowering trees of Edmonton yards in 3D** (after F585): Japanese Tree Lilac (10,126 on the City's list), Schubert Chokecherry (8,394, green leaves that go purple in June), Amur Maple (7,873), European Mountain Ash (2,451) and Mayday (2,095) are still drawn as an aspen or a Pin Cherry; then Laurel-leaf Willow, Ohio Buckeye, Amur Cherry, Weeping Birch and Mugo Pine. Each is a record in `data/town_trees.json` and its rows in the viewer's tables | M | Low | P5 |

### Shipped in V5.45

*[The plan](plans/V5.45-a-soft-garden-behind-the-flower.md). The owner, asked on 20 December 2026: "focus try (depth of field in the Fly view)".*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F366**~~ | ✅ **Its first part shipped in V5.45** ([plan](plans/V5.45-a-soft-garden-behind-the-flower.md)). In Fly, as one slows down before a flower, the garden behind it goes soft and the flower stays sharp. The rest of the row stays in the backlog. *As it stood:* **Light at a flower's scale.** In the Fly door: depth of field, shadow and occlusion at a petal's size, a tone curve that keeps hot colours. Lifts every flower at once. Behind the adaptive quality; the owner measures the frame rate before it is the default | L | High | P5, P13 |

### Shipped in V5.44

*[The plan](plans/V5.44-flowers-that-move-in-the-wind.md). From the list of 3D work the owner was given on 31 December: "**Movement:** flowers nodding in the
wind", on their "And when you finish take on some more 3d work".*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F367**~~ | ✅ **Shipped in V5.44** ([plan](plans/V5.44-flowers-that-move-in-the-wind.md)). Everything that grows leans and nods in the one wind that is recorded for the site: near and from afar, leaf, stem, flower and berry together, and the wild grass with them, in gusts that cross the yard. Not done: a petal that flutters by itself. *As it stood:* **Flowers that move.** A flower nods on its stem in the site's wind, a petal flutters | S | Low | P4, P13 |

### Shipped in V5.43

*[The plan](plans/V5.43-the-years-and-the-seasons-pass.md). A tester of V3.67: "The timelapse feature works only in bee mode and should work from a landscape view
too even in basic mode."*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F284**~~ | ✅ **Shipped in V5.43** ([plan](plans/V5.43-the-years-and-the-seasons-pass.md)). "▶ Play the years" ends the *When* list and "▶ Play the seasons" the *Season* list, in Look, Walk and Fly; a small player at the foot of the picture holds it, goes on and stops it; the view stays one's own; one month melts into the next. *As it stood:* **The years passing, in every view**: a play button on When and Season | S–M | Low | P4 |

### Shipped in V5.42

*[The plan](plans/V5.42-a-deck-at-its-own-height.md). The owner's note of 17 December 2026: "I want the platform to be raised".*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F344**~~ | ✅ **Shipped in V5.42** ([plan](plans/V5.42-a-deck-at-its-own-height.md)). *How high*, asked of a *Deck* by the steps up to it, one to seven. From two on it is built in 3D: a level floor on posts, stairs to the path that comes to it, a railing where the drop is over 0.6 m, and a glass door out to it in your own house. *As it stood:* **A deck can be raised.** The park's overlook, which raised it, left the park on 18 December (V4.28); the feature stands for any deck. The park's overlook is a deck, drawn as boards on the ground: the design records no deck height, so `02d-kinds.js` draws none (P9). A height on the deck kind, as a raised bed has `raised_cm` (the Yard palette's option, one stated default): in the 3D on posts with a fascia, a railing past a stated height, and the walker stepping up onto it as onto a raised bed's soil (`siteRiseAt`). The park's overlook raised at the top of the bank | M | Low | P13 |

### Shipped in V5.41

*[The plan](plans/V5.41-birds-where-one-can-see-them.md). Out of the faults that V5.38 wrote down about its own birds.*

| Item | What became of it |
|---|---|
| ~~**F582: a duck and a goose swim on a pond one draws**~~ | ✅ **Shipped in V5.41**: where a round of open water lies that is three times as wide as they are long, clear of the shores, the islands, the stones and the plants that rise out of it, and two on one pond clear of each other. *As it stood*: "They swim only on a pond that was *placed*, which only an old design can have: since V3.72 a pond is drawn, and there they walk beside the plant they came for. `_nearest_pond` (`src/bird_body_plan.py`) reads `scene["structures"]` alone; `scene_site.pond_rings` has the drawn ones. Seen in V5.38" |
| ~~**F584: a bird sits where one can see it**~~ | ✅ **Shipped in V5.41**: on the end of a real shoot of its plant, on a trunk, on the top or on the highest flower, and on the ground where the plant is too low to sit in; the eye that is sent to it by its name comes to its side; and it comes down where it then sits |

### Shipped in V5.40

*[The plan](plans/V5.40-the-walk-to-the-front-door.md). On the owner's "Start on the house" (1 January 2027,
[word for word](feedback/2027-01-01-start-on-the-house.txt)): what was left of the house.*

| Item | What became of it |
|---|---|
| ~~**F586: the walk to the front door**~~ | ✅ **Shipped in V5.40**: a path of concrete, its slabs cut square to each stretch; the walk the scan guesses, offered beside the driveway; and a neighbour's in 3D, where a garage, a porch or an entry says where it runs. It was the last of *What stands on an Edmonton lot*, whose row is closed. *As it stood*: "a path's surface can be anything but concrete, which is what the walk from the front door to the sidewalk is of, and the scan could offer that walk as it offers the driveway (the front door is known by the same rule)" |

### Shipped in V5.37

*[The plan](plans/V5.37-a-driveway.md). On the owner's "Start on the house" (1 January 2027,
[word for word](feedback/2027-01-01-start-on-the-house.txt)): the last of its four things.*

| Item | What became of it |
|---|---|
| ~~**F581: a driveway**~~ | ✅ **Shipped in V5.37**: a kind of its own in the Yard list, which a plan and the app's own beds keep off and rain runs off; in 3D in slabs of concrete or in asphalt, going on over the sidewalk to the road; a garage door where it meets a wall; and offered by *Scan this area*, as a guess, where a garage door looks at a street or a lane. *As it stood*, in *What stands on an Edmonton lot* (use test, December 2026): "No driveway, no concrete path, no garage door in 3D, no front door unless you know to place one". The concrete path is what is left of that |

### Shipped in V5.36

*[The plan](plans/V5.36-a-garage-a-porch-and-a-front-door.md). On the owner's "Start on the house" (1 January 2027,
[word for word](feedback/2027-01-01-start-on-the-house.txt)).*

| Item | What became of it |
|---|---|
| ~~**F579: a garage or a porch one storey high**~~ | ✅ **Shipped in V5.36.** The scan reads up to three low parts of a house off the City's heights, each with its own roof, and keeps them on the building; what is drawn of it and what casts a shade goes by them. On the eight blocks 193 buildings have one. What the survey cannot tell apart (a steep bungalow roof, a strip three cells deep, a roof no four walls fit) leaves the house whole. *As it stood:* **F579. A garage or a porch one storey high** stands as high as the two-storey house behind it, in 3D: a scan keeps one height for a building. The survey has the heights to tell the parts apart (`lidar_features.measure`), and `src/scene_roofs.py` already roofs a house part by part. **How many** (1 January 2027: 411 houses on eight blocks of Edmonton, each outline cut into its rectangles by `scene_roofs.squared`, each part's top in the City's heights against the height recorded for the whole): 161 have a part 1.8 m or more lower, by 3.2 m at the median and a fifth of the house's ground; 111 have one 2.5 m or more lower, 101 of the 258 houses in five newer suburbs and 10 of the 153 in three older neighbourhoods |
| **F580: a garage door, a front door and a porch** | ✅ **Shipped in V5.36**, by one rule tried over satellite pictures of the same blocks, where the driveways show. *As it stood*, in *What stands on an Edmonton lot*: "a front door offered with the house", and "no garage door on a house with its garage in front, in 3D". It is not offered: it is there, as the windows are, and a door somebody places wins |

### Shipped in V5.35

*[The plan](plans/V5.35-the-evening-in-a-far-bed.md). On the owner's "when you finish take on some more 3d work" (1 January 2027,
[word for word](feedback/2027-01-01-shrink-them-up-close.txt)). It was on no list: it was seen while V5.34's grasses were looked at.*

| What | What became of it |
|---|---|
| **F577: a far bed in the evening** | ✅ **Shipped in V5.35.** Past five metres a plant made by hand asked once, at its top, whether the sun reached it, so in low sun a whole bed was bright green down to the soil. It is asked at eight places about each corner of its picture now. With it: its own shade from the sky, and a gleam that is a spread of leaves' and not one mean leaf's, of those alone that have the sun and the eye on one side of them. A frame is no dearer |

### Shipped in V5.34

*[The plan](plans/V5.34-grass-that-bends.md). On the owner's "when you finish take on some more 3d work" (1 January 2027,
[word for word](feedback/2027-01-01-shrink-them-up-close.txt)), from the list they had been given. Cut to what is left of them: F266
and F369.*

| What | What became of it |
|---|---|
| ~~**Eight grasses that stand too straight**~~ (of F369) | ✅ **Shipped in V5.34.** Letting the blades bend was the smaller half: the tufts sank and had a V of nothing in their middle, so each grass was brought back to the height its photographs and the owner's eye had given it, and the blades of the middle go every way. The switch for the fault is gone from the kit, and three wheatgrasses made since lost nine dead blades that pointed up. *As it stood:* the eight grasses made before V4.88, whose tufts stand straight by a fault of the kit found since (`hang: true` lets a blade bend, [V4.88](plans/V4.88-grasses-sedges-and-rushes.md); each would need looking at again, for the owner has seen them as they are) |
| ~~**No two plants of a kind the same**~~ (of F266) | ✅ **Shipped in V5.34.** Each was turned already, by where it stands. By the same it has a green of its own now, and one made by hand a height and a width. *As it stood:* each plant turned and tinted a little, its drawn size within ±5 % (so the size a card states is the size drawn) |

### Shipped in V5.33

*[The plan](plans/V5.33-small-things-in-the-3d.md). On the owner's "when you finish take on some more 3d work" (1 January 2027,
[word for word](feedback/2027-01-01-shrink-them-up-close.txt)), from the list they had been given.*

| What | What became of it |
|---|---|
| ~~**Small things in the 3D**~~ | ✅ **Shipped in V5.33** (F573 to F576), all four. Two were not what the row says: the climber stood up to the crown of an old tree over its head, and not by itself; and the pale line was no bee's round but the way from where an insect had waited, not drawn, to its first flower, and the way of a bird that jumped. Most birds did, by up to two metres. *As it stood:* **Small things in the 3D**: the note for a slow computer stays after Lifelike has been chosen in spite of it; W held in Fly goes on past the garden; drawn slowly, a bee's trail is a straight pale line from plant to plant; a climber with nothing to climb (a Twining Honeysuckle put in a bed by a plan) stands 2.5 m up in the air by itself, where a real one sprawls |

### Shipped in V5.32

*[The plan](plans/V5.32-beds-that-look-full.md). On the owner's "when you finish take on some more 3d work" (1 January 2027,
[word for word](feedback/2027-01-01-shrink-them-up-close.txt)), from the head of the list they had been given.*

| What | What became of it |
|---|---|
| ~~**Mats knit together in 3D**~~ | ✅ **Shipped in V5.32** (F572), and not for mats alone: each of 72 kinds that creep, run or seed themselves stands as a patch of itself, in as many shoots as its model needs to hide its ground. It was not the model's to do: a shoot made into the model would have had to stand in its light body too, which has a budget. *As it stood:* **Mats knit together in 3D** (Wild Strawberry, Field Chickweed): in the fifth summer they stand as separate tufts, and a bed the plan calls 70% covered looks half bare. A plant's model, and not the plan |
| ~~**F564: the crack between two beds in 3D**~~ | ✅ **Shipped in V5.32.** The gaps were filled already (F403, V4.94), but with pieces that lay on the land as surveyed, under the ground of the yard where beds are heaped. They lie as high as the beds now, and no soil goes past its line. *As it stood:* **F564: the crack between two beds in 3D** (V5.26). Both example parks have strips about 4 cm wide between their beds and paths that lie in no area, and where two heaped beds meet, the pale ground of outside the yard shows through as a hard-edged patch: plain from a hand's height, hardly there from standing. A bed's soil painted 5 cm past its line, over the lawn and under the paths, closes nearly all of them ([measured](plans/V5.26-fruit-trees-away-from-the-fire.md#f564-the-crack-between-two-beds)) |
| ~~**F35, the rest**~~ | ✅ **Had shipped in V5.25** as F556 and was not struck off: a place where a young one would stand on paving, in water, under a roof or in the mown lawn is left out (`SEEDBED`, `html/scene3d/02d-kinds.js`). The shoots of V5.32 ask it too. *As it stood:* **A colony that knows what it stands on.** A spreading plant's young are set round it in a spiral as the years go by (`spreadPlacements`, `html/scene3d/04-quality.js`), and nothing asks what is there already. At year 10, in the owner's walk of the flowers, 9 of the 32 stand on the flagstone path; and two of a coltsfoot's planted beside a pond stand in the water. Each should take the next place in its spiral, or none, where there is water, paving or a building. Found by [V5.01](plans/V5.01-the-last-eighteen.md#how-it-was-checked) and left alone: that file was another session's at the time |

### Shipped in V5.31

*[The plan](plans/V5.31-life-size-up-close.md). From* Waiting on the owner*, on the owner's "Shrink them up close" (1 January
2027, [word for word](feedback/2027-01-01-shrink-them-up-close.txt)).*

| What | What became of it |
|---|---|
| ~~**How large an insect is drawn in 3D**~~ | ✅ **Shipped in V5.31** (F571), the second of the two ways. *As it stood:* **How large an insect is drawn in 3D.** Each is drawn larger than it is so that it can be seen from a path: a bee about three times, a gall wasp thirteen, and its name says so. Since [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md) they sit on the flowers, so close by a bee is as large as a violet. **Two ways** ([both, side by side](plans/V5.30/how-large.jpg)): leave it, or let each shrink to life size as you come near. Recommended: the second, with the smallest stopping at about a centimetre, for at life size a lady beetle is a red dot from 25 cm away. It would change the line that says how many times larger one is shown |
| ~~**The server's tests have an hour**~~ | ✅ **Shipped in V5.31**: 90 minutes, after a run of 56 whose machine was slow. Two jobs side by side would also halve the wait, and is not done. *As it stood:* **The server's tests have an hour, and have needed 59 and a half minutes of it** (V5.12; 51 for V5.20's second push, 27 on a quick machine): `timeout-minutes: 60` in `.github/workflows/tests.yml`. Over it the run is cut off and reads as red, with no test at fault. Two jobs side by side, the slow tier in one of them, or 90 minutes; not as the last commit of a push |

### Shipped in V5.30

*[The plan](plans/V5.30-insects-with-bodies-of-their-own.md). On the owner's "when you are done start on improving the insects"
(31 December 2026, [word for word](feedback/2026-12-31-go-ahead-with-the-beds.txt)). F568 (an insect sits on the flower it visits,
and a click on its name takes you to it) and F569 (the animals go round a house) came with it and were never in the backlog. Cut to
what is left of them: F107, F118 and F172.*

| What | What became of it |
|---|---|
| ~~**F173**~~ | ✅ **Shipped in V5.30.** Not only the five kinds that borrowed a model, and not in Blender: each of the 1,085 insects has the body, the colours and the length of its genus, 94 bodies in 670 looks, built by the viewer from what `src/insect_forms.py` and `src/lep_looks.py` say. Eleven that were drawn as the wrong kind of insect are drawn as what they are. *As it stood:* **Insect body plans.** A wasp, a true bug, an ant, a grasshopper, a moth at rest; V2.88 put these on the nearest model and flagged them `interim`. Reaches 92 wasps and sawflies, 33 bugs, 6 ants, 7 grasshoppers and 189 moths |
| ~~**F114**~~ | ✅ **Shipped in V5.30**, as paint and not as geometry: a butterfly's and a moth's wings are painted mark by mark, eyespots and bands among them, above and below (`html/scene3d/06ca-lepwings.js`). *As it stood:* **Wing patterns as geometry**: eyespots and bands, deferred from F84. Written and removed once (the marks would not render, a coplanar ordering problem); the data, vocabulary and bench are in place |

### Shipped in V5.29

*[The plan](plans/V5.29-a-plan-lays-its-own-beds.md). From* Waiting on the owner*, on the owner's "Go ahead with this" (31 December
2026, [word for word](feedback/2026-12-31-go-ahead-with-the-beds.txt)).*

| What | What became of it |
|---|---|
| ~~**Should a plan lay its own beds when none are drawn?**~~ | ✅ **F567, shipped in V5.29.** Asked for new beds, *Plan my yard* lays some and shows them on the map before anything is kept. **Not** drawn round the plan's own groups, as the row recommended: tried on four real lots, a line round those groups took in two thirds of the yard in up to nine pieces, so the beds are laid first and planted. *As it stood:* Without one the plants stand in the lawn and read as weeds, in 3D and on the ground; with one the same plan is a garden. Since V5.13 the plan window says so and offers to draw one (F451). Recommended: yes, the plan's own groups drawn as beds, shown before they are kept ([report](USE_TEST_2026-12.md#what-matters-most)) |

### Shipped in V5.28

*[The plan](plans/V5.28-say-it-shorter.md). F566 (the whole app said shorter, and a word limit on every page) came with the
owner's note of 31 December; it was never in the backlog.*

### Shipped in V5.27

*[The plan](plans/V5.27-which-flowers-are-lit.md). F565 (in Fly, all of an insect's flowers lit, one of each kind, or none) came with the owner's note of
30 December 2026 and had no row.*

### Shipped in V5.26

*[The plan](plans/V5.26-fruit-trees-away-from-the-fire.md). F561 (the second example park's fruit trees, away from the fire and clear of the pergola) came with the
owner's note of 30 December 2026 and had no row; F563 (the far ground in 3D, smooth) was found in its first picture. F562, found
on the way, waits on the owner.*

### Shipped in V5.25

*[The plan](plans/V5.25-the-five-changes.md). The owner's "Make all five changes" (30 December 2026) answered four of V5.24's six questions and the wood chips' row, and F551 came with them.
F552 to F558 had no rows.*

| Job | What was left |
|---|---|
| ~~**Which plants spread (F246, F542)**~~ | ✅ **Shipped in V5.25** ([plan](plans/V5.25-the-five-changes.md)): the 77 say so, in the filter, on their pages and on the website. *As it stood:* **Record which plants spread? Looked up, and ready for a yes** (F542, V5.24: [the list, with what each source says](plans/V5.24/spread.md)). *Leave out plants known to spread* is ticked from the start and 16 of 424 plants have anything recorded, so in 48 test plans 1,979 of 7,129 plants are ones the sources call spreaders (Field Chickweed, Gumweed, Wild Raspberry, Fireweed, the goldenrods that run). With the list there are none, and a plan keeps 24 kinds (25 now), 67 % of its ground covered (68 %) and its price, but for a plan with *Food for people*, which can come to twice what the window said (F551 first, or with it). 45 plants would be left out while the box is ticked, 29 kept with more room, 3 recorded as staying put. **Recommended: yes.** The two closest calls, both kept: the Many-flowered Aster and the Stiff Goldenrod F246, F542 **And the job's own row:** **F246 the spread review** Looked up in V5.24 (F542) and waiting for the owner's yes, in the table at the top. **Before the app is shown to gardeners** |
| ~~**Six questions about facts**~~ | ✅ **Shipped in V5.25** ([plan](plans/V5.25-the-five-changes.md)): 1, 2, 4 and 6 (F552, F553, F554, F555); 3 and 5 stay open. *As it stood:* **Six questions about facts** (V5.24, [each with its sources](plans/V5.24-facts-with-a-source.md#what-is-left-and-whose-it-is)). 1. Take out the 12 links between a plant and an animal that no source was found for? Recommended: yes. 2. **Chokecherry and Pin Cherry say "Low poison risk to people"**, and the USDA reports deaths of children who chewed the leaves or swallowed the stones: keep "low", since the fruit is eaten, and have the page name the leaves, twigs and stones? Recommended: yes. 3. The six arnicas for people, "low" or "poisonous" (the grave warnings are about the European plant)? Recommended: low. 4. Nineteen plants we list for Alberta alone are native in Saskatchewan too: say so? Recommended: yes. 5. The newer rain figures, 1991 to 2020 (423 mm a year, not 456), once the official table can be read? Recommended: yes. 6. Bought wood chips at the suppliers' price, about $55 to $92 a m³ before delivery, where the app says $35 to $75 delivered? Recommended: yes F248, F526 |
| ~~**The price of wood chips (F555)**~~ | ✅ **Shipped in V5.25** ([plan](plans/V5.25-the-five-changes.md)): $55 to $92 a m³ from the yards, bringing them said apart. *As it stood:* **The price of wood chips** (found by V5.22, [plan](plans/V5.22-gravel-and-what-a-path-costs.md#what-is-left-alone)). The app says $35 to 75 a m³, delivered. The same Edmonton yards whose gravel prices it now uses ask $42 to 69 a cubic yard for wood mulch, which is $55 to 92 a m³ before anybody brings it (read through a search engine's summaries). So where gravel and chips stand side by side, chips look cheaper than they are when bought. Recommended: the yards' price, with delivery said apart as gravel's is, and "often free" left as it is, for an arborist's chips still are. It is a number people already see V5.22, `src/sourcing.py` |
| ~~**"Food for people" and *Try another*, half planted (F551)**~~ | ✅ **Shipped in V5.25** ([plan](plans/V5.25-the-five-changes.md)): the cause was the rule for junipers beside saskatoons, which came last and was not filled in after. *As it stood:* **F551: "Food for people" and *Try another*, half planted.** Found while measuring V5.24, and older than it. With *Food for people* ticked, the second plan of a back yard of 80 to 106 m² has 74 to 86 plants where the window said 190 to 240, and covers 47 to 53 % of the bed where it aims for 70; the first plan covers its 70 % with 189. Nothing on the plan says that it came out thin. **And the window's own figures are loosest for these plans**, since they are worked out for flowers and a rose or a blueberry is wider and dearer: of 24 first plans, 0.61 to 1.17 of the plants said and 0.67 to 1.38 of the price (0.62 to 1.60 and 0.66 to 1.97 once the spread list is in). The first thing to look at is what *Try another* does to the few kinds that berries leave to fill with (`plan_layers.pick`, the fill of F447) S Med P13 |
| ~~**What spreads has all of its spread in its first summer (F559)**~~ | ✅ **Shipped in V5.25** ([plan](plans/V5.25-the-five-changes.md)): the widening begins with the second summer, on the map and in 3D. *As it stood:* **What spreads has all of its spread in its first summer**, where it is grown in one: Blanketflower, the two strawberries, Canada Goldenrod and Wild Mint. On the map under *Over time*, and in 3D, a Blanketflower put in this spring is already 1.6 times as wide as a grown one, and its neighbours are dots. Seedlings and runners come up the year after: the widening should begin with the second summer (`scene3d.spread_scale_factor`, read by both) |

### Shipped in V5.24

*[The plan](plans/V5.24-facts-with-a-source.md). F539, F540, F541, F543 to F548 and F550 came with the owner's note of 30 December 2026 ("Also look at data jobs
left to do, like facts that need verification or a source") and had no rows; F541 took most of F248's, F543 the second of the use test's three figures, and F545 the plants' half of F257's.
F547 is the page that counts what is left, F549 its row.*

| Job | What was left |
|---|---|
| ~~**F385 Highbush Cranberry's native name**~~ | ✅ **Shipped in V5.24** ([plan](plans/V5.24-facts-with-a-source.md#the-highbush-cranberry-f385)): *Viburnum opulus* var. *americanum*. *As it stood:* The owner said yes (V4.39) to filing it as the native variety, not plain *Viburnum opulus*, which the European shrub shares. `rename_taxon.py` clears nativity until VASCAN answers for the variety's name, which a cloud session could not reach: run the steps in [the V4.39 plan](plans/V4.39-seventeen-not-native-here.md#f385--highbush-cranberrys-name-held) on a machine that can |

### Shipped in V5.23

*[The plan](plans/V5.23-the-second-parks-beds-closer.md). F538 (the second example park's beds in the ground, closer together) came with the owner's note
of 30 December 2026 and had no row.*

### Shipped in V5.22

*[The plan](plans/V5.22-gravel-and-what-a-path-costs.md). F534 (what a gravel path costs), F535 (the 3D's insects, on or off) and F537 (nothing paved in the
second example park, and a patio that can be gravel) came with the owner's notes of 30 December 2026 and had no rows.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F526**~~ | ✅ **Shipped in V5.22** ([plan](plans/V5.22-gravel-and-what-a-path-costs.md)). Gravel as a mulch of its own ([the owner's question](feedback/2026-12-29-gravel-mulch.txt)). Mulch means wood chips in every place that says it (`site_prep`, `sourcing.mulch_cost`, the Overview's cost, the printed plan, `maintenance_calendar`); gravel is a path's surface and nothing else. **What a choice would carry**: its own look on the map and in 3D (the ground is made already, for paths: `02g-ground.js`), its own depth, volume and price (an Edmonton one is to be found), no topping up every two or three years, but leaves and litter lifted off it in spring, since what rots in it feeds weeds; and *Plan My Yard* planting it by the rule for dry ground, as it does a rock garden. **Where each belongs**: gravel on dry sunny ground, whose plants like a dry crown and do well in it ([Wild Ones Front Range](https://frontrange.wildones.org/mulch-for-your-colorado-native-plant-garden/), 5 to 8 cm of sharp gravel; [Epping's gravel gardens](https://eauclaire.extension.wisc.edu/files/2022/02/Gravel-Gardens-Gardens-that-Rock-Jeff-Epping.pdf) are 10 to 13 cm deep), fine gravel holding weeds and evaporation as well as chips do ([Colorado State](https://extension.colostate.edu/resource/mulching)); wood chips under trees and shrubs, in shade and on moist ground. Ground-nesting bees get through neither when it is thick ([Utah State](https://extension.usu.edu/planthealth/research/gardening-for-native-bees)), so the step that leaves some ground bare stays. **A fault it would mend**: a rock garden of 20 m² is told to buy 1.0 to 1.6 m³ of wood chips, $35 to $120; and what a gravel or a wood-chip path takes is counted nowhere. All read through a search engine's summary, not at the pages | M | Low | P4 |

### Shipped in V5.13

*The owner, 28 December 2026: "A true use test by you before I reach out to humans to use it." What the test found
broken had no rows and is told in [the plan](plans/V5.13-a-use-test-and-the-rain.md) and in [the report](USE_TEST_2026-12.md);
these three had.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F504**~~ | ✅ **Shipped in V5.13** ([plan](plans/V5.13-a-use-test-and-the-rain.md)). The Wind page in words, as the Slope page has had them since F458: how much of the strong wind reaches the front and the back, which end it comes in at, and on which sides a hedge would help (`src/yard_wind.py`). It goes by the winds of 20 km/h and over and not by the commonest, which for half the yards was a light southerly; the dial has north at its top (`src/compass_dial.py`). Where the snow will lie is still to say, and stays in the backlog | M | Low | P5, P9 |
| ~~**F386**~~ | ✅ **Shipped in V5.13** ([plan](plans/V5.13-a-use-test-and-the-rain.md)). The fine heights stand on the City's bare ground too: the downspouts' water, Plan My Yard's wet and dry ground and the 3D's read what the Slope page reads (`city_ground.elevation_grid`, through `site_heights.fine_grid`). Seen on a lot at the top of a ravine, where the page's water ran to the street and a downspout's over the neighbour's line. On 40 random house lots 112 of 160 downspouts send their water another way than the contours had said; the contours are older than the newer suburbs, by up to 1.6 m of ground. A yard dug up for building when the survey was flown falls back to them, and says so | M | Med | P9 |
| ~~**F458**~~ | ✅ **Shipped in V5.13** ([plan](plans/V5.13-a-use-test-and-the-rain.md)). The Slope page answers the question people ask: which way the front and the back fall, how steeply, and whether the ground beside the house falls toward it, in a sentence each, with a key to the picture's colours (`src/yard_slope.py`, `src/slope_page.py`) | M | Low | P5 |

### Shipped in V5.12

*The owner's "You can add pics to the yard list but I want the features to be improved in realism aiming for that 9.8/10 standard. Then the new visuals can be used for the pictures." [The plan](plans/V5.12-the-yards-things-made-real.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F431**~~ | ✅ **Shipped in V5.12** ([plan](plans/V5.12-the-yards-things-made-real.md)). The things in a yard made real in 3D: what is set down (a bee hotel, a snag, a barrel, a bench, a door) as models of how each is put together; dips, mounds and heaped beds; laid stone and a deck's boards; grass that stands; shingles, lapped boards and glass on your own house. Marked before and after by readers who had built none of it, and the plan says what still falls short of 9.8 | XL | Med | P13, P9 |
| ~~**F414**~~ | ✅ **Shipped in V5.12** ([plan](plans/V5.12-the-yards-things-made-real.md#the-pictures-f414)) for *Yard*: each thing's picture beside its name, taken from the 3D itself, and under a closed heading the pictures of what is in it. The soil's filter keeps the row in the backlog | S | Low | P5, P13 |
| ~~**F432**~~ | ✅ **Shipped in V5.12** ([plan](plans/V5.12-the-yards-things-made-real.md)). A rock garden keeps its rocks once it is planted | S | Low | P1 |

### Shipped in V5.11

*Group AD, before the app is shared: the printed plan and the aspen's photograph, by the owner's "Printed plan & aspen". [The plan](plans/V5.11-a-plan-to-read-outdoors.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F415**~~ | ✅ **Shipped in V5.11** ([plan](plans/V5.11-a-plan-to-read-outdoors.md)). A printed plan to read outdoors: no type under 9 points, the yard drawn on the first page, a card with its photograph for each plant to buy, and every bed drawn large on its own with its edge, a grid of metres from its corner and each plant's number (`src/planting_places.py`). The photographs it needs are fetched as it is printed | M | Low | P11 |
| ~~**F427**~~ | ✅ **Shipped in V5.11** ([plan](plans/V5.11-a-plan-to-read-outdoors.md#the-aspen-f427)). The Trembling Aspen is shown by its round leaves, its catkins second | S | Low | P13 |

### Shipped in V5.10

*Group AD, before the app is shared: photographs in the Placement tab's lists, by the owner's "Add the photos". [The plan](plans/V5.10-the-lists-in-photographs.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F414**~~ | ✅ **Shipped in V5.10** ([plan](plans/V5.10-the-lists-in-photographs.md)) for *Plants* and *Communities*. A plant's row is its photograph in its kind's colour, its name, its kind in a word and its Latin name; a community's is its name over a photograph of every plant in it; both lists and a community's page say whose the photographs are. *Yard* and the soil's filter keep the row in the backlog | L | Med | P5, P13 |
| ~~**F418**~~ | ✅ **Shipped in V5.10** ([plan](plans/V5.10-the-lists-in-photographs.md#the-community-builder)): the Community Builder's controls no longer stand over its own grid | S | Low | P5 |

### Shipped in V5.09

*Group AD, before the app is shared: the seven small fixes left after V5.06, by the owner's "Make the seven fixes". [The plan](plans/V5.09-seven-small-fixes.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F416**~~ | ✅ **Shipped in V5.09** ([plan](plans/V5.09-seven-small-fixes.md)). Opening a design changes nothing. Its own pin comes back quietly, one function fills the pages of a design just opened (`src/opened_design.py`), what an outside service said is kept and not asked for again (`site_fetch.kept`), and a pin that moves or goes takes its readings with it (`site_data_flow.forget`) | S | Low | — |
| ~~**F417**~~ | ✅ **Shipped in V5.09** ([plan](plans/V5.09-seven-small-fixes.md)). *Draw a bed* starts the drawing, as do the Overview's buttons that say *Draw*; the bottom line says how to finish | S | Low | P11 |
| ~~**F418**~~ | ✅ **Shipped in V5.09** ([plan](plans/V5.09-seven-small-fixes.md)). The words that named what is gone or read as a machine's: the failed search's button, a bottom line that is silent until it has something to say (`src/status_line.py`), the map's labels, *Outline* for *Boundary*, one name for the printed plan and one way to say a price, a PDF that is open elsewhere, boxes wide enough to type in, whole hints, and an uninstaller that says the designs stay; then the ready-made communities' own words (thirteen named a plant they do not hold), and a test that every sentence that points somewhere points at something there. Left: what wants a design and not a word, on its row in the backlog | M | Low | P5 |
| ~~**F421**~~ | ✅ **Shipped in V5.09** ([plan](plans/V5.09-seven-small-fixes.md)). The first quiz asks when plants flower, which needs no photograph, about the plants native around Edmonton; the first lesson is about a walk as it grows. The line that says why there is no quiz wraps | S | Low | — |
| ~~**F423**~~ | ✅ **Shipped in V5.09** ([plan](plans/V5.09-seven-small-fixes.md)). The rest of it: Open-Meteo for the height of the ground and Esri's satellite photos for a scan, in the privacy words and every copy (the owner's yes, recorded in [the note](feedback/2026-12-27-make-the-seven-fixes.txt)) | S | Low | P9 |
| ~~**F425**~~ | ✅ **Shipped in V5.09** ([plan](plans/V5.09-seven-small-fixes.md)). Every list of parts to eat says to check with a book or a person first, and a plant rated highly poisonous to people lists none (`poison_words.edible_words`); no record changed | S | Low | P9 |
| ~~**F426**~~ | ✅ **Shipped in V5.09** ([plan](plans/V5.09-seven-small-fixes.md)). The Design tab's six page names whole: Qt cut them by the bar's font and drew them in the tabs'. Where a strip is too narrow the longest gives way first (`fill_tab_widget.shared_out`) | S | Low | — |

### Shipped in V5.08

*The owner's yes to the question V5.07 ended on: "Correct nine colours". [The plan](plans/V5.08-nine-more-colours.md).*

| Row | What shipped |
|---|---|
| ~~**Nine more colours to correct, or not**~~ (from *Waiting on the owner*) | ✅ All nine corrected in the catalogue. **Flowers:** the Western Canada Violet white then pink, the Common Alumroot yellow-green then red, the Bracted Honeysuckle yellow then red, the Tall Cinquefoil cream then white, the Creeping Spikerush cream. **Fruit:** the Black Hawthorn's black, the Rough-fruited Fairy Bells' orange-red, the Strawberry Spinach's crimson, the Creeping Juniper's pale blue. *As it stood:* **Nine more colours to correct, or not** ([measured in V5.07](plans/V5.07-five-colours-from-their-photographs.md#nine-more-measured-and-not-changed); a sheet of them went to you that day). **Flowers:** Western Canada Violet, recorded pink (white, as your note says; some flushed pink), Common Alumroot, red (yellow-green with a red tip, as your note says), Bracted Honeysuckle, red (yellow, in red bracts), Tall Cinquefoil, yellow (cream-white with a yellow middle), Creeping Spikerush, red (cream and green, then brown; it shows on its 3D card alone [not so: in the 3D's *In this garden* and its small sign too]). A search for white flowers misses the first and the fourth. **Fruit:** Black Hawthorn, red (black), and three with none recorded: Rough-fruited Fairy Bells (orange, then red), Strawberry Spinach (crimson), Creeping Juniper (blue under a white bloom). **The other flowers in the rows below are in the group you answered in October, and mostly fit the photographs you answered from**: they want a shade of their own in place of their group's one, and no other group |
| **F373** (part) | A colour for the last three of the region's natives with a fleshy fruit that colours as it ripens and none recorded: the Rough-fruited Fairy Bells, the Strawberry Spinach and the Creeping Juniper. The row in the backlog is cut to what is left |

### Shipped in V5.07

*The owner's yes to the question V5.01 ended on: "Correct the colours". [The plan](plans/V5.07-five-colours-from-their-photographs.md).*

| Row | What shipped |
|---|---|
| ~~**The last eighteen's five colours**~~ (from *Waiting on the owner*) | ✅ All five corrected in the catalogue: the Saline Shooting Star magenta, the Northern Gentian lilac-violet and purple first, the Wild Sarsaparilla's berries purple-black, the Water Arum's red, the Bastard Toadflax's fruit chestnut. *As it stood:* **What the catalogue records of three of the last eighteen that their photographs do not show** ([the list](plans/V5.01-the-last-eighteen.md#where-the-catalogue-and-the-photographs-disagree)). **The Saline Shooting Star's and the Northern Gentian's flowers** are both recorded the same pink: the photographs' are magenta to violet, and violet. **No fruit colour** is recorded for the Wild Sarsaparilla (purple-black berries), the Water Arum (red) or the Bastard Toadflax (green, then brown). The models use the photographs', and none was changed |
| **F373** (part) | Three of the berries nobody had recorded: the Wild Sarsaparilla's, the Water Arum's and the Bastard Toadflax's. The row in the backlog is cut to what is left |

### Shipped in V5.06

*Group AD, before the app is shared: the words V5.05 drafted, approved the same day. [The plan](plans/V5.06-the-privacy-words.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F423**~~ | ✅ **Shipped in V5.06** ([plan](plans/V5.06-the-privacy-words.md)). The privacy words the owner approved, the same in *About*, *Where This Data Came From*, the README, the guide and the download page: `services.PRIVACY`, its copies held to it by `tests/test_public_pages.py`, a new service held to the words and the words to the owner's own note by `tests/test_services.py`; seven lines of the list of services mended. Left: two names the words leave out, the owner's to add | S | Low | P9 |

### Shipped in V5.05

*Group AD, before the app is shared (the V5.04 review); the rest of it is open in the backlog. [The plan](plans/V5.05-four-fixes-before-it-is-shared.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F410**~~ | ✅ **Shipped in V5.05** ([plan](plans/V5.05-four-fixes-before-it-is-shared.md)). No plan full of a poisonous plant. Plan My Yard leaves out what is rated highly poisonous to people, wherever the pin is, at every step that picks a plant; every *leave out* box now holds inside a community too, which it had never done; a chosen Monarch keeps its milkweed; and a plan and its printout name what is poisonous (`src/plan_leaves_out.py`, `src/poison_words.py`). 33 of 35 plans of V5.04's held something refused, none now. A printed plan too long for its sheet, and its map's key, go on to another: the example park's had stopped at 75 of 106 kinds. Left: the spread of the twenty whose own notes say it, which is F246's | M | Low | P9, P13 |
| ~~**F411**~~ | ✅ **Shipped in V5.05** ([plan](plans/V5.05-four-fixes-before-it-is-shared.md)). The price first said is the plan's. `plan_cover.estimate` measured again on 141 plans, to the planner's own ceiling of 300: half the plans within 5% of the count said, nine in ten within 20% under and 40% over. Where one plan cannot fill the ground the window says so | S | Low | P9 |
| ~~**F412**~~ | ✅ **Shipped in V5.05** ([plan](plans/V5.05-four-fixes-before-it-is-shared.md)). A window that fits the screen, and comes back as it was left (`src/window_place.py`): the main window, and the nine others that opened taller than a laptop's screen | S | Low | — |
| ~~**F413**~~ | ✅ **Shipped in V5.05** ([plan](plans/V5.05-four-fixes-before-it-is-shared.md)). The public pages say only what is so: README, `INSTALL.md`, both release workflows, the guide and the user guide, whose filters, communities, drawing tools and 3D window were some sixty releases old; three pictures of the app on the README; all held by `tests/test_public_pages.py`. Left: the privacy words, drafted in the plan for the owner to approve | S | Low | P9 |

### Shipped in V4.38

*F339, F296, F340 and F342. [The plan](plans/V4.38-the-planner-sees-the-lot.md).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F339**~~ | ✅ **Shipped in V4.38** ([plan](plans/V4.38-the-planner-sees-the-lot.md#f339--a-scripted-design-keeps-its-site-settings)). A scripted design keeps its site settings: `DesignGenerator.__init__` keeps every key given (it copied eight, and dropped the street's side, the soil's pH and the rest the app writes), `name` names the design, and the caller's dict is copied. No plan changes: the planner reads the same keys from its own argument | S | Low | P13 |
| ~~**F296**~~ | ✅ **Shipped in V4.38** ([plan](plans/V4.38-the-planner-sees-the-lot.md#f296--plan-my-yards-zones-see-what-stands-on-the-lot)). The planner's zones and scored cells see the buildings, trees and lines already on the lot (an 8 m house: 0 shaded cells, then 34), and on the fine heights water where it gathers outranks shade, so the wet ground by a house's north wall stays wet (37 of the review lot's 68 wet cells would have been called shaded). Measured: the plans hardly change (the late shade fit's trades 82.6 to 81.6 over five variants), because most plants are placed without asking the shade: filed as F382 | S | Med | P2, P9 |
| ~~**F340**~~ | ✅ **Shipped in V4.38** ([plan](plans/V4.38-the-planner-sees-the-lot.md#f340--the-3d-slider-on-a-big-design)), short of the floor. A big design's 3D slider: each existing tree's species is read from the catalogue in memory (`existing_trees.plant_by_name` opened the database for every tree at every tick, two thirds of a tick's `build_scene` on the park since V4.27's 155 trees); the Year slider's stops are worked out while the window rests, 8 ms at a time (`scene_memo.work_ahead`, `src/scene3d_ahead_flow.py`); the window keeps the last four sets of cards (`walk_cards.kept`) and *In this garden* the last ten bases. On the park, in the window: a Season tick 0.24 → 0.15 s, a Year step 0.57–0.74 → 0.34–0.37 s, back to a year shown 0.45 → 0.18 s; every scene the same (`tests/test_big_design_push.py`, `tests/test_big_design_tick.py`). What is left is F383 | M | Med | P4 |
| ~~**F342**~~ | ✅ **Shipped in V4.38** ([plan](plans/V4.38-the-planner-sees-the-lot.md#f342--the-slope-and-water-maps-drawn-by-the-app)). The slope and water maps of the park's work, drawn by the app, the owner's request of V4.27: where a pack has the City's survey, the Slope page's one *Generate* reads its 2025 bare ground first (`src/city_ground.py`, through `city_lidar.read(..., layers=(GROUND,))`): the slope in the page's colours over a hillshade, contours at the page's Interval joined whole, the water as dots sized by the ground draining through each point (from 30 m², not the row's 8: at 8 a lawn's sheet flow drew as rows of dots that are not channels) with standing water in cyan, all in a pane under the outline. The water goes round the design's buildings and walls by one rule on either source (`runoff.water_for`). 0.8 s on the park's frame, 3.8 s on a 450 m box; past about 460 m, offline or with no survey it says why and falls back as before. Left as asked of the owner: the Interval's 0.5 m default (the row said 0.25 m). Found: F386 (the fine heights read the bare ground too) and F387 (the old contour stitcher's pieces) | M | Med | P5 |

### Shipped in V3.80

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F269**~~ | ✅ **Shipped in V3.80** ([plan](plans/V3.80-more-kinds-fewer-plants.md)). On the owner's four answers: Plan My Yard picks kinds by layer and bed size (`src/plan_layers.py`), grasses a minority in a pollinator plan, the main pass aims at the cover, the hours from the bed's ground; the example re-planned at *Over two or three summers*: 399 plants of 16 kinds to 95 of 21, $3,597–$7,289 to $886–$1,777, the first year 679–1,409 hours to 60–125. *As it stood:* **The example, lighter and more varied** (the rest of F269). **Decided V3.77:** keep the owner's lot, plant it more lightly (fewer plants, fewer first-year hours than 399 and 680–1,400) and with more kinds; the owner: "This design may need to be reworked eventually before official launch." Before the usability sessions, which open on it | S–M | Low | P13 |

### Parts shipped in V3.96, their rows cut to what is left

| Row | The part that shipped |
|---|---|
| **F307** | ([plan](plans/V3.96-which-row-is-which.md)) The scan's review says which row is which: each row numbered and its find carrying the number on the map, the chosen row's find ringed, the row under the pointer ringing its find lightly, a click on a number choosing its row, an unticked find off the map until the review closes, and a tree's kind, height and crown across, and a building's height, said beside the list (`src/scan_review.py`, `src/scan_review_map.py`, `html/map/14-scan-review.js`). The crown across is a number, not a dragged edge. |

### Shipped in V3.89

*Not filed before: the owner's ask, built in the increment that took it.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F303**~~ | ✅ **Shipped in V3.89** ([plan](plans/V3.89-seen-from-the-path.md#5--the-height-page-in-the-pdf)). A height page in the design PDF, after the planting map (`src/height_map.py`, Qt-free; `src/pdf_height_map.py`): every plant a disc as wide as it grows, in three blues at the grammar's height steps (40 cm, 90 cm), trees, shrubs, vines and water plants grey, a plant with no height drawn open; what was drawn under them; each path, patio, deck and lawn named, the street only where its side is known; a scale, north, a key with counts, and one line per viewpoint naming the tallest plant within 1.5 m | S | Low | P5, P13 |
| ~~**F304**~~ | ✅ **Shipped in V3.89** ([plan](plans/V3.89-seen-from-the-path.md)). A drawn path, patio, deck or lawn is a place the planting is seen from: a flower, grass or groundcover stands no taller than 0.2 m plus two thirds of its distance to the nearest one (`src/sight_lines.py`), asked through `Composer.forward`, so every step that places a plant keeps it; a seeded community is seated only where every member keeps it and a mixed stand's tall member trades places or is left out. Plants above the line went from 8–27 a plan to 0.25–1.25 on four path yards, none of them herbaceous; plans with nothing drawn to stand on are unchanged | M | Med | P2, P13 |

*Fixed on the way, both older than V3.89 and found in its pictures* ([plan](plans/V3.89-seen-from-the-path.md#found-and-fixed-the-back-door-and-the-fence)): a back yard outlined to the house read the outline's edge along it as a backdrop, so the strip at the back door was the back of the bed (`bed_composition._along_house`; V3.88's grammar); a back yard's brush pile was seated by its centre and hung over the lot line in 7 of 10 plans (`llm_design._seat_cells`; PY-7, V3.29). *And one found by its CI run* ([plan](plans/V3.89-seen-from-the-path.md#found-and-fixed-contour-labels-that-never-followed-the-map)): the contour labels' zoom hook was set before the map existed, so they were never laid out again after a zoom (F289, V3.78); they follow every pan and zoom now, on screen only, and the probe that passed without zooming zooms.

### Shipped in V3.88

*Not filed before: the owner's ask, built in the increment that took it.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F301**~~ | ✅ **Shipped in V3.88** ([plan](plans/V3.88-plans-with-intention.md)). Plans with intention: Plan My Yard lays every plan by a planting grammar (`src/bed_composition.py`) read from garden-design sources and preference studies. Each bed knows the side it is seen from, heights rise from that front by rank, tall plants are a fifth, drifts are sized by height and run along the bed, the cell score reads depth and room instead of north, the meadow is low, the fill grows the drifts and adds its last plants in clumps beside their kind, no kind passes 15% of a plan, and the later steps keep each plant to its depth; the plant page says where a plant stands. Layering rose from about 0 to 0.39–0.75, tall plants in front fell to 0–4%; the cost is 10–46% more plants. Found: F302 | L | Med | P2, P13 |

### Shipped in V3.87

*Not filed before: both found in the V3.87 review of the water work and built in it.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F297**~~ | ✅ **Shipped in V3.87** ([plan](plans/V3.87-water-that-goes-round.md)). A downspout's water goes round buildings (the neighbours' too), walls, raised beds and solid objects on a 0.5 m routing grid (`src/runoff_ground.py`, `hydrology.flow_accumulation(blocked=…)`), never diagonally between two; fences, hedges and decks let it through. Each roof's water arrives at its downspouts, and the paths, Plan My Yard's wet ground and the map's water overlay read the same routing. *As found:* the City's heights are bare earth, so the trace ran through the house it came off and the house next door, and the overlay and the wet ground did the same | M | Med | P5, P9 |
| ~~**F298**~~ | ✅ **Shipped in V3.87** ([plan](plans/V3.87-water-that-goes-round.md)). An extension per downspout (0.5–15 m, one undo step, stopped short of a wall and inside the lot line), a rain garden straight out setting the extension that reaches it, a swale that falls carrying the water, a full garden's overflow followed, water sent back against a wall or running beside one said, paving said, and where the water leaves said when the street's side is known. *As found:* the water landed 2 m out whatever the design, a swale never carried, an overflow was never asked about | M | Low | P5, P8 |

### Shipped in V3.86

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F281**~~ | ✅ **Shipped in V3.83–V3.86** ([V3.83](plans/V3.83-water-in-the-design.md), [V3.86](plans/V3.86-the-water-work-finished.md)). V3.86 did the rest: a rain barrel offered at a downspout's foot, against the wall beside it, added with one click, one already there counted (`runoff.barrel_spot`, `runoff_flow.accept_barrel`); Design › Water's *The roof's water, May–Sep* by where each downspout sends it, the roof box from the design, the barrels' row what they hold at a time (`water_budget.roof_water`); a hand-placed plant that would drown in a rain garden's floor, or dry out in one, said on the bar, never refused (`landing_check.rain_garden_words`). *As it stood:* **Water in the design**, what is left: a rain barrel offered on a downspout, the Water page counting the roof's water, a plant placed by hand in a rain garden's floor that would drown there said on the bar over the map | S–M | Low | P1, P8 |
| ~~**F295**~~ | ✅ **Shipped in V3.86** ([plan](plans/V3.86-the-water-work-finished.md)). `zoning.plan_elevation_grid` reads the fine heights over the downspouts' box (the coarse model elsewhere, as before); on them a cell is wet where water gathers (a basin over 5 cm, a draw gathering 400 m²), not in the lowest quarter, and the scored cells read their moisture from the zones; one contour level in reach is level ground (`site_heights.level_grid`), said by the zones and the downspouts. On the south test yard, 23 of 45 wet-ground plants on wet spots against 6 of 44 with no heights. *As it stood:* **Plan My Yard's wet and dry zones from the fine heights**: `zoning.site_elevation_grid` asks Open-Meteo at 10 m or coarser, even in Edmonton, where the City's LiDAR heights V3.83 reads for the downspouts are to be had (found in V3.83) | S–M | Med (changes every Edmonton plan's zones) | P5, P9 |

### Shipped in V3.85

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F279**~~ | ✅ **Shipped in V3.85** ([plan](plans/V3.85-the-small-asks.md)). A press on anything selected moves the lot, every kind by the same amount, one undo step (`html/map/04b-move.js`, `src/selection_move.py`); a building, a tree already there, the lot line and a door, downspout or spigot stay, and the status line says why; a line's corners move (a second click, or its menu); a note is picked, boxed and deleted with the rest, and its own drag now reaches Python. *As it stood:* **Select everything, move everything**: a drag moves every selected kind, one undo step. Extended in V3.77: a line cannot be dragged or its corners edited (click, box, Select All and Delete reach it since V3.78), and the map's notes are not selectable | S–M | Low | — |
| ~~**F285**~~ | ✅ **Shipped in V3.85** ([plan](plans/V3.85-the-small-asks.md)). The Advanced tools switch under the side panel with a line on what it adds (`advanced_tools_flow.with_switch`); *Fruit or nuts to pick* (`search_plants(fruit_to_pick=)`, 45 plants where *Edible* was 180, no record changed), read by Plan My Yard's berries box too; *Feeds an animal that eats only a few plants*. *As it stood:* **Words a beginner can act on**: a visible Advanced switch; Edible narrowed; Food for a fussy eater explained | S | Low (P12 on the records) | P12 |
| ~~**F287**~~ | ✅ **Shipped in V3.85** ([plan](plans/V3.85-the-small-asks.md)). The planting map in colour (`planting_map.colours_for`), by kind with a person's own colour winning, or by species (nine colours, the rest grey and said) as the map's legend is set, with a key and every number black or white by contrast. *As it stood:* **The PDF report in colour**: the planting map by type or species with a key (the status words and the total shipped in V3.78) | S–M | Low | P13 |
| ~~**F214**~~ | ✅ **Shipped in V3.85** ([plan](plans/V3.85-the-small-asks.md)). The map asks the web first (`relationshipAt`, `07-network.js`), as it asks the boundary and the lines: a hover names an animal, a halo or a line and fades the rest, a click opens its detail, nothing while a tool is on. *As it stood:* **The relationship web cannot be hovered or clicked.** It sits under the plants' canvas, which covers the map from the first plant on. **Decided V3.77:** keep it under the plants and route its hovers and clicks through the map, as V3.11 did for the boundary | S | Low | P5, P10 |

### Shipped in V3.84

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F267**~~ | ✅ **Shipped in V3.84** ([plan](plans/V3.84-the-laptop-it-is-for.md)). Where the 3D view gets no graphics, its error screen offers *Try the graphics card anyway* (`--ignore-gpu-blocklist`) and, on Windows, *Draw without the graphics card* (WARP), chosen at launch (`src/graphics_mode.py`, `src/graphics_flow.py`) and undone if a launch never settles; drawn in software it says so, and detail is turned down from the measured frame rate (`html/scene3d/28-adapt.js`); 60 frames only while an animal is in view; the About box names the renderer. *As it stood:* **Runs on the laptop it is for** (3D-8). The software path where Chromium blocks the graphics driver (F211, the owner's yes), and detail chosen from the measured frame rate | M | Med | P5 |

### Parts shipped in V3.83, their rows cut to what is left

| Row | The part that shipped |
|---|---|
| **F281** | A rain garden planted ground with a rule of its own (`src/rain_garden_planting.py`: its floor with what is recorded for wet ground and does not need standing water, its rim with what takes dry and moist ground), kept from the main pass, the gap fill and the steps after it; each downspout's water followed from 2 m out on the City's LiDAR heights (`src/runoff.py`, `src/site_heights.py`), drawn on the map (`html/map/05g-runoff.js`) and said in the Yard tab; a rain garden offered where it runs at 5 to 10% of the roof, 3 m from every building and inside the lot line, added with one click (`src/runoff_flow.py`). *As it stood:* **Water in the design**: water routed from the downspouts (placed since V3.76), runoff by the slope, a rain garden planted, not kept out |

### Shipped in V3.82

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F290**~~ | ✅ **Shipped in V3.82** ([plan](plans/V3.82-placing-yard-things.md)). The Yard tab's *How many* (one, a row, a grid, a circle, a fill) for every object off a wall and every area placed whole, at its footprint plus a gap; laid out by `html/map/05f-yardpatterns.js`, added as one undo step and one group by `src/yard_pattern_flow.py`; Row, Grid and Circle in the simple app for plants too. *As it stood:* **Several yard things at once**: Row, Grid, Circle and Fill area for objects and for areas placed as a rectangle or circle, at their size plus a gap, one undo step. **Decided V3.77:** **all patterns in the simple app** (D5), read as plants too: Row, Grid and Circle leave the Advanced tools registry for both | M | Low | — |
| ~~**F291**~~ | ✅ **Shipped in V3.82** ([plan](plans/V3.82-placing-yard-things.md)). *A line, along its middle* for a path, at a width, kept as its strip's outline with the centre line and width beside it (`src/path_line.py`). *As it stood:* **A path drawn as a line** at a width, stored as its strip | S–M | Low | — |
| ~~**F292**~~ | ✅ **Shipped in V3.82** ([plan](plans/V3.82-placing-yard-things.md)). The Lawn conversion group retired: a bed says *There now: Lawn or Bare ground* (`yard_kinds.BED_NOW`), read by the conversion schedule, the lawn contrast and site prep; *Wild ground to keep* under For wildlife; older designs converted on open (`yard_upgrade`). *As it stood:* **The Yard tab finished**: lawn conversion retired into a bed's "lawn now" and *Wild ground to keep* (the emoji shipped in V3.78). **Decided V3.77:** as written (D3) | S–M | Med (P8) | P8 |

### Shipped in V3.81

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| ~~**F276**~~ | ✅ **Shipped in V3.81** ([plan](plans/V3.81-a-site-you-can-trust.md)). The canopy-height map read in plain Python (`src/canopy_tiff.py`), equal to rasterio, so installed copies use it; one treetop a crown on whole-metre heights; a tree said in the scan's review and the map's *Tree details…* (`src/existing_trees.py`, `src/tree_details.py`); drawn by its kind's read crown, a stand-in's, or plain when unknown. *As it stood:* **Existing trees you can trust**: installed builds have no rasterio, so the scan never reads the canopy-height map; correctable conifer or broadleaf, height and species; a read crown in 3D | M–L | Med (packaging) | P9 |
| ~~**F293**~~ | ✅ **Shipped in V3.81** ([plan](plans/V3.81-a-site-you-can-trust.md)). Objects cast at the height the 3D draws them (`scene_structures.drawn_height`), trees and shrubs from 1 m, herbaceous plants never, the design's plants at the 3D window's year or the fifth summer, said on Sun & Shade's first line; Plan My Yard counts its own objects and looks twice. *As it stood:* **The map's shade follows the design**: objects cast at one height shared with the 3D; woody plants from 1 m (redrawn after every edit since V3.78). **Decided V3.77:** the design's own plants count **at the year the 3D view shows** (D6): the window's year when it is open, else the fifth summer, and the words say which | M | Med (the planner's shade cells) | P5, P9 |

### Parts shipped in V3.81, their rows cut to what is left

| Row | The part that shipped |
|---|---|
| **F278** | *Already here* first on the Yard list (Scan this area, Building, Tree, Hedge, Fence, Wall, Door), Site › Features retired with its imports and settings under Scan this area, Sun & Shade's first line saying what casts the shade and linking there (the owner's D4) |
| **F277** | The first tree scan no longer downloads Meta's 15 MB tile index |

### Parts shipped in V3.79, their rows cut to what is left

| Row | The part that shipped |
|---|---|
| **F256** | Each habitat kind scores by what it does (`yard_kinds`' `points`: pond 4; snag, brush pile, leaf litter, bare ground, bee log 3; rock garden, rain garden, bee hotel 2; swale, native lawn 1), inside the same 10; a rain barrel no longer a habitat kind; leaf litter and bare ground for bees in the Yard tab; a bee hotel's yearly fresh tubes in the care calendar and Through the year |
| **F201** | The soil pH orders the plant list and Plan My Yard's pool and never hides a plant (`site_fit.soil_first`) |
| **Photographs** (group J) | Bees may take CC BY-SA photographs (`data_quality._BEE_IMAGE_LICENSES`, `fetch_inaturalist_images.accept_for`) |
| **The recombinations** (group J) | The newer name under the familiar one on the plant page and the website, for 16 of the 18 (`src/newer_names.py`) |

### Parts shipped in V3.78, their rows cut to what is left

| Row | The part that shipped |
|---|---|
| **F279** | Fences, walls, hedges and swales selected by a click, Shift+click, the box and Select All, deleted in one undo step, with *Remove* on their right-click menu |
| **F282** | The 3D view takes the keyboard when flying or walking starts; the hint says what the glowing orbs are until the first is drunk from |
| **F287** | The Overview page's status words in their colours; a total cost on the planting plan page |
| **F292** | An emoji for every Yard kind (D7) |
| **F293** | The shade map redrawn after every edit while it is shown |

---

## Retired from the open lists

*Carried here once, so the next reader does not go looking for them. Each was
listed as open somewhere and is not.*

| ID | Why it is closed |
|----|---|
| **F77** · the neighbour's-eye view | **Shipped V2.33.** `src/presentation_still.py` declares `CAMERA_PRESETS = ("overview", "orbit", "walk", "sidewalk")` and names it as F77 in a comment; the camera is in `html/scene3d/08-modes.js` |
| **F62** · aspect axis on layer archetypes | **Shipped V2.33 as F65** (renumbered on the way in) |
| **F60** · blade-class axis on tree archetypes | **Absorbed by F64**, shipped V2.33 |
| **F20** · maintenance-over-time curve | Delivered in substance by **F42** — `maintenance_calendar` ships 36–76 → 18–38 → 9–19 → 6–11 hours a year, with a test that fails if the curve ever flattens. Only a chart is missing, and it belongs inside F42 rather than as its own card |
| **F33** · seasonal observation journal | **Subsumed by F73 + F86.** A dated photograph tied to a placed plant is a better journal entry than a timestamped string, and F86 owns the unification |
| **F15** · pollinator-pathway overlay · **F30** · invisible-relationship legend | **Merged into F5**, which shipped in V2.31 with a legend and a filter row. A month scrubber on that overlay is the remaining cheap follow-on |
| **F31** · glossary page | **Folded into F45.** In-context definitions beat a separate page — but note the *Site Info tooltips* half in Group E is genuinely unbuilt |
| **F34** · shearing-layers data audit | **Retired as a feature.** It is a data-quality check and belongs as an assertion in `src/data_quality.py` |
| **F39** · sensor integration hooks | **Dropped until a user asks.** Speculative IoT, external dependency, no evidence of demand, unchanged on the list for a very long time |
| **F212** · the address search reaches Saskatchewan | **Set aside by the owner in V3.16**: "I want the app to be edmonton focused." The row had the cause wrong as well. The search has covered Saskatchewan since V2.14 (`property_data.geocode_address`); only its words say Alberta. What bounds it is the view bias: a box about 50 km either side of the map's centre, with `bounded=1`, so a search reaches about 50 km from where the map is looking, which from Edmonton is the metropolitan region. Not checked live (the session's network refused Nominatim), [plan](plans/V3.16-the-version-in-the-title.md) |

---

## The state of the argument (as written in V2.52, last touched in V3.05)

The roadmap's own list of *what this app is not good at yet* has five entries.
Since it was written, **two and a half have been paid down**:

| Weakness | State |
|---|---|
| "It looks like a diagram" | **Largely fixed** — V2.33/34/36 (surfaces, aspect axes, florets, seed heads, fauna morphology) |
| "Its photographs don't show the plant" | **Barely moved.** 111 of 434 plants have none and 62 of 69 bees have none — but `plant_photos.json` shipped as a literal `[]` until V2.62, and **the first habit shot in the catalogue is now in it**. Group C |
| "It never argues that a native yard is beautiful" | **Paid down** — V2.56 (F76 before/after/five years, F75 cues to care) |
| "It has no professional workflow" | **Half built** — V2.57 (F92 the order file, F91 substitution). F113 and F93 remain |
| "It sprawls" | **Unbuilt.** Group F |

That observation had a companion, and it is worth recording that it stopped
being true: through V2.51 the note here read *"the design side proper has not
had an increment since V2.42."* V2.56 and V2.57 were both design-side, which is
why two of the five moved at once.

What is left is lopsided rather than long. **Photographs** are gated on a
licensing decision only the owner can make (Group C), **sprawl** is an L-effort
restructure (Group F), and the two remaining professional-workflow walls are
both bigger than the two that fell. The cheap work now is not in these five at
all — it is the bugs the increments keep finding while building other things,
each of which is small and each of which is waiting on a decision rather than
on engineering. F124 shipped in V2.60 and produced F129; F129 and F120 both
shipped in V2.65 and F120 produced its own correction (the taxon requirement)
before it landed. **F123 is what is left of that seam.** The measured bugs are
a renewable resource, because measuring one exposes the next. *(F123 shipped in
V3.05.)*

---

## The totals, as they were kept from V2.52 to V3.45

**Totals (at V3.29, with the homeowner-path plan): 57 code features · 20 data jobs · 4 legacy-ledger items.**
*(V2.52: 41. Shipped since: F8/F12/F13/F14/F28 in V2.53, F121 in V2.54, F122 and
F104 in V2.55, F76 and F75 in V2.56, F92 and F91 in V2.57, F125 in V2.59, F124
and F127a in V2.60, F128 in V2.62, F127/F130 in V2.63–V2.64, **F120/F129/F131 in
V2.65**. Opened since: F120, F123, F124 — all three found by the increments
themselves — plus F126 from author feedback, F127/F128, which are the two
halves of F125 that its own gates refused to guess at, F129, which F124
exposed the moment it was fixed, and F131, which F128's own re-fetch made
possible two increments after it landed. **V2.83**: the VASCAN, synonym-merge and
occurrence-point data jobs had shipped in V2.80–V2.82 without leaving this file,
and six rows opened from the V2.83 review, F153–F158, as group M. The totals were
recounted from the rows rather than adjusted. **V2.84**: F153, F156 and F158 shipped,
F159 opened. **V2.85**: F154 and F155 shipped, F160 opened. **V2.86**: F162–F164 shipped; F161 staged and waiting on the author's VASCAN run; F165–F167 opened. **V2.87**: F161 shipped; F168–F171 opened. **V2.88**: nine opened by the 3D model audit, F172–F180 in group O, all counted as code features; F117 gained the fruit-size finding and F119 narrowed to birds and mammals. **V2.89**: F176 and F179 shipped; F181 and F182 opened, both found by that work; F172 gained the Wild Clematis flower. **V2.90**: F175 and F181 shipped; F183 opened, found by that work; F172 gained buckbean's leaf size. **V2.91**: F182 and F183 shipped; F184 opened, found by that work, and F185 numbered, the pond rule V2.90 left open. **V2.92**: F178 shipped; F186 opened, found by that work. **V2.93**: F177 shipped; F172 gained Roseroot's flower colour. **V2.94**: F186 shipped; F187 and F188 opened, both found by that work. **V2.95**: F185 shipped; F189 opened as a data job; F172 gained Spiked Water-milfoil's name. **V2.96**: F188 shipped; F180 gained the shrubs' shared leaf green. **V2.97**: F174 shipped; F190 opened, found by that work; F119 gained the birds' body length. **V2.98**: the review of picking and placing numbered its six steps F191–F196 and the start-screen race F197, as group P; F193 shipped, so six opened. **V2.99**: F191 shipped, on the owner's call, since it reversed V2.37; F198 opened, the half of the review's finding 10 no step answered. **V3.00**: F192 shipped, which took F194's "suits this site" order and its one filter set with it; F199 opened as a data job and F200 as a feature, both found by that work. **V3.01**: F194 shipped; F201 opened as a data job, found by that work. **V3.02**: F195's keyboard and screen-reader half shipped and its row narrowed to what can be seen, so the total is unchanged. **V3.03**: F195 shipped, its visual half, with a fix found on the way (Leaflet drew small plants as ellipses); F202 and F203 opened, both found by that work. **V3.04**: F197 shipped, with two fixes the owner reported (a filter list needing a second click to close, and the 3D preview on a slope); F204 opened, found by the second. **V3.05**: F19, F32, F123, F196, F198, F199 and F200 shipped, bundled with the retirement pass F94 and F89 asked for first ([`SURFACE_AUDIT.md`](SURFACE_AUDIT.md)), which leaves both open for the owner's decisions; F167 was found already done (its row arrived with `has_thorns` set when F161 promoted it in V2.87) and closed. Nothing opened: what the audit left is in its own page. **V3.06**: F205, the north arrow and scale bar, opened and shipped together on the owner's request, so the totals do not move. **V3.07**: the owner answered the audit; the first half of F94 shipped and it stays open, and the answers that are features of their own opened as F206–F211, group Q. **V3.08**: F94 shipped, its second half (Design's merges, Notes on one page, a Share place, Planning merged away), with F209 and F210; F89 narrowed to the 3D preview's creature list and F86 to its one store; F212 opened, found by that work. **V3.09–V3.11**: the simple versions of F206 (V3.09, tidied in V3.11) and F207 (V3.10) shipped; both rows stay open for their heavier steps, so the totals do not move. **V3.11**: F213, the boundary that could not be pressed once a plant was on the map, opened and shipped together; F214, the relationship web under the same canvas, opened, found by that work. Then F215–F217 on the owner's asks, opened and shipped together, so the totals do not move: a measurement in the design (undo, the selection box, saving), the boundary's Corner Handles switch, and a legend that names only what is drawn, boundaries Simple or Named and plants by Type or numbered Species. Then F218 on the owner's report, opened and shipped together: the species numbers seen at every zoom. F219 opened, a colour per species, which the owner set aside as possibly a third legend mode. **V3.12**: F220–F222 opened and shipped together on the owner's ask, so the code-feature total does not move; two data jobs opened, both F220's: the owner's review of the 108 species the Edmonton rule cannot settle, and the specimen labels that would settle much of it by data. **V3.13**: the Edmonton review done, all 108 answered and folded in (one data job closed) **V3.14**: F223–F226 opened and shipped together on the owner's asks, so the code-feature total does not move (a filter's second click, communities filed by where their plants are recorded, the filters in two tiers, availability re-ranked and favoured); one data job opened, F227, the owner's review of the availability tiers. **V3.15**: F228, one click updates an installed Windows copy, opened and shipped together on the owner's ask; F229 and F230 opened, the two steps it left as decisions (one click on macOS, an update with no Windows prompt), as group R. **V3.16**: F231, the version in the title bar, opened and shipped together on the owner's ask for a release to test V3.15's updater with, so it moves nothing; F212 retired on the owner's call ("I want the app to be edmonton focused"), so 50 → 49. **V3.17**: F232, the app's own icon in place of PyInstaller's, opened and shipped together on the owner's ask, so the totals do not move. Then, docs only, the homeowner-path plan ([`homeowner/`](homeowner/README.md)) opened F233–F249 as group S: twelve code features (F233–F242, F244, F245) and five data jobs (F243, F246–F249), so 49 → 61 and 15 → 20. **V3.18**: the plan's increment 1 shipped, parts of F233, F235, F236, F240, F241 and F242 (FN-1 pulled forward from increment 14), and F171's row half; none closes, so the totals do not move. **V3.19**: the plan's increment 2 shipped, the other fifteen quick fixes, so F233 closes (61 → 60), and WD-6 of F241. **V3.20**: increment 3 shipped, OV-3 to OV-8 and OV-11 of F239; it stays open for the overview itself, so the totals do not move. **V3.21**: increment 4 shipped, F234 but for MD-4 (which needs the overview) and WD-1 of F241; neither closes. **V3.22**: increment 5 shipped, the deletions, so F235 closes (60 → 59). **V3.23**: increment 6 shipped, the front door, so F236 closes (59 → 58). **V3.24**: increment 7 shipped, ED-1 to ED-5 and ED-11 of F237; it stays open for increment 8. **V3.25**: increment 8 shipped, ED-6 to ED-9 and ED-17 of F237, which stays open for ED-10; F227's mechanism shipped (levels from the nurseries' stock and a review page to fill them) and it stays open for its data, so the totals do not move. **V3.26–V3.28**: increments 9 to 11 shipped parts of F238, F239 and F240, none closing. **V3.29**: increment 12 shipped PY-6 to PY-8, so F240 closes (58 → 57). **V3.30**: increment 13 shipped WD-2 and WD-5 of F241; WD-6's seed-data half stays, so it stays open. **V3.31**: increment 14 shipped most of F242 (FN-2 to FN-6, FN-8, FN-11, FN-12); it stays open for the runbook and the release of increment 15. **V3.32**: increment 15's buildable half shipped (the runbook, the pinned libraries, the session notes and a pre-flight test that added Swap to the plant page); F242 and F243 stay open for the owner's steps: five sessions, a second maintainer, the promotion. **V3.33**: the owner chose five next (colours, animals, photos, the year by month, updates without the admin prompt); F250 opened for the year by month, and the colour review shipped as tooling, F172 staying open until the answers are in. **V3.34–V3.37**: F251 opened (V3.34) and its path built (V3.35); the animals' count (V3.36) and rule (V3.37) shipped F190; F252, existing features in Sun & Shade, opened and shipped together on the owner's ask (V3.37), so it moves nothing. **V3.38**: the owner's test run of V3.37 opened F253–F256 and F258 as group T (five code features) and F257 (a data job), and answered F208's open question; F253 shipped in the same increment, so four open. **V3.43**: the owner's review of the 3D preview opened F260–F267 as group U, eight code features, and F260 shipped in the same increment; F187 and F211 are taken into F265 and F267, and what is left of F89 into F261. **V3.44**: F261 shipped, the second of the eight (the door, the two short rows, the opening view); nothing opened. **V3.45**: F262 shipped, the third (the ground, the lines, the street, the roofs); nothing opened. The totals above are V3.29's and have not been recounted since.)*

---

## Recommendations, as they were written (V2.65, V2.83, V3.17)

**The V3.17 homeowner-path plan's order**, if the owner wants to finish rather than add: its [increments](homeowner/11-work-plan.md#3-the-increments), trust fixes first (F233, shipped V3.19), then the simple app (F234–F236), the region (F237), the three new things the homeowner sees (F238–F240), the words (F241) and finishing (F242–F243). It supersedes the V2.83 order below for that goal.

**The V2.83 review's order**, which puts delivery ahead of features: **F158** (release, so
installs get what has shipped) → **F157** (a site build that keeps its analytics and feedback
form) → **F153** (wasps out of bees) → **F156** (the site on a phone) → **F154** then **F155**
(recommendations fitted to the yard, and designs that fill it). Group M says why for each.

The list below is the V2.65-era recommendation, kept as it was written.

The pick is the owner's. Asked for one, in order:

1. **F123 — the presentation still never reaches the PDF.** The last of the
   measured-bug seam: F120 and F129 both shipped in V2.65, so the score now
   tells the truth about hosts, bird food and structure. F123 is a wire that
   was never connected — `still_pixmap` is computed and never passed — which
   makes it the cheapest remaining thing that a user can see.
2. **Group D — F113 (design variants) or F93 (reusable palettes).** Two walls of
   the professional workflow are down; these are the two left, and both are
   bigger than what shipped.
3. **Group F — the sprawl.** Named as a weakness, and the 3D toolbar's size
   ceiling has now shaped three increments running, which is the guard telling
   you something the backlog already says.

*(Group A's confidence block shipped in V2.53, Group B in V2.56, and half of
Group D and Group E besides. The pattern this file was written to expose —
"next" meaning "not this time, again" — is broken.)*
