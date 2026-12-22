# V4.59 pussy willow (Salix discolor) — the catkin twig, running notes

Started 2026-12-22. Scratch: /tmp/claude-0/s/546886672340/scratchpad/v459/
Repo: /home/user/Prairie-Crocus (branch V4.59). No git. Edit ONLY:
  html/scene3d/22n-willows.js (new), html/scene3d/chunks.js, tools/hand_models/woody_shots.json,
  tests/test_woody_parts.py (rows in MADE, BY_RULE, maybe BARE_OF_PARTS).
Refs: /tmp/claude-0/s/546886672340/scratchpad/wfw/refs/salix_discolor/*.jpg (+ sheet_salix_discolor.jpg)

## Status (tick as done)
- [x] read design (1, 2, 6 first increment, 7), V4.57 plan + builders-notes, 22m-cherries, 22k-woodyparts, 15j kit, hand-models skill
- [ ] looked at the photographs, numbers written down
- [ ] 22n-willows.js written, node --check, check_woody 0 wrong
- [ ] chunks.js, woody_shots.json, tests rows
- [ ] before (by rule) and after pictures; rounds of looking
- [ ] sheets; male beside female in April
- [ ] cost near/far before/after
- [ ] named test modules, RESULT line
- [ ] report

## Facts given
- bloom 3-4, no fruit months, nothing held; bare Oct-Apr, 'young' in May.
- bare twig ends 944 (default) / 1,160 (Lifelike); twig length: 10% < 7 cm, 25% < 12-13, 50% < 17, 75% < 22, 90% < 28 cm.
- leafy shoot ends 1,968 / 3,752. gain 2.083 / 1.509; scale 0.91 / 0.97.
- bark #75695c (B.leaf on a bare plant is drawn in it). kinds[0] stands at the origin -> list 'female' first.

## Numbers written before code (catalogue + photographs)
- Plant 6 m x 3 m, vase crown, 8 stems (woody_stems), leaf 8 cm elliptic. bloom 3-4. Bare Oct-Apr; young May.
- Refs: 49108731 (silver buds on ochre twigs, dark scale as a cup at each foot, 9-10 on ~30 cm, appressed, pointing along the twig),
  245558131 (bud just out), 63688620 (MALE open: pale yellow brush round a tan core, silver ones among), 372421342 + 197480442 (FEMALE in
  flower: grey-green cylinders 3-4 cm, pale stigmas, black scale tips; a silver one on the same twig), 499068171 (seed head: rows of narrow
  green flasks 7-10 mm standing out all round a woolly axis, 4.5-5.5 cm; twig wine-red to tan), 387166551 (whole plant covered in pale catkins).
- Owner's clicked colours: tip #c9cacd centre #bebcc0 base #867f83 (silver, clicked in shade), fruit #505b08, leaf #9daf31, bark #816d5b.
- Measured (work/twigs.cjs): bare ends 944/1160, twig len 10% .066 25% .123 50% .172 75% .22 90% .279; rise .48/.83/.97 (steep).
  May leafy shoot ends 1968/3752, card length .32-.57 (median .42) default, .24-.44 (.32) Lifelike; rise -.64/-.1/.73 (every way).
  Drawn size: bare = len x scale (0.913/0.973) x (0.86..1.14); in leaf x gain too = len x 1.758 (default) / x 1.34 (Lifelike).

## Decisions
- ONE part 'catkins': a 25 cm length of last year's twig (B.pig, its own colour), a catkin at every bud (9/8/7 by variant), 'along', back 1
  in every stage (in May it lies along the leafy shoot's card midline; back 1.1). Same layout of buds for every stage and both builds
  (layout(o) draws all its random numbers first; details use mulberry32(node seed)).
- Stages: bud (first month of flower), flower (last; single month = flower), AFTER[kind] the month after: female 'green', male ''.
  'green' is NOT a quoted word in stage(), so the checks build it for the female only (her year names it).
- kinds ['female', 'male'], no kindOf (even share by woodyPlace).
- Baseline tests before any change: 13 modules, 386 run, 0 failed, 1 skipped, RESULT: OK (logs/baseline-results.txt).
- Probe over the test's own scenes (work/probe_tests.py): 24 distinct sheets at baseline; the test allows cap+6 = 38; the willow adds 9
  (female only at the origin, 3 stages x 3 variants) -> 33. OK with 3 variants.

## Progress log
- 22n-willows.js first draft written (320 lines), node --check OK, check_woody: 0 things wrong
  (female bud 2,064/369, flower 2,328/309, green 3,942/373; male flower 3,032/309).
- chunks.js: 22n listed after 22m. woody_shots.json: row added (focus .62 edge .8: to be tuned for the vase).
- ROUND 1 looked at (r1/): buds stubby in bulging cups, twig straw-coloured; PICTURES were straw blades with no buds (tile fitted to
  2.2 cm x 25 cm: 11:1, smaller copies smear buds along the twig) -> `frame` point at 5 cm (framed()) so the picture is 10 x 25 cm.
  May: orange wires (the 25 cm twig along every leaf card) + white woolly heads with sparse thorns. Male: tan pod, halo too thin.
- ROUND 2 (r2/): bud 14.5 x 7.2 mm egg (skew .75), cup tight and near black, twig 3.2->2 mm darker; frame pad; female cylinder plumper
  (90 pistils), male 110 stamens .45 mm wide with 1.5 mm anthers; green: heads along the first 58% of the length, NO wood in leaf
  (the card has its own stem), 76 flasks 9.5 mm. model.twig 0.004. March now reads as dark twigs beaded white, pictures the same.
- ROUND 3 (r3/, r3b/, r3t*/, r3d*/, r4tw*/): the frame at 5 cm still left the crown beige from 4-10 m (buds merged into the twig);
  a SQUARE frame (12.5 cm, wid 0.25) keeps buds as white dots on dark twigs at 4 and 10 m. Tile 128 v 192 v 256: 128 has the most
  contrast far off and is a little dashed at 1 m; kept 128 (0.8 MB a sheet).
  model.twig 0.004..0.007 compared in January from 10 m: at every width the made willow's fine twigs are faint dotted lines where
  by rule (15.6 mm) they are a clear crown -> a `rest` stage: the same twig with its buds asleep (dark scales), carried on the bare
  twigs from leaf fall until flowering, narrow frame (2.5 cm) so the twig is a line across the yard. twig 0.005.
