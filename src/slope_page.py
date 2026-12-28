"""
slope_page.py — the Slope page of the Site tab (V5.13, F458; out of
``site_panel.py``, whose attributes its parts still are).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

**It opens on what a person asks of their ground**: which way the yard falls and
how much, front and back, and whether the ground beside the house falls to it
(``src/yard_slope.py`` reads it, this shows it), then the colours' own words,
then what to draw and where. Until V5.13 it opened on an elevation at a pin, read
"the current map view" though an outline was drawn, said "Max slope: 32.0%,
mean: 6.6% — Aspect: NE" of the outline's box, the neighbours' garages in it, and
had no key to its colours anywhere.

* The area is **the yard's outline** unless another is asked for, and the picture,
  the contours and the numbers are the outline's alone (``city_ground``'s
  ``only``); with no outline it is what the map shows (:func:`area`).
* How a map is drawn (its interval, its labels, its line's colour, how strong the
  colours are) is in a fold: chosen once, if ever.
* **A map already drawn follows its ticks** (F475): with the heights here it takes
  a tenth of a second, and *Water flow* ticked beside a drawn map had drawn
  nothing and said nothing until *Generate* was pressed again (:func:`_again`).
* **What was said stays with the design**: the picture is drawn anew by
  *Generate*, the words are made from the numbers kept beside it
  (:func:`show_saved`), and an undo in the same sitting has its picture back.

Free functions on the site panel or on ``main``: ``build`` makes the page,
``asked`` gives the terrain's thread what it needs of the design, ``show`` says
what came back, ``put_away`` leaves nothing of it for another design.
"""

from __future__ import annotations

import html

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDoubleSpinBox, QFormLayout, QGroupBox, QHBoxLayout,
    QLabel, QPushButton, QSlider, QVBoxLayout, QWidget,
)

from src import design_cards as dc
from src import ground_picture, ui_style, yard_slope

#: The areas a slope map can be made for, the yard's own first.
AREAS = (("My yard's outline", "boundary"),
         ("Current map view", "viewport"),
         ("Drag rectangle on map…", "draw"))

BEFORE = ("Press Generate to see which way your yard falls, how steeply, and "
          "whether the ground beside the house falls toward it.")
WHY = ("Your front yard and your back yard are each read past the house's own "
       "wall, and the ground beside it over the first 2 m.\n\n"
       "Ground settles against a wall over the years. Where it falls toward "
       "the house, soil built up to slope away from the wall and downspouts "
       "led well out are the usual mends. Go and look after a good rain: it "
       "says more than any survey.")
SOURCES = ("Heights are a city's own survey where it publishes one, else "
           "NRCan's where it has flown, else a model with heights 30 m apart, "
           "which cannot show how one yard falls. The line under the buttons "
           "says which it was.")
NOT_KEPT = "The coloured map is not kept: press Generate to draw it again."
#: Two ticks, or an arrow held down, are one map and one step to undo.
SETTLE_MS = 250


# ── The page ─────────────────────────────────────────────────────────────────

