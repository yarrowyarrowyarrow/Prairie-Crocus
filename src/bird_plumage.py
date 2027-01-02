"""
bird_plumage.py — the colours and marks of each bird of the 3D yard (F118, V5.38).

Design principle P5 and P9 — see docs/DESIGN_PHILOSOPHY.md. The other half of
:mod:`src.bird_forms`. A bird is told by where its colours lie: a chickadee by its cap
and bib, a waxwing by its mask and the yellow end of its tail, a flicker by its spots.

**Where a mark lies.** On the head it is an outline as one sees the head from the side,
in heads from its middle: x forward (the bill begins at about 1), y up (the crown is at
1). On the body it is how far one is from the neck (0) to the tail (1), and how high
between belly (0) and back (1). :data:`HEAD` and :data:`BODY` name the places most birds
share; a species gives its own outline where it differs. The marks lie over each other in
order, and the viewer gives each feather the colour of the place it grows from.

**On each feather** of a place there may be a streak down it, a spot, bars across it, a
pale edge or tip. **Wing and tail** are said quill by quill (:func:`quills`).

The plumage is that of the app's own photograph of the species where that shows it, so
several are females; where the photograph is of a young bird, of another race, or of no
bird at all, it is the ordinary adult's, from knowledge. Which is which stands in
``docs/plans/V5.38-birds-with-feathers.md``. A colour is mixed for the light it is seen
in, and compared with the photograph there. Qt-free and DB-free.
"""

from __future__ import annotations

# ── Where things are ──────────────────────────────────────────────────────────

HEAD: dict = {
    "all": [[2.2, 2], [2.2, -1.5], [.9, -1.8], [.1, -1.7], [-.7, -1.45], [-1.6, -1.15], [-2.6, -.8], [-2.9, 2]],
    "cap": [[1.5, -.1], [.8, -.1], [.38, -.13], [0, -.12], [-.45, -.2], [-.95, -.48], [-1.55, -1.02], [-2.3, -1], [-2.5, .8], [-1, 1.8], [1.5, 1.8]],
    "crown": [[1.3, .22], [.75, .34], [.3, .42], [-.3, .38], [-.9, .14], [-1.5, -.1], [-2.2, .3], [-1.2, 1.7], [1.3, 1.7]],
    "forecrown": [[1.4, .16], [.85, .26], [.42, .38], [.12, .66], [.05, 1.7], [1.4, 1.7]],
    "forehead": [[1.5, .06], [.95, .1], [.68, .32], [.55, 1.3], [1.5, 1.3]],
    "nape": [[-.75, .6], [-.7, -.5], [-1.3, -1], [-2.4, -1], [-2.6, .8], [-1, 1.2]],
    "brow": [[1.05, .13], [.6, .28], [.2, .32], [-.4, .22], [-1, -.02], [-1.35, -.2], [-1.2, .1], [-.5, .52], [.2, .6], [.7, .52], [1.05, .36]],
    "eyeline": [[1.4, -.08], [1.1, -.06], [.6, 0], [.34, .02], [-.2, -.02], [-.8, -.2], [-1.25, -.42], [-1.1, -.12], [-.5, .15], [.1, .26], [.5, .24], [1.1, .1], [1.4, .08]],
    "mask": [[1.5, .24], [.6, .34], [.1, .3], [-.5, .12], [-1.05, -.14], [-.6, -.22], [0, -.2], [.5, -.22], [1.5, -.2]],
    "cheek": [[.75, -.1], [.2, -.06], [-.4, -.14], [-.95, -.4], [-.95, -.7], [-.5, -.95], [.05, -.85], [.5, -.5]],
    "malar": [[1, -.2], [.6, -.36], [.2, -.66], [-.1, -1.05], [-.25, -1.45], [.1, -1.4], [.35, -1], [.7, -.58], [1.05, -.34]],
    "chin": [[1.6, -.08], [1, -.16], [.75, -.38], [.7, -.8], [1.6, -.8]],
    "throat": [[1.6, -.1], [.95, -.2], [.55, -.48], [.25, -.9], [.05, -1.4], [.5, -1.6], [1.8, -1.6]],
    "front": [[1.6, -.1], [.95, -.2], [.55, -.48], [.25, -.9], [-.05, -1.4], [-.3, -1.75], [-.45, -2.4], [1.8, -2.4]],
    "bib": [[1.6, .02], [.985, -.04], [.93, -.18], [.74, -.48], [.5, -.82], [.28, -1.1], [.2, -1.28], [.5, -1.46], [.8, -1.52], [1.6, -1.52]],
    "lores": [[1.5, .14], [.7, .2], [.42, .16], [.42, -.02], [.7, -.1], [1.5, -.1]],
    "side": [[.2, -.95], [-.6, -.7], [-1.2, -.9], [-1.6, -1.6], [-.6, -2.1], [.1, -1.9]],
}

BODY: dict = {
    "under": [[-1.5, .62], [.2, .58], [.55, .46], [.85, .42], [1.3, .45], [1.3, -.3], [-1.5, -.3]],
    "breast": [[-1, .62], [.15, .6], [.38, .5], [.42, -.3], [-1, -.3]],
    "belly": [[.34, .34], [.6, .28], [.85, .24], [.9, -.3], [.3, -.3]],
    "flank": [[.18, .58], [.55, .49], [1, .47], [1, .16], [.7, .16], [.42, .22], [.2, .4]],
    "vent": [[.78, .46], [1.3, .5], [1.3, -.3], [.76, -.3]],
    "rump": [[.66, .56], [1.3, .5], [1.3, 1.3], [.7, 1.3]],
    "mantle": [[-.1, .62], [.7, .55], [.72, 1.3], [-.1, 1.3]],
    "coverts": [[.88, .52], [1.3, .5], [1.3, 1.3], [.9, 1.3]],
}


def _mark(on, places, c, where, soft, fray, k, plain, shine, each):
    m: dict = {"on": on, "poly": places[where] if isinstance(where, str) else [list(p) for p in where], "soft": soft, "fray": fray}
    if plain:
        m["plain"] = True
    if shine:
        m["shine"] = list(shine)
    if c:
        m["c"] = c
    if k is not None:
        m["k"] = k
    if each:
        m["each"] = {key: list(v) for key, v in each.items()}
    return m


def head(c, where, soft=.03, fray=.04, k=None, plain=False, shine=None, **each):
    """A mark on the head: its colour, its place (a name of :data:`HEAD`, or an outline), and what is on each feather of it.
    ``plain``: what earlier marks put on the feathers there is gone; ``shine``: its gloss, [rough, metal]."""
    return _mark("head", HEAD, c, where, soft, fray, k, plain, shine, each)


def body(c, where, soft=.08, fray=.06, k=None, plain=False, shine=None, **each):
    """A mark on the body, the same way (:data:`BODY`)."""
    return _mark("body", BODY, c, where, soft, fray, k, plain, shine, each)


def face(c, where, ahead=.5, soft=.03, fray=.03, plain=True, **each):
    """A mark on a face that looks forward, an owl's, seen from the front: x out from its middle, y up, in heads; only
    past ``ahead`` of the head."""
    return dict(_mark("face", {}, c, where, soft, fray, None, plain, None, each), **{"from": ahead})


def _rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a: str, b: str, t: float) -> str:
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(_rgb(a), _rgb(b)))


def quills(flight, edge=None, *, cover=None, small=None, bar=None, scap=None, pale="#dcdad2", tails=None, **own) -> dict:
    """The feathers of wing and tail. ``flight`` the colour of the long ones, ``edge`` [colour, width] their leading rim;
    ``cover`` the coverts', ``small`` the small ones' at the shoulder; ``bar`` [colour, length] the tips that make a wing
    bar; ``scap`` the feathers from the back over the wing; ``tails`` the tail's own colour; ``pale`` what the undersides are
    mixed toward. ``own`` says a quill out whole."""
    cover, tail, scap = cover or flight, tails or flight, scap or cover or flight
    e = {"edge": list(edge)} if edge else {}
    b = {"tip": list(bar)} if bar else {}
    q = {
        "primary": {"c": flight, **e}, "primary_under": {"c": mix(flight, pale, .42)},
        "secondary": {"c": flight, **e}, "secondary_under": {"c": mix(flight, pale, .5)},
        "tertial": {"c": flight, **({"edge": [edge[0], .2], "rim": [edge[0], .16], "tip": [edge[0], .03]} if edge else {})},
        "greater": {"c": cover, **({"edge": [edge[0], edge[1] * .8]} if edge else {}), **b}, "median": {"c": cover, **b},
        "scapular": {"c": scap}, "lesser": {"c": small or cover}, "under_covert": {"c": mix(cover, pale, .7)},
        "tail": {"c": tail}, "tail_mid": {"c": tail, **({"edge": [edge[0], .12]} if edge else {})},
        "tail_outer": {"c": tail, **({"edge": [edge[0], .12]} if edge else {})},
        "tail_under": {"c": mix(tail, pale, .4)}, "tail_outer_under": {"c": mix(tail, pale, .4)},
    }
    for key, v in own.items():
        q[key] = dict(v)
    return q


# ── The birds ─────────────────────────────────────────────────────────────────

PLUMAGE: dict = {}


def _bird(sci, marks, q, *, grain=.2, step=(.13, .17), **own):
    PLUMAGE[sci] = dict(own, paint={"marks": marks, "quills": q, "feather": {"head": step[0], "body": step[1], "grain": grain}})


_bird("poecile atricapillus", [
    {"c": "#8b897d"}, body("#a09a88", "rump", .1), body("#f8f6f1", "under", .06, .05),
    body("#dcc29a", [[.02, .58], [.55, .47], [1.3, .46], [1.3, .1], [.8, .1], [.45, .2], [.1, .38]], .12),
    head("#f8f6f1", [[1.1, -.02], [.4, .05], [-.3, -.02], [-.95, -.3], [-1.5, -.9], [-1.2, -1.5], [-.5, -1.55], [.1, -1.25], [.3, -.7], [1.1, -.12]], .07, .05),
    head("#17171a", "cap", .02, .035), head("#17171a", "bib", .02, .035)],
    quills("#4b4e54", ["#dfe0dc", .22], cover="#77776f", small="#84837a", scap="#8b897d",
           secondary={"c": "#4b4e54", "edge": ["#e9e9e4", .42]}, tertial={"c": "#55575b", "edge": ["#dcdcd6", .3], "rim": ["#dcdcd6", .2], "tip": ["#dcdcd6", .05]},
           greater={"c": "#595b5e", "edge": ["#d8d8d2", .4], "tip": ["#c9c9c2", .1]}, median={"c": "#77776f", "tip": ["#a8a69a", .2]},
           tail_outer={"c": "#4b4e54", "edge": ["#e6e6e2", .3]}, tail_outer_under={"c": "#84868a", "edge": ["#e0e0dc", .35]}),
    bill={"c": "#1b1b1e"}, eye={"lid": "#101012"}, legs={"c": "#5b6570"})


# nuthatches
_bird("sitta canadensis", [
    {"c": "#607a9e"}, body("#cb8b55", "under", .06), body("#dba673", "breast", .2, .1), body("#b97a48", "flank", .12),
    head("#f6f3ec", [[1.7, .3], [.6, .34], [0, .34], [-.6, .2], [-1.1, -.1], [-1.2, -.66], [-.75, -1.02], [.1, -1.2], [1.7, -1.3]], .08, .05), head("#16171b", "crown", .03), head("#f6f3ec", "brow", .03, .02), head("#16171b", "eyeline", .03, .02)],
    quills("#4a525d", ["#8a9fba", .3], cover="#5f789b", scap="#607a9e", tails="#23262c",
           tail_outer={"c": "#22252b", "bands": [["#f0eee8", .62, .8]]}, tail_outer_under={"c": "#33363c", "bands": [["#f0eee8", .55, .82]]}, tail={"c": "#657c9a"}),
    bill={"c": "#2b2f36", "low": "#8a929c"}, legs={"c": "#5d5347"})

