"""
pdf_plan_drawing.py — the design PDF's keyed plan (V4.31, F351; on ``pdf_sheet``
since V5.11, F415).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

Draws ``plan_drawing.PlanDrawing`` ahead of the ground's preparation: the lot
from above with its paths, beds and things placed, each plant a dot in a green
as dark as it grows tall, the trees already standing as crowns, a number on
each named place, a scale bar, a north arrow, a legend and the key. The model
decides everything; this only draws it. A key too long for the page goes on
to the next, so nothing is cut off.
"""

from __future__ import annotations

import math

from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QColor, QPen

from src.pdf_height_map import OVER, SCALE, framed, scale_for, under
from src.pdf_sheet import (
    BODY, INK, MARK, SMALL, STRONG, Block, Paper, scale_and_north, wide,
)

TITLE = "Your yard, place by place"
NOTE = "North is up. Each number is named {where} the drawing."
#: The plants' greens, light to dark by how tall they grow, as the park's
#: hand-drawn sheet coloured them; white for a height not recorded.
GREENS = {"low": "#b4d99b", "mid": "#6aab4f", "tall": "#2f6b25",
          "own": "#1d4a17", "unknown": "#ffffff"}
#: Each drawn area's (fill, outline), firmer than the height page's.
AREA_LOOK = {"building": ("#d0d0d0", "#6f6f6f"),
             "path": ("#ebe3d2", "#a8976f"),
             "lawn": ("#e3efd3", "#93b178"),
             "bed": ("#f7f0de", "#b39a69"),
             "dug": ("#d9ebe4", "#5f9a8b"),
             "channel": ("#cfe1ea", "#6f93a5"),
             "water": ("#d7e7ee", "#7fa3b3"),
             "other": ("#e6e6e6", "#8c8c8c"),
             "canopy": ("#e2edd9", "#9fb98f")}
_COLUMNS, _GUTTER = 3, 6.0
#: Half a number's white circle (mm).
_ROUND = 2.7
#: The drawing stops above its key where that leaves it this tall (mm); a key
#: too long for that runs on to the next page, and the drawing takes this share
#: of its own.
LEAST, _ALONE = 105.0, 0.78
#: A lot much taller than it is wide stands down the left of the page with its
#: key at its right, in columns this wide (mm), where it is this much larger so.
_COLUMN, _LARGER = 56.0, 1.2


def draw(paper: Paper, project: dict) -> bool:
    """The keyed plan, when the design names anything; ``False`` when it is
    left out."""
    from src.plan_drawing import build_plan_drawing
    pd = build_plan_drawing(project)
    if not pd.key:
        return False
    hm = pd.under
    key = [_named(e) for e in pd.key]
    tall = SCALE + 9.0 + paper.measure(key, _COLUMNS, _GUTTER)

    def scale(room: float) -> float:
        """Above its key where that leaves it tall enough to read; else the key
        runs on to the next page, and this one is the drawing's."""
        beneath = room - tall
        return scale_for(paper, hm, beneath if beneath >= min(
            LEAST, scale_for(paper, hm, room) * hm.height_m)
            else (room - SCALE) * _ALONE)
    best = scale(paper.height - OVER)
    k, columns = _beside(paper, pd, key, paper.height - OVER)
    if k > _LARGER * best:
        paper.section(TITLE, NOTE.format(where="beside"), sheet=True)
        top, over = paper.y, hm.width_m * k + 1.5 * _GUTTER
        foot = _drawn(paper, pd, k, 0.0)
        paper.y = top
        _legend(paper, pd, over)
        paper.y += 4.0
        paper.flow(key, columns, _GUTTER, over, paper.width - over)
        paper.y = max(paper.y, foot)
        return True
    paper.section(TITLE, NOTE.format(where="below"),
                  need=OVER + 0.85 * best * hm.height_m + 20 + min(tall, 40.0))
    paper.y = _drawn(paper, pd, scale(paper.left()), None) - 1.4
    _legend(paper, pd)
    paper.y += 4.0
    paper.flow(key, _COLUMNS, _GUTTER)
    return True


