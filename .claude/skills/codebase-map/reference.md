# Codebase Map — full module inventory

One line per module, taken from each module's own docstring (regenerate by
re-reading the docstrings — this file goes stale silently as modules are
added; trust the source over this list).


## App shell & controllers

| Module | One line |
|---|---|
| `main.py` | Prairie Crocus entry point |
| `src/app.py` | Main application window for Prairie Crocus |
| `src/toolbar.py` | The Draw row (Outline, Shape, Measure, Note, Select, Undo/Redo/Cancel) and the View row's layer toggles |
| `src/ui_style.py` | shared Qt stylesheet snippets so panels look consistent |
| `src/collapsible_panel.py` | Reusable header-with-chevron panel widget |
| `src/fill_tab_widget.py` | a QTabWidget whose tabs stretch to fill the full strip |
| `src/filter_widgets.py` | Shared search/filter widgets for the side-panel browsers |
| `src/branding.py` | the app's display identity (V1.69 rebrand) |
| `src/settings.py` | Persistent configuration storage |
| `src/preferences_dialog.py` | View › Map Settings: the scroll-wheel zoom step and an optional Mapbox token |
| `src/user_paths.py` | the single source of truth for the per-user data directory (incl. the PermaDesign→Site & Pattern rename migration) |
| `src/resources.py` | locate bundled, read-only data files in both source checkouts and frozen builds |
| `src/app_version.py` | what version the running build identifies as |
| `src/controllers/__init__.py` | src/controllers/ — Per-concern controllers extracted from MainWindow |
| `src/controllers/map_events.py` | MapBridge → MainWindow event router |
| `src/controllers/persistence.py` | Save / autosave / undo-stack controller |
| `src/controllers/mode.py` | Drawing-mode controller |
| `src/controllers/generation.py` | one-click "Generate Design" controller |
| `src/controllers/area_fill_controller.py` | place a polygon fill (N3′) |
| `src/controllers/update_flow.py` | Help menu + Check-for-Updates controller |
| `src/controllers/undo_support.py` | the @undoable decorator (V1.81) |

## Project state & errors

| Module | One line |
|---|---|
| `src/project.py` | Save/load Prairie Crocus projects as GeoJSON (Step 4 implementation) |
| `src/project_store.py` | single write path for placed-plant state (V1.62) |
| `src/errors.py` | Typed exception hierarchy for the PermaDesign scripting API |

## DB layer

| Module | One line |
|---|---|
| `src/db/plants.py` | SQLite database access layer for the plant catalogue |
| `src/db/migration_floor.py` | A database too old to migrate is rebuilt (V3.94) |
| `src/db/seed_data.py` | Plant catalogue seeding for Prairie Crocus |
| `src/db/seed_birds.py` | Seeds the birds' bodies and their seasons in Alberta from `data/bird_*_master.json` (V4.06) |
| `src/db/polycultures.py` | (no module docstring) |
| `src/db/fauna.py` | Query API for the fauna registry and plant ↔ fauna junction |
| `src/db/nurseries.py` | Query API for the native-plant nursery directory (schema v44+) |
| `src/db/calendar_data.py` | Edmonton Zone 3b planting calendar seed data |
| `src/db/shade_zones.py` | Storage helper for the derived shade-tag cache (V1.53) |
| `src/db/structures.py` | Structure definitions for placeable landscape elements |

## Map frontend

| Module | One line |
|---|---|
| `src/map_widget.py` | QtWebEngine wrapper around the Leaflet map |
| `src/map_js.py` | Typed builders for every JS entry point in html/map.html |
| `src/member_colors.py` | The one plant colour table, by type, for the map, the plant list, the builder and the 3D contract (V3.03) |

## Side panels & Qt widgets

