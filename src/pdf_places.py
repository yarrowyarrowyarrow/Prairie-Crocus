"""
pdf_places.py — the printed plan's *Where each plant goes*: every bed drawn on
its own, large, with its edge, its grid and its key (F415, V5.11;
docs/plans/V5.11-a-plan-to-read-outdoors.md).

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

This is the page a person kneels beside with a tape measure. ``planting_places``
decides what is in each place and where every number stands; this decides how
large a place is drawn and draws it:

* as large as the width of the paper lets it be, with its key beneath, or beside
  it where it is a tall one;
* **cut into parts where too few plants would have a number of their own**
  (:data:`CLEAR`), each part saying which it is, with the grid's figures running
  on from one to the next;
* as many to a sheet as it holds: a later bed that fits what is left of one is
  drawn there sooner than on a sheet by itself. None is split over the foot.

Colour is never the only thing that says something: every plant has its number,
and the page reads the same in black and white.
"""

from __future__ import annotations

import math
from typing import NamedTuple

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainterPath, QPen, QPolygonF

from src import planting_places as pp
from src.geometry import in_ring
from src.pdf_sheet import (
    BODY, HEAD, HEADING, INK, MARK, SMALL, STRONG, Block, Paper, fitted, folded,
    wide,
)
from src.planting_spacing import spacing_words

TITLE = "Where each plant goes"
LEAD = ("Each plant is where it stands, as wide as it grows, with its number "
        "from the shopping list. {square} Measure in from the corner marked 0.")
TIED = "A line joins a plant to one of its kind that has the number."

#: What lies beside a bed, pale: (fill, edge), by ``height_map``'s looks.
LOOKS = {"building": ("#dfdfdb", "#8b8b86"), "path": ("#f1ebdd", "#c0b394"),
         "lawn": ("#eaf2e1", "#b1c59e"), "bed": ("#f8f4e8", "#cbbd95"),
         "dug": ("#deeee8", "#7fae9f"), "channel": ("#d3e4ec", "#7f9fae"),
         "water": ("#dbe9f0", "#8fb0be"), "other": ("#eeeeeb", "#b0b0aa")}
LINES = {"built": ("#77776f", 0.7), "hedge": ("#7f9f6d", 1.6),
         "line": ("#a3a39b", 0.5), "lot": ("#6b6b66", 0.35),
         "tick": ("#7f9fae", 0.2)}
_GROUND, _EDGE, _GRID = "#fffdf7", "#55703f", "#d6ddcf"
#: The paper round a drawing (mm): the grid's figures at the left and the foot,
#: and a band all round where what lies beside the bed shows.
LEFT_MM, FOOT_MM, BAND_MM = 6.0, 5.0, 5.0
#: A drawing is no larger than this (mm to the metre), however small the bed.
MOST_MM = 40.0
#: Plants this far apart on the paper are as easy to read as they will get.
AMPLE_MM = 12.0
#: A drawing can be read when this share of its plants have their own number.
CLEAR = 0.82
#: A place is cut into no more parts than this.
MOST_PARTS = 12
#: A drawing this much smaller than it could be, for the sake of its key, is
#: drawn without it, and the key follows.
LEAST_OF_IT = 0.4
_GUTTER, _BESIDE_MM = 8.0, 84.0
_ROW, _MORE = 5.3, 4.3                  # a key's row, and each further line of it
_HEAD_MM = 14.0                         # a place's name and its small plan
_AFTER = 7.0


class Fit(NamedTuple):
    """How a place is drawn: millimetres to the metre, and where its key is."""
    k: float
    beside: bool
    tall: float              # the drawing with its figures (mm)
    key: float               # the key (mm)
    after: bool = False      # the key is too long for a sheet with a drawing on
                             # it, and follows down the next

    @property
    def height(self) -> float:
        """What has to be on one sheet."""
        if self.after:
            return _HEAD_MM + self.tall
        return _HEAD_MM + (max(self.tall, self.key) if self.beside
                           else self.tall + 2.5 + self.key)


# ── How large ───────────────────────────────────────────────────────────────

def _number_room(place) -> float:
    """How far in a key's names start: past its widest number."""
    return 2 * max((mark_half(e.number) for e in place.key), default=0) + 1.8


