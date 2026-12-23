// tools/hand_models/batch.workflow.js — a batch of plants made by hand, by
// several agents at once (V4.55, F369). A Workflow script, not part of the
// app: a session runs it with the Workflow tool,
//
//   Workflow({ scriptPath: 'tools/hand_models/batch.workflow.js', args: { root, scratch, families } })
//
// after `brief.py` has written each family's folder (SCRATCH/<key>/brief.json
// and shots.json) and each new chunk is listed in chunks.js holding nothing.
// The hand-models skill says when and why; tools/hand_models/README.md how.
//
// args.root      the checkout, absolute
// args.scratch   the folder that holds one folder a family, absolute
// args.families  [{ key, title, chunks: [paths from the root], names: [scientific names],
//                   shape: what the model is to be, in a paragraph,
//                   nearest: which made chunks to read for the pattern,
//                   made:  optional, the plants its chunk already makes, which must not change,
//                   left:  optional, where a run that was cut off stands (it then continues from the disk) }]
//
// One family is one pipeline: build, then a review by an agent that did not
// build it, then a fix. No family waits for another.

export const meta = {
  name: 'hand-models-batch',
  description: 'Make families of plants by hand for the 3D preview: one agent builds a family, a second who did not build it reviews, a third mends',
  whenToUse: 'A batch of plants made by hand (the hand-models skill), after brief.py. args: { root, scratch, families: [{ key, title, chunks, names, shape, nearest, made?, left? }] }',
  phases: [
    { title: 'Build', detail: 'one agent a family: photographs, model, check, pictures, two or three rounds' },
    { title: 'Review', detail: 'a second agent who did not build it looks for what is wrong, plant by plant' },
    { title: 'Fix', detail: 'the faults the review found, fixed and photographed again' },
  ],
}

const ROOT = args.root
const S = args.scratch
const FAMILIES = args.families
const quoted = (names) => names.map((n) => `"${n}"`).join(' ')

function rules(f, scratch) {
  return `
The house rules you must keep (other agents are at work in this same checkout at this moment):
- Write ONLY your own chunk file(s) named above, and files under your scratch folder. Do NOT edit any other file in the repository: not the kit (html/scene3d/15j-byhand.js), not chunks.js (your chunks are already listed there), not tools/hand_models/shots.json (yours is the private one below), not tests, not docs. If you need something changed in a shared file, say so in what you return.
- Do not run the test suite, do not use git, and NEVER run pkill or killall (you would kill another agent's browser). The tools clean up after themselves.
- Use your private shots file for every command: prefix each tools/hand_models command with HAND_SHOTS=${scratch}/shots.json . Edit that file as you need (focus: how far up the plant its flowers are, 0 to 1; close: metres the near camera stands off, for small flowers; also: {"month": ["close","whole"]} for other months; flower: the month to photograph it in flower).
- A model's key in HAND_MODELS is the first two words of the scientific name in lower case. Several kinds from one model are rows of a table written exactly as the made chunks write it ("const KINDS = {", "let T = KINDS[", "HAND_MODELS[key] = "): a test reads the names out of those words.
- A stage is one of: leaf, bud or budded, flower, full, late, seed, dry, rest. Read a stage from the plant's own months with handPhase(month, p.bloom_start, p.bloom_end) and never compare the month to a number (no "month <= 3"). The first month of flowering must be bud or flower, the last flower, full or late; two months before flowering it must not be in flower or seed; when diedBack(p, month) is true it must be dry or rest; when p.opacity < 0.25 it must be leaf. tools/hand_models/check.py tells you if any of this is broken.
- No part of a plant may reach more than 0.8 of its recorded width from its middle (0.5 is its edge): a plant stands inside its own width, arching blades and nodding heads included. Shorten or stand up what reaches past it; do not change the plant's size. The model must hold at any size it is given, not only its own: size every part from the height and width the build is handed.
- Never change the catalogue. The model takes its colours from the photographs; where the catalogue's colour disagrees, say so in what you return.
- A model is the plant's botanical form and nothing about its uses or meaning to any people.
- Each chunk keeps the four-line header the other chunks have, then "// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md", then a header in the house style of html/scene3d/15z-violet.js: each owner's note word for word, the photograph ids each part was read from, the year, and the estimates stated. Under 600 lines a chunk where it can, and never 1,000.
- The whole build of a plant should be under 45,000 triangles where it can and must be under 95,000. The light build is only the plant's shadow and what a click picks: its outline, under 2,000 triangles, nothing spent on flowers.
- Work in small saved steps: save the chunk after each fix that passes node --check, so that if you are cut off the file on disk is the best so far. Look at each contact sheet once and at each strip once a round, and do not re-read files you have already read.${f.made && f.made.length ? `
- THE PLANTS THIS CHUNK ALREADY MAKES MUST NOT CHANGE: ${f.made.join(', ')}. Before your first edit run mkdir -p ${scratch}/was && cp -r html/scene3d ${scratch}/was/ . After your last edit run HAND_SHOTS=${scratch}/shots.json python3 tools/hand_models/check.py --like ${scratch}/was ${quoted(f.made)} : it must say every one of them is the same (it compares shapes and colours to the last number). Where the chunk makes one plant and not yet a table of kinds, turning it into a table is the first step, and it must say the same after that step alone. If one moved because you meant it to, say which and why in what you return.` : ''}`
}

