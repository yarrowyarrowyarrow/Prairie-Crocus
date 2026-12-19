# Picking each flower's reference photographs (V4.35)

The page the owner marks, for each native that flowers, which photographs its
3D flower should be drawn from. Why, and what the picks are for:
[`docs/plans/V4.35-the-road-to-9.8-for-flowers.md`](../../docs/plans/V4.35-the-road-to-9.8-for-flowers.md)
(step 2) and
[`docs/plans/V4.35-flowers-near-the-eye.md`](../../docs/plans/V4.35-flowers-near-the-eye.md).

It is an artifact on claude.ai, private to the owner:
**<https://claude.ai/artifact/FwTwW89RiQgZpxyQnxuJe6>** (slug `78fab4fd-9c5b-45d0-a46a-76320b5ab43b`).

## For the owner

Open the link. Plants are listed weakest model first. For each one:

1. Look at **the model as it is drawn now** and at the photographs under it.
   Click any picture to see it larger; *Full size on iNaturalist* opens the
   photographer's own.
2. Under each photograph that is a good reference, press what it shows best:
   **One flower** (close enough to count petals and see the centre), **The
   cluster** (how the flowers are held together), **Whole plant** (the plant
   in flower). One photograph can be more than one. Two or three of each is
   plenty. Some arrive already marked: an earlier reading's choices. Unmark
   any you disagree with.
3. Tick **what is most wrong with the model**, and write in the box what the
   photographs show that the model lacks. That sentence is worth more than
   the ticks.
4. **These are right. Next plant.**

It saves as you go (top right says *Saved*). Do as many as you like at a
sitting; thirty plants is enough for the next step to start. If the top right
ever says picks are kept in this browser only, press **Copy all my picks**
and paste the text into a message to a session.

## For a session: reading the picks

The picks are in the artifact's database, one document a plant:

```
picks/<plant id>   {sci, common, flower: [photo ids], cluster: [...], plant: [...],
                    wrong: [...], note, done, at}
```

Read them with the artifact tools: `db_query` (or `db_list`) with the slug
above and collection `picks`; `where: {"done": true}` for the plants the
owner finished. A photo id is iNaturalist's, the same id
`data/fetched/model_review.json` keeps under `refs` and
`data/fetched/photo_candidates.json` lists with its URL, licence and credit.
`wrong` uses the page's words: `colour`, `petals`, `size`, `count`, `place`,
`centre`, `cluster`, `leaves`, `habit`, `right`.

**The owner's note and ticks are the owner's**: keep the note word for word
where it is recorded, as `docs/feedback/` keeps notes.

## For a session: rebuilding the page

It needs the photographs (about five minutes, from iNaturalist's open-data
store, which a cloud session can reach) and a picture of each model as the
viewer draws it now (software rendering: about fifteen minutes as four runs
side by side, an hour as one).

```bash
python scripts/model_references.py fetch
python scripts/model_references.py render --only "<the flowering natives>"
python tools/flower_refs/closeups.py --part 0/4    # and 1/4, 2/4, 3/4, side by side
python tools/flower_refs/build.py
```

`build.py` writes `data/fetched/flower_refs/` (ignored by git): `index.html`
(copied from here), `plants.json`, and `p/<plant>.jpg`, one sheet a plant.
Publish that folder to the same artifact with the artifact tool that
publishes from files, in two calls (it is over the 64 MiB one call takes):
the page, `plants.json` and half the sheets, then the rest. **Republish to
the same slug**: the picks live with the artifact, and a new artifact starts
empty. The page declares the `db` capability; a republish keeps it.

A plant's id is its scientific name in lower case with underscores. Do not
change how it is made: the saved picks are keyed on it.
