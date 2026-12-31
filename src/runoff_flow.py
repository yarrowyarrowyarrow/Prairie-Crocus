"""
runoff_flow.py — the window's side of where a downspout's water runs (V3.83,
F281).

``src/runoff.py`` follows the water and finds a rain garden's spot;
``src/site_heights.py`` reads the ground's heights. This puts them in the
window: once the edits pause, off the window's thread, every downspout's path
is worked out again (the heights read once a yard and kept), drawn on the map
(``html/map/05g-runoff.js``: a dashed blue line, and a dashed circle where a
rain garden would catch it), and said under the Yard tab's Downspout and Rain
garden rows, each with *Add the rain garden*, and *Add a rain barrel* at a
downspout with none (V3.86). A click on the circle does the same as the first.
Adding either is one undo step; nothing is added unasked. The results go to
Design › Water too, which counts the roof's water by where it goes.

Since V3.87 (F298) a person steers the water: each downspout on a wall has an
*Extension* box (how far out a pipe or splash pad leads its water, 0.5 to
15 m, one undo step a change), a rain garden offered straight out sets the
extension that reaches it, and the worker is handed the street's side when it
is told or measured (``src/frontage.py``), so where the water leaves the lot
is said against it.

Until the water has been followed nothing asks for a downspout that is there
(V5.21, F533): :func:`following` says whether it still is.
"""

from __future__ import annotations

import math
import uuid
from contextlib import suppress

from PyQt6.QtCore import (QEvent, QObject, QSize, Qt, QTimer, pyqtSignal,
                          pyqtSlot)
from PyQt6.QtWidgets import (QDoubleSpinBox, QFrame, QHBoxLayout, QLabel,
                             QPushButton, QScrollArea, QSizePolicy,
                             QVBoxLayout, QWidget)

from src import runoff, runoff_words, yard_kinds
from src.design_cards import Pair, Why
from src.qt_safety import emit_if_alive, is_alive, put_away, thread_for

#: How long after an edit the water is followed again, ms.
DELAY_MS = 800
#: The heights read, by the box they cover and the outline in it: ``(elev,
#: why, source)``, the last :data:`KEPT` of them. A box whose fetch failed is
#: not kept, so it is asked again.
_GRIDS: dict = {}
KEPT = 6
_DIRS = runoff._DIRS


def _box_key(bbox: dict) -> tuple:
    """The box snapped outward to 0.0002° (about 20 m), so a downspout moved
    a little reads the same heights."""
    q = 0.0002
    return (math.floor(bbox["south"] / q), math.ceil(bbox["north"] / q),
            math.floor(bbox["west"] / q), math.ceil(bbox["east"] / q))


def _box(key: tuple) -> dict:
    q = 0.0002
    return {"south": key[0] * q, "north": key[1] * q,
            "west": key[2] * q, "east": key[3] * q}


def heights_for(bbox: dict, lot=None) -> tuple:
    """``(elev, why, source)`` for ``bbox`` round the yard ``lot``, read once
    (network-bound), as finely as the Slope page reads them for its water."""
    from src import site_heights
    box = _box_key(bbox)
    key = (box, tuple((round(a, 6), round(b, 6)) for a, b in lot or ()))
    if key in _GRIDS:
        return _GRIDS[key]
    elev, said, _res = site_heights.fine_grid(_box(box), lot=lot,
                                              for_water=True)
    got = (elev, "", said) if elev is not None else (None, said, "")
    if elev is not None or said == "coarse":
        while len(_GRIDS) >= KEPT:
            _GRIDS.pop(next(iter(_GRIDS)), None)
        _GRIDS[key] = got
    return got


class _Worker(QObject):
    done = pyqtSignal(object)

    def __init__(self, features, boundary, street=None):
        super().__init__()
        self._features, self._boundary = features, boundary
        self._street = street

    @pyqtSlot()
    def run(self):
        from src import site_heights
        try:
            pts = [(la, ln) for _k, la, ln, _p in
                   runoff.downspouts(self._features)] + list(
                       self._boundary or [])
            bbox = site_heights.bbox_round(pts)
            elev, why, _source = heights_for(
                bbox, self._boundary) if bbox else (None, "coarse", "")
            out = runoff.follow(self._features, self._boundary, elev, why,
                                street=self._street)
        except Exception:                                  # noqa: BLE001
            out = []
        emit_if_alive(self, "done", out)


