# What only a real screen can settle

This is the owner's list of things to look at on a real screen. The app is
built by sessions in a Linux container with no graphics card, no Windows and
no Mac, so every release ends with things the session could not see. This file
collects those lines from the plans of V3.84 and V3.95 to V4.41, as click paths.
A session adds a line whenever it could not see something (the hand-back rule
in [`CLAUDE.md`](../CLAUDE.md)) and never ticks one. A line leaves only with
your date and what you saw written on it. To report: tick the box and add the
date, or write under the line what you saw instead. If it is wrong, put a
screenshot in `docs/feedback/` and name it on the line. Decisions, as opposed
to things to look at, are in the table at the top of [`BACKLOG.md`](BACKLOG.md).

**Two ways in that the lines below use.**
*The example yard*: Open the app → start screen → **Look at an example yard**
(or Help → **Open the Example Design**). *The example park*: start screen →
**Look at an example park** (one park since V4.37: the third version, under
the first's title).
*The 3D window*: View → tick **Advanced tools** once, then View →
**3D Preview…**. With Advanced tools off the menu item is hidden, and the door
is **See it in 3D** on the strip above the map after Plan My Yard has run.

## First, ten minutes

- [ ] **Restart the laptop, install the newest pre-release's `-Setup.exe` from the GitHub Releases page over your copy, start the app from the Start menu, and count the seconds until the window paints.**
  - Should see: a dark window with the start screen. No plan states a target time, so the number of seconds you write here is the measurement.
  - Wrong if: the title bar says "(Not Responding)" at any point, or a white rectangle flashes before the dark window paints. Either one is the finding (F286, F316).
  - From: [V3.98](plans/V3.98-the-3d-polish-review.md), and the fourth tester's item 9 in [`USER_FEEDBACK.md`](USER_FEEDBACK.md)
- [ ] **Open the example park → open the 3D window → click once in the picture → press Ctrl+Shift+F → take a screenshot of the box that appears.**
  - Should see: a small box with the frames a second, the renderer's name and what was turned down, ending "Ctrl+Shift+F hides this". On a laptop with a working graphics card the renderer names that card.
  - Wrong if: the renderer says WARP, SwiftShader or llvmpipe, or the line "Drawn without the graphics card, so it moves slowly." shows at the bottom of the picture, on a laptop that has a card. Under 22 frames a second the view turns things down by itself; the box says what.
  - From: [V3.84](plans/V3.84-the-laptop-it-is-for.md), and the row for F266 in [`BACKLOG.md`](BACKLOG.md)
- [ ] **Open the example yard → right panel → Placement tab → Plants → click a plant in the list → click the map to place it → drag it somewhere else → Edit → Undo twice → Edit → Redo twice (then the same with Ctrl+Z and Ctrl+Y).**
  - Should see: the first undo puts the plant back where it was placed, the second removes it; the two redos bring it back and move it again. Undo and Redo grey out when there is nothing left.
  - Wrong if: an undo does nothing, undoes two steps at once, or the plant on the map and the count on Design → Planted disagree afterwards. The whole-window undo tests do not run in a session's usual command or in CI, so your hand is the check.
  - From: [V4.03](plans/V4.03-the-three-doors-built.md), [V4.04](plans/V4.04-beside-the-map.md)
- [ ] **Open the example park → File → Print the Plan (PDF)… → save it → open the PDF → print the page titled "Your yard, place by place" and the one after it.**
  - Should see: the lot from above with a number on each place, and under it and on the next page a key that gives each place's size, how many plants of how many kinds stand in it, and the three placed most. The park has 32.
  - Wrong if: the printed page is cropped at an edge, the numbers are too small to read on paper, or the key's text runs off the page.
  - From: [V4.31](plans/V4.31-the-plan-keyed.md), [V5.11](plans/V5.11-a-plan-to-read-outdoors.md)
- [ ] **Open the example yard → click "© OpenStreetMap" in the map's bottom corner (and then "Leaflet" beside it).**
  - Should see: the website opens in your own browser, and the map in the app stays exactly as it was.
  - Wrong if: the website loads inside the map's own panel and the map is gone until a restart (what happened before V4.32), or nothing opens at all.
  - From: [V4.32](plans/V4.32-a-design-file-is-not-trusted.md)
- [ ] **File → Open… → choose one of your own older designs (or click it under "Your yards" on the start screen).**
  - Should see: it opens as before, every plant and shape where it was, with its colours.
  - Wrong if: a "could not open" message for a design the app itself saved, or a shape that has lost its colour. V4.32 checks every file at the door; 302 colours in the shipped examples pass, yours were not tried.
  - From: [V4.32](plans/V4.32-a-design-file-is-not-trusted.md)

- [ ] **After installing a release from V4.79 on: File → Open… → choose a design you saved with an older version → right panel → Design → Overview → then View → 3D Preview….**
  - Should see: on the map each plant's circle at its own size, trees wide and flowers small. The Overview says what flowers when, how many kinds of wildlife the plants feed and how many kinds are native around Edmonton. In 3D the trees are trees.
  - Wrong if: every circle is the same small size, the Overview says "None of these plants has a recorded flowering time" or "No animal is recorded eating these plants yet", or in 3D every plant is the same low tuft. That is what an older design did after an update until V4.79. If only one or two plants do it, write down their names: they are ones the catalogue no longer has.
  - From: [V4.79](plans/V4.79-five-of-their-own-kinds.md)

## Install and update

- [ ] **In a browser, open [the README of this release](https://github.com/yarrowyarrowyarrow/Prairie-Crocus/blob/V5.05/README.md), then the page it says to download from.**
  - Should see: three pictures of the example yard under the first paragraphs (in 3D, its Overview, its printed plan), sharp, and the words under them in one line; and the download link opening one release, not a list.
  - Wrong if: a picture is missing or its writing cannot be read. The front page itself shows this only once `main` is brought up to it, and the download link opens V3.96 until a newer one is promoted.
  - From: [V5.05](plans/V5.05-four-fixes-before-it-is-shared.md) (F413)
- [ ] **After the six checks above, on the release's page on GitHub: Edit → untick "Set as a pre-release" → tick "Set as the latest release" → Update release. Then in an installed older copy: Help → Check for Updates….**
  - Should see: the older copy offers the version you just promoted.
  - Wrong if: it says it is up to date. Installs see only promoted releases, and a later push to the same version turns it back into a pre-release.
  - From: the promote steps in [`MAINTENANCE.md`](MAINTENANCE.md)
- [ ] **In the installed copy (not a copy run from source): open the example yard and look at the map panel.**
  - Should see: the satellite or street map with the example's shapes and plant markers on it.
  - Wrong if: the map panel is empty and grey with no error. That is what a newer Qt did before V4.04 fixed it; the fix was measured on Qt 6.14 and 6.11, and V4.32's changes ran only on Qt 6.12, never on the Qt inside the installers.
  - From: [V4.04](plans/V4.04-beside-the-map.md), [V4.32](plans/V4.32-a-design-file-is-not-trusted.md)
- [ ] **In an installed copy with a design saved: Windows Settings → Apps → Installed apps → Prairie Crocus → Uninstall, and read the first page. Press Cancel, or uninstall, install again and open the app.**
  - Should see: "Your designs, notes and photographs stay on this computer…", whole, in three lines at most; and, installed again, your design under *Your yards*.
  - Wrong if: the last words are cut off, or a design is gone.
  - From: [V5.09](plans/V5.09-seven-small-fixes.md) (F418)

## The map

- [ ] **V5.48 or later: open the example yard → click a bed → press Delete → press Ctrl+Z → the same with a bench, with one plant, and with the house.**
  - Should see: the bed shows its corners and goes at the key; the line at the bottom says "… removed. Ctrl+Z brings it back.", and Ctrl+Z does. The bench turns yellow and goes. The plant goes by itself, the rest of its drift stays. The house stays, and the line says why.
  - Wrong if: the key does nothing after a click of your own hand, more than the one thing goes, or the house goes. A script did the clicking here, and it slips less than a hand.
  - From: [V5.48](plans/V5.48-five-small-faults.md#delete-takes-away-what-was-clicked-f589) (F589)
- [ ] **V5.48 or later, the installed app: File → New → put the pin in the middle of Calgary → outline a yard there → Plan my yard → then right panel → Placement → Plants → type the name of one of the plan's plants (*Design → Planted* lists them).**
  - Should see: a plan as before, and each of its plants found by its name.
  - Wrong if: the plan does not come, or the list says "No plants match" for a plant that stands in the yard. No session can run an installed copy; here the missing library was only hidden.
  - From: [V5.48](plans/V5.48-five-small-faults.md#an-installed-copy-stops-asking-for-what-it-cannot-read-f424) (F424, F420)
- [ ] **V5.13 or later: your own yard with a pin and an outline → click about on the map → then press Tab until the keyboard reaches it.**
  - Should see: the yard's area reading beside the pin and never under it; no frame round the map after a click; a pale frame round it once the keyboard gets there.
  - Wrong if: a frame stays after you clicked with the mouse, or none comes with the keyboard. Windows and macOS hand the keyboard to the map in their own ways, and it was seen on Linux only.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F464)
- [ ] **Help → About / Version: … → read the line that starts "3D drawn by:" and write here what follows it.**
  - Should see: either "as Chromium chooses" or words saying the graphics card's block was lifted. Which one it is decides the next step for the grey triangle you reported over the satellite map.
  - Wrong if: there is no such line. The page reports what drew the 3D view last, so open the 3D window once first.
  - From: [V3.96](plans/V3.96-which-row-is-which.md)
- [ ] **Your own yard open (a pin and an outline in Edmonton, internet on) → right panel → Placement tab → Yard → Already here → Scan this area → in the review that opens, click rows, hover rows, untick one, and click a number on the map.**
  - Should see: every row numbered and its find carrying the same number on the map; the clicked row's find ringed in solid yellow; the row under the pointer ringed in dashed light yellow; an unticked row's tree or building gone from the map and back when ticked again; a click on a number choosing its row.
  - Wrong if: you cannot tell which row is which find, or closing the review leaves something hidden that you did not untick.
  - From: [V3.96](plans/V3.96-which-row-is-which.md)
- [ ] **A design with scanned or drawn buildings or trees → right panel → Site tab → Sun & Shade → Show shade, on a December day with the time left where it opens.**
  - Should see: long shadows on the map, or a status line that says which of three things happened: nothing casts shade, the sun is down, or it failed.
  - Wrong if: it says to mark or import some trees or buildings when the design has them, while the 3D view shows shadows for the same moment.
  - From: [V3.97](plans/V3.97-the-low-winter-sun.md)
- [ ] **View → tick Advanced tools → open the example yard → right panel → Design tab → Over time → Year by year → drag the Year slider to about year 5, then place a plant, then drag the slider back to planting day.**
  - Should see: a faint brown dashed ring outside or inside some markers, and under the slider a line beginning "Dashed rings" (since V5.03 it reads "Dashed rings on the map: …"; since V5.13, "Dashed brown rings on the map: …"). No rings at planting day. After placing a plant with the slider away from the start, the markers are still drawn at the slider's year.
  - Wrong if: rings stay on the map at planting day, or a ring takes your click. Known and left alone: a plant removed while the slider is away keeps its ring until the slider next moves.
  - From: [V4.21](plans/V4.21-ranges-on-the-timeline.md), [V4.23](plans/V4.23-where-the-features-meet.md)
- [ ] **Open the example park → zoom the map out and in with the wheel through five or so steps, then drag a bench a little.**
  - Should see: "Garden court" said once for pieces close together, not 22 times; one bench of a row carrying the bench's icon; no label covering another; each label centred on its area; more names and the sides' lengths coming back as you zoom in.
  - Wrong if: labels pile up as in your picture of 18 December, a label sits off to one side of its area, or the map stutters while you drag (a pass took 1.6 ms in the container; it was not timed on a slow laptop).
  - From: [V4.30](plans/V4.30-the-maps-labels-given-room.md)
- [ ] **Any design → right panel → Placement tab → Yard → Bench → click the map to place one → look at its outline, then open the 3D window.**
  - Should see: one long edge of the bench's rectangle drawn heavier on the map. In the 3D the bench's back is on that side and it faces the other way.
  - Wrong if: all four edges look the same, or the 3D bench faces the heavy edge.
  - From: [V4.29](plans/V4.29-benches-a-fire-ring-and-the-walkers-way.md)
- [ ] **Make a copy of a saved design file → open the copy in Notepad → replace one coordinate number with a word in quotes → save → in the app, File → Open… → choose the copy.**
  - Should see: the app's ordinary "could not open" message, and the design you had open still there.
  - Wrong if: the app opens the file with a plant missing or at a wrong place, shows nothing at all, or offers the bad file again as the last design at the next start.
  - From: [V4.32](plans/V4.32-a-design-file-is-not-trusted.md)

- [ ] **A yard with a bed drawn round a corner, a lawn and a patio → 🛰 Satellite → zoom to the yard, then click a bed.**
  - Should see: a pale green line round the bed, the lawn and the yard, easy to find on the dark grass; the bed's name standing on the bed itself; the bed you clicked in yellow. Satellite off: the darker lines again.
  - Wrong if: you have to look for the bed, a name stands beside the area it names, or a bed stays pale on the street map.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F481)
- [ ] **Example yard → rest the mouse on a plant in the front bed → click it → drag it a metre → Ctrl+Z → then press on the same bed where another plant stands and drag, without clicking first.**
  - Should see: the plant's name under the pointer; its page opening and the plant marked; that one plant moving, and back again at Ctrl+Z; and the last drag moving the map and no plant.
  - Wrong if: the bed's name comes up in place of the plant's, all its neighbours go with it, or a bed full of plants will not let you move the map.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F487)
- [ ] **Your own yard with a bed or two → right-click a bed → *Name it…* → type a name → OK → zoom in and out → print the plan and find that bed's page.**
  - Should see: a small menu, *Remove* at its foot; the name on the bed once you are near enough for it to have room between the flowers, or when the mouse rests on the bed; and the same name over the bed's own page.
  - Wrong if: the right-click takes the bed away, the name lies over the flowers, or the paper says "Bed 1".
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F488, F494)
- [ ] **Example park → View bar → press Outline off, then on (it needs View → Advanced tools).**
  - Should see: with it off, no line round the park nor round any bed, meadow, path or lawn, and their colours still there; what you click still gets a yellow line; with it on, all of them back.
  - Wrong if: a line you want gone is left, or something you want to see goes. The two can be set apart (the yard's line, and the lines inside it) with a small ▾ on the button, as Grid has, if you miss one of them.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F497)
- [ ] **A new yard with a pin and one bed and no outline → draw the bed with the mouse and finish it with Enter → save → open the example yard → File → Open… → open your yard again.**
  - Should see: Enter closing the bed at the last corner you clicked; and the map going to your bed and your pin when the yard is opened.
  - Wrong if: a corner appears in the middle of the map, or the yard opens on a place that is not yours.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F499)
- [ ] **Open the example park → click one raised bed → look at the yellow badge at the map's top right → press Whole group (+19) → press ↻ three times → press Ctrl+Z three times.**
  - Should see: the badge reads "1 selected · Delete · Clear · ↺ ↻ · Whole group (+19)"; after Whole group, all twenty beds outlined yellow; each ↻ turns the whole half circle of beds 15° about its middle, every bed keeping its place in the ring; each Ctrl+Z turns it back one step.
  - Wrong if: a bed turns on the spot instead of going round with the rest, the beds drift away from the paths after turning there and back, the badge's buttons are too small to press, or Ctrl+Z takes more than one press a turn.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F376)
- [ ] **Hold Shift and drag a box round a few beds and benches on the park → press R → drag any one of them.**
  - Should see: R turns everything in the box together, and a bench still faces what it faced; the drag carries all of them. The status line says how many things turned.
  - Wrong if: R turns only the thing under the pointer while several are selected, or a building or a tree already there moves.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F376)
- [ ] **Placement → Yard → Bed → Place it as: Circle → How much: Half circle → Draw on the map → move over the map, press R a few times, click.**
  - Should see: a dashed half circle under the pointer, its round side up the map, turning 15° at each R, put down where you click as a bed of that outline.
  - Wrong if: R does nothing, or the bed put down is a whole circle.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F375)
- [ ] **Placement → Yard → Bed → Place it as: Rectangle (2 × 1.1 m) → How many: A circle → How far round: Half way round → Long side: Across the row → Gap 1.5 m → Draw on the map → click a middle, move about 12 m away, click.**
  - Should see: before the second click, dashed beds along half a ring facing the pointer, each pointing at the middle, with a yellow "N pieces" beside the pointer; after it, that many beds, which Ctrl+Z takes back in one press.
  - Wrong if: the beds go all the way round, or the half does not follow the pointer round the middle.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F375)
- [ ] **Open the example park → View → untick Planted Areas → click a plant in a meadow, then hold Shift and drag a box round a dozen plants → View → tick Planted Areas.**
  - Should see: the green beds and meadows gone, the plants, paths, raised beds, fire circle and benches left; the click and the box take only plants; the areas back when ticked.
  - Wrong if: a raised bed or a path goes with them, a box still catches an area you cannot see, or the areas are missing after closing and opening the app.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F379)
- [ ] **Open the example park → Design tab → Over time → Planted over the years → leave 3 years → Split the planting → press Show year 2 on the map → then select a few plants yourself, set "to year" to 1 and press Move.**
  - Should see: three cards, each with its plants, kinds, cost and what goes in (year 1 begins "What is built:"), drawn whole; year 2's plants and beds outlined yellow on the map; after Move, year 1's card counting the plants you moved, and the status line saying so. (Since V5.03 the three are one card's three rows, each with a green bar as long as the year's share of the plants; the button beside each says "Show on the map ▸".)
  - Wrong if: the cards flash as empty slivers before filling (seen once here in a picture taken one event after the click), a card's text is cut off, Show on the map selects nothing, or Move says nothing is selected while plants are yellow.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F378)

- [ ] **Open the example park (start screen → Look at an example park) → View → tick Advanced tools → right panel → Site tab → Slope → Area: My yard's outline → tick Water flow (runoff & accumulation) → Show my slope (internet on).**
  - Should see: within a few seconds the first time (the City's survey tiles are read once, then kept on your PC), the lot in the slope colours over a relief shading lit from the north-west; the park's outline and its lengths drawn over the colours (before V4.38 the colours covered them); green contour lines, every fifth labelled; blue dots in lines that grow where more water gathers; the shallow hollow at the bend in cyan, with the line from the south fence running north to it. The status line begins "Source: The City of Edmonton's LiDAR, bare ground flown June 2025, slope sampled every 0.4 m". Measured here: max 87.5% and mean 15.0% (the rectangle round the outline takes in the ravine's bank in its north-east corner), aspect NE, 26 contour levels. Press Generate again: quicker, from the kept tiles.
  - Wrong if: with the internet on the source names contours or HRDEM (the ground was not read; the ⚠ part of the line should say why); the colours hide the outline; the dots lie in straight parallel rows across the flat lawn; the window stops answering while it works, or it takes much longer than a few seconds.
  - From: [V4.38](plans/V4.38-the-planner-sees-the-lot.md#f342--the-slope-and-water-maps-drawn-by-the-app) (F342)
- [ ] **Your own yard in Edmonton, with an outline, your house and a downspout on it, internet on → Site → Slope → tick Water flow → Show my slope → then untick and tick *Water flow* again → then Placement → Yard → Downspout, and look at both on the map.**
  - Should see: the ticks acting by themselves, with no second Generate; and the downspout's dashed line running the way the blue dots beside it run. Go outside in the next good rain and see whether the water agrees.
  - Wrong if: the dashes cross the dots or run uphill of them, or water is said to go where you know it does not. Say when your house was built: the ground is as it was flown in June 2025.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F386, F475)
- [ ] **The same yard, scanned (Placement → Yard → Already here → *Scan this area*) → View → tick Advanced tools → Site → Wind → read the first box, then go out on the next windy day and stand in the front and in the back.**
  - Should see: a sentence for the front and one for the back (or one for both), and out there about what they say. The dial's mark stands on the side the wind comes from, north at the top.
  - Wrong if: it calls a corner sheltered that you know the wind gets at, or advises a hedge on a side it never comes from. It is an estimate from what is drawn, and nobody here has stood in your yard: your word beats it.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F504)
- [ ] **Same page → Area: Drag rectangle on map… → Generate → drag a rectangle about a kilometre across over Edmonton.**
  - Should see: the old map, drawn from the City's 0.5 m contours, and the status line ending "⚠ the City of Edmonton's LiDAR is read for areas up to about 460 m across: drag a smaller rectangle for its finer ground".
  - Wrong if: nothing is drawn, the warning is missing, or the app freezes.
  - From: [V4.38](plans/V4.38-the-planner-sees-the-lot.md#f342--the-slope-and-water-maps-drawn-by-the-app) (F342)
- [ ] **Same page (Advanced tools on, internet on) → pan the map out of the Edmonton region to farmland anywhere → Area: Drag rectangle on map… → Generate → drag a rectangle about 300 m across → when it has drawn, zoom out one step, then another.**
  - Should see: the status line's source naming HRDEM or Open-Meteo / Copernicus (not the City); green contour lines that each run on unbroken; at every zoom, each heavier (every fifth) line that crosses the screen carrying its height at least once.
  - Wrong if: lines drawn as short dashes, with gaps or sharp corners every few metres; a heavier line across the screen with no height on it.
  - From: [V4.43](plans/V4.43-contours-joined-whole.md) (F387)

- [ ] **On Windows, and on the Mac if you have one: install the newest pre-release over your copy → start the app → start screen → Look at an example park → when the map has drawn, click one plant, drag it a little, then press Ctrl+Z.**
  - Should see: the map as before, the basemap under the park's beds and plants; the click selects the plant (the yellow badge appears at the map's top right), the drag moves it, Ctrl+Z puts it back. Since V4.40 the map is a page of the app's own little web server, not a file, and every click reaches the app through a script Python puts into that page.
  - Wrong if: the map stays grey with no beds or plants (its scripts did not load), or it draws but nothing you click does anything and the badge never appears (the bridge to the app did not come up). Either one is this release, not your internet.
  - From: [V4.40](plans/V4.40-the-map-off-file.md) (F353)
- [ ] **Same map, internet on → the row of buttons above the map → 🛰 Satellite → zoom in over your own yard as far as the map goes.**
  - Should see: the satellite photo as sharp as it was in the release before, at the closest zooms too. The map asks Esri how deep its photos go at that place, and since V4.40 it asks from a web page rather than a file (Esri allows that, checked here).
  - Wrong if: the closest zooms show Esri's grey "Map data not yet available" tiles where a real photo used to be enlarged, or the photo is blurrier than before at the same zoom.
  - From: [V4.40](plans/V4.40-the-map-off-file.md) (F353)
- [ ] **On Windows, and on the Mac if you have one, the newest pre-release, internet on → open your own yard → look at the map, then 🛰 Satellite and zoom in → click Legend at the map's bottom left, then the × at the legend's top → close the app → open `site-and-pattern-debug.log` in your home folder (if it is there) and search it for `csp:`.**
  - Should see: the basemap and the satellite photo as in the release before; the legend opening on Legend and closing on its ×; no line containing `csp:` (no release before V4.44 wrote one, and the file's lines carry a time but no date). Since V4.44 the map may load only from the app itself and from Esri's, OpenStreetMap's and Mapbox's tile servers, so script in it could send what it holds nowhere else.
  - Wrong if: the map or the satellite stays grey (look for a `csp:` line naming the host that was refused, and send it), Legend or its × does nothing, or any `csp:` line appears. Windows may keep the pages with a different line ending; this release reads both, but only a real Windows copy shows it.
  - From: [V4.44](plans/V4.44-a-policy-for-the-pages.md) (F388)
- [ ] **On the computer you use, with its mouse and again with a trackpad: a new yard with a pin → Placement → Yard → Beds and ground → Bed → Draw on the map → click ten corners at your ordinary speed → finish by clicking the first one again.**
  - Should see: every one of the ten corners, a line that follows the pointer, and beside it this side's length and the bed's area so far. Ctrl+Z in the middle takes back the last corner and nothing else.
  - Wrong if: a corner you clicked is not there, the bed closes before you meant it to, or the length sits under the pointer where you want to look. Before V5.13 a hand that slipped one pixel lost about half of them.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F436)
- [ ] **Site → Site Info → hold the pointer over an ⓘ, then press it; do the same on two cards of the Design tab.**
  - Should see: a small light card of a few short lines, wholly on the screen.
  - Wrong if: it is one long line, runs off the screen's edge, or its words cannot be read on your theme. Tips are drawn by Windows and macOS in their own way, and were seen on Linux only.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F441)
- [ ] **Site → Site Info, a yard with a pin → the card *Rain and snow*, at the panel's usual width and again with the panel dragged narrow.**
  - Should see: twelve columns, blue with white standing on them in the cold months, a figure over each and none touching another; the growing months marked; two lines under it.
  - Wrong if: a figure lies on a column or on another figure, or the snow cannot be told from the rain.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F435)
- [ ] **V5.13 or later, internet on → tick Advanced tools → Site → Site Info → Details → *⬇ Download soil data (offline)* → after a few seconds *Cancel*.**
  - Should see: "Stopping…" at once, then "Download stopped." and the download's button back. The building and the contour downloads were stopped this way here; the soil's site could not be reached.
  - Wrong if: nothing happens until the download is over. And whenever the app stands still for good, after a move of a plant or as a yard opens: say what you had just done. Until V5.13 it could.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F505)

## The Design tab (V5.03)

All of these on Windows, with the right-hand panel dragged as wide as you like
to have it. The pages were looked at here on Linux, in a typeface made to
Segoe UI's own widths.

- [ ] **Open the example park → View → tick Advanced tools → right panel → Design → look down each of its six pages: Overview, Through the year, Planted, Habitat, Over time, Water.**
  - Should see: every page the whole width of the panel, a picture at the top of each card, and few enough words that you read them. A plain dark scroll bar with a green handle, no dotted track and no arrows.
  - Wrong if: a dark band stands empty beside a page, a photograph is squeezed, a name or a figure is cut off, or you still find yourself skipping text. Say which card: that is the finding.
  - From: [V5.03](plans/V5.03-the-design-tab-in-pictures.md) (F408)
- [ ] **Same tab → click any card with the mouse → hold Shift → press the Windows key, Shift and S for a screen snip.**
  - Should see: no yellow line anywhere. Then press Tab: a yellow ring round one button or link, and round the next at each Tab.
  - Wrong if: a yellow line goes round a whole page or a plain label again, or Tab shows no ring at all.
  - From: [V5.03](plans/V5.03-the-design-tab-in-pictures.md)
- [ ] **Design → Over time → press Watch it grow, then drag the slider to planting day and slowly to year 20.**
  - Should see: the yard from the side, plants small at planting day and filling in the pale outline of the grown yard behind them, a person at the front for the size; the five stages under the slider changing with it, and two or three jobs for that stage. It should move smoothly on your laptop: a new year of the park took about a tenth of a second to draw here.
  - Wrong if: it stutters, a tree stands beyond the outline, or the picture shows a yard you do not recognise as the park from the street. The 3D's trees and these should be the same height in the same year.
  - From: [V5.03](plans/V5.03-the-design-tab-in-pictures.md)
- [ ] **Your own yard with its downspouts placed (Placement → Yard → Water → Downspout) and the internet on → Design → Water → Rain and the roof.**
  - Should see: under the five months of rain, one bar in up to five parts, saying where the roof's water goes: caught, staying in the yard, standing against a wall (amber), running on, leaving.
  - Wrong if: there is no bar with the internet on, or a part is said to stand against a wall where yours runs away from it. The ground's heights could not be fetched here, so this bar was seen only with made-up heights.
  - From: [V5.03](plans/V5.03-the-design-tab-in-pictures.md)
  - Since V5.13 (F469) the same page's *Place the downspouts ▸* puts one in your hand: click each corner of the house where a pipe comes down, then Esc.
- [ ] **Design → Through the year → press a tall month in the chart, then a photograph under it.**
  - Should see: the month opening below the chart with photographs of what is in flower, in fruit and who is eating; the photograph opening that plant's page.
  - Wrong if: photographs are still missing after a minute with the internet on, or the photograph and the name are not the same plant.
  - From: [V5.03](plans/V5.03-the-design-tab-in-pictures.md)
- [ ] **Example yard → Design → Overview → *See it in 3D* (at the foot of the page) → ◫ *Beside the map* → press September in the Overview's stack of flowers, then May; then the same on Through the year.**
  - Should see: the 3D beside the map go to that month each time, the words over it saying so, and the page opening at the month you pressed. The same with the 3D in its own window.
  - Wrong if: the 3D stays in July, or takes more than a second or two to follow.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F490)
- [ ] **Example yard → walk through it as the people you invite will: Overview, Planted, See it in 3D (From the street, From the house, Walk), print it.**
  - Should see: a garden you would be glad to be asked about: a deep front bed in drifts on both sides of the walk, a border along the south fence and by the garage, low plants under the trees, a rain garden the downspout runs to. All six cards *Looks good* but the cost, which is *To plan for*.
  - Wrong if: it is too much, too dear or too full to be an example for a beginner. How full it ought to be is yours to say: the three ways are in the first table of [`BACKLOG.md`](BACKLOG.md).
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F491)

- [ ] **Close the app and start it again → open the example park → right panel → Design, and press each of its six pages once, watching the moment it appears.**
  - Should see: each page whole the first time you see it.
  - Wrong if: for a blink it says something untrue ("Nothing in flower.", "Place plants…"), or its cards are squashed and spring open. Looked at here frame by frame on Linux since V5.04; Windows draws in its own time.
  - From: [V5.04](plans/V5.04-plainer-names-and-a-review.md)

### The shorter words (V5.28)

- [ ] **Open the example yard → View → tick Advanced tools → press each tab in turn, and in each its pages.**
  - Should see: no page you want to skip, and nothing you had to read twice to know what to do.
  - Wrong if: a line leaves you not knowing what to press, or something you used to rely on is gone. Write down which.
  - From: [V5.28](plans/V5.28-say-it-shorter.md)
- [ ] **Share → Print the plan (PDF)…, and read pages 4, 13 and 14 (the ground, and looking after it) as if you had never planted anything.**
  - Should see: each step a sentence or two you could follow outside.
  - Wrong if: a step has lost an amount, a depth or a date you need, or a heading stands alone at the foot of a page.
  - From: [V5.28](plans/V5.28-say-it-shorter.md)

## The Placement tab's lists (V5.10)

- [ ] **On Windows, at the scaling you use: right panel → Placement → Yard → Beds and ground → Path → Surface: Gravel → Place it as: A line, along its middle → type its width → Draw on the map → click along your walk, double-click at its end → rest the mouse on it → right-click it → Details… → Wood chips → OK → Ctrl+Z.**
  - Should see: under the form what a metre of it costs, changing with what you type; the whole path's price in the line at the window's foot and under the pointer; another price for wood chips, and the first again after Ctrl+Z.
  - Wrong if: a line is cut off in the panel, the price does not follow the depth or the width, or you cannot tell whether bringing it is in the price.
  - From: [V5.22](plans/V5.22-gravel-and-what-a-path-costs.md) (F534)
- [ ] **On Windows, with the internet on: open the example yard → right panel → Placement → Plants → roll the wheel quickly to the foot of the list and back, then stop.**
  - Should see: a photograph on every row within a second or two of stopping, sharp, with a thin coloured line round it; beside it the name in bold, and under that *Shrub* or *Wildflower* and the Latin name. The list moves smoothly, about two rows to a notch of the wheel.
  - Wrong if: a drawn flower is still on a row a quarter of a minute after you stopped, the list stutters, a photograph is blurred, or a name is cut through a letter.
  - From: [V5.10](plans/V5.10-the-lists-in-photographs.md) (F414)
- [ ] **Same panel → Communities → hold the pointer still over a photograph in any row, then click the row.**
  - Should see: a photograph of every plant in the community on one line under its name (or *+2* at its end, where the window is small); the plant's name by the pointer; and beside the list a page with the same photographs, larger, ending in *Photo credits*.
  - Wrong if: photographs run off the right of the list, or the page shows a plain block of colour.
  - From: [V5.10](plans/V5.10-the-lists-in-photographs.md) (F414)
- [ ] **View → tick Advanced tools → Placement → Communities → New Community.**
  - Should see: a window that fits your screen, with at least three plants whole in the list at its left, *Layer* on one line and the five functions two across under it, and nothing lying over the grid in the middle.
  - Wrong if: any part of the window is off the screen, or the list shows less than three plants.
  - From: [V5.10](plans/V5.10-the-lists-in-photographs.md)
