# Picking each plant's reference photographs (V4.35; one pass, V4.36)

The page the owner marks, for every native of the region, which photographs
each part of its 3D model should be drawn from: its flower, the cluster, its
fruit, a leaf, its bark, the whole plant, winter. Why, and what the picks are
for:
[`docs/plans/V4.35-the-road-to-9.8-for-flowers.md`](../../docs/plans/V4.35-the-road-to-9.8-for-flowers.md)
(step 2),
[`docs/plans/V4.35-flowers-near-the-eye.md`](../../docs/plans/V4.35-flowers-near-the-eye.md)
and
[`docs/plans/V4.36-one-pass-over-every-plant.md`](../../docs/plans/V4.36-one-pass-over-every-plant.md).

It is an artifact on claude.ai, private to the owner:
**<https://claude.ai/artifact/FwTwW89RiQgZpxyQnxuJe6>** (slug `78fab4fd-9c5b-45d0-a46a-76320b5ab43b`).

**It lists 233 plants since V4.39**: the seventeen the owner ruled not native
around Edmonton were taken out of `plants.json` and their sheets removed, and
nothing else changed; the picks and answers were read back before and after and
are identical ([plan](../../docs/plans/V4.39-seventeen-not-native-here.md)). A
rebuild lists the region's natives, so it agrees.

## For the owner

Open the link. It is one pass: everything a later step needs is asked here,
once. **Since V4.46 it opens on the plants most likely to be planted**
(the owner: "I want to focus on the species most likely to be planted in
Edmonton"), most likely first; the box above the list shows the ones
sometimes planted too, or every native, and the old orders are still offered.
Each plant says why it is in its group, under its name (`likely.py`).

**Once, before or after any plant**: press **Five questions, once** at the
top and answer what you can. They are the decisions the next releases wait
on.

**For each plant** (most take under a minute, because an earlier reading's
choices arrive already marked):

1. Look at **the model as it is drawn now** (its flowers close, in fruit
   where it has fruit, and whole) and at the photographs under it. Click any
   picture to see it larger.
2. The row of pills under the plant's name is its checklist: one for each
   part it is drawn from. A green one has a photograph; a dashed one has
   none yet.
3. Under a photograph that is a good reference, press what it shows best.
   Unmark one that is wrong. **More** offers the other parts. One good
   photograph for a part is enough, and a part with no good photograph can
   stay empty.
4. **If you like**, take its colours: press a colour (*Petal, at its tip*),
   open a photograph, click the spot. The next colour is ready for the next
   click, so a petal's tip, base and centre are three clicks. Fruit, leaf
   and bark the same way.
5. Tick **what is most wrong with the model**, and write what the photographs
   show that the model lacks. That sentence is worth more than the ticks.
6. **☆ A favourite** on about thirty: those get a flower made by hand.
7. **These are right. Next plant.**

It saves as you go (top right says *Saved*). Stop whenever you like; the
next step can start on thirty plants. If the top right ever says picks are
kept in this browser only, press **Copy all my picks** and paste the text
into a message to a session.

## For a session: reading the picks

Two things are in the artifact's database.

**One document a plant**, `picks/<plant id>`:

```
{sci, common,
 flower: [photo ids], side: [...], cluster: [...], fruit: [...], leaf: [...],
 bark: [...], plant: [...], winter: [...],
 colours: {tip: {hex, photo, cx, cy}, base: {...}, centre: {...},
           head: {...}, fruit: {...}, leaf: {...}, bark: {...}},
 wrong: [...], star, note, done, at}
```

- A **part** (`flower` one flower close, `side` a flower from the side or
  back, `cluster`, `fruit`, `leaf`, `bark`, `plant` the whole plant,
  `winter`) lists the photographs chosen for it. For a grass, sedge or rush
  `cluster` is its seed head; for a conifer `fruit` is its cones. A plant
  picked before V4.36 has only `flower`, `cluster` and `plant`.
- A photo id is iNaturalist's, the same id `data/fetched/model_review.json`
  keeps under `refs` and `data/fetched/photo_candidates.json` lists with its
  URL, licence and credit.
- `colours`: each is the mean of a 7-pixel patch the owner clicked, with the
  photograph it was taken from and where, as fractions of that photograph's
  **cell** (the photograph fitted inside a square, so allow for its shape).
  `tip` and `base` are both on one petal, so together they say where a petal
  is in that photograph. **They are what the owner saw on a small JPEG in
  some light: proposals to check against the photograph, not measurements.**
- `wrong` uses the page's keys: `colour`, `petals`, `size`, `centre`,
  `count`, `cluster`, `place`, `fruit`, `leaves`, `bark`, `habit`, `right`.
- `star`: one of the owner's favourites, for a flower made by hand (F369).

**The five questions**, `answers/decisions`, each the key of the answer
pressed, or absent while unanswered:

- `draw`: may the catalogue record more of how a flower is drawn (`yes`,
  `colours` for colours only for now, `no`). F362, F364.
- `fruit`: may fruit and seed be drawn for more plants from the colours
  picked (`yes`, `show` to be shown each first, `no`). F373. **A plant with
  a `fruit_color` is drawn with berries**, and only fleshy-fruited plants
  carry one on purpose: of the 115 natives with a fruit season and none,
  a handful have berries nobody recorded and the rest go to seed, which
  needs a drawing of its own, never a `fruit_color`.
- `texture`: which photograph licences may ship as a petal's texture
  (`cc0`, `ccby` for CC0 and CC BY, `all`, `none`). F368.
- `credit`: where a photograph's credit shows (`page`, `credits`, `both`).
- `focus`: depth of field in the Fly view (`try`, `no`). F366.
- `note`: anything the owner added.

Read with the artifact tools: `db_query` (or `db_list`) with the slug above
and collection `picks` (`where: {"done": true}` for the plants finished,
`{"star": true}` for the favourites), and `db_get` for `answers/decisions`.

**The owner's note, ticks and answers are the owner's**: keep each word for
word where it is recorded, as `docs/feedback/` keeps notes, and an answer to
one question is not an answer to another.

## For a session: rebuilding the page

It needs the photographs (about five minutes, from iNaturalist's open-data
store, which a cloud session can reach) and a picture of each model as the
viewer draws it now (software rendering: about fifteen minutes as four runs
side by side, an hour as one).

```bash
python scripts/model_references.py fetch
python scripts/model_references.py render          # or --only NAMES, in four runs
python tools/flower_refs/closeups.py --part 0/4    # and 1/4, 2/4, 3/4, side by side
python tools/flower_refs/build.py
```

`build.py` writes a folder named flower_refs under `data/fetched/` (ignored
by git): `index.html` (copied from here), `plants.json`, and
`p/<plant>.jpg`, one sheet a plant. It is about 100 MB. Publish that folder
to the same artifact with the artifact tool that publishes from files, in
two calls or more (one call takes 64 MiB and 256 files): half the sheets
first, then the rest with `plants.json` and the page last, so the page never
names a sheet that is not there yet. **Republish to the same
slug**: the picks live with the artifact, and a new artifact starts empty.
The page declares the `db` capability; a republish keeps it.

**Three things the picks are saved under, none of which may change**
(`tests/test_flower_refs.py`): a plant's id (its scientific name in lower
case with underscores), a part's key, and a question's key. Add; never
rename or drop.
