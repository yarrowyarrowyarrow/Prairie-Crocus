"""
mammal_forms.py: which body each of the catalogue's small mammals has in the 3D
preview, how large it is, how it is coloured and where it goes (V5.49, F119).

Design principle P9 (ranges and confidence, never false precision) and P13 (a garden
has to be loved) — see docs/DESIGN_PHILOSOPHY.md. Until V5.49 one bat and one mouse
stood for all six, in a colour picked by a word in the name, and every one of them was
20 cm long: a Masked Shrew is six. The viewer now has a body for a mouse, a vole, a
shrew and a bat (``html/scene3d/21m-mammals.js``), and **this table says what makes one
of them that kind**. The viewer knows no species, only what it is told here.

What a row is, and what it is not:

* **Sizes are typical ones, and the caption says so** (*body about 9 cm*). A mouse's is
  its head and body without the tail, a bat's the span of its wings. They lie inside the
  ranges of the field accounts named in ``docs/plans/V5.49-the-yard-at-night.md``, and
  they are nobody's measurement: nothing here goes into the catalogue, a list or a score.
* **Colours and proportions are read off photographs**, those the plan names and the
  app's own where it shows the living animal. A likeness, not a record.

Every mammal of the catalogue needs a row (``tests/test_mammal_forms.py``): one that has
none is drawn as the plainest of its sort, for a scene must not fail for it.

Qt-free and DB-free.
"""

from __future__ import annotations

import math
import random

from src.geometry import in_ring


def _ground(form: str, body: float, tail_mm: float, **look) -> dict:
    """One that runs on the ground: its body and its tail in millimetres."""
    return {"form": form, "mm": body, "look": {"tail_long": round(tail_mm / body, 3), **look}}


def _bat(span: float, body: float, tail: float, grams: float, **look) -> dict:
    """A bat: the span of its wings, its head and body, and its tail in the skin
    between its legs, all in millimetres, and its weight."""
    return {"form": "bat", "mm": span, "grams": grams,
            "look": {"body": round(body / span, 3), "tail": round(tail / span, 3), **look}}


# What the viewer reads of a look (21m-mammals.js). On the ground: `back`, `side`,
# `flank` (the line over the belly), `belly`, `face`, `nose`, `ear` and its `rim`,
# `foot`, `tail` above and `under` it, `tip` (a dark end to it), `dark` and `pale` with
# `grizzle` (the share of hairs that are the one or the other), `tail_hair` (how hairy
# its tail is), `chin` (as brown as its face), `hop` (of its own length, as it runs) and
# `pace` (m/s). In the air: `fur` and the `tip` of its hairs, `frost` (how many of them
# stand out silver), `belly`, `face`, `ear` with its width and height (of its head and
# body), `skin` and `bone`.
FORMS = {
    # Buff to grizzled brown over a belly as white as paper, large thin ears, large eyes,
    # white feet, and a slim tail as long as itself, dark above and white below.
    "Peromyscus maniculatus": _ground(
        "mouse", 90, 80, back="#55412f", side="#7f6241", flank="#a87f52",
        belly="#efe8dc", face="#876a4a", nose="#c69a8b", ear="#6a5748", rim="#cdbba6",
        foot="#e8d5c8", tail="#4a3a2f", under="#e6dccd", eye="#0b0908", dark="#33261c",
        pale="#c9a271", grizzle=0.2, tail_hair=0.7, hop=0.28, pace=1.3),
    # Stout, blunt and golden brown with grey below, its ears lost in its fur, a small
    # eye and a short tail. It runs low, along runways of its own.
    "Microtus pennsylvanicus": _ground(
        "vole", 120, 45, back="#4c3a26", side="#6c5535", flank="#7d6643",
        belly="#9c9486", face="#6a5338", nose="#5a463d", ear="#6a5644", rim="#6a5644",
        foot="#8f7368", tail="#3d3027", under="#8d8375", eye="#0b0908", dark="#2b2017", chin=True,
        pale="#a98f60", grizzle=0.26, tail_hair=0.5, hop=0.05, pace=0.7),
    # A long snout that moves all the while, pin-prick eyes, velvet of grey-brown and a
    # tail dark at its tip.
    "Sorex cinereus": _ground(
        "shrew", 60, 41, back="#54473b", side="#6b5d4e", flank="#7c6e5e",
        belly="#c4bdb0", face="#63543f", nose="#b78b7c", ear="#7a6656", rim="#7a6656",
        foot="#8d7869", tail="#54463a", under="#b3a594", tip=True, eye="#0b0908",
        dark="#3a2f27", pale="#8b7b68", grizzle=0.1, tail_hair=0.8, hop=0.04, pace=0.8),
    # Bronze fur whose hairs are paler at the tip, a dark bare face, ears of a middling length.
    "Myotis lucifugus": _bat(
        240, 50, 38, 8, fur="#5f4128", tip="#b0814e", belly="#8f7456", face="#2c201a",
        ear="#33271f", skin="#3a2c25", bone="#5d4536", ear_wide=0.17, ear_high=0.27),
    # The large brown one: chocolate to golden, a broad snout, broad black ears, black wings.
    "Eptesicus fuscus": _bat(
        330, 72, 46, 18, fur="#573520", tip="#996439", belly="#8a6746", face="#1f1612",
        ear="#211813", skin="#29201c", bone="#463430", ear_wide=0.2, ear_high=0.24),
    # Black fur frosted with silver down its back, short round ears.
    "Lasionycteris noctivagans": _bat(
        290, 62, 40, 11, fur="#1e1817", tip="#cbc6bf", belly="#3a312e", face="#1b1513",
        ear="#272020", skin="#2a2220", bone="#4a3a34", frost=1.0, ear_wide=0.21,
        ear_high=0.2),
}

