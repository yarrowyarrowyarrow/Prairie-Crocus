---
name: map-frontend
description: Use when editing the Leaflet map, html/map JS, overlays, map modes/tools, src/map_widget.py, src/map_js.py, or src/controllers/map_events.py. Covers the classic-script split (the numbered scripts in html/map/; shared globals, load order), which script owns what, the rules for a design file's values reaching the page (escH, map_js._num, GuardedPage), the QWebChannel Python↔JS bridge in both directions, the contract tests that pin it, the wind-shadow worked exemplar for adding an overlay, the line limit, and how to see JS console output / renderer crashes.
---

# Map frontend — Leaflet inside QWebEngineView

## Purpose / when to use

The 2D map is a Leaflet page (`html/map.html` + `html/map/*.js`) embedded in
`src/map_widget.py:MapWidget` (a `QWebEngineView`), **served since V4.40 by the
app's loopback server** (`web_assets.map_url()`, `http://127.0.0.1:<port>/map.html`),
as the 3D viewer is. Until then it was a `file://` page allowed the disk as well
as the web, so script in it could read the person's files (V4.32's proof, F353).
Never load it from a file path again. Use this skill whenever you:

- add/change a map overlay, drawing mode, marker behaviour, or layer toggle;
- add a new Python→JS call or a new JS→Python event;
- touch `src/map_js.py`, `src/map_widget.py`, `src/controllers/map_events.py`,
  or any `html/map/*.js` file;
- debug "the map is blank / frozen / nothing happens and no errors print".

## Architecture in one page

```
Python                                              JavaScript (embedded Chromium)
──────                                              ──────────────────────────────
src/app.py            calls MapWidget methods       html/map.html  (shell: CSS, legend,
  │                                                   <script> tags = LOAD ORDER)
  ▼                                                 html/map/01-core.js … (numbered,
src/map_widget.py     MapWidget.<method>()            CLASSIC scripts, shared globals)
  │  builds JS via                                          ▲
  ▼                                                         │ page().runJavaScript(js)
src/map_js.py         typed string builders  ───────────────┘
                      (json.dumps escaping — the ONLY place JS strings are assembled)

JS gesture (click/drag/draw)
  │  bridge.onPlantMoved(...)          ← `bridge` = QWebChannel proxy of MapBridge
  ▼
src/map_widget.py     MapBridge @pyqtSlot onPlantMoved → emits pyqtSignal plant_moved
  ▼
src/app.py            _connect_signals(): b.plant_moved.connect(self._on_plant_moved)
  ▼
src/controllers/map_events.py   MapEventRouter._on_plant_moved  (mutates project,
                                @undoable checkpoints, marks modified)
```

Both directions are **contract-tested** (see below). The bridge is QWebChannel —
not polling, not custom URL schemes: `MapWidget.__init__` registers `MapBridge`
as object `"bridge"` on a `QWebChannel`; the widget puts Qt's
`qwebchannel.js` into the page before its scripts run
(`web_page.inject_channel_script`: Qt WebEngine refuses an http page a `qrc:`
script tag, silently, and the bridge never comes up) and `initChannel()` (bottom of
`html/map/06-overlays.js`, run on `window.load`) resolves
`bridge = channel.objects.bridge`, calls `initMap()` (defined in
`html/map/01-core.js`), then `bridge.onMapReady()` → the `map_ready` signal.
`initChannel` also has a no-QWebChannel fallback so the page opens in a plain
browser for dev — keep new bootstrap code inside that pattern.

## The V1.64 split — SEQUENTIAL CLASSIC scripts, not ES modules

`html/map.html` was a 4,900-line monolith; V1.64 split its single `<script>`
into numbered files loaded **in order** at the bottom of `html/map.html`, and
more have joined them since, each for one thing (a letter suffix, `05b-`,
marks a piece moved out of or loaded straight after its number).

**`html/map.html`'s script tags are the load order; read them there.** This
skill keeps no copy of the list. Rules that follow from it:

- These are classic scripts sharing one global scope, so **do not** convert
  them to modules or add `type="module"`. They were split for `file://`, where
  ES modules cannot load; served over http since V4.40 they could, but every
  file reads and writes the others' globals, so one module is a rewrite of
  all of them, not a tidy-up. (The 3D viewer is the module app.)
