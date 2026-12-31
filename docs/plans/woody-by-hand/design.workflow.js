export const meta = {
  name: 'woody-by-hand-design',
  description: 'Trees and shrubs by hand: read how woody plants are drawn now and what the owner asked, design three ways, judge and synthesize one',
  phases: [
    { title: 'Understand', detail: 'four readers: crowns, blossom and fruit, bark and the hand kit, the owner\'s notes with pictures of what is drawn now' },
    { title: 'Design', detail: 'three independent designs from different angles' },
    { title: 'Judge', detail: 'score the three and write one design' },
    { title: 'Verify', detail: 'four reviewers check the written design: the code, the budget and the drawing, the owner\'s notes with the case against, the rules and tests' },
    { title: 'Revise', detail: 'mend the design where the reviewers are right' },
  ],
}

const S = '/tmp/claude-0/s/546886672340/scratchpad'
const ROOT = '/home/user/Prairie-Crocus'
const W = `${S}/wfw`

const CONTEXT = `The setting. Prairie Crocus is a desktop app for designing gardens of native plants, with a 3D preview in three.js (the viewer's classic scripts are in ${ROOT}/html/scene3d/, listed in chunks.js). Since V4.48 a species can be "made by hand": it has a model in HAND_MODELS and its own chunk builds the whole plant through its year from photographs the owner picked; twenty-five herbs are made (${ROOT}/.claude/skills/hand-models/SKILL.md is the procedure; ${ROOT}/.claude/skills/scene-3d/models.md says what a model is; ${ROOT}/html/scene3d/15j-byhand.js is the kit; since V4.54 a made plant beyond 5 m is pictures of its own whole model on cards, ${ROOT}/html/scene3d/15ia-handcards.js). The kit builds ONE plant in units of its own height, at most 95,000 triangles whole, drawn whole within 5 m of the eye. That does not fit a shrub 4 m tall or a tree of 20 m: thousands of leaves on a crown the general woody layers already grow.

The owner, 22 December 2026: "The trees and shrubs work is very important as is the remaining most common edmonton plants". 44 woody plants are on the region's list (31 shrubs, 10 trees, 3 woody vines); the owner reviewed 18 of them on a reference page and starred four (Pussy Willow, Saskatoon, Chokecherry, Paper Birch). ${W}/brief.json holds all 44 with their sizes, months and catalogue facts, and for the 18 the owner's note word for word, what the owner ticked as most wrong, the colours clicked and the photographs picked. The owner wants realism ("9.8 of 10"); said of the herbs made so far: "Models look good in 3d up close. Would like them to look better at a distance too."

What is needed from this work: a design for making woody plants by hand that answers the owner's notes part by part (bud and catkin, blossom cluster, fruit cluster, leaf, bark, the plant's form), looks right close to AND across a yard, stays within a frame budget (a yard may hold twenty shrubs and several trees; the whole made herbs near the eye share 520,000 triangles), and can be run kin together in batches by agents the way the herbs are.

House rules that bind any design: no file over 1,000 lines; nothing the scene builder (src/scene_contract.py build_scene) calls may reach the network; the season never changes a plant's height; never change a catalogue's flower_color or flower_form to make a model draw; a model is the plant's botanical form and nothing of its uses or meaning to any people; anything only a graphics card can settle goes on a list for the owner (nobody here can see a graphics card: pictures are drawn in software); what the Overview, a page and the PDF show comes from one function (so a model must not change a number a person sees). Do NOT edit any file in the repository: write only under ${W}. Do not run the test suite, do not use git, never run pkill or killall (other agents are drawing pictures on this machine).`

const MAP_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string', description: 'the map in prose, 300 to 600 words: how it works, start to finish' },
    facts: { type: 'array', items: { type: 'object', properties: {
      fact: { type: 'string' }, where: { type: 'string', description: 'file:line or function name' } }, required: ['fact', 'where'] } },
    hooks_a_design_could_use: { type: 'array', items: { type: 'string' } },
    limits_a_design_must_respect: { type: 'array', items: { type: 'string' } },
    open_questions: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'facts', 'hooks_a_design_could_use', 'limits_a_design_must_respect'],
}

