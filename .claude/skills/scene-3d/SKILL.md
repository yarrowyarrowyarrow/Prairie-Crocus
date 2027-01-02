---
name: scene-3d
description: Use for any work on the 3D preview — the Scene JSON (src/scene_contract.py build_scene), the viewer's chunks in html/scene3d/, the 3D window and its Look, Walk and Fly doors (src/scene3d_*.py), src/map3d_widget.py and src/map3d_js.py, plant bodies and models, seasons and the timeline, the window.perma* hooks and the bridge with their contract tests, how the viewer is served, and what to test and look at when touching any of it. Read models.md before touching a plant model.
---

# The 2D→3D pipeline (View → 3D Preview)

## Purpose / when to use

Everything between the project dict and pixels in the 3D window. Use this
skill when you: add a field to the Scene JSON, change plant/building/terrain
rendering, add a `window.perma*`
hook, or edit the viewer's chunks under `html/scene3d/` (the shell page,
`html/scene3d.html`, is at its ceiling and only loads them).

**The 3D preview is active work: the owner is perfecting it through January
2027. No session can see it on a graphics card, so every 3D change lists what
to look at in docs/OWNER_CHECKS.md.** What a session can do is draw the yard
in software and read the pictures: `python scripts/render_yard.py --still --out <dir>`
(the `verify` skill has its options). Every 3D increment ends by running it.


**Read [models.md](models.md) first** (moved from CLAUDE.md in V3.90): which
plans hold the 3D review, the owner's decisions, and every plant model read
against its photographs, with what is still wrong. Its last section (V4.34)
is how the surfaces are drawn (petals, a leaf's veins and fold, a card's
relief), the walker's and the flyer's bodies, and how to photograph any of it
from an insect's distance.

## Architecture in one page

```
project dict (GeoJSON FeatureCollection)
  │
  ▼
src/scene_contract.py   build_scene(project, *, year=0, get_plant=None,
  │                       elevation=None, when=None, wind=True,
  │                       memo=None, plant_by_name=None)
  │                     → Scene JSON (SCENE_VERSION = 1, local metres,
  │                       +x east / +y north, origin = scene_views.origin_of:
  │                       it must not move when a plant is added)
  ▼
src/scene3d_window.py   Scene3DWindow._push_scene()  (year/month/hour sliders,
  │                     off-thread terrain fetch, wildlife push)
  ▼
src/map3d_widget.py     Map3DWidget.offer_scene(scene)  →  run_js(...)
  │                     (queues JS until loadFinished)
  ▼
src/map3d_js.py         builders emit "window.permaX && window.permaX(json)"
  │
  ▼
html/scene3d.html       built-in three.js viewer (ES modules + importmap,
                        vendored three.js in html/vendor/, served over
                        http://127.0.0.1 by src/web_assets.py)
```

Nothing renders until Python pushes a scene: every hook is registered by the
page and every builder is `&&`-guarded, so a push before load is a silent
no-op — which is why `Map3DWidget.run_js` queues JS until `loadFinished` and
replays it.

## The Scene JSON — the versioned project→3D contract

`src/scene_contract.py:build_scene` is **one pure function** (Qt-free,
DB-free — `get_plant` injectable) producing the renderer-agnostic scene. The
full schema lives in its module docstring; the shape:

`version, year, month, origin{lat,lng}, bounds, focus|None,
views{street, house}, boundary, plants[], buildings[] (kind:
building|canopy, roof), structures[], ground, surfaces[], lines[],
street|None, season, terrain|None, sun|None, is_night`.
(`scan_points` and `splat` went with the yard scan in V3.22; `focus`, `views`
and a plant's `gone` came in V3.43, `views.house` in V3.44, `ground`,
`surfaces`, `lines`, `street` and a building's `roof` in V3.45, and `season`
and a plant's `season` in V3.46; its `timeline_notes` went in V5.13.)

Rules of the contract:

- **Coordinates are local metres** about the origin (+x east, +y north).
  The viewer remaps to three.js Y-up: `x_east → +x`, `y_north → −z`,
  `height → +y` (documented in the `html/scene3d.html` header). Never put
  lat/lng in a scene field — re-frame via `src/projection.py` first.
- **Plant sizing/presence comes from `src/scene3d.py`**
  (`plant_3d_state` ← `growth_scale_factor` / `spread_scale_factor` /
  `spread_aggressiveness`), the *same* module the 2D growth timeline uses —
  the two views agree by construction. Never compute growth in the window or
  the viewer. `tests/test_scene3d.py` pins the formulas;
  `tests/test_scene_contract.py:test_plants_match_scene3d_growth` pins the
  wiring.
- **Versioning judgment**: `SCENE_VERSION` is 1. *Additive* fields (a new key
  the viewer feature-checks) do NOT bump it — that's how `genus`,
  `flower_form`, `fruit_color`, `is_night` etc. landed. Bump only when the
  meaning/units/frame of an *existing* field changes so an old viewer would
  misrender. Either way: update the docstring schema, add a case to
  `tests/test_scene_contract.py`, and keep the scene `json.dumps`-able
  (`test_version_and_serialisable` enforces plain data).
- `year=0` means **mature reference** (full size), not "just planted" —
  `growth_scale_factor(0, …) == 1.0`. Off-by-one thinking here breaks the
  timeline slider.
- Scene bounds floor at ±25 m so near-empty designs still get a stage
  (`scripts/lib/sprite_gallery.py` deliberately fights this for single specimens).

## The whole yard (V3.43; read `docs/plans/V3.43-the-3d-preview-reviewed.md`)

The plan above is the programme for the preview (eight increments, F260–F267)
and its guardrails. Five rules came out of its first increment, each with a
test, and each is a mistake the viewer made for years because every audit
rendered one plant and nobody rendered a yard:

- **Frame `focus`, never `bounds`.** `bounds` is the stage, floored at ±25 m;
  `focus` is the design's own extent (`src/scene_views.py`). In the page ask
  `frameBox()`. A scene with no `focus` (the probes, the sprite gallery, which
  sets it to `None` on purpose) frames `bounds` as before.
- **Stand where `views.street` says.** A neighbour's spot at the real frontage,
  clear of trunks and buildings, the same in every year because it is worked
  out from the design as planted: the before/after page compares three years
  from it. The sidewalk and walk cameras and the walker's start read it. **Who
  stands stays as tall** (V5.13, F506): ground that arrives after the view lifts the
  eye and what it looks at each by its own (`settleOrbitOnGround(was)`, `01-core.js`),
  and how low the orbit goes is the ground under the eye, not the pivot's height.
- **A building is a `canopy_footprint` too.** `kind` is `canopy` only when the
  footprint says it is a tree's crown (`caster_kind`), as `src/shade.py` reads it.
- **`standing_plants(scene)` is what is in the yard this year.** A placed plant
  that is `gone` (`"shade"` or `"short_lived"`) stays in `plants` at opacity 0.
  The page's twin is `standing(p)` in `01-core.js`: use it for anything that
  draws, picks, blocks or counts. `opacity` below 1 means declining, nothing else.
- **Year 0 is the design fully grown.** Never caption it as planting day.

`tests/test_yard_render.py` pushes a yard built by the real `build_scene` into
the real viewer and reads the picture back (`html/yard_probe.html`).
`python scripts/render_yard.py --still --out DIR` draws the contact sheets every 3D
increment ends with; look at them, a green gate is not a picture.

## The yard itself (V3.45; `docs/plans/V3.45-your-yard-not-a-green-field.md`)

`src/scene_site.py` says what the ground is and `html/scene3d/02c-site.js`
draws it. The rules for anything you add there:

- **Decide in `scene_site.py`, draw in the chunk.** A new shape type gets a
  row in `SURFACE_KINDS` and its kind a look in `SURFACE_LOOK` (a `rank`, a
  `tile`, a base colour); `tests/test_scene_site.py` fails on either half
  missing. A type nobody mapped keeps the person's colour.
- **Texture, never geometry, but at the eye.** A surface is a polygon with a
  picture on it. No blades of grass and no chips of mulch are laid over a yard
  (V2.29): since V4.81 they are built once, photographed from above, and the
  photograph is laid down (`html/scene3d/02g-ground.js`, `02h-groundlook.js`;
  their row in `modules.md` has the rules, and `tests/test_ground_look.py` holds
  them). Since V5.12 a few thousand blades and loose pieces stand within a few
  steps of the eye and follow it (`02r-blades.js`, `02s-loose.js`), and wild
  grass stands in bunches (`02p-tufts.js`).
- **The ground bends (V5.12).** A dip, a mound or a bed's heap is inside
  `groundHeightAt` and `terrainHeightAt` both (`02n-lie.js`), so ask those and
  you need not know of it. How deep and how high is `src/scene_kinds.py`'s. Work
  on where things lie is kept from month to month (`lieKept`): the name it is
  kept under says all it goes by but the yard. Ask *which area is here* for many
  places through `byMetre` and `inRingOf`, never area by area.
- **A drawn surface is paint (V4.76).** Drawn after the ground and before all that
  stands (`GROUND_ORDER`, `SITE_ORDER`), it writes no depth, so it hides nothing
  that grows in it. Only a raised bed's soil, a deck's floor and laid stones are
  solid, and paint has one side. A deck of two steps or more is built (V5.42,
  `02ya-deck.js`): how high one stands there is `siteRiseAt`'s to say. Give nothing on the ground
  a depth of its own, and nothing that stands a `renderOrder` below 0
  (`tests/test_drawn_ground.py`).
- **What is not the design is quiet.** The ground outside the outline is a
  lawn paler and greyer than the yard's own (`ground: 'quiet_lawn'`; the owner,
  26 December 2026: "Quiet lawn outside", which takes back half of their D3;
  pale until V4.97). It says nothing about what grows there: draw nothing on it
  that nobody recorded, and count nothing from it. Houses are massing: light walls, a
  darker roof, and no colour nobody recorded. Since V4.15 (YD4 reopened D3)
  windows by rule (`src/scene_house.py`), never from a photograph or a
  record, and an eavestrough on every gable. A house of several parts has a
  roof over each since V5.13 (F465, `src/scene_roofs.py`). Since V4.17 (F331) **your own
  house** (inside the outline) is painted by rule and **the neighbours' go
  quiet**; with no outline nobody's is known and all stay plain. Never a
  button or a setting for any of it (the owner, V4.16: "less options").
