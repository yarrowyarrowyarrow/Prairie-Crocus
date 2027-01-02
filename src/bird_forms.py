"""
bird_forms.py — how each bird of the 3D yard is built and coloured (F118, V5.38).

Design principle P5 and P9 — see docs/DESIGN_PHILOSOPHY.md. Nine baked bodies in
three flat colours stood for 49 birds. Each has a body of its own now, and this
is the one table that says what it is like: the viewer builds it
(``html/scene3d/21i-birdplumage.js``, ``21j-birdbody.js``, ``21k-birds.js``) and
knows no species.

**What a row is, and what it is not.** A bird's wingspan is the catalogue's own
record (``data/bird_morphology_master.json``) and a test holds the two equal: it is
what a bird is sized by. Everything else here, how long it is from bill to tail,
its bill, its tail, its shank, is the ordinary measure of its species as the field
guides give it, written from knowledge and measured by nobody for this app. It is
used to draw the bird and is shown to nobody as a number (P9).

**A shape** (:data:`SHAPES`) is an outline as one sees a bird from the side, drawn
for one species in centimetres: a row of stations from the bill to the tail, each a
point of the back, one of the belly, and how wide the bird is there. A species
(:data:`BIRDS`) names its shape, its own lengths, and what differs; :func:`look_for`
makes the trunk of the shape so large that bill, trunk and tail come to its length.

Its colours are in :mod:`src.bird_plumage`. Qt-free and DB-free.
"""

from __future__ import annotations

import copy
import functools
import math

from src import bird_plumage

#: How much of a tail shows past the coat: the viewer roots it a quarter of its
#: length inside (html/scene3d/21k-birds.js).
TAIL_OUT = 0.75


# ── The shapes ────────────────────────────────────────────────────────────────
# `rest`: [forward and up of the back, forward and up of the belly, half the width,
# where the widest lies between belly (0) and back (1)]. Perched birds have their
# middle at 0, 0; those that walk or swim stand on y = 0. `neck` is the station
# where the neck meets the trunk: the head's are before it, five of the trunk after.
# `head`: its middle and its radius, which the marks of the head are measured by.
# `dome`: how round a face that is flat at rest, an owl's, comes out in the air.
# `fold`: the folded wing, from its bend (`front`) by the shoulder (`top`) toward its
# tip; `share` is how long it is, of the wingspan (a third of it in most birds, from
# the wing lengths the field guides give). `tail`'s `cover` is how far the body's
# feathers run on over its root.

