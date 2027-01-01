"""
insect_forms.py — which body an insect has in the 3D preview, how long it is and how
it is coloured (V5.30, F173).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md. Until V5.30 every wasp, sawfly,
hoverfly and true fly was one ball with two discs, and every beetle, bug, ant and
grasshopper one dome: 406 kinds on two models, with six groups marked as stand-ins. The
viewer now has 69 bodies for them and twelve for the bees
(``html/scene3d/21c-insectforms.js``, ``21d-crawlers.js``, ``21e-hoppers.js``), and **this
table says which one a kind has**. The viewer knows no species, only what it is told here.

What a row is, and what it is not:

* **A body plan by genus.** Its name must be a row of ``IN_FORMS`` in the viewer;
  ``tests/test_insect_forms.py`` holds the two lists equal, both ways.
* **Colours read off the app's own photographs** (``data/fauna_master.json`` names them), a
  genus at a time and a kind by itself where its photograph differs. They are a likeness, not a
  record: nothing here goes into the catalogue, a card, a list or a score.
* **A typical body length, in millimetres, from general field-guide knowledge.** An
  estimate, and the caption in the picture says so (*about 12 mm*). A length on record
  wins (``scene_wildlife._size_for``).

A genus with no row gets its group's plain body and length (:data:`GROUPS`), so a new
arrival is drawn as what it is before anybody has looked at it. Butterflies and moths are
in ``src/lep_looks.py``.

Qt-free and DB-free.
"""

from __future__ import annotations

_K = "#191613"           # black, as an insect is black
_Y = "#f0c52c"           # a yellowjacket's yellow
_G = "#e0b03a"           # a duller, more golden one
_C = "#ece6d2"           # cream
_R = "#c8381c"           # red
_O = "#d8742a"           # orange
_RUST = "#7a3418"
_RED_EYE = "#7c3a28"     # brick red. The light of a yard takes what little green and blue a dark red has:
_DARK_EYE = "#6c3424"    # #7a2018, as it was, came out (109, 6, 9), a ladybird's red
_BROWN_EYE = "#5a3022"

# What the viewer reads of a look (21c-insectforms.js says it in full): `body` and its parts
# (head, thorax, abdomen, belly, legs, shin, face, eyes, feel, hair, hairab …); `bands`
# (colour, how they lie, how many, from which); `front` and `tip` (colour, how far down the
# abdomen); `wing` (a tint) and `wingmark`; a crawler's `mark` and `dots` (colour, which).


def _row(form: str, mm: float, body: str = _K, **look) -> dict:
    return {"form": form, "mm": mm, "look": {"body": body, "abdomen": body, **look}}


def _syrphid(mm, band=_Y, lie="bars", form="hoverfly", **look):
    """A hoverfly of the common sort: bronze in front, yellow on black behind."""
    base = dict(abdomen=_K, legs="#d9a23a", scut="#c9b44a", face="#e6d27a",
                eyes=_BROWN_EYE, wing="clear")
    if band:
        base["bands"] = [band, lie]
    return _row(form, mm, **{"body": "#33402a", **base, **look})


def _dark_fly(mm, form="slimfly", body="#55565a", **look):
    return _row(form, mm, body, **{"legs": _K, "eyes": _DARK_EYE, "hair": _K, "hairab": _K,
                                   "wing": "clear", **look})


def _flesh_fly(mm):
    """Grey, black-striped in front and checkered behind, red-eyed."""
    return _row("blowfly", mm, "#8e8d86", abdomen="#4a4a48", stripes=_K, bands=["#a8a79e", "check"],
                legs=_K, eyes="#a84432", hair=_K, hairab=_K, wing="clear")


def _gall_midge(mm):
    return _row("midge", mm, "#4a2a20", abdomen="#b8382a", legs="#6a4a3a", wing="milky")


def _lady(mm, back, **look):
    return _row("ladybeetle", mm, back, **{"pron": _K, "pronedge": "#f0e6cf", "head": _K, "legs": _K, **look})


