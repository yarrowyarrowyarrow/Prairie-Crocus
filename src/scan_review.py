"""
scan_review.py — *What the scan found*, the review a scan opens (F207, V3.10;
which row is which since V3.96, F307).

Every find, ticked; *Keep the ticked* takes the rest out as one undo step, and
*Keep all* keeps them. Not modal, so the map can be panned and the satellite
switched on while reviewing.

The owner, of the first one: "it is impossible to know which object is being
referred to so being able to select which to keep is not yet useful." So each
row is numbered and its find carries the number on the map; the chosen row's
find is ringed, the one under the pointer lightly; an unticked find leaves the
map until the review closes; a click on a number, or in a crown or an outline,
chooses its row (``scan_review_map``, ``html/map/14-scan-review.js``). A
tree's kind, height and crown across, and a building's height, are said beside
the list (``tree_details.TreeDetailsForm``) and written when it closes.

**Since V5.13 (F457) it starts with your own yard**: what stands inside the
outline under a heading of its own, the house by that name, then the rest with
how far off each is. Nothing is chosen until a person chooses it, and it opens
over the side panel, clear of the map it asks about.

**Since V5.37 (F581) it may offer a driveway**, which no scan can see
(``src/driveway.py``), **and since V5.40 (F586) the walk to the front door**
(``src/front_walk.py``): the rows that start unticked, because they are guesses.
One goes into the design when it is ticked, or with *Keep all*, which means what
it says; closing the review leaves it out.
"""

from __future__ import annotations

from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QLabel,
    QListWidget, QListWidgetItem, QVBoxLayout, QWidget,
)

from src import existing_trees, scan_review_map, sun_shade, window_place

INTRO = ("Untick what is not really there. Click a row, or a number on the "
         "map, to see which is which, and to say what a tree is or how tall "
         "something stands.")

#: The same where a scan added nothing and only guesses are offered.
INTRO_OFFER = ("The scan found nothing new. Tick what is really there: beds "
               "then keep off it, and 3D shows it.")

#: The headings, when the yard has an outline.
MINE = "In your yard"
OTHERS = "Around it: their shade falls here, and 3D shows them"

#: The height a person may give a building, metres.
BUILDING_RANGE = (1.0, 60.0)


