"""
plant_list_view.py — the plant list every picker shows: one model, one row
delegate (Chunk 4; one list for three pickers since V3.00).

Split out of ``src/plant_panel.py`` in Chunk 4 of the strengthening plan. Since
F192 (V3.00) the Browse tab, the Plant Directory and the community builder all
show this list through ``src/plant_picker.py``.

**The card is gone.** Until V3.00 a ▶ at the right of a row expanded it into a
detail block painted underneath, at a height estimated before painting: on
Saskatoon Berry the wildlife line stopped at the seventh of 26 animals with a
trailing comma and the next line drew over it, nothing could be selected, and a
screen reader was given nothing. A plant's page now opens beside the list as
widgets (``src/species_page.py``).

**A row is its photograph** (F414, V5.10; the owner: "Add the photos"): the
plant, its name, and under the name its kind in a word and its Latin name. The
photograph's thin frame is the kind's colour, which the word beside it explains;
it had been a dot that nothing did. ``src/list_photos.py`` has what this list
and the community list draw alike. How many are in the design stands at the
right as "×2", and each part has its own tip (finding 5 of the V2.98 review). A
row's accessible text carries the same facts, so a screen reader is not left
with the common name alone.

The leading-underscore names are kept for parity with the pre-split history;
they are imported by name from the panels.
"""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import (
    Qt, QAbstractListModel, QModelIndex, QRect, QRectF, QSize, QEvent,
    pyqtSlot, QMimeData, QByteArray,
)
from PyQt6.QtGui import (
    QColor, QIcon, QPixmap, QPainter, QFont, QBrush, QPen, QFontMetrics,
)
from PyQt6.QtWidgets import (
    QListView, QStyledItemDelegate, QStyle, QStyleOptionViewItem, QToolTip,
)


# ── Type colours ──────────────────────────────────────────────────────────────
# Canonical table lives in src/member_colors (Qt-free); re-exported under
# the historical name for PlantPanel and friends.
from src.member_colors import TYPE_COLORS as _TYPE_COLORS

# ── Vocabulary labels ────────────────────────────────────────────────────────
# One vocabulary since V3.00 (src/plant_filters.py); these names are the ones
# the panels and the species page have always imported from here.
from src import picture_style as ps
from src.list_photos import (
    CHOSEN, GROUND, HOVER, PHOTO, RULE, carry, folded, framed, photo_words,
)
from src.photo_tiles import photos
from src.plant_facets import KIND_WORD
from src.plant_filters import (  # noqa: F401  (re-exported)
    AVAILABILITY_LABELS as _AVAILABILITY_LABELS,
    ROLE_LABELS as _USE_LABELS,
    SUN_LABELS as _SUN_LABELS,
    WATER_LABELS as _WATER_LABELS,
)


def labels_csv(value, label_map: dict[str, str]) -> str:
    """Render a (possibly comma-delimited) condition field as human labels.

    "full_sun,partial_shade" → "Full Sun, Partial Shade". Unknown tokens fall
    back to a title-cased form so the row never shows a raw snake_case key.
    Empty/None → "—". (V1.84)
    """
    from src.plant_conditions import condition_tokens
    parts = [label_map.get(t, t.replace("_", " ").title())
             for t in condition_tokens(value)]
    return ", ".join(parts) or "—"


# ── Shared QListWidget stylesheet ─────────────────────────────────────────────
# Used by both the placed-plants list in OnThisDesignPanel and the plant
# pickers. Kept here next to the other plant-list visual constants so a colour
# or border tweak stays in one place.
_RESULTS_LIST_STYLE = """
QListWidget {
    background: #1a2a1a;
    border: 1px solid #2e4a2e;
    border-radius: 4px;
    color: #c8e6c9;
    font-size: 12px;
    outline: none;
}
QListWidget::item {
    padding: 3px 6px;
    border-bottom: 1px solid #1f341f;
}
QListWidget::item:selected {
    background: #2e5a2e;
    color: #e8f5e9;
}
QListWidget::item:hover {
    background: #243824;
}
"""