- [ ] **With Advanced tools still on, Placement → Plants → press on a plant's row, drag it down to *Drag or right-click plants here to build a mix*, and let go.**
  - Should see: the plant's photograph following the pointer, a little below it and to its right, with that line still to be read; then the plant in the mix.
  - Wrong if: nothing follows the pointer, or what does covers the line.
  - From: [V5.10](plans/V5.10-the-lists-in-photographs.md#what-a-second-reading-found)
- [ ] **Close the app and start it again, watching the screen as it opens.**
  - Should see: the start screen, and nothing before it.
  - Wrong if: an empty box or a scrap of a window flashes first. One of 640 × 480 opened and shut at every start until V5.10, too quickly to be seen here.
  - From: [V5.10](plans/V5.10-the-lists-in-photographs.md#what-a-second-reading-found)
- [ ] **Turn the Wi-Fi off → open the example yard → Placement → Communities → turn the Wi-Fi on → wait a minute → roll the wheel.**
  - Should see: a drawn flower for each plant whose photograph this computer has not fetched before, and then the photographs.
  - Wrong if: any row is empty with the Wi-Fi off, or flowers stay after that minute and a roll of the wheel.
  - From: [V5.10](plans/V5.10-the-lists-in-photographs.md)

- [ ] **On Windows: open the example yard → right panel → Placement → Yard. Leave the headings closed and look at them; then press a picture under one.**
  - Should see: under each closed heading a row of small pictures of what is inside it, sharp; a press on one opens that group with that thing chosen, and its name and its *Place on the map* or *Draw on the map* under the list. Each row inside has its own picture beside its name, and *Custom* a pencil.
  - Wrong if: a picture is blurred, cut off or beside the wrong name, one shows something you would not have called that, or the list jumps when a group opens.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F414)

## The 3D preview

Walk it in this order: open it, Look, the moment's controls, Walk, Fly, then
what to do if it will not draw. Use the example yard unless a line says the park.

### Opening it

- [ ] **Open the example yard → open the 3D window → look at the two rows of controls above the picture, with the window at the size it opens.**
  - Should see: row 1 with 👁 Look, 🚶 Walk, 🐝 Fly, the three lists When, Season and Time of day, 🌼 In this garden and ⚙; row 2 with the chosen door's tools. The signs are colour emoji, and 🥅 on the Walk door's Net is a net, not a box.
  - Wrong if: a sign draws as an empty square or a plain black glyph, a row is cut off at the right with no » to reach the rest, or the two rows leave the picture less than most of the window on a 1366 × 768 screen.
  - From: [V4.03](plans/V4.03-the-three-doors-built.md), [V4.13](plans/V4.13-a-net-and-a-journal.md), [V3.98](plans/V3.98-the-3d-polish-review.md)
- [ ] **Same window, a few seconds after it opens → look at the bottom left of the picture and at the light.**
  - Should see: the summary words clear of everything else. On a graphics card there is no line about being drawn without one. Compare the light with [`3d/light_v353.jpg`](3d/light_v353.jpg) (after) and [`3d/light_v352.jpg`](3d/light_v352.jpg) (before): this is the look that has waited for your approval since V3.53.
  - Wrong if: words overlap at the bottom left (in the container the overlap may have been the software notice's alone), bright walls blow out to white, or shade is unreadably dark.
  - From: [V3.100](plans/V3.100-from-a-demo-to-a-place.md), [V3.98](plans/V3.98-the-3d-polish-review.md)
- [ ] **Open the example yard → click a placed plant on the map so its page opens over the map → open the 3D window (View → 3D Preview…).**
  - Should see: the 3D frames the yard, then flies to that plant from the south-east and a little above, with the plant's card open beside it.
  - Wrong if: the camera goes to another plant of the same kind far away, or stays on the whole yard with no card. Known and left alone: a tree or the house between the camera and the plant can hide it.
  - From: [V4.22](plans/V4.22-the-3d-at-the-chosen-plant.md)
- [ ] **Open the example park (internet on) → open the 3D window → wait a few seconds → look at the ground under the fire circle and toward the ravine.**
  - Should see: the fire circle on near-level ground, the bank falling away to the ravine, and the scanned trees standing on the ground. The heights come from the City's contours and arrive a moment after the window opens.
  - Wrong if: the whole lot is flat as a table (working, but the heights never arrived), trees float above the ground or are buried, or the ground steps sharply at the edge of the lot.
  - From: [V4.26](plans/V4.26-the-ground-under-the-3d.md)
- [ ] **Example park → 3D window → ⚙ → drag the Year slider one stop at a time.**
  - Should see: each stop arriving in well under a second. In the container a step took 0.21 to 0.42 s and a month step about 0.09 s; your PC was never timed.
  - Wrong if: the window freezes for more than a second a step, or the notes over the picture lag a stop behind the slider.
  - From: [V4.25](plans/V4.25-a-big-designs-year-tick.md)
- [ ] **Example park → 3D window → walk or look along a gravel path, at the benches round the fire, and at the fire ring.**
  - Should see: paths that read as gravel with visible stones, not concrete; six benches as benches (wood slats on dark iron ends, since V5.12) facing the fire with their backs to the beds; a rust-brown steel ring with a cooking grate on a post.
  - Wrong if: the gravel shimmers or smears to a flat grey when seen at a low angle (it depends on your card's filtering), the ring is near black, or a bench is a plain box.
  - From: [V4.28](plans/V4.28-the-parks-third-version.md), [V4.29](plans/V4.29-benches-a-fire-ring-and-the-walkers-way.md)

- [ ] **A yard whose own house has two storeys and stands within about eight metres of the street (yours, scanned) → See it in 3D → 👁 Look → From the street.**
  - Should see: the house with its eaves and some of its roof, and the front edge of the yard's bed at the picture's foot. With something planted on the boulevard you stand in the road and see that first.
  - Wrong if: the house is a wall that goes out of the top of the picture with nothing above it, its corners lean, or the garden is small and far away. A house of three storeys close to the street still has no roof in it: no place on the street shows both.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F480)
- [ ] **Example park → 3D window → When: Tenth summer, then Fully grown → look at the top left of the picture.**
  - Should see: one short line, the summer, the month and how many plants stand, and nothing else: no button, no list, no rings on the ground.
  - Wrong if: anything still opens there by itself, or you miss being told that some plants have gone (*Growth Snapshots…* in the View menu still draws them faint).
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F498)
- [ ] **A yard you have never opened in 3D (type an Edmonton address that is not yours, then *Scan this area*), with the internet on → See it in 3D → wait ten seconds without touching anything.**
  - Should see: the street as a standing person sees it, and it stays so when the ground gets its slope a moment later.
  - Wrong if: the picture sinks until you look at the lawn from the height of a knee, or jumps up to a window's height.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F506)
- [ ] **On Windows and on a Mac: open a yard in 3D → put the 3D window away with its minimise button → *See it in 3D* again. The same with *Help › How to Plan Your Yard* and with a lesson.**
  - Should see: the window you put away, in front of the others, with the view it had.
  - Wrong if: nothing happens and the window stays in the taskbar or the Dock.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F507)

### The Look door

- [ ] **3D window → 👁 Look → click From the street, From the house, From above and Reset view in turn; then click in the picture and press R.**
  - Should see: the camera gliding to each place in about half a second, rising over the house on a long move, never cutting. R does what Reset view does. A right drag or the wheel during a glide stops it where it is.
  - Wrong if: the half second feels sluggish or jerky at your frame rate, the camera passes through the house, or R does nothing after a click in the picture.
  - Wrong also if, on a slow computer or just after the window has opened, the picture flashes once from far off on the wrong side before it sets out. It could until V5.30.
  - From: [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md)
- [ ] **3D window → 👁 Look → From above, then zoom out with the wheel; then From the street and look along the curb and the front walk.**
  - Should see: the pale ground past the lot (a quiet lawn since V4.97) fading into the haze with no hard edge, and the road and sidewalk fading with it. Curbs, walks and the ground meet cleanly.
  - Wrong if: the ground ends in a hard line, its texture repeats as a visible pattern, or surfaces flicker where a walk or a curb lies on the ground.
  - From: [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md), [V3.98](plans/V3.98-the-3d-polish-review.md)
- [ ] **3D window → 👁 Look → From the street → look at your house and the neighbours' houses.**
  - Should see: your house (the building inside the yard's outline) in one of six quiet palettes with lap siding, trim, windows, a door and an eavestrough along each eave; the neighbours paler, with glass nearly the wall's colour.
  - Wrong if: the palette reads too dark or too cold against the planting (say which house; it is one line to change), or your own house is drawn grey like a neighbour's.
  - From: [V4.17](plans/V4.17-houses-by-rule.md), [V4.15](plans/V4.15-the-house-working.md)
- [ ] **V5.13 or later: open a yard you have scanned (a front garage, or an L, is best) → 3D window → 👁 Look → Reset view → From above → then 🐝 Fly → a chickadee → fly at a roof.**
  - Should see: a pitched roof over each part of every house, meeting in hips and valleys, with eavestroughs under the low edges; two rows of windows on a house of two storeys; the chickadee going over the roof and never through it.
  - Wrong if: a house that has a pitched roof in life is a flat block, a gable shows sky through its wall, a roof's edge flickers against the one beside it, or your own house's roof has another shape than the real one (say which; a garage one storey high is known to be drawn too tall).
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F465)
  - Since V5.36 (F579) a garage one storey high stands at its own height, once the yard has been scanned again: *The house*, below.
- [ ] **3D window → 👁 Look → watch the bees and butterflies for a minute → click one → drag the picture with the left button.**
  - Should see: a faint trail of about two and a half seconds behind each creature; clicking one opens its card, the camera follows it, and the card lists the plants on its round with the one it is at marked. A left drag of more than a few pixels, Esc, or the card's ✕ lets go of it.
  - Wrong if: the trails cannot be seen at all on your screen (the lines are one pixel wide whatever is asked), they clutter the picture, or the camera keeps following after you drag.
  - From: [V4.10](plans/V4.10-creatures-with-somewhere-to-go.md)
  - Since V5.30 most insects sit on a flower at any moment, so the trails are those of the ones that are on their way. And a drag with the left button, which moves nothing, no longer lets go of the animal: *Following it · Stop* on its card does, and so do Esc, ✕, another view, an arrow key and a drag with the middle button.
- [ ] **3D window → click a plant with several visitors so its threads and their labels show; orbit the picture.**
  - Should see: a few labels, none overlapping, with words about as tall as the window's other small text; one label for each species with a count such as "×3".
  - Wrong if: labels pile on each other, or the words are too small to read.
  - From: [V4.09](plans/V4.09-labels-and-plant-one.md)
- [ ] **3D window → 👁 Look → 🎬 Flyover → let all of it play (about a minute), pressing nothing.**
  - Should see: two dark bars above and below, a caption, and the hint "Press Space to pause · drag with the right button to look around". The yard grows, the seasons turn, then a caption beginning "A summer shower" with rain for about 15 seconds and water running from the downspouts, then an evening. The rain fades out; it is not cut.
  - Wrong if: the rain stops dead at the change of beat, no shower comes on the example (it has downspouts since V4.15), the rain costs so many frames that the picture stutters (2,200 streaks, never judged on a card), or the same happens with Advanced tools unticked.
  - From: [V4.16](plans/V4.16-fewer-buttons.md), [V4.15](plans/V4.15-the-house-working.md), [V4.23](plans/V4.23-where-the-features-meet.md), [V4.18](plans/V4.18-the-flyover-presents.md)
  - Since V5.13 (F434, F452, F470) the shower is another one: 19,800 drops at three depths, a sky that closes, wet ground; and the camera goes round the garden and not round the lot, and to where the roof's water is seen while it rains. So the stutter to watch for is this shower's.
- [ ] **During the Flyover: click in the picture → press Space → press Space again → drag with the right button → press Esc. Then start it again and close the 3D window while it plays, and open the window again.**
  - Should see: Space holds the picture and the months, and Space again goes on; a right drag takes the camera and the orbit picks up again a few seconds later; Esc ends it and the strip comes back (the button "Leave the Flyover (Esc)" does the same). After closing mid-Flyover the window opens again as normal.
  - Wrong if: Space or Esc does nothing after a click in the picture (the key has to travel from Qt's web view to the page, which was never tried on a desktop), or the reopened window is frozen.
  - From: [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md), [V4.03](plans/V4.03-the-three-doors-built.md), [V4.23](plans/V4.23-where-the-features-meet.md)
  - Since V5.13 (F452) Esc also gives back the year, the season and the hour the Flyover was started from. Held with Space first, the picture stays at the moment you held it.
- [ ] **3D window → 👁 Look → ◫ Beside the map → drag the handle between the map and the 3D → edit something on the map → click ⧉, then ◫ again, then ✕.**
  - Should see: the 3D, with its doors, to the right of the map and still drawing. The map keeps its centre and zoom. An edit on the map shows in the 3D. Narrow, the doors shrink to their signs and tools go under ». ⧉ puts it back in a window the size it was; ✕ closes it.
  - Wrong if: the moved picture is black or frozen (the one thing the container could not show), the strip's buttons are cut off with no », or ◫ still shows while the view is already beside the map.
  - From: [V4.04](plans/V4.04-beside-the-map.md), [V4.02](plans/V4.02-three-doors.md)
- [ ] **On Windows, and on the Mac if you have one, the newest pre-release, internet on → open the example yard → open the 3D window and wait a minute → click a few plants in turn so their cards open → close the app → search `site-and-pattern-debug.log` in your home folder for `csp:`.**
  - Should see: the 3D drawing as before, each card opening, and a photograph on the cards that have one (they fill in over the first minute); no line containing `csp:` (no release before V4.44 wrote one, and the file's lines carry a time but no date). Since V4.44 the 3D may load nothing from outside the app at all.
  - Wrong if: the window stays on "3D view — loading…" or says "3D viewer couldn't start" (the policy refused one of its own scripts: send the `csp:` lines), no card ever shows a photograph, the line over the picture says "3D viewer error", or any `csp:` line appears. If the window offers "Try the graphics card anyway", that button must still restart the app as before.
  - From: [V4.44](plans/V4.44-a-policy-for-the-pages.md) (F388)
- [ ] **Example yard → 3D window → Season: Winter → look from the street and from the house for half a minute → Ctrl+Shift+F for the frame rate.**
  - Should see: snow falling near you, among the plants and far off over the street, softly and at an easy pace, and a picture that keeps moving.
  - Wrong if: it looks like dots on the glass, falls like rain, or the frame rate drops by more than a third against Summer (28,400 flakes, never drawn on a card).
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F434)
- [ ] **3D window → put the pointer on a plant at the back of the yard → turn the wheel toward it, then away.**
  - Should see: the picture going to that plant, and back out.
  - Wrong if: it goes to the middle of the yard, jumps, or ends under the ground or inside the house. Try it with a trackpad's two fingers as well.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F439)
- [ ] **Your own yard → 3D window → 👁 Look → 🎬 Flyover → one whole turn round the yard.**
  - Should see: it begins close to the garden you see most of and stays there while it grows; goes up and over the roofs as the seasons turn; stands where most of your downspouts' water is seen for the shower, with a few words for each; and is at the garden on the other side of the house for the evening.
  - Wrong if: it hurries, it makes you giddy (over the roofs is the quickest part, about 15 m in a second), it goes through a roof, or it spends its time on one. The pace was judged from pictures, never from watching it move.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F452, F470)
- [ ] **Your own yard → 3D window → 👁 Look → 🎬 Flyover → read the words at the foot of the picture as the years and the seasons go by.**
  - Should see: "Year 3" come up at the moment the garden becomes the third summer's, and the same for each of the nine years (1 to 5, 7, 10, 15 and 20), each season, the shower and the evening.
  - Wrong if: the words change while the old picture still stands, or stay behind a new one, by more than a blink. Measured here without a graphics card, where they were up to four seconds late.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F482)

### The moment: the lists, ⚙ and 🌼 In this garden

- [ ] **3D window → ⚙ → look at the marks under the Year, Time of year and Time of day sliders → drag each slowly from end to end.**
  - Should see: ticks under each slider with words where they fit (Year: "grown" at the right end and the years 1, 3, 5 and 10 in the left half; Time of day: sunrise, noon and sunset for the month shown), a readout over the handle while you drag, and the summer months taking more of the Time of year slider than winter.
  - Wrong if: the ticks do not line up with where the handle stops, words overlap, or the wider summer feels wrong in the hand.
  - From: [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md), [V4.11](plans/V4.11-time-where-things-happen.md)
- [ ] **3D window → ⚙ → step the Year slider from 1 to 3 to 5 and watch the plants.**
  - Should see: each plant growing to its new size over about half a second, easing out, in place.
  - Wrong if: plants jump, shrink first, or (in a tight drift of one kind) leaves visibly slide toward a neighbour's base while growing.
  - From: [V4.12](plans/V4.12-the-plants-grow.md)
- [ ] **3D window → 🌼 In this garden → hover a plant's name, then a creature's name → click two different months on the twelve bars at the drawer's head.**
  - Should see: hovering lights that kind's plants with rings, with no stall; a clicked month is ringed and named at once, the lists below dim until the new month arrives (about a tenth of a second on the example) and the window's Season list moves to that month.
  - Wrong if: last month's list sits undimmed under the new month's name, the lists stay dimmed for good, or hovering a kind with many plants freezes the picture.
  - From: [V4.06](plans/V4.06-in-this-garden.md), [V4.08](plans/V4.08-a-month-you-can-open.md), [V4.05](plans/V4.05-the-list-and-the-month.md)
- [ ] **Open the example yard (Help → Open the Example Design) → open the 3D window → click a bee → on its card click June in the row of months.**
  - Should see: the garden goes to June: the picture, the Season list and the drawer all say June, and the card stays open.
  - Wrong if: the month button looks pressed but the picture stays where it was. This round trip was tested with the page clicking itself, never with a mouse.
  - From: [V4.08](plans/V4.08-a-month-you-can-open.md)
- [ ] **3D window → 🌼 In this garden → click a bee's name → on its card click a month of its season in which the drawer says "nothing here feeds it then" → on the drawer's line "Planted, these would:" click Plant one → click the ground → look at the map → Edit → Undo.**
  - Should see: the window goes to 🚶 Walk with 🌱 Plant on and says "Click the ground to plant" and the plant's name; the click plants it; it is on the map; Undo takes it away.
  - Wrong if: Plant one does nothing, the trowel holds some other plant, or the new plant is in the 3D and not on the map. If no month says so for any bee in the example, write that here: the line cannot be checked on it.
  - From: [V4.09](plans/V4.09-labels-and-plant-one.md)

- [ ] **Open the example park → open the 3D window (the top of this file says how) → as soon as the picture appears, turn the camera with the mouse for two seconds → then ⚙ → step the Year slider right: 7, 10, 15, 20 → then back to 10.**
  - Should see: each step answering in about a third of a second (before V4.38 about three quarters of a second from 10 on), a year shown a moment before answering sooner still, and the picture and the cards the same as before. Turning the camera in the first seconds stays smooth: half a second after the picture appears the window works the years ahead for about a second, in pieces of a hundredth of a second each.
  - Wrong if: the camera stutters or catches in those first seconds, a step from 10 to 15 takes as long as the window took to open, or anything in the picture, the 🌼 drawer or a card differs from what the same year showed before.
  - From: [V4.38](plans/V4.38-the-planner-sees-the-lot.md#f340--the-3d-slider-on-a-big-design) (F340)
- [ ] **Open the example park → open the 3D window → click a plant so its card opens → scroll the card to "size over time" (rows yr 1, yr 5, yr 15, yr 25) → ⚙ → with the card open, step the Year slider to 15, then 1, then 7, then back to 5.**
  - Should see: the row of the year shown in pale yellow, its bar too: yr 5 at the opening, then yr 15, then yr 1, no row at 7 (it has none), and yr 5 again. The card stays open where you scrolled it. Each step answers sooner than in V4.44 (in the build container, 0.12 to 0.17 s a step against 0.33 to 0.38 s), and the picture, the creatures, the 🌼 drawer and the card say what the same year said before.
  - Wrong if: the yellow row stays on the year the card was opened at (the card is no longer sent again at each year, so the viewer has to mark it), the card closes or jumps to its top at a step, or a step is no quicker.
  - From: [V4.45](plans/V4.45-a-push-that-asks-once.md) (F383)

- [ ] **Example yard → 3D window → 👁 Look → ⚙ → untick *Shown* beside *Insects* → 🚶 Walk → 🌼 In this garden → close the app, open it again and look behind ⚙.**
  - Should see: every bee, butterfly, moth, fly and beetle gone at once, and the birds still there; the drawer saying that insects are switched off; the box still unticked the next time.
  - Wrong if: one stays in the air, a bird goes with them, or the picture catches for more than a blink as you tick it.
  - From: [V5.22](plans/V5.22-gravel-and-what-a-path-costs.md) (F535)
- [ ] **Second example park → 3D window → 🐝 Fly → 💡 *All flowers lit* → *One of each kind lit*, then *No flowers lit*, then *One of each kind lit* again → W → F → close the app, open it again and fly.**
  - Should see: a belt of glowing orbs over the beds; then one orb on each kind of flower; then none, with the flowers themselves in plain sight. W flies at once without a click on the picture first, F flies to the next lit one, and its orb dims when you get there. The next time it is still *One of each kind lit*.
  - Wrong if: a light moves from flower to flower as you fly, two of one kind are lit, W does nothing until you click, or the glow is so strong or so faint on your screen that you cannot tell a lit flower from the rest.
  - From: [V5.27](plans/V5.27-which-flowers-are-lit.md) (F565)
- [ ] **Same row, on Windows at the display scaling you use → read the words under the three sliders; then 🌼 → look at the photographs of the animals.**
  - Should see: each word whole (*grown*, *sunrise*, *noon*), and each photograph a small square beside its name.
  - Wrong if: the feet of the words are cut off, or a photograph fills the drawer. Both were so here until V5.22.
  - From: [V5.22](plans/V5.22-gravel-and-what-a-path-costs.md) (found on the way)

- [ ] **Example yard → 3D window → 👁 Look → From the street → ⚙ → Year slowly from 1 to 5, then 25.**
  - Should see: the Blanketflowers of the front bed no wider in their first summer than one plant is, closing over the soil in the two after; by year 25 a few small young ones among them, none in the lawn, on the front walk, the sidewalk or the road.
  - Wrong if: the bed is full in its first summer, or a small young plant stands on paving or in the grass.
  - From: [V5.25](plans/V5.25-the-five-changes.md) (F556, F559)

- [ ] **Example yard → 3D window → 👁 Look → From the street → open the *When* list → ▶ Play the years. Watch it to the end without touching anything.**
  - Should see: nine summers, each for about two seconds: the plants filling in from the first to the twentieth, and a small bar at the foot of the picture with the year and nine dots. At the end it stands at the twentieth summer, and so does the *When* list.
  - Wrong if: plants come up plain and then change into their photographs, a year jumps in place of growing, a step takes longer than about three seconds on your laptop (write down how long), or the picture catches.
  - From: [V5.43](plans/V5.43-the-years-and-the-seasons-pass.md) (F284)
- [ ] **The same yard → From the house → *Season* → ▶ Play the seasons → while it plays turn the view with the mouse, then press Space, then Space again, then Esc.**
  - Should see: one month melting into the next, snow coming in November and going in April. Space holds it at the month you see and goes on with it, Esc ends it there, and the lists say that month.
  - Wrong if: you see the yard twice, one over the other, for as long as you turn the view; a flash of white or black between two months; or Space stops the animals in place of the play.
  - From: [V5.43](plans/V5.43-the-years-and-the-seasons-pass.md) (F284)
- [ ] **🚶 Walk → walk along a bed while the years play → 🌱 Plant. And the same beside the map (Look's ◫).**
  - Should see: you walk on through the years; it holds as soon as you take up the trowel; beside the map the two are under the button that says the moment.
  - Wrong if: the walk stops or jumps at a step, or a plant goes in at another year than the one you saw.
  - From: [V5.43](plans/V5.43-the-years-and-the-seasons-pass.md) (F284)
- [ ] **Roll the wheel over the closed *When* list, and go through it with the arrow keys.**
  - Should see: it goes from stop to stop, and stays at the last.
  - Wrong if: it begins to play.
  - From: [V5.43](plans/V5.43-the-years-and-the-seasons-pass.md) (F284)

### The Walk door

- [ ] **3D window → 🚶 Walk → click in the picture → walk with W A S D or the arrow keys in every direction, in circles, and with Shift held.**
  - Should see: the gardener facing the way he walks in every direction (you reported him "facing backwards" on 17 December; V4.29 fixed the turn). His feet keep pace with the ground and do not slide. About three steps a second looks like a brisk walk; Shift is a run. Standing, he breathes and looks about. (He is another man since V4.98, who takes a little over two steps a second: *The person, and a bench to sit on*, below.)
  - Wrong if: he faces the wrong way when walking east or west, his feet skate, or the walk looks hurried at your frame rate.
  - From: [V4.14](plans/V4.14-a-gardener-in-the-garden.md), [V4.29](plans/V4.29-benches-a-fire-ring-and-the-walkers-way.md)
- [ ] **🚶 Walk → walk into a fence, a hedge and a house wall, then keep walking out past the edge of the lot.**
  - Should see: fences, walls and hedges stop him. Past the stage's edge a held key slows and he is drawn back; he never ends up far out on the pale ground (a quiet lawn since V4.97). He starts where a neighbour would stand, not inside a hedge or a trunk.
  - Wrong if: he walks through a fence or hedge, or sticks to a wall and cannot leave it.
  - From: [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md)
  - Since V5.13 (F445) a fence opens when he keeps walking at it for about half a second, and the window says so once. A wall, a hedge and a house still stop him.
- [ ] **🚶 Walk → walk slowly through a bed of wildflowers with insects on them.**
  - Should see: soft plants tipping away from his legs and springing back upright after he passes; woody plants barely moving; an insect resting within about a metre lifting off, staying up while he is near, then settling on the same flower.
  - Wrong if: a plant stays bent, an insect drifts away and never comes back, or the first step after the picture changes stalls the window (the lean indexes every plant once a scene).
  - From: [V4.14](plans/V4.14-a-gardener-in-the-garden.md)
- [ ] **🚶 Walk → 🥅 Net → look at the net as he walks → swing at an insect within a few steps (click) → swing with none near.**
  - Should see: a 40 cm hoop with a deep bag of fine mesh in his right glove, the bag hanging down. A swing catches the nearest insect within 5 m, never a bird, and a line in the 3D window says what was caught. A miss says "Nothing within 5 m" and names the nearest insect, how far and which way.
  - Wrong if: the mesh shimmers or crawls as he moves, a miss says nothing in the 3D window, or 5 m feels too short or too long with a mouse and a moving insect (say which).
  - From: [V4.13](plans/V4.13-a-net-and-a-journal.md), [V4.01](plans/V4.01-what-feels-broken.md)
- [ ] **🚶 Walk → after a catch, click 📓 Field journal (internet on at least once before, so photographs have been fetched).**
  - Should see: a drawer headed with how many creatures were met and how many caught, the caught ones first, each row with a photograph where one exists.
  - Wrong if: every row shows only its group's sign when photographs show elsewhere in the app, or the catch you just made is missing.
  - From: [V4.13](plans/V4.13-a-net-and-a-journal.md)
- [ ] **🚶 Walk → 🌱 Plant (with a plant chosen on Placement → Plants) → click the ground → ✖ Remove → click a plant → in the main window, Edit → Undo twice.**
  - Should see: the plant appears in the 3D and on the map; Remove takes the clicked plant out; each Undo reverses one of the two.
  - Wrong if: the map and the 3D disagree after an undo.
  - From: [V4.03](plans/V4.03-the-three-doors-built.md)
- [ ] **🚶 Walk or 🐝 Fly → click in the picture → press Esc.**
  - Should see: back in 👁 Look, the camera easing back to the overview.
  - Wrong if: nothing happens until you click a door by hand.
  - From: [V4.03](plans/V4.03-the-three-doors-built.md), [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md)

- [ ] **Open the example yard → open the 3D window → 🚶 Walk → walk a few steps with W, stop, then right-drag to turn the view until you see his face.**
  - Should see: a person. A body that narrows at the waist and widens at the shoulders, trousers that taper to the boots with a knee that bends as one leg (no gap of daylight at the knee or elbow), a face under the straw hat with eyes, brows, a nose and a mouth, gloved hands with fingers, a shirt with buttons and a pocket, and his shadow on the ground under him.
  - Wrong if: any part is missing or black, the eyes are white rings with no iris, the hat covers his eyes from a level view, the shoulders stand up as two square pads, there is no shadow under him, or the picture stutters when he first appears and did not before.
  - From: [V4.34](plans/V4.34-closer-to-life.md)
- [ ] **A yard with a fence all the way round the back → 3D window → 🚶 Walk → walk from the street along the house to the fence and keep the key held.**
  - Should see: he stops at the fence, and about half a second later goes through and stands in the back yard; the window says once that a fence opens as a gate would.
  - Wrong if: he sticks in the boards, goes through a wall or a hedge, or the half second reads as a fault and not as a gate.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F445)
- [ ] **Open the example yard → 3D window → 🚶 Walk → ✖ Remove → move the pointer slowly over the front bed, then press a low plant that stands before a tall one.**
  - Should see: a red ring that goes from plant to plant with the pointer, always at the foot of the one the label names, and that plant gone when you press. On the old spruce nothing goes, and a line at the foot of the picture says it was here before the design. Ctrl+Z in the main window brings the plant back.
  - Wrong if: the ring trails behind the pointer or stands at another plant than the label names, or the plant that goes is not the one you pressed (until V5.13 it was mostly the one behind).
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F514)
- [ ] **Open the example yard → 3D window → 🚶 Walk → When: Twentieth summer → ✖ Remove → press the small Blanketflowers along the edge of the front bed.**
  - Should see: no red ring at one that came up by itself, and a line at the foot of the picture that says so. Nothing goes. One that was planted has the ring, and goes.
  - Wrong if: a plant goes that is not the one you pressed, or nothing goes and nothing is said.
  - From: [V5.25](plans/V5.25-the-five-changes.md) (F560)

### The wild landscapes (V5.14)

Start screen → **Learn** → **Walk a wild landscape** → one of the seven. Each opens in the
3D window on foot, in June. Compare with [the sheet](plans/V5.14/before-and-after.jpg),
which was drawn without a graphics card.

- [ ] **Aspen Parkland → walk in a slow circle through the grass, then stop and turn right round.**
  - Should see: grass to the shin that stands and moves a little, the walk's own plants clear of it, and past the fence low swells with groves of aspen fading into the haze.
  - Wrong if: the grass crawls, swims or jumps as you walk; a ring where it changes in height or colour goes along with you; or a line runs all round where the grass stops and the land goes on.
  - From: [V5.14](plans/V5.14-the-ground-of-a-wild-landscape.md)
- [ ] **Boreal Mixedwood, then Subalpine / Montane → look down under the trees, then between the trunks at what is behind them.**
  - Should see: old leaves and needles thickest under the crowns and thinning into the green, moss here and there, and more wood behind on every side.
  - Wrong if: the leaves or the moss lie like a rug with an edge, or the trees behind turn to face you, flicker, or stand off the ground.
  - From: [V5.14](plans/V5.14-the-ground-of-a-wild-landscape.md)
- [ ] **Riparian Streamside, then Wet Meadow → walk north to the water.**
  - Should see: a stream past the poplars that bends away into the haze both ways, stones along it and tall grass over its edge; in the wet meadow small dark pools among the sedges.
  - Wrong if: the water shows as a flat strip in front of the hills, or grass stands in it.
  - From: [V5.14](plans/V5.14-the-ground-of-a-wild-landscape.md)
- [ ] **Any of them → Season to April, October and January.**
  - Should see: straw in October and April with bare trees behind, and in January snow to the horizon with the tops of the grass through it.
  - Wrong if: a brown or green hoop is left round the snow, or the trees behind keep their leaves when the walk's own have dropped them.
  - From: [V5.14](plans/V5.14-the-ground-of-a-wild-landscape.md)
- [ ] **Any of them → press Ctrl+Shift+F, walk about, and send a screenshot of the box.**
  - Should see: about as many frames a second as in the example yard.
  - Wrong if: it is under 25, or the picture stutters each time you turn. No session has had a graphics card to count on.
  - From: [V5.14](plans/V5.14-the-ground-of-a-wild-landscape.md)
- [ ] **Fescue Foothills and Subalpine / Montane → is that the country as you know it?**
  - Should see: hills of up to fourteen metres with aspen in the low places, and slopes of pine, spruce and fir.
  - Wrong if: the hills, how far off they stand or the colour of the grass are not Alberta's. Which one, and what it should be, is the finding.
  - From: [V5.14](plans/V5.14-the-ground-of-a-wild-landscape.md)
- [ ] **Fescue Foothills → walk up to the blue-green tufts, then past them; then Season to August.**
  - Should see: balls of thread-fine blades with thin heads over them, purple or pale green in June and straw in August. Compare with [the sheet](plans/V5.15/_grasses.jpg).
  - Wrong if: the heads sparkle or crawl as you walk, a tuft jumps at about five metres, or any is still a broad green strap with a cream card on it.
  - From: [V5.15](plans/V5.15-the-plants-of-the-wild-landscapes.md)
- [ ] **Subalpine / Montane → find the two low mats (white flowers and yellow), and stand over them; then Season to August.**
  - Should see: small leathery leaves close to the ground, and in August each flower turned to a ball of silk. Compare with [the sheet](plans/V5.15/_flowers.jpg).
  - Wrong if: the silk is white blocks or spikes, or a mat's leaves sparkle.
  - From: [V5.15](plans/V5.15-the-plants-of-the-wild-landscapes.md)
- [ ] **Subalpine / Montane → stand among the tall trees in the middle, look up, then back away to the edge.**
  - Should see: four pines with bare, scaly, tan trunks and narrow yellow-green tops, two broad dark Douglas firs with limbs nearly to the ground, and spruces bluer than either. Compare with [the sheet](plans/V5.16/the-walks.jpg).
  - Wrong if: a trunk is square or sawn off, the needles shimmer as you walk, or the pines look brown beside the spruces.
  - From: [V5.16](plans/V5.16-the-mountains-conifers-and-the-walks-shrubs.md)
- [ ] **Wet Meadow → the two low bushes seven metres west of where you begin; then Mixedgrass Prairie → the grey bush a dozen metres north-west. Season to August, then January.**
  - Should see: round scalloped leaves with stubby cones among them, brown cones on bare twigs in January; and a silver dome with thin yellow wands over it in August.
  - Wrong if: either is a few thick bare sticks, or the wands hang in the air.
  - From: [V5.16](plans/V5.16-the-mountains-conifers-and-the-walks-shrubs.md)
- [ ] **Do the Lodgepole Pine and the Douglas Fir look like the ones you know from the mountains?** Say what is off: the shape, the green, how high the trunk is bare.
  - Should see: a lodgepole, and a Douglas fir.
  - Wrong if: you would not have named them on a trail.
  - From: [V5.16](plans/V5.16-the-mountains-conifers-and-the-walks-shrubs.md)

### The ground underfoot (V4.81)

One yard holds every ground there is, with a street (and since V5.37 an asphalt driveway, along its right edge):
[`walks/the-ground.perma.geojson`](walks/the-ground.perma.geojson). Save it to your
computer, then File → Open… → Browse… → choose it → View → 3D Preview… → ⚙ → Detail:
Lifelike → 🚶 Walk. In a yard of your own the street is drawn once Plan My Yard
has been told which side it is on (*Is this a front yard or a back yard?*).

- [ ] **In that yard → look down at the lawn, then walk slowly across it with your eyes on a spot three to five metres ahead.**
  - Should see: single blades at your feet, some lit and some in shade, and an even green lawn farther off with slow patches in it. Compare with [the sheet](plans/V4.81/near.jpg).
  - Wrong if: the blades shimmer or crawl as you walk, a ring of a different brightness goes along with you where near gives way to far, or from above the lawn shows a grid of one-metre squares.
  - From: [V4.81](plans/V4.81-lawn-beds-and-road.md)
- [ ] **Same walk → stop at the edge of a bed on the left, then of the flagstone path, and look down.**
  - Should see: grass hanging over the edge with a dark line under it, crumbs and small clods in the bed, and the joints between the path's stones.
  - Wrong if: the grass floats clear of the edge or stands in the middle of a path, the soil looks like a flat board with a picture of soil on it (the near detail is not running), or the edge flickers.
  - From: [V4.81](plans/V4.81-lawn-beds-and-road.md)
- [ ] **Same walk → along the strips on the right: pavers and a deck by the house, gravel, wood chips, stepping stones, concrete, and a patch left wild.**
  - Should see: each told from the others at a glance, and every stepping stone whole.
  - Wrong if: one is not what it is called, or a stone is cut in half at the path's edge.
  - From: [V4.81](plans/V4.81-lawn-beds-and-road.md)
- [ ] **Same walk → turn round and go out to the street.**
  - Should see: a grey road with a concrete gutter and curb, a dark tar line or two, and a sidewalk of slabs with joints. Compare with [the sheet](plans/V4.81/street.jpg).
  - Wrong if: the street is as pale as the ground round it, the gutter is on the far side only, or its lines sparkle in the distance.
  - From: [V4.81](plans/V4.81-lawn-beds-and-road.md)
- [ ] **A yard of your own → Placement → Yard → Beds and ground → Bed → Covered with: Gravel → draw one beside an ordinary bed and a gravel path → put a few plants in each → 3D → 🚶 Walk.**
  - Should see: the gravel bed of the same pale stone as the path, with the plants standing in it; the ordinary bed dark soil.
  - Wrong if: you would take the gravel bed for a patio or for bare soil, or the plants look set down on it and not growing out of it.
  - From: [V5.22](plans/V5.22-gravel-and-what-a-path-costs.md) (F526)
- [ ] **Same yard → Season: April, July, October, January in turn.**
  - Should see: straw with a little green in it, green, a mossy olive, and snow.
  - Wrong if: a month looks the wrong colour beside your own lawn in that month. Say which: the colours come from a few photographs, none of them of an Edmonton lawn through a year.
  - From: [V4.81](plans/V4.81-lawn-beds-and-road.md)
- [ ] **Close the app, open that yard and count how long the 3D window takes to show it; then Ctrl+Shift+F for the frame-rate readout, and look at your feet and then across the yard, first at Balanced and then at Lifelike.**
  - Should see: at most a second longer to open than V4.79 took, once each time the app runs, and a frame rate near what it was. Drawn in software it was 2.5 s longer, and a yard with nothing in it took nearly three times as long a frame.
  - Wrong if: it is several seconds slower to open, or walking stutters while you look down. "Plainer ground" in the readout or in the line at the bottom of the picture means your card could not keep up: send a screenshot of the readout, which names the card.
  - From: [V4.81](plans/V4.81-lawn-beds-and-road.md)

### The things in a yard (V5.12)

