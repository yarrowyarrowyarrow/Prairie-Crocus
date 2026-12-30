"""
pdf_cover.py — the printed plan's first page: the yard from above, in flower, and
how it is doing (F415, V5.11; docs/plans/V5.11-a-plan-to-read-outdoors.md).

Design principle P13 — see docs/DESIGN_PHILOSOPHY.md.

Until V5.11 the first page was a picture of the screen, with the map's buttons
on it and the yard a speck in the middle, and six paragraphs beneath. The yard
is now drawn as large as the page lets it be: every plant as wide as it grows,
in its flowers' colour, the trees over the beds. Under it is the Overview's six
items (OV-12: the same figures, from ``yard_overview_items``), each led by its
picture as the Design tab leads it: the season in its flowers' colours, three of
the animals, the signs of care, the money and the hours in a short table.

A lot that runs north to south stands at the head of the left column, where it
is larger than over the six items. There is no habitat score (O1).
"""

from __future__ import annotations

import math
from datetime import datetime

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPen, QPolygonF

from src.pdf_sheet import (
    BODY, HEAD, HEADING, MUTED, SMALL, STATUS_INK, STRONG, TITLE, Block, Paper,
    Type, fitted, scale_and_north, wide, wrapped,
)

CAPTION = ("Your yard from above once it has grown: each plant as wide as it "
           "grows, in its flowers' colour.")
BARE = "Your yard from above."
#: The least and the most height the drawing takes over the six items (mm).
LEAST, MOST = 62.0, 128.0
_GUTTER = 8.0

#: What is drawn on the lot: (fill, edge).
LOOKS = {"building": ("#dcdcd7", "#8d8d86"), "path": ("#ece4d3", "#cdbf9f"),
         "lawn": ("#dfecd0", "#bcd0a4"), "bed": ("#efe5cf", "#cdb98c"),
         "dug": ("#d3e7de", "#86b0a3"), "channel": ("#c9dee8", "#7f9fae"),
         "water": ("#cfe3ec", "#8db3c4"), "other": ("#e9e8e2", "#b5b3a9")}
LINES = {"built": ("#85857d", 0.7), "hedge": ("#7da269", 1.6),
         "line": ("#aeaea5", 0.45), "tick": ("#8fa9b4", 0.14)}
_LOT, _LOT_EDGE = "#f0f5ea", "#8fa583"
#: A plant's leaves from above, by its kind.
LEAVES = {"tree": "#77a468", "shrub": "#88b070", "vine": "#8fb68a",
          "grass": "#c9d48f", "sedge": "#bfca8c", "rush": "#b8c088",
          "fern": "#93b97c"}
_LEAF = "#a7c98b"


# ── The yard from above ─────────────────────────────────────────────────────

def _sprinkled(n: int, r: float) -> list:
    """``n`` points spread evenly over a circle of ``r``, as seeds sit in a
    flower's head: the same for the same plant every time it is printed."""
    out = []
    for i in range(n):
        far, turn = r * math.sqrt((i + 0.5) / n), i * 2.399963
        out.append((far * math.cos(turn), far * math.sin(turn)))
    return out


def _plant(p, x: float, y: float, r: float, row: dict) -> None:
    """One plant from above, ``r`` mm across its half: its leaves, and its
    flowers over them in their own colour."""
    from src import flower_colour
    from src.season_picture import SWATCHES
    kind = (row.get("plant_type") or "").lower()
    leaf = QColor(LEAVES.get(kind, _LEAF))
    over = r > 4.5                              # a crown over a bed
    p.save()
    if over:
        p.setOpacity(0.62)
    p.setPen(QPen(leaf.darker(128), 0.14))
    p.setBrush(leaf)
    p.drawEllipse(QPointF(x, y), r, r)
    if over:
        p.setOpacity(1.0)
    found = flower_colour.colours(row)
    if kind == "tree" and (row.get("flower_form") or "none") == "none":
        found = ()                             # a poplar's catkins: not seen
    colour = QColor(SWATCHES.get(found[0], "") if found else "")
    if colour.isValid() and found[0] not in ("green", "brown", "straw"):
        p.setPen(QPen(colour.darker(135), 0.08))
        p.setBrush(colour)
        if r < 1.0:
            p.drawEllipse(QPointF(x, y), r * 0.6, r * 0.6)
        else:
            dot = 0.42 if r < 2.2 else 0.52
            n = max(5, min(46, round((r / dot) ** 2 * (0.2 if over else 0.3))))
            for dx, dy in _sprinkled(n, r * 0.84):
                p.drawEllipse(QPointF(x + dx, y + dy), dot, dot)
    elif kind in ("grass", "sedge", "rush") and r >= 0.8:
        p.setPen(QPen(leaf.darker(140), 0.12))
        for n in range(9):
            a = n / 9 * math.tau
            p.drawLine(QPointF(x, y), QPointF(x + r * .86 * math.cos(a),
                                              y + r * .86 * math.sin(a)))
    p.restore()