- `var` declarations and top-level statements execute in file order. A
  *function call* can reference a function defined in a later file (resolved at
  call time), but top-level code must only touch state declared in the same or
  an earlier file. State lives in `01-core.js`; behaviour that runs at load
  time lives in `06-overlays.js` (`initChannel`).
- Don't shadow an existing global with `let`/`const` — a duplicate `let` of an
  existing `var` name throws at parse time and kills every later script.
- A new `html/map/<NN-name>.js` file needs a `<script>` tag added to
  `html/map.html` in position. The contract tests glob `html/map/*.js` so they
  pick it up automatically, and so does the line limit (every file under
  `html/` but `vendor/`).

### Which file owns what

| File | Owns |
|------|------|
| `html/map/01-core.js` | All shared state (`map`, `plantMarkers`, `boundaries`, `currentMode`, `bridge`, …), unified selection model + marquee, `initMap`, map click routing, context menu, `deleteSelected` |
| `html/map/02-boundary.js` | Boundary draw/edit (vertex + bbox-scale handles), length/area labels, the right-click menu (labels, **Corner Handles** `showHandles`, **Name…** via `askBoundaryName` → Python's dialog → `setBoundaryNames`; V3.11). **The boundary polygon takes no events** (V3.11): the plants' canvas covers its pane, so the map decides when a click, right-click or drag is on it (`boundaryClicked`, `boundaryContextMenu`, `boundaryPressed`, `boundaryHover`) |
| `html/map/02b-shape-edit.js` | A shape's outline editing (imported buildings, drawn footprints): vertex drag and whole-outline drag. And the menu a right-click on an area opens (`showAreaMenu`, V5.13), where the area went at once: *Name it…* (Python asks, `src/naming_flow.py`), its corners, *Remove* last |
| `html/map/03-plants.js` | `escH()` HTML-escape guard, plant markers (`placePlantMarker`/`loadPlantMarker`), drag-to-reposition + drag-scope cycling, pattern placement (row/grid/circle), `plantLabels` |
| `html/map/04-tools.js` | Canvas renderer, geometry utils, snap-to-grid, canopy preview, growth timeline (`setTimelineYearByPlantId`), season view, measurement, annotations. **A measurement is part of the design (V3.11)**: the page tells Python (`onMeasurementAdded` / `onMeasurementsRemoved`), `loadMeasurement` draws one from the design saying nothing, and it is selectable (`refreshMeasureSelection`, `measureMarqueeHits`) |
| `html/map/04b-move.js` | A drag moves everything selected (V3.85): plants, objects, drawn areas, lines, measurements and notes, told to Python in one call (`onSelectionDragged`), one undo step. A plant's own drag (`03-plants.js`) asks this file for the rest (`selMoveBegin` / `selMoveTo` / `selMoveEnd`); a press on anything else selected is caught here before Leaflet sees it. What marks what is really there (a building, a tree already there, the lot line) stays put. Notes' selection hooks are here too |
| `html/map/04c-group-turn.js` | What was placed together picked together, and a selection turned as a whole (V4.37): `setPlacementGroups` (Python's word after every draw), the badge's *Whole group* and ↺ ↻ (`selectionBadgeExtras`, asked by `01-core.js`), R with two or more picked (`turnSelectionKey`, asked by `05b-yard.js`). Tells Python through `onSelectionDragged` with `turn`. |
| `html/map/04d-years.js` | A year of the planting picked on the map (`selectStage`) and what is picked named to Python with its year (`stageSelection`, through `onSelectionDragged` with `stage_year`) (V4.37). |
| `html/map/05-features.js` | Structures, hedgerows, custom shapes, `setMode` (mode control), satellite alignment (`initMapboxLayer`), layer visibility, project load/`clearAll`, zoom |
| `html/map/05b-yard.js` | The Yard palette's lines (hedges, fences, walls, swales: `handleHedgerowClick`, moved whole out of `05-features.js`, which was at its ceiling), and objects dragged and turned 45° (`bearing_deg` on the feature, `_structureCorners`; `src/tree_edit_flow.py`, whatever the JS header says) |
| `html/map/05c-areas.js` | An area put down whole (V3.75): a rectangle or circle of the size typed follows the cursor as a ghost, R turns a rectangle, and a click puts it down through `finishShape` as a drawn one would be |
| `html/map/05d-mulch.js` | The rings of mulch under plants (V3.76). Draws only: Python decides which plants have one (`src/mulch_rings.py`) and hands over the whole list (`setMulchRings`); a pane under the plants' canvas, taking no clicks |
| `html/map/05e-lines.js` | A line in the selection (V3.78): the marquee, Select All, the selection's look and Delete for fences, walls, hedges and swales, and the map-level click and right-click `02-boundary.js` asks first (`lineAt`, `lineClicked`, `lineContextMenu`). The lines themselves are drawn in `05b-yard.js` |
| `html/map/05f-yardpatterns.js` | Several yard things put down at once (V3.82): a row, grid or circle of objects or areas previewed between two clicks, sent to Python in one call (`bridge.onYardPatternPlaced`; `src/yard_pattern_flow.py`). `yardPatternLayout` is pure and run in node by `tests/test_yard_patterns.py` |
| `html/map/05g-runoff.js` | Where each downspout's water runs (V3.83). Draws only what `src/runoff.py` and `src/runoff_ground.py` hand over (`src/runoff_flow.py`): the path, the pipe's lead, an overflow, an end against a wall, and the circle of an offered rain garden, the one part that takes a click (`bridge.onRainGardenOffered`) |
| `html/map/05h-planted-areas.js` | View → Planted Areas (V4.37): `setPlantedAreasVisible` takes the areas Python marked `planted` off the map; wraps `finishShape` so one drawn while they are off goes off too. And the View row's Outline (V5.13): `setBoundaryVisible` takes off every outline, the yard's and the line round each area; ask `areaLineShows`. |
| `html/map/05i-drawing.js` | The corners of whatever is being drawn (V5.13, F436): pressed and let go within a hand's slip, the elastic line that is moved and never made anew, the length beside the pointer, Backspace and Ctrl+Z for the last corner |
| `html/map/05j-plants-first.js` | A plant that stands in a bed or under a tree has the pointer before the ground does (V5.13, F487). **What lies flat on the ground, and a crown, go in `areasPane`**; what stands, and every line, does not. A plant with ground under it is clicked first and dragged second; with a tool in hand a click is the tool's |
| `html/map/05k-hollows.js` | A swale at its true width and a rain garden, with a surveyor's ticks pointing down into them (V5.21, F529): `dressSwale` and `dressDug`, called by `finishHedgerow` and `finishShape`. What they draw is on `group._hollow` and follows the outline's `setLatLngs`; `src/hollow.py` draws the same on paper |
| `html/map/05l-clicked.js` | The one thing a plain click was on last, and *Delete* (V5.48, F589): `clickedOn(item, pick)` is called by every click that lands on something (a new kind of thing calls it too), `idleClick` is the map's own click with no tool in the hand, `clickedToGo` what the key takes when nothing is picked. What marks what is really there stays (`clickStays`, and `src/clicked_thing.py` for a drawn area) |
| `html/map/06-overlays.js` | Sun path, sectors, contours/terrain, shade/slope/water/site-photo image overlays, wind + wind shadow + snow catch, site pin, **QWebChannel bootstrap** |
| `html/map/06b-contours.js` | Where the contour heights are written (V3.78): which line is an index line and where its labels go, laid out again after every pan and zoom (`setContourLabels`, `layoutContourLabels`). The pure parts (`contourStep`, `isIndexContour`, `contourLabelSpots`) are run in node by `tests/test_contour_labels.py` |
| `html/map/06c-one-picture.js` | One coloured picture of the ground at a time (V5.13): slope, shade, planting zones or wind. A layer of one of them is put on and taken off with `groundOn(name, layer)` / `groundOff(name, layer)`, never `addTo(map)`; `showGroundPicture(name)` says which is in front, asked by `src/ground_picture.py`. Run under Node by `tests/test_ground_picture.py` |
| `html/map/07-network.js` | The relationship-web overlay (F5): draws what `src/relationship_graph.py` computed |
| `html/map/08-footprint.js` | The footprint under the cursor while placing (F191, V2.99): the plant, a Qty cluster, a pattern's first plant, a community's members (shape from `src/placement_footprint.py`). Built once per arming, moved per mousemove, in a pane that takes no pointer events |
| `html/map/09-keyboard.js` | The map without a mouse (F195, V3.02): Enter on the focused map calls `onMapClick` at the centre with whatever tool is chosen, Shift+Enter calls `finishDrawing` (so does Enter alone when the mouse put the corners down, V5.13), a centre mark and the footprint follow the keyboard, the map's own focus ring (the browser's sat outside a container that fills the page; only after a Tab, V5.13: `.sp-keyboard`), and `L.Marker.mergeOptions({keyboard: false})`, so a label marker is not a Tab stop unless it passes `keyboard: true` because activating it does something. **A new click tool belongs in `_KEYBOARD_TOOLS`** or Enter will not act for it |
| `html/map/10-plant-key.js` | How a plant is drawn (F195, V3.03): `TYPE_COLORS` (mirrors `src/member_colors.py`, the one table; a test fails if they differ), `plantColour(pd)` (your colour, else the type's) and `plantMarkerStyle(colour)` (an outline 60% darker, 2 px), which every place that draws or restores a marker calls; the legend's plant section, built from the table; and `roundCircles`, which makes every `L.Circle` as wide as it is tall, because Leaflet 1.9's `acos` drew sub-metre circles up to 44% out of round. No other script reads `TYPE_COLORS` (tested) |
| `html/map/11-map-furniture.js` | The north arrow and the scale bar (F205, V3.06): `setNorthArrow(on)` (a Leaflet control under the zoom buttons; the map never rotates, so it never turns) and `setScaleBar(on, unit)` (a `<button>` at the bottom centre, outside the map's container so a click never places anything; a click switches km and m and tells Python through `bridge.onScaleUnitChanged`). `scaleBarFor(metresPerPixel, maxPx, unit)` is pure and run in node by `tests/test_map_furniture.py`. The switches and their memory are `src/map_furniture_flow.py` |
| `html/map/11b-turn.js` | Turning a placed community (V3.59): a right-click on any of its plants offers 45° either way about its own centre (`turnMenuItems`, `turnPlantGroup`), sent to Python as the group-move a drag sends, so one undo step. Turning before placing is Python's (`src/community_turn.py`) |
| `html/map/11c-label-room.js` | The map's labels given room by rule (F349, V4.30; [plan](../../../docs/plans/V4.30-the-maps-labels-given-room.md)): pure `labelRoom(items, opts)` (pixels in, *name*, *icon* or *none* out; node runs it in `tests/test_label_room.py`), and `layoutLabels()`, which reads the outline's, areas', lines' and objects' labels off `boundaries`, `shapeLayers`, `hedgerowLayers` and `structureMarkers`, measures each once, and hides with `display: none` (so the species numbers ignore hidden ones). Run on `zoomend` and once a frame after a marker comes or goes (a 100 ms timer where no frame is drawn); `initLabelRoom` before `initLegend`. Every label it handles gets `.pd-room` (map.html: sized to its words, centred on its point); an object too small for its name gets `.label-icon-only`. The pin's place is taken first and an area's name steps aside from it (`labelAside`, V5.13); while the scan's review is open the things' names wait. Reads only what the builders keep, since `05-features.js` is held at its size; the test pins those names |
| `html/map/12-legend.js` | The legend (F217, V3.11): names only what is on the map and shown, rebuilt on Leaflet's `layeradd`/`layerremove` (debounced, only while open; its own number markers and every tooltip are ignored, or it would chase itself). Pure `legendModel(snap, detail)` + `legendHtml(sections, targets)` run in node by `tests/test_legend.py`; `legendSnapshot()` reads the map. Plants by Type or Species (numbered by `speciesNumbers`, which mirrors `planting_map._numbering`, a test keeps them equal; a species line is a `data-find` button), boundaries Simple or Named. `toggleLegend`/`setLegendVisible` live here; `setLegendDetail` comes from `src/legend_flow.py`. Every colour from a design file passes `_colour` before it reaches a style attribute |
| `html/map/13-species-numbers.js` | The species numbers on the map and finding a species (F218, V3.11). `numberGroups(points, opts)` is pure (screen pixels in, tags out; node runs it in `tests/test_legend.py`): a plant 9 px or more in radius holds its own number, smaller plants of one species within 40 px share one on the member nearest their middle, a plant's own number is placed first, no number covers another (it tries the eight places one tag around its plant, else waits and the legend counts it), and the map's own labels (`_labelBoxes`, the marker and tooltip panes) are avoided when there is room and covered when not. Regrouped on zoom (`_refitSpeciesNumbers`, also called by the timeline), on every legend rebuild, and 150 ms after a plant stops moving. `_ringSpecies(id)` rings a species' plants in `speciesFindPane` (z 590, no pointer events); `_hoverFind`/`_pinSpecies` are the legend line's hover, focus and click. `_endSpeciesView` clears numbers, rings and the kept species when the legend closes or leaves Species |
| `html/map/14-scan-review.js` | The scan's review on the map (F307, V3.96): `scanReviewShow(spots)` numbers every find (a 26 px tag whose click is `bridge.onMapClick` at the find's middle, so no new bridge slot), `scanReviewRing(spot, how)` rings the chosen (solid) or hovered (dashed) find in its own pane, never taking clicks, `scanReviewHide(spot, hidden)` takes an unticked find's own layer off the map (found by `shapeLayers[shape_id]`, or a tree's `_pdStruct` kind and place) and `scanReviewClear()` puts back only what it took off. Built in `src/scan_review_map.py`, not `map_js.py`, and called through the widget's `run_js`: `map_widget.py` is held at its size. Run under Node in `tests/test_scan_review.py` |
| `html/map/15-bed-preview.js` | New beds shown before a plan keeps any (F567, V5.29): `bedPreviewShow(beds, look, fade)` draws each dashed with its number, in two panes over everything drawn (one left out is an outline; `fade` dims what the design holds, for a plan being replaced; `look` brings the map to them only when one is out of sight), and `bedPreviewClear()` leaves the map as it was. A press anywhere in a bed sends the bed's own spot through `bridge.onMapClick`, so no new slot; **with a tool in hand the press is the tool's, and the numbers let the pointer through** (Leaflet gives a marker's click the marker's place, and a corner landed at the number's middle). Built in `src/bed_preview.py`. Run under Node and, over the real Leaflet, in `html/bed_preview_probe.html`, by `tests/test_bed_preview.py` |

## Rules from CLAUDE.md, and how to meet them here

- **A widget over the map is the map's sibling, never a child of the web
  view.** `QWebEngineView`'s accessible interface reports only the page, so a
  child widget is invisible to a screen reader. `src/plan_bar.py` and
  `src/placement_bar.py` are the examples: built on the map's parent and
  positioned over it.
- **A new map layer that takes clicks must stop them**, or the click reaches
  the map and reads as the boundary's or as a placement. The idiom is
  `L.DomEvent.stop(e)` first in the layer's handler (`html/map/02b-shape-edit.js`).
  A layer that only draws goes in a pane with `pointerEvents = 'none'`
  (`html/map/05d-mulch.js`). The boundary polygon and the lines take no events
  themselves: the map works the hit out from the geometry
  (`boundaryClicked`, `lineAt`).
- **A value from a design file is somebody else's JSON (V4.32).** A value from
  a design file that reaches markup goes through `escH`
  (`html/map/03-plants.js`); a number that reaches script goes through
  `map_js._num` (a string through `_jsstr`, an object through `_jsobj`); a new
  `QWebEngineView` gets a `GuardedPage` (`src/web_page.py`).
  `tests/test_hostile_design.py` and `tests/test_web_page.py` hold these.
- **The page has a Content-Security-Policy (V4.44, F388)**, sent by
  `web_assets.policy_for`. Three things it refuses, so never write them: an
  inline handler (`onclick="…"` in `map.html` or in markup a script builds;
  add a listener, as `initLegend` in `12-legend.js` does for the legend's
  button and ✕), a string evaluated (`eval`, `new Function`, a string to
  `setTimeout`), and any outside host not in `_POLICY_HOSTS` (today Esri, the
  OpenStreetMap tiles and Mapbox). **A new tile host goes in that table and in
  `src/services.py`, or its tiles are refused and the map is blank**: the debug
  log then says `csp: /map.html refused img-src https://<host>`.
  `tests/test_page_policy.py` holds all three, and every `headless_dom` probe
  that frames the map fails on a refusal.
- **A JavaScript copy of a Python function is held to it by a test** that runs
  the JS under Node: `run_node` and `skip_without_node` in `tests/_support.py`.
  Keep the pure part of a new script free of `map` and `document` so Node can
  run it (`labelRoom`, `scaleBarFor`, `yardPatternLayout` are the pattern).
- **A test that needs the real page** uses `headless_dom(page)` from
  `tests/_support.py` (Chromium over a page in `html/`). The page waits for
  every function the test calls and writes an error after a timeout, which the
  test fails on; never one function plus a sleep.

## Bridge: Python → JS

1. **Never** assemble JS in an f-string at a call site. Add a builder function
   to `src/map_js.py` returning the JS string; strings/dicts go through
   `json.dumps` (`_jsstr`/`_jslit`) or `_jsobj` (double-encoded
   `JSON.parse("...")` — robust to quotes in plant names).
2. Add a thin wrapper method on `MapWidget` (`src/map_widget.py`) that calls
   `self.run_js(map_js.your_builder(...))`. Keep the "new typed methods"
   section of `MapWidget` alphabetical (the file asks for it — audit greps rely
   on it).
3. Define the JS function in the owning `html/map/*.js` file.
4. Add builder unit tests in `tests/test_map_js.py` AND add the JS function
   name to `TestJsEntryPointsExist.JS_NAMES` there — that test walks
   `html/map.html` + every `html/map/*.js` and fails if a name the builders
   emit has no JS definition (rename tripwire).

Gotchas encoded in existing builders — copy them, don't reinvent:

- Python `True` must land as JS `true` (`_jsbool`); a raw `True` in the page is
  a `ReferenceError` that silently kills the statement.
- `loadBoundary` takes a JSON **string** (single-encoded) plus a `fit` flag;
  most other payload entry points take an object via `_jsobj`.
- A few builders are inline IIFEs over globals (`undo_place_plant`,
  `restore_contour`) — acceptable, but they're pinned by tests too.
- `map_js.invalidate_size()` and `MapWidget.invalidate_size`/`resizeEvent`
  are **load-bearing**: the `console.log(...clientWidth...)` reads force
  Chromium layout reflows and the `_dbg()` file writes yield to the OS
  scheduler. Removing them reintroduces the Windows maximise-with-contours
  freeze. `tests/test_map_js.py:TestInvalidateSize` pins this. Do not "clean up".

## Bridge: JS → Python

1. In JS, call `bridge.onYourEvent(args…)` — always guard with
   `if (bridge && bridge.onYourEvent)` when the call can fire before
   `initChannel` completes.
2. Add a `@pyqtSlot(...)` method `onYourEvent` on `MapBridge`
   (`src/map_widget.py`) that re-emits a `pyqtSignal`. QWebChannel slot args
   are positional scalars (float/int/str/bool); anything structured crosses as
   a **JSON string** the slot parses (see `onBoundaryComplete`,
   `onPlantsRemovedBatch`) — lists/dicts do not marshal reliably otherwise.
3. Connect the signal in `src/app.py:_connect_signals` — either straight to a
   `MapEventRouter` handler (`self._map_events._on_…`) or to a one-line
   MainWindow shim that delegates (both patterns exist; new handlers go **in
   the controller**, never as fat MainWindow methods — the method ceiling and
   the line limit in `tests/test_architecture_guard.py` enforce this).
4. Write the handler in `src/controllers/map_events.py:MapEventRouter`.
   Decorate any handler that mutates `project["features"]` with
   `@undoable("label")` (`src/controllers/undo_support.py`) so it becomes one
   undo step for free.
5. `tests/test_bridge_contract.py:TestJsToPythonBridge` scrapes every
   `bridge.<name>(` call across `html/map.html` + `html/map/*.js` and fails if
   it doesn't resolve to a `MapBridge` method — a renamed slot otherwise fails
   *silently* inside the page at runtime. Run it after any bridge change.

**Placed-plant state has ONE write path**: handlers touching plant features go
through `src/project_store.py` (`store_for(...)`) — `tests/test_project_store.py`
greps `src/` and fails the build on new direct `_placed_plants` mutation.

## Worked exemplar: the V1.68 wind-shadow overlay

The dynamic wind shadow is the reference implementation for "live JS ghost +
authoritative Python geometry". Read these five pieces together before adding
any interactive overlay:

1. **JS layer** — `html/map/06-overlays.js`, "Dynamic wind shadow (V1.68)"
   section: two layers (`windGhostLayer` per-plant wedges redrawn every dial
   tick in pure JS; `windShadowLayer` the merged result Python pushes on
   commit), state (`_windCasters`, `_windAngle`, `_windShadowOn`), and entry
   points `setWindCasters` / `setWindAngleLive` / `drawMergedWindShelter` /
   `setWindShadowVisible` / `clearWindShadow`. The JS wedge math deliberately
   mirrors `src/wind_shadow.py` so ghost ≈ merged.
2. **Builders** — `src/map_js.py` (`set_wind_casters`, `set_wind_angle_live`,
   `draw_merged_wind_shelter`, …) + thin `MapWidget` methods.
3. **Qt-free geometry** — `src/wind_shadow.py` (`merged_shelter`,
   `casters_from_project`) computes the authoritative shapely-merged bands.
4. **Flow module** — `src/wind_shadow_flow.py`: free functions taking `main`
   (`enable`, `on_angle_live`, `on_angle_commit`, `recompute`, and `request`,
   which `src/follow_design.py` calls after any edit). It exists *because*
   `MainWindow` and `MapEventRouter` had no room: `install(main)` holds its
   wiring (V5.13), called once from `src/app.py`. Copy this pattern when the
   controller has no headroom. **What an overlay remembers of a design is put
   away by `src/opened_design.py:put_away`** (V5.13), or it lies on the next
   one's map.
5. **Tests** — `tests/test_wind_shadow.py` (geometry),
   `tests/test_map_js.py:TestWindShadowBuilders` (builders).

Key judgment split: **interaction-rate updates stay in JS** (no Python
round-trip per drag frame — push data once via `setWindCasters`, re-orient in
JS); **authoritative geometry is Python-computed on commit** (dial release,
plant placed/moved). Follow the same split for anything drag- or slider-driven.

**Whatever moves with the pointer is moved, never made anew, and takes no
clicks** (V5.13, F436; `html/map/05i-drawing.js`). If what a press landed on is
taken off the map before the release, Chromium sends no click at all: the
drawing tools lost about half the corners of a hand that slips one pixel, for a
hundred releases, and a mouse driven by a script never slips.

## Adding a simple image/vector overlay (non-interactive)

Mirror the shade overlay: builder `draw_shade_overlay` + `set_…_opacity` +
`clear_…` in `src/map_js.py`; JS `drawShadeOverlay` in `html/map/06-overlays.js`
holds one `L.imageOverlay`/`L.layerGroup` global, replaces on redraw; a View
toggle wired in `src/app.py`. Vector overlays take `[[lat, lng], …]` ring lists
(see `drawShadowPolygons`); rasters take `{image: dataURL, bbox, opacity}`.
Give each overlay its **own** layer global so overlays compose instead of
replacing each other.

## The line limit — extract, don't grow

Since V3.93 `tests/test_architecture_guard.py:TestStructuralCeilings` holds
every file of the app's own to 1,000 lines (`LINE_LIMIT`). The few already
over it are held at their V3.93 size in `OVER_THE_LIMIT`, and those numbers
only come down (read the table there, not a copy): on the map's side
`src/app.py`, `src/controllers/map_events.py`, `src/map_widget.py`,
`06-overlays.js` and `05-features.js` are in it. So **new code cannot
go into those files without the same number of lines coming out.**
`MainWindow` is also capped at 140 methods. When your change would trip one:

- Python: put behaviour in a new/existing flow module (the
  `src/wind_shadow_flow.py` pattern) or controller, wired from `app.py`.
- JS: extract a new numbered file (add its `<script>` tag) for a piece that
  is one thing: an overlay, a tool. Never raise a number in
  `OVER_THE_LIMIT`, and never split a file at an arbitrary line to get under
  the limit. The map draws what Python decides: geometry and ecology belong in
  `src/`.

## Debugging the embedded page

- **JS console output**: `_LoggingPage` (a `GuardedPage`) in `src/map_widget.py` forwards every
  `console.*` and uncaught error. JS **errors** go to stderr; info/warn go
  file-only to `~/site-and-pattern-debug.log` (via `_dbg`). If "nothing
  happens", tail that log — a JS exception aborts the rest of the statement
  batch silently otherwise.
- **Renderer crashes**: `MapWidget._on_render_terminated` prints
  `*** RENDER PROCESS TERMINATED ***` to stderr when Chromium's render process
  dies (blank map, dead controls, no JS errors). Grep for it.
- **Blank/half-painted map after resize**: call `MapWidget.invalidate_size()`;
  see the load-bearing block comment above it before touching anything there.
- **Bridge silence**: a JS call to a misnamed `bridge.onFoo` fails without a
  trace — `python -m unittest tests.test_bridge_contract` catches it statically.
- Leaflet 1.9.4 and Leaflet.draw 1.0.4 are **vendored** under
  `html/vendor/leaflet*/` (V2.83) and loaded by relative path; before that they
  came from a CDN and, offline, the page never got an `L` at all. Only the
  **tiles** come from the network (pictures, which a page may show from any
  host; the satellite probe's one `fetch` is cross-origin, and Esri answers it
  with CORS), so offline the map boots and draws on a grey background. Never
  add a CDN `<script>` or image URL back: `tests/test_map_vendor.py` fails on
  one anywhere in `map.html` or `html/map/*.js`, comments included.

## Pitfalls & gotchas (real ones)

- **XSS guard**: every user/file-sourced string concatenated into Leaflet
  `html:`/`bindTooltip`/`setContent` must pass through `escH()`
  (`html/map/03-plants.js`). Project files are untrusted input.
- `clearAll()` (JS) does **not** clear annotations — the whole-project
  re-render calls `clearAnnotations()` explicitly. Match that if you add a new
  persistent marker family.
- Marker-matching IIFEs compare coordinates with `1e-7` tolerance
  (`undo_place_plant`, `revert_plant_position`) — don't round lat/lng before
  sending or undo stops finding markers.
- `set_structures_visible` has **no** JS function; the builder inlines loops
  over three globals. Check `src/map_js.py` before assuming a JS name exists.
- The map stores only `(lat, lng)`; all metre math belongs in Python via
  `src/projection.py` (see the `geo-projection` skill). JS-side metric math
  that must exist (wind ghost, measurement) uses the same
  `111320 · cos(lat)` model — keep constants in sync with the Python twin.
- Mode changes go through `setMode` in `html/map/05-features.js`; payload-
  carrying modes use `map_js.set_mode_with_payload`. New modes must handle
  `cancelDraw()` and reset `currentMode`.

## Validation

Run from the repo root (stdlib unittest only — no pytest in this repo):

```bash
python -m unittest tests.test_map_js tests.test_bridge_contract -v   # bridge contract, both directions
python -m unittest tests.test_architecture_guard                     # line/method ceilings
python -m unittest tests.test_map_features                           # JS-mirror geometry
python -m unittest tests.test_wind_shadow                            # if you touched the wind-shadow exemplar
```

The suite: see CLAUDE.md, *Running tests*
(`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`;
read its `RESULT:` line).

All of the above run headlessly (Qt-dependent tests skip, and a skipped test
proves nothing). After any JS
edit also do a real smoke test if a display is available: `python main.py`,
draw a boundary, place a plant, toggle the overlay you touched, and tail
`~/site-and-pattern-debug.log` for `[js:ERROR]` lines.
