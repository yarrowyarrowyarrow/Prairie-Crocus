"""
growth_view.py — the drawing of the yard from the side as it grows (F408,
V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md.

``growth_picture`` says what stands where and how big; this draws it, true to
scale up and along, on ground that rises a little as it goes back so that a
bed ten metres in is not hidden by the one in front of it. Behind the year on
show stands **the whole of it full grown, in one flat shade**: the slider fills
that outline in. A person stands at the front, for the size of it.

The shapes are plain ones (a crown, a dome, a tuft, a stem with its flower): it
is a picture of sizes and of when, and the 3D preview is where a plant looks
like itself.

It is drawn in one of two lights: :data:`SCREEN`, the app's dark one, and
:data:`PAPER`, for the printed plan's *Year by year* (:func:`on_paper`, V5.11).
"""

from __future__ import annotations

import functools
import math
import zlib
from typing import NamedTuple

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import (
    QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap,
    QPolygonF,
)
from PyQt6.QtWidgets import QSizePolicy

from src import growth_picture as gp
from src import picture_style as ps
from src.pictures import Picture


class Light(NamedTuple):
    """The colours of everything that is not a plant's own."""
    sky: tuple                  # at the top, and at the ground
    ground: str
    edge: str
    to_come: str                # the whole of it full grown, behind, in green
    there: str                  # what already stands there, in grey: trees,
    wall: str                   # walls
    roof: str                   # and roofs
    person: str


SCREEN = Light(("#1d2f33", "#263c36"), "#2b3f2b", "#3c5a3e", "#3a604b",
               "#46544f", "#56645f", "#4a5854", "#b7c9ba")
PAPER = Light(("#e3eef3", "#f6faf6"), "#e2e8d3", "#b9c6a6", "#d3e2cf",
              "#cdd3cf", "#d5d6d1", "#bcbfb9", "#5b6a60")
_LEAF = {"conifer": "#3f7d55", "tree": "#5fa657", "shrub": "#6cae5c",
         "grass": "#a9b36a", "mat": "#5d9a55", "flower": "#6aa45c"}
_TRUNK = "#8a7a66"
#: How tall the person is, in metres.
_PERSON_M = 1.7
#: Under this many pixels a plant is its leaf and a dot of its colour.
_SMALL_PX = 8.0


@functools.lru_cache(maxsize=None)
def _shade(colour: str, sky: str, far: int, luck: int, least: float) -> QColor:
    """``colour`` nearer the ``sky``'s the farther back (``far`` of 8), a little
    lighter or darker by ``luck`` (of 8)."""
    out = ps.mix(colour, sky, 1.0 - least * far / 8)
    return QColor(ps.mix(out, "#ffffff" if luck > 4 else "#000000",
                         1.0 - 0.02 * abs(luck - 4)))


def _luck(stand) -> float:
    """0 to 1, the same for a plant every time: no two drawn quite alike."""
    key = f"{stand.along:.2f}:{stand.back:.2f}".encode()
    return (zlib.crc32(key) % 1000) / 999.0