function buildPrompt(f) {
  const scratch = `${S}/${f.key}`
  const q = quoted(f.names)
  const start = f.left
    ? `ANOTHER AGENT STARTED THIS AND WAS CUT OFF. Do not start again: continue from what is on disk. Where it stands: ${f.left}`
    : `Nothing is written yet: the chunk file(s) named below are listed in chunks.js and ${f.made && f.made.length ? 'make only the plants named under the rules' : 'hold nothing'}.`
  return `You are making plants by hand for the 3D preview of a native-plant garden design app, in the repository at ${ROOT}. ${f.title}: ${f.names.join(', ')}.

${start}

Read these first, in this order:
1. ${ROOT}/.claude/skills/hand-models/SKILL.md (the procedure, and what every first build got wrong: read that list twice).
2. ${ROOT}/html/scene3d/15j-byhand.js lines 1 to 430 (the kit: the pen and every shape a chunk may call).
3. ${f.nearest}.
4. Your brief: ${scratch}/brief.json. It holds, for each plant, its grown height and width, the months the viewer gives it, the catalogue's facts, and, where the owner reviewed the plant, the owner's note word for word, what the owner ticked as most wrong, and the colours the owner clicked on the photographs. The owner's note is what the model must answer.

What to build: ${f.shape}

Your chunk file(s): ${f.chunks.join(', ')}. Your scratch folder: ${scratch}.

The steps (run every command from ${ROOT}; skip a step whose result is already in your scratch folder):
a. The photographs: python3 tools/hand_models/refs.py ${S}/picks.json ${scratch}/refs ${q}
   It writes one contact sheet a plant, ${scratch}/refs/sheet_<genus_species>.jpg. LOOK at each sheet (Read the image). Before any code write down for each plant: one leaf's length and width, a flower's or head's size, how many of each a grown plant holds, what stands where, the colours. Count in the photograph: the first count of anything has always been a half to a third of what the photograph shows.
b. The pictures before: HAND_SHOTS=${scratch}/shots.json python3 tools/hand_models/shoot.py ${scratch}/before --by-rule ${q}
c. Write the model. After every edit: node --check <your chunk>, then HAND_SHOTS=${scratch}/shots.json python3 tools/hand_models/check.py ${q} until it prints "0 things wrong". (If it says another chunk was left out because it does not parse, that is another agent's file in mid-edit: leave it alone.)
d. The pictures after: HAND_SHOTS=${scratch}/shots.json python3 tools/hand_models/shoot.py ${scratch}/after ${q}
   Then LOOK at each ${scratch}/after/<genus_species>_strip.jpg (close, whole, from 7 m) beside its contact sheet and its before strip, part by part, against the skill's list of faults: count what the photograph shows against what the model has; each part's length over the plant's height; each flower's or head's own shape, so that two kinds that should differ do differ; colours; anything underground or floating; whether from 7 m it still reads as this plant. Fix and photograph again. Two rounds is usual, three at most a plant. Use --views whole,high or --turn 90 or another month in your shots file's "also" when you need another look, and look at one winter (January) and one seed month for at least two kinds. If the old drawing of the plant still shows in an after picture as well as yours, say so in what you return (do not try to fix it in a shared file).
e. For each plant set its row in ${scratch}/shots.json to what the owner's sheet should show: "focus", "close" if the flowers are small, "flower", "also" with one or two other months worth showing (seed, winter, spring), "year": [["m<month>_<view>", "a caption"], ..., ["m<flower month>_far", "<Month>, from 7 m"]] naming only pictures the row takes, and "refs": up to five photograph ids from the contact sheet. Run shoot.py once more at the end so every picture the rows name exists, then python3 tools/hand_models/gather.py --dry ${scratch} , which must refuse nothing.
${rules(f, scratch)}

Return what the schema asks. Be honest in the score: 10 is a photograph, and the first twenty-five models made this way were 6 to 7. Name the weakest part of each plant.`
}

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    chunks_written: { type: 'array', items: { type: 'string' } },
    check_last_line: { type: 'string', description: 'the last line check.py printed for your plants' },
    plants: { type: 'array', items: { type: 'object', properties: {
      scientific_name: { type: 'string' }, key: { type: 'string' },
      what_was_built: { type: 'string', description: 'two or three sentences: the plant as modelled, and how it answers the owner note if there is one' },
      photographs_used: { type: 'array', items: { type: 'string' } },
      score_of_10: { type: 'number' }, weakest_part: { type: 'string' },
      whole_triangles: { type: 'number' }, light_triangles: { type: 'number' },
      strip: { type: 'string', description: 'absolute path of the final after strip' },
      catalogue_disagrees: { type: 'string', description: 'where the catalogue colour or size disagrees with the photographs, or empty' },
    }, required: ['scientific_name', 'key', 'what_was_built', 'score_of_10', 'weakest_part', 'strip'] } },
    made_plants_changed: { type: 'string', description: 'which already-made plants moved in the check and why, or empty' },
    old_drawing_still_shows: { type: 'string', description: 'plants whose general-layer drawing still appears with the model, or empty' },
    needs_from_shared_files: { type: 'string', description: 'anything you needed changed in the kit, the tools or another shared file, or empty' },
    notes: { type: 'string' },
  },
  required: ['chunks_written', 'check_last_line', 'plants'],
}

