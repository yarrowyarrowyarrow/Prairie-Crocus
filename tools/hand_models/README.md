# Photographing a plant made by hand (V4.50; F369)

The owner starred nineteen plants on the reference page and reviewed 83
(`docs/feedback/2026-12-21-reference-page-notes.txt`, and ten later the same
evening in `2026-12-21-ten-more-reviews.txt`). Each plant made by hand
(`html/scene3d/15j-byhand.js` and a chunk a species) is shown to the owner
**before and after**, and that is how the work is steered: V4.48's five, then
*"Do the next five"*, then *"go ahead with the rest of the most popular in
batches of 5 at a time"*. These three scripts make those sheets.

```bash
# 1. the photographs for the plants of this batch, and a contact sheet of each (not committed)
python tools/hand_models/refs.py PICKS.json REFS "Achillea borealis" "Solidago rigida"

# 2. the pictures before: each plant as the general layers draw it, from this checkout
python tools/hand_models/shoot.py BEFORE --by-rule "Achillea borealis" "Solidago rigida"

# 3. the model's numbers, in seconds, after every edit and before any picture
python tools/hand_models/check.py "Achillea borealis" "Solidago rigida"

# 4. the pictures after
python tools/hand_models/shoot.py AFTER "Achillea borealis" "Solidago rigida"

# 5. the sheets: one set for docs/plans/V<release>/, one with the photographs for the owner
python tools/hand_models/sheets.py docs/plans/V4.50 --before BEFORE --after AFTER --was V4.49 --now V4.50 NAMES…
python tools/hand_models/sheets.py OWNER --before BEFORE --after AFTER --was V4.49 --now V4.50 --refs REFS NAMES…

# 6. the region's list by kinship, with what is now made struck through
python tools/hand_models/kinship.py
```

What each line is for:

0. **What to make, and in what order, is the `hand-models` skill**
   (`.claude/skills/hand-models/SKILL.md`), with the faults every first build
   has had. These are its commands.
1. `refs.py` downloads what the owner picked, or, for a plant the owner has
   not reviewed, the first two photographs the reference page offers for each
   part, and lays them out as `REFS/sheet_<plant>.jpg`. `PICKS.json` is the reference
   page's `picks` collection, which only a session can read
   (`tools/flower_refs/README.md`): **read it again for every batch**, and heed
   what `refs.py` prints first, each review not yet in `docs/feedback/` (V4.77). The photographs are other people's work:
   look at them, credit them on the owner's sheet, never commit them.
2. `--by-rule` marks the plant so the viewer draws it by the general layers
   although a model is made for it (`handModelFor` in
   `html/scene3d/15j-byhand.js`): the picture before, from this checkout and
   the same cameras. Until V4.53 this needed a second copy of the repository
   at the release before (`git worktree add`, and `--root` to use its viewer);
   `--root` remains, for a picture of what a release itself drew.
3. `check.py` builds every stage of each model under Node at the plant's own
   size, whole and light, and prints the stage of each month, the triangles,
   and anything wrong: a number that is not a number, a part under the ground
   or outside the plant's width, a budget passed, a leaf torn or built inside
   out (V4.79), a light plant whose shadow would be black bars beside a
   see-through one (V4.88). It exits 1 if anything is.
   A picture takes a minute and a look at it costs more, so photograph only
   what this passes. `--like OTHER/html` compares instead: it builds the same
   plants in another checkout's viewer and names each whose shape or colour is
   not the same to the last number, which is how a row added to a chunk is
   shown to have left the plants already in it alone.
4. `shoot.py` prints how many pictures it took, and leaves `counts.json`: the
   triangles the viewer drew for each. A count short of what it asked for
   means the viewer threw: the line above it says what. It also joins each
   plant's close, whole and far pictures into `<plant>_strip.jpg`: one image
   to look at after a run.
5. `sheets.py` lays them out. Without `--refs` it also prints the plan's
   table of triangles, from the two `counts.json` and the model check, so no
   number in a plan is copied by hand. The copy with `--refs` is for the owner alone; its heading
   says whether the owner picked the photographs.
6. `kinship.py` rewrites `.claude/skills/hand-models/queue.md`
   (`tests/test_hand_models.py` fails until it has, once a plant is made).