class GrowthPicture(Picture):
    """See the module notes."""

    TOP, FOOT, LIFT = 10, 12, 36
    LEAST, MOST = 120, 236

    def __init__(self, parent=None, light: Light = SCREEN):
        super().__init__(parent)
        self._light = light
        self._side, self._year = gp.Side(), 0
        self._plants: list = []
        self._full: list = []
        self._behind = None                # the grown outline, one size's
        self._drawn = None                 # one year of it, one size's
        self._at = None                    # metres to pixels, one width's
        self._spots: list = []
        policy = self.sizePolicy()
        policy.setVerticalPolicy(QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.setMinimumWidth(200)

    # ── What it shows ────────────────────────────────────────────────────

    def show_side(self, side: gp.Side, year: int) -> None:
        self._side, self._behind, self._at = side, None, None
        self._full = gp.grown(side, None)
        self.setVisible(not side.empty)
        self.updateGeometry()
        self.show_year(year)

    def key(self) -> list:
        """What the picture's colours are, for a ``pictures.Key``."""
        return ([(ps.LEAF, "that year"), (self._light.to_come, "full grown")]
                + ([(self._light.wall, "already there")]
                   if self._side.blocks else []))

    def show_year(self, year: int) -> None:
        self._year, self._drawn = int(year), None
        self._plants = gp.grown(self._side, self._year)
        if not self._side.empty:
            self.say(gp.words(self._side, self._year, self._plants))
        self.update()

    def plants(self) -> list:
        return list(self._plants)

    def side(self) -> gp.Side:
        return self._side

    # ── Its size ─────────────────────────────────────────────────────────

    def _tall(self) -> float:
        """The tallest thing the picture must hold: a tree that was there
        already may run out of the top of it."""
        return max([g.tall for g in self._full]
                   + [b.tall for b in self._side.blocks
                      if b.look == "building"] + [_PERSON_M * 1.5])

    def _scale(self, width: int) -> tuple:
        """``(pixels a metre, how far the ground rises)``."""
        side = self._side
        k = (width - 16) / side.wide_m
        lift = min(self.LIFT, side.deep_m * k * 0.16)
        k = min(k, (self.MOST - self.TOP - self.FOOT - lift) / self._tall())
        return k, lift

    def heightForWidth(self, width: int) -> int:         # noqa: N802 (Qt)
        if self._side.empty:
            return 1
        k, lift = self._scale(max(width, 100))
        return int(max(self.LEAST, self.TOP + self.FOOT + lift
                       + self._tall() * k))

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        wide = max(self.width(), 200)
        return QSize(wide, self.heightForWidth(wide))

    def words_at(self, pos) -> str:
        """The plant under the pointer, the nearest first."""
        x, y = pos.x(), pos.y()
        for rect, grown in reversed(self._spots):
            if rect.contains(QPointF(x, y)):
                return f"{_name(grown.stand)}, {_tall_words(grown.tall)}"
        return ""

    # ── Drawing ──────────────────────────────────────────────────────────

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        if self._side.empty:
            return
        ratio = self.devicePixelRatioF()
        if self._drawn is None or self._drawn.size() != self.size() * ratio:
            self._drawn = self._paper(ratio)
            p = QPainter(self._drawn)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self._draw(p, ratio)
            p.end()
        QPainter(self).drawPixmap(0, 0, self._drawn)

    def _paper(self, ratio: float) -> QPixmap:
        pix = QPixmap(self.size() * ratio)
        pix.setDevicePixelRatio(ratio)
        pix.fill(Qt.GlobalColor.transparent)
        return pix

    def _draw(self, p: QPainter, ratio: float) -> None:
        shape = QPainterPath()
        shape.addRoundedRect(QRectF(self.rect()), 8, 8)
        p.setClipPath(shape)
        if self._behind is None or self._behind.size() != self.size() * ratio:
            self._behind = self._paper(ratio)
            under = QPainter(self._behind)
            under.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            under.setClipPath(shape)
            self._backdrop(under)
            under.end()
        p.drawPixmap(0, 0, self._behind)
        p.drawPixmap(0, 0, self._standing(ratio))
        self._person(p)

    def _standing(self, ratio: float) -> QPixmap:
        """The year's plants on a sheet of their own, the farthest first. A
        house or a tree that was there already is on the backdrop, so here it
        rubs out what is behind it."""
        sheet = self._paper(ratio)
        p = QPainter(sheet)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self._spots = []
        things = ([(b.back, 0, b) for b in self._side.blocks]
                  + [(g.stand.back, 1, g) for g in self._plants])
        for _back, planted, it in sorted(things, key=lambda t: -t[0]):
            if planted:
                self._plant(p, it)
                continue
            p.setCompositionMode(
                QPainter.CompositionMode.CompositionMode_DestinationOut)
            self._block(p, it, QColor("#000000"), QColor("#000000"))
            p.setCompositionMode(
                QPainter.CompositionMode.CompositionMode_SourceOver)
            if it.look == "building":
                over = self._house(it).boundingRect()
                self._spots = [q for q in self._spots
                               if not over.contains(q[0])]
        p.end()
        return sheet

    def _place(self, along: float, back: float) -> tuple:
        """``(x, y of its foot, pixels a metre)``."""
        if self._at is None or self._at[0] != self.width():
            k, lift = self._scale(self.width())
            self._at = (self.width(), k,
                        (self.width() - self._side.wide_m * k) / 2,
                        self.height() - self.FOOT,
                        lift / max(0.1, self._side.deep_m))
        _w, k, left, foot, rise = self._at
        return left + along * k, foot - rise * back, k

    def _backdrop(self, p: QPainter) -> None:
        w, h = self.width(), self.height()
        _k, lift = self._scale(w)
        line = h - self.FOOT - lift - 3
        sky = QLinearGradient(0, 0, 0, line)
        sky.setColorAt(0, QColor(self._light.sky[0]))
        sky.setColorAt(1, QColor(self._light.sky[1]))
        p.fillRect(QRectF(0, 0, w, line + 1), sky)
        p.fillRect(QRectF(0, line, w, h - line), QColor(self._light.ground))
        p.setPen(QPen(QColor(self._light.edge), 1))
        p.drawLine(QPointF(0, line), QPointF(w, line))
        there, to_come = QColor(self._light.there), QColor(self._light.to_come)
        things = ([(b.back, 0, b) for b in self._side.blocks]
                  + [(g.stand.back, 1, g) for g in self._full])
        for _back, planted, it in sorted(things, key=lambda t: -t[0]):
            if planted:
                x, y, k = self._place(it.stand.along, it.stand.back)
                _shape(p, it.stand.look, x, y, it.wide * k, it.tall * k,
                       to_come)
            elif it.look == "building":
                self._block(p, it, QColor(self._light.wall),
                            QColor(self._light.roof))
            else:
                self._block(p, it, there)

    def _house(self, b) -> QPainterPath:
        """A building's outline: its walls, and a roof on them."""
        x0, y, k = self._place(b.left, b.back)
        x1, _y, _k = self._place(b.right, b.back)
        top, eave = y - b.tall * k, y - b.tall * k * 0.58
        path = QPainterPath()
        path.addPolygon(QPolygonF([
            QPointF(x0, y), QPointF(x0, eave), QPointF(x0 - 0.35 * k, eave),
            QPointF(x0 + (x1 - x0) * 0.16, top),
            QPointF(x1 - (x1 - x0) * 0.16, top),
            QPointF(x1 + 0.35 * k, eave), QPointF(x1, eave), QPointF(x1, y)]))
        path.closeSubpath()
        return path

    def _block(self, p: QPainter, b, wall: QColor, roof=None) -> None:
        """A building, or a tree that was there already."""
        x0, y, k = self._place(b.left, b.back)
        x1, _y, _k = self._place(b.right, b.back)
        if b.look != "building":
            _shape(p, b.look, (x0 + x1) / 2, y, x1 - x0, b.tall * k, wall)
            return
        p.fillPath(self._house(b), roof)
        eave = y - b.tall * k * 0.58
        p.fillRect(QRectF(x0, eave, x1 - x0, y - eave), wall)

    def _plant(self, p: QPainter, g) -> None:
        s = g.stand
        x, y, k = self._place(s.along, s.back)
        far = int(8 * s.back / max(0.1, self._side.deep_m))
        w, h = max(1.4, g.wide * k), max(1.4, g.tall * k)
        luck = _luck(s)
        sky = self._light.sky[1]
        leaf = _shade(_LEAF[s.look], sky, far, int(luck * 8), 0.38)
        colour = (_shade(s.colour, sky, far, 4, 0.25)
                  if s.colour and self._year > 0 else None)
        if h < _SMALL_PX and w < 3 * _SMALL_PX:
            _small(p, x, y, w, h, leaf, colour)
        else:
            _shape(p, s.look, x, y, w, h, leaf, luck, True)
            if colour is not None:
                _flowers(p, s.look, x, y, w, h, colour, luck)
        self._spots.append((QRectF(x - max(w / 2, 3), y - max(h, 5),
                                   max(w, 6), max(h, 5) + 2), g))

    def _person(self, p: QPainter) -> None:
        """Somebody at the front, where the fewest plants are in the way."""
        side = self._side
        wide = max(0.8, side.wide_m / 24)
        spots = [wide * (i + 0.5) for i in range(int(side.wide_m / wide))]
        near = [s.along for s in side.stands if s.back < side.deep_m * 0.25]
        at = min(spots, key=lambda x: (
            sum(1 for a in near if abs(a - x) < wide),
            min(x, side.wide_m - x)), default=1.0)
        x, y, k = self._place(at, 0.0)
        h = _PERSON_M * k
        y += 4
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(self._light.person))
        p.drawEllipse(QPointF(x, y - h * 0.925), h * 0.07, h * 0.075)
        body = QPainterPath()
        body.addRoundedRect(QRectF(x - h * 0.105, y - h * 0.83, h * 0.21,
                                   h * 0.42), h * 0.08, h * 0.08)
        for left in (-0.085, 0.01):
            body.addRoundedRect(QRectF(x + left * h, y - h * 0.5, h * 0.075,
                                       h * 0.5), h * 0.03, h * 0.03)
        body.setFillRule(Qt.FillRule.WindingFill)
        p.drawPath(body)