SHAPES: dict = {
    # a chickadee: a ball with a round head set straight on it
    "tit": {
        "rest": [[3.50, 2.83, 3.50, 2.50, .21, .5], [3.31, 3.40, 3.34, 2.08, .76, .5],
                 [2.66, 3.92, 3.10, 1.65, 1.07, .47], [1.72, 3.98, 2.94, 1.13, 1.21, .44],
                 [.84, 3.45, 2.85, .51, 1.28, .44], [.13, 2.62, 2.62, -.25, 1.51, .45],
                 [-.75, 1.57, 1.94, -1.13, 1.72, .46], [-1.72, .40, .63, -1.78, 1.55, .48],
                 [-2.60, -.70, -1.13, -1.89, .95, .5], [-3.61, -1.72, -3.12, -2.07, .44, .5]],
        "neck": 4, "head": [2.42, 2.77, 1.07],
        "eye": {"at": [.30, .10], "r": .235, "sunk": .46},
        "fold": {"share": 0.315, "front": [2.2, .8], "top": [.72, 2.16], "tip": [-3.7, -1.45], "wide": .75, "low": .25, "up": .15},
        "legs": {"on": "twig", "r": .085, "toe": .95, "claw": .42, "heel": [.30, -1.98], "foot": [.85, -3.0], "apart": .55},
        "tail": {"cover": 1.5, "half": .42, "dir": -.47, "fan": .30, "shape": -.06, "point": .25},
        "wing": {"chord": 4.4, "hand": .58, "round": .26, "blunt": .45, "broad": .052, "peak": .7},
        "perch": {"r": .27, "long": 4.6}},
    # a warbler: slim, its head small, the line of its back straight
    "warbler": {
        "rest": [[3.55, 2.36, 3.55, 2.07, .17, .5], [3.25, 2.76, 3.28, 1.70, .56, .5],
                 [2.66, 3.12, 2.98, 1.35, .84, .47], [1.84, 3.14, 2.70, .92, .97, .45],
                 [1.05, 2.72, 2.46, .38, 1.06, .45], [.32, 2.05, 2.10, -.26, 1.26, .46],
                 [-.66, 1.15, 1.40, -1.02, 1.42, .47], [-1.76, .14, .28, -1.55, 1.27, .48],
                 [-2.80, -.76, -1.35, -1.64, .80, .5], [-3.78, -1.48, -3.22, -1.82, .38, .5]],
        "neck": 4, "head": [2.42, 2.22, .95],
        "eye": {"at": [.34, .14], "r": .175, "sunk": .46},
        "fold": {"share": 0.322, "front": [1.72, .60], "top": [.62, 1.62], "tip": [-3.85, -1.05], "wide": .5, "low": .2, "up": .12},
        "legs": {"on": "twig", "r": .068, "toe": .82, "claw": .34, "heel": [.22, -1.60], "foot": [.68, -2.62], "apart": .44},
        "tail": {"cover": 1.5, "half": .36, "dir": -.50, "fan": .30, "shape": .05, "point": .3},
        "wing": {"chord": 3.6, "hand": .60, "round": .14, "blunt": .35, "broad": .05, "peak": .78},
        "perch": {"r": .24, "long": 4.2}},
    # a finch or a sparrow: deep in the breast, a short neck behind a cone of a bill
    "finch": {
        "rest": [[3.84, 2.74, 3.84, 2.24, .30, .5], [3.52, 3.18, 3.58, 1.86, .70, .5],
                 [2.88, 3.52, 3.26, 1.44, .96, .47], [1.98, 3.52, 3.00, .95, 1.11, .45],
                 [1.10, 3.00, 2.80, .34, 1.23, .45], [.30, 2.24, 2.44, -.42, 1.48, .46],
                 [-.75, 1.23, 1.64, -1.24, 1.66, .47], [-1.90, .18, .36, -1.80, 1.47, .48],
                 [-3.00, -.78, -1.45, -1.86, .94, .5], [-4.05, -1.56, -3.45, -1.98, .44, .5]],
        "neck": 4, "head": [2.66, 2.48, 1.08],
        "eye": {"at": [.34, .14], "r": .20, "sunk": .46},
        "fold": {"share": 0.322, "front": [2.0, .62], "top": [.62, 1.85], "tip": [-4.0, -1.1], "wide": .55, "low": .22, "up": .14},
        "legs": {"on": "twig", "r": .085, "toe": .95, "claw": .4, "heel": [.24, -1.82], "foot": [.75, -2.9], "apart": .5},
        "tail": {"cover": 1.6, "half": .42, "dir": -.46, "fan": .28, "shape": .08, "point": .3},
        "wing": {"chord": 4.0, "hand": .58, "round": .16, "blunt": .38, "broad": .05, "peak": .78},
        "perch": {"r": .28, "long": 4.8}},
    # a robin: upright, its breast thrown out, on longer legs
    "thrush": {
        "rest": [[5.90, 6.55, 5.90, 5.95, .40, .5], [5.25, 7.40, 5.42, 5.15, 1.12, .5],
                 [4.15, 8.02, 4.88, 4.35, 1.62, .47], [2.65, 7.92, 4.66, 3.25, 1.86, .45],
                 [1.38, 6.90, 4.76, 1.85, 2.18, .45], [.38, 5.30, 4.62, .05, 2.75, .46],
                 [-1.20, 3.20, 3.58, -1.95, 3.18, .47], [-3.10, .92, 1.38, -3.32, 2.92, .48],
                 [-4.90, -1.38, -1.85, -3.70, 1.86, .5], [-6.75, -3.30, -5.35, -4.20, .86, .5]],
        "neck": 4, "head": [4.0, 6.12, 1.95],
        "eye": {"at": [.34, .12], "r": .36, "sunk": .46},
        "fold": {"share": 0.32, "front": [3.5, 1.9], "top": [.7, 4.35], "tip": [-7.3, -2.9], "wide": 1.1, "low": .45, "up": .25},
        "legs": {"on": "twig", "r": .15, "toe": 1.9, "claw": .75, "heel": [.45, -3.55], "foot": [1.3, -6.1], "apart": .95},
        "tail": {"cover": 3.0, "half": .78, "dir": -.62, "fan": .28, "shape": -.03, "point": .2},
        "wing": {"chord": 7.2, "hand": .59, "round": .14, "blunt": .35, "broad": .05, "peak": .76},
        "perch": {"r": .5, "long": 8.0}},
    # a waxwing: sleek, its crest laid back, short legs
    "waxwing": {
        "rest": [[3.95, 4.02, 3.95, 3.70, .22, .5], [3.52, 4.44, 3.64, 3.22, .68, .5],
                 [2.62, 5.00, 3.30, 2.74, .98, .46], [1.05, 5.32, 2.98, 2.10, 1.02, .38],
                 [.62, 4.06, 2.84, 1.35, 1.16, .44], [.02, 2.95, 2.66, .28, 1.48, .46],
                 [-.98, 1.66, 2.02, -1.05, 1.72, .47], [-2.05, .16, .72, -2.05, 1.58, .48],
                 [-3.00, -1.25, -1.02, -2.55, 1.02, .5], [-4.05, -2.72, -3.10, -3.32, .46, .5]],
        "neck": 4, "head": [2.62, 3.82, 1.10],
        "eye": {"at": [.34, .06], "r": .22, "sunk": .48},
        "fold": {"share": 0.33, "front": [2.0, 1.25], "top": [.15, 2.45], "tip": [-4.5, -3.05], "wide": .5, "low": .3, "up": .15},
        "legs": {"on": "twig", "r": .09, "toe": 1.0, "claw": .42, "heel": [.35, -2.35], "foot": [.9, -3.25], "apart": .5},
        "tail": {"cover": 2.0, "half": .48, "dir": -.78, "fan": .26, "shape": 0, "point": .1},
        "wing": {"chord": 4.3, "hand": .64, "round": .04, "blunt": .2, "broad": .047, "peak": .9, "sweep": .22},
        "plumes": [{"s": [1.5, 3.1], "a": [.06, .34], "many": 13, "long": 1.55, "half": .15, "go": [.96, .24, -.13], "point": .9}],
        "perch": {"r": .3, "long": 5.2}},
    # a jay: a strong bill, a long tail held off the line of the back
    "jay": {
        "rest": [[6.60, 5.55, 6.60, 4.75, .48, .5], [5.95, 6.40, 6.15, 3.95, 1.20, .5],
                 [4.85, 7.02, 5.55, 3.15, 1.66, .47], [3.30, 7.05, 5.10, 2.20, 1.86, .45],
                 [1.90, 6.05, 4.85, 1.05, 2.06, .45], [.50, 4.45, 4.25, -.45, 2.55, .46],
                 [-1.35, 2.50, 2.85, -2.05, 2.90, .47], [-3.45, .55, .65, -3.10, 2.62, .48],
                 [-5.40, -1.25, -2.55, -3.25, 1.70, .5], [-7.25, -2.60, -6.05, -3.55, .84, .5]],
        "neck": 4, "head": [4.55, 4.85, 1.98],
        "eye": {"at": [.34, .14], "r": .38, "sunk": .48},
        "fold": {"share": 0.322, "front": [3.35, 1.25], "top": [.95, 3.65], "tip": [-7.2, -2.1], "wide": 1.3, "low": .5, "up": .3},
        "legs": {"on": "twig", "r": .18, "toe": 2.1, "claw": .9, "heel": [.45, -3.15], "foot": [1.35, -5.5], "apart": .95},
        "tail": {"cover": 3.2, "half": .95, "dir": -.42, "fan": .30, "shape": -.13, "point": .15},
        "wing": {"chord": 9.0, "hand": .56, "round": .3, "blunt": .5, "broad": .056, "peak": .62},
        "perch": {"r": .6, "long": 9.0}},
    # a nuthatch: flat-headed, no neck, its bill a little up and its tail a stub
    "nuthatch": {
        "rest": [[3.45, 1.98, 3.45, 1.66, .20, .5], [3.10, 2.42, 3.20, 1.22, .68, .5],
                 [2.44, 2.72, 2.88, .84, .98, .48], [1.50, 2.70, 2.58, .42, 1.14, .46],
                 [.65, 2.32, 2.28, -.05, 1.25, .46], [-.10, 1.80, 1.88, -.62, 1.44, .46],
                 [-1.00, 1.15, 1.12, -1.20, 1.55, .47], [-1.95, .42, .02, -1.42, 1.36, .48],
                 [-2.80, -.22, -1.45, -1.32, .88, .5], [-3.50, -.70, -2.95, -1.15, .46, .5]],
        "neck": 4, "head": [2.30, 1.72, 1.08],
        "eye": {"at": [.32, .12], "r": .2, "sunk": .46},
        "fold": {"share": 0.337, "front": [1.55, .45], "top": [.28, 1.70], "tip": [-3.9, -.58], "wide": .7, "low": .2, "up": .1},
        "legs": {"on": "twig", "r": .09, "toe": 1.15, "claw": .55, "heel": [.05, -1.42], "foot": [.55, -2.35], "apart": .55},
        "tail": {"cover": 1.2, "half": .44, "dir": -.30, "fan": .34, "shape": -.05, "point": .1},
        "wing": {"chord": 4.2, "hand": .58, "round": .2, "blunt": .45, "broad": .054, "peak": .72},
        "perch": {"r": .36, "long": 4.6}},
    # a dove: a small head on a thin neck, a full breast, a tail drawn out to a point
    "dove": {
        "rest": [[7.50, 4.98, 7.50, 4.52, .22, .5], [7.00, 5.55, 7.12, 3.96, .82, .5],
                 [6.20, 5.95, 6.72, 3.45, 1.12, .48], [5.15, 5.82, 6.45, 2.70, 1.22, .46],
                 [4.05, 4.95, 6.30, 1.45, 1.55, .46], [2.35, 3.85, 5.75, -.35, 2.40, .46],
                 [-.35, 2.72, 3.95, -2.35, 3.05, .47], [-3.20, 1.55, .85, -3.20, 2.80, .48],
                 [-5.80, .30, -2.90, -2.80, 1.85, .5], [-8.10, -.72, -6.70, -1.95, .92, .5]],
        "neck": 4, "head": [6.0, 4.70, 1.32],
        "eye": {"at": [.34, .14], "r": .30, "sunk": .48},
        "fold": {"share": 0.322, "front": [4.3, .95], "top": [1.6, 3.25], "tip": [-9.2, -.55], "wide": 1.1, "low": .55, "up": .35},
        "legs": {"on": "twig", "r": .17, "toe": 1.7, "claw": .5, "heel": [.35, -3.15], "foot": [1.0, -4.5], "apart": .95},
        "tail": {"cover": 3.6, "half": .82, "dir": -.20, "fan": .24, "shape": -.52, "point": .7, "grade": 1.0},
        "wing": {"chord": 8.4, "hand": .60, "round": .06, "blunt": .25, "broad": .05, "peak": .88, "sweep": .18},
        "perch": {"r": .55, "long": 8.5}},
    # a woodpecker: upright against a stem, its tail propped on it
    "woodpecker": {
        "rest": [[1.95, 4.75, 1.95, 4.22, .30, .5], [1.55, 5.28, 1.72, 3.72, .78, .5],
                 [.72, 5.66, 1.42, 3.24, 1.05, .48], [-.38, 5.54, 1.12, 2.62, 1.12, .46],
                 [-1.28, 4.62, 1.02, 1.95, 1.18, .46], [-1.78, 3.22, 1.28, 1.06, 1.46, .47],
                 [-1.98, 1.50, 1.55, -.12, 1.62, .48], [-1.92, -.35, 1.42, -1.42, 1.44, .48],
                 [-1.62, -2.05, .82, -2.55, .95, .5], [-1.18, -3.62, .10, -3.62, .5, .5]],
        "neck": 4, "head": [.62, 4.45, 1.20],
        "eye": {"at": [.38, .12], "r": .21, "sunk": .46},
        "fold": {"share": 0.324, "front": [.72, 2.0], "top": [-1.55, 2.75], "tip": [-1.35, -4.0], "wide": .8, "low": .25, "up": .12},
        "legs": {"on": "trunk", "r": .11, "toe": 1.15, "claw": .55, "heel": [1.2, -1.3], "foot": [2.35, -.55], "apart": .62, "toes": "two"},
        "tail": {"cover": 1.6, "half": .46, "dir": -1.72, "fan": .26, "shape": -.3, "point": .55},
        "wing": {"chord": 5.0, "hand": .56, "round": .2, "blunt": .45, "broad": .054, "peak": .7},
        "perch": {"r": .95, "long": 8.5, "c": "#75695c"}},
    # a hummingbird as it hovers: its body hung at a slant under level wings
    "hummer": {
        "hover": True,
        "rest": [[1.98, 1.95, 1.98, 1.72, .10, .5], [1.80, 2.24, 1.88, 1.42, .40, .5],
                 [1.42, 2.46, 1.72, 1.15, .57, .48], [.88, 2.42, 1.58, .80, .63, .46],
                 [.46, 2.04, 1.52, .36, .68, .46], [.10, 1.52, 1.40, -.16, .82, .47],
                 [-.34, .84, 1.00, -.70, .86, .48], [-.78, .10, .38, -1.10, .72, .48],
                 [-1.14, -.62, -.34, -1.38, .47, .5], [-1.48, -1.28, -1.06, -1.60, .24, .5]],
        "neck": 4, "head": [1.32, 1.82, .66],
        "eye": {"at": [.34, .08], "r": .135, "sunk": .46},
        "fold": {"front": [1.0, .6], "top": [.1, 1.4], "tip": [-1.9, -1.4], "wide": .2, "low": .1, "up": .05},
        "legs": {"on": "air", "r": .028, "toe": .3, "claw": .14, "heel": [0, -1.0], "foot": [.1, -1.2], "apart": .2},
        "tail": {"cover": 0.75, "half": .30, "dir": -.92, "fan": .42, "shape": -.05, "point": .35, "feathers": 5},
        "wing": {"chord": 1.5, "hand": .80, "round": .06, "blunt": .3, "broad": .075, "peak": .94, "sweep": .55, "secondaries": 6, "bend": .1, "high": .8},
        "perch": {"r": .1, "long": 1}},
    # a hawk upright on a tree: a flat crown over the brow, broad shoulders, a full chest
    "hawk": {
        "rest": [[7.6, 19.3, 7.6, 17.0, .95, .5], [6.5, 21.2, 7.0, 15.3, 2.5, .54],
                 [4.4, 22.2, 6.1, 13.8, 3.4, .52], [1.5, 21.9, 5.9, 11.8, 3.9, .48],
                 [-1.6, 19.4, 6.7, 9.0, 4.9, .46], [-4.4, 14.9, 7.6, 4.6, 7.2, .48],
                 [-6.2, 8.4, 7.2, -1.6, 8.3, .48], [-7.0, 1.0, 4.4, -7.8, 7.2, .48],
                 [-7.3, -6.0, -.6, -11.4, 4.4, .5], [-7.6, -12.0, -4.5, -14.0, 1.9, .5]],
        "neck": 4, "head": [3.9, 18.0, 3.9],
        "eye": {"at": [.46, .20], "r": .74, "sunk": .42, "ahead": .5, "brow": .24},
        "fold": {"share": 0.311, "front": [5.0, 10.4], "top": [-3.0, 14.4], "tip": [-8.4, -14.8], "wide": 3.6, "low": 1.2, "up": .6},
        "legs": {"on": "twig", "r": .62, "toe": 4.6, "claw": 2.5, "heel": [1.4, -8.6], "foot": [2.6, -14.3], "foot_at": .1052, "apart": 3.1, "thigh": .46},
        "tail": {"cover": 5.0, "half": 2.6, "dir": -1.32, "fan": .55, "shape": -.05, "point": .08},
        "wing": {"chord": 24.0, "hand": .52, "round": .34, "blunt": .6, "broad": .052, "peak": .6, "cut": .62, "secondaries": 13, "primaries": 10, "curl": .09},
        "perch": {"r": 1.5, "long": 17.0}},
    # a falcon: slighter, its wings long and pointed
    "falcon": {
        "rest": [[4.45, 10.6, 4.45, 9.5, .46, .5], [3.85, 11.75, 4.10, 8.5, 1.28, .52],
                 [2.65, 12.35, 3.60, 7.55, 1.76, .5], [1.05, 12.1, 3.30, 6.45, 1.98, .47],
                 [-.45, 10.75, 3.35, 5.05, 2.25, .46], [-1.65, 8.45, 3.50, 2.75, 3.05, .48],
                 [-2.55, 5.05, 3.15, -.75, 3.45, .48], [-3.25, 1.05, 1.75, -3.90, 3.0, .48],
                 [-3.70, -2.75, -.55, -5.60, 1.85, .5], [-4.15, -6.0, -2.55, -7.0, .9, .5]],
        "neck": 4, "head": [2.45, 9.95, 2.05],
        "eye": {"at": [.42, .16], "r": .46, "sunk": .48, "ahead": .4, "brow": .16, "lid": "#d9b23c", "lid_wide": .3},
        "fold": {"share": 0.328, "front": [2.9, 6.0], "top": [-1.0, 8.0], "tip": [-5.4, -10.6], "wide": 1.2, "low": .6, "up": .3},
        "legs": {"on": "twig", "r": .32, "toe": 2.6, "claw": 1.1, "heel": [.8, -4.4], "foot": [1.5, -7.1], "foot_at": .1052, "apart": 1.35, "thigh": .42},
        "tail": {"cover": 3.2, "half": 1.25, "dir": -1.28, "fan": .3, "shape": -.12, "point": .1},
        "wing": {"chord": 9.8, "hand": .62, "round": .03, "blunt": .2, "broad": .046, "peak": .92, "sweep": .42},
        "perch": {"r": .75, "long": 9.0}},
    # a great owl: a wide flat face on a barrel, ears up
    "owl": {
        "rest": [[7.7, 18.6, 7.7, 16.2, 1.5, .5], [7.3, 22.6, 7.5, 13.2, 5.4, .55],
                 [5.2, 25.1, 6.9, 10.6, 7.0, .55], [1.5, 26.0, 6.6, 7.9, 7.4, .54],
                 [-2.7, 23.9, 6.9, 4.5, 7.4, .5], [-5.6, 18.4, 7.3, -.2, 8.5, .48],
                 [-7.3, 9.9, 6.5, -6.6, 8.8, .48], [-7.9, 1.0, 4.4, -12.9, 7.8, .48],
                 [-7.6, -7.4, .0, -15.9, 5.2, .5], [-7.6, -14.4, -4.2, -17.0, 2.4, .5]],
        "neck": 4, "head": [3.2, 17.9, 6.4], "dome": .95,
        "eye": {"at": [.60, .04], "x": .45, "r": 1.25, "sunk": .45, "ahead": 1.6, "iris": "#e8b51e", "pupil": .5, "lid": "#17120f"},
        "fold": {"share": 0.313, "front": [5.0, 9.0], "top": [-3.6, 16.0], "tip": [-8.8, -16.0], "wide": 4.0, "low": 1.4, "up": .7},
        "legs": {"on": "twig", "r": 1.0, "toe": 4.4, "claw": 2.8, "heel": [1.4, -13.2], "foot": [2.6, -17.3], "foot_at": .1367, "apart": 3.0, "thigh": .36},
        "tail": {"cover": 5.0, "half": 2.7, "dir": -1.36, "fan": .5, "shape": -.06, "point": .05},
        "wing": {"chord": 27.0, "hand": .50, "round": .3, "blunt": .8, "broad": .055, "peak": .62, "cut": .2, "secondaries": 13, "primaries": 10, "curl": .03},
        "plumes": [{"s": [2.3, 2.9], "a": [.5, .74], "many": 10, "long": 6.6, "half": .72, "go": [.12, .9, .42], "point": .85, "rest": True}],
        "perch": {"r": 1.9, "long": 18.0}},
    # a grouse on the ground: a small head, a deep body, a broad tail
    "grouse": {
        "rest": [[13.6, 31.7, 13.6, 30.2, .58, .5], [12.7, 33.0, 12.8, 28.9, 1.45, .5],
                 [10.9, 33.9, 11.7, 27.8, 2.00, .48], [8.7, 33.3, 10.9, 26.0, 2.05, .46],
                 [7.1, 30.1, 10.5, 23.2, 2.05, .46], [5.3, 26.2, 11.2, 16.6, 3.60, .46],
                 [1.1, 22.4, 9.8, 9.3, 5.95, .46], [-4.9, 19.6, 2.8, 6.7, 6.50, .47],
                 [-10.5, 16.9, -5.6, 8.3, 4.70, .5], [-15.4, 14.2, -13.2, 11.4, 2.10, .5]],
        "neck": 4, "head": [10.6, 30.3, 2.8],
        "eye": {"at": [.34, .16], "r": .5, "sunk": .48},
        "fold": {"share": 0.33, "front": [8.0, 16.2], "top": [2.8, 22.6], "tip": [-13.5, 12.6], "wide": 2.4, "low": 1.0, "up": .6},
        "legs": {"on": "ground", "r": .36, "toe": 3.3, "claw": .9, "heel": [-.7, 6.9], "foot": [.7, 0], "apart": 2.1, "thigh": .4},
        "tail": {"cover": 4.6, "half": 2.1, "dir": -.06, "fan": .55, "shape": -.03, "point": .03, "feathers": 8},
        "wing": {"chord": 13.0, "hand": .54, "round": .3, "blunt": .6, "broad": .056, "peak": .6, "cut": .15, "curl": .05},
        "perch": {"r": 1, "long": 1}},
    # a ptarmigan: a grouse with a small round head on a thin neck, feathered feet, and a tail its coverts all but hide
    "ptarmigan": {
        "rest": [[13.3, 31.6, 13.3, 30.1, .58, .5], [12.5, 32.8, 12.6, 28.9, 1.45, .5],
                 [10.9, 33.6, 11.5, 28.0, 1.95, .48], [9.0, 32.5, 10.9, 26.9, 1.85, .47],
                 [7.9, 29.3, 11.0, 23.9, 1.95, .46], [5.6, 25.0, 11.9, 16.9, 3.70, .46],
                 [.9, 22.0, 10.6, 9.4, 6.25, .46], [-5.1, 19.4, 3.2, 6.5, 6.80, .47],
                 [-10.9, 16.3, -6.0, 7.9, 5.10, .5], [-15.9, 12.8, -13.6, 9.6, 2.50, .5]],
        "neck": 4, "head": [10.6, 30.5, 2.65],
        "eye": {"at": [.34, .16], "r": .5, "sunk": .48},
        "fold": {"share": 0.33, "front": [8.2, 16.4], "top": [2.6, 22.2], "tip": [-13.9, 11.3], "wide": 2.4, "low": 1.0, "up": .6},
        "legs": {"on": "ground", "r": .36, "toe": 3.6, "claw": .9, "heel": [-.7, 6.9], "foot": [.7, 0], "apart": 2.1, "thigh": .4},
        "tail": {"cover": 7.6, "half": 1.7, "dir": -.3, "fan": .55, "shape": -.03, "point": .03, "feathers": 7},
        "wing": {"chord": 13.0, "hand": .54, "round": .3, "blunt": .6, "broad": .056, "peak": .6, "cut": .15, "curl": .05},
        "perch": {"r": 1, "long": 1}},
    # a goose standing, or afloat to its waterline: a long neck up off a boat
    "goose": {
        "rest": [[25.6, 46.0, 25.6, 42.4, 1.45, .5], [24.0, 48.5, 24.2, 41.6, 2.15, .5],
                 [21.6, 49.6, 22.7, 41.3, 2.6, .5], [18.9, 48.4, 21.6, 40.0, 2.5, .5],
                 [17.0, 44.6, 21.0, 37.4, 2.2, .5], [15.6, 39.2, 20.8, 32.6, 2.3, .5],
                 [13.0, 34.0, 20.4, 26.0, 3.4, .48], [7.6, 31.0, 18.0, 19.2, 6.0, .46],
                 [-.5, 30.2, 11.6, 14.4, 8.6, .46], [-10.0, 28.6, 1.0, 13.0, 8.9, .47],
                 [-18.8, 25.8, -11.6, 15.4, 6.0, .5], [-26.0, 23.4, -22.6, 19.2, 2.8, .5]],
        "neck": 6, "head": [21.9, 45.3, 3.6],
        "eye": {"at": [.36, .26], "r": .5, "sunk": .4},
        "fold": {"share": 0.297, "front": [14.6, 22.6], "top": [6.0, 30.0], "tip": [-27.5, 23.4], "wide": 3.6, "low": 2.2, "up": .8},
        "legs": {"on": "ground", "r": .62, "toe": 6.4, "claw": .7, "heel": [-1.2, 12.6], "foot": [1.0, 0], "apart": 3.6, "thigh": .3, "web": True},
        "tail": {"cover": 5.0, "half": 2.1, "dir": .02, "fan": .4, "shape": -.12, "point": .1, "feathers": 8},
        "wing": {"chord": 24.0, "hand": .54, "round": .1, "blunt": .3, "broad": .046, "peak": .84, "sweep": .2, "secondaries": 14, "primaries": 10},
        "perch": {"r": 1, "long": 1}},
    # a duck: low, its head sunk, its bill a shovel
    "duck": {
        "rest": [[16.7, 18.9, 16.7, 16.1, 1.2, .5], [15.0, 21.0, 15.2, 15.5, 1.8, .5],
                 [12.5, 22.7, 13.6, 14.7, 2.3, .5], [10.2, 22.2, 12.7, 13.4, 2.45, .48],
                 [8.2, 19.8, 12.6, 11.2, 2.7, .48], [5.6, 17.0, 11.8, 8.2, 4.3, .46],
                 [1.0, 15.9, 7.8, 5.9, 5.5, .46], [-4.8, 15.2, .6, 5.3, 5.6, .47],
                 [-10.0, 13.9, -6.2, 6.9, 4.0, .5], [-14.2, 12.6, -12.4, 9.9, 1.9, .5]],
        "neck": 4, "head": [12.0, 18.7, 3.1],
        "eye": {"at": [.28, .32], "r": .42, "sunk": .4},
        "fold": {"share": 0.316, "front": [6.6, 13.2], "top": [3.2, 16.4], "tip": [-15.6, 13.3], "wide": 1.5, "low": .5, "up": .4},
        "legs": {"on": "ground", "r": .34, "toe": 4.0, "claw": .45, "heel": [-1.4, 5.0], "foot": [.2, 0], "apart": 2.0, "thigh": .3, "web": True},
        "tail": {"cover": 4.6, "half": 1.1, "dir": .10, "fan": .4, "shape": -.25, "point": .45, "feathers": 7},
        "wing": {"chord": 11.0, "hand": .58, "round": .06, "blunt": .25, "broad": .046, "peak": .9, "sweep": .25, "secondaries": 11, "primaries": 10},
        "perch": {"r": 1, "long": 1}},
    # a crane: a tall bird on long legs, its tertials a bustle over the tail
    "crane": {
        "rest": [[35.6, 100.6, 35.6, 96.6, 1.35, .5], [33.6, 102.8, 34.0, 95.2, 2.2, .5],
                 [30.4, 104.0, 32.0, 94.6, 2.7, .5], [27.0, 102.6, 30.4, 93.0, 2.6, .5],
                 [25.2, 98.0, 29.8, 89.0, 2.3, .5], [24.0, 88.0, 28.6, 81.0, 2.3, .5],
                 [22.0, 77.0, 27.4, 70.6, 2.8, .5], [17.0, 69.6, 26.0, 60.0, 4.6, .47],
                 [8.4, 65.4, 20.6, 49.6, 8.0, .46], [-4.0, 62.0, 8.0, 43.6, 9.8, .47],
                 [-17.0, 57.0, -7.0, 43.8, 7.4, .5], [-28.0, 51.0, -23.0, 44.6, 3.4, .5]],
        "neck": 6, "head": [30.6, 99.0, 4.2],
        "eye": {"at": [.34, .2], "r": .62, "sunk": .4, "iris": "#c8781e", "pupil": .5},
        "fold": {"share": 0.258, "front": [18.0, 56.0], "top": [5.0, 65.0], "tip": [-31.0, 47.0], "wide": 7.0, "low": 2.0, "up": 1.6},
        "legs": {"on": "ground", "r": .68, "toe": 8.0, "claw": 1.2, "heel": [-3.0, 30.0], "foot": [0, 0], "apart": 3.4, "thigh": .24, "trail": True, "knee": [-1.0, 46.0]},
        "tail": {"cover": 6.0, "half": 2.9, "dir": -.45, "fan": .3, "shape": -.06, "point": .1},
        "wing": {"chord": 33.0, "hand": .48, "round": .28, "blunt": .5, "broad": .042, "peak": .66, "cut": .55, "secondaries": 15, "primaries": 10, "curl": .05},
        "plumes": [{"s": [9.2, 10.4], "a": [.2, 1.25], "many": 9, "long": 25.0, "half": 2.6, "go": [.95, -.1, .1], "bend": .55, "point": .5, "quill": "tertial", "even": True, "rest": True}],
        "perch": {"r": 1, "long": 1}},
}