GENUS = {
    # ── wasps that nest together
    "Vespula": _row("yellowjacket", 12, face=_Y, legs=_Y, bands=[_Y, "jacket"], collar=_Y, scut=_Y, wing="amber"),
    "Dolichovespula": _row("yellowjacket", 13, face=_C, legs=_K, bands=[_C, "rear"], collar=_C, wing="smoky"),
    "Polistes": _row("paperwasp", 17, "#5a2a1a", abdomen="#4a2418", legs="#8a4a24", bands=["#c98a3a", "thin"], face="#a8562a", wing="smoky"),
    # ── thread-waisted wasps
    "Ammophila": _row("threadwaist", 24, front=["#d2691e", 0.5], waist="#d2691e", wing="clear"),
    "Podalonia": _row("digger", 17, front=["#c9541c", 0.55], wing="smoky"),
    "Isodontia": _row("digger", 17, hair="#8a8678", wing="dark"),
    "Prionyx": _row("digger", 17, hair="#8a8678", wing="dark"),
    "Sceliphron": _row("muddauber", 24, legs=_Y, collar=_Y, scut=_Y, wing="amber"),
    "Sphex": _row("digger", 22, front=["#c9541c", 0.6], legs="#c9541c", hair="#c9a94e", wing="amber"),
    # ── potter and mason wasps
    "Eumenes": _row("potterwasp", 14, bands=[_C, "rear"], collar=_C, scut=_C, face=_C, wing="smoky"),
    "Euodynerus": _row("masonwasp", 12, bands=[_Y, "thin", 3], collar=_Y, face=_Y, legs=_G, wing="smoky"),
    "Ancistrocerus": _row("masonwasp", 10, bands=[_Y, "thin"], collar=_Y, face=_Y, legs=_Y, wing="smoky"),
    "Symmorphus": _row("masonwasp", 10, bands=[_Y, "thin", 4], collar=_Y, face=_Y, legs=_Y, wing="smoky"),
    "Pterocheilus": _row("masonwasp", 12, bands=[_C, "rear"], collar=_C, face=_C, legs="#c9a25a", wing="smoky"),
    "Pseudepipona": _row("masonwasp", 10, bands=[_C, "thin"], collar=_C, face=_C, legs=_O, wing="smoky"),
    "Odynerus": _row("masonwasp", 10, bands=[_C, "rear"], collar=_C, face=_C, legs=_G, wing="smoky"),
    "Pseudomasaris": _row("masonwasp", 16, abdomen=_K, bands=[_Y, "full"], face=_Y, collar=_Y, scut=_Y, legs=_Y, feelend=_Y, wing="amber"),
    # ── sand wasps, beewolves and their kin
    "Philanthus": _row("squarehead", 12, bands=[_Y, "rear"], face=_Y, legs=_Y, collar=_Y, wing="amber"),
    "Ectemnius": _row("squarehead", 10, bands=[_Y, "broken"], legs=_Y, collar=_Y, face="#d8d4c4", wing="smoky"),
    "Cerceris": _row("weevilwasp", 11, bands=[_Y, "rear"], face=_Y, legs=_Y, collar=_Y, wing="smoky"),
    "Eucerceris": _row("weevilwasp", 12, bands=["#ecdc94", "wavy"], face=_C, legs=_Y, collar=_C, wing="smoky"),
    "Bembix": _row("sandwasp", 17, bands=["#e4e4c4", "wavy"], face="#e4e4a8", legs=_Y, hair="#b8b4a0", eyes="#7a9a4a", wing="clear"),
    "Bicyrtes": _row("sandwasp", 14, bands=[_C, "broken"], face=_C, legs=_Y, hair="#b8b4a0", eyes="#6a8a5a", wing="clear"),
    "Aphilanthops": _row("squarehead", 11, bands=["#dc9a34", "broken"], face=_Y, legs=_G, wing="amber"),
    "Gorytes": _row("masonwasp", 10, bands=[_Y, "rear", 4], face=_Y, legs=_G, collar=_Y, wing="smoky"),
    "Lindenius": _row("squarehead", 6, legs="#4a3a24", wing="smoky"),
    "Liris": _row("digger", 13, hair="#a8a498", wing="smoky"),
    "Lyroda": _row("digger", 9, hair="#a8a498", wing="smoky"),
    "Nysson": _row("masonwasp", 7, bands=["#e0a23a", "spots", 3], legs="#8a3a1c", wing="smoky"),
    "Pemphredon": _row("digger", 8, hair="#a8a498", wing="smoky"),
    "Tachytes": _row("masonwasp", 14, bands=["#c9c4b0", "rear", 4], hair="#b8a878", legs="#4a2a1a", eyes="#6a7a4a", wing="clear"),
    "Oxybelus": _row("squarehead", 7, bands=[_C, "spots"], tip=["#a84a24", 0.86], legs="#8a4a24", wing="clear"),
    # ── spider, cuckoo and parasitic wasps
    "Anoplius": _row("spiderwasp", 12, "#181a22", wing="dark"),
    "Evagetes": _row("spiderwasp", 8, "#181a22", front=["#a83a20", 0.4], wing="smoky"),
    "Ageniella": _row("spiderwasp", 12, "#b8481c", abdomen="#a8401a", legs="#c0562a", wing="rust", wingmark="tipped"),
    "Chrysis": _row("cuckoowasp", 9, "#1c7d78", abdomen="#1f8f5a", front=["#2a57a8", 0.34], legs="#174f50", metal=1, wing="smoky"),
    "Holopyga": _row("cuckoowasp", 6, "#1f6f4a", abdomen="#8a7f2a", legs="#1a4a34", metal=1, wing="smoky"),
    "Pimpla": _row("ichneumon", 13, legs="#d8651c", wing="clear"),
    "Bracon": _row("ichneumon", 4, abdomen="#5a2a18", legs="#3a241a", wing="smoky"),
    "Conura": _row("chalcid", 5, "#2a2018", bands=["#d8b43a", "spots"], legs="#d8b43a", wing="clear"),
    "Leucospis": _row("chalcid", 10, bands=["#ecdcae", "rear"], collar="#ecdcae", legs="#c98a3a", wing="smoky"),
    "Diplolepis": _row("gallwasp", 4, abdomen="#8a3a1c", legs="#9a4a24", wing="smoky"),
    "Diastrophus": _row("gallwasp", 3, abdomen="#3a1c14", legs="#9a4a24", wing="clear"),
    "Hemadas": _row("chalcid", 2.5, "#1c2a2a", legs="#8a6a3a", metal=1, wing="clear"),
    # ── sawflies and horntails
    "Cimbex": _row("sawfly", 25, "#2a2420", abdomen="#4a2a1e", bands=["#d8c48a", "spots"], feel="#d8842a", legs="#8a4a24", wing="smoky"),
    "Dolerus": _row("sawfly", 8, collar="#b5461c", wing="smoky"),
    "Janus": _row("sawfly", 8, abdomen="#8a3a1c", legs=_G, face=_Y, wing="clear"),
    "Metallus": _row("sawfly", 4, legs="#c9b48a", wing="smoky"),
    "Tremex": _row("horntail", 34, "#7a3a1c", abdomen="#2a1a14", bands=["#d8b23a", "front"], legs="#d8a23a", feel="#8a4a24", tail="#2a1a14", wing="amber"),
    "Urocerus": _row("horntail", 30, "#1a1c28", feel="#e0b83a", legs="#c9a23a", front=["#1a1c28", 0.1], wing="dark"),
    # ── true bugs
    "Cosmopepla": _row("shieldbug", 6, mark=["#d8501c", "marks"]),
    "Corimelaena": _row("burrowbug", 3, "#14141a", shine="gloss"),
    "Lygus": _row("plantbug", 5.5, "#7a5a34", pron="#8a6a3a", scut="#e0c04a", legs="#a8824a"),
    "Adelphocoris": _row("plantbug", 7.5, "#4a3020", mark=["#c9a86a", "edges"], legs="#8a6234", feel="#5a3a24"),
    "Lopidea": _row("plantbug", 6, _R, abdomen="#3a3630", mark=[_R, "edges"], legs=_K, head=_K),
    "Neurocolpus": _row("plantbug", 6.5, "#7a6a50", mark=["#4a3c2c", "mottle"], legs="#8a7248", feel="#4a3226"),
    "Plagiognathus": _row("plantbug", 4, mark=["#e4d8b4", "edges"], legs="#d0b478"),
    "Lygaeus": _row("seedbug", 11, "#1c1a1a", mark=["#d8481c", "cross"], film="#1a1a1a", legs=_K),
    "Boisea": _row("seedbug", 12, "#1c1a1a", abdomen="#26221f", mark=[_R, "lines"], legs=_K),
    "Harmostes": _row("seedbug", 7.5, "#b09a6a", mark=["#8a7448", "mottle"], legs="#b8a478"),
    "Heterogaster": _row("seedbug", 7, "#6a5440", mark=["#3a2c22", "mottle"], legs="#8a6a48"),
    "Alydus": _row("broadhead", 11, "#2a221a", abdomen="#3a2c20", legs="#5a3a22"),
    "Corythucha": _row("lacebug", 3.5, "#3a2e24", abdomen="#ece6d6", mark=["#b8ab92", "lace"], legs="#c8a060"),
    "Amphigonalia": _row("leafhopper", 6, "#8fb8a8", abdomen="#86b0a6", head="#a8c8a0", legs="#a8b87a"),
    "Cuerna": _row("leafhopper", 8, "#1f1a1a", mark=["#c8742a", "stripes"], head="#3a2a20", legs="#a8622a"),
    "Graphocephala": _row("leafhopper", 7.5, "#c8401c", abdomen="#2a8f9a", mark=["#c8301c", "stripes"], belly="#e6c93a", legs="#e6c93a", head="#e0b030"),
    "Ponana": _row("leafhopper", 9, "#a8a83a", mark=["#6a4a24", "mottle"], legs="#a89a3a"),
    "Thamnotettix": _row("leafhopper", 6, "#a8985a", mark=["#7a6a3a", "stripes"], legs="#a8985a"),
    "Enchenopa": _row("treehopper", 8, "#5a4030", abdomen="#4a3428", legs="#4a3428", shine="matt"),
    "Clastoptera": _row("spittlebug", 4, "#2a2420", mark=["#dcc46a", "belted"], legs="#8a6a3a"),
    "Okanagana": _row("cicada", 25, "#1c1a18", mark=[_O, "neck"], legs=_O, head=_K),
    "Macrosiphum": _row("aphids", 4, "#8fb86a", legs="#4a4a2a"),
    "Chaitophorus": _row("aphids", 2.3, "#2a2a22", legs="#1f1c18"),
    "Tamalia": _row("aphids", 2, "#3a3a2c", legs="#26221c"),
    "Prociphilus": _row("woollyaphids", 3, "#6a7a7a", legs="#3a3a34"),
    "Mordwilkoja": _row("woollyaphids", 2.5, "#5a6a5a", legs="#3a3a34"),
    "Pachypappa": _row("woollyaphids", 2.5, "#5a6a5a", legs="#3a3a34"),
    "Thecabius": _row("woollyaphids", 2.5, "#5a6a5a", legs="#3a3a34"),
    "Adelges": _row("woollyaphids", 2, "#3a2c34", legs="#2a2224"),
    "Chionaspis": _row("scales", 3, "#eeeade", legs="#a8783a"),
    # ── ants
    "Camponotus": _row("ant", 9, head=_K, thorax="#5a1c14", legs="#3a1410"),
    "Formica": _row("ant", 6.5, head="#a8401c", thorax="#a8401c", legs="#7a301a"),
    "Lasius": _row("ant", 3.5, "#6a4424", thorax="#7a5230", abdomen="#5a3a20", legs="#8a6034", shine="matt"),
    "Tapinoma": _row("ant", 3, "#1f1814", legs="#3a2c22"),
    # ── grasshoppers, katydids, tree crickets
    "Melanoplus": _row("grasshopper", 22, "#5a5236", abdomen="#a89a4a", cover="#4a4230", fleck=1, legs="#6a603a", shin="#b83028"),
    "Scudderia": _row("katydid", 38, "#6fa83a", abdomen="#8ab84a", cover="#5f9a34", legs="#7ab04a", eyes="#a87a3a"),
    "Oecanthus": _row("treecricket", 14, "#c4cf9a", abdomen="#cdd6a4", legs="#c9d0a0", feel="#8a8a5a", wing="green"),
    "Conocephalus": _row("meadowkatydid", 14, "#6f9a3f", abdomen="#7fa84a", cover="#8a6a3a", legs="#8aa04a", stripe="#6a4a2a"),
    "Frankliniella": _row("thrips", 1.2, "#d8b85a", legs="#c9b070", wing="milky"),
    # ── dragonflies and lacewings
    "Anax": _row("dragonfly", 72, "#4a8a3a", abdomen="#3a5aa8", head="#6a9a3a", eyes="#4a6a3a", legs=_K, wing="clear"),
    "Libellula": _row("dragonfly", 44, "#7a5a34", abdomen="#8a6434", tip=[_K, 0.7], eyes="#4a2c1a", legs=_K, wing="clear", wingmark="spots"),
    "Sympetrum": _row("dragonfly", 33, "#8a2a18", abdomen="#c0341c", head="#a8402a", eyes=_RED_EYE, legs=_K, wing="clear"),
    "Enallagma": _row("damselfly", 32, "#3a8ad0", bands=[_K, "rear"], head="#3a8ad0", eyes="#2a5a9a", legs=_K, wing="clear"),
    "Chrysopa": _row("lacewing", 12, "#8fc05a", abdomen="#9fcc6a", eyes="#c9a030", legs="#a8d07a", feel="#a8b87a", wing="green"),
    "Chrysoperla": _row("lacewing", 10, "#9cc86a", abdomen="#a8d078", eyes="#c9a030", legs="#b0d488", feel="#a8b87a", wing="green"),
    # ── hoverflies
    "Syrphus": _syrphid(11), "Eupeodes": _syrphid(10), "Lapposyrphus": _syrphid(11), "Dasysyrphus": _syrphid(9),
    "Melangyna": _syrphid(9), "Parasyrphus": _syrphid(9), "Megasyrphus": _syrphid(13, lie="front"),
    "Epistrophe": _syrphid(11, "#f0a83a", "front"), "Epistrophella": _syrphid(9, "#f0a83a", "front"),
    "Meliscaeva": _syrphid(10, form="slimhover"),
    "Scaeva": _syrphid(13, "#ece8dc", body="#1f2a33", legs="#6a5a3a", scut="#8a8a5a"),
    "Allograpta": _syrphid(7, "#f0c53a", form="slimhover", collar=_Y),
    "Toxomerus": _syrphid(6, _K, "thin", form="slimhover", abdomen="#e0a83a", collar=_Y),
    "Sphaerophoria": _syrphid(8, "#f0c22a", "front", form="slimhover", collar=_Y),
    "Platycheirus": _syrphid(8, "#c9a05a", form="slimhover", body="#2c332a", scut="#3a4030", legs="#a8803a", face="#3a3f34"),
    "Melanostoma": _syrphid(7, "#d08a3a", form="slimhover", body="#2c332a", scut="#3a4030", legs="#b8863a", face="#3a3f34"),
    "Baccha": _syrphid(10, "#a8843a", "spots", form="wandhover", body="#2a2c28", scut="#3a3a30", legs="#a8803a", face="#3a3a30", wing="smoky"),
    "Paragus": _syrphid(5, None, form="slimhover", body=_K, scut="#2a2a24", tip=["#a84a24", 0.5]),
    "Leucozona": _syrphid(11, None, form="dronefly", body="#3a4038", front=["#e4d8a8", 0.3], hair="#c9b47a", legs=_K),
    "Anasimyia": _syrphid(9, "#a8a070", body="#3a3628", stripes="#8a8460", scut="#4a4634", legs="#5a4a2a", face="#8a8460"),
    "Eurimyia": _syrphid(9, "#a8a070", body="#3a3628", stripes="#8a8460", scut="#4a4634", legs="#5a4a2a", face="#8a8460"),
    "Asemosyrphus": _syrphid(10, "#a8a070", body="#33322a", stripes="#8a8460", scut="#4a4634", legs="#5a4a2a", face="#6a6448"),
    "Helophilus": _syrphid(13, "#e8a83a", "sides", form="dronefly", body="#26221c", stripes="#d8c47a", hair="#a89058", legs="#a8742a"),
    "Parhelophilus": _syrphid(11, "#e09a3a", "sides", form="dronefly", body="#3a3222", stripes="#d8c47a", hair="#a89058", legs="#c08a3a"),
    "Polydontomyia": _syrphid(12, "#8a7a4a", "thin", form="dronefly", body="#2c2a22", abdomen="#5a3220", hair="#8a7a50", legs="#5a3a20"),
    "Eristalis": _syrphid(12, "#d8c48a", "thin", form="dronefly", body="#3a3222", hair="#b08a4a", legs=_K, scut="#5a4a2a", face="#8a7a50"),
    "Mallota": _syrphid(14, None, form="furryhover", body="#2a2620", hair="#d8b04a", hairab="#241d17", legs=_K, face="#c9a84a"),
    "Volucella": _syrphid(13, None, form="furryhover", body=_K, hair="#e0b83a", hairab="#26201a", legs=_K, face="#d8b04a"),
    "Microdon": _syrphid(11, None, form="dronefly", body="#24302a", abdomen="#1f2a28", metal=1, hair="#a8905a", legs="#3a2a1c", face="#2a3a30", scut="#3a2a1c"),
    "Orthonevra": _syrphid(6, None, body="#1f3a34", abdomen="#1f2a3a", metal=1, legs=_K, face="#1f3a34", scut="#1f3a34", wingmark="bands"),
    "Cheilosia": _syrphid(9, None, body="#23241f", legs="#2a241c", face="#23241f", scut="#2a2a22", hair="#8a7a58"),
    "Pipiza": _syrphid(8, "#d8862a", "spots", body="#1f201c", legs="#5a4024", face="#2a2a24", scut="#2a2a22"),
    "Trichopsomyia": _syrphid(6, None, body="#1f201c", legs="#5a4024", face="#2a2a24", scut="#2a2a22"),
    "Rhingia": _syrphid(9, "#3a4450", "thin", body="#5a5f62", abdomen="#3f4f66", stripes="#3a3e40", legs="#a86a2a", face="#d8842a", scut="#8a7a5a"),
    "Copestylum": _syrphid(9, None, form="dronefly", body="#1f2433", abdomen="#1f2433", metal=1, legs=_K, face="#c9a84a", scut="#1f2433", hair=_K),
    "Brachyopa": _syrphid(8, None, body="#6a5a48", abdomen="#a8582a", legs="#a8642a", face="#c08a4a", scut="#8a6a4a"),
    "Hammerschmidtia": _syrphid(12, None, form="woodhover", body="#8a4a24", abdomen="#a85a2a", legs="#a8642a", face="#c08a4a", scut="#a86a3a"),
    "Blera": _syrphid(11, None, form="woodhover", body="#1f211c", legs="#5a3a20", face="#d8b44a", scut="#2a2a22", hair="#8a7a50"),
    "Chalcosyrphus": _syrphid(12, None, form="woodhover", body="#1f2124", legs="#3a2a1c", face="#3a3a30", scut="#2a2a28"),
    "Xylota": _syrphid(11, None, form="woodhover", body="#1f2420", legs="#4a3420", shin="#d8a83a", face="#4a4a3c", scut="#2a2f26"),
    "Tropidia": _syrphid(10, "#d8862a", "spots", form="woodhover", body="#2a2a26", legs="#8a5a2a", face="#c9b47a", scut="#3a382c"),
    "Sericomyia": _syrphid(14, _Y, "broken", form="dronefly", body="#2a221a", legs="#a8622a", scut="#7a3a1c", hair="#8a6a3a"),
    "Sphecomyia": _syrphid(13, _Y, "rear", form="wasphover", body=_K, collar=_Y, legs=_G, face=_Y),
    "Spilomyia": _syrphid(14, _Y, "full", form="wasphover", body=_K, collar=_Y, legs=_Y, face=_Y, eyes="#5a2a18"),
    "Temnostoma": _syrphid(13, _Y, "rear", form="wasphover", body=_K, collar=_Y, legs=_G, face=_Y),
    # ── bee flies
    "Bombylius": _row("beefly", 10, "#4a3018", hair="#b88a4a", hairab="#a87a42", legs=_K, wing="clear", wingmark="spots"),
    "Anastoechus": _row("beefly", 11, "#5a5448", hair="#c0b8a6", hairab="#c8c0ac", legs=_K, wing="clear"),
    "Systoechus": _row("beefly", 9, "#6a5028", hair="#d8ac54", hairab="#dcb862", legs="#4a3420", wing="clear"),
    "Conophorus": _row("beefly", 9, "#4a4238", hair="#8a7c68", hairab="#7a6c5a", legs=_K, wing="smoky"),
    "Anthrax": _row("flatbeefly", 9, hair="#3a322a", legs=_K, wing="dark", wingmark="net"),
    "Hemipenthes": _row("flatbeefly", 10, hair="#6a4a2c", legs=_K, wing="clear", wingmark="half"),
    "Exoprosopa": _row("flatbeefly", 13, "#4a3f34", abdomen="#3a2f28", bands=["#c8ae84", "front"], hair="#8a7254", legs=_K, wing="brown", wingmark="bands"),
    "Paravilla": _row("flatbeefly", 11, "#5a4628", abdomen="#4a3820", bands=["#dcbc6a", "rear"], hair="#c8a050", legs="#3a2a1c", wing="clear"),
    "Poecilanthrax": _row("flatbeefly", 13, "#2e2620", bands=["#d8b444", "front"], hair="#a88440", legs=_K, wing="brown"),
    "Poecilognathus": _row("flatbeefly", 5, "#a89a64", abdomen="#d8cc8a", bands=["#a8985a", "thin"], hair="#d8d0a8", legs="#4a3f28", wing="clear"),
    "Villa": _row("flatbeefly", 12, bands=["#e8dfc8", "rear"], hair="#b9924e", legs=_K, wing="clear"),
    # ── other flies
    "Lucilia": _row("blowfly", 9, "#2e9a4e", abdomen="#2f9f56", metal=1, legs=_K, eyes="#8a3a26", hair=_K, hairab=_K, wing="clear"),
    "Calliphora": _row("blowfly", 11, "#2f3440", abdomen="#2a3a66", metal=1, legs=_K, eyes="#8a3a26", hair=_K, hairab=_K, face="#a8823a", wing="clear"),
    "Cynomya": _row("blowfly", 11, "#26324a", abdomen="#2a4a8a", metal=1, legs=_K, eyes=_RED_EYE, hair=_K, hairab=_K, face="#c9a03a", wing="clear"),
    "Phormia": _row("blowfly", 8, "#1f3a34", abdomen="#1f4038", metal=1, legs=_K, eyes=_DARK_EYE, hair=_K, hairab=_K, wing="clear"),
    "Mesembrina": _row("blowfly", 13, "#1a1c26", hair=_K, hairab=_K, eyes=_DARK_EYE, wing="clear", wingmark="root"),
    "Sarcophaga": _flesh_fly(11), "Blaesoxipha": _flesh_fly(9), "Senotainia": _flesh_fly(6), "Sphenometopa": _flesh_fly(7),
    "Limnophora": _dark_fly(5, bands=["#8a8a84", "front"]), "Lispe": _dark_fly(7), "Phaonia": _dark_fly(9, stripes=_K),
    "Myospila": _dark_fly(8, stripes=_K), "Botanophila": _dark_fly(6), "Chirosia": _dark_fly(6), "Morellia": _dark_fly(7, "blowfly", "#3a4048", stripes=_K),
    "Scathophaga": _row("dungfly", 9, "#a07a2a", hair="#d9ac3c", hairab="#d9ac3c", legs="#a07a2a", eyes=_RED_EYE, wing="amber"),
    "Clusia": _row("slimfly", 5, "#b8742a", abdomen="#8a4e1e", legs="#d8a44a", eyes=_RED_EYE, hair=_K, wing="amber"),
    "Exorista": _row("bristlefly", 11, "#4a4a46", abdomen=_K, stripes=_K, bands=["#9a988e", "front"], hair=_K, hairab=_K, legs=_K, eyes=_RED_EYE, wing="clear"),
    "Adejeania": _row("bristlefly", 14, "#a8561c", abdomen="#d8701e", hair=_K, hairab=_K, legs="#a8642a", face="#e8cc8a", eyes=_RED_EYE, wing="amber"),
    "Hystricia": _row("bristlefly", 13, "#3a2c20", abdomen="#b8481c", hair=_K, hairab=_K, legs=_K, face="#d8b47a", eyes=_RED_EYE, wing="brown"),
    "Epalpus": _row("bristlefly", 10, "#5a4a38", abdomen="#2a2420", tip=["#e4dcc4", 0.78], hair=_K, hairab=_K, legs="#a8582a", face="#d8b47a", eyes=_RED_EYE, wing="smoky"),
    "Peleteria": _row("bristlefly", 12, "#3a3a38", abdomen="#26221f", hair=_K, hairab=_K, legs=_K, face="#c9b08a", eyes=_RED_EYE, wing="smoky"),
    "Strongygaster": _row("blowfly", 5, hair=_K, hairab=_K, legs=_K, eyes=_RED_EYE, wing="clear"),
    "Zaira": _row("bristlefly", 8, "#33332f", abdomen=_K, bands=["#8a887c", "front"], hair=_K, hairab=_K, legs=_K, eyes=_RED_EYE, wing="clear"),
    "Eumea": _row("bristlefly", 8, "#4a4a46", abdomen=_K, bands=["#8a887c", "front"], hair=_K, hairab=_K, legs=_K, eyes=_RED_EYE, wing="clear"),
    "Phasia": _row("blowfly", 7, "#4a4438", abdomen="#8a5a2a", stripes="#2a2620", hair=_K, hairab=_K, legs="#3a2a1c", eyes=_RED_EYE, wing="clear"),
    "Neorhynchocephalus": _row("beefly", 13, "#4a4030", abdomen="#2a241e", bands=["#c9b88a", "rear"], hair="#a8966a", hairab="#8a7a54", legs="#5a4430", wing="clear"),
    "Physocephala": _row("waspfly", 12, "#2a1f1a", bands=["#d8c07a", "thin"], face="#e0b84a", legs="#8a4a24", wing="smoky"),
    "Physoconops": _row("waspfly", 11, "#26201c", bands=["#c9b07a", "thin"], face="#e0c05a", legs="#7a3a1c", wing="smoky"),
    "Myopa": _row("waspfly", 9, "#6a3a22", abdomen="#7a4224", bands=["#c9b08a", "thin"], face="#ecdcb4", legs="#8a4a28", wing="smoky"),
    "Tabanus": _row("horsefly", 20, collar=_C, legs="#3a241a", eyes="#3a2a2a", wing="smoky"),
    "Chrysops": _row("horsefly", 9, "#6a6a3a", abdomen="#d8b83a", stripes=_K, bands=[_K, "lines"], legs="#7a5a2a", eyes="#4a8a4a", wing="clear", wingmark="bands"),
    "Stratiomys": _row("soldierfly", 13, bands=[_Y, "spots"], scut=_Y, face=_Y, legs="#a8742a", hair="#a8946a", eyes="#3a2a20", wing="amber"),
    "Hedriodiscus": _row("soldierfly", 11, abdomen="#1f211a", bands=["#a8c04a", "sides"], scut="#a8c04a", face="#a8b04a", legs="#a8863a", wing="clear"),
    "Bibio": _row("marchfly", 9, hair="#4a4238", legs=_K, wing="milky"),
    "Campiglossa": _row("fruitfly", 4, "#7a7460", abdomen="#8a846c", legs="#a88a4a", eyes="#4a6a4a", hair=_K, wing="brown", wingmark="net"),
    "Dioxyna": _row("fruitfly", 4, "#7a7460", abdomen="#8a846c", legs="#a88a4a", eyes="#4a6a4a", hair=_K, wing="brown", wingmark="net"),
    "Euaresta": _row("fruitfly", 5, "#8a7248", abdomen="#a08452", legs="#b8924a", eyes="#4a6a4a", hair=_K, wing="brown", wingmark="net"),
    "Terellia": _row("fruitfly", 5, "#b0a060", abdomen="#b8a868", bands=[_K, "spots"], legs="#c9a24a", eyes="#4a7a4a", hair=_K, wing="clear", wingmark="bands"),
    "Eurosta": _row("fruitfly", 6, "#7a5630", abdomen="#8a6236", legs="#a8763a", eyes="#5a3a24", hair=_K, wing="brown", wingmark="net"),
    "Eutreta": _row("fruitfly", 6, "#3a2c24", abdomen="#8a3a20", legs="#7a4a28", eyes="#3a5a3a", hair=_K, wing="dark", wingmark="net"),
    "Tritoxa": _row("fruitfly", 7, "#26202c", legs=_K, eyes=_BROWN_EYE, hair=_K, wing="dark", wingmark="white"),
    "Agromyza": _row("fruitfly", 3, legs=_K, eyes=_BROWN_EYE, hair=_K, wing="clear"),
    "Aulagromyza": _row("fruitfly", 2.5, legs="#6a5a3a", eyes=_BROWN_EYE, hair=_K, wing="clear"),
    "Phytomyza": _row("fruitfly", 2.5, "#3a3a34", legs="#8a7a4a", eyes=_BROWN_EYE, hair=_K, wing="clear"),
    "Euhexomyza": _row("fruitfly", 3, legs=_K, eyes=_BROWN_EYE, hair=_K, wing="clear"),
    "Liriomyza": _row("fruitfly", 2, "#2a2820", abdomen="#4a4424", bands=["#d8c44a", "thin"], face=_Y, scut=_Y, legs="#d8c44a", eyes=_BROWN_EYE, hair=_K, wing="clear"),
    "Asteromyia": _gall_midge(2), "Blaesodiplosis": _gall_midge(2.5), "Contarinia": _gall_midge(2), "Dasineura": _gall_midge(2),
    "Rabdophaga": _gall_midge(3), "Rhopalomyia": _gall_midge(2.5),
    "Atrichopogon": _row("midge", 2, "#3a322a", legs="#8a7a54", wing="clear"),
    # ── beetles
    "Adalia": _lady(4.5, "#c8301a", dots=[_K, "two"]),
    "Anisosticta": _lady(4, "#d8b45a", dots=[_K, "thirteen"], pron="#d8b45a", head="#d8b45a", legs="#a8823a"),
    "Brachiacantha": _lady(4, "#1c1a18", dots=["#e08a2a", "pairs"], pronedge="#e08a2a"),
    "Calvia": _lady(5, "#7a3418", dots=["#efe2bd", "cream"], pron="#7a3418", pronedge="#efe2bd", head="#7a3418", legs="#7a3418"),
    "Coccinella": _lady(6.5, "#d8481c", dots=[_K, "nine"]),
    "Hippodamia": _lady(6, "#dc5a20", dots=[_K, "thirteen"]),
    "Hyperaspis": _lady(3, "#1a1816", dots=["#e8c86a", "pairs"], pronedge="#e8c86a"),
    "Agrilus": _row("jewelbeetle", 9, "#6e5a2e", abdomen="#5c6a3a", metal=1, legs="#3c3a20"),
    "Anthaxia": _row("jewelbeetle", 6, "#3a3a30", metal=1, legs="#2a2a22"),
    "Buprestis": _row("jewelbeetle", 15, "#2a4a3a", abdomen="#26402f", metal=1, dots=["#e0b83a", "pairs"], legs="#26382c"),
    "Dicerca": _row("jewelbeetle", 17, "#6a5a42", abdomen="#5f5240", metal=1, ribs=1, legs="#4a3f2c"),
    "Anastrangalia": _row("longhorn", 10, abdomen="#a8341c", dots=[_K, "two"]),
    "Batyle": _row("longhorn", 9, "#b5301c", legs=_K, feel=_K, head=_K),
    "Bellamira": _row("longhorn", 21, "#a8783a", abdomen="#b88a42", mark=["#5a3a1c", "edge"], legs="#a8743a", feel="#8a5a2a"),
    "Brachysomida": _row("longhorn", 8, legs=_K), "Trachysida": _row("longhorn", 11, hair="#a8986a"),
    "Cortodera": _row("longhorn", 10, abdomen="#a8743a", legs="#7a4a24", hair="#b8a878"),
    "Clytus": _row("longhorn", 12, mark=["#e6c02e", "hooks"], legs="#8a4a20", feel="#8a4a20"),
    "Megacyllene": _row("longhorn", 17, mark=[_Y, "hooks"], pronedge=_Y, legs="#a8522a", feel="#5a3420"),
    "Judolia": _row("longhorn", 11, mark=["#e0b02e", "three"], legs=_K),
    "Crossidius": _row("longhorn", 14, abdomen="#c8481c", pron="#a83a1c", mark=[_K, "patch"], legs=_K),
    "Cyrtophorus": _row("longhorn", 8, abdomen="#4a2a1c", mark=["#e4dcc4", "three"], legs="#3a241a"),
    "Etorofus": _row("longhorn", 12, abdomen="#a8763a", mark=[_K, "tip"], legs="#5a3420"),
    "Evodinus": _row("longhorn", 10, abdomen="#c9a25a", mark=[_K, "flecks"], legs="#3a2a1c"),
    "Gnathacmaeops": _row("longhorn", 9, abdomen="#a8824a", legs="#5a3c20", hair="#a8986a"),
    "Grammoptera": _row("longhorn", 7, "#3a382f", hair="#b8b4a0", legs="#5a4024"),
    "Lepturobosca": _row("longhorn", 13, "#5a4420", abdomen="#b8923a", hair="#e0bc54", legs="#7a5428"),
    "Molorchus": _row("longhorn", 6, abdomen="#6a3a20", legs="#6a3a20"),
    "Pidonia": _row("longhorn", 9, "#a8622a", abdomen="#c9a050", mark=[_K, "edge"], legs="#a8622a", feel="#8a4e24"),
    "Pseudogaurotina": _row("longhorn", 11, "#1f4a4a", abdomen="#1f5a66", metal=1, legs=_O, feel=_K),
    "Saperda": _row("longhorn", 12, "#3a3a34", hair="#a8a070", dots=["#b8a85a", "pairs"], legs="#3a3a34"),
    "Stictoleptura": _row("longhorn", 16, mark=["#b5301c", "root"], legs=_K),
    "Xestoleptura": _row("longhorn", 13, abdomen="#b88a3a", mark=[_K, "three"], legs="#6a3a1c"),
    "Chauliognathus": _row("slimbeetle", 11, _G, pronmark=_K, mark=[_K, "spotlong"], head=_K, legs=_K),
    "Ellychnia": _row("slimbeetle", 12, pronedge="#e08a6a", ribs=1, shine="matt"),
    "Lucidota": _row("slimbeetle", 10, pronedge="#e08a4a", ribs=1, shine="matt"),
    "Epicauta": _row("slimbeetle", 11, shine="matt", hair="#4a463e"),
    "Zonitis": _row("slimbeetle", 10, "#e0a42c", legs=_K, feel=_K),
    "Trichodes": _row("slimbeetle", 10, "#1b2440", mark=[_R, "red"], legs="#1b2440", hair="#4a5060"),
    "Orsodacne": _row("slimbeetle", 6, abdomen="#a8843f", legs="#8a6030"),
    "Scelolyperus": _row("slimbeetle", 5, "#1f4a3a", abdomen="#1f5a4a", metal=1, legs=_K),
    "Pentaria": _row("slimbeetle", 3.5, "#a8702c", abdomen="#b88234", mark=[_K, "three"], legs="#a8702c"),
    "Byturus": _row("broadbeetle", 4, "#9a6a34", hair="#c9a86a", legs="#9a6a34"),
    "Antherophagus": _row("broadbeetle", 5, "#a8642a", legs="#a8642a"),
    "Epuraea": _row("broadbeetle", 3, "#a8703a", legs="#a8703a"),
    "Blepharida": _row("leafbeetle", 6, "#8a3a1c", abdomen="#a8522a", mark=["#ecdcae", "flecks"], legs="#8a3a1c"),
    "Bromius": _row("leafbeetle", 5, abdomen="#7a3a1c", hair="#a8884a", legs="#5a2a18"),
    "Chrysochus": _row("leafbeetle", 10, "#1f8f4a", abdomen="#2c9a4a", pron="#8a5a2a", metal=1, legs="#1f5a3a"),
    "Diabrotica": _row("leafbeetle", 6, "#b8cc3a", head=_K, dots=[_K, "pairs"], legs=_K),
    "Microrhopala": _row("leafbeetle", 6, "#a82a1c", abdomen="#1f2a30", mark=["#b5321c", "stripes"], ribs=1, legs=_K, head=_K),
    "Plateumaris": _row("leafbeetle", 8, "#1f3a5a", abdomen="#26486a", metal=1, legs="#3a3a3a"),
    "Dichelonyx": _row("scarab", 9, "#5a3a20", abdomen="#4a7a3a", metal=1, hair="#b8a070", legs="#a8622a"),
    "Trichiotinus": _row("scarab", 10, "#2a2a22", abdomen="#6a4a24", mark=["#e8dcc0", "bars"], hair="#c9a86a", legs=_K),
    "Mordellina": _row("wedgebeetle", 4, "#2a221c", hair="#8a7a5a", tail=_K, legs="#4a3424"),
    "Mordellistena": _row("wedgebeetle", 4, tail=_K),
    "Eusphalerum": _row("rovebeetle", 2.5, "#8a4a20", abdomen="#a8622c", tail="#5a3018", legs="#a8622c"),
    "Lebia": _row("groundbeetle", 6, "#1f5a3f", abdomen="#1f6a4a", metal=1, legs="#26221c"),
    "Pterostichus": _row("groundbeetle", 14, "#15151a", ribs=1, legs=_K),
    "Oiceoptoma": _row("carrionbeetle", 14, "#4a423a", pron="#2a2622", pronedge="#d8785a", ribs=1, legs=_K),
}

