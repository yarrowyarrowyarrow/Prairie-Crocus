"""
pdf_plan_drawing.py — the design PDF's keyed plan page (V4.31, F351).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

Draws ``plan_drawing.PlanDrawing`` before the numbered planting map: the lot
from above with its paths, beds and things placed, each plant a dot in a green
as dark as it grows tall, the trees already standing as crowns, a number on
each named place, a scale bar, a north arrow, a legend and the key. The model
decides everything; this only draws it. A key too long for the page goes on
to the next, so nothing is cut off.
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFontMetricsF, QPen, QPolygonF

TITLE = "The plan, keyed"
SUBTITLE = "North is up. Each number is named in the key below the drawing."
#: The plants' greens, light to dark by how tall they grow, as the park's
#: hand-drawn sheet coloured them; white for a height not recorded.
GREENS = {"low": "#b4d99b", "mid": "#6aab4f", "tall": "#2f6b25",
          "own": "#1d4a17", "unknown": "#ffffff"}
#: Each drawn area's (fill, outline), firmer than the height page's.
AREA_LOOK = {"building": ("#d0d0d0", "#6f6f6f"),
             "path": ("#ebe3d2", "#a8976f"),
             "lawn": ("#e3efd3", "#93b178"),
             "bed": ("#f7f0de", "#b39a69"),
             "water": ("#d7e7ee", "#7fa3b3"),
             "other": ("#e6e6e6", "#8c8c8c"),
             "canopy": ("#e2edd9", "#9fb98f")}
_COLS = 3


def plan_page(painter, printer, w: float, h: float, project: dict,
              s: float) -> bool:
    """The keyed plan, on a new page, when the design names anything;
    ``False`` when it is left out."""
    try:
        from src.plan_drawing import build_plan_drawing
        pd = build_plan_drawing(project)
    except Exception:                                      # noqa: BLE001
        from src.log import get_logger
        get_logger(__name__).warning("The keyed plan was left out",
                                     exc_info=True)
        return False
    if not pd.key:
        return False
    printer.newPage()
    draw_plan_drawing(painter, w, h, pd, s, new_page=printer.newPage)
    return True


def draw_plan_drawing(painter, w: float, h: float, pd, s: float,
                      new_page=None) -> float:
    """Draw ``pd`` from the top of the page; returns ``h``."""
    from src.height_map import LINE_LOOK
    from src.pdf_export import _page_title
    from src.pdf_height_map import _scale_and_north
    hm = pd.under
    y = _page_title(painter, w, s, TITLE, SUBTITLE)
    row_h = 30 * s
    rows = -(-len(pd.key) // _COLS)
    frame_w = w - 40 * s
    frame_h = max(h * 0.42, h - y - (82 * s) - rows * row_h)
    plot_w, plot_h = max(hm.width_m, 0.001), max(hm.height_m, 0.001)
    scale = min(frame_w / plot_w, frame_h / plot_h)        # page units / m
    draw_w, draw_h = plot_w * scale, plot_h * scale
    ox, oy = 20 * s + (frame_w - draw_w) / 2.0, y + draw_h

    def page(x, yy):
        return QPointF(ox + x * scale, oy - yy * scale)

    painter.save()
    painter.setClipRect(QRectF(ox, y, draw_w, draw_h))
    painter.fillRect(QRectF(ox, y, draw_w, draw_h), QColor("#fdfdfb"))
    thin = max(1.0, 0.8 * s)
    for look, xy in hm.areas:
        fill, edge = AREA_LOOK.get(look, AREA_LOOK["other"])
        painter.setPen(QPen(QColor(edge), thin))
        painter.setBrush(QColor(fill))
        painter.drawPolygon(QPolygonF([page(*p) for p in xy]))
    for look, pts in hm.lines:
        painter.setPen(QPen(QColor(LINE_LOOK.get(look, "#9a9a9a")),
                            max(1.5, 2.2 * s)))
        painter.drawPolyline(QPolygonF([page(*p) for p in pts]))
    if len(hm.boundary) >= 3:
        painter.setPen(QPen(QColor("#444444"), max(1.2, 1.5 * s)))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolygon(QPolygonF([page(*p) for p in hm.boundary]))
    for x, yy, r, band in hm.discs:          # biggest first
        rad = max(1.1 * s, min(r, 2.0) * scale * 0.55)
        painter.setPen(QPen(QColor("#555555") if band == "unknown"
                            else QColor("#ffffff"), max(0.4, 0.4 * s)))
        painter.setBrush(QColor(GREENS.get(band, "#ffffff")))
        painter.drawEllipse(page(x, yy), rad, rad)
    _marks(painter, pd, page, s)
    painter.restore()

    y = _scale_and_north(painter, ox, oy, draw_w, scale, s)
    y = _legend(painter, w, y + 4 * s, pd, s)
    _key(painter, w, h, y + 6 * s, pd, s, row_h, new_page)
    return h


def _mark(painter, centre: QPointF, number: int, s: float) -> None:
    """A number in a white circle, readable over any fill."""
    from src.pdf_export import INK, _font
    r = 5.6 * s
    painter.setPen(QPen(QColor(INK), max(0.8, 0.9 * s)))
    painter.setBrush(QColor("#ffffff"))
    painter.drawEllipse(centre, r, r)
    painter.setFont(_font(6.5 * s, bold=True))
    painter.drawText(QRectF(centre.x() - r, centre.y() - r, 2 * r, 2 * r),
                     Qt.AlignmentFlag.AlignCenter, str(number))


def _marks(painter, pd, page, s: float) -> None:
    """Every number once, then its other pieces' where there is room."""
    gap = (2 * 5.6 + 1.5) * s
    placed: list = []

    def free(p):
        return all((p.x() - q.x()) ** 2 + (p.y() - q.y()) ** 2 >= gap * gap
                   for q in placed)

    for number, pts in pd.marks:
        placed.append(page(*pts[0]))
        _mark(painter, placed[-1], number, s)
    for number, pts in pd.marks:
        for pt in pts[1:]:
            p = page(*pt)
            if free(p):
                placed.append(p)
                _mark(painter, p, number, s)


