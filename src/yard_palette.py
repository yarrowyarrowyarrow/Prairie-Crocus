"""
src/yard_palette.py — Placement › Yard: everything put in a yard that is not a
plant, in one list (V3.72, F280's second increment).

Until V3.72 there were two tools for the same things: Placement › Structures
placed a pond, a raised bed or a shed as a point and a size, and Draw › Shape
drew a Water Feature, a Garden Bed or a building's outline, and the app read the
two differently (the V3.69 review). The owner's answers to the V3.71 plan: one
tab called Yard, Draw › Shape retired, fences and hedges in the simple app.

A person chooses a kind under six headings (``yard_kinds.PALETTE``) and sees a
sentence about it, its few options (``Kind.options``: a path's surface, a bed
raised or not, a fence's kind, a building's height…) and one button with its
verb: **Draw on the map** for an area or a line, **Place on the map** for an
object. What the button sends is what the map's tools already take; the stored
kind and options are made by ``yard_kinds.drawn_props``, so this panel, the
conversion on open and the scripting API store a kind the same way.
"""

from __future__ import annotations

import math

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QColorDialog, QComboBox, QDoubleSpinBox, QFormLayout, QFrame, QLabel,
    QPushButton, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from src import clicked_thing, option_form
from src import yard_kinds as yk
from src.list_photos import GROUND
from src.yard_rows import YardTree, words_of

#: How an area is put on the map (V3.75): drawn corner by corner, or placed
#: whole as a rectangle or a circle of the size typed.
PLACE_AS = (("outline", "Outline"), ("rectangle", "Rectangle"),
            ("circle", "Circle"))

#: The areas that can also be drawn as a line along their middle (V3.82, F291;
#: a driveway since V5.37).
PLACE_AS_LINE = ("path", "driveway")

#: The list round its rows, which ``yard_rows`` paints: every one highlights the
#: same way, hovered or chosen (V3.75, the owner: "only every 2nd item
#: highlights").
LIST_STYLE = (f"QTreeWidget {{ background: {GROUND}; "
              "border: 1px solid #2e4a2e; }")


#: A tree marked by hand starts at these (m): a usual yard tree, the person's
#: to change (Site › Features' Mark tree began at 6 m across).
TREE_HEIGHT_M = 8.0
TREE_CROWN_M = 6.0

#: What a building's rectangle starts at (m), by what it is: a bungalow of
#: about a thousand square feet, a double garage, a garden shed. **Stated
#: guesses**, the person's to change; the shed's is ``SHAPE_SIZE_M``'s, which a
#: house had started at too (V5.13).
BUILDING_SIZE_M = {"house": (12.0, 8.0), "garage": (6.0, 6.0),
                   yk.SHED: yk.SHAPE_SIZE_M["building"]}

#: The map's mode each verb arms (``mode.py``): what the map reports back while
#: it is placing a kind chosen here.
ARMS = {yk.OBJECT: "structure", yk.AREA: "shape", yk.LINE: "hedgerow"}


def _object_def(kind) -> dict:
    """An object's catalogue definition (``src/db/structures.py``)."""
    from src.db.structures import get_structure
    sid = kind.struct_ids[0]
    return dict(get_structure(sid) or {"id": sid, "name": kind.words,
                                       "size_m": 1.0})


