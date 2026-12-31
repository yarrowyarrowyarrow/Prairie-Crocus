# V4.57 stage 1 (parts layer + chokecherry) — running notes

Started 2026-12-22. Scratch: /tmp/claude-0/s/546886672340/scratchpad/v457/
Spec: docs/plans/woody-by-hand/design.md (sections 1-3, 6 "first increment", 7).
Rules: edit only the files the brief names; no git; no whole suite; never pkill.

## Status (tick as done)
- [x] read design whole, V4.57 plan, hand-models + scene-3d skills, models.md
- [x] read 03d, 03e, 15j, 15ia, 15h, 01b, 04 (buildPlants), 05 (snapshot/dispose), 08 loop, 15b, 15d, 05b, 20c, proto scripts
- [x] looked at the owner's photographs (sheet + 76751529, 503698506, 146282565, 309667527, 208731123, 332919099)
- [ ] shared seams: 03d (woodySites, feet, sites, twig, key), 03e (same), 01b (host wind), 15j (handMaterial host), 15ia (handCardLit), 04 (buildWoodyParts call), 05 (snapshot, dispose), 08 (step), chunks.js
- [ ] 22k-woodyparts.js (the layer)
- [ ] 22m-cherries.js (chokecherry row)
- [ ] part_probe.html, tests/test_woody_parts.py
- [ ] tools: check_woody.py, woody_shots.json, shoot.py --woody, shot.cjs parts all themselves/pictures
- [ ] before/after pictures, rounds of looking
- [ ] cost table (yard of section 4)
- [ ] run the named test modules, read RESULT

## The chokecherry, numbers written before code (from catalogue + photographs)
- Plant 5 m x 4.5 m, 12 stems, leaf 8 cm obovate, crown rounded, clear 0.25.
  bloom 5-6, fruit 8-9, held until 11. Season look: bare Oct-Apr, young May, green Jun-Aug, turning Sep.
  => year: May flower, Jun late, Jul turn (green, first red), Aug+Sep fruit, Oct+Nov held (on BARE twigs), Dec-Apr none.