#: The plainest of each sort, for one that has no row.
_PLAIN = {"bat": "Myotis lucifugus", "vole": "Microtus pennsylvanicus",
          "shrew": "Sorex cinereus", "mouse": "Peromyscus maniculatus"}


def _row(scientific_name: str, common_name: str = "") -> dict:
    own = FORMS.get(" ".join((scientific_name or "").split()[:2]))
    if own:
        return own
    name = (common_name or "").lower()
    return FORMS[_PLAIN[next((w for w in ("bat", "vole", "shrew") if w in name), "mouse")]]


def appearance(scientific_name: str, common_name: str = "") -> dict:
    """What the viewer builds it from: ``{kind, form, mm, look}``."""
    row = _row(scientific_name, common_name)
    return {"kind": "mammal", "form": row["form"], "mm": row["mm"], "look": dict(row["look"])}


def flies(scientific_name: str, common_name: str = "") -> bool:
    return _row(scientific_name, common_name)["form"] == "bat"


def flight_args(scientific_name: str, common_name: str = "") -> dict:
    """A bat's span and weight, for ``flight_model.flight_for``."""
    row = _row(scientific_name, common_name)
    return {"span_mm": row["mm"], "mass_g": row["grams"]} if row["form"] == "bat" else {}


# ── Where it goes ────────────────────────────────────────────────────────────

#: How far outside the crown of its tree a bat flies round it, and how high over the
#: ground, metres: where a person sees it. An estimate: it is where these three hunt,
#: along the edge of trees and over what is open.
BAT_OUT_M = (1.3, 2.8)
BAT_UP_M = (2.4, 5.5)
#: How many places its round has, and so how round it is.
BAT_PLACES = 8
#: How far from the foot of its plant a small one goes, metres, and to how many places.
NEAR_M = (0.35, 1.1)
NEAR_PLACES = 3


def _part(seed: int, k: int) -> float:
    """A share, 0 to 1, that is this animal's own and the same every time."""
    return random.Random(seed * 1009 + k).random()


def bat_round(tree: dict, seed: int) -> list:
    """Places about its tree, outside the crown, a little higher here and lower
    there: ``[[x, y, height over the ground], …]``."""
    crown = max(0.5, float(tree.get("canopy_m") or 1.0)) / 2.0
    start, way = _part(seed, 1) * 2 * math.pi, 1 if seed % 2 else -1
    out = []
    for k in range(BAT_PLACES):
        a = start + way * k * 2 * math.pi / BAT_PLACES
        r = crown + BAT_OUT_M[0] + (BAT_OUT_M[1] - BAT_OUT_M[0]) * _part(seed, 10 + k)
        h = BAT_UP_M[0] + (BAT_UP_M[1] - BAT_UP_M[0]) * _part(seed, 30 + k)
        out.append([round(tree["x"] + math.cos(a) * r, 2),
                    round(tree["y"] + math.sin(a) * r, 2), round(h, 2)])
    return out


def about(plant: dict, seed: int) -> list:
    """Places on the ground about the foot of its plant, where it runs from the one to
    the next and stops: ``[[x, y, 0.0], …]``."""
    half = max(0.1, float(plant.get("canopy_m") or 0.4) / 2.0)
    start, out = _part(seed, 2) * 2 * math.pi, []
    for k in range(NEAR_PLACES):
        a = start + (k + 0.6 * _part(seed, 50 + k)) * 2 * math.pi / NEAR_PLACES
        r = min(half, 1.0) + NEAR_M[0] + (NEAR_M[1] - NEAR_M[0]) * _part(seed, 70 + k)
        out.append([round(plant["x"] + math.cos(a) * r, 2),
                    round(plant["y"] + math.sin(a) * r, 2), 0.0])
    return out


def _in_water(scene: dict, x: float, y: float) -> bool:
    return any(s.get("kind") == "water" and len(s.get("ring") or ()) > 2
               and in_ring(x, y, s["ring"]) for s in (scene or {}).get("surfaces") or ())


def place(creature: dict, anchor: dict, visits: list, seed: int, scene: dict,
          stops: list) -> None:
    """Give a mammal of the scene its round. A bat has its tree and the air about it;
    one on the ground has places about its plant and at the foot of the others that
    feed it near by, and none of them in a pond."""
    if creature["app"]["form"] == "bat":
        route = bat_round(anchor, seed)
        named = [stops[0]] + [None] * (len(route) - 1)
    else:
        route, named = [], []
        for i, (q, stop) in enumerate(zip(visits, stops)):
            for k, spot in enumerate(about(q, seed + 31 * i)[:None if i == 0 else 1]):
                if not _in_water(scene, spot[0], spot[1]):
                    route.append(spot)
                    named.append(stop if k == 0 or stop not in named else None)
        if not route:
            route, named = [[round(anchor["x"], 2), round(anchor["y"], 2), 0.0]], stops[:1]
    creature["x"], creature["y"], creature["h"] = route[0]
    creature["route"], creature["stops"] = route, named
    creature["_fixed"] = True                    # the spacing leaves it where it is