def following(main) -> bool:
    """Whether the water of the design's downspouts is still being followed."""
    timer = getattr(main, "_runoff_timer", None)
    return bool(getattr(main, "_runoff_job", None) is not None
                or (timer is not None and timer.isActive()))


def request(main) -> None:
    """Follow the water again once the edits pause."""
    timer = getattr(main, "_runoff_timer", None)
    if timer is None:
        timer = QTimer(main)
        timer.setSingleShot(True)
        timer.setInterval(DELAY_MS)
        timer.timeout.connect(lambda: _start(main))
        main._runoff_timer = timer
    timer.start()
    if not getattr(main, "_runoff", None) and runoff.downspouts(
            (main._project or {}).get("features")):
        _tell_panel(main)               # the first one placed is being followed


def _start(main) -> None:
    """From a timer, so nothing may escape."""
    try:
        features = list(main._project.get("features") or [])
        if not runoff.downspouts(features):
            _show(main, [])
            return
        if getattr(main, "_runoff_job", None) is not None:
            main._runoff_again = True           # once this one is back
            return
        boundary = main._map_events._project_boundary_latlng()
        project = main._project
        worker = _Worker(features, boundary, street_bearing(project))
        worker.done.connect(lambda out: _arrived(main, out, project))
        main._runoff_job = thread_for(worker, main)
        main._runoff_job.start()
    except Exception:                                      # noqa: BLE001
        main._runoff_job = None
        with suppress(Exception):
            _tell_panel(main)


def _arrived(main, out, project) -> None:
    main._runoff_job = None
    if project is main._project:          # else another design is on the map
        _show(main, out)
    if getattr(main, "_runoff_again", False):
        main._runoff_again = False
        request(main)


def forget(main) -> None:
    """Another design is taking this one's place (V5.13): a new yard kept the
    last one's runs until its first edit, and an opened one drew them before its
    own were followed."""
    _show(main, [])
    request(main)


def _tell_panel(main) -> None:
    panel = getattr(main, "_runoff_panel", None)
    if panel is not None:
        panel.show_results(getattr(main, "_runoff", None) or [])


def _show(main, results: list) -> None:
    main._runoff = list(results or [])
    redraw(main)
    _tell_panel(main)
    # The Water page counts the roof's water by where it goes (V3.86).
    planning = getattr(main, "planning_panel", None)
    if planning is not None and hasattr(planning, "set_roof_water"):
        planning.set_roof_water(main._runoff)
    # The 3D's rain moment runs the same water (V4.15, F330).
    from src import scene3d_rain_flow
    scene3d_rain_flow.traced(main)


def redraw(main) -> None:
    """Hand the map every downspout's water (after every full redraw too,
    which clears it). Never raises."""
    try:
        main.map_widget.set_runoff(
            [r.as_map() for r in getattr(main, "_runoff", []) or []])
    except Exception:                                      # noqa: BLE001
        pass


def street_bearing(project) -> "float | None":
    """The street's bearing from the lot, degrees from north, when the
    person said which side it is on or the roads kept with the design show
    it; ``None`` when it is only assumed (P9: the water is never said to go
    toward a street the app has guessed)."""
    try:
        from src import frontage
        got = frontage.frontage_for_project(project or {})
    except Exception:                                      # noqa: BLE001
        return None
    return float(got.bearing) if got.known else None


def facing_words(props: dict) -> str:
    """"Downspout facing east"."""
    facing = props.get("facing_deg")
    if facing is None:
        return "Downspout"
    return f"Downspout facing {_DIRS[int((float(facing) + 22.5) // 45) % 8]}"