const READERS = [
  { key: 'crowns', prompt: `Map how a woody plant's BODY is built and drawn: trunk, branches, crown, leaves. Read ${ROOT}/src/tree_habit.py, ${ROOT}/src/shrub_habit.py, ${ROOT}/src/vine_habit.py (what the catalogue's fields become), the woody part of ${ROOT}/src/scene_contract.py (grep for habit), then in ${ROOT}/html/scene3d/: 03b-trees.js, 03d-woody.js, 03e-crowns.js, the woody parts of 04-quality.js (buildPlants and what it calls for trees and shrubs), 22-vines.js, and the woody sections of ${ROOT}/.claude/skills/scene-3d/models.md and of ${ROOT}/.claude/skills/codebase-map/modules.md (grep it for these file names; never read it whole). Say: what is per species, per genus and per archetype; where the leaves come from (cards? shapes? how many triangles a tree and a shrub cost near and far, and how the level of detail changes with distance and with the Detail setting); how instancing works (one geometry per bucket of which key?); how a crown is placed, scaled and coloured through the seasons; where branch tips and crown points are known (anything a blossom, a fruit or a hand-made part could be attached to); how picking, the walker's brush and the year slider find a woody plant's meshes; what a young tree is (the timeline grows them).` },
  { key: 'bloom', prompt: `Map how a woody plant's BLOSSOM, FRUIT and other showy parts are drawn and attached. Read in ${ROOT}/html/scene3d/: 15b-anchors.js, 15c-woodybloom.js, 15d-woodyfruit.js, 15h-clusters.js (flowers near the eye and cards beyond: nearChoice, the pools), the woody parts of 05-flowers.js and 15-florets.js, 15g-petals.js, 15i-backs.js; and what the scene gives each plant for them (grep ${ROOT}/src/scene_contract.py and ${ROOT}/src/scene_flowers.py or whichever scene_*.py holds flower fields; ${ROOT}/tests/test_flower_clusters.py and tests/test_bloom_anchors.py say what is held). Say: where on a crown a cluster is put and how many; what a cluster is near the eye and what it is beyond (and the distances and budgets); what catalogue fields drive it (flower_form, flower_arch, flower_diameter_cm, flowering_stems, fruit fields) and which of them a design must not change; how fruit differs; what exists for catkins, buds, cones and seed heads on woody plants (anything? nothing?); how the season decides what shows in a month. Then, against each of the owner's 18 notes in ${W}/brief.json, say plainly whether the present machinery could draw what the note asks if it were given better parts, or whether it cannot.` },
  { key: 'bark_kit', prompt: `Map two things. (1) SURFACES for woody plants: ${ROOT}/html/scene3d/01b-surface.js (bark classes, the procedural detail textures, plantMaterial), 01c-leaves.js (how a leaf is lit and what its uv means), and how a woody plant's bark and leaf surface are chosen from the catalogue (bark_class and the like: grep ${ROOT}/src/ and ${ROOT}/data/plants_master.json's keys). What bark can and cannot look like now (the owner asks for paper birch's peeling paper that changes with age, and a mature balsam poplar's cracked two-toned bark). (2) THE HAND KIT as a toolbox for woody parts: read all of ${ROOT}/html/scene3d/15j-byhand.js and ${ROOT}/html/scene3d/15ia-handcards.js, and one model for style (${ROOT}/html/scene3d/15x-bearberry.js, a woody mat). Say exactly what assumptions the kit makes that a 4 m shrub or a 20 m tree breaks (units of the plant's height, one merged geometry a plant, the reach and the budgets, the cards' picture sizes, the light build as shadow and handle), and what could be reused as it is for a PART of a woody plant (a leafy twig tip with its blossom cluster, a catkin, a fruit cluster, a cone) instanced many times on a crown. Say what the kit's pen, sheets, tubes, lathes and hair can and cannot make of: a catkin, a five-petalled blossom in a dense cluster, a glossy berry, a compound leaf, a needle cluster, a cone, peeling bark.` },
  { key: 'asks', prompt: `Establish WHAT THE OWNER ASKS and WHAT IS DRAWN NOW, plant by plant, for the 18 woody plants the owner reviewed (${W}/brief.json: owner_reviewed true). Steps, run from ${ROOT}: (a) fetch the owner's photographs and LOOK at each contact sheet: python3 tools/hand_models/refs.py ${S}/picks.json ${W}/refs followed by the 18 scientific names, each in quotes; it writes ${W}/refs/sheet_<genus_species>.jpg. (b) photograph what the app draws now for the fourteen that matter most (the four starred and the most planted: Salix discolor, Rubus idaeus, Amelanchier alnifolia, Prunus virginiana, Lonicera dioica, Rosa woodsii, Dasiphora fruticosa, Viburnum opulus, Cornus sericea, Elaeagnus commutata, Symphoricarpos albus, Betula papyrifera, Pinus banksiana, Juniperus communis): HAND_SHOTS=${W}/shots.json python3 tools/hand_models/shoot.py ${W}/now followed by those names in quotes (it takes several minutes; each plant gets close, whole and far pictures in its flowering month, and a strip ${W}/now/<genus_species>_strip.jpg). To see fruit or winter add "also": {"8": ["close", "whole"], "1": ["whole"]} to a plant's row in ${W}/shots.json and run again for that plant. LOOK at each strip beside its contact sheet. Then say, for each of the 18: what the note asks, in the owner's words; what the photographs show part by part (bud or catkin, blossom and its cluster, fruit and its cluster with the colours it passes through, leaf shape and arrangement, bark, the form of the whole plant and how branched it is, its size); what the present drawing gets wrong, part by part, most important first; and which parts would have to be made by hand to answer the note. Group the 18 by what they need (for example: a catkin; a dense blossom cluster with a berry cluster after it; a compound leaf; a conifer's needles and cones; bark). Return the per-plant findings in "facts" (one fact a plant, "where" the plant's name) and the grouping in the summary.` },
]

