"""
lep_looks.py — which wings a butterfly, a skipper or a moth wears in the 3D preview, how
it holds them, and how wide they are (V5.30, F173).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md. Until V5.30 thirty-one of the
catalogue's 341 had colours of their own, which the record gives them (schema v58), and
the other 310 were coloured by a word in their name or by nothing: an Eight-spotted
Forester was beige, and a white pine butterfly orange. The viewer now paints a wing from
marks (``html/scene3d/06ca-lepwings.js``) on thirteen bodies (``21f-scalewings.js``), and
**this table says which marks, in which colours, on which body**, a genus at a time and a
kind by itself where it differs.

* **What is on record comes first** (:func:`look_for`): its colours, its wings' shape and
  pattern where no kin has a pattern of its own, its eyes, how it sits, how wide it is.
* **Colours read off the app's own photographs**, a likeness and not a record: nothing here
  goes into the catalogue, a card, a list or a score.
* **A typical wingspan in millimetres, from general field-guide knowledge**: an estimate,
  and the caption in the picture says *about*.

``wings`` and ``under`` are names in the viewer's ``LEP_TOP`` and ``LEP_UNDER``;
``tests/test_insect_forms.py`` holds the two lists equal, both ways. The other insects are
in ``src/insect_forms.py``. Qt-free and DB-free.
"""

from __future__ import annotations

_K = "#1c140e"
_W = "#f6f5ee"

# What the viewer reads: `wings`, `under` (the marks above and below), `fore`, `hind`, `edge`
# (the dark of them), `spot` (the third colour: a band, a patch, eyes' ground), `pale` (a
# sphinx's stripe), `lune` (the row of orange under a blue, a silk moth's crescents),
# `fringe`, `tip`; `under_*` the same below; `rest` (how it sits, if not as its body does)
# and `look` (its body's colours, if not its wings').


def _b(mm, wings, fore, hind, edge=_K, under=None, **more):
    """A butterfly: what its wings are above and, in ``under``, below (marks, fore, hind)."""
    out = {"form": "butterfly", "mm": mm, "wings": wings, "fore": fore, "hind": hind, "edge": edge}
    if under:
        out.update(zip(("under", "under_fore", "under_hind"), under))
    return {**out, **more}


def _blue(mm, fore, hind, below="#dfe4e6", **more):
    return {**_b(mm, "blue", fore, hind, "#2a2c34", ("dots", below, below), form="blue",
                 look={"body": "#33353e", "hair": "#8d96a6", "hairab": "#7a8292"}), **more}


def _copper(mm, fore, hind, below=("#e0a468", "#c4a086"), **more):
    return {**_b(mm, "copper", fore, hind, "#3a2420", ("dots", *below), form="blue", spot="#e8862a"), **more}


def _streak(mm, fore, below, marks="dots", **more):
    return {**_b(mm, "hairstreak", fore, fore, "#2c221c", (marks, below, below), form="blue"), **more}


def _frit(mm, fore="#d8812c", hind="#cc7628", below=("#dc9a50", "#9a6038"), marks="silver", **more):
    return {**_b(mm, "fritillary", fore, hind, "#2a1c10", (marks, *below)), **more}


def _skip(mm, fore, hind, edge="#4a2e1c", below=("#c89a4a", "#9a8a50"), marks="skipper", **more):
    return {**_b(mm, "skipper", fore, hind, edge, (marks, *below), form="skipper", wing_shape="narrow"), **more}


def _m(mm, wings, fore, hind, edge, form="moth", **more):
    return {"form": form, "mm": mm, "wings": wings, "fore": fore, "hind": hind, "edge": edge, **more}


def _geo(mm, wings, fore, edge, hind=None, **more):
    """A moth that lies open and flat, all four wings in one pattern."""
    return _m(mm, wings, fore, hind or fore, edge, "geometer", **more)


def _tiny(mm, fore, hind, edge, spot="#efeadb", wings="micro", **more):
    return _m(mm, wings, fore, hind, edge, "micro", **{"wing_shape": "narrow", "spot": spot, **more})


_MONARCH = {"body": "#16120f", "hair": "#2c241d", "hairab": "#1c1714"}
_WHITE = {"body": "#4a4a46", "hair": "#c9cac4", "hairab": "#d4d3c8"}
_FORESTER = {"body": "#14110f", "hair": "#17130f", "hairab": "#15110f", "legs": "#e0822a", "feel": "#15110f"}
_BORER = {"body": "#1b1f2e", "hair": "#1f2434", "hairab": "#1b1f2e", "feel": "#15171f", "legs": "#26241f"}