def names_of(spouts: list) -> dict:
    """``{key: its name}`` for ``runoff.downspouts``' rows: which way each
    faces and, of several that face the same way, which one it is by where it
    stands. Two on one wall had the same name and different water (V5.13)."""
    from src.projection import Projector
    names = {k: facing_words(p) for k, _la, _ln, p in spouts}
    for words in set(names.values()):
        same = [(k, la, ln) for k, la, ln, _p in spouts if names[k] == words]
        if len(same) < 2:
            continue
        proj = Projector(same[0][1], same[0][2])
        at = [(k, *proj.to_xy(la, ln)) for k, la, ln in same]
        across, up = (max(p[i] for p in at) - min(p[i] for p in at)
                      for i in (1, 2))
        first, last = ("north", "south") if up >= across else ("east", "west")
        at.sort(key=lambda p: -(p[2] if up >= across else p[1]))
        between = ["middle one"] if len(at) == 3 else [
            f"{('2nd', '3rd')[n] if n < 2 else f'{n + 2}th'} from the {first}"
            for n in range(len(at) - 2)]
        for (k, *_xy), which in zip(
                at, [f"{first}ern one", *between, f"{last}ern one"]):
            names[k] = f"{words}, the {which}"
    return names


def _downspout_props(main, key: str):
    """The stored properties of the downspout ``key``, or ``None``."""
    for k, _la, _ln, props in runoff.downspouts(
            (main._project or {}).get("features")):
        if k == key:
            return props
    return None


def set_extension(main, key: str, metres: float) -> bool:
    """Lead the downspout ``key``'s water ``metres`` out (V3.87): one undo
    step. Returns whether it changed."""
    props = _downspout_props(main, key)
    if props is None:
        return False
    lo, hi = runoff.LEAD_RANGE_M
    metres = round(max(lo, min(hi, float(metres))), 1)
    if abs(runoff.lead_of(props) - metres) < 0.05:
        return False
    with main._persistence.checkpoint("change a downspout's extension"):
        props["extension_m"] = metres
        main._mark_modified()
    main.statusBar().showMessage(
        f"The downspout's water is led {metres:g} m out.", 4000)
    return True


def accept(main, key: str) -> bool:
    """Add the rain garden offered for the downspout ``key``: one undo step.
    One offered straight out from the downspout sets the extension that
    leads its water there (V3.87), in the same step. Returns whether one was
    added."""
    r = runoff.find(getattr(main, "_runoff", None), key)
    if r is None or r.spot is None:
        return False
    lead = runoff.lead_to_spot(r)
    spout = _downspout_props(main, key) if lead is not None else None
    ring = runoff.ring_for(r.spot)
    # The kind planted with what takes a soaking and dry spells: a rain garden.
    kind = next(k.key for k in yard_kinds.KINDS
                if k.own_planting == yard_kinds.WET_AND_DRY)
    props = yard_kinds.drawn_props(kind)
    props.update({"shape_id": f"shape_{uuid.uuid4().hex[:12]}",
                  "label": "",
                  "area_m2": round(yard_kinds.ring_area_m2(ring), 1)})
    feature = {"type": "Feature",
               "geometry": {"type": "Polygon", "coordinates": [ring]},
               "properties": props}
    with main._persistence.checkpoint("add a rain garden"):
        main._project.setdefault("features", []).append(feature)
        if spout is not None:
            spout["extension_m"] = lead
        main._mark_modified()
    main._persistence.render_project_to_map()
    led = (f", and the downspout's extension set to {lead:g} m to lead its "
           "water there" if spout is not None else "")
    main.statusBar().showMessage(
        f"Rain garden added, {props['area_m2']:.0f} m²{led}: Plan My Yard "
        "plants it with what takes a soaking and dry spells.", 6000)
    return True


def accept_barrel(main, key: str) -> bool:
    """Add the rain barrel offered at the downspout ``key``'s foot: one undo
    step. Returns whether one was added."""
    r = runoff.find(getattr(main, "_runoff", None), key)
    feature = runoff.barrel_feature(r) if r is not None else None
    if feature is None:
        return False
    with main._persistence.checkpoint("add a rain barrel"):
        main._project.setdefault("features", []).append(feature)
        main._mark_modified()
    main._persistence.render_project_to_map()
    if hasattr(main, "_sync_planning_panel"):
        main._sync_planning_panel()
    main.statusBar().showMessage(
        f"Rain barrel added at the downspout, {runoff.BARREL_L:.0f} litres: "
        "with Advanced tools on, Design › Water counts it.", 6000)
    return True


