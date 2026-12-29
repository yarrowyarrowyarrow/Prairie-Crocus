"""
pdf_height_map.py — the PDF's height page (V3.89, F303; on ``pdf_sheet`` since
V5.11, F415).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

Draws ``height_map.HeightMap``, after the drawings of where each plant goes:
what is drawn pale underneath, each plant a disc as wide as it grows in its
height's colour, where the beds are seen from in words, a scale bar, a north
arrow and a key with counts. The model decides everything; this only draws it,
so a test can read the model without Qt.
"""

from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPen, QPolygonF

from src.pdf_sheet import (
    BODY, HEADING, MARK, MUTED, SMALL, Block, Paper, scale_and_north, wide,
    wrapped,
)

#: The page's words: what the drawing shows, never that the plan was graded
#: (a hand-placed design is drawn the same way).
TITLE = "Heights, once grown"
NOTE = "North is up."
LEAD = "Each plant as wide as it grows, and darker the taller."
#: Where the drawing names any (``height_map``'s labels).
NAMED = " The beds are seen from the places named."
SEEN_HEAD = "Beside where you stand"
SEEN_NOTE = "Within {m} m of each, and how tall the tallest grows"
SEEN_LINE = "The {noun}: {n} {plants}, to {tallest}"
#: What a drawing of the whole yard has over it and between it and its key: the
#: section's title, the scale bar and the way north (mm).
OVER, SCALE = 13.0, 9.6


def draw(paper: Paper, hm) -> None:
    """``hm`` (``height_map.HeightMap``) with its key and the lines on where it
    is seen from beneath."""
    from src.height_map import AREA_LOOK, COLOURS
    words = [_key(hm, COLOURS)] + ([_seen(hm)] if hm.seen else [])
    says = LEAD + (NAMED if hm.labels else "")
    lead = 3.0 + BODY.leading * len(wrapped(says, BODY, paper.width))
    beneath = SCALE + paper.measure(words)
    best = scale_for(paper, hm, paper.height - OVER - lead - beneath)
    paper.section(TITLE, NOTE,
                  need=OVER + lead + 0.85 * best * hm.height_m + beneath)
    paper.para(says, BODY)
    paper.y += 3.0
    k = scale_for(paper, hm, paper.left() - beneath)
    at = framed(paper, hm, k)
    p = paper.painter
    under(paper, hm, at, AREA_LOOK)
    for x, y, r, band in hm.discs:                         # biggest first
        disc(paper, at(x, y), max(0.35, r * k), band, COLOURS)
    for q, said, angle in _labels(hm, at, k):
        paper.middle(q.x(), q.y(), said, MARK._replace(ink=MUTED),
                     halo="#ffffff", turn=angle)
    p.restore()
    paper.y += hm.height_m * k + 1.6
    scale_and_north(paper, paper.width, paper.y, k)
    paper.y += SCALE - 1.6
    paper.flow(words)


def scale_for(paper: Paper, hm, room: float) -> float:
    """The most millimetres to the metre ``hm`` can be drawn at in ``room``."""
    return max(0.01, min(paper.width / max(hm.width_m, 0.001),
                         room / max(hm.height_m, 0.001)))


def _labels(hm, at, k: float) -> list:
    """``[(where, words, turned)]``: each word once within reach of itself, clear
    of the others, and off the plants where there is room beside what it names.
    The example park's paths are sixty pieces and said "path" sixty times, one
    on top of another."""
    from src.plan_drawing import REACH_M
    from src.planting_places import Taken
    plants, taken, out = Taken(), Taken(), []
    for x, y, r, _band in hm.discs:
        q, half = at(x, y), max(0.35, r * k) * 0.8
        plants.take((q.x() - half, q.y() - half, q.x() + half, q.y() + half))
    left, right = at(0, 0).x(), at(hm.width_m, 0).x()
    said: list = []
    for x, y, words, angle in hm.labels:
        if any(w == words and math.dist((x, y), was) < REACH_M
               for w, was in said):
            continue
        across, down = wide(words, MARK) / 2 + 0.6, 1.9
        if angle % 180:
            across, down = down, across
        q, spots = at(x, y), []
        q = QPointF(min(max(q.x(), left + across), right - across), q.y())
        for dx, dy in ((0, 0), (0, -3.6), (0, 3.6), (across + 2.4, 0),
                       (-across - 2.4, 0)):
            box = (q.x() + dx - across, q.y() + dy - down,
                   q.x() + dx + across, q.y() + dy + down)
            if taken.free(box):
                spots.append((not plants.free(box), len(spots), box))
            if angle % 180:
                break                             # the street's words stay put
        if spots:
            box = min(spots)[2]
            taken.take(box)
            said.append((words, (x, y)))
            out.append((QPointF((box[0] + box[2]) / 2, (box[1] + box[3]) / 2),
                        words, angle))
    return out