def build(panel, layout) -> None:
    """The page's parts, on ``layout``; the controls are ``panel``'s own."""
    box = panel._slope_box = QGroupBox("Which way your yard falls")
    box.setStyleSheet(ui_style.GROUP_STYLE)
    col = QVBoxLayout(box)
    col.setSpacing(6)

    top = QHBoxLayout()
    top.setSpacing(4)
    panel._slope_said = dc.text(BEFORE, "body")
    panel._slope_said.setTextFormat(Qt.TextFormat.RichText)
    top.addWidget(panel._slope_said, 1)
    top.addWidget(dc.Why("which way the yard falls", WHY), 0,
                  Qt.AlignmentFlag.AlignTop)
    col.addLayout(top)

    panel._slope_key = dc.text("", "note")
    panel._slope_key.setTextFormat(Qt.TextFormat.RichText)
    panel._slope_key.setAccessibleName("What the slope's colours mean")
    panel._slope_key.setVisible(False)
    col.addWidget(panel._slope_key)

    form = QFormLayout()
    form.setContentsMargins(0, 0, 0, 0)
    panel._auto_area_source = QComboBox()
    for words, area_key in AREAS:
        panel._auto_area_source.addItem(words, area_key)
    panel._auto_area_source.setToolTip(
        "Where to read the ground. Your yard's outline, unless you want a "
        "bigger area.")
    form.addRow("Area:", panel._auto_area_source)

    # What Generate draws, and what a drawn map shows (V5.13, F475). Each says
    # when it applies (V3.19, QF-19, R27). Disabled until a map existed, Water
    # flow, off by default, could never be asked for the first time.
    panel._slope_up, panel._slope_timer = False, None
    later = ("\nA map already drawn changes at once. Until there is one, it "
             "applies when you press Generate.")

    def tick(words: str, on: bool, tip: str) -> QCheckBox:
        box_ = QCheckBox(words)
        box_.setChecked(on)
        box_.setToolTip(tip + later)
        form.addRow(box_)
        return box_
    panel._auto_want_slope = tick(
        "Show slope colour ramp", True, "Colour the ground by how steep it is.")
    panel._auto_want_contours = tick(
        "Show contour lines", True, "Draw lines joining ground of the same "
        "height.")
    # D8 routing over the same grid (V2.13): where runoff gathers, for a swale
    # or a rain garden. Off by default: a way of looking, not a map to keep on.
    panel._auto_want_water = tick(
        "Water flow (runoff && accumulation)", False,
        "Dots where rain gathers as it runs downhill, bigger where there is "
        "more of it, and cyan where it would stand.\n"
        "Where only heights 30 m apart are to be had it shows the broad way "
        "the land drains: do not place a swale by it.")
    col.addLayout(form)

    row = QHBoxLayout()
    go = QPushButton("Generate")
    go.setToolTip("Read the heights of this area and draw it.\n"
                  "Needs your yard's pin, or an outline, first.")
    go.setStyleSheet(ui_style.BTN_PRIMARY)
    go.clicked.connect(panel._on_auto_terrain_generate)
    row.addWidget(go)
    clear = QPushButton("Clear")
    clear.setStyleSheet(ui_style.BTN_SECONDARY)
    clear.clicked.connect(panel.auto_terrain_cleared.emit)
    row.addWidget(clear)
    col.addLayout(row)

    panel._auto_status = dc.text("", "note")
    col.addWidget(panel._auto_status)
    col.addWidget(dc.Fold("How the map is drawn", _how_drawn(panel, later)))
    layout.addWidget(box)
    layout.addWidget(_at_pin(panel))
    panel._build_terrain_data_section(layout)
    layout.addStretch()


def _how_drawn(panel, later: str) -> QWidget:
    """What is chosen once, if ever."""
    body = dc.clear()
    form = QFormLayout(body)
    form.setContentsMargins(0, 0, 0, 0)
    panel._auto_interval = QDoubleSpinBox()
    panel._auto_interval.setRange(0.1, 5.0)
    panel._auto_interval.setSingleStep(0.5)
    panel._auto_interval.setValue(0.5)
    panel._auto_interval.setSuffix(" m")
    panel._auto_interval.setToolTip(
        "How much higher each contour line is than the last." + later)
    form.addRow("Interval:", panel._auto_interval)
    # No Slope grid box since V3.78 (F289, the owner's D1): the grid follows
    # the heights' source (terrain.auto_resolution_m) and the status says it.
    panel._auto_show_labels = QCheckBox("Label every 5th contour")
    panel._auto_show_labels.setChecked(True)
    panel._auto_show_labels.setToolTip(
        "Write the height on every fifth contour line." + later)
    form.addRow(panel._auto_show_labels)

    panel._auto_color_btn = QPushButton()
    panel._auto_color_btn.setAccessibleName("Contour colour")
    panel._auto_color_btn.setFixedSize(28, 28)
    panel._auto_color_btn.clicked.connect(panel._pick_auto_color)
    show_colour(panel)
    line = QHBoxLayout()
    line.addWidget(panel._auto_color_btn)
    line.addStretch()
    form.addRow("Line colour:", line)

    panel._auto_opacity_slider = QSlider(Qt.Orientation.Horizontal)
    panel._auto_opacity_slider.setRange(0, 100)
    panel._auto_opacity_slider.setValue(60)
    panel._auto_opacity_slider.setToolTip(
        "How strong the slope's colours are over the map.")
    panel._auto_opacity_slider.valueChanged.connect(
        lambda v: panel.auto_terrain_opacity.emit(v / 100.0))
    form.addRow("Ramp opacity:", panel._auto_opacity_slider)
    form.addRow(dc.text(SOURCES, "note"))
    return body


