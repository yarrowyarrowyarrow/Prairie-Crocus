"""
photo_tiles.py — photographs with their names, in a grid that takes the width
it is given (F408, V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P13 — see docs/DESIGN_PHILOSOPHY.md.

The Design tab named its plants and animals in lists. A person who does not
know *Heuchera richardsonii* knows it when they see it, so a page now shows a
photograph wherever it used to list a name.

* **Whole names, whole photographs' shapes.** A photograph is cropped to its
  tile, never stretched; the name is under it on two lines, never cut by a
  scroll bar (Habitat's strips did both). A grid wraps down the page: nothing
  scrolls sideways.
* **Each photograph's credit travels with it**, in the tile's tip, and
  :func:`credits` gives a page its whole list for a fold at its foot (a credit
  is the licence's condition).
* **Nothing waits.** A photograph already here is drawn at once; one that is
  not is fetched in the background (``image_cache.Fetches``) and drawn when it
  lands, and until then, or with no internet, the tile holds the plant's own
  flower or the animal's sign (``glyphs``).
* **A tile is a button**: the keyboard reaches it, a screen reader reads its
  name and its note, and pressing it says ``pressed(key)``. A note that names
  something of its own (*nectar from Wild Bergamot* under a bee) is a second
  button beneath, and says its own key.
"""

from __future__ import annotations

import math
import re
import time
from typing import Iterable, NamedTuple, Optional

from PyQt6.QtCore import (
    QObject, QPointF, QRectF, QSize, Qt, pyqtSignal, pyqtSlot,
)
from PyQt6.QtGui import (
    QColor, QFontMetricsF, QImageReader, QPainter, QPainterPath, QPen,
    QPixmap, QTextLayout, QTextOption,
)
from PyQt6.QtWidgets import (
    QAbstractButton, QApplication, QFrame, QScrollArea, QSizePolicy, QWidget,
)

from src import glyphs, image_cache
from src import picture_style as ps
from src.design_cards import Fold, text
from src.photo_picks import OPEN_DATA_HOST
from src.pictures import face, show_with_page
from src.qt_safety import emit_if_alive, is_alive, put_away


class Tile(NamedTuple):
    """One photograph: what a press says, its name, a line on it, where the
    photograph is and whose it is, and what stands there until it comes."""
    key: str
    name: str
    note: str = ""
    url: str = ""
    attribution: str = ""
    licence: str = ""
    form: str = ""              # a plant's flower_form …
    colour: str = ""            # … and its flower_color
    taxon: str = ""             # or an animal's group
    badge: str = ""             # a few characters on the photograph
    faint: bool = False         # not here yet: a dashed edge
    note_key: str = ""          # what a press on the note says, if it opens


def plant_tile(row: dict, note: str = "", badge: str = "") -> Tile:
    """A tile for a plant's catalogue row; a press says ``plant:<id>``."""
    return Tile(f"plant:{row.get('id')}", row.get("common_name") or "", note,
                row.get("image_url") or "", row.get("image_attribution") or "",
                row.get("image_license") or "", row.get("flower_form") or "",
                row.get("flower_color") or "", badge=badge)


def animal_tile(row: dict, name: str = "", note: str = "",
                faint: bool = False, note_key: str = "") -> Tile:
    """A tile for an animal's catalogue row; a press says ``animal:<id>``."""
    return Tile(f"animal:{row.get('id')}", name or row.get("common_name") or "",
                note, row.get("image_url") or "",
                row.get("image_attribution") or "",
                row.get("image_license") or "", taxon=row.get("taxon") or "",
                faint=faint, note_key=note_key)


def _rows(table: str, columns: str, ids: Iterable[int]) -> dict:
    ids = sorted({int(i) for i in ids if i})
    if not ids:
        return {}
    try:
        from src.db.plants import get_connection
        conn = get_connection()
        try:
            return {r["id"]: dict(r) for r in conn.execute(
                f"SELECT id, common_name, scientific_name, {columns}, "
                f"image_url, image_attribution, image_license FROM {table} "
                f"WHERE id IN ({','.join('?' * len(ids))})", ids)}
        finally:
            conn.close()
    except Exception:                                      # noqa: BLE001
        return {}


def animal_rows(ids: Iterable[int]) -> dict:
    """``{fauna_id: {id, common_name, taxon, image_*}}``, ``{}`` when the
    catalogue cannot be read."""
    return _rows("fauna", "taxon", ids)


