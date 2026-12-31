#!/usr/bin/env python3
"""
seed_growing_facts.py: the light, the soil moisture and the flowering months of
the plants that were looked up, and who says so (V5.24, F548 and F550;
docs/plans/V5.24-facts-with-a-source.md).

    python scripts/seed_growing_facts.py            # what would change
    python scripts/seed_growing_facts.py --apply    # writes data/plants_master.json
    python scripts/seed_growing_facts.py --table    # the rows as tables with links

None of the 424 plants said where any of the three came from. This file is the
record of the ones that do: a value is changed here, with its source, and never
by hand in the JSON. A test runs it over the catalogue and expects it to change
nothing. All of it was read on 30 December 2026 through a search engine; no
page was opened.

**Light and soil** (:data:`ROWS`) decide where a plan stands a plant. The 233
plants native around Edmonton were read through by eye; 37 read wrong for what
they are (a marsh grass down as a shade plant, a currant of swamps down as
dry), and those were looked up. That read had missed the Blue Grama Grass, which
the use test of V5.13 found planted in a house's shade, so the list was gone
through again, and six more were down as dry that grow in moist woods and
meadows. At least two sources, none of them a shop's care page:

* a light or a soil that most of them name goes in;
* one that most of them leave out, or rule out, comes out;
* where they cannot be told apart, ours stays (:data:`LEFT`).

"Average to moist" is ``medium,high``. ``high`` alone means standing water to
the planner (``zoning.needs_standing_water``), so none here is that.

**Flowering months** (:data:`MONTHS`) are what the calendar, the Overview's
columns and the 3D's flowers go by. The photographs gathered for the owner's
reference page (``data/fetched/photo_candidates.json``) carry their day and
their place, and for 26 plants two or more, taken in Alberta or Saskatchewan,
were filed as in flower in a month the catalogue did not name. The rule:

* a month goes in when two such photographs, **looked at**, show it (not a bud,
  not a seed head, not one person's of one day) **and** a published source
  names it. The photographs alone can be a plant wrongly named or one odd
  autumn; a source alone may speak of Missouri;
* a source about Alberta or Saskatchewan itself decides alone;
* a month neither a photograph nor a source names comes out;
* the rest stay as they were (:data:`LEFT_MONTHS`).

**Go by a photograph's ``place``, never by its ``where``.** That label says
"Alberta or Saskatchewan" of everything in the rectangle round the two, British
Columbia's interior among it, where spring is weeks ahead: 688 of 2,988. Six
plants got a month on that label, and lost it again the same day.

The rest of the catalogue still has no source for any of the three: the USDA's
for some 200 plants should be in the raw file the owner's run of
``fetch_growth_sources.py`` left on their computer (docs/DATA_GAPS.md).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import NamedTuple, Optional

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(_ROOT, "data", "plants_master.json")

SUN, SUN_PART, ANY_LIGHT, PART_SHADE = (
    "full_sun", "full_sun,partial_shade",
    "full_sun,partial_shade,full_shade", "partial_shade,full_shade")
DRY_AVERAGE, AVERAGE_MOIST, ANY_SOIL = (
    "low,medium", "medium,high", "low,medium,high")


class Row(NamedTuple):
    """``light`` or ``water`` is None where it was found right as it stood.
    ``said``: (who, address, what they say) for each source."""
    light: Optional[str]
    water: Optional[str]
    said: tuple


def _mw(page: str, says: str) -> tuple:
    return ("Minnesota Wildflowers",
            f"https://www.minnesotawildflowers.info/{page}", says)


def _wf(code: str, says: str) -> tuple:
    return ("Lady Bird Johnson Wildflower Center",
            f"https://www.wildflower.org/plants/result.php?id_plant={code}", says)


def _ms(page: str, says: str) -> tuple:
    return ("Minnesota Seasons",
            f"https://www.minnesotaseasons.com/Plants/{page}.html", says)


def _sd(number: int, says: str) -> tuple:
    return ("South Dakota State University",
            f"https://openprairie.sdstate.edu/nativeplant/{number}", says)


_BC_TREES = ("https://www2.gov.bc.ca/gov/content/industry/forestry/"
             "managing-our-forest-resources/silviculture/tree-species-selection/"
             "tree-species-compendium-index/")
_BC_SEED = "https://www.env.gov.bc.ca/fia/documents/native_seed_manual/"
_ERA = "https://era.library.ualberta.ca/items/"

ROWS: dict = {
    # ── down as shade plants, and found in the open ─────────────────────────
    "Galium boreale": Row(SUN_PART, None, (
        _sd(147, "partial shade to full sun"),
        ("Massachusetts Natural Heritage", "https://www.mass.gov/info-details/northern-bedstraw",
         "open habitats; shading is a threat to it"))),
    "Spiranthes romanzoffiana": Row(SUN_PART, None, (
        _mw("flower/hooded-ladies-tresses", "sun; wet meadows, fens"),
        ("SEINet", "https://biokic3.rc.asu.edu/seinet/ecoflora/portal/taxa/index.php?tid=2666",
         "usually in full sun"),
        _wf("SPRO", "part shade; moist open places"))),
    "Glyceria grandis": Row(SUN, None, (
        _mw("grass-sedge-rush/american-manna-grass", "sun; marshes, shores"),
        ("Chicago Botanic Garden", "https://www.chicagobotanic.org/plant-information/plant-finder/"
         "glyceria-grandis-american-mannagrass", "full sun, moist soil"),
        ("Prairie Restorations", "https://www.prairieresto.com/Grasses/glyceria-grandis",
         "full sun and wet soil"))),
    "Carex sartwellii": Row(SUN_PART, None, (
        _mw("grass-sedge-rush/sartwells-sedge", "open, wet places"),
        _wf("CASA8", "fens, wet prairies, sedge meadows, wet open thickets"))),
    "Carex pseudocyperus": Row(SUN_PART, None, (
        ("Royal Horticultural Society", "https://www.rhs.org.uk/plants/3095/wd/details",
         "full sun, partial shade"),
        _wf("CAPS", "sun"))),
    "Carex retrorsa": Row(ANY_LIGHT, None, (
        _mw("grass-sedge-rush/retrorse-sedge", "part shade, sun"),
        _ms("retrorse_sedge", "under both sun and shade"),
        _wf("CARE4", "part shade, shade"))),
    "Vaccinium oxycoccos": Row(SUN_PART, None, (
        ("US Forest Service", "https://www.fs.usda.gov/database/feis/plants/shrub/vacoxy/all.html",
         "shade intolerant"),
        ("University of Alberta", _ERA + "6aab353c-617b-442f-8716-7837bca63cbf/download/"
         "6ee0c0d8-0f11-4a74-80ec-f51c5cc92647", "shade intolerant"),
        ("University of Michigan", "https://deepblue.lib.umich.edu/items/"
         "188a4dc4-5e20-4894-8bfe-d1175fa573f0/full", "shade-intolerant"),
        _wf("VAOX", "sun, part shade, shade"))),
    "Scutellaria galericulata": Row(SUN_PART, None, (
        _ms("marsh_skullcap", "full sun to light shade"),
        ("Illinois Wildflowers", "https://illinoiswildflowers.info/wetland/plants/msh_skullcap.html",
         "full or partial sun, wet"))),
    "Symphyotrichum ciliolatum": Row(SUN_PART, None, (
        _mw("flower/lindleys-aster", "part shade to full sun"),
        ("Prairie Restorations", "https://www.prairieresto.com/Forbs/symphyotrichum-ciliolatum",
         "part shade to full sun"))),
    "Canadanthus modestus": Row(SUN_PART, None, (
        _mw("flower/modest-aster", "part shade, sun; moist to wet"),
        ("Watersheds Canada", "https://naturaledge.watersheds.ca/plants/great-northern-aster/",
         "full or partial sun"))),
    "Geum rivale": Row(SUN_PART, None, (
        ("Royal Horticultural Society", "https://www.rhs.org.uk/Plants/7979/Geum-rivale/Details",
         "full sun, partial shade"),
        _wf("GERI2", "sun; wet"),
        _mw("flower/purple-avens", "part shade, shade, sun"))),
    "Lathyrus venosus": Row(SUN_PART, None, (
        _mw("flower/veiny-pea", "part shade, sun; dry open woods"),
        _ms("veiny_pea", "dry upland woods and prairies"),
        ("University of Michigan", "https://climbers.lsa.umich.edu/lathyrus-venosus",
         "open sandy soils to deeply shaded forests"))),
    "Ledum groenlandicum": Row(ANY_LIGHT, None, (
        _wf("legr", "sun, part shade, shade"),
        ("USA National Phenology Network",
         "https://mynpn.usanpn.org/npnapps/species/Rhododendron/groenlandicum",
         "tolerates shade or sun"),
        ("Memorial University", "https://mun.ca/botanicalgarden/media/production/memorial/"
         "administrative/botanical-garden/media-library/learn/rhododendrons.pdf",
         "flowers most in full sun"))),
    "Calla palustris": Row(SUN_PART, None, (
        _mw("flower/wild-calla", "part shade, sun; shallow water"),
        ("Eloise Butler Wildflower Garden",
         "https://friendsofeloisebutler.org/pages/plants/wildcalla.html", "best in full sun"),
        ("NC State Extension",
         "https://plants.ces.ncsu.edu/plants/calla-palustris/common-name/water-dragon/",
         "prefers partial shade"),
        _wf("CAPA", "shade"))),
    "Glyceria striata": Row(ANY_LIGHT, None, (
        ("University of Illinois Extension", "https://extension.illinois.edu/grasses/fowl-manna-grass",
         "sunny to shady"),
        ("University of Tennessee", "https://tnyards.utk.edu/glyceria-striata", "full to part sun"),
        _wf("GLST", "part shade"))),
    "Maianthemum stellatum": Row(ANY_LIGHT, None, (
        _sd(196, "full sun to full shade"),
        _mw("flower/starry-false-solomons-seal", "part shade, sun"),
        _wf("MAST4", "part shade, shade"))),
    "Geum macrophyllum": Row(SUN_PART, AVERAGE_MOIST, (
        _mw("flower/large-leaf-avens", "part shade, sun; moist woods, meadows, along streams"),
        ("Kwantlen Polytechnic University", "https://plantdatabase.kpu.ca/PlantPrint/gemc",
         "part shade; full sun only if kept moist"),
        ("Government of British Columbia", _BC_SEED + "36geum_macrophyllum.pdf",
         "needs a moist site"))),
    "Geum aleppicum": Row(SUN_PART, AVERAGE_MOIST, (
        _mw("flower/yellow-avens", "part shade, sun; moist"),
        ("Eloise Butler Wildflower Garden",
         "https://friendsofeloisebutler.org/pages/plants/yellowavens.html",
         "needs sun, will grow in partial shade; wet to moist"),
        ("University of Tennessee", "https://tnyards.utk.edu/geum-aleppicum/",
         "part to full shade; wet to medium"))),
    # ── down as sun plants, and found in the woods ──────────────────────────
    "Galium triflorum": Row(PART_SHADE, AVERAGE_MOIST, (
        _mw("flower/fragrant-bedstraw", "part shade, shade; moist woods"),
        _wf("GATR3", "part shade, shade; moist woods and thickets"),
        ("Eloise Butler Wildflower Garden",
         "https://friendsofeloisebutler.org/pages/plants/bedstrawfragrant.html",
         "moist, and at least partial shade"))),
    "Leymus innovatus": Row(SUN_PART, None, (
        ("University of Alberta", _ERA + "3607e2e3-5ede-4921-9960-42a71bf637a7/download/"
         "944033d4-74c7-45c8-99b6-b54b650071cf", "open woodlands; tolerates shade"),
        ("Government of British Columbia", _BC_SEED + "15leymus_innovatus.pdf",
         "shade-intolerant to moderately shade-tolerant"),
        ("US Forest Service", "https://research.fs.usda.gov/feis/species-reviews/leyinn",
         "most common on open sites"))),
    # ── a grass and trees that do not grow in shade ─────────────────────────
    "Bouteloua gracilis": Row(SUN, None, (
        ("USDA NRCS plant guide", "https://www.nrcs.usda.gov/plantmaterials/kspmcpg7252.pdf",
         "intolerant of shade"),
        ("Missouri Botanical Garden", "https://www.missouribotanicalgarden.org/PlantFinder/"
         "PlantFinderDetails.aspx?taxonid=242377", "full sun"),
        ("NC State Extension", "https://plants.ces.ncsu.edu/plants/bouteloua-gracilis/",
         "full sun, six hours or more"),
        _wf("BOGR2", "sun"),
        _sd(176, "full sun to partial shade"))),
    "Larix laricina": Row(SUN, None, (
        ("Government of British Columbia", _BC_TREES + "tamarack", "depends on full light"),
        ("Wisconsin Department of Natural Resources", "https://dnr.wisconsin.gov/sites/default/files/"
         "topic/ForestManagement/24315_37.pdf", "very intolerant of shade"))),
    "Populus tremuloides": Row(SUN, None, (
        ("Utah State University Extension",
         "https://extension.usu.edu/treebrowser/catalog/aspen-quaking-trembling",
         "very shade intolerant"),
        ("North Dakota State University", "https://www.ag.ndsu.edu/trees/treeinfo/quaking-aspen",
         "full sun"))),
    "Populus balsamifera": Row(SUN, None, (
        ("Government of British Columbia", _BC_TREES + "balsam-poplar",
         "very intolerant of low light"),
        ("US Forest Service", "https://www.fs.usda.gov/nrs/atlas/tree/741",
         "intolerant of shade"))),
    "Prunus pensylvanica": Row(SUN, None, (
        ("NC State Extension",
         "https://plants.ces.ncsu.edu/plants/prunus-pensylvanica/common-name/fire-cherry",
         "full sun; very intolerant of shade"),
        ("University of Minnesota", "https://trees.umn.edu/pin-cherry-prunus-pensylvanica",
         "does not tolerate shade"))),
    # ── down as dry, and found in moist ground ──────────────────────────────
    "Rubus arcticus": Row(None, AVERAGE_MOIST, (
        _mw("shrub/arctic-raspberry", "wet; bogs, swamps, fens"),
        ("University of Washington", "https://courses.washington.edu/esrm412/protocols/2012/RUAR.pdf",
         "moist to wet soil"))),
    "Ribes glandulosum": Row(None, AVERAGE_MOIST, (
        _mw("shrub/skunk-currant", "moist to wet"),
        ("Watersheds Canada", "https://naturaledge.watersheds.ca/plants/skunk-currant/",
         "moist to wet"),
        _wf("RIGL", "moist"))),
    "Ribes hudsonianum": Row(None, AVERAGE_MOIST, (
        _mw("shrub/northern-black-currant", "moist to wet; swamps, streambanks"),
        ("Montana Field Guide", "https://fieldguide.mt.gov/detail_PDGRO020N0.aspx",
         "moist to wet forest, often along streams"),
        _wf("RIHU", "dry; woodland, swamp, lakeshores"))),
    "Potentilla anserina": Row(None, AVERAGE_MOIST, (
        _mw("flower/silverweed-cinquefoil", "wet sandy shores, wet meadows"),
        _ms("silverweed", "moist to wet"),
        _sd(265, "moist lowland sites"))),
    "Solidago gigantea": Row(None, AVERAGE_MOIST, (
        _sd(390, "moist to wet; no prolonged drought"),
        ("University of Washington", "https://courses.washington.edu/esrm412/protocols/2026/SOGI.pdf",
         "moist to mesic"),
        ("Wild Ones Front Range", "https://frontrange.wildones.org/wp-content/images/sites/105/2025/06/"
         "Solidago-gigantea-full-page-Reduced-File-Size.pdf", "water needs high to moderate"))),
    "Erigeron philadelphicus": Row(None, AVERAGE_MOIST, (
        ("USDA NRCS plant guide", "https://webarchive.library.unt.edu/web/20130222031435/"
         "http://plants.usda.gov/plantguide/pdf/cs_erph.pdf", "moist to very wet"),
        _sd(304, "moist, well-drained; short dry spells"),
        ("Native Plant Society of Texas",
         "https://www.npsot.org/posts/native-plant/erigeron-philadelphicus/", "moist soils"))),
    "Geranium richardsonii": Row(None, AVERAGE_MOIST, (
        ("Utah State University Extension",
         "https://extension.usu.edu/rangeplants/forbs-herbaceous/richardsons-gernanium",
         "moist to semiwet"),
        _sd(445, "moist forest drainages; no drought tolerance"),
        _wf("geri", "moist"))),
    "Osmorhiza longistylis": Row(None, AVERAGE_MOIST, (
        ("Illinois Wildflowers", "https://illinoiswildflowers.info/woodland/plants/aniseroot.htm",
         "moist to mesic"),
        _wf("OSLO", "moist, rich soils"))),
    "Viola rugulosa": Row(None, AVERAGE_MOIST, (
        _sd(165, "moist"),
        _wf("VICA4", "moist"))),
    "Pyrola asarifolia": Row(None, AVERAGE_MOIST, (
        ("US Forest Service", "https://www.fs.usda.gov/database/feis/plants/forb/pyrasa/all.html",
         "typically moist sites"),
        _wf("PYAS", "moist"),
        _mw("flower/pink-pyrola", "dry to wet, moister than its kin"))),
    "Bromus ciliatus": Row(None, AVERAGE_MOIST, (
        _mw("grass-sedge-rush/fringed-brome", "moist"),
        _wf("BRCI2", "moist"))),
    "Anemonastrum canadense": Row(None, AVERAGE_MOIST, (
        ("Prairie Nursery", "https://www.prairienursery.com/canada-anemone-anemone-canadensis.html",
         "medium to moist"),
        ("Royal Horticultural Society", "https://www.rhs.org.uk/plants/86513/wd/details",
         "moist but well-drained"),
        _wf("anca8", "moist"))),
    "Euthamia graminifolia": Row(None, AVERAGE_MOIST, (
        _wf("EUGR5", "moist; damp to drier thickets"),
        ("Illinois Wildflowers", "https://illinoiswildflowers.info/prairie/plantx/gr_goldenrodx.htm",
         "prefers soggier ground than its look-alike"))),
    "Achillea alpina": Row(None, ANY_SOIL, (
        _mw("flower/siberian-yarrow", "average to moist"),
        _wf("acsi", "dry, moist; high drought tolerance"))),
}

#: Looked up, and left as they stood: nobody need look them up again.
LEFT: dict = {
    "Rubus pubescens": "full sun to part shade, average to moist: the sources agree with it",
    "Petasites frigidus": "part shade to shade, moist: upland moist forest, moist shaded ground",
    "Betula papyrifera": "the sources part ways: full sun only (Alberta's shelterbelt guide), "
                         "full sun to part shade (NC State Extension)",
    "Erigeron glabellus": "average to moist here; one source found, and it says moist to dry",
    "Antennaria pulcherrima": "dry here; what is written puts it beside streams, and nobody rates it",
}


class Months(NamedTuple):
    """The months it flowers here, and who names the one that was missing."""
    bloom: str
    said: tuple


MONTHS: dict = {
    "Gutierrezia sarothrae": Months("July–October", (
        ("Southwest Desert Flora", "https://www.southwestdesertflora.com/WebsiteFolders/All_Species/"
         "Asteraceae/Gutierrezia sarothrae, Broom Snakeweed.html", "July to September or November"),
        ("US Forest Service", "https://www.fs.usda.gov/nsl/Wpsm/Gutierrezia.pdf",
         "in some places from June or July"))),
    "Menyanthes trifoliata": Months("May–July", (
        ("University of Washington", "https://courses.washington.edu/esrm412/protocols/2016/METR3.pdf",
         "May through July"),)),
    "Cornus canadensis": Months("June–July", (
        _mw("flower/bunchberry", "May to July"),)),
    "Oenothera cespitosa": Months("May–August", (
        ("Montana Natural History Center", "https://www.montananaturalist.org/?p=68838",
         "in full bloom in late May near Billings"),
        _wf("OECA10", "April to August"))),
    "Lathyrus ochroleucus": Months("May–July", (
        _mw("flower/cream-pea", "May to July"),
        ("University of Michigan", "https://climbers.lsa.umich.edu/lathyrus-ochroleucus/",
         "May to July in Ohio"))),
    "Mahonia repens": Months("April–June", (
        ("University of Arizona Extension", "https://yavapaiplants.extension.arizona.edu/mahonia-repens",
         "April to June"),
        _wf("MARE11", "April to July"))),
    "Caltha natans": Months("June–August", (
        _mw("flower/floating-marsh-marigold", "June to August"),)),
    "Symphyotrichum ericoides": Months("July–September", (
        _ms("white_heath_aster", "the prairie's variety, *pansum*, July to September"),
        _mw("flower/heath-aster", "August to October"))),
    "Hedysarum boreale": Months("May–July", (
        ("Utah Department of Agriculture", "https://ag.utah.gov/wp-content/uploads/2022/07/"
         "Hedysarum-boreale.pdf", "May to August"),
        ("Utah State University", "https://extension.usu.edu/ecorestore/assessment-tool?plant=82",
         "first in flower in May"))),
    "Salix interior": Months("May–June", (
        _mw("shrub/sandbar-willow", "May to July"),
        ("Missouri Department of Conservation",
         "https://mdc.mo.gov/discover-nature/field-guide/sandbar-willow", "May and June"))),
    "Shepherdia argentea": Months("April–May", (
        _wf("shar", "April and May"),
        ("Iowa State University Extension", "https://naturalresources.extension.iastate.edu/"
         "forestry/iowa_trees/trees/buffaloberry.html", "April to June"))),
    "Geranium viscosissimum": Months("June–August", (
        ("Montana State University", "https://www.montana.edu/cdelphia/documents/"
         "Geranium%20viscosissimum-v1-final.pdf", "May to August"),
        _wf("GEVI2", "May to August"))),
    "Solidago rigida": Months("July–September", (
        ("Fermilab", "https://ed.fnal.gov/data/life_sci/vis_tools/plants/stiffgoldenrod.html",
         "July to October"),
        _mw("flower/stiff-goldenrod", "August and September"))),
    "Anthoxanthum hirtum": Months("May–July", (
        _sd(128, "May into July"),)),
    "Symphoricarpos occidentalis": Months("June–August", (
        _mw("shrub/wolfberry", "June to August"),)),
    "Ribes americanum": Months("April–June", (
        ("Flora of North America", "https://floranorthamerica.org/Ribes_americanum", "April to June"),
        ("USDA, North Dakota", "https://webarchive.library.unt.edu/web/20170128031533/"
         "https://www.nrcs.usda.gov/Internet/FSE_PLANTMATERIALS/publications/ndpmcrb9903.pdf",
         "in full flower on 21 May, and for 22 days"))),
    "Allium schoenoprasum": Months("June–August", (
        ("SEINet", "https://biokic3.rc.asu.edu/seinet/ecoflora/portal/taxa/index.php?tid=106019",
         "June to August"),)),
    "Krascheninnikovia lanata": Months("June–August", (
        ("US Forest Service", "https://research.fs.usda.gov/feis/species-reviews/kralan",
         "in Saskatchewan first in flower on 27 June, on average, and for 45 days"),)),
    "Erigeron caespitosus": Months("June–August", (
        ("SEINet", "https://biokic3.rc.asu.edu/seinet/ecoflora/portal/taxa/index.php?tid=1350",
         "June to August"),)),
}

#: Two photographs or more disagree with the record, and it stays.
LEFT_MONTHS: dict = {
    "Solidago gigantea": "two in July, one of them still in bud; Minnesota Wildflowers says August",
    "Polygala senega": "two of one day, 30 May, in one park, just opening",
    "Symphyotrichum ciliolatum": "two of one day, 6 October 2024, by one person; South Dakota and "
                                 "World Plants end it in October, and nobody speaks of here",
    "Salix discolor": "two catkins in May, one of them setting seed already",
    "Salix brachycarpa": "two in July, of its seed capsules and not its flowers",
    "Thalictrum venulosum": "three in flower in the last nine days of May, in and near Edmonton; "
                            "every flora found begins in June",
    "Symphyotrichum lanceolatum": "two in June, which nobody names; South Dakota begins in July",
}


def changes(plants: list) -> list:
    """``[(plant, field, was, is)]``: what applying the rows would write."""
    by_name = {p["scientific_name"]: p for p in plants}
    missing = sorted((set(ROWS) | set(LEFT) | set(MONTHS) | set(LEFT_MONTHS)) - set(by_name))
    if missing:
        raise SystemExit("not in the catalogue: " + ", ".join(missing))
    out = []
    for name, row in ROWS.items():
        for field, value in (("sun_requirement", row.light), ("water_needs", row.water)):
            if value and by_name[name].get(field) != value:
                out.append((by_name[name], field, by_name[name].get(field), value))
    for name, row in MONTHS.items():
        if by_name[name].get("bloom_period") != row.bloom:
            out.append((by_name[name], "bloom_period", by_name[name].get("bloom_period"), row.bloom))
    return out


def _who(said) -> str:
    return ", ".join(f"[{who}]({url.replace(' ', '%20')}): {what}" for who, url, what in said)


def table() -> str:
    """The four tables of docs/plans/V5.24/light-soil-and-months.md, which a
    test holds to them: light and soil, what was left of them, the months, and
    what was left of those."""
    lines = ["| Plant | Light | Soil | Who says so |", "|---|---|---|---|"]
    with open(MASTER, encoding="utf-8") as f:
        common = {p["scientific_name"]: p["common_name"] for p in json.load(f)}

    def left(rows: dict, head: str) -> list:
        return ["", f"| Plant | {head} |", "|---|---|"] + [
            f"| {common[name]} (*{name}*) | {why} |"
            for name, why in sorted(rows.items(), key=lambda kv: common[kv[0]])]
    sys.path.insert(0, _ROOT)
    from src.plant_page_sections import growing_words       # noqa: PLC0415
    for name, row in sorted(ROWS.items(), key=lambda kv: common[kv[0]]):
        light = growing_words({"sun": row.light}).rstrip(".") if row.light else ""
        soil = growing_words({"water": row.water}).replace(" soil.", "") if row.water else ""
        lines.append(f"| {common[name]} (*{name}*) | {light or 'as it was'} "
                     f"| {soil or 'as it was'} | {_who(row.said)} |")
    lines += left(LEFT, "Why")
    lines += ["", "| Plant | In flower | Who names the month that was missing |", "|---|---|---|"]
    for name, row in sorted(MONTHS.items(), key=lambda kv: common[kv[0]]):
        lines.append(f"| {common[name]} (*{name}*) | {row.bloom} | {_who(row.said)} |")
    lines += left(LEFT_MONTHS, "What the photographs from here show, and what was found")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--table", action="store_true")
    args = ap.parse_args(argv)
    if args.table:
        print(table())
        return 0
    with open(MASTER, encoding="utf-8") as f:
        plants = json.load(f)
    todo = changes(plants)
    for plant, field, was, now in todo:
        print(f"{plant['common_name']}: {field} {was} -> {now}")
        plant[field] = now
    print(f"light and soil: {len(ROWS)} plants with a source, {len(LEFT)} looked up and "
          f"left; months: {len(MONTHS)} and {len(LEFT_MONTHS)}. "
          f"{len(todo)} values {'written' if args.apply else 'would change'}.")
    if args.apply and todo:
        with open(MASTER, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(plants, indent=2, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
