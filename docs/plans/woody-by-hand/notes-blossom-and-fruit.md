# notes_bloom.md — how a woody plant's blossom, fruit and other showy parts are drawn

(Working notes of the second agent on this part; the first was cut off and left
blossom/summary.txt + check.js, near_tris.mjs, numbers.py. Each claim below is
marked CHECKED (read in the code by me) or UNCHECKED (from the draft).)

Started 22 Dec 2026. Files to read: 15b-anchors.js, 15c-woodybloom.js,
15d-woodyfruit.js, 15h-clusters.js, 05-flowers.js, 15-florets.js, 15g-petals.js,
15i-backs.js, 15f-nodding.js, src/scene_contract.py, src/scene_*.py,
tests/test_flower_clusters.py, tests/test_bloom_anchors.py.

## 1. Read whole and CHECKED: 15b-anchors.js (191 lines), 15c-woodybloom.js (363), 15d-woodyfruit.js (212), 15h-clusters.js (451)

### Where on a crown a cluster is put (15b-anchors.js)
- `bloomAnchors(p, count, month)` 15b:124-143. Order: vineAnchorsFor / succulentAnchorsFor / pondAnchorsFor first
  (125-128); then a herb's noted body -> `_stemTips` (129-133); then `vineHostOf(p)` (the woody body's frame + geos)
  -> `_crownPoints(geos)` -> `_toScene(pts, woody, false)` (134-142).
- A shrub out of leaf: `leafless(p, month)` and plant_type shrub and geos.length > 1 -> only geos[1] (its stems) 138-140.
- `_crownPoints` 15b:63-96: FIRST returns `geos[0].userData.crown` if the body left one (03d-woody.js) line 65;
  otherwise a 16-bearing x 6-height-band grid from 25% of height up, outermost vertex in each cell (max 96 points),
  visited in steps of 5 so any few are spread round.
- An anchor is {x,y,z,nx,nz,top} (+ `down` points of the stem for herbs): a POINT and the way OUT from the plant's
  middle horizontally (15b:107-108). NOT the twig's own direction: nothing says which way the shoot runs.
- `woodyBloomCards(p)` 15b:176-182: tree/shrub/vine: r = max(0.15, canopy_m/2), h = max(0.2, bodyHeightOf(p));
  byCrown = round(pi*r*(r+2h)*0.7*WOODY_BLOOM_PER_M2); min(WOODY_BLOOM_MAX, max(8, flowering_stems||0, byCrown)).
  WOODY_BLOOM_PER_M2 = 14, WOODY_BLOOM_MAX = 500 (15c:36-37).
- `woodyBloomCount` (15b:151-155, max 90) is the OLDER count, used by the florets path (not cards).
- `woodyBloomGain(p)` 15b:163-171: vine 1.8; tree/shrub max(1, min(2.5, 1 + (height_m-1.5)/3)); others 1.

