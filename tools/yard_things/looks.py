"""looks.py: every sheet the yard's things wear, by name: how it is made, how much of the world it is,
and what the viewer has to know of it (`html/assets/things/things.json`, "looks")."""
from __future__ import annotations

import numpy as np

import stuff
import wood
from fields import field, mix, rgb, save


def _cuts(px=512):
    """Four cut ends on one sheet: two of old logs, one of a young branch, one of a sawn block."""
    four = [wood.cut(px, 3, 240, 3.2, 8, grey=0.42, crack=1.5), wood.cut(px, 8, 240, 2.6, 10, grey=0.56, crack=1.8),
            wood.cut(px, 15, 240, 4.4, 4, grey=0.30, heart="#7b5537", crack=0.6),
            wood.cut(px, 23, 240, 2.9, 5, early="#cbb08a", late="#a07c55", grey=0.18, crack=0.5)]
    out = []
    for k in range(3):
        a = [f[k] for f in four]
        out.append(np.concatenate([np.concatenate([a[2], a[3]], 1), np.concatenate([a[0], a[1]], 1)], 0))   # rows from the top
    return tuple(out)


def _cane(px=512, mm=0.35, seed=151):
    """Bamboo and reed (x along it): straw-coloured, finely lined, browned in places."""
    s = (px, px)
    line = field(s, seed, 0.7, 40.0, 6)
    big = field(s, seed + 1, 1.5, 3.0, 0, 9)
    spot = step_(field(s, seed + 2, 1.0, 2.0, 6, 60))
    c = mix(rgb("#c9ad78"), rgb("#9c7f52"), np.clip(0.4 + 0.26 * big + 0.12 * line, 0, 1))
    c = mix(c, rgb("#6f5637"), spot * 0.5) * (1 + 0.06 * line)[..., None]
    return c, 0.06 * line, np.clip(0.6 + 0.05 * line, 0, 1)


def step_(v):
    from fields import step
    return step(1.5, 2.6, v)


#: Each look: how it is made, how many metres one sheet of it is, how metal it is, how strong its relief.
LOOKS = {
    "cedar": dict(make=lambda: wood.boards(1024, 6, 11, grey=0.58, cracks=5), mm=1.0),
    "oak": dict(make=lambda: wood.boards(1024, 9, 37, ring=2.9, early="#8d6a49", late="#5f432d", grey=0.34, old="#8b8073", oldlate="#665b4f",
                                         knots=(0, 0), cracks=0, eaten=0.15, pores=0.9, pith=(16, 60), aside=(70, 170), wander=2.5), mm=1.0),
    "slat": dict(make=lambda: wood.boards(1024, 8, 53, 0.8, ring=2.3, early="#9d7450", late="#78523a", grey=0.34, old="#a0968a", oldlate="#80756a", knots=(0, 0),
                                          cracks=1, eaten=0.07, pores=0.5, fibre=0.05, shine=0.55, pith=(14, 60), aside=(50, 170), wander=2.0, stain="#3a2a1e"), mm=0.8),
    "deal": dict(make=lambda: wood.boards(1024, 6, 71, ring=3.0, early="#c6a578", late="#9b7348", grey=0.40, old="#a79f93", oldlate="#8a8073", knots=(1, 3), cracks=4), mm=1.0),
    "bare": dict(make=wood.bare, mm=0.8),
    "bark": dict(make=wood.bark, mm=0.6),
    "twig": dict(make=wood.twig, mm=0.5),
    "char": dict(make=wood.char, mm=0.6),
    "cut": dict(make=_cuts, mm=240 / 512),
    "cane": dict(make=_cane, mm=0.35),
    "rust": dict(make=stuff.rust, mm=0.7, metal=0.35),
    "zinc": dict(make=stuff.zinc, mm=0.7, metal=0.75),
    "iron": dict(make=stuff.iron, mm=0.6, metal=0.15),
    "brass": dict(make=stuff.brass, mm=0.4, metal=0.85),
    "paint": dict(make=stuff.paint, mm=0.9),
    "concrete": dict(make=stuff.concrete, mm=1.0),
    "granite": dict(make=stuff.granite, mm=0.9),
    "flag": dict(make=stuff.flag, mm=0.9),
    "compost": dict(make=stuff.compost, mm=0.8),
    "ash": dict(make=stuff.ash, mm=0.8),
    "glass": dict(make=stuff.glass, mm=2.0),
}


def size_m(name):
    """How many metres of the world one sheet of a look is."""
    spec = LOOKS[name]
    px = {"cut": 1024}.get(name) or {"zinc": 512, "iron": 512, "paint": 512, "concrete": 512, "twig": 512, "char": 512, "cane": 512,
                                      "ash": 512, "brass": 256, "glass": 128}.get(name, 1024)
    return px * spec["mm"] / 1000


def write(folder, name):
    spec = LOOKS[name]
    colour, relief, rough = spec["make"]()
    save(folder, name, colour, relief, rough, spec["mm"])
    return colour.shape[0]