**`shots.json`** has a row for every plant made: `focus` (how far up the plant
its flowers are, so the close camera looks at them), `close` (how near that
camera stands, in metres, for a flower a centimetre across: a quarter metre
or more where it does not say), `head` in place of `close` (how many
centimetres across the close picture is, taken of the flower head that stands
nearest the camera: for heads that hang at a plant's edge; `nth` 1 is the next
one, `up` the heights it looks between, `[0.8, 1.01]` the top fifth), `flower` (the month to
photograph it in flower, where the middle of its recorded flowering is not the
one), `also` (other months and which views), `year` (the pictures on the
sheet's second row, with their captions) and `refs` (the owner's picks shown
on the owner's copy). Add the row with the model.

The cameras are worked out from the plant's own height and width
(`shoot.cameras`): close on the flowers, the whole plant, and from seven
metres through a long lens, which is past where a plant is drawn whole
(`HAND_NEAR.reach`) and so shows its cards (V4.54: pictures of the whole
model, `html/scene3d/15ia-handcards.js`). Two more cameras are there to ask
for by name: `--views high,above` photographs the flowering month from half
way up the sky and from nearly overhead, where a far plant changes to its
picture from above. A third, `leaf`, looks down at the leaves about its foot
(V4.75), for a plant known by them: a row's `also` and `year` may name any of
the three. `--turn 90` walks every camera a quarter of
the way round the plant. `--variant 1` draws each plant as its model's other
variant, which for the meadow-rues and the field pussytoes is the female
(the names are the same, so give it a folder of its own). `--draw whole` has every made plant drawn whole
whatever its distance, `--draw far` every one as its cards even close to,
`--draw cut` the same with the cards cut out and not drawn by their cover
(what a canvas with one sample a pixel draws, and all of them before V4.56),
and `--draw light` the cards off (the light plant, as before V4.54): the
same view three ways is how a far picture is judged.

**`side.py`** (V4.88) draws a made plant flat from the side in four seconds, with no browser:
its own triangles in their own colours, several stages side by side. No light and no season, so
nothing about colour or shine; it is for the plant's **habit**, and for what a number just did.

```bash
python tools/hand_models/side.py S/side.jpg "Koeleria macrantha" leaf,flower,seed,dry
```

**`--loupe` and `compare.py`** (V4.88) are for one head, one spikelet, one leaf. The
close camera looks at the plant's middle line, and a head that leans out is not in it.
`--loupe 12,4` finds the thickest cluster of the plant's own shapes nearest the camera and
photographs it 12 cm and 4 cm across; `compare.py` cuts it and the photograph to the same
size, side by side, and reads the colour of either.

```bash
python tools/hand_models/shoot.py S/look --loupe 12,4 --months 6,8 "Carex retrorsa"        # its heads in June and August
python tools/hand_models/shoot.py S/look --loupe 6 --part leaf --up 0.1,0.4 "Carex retrorsa" # a leaf low down (--turn 90, --nth 1: another)
python tools/hand_models/compare.py beside S/b.jpg PHOTO.jpg 0.3,0.2,0.7,0.8 S/look/carex_retrorsa_m8_pig_4cm.jpg 0,0,1,1
python tools/hand_models/compare.py colour PHOTO.jpg 0.42,0.40,0.50,0.52                     # hue in degrees, strength, brightness
```

**Do this in the first round**: every flower called finished in the picture of the whole
plant has been wrong beside its photograph at one size.

**`--bed 5`** (V4.88) is the other end of it: five of every plant named in one bed, as a
person at its edge sees them. A plant alone before the camera hides what this shows at
once: dead leaves lying as straight spokes, stems that vanish between a tuft and its
heads, a far picture paler than the plant beside it, a clump too thin among its kin.

```bash
python tools/hand_models/shoot.py S/look --bed 5 --months 6,8 "Carex retrorsa"             # carex_retrorsa_m6_bed.jpg, …_m8_bed.jpg
python tools/hand_models/shoot.py S/look --bed 5 --months 7 "Carex retrorsa" "Carex aurea" # several together: bed_m7.jpg
```

**`far.py`** (V4.61) puts numbers to that: each plant drawn whole and as its far
picture from the same place, and how much the far one covers, how much of it
is in the wrong place (`apart`), how bright it is, how much light and dark is
in it and how far its colour is out, from eight heights between a mouse's and
straight above.

```bash
python tools/hand_models/far.py "Monarda fistulosa" "Festuca hallii"          # a minute for six plants
python tools/hand_models/far.py --look S/far "Monarda fistulosa"              # and a picture: whole above, far below
python tools/hand_models/far.py --set '{"sharp": 0.7}' "Monarda fistulosa"   # with a setting of HAND_CARD's changed
```

A cover, a light and a contrast of 1 are right, and an `apart` and a colour of
0. **Look at a bed as well**: V4.61's two worst faults (plants that were a pale
double of themselves, and plants washed out) passed every number.

```bash
python tools/hand_models/far.py --hour 19 --bed 5 "Monarda fistulosa"         # five by five of it, at seven in the evening
```

`--bed N` stands N by N of the plant in each other's shade, and `--hour H` is the
hour of the day, with the sun's shadows laid as they are in a yard, and the plant
looked at against the sun as well (V5.35). `foot` and `top` are the light of the
lowest and of the highest third of what is seen. At noon a plant by itself hides
what a bed shows in the evening: until V5.35 a far bed was lit to the soil.
`worst side` is the light from the side where it is farthest out, of the plant where
that is most, for a mean over sides hides one: a bed right from beside the sun was
twice too bright against it.

**`patches.py`** (V5.32) says how many plants a grown patch is, for every kind
that creeps, runs, seeds itself or is a ground cover: it builds the model, looks
at it from above and counts how much of its circle it hides. The viewer's table
(`HAND_PATCH` in `html/scene3d/15ie-patch.js`) is written by it. **Run it with
`--write` after making or changing a model of a plant that spreads**, or
`tests/test_patches.py` fails.