_bird("sitta carolinensis", [
    {"c": "#6f88a9"}, body("#f6f4ef", "under", .06), body("#b6744a", "vent", .1), body("#d8c4b2", [[.5, .5], [1, .47], [1, .2], [.6, .25]], .12),
    head("#f8f6f2", [[1.4, .36], [.6, .46], [0, .5], [-.7, .34], [-1.2, .0], [-1.5, -.9], [-1.1, -1.8], [1.4, -1.8]], .04),
    head("#15161b", [[1.3, .44], [.6, .52], [0, .56], [-.7, .4], [-1.1, .05], [-1.3, -.4], [-1.55, -.5], [-1.75, .1], [-1.3, 1.7], [1.3, 1.7]], .03)],
    quills("#4a5059", ["#a3b3c3", .3], cover="#6a819f", scap="#6f88a9", bar=["#a9b7c4", .08], tails="#1f2127",
           tail_outer={"c": "#1f2127", "bands": [["#f4f2ee", .5, .84]]}, tail_outer_under={"c": "#2c2f35", "bands": [["#f4f2ee", .45, .86]]}, tail={"c": "#6a819f"}),
    bill={"c": "#2d3138", "low": "#7d858f"}, legs={"c": "#5d5043"})

# waxwings
_WAX = ["#d3232c", .05]
_bird("bombycilla cedrorum", [
    {"c": "#8f6a4a"}, body("#785f4c", "mantle", .2, .1), body("#7c8088", "rump", .15, .08), body("#a07a58", "breast", .3, .1), body("#e0cb84", [[.36, .5], [.6, .48], [1, .47], [1, -.3], [.32, -.3]], .26, .03), body("#f3f0e8", "vent", .08),
    head("#9f7147", "crown", .2, .08), head("#f4f0e6", [[1.2, .34], [.6, .44], [.1, .4], [-.5, .22], [-1.05, -.06], [-.6, -.3], [0, -.3], [.5, -.32], [1.1, -.3]], .03, .015),
    head("#141317", "mask", .025, .015), head("#2a201c", [[1.6, -.3], [.93, -.4], [.76, -.6], [.62, -.84], [1.6, -.94]], .1), head("#141317", [[1.6, .1], [1.05, -.1], [.98, -.3], [.9, -.5], [1.6, -.56]], .025, .01)],
    quills("#50525a", ["#8d9098", .2], cover="#675a50", small="#775f4d", scap="#785f4c", tails="#5f636b",
           secondary={"c": "#54565e", "edge": ["#8d9098", .2], "tip": _WAX}, tertial={"c": "#5f544d", "rim": ["#eceae4", .2]},
           tail={"c": "#5d6169", "bands": [["#34353a", .62, .86]], "tip": ["#f4c321", .14]}, tail_mid={"c": "#5d6169", "bands": [["#34353a", .62, .86]], "tip": ["#f4c321", .14]},
           tail_outer={"c": "#5d6169", "bands": [["#34353a", .62, .86]], "tip": ["#f4c321", .14]}, tail_under={"c": "#9a9da3", "bands": [["#4b4c51", .6, .86]], "tip": ["#f4c321", .14]},
           tail_outer_under={"c": "#9a9da3", "bands": [["#4b4c51", .6, .86]], "tip": ["#f4c321", .14]}),
    bill={"c": "#1d1c20"}, eye={"lid": "#121114"}, legs={"c": "#2b2827"}, grain=.1)

_bird("bombycilla garrulus", [
    {"c": "#ab967e"}, body("#968a7e", "mantle", .2, .1), body("#8c8f96", "rump", .15, .08), body("#ab9a86", "breast", .3, .1), body("#a89a8a", "belly", .2, .1), body("#a65c30", "vent", .08),
    head("#b08f6a", "crown", .2, .08), head("#cc7f38", [[1.3, .2], [.7, .3], [.4, .5], [.5, 1.3], [1.4, 1.3]], .14, .05), head("#cc7f38", [[1.1, -.1], [.3, -.1], [-.2, -.2], [.05, -.55], [.5, -.75], [1.1, -.4]], .12, .05),
    head("#141317", "mask", .025, .015), head("#1a1717", [[1.5, -.2], [1, -.28], [.66, -.5], [.4, -.85], [.3, -1.2], [1.5, -1.3]], .05), head("#efe9dd", [[1.05, -.14], [.7, -.2], [.55, -.3], [.75, -.36], [1.05, -.26]], .03, .01), head("#1a1717", [[1.6, .1], [1.05, -.1], [1, -.3], [.9, -.5], [1.6, -.56]], .025, .01)],
    quills("#45464c", ["#77797f", .16], cover="#857c74", small="#92867a", scap="#968a7e", tails="#6c6e74",
           primary={"c": "#3c3d43", "edge": ["#f0c93a", .26]}, secondary={"c": "#4b4c52", "bands": [["#f4f1ea", .8, .93]], "tip": _WAX}, tertial={"c": "#83796f"},
           greater={"c": "#6b6660", "tip": ["#f4f1ea", .14]},
           tail={"c": "#6c6e74", "bands": [["#26262b", .55, .86]], "tip": ["#f4c321", .14]}, tail_mid={"c": "#6c6e74", "bands": [["#26262b", .55, .86]], "tip": ["#f4c321", .14]},
           tail_outer={"c": "#6c6e74", "bands": [["#26262b", .55, .86]], "tip": ["#f4c321", .14]}, tail_under={"c": "#97989d", "bands": [["#3b3b40", .55, .86]], "tip": ["#f4c321", .14]},
           tail_outer_under={"c": "#97989d", "bands": [["#3b3b40", .55, .86]], "tip": ["#f4c321", .14]}),
    bill={"c": "#222126"}, eye={"lid": "#121114"}, legs={"c": "#2b2827"}, grain=.1)

# woodpeckers
_SPOTTED = ["#f3f0e9", 5.5, .46]
_bird("dryobates pubescens", [
    {"c": "#18181b"}, body("#f1eee6", [[-.05, .9], [.66, .88], [.7, 1.3], [-.05, 1.3]], .05, .05), body("#eeeae1", "under", .05, .05),
    head("#f3f0e8", [[1.2, -.1], [.2, -.16], [-.5, -.24], [-1.3, -.5], [-1.5, -.95], [-.7, -1.5], [.3, -1.7], [1.5, -1.7]], .03), head("#f3f0e8", [[.05, .38], [-.4, .42], [-1, .22], [-1.5, -.06], [-1.6, .24], [-1, .56], [-.4, .72], [.1, .62]], .03, .02),
    head("#17171a", [[1.0, -.3], [.5, -.42], [0, -.62], [-.5, -.86], [-1.2, -1.3], [-.9, -1.5], [-.2, -1.06], [.4, -.66], [1, -.46]], .03, .02), head("#dcd2bd", [[1.4, -.1], [.85, -.1], [.72, .1], [.85, .36], [1.4, .36]], .06)],
    quills("#1e1e21", cover="#1a1a1d", scap="#18181b", primary={"c": "#212124", "spots": _SPOTTED}, secondary={"c": "#1e1e21", "spots": ["#f3f0e9", 4.5, .5]}, tertial={"c": "#1e1e21", "spots": ["#f3f0e9", 4, .5]},
           primary_under={"c": "#77777a", "spots": ["#efece6", 5.5, .5]}, secondary_under={"c": "#77777a", "spots": ["#efece6", 4.5, .55]}, greater={"c": "#1b1b1e", "spots": ["#f3f0e9", 2.6, .5]}, median={"c": "#1a1a1d", "tip": ["#f3f0e9", .26]},
           tail={"c": "#18181b"}, tail_mid={"c": "#18181b"}, tail_outer={"c": "#f0ede6", "bars": ["#1b1b1e", 4, .3, .45, .95]}, tail_under={"c": "#3a3a3d"}, tail_outer_under={"c": "#efece5", "bars": ["#2b2b2e", 4, .3, .45, .95]}),
    bill={"c": "#3a3b40"}, eye={"iris": "#3a1c12", "pupil": .6}, legs={"c": "#6b6f6c"})

_bird("colaptes auratus", [
    {"c": "#8d7b6d"}, body("#8a7869", "mantle", .1, .05, bar=["#2a2320", 1.6, .26]), body("#f2eee6", "rump", .08), body("#e6d8c0", "under", .07, .05, spot=["#1c1817", .5, .6, .9]), body("#eee5d4", "vent", .1, spot=["#1c1817", .4, .6, 1]),
    head("#8d8381", "all", .1, plain=True), head("#936f59", "crown", .14, .06, plain=True), head("#936f59", "nape", .14, .06, plain=True), head("#9a908d", "throat", .2, plain=True),
    head("#c0353a", [[.98, -.26], [.56, -.34], [.16, -.6], [-.1, -.98], [.16, -1.12], [.5, -.86], [.98, -.52]], .05), head("#c0353a", [[-1.05, .3], [-1.15, -.2], [-1.5, -.4], [-1.7, .1], [-1.4, .5]], .05),
    body("#17151a", [[-.1, .52], [.02, .5], [.1, .3], [.12, -.3], [-.07, -.3], [-.06, .2], [-.13, .36]], .03, .03, plain=True)],
    quills("#3a322d", cover="#877566", scap="#8a7869", primary={"c": "#3b332e", "bars": ["#8d7862", 8, .3, .1, .75], "edge": ["#e08a62", .1], "shaft": "#e27d54"}, secondary={"c": "#857365", "bars": ["#2a2320", 9, .26]}, tertial={"c": "#8a7869", "bars": ["#2a2320", 8, .26]},
           primary_under={"c": "#dd9a76", "bars": ["#8a6350", 7, .2, .3, 1], "shaft": "#e27d54"}, secondary_under={"c": "#e0a07c", "bars": ["#9a705a", 6, .2, .4, 1]}, greater={"c": "#877566", "bars": ["#2a2320", 5, .26]}, median={"c": "#877566", "bars": ["#2a2320", 3, .28]},
           scapular={"c": "#8a7869", "bars": ["#2a2320", 5, .26]}, lesser={"c": "#857365", "bar": ["#2a2320", .24]}, tail={"c": "#1d1a1b"}, tail_mid={"c": "#1d1a1b"}, tail_outer={"c": "#211d1d", "edge": ["#a8927a", .14]}, tail_under={"c": "#d98a62", "bands": [["#201c1c", .66, 1.1]]}, tail_outer_under={"c": "#d98a62", "bands": [["#201c1c", .66, 1.1]]}),
    bill={"c": "#3b3a3d"}, eye={"iris": "#4a2216", "pupil": .55, "lid": "#8a827c"}, legs={"c": "#7c7c78"})

# hummingbirds, all three the female's or the young bird's, as their photographs are
_GREEN = [.42, .5]


def _hummer(sci, back, flank, throat, each, tail, *, face="#8f8a72"):
    _bird(sci, [
        {"c": back, "shine": _GREEN, "each": {"edge": [mix(back, "#d9c48a", .35), .2, .5]}}, body("#d8d2c4", "under", .1, .06, plain=True), body(flank, "flank", .2, .1, plain=True), body("#efebe0", "vent", .1, plain=True),
        head(throat, [[1.6, -.02], [.6, -.12], [-.1, -.3], [-.8, -.5], [-1.2, -1.2], [-.8, -2], [1.6, -2]], .06, plain=True, **each), head(face, [[1.1, .02], [.5, -.02], [-.1, -.1], [-.7, -.2], [-.6, -.44], [.1, -.4], [.7, -.3]], .12, plain=True),
        head("#f0ece2", [[.0, .12], [-.2, .05], [-.4, .1], [-.5, .28], [-.2, .24]], .04, .01, plain=True)],
        quills("#4d4744", ["#6a625c", .14], cover=back, small=back, scap=back, pale="#8b8480", tertial={"c": "#4d4744"}, **tail),
        bill={"c": "#1c1a1a", "nostril": False}, legs={"c": "#2a2524"}, wing={"shine": [.55, .1]})