def plant_rows(ids: Iterable[int]) -> dict:
    """The same for plants, with what draws one: the colour a person gave it,
    ``flower_form``, ``flower_color``, and the two more ``flower_colour``
    reads a colour from (without its type a pale grass was a white flower)."""
    return _rows("plants", "plant_type, marker_color, flower_form, "
                 "flower_color, flower_colours", ids)


def light(url: str) -> str:
    """The same photograph 240 px long rather than 500, for a list to ask for:
    iNaturalist's open store keeps each at several sizes, and a list's first
    screen is some thirty (34 KB each where the page's own are 116; V5.10
    measured all 233). An address that is not the store's stays as it is."""
    return url.replace("/medium.", "/small.") if OPEN_DATA_HOST in url else url


def short_credit(attribution: str, licence: str) -> str:
    """'© Drepanostoma, CC BY' from iNaturalist's "(c) Drepanostoma, some
    rights reserved (CC BY), uploaded by Drepanostoma": the photographer and
    the licence, which is what a credit must carry, in five words rather than
    fifteen. ``""`` when the attribution is not in that shape."""
    m = re.match(r"\s*\(c\)\s*([^,]+)", attribution or "")
    lic = (licence or "").strip().upper().replace("CC-", "CC ")
    if not m:
        return ""
    if lic == "CC0":
        return f"{m.group(1).strip()}, CC0"
    return f"© {m.group(1).strip()}, {lic}" if lic else f"© {m.group(1).strip()}"


def credit(tile: Tile) -> str:
    """'© Name, CC BY', or the attribution as recorded."""
    if not tile.url:
        return ""
    given = re.match(r"\s*no rights reserved, uploaded by (.+)",
                     tile.attribution)
    if given:
        return f"{given.group(1).strip()}, CC0"
    if tile.attribution.strip().lower() == "no rights reserved":
        return "no rights reserved, CC0"
    return (short_credit(tile.attribution, tile.licence)
            or image_cache.credit_line(tile.attribution, tile.licence))


def credits(tiles: Iterable[Tile]) -> str:
    """Every photograph's credit, once each: 'Wild Strawberry: © Name, CC BY
    · Monarch: © …'"""
    seen, said = set(), []
    for t in tiles:
        if t.url and t.url not in seen and credit(t):
            seen.add(t.url)
            said.append(f"{t.name}: {credit(t)}")
    return "  ·  ".join(said)


class PhotoCredits(Fold):
    """A page's or a list's last line: whose every photograph on it is, which
    is the licence's condition. ``tiles()`` is asked when it is opened, and by
    :meth:`fill` when the page changes; one with no photograph has no such
    line. ``high`` gives the names a box of that many pixels to scroll in: a
    list of two hundred then takes no more room than one of ten."""

    def __init__(self, tiles, parent=None, *, high: int = 0):
        self.words = text("", "note")
        self.words.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        body = self.words
        if high:
            body = QScrollArea()
            body.setWidgetResizable(True)
            body.setFrameShape(QFrame.Shape.NoFrame)
            body.setMaximumHeight(high)
            body.setAccessibleName("Photo credits")
            body.setWidget(self.words)
        super().__init__("Photo credits", body, parent)
        self._tiles = tiles
        self.toggled.connect(lambda _on: self.fill())
        self.fill()

    def fill(self) -> None:
        tiles = list(self._tiles())
        show_with_page(self, any(credit(t) for t in tiles))
        self.words.setText(credits(tiles) if self.is_open() else "")


# ── Fetching ────────────────────────────────────────────────────────────────

