"""
pdf_photos.py — a plant's photograph on paper, and whose it is (F415, V5.11;
docs/plans/V5.11-a-plan-to-read-outdoors.md).

Design principle P13 — see docs/DESIGN_PHILOSOPHY.md.

A person at a nursery knows *Heuchera richardsonii* when they see it. The
shopping list shows each plant to buy as the app's own lists do: its photograph,
cropped and framed in its kind's colour, or its drawn flower where there is no
photograph on this computer. Printing never asks the internet for one: whoever
prints fetches first (``print_flow``).
"""

from __future__ import annotations

import re
from typing import Iterable

from PyQt6.QtCore import QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QPainterPath, QPen

from src.member_colors import plant_color
from src.pdf_sheet import HEAD, Paper, whole

#: Dots to a millimetre a photograph is printed at (300 to the inch).
DOTS = 300 / 25.4
_ROUND, _FRAME = 1.3, 0.7


def draw(paper: Paper, rect: QRectF, plant: dict) -> bool:
    """``plant``'s photograph in ``rect`` (mm), framed, or its flower. True when
    it was the photograph."""
    from src import photo_tiles
    return _draw(paper, rect, photo_tiles.plant_tile(plant or {}),
                 plant_color(plant))


def draw_animal(paper: Paper, rect: QRectF, animal: dict) -> bool:
    """``animal``'s photograph, or the sign of its group."""
    from src import photo_tiles
    return _draw(paper, rect, photo_tiles.animal_tile(animal or {}), "#8fa583")


def _draw(paper: Paper, rect: QRectF, tile, edge: str) -> bool:
    from src import glyphs, photo_tiles
    p = paper.painter
    shape = QPainterPath()
    shape.addRoundedRect(rect, _ROUND, _ROUND)
    pix = photo_tiles.on_disk(
        (tile.url, photo_tiles.light(tile.url)),
        QSize(round(rect.width() * DOTS), round(rect.height() * DOTS)))
    p.save()
    if pix is not None:
        p.setClipPath(shape)
        p.drawPixmap(rect, pix, QRectF(pix.rect()))
        p.setClipping(False)
    else:
        p.fillPath(shape, QColor("#f3f6ef"))
        side = min(rect.width(), rect.height()) * 0.72
        at = QRectF(rect.center().x() - side / 2,
                    rect.center().y() - side / 2, side, side)
        if tile.taxon:
            glyphs.animal(p, at, tile.taxon, HEAD, "#f3f6ef")
        else:
            glyphs.flower(p, at, tile.form, tile.colour)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor(edge), _FRAME))
    inset = _FRAME / 2
    p.drawRoundedRect(rect.adjusted(inset, inset, -inset, -inset),
                      _ROUND - inset, _ROUND - inset)
    p.restore()
    return pix is not None


def credits(printed: Iterable[tuple]) -> str:
    """Whose the photographs are, by licence: 'CC BY-NC: Kim (Clouded Sulphur) ·
    CC BY: Caleb Catto (12, 87), …'. ``printed`` is ``(what it is known by,
    row)`` of each one printed: an animal's name, or the number a plant carries
    on the shopping list. The licences ask for the name and the licence of
    each; a licence said once for all of its names keeps a hundred to a few
    lines, and its own name is never cut ("CC", then "BY-SA" on the next page).
    """
    from src import photo_tiles
    whose: dict = {}
    for known, row in printed:
        tile = (photo_tiles.plant_tile if isinstance(known, int)
                else photo_tiles.animal_tile)(row or {})
        said = re.sub(r"\s+", " ", photo_tiles.credit(tile) or "").strip()
        if not said:
            continue
        who, comma, licence = said.rpartition(", ")
        if not comma:
            who, licence = said, "As recorded"
        whose.setdefault(licence, {}).setdefault(
            who.removeprefix("© "), []).append(known)

    def nth(known) -> tuple:                    # animals, then by number
        return isinstance(known, int), str(known).zfill(6)
    return "  ·  ".join(
        whole(f"{licence}:") + " " + ", ".join(
            f"{who} ({', '.join(str(k) for k in sorted(of, key=nth))})"
            for who, of in sorted(names.items(),
                                  key=lambda e: min(map(nth, e[1]))))
        for licence, names in sorted(whose.items()))
