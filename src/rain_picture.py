"""
rain_picture.py — a year's rain and snow, drawn (F435, V5.13;
docs/plans/V5.13-a-use-test-and-the-rain.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

Site Info said the year's water in seven lines, its twelve months in a row of
figures (*Jan 22  Feb 14  Mar 16 …*). The owner, 28 December 2026: *"I would
like the precipitation to be more nicely visually represented."* It is a
picture now, under the four lines: a column for each month, blue for what
falls as rain and white on top of it for what falls as snow, and the months
things grow in marked under them.

* **Not one figure is worked out here.** Each is ``src/precip_split.py``'s, as
  the lines had it, and stands over its own column: nobody has to point at one
  to read it.
* **Snow is as deep as the water it melts to**, never as deep as it lies: a
  depth of snow would be a figure nobody measured (``precip_split``).
* **Nothing known draws nothing** (P9): no pin, or one no normal reaches, and
  there is no card. What is estimated says *about*.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainterPath, QPen

from src import glossary, glyphs, picture_style as ps
from src.design_cards import Card, marked
from src.pictures import Picture, bar, face, plain, show_with_page, width_of
from src.precip_split import GROWING_MONTHS, add_estimated_split
from src.site_summary import MONTHS

_MIDDLE = Qt.AlignmentFlag.AlignCenter

#: Under the months of ``GROWING_MONTHS``, and over the first of the year,
#: where the columns are low.
GROWING, UNIT = "growing season", "mm each month"


def month_words(name: str, rain: float, snow: float) -> str:
    """"April: 26 mm, 12 of it snow"."""
    whole, white = round(rain + snow), round(snow)
    if not white:
        return f"{name}: {whole} mm of rain"
    if white >= whole:
        return f"{name}: {whole} mm, all of it snow"
    return f"{name}: {whole} mm, {white} of it snow"


class YearOfWater(Picture):
    """Twelve columns: the rain, and the snow that lies on it."""

    #: The figures, the columns at their tallest, the months' names, the line
    #: under the growing ones and its word (px).
    TOP, PLOT, NAMES, LINE = 18, 66, 18, 20
    THICK = 24

    def __init__(self, parent=None):
        super().__init__(parent)
        self._months: list = []
        self.setFixedHeight(self.TOP + self.PLOT + self.NAMES + self.LINE)
        self.setMinimumWidth(240)

    def show_year(self, rain: list, snow: list) -> None:
        """Each month's millimetres of water that fall as rain, and as snow."""
        self._months = list(zip(MONTHS, rain, snow))
        self.say("Rain and snow, month by month. " + ". ".join(
            month_words(*m) for m in self._months) + ".")
        self.update()

    def months(self) -> list:
        return list(self._months)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        if not self._months:
            return
        each = self.width() / len(self._months)
        most = max(rain + snow for _n, rain, snow in self._months) or 1.0
        wide, foot = min(self.THICK, each * 0.62), float(self.TOP + self.PLOT)
        for i, (name, rain, snow) in enumerate(self._months):
            slot = QRectF(i * each, 0, each, self.height())
            left, whole = slot.center().x() - wide / 2, rain + snow
            top = foot - self.PLOT * whole / most
            wet = max(2.0, self.PLOT * rain / most) if rain > 0 else 0.0
            if snow > 0:
                # A line of the card between the two, and no less than can be
                # seen of either.
                low = foot - wet - (2.0 if wet else 0.0)
                top = min(top, low - 2.5)
                _drift(p, QRectF(left - 1, top, wide + 2, low - top))
            bar(p, QRectF(left, foot - wet, wide, wet), ps.WATER, 4.0,
                "none" if snow > 0 else "top")
            p.setFont(face(self, ps.SMALL, True))
            p.setPen(QColor(ps.INK if whole == most else ps.BODY))
            p.drawText(QRectF(slot.left(), top - 17, each, 16), _MIDDLE,
                       f"{whole:.0f}")
            p.setFont(face(self, ps.SMALL))
            p.setPen(QColor(ps.MUTED))
            p.drawText(QRectF(slot.left(), foot + 2, each, 16), _MIDDLE,
                       ps.MONTH_INITIALS[i])
            self._zones.append((slot, month_words(name, rain, snow)))
        p.drawText(QRectF(2, 0, 5 * each, 16), Qt.AlignmentFlag.AlignLeft,
                   UNIT)
        p.setPen(QPen(QColor(ps.EDGE), 1))
        p.drawLine(QPointF(0, foot + .5), QPointF(self.width(), foot + .5))
        self._growing(p, each, foot + self.NAMES)

    def _growing(self, p, each: float, y: float) -> None:
        """A leaf-green line under the months things grow in, and its word in
        a break in the middle of it."""
        left = (GROWING_MONTHS[0] - 1) * each + 3
        right = GROWING_MONTHS[-1] * each - 3
        font = face(self, ps.SMALL)
        half = width_of(font, GROWING) / 2 + 7
        middle = (left + right) / 2
        p.setPen(QPen(QColor(ps.LEAF), 2, Qt.PenStyle.SolidLine,
                      Qt.PenCapStyle.RoundCap))
        for a, b in ((left, middle - half), (middle + half, right)):
            p.drawLine(QPointF(a, y + 9), QPointF(b, y + 9))
        for x in (left, right):
            p.drawLine(QPointF(x, y + 5), QPointF(x, y + 9))
        p.setFont(font)
        p.setPen(QColor(ps.MUTED))
        p.drawText(QRectF(middle - half, y, 2 * half, 18), _MIDDLE, GROWING)