_hummer("archilochus colubris", "#62804a", "#cdbfa4", "#dfdace", {}, {
    "tail": {"c": "#5c7a46"}, "tail_mid": {"c": "#3c4a34", "bands": [["#1b1b1c", .6, .86]], "tip": ["#f0eee8", .14]}, "tail_outer": {"c": "#4a5040", "bands": [["#1b1b1c", .45, .82]], "tip": ["#f0eee8", .18]},
    "tail_under": {"c": "#55584e", "bands": [["#1b1b1c", .5, .84]], "tip": ["#f0eee8", .16]}, "tail_outer_under": {"c": "#6a6c62", "bands": [["#1b1b1c", .45, .82]], "tip": ["#f0eee8", .18]}})
_RUFOUS_TAIL = {"c": "#c27a44", "bands": [["#1f1a18", .5, .84]], "tip": ["#f0ebe2", .16]}
_hummer("selasphorus rufus", "#7e8049", "#c98a5c", "#e6dfd2", {"spot": ["#b8481f", .5, .6, 1]}, {
    "tail": {"c": "#7c8645", "bands": [["#2a2620", .7, 1.1]]}, "tail_mid": _RUFOUS_TAIL, "tail_outer": _RUFOUS_TAIL, "tail_under": _RUFOUS_TAIL, "tail_outer_under": _RUFOUS_TAIL}, face="#b08a62")
_CALLIOPE_TAIL = {"c": "#6a6a52", "bands": [["#221f1e", .45, .8]], "tip": ["#ebe5da", .2]}
_hummer("selasphorus calliope", "#7a754a", "#d8a884", "#ddd2be", {"streak": ["#77694f", .26, .8]}, {
    "tail": {"c": "#6f6c47"}, "tail_mid": _CALLIOPE_TAIL, "tail_outer": _CALLIOPE_TAIL, "tail_under": _CALLIOPE_TAIL, "tail_outer_under": _CALLIOPE_TAIL}, face="#a08a68")

# hawks, falcons, the owl
_bird("buteo jamaicensis", [
    {"c": "#6b5745", "each": {"edge": ["#8c765f", .22, .7]}}, body("#705b47", "mantle", .1, .08), body("#b9805a", "rump", .1), body("#f0e4cf", "under", .07, .05),
    body("#efe0c8", [[.36, .52], [.66, .46], [.7, -.3], [.36, -.3]], .06, .08, streak=["#54402f", .46]), body("#eddcc4", [[.3, .58], [.6, .5], [.62, .3], [.3, .34]], .06, .08, streak=["#5d4734", .5]),
    head("#75604c", "all", .1), head("#8b745c", "cheek", .2), head("#a58c70", "throat", .2, streak=["#66503c", .4]), body("#dcae83", [[-.2, .6], [.1, .55], [.12, .3], [-.2, .4]], .1, streak=["#7a5638", .4])],
    quills("#4a3c31", cover="#645140", small="#6c5845", scap="#6e5a47", primary={"c": "#574738", "bars": ["#2f2620", 8, .32, .1, .8], "bands": [["#2b211b", .74, 1.1]]}, secondary={"c": "#665442", "bars": ["#352b23", 7, .32], "tip": ["#a38a70", .04]}, tertial={"c": "#695643", "bars": ["#3b3027", 5, .3], "tip": ["#b49b80", .05]},
           primary_under={"c": "#e6dccb", "bars": ["#857360", 8, .24, .1, .7], "bands": [["#2b2522", .6, 1.1]]}, secondary_under={"c": "#e9dfcd", "bars": ["#857360", 7, .24], "bands": [["#3a2f28", .88, 1.1]]},
           greater={"c": "#645140", "tip": ["#957f68", .08]}, median={"c": "#695543", "tip": ["#98826a", .12]}, scapular={"c": "#6b5846", "spots": ["#d6c6ae", 2.2, .5], "tip": ["#a5907a", .08]}, lesser={"c": "#6a5644", "edge": ["#8b755f", .5]}, under_covert={"c": "#d9bf9c", "edge": ["#8d6a4a", .5], "lead": ["#4a382c", .36]},
           tail={"c": "#b25f32", "bands": [["#3a2218", .84, .9]], "tip": ["#e9cdae", .04]}, tail_mid={"c": "#b25f32", "bands": [["#3a2218", .84, .9]], "tip": ["#e9cdae", .04]}, tail_outer={"c": "#b0613a", "bands": [["#3a2218", .84, .9]], "tip": ["#e9cdae", .04]},
           tail_under={"c": "#e0b598", "bands": [["#8d5a40", .84, .9]]}, tail_outer_under={"c": "#e0b598", "bands": [["#8d5a40", .84, .9]]}),
    bill={"c": "#7b858e", "tip": ["#26262a", .45], "cere": "#c9b04c"}, eye={"iris": "#4d301c", "pupil": .55, "lid": "#3f3127"}, legs={"c": "#d8b23e"})

_bird("falco columbarius", [
    {"c": "#644f3c", "each": {"edge": ["#8f7658", .18, .7], "streak": ["#4f3d2c", .1, .5]}}, body("#66523e", "rump", .1), body("#e6d6b6", "under", .06, .05, plain=True, streak=["#5f4630", .44]), body("#e9dbbf", "vent", .1, plain=True, streak=["#7a5e42", .2]),
    head("#7d6346", "crown", .08, streak=["#4b3a2a", .36]), head("#dcc79d", "brow", .06, plain=True), head("#7a6045", "nape", .14, streak=["#4b3a2a", .36]), head("#d8c49d", "cheek", .1, plain=True, streak=["#6f5638", .34]), head("#ecdfc4", "throat", .06, plain=True), head("#6b5337", "malar", .1, .06, plain=True)],
    quills("#3b2f26", ["#8d7858", .1], cover="#584534", small="#66523e", scap="#5d4a38", primary={"c": "#372b23", "edge": ["#8a7658", .1], "tip": ["#a5906f", .03]}, tertial={"c": "#4e3e30", "edge": ["#b09a76", .16], "rim": ["#b09a76", .14], "tip": ["#b09a76", .05]},
           primary_under={"c": "#7d6c5a", "spots": ["#dcc9a6", 6, .5]}, secondary_under={"c": "#84725f", "spots": ["#dcc9a6", 5, .5]}, greater={"c": "#54422f", "edge": ["#8f7a5c", .14], "tip": ["#97805f", .06]}, median={"c": "#5b4835", "edge": ["#8f7658", .18], "tip": ["#96805f", .09]}, lesser={"c": "#604c39", "edge": ["#8a7153", .7]}, scapular={"c": "#5c4937", "edge": ["#8f7658", .16], "tip": ["#967e5e", .08], "shaft": "#3c2f23"},
           **{k: {"c": "#3b2f27", "bars": ["#c9b690", 4.2, .24, .12, .9], "tip": ["#f0e6d2", .05]} for k in ("tail", "tail_mid", "tail_outer")}, **{k: {"c": "#85755f", "bars": ["#dccaa6", 4.2, .28, .12, .9], "tip": ["#f0e6d2", .05]} for k in ("tail_under", "tail_outer_under")}),
    bill={"c": "#6f7b86", "tip": ["#1f2024", .5], "cere": "#d3b63a"}, eye={"iris": "#2b180e", "pupil": .7}, legs={"c": "#dcb536"})

_KES = ["#2a1f1a", .3]
_bird("falco sparverius", [
    {"c": "#b0714a", "each": {"bar": ["#33251d", 1.6, .26]}}, body("#b0714a", "rump", .1), body("#ecdcc0", "under", .06, .05, plain=True, streak=["#a8683c", .36]), body("#f1e6d2", "vent", .1, plain=True),
    head("#7a8794", "crown", .05, .03, plain=True), head("#b0683a", [[.35, .8], [-.4, .7], [-.9, .45], [-1.2, 1.2], [.2, 1.6]], .1, plain=True), head("#c98f5d", "nape", .1, plain=True), head("#f4eee2", [[1.3, .12], [.5, .18], [-.3, .1], [-1.0, -.1], [-1.15, -.6], [-.7, -1.15], [1.4, -1.7]], .05, plain=True),
    head("#231c1a", [[.46, .0], [.2, .02], [.12, -.4], [.1, -.95], [.34, -1.05], [.44, -.5]], .04, .02, plain=True), head("#231c1a", [[-.42, .08], [-.66, .02], [-.78, -.4], [-.72, -.9], [-.5, -.86], [-.48, -.4]], .04, .02, plain=True), head("#231c1a", [[-1.15, .2], [-1.3, .16], [-1.42, -.2], [-1.24, -.3]], .05, plain=True)],
    quills("#3a2c24", cover="#b0714a", small="#b0714a", scap="#b0714a", primary={"c": "#3b2d25", "spots": ["#c98f5f", 7, .44]}, secondary={"c": "#a86c47", "bars": ["#2f221b", 8, .28]}, tertial={"c": "#b0714a", "bars": ["#2f221b", 8, .26]}, primary_under={"c": "#8a7462", "spots": ["#eedfc6", 7, .56]}, secondary_under={"c": "#d8bd9a", "bars": ["#8a6a50", 6, .28]},
           greater={"c": "#b0714a", "bars": ["#2f221b", 4.6, .26]}, median={"c": "#b0714a", "bars": ["#2f221b", 3, .28]}, scapular={"c": "#b0714a", "bars": ["#2f221b", 5, .26]}, lesser={"c": "#b57648", "edge": ["#5a3a28", .5]}, under_covert={"c": "#ecdcc0", "edge": ["#a8764c", .18]},
           **{k: {"c": "#b9734a", "bars": ["#2f221b", 9, .28, .04, .84], "bands": [["#241a16", .87, .95]], "tip": ["#f0e2ca", .05]} for k in ("tail", "tail_mid", "tail_outer")}, **{k: {"c": "#dcae86", "bars": ["#8f6044", 9, .26, .04, .84], "bands": [["#5b3a2a", .87, .95]], "tip": ["#f0e2ca", .05]} for k in ("tail_under", "tail_outer_under")}),
    bill={"c": "#78838d", "tip": ["#1f2024", .5], "cere": "#d9b23c"}, eye={"iris": "#2b180e", "pupil": .7}, legs={"c": "#dcaa34"})