class _Room(QScrollArea):
    """As tall as what is in it, up to :data:`MOST_PX`, and scrolled from
    there: the advice for two downspouts had pushed the Yard tab's list to one
    row and was cut at the foot of a laptop's window (V5.13)."""

    MOST_PX, LEAST_PX = 300, 120

    def __init__(self, body: QWidget):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Maximum)
        self.setWidget(body)

    def _tall(self, most: int) -> int:
        wide = max(120, self.viewport().width())
        body = self.widget()
        tall = (body.heightForWidth(wide) if body.hasHeightForWidth()
                else body.sizeHint().height())
        return max(0, min(most, tall))

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        return QSize(240, self._tall(self.MOST_PX))

    def minimumSizeHint(self) -> QSize:                  # noqa: N802 (Qt)
        return QSize(120, self._tall(self.LEAST_PX))

    def resizeEvent(self, event):                        # noqa: N802 (Qt)
        super().resizeEvent(event)
        if event.oldSize().width() != event.size().width():
            self.updateGeometry()               # its words wrap otherwise now

    def eventFilter(self, obj, event) -> bool:           # noqa: N802 (Qt)
        # Qt asks a scroll area once how tall it would be; this one's answer
        # is what has just been put in it.
        if event.type() == QEvent.Type.LayoutRequest and obj is self.widget():
            self.updateGeometry()
        return super().eventFilter(obj, event)


