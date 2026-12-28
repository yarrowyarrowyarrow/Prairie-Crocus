"""
glyphs.py — small signs drawn from a few shapes: a flower by its form, an
animal by its group, a sign of care, a drop (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

A photograph says a plant or an animal better than any sign, and the Design
tab shows it wherever there is one to show. These stand where there is none
yet (it is being fetched, or there is no internet) and where the thing said is
a kind and not an individual: *42 bees*.

* **A flower is its own form and its own colour** (``flower_form`` and
  ``flower_color``): a daisy, a bell, a spike. It is a sign, not a portrait,
  and nothing on a page says otherwise.
* Everything is drawn in a box of 100 by 100 laid over the rectangle given, so
  one drawing holds from 16 px to 100.
"""

from __future__ import annotations

from math import cos, pi, radians, sin

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen

from src import picture_style as ps

STEM = "#7fae83"
_NONE = Qt.PenStyle.NoPen


def _box(p: QPainter, rect: QRectF) -> None:
    """Lay the 100 by 100 box over ``rect`` (the caller saves and restores)."""
    side = min(rect.width(), rect.height())
    p.translate(rect.center().x() - side / 2, rect.center().y() - side / 2)
    p.scale(side / 100, side / 100)


def _fill(p, colour) -> None:
    p.setPen(_NONE)
    p.setBrush(QColor(colour))