GENUS = {
    # ── swallowtails, parnassians, whites and sulphurs
    "Papilio": _b(80, "tiger", "#f2d64b", "#f2d64b", _K, ("", "#f4e49a", "#f4e49a"), form="swallowtail", wing_shape="tailed"),
    "Parnassius": _b(61, "parnassian", "#f2f0e6", "#f2f0e6", "#2a2826", ("", "#ece8d4", "#e8e2c8"), spot="#d8402a", look={"body": "#2a2622", "hair": "#a89a78"}),
    "Pieris": _b(45, "white", _W, _W, "#5a5a50", ("greyveined", "#f6f4ea", "#f4f0cc"), look=_WHITE),
    "Neophasia": _b(48, "pinewhite", "#f4f4f0", "#f4f4f0", "#1e1c1c", ("", "#f2f1ea", "#f2f1ea"), look=_WHITE),
    "Pontia": _b(43, "checkwhite", "#f4f4ee", "#f4f4ee", "#5a5850", ("marbled", "#f2f0e6", "#f0ecd8"), under_edge="#a8a070", look=_WHITE),
    "Anthocharis": _b(35, "orangetip", "#f6f5ec", "#f6f5ec", "#2a2622", ("marbled", "#f4f2e6", "#f2efdd"), spot="#f08a2a", under_edge="#7a8a4a", look=_WHITE),
    "Euchloe": _b(37, "marble", "#f6f5ea", "#f6f5ea", "#4a463c", ("marbled", "#f4f2e6", "#f4f1e0"), under_edge="#8a9a4a", look=_WHITE),
    "Colias": _b(46, "sulphur", "#eddc4b", "#e6d24a", "#2e2a1a", ("rosy", "#e8dc70", "#dcd468"), look={"body": "#6a6434", "hair": "#c9bc62", "hairab": "#d8cc78"}),
    # ── blues, coppers, hairstreaks
    "Agriades": _blue(23, "#9aa8b8", "#a8b2bc", "#b4ab98"),
    "Celastrina": _blue(27, "#7fa6e0", "#9fc0ea"),
    "Cupido": _blue(24, "#8fb2e6", "#a8c6ee", "#dcdfe0", wing_shape="tailed"),
    "Euphilotes": _blue(22, "#6f8ccc", "#7f9ad4", "#d8d8d4", lune="#e8782a"),
    "Glaucopsyche": _blue(28, "#7fa6e0", "#9fc0ea", "#b4b2ac"),
    "Icaricia": _blue(31, "#7f9cd4", "#8faadc", "#d8d8d2"),
    "Plebejus": _blue(27, "#6f92dc", "#7f9fe0", "#d6d1c7", lune="#e8862a"),
    "Lycaena": _copper(30, "#dc6a34", "#d05e30", ("#d0ab88", "#b8b0a8")),
    "Tharsalea": _copper(32, "#c8703a", "#a8603e"),
    "Satyrium": _streak(30, "#665447", "#a4978a", lune="#e0702a"),
    "Strymon": _streak(30, "#5a626a", "#b8bcba", "hairline", hind="#5f6870", edge="#24282c", spot="#ec7a2a", lune="#ec7a2a", wing_shape="tailed"),
    "Callophrys": _streak(27, "#7a5638", "#9a683e", "bark"),
    # ── fritillaries, checkerspots, crescents
    "Speyeria": _frit(62), "Boloria": _frit(41, "#d8842e", "#d07c2c", ("#d8924e", "#a8643a"), "bark"),
    "Euptoieta": _frit(58, "#d8924a", "#d8924a", ("#c89060", "#b09070"), "bark"),
    "Euphydryas": _b(45, "checker", "#d8763a", "#d07038", "#1e1410", ("checker", "#d88a50", "#dc9054"), spot="#f0dca8"),
    "Chlosyne": _b(39, "checker", "#e0903a", "#dc8a34", "#2a1a12", ("checker", "#e4a860", "#ecd0a0")),
    "Phyciodes": _b(33, "crescent", "#e08a34", "#dc8430", "#2a1c10", ("", "#e0a050", "#e4c080")),
    # ── brush-footed butterflies
    "Aglais": _b(48, "tortoise", "#3a2a22", "#3a2a22", "#1e1614", ("bark", "#4a3c32", "#3e322a"), spot="#ec9a2e", wing_shape="angular"),
    "Nymphalis": _b(70, "comma", "#c87a34", "#a8602c", "#2a1a12", ("bark", "#6a5440", "#5a4838"), spot="#e8c88a", wing_shape="angular"),
    "Polygonia": _b(50, "comma", "#dc8028", "#c86e26", "#2e1c12", ("bark", "#7a624a", "#6a5644"), spot="#e8b45a", wing_shape="angular"),
    "Vanessa": _b(56, "lady", "#e08a46", "#dc8a4a", "#241812", ("lady", "#d89a78", "#b8a080"), wing_shape="angular"),
    "Limenitis": _b(74, "admiral", "#20242a", "#20242a", "#10141a", ("", "#6a4434", "#6a4434"), spot="#f4f6f6", under_spot="#f0f0ec", wing_shape="broad"),
    "Danaus": _b(95, "monarch", "#e2711d", "#e2711d", _K, ("", "#dc8440", "#e0a86a"), wing_shape="broad", look=_MONARCH),
    # ── satyrs
    "Cercyonis": _b(44, "satyr", "#6a5240", "#6a5240", "#3a2c22", ("grasswing", "#8a7058", "#7a624c"), eyespots=2),
    "Coenonympha": _b(34, "satyr", "#d09a5a", "#c08e52", "#8a7448", ("grasswing", "#d8924e", "#a09880"), eyespots=1, small_eyes=True),
    "Erebia": _b(43, "satyr", "#3e2c24", "#3e2c24", "#1e1612", ("grasswing", "#5a4234", "#5a4a3c"), spot="#c8702e", both_wings=True, small_eyes=True, eyespots=4),
    "Oeneis": _b(47, "satyr", "#a8804e", "#a8804e", "#4a3826", ("bark", "#b08a58", "#8a7458"), spot="#c8965a", both_wings=True, small_eyes=True, eyespots=1),
    # ── skippers
    "Burnsius": _b(28, "checkskip", "#4a4642", "#4a4642", "#242020", ("", "#9a948a", "#b0a894"), spot="#f0eee6", form="skipper"),
    "Pyrgus": _b(26, "checkskip", "#3a3634", "#3a3634", "#242020", ("", "#9a948a", "#b0a894"), spot="#f0eee6", form="skipper"),
    "Carterocephalus": _b(27, "checkskip", "#3a2a1e", "#3a2a1e", "#1e1610", ("skipper", "#c8883c", "#a87038"), spot="#ec9a34", form="skipper", wing_shape="narrow"),
    "Epargyreus": _b(52, "silverspot", "#5a4028", "#4a3520", "#2e2014", ("silverspot", "#5a4630", "#5a4636"), spot="#e8b64a", under_spot="#e8b64a", form="skipper", wing_shape="angular", rest="up"),
    "Erynnis": _b(35, "dusky", "#4a3e38", "#4a3c34", "#2a201c", ("", "#5e5046", "#5e5046"), form="skipper", rest="press"),
    "Pholisora": _b(27, "dusky", "#262020", "#262020", "#120e0e", ("", "#3a3230", "#3a3230"), spot="#f2eee6", form="skipper", rest="flat"),
    "Hesperia": _skip(30, "#d8903a", "#cc8636"),
    "Lon": _skip(31, "#e09a3e", "#d08a36", "#4a2c18", ("#d8a04a", "#8a6040")),
    "Oarisma": _skip(23, "#b8742e", "#a8682a", "#6a4220", ("#d0883c", "#a89a62")),
    "Ochlodes": _skip(28, "#e09636", "#d88a30", "#5a3418", ("#dca04a", "#c89a58")),
    "Polites": _skip(24, "#8a5c30", "#5a3e28", "#3a2618", ("#b07c3c", "#8a6a3c")),

    # ── moths: the owlets, folded in a triangle, a hind pair under it
    "Acronicta": _m(40, "bark", "#98948f", "#b0aaa2", "#3a3634"),
    "Agrotis": _m(44, "bark", "#8a6e50", "#c8bfb0", "#3a2a1e"),
    "Amphipoea": _m(31, "bark", "#b0683a", "#c0a488", "#6a3a22", spot="#ecd8b0"),
    "Anagrapha": _m(38, "hook", "#9a8a80", "#b4a696", "#4a3c36", rest="roof"),
    "Anarta": _m(26, "bark", "#4a4844", "#e6e2d6", "#1e1c1c", spot="#8a8880"),
    "Apamea": _m(37, "bark", "#9a8468", "#b4a690", "#4a3828"),
    "Autographa": _m(38, "hook", "#8a7c76", "#a89886", "#3a302c", rest="roof"),
    "Charadra": _m(44, "bark", "#8f9a86", "#a8a698", "#3a403a", rest="roof"),
    "Coenophila": _m(37, "bark", "#6a5c54", "#a09286", "#2e2622"),
    "Crambodes": _m(30, "streaked", "#a09078", "#c8bda8", "#5a4a3a"),
    "Cucullia": _m(45, "streaked", "#b09a7e", "#a89480", "#6a3226", spot="#e0d2b8", wing_shape="narrow", rest="wrap"),
    "Dargida": _m(33, "streaked", "#c8945a", "#d8ccb8", "#8a5a34", spot="#f4ecd8"),
    "Diachrysia": _m(37, "hook", "#b88a5a", "#b0a088", "#5a4028", rest="roof"),
    "Enargia": _m(36, "lined", "#e0a468", "#ecd0a8", "#a8683a"),
    "Eosphoropteryx": _m(38, "hook", "#b09080", "#b8a594", "#5a3e38", rest="roof"),
    "Eucirroedia": _m(42, "lined", "#d8924a", "#e4bc8c", "#8a5228", wing_shape="angular"),
    "Euplexia": _m(30, "bark", "#3e3028", "#b4a696", "#1a1412", spot="#ece4d0"),
    "Eupsilia": _m(38, "lined", "#a8623a", "#a88a74", "#6a3a24"),
    "Euxoa": _m(37, "bark", "#8f7a62", "#b8ab98", "#3a2c22"),
    "Feltia": _m(37, "streaked", "#6a5648", "#a8988a", "#2a201a", spot="#c8b090"),
    "Feralia": _m(34, "bark", "#8fb886", "#c8c8b4", "#22261e", spot="#dfe8d4"),
    "Graphiphora": _m(42, "bark", "#94826c", "#b0a290", "#4a3c30"),
    "Heliothis": _m(33, "bark", "#b09a6a", "#dcd0ac", "#5a4a2e"),
    "Lacinipolia": _m(26, "bark", "#7a7a5c", "#b0a898", "#33301f", spot="#dcd6bc"),
    "Lithophane": _m(38, "streaked", "#b49c7c", "#b0a290", "#6a543e", rest="wrap"),
    "Melanchra": _m(40, "bark", "#32302f", "#a8a098", "#141212", spot="#d8d4c8"),
    "Nephelodes": _m(42, "bark", "#8a4a36", "#b49c84", "#4a241c"),
    "Nycteola": _m(26, "bark", "#9c9890", "#c4beb2", "#4a4642", rest="roof"),
    "Orthosia": _m(37, "bark", "#9a8068", "#b8a694", "#4f3c2e"),
    "Polia": _m(46, "bark", "#8f8a84", "#a8a098", "#3f3a38"),
    "Ponometia": _m(20, "halfdark", "#f2ecdc", "#b8a890", "#7a7a50", wing_shape="narrow", rest="wrap"),
    "Pseudanarta": _m(28, "bark", "#6e6a66", "#f0a83c", "#26221f"),
    "Pseudohermonassa": _m(37, "bark", "#5a4240", "#b0a294", "#241a1a", spot="#dca89a"),
    "Schinia": _m(26, "bark", "#8a6a4a", "#a8987c", "#3a2a1e", rest="roof"),
    "Sunira": _m(33, "lined", "#e0a050", "#eccb96", "#a8682e"),
    "Syngrapha": _m(40, "hook", "#8f9294", "#b0a690", "#3a3a3c", rest="roof"),
    "Xestia": _m(39, "bark", "#8a7466", "#c0b2a2", "#2e2420"),
    "Xylena": _m(45, "streaked", "#8a6a58", "#8a7868", "#3a2622", spot="#c8b8a8", rest="wrap"),
    "Scoliopteryx": _m(43, "lined", "#a88878", "#a89484", "#ecdcd0", look={"hair": "#b88a72"}, wing_shape="angular", rest="roof"),
    "Rivula": _m(17, "plain", "#dccb9a", "#d8ccac", "#8a7650"),
    # ── owlets that lie flat, and the deltas
    "Caenurgina": _m(37, "lined", "#a88e74", "#c8ab7e", "#5a4434"),
    "Drasteria": _m(33, "carpet", "#9a8c7c", "#dcc088", "#3a302a"),
    "Euclidia": _m(31, "halfdark", "#b08a68", "#d09448", "#3f2a20"),
    "Zale": _geo(42, "waved", "#a06a3e", "#3a241a", wing_shape="angular"),
    "Catocala": _m(65, "underwing", "#9a8e84", "#e06a84", "#3a322e", spot="#f07a94"),
    "Hypena": _m(32, "lined", "#7a6656", "#8a7a6a", "#33281f"),
    "Palthis": _m(28, "lined", "#a88a6a", "#b89c7c", "#4f3a28"),
    "Phalaenophana": _m(24, "lined", "#7a6450", "#8a745e", "#33271e"),
    "Renia": _m(30, "lined", "#8a7054", "#a08868", "#3f2f22"),
    "Zanclognatha": _m(28, "lined", "#a08a6a", "#b09c7c", "#4f3f2c"),
    # ── prominents, tussocks, tents
    "Datana": _m(46, "lined", "#d0a05a", "#ecdcb4", "#7a4a26", rest="wrap", look={"hair": "#8a4a22", "hairab": "#d8b070"}),
    "Schizura": _m(34, "bark", "#8a7466", "#c0b4a4", "#3f322a", rest="wrap"),
    "Orgyia": _m(31, "bark", "#7a6a5a", "#6f5f50", "#352a22", spot="#eee8dc", look={"feel": "#5a4a3a"}),
    "Malacosoma": _m(33, "lined", "#b8865a", "#b08256", "#7a4a2c", rest="roof"),
    # ── tiger moths
    "Spilosoma": _m(42, "dotted", "#f8f7f2", "#f8f7f2", "#2a2422", rest="roof", look={"body": "#e8e4da", "hair": "#f8f7f2", "hairab": "#f2eee2"}),
    "Hyphantria": _m(32, "plain", "#fbfaf6", "#fbfaf6", "#d8d4c8", rest="roof", look={"hair": "#fbfaf6", "hairab": "#f6f4ec", "body": "#ece8de"}),
    "Cycnia": _m(36, "plain", "#f4f2ea", "#f6f4ec", "#c8c2ae", rest="roof", look={"hair": "#f2eee0", "hairab": "#e8c06a", "body": "#dcd4c0"}),
    "Estigmene": _m(55, "dotted", "#f6f3e8", "#eda83e", "#221c1a", rest="roof", look={"body": "#e8c070", "hair": "#f6f3ea", "abdomen": "#e09a34", "hairab": "#eaa642"}),
    "Pyrrharctia": _m(55, "dotted", "#dca04a", "#e0aa6a", "#4a3420", rest="roof"),
    "Lophocampa": _m(39, "tussock", "#e8c870", "#ecdca8", "#8a5a2e", rest="roof"),
    "Halysidota": _m(43, "tussock", "#e0c184", "#ecdcb4", "#a07a48", rest="roof"),
    "Clemensia": _m(21, "bark", "#e6e2d8", "#dcd6ca", "#6a6660"),
    "Cisseps": _m(33, "plain", "#5f5850", "#4a4440", "#2a2422", wing_shape="narrow", rest="wrap", look={"body": "#22242c", "hair": "#e0782a", "hairhead": "#2a2624", "hairab": "#23262f"}),
    "Ctenucha": _m(45, "plain", "#4a4038", "#262224", "#1a1614", wing_shape="narrow", look={"body": "#1f3f8a", "hair": "#2448a0", "hairhead": "#e8862a", "hairab": "#1f3f8a", "metal": 1}),
    "Lycomorpha": _m(28, "halves", "#e8542a", "#e8642a", "#1c1c24", wing_shape="narrow", rest="side", look={"body": "#17171d", "hair": "#1a1a20", "hairab": "#17171d"}),
    "Alypia": _m(34, "forester", "#1a1618", "#1a1618", "#0c0a0c", spot="#f4ecc4", look=_FORESTER),
    "Androloma": _m(33, "forester", "#1a1618", "#1a1618", "#0c0a0c", spot="#f4ecc4", many=True, look=_FORESTER),
    "Gnophaela": _m(50, "forester", "#201c20", "#201c20", "#0e0c0e", spot="#f2f0dc", many=True, rest="flat", look={"body": "#1d2c55", "hair": "#16161c", "hairhead": "#e08a2a", "hairab": "#1f3468", "metal": 1}),
    # ── silk moths and hawk moths
    "Antheraea": _m(125, "silk", "#b98a5a", "#b98a5a", "#4a2c20", "silkmoth", spot="#e8c8b8", eyespots=4, wing_shape="broad"),
    "Hyalophora": _m(130, "silk", "#5a4440", "#5a4440", "#2a1c1a", "silkmoth", spot="#d8503a", lune="#f0d8c8", wing_shape="broad", look={"body": "#a8402a", "hair": "#b0442c", "abdomen": "#b04a30", "hairab": "#c05a3c", "bands": ["#f4ece0", "rear"]}),
    "Hemileuca": _m(65, "buck", "#f2e8c0", "#f2e8c0", "#1e1a18", "silkmoth", look={"body": "#2a2420", "hair": "#e8dcb4", "hairab": "#3a3029", "tip": ["#c8502a", 0.82]}),
    "Hyles": _m(72, "sphinx", "#6a5a40", "#2a2220", "#2a1c12", "hawkmoth", spot="#e890a0", pale="#ecdcb8", wing_shape="narrow", look={"abdomen": "#7a6a4e", "hairab": "#8a7a5a", "bands": ["#f0e6d0", "sides"], "stripes": "#ecdcb8"}),
    "Ceratomia": _m(92, "sphinx", "#a89c8c", "#9a8c7c", "#3a322c", "hawkmoth", spot="#8a7c6e", wing_shape="narrow", look={"abdomen": "#a09484", "hairab": "#a89c8c"}),
    "Pachysphinx": _m(115, "twinspot", "#8f8874", "#a06a5a", "#4f4a3a", "hawkmoth", spot="#a84a4a", wing_shape="angular", look={"abdomen": "#8f8874", "hairab": "#9a937e"}),
    "Paonias": _m(62, "twinspot", "#a8744a", "#d8b04a", "#4a2e20", "hawkmoth", spot="#e8b84a", wing_shape="angular", look={"abdomen": "#a8744a", "hairab": "#b0805a"}),
    "Smerinthus": _m(65, "twinspot", "#8a7458", "#a07a60", "#3a2c20", "hawkmoth", spot="#d8707a", wing_shape="angular", look={"abdomen": "#8a7458", "hairab": "#94805f"}),
    "Hemaris": _m(44, "clear", "#7a3a2a", "#7a3a2a", "#6a2a20", "clearhawk", spot="#8a8a3a", wing_shape="narrow", look={"body": "#5a2a1e", "thorax": "#6a6a2e", "hair": "#a8a24a", "hairhead": "#a8a24a", "abdomen": "#6a2a1e", "hairab": "#7a3422", "legs": "#e0d4b4"}),
    # ── clear-winged borers, a wasp's likeness
    "Albuna": _m(24, "clear", "#3a3440", "#3a3440", "#26222c", "clearwing", spot="#3a3034", wing_shape="narrow", look={**_BORER, "bands": ["#e0a03a", "thin", 3]}),
    "Paranthrene": _m(34, "clear", "#8a5a30", "#8a6a4a", "#7a4a28", "clearwing", spot="#8a5228", wing_shape="narrow", look={**_BORER, "bands": ["#e0b04a", "rear"], "legs": "#c9862e"}),
    "Pennisetia": _m(28, "clear", "#8a5a34", "#8a5a34", "#6a3a22", "clearwing", spot="#7a4a2a", wing_shape="narrow", look={**_BORER, "bands": ["#e8b43a", "rear"], "legs": "#d8982e"}),
    "Podosesia": _m(28, "clear", "#4a342a", "#7a5a44", "#33241e", "clearwing", spot="#3a2822", wing_shape="narrow", look={**_BORER, "body": "#2a211c", "hair": "#3a2a22", "hairab": "#2e231d", "bands": ["#c8642a", "thin", 2], "legs": "#d88a2e"}),
    "Synanthedon": _m(22, "clear", "#1f2030", "#1f2030", "#181a26", "clearwing", spot="#1c1e2a", wing_shape="narrow", look=_BORER),

    # ── geometers, all four wings laid open
    "Cingilia": _geo(36, "dotted", "#f2efe6", "#3a3430"),
    "Cladara": _geo(28, "carpet", "#a8b494", "#3a4034", hind="#dcd8cc"),
    "Dysstroma": _geo(30, "carpet", "#a8a48a", "#4f4636", hind="#dcd6c6"),
    "Ectropis": _geo(34, "waved", "#ccc4b4", "#6a5f52"),
    "Epirrhoe": _geo(25, "carpet", "#ece8dc", "#3a3432", hind="#dcd8cc"),
    "Euchlaena": _geo(38, "lined", "#c0a478", "#6a4c34", wing_shape="angular"),
    "Euphyia": _geo(25, "carpet", "#c8c0b0", "#3f3833", hind="#dcd6ca"),
    "Eusarca": _geo(37, "lined", "#c8ab80", "#6a4f36", wing_shape="angular"),
    "Hydria": _geo(32, "waved", "#c8b89a", "#4a3c30"),
    "Lobophora": _geo(23, "waved", "#c8c0b0", "#6f665a"),
    "Lomographa": _geo(22, "plain", "#f8f8f4", "#c4bca8"),
    "Macaria": _geo(22, "lined", "#a8744a", "#5a3a26"),
    "Mesoleuca": _geo(25, "halfdark", "#f0e8d4", "#4a3022", hind="#f0ead8"),
    "Prochoerodes": _geo(42, "lined", "#b89468", "#6a4a30", wing_shape="angular"),
    "Rheumaptera": _geo(32, "carpet", "#f0eee6", "#1e1c1c"),
    "Scopula": _geo(25, "lined", "#ece8da", "#a89c84"),
    "Synchlora": _geo(18, "lined", "#6aa868", "#e4f0dc", hind="#7ab478", look={"hair": "#7ab06e", "hairab": "#c8d8a8"}),
    "Tetracis": _geo(45, "lined", "#f4f0e0", "#b8a070", wing_shape="angular"),
    "Trichodezia": _geo(23, "whiteband", "#1e1a1c", "#0c0a0c", spot="#f4f2ea"),
    # ── the snout moths that sit open, and those that roll up along a stem
    "Anania": _m(21, "forester", "#1c181a", "#1c181a", "#0c0a0c", "geometer", spot="#f6f4ec", look={"body": "#1a1716", "hair": "#2a2422", "bands": ["#ece8dc", "thin"]}),
    "Elophila": _geo(20, "carpet", "#f0e8d8", "#b8742e"),
    "Evergestis": _m(25, "lined", "#ecd894", "#f0e8cc", "#8a6a34", "geometer", rest="delta"),
    "Fumibotys": _m(26, "lined", "#d89a4e", "#dcb888", "#8a5426", "geometer", rest="delta"),
    "Gesneria": _m(30, "bark", "#5a5856", "#b4aea4", "#26221f", "geometer", rest="delta"),
    "Herpetogramma": _m(26, "lined", "#d8c8a0", "#dccfae", "#8a7654", "geometer", rest="delta"),
    "Nomophila": _m(28, "streaked", "#9a8468", "#b8aa94", "#4f3e2e", "micro", wing_shape="narrow"),
    "Pyrausta": _m(18, "lined", "#b8562a", "#5a3a30", "#ecc060", "geometer", rest="delta"),
    "Saucrobotys": _m(32, "lined", "#dcae62", "#ecd8ac", "#a0703a", "geometer", rest="delta"),
    "Udea": _m(18, "lined", "#d8a056", "#ecdcb4", "#8a5a2e", "geometer", rest="delta"),
    "Agriphila": _tiny(20, "#d8c8a0", "#d8d0bc", "#9a845a", "#f0e8d0", "grass"),
    "Chrysoteuchia": _tiny(20, "#d8c090", "#b4ab9a", "#a07a3e", "#f0e4c0", "grass"),
    "Crambus": _tiny(24, "#f4f0e4", "#e8e4da", "#c8862e", "#ffffff", "grass"),
    "Homoeosoma": _tiny(21, "#a8a49c", "#d0cabc", "#5a5650", "#dcd8cc"),
    # ── leafrollers and the smallest
    "Acleris": _m(18, "bark", "#a8703e", "#c8bcac", "#5a3422", "micro"),
    "Archips": _m(22, "lined", "#d8a054", "#dcc080", "#8a5426", "micro"),
    "Choristoneura": _m(24, "bark", "#a87848", "#b0a08a", "#5a3a24", "micro"),
    "Epiblema": _tiny(18, "#3a2c26", "#6a5a50", "#1f1714", "#f2eee2"),
    "Semioscopis": _tiny(24, "#b4a894", "#c8c0b0", "#5f5344", wings="streaked"),
    "Choreutis": _m(16, "waved", "#8a7a5a", "#6a5a46", "#3f3424", "micro", rest="flat"),
    "Adela": _m(11, "micro", "#26201f", "#33302f", "#141110", "longhornmoth", spot="#f2eee4", wing_shape="narrow", look={"body": "#1a1615", "hair": "#2a2321", "hairhead": "#e0a034", "feel": "#ece8de", "feelend": "#ece8de"}),
    "Paraclemensia": _tiny(12, "#26344f", "#3a3f4c", "#171f30", "#26344f", look={"body": "#1f2634", "hair": "#26344f", "hairhead": "#e8862a"}),
    "Chionodes": _tiny(18, "#242024", "#5a5654", "#121012", "#f0eee8"),
    "Gnorimoschema": _tiny(20, "#8a8072", "#a8a092", "#4a4238", "#dcd4c2"),
    "Mompha": _tiny(10, "#2a2220", "#5a4a44", "#15100f", "#e0822e"),
    "Zelleria": _tiny(11, "#d8a860", "#b0a89a", "#a0743a", "#f6f0dc"),
    "Diploschizia": _tiny(8, "#4a3826", "#6a5c4c", "#2a1f16", "#f4f0e2"),
    "Leucoptera": _tiny(7, "#f8f8f6", "#eeeeea", "#d8c890", "#e8b040"),
    "Paraleucoptera": _tiny(7, "#f8f8f6", "#eeeeea", "#d8c890", "#e8b040"),
    "Phyllocnistis": _tiny(6, "#f4f2ea", "#ecebe4", "#c8b070", "#e0c070"),
    "Phyllonorycter": _tiny(8, "#c8923a", "#a89a80", "#5a3c1c", "#faf6ea"),
    "Marmara": _tiny(7, "#2a2624", "#4a4642", "#141212", "#f6f4ee"),
    "Ectoedemia": _tiny(6, "#5a4e42", "#8a8074", "#2a241e", "#d8d0be"),
    "Stigmella": _tiny(5, "#6a5f4e", "#8a8274", "#3a3228", "#ccc4ae"),
    # ── plume moths, a T on a stem
    "Amblyptilia": _m(20, "plain", "#8a6a4a", "#7a5f46", "#4a3422", "plume", wing_shape="narrow"),
    "Dejongia": _m(15, "plain", "#a87a4a", "#7a5a3e", "#5a3c22", "plume", wing_shape="narrow"),
    "Emmelina": _m(24, "plain", "#b09a7a", "#a08c70", "#6a563c", "plume", wing_shape="narrow"),
    "Geina": _m(14, "plain", "#a8602e", "#7a4626", "#5a3018", "plume", wing_shape="narrow"),
    "Gillmeria": _m(24, "plain", "#e0cc94", "#c8b484", "#a88c50", "plume", wing_shape="narrow"),
}

