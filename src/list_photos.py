"""
list_photos.py — what the plant list, the community list and a community's
page draw alike: a plant's photograph with its kind's colour round it, and how
a name too long for its line is folded (F414, V5.10;
docs/plans/V5.10-the-lists-in-photographs.md).

Design principle P13 — see docs/DESIGN_PHILOSOPHY.md.

* **The colour is the kind's**, or the one a person gave the plant, as on the
  map (``member_colors``), in a thin frame. The owner, of a community's
  photographs (V3.11): the colours "disappear with the plants that have
  pictures. Maybe a simple thin border can remain". It is never the only thing
  that says the kind: a plant's row has the word beside it, and both lists' tips
  and the reader's text do.
* **One size** (:data:`PHOTO`) for both lists, so a plant that is a row of its
  own and in ten communities is read from the disk once. A community's strip
  shows the middle of it where there is less room.
* **Only what is on the screen is asked for**, because only what is painted is
  (``photo_tiles.draw_photo``), at a third of the weight a plant's own page
  has it (``photo_tiles.light``). It is what the privacy words say: the store
  "sees which photographs you are shown".
"""

from __future__ import annotations

from PyQt6.QtCore import QPoint, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QDrag, QPainter, QPen, QPixmap

from src.member_colors import plant_color
from src.photo_tiles import credit, draw_photo, plant_tile

#: A plant's photograph in a list: half as wide again as it is tall, as most
#: were taken, because in a side panel it is the height that is scarce.
PHOTO = QSize(66, 44)
FRAME = 2

#: A list's ground, the row the pointer is on, the one chosen, and the line
#: between two rows.
GROUND, HOVER, CHOSEN, RULE = "#1a2a1a", "#243824", "#2e5a2e", "#1f341f"

#: A line of the wheel, in px: a notch is three, about what a web page moves.
#: Qt's own is a row for each line, and a row is now a photograph tall.
STEP = 40

#: What a name needs beside it before it is folded. Windows' figures for a bold
#: word come out some pixels under its ink, and the last letter is what goes.
SLACK = 10


def framed(p: QPainter, rect: QRectF, plant: dict,
           size: QSize = PHOTO) -> None:
    """``plant``'s photograph in ``rect``, or its flower until there is one,
    with its kind's colour round it."""
    draw_photo(p, rect, plant_tile(plant), 6.0, size)
    inset = FRAME / 2
    p.save()
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor(plant_color(plant)), FRAME))
    p.drawRoundedRect(rect.adjusted(inset, inset, -inset, -inset),
                      6.0 - inset, 6.0 - inset)
    p.restore()


def carry(view, mime, plants) -> None:
    """Drag a row out of ``view`` as its photograph, or a community's first
    three, beside the pointer. Qt's own picture is the whole row, and a row
    this tall hid the box it was to be dropped on (V5.10)."""
    drag = QDrag(view)
    drag.setMimeData(mime)
    plants = list(plants)[:3]
    if plants:
        wide = PHOTO.width() if len(plants) == 1 else 40
        size = QSize(len(plants) * (wide + 3) - 3, PHOTO.height())
        ratio = view.devicePixelRatioF()
        picture = QPixmap(size * ratio)
        picture.setDevicePixelRatio(ratio)
        picture.fill(Qt.GlobalColor.transparent)
        p = QPainter(picture)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        for i, plant in enumerate(plants):
            framed(p, QRectF(i * (wide + 3), 0, wide, PHOTO.height()), plant)
        p.end()
        drag.setPixmap(picture)
        drag.setHotSpot(QPoint(-14, -10))
    drag.exec(Qt.DropAction.CopyAction)


def photo_words(plant: dict) -> str:
    """"Photograph © Name, CC BY", for its tip; ``""`` without one."""
    whose = credit(plant_tile(plant))
    return f"Photograph {whose}" if whose else ""


def fold_parts(text: str) -> list:
    """Where ``text`` may break: between words, but never after "&", so a
    name folds as "Wet Meadow / Aster & Monkeyflower", not "Aster & /
    Monkeyflower" (V3.19 review of QF-10)."""
    words = text.split()
    for i in range(len(words) - 2, -1, -1):
        if words[i] == "&":
            words[i:i + 2] = [f"& {words[i + 1]}"]
    return words


def two_lines(name: str, metrics, width: int) -> str:
    """A name on up to two lines of ``width`` px, cut only when it will not
    fit in two ("Northern Bedstraw" read "Northern Bed…" on one, V3.09)."""
    words = fold_parts(name)
    first = ""
    while words and metrics.horizontalAdvance(
            f"{first} {words[0]}" if first else words[0]) <= width:
        first = f"{first} {words.pop(0)}" if first else words.pop(0)
    if not first:                    # one word longer than the tile
        return metrics.elidedText(name, Qt.TextElideMode.ElideRight, width)
    rest = " ".join(words)
    if not rest:
        return first
    return first + "\n" + metrics.elidedText(rest, Qt.TextElideMode.ElideRight,
                                             width)


def folded(name: str, metrics, width: int) -> list:
    """``name`` on one line of ``width`` px or on two, the second cut only when
    two will not hold it. A second name in brackets has a line of its own."""
    name = " ".join(name.split())     # one pasted in may hold a line break
    if metrics.horizontalAdvance(name) + SLACK <= width:
        return [name]
    first, bracket, other = name.partition(" (")
    if bracket and all(metrics.horizontalAdvance(line) + SLACK <= width
                       for line in (first, "(" + other)):
        return [first, "(" + other]
    return two_lines(name, metrics, max(1, width - SLACK)).split("\n")
