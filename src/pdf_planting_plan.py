"""
pdf_planting_plan.py — the PDF's Planting Plan page: what to buy, what it
comes to, what of it is poisonous, and the order it goes in (F40).

Split out of ``pdf_export`` in V5.05, when the page gained its line about
poison (F410, ``src/poison_words.py``). The printer, the page order and the
fonts and colours stay there.

A long list goes on to another sheet (V5.05). It had stopped at the foot of the
first: the example park printed 75 of its 106 kinds, and no total, no line
about poison and no order of work.
"""

from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen

from src.planting_spacing import spacing_words


def total_lines(plan, site_config=None) -> list:
    """The planting plan page's total (V3.78, F287), the text plan's own
    figures (``render_plan_text``): the parts that are there, then the total
    and what a cost range is. The V3.69 review found the page never added its
    lines up."""
    from src.sourcing import format_cost as fc
    from src.planting_plan import price_words
    parts = [f"Plants {fc(plan.plants_low, plan.plants_high)}"]
    if plan.structures_detail:
        parts.append(f"Structures {fc(plan.struct_low, plan.struct_high)}")
    if plan.bed_area_m2 > 0:
        parts.append(f"Mulch {fc(plan.mulch_low, plan.mulch_high)}")
    words = price_words(site_config)
    return ["   ·   ".join(parts),
            f"Estimated total: {fc(plan.grand_low, plan.grand_high)}",
            words[:1].upper() + words[1:] + "."]


class _Sheet:
    """How far down the paper the page has got, and the next sheet when this
    one is full. Lengths are in the page's own units, before ``s``."""

    def __init__(self, painter: QPainter, w: float, h: float, s: float,
                 new_page=None):
        self.painter, self.w, self.h, self.s = painter, w, h, s
        self.new_page = new_page
        self._bar("Planting Plan")

    def _bar(self, title: str) -> None:
        from src.pdf_export import BAR, BAR_TEXT, _font
        p, s = self.painter, self.s
        p.fillRect(QRectF(0, 0, self.w, 35 * s), QColor(BAR))
        p.setPen(QColor(BAR_TEXT))
        p.setFont(_font(14 * s, bold=True))
        p.drawText(QRectF(15 * s, 8 * s, self.w, 25 * s),
                   Qt.AlignmentFlag.AlignLeft, title)
        self.y = 45 * s

    def fits(self, need: float) -> bool:
        return self.y + need * self.s <= self.h - 15 * self.s

    def room(self, need: float, again=None) -> bool:
        """Whether ``need`` more goes on, on a new sheet if this one is full.
        ``again()`` draws what the new sheet repeats, such as a table's column
        heads. ``False`` only where no sheet can be added."""
        if self.fits(need):
            return True
        if self.new_page is None:
            return False
        pen, font = self.painter.pen(), self.painter.font()
        self.new_page()
        self._bar("Planting Plan (continued)")
        if again is not None:
            again()
        self.painter.setPen(pen)
        self.painter.setFont(font)
        return True

    def text(self, words: str, tall: float, left: float = 15) -> None:
        """One line across the page, and down past it."""
        s = self.s
        self.painter.drawText(
            QRectF(left * s, self.y, self.w - (left + 15) * s, 14 * s),
            Qt.AlignmentFlag.AlignLeft, words)
        self.y += tall * s

    def rule(self) -> None:
        from src.pdf_export import RULE
        s = self.s
        self.painter.setPen(QPen(QColor(RULE), 1))
        self.painter.drawLine(int(15 * s), int(self.y),
                              int(self.w - 15 * s), int(self.y))


#: The table's columns: where each starts, and its head. "When" carries a
#: phrase ("Late spring, after the last frost"), so it has the most room.
_COLUMNS = ((15, "Species"), (195, "Form"), (275, "Qty"), (315, "Space"),
            (375, "When"), (570, "Price"))
_SECTIONS = (("native_woody", "Native trees & shrubs"),
             ("native_herb", "Native herbaceous & groundcover"),
             ("cultivated", "Cultivated / non-native"))