def _beside(paper: Paper, pd, key: list, room: float) -> tuple:
    """``(mm to the metre, columns)``: the largest the drawing can be down the
    left of a page with its whole key at its right; ``(0, 0)`` where it cannot
    be."""
    hm = pd.under
    k = (room - SCALE) / hm.height_m
    while k * hm.height_m > LEAST:
        width = paper.width - 1.5 * _GUTTER - k * hm.width_m
        columns = int((width + _GUTTER) // (_COLUMN + _GUTTER))
        if columns > 0 and 4.0 + _legend(paper, pd, 0.0, width, write=False) + (
                paper.measure(key, columns, _GUTTER, width)) <= room:
            return k, columns
        k *= 0.97
    return 0.0, 0


def _drawn(paper: Paper, pd, k: float, left) -> float:
    """The lot at ``k``, its plants and its numbers, with its scale and the way
    north under it. Returns how far down the page that came."""
    hm = pd.under
    at = framed(paper, hm, k, left)
    under(paper, hm, at, AREA_LOOK)
    p = paper.painter
    for x, y, r, band in hm.discs:                         # biggest first
        p.setPen(QPen(QColor("#555555" if band == "unknown" else "#ffffff"),
                      0.1))
        p.setBrush(QColor(GREENS.get(band, "#ffffff")))
        rad = max(0.3, min(r, 2.0) * k * 0.55)
        p.drawEllipse(at(x, y), rad, rad)
    _marks(paper, pd, at)
    p.restore()
    foot = paper.y + hm.height_m * k + 1.6
    scale_and_north(paper, paper.width if left is None
                    else max(hm.width_m * k, 50.0), foot, k)
    return foot + SCALE - 1.6


def _mark(paper: Paper, x: float, y: float, number: int) -> None:
    """A number in a white circle, readable over any fill."""
    p = paper.painter
    p.setPen(QPen(QColor(INK), 0.25))
    p.setBrush(QColor("#ffffff"))
    r = max(_ROUND, wide(str(number), MARK) / 2 + 0.7)
    p.drawEllipse(QPointF(x, y), r, _ROUND)
    paper.middle(x, y, str(number), MARK)


def _marks(paper: Paper, pd, at) -> None:
    """Every number once, on the first of its pieces with room for it, else
    just beside its first; then on its other pieces where there is room."""
    placed: list = []
    hm, edge = pd.under, _ROUND + 0.3
    a, b = at(0, hm.height_m), at(hm.width_m, 0)

    def inside(q) -> QPointF:
        """``q``, with its whole circle on the drawing: the house next door
        shows by its near wall alone."""
        return QPointF(min(max(q.x(), a.x() + edge), b.x() - edge),
                       min(max(q.y(), a.y() + edge), b.y() - edge))

    def free(q) -> bool:
        return all(math.dist((q.x(), q.y()), (r.x(), r.y()))
                   >= 2 * _ROUND + 0.5 for r in placed)

    def beside(q):
        """Spots round ``q``, nearest first: a fire pit stands in the middle of
        the fire circle, and each has a number."""
        for far in (1.1, 1.6, 2.2):
            for n in range(12):
                a = n / 12 * math.tau
                yield inside(QPointF(q.x() + far * 2 * _ROUND * math.cos(a),
                                     q.y() + far * 2 * _ROUND * math.sin(a)))

    for number, pts in pd.marks:
        pieces = [inside(at(*pt))
                  for pt in (pts[0], *pd.pieces.get(number, ()))]
        placed.append(next(filter(free, pieces), None)
                      or next(filter(free, beside(pieces[0])), pieces[0]))
        _mark(paper, placed[-1].x(), placed[-1].y(), number)
    for number, pts in pd.marks:
        for pt in pts[1:]:
            q = inside(at(*pt))
            if free(q):
                placed.append(q)
                _mark(paper, q.x(), q.y(), number)


def _legend(paper: Paper, pd, left: float = 0.0, width: float = 0.0, *,
            write: bool = True) -> float:
    """The plants' greens with their heights and counts, and the trees already
    standing, along a line, or as many as ``width`` needs. Returns how tall it
    is; ``write`` off only measures it."""
    items = [(GREENS[b], f"{words} ({n:,})") for b, words, n in
             pd.under.key if n]
    if pd.trees:
        items.append((AREA_LOOK["canopy"][0],
                      f"Trees already standing ({pd.trees:,})"))
    x = y = 0.0
    width = width or paper.width - left
    how = SMALL._replace(ink=INK)
    for colour, words in items:
        need = 4.6 + wide(words, how)
        if x > 0 and x + need > width:
            x, y = 0.0, y + how.leading + 0.6
        if write:
            p = paper.painter
            p.setPen(QPen(QColor("#555555"), 0.14))
            p.setBrush(QColor(colour))
            p.drawEllipse(QPointF(left + x + 1.7,
                                  paper.y + y + how.leading / 2), 1.5, 1.5)
            paper.write(left + x + 4.6, paper.y + y, words, how)
        x += need + 5.0
    tall = y + how.leading if items else 0.0
    if write:
        paper.y += tall
    return tall


def _named(e) -> Block:
    """One place: its number, its name, its size and what is planted in it."""
    from src.plan_drawing import key_lines
    name, holds, most = key_lines(e)

    def mark(paper, x, y, _w):
        _mark(paper, x + _ROUND + 0.4, y + 2.6, e.number)
    block = Block(after=2.6).draw(0.0, mark).add(name, STRONG, indent=7.6)
    if holds:
        block.add(holds, SMALL._replace(ink=INK), indent=7.6)
    if most:
        block.add(most, SMALL, indent=7.6)
    return block