def framed(paper: Paper, hm, k: float, left=None):
    """Clip the painter to ``hm``'s frame at ``k`` mm to a metre, in the middle
    of the page or ``left`` mm across it (the caller restores it), and return
    ``at(x, y)``: the drawing's metres on the paper."""
    w, h = hm.width_m * k, hm.height_m * k
    left = (paper.width - w) / 2.0 if left is None else left
    foot = paper.y + h
    p = paper.painter
    p.save()
    p.setClipRect(QRectF(left, paper.y, w, h))

    def at(x, y) -> QPointF:
        return QPointF(left + x * k, foot - y * k)
    return at


def under(paper: Paper, hm, at, look_of: dict) -> None:
    """What is drawn on the lot, and its outline, before any plant."""
    from src.height_map import LINE_LOOK
    p = paper.painter
    for look, xy in hm.areas:
        fill, edge = look_of.get(look, look_of["other"])
        p.setPen(QPen(QColor(edge), 0.22, Qt.PenStyle.DashLine
                      if look == "canopy" else Qt.PenStyle.SolidLine))
        p.setBrush(QColor(fill) if fill else Qt.BrushStyle.NoBrush)
        p.drawPolygon(QPolygonF([at(*q) for q in xy]))
    p.setBrush(Qt.BrushStyle.NoBrush)
    for look, pts in hm.lines:
        p.setPen(QPen(QColor(LINE_LOOK.get(look, "#9a9a9a")),
                      0.2 if look == "tick" else 0.6))
        p.drawPolyline(QPolygonF([at(*q) for q in pts]))
    if len(hm.boundary) >= 3:
        p.setPen(QPen(QColor("#4c4c4c"), 0.4))
        p.drawPolygon(QPolygonF([at(*q) for q in hm.boundary]))


def disc(paper: Paper, centre: QPointF, radius: float, band: str,
         colours: dict) -> None:
    p = paper.painter
    p.save()
    if band == "own":
        p.setOpacity(0.55)
    p.setPen(QPen(QColor("#ffffff" if band != "unknown" else "#555555"), 0.16))
    p.setBrush(QColor(colours.get(band, "#ffffff")))
    p.drawEllipse(centre, radius, radius)
    p.restore()


def _key(hm, colours) -> Block:
    """The bands in one column, each with its count, words in the text ink."""
    total = sum(n for _b, _w, n in hm.key)
    block = Block().add(f"Key: {total:,} plant{'' if total == 1 else 's'} by "
                        "how tall they grow", HEADING)
    for band, words, count in hm.key:
        def swatch(paper, x, y, _w, band=band):
            disc(paper, QPointF(x + 2.0, y + 3.0), 1.8, band, colours)
        block.draw(0.0, swatch).add(f"{words}: {count:,}", BODY, indent=6.0,
                                    above=0.6)
    return block


def _seen(hm) -> Block:
    """One line for each place the beds are seen from: how many of the banded
    plants stand beside it and how tall the tallest grows."""
    from src.height_map import height_words
    from src.sight_lines import BESIDE_M
    block = Block().add(SEEN_HEAD, HEADING).add(
        SEEN_NOTE.format(m=f"{BESIDE_M:g}"), SMALL)
    for noun, count, tallest in hm.seen:
        block.add(SEEN_LINE.format(
            noun=noun, n=count, plants="plant" if count == 1 else "plants",
            tallest=height_words(tallest)), BODY, above=0.6)
    return block