def _key_rows(place, width: float) -> list:
    """``[(entry, its name's lines)]`` in a column of ``width``."""
    key = place.key
    most = max((e.here for e in key), default=0)
    room = (width - _number_room(place) - wide("0.35 m apart", SMALL) - 3
            - max(wide("×999", BODY), wide(f"×{most:,}", STRONG)))
    return [(e, folded(e.name, BODY, room)) for e in key]


def _key_height(rows: list, columns: int) -> float:
    heights = [_ROW + _MORE * (len(lines) - 1) for _e, lines in rows]
    return max((sum(c) for c in _columns(heights, columns)), default=0.0)


def _columns(heights: list, columns: int) -> list:
    """``heights`` in order down ``columns``, as even as they go."""
    if columns == 1:
        return [heights]
    whole, best = sum(heights), None
    for i in range(len(heights) + 1):
        a, b = sum(heights[:i]), whole - sum(heights[:i])
        if a >= b:
            best = i
            break
    best = len(heights) if best is None else best
    return [heights[:best], heights[best:]]


def fitted_to(place, width: float, height: float) -> Fit:
    """The largest ``place`` can be drawn in ``width`` by ``height`` mm: with its
    key beneath, or beside it where that lets it be larger or takes less paper.
    A bed of a hundred kinds has a key longer than the page, and then the
    drawing has the sheet to itself."""
    w, h = max(place.width_m, 0.3), max(place.height_m, 0.3)
    round_w, round_h = _left(place) + 2 * BAND_MM, FOOT_MM + 2 * BAND_MM
    near = pp.nearest(place)
    ample = max(AMPLE_MM / near if near else 0.0, 60.0 / w)
    out, key_beneath = [], 0.0
    for beside in (False, True):
        across = width - (_BESIDE_MM + _GUTTER if beside else 0.0)
        column = _BESIDE_MM if beside else (width - _GUTTER) / 2
        key = _key_height(_key_rows(place, column), 1 if beside else 2)
        key_beneath = key_beneath or key
        room = height - _HEAD_MM - (0.0 if beside else key + 2.5)
        k = min((across - round_w) / w, (room - round_h) / h, MOST_MM)
        if beside and key > height - _HEAD_MM:
            continue
        # A long bed takes the width of the page; a squarish one stops where
        # its plants are easy to tell apart.
        if w / h < 2:
            k = min(k, ample)
        out.append(Fit(k, beside, h * k + round_h, key))
    alone = min((width - round_w) / w, (height - _HEAD_MM - round_h) / h,
                MOST_MM, *([ample] if w / h < 2 else []))
    best = max(f.k for f in out)
    if best < LEAST_OF_IT * alone:
        return Fit(alone, False, h * alone + round_h, key_beneath, True)
    near_best = [f for f in out if f.k >= 0.92 * best]
    return min(near_best, key=lambda f: f.height)