def _draw_table(sheet: _Sheet, items, label: str) -> None:
    """One nursery source's plants, a row each."""
    from src.pdf_export import HEAD, INK, MUTED, _font
    from src.sourcing import format_cost
    p, s = sheet.painter, sheet.s

    def heads(words=label):
        p.setFont(_font(9 * s, bold=True))
        p.setPen(QColor(HEAD))
        sheet.text(words, 15)
        p.setFont(_font(7 * s, bold=True))
        p.setPen(QColor(MUTED))
        for x, head in _COLUMNS:
            p.drawText(QRectF(x * s, sheet.y, 120 * s, 12 * s),
                       Qt.AlignmentFlag.AlignLeft, head)
        sheet.y += 11 * s
        sheet.rule()
        sheet.y += 4 * s

    if not sheet.room(41):
        return
    heads()
    p.setFont(_font(7 * s))
    p.setPen(QColor(INK))
    ends = [x for x, _head in _COLUMNS[1:]] + [_COLUMNS[-1][0] + 124]
    for it in items:
        if not sheet.room(11, lambda: heads(f"{label} (continued)")):
            break
        row = (it.common_name, it.form, str(it.qty),
               spacing_words(it.spacing_m), it.planting_window,
               format_cost(it.ext_low, it.ext_high))
        for (x, _head), end, val in zip(_COLUMNS, ends, row):
            p.drawText(QRectF(x * s, sheet.y, max(40, end - x - 4) * s, 12 * s),
                       Qt.AlignmentFlag.AlignLeft, val)
        sheet.y += 11 * s
    sheet.y += 8 * s


def _draw_total(sheet: _Sheet, plan, site_config=None) -> None:
    from src.pdf_export import HEAD, INK, MUTED, _font
    if not plan.items or not sheet.room(47):
        return
    p, s = sheet.painter, sheet.s
    parts, total, words = total_lines(plan, site_config)
    sheet.rule()
    sheet.y += 5 * s
    p.setFont(_font(8 * s))
    p.setPen(QColor(INK))
    sheet.text(parts, 12)
    p.setFont(_font(9 * s, bold=True))
    p.setPen(QColor(HEAD))
    sheet.text(total, 14)
    p.setFont(_font(7 * s))
    p.setPen(QColor(MUTED))
    sheet.text(words, 16)


def _draw_poison(sheet: _Sheet, plan) -> None:
    """What the plan holds that is recorded as poisonous (V5.05, F410), under
    its total. Nothing when none of it is rated."""
    from src import poison_words
    from src.pdf_export import INK, _font, _wrap
    said = [part for text in poison_words.lines(it.plant_id for it in plan.items)
            for part in _wrap(text, 165)]
    sheet.painter.setFont(_font(7 * sheet.s))
    sheet.painter.setPen(QColor(INK))
    for line in said:
        if not sheet.room(11):
            break
        sheet.text(line, 11)
    if said:
        sheet.y += 6 * sheet.s


def _draw_order(sheet: _Sheet, plan) -> None:
    """The order the plants go in, a phase at a time."""
    from src.pdf_export import HEAD, INK, _font, _wrap
    from src.planting_plan import PHASES
    p, s = sheet.painter, sheet.s
    phases = [(phase, season, plan.items_by_phase(phase))
              for phase, season in PHASES]
    phases = [entry for entry in phases if entry[2]]
    if not phases or not sheet.room(75):
        return
    p.setFont(_font(9 * s, bold=True))
    p.setPen(QColor(HEAD))
    sheet.text("Phased planting (work top to bottom)", 15)
    for phase, season, items in phases:
        if not sheet.room(22):
            break
        p.setFont(_font(7 * s, bold=True))
        p.setPen(QColor(HEAD))
        sheet.text(f"{phase}  ·  {season}", 11)
        p.setFont(_font(7 * s))
        p.setPen(QColor(INK))
        for line in _wrap(", ".join(f"{it.common_name} ×{it.qty}"
                                    for it in items), 95):
            if not sheet.room(11):
                break
            sheet.text(line, 11, left=25)
        sheet.y += 3 * s


def draw(painter: QPainter, w: float, h: float, plan, s: float,
         sources=None, heading: str = "Where to buy",
         site_config=None, new_page=None) -> float:
    """Draw the page: the plants grouped by nursery source with form, quantity,
    spacing, when and price; the total; what is recorded as poisonous among
    them; the order they go in; and where to buy. ``new_page()`` turns to
    another sheet; without it the page stops where the paper does. Returns
    final Y."""
    from src.pdf_export import _draw_sources
    sheet = _Sheet(painter, w, h, s, new_page)
    for bucket, label in _SECTIONS:
        items = plan.items_by_source(bucket)
        if items:
            _draw_table(sheet, items, label)
    _draw_total(sheet, plan, site_config)
    _draw_poison(sheet, plan)
    _draw_order(sheet, plan)
    # Where to buy: the same directory list the order file reads (EDF-1).
    # Kept whole, on a sheet of its own if it must be.
    if sheet.room(19 + 11 * max(1, len(sources or ()))) or sheet.fits(30):
        sheet.y = _draw_sources(painter, w, h, sheet.y + 6 * s, s, sources,
                                heading)
    return sheet.y