class _BuildingForm(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        form = QFormLayout(self)
        form.setContentsMargins(0, 0, 0, 0)
        self.height = QDoubleSpinBox()
        self.height.setRange(*BUILDING_RANGE)
        self.height.setSingleStep(0.5)
        self.height.setDecimals(1)
        self.height.setSuffix(" m")
        self.height.setAccessibleName("Building height")
        form.addRow("Height:", self.height)


class ScanReview(QDialog):
    """The finds, numbered as on the map. ``run_js`` sends the map its calls
    (``MapWidget.run_js``); ``clicks`` is the map's click signal, read while
    the review is open; ``project`` says which of them are the yard's own;
    ``offers`` are the driveways and the front walk it may have
    (``features_scan_flow._offers``)."""

    def __init__(self, found: list, parent=None, *, run_js=None, clicks=None,
                 project=None, offers=()):
        super().__init__(parent)
        self.setWindowTitle("What the scan found")
        self.setModal(False)
        mine, others, self._house = scan_review_map.in_order(found, project)
        # After the buildings, which it leads to, and before the trees.
        built = sum(not sun_shade.is_tree(f.get("properties") or {})
                    for f in mine)
        mine[built:built] = offers
        self._offers = set(range(built, built + len(offers)))
        self._found = mine + others
        self._middle = sun_shade.default_anchor(project, None) if mine else None
        self._n_mine = len(mine)
        self._run_js = run_js or (lambda _js: None)
        self._clicks = clicks
        self._spots = [scan_review_map.spot(f, i + 1, offer=i in self._offers)
                       for i, f in enumerate(self._found)]
        self._answers: dict = {}     # tree index -> (choice, height, crown)
        self._heights: dict = {}     # building index -> height
        self._unticked: set = set(self._offers)
        self._showing = None
        self._from_map = False
        lay = QVBoxLayout(self)
        intro = QLabel(INTRO if found else INTRO_OFFER)
        intro.setWordWrap(True)
        lay.addWidget(intro)
        self.list = QListWidget()
        self.list.setAccessibleName("Buildings and trees the scan found")
        self.list.setMouseTracking(True)
        # A tree that has a name has the longest row: it went on past the edge,
        # with a bar to follow it (V5.13).
        self.list.setWordWrap(True)
        self.list.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        for i in range(len(self._found)):
            if mine and i in (0, self._n_mine):
                self._heading(OTHERS if i else MINE)
            item = QListWidgetItem(self._words(i))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked if i in self._offers
                               else Qt.CheckState.Checked)
            item.setData(Qt.ItemDataRole.UserRole, i)
            self.list.addItem(item)
        # The selection and not the current row: Qt makes the first row current
        # as the list takes the focus, and the map went there.
        self.list.itemSelectionChanged.connect(self._chosen)
        self.list.itemEntered.connect(self._pointed)
        self.list.viewportEntered.connect(self._unpointed)
        self.list.viewport().installEventFilter(self)
        self.list.itemChanged.connect(self._ticked)
        lay.addWidget(self.list, 1)
        from src.tree_details import TreeDetailsForm
        self.details = TreeDetailsForm(self, crown=True)
        self.details.setVisible(False)
        self.details.what.currentIndexChanged.connect(self._answered)
        self.details.height.valueChanged.connect(self._answered)
        self.details.crown.valueChanged.connect(self._answered)
        lay.addWidget(self.details)
        self.building = _BuildingForm(self)
        self.building.setVisible(False)
        self.building.height.valueChanged.connect(self._answered)
        lay.addWidget(self.building)
        buttons = QDialogButtonBox()
        keep = buttons.addButton("Keep the ticked",
                                 QDialogButtonBox.ButtonRole.AcceptRole)
        keep.setDefault(True)
        self._all = False
        every = buttons.addButton("Keep all",
                                  QDialogButtonBox.ButtonRole.RejectRole)
        buttons.clicked.connect(lambda b: setattr(self, "_all", b is every))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)
        window_place.fit(self, 460, 580)
        window_place.over_panel(self)
        self._run_js(scan_review_map.show(self._spots))
        if clicks is not None:
            clicks.connect(self.choose_at)

    def _heading(self, words: str) -> None:
        item = QListWidgetItem(words)
        item.setFlags(Qt.ItemFlag.NoItemFlags)
        font = item.font()
        font.setBold(True)
        item.setFont(font)
        item.setForeground(QBrush(QColor("#a5d6a7")))
        self.list.addItem(item)

    # ── A find as it stands, answers and all ─────────────────────────────────

    def _is_tree(self, i) -> bool:
        return ((self._found[i].get("properties") or {}).get("element_type")
                == "existing_tree")

    def _props(self, i) -> dict:
        props = dict(self._found[i].get("properties") or {})
        if i in self._answers:
            choice, height, crown = self._answers[i]
            existing_trees.apply_choice(props, choice, height_m=height,
                                        crown_m=crown)
        if i in self._heights:
            props["height_m"] = self._heights[i]
        return props

    def _words(self, i) -> str:
        feature, props = self._found[i], self._props(i)
        if feature is self._house:
            props = dict(props, label="Your house")
        bits = [f"{scan_review_map.offered_as(feature).capitalize()}: a guess, "
                "tick it if it is there" if i in self._offers else
                sun_shade.describe_feature({"properties": props})]
        if i < self._n_mine:
            area = None if self._is_tree(i) else scan_review_map.area_m2(feature)
            if area:
                bits.append(f"{area:.0f} m²")
        elif self._middle:
            bits.append(sun_shade.where_from(sun_shade.feature_centre(feature),
                                             self._middle))
        return f"{i + 1}.  {' · '.join(b for b in bits if b)}"

    def _spot(self, i):
        spot = self._spots[i]
        if spot is not None and not spot.get("ring"):
            spot = dict(spot, radius=scan_review_map.radius_of(self._props(i)))
        return spot

    def _row_of(self, i):
        for row in range(self.list.count()):
            if self.list.item(row).data(Qt.ItemDataRole.UserRole) == i:
                return row
        return None

    # ── The list and the map ─────────────────────────────────────────────────

    def _chosen(self):
        rows = self.list.selectedItems()
        i = rows[0].data(Qt.ItemDataRole.UserRole) if rows else None
        self._run_js(scan_review_map.ring(
            None if i is None else self._spot(i), show=not self._from_map))
        self._show_details(i)

    def _pointed(self, item):
        i = item.data(Qt.ItemDataRole.UserRole)
        self._run_js(scan_review_map.ring(
            None if i is None else self._spot(i), "hover"))

    def _unpointed(self):
        self._run_js(scan_review_map.ring(None, "hover"))

    def eventFilter(self, obj, event):
        if (obj is self.list.viewport()
                and event.type() == QEvent.Type.Leave):
            self._unpointed()
        return super().eventFilter(obj, event)

    def _ticked(self, item):
        i = item.data(Qt.ItemDataRole.UserRole)
        hidden = item.checkState() != Qt.CheckState.Checked
        if i is None or hidden == (i in self._unticked):
            return                  # its words changed, not its tick
        (self._unticked.add if hidden else self._unticked.discard)(i)
        if self._spots[i] is not None:
            self._run_js(scan_review_map.hide(self._spots[i], hidden))

    def choose_at(self, lat: float, lng: float) -> None:
        """A click on the map: choose the row of the find it is in."""
        i = scan_review_map.spot_at(self._spots, lat, lng)
        row = None if i is None else self._row_of(i)
        if row is None:
            return
        self._from_map = True
        try:
            self.list.setCurrentRow(row)
            self.list.scrollToItem(self.list.item(row))
        finally:
            self._from_map = False
        self.raise_()

    def leave_map(self) -> None:
        """The review closed: every find back on the map, numbers gone."""
        if self._clicks is not None:
            try:
                self._clicks.disconnect(self.choose_at)
            except (TypeError, RuntimeError):
                pass
            self._clicks = None
        self._run_js(scan_review_map.clear())

    # ── What a find is ───────────────────────────────────────────────────────

    def _show_details(self, i):
        self._showing = None
        tree = i is not None and self._is_tree(i)
        if i in self._offers:
            i = None                    # (what it is made of is its *Details…*)
        self.details.setVisible(tree)
        self.building.setVisible(i is not None and not tree)
        if i is None:
            return
        props = self._props(i)
        if tree:
            self.details.show_tree(props)
        else:
            self.building.height.setValue(float(props.get("height_m") or 5.0))
        self._showing = i

    def _answered(self, *_):
        i = self._showing
        if i is None:
            return
        if self._is_tree(i):
            choice, height = self.details.answer()
            self._answers[i] = (choice, height, self.details.crown_m())
        else:
            self._heights[i] = round(self.building.height.value(), 1)
        row = self._row_of(i)
        if row is not None:
            self.list.item(row).setText(self._words(i))
        self._run_js(scan_review_map.ring(self._spot(i)))

    def answers(self) -> list:
        """``(feature, choice, height_m, crown_m)`` for each tree the person
        changed."""
        out = []
        for i, (choice, height, crown) in sorted(self._answers.items()):
            props = dict(self._found[i].get("properties") or {})
            if existing_trees.apply_choice(props, choice, height_m=height,
                                           crown_m=crown):
                out.append((self._found[i], choice, height, crown))
        return out

    def heights(self) -> list:
        """``(feature, height_m)`` for each building whose height changed."""
        return [(self._found[i], h) for i, h in sorted(self._heights.items())
                if h != (self._found[i].get("properties") or {}).get(
                    "height_m")]

    def unticked(self) -> list:
        return [self._found[i] for i in sorted(self._unticked - self._offers)]

    def taken(self) -> list:
        """What was offered and ticked, or all of it with *Keep all*."""
        return [self._found[i] for i in sorted(self._offers) if self._all
                or i not in self._unticked]