const MORE = {
  bloom: `\n\nANOTHER AGENT STARTED THIS PART AND WAS CUT OFF before it could return. It left its working notes in ${W}/blossom/summary.txt and the scripts it measured with beside it (check.js, near_tris.mjs, numbers.py). Start from those notes: check each claim you rely on against the code (they are an unfinished draft, not a result), fill what is missing (above all the plain answer against each of the owner's 18 notes), and do not repeat a measurement whose script and result are already there unless a number looks wrong. Pictures of what is drawn now already exist and need not be taken again: ${W}/now/<genus_species>_strip.jpg for all 18 reviewed plants (with each month's single pictures beside them) and ${W}/near/ (102 close pictures at the crown's surface, the stems' foot and the trunk: <genus_species>_m<month>_<what>.jpg). Keep your findings in ${W}/notes_bloom.md as you go, so that if you are cut off what you learned is on disk. A SECOND RUN WAS CUT OFF TOO (the machine restarted), near its end: ${W}/notes_bloom.md already holds 35,000 characters of its findings in 22 sections. Read that file whole first. It is your own work in all but name: check the handful of claims the designers will lean on hardest against the code, fill what is missing, and return the map from it. Do not repeat the reading or the measuring it records.`,
  bark_kit: `\n\nANOTHER AGENT STARTED THIS PART AND WAS CUT OFF before it could return, and left no written notes: only the scripts it measured with, in ${W}/map_surfaces_kit/ (bark_shots.py and its pictures of trunks and stems in shots/, bark_uv.cjs, kit_costs.cjs which builds kit shapes to count their triangles, leaves_on_a_crown.py). Read those scripts for what they measure and run them again where you need the number (they write under ${W} only); look at the trunk pictures in ${W}/map_surfaces_kit/shots/ and at ${W}/near/*trunk*.jpg and ${W}/near/*foot*.jpg rather than taking new ones. Keep your findings in ${W}/notes_bark_kit.md as you go, so that if you are cut off what you learned is on disk. A SECOND RUN WAS CUT OFF TOO (the machine restarted), near its end: ${W}/notes_bark_kit.md already holds 33,000 characters of its findings in 16 sections. Read that file whole first. It is your own work in all but name: check the handful of claims the designers will lean on hardest against the code, fill what is missing, and return the map from it. Do not repeat the reading or the measuring it records.`,
  asks: `\n\nANOTHER AGENT STARTED THIS PART AND WAS CUT OFF before it could return, and left no written findings. Steps (a) and (b) ARE DONE; do not run them again: all 18 contact sheets are in ${W}/refs/, and all 18 plants (not only fourteen) are photographed as the app draws them now in ${W}/now/ (<genus_species>_strip.jpg, with each month's close, whole and far pictures beside it: ${W}/shots.json says which months), and ${W}/near/ holds 102 closer pictures made by ${W}/work/near_shots.py at the crown's surface, the stems' foot and the trunk (<genus_species>_m<month>_<what>.jpg: flower_surf, flower_macro, fruit_surf, fruit_macro, foot, trunk, leaf, under and the like). Your work is the looking and the writing: for each of the 18, the contact sheet beside the strip and the near pictures. Take a new picture only where none of these settles a doubt. Write each plant's findings to ${W}/notes_asks.md as soon as you have them, one plant at a time, so that if you are cut off what you saw is on disk. A SECOND RUN WAS CUT OFF TOO (the machine restarted), at its very end: ${W}/notes_asks.md already holds 78,000 characters, all 18 plants written up, and ${W}/asks_look/ holds the side-by-side pictures it made of each plant (<genus_species>_refs.jpg, _now.jpg, _near.jpg). Read the notes whole first. They are your own work in all but name: look again only at the four starred plants and at any plant whose entry seems thin or unsure, finish the last plant's entry if it stops short, write the grouping by what the plants need, and return the map from the notes. Do not repeat the looking they record.`,
}