| Module | One line |
|---|---|
| `src/plant_panel.py` | Plants → Browse: the shared picker, Place, and the mix (V3.00) |
| `src/plant_list_view.py` | The plant list every picker shows: model + row delegate (photograph, name, kind, Latin name), a tooltip for each part |
| `src/list_photos.py` | What the plant list, the community list and a community's page draw alike: a photograph framed in its kind's colour, and a name folded onto two lines (V5.10) |
| `src/community_rows.py` | The community list: a name over a photograph of every plant in it (V5.10) |
| `src/plant_picker.py` | Search, filters, order and list as one widget: Browse, the Directory, the builder |
| `src/plant_filters.py` | Qt-free: the one filter vocabulary, criteria → search kwargs, the orders, what a filter reads and what emptied a result |
| `src/filter_status.py` | The picker's chips (one per filter that is on, each removable) and its empty state (V3.01) |
| `src/species_page.py` | One species as a page of labels (the Directory's, moved out in V3.00) |
| `src/species_flyout.py` | The page beside the side panel, over the map's right edge |
| `src/focus_ring.py` | One focus ring that follows the keyboard in every window, drawn over the control (V3.02) |
| `src/keyboard_help.py` | Every key the app answers to: the map's letters, F6 between map and panel, Help → Keyboard Shortcuts (V3.02) |
| `src/accessible_names.py` | Names the scroll areas and tab widgets no panel builds, after their tab (V3.02) |
| `src/target_size.py` | Every control at least 24 px, by one app-wide filter that only ever raises a minimum (V3.03) |
| `src/indicator_style.py` | A checkbox's box and a radio button's ring drawn where they can be seen, the platform style otherwise (V3.03) |
| `src/on_this_design_panel.py` | What is on the design: Species + Communities (Design › Planted); its Stats page, the Report card, was retired in V3.55 |
| `src/planted_rows.py` | A row of Planted drawn: photograph, name, count, who it feeds and its twelve months under one header; the orders the list can take (V5.03) |
| `src/design_cards.py` | The Design tab's page, card, fold, link, ⓘ and status: what its six pages are put together from (V5.03) |
| `src/pictures.py` | Small drawn things that say themselves: a meter, bars from low to high, shares with a key, columns, a dial, steps (V5.03) |
| `src/picture_style.py` | Qt-free: the colours and sizes those pictures share, measured by `tests/test_pictures.py` (V5.03) |
| `src/photo_tiles.py` | Photographs with their names in a grid that wraps, fetched off the main thread, credited in a fold (V5.03) |
| `src/glyphs.py` | Signs drawn from a few shapes: a flower by its form, an animal by its group, a sign of care, a drop (V5.03) |
| `src/month_chart.py` | The year as a chart, a column a month in its flowers' colours, a month to press; `src/season_picture.py` says what is drawn, Qt-free (V5.03) |
| `src/year_cards.py` | Through the year's cards: the chart, the month opened in photographs, caterpillars, animals of a few plants (V5.03) |
| `src/habitat_page.py` | Design › Habitat's page; its words `src/habitat_words.py` (Qt-free), the web and pull-a-plant `src/habitat_lenses.py` (V5.03) |
| `src/year_by_year.py` | Over time's yard growing up at the slider's year, its five stages and their jobs (V5.03) |
| `src/growth_picture.py` | Qt-free: the yard from the side in any year, at the 3D's sizes; `src/growth_view.py` draws it (V5.03) |
| `src/hours_card.py` | Over time's *Hours of work*: the care calendar's four bands against a person's own hours (V5.03) |
| `src/water_page.py` | Design › Water's page; its words and tables `src/water_words.py` (Qt-free) (V5.03) |
| `src/yard_sketch.py` | Qt-free: the lot from above in a few flat shapes, for cover and for a hose's reach; `src/yard_sketch_view.py` draws it (V5.03) |
| `src/result_tables.py` | Qt-free: the small tables behind *The numbers* on Hours and Water (V5.03) |
| `src/placement_controls.py` | Shared placement-controls widget used by the Plants tab and the Plant |
| `src/polyculture_panel.py` | (no module docstring) |
| `src/yard_palette.py` | Placement › Yard (V3.72): every kind of thing in a yard that is not a plant, one list under six headings, each with its options and its verb (draw an area or a line, place an object); replaced Placement › Structures and Draw › Shape. The kinds are `src/yard_kinds.py`; older designs are converted on open by `src/yard_upgrade.py` |
| `src/side_panel_layout.py` | The side panel's five tabs, Site · Placement · Design · Share · Learn (F94, V3.07–V3.08): moves built pages between tab widgets; address pages by widget, never index; a page put in a layout must be shown again |
| `src/what_it_feeds.py` | Food's Qt-free arithmetic over the edges layer, and Planted's "feeds N · flowers … · fruit …" line (V3.08); `out_in`, the one rule for who is out in a month (V4.06, F332) |
| `src/share_panel.py` | Share: Present and Export (every export, Growth Snapshots, the 3D outputs, Where to buy) (V3.08) |
| `src/follow_design.py` | The 3D preview and Growth Snapshots rebuild when the design changes; no Refresh (F89, V3.08) |
| `src/map_settings_flow.py` | View › Map Settings: the zoom step, saved and sent on every map load (V3.07) |
| `src/site_panel.py` | Side-panel tab for the property pin and auto-filled site data |
| `src/analysis_panel.py` | The Design tab's widget (its strip: Overview, Through the year, Planted, Habitat, Over time, Water) and the Site tab's Sun & Shade and Wind pages, which it builds and runs |
| `src/planning_panel.py` | Fills the pages Planning had: Over time's year by year and hours, Design › Water, the journal on Site › Notes; hidden itself since V3.08, and the first three are modules of their own since V5.03 |
| `src/wind_rose_widget.py` | a small QPainter wind-rose (V1.67) |
| `src/food_page.py` + `src/through_the_year.py` | Design › Through the year: the year month by month, who is eating here, caterpillars to birds, animals that depend on a few plants, any animal looked up (F270, V3.55) |
| `src/learn_panel.py` | the Learn side tab: Field Study / Lessons (V2.25); Present (Share › Present from V3.08) retired V3.79 with its widget, the script `src/docent.py` kept for the 3D stills and the API |
| `src/field_study_widget.py` | the Field Study quiz runner UI (F48) |
| `src/lesson_track_widget.py` | the guided lesson-track stepper UI (F53) |

## Generation & placement scoring

| Module | One line |
|---|---|
| `src/design_api.py` | Programmatic interface for generating landscape designs |
| `src/llm_design.py` | Plan My Yard's planner, `generate_design_offline` (the GUI's, the CLI's and MCP's; the AI `generate_design` was retired in V3.92) |
| `src/design_critic.py` | evaluate-and-repair intelligence for Generate Design |
| `src/placement_score.py` | Ecological cell-scoring for design generation (V1.51) |
| `src/layout.py` | Plant-group layout patterns for the design generator (V1.50) |
| `src/exclusion.py` | Keep-out zones for the design generator (V1.50) |
| `src/under_trees.py` | What a plan plants under a tree already in the yard, and where (V5.13) |
| `src/plan_budget.py` | What a plan's budget buys: the cover, the kinds, each ground's share (V5.13) |
| `src/area_fill.py` | fill a drawn polygon with plants (N3′) |
| `src/zoning.py` | Derive wet / dry / shaded micro-zones for a property (V1.48) |
| `src/design_goals.py` | Registry mapping user-facing "design goals" to the |
| `src/planting_spacing.py` | layer/type-aware, spread-aware planting spacing (F22 / F35) |
| `src/sourcing.py` | cost / sourcing helpers for generated designs (V1.45) |
| `src/polyculture.py` | interplanting helpers |
| `src/pattern_language.py` | communities as Christopher Alexander patterns (F4) |
| `src/succession.py` | ecological-succession helpers for the growth timeline (N5) |
| `src/lawn_zones.py` | lawn-to-habitat conversion zones (N2) |
| `src/conversion_plan.py` | the year-by-year lawn → habitat conversion schedule (F17) |
| `src/generate_design_dialog.py` | the "Generate Design" dialog |
| `src/generate_worker.py` | background worker for one-click design generation |
| `src/design_review_flow.py` | On This Design ↔ map/tab cross-link glue (V2.13) |