# A kind whose photograph is not its genus's: what differs (None takes something away).
SPECIES = {
    "Papilio eurymedon": dict(mm=82, fore="#f4ecc8", hind="#f4ecc8", under_fore="#f4eed4", under_hind="#f4eed4"),
    "Papilio machaon": dict(mm=76, wings="swallowtail", fore="#f0d75a", hind="#f0d75a"),
    "Papilio zelicaon": dict(mm=75, wings="swallowtail", fore="#f0d75a", hind="#f0d75a"),
    "Papilio polyxenes": dict(wings="blackswallowtail", fore="#1e1a1c", hind="#1e1a1c", edge="#0c0a0c", spot="#f0d860", under_fore="#26211f", under_hind="#26211f", under_spot="#e8943a"),
    "Papilio rutulus": dict(mm=85), "Papilio canadensis": dict(mm=78),
    "Pieris angelika": dict(mm=42), "Pontia occidentalis": dict(under_edge="#8a9468"),
    "Euchloe creusa": dict(mm=35, under_edge="#7a8a44"),
    "Colias eurytheme": dict(mm=50, fore="#f09a30", hind="#ee9a34", edge="#2e2018", under_fore="#f0c050", under_hind="#e4cc50"),
    "Colias christina": dict(mm=48, fore="#f0b040", hind="#eec050", under_fore="#ecc860", under_hind="#dcc858"),
    "Colias hecla": dict(mm=42, fore="#ec8a2a", hind="#e88a30", edge="#2e2018", under_fore="#d8c060", under_hind="#a8b060"),
    "Colias nastes": dict(mm=40, fore="#dcdcae", hind="#d4d6a8", edge="#6a6a58", under_fore="#c8cc98", under_hind="#b0b884"),
    "Colias palaeno": dict(mm=42, fore="#eeeab0", hind="#ece8b0", under_fore="#dce0a4", under_hind="#b8c088"),
    "Glaucopsyche piasus": dict(mm=30, under_fore="#a8a49c", under_hind="#a8a49c"),
    "Icaricia saepiolus": dict(mm=28, fore="#8ab0d4", hind="#94b8d8"), "Plebejus saepiolus": dict(mm=28, fore="#8ab0d4", hind="#94b8d8", lune=None),
    "Plebejus anna": dict(under_fore="#e6e4dc", under_hind="#e6e4dc", lune="#ecb070"),
    "Lycaena heteronea": dict(wings="blue", fore="#7fa0dc", hind="#86a6e0", edge="#2a2c34", spot=None, under_fore="#eeece4", under_hind="#f0eee8", under="dots"),
    "Tharsalea heteronea": dict(wings="blue", fore="#7fa0dc", hind="#86a6e0", edge="#2a2c34", spot=None, under_fore="#eeece4", under_hind="#f0eee8", under="dots"),
    "Tharsalea dione": dict(mm=40, fore="#8a7a6a", hind="#8a7a6a", edge="#4a4038", under_fore="#dcd6c8", under_hind="#dcd8ca", lune="#e8822a"),
    "Tharsalea dorcas": dict(mm=26, fore="#8a5a48", hind="#7a4e40"), "Tharsalea editha": dict(mm=30, fore="#8a8078", hind="#857b74", under_fore="#b4aca0", under_hind="#a89f92"),
    "Tharsalea hyllus": dict(mm=36, fore="#d8803a", hind="#7a6a60", under_fore="#e8a060", under_hind="#d8dadc", lune="#e8782a"),
    "Tharsalea mariposa": dict(mm=30, fore="#a8502e", hind="#8a4228", under_hind="#9a948e"), "Tharsalea nivalis": dict(mm=30, fore="#c88a5a", hind="#b87a54", under_fore="#ecd8a8", under_hind="#dcbcb0"),
    "Tharsalea rubidus": dict(fore="#e8702a", hind="#e87a34", under_fore="#ecd0a4", under_hind="#ece4cc", spot=None),
    "Satyrium behrii": dict(fore="#a86a3a", hind="#a86a3a", lune=None), "Satyrium saepium": dict(fore="#8a4a2a", hind="#8a4a2a", under_fore="#7a5a44", under_hind="#7a5a44", lune=None),
    "Satyrium calanus": dict(fore="#4e4038", hind="#4e4038", under_fore="#786a60", under_hind="#786a60"), "Satyrium edwardsii": dict(fore="#5a4a40", hind="#5a4a40", under_fore="#8a7a6c", under_hind="#8a7a6c"),
    "Satyrium liparops": dict(fore="#4e4038", hind="#4e4038", under_fore="#7a6658", under_hind="#7a6658"), "Satyrium titus": dict(fore="#6a5444", hind="#6a5444", under_fore="#b09a84", under_hind="#b09a84", lune="#e0602a", spot="#d86a3a"),
    "Satyrium acadica": dict(mm=32, under_fore="#b8b4ae", under_hind="#b8b4ae"), "Satyrium sylvinus": dict(under_fore="#c0b8aa", under_hind="#c0b8aa"),
    "Callophrys affinis": dict(under="green", under_fore="#8aa85a", under_hind="#7aa04a"), "Callophrys dumetorum": dict(under="green", under_fore="#8aa85a", under_hind="#7aa04a"),
    "Callophrys sheridanii": dict(mm=24, fore="#6a6660", hind="#6a6660", under="green", under_fore="#7a9a66", under_hind="#6a945a", under_spot="#f2f4ec"),
    "Callophrys augustinus": dict(mm=25, fore="#6a4a34", hind="#6a4a34", under_fore="#8a5a3a", under_hind="#5e3e2c"), "Callophrys polios": dict(mm=24, fore="#5a463a", hind="#5a463a", under_fore="#6a5648", under_hind="#8a8078"),
    "Callophrys spinetorum": dict(mm=30, fore="#4a4c5e", hind="#4f5266", under="hairline", under_fore="#8a5a44", under_hind="#8a5a44", lune="#a84a2a"),
    "Speyeria adiaste": dict(mm=60, fore="#dc9a58", hind="#d89450", under_fore="#dca868", under_hind="#c8a070"), "Speyeria cybele": dict(mm=75, under_hind="#8a5230"), "Speyeria edwardsii": dict(mm=70, under_hind="#7a7a4a"),
    "Speyeria idalia": dict(mm=85, wings="regal", fore="#dc6a26", hind="#1e1a2c", edge="#1c1418", spot="#f2ead8", under_fore="#dc7a3a", under_hind="#4a4430"), "Speyeria mormonia": dict(mm=46, fore="#dc9040", hind="#d88a3c", under_hind="#b88a58"),
    "Speyeria hydaspe": dict(mm=56, fore="#c87434", hind="#bc6a30", under_hind="#7a4238", under_spot="#ecdcc0"), "Speyeria aphrodite": dict(mm=65), "Speyeria atlantis": dict(mm=58, under_hind="#6a4430"), "Speyeria hesperis": dict(mm=58, under_hind="#8a5a3a"),
    "Euphydryas chalcedona": dict(mm=48, fore="#2a201c", hind="#2a201c", edge="#120e0e", spot="#f0e0b4", under_fore="#c8602e", under_hind="#d07038"), "Euphydryas colon": dict(mm=48, fore="#2a201c", hind="#2a201c", edge="#120e0e", spot="#f0e0b4", under_fore="#c8602e", under_hind="#d07038"),
    "Euphydryas gillettii": dict(fore="#c8502a", hind="#c8502a", edge="#140e0e", spot="#f0e6c8", under_fore="#d0603a", under_hind="#d8703e"),
    "Chlosyne harrisii": dict(mm=42, edge="#1e1410"), "Chlosyne gorgone": dict(mm=34, under_hind="#a88a68"),
    "Nymphalis antiopa": dict(mm=75, wings="cloak", fore="#4a2420", hind="#4a2420", edge="#1a1012", spot="#ecd898", under_fore="#3a302a", under_hind="#3a302a"),
    "Polygonia interrogationis": dict(mm=65, under_fore="#a07c5a", under_hind="#8a6c50"), "Polygonia satyrus": dict(mm=52, under_fore="#9a7850", under_hind="#8a6a46"),
    "Vanessa atalanta": dict(mm=54, wings="redadmiral", fore="#2a1c18", hind="#2a1c18", edge="#14100e", spot="#e0521e", under_fore="#4a3c34", under_hind="#5a4a3c"), "Vanessa virginiensis": dict(mm=52),
    "Limenitis archippus": dict(mm=72, wings="monarch", fore="#e07a24", hind="#e07a24", edge=_K, spot=None, under_fore="#dc8c40", under_hind="#e0a058", under_spot=None), "Limenitis lorquini": dict(mm=65, tip="#dc7a30", under_fore="#a86a4a", under_hind="#a07a64"),
    "Danaus gilippus": dict(mm=78, fore="#8a3c1c", hind="#8a3c1c", under_fore="#8a4426", under_hind="#7a4a30"),
    "Cercyonis pegala": dict(mm=58, spot="#eab04a", under_spot="#eab04a"),
    "Erebia discoidalis": dict(spot="#5a3426", eyespots=0), "Erebia vidleri": dict(spot="#d8803a"),
    "Oeneis melissa": dict(fore="#6a5c4c", hind="#6a5c4c", spot=None, eyespots=0, under_fore="#8a7c68", under_hind="#5a5044"),
    "Erynnis juvenalis": dict(mm=42), "Erynnis propertius": dict(mm=40), "Erynnis icelus": dict(mm=30), "Erynnis afranius": dict(mm=30),
    "Hesperia uncas": dict(mm=32, under_hind="#a89a62", under_spot="#f6f4ea"), "Polites peckius": dict(under_hind="#6a4a2c", under_spot="#ecc050"),

    "Acronicta fragilis": dict(mm=30, fore="#dcdad2", edge="#26241f"), "Acronicta vulpina": dict(mm=42, fore="#eeece4", hind="#f4f2ea", edge="#33302d"), "Acronicta oblinita": dict(wings="streaked", fore="#c0b8aa", edge="#7a7064", hind="#f2eee6"),
    "Agrotis venerabilis": dict(mm=36, fore="#c0a480", hind="#dcd4c4"), "Anania tertialis": dict(wings="lined", fore="#c8983e", hind="#dcb870", edge="#7a4a22", spot=None, look=None),
    "Apamea unanimis": dict(fore="#a89a82"), "Euxoa catenula": dict(mm=33, fore="#dccaa4", hind="#ece6d6", edge="#8a6a44"), "Euxoa detersa": dict(mm=34, fore="#a8a298", edge="#4a4640"), "Euxoa auxiliaris": dict(mm=42),
    "Lithophane fagina": dict(mm=40, fore="#9a9894", edge="#4a4846"), "Euclidia cuspidea": dict(wings="bark", fore="#8a705c", hind="#c09462"),
    "Schinia florida": dict(mm=31, wings="halves", fore="#d8589c", hind="#f4eed4", edge="#ecdfae", look={"hair": "#dcc88a", "hairab": "#f2eacc"}), "Schinia gaurae": dict(wings="halves", fore="#f6f2e8", hind="#f6f4ee", edge="#e4a0a8", spot="#b03a5c", look={"hair": "#f6f2e8", "hairab": "#f4f0e6"}),
    "Schinia persimilis": dict(mm=23, fore="#5a3434", hind="#8a7468", edge="#241616"), "Schinia walsinghami": dict(mm=22, fore="#dccfb4", hind="#e8dfcc", edge="#8a7656"),
    "Hemaris diffinis": dict(mm=40, fore="#3a3026", edge="#26211c", spot="#a8923a", look={"body": "#1f1b18", "thorax": "#8a7a34", "hair": "#dcbc52", "hairhead": "#dcbc52", "abdomen": "#1c1917", "hairab": "#24201c", "tip": ["#dcbc52", 0.7], "legs": "#1f1b18"}),
    "Hemaris thetis": dict(mm=40, fore="#3a3026", edge="#26211c", spot="#a8923a", look={"body": "#1f1b18", "thorax": "#8a7a34", "hair": "#dcbc52", "hairhead": "#dcbc52", "abdomen": "#1c1917", "hairab": "#24201c", "tip": ["#dcbc52", 0.66], "legs": "#1f1b18"}),
    "Hyles gallii": dict(mm=68, fore="#5a5636", edge="#3a3826"),
    "Synanthedon albicornis": dict(look={**_BORER, "feelend": "#f2f0e6"}), "Synanthedon bibionipennis": dict(mm=20, look={**_BORER, "bands": ["#ecc43a", "rear"], "legs": "#dcae34"}),
    "Synanthedon exitiosa": dict(mm=28, look={**_BORER, "tip": ["#1b1f2e", 0.9]}), "Synanthedon polygoni": dict(mm=18, look={**_BORER, "bands": ["#c83a24", "thin", 3]}),
    "Lomographa semiclarata": dict(fore="#eceae2", edge="#8a7a66"), "Herpetogramma thestealis": dict(mm=32),
    "Mompha unifasciella": dict(spot="#f2eee2"), "Crambus unistriatellus": dict(fore="#dcc48a", edge="#a07a3a", spot="#fbf9f0"),
}