One yard holds one of everything on the Yard list:
[`walks/the-yards-things.perma.geojson`](walks/the-yards-things.perma.geojson). Save it to your
computer, then File → Open… → Browse… → choose it → View → 3D Preview… → ⚙ → Detail:
Lifelike → 🚶 Walk. A flagstone path runs from the street to the door. Along its left: a stone wall, a
tree, a bee log and a patch of bare ground, a bee hotel, a pond, a mulched bed, a bench, the deck, and
beyond them a hedge, wild ground, a brush pile and a snag. Along its right: a native lawn, a rock garden,
a rain garden with a swale running into it, a bed, a fire ring, a patio, a compost bin and a shed, with
the downspout and the rain barrel at the corner of the house. At the right edge, since V5.37, a garage and its
concrete driveway, and since V5.40 a concrete walk round it. Since V5.42 the deck stands four steps up.

- [ ] **Walk up the path and round each side, and stop two steps from each thing.**
  - Should see: each of them the thing it is, without having to think. Compare with [the sheet](plans/V5.12/the-things.jpg).
  - Wrong if: you have to ask what one is, or one is at once a drawing: say which, and what gives it away. That is worth more than anything measured here. The marks two readers gave each are [in the plan](plans/V5.12-the-yards-things-made-real.md#how-it-was-judged).
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **Go right up to the bench, the fire ring, the rain barrel and the tap on the house, and turn the view round each.**
  - Should see: grain and knots in the wood, rust that is not one brown, bands and brass with the sky in them, screws and joints, and dark in the corners.
  - Wrong if: one is flat colour with no grain (its pictures did not come), black, or shines like plastic; or its edges crawl as you move.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **Stand on the lawn and look at your feet, then three to six metres ahead, then walk slowly with your eyes on one spot.**
  - Should see: blades that stand up round your feet, tufts beyond them, and an even green farther off, one going into the next. Longer grass at the foot of the bench, the fence and the tree, and a low cut edge where a bed meets the lawn.
  - Wrong if: a ring goes along with you, blades jump up or sink as you come, the tufts slide over the ground like a loose carpet, or the lawn gets darker or paler as you walk away from it.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **The native lawn at the front right and the wild ground at the left: from the path, from right beside them, and then 👁 Look → From above.**
  - Should see: bunches of standing grass, fine at their tops, ankle-high in the one and near knee-high in the other; from above a patch of rougher ground with no rows in it.
  - Wrong if: you can see that the grass is on flat cards (straight strips, or ones that turn with you), or it flickers. On a graphics card its edges should be soft; drawn without one they are fine dots.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **Walk straight through the rain garden, along the swale, over the rock garden, and onto the deck.**
  - Should see: the ground going down, and up, and he with it; one step up onto the boards.
  - Since V5.42 that deck stands four steps up: he goes up it by its stairs, from the path.
  - Wrong if: he wades or floats, a thin bright line runs along the lip of a dip, or lawn comes up through the middle of one.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **Same walk → Season: October, January, April.**
  - Should see: leaves lying where they fell, down in the rain garden's dip and over the beds, and bleaching grass; snow on whatever faces the sky, a cap on the barrel and the bee hotel's roof, a swept doorstep, the tops of the wild grass through the snow; in April grass like straw.
  - Wrong if: a bare band crosses a bed in October or the leaves lie flat over a dip like a lid; snow hangs in the air, lies inside the shed or covers the doorstep; or a thing stands in a hole in the snow.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **Look up at the house: the roof, the wall, a window, the eavestrough. Then walk round it.**
  - Should see: shingles in courses, lapped boards down to a strip of concrete, glass with the sky and trees in it and now and then a blind or a curtain, a trough with a lip.
  - Wrong if: the boards or the shingles crawl into moving stripes from across the street, or a window is black.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **Ctrl+Shift+F → read the frame rate in this yard, in your own, and in the example park, standing on the lawn and then walking; first at Balanced and then at Lifelike.**
  - Should see: near what V5.11 gave you. Drawn in software here a frame takes a fifth longer in a yard, a third in the park, and half in a yard of many heaped beds.
  - Wrong if: it is clearly lower, or the readout says "plainer shadows" or "plainer ground" where it did not before. Send a screenshot of the box, which names the card.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **In a yard of your own: draw a pond with six or seven clicks, and a bed with four square corners → 3D.**
  - Should see: the pond with a smooth shore and the bed with its corners. On the map both are as you clicked them, and no area in the app has changed.
  - Wrong if: a bed you meant square is rounded, a corner that lay against a path has come away from it, or a figure for an area is another than in V5.11.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)
- [ ] **Do the bench, the fire ring, the deck and the snag look like the ones you know?** Say what is off: the size, the colour of the wood, how it is put together.
  - Should see: a park bench of slats on iron ends, a steel ring with a grate on a post, a deck one step up, a dead trunk that has lost its bark.
  - Since V5.42 the deck is four steps up, with posts, stairs and a railing.
  - Wrong if: you would not have one like it in Edmonton.
  - From: [V5.12](plans/V5.12-the-yards-things-made-real.md) (F431)

### Fruit trees, a pergola and a cabana (V5.21)

They are in the yard of one of everything (above): an apple at the left as you come in from the street, the
pergola past the snag at the left of the house, the cabana at its right. Or put them in your own: Placement → Yard → *Around the yard* → *Fruit
tree*, *Pergola* or *Cabana* → *Place on the map* → click the lawn → Esc → R turns it → Design → Overview →
*See it in 3D*.

- [ ] **Place an apple, a pear, a plum and a cherry → 3D → *When: Fully grown* → Season: May, July, September, October, January.**
  - Should see: four trees you could tell apart: white or blush blossom in May before the leaves are out full, fruit of its own size and colour late in summer, the pear orange in October, and in January four different shapes of bare wood.
  - Wrong if: you would not know which is which with the names covered, a fruit is too large or too many hang, or the leaves look cut out of paper.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F527)
- [ ] **Same trees → *When: First summer*, *Third summer*, *Fifth summer*.**
  - Should see: a whip a metre or so tall, then a small tree, then one that bears its first fruit.
  - Wrong if: a fruit hangs on a whip, or the tree is full grown at once.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F527)
- [ ] **🚶 Walk → under the pergola and look up; then up onto the cabana's floor, and click its bench.**
  - Should see: rafters and laths with the sky between, and their stripes on the ground. In the cabana boards on three sides, light through the gaps, and the yard before you when he sits.
  - Wrong if: he walks through a wall or a post, the picture goes behind the boards while he sits, or grass or snow stands inside.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F528)
- [ ] **Would you have such a pergola and such a cabana in Edmonton?** Say what is off: the thickness of the posts, the roof, the wood.
  - Should see: cedar, 14 cm posts, a standing-seam steel roof on the cabana.
  - Wrong if: it looks like a toy, or like a picnic shelter.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F528)
- [ ] **On the map: put a bench and a cabana down, press Esc, then click a plant and press Esc again.**
  - Should see: the bench's back and the cabana's three walls as heavier lines, still heavier at the end.
  - Wrong if: every line is as thin as the others, and nothing says which way it faces.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F531)

### A swale, a rain garden and a footbridge (V5.21)

Placement → Yard → *Water* → *Rain garden* → draw one on the lawn → *Swale*, width 2 → click three or four points, the last one inside
the rain garden (a double-click ends it) → *Beds and ground* → *Deck*, *Place it as: Rectangle*, 5 by 1.5 → *Draw on the map* → R turns
it 15° at a time → click it across the swale → Esc. The second example park has all three as well.

- [ ] **On the map, as above, zoomed in and out, and with *Satellite* on.**
  - Should see: a pale blue channel as wide as you typed, stones along its middle, short ticks along its edges pointing in, and the same ticks inside the rain garden. Open where it runs into the rain garden.
  - Wrong if: it reads as a road or a river of water, or you would not guess that the ground goes down there.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F529)
- [ ] **The same in 3D, from the street and then 🚶 Walk along it and over the deck.**
  - Should see: a dry stream of cobbles with boulders at its sides, grass or soil going down to it, and a level footbridge with a kerb along each side. In January the stones under snow and the dip still there.
  - Wrong if: the deck sags or floats, he drops through it, grass grows out of the stones, or they look poured rather than set.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F529)
- [ ] **File → Print that yard: the plan with its key, and the rain garden's own page.**
  - Should see: *Swale*, *Rain garden* and *Deck* in the key with their sizes, the deck over the swale, and the ticks on paper.
  - Wrong if: the ticks run together into a grey edge, or the deck is hidden under the lawn.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F529)

### The second example park (V5.21)

Start screen → Learn → *Look at a second example park* → Design → Overview → *See it in 3D*, near its foot. What was asked of it and
what it became is in [THE_SECOND_PARK.md](THE_SECOND_PARK.md).

- [ ] **From the street, as it opens; then *From above*; then 🚶 Walk → the gravel path east past the fire, over both footbridges.**
  - Should see: from the street a pergola among young fruit trees; from above the five raised beds by the sidewalk and fifteen flat ones; on the walk a stony swale going under each bridge and a planted rain garden between them.
  - Wrong if: you would not guess where the water runs, a bridge floats or sinks, or the flat beds look like holes or like tiles.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F530)
- [ ] **From above; then 🚶 Walk → to the fire, and in under the pergola.**
  - Should see: gravel wherever you walk but on the two footbridges, the fire circle running into the paths with no line between, and a gravel floor under the pergola.
  - Wrong if: a floor is still stone slabs, the circle is a shade of its own beside the paths, or something else in the park is hard ground to you and should go. Say what.
  - From: [V5.22](plans/V5.22-gravel-and-what-a-path-costs.md) (F537)
- [ ] **From above; then 🚶 Walk → along the ring path south of the fire, between the rows of beds.** (V5.23: twenty-seven beds in the ground now, where the line above says fifteen.)
  - Should see: five raised beds near the sidewalk with room round them, and beside them close rows of beds in the ground, half a metre apart, with every ring path and garden path open.
  - Wrong if: a bed lies across a way you would walk, or the beds stand closer or wider apart than you meant. Say how far.
  - From: [V5.23](plans/V5.23-the-second-parks-beds-closer.md) (F538)
- [ ] **When: Twentieth summer → *From above*; then 🚶 Walk → to the fire circle, and look over at the pergola.** (V5.26: the fruit trees stand elsewhere than the lines above and below were written for.)
  - Should see: the pergola by itself in the middle of its lawn, a tree at three of the lawn's corners and three more behind it, and open grass between the pergola and the fire.
  - Wrong if: a crown hangs over the pergola or leans toward the fire, or the orchard looks scattered to you and not planted. Say which tree. Or, after *Reset view*, lines fan out over the far ground behind the trees (F563).
  - From: [V5.26](plans/V5.26-fruit-trees-away-from-the-fire.md) (F561, F563)
- [ ] **Season: Spring, then Fall → look at the orchard.**
  - Should see: white and blush blossom in May; in September fruit, and the leaves turning.
  - Wrong if: it is a cloud of one white, or all six trees look alike.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F527, F530)
- [ ] **Is this the park you meant?** The poplar went to the north end, for its crown would have covered every fruit tree; the pergola was taken and not the cabana; the rain garden is 23 m².
  - Should see: nothing you asked for missing, and nothing you did not ask for changed.
  - Wrong if: you would have put any of it elsewhere. Say where.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F530)
- [ ] **On its map: press in the crown of one of the ravine's trees and drag. Then click a tree, and drag it.**
  - Should see: the first drag moves the map; the click draws a yellow ring round the tree, and then a drag moves the tree. Esc puts it down.
  - Wrong if: a tree goes along when you meant the map, or you cannot find out how to move one.
  - From: [V5.21](plans/V5.21-a-second-park.md) (F532)

### The elms and the oak (V5.02)

The example park: start screen → Learn → Look at an example park → View → 3D Preview… →
⚙ → Detail: Lifelike. The larger elm stands by the road on its south-west side, the other in
the wood north-east of the paths, and the bur oak by the road, slim, some fifteen metres from the first
elm. Each is as tall and as wide as the City measured it.

From where Walk begins, on the sidewalk, the elm in the wood is the tall round-topped tree
ahead to the left. For the other two turn right until you look down the road: the elm is the
broad tree with the stout dark trunk just right of it, and the oak the small slim one just left
of the elm. It is some seventy metres; Shift runs.

- [ ] **🚶 Walk to the elm by the road and stand under it. Season: July, then January.**
  - Should see: one stout ridged trunk that divides at about twice your height into a few great arms, steep and arching, with fine twigs that hang from them, and a flat-topped crown over it all. Compare with [the sheet](plans/V5.02/the-park.jpg).
  - Wrong if: black poles, a limb with a sharp corner in it, an arm that starts beside the trunk and not in it, dark rings round the trunk, or leaves that flicker as you walk.
  - From: [V5.02](plans/V5.02-the-elm-and-the-oak.md)
- [ ] **The same elm in April, close and from across the road; then May.**
  - Should see: in April a russet haze over the bare crown, and close by small rust-red bunches along the twigs; in May bunches of pale green winged seeds among the first small leaves.
  - Wrong if: bunches hang in the air off their twigs, or the crown is plain grey from across the road.
  - From: [V5.02](plans/V5.02-the-elm-and-the-oak.md)
- [ ] **Walk to the oak by the road. Season: May, July, September, January.**
  - Should see: a slim young oak: dark lobed leaves in wheels at the ends of stout crooked twigs, yellow-green tassels in May, a few fringed acorns in September, gold and russet in fall.
  - Wrong if: it is a pole with twigs on it, its leaves are paddles with no lobes, or acorns float.
  - From: [V5.02](plans/V5.02-the-elm-and-the-oak.md)
- [ ] **Do they look like the elms and the bur oaks you know in Edmonton?** Say what is off: the shape, the bark, how high it divides, the green.
  - Should see: a street elm, and a bur oak.
  - Wrong if: you would not have named them from across the street.
  - From: [V5.02](plans/V5.02-the-elm-and-the-oak.md)

### Two cottonwoods, a willow and two maples (V5.17)

Save [`walks/the-trees-and-shrubs.perma.geojson`](walks/the-trees-and-shrubs.perma.geojson) to your
computer, then File → Open… → Browse…, choose it, View → 3D Preview… → Year: *Fully grown* → ⚙ →
Detail: Lifelike → 🚶 Walk. The big trees stand along the back of the yard.

- [ ] **The Plains Cottonwood. Season: April, June, July, January.**
  - Should see: a thick trunk in blocky ridges and leaves in clumps with sky between them; in April crimson or green catkins hung from the bare twigs; in June strings of green beads, some split and white with cotton. Compare with [the sheet](plans/V5.17/populus_deltoides.jpg).
  - Wrong if: the cotton is hard white blocks or sparkles, catkins hang in the air off their twigs, or the leaves flicker as you walk.
  - From: [V5.17](plans/V5.17-cottonwoods-a-willow-and-two-maples.md)
- [ ] **The Manitoba Maple. Season: April, May, September, January.**
  - Should see: dark red bunches on bare twigs in April if this one is a male, hanging on threads in May; if it is a female, bunches of keys that go from green to gold, and brown ones on the bare tree in January. Compare with [the sheet](plans/V5.17/acer_negundo.jpg).
  - Wrong if: the keys float, or the leaves are single paddles and not in threes and fives.
  - From: [V5.17](plans/V5.17-cottonwoods-a-willow-and-two-maples.md)
- [ ] **Do the cottonwoods, the willow and the Manitoba Maple look like the ones you know from the river valley?** Say what is off: the shape, the bark, the green, how the leaves hang.
  - Should see: trees you would name from across a field.
  - Wrong if: you would not.
  - From: [V5.17](plans/V5.17-cottonwoods-a-willow-and-two-maples.md)

### Eight shrubs of wood and mountain (V5.18)

Save [`walks/the-trees-and-shrubs.perma.geojson`](walks/the-trees-and-shrubs.perma.geojson) to your
computer, then File → Open… → Browse…, choose it, View → 3D Preview… → Year: *Fully grown* → ⚙ →
Detail: Lifelike → 🚶 Walk.

- [ ] **The Thimbleberry and the Western Mountain Ash. Season: June, August, September.**
  - Should see: hand-broad lobed leaves with crumpled white flowers, then red domes; leaves like feathers under cream domes, then scarlet and orange bunches. Compare with [the thimbleberry](plans/V5.18/rubus_parviflorus.jpg) and [the ash](plans/V5.18/sorbus_scopulina.jpg).
  - Wrong if: a flower or a bunch changes shape as you step within a metre of it, or its leaves flicker as you walk round it.
  - From: [V5.18](plans/V5.18-eight-shrubs-of-wood-and-mountain.md)
- [ ] **The Creeping Oregon Grape, looked down on from where you stand. Season: May, August, October.**
  - Should see: holly leaves lying over one another close to the ground, yellow clusters, powder-blue berries, and in October the whole patch wine-red. Compare with [the sheet](plans/V5.18/mahonia_repens.jpg).
  - Wrong if: the lawn shows through the middle of it, or its leaves smear where they lie level.
  - From: [V5.18](plans/V5.18-eight-shrubs-of-wood-and-mountain.md)
- [ ] **The Fragrant Sumac, the Alder-leaved Buckthorn and the False Box. Season: April, July, September.**
  - Should see: yellow spikes on the sumac's bare twigs in April and the whole of it scarlet in September; the buckthorn's leaves ribbed like corduroy; the False Box dark and low with a pale bright tip on every twig in June. Compare with [the sumac](plans/V5.18/rhus_aromatica.jpg), [the buckthorn](plans/V5.18/endotropis_alnifolia.jpg) and [the False Box](plans/V5.18/paxistima_myrsinites.jpg).
  - Wrong if: glossy leaves sparkle like glitter as you move, or berries hang off their twigs.
  - From: [V5.18](plans/V5.18-eight-shrubs-of-wood-and-mountain.md)

### Five grey shrubs, a yucca, a currant, a hawthorn and a willow (V5.19)

Save [`walks/the-trees-and-shrubs.perma.geojson`](walks/the-trees-and-shrubs.perma.geojson) to your
computer, then File → Open… → Browse…, choose it, View → 3D Preview… → Year: *Fully grown* → ⚙ →
Detail: Lifelike → 🚶 Walk. The Soapweed Yucca is in
[`walks/the-flowers.perma.geojson`](walks/the-flowers.perma.geojson), opened the same way.

- [ ] **Big Sagebrush, Silver Sagebrush, Rabbitbrush, Broomweed and Winterfat. Season: July, September, January.** Walk up to each until you could touch it.
  - Should see: soft greys and grey-greens, not one flat colour; pale plumes, golden heads or white cotton at the tops and not down to the ground; in January the dead flowers still standing, straw or tan. Compare with [the sagebrush](plans/V5.19/artemisia_tridentata.jpg), [the rabbitbrush](plans/V5.19/ericameria_nauseosa.jpg) and [the winterfat](plans/V5.19/krascheninnikovia_lanata.jpg).
  - Wrong if: a shrub sparkles or crawls as you walk, its cotton or plumes are smooth boards from a step or two back, or it changes colour at a certain distance.
  - From: [V5.19](plans/V5.19-the-last-eight-shrubs.md)
- [ ] **The Soapweed Yucca. Season: June, August, January.**
  - Should see: a stiff half-globe of narrow blue-green swords, a stalk of hanging cream bells in June, fat green pods in August, and green swords standing through the snow. Compare with [the sheet](plans/V5.19/yucca_glauca.jpg).
  - Wrong if: the swords are one solid ball, the bells float off the stalk, or January buries it in a white hump.
  - From: [V5.19](plans/V5.19-the-last-eight-shrubs.md)
- [ ] **The Black Hawthorn and the Golden Currant. Season: May, August, January.**
  - Should see: white clusters all over the hawthorn and golden trumpets at the currant's joints in May; black and wine-red fruit; bare grey wood with straight dark thorns in winter. Compare with [the hawthorn](plans/V5.19/crataegus_douglasii.jpg) and [the currant](plans/V5.19/ribes_aureum.jpg).
  - Wrong if: flowers or berries hang in the air off their twigs.
  - From: [V5.19](plans/V5.19-the-last-eight-shrubs.md)
- [ ] **The Meadowsweet, the Silver Buffaloberry and the Wild Clematis. Season: May, July, September, January.** The clematis is on the shrub it climbs.
  - Should see: the buffaloberry gold on bare silver twigs in May, before its leaves, and some of them red with berries in September; the meadowsweet's white spires in July, brown on bare wands in the snow; the clematis's white stars in July and its white balls of silk from September to spring. Compare with [the buffaloberry](plans/V5.19/shepherdia_argentea.jpg), [the meadowsweet](plans/V5.19/spiraea_alba.jpg) and [the clematis](plans/V5.19/clematis_ligusticifolia.jpg).
  - Wrong if: the bare buffaloberry is a haze of dark hooks from a step back, the silk looks like white crabs or stars from a few steps, or any of them changes as you walk up to it.
  - From: [V5.19](plans/V5.19-the-last-eight-shrubs.md)
- [ ] **Shrubs as they grow up. Season: July. Year: 1, then 3, then *Fully grown*.** Stand by the Big Sagebrush, the Chokecherry and the Black Hawthorn.
  - Should see: a knee-high bush the first summer, leafy nearly to the ground on a few thin stems, and the chokecherry and the sagebrush bare at the foot only when they are old. Compare with [the picture](plans/V5.19/young_shrubs.jpg).
  - Wrong if: a young one is a ball of leaves on bare legs, like a small old tree, or its stems are as thick as a thumb.
  - From: [V5.19](plans/V5.19-the-last-eight-shrubs.md)

### Trees that start small and take their time (V4.99)

The example park: start screen → Learn → Look at an example park → View → 3D Preview… →
⚙ → Detail: Lifelike. (Its two elms, its bur oak and the woods beyond it are measured ones:
they are what they are at every year.)

- [ ] **Drag Year to 1, then walk up to the newly planted trees and shrubs (🚶 Walk).**
  - Should see: trees as a nursery sells them: a thin leafy stem about as high as your chest, a spruce below your knee, shrubs of a few thin stems in no more than knee-high tufts, with no flowers on them but the cinquefoil's.
  - Wrong if: one is a tall tree in its first summer, a grown tree in miniature, a bare post, or it floats or flickers.
  - From: [V4.99](plans/V4.99-trees-at-their-own-pace.md)
- [ ] **Drag Year slowly from 1 to 20, looking at one tree; then to Fully grown.**
  - Should see: it grows a little at every step and never shrinks. At twenty a poplar stands about 12 m tall, an aspen 10, a birch 8, a spruce 6; then the full tree, which is a long way on. Compare with [the sheet](plans/V4.99/the-park.jpg).
  - Wrong if: it jumps, stands still for years, gets smaller, or the picture waits longer for a year than it did.
  - From: [V4.99](plans/V4.99-trees-at-their-own-pace.md)
- [ ] **Do the trees now grow as fast as the ones you know?** Say the tree and the year.
  - Should see: the pace of an Edmonton yard. A spruce about 6 m after twenty years, an aspen about 10, a bur oak about 4.
  - Wrong if: any one is still too quick, or is now too slow. One number for each tree is what it takes to change it.
  - From: [V4.99](plans/V4.99-trees-at-their-own-pace.md)
- [ ] **Start screen → Learn → Walk a wild landscape → any of them.**
  - Should see: the tall, long-standing woods and thickets there were.
  - Wrong if: it is a field of saplings.
  - From: [V4.99](plans/V4.99-trees-at-their-own-pace.md)

### The person, and a bench to sit on (V4.98)

The example park: start screen → Learn → Look at an example park → View → 3D Preview… →
⚙ → Detail: Lifelike → 🚶 Walk.

- [ ] **Hold W, then Shift with it; let go; turn the view round him with the right mouse button and look at his face.**
  - Should see: an older man in a straw hat, an olive jacket, jeans and green boots, who walks and runs as a person does, his feet not sliding, and stands easily when you let go. Compare with [the sheet](plans/V4.98/the-person.jpg).
  - Wrong if: nobody is there after a second or two, his clothes or his face are black or shine like plastic, he is a statue that slides, or his shadow does not go with him.
  - From: [V4.98](plans/V4.98-a-person-and-a-bench.md)
- [ ] **Click a bench. When you are looking out of his eyes, move the right mouse button, roll the wheel back and forward, and then press W.**
  - Should see: he walks to it (round the fire pit if it is in the way), turns, sits, and the view glides into his eyes. The mouse looks about, also down at his own lap; the wheel steps out of him and in again; W gets him up and he walks on.
  - Wrong if: the view jerks or goes through the ground, his hat or the inside of his head is in the picture, he sits beside the bench or in it, or he will not get up.
  - From: [V4.98](plans/V4.98-a-person-and-a-bench.md)
- [ ] **Sitting there, drag Season from April to October, and Time of day into the night.**
  - Should see: the garden going by before you while you keep your seat and your view.
  - Wrong if: you are thrown out of the seat, or the view jumps as a month arrives.
  - From: [V4.98](plans/V4.98-a-person-and-a-bench.md)
- [ ] **👁 Look → click a bench from there.**
  - Should see: the Walk view opens and he is already sitting on it; the view flies down to him and into his eyes in about three seconds.
  - Wrong if: a card opens instead, or he stands somewhere else.
  - From: [V4.98](plans/V4.98-a-person-and-a-bench.md)
- [ ] **Ctrl+Shift+F while he walks through the park, and again from a bench.**
  - Should see: about the frame rate you had before. Measured here, he takes fewer drawings than the old figure did.
  - Wrong if: it is clearly lower than in V4.95. Send a screenshot of the box.
  - From: [V4.98](plans/V4.98-a-person-and-a-bench.md)

### The lawn round the yard (V4.97)

The example yard: start screen → Learn → Look at an example yard → View → 3D Preview… →
⚙ → Detail: Lifelike.

- [ ] **👁 Look → the whole yard, then From above.**
  - Should see: a lawn all round the yard and across the road, paler and greyer than your own, running into the sky's colour far off with no line between them. Compare with [the sheet](plans/V4.97/round-the-yard.jpg).
  - Wrong if: you cannot tell at a glance which lawn is the yard's, a white line stands along the horizon, or the lawn round it shows rows, stripes or a grid.
  - From: [V4.97](plans/V4.97-a-quiet-lawn-round-the-yard.md)
- [ ] **🚶 Walk → out to the sidewalk, then along it for twenty metres, looking ahead and then down at its edges.**
  - Should see: grass on both sides that hangs a little over the sidewalk and the curb, single blades at your feet and an even green beyond.
  - Wrong if: the lawn far off shimmers or crawls as you walk, grass stands in the middle of the sidewalk, or the two lawns have a gap or a dark line between them.
  - From: [V4.97](plans/V4.97-a-quiet-lawn-round-the-yard.md)
- [ ] **Same yard → Season: April, October and January in turn, from the whole yard and from the street.**
  - Should see: straw, a dull green, and snow, each the pale brother of the yard's own. On a low winter sun the far ground is a warm tan, as the sky over it is.
  - Wrong if: one of them is another colour than the yard's own lawn made paler, or a black or dark line shows where the cleared path meets the cleared sidewalk.
  - From: [V4.97](plans/V4.97-a-quiet-lawn-round-the-yard.md)
- [ ] **Same yard → Ctrl+Shift+F → the whole yard, then walking on the sidewalk, and read the frame rate each time.**
  - Should see: a frame rate near what V4.95 gave you. Drawn in software the widest views take a tenth to a third longer.
  - Wrong if: it is clearly lower, or the box says "Plainer ground" where it did not before. Send a screenshot of the box.
  - From: [V4.97](plans/V4.97-a-quiet-lawn-round-the-yard.md)

- [ ] **V5.13 or later: open a yard you have scanned, best on a crescent or a cul-de-sac → 3D window → 👁 Look → From above, then the whole yard, then 🚶 Walk along the street.**
  - Should see: the street going round its bends in one piece, one kerb and gutter round its outside and none across it, a round end where it stops among houses, and the sidewalk following it. Compare with [the sheet](plans/V5.13/the-street.jpg), old above and new below.
  - Wrong if: grass stands on the road, a kerb lies across a junction, the sidewalk runs through a house, or the street flickers or steps as you walk on it. The turning circle is an estimate (11 m, measured on 660 streets of the city): say so if yours is much larger or smaller.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F476)
- [ ] **The same yard → Season: Winter → along the sidewalk and round the bend.**
  - Should see: two wheel tracks in each lane that go round with the street, and a bank of snow with a clean edge along each side of the shovelled sidewalk.
  - Wrong if: the tracks break or jump at a bend, or snow lies in teeth along the walk's edge or hangs out over it.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F476)

### The sidewalk, the benches and the planted bed (V4.94)

The example park: start screen → Learn → Look at an example park → View → 3D Preview…

- [ ] **In the park → 👁 Look from the street, then from above, beside the map with its aerial photograph.**
  - Should see: the sidewalk running along the park's west edge with nothing between, every gravel path leading onto it, and the road beyond a strip of boulevard, as on the photograph. Compare with [the sheet](plans/V4.94/street.jpg).
  - Wrong if: there is a gap between the walk and the park or a path that stops short of it, the walk lies over the park's own ground, or it kinks. The avenue on the park's north side is not drawn: the app knows of one street a yard.
  - From: [V4.94](plans/V4.94-the-walk-meets-the-paths.md) (F403)
- [ ] **In a yard of your own whose street side Plan My Yard knows → the same.**
  - Should see: the walk against your lot's edge, and your front path running onto it. Say so if your own street is not like that (a boulevard between the lot and the walk, or no walk at all): the app has no record of it, and draws the common case.
  - Wrong if: the walk or the road stands askew to the lot, or runs over a bed.
  - From: [V4.94](plans/V4.94-the-walk-meets-the-paths.md) (F403)
- [ ] **In the park → 🚶 Walk → go round to each bench.**
  - Should see: every one looking at the path you came by or at the fire, standing beside the path, with nothing growing through its seat. Compare with [the sheet](plans/V4.94/benches.jpg).
  - Wrong if: one shows you its back, or stands on the gravel.
  - From: [V4.94](plans/V4.94-the-walk-meets-the-paths.md) (F403)
- [ ] **The bed east of the raised beds, between the south-east path and the wet meadow → Season: April to October, then Year: 0, 5 and 20.**
  - Should see: a bed that looks as if it belonged there: low flowers at the path, asters, blazingstar and bergamot behind, and woodland plants on its north-east side, where the poplar shades it more each year. Compare with [the sheet](plans/V4.94/bed.jpg).
  - Wrong if: it looks stuck on, too thick or too thin beside the beds round it, or is bare in summer.
  - From: [V4.94](plans/V4.94-the-walk-meets-the-paths.md) (F403)

- [ ] **A design of your own with beds beside a path or a fence → 👁 Look, then 🚶 Walk along the path.**
  - Should see: soil or gravel right up to what it was drawn beside, with no thin line of grass between.
  - Wrong if: a strip of lawn you did draw on purpose (30 cm or wider) is gone, or a path looks wider than on the map.
  - From: [V4.94](plans/V4.94-the-walk-meets-the-paths.md) (F403)

### Hedges, fences, walls and raised beds up close (V4.82)

One yard holds one of each:
[`walks/the-hedges-and-fences.perma.geojson`](walks/the-hedges-and-fences.perma.geojson).
Save it to your computer, then File → Open… → Browse… → choose it → View → 3D
Preview… → ⚙ → Detail: Lifelike → 🚶 Walk. You start facing four raised beds with a
row of five hedges behind them.

- [ ] **In that yard, Season: July → walk along the row of hedges about a metre off, then stand still and look along the top of one.**
  - Should see: leaves the size of the real ones, dark between them, with shoots standing out along the top and at the ends; cotoneaster, caragana, lilac and cedar each told by its leaf and its green. Compare with [the sheet](plans/V4.82/uprights_1.jpg).
  - Wrong if: the shoots flicker or crawl as you walk, a shoot is darker than the hedge it comes out of, leaves are smeared at a corner, or the grass covers a hedge's foot.
  - From: [V4.82](plans/V4.82-daisies-and-mints.md)
- [ ] **Same walk → Season: September, October, January → walk round to the far side of a hedge each time.**
  - Should see: red, gold and green mixed in September; brown stems you can see between near the ground in October, thick with twigs higher up; snow along the tops in January. The cedar keeps its leaves. Compare with [the sheet](plans/V4.82/uprights_2.jpg).
  - Wrong if: a bare hedge is a solid brown block, dark patches lie across its far side, or its stems hang clear of the ground.
  - From: [V4.82](plans/V4.82-daisies-and-mints.md)
- [ ] **Same walk → up to each raised bed, then the three fences and the wall at the back.**
  - Should see: whole boards 15 cm wide with joints and a knot here and there, the corners nailed one over the other; a fence of separate boards; a wire mesh you see through; a wall of stones in courses with dark gaps.
  - Wrong if: a board is cut in half lengthways, a corner flickers, the mesh is a grey film from close to, or the boards turn into stripes that shimmer from across the yard.
  - From: [V4.82](plans/V4.82-daisies-and-mints.md)
- [ ] **Same yard → Ctrl+Shift+F for the frame-rate readout → stand a metre from the caragana hedge so that it fills the picture, in July and then in January.**
  - Should see: a rate a person can walk at. Drawn in software, that view took 2.4 times as long as in V4.81 in July, and seven times in January, when it is as dear as July's: a bare hedge is many layers of twigs with nothing between them.
  - Wrong if: walking stutters there and not elsewhere, or the readout says "plainer ground". Send a screenshot of it, which names the card.
  - From: [V4.82](plans/V4.82-daisies-and-mints.md)

### Snow, fallen leaves and a pond (V4.83)

One yard holds them all: a house, a walk and a drive, a pond with a birch, a dogwood
and reeds round it, a spruce, a bed of asters, a leaf patch and a raised bed:
[`walks/the-pond-and-the-year.perma.geojson`](walks/the-pond-and-the-year.perma.geojson).
Save it to your computer, then File → Open… → Browse… → choose it → View → 3D
Preview… → Year: 8 → ⚙ → Detail: Lifelike → 🚶 Walk. (The concrete along its right is a driveway since V5.37; it was
a patio called one.)

- [ ] **In that yard, Season: January → walk up the path to the house, then off it, then round the spruce and the raised bed.**
  - Should see: the path and the drive shovelled, with a bank along each side and a little snow left on the stones; stems coming up out of the snow and nothing low showing through it; less of it under the spruce; a rounded cap on the raised bed and on the roof. Compare with [the sheet](plans/V4.83/year_winter.jpg).
  - Wrong if: it burns out to one blank white in the sun, the banks have streaks or stripes down them, green leaves lie on top of it, its edge flickers against a wall, or a path you would shovel is buried.
  - From: [V4.83](plans/V4.83-five-more-of-their-own-kinds.md)
- [ ] **Same walk → Season: October, then April.**
  - Should see: in October each shrub's and the hedge's own leaves under it, yellow under the birch and red under the dogwood, thinning out over the lawn, few on the walk, none under the spruce; in April brown ones left in the beds and hardly any on the lawn. Compare with [the sheet](plans/V4.83/year_autumn.jpg).
  - Wrong if: they shimmer or crawl as you walk, they stand up like a carpet, or a leaf lies over a stem.
  - From: [V4.83](plans/V4.83-five-more-of-their-own-kinds.md)
- [ ] **Same walk → Season: July → stand at the pond's edge and look down, then step back five metres and look across it.**
  - Should see: at your feet dark water with its bottom showing along the edge; from farther off the birch, the reeds and the sky upside down in it; round stones along its shore. Compare with [the sheet](plans/V4.83/year_pond.jpg).
  - Wrong if: something in the mirror stands in the wrong place or the wrong way up, it jumps as you walk, or the water is a flat blue or a flat black.
  - From: [V4.83](plans/V4.83-five-more-of-their-own-kinds.md)
- [ ] **Same yard → Ctrl+Shift+F for the frame-rate readout → the same view in July and in January, at Balanced and at Lifelike.**
  - Should see: January about as fast as July. Drawn in software, January took twice as long as it did in V4.82, when it was a flat white, and as long as July's lawn does.
  - Wrong if: walking stutters in January and not in July. Send a screenshot of the readout, which names the card.
  - From: [V4.83](plans/V4.83-five-more-of-their-own-kinds.md)