def _at_pin(panel) -> QGroupBox:
    """The ground at the pin itself."""
    box = panel._elev_box = QGroupBox("Elevation / slope (at pin)")
    box.setStyleSheet(ui_style.GROUP_STYLE)
    form = QFormLayout(box)
    panel._lbl_elev = QLabel("—")
    panel._lbl_slope = QLabel("—")
    panel._lbl_aspect = QLabel("—")
    panel._lbl_elev_src = dc.text("", "note")
    form.addRow("Elevation:", panel._lbl_elev)
    form.addRow("Slope:", panel._lbl_slope)
    form.addRow("Aspect:", panel._lbl_aspect)
    form.addRow("Source:", panel._lbl_elev_src)
    return box


def show_colour(panel) -> None:
    """The contour line's colour, on its button, and on a map already drawn."""
    if panel._slope_timer is not None:
        panel._slope_timer.start()
    panel._auto_color_btn.setStyleSheet(
        f"background: {panel._auto_color}; border: 1px solid #4a7a4a; "
        "border-radius: 4px;")


# ── Asking ───────────────────────────────────────────────────────────────────

def wanted(panel) -> dict:
    """What *Generate* asks for."""
    return {
        "area_source": panel._auto_area_source.currentData(),
        "interval_m": panel._auto_interval.value(),
        "want_contours": panel._auto_want_contours.isChecked(),
        "want_slope_overlay": panel._auto_want_slope.isChecked(),
        "want_water": panel._auto_want_water.isChecked(),
        "show_labels": panel._auto_show_labels.isChecked(),
        "color": panel._auto_color,
        "opacity": panel._auto_opacity_slider.value() / 100.0,
    }


def area(main, config: dict) -> str:
    """The area to read: the outline where there is one to read, else what the
    map shows."""
    where = config.get("area_source", "viewport")
    if where == "boundary" and not main._map_events._project_boundary_latlng():
        config["area_source"] = where = "viewport"
    return where


def asked(main, config: dict) -> dict:
    """What the terrain's thread is told of the design besides: the outline,
    the house, the street's side (``yard_slope.place_of``), and the ring to
    keep to where the yard is the area."""
    place = yard_slope.place_of(main._project)
    main._slope_area = config.get("area_source", "viewport")
    return {"yard": place,
            "only": place["ring"] if config.get("area_source") == "boundary"
            else []}


def _live(main) -> None:
    """There is a map: what is chosen on the page changes it from now on."""
    panel = main.site_panel
    panel._slope_up = True
    if panel._slope_timer is not None:
        return
    timer = panel._slope_timer = QTimer(panel)
    timer.setSingleShot(True)
    timer.setInterval(SETTLE_MS)
    timer.timeout.connect(lambda: _again(main))
    for box in (panel._auto_want_slope, panel._auto_want_contours,
                panel._auto_want_water, panel._auto_show_labels):
        box.toggled.connect(lambda _on: timer.start())
    panel._auto_interval.valueChanged.connect(lambda _v: timer.start())


def _again(main) -> None:
    """The map that is drawn, drawn as the page says now: the yard's outline
    as it is now, another area where it was."""
    panel, last = main.site_panel, getattr(main, "_slope_drawn", None)
    if not panel._slope_up or not last:
        return
    config = dict(wanted(panel),
                  area_source=getattr(main, "_slope_area", "viewport"))
    if config["area_source"] == "boundary":
        main._map_events._on_auto_terrain_requested(config)
    else:
        main._pending_terrain_config = config
        main._map_events._on_terrain_bbox_ready(dict(last["bbox"]))


# ── Saying ───────────────────────────────────────────────────────────────────

def _say(panel, said: dict | None, before: str = BEFORE) -> None:
    lines = yard_slope.sentences(said)
    toward = (said or {}).get("house") if isinstance(said, dict) else None
    warn = bool(isinstance(toward, dict) and toward.get("toward"))
    out = []
    for i, line in enumerate(lines or [before]):
        # The one line that asks for something stands out.
        colour = (' style="color:#ffcc80"'
                  if warn and line.startswith("Beside the house") else "")
        gap = "" if i == 0 else ' style="margin-top:5px"'
        out.append(f"<div{gap}><span{colour}>{html.escape(line)}</span></div>")
    panel._slope_said.setText("".join(out))
    panel._slope_said.setAccessibleName(" ".join(lines or [before]))


