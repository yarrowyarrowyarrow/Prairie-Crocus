# The things that stand in a yard

`html/assets/things/` holds what the 3D view draws a yard's bee hotel, bee log,
snag, brush pile, compost bin, rain barrel, fire ring, bench, door, downspout and
tap with, and the stones of its rock gardens and walls (V5.12, F431;
`html/scene3d/02m-things.js`). These scripts make every file in it. Nothing here
runs in the app.

**No picture and no model in it is anybody else's.** All of it is arithmetic: a
board is cut out of a tree that is grown first, ring by ring, and then left out in
the weather; a stone is broken and worn round. Photographs were looked at while
they were made (Open Images), and none was copied from or kept.

## What it makes

- **A look** is a sheet that repeats, laid at the size it is in life: sawn cedar,
  bare trunk, bark, cut ends, rusted steel, granite. Two pictures each:
  `<look>.webp` is its colour, `<look>_n.jpg` its relief (red and green) and how
  rough it is (blue). `looks.py` lists them; `wood.py` and `stuff.py` make them.
- **A thing** is one `.glb` at its own size in metres, x along its long side, y up,
  its front toward +z, its foot on y = 0. It is a mesh to each look it wears, and
  each point's colour carries a tint and, in the fourth number, how much of the sky
  it sees, worked out by casting rays. `things.py` lists them; the makers are in
  `things.py`, `deadwood.py`, `made.py`, `stones.py` and `shelter.py`.
- **`things.json`** tells the viewer what there is: each thing's size and how it is
  scaled, each look's size, how metal it is and its own even colour (what it is
  drawn in until its pictures have come, and at the plainest Detail).

## Making them again

Python 3.10 or newer with `numpy`, `scipy`, `Pillow`, `shapely` and `embreex` (rays),
in an environment of its own: the app needs none of the last. From this folder:

```bash
python make.py
```

makes everything in about two minutes; names after it make those looks and things
only (`python make.py bench cedar`). The same code makes the same files.

Then look at them, for no test can say whether a thing looks real:

```bash
python scripts/run_tests.py --all tests.test_yard_things
python scripts/make_yard_pictures.py
```

The second photographs each in the app's own viewer, which is also where the Yard
list's pictures come from. Commit both folders together, or the list shows what
the 3D no longer does.

## Adding one, or changing one

- **Its size and height are the catalogue's** (`src/db/structures.py`,
  `src/scene_structures.py`), and `THINGS` says how it is scaled: `uniform`, `wide`
  (as wide as it is drawn and as high as it is made), `bench` (its slats grow, its
  ends do not), `wall` (it stands at the face of a house) or `frame` (a pergola: any
  length and any width, of more boards and not longer ones; the letters of a group
  that say so are in `shelter.py`). The shade map and the
  walker read the catalogue's, so a model that is taller than it says is wrong.
- **Build it as it is put together**: boards with a thickness and soft edges,
  screws, a gap where one board meets the next. What reads as a drawing is an edge
  with no width and a colour with no variation.
- **A part that has to move or stretch has a `group`** (`board(…, group="slats")`),
  and `thingFor` in the viewer says what is done with it.
- **Say nothing that nobody recorded** (P9): no name on a barrel, no bird on the
  snag, no nest in the log.
- **Keep it under 36,000 triangles and 1 MB** (`tests/test_yard_things.py`). A yard may have a dozen; what
  one look is worn by is one drawing, so a thing that uses the looks there are costs
  a graphics card less than one that brings its own.