## Ecology & analysis cores

| Module | One line |
|---|---|
| `src/habitat_score.py` | Qt-free Habitat Value Score computation |
| `src/ecological_role.py` | "why it matters" ecological-role badges for a plant (F1) |
| `src/plant_impact.py` | "pull-a-plant" impact simulator (F46) |
| `src/chickadee_scenario.py` | "feed a chickadee brood" provisioning scenario (F47) |
| `src/phenology.py` | the "what's happening now" phenology dashboard (F51) |
| `src/forage_calendar.py` | whole-design bloom succession + pollinator forage-gap |
| `src/lesson_track.py` | the guided lesson track (F53) |
| `src/field_study.py` | the Field Study quiz layer (F48) |
| `src/docent.py` | the docent / presentation-mode script (F52) |
| `src/bee_habitat.py` | "Design for a bee": turn the native-bee data spine into |
| `src/lep_habitat.py` | "Fly as a butterfly": turn the Alberta Lepidoptera data spine |
| `src/creature_community.py` | "Design a community for a creature": assemble a plant |
| `src/reference_ecosystem.py` | the walkable reference-ecosystem library (F50) |
| `src/reference_ecosystem_window.py` | the walkable reference-ecosystem window (F50) |
| `src/snapshot_timeline.py` | the Year 1 / 5 / 15 / 30 growth snapshots (F2) |
| `src/snapshot_window.py` | the "Growth Snapshots" window (F2) |
| `src/planting_plan.py` | the design → buy-it-and-plant-it handoff (F40) |
| `src/field_notes.py` | site-walk field notes (F6) |
| `src/data_quality.py` | Schema validation for the shipped plant JSON files |
| `src/plant_conditions.py` | helpers for multi-value plant condition fields (V1.84) |