phase('Understand')
const maps = (await parallel(READERS.map((r) => () =>
  agent(`${CONTEXT}\n\nYour part: ${r.prompt}${MORE[r.key] || ''}\n\nReturn what the schema asks. Be exact: name files, functions and line numbers; quote numbers from the code; where you did not read something, say so rather than guess.`,
        { label: `read:${r.key}`, phase: 'Understand', schema: MAP_SCHEMA }).then((m) => m && { key: r.key, map: m })))).filter(Boolean)
log(`${maps.length} of ${READERS.length} maps came back`)
if (maps.length < READERS.length) {
  log('stopping before the designs: a design made on part of the map is not worth its cost; resume this run and the finished readers come from cache')
  return { stopped: 'not every map came back', maps: maps.map((m) => ({ key: m.key, summary: m.map.summary })) }
}
const MAPS = maps.map((m) => `### The map of ${m.key}\n${JSON.stringify(m.map)}`).join('\n\n')

const DESIGN_SCHEMA = {
  type: 'object',
  properties: {
    name: { type: 'string' },
    in_one_paragraph: { type: 'string' },
    how_a_woody_plant_is_drawn: { type: 'string', description: 'close to, at middle distance, across the yard, and from above: what geometry, from where, how many triangles' },
    what_a_model_is: { type: 'string', description: 'the data and code a species needs: files, tables, functions; how kin share it' },
    changes_to_shared_code: { type: 'array', items: { type: 'string' }, description: 'each file touched outside the species chunks, and what changes' },
    answers_to_the_notes: { type: 'array', items: { type: 'object', properties: {
      plant: { type: 'string' }, how: { type: 'string' }, fully: { type: 'string', enum: ['yes', 'partly', 'no'] } }, required: ['plant', 'how', 'fully'] } },
    budget: { type: 'string', description: 'triangles and draw calls for a yard of twenty shrubs and five trees, near and far, with the arithmetic' },
    first_batch: { type: 'array', items: { type: 'string' }, description: 'the first five plants and why those' },
    order_of_work: { type: 'array', items: { type: 'string' }, description: 'increments, each shippable, the first as small as it can be' },
    tests: { type: 'array', items: { type: 'string' } },
    risks: { type: 'array', items: { type: 'string' } },
    left_undone: { type: 'array', items: { type: 'string' } },
  },
  required: ['name', 'in_one_paragraph', 'how_a_woody_plant_is_drawn', 'what_a_model_is', 'changes_to_shared_code', 'answers_to_the_notes', 'budget', 'first_batch', 'order_of_work', 'risks'],
}