- Lighter open catkins: `blunt` outline (the 3-ring egg read as a small leaf).
- check_woody: 0 wrong. full/lighter: bud 2,357/410, flower F 3,053/458, M 3,909/458, green 5,010/380, rest 637/170.
- ROUND 4/5 (r4/, r5*/): `rest` full length on every twig end made January from 10 m a rusty mop (a bare plant's pictures grow x2.08
  at the default Detail, and a picture's copies keep a line a texel wide: ~60% ink where by rule is ~12%). Tried frame .025/.07/.125 and
  share .55 (top-heavy: outermost-first is from the foot). KEPT: `rest` draws only the twig's TIP (tips 0.4 = 10 cm, 3-4 buds), back 0.4,
  frame .03, every twig end. Twig colour lightened to sit with the body's bark as it renders (#927647 / #7a5238). model.twig 0.007
  (the body's strip tapers to a point at the twig's end, so it does not show under the part; 7 mm joins the tip best).
- STATE NOW: stages rest (Oct-Feb), bud (Mar), flower (Apr), green (May, female only); June-Sept nothing (BARE_OF_PARTS month 7).
  check_woody 0 wrong: bud 2,357/410, flower F 3,053/458 M 3,909/458, green 5,010/380, rest 301/58.
- NEXT: full picture sets r6 (Lifelike + default, before/after, male), zooms; tests rows (MADE (3,4,5,1?), BY_RULE, BARE_OF_PARTS 7);
  probe_tests.py; cost; sheets; report.
- tests rows added: MADE "Salix discolor": (1, 3, 4, 5); BARE_OF_PARTS 7; BY_RULE ((3, "bloom_card"), (4, "bloom_card")).
  work/probe_tests.py over the test's scenes: no errors; by rule 383 bloom cards in March and April; July nothing; feet on twigs
  (off 0, turned 0); near: Jan 62 full + 538 lighter (Lifelike), 52 + 123 (default); Mar 16 + 176 / 7 + 81; Apr 12 + 128 / 5 + 61;
  May 7 + 185 / 3 + 92; wind within 0.5 px; grown 1.51 / 2.07 = gain; sheets over the run 36 (the test allows 38: the NEXT model passes it).
  sheet cover: bud 2.0%, flower 3.3%, green 11-15%, rest 3.7%.
- kinds: test row (x -15..15 step 6, y 0): 1 female + 5 male; row 0,3..15: 3 + 3; 20,000 places: 50.25% female.
- COST: yard/table.txt (work/yard_scenes_w.py + work/yard_measure_w.cjs; 25 plants, willow by rule v made (female)).
  Across the yard +2,340..3,588 tris (+0.9..1.4%), +2..3 draw calls. Beside the willow (0.7 m): default +40..48k (the 45,000 budget),
  Lifelike +60..103k: +27% of a frame in Jan/Mar/Apr at default, +32% May; Lifelike +27% Jan, +37% Mar/Apr, +45% May.
- ROUND 6/7: lighter open catkins have 8 flat points each (tuft) and a blunt outline; seed cases brighter; male yellower.
  check_woody 0 wrong: bud 2,357/410, flower F 3,053/554 M 3,909/554, green 5,010/380, rest 301/58.
- FINAL PICTURES (after this point re-shoot only if the model changes): v459/before, v459/after (Lifelike), v459/before1, v459/after1
  (default Detail); 23 after each (19 + 4 male April), 19 before each. Sheets: v459/sheet_march_{lifelike,default}.jpg,
  sheet_year_{lifelike,default}.jpg, sheet_sexes_april_{lifelike,default}.jpg (work/sheets_w.py).
- NEXT: named tests; report.
- NAMED TESTS run 1 (after the model's last change to geometry): 13 modules, 386 run, 1 failed (the expected
  tests.test_hand_models ... test_the_queue_is_what_its_script_writes: queue.md says 54 made, the script now writes 55), 1 skipped.
  logs/named_1-results.txt. tests.test_woody_parts alone: 59 run, 0 failed (logs/woody_parts_1-results.txt).
- woody_shots.json row final (year list with January). sheet_swap_lifelike.jpg (4.0 m v 4.7 m). Timing: first showing of a month
  54-139 ms for three sheets in software (467 ms the very first, with its shaders).
- Bebb's as a row: see the report (leafy stalk under a flowering catkin, an in-leaf flowering stage built without the twig, the
  flask's own stalk as a number, small bud, red twig and orange scale, lean ~1.3).
- LEFT: final named test run; report (SubagentHandback).

## FINAL STATE (22 Dec, late) — everything below is DONE and on disk; only the report is left
- Files: html/scene3d/22n-willows.js (new, 392 lines; copy in work/22n-willows.final.js), html/scene3d/chunks.js (+1 line, 222),
  tools/hand_models/woody_shots.json (+1 row, 4 lines), tests/test_woody_parts.py (3 rows changed, 1047 lines). Nothing else touched.
  The layer (22k-woodyparts.js) is unchanged.
- FINAL NAMED TESTS: 13 modules --all: 386 run, 1 failed (expected: test_the_queue_is_what_its_script_writes), 0 errors, 1 skipped
  -> RESULT: FAILED for that one alone (logs/named_final-results.txt). Baseline before any change: 386 run, 0 failed, RESULT: OK.
  check_woody --all: 2 models, 0 things wrong (logs/check_woody_final.txt). Probe: logs/probe_final.txt.
- Pictures: before/ after/ (Lifelike), before1/ after1/ (default); sheets sheet_march_*, sheet_year_*, sheet_sexes_april_*,
  sheet_swap_lifelike.jpg; row/ (six willows in a row: M F M M M M at x -12.5..12.5 step 5; April and May pictures).
- One-plant screen-pass triangles (after/counts.json v before): across the yard Mar/Apr 12,434 -> 14,502 (Lifelike), 8,148 -> 10,488
  (default); near the eye 18,790 -> ~106,700 and 9,758 -> ~51,300 (the layer's caps 100,000 / 45,000).
- Sheets a year: female 12, male 9 = 21 with both in a yard.

## LAST STATE (final, after two small changes made after "FINAL STATE" above) — only the report is left
- After the first final run: the silver bud's tip rounder (handEgg p 0.8 -> 0.62), the female's catkins a greyer green
  (ovary #a6b98a, stigma #d2dba2). EVERY picture re-taken with the final model: before/ after/ before1/ after1/ swap/ row/;
  sheets rebuilt (sheet_march_*, sheet_year_*, sheet_sexes_april_*, sheet_swap_lifelike, sheet_row_default).
- FINAL NAMED TESTS on the final files: 13 modules --all: 386 run, 1 failed (expected: test_the_queue_is_what_its_script_writes),
  0 errors, 1 skipped (shallow clone) -> RESULT: FAILED for that one (logs/named_final-results.txt; the repo's test-results.txt is this run).
  21 other modules that read chunks.js, fast tier: 470 run, 0 failed, RESULT: OK (logs/others_fast-results.txt; run before the two
  small changes). check_woody --all: 2 models, 0 things wrong.
- The cost table (yard/table.txt) and the probe (logs/probe_final.txt) were measured before the two small changes, which move no triangle
  count (check_woody prints the same numbers).