- [ ] **Open a design of your own with shrubs that grow into each other → View → 3D Preview… → Year: 10 → Season: July → look into the bed under them.**
  - Should see: soil in shade, dark brown, with its crumbs to be made out. In V4.81 and V4.82 it was nearly black.
  - Wrong if: it is still a black hole, or it is as bright as soil in the open.
  - From: [V4.83](plans/V4.83-five-more-of-their-own-kinds.md)

### The insects (V5.30 and V5.31)

Every insect has the body, the colours and the length of its own genus since V5.30, and sits on what it visits. Compare with
[twelve of them before and now](plans/V5.30/before-and-now.jpg), [one of every body](plans/V5.30/every-body.jpg) and
[eight on their plants](plans/V5.30/on-their-plants.jpg), all drawn without a graphics card.

- [ ] **Example yard → 3D window → 🌼 In this garden → Animals → click a butterfly's name → roll the wheel to come nearer → hold the right mouse button and drag to go round it → *← back to In this garden* → then the same with a bee, and with a wasp or a fly (open the line "and … known only by a Latin name" under their heading first).**
  - Should see: the picture going to the animal in about a second, and along with it after that, from a side you can see it from. It sits on a flower with its feet on it, leans and sways as the flower does, and after some seconds flies to another. A butterfly shuts its wings over its back or opens and closes them slowly; a bee and a wasp lay theirs back along the body. In the air all of them beat.
  - Wrong if: one hangs beside its flower or under a leaf, stands in the petals up to its middle, slides about as the flower sways, or jumps from one place to another; or you come to it and see only leaves for more than a few seconds; or the wheel takes you away from it. Write which animal, on which plant.
  - From: [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md) (F173, F568)
- [ ] **V5.31: Example yard → 3D window → 🌼 In this garden → Animals → click *Tricoloured Bumble Bee* → when the picture has settled, roll the wheel slowly away from it until the whole bed is in the picture, and slowly back again.**
  - Should see: beside you a bee as large as a bee, standing on its flower. As you draw back it grows to a little over twice that, smoothly, so that you can still find it from two or three metres off. Put the pointer on it near and far: its name says *15 mm, shown life size*, and then how many times life size it is shown.
  - Wrong if: it swells or shrinks in a jump, its feet leave the flower, the flower or the bee is cut open when you are close, the picture stops short of it, or you can no longer find it from two metres off. Compare with [two bees from five distances](plans/V5.31/before-and-now.jpg).
  - From: [V5.31](plans/V5.31-life-size-up-close.md) (F571)
- [ ] **V5.31: stay beside that bee until it flies to another plant.**
  - Should see: the picture draws back a little as it takes off, goes along with it, and comes near again when it has settled.
  - Wrong if: you lose it, or the movement makes you queasy: say so, for it can be slower.
  - From: [V5.31](plans/V5.31-life-size-up-close.md) (F571)
- [ ] **The same at ⚙ → Detail: Lifelike, with one that you know by sight: a bumble bee, a hoverfly, a lady beetle, a yellowjacket, a Mourning Cloak.**
  - Should see: the animal you know, by its shape, its colours and the marks on its wings above and below. A bee's fur has a soft edge, and clear wings have fine dark veins.
  - Wrong if: you would not have known it, or its fur or the veins flicker as you move. Write its name and what is wrong with it. The colours were read off the app's own photographs, the lengths are what is typical of its genus, and nobody who knows insects has looked at any of them.
  - From: [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md) (F173)
- [ ] **A new design near Edmonton → Placement → Plants → place five *Star-flowered Solomon's Seal* and nothing else → View → 3D Preview… → 🌼 In this garden → click June among its twelve bars → Animals.**
  - Should see: an ant on the flowers, under a heading of its own (open "and 1 known only by a Latin name"), and with it three flies and a very small wasp. In most yards an ant or a grasshopper is a rare sight: of all that are recorded on a yard's plants five at most are drawn that are no bee, butterfly or moth.
  - Wrong if: the list names an ant and you cannot find it: point at its name and look for the ring.
  - From: [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md) (F173)
- [ ] **🚶 Walk in the example yard in July, at the Detail you use → stand by the front bed → Ctrl+Shift+F → write down the frames a second → ⚙ → untick *Shown* beside *Insects* → write them down again.**
  - Should see: the same number twice, or nearly.
  - Wrong if: the insects cost more than three frames a second. Each is finer than it was (1,600 to 6,100 triangles, for 200 to 900), and only a graphics card can say what that costs.
  - From: [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md) (F173)
- [ ] **Example yard → 3D window → 🌼 In this garden → Animals → click *Ruby-throated Hummingbird*, or *Silvery Blue* → stay with it for two minutes, in which it goes from the front of the house to the back and again to the front.**
  - Should see: it goes round the house, and over a fence where one stands in its way.
  - Wrong if: it stands in the air between two houses and does not get away, goes through a wall, a roof or a fence, or slides along a wall. Before V5.30, 7 of this yard's 22 animals hung between two houses within their first minute.
  - From: [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md) (F569)
