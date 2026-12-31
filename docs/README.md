# What each document here is for

Nineteen files is enough that "which of these matters?" is a fair question. This
is the map. Roughly in the order a newcomer should meet them.

## Start here

| Document | What it is | Read it when |
|---|---|---|
| [`DESIGN_PHILOSOPHY.md`](DESIGN_PHILOSOPHY.md) | **The founding text.** Thirteen principles, each with a "where this lives in the code" note and an honest *strong / partial / gap* marker. | Before designing anything. `tests/test_philosophy.py` guards it. |
| [`UI_PRINCIPLES.md`](UI_PRINCIPLES.md) | **The usability counterpart.** Steve Krug applied to this app: the three laws, how people actually use software, the two things that must die, and a checklist for any screen. `DESIGN_PHILOSOPHY.md` is what a feature should mean; this is whether anyone can work it. | Before laying out any panel, dialog or screen. |
| [`USER_GUIDE.md`](USER_GUIDE.md) | Every feature, from the user's side. | You want to know what the app does. |
| [`../README.md`](../README.md) | The project's front door. | First contact. |
| [`../CLAUDE.md`](../CLAUDE.md) | Conventions that are easy to miss — branch naming, schema bumps, the single write path. | Before your first commit. |

## Planning

| Document | What it is | Read it when |
|---|---|---|
| [`BACKLOG.md`](BACKLOG.md) | **Everything not yet built, in one place.** 41 features, 6 data jobs, 4 legacy items — one line each, verified against the codebase. The index; the reasoning lives in each feature's plan (and, for F63–F171, the archived roadmap). A row leaves when it ships. | Choosing what to work on. |
| [`USE_TEST_2026-12.md`](USE_TEST_2026-12.md) | **The app used on nine Edmonton yards** by mouse and keyboard alone, before it is shown to people (V5.13): what each feature is worth today, what was mended, what to decide first, and what to ask the first people. | Before you show the app to anybody. |
| [`ID_LEDGER.md`](ID_LEDGER.md) | **Every feature ID and the next free one** (moved out of `ROADMAP_NEXT.md` in V3.90). IDs have collided four times. | Before you give a feature an F-number. |
| [`homeowner/`](homeowner/README.md) | **The plan to finish the app (V3.17).** The second pass after the review below: the homeowner's path made the strongest part, simple by default with advanced tools behind one switch, Edmonton as a template for Calgary and Regina, and what finishing means for a free app. Twelve parts, a work plan of fifteen increments, and every owner decision with a recommendation | Before starting any work on the app; start at its README |
| [`archive/`](archive/README.md) | **Docs of a moment that has passed** (V3.90): the two old roadmaps (the reasoning behind F1–F171, the release record to V2.x), the V2.52 effort/impact ledger, the V3.17 sale-readiness review, the V3.37 test use and the V2.29 sprite audit. Each opens with where its live successor is. | Archaeology, or following an old plan's link. |
| [`DATA_GAPS.md`](DATA_GAPS.md) | **Which facts have a source and which do not**, counted from the data by `scripts/where_facts_stand.py` (V5.24), and the one file that would settle most. Below it, how each gap was found. | Choosing a data job, or asked "how do you know that?" |
| [`DATA_SOURCES.md`](DATA_SOURCES.md) | **Where every shipped fact and photograph came from, and what its licence obliges.** Includes the position on reading numbers out of a copyrighted flora. | Anyone asks "are you allowed to have that?" — or before you add a new data source. |
| [`BOTANY_FIELD_GUIDE.md`](BOTANY_FIELD_GUIDE.md) | **The drawn vocabulary** — all 33 leaf shapes, inflorescence architectures and leaf arrangements, with a definition each — plus which phrase of a flora's description lands in which field, what to skip, and which corrections actually change the render. | Working through the catalogue with a flora open. |
| [`FAUNA_FIELD_GUIDE.md`](FAUNA_FIELD_GUIDE.md) | The same for the animals: wing shapes, patterns, resting postures, flight styles, bee builds — and the **bumblebee band pattern**, thorax to T6, which is what turns 29 identical *Bombus* into 29 animals. | Working through the bees and butterflies with a guide open. |
| [`FNA_PERMISSION_LETTER.md`](FNA_PERMISSION_LETTER.md) | An unsent draft asking the Flora of North America Association for permission to record floral measurements. | Deciding to fill the catalogue from published descriptions. |
| [`REFERENCES.md`](REFERENCES.md) | The bibliography behind the philosophy. | Citing, or checking a claim. |

## Reference

| Document | What it is |
|---|---|
| [`DATABASE_SCHEMA.md`](DATABASE_SCHEMA.md) | Every table and column, plus the version-bump checklist. |
| [`AGENT_API.md`](AGENT_API.md) | The headless scripting facade, the CLI, and the MCP tools. A frozen contract. |
| [`PROJECT_FILE_FORMAT.md`](PROJECT_FILE_FORMAT.md) | The `.perma.geojson` project file. |
| [`BUILD.md`](BUILD.md) | Building the installers, and the release/updater chain. |
| [`PUBLISHING_THE_SITE.md`](PUBLISHING_THE_SITE.md) | Getting the static plant directory onto the public web, free. |

## The 3D viewer

| Document | What it is |
|---|---|
| [`3D_SPRITES.md`](3D_SPRITES.md) | The **procedural** geometry — every archetype the viewer can draw without any assets, plus the live sprite gallery and the flower-tuning bench. The permanent fallback set. |
| [`3D_ASSETS.md`](3D_ASSETS.md) | The **baked** GLB library: the Blender generator package and the generator↔viewer contract. |

## Working documents

| Document | What it is |
|---|---|
| [`review.md`](review.md) | The rubric for a deep-dive code review: conventions, decision log, per-area checklists. Overlaps with `.claude/skills/` — the skills are the task-shaped version, this is the review-shaped one. |
| [`LEARNING_ROADMAP.md`](LEARNING_ROADMAP.md) + [`learning/`](learning/) | The owner's self-study path from no programming background to owning this codebase. 33 lessons in six phases, with a progress checklist. Personal; `tests/test_learning_progress.py` keeps it honest. |
| [`3d/`](3d/) | Render evidence — before/after images referenced from the audit. |

---

**Retired in V2.35:** `archive/SESSION_HANDOFF.md` (dated March, and it named a
`claude/*` branch the branch policy now forbids — actively misleading) and
`archive/FEATURE_BRAINSTORM.md` (everything still live in it had been absorbed
into `PHILOSOPHY_ROADMAP.md`, which said so itself). `data_gaps_v1.44.md` became
`DATA_GAPS.md`, because seed-data debt outlives the release that noticed it.