# A kind whose photograph is not its genus's: what differs.
SPECIES = {
    "Vespula atropilosa": dict(bands=[_Y, "full"], front=[_Y, 0.16]),
    "Vespula consobrina": dict(face=_C, legs=_K, bands=[_C, "jacket"], collar=_C, scut=None, wing="smoky"),
    "Dolichovespula arenaria": dict(face=_Y, legs=_Y, bands=[_Y, "jacket"], collar=_Y, scut=_Y, wing="amber"),
    "Dolichovespula norvegicoides": dict(face="#e6d48a", legs=_G, bands=["#e6d48a", "rear"], collar="#e6d48a"),
    "Dolichovespula maculata": dict(mm=17, bands=None, tip=[_C, 0.62]),
    "Polistes aurifer": dict(body="#8c3f1a", abdomen="#2a1710", legs="#c9761f", bands=["#e0902a", "rear"], wing="amber"),
    "Ammophila procera": dict(mm=29), "Ammophila aberti": dict(mm=18),
    "Isodontia elegans": dict(bands=["#c9622a", "full"], legs="#a8522a", wing="amber"),
    "Prionyx canadensis": dict(abdomen="#a83a20", wing="smoky"),
    "Sphex lucae": dict(legs=_K, hair="#5a5040", wing="dark"),
    "Euodynerus annulatus": dict(body="#3a1f16", bands=[_Y, "rear", 2], legs="#a8522a"),
    "Euodynerus hidalgo": dict(body=_RUST, abdomen="#8a3a1a", bands=[_Y, "rear"], legs="#b5561e"),
    "Euodynerus pratensis": dict(body=_RUST, abdomen="#8a3a1a", bands=[_Y, "rear"], legs="#b5561e"),
    "Symmorphus albomarginatus": dict(bands=[_C, "thin", 4], collar=_C, face=_C, legs=_K),
    "Philanthus politus": dict(bands=[_Y, "sides", 2], legs="#4a2a1a", wing="brown"),
    "Philanthus sanbornii": dict(mm=14), "Philanthus crabroniformis": dict(mm=14, bands=[_Y, "full"]),
    "Ectemnius dilectus": dict(bands=[_C, "broken"], collar=_C, legs=_K),
    "Cerceris deserta": dict(bands=[_C, "rear"], face=_C, collar=_C, legs="#c9a24a"),
    "Bembix amoena": dict(bands=["#d8e0a0", "wavy"]),
    "Diplolepis bicolor": dict(mm=4.5, abdomen="#9a401c"),
    "Lygus rufidorsus": dict(body="#7a3a24", abdomen="#7a3a24", pron="#8a4a2a"),
    "Corythucha morrilli": dict(abdomen="#f0ecdf", mark=["#d0c6ae", "lace"]),
    "Chaitophorus populifolii": dict(body="#8aa85a", abdomen="#8aa85a", legs="#5a6a3a"),
    "Formica fusca": dict(mm=6, head=_K, thorax=_K, legs="#2e201a", shine="matt"),
    "Melanoplus bivittatus": dict(mm=33, body="#7a7a34", abdomen="#a8a04a", cover="#6a5a34", stripe="#e0cc7a", fleck=None, legs="#8a8a3a", bars="#2a2418", shin="#8a3a3a"),
    "Melanoplus infantilis": dict(mm=17, body="#6a6250", abdomen="#a89a68", cover="#5a5344", shin="#5a7a8a"),
    "Oecanthus nigricornis": dict(legs="#2a2820", feel=_K, head="#3a3a28"),
    "Eristalis tenax": dict(mm=14, body="#4a3a22", front=["#c8742a", 0.36], bands=["#d98b36", "sides", 2], eyes="#4a2a20"),
    "Eristalis dimidiata": dict(body="#26241f", bands=["#dcd8c8", "thin"], hair="#8a8068", scut="#3a3428"),
    "Eristalis obscura": dict(bands=["#d8b45a", "thin"]),
    "Eristalis stipator": dict(body="#5a5f44", bands=["#d8cc94", "thin"], front=["#c9a85a", 0.24], hair="#a8a070"),
    "Eristalis hirta": dict(bands=["#ece4d0", "thin"], front=["#c87a34", 0.26]),
    "Eristalis anthophorina": dict(form="furryhover", bands=None, hair="#d8b04a", hairab="#33291e"),
    "Eristalis flavipes": dict(form="furryhover", mm=14, bands=None, hair="#dcb44a", hairab="#2a211a", legs="#c9923a"),
    "Chalcosyrphus curvaria": dict(abdomen="#8a3a1a", legs="#8a4a24"),
    "Chalcosyrphus vecors": dict(abdomen="#a84a1f", legs="#8a4a24"),
    "Copestylum satur": dict(body="#4a3a2a", abdomen="#8a6234", metal=None, legs="#4a3424", hair="#4a3a28", scut="#8a6a3a"),
    "Copestylum vittatum": dict(mm=8, body="#6a5f34", abdomen="#a87a3a", metal=None, stripes="#3a3420", legs="#8a5a2a", hair="#4a3f28", scut="#c9a44a"),
    "Sericomyia chalcopyga": dict(bands=["#e4dcae", "thin"], tip=["#a8521f", 0.84]),
    "Sericomyia lata": dict(bands=["#ece0b0", "broken"]), "Sericomyia transversa": dict(bands=["#ece0b0", "bars"]),
    "Volucella facialis": dict(hair="#d8a83a", hairab="#2a211a"),
    "Bombylius major": dict(mm=11, body="#5a3a1c", hair="#c8863a", hairab="#c8863a", wingmark="half"),
    "Bombylius pygmaeus": dict(mm=6, body="#2a2018", hair="#a8804a", hairab="#3a2c20"),
    "Exoprosopa doris": dict(body="#3a322a"), "Exoprosopa dorcadion": dict(wing="dark"),
    "Villa fulviana": dict(bands=["#d8a850", "full"], hair="#d09a44"),
    "Villa hypomelas": dict(bands=["#8a7a5a", "thin"]),
    "Physocephala burgessi": dict(body=_RUST, abdomen=_RUST), "Physocephala texana": dict(body=_RUST, abdomen=_RUST),
    "Scathophaga furcata": dict(mm=7, body="#6a5f44", abdomen="#6a5f44", hair="#a8986a", hairab="#a8986a", legs="#8a7448"),
    "Coccinella transversoguttata": dict(body="#c8301a", abdomen="#c8301a", dots=None, mark=[_K, "bars"]),
    "Coccinella trifasciata": dict(mm=4.5, body="#d8762a", abdomen="#d8762a", dots=None, mark=[_K, "three"]),
    "Hippodamia parenthesis": dict(mm=5, dots=[_K, "brackets"]),
    "Batyle suturalis": dict(mark=[_K, "seam"]),
    "Cortodera subpilosa": dict(abdomen=_K, legs=_K),
    "Trachysida aspera": dict(hair=None),
    "Epicauta ferruginea": dict(body="#a8783a", abdomen="#a8783a", legs="#8a5a2a", hair="#c9a05a"),
    "Epicauta sericans": dict(body="#6a675c", abdomen="#6a675c", hair="#a8a490"),
    "Chrysochus cobaltinus": dict(body="#1f3f8a", abdomen="#234a9a", pron="#1f3f8a", legs="#1c2f5a"),
    "Diabrotica virgifera": dict(body="#c9c43a", abdomen="#c9c43a", dots=None, mark=["#26241a", "stripes"]),
    "Plateumaris nitida": dict(body="#7a4a24", abdomen="#8a5a2a"),
    "Mordellistena ornata": dict(mark=["#d8a44a", "bars"]), "Mordellistena cervicalis": dict(pron="#a8522a", head="#8a3a20"),
}