class Photos(QObject):
    """The photographs, scaled and kept, and those asked for that are not
    here. One for the app (:func:`photos`)."""

    landed = pyqtSignal(str)
    #: Scaled photographs kept in memory: a screen of tiles is some 40.
    KEEP = 320
    #: Seconds before one that was asked for is asked for again: a connection
    #: that was down may be back, and a page painted twice asks once.
    AGAIN = 60.0

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scaled: dict = {}
        self._asked: dict = {}            # url → not again before this time
        app = QApplication.instance()
        if app is not None:
            app.aboutToQuit.connect(image_cache.fetches.forget)

    def pixmap(self, urls: tuple, size: QSize,
               ratio: float) -> Optional[QPixmap]:
        """The photograph cropped to ``size``, from the first of its addresses
        that is on this computer. What is in memory is looked for at them all
        before the disk is: a list with the lighter copy asked the disk for the
        other at every painting (V5.10)."""
        if size.isEmpty():
            return None
        keys = [(url, size.width(), size.height(), round(ratio, 2))
                for url in urls if url]
        for key in keys:
            if key in self._scaled:
                return self._scaled[key]
        want = QSize(max(1, round(size.width() * ratio)),
                     max(1, round(size.height() * ratio)))
        for key in keys:
            cut = on_disk((key[0],), want)
            if cut is None:
                continue
            cut.setDevicePixelRatio(ratio)
            if len(self._scaled) >= self.KEEP:
                for old in list(self._scaled)[:self.KEEP // 4]:
                    self._scaled.pop(old, None)
            self._scaled[key] = cut
            return cut
        return None

    def want(self, url: str, attribution: str = "", licence: str = "") -> None:
        """Fetch a photograph that is not here; :attr:`landed` says when it
        is. One that did not come is asked for again at the next painting
        after :attr:`AGAIN`."""
        if not url or time.monotonic() < self._asked.get(url, 0.0):
            return
        self._asked[url] = math.inf       # on its way

        def came(path: Optional[str]) -> None:
            self._asked[url] = time.monotonic() + self.AGAIN
            if path:
                emit_if_alive(self, "landed", url)

        image_cache.fetches.ask(url, attribution, licence, came)


def on_disk(urls: Iterable[str], want: QSize) -> Optional[QPixmap]:
    """The photograph cropped to ``want`` pixels, from the first of its addresses
    that is on this computer; ``None`` with none of them. Never the network."""
    for url in urls:
        path = image_cache.get_cached_image(url)
        cut = _cropped(path, want) if path else QPixmap()
        if not cut.isNull():
            return cut
    return None


def _cropped(path: str, want: QSize) -> QPixmap:
    """The photograph at ``path`` filling ``want`` pixels, or a null one. It
    is read at the size it is drawn, which a JPEG does in half the time of
    reading it whole: a list scrolls past dozens (V5.10)."""
    reader = QImageReader(path)
    full = reader.size()
    if full.isValid():
        by = max(want.width() / full.width(), want.height() / full.height())
        if by < 1:
            reader.setScaledSize(QSize(
                max(want.width(), round(full.width() * by)),
                max(want.height(), round(full.height() * by))))
    big = QPixmap.fromImage(reader.read())
    if big.isNull():
        return big
    if big.width() < want.width() or big.height() < want.height():
        big = big.scaled(want, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                         Qt.TransformationMode.SmoothTransformation)
    # A flower or an animal is a little above the middle more often than below
    # it: a tall photograph is cropped a third from its top.
    return big.copy((big.width() - want.width()) // 2,
                    (big.height() - want.height()) // 3,
                    want.width(), want.height())


_photos: Optional[Photos] = None


def photos() -> Photos:
    """The app's one :class:`Photos`."""
    global _photos
    if not is_alive(_photos):
        _photos = Photos(QApplication.instance())
    return _photos


def draw_photo(p: QPainter, rect: QRectF, tile: Tile, radius: float = 8.0,
               kept: Optional[QSize] = None) -> bool:
    """``tile``'s photograph in ``rect`` with round corners, or its flower or
    sign where it has none here yet. True when the photograph was drawn.
    ``kept`` is a list's: a wider size to keep it at, of which ``rect`` shows
    the middle, so a plant in rows of several widths is read once for all of
    them; and one not here yet is asked for at its :func:`light` size."""
    store = photos()
    size = kept or QSize(round(rect.width()), round(rect.height()))
    urls = (tile.url, light(tile.url)) if kept else (tile.url,)
    pix = store.pixmap(urls, size, p.device().devicePixelRatioF())
    shape = QPainterPath()
    shape.addRoundedRect(rect, radius, radius)
    p.save()
    p.setClipPath(shape)
    if pix is not None:
        # On whole pixels: a picture half a pixel along is a soft one.
        left = math.floor(rect.center().x() - size.width() / 2)
        p.drawPixmap(QPointF(left, rect.top()) if kept else rect.topLeft(),
                     pix)
        p.restore()
        return True
    store.want(urls[-1], tile.attribution, tile.licence)
    p.fillPath(shape, QColor(ps.WELL))
    side = min(rect.width(), rect.height()) * 0.66
    at = QRectF(rect.center().x() - side / 2, rect.center().y() - side / 2,
                side, side)
    if tile.taxon:
        glyphs.animal(p, at, tile.taxon, ps.HEAD, ps.WELL)
    else:
        glyphs.flower(p, at, tile.form, tile.colour)
    p.restore()
    return False


# ── A tile and a grid of them ───────────────────────────────────────────────

def _wrapped(words: str, font, width: float, most: int) -> list:
    """``words`` on up to ``most`` lines of ``width``, the last with an
    ellipsis when there is more."""
    if not words:
        return []
    layout = QTextLayout(words, font)
    option = QTextOption()
    option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
    layout.setTextOption(option)
    lines = []
    layout.beginLayout()
    while True:
        at = layout.createLine()
        if not at.isValid():
            break
        at.setLineWidth(width)
        lines.append((at.textStart(), at.textLength()))
    layout.endLayout()
    out = [words[a:a + n].strip() for a, n in lines[:most]]
    if len(lines) > most:
        out[-1] = QFontMetricsF(font).elidedText(
            words[lines[most - 1][0]:], Qt.TextElideMode.ElideRight, width)
    return out


class PhotoTile(QAbstractButton):
    """One photograph with its name under it (see the module notes)."""

    SHAPE = 0.76                          # the photograph's height by width

    def __init__(self, tile: Tile, parent=None, *, lines: int = 2):
        super().__init__(parent)
        self.tile = tile
        self._lines = lines               # of its name, at most
        self._name: list = []
        self._note: list = []
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setAccessibleName(
            ", ".join(w for w in (tile.name, tile.note) if w))
        tip = "\n".join(w for w in (tile.name, tile.note, self._credit())
                        if w)
        self.setToolTip(tip)

    def _credit(self) -> str:
        said = credit(self.tile)
        return f"Photograph {said}" if said else ""

    def _words(self, width: int) -> tuple:
        note = "" if self.tile.note_key else self.tile.note
        strong = face(self, ps.SMALL, True)
        name = _wrapped(self.tile.name, strong, width - 2, self._lines)
        if name and name[-1].endswith("…") and " (" in self.tile.name:
            # Its other name in brackets is in the tip, not cut in half here.
            name = _wrapped(self.tile.name.split(" (")[0], strong, width - 2,
                            self._lines)
        return name, _wrapped(note, face(self, ps.SMALL), width - 2, 2)

    def height_at(self, width: int) -> int:
        """How tall it is at ``width``. Asked by the layout for widths it
        never takes, so nothing is kept (names wrapped for one width were
        drawn at another, and cut)."""
        return (round(width * self.SHAPE) + 7
                + 16 * sum(len(lines) for lines in self._words(width)))

    def resizeEvent(self, event):                        # noqa: N802 (Qt)
        super().resizeEvent(event)
        self._name, self._note = self._words(event.size().width())

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        t = self.tile
        box = QRectF(0, 0, self.width(), round(self.width() * self.SHAPE))
        if t.faint:
            p.setOpacity(0.62)
        draw_photo(p, box, t)
        p.setOpacity(1.0)
        over = self.underMouse()
        edge = QPen(QColor(ps.HEAD if over else ps.MUTED if t.faint
                           else ps.EDGE), 1.5 if over or t.faint else 1)
        if t.faint:
            edge.setStyle(Qt.PenStyle.CustomDashLine)
            edge.setDashPattern([4, 3])
        p.setPen(edge)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(box.adjusted(0.75, 0.75, -0.75, -0.75), 7.5, 7.5)
        if t.badge:
            self._badge(p, box)
        y = box.bottom() + 5
        for lines, font, ink in (
                (self._name, face(self, ps.SMALL, True), ps.INK),
                (self._note, face(self, ps.SMALL), ps.MUTED)):
            p.setFont(font)
            p.setPen(QColor(ink))
            for words in lines:
                p.drawText(QRectF(1, y, self.width() - 1, 16),
                           Qt.AlignmentFlag.AlignLeft
                           | Qt.AlignmentFlag.AlignVCenter, words)
                y += 16

    def _badge(self, p, box: QRectF) -> None:
        font = face(self, ps.SMALL, True)
        w = QFontMetricsF(font).horizontalAdvance(self.tile.badge) + 12
        at = QRectF(box.right() - w - 5, box.bottom() - 24, w, 19)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(20, 30, 20, 215))
        p.drawRoundedRect(at, 9.5, 9.5)
        p.setFont(font)
        p.setPen(QColor(ps.INK))
        p.drawText(at, Qt.AlignmentFlag.AlignCenter, self.tile.badge)