const ANGLES = [
  { key: 'parts', brief: 'PARTS BY HAND ON THE CROWNS THAT ARE THERE. Keep the general woody body (trunk, branches, crown) and make by hand, a species, the parts the owner\'s notes are about: a leafy twig tip, the blossom cluster, the catkin or bud, the fruit cluster, the cone, built with the hand kit\'s pen and instanced at the crown\'s own points near the eye, with something cheaper beyond. Bark and the crown\'s form are answered by the least change to the general layers that does it. Argue for the smallest change that answers the most notes.' },
  { key: 'by_size', brief: 'BY SIZE. A shrub of up to about two metres (rose, cinquefoil, snowberry, raspberry, juniper, bracted honeysuckle, and the like) is made whole with the hand kit as the herbs are, with V4.54\'s cards beyond the whole plants (say what must change in the kit for a plant that size: the reach by the plant\'s size, the budget, sub-units repeated inside one plant). A tall shrub or a tree is made in parts on its crown. Argue for where the line between the two falls and why, plant by plant.' },
  { key: 'whole', brief: 'A WOODY PLANT BY HAND, WHOLE. A made woody species is drawn by none of the general layers at any distance: its own branch skeleton by that species\' rule (how it forks, how it leans, how many stems from the ground), hand-made leaf sprays, blossom and fruit clusters as units repeated over the skeleton, its own bark, and pictures of the whole thing on cards across the yard (V4.54\'s way, sized for a tree). Argue for realism first and then show how it is afforded: levels of detail, how many units are geometry and how many are cards at each distance, what a tree of twenty metres costs.' },
]

phase('Design')
const designs = (await parallel(ANGLES.map((a) => () =>
  agent(`${CONTEXT}\n\nFour readers have mapped the present code and the owner's asks:\n\n${MAPS}\n\nYou are one of three designers working apart, each from a different angle. Yours: ${a.brief}\n\nYou may read any file under ${ROOT} to check a fact or settle a detail, and look at the owner's photographs (${W}/refs/sheet_<genus_species>.jpg) and at what is drawn now (${W}/now/<genus_species>_strip.jpg; closer pictures of blossom, fruit, stems and trunks in ${W}/near/). The readers' own notes and measurements are on disk too: ${W}/notes_asks.md, ${W}/notes_bloom.md, ${W}/notes_bark_kit.md, ${W}/body_measure/measured.csv. Write your design to ${W}/design_${a.key}.md as you go, so that nothing is lost if you are cut off. Design it far enough that an agent could start the first increment tomorrow: name the files, the tables, the functions and their arguments, the distances and the numbers. Answer every one of the owner's 18 notes plainly: fully, partly or not, and how. Do the arithmetic for the budget. Say what your design does NOT do. Return what the schema asks.`,
        { label: `design:${a.key}`, phase: 'Design', schema: DESIGN_SCHEMA }).then((d) => d && { angle: a.key, design: d })))).filter(Boolean)