def on_paper(side: gp.Side, years, width: int, height: int,
             ratio: float = 3.0) -> list:
    """``side`` in each of ``years``, as pictures ``width`` by ``height`` of
    :data:`PAPER`'s light, ``ratio`` dots to a pixel."""
    picture = GrowthPicture(light=PAPER)
    picture.MOST = height
    picture.resize(width, height)
    picture.show_side(side, 0)
    out = []
    for year in years:
        picture.show_year(year)
        pix = picture._paper(ratio)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        picture._draw(p, ratio)
        p.end()
        out.append(pix)
    picture.deleteLater()
    return out


def _name(stand) -> str:
    from src.db.plants import get_plant
    return (stand.row or get_plant(stand.plant_id) or {}).get(
        "common_name") or "A plant"


def _tall_words(metres: float) -> str:
    return (f"{round(metres * 100)} cm tall" if metres < 1.0
            else f"{metres:.1f} m tall")


def _small(p: QPainter, x: float, y: float, w: float, h: float, leaf: QColor,
           colour) -> None:
    """A plant a few pixels tall: its leaf, and its flower's colour on it."""
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(leaf)
    p.drawEllipse(QRectF(x - w / 2, y - h, w, h))
    if colour is not None:
        p.setBrush(colour)
        r = max(1.0, min(2.0, w * 0.3))
        p.drawEllipse(QPointF(x, y - h), r, r)