_bird("bubo virginianus", [
    {"c": "#8a7660", "each": {"bar": ["#463930", 1.8, .4, .85], "edge": ["#a3907a", .2, .4]}}, body("#8a7660", "mantle", .1), body("#cdbda3", "under", .07, .06, plain=True, bar=["#5f4c3c", 2.2, .36]), body("#a78a68", "breast", .14, .08, streak=["#43352a", .3]), body("#d8cbb4", "vent", .1, plain=True, bar=["#7a6552", 2, .3]),
    head("#8b7863", "all", .1, bar=["#473a30", 1.6, .42]), head("#6e5c4b", "crown", .14, streak=["#33291f", .4]),
    face("#1e1814", [[-0.12, -0.57], [-0.12, 0.57], [0.40, 0.71], [0.84, 0.57], [1.05, 0.11], [0.98, -0.39], [0.70, -0.75], [0.23, -0.82]], .42), face("#b98e62", [[-0.12, -0.46], [-0.12, 0.46], [0.40, 0.57], [0.73, 0.46], [0.91, 0.09], [0.84, -0.32], [0.58, -0.62], [0.23, -0.68]], .42),
    face("#a87b50", [[0.23, 0.34], [0.54, 0.41], [0.77, 0.11], [0.70, -0.27], [0.42, -0.39], [0.23, -0.11]], .42, .1), face("#e6dcc8", [[-0.12, -0.57], [-0.12, 0.23], [0.12, 0.34], [0.35, 0.64], [0.58, 0.75], [0.40, 0.46], [0.23, 0.11], [0.19, -0.27], [0.30, -0.57]], .42, .04), face("#f1ece1", [[-0.12, -0.75], [0.35, -0.84], [0.66, -1.03], [0.47, -1.48], [-0.12, -1.60]], .3, .06)],
    quills("#6b5949", cover="#7d6a57", scap="#86725c", **{k: {"c": "#7f6b57", "bars": ["#43362c", 6, .42], "edge": ["#a38d72", .16, .6]} for k in ("primary", "secondary", "tertial")}, **{k: {"c": "#cbb99d", "bars": ["#7a6653", 6, .3]} for k in ("primary_under", "secondary_under")},
           greater={"c": "#7d6a57", "bars": ["#43362c", 3, .42], "tip": ["#d9cdb8", .08]}, median={"c": "#7d6a57", "bars": ["#43362c", 2, .44]}, scapular={"c": "#8b7761", "bars": ["#4a3b30", 3, .4], "spots": ["#e0d4bd", 2, .36]}, lesser={"c": "#6f5c4b", "edge": ["#3b2f27", .6]}, under_covert={"c": "#cdb896", "edge": ["#8a6f54", .5]},
           **{k: {"c": "#8a7560", "bars": ["#43362c", 7, .4]} for k in ("tail", "tail_mid", "tail_outer")}, **{k: {"c": "#cdbca0", "bars": ["#78634f", 7, .3]} for k in ("tail_under", "tail_outer_under")}),
    bill={"c": "#2c2a2b"}, legs={"c": "#cbb795", "claw_c": "#1c1917"}, grain=.26)

# grouse and ptarmigans
_bird("bonasa umbellus", [
    {"c": "#7f5f47", "each": {"bar": ["#33271f", 1.3, .4, .8], "streak": ["#e6dac4", .1, .9]}}, body("#83624a", "mantle", .1), body("#8f7660", "rump", .14, spot=["#d8cdb8", .28, .7]), body("#e4ddd1", "under", .08, .06, plain=True, bar=["#4f4036", 1.3, .36, .95]), body("#b98a60", [[-1, .62], [.04, .6], [.1, .4], [.1, -.3], [-1, -.3]], .12, .1, plain=True, bar=["#3f2f25", 1.3, .42, .85]),
    head("#8c705a", "all", .1, plain=True, bar=["#3c2e25", 1.2, .4, .8]), head("#a88763", "throat", .1, plain=True, bar=["#5b4635", 1.2, .3, .6]), head("#e4d6bd", "chin", .06, plain=True), head("#d9c6a6", [[1, .06], [.6, .08], [.0, -.1], [-.6, -.3], [-.5, -.5], [.1, -.36], [.7, -.14]], .05, plain=True),
    body("#231c1b", [[-.16, .86], [.08, .84], [.12, .5], [.02, .42], [-.14, .5]], .05, .08, plain=True, edge=["#5b4a44", .2])],
    quills("#5c4938", cover="#8a6547", scap="#8f6a49", primary={"c": "#5f4d3d", "spots": ["#cbb594", 6, .4]}, primary_under={"c": "#a3917c"}, secondary={"c": "#7a5d45", "bars": ["#3b2d24", 5, .36], "tip": ["#c6ad8a", .06]}, secondary_under={"c": "#a3917c"}, tertial={"c": "#8a6547", "bars": ["#36291f", 4, .4], "shaft": "#eadfca"},
           greater={"c": "#86623f", "bars": ["#35281f", 2.4, .4], "tip": ["#c9b595", .07], "shaft": "#eadfca"}, median={"c": "#8a6443", "bars": ["#35281f", 2, .42], "tip": ["#cfbd9f", .1], "shaft": "#eadfca"}, scapular={"c": "#8d6745", "bars": ["#2f241d", 2.4, .44], "shaft": "#f0e7d5"}, lesser={"c": "#855f41", "edge": ["#d2bd9a", .5]},
           **{k: {"c": "#a89a88", "bars": ["#5c4c3f", 9, .34, .05, .78], "bands": [["#201a18", .8, .93]], "tip": ["#cfc6b6", .06]} for k in ("tail", "tail_mid", "tail_outer", "tail_under", "tail_outer_under")}),
    bill={"c": "#4c463f"}, eye={"iris": "#5a3a20", "pupil": .55, "lid": "#4b3b30"}, legs={"c": "#8f7f6a"})

_WHITE = "#f4f3f0"
_bird("lagopus lagopus", [
    {"c": _WHITE}, body("#e9e8e6", "mantle", .2, .1), head("#d8d6d2", [[1.15, .06], [.6, .1], [.44, .0], [.7, -.12], [1.15, -.1]], .1)],
    quills(_WHITE, cover=_WHITE, pale="#e6e6e6", primary={"c": _WHITE, "shaft": "#8d8a86"}, tails=_WHITE, tail_mid={"c": "#f0efec"}, tail_outer={"c": "#1e1d1f", "tip": [_WHITE, .06]}, tail_outer_under={"c": "#262527", "tip": [_WHITE, .06]}, tail_under={"c": "#262527", "tip": [_WHITE, .06]}),
    bill={"c": "#1f1e20"}, eye={"lid": "#3a3634", "lid_wide": .1}, legs={"c": "#ece9e3", "claw_c": "#4a4642"})

# the goose, the duck, the crane
_bird("anser caerulescens", [
    {"c": "#f4f2ee"}, body("#eceae6", "mantle", .2, .1), head("#e9d3b2", [[1.4, .3], [.7, .36], [.35, .1], [.5, -.4], [1.4, -.5]], .22, .08)],
    quills("#f2f0ec", cover="#f2f0ec", pale="#e4e4e4", primary={"c": "#232225", "root": ["#a5a6aa", .2], "shaft": "#cfcac2"}, primary_under={"c": "#3a393c", "root": ["#b9babd", .22]}, tertial={"c": "#efede9", "edge": ["#ffffff", .2]}),
    bill={"c": "#dd8f8a", "tip": ["#e9dcd2", .9]}, eye={"lid": "#c98a86", "lid_wide": .12}, legs={"c": "#d98480", "claw_c": "#3a302c"})

_bird("anas clypeata", [
    {"c": "#f3f1ec"}, body("#2a2726", [[.06, .8], [.7, .74], [.72, 1.3], [.06, 1.3]], .06), body("#9a5535", [[.24, .74], [.74, .7], [.78, -.3], [.3, -.3]], .05), body("#1c211f", "rump", .05), body("#1b1f1e", [[.84, .6], [1.3, .7], [1.3, -.3], [.86, -.3]], .03),
    head("#16211d", "all", .03, .03, ), head("#1a4034", [[.2, .7], [-.6, .6], [-1.3, .2], [-1.4, -.9], [-.5, -1.1], [-.1, -.3]], .3)],
    quills("#4a4340", cover="#8fb0c8", small="#8fb0c8", scap="#2b2827", secondary={"c": "#1f6a50", "tip": ["#f0eee8", .04]}, secondary_under={"c": "#c9c6c2"}, tertial={"c": "#232021", "edge": ["#f2f0ea", .16]}, greater={"c": "#8fb0c8", "tip": ["#f4f2ec", .3]}, scapular={"c": "#2a2726", "rim": ["#f4f2ec", .2]}, under_covert={"c": "#f0eeea"},
           tail={"c": "#4c4643", "edge": ["#efece6", .3], "rim": ["#efece6", .3]}, tail_mid={"c": "#d8d4cd", "edge": ["#f4f2ec", .3]}, tail_outer={"c": "#f0eee8"}),
    bill={"c": "#1d1c1f"}, eye={"iris": "#e0a91c", "pupil": .5, "lid": "#121a17"}, legs={"c": "#d9772f", "claw_c": "#2a211c"})
PLUMAGE["anas clypeata"]["paint"]["marks"][5]["shine"] = PLUMAGE["anas clypeata"]["paint"]["marks"][6]["shine"] = [.5, .35]

_bird("grus canadensis", [
    {"c": "#9d9897"}, body("#a0775a", "mantle", .3, .16), body("#9d785f", "flank", .3, .2), body("#a29183", "belly", .3, .1), head("#a5a1a2", "all", .2), head("#dddbdc", "cheek", .16), head("#e0dcd5", "throat", .2),
    head("#b4302a", [[1.5, .02], [.95, .06], [.62, .1], [.32, .22], [.05, .42], [-.05, .75], [.3, 1.4], [1.5, 1.3]], .06, .03)],
    quills("#8f8375", ["#a39482", .2], cover="#966c51", small="#9a755a", scap="#987056", primary={"c": "#55504b", "root": ["#8f877c", .3]}, primary_under={"c": "#77726b"}, tertial={"c": "#936b52", "edge": ["#a8846a", .2], "tip": ["#8f8072", .1]}, secondary={"c": "#8d8172", "tip": ["#6c655c", .1]}, greater={"c": "#956b50", "edge": ["#a88468", .2]}, tails="#8b8072"),
    bill={"c": "#4f4c48", "low": "#5d5851"}, legs={"c": "#2f2c2b"}, grain=.22)

# the magpie
_bird("pica hudsonia", [
    {"c": "#17171b", "shine": [.5, .25]}, body("#f5f3ee", [[.28, .6], [.5, .56], [.7, .46], [.74, .2], [.7, -.3], [.36, -.3], [.3, .1]], .03, .03), body("#9b9da0", [[.7, .56], [.87, .5], [.89, 1.3], [.74, 1.3]], .05, .04)],
    quills("#1b2b3a", cover="#1a3242", small="#1a1f2a", scap="#f5f3ee", primary={"c": "#1a2b33", "inner": "#eceae5", "shaft": "#1a1a1d"}, primary_under={"c": "#26292d", "inner": "#eceae5"}, secondary={"c": "#1c4a68", "edge": ["#2a7a9a", .4]}, secondary_under={"c": "#33363b"}, tertial={"c": "#1a4560", "edge": ["#2a7a94", .4]}, greater={"c": "#1c4058"}, under_covert={"c": "#222327"},
           tail={"c": "#16484c", "bands": [["#33305c", .72, .9]]}, tail_mid={"c": "#16464c", "edge": ["#256a6c", .4], "bands": [["#33305c", .8, .94]]}, tail_outer={"c": "#16464c", "edge": ["#256a6c", .4], "bands": [["#33305c", .8, .94]]}, tail_under={"c": "#232629"}, tail_outer_under={"c": "#232629"}),
    bill={"c": "#1a1a1c"}, eye={"lid": "#121114"}, legs={"c": "#1d1c1e"}, wing={"shine": [.4, .45]}, tail={"shine": [.38, .5]})


# ── finches, sparrows and their like
_LEG = {"c": "#b08f7c"}