log(`${designs.length} of ${ANGLES.length} designs came back`)
if (designs.length < 2) {
  log('stopping before the judge: fewer than two designs came back; resume this run and what finished comes from cache')
  return { stopped: 'fewer than two designs came back', maps: maps.map((m) => ({ key: m.key, summary: m.map.summary })), designs: designs.map((d) => ({ angle: d.angle, name: d.design.name })) }
}

phase('Judge')
const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    scores: { type: 'array', items: { type: 'object', properties: {
      design: { type: 'string' }, answers_the_notes: { type: 'number' }, looks_right_near_and_far: { type: 'number' },
      affordable_to_draw: { type: 'number' }, cost_and_risk_to_build: { type: 'number' }, can_be_run_in_batches_by_agents: { type: 'number' },
      strongest_idea: { type: 'string' }, fatal_or_serious_flaw: { type: 'string' } },
      required: ['design', 'answers_the_notes', 'looks_right_near_and_far', 'affordable_to_draw', 'cost_and_risk_to_build', 'can_be_run_in_batches_by_agents', 'strongest_idea'] } },
    recommended: { type: 'string', description: 'which design, or which combination' },
    why: { type: 'string' },
    design_document_path: { type: 'string', description: 'where you wrote the design document' },
    first_increment: { type: 'string', description: 'the first shippable increment in three or four sentences' },
    questions_for_the_owner: { type: 'array', items: { type: 'string' }, description: 'only what a person must decide; not what a test or a measurement can settle' },
    unverified: { type: 'array', items: { type: 'string' }, description: 'claims in the design nobody has checked against the code' },
  },
  required: ['scores', 'recommended', 'why', 'design_document_path', 'first_increment'],
}
const judged = await agent(`${CONTEXT}\n\nFour readers mapped the present code and the owner's asks:\n\n${MAPS}\n\nThree designers, working apart, each proposed a way to make woody plants by hand:\n\n${designs.map((d) => `### Design "${d.angle}"\n${JSON.stringify(d.design)}`).join('\n\n')}\n\nYou are the judge. First check each design against the maps and, where a claim matters, against the code itself (read the files; a design that rests on a hook the code does not have is weaker than it reads). Score each design from 1 to 10 on each count in the schema (for cost and risk to build, 10 is cheap and safe). Then write ONE design: the winner, with the best ideas of the others grafted in where they fit and its own weak points mended. Write it as a design document in Markdown to ${W}/design.md: what a woody plant made by hand is (close to, at middle distance, across the yard, from above); what a species' model consists of and how kin share it; every change to shared code, file by file; the budget with its arithmetic; how each of the owner's 18 notes is answered (a table: plant, the note in the owner's words, how, fully or partly or not); the order of work as increments, each shippable, the first as small as it can be and naming its five plants; the tests; the risks; what is left undone; and what only the owner's eye on a graphics card can settle. Plain words, no jargon the owner would not know, and no claim you have not checked marked as checked. Four reviewers will check your document against the code, the budget, the owner's notes and the tests after you, so say in it which claims you checked and which you took from a map or a design. The closer pictures of what is drawn now are in ${W}/near/. Return what the schema asks.`,
  { label: 'judge and write the design', phase: 'Judge', schema: JUDGE_SCHEMA })
const OUT = { maps: maps.map((m) => ({ key: m.key, summary: m.map.summary, open_questions: m.map.open_questions || [] })),
              designs: designs.map((d) => ({ angle: d.angle, name: d.design.name, in_one_paragraph: d.design.in_one_paragraph, first_batch: d.design.first_batch, risks: d.design.risks })),
              judged }
if (!judged) {
  log('the judge did not return: resume this run')
  return Object.assign({ stopped: 'the judge did not return' }, OUT)
}

