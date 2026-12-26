# The person of the 3D view

`html/assets/people/gardener.glb` is the man who walks a yard in the 3D view
(V4.98, `html/scene3d/20b-gardener.js`). He is not drawn by our code: he and his
movements come from **Microsoft's Rocketbox Avatar Library**
(<https://github.com/microsoft/Microsoft-Rocketbox>), and the two scripts here
make the one file from it. Nothing here runs in the app.

**Licence.** MIT, "Copyright (c) 2020 Microsoft". The notice has to go wherever
a copy goes, so it stands beside the file (`html/assets/people/LICENSE.txt`),
is named in the file itself (`asset.copyright`), and both installers carry it
with the rest of `html/`.

## What is done to him

`make.py` takes the library's `Gardener_Male_01` and:

- stands him in metres, facing +z, 1.75 m tall;
- keeps two meshes, `body` and `head` (with the hat), so that the view from his
  own eyes can leave the head out;
- dyes his jacket, trousers and boots (one table of colours near the top of the
  script; his folds, seams and face are the library's);
- sews him a straw hat of plaited braid, and puts the shade of its brim on his
  face;
- keeps ten movements, thinned to the frames they need, under the names the
  viewer asks for (`MOVES`): the walk and the run on the spot and beginning on
  the same foot, with their stride measured from the feet; sitting down, sitting
  and getting up end to end on one spot, lifted to the height of the app's
  bench.

What the viewer has to know about them (stride, how high the seat was, which way
each turn goes, where the net is gripped) is written into the file's own scene
`extras`, so no number is copied into the viewer by hand.

## Making it again

1. The library, outside the project (3 GB with everything; only this man, his
   pictures and the ten movements are wanted), and `npm pack three@0.180.0`.
2. A folder with `data/` (`Gardener_Male_01.fbx` and the movements' `.max.fbx`
   files, side by side) and `three/` (the npm package, unpacked).
3. Read them with three.js's own FBX reader in headless Chromium. Each movement
   has the frames a second to read it at; the empty list keeps every bone:

   ```bash
   NODE_PATH=$(npm root -g) node read.cjs FOLDER read.json Gardener_Male_01 '' 'm_idle_neutral_02:10 m_idle_look_around_01:12 m_walk_fast_02:30 m_run_fast_01:30 m_sit_down_chair_01:20 m_sit_stand_up_chair_01:20 m_sit_chair_breathe_01:8 m_sit_chair_idle_relaxed_01:8 m_turn_left_180:20 m_turn_right_180:20'
   ```

4. Make the file. `TEXTURES` is the folder with his `m106_*.tga`; it takes about
   a second:

   ```bash
   python3 make.py read.json TEXTURES gardener.glb --who m106
   ```

5. Look at him in the viewer's Walk door, and run his tests: they read the
   bones, the movements' lengths, the stride, the height of the seat, the file's
   size and the licence off the file.

   ```bash
   python scripts/run_tests.py --all tests.test_gardener tests.test_bench tests.test_figures
   ```

`--who m11` dresses `Male_Adult_11`, a young man in a shirt and jeans, the other
one that was tried (`docs/plans/V4.98-a-person-and-a-bench.md`).