def _legend(painter, w: float, y: float, pd, s: float) -> float:
    """One line: the plants' greens with their heights and counts, and the
    trees already standing."""
    from src.pdf_export import INK, _font
    painter.setFont(_font(8 * s))
    fm = QFontMetricsF(painter.font())
    x = 20 * s
    items = [(GREENS[b], f"{words} ({n:,})") for b, words, n in
             pd.under.key if n]
    if pd.trees:
        items.append((AREA_LOOK["canopy"][0],
                      f"Trees already standing ({pd.trees:,})"))
    for colour, words in items:
        painter.setPen(QPen(QColor("#555555"), max(0.5, 0.5 * s)))
        painter.setBrush(QColor(colour))
        painter.drawEllipse(QPointF(x + 4 * s, y + 6 * s), 4 * s, 4 * s)
        painter.setPen(QColor(INK))
        painter.drawText(QPointF(x + 11 * s, y + 9 * s), words)
        x += 11 * s + fm.horizontalAdvance(words) + 12 * s
        if x > w - 120 * s:
            x, y = 20 * s, y + 14 * s
    return y + 16 * s


def _key(painter, w, h, y, pd, s, row_h, new_page) -> None:
    """The key in columns, top to bottom then across; a key too long for the
    page goes on to the next."""
    from src.pdf_export import INK, MUTED, _font, _page_title
    from src.plan_drawing import key_lines
    col_w = (w - 40 * s) / _COLS
    entries = list(pd.key)
    while entries:
        fit = max(1, int((h - 15 * s - y) // row_h))
        chunk, entries = entries[:fit * _COLS], entries[fit * _COLS:]
        rows = -(-len(chunk) // _COLS)
        for i, e in enumerate(chunk):
            cx = 20 * s + (i // rows) * col_w
            cy = y + (i % rows) * row_h
            _mark(painter, QPointF(cx + 5.6 * s, cy + 6 * s), e.number, s)
            tx, tw = cx + 15 * s, col_w - 19 * s
            for j, line in enumerate(key_lines(e)):
                if not line:
                    continue
                painter.setFont(_font(8 * s, bold=(j == 0)))
                painter.setPen(QColor(INK if j == 0 else MUTED))
                text = QFontMetricsF(painter.font()).elidedText(
                    line, Qt.TextElideMode.ElideRight, tw)
                painter.drawText(QPointF(tx, cy + (9 + 9.5 * j) * s), text)
        if entries and new_page is not None:
            new_page()
            y = _page_title(painter, w, s, TITLE + " (continued)",
                            "The key, continued.") + 4 * s
        elif entries:
            break