# ── The birds ─────────────────────────────────────────────────────────────────
# One row each, by scientific name: its shape; `span` its recorded wingspan; `long` from bill to tail; `tail` the
# length of its feathers; `bill` [long, deep, wide]; all in centimetres. Then what differs from its shape.

BIRDS: dict = {
    # chickadees and nuthatches
    "poecile atricapillus": {"shape": "tit", "span": 20.3, "long": 13.2, "tail": 5.1, "plump": 1.06, "bill": [.74, .52, .46, {"full": .55, "curve": .06}]},
    "sitta canadensis": {"shape": "nuthatch", "span": 20.0, "long": 11.2, "tail": 3.8, "bill": [1.35, .40, .40, {"full": .1, "up": .02}]},
    "sitta carolinensis": {"shape": "nuthatch", "span": 26.4, "long": 14.5, "tail": 4.8, "bill": [1.85, .48, .46, {"full": .1, "up": .02}]},
    # waxwings
    "bombycilla cedrorum": {"shape": "waxwing", "span": 29.0, "long": 16.0, "tail": 5.6, "bill": [.82, .52, .56, {"full": .35, "curve": .12, "hook": .12}]},
    "bombycilla garrulus": {"shape": "waxwing", "span": 34.0, "long": 20.0, "tail": 6.6, "bill": [1.0, .62, .66, {"full": .35, "curve": .12, "hook": .12}], "plump": 1.06},
    # finches, sparrows, and the grosbeaks and crossbills beside them
    "spinus tristis": {"shape": "finch", "span": 22.5, "long": 12.5, "tail": 4.6, "bill": [1.05, .74, .66, {"full": .35}], "fold": {"front": [2.1, .35], "top": [.66, 1.95], "tip": [-4.5, -1.2], "wide": .7}, "feathers": {"scapulars": 5}},
    "spinus pinus": {"shape": "finch", "span": 22.0, "long": 12.5, "tail": 4.7, "bill": [1.0, .54, .46, {"full": .15}], "plump": 1.04, "head": .94},
    "acanthis flammea": {"shape": "finch", "span": 22.0, "long": 13.0, "tail": 5.6, "plump": 1.12, "bill": [.78, .56, .5, {"full": .4}]},
    "melospiza melodia": {"shape": "finch", "span": 21.0, "long": 15.0, "tail": 6.7, "plump": 1.16, "stand": -0.08, "bill": [1.1, .74, .62, {"full": .5}]},
    "junco hyemalis": {"shape": "finch", "span": 23.0, "long": 15.0, "tail": 6.7, "plump": 1.3, "bill": [1.05, .68, .58, {"full": .5}]},
    "pipilo maculatus": {"shape": "finch", "span": 27.9, "long": 20.5, "tail": 9.8, "plump": 1.3, "eyes": 1.15, "bill": [1.3, .92, .78, {"full": .6}]},
    "haemorhous purpureus": {"shape": "finch", "span": 25.4, "long": 14.8, "tail": 5.7, "plump": 1.24, "bill": [1.25, 1.0, .88, {"full": .45, "curve": .03}], "head": 1.06, "crown": [.05, .16, .14, .03],
                             "plumes": [{"s": [1.3, 2.7], "a": [.04, .26], "many": 9, "long": .75, "half": .13, "go": [.75, .7, -.2], "point": .85}]},
    "haemorhous mexicanus": {"shape": "finch", "span": 25.4, "long": 14.0, "tail": 5.9, "stand": -0.14, "bill": [.95, .88, .8, {"full": .7, "curve": .12}], "plump": 1.14},
    "pinicola enucleator": {"shape": "finch", "span": 35.0, "long": 23.0, "tail": 9.2, "bill": [1.22, 1.16, 1.0, {"full": 1, "hook": .3, "curve": .1}], "plump": 1.18},
    "loxia leucoptera": {"shape": "finch", "span": 26.9, "long": 16.5, "tail": 6.3, "plump": 1.14, "bill": [1.65, .92, .74, {"full": .5, "curve": .1, "cross": True}]},
    "loxia curvirostra": {"shape": "finch", "span": 27.9, "long": 16.5, "tail": 5.8, "plump": 1.18, "bill": [1.75, 1.05, .84, {"full": .55, "curve": .1, "cross": True}], "head": 1.06},
    "pheucticus melanocephalus": {"shape": "finch", "span": 31.8, "long": 20.0, "tail": 7.8, "plump": 1.16, "bill": [1.75, 1.42, 1.2, {"full": .55, "curve": .05}], "head": 1.04},
    "piranga ludoviciana": {"shape": "finch", "span": 29.0, "long": 18.0, "tail": 7.2, "bill": [1.5, .9, .78, {"full": .5, "curve": .06}], "plump": 1.02},
    "agelaius phoeniceus": {"shape": "finch", "span": 33.0, "long": 19.5, "tail": 7.2, "bill": [2.0, .98, .82, {"full": .2}], "plump": 1.04, "head": .94},
    # warblers, vireos, the oriole
    "setophaga petechia": {"shape": "warbler", "span": 20.0, "long": 12.5, "tail": 4.6, "plump": 1.1, "bill": [1.0, .42, .38, {"full": .15}]},
    "setophaga coronata": {"shape": "warbler", "span": 22.0, "long": 14.0, "tail": 5.8, "bill": [.95, .4, .38, {"full": .15}], "plump": 1.14},
    "vireo gilvus": {"shape": "warbler", "span": 21.6, "long": 13.0, "tail": 5.4, "plump": 1.1, "stand": -0.12, "bill": [1.02, .46, .42, {"full": .3, "hook": .14}], "head": 1.06},
    "vireo olivaceus": {"shape": "warbler", "span": 25.4, "long": 14.8, "tail": 5.6, "plump": 1.06, "stand": -0.14, "bill": [1.3, .54, .48, {"full": .3, "hook": .18}], "head": 1.06},
    "icterus galbula": {"shape": "warbler", "span": 29.2, "long": 18.5, "tail": 7.4, "bill": [1.85, .78, .66, {"full": 0}], "plump": 1.08},
    # thrushes and their like
    "turdus migratorius": {"shape": "thrush", "span": 34.0, "long": 25.0, "tail": 9.9, "plump": 1.04, "bill": [2.45, .92, .84, {"full": .22, "curve": .08, "hook": .06}], "fold": {"share": .36}, "head": .96},
    "dumetella carolinensis": {"shape": "thrush", "span": 27.9, "long": 22.0, "tail": 9.8, "bill": [1.6, .54, .52, {"full": .15, "curve": .06}], "stand": -.22, "plump": .94},
    "toxostoma rufum": {"shape": "thrush", "span": 33.0, "long": 28.5, "tail": 13.2, "bill": [2.5, .66, .62, {"full": .1, "curve": .18}], "stand": -.2, "plump": .94, "head": .96},
    "tyrannus tyrannus": {"shape": "thrush", "span": 36.8, "long": 21.0, "tail": 8.5, "bill": [1.7, .68, .95, {"full": .25, "hook": .16}], "stand": .06, "head": 1.1, "plump": .95, "crown": [.05, .14, .18, .06]},
    # jays, the magpie, the grackle
    "cyanocitta cristata": {"shape": "jay", "span": 41.0, "long": 28.0, "tail": 13.0, "bill": [2.4, 1.08, .95, {"full": .3, "curve": .05}],
                            "crown": [.06, .34, .62, .12], "plumes": [{"s": [1.3, 3.0], "a": [.04, .3], "many": 13, "long": 2.3, "half": .26, "go": [.8, .6, -.13], "point": .85}]},
    "perisoreus canadensis": {"shape": "jay", "span": 45.0, "long": 29.0, "tail": 14.0, "bill": [1.8, .86, .8, {"full": .3, "curve": .06}], "plump": 1.06},
    "pica hudsonia": {"shape": "jay", "span": 60.0, "long": 50.0, "tail": 28.0, "bill": [3.2, 1.55, 1.2, {"full": .6, "curve": .08, "hook": .12}], "tails": {"shape": -.58, "grade": .9, "half": 1.15}},
    "quiscalus quiscula": {"shape": "jay", "span": 43.2, "long": 31.0, "tail": 13.5, "bill": [3.1, 1.3, .95, {"full": .34, "curve": .15}], "plump": .92, "head": .92},
    "zenaida macroura": {"shape": "dove", "span": 45.5, "long": 31.0, "tail": 15.0, "bill": [1.4, .42, .42, {"full": .3, "hook": .2}]},
    # woodpeckers
    "dryobates pubescens": {"shape": "woodpecker", "span": 28.0, "long": 16.0, "tail": 5.8, "bill": [1.6, .58, .6, {"full": .25}]},
    "colaptes auratus": {"shape": "woodpecker", "span": 50.0, "long": 31.0, "tail": 11.0, "bill": [3.5, .88, .9, {"full": .15, "curve": .06}]},
    # hummingbirds
    "archilochus colubris": {"shape": "hummer", "span": 10.5, "long": 8.8, "tail": 2.8, "bill": [1.75, .15, .17, {"full": .8}]},
    "selasphorus rufus": {"shape": "hummer", "span": 11.0, "long": 8.5, "tail": 2.9, "bill": [1.65, .15, .17, {"full": .8}]},
    "selasphorus calliope": {"shape": "hummer", "span": 11.0, "long": 7.9, "tail": 2.2, "bill": [1.4, .14, .16, {"full": .8}]},
    # hawks and falcons, the owl
    "buteo jamaicensis": {"shape": "hawk", "span": 122.0, "long": 52.0, "tail": 22.0, "plump": 1.2, "bill": [2.6, 2.7, 1.9, {"full": .85, "hook": .28, "curve": .22, "bristles": 0}]},
    "falco columbarius": {"shape": "falcon", "span": 61.0, "long": 28.0, "tail": 12.5, "bill": [1.25, 1.25, 1.0, {"full": .8, "hook": .28, "curve": .22, "bristles": 0}], "plump": 1.04},
    "falco sparverius": {"shape": "falcon", "span": 56.0, "long": 26.5, "tail": 12.8, "bill": [1.15, 1.1, .92, {"full": .8, "hook": .28, "curve": .22, "bristles": 0}]},
    "bubo virginianus": {"shape": "owl", "span": 115.0, "long": 55.0, "tail": 21.0, "plump": 1.22, "bill": [2.5, 2.4, 1.7, {"full": .8, "hook": .6, "curve": .45, "dip": .75}]},
    # grouse, the goose, the duck, the crane
    "bonasa umbellus": {"shape": "grouse", "span": 56.0, "long": 45.0, "tail": 16.0, "bill": [1.6, 1.25, 1.05, {"full": .7, "hook": .25, "curve": .15}],
                       "plumes": [{"s": [1.1, 3.0], "a": [.05, .36], "many": 15, "long": 4.2, "half": .32, "go": [.62, .8, .02], "point": .85}]},
    "lagopus lagopus": {"shape": "ptarmigan", "span": 60.0, "long": 38.0, "tail": 11.5, "bill": [1.2, 1.02, .86, {"full": .7, "hook": .2, "curve": .12}], "plump": 1.06, "legs": {"r": .95}},
    "lagopus muta": {"shape": "ptarmigan", "span": 54.0, "long": 35.0, "tail": 11.0, "bill": [1.08, .84, .74, {"full": .6, "hook": .2, "curve": .12}], "legs": {"r": .95}, "tails": {"cover": 6.4}, "feathers": {"scapulars": 11}},
    "lagopus leucura": {"shape": "ptarmigan", "span": 51.0, "long": 32.0, "tail": 10.0, "bill": [1.02, .8, .7, {"full": .6, "hook": .2, "curve": .12}], "legs": {"r": .95}, "fold": {"front": [8.0, 17.4], "wide": 1.8}, "feathers": {"scapulars": 9, "as": {"secondary": "tertial"}}},
    "anser caerulescens": {"shape": "goose", "span": 145.0, "long": 74.0, "tail": 13.5, "bill": [5.5, 3.6, 2.7, {"full": .55, "flat": .15, "lip": "#2c1f20", "bristles": 0}]},
    "anas clypeata": {"shape": "duck", "span": 76.0, "long": 48.0, "tail": 8.5, "bill": [6.4, 2.9, 2.3, {"full": .8, "spoon": .8, "flat": .6, "dip": .24, "curve": -.05, "bristles": 0}],
                      "feathers": {"scapulars": 9, "as": {"lesser": "scapular", "median": "scapular", "greater": "scapular", "secondary": "tertial"}}},
    "grus canadensis": {"shape": "crane", "span": 198.0, "long": 112.0, "tail": 17.0, "bill": [13.0, 2.7, 2.1, {"full": .3, "bristles": 0}]},
}