def _show_key(panel, said: dict | None, on: bool) -> None:
    rows = yard_slope.key(said) if on else []
    panel._slope_key.setText(" &nbsp; ".join(
        f'<span style="background-color:{r["colour"]};">&nbsp;&nbsp;&nbsp;'
        f'&nbsp;</span>&nbsp;{html.escape(r["word"])}' for r in rows))
    panel._slope_key.setToolTip("\n".join(r["label"] for r in rows))
    panel._slope_key.setVisible(bool(rows))


def show(main, result: dict, drew_water: bool) -> None:
    """What *Generate* found, in words; kept with the picture for this
    sitting's undos."""
    panel = main.site_panel
    stats = result.get("stats") or {}
    if drew_water:
        from src import water_flow
        result["water_words"] = water_flow.water_words(result)
    # A picture this map leaves out is kept for an undo to have again.
    last = getattr(main, "_slope_drawn", None) or {}
    same = last.get("bbox") and last["bbox"] == result.get("bbox")
    main._slope_drawn = dict(last if same else {},
                             **{k: v for k, v in result.items() if v})
    _live(main)
    ground_picture.choose(main, ground_picture.SLOPE)
    _say(panel, stats.get("yard"), "The heights came back. Draw your yard's "
         "outline to read which way it falls.")
    _show_key(panel, stats.get("yard"), bool(result.get("slope_png_bytes")))
    panel._auto_status.setText(yard_slope.fine_print(result))
    # The forecast's own heights may not have answered; these have.
    if stats.get("pin") and panel._lbl_elev.text() in ("Unavailable",):
        panel._on_elevation(stats["pin"])


def draw(main, result: dict, opacity: float) -> None:
    """The slope's colours on the map, with the words for the map's legend."""
    import base64
    png = result.get("slope_png_bytes")
    if not png or not result.get("slope_bbox"):
        return
    said = (result.get("stats") or {}).get("yard")
    main.map_widget.draw_slope_overlay(
        "data:image/png;base64," + base64.b64encode(png).decode("ascii"),
        result["slope_bbox"], opacity,
        [{"colour": k["colour"], "label": k["label"]}
         for k in yard_slope.key(said)])


def show_saved(main, data: dict) -> None:
    """A design drawn again from what it holds (opened, or an undo): its words,
    and its picture where this sitting drew it."""
    slope, water = data.get("slope_overlay"), data.get("water_overlay")
    panel, lines = main.site_panel, data.get("auto_contours")
    last = getattr(main, "_slope_drawn", None) or {}
    if not slope and not water and not (lines and last):
        clear(panel)
        return
    said = ((slope or {}).get("stats") or {}).get("yard")
    mine = last and (slope or water or last)["bbox"] == last.get("bbox")
    panel._slope_up = bool(mine)
    if mine:
        said = said or (last.get("stats") or {}).get("yard")
        for box, on in ((panel._auto_want_slope, bool(slope)),
                        (panel._auto_want_water, bool(water)),
                        (panel._auto_want_contours, bool(lines)
                         or panel._auto_want_contours.isChecked())):
            box.blockSignals(True)          # it says what is drawn, and asks
            box.setChecked(on)              # for nothing
            box.blockSignals(False)
        if slope:
            draw(main, last, panel._auto_opacity_slider.value() / 100.0)
        if water:
            from src import water_flow
            water_flow.draw(main, last)
        _show_key(panel, said, bool(slope))
        panel._auto_status.setText(yard_slope.fine_print(
            last if water else dict(last, water_words=[])))
    else:
        _show_key(panel, None, False)
        panel._auto_status.setText(NOT_KEPT)
    _say(panel, said)


def clear(panel) -> None:
    """Nothing read: the page as it opens."""
    panel._slope_up = False
    _say(panel, None)
    _show_key(panel, None, False)
    panel._auto_status.setText("")


def put_away(main) -> None:
    """Another design: nothing of this one's ground."""
    main._slope_drawn = None
    clear(main.site_panel)