def _shape(p: QPainter, look: str, x: float, y: float, w: float, h: float,
           ink: QColor, luck: float = 0.5, lit: bool = False) -> None:
    """One plant, its foot at ``x, y``. ``lit`` adds the light on a crown and
    a trunk's own colour; without it, one flat shade."""
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(ink)
    if h < 3 or w < 1.5:
        p.drawEllipse(QPointF(x, y - h / 2), max(0.8, w / 2), max(0.8, h / 2))
        return
    if look in ("tree", "conifer"):
        _trunk(p, x, y, w, h, QColor(_TRUNK) if lit else ink)
        p.setBrush(ink)
    if look == "conifer":
        _conifer(p, x, y, w, h)
    elif look == "tree":
        _crown(p, x, y - h * 0.62, w * 0.5, h * 0.38, ink, luck, lit)
    elif look == "shrub":
        _crown(p, x, y - h * 0.5, w * 0.5, h * 0.5, ink, luck, lit)
    elif look == "mat":
        p.drawChord(QRectF(x - w / 2, y - h, w, h * 2), 0, 180 * 16)
    elif look == "grass":
        _tuft(p, x, y, w, h, ink, 7 if h > 14 else 5)
    else:
        _tuft(p, x, y, w * 0.7, h * 0.92, ink, 5 if h > 14 else 3)


def _trunk(p, x, y, w, h, ink: QColor) -> None:
    p.setBrush(ink)
    thick = max(1.0, min(w * 0.09, h * 0.05))
    p.drawRect(QRectF(x - thick / 2, y - h * 0.4, thick, h * 0.4))