phase('Verify')
const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    findings: { type: 'array', items: { type: 'object', properties: {
      claim: { type: 'string', description: 'what the document says or assumes, and in which section' },
      verdict: { type: 'string', enum: ['holds', 'partly', 'does_not_hold', 'cannot_tell'] },
      evidence: { type: 'string', description: 'file:line read, the picture looked at, or the arithmetic' },
      fix: { type: 'string', description: 'what the document should say or do instead; empty where it holds' } },
      required: ['claim', 'verdict', 'evidence'] } },
    missing: { type: 'array', items: { type: 'string' }, description: 'what the document must cover and does not' },
    biggest_risk: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['findings', 'missing', 'biggest_risk'],
}
const DESIGNS = designs.map((d) => `### Design "${d.angle}"\n${JSON.stringify(d.design)}`).join('\n\n')
const LENSES = [
  { key: 'code', brief: `CODE TRUTH. List every thing the document rests on in the present code: each function, hook, attribute, file, table, constant, distance and count it names or assumes (where a crown's points are kept and what they hold; how an instanced mesh is keyed and cached; what the near swap does and at which distance; what the season gives a plant in a month; what the hand kit's pen can emit and in what units; and the rest). Open the file and check each one: a claim holds only if you read the lines that make it true, and you quote file:line. Then take each change the document makes to shared code and say whether the file can take it: its length against the 1,000-line limit (wc -l), who else calls the function, what a second caller would see.` },
  { key: 'budget', brief: `THE BUDGET AND THE DRAWING. Recompute every figure in the document's budget from measured ones (the map of crowns below; ${W}/body_measure/measured.csv and out.json; ${W}/blossom/; ${W}/map_surfaces_kit/kit_costs.cjs, which you may run): triangles and draw calls for a yard of twenty shrubs and five trees close to, at middle distance and across the yard, with the shadow pass counted, and the worst case (the eye inside a thicket of one shrub; a tree of twenty metres overhead). Then follow two plants through the design by distance, a shrub of 1.5 m and a tree of 20 m: at 1 m, 4 m, 10 m, 40 m and from above, say exactly what is drawn by which mesh, where each change of form happens and what the eye sees at the change (a pop, a gap, two things at once), what the wind does to a part set on the end of a leaf card, what a click picks, what casts the shadow, what the year slider moves. Say where the picture would be wrong, and which texture sizes or instance counts the design needs and does not state.` },
  { key: 'notes_and_dissent', brief: `THE OWNER'S NOTES, AND THE CASE AGAINST. For each of the 18 notes in ${W}/brief.json: look at the plant's contact sheet (${W}/refs/sheet_<genus_species>.jpg), at what is drawn now (${W}/now/<genus_species>_strip.jpg and the closer pictures in ${W}/near/), then at what the document says it will do. Would a gardener who knows the plant, seeing the result the document describes, call the note answered? "Fully" in the document's table must mean that. Then make the best honest case for each design the judge did NOT choose (all three are given below): name every note, plant or distance where a rejected design would answer the owner better, and say whether the document should take that part from it. Last, the first increment: is it the smallest thing that can ship and be judged on a screen, on plants the owner starred or that are most planted, and does it prove the riskiest part of the design first?\n\nThe three designs the judge had:\n\n${DESIGNS}` },
  { key: 'rules_and_tests', brief: `THE RULES AND THE TESTS. Read ${ROOT}/CLAUDE.md's "Rules that cross modules", ${ROOT}/.claude/skills/scene-3d/SKILL.md and its models.md, ${ROOT}/.claude/skills/hand-models/SKILL.md, and the guard tests the design touches (grep ${ROOT}/tests/ for the files and functions it changes: test_architecture_guard.py's line limits, test_scene_season.py's rule against a month number in a viewer chunk, test_bloom_anchors.py, test_flower_clusters.py, test_flower_backs.py, test_crown_render.py, test_hand_models.py, test_accuracy_render.py and whichever else names them). For each increment in the order of work say which test would fail as the increment is written and what the increment must do about it (never by weakening a guard); whether the increment can ship alone; whether it changes a number or a word a person sees, a catalogue field, or anything the scene builder sends; whether several agents could build its plants at the same time without writing the same file (which files are shared, and how the document keeps them apart); and what the document's own tests leave unheld. Check the document's line counts with wc -l.` },
]
const checks = (await parallel(LENSES.map((l) => () =>
  agent(`${CONTEXT}\n\nFour readers mapped the present code and the owner's asks:\n\n${MAPS}\n\nA judge chose among three designs for making woody plants by hand and wrote one design document: ${W}/design.md. Read it whole. You are one of four reviewers working apart, and you owe the document nothing: your job is to find where it is wrong before anybody builds from it. Your lens: ${l.brief}\n\nYou may read anything under ${ROOT} and ${W}, and write only under ${W}/review_${l.key}/. Keep your findings in ${W}/review_${l.key}.md as you go, so that nothing is lost if you are cut off. Give a verdict on each claim you checked: "holds" only where you saw the evidence yourself; where you could not check, "cannot_tell". Return what the schema asks.`,
        { label: `check:${l.key}`, phase: 'Verify', schema: CHECK_SCHEMA }).then((c) => c && { lens: l.key, check: c })))).filter(Boolean)