def draw_yard(paper: Paper, yard, x: float, y: float, width: float,
              height: float) -> tuple:
    """``yard`` (``planting_places.yard``) as large as ``width`` by ``height``
    mm lets it be, in the middle of the width. Returns ``(height, mm to a
    metre)``."""
    from src import pdf_places
    from src.photo_tiles import plant_rows
    k = min(width / yard.width_m, height / yard.height_m)
    w, h = yard.width_m * k, yard.height_m * k
    x += (width - w) / 2
    p = paper.painter

    def at(mx, my) -> QPointF:
        return QPointF(x + mx * k, y + h - my * k)

    def shape(points) -> QPolygonF:
        return QPolygonF([at(*q) for q in points])

    rows = plant_rows(s.plant_id for s in yard.spots)
    solid = [r for r in yard.around if not r.line and r.look != "canopy"]
    p.save()
    p.setClipRect(QRectF(x, y, w, h))
    for ring in yard.rings:
        p.setPen(QPen(QColor(_LOT_EDGE), 0.4))
        p.setBrush(QColor(_LOT))
        p.drawPolygon(shape(ring))
    for r in sorted(solid, key=lambda r: r.look == "building"):
        fill, edge = LOOKS.get(r.look, LOOKS["other"])
        p.setPen(QPen(QColor(edge), 0.22))
        p.setBrush(QColor(fill))
        p.drawPolygon(shape(r.points))
    p.setBrush(Qt.BrushStyle.NoBrush)
    for r in yard.around:
        if r.line:
            ink, thick = LINES.get(r.look, LINES["line"])
            p.setPen(QPen(QColor(ink), thick))
            p.drawPolyline(shape(r.points))
    small = [s for s in yard.spots if s.r * k <= 4.5]
    for s in sorted(small, key=lambda s: -s.r):
        q = at(s.x, s.y)
        _plant(p, q.x(), q.y(), max(0.5, s.r * k), rows.get(s.plant_id) or {})
    p.setOpacity(0.5)
    for r in yard.around:
        if r.look == "canopy":
            p.setPen(QPen(QColor("#6f9560"), 0.25, Qt.PenStyle.DashLine))
            p.setBrush(QColor("#a9c79a"))
            p.drawPolygon(shape(r.points))
    p.setOpacity(1.0)
    for s in sorted((s for s in yard.spots if s.r * k > 4.5),
                    key=lambda s: s.r):
        q = at(s.x, s.y)
        _plant(p, q.x(), q.y(), s.r * k, rows.get(s.plant_id) or {})
    p.restore()
    pdf_places.name_things(paper, yard, [r for r in solid
                                         if r.look == "building"],
                           k, x, y + h)
    return h, k


# ── How your yard is doing ──────────────────────────────────────────────────

def _titled(item) -> Block:
    """An item's title with its status after it, in the status's own colour
    (V3.78, F287)."""
    block = Block(after=4.6)
    if item.key == "empty":                    # its title is the heading's
        return block

    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        word = item.status_word
        paper.write(x, y, fitted(item.title, HEADING, w), HEADING)
        if word:
            how = Type(9, True, STATUS_INK.get(item.status, HEAD))
            left = x + wide(item.title, HEADING) + 3.0
            if left + wide(word, how) <= x + w:
                paper.write(left, y + 1.0, word, how)
    return block.draw(HEADING.leading + 0.4, draw)


def _season(months: list):
    """The kinds in flower each month, a column of their colours."""
    from src.season_picture import SWATCHES
    there = [m.month for m in months if m.flowers] or [4, 10]
    shown = [m for m in months
             if min(4, there[0]) <= m.month <= max(10, there[-1])]
    most = max((m.flowers for m in shown), default=0) or 1

    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        p, step = paper.painter, w / len(shown)
        foot = y + 20.0
        for n, m in enumerate(shown):
            left, high = x + n * step + 0.7, 0.0
            for key, count in m.colours:
                tall = 15.0 * count / most
                p.setPen(QPen(QColor(SWATCHES.get(key, "#7f9484")).darker(118),
                              0.12))
                p.setBrush(QColor(SWATCHES.get(key, "#7f9484")))
                p.drawRect(QRectF(left, foot - high - tall, step - 1.4, tall))
                high += tall
            mid = left + (step - 1.4) / 2
            if m.flowers:
                paper.middle(mid, foot - high - 2.1, str(m.flowers), SMALL)
            paper.middle(mid, foot + 2.4, m.name[:3], SMALL)
        paper.line(x, foot, x + w, foot, "#9aa893", 0.25)
    return draw