class RunoffPanel(QWidget):
    """Under the Yard tab's Downspout and Rain garden rows: each downspout,
    how much comes down it, where that goes and what to do about it, a line
    each, with *Add a rain garden* where one would catch it. How any of it was
    worked out is behind the downspout's ⓘ (V5.13)."""

    def __init__(self, main, parent=None):
        super().__init__(parent)
        self._main = main
        body = QWidget()
        self._col = QVBoxLayout(body)
        self._col.setContentsMargins(0, 4, 0, 0)
        self._col.setSpacing(6)
        self._room = _Room(body)
        around = QVBoxLayout(self)
        around.setContentsMargins(0, 0, 0, 0)
        around.addWidget(self._room)
        self.buttons: dict = {}
        self.barrel_buttons: dict = {}
        self.extensions: dict = {}
        self.whys: dict = {}
        self.show_results([])

    def _clear(self) -> None:
        while self._col.count():
            w = self._col.takeAt(0).widget()
            if w is not None:
                put_away(w)
        self.buttons, self.barrel_buttons = {}, {}
        self.extensions, self.whys = {}, {}

    def said(self) -> str:
        """Every word in sight, for a test and for a screen that shows none."""
        return "\n".join(lab.text() for lab in self.findChildren(QLabel)
                         if lab.text())

    def _extension_row(self, key: str, props: dict, name: str) -> QWidget:
        """*Extension* and a box in metres: how far out the downspout's
        water is led (V3.87). A change is one undo step."""
        row = QWidget()
        line = QHBoxLayout(row)
        line.setContentsMargins(0, 0, 0, 0)
        words = self._label("Extension, leading its water out")
        words.setWordWrap(False)
        line.addWidget(words)
        box = QDoubleSpinBox()
        lo, hi = runoff.LEAD_RANGE_M
        box.setRange(lo, hi)
        box.setSingleStep(0.5)
        box.setDecimals(1)
        box.setSuffix(" m")
        box.setKeyboardTracking(False)       # a typed number when finished
        box.setValue(runoff.lead_of(props))
        box.setAccessibleName(f"Extension for the {name.lower()}, in metres")
        box.setToolTip("A pipe or splash pad that carries the water this far "
                       "from the wall before it reaches the ground.")
        box.valueChanged.connect(
            lambda v, k=key: set_extension(self._main, k, v))
        line.addWidget(box)
        line.addStretch(1)
        self.extensions[key] = box
        return row

    @staticmethod
    def _label(text: str, style: str = "color: #cfd8dc; font-size: 12px;"):
        lab = QLabel(text)
        lab.setWordWrap(True)
        lab.setStyleSheet(style)
        return lab

    def show_results(self, results: list) -> None:
        # The panel is rebuilt after every change: an extension box being
        # changed from the keyboard keeps the focus (V3.87), and the panel
        # stays where it was scrolled to.
        held = next((k for k, box in self.extensions.items()
                     if box.hasFocus()), None)
        at = self._room.verticalScrollBar().value()
        self._clear()
        try:
            self._fill(results)
        finally:
            if held in self.extensions:
                self.extensions[held].setFocus()
        if at:
            QTimer.singleShot(0, lambda: self._scroll_to(at))

    def _scroll_to(self, at: int) -> None:
        if is_alive(self):
            self._room.verticalScrollBar().setValue(at)

    def _fill(self, results: list) -> None:
        spouts = runoff.downspouts((self._main._project or {}).get("features"))
        props = {k: p for k, _la, _ln, p in spouts}
        names = names_of(spouts)
        if not results:
            self._col.addWidget(self._label(
                runoff_words.PLACE_ONE if not spouts else
                runoff_words.WORKING if following(self._main) else
                runoff_words.FAILED))
            return
        unknown = runoff_words.unknown_line(results)
        if unknown:                                 # once, not once for each
            self._col.addWidget(self._label(unknown))
        for r in results:
            self._col.addWidget(self._one(
                r, props.get(r.key) or {}, names.get(r.key, "Downspout")))
        if any(r.spot is not None for r in results):
            self._col.addWidget(self._label(
                "Have buried lines marked before you dig.",
                "color: #a5bfa8; font-size: 12px;"))

    def _one(self, r, spout: dict, name: str) -> QWidget:
        """One downspout: its name and its litres, a line or two, its
        extension, and what can be added for it."""
        block = QWidget()
        col = QVBoxLayout(block)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(3)
        head = QHBoxLayout()
        head.setSpacing(6)
        title = self._label(
            name, "color: #a5d6a7; font-weight: bold; font-size: 12px;")
        head.addWidget(title, 1)             # a long name wraps, the litres not
        litres = runoff_words.litres_words(r)
        if litres:
            much = self._label(litres, "color: #a5bfa8; font-size: 12px;")
            much.setWordWrap(False)
            head.addWidget(much, 0, Qt.AlignmentFlag.AlignTop)
        why = Why(f"the {name.lower()}", "\n\n".join(filter(None, (
            " ".join(runoff_words.words(r)), runoff_words.barrel_words(r),
            runoff_words.GUIDANCE if r.spot is not None else ""))))
        self.whys[r.key] = why
        head.addWidget(why)
        col.addLayout(head)
        lines = runoff_words.short(r)
        if lines:
            col.addWidget(self._label(" ".join(lines)))
        if spout.get("facing_deg") is not None:
            col.addWidget(self._extension_row(r.key, spout, name))
        # Or a rain barrel at its foot (V3.86): the other half of what V3.69
        # asked for, kept for a dry week.
        offers = []
        if r.spot is not None:
            offers.append(self._offer(
                f"Add a rain garden, {r.area_m2:.0f} m²",
                f"Add the rain garden for the {name.lower()}",
                accept, self.buttons, r.key))
        if not r.barrels and r.barrel_spot is not None:
            offers.append(self._offer(
                f"Add a rain barrel, {runoff.BARREL_L:.0f} L",
                f"Add a rain barrel at the {name.lower()}",
                accept_barrel, self.barrel_buttons, r.key))
        if offers:
            col.addWidget(offers[0] if len(offers) == 1
                          else Pair(*offers, wide=330, gap=6))
        return block

    def _offer(self, words: str, name: str, add, kept: dict, key: str):
        btn = QPushButton(words)
        btn.setAccessibleName(name)
        btn.clicked.connect(lambda _c=False, k=key: add(self._main, k))
        kept[key] = btn
        return btn


def install(main, bridge=None) -> RunoffPanel:
    """The panel under the Yard tab's water rows, and a click on the map's
    dashed circle (``bridge``'s ``rain_garden_offered``)."""
    panel = RunoffPanel(main)
    main._runoff_panel = panel
    main._runoff = []
    palette = getattr(main, "yard_palette", None)
    if palette is not None and hasattr(palette, "set_water_extras"):
        palette.set_water_extras(panel)
    if bridge is not None:
        bridge.rain_garden_offered.connect(lambda key: accept(main, key))
    return panel