- Flower ~1.0-1.2 cm, 5 round white petals (nearly circular, crinkled), gold cup (owner clicked #b79a1a),
  green pistil, ~20 stamens white filaments + pale yellow anthers standing round the rim.
- Raceme 8-10 cm long x 2.5-3 cm, dense cylinder all round the axis, ~40 flowers (photos 35-60; catalogue 30),
  5-8 round cream buds at the tip (opens from the base), green axis 1 mm, pedicels 5-8 mm, bare peduncle 1.5-2 cm.
  At every angle: upright, level, arching. At the end of a short leafy shoot.
- Fruit string 8-12 cm, hangs; rachis + pedicels red (#a33a35-ish), pedicels 6-10 mm; berries 8-10 mm, round,
  glossy black (owner clicked #131111) with a white point of light; 8-20 a string (photo: 22, 12, 10), sparse,
  red ones among black; July: green with first red (photo 309667527: green/yellow/orange/crimson in one string).
- Winter (332919099): dried black berries in hanging bunches on bare twigs, smaller, matte.
- Owner's note: "The flowers appear in large dense clusters. The berries are also in clusters but more sparse.
  Fruit develops from green to red to black. The berries are shiny rather than matte black so this should be reflected."

## Decisions so far
- woodyBodyKey must not call woodyModelFor (which asks woodyKeyFor): inner model lookup without the body check.
- sites: {x,y,z,fx,fy,fz,len} unit frame, len in built metres; gain on geo.userData (beside sites).
- part's sit.back (share of its own drawn length it stands back along its twig) so a willow twig can lie
  along the body's twig ending at its end; chokecherry small back.
- host wind: aHost (x, z, rotY, sxz), aAt (unit x,y,z, strength); added after the instance matrix (project_vertex).

## Found on the way
- A leaf card's top is its terminal leaf's tip; the painted twig ends at 0.64 (cluster sprays) or 0.75 of the card.

## Progress log
- 15ia: handCardLit split out; proved soft+cut shaders char-identical (work/cmp_cardlit.cjs).
- 01b: applyWindShader host + _windSway; proved no-host shader char-identical (work/cmp_wind.cjs). plantMaterial opts.host, key '|h'.
- 15j: handMaterial(kind, surf, host), key '|host'.
- 03d: woodySites, G.feet, sites on both geos, userData.gain, model's twig, key ending (window.woodyBodyKey).
- 03e: same (crown reads the model's twig too).
- 04: buildWoodyParts call; flowers/fruit filtered by made sets (text keeps `buildFlowers(plants`).
- 05: woodyPartsNow after handNearNow; woodyPartsShared in dispose. 08: stepWoodyParts line. chunks.js: 22k, 22m (NOT 22n).
- 22k-woodyparts.js written (first draft, parses). NEXT: 22m-cherries.js, then first look in the viewer.
- 22m-cherries.js written; work/price.cjs prints every build (seed of check_woody.py).
- tools: shot.cjs (draw parts|pictures, quality, `part` aim, parts in counts), shoot.py (--woody, woody_cameras, --months, --detail), woody_shots.json (chokecherry row).
- html/part_probe.html written and RUNS (work/probe_run.py drives it): feet on twigs (off 0), axis (turned 0),
  near/far swap, wind specks agree < 0.35 px (leaf vs picture vs part), bare growth ratio 1.73 vs 1.729.
- First pictures: try1 (after), try1b (by rule). Sheets of each stage alone: sheets2/*_row_s.png (work/sheet.cjs + work/crop.py).

## COORDINATOR MESSAGE (mid-task, 22 Dec): owner answered the questions
1. "get both sexes made and mix them" -> the LAYER needs a per-PLANT kind hook now (willow agent must not change the layer):
   model.kinds = ['female','male'], model.kindOf(p, h) (h stable 0..1 from the plant's position, never Math.random);
   layer works the kind out once a plant, hands it to part.stage() and build() (o.kind), keeps it in geometry + picture keys.
   Test: two plants of a made-up two-kind model placed apart get both kinds and keep them across scene builds.
2. "enlarged to match" -> size rule stands (WOODY_PARTS.size = 1), keep it one named number.
   Report must say exactly how a model declares kinds and what stage()/build() are handed.
- [ ] kinds hook in 22k (woodyPlace, woodyKindOf, kit per kind, keys), probe + tests, shot.cjs aim, check tool.
- KINDS HOOK DONE in 22k: woodyPlace(p) (pure hash of x,y to the decimetre, 0..1), woodyKindOf(p) (model.kinds / model.kindOf(p, h)),
  _wpKit(model, part, kind) (key 'species/part/kind', build told o.kind), part.stage(p, month, kind), sit fns (stage, kind),
  partPicture(..., kind). Probe: job.models registers a made-up model (copy of `like` + kinds) and reports each plant's kinds.
- tests/test_woody_parts.py written: 55 tests (42 fast, 13 slow). tools/hand_models/check_woody.py written (0.7 s).
- RUN 1 of the 15 named modules (--all): 432 run, 0 failed, 1 skipped (shallow clone), RESULT: OK  (logs/run1-results.txt).
  Baseline before any change: 14 modules, 377 run, 0 failed, 1 skipped, RESULT: OK (logs/baseline-results.txt).

## NEXT
- [ ] art rounds: before (by rule) / after at the must-show cameras, Lifelike AND default Detail; look and fix
      (sit.most per stage: fewer strings than racemes; default Detail look; foot/back; flecking at 40 m vs before)
- [ ] cost table: yard of the design's section 4 (design-measure.cjs approach), before/after, both passes
- [ ] final run of the 15 modules; report
- ROUND 1 + 2 of pictures looked at (r1/, r2/: before, after, pairs; before1/after1 = default Detail). Fixes made:
  macro aims at the proudest part near the point; petals 3 rows; lighter flower whiter; string curved, darker stalks,
  less bare top; light glint toned down; WOODY_PARTS.edge [0.15, 0.42] (far strings were grey ghosts); carry per stage
  (700 racemes, 480 strings, 260 held); twig 0.007 for the chokecherry (0.004 left dotted lines at 10 m in winter).
- COST measured: yard/measured.json, yard/table.txt (work/yard_scenes.py + work/yard_measure.cjs). Before reproduces the
  design's numbers exactly (134,304 + 123,780; 62 + 50 calls).
- Layer: aGrow is now vec4 (factor, twig's end in the part's own frame): a bare plant's picture grows about its twig's END,
  so a part lying back along its twig (sit.back: 1, the willow) still ends where the twig ends. _wpPlace leaves that point in T.b.
- Probe: wind speck drawn by the BODY'S OWN material (found by geometry), gentler wind on tall trees; made-up models
  (job.models: like, kinds, stage, sit); 'end' (growth pivot) and 'back' measures; the viewer's loop is stopped while it measures
  (module now 24 s with the slow tier; was 44-145 s).
- Tests: 57 in tests/test_woody_parts.py (44 fast, 13 slow), all pass. Made-up models go on the first UNMADE species of
  KINDS_ON / TREE_ON / LYING_ON, so a later real model does not get overwritten in the probe.
- r3/ = round 3 pictures (final model unless changed): before, after (Lifelike), before1, after1 (default Detail), pairs, pairs1, swap.jpg.

## STILL TO DO
- [ ] quick look at far:'plate' with a toy (or say it is unproven)
- [ ] copy final pictures to v457/before, v457/after (+ before1/after1), measure flecking at 40 m before/after
- [ ] re-measure the cost table (yard) with the final code
- [ ] final run of the 15 modules; wc -l of every file; report

## STATE at the last save (22 Dec, late) — everything below is DONE and on disk
- FINAL TESTS: the 15 named modules, --all: 436 run, 0 failed, 0 errors, 1 skipped (shallow clone), RESULT: OK
  (logs/final-results.txt). tests.test_woody_parts alone: 59 tests (44 fast, 15 slow), 20-30 s with --all.
  Also OK: 41 other modules that read the changed chunks (fast tier, 781 tests), 14 render modules --all (277),
  15 guard modules --all (133). No existing test was touched.
- Since the summary: probe stops the viewer's own loop (module 145 s -> 20 s); made-up models in the slow tier
  (kinds on a shrub, a tree, a part lying back on a bare shrub with gain 2.03: grown 426.6 -> 867.4 px = x2.033);
  `woody_kind` on a plant = a picture tool's switch (shoot.py --woody --kind male; names end _male);
  the stage words a test/the check builds are only the STAGES words (so 'male' in a stage function is not a stage);
  woodyPartsNow() returns `meshes` (was `kinds`: two meanings); shot.cjs holds the air still for --woody pictures
  (two runs are now byte-identical; before, the 0.3 m picture framed differently every run).
- FINAL PICTURES (air still): v457/before, v457/after (Lifelike), v457/before1, v457/after1 (default Detail), 21 each;
  pairs/, pairs1/ (before | after); sheets: sheet_may_lifelike.jpg, sheet_year_lifelike.jpg, sheet_may_default.jpg,
  sheet_year_default.jpg, sheet_swap_lifelike.jpg; work/above3.jpg.
- FINAL COST: yard/table.txt (measured with the final model; unchanged by the later tool edits).
- Pussy willow facts for the next agent: bloom 3-4, no fruit months, bare to April, 'young' in May; bare twig ends 944 (default)
  / 1,160 (Lifelike), twig length median 0.17 m (10% under 0.07, 90% under 0.28); gain 2.083 / 1.509; scale 0.91 / 0.97.
- KNOWN, NOT FIXED: at Lifelike from above the racemes are denser at the rim than over the top (700 of 3,452 ends,
  outermost first by distance from the FOOT: woodySites' `far`); at default (700 of 1,775) the top is covered.
- LEFT: (maybe) woodySites order; write the report; SubagentHandback.

## LAST STATE (final) — nothing left but the report
- shot.cjs holds the air still for --woody pictures (job.still); all four picture sets re-taken with it (v457/before, after,
  before1, after1; pairs, pairs1; sheet_*.jpg). Two runs are byte-identical.
- PROOF "by rule is exactly as today": the committed viewer exported (read-only `git archive HEAD html`) to v457/old;
  17 pictures of the chokecherry by rule: 15 identical to the pixel and the triangle with this tree's by-rule pictures;
  the 2 January ones differ by as much between two runs of ONE viewer (jan_a v jan_b), so not from this work.
  Three herbs made by hand (Pulsatilla, Monarda, Geum), close/whole/far, cards soft and cut, air still from before the build
  (work/shot_still.cjs): 32 of 34 identical to the pixel old v new; the 2 are Monarda's January picture, which varies by itself.
  (With the air moving a herb's cards differ run to run in both viewers: their pictures are taken as the plant sways. Not mine.)
- FINAL TESTS on the final tree: 15 named modules --all: 436 run, 0 failed, 0 errors, 1 skipped (shallow clone), RESULT: OK.
- NOT DONE BY CHOICE: woodySites' order (rim before top at Lifelike from above); low roughness for berries (kit has one);
  docs, kinship.py, families.json, queue.md (not in my list).