def _swatch_icon(color_hex: str, outline: bool = False) -> QIcon:
    """A small filled circle. ``outline`` draws a hairline ring, which the pale
    flower colours need or a white swatch is invisible on a light menu."""
    pix = QPixmap(14, 14)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QBrush(QColor(color_hex)))
    p.setPen(QColor(120, 120, 120) if outline else Qt.PenStyle.NoPen)
    p.drawEllipse(1, 1, 12, 12)
    p.end()
    return QIcon(pix)


def _type_icon(plant_type: str) -> QIcon:
    """Return a small coloured circle icon for the given plant type."""
    return _swatch_icon(_TYPE_COLORS.get(plant_type, "#78909c"))


def _colour_icon(colour_key: str) -> QIcon:
    """The swatch beside a flower-colour choice (V2.48).

    A colour filter whose menu is a list of words is a colour filter you have
    to read instead of look at, which defeats the point of filtering by colour.
    Outlined, because white and cream are otherwise invisible.
    """
    from src.flower_colour import COLOUR_SWATCHES          # noqa: PLC0415
    return _swatch_icon(COLOUR_SWATCHES.get(colour_key, "#78909c"), outline=True)


# ── Plant list item roles ─────────────────────────────────────────────────────

_PLANT_ID_ROLE  = Qt.ItemDataRole.UserRole
_PLANT_OBJ_ROLE = Qt.ItemDataRole.UserRole + 1
_PLANT_PLACED_COUNT_ROLE = Qt.ItemDataRole.UserRole + 2

# MIME type carrying a dragged plant's id (drag from the results list → drop on
# the Plant Community mix, V1.87).
_PLANT_MIME = "application/x-sap-plant-id"


# ── What a row says ───────────────────────────────────────────────────────────

def type_words(plant: dict) -> str:
    """"Shrub", the word the photograph's frame stands for."""
    ptype = plant.get("plant_type") or ""
    return KIND_WORD.get(ptype, ptype.replace("_", " ").title())


def zone_words(plant: dict) -> str:
    """"Hardy in zones 2 to 7", for a screen reader."""
    zmin = plant.get("hardiness_zone_min")
    zmax = plant.get("hardiness_zone_max")
    if zmin and zmax and str(zmin) != str(zmax):
        return f"Hardy in zones {zmin} to {zmax}"
    if zmin:
        return f"Hardy from zone {zmin}"
    return ""


def native_words(plant: dict, province: str = "AB") -> str:
    """Native or not *where the pin is* (F200, V3.05); Alberta without one."""
    from src.plant_filters import PROVINCE_NAMES, native_in
    name = PROVINCE_NAMES.get(province or "AB", "Alberta")
    return (f"Native to {name}" if native_in(plant, province or "AB")
            else f"Not native to {name}")


def placed_words(placed: int) -> str:
    return f"{placed} in this design" if placed else ""


def row_description(plant: dict, placed: int = 0, province: str = "AB",
                    place: Optional[str] = None) -> str:
    """What a screen reader is given for a row: "Saskatoon Berry, Amelanchier
    alnifolia. Shrub. Native to Alberta. Hardy in zones 2 to 7. 2 in this
    design." Until V3.00 it was given the common name alone. With ``place``
    the first reason follows the names: "Caterpillar food for 15 kinds of
    moth and butterfly" (the band's name went with the chips, V3.58)."""
    head = plant.get("common_name") or ""
    if plant.get("scientific_name"):
        head += f", {plant['scientific_name']}"
    band = []
    if place is not None:
        name, reasons = band_of(plant, place)
        band = [_BAND_TEXT.get(name, "") if name in _BAND_CHIP else "",
                reasons[0] if reasons else ""]
    parts = [head, *band, type_words(plant), native_words(plant, province),
             zone_words(plant),
             placed_words(placed)]
    return ". ".join(p for p in parts if p) + "."