_bird("spinus tristis", [
    {"c": "#ecd41f"}, body("#e8cd22", "mantle", .2), body("#f4f1e6", "vent", .1), body("#f1eee2", "coverts", .08),
    head("#19181b", [[1.5, .2], [.8, .26], [.45, .44], [.1, .56], [-.34, .66], [-.3, 1.7], [1.5, 1.6]], .03, .03)],
    quills("#1e1c1c", ["#f2efe6", .12], cover="#1e1c1c", scap="#e8cd22", lesser={"c": "#1e1c1c", "lead": ["#e8cd22", .3]}, tertial={"c": "#1e1c1c", "edge": ["#f2efe6", .24], "rim": ["#f2efe6", .2], "tip": ["#f2efe6", .07]}, greater={"c": "#1e1c1c", "tip": ["#f5f3ec", .17]}, median={"c": "#1e1c1c", "tip": ["#f0ecd0", .22]},
           tail={"c": "#1c1b1e", "rim": ["#f2efe6", .14]}, tail_mid={"c": "#1c1b1e", "inner": "#efece4"}, tail_outer={"c": "#1c1b1e", "inner": "#efece4"}, tail_under={"c": "#45444a", "inner": "#f2efe6"}, tail_outer_under={"c": "#45444a", "inner": "#f2efe6"}),
    bill={"c": "#ea9a30", "tip": ["#a8641c", .9]}, legs={"c": "#b98e70"}, grain=.14)

_bird("spinus pinus", [
    {"c": "#93806a"}, body("#8f7b64", "mantle", .1, streak=["#3a2e24", .42]), body("#b3a25e", "rump", .2, streak=["#5a4c3c", .28]), body("#ece5d8", "under", .1, .07, plain=True, streak=["#5e4b3a", .4]), body("#efe9de", "belly", .1, plain=True, streak=["#6a5643", .24]),
    head("#948069", "all", .1, plain=True, streak=["#43352a", .36]), head("#c9bca7", "brow", .08, plain=True, streak=["#7b6b59", .16]), head("#8f7d69", "cheek", .1, plain=True, streak=["#5a4b3e", .2]), head("#ded3c0", "throat", .1, plain=True, streak=["#7c6b59", .2])],
    quills("#352c25", ["#d2b93e", .16], cover="#3d332a", scap="#89755e", primary={"c": "#352c25", "root": ["#e0c552", .34], "edge": ["#e0c62f", .3]}, secondary={"c": "#352c25", "root": ["#e0c552", .3], "edge": ["#dcc23c", .3]}, primary_under={"c": "#8a7f6e", "root": ["#e6d071", .4]},
           tertial={"c": "#372e27", "edge": ["#d8c9ac", .24], "rim": ["#d8c9ac", .18]}, greater={"c": "#3d332a", "tip": ["#e2d5bd", .14]}, median={"c": "#43382e", "tip": ["#ded0b6", .18]}, scapular={"c": "#89755e", "bands": [], "shaft": "#4d4036"}, lesser={"c": "#6f5d48", "edge": ["#b5a48b", .5]}, tail_mid={"c": "#352c25", "root": ["#ddc24e", .5], "edge": ["#e0c62f", .24]}, tail_outer={"c": "#352c25", "root": ["#ddc24e", .5], "edge": ["#e0c62f", .24]}),
    bill={"c": "#7d766d"}, legs={"c": "#54473f"})

_bird("acanthis flammea", [
    {"c": "#9b7d61"}, body("#95765a", "mantle", .1, streak=["#4a3829", .36]), body("#b39479", "rump", .2, streak=["#6b5947", .26]), body("#eadcce", "under", .1, .07, plain=True), body("#d9998f", [[-.5, .5], [.1, .5], [.24, .36], [.2, -.3], [-.5, -.3]], .2, .1), body("#cdb094", "flank", .1, .08, streak=["#6b5845", .3]),
    head("#9d7c62", "all", .1, plain=True, streak=["#6a5848", .26]), head("#b99a80", "cheek", .16, plain=True), head("#dba89b", "front", .12, plain=True), head("#b23a3e", [[1.3, .34], [.86, .38], [.5, .5], [.1, .66], [-.1, 1.6], [1.2, 1.5]], .04, plain=True), head("#2a2221", [[1.5, -.06], [1, -.14], [.84, -.34], [.72, -.66], [1.5, -.72]], .05, plain=True), head("#3a2f2b", "lores", .05, plain=True)],
    quills("#4a3b30", ["#cdbfa9", .16], cover="#544335", scap="#8d6f55", tertial={"c": "#483a2f", "edge": ["#dccfba", .22], "rim": ["#dccfba", .18], "tip": ["#dccfba", .05]}, greater={"c": "#544335", "tip": ["#e9dfcf", .16]}, median={"c": "#5b493a", "tip": ["#dccdb7", .16]}, lesser={"c": "#7e634c", "edge": ["#b9a68f", .5]}, tail={"c": "#493b31", "edge": ["#d2c5b0", .16]}),
    bill={"c": "#d4b260", "tip": ["#6a563a", .8]}, legs={"c": "#3b302b"})

_bird("melospiza melodia", [
    {"c": "#98846c"}, body("#9d8a72", "mantle", .1, streak=["#2c1f18", .44]), body("#a08c74", "rump", .2, streak=["#6b4d38", .26]), body("#f0e9dd", "under", .08, .06, plain=True), body("#ece2d2", [[-.5, .6], [.3, .54], [.44, .2], [.42, -.3], [-.5, -.3]], .08, .06, streak=["#57372a", .36]), body("#d6c2a8", "flank", .1, .08, streak=["#654430", .36]),
    body("#553627", [[.12, .1], [.26, .1], [.28, -.2], [.1, -.2]], .05, .08, plain=True),
    head("#a39988", "all", .1, plain=True, streak=["#5a4636", .2]), head("#76492f", "crown", .05, plain=True, streak=["#3a241a", .34]), head("#aca392", [[1.3, 1.5], [1.1, .72], [.6, .92], [0, .98], [-.9, .76], [-1.6, .3], [-1.9, .6], [-.9, 1.4]], .05, plain=True, streak=["#6d5a48", .16]), head("#b9b1a2", "brow", .05, plain=True), head("#63402c", "eyeline", .04, plain=True), head("#9f9482", "cheek", .08, plain=True),
    head("#ece4d6", "throat", .05, plain=True), head("#4e3326", "malar", .04, .03, plain=True), head("#e4dac8", [[.95, -.16], [.5, -.26], [.0, -.52], [-.3, -.9], [-.16, -1.0], [.2, -.66], [.6, -.38]], .04, .02, plain=True)],
    quills("#54392a", ["#a87c5a", .24], cover="#664733", scap="#8d745a", secondary={"c": "#6a4b36", "edge": ["#a97a55", .36]}, tertial={"c": "#3f2e24", "edge": ["#a97c58", .3], "rim": ["#cdb89b", .2], "tip": ["#d8c5a8", .05]}, greater={"c": "#5b4131", "edge": ["#a87a56", .36], "tip": ["#d2bd9e", .1]}, median={"c": "#5b4131", "edge": ["#a17a5a", .24], "tip": ["#cdb698", .14]},
           scapular={"c": "#33241c", "edge": ["#b09a7e", .46], "rim": ["#a07a5a", .4]}, lesser={"c": "#85603f", "edge": ["#a9896c", .5]}, tail={"c": "#54392a", "edge": ["#8a6042", .5], "rim": ["#8a6042", .42]}, tail_mid={"c": "#54392a", "edge": ["#8a6042", .5], "rim": ["#8a6042", .36]}, tail_outer={"c": "#6b4b36", "edge": ["#8a6042", .4]}),
    bill={"c": "#6c655f", "low": "#a29388"}, eye={"lid": "#8a8072"}, legs={"c": "#c39a82"})

_bird("junco hyemalis", [
    {"c": "#86705f"}, body("#826b5c", "mantle", .1, streak=["#6b5140", .2, .6]), body("#85807b", "rump", .14, plain=True), body("#f3f0ea", "under", .06, .05, plain=True), body("#b99c8b", [[.08, .6], [.5, .5], [.95, .44], [.95, .14], [.6, .16], [.34, .26], [.1, .4]], .1, .07, plain=True), body("#43434a", [[-1.5, 1.3], [-.04, 1.3], [.02, .8], [.1, .5], [.17, .2], [.17, -.3], [-1.5, -.3]], .03, .04, plain=True),
    head("#43434a", "all", .05, plain=True), head("#36363c", "lores", .1, plain=True)],
    quills("#4d4642", ["#8f857c", .2], cover="#63574f", small="#706258", scap="#826b5c", tertial={"c": "#5b4f47", "edge": ["#a08670", .26]}, tails="#37353a", tail_outer={"c": "#f3f1ec"}, tail_outer_under={"c": "#f3f1ec"}, tail_under={"c": "#6b6a6f"}),
    bill={"c": "#d9a8a2", "tip": ["#9c7f78", .86]}, legs={"c": "#a98a7c"}, grain=.15)

_bird("pipilo maculatus", [
    {"c": "#1f1e25"}, body("#bb6c3c", [[.02, .6], [1, .56], [1, .1], [.5, .08], [.16, .16]], .05, .05), body("#f3f0e9", [[.04, .22], [.16, .17], [.5, .09], [.84, .1], [.84, -.3], [.04, -.3]], .05), body("#c98754", "vent", .1),
    body("#1e1d25", [[-1.5, 1.3], [-.02, 1.3], [.02, .8], [.08, .4], [.1, -.3], [-1.5, -.3]], .03, .04)],
    quills("#242326", ["#8c857c", .1], cover="#1f1e25", tertial={"c": "#1f1e25", "rim": ["#f0ede5", .2], "tip": ["#f0ede5", .08]}, greater={"c": "#1f1e25", "spots": ["#f2efe7", 2, .5, -.3]}, median={"c": "#1f1e25", "tip": ["#f2efe7", .2]}, scapular={"c": "#1f1e25", "spots": ["#f2efe7", 1, .6, -.24]}, primary={"c": "#262528", "root": ["#efece4", .24], "edge": ["#a8a198", .1]},
           tail_outer={"c": "#1f1e25", "tip": ["#f2efe7", .3]}, tail_outer_under={"c": "#39383b", "tip": ["#f2efe7", .32]}, tail_under={"c": "#39383b", "tip": ["#f2efe7", .2]}),
    bill={"c": "#2a292c"}, eye={"iris": "#b5301f", "pupil": .5, "lid": "#151417"}, legs={"c": "#b08a76"}, grain=.15)

_bird("haemorhous purpureus", [
    {"c": "#7d4450"}, body("#7b4049", "mantle", .14, streak=["#3f2428", .4]), body("#a8446a", "rump", .2, plain=True), body("#eadadd", "under", .12, .08, plain=True), body("#b85a80", [[-1, .62], [.2, .6], [.46, .46], [.4, .14], [.3, -.3], [-1, -.3]], .16, .12, plain=True), body("#d3a0b0", "flank", .16, .1, plain=True, streak=["#8a4a5c", .22]),
    head("#9b2f50", "all", .1, plain=True), head("#912746", "crown", .14, plain=True), head("#7a2440", "cheek", .16, plain=True), head("#b04f70", "brow", .1, plain=True), head("#ac4268", "throat", .14, plain=True)],
    quills("#452f2e", ["#96545c", .2], cover="#54353a", small="#7d4650", scap="#74404a", greater={"c": "#4c3336", "edge": ["#93505c", .3], "tip": ["#b57c88", .14]}, median={"c": "#57373c", "tip": ["#b47b86", .22]}, tertial={"c": "#432d2d", "edge": ["#96545c", .26]}),
    bill={"c": "#9a8b82", "low": "#bfae9f"}, legs={"c": "#7a5f55"}, grain=.17)