def _line(p, colour, wide: float) -> None:
    p.setPen(QPen(QColor(colour), wide, Qt.PenStyle.SolidLine,
                  Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    p.setBrush(Qt.BrushStyle.NoBrush)


def _dot(p, x, y, r, ry=None) -> None:
    p.drawEllipse(QPointF(x, y), r, ry if ry is not None else r)


def _turned(p, x, y, angle, rx, ry) -> None:
    """An ellipse at ``x, y`` turned ``angle`` degrees."""
    p.save()
    p.translate(x, y)
    p.rotate(angle)
    p.drawEllipse(QPointF(0, 0), rx, ry)
    p.restore()


def _lens(length: float, wide: float) -> QPainterPath:
    """A pointed petal from the origin outward along x."""
    path = QPainterPath(QPointF(0, 0))
    path.quadTo(QPointF(length * 0.5, -wide), QPointF(length, 0))
    path.quadTo(QPointF(length * 0.5, wide), QPointF(0, 0))
    return path


def _ring(p, n, draw, cx=50.0, cy=50.0, turn=-90.0) -> None:
    for i in range(n):
        p.save()
        p.translate(cx, cy)
        p.rotate(turn + 360.0 * i / n)
        draw(p)
        p.restore()


def _curve(p, *points) -> None:
    path = QPainterPath(QPointF(*points[0]))
    if len(points) == 3:
        path.quadTo(QPointF(*points[1]), QPointF(*points[2]))
    else:
        path.cubicTo(*(QPointF(*q) for q in points[1:4]))
    p.drawPath(path)


# ── A flower, by its form ───────────────────────────────────────────────────

def _eye(colour: str) -> str:
    """A daisy's middle: gold, or brown in a yellow flower."""
    c = QColor(colour)
    warm = 25 <= c.hue() <= 65 and c.saturation() > 120
    return "#7a5230" if warm else "#f2c11e"


def _daisy(p, colour, petals=13, wide=6.4) -> None:
    _fill(p, colour)
    _ring(p, petals, lambda q: q.drawEllipse(QPointF(28, 0), 17, wide))
    _fill(p, _eye(colour))
    _dot(p, 50, 50, 12.5)


def _open(p, colour, petals, length, wide, middle=6.0) -> None:
    _fill(p, colour)
    path = _lens(length, wide)
    _ring(p, petals, lambda q: q.drawPath(path))
    _fill(p, _eye(colour))
    _dot(p, 50, 50, middle)


def _stalk(p, top=30.0) -> None:
    _line(p, STEM, 4)
    p.drawLine(QPointF(50, 94), QPointF(50, top))


def _spike(p, colour) -> None:
    _stalk(p, 16)
    _fill(p, colour)
    for i in range(7):
        y, r = 20 + i * 8.6, 4.2 + i * 0.75
        for side in (-1, 1):
            _turned(p, 50 + side * (r + 1.5), y, side * -32, r + 1.6, r * 0.82)
    _dot(p, 50, 13, 4.2)


def _pea(p, colour) -> None:
    _stalk(p, 18)
    _fill(p, colour)
    for i, (side, y) in enumerate(((-1, 60), (1, 50), (-1, 40), (1, 30))):
        r = 11 - i * 1.6
        _turned(p, 50 + side * (r + 3), y, side * -28, r + 2, r * 0.62)
        _turned(p, 50 + side * (r + 5), y - r * 0.7, side * -62, r * 0.9,
                r * 0.6)
    _dot(p, 50, 16, 4.5)


def _cluster(p, colour) -> None:
    _line(p, STEM, 3)
    for x, y in ((28, 46), (42, 38), (58, 38), (72, 46)):
        _curve(p, (50, 94), (50, 68), (x, y))
    _fill(p, colour)
    for x, y in ((50, 24), (36, 30), (64, 30), (24, 42), (43, 41), (57, 41),
                 (76, 42), (33, 53), (50, 54), (67, 53)):
        _dot(p, x, y, 9.2)


def _umbel(p, colour) -> None:
    _line(p, STEM, 2.6)
    tips = [(50 + 40 * sin(radians(a)), 58 - 34 * cos(radians(a)))
            for a in (-78, -52, -26, 0, 26, 52, 78)]
    p.drawLine(QPointF(50, 94), QPointF(50, 62))
    for x, y in tips:
        p.drawLine(QPointF(50, 62), QPointF(x, y))
    _fill(p, colour)
    for x, y in tips:
        for dx, dy in ((0, -4), (-5, 1.5), (5, 1.5)):
            _dot(p, x + dx, y + dy, 4.4)


def _bell_shape() -> QPainterPath:
    path = QPainterPath(QPointF(-4, 0))
    path.cubicTo(QPointF(-15, 5), QPointF(-11, 18), QPointF(-15, 27))
    path.lineTo(QPointF(-7.5, 23))
    path.lineTo(QPointF(0, 28))
    path.lineTo(QPointF(7.5, 23))
    path.lineTo(QPointF(15, 27))
    path.cubicTo(QPointF(11, 18), QPointF(15, 5), QPointF(4, 0))
    path.closeSubpath()
    return path


def _bell(p, colour) -> None:
    _line(p, STEM, 3.4)
    _curve(p, (56, 95), (58, 40), (38, 18), (24, 34))
    _curve(p, (57, 62), (66, 40), (78, 48))
    _curve(p, (51, 38), (54, 26), (52, 44))
    _fill(p, colour)
    path = _bell_shape()
    for x, y, k in ((24, 34, 1.15), (78, 47, 1.0), (52, 43, 0.9)):
        p.save()
        p.translate(x, y)
        p.scale(k, k)
        p.drawPath(path)
        p.restore()


def _trumpet(p, colour) -> None:
    _line(p, STEM, 3.4)
    p.drawLine(QPointF(50, 94), QPointF(50, 58))
    _fill(p, colour)
    for turn, k in ((-46, 0.9), (0, 1.05), (46, 0.9)):
        p.save()
        p.translate(50, 60)
        p.rotate(turn)
        p.scale(k, k)
        path = QPainterPath(QPointF(-3, 0))
        path.cubicTo(QPointF(-4, -20), QPointF(-5, -28), QPointF(-15, -40))
        path.quadTo(QPointF(0, -33), QPointF(15, -40))
        path.cubicTo(QPointF(5, -28), QPointF(4, -20), QPointF(3, 0))
        path.closeSubpath()
        p.drawPath(path)
        p.restore()


def _globe(p, colour) -> None:
    _stalk(p, 50)
    _fill(p, colour)
    for ring, n in ((0, 1), (11, 7), (22, 13)):
        for i in range(n):
            a = 2 * pi * i / n
            _dot(p, 50 + ring * cos(a), 36 + ring * sin(a), 6.4)


def _plume(p, colour) -> None:
    _line(p, STEM, 2.6)
    for tip, bend in ((26, 42), (50, 50), (74, 58)):
        _curve(p, (50, 94), (bend, 62), (tip, 16))
    _line(p, colour, 3.6)
    for tip, bend in ((26, 42), (50, 50), (74, 58)):
        for i in range(6):
            t = 0.60 + i * 0.075
            x = (1 - t) ** 2 * 50 + 2 * t * (1 - t) * bend + t * t * tip
            y = (1 - t) ** 2 * 94 + 2 * t * (1 - t) * 62 + t * t * 16
            for side in (-1, 1):
                p.drawLine(QPointF(x, y), QPointF(x + side * 6.5, y - 7))


def _cattail(p, _colour) -> None:
    _line(p, STEM, 3)
    p.drawLine(QPointF(50, 94), QPointF(50, 12))
    _curve(p, (47, 94), (36, 56), (22, 22))
    _curve(p, (53, 94), (66, 60), (80, 32))
    _fill(p, "#a5774c")
    p.drawRoundedRect(QRectF(43.5, 22, 13, 34), 6.5, 6.5)


def _whorl(p, colour) -> None:
    _stalk(p, 16)
    _fill(p, colour)
    for y, r in ((24, 9), (42, 13), (62, 17)):
        for x in (-1, -0.4, 0.4, 1):
            _turned(p, 50 + x * r, y - 3 * (1 - abs(x)), x * 34, 5.4, 7)


def _sprig(p, colour) -> None:
    """A plant with no flower to draw: a leafy shoot."""
    _line(p, STEM, 3.4)
    _curve(p, (50, 94), (46, 54), (52, 18))
    _fill(p, colour)
    leaf = _lens(32, 11)
    for y, turn in ((74, -24), (70, 204), (52, -30), (48, 210), (32, -42),
                    (30, 222), (22, -92)):
        p.save()
        p.translate(50, y)
        p.rotate(turn)
        p.drawPath(leaf)
        p.restore()


_FORMS = {
    "daisy": _daisy,
    "rays": lambda p, c: _daisy(p, c, 8, 8.2),
    "star": lambda p, c: _open(p, c, 5, 42, 20),
    "cross": lambda p, c: _open(p, c, 4, 42, 24),
    "lily": lambda p, c: _open(p, c, 6, 45, 15),
    "bell": _bell, "spike": _spike, "umbel": _umbel, "cluster": _cluster,
    "pea": _pea, "plume": _plume, "trumpet": _trumpet, "globe": _globe,
    "cattail": _cattail, "whorl": _whorl,
}


def flower(p: QPainter, rect: QRectF, form: str, colour: str = "") -> None:
    """``form`` (``plants.flower_form``) in ``colour``; a leafy shoot for a
    plant that has no flower to draw."""
    p.save()
    _box(p, rect)
    draw = _FORMS.get((form or "").strip().lower())
    if draw is None or not QColor(colour).isValid():
        _sprig(p, ps.LEAF)
    else:
        draw(p, colour)
    p.restore()


# ── An animal, by its group ─────────────────────────────────────────────────

def _bee(p, colour, ground) -> None:
    _fill(p, ps.mix(colour, ground, 0.6))
    _turned(p, 36, 30, 58, 23, 13)
    _turned(p, 60, 28, 112, 23, 13)
    _fill(p, colour)
    _dot(p, 45, 62, 33, 22)
    _dot(p, 80, 57, 12.5)
    _line(p, ground, 7)
    for x, half in ((30, 18), (48, 21)):
        _curve(p, (x, 62 - half), (x + 7, 62), (x, 62 + half))
    _line(p, colour, 3.4)
    _curve(p, (84, 47), (87, 38), (95, 36))


def _butterfly(p, colour, ground) -> None:
    _fill(p, colour)
    for side in (-1, 1):
        _turned(p, 50 + side * 24, 36, side * -38, 25, 17)
        _turned(p, 50 + side * 18, 66, side * 38, 18, 13)
    _line(p, ground, 8)
    p.drawLine(QPointF(50, 32), QPointF(50, 76))
    _line(p, colour, 4.5)
    p.drawLine(QPointF(50, 32), QPointF(50, 78))
    _line(p, colour, 3)
    for side in (-1, 1):
        _curve(p, (50, 32), (50 + side * 4, 18), (50 + side * 14, 12))


def _bird(p, colour, ground) -> None:
    _line(p, colour, 4)
    p.drawLine(QPointF(48, 76), QPointF(46, 92))
    p.drawLine(QPointF(58, 74), QPointF(58, 92))
    _fill(p, colour)
    body = QPainterPath(QPointF(95, 36))
    body.lineTo(80, 28)
    body.cubicTo(QPointF(74, 12), QPointF(52, 14), QPointF(49, 32))
    body.cubicTo(QPointF(40, 40), QPointF(26, 50), QPointF(4, 60))
    body.lineTo(8, 72)
    body.lineTo(26, 68)
    body.cubicTo(QPointF(42, 88), QPointF(76, 82), QPointF(80, 44))
    body.closeSubpath()
    p.drawPath(body)
    _fill(p, ground)
    _dot(p, 68, 29, 3.6)
    _line(p, ground, 4)
    _curve(p, (40, 48), (46, 66), (64, 58))


def _beetle(p, colour, ground) -> None:
    _line(p, colour, 4)
    for side in (-1, 1):
        for y0, y1 in ((46, 34), (58, 58), (70, 84)):
            p.drawLine(QPointF(50, y0), QPointF(50 + side * 37, y1))
        _curve(p, (50, 26), (50 + side * 6, 12), (50 + side * 16, 8))
    _fill(p, colour)
    _dot(p, 50, 28, 12, 10)
    _dot(p, 50, 60, 22, 28)
    _line(p, ground, 4)
    p.drawLine(QPointF(50, 42), QPointF(50, 88))


def _paw(p, colour, _ground) -> None:
    _fill(p, colour)
    _dot(p, 50, 66, 22, 18)
    for x, y in ((22, 46), (39, 28), (61, 28), (78, 46)):
        _dot(p, x, y, 9, 11.5)


_ANIMALS = {"bee": _bee, "lepidoptera": _butterfly, "bird": _bird,
            "other_insect": _beetle, "mammal": _paw}


def animal(p: QPainter, rect: QRectF, taxon: str, colour: str = ps.HEAD,
           ground: str = ps.CARD) -> None:
    """One of ``what_it_feeds.GROUPS`` in one colour on ``ground``."""
    p.save()
    _box(p, rect)
    _ANIMALS.get(taxon, _beetle)(p, colour, ground)
    p.restore()


# ── The five signs of care (``cues_to_care``) ───────────────────────────────

def _mown(p, c) -> None:
    """Blades all of one height: a strip kept cut."""
    _line(p, c, 5.5)
    p.drawLine(QPointF(8, 70), QPointF(92, 70))
    for i in range(7):
        x = 14 + i * 12
        p.drawLine(QPointF(x, 70), QPointF(x + (2.5 if i % 2 else -2.5), 42))


def _border(p, c) -> None:
    _fill(p, c)
    for x, y in ((16, 70), (32, 60), (50, 56), (68, 60), (84, 70)):
        _dot(p, x, y, 7.6, 6)
    for x, y, r in ((36, 36, 10), (52, 28, 12), (68, 37, 10)):
        _dot(p, x, y, r)


def _graded(p, c) -> None:
    _line(p, c, 5.5)
    for x, top in ((20, 60), (50, 42), (80, 20)):
        p.drawLine(QPointF(x, 82), QPointF(x, top))
    _fill(p, c)
    for x, y, r in ((20, 58, 9), (50, 40, 12), (80, 24, 15)):
        _dot(p, x, y, r)


def _path(p, c) -> None:
    path = QPainterPath(QPointF(22, 86))
    path.cubicTo(QPointF(28, 60), QPointF(66, 62), QPointF(58, 40))
    path.cubicTo(QPointF(54, 30), QPointF(50, 26), QPointF(52, 16))
    path.lineTo(QPointF(62, 16))
    path.cubicTo(QPointF(62, 26), QPointF(72, 30), QPointF(76, 42))
    path.cubicTo(QPointF(82, 64), QPointF(56, 66), QPointF(56, 86))
    path.closeSubpath()
    _fill(p, c)
    p.drawPath(path)


def _repeat(p, c) -> None:
    for x, y in ((22, 60), (50, 40), (78, 60)):
        _fill(p, c)
        for i in range(5):
            a = 2 * pi * i / 5 - pi / 2
            _dot(p, x + 9 * cos(a), y + 9 * sin(a), 6.4)


_CARE = {"mown_edge": _mown, "crisp_border": _border, "height_graded": _graded,
         "visible_path": _path, "showy_repeat": _repeat}


def care(p: QPainter, rect: QRectF, key: str, colour: str = ps.HEAD) -> None:
    """One of ``cues_to_care``'s five signs."""
    p.save()
    _box(p, rect)
    _CARE.get(key, _repeat)(p, colour)
    p.restore()


# ── An eye, a trowel, a drop ────────────────────────────────────────────────

def eye(p: QPainter, rect: QRectF, colour: str = ps.HEAD) -> None:
    """An open eye: something to go outside and look at."""
    p.save()
    _box(p, rect)
    _line(p, colour, 8)
    lids = QPainterPath(QPointF(8, 50))
    lids.quadTo(QPointF(50, 6), QPointF(92, 50))
    lids.quadTo(QPointF(50, 94), QPointF(8, 50))
    p.drawPath(lids)
    _fill(p, colour)
    _dot(p, 50, 50, 13)
    p.restore()


def trowel(p: QPainter, rect: QRectF, colour: str = ps.HEAD) -> None:
    """A hand trowel: a job in the garden."""
    p.save()
    _box(p, rect)
    p.translate(50, 50)
    p.rotate(45)
    _fill(p, colour)
    p.drawRoundedRect(QRectF(-7, -54, 14, 34), 6, 6)
    p.drawRect(QRectF(-3.5, -24, 7, 20))
    blade = QPainterPath(QPointF(-17, -6))
    blade.lineTo(17, -6)
    blade.quadTo(QPointF(18, 30), QPointF(0, 54))
    blade.quadTo(QPointF(-18, 30), QPointF(-17, -6))
    p.drawPath(blade)
    p.restore()


def tap(p: QPainter, rect: QRectF, colour: str = ps.HEAD) -> None:
    """A garden spigot, dripping."""
    p.save()
    _box(p, rect)
    _fill(p, colour)
    p.drawRoundedRect(QRectF(4, 40, 14, 26), 3, 3)
    p.drawRoundedRect(QRectF(14, 45, 56, 17), 4, 4)
    p.drawRoundedRect(QRectF(56, 45, 17, 32), 5, 5)
    p.drawRect(QRectF(37, 27, 7, 20))
    p.drawRoundedRect(QRectF(20, 18, 41, 10), 5, 5)
    _dot(p, 64.5, 91, 6)
    p.restore()


def drop(p: QPainter, rect: QRectF, colour: str = ps.WATER) -> None:
    p.save()
    _box(p, rect)
    _fill(p, colour)
    path = QPainterPath(QPointF(50, 8))
    path.cubicTo(QPointF(62, 34), QPointF(80, 48), QPointF(80, 65))
    path.arcTo(QRectF(20, 35, 60, 60), 0, -180)
    path.cubicTo(QPointF(20, 48), QPointF(38, 34), QPointF(50, 8))
    path.closeSubpath()
    p.drawPath(path)
    p.restore()


def flake(p: QPainter, rect: QRectF, colour: str = ps.SNOW) -> None:
    """A snowflake: six arms, a pair of barbs on each (V5.13)."""
    p.save()
    _box(p, rect)
    _line(p, colour, 6.5)
    p.translate(50, 50)
    for _arm in range(6):
        p.drawLine(QPointF(0, 0), QPointF(0, -42))
        for side in (-1, 1):
            p.drawLine(QPointF(0, -23), QPointF(side * 13, -34))
        p.rotate(60)
    p.restore()


# ── The jobs of a year (``conversion_plan``) ────────────────────────────────

def _dry(p, c) -> None:
    """A drop struck out: no watering."""
    drop(p, QRectF(0, 0, 100, 100), c)
    _line(p, ps.CARD, 20)
    p.drawLine(QPointF(14, 86), QPointF(86, 14))
    _line(p, c, 8)
    p.drawLine(QPointF(14, 86), QPointF(86, 14))


def _weed(p, c) -> None:
    """Leaves flat to the ground, and the root they came up with."""
    _fill(p, c)
    for angle in (-78, -40, 0, 40, 78):
        p.save()
        p.translate(50, 52)
        p.rotate(angle - 90)
        p.drawPath(_lens(44, 15))
        p.restore()
    root = QPainterPath(QPointF(43, 52))
    root.lineTo(57, 52)
    root.quadTo(QPointF(55, 78), QPointF(46, 96))
    root.quadTo(QPointF(46, 74), QPointF(43, 52))
    p.drawPath(root)


def _cut(p, c) -> None:
    """A pair of shears."""
    _line(p, c, 8.5)
    p.drawLine(QPointF(30, 64), QPointF(74, 10))
    p.drawLine(QPointF(70, 64), QPointF(26, 10))
    p.drawEllipse(QPointF(24, 77), 12, 13)
    p.drawEllipse(QPointF(76, 77), 12, 13)


def _clear(p, c) -> None:
    """A spade."""
    _line(p, c, 8.5)
    p.drawLine(QPointF(50, 14), QPointF(50, 52))
    p.drawLine(QPointF(36, 10), QPointF(64, 10))
    _fill(p, c)
    blade = QPainterPath(QPointF(28, 50))
    blade.lineTo(72, 50)
    blade.quadTo(QPointF(74, 80), QPointF(50, 96))
    blade.quadTo(QPointF(26, 80), QPointF(28, 50))
    p.drawPath(blade)


_JOBS = {"dry": _dry, "weed": _weed, "cut": _cut, "clear": _clear}


def job(p: QPainter, rect: QRectF, key: str, colour: str = ps.HEAD) -> None:
    """One of ``conversion_plan.SIGNS``."""
    if key == "water":
        drop(p, rect, colour)
    elif key == "look":
        eye(p, rect, colour)
    elif key in _JOBS:
        p.save()
        _box(p, rect)
        _JOBS[key](p, colour)
        p.restore()
    else:
        trowel(p, rect, colour)