- [ ] **Example yard → 3D window → put the pointer on the stem of a Blanketflower in the front bed → roll the wheel until the stem is as thick as a pencil on the screen.**
  - Should see: short fine hairs standing off the stem.
  - Wrong if: white dashes lie along the stem, as they did until V5.30. Tall Cinquefoil, Three Flowered Avens and Wild Strawberry still have them (F570).
  - Since V5.47 these three and ten more have hairs as well ([close up](#close-up-v547)).
  - From: [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md)

### The birds (V5.38)

Each of the 49 birds has the body, the feathers and the length of its kind since V5.38, and holds what it sits on. Compare with
[twelve of them before and now](plans/V5.38/before-and-now.jpg), [all 49](plans/V5.38/every-bird.jpg) and
[in the air and on foot](plans/V5.38/in-the-air-and-on-foot.jpg), all drawn without a graphics card. A bird on a card's photograph
and in the 3D should be the same bird, but for the four that
[the plan names](plans/V5.38-birds-with-feathers.md#which-plumage-is-drawn). Since V5.51 three of the four have another
photograph, and only the Red-tailed Hawk's is of a younger bird than the one drawn.

- [ ] **Start screen → Learn → Look at a second example park → 3D window → Season: January → 🌼 In this garden → Animals → click *Black-capped Chickadee* → roll the wheel to come nearer → hold the right mouse button and drag to go round it. Then the same with *Northern Flicker*, *Downy Woodpecker*, *Bohemian Waxwing* and *Canada Jay*.**
  - Should see: the bird you know, at once. The chickadee has its black cap, white cheeks and a black bib that leaves the bill; the waxwing its crest, its mask and the yellow end of its tail; the flicker spots, a black crescent and a red moustache. From very near they have feathers, an eye with a spark in it, and toes closed round a twig; the two woodpeckers cling to a trunk with their tail against it, or sit on a twig where the tree is too young to have one. Nothing hides them, as the shrubs are bare.
  - Wrong if: you would not have known one, a feather stands off like a splinter, an eye bulges, the toes miss the twig, or its feathers flicker as you move. Write its name and what is wrong with it. The colours were read off the app's own photographs, the lengths are what is typical of its kind, and nobody who knows birds has looked at any of them.
  - From: [V5.38](plans/V5.38-birds-with-feathers.md) (F118)
- [ ] **The same park and month → click *Merlin* → stay with it for a minute, and look at it from below and from behind.**
  - Should see: a small falcon that goes round over the spruce on spread wings, spotted from below, its tail banded and fanned.
  - Wrong if: it flies with its wings folded, its wings are not joined to its body, or it has two bodies at once.
  - From: [V5.38](plans/V5.38-birds-with-feathers.md) (F118)
- [ ] **Example yard → 3D window → Season: July → 🌼 In this garden → Animals → click *Song Sparrow* → stay beside it until it flies to another plant and lands. Then *Yellow Warbler* and *American Robin*.**
  - Should see: it sits close with its wings folded, across its twig. As it leaves it is another shape at once: stretched, its wings spread and beating; its twig stays on the shrub until it has come down elsewhere. As it lands it folds, and the twig under it dips and comes to rest.
  - Wrong if: you see two birds for a moment, or none; it goes on bobbing on its twig; it slides or turns with its feet still; or it is another size in the air than on its twig.
  - From: [V5.38](plans/V5.38-birds-with-feathers.md) (F118)
- [ ] **The example park → 3D window → Season: July → 🌼 In this garden → Animals → click *Ruffed Grouse* → come near and look at its feet while it goes. Then *Red-tailed Hawk*, for two minutes.**
  - Should see: the grouse sets one foot before the other, each foot stands still on the ground while the body goes over it, and it stands on both when it stops. The hawk sits upright on the very top of a young tree, and goes from one to the next on wide wings with its fingers open, its tail brick red from above.
  - Wrong if: the grouse slides over the grass, its feet are in the ground or over it, or it takes steps where it stands. Its legs are stiff and its head does not nod: that is known.
  - From: [V5.38](plans/V5.38-birds-with-feathers.md) (F118)
- [ ] **The same park → Time of day: Night → 🌼 In this garden → Animals → click *Great Horned Owl* → look at it from in front and from the side.**
  - Should see: a large owl on a twig of an aspen, with two ear tufts, yellow eyes in a round orange-brown face and a barred belly, light enough to be seen against the dark and no lighter than that.
  - Wrong if: it shines, is a black shape only, or its face is not on its head. There is no photograph of an owl in the app to hold it against (see *Waiting on the owner*).
  - Since V5.51 (F593) there is one on its card.
  - From: [V5.38](plans/V5.38-birds-with-feathers.md) (F118)
- [ ] **With the internet on: example yard → 3D window → Season: July → 🌼 In this garden → Animals → click *Yellow Warbler* and look at the photograph on its card. Then Time of day: Night → 🌼 → Animals → *Masked Shrew*.**
  - Should see: a yellow bird on a dark twig against green, with "(c) carbenoid" under it; then a grey-brown shrew on a log, "(c) Richard Poort". Each is the animal drawn beside the card.
  - Wrong if: the warbler's head is chestnut, the shrew lies on its back (either is the photograph of V5.50: the new database did not go in), or there is no photograph a minute after the card was first opened.
  - From: [V5.51](plans/V5.51-five-photographs-replaced.md) (F593)
- [ ] **The second example park → 3D window → Season: January → click through the months one by one to December, and then back again to January. Watch for the picture to stand still.**
  - Should see: each month's birds come with it or within half a second, all of them together, and the picture goes on meanwhile.
  - Wrong if: the picture stands still for a moment when a month brings new birds (it did here for 0.2 to 0.3 seconds until this was mended), the last month's animals go on for more than a second or two, or the yard is without any. Write which month.
  - From: [V5.38](plans/V5.38-birds-with-feathers.md) (F583)
- [ ] **The same park in January, at the Detail you use → Ctrl+Shift+F → come near the chickadee and write down the frames a second → do the same with the last release you have.**
  - Should see: the same number twice, or nearly.
  - Wrong if: the birds cost more than three frames a second. Each is 6,400 to 8,800 triangles where it was 600 to 900, and only a graphics card can say what that costs.
  - From: [V5.38](plans/V5.38-birds-with-feathers.md) (F118)

### Where the birds sit (V5.41)

A bird that perches sits on the end of a real shoot of its plant since V5.41, where somebody who stands there can see it. Compare
with [six of them before and now](plans/V5.41/by-name.jpg), drawn without a graphics card.

- [ ] **The example park → 3D window → Season: July → 🌼 In this garden → Animals → click *Cedar Waxwing*. Then *Yellow Warbler* and *Song Sparrow*, and in the second example park *Black-capped Chickadee*.**
  - Should see: all of the bird, from its side, with nothing before it: the waxwing on the outside of a Saskatoon, its mask and the yellow end of its tail to be seen, on a thin twig that comes out of the shrub's own branch in the same bark. At the Detail *Stylised*, where a shrub is a few solid lumps, its twig comes out of one of them.
  - Wrong if: leaves are before it, you look down on it or at its back, there is air between its twig and the shrub, the twig is as thick as a post or of another colour, or its feet are beside it. Write the bird, the plant and the month.
  - From: [V5.41](plans/V5.41-birds-where-one-can-see-them.md) (F584)
- [ ] **Stay with one of them, your hands off the mouse, for a minute or two.**
  - Should see: it goes with its shrub when the wind has it, twig and all. After a while it flies to another plant, throws itself back just before it is there, and is down on its twig at once with its wings shut. Where you then see it from may be behind it: the eye stays on the side it came to as long as it sees the bird.
  - Wrong if: it stands still in the air, on its way or before it lands, slides or jumps to its place, turns round on its twig, hangs beside the shrub as it sways, or leaves a twig behind with nobody on it once it sits elsewhere.
  - From: [V5.41](plans/V5.41-birds-where-one-can-see-them.md) (F584)
- [ ] **The example yard → 3D window → Season: July → 🌼 In this garden → Animals → click *American Robin*.**
  - Should see: a robin that stands on the ground at the Woodland Strawberries, on two legs, its tail clear of the soil.
  - Wrong if: it hangs over them, sits on a twig a few centimetres up, or its feet are in the ground.
  - From: [V5.41](plans/V5.41-birds-where-one-can-see-them.md) (F584)
- [ ] **Any yard → draw a pond about 5 m long → place three Saltgrass and three Three-square Rush at its edge → 3D window → Season: September → 🌼 In this garden → Animals → click *Northern Shoveler*, then *Snow Goose*. Then make the pond 1 m long and look again.**
  - Should see: both afloat, in the water to their waterline, well inside the edge, each going from place to place in its own part of the pond; on the small pond they stand on the shore. They come in August and September only, and only to these two plants.
  - Wrong if: one goes through the edge, an island, a stone, the reeds or the other one, lies on the water like a toy or under it, or walks on it. Through the leaves of a lily they do go.
  - From: [V5.41](plans/V5.41-birds-where-one-can-see-them.md) (F582)
- [ ] **The example park → 3D window → Season: July → 🌼 In this garden → Animals → click *Ruffed Grouse* → follow it for two minutes among the shrubs.**
  - Should see: where a stem is in its way it goes round it and on.
  - Wrong if: it stands with its breast to a stem and its legs go, or it hops from side to side before one.
  - From: [V5.41](plans/V5.41-birds-where-one-can-see-them.md) (F584)

### Fuller beds (V5.32)

A plant that creeps, runs or seeds itself stands as a patch of itself since V5.32. Compare with
[the front bed before and now](plans/V5.32/before-and-now.jpg), drawn without a graphics card.

- [ ] **Example yard → 3D window → 🚶 Walk → along the front walk to the strawberries at the edge of the front bed → stand still and look down at them → then ⚙ → Year to 1, 2, 3 and back to 5.**
  - Should see: in the fifth summer one green mat with soil showing here and there. In the first, each strawberry by itself on bare soil; more of them round it in the second; the mat from the third on.
  - Wrong if: they are still separate tufts in the fifth summer, the bed is full in the first, a plant jumps or swells as you step nearer, or the mat looks stamped from one plant.
  - From: [V5.32](plans/V5.32-beds-that-look-full.md) (F572)
- [ ] **The same yard, fifth summer, ⚙ → Detail: Lifelike → 🚶 Walk → into the Blanketflowers → Ctrl+Shift+F → walk about among them for half a minute and read the frames a second, standing and walking.**
  - Should see: close to what you had there before V5.32. There are three times as many plants in the picture, in no more drawings; about every five seconds their shadows are drawn again, which takes twice as long as it did.
  - Wrong if: it falls under 30 where it did not before, or the picture catches every few seconds. Write both numbers: the shadows are the first thing to make cheaper.
  - From: [V5.32](plans/V5.32-beds-that-look-full.md) (F572)
- [ ] **Example yard → 3D window → 🚶 Walk → ✖ Remove → rest the pointer on a strawberry at the edge of its patch, then press it → main window, Edit → Undo.**
  - Should see: the name of the strawberry wherever in the patch the pointer is; the whole patch lifted out at once, and its neighbours closing in a little; the Undo bringing it back.
  - Wrong if: one shoot goes and the rest stay, a neighbour goes instead, or a press on a shoot does nothing.
  - From: [V5.32](plans/V5.32-beds-that-look-full.md) (F572)
- [ ] **Example park → 3D window → 🚶 Walk → look down at the soil where two beds meet; the same in the second example park.**
  - Should see: soil that runs on from one bed into the next.
  - Wrong if: a thin pale green line runs between them, in pieces, as it did until V5.32.
  - From: [V5.32](plans/V5.32-beds-that-look-full.md#the-crack-between-two-beds-f564) (F564)
- [ ] **Start screen → Learn → Walk a wild landscape → Mixedgrass Prairie → walk to the tall goldenrod at the back of the middle, and to the grey-blue wheatgrass beside it.**
  - Should see: clumps that are highest in their middle and lower at their edge, as a clump is that has spread from one plant.
  - Wrong if: one stands like a piece of hedge, all of one height, or looks planted.
  - From: [V5.32](plans/V5.32-beds-that-look-full.md) (F572)

### Small things in the 3D (V5.33)

Three of them before and now, drawn without a graphics card: [the picture](plans/V5.33/before-and-now.jpg).

- [ ] **Example yard → 3D window → 🐝 Fly → hold W for a minute and touch nothing else.**
  - Should see: a little past the garden the insect leans over, comes round in a wide loop and flies over the garden again, each time it leaves it, and the line at the foot of the picture says *The garden ends here: back over it you go*.
  - Wrong if: it goes on over the neighbours' roofs, spins on the spot, or the loop makes you queasy: say so, for how fast it turns is one number. (A wall still stops it, and E takes it over the roof.)
  - From: [V5.33](plans/V5.33-small-things-in-the-3d.md) (F574)
- [ ] **The same, but hold S until you see the whole garden; then fly along its fence; then hold the mouse button and look about while W is held.**
  - Should see: nobody turns you.
  - Wrong if: the view turns by itself in any of the three.
  - From: [V5.33](plans/V5.33-small-things-in-the-3d.md) (F574)
- [ ] **Example yard, fifth summer, July → 3D window → 🌼 In this garden → Animals → click *American Robin* → stay with it for two minutes; then the same with *Song Sparrow*.**
  - Should see: it sits and looks about, flies off, rises and sinks a little between its wingbeats, comes down on the next plant and folds its wings there. Its shadow lies on the ground under it.
  - Wrong if: it is in one place and then, with nothing between, in another; drops as it lands; slides along with its wings folded; or its shadow hangs in the air. Until V5.33 a robin fell a metre as it landed.
  - From: [V5.33](plans/V5.33-small-things-in-the-3d.md) (F576)
- [ ] **The first example park, fifth summer, July → 3D window → 🌼 In this garden → Animals → click *Ruffed Grouse* → stay with it until it comes to a raised bed.**
  - Should see: it hops up on to the soil of the bed, walks on there, and hops down at the far side.
  - Wrong if: it walks through the boards, sinks into the soil, or stands at the bed and does not go on.
  - From: [V5.33](plans/V5.33-small-things-in-the-3d.md) (F576)
- [ ] **A yard with a full-grown tree on it (your own, scanned) → Placement → Plants → Twining Honeysuckle → click at the foot of the trunk, and again two or three steps out, under the leaves → 3D window → Year: 3.**
  - Should see: the first climbs the trunk. The second lies on the ground as a low heap of leaves.
  - Wrong if: stems stand up through the air to the leaves over them, or the first lies on the ground as well.
  - From: [V5.33](plans/V5.33-small-things-in-the-3d.md) (F575)

### Grass that bends, and plants that differ (V5.34)

Before and now, drawn without a graphics card: [the picture](plans/V5.34/before-and-now.jpg).

- [ ] **Placement → Plants → place a Rocky Mountain Fescue, a Blue Grama Grass, a Purple Oat Grass and a Rough Fescue two steps apart → 3D window → Season: June, then July → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each and look at it from the side.**
  - Should see: a full tuft. Its blades rise and hang over at their ends, the lowest nearly to the ground, and its middle is as thick as its sides. The stems stand up through it with the heads where they were.
  - Wrong if: the blades are straight spokes, the tuft has a hole or a V of nothing in its middle, it lies flat, or its fine blades flicker as you walk. Say also if one hangs more or less than the plant you know.
  - From: [V5.34](plans/V5.34-grass-that-bends.md) (F369)
- [ ] **Example yard → 3D window → look at the front bed from the street → 🚶 Walk → walk up to the Blanketflowers, then to the strawberries.**
  - Should see: neighbours of one kind that differ a little, one a little taller, one of a slightly yellower or darker green, its flowers with it. The bed as a whole is as green as it was.
  - Wrong if: you cannot tell that they differ (say so: one line says how much), the bed looks patchy, a plant looks ill beside its neighbours, or one of them looks like another kind.
  - From: [V5.34](plans/V5.34-grass-that-bends.md) (F266)
- [ ] **The same bed → note one plant that is lighter than its neighbours → walk away from it to the street and back → Season: June, July, August → Year: 4, 5, 6.**
  - Should see: it stays the lighter one throughout.
  - Wrong if: its colour changes as you come near, or another plant is the light one in another month or year.
  - From: [V5.34](plans/V5.34-grass-that-bends.md) (F266)

### The evening light on a bed (V5.35)

Before and now, drawn without a graphics card: [the picture](plans/V5.35/before-and-now.jpg).

- [ ] **On each computer you have, Windows above all: example yard → 3D window → Season: July → Time of day: Midday → look at the front bed from the street.**
  - Should see: every plant there, near and far, as full as before.
  - Wrong if: the plants past about five metres are missing, black, or flat patches of colour, and come back as you walk up to them. Say which computer: the far pictures ask the graphics card for the sun's shadow in a place where they had not before, and a driver could refuse it.
  - From: [V5.35](plans/V5.35-the-evening-in-a-far-bed.md) (F577)
- [ ] **The same yard → Time of day: Evening → 🚶 Walk → round the house into the back garden → look across the beds from about ten metres, then walk slowly up to them.**
  - Should see: the tops of the plants in the low sun and their feet in the dark, over soil that is dark as well. It stays so as you come near and the nearest turn into whole plants.
  - Wrong if: a far bed is one bright green down to the soil, as it was until V5.35; a plant goes suddenly darker or lighter about five metres from you; or patches of shade jump or flicker on the far plants as you walk.
  - From: [V5.35](plans/V5.35-the-evening-in-a-far-bed.md) (F577)
- [ ] **The same → Season: July → go through Time of day: Morning, Midday, Afternoon, Evening, from the street.**
  - Should see: the beds are darker between the plants than they were in the release before, most of all in the morning and at midday, and the flowers stand out more.
  - Wrong if: a bed is too dark to read, or its plants look dirty or grey.
  - From: [V5.35](plans/V5.35-the-evening-in-a-far-bed.md) (F577)
- [ ] **The same → ⚙ → drag the time of day to 07:00 → 👁 Look → *From the house*, so that you look over the front bed towards the sun. Then Evening and 🚶 Walk again, in the back garden, turned to face the sun across a bed.**
  - Should see: every bed green, the one to the right of the front walk as well, its flowers in their own colours and a pale glint on a leaf here and there.
  - Wrong if: the plants past about five metres are as pale as straw while the nearest ones are green.
  - From: [V5.35](plans/V5.35-the-evening-in-a-far-bed.md) (F577)

### The yard at night (V5.49)

Before and now, drawn without a graphics card: [a street in January, a bed in July and a deck](plans/V5.49/before-and-now.jpg), and [the six small
animals of the night](plans/V5.49/the-nights-animals.jpg).

- [ ] **Example yard → 3D window → Time of day: Night → then Season: Winter (January).**
  - Should see: lamps on behind three of the four front windows and in the small panes of the front door, a room or curtains behind the glass, and their light on the bed, the walk and the snow before them. The neighbours' houses stay dark.
  - Wrong if: every window is lit or none, the glass is a flat yellow square, the light on the ground has a hard edge, or the picture stutters at night and not by day.
  - From: [V5.49](plans/V5.49-the-yard-at-night.md) (F591)
- [ ] **The same → Season: Summer (July) → 🚶 Walk → go up the front walk and along the house, close to the windows, looking in.**
  - Should see: the far wall, the floor and the ceiling of each room stay where they are as you pass, as in a real one. Blanketflowers and grass near the wall are lit on the side of the window.
  - Wrong if: the room slides along with you, the light jumps on or off somewhere as you walk, or it flickers.
  - From: [V5.49](plans/V5.49-the-yard-at-night.md) (F591)
- [ ] **The same → 👁 Look → *From the street* → ⚙ → drag the time of day slowly from 17:00 to 23:00.**
  - Should see: the lamps come on one after another while the sky goes from gold to dark.
  - Wrong if: they all come on at once, or come on while the sun is high.
  - From: [V5.49](plans/V5.49-the-yard-at-night.md) (F591)
- [ ] **File → Open… → Browse… → `docs/walks/the-yards-things.perma.geojson` → See it in 3D → Time of day: Night → 🚶 Walk to the raised deck.**
  - Should see: the boards and the railing lit from the glass door, and dark under the deck.
  - Wrong if: the ground under the boards is lit.
  - From: [V5.49](plans/V5.49-the-yard-at-night.md) (F591)
- [ ] **Example yard → 3D window → Season: Winter (January), Midday → come close to a front window.**
  - Should see: a little bank of snow lying on the sill and on the board over the window.
  - Wrong if: a white sheet hangs over the sill with the wall seen under it, as it did until V5.49.
  - From: [V5.49](plans/V5.49-the-yard-at-night.md) (F591)
- [ ] **Start screen → Learn → *Look at an example park* → 3D window → Season: Summer (July), Time of day: Night → 🌼 *In this garden* → *Animals* → *Silver-haired Bat*, then *Little Brown Bat*.**
  - Should see: the view goes to the bat and flies along beside it round its tree, with the bat against the sky and the tree behind; its wings fold on the way up and spread on the way down. Its card says *wingspan about 29 cm, shown life size*.
  - Wrong if: it hangs still or turns on the spot, the view fills with leaves for more than a moment, it flies through a house, or you cannot find it in the dark.
  - From: [V5.49](plans/V5.49-the-yard-at-night.md) (F119)
- [ ] **Example yard → 3D window → Summer, Night → 🌼 → *Animals* → *Masked Shrew*, then roll the wheel in.**
  - Should see: a small long-nosed animal, six centimetres long, that runs from place to place about the strawberries and stops, its feet on the ground and its legs moving only while it runs.
  - Wrong if: it floats, slides with its legs still, is as large as a rat, or runs through a wall.
  - From: [V5.49](plans/V5.49-the-yard-at-night.md) (F119)

### Close up (V5.47)

Before and now, drawn without a graphics card: [a butterfly over the sidewalk and in the shade, and two stems](plans/V5.47/before-and-now.jpg).

- [ ] **Example yard → 3D window → 🐝 Fly → choose *Canadian Tiger Swallowtail* → fly over the sidewalk with the sun behind you, about a metre up → sink towards it with Q, then rise with E.**
  - Should see: your own shadow ahead of you on the concrete, in the shape of a butterfly, its wings beating. It grows dark and sharp as you sink and runs to meet you, and grows soft and faint as you rise. Over the lawn and the front bed it lies on the grass and on the flowers.
  - Wrong if: there is none, it lies in a place the sun does not throw it, it is a block or a disc, or it flickers. As a bee it is a small dark spot, and gone from two or three metres up: that is right.
  - From: [V5.47](plans/V5.47-close-up.md) (F118)
- [ ] **The same flight → go round to the side of the house that lies in the shade.**
  - Should see: you grow darker as you pass into the shade, and your own shadow goes. In the sun both come back.
  - Wrong if: you stay as bright as in the sun, or are so dark that you cannot see yourself. The same goes for the robin and the sparrow about the yard.
  - From: [V5.47](plans/V5.47-close-up.md) (F590)
- [ ] **Example yard → 3D window → Season: Spring (May) → put the pointer on a stem of *Three Flowered Avens*, and then of *Prairie Crocus*, in the front bed → roll the wheel until the stem is as thick as a pencil on the screen.**
  - Should see: short fine hairs all round the stem; on the crocus long silky ones.
  - Wrong if: white dashes lie beside the stem, the hairs look like thorns, or they flicker as you move.
  - From: [V5.47](plans/V5.47-close-up.md) (F570)

### A soft garden behind the flower ahead, in Fly (V5.45)

Before and now, drawn without a graphics card: [a bud, a bed and seed heads in the snow](plans/V5.45/before-and-now.jpg).

- [ ] **Help → Open the Example Design → 3D window → 🐝 Fly → press F and let it fly you to a flower.**
  - Should see: everything sharp on the way; as it slows down before the flower the house, the trees and the far beds melt into soft colour behind it, while the flower, its neighbours and the bee stay sharp. Far lights are soft discs. As you fly on it all comes sharp again.
  - Wrong if: the flower you look at is the one that is soft, the picture snaps from sharp to soft, a pale or dark line runs along a stem, or the discs are made of dots. And say if you would like it softer or less soft: that is one number.
  - From: [V5.45](plans/V5.45-a-soft-garden-behind-the-flower.md) (F366)
- [ ] **The same, hanging before a flower: press Ctrl+Shift+F and send the box; then once more on the way there.**
  - Should see: about as many frames a second as on the way.
  - Wrong if: it falls a lot each time you slow down, or the line in the corner says "To keep it moving, it is drawn with everything in focus." Then your laptop has given it up by itself, which is as it should be, but say so: I made it without a graphics card.
  - From: [V5.45](plans/V5.45-a-soft-garden-behind-the-flower.md) (F366)
- [ ] **The same yard, Season: Winter, then Time of day: Night → 🐝 Fly → slow down before a seed head, then before a light.**
  - Should see: seed heads clean against a soft white garden, and the snow that falls sharp; at night soft pools of light behind what is near.
  - Wrong if: the snow goes soft with the garden, or the picture turns darker or brighter as it goes soft.
  - From: [V5.45](plans/V5.45-a-soft-garden-behind-the-flower.md) (F366)

### The wind in the flowers and the grass (V5.44)

Before and now, drawn without a graphics card: [the same bed in a fresh west wind](plans/V5.44/in-the-wind.gif).

- [ ] **A design of your own with a site pin (set with the internet on: that is when the app learns the wind there) and a bed on open ground → 3D window → Season: Summer → *From the street* → look at the bed for half a minute → 🚶 Walk → walk up to it until you stand over the flowers.**
  - Should see: the whole bed leaning a little, all of it the way the wind goes, and bowing in gusts that pass from one end to the other. Leaf, stem and flower of a plant go together, and from the street it moves as it does close up. In *Winter* the dry stems go another way if your winter wind comes from another side.
  - Wrong if: neighbours lean different ways; a flower, a berry or an insect slides off its plant; the bed swings as one board; something stands still from afar and begins to move as you come near; or it is too much or too quick for such a day (say which: how far and how quick are one number each).
  - From: [V5.44](plans/V5.44-flowers-that-move-in-the-wind.md) (F367)
- [ ] **Start screen → Learn → Walk a wild landscape → Mixedgrass Prairie, then Fescue Foothills → stand still for a minute, then look down at the grass round your feet.**
  - Should see: waves that run over the grass, near and far, and on up the slopes past the fence; the blades at your feet go with them.
  - Wrong if: a line lies anywhere beyond which the grass stands still, the grass crawls or swims instead of bending, a tuft leaves its foot, or it makes you queasy. Press Ctrl+Shift+F and send the box if it is slower than it was.
  - From: [V5.44](plans/V5.44-flowers-that-move-in-the-wind.md) (F367)
- [ ] **A yard with a hedge or a row of trees across the wind, and grasses or flowers on both sides of it → 3D window → stand where you see both.**
  - Should see: what stands behind the hedge moves less than what stands before it.
  - Wrong if: you cannot tell them apart, or the sheltered side is the wrong one for the wind you know.
  - From: [V5.44](plans/V5.44-flowers-that-move-in-the-wind.md) (F367)

### The house: a garage, a porch and a front door (V5.36)

Before and now, drawn without a graphics card, of a made-up yard: [the picture](plans/V5.36/before-and-now.jpg).

- [ ] **Your own yard in Edmonton, or that of somebody with a garage in front, internet on → right panel → Placement → Yard → Already here → Scan this area → 3D window → 👁 Look → From the street, then From above.**
  - Should see: a garage or a porch one storey high under a roof of its own, and the house of two storeys behind it; a garage door where the driveway is; a front door with its steps. The neighbours' houses too, paler.
  - Wrong if: a garage is as high as the house or stands where there is none, its door is on the wrong wall, or there is a hole or a flickering edge where two roofs meet. Say which house, and where its garage door and front door are: the rule was made from eight blocks, and a few houses of each are known to be wrong.
  - From: [V5.36](plans/V5.36-a-garage-a-porch-and-a-front-door.md) (F579, F580)
- [ ] **A design you scanned before V5.36 → open it → 3D window; then close that and Scan this area once more, and open the 3D again.**
  - Should see: the doors at once, and the low garages and porches after the scan. The line under the button says how many buildings already on the map were measured, and on the map nothing has moved.
  - Wrong if: a building has moved or is there twice, or a height you had typed is another.
  - From: [V5.36](plans/V5.36-a-garage-a-porch-and-a-front-door.md) (F579)
- [ ] **The same yard → 🚶 Walk → to the garage door, then up the steps to the front door and along the porch, if there is one, and look up. Then Season: January.**
  - Should see: the steps and the porch's floor carry him, the doors and the posts stop him, and there is a ceiling over the porch. In January the snow is swept before both doors and none lies on the porch.
  - Wrong if: he stands in the floor or in the air, goes through a post or a door, or the picture jerks as he takes a step up.
  - From: [V5.36](plans/V5.36-a-garage-a-porch-and-a-front-door.md) (F580)
- [ ] **Help → Open the Example Design → 3D window → 👁 Look → From the street, then 🚶 Walk round to the back.**
  - Should see: the two doors the house had, as they were, and now a wide door in its garage, on the side away from the house. The neighbours' houses have a front door to the street and their garages a door, as quiet as their windows.
  - Wrong if: a door is black, hangs off its wall, or has a window of the house cutting into it.
  - From: [V5.36](plans/V5.36-a-garage-a-porch-and-a-front-door.md) (F580)
- [ ] **A yard with a garage in front, outlined and scanned, with no bed drawn → Plan my yard → front yard → Show me the beds.**
  - Should see: the way to the garage door and the way to the front door left open.
  - Wrong if: a bed lies before either.
  - From: [V5.36](plans/V5.36-a-garage-a-porch-and-a-front-door.md) (F580)
- [ ] **That yard → Site → Sun & Shade → Show shade, in the afternoon; then plant something before the garage or the porch → Design → Over time.**
  - Should see: the garage's shade shorter than the house's; and in the picture from the side the low garage before the house, with what you planted in front of it.
  - Wrong if: the shade beside the garage is as long as beside the house, or the plants are missing from the picture.
  - From: [V5.36](plans/V5.36-a-garage-a-porch-and-a-front-door.md) (F579)

### A driveway (V5.37)

Before and now, drawn without a graphics card, of made-up yards: [the picture](plans/V5.37/before-and-now.jpg).

- [ ] **Your own yard, outlined → right panel → Placement → Yard → Already here → Driveway → Surface: what yours is → click its corners, from the garage to your lot line, and finish → 3D window → 👁 Look → From the street, then From above.**
  - Should see: your driveway, concrete in slabs along its own sides or dark asphalt, going on over the sidewalk and the strip of grass to the road; the garage door where it ends at the house. Each neighbour's garage has a plain pale one too.
  - Wrong if: a strip of grass lies across it anywhere, its joints run slantwise, it stops before the road, or a neighbour's runs over a house or over your own yard. Say too if a neighbour has one where there is none: the rule is that whoever has a garage door to the street has a driveway.
  - From: [V5.37](plans/V5.37-a-driveway.md) (F581)
- [ ] **A yard in Edmonton with a garage in front, outlined, with no driveway drawn, internet on → Placement → Yard → Already here → Scan this area → the last row of What the scan found.**
  - Should see: "Driveway: a guess, tick it if it is there", unticked, and its outline broken on the map, from the garage door to the lot line. Ticked, the outline is whole, and *Keep the ticked* keeps it; its corners can be moved afterwards like any area's.
  - Wrong if: it is offered where you have none, it lies more than a metre beside yours on the satellite picture, or it stays on the map although you left it unticked.
  - From: [V5.37](plans/V5.37-a-driveway.md) (F581)
- [ ] **That yard, its driveway kept, with no bed drawn → Plan my yard → front yard → Show me the beds.**
  - Should see: no bed on the driveway, and a line under the picture that asks you only about a gate.
  - Wrong if: a bed lies over the driveway, or a plan puts a plant on it.
  - From: [V5.37](plans/V5.37-a-driveway.md) (F581)
- [ ] **The same → 3D window → Season: January → 👁 Look → From the street → 🚶 Walk → down the driveway to the road, and stop where it meets the sidewalk, and the curb, and look at your feet.**
  - Should see: the driveway shovelled all the way to the road, with the snow heaped along it. In July: concrete against concrete, or against the road, with nothing between.
  - Wrong if: a band of snow or a thin line of grass lies across it, its end flickers, or he wades in it.
  - From: [V5.37](plans/V5.37-a-driveway.md) (F581)
- [ ] **Do the concrete and the asphalt look like the ones on your street?** One of each: [`walks/the-yards-things.perma.geojson`](walks/the-yards-things.perma.geojson) and [`walks/the-ground.perma.geojson`](walks/the-ground.perma.geojson), at the right edge of each yard, at Detail: Lifelike. Say what is off: the grey, how even it is, how large the slabs are.
  - Should see: a driveway, without having to think.
  - Wrong if: the asphalt looks like the road's or like a hole, or the concrete like a patio's.
  - From: [V5.37](plans/V5.37-a-driveway.md) (F581)
- [ ] **A design in which you drew your driveway as a patio → open it → 3D window.**
  - Should see: it lies as it did, its joints now along its sides. It is still a patio, and ends at the sidewalk: for the rest, delete it and draw it as a *Driveway*.
  - Wrong if: anything of it is another size or in another place, or its name has changed.
  - From: [V5.37](plans/V5.37-a-driveway.md) (F581)

### The walk to the front door (V5.40)

Before and now, drawn without a graphics card, of made-up streets: [the picture](plans/V5.40/before-and-now.jpg).

- [ ] **A yard in Edmonton with a garage in front, outlined, with no path drawn to its front door, internet on → Placement → Yard → Already here → Scan this area → the last rows of What the scan found.**
  - Should see: "Front walk: a guess, tick it if it is there", unticked, under the driveway's, and its outline broken on the map: from the front door along the garage and into the driveway. An older house with a porch or an entry of its own has one straight out to the sidewalk; one with a door in a plain wall has none.
  - Wrong if: it lies more than a metre beside yours on the satellite picture, it runs over a bed or through a wall, or it is offered although a path comes to the door already.
  - From: [V5.40](plans/V5.40-the-walk-to-the-front-door.md) (F586)
- [ ] **Tick it and the driveway → Keep the ticked → 3D window → 👁 Look → From the street → 🚶 Walk → from the road to your front door, and look at your feet where the walk leaves the driveway.**
  - Should see: concrete all the way to the step, in slabs as long as they are wide, with the corner one of its own. In January both are shovelled.
  - Wrong if: a strip of grass lies across it, its joints run slantwise, or it stops before the step.
  - From: [V5.40](plans/V5.40-the-walk-to-the-front-door.md) (F586)
- [ ] **The same → 👁 Look → From above → the neighbours' houses.** Then go outside and look at theirs.
  - Should see: where a neighbour's garage stands in front, a pale walk along it from the front door into the driveway.
  - Wrong if: one runs over a hedge, a tree or your yard. Say too if a neighbour's walk goes another way than the one drawn: the rule was made on eight blocks of Edmonton.
  - From: [V5.40](plans/V5.40-the-walk-to-the-front-door.md) (F586)
- [ ] **No scan: [`walks/the-yards-things.perma.geojson`](walks/the-yards-things.perma.geojson) → 3D window → ⚙ → Detail: Lifelike → 🚶 Walk → to the garage at the right edge, and round it between its wall and the fence.**
  - Should see: a concrete walk from the driveway round the garage and behind the shed, which turns two corners.
  - Wrong if: the slabs at the corners look cut off or run into one another, or the walk looks like another thing than the driveway's concrete.
  - From: [V5.40](plans/V5.40-the-walk-to-the-front-door.md) (F586)

### A deck at its own height (V5.42)

Before and now, drawn without a graphics card, of a made-up yard: [the picture](plans/V5.42/before-and-now.jpg).

- [ ] **Your own yard → right-click your deck → Details… (or Placement → Yard → Beds and ground → Deck, and draw it along the wall) → How high → the steps that go up to yours → 3D window → Walk round it.**
  - Should see: your deck, near enough: as high as yours, on posts, its stairs at the path you drew to it or at one end, a railing if it is four steps up or more, and a glass door out to it. The windows of that wall are up with its floor.
  - Wrong if: its stairs go into a bed, the door hangs in the air or stands under the floor, the boards run across a window, or there is a gap between the deck and the wall. Say too if the question asks in other words than you would use: do you know how many steps go up to your deck?
  - From: [V5.42](plans/V5.42-a-deck-at-its-own-height.md) (F344)
- [ ] **No deck of your own: [`walks/the-yards-things.perma.geojson`](walks/the-yards-things.perma.geojson) → 3D window → ⚙ → Detail: Lifelike → 🚶 Walk → up the stairs from the path, along the railing, and down again. Then walk at the railing from the lawn.**
  - Should see: he goes up step by step, stands on the boards, and the railing stops him from both sides.
  - Wrong if: he rises in one jump, goes through a board or the railing, sinks into the floor, or the view is under the boards.
  - From: [V5.42](plans/V5.42-a-deck-at-its-own-height.md) (F344)
- [ ] **The same yard → stand on the lawn two steps from the deck and look at it: its posts, the boards round it, the railing's bars, the dark under it. Then 👁 Look → wheel in to it, from as low as the view goes.**
  - Should see: wood that is put together as a deck is here, with its grain along each board, and dark, bare ground beneath.
  - Wrong if: the bars crawl or flicker as you move, a board ends in the air, the underside is as bright as the top, or you would not have one like it in Edmonton. Say what is off.
  - From: [V5.42](plans/V5.42-a-deck-at-its-own-height.md) (F344)
- [ ] **The same yard → Season: January.**
  - Should see: snow on the floor and on each stair, little under the deck, and the railing bare.
  - Wrong if: snow hangs over an edge, lies in the air under the floor or covers the door.
  - From: [V5.42](plans/V5.42-a-deck-at-its-own-height.md) (F344)
- [ ] **A design of yours that has a deck from before → 3D window.**
  - Should see: it lies as it did, one step up.
  - Wrong if: anything about it is another than it was.
  - From: [V5.42](plans/V5.42-a-deck-at-its-own-height.md) (F344)

### The flowering trees of Edmonton yards (V5.46)

Eight more trees are drawn as themselves. Before and now, drawn without a graphics card, of a made-up street:
[the picture](plans/V5.46/before-and-now.jpg). They stand on the lawn to the right of the house in
[`walks/the-trees-of-the-street.perma.geojson`](walks/the-trees-of-the-street.perma.geojson): File → Open… → Browse… Going along the
sidewalk to the right one passes a tree lilac, a Schubert Chokecherry (farther in), an Amur Maple, a mountain ash (farther in), a
Mayday, an Amur Cherry, an Ohio Buckeye, and at the end the big Laurel-leaf Willow.

- [ ] **That yard → 3D window → 🚶 Walk → out to the sidewalk and along it to the right, looking at the lawn → ⚙ → Time of year: May, June, July, September, October, January.**
  - Should see: in May the Mayday white with hanging tails, the Amur Cherry in small white tufts on a copper trunk, pale yellow candles upright all over the buckeye, and the Schubert green. In June cream plumes all over the lilac, pale domes on the mountain ash, and the Schubert dark purple. In July the lilac's plumes the colour of honey and red keys on the Amur Maple. In September the mountain ash green, with red berries all over it; the maple with scarlet leaves beside green ones, the buckeye half orange, the Amur Cherry half yellow; the lilac, the Mayday and the willow still green. In October the mountain ash orange, where the others are bare. In January red berries on the bare mountain ash, orange-tan seed cases on the lilac, brown keys on the maple and white cotton on the willow.
  - Wrong if: you would not know one of them from across the street, two of them look like the same tree, the Schubert is purple in May or green in July, or one of them has turned on a day when a real one has not. Say which one, and what a real one has that it has not.
  - From: [V5.46](plans/V5.46-the-flowering-trees-of-yards.md) (F588)
- [ ] **The same → ⚙ → Detail: Lifelike → up to each trunk, and look up.**
  - Should see: the cherry's bark like polished copper, dark dashes across it and thin shreds peeling; the willow's in flat ridges up all its great limbs; the maple on a handful of leaning trunks. Above you leaves, flowers and berries on the ends of real twigs, and the buckeye's leaves like hands that hang.
  - Wrong if: a flower or a bunch hangs clear of its twig, a crown has a bald side, the lilac's plumes look like wax or like cloth, or something is the wrong size beside the person.
  - From: [V5.46](plans/V5.46-the-flowering-trees-of-yards.md) (F588)
- [ ] **Your own street: a yard you scanned before → 3D window → From the street.** Then go outside and look.
  - Should see: a Mayday, a purple chokecherry, an Amur Cherry, an Ohio Buckeye or a Laurel Leaf Willow that stands there as what it is, where it was a Pin Cherry, an aspen or another willow. Nothing has to be scanned again.
  - Wrong if: one is another kind than the real one. Right-click it on the map → *Tree details…* and say what its name is there, and what it really is.
  - From: [V5.46](plans/V5.46-the-flowering-trees-of-yards.md) (F588)
- [ ] **Do you know one of the eight well, from your own yard or your street? Open the first yard at the season it is now, and lay ours beside it.**
  - Should see: nothing that you would stop at.
  - Wrong if: its shape, a colour or a month is off. They were read from photographs by a session that has stood under none of them. The lilac's plumes may be a little large, how much cotton a willow has left in January is a guess, and the day each one turns in fall is right to a week or so.
  - From: [V5.46](plans/V5.46-the-flowering-trees-of-yards.md) (F588)

### The trees of an Edmonton street (V5.39)

The trees a town plants most are drawn as themselves since V5.39, where each was an aspen or a White Spruce. Before and now, drawn
without a graphics card, of a made-up street: [the picture](plans/V5.39/before-and-now.jpg). All eight stand round one house,
with the flowering ones of V5.46 on the lawn to its right, in
[`walks/the-trees-of-the-street.perma.geojson`](walks/the-trees-of-the-street.perma.geojson): File → Open… → Browse…

- [ ] **That yard → 3D window → 👁 Look → Reset view, which shows all of them at once → Season: May, then July, September and January. Then From the street.**
  - Should see: on the left of the walk a tall ash on a heavy, forking trunk, a small crabapple, deep pink in May, and a blue spruce, blue beside everything green; behind the house a narrow larch; on the right a white crabapple, a linden like an egg on a stick, three thin columns at the corner of the house, and a pine, orange high on its trunk. In September gold, orange and, on the pink one, dark purple. In January bare trees, the ash with brown bunches, and the larch without its needles.
  - Wrong if: two of them look like the same tree, the blue spruce is green, or the larch is green in January.
  - Since V5.50 each turns on its own days ([the picture](plans/V5.50/before-and-now.jpg)). In September the ash is half gold, the pink crabapple dark purple and the rest green yet. In October (⚙ → Time of year) the ash is bare, and the larch, the linden, the columns and the white crabapple are gold and orange. You know these streets: say which is a week early or late.
  - From: [V5.39](plans/V5.39-the-trees-of-the-street.md) (F585)
- [ ] **The same, July → ⚙ → Detail: Lifelike → 🚶 Walk → up to each trunk, and look up.**
  - Should see: the ash's leaves of seven leaflets, the linden's small hearts with pale strips and cream stars among them, the aspen's round ones, the pine's long needles in pairs and the larch's in tufts; each bark its own.
  - Wrong if: leaves hang clear of their twigs, a crown has a bald side or a hole through it, or leaves, bark or cones are the wrong size beside the person.
  - From: [V5.39](plans/V5.39-the-trees-of-the-street.md) (F585)
- [ ] **Your own street: a yard you scanned before (or Scan this area in Edmonton) → 3D window → From the street.** Then go outside and look.
  - Should see: the boulevard trees as the ones that stand there. Nothing has to be scanned again.
  - Wrong if: one is another kind than the real one. Right-click it on the map → *Tree details…* and say what its name is there, and what it really is.
  - From: [V5.39](plans/V5.39-the-trees-of-the-street.md) (F585)
- [ ] **That yard, if its street has many kinds of tree: does the 3D open and turn as quickly as it did?** Ctrl+Shift+F shows the frames a second.
  - Should see: about what it was. Without a graphics card it opened two seconds later with eleven kinds of tree than with five.
  - Wrong if: it stutters where it did not before. Say how many frames a second, and the Detail it was at.
  - From: [V5.39](plans/V5.39-the-trees-of-the-street.md) (F585)

### The Fly door

- [ ] **3D window → 🐝 Fly → look at where you start → fly at the house wall → press E.**
  - Should see: a start at the front of the yard facing a flower in bloom, not in the neighbour's yard. Flowers the creature drinks from carry a thin pulsing ring, not tall white posts. The wall stops you, the hint says "A wall: E flies you up and over the roof", and E climbs. Past the stage's edge you are drawn back.
  - Wrong if: you pass through the house, the rings wash a bed white or cannot be seen from across the lot, or the keys do nothing until you find out you must click the picture.
  - Since V5.33 a flight forwards turns round by itself a little past the garden, long before the stage's edge: *Small things in the 3D*, above.
  - From: [V4.01](plans/V4.01-what-feels-broken.md), [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md)
- [ ] **🐝 Fly → open the As: list → choose another creature → choose More… → in the Fly as… window click a few rows (internet on).**
  - Should see: the chosen creature's photograph with its credit beside the list. Fly as… lists the whole catalogue; rows with a photograph show it with its credit, and the card beside the list says which of this design's plants the creature is recorded on, or "no plant in this design is recorded as its food". Fly as… sits in front of the 3D window.
  - Wrong if: no photograph ever shows (the container never drew a real one; opened offline for the first time the list shows names only), or Fly as… opens behind the 3D window so nothing seems to happen.
  - From: [V4.03](plans/V4.03-the-three-doors-built.md), [V4.02](plans/V4.02-three-doors.md), [V4.18](plans/V4.18-the-flyover-presents.md)
- [ ] **🐝 Fly → As: → More… → in Fly as… click a dozen bees, butterflies and moths you know by sight, among them the Great Spangled Fritillary (internet on).**
  - Should see: each creature's own photograph with its credit beneath it, an adult where one may ship. V4.47 gave 675 animals their first photograph, many of them bees known only by their Latin names; a session looked at about a hundred and each was the right kind of animal, but no session can tell one mining bee from another. The fritillary's is an adult on bergamot, found under iNaturalist's name for it, *Argynnis cybele*. Some gall makers and leaf miners (up to 32, tiny flies, wasps and moths) show the gall or the mine they make: no adult's photograph of them may ship. Eight bees are a specimen on black from the USGS lab. The photographs from before V4.47 were not asked again, and some show a caterpillar (the Canadian Tiger Swallowtail's, the Pearl Crescent's).
  - Wrong if: a photograph shows a different animal, or a plant or a place with no animal in it and no gall or mine either, or a photograph has no credit.
  - From: [V4.47](plans/V4.47-the-animals-photographed-and-the-birds-read.md)
- [ ] **🐝 Fly → 🌸 Tour its year → time one month with a watch → press a move key during it.**
  - Should see: the flyer visits one flower of each kind in bloom for that creature, nearest first, then the month moves on, only through the months the creature flies. A month should take well under a minute (in software it ran at about a quarter speed). A move key holds the autopilot until a few seconds after your last key.
  - Wrong if: the month changes before every kind was visited, the tour sits in one month for 90 seconds (the safety timer), or it tours winter months for a bee out April to September.
  - From: [V4.01](plans/V4.01-what-feels-broken.md), [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md)
- [ ] **🐝 Fly → As: → More… → choose Bicoloured Sweat Bee → 🌸 Tour its year → when a month says nothing is in flower, move the pointer onto the hint and click Plant one.**
  - Should see: a line naming up to three plants that would flower then, each with a Plant one button (V4.01 worked out May and Philadelphia Fleabane for the example as it then was; it has been re-planted since, in V4.15). The tour waits while the pointer is on the hint. Plant one takes you to 🚶 Walk with that plant on the trowel.
  - Wrong if: the hint goes away before you can reach it, or the button cannot be clicked because the hint redraws under the pointer (five redraws a second, tested only under Node).
  - From: [V4.09](plans/V4.09-labels-and-plant-one.md), [V4.01](plans/V4.01-what-feels-broken.md)

- [ ] **Open the example yard → open the 3D window → 🐝 Fly → choose a bumble bee from the creature list (Hunt's Bumble Bee if it is listed), then a swallowtail, then a moth.**
  - Should see: the insect in the lower middle of the picture, seen from above and behind so its back faces you. The bee: a furry thorax, an abdomen in bands of its own colours (Hunt's is yellow, orange, orange, yellow, then black), two pairs of clear veined wings beating, antennae, legs trailing. The swallowtail: yellow wings with black stripes, a black border with pale spots, and tails on the hind wings. The moth: narrower wings swept back, a thick furred body, feathered antennae.
  - Wrong if: you see it tail first with its wings edge on, it fills the lower half of the picture like a windscreen, it sits behind the line of help text along the bottom, the wings are plain discs, a butterfly's wings are red where they should be orange or yellow, or the hair shimmers and crawls as you fly. Write the frames a second (Ctrl+Shift+F) with a bee and with none: the bee's coat is 3,000 hairs.
  - From: [V4.34](plans/V4.34-closer-to-life.md)
  - Since V5.30 a butterfly or a moth one flies as has its own species' colours on its body as well. Until then one brown was every butterfly's, and another every moth's.
- [ ] **In the Fly door, fly up to a daisy-like flower (a blanketflower or a coneflower in the front bed) until it is as big as your hand on the screen, then to a leaf beside it, then to a tall spike of flowers (fireweed, by the house at the back).**
  - Should see: petals that curve and are darker toward the middle, no two quite alike; a centre that is a bumpy dome, darker in the middle (a white anemone's or a rose's centre is a ring of small yellow stamens instead). On the leaf a paler line down the middle, fine veins running out from it, and one half a little brighter than the other. The spike made of separate flowers in slightly different tones with darker centres, darker toward its foot.
  - Wrong if: a flower or a leaf is black or pure white, every petal is one flat colour, a leaf has a pale stripe down the middle and nothing else at every distance, the veins flicker as you move, or the flowers are slower to appear than before. Tell me which of these looks worst to you: the flat spike of flowers is the one I would do next.
  - From: [V4.34](plans/V4.34-closer-to-life.md)

- [ ] **Open the example yard → open the 3D window → 🐝 Fly → fly slowly toward a tall spike of flowers (fireweed by the house, or any white or pink spike) from across the bed until it fills the picture, then back away.**
  - Should see: from far off the spike is a flat picture of its flowers; within about four metres it becomes separate flowers standing round a green stem, smaller toward the tip and still in bud at the very top, and you can fly round it. A flat-topped white cluster (yarrow, everlasting) becomes a low dome of small flowers on stalks; a rose on a shrub becomes one flower with a yellow centre. Backing away, they turn back into pictures.
  - Wrong if: a cluster vanishes or doubles as it changes, the change is a jump in size, place or colour that you notice without looking for it, clusters at the side of the picture flicker as you turn, or flying into a bed of flowers is slower than it was. Write the frames a second (Ctrl+Shift+F) inside a bed in flower. If you see the moment of change at all, say at what distance: that is the number a later release tunes.
  - From: [V4.35](plans/V4.35-flowers-near-the-eye.md)
- [ ] **3D window → 🚶 Walk → walk the gardener through a bed in flower so the plants lean away from him.**
  - Should see: the flowers on a leaning plant lean with it, whether they are near you (real flowers) or far (pictures).
  - Wrong if: a cluster stays upright while its plant leans, or a flat picture of the cluster appears beside the real flowers while the plant is leaning.
  - From: [V4.35](plans/V4.35-flowers-near-the-eye.md)

- [ ] **Open the example yard → open the 3D window → Season: August → 🐝 Fly → fly up to a blanketflower in the front bed until it is as big as your hand on the screen → go under it and look up → then look from the side. Then the same at a smooth aster, and at a wild strawberry in June.**
  - Should see: under every daisy-like head a small shallow green cup of narrow bracts in two rows, their tips flaring a little, and the stem going into the middle of the cup. Under a strawberry's flower, green pointed sepals showing between the white petals. From the side, the flower sits on its stem; nothing shows between the petals and the green.
  - Wrong if: a back looks like a green ball or a fat bulb under the head, a red or orange ring shows under a flower, the stem stops short of the cup or runs into the face of the flower, the green is much lighter or darker than the plant's leaves, or the frames a second (Ctrl+Shift+F) inside the front bed in flower are lower than before.
  - From: [V4.41](plans/V4.41-a-flower-has-a-back.md)
- [ ] **Main window → Plants panel → choose Prairie Coneflower → 3D window → 🚶 Walk → Plant → click the ground near you; the same for Sneezeweed, Purple Coneflower, Leafy Aster, Maximilian Sunflower and Yellow Mountain Avens → Season: August (July for the avens) → 🐝 Fly round each.**
  - Should see: the prairie coneflower's centre a tall brown column, the purple coneflower's a raised cone, the sneezeweed's a round ball. On the sneezeweed, the smooth aster and the prairie coneflower, every head below the top one on a thin green stalk that leaves the stem below the tip and rises to it, one head to each tip. The avens' flowers each on a thin stalk from the ground, standing over the mat.
  - Wrong if: a head hangs in the air beside its stem, a stalk starts beside the stem instead of on it, two flowers sit on one tip, or a column, cone or ball is flat or shows its facets from a metre away. Say how the leafy aster and the Maximilian sunflower look from where you would stand: the 3D draws those two from a shape, not from their records, and close up their stalks fan out from the crown like a bundle of sticks. The sneezeweed's longest stalks are 43 cm: say whether they read as a branched head or as sticks.
  - From: [V4.41](plans/V4.41-a-flower-has-a-back.md)

### Plants made by hand (V4.48)

**You need not place any of the plants named below (V4.79).** Two yards hold every
one of them, kin beside kin along a path: [`walks/the-flowers.perma.geojson`](walks/the-flowers.perma.geojson)
and [`walks/the-trees-and-shrubs.perma.geojson`](walks/the-trees-and-shrubs.perma.geojson).
Save them to your computer, then File → Open… → Browse… → choose one → View → 3D
Preview… → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk, and follow the path. They
need V4.79 or later: an older version opens them with the wrong plants. Place a
plant yourself only where a line asks for a bed, a pond or a slope.

- [ ] **Place a Prairie Crocus, a Wild Bergamot, a Three Flowered Avens, a Fireweed and a Smooth Aster a metre apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each → Season: April, then June, July, September.**
  - Should see: each plant as on its sheet in `docs/plans/V4.48/`. In April the crocus is a low posy of pale furry goblets, violet outside, a yellow boss inside; in June its feathered seed globes stand over a mound of cut leaves. In July the bergamot is a leafy clump topped with shaggy lilac mops round dark middles, and fireweed a spire with pods below, four-petalled magenta flowers and hanging buds; in May the avens hangs red urns with a star behind each, and in July it is smoke. In September the aster is a spray of lavender stars with small yellow and red middles.
  - Wrong if: any of the five is still the old model (a pink ball on a wire, round pink discs up a spike), a plant is drawn twice (old and new together), flowers float off their stems, or a plant vanishes at some month.
  - From: [V4.48](plans/V4.48-five-plants-by-hand.md)
- [ ] **The same yard → 🚶 Walk → back away from the plants to about 8 m, then walk slowly toward them, watching one plant.**
  - Should see: from far off a lighter version of each plant in the same place, size and colours; at about 5 m (3 m at Balanced) it becomes the whole plant without jumping or changing size.
  - Wrong if: the plant pops visibly (changes height, width or colour), flickers between the two as you stand at the edge, or for a moment both or neither are drawn.
  - From: [V4.48](plans/V4.48-five-plants-by-hand.md)
- [ ] **The same yard → 🐝 Fly → fly to within a hand of a crocus in April and of an avens in July → Ctrl+Shift+F.**
  - Should see: the crocus's silk as fine hairs along its stalk and past its sepals' edges; the seed feathers as thin threads with barbs. The readout's frames a second no lower than beside an ordinary plant.
  - Wrong if: the hairs are hard white blocks or sparkle as you move, a hair card shows as a solid rectangle, or the frame rate drops sharply when several of these plants are near.
  - From: [V4.48](plans/V4.48-five-plants-by-hand.md)
- [ ] **The same yard → 👁 Look → click each of the five plants, near and far → 🚶 Walk → brush past them → drag When from the first summer to the tenth.**
  - Should see: a click opens the plant's card whichever version is drawn; the plants lean as the gardener passes and grow with the Year slider, flowers and leaves together.
  - Wrong if: a plant made by hand cannot be clicked when you are close to it, only its leaves or only its flowers lean or grow, or it stays one size through the years.
  - From: [V4.48](plans/V4.48-five-plants-by-hand.md)
- [ ] **The same yard on a windy site (a pin in the open) → 👁 Look → watch the bergamot and the fireweed for a few seconds → Time of day: Night.**
  - Should see: stems, leaves and flowers swaying together as one plant; at night the plants dim with the rest of the garden.
  - Wrong if: the leaves sway and the flowers stand still (or the reverse), a flower slides off its stem as it sways, or the five glow at night.
  - From: [V4.48](plans/V4.48-five-plants-by-hand.md)
- [ ] **Place a Canada Anemone, a Wild Strawberry, a Woodland Strawberry, a Lindley's Aster and a Meadow Blazingstar a metre apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each → Season: May, June, July, August, October.**
  - Should see: each plant as on its sheet in `docs/plans/V4.49/`. In June the anemone is a floor of deeply cut leaves at one height with round white flowers standing over it on thin stalks, and burs in August. In May each strawberry is a low rosette of three-part saw-toothed leaves with round-petalled white flowers among them; in July red fruit hangs and red runners lie out over the ground with a small plant at each end (the woodland one brighter green, its fruit longer). In August Lindley's aster is a few red stems of pale stars with air between the rays, and the blazingstar one leafy stalk topped by shaggy purple buttons with dark middles, the topmost open first.
  - Wrong if: any of the five is still the old model or drawn twice, a strawberry's runners end outside its own bed by more than a hand, the two strawberries cannot be told apart side by side, or the blazingstar's lower heads open before its top one.
  - From: [V4.49](plans/V4.49-the-next-five-by-hand.md)
- [ ] **Place a Boreal Yarrow, a Stiff Goldenrod, a Joe-Pye Weed, a Pink Pussytoes and a Giant Hyssop a metre apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each → Season: June, July, August, October, January.**
  - Should see: each plant as on its sheet in `docs/plans/V4.50/`. The yarrow's top is a white cap of small flowers set close, its leaves feathers; the goldenrod's a gold dome on a stout grey-leaved stem; Joe-Pye weed stands as separate dark stalks with whorls of four leaves and wide dusty-pink tops; the pussytoes is a silver mat a finger high with pink-and-white knots on thin woolly stems; the hyssop a clump of square stems with paired toothed leaves and fuzzy lavender spikes that turn brown from the foot. In January the tall four stand dry, holding their tops.
  - Wrong if: a top is a wire frame with specks on it (the heads not close), the pussytoes' leaves show as a few pale shards on the ground, the tops' heads float off their branches, or the hair on the yarrow's and the pussytoes' stems shows as solid white strips.
  - From: [V4.50](plans/V4.50-the-last-starred-herbs.md)
- [ ] **Place a Field Chickweed, a Stiff Sunflower, an Evening Primrose, a Blanketflower and an Elegant Goldenrod a metre apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each → Season: June, July, August, October.**
  - Should see: each plant as on its sheet in `docs/plans/V4.51/`. The chickweed is a low loose mat with small white trumpet flowers just over it; the sunflower a few tall bare red stems, leaves in pairs low down, one golden head each with broad oval rays and a dark middle; the primrose a leafy stem ending in a spire with seed cases below, a few lemon flowers and upright buds above; the blanketflower a clump of leaning stems with yellow toothed rays round a red dome; the goldenrod leafy stems ending in gold plumes of arching branches.
  - Wrong if: the chickweed is a ring with a bare middle or its flowers stand high over the leaves, the blanketflower's teeth float off the ends of its rays, the goldenrod's plume is wire with specks, or the primrose's flowers open above its buds.
  - From: [V4.51](plans/V4.51-the-plants-planted-most.md)
- [ ] **Place a Bearberry, a Harebell, a Prairie Goldenrod, a Swamp Aster and an Early Blue Violet a metre apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each → Season: May, July, August, October.**
  - Should see: each plant as on its sheet in `docs/plans/V4.52/`. The bearberry is a low mat of leafy shoots with round-ended leaves, pink-mouthed urns hanging at the shoot tips in May and red berries there from August; the harebell a clump of wiry stems with nodding, nearly closed violet bells and upright buds; the goldenrod a few stems with narrow leaves, most of them low, and a tight gold plume; the aster tall purple stems leafy to the top with many-rayed blue-violet heads; the violet a tuft of heart-shaped leaves with flowers on hooked stalks just over it, the lowest petal white and lined.
  - Wrong if: the bearberry's flowers or berries stand on bare stalks over a flat mat, or the mat is a ring with an empty middle; the harebell's bells are open cups; the violet's leaves are long ovals or its lowest petal is plain; the aster is bare poles; or walking up to the bearberry makes the view stutter where the other four do not.
  - From: [V4.52](plans/V4.52-five-more-of-the-most-planted.md)
- [ ] **Open a design → View → 3D Preview, and count the seconds until the yard appears. Then place ten plants made by hand close together → Detail: Lifelike → 🚶 Walk → walk among them.**
  - Should see: the preview opens as quickly as it did before the plants made by hand (the viewer now loads sixteen more files at its start, and will load about thirty when the list is done); walking among ten whole plants is as smooth as walking among ten others.
  - Wrong if: the preview is seconds slower to open than it was, or the walk stutters among made plants and not elsewhere. Either says the models want packing into fewer files or a smaller budget before 200 more are made.
  - From: [V4.53](plans/V4.53-the-by-hand-process-reviewed.md)
- [ ] **Place a Boreal Yarrow, a Fireweed, a Smooth Aster, a Harebell and a Bearberry two metres apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk. Stand eight metres back and look; walk slowly up to them; walk a circle round them at eight metres; then leave Walk and look straight down on them.**
  - Should see: from eight metres each plant as full as it is close to (the yarrow all its stems and heads, the bearberry a leafy patch), in the same colours and about as bright. Walking in, each plant changes once, at about five metres, from a picture of itself to itself. From overhead each is a rosette or a patch, not a line.
  - Wrong if: a plant at a distance is a flat square, has a hard pale or dark box round it, or is much brighter or darker than the same plant close to; the change at five metres is a jump you notice every time (say so: it can be made a fade); a plant flips between two pictures as you stand still, or jumps as you walk round it more than you can live with; from overhead a plant is a thin line or is missing; a far plant stands still in a wind that moves everything round it and that bothers you.
  - From: [V4.54](plans/V4.54-the-made-plants-from-a-distance.md)
- [ ] **Place a Canada Wild Rye, a Purple Oat Grass, a Rocky Mountain Fescue, a Blue Grama, a Sprengel's Sedge, a Wild Blue Flax and a Prairie Sagewort a metre apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each → Season: May, June, July, September, January.**
  - Should see: each plant as on its sheet in `docs/plans/V4.55/`. The wild rye a leafy clump with bristly spikes nodding among its upper leaves; the oat grass a low dark tuft with thread stems hanging a few purple, green and white spikelets; the fescue a grey-green dome with its small heads just clear of the blades; the grama's purple combs held out like flags, cream threads hanging under them in July; the sedge's stems arching over, loose spikes hanging from them; the flax a sheaf of wiry leafy stems with a dozen or so round-petalled blue flowers, buds above and round seed cases below; the sagewort a silver mat with spires of small grey heads, each with a yellow middle. In January the grasses and sedges stand straw-coloured in the snow.
  - Since V5.34 the blades of the wild rye, the oat grass, the fescue and the grama hang over at their ends, which those sheets do not show: *Grass that bends, and plants that differ*, above.
  - Wrong if: a head is a solid lozenge or a wire with specks; the fescue's or the grama's heads stand far above the leaves; the flax is a blue dome; the sagewort is stems with no mat under them; any of the seven is drawn twice (the old tuft showing through); or a thread-thin stem (the oat grass's, a rush's) shows as a row of dashes close to (it does in the pictures made here, and nobody here can tell whether that is the software drawing).
  - From: [V4.55](plans/V4.55-three-families-by-several-hands.md)
- [ ] **With those seven still placed → ⚙ → Detail: Balanced (the default) → 🚶 Walk → stand three to four metres from the fescue and the grama and look at them; then step back to eight metres.**
  - Should see: in V4.55 itself, not what it should be: a dark blotchy bowl under a haze of dots (`docs/plans/V4.55/far-pictures-of-three-grasses-from-3m.jpg`). **From V4.56**: a soft tussock of fine blades, a little heavier than the plant is close to, with no dots and no dashes (`docs/plans/V4.56/from-3-metres.jpg`, the middle column), and the same from eight metres.
  - Wrong if: in V4.56 or later it still looks like the left column of that sheet (the canvas is then keeping one sample a pixel: say so, with the graphics card's name); or the far plants are now thin and pale where the sheet has them full (the card's driver turns a share of a pixel into samples another way than the one this was set on: one number moves); or a far tussock's flat bottom, a bowl where the plant is a fan, is what you notice.
  - From: [V4.55](plans/V4.55-three-families-by-several-hands.md), mended in [V4.56](plans/V4.56-the-far-pictures-soft.md)
- [ ] **Any design with plants made by hand → View → 3D Preview → look across the yard, then orbit slowly from level to overhead.**
  - Should see: far plants with soft edges, as full as on `docs/plans/V4.56/from-7-metres.jpg`; as the view rises, each plant passing smoothly from its side picture to its picture from above.
  - Wrong if: far plants have hard stair-stepped edges or a sparkle of dots (V4.56 should have ended both); a plant in flower seems to have twice its flowers from half way up (known in V4.56, ended in V4.61: a plant shows one picture at a time); or the preview uses much more memory than it did (every far picture is a step finer).
  - From: [V4.56](plans/V4.56-the-far-pictures-soft.md)
- [ ] **Place a Chokecherry → View → 3D Preview → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to its outer leaves at eye height → Season: May, then July, August, October.**
  - Should see: as `docs/plans/V4.57/sheet_may_lifelike.jpg` and `sheet_year_lifelike.jpg`, the lower rows. In May a dense white cylinder of small round-petalled flowers at the end of most outer shoots, at every angle. In July hanging strings of green berries, the first of them red. In August sparse strings of black berries on red stalks with red ones among them, each with a point of light. In October dried strings on the bare twigs.
  - Wrong if: a cluster floats in the air beside the leaves or all of them stand bolt upright; the berries are a maroon blob (the old drawing) or are drawn as well as the new ones; the black berries look matte whatever the light (the shine is painted: say if it does not read); a raceme looks too large or too small among its leaves (it is drawn as much larger than life as the leaves are, your "enlarged to match": one number).
  - From: [V4.57](plans/V4.57-parts-on-the-crown.md)
- [ ] **Place a Marsh Violet, a Western Canada Violet, a Dwarf Raspberry, a Dewberry, a Long-fruited Anemone, a Cut-leaved Anemone, a Littleleaf Pussytoes, six Field Pussytoes, a Greater Northern Aster and a Showy Aster a metre apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each → Season: May, June, August, January.**
  - Should see: each plant as on its sheet in `docs/plans/V4.58/` (`_ten.jpg` has all ten). The marsh violet's four plain pale petals and striped lowest one; the Western Canada violet white with leaves up its stems; the dwarf raspberry's separate crinkled magenta petals, and never a fruit on a shoot that is in flower; the dewberry's leaves striped by their own folds; the anemones' flowers on long bare stalks, the long-fruited one's thimble going to wool; the pussytoes' white heads in tight knots, and among six field pussytoes both kinds (each plant is one or the other by a coin): white buttons with dark red-brown pins, and taller white brushes; the asters' rays as blunt straps, the greater northern's curling in at the tip.
  - Wrong if: a ray or a petal ends in a point where its sheet has it blunt; the dewberry's leaves look like folded paper or shimmer as you walk; the field pussytoes' leaves have a hard white outline that is all you see, or flicker; all six field pussytoes are one kind; a plant is drawn twice (the old drawing showing through); or, from across the yard, the pussytoes are stems with no mat under them, or a female one turns into a male (both known until V4.61, which ends them).
  - From: [V4.58](plans/V4.58-ten-flowering-kin.md)
- [ ] **Place a Common Alumroot, a Bishop's Cap, a Heart-leaved Alexanders, a False Solomon's Seal, and four each of Veiny Meadow-Rue and Tall Meadow Rue, a metre and a half apart → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each → Season: June, July, August, September, January.**
  - Should see: each plant as on its sheet in `docs/plans/V4.60/` (`_six.jpg` has all of them, `_sexes.jpg` the meadow-rues' two sexes). In June the alumroot's yellow-green bells, each with a red dot at its mouth; the bishop's cap's round scalloped leaves with thread-thin wands over them, and, stooping to within half a metre, a green-centred flower ringed with fine threads; the Alexanders' lemon heads of closed little balls; the false Solomon's seal's open white plumes at the ends of arching stems. Among the meadow-rues both kinds: hanging flowers (yellow rods on the veiny one, white brushes on the tall one), and small green stars. In August the female meadow-rues carry grains and the males bare stalks; in September the false Solomon's seal's berries are red.
  - Wrong if: the thinnest parts (the bishop's cap's threads, the meadow-rues' stamens, the plume's) sparkle or come and go as you walk between two and five metres; the white flowers are a glare with no shape in full sun; all four of a meadow-rue are one kind (three alike or more is common with a coin: four alike is one in eight); from across the yard a green meadow-rue turns into a yellow or white one (known in V4.60, ended in V4.61); or the frame rate falls beside a dozen of them and not beside a dozen bergamots.
  - From: [V4.60](plans/V4.60-six-flowering-plants-four-models.md)
- [ ] **Place six Pussy Willows three metres apart → View → 3D Preview → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to the twigs of each at eye height → Season: January, March, April, May.**
  - Should see: as `docs/plans/V4.59/sheet_march_lifelike.jpg`, `sheet_sexes_april_lifelike.jpg` and `sheet_year_lifelike.jpg`, the lower rows. In March every twig beaded with white furry ovals a centimetre long, each out of a dark scale, on slender yellow-brown twigs, and the crown silvered from across the yard. In April most of them opened, the rest still white: on some plants grey-green bristly cylinders (the females), on the others cream puffs with yellow dots (the males), and from across the yard the two are grey-green and cream-yellow (`sheet_row.jpg`). In May the females carry green spiky seed heads among the young leaves and the males nothing. In January small dark buds along the twig tips.
  - Wrong if: the buds look like snow or beads and not fur (the fur is drawn only within about a metre: say if it does not read); the old large white cards still show, alone or as well; the catkins float off the twigs; all six are one sex (each plant is a coin by where it stands, so six alike is three chances in a hundred: three alike is one in four, which is the question in the backlog's table); or the winter crown is heavier or oranger than its neighbours' (its twig tips are drawn in the photographs' yellow-brown).
  - From: [V4.59](plans/V4.59-the-pussy-willow-both-sexes.md)
- [ ] **With those Pussy Willows in March → stand ten metres off and walk slowly up to one; then ⚙ → Wind: strong; then Ctrl+Shift+F for the frame-rate readout, stand among their twigs, and step Season from January to June.**
  - Should see: from across the yard the crown pale and flecked white (tan and white at the default Detail); at about four metres (2.6 m at the default Detail) each twig changes from a picture of itself to itself in the same place; in wind the catkin twigs ride with the stems they sit on; the frame rate among the twigs about what it is beside another shrub.
  - Wrong if: the twigs shimmer or crawl as you walk (a picture's card lies along the body's own twig); the crown thins or thickens sharply at the change; in wind a twig swings apart from its stem; or the frame rate drops beside a willow from January to May and not in summer (known and measured: a willow has 900 twig ends in reach and fills the parts' own limit, 27% to 45% more triangles there: one number, say if it must come down); or each new month hitches for a moment more than once.
  - From: [V4.59](plans/V4.59-the-pussy-willow-both-sexes.md)
- [ ] **Place a Saskatoon Berry, a Pin Cherry, a Round-leaved Hawthorn, a Sandbar Willow, and four each of Bebb's Willow, Basket Willow and Balsam Poplar, five metres apart → View → 3D Preview → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to the outer twigs of each at eye height → Season: April, May, June, August, October.**
  - Should see: as the lower rows of the seven sheets in `docs/plans/V4.62/`. In May the Saskatoon's narrow white straps with air between them, the Pin Cherry's branch ends massed white, the Hawthorn's flat-topped clusters of broad petals. In August hanging Saskatoon berries, blue-purple with rose-red ones among them; small bright cherries on long stalks; orange haws standing out on stiff stalks, still there on the bare twigs in October. In April the poplars: on some, wine-red and gold catkins hanging from red-brown buds (males), on others strings of green beads (females). In June Bebb's Willow in white silk with tan curls. On the trees, flowers and fruit at eye level and not only at the top.
  - Wrong if: a cluster hangs in the air past the last leaf; a tree's top is laden and its lower branches bare; the Saskatoon's berries read as red from across the yard, not purple; the hawthorn's flowers are little white crosses from four metres; the poplars' catkins hang from nothing (their twigs vanish edge on in V4.62: V4.63 and V4.64 mend it); or the frame rate drops beside a Pin Cherry in May and not beside its neighbours.
  - From: [V4.62](plans/V4.62-seven-kin-of-two-shrubs.md)
- [ ] **With that Chokecherry in May → stand eight metres off and walk slowly up to it; then ⚙ → Wind: strong, and stand a metre from its leaves; then August, Ctrl+Shift+F for the frame-rate readout, and stand beside it.**
  - Should see: from across the yard the crown flecked white; at about four metres (2.6 m at the default Detail) each cluster changes from a picture of itself to itself, in the same place at the same size. In wind the clusters ride with the leaves they sit among. Beside it in August the frame rate is about what it is beside another shrub.
  - Wrong if: the clusters flash, jump or change brightness sharply at the change (a small step in tone is known: the picture was taken under an even sky); in wind the clusters stand still or swing apart from their leaves; the frame rate drops beside it in August and not beside its neighbours (fruit near the eye is new work for the card: a fifth to a third more triangles there), or the view steps its own Detail down.
  - From: [V4.57](plans/V4.57-parts-on-the-crown.md)
- [ ] **Open a design with fifteen or more kinds of plant made by hand → View → 3D Preview → drag Season slowly through the year.**
  - Should see: each month appears as quickly as it did before V4.54.
  - Wrong if: the view hitches at each month that changes how the plants look (a made plant's far pictures are made the first time each of its stages is needed, a sheet a species; fifty-nine herbs are made now, and since V4.61 a sheet holds sixteen pictures and not nine).
  - From: [V4.55](plans/V4.55-three-families-by-several-hands.md)
- [ ] **Place two or three each of Fireweed, Canada Wild Rye, Wild Bergamot, Heart-leaved Alexanders, Prairie Crocus, Pink Pussytoes and Rocky Mountain Fescue, a metre apart → View → 3D Preview → Season: July → look at them from where the view opens; then ⚙ → Detail: Lifelike → 🚶 Walk → stand eight metres off, still, for a few seconds.**
  - Should see: as the middle rows of `docs/plans/V4.61/bed_open.jpg` and `bed_walk.jpg`: each plant itself, with flowers over leaves over the ground, as if it were drawn whole.
  - Wrong if: anything floats over a plant (a rosette, a flat plate: V4.54 to V4.60 did this); a plant is a pale double of itself; the far plants are clearly paler or blurrier than the ones by your feet; or a mat is a line.
  - From: [V4.61](plans/V4.61-the-far-pictures-from-where-the-eye-is.md)
- [ ] **The same plants → 🚶 Walk → walk a slow circle round them at eight metres, watching one tall plant; then 👁 Look → turn the view from level to straight overhead and back.**
  - Should see: about eight times round the circle the plant becomes the next picture of itself, in a quarter of a second, and stays as it is between; as the view rises it changes twice, at about 28 degrees and somewhere past 50.
  - Wrong if: the changes catch your eye as jumps (say whether slower or finer would be better: `fade` is one number, more pictures cost memory); a plant goes back and forth while you stand still; the thin parts of far plants sparkle as you move (one number again, `sharp`); or a far plant standing still in a wind that moves the near ones bothers you.
  - From: [V4.61](plans/V4.61-the-far-pictures-from-where-the-eye-is.md)
- [ ] **Place a Paper Birch, a Balsam Poplar and a Trembling Aspen eight metres apart, away from the middle of the yard → View → 3D Preview → Season: January → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to each trunk until it fills half the view → Year: 3, then 7, then 20.**
  - Should see: as the lower rows of `docs/plans/V4.63/paper_birch.jpg` and `balsam_poplar.jpg`. At year 3 the birch is a copper-brown sapling; by year 7 its trunk has turned white with warm patches; at year 20 it is white paper with dark dashes across it, a few slips of paper rolled back, a dark brow over each limb and a dark broken foot, under dark red-brown twigs. The poplar goes from smooth grey-tan to pale ridges with dark cracks between them. The aspen is pale with fine creases and black eyes.
  - Wrong if: a trunk is a smooth pipe with soft bands (that is how every trunk in a yard was until V4.63); the pattern slides or swims on the trunk as you walk; there is a seam up one side; the dashes are clearly too large or too small beside a leaf; or the birch at year 3 is already white.
  - From: [V4.63](plans/V4.63-bark-on-its-own-stem.md)
- [ ] **Place a Red Osier Dogwood, a Saskatoon Berry and a Woods' Rose three metres apart → View → 3D Preview → Year: 10 → Season: January → ⚙ → Detail: Lifelike → 🚶 Walk → stand eight metres off; walk slowly round them; then walk up to the rose until a cane fills the view.**
  - Should see: from across the yard each is a full soft haze of fine twigs, the dogwood crimson, the same from every side. Close up the rose's dark wine canes carry straight tan prickles along both edges, and every branch thins to its tip.
  - Wrong if: the twigs shimmer or crawl as you walk; far twigs are as dark and thick as black wire (the canvas is not multisampled on that card: say which card); twigs come and go as you circle; there is a dark band across the foot of each stem; or a cane's prickles turn with you like a paper cut-out in a way that bothers you.
  - From: [V4.63](plans/V4.63-bark-on-its-own-stem.md)
- [ ] **Open a design with a birch, a poplar, a rose and a spruce in it → View → 3D Preview, once, from a cold start.**
  - Should see: it opens as quickly as it did.
  - Wrong if: the first opening takes noticeably longer than V4.61's (each bark's pattern is painted once, the first time a plant wears it: about a second for all of them here).
  - From: [V4.63](plans/V4.63-bark-on-its-own-stem.md)
- [ ] **Place a Saskatoon Berry, a Red Osier Dogwood, a Woods' Rose, a Silverberry, a Shrubby Cinquefoil and a Paper Birch four metres apart → View → 3D Preview → Year: 10 → Season: July → ⚙ → Detail: Lifelike → 🚶 Walk → stand twenty metres off and walk slowly up to each until its leaves fill the view.**
  - Should see: as the right halves of `docs/plans/V4.64/july.jpg`. Leaves the size of real ones (a Saskatoon's four centimetres, where they were twelve), many of them, each lying its own way: some dark, some catching the sun, some showing a pale back. The silverberry silver-grey, the cinquefoil a mound of small cut leaves, and every green a leaf's: a little yellower than in V4.63, none of them olive. From twenty metres each crown is as full as it is close up.
  - Wrong if: the crown shimmers or crawls as you walk toward it (between about four and ten metres the leaves pass from soft edges to whole ones: say at what distance); a fine screen of dots lies over the leaves close to (the canvas keeps one sample a pixel on that card: say which card); a crown is thin or see-through from across the yard; or from a hand's breadth away a card seen nearly edge on is a bundle of thin parallel streaks (known; say if it bothers you).
  - From: [V4.64](plans/V4.64-leaves-at-their-true-size.md)
- [ ] **The same plants with a Pin Cherry and four Pussy Willows → step Season through January, March, April, May, August, September, October.**
  - Should see: as `docs/plans/V4.64/seasons.jpg` and `blossom.jpg`. January: every crown a soft haze of fine grey-brown twigs with buds, the dogwood red. March: the willows beaded with silver. May: small folded fresh leaves, the Saskatoon and the Pin Cherry white all over from any distance. August: berries among the leaves, plain to see from a metre and only dark dots from four, being a centimetre across. September and October: each leaf turning in its own time, then bare.
  - Wrong if: a laden shrub looks bare of berries from where you would stand to look at one (say how far off; they could be drawn a little larger than life); a shrub in flower is white only at its outermost tips, or cream; winter twigs are black wire, or orange; the plants in January are different plants from July's (the branches should stand where they stood); or stepping the month stops the view for more than about half a second (each kind's pictures are taken again: 0.4 s for ten kinds here).
  - From: [V4.64](plans/V4.64-leaves-at-their-true-size.md)
- [ ] **Open your fullest design → View → 3D Preview → ⚙ → Detail: Lifelike → Ctrl+Shift+F for the frame-rate readout → 🚶 Walk along its trees and shrubs, in July and again in January.**
  - Should see: about the frame rate you had before V4.64 in July; in January about July's (winter crowns had no twigs before and cost half).
  - Wrong if: it is clearly slower, or the view steps its own Detail down where it did not. Measured only in software here, where most close views got cheaper and a dogwood at a metre a sixth dearer.
  - From: [V4.64](plans/V4.64-leaves-at-their-true-size.md)
- [ ] **Place a White Spruce, a Black Spruce, a Jack Pine and a Tamarack eight metres apart, and a Common and a Creeping Juniper in front → View → 3D Preview → Year: 20 → Season: July → ⚙ → Detail: Lifelike → 🚶 Walk → stand thirty metres off, then walk slowly up to each until its needles fill the view.**
  - Should see: as the middle rows of the sheets in `docs/plans/V4.65/`. From thirty metres each is known by its outline: the white spruce a full cone, the black spruce a narrow column with a club at its top, the pine a rounded head on a bare bole, the tamarack light and feathery. Close to, needles all round each twig, the pine's in pairs in tufts; lime-green cones hanging high in the white spruce, shut tan and grey ones along the pine's branches, blue and green berries on the junipers. Neither juniper has a bare middle.
  - Wrong if: the needles shimmer or crawl as you walk up (say at what distance); a tree is see-through from across the yard; the tiers look like stacked plates; cones float off their twigs or look like beads; a juniper's edge hangs above the grass; or a green is wrong beside the real tree (say which way: too blue, too grey, too dark).
  - From: [V4.65](plans/V4.65-the-conifers.md)
- [ ] **The same six → step Season through January, May, September, October; then Year: 3, 7, 12, 20.**
  - Should see: in January the junipers olive and bronze, the tamarack bare with its old cones on it, the spruces' cones brown. In May the tamarack's young cones wine-red among fresh needles. In September the tamarack gold. Through the years the young pine is a cone with limbs to the ground and the old one a bare bole with a rounded head; small trees have no cones.
  - Wrong if: a juniper in January looks dead rather than bronze; the tamarack being bare by the middle of October bothers you (the season engine drops every plant's leaves by the 14th at Edmonton, and a real tamarack is often gold after that: yours to change); or a tree changes shape in a jump between two years.
  - From: [V4.65](plans/V4.65-the-conifers.md)
- [ ] **Place a Red Osier Dogwood, a Highbush Cranberry, a Shrubby Cinquefoil, a Woods' Rose and a Prickly Wild Rose four metres apart → View → 3D Preview → Year: 10 → Season: June → ⚙ → Detail: Lifelike → 🚶 Walk → stand ten metres off and walk slowly up to each until its flowers fill the view.**
  - Should see: as the upper rows of the sheets in `docs/plans/V4.66/`. The cranberry's flat heads have a ring of large pure white false flowers round a mound of small cream ones. The dogwood's are small cream domes of four-pointed stars. The cinquefoil's petals are round and butter yellow. The roses have a gap between each petal and a ring of gold, Woods' mauve-pink, the Prickly deeper. Each shrub is as flowery from ten metres as from one.
  - Wrong if: a rose's pink is wrong on your screen (say which way: too purple, too salmon, too strong; it was set from a picture drawn without a graphics card); the cranberry's small flowers or the roses' stamens sparkle as you move; flowers appear or vanish as you walk up; or the frame rate drops beside the cranberry, which is the dearest of them.
  - From: [V4.66](plans/V4.66-roses-and-plates.md)
- [ ] **The same five → step Season through August, September, October, January.**
  - Should see: in August the dogwood's porcelain-white berries on red stalks, in September the cranberry's hanging bunches of clear red ones, on the roses round orange-red hips with a dry beak (the Prickly's long and hanging). In January the hips dark and wrinkled, a few shrunken cranberries on brown stalks, and brown star-shaped cups all over the bare cinquefoil.
  - Wrong if: berries look like beads or plastic; the cinquefoil's winter cups look like dead leaves from across the yard; or you think a fruit should be easier to see from where you stand (all of it is life size, so a berry is a speck from four metres).
  - From: [V4.66](plans/V4.66-roses-and-plates.md)
- [ ] **Place a Silverberry, a Saskatoon, a Red Osier Dogwood, a Pussy Willow and a Common Snowberry five metres apart, and a Balsam Poplar, a Trembling Aspen and a Paper Birch ten metres apart behind them → View → 3D Preview → Year: 10 → Season: January → ⚙ → Detail: Lifelike → 🚶 Walk → look at each from the path, then walk up to it. Then Year: 25.**
  - Should see: as the January pictures of the sheets in `docs/plans/V4.67/`. Each shrub forks again and again from a few stems to fine twigs and has a shape of its own: the silverberry open and crooked, the dogwood a vase of straight red stems, the willow tall and tufted, the snowberry a fine tangle. At year 25 the poplar has a heavy trunk far up into its crown and thick limbs, the aspen a slender one.
  - Wrong if: a shrub still looks like a bundle of poles; the poplar is still too thin, or now too thick (say which); a branch ends in the air or floats; a stem's foot stands clear of the ground on a slope; thin twigs shimmer as you walk; or a tree changes shape in a jump between two years.
  - From: [V4.67](plans/V4.67-how-they-branch.md)
- [ ] **Add a Highbush Cranberry, a Low-bush Cranberry and a Prairie Rose → Season: July → walk up to each until its leaves fill the view → then stand under the poplar and look straight up.**
  - Should see: the highbush's leaves with three pointed lobes like a small maple's, the low-bush's broader with shallow ones, some with none. The rose's lowest leaves lie on the grass. Overhead, leaves all across the poplar's crown.
  - Wrong if: a cranberry's leaf still looks like a pleated fan, or its veins are too strong; leaves are cut off in a straight line along the grass; or leaves overhead thin out or vanish as you turn your head.
  - From: [V4.67](plans/V4.67-how-they-branch.md)

- [ ] **Place a Common Snowberry, a Western Snowberry, a Bracted Honeysuckle, a Silverberry and six Canada Buffaloberries, three metres apart → View → 3D Preview → Year: 8 → ⚙ → Detail: Lifelike → 🚶 Walk → Season: June → start ten metres off and walk up to each until a twig fills the view.**
  - Should see: as the lower rows of the five sheets in `docs/plans/V4.68/`. The Common Snowberry's small bells are pink outside and white inside; the Western's white and open with their threads showing; the honeysuckle's flowers are pairs of yellow tubes on one stalk, held by green bracts; the Silverberry's twigs are lined with small yellow and silver flowers.
  - Wrong if: a shrub comes into flower only as you get near; its flowers jump as you walk the last metre and a half; the Silverberry's hundreds of small yellow flowers shimmer; or the picture slows when you stand among the five.
  - From: [V4.68](plans/V4.68-berries-in-the-axils.md)
- [ ] **The same → step Season through April, July, August, September, January.**
  - Should see: in July some buffaloberries set with clear red berries and others with none (they are male); in August two black berries before wine-red bracts on the honeysuckle, and silver berries along the Silverberry's twigs; in September white berries in uneven knots on both snowberries; in January the Common's still white, the Western's gone black, and dry brown bracts on the honeysuckle.
  - Wrong if: every knot of snowberries looks alike; the honeysuckle's red is not the red of the plant you know; or a berry hangs in the air clear of any twig.
  - From: [V4.68](plans/V4.68-berries-in-the-axils.md)

- [ ] **Place a Red Osier Dogwood, and a Twining Honeysuckle and a Blue Clematis half a metre from its middle on two sides; place another of each on open ground → View → 3D Preview → Year: 10 → Season: May for the clematis, June for the honeysuckle → ⚙ → Detail: Lifelike → 🚶 Walk → stand ten metres off and walk up to each until its flowers fill the view; look along the shrub as it sways.**
  - Should see: as the lower rows of the two sheets in `docs/plans/V4.69/`. Stems wind up into the dogwood and let its own leaves show between theirs. The honeysuckle's flowers stand in round green dishes made of two joined leaves, the open ones yellow, orange and red together with long yellow-tipped threads. The clematis's hang from hooked stalks: four pointed violet petals round a green-tan brush. Where there is nothing to climb each lies over the ground.
  - Wrong if: the vine and the dogwood sway apart; the vine floats off the shrub or is lost inside it; a knot of honeysuckle flowers does not read as flowers from a few steps back; or the clematis's flowers are too small to see from where you would stand (they are life size, 7 to 9 cm across, and violet specks from four metres: say how far off you want to see them).
  - From: [V4.69](plans/V4.69-the-two-vines.md)
- [ ] **The same → step Season through July, August, September, January.**
  - Should see: in July the clematis's flowers turned to round heads of curling silky tails, green-silver, then silver-white; in August the honeysuckle's dishes holding three to six clear red berries; in January bare tan stems with hanging tan heads and a few dried paper dishes.
  - Wrong if: the silky heads shimmer or sparkle as you move; they look like grey balls with no hairs; or either vine keeps its leaves in January.
  - From: [V4.69](plans/V4.69-the-two-vines.md)

- [ ] **Place four Wild Raspberries in a row a metre apart → View → 3D Preview → Year: 5 → Season: June → ⚙ → Detail: Lifelike → 🚶 Walk → stand ten metres off, walk up to them until one bunch fills the view, then walk along the row.**
  - Should see: as the lower rows of `docs/plans/V4.70/rubus_idaeus.jpg`. Canes standing apart, some upright, green and bristly, some brown and arching, leaves with a white underside where the wind or the slope turns them, and small white flowers with long pointed green sepals in loose nodding bunches.
  - Wrong if: the bristles sparkle or crawl as you move; the patch is see-through from a few steps back; the walk slows along the row (it is the dearest plant made so far: say what the readout of Ctrl+Shift+F says); or a plant changes shape as you come within five metres.
  - **Then tell me which looked too large.** Your note was "These appear smaller in the pictures than in the graphic". Here a flower is 1.5 cm across, a berry 1.2 cm and the plant 1.2 m by 0.9 m: if it still looks too large, it is the plant's recorded size that you meant.
  - From: [V4.70](plans/V4.70-the-wild-raspberry-whole.md)
- [ ] **The same → step Season through July, August, October, January.**
  - Should see: in July and August green, orange, pink and red berries in one bunch and a bare white cone where one has dropped; in October the leaves going from the older canes first; in January chestnut-red canes with pale prickles among grey dead ones.
  - Wrong if: the berries look like plastic beads, or every one in a bunch is the same colour.
  - From: [V4.70](plans/V4.70-the-wild-raspberry-whole.md)

- [ ] **Place a Paper Birch, a Green Alder, a Beaked Hazelnut and six Trembling Aspens → View → 3D Preview → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → walk up to a low branch of each → step Season through January, April, May, June, September.**
  - Should see: as the six sheets in `docs/plans/V4.71/`. In January short stiff catkins in twos and threes at the twigs' ends; in April or May the same ones long, loose and yellow, hanging straight down whichever way the twig runs; among the six aspens some with grey-pink woolly tassels and some with thin green ones; in September a birch's small brown cones, an alder's woody ones and a hazel's nuts in bristly husks with a beak.
  - Wrong if: any catkin sticks out sideways or stands up in its open season; a crown in April looks like a curtain; catkins float free of the twigs; or walking among them is slower in April than in July.
  - From: [V4.71](plans/V4.71-the-trees-whose-catkins-hang.md)
- [ ] **The same → Season: May → stand under a Balsam Poplar and look up.**
  - Should see: its catkins hanging straight down (some leaned with their twigs before).
  - Wrong if: they are at an angle to one another.
  - From: [V4.71](plans/V4.71-the-trees-whose-catkins-hang.md)

- [ ] **Place a Saskatoon, a Chokecherry and a Paper Birch → View → 3D Preview → Year: 10 → ⚙ → Detail: Lifelike → Season: July → 🚶 Walk → walk slowly past each within a metre, and once all the way round the saskatoon.**
  - Should see: leaves, not blades of grass, whichever side you are on; berries and flowers each at the end of a twig.
  - Wrong if: a spray of leaves flips, snaps or spins as you pass it; whole sprays wink out as you walk by; or a stub of twig with nothing on it sticks out of the crown. (Pictures here are still: this is the one thing none of them can show.)
  - From: [V4.72](plans/V4.72-the-currants-and-the-gooseberry.md)
- [ ] **Place a Wild Black Currant, a Wild Red Currant, a Bristly Black Currant and a Wild Gooseberry → the same → step Season through January, May, July.**
  - Should see: as the six sheets in `docs/plans/V4.72/`: in January prickly stems on the last two; in May hanging yellow-green bells, salmon-pink strings, flat cream-pink flowers, white bells at the joints; in July black, clear red, shining black and veined green berries.
  - Wrong if: the prickles are a grey fuzz from two metres; berries float clear of the shrub; or the leaves are striped like corduroy.
  - From: [V4.72](plans/V4.72-the-currants-and-the-gooseberry.md)

- [ ] **Place a Labrador Tea and a Velvet-leaf Blueberry a metre apart → View → 3D Preview → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → crouch to them (they are a metre and half a metre tall) → step Season through May, June, August, September, January.**
  - Should see: as the two sheets in `docs/plans/V4.73/`. In May rose bells hung under bronze leaves on the blueberry; in June round white heads with a fringe of threads on the tea; in August its tan capsules on arched stalks, and blue berries; in September the blueberry crimson; in January the tea's leaves hanging straight down the twigs, olive and rust.
  - Wrong if: the tea looks brown rather than green in summer; its white heads look like caps or snow from two metres; the threads sparkle; or its leaves do not hang in January.
  - From: [V4.73](plans/V4.73-the-heaths.md)

- [ ] **Place a Many-flowered Aster, a Late Goldenrod, a Flat-topped Goldenrod, a Gumweed and a Hairy Golden Aster a metre apart → View → 3D Preview → Year: 3 → ⚙ → Detail: Lifelike → 🚶 Walk → step Season through June, August, October, January.**
  - Should see: as the five sheets in `docs/plans/V4.74/`. In August a bush white with small daisies, a gold plume with thick arched fingers, flat gold tops at one level, yellow daisies on green hooked balls, and a low grey-leaved mound with yellow daisies. In October cream and tan brushes on all but the gumweed, whose brown balls keep their hooks into January.
  - Wrong if: a goldenrod's plume shows its branches like a comb; the small white daisies sparkle as you walk; walking among a drift of ten goldenrods stutters where a drift of asters does not (each is about 65,000 triangles in flower); or from five metres one looks paler than it did close up.
  - From: [V4.74](plans/V4.74-five-of-the-most-planted.md)

- [ ] **Place a Marsh Cinquefoil, a Slender Cinquefoil, a Tall Cinquefoil, a Silverweed, a Large-leaved Avens, a Yellow Avens, a Blue Columbine and a Hooded Ladies' Tresses a metre apart → View → 3D Preview → Year: 3 → ⚙ → Detail: Lifelike → 🚶 Walk → step Season through May, June, July, September, January.**
  - Should see: as the sheets in `docs/plans/V4.75/`. Wine-red stars on the Marsh Cinquefoil; yellow hearts on the Slender; cream cups on stiff stems on the Tall; a flat silver-backed mat with single yellow flowers on the Silverweed; round bristly balls on both avens by late summer; violet and cream columbine flowers nodding on thin stalks, then upright pods; small white spikes in three winding rows on the Ladies' Tresses.
  - Wrong if: a flower or a pod hangs in the air with no stalk to it; the silver leaves shine like metal; the columbine's flowers face the ground so far that only violet shows; or a plant changes shape at five metres.
  - From: [V4.75](plans/V4.75-nine-flowering-plants.md)
- [ ] **Draw a pond → place an Ivy-leaved Duckweed on it → View → 3D Preview → 🚶 Walk to its edge → Season: July, then January.**
  - Should see: in July small bright green leaves lying on the water in loose chains. In January snow over the ice, and no duckweed.
  - Wrong if: it floats above the water or cannot be seen at all; or it is still there in January. A Yellow Pond-lily on the same pond should show its pads too: until V4.75 no floating plant was seen on any pond.
  - From: [V4.75](plans/V4.75-nine-flowering-plants.md)

- [ ] **Place a Paper Birch, a Trembling Aspen, a Saskatoon, a Chokecherry and a Red Osier Dogwood five metres apart → View → 3D Preview → Year: 15 → ⚙ → Detail: Lifelike → Season: July → stand back 20 m with Walk, then watch for a minute.**
  - Should see: sky through the birch and the aspen in many small gaps, and not in three or four large ones; the three shrubs leafy nearly to the ground; berries and flowers always among leaves; and in the wind each plant leaning as one thing, its leaves fluttering where they are. Then walk up to the shrubs: smooth leaves, one twig to each spray of them.
  - Wrong if: leaves slide over the branches or lift off them; a plant's flowers or fruit move apart from its leaves; clusters of berries hang in the air beside a shrub, or jump as you walk round it; the birch looks thin or see-through; a crown seems frozen on a windy day; or a bare stick with berries on it stands out of a leafy bush.
  - From: [V4.76](plans/V4.76-trees-and-shrubs-across-a-yard.md)
- [ ] **Draw a garden bed about 4 by 3 m → plant Pink Pussytoes, Wild Strawberry, Bearberry and Silverweed in it, half a metre apart → View → 3D Preview → 🚶 Walk → back away to the far side of the yard. Then Look, from above. Then Season: April.**
  - Should see: the low plants in the bed from every distance and from overhead, thinning only as they get small; in April their rosettes. The lawn round the bed from wherever you stand.
  - Wrong if: the bed is bare earth from across the yard; the bed or the lawn flickers as you walk, or its edge crawls; the ground shows pale patches through the lawn; or you can see through a raised bed's soil to what is behind it.
  - From: [V4.76](plans/V4.76-trees-and-shrubs-across-a-yard.md)
- [ ] **Draw a pond → place a Yellow Pond-lily on it → View → 3D Preview → Season: July → 🚶 Walk to its edge, then away.**
  - Should see: round notched pads lying on the water with yellow flowers over them, from the bank and from across the yard.
  - Wrong if: flowers and no pads; or pads lying on the stones or the grass.
  - From: [V4.76](plans/V4.76-trees-and-shrubs-across-a-yard.md)
- [ ] **Scan a yard that has large trees on it (Placement → Yard → Already here → Scan this area, and keep the trees it finds) → View → 3D Preview → ⚙ → Detail: Lifelike → 🚶 Walk → stand under the widest one.**
  - Should see: its lowest limbs a little over head height where the crown is about as wide as the tree is high. A tall narrow one keeps a long bare trunk.
  - Wrong if: a wide tree stands on a tall bare pole; or limbs come down into a path or a roof.
  - From: [V4.76](plans/V4.76-trees-and-shrubs-across-a-yard.md)

- [ ] **Place three Sandbar Willows two metres apart, and a Pin Cherry and a Trembling Aspen five metres from them → View → 3D Preview → Year: 15 → ⚙ → Detail: Lifelike → 🚶 Walk → walk round the willows, then up to each trunk → step Season through January, May, July.**
  - Should see: the willows as one thicket of upright wands, leafy to the ground, red-brown in winter; the cherry's bark satin grey with small dark eye-shaped marks lying across it, and in May white flowers among small open leaves; the aspen's bark nearly white, with fine creases and black broken scars.
  - Wrong if: the willows are round bushes on a few stems, or their stems stand in a ring; the bark marks repeat like wallpaper, swim as you move, or look stuck on; or the cherry in May is a solid white ball, or green.
  - From: [V4.77](plans/V4.77-the-owners-ten-later-reviews.md)
- [ ] **Place a White Spruce → View → 3D Preview → Year: 20 → ⚙ → Detail: Lifelike → 🚶 Walk → stand under its lower limbs, then ten metres off → step Season through January, July, October.**
  - Should see: near to, twigs like brushes with blue-green needles all round them; crowds of cones hanging near the ends of the upper limbs, green and brown together in July and all brown in October. From ten metres a narrow dark blue-green tree.
  - Wrong if: the needles lie flat like a fern's; the cones float, stand upright or look like fruit; or the tree is grey from a distance.
  - From: [V4.77](plans/V4.77-the-owners-ten-later-reviews.md)
- [ ] **Place three Hairy Golden Asters half a metre apart → View → 3D Preview → Year: 3 → ⚙ → Detail: Lifelike → 🚶 Walk → crouch beside them → step Season through July, August, September, October.**
  - Should see: a low grey-green mound with yellow daisies at every height from near the ground up, and later pale stars among the seed heads.
  - Wrong if: bare upright stems with all the flowers in a layer on top; or flowers lying in the soil.
  - From: [V4.77](plans/V4.77-the-owners-ten-later-reviews.md)

- [ ] **Place three Golden Beans, three Canada Milk Vetches and three Ascending Milkvetches half a metre apart → View → 3D Preview → Year: 3 → ⚙ → Detail: Lifelike → 🚶 Walk → crouch beside each → step Season through May, June, July, August, January.**
  - Should see: the bean's thick heads of large golden pea flowers in May, then pods curled into rings; the milk vetch's cream spires in July; the milkvetch's round violet heads on a low silvery spread in June. Each stands dry and brown in winter.
  - Wrong if: the leaves are striped; the flowers are plain dots or flat paper; pods float off their stalks; or the frame rate drops with a dozen of them beside you.
  - From: [V4.78](plans/V4.78-the-peas.md)
- [ ] **Place a Common Snowberry and, half a metre from its edge, a Wild Vetch and a Purple Peavine; and one of each on open ground → View → 3D Preview → Year: 5 → Season: June → ⚙ → Detail: Lifelike → 🚶 Walk → walk round the shrub, then back away ten metres.**
  - Should see: the two beside the shrub leaning into it, their flowers over its side; the two in the open lying in a low mound. Backing away, nothing jumps.
  - Wrong if: a vine stands bolt upright beside the shrub; its top hangs in the air past the shrub or is buried in it; its threads shimmer from two to five metres; or it changes direction as you back away.
  - From: [V4.78](plans/V4.78-the-peas.md)

- [ ] **Open `walks/the-trees-and-shrubs.perma.geojson` → View → 3D Preview… → Year: 10 → Season: July → ⚙ → Detail: Lifelike → 🚶 Walk → stand at one end and look along the row; then look at a lilac or a maple outside your own window.**
  - Should see: greens a little greyer and bluer than before, each kind its own: the poplars and birches fresh, the currants and raspberry yellower, the pine and tamarack a cool dark green, the buffaloberry and silverberry grey.
  - Wrong if: any of them looks minty, olive or gold, or they still look too vivid beside the real ones. The colours were set from photographs, on a screen that is not yours. Say which plant and which way.
  - From: [V4.79](plans/V4.79-five-of-their-own-kinds.md)
- [ ] **The same yard → Year: 1, then 3, 5, 10, watching the Balsam Poplar, the aspen, the Paper Birch and the Pin Cherry.**
  - Should see: young trees leafy nearly to the ground, the trunk clearing as they grow.
  - Wrong if: a young one is a ball of leaves on a bare pole, or its trunk clears in one jump.
  - From: [V4.79](plans/V4.79-five-of-their-own-kinds.md)

- [ ] **Open `walks/the-flowers.perma.geojson` → View → 3D Preview… → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → crouch beside the Prairie Thistle, the Strawberry Spinach and the Spreading Dogbane → step Season through June, July, August, September, October.**
  - Should see: the thistle's magenta-pink domes over dark scaly urns, on white-woolly stems with spined leaves, and later white down; the spinach's arching stems strung with crimson balls, dark seeds showing in them; the dogbane's small white-pink bells under flat sprays of hanging leaves, clear yellow in October.
  - Wrong if: the spines or the wool sparkle as you move; the balls look like marbles or raspberries; a bell looks like a star stuck on a cup; or a leaf has a notch or a hole in it.
  - From: [V4.79](plans/V4.79-five-of-their-own-kinds.md)
- [ ] **The same yard → crouch beside the Bunchberry and the Bog Cranberry, then back away eight metres → step Season through June, August, September, January.**
  - Should see: the Bunchberry's ring of ribbed leaves with four white bracts round a button of tiny flowers in June, scarlet berries in August, plum leaves in September. The Bog Cranberry is a low mat of small leaves with red threads running over it, its pink petals swept back in June and berries as large as its leaves on the ground in September.
  - Wrong if: the Bunchberry is a flat sheet on bare stalks, or its white burns out in full sun; the cranberry's mat is white or frosty in summer; or its threads vanish and come back between two and five metres.
  - From: [V4.79](plans/V4.79-five-of-their-own-kinds.md)

- [ ] **Open `walks/the-trees-and-shrubs.perma.geojson` → View → 3D Preview… → Year: 10 → Season: July → ⚙ → Detail: Lifelike → 🚶 Walk → look at the lower half of the tall shrubs (dogwood, cranberry, hawthorn, chokecherry), then at a tree's shadow on the ground.**
  - Should see: the crowns darkening gradually from top to bottom, each leaf still a leaf in the shade; tree shadows on the ground soft and broken, with the limbs showing in them.
  - Wrong if: a crown is lit on top and near black below a hard line; the shade crawls or sparkles as the wind moves; or the shadows on the ground are full of pinholes.
  - From: [V4.80](plans/V4.80-thirteen-flowers.md)

- [ ] **Open `walks/the-flowers.perma.geojson` → View → 3D Preview… → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → crouch beside the Smooth and Philadelphia Fleabanes, then the Marsh, Flat-topped White and White Prairie Asters → step Season through June, July, August, September, October.**
  - Should see: the Smooth Fleabane's sixty long narrow leaves with lilac-pink heads on thin stems above them; the Philadelphia's heads of very fine rays, white with pink tips, some still nodding in bud; three white asters that are not alike (one plate of heads, thin purple stems with a few each, crowded columns), their middles going from yellow to maroon as they age.
  - Wrong if: the fine rays shimmer or turn to dashes as you step back two to five metres, a head is a flat disc with a picture on it, or a white one burns out to a blank in full sun.
  - From: [V4.80](plans/V4.80-thirteen-flowers.md)
- [ ] **The same yard → the Sweet-scented and Northern Bedstraws, the Tall Showy Yarrow, the Small-leaved Everlasting and the four Showy Pussytoes → May, June, July, then August.**
  - Should see: the Sweet-scented Bedstraw lying along the ground in wheels of six leaves; the Northern standing, with a cloud of tiny white stars; the yarrow's heads each with seven broad white rays; and among the four Showy Pussytoes both sexes, one with round heads of dark-pitted cups and one with blunt cream cushions.
  - Wrong if: a bedstraw is a haze of dots from three metres, the pussytoes' heads look like golf balls or eggs, or all four are the same.
  - From: [V4.80](plans/V4.80-thirteen-flowers.md)
- [ ] **Open `walks/the-trees-and-shrubs.perma.geojson` again (the new one) → Year: 10 → Season: April → walk to the Pussy Willows.**
  - Should see: both sexes among them, some with yellow-tipped catkins and some with grey-green ones. In the file that came with V4.79 all four were female.
  - Wrong if: they are all alike.
  - From: [V4.80](plans/V4.80-thirteen-flowers.md)

- [ ] **Open the new `walks/the-flowers.perma.geojson` → View → 3D Preview… → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → Season: July → crouch beside the Wild Mint, then the Marsh Hedge Nettle, the Marsh Skullcap and Ledingham's False Dragonhead → August, September.**
  - Should see: on the mint, two leaves to a joint straight across from each other, the next two a quarter turn on, and a ball of tiny lilac flowers round the stem at each joint, going brown from below; on the others, flowers with a hood and a lip, the nettle's lip written with purple lines.
  - Wrong if: the balls hang between the leaves instead of at them, white dots run down a stem from half a metre, or the pins on the mint's flowers sparkle as you move.
  - From: [V4.82](plans/V4.82-daisies-and-mints.md)
- [ ] **The same yard → Nuttall's Sunflower, the Meadow and Leafy Arnicas, Pale Agoseris and Narrow-leaved Hawkweed → June, July, August, September.**
  - Should see: two-metre sunflowers in leaf all the way up; an arnica with one head to a stem and one with several; and two that are all rays and no middle, like a dandelion, turning to balls of silk (white on the agoseris, cream on the hawkweed).
  - Wrong if: a yellow burns out to a blank in full sun, a ball of silk is a solid white bead, or a tall sunflower is only sticks when you look at it from the side.
  - From: [V4.82](plans/V4.82-daisies-and-mints.md)
- [ ] **The newest `walks/the-flowers.perma.geojson` → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → the Nodding Onion, the Ostrich Fern, the Oval-leaf Milkweed, the Tall Lungwort and the Slender Blue Beardtongue → Season: April, June, July, September, January.**
  - Should see: as the sheets in [`plans/V4.83/`](plans/V4.83/_five.jpg). The onion's stems bent right over with lilac bells hanging, which turn up as they ripen; the fern coiled in April, a vase in July, rust in September and a few dark plumes in January; round heads of cream flowers on the milkweed, then pods with white silk; blue bells and pink buds hanging from arching lungwort; rings of blue-violet flowers one over another on the beardtongue.
  - Wrong if: the onion's threads, the milkweed's silk or the beardtongue's styles sparkle or vanish between one and three metres; the milkweed's white burns out in full sun; or the fern swings like a flag in the wind.
  - From: [V4.83](plans/V4.83-five-more-of-their-own-kinds.md)
- [ ] **The newest `walks/the-flowers.perma.geojson` → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → the Slender Wheatgrass, the Tall Anemone, the Smooth Sweet Cicely, the Fringed Loosestrife, the Roadside Agrimony and the Stinging Nettle → Season: April, June, July, August, October, January.**
  - Should see: as the sheets in [`plans/V4.84/`](plans/V4.84/_six.jpg). Stiff flat spikes on the wheatgrass, straw by August; the anemone's thimbles turning to balls of cotton that last into winter; black needles in loose fans on the sweet cicely; yellow flowers nodding from thin stalks on the loosestrife, over bronze leaves in autumn; the agrimony's yellow wands and then its hanging burs; the nettle's tassels of seed in August.
  - Wrong if: the wheatgrass's spikes, the sweet cicely's stamens or the nettle's bristles shimmer or vanish between one and three metres, or a tassel or a nodding flower swings stiffly like a board in the wind.
  - From: [V4.84](plans/V4.84-the-last-six-likely-ones.md)
- [ ] **The newest `walks/the-flowers.perma.geojson` → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → the Star-flowered Solomon's Seal, the Wild Lily-of-the-valley, the Rough-fruited Fairy Bells, the Water Parsnip, the Purple Avens, the Marsh Marigold and the Prairie Buttercup → Season: April, May, June, July, August.**
  - Should see: as the sheets in [`plans/V4.85/`](plans/V4.85/_seven.jpg). In May white stars at the ends of the Solomon's Seal's stems, white brushes over the wild lily's mat, white bells under the fairy bells' last leaves and a closed mound of leaves under the marigold's yellow; in June the avens' dusky red bells hung from wine-red stalks; in July the parsnip's white umbels; in August striped, ruby and orange berries on the first three.
  - Wrong if: the wild lily's threads, the silk of the avens' seed heads or the buttercup's stalks shimmer or vanish between one and three metres; the leaves of the first three go white all over in the sun; or the hanging bells swing like boards.
  - From: [V4.85](plans/V4.85-lilies-and-buttercups.md)
- [ ] **The newest `walks/the-flowers.perma.geojson` → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → the grasses and sedges made in V4.88 (June Grass, Needle and Thread, Ticklegrass, Sweetgrass, Hairy Wild Rye, Cyperus-like Sedge and the rest) → Season: May, June, July, August, September.**
  - Should see: each as on its sheet in [`plans/V4.88/`](plans/V4.88/). In June lobed green plumes on the June Grass and long silver bristles leaning one way on the Needle and Thread; in July a wine-red haze over the Ticklegrass and bristling lime-green cylinders hung from the Cyperus-like Sedge; in August straw-coloured heads over leaves that are still partly green.
  - Wrong if: a bristle or a hair-thin branch shimmers, breaks into dashes or vanishes between one and five metres; a tuft is a spiky ball of straight blades; or black bars lie on the ground beside a plant.
  - From: [V4.88](plans/V4.88-grasses-sedges-and-rushes.md)
- [ ] **V4.91 or later: the newest `walks/the-flowers.perma.geojson` → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → Awned Sedge, Woolly Sedge, Creeping Spikerush, Needle Spike-rush, Knotted Rush, Great Bulrush, Three-square Rush and Small-fruited Bulrush → Season: May, June, July, August, September, January.**
  - Should see: each as on its sheet in [`plans/V4.91/`](plans/V4.91/). In July long bristly green cylinders on the Awned Sedge and short felted ones on the Woolly; bare green stems, each with one small brown spikelet at its tip, on the Creeping Spikerush; spiky red balls near the tips of the Knotted Rush, dark brown by September; poles taller than you with a rusty tuft near the top (Great Bulrush); wide heads of woolly yellow-green balls over broad leaves (Small-fruited Bulrush), knobbly and brown in August, when the Three-square Rush has dark knots on one side of a three-cornered stem. And in a pond of your own (Placement → Yard → Pond, then the Great Bulrush placed at its edge) the poles go into the water and their image hangs from their feet, as in [this picture](plans/V4.91/in_a_pond.jpg).
  - Wrong if: a thin stem or a bristle shimmers or breaks into dashes as you walk up (say from how far); a pole stands clear of the ground or bends like rubber in the wind; a ball or a dome is a smooth blob or loose dots; or the frame rate drops beside a drift of any one of them (say which).
  - From: [V4.91](plans/V4.91-the-last-eight-sedges-and-rushes.md)
- [ ] **V5.01 or later: the newest `walks/the-flowers.perma.geojson` → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → the last eighteen of the list (Saline Shooting Star, Pink Pyrola, Round-leaved Sundew, Twinflower, Blue-eyed Grass, Western Wood Lily, Yellow Lady's Slipper, White Geranium, Red Baneberry, Wild Sarsaparilla, Northern Gentian, Yellow Owl Clover, Seneca Snakeroot, Bastard Toadflax, Water Arum, Water Smartweed, American Brooklime, Palmate-leaved Coltsfoot) → Season: April, May, June, July, August, October.**
  - Should see: each as on its sheet in [`plans/V5.01/`](plans/V5.01/). In April white tufts on thick stalks with no leaf yet (Coltsfoot). In May magenta darts that hang over a tuft of spoon-shaped leaves (Shooting Star), yellow pouches between twisted brown ribbons (Lady's Slipper), round white brushes over a mound of cut leaves (Baneberry), and dark red-brown young leaves in threes (Wild Sarsaparilla). In June orange cups that look up (Wood Lily), pairs of pink bells on thread-thin forks (Twinflower), blue stars with a yellow eye among flat blades (Blue-eyed Grass), a white hood behind a green club (Water Arum). In July hot pink spikes on red jointed stems (Smartweed), small blue flowers over creeping stems (Brooklime), and red hairs round every leaf of the Sundew, each ending in a red bead with a white spark. In August red berries on thin stalks (Baneberry) and a red cob (Water Arum).
  - Wrong if: the smallest ones (Sundew, Twinflower, Blue-eyed Grass) vanish or break into specks two or three metres from you (say which, and from how far); a plant changes its colour or its outline as you walk past five metres from it; a leaf lies under the soil or stands out like a board; white scratches show on the Coltsfoot's, the Geranium's or the Water Arum's leaves; the Sarsaparilla's leaves in May are orange or olive; the drops on the Sundew are a ring of white dots and not drops; in August a green leaf of the Water Arum comes out of the middle of a yellow one; or the frame rate drops beside the Baneberry, the Coltsfoot or the Geranium, the heaviest.
  - From: [V5.01](plans/V5.01-the-last-eighteen.md) (F369)
- [ ] **V4.96 as it was finished on 26 December, or a release after V4.98 (V4.97 and V4.98 came out first and have none of these): the newest `walks/the-flowers.perma.geojson` → Year: 10 → ⚙ → Detail: Lifelike → 🚶 Walk → the four horsetails (Common, Swamp, Common Scouring-rush, Variegated) and the pond's twelve (Cattail, Giant Bur-reed, Rat Root, Arum-leaved Arrowhead, Broad-leaved Water-plantain, Buckbean, Common Mare's-tail, Yellow Pond-lily, Floating Marsh-marigold, Spiked Water-milfoil, Sago Pondweed, Common Bladderwort) → Season: April, May, June, July, September, January.**
  - Should see: each as on its sheet in [`plans/V4.96/`](plans/V4.96/), and all sixteen together as in [this picture](plans/V4.96/in_a_pond.jpg). In May pale brown cones on stems of their own among the first green ones (Common Horsetail). In July red-brown clubs with a tan rod straight on above them (Cattail), white woolly balls on forking stalks (Giant Bur-reed), a cloud of small white flowers in tiers (Water-plantain), bottle brushes with a dark red line up each stem (Mare's-tail), half-open golden globes over oval leaves that lie one on another (Pond-lily), and yellow flowers on thin dark red stalks over brown weed with black specks in it (Bladderwort). In January clubs coming apart in cream fluff over broken straw, and the Scouring-rush still green.
  - Wrong if: leaves on the water flicker or saw into each other as you move; the three underwater weeds look like cut paper laid on glass, or grow visibly thinner or paler as you walk past five metres from them; a floating plant vanishes; a thin stem breaks into dashes as you walk up (say which, and from how far); or the frame rate drops beside the pond.
  - From: [V4.96](plans/V4.96-horsetails-and-water-plants.md) (F369)
- [ ] **V5.08 or later: the newest `walks/the-flowers.perma.geojson` → View → 3D Preview… → 🌼 In this garden → click June in the twelve bars → click Western Canada Violet, Common Alumroot and Tall Cinquefoil in the list, then open *and … grasses in flower* and click Creeping Spikerush → click August → open *In fruit* → Strawberry Spinach and Rough-fruited Fairy Bells. Then `walks/the-trees-and-shrubs.perma.geojson` the same way: Bracted Honeysuckle in June, Creeping Juniper in September.**
  - Should see: the dot beside each name, and the flowering months on its card, in the plant's own colour: white (Violet), yellow-green (Alumroot), cream (Cinquefoil and Spikerush), yellow (Honeysuckle). The fruit months crimson on the Strawberry Spinach, orange-red on the Fairy Bells and pale blue on the Juniper.
  - Wrong if: any of them is the red, pink or bright yellow it was; the Alumroot's green is not the one you know; or the Juniper's blue is far from the plant's own. The Spikerush's *fruit* months are still brick red, as every grass's are: nothing is recorded for a seed head yet.
  - From: [V5.08](plans/V5.08-nine-more-colours.md) (F373)
- [ ] **V5.07 or later: the newest `walks/the-flowers.perma.geojson` → View → 3D Preview… → 🌼 In this garden → click May in the twelve bars → click Saline Shooting Star in the list → look at the rows of months on its card → go back to the list → click August → the same for the Northern Gentian, then open *In fruit* in the list → the Water Arum, the Bastard Toadflax and the Wild Sarsaparilla.**
  - Should see: the flowering months in the plant's own colour: magenta on the shooting star, lilac-violet on the gentian. The fruit months red on the arum, chestnut on the toadflax and purple-black on the sarsaparilla.
  - Wrong if: the shooting star's or the gentian's months are the pale pink of a rose; the brown is not the brown you know; or you cannot tell the sarsaparilla's two dark fruit months from the empty ones beside them (their letters are white, the others' grey). The last is likely, and eight other dark-fruited plants have it already (the Chokecherry and the black currants among them): say so, and a thin light edge round a lit month would mend all nine.
  - From: [V5.07](plans/V5.07-five-colours-from-their-photographs.md) (F373)
- [ ] **Same walk → Season: July → Time of day: mid-morning → stand over a leafy plant (the Tall Lungwort, the Oval-leaf Milkweed, a strawberry) and lean in until a leaf fills a quarter of the picture → walk slowly round it.**
  - Should see: a leaf that bulges between its veins with a net of finer ones, paler beneath, and a soft shine on the few leaves that face between you and the sun, moving from leaf to leaf as you go round. Compare with [the sheet](plans/V4.84/light.jpg).
  - Wrong if: the shine sparkles, crawls or covers every leaf like dust; the fine net shimmers at one or two metres; or a yarrow or a silverweed shines like wax.
  - From: [V4.84](plans/V4.84-the-last-six-likely-ones.md) (F395)
- [ ] **Open a design of your own with a full bed → View → 3D Preview… → Year: 10 → Season: July → ⚙ → Detail: Lifelike → 🚶 Walk → stand two steps from the bed and look down into it, then walk away from it to ten metres.**
  - Should see: a bed that is darker toward the ground than at its top, as a real one is, and the same bed no lighter or darker as its plants change to their pictures at about five metres.
  - Wrong if: the foot of the bed is a black hole, its flowers low down are grey, or a line of brightness moves through the bed as you walk.
  - From: [V4.84](plans/V4.84-the-last-six-likely-ones.md) (F395)
- [ ] **Same bed → Ctrl+Shift+F for the frame-rate readout → stand among the plants, at Balanced and at Lifelike.**
  - Should see: at least the rate V4.83 had. Drawn in software, plants close to took about half the time they did.
  - Wrong if: it is slower among plants than V4.83 was. Send a screenshot of the readout, which names the card.
  - From: [V4.84](plans/V4.84-the-last-six-likely-ones.md) (F395)

### How fast it opens and changes (V4.86)

No session can time a graphics card, so the numbers that count are the ones your own computer shows.
**Ctrl+Shift+F** in the 3D window opens a small box with them; a screenshot of it says everything needed.

- [ ] **Start screen → Learn → Look at an example park → View → 3D Preview… → ⚙ → Detail: Lifelike → 🚶 Walk → look at the plants and trees from ten metres and more, by day and with Time of day at night; then look from above.**
  - Should see: every plant solid to its edge, as dark as its surroundings by night, and the lawn a clear green.
  - Wrong if: far plants still have a pale outline, crowns look salted with white, or there is a pale mist over the lawn. That is what you saw until V4.85, and no picture made here could show it.
  - From: [V4.86](plans/V4.86-the-3d-scene-quicker.md) (F396)
- [ ] **Same window → drag Time of day slowly from one end to the other and back → drag Season, then Year, the same way.**
  - Should see: the handle stays under your finger the whole way. The light goes along with Time of day without a jump; a month or a year stands within about a second of letting go. In V4.86 the picture stops once, for well under a second, as it comes; from V4.88 on it should not stop at all.
  - Wrong if: the handle sticks or jumps, the light lags behind, the picture freezes while you drag, or the moon is in a day's sky.
  - From: [V4.86](plans/V4.86-the-3d-scene-quicker.md) (F396)
- [ ] **Same window → turn the view with the mouse, then walk about for a minute, with the box open (Ctrl+Shift+F).**
  - Should see: a smooth turn, about 60 frames a second while you move (it draws half as often when nothing does), and no line that begins "turned down".
  - Wrong if: it is jerky with a high number, or "turned down" shows although your graphics card has nothing to do. Send a screenshot of the box.
  - From: [V4.86](plans/V4.86-the-3d-scene-quicker.md) (F396)
- [ ] **Open the app → start screen → Learn → Look at an example yard → View → 3D Preview… → when the plants have come, press Ctrl+Shift+F and write down "opened in". Close the app, start it again, and do the same.**
  - Should see: the house, the lawn and the beds first, with "drawing the plants…" at the end of the line over the picture, and the plants some seconds after. The window never stops answering. The second start is quicker than the first: what the graphics card's driver had to prepare is kept.
  - Wrong if: the window says "Not responding", the plants never come, the second start is no quicker, or it takes longer than V4.85 did.
  - From: [V4.86](plans/V4.86-the-3d-scene-quicker.md) (F396)
- [ ] **Same window → leave it alone for ten seconds → move Season one month on, then another → then back.**
  - Should see: the next month within about half a second; from V4.88 on at once, and a month you have been to at once too, every time. The box says how long the last change took.
  - Wrong if: it ends on another month than the slider's, the plants vanish for a moment, flowers and leaves change places when you go a month on and back, or the ground or the front of the house is missing.
  - From: [V4.86](plans/V4.86-the-3d-scene-quicker.md) (F396)
- [ ] **Same window → 🚶 Walk → look at plants ten metres off, then walk up to them.**
  - Should see: the same plants as in V4.85, near and far.
  - Wrong if: a far plant is a black, white or empty square, is upside down, or wears another plant's leaves. How their pictures are taken is new, and it was only ever seen drawn in software.
  - From: [V4.86](plans/V4.86-the-3d-scene-quicker.md) (F396)
- [ ] **Leave the 3D window open → put the laptop to sleep for a minute → wake it.**
  - Should see: the yard as it was, if need be after some seconds while it is made again.
  - Wrong if: the picture stays black, or the ground is there and the far plants are not.
  - From: [V4.86](plans/V4.86-the-3d-scene-quicker.md) (F396)
- [ ] **Start screen → Learn → Look at an example park → View → 3D Preview… → wait until the plants have come → move Season one month.**
  - Should see: the park's ground first. It has 2,306 plants, so its plants take a good while longer than a yard's, and a month about a second. From V4.88 on, after about half a minute's rest, the next month at once.
  - Wrong if: the window stands still for more than about a second at a time once it has opened. Send the box's numbers.
  - From: [V4.86](plans/V4.86-the-3d-scene-quicker.md) (F396)
- [ ] **Same park, V4.88 or later → 🚶 Walk → keep turning the view with the mouse while somebody else moves Season from one end to the other, or move it with one hand and turn with the other → go on from January to December and back.**
  - Should see: the view turns without a stop the whole time; the months follow, some of them skipped, and each one that shows is whole.
  - Wrong if: the picture stands still as a month comes, two months show at once (snow under summer leaves, a vine beside its post), a plant is missing or drawn twice, or it gets slower the longer you do it. Send the box's numbers (Ctrl+Shift+F).
  - From: [V4.88](plans/V4.88-a-month-beside-the-one-that-stands.md) (F397)

- [ ] **V4.88 or later, with the 3D view opened at least once in it: start the app → leave the start screen alone for half a minute → Learn → Look at an example park (if that is what you looked at in 3D last) → View → 3D Preview… → Ctrl+Shift+F.**
  - Should see: the park with its plants, at once or within a second or two. The box says "opened in", and after it "made ready before that". The same with a design of your own that you looked at in 3D last.
  - Wrong if: it takes as long as it did, the plants are another design's, one you have just added is missing, or the window is small, black or blurred for more than a moment.
  - From: [V4.88](plans/V4.88-a-month-beside-the-one-that-stands.md#opened-again-and-opened-before-it-is-asked-for) (F397)
- [ ] **Same computer: start the app → open a design of your own → work on the map straight away for a minute (move the map, place plants, open plant pages) without opening the 3D.**
  - Should see: the map as quick as it was. The 3D view is made ready meanwhile, which the fan may tell of for some seconds.
  - Wrong if: the map stutters, a plant you drag lags behind, the app stops answering for longer than a blink, or the fan goes on for minutes. Say how much memory the computer has (it does this from 8 GB up).
  - From: [V4.88](plans/V4.88-a-month-beside-the-one-that-stands.md#opened-again-and-opened-before-it-is-asked-for) (F397)
- [ ] **3D window open with its plants → close it → View → 3D Preview… again → then close it, move one plant on the map, wait ten seconds and open it again.**
  - Should see: the yard at once, as you left it; the second time with the plant where you moved it.
  - Wrong if: it is built again from an empty yard, the plant is where it was, or the picture stays still when you turn it.
  - From: [V4.88](plans/V4.88-a-month-beside-the-one-that-stands.md#opened-again-and-opened-before-it-is-asked-for) (F397)
- [ ] **V4.92 or later: start screen → Learn → Look at an example park → View → 3D Preview… → ⚙ → Detail: Lifelike → 🚶 Walk → press Ctrl+Shift+F → walk along the beds for a minute, turning the view all the time.**
  - Should see: more frames a second in the box than in V4.86 (your three screenshots said 34 to 36), and the same picture. Please send a screenshot of the box.
  - Wrong if: the number is no higher, or the box says that anything was turned down.
  - From: [V4.92](plans/V4.92-a-frame-of-fewer-drawings.md) (F400)
- [ ] **The same walk, looking at the ground: your own shadow, and the shadows of plants as you brush past them. Then Time of day to 19:00, and Season to October.**
  - Should see: your shadow under your feet as you go, a plant's shadow leaning with it and standing up again, and all shadows longer in the evening.
  - Wrong if: a shadow stays behind where you or a plant were, one flickers or is missing, or the shadows still lie as they did at the hour before.
  - From: [V4.92](plans/V4.92-a-frame-of-fewer-drawings.md) (F400)
- [ ] **🐝 Fly in the same park in July → fly up to a glowing flower, drink, and fly on.**
  - Should see: a warm glowing middle and a thin ring on every flower the bee can drink from, both fading as you come close; once you have drunk from it, a small dim green one.
  - Wrong if: rings show through the middles of markers in front of them, markers jump or flicker as you turn, a flower that you drank from still has its ring, or there are none at all.
  - From: [V4.92](plans/V4.92-a-frame-of-fewer-drawings.md) (F399)
- [ ] **🚶 Walk in the example yard in July → stand by the flowers and look at the bees, butterflies and birds near you; then 🐝 Fly; then Time of day to 23:00 and look for the bats and moths.**
  - Should see: the animals as in V4.90: wings that beat, a bird that folds them when it lands, a small round shadow under each, colours that stand out at night. Your own figure's knees and elbows bend as you walk, and the net comes out with a click.
  - Wrong if: a wing, a leg or a head stands still or stays behind, a piece has the wrong colour or is seen from the inside, a shadow lies where no animal is, or a click no longer names the animal.
  - From: [V4.92](plans/V4.92-a-frame-of-fewer-drawings.md) (F400)
  - Since V5.30 an insect that sits has folded wings and no shadow under it. In the air its wings beat and its shadow is there, as a bird's and a bat's are.
- [ ] **V4.93 or later: start the app → straight away Learn → Look at an example park → View → 3D Preview… (without waiting) → keep turning the view with the mouse → Ctrl+Shift+F when the plants are there.**
  - Should see: the park's ground and house after a few seconds, then its plants in two to four lots, the ones that fill the picture first, and the picture moving all the while; over it "drawing the plants…" until the last are there. The box says "opened in", and after it "its first plants after". Please send a screenshot of the box.
  - Wrong if: the ground stands empty for a long time and then everything comes at once, a plant that was there vanishes or changes its shape or place when more come, the picture stands still, or the words never go.
  - From: [V4.93](plans/V4.93-an-opening-that-fills-in.md) (F401)
- [ ] **The same, but press 🚶 Walk as soon as the ground is there, and walk on while the plants come.**
  - Should see: the walk begins at once, and the plants come around you.
  - Wrong if: nothing happens until all the plants are there, you stand in a trunk or a shrub when they come, or the view jumps.
  - From: [V4.93](plans/V4.93-an-opening-that-fills-in.md) (F401)
- [ ] **The same park: 👁 Look, then turn to the forest behind it, from the street and from above.**
  - Should see: a wood of trees that differ in height, width and limbs, as in [the sheet](plans/V4.93/forest.jpg), with the same tree nowhere twice side by side.
  - Wrong if: rows of the same tree stand next to one another, or trees are much taller, shorter, fuller or barer than in V4.92.
  - From: [V4.93](plans/V4.93-an-opening-that-fills-in.md) (F401)
- [ ] **V4.95 or later: start screen → Learn → Look at an example park → View → 3D Preview… → ⚙ → Detail: Lifelike → when the plants are there, drag Season from one end to the other and back, straight away; then leave it alone for half a minute and drag it again; then Ctrl+Shift+F.**
  - Should see: the handle stays under the mouse, and months go by in the picture as you drag: about half of them the first time, most of them the second. The one you stop at is there at once or within about a second. Small flowers and berries fill in a moment after you stop. Please send a screenshot of the box: it says how long the last change took.
  - Wrong if: the picture waits until you let go, the handle sticks, a month comes with bare shrubs that stay bare, plants flicker as their flowers come, or two months show at once.
  - From: [V4.95](plans/V4.95-the-month-first-its-pictures-after.md) (F404)
- [ ] **The same with Year, from 5 to 20 and back to 1.**
  - Should see: the plants growing and shrinking under your hand, each year there as you reach it. The year you stop at grows into place in half a second.
  - Wrong if: a plant that is the same size in both years jumps or slides, plants pop from one size to another without growing, or the picture waits.
  - From: [V4.95](plans/V4.95-the-month-first-its-pictures-after.md) (F404)
- [ ] **V4.90 or later, the example park in 3D at Detail: Lifelike → 🚶 Walk → keep turning the view with the mouse while ⚙ → Detail goes to Balanced, then back to Lifelike, then to Balanced again.**
  - Should see: at the end of the line over the picture, "drawing it in less detail…" (or "more"), and the yard moving as before while it says so. Then the plants change all at once and the words go. In a yard of ordinary size the second time and every one after it is at once.
  - Wrong if: the picture stands still for more than about half a second, plants of both kinds stand side by side, the words never go, or the picture ends in another Detail than the list says.
  - From: [V4.90](plans/V4.90-an-edit-that-asks-for-what-is-seen.md) (F398)
- [ ] **V4.90 or later, the first time you open the 3D view after installing it → 🚶 Walk → go briskly along the beds, up to a plant of every kind and past it → then press 🐝 Fly.**
  - Should see: every plant whole, with its hairs and its single flowers, when you stand at it, and no stop on the way. In Fly the glowing markers and the bee are there within a moment.
  - Wrong if: the view stops for a moment at a plant, a plant is flat or blurred right in front of you for more than about a second, one is missing for a moment as you come up to it, or the markers never come.
  - From: [V4.90](plans/V4.90-an-edit-that-asks-for-what-is-seen.md) (F398)
- [ ] **V4.90 or later: right panel → Placement → choose a plant → View → 3D Preview… → 🚶 Walk → Plant → put three in → Remove one → then look at the side panel in the main window.**
  - Should see: each one in the picture within a second in a yard and two or three in the example park, and the side panel still on Placement, on the plant you had chosen.
  - Wrong if: the side panel has jumped to Site, a plant is somewhere else than where you clicked, or the picture stands still after each one.
  - From: [V4.90](plans/V4.90-an-edit-that-asks-for-what-is-seen.md) (F398)
- [ ] **Start screen → tick "Next time, open my last design directly" → close the app → start it again → look at the map → close it.**
  - Should see: one window, and the app gone when it is closed. Until V4.86 there was a second, hidden one with a map of its own.
  - Wrong if: the map never loads, or the app stays in the task manager after it is closed.
  - From: [V4.88](plans/V4.88-a-month-beside-the-one-that-stands.md) (F397)

### If the 3D will not draw

- [ ] **Only if the 3D window shows "3D needs WebGL": click Try the graphics card anyway → answer the restart question → open the 3D again. If it draws badly or not at all, click Draw without the graphics card (slower).**
  - Should see: the app restarts by itself and the 3D draws. Without the card a line at the bottom says "Drawn without the graphics card, so it moves slowly." Help → About says what drew it after "3D drawn by:". A launch that hangs undoes the choice at the next start and says so once.
  - Wrong if: the app closes and does not come back (the restart was never run in an installed copy), or the app will not start at all afterwards. Write which of the two buttons worked.
  - From: [V3.84](plans/V3.84-the-laptop-it-is-for.md)
- [ ] **On the laptop the 3D is for, with the readout up (Ctrl+Shift+F) → walk around the example yard for a minute → look at ⚙ → Detail.**
  - Should see: if frames stay over 22 a second, nothing changes. Under 22 the shadows get plainer and the resolution drops; only under 15 does Detail step from Balanced to Stylised by itself, with a line saying "To keep it moving, it is drawn with" what was lowered.
  - Wrong if: Detail drops to Stylised on a machine that looked smooth, or you would rather keep Balanced and accept the choppiness (it is one number, `DETAIL_FPS`).
  - From: [V3.84](plans/V3.84-the-laptop-it-is-for.md)
- [ ] **Only on a computer whose 3D has the line "To keep it moving, it is drawn with …" at the foot → ⚙ → Detail → a finer one than it says; then a plainer one again.**
  - Should see: the finer one whole, in sharp dots, with soft shadows and grass on the lawn, and the line gone. It may move in jerks: that is the choice. With the plainer one the line comes back when the picture is too slow.
  - Wrong if: the line stays over Lifelike, the picture is as coarse as it was, or it gets coarser again while your choice stands.
  - From: [V5.33](plans/V5.33-small-things-in-the-3d.md) (F573)

- [ ] **Open the example park → Design → Over time → Split the planting over 3 years → open the 3D window → choose First summer, then Third summer, then Fully grown.**
  - Should see: in the first summer the trees, the green, the paths, the raised beds and benches, and the grove and north edge planted, with bare lawn where the meadows and flower ribbons will be; the line over the picture ending "year 1 of 3 of planting · 1,517 still to go in"; by the third summer everything in, the last year's flowers small.
  - Wrong if: every plant is there in the first summer, a bed's brown ground shows before its year, or the line says nothing about the planting.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F378)
- [ ] **Open the example park → open the 3D window → Fly → choose any bee → press the − on the corner of the instructions at the bottom → fly to a flower → press H twice.**
  - Should see: the instructions gone from under the bee and a small chip in the bottom left corner reading like "🐝 1/14 ↗", its count going up as you drink and its arrow pointing to the nearest flower; H brings the instructions back and folds them again; the − sits on the instructions' top right corner without covering their words.
  - Wrong if: the instructions come back by themselves while flying, the chip covers the creature chips or the graphics note, or the count on the chip does not change.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F377)

## Plan My Yard and the start screen

- [ ] **Open the app → File → New → find an Edmonton address → draw a bed → File → Plan My Yard… → answer the questions → click See it in 3D on the strip above the map.**
  - Should see: a plan lands on the map with a line above it beginning "Your plan:", and See it in 3D opens the 3D window on it.
  - Wrong if: anything in these steps fails. They are the runbook's try-out before promoting, and no session has clicked them in an installed copy.
  - From: the promote steps in [`MAINTENANCE.md`](MAINTENANCE.md)
- [ ] **Change something in a design and do not save → wait six minutes → end the app from the Task Manager (on a Mac: Force Quit) → start it again → click *Restore unsaved changes*.**
  - Should see: your yard as you left it, with no further question.
  - Wrong if: an empty map opens, it asks again, or the change is not there.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F474)
- [ ] **Help → How to Plan Your Yard.**
  - Should see: a window of its own with the five steps from your address to a printed plan, its words matching what the app's controls are called (Placement → Yard, and so on).
  - Wrong if: the window is blank, or a step names a control you cannot find. The words are held to the source by a test; the window itself was never opened.
  - From: [V3.98](plans/V3.98-the-readme-as-it-is.md)

- [ ] **Open the app → look at the start screen's Learn card.**
  - Should see: five rows (six since V5.21, *Look at a second example park* the third of them): Look at an example yard, Look at an example park, Walk a wild landscape, Lessons, Quizzes. The park opens with twenty raised beds in a half circle round the fire.
  - Wrong if: "Look at the park, version 3" is still a row, or the park that opens has no half circle of beds.
  - From: [V4.37](plans/V4.37-one-park-half-circles-and-the-years.md) (F374)
- [ ] **Your own yard, outlined and scanned, with no bed drawn → View → Satellite → Plan my yard → *Front yard* → read *Where should the plants go?* → press *Show me the beds* → look at the dashed shapes over the photograph.**
  - Should see: the window already on *In new beds, laid out for me*. On the map one to four numbered beds along the fences and the house's front wall, a strip of grass left along the street, and nothing over the walk to your door. The line above the map says how much bed, how many plants and the price.
  - Wrong if: a bed lies where you would never put one, and say why (that is the finding this most needs); a bed's edge is hard to see over the photograph; or its number covers something you had to read.
  - From: [V5.29](plans/V5.29-a-plan-lays-its-own-beds.md) (F567)
- [ ] **With those beds showing: untick one that covers your driveway or a gate → press *Other beds*, then *Bigger*, then *Smaller* → then Placement → Yard → Path → draw the driveway → press *Plant these* → See it in 3D → From the street.**
  - Should see: what you unticked stays an outline and the rest keep clear of it. Once the driveway is drawn the beds are laid again beside it. *Plant these* plants only the ticked ones, and one Undo takes the beds and the plants away together. In 3D it reads as a garden with a mown edge, not as plants standing in a lawn.
  - Wrong if: a bed crosses the driveway you drew, a bed you unticked is planted, or anything stays behind after the Undo.
  - From: [V5.29](plans/V5.29-a-plan-lays-its-own-beds.md) (F567)
- [ ] **Hand that same yard, outlined, to somebody who has never seen the app: "Plan this yard." Say nothing more.**
  - Should see: they press *Show me the beds*, and then *Plant these*, without asking what either means.
  - Wrong if: they look for the plants after *Show me the beds* and think it has not worked, or do not see the line above the map.
  - From: [V5.29](plans/V5.29-a-plan-lays-its-own-beds.md) (F567)
- [ ] **Your own yard open → Overview → Plan my yard → write down the number of plants and the price it says → press the button at the window's foot (and *Plant these*, when it shows you beds first) → read the line above the map that begins "Your plan:".**
  - Should see: about the number it said (nine plans in ten came within 20% under and 40% over), and its price within the range or close to it.
  - Wrong if: the plan holds twice or half what was said. Write down the yard's size and which answers you chose: the figure was measured on made-up yards.
  - From: [V5.05](plans/V5.05-four-fixes-before-it-is-shared.md) (F411)
- [ ] **A yard with a leafy tree in it (Placement → Yard → Tree, or Scan this area) → draw a bed round the tree → Plan my yard → See it in 3D → From the street, then walk up to the tree.**
  - Should see: low plants in patches between the roots, right up to a hand's width or two from the trunk, and nothing tall or woody under the crown. About this plan says "Under the tree already here it planted …". Mark the same tree as an evergreen and plan again: the ground under it stays bare.
  - Wrong if: a bare circle of soil lies round a leafy tree, the plants there stand in rows, or a shrub stands under the crown.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F463)
- [ ] **Draw the back yard as a lawn (Placement → Yard → Lawn) → draw a bed on it → Plan my yard, *In my bed*, type 300 in Budget → read the line under the budget → press Plan my yard → About this plan.**
  - Should see: a line such as "Your $300 buys about 20 of the 80 plants."; about that many planted, all of them inside the bed, in groups of two or more for the most part, taller ones at the back; and *About this plan* naming a cost whose middle is within $300. Take the budget off and *Try another* plan: the bed fills.
  - Wrong if: a plant stands on the lawn beside the bed, the bed is a flat carpet of creeping plants, nearly every plant is the only one of its kind, or the cost named is well over what you typed.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F466, F467, F468)
- [ ] **A yard with three beds or more, one of them a narrow strip along the side → Plan my yard, *In my beds*, *Over two or three summers* → Plan my yard → look at each bed on the map, then See it in 3D → From above.**
  - Should see: every bed about as full as the next, plants all along the strip too, with room between them everywhere.
  - Wrong if: the beds at the front are full while one at the back or the side has two or three plants or none.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F477)
- [ ] **A scanned yard → See it in 3D → From above, then look for a pale grey-green tree, click it, and look again with Season on January.**
  - Should see: a full round crown on a grey trunk, as well made as the trees beside it, plainer in colour, and still in leaf in January. Its card says to tell the app what it is. Do that (on the map: right-click the tree → Tree details…) and it becomes that kind.
  - Wrong if: any tree is a dark pole with a few clumps on it, like a palm.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F479)
- [ ] **Your own yard, outlined and scanned → Plan my yard → *Anywhere in my yard outline* → Plan my yard → See it in 3D → 🚶 Walk → walk from the street to the back yard past the house.**
  - Should see: bare ground about a door's width along the house's wall, with the plants on the fence's side of it, and none at all where the gap is a narrow one. *About this plan* begins "In your yard outline, with room left to walk past the house". On the map your own house says House and the neighbours' say Building.
  - Wrong if: plants stand against the wall all the way along, the open strip runs through the middle of the front or the back yard, or another house than yours is called House.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F472, F473)
- [ ] **Start screen → open a design you saved before → wait half a minute → look at the window's title, then close the app.**
  - Should see: no star after the design's name, the app closing without a question, and the page you were on still in front. Site Info says the soil and the rain it said when you saved it.
  - Wrong if: a star appears, or it asks to save a design you did not touch. It was tried here with no answers from the climate and soil services, which a session cannot reach.
  - From: [V5.09](plans/V5.09-seven-small-fixes.md) (F416)

## The printed plan (V5.11)

- [ ] **On Windows, with the internet on: open the example yard → File → Print the Plan (PDF)… → save it → open the PDF.**
  - Should see: a small box counting photographs in, for a few seconds and only the first time; then 11 pages: the yard in flower from above and how it is doing, Walk your yard, Your yard place by place, Get the ground ready, What to buy (two), Where each plant goes (two), Year by year, Looking after it, and Heights once grown. Every plant on *What to buy* has its photograph.
  - Wrong if: the box stays more than 15 seconds, a plant has a drawn flower with the internet on, words run over each other or off a page, or a page is blank. The spacing was measured with a Linux machine's copy of Arial.
  - From: [V5.11](plans/V5.11-a-plan-to-read-outdoors.md) (F415)
- [ ] **Print those 11 pages on paper, on Letter, at actual size, and take them outside.**
  - Should see: every word readable at arm's length, the smallest too, in the light you garden in. In black and white every plant still has its number.
  - Wrong if: you have to bring a page closer to read it, an edge is cut off, or the grey words are too pale. Say which page.
  - From: [V5.11](plans/V5.11-a-plan-to-read-outdoors.md) (F415)
- [ ] **Your own yard: outline one bed → Plan my yard → print the plan → take *Where each plant goes* to that bed with a tape measure, and find three of its plants.**
  - Should see: the bed's own shape with its edge drawn, on a grid of metres; from the corner marked 0, a plant is where the grid says it is.
  - Wrong if: you cannot tell which corner of the bed the 0 is, the small plan at the top right does not help, or a plant is somewhere else.
  - From: [V5.11](plans/V5.11-a-plan-to-read-outdoors.md) (F415)
- [ ] **Take *What to buy* to a nursery, or show it to someone who works at one.**
  - Should see: they can fill the order from it without asking you what a line means.
  - Wrong if: they ask for something it does not say.
  - From: [V5.11](plans/V5.11-a-plan-to-read-outdoors.md) (F415)
- [ ] **Print a yard with a gravel path → take *What to buy* to a landscape yard, or show it to someone who works at one.**
  - Should see: they can fill the order from *From a landscape yard* without asking you anything: so many cubic yards of gravel, so many of road crush.
  - Wrong if: they ask what a line means, or say nobody would order it so.
  - From: [V5.22](plans/V5.22-gravel-and-what-a-path-costs.md) (F534)
- [ ] **Turn the Wi-Fi off → open a yard whose plants you have not looked at before → print it.**
  - Should see: the plan within a few seconds, a drawn flower for each photograph this computer does not have, and the line at the foot of the window saying how many could not be fetched.
  - Wrong if: it waits 15 seconds or stops with an error.
  - From: [V5.11](plans/V5.11-a-plan-to-read-outdoors.md) (F415)

## The PDF and printing

- [ ] **On Windows: example yard → File → Print the Plan (PDF)… → save it → open it in Adobe Reader or Word and leave it open → print the plan again to the same name.**
  - Should see: "Couldn't save "design.pdf". If it is open in another program, close it there and try again, or give it another name."
  - Wrong if: it shows an error code, or says nothing.
  - From: [V5.09](plans/V5.09-seven-small-fixes.md) (F418)
  - Since V5.13 (F440) the box opens in Documents and offers the yard's own name, so the message names that file and not "design.pdf".

- [ ] **Example park → File → Print the Plan (PDF)… → print the five pages titled "What to buy".**
  - Should see: a card for each of its 106 kinds, carried on from one sheet to the next with trees, shrubs and vines first, then the total. Beside the total, "Poisonous to people and pets if eaten:" with the Oval-leaf Milkweed, and pets with the two cherries, each readable at arm's length and none cut at the margin.
  - Wrong if: a card is cut in two by the foot of a sheet, a line runs into the one under it, or no sheet has the total.
  - From: [V5.05](plans/V5.05-four-fixes-before-it-is-shared.md) (F410), [V5.11](plans/V5.11-a-plan-to-read-outdoors.md)
- [ ] **Example park → File → Print the Plan (PDF)… → on "Your yard, place by place" find every number from the key on the drawing, and find one place whose name is long.**
  - Should see: every number of the key at least once on the drawing; places first, numbered from the top left as a page is read; trees already standing drawn as crowns and not numbered; a long name whole, on as many lines as it takes.
  - Wrong if: a number in the key is nowhere on the drawing, numbers are hidden under one another, or the page looks different from the screen once printed from Windows or from a Mac.
  - From: [V4.31](plans/V4.31-the-plan-keyed.md), [V5.11](plans/V5.11-a-plan-to-read-outdoors.md)
- [ ] **Example yard → 3D window → find a view you like, in a month you like → 🖼 Save a picture → This view… → save → open the file; then print the plan and find the picture.**
  - Should see: exactly what was in the window, sharp enough for a page, with none of the words that lay over it; the same picture in the printed plan.
  - Wrong if: it is another view or another month, it is soft or cut, or the window stands still for more than a few seconds.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F485)
- [ ] **Example yard → 3D window → 👁 Look → 🖼 Save a picture → ⏳ Before / after… → then File → Print the Plan (PDF)… and find the before / after page.**
  - Should see: three panels (before, after, in five years) all taken from the same viewpoint.
  - Wrong if: the first panel is from a different camera than the other two (V4.23 fixed a glide still running when the first picture was taken; the PDF page itself was not looked at), or the page is missing.
  - From: [V4.23](plans/V4.23-where-the-features-meet.md)
  - Since V5.13 (F485) the words over the picture say which one is being taken, and the view and the month you had come back. With no photograph of your yard the three are its first, third and fifth summers.
- [ ] **Right panel → Share tab → Export → Print the plan (PDF)… → open the PDF it saves.**
  - Should see: the same PDF as File → Print the Plan (PDF)…, opening in your PDF reader with every page drawn.
  - Wrong if: the button does nothing, or pages are blank.
  - From: the promote steps in [`MAINTENANCE.md`](MAINTENANCE.md)
- [ ] **An installed copy, on Windows and on the Mac if you have one → a saved yard → File → Print the Plan (PDF)…, then Export Planting Plan…, then in 3D *Save a picture*; and last the start screen → *Open a file…*.**
  - Should see: each box opening in Documents the first time and after that where the last file went, offering a name like "Bungalow on a lane - plan.pdf"; each file saved there. *Open a file…* starts in Documents too, and after that where you last opened a design from.
  - Wrong if: it opens in the program's own folder, the name is "design", or Windows refuses the place.
  - From: [V5.13](plans/V5.13-a-use-test-and-the-rain.md) (F440)

## Windows display scaling (125% and 150%)

Set the Windows display scale to 125%, start the app, walk these, and repeat
at 150%. Every measurement in the plans was made at 100%.

- [ ] **At 150% on the laptop alone → your own yard, outlined, no bed in it → Plan my yard → *Show me the beds* → read the line above the map from end to end.**
  - Should see: a tick for each bed, "Untick any that cover a driveway or a gate." (on two or three short lines), and all four buttons, *Bigger* the last of them, whole.
  - Wrong if: a button is cut off at the map's edge, or the side panel was squeezed to make room.
  - From: [V5.29](plans/V5.29-a-plan-lays-its-own-beds.md) (F567)
- [ ] **V5.20 or later, at 150% → Look at an example yard → tick *Advanced tools* → Site → Site Info → open *Details* and read it to its end → View → *3D Beside the Map* → 🚶 Walk → press *Remove*, *Plant* and *Net* in turn.**
  - Should see: every line under *Details* whole, the last of the frost dates too; the 3D's tools with their words whole whichever is pressed, and what it does said at the foot of the picture; along the foot of the map its credits in full, the scale above them.
  - Wrong if: a line stops half way down its letters, a button has lost its last ones, or the scale lies on the credits. It was looked at on Linux in a window of the same size, in another typeface.
  - From: [V5.20](plans/V5.20-the-use-test-on-the-newest-release.md) (F518 to F520)
- [ ] **V5.20 or later, with a mouse and then with a laptop's touch pad → Look at an example yard, opened by a double-click → click a plant in a bed and double-click *Place … on the map* on its page → Esc → double-click a bed, then a tree → press *Design*, *Overview*, and turn the wheel with the pointer still on the tab → move the pointer quickly over the beds and off the map.**
  - Should see: the yard with its side panel open; the bar *Placing …* and nothing planted; no star in the window's title; the page going down and *Overview* still open; no name left standing on the map.
  - Wrong if: a plant stands where the button was, the title gets a star, another tab opens, or a black label stays where the pointer no longer is. It was tried on Linux with a made-up mouse; a touch pad sends its wheel in smaller steps.
  - From: [V5.20](plans/V5.20-the-use-test-on-the-newest-release.md#a-hands-own-habits) (F521 to F525)
- [ ] **On the laptop alone, no second screen → start the app → Look at an example park → do not maximise the window.**
  - Should see: the panel's last tab, *Share*, at the right; at the panel's foot the tick-box *Advanced tools*; and the status bar under the map.
  - Wrong if: any of them is past the edge of the screen or under the taskbar. Expected until F412 is built, on any screen that leaves less than 1400 × 860, though Windows may trim the window; say what your display's size and scale are, so the mending is tried at yours.
  - Since V5.05 (F412) it is built: the window fills a screen too small for it, so nothing should be past an edge at any scale. It was tried on made-up screens of this size, never on Windows.
  - From: [V5.04](plans/V5.04-plainer-names-and-a-review.md) (F412), [V5.05](plans/V5.05-four-fixes-before-it-is-shared.md)
- [ ] **Start the app → make its window smaller and move it → drag the side panel wider → close the app → start it again.**
  - Should see: the window where you left it, the same size, the panel as wide as you made it. The same if you close it filling the screen.
  - Wrong if: it opens at its first size, partly off the screen, or with the panel at its old width.
  - From: [V5.05](plans/V5.05-four-fixes-before-it-is-shared.md)
- [ ] **With a second monitor: leave the app's window on it → close the app → unplug the monitor → start the app.**
  - Should see: the whole window on the screen you have.
  - Wrong if: the app runs and no window can be found.
  - From: [V5.05](plans/V5.05-four-fixes-before-it-is-shared.md)
- [ ] **At 150% on the laptop alone, open each of these: Help → About / Version (longer since V5.06, and by a line in V5.09); Help → How to Plan Your Yard; Help → Where This Data Came From…; start screen → Lessons; Design → Overview → See it in 3D.**
  - Should see: each window whole, its last button in view above the taskbar.
  - Wrong if: a window's foot is under the taskbar or below the screen.
  - From: [V5.05](plans/V5.05-four-fixes-before-it-is-shared.md), [V5.06](plans/V5.06-the-privacy-words.md)
- [ ] **Example yard → tick *Advanced tools* at the panel's foot → Design → read the six names over its pages, the panel at the width it opens at.**
  - Should see: Overview, Through the year, Planted, Habitat, Over time and Water, each whole.
  - Wrong if: one ends in "…". They were whole here in this container's font and in one 12% wider than Windows' own. On a laptop 1366 wide at 125% *Through the year* alone may be cut, as it was here: there is not the room for six.
  - From: [V5.09](plans/V5.09-seven-small-fixes.md) (F426)
- [ ] **Example yard → 3D window at the size it opens → look at the two rows of the strip, then narrow the window until the doors become signs.**
  - Should see: every door and tool readable and whole; narrow, the doors keep their signs and the rest goes under ».
  - Wrong if: a button's words are cut, rows wrap or overlap, or a tool vanishes with no » to find it under.
  - From: [V4.03](plans/V4.03-the-three-doors-built.md)
- [ ] **3D window → 🌼 In this garden → click a creature's name → look at the rows of twelve months on its card, with the card long enough to have a scroll bar.**
  - Should see: all twelve months in each row beside the scroll bar. It was computed to fit with 2 px to spare beside a 17 px Windows scroll bar, never measured on one.
  - Wrong if: December is cut off, or a sideways scroll bar appears under the card.
  - From: [V4.05](plans/V4.05-the-list-and-the-month.md), [V4.08](plans/V4.08-a-month-you-can-open.md)
- [ ] **3D window → click a plant so its thread labels show → compare the labels' words at 100%, 125% and 150%.**
  - Should see: the labels growing with the screen's scale and staying readable, still not overlapping.
  - Wrong if: labels at 125% or 150% are so large they hide the plants, or overlap again.
  - From: [V4.09](plans/V4.09-labels-and-plant-one.md)
- [ ] **3D window → narrow it slowly and watch 🌼 In this garden.**
  - Should see: the button shows its words while they fit and only 🌼 when they do not; the three lists of the moment stay three lists at a laptop's width.
  - Wrong if: the words are cut mid-letter, or the moment folds into one button on a wide window. The widths were measured with the container's fonts; Windows' fonts move where it changes over.
  - From: [V4.06](plans/V4.06-in-this-garden.md)

## macOS only

- [ ] **Install the newest DMG that has one → open the example yard → open the 3D window → change Season.**
  - Should see: the map with the example on it, and a 3D picture that follows the Season list. The DMG carries Qt 6.7, on which neither V4.04's two fixes nor V4.32's page guard was run.
  - Wrong if: the map panel is empty, or the 3D draws but ignores the lists (its bridge to the app did not connect).
  - From: [V4.04](plans/V4.04-beside-the-map.md), [V4.32](plans/V4.32-a-design-file-is-not-trusted.md)
- [ ] **On the Mac: click "© OpenStreetMap" in the map's corner, then File → Open… one of your older designs.**
  - Should see: the same as the two Windows checks in *First, ten minutes*.
  - Wrong if: the same.
  - From: [V4.32](plans/V4.32-a-design-file-is-not-trusted.md)
- [ ] **On the Mac: 3D window → 🐝 Fly → As: → More….**
  - Should see: Fly as… in front of the 3D window. It is not modal, so the 3D window waits behind it.
  - Wrong if: it opens behind the 3D window, or the 3D window comes forward over it at the first click.
  - From: [V4.03](plans/V4.03-the-three-doors-built.md)
- [ ] **On the Mac: 3D window → 👁 Look → ◫ Beside the map → drag the handle → ⧉.**
  - Should see: as on Windows: the picture still drawing beside the map and back in its window.
  - Wrong if: the picture is black after the move.
  - From: [V4.04](plans/V4.04-beside-the-map.md)
- [ ] **On the Mac: 3D window → ⚙ → look at the marks under the three sliders, and at the strip's words.**
  - Should see: the ticks under the places the handle stops. They are placed from the style's own groove and handle, measured on Linux only.
  - Wrong if: the ticks are offset from the handle's stops, or the strip's words are cut with the Mac's font.
  - From: [V3.99](plans/V3.99-the-camera-moves-the-walker-stays.md), [V4.06](plans/V4.06-in-this-garden.md)
- [ ] **On the Mac: start screen → look at the Learn column's rows, the two park rows among them.**
  - Should see: every row whole, its title and its line beneath, the screen not taller than the display.
  - Wrong if: a row is cut off or the screen needs scrolling.
  - From: [V4.27](plans/V4.27-the-parks-second-version.md), [V4.24](plans/V4.24-an-example-park.md)
- [ ] **On the Mac: File → Print the Plan (PDF)… → open it in Preview → print "Your yard, place by place" and "Where each plant goes".**
  - Should see: the pages as on Windows, the plants' numbers in the middle of their circles.
  - Wrong if: they print cropped or with missing text, or a number sits off its circle.
  - From: [V4.31](plans/V4.31-the-plan-keyed.md), [V5.11](plans/V5.11-a-plan-to-read-outdoors.md)

## Screen reader and keyboard

- [ ] **A screen reader on (Narrator on Windows) → 3D window → 🌼 In this garden → Tab to a row of months → press → a few times, then Enter.**
  - Should see: one Tab stop for the row; ← and → move along it, Home and End go to its ends, Enter or Space opens the month; the arrow keys do not walk or fly while a month has the focus.
  - Wrong if: Tab stops on all twelve months one by one, or the arrow keys move the walker.
  - From: [V4.08](plans/V4.08-a-month-you-can-open.md)
- [ ] **A screen reader on → same row of months → listen as you move along it and as you open a month.**
  - Should see (hear): each month's name and what the row says of it, such as "June: in flower, shown now" or "March: not flying"; while a new month loads, that the list is busy.
  - Wrong if: it says only "button", or reads the old month's list as if it were the new one.
  - From: [V4.08](plans/V4.08-a-month-you-can-open.md)
- [ ] **A screen reader on → 3D window → ⚙ → Tab to the Year slider and the Time of year slider → press the arrow keys.**
  - Should see (hear): a position number, and the slider's description saying its marks in a sentence. This is the known limit: Qt reports a slider's position, so a screen reader says a number, not "Fifth summer" or "July".
  - Wrong if: the description is missing, so there is no way to tell what a position means. Say if a number alone is not good enough.
  - From: [V4.11](plans/V4.11-time-where-things-happen.md)

- [ ] **A screen reader on → Design → Through the year → Tab to the chart → press ← and → → then Tab on through the photographs.**
  - Should see (hear): the year in a sentence, then each month as you reach it, such as "June: 60 kinds in flower (28 white, 2 cream, …)"; each photograph by its plant's or animal's name.
  - Wrong if: it says only "image" or "button", or nothing at a month.
  - From: [V5.03](plans/V5.03-the-design-tab-in-pictures.md)

## Facts only you can check

These need your yard, your PC's network or a phone call. No screen in a session can settle them.

- [ ] **Measure a gravel path you have or want → ring a landscape yard and ask what its gravel and its road crush cost, and what it costs to bring them → draw the same path: right panel → Placement → Yard → Beds and ground → Path → Surface: Gravel → Gravel to add → Draw on the map.**
  - Should see: their figure inside the app's range. The line under the form and on the map is the stone alone; Design → Overview → *What it will take* has it brought to you.
  - Wrong if: it falls outside. Write which yard, what it asked for a cubic yard of each, and for a load. The app's prices were read through a search engine's summaries of ten yards' pages in December 2026; nobody rang one.
  - From: [V5.22](plans/V5.22-gravel-and-what-a-path-costs.md) (F534)
- [ ] **Open [the poison table](plans/V5.24/poison-and-thorns.md) → pick five plants you know, the Western Wood Lily and the Nodding Onion among them → follow a link of each.**
  - Should see: a page that names the plant, or its whole genus, as harmful to those the app says ("Poisonous to pets if eaten", "Low poison risk to people").
  - Wrong if: the page is about another plant, calls it harmless, or is graver than the app. Write the plant and the link. Every one was read through a search engine in December 2026; no session could open the pages.
  - From: [V5.24](plans/V5.24-facts-with-a-source.md) (F541)
- [ ] **Open [the plants that spread](plans/V5.24/spread.md) → pick five you have grown.**
  - Should see: those that took over your bed under one of the two *Left out of a plan* headings, those that stayed near where you put them under *Kept in a plan* or *Stays where it is put*.
  - Wrong if: one you had to dig out is kept, or one that never moved is left out. Say which: your own bed outweighs a list from elsewhere. The two closest calls are the Many-flowered Aster and the Stiff Goldenrod, both kept.
  - From: [V5.25](plans/V5.25-the-five-changes.md) (F542)
- [ ] **Ring a landscape yard and ask what a cubic yard of undyed wood mulch costs, and what it costs to bring.**
  - Should see: between $42 and $70 a cubic yard before anybody brings it ($55 to $92 a m³).
  - Wrong if: it is outside. Write the yard and the price: the app's range was read off eight yards' pages through a search engine.
  - From: [V5.25](plans/V5.25-the-five-changes.md) (F555)
- [ ] **Open [the light, soil and flowering months](plans/V5.24/light-soil-and-months.md) → pick five plants you have grown or know from the ravine.**
  - Should see: the light, the soil and the months you would say yourself; Trembling Aspen in full sun, Silverweed in average to moist soil.
  - Wrong if: a plant you know flowers in another month here, or stands happily where its row says it will not. Say which: a gardener's own yard outweighs a list from elsewhere.
  - From: [V5.24](plans/V5.24-facts-with-a-source.md) (F548, F550)
- [ ] **Open [the 51 plants' photographs](plans/V5.24/photographs.md) → follow the links of the ones you know.**
  - Should see: the plant it is named for, and a picture you would want a stranger to know it by. They lead those plants' pages on the website.
  - Wrong if: it is another plant, or a poor picture of the right one. Write the plant; each has others to lead with. A session chose them, and no botanist has looked.
  - From: [V5.24](plans/V5.24-facts-with-a-source.md) (F545)
- [ ] **Your own yard open → Placement tab → Yard → Already here → Scan this area → compare the trees and buildings it finds with what stands in your yard.**
  - Should see: your trees and buildings, at about their heights. Every measurement behind the scan was made on public neighbourhoods; no session knows where your yard is.
  - Wrong if: a tree is missed, a conifer and a leafy tree are swapped, or a height is far off. Write how long the scan took on your connection (in the container a first scan fetched about 20 MB in 3 s).
  - From: [V3.95](plans/V3.95-the-scan-measured.md), [V3.96](plans/V3.96-which-row-is-which.md)
- [ ] **Put a pin a little more than 200 m outside Edmonton's city limits → Scan this area.**
  - Should see: the status saying the City's survey does not cover the place ("not covered"). Tests say so; the real edge was never tried.
  - Wrong if: it claims the City's heights for a place the survey does not reach.
  - From: [V3.95](plans/V3.95-the-scan-measured.md)
- [ ] **Scan at the Mill Creek bridge you reported (53°31'03.6"N 113°28'31.1"W) → look at the trees at the deck's edges against the satellite photo.**
  - Should see: no giant building where the deck is. Five trees 13.8 to 26 m tall remain at the deck's edges; they are most likely the ravine's own trees, measured from the ravine floor.
  - Wrong if: the photograph shows no trees there, so they are pieces of the deck.
  - From: [V3.96](plans/V3.96-which-row-is-which.md)
- [ ] **Your own design (the one whose shade drew nothing) → Site tab → Sun & Shade → Show shade at noon.**
  - Should see: shade, or a status line that says whether nothing casts or it failed. If it failed the log has the error.
  - Wrong if: nothing is drawn and the line still does not say why.
  - From: [V3.97](plans/V3.97-the-low-winter-sun.md)
- [ ] **View → tick Advanced tools → open the first example park (Look at an example park) → Site tab → Slope → Generate → copy the status line under it here (its source, maximum and mean).**
  - Since V4.37 the park that opens is the third version (the owner kept one park). Its fire circle is not where the first's was, so the 2 to 3.4% below is the first version's; the status line and whether anything in the lot is magenta are what still settle it.
  - Since V4.38 (F342) the page reads the City's bare ground first, so the status line names it, not the contours. Measured here on that ground: the third park's fire circle 3.9% on average and at most 5.8%, nothing in the lot over 20% (at most 13.8%); magenta only in the rectangle's north-east corner, on the ravine's bank outside the outline.
  - Should see: on the City's contours the first fire circle reads 2 to 3.4% and nothing in the lot passes 12%.
  - Wrong if: magenta (over 33%) on the fire circle, as you saw. No source the page can use reproduced it, and the status line from your machine is what would settle it.
  - From: [V4.26](plans/V4.26-the-ground-under-the-3d.md)
- [ ] **Open three or four plant pages whose growth line names the USDA (big bluestem is one) and compare the plant the USDA's PLANTS page shows for that name.**
  - Should see: the same species. Where a name matched only through a synonym or an -i / -ii ending, the match was by name alone.
  - Wrong if: the USDA's record is a different plant. Also yours to judge: the band assumes 1.5 times the years per step of growth rate, which no source states, which is why the page says "may take".
  - From: [V4.20](plans/V4.20-the-growth-rates-sourced.md), [V4.19](plans/V4.19-where-the-growth-rates-come-from.md)
- [ ] **Standing in the example's kind of yard, or your own: is the ground as flat as the City's 0.5 m contours say?**
  - Should see: the roof water in the Flyover's shower pooling or running where it really does in rain.
  - Wrong if: water in the yard runs somewhere the picture does not show. A person standing in the yard knows better than the contours.
  - From: [V4.15](plans/V4.15-the-house-working.md)
- [ ] **For the park: ask the City about the three beds at the half circle's east end inside its 10 m, about the tap, where its line for the top of the bank runs, and what its purple area means.**
  - Should see: a yes or no for the beds (if no, those three become flowers and the half circle keeps 17 beds).
  - Wrong if: nothing to see; the answer changes the design. Also only checkable on the ground: the soil, buried services, whether nurseries can supply 86 kinds in these numbers, and the lot's registration (placed to about a metre from the satellite tiles).
  - From: [V4.24](plans/V4.24-an-example-park.md), [V4.27](plans/V4.27-the-parks-second-version.md), [V4.28](plans/V4.28-the-parks-third-version.md)
- [ ] **Read Esri's terms for World Imagery (the satellite view).**
  - Should see: that a free app may use the tiles without an account.
  - Wrong if: they forbid it; then the street map becomes the only default. No session could read the terms.
  - From: the yearly list in [`MAINTENANCE.md`](MAINTENANCE.md)

## Already answered

- **The second run of `fetch_bird_months.py` on your PC** ([V4.07](plans/V4.07-the-birds-checked.md), [V4.06](plans/V4.06-in-this-garden.md)): you asked for it in a session instead, "Lets do the animal photos as well as the remaining bird months" (21 December 2026), and allowed GBIF on the approval card. [V4.47](plans/V4.47-the-animals-photographed-and-the-birds-read.md) made the run and read 8 of the 11 drafts; the three ptarmigans stay drafts, which no run settles (their records follow the hikers).
- **"In this garden"'s rings bright enough to find the plants from the street** ([V4.06](plans/V4.06-in-this-garden.md)): "Yes rings are bright enough", recorded in [V4.07](plans/V4.07-the-birds-checked.md).
- **Whether Tour its year should visit every plant or every kind** ([V4.01](plans/V4.01-what-feels-broken.md)): "every kind is fine", recorded in the same plan.
- **Whether the walker looks crude** ([V3.98](plans/V3.98-the-3d-polish-review.md)): your notes of 12 December said the figure "needs to be more human" ([`feedback/2026-12-12-owner-3d-notes.txt`](feedback/2026-12-12-owner-3d-notes.txt)); he was rebuilt in [V4.14](plans/V4.14-a-gardener-in-the-garden.md). How the new one walks is still open, under *The Walk door*.
- **How the walk looks on a graphics card** ([V4.14](plans/V4.14-a-gardener-in-the-garden.md)): you saw it and reported him "facing backwards" on 17 December ([`BACKLOG.md`](BACKLOG.md)); fixed in [V4.29](plans/V4.29-benches-a-fire-ring-and-the-walkers-way.md). The fix itself is unseen and is under *The Walk door*.
- **The scan in the running app on Windows** ([V3.95](plans/V3.95-the-scan-measured.md)): you tested it and reported four things, which open [V3.96](plans/V3.96-which-row-is-which.md). The review that plan built is unseen and is under *The map*.
- **The park opening from the start screen by hand** ([V4.24](plans/V4.24-an-example-park.md), [V4.27](plans/V4.27-the-parks-second-version.md), [V4.28](plans/V4.28-the-parks-third-version.md)): you opened it and sent pictures of its 3D (the fire circle on sloping ground, [V4.26](plans/V4.26-the-ground-under-the-3d.md)) and of its map ("The labels are overwhelming", [V4.30](plans/V4.30-the-maps-labels-given-room.md)). The Mac's start screen is still under *macOS only*.
- **The 3D rain button of V4.15**: replaced. [V4.16](plans/V4.16-fewer-buttons.md) took the button out and made the shower a beat of the Flyover, which is under *The Look door*.
- **Split view** (View menu, before V4.04): replaced by ◫ Beside the map in [V4.04](plans/V4.04-beside-the-map.md).
- **Every bee's wings beating the whole time** ([V4.95](plans/V4.95-the-month-first-its-pictures-after.md)): replaced. Since [V5.30](plans/V5.30-insects-with-bodies-of-their-own.md) a bee that sits on a flower folds its wings, and beats them in the air. How that looks is under *The insects (V5.30)*.
- **The growth figures having no source** ([V3.100](plans/V3.100-from-a-demo-to-a-place.md)): answered by your four runs of the USDA probe in [V4.19](plans/V4.19-where-the-growth-rates-come-from.md), built in [V4.20](plans/V4.20-the-growth-rates-sourced.md). What is left is under *Facts only you can check*.

## How a session adds to this

- Add the item under its section as one checkbox line (a click path from a cold start) with its three lines: Should see, Wrong if, From (the plan, linked).
- Never tick a box yourself, and never write a date or a result on a line: those are the owner's.
- Never delete or reword away an unticked line. If a later release replaces the feature, move the line to *Already answered* and say which release replaced it.