#: What a group is drawn as where its genus has no row: the plainest body of its kind.
GROUPS = {
    "hoverfly": GENUS["Syrphus"], "bee_fly": GENUS["Villa"], "fly": _dark_fly(8), "social_wasp": GENUS["Vespula"],
    "wasp": _row("digger", 12, wing="smoky"), "sawfly": _row("sawfly", 9, wing="smoky"),
    "lady_beetle": GENUS["Coccinella"], "beetle": _row("broadbeetle", 9, "#3a3228", legs="#2a241c"),
    "bug": _row("plantbug", 6, "#6b5f3a", legs="#8a7448"), "ant": _row("ant", 5, "#2a1c16", legs="#3a281e"),
    "grasshopper": GENUS["Melanoplus"], "thrips": GENUS["Frankliniella"], "lacewing": GENUS["Chrysopa"],
    "odonata": GENUS["Sympetrum"],
}

#: Several small animals together, drawn a few times life size and not as a wren-sized
#: aphid: the visible floor (`scene_wildlife.VISIBLE_FLOOR_M`) is for one alone.
CROWDS = frozenset({"aphids", "woollyaphids", "scales"})


def _with(row: dict, more: dict) -> dict:
    look = {**row["look"], **{k: v for k, v in more.items() if k not in ("form", "mm")}}
    return {"form": more.get("form", row["form"]), "mm": more.get("mm", row["mm"]),
            "look": {k: v for k, v in look.items() if v is not None}}


