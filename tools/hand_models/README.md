# Photographing a plant made by hand (V4.50; F369)

The owner starred nineteen plants on the reference page and reviewed 73
(`docs/feedback/2026-12-21-reference-page-notes.txt`). Each plant made by hand
(`html/scene3d/15j-byhand.js` and a chunk a species) is shown to the owner
**before and after**, and that is how the work is steered: V4.48's five, then
*"Do the next five"*, then *"go ahead with the rest of the most popular in
batches of 5 at a time"*. These three scripts make those sheets.

```bash
# 1. the owner's photographs for the plants of this batch (not committed)
python tools/hand_models/refs.py PICKS.json REFS "Achillea borealis" "Solidago rigida"

# 2. the pictures before: the release before, from its own viewer
git worktree add ../before origin/V4.49
python tools/hand_models/shoot.py BEFORE --root ../before/html "Achillea borealis" "Solidago rigida"

# 3. the pictures after, from this checkout
python tools/hand_models/shoot.py AFTER "Achillea borealis" "Solidago rigida"

# 4. the sheets: one set for docs/plans/V<release>/, one with the photographs for the owner
python tools/hand_models/sheets.py docs/plans/V4.50 --before BEFORE --after AFTER --was V4.49 --now V4.50 NAMES…
python tools/hand_models/sheets.py OWNER --before BEFORE --after AFTER --was V4.49 --now V4.50 --refs REFS NAMES…
```

What each line is for:

1. `refs.py` downloads what the owner picked. `PICKS.json` is the reference
   page's `picks` collection, which only a session can read
   (`tools/flower_refs/README.md`). The photographs are other people's work:
   look at them, credit them on the owner's sheet, never commit them.
2. `git worktree add` puts a second copy of the repository, at the release
   before, in a folder beside this one, without touching this checkout (safer
   than switching branches with work in hand). `--root` makes `shoot.py` use
   that copy's viewer with this checkout's scenes, so both sets of pictures
   are of the same plant from the same cameras. Remove it afterwards with
   `git worktree remove ../before`.
3. `shoot.py` prints how many pictures it took, and leaves `counts.json`: the
   triangles the viewer drew for each, which the plan's table quotes. A
   picture count short of what it asked for means the viewer threw: the line
   above it says what.
4. `sheets.py` lays them out. The copy with `--refs` is for the owner alone.

**`shots.json`** has a row for every plant made: `focus` (how far up the plant
its flowers are, so the close camera looks at them), `close` (how near that
camera stands, in metres, for a flower a centimetre across: a quarter metre
or more where it does not say), `flower` (the month to
photograph it in flower, where the middle of its recorded flowering is not the
one), `also` (other months and which views), `year` (the pictures on the
sheet's second row, with their captions) and `refs` (the owner's picks shown
on the owner's copy). Add the row with the model.

The cameras are worked out from the plant's own height and width
(`shoot.cameras`): close on the flowers, the whole plant, and from seven
metres through a long lens, which is past where a plant is drawn whole
(`HAND_NEAR.reach`) and so shows the light version.

Software rendering changes light and edges, not shapes or sizes; what only a
graphics card can show is in `docs/OWNER_CHECKS.md`.