def _animals(rows: list, credited: list):
    """Three of the animals the plants feed, side by side."""
    from src import pdf_photos

    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        for n, row in enumerate(rows):
            if pdf_photos.draw_animal(
                    paper, QRectF(x + n * 26.0, y, 24.0, 16.0), row):
                credited.append((row["common_name"], row))
    return draw


def _ticks(cues: list):
    """The signs of care, a tick by those that are there."""
    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        p = paper.painter
        for n, (_key, there, words) in enumerate(cues):
            left = x + (n % 2) * w / 2
            top = y + (n // 2) * 5.0
            mid = top + BODY.leading / 2
            if there:
                p.setPen(QPen(QColor(HEAD), 0.6))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawPolyline(QPolygonF([
                    QPointF(left + 0.4, mid), QPointF(left + 1.5, mid + 1.2),
                    QPointF(left + 3.6, mid - 1.5)]))
            else:
                p.setPen(QPen(QColor(MUTED), 0.3, Qt.PenStyle.DashLine))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(QPointF(left + 1.9, mid), 1.5, 1.5)
            paper.write(left + 5.2, top, words[:1].upper() + words[1:],
                        BODY if there else BODY._replace(ink=MUTED))
    return draw


def animals(items: list) -> list:
    """The three animals the first page shows, as catalogue rows, from the
    Overview's ``items``: what the food line names."""
    from src.photo_tiles import animal_rows
    named = next(((item.figure or {}).get("animals") or [] for item in items
                  if item.key == "food"), [])[:3]
    rows = animal_rows(a["fauna_id"] for a in named)
    return [dict(rows.get(a["fauna_id"]) or {}, taxon=a["taxon"],
                 common_name=a["name"]) for a in named]


def _items(items: list, credited: list) -> list:
    """The Overview's items as blocks: each its title, its picture, and as few
    words as the Design tab gives it. ``credited`` gathers the photographs."""
    out = []
    for item in items:
        block, fig = _titled(item), item.figure or {}
        if item.key == "flowers" and any(m.flowers for m in
                                         fig.get("months") or ()):
            block.add(item.lines[0], BODY)
            block.draw(27.0, _season(fig["months"]))
        elif item.key == "food" and fig:
            shown = animals([item])
            block.add(item.lines[0], BODY)
            if shown:
                block.draw(1.4, lambda *_a: None)
                block.draw(17.6, _animals(shown, credited))
            for line in item.lines[1:]:
                block.add(line, SMALL if line == fig.get("caveat") else BODY,
                          above=0.4)
        elif item.key == "street" and fig.get("cues"):
            there = sum(1 for _k, on, _w in fig["cues"] if on)
            block.add(f"{there} of {len(fig['cues'])} signs of care are in "
                      "place.", BODY)
            block.draw(-(-len(fig["cues"]) // 2) * 5.0 + 0.6,
                       _ticks(fig["cues"]))
            if fig.get("next"):
                block.add(fig["next"], BODY)
        elif item.key == "cost" and fig:
            _cost(block, fig)
        else:
            for n, line in enumerate(item.lines):
                block.add(line, BODY if n == 0 or not fig else SMALL,
                          above=0.0 if n == 0 else 0.4)
        out.append(block)
    return out


def _cost(block: Block, fig: dict) -> None:
    """The money and the hours, a line each."""
    from src.yard_overview_items import _dollars, _range
    for name, low, high in fig["money"]:
        block.add(name, BODY, right=_dollars(low, high), right_how=STRONG,
                  above=0.3)
    for n, (name, low, high) in enumerate(fig["hours"]):
        block.add(f"Work, {name[:1].lower()}{name[1:]}", BODY,
                  right=f"{_range(low, high)} hours" + (" a year" if n else ""),
                  right_how=STRONG, above=0.3)
    if fig.get("litres"):
        block.add("Water, a dry week in the first summer", BODY,
                  right=f"{fig['litres']} L", right_how=STRONG, above=0.3)
    # Whose prices they are: the plants', and the gravel's where there is some
    # (V5.22), which are asked of another shop.
    whose = [f"{what} {fig[key]}" for key, what in
             (("note", "plants"), ("gravel_note", "gravel")) if fig.get(key)]
    if whose:
        block.add("Prices are an estimate: " + ", ".join(whose) + "."
                  if fig.get("gravel_note") else
                  f"Prices are an estimate {fig['note']}.", SMALL, above=0.4)


# ── The page ────────────────────────────────────────────────────────────────

def dated(when: datetime) -> str:
    return f"{when.day} {when:%B} {when.year}"


def draw(paper: Paper, project: dict, placed_plants: list, *, zone=None,
         place: str = "", map_pixmap=None, seen=None) -> list:
    """The first page. ``map_pixmap`` is the map as the screen shows it, for a
    design with nothing drawn on it to draw; ``seen`` the Overview's items
    where they have been worked out (``yard_overview_items.overview``). Returns
    ``[(name, row)]`` of the animals whose photographs were printed."""
    from src import planting_places
    from src import yard_overview_items as yi
    credited: list = []
    for line in wrapped(paper.name or "Your yard", TITLE, paper.width)[:2]:
        paper.write(0, paper.y, line, TITLE)
        paper.y += TITLE.leading
    said = [w for w in (place, f"Zone {zone}" if zone else "",
                        dated(datetime.now())) if w]
    paper.para("  ·  ".join(said), BODY._replace(ink=MUTED))
    paper.y += 3.4
    try:
        items = _items(yi.overview(project) if seen is None else seen,
                       credited)
    except Exception:                                      # noqa: BLE001
        paper.without("the summary on its first page")
        items = []
    yard = planting_places.yard(project, placed_plants)
    if yard is None:
        _screen(paper, map_pixmap)
        _doing(paper, items)
        return credited
    over = min(MOST, max(LEAST, paper.left() - 26.0 - paper.measure(items)))
    beside = _column_room(paper, yard, items)
    half = (paper.width - _GUTTER) / 2
    if beside and min(half / yard.width_m, beside / yard.height_m) > 1.05 * min(
            paper.width / yard.width_m, over / yard.height_m):
        paper.flow(_beside(paper, yard, items, beside), gutter=_GUTTER)
        return credited
    high, k = draw_yard(paper, yard, 0, paper.y, paper.width, over)
    paper.y += high + 1.6
    paper.y += _caption(paper, yard, k, 0.0, paper.y, paper.width) + 4.2
    _doing(paper, items)
    return credited


def _caption(paper: Paper, yard, k: float, x: float, y: float,
             width: float) -> float:
    """What the drawing is, its scale and the way north, under it. Returns how
    tall that was."""
    start = scale_and_north(paper, x + width, y, k)
    lines = wrapped(CAPTION if yard.spots else BARE, SMALL, start - x - 4)
    for n, line in enumerate(lines):
        paper.write(x, y + n * SMALL.leading, line, SMALL)
    return len(lines) * SMALL.leading


def _headed(first: Block) -> Block:
    """*How your yard is doing* over the first of its items, kept with it."""
    from src import yard_overview_items as yi
    how = Type(14, True, HEAD)

    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        paper.write(x, y, yi.TITLE, how)
        paper.line(x, y + how.leading + 0.4, x + w, y + how.leading + 0.4)
    return Block(after=first.after).draw(how.leading + 3.4, draw).then(first)


def _doing(paper: Paper, items: list) -> None:
    """The six items across the page, under one heading."""
    from src import yard_overview_items as yi
    if not items:
        return
    how = Type(14, True, HEAD)
    paper.write(0, paper.y, yi.TITLE, how)
    paper.y += how.leading + 0.4
    paper.line(0, paper.y, paper.width, paper.y)
    paper.y += 3.0
    paper.flow(items)


def _beside(paper: Paper, yard, items: list, room: float) -> list:
    """The yard at the head of the left column, no taller than ``room``, and
    the six items after it, down the left and then the right."""
    half = (paper.width - _GUTTER) / 2
    k = min(half / yard.width_m, room / yard.height_m)
    high = yard.height_m * k + 2.0 + len(wrapped(
        CAPTION, SMALL, half - 48)) * SMALL.leading

    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        tall, scale = draw_yard(paper, yard, x, y, w, room)
        _caption(paper, yard, scale, x, y + tall + 1.6, w)
    return [Block(after=5.0).draw(high, draw), _headed(items[0])] + items[1:]


def _column_room(paper: Paper, yard, items: list) -> float:
    """The tallest the yard can stand at the head of a column with every item
    still on the page; 0 where it cannot."""
    room = paper.left() - 18.0
    while items and room >= LEAST:
        if paper.measure(_beside(paper, yard, items, room),
                         gutter=_GUTTER) <= paper.left() - 0.1:
            return room
        room -= 4.0
    return 0.0


def _screen(paper: Paper, map_pixmap) -> None:
    if map_pixmap is None or map_pixmap.isNull():
        return
    k = min(paper.width / map_pixmap.width(), 110.0 / map_pixmap.height())
    w, h = map_pixmap.width() * k, map_pixmap.height() * k
    paper.painter.drawPixmap(QRectF((paper.width - w) / 2, paper.y, w, h),
                             map_pixmap, QRectF(map_pixmap.rect()))
    paper.y += h + 5.0
