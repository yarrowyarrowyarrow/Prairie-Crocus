---
name: hand-models
description: Use when making a plant by hand for the 3D preview (a species' own model on html/scene3d/15j-byhand.js's kit), adding its kin as a row of a model already made, running a batch of families with several agents at once, photographing a model before and after for the owner, or choosing which plants to make next. Covers the order that costs least (kin together, queue.md), the commands in tools/hand_models/ (the photographs, the brief, the seconds-long model check, the pictures, the sheets, the plan's table), the batch script and what keeps several agents apart, the faults every first build has had, the budgets, what a release updates and what it no longer has to, and what this process cannot reach (surface and light). Read scene-3d/models.md first for what a model is.
---

# Making a plant by hand

## Purpose / when to use

F369. A species with a model in `HAND_MODELS` is drawn whole by its own code
through its year, and by none of the general layers. `scene-3d/models.md`
says what a model is and how the two distances work; the kit's own header
(`html/scene3d/15j-byhand.js`) lists its shapes. This skill is the
**procedure**: what to make next, in what order, with which commands, and
what went wrong the first twenty-five times.

The owner's standing words (`docs/feedback/2026-12-21-reference-page-notes.txt`,
`docs/feedback/2026-12-22-kin-together-and-the-distance.txt` and the plans
from `docs/plans/V4.48-five-plants-by-hand.md` on): favourites first, then
the most planted; since 22 December kin together, in batches made by several
agents at once, each plant shown before and after. The owner's note on a
plant, where there is one, is what the model answers, word for word in the
chunk's header.

## The order: kin together

`queue.md` beside this file is the region's whole list by kinship, written by
`tools/hand_models/kinship.py`. Read it before choosing a batch.

- **A kin of a model already made is a row**: a line in that chunk's `KINDS`
  table and, where it differs in kind and not only in number, one branch. A
  dozen lines against 150 to 200 for a chunk. A chunk made for one species
  becomes a table when its second kin arrives (`html/scene3d/15o-aster.js`
  is the pattern: `KINDS`, `let T`, a `for (const key in KINDS)` at the end).
  **Then prove its older kin did not move**: `python
  tools/hand_models/check.py --all --like OTHER/html`, where `OTHER` is a
  checkout of the last release (`git worktree add`), names every model whose
  shape or colour is not the same to the last number (V4.74).
- **The first of a family nobody has made is a new chunk**, written so its
  kin can be rows: every number that could differ goes in the table from the
  start.