class _NoteLink(QAbstractButton):
    """A tile's note that opens something of its own: the plant an animal is
    eating, under the animal."""

    def __init__(self, tile: Tile, parent=None):
        super().__init__(parent)
        self.tile = tile
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName(f"{tile.note}: open its page")
        self.setToolTip(tile.note)

    def _lines(self, width: int) -> list:
        return _wrapped(self.tile.note, face(self, ps.SMALL), width - 2, 2)

    def height_at(self, width: int) -> int:
        return max(24, 16 * len(self._lines(width)) + 4)

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = QPainter(self)
        font = face(self, ps.SMALL)
        font.setUnderline(True)
        p.setFont(font)
        p.setPen(QColor(ps.INK if self.underMouse() or self.hasFocus()
                        else ps.HEAD))
        for i, words in enumerate(self._lines(self.width())):
            p.drawText(QRectF(1, 16 * i, self.width() - 1, 16),
                       Qt.AlignmentFlag.AlignLeft
                       | Qt.AlignmentFlag.AlignVCenter, words)


class _MoreTile(PhotoTile):
    """The grid's last tile: how many more there are, or *fewer*."""

    def __init__(self, parent=None):
        super().__init__(Tile("more", ""), parent)
        self._says = ""

    def say(self, left: int) -> None:
        """``left`` more to show, or 0 to show fewer again."""
        self._says = f"+{left}" if left else "Fewer"
        name = f"Show {left} more" if left else "Show fewer"
        self.setAccessibleName(name)
        self.setToolTip(name)
        self.update()

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        box = QRectF(0, 0, self.width(), round(self.width() * self.SHAPE))
        over = self.underMouse()
        p.setPen(QPen(QColor(ps.HEAD if over else ps.EDGE), 1))
        p.setBrush(QColor(ps.CHOSEN if over else ps.WELL))
        p.drawRoundedRect(box.adjusted(0.5, 0.5, -0.5, -0.5), 8, 8)
        p.setFont(face(self, 15, True))
        p.setPen(QColor(ps.INK))
        p.drawText(box, Qt.AlignmentFlag.AlignCenter, self._says)


