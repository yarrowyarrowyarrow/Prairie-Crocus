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
    "brow": [[1.05, .18], [.6, .32], [.2, .36], [-.4, .3], [-1, .04], [-1.35, -.18], [-1.2, .1], [-.5, .52], [.2, .6], [.7, .52], [1.05, .36]],
    "eyeline": [[1.1, -.06], [.6, 0], [.34, .02], [-.2, -.02], [-.8, -.2], [-1.25, -.42], [-1.1, -.16], [-.5, .1], [.1, .2], [.5, .22], [1.1, .1]],
    "mask": [[1.2, .24], [.6, .34], [.1, .3], [-.5, .12], [-1.05, -.14], [-.6, -.22], [0, -.2], [.5, -.22], [1.2, -.2]],
    "cheek": [[.75, -.1], [.2, -.06], [-.4, -.14], [-.95, -.4], [-.95, -.7], [-.5, -.95], [.05, -.85], [.5, -.5]],
    "malar": [[1, -.2], [.6, -.36], [.2, -.66], [-.1, -1.05], [-.25, -1.45], [.1, -1.4], [.35, -1], [.7, -.58], [1.05, -.34]],
    "chin": [[1.6, -.08], [1, -.16], [.75, -.38], [.7, -.8], [1.6, -.8]],
    "throat": [[1.6, -.1], [.95, -.2], [.55, -.48], [.25, -.9], [.05, -1.4], [.5, -1.6], [1.8, -1.6]],
    "bib": [[1.5, -.05], [.95, -.16], [.55, -.42], [.3, -.72], [.12, -1.15], [.22, -1.62], [.9, -2.1], [1.9, -1.7], [1.9, -.05]],
    "lores": [[1.1, .14], [.7, .2], [.42, .16], [.42, -.02], [.7, -.1], [1.1, -.1]],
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


def _mark(on, places, c, where, soft, fray, k, each):
    m: dict = {"on": on, "poly": places[where] if isinstance(where, str) else [list(p) for p in where], "soft": soft, "fray": fray}
    if c:
        m["c"] = c
    if k is not None:
        m["k"] = k
    if each:
        m["each"] = {key: list(v) for key, v in each.items()}
    return m


def head(c, where, soft=.03, fray=.04, k=None, **each):
    """A mark on the head: its colour, its place (a name of :data:`HEAD`, or an outline), and what is on each feather of it."""
    return _mark("head", HEAD, c, where, soft, fray, k, each)


def body(c, where, soft=.08, fray=.06, k=None, **each):
    """A mark on the body, the same way (:data:`BODY`)."""
    return _mark("body", BODY, c, where, soft, fray, k, each)


def _rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a: str, b: str, t: float) -> str:
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(_rgb(a), _rgb(b)))


def quills(flight, edge=None, *, cover=None, small=None, bar=None, scap=None, pale="#dcdad2", tail=None, **own) -> dict:
    """The feathers of wing and tail. ``flight`` the colour of the long ones, ``edge`` [colour, width] their leading rim;
    ``cover`` the coverts', ``small`` the small ones' at the shoulder; ``bar`` [colour, length] the tips that make a wing
    bar; ``scap`` the feathers from the back over the wing; ``tail`` its own colour; ``pale`` what the undersides are
    mixed toward. ``own`` says a quill out whole."""
    cover, tail, scap = cover or flight, tail or flight, scap or cover or flight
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
    body("#dcc29a", [[.18, .56], [.55, .47], [1.3, .46], [1.3, .1], [.8, .1], [.45, .2], [.2, .38]], .12),
    head("#f8f6f1", [[1.1, -.02], [.4, .05], [-.3, -.02], [-.95, -.3], [-1.5, -.9], [-1.2, -1.5], [-.5, -1.55], [.1, -1.25], [.3, -.7], [1.1, -.12]], .07, .05),
    head("#17171a", "cap", .02, .035), head("#17171a", "bib", .02, .05)],
    quills("#4b4e54", ["#dfe0dc", .22], cover="#77776f", small="#84837a", scap="#8b897d",
           secondary={"c": "#4b4e54", "edge": ["#e9e9e4", .42]}, tertial={"c": "#55575b", "edge": ["#dcdcd6", .3], "rim": ["#dcdcd6", .2], "tip": ["#dcdcd6", .05]},
           greater={"c": "#595b5e", "edge": ["#d8d8d2", .4], "tip": ["#c9c9c2", .1]}, median={"c": "#77776f", "tip": ["#a8a69a", .2]},
           tail_outer={"c": "#4b4e54", "edge": ["#e6e6e2", .3]}, tail_outer_under={"c": "#84868a", "edge": ["#e0e0dc", .35]}),
    bill={"c": "#1b1b1e"}, eye={"lid": "#101012"}, legs={"c": "#5b6570"})


def colours_of(sci: str) -> dict:
    """The bird's bill, eye and legs as far as they are coloured, and its ``paint``."""
    return PLUMAGE[sci]