- **Within kin**: the owner's starred, then reviewed, then most planted.
- **A woody plant is made in parts, on the body the app already grows**
  (V4.57). The kit builds one plant in units of its height, 95,000 triangles
  at most, whole within 5 m: a shrub 3 m tall is thousands of leaves, and a
  tree is never whole from the ground. So its species gets a model in
  `WOODY_MODELS` whose *parts* (a blossom cluster, a fruit cluster, a catkin
  twig, a cone) are built with the kit and set on the crown's own twig ends
  by `html/scene3d/22k-woodyparts.js`; near the eye a part is itself, beyond
  that a picture of itself. `docs/plans/woody-by-hand/design.md` is the
  design and its ten increments (bark is made, V4.63: a species' row in
  `html/scene3d/22e-woodybark.js`; leaves, V4.64: a row in
  `html/scene3d/22c-leafrows.js`; and a conifer's needles and limbs, V4.65: a
  row in `html/scene3d/22g-conifers.js`; how it branches is a row in `html/scene3d/22h-habit.js`);
  `html/scene3d/22m-cherries.js` is the pattern for a family's chunk, which
  goes between the layer and `23-pond.js` in `chunks.js`. Its loop:
  `python tools/hand_models/check_woody.py NAMES`, then
  `python tools/hand_models/shoot.py OUT --woody NAMES` (the rows are
  `tools/hand_models/woody_shots.json`; `--by-rule` for the picture before,
  with `--like AFTER` to stand where the picture after stood;
  `sheets.py --woody` for the sheet;
  `--detail 1` for the default Detail, `--kind male` for the other sex; a row's
  own `kind` says which sex its pictures are of when only one has the year to
  show, as only a female clematis has the silk, V5.19).
  Male and female on separate plants are a model's `kinds`: a plant is one
  or the other by where it stands (the owner: "get both sexes made and mix
  them"); `html/scene3d/22n-willows.js` is the pattern, and names in
  `alike` the stages both carry the same. A tree has six times as many shoots as a plant carries
  parts, so its model says `spread`, the share of its shoots they are dealt
  evenly over, or only its top is in flower (V4.62); a part whose builds suit
  different twigs says which a twig gets (`vary`: the poplar's catkins hang
  plumb from a twig of any slope); a flat cluster's picture is taken from above
  as well (`far: 'plate'`). **A part says what share of a branch's shoots carry
  one** (`sit.ends`, by stage, V4.64): a crown's card shows a dozen shoots and is
  photographed with the parts on them, and without `ends` a shrub in full
  blossom is green with specks. Read the share off a photograph of a whole
  branch, not of one cluster, and know how few shoots a card may show: a rose's
  has two or three besides the part's own, so 0.25 is one flower and 0.2 is none
  (V4.66). The Wild Raspberry alone is made whole in the kit (V4.70, `15zj-raspberry.js`).

Which plants are kin is `tools/hand_models/families.json`, a judgement: move
a plant there when its photographs say it belongs elsewhere.

## The steps

Each command is explained in `tools/hand_models/README.md`. `S` is a scratch
folder outside the repository; the photographs are other people's work and
are never committed.

0. **What the owner has said since.** Read the reference page's `picks` again
   at the start of every batch (`tools/flower_refs/README.md`: one query), not
   once at the start of everything: they made ten more reviews the evening the
   first 73 had been read, and V4.55 to V4.76 were built without them. `refs.py`
   names each review `docs/feedback/` does not hold; write those down word for
   word, and put a plant already made that they are about at the head of the work.
1. **The photographs.** `python tools/hand_models/refs.py PICKS.json S/refs
   NAMES` fetches what the owner picked for each plant, or, for a plant
   nobody reviewed, the first two the reference page offers for each part,
   and writes one contact sheet a plant. Look at the sheet. Read the owner's
   note and ticks. Write down, before any code: the plant's height and width
   from the catalogue, one leaf's length, one flower's width, how many of
   each a grown plant holds, what stands where.
2. **Before.** `python tools/hand_models/shoot.py S/before --by-rule NAMES`
   photographs each plant as the general layers draw it, from this checkout.
   (Add the plant's row to `tools/hand_models/shots.json` first: the cameras
   come from it.)
3. **Build**, then **check without a picture**:
   `python tools/hand_models/check.py NAMES` builds every stage, whole and
   light, at the plant's own size in seconds, and prints the stage of each
   month, the triangles, and what is wrong. Fix until it prints nothing
   wrong. A picture of a model this fails is a wasted look.
4. **After.** `python tools/hand_models/shoot.py S/after NAMES`, then look at
   the one strip a plant it names (`<slug>_strip.jpg`: close, whole, far).
   Compare with the contact sheet, part by part, against the list below. Two
   rounds is usual; a third means the numbers of step 1 were not written down.
   `--views high,above` looks from half way up and from overhead, `--views leaf`
   down at the leaves about its foot (name it in the row where the owner's note
   is about them), `--turn 90` from another side, `--variant 1` at the model's other variant (the female
   of a plant with two sexes: photograph both), and `--draw whole` or `--draw far` has every plant whole
   or every plant its cards whatever the distance, to judge one against the
   other. **Two looks no strip gives** (V4.88): `--loupe 12,4` finds a head and shows it
   12 and 4 cm across, for `compare.py` to lay beside its photograph at the same size, in the
   first round and not the last; and `--bed 5` stands five of the plant in a bed seen from its edge:
   stems that vanish, heads too thin to tell from the lawn, dead blades like dotted spokes.
5. **The sheets and the table.** `python tools/hand_models/sheets.py
   docs/plans/V<release> --before S/before --after S/after --was V<last>
   --now V<release> NAMES` makes the plan's copy and prints the plan's table
   of triangles; the same with `--refs S/refs` and another folder makes the
   owner's copy with the photographs. Send the owner's copy.
6. **The queue.** `python tools/hand_models/kinship.py` rewrites `queue.md`.
7. **The walks.** `python tools/hand_models/walk.py` writes `docs/walks/` again:
   two yards in which a path passes every plant made so far, for the owner to
   open and walk instead of placing them (`tests/test_hand_model_tools.py`
   fails until it is done). A kind whose sexes differ goes in `TWO_SEXES`.
8. **A tree's or a shrub's green.** `python tools/hand_models/greens.py PICTURES
   PHOTOGRAPHS` measures July crowns against their photographs and prints the
   row for `LEAF_TINTS` (`html/scene3d/22c-leafrows.js`). Look at several kinds
   together: alone, a green too vivid looks right. It also measures how dark the
   crown's shaded half is (V4.80). For that the pictures' scene needs a `focus`:
   without one a small shrub stands outside the sun's shadow.