#: A plant's band and reasons by (id, region): the ranking reads only the
#: catalogue and the records, neither of which changes while the app runs.
_BANDS: dict = {}


def band_of(plant: dict, place: str) -> tuple:
    """``(band, reasons)`` from ``plant_priority`` (PR-3, V3.26)."""
    key = (plant.get("id"), place)
    if key not in _BANDS:
        from src import plant_priority                        # noqa: PLC0415
        # The reasons count as the plant page does (F190, V3.79).
        a = plant_priority.assess(plant, plant_priority.records_near(place),
                                  place=place)
        _BANDS[key] = (a.band, list(a.reasons))
    return _BANDS[key]


# ── Model ─────────────────────────────────────────────────────────────────────

class PlantListModel(QAbstractListModel):
    """The rows a picker shows, and how many of each are in the design."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._plants: list[dict] = []
        self._placed_counts: dict[int, int] = {}

    # Standard model API -------------------------------------------------

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._plants)

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self._plants):
            return None
        plant = self._plants[index.row()]
        if role == _PLANT_OBJ_ROLE:
            return plant
        if role == _PLANT_ID_ROLE:
            return plant.get("id")
        if role == _PLANT_PLACED_COUNT_ROLE:
            return self._placed_counts.get(plant.get("id"), 0)
        if role == Qt.ItemDataRole.DisplayRole:
            return plant.get("common_name", "")
        if role == Qt.ItemDataRole.AccessibleTextRole:
            return row_description(
                plant, self._placed_counts.get(plant.get("id"), 0),
                getattr(self, "province", "AB"),
                getattr(self, "place", None))
        if role == Qt.ItemDataRole.ToolTipRole:
            return f"{plant.get('common_name','')} ({plant.get('scientific_name','—')})"
        return None

    # Drag support (drag a plant onto the mix, V1.87) --------------------

    def flags(self, index: QModelIndex):
        base = super().flags(index)
        if index.isValid():
            return base | Qt.ItemFlag.ItemIsDragEnabled
        return base

    def mimeTypes(self) -> list[str]:
        return [_PLANT_MIME]

    def supportedDragActions(self):
        return Qt.DropAction.CopyAction

    def mimeData(self, indexes):
        md = QMimeData()
        for idx in indexes:
            if idx.isValid():
                pid = self._plants[idx.row()].get("id")
                if pid is not None:
                    md.setData(_PLANT_MIME, QByteArray(str(int(pid)).encode()))
                    break
        return md

    # Public API ---------------------------------------------------------

    def set_plants(self, plants: list[dict]):
        """Swap the result set."""
        self.beginResetModel()
        self._plants = list(plants)
        self.endResetModel()

    def plants(self) -> list[dict]:
        return list(self._plants)

    def recolour(self, plant_id: int, colour: str):
        """A person has given a plant a colour of its own (*Colour*, in the
        bar): the line round its photograph follows its marker (V5.10)."""
        for row, plant in enumerate(self._plants):
            if plant.get("id") == plant_id:
                plant["marker_color"] = colour
                self.dataChanged.emit(self.index(row), self.index(row))

    def placed_count(self, plant_id) -> int:
        return int(self._placed_counts.get(plant_id, 0))

    def set_placed_counts(self, counts: dict[int, int]):
        self._placed_counts = dict(counts)
        if self._plants:
            top = self.index(0)
            bot = self.index(len(self._plants) - 1)
            self.dataChanged.emit(top, bot, [_PLANT_PLACED_COUNT_ROLE])


class PlantRows(QListView):
    """The list itself. A row is dragged as its photograph."""

    def startDrag(self, _actions) -> None:                     # noqa: N802
        chosen = self.selectionModel().selectedIndexes()
        if chosen:
            carry(self, self.model().mimeData(chosen),
                  [at.data(_PLANT_OBJ_ROLE) for at in chosen])


# ── Delegate ──────────────────────────────────────────────────────────────────
#
# One height for every row, a photograph's and a little. A name too long for its
# line takes two, and the three lines still fit.

ROW_H = 52
_CHIP = QSize(84, 16)       # "Needs a pond", 12 px (V3.58; PR-3's chip was 70)
#: A row's chip per band, as (background, text); a band not here draws none.
#: Every pair clears 4.5:1.
#: Since V3.58 a row is never graded (the owner: "Top pick" and "Good pick"
#: imply the rest are not good, and every plant here is a good native). The
#: list's order still leads with what feeds the most; the one chip left is a
#: warning a person needs before placing, and an off-list plant's.
_BAND_CHIP = {"For a pond": ("#0d47a1", "#e3f2fd"),
              "Not native here": ("#5d4037", "#efebe9")}
_BAND_TEXT = {"For a pond": "Needs a pond", "Not native here": "Not native"}


class PlantRowDelegate(QStyledItemDelegate):
    """Paints one row: the photograph in its kind's colour; the common name,
    bold, and how many are in the design; the kind and the Latin name; a chip
    only for a plant that needs a pond or is not native here (V3.58: no
    grades).

    The zone and "AB" chips the community builder still drew went in V5.10.
    They had gone from the Plants tab in V3.57, being the same down a whole
    list of natives; a row's accessible text has both.
    """

    #: The region a row's chip and reasons speak for (``PlantPicker.place``).
    place: str = ""

    PAD, GAP = 6, 10

    def __init__(self, parent=None):
        super().__init__(parent)
        self._name_font = QFont()
        self._name_font.setPixelSize(ps.TEXT)
        self._name_font.setBold(True)
        self._small_font = QFont()       # 12 px, the app's floor (V3.03)
        self._small_font.setPixelSize(ps.SMALL)
        self._latin_font = QFont(self._small_font)
        self._latin_font.setItalic(True)
        photos().landed.connect(self._landed)

    @pyqtSlot(str)
    def _landed(self, _url: str) -> None:
        if self.parent() is not None:
            self.parent().viewport().update()

    # Geometry -----------------------------------------------------------

    def _layout(self, plant: dict, rect: QRect, placed: int) -> dict:
        """Where each part of the row goes. Painting and the tooltips both read
        this, so they cannot disagree about where a part is."""
        name_m = QFontMetrics(self._name_font)
        small_m = QFontMetrics(self._small_font)
        photo = QRect(rect.left() + self.PAD,
                      rect.top() + (ROW_H - PHOTO.height()) // 2,
                      PHOTO.width(), PHOTO.height())
        x = photo.right() + 1 + self.GAP
        room = max(40, rect.right() - self.PAD - x)
        count_w = (small_m.horizontalAdvance(f"×{placed}") + 6) if placed else 0
        lines = folded(plant.get("common_name") or "", name_m,
                       room - count_w - (self.GAP if placed else 0))
        top, tall, under = ((1, 16, 33) if len(lines) > 1 else (7, 18, 27))
        chip = None
        if band_of(plant, self.place)[0] in _BAND_CHIP:
            chip = QRect(x + room - _CHIP.width(), rect.top() + under,
                         _CHIP.width(), _CHIP.height())
        kind = type_words(plant)
        kind_w = small_m.horizontalAdvance(kind)
        if chip and x + kind_w + 6 > chip.left():
            kind = ""        # a narrow list: the chip is what a person needs
        latin = x + kind_w + 8
        return {
            "photo": photo, "lines": lines,
            "name": [QRect(x, rect.top() + top + i * tall, room - count_w,
                           tall) for i in range(len(lines))],
            "count": QRect(x + room - count_w, rect.top() + top, count_w,
                           tall) if placed else None,
            "kind": QRect(x, rect.top() + under, kind_w + 2, 16),
            "kind_text": kind,
            "latin": QRect(latin, rect.top() + under, max(
                0, (chip.left() - 6 if chip else x + room) - latin), 16),
            "chip": chip,
        }

    def sizeHint(self, option: QStyleOptionViewItem, index: QModelIndex) -> QSize:
        return QSize(0, ROW_H)

    # Painting -----------------------------------------------------------

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex):
        plant = index.data(_PLANT_OBJ_ROLE) or {}
        placed = index.data(_PLANT_PLACED_COUNT_ROLE) or 0
        rect = option.rect
        lay = self._layout(plant, rect, placed)
        chosen = bool(option.state & QStyle.StateFlag.State_Selected)
        over = bool(option.state & QStyle.StateFlag.State_MouseOver)
        left = int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.fillRect(rect, QColor(CHOSEN if chosen else
                                      HOVER if over else GROUND))
        painter.setPen(QPen(QColor(RULE), 1))
        painter.drawLine(rect.left(), rect.bottom(), rect.right(), rect.bottom())
        framed(painter, QRectF(lay["photo"]), plant)

        painter.setFont(self._name_font)
        painter.setPen(QColor(ps.INK))
        for box, words in zip(lay["name"], lay["lines"]):
            painter.drawText(box, left, words)

        painter.setFont(self._small_font)
        if lay["count"] is not None:
            painter.setPen(QColor(ps.HEAD))
            painter.drawText(lay["count"], int(
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight),
                f"×{placed}")
        painter.setPen(QColor(ps.BODY))
        painter.drawText(lay["kind"], left, lay["kind_text"])
        if lay["latin"].width() > 12:
            painter.setFont(self._latin_font)
            # Quieter than the kind, but not on the chosen row's lighter ground,
            # where the quiet colour is 4:1.
            painter.setPen(QColor(ps.BODY if chosen else ps.MUTED))
            painter.drawText(lay["latin"], left, QFontMetrics(
                self._latin_font).elidedText(
                plant.get("scientific_name") or "",
                Qt.TextElideMode.ElideRight, lay["latin"].width()))
        if lay["chip"] is not None:
            self._paint_chip(painter, plant, lay["chip"])
        painter.restore()

    def _paint_chip(self, painter: QPainter, plant: dict, rect: QRect):
        band = band_of(plant, self.place)[0]
        bg, fg = _BAND_CHIP[band]
        painter.setBrush(QColor(bg))
        painter.setPen(QPen(QColor("#0d160d"), 0.5))
        painter.drawRoundedRect(rect, 3, 3)
        painter.setPen(QColor(fg))
        painter.setFont(self._small_font)
        painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter),
                         _BAND_TEXT.get(band, band))

    # Tooltips -----------------------------------------------------------

    def tooltip_at(self, plant: dict, rect: QRect, placed: int, pos) -> str:
        """The tooltip for whatever part of the row is under ``pos``."""
        lay = self._layout(plant, rect, placed)
        if lay["photo"].contains(pos):
            return "\n".join(w for w in (type_words(plant), photo_words(plant))
                             if w)
        if lay["chip"] is not None and lay["chip"].contains(pos):
            band, reasons = band_of(plant, self.place)
            return ". ".join([_BAND_TEXT[band], *reasons]) + "."
        text = (f"{plant.get('common_name', '')} "
                f"({plant.get('scientific_name') or '—'})")
        if placed:
            text += f". {placed_words(placed)}"
        return text

    def helpEvent(self, event, view, option, index):
        if event is None or event.type() != QEvent.Type.ToolTip:
            return super().helpEvent(event, view, option, index)
        plant = index.data(_PLANT_OBJ_ROLE) or {}
        placed = index.data(_PLANT_PLACED_COUNT_ROLE) or 0
        QToolTip.showText(event.globalPos(),
                          self.tooltip_at(plant, option.rect, placed, event.pos()),
                          view)
        return True