log(`${checks.length} of ${LENSES.length} reviews came back`)
if (!checks.length) return Object.assign({ stopped: 'no review came back' }, OUT)

phase('Revise')
const FINAL_SCHEMA = {
  type: 'object',
  properties: {
    design_document_path: { type: 'string' },
    in_one_paragraph: { type: 'string', description: 'the design as it now stands' },
    first_increment: { type: 'object', properties: {
      plants: { type: 'array', items: { type: 'string' } },
      files_created: { type: 'array', items: { type: 'string' } },
      shared_code_changes: { type: 'array', items: { type: 'string' }, description: 'file, function and what changes, one a line' },
      tests: { type: 'array', items: { type: 'string' } },
      what_the_pictures_must_show: { type: 'string' } },
      required: ['plants', 'files_created', 'shared_code_changes'] },
    later_increments: { type: 'array', items: { type: 'string' } },
    changes_made: { type: 'array', items: { type: 'string' }, description: 'each change the reviews made to the design, one a line' },
    critiques_rejected: { type: 'array', items: { type: 'object', properties: { critique: { type: 'string' }, why: { type: 'string' } }, required: ['critique', 'why'] } },
    questions_for_the_owner: { type: 'array', items: { type: 'string' }, description: 'only what a person must decide' },
    unverified: { type: 'array', items: { type: 'string' } },
  },
  required: ['design_document_path', 'in_one_paragraph', 'first_increment', 'changes_made', 'questions_for_the_owner', 'unverified'],
}
const final = await agent(`${CONTEXT}\n\nA judge chose among three designs for making woody plants by hand and wrote one design document: ${W}/design.md. Reviewers working apart then checked it, each through one lens. Their findings:\n\n${checks.map((c) => `### The review of ${c.lens}\n${JSON.stringify(c.check)}`).join('\n\n')}\n\nYou finish the design. For each finding that is not "holds", open the code or the picture it cites and decide for yourself: a reviewer can be wrong too. Where the reviewer is right, mend the design; where the reviewer is wrong, leave the design and record why, with the line that shows it; where only a person can decide, add it to the questions for the owner (only what a person must decide, never what a test or a measurement can settle). Where the case for a design that was not chosen is good for some plant or distance, take that part. First copy ${W}/design.md to ${W}/design_before_review.md. Then rewrite ${W}/design.md whole, in the same plain words, ending with two sections: "What the review changed" (each change in a line) and "Checked and not checked". The document must leave an agent able to start the first increment tomorrow: its plants, the files it creates, every change to shared code with the function and its arguments, the tests it adds, and what its pictures must show. Return what the schema asks.`,
  { label: 'revise the design', phase: 'Revise', schema: FINAL_SCHEMA })
return Object.assign({ checks: checks.map((c) => ({ lens: c.lens, biggest_risk: c.check.biggest_risk, missing: c.check.missing,
  not_holding: (c.check.findings || []).filter((f) => f.verdict !== 'holds').length, of: (c.check.findings || []).length })), final }, OUT)