## Several hands at once

From V4.55 a batch is made by several agents in one checkout at the same
time, a family each (the owner: "Continue with ultracode when it comes to
further design batches"). `tools/hand_models/batch.workflow.js` is the
script, and `docs/plans/V4.55-three-families-by-several-hands.md` says why
it is shaped as it is.

1. **Choose the families** from `queue.md`, and in each the plants that make
   its model grow every kind of flower or head the rest of the family will
   need: with those made, each plant left is a row.
2. **List each new chunk in `chunks.js`**, holding nothing, before anyone
   starts. No agent edits the list.
3. **`python tools/hand_models/brief.py PICKS.json S/<family> NAMES`** for
   each family writes the brief its builder reads and a shots file of its
   own. Name a plant that is made already when its kin are to be rows of its
   chunk: the brief marks it, and the script holds it unchanged.
4. **Run the script** with the Workflow tool (`scriptPath`, and `args` as the
   file's header lists them). For each family one agent builds; a second,
   which did not build it, reviews plant by plant and says "ship" or "fix"; a
   third mends. A family's `shape` is its builder's whole idea of it: write
   what tells its plants apart, part by part.
5. **Read what came back, and look yourself.** Each stage returns a score and
   the weakest part of every plant, and the strips are in
   `S/<family>/after/`. The reviewer is a second reader of the same pictures,
   not the owner.
6. **`python tools/hand_models/gather.py S/<family> …`** checks the finished
   rows and writes them into the shared `shots.json`. Then steps 5 and 6
   above, the suite, and the release.

What keeps them out of each other's way: an agent writes its own chunk and
its own scratch folder and nothing else, uses no git, runs no suite and stops
no browser. `HAND_SHOTS=<file>` points `check.py` and `shoot.py` at a shots
file of its own; `check.py` leaves out a neighbour's chunk that does not
parse, and names it; and `check.py` says the stage rules the suite holds, so
nobody needs the suite to know a year is wrong.

**A run can be cut off.** The account's usage limit stopped V4.55's first run
after twenty minutes, every agent at once and none returned; a restart of the
machine stopped the second; the limit the third, before any review returned.
What was on disk each time was most of the work. Run `check.py` on what is
there, write what stands and what is wrong into each family's `left`, and run
the script again: a builder told that continues and does not begin again.

**Commit and push when a stage ends, not when the release is ready.** A
restart keeps the disk only by luck, and the scratch folder is not the
repository. When a family's builder returns, gather its rows, run the fast
tests and push (the suite can run on that commit in a second copy of the
checkout, `git worktree add`, while the agents go on in the first). What an
agent learns goes in a notes file as it goes, and a session keeps that file
in the repository if the run stops.

**What a plant costs, and how many at once** (V4.88, read off the session's own logs). An agent pays
for a tenth of everything it has read again at each of its steps. Eight builders with two or three plants
each and the whole kit in their heads spent a usage window (five hours) in forty minutes and were stopped half
way. One grass or sedge, whoever makes it, costs about a tenth of a window with its pictures and one round of
mending, so a window holds six or seven beside what running the batch takes. What works is **four builders at a time, one plant each**, fresh,
with two pages on the shared code in place of three files, measurements in a notes file as they go, and a
limit of some forty steps; and the small mending afterwards done by whoever runs the batch, several plants
in one step. Splitting the work saves nothing by itself: it keeps a run from being cut off with nothing whole.

**A reader who did not build it finds what the builder cannot** (V4.88). Three readers were given two sheets
a plant (its photographs above, the model close and whole below) and asked for the three things that most
give it away. Each cost a seventh of a builder for six plants, and they named one fault for nearly every tuft: blades too
straight, of one length, fanned like spokes. The cause was in the kit and in no plant (below).

**A chunk two plants share is committed from a copy.** A builder writes its plant's `HAND_MODELS` line in its first
round, so a chunk with a finished plant beside one being made fails the rows, the queue and the walks: keep the
finished chunk's file when its plant is done, and commit that (V4.91).

**If the review does not run, say so.** V4.55 shipped on its builders' own
rounds and one session's look at every plant, and its plan says that plainly.

## What every first build got wrong

Read this before step 3. Each cost a round of pictures at least once.

- **What a builder leaves behind it.** A chunk keeps the kind it is building in a
  `let` (`T`), and every other such number has to be set **at the top of `build`**,
  whatever the stage. The willows' set where a twig begins for winter twigs only,
  and a poplar's flowering catkins hung wherever the last winter twig had left it,
  up to 14 cm along, from V4.62 to V4.85. Threads build in any order, so what comes
  before is luck: `tests/test_quick_scene.py` builds every shape in two orders.
- **Too few.** The first count of anything (heads in a top, shoots in a mat,
  leaves on a stem) has been a half to a third of what the photograph shows,
  every time. Count in the photograph, then build that.
- **A small head as dear as a large one.** At sixty triangles a head, a
  goldenrod could afford a third of its heads and came out a comb. A head a
  few millimetres across is one fan (`handStar`, V4.74), and the plant carries
  its thousands.
- **Placed by where it starts.** Place a thing by where its visible end
  stands, in a sunflower's order (`i * 2.39996`, radius by `sqrt`), and run
  its stem back from there. Stems placed by their feet put every head or
  leafy tip further out and left the middle bare (a "wire umbrella", a ring).
- **Out of proportion.** A leaf's length over the plant's height, read off a
  photograph, against the same in the model: the violet's leaves were half
  again too long, the bearberry's shoots twice too tall. A head's width by its
  own flowers, too: the tall cinquefoil's was five of them across where the
  photographs show two or three (V4.75).
- **Veins built that the viewer draws.** Since V4.84 the leaf shader draws a leaf's
  bulge between its veins and their fine net from its `uv` alone. A small pleat of the
  chunk's own on top of it is corrugated iron (the Tall Anemone took two rounds to
  learn it). Build a vein only where it is sunk deep enough to change the outline.
- **A surface nobody gave.** How a leaf shines is the catalogue's `leaf_surface`, and
  most are blank; a blank is the average leaf, which has a gleam, and a yarrow or a
  silverweed came out waxed. Read it off the sharpest photograph and say it in the
  model: `skin: 'pubescent'`, `'glossy'` or `'glaucous'` beside its `stage`
  (`15zk-cinquefoils.js`). Leave it out where the photographs do not show it. What the
  catalogue records wins.
- **A head one can see through.** The nettle's tassel was 30% seed across its width
  where the photograph's is 75 to 85%: measure how much of a head's width is covered,
  in both, before calling it done (V4.84). Seeds that lie square to their string are
  seen edge on.
- **A leaf like folded paper.** The leaf shader (`01c-leaves.js`) tilts the
  light by how `u` runs and draws a midrib where it is nought, so a lobed blade
  whose `u` starts again in the middle of each lobe is pleated whatever its
  outline. Make `u` how far a point is from the blade's one midrib, or, for a
  wedge with none, keep it to one side of nought (V4.75: the yellow avens' leaf
  was given three outlines before this was found, and the columbine's was
  striped). Where the veins are dark and sunk instead of pale, ask the shader
  for nothing (`u` of 9) and lay them on the blade as ribbons (`fan` in
  `15zk-cinquefoils.js`, the large-leaved avens' round leaf). A smooth leaf is no
  such case: without the shader's midrib and fold a glossy one is a plastic paddle,
  white from end to end (V4.96's buckbean).
- **A bud like a cut gem.** Ten sides with every other one proud by a sixth is
  a flat-faced pentagon, and shines like one: all six of that chunk's were. A
  ridge and two sides to a face (fifteen) is round between its ridges, and a
  closed flower has more on it than its skin: a beak or parted points, its
  bractlets, its hair. Look at one in the hand first.
- **A point where the plant is round.** A sheet's last row closes to a point.
  For a blunt or round end stop the outline at half its width.
- **Under the ground.** A leaf hanging from a point at ground level ends
  below it: start a few millimetres up and turn any direction that heads
  down back to level.
- **Tuning the light plant.** Since V4.54 nobody sees it: beyond the whole
  plants a plant is pictures of its own whole model on cards
  (`html/scene3d/15ia-handcards.js`), and the light build is its shadow and
  what a click picks. Give it the plant's outline in a few hundred to two
  thousand triangles and spend nothing on its flowers. The far picture is
  worth one look all the same: a card is the whole model, so what is thin
  there is thin in the model. And it is the shadow: a flat ribbon for a head one can see
  through is a black bar on the ground (`check.py` names it, V4.88). A few threads for such a
  head, a thin tube for a dense one.
- **A tuft that never bends, and one with a hole in it.** Until V4.88 the grass kit took a blade's own foot,
  4 mm up, for a blade that touches the ground, and cut its `arch` to a tenth; the switch that let a row out of
  it (`hang: true`) went in V5.34, when the last eight were mended. A tuft that bends sinks, and has a V of
  nothing in its middle: longer blades that lean less (`len`, `most`, `lean`) bring back its height, `mix` sends
  the blades of the middle every way, and `slump` says how much more the lowest hang. Look at a tuft with
  `side.py` before any picture: grass hangs.
- **Black and white dots.** Anything thinner than a pixel (an awn, a hair, the pale edge of a
  scale) breaks up from two metres on if it has two colours across it. One colour, and little
  contrast inside a scale: its foot three quarters of its colour, not half (V4.88).
- **Made thicker for the far picture.** A model keeps the plant's true
  widths. Until V4.56 a blade thinner than a far picture's texel came out as
  blobs, dots and dashes there; the pictures are now drawn by their cover,
  and a model whose blades or stems are a millimetre or two wide asks for a
  finer one with `card: { texel: 0.0025 }` beside its `rises` (the grasses'
  chunk has it). A model whose variants are its sexes says
  `card: { each: true }`, and each has its own pictures.
  `tools/hand_models/far.py NAMES` measures the far picture beside the whole
  plant (V4.61). If it is still wrong, say so in the report: it is the
  cards' to mend, in `html/scene3d/15ia-handcards.js`.
- **Small on a tall plant.** Over a metre, heads and leaves of the right size
  read as specks on poles: more stems, leaves on the branches, and judge it
  in the whole-plant picture, not the close one.
- **Hair as scribbles.** A fringe of the kit's hair wider than a few
  millimetres, or down a stem thicker than it, shows as white scratches.
  Leave hair off until it reads as hair close up. Down any stem it is two rows
  of white dots from half a metre, which no sheet shows (V4.80's pussytoes,
  V4.82's hedge nettle): single slivers, half the stem's own colour (`handHairs`, V5.47:
  how many to a metre, how long, how far off the stem), and look at them in the owner's walk.
- **What floats, hidden.** A pond in a yard is an opaque sheet 2 cm up. A model
  that lies on it says `afloat: true` beside its `stage` (the duckweed's), is
  drawn from a distance as its light plant and not as a card, and is
  photographed on that pond by `shoot.py` (V4.75). So its light build **is** seen, from
  five metres on: measure it with `far.py` and widen or narrow its blades until the
  cover is near 1 (the Sago Pondweed's was 0.6, the bladderwort's 1.7, V4.96). A plant
  that grows under the water is drawn as what comes to the top: everything in the first
  centimetre over the sheet, the lowest darkest and bluest (`under`, `15zzw-underwater.js`).
- **Strewn like a star.** Stems that float were dealt from the plant's middle outward,
  and three weeds were asterisks. Deal them by their own middles, over the whole patch,
  each lying its own way (`strewn`, V4.96).
- **An arrow leaf that is a blade.** A leaf with two lobes behind its stalk has every vein
  starting at the stalk, forward and back. Built as one sheet with a midrib from the lobes'
  ends it was a grass blade with a notch: two fans a half, from the stalk
  (`15zzs-arrowheads.js`, V4.96).
- **Leaves on the water, draped.** Laid at heights of their own they cut through one
  another; draped corner by corner over what is under them, a crowd of them is
  crumpled paper. A leaf is stiff: `rest` (`15zzv-pondlilies.js`) tips each one the way
  that lets it lie lowest on the others (V4.96).
- **A shape read off one photograph.** The sharpest picture of an arrowhead leaf is of
  the broadest one there is. Take a shape from what most of the photographs agree on,
  and a surface from the sharpest (V4.96).
- **What is low, photographed alone.** Every picture here stands a plant on open
  ground, and a yard's plants stand in beds: for 130 releases a drawn bed hid the
  low ones from eight metres on and no sheet showed it (V4.76). Before calling a
  mat or a rosette done, look at it once in a bed from across the yard.
- **Torn, or inside out.** Where a chunk numbers a leaf's corners itself, count
  the first after everything else that goes into the same part (its stalk; a
  speck put in half way), and wind it so that its face is up. From a few metres
  either one still passes for a plant: `check.py` names both (V4.79).
- **A ray cut with scissors.** A broad ray whose outline stops at its last row
  ends in a straight edge. Let that row stay wide and put one corner past its
  middle: a round end for one triangle a ray (`round`, `15o-aster.js`, V4.80).
- **All on one side.** Things set at every third or fifth step of the golden
  angle come round to a few directions. Give each kind steps of its own. A
  choice among stems by every 0.618th follows the spiral they stand on, and put
  every flower on one side of the mint: a second choice wants a second number
  (0.7549, V4.82).
- **Edge on.** A tall plant is looked at from beside its leaves, and a flat
  blade is a line from there: roll each a little on its stalk (the sunflower's
  vanished). A strap that stands up in the middle of a head is seen from its
  end, and the head has an egg in it: lay the inner ones out nearly as far as
  the outer, only shorter. A style's width goes across the head, not toward its
  middle (V4.82).
- **A bump that cancels itself out.** A leaf puffed between sunk veins, built as one
  sheet, comes out flat: where a corner is shared the light is read half way between
  the two slopes that meet there. Give each stretch between two veins corners of its
  own (`15zy-milkweed.js`, V4.83); it costs corners and no triangle.
- **Marked without its photographs.** Four readers who were given V4.96's pictures alone gave
  7.5 to 7.7; three who had each plant's photographs in the same picture gave a point less for
  the same work, and named what to mend. Always make the reader's board with two photographs
  and two pictures a row, and say nothing of earlier marks.
- **Scored before it was magnified.** Four batches running a flower called finished in
  the whole-plant picture was wrong beside its photograph at the same size: broad
  ovals for narrow petals, flat leaves for scoops. Do that in the first round.
- **A colour the viewer turns.** The season browns every herb's leaf
  (`01d-season.js`), so a crimson autumn comes out brick, and a violet comes out
  ten to sixteen degrees too pink (three batches running). Read the hue off the
  picture as well as off the photograph, and write what gives the photograph's.
- **A stage nobody photographed.** `shoot.py` takes the months in `shots.json`.
  Look once at every stage `check.py`'s year prints: the dogbane was committed
  with a notch in every yellow leaf (V4.79).
- **A stage whose name the suite cannot see.** `tests/test_hand_models.py` reads a model's
  stages from the text of its `stage` function and builds each: a name handed in from
  outside (`stage(start, end, 'seed')`) is never built there, or an unknown one is. Write
  every name inside the function, and let `build` stand a name it does not know (V4.96).
- **Two runs of `shoot.py` into one folder.** Each writes its job and its counts there,
  and two of three came back wrong or not at all. A folder a run, joined afterwards (V4.96).
- **A shoot the viewer squashes.** A stage named in `rises` is drawn at a fifth of its height
  in April and at nearly its full width, so a shoot that leans becomes a flat star on the
  ground. Build the spring stage near upright (V4.96: three of the cattail's kin).
- **A sword leaf that is a rush.** A strap narrowed over its whole length reads as a thread.
  It keeps its width for four fifths of it and closes at the end; a broken one goes over in
  an arch of several rows, or it is folded card (V4.96).
- **Down and wool as quills.** Slivers of any width read as spines. Seed coming off is
  tufts of `B.fuzz`; a pile on a club is under two millimetres long (V4.96).
- **A flower joined to nothing.** A stalk of one triangle narrows to nothing at one end.
  Cross two, one each way, or the flower floats at a hand's breadth (V4.96).
- **What lies on water cuts what it lies on.** Leaves set at chance heights a few
  millimetres apart draw a saw-tooth seam. Lay each on what is under it already (`mat`,
  `15zzv-pondlilies.js`), note it only when its veins are drawn, and bring stalks up
  through open water (V4.96).
- **A weed on glass.** A pond is an opaque sheet, so an underwater plant looks laid on it.
  Measure the darkest fifth of its photograph: that dark, between the threads, is what
  says depth. One uneven ribbon under each shoot gives it (`murk`, `15zzw-underwater.js`);
  a dark blade under every leaf was the teeth of a saw from two metres. The light build
  needs its share, for that is what is seen of a floating plant past five metres:
  `far.py` says when the two are as bright as each other (V4.96).
- **Dark in `B.leaf` is shade, not a colour.** The leaf shader (`01c-leaves.js`) reads a
  vertex colour under 1 as how much sky a leaf is robbed of, and the sun still lights it:
  a tint of 0.24 came out olive, and that weed's depth was missing for four rounds. What
  must be dark goes in `B.pig`, in a dark colour of its own; to darken a whole plant change
  the model's `leaf`, not its tints (V4.96).
- **The form the suite reads.** `skin: 'word', stage: stage` stand next to each other, a
  joint or a head in a table is an arrow function, and a stride round a list is guarded
  (`i * (list.length % 7 ? 7 : 1)`). Three modules failed on form alone (V4.96): run the whole
  suite at the first stage commit, not at the last.
- **An outline drawn from memory.** The Water Arum's leaf was an arrowhead and its hood a
  teardrop through three rounds of "nearly". Read half the outline off the sharpest
  photograph at a dozen heights, in shares of its length, and give the model that table
  (`HEART`, `HOOD`, `15zzze-waterarum.js`, V5.01): it is quicker than the second round.
- **A table on a pole.** A blade held level on an upright stalk is what no plant does. Fan the
  stalks out of their tuft, and let each blade go on the way its stalk was going (V5.01).
- **White dashes on a leaf.** A ribbon laid on a face as a vein is wound as that face is, or
  its pale back is what shows, in pieces. A rib is a tenth lighter than its leaf, no more
  (`handRays`, `15zzx-rosettes.js`, V5.01; the pond-lily's were the same in V4.96).
- **Seen from behind.** A bract or a leaf that hugs its stem shows its under side, which the
  shader draws dark: the owl clover's spike was a black cob. Draw such a part in `B.pig`,
  half lit from within (`lit(colour, 0.5)`, V5.01).
- **A red the spring turns green.** In a herb's first months the season takes its leaf colour a third
  of the way to a young yellow-green (`01d-season.js`), so the sarsaparilla's mahogany opened olive
  whatever red it was given. Start from a colour near black (`leafAt`), and give the leaf a tint whose
  hue takes that green out again (about [0.39, 0.08, 0.5], `15zzzc-baneberry.js`, V5.01).
- **A cut nobody can see, and a roof on every lobe.** The coltsfoot's lobes were parted by hairlines and
  each folded like a roof, and the leaf was a wheel of loose boards. An open cut is a seventh of a lobe
  wide and round at its foot; a lobe of a flat leaf rises a hundredth of its breadth, not a twentieth
  (`15zzzf-coltsfoot.js`, V5.01).
- **What clothed a stem, made slimmer.** The stem's end is then bare, and it is a cut tube: taper an axis
  to nothing whenever its bracts or its top leaves are made narrower (V5.01).
- **Leaves through one another.** Broad leaves set by chance pass through each other, and nobody sees it
  while all are one green: the water arum's were found in August, when some had turned yellow (V5.01).
  Look at a broad-leaved plant in the month its colours are mixed; `handClear` (`15zzx-rosettes.js`)
  gives each leaf the nearest place where it runs through none that stands already.
- **A drop, or a bead, as a white dot.** Water is the colour of what is behind it with one spark on it.
  Drawn white the sundew's drops were a dotted line round every leaf: a red bead, white only where it
  looks at the sky (`drop`, `15zzx-rosettes.js`). And a sliver comes to a point, so what it carries hangs
  in the air: a hair that ends in something is a strip (`hair`, V5.01).
- **A month number in a chunk.** The season is the scene's
  (`tests/test_scene_season.py`): a stage is read from the plant's own
  windows with `handPhase`, never `month <= 3`.

**Trees and shrubs, the thirty of V5.02 to V5.19:**

- **A body squeezed to its size.** What grows wider or taller than is recorded is scaled down, leaves
  and all, and they come out narrow. `sketch.py` prints both numbers in two seconds: settle the
  body there before the first picture.
- **A broom drawn as an umbrella.** A sagebrush's leaves stand along upright wands; hung by a tree's
  rule they lie flat, tier over tier. Its row of `HABITS` says `brush`, how steeply they rise (V5.19).
- **Flowers down to the lawn.** `sit.ends` puts a share of them on *every* card of the crown, the low
  and the inner ones too. A shrub that flowers at its top says `over`, the share of its height below
  which none stands, with more standing parts and `ends` at nought (V5.19).
- **The lighter build is what is seen.** At Lifelike the whole parts share 35,000 triangles, so of a big raceme
  six are whole and the rest are the lighter one, half a metre from the eye. Judge that one, and give
  it the bits that make the plant (`bits`, `22zb-sagebrush.js`), not a smooth lump of its colour.
- **A long thin part as a plank.** A spike's far picture is a square stretched over its box, and smeared
  smooth by the filter. It is read along its length now (`WOODY_PARTS.aniso`), and a spike whose
  surface is lumps says so with lumps, not with a colour (the Winterfat, V5.19).
- **A genus's bud on every kin.** Two willows' winter twigs were bright orange: their genus's bud, long
  and close, on a shrub of fine twigs. Photograph January of every kin, not only the month of the sheet.
- **A felted leaf beside a green one.** Leaves drawn by another builder (those on a catkin's own twig)
  take the plant's plain green. `handLeaf`'s `shade` may be a tint (V5.19). `greens.py` reads no
  grey leaf: read it off the photograph's sunlit pixels, and look at the whole plant.
- **The older kin, beside the new one.** The Silver Sagebrush of V5.16 was right alone and wrong the day
  the Big Sagebrush stood next to it. When a second kin is made, photograph the first again.
- **Fall by the calendar, and not by the tree (V5.46).** The app turns what is woody on one day, and the
  first mountain ash stood orange in the week its photographs show it green with red berries. Lay a
  kind's photographs of 14 to 28 September and of October out by the day they were taken on before its
  fall is drawn. A tree's record may say how many days after the rest it turns (`turns_late`,
  `data/town_trees.json`), and its leaves may turn one by one (`turns`, `22c-leafrows.js`).
- **A divided leaf that lies flat (V5.46).** The buckeye's five leaflets in one plane ran together and
  read as a maple's leaf. They hang from the top of their stalk (`parts.hang`).
- **A plume with something inside it (V5.46).** The tree lilac's was balls of wax, then rods, then flowers
  round a core that one saw. It is flowers alone, some hundreds (`22zh-lilac.js`).

## Budgets

`check.py` prints them and `tests/test_hand_models.py` holds them: a light
plant under 5,200 triangles and lighter than the whole one; a whole one under
95,000, and over 45,000 it is called heavy (the whole plants near the eye
share 900,000 at Lifelike). No part more than 0.8 of the plant's width from
its middle, none under the ground. The first month of flowering is `bud` or
`flower`, the last `flower`, `full` or `late`, and a plant that has died back
is `dry` or `rest`.

## What a release updates, and what it no longer has to

Updates: the chunk or the row; `html/scene3d/chunks.js` (a new chunk goes
between `15j-byhand.js` and `16-editing.js`, whatever its name); the plant's
row in `tools/hand_models/shots.json`; `queue.md` by its script; for a plant that
spreads, how many of it a grown patch is (`tools/hand_models/patches.py --write`, V5.32); the plan
with its sheets (`docs/plans/README.md` has the house style); one line in
`docs/OWNER_CHECKS.md`; `docs/ID_LEDGER.md`'s F369 row.

Does not: `tests/test_hand_models.py` counts and names no model (it reads
them from the chunks and checks the viewer agrees). The tests of the general
layers (`tests/test_flower_backs.py`, `tests/test_flower_clusters.py`,
`tests/test_accuracy_render.py`, `tests/test_tuft_render.py`,
`tests/test_crown_render.py`) mark their subjects `by_rule`, so a species
made by hand stays their subject and none has to be moved. A render test of
a general layer that is not in that list yet will read back nothing for a
plant once it is made: build its scenes through `by_rule` in
`tests/_support.py` and add it to the list in `tests/test_hand_models.py`. No worktree of the
last release is needed for the pictures before.

## Traps

- **The model's key is the first two words of the scientific name, lower
  case, hyphen and all** (`arctostaphylos uva-ursi`).
- **`flower_color` and `flower_form` are never changed to suit a model.** The
  model takes its colours from the photographs; where the catalogue's colour
  disagrees, the plan says so and the owner rules.
- **A model is the plant's botanical form and nothing of its use or meaning**
  (P12, `CLAUDE.md`).
- **Headless Chromium runs at two speeds, and which a run gets does not
  follow the plant.** On a slow run it draws thirty frames for every second
  of the page-time budget, in software; on a fast one it does not. So when a
  render test crawls after a model changed, time an unchanged plant the same
  way, from a clean start and one at a time, before blaming the model:
  `docs/plans/V4.52-five-more-of-the-most-planted.md` has the measurements.
  A stopped run leaves its browser running: stop the browser too
  (`pkill -f chrome-linux64/chrome` kills every test browser on the machine,
  so only with no other run going), or every later timing is of two browsers
  sharing the processor.
- **Nothing here has been seen on a graphics card by its maker.** Every
  release adds what to look at to `docs/OWNER_CHECKS.md`.

## What this process does not reach

It gets a plant's **form** right: its parts, their number, where they stand,
how they change through the year. Its maker's own reading of the first
twenty-five was 6 to 7 of 10 against the owner's 9.8, and the missing points
were the same on every plant: surface and light, hair, and the gathered detail a
photograph has. More plants made the same way do not close that; work on the kit
and the renderer does, and every model inherits it. V4.84 was the first of it: a
leaf's face and shine, and a plant dark inside (F395). What is left is a petal's
surface, hair and wax that are more than one number for a whole leaf, veins that
arch, and a judgement on a real screen.