### The card (15c-woodybloom.js)
- `woodyBloomApplies(p)` 15c:70-75: own body (woodyKeyFor | crownKeyFor | vineReadFor) AND p.flower_arch AND NOT
  p.inflorescence_form; or denseClusterApplies (a wildflower's).
- `buildWoodyBlooms(plants, month, terrain)` 15c:260-359.
  - arch = flower_arch if in FLORET_ARCHITECTURES else 'cyme' (264)
  - petals = clamp(petal_count, 0..60), default 5 (269)
  - d = clamp(flower_diameter_cm || 2, 0.15..20)/100 (270)
  - natural = min(woodyClusterSize(arch, d, florets_per_head||1), 9 m for tree/shrub) (272-273)
  - tree = p.drawn.body === 'crown' || plant_type === 'vine' (276); reach = natural * (tree ? gain : min(1.5, gain)) (277)
  - mask `_wbMask(arch, petals, d/natural, florets_per_head)` (283): key = arch|min(12,petals)|share(1/16 steps)|has(<=140) (127):
    ONE 128 px picture per distinct key, shared by every species with the same four characters; mips by _wdMip.
  - spec for the near form: {arch, petals, shape: petal_shape, sym: flower_symmetry, sh, has, centre: flower_center_color, aspect} (288-292)
  - anchors = bloomAnchors(p, 500, month) (293); n = min(anchors.length, woodyBloomCards(p)) (306)
  - each card: pick anchor by stride 7 + seed (308); jit 0.85..1.15; sx = reach*jit, sy = reach*jit*1.1 (313);
    lean 0.25..0.75; hang = p.drawn.catkins_hang && petals < 3 && arch === 'spike' (319); out = tree ? 0.6 : 0.35 (320)
  - colour: the ONE p.flower_color, as the instance colour (305, 346)
  - geometry: `_wbCardGeo(crossed)` = 1 quad (2 tris) or 2 crossed quads (4 tris) for raceme/spike/panicle/whorl (43, 241-256)
  - placement 333-344: Y = (nx*lean, hang?-1:1, nz*lean); long: Z random spin; else Z = (nx, 0.55, nz);
    position = anchor + n*ox*out, then down the card's Y by 0.27*sy (0 when hanging) (341-342)
  - mesh = instancedMesh(geo, count, material, false) (328): 4th arg false. userData.part = 'bloom_card'.
  - hands mesh + specs to nearBloomsRegister (356).
- material `_wbMaterial` 15c:215-238: MeshStandardMaterial, roughness 0.62, alphaMap = mask, alphaTest 0.4, map = relief shade,
  emissive lift of the instance colour 0.22 (0.45 at night), `aGone` collapses a card in the vertex shader, applyLeafLight(PETAL_TRANSLUCENCY).
- `_wbFlower` 15c:85-116: petals drawn as ELLIPSES (pw = r*min(0.42, 2.4/n), length r*0.5) -> on the card every petal is an ellipse whatever petal_shape says;
  centre dot r*0.22, relief centre 'rgb(176,160,70)' (yellow-green) multiplied in.
- catkin mask: arch 'spike' and petals < 3: 260 dots in one soft column (150-157).
- `woodyClusterSize(arch, d, n)` 15c:62-66: solitary/head: d; long: max(2.2d, d*n^0.8*0.55); else max(1.6d, d*sqrt(n)*(cyme?1.3:1.15)).

### Near the eye (15h-clusters.js)
- NEAR_BLOOMS 15h:49-57: reach [0, 2.6, 4.2] m by Detail (QUALITY 0/1/2); most [0, 44, 110] clusters at once (WHOLE SCENE);
  florets [0, 30, 48] per cluster; keep 1.15; every 160 ms; cone 0.33 (cos^2, 55 deg half-angle); beside 6 (x as far, squared).
  STYLISED -> reach 0 (382).
- `nearChoice(d2, shown, reach, keep, most)` 15h:156-163: within reach comes in; already shown stays to reach*keep; nearest `most` win.
- `stepNearBlooms(t)` 15h:375-437: every 160 ms recomputes; a pool = one InstancedMesh per clusterKey, capacity NEAR_BLOOMS.most[2] = 110 (412);
  pool.castShadow = false, receiveShadow = true, frustumCulled = false; copies the card's matrix and colour each frame (431-436).
- `clusterGeometry(spec)` 15h:190-320: solitary/head = one lifelikeFloret (fine petal, lod 2) + lifelikeDisc centre in flower_center_color
  (or the flower's own colour x0.72) (230-239); catkin && spike = one lumpy column 9 rings x 7 segs = 126 tris (240-257);
  else n = clusterFlorets(...) florets on clusterPlan + buds (octahedron) on top BUD_SHARE 0.16 of raceme/spike + threads (258-311).
- `_clusterFloret(spec)` 15h:170-179: big = sh >= 0.18 -> fine petal up to 12; else mid petal up to 6; tubular -> _buildFloret tube.
  NB a cluster floret has NO centre disc and NO recorded centre colour (only solitary/head gets `centre`).
- FLORET_GAIN_MAX 2.2 (63): fewer florets than would cover are drawn larger.
- colour: one instance colour; a vertex with alpha 0 keeps its own (stalk green '#6f8a4c') (322-343). So TWO colours per near cluster
  are possible only as "own" vertex colours baked into the geometry (the same for every species sharing the key).

### Fruit (15d-woodyfruit.js)
- `woodyFruitApplies(p)` 15d:69-72: fruit_color AND own body (woodyKeyFor | crownKeyFor | vineReadFor).
- `fruitInSeason(p, month)` 15d:58-66: 'on' in fruit_start..fruit_end (wraps the year); 'held' from fruit_end+1 to fruit_held_until; else null.
- constants 15d:43-54: PER_M2 14, MAX 400, HELD 0.6, GAIN 1.4, GAIN_MAX 1.8, WINTER 0.8;
  SIZE m: berry .035, pome .05, hip .055, strig .07, raceme .1, cherry .06, flat_cluster .09, aggregate .025, strawberry .025;
  HANGS: strig, raceme, cherry, berry.
- texture `_wfTexture(form)` 15d:78-116: berry/pome/hip painted here as bunches of 5/5/3 balls on a 64 px canvas, stalks to top centre;
  other forms from makeFruitTexture (11-fruit.js). generateMipmaps = false, LinearFilter ("no smaller copies").
- material 15d:119-139: map = that texture, alphaTest 0.45, roughness 0.38, DoubleSide, emissive lift 0.14 (0.3 night). No alphaMap, no relief.
- `woodyFruitCards(p, held)` 15d:142-147: round(pi*r*(r+2h)*0.7*14*(held?0.6:1)), min 6, max 400.
- `buildWoodyFruit` 15d:149-208: groups BY FORM ONLY (161) -> one mesh per fruit form across all species; colour = fruit_color,
  x0.8 when held and lightness < 0.6 (167); size = SIZE[form] * (tree ? woodyBloomGain : min(1.8, 1.4 + max(0, h-1.5)/4)) * (0.8..1.2);
  anchors stride 11; single card always (`_wbCardGeo(false)`, 180); Y = straight up or straight down (187); userData.part = 'fruit_card'.
- NO nearBloomsRegister call -> fruit has NO near form. NO ripening (one colour). NO count per bunch from the catalogue.

## 2. Read whole and CHECKED: 05-flowers.js (740), 15-florets.js (575), 15g-petals.js (296), 15i-backs.js (496)

### The dispatcher: buildFlowers (05-flowers.js:278-451)
- form = inflorescence_form (graminoid) else flower_form (292-293).
- carries = woodyBloomApplies(p) (297); described = floretsApply(p) (303).
- skip if no flower_color, or (no billboard for the form AND not carries AND not described) (304). => flower_form 'none' is still drawn
  when the plant has a flower_arch (comment 294-296: "a poplar's catkins are recorded flower_form 'none', which the pollinator logic reads, and are still drawn").
- THE SEASON GATE (306-314): bs = bloom_start; be = bloom_end (graminoid: max(bloom_end, fruit_end, 12));
  `if (!bs || ((month < bs || month > be) && !holdsSeedHead(p))) continue;`  -> whole months, no wrap across the new year, on/off.
- noddingApplies(p) -> buildNodding (316, 333); pondOwnsFlower (317).
- floretsApply(p) -> `(carries ? carded : modelled).push(p)` (323-328): carded -> buildWoodyBlooms (332); modelled -> buildFlorets (331).
- everything else: one billboard quad per bloom by flower_form (the 15 FLOWER_FORMS textures, 64 px, MeshBasicMaterial unlit) (335-450);
  n = qn(tree 10, shrub 8, grass 5, else 7) (366-369).
- So flower_form's ONLY drawing role is the billboard fallback (Stylised, or a plant with no flower_arch). With a flower_arch, flower_form decides nothing.

### floretsApply (15-florets.js:307-309): `!STYLISED && !!p.flower_arch && !p.inflorescence_form`.
- FLORET_ARCHITECTURES (39-40): solitary, raceme, spike, panicle, corymb, umbel, head, cyme, whorl. PETAL_SHAPES (41): narrow, oval, notched, tubular, lipped, reflexed.
- buildFlorets (311-504) is the floret-at-a-time path: for a tree/shrub WITHOUT its own body, heads = qn(grown * woodyBloomCount(p)) (376-379), max 90.
  This path is the one with discs in flower_center_color (357-358, 449-455), backs (15i-backs.js) and stalks.
- PETAL_TRANSLUCENCY 0.8 (513). floretMaterial: roughness .62/.55, emissive lift of instance colour .22 (.45 night).

### 15g-petals.js: the near petal
- `_petalProfile(shape, t)` 55-69: three outlines only: 'narrow' (strap, blunt end), 'notched' (broadest at 3/4, from a claw),
  and everything else ("oval, reflexed, lipped: broadest past the middle, a rounded tip") = pow(sin(pi*t^0.82), 0.72), which is 0 at the tip;
  the last row is held to >= 0.2 of the half-width (82) and its corners drawn back 0.07 len (91). At the mid tier (rows 3, cols 1) the
  outer third of an 'oval' petal runs from 0.83 of its width to 0.2: A POINT. (Shrubby cinquefoil's "more round than pointy".)
- lifelikeFloret(petals, shape, symmetry, tier) 136-178: mid = 3 rows x 1 col (6 tris a petal), fine = 4 x 2 (16 tris). Bilateral = banner, 2 wings, keel.
- pigment is a GREY gradient (0.8 + 0.26 t^0.7, midvein x0.9, edge x1.05, throat x0.82) as RGBA vertex colour, multiplied by the ONE instance colour (95-100).
  => no second hue on a petal (a pink outside / white inside is not expressible).
- lifelikeDisc 186-217 (dome) / `_stamenBoss` 222-266 (14 filaments + anthers; its own baked colours 0.72,0.78,0.6 ... 1.25,1.2,0.85, times the centre colour).
- PETAL_BUDGET [0, 90000, 220000] (51) is for buildFlorets' meshes only (15-florets.js:472-476), NOT the near clusters.

### 15i-backs.js: backs and stalks
- flowerBack(p, arch) 96-101: 'involucre' for a head, 'calyx' for a solitary flower of CALYX_GENERA
  {dryas, rubus, potentilla, fragaria, viola, lysimachia, campanula, rosa, geum, linum} (53-54), else 'neck'; '' for a cluster's florets.
- Called ONLY from buildFlorets (15-florets.js:317-318, 328). The card path (buildWoodyBlooms) and the near clusters (15h) draw NO back, NO calyx, NO stalk to the twig.
  (grep to confirm below.)
- BACK_BUDGET [0, 40000, 110000] (90).

## 3. CHECKED: the scene side, the season, the tests

### What the scene gives each plant (src/scene_contract.py `_plant_scene_dict`, 506-634)
- flower_color, flower_form (532-533); bloom_start/bloom_end from `_bloom_window` (332-339: parsed from bloom_period by `_bloom_months` 318-329;
  a plant with a flower_form but no bloom_period gets 6..9); fruit_color, fruit_form (535-538); inflorescence_form (544);
  flower_arch, flower_symmetry, petal_shape, petal_count, florets_per_head, flower_diameter_cm, flower_center_color, flower_height_frac (550-557);
  flowering_stems (561); fruit_start/fruit_end/fruit_held_until from `_fruit_window` (342-350, from fruit_period + fruit_held_until);
  bark_color, fall_color, bark_texture, leaf_surface, leaf_size_cm, leaf_shape, leaf_arrangement, branching, woody_stems, crown_shape, crown_clear, limb_habit,
  head_length_cm, head_width_cm, head_count, head_color, head_attitude, leaf_data_source (570-619); genus, species (522-525).
- `_fruit_window` docstring (343-345): "Only fleshy-fruited species carry a fruit_color (curated), so dry-fruited plants (acorns, cones, catkins) never grow berries".
- The `drawn` block: shrub_habit.apply_shrub_habits (886-887), tree_habit.apply_tree_habits (890-891), vine_habit.apply_vine_habits (868-869);
  `catkins_hang` is set ONLY in tree_habit.drawn_block (src/tree_habit.py:118), genus in HANGING_CATKINS = (populus, betula, alnus, corylus) (65).
  => a SHRUB alder, hazel or bog birch gets no catkins_hang (its catkins would stand).
- The season: scene_season.apply_seasons (903); plant.season {look, t, up}; woody: bare / young / green / turning by the pack's frost dates (scene_season._woody 160-169).
  The scene is built for the 21st of the month (src/scene3d_window.py:384, scripts/render_yard.py:339).

### How the season decides what shows in a month
- Flowers: `month` in bloom_start..bloom_end, whole months, all or nothing (05-flowers.js:306-314). No bud stage, no fading, no "first week".
- Fruit: fruitInSeason: 'on' fruit_start..fruit_end; 'held' to fruit_held_until at 0.6 of the bunches, x0.8 darker if not pale (15d:58-66, 167-168).
- Leaves: plant.season.look (01d-season.js leafless 47-50); a bare shrub's anchors are its shoot ends (15b:138-140), a bare tree's its branchGeo's (04-quality.js:751).
- Graminoid seed heads only: holdsSeedHead = inflorescence_form && look 'dry' (01d-season.js:106-108). Nothing of the kind for a woody plant.
- The season never changes height_m (bodyHeightOf = fullBodyHeightOf x seasonUp, and `up` is only a herb's: scene_season._herb).

### What the tests hold
- tests/test_flower_clusters.py: NEAR_BLOOMS.reach[0] == 0 and most[0] == 0 (Stylised); most[2] <= 120; florets[2] <= 50 (158-166);
  every one of the 9 architectures has a layout inside the card's frame (|x|,|z| <= 0.5, 0 <= y <= 1) (58-77); buds only on a spike or raceme, above every open flower,
  fewer than a third (86-99); a card is collapsed (`transformed *= 1.0 - aGone;`) and never moved (191-201);
  the spec carries arch, petals, shape:, sym:, sh:, has:, centre:, aspect: (185-189); stepNearBlooms is called typeof-guarded after stepBrush in 08-modes.js (171-177);
  a still chooses first (nearBloomsNow in permaSnapshot) (203-206); no `window.perma` hook in 15h (216-217);
  slow tier: Rosa woodsii (June) and Prunus virginiana (May) are two of the five plants pushed BY RULE (`by_rule=True`), pools 8 < triangles < 6000, colour 4 components (226-300).
- tests/test_bloom_anchors.py: 15-florets.js and 11-fruit.js call bloomAnchors (28-32); anchor stride coprime (34-46); `_stemTips`, `_crownPoints`, `bloomAnchors`,
  `woodyBloomCount`, `woodyBloomGain` exist; gain cap <= 3.0 (55-65); no month compared in 15b-anchors.js (67-71); PETAL_TRANSLUCENCY in [0.5, 1) (76-80).
  NB CLAUDE.md cites this file for "flower_form is the pollinator logic's"; the tests that actually hold it are
  tests/test_tree_habit.py:154-165 (Populus tremuloides stays flower_form 'none' with flower_arch 'spike', and 05-flowers.js keeps `(!byForm[form] && !carries && !described)`)
  and tests/test_flower_morphology.py:109-123 (flower_form's vocabulary may not grow past 16 words).
- tests/test_flower_morphology.py:101-107: scripts/seed_flower_morphology.py re-run must reproduce data/plants_master.json exactly
  => flower_arch, flower_symmetry, petal_shape, petal_count, florets_per_head, flower_diameter_cm, flower_center_color, flower_height_frac are AUTHORED IN THE SEEDER, not by hand in the JSON.

## 4. The catalogue for the 44 (bloom2/catalogue44.py -> bloom2/catalogue44.json), CHECKED against data/plants_master.json

- 7 of 44 record a catkin's characters (flower_arch spike, petal_count 0): Salix discolor, S. bebbiana, S. petiolaris, S. interior, Betula occidentalis,
  Populus balsamifera, P. tremuloides. (Draft said seven: right.)
- 12 of 44 record no flower_arch and so flower as NOTHING: Shepherdia canadensis, Elaeagnus commutata (has flower_color #f2c11e, flower_form none),
  Corylus cornuta (flower_color #e58fb0), Pinus banksiana, Juniperus communis, J. horizontalis, Alnus alnobetula, Alnus incana (flower_color #7a5230),
  Betula papyrifera, Larix laricina, Picea glauca, Picea mariana.
- 1 of 44 goes to the nodding layer: Clematis occidentalis (vine, head_attitude nodding, solitary, 4 narrow petals, d 5 cm, centre #e8d76a).
- The other 31 are carded (15c). All carry flowering_stems 14 or none: the count is by crown surface for every one of them.
- 19 of 44 have no fruit_color and so fruit as NOTHING: the four willows, Dasiphora, Betula x2, Corylus (hazelnuts), Pinus banksiana (cones), Alnus x2 (cones),
  Clematis (seed heads), Juniperus horizontalis, Larix, Ledum, Picea x2, Populus x2.
- 25 carry fruit cards: berry 9 (Lonicera x2, Shepherdia, Vaccinium, Elaeagnus, Symphoricarpos x2, Ribes oxyacanthoides, Juniperus communis), strig 5 (Ribes),
  hip 3 (Rosa), flat_cluster 3 (Viburnum x2, Cornus), pome 2 (Amelanchier, Crataegus), raceme 1 (Prunus virginiana), cherry 1 (P. pensylvanica), aggregate 1 (Rubus).
- fruit_held_until: Prunus virginiana 11, Crataegus 11, Rosa x3 3, Viburnum opulus 3, V. edule 1, Elaeagnus 3, Symphoricarpos x2 3, Juniperus communis 4.
- All 44 have a read body (another agent's body_measure/measured.csv, through the real viewer): 10 trees 'crown', 31 shrubs + 1 groundcover 'woody', 2 vines climbing.
  Anchors there (userData.crown length) at Balanced / Lifelike, leafy ends | twig ends: Salix discolor 650|312 / 1239|383; Amelanchier 753|173 / 1044|541;
  Prunus virginiana 586|361 / 1140|468; Rubus 56|18 / 56|18; Rosa woodsii 380|95 / 636|164; Dasiphora 224|101 / 394|284; Viburnum opulus 544|301 / 644|301;
  Cornus 517|157; Elaeagnus 618|131 / 939|361; Symphoricarpos albus 369|106 / 551|330; Lonicera involucrata 201|63; Juniperus communis 413|96 / 621|301;
  Betula papyrifera 2022|207 / 3502|374; Populus balsamifera 2017|207 / 3500|374; Salix bebbiana 1038|135 / 1832|197; Pinus banksiana 737|121.
  => a card count is min(anchors, wanted): a willow or poplar flowering BARE has only its twig ends (S. bebbiana 135 of the 500 wanted at Balanced,
  P. balsamifera 207 of 500, S. discolor 312 of 500).
- The brief's months for Clematis occidentalis (bloom 6-7) do not match the scene's parse of its bloom_period 'May-Jun' (5-6); the pictures were taken in May.

## 5. The earlier agent's scripts, re-run (results agree with its summary)
- near_tris.mjs: triangles of ONE near cluster, Balanced / Lifelike: catkin 126/126; Rubus 326; Amelanchier 536; Prunus virginiana 890; Lonicera dioica 306;
  Rosa woodsii 286; Dasiphora 646; Viburnum opulus 996/1542; Cornus 726/774; Symphoricarpos albus 264; Lonicera involucrata 246.
  => worst case here 110 x 1542 = 169,620 triangles at Lifelike (44 x 996 = 43,824 at Balanced) for one highbush cranberry near the eye;
  now/counts.json agrees: viburnum_opulus_m5_close 177,336 against 7,716 whole = 169,620 more. THE NEAR CLUSTERS HAVE NO TRIANGLE BUDGET, only the count caps.
- check.js: cards wanted: S. discolor 500, Amelanchier 500, P. virginiana 500, Viburnum 393, Cornus 346, Symphoricarpos 87, Rubus 39, Rosa 143, Dasiphora 63,
  L. involucrata 178, P. balsamifera 500, S. bebbiana 500. Fruit on/held: Amelanchier 400/342, P. virginiana 400/400, Viburnum 393/236, Cornus 346/208,
  Symphoricarpos 87/52, Rubus 39/24, Rosa 143/86, L. involucrata 178/107. fruitInSeason({8,9,held 11}) for Sep..Apr = on, held, held, null...
  clusterPlan('raceme', 27, 0.125): 4 buds.
- numbers.py: card sizes drawn (life x gain): S. discolor 8.2 x 9.1 cm (life 5.5 cm x 1.5); Rubus 3.1 x 3.4; Amelanchier 15.1 x 16.6; P. virginiana 15.0 x 16.5;
  L. dioica 6.9 x 7.6 (x1.8); Rosa 5.0 x 5.5; Dasiphora 12.3 x 13.6; Viburnum 11.3 x 12.5; Cornus 9.1 x 10.0; Symphoricarpos 1.5 x 1.6 (!); L. involucrata 4.9 x 5.3;
  P. balsamifera 14.6 x 16.0 (x2.5); S. bebbiana 13.7 x 15.1 (x2.5). Fruit: Rubus 3.5 cm; Amelanchier 9.0; P. virginiana 18.0; L. dioica 6.2; Rosa 7.7; Viburnum 16.2;
  Cornus 16.0; Elaeagnus 6.2; Symphoricarpos 4.9; Juniperus 4.9; L. involucrata 5.3.
  NB numbers.py does not know the nodding layer: its "FLOWER card" line for Clematis occidentalis is wrong (it is a bell, 15f-nodding.js, 9 cm long = 5 cm x 1.8).

## 6. Seen in the pictures (now/, near/) - what is drawn today
- Salix discolor March and April: identical cream spindles floating beside the twig ENDS, none along a twig, none attached (near/salix_discolor_m3_bud_macro, m4_catkin_surf).
- Salix bebbiana April: a dozen cream spindles in the air near a few ends (near/salix_bebbiana_m4_catkin_macro). Populus balsamifera April: red specks (near/populus_balsamifera_m4_catkin_macro).
- Amelanchier May: sparse racemes of about 7 white flowers among the leaves (near/amelanchier_alnifolia_m5_flower_macro).
- Prunus virginiana May: narrow upright columns of small white flowers; August: flat pictures of 8 dark balls on a string (near/..._m5_flower_macro, _m8_fruit_macro).
- A FAULT SEEN AND FOUND IN THE CODE: the hanging fruit forms are drawn UPSIDE DOWN. The picture is painted with its stalk to the top of the canvas
  (11-fruit.js:69 raceme, :59 strig, :81 cherry; 15d:97-99 berry), and for _WF_HANGS forms the card's Y is set to (0,-1,0) (15d:187) with its foot at the anchor (192),
  so the stalk end is at the bottom: chokecherry strings and snowberry bunches hang from their last berry with the stalks pointing at the ground
  (near/prunus_virginiana_m8_fruit_macro.jpg, near/symphoricarpos_albus_m9_fruit_macro.jpg).
- Symphoricarpos albus July: pink specks 1.5 cm; September: identical bunches of five grey-white balls.

## 7. More CHECKED facts found while answering the notes

- A woody cluster is pushed OUT from the shoot's end by a share of its whole card's width: `ox: fit ? Wd * jit : sx` (15c:316), `out: tree ? 0.6 : 0.35` (15c:320),
  position 15c:341-342 (and dropped 0.27 of its height down its own axis unless it hangs). `fit` exists only where head_length_cm was read, and for a tree or shrub
  L is 0 (15c:280), so a catkin, which fills a fifth of its card's width (hw 0.1 each side, 15c:152), stands in the air: Bebb's willow's card is 13.7 cm wide, pushed 8.2 cm out.
- No twig direction reaches a cluster: woodyEnds (03d-woody.js:596-608) keeps {x,y,z} of the END of a shoot or a leaf card; the body had the whole shoot
  (G.shoots [{a,b}], 03d:638, 03e:326/336) and each card's tip (G.tips, 03d:585) and drops the rest. One cluster to an end, never along a twig.
- A cluster's flowers near the eye have NO centre: `spec.centre` is read only for solitary/head (15h:230-239); `_clusterFloret` (15h:170-179) is petals alone.
  On the card every flower's centre is one fixed yellow-green (15c:115).
- 'tubular' is drawn as a star of five stub tubes (`_buildFloret`, 15-florets.js:108-117: "radially arranged tubes on a small head (a thistle)"), and the
  tubular branch comes before the bilateral one, so a honeysuckle's two-lipped tube is five stubs in a ring. On the card it is five ellipses.
- A cyme near the eye is "flowers over a ball" (15h:129-136): a dogwood's flat-topped cyme is drawn as a globe (near/cornus_sericea_m7_flower_macro.jpg).
- Every flower of a cluster is one size (x0.85..1.15) and one geometry (15h:267, 272-277): no ring of large sterile flowers round small ones.
- Cards and near clusters and fruit do not sway (no applyWindShader in 15c/15d/15h; the leaves' presets have wind 0.06 shrub, 0.07 crown, 04-quality.js:400-411)
  and cast no shadow (instancedMesh(..., false), 02-plants.js:257-261; pool.castShadow = false 15h:413).
- A pale fruit cannot be pale: the picture is a grey ramp #fff -> #d2d2d2 -> #6e6e6e (`_fruitBall`, 11-fruit.js:33-41) multiplied by the one fruit_color,
  so a snowberry or a dogwood berry is light grey to dark grey (near/cornus_sericea_m8_fruit_macro.jpg). The same multiply makes a dark fruit's highlight dark: no shine.
- 80 woody rows in the catalogue, 53 with flower characters, 31 distinct card pictures: Saskatoon's card is the six currants' (raceme|5|0.25|12),
  the bracted honeysuckle's is the raspberry's (cyme|5|0.375|4), highbush cranberry's is birch-leaved spirea's, the three roses share one, six willows one.
  'berry' is one fruit picture for 13 woody species (18 in the catalogue).
- Edmonton's pack: last spring frost 05-15, first fall frost 09-16 (data/regions/edmonton/region.json) -> on the 21st of each month a woody plant is
  bare in Jan-Apr and Oct-Dec, young on 21 May (t 0.46), green Jun-Aug, turning on 21 Sep (t 0.9) (scene_season._woody; offsets 66-72).
  So April catkins are on bare twig ends (few), May ones among young leaves at full leaf size.
- Who else reads the fields (grep of src/, db and scene_contract aside): flower_color -> card_months.py:69 (the 3D card's "in flower" row), plant_directory.py:155,
  scene_dossier.py:245, site_facet_values, forage_calendar, flower_colour, garden_list, colour_checks; flower_form -> bee_habitat, forage_calendar, what_it_feeds,
  bed_composition, plan_layers, docent, site_facet_values; fruit_color -> card_months.py:74, plant_directory.py:167, plant_page_sections.py:219, scene_dossier.py:247;
  fruit_period and fruit_held_until -> what_it_feeds (224), phenology, design_goals...; bloom_period -> habitat_score, forage_calendar, design_critic and 20 more.
  flower_arch, petal_shape, flower_symmetry -> data_quality only (vocabulary). flower_diameter_cm, florets_per_head, petal_count, flower_center_color,
  flower_height_frac -> nothing but the scene. flowering_stems -> herb/grass/succulent habit.
- A plant made by hand leaves every general layer: 04-quality.js:677 (before the bodies), 829-832 (before buildFlowers/buildFruit). buildHandLayer never calls
  noteVineHost, so a made shrub is a vine's host only as "the scene's ellipsoid" (22-vines.js:158-162), bloomAnchors returns null for it, and it is not in
  the contact-shadow list (04-quality.js:815-817 reads byKind.tree and byKind.shrub).
- The kit's `pig` part has a second colour for a sheet's other face (`aBack`, 15j-byhand.js:134-141, 515) and `fuzz` hair cards; handPhase(month, start, end) (15j:554-559).
- The brief holds 31 shrubs, 10 trees, 2 vines and 1 groundcover (creeping juniper, a woody mat), not 3 vines.

## 8. THE 18 NOTES: could the present machinery draw it, given better parts?
("better parts" = a better picture or geometry put into a slot that exists: the card's mask, the near pool's cluster, the fruit card's picture.)

1. Salix discolor (starred): buds that open progressively then green seed heads; the white bud is the plant. CANNOT. One generic catkin, the same in March and
   April, nothing in May, no seed (no fruit_color), in the catalogue's cream not the silver clicked; on twig ends only (312 at Balanced), 2 cm off the end.
   Stages inside and after the window, a part along the twig and a part in its own colours are each missing. A better catkin shape alone would fit the slot.
2. Rubus idaeus: "appear smaller in the pictures than in the graphic". COULD, by numbers: the fruit is drawn 2.5 cm x 1.4 (2.8 to 4.2 cm), a wild raspberry is
   1 to 1.5; the flower cluster is at life size. But the size is the FORM's (aggregate) and the plant type's, not the species': nothing records a fruit's size.
   (Which part "these" means is not certain.)
3. Amelanchier alnifolia (starred; ticked habit, size, count, cluster): COULD for the cluster: a raceme records 12 flowers and 6 are painted on the card, 7 built near;
   a fuller raceme fits both slots. The bush cannot be "white all over": 500 cards cover about 5% of a 40 m2 shell, and leaves are at full size on 21 May.
4. Prunus virginiana (starred): dense flower clusters COULD (a fuller raceme in the slots; it would still stand up, never arch: `hang` is a tree catkin's only).
   Sparser berry clusters COULD (a new picture, though shared by the form). Green to red to black CANNOT (fruit is 'on' or 'held', one colour, nothing before
   fruit_start). Shiny CANNOT (a flat tinted picture; no fruit near the eye). And its strings hang upside down today.
5. Lonicera dioica (ticked nearly everything): CANNOT in full. Its flower is drawn as five stub tubes in a ring; a true two-lipped tube would be a better part
   in the floret slot (shared by every tubular flower). The cup of joined leaves under the cluster, the run from yellow to red, the berries seated in that cup
   are outside what a cluster or a fruit card is.
6. Rosa woodsii ("pretty decent"): it DOES, and COULD better: the rose is the one case the near slot draws whole (fine petals, a boss of stamens in the recorded
   centre colour). Missing: sepals and a stalk (15i-backs.js is not called for cards). 'place' CANNOT change: outer third of shoot ends only.
7. Dasiphora fruticosa: petals rounder. COULD: the 'oval' outline closes to a fifth of its width at the tip (15g:67-68, 82); a rounder outline is a better part
   in the same slot (it changes every 'oval' flower not made by hand), and a centre is a small addition. The card already paints round petals.
8. Viburnum opulus: large false flowers round small true ones. CANNOT as it stands: one flower size and one floret to a cluster, and its card picture is
   shared with a spirea. A made cluster keyed by species would fit the card and the pool.
9. Cornus sericea (ticked nearly everything): PARTLY. Its flat-topped cyme is drawn as a ball; its white fruit is grey; its fruit bunch is the form's 9 cm x 1.77.
   Each is a slot's shared drawing: a part of its own is needed for all three.
10. Elaeagnus commutata: the note is the body's. Its flowers are not drawn at all (no flower_arch); fruit is the shared bunch of five on shoot ends.
11. Symphoricarpos albus: pink outside and white inside CANNOT (one colour a cluster, both faces). Berry clusters that differ CANNOT (one picture a form,
    varied only in size and turn). Also 8 flowers recorded, 3 drawn, on a card 1.5 cm wide.
12. Pinus banksiana: "not sure if the model includes cones": it does NOT, and CANNOT: no cone exists in any layer; fruit needs a fruit_color and one of nine fleshy forms.
13. Juniperus communis: the note is the body's. No flower; its berries are the shared bunch of five at shoot ends.
14. Betula papyrifera (starred): the note is the bark's. No catkin and no seed is drawn (no characters, no colours recorded).
15. Clematis occidentalis: CANNOT. A fixed closed four-petal bell in one colour (15f-nodding.js:69-87), no centre, nothing after June: no seed head on any woody plant.
16. Lonicera involucrata: CANNOT. Paired yellow tubes over red bracts, black berries in red bracts: two parts in two colours, where a cluster is one floret in one
    colour (the catalogue's red) and a fruit card one colour.
17. Populus balsamifera: the note is form and bark; "catkins that come from buds": the hanging catkin exists (generic), buds do NOT, and a catkin hangs from a
    shoot's end 8.8 cm out in the air, not from a bud along the twig. CANNOT.
18. Salix bebbiana: how the catkins sit on the branches. CANNOT: an anchor is a shoot's end and the way out from the plant's middle; the twig's own line never
    reaches the flower layer.

Count: could or does 4 (2, 3, 6, 7), partly 2 (4, 9), cannot 8 (1, 5, 8, 11, 12, 15, 16, 18; 17 for its blossom part), not this machinery's 4 (10, 13, 14, and 17's main asks).

## 9. What else holds the general layers (tests/test_woody_render.py, slow tier, html/woody_probe.html; READ 322-491)
- a read shrub's flowers are cards and no florets (356); each card mesh is cut, has >= 8 smaller copies, casts no shadow, <= 4 triangles (358-362); a catkin is 4 (378);
- clusters lie within canopy/2 x 1.08 + 0.05 + their size of the plant (380-388); 8 <= count <= bloom.max (394);
- natural cluster sizes to a third: chokecherry 0.10 m, dogwood 0.06, rose 0.05, cranberry 0.076, catkin 0.055 (397-404); a shrub's gain_max <= 2.0 (406-414);
- fruit: one 'berry' card mesh, count >= 40, cut, no shadow, size within 0.035 x 1.4 x 0.79 .. 0.035 x 1.8 x 1.21 (463-474); held count < on count; a pale fruit keeps its colour held (476-481).
- The probes read meshes by userData.part: 'bloom_card' (+ clusterSizes), 'fruit_card' (+ fruitForm), 'bloom_near'.
- The owner's reference photographs (refs/sheet_salix_discolor.jpg, refs/sheet_salix_bebbiana.jpg, refs/lonicera_dioica/711842.jpg = Aaron Carlson's) show what notes 1, 18 and 5 ask:
  silver buds, then open catkins, then green capsules, all ALONG the twigs at the nodes; Bebb's catkins on short leafy stalks along the twig, then cottony seed;
  the honeysuckle as orange two-lipped tubes with long yellow stamens, red-striped club buds, seated in a cup of joined leaves.
  Karannina Schonwetter's viburnum photograph (refs/viburnum_opulus/208033299.jpg) is of the LEAF.

## 10. Hooks, limits, open questions: see the structured return (kept in bloom2/ as summary_final.txt too).
Not read whole: 15e-heads.js (grepped: denseClusterApplies 129-135 shuts out tree/shrub/vine), 12-seedheads.js (header: graminoid pictures),
05b-grow.js, 20c-brush.js, 08-modes.js (only 792-796), 03d-woody.js before line 540, 03e-crowns.js before line 300, 22-vines.js 140-330.
Not measured: frame time (no graphics card here), the share of a crown its cards cover (my estimate: about 5% for Saskatoon).

## 11. Last checks before the return
- A made plant's ceiling: tests/test_hand_models.py:298 (whole under 95,000 triangles); tools/hand_models/check.py:44 (light 5,200, whole 95,000, heavy 45,000).
- The hand-models skill (.claude/skills/hand-models/SKILL.md:39-43): "Woody plants are not for the kit as it stands ... Its blossom, fruit, catkin, leaf and bark by hand,
  on the crown the woody layers already grow, needs a design of its own first"; and (160-162) a stage is read from the plant's own windows with handPhase, never a month number.
- html/cluster_probe.html:35-66 reads the near pools (key, count, triangles, colour components); html/woody_probe.html:87-112 the cards.
- The return was made from these notes (summary: bloom2/summary_final.txt, 561 words).

## 12. THIRD RUN (22 Dec, after the machine restarted): what was re-checked against the code, and what changed

Re-read whole and found as the notes say: 15b-anchors.js, 15c-woodybloom.js, 15d-woodyfruit.js, 15h-clusters.js.
Re-read in part and found as the notes say: 05-flowers.js 278-451 (the gate at 304-314, carded/modelled 323-328), 11-fruit.js (whole),
15-florets.js 39-41, 104-117, 307-331, 376-379, 472-503, 513; 15g-petals.js 51-178; 15i-backs.js 53-54, 90, 96-101 (flowerBack's only
caller is 15-florets.js:317); 15f-nodding.js 55-87; 15e-heads.js 129-135; 03d-woody.js 547-608, 634-674; 03e-crowns.js 300-381;
04-quality.js 653-700, 740-760, 800-838; 01d-season.js 30-108; 15j-byhand.js 9-72, 544-559, 695-720; 15ia-handcards.js 1-110;
22-vines.js 45-58 (+ grep 358, 412, 444); src/scene_contract.py 318-350, 506-634; src/tree_habit.py 64, 105-119;
src/scene_season.py 55-80, 153-169; tests/test_bloom_anchors.py 20-82; tests/test_flower_clusters.py 40-110, 150-321;
tests/test_tree_habit.py 154-165; tests/test_flower_morphology.py 96-125; tests/test_woody_render.py 340-420, 455-491.
Re-counted from data/plants_master.json: 44 = 31 shrubs + 10 trees + 2 vines + 1 groundcover; 12 with no flower_arch; 19 with no
fruit_color; 7 catkins; 80 woody rows, 53 with a flower_arch, 31 card keys; 'berry' 13 woody / 18 in all. All as the notes say.

CORRECTIONS AND ADDITIONS
- Fruit, wider than the notes said: NO fruit bunch's stalk end is at its twig. The pictures are painted with the stalks meeting at the
  TOP of the canvas (15d:98; 11-fruit.js:59, 69, 81). A hanging form (strig, raceme, cherry, berry: 15d:54) is turned over (Y = (0,-1,0),
  15d:187) with the card's foot at the shoot's end, so the stalks meet BELOW the bunch (seen: near/prunus_virginiana_m8_fruit_macro.jpg,
  near/symphoricarpos_albus_m9_fruit_macro.jpg). A standing form (pome, hip, flat_cluster, aggregate) keeps the canvas upright with the
  shoot's end at 0.3 of the card's height (15d:192), so its stalks meet in the air 0.64 of a card ABOVE the shoot's end: a saskatoon's
  bunch hangs from nothing, a rose's hips carry dark spikes pointing up (seen: near/amelanchier_alnifolia_m7_fruit_macro.jpg,
  near/rosa_woodsii_m9_fruit_macro.jpg).
- A chokecherry is drawn about four times life: the 'raceme' picture has 8 balls each 0.21 of the card across (11-fruit.js:70-75), on a
  card 0.1 m x 1.8 = 18 cm, so each cherry is 3.8 cm. 'raceme' is the fruit form of ONE woody row (chokecherry).
- The pussy willow's card stands about 3 cm out from the shoot's end, not 2: reach 8.25 cm x out 0.35 = 2.9 cm (15c:316, 320, 341);
  its catkin is 1.65 cm wide (a fifth of the card), so the gap between twig end and catkin is about 2 cm.
- The catalogue records second flower colours as WORDS (`flower_colours`: snowberry 'pink,white', bracted honeysuckle 'red,yellow',
  twining honeysuckle 'orange,yellow,red', balsam poplar 'red,green', Bebb's willow 'cream,yellow', chokecherry 'white,cream'), and the
  scene does not carry them: grep finds `flower_colours` in src/colour_checks.py, plant_filters.py, flower_colour.py, db/plants.py,
  db/schema.sql and in no scene_*.py nor any viewer chunk.
- The near cluster's key is wider than the card's: clusterKey (15h:186-189) adds petal_shape, symmetry, centre colour, the card's aspect
  step and QUALITY to the card's four characters. So Lonicera involucrata and Rubus idaeus share a card picture and not a near geometry.
- noddingApplies (15f:55-59) shuts out trees and shrubs: only a vine or a herb can hang a flower by that layer.
- HAND_NEAR (15j:63-70): reach [0, 3.0, 5.0] m, tris [0, 220000, 520000], most 48 of one kind, stage and variant.
- Petal outline at the mid tier (rows 3), half-widths at t = 0, 1/3, 2/3, 1: 0.14, 0.97, 0.83, 0.2; at the fine tier (rows 4):
  0.14, 0.89, 0.98, 0.70, 0.2 (computed from 15g:68, 81-82). A point either way.

## 13. THIRD RUN: more facts checked, and the return as it was made

More CHECKED facts
- A card takes and casts no shadow (instancedMesh(..., false) sets both, 02-plants.js:257-261; 15c:328, 15d:180) and carries an emissive
  lift of 0.22 of its colour (15c:221-228); the near flowers take shadow (15h:413) and have no lift (15h:326-343). So at the swap
  (2.6 / 4.2 m) a cluster in a tree's shade changes brightness.
- A young leaf is full size: the woody bodies draw leaves down (scale 0.001) or whole (03d-woody.js:745; 04-quality.js:740-756), and
  SEASON_LOOK.young changes colour only (01d-season.js:80). On 21 May a saskatoon's racemes stand among full-size leaves.
- The scene sends fruit_start/fruit_end from fruit_period whether or not a fruit_color exists (scene_contract.py:342-350, 565): jack pine
  8-9, blue clematis 8-9, beaked hazel 9, green alder 8-10, creeping juniper 9, two willows 6-7. Pussy willow, Bebb's willow, both
  birches, both poplars record no fruit_period.
- All twelve of the 44 with no flower_arch record flower_form 'none', so not even the billboard draws (05-flowers.js:304).
- Drawn fruit, one fruit on its card: chokecherry 3.8 cm (0.21 of 18 cm), highbush cranberry and dogwood 2.7 cm (0.17 of 16 cm),
  rose hip 2.6 x 3.3 cm (0.34 of 7.7 cm), saskatoon 2.3 cm (0.26 of 9 cm), raspberry 2.4 cm (0.69 of 3.5 cm), snowberry and juniper
  1.4 cm (0.28 of 4.9 cm). Every one larger than life, by its form's constant.
- Camera: PerspectiveCamera(50, ...) (01-core.js:177). A 15 cm card is 2.0 degrees at 4.2 m: about 44 px on a 1080 px view;
  a 1.5 cm snowberry cluster is 7 px at 2.6 m.
- Only Blue Clematis's months differ between the brief (bloom 6-7) and the scene's parse of the catalogue ('May-Jun' -> 5-6); the other
  43 agree.
- The owner's reference sheets, looked at again: refs/sheet_salix_discolor.jpg (silver buds at every node of bare twigs; open catkins
  with pale anthers; green capsules, all along the twig); refs/sheet_lonicera_involucrata.jpg (paired YELLOW tubes over green bracts
  in a leaf axil; twin shiny black berries seated in dark red bracts; the catalogue's flower_color is red #d6453a).
- Pictures looked at this run (near/): prunus_virginiana m5, m7 (leaves only: no green fruit), m8; symphoricarpos_albus m9;
  amelanchier m7; rosa_woodsii m7, m9; salix_discolor m3; salix_bebbiana m4; lonicera_dioica m7; viburnum_opulus m5; dasiphora m7;
  clematis m5; lonicera_involucrata m7; populus_balsamifera m4; cornus_sericea m7.

The 18, as returned: does or could 4 (Rubus by a number; Amelanchier's cluster; Rosa; Dasiphora), partly 2 (Prunus virginiana, Cornus),
cannot 8 (Salix discolor, Lonicera dioica, Viburnum opulus, Symphoricarpos, Pinus banksiana's cones, Clematis, Lonicera involucrata,
Salix bebbiana), the body's or the bark's 4 (Elaeagnus, Juniperus communis, Betula papyrifera, Populus balsamifera, whose "catkins
from buds" cannot either). Section 8 stands, with section 12's corrections.

Not read this run or before: 15e-heads.js and 12-seedheads.js beyond what is cited, 05b-grow.js, 20c-brush.js, 08-modes.js (line 795
only), 03d-woody.js before 540 (but 148-151, 246, 341-376, 430, 515), 03e-crowns.js before 300, 22-vines.js 60-440 (but 358, 412, 444),
22b-vineleaves.js (but 78-86, 122). Not re-run: near_tris.mjs, check.js, numbers.py (five of their numbers recomputed by hand from the
code and four matched to now/counts.json). Not measured: frame time; the share of a crown its cards cover (estimate 3 to 5%).