_bird("haemorhous mexicanus", [
    {"c": "#98805f"}, body("#987f5f", "mantle", .1, streak=["#4b3a2a", .36]), body("#a08a6d", "rump", .2, streak=["#5f4d3b", .26]), body("#dccfb8", "under", .12, .08, plain=True, streak=["#5c4734", .4]), body("#ece5da", "vent", .1, plain=True, streak=["#7f6a54", .24]),
    head("#a38a68", "all", .1, plain=True, streak=["#57442f", .32]), head("#957c5c", "cheek", .16, plain=True, streak=["#6b553d", .24]), head("#cdbb9f", "throat", .14, plain=True, streak=["#6b553f", .3])],
    quills("#453729", ["#b09a78", .16], cover="#57462f", scap="#8d7553", tertial={"c": "#43352a", "edge": ["#c9b594", .2]}, greater={"c": "#4f3f2f", "tip": ["#d8ccba", .12]}, median={"c": "#5b4a37", "tip": ["#d2c5b2", .14]}, lesser={"c": "#7e6849", "edge": ["#a08a69", .4]}),
    bill={"c": "#8a7c70", "low": "#a89d90"}, legs={"c": "#6b584e"})

_bird("pinicola enucleator", [
    {"c": "#98605b", "each": {"edge": ["#b06a64", .4, .9]}}, body("#8b5b57", "mantle", .16, .1, edge=["#ab625c", .36, .9]), body("#a4a19f", [[.0, .8], [.3, .66], [.74, .68], [.74, 1.3], [.0, 1.3]], .24, .2, k=.6), body("#b0605a", "rump", .14, plain=True), body("#a5675f", "under", .14, .1, plain=True, edge=["#b8736b", .5, .9]), body("#96958f", [[.34, .52], [.8, .46], [1.3, .5], [1.3, -.3], [.5, -.3], [.4, .2]], .18, .16, plain=True),
    head("#a3544e", "all", .1, plain=True, edge=["#bd6a63", .4, .8]), head("#3f3331", "lores", .14, plain=True), head("#6f4441", [[.5, .02], [0, -.04], [-.4, -.12], [-.3, .2], [.1, .3], [.5, .3]], .14, plain=True)],
    quills("#3c3833", ["#c9bfb2", .1], cover="#423d38", small="#8b6662", scap="#8f625d", tertial={"c": "#3c3833", "edge": ["#e6dccb", .24], "rim": ["#e6dccb", .16]}, secondary={"c": "#3c3833", "edge": ["#d8cdbc", .2]}, greater={"c": "#423d38", "edge": ["#d8cdbc", .16], "tip": ["#ece5d8", .2]}, median={"c": "#4a4540", "tip": ["#ece5d8", .3]}),
    bill={"c": "#2c2a2c"}, legs={"c": "#3a3334"}, grain=.22)

_bird("loxia leucoptera", [
    {"c": "#b0413f"}, body("#a63a39", "mantle", .16, .1), body("#c05049", "rump", .14), body("#b94a46", "under", .12, .1), body("#b9a9a6", "flank", .16, .12, streak=["#6b5a58", .3]), body("#ece6e0", [[.7, .44], [1.3, .5], [1.3, -.3], [.66, -.3]], .1, .1, streak=["#5a4c4a", .24]),
    head("#b6413d", "all", .1), head("#5c3338", [[.4, .0], [0, -.06], [-.6, -.26], [-.9, -.5], [-.7, -.6], [-.1, -.36], [.4, -.2]], .1), head("#4a3034", "lores", .12)],
    quills("#201f22", cover="#201f22", small="#232124", scap="#2b2224", tertial={"c": "#201f22", "edge": ["#f3f1ec", .16], "rim": ["#f3f1ec", .16], "tip": ["#f3f1ec", .12]}, greater={"c": "#201f22", "tip": ["#f5f3ee", .38]}, median={"c": "#201f22", "tip": ["#f5f3ee", .56]}, tail_outer={"c": "#232225", "edge": ["#8a6668", .1]}),
    bill={"c": "#5b5352", "low": "#7a706c"}, legs={"c": "#4a3d3a"}, grain=.17)

_bird("loxia curvirostra", [
    {"c": "#a88647"}, body("#8b7546", "mantle", .16, .1, edge=["#b3954f", .24, .6]), body("#c19a42", "rump", .14, plain=True), body("#bd933f", "under", .12, .1, plain=True), body("#a38f68", "flank", .18, .12, plain=True), body("#cbc6b6", "vent", .12, plain=True, streak=["#857c68", .24]),
    head("#ab8845", "all", .1, plain=True), head("#c0933c", "crown", .16, plain=True), head("#85704a", "cheek", .16, plain=True), head("#b8964f", "throat", .16, plain=True)],
    quills("#3b342b", ["#84714a", .12], cover="#423a2f", small="#7f6a42", scap="#7d6841", greater={"c": "#423a2f", "edge": ["#84714a", .16]}, median={"c": "#4a4133", "edge": ["#8d7a4e", .2]}),
    bill={"c": "#4f4743", "low": "#6a615a"}, legs={"c": "#5b4c43"}, grain=.18)

_bird("pheucticus melanocephalus", [
    {"c": "#c67c3c"}, body("#211e1f", "mantle", .08, .07, edge=["#8d6238", .2, .6]), body("#c67c3c", [[-.14, .9], [.05, .9], [.06, .6], [-.12, .6]], .05, .06, plain=True), body("#cc843f", "rump", .1, plain=True), body("#cb7c38", "under", .08, .06, plain=True), body("#ecc95c", [[.34, .24], [.6, .2], [.9, .2], [.9, -.3], [.3, -.3]], .1, .08, plain=True), body("#f0dfb4", "vent", .1, plain=True),
    head("#1f1d1f", [[1.5, -.1], [.9, -.14], [.66, -.34], [.3, -.6], [-.2, -.78], [-.7, -.72], [-1, -.3], [-1.3, .1], [-1, 1.7], [1.5, 1.6]], .03, .04, plain=True), head("#1f1d1f", [[1.5, -.1], [.9, -.14], [.7, -.5], [1.5, -.6]], .04, plain=True)],
    quills("#232124", cover="#211f22", scap="#242021", primary={"c": "#232124", "root": ["#f3f0e9", .36]}, primary_under={"c": "#55524f", "root": ["#e9cf7a", .4]}, secondary={"c": "#232124", "tip": ["#f0ede5", .06]}, tertial={"c": "#232124", "rim": ["#efece4", .14], "tip": ["#efece4", .09]}, greater={"c": "#211f22", "tip": ["#f2efe8", .16]}, median={"c": "#211f22", "tip": ["#f4f1ea", .5]}, under_covert={"c": "#ecc95c"},
           tail_mid={"c": "#232124", "inner": "#232124"}, tail_outer={"c": "#232124", "tip": ["#f2efe8", .28]}, tail_outer_under={"c": "#45423f", "inner": "#f2efe8"}),
    bill={"c": "#8b8c90", "low": "#c4c1ba"}, legs={"c": "#857f78"}, grain=.16)

_bird("piranga ludoviciana", [
    {"c": "#eac53c"}, body("#201f22", "mantle", .05, .05), body("#ecc840", [[-.3, 1.3], [-.02, 1.3], [.02, .5], [-.3, .5]], .08), body("#ecc840", "rump", .06), body("#ecc940", "under", .06), body("#eed25c", "vent", .1),
    head("#d9582e", "all", .25, .16), head("#dc9a38", [[-.5, 1.6], [-.7, .2], [-.8, -.5], [-.2, -.95], [.5, -1.2], [.5, -2], [-3, -2], [-3, 1.6]], .3, .1), head("#cf4428", "forecrown", .2, .08)],
    quills("#26252a", ["#8f8c78", .1], cover="#201f24", small="#201f22", scap="#201f22", tertial={"c": "#26252a", "tip": ["#e9e4c8", .08]}, greater={"c": "#201f24", "tip": ["#f0ead0", .18]}, median={"c": "#201f24", "tip": ["#ecc93e", .5]}, under_covert={"c": "#e9cf62"}),
    bill={"c": "#b89a62", "low": "#d2b67c"}, legs={"c": "#85848a"}, grain=.14)

_bird("agelaius phoeniceus", [
    {"c": "#4a3c31"}, body("#43362c", "mantle", .1, edge=["#a48a68", .2, .9]), body("#4c3e33", "rump", .14, edge=["#8a745c", .2, .6]), body("#dccdb7", "under", .08, .06, plain=True, streak=["#463930", .5]), body("#8a7865", "vent", .14, plain=True, streak=["#43372e", .5]),
    head("#43352a", "crown", .08, plain=True, streak=["#372c25", .3]), head("#dcc2a0", "brow", .05, plain=True), head("#5b4a3c", "eyeline", .05, plain=True), head("#8d765d", "cheek", .08, plain=True, streak=["#54443a", .3]), head("#e3c09a", "throat", .08, plain=True), head("#56463a", "malar", .05, plain=True), head("#dcc4a4", [[.95, -.16], [.5, -.24], [.0, -.5], [-.34, -.9], [-.2, -1.0], [.2, -.66], [.6, -.36]], .05, .02, plain=True), head("#5d4c3d", "nape", .1, streak=["#3f332b", .36])],
    quills("#382d25", ["#9c7a58", .16], cover="#3f332a", scap="#43362c", secondary={"c": "#382d25", "edge": ["#a98562", .22]}, tertial={"c": "#372c25", "edge": ["#b8946e", .24], "rim": ["#b8946e", .2], "tip": ["#b8946e", .05]}, greater={"c": "#3c3027", "edge": ["#b08c68", .24], "tip": ["#cbb394", .1]}, median={"c": "#3c3027", "tip": ["#d2bda0", .2]}, scapular={"c": "#3c3027", "edge": ["#a98e6d", .22], "rim": ["#a98e6d", .2]}, lesser={"c": "#6a4a36", "edge": ["#a3805d", .5]}, tails="#352b24"),
    bill={"c": "#514840", "low": "#7d6f62"}, legs={"c": "#3b332e"})

# ── warblers, vireos, the oriole
_bird("setophaga petechia", [
    {"c": "#d2bf35"}, body("#a59c37", "mantle", .2, .1, edge=["#bdb23e", .3, .6]), body("#c6b83a", "rump", .2), body("#efcf38", "under", .1), body("#efcf38", [[-.3, .5], [.3, .5], [.62, .42], [.62, -.3], [-.3, -.3]], .06, .06, streak=["#a85a2e", .26]),
    head("#edcc36", "all", .1, plain=True), head("#b9ab38", "nape", .2, plain=True)],
    quills("#3d3b2a", ["#dcc63c", .26], cover="#4b482c", small="#a39a38", scap="#a59c37", pale="#e8d870", tertial={"c": "#393728", "edge": ["#e2cd40", .3], "rim": ["#e2cd40", .22], "tip": ["#e2cd40", .05]}, greater={"c": "#3f3d2a", "edge": ["#dcc63c", .3], "tip": ["#e8d548", .16]}, median={"c": "#45422b", "tip": ["#e8d548", .3]},
           tail={"c": "#4a4630", "edge": ["#dcc94e", .2]}, tail_mid={"c": "#4a4630", "inner": "#ecd452"}, tail_outer={"c": "#4a4630", "inner": "#ecd452"}, tail_under={"c": "#e9d350", "tip": ["#b0a448", .1]}, tail_outer_under={"c": "#e9d350", "tip": ["#b0a448", .1]}),
    bill={"c": "#4f4e4c"}, eye={"lid": "#c9b53c", "lid_wide": .1}, legs={"c": "#a98d62"}, grain=.13)

