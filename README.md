# Prairie Crocus

**Plan a native garden for your Edmonton yard.** Find your yard, let the app plan it with plants native to the Edmonton area, see what it will feed through the year, and print a plan you can plant from.

Prairie Crocus is a free desktop app for Windows and macOS. It needs no account, and your designs stay on your computer.

![A front yard in its fifth July, drawn in 3D: blanketflower, wild bergamot and prairie smoke in flower in the bed beside the front walk, and a small rain garden to its right](docs/img/readme/example-yard-in-3d.jpg)

<p align="center">
  <img src="docs/img/readme/example-yard-overview.jpg" width="49%" alt="The Overview: what flowers from March to October, and 506 kinds of wildlife recorded as eating the yard's plants">
  <img src="docs/img/readme/example-yard-printed-plan.png" width="47%" alt="A page of the printed plan: the bed by the garage and the rain garden, each drawn to scale on a grid of metres, its plants numbered, with a key to what each number is">
</p>

*The example yard, which the start screen opens: in 3D, on the Overview, and on paper.*

<sub>Photographs in the Overview, cropped: Aphrodite Fritillary © Dan Vickers, Song Sparrow © Daniel Levitis, Golden Northern Bumble Bee © John Baker, each [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and from iNaturalist.</sub>

---

## What it does

- **233 plants native to Edmonton.** Every plant the app offers is native within 50 km of the city, checked against herbarium collections and the national plant database (VASCAN). Each one has credited photographs and a page that opens with why to plant it and what it feeds. For the 69 on a local nursery's list, it says which nursery.
- **Plan my yard.** One button fills your beds in layers, from tall plants to groundcover. No beds yet? It lays some out and shows them to you before it plants. Plants go in drifts and repeated groups, with the tall ones placed behind the short ones as seen from your paths and windows. The planner reads the shade on your lot, keeps off lawns, paths and patios, and **Try another** gives you a different plan.
- **Your lot, measured.** **Scan this area** finds the buildings and trees on and around your lot from OpenStreetMap and the City of Edmonton's 2025 LiDAR survey: real roof heights, each tree's height and crown, and the City's own name for the trees it looks after. You review what it found before it goes on the map.
- **Sun, shade and water.** A shade map for any day and hour of the year. Water runs off your roofs and downspouts, around buildings and downhill. Rain gardens and rain barrels are planted for the wet ground they make.
- **What your yard feeds.** The Overview tells you which bees, butterflies, moths and birds the plan supports, drawn from over 4,600 documented links between these plants and the animals that use them. It also shows what flowers month by month, how full the beds are, and how much work the yard will take.
- **A 3D preview.** Walk around the design in 3D, lit by the sun for the month and hour you pick, and grown to the year you choose. Each of the 233 plants is modelled from its photographs.
- **Plant communities.** Ready-made groups of Edmonton natives that grow well together, placed as one and turnable to fit your bed.
- **A plan to take outside.** The PDF has a shopping list with a photograph of each plant, every bed drawn to scale with its plants numbered, how to get the ground ready, and each year's work.
- **Learn as you go.** An example yard, a wild landscape you can walk through and plant in, short lessons and quizzes.

The simple app covers the path from address to printed plan. **View → Advanced tools** shows everything else.

---

## Get started

### Download

Download the installer from the [latest release](https://github.com/yarrowyarrowyarrow/Prairie-Crocus/releases/latest): **`PrairieCrocus-V…-Setup.exe`** for Windows 10 or 11, **`PrairieCrocus-V….dmg`** for macOS 11 Big Sur or newer.

The installers are not code-signed, so the first launch shows a warning once:

- **Windows:** SmartScreen says *"Windows protected your PC"*. Click **More info**, then **Run anyway**, and follow the installer.
- **macOS:** open the `.dmg` and drag **Prairie Crocus** onto **Applications**. Double-click it once; macOS blocks it. Then open the Apple menu → **System Settings → Privacy & Security**, scroll down and click **Open Anyway**. (On macOS 11 to 14, right-click the app → **Open** → **Open** also works.) On Apple Silicon, click Install if macOS offers Rosetta.

After that it opens normally, and **Help → Check for Updates** installs new versions. [INSTALL.md](INSTALL.md) has the details and troubleshooting.

### Your first yard, in five steps

1. **Find your yard.** On the **Site** tab, type your address and press **Find**, or press **Click my yard on the map** and click it.
2. **Outline your yard.** Press **Outline** above the map, click your yard's corners and click the first corner again to close it. Then find your house: on the **Placement** tab, open **Yard**, choose **Scan this area** and press the button.
3. **Plan my yard.** Press **Plan my yard** in the strip above the map. It lays out beds and shows them to you, then fills the ones you keep with plants native to your area. **Try another** gives a different plan.
4. **Look at the overview.** **Design → Overview** says what the plan feeds, when it flowers, how full it is and what it will take.
5. **Print the plan.** **Share → Export → Print the plan (PDF)…** gives the overview, the ground preparation, a shopping list, a planting map and a care calendar.

**To choose the place yourself**, draw a bed first: on the **Placement** tab, open **Yard**, choose **Bed**, press **Draw on the map**, click the bed's corners and click the first corner again to close it. The plan then fills your bed.

The same steps open from **Help → How to Plan Your Yard**.

**It is not an identification guide.** The photographs and descriptions help you choose what to plant; check a plant's identity with a book or a person before you collect it from the wild or eat it.

**What leaves your computer.** Your design stays on your computer. There is no account and no analytics. To look things up, the app sends:

- The address you type or yard you click → OpenStreetMap
- Your yard's pin → Open-Meteo and SoilGrids, for climate, wind and soil
- A box around your yard → the City of Edmonton, Natural Resources Canada or Open-Meteo, for the height of its ground
- **Scan this area**, the same box → OpenFreeMap (or Overpass, when that does not answer), and Meta's canopy map and Esri's satellite photos where the City has no survey
- The part of the map on screen → the map's tile servers
- Which photographs you are shown → iNaturalist's photo store
- **Check for Updates** → GitHub, for the newest version

Nothing else is sent, and feedback goes only when you send it. A photograph you add has its location removed. **Help → Where This Data Came From** credits every service.

**Feedback.** **Help → Send Feedback…** copies your message, ready to email; or [open an issue](https://github.com/yarrowyarrowyarrow/Prairie-Crocus/issues/new) if you have a GitHub account.

---

## Why it's built this way

The app follows thirteen design principles, set out in [`docs/DESIGN_PHILOSOPHY.md`](docs/DESIGN_PHILOSOPHY.md). Among them: relationships between species matter more than the species alone, a garden is designed over years rather than for planting day, uncertainty is shown rather than hidden, and a native planting has to be beautiful enough to be loved, or it will not survive. Indigenous knowledge is honoured through relationship, not extraction, so the app does not encode it.

---

## For developers

Run from source with Python 3.10 or newer:

```bash
git clone https://github.com/yarrowyarrowyarrow/Prairie-Crocus.git
cd Prairie-Crocus
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

The first run builds the plant database in your data folder (`~/.local/share/Site & Pattern/` on Linux; the folder keeps the app's earlier name so existing designs stay put).

The app can also be driven without its window, through a Python API (`src/permadesign_api.py`), a command line (`python -m src.cli`) and an MCP server for AI agents. The same command line builds the plant catalogue as a static website (`python -m src.cli build-site <dir>`). See [`docs/AGENT_API.md`](docs/AGENT_API.md) and [`examples/agent_session.py`](examples/agent_session.py).

The wider documentation:

- [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) — every feature, in the words on screen
- [`docs/README.md`](docs/README.md) — what every document in `docs/` is for
- [`docs/BACKLOG.md`](docs/BACKLOG.md) — what is not built yet; [`docs/plans/`](docs/plans/) the reasoning behind each release
- [`docs/BUILD.md`](docs/BUILD.md) and [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md) — building the installers and cutting a release
- [`LICENSE`](LICENSE) — GNU General Public License, version 3

---

## License

Prairie Crocus is free software under the **[GNU General Public License, version 3](LICENSE)** (GPL-3.0-only): free to use, share and change, as long as any copy you pass on carries its source code and the same freedoms. The data and photographs it ships keep their own licences, listed in [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md).

---

## Acknowledgments

Photographs from [iNaturalist](https://www.inaturalist.org/) contributors (CC0, CC BY and CC BY-SA only, each credited where it appears); plant ranges from VASCAN and GBIF herbarium records; the City of Edmonton's LiDAR and tree inventory; hardiness zones from Natural Resources Canada; soil from AAFC and ISRIC SoilGrids; climate and elevation from [Open-Meteo](https://open-meteo.com/); maps and buildings from OpenStreetMap contributors. [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) lists every source with its licence. If a photograph of yours is credited wrongly, or you would rather it were not here, open an issue and it will be fixed or removed.

Prairie Crocus was built by Marci while studying ecological design in Alberta, with significant help from AI coding tools.