def _mid(r):
    return ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)


def trunk_length(rest) -> float:
    """How long a shape is from where its bill begins to where its tail comes out."""
    mids = [_mid(r) for r in rest]
    return sum(math.dist(a, b) for a, b in zip(mids, mids[1:]))


def _shaped(shape: dict, row: dict) -> dict:
    """The shape with this bird's own proportions: a larger head, a fuller body, more upright."""
    s = copy.deepcopy(shape)
    neck, rest, (hf, hy, hr) = s["neck"], s["rest"], s["head"]
    k = row.get("head", 1.0)
    if k != 1.0:
        for i, r in enumerate(rest[:neck + 1]):
            t = 1.0 if i < neck else 0.5
            q = 1 + (k - 1) * t
            r[0], r[1], r[2], r[3], r[4] = hf + (r[0] - hf) * q, hy + (r[1] - hy) * q, hf + (r[2] - hf) * q, hy + (r[3] - hy) * q, r[4] * q
        s["head"] = [hf, hy, hr * k]
    for i, up in enumerate(row.get("crown", ())):       # a raised crown: so much more, in heads, at each station from the second
        r = rest[i + 1]
        r[0], r[1] = r[0] - up * hr * 0.35, r[1] + up * hr
    k = row.get("plump", 1.0)
    if k != 1.0:
        for key, much in (("top", 1.0), ("front", 0.5)):  # the shoulder goes with the back, and the bend with the breast
            p = s["fold"][key]
            m = min((_mid(r) for r in rest[neck:-1]), key=lambda m: math.dist(m, p))
            s["fold"][key] = [m[i] + (p[i] - m[i]) * (1 + (k - 1) * much) for i in (0, 1)]
        for i, r in enumerate(rest[neck:-1]):
            q = 1 + (k - 1) * (0.6 if i in (0, 4) else 1.0)
            m = _mid(r)
            r[0], r[1], r[2], r[3], r[4] = m[0] + (r[0] - m[0]) * q, m[1] + (r[1] - m[1]) * q, m[0] + (r[2] - m[0]) * q, m[1] + (r[3] - m[1]) * q, r[4] * (1 + (q - 1) * 0.8)
    a = row.get("stand", 0.0)
    if a:
        c, n = math.cos(a), math.sin(a)

        def turn(p):
            return [p[0] * c - p[1] * n, p[0] * n + p[1] * c]
        was = _mid(rest[neck])
        for r in rest[neck:]:
            r[0], r[1] = turn(r[0:2])
            r[2], r[3] = turn(r[2:4])
        now = _mid(rest[neck])
        df, dy = now[0] - was[0], now[1] - was[1]
        for r in rest[:neck]:
            r[0] += df
            r[1] += dy
            r[2] += df
            r[3] += dy
        s["head"] = [s["head"][0] + df, s["head"][1] + dy, s["head"][2]]
        for key in ("front", "top", "tip"):
            s["fold"][key] = turn(s["fold"][key])
        s["tail"]["dir"] -= a
        foot = s["legs"]
        heel = turn(foot["heel"])
        foot["foot"] = [foot["foot"][0] + heel[0] - foot["heel"][0], foot["foot"][1] + heel[1] - foot["heel"][1]]
        foot["heel"] = heel
    return s