class TileGrid(QWidget):
    """Tiles in even columns, as many as the width holds."""

    pressed = pyqtSignal(str)
    GAP, DOWN = 10, 12
    MORE = True                           # say how many are left out

    def __init__(self, parent=None, *, least: int = 92, most: int = 6,
                 widest: int = 150, lines: int = 2):
        super().__init__(parent)
        self._least, self._most, self._lines = least, most, lines
        self._widest = widest
        self._all: list = []
        self._rows_most = self._keep = 0
        self._whole = False
        self._buttons: list = []          # a PhotoTile for each tile made
        self._links: dict = {}            # its note's button, by the tile
        self._more: Optional[_MoreTile] = None
        # Not Fixed: Qt caps a Fixed height at the hint given for an earlier
        # width, and a panel made narrower cut the notes off the last row.
        policy = QSizePolicy(QSizePolicy.Policy.Expanding,
                             QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.setMinimumWidth(2 * least + self.GAP)
        photos().landed.connect(self._landed)

    # ── What it holds ────────────────────────────────────────────────────

    def show_tiles(self, tiles: list, *, rows: int = 0,
                   keep: int = 0) -> None:
        """``rows`` shows that many rows at whatever width the panel has, the
        last tile saying how many more there are and opening them; 0 shows
        them all. The last ``keep`` tiles are shown whatever is left out. The
        same tiles again keep what a person opened."""
        tiles = list(tiles)
        if (tiles == self._all and (rows, keep) == (self._rows_most,
                                                    self._keep)
                and self._buttons):
            return
        self._whole = self._whole and ([t.key for t in tiles]
                                       == [t.key for t in self._all])
        self._all, self._rows_most, self._keep = tiles, rows, keep
        self._build()

    def tiles(self) -> list:
        """Every tile, shown or not."""
        return list(self._all)

    def shown(self) -> list:
        """The names on the page now."""
        return [self._all[i].name for i in self._up(self.columns())]

    def buttons(self) -> list:
        """What can be pressed now, the *+N* last."""
        out = [self._buttons[i] for i in self._up(self.columns())]
        return out + ([self._more] if self._more is not None
                      and not self._more.isHidden() else [])

    def _up(self, n: int) -> list:
        """Which tiles stand with ``n`` columns, before a *+N*."""
        room, every = self._rows_most * n, len(self._all)
        if 0 < room < 3:
            room += n                     # one photograph and a *+17* is thin
        if self._whole or not room or every <= room:
            return list(range(every))
        keep = min(self._keep, room - 2)
        return (list(range(room - 1 - keep))
                + list(range(every - keep, every)))

    def _build(self) -> None:
        for b in (*self._buttons, *self._links.values(), self._more):
            if b is not None:
                put_away(b)
        self._buttons, self._links, self._more = [], {}, None
        for t in self._all:
            b = PhotoTile(t, self, lines=self._lines)
            b.clicked.connect(lambda _on=False, key=t.key:
                              self.pressed.emit(key))
            self._buttons.append(b)
            if t.note_key:
                note = _NoteLink(t, self)
                note.clicked.connect(lambda _on=False, key=t.note_key:
                                     self.pressed.emit(key))
                self._links[b] = note
        if self.MORE and (self._whole
                          or len(self._up(2)) < len(self._all)):
            self._more = _MoreTile(self)
            self._more.clicked.connect(self._turn)
        # A widget just made has not the app's typeface yet, and a height
        # worked out in another one is kept by the layout.
        for b in (*self._buttons, *self._links.values()):
            b.ensurePolished()
        self._place()
        self.updateGeometry()

    def _turn(self) -> None:
        had = self._more is not None and self._more.hasFocus()
        self._whole = not self._whole
        self._build()
        if had and self._more is not None:
            self._more.setFocus()

    # ── Where they go ────────────────────────────────────────────────────

    def columns(self, width: int = 0) -> int:
        fit = ((width or self.width()) + self.GAP) // (self._least + self.GAP)
        return max(2, min(self._most, fit))

    def _rows(self, width: int) -> tuple:
        """``(a tile's width, [([buttons], a tile's height, a note's), …])``
        at ``width``."""
        n = self.columns(width)
        wide = min(self._widest, int((width - self.GAP * (n - 1)) / n))
        line = [self._buttons[i] for i in self._up(n)]
        if self._more is not None and (self._whole
                                       or len(line) < len(self._all)):
            line.append(self._more)
        out = []
        for i in range(0, len(line), n):
            row = line[i:i + n]
            notes = [self._links[b].height_at(wide) for b in row
                     if b in self._links]
            out.append((row, max(b.height_at(wide) for b in row),
                        max(notes, default=0)))
        return wide, out

    def heightForWidth(self, width: int) -> int:         # noqa: N802 (Qt)
        if not self._buttons:
            return 0
        rows = self._rows(width)[1]
        return sum(h + n for _r, h, n in rows) + self.DOWN * (len(rows) - 1)

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        wide = max(self.width(), self.minimumWidth())
        return QSize(wide, self.heightForWidth(wide))

    def _place(self) -> None:
        if not self._buttons:
            return
        wide, rows = self._rows(self.width())
        up = set()
        y = 0
        for row, tall, note in rows:
            for j, b in enumerate(row):
                x = j * (wide + self.GAP)
                b.setGeometry(x, y, wide, tall)
                up.add(b)
                link = self._links.get(b)
                if link is not None:
                    link.setGeometry(x, y + tall, wide, note)
            y += tall + note + self.DOWN
        if self._more is not None:
            self._more.say(0 if self._whole else
                           len(self._all) - len(self._up(self.columns())))
            self._more.setVisible(self._more in up)
        for b in self._buttons:
            b.setVisible(b in up)
            if b in self._links:
                self._links[b].setVisible(b in up)

    def resizeEvent(self, event):                        # noqa: N802 (Qt)
        super().resizeEvent(event)
        self._place()

    @pyqtSlot(str)
    def _landed(self, url: str) -> None:
        for b in self._buttons:
            if b.tile.url == url:
                b.update()
