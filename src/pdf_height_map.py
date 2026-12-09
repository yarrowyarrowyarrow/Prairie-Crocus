"""
pdf_height_map.py — the PDF's height page (V3.89, F303).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

Draws ``height_map.HeightMap`` on a page of the design PDF, after the planting
map: what is drawn pale underneath, each plant a disc as wide as it grows in
its height's colour, where the beds are seen from in words, a scale bar, a
north arrow and a key with counts. The model decides everything; this only
draws it, so a test can read the model without Qt.
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF

#: The page's words: what the drawing shows, never that the plan was graded
#: (a hand-placed design is drawn the same way).
TITLE = "Heights, once grown"
SUBTITLE = "North is up. Each plant as wide as it grows."
LEAD = ("Each plant is drawn as wide as it grows and shaded by how tall it "
        "grows. Read it from where you stand: the places named on the "
        "drawing are where the beds are seen from.")
SEEN_HEAD = "Beside where you stand"
SEEN_LINE = ("Within {m} m of the {noun}: {n} {plants}, the tallest growing "
             "to {tallest}")


def draw_height_map(painter: QPainter, w: float, h: float, hm,
                    s: float) -> float:
    """Draw ``hm`` (``height_map.HeightMap``) on the page; returns ``h``."""
    from src.height_map import AREA_LOOK, COLOURS, LINE_LOOK
    from src.pdf_export import INK, MUTED, _font, _page_title
    y = _page_title(painter, w, s, TITLE, SUBTITLE)
    painter.setPen(QColor(INK))
    painter.setFont(_font(9 * s))
    lead = QRectF(15 * s, y, w - 30 * s, 30 * s)
    painter.drawText(lead, int(Qt.AlignmentFlag.AlignLeft
                               | Qt.TextFlag.TextWordWrap), LEAD)
    y += 32 * s

    # The drawing takes what the key, the scale bar and the lines on where
    # it is seen from leave of the page.
    rows = len(hm.key) + (len(hm.seen) + 1 if hm.seen else 0)
    frame_w = w - 40 * s
    frame_h = max(h * 0.4, h - y - (60 + 17 * rows) * s - 30 * s)
    plot_w, plot_h = max(hm.width_m, 0.001), max(hm.height_m, 0.001)
    scale = min(frame_w / plot_w, frame_h / plot_h)        # page units / m
    draw_w, draw_h = plot_w * scale, plot_h * scale
    ox = 20 * s + (frame_w - draw_w) / 2.0
    oy = y + draw_h

    def page(x, yy):
        return QPointF(ox + x * scale, oy - yy * scale)

    painter.save()
    painter.setClipRect(QRectF(ox, y, draw_w, draw_h))
    painter.fillRect(QRectF(ox, y, draw_w, draw_h), QColor("#fbfdf9"))
    thin = max(1.0, 0.8 * s)
    for look, xy in hm.areas:
        fill, edge = AREA_LOOK.get(look, AREA_LOOK["other"])
        pen = QPen(QColor(edge), thin)
        if look == "canopy":
            pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(QColor(fill) if fill else Qt.BrushStyle.NoBrush)
        painter.drawPolygon(QPolygonF([page(*p) for p in xy]))
    for look, pts in hm.lines:
        painter.setPen(QPen(QColor(LINE_LOOK.get(look, "#9a9a9a")),
                            max(1.5, 2.2 * s)))
        painter.drawPolyline(QPolygonF([page(*p) for p in pts]))
    if len(hm.boundary) >= 3:
        painter.setPen(QPen(QColor("#555555"), max(1.0, 1.3 * s)))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolygon(QPolygonF([page(*p) for p in hm.boundary]))
    for x, yy, r, band in hm.discs:
        _disc(painter, page(x, yy), max(1.2 * s, r * scale), band,
              COLOURS, s)
    painter.setFont(_font(8 * s, bold=True))
    for x, yy, words, angle in hm.labels:
        _label(painter, page(x, yy), words, angle, MUTED, s)
    painter.restore()

    y = _scale_and_north(painter, ox, oy, draw_w, scale, s)
    y = _key(painter, w, y, hm, COLOURS, s)
    _seen(painter, w, y + 8 * s, hm, s)
    return h


def _label(painter, centre, words, angle, ink, s) -> None:
    """``words`` centred on ``centre``, turned ``angle`` degrees, on a white
    halo so they read over the plants."""
    painter.save()
    painter.translate(centre)
    if angle:
        painter.rotate(angle)
    box = QRectF(-40 * s, -6 * s, 80 * s, 12 * s)
    painter.setPen(QColor("#ffffff"))
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        painter.drawText(box.translated(dx * 0.8 * s, dy * 0.8 * s),
                         Qt.AlignmentFlag.AlignCenter, words)
    painter.setPen(QColor(ink))
    painter.drawText(box, Qt.AlignmentFlag.AlignCenter, words)
    painter.restore()


def _disc(painter, centre, radius, band, colours, s) -> None:
    painter.save()
    if band == "own":
        painter.setOpacity(0.55)
    painter.setPen(QPen(QColor("#ffffff") if band != "unknown"
                        else QColor("#555555"), max(0.6, 0.6 * s)))
    painter.setBrush(QColor(colours.get(band, "#ffffff")))
    painter.drawEllipse(centre, radius, radius)
    painter.restore()


def _scale_and_north(painter, ox, oy, draw_w, scale, s) -> float:
    from src.pdf_export import INK, _font
    span = draw_w / max(scale, 1e-9)
    bar_m = 1
    for step in (1, 2, 5, 10, 20, 25, 50, 100):
        if step <= span / 2.5:
            bar_m = step
    bar_px, bar_y = bar_m * scale, oy + 12 * s
    painter.setPen(QPen(QColor(INK), max(1.0, 1.2 * s)))
    painter.drawLine(QPointF(ox, bar_y), QPointF(ox + bar_px, bar_y))
    for x in (ox, ox + bar_px):
        painter.drawLine(QPointF(x, bar_y - 4 * s), QPointF(x, bar_y + 4 * s))
    painter.setFont(_font(8 * s))
    painter.drawText(QRectF(ox, bar_y + 5 * s, bar_px, 12 * s),
                     Qt.AlignmentFlag.AlignCenter, f"{bar_m} m")
    nx = ox + draw_w - 14 * s
    painter.drawLine(QPointF(nx, bar_y + 2 * s), QPointF(nx, bar_y - 12 * s))
    painter.drawLine(QPointF(nx, bar_y - 12 * s),
                     QPointF(nx - 3 * s, bar_y - 7 * s))
    painter.drawLine(QPointF(nx, bar_y - 12 * s),
                     QPointF(nx + 3 * s, bar_y - 7 * s))
    painter.drawText(QRectF(nx - 10 * s, bar_y + 5 * s, 20 * s, 12 * s),
                     Qt.AlignmentFlag.AlignCenter, "N")
    return bar_y + 26 * s


def _key(painter, w, y, hm, colours, s) -> float:
    """The bands in one column, each with its count, words in the text ink."""
    from src.pdf_export import HEAD, INK, _font
    painter.setPen(QColor(HEAD))
    painter.setFont(_font(10 * s, bold=True))
    total = sum(n for _b, _w, n in hm.key)
    painter.drawText(QRectF(15 * s, y, w - 30 * s, 14 * s),
                     Qt.AlignmentFlag.AlignLeft,
                     f"Key: {total} plants by how tall they grow")
    y += 17 * s
    painter.setFont(_font(9 * s))
    for band, words, count in hm.key:
        _disc(painter, QPointF(22 * s, y + 6 * s), 5 * s, band, colours, s)
        painter.setPen(QColor(INK))
        painter.drawText(QRectF(32 * s, y, w - 50 * s, 13 * s),
                         Qt.AlignmentFlag.AlignLeft, f"{words}: {count}")
        y += 14 * s
    return y


def _seen(painter, w, y, hm, s) -> None:
    """One line for each place the beds are seen from: how many of the banded
    plants stand beside it and how tall the tallest grows."""
    from src.height_map import height_words
    from src.pdf_export import HEAD, INK, _font
    from src.sight_lines import BESIDE_M
    if not hm.seen:
        return
    painter.setPen(QColor(HEAD))
    painter.setFont(_font(10 * s, bold=True))
    painter.drawText(QRectF(15 * s, y, w - 30 * s, 14 * s),
                     Qt.AlignmentFlag.AlignLeft, SEEN_HEAD)
    y += 17 * s
    painter.setPen(QColor(INK))
    painter.setFont(_font(9 * s))
    for noun, count, tallest in hm.seen:
        words = SEEN_LINE.format(m=f"{BESIDE_M:g}", noun=noun, n=count,
                                 plants="plant" if count == 1 else "plants",
                                 tallest=height_words(tallest))
        painter.drawText(QRectF(22 * s, y, w - 40 * s, 13 * s),
                         Qt.AlignmentFlag.AlignLeft, words)
        y += 14 * s