```bash
python tools/hand_models/patches.py                        # every kind, beside the table; a few seconds
python tools/hand_models/patches.py "Fragaria virginiana"  # one
python tools/hand_models/patches.py --write                # and write the table
```

## A batch by several agents at once (V4.55)

```bash
# a. each family's brief, and a shots file of its own (the folder is the family's scratch)
python tools/hand_models/brief.py PICKS.json S/grasses "Elymus canadensis" "Festuca hallii"

# b. the batch: the Workflow tool, not a shell
#    Workflow({ scriptPath: 'tools/hand_models/batch.workflow.js', args: { root, scratch: S, families: [...] } })

# c. check the finished rows and bring them into the shared shots.json
python tools/hand_models/gather.py --dry S/grasses S/sedges
python tools/hand_models/gather.py S/grasses S/sedges
```

a. `brief.py` writes `brief.json`: each plant's key, the height and width the
   viewer will draw it at, the months the scene gives it, the catalogue's
   facts a model reads, and the owner's note, ticks and clicked colours where
   the plant was reviewed. It prints one line a plant; `MADE ALREADY` marks
   one whose kin are being added to its chunk. A second run keeps the rows
   its maker has finished.
b. `batch.workflow.js` is run by a session, a family a pipeline: build,
   review by an agent that did not build it, fix. Its header lists `args`.
   Every command an agent runs is prefixed `HAND_SHOTS=S/<family>/shots.json`,
   which points `check.py` and `shoot.py` at that family's rows: nobody
   writes the shared file while others are reading it.
c. `gather.py` refuses a row whose plant has no model, whose `year` names a
   picture the row does not take or that is not in `S/<family>/after/`, or
   whose `refs` are not at most five photograph ids, and writes nothing while
   anything is refused. `--dry` only checks. Read "REFUSED" lines; the last
   line says how many rows went in.

`check.py` leaves out a chunk that does not parse and names it ("left out"),
and fails only for a plant that was asked about: with several chunks being
written at once, a neighbour's half-saved file is not this plant's fault.

## A woody plant's parts (V4.57)

```bash
# the parts' numbers, in seconds: every part, every stage of its year, full and lighter
python tools/hand_models/check_woody.py "Prunus virginiana"

# the pictures: before (the general layers) and after, from a shrub's cameras
python tools/hand_models/shoot.py BEFORE --woody --by-rule "Prunus virginiana"
python tools/hand_models/shoot.py AFTER --woody "Prunus virginiana"

# the pictures before again, from where the pictures after stood, and a sheet
python tools/hand_models/shoot.py BEFORE --woody --by-rule --like AFTER "Prunus virginiana"
python tools/hand_models/sheets.py OUT --woody --before BEFORE --after AFTER --was V4.68 --now V4.69 "Prunus virginiana"
```

A tree or a shrub keeps the body the app grows and its species' model gives
it parts on the crown's twig ends (`html/scene3d/22k-woodyparts.js`; the
`hand-models` skill and `docs/plans/woody-by-hand/design.md` say what a model
is). `check_woody.py` prints each part's year month by month, its triangles
in both builds and anything wrong, and exits 1 if anything is. `--woody`
reads `woody_shots.json` in place of `shots.json` (the herbs' rows are held
to the herbs' models by a test) and uses the cameras a shrub needs: 0.3 m and
0.7 m off the crown's surface, 1 m, 4 m, 10 m, 40 m, the stems' foot, and
above. It holds the air still for the picture: the top of a 5 m shrub swings
further than the 0.3 m its close camera stands off, so in wind no two runs
framed the same leaves. `--detail 1` is the default Detail (Lifelike where it
does not say), `--months 5,8` chooses the months, `--kind male` the other sex
of a plant that has two, and `--draw parts` or `--draw pictures` has every
part itself, or every part its picture, whatever the distance. A close-up picks
its place from the part it finds nearest, and a plant drawn by the rules has no
part: `--like AFTER` stands each picture of the same name where that one stood,
so the two show the same twig (V4.69). `sheets.py --woody` lays a shrub's, a
tree's or a vine's pictures out, before over after, from its row in
`woody_shots.json`.

**`sketch.py`** (V5.19) draws the body alone, from the side, in two seconds and with no
browser: the wood, the leaf cards and the outline the catalogue records. A species may be
followed by settings laid over its row of `HABITS` (`html/scene3d/22h-habit.js`), so several
can be set side by side before any picture is taken. The two numbers to read are **how tall
and how wide it was built**: a body far from 1 is squeezed to its size, and its leaves with it.

```bash
python tools/hand_models/sketch.py S/bodies.png "Rhus aromatica" "Rhus aromatica" '{"fill": 0.3, "stems": 2}'
```

Software rendering changes light and edges, not shapes or sizes; what only a
graphics card can show is in `docs/OWNER_CHECKS.md`.