function reviewPrompt(f, built) {
  const scratch = `${S}/${f.key}`
  const q = quoted(f.names)
  return `You are reviewing plant models another agent has just made by hand for the 3D preview of a native-plant garden design app, in the repository at ${ROOT}. You did not build them and you owe them nothing: your job is to find what is wrong before the owner sees them. ${f.title}: ${f.names.join(', ')}.

Read first: ${ROOT}/.claude/skills/hand-models/SKILL.md, above all "What every first build got wrong"; and the brief ${scratch}/brief.json (each plant's size, months, and the owner's note word for word where there is one).

For EACH plant:
1. Read (look at) its contact sheet of photographs, ${scratch}/refs/sheet_<genus_species>.jpg, and its after strip, ${scratch}/after/<genus_species>_strip.jpg (close, whole plant, from 7 m), and the before strip in ${scratch}/before/.
2. Take your own pictures where the strip does not settle a doubt (run from ${ROOT}; write only under ${scratch}/review): HAND_SHOTS=${scratch}/shots.json python3 tools/hand_models/shoot.py ${scratch}/review --views whole,high "<Scientific name>" ; add --turn 90 for another side. To see another month, copy ${scratch}/shots.json to ${scratch}/review_shots.json, add "also": {"<month>": ["close", "whole"]} to the plant's row there and use HAND_SHOTS=${scratch}/review_shots.json. Look at winter (January) and at the seed stage for at least two plants of the family.
3. Run HAND_SHOTS=${scratch}/shots.json python3 tools/hand_models/check.py ${q} and read its year line for each plant against the months in the brief.
4. Compare, part by part, against the photographs and the owner's note: the number of things (stems, leaves, flowers or heads) against what the photographs show; where each part stands; proportions (a leaf's length over the plant's height, a head's size over the plant's); the shape of each head or flower (is it this species' and not its neighbour's?); colours; whether anything is underground, floating free of its stem, or a point where the plant is round; whether the plant from 7 m and from above still reads as this plant; whether two kinds in the family that should differ look alike.
5. Read the chunk(s) ${f.chunks.join(', ')} for what a picture cannot show: a month compared to a number, a key that is not the first two words of the scientific name in lower case, a header without the owner's note word for word, anything about a plant's uses.${f.made && f.made.length ? `
6. The plants the chunk made before this work must not have changed: ${f.made.join(', ')}. Diff ${scratch}/made_before.txt and ${scratch}/made_after.txt (run the check again into a file of your own under ${scratch}/review if either is missing), and photograph one of them (shoot.py into ${scratch}/review) to see it is the plant it was.` : ''}

Do NOT edit the chunk or any file outside ${scratch}/review. Do not run the test suite, do not use git, never pkill. Look at each sheet and strip once, and take extra pictures only where a doubt needs them.

The builder's own account, for what it is worth (do not take its scores on trust): ${JSON.stringify((built && built.plants || []).map((p) => ({ plant: p.scientific_name, built: p.what_was_built, score: p.score_of_10, weakest: p.weakest_part })))}

For each plant give a verdict: "ship" only if you looked hard and found nothing a gardener who knows the plant would call wrong; otherwise "fix", with every fault as one concrete instruction (what is wrong, where it shows, what to change it to, with numbers where you can). If you are unsure, it is "fix".`
}