## Terrain / sun / water / wind / snow / soil / climate

| Module | One line |
|---|---|
| `src/terrain.py` | Auto-generate slope contour lines and slope-ramp overlays |
| `src/yard_slope.py` | Qt-free: which way a yard falls, front and back and beside the house, and the words and colours for how steep (F458, V5.13) |
| `src/slope_page.py` | Site › Slope: the page, what it says of the yard, its key, and what a reopened design and an undo bring back (V5.13) |
| `src/ground_picture.py` | which one coloured picture of the ground is on the map: slope, shade, planting zones or wind (F460, V5.13) |
| `src/hrdem.py` | NRCan HRDEM (High Resolution Digital Elevation Model) elevation |
| `src/terrain_shade.py` | DEM horizon ray-march for terrain self-shadowing (V1.55) |
| `src/terrain_store.py` | SQLite-backed store for offline terrain data |
| `src/terrain_downloader.py` | the worker that bulk-downloads the City's contour lines, a thousand at a time |
| `src/solar.py` | Solar position calculations for sun path overlay |
| `src/shade.py` | Cast-shade estimation for the design grid (V1.48; polygon V1.53) |
| `src/shadow_geometry.py` | Footprint-polygon shadow casting (V1.53) |
| `src/shade_words.py` | What the status line says about the map's shade: drawn (and how low the sun is), or why nothing was (V3.97) |
| `src/hydrology.py` | Where the water actually goes: D8 flow routing + accumulation |
| `src/water_flow.py` | map-side glue for the water flow & accumulation overlay (V2.13) |
| `src/precip_split.py` | separate precipitation by *when its water is available* |
| `src/wind.py` | seasonal wind rose + live current wind from Open-Meteo (V1.67) |
| `src/wind_flow.py` | the site's wind: the pin's rose to the Wind page (V3.07), Refresh's fetch, the cached rose on open (V1.67) |
| `src/wind_shadow.py` | porosity-aware shelterbelt (wind shadow) geometry (V1.68) |
| `src/yard_wind.py` | Qt-free: how much of the strong wind reaches the front and the back, in words, and where a hedge would help (F504, V5.13) |
| `src/compass_dial.py` | a dial with north at the top, for the Wind page (F504, V5.13) |
| `src/wind_shadow_flow.py` | orchestration for the live wind-shadow overlay (V1.68) |
| `src/snow.py` | winter snow cover & survival metrics (the *insulation* function) |
| `src/snow_microsite.py` | where snow drifts and lingers (the *spatial* snow lever) |
| `src/snow_microsite_flow.py` | map-side wiring for the snow-catch overlay (Step 3) |
| `src/soil_grid.py` | offline soil sampling from the Gridded Soil Landscapes of |
| `src/soil_downloader.py` | one-time download of the offline soil pack (V1.67) |
| `src/soil_flow.py` | orchestration for the one-time soil-pack download (V1.67) |
| `src/climate.py` | Hardiness zone lookup + growing-degree-day stats |
| `src/ecoregion.py` | Point-in-polygon lookup of Alberta ecoregions (V1.36) |
| `src/property_data.py` | Auto-fill site data for a property pin |
| `src/address_book.py` | The addresses a region pack carries, searched on this computer; Qt-free, sends nothing (V5.13) |
| `src/address_flow.py` | The address search's worker, and the click that says which yard when only its street is known (V5.13) |