class YardPalette(QWidget):
    """The Yard tab: the list, the chosen kind's options, and its verb."""

    draw_area_requested = pyqtSignal(dict)      # the map's shape tool
    draw_line_requested = pyqtSignal(dict)      # the map's line tool
    place_object_requested = pyqtSignal(dict)   # a structure definition
    scan_requested = pyqtSignal()               # Already here › Scan (V3.81)
    fill_requested = pyqtSignal(dict)           # Fill an area (V3.82, F290)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._advanced = False
        # The map's mode this list armed, while the map is still in it (F294).
        self._armed_mode = None
        self._inputs: dict = {}
        self._tree_form = self._fruit_form = None
        self._pattern: dict = {}
        self._shape: dict = {}
        self._place = "outline"         # kept from one area to the next
        #: Asked as the Building form opens: the keys of the buildings on the
        #: map (``yard_overview.buildings_here``). The app gives it.
        self.buildings_here = None
        #: Asked for a price: the design's ``site_config``. The app gives it.
        self.site = None
        self._making = False            # the form is being made (V5.22)
        self._colours = {}
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4)
        root.setSpacing(6)

        # Seven groups, closed until opened (V3.75, the owner: "the list is a
        # bit messy ... some collapsing groupings").
        self._list = YardTree()          # a picture of each (V5.12)
        self._list.setStyleSheet(LIST_STYLE)
        self._list.currentItemChanged.connect(self._on_chosen)
        self._list.itemClicked.connect(self._on_clicked)
        self._list.itemDoubleClicked.connect(self._on_double)
        root.addWidget(self._list, 1)

        self._detail = QFrame()
        self._detail.setObjectName("yardDetail")
        self._detail.setStyleSheet(
            "QFrame#yardDetail { background: #1e2e1e; border: 1px solid "
            "#2e4a2e; border-radius: 4px; }")
        box = QVBoxLayout(self._detail)
        box.setContentsMargins(8, 6, 8, 6)
        box.setSpacing(4)
        self._name = QLabel("")
        self._name.setStyleSheet(
            "font-weight: bold; font-size: 14px; color: #a5d6a7;")
        self._about = QLabel("")
        self._about.setWordWrap(True)
        self._about.setStyleSheet("color: #b0bec5; font-size: 12px;")
        self._form_box = QWidget()
        self._form = QFormLayout(self._form_box)
        self._form.setContentsMargins(0, 2, 0, 0)
        box.addWidget(self._name)
        box.addWidget(self._about)
        box.addWidget(self._form_box)
        self._price = option_form.price_line()           # V5.22, F534
        box.addWidget(self._price)
        # Under Scan this area (V3.81): its status line and, with Advanced
        # tools on, the imports and settings that were Site › Features'
        # (``set_scan_extras``).
        self._scan_extras = None
        self._scan_box = QVBoxLayout()
        self._scan_box.setContentsMargins(0, 0, 0, 0)
        box.addLayout(self._scan_box)
        # Under Downspout and Rain garden (V3.83, F281): where each
        # downspout's water runs (``runoff_flow.RunoffPanel``).
        self._water_extras = None
        self._water_box = QVBoxLayout()
        self._water_box.setContentsMargins(0, 0, 0, 0)
        box.addLayout(self._water_box)
        self._detail.setVisible(False)
        root.addWidget(self._detail)

        self._verb = QPushButton(yk.VERB_WORDS[yk.AREA])
        self._verb.setEnabled(False)
        self._verb.setStyleSheet(
            "QPushButton { background: #2e7d32; color: #e8f5e9; border: 1px "
            "solid #43a047; border-radius: 4px; padding: 6px; "
            "font-weight: bold; }"
            "QPushButton:hover { background: #388e3c; }"
            "QPushButton:disabled { background: #263238; color: #90a4ae; "
            "border-color: #37474f; }")
        self._verb.clicked.connect(self._on_verb)
        root.addWidget(self._verb)
        self._fill()

    # ── The list ─────────────────────────────────────────────────────────────

    def _fill(self) -> None:
        """The kinds under their headings, each heading a group that opens
        and closes and cannot itself be chosen. All closed at first; a kind
        chosen before a refill is chosen again, its group open."""
        current = self.row_key()
        self._list.clear()
        for heading, keys in yk.PALETTE:
            kinds = [yk.BY_KEY.get(k, k) for k in keys
                     if k in yk.ACTIONS or self._advanced
                     or not yk.BY_KEY[k].advanced]
            if not kinds:
                continue
            head = QTreeWidgetItem([f"{heading} ({len(kinds)})"])
            head.setFlags(Qt.ItemFlag.ItemIsEnabled)
            head.setData(0, Qt.ItemDataRole.AccessibleTextRole, heading)
            head.setData(0, Qt.ItemDataRole.AccessibleDescriptionRole,
                         ", ".join(words_of(k if isinstance(k, str) else k.key)
                                   for k in kinds))
            self._list.addTopLevelItem(head)
            for k in kinds:
                if isinstance(k, str):                  # an action (V3.81)
                    words, about = yk.ACTIONS[k]
                    item = QTreeWidgetItem([f"{yk.icon_of(k)}  {words}"])
                    item.setData(0, Qt.ItemDataRole.UserRole, k)
                    item.setData(0, Qt.ItemDataRole.AccessibleTextRole, words)
                    item.setToolTip(0, about)
                    head.addChild(item)
                    continue
                item = QTreeWidgetItem([self._words(k)])
                item.setData(0, Qt.ItemDataRole.UserRole, k.key)
                # The name alone to a screen reader, not "Frog Pond".
                item.setData(0, Qt.ItemDataRole.AccessibleTextRole, k.words)
                item.setToolTip(0, self._about_of(k))
                head.addChild(item)
        if current:
            self.choose(current)

    def groups(self) -> list:
        """The group rows, in order."""
        return [self._list.topLevelItem(i)
                for i in range(self._list.topLevelItemCount())]

    def _on_clicked(self, item, _column=0) -> None:
        """A click on a group opens or closes it; one on a picture under a
        closed one chooses that thing (V5.12)."""
        if item is not None and item.parent() is None:
            key = self._list.pressed_key(item)
            if not key or not self.choose(key):
                item.setExpanded(not item.isExpanded())

    def _on_double(self, item, _column=0) -> None:
        if item is not None and item.parent() is not None:
            self._on_verb()

    @staticmethod
    def _words(kind) -> str:
        """The row's text: the kind's emoji and its name (V3.78)."""
        return f"{yk.icon_of(kind.key)}  {kind.words}".strip()

    @staticmethod
    def _about_of(kind) -> str:
        if kind.about:
            return kind.about
        return _object_def(kind).get("description", "") \
            if kind.verb == yk.OBJECT else ""

    def row_key(self) -> str:
        """The chosen row's key: a kind's, or an action's (``yard_kinds.
        ACTIONS``), or ""."""
        item = self._list.currentItem()
        return (item.data(0, Qt.ItemDataRole.UserRole) if item else "") or ""

    def kind(self):
        """The chosen :class:`yard_kinds.Kind`, or ``None`` (an action is not
        a kind)."""
        key = self.row_key()
        return yk.BY_KEY.get(key) if key else None

    def open_group(self, heading: str) -> bool:
        """Open a group by its heading and show its first row (Sun & Shade's
        link opens *Already here*, V3.81)."""
        for head in self.groups():
            if head.data(0, Qt.ItemDataRole.AccessibleTextRole) == heading:
                head.setExpanded(True)
                self._list.scrollToItem(head)
                return True
        return False

    def set_scan_extras(self, widget) -> None:
        """Hold the scan's status line and its advanced imports and settings
        (``SitePanel.already_here_extras``), shown under Scan this area."""
        self._scan_extras = widget
        self._scan_box.addWidget(widget)
        widget.setVisible(self.row_key() == "scan")

    def set_water_extras(self, widget) -> None:
        """Hold where the downspouts' water runs (V3.83), shown under the
        Downspout and Rain garden rows."""
        self._water_extras = widget
        self._water_box.addWidget(widget)
        widget.setVisible(self._shows_water(self.kind()))

    @staticmethod
    def _shows_water(kind) -> bool:
        return kind is not None and (kind.water == "downspouts"
                                     or bool(kind.own_planting))

    def choose(self, key: str) -> bool:
        """Choose a kind or an action by its key (the Overview's buttons do),
        opening its group. Returns whether it is listed."""
        for head in self.groups():
            for i in range(head.childCount()):
                item = head.child(i)
                if item.data(0, Qt.ItemDataRole.UserRole) == key:
                    head.setExpanded(True)
                    self._list.setCurrentItem(item)
                    self._show_chosen()
                    # Again once its form has opened and made the list shorter:
                    # the row a picture had chosen was out of sight (V5.13).
                    QTimer.singleShot(0, self._show_chosen)
                    return True
        return False

    def _show_chosen(self) -> None:
        item = self._list.currentItem()
        if item is not None:
            self._list.scrollToItem(item)

    def set_advanced_tools(self, on: bool) -> None:
        """Custom, with its colours, only with Advanced tools on (V3.21's rule,
        kept). Fences and hedges are in the simple app (the owner's Q2)."""
        if bool(on) != self._advanced:
            self._advanced = bool(on)
            self._fill()

    # ── The chosen kind ──────────────────────────────────────────────────────

    def _on_chosen(self, *_):
        kind = self.kind()
        key = self.row_key()
        while self._form.rowCount():
            self._form.removeRow(0)
        self._inputs = {}
        self._tree_form = self._fruit_form = None
        option_form.say(self._price, "")
        if self._scan_extras is not None:
            self._scan_extras.setVisible(key == "scan")
        if self._water_extras is not None:
            self._water_extras.setVisible(self._shows_water(kind))
        self._detail.setVisible(bool(key))
        self._verb.setEnabled(bool(key))
        if key in yk.ACTIONS:
            self._on_action(key)
            return
        if kind is None:
            return
        self._name.setText(self._words(kind))
        self._name.setAccessibleName(kind.words)
        self._about.setText(self._about_of(kind))
        self._verb.setText(yk.VERB_WORDS[kind.verb])
        self._verb.setAccessibleName(
            f"{yk.VERB_WORDS[kind.verb]}: {kind.words}")
        self._shape = {}
        self._making = True
        self._inputs = option_form.add_rows(
            self._form, kind, {"building": self._next_building()},
            self._form_changed)
        for key, follow in (("building", self._on_building),
                            ("hedge_kind", self._on_hedge)):
            if key in self._inputs:
                self._inputs[key].currentIndexChanged.connect(follow)
        self._on_building()             # its height, now that there is a box
        self._pattern = {}
        if kind.verb == yk.AREA:
            self._add_shape(kind)
        # Nobody measures a downspout or a tap, and "Length: 0.3 m" read as how
        # far the pipe runs, which its water asks for by name below (V5.13).
        if kind.verb == yk.OBJECT and kind.water not in ("downspouts",
                                                         "spigots"):
            self._add_size(kind)
        if kind.key == "custom":
            self._add_colours(kind)
        if kind.verb == yk.OBJECT and not _object_def(kind).get("on_wall") \
                or kind.verb == yk.AREA and kind.key != "custom":
            self._add_pattern(kind)
        self._making = False
        self._say_price()
        # While the map is placing a kind chosen here, choosing another
        # switches what the next click puts down (V3.78, F294), as the plant
        # list has since V2.99. Until then the map stayed armed with the last
        # one: the owner's fire pit came down as the object chosen before it.
        if self._armed_mode is not None:
            self._on_verb()

    def _on_action(self, key: str) -> None:
        """Scan this area or Tree, under *Already here* (V3.81, F278), or a
        fruit tree to plant, under *Around the yard* (V5.21, F527)."""
        words, about = yk.ACTIONS[key]
        self._name.setText(f"{yk.icon_of(key)}  {words}")
        self._name.setAccessibleName(words)
        self._about.setText(about)
        self._shape = {}
        if key == "scan":
            self._verb.setText(words)
            self._verb.setAccessibleName(words)
            return
        self._verb.setText(yk.VERB_WORDS[yk.OBJECT])
        self._verb.setAccessibleName(f"{yk.VERB_WORDS[yk.OBJECT]}: {words}")
        if key == "fruit_tree":
            from src.fruit_tree_form import FruitTreeForm
            self._fruit_form = FruitTreeForm(self._form_box)
            self._form.addRow(self._fruit_form)
            self._fruit_form.changed.connect(self._place_again)
            self._place_again()
            return
        from src.tree_details import TreeDetailsForm
        form = TreeDetailsForm(self._form_box)
        form.show_tree({"height_m": TREE_HEIGHT_M})
        self._tree_form = form
        self._form.addRow(form)
        crown = self._metres("Crown across", TREE_CROWN_M)
        crown.setRange(1.0, 30.0)
        self._inputs["crown_m"] = crown
        self._form.addRow("Crown across:", crown)
        if self._advanced:
            # Its outline traced, as Site › Features' Draw tree canopy did.
            place = QComboBox()
            place.addItem("A circle the crown's size", "circle")
            place.addItem("Its outline, traced", "outline")
            place.setAccessibleName("Place it as")
            self._inputs["tree_place"] = place
            self._form.addRow("Place it as:", place)
        self._place_again()

    def _place_again(self) -> None:
        """What the map is already placing becomes what is chosen now."""
        if self._armed_mode is not None:
            self._on_verb()

    def _form_changed(self, *_) -> None:
        """Another answer in the form: its price, and what the map puts down
        next. Until V5.22 the map went on with the form as it was when its
        button was pressed, so a path started as flagstone and then made
        gravel came down as flagstone. The corners down stay
        (``sameToolAgain``), and so does the box being typed in."""
        if self._making:
            return
        self._say_price()
        if self._armed_mode is not None:
            self._on_verb(again=True)

    def _say_price(self) -> None:
        """What a path of gravel or wood chips costs, or a bed under gravel,
        as the form says it: by the metre along a line, by the square metre of
        an outline, or the whole of a rectangle or a circle (V5.22, F534)."""
        kind, words = self.kind(), ""
        if kind is not None and self._shape:
            from src.loose_ground import words_per
            words = words_per(yk.drawn_props(kind.key, **self.options()),
                              *self._one_of_it(),
                              self.site() if self.site is not None else None)
        option_form.say(self._price, words)

    def _one_of_it(self) -> tuple:
        """The ground a price is for, m², and the words for it."""
        size = {key: self._shape[key].value()
                for key in ("length", "width", "across", "line_width")}
        if self._place == "line":
            return size["line_width"], "a metre"
        if self._place == "outline":
            return 1.0, "a m²"
        m2 = size["length"] * size["width"]
        if self._place == "circle":
            half = 0.5 if self._shape["part"].currentData() else 1.0
            m2 = math.pi * (size["across"] / 2.0) ** 2 * half
        return m2, "" if self.pattern()["kind"] == "single" else "each"

    def _tree_payload(self) -> tuple:
        """``(signal, payload)`` for the Tree row: a circle the crown's size
        placed as an existing tree, or its outline drawn as a tree canopy."""
        from src import existing_trees
        from src.db.structures import (EXISTING_TREE_ID, TREE_OUTLINE_SHAPE,
                                       existing_feature_def)
        props: dict = {}
        choice, height = self._tree_form.answer()
        existing_trees.apply_choice(props, choice, height_m=height)
        fol = props.get("tree_foliage", "")
        place = self._inputs.get("tree_place")
        if place is not None and place.currentData() == "outline":
            return self.draw_area_requested, {
                "shape_type": TREE_OUTLINE_SHAPE,
                "label": props.get("label") or existing_trees.PLAIN_LABEL,
                "fill_color": "#44cc00", "stroke_color": "#2e7d32",
                "fill_opacity": 0.3, "dash_array": "",
                "height_m": height, "tree_foliage": fol}
        sd = existing_feature_def(EXISTING_TREE_ID,
                                  size_m=self._inputs["crown_m"].value(),
                                  height_m=height, foliage=fol)
        sd["name"] = props.get("label") or existing_trees.PLAIN_LABEL
        if props.get("tree_species"):
            sd["tree_species"] = props["tree_species"]
        return self.place_object_requested, sd

    def _add_shape(self, kind) -> None:
        """*Place it as* (V3.75): the outline drawn corner by corner, or a
        rectangle or a circle of the size typed, put down whole with a click.
        The sizes start at ``yard_kinds``' stated guesses for the kind."""
        place = QComboBox()
        for value, words in PLACE_AS:
            place.addItem(words, value)
        # A path along its middle (V3.82, F291, the owner: the outline is
        # "cumbersome and unintuitive" for a winding path).
        if kind.key in PLACE_AS_LINE:
            place.addItem("A line, along its middle", "line")
        place.setAccessibleName("Place it as")
        length, width = self._first_size(kind)
        from src.path_line import width_of
        self._shape = {"place": place,
                       "length": self._metres("Length", length),
                       "width": self._metres("Width", width),
                       "across": self._metres("Across",
                                              yk.SHAPE_ACROSS_M.get(kind.key,
                                                                    3.0)),
                       "line_width": self._metres(f"{kind.words} width",
                                                  width_of(kind.key))}
        self._form.addRow("Place it as:", place)
        for key in ("length", "width", "across", "line_width"):
            box = self._shape[key]
            self._form.addRow(box.accessibleName() + ":", box)
            box.valueChanged.connect(self._form_changed)
        # Half of the circle (V4.37, F375, the owner: "this can be added
        # within the circle option").
        from src.yard_patterns import CIRCLE_PARTS
        part = QComboBox()
        for value, words in CIRCLE_PARTS:
            part.addItem(words, value)
        part.setAccessibleName("How much of the circle")
        part.setToolTip("Half a circle goes down with its round side up the "
                        "map; R turns it before the click.")
        self._shape["part"] = part
        self._form.addRow("How much:", part)
        part.currentIndexChanged.connect(self._on_pattern)
        place.setCurrentIndex(max(0, place.findData(self._place)))
        place.currentIndexChanged.connect(self._on_place)
        for box in (part, place):
            box.currentIndexChanged.connect(self._form_changed)
        self._on_place()

    @staticmethod
    def _metres(words: str, value: float) -> QDoubleSpinBox:
        box = QDoubleSpinBox()
        box.setRange(0.3, 100.0)
        box.setSingleStep(0.1)
        box.setDecimals(1)
        box.setSuffix(" m")
        box.setValue(float(value))
        box.setAccessibleName(words)
        return box

    def _on_place(self, *_) -> None:
        """Only the sizes the chosen way of placing needs."""
        place = self._shape["place"].currentData()
        self._place = place
        for key, wanted in (("length", "rectangle"), ("width", "rectangle"),
                            ("across", "circle"), ("part", "circle"),
                            ("line_width", "line")):
            self._form.setRowVisible(self._shape[key], place == wanted)
        self._on_pattern()

    def _add_pattern(self, kind) -> None:
        """*How many* (V3.82, F290, the owner's D5: every pattern in the simple
        app): one, a row, a grid, a circle or a fill, at the thing's own size
        plus a gap; a row of rectangles lies along it or across it. An area
        takes a pattern when it is placed whole, not traced."""
        from src import yard_patterns as yp
        how = QComboBox()
        for value, words in yp.PATTERNS:
            how.addItem(words, value)
        how.setAccessibleName("How many")
        gap = self._metres("Gap", yp.GAP_M)
        gap.setRange(0.0, 20.0)
        turn = QComboBox()
        for value, words in yp.TURNS:
            turn.addItem(words, value)
        turn.setAccessibleName("Long side")
        arc = QComboBox()                       # V4.37, F375
        for value, words in yp.ARCS:
            arc.addItem(words, value)
        arc.setAccessibleName("How far round")
        arc.setToolTip("Half way round: click the middle, then the point the "
                       "half circle should face.")
        self._pattern = {"how": how, "arc": arc, "gap": gap, "turn": turn}
        self._form.addRow("How many:", how)
        self._form.addRow("How far round:", arc)
        self._form.addRow("Gap:", gap)
        self._form.addRow("Long side:", turn)
        how.currentIndexChanged.connect(self._on_pattern)
        for box in (how, arc, turn):
            box.currentIndexChanged.connect(self._form_changed)
        gap.valueChanged.connect(self._form_changed)
        self._on_pattern()

    def _on_pattern(self, *_) -> None:
        """Show the gap and the long side only where they mean something."""
        if not self._pattern:
            return
        kind = self.kind()
        whole = (kind is None or kind.verb != yk.AREA
                 or self._place in ("rectangle", "circle"))
        self._form.setRowVisible(self._pattern["how"], whole)
        how = self._pattern["how"].currentData() if whole else "single"
        self._form.setRowVisible(self._pattern["gap"], how != "single")
        self._form.setRowVisible(self._pattern["arc"], how == "circle")
        round_ = self._is_round()
        self._form.setRowVisible(self._pattern["turn"],
                                 how in ("row", "circle") and not round_)

    def _is_round(self) -> bool:
        kind = self.kind()
        if kind is not None and kind.verb == yk.OBJECT:
            from src.yard_patterns import footprint
            return footprint({}, _object_def(kind))[2]
        return self._place == "circle" and not self._shape["part"].currentData()

    def pattern(self) -> dict:
        """``{kind, gap_m, turn}`` for the chosen thing; kind "single" when
        one at a time (or an area traced corner by corner)."""
        if not self._pattern:
            return {"kind": "single"}
        kind = self.kind()
        if kind is not None and kind.verb == yk.AREA and \
                self._place not in ("rectangle", "circle"):
            return {"kind": "single"}
        out = {"kind": self._pattern["how"].currentData(),
               "gap_m": round(self._pattern["gap"].value(), 2),
               "turn": self._pattern["turn"].currentData()}
        if out["kind"] == "circle" and self._pattern["arc"].currentData():
            out["arc"] = self._pattern["arc"].currentData()
        return out

    def _on_hedge(self, *_) -> None:
        """A hedge's height and width follow what it is until changed."""
        what = self._inputs.get("hedge_kind")
        if what is None:
            return
        h, w = yk.HEDGE_SIZE_M.get(what.currentData(), yk.HEDGE_SIZE_M["other"])
        for key, value in (("height_m", h), ("width_m", w)):
            box = self._inputs.get(key)
            if box is not None:
                box.setValue(value)

    def _on_building(self, *_):
        """A building's height follows what it is until changed by hand, and
        so do a rectangle's sides (V5.13)."""
        what = self._inputs.get("building")
        height = self._inputs.get("height_m")
        if what is None or height is None:
            return
        height.setValue(yk.BUILDING_HEIGHT_M.get(what.currentData(), 2.4))
        for key, side in zip(("length", "width"),
                             BUILDING_SIZE_M.get(what.currentData(), ())):
            if key in self._shape:
                self._shape[key].setValue(side)

    def _next_building(self) -> str:
        """What the Building form opens on (V5.13): the house until one is on
        the map, then the garage, then a shed. It had opened on a shed 2.4 m
        tall every time, and the first building anybody draws is their
        house."""
        if self.buildings_here is None:
            return yk.SHED
        here = self.buildings_here()
        return next((b for b, _words in yk.BUILDINGS if b not in here),
                    yk.SHED)

    def set_building(self, what: str) -> None:
        """Choose what the Building form's *It is a* says, for a button that
        names one (Plan My Yard's *Draw my house*)."""
        box = self._inputs.get("building")
        if box is not None and box.findData(what) >= 0:
            box.setCurrentIndex(box.findData(what))

    def _first_size(self, kind) -> tuple:
        """The length and width a rectangle of ``kind`` starts at (m)."""
        what = self._inputs.get("building")
        if what is not None and what.currentData() in BUILDING_SIZE_M:
            return BUILDING_SIZE_M[what.currentData()]
        return yk.SHAPE_SIZE_M.get(kind.key, (3.0, 2.0))

    def _add_size(self, kind) -> None:
        from src.db.structures import size_range, size_words, width_range
        sd = _object_def(kind)
        # And its width, for what is as wide as is typed (V5.21, F528).
        for key, words, between in (
                ("size_m", size_words(sd).rstrip(":"), size_range(sd["id"])),
                ("width_m", "Width (m)", width_range(sd["id"]))):
            if between is None:
                continue
            w = QDoubleSpinBox()
            w.setRange(*between)
            w.setSingleStep(0.1 if sd.get(key, 1) < 2 else 0.5)
            w.setDecimals(1)
            w.setValue(float(sd.get(key) or 1.0))
            w.setAccessibleName(words)
            w.valueChanged.connect(self._form_changed)
            self._inputs[key] = w
            self._form.addRow(words + ":", w)

    def _add_colours(self, kind) -> None:
        fill, stroke, _opacity, _dash = kind.colours
        self._colours = {"fill_color": fill, "stroke_color": stroke}
        for key, words in (("fill_color", "Fill colour"),
                           ("stroke_color", "Outline colour")):
            btn = QPushButton()
            btn.setAccessibleName(words)
            btn.setFixedSize(28, 28)
            btn.setStyleSheet(self._swatch(self._colours[key]))
            btn.clicked.connect(lambda _c=False, k=key, b=btn:
                                self._pick(k, b))
            self._form.addRow(words + ":", btn)

    @staticmethod
    def _swatch(colour: str) -> str:
        return (f"background: {colour}; border: 1px solid #4a7a4a; "
                "border-radius: 4px;")

    def _pick(self, key: str, button) -> None:
        colour = QColorDialog.getColor(QColor(self._colours[key]), self,
                                       "Choose a colour")
        if colour.isValid():
            self._colours[key] = colour.name()
            button.setStyleSheet(self._swatch(colour.name()))

    def options(self) -> dict:
        """What is set for the chosen kind, by option key."""
        return {key: option_form.value_of(box)
                for key, box in self._inputs.items()}

    # ── The verb ─────────────────────────────────────────────────────────────

    def payload(self) -> dict:
        """What the map's tool for the chosen kind is handed."""
        kind = self.kind()
        opts = self.options()
        if kind.verb == yk.OBJECT:
            sd = _object_def(kind)
            sd["size_m"] = opts.get("size_m", sd.get("size_m"))
            if "width_m" in opts:
                sd["width_m"] = opts["width_m"]
            pattern = self.pattern()
            if pattern["kind"] not in ("single", "fill"):
                sd["pattern"] = pattern
            return sd
        opts.update(self._colours if kind.key == "custom" else {})
        props = yk.drawn_props(kind.key, **opts)
        props.pop("element_type", None)
        if kind.verb == yk.LINE:
            props.setdefault("width_m", opts.get("width_m", 0.3))
            return props
        from src.planted_areas import is_planted_area
        props.update({"label": "", "height_m": props.get("height_m", 0.0),
                      "kind_words": kind.words,
                      # For the map alone: View → Planted Areas (V4.37, F379).
                      "planted": is_planted_area({"properties": dict(
                          props, element_type="custom_shape")}),
                      # And a rain garden's ticks (V5.21).
                      "dug": yk.is_dug({"properties": dict(
                          props, element_type="custom_shape")}),
                      "details": yk.has_details({"properties": dict(
                          props, element_type="custom_shape")}),
                      # And whether Delete leaves it when clicked (V5.48).
                      "stays": clicked_thing.stays({"properties": dict(
                          props, element_type="custom_shape")})})
        props.update(self.placing())
        pattern = self.pattern()
        if pattern["kind"] not in ("single", "fill"):
            props["pattern"] = pattern
        return props

    def path_line(self, payload: dict) -> dict:
        """What the line tool is handed for a path or a driveway drawn along
        its middle: the line's look while it is drawn and, for
        ``path_line.store``, the surface, how deep it is laid and the width
        (V3.82, F291)."""
        return {"style": "path", "kind": payload["kind"], "path_line": True,
                "surface": payload.get("surface"),
                "depth_cm": payload.get("depth_cm"),
                "color": payload.get("stroke_color") or "#5d4037",
                "width_m": round(self._shape["line_width"].value(), 2)}

    def fill_spec(self, kind, payload: dict) -> dict:
        """What *Fill an area* hands the map's fill tool: the thing and the
        gap (``yard_pattern_flow.fill`` lays it out)."""
        if kind.verb == yk.OBJECT:
            what = {"what": "object", "id": payload.get("id"),
                    "name": payload.get("name", ""),
                    "size_m": payload.get("size_m"),
                    "width_m": payload.get("width_m")}
        else:
            what = {"what": "area", "config": payload}
        return {"payload": what, "gap_m": self.pattern().get("gap_m", 0.0),
                "words": kind.words}

    def placing(self) -> dict:
        """How the chosen area goes on the map: ``{"place": "outline"}``, or a
        rectangle's length and width, or a circle's width across, in metres."""
        if not self._shape:
            return {}
        place = self._shape["place"].currentData()
        out = {"place": place}
        if place == "rectangle":
            out["place_length_m"] = round(self._shape["length"].value(), 2)
            out["place_width_m"] = round(self._shape["width"].value(), 2)
        elif place == "circle":
            out["place_across_m"] = round(self._shape["across"].value(), 2)
            if self._shape["part"].currentData():
                out["place_half"] = True
        return out

    def start(self) -> None:
        """Put the chosen thing on the map, as its own button does: a button
        elsewhere that says *Draw a bed* means it (V5.09, F417)."""
        self._on_verb()

    def _on_verb(self, _checked: bool = False, *, again: bool = False) -> None:
        """Put the chosen thing in the hand; ``again`` when it is there and
        only its form changed, which leaves the keys to the form."""
        key = self.row_key()
        if key == "scan":
            self._armed_mode = None
            self.scan_requested.emit()
            return
        if key == "existing_tree" and self._tree_form is not None:
            signal, payload = self._tree_payload()
            self._armed_mode = ("shape" if signal is self.draw_area_requested
                                else "structure")
            signal.emit(payload)
            return
        if key == "fruit_tree" and self._fruit_form is not None:
            self._armed_mode = "structure"
            self.place_object_requested.emit(self._fruit_form.struct_def())
            return
        kind = self.kind()
        if kind is None:
            return
        payload = self.payload()
        if again:
            payload["again"] = True
        if self.pattern()["kind"] == "fill":
            self._armed_mode = "fill"
            self.fill_requested.emit(self.fill_spec(kind, payload))
            return
        if kind.verb == yk.AREA and self._place == "line":
            self._armed_mode = ARMS[yk.LINE]
            self.draw_line_requested.emit(self.path_line(payload))
            return
        signal = {yk.AREA: self.draw_area_requested,
                  yk.LINE: self.draw_line_requested,
                  yk.OBJECT: self.place_object_requested}[kind.verb]
        self._armed_mode = ARMS[kind.verb]
        signal.emit(payload)

    def map_mode(self, mode: str) -> None:
        """The map reports the mode it is in (``placement_bar_flow``, current
        reports only). Out of the one this list armed (Esc, Done, a finished
        area or line, another tool), choosing only looks again."""
        if mode != self._armed_mode:
            self._armed_mode = None

    def is_placing(self) -> bool:
        """Whether the map is placing a kind chosen here."""
        return self._armed_mode is not None