def form_for(scientific_name: str, group: str) -> dict:
    """``{form, mm, look}`` for an ``other_insect`` of ``group``
    (``fauna_body_plan.insect_group``). Its kind's row, its genus's, else its group's."""
    name = " ".join((scientific_name or "").split()[:2])
    row = GENUS.get(name.split(" ")[0]) or GROUPS.get(group) or GROUPS["hoverfly"]
    return _with(row, SPECIES.get(name, {}))


# ── bees ────────────────────────────────────────────────────────────────────
# A bee keeps the fields her record has (V2.36: coat, skin, metallic, scopa, bands), which
# win; the viewer's `inLook` reads her look from them. Here is what stands where nothing is
# on record, and `form` and `mm`, which no record has. (form, mm, coat, skin, bands, metallic)
_BUFF, _GREY, _WHITE = "#c9a878", "#9a9284", "#e8e2d2"
BEES = {
    "Agapostemon": ("sweatbee", 10, "#3fae5a", "#2c6b3a", 3, True), "Augochlorella": ("sweatbee", 6, "#8ab04a", "#2a7a3a", 0, True),
    "Andrena": ("miningbee", 10, "#a88c60", "#2a2520", 3, False), "Anthidiellum": ("carderbee", 6, _Y, "#1f1a16", 4, False),
    "Anthidium": ("carderbee", 11, _Y, "#1f1a16", 5, False), "Dianthidium": ("carderbee", 9, _Y, "#1f1a16", 5, False),
    "Anthophora": ("diggerbee", 13, "#c9a06a", "#3a2c1e", 3, False), "Habropoda": ("diggerbee", 14, "#b0a080", "#2a241e", 3, False),
    "Diadasia": ("diggerbee", 11, _BUFF, "#3a2c1e", 3, False), "Bombus": ("bumble", 15, "#f2c12e", "#26211c", 2, False),
    "Calliopsis": ("sweatbee", 7, _WHITE, "#24201c", 4, False), "Ceratina": ("carpenterbee", 7, "#26324a", "#1c2436", 0, True),
    "Coelioxys": ("sharptail", 11, _WHITE, "#1f1b18", 5, False), "Colletes": ("miningbee", 11, _BUFF, "#2a221c", 5, False),
    "Dufourea": ("sweatbee", 7, _GREY, "#22201c", 0, False), "Epeolus": ("cuckoobee", 9, "#dccfa8", "#221a16", 4, False),
    "Triepeolus": ("cuckoobee", 12, "#dccb8a", "#1f1a16", 5, False), "Eucera": ("longhornbee", 13, "#c2a274", "#2f261e", 3, False),
    "Melissodes": ("longhornbee", 12, "#c2a274", "#2f261e", 3, False), "Halictus": ("sweatbee", 9, _GREY, "#2a2622", 4, False),
    "Lasioglossum": ("sweatbee", 7, "#8a8272", "#26231e", 3, False), "Heriades": ("masonbee", 6, _WHITE, "#1f1b18", 4, False),
    "Holcopasites": ("cuckoobee", 5, _WHITE, "#5a2218", 4, False), "Hoplitis": ("masonbee", 9, "#a89c84", "#1f1b18", 4, False),
    "Hylaeus": ("maskedbee", 6, "#1f1b18", "#1a1715", 0, False), "Macropis": ("miningbee", 8, "#8a7c60", "#1f1b18", 2, False),
    "Megachile": ("leafcutter", 12, "#d8cbb0", "#2a2620", 4, False), "Melecta": ("diggerbee", 13, "#c0b8a8", "#1c1917", 3, False),
    "Xeromelecta": ("diggerbee", 11, "#b8b09c", "#1f1b18", 3, False), "Zacosmia": ("cuckoobee", 8, _WHITE, "#26201c", 4, False),
    "Nomada": ("cuckoobee", 9, "#e0bc44", "#7a2c1a", 4, False), "Nomia": ("miningbee", 12, "#8ab8a0", "#22201c", 4, False),
    "Osmia": ("masonbee", 10, "#4a6a62", "#1f3a44", 0, True), "Panurginus": ("sweatbee", 7, _GREY, "#1c1a18", 0, False),
    "Perdita": ("sweatbee", 5, "#d8c46a", "#33402f", 3, False), "Protandrena": ("miningbee", 9, _GREY, "#1f1b18", 0, False),
    "Pseudopanurgus": ("miningbee", 8, _GREY, "#1c1a18", 0, False), "Sphecodes": ("cuckoobee", 8, "#1c1a18", "#1c1a18", 0, False),
    "Stelis": ("carderbee", 7, "#dcd4b0", "#1c1a18", 3, False),
}
_ANY_BEE = ("bee", 11, "#c9a25a", "#2a231c", 3, False)
#: Bees that lay in another's nest carry no pollen brush, and hardly any coat.
CUCKOOS = frozenset({"Coelioxys", "Epeolus", "Triepeolus", "Holcopasites", "Melecta", "Xeromelecta", "Zacosmia", "Nomada", "Sphecodes", "Stelis"})
_FACES = {"Hylaeus": "#ecdc9a", "Ceratina": "#e8e2cc", "Anthidium": _Y, "Dianthidium": _Y, "Anthidiellum": _Y, "Perdita": "#ecdc9a", "Calliopsis": "#ecdc9a"}
#: The estimate v58 recorded for a cuckoo bee was one look for six genera, a red one in black
#: and white. Each genus has its own here, and that one estimate gives way to it.
ONE_LOOK_FOR_SIX = ("#b5462e", "#241a16")


def bee_look(genus: str) -> dict:
    """What a bee of ``genus`` looks like where nothing is on record."""
    g = (genus or "").strip().capitalize()
    form, mm, coat, skin, bands, metallic = BEES.get(g, _ANY_BEE)
    out = {"form": form, "mm": mm, "fuzz": coat, "dark": skin, "bands": bands, "metallic": metallic}
    if g in CUCKOOS:
        out["cuckoo"] = True
    if g in _FACES:
        out["face"] = _FACES[g]
    return out