- **A walk in the wild is the one place where the ground stands (V5.14).** There
  the community is the design, so `ground` is a kind of its own
  (`src/wild_ground.py`), grass stands over all of it, and past the fence the land
  rises under more of its trees (`02v`, `02w`, `02x`; their row in `modules.md`).
  What stands there still counts as nothing and is named nowhere, and is lower
  than any plant beside it. None of it is for a yard: V2.29's lesson holds there.
- **Never draw what is only assumed.** `street` is `None` unless the street's
  side was told or measured; a roof never makes a building taller than its
  recorded height. A line's height, a road's width and a roof's pitch are
  estimates stated in the module, not measurements. Where the street lies is
  `streetLies(sc)` (`02u-street.js`, V5.13), never a field of `street`.
- **Use `drapedShape` for anything flat on the ground.** Where there is terrain it
  is cut along the ground's own squares and lies on their flat halves
  (`shapedSurface`, V5.13, F461), so the ground never stands through it: with
  triangles of its own, a tenth of a real yard's lawn was under shards of the
  grass round it. **Read a real yard's heights, not a smooth slope, before saying
  a surface lies right**: every synthetic slope passed. `tests/test_paint_on_the_ground.py`
  measures it under Node in a fifth of a second, `tests/test_slope_render.py` on
  6 m of relief. Give a new look a `rank`: it orders overlapping surfaces and is
  the depth offset that stops them flickering.
- **Winter is a layer over the ground, not a look of it** (V4.83,
  `html/scene3d/02j-snow.js`; at Stylised it is still paint, `siteMat`). Whatever
  you lay or walk on the ground adds `snowTopAt(x, y)`, or it is buried; whatever
  stands is at `terrainHeightAt` as before. What people shovel is `SNOW_SWEPT`.
  The other seasons of a lawn and a meadow are `GROUND_TINT` and a square of their
  own for April; fallen leaves are `02k-litter.js`'s sheet and a pond is
  `02l-water.js`. The three share a row in `modules.md`.
- The materials are kept for the session: `siteSharedMats()` spares them from
  `disposeDesignGroup`. A per-surface material (a custom colour) is not shared
  and is disposed with the scene.

## The season and the years (V3.46; `docs/plans/V3.46-a-timeline-you-can-believe.md`)

`src/scene_season.py` decides the season and `html/scene3d/01d-season.js` is
the one place the viewer reads it. The rules for anything you add:

- **The dates are the region pack's frost dates plus stated offsets.** Never
  type a month into a chunk: ask `seasonSnow(month)`, `seasonGround(month)`,
  `leafless(p, month)`, `diedBack(p, month)`. `tests/test_scene_season.py`
  fails on a month comparison outside `01d-season.js`, where the old rules
  live on for a scene that does not say.
- **Colour a plant body with `bodyColor(p, month)`**, never `seasonalColor`
  directly (that is the fallback for a plant with no `season`: an evergreen,
  an older scene). A new `look` needs a row in `scene_season.LOOKS` and in the
  chunk's `SEASON_LOOK`; a test holds them equal.
- **A plant has a green and a size of its own** (V5.34, F266; `ownLook` in the same chunk, by
  where it stands). `bodyColor` has it in it. What a plant wears that is no leaf goes through
  `ownTone(p, colour)`, so that all of it is one tone near by and from afar, and **a picture of a
  kind is taken in `kindColor`**: in one plant's own colour there would be a picture to a plant.
  `tests/test_own_look.py` holds how far a plant may differ, and that no chunk goes round it.
- **A plant's `height_m` is never changed by the season.** A herb coming up
  carries `season.up`, and `bodyHeightOf(p)` is `fullBodyHeightOf(p)` times
  it. Anything that sits on a plant (a bloom, a berry, a perching animal)
  asks `bodyHeightOf`, or `scene_wildlife._drawn_height` in Python. The views
  and the focus must not move with the month.
- **A plant in flower is up and is not dry.** If you add a layer gated by
  month (seed heads were), check it against the plant's `look` as well.
- **A tint can only darken.** A dormant meadow and a just-thawed lawn are
  their own textures (`_MEADOW_DORMANT`, a look's `asleep`), not the green
  one multiplied, which is how October came out dark olive.
- **The line over the picture is the moment and the plants that stand**
  (`hudText`), and nothing opens under it. What the years had taken stood there
  from V3.46, behind a button: a list, bed by bed, with a ring on the ground at
  each spot. The owner took it out in V5.13 (F498): "I really dislike this popup
  and don't think the information is valuable enough to open or even be there at
  all. I want it to feel less cluttered." Do not bring it back under another
  name: View › Growth Snapshots draws the plants a year has lost, faint. What
  shades a plant is still `SuccessionEngine.main_shader`: never derive it a
  second way.
- **The shade-over-time model casts a building's real outline** (V3.46,
  `in_swept_ring`), as the shade map does, and nothing stands *under* a
  building; a herbaceous caster gets a deciduous crown's break. Before V3.46
  a building was its enclosing circle, and most of a plan's "shade deaths"
  were that circle.

## The window a homeowner opens (V3.44; `docs/plans/V3.44-getting-to-3d.md`)