def _tip(front, tip, long: float, end, tail: dict, k: float) -> list:
    """Where a folded wing of that length ends: as the shape has it go, and past the body's end no higher over the tail than it lies on it."""
    d = tail.get("dir", 0.0)
    back, up = (-math.cos(d), math.sin(d)), (math.sin(d), math.cos(d))
    for _ in range(4):
        t = long / math.dist(front, tip)
        tip = [front[0] + (tip[0] - front[0]) * t, front[1] + (tip[1] - front[1]) * t]
        out, over = (sum((tip[i] - end[i]) * v[i] for i in (0, 1)) for v in (back, up))
        most = tail["half"] * k * tail.get("under", 0.75)
        if out > 0 and over > most:
            tip = [end[i] + back[i] * out + up[i] * most for i in (0, 1)]
    return tip


def _face(rest: list, bill: list) -> None:
    """The face is no smaller than the bill that comes out of it, at its front and a little behind."""
    for r, much in ((rest[0], 1.0), (rest[1], 1.3)):
        m, half = _mid(r), math.dist(r[0:2], r[2:4]) / 2
        up, low = max(half, 0.63 * bill[1] * much), max(half, 0.47 * bill[1] * much)
        e = [(r[0] - r[2]) / (2 * half), (r[1] - r[3]) / (2 * half)]
        r[0], r[1], r[2], r[3] = m[0] + e[0] * up, m[1] + e[1] * up, m[0] - e[0] * low, m[1] - e[1] * low
        r[4] = max(r[4], 0.54 * bill[2] * much)