const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    plants: { type: 'array', items: { type: 'object', properties: {
      scientific_name: { type: 'string' }, verdict: { type: 'string', enum: ['ship', 'fix'] },
      score_of_10: { type: 'number' },
      faults: { type: 'array', items: { type: 'string' }, description: 'each one concrete instruction; empty if ship' },
      answers_owner_note: { type: 'string', description: 'yes, no or partly, and why; "no note" where the owner left none' },
    }, required: ['scientific_name', 'verdict', 'faults'] } },
    chunk_faults: { type: 'array', items: { type: 'string' }, description: 'faults in the code or header that no picture shows' },
    made_plants_changed: { type: 'string', description: 'what the diff of the already-made plants shows, or empty' },
    notes: { type: 'string' },
  },
  required: ['plants'],
}

function fixPrompt(f, built, review) {
  const scratch = `${S}/${f.key}`
  const q = quoted(f.names)
  const todo = (review.plants || []).filter((p) => p.verdict === 'fix')
  return `You are finishing plant models made by hand for the 3D preview of a native-plant garden design app, in the repository at ${ROOT}. ${f.title}. Another agent built them and an independent reviewer has listed what is wrong. Fix what the reviewer found.

Read first: ${ROOT}/.claude/skills/hand-models/SKILL.md; ${ROOT}/html/scene3d/15j-byhand.js lines 1 to 430 (the kit's shapes); the chunk(s) ${f.chunks.join(', ')}; the brief ${scratch}/brief.json. Look at each plant's contact sheet ${scratch}/refs/sheet_<genus_species>.jpg before changing its model.

The faults, plant by plant:
${JSON.stringify(todo.map((p) => ({ plant: p.scientific_name, faults: p.faults })), null, 1)}
In the code or header: ${JSON.stringify(review.chunk_faults || [])}
${review.made_plants_changed ? `On the plants the chunk made before: ${review.made_plants_changed}\n` : ''}
Where you disagree with a fault after looking at the photographs yourself, leave that part alone and say why in what you return: the photographs decide, not the reviewer and not the builder.

After every edit: node --check <the chunk>, then HAND_SHOTS=${scratch}/shots.json python3 tools/hand_models/check.py ${q} until "0 things wrong". Then HAND_SHOTS=${scratch}/shots.json python3 tools/hand_models/shoot.py ${scratch}/after ${q} and LOOK at each strip again beside its contact sheet. Two rounds at most. Finish with one last shoot.py run so every picture the rows of ${scratch}/shots.json name exists, then python3 tools/hand_models/gather.py --dry ${scratch} , which must refuse nothing.
${rules(f, scratch)}

Return what the schema asks, for every plant of the family (fixed or not).`
}

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    check_last_line: { type: 'string' },
    plants: { type: 'array', items: { type: 'object', properties: {
      scientific_name: { type: 'string' },
      fixed: { type: 'array', items: { type: 'string' } },
      left_and_why: { type: 'array', items: { type: 'string' } },
      score_of_10: { type: 'number' }, weakest_part: { type: 'string' },
      whole_triangles: { type: 'number' }, light_triangles: { type: 'number' },
      strip: { type: 'string' },
    }, required: ['scientific_name', 'fixed', 'left_and_why', 'score_of_10', 'strip'] } },
    made_plants_changed: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['check_last_line', 'plants'],
}

const results = await pipeline(
  FAMILIES,
  (f) => agent(buildPrompt(f), { label: `build:${f.key}`, phase: 'Build', schema: BUILD_SCHEMA }),
  (built, f) => agent(reviewPrompt(f, built), { label: `review:${f.key}`, phase: 'Review', schema: REVIEW_SCHEMA })
    .then((review) => ({ built, review })),
  (r, f) => {
    const todo = (r.review && r.review.plants || []).filter((p) => p.verdict === 'fix')
    if (!todo.length && !(r.review && ((r.review.chunk_faults || []).length || r.review.made_plants_changed))) {
      log(`${f.key}: the review found nothing to fix`)
      return { family: f.key, built: r.built, review: r.review, fixed: null }
    }
    return agent(fixPrompt(f, r.built, r.review), { label: `fix:${f.key}`, phase: 'Fix', schema: FIX_SCHEMA })
      .then((fixed) => ({ family: f.key, built: r.built, review: r.review, fixed }))
  },
)
return results.map((r, i) => r || { family: FAMILIES[i].key, failed: true })