#: What a kind is drawn as where its genus has no row.
GROUPS = {
    "butterfly": _b(45, "crescent", "#c88a3a", "#a8702c", "#2a1c10"),
    "skipper": GENUS["Hesperia"], "moth": _m(36, "bark", "#9a8668", "#b4a48c", "#4a3a2a"),
}

#: The recorded border of a wing is one of two things: the dark of its marks (a monarch's),
#: or the light band the kind is known by (a mourning cloak's). Patterns with such a band
#: take a light one for it, any other for its fringe.
_BANDED = frozenset({"tortoise", "cloak", "comma", "admiral", "redadmiral", "satyr", "blue", "copper"})
#: How a recorded posture is drawn. ``swept`` is a body's own way of folding them, and a silk
#: moth does not fold at all, though the estimate on record has two of them as a tent.
_POSTURE = {"wings_up": "up", "wings_flat": "flat", "tent": "roof"}


def _light(c: str) -> float:
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def look_for(scientific_name: str, kind: str, morph: dict = None) -> dict:
    """What the viewer needs to draw one: ``form``, ``mm``, its wings' marks and colours,
    how it sits, its body's colours. ``kind`` is the recorded butterfly, moth or skipper;
    ``morph`` its own record (``lep_morphology``), which wins."""
    name = " ".join((scientific_name or "").split()[:2])
    known = GENUS.get(name.split(" ")[0])
    out = {**(known or GROUPS.get(kind) or GROUPS["butterfly"]), **SPECIES.get(name, {})}
    out = {k: v for k, v in out.items() if v is not None}
    m = morph or {}
    said = {"fore": m.get("forewing_colour"), "hind": m.get("hindwing_colour")}
    out.update({k: v for k, v in said.items() if v})
    rim = m.get("margin_colour")
    if out["wings"] == "tortoise" and said["fore"]:
        out.update(spot=out["fore"], fore=out["hind"])   # what is on record is its band
        rim = None
    if rim:
        light = _light(rim) > _light(out["fore"])
        out["edge" if not light else "spot" if out["wings"] in _BANDED else "fringe"] = rim
    for key in ("wing_shape", "wing_pattern"):
        if m.get(key):
            out[key] = m[key]
    if not known and m.get("wing_pattern"):
        out.pop("wings", None)                   # nobody has looked: painted as recorded
    if m.get("eyespot_count") is not None and not out.get("lune"):
        out["eyespots"] = max(int(m["eyespot_count"]), int(out.get("eyespots") or 0))
    sits = _POSTURE.get(m.get("resting_posture") or "")
    if sits and out["form"] != "silkmoth":
        out["rest"] = sits
    return out