def _round(v):
    if isinstance(v, float):
        return round(v, 4)
    if isinstance(v, (list, tuple)):
        return [_round(x) for x in v]
    if isinstance(v, dict):
        return {k: _round(x) for k, x in v.items()}
    return v


def _built(row: dict, colours: dict) -> dict:
    """What the viewer is told: every length in this bird's own centimetres."""
    shape = _shaped(SHAPES[row["shape"]], row)
    bill, tail = row["bill"], row["tail"]
    k = (row["long"] - bill[0] - TAIL_OUT * tail) / trunk_length(shape["rest"])

    def cm(v):
        return [x * k for x in v]
    look = {"span": row["span"], "rest": [cm(r[:5]) + [r[5]] for r in shape["rest"]], "head": cm(shape["head"]), "neck": shape["neck"]}
    if shape.get("hover"):
        look["hover"] = True
    if shape.get("dome"):
        look["dome"] = shape["dome"]
    _face(look["rest"], bill)
    look["bill"] = dict({"long": bill[0], "deep": bill[1], "wide": bill[2], "c": "#2a2624"}, **(bill[3] if len(bill) > 3 else {}), **colours.get("bill", {}))
    eye = dict(shape["eye"], **row.get("eye", {}))
    eye["r"] = eye["r"] * k * row.get("eyes", 1.0)
    look["eye"] = dict(eye, **colours.get("eye", {}))
    wing = dict(shape["wing"], **row.get("wing", {}))
    wing["chord"] = wing["chord"] * (k if "chord" not in row.get("wing", {}) else 1.0)
    fold = dict(shape["fold"], **row.get("fold", {}))
    share = fold.pop("share", None)
    fold = {key: (cm(v) if isinstance(v, (list, tuple)) else v * k) for key, v in fold.items()}
    if share:                                           # a folded wing is so much of its span, whatever its body
        fold["tip"] = _tip(fold["front"], fold["tip"], share * row["span"], _mid(look["rest"][-1]), dict(shape["tail"], **row.get("tails", {})), k)
    look["wing"] = dict(wing, fold=fold, **({"feathers": row["feathers"]} if "feathers" in row else {}))
    t = dict(shape["tail"], **row.get("tails", {}))
    look["tail"] = dict(t, long=tail, half=t["half"] * k, cover=t["cover"] * k)
    legs = dict(shape["legs"], **row.get("legs", {}))
    for key in ("r", "toe", "claw", "apart"):
        legs[key] *= k
    for key in ("heel", "foot", "knee"):
        if key in legs:
            legs[key] = cm(legs[key])
    if "foot_at" in legs:                               # its feet are where src/bird_body_plan.py puts the tree's top (PERCH_FOOT)
        legs["foot"] = [legs["foot"][0], -legs.pop("foot_at") * row["span"]]
    look["legs"] = dict(legs, **colours.get("legs", {}))
    perch = dict(shape["perch"], **row.get("perch", {}))
    look["perch"] = dict(perch, r=perch["r"] * k, long=perch["long"] * k, c=perch.get("c", "#6b5a48"), tilt=perch.get("tilt", 0.12))
    look["wing"].update(colours.get("wing", {}))
    look["tail"].update(colours.get("tail", {}))
    plumes = [dict(q, long=q["long"] * k, half=q["half"] * k) for q in row.get("plumes", shape.get("plumes", []))]
    if plumes:
        look["plumes"] = plumes
    look["paint"] = colours["paint"]
    return _round(look)


#: For a bird with no row (one added to the catalogue after these): a plain one of its build.
PLAIN = {"passerine": "melospiza melodia", "woodpecker": "dryobates pubescens", "hummer": "archilochus colubris",
         "raptor": "buteo jamaicensis", "owl": "bubo virginianus", "grouse": "bonasa umbellus",
         "crane": "grus canadensis", "duck": "anas clypeata", "goose": "anser caerulescens"}


@functools.lru_cache(maxsize=None)
def look_for(scientific_name: str, build: str = "passerine"):
    """How the bird is built and coloured, or None where neither it nor its build has a row."""
    sci = " ".join((scientific_name or "").strip().lower().split()[:2])
    key = sci if sci in BIRDS else PLAIN.get(build, "")
    if key not in BIRDS or key not in bird_plumage.PLUMAGE:
        return None
    return _built(BIRDS[key], bird_plumage.colours_of(key))