def _conifer(p, x, y, w, h) -> None:
    """Boughs in three or four tiers, narrower as they go up."""
    foot, tiers = h * 0.08, 5 if h > 60 else 4 if h > 26 else 3
    path = QPainterPath(QPointF(x, y - h))
    for side in (1, -1):
        steps = range(1, tiers + 1) if side > 0 else range(tiers, 0, -1)
        for i in steps:
            low = y - h + (h - foot) * i / tiers
            out = w / 2 * (0.25 + 0.75 * i / tiers)
            in_ = out * 0.62 if i < tiers else out
            pair = [(out, low), (in_, low - h * 0.012)]
            for dx, yy in (pair if side > 0 else reversed(pair)):
                path.lineTo(x + side * dx, yy)
    path.closeSubpath()
    p.drawPath(path)


#: The parts of a crown: (across, up, how big), in shares of it; the last
#: three are where the light falls.
_LOBES = ((0, 0, .66), (-.5, .16, .46), (.5, .2, .46), (.34, -.4, .5),
          (-.12, .5, .46), (.3, .5, .4), (-.36, -.34, .5), (0, -.52, .44),
          (-.52, -.06, .36))


def _crown(p, x, y, rx, ry, ink: QColor, luck, lit) -> None:
    """A rounded crown of a few parts, lighter toward its top left."""
    if rx < 3 or ry < 3:
        p.drawEllipse(QPointF(x, y), rx, ry)
        return
    turn = 0.24 * (luck - 0.5)
    for i, (dx, dy, r) in enumerate(_LOBES):
        if i == 6 and lit and rx > 4:
            p.setBrush(ink.lighter(109))
        p.drawEllipse(QPointF(x + (dx + turn * dy) * rx,
                              y + (dy - turn * dx) * ry), r * rx, r * ry)


def _tuft(p, x, y, w, h, ink: QColor, blades: int) -> None:
    """Blades or stems from one foot, the outer ones leaning."""
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(ink, max(0.9, min(1.8, h * 0.05)), Qt.PenStyle.SolidLine,
                  Qt.PenCapStyle.RoundCap))
    path = QPainterPath()
    for i in range(blades):
        t = 2.0 * i / max(1, blades - 1) - 1.0
        path.moveTo(x + t * w * 0.10, y)
        path.quadTo(QPointF(x + t * w * 0.18, y - h * 0.7),
                    QPointF(x + t * w * 0.5, y - h * (1.0 - 0.22 * t * t)))
    p.drawPath(path)
    p.setPen(Qt.PenStyle.NoPen)


def _flowers(p, look, x, y, w, h, colour: QColor, luck: float) -> None:
    """Its flowers where they stand on it: at the top of a stem, over a
    crown."""
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(colour)
    if look in ("tree", "shrub"):
        middle, rx, ry = ((y - h * 0.62, w * 0.42, h * 0.32) if look == "tree"
                          else (y - h * 0.52, w * 0.42, h * 0.42))
        n = max(4, min(24, int(rx * ry / 16)))
        r = max(0.9, min(2.0, rx * 0.1))
        for i in range(n):
            a = 2.39996 * (i + luck * 9)          # the golden angle: even
            d = math.sqrt((i + 0.5) / n)
            p.drawEllipse(QPointF(x + math.cos(a) * rx * d,
                                  middle + math.sin(a) * ry * d), r, r)
        return
    if look == "mat":
        n = max(1, min(6, int(w / 5)))
        for i in range(n):
            t = (i + 0.5) / n * 2 - 1
            p.drawEllipse(QPointF(x + t * w * 0.38,
                                  y - h * (0.9 - 0.35 * t * t)), 1.3, 1.3)
        return
    heads = 3 if w > 7 and h > 9 else 1
    r = max(1.1, min(3.2, w * 0.15))
    for i in range(heads):
        t = (i / max(1, heads - 1) * 2 - 1) if heads > 1 else 0.0
        p.drawEllipse(QPointF(x + t * w * 0.35, y - h * (0.92 - 0.2 * t * t)),
                      r, r)