_bird("setophaga coronata", [
    {"c": "#6a7485"}, body("#68728a", "mantle", .1, streak=["#22242a", .3]), body("#eecb37", "rump", .05), body("#f4f2ed", "under", .07, .05), body("#d8d9d8", [[-.05, .6], [.26, .56], [.32, .3], [.26, -.3], [.0, -.3]], .08, .1, streak=["#1a1b21", .95]), body("#f2cb1c", [[.02, .66], [.16, .66], [.34, .5], [.4, .3], [.2, .26], [.06, .42]], .04, .04, plain=True), body("#f1efea", "flank", .12, .1, k=.6, streak=["#2a2b31", .36]),
    head("#68728a", "all", .05, plain=True), head("#eecb37", [[.5, .95], [0, 1.0], [-.5, .84], [-.4, 1.6], [.5, 1.6]], .05, plain=True), head("#1d1e23", [[1.5, .2], [.5, .26], [-.2, .14], [-.75, -.1], [-.9, -.44], [-.5, -.66], [.1, -.52], [.6, -.2], [1.5, -.12]], .03, plain=True), head("#d8d9d8", [[1.8, -1.2], [.5, -1.2], [.1, -1.05], [-.4, -1.2], [-.7, -1.6], [-.5, -2.3], [1.8, -2.3]], .05, .06, plain=True, streak=["#1a1b21", .95]), head("#f3f1ec", [[1.6, -.1], [.95, -.2], [.55, -.48], [.25, -.8], [.1, -1.16], [.45, -1.36], [1.8, -1.36]], .03, plain=True), head("#f3f1ec", [[.5, -.46], [.05, -.68], [-.45, -.8], [-1, -.64], [-.9, -.98], [0, -1.16], [.4, -1.1]], .05, plain=True),
    head("#f2f0ea", [[.62, .34], [.3, .44], [-.1, .38], [-.4, .24], [-.1, .28], [.3, .32]], .02, .01, plain=True)],
    quills("#3a3e48", ["#8d95a6", .2], cover="#3e434e", small="#68728a", scap="#68728a", tertial={"c": "#41454c", "edge": ["#b9bfc4", .24]}, greater={"c": "#454a52", "tip": ["#f2f0ea", .2]}, median={"c": "#454a52", "tip": ["#f2f0ea", .32]}, scapular={"c": "#68728a", "bands": [], "shaft": "#22242a"}, tails="#3a3e45", tail_mid={"c": "#3a3e45", "edge": ["#8d95a6", .14]},
           tail_outer={"c": "#3a3e45", "inner": "#f0eee8"}, tail_outer_under={"c": "#f0eee8", "tip": ["#4a4e55", .2]}, tail_under={"c": "#5d6168"}),
    bill={"c": "#222226"}, eye={"lid": "#f0eee8", "lid_wide": .06}, legs={"c": "#2c2a2c"}, grain=.15)

_bird("vireo gilvus", [
    {"c": "#8a8870"}, body("#88866d", "mantle", .1), body("#949270", "rump", .2), body("#f0ecdf", "under", .12, .06), body("#dcd8a8", "flank", .2, .1),
    head("#8a897a", "all", .1), head("#807f74", "crown", .1), head("#ece7d9", "brow", .1, .04), head("#a09f8e", [[1.05, -.04], [.5, .0], [-.2, -.06], [-.9, -.24], [-.8, .0], [-.1, .14], [.5, .16], [1.05, .1]], .08), head("#d6d1bd", "cheek", .16), head("#f0ebde", "front", .14)],
    quills("#64634f", ["#a5a488", .22], cover="#74735d", scap="#88866d", tertial={"c": "#64634f", "edge": ["#adac90", .26]}, greater={"c": "#6f6e58", "edge": ["#a5a488", .2]}, pale="#e2dfcc"),
    bill={"c": "#7c7d80", "low": "#a5a2a0"}, legs={"c": "#7a8490"}, grain=.13)

_bird("vireo olivaceus", [
    {"c": "#7c7f49"}, body("#7a7d47", "mantle", .1), body("#84884c", "rump", .2), body("#f4f2ea", "under", .08, .05), body("#dfe0ae", "flank", .2, .1), body("#e9e6a8", "vent", .14),
    head("#82845a", "all", .1), head("#868690", "crown", .05), head("#3f4246", [[1.06, .4], [.6, .6], [.1, .66], [-.5, .56], [-1.1, .28], [-1.1, .18], [-.5, .42], [.1, .52], [.6, .46], [1.06, .28]], .025, .02), head("#f2efe6", "brow", .04, .03), head("#4d5050", "eyeline", .04, .02), head("#b3b19b", [[1.4, -.04], [.5, -.02], [-.4, -.1], [-.95, -.36], [-1, -.72], [-.5, -1.1], [.1, -1.05], [.6, -.5], [1.4, -.3]], .14), head("#f4f1e9", "front", .1)],
    quills("#55583a", ["#8f9350", .28], cover="#6b6e42", scap="#7a7d47", tertial={"c": "#55583a", "edge": ["#959a56", .3]}, greater={"c": "#636640", "edge": ["#8f9350", .28]}, pale="#e6e6cc"),
    bill={"c": "#5d6167", "low": "#8b9096"}, eye={"iris": "#9c2f24", "pupil": .5}, legs={"c": "#778795"}, grain=.14)

_bird("icterus galbula", [
    {"c": "#1e1d20"}, body("#e67c20", "rump", .06), body("#e97f22", "under", .05, .05), body("#ea8e32", "vent", .2), body("#1e1d20", [[-1.5, .74], [-.1, .7], [-.02, .4], [.04, .1], [.04, -.3], [-1.5, -.3]], .03, .04),
    head("#1c1b1e", "all", .05)],
    quills("#242328", ["#f0ede6", .14], cover="#201f23", small="#e67c20", scap="#1e1d20", tertial={"c": "#242328", "edge": ["#f2efe8", .22], "rim": ["#f2efe8", .14]}, greater={"c": "#201f23", "tip": ["#f4f1ea", .22], "edge": ["#f0ede6", .12]}, median={"c": "#e67c20"}, lesser={"c": "#e67c20"}, under_covert={"c": "#ee963a"},
           tail={"c": "#1e1d20"}, tail_mid={"c": "#1e1d20", "bands": [["#e67c20", .6, 1.1]]}, tail_outer={"c": "#e67c20", "root": ["#1e1d20", .3]}, tail_under={"c": "#f0a040", "root": ["#3a3434", .3]}, tail_outer_under={"c": "#f0a040", "root": ["#3a3434", .26]}),
    bill={"c": "#8895a3", "tip": ["#4e565f", .7]}, legs={"c": "#7b8794"}, grain=.14)

# ── thrushes and their like
_bird("turdus migratorius", [
    {"c": "#6e6363"}, body("#6b6060", "mantle", .1), body("#7b7070", "rump", .1), body("#d26c2c", "under", .05, .05, edge=["#e5a06c", .16, .5]), body("#f0ede5", "vent", .08, plain=True),
    head("#454346", "all", .1), head("#3a383b", "crown", .1), head("#ece9e1", "throat", .03, .03, streak=["#2f2d30", .4]), head("#353336", [[1.1, .1], [.6, .2], [.34, .1], [.5, -.3], [1.0, -.3]], .1)],
    quills("#4b4241", ["#988d89", .18], cover="#665b5b", small="#6e6363", scap="#6b6060", under_covert={"c": "#d26c2c"}, greater={"c": "#5d5353", "edge": ["#998e8a", .22]}, tertial={"c": "#4b4241", "edge": ["#9f948f", .24]}, tails="#3f3838", tail_outer={"c": "#413e3e", "tip": ["#e6e3db", .07]}, tail_outer_under={"c": "#6d6967", "tip": ["#e9e6de", .09]}),
    bill={"c": "#deb03e", "tip": ["#54452c", .86]}, eye={"lid": "#eceae4", "lid_wide": .2}, legs={"c": "#6b5f52"}, grain=.16)

_bird("dumetella carolinensis", [
    {"c": "#75777f"}, body("#6d6f77", "mantle", .1), body("#85878f", "under", .16), body("#7f4736", "vent", .07),
    head("#797b83", "all", .1), head("#2b2b2f", [[1.3, .28], [.7, .36], [.3, .46], [-.3, .44], [-.9, .26], [-1.3, .04], [-1.5, .7], [-.8, 1.7], [1.3, 1.6]], .05)],
    quills("#585a61", ["#85888e", .2], cover="#62646b", scap="#6d6f77", tails="#35363a"),
    bill={"c": "#232225"}, legs={"c": "#3a3637"}, grain=.14)

_bird("toxostoma rufum", [
    {"c": "#925d40"}, body("#8f583a", "mantle", .1), body("#96603f", "rump", .1), body("#f2e8d6", "under", .07, .05), body("#f0e4cf", [[-.05, .54], [.4, .52], [.8, .44], [.8, .17], [.55, .13], [.44, -.1], [.4, -.3], [-.4, -.3], [-.3, .3]], .1, .06, spot=["#33261f", .5, .62, .3]), body("#eedfc6", "vent", .1),
    head("#8d5f46", "all", .1, plain=True), head("#8f857a", "cheek", .18, plain=True, streak=["#6f6459", .2]), head("#8f857a", "lores", .14, plain=True), head("#efe6d6", [[1.6, -.1], [.95, -.2], [.55, -.48], [.25, -.9], [.1, -1.3], [.1, -1.65], [2, -1.55]], .1, .08, plain=True), head("#efe6d6", "malar", .06, .04, plain=True, streak=["#4a382e", .34])],
    quills("#6f4530", ["#9a6244", .3], cover="#875238", scap="#8f583a", secondary={"c": "#7a4a32", "edge": ["#9a6040", .4]}, tertial={"c": "#814e34", "edge": ["#9c6343", .2]}, greater={"c": "#845037", "bands": [["#2f241e", .76, .87]], "tip": ["#f2ead9", .13]}, median={"c": "#845037", "bands": [["#2f241e", .7, .83]], "tip": ["#f2ead9", .17]}, tails="#8c5538", tail_outer={"c": "#8c5538", "tip": ["#cda079", .08]}, tail_under={"c": "#c69a72"}),
    bill={"c": "#3f3a37", "low": "#857669"}, eye={"iris": "#e2b030", "pupil": .46, "lid": "#8a6a50"}, legs={"c": "#a38a72"}, grain=.17)

_bird("tyrannus tyrannus", [
    {"c": "#4b4f55"}, body("#4d5157", "mantle", .1), body("#3a3c41", "rump", .1), body("#f5f4f0", "under", .05, .04), body("#d9dadb", [[-.1, .56], [.1, .54], [.24, .44], [.22, .2], [-.1, .24]], .12, .08),
    head("#232428", [[1.5, -.16], [.9, -.14], [.4, -.24], [-.1, -.34], [-.6, -.52], [-1.1, -.9], [-1.9, -.8], [-2.4, .4], [-1, 1.8], [1.5, 1.8]], .04), head("#3b3e43", "nape", .2), head("#f5f4f0", "throat", .04)],
    quills("#3c3e43", ["#e0dfda", .14], cover="#414449", scap="#4d5157", secondary={"c": "#3c3e43", "edge": ["#ecebe6", .22]}, tertial={"c": "#3c3e43", "edge": ["#ecebe6", .24], "rim": ["#ecebe6", .16]}, greater={"c": "#414449", "edge": ["#dcdbd6", .2], "tip": ["#e4e3de", .08]}, median={"c": "#43464b", "tip": ["#cfcecb", .12]}, tails="#1d1e21",
           **{k: {"c": "#1e1f22", "tip": ["#f5f4f0", .12]} for k in ("tail", "tail_mid", "tail_outer")}, **{k: {"c": "#3b3d41", "tip": ["#f5f4f0", .13]} for k in ("tail_under", "tail_outer_under")}),
    bill={"c": "#1b1b1d"}, legs={"c": "#1f1e20"}, grain=.14)