def _drift(p, rect: QRectF) -> None:
    """Snow as it lies on a thing: level below, a soft top, over its edges."""
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(ps.SNOW))
    soft = min(rect.height(), rect.width() * 0.45)
    path = QPainterPath(rect.bottomLeft())
    path.lineTo(rect.left(), rect.top() + soft)
    path.cubicTo(QPointF(rect.left(), rect.top() + soft * 0.35),
                 QPointF(rect.left() + rect.width() * 0.2, rect.top()),
                 QPointF(rect.center().x(), rect.top()))
    path.cubicTo(QPointF(rect.right() - rect.width() * 0.2, rect.top()),
                 QPointF(rect.right(), rect.top() + soft * 0.35),
                 QPointF(rect.right(), rect.top() + soft))
    path.lineTo(rect.bottomRight())
    path.closeSubpath()
    p.drawPath(path)


def _near(mm: float, about: str) -> str:
    """An estimate to the nearest 10 mm: "about 347" claims more than it knows
    (P9, V5.28)."""
    return f"{round(mm / 10.0) * 10:.0f}" if about else f"{mm:.0f}"


class RainCard(Card):
    """*Rain and snow*: the year, and what each of the two does for a yard."""

    def __init__(self, parent=None):
        super().__init__("Rain and snow", why=glossary.explain(glossary.RAIN),
                         parent=parent)
        self.year = self.add(YearOfWater())
        self.rain = self.add(marked(glyphs.drop, ""))
        self.snow = self.add(marked(glyphs.flake, ""))
        show_with_page(self, False)

    def show_rain(self, data: Optional[dict]) -> None:
        """``data`` is a pin's normals (``property_data.fetch_rainfall``), or
        ``None`` where none are known."""
        months = (data or {}).get("monthly_mm") or []
        known = len(months) == 12 and sum(months) > 0
        show_with_page(self, known)
        if not known:
            return
        if not data.get("monthly_snow_mm"):
            data = add_estimated_split(data)
        about = ("About " if "estimated" in (data["snow_split_source"] or "")
                 else "")
        self.year.show_year(data["monthly_rain_mm"], data["monthly_snow_mm"])
        self.rain.words.setText(
            f"{about}{_near(data['growing_season_rain_mm'], about)} mm of rain "
            "while plants grow")
        self.snow.words.setText(
            f"{about}{_near(data['annual_snow_mm'], about)} mm of water waits "
            "as snow")
        self.why.set_words(plain("\n\n".join(filter(None, (
            glossary.explain(glossary.RAIN)
            + (" How much falls as snow is an estimate." if about else ""),
            data.get("source") or "")))))