The 3D preview opens from the simple app (the plan strip's *See it in 3D*, the
Overview's street item) without turning Advanced tools on. What that asks of
anything you add to it:

- **Three doors, the same window for everyone (V4.03, F327;
  `docs/plans/V4.03-the-three-doors-built.md`).** Row 1 holds the doors (👁
  Look, 🚶 Walk, 🐝 Fly), *When*, *Season* and *Time of day* as lists of named
  stops, 🌼 *In this garden* (below) and ⚙ (the exact sliders, Detail and, since
  V5.22, the insects on or off);
  row 2 the open door's own tools:
  Look the viewpoints (`Scene3DToolBar`'s `VIEWPOINTS` group), Reset, the
  Flyover and *Save a picture*; Walk *Look closer*, Plant, Remove and Net
  (`src/scene3d_edit_flow.py`); Fly the creature
  (`src/scene3d_creature_list.py`, the order Qt-free in
  `src/scene3d_picker.py`), 💡 which of its flowers are lit
  (`src/scene3d_lights_flow.py`, V5.27), *Tour its year* and *Show its plants*. The strip is
  `src/scene3d_doors.py` (presentation only), the glue
  `src/scene3d_doors_flow.py`: **`enter(win, door)` is the one way into a
  door**, and it stops whatever only the door being left can stop. **The
  Flyover hides the strip while it plays** (V4.18, the presentation mode):
  anything it must still offer goes in its letterbox, and a new overlay in
  the page is hidden by the `body.cinematic` rule unless added to its list. The modes
  are checkable actions (`win._walking`, `win._flying`), the doors their own
  buttons. **A new control goes in its door's row** (`build`), at most 15 in
  sight in any door (`test_scene3d_window`; 14 was V4.02's own target, and 🌼
  took Look to 15 in V4.06); the Advanced tools switch no
  longer reaches the window (YD12). The words and values of the stops are one
  Qt-free table, `src/scene3d_stops.py`. Esc that nothing else used goes back
  to Look (`Scene3DBridge.backToLook`); the viewer knows the door through
  `window.permaSetDoor`.
- **The window can sit beside the map (V4.04, `src/scene3d_dock.py`;
  `docs/plans/V4.04-beside-the-map.md`).** Look's ◫ (and View › *3D Beside the
  Map*, Ctrl+Shift+3, behind Advanced) moves the window itself into a
  splitter in the map's place; ⧉ takes it back, ✕ closes it. The same page
  throughout, so nothing you add needs a second copy, but **everything in the
  strip must fit a pane of about 450 px**: below its full width the strip
  makes the doors signs, folds the moment into one button, puts MENU tools
  under » in the order they were `add`ed (so add them in the order they
  matter) and stacks ⚙'s settings one to a row. Show or hide a tool with its
  own `setVisible`: the strip shows and hides only the tool's slot, and reads
  the owner's wish as `isVisibleTo(slot)`. `test_scene3d_dock` fits every
  door at 458 px.
- **The picture's overlays share the app's dark surface and never touch**
  (V4.03): the summary, the graphics note, the creature chips and the mode's
  hint; the note over the chips in `#corner`, the hint in `#bottom-row`.
  `html/overlay_probe.html` and `tests/test_scene3d_overlays.py` read every
  rectangle at 960 × 700, 1366 × 728 and 446 × 531, the picture beside the map
  (V4.04): a new overlay goes in that probe. Narrower than 600 px the card
  takes the width and the summary and hint step aside while it is open; the
  summary reserves the roster's room only while the roster shows
  (`body.roster-open`, set by `_rosterShown` in `19-roster.js`).
- **🌼 *In this garden* (V4.06, F321; `docs/plans/V4.06-in-this-garden.md`)**
  is a drawer at the picture's right, in every door. Its words are Qt-free in
  `src/garden_list.py` (`build(scene)`: the plants standing, by the month;
  what depends on what stands is kept in a memo, so a slider tick pays only
  for the month), pushed with every scene by `src/scene3d_garden_flow.py`
  through `window.permaSetGarden(block)`; 🌼 sends `window.permaShowGarden(on)`
  and the page's own ✕ answers on the bridge (`gardenShown(bool)`). The page
  is `html/scene3d/28b-garden.js` (28b because `29-camera.js` stays last): a
  row hovered or tapped lights that kind's plants with a ring on the ground
  (`onGround`), an animal row rings the creature. The animals are the Design
  tab's, out by **`what_it_feeds.out_in`, the one rule for who is out in a
  month** (F332): ask it, never a month list of your own. The Fly door's ✨
  *Show its plants* sends `window.permaShowCreature({name, plant_ids})`, which
  opens the creature's card and presses the card's own light button, so the
  card and the lights always agree. Below 600 px the drawer is a sheet over
  the top half and the summary and hint step aside (`!important`: the modes
  set the hint's display inline). The spotlight and *Who's here* are gone;
  the roster and labels stay for the reference window's Identify.
- **A month you can open (V4.08, F322; `docs/plans/V4.08-a-month-you-can-open.md`).**
  Every month on a card, and each of the drawer's twelve bars, is a button
  (`html/scene3d/28c-months.js`, after 28b). The rows come from Python with
  the cards (`src/card_months.py` via `scene_dossier`'s `year`): **the page
  parses no month text**, and a row with no months is not drawn. A click asks
  the window (`_bridge.monthChosen(m)`); the window moves its own Season
  slider (`scene3d_garden_flow.on_month`), so never set the month in the
  page. Until the push arrives the drawer names the month and dims its lists
  (`gardenWant`); a card's month opens the drawer with the card's subject said
  at its head and a link back. Key handlers for a row of months stop the
  arrows at the document: the walker and the flight listen on the window.
  `tests/test_scene3d_round_trip.py` drives a bar's click through the real
  `QWebChannel` to the slider and back, the one test that runs this page
  inside Qt (in a child process, drawn in software).
- **The sliders are the record of the moment.** `self._year` / `_month` /
  `_hour` are read in a dozen places, so they stay plain `QSlider`s; their
  marks (V3.99, F315) are a strip beside each (`scene3d_slider_marks.TimeMarks`,
  words from the Qt-free `scene3d_marks`), the day's band from the scene's own
  night rule; the lists set them and follow them
  (`when_bar.set_time(..., quiet=True)` in `_update_labels`). A list never
  names a stop the picture is not at: off a stop it gains one entry that says
  where it is ("Seventh summer").
- **The years and the seasons play in any view** (V5.43, F284; `src/scene3d_play_flow.py`,
  `28ea-play.js`, `28eb-melt.js`; their row in `modules.md`). A step waits for its picture
  and for its photographs: a month that may come before them asks `playRuns()` first. What
  a person does with the moment that stands calls `play_flow.rest(win)`, and what moves the
  moment calls `play_flow.stop(win)`. `soft` and a number for `ease_growth` are said by
  `play_flow.how_shown` alone.
- **It opens on `scene3d_stops.OPENING`** (the owner's D5: fifth summer, July,
  15:00, from the street), once per design (`_on_new_design`, keyed on the
  scene's origin), never while Walk, a flight or the Flyover owns the camera.
  The view itself is `scene_views.opening_view(views)`: the street unless
  `views.street.behind` (a building hides the planting, or it is all at the
  back), then the house, else the whole yard.
- **Named views are `window.permaShowView('street'|'house'|'above'|'whole')`**
  (`html/scene3d/27-views.js`, `Map3DWidget.show_view`). Where each stands is
  in the scene: `views.street`, `views.house` (`scene_views.house_view`: the
  largest building inside the outline, or the one under the pin when nothing
  is outlined; absent otherwise, and the button says what it needs), `focus`
  for above. **A yard with no outline is still a yard**: its own extent stands
  in for the outline (the simple app's usual design is a pin and a bed). A
  walk through a wild community has no views, and stands on a meadow: ask
  `scene_site.is_walk`, never the file's `reference_version`, which one taken
  into Design still carries though it is a yard by then (F515, V5.13).
- **Metres are counted from the scene's `origin`, by everybody** (F486, F515).
  It does not move when a plant is put in or pulled. A press in the picture
  comes back in its metres (`plantAt`, `pullAt`), and the window turns them
  into a place on the earth from the same point:
  `scene3d_edit_flow.scene_center(win)`, never a middle worked out anew.
- **What is pressed is what the pointer names** (F514): `scenePick` says which
  body, and which of its kind, was hit, and `plantPressed` (`16-editing.js`)
  whose foot it stands on. A young one that came up round its parent
  (`spreadPlacements`) is in no list: it is given back as itself, a
  `recruit`, and `notPlanted` says why it stays (F560). The ground under the
  pointer lies behind whatever stands there, up to 7.5 m behind it. It is for
  what goes into the ground, and only as far as one can walk (`plantSpotAt`).
- **A plant made by hand may be many bodies, and is one plant** (V5.32, F572): what creeps, runs or
  seeds itself stands with its shoots round it (`15ie-patch.js`; its row in `modules.md`). Never take a
  body's number in its mesh for the plant's: ask `userData.own` and `shoot`, or `patchOf`.
- **Listen for `mouseleave`, never `pointerleave`** (V5.20, F521): in the app's own window
  Qt tells a page the first when the pointer goes and never the second, though it sends
  every other pointer event. A name or a mark that goes only at `pointerleave` stays.
- **The mode's hint folds to a chip** (`28f-hint-fold.js`, V4.37): it watches `#bee-hint` and hides it with a class on `body`, so whatever writes the hint needs no change; a hint with the class `acts` (it asks for an answer) is never left folded. H is its key.
- **A design planted over several years** arrives already cut down: `build_scene` asks `planting_years.present` first, and `scene.stage` says how many plants are still to go in (the line over the picture reads it).
- **`29-camera.js` is the last chunk** (V3.99; `27-views.js` was before it).
  A probe that needs the whole viewer waits for `moveCamera` and every other
  function it calls. Earlier chunks call into it `typeof`-guarded.
- **The camera moves, it does not cut, only when a person asks** (V3.99,
  F309). `moveCamera(place, ease)` runs a placement and, with `ease`, replays
  it over 450 to 650 ms on `17-anim.js`'s tweens; a hand on the controls ends
  it. `permaShowView`, `permaResetView`, `permaSetWalkMode` and
  `permaSetBeeMode` take a trailing `ease`, and only the windows' buttons pass
  it (`map3d_js`'s `ease=True`): a still, the before/after page, the contact
  sheets and every probe place the camera and read it back at once. R is
  Reset view and Space pauses the Flyover, on the page, never while typing.
- **The Flyover goes round the garden** (V5.13, F452; `29-camera.js`, *The
  Flyover's way round the yard*): `cineCourse` works out what fills the picture,
  how near, how high and how fast at each bearing from what can be seen past the
  houses, `cineOpen` begins where most is, `cineFromHere` goes on as a hand left
  it, and `cineRain` stands at the roof's water while the shower falls (F470).
  Judge a change of it on a real narrow lot between two-storey houses, not on the
  example alone. Leaving it
  gives back the year, season and hour it was started from
  (`scene3d_flyover_flow._go_home`), unless Space holds it.
- **The wheel goes to what the pointer is on** (V5.13, F439), but to the animal
  while one is followed (V5.30), and another
  design starts the window over (`scene3d_doors_flow.start_over`): whatever a
  door or a view remembers of a yard is put away there.
- **A fence opens to somebody who keeps walking at it** (V5.13, F445;
  `fenceStep`, `FENCE_OPENS_S`). A wall, a hedge and a house do not.
- **Rain and snow fall at three depths** (V5.13, F434; `fallingDepth` in
  `01-core.js`, `28e-rain.js`), and most of a shower is its light and the wet
  ground (`groundWets`, one seam in `02h-groundlook.js`). A shower is asked for
  with its month and waits for it: **anything played on a scene waits for that
  scene to stand** (F433; it had not rained in the Flyover since V4.86).
- **Fences, walls and hedges are the walker's walls** (V3.99, F310): a line
  in `scene.lines` of those kinds 0.4 m or taller is a run of segments in
  `walkObstacles`. Past the stage (bounds and 8 m) `keepOnStage` draws the
  walker and the flyer back; the flyer also has `stageCeiling()`, and a flight
  forwards turns round two metres past `frameBox()` by itself (V5.33,
  `turnHome`, `06-fly.js`). What stands
  in a yard stops him too (V4.98, `_WALK_THINGS`: a share of its size, held to
  `src/yard_kinds.py` by `tests/test_walk_walls.py`), and a bench, which he can
  sit on (`20d-bench.js`; click it, or E beside it).
- **The person is a file, not code** (V4.98): `html/assets/people/gardener.glb`,
  made by `tools/person/` from Microsoft's Rocketbox library, posed by
  `manStep`. A page that needs him waits for `walkAvatar.userData.man`.
- **The ground round the yard and the street fade into the fog past the stage**
  (`stageGround`, 02-plants.js, F313): one shader patch with shared uniforms
  and its own program key. A new ground-like material outside the yard goes
  through it, or it will stand out as a hard edge through the haze. The fog's
  colour is the sky's at the horizon, turned (`_hazeOfSky`, 01-core.js): three
  mixes it in after the tone mapping and the sky dome does not go through that
  step, so the same number was a white line along the horizon until V4.97.
- **A scene push is cheap only because of two rules.** `build_scene(...,
  memo=self._memo)` keeps the shade simulation between pushes (a year already
  shown costs about 0.02 s, not 0.2 to 0.9 s; `src/scene_memo.py` says what is
  kept), and `wind_scene` reads the wind from the cache only. **Never let
  anything `build_scene` calls reach the network**: a slider waits for it, on
  the window's own thread wherever a scene is wanted at once, and the suite's
  network guard hides the cost by failing the request at once. A big design's tick is held by
  `tests/test_big_design_tick.py` (the 2,033-plant park, V4.25). Slider moves
  are coalesced (`PUSH_EVERY_MS`); a test that moves a slider twice calls
  `win._on_push_interval()` to end the interval. Since V4.45 (F383) the
  rest of a push keeps what it was told: the cards are built when the plants
  standing change (`walk_cards.key`; the viewer marks the year on a card
  itself), and the creatures and *In this garden* ask the catalogue through
  the window's `catalogue_reads.Reads` (`win._reads`). Its answers are
  shared, so **never change one in place**; a reader a push calls at every
  tick asks through it.
- **Nothing heavy on the window's thread** (V4.86; `src/scene3d_make_flow.py`).
  Qt moves the slider's handle from it and puts the page's frames on the
  screen from it, so whatever Python does there stops the picture as well: a
  drag on the example park held it for 85 % of the time. A month's scene, its
  text, its animals and the lists beside the picture are made on one thread
  per 3D window (`Maker.beside`), which **touches no widget** and reads what
  the window keeps only under `Maker.lock`. An hour is its light alone
  (`viewer.move_light`): **nothing `build_scene` makes may depend on the hour**
  but `sun` and `is_night`, which `tests/test_scene3d_make.py` holds. Time a
  slider in the app's own window: the page alone looked quick for a day while
  the app was not.
- **A set-down makes no object per plant or per part.** `permaSetScene` is the
  one moment the picture stops, and in the park that is sixty thousand twig
  ends: `22k-woodyparts.js` writes them as numbers into one sheet it keeps
  (`_wpSheet`), which took it from 1.0 s to 0.36.
- **The canvas is made solid after every frame** (`01-core.js`,
  `closeTheCanvas`, V4.86). A material that softens its edges
  (`alphaToCoverage`: far cards, crowns, barks, a shrub's parts) and any
  see-through shadow writes its share into the canvas's alpha too, and the
  browser lays the canvas over the page: the owner saw a pale border round
  every far plant for thirty releases. **No picture read from the canvas can
  show it** (`toDataURL`, `readPixels`, `render_yard.py`): for how a thing
  looks on the screen, photograph the page (`page.screenshot()`) too.
- **How often a frame is drawn** is `PACE` in `08-modes.js` (V4.86): the limits
  stand between a screen's ticks and never on one, or chance decides which
  ticks count (it drew 23 a second for 30). Something new that moves calls
  `stayLively(ms)`. What a slow computer is goes by the middle gap between
  frames (`steadyFps`, `28-adapt.js`), not the average.
- **`renderer.render` is wrapped** (`01-core.js`, `sayDepthAgain`, V4.86):
  the browser inside Qt can drop the page's depth test in the middle of a
  frame and go on saying it is on, and then the sky stands over the ground
  and a house is seen through its front. Each frame, and its picture after
  the shadows, switches the test off and on through `renderer.state`. Never
  set such a thing on the bare `gl`: three.js would not know.
- **What stands still is not drawn, nor placed, again** (V4.92, F400;
  `01f-still.js`, `docs/plans/V4.92-a-frame-of-fewer-drawings.md`). What keeps
  a graphics card waiting is the number of drawings, not their size: the park
  went from 2,130 a frame to 608. So:
  - The sun's shadow map is kept, and drawn again when something that casts
    has moved, come, gone or been written. That is seen by itself. **A depth
    material whose own numbers change calls `castsAgain()`**: nobody sees that.
  - **A thing of the design that is to move as an object says
    `matrixAutoUpdate = true`**, or it stays where the scene put it
    (`standsStill`). What leans or grows writes its instances, as before.
  - What is there for its shadow alone goes on the layer `CASTS_ONLY`
    (`castsOnly(mesh)`); a ray that looks for plants is a `pickingRay()`.
  - Things of one look are one mesh: `furnitureJoined`, `surfacesJoined`
    (a probe reads each by `userData.areas`), Fly's markers (`06d-markers.js`,
    in order from the farthest, for they are seen through one another).
  - **A figure is built in pieces and joined when it is finished**
    (`figureJoined(root, joints)`, `07d-figures.js`): one drawing between two
    joints, colour, shine and glow in its points. **A part that is to turn is
    named among the joints**, or it stands still; and nothing changes a
    piece's colour afterwards. See-through and two-sided, of one colour:
    `forceSinglePass: true`, or three.js draws it twice in every frame.
  - **An animal like one made before is a copy of it** (V4.95): whatever decides
    how one looks is in `_critKey` (`07-wildlife.js`), and nobody recolours one.
    How large it is drawn is not in it (V5.38): a copy takes its own size.
  - **A look that comes with a door is made once and kept** (its `dispose` does
    nothing), and is named in `askFigures` (`28ga-links.js`), so that the card
    has its program before anybody waits. A `ShaderMaterial` made anew is
    compiled anew, whatever `holdPrograms` keeps.
  - A shadow or a place that is left behind fails `tests/test_still.py`, which
    draws every shadow afresh beside the kept map in each frame; a figure that
    looks another joined than in pieces fails `tests/test_figures.py`. **Count a
    frame with the yard's animals in it** (`permaSetWildlife`): a page that is
    only given a scene has none, and the app has up to 26.
- **A scene is offered, and shown when it is ready** (V4.86, F396;
  `docs/plans/V4.86-the-3d-scene-quicker.md`). `viewer.offer_scene` hands the
  page the scene the sliders say; the month that stands goes on moving (now
  and then only, on a card that is slow, unless somebody moves the view) while
  threads and a few ms of each frame make what the new one needs; since
  V4.88 it is put together beside the one that stands, a few ms a frame, and
  swapped in whole (`28i-stands.js`), and one that has stood, or could be
  next, is kept as it stood (`28k-kept.js`). It is told where the scene lies and
  fetches it (`src/scene_text.py`, `28j-named.js`): **a long text is never
  pushed as a script**, which holds the window and then the page. The rules, for
  whatever is built next:
  - **It may not change a picture.** The builders are the ones
    `permaSetScene` runs; what was made ahead only waits under
    their own names. So a cache's name says *everything* that differs
    (a rounded length stood for another once), and a quicker sum gives the
    same number to the last bit.
  - **Compare two viewers by their pixels** when you change how something is
    made and not what: `render_yard.py --viewer-root` draws the same scenes
    with an older checkout's. Every fault of V4.86's was found that way.
  - **Reading the scene back, or placing a camera in it, right after a push
    wants `apply_scene`** (`_push_scene(now=True)`); a view or a walk sent
    after an offer waits for it by itself (`QK_WANT_THE_YARD`).
  - **What is not in the picture comes after it**: a new list or card a push
    fills is a step of `src/scene3d_settle_flow.py`, worked out beside the
    window (`make_flow.after`), and whatever reads it calls
    `settle_flow.finish(win)`.
  - **A number is a uniform**, never written into a shader's text, or every
    plant is a program for the driver to compile.
  - **A new kind of model is slow until it has a job in `28g-ahead.js`**: it
    works without one, made on the spot with the window standing still.
  - **Another Detail is one more scene on its way** (V4.90, `28l-detail.js`):
    for a while two stand side by side. What is made for all the plants of a
    Detail belongs in `DETAIL` (`04-quality.js`), or under a key that ends in
    its Detail; what is made for a scene to come asks
    `detailAs(DETAIL.wanted, …)`, never a bare `QUALITY`.
  - **What the eye comes near is made by the threads** (V4.90, `28m-near.js`)
    and stays its picture until it has come. A picture for somebody calls
    `handNearNow()` and `woodyPartsNow()`, which wait for nobody.
  - **A month stands before its photographs** (V4.95, `28o-late.js`): what is
    drawn until they are there is the light plant, another month's leaves in this
    month's colour, no flowers on a shrub. A new kind of picture goes into
    `_LT_OF`, or every month waits for it. An opening, another Detail, a still and
    whatever is built at once wait for everything, as they did.
  - **A month's new animals are made between the frames** (V5.38, `28p-animals.js`),
    while it is on its way, one bird to a frame, and set down all together; the last
    month's go on until then. So for a moment the lists name an animal that has no
    body yet (`WILDLIFE` has it, `wildlifeCritters` has not), and a picture for
    somebody calls `animalsNow()`. What is set down by `permaSetScene` itself has
    its animals at once.
  - **Two months share the rows that are the same** (V4.95, `22kb-partlist.js`):
    whoever writes into a plant's rows puts them back as they were before
    another month takes its place.
  - **Nothing that can wait is begun while a slider is dragged** (V4.95,
    `QUICK.hand`), and nothing is made anew at a step that was made before: 64 MB
    of new arrays and the browser goes through all it has, on the page's thread.
  - **A yard that is opened fills in** (V4.93, `28n-waves.js`): kind by kind, as
    what each is drawn with is there. So a thing asked for in `_ahNeeds` says
    for which plants (`lotFor`); what keeps clear of a plant asks
    `takesRoom(p)`, since one may be on its way; and a builder that goes by how
    many plants there are counts all of the scene's, or some of a yard is drawn
    from other bodies than the whole.
  - **What a kept month was built from may not change under it**: the window
    gives scenes that say another thing another number (`of`), and anything
    that changes a build and is in no scene calls `keptForget()`.
  - **The page may be at work before anybody has opened the window** (V4.88,
    `src/scene3d_early_flow.py`): it has no size, gets no animation frames and
    is seen by nobody. Ask `viewSize()` and never `innerWidth`; give a loop of
    your own to `takeSteps`; put what needs a look at it, or the network, where
    a person opens it (`win.refresh`), not where a scene is made.
  - **A builder that leaves something in a name at the top of a chunk** leaves
    it to its own month: the name goes in `28i-stands.js`' table
    (`tests/test_stands.py` reads the code and says which is missing). A long
    loop in a builder stops now and then (`yield`, in a function whose name
    ends in `Steps`), where another month may be drawn before it goes on.
- **One wind for everything that grows** (V5.44, `_windSway` in `01b-surface.js`): a new layer that sits on a plant
  names its plant's foot and goes with it, and its seat in JavaScript (`swayNow`, `21g-seats.js`) is held to the shader
  by `tests/test_one_wind.py`.
- **In Fly the garden behind the flower ahead is soft** (V5.45, `28p-soft.js`): what flies along with the eye, or falls
  between it and the garden, is named in `softFrame`'s `mine`, or it goes soft too (`tests/test_soft_background.py`).
- **The insect one flies as has a shadow that nobody draws** (V5.47, `06e-flyershade.js`): every look that is lit by the sun
  works it out in three.js's own light chunk. An animal's figure takes the sun's shadows (`figureJoined`) and throws none.
- **By night some of your house's windows are lit** (V5.49, `06f-lamplight.js`), and their light is a sum in every lit look,
  never a lamp of three.js's: one of those is another program for every plant. Anything else that is to shine joins
  `group.userData.lamps`.
- **The words are the simple app's.** The window's modules are in the
  vocabulary ratchet's `SIMPLE_MODULES`; the page and its scripts are under
  the 12 px floor (`tests/test_visual_floor.py`); the line over the picture
  says the year in the toolbar's words (`whenWords`, held equal to
  `scene3d_stops.when_words` by a test).

## How the viewer is served

`src/map3d_widget.py:Map3DWidget.__init__` loads `html/scene3d.html`, the
**built-in viewer**, over a loopback HTTP server
(`src/web_assets.py:builtin_viewer_url`). It is an ES-module app (importmap);
`file://` module loading broke on a newer bundled Chromium (V1.76), hence the
server. three.js is **vendored** under `html/vendor/three` —
`tests/test_scene3d_assets.py` fails the build if a CDN import sneaks back into
`html/scene3d.html`.

Until V3.91 the widget first looked for a separately built "map3d fork" in
`web3d/dist/` and loaded that instead. Nobody built it, and it had none of the
editing, walking or flight, so the lookup and `web3d/` went
(`docs/plans/V3.91-dead-code-dev-tools-and-the-fork.md`). The JS→Python bridge
is now registered on every `Map3DWidget`.

**The page gets Qt's `qwebchannel.js` from Python, never from a script tag**
(V4.04): `web_page.inject_channel_script(page)` (in `map3d_widget` until
V4.40, when the map came onto the same server) adds it as a
`QWebEngineScript` (DocumentCreation, MainWorld). A `<script src="qrc:…">` is
refused on a page served over http by Qt WebEngine 6.14, silently: the bridge
never connects and every JS→Python call is lost. `tests/test_scene3d_dock.py`
holds both halves.

**The page has a Content-Security-Policy (V4.44, F388;
`docs/plans/V4.44-a-policy-for-the-pages.md`)**, from
`web_assets.policy_for`: script only from the server's files and the page's
three inline scripts (by hash, worked out at serve time, so editing one needs
nothing else), and **no outside host at all**. What that asks of a chunk:

- **No inline handler** in markup a chunk builds (`onclick="…"`,
  `onerror="…"`): Chromium refuses it and the button does nothing. Use a
  listener; `01-core.js` has two on the document, capture phase, for the
  patterns that were inline: a `button[data-graphics]` click, and a photo's
  `error` taking away what its `data-gone` names (`figure` or the `img`). The
  boot script's own error listener leaves a `data-gone` photo alone, so a
  photo that fails is not shown as *3D viewer error*.
- **No string evaluated** (`eval`, `new Function`, a string to `setTimeout`),
  and no worker but the app's own file (`html/scene3d_thread.js`, V4.86).
- **Nothing from outside**: no CDN, no remote texture, no font host. A photo
  comes by `/__image`, a model by the vendored files.
- Probes may still reach the page's top-level `let`s with the frame's `eval`:
  the test servers add `'unsafe-eval'`, the app does not. A refusal under
  `headless_dom` or `render_yard.py` fails the test, and in the app it is a
  `csp:` line in `~/site-and-pattern-debug.log`.

## The `window.perma*` hook mechanic

Python talks to the viewer one way: `src/map3d_js.py` builders emit
`window.permaX && window.permaX(<json.dumps payload>);` and
`Map3DWidget.run_js` executes them; a result comes back through
`page().runJavaScript(js, callback)`. The viewer talks back through the
QWebChannel's `Scene3DBridge` (`src/map3d_widget.py`, registered as
`bridge`): a slot per message (`plantAt`, `pullAt`, `caught`, `inspected`,
`tourNext`, `backToLook` and the rest), every `bridge.<name>(` call in the
viewer pinned to a slot by `tests/test_bridge_contract.py`.

To add a hook:

1. Builder in `src/map3d_js.py` (json.dumps everything; keep the `&&` guard).
2. Thin `Map3DWidget` method calling `run_js`.
3. Register `window.permaYourHook = function (…) {…}` in the chunk that owns
   the behaviour, under `html/scene3d/` (the registrations have lived in the
   chunks since V2.24; `html/scene3d.html` is at its ceiling). A new chunk is
   added to `html/scene3d/chunks.js` in dependency order.
4. Run `python -m unittest tests.test_bridge_contract` —
   `TestScene3DHooks` asserts every `window.perma*` named in `src/map3d_js.py`
   is registered somewhere in the viewer (the shell page or any chunk), **and the reverse**: a
   `window.permaSet*` registered in the viewer that no builder drives fails as
   naming drift. Land builder + registration in the same change.
5. `tests/test_map3d_js.py` unit-tests the builder strings.

`window.permaResetView` is the one hook driven raw (the window's Reset-view
button and the sprite gallery) — it has its own contract test.

## The 3D window (`src/scene3d_window.py`)

`open_3d_view(main)` is the View-menu entry point (singleton on
`main._scene3d_window` — no new MainWindow method; the architecture guard's
method ceiling is why). The window owns **no geometry**: sliders (year 0–25,
month, hour 0–23 — past dusk = moonlit night scene) just call `_push_scene`,
which calls `build_scene` and `viewer.offer_scene`. Terrain arrives
cache-first, read beside the window (`qt_safety.thread_for`; `src/zoning.py:scene_elevation_grid`: since V4.26 the fine heights out to what stands round the outline, else the coarse model; read again when the design moves) and the
scene is re-pushed when it lands — never fetch on the UI thread. Each push
also recomputes ambient wildlife (`src/scene_wildlife.py:wildlife_for_scene`
+ `support_by_taxon`) — only creatures with a *documented* plant↔fauna edge to
a present plant are placed (design principle P9: nothing invented).

Sun convention everywhere: azimuth **degrees clockwise from north**, altitude
above horizon; `map3d_js.set_sun_for` applies the same `-lng/15 h` local-solar
shift as the 2D shade engine, so 2D shade and 3D shadows agree by
construction.

## Click to inspect: the dossier (V2.29)

Clicking a plant or creature opens an in-viewer card. The learning content is
built **in Python** by `src/scene_dossier.py` (Qt-free, every collaborator
injectable) and pushed with each scene via `map3d_js.set_dossier` →
`window.permaSetDossier`; `html/scene3d/10-inspect.js` renders it and draws the
food-web threads. The bridge stays **one-directional** — that is the whole
reason the content ships with the geometry rather than being fetched on click,
and it is why the card works in walk / fly / bee modes.

Things that will bite you:

- `userData.pick` is the hover NAME; `userData.pickId` is the plant id. Both are
  parallel arrays per InstancedMesh — a new plant family must set both or it
  will hover but not open.
- Creatures carry `on_id` (the anchor plant's id) from
  `src/scene_wildlife.py`; threads bind on that, not on the display name, so
  two plantings of one species don't merge.
- The dossier is keyed `{plants: {id-as-string: …}, fauna: {common_name: …}}` —
  ids for plants, names for creatures, because that is what a click has in hand.
- Every collaborator is called **once per design**, not per plant, and "only
  source here" is a set operation over the same edge query — never recompute a
  habitat score per plant here.
- `tests/test_scene_dossier.py` pins the honesty rules: unassessed toxicity
  reports as unassessed, prices are labelled estimates, and "only source" is
  relative to the design on screen.

### Species photos on the card

The card shows the species' own open-licensed iNaturalist photo. Four rules,
each with a test:

- **The URL never reaches the browser.** `_photo()` emits
  `{key, credit}` where `key` is an opaque `image_cache.cache_key` handle; the
  viewer fetches `/__image?k=<key>` from the app's own loopback server, and that
  route (`src/web_assets.py`) resolves keys **inside the photo cache directory
  and nowhere else**: it never takes a path (the path-taking `/__localfile`
  route went with the splat in V3.22). `tests/test_web_assets.py` drives the real
  server and asserts what it refuses.
- **A photo without a credit is not shown at all.** Showing an open-licensed
  image obliges us to name its author, so `_photo()` returns `None` when it
  cannot build a credit line, and `10-inspect.js` puts the `<img>` and its
  `<figcaption>` in one `<figure>` with no state where the caption is hidden.
  Use the single shared formatter `image_cache.credit_line` — it also avoids
  restating a licence the attribution already names in prose.
- **Cache-only on the push path.** `_photo()` calls `get_cached_image`, never
  `resolve_image`: it runs while building a scene push and must not block.
  Photos that are not cached yet are simply absent.
- **`src/photo_warm.py` fills the cache** (Qt-free, cancellable, resumable) on a
  thread beside the window, started by `scene3d_window._start_photo_warm`, which re-pushes
  the dossier every dozen photos so they appear as they land.

Visual check: serve `inspect_probe.html` from the **app's own** server
(`web_assets._ensure_server()`), not `python -m http.server` — the latter has no
`/__image`, so the figure removes itself (its `data-gone` listener, an
`onerror` until V4.44) and the probe reports
`photo=dropped` (that is the graceful path working, not a failure). Against the
app server it reports `photo=<W>x<H> · <name> · <credit>`.

## Aspect ratio: the V2.29 trap

Flora assets are authored at their species' **real height ÷ canopy** and
normalised **uniformly**; the instance scale divides the canopy by the measured
`half_width` (`unitXZ` in `04-quality.js`). Before this, assets were squashed to
1×1×1 and instanced by `(canopy_m, height_m, canopy_m)` — two different factors
— which stretched every foliage clump by the species' aspect (up to 4.2× on a
lodgepole pine). If you add a flora builder: shape it with
`mesh_ops.shape_to_aspect` (moves anchor points; branches re-stamped between
corrected ends) for anything with round foliage masses, or
`mesh_ops.squash_to_aspect` (exact, measured) for flat-leaf geometry only.
`tests/test_model_assets.py` fails the build if an archetype's authored aspect
drifts from its species' proportions — the guard that was missing when this bug
shipped, since triangle counts and node names were all correct throughout.

Also: `tierFor` is a **size** class (reads `height_m`), not a growth stage.

## Sprites and the sprite gallery

Plants render as instanced procedural archetypes in `html/scene3d.html`:
genus (from `scientific_name`, sent as `plants[].genus`) selects species
geometry; `flower_form`/`flower_color` + bloom window drive billboard flower
sprites; `fruit_color` + fruit window drive berries. The catalogue with the
builder-function names (`buildConiferGeo`, `generateDaVinciTree`,
`buildShrubGeo`…) is `docs/3D_SPRITES.md` — read it before adding a form.

- `scripts/lib/sprite_gallery.py:gallery_scenes()` builds one specimen scene per
  archetype/flower form **through the real `build_scene`** — so the gallery
  can never drift from the contract.
- As a window: `python -m scripts.lib.sprite_gallery_window` (off the View menu since V3.07).
- Standalone: `html/sprite_gallery.html` + generated
  `html/sprite_gallery_scenes.json`; regenerate with
  `scripts/make_gallery_scene.py` (and `scripts/render_flower_sprites.py` for
  the docs image) whenever sprite forms or exemplar seed data change.
- `tests/test_sprite_gallery.py` guards the scene set.

## GLB model assets (09-models.js, V2.27)

Blender-generated low-poly GLB archetypes under `html/assets/models/`
(`manifest.json` and the `.glb` files beside it) render **in place of** the procedural geometry above,
per archetype, with the procedural builders as the **permanent fallback** —
never delete them. Chunk `html/scene3d/09-models.js` fetches the manifest at
boot (fire-and-forget), and on ready clears the archetype
caches + re-pushes `lastSceneObj` (the `permaSetQuality` idiom). The lookups
(`window.glbTreeArch/glbShrubArch/glbHerbArch/glbLayerArch`) are
consumed GLB-first in `04-quality.js`.

Rules that keep it green:
- **09 registers NO `window.perma*` hooks** (the bridge contract is
  bidirectional); the `window.glb*` functions are invisible to it.
- Imported GLB **materials are discarded**; geometry joins the viewer's own
  `plantMaterial`s. `COLOR_0` is grayscale AO — all seasonal/health tints
  multiply through. **No animal is a GLB**: no insect since V5.30, no bird since
  V5.38 (the next two sections), no bat and no mouse since V5.49
  (`21m-mammals.js`, `src/mammal_forms.py`).
- GLB master geometries are protected from `disposeDesignGroup` via
  `window.glbSharedGeos` (05-flowers.js) — keep that hook if you touch
  disposal.
- Structures (`glbStructure`, consumed in 05-flowers.js buildStructures)
  are the one family that KEEPS its GLB materials — real-metre assets,
  cloned per placement, footprint-scaled by size_m; box fallback stays.
  **Since V5.12 they are the fallback**: `buildStructures` asks `thingFor`
  (`02m-things.js`) first, whose models and sheets are `html/assets/things/`,
  made by `tools/yard_things/` (its README is the procedure). After changing how
  one is drawn, take its picture for the Yard list again
  (`scripts/make_yard_pictures.py`).
- **A shader the browser refuses is not drawn, and nothing throws.** A probe
  page that loads `html/probe_watch.js` says so and its test fails; call
  `everyShader(w)` to ask every program of a scene (V5.12).
- The generator lives in `scripts/blender/assetlib` (headless + Blender-MCP,
  one shared build path); contract + regen commands: `docs/3D_ASSETS.md` and
  `scripts/blender/README.md`. Smoke probe: `html/model_probe.html`
  (`?month=1` winter bareness, `?close=1` critters).

## The insects (V5.30, F173 and F568; V5.31, F571; `docs/plans/V5.30-insects-with-bodies-of-their-own.md`)

- **Python says which body, the viewer draws it, and it knows no species.**
  `src/insect_forms.py` (bees, wasps, flies, beetles, bugs, ants, grasshoppers)
  and `src/lep_looks.py` (butterflies, moths) have a row for each genus: a `form`,
  a typical length, a look. `tests/test_insect_forms.py` fails on a name that one
  side uses and the other has not, and on a genus of the catalogue without a row.
  Both tables are estimates and go into no card, list or score (P9).
- **What is built whole is not joined again** (`kept` looks, `makeInsect`): one to
  five drawings each. A new body is a row of `IN_FORMS`, or a maker in
  `IN_MAKERS`; whatever decides its look is in `_critKey`.
- **A seat is a point of the plant that is drawn** (`21g-seats.js`), read again in
  every frame, so an insect goes with its flower. **`swayNow` is the shader's own
  sum**: change `_windSway` (`01b-surface.js`) and change it too, which
  `tests/test_insect_seats.py` holds. A plant made by hand, a crown and a plant of
  the general layers are each asked in their own way (`_seatHerbs`, `_seatCrown`,
  `_seatOthers`): **a new way to draw flowers needs its seats there**, or its bees
  sit on its leaves.
- **What an insect does is `insectGoes`** (`21h-goings.js`), not the birds' loop in
  `07-wildlife.js`. Its chance has a seed (F69): no `Math.random`. A picture for
  somebody calls `insectsNow()`.
- **To an animal a house is its walls** (F569, `18b-ways.js`). Whatever moves one
  heads for what `critterAim` says, never straight for its plant.
- **A click on an animal's name comes near to it** (`10d-cometo.js`), from a side
  that small pictures of the animal itself found open. A probe that reads the
  camera after a card was opened by name gives it its two seconds.
- **An insect is as large as it is from close by and larger from afar** (F571,
  `critterSizeAt`, `07-wildlife.js`): ask `drawnSizeOf(obj)` each time, keep no length
  of one, and say `userData.caught` while something else has its scale. In Look the
  near plane and the lowest the eye stands come down with it (`eyeSees`, `eyeStands`,
  `01-core.js`): never write 0.1 or 0.5 for them. `tests/test_near_size.py`.
- **The yard's light takes the green and the blue out of a dark colour**: a brown
  eye written `#6e1f14` comes out pure red. Mix a small dark part in the yard's
  light and look (V5.30).

## The birds (V5.38, F118; `docs/plans/V5.38-birds-with-feathers.md`)

- **Python says what, the viewer draws it, and it knows no species.**
  `src/bird_forms.py` (eighteen `SHAPES`, a row of `BIRDS` for each) and
  `src/bird_plumage.py` (its colours: `head(…)`, `body(…)`, `quills(…)`).
  `tests/test_bird_forms.py` builds all of them under Node and fails on a word one
  side uses and the other has not, a span that is not the recorded one, feet off
  what they stand on, a feather torn into another's.
- **An outline is traced from a photograph of the side**, in any unit (the row's
  `long` in cm scales it): stations `[forward, y of the back, forward, y of the
  belly, half the width, where the widest lies]`, as the bird SITS. It is turned
  back by the perch pitch, which the viewer puts on again.
- **Which plant a bird is at is `src/bird_body_plan.py`'s, and where on it the
  viewer's** (`21l-perches.js`, V5.41): the end of a shoot that the plant's drawn
  wood says it has (`userData.twigs`), the trunk, the top, the highest flower, or
  the ground at a plant of 0.4 m or less. So a new way to draw a tree or a shrub
  says where its twigs end; the lumps of *Stylised* do not, and there it is their
  outermost points, so look at a bird at all three Details. `c.route` is Python's
  and stays; `c.to` is where the seat is now. In Python a hawk's and an owl's
  soles are `PERCH_FOOT` of the span under the middle (`foot_at`).
- **Look for a bird by its name, not by its plant**: `comeToIt` finds the open side.
  The share of it that is seen, its feathers drawn alone and again with the yard
  before them, is the measure; it was 0.15 for the waxwing in July.
- **A colour is read off the photograph and written a fifth darker**: in the yard's
  light the sunlit side comes out that much lighter and a little yellower than it
  was written, white a little under it, and the shaded side darker and redder (the
  feathers have a light of their own for that, `PLUME.lit`). Then draw the bird as
  its photograph shows it, put the two side by side and sample both.
- **A folded wing is a `share` of the span** and `cover` says how far the coverts run
  out on the tail: wings drawn by eye came out 14 to 31% too short.
- **A leg that steps is turned by the ground gone over** (`birdSteps`, from
  `07-wildlife.js`), never by the clock: `userData.step` has the two hips. A perched
  bird sits across its twig and keeps to that (its seat's `yaw`).
- **What is painted is made once to a look** (`birdCoat`): `_plSheets` keeps 28,
  one sheet for day and night. A thread paints it in the app's window, so `plSheet`
  and `birdSkin` are plain numbers and ask nothing of the page or the scene.
  Its program, and the thinned one of a hummingbird's wing, are asked for ahead
  (`birdLooks`, `28ga-links.js`).

## Yard scan and splat backdrop: removed (V3.22)

The phone-scan import and the Gaussian-splat backdrop (`scan_import*`,
`scan_align`, `splat_backdrop`, `splat_flow`, Spark, the `/__localfile` route,
`capture_ortho`, the scene's `scan_points`/`splat`) were deleted in V3.22, RM-2;
the reasoning is in `docs/plans/V3.22-what-goes.md`. What remains: buildings a
scan produced are ordinary `canopy_footprint` features and still draw, shade
and extrude; an old design's `splat_backdrop` feature still opens and is
carried untouched on save; nothing reads it (`tests/test_old_scan_designs.py`).
`src/footprint_ndsm.py` / `src/footprint_extract.py` stay.

## What to test when touching any of this

| You touched | Run |
|-------------|-----|
| `src/scene_contract.py` / scene schema | `tests/test_scene_contract.py` |
| `src/scene_season.py`, `01d-season.js`, anything drawn by month | `tests/test_scene_season.py`, `tests/test_yard_render.py` (herb height in April, bare shrubs, the dormant meadow), then `scripts/render_yard.py` and look at the time sheet |
| `src/succession_engine.py`, `src/succession.py` | `tests/test_succession_engine.py`, `tests/test_succession.py`, `tests/test_yard_render.py` (what stands), `tests/test_plan_shade.py` |
| `src/scene_views.py`, a camera, the walk start, what counts as standing | `tests/test_scene_views.py`, `tests/test_yard_render.py` (the real viewer on a whole yard), `tests/test_walk_walls.py`, then `scripts/render_yard.py` and look |
| `src/scene3d.py` growth/spread math | `tests/test_scene3d.py` (and the 2D timeline still matches) |
| `src/map3d_js.py` builders / hooks | `tests/test_map3d_js.py` + `tests/test_bridge_contract.py` |
| `html/scene3d.html` | `tests/test_bridge_contract.py` + `tests/test_scene3d_assets.py` (no CDN, vendored files present) |
| old designs carrying a `splat_backdrop` feature | `tests/test_old_scan_designs.py` |
| `src/footprint_ndsm.py` / `src/footprint_extract.py` | `tests/test_footprint_ndsm.py`, `tests/test_footprint_extract.py` |
| `src/scene_wildlife.py` | `tests/test_scene_wildlife.py` |
| an insect's body, its look or its table (`src/insect_forms.py`, `src/lep_looks.py`, `21b` to `21f`, `06ca-lepwings.js`) | `tests/test_insect_forms.py` (the tables against the catalogue and the viewer's own lists; every body built under Node), with `--all` `tests/test_figures.py` and `tests/test_accuracy_render.py` (a bee's recorded bands) |
| a bird's body, its look or its tables (`src/bird_forms.py`, `src/bird_plumage.py`, `21i` to `21k`) | `tests/test_bird_forms.py` (all 49 built under Node, sitting, flying and walking, and gone over), `tests/test_bird_body_plan.py` (where each stands), and with `--all` `tests/test_figures.py`, `tests/test_no_jumps.py` and `tests/test_accuracy_render.py` |
| where an insect sits or what it does (`21g-seats.js`, `21h-goings.js`), the wind a plant stands in | `tests/test_insect_seats.py` (the seats and the wind's sum under Node; with `--all`, a yard of them in the real viewer for half a minute of its own time) |
| where a bird sits or how it lands (`21l-perches.js`), what a crown says of its twigs (`userData.twigs`), how the eye comes to a bird (`10d-cometo.js`) | `tests/test_perches.py` (every tree and shrub that a bird comes to, with that bird, under Node in ten seconds; with `--all`, yards in the real viewer with each bird chosen by its name), `tests/test_come_to_it.py`, `tests/test_no_jumps.py`; then photograph one by its name in July |
| how large an animal is drawn (`src/scene_wildlife.py` `_size_for`, `critterSizeAt` in `07-wildlife.js`), how near the eye sees or how low it stands (`eyeSees`, `eyeStands`, `01-core.js`) | `tests/test_creature_scale.py`, `tests/test_near_size.py` and, with `--all`, `tests/test_come_to_it.py` and `tests/test_insect_seats.py`; then photograph one from 3 m, 70 cm and 12 cm |
| `scripts/lib/sprite_gallery.py` / sprite forms | `tests/test_sprite_gallery.py` (+ regenerate the gallery JSON) |
| `html/scene3d/09-models.js` / `html/assets/models/` | `tests/test_model_assets.py` + `tests/test_scene3d_assets.py` + `tests/test_bridge_contract.py` |
| `scripts/blender/assetlib` generators | regenerate (`docs/3D_ASSETS.md`), then `tests/test_model_assets.py` + the model_probe screenshots |
| `src/scene3d_window.py` / `src/map3d_widget.py` | `tests/test_scene3d_window.py`, `tests/test_map3d_widget.py` (Qt-gated; self-skip headless); the bridge or anything the page calls on it: `tests/test_scene3d_round_trip.py` (slow tier: the real page in a real window) |
| `src/scene_dossier.py` / `html/scene3d/10-inspect.js` | `tests/test_scene_dossier.py` + `tests/test_bridge_contract.py`; visual check via `scripts/make_inspect_probe.py` + `html/inspect_probe.html` |
| the ground, or anything drawn lying on it (`02-plants.js` `buildGround`/`onGround`, contact shadows, boundary, buildings, `16-editing.js` `groundPointAt`, the orbit) | `tests/test_slope_render.py` (the real viewer in headless Chromium on a 6 m slope: everything that lies on the ground must agree with `terrainHeightAt`, V3.04) + `tests/test_terrain_height.py` |
| the things that stand in a yard, how the ground lies, standing grass, blades, loose pieces, laid stone, your own house (`02m-things.js` to `02t-laid.js`, `src/scene_kinds.py`, `tools/yard_things/`) | `tests/test_yard_things.py` and `tests/test_yard_lies.py` (files and sums, seconds), and with `--all` `tests/test_yard_things_drawn.py` (one yard with one of everything, `html/things_probe.html`); `tests/test_yard_render.py`, `tests/test_drawn_ground.py`, `tests/test_slope_render.py`; then photograph it from standing height and from six metres, and take the list's pictures again |
| a deck that stands at a height: its stairs, its railing, the door out to it (`src/decks.py`, `02ya-deck.js`) | `tests/test_decks.py` (two seconds, its shapes under Node) and, with `--all`, `tests/test_deck_drawn.py` (somebody walks over it in the viewer), `tests/test_house_drawn.py`, `tests/test_bed_layout.py`; then photograph one by a path, on a slope, from underneath and in January |
| what a hedge, a fence, a wall or a raised bed's frame is made of (`02i-uprights.js`) | `tests/test_uprights.py` (the shapes under Node in two seconds, the rest in the viewer through `html/upright_probe.html`), `tests/test_existing_hedge.py`, `tests/test_yard_render.py`, `tests/test_slope_render.py`; then `python tools/ground_walk.py`, which writes the owner's yard of them |
| what a ground is made of or how it takes the light (`02g-ground.js`, `02h-groundlook.js`), a new ground | `tests/test_ground_look.py` (`html/ground_probe.html` measures tone, contrast, relief and the time to build; Balanced and Lifelike), `tests/test_drawn_ground.py`, `tests/test_yard_render.py`; then `python tools/ground_walk.py`, which writes the owner's yard of every ground |
| snow, fallen leaves, a pond's water or its stones (`02j-snow.js`, `02k-litter.js`, `02l-water.js`), or a season fact they read | `tests/test_yard_year.py` (the owner's yard in four months in the real viewer through `html/year_probe.html`, a minute), `tests/test_scene_season.py`, `tests/test_ground_look.py`, `tests/test_yard_render.py`; then `python tools/ground_walk.py` if the yard itself changed, and look at January, April and October from standing height |
| what moves an animal, or is added to where it is drawn (`07-wildlife.js`, `18-flight.js`, `18b-ways.js`, `21h-goings.js`, `21l-perches.js`), a trail (`10c-rounds.js`) | `tests/test_no_jumps.py` (with `--all`, minutes of a sloping yard: no step over 20 cm, feet and shadows on the ground), `tests/test_creature_scale.py`, `tests/test_creature_rounds.py`, `tests/test_ways.py`, `tests/test_insect_seats.py`, `tests/test_flight_model.py` |
| a flower cluster's card or its flowers (`15c-woodybloom.js`, `15h-clusters.js`), anything that moves or hides an instanced card | `tests/test_flower_clusters.py` (the pure parts under Node; with `--all`, five real plants in the real viewer through `html/cluster_probe.html`), `tests/test_woody_render.py`, then look from 30 cm |
| a flower's back or its stalks (`15i-backs.js`), the stem paths a body notes for its tips (`down`), one head to a tip | `tests/test_flower_backs.py` (the pure parts under Node; with `--all`, eleven plants in the real viewer through `html/back_probe.html`: feet on what holds them, stalks on the stem), `tests/test_bloom_anchors.py`, then look from the side and from below at 30 cm |
| a plant made by hand (`15j-byhand.js` and the species' chunks `chunks.js` lists after it; the `hand-models` skill is the procedure), or a test that used one of those species for the general layers | `tests/test_hand_models.py` (every stage built whole and light under Node, inside the plant's size) and, with `--all`, `tests/test_hand_models_drawn.py` (each drawn near and far by the real viewer), then photograph it near, at a metre and from 7 m in each of its months |
| how a plant that spreads fills its ground (`15ie-patch.js`, `src/scene3d.py patch_share`), or a model of one | `python tools/hand_models/patches.py` (three seconds: does the table still say what the models hide?), `tests/test_patches.py`, `tests/test_scene3d.py`, `tests/test_hand_models.py`, `tests/test_plant_age.py`; then the example yard's front bed in its first, third and fifth summer, and a wild walk, for a clump by itself |
| how a scene comes to stand (`28g-ahead.js` to `28p-animals.js`, `22kb-partlist.js`, `html/scene3d_thread.js`, `15ic-photograph.js`, `15id-handgeo.js`), a builder that keeps something between two calls, or a sum made quicker | `tests/test_quick_scene.py` (the sums under Node; with `--all`, the live viewer by a real clock: a minute and a half), `tests/test_stands.py` (whose each name is, by reading the code; with `--all`, a dozen months put together beside another), `tests/test_detail.py` (with `--all`, another Detail made beside the one that stands), `tests/test_near.py` (with `--all`, what the eye comes near), `tests/test_waves.py` (with `--all`, a yard that fills in as it is opened, and all that may come in the middle of it), `tests/test_kept_months.py` and `tests/test_late_pictures.py` (with `--all`, months that are kept, and the month that stands before its pictures), `tests/test_new_animals.py` (with `--all`, the animals of a month made while it is on its way), `tests/test_scene3d_settle.py`, `tests/test_viewer_profile.py`; then the same scenes in the last release's viewer, picture by picture |
| the play of the years and the seasons, or how one moment gives way to the next (`scene3d_play_flow.py`, `28ea-play.js`, `28eb-melt.js`, `05b-grow.js`) | `tests/test_scene3d_play.py` (three seconds; with `--all`, a play in the live viewer: half a minute), `tests/test_year_growth.py`, `tests/test_scene3d_overlays.py`, and with `--all` `tests/test_scene3d_round_trip.py`, which plays in the app's own window; then watch one through |
| flora aspect / `mesh_ops.shape_to_aspect` | `tests/test_model_assets.py` (authored aspect + manifest↔geometry half_width) **and** `tests/test_scene3d_render.py` (real viewer in headless Chromium, measures what got built — the only guard that sees geometry × instance transform together) |

## Validation

```bash
python -m unittest tests.test_scene_contract tests.test_scene3d tests.test_old_scan_designs -v
python -m unittest tests.test_map3d_js tests.test_scene3d_assets tests.test_scene_wildlife tests.test_sprite_gallery
python -m unittest tests.test_bridge_contract          # perma* hook contract, both directions
python -m unittest tests.test_scene3d_window           # Qt-gated (skips headless)
```

The suite: see CLAUDE.md, *Running tests* (`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`; read its `RESULT:` line).

The Qt-gated and Chromium-gated cases skip when those are absent: read the
skip count, a skipped render test saw nothing. Then
`python scripts/render_yard.py --still --out <dir>` and read both sheets. For a check
with a display:
`python main.py` → View → 3D Preview, drag the year slider (plants grow),
and drag hour past dusk (night scene).