def parts_of(place, width: float, height: float) -> list:
    """``[(part, Fit)]``: ``place`` whole where its numbers can be read, else in
    as few parts as let them."""
    whole = fitted_to(place, width, height)
    best, clearest = [(place, whole)], pp.clear(place, whole.k)
    if clearest >= CLEAR or len(place.here) < 12:
        return best
    for n in range(2, MOST_PARTS + 1):
        for across in range(1, n + 1):
            cuts = ([] if n % across else
                    pp.cut(place, across, n // across))
            if len(cuts) < 2:
                continue
            fits = [fitted_to(c, width, height) for c in cuts]
            # Every part at one size, so a hand's breadth is as far on each.
            k = min(f.k for f in fits)
            share = (sum(pp.clear(c, k) * len(c.here) for c in cuts)
                     / sum(len(c.here) for c in cuts))
            if share > clearest + 0.01:
                clearest = share
                best = [(c, resized(f, c, k)) for c, f in zip(cuts, fits)]
        if clearest >= CLEAR:
            break
    return best


def resized(fit: Fit, place, k: float) -> Fit:
    """``fit`` at ``k`` mm to the metre."""
    return fit._replace(k=k, tall=max(place.height_m, 0.3) * k
                        + FOOT_MM + 2 * BAND_MM)


def _left(place) -> float:
    """The room at the left for the grid's figures (mm)."""
    return max(LEFT_MM, 1.4 + wide(
        f"{math.ceil(place.foot_m + place.height_m):,}", SMALL))


def grid_step(place, k: float) -> int:
    """How many metres a square of the grid is, at ``k`` mm to the metre: as few
    as leave each figure along the foot room for itself."""
    room = max(6.5, 1.5 + wide(
        f"{math.ceil(place.left_m + place.width_m):,}", SMALL))
    return next((n * 10 ** power for power in range(7) for n in (1, 2, 5)
                 if n * 10 ** power * k >= room), 10 ** 7)


# ── The section ─────────────────────────────────────────────────────────────

def draw(paper: Paper, places: list, pmap) -> None:
    """Every place in ``places`` (``planting_places.places``), from the top of a
    sheet of its own."""
    if not places:
        return
    paper.section(TITLE, sheet=True)
    tall = paper.height - 10                   # under a continued sheet's line
    first = parts_of(places[0], paper.width, tall - 32)
    todo = first + [one for place in places[1:]
                    for one in parts_of(place, paper.width, tall)]
    steps = {grid_step(place, fit.k) for place, fit in todo}
    square = (f"Each square is {steps.copy().pop():,} m." if len(steps) == 1
              else "The squares are in metres.")
    tied = any(pp.numbered(place.spots, fit.k, _frame(place, fit.k))[1]
               for place, fit in todo)
    paper.para(LEAD.format(square=square) + (f" {TIED}" if tied else ""), BODY)
    paper.y += 1.5
    _colours(paper, pmap)
    lot, fresh = _lot(places), True
    while todo:
        n, fit = _next(todo, paper.left(), fresh)
        if n is None:
            paper.turn()
            fresh = True
            continue
        place, _fit = todo.pop(n)
        _draw_place(paper, place, fit, lot, len(steps) > 1)
        paper.y += _AFTER
        fresh = False


def _next(todo: list, room: float, fresh: bool) -> tuple:
    """Which of ``todo`` to draw in the ``room`` left, and how: the first, else
    the next whole place that fits, else on a fresh sheet the first made to. The
    parts of one place follow each other."""
    for n, (place, fit) in enumerate(todo):
        if n and place.parts > 1:
            continue
        fit = _settled(place, fit, room)
        if fit is not None:
            return n, fit
    if not fresh:
        return None, None
    place, fit = todo[0]
    over = fit.height - room
    return 0, resized(fit, place, max(0.2 * fit.k, fit.k - over
                                      / max(place.height_m, 0.3)))


def _settled(place, fit: Fit, room: float):
    """``fit`` where it fits ``room``: a place a little too tall is drawn a little
    smaller, while its plants keep their numbers, sooner than left for the next
    sheet. ``None`` where it will not go."""
    over = fit.height - room
    if over <= 0:
        return fit
    k = fit.k - over / max(place.height_m, 0.3)
    if k < 0.5 * fit.k or pp.clear(place, k) < max(
            CLEAR, pp.clear(place, fit.k) - 0.05):
        return None
    small = resized(fit, place, k)
    return small if small.height <= room + 0.01 else None


def _colours(paper: Paper, pmap) -> None:
    """What the colours are, in a line (``planting_map.colours_for``)."""
    x = 0.0
    for words, colour in getattr(pmap, "type_key", None) or []:
        need = 5.6 + wide(words, SMALL) + 5
        if x and x + need > paper.width:
            x, paper.y = 0.0, paper.y + 5.0
        disc(paper, x + 2.0, paper.y + 2.2, 1.9, colour)
        paper.write(x + 5.2, paper.y, words, SMALL._replace(ink=INK))
        x += need
    if x:
        paper.y += 9.0
    note = getattr(pmap, "colour_note", "")
    if note:
        paper.y -= 2.5
        paper.para(note, SMALL)
        paper.y += 3.0


# ── A plant ─────────────────────────────────────────────────────────────────

def pale(colour: str, by: float = 0.62) -> QColor:
    """``colour`` let down with white, so a number in ink reads on it."""
    c = QColor(colour) if QColor(colour).isValid() else QColor("#66bb6a")
    return QColor(*(round(v + (255 - v) * by)
                    for v in (c.red(), c.green(), c.blue())))


def disc(paper: Paper, x: float, y: float, r: float, colour: str,
         *, faint: bool = False) -> None:
    p = paper.painter
    if faint:
        p.setPen(QPen(QColor("#b9bdb4"), 0.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
    else:
        p.setPen(QPen(QColor(colour).darker(118), 0.25))
        p.setBrush(pale(colour))
    p.drawEllipse(QPointF(x, y), r, r)


def mark_half(number: int) -> float:
    """Half the width of :func:`number_mark`'s disc (mm)."""
    return max(2.5, wide(str(number), MARK) / 2 + 0.9)


def number_mark(paper: Paper, x: float, y: float, number: int,
                colour: str) -> None:
    """A kind's number in a disc of its colour, as its plants are drawn: in the
    keys and on the shopping list. ``(x, y)`` is its middle."""
    said, half = str(number), mark_half(number)
    p = paper.painter
    p.setPen(QPen(QColor(colour).darker(118), 0.25))
    p.setBrush(pale(colour))
    p.drawRoundedRect(QRectF(x - half, y - 2.5, 2 * half, 5.0), 2.5, 2.5)
    paper.middle(x, y, said, MARK)


# ── A place ─────────────────────────────────────────────────────────────────

def _facts(place, step: int, say_step: bool) -> str:
    n, kinds = len(place.here), len(place.key)
    said = [f"{place.area_m2:.0f} m²" if place.area_m2 >= 10 else
            f"{place.area_m2:.1f} m²"] if place.area_m2 else []
    if place.parts > 1:
        said = []
    said.append(f"{n:,} plant{'' if n == 1 else 's'} of {kinds} "
                f"kind{'' if kinds == 1 else 's'}")
    if say_step:
        said.append(f"each square is {step:,} m")
    return ", ".join(said)


def _draw_place(paper: Paper, place, fit: Fit, lot: list,
                say_step: bool) -> None:
    top, step = paper.y, grid_step(place, fit.k)
    name = place.name + (f", part {place.part} of {place.parts}"
                         if place.parts > 1 else "")
    right = _whereabouts(paper, place, lot, top)
    paper.write(0, top, fitted(name, HEADING, right - 4), HEADING)
    paper.write(0, top + HEADING.leading, fitted(
        _facts(place, step, say_step), SMALL, right - 4), SMALL)
    y = top + _HEAD_MM
    _draw_ground(paper, place, fit.k, _left(place), y, step)
    if fit.beside:
        column = _BESIDE_MM
        _draw_key(paper, place, paper.width - column, y, column, 1)
    elif fit.after:
        paper.y = top + fit.height + 2.5
        _key_after(paper, place)
        return
    else:
        _draw_key(paper, place, 0.0, y + fit.tall + 2.5,
                  (paper.width - _GUTTER) / 2, 2)
    paper.y = top + fit.height


def _lot(places: list) -> list:
    """The yard's own outline, or its beds' where it has none."""
    if places[0].lot:
        return [places[0].lot]
    return [ring for place in places for ring in place.at]


def _whereabouts(paper: Paper, place, lot: list, top: float) -> float:
    """A small plan of the yard with this place filled in, and the way north.
    Returns how far across the place's name may run."""
    _north(paper, paper.width - 6.4, top + 6.4, place.turn)
    at = paper.width - 15.0
    mine = place.on_the_lot
    if place.parts < 2 and (place.outline or mine == lot):
        return at
    pts = [q for ring in (lot or mine) + mine for q in ring]
    x0, y0 = min(q[0] for q in pts), min(q[1] for q in pts)
    x1, y1 = max(q[0] for q in pts), max(q[1] for q in pts)
    k = min(34.0 / max(x1 - x0, 1), 12.4 / max(y1 - y0, 1))
    left = at - (x1 - x0) * k

    def path(rings) -> QPainterPath:
        out = QPainterPath()
        for ring in rings:
            out.addPolygon(QPolygonF([QPointF(
                left + (x - x0) * k, top + (y1 - y) * k) for x, y in ring]))
            out.closeSubpath()
        return out
    p = paper.painter
    p.setPen(QPen(QColor("#a9b5a2"), 0.2))
    p.setBrush(QColor("#f1f5ec"))
    p.drawPath(path(lot or mine))
    p.setPen(QPen(QColor(HEAD), 0.3))
    p.setBrush(QColor("#8fb886"))
    p.drawPath(path(mine))
    return left


def _north(paper: Paper, x: float, y: float, turn: float) -> None:
    """An arrow to the north about ``(x, y)``, turned as the drawing is, with
    its N at the head of it."""
    p = paper.painter
    p.save()
    p.translate(x, y)
    p.rotate(turn)
    p.setPen(QPen(QColor(INK), 0.35))
    p.drawLine(QPointF(0, 5.6), QPointF(0, -1.0))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(INK))
    p.drawPolygon(QPolygonF([QPointF(0, -2.6), QPointF(-1.3, 0.6),
                             QPointF(1.3, 0.6)]))
    p.restore()
    a = math.radians(turn)
    paper.middle(x + 4.8 * math.sin(a), y - 4.8 * math.cos(a), "N", MARK)


def _frame(place, k: float) -> tuple:
    """What of the paper a drawing has, from the place's corner (mm)."""
    return (-BAND_MM, -BAND_MM, max(place.width_m, 0.3) * k + BAND_MM,
            max(place.height_m, 0.3) * k + BAND_MM)


def _draw_ground(paper: Paper, place, k: float, left: float, top: float,
                 step: int) -> None:
    """The place at ``k`` mm to the metre: what lies beside it, its edge, the
    grid, the plants and their numbers."""
    p = paper.painter
    w, h = max(place.width_m, 0.3) * k, max(place.height_m, 0.3) * k
    x0, y0 = left + BAND_MM, top + BAND_MM + h        # its corner on the paper

    def at(x, y) -> QPointF:
        return QPointF(x0 + x * k, y0 - y * k)

    def shape(points) -> QPolygonF:
        return QPolygonF([at(*q) for q in points])

    frame = QRectF(left, top, w + 2 * BAND_MM, h + 2 * BAND_MM)
    p.save()
    p.setClipRect(frame)
    p.fillRect(frame, QColor("#fbfcf9"))
    solid = [r for r in place.around if not r.line]

    def lay(some) -> None:
        for r in sorted(some, key=lambda r: r.look == "building"):
            fill, edge = LOOKS.get(r.look, LOOKS["other"])
            p.setPen(QPen(QColor(edge), 0.25))
            p.setBrush(QColor(fill))
            p.drawPolygon(shape(r.points))
    lay(r for r in solid if not r.on_it)
    p.setBrush(Qt.BrushStyle.NoBrush)
    for ring in place.rings:
        p.setPen(Qt.PenStyle.NoPen)
        if not place.outline:
            p.setBrush(QColor(_GROUND))
            p.drawPolygon(shape(ring))
    lay(r for r in solid if r.on_it)            # a path or a swale through it
    p.setBrush(Qt.BrushStyle.NoBrush)
    _grid(paper, place, k, x0, y0, w, h, step)
    for r in place.around:
        if r.line:
            ink, thick = LINES.get(r.look, LINES["line"])
            p.setPen(QPen(QColor(ink), thick))
            p.drawPolyline(shape(r.points))
    for ring in place.rings:
        p.setPen(QPen(QColor(_EDGE), 0.35 if place.outline else 0.6))
        p.drawPolygon(shape(ring))
    marks, ties = pp.numbered(place.spots, k, _frame(place, k))
    _plants(paper, place, marks, ties, k, x0, y0)
    p.restore()
    taken = pp.Taken()
    for m in marks:
        taken.take(pp.number_box(m.x, m.y, place.spots[m.spot].number))
    if place.outline:
        name_things(paper, place, solid, k, x0, y0, taken)
    _beside_words(paper, place, solid, k, x0, y0, taken)
    p.setPen(QPen(QColor("#c9d2c3"), 0.2))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawRect(frame)


def _grid(paper: Paper, place, k, x0, y0, w, h, step) -> None:
    """Metre squares from the place's corner, with their figures along the foot
    and up the left side."""
    p = paper.painter
    figure = SMALL
    for along, length in ((True, w), (False, h)):
        start = place.left_m if along else place.foot_m
        n = math.ceil(start / step - 1e-6) * step
        while (n - start) * k <= length + 0.01:
            d = (n - start) * k
            p.setPen(QPen(QColor(_GRID), 0.2))
            if along:
                p.drawLine(QPointF(x0 + d, y0), QPointF(x0 + d, y0 - h))
            else:
                p.drawLine(QPointF(x0, y0 - d), QPointF(x0 + w, y0 - d))
            p.save()
            p.setClipping(False)
            if along:
                paper.middle(x0 + d, y0 + BAND_MM + 2.4, f"{n:,}", figure)
            elif d > 0 or n:
                said = f"{n:,}"
                paper.write(x0 - BAND_MM - 1.2 - wide(said, figure),
                            y0 - d - figure.leading / 2, said, figure)
            p.restore()
            n += step


def _plants(paper: Paper, place, marks, ties, k, x0, y0) -> None:
    """The plants, widest first so the small ones show, then the lines that join
    them and their numbers over everything (``planting_places.numbered``)."""
    p = paper.painter
    for s in sorted(place.spots, key=lambda s: -s.r):
        x, y, r = x0 + s.x * k, y0 - s.y * k, max(0.9, s.r * k)
        if r > 11:                       # a tree over a bed: its edge, and a tint
            p.save()
            p.setOpacity(0.45)
            disc(paper, x, y, r, s.colour, faint=not s.inside)
            p.restore()
        else:
            disc(paper, x, y, r, s.colour, faint=not s.inside)
    p.setPen(QPen(QColor(INK), 0.25))
    stands = {m.spot: (m.x, m.y) for m in marks if not m.lead}
    for i, j in ties:
        a, b = place.spots[i], place.spots[j]
        _lead(p, (a.x * k, a.y * k), (b.x * k, b.y * k),
              b.number if j in stands else 0, x0, y0)
    alone = set(stands)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(INK))
    for i, s in enumerate(place.spots):
        if s.inside and i not in alone:
            p.drawEllipse(QPointF(x0 + s.x * k, y0 - s.y * k), 0.55, 0.55)
    for m in marks:
        s = place.spots[m.spot]
        if m.lead:
            p.setPen(QPen(QColor(INK), 0.25))
            _lead(p, (s.x * k, s.y * k), (m.x, m.y), s.number, x0, y0)
        paper.middle(x0 + m.x, y0 - m.y, str(s.number), MARK,
                     halo=pale(s.colour).name())


def _lead(p, a: tuple, b: tuple, number: int, x0: float, y0: float) -> None:
    """A line from ``a`` to the edge of ``number`` at ``b`` (mm, y up); right to
    ``b`` where no number stands there."""
    end = b
    if number:
        half_w = len(str(number)) * pp.DIGIT_MM / 2 + 0.3
        half_h = pp.NUMBER_MM / 2 + 0.1
        dx, dy = a[0] - b[0], a[1] - b[1]
        t = min(half_w / abs(dx) if dx else 9e9, half_h / abs(dy) if dy else 9e9)
        if t >= 1:
            return
        end = (b[0] + dx * t, b[1] + dy * t)
    p.drawLine(QPointF(x0 + a[0], y0 - a[1]), QPointF(x0 + end[0], y0 - end[1]))


def name_things(paper: Paper, place, solid: list, k, x0, y0,
                taken=None) -> None:
    """On a drawing of the whole yard, what each thing in it is called, where the
    words fit inside it and clear of what is ``taken``."""
    taken = taken or pp.Taken()
    over = sorted(solid, key=lambda r: r.look == "building")
    for n, area in enumerate(over):
        w = wide(area.words, SMALL) / 2 + 0.6
        if not area.words:
            continue
        xs, ys = [q[0] for q in area.points], [q[1] for q in area.points]
        best = None
        mid = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        for i in range(1, 12):
            for j in range(1, 12):
                x = min(xs) + (max(xs) - min(xs)) * i / 12
                y = min(ys) + (max(ys) - min(ys)) * j / 12
                box = (x * k - w, y * k - 1.7, x * k + w, y * k + 1.7)
                inside = all(in_ring(cx / k, cy / k, area.points)
                             and 0 <= cx <= place.width_m * k
                             and 0 <= cy <= place.height_m * k
                             for cx in (box[0], box[2]) for cy in (box[1], box[3]))
                if not inside or not taken.free(box) or any(
                        in_ring(cx / k, cy / k, o.points) for o in over[n + 1:]
                        for cx in (box[0], x * k, box[2])
                        for cy in (box[1], box[3])):
                    continue
                off = math.dist((x, y), mid)
                if best is None or off < best[0]:
                    best = (off, x, y, box)
        if best:
            taken.take(best[3])
            paper.middle(x0 + best[1] * k, y0 - best[2] * k, area.words, SMALL,
                         halo=LOOKS.get(area.look, LOOKS["other"])[0])


def _beside_words(paper: Paper, place, solid: list, k, x0, y0,
                  numbers) -> None:
    """What lies beside a bed, named in the band round it: *House*, *Lawn*. Each
    once, along the side where most of it shows clear of the plants'
    ``numbers``."""
    band = BAND_MM / 2 / k
    sides = (("top", place.height_m + band, True), ("foot", -band, True),
             ("left", -band, False), ("right", place.width_m + band, False))
    over = sorted(solid, key=lambda r: r.look == "building")
    taken: list = []

    def clear(x: float, y: float, along: bool) -> bool:
        across, down = (0.9, 1.9) if along else (1.9, 0.9)
        return numbers.free((x * k - across, y * k - down,
                             x * k + across, y * k + down))
    for r in reversed(over):
        if not r.words:
            continue
        best = None
        for _side, off, along in sides:
            length = place.width_m if along else place.height_m
            run = _longest(r, over, off, along, length, 1.5 / k, taken, clear)
            if run and (best is None or run[1] - run[0] > best[1] - best[0]):
                best = (*run, off, along)
        how = SMALL
        if best is None or (best[1] - best[0]) * k < wide(r.words, how) + 3:
            continue
        taken.append((best[2], best[3], best[0], best[1]))
        mid = (best[0] + best[1]) / 2
        x, y = (mid, best[2]) if best[3] else (best[2], mid)
        paper.middle(x0 + x * k, y0 - y * k, r.words, how,
                     halo=LOOKS.get(r.look, LOOKS["other"])[0],
                     turn=0.0 if best[3] else -90.0)


def _longest(area, over: list, off: float, along: bool, length: float,
             step: float, taken: list, clear):
    """The longest stretch of the band at ``off`` where ``area`` is what shows
    and no number stands."""
    higher = over[over.index(area) + 1:]
    runs, start, n = [], None, 0
    while True:
        d = n * step
        done = d > length
        q = (d, off) if along else (off, d)
        shows = (not done and in_ring(*q, area.points) and clear(*q, along)
                 and not any(in_ring(*q, o.points) for o in higher)
                 and not any(t[0] == off and t[1] == along
                             and t[2] <= d <= t[3] for t in taken))
        if shows and start is None:
            start = d
        elif not shows and start is not None:
            runs.append((start, d - step))
            start = None
        if done:
            break
        n += 1
    return max(runs, key=lambda r: r[1] - r[0], default=None)


def _draw_key(paper: Paper, place, x: float, y: float, column: float,
              columns: int) -> None:
    rows = _key_rows(place, column)
    split = _columns([_ROW + _MORE * (len(lines) - 1) for _e, lines in rows],
                     columns)
    n = 0
    for c, heights in enumerate(split):
        left, at = x + c * (column + _GUTTER), y
        for height in heights:
            _key_line(paper, place, *rows[n], left, at, column)
            n += 1
            at += height


def _key_after(paper: Paper, place) -> None:
    """A key too long to share a sheet with its drawing: down two columns, on to
    as many sheets as it takes."""
    column = (paper.width - _GUTTER) / 2
    blocks = []
    for e, lines in _key_rows(place, column):
        blocks.append(Block(after=0.0).draw(
            _ROW + _MORE * (len(lines) - 1),
            lambda paper, x, y, width, e=e, lines=lines: _key_line(
                paper, place, e, lines, x, y, width)))
    paper.flow(blocks, gutter=_GUTTER)


def _key_line(paper: Paper, place, e, lines: list, left: float, at: float,
              column: float) -> None:
    """One kind: its number, its name, how many here and how far apart."""
    indent = _number_room(place)
    number_mark(paper, left + (indent - 1.4) / 2, at + 2.4, e.number, e.colour)
    for i, line in enumerate(lines):
        paper.write(left + indent, at + i * _MORE, line, BODY)
    apart = f"{spacing_words(e.spacing_m)} apart" if e.spacing_m else ""
    paper.write(left + column - wide(apart, SMALL), at + 0.3, apart, SMALL)
    many = f"×{e.here:,}"
    edge = left + column - wide("0.35 m apart", SMALL) - 2.5
    paper.write(edge - wide(many, STRONG), at, many, STRONG)