## Buildings / OSM / shared plumbing

| Module | One line |
|---|---|
| `src/osm_features.py` | Trees and buildings from OpenStreetMap, parsed for the scan's Overpass fallback (V1.51; its own import went in V3.96) |
| `src/vector_tiles.py` | Buildings and streets off OpenFreeMap's map tiles, decoded in plain Python (V3.37; streets V3.95) |
| `src/scan_sources.py` | Every source *Scan this area* reads, at once, and putting it into the design (V3.95) |
| `src/city_lidar.py` | A city's LiDAR read a yard at a time by ranged reads, kept in the data folder (V3.95) |
| `src/lidar_features.py` | Buildings, roof heights and tree crowns measured from LiDAR heights (V3.95); each measured roof's form, flat, gable or hip, and its ridge's bearing (`roof_shape`, V4.17) |
| `src/city_trees.py` | A city's tree inventory and canopy map: names and evergreen for the scan's trees (V3.95) |
| `src/bed_layout.py` | Beds for a yard that has none, by one rule: what pulls a bed and what holds it off (F567, V5.29) |
| `src/bed_preview.py` | Those beds shown before any is kept: which are ticked, how big, what they cost; Qt-free (V5.29) |
| `src/bed_preview_flow.py` | The line above the map that asks which to keep, and the calls to `html/map/15-bed-preview.js` (V5.29) |
| `src/scan_review.py` | The scan's review: which row is which find, numbered and ringed on the map, unticked finds off it, a tree's kind, height and crown and a building's height said beside the list (F307, V3.96) |
| `src/scan_review_map.py` | Where each find of the review is, which one a map click is in, and the calls to `html/map/14-scan-review.js`; Qt-free (V3.96) |
| `src/building_store.py` | SQLite-backed offline store for building footprints (V1.66) |
| `src/building_downloader.py` | bulk-download a region's building footprints into the |
| `src/building_flow.py` | orchestration for the offline building pack (V1.66) |
| `src/tile_store.py` | Shared primitives for the offline SQLite tile packs |
| `src/http_utils.py` | Shared stdlib JSON-over-HTTP helper |
| `src/ssl_bootstrap.py` | point Python's SSL stack at a usable CA bundle |
| `src/image_cache.py` | the flora/fauna photographs kept on this computer, and what fetches them in the background (I1) |
| `src/timeline_growth.py` | the map's growth timeline at a year: sizes, succession fade, spread, the growth sources' rings and the summary; Qt-free (V4.21, F29; moved out of the map controller) |
| `src/growth_sources.py` | the one reader of `data/growth_sources.json`: a plant's USDA growth facts, the slow/expected/fast band where the USDA and the catalogue disagree, and the sentence naming the source; Qt-free (V4.20, F326) |
| `src/geometry.py` | The one point-in-polygon test (`in_ring`, any axis order; `point_in_ring`/`point_in_polygon` for GeoJSON) and the one ring area (`signed_area`); Qt-free, no deps (V3.93); `ring_box`, the padded box to test before a ring when many points meet many rings (V4.25); `join_lines`, the one joiner of contour pieces into whole lines, by the names of their ends (V4.43) |
| `src/projection.py` | Lat/lng ↔ local-metre projection (`Projector`, the cosLat metric); `M_PER_DEG_LAT`, written nowhere else in `src/` (V3.93); a transverse Mercator grid (`tm_forward`/`tm_inverse`, a pack's parameters) for a city's survey (V3.95) |

## 3D & scene

| Module | One line |
|---|---|
| `src/scene_contract.py` | the versioned Scene JSON contract (V1.62) |
| `src/scene_memo.py` | what `build_scene` keeps between slider ticks: the shade simulation and the timeline's notes and areas (V4.25, F338) |
| `src/scene3d.py` | shared placement/timeline state for the 2D map and a future |
| `src/scene3d_window.py` | the "3D Preview" window (V1.62) |
| `src/scene3d_doors.py` | the 3D window's strip: the three doors (Look, Walk, Fly), the moment, ⚙ and each door's row, folding to fit a narrow pane; presentation only (V4.03, narrow V4.04, F327) |
| `src/scene3d_doors_flow.py` | what the doors mean: each control in its door's row, `enter` the one way into a door, Esc back to Look (V4.03, F327) |
| `src/scene3d_lights_flow.py` | the Fly door's 💡: all of an insect's flowers lit, one of each kind, or none; kept between sessions (V5.27, F565) |
| `src/scene3d_dock.py` | the 3D window beside the map in a splitter and back to a window of its own; one view, replacing the V2.44 split view (V4.04, F327) |
| `src/scene3d_creature_list.py` | the Fly door's list: the design's visitors, then *More…*, the dialog typing searches, the chosen one's photograph and credit (V4.03, F282); since V4.18 each row's photograph and credit and the list's creature's card |
| `src/scene3d_chosen.py` | the plant chosen on the map (its page open over the map), where it stands in the 3D scene, and the look there on opening the 3D; Qt-free but for `look` (V4.22, F308) |
| `src/scene3d_creature_card.py` | a creature's card beside *Fly as…* (the design's dossier entry, else `scene_dossier.fauna_card`), its rich text, and every row's cached, credited photograph in one query; Qt-free (V4.18, F282) |
| `src/scene3d_picker.py` | which creatures the Fly door offers and in what order, and the whole list's search; Qt-free (V4.03, F282) |
| `src/garden_list.py` | *In this garden*'s words: the plants standing by the month, the year's bars, the animals out this month by the one rule; Qt-free (V4.06, F321) |
| `src/scene3d_garden_flow.py` | the window's part of *In this garden*: push the month's block with each scene, the 🌼 button, ✨ *Show its plants* (V4.06, F321), a month the page asks for (`on_month`, V4.08) |
| `src/field_journal.py` | the field journal's words: the ledger's animals, caught then seen, looked up by either name, the plants counted; Qt-free (V4.13, F329) |
| `src/scene3d_journal_flow.py` | the window's part of the field journal: the Walk door's 📓, the push on open and after a catch, the page's × (V4.13, F329) |
| `src/scene_house.py` | windows on a building's walls by rule (a storey per 2.7 m of wall, one every 3 m, none near a corner or over a door; one small one on an outbuilding), for `scene_site.site_fields`; since V4.17 (F331) whose each building is (inside the outline) and your house's paint, by rule; Qt-free (V4.15, F330) |
| `src/scene_water.py` | each downspout's traced water (`runoff.follow`'s results) in the scene's metres, with the Water page's sentence, for the rain moment; no path where it is not known; Qt-free (V4.15, F330) |
| `src/scene3d_rain_flow.py` | the window's part of the rain moment: the Flyover's shower (V4.16; Look's 🌧 in V4.15), the water pushed on every scene push and when the Water page's traces come back (V4.15, F330) |
| `src/card_months.py` | a card's rows of months a person can open: a plant's flower and fruit by the drawer's reading, an animal's own season, a bird's draft said; Qt-free (V4.08, F322) |
| `src/scene3d_marks.py` | what the 3D window's Year, Time of year and Time of day sliders say under them and over the handle; the day's band by the scene's night rule (V3.99, F315; Qt-free) |
| `src/scene3d_slider_marks.py` | paints those marks under each slider and the readout while dragging (V3.99, F315) |
| `src/time_track.py` | where the 3D Year and Time of year sliders spend their length: planting summer to Fully grown, months as wide as what flowers in this design (V4.11, F324/F325; Qt-free) |
| `src/step_slider.py` | `StepSlider`, a QSlider over such a track whose `value()` and `setValue()` speak in years and months, one `stepped` signal a value, keys a value at a time (V4.11) |
| `src/map3d_widget.py` | Map3DWidget, the embedded 3D viewport |
| `src/map3d_js.py` | Python→JS builders for the embedded map3d 3D view (V1.56) |
| `src/scene_wildlife.py` | populate a 3D scene with the animals the design's plants |
| `src/insect_forms.py` | which body, colours and length each bee, wasp, fly, beetle, bug, ant and grasshopper has in 3D, by genus (V5.30, F173; Qt-free) |
| `src/lep_looks.py` | the same for butterflies and moths, with the marks on their wings (V5.30, F173; Qt-free) |
| `src/bird_forms.py` | the outline, length, bill, tail, legs and wings each of the 49 birds has in 3D; the viewer builds it (V5.38, F118; Qt-free) |
| `src/bird_plumage.py` | the same birds' colours and marks, part by part (V5.38, F118; Qt-free) |
| `src/forage_round.py` | a creature's round in the 3D: the plantings it uses now, nearest of each kind first, flower head to flower head (V4.10, F323; Qt-free) |
| `src/web_assets.py` | a localhost HTTP server for the built-in 3D viewer (V1.77) and the map (V4.40) |

## Dev modules (`scripts/lib/`, not the app)

Moved out of `src/` in V3.91: the scripts, the review tools and the tests import
them; the app never does, and the installer leaves them out.

| Module | Purpose |
|---|---|
| `scripts/lib/sprite_gallery.py` | specimen scenes for the 3D sprite gallery (V1.93–94) |
| `scripts/lib/sprite_gallery_window.py` | the 3D Sprite Gallery window, started by hand (V1.94) |
| `scripts/lib/budds_colour.py` | read flower colour out of a regional flora's prose |
| `scripts/lib/budds_genus.py` | the colour a flora states once, at the genus |
| `scripts/lib/flora_read.py` | read four numbers off one published description, on a click |
| `scripts/lib/photo_import.py` | bring a photograph into the library, EXIF stripped (V2.35) |
| `scripts/lib/colour_distance.py` | how far apart two colours look, colour-vision deficiency included |
| `scripts/lib/stock_lists.py` | read a nursery's plant list into scientific names (V3.25) |

## Import pipelines & export

| Module | One line |
|---|---|
| `src/footprint_extract.py` | Pluggable 2D footprint extraction from raster tiles |
| `src/footprint_ndsm.py` | nDSM height-raster → footprint polygons + heights |
| `src/site_photo.py` | site/drone photo map underlay (F24) |
| `src/site_photo_flow.py` | map-side wiring for the site photo overlay (F24) |
| `src/pdf_export.py` | The printed plan: which parts are in it, and in what order (V5.11) |
| `src/pdf_sheet.py` | The paper every printed page is written on: 9-point type at least, wrapped by width |
| `src/planting_places.py` | Each bed on its own, to plant from: which bed a plant is in, and its number |
| `src/print_flow.py` | *Print the Plan (PDF)…*: asks where, gets the photographs, says how many pages |

## Agent / scripting / release

| Module | One line |
|---|---|
| `src/permadesign_api.py` | Public, Qt-free scripting facade for PermaDesign |
| `src/cli.py` | Command-line interface for Prairie Crocus's headless operations |
| `src/mcp_server.py` | Model Context Protocol server exposing PermaDesign to |
| `src/version_branch.py` | Helpers for the V<major>.<minor> release-branch |
| `src/github_releases.py` | GitHub Releases lookup for the in-app updater |