# ── jays, the grackle, the dove
_bird("cyanocitta cristata", [
    {"c": "#5a6ca0"}, body("#596a9e", "mantle", .1), body("#4f72b4", "rump", .14), body("#c8c2c0", "under", .08, .05), body("#aea7a8", "flank", .2, .12), body("#f2f1ee", "vent", .1),
    head("#5063a0", "crown", .05), head("#5063a0", "nape", .1), head("#dedbdd", [[1.5, .1], [.7, .2], [.3, .3], [-.3, .24], [-.8, .0], [-.96, -.5], [-.6, -1.2], [1.5, -1.6]], .05), head("#1d1e26", [[-.84, .5], [-.88, 0], [-1, -.6], [-.84, -1.2], [-.42, -1.56], [.2, -1.76], [1.2, -1.8], [1.2, -2.06], [.2, -2.04], [-.56, -1.8], [-1.08, -1.34], [-1.26, -.6], [-1.16, .0], [-1.06, .6]], .03, .03), head("#1d1e26", [[1.3, .1], [.86, .12], [.62, .22], [.66, .38], [.9, .34], [1.3, .36]], .03), head("#2c2f3c", [[.5, .1], [.1, .1], [-.3, .0], [-.3, .08], [.1, .2], [.5, .2]], .04, .01)],
    quills("#2f66b0", cover="#2f66b0", small="#5370ae", scap="#596a9e", primary={"c": "#386fb6", "inner": "#33353d", "shaft": "#1d1e26"}, secondary={"c": "#2c6ab8", "inner": "#2f3340", "bars": ["#1a1c26", 9, .24], "tip": ["#f4f3f0", .1]}, tertial={"c": "#2c6ab8", "bars": ["#1a1c26", 9, .24], "tip": ["#f4f3f0", .1]}, primary_under={"c": "#8b8d95"}, secondary_under={"c": "#8b8d95", "tip": ["#f0efec", .1]},
           greater={"c": "#2c6ab8", "bars": ["#1a1c26", 6, .26], "tip": ["#f4f3f0", .16]}, median={"c": "#4470b2"}, lesser={"c": "#5370ae"}, tail={"c": "#2f72bc", "bars": ["#1a1c26", 13, .24, .1, .95]}, tail_mid={"c": "#2f72bc", "bars": ["#1a1c26", 13, .24, .1, .84], "tip": ["#f4f3f0", .1]}, tail_outer={"c": "#2f72bc", "bars": ["#1a1c26", 13, .24, .1, .76], "tip": ["#f4f3f0", .2]},
           tail_under={"c": "#85899a", "tip": ["#f4f3f0", .1]}, tail_outer_under={"c": "#85899a", "tip": ["#f4f3f0", .22]}),
    bill={"c": "#232326"}, legs={"c": "#3a393c"}, grain=.15)

_bird("perisoreus canadensis", [
    {"c": "#6f7277"}, body("#6a6d72", "mantle", .14, .08), body("#b5b2ad", "under", .16, .1), body("#c9c6c0", "breast", .2, .12), body("#b9b6b0", "vent", .1), body("#eceae4", [[-.4, 1.3], [-.14, 1.3], [-.1, .7], [-.1, .4], [-.4, .5]], .1, .08),
    head("#efede8", "all", .08), head("#4a4c51", [[.3, 1.6], [.24, .74], [.0, .52], [-.4, .4], [-.9, .12], [-1.3, -.14], [-1.7, .2], [-1.4, 1.5]], .07, .05), head("#85878a", [[.42, .14], [.1, .16], [-.3, .06], [-.8, -.1], [-.8, .16], [-.2, .36], [.3, .34]], .1)],
    quills("#53565b", ["#a5a7aa", .14], cover="#5e6166", scap="#6a6d72", secondary={"c": "#53565b", "edge": ["#a5a7aa", .14], "tip": ["#dcdad5", .05]}, tertial={"c": "#55585d", "tip": ["#dcdad5", .07]}, greater={"c": "#5c5f64", "tip": ["#b5b5b4", .06]}, **{k: {"c": "#53565b", "tip": ["#e4e2dd", .09]} for k in ("tail", "tail_mid", "tail_outer")}, **{k: {"c": "#94959a", "tip": ["#e9e7e2", .1]} for k in ("tail_under", "tail_outer_under")}),
    bill={"c": "#232325"}, legs={"c": "#29282a"}, grain=.15)

_bird("quiscalus quiscula", [
    {"c": "#1c1a29", "shine": [.45, .22]}, body("#3a2c3c", "mantle", .2, .1, shine=[.42, .24]), body("#1f4a55", [[-.3, 1.3], [.12, 1.3], [.2, .5], [.1, .3], [-.3, .3]], .14, .12, shine=[.4, .28]), body("#232a55", [[-1.5, 1.3], [-.04, 1.3], [.04, .5], [.2, .1], [.2, -.3], [-1.5, -.3]], .12, .1, shine=[.42, .26]), body("#16151d", "belly", .2, shine=[.5, .18]), body("#141319", "vent", .2, shine=[.5, .18]),
    head("#272a66", "all", .2, shine=[.4, .3]), head("#14141b", [[1.3, .34], [.6, .5], [-.1, .36], [-.4, -.1], [-.1, -.5], [.6, -.6], [1.3, -.4]], .18, .05, shine=[.5, .26])],
    quills("#17161f", ["#2a2a48", .2], cover="#262250", small="#2a3460", scap="#33273c", tails="#15151d", secondary={"c": "#1e1b31", "edge": ["#33305a", .3]}, tertial={"c": "#241f36", "edge": ["#3b3350", .2]}, greater={"c": "#262148", "edge": ["#383366", .3]}, tail={"c": "#17171f", "edge": ["#24283c", .3]}),
    bill={"c": "#1e1d20"}, eye={"iris": "#ece08c", "pupil": .42, "lid": "#16151a"}, legs={"c": "#211f21"}, wing={"shine": [.46, .24]}, tail={"shine": [.44, .24]}, grain=.15)

_bird("zenaida macroura", [
    {"c": "#a3856c"}, body("#8c7769", "mantle", .1), body("#877468", "rump", .14), body("#b9988b", "under", .14, .06), body("#c3a89c", "belly", .2), body("#c4b2a3", "vent", .1), body("#b0809a", [[-.3, .78], [.0, .74], [.02, .5], [-.3, .5]], .08, shine=[.4, .5]),
    head("#b08a6c", "all", .1), head("#a08a78", "crown", .16), head("#cba488", "throat", .2), head("#2c2826", [[-.24, -.5], [-.44, -.46], [-.62, -.6], [-.5, -.72], [-.28, -.66]], .03, .02)],
    quills("#4f4945", ["#a89a8c", .08], cover="#877970", scap="#86766c", secondary={"c": "#756c65", "edge": ["#a1968b", .2]}, tertial={"c": "#86766c", "spots": ["#1d1a1b", 1, .6, -.22]}, greater={"c": "#887a71", "spots": ["#1d1a1b", 1, .62, -.2]}, median={"c": "#877970"}, scapular={"c": "#86766c", "spots": ["#1d1a1b", 1, .6, -.24]}, lesser={"c": "#877970"}, under_covert={"c": "#a8a3a0"},
           tail={"c": "#8a7c70"}, tail_mid={"c": "#8a7f78", "bands": [["#26221f", .6, .72]], "tip": ["#d8d3cc", .24]}, tail_outer={"c": "#8a8580", "bands": [["#26221f", .46, .62]], "tip": ["#efece6", .36]}, tail_under={"c": "#8d857d", "bands": [["#2a2623", .5, .66]], "tip": ["#dedad3", .3]}, tail_outer_under={"c": "#8d857d", "bands": [["#2a2623", .46, .62]], "tip": ["#efece6", .36]}),
    bill={"c": "#2f2b2b"}, eye={"lid": "#8fb0b8", "lid_wide": .26}, legs={"c": "#b8605a", "claw_c": "#2a2524"}, grain=.13)

# ── the two other ptarmigans
_COMB = [[.56, .4], [.46, .64], [.2, .78], [-.14, .68], [-.3, .46], [-.06, .42], [.24, .47], [.46, .38]]
_bird("lagopus muta", [
    {"c": "#57524c", "each": {"bar": ["#211f1d", 1.6, .46, .9], "edge": ["#97907f", .2, .6]}}, body(_WHITE, [[.1, .56], [.5, .58], [.9, .56], [1.3, .5], [1.3, -.3], [.24, -.3], [.14, .2]], .05, .08, plain=True), body("#45413c", "breast", .1, .08, plain=True, bar=["#1f1d1b", 1.6, .4, .8], edge=["#aaa498", .2, .6], spot=["#e6e1d6", .3, .8, .7]), body(_WHITE, [[.3, .46], [.6, .4], [.6, -.3], [.3, -.3]], .06, .1, plain=True),
    head("#4f4a45", "all", .1, plain=True, bar=["#1f1d1b", 1.4, .4, .8], edge=["#b9b3a7", .18, .5], spot=["#ebe7dd", .31, .78, .7]), head("#ded8cc", "chin", .1, plain=True), head("#1e1b1a", "lores", .1, plain=True), head("#d23f2c", _COMB, .02, .01, plain=True)],
    quills(_WHITE, cover=_WHITE, pale="#e6e6e6", primary={"c": _WHITE, "shaft": "#5b5855"}, tertial={"c": "#57524c", "bars": ["#26231f", 7, .4], "edge": ["#a09885", .14]}, scapular={"c": "#57524c", "bars": ["#211f1d", 4, .4], "edge": ["#a09885", .16]}, tail={"c": "#5a4f43", "bars": ["#26211d", 6, .4]}, tail_mid={"c": "#232123", "tip": [_WHITE, .05]}, tail_outer={"c": "#232123", "tip": [_WHITE, .05]}, tail_under={"c": "#2b292b"}, tail_outer_under={"c": "#2b292b"}),
    bill={"c": "#1f1e20"}, eye={"lid": "#463d35"}, legs={"c": "#ece9e3", "claw_c": "#4a4642"}, grain=.24)

_bird("lagopus leucura", [
    {"c": "#85827b", "each": {"bar": ["#35322e", 2.4, .38, .85], "edge": ["#cfcabf", .2, .7]}}, body("#7f7c75", "mantle", .1), body("#95928a", "breast", .12, .1, plain=True, bar=["#352f29", 2.2, .42, .9], edge=["#e0d8c6", .24, .8]), body("#f1eee8", [[.44, .4], [.7, .42], [1.3, .48], [1.3, -.3], [.4, -.3]], .1, .1, plain=True),
    head("#85827c", "all", .1, plain=True, bar=["#38322c", 1.4, .42, .85], edge=["#ddd5c4", .2, .7]), head("#c9bba2", "throat", .14, plain=True, bar=["#6e5f4e", 1.3, .28, .6]), head("#c9523a", _COMB, .02, .01, plain=True)],
    quills(_WHITE, cover="#eceae5", pale="#e6e6e6", tertial={"c": "#7f7c75", "bars": ["#35322e", 11, .34]}, greater={"c": "#87847c", "bars": ["#35322e", 7, .34], "tip": ["#dfd3bb", .1]}, median={"c": "#827f77", "bars": ["#35322e", 5, .36], "tip": ["#d8cbb2", .1]}, scapular={"c": "#7d7a72", "bars": ["#352f29", 8, .38], "edge": ["#c9ba9e", .14]}, lesser={"c": "#827f77", "bar": ["#40362d", .22], "edge": ["#cdbfa4", .4]}, under_covert={"c": "#f0eee9"}, tail={"c": "#8b887f", "bars": ["#4a3f34", 7, .3]}, tail_mid={"c": "#8b887f", "bars": ["#45413b", 7, .3]}, tail_outer={"c": _WHITE}),
    bill={"c": "#272526"}, eye={"lid": "#5b4f42"}, legs={"c": "#ece9e3", "claw_c": "#4a4642"}, grain=.24)


def colours_of(sci: str) -> dict:
    """The bird's bill, eye and legs as far as they are coloured, and its ``paint``."""
    return PLUMAGE[sci]
