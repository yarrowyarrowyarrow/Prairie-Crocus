"""
src/scene_water.py — a downspout's water, for the 3D's rain moment (V4.15,
F330; ``docs/plans/V4.15-the-house-working.md``).

Design principle P5 (perception is constructed: make invisible ecology
visible) — see docs/DESIGN_PHILOSOPHY.md. Water off a roof is the most
invisible thing in a yard until it is somewhere it should not be. The Water
page traces it (``src/runoff.py``, in ``src/runoff_flow.py``'s worker, on the
City's heights); this hands the same traces to the 3D, where *Rain* in Look
lets it fall and run along them.

Nothing is worked out here: ``build_scene`` may not reach the network, and
the heights are a network fetch, so the window hands over the results the
Water page already has. A downspout whose path is not known (too flat, no
heights) is drawn as water pooling where it lands, and said to be, never
with an invented path (P9). The words are a few over the picture
(``runoff_words.brief``); the Water page's sentences are the Yard tab's.

Qt-free, DB-free and network-free.
"""

from __future__ import annotations

from typing import Optional

from src import runoff, runoff_words
from src.projection import Projector


def for_scene(results, origin: Optional[dict]) -> list:
    """Each downspout's water in the scene's metres: ``{"spout", "start",
    "path", "ends", "barrels", "words"}``, ``spout`` the downspout, ``start``
    where its water lands, ``path`` the run from there (empty when not
    known). ``[]`` with no origin."""
    if not origin:
        return []
    proj = Projector(float(origin["lat"]), float(origin["lng"]))

    def xy(p):
        x, y = proj.to_xy(float(p[0]), float(p[1]))
        return [round(x, 2), round(y, 2)]

    out = []
    for r in results or []:
        try:
            spout = xy(r.spout) if r.spout is not None else xy(r.start)
            path = [xy(p) for p in r.path or []] \
                if r.ends not in (runoff.FLAT, runoff.UNKNOWN) else []
            out.append({"spout": spout, "start": xy(r.start), "path": path,
                        "ends": r.ends, "barrels": int(r.barrels or 0),
                        "words": runoff_words.brief(r)})
        except (TypeError, ValueError, KeyError, AttributeError):
            continue
    return out
