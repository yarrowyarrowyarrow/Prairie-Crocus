"""
src/controllers/mode.py — Drawing-mode controller.

Owns the small, self-contained ``_enter_*_mode`` methods that just flip
``MainWindow._current_mode``, push the corresponding mode call into
``MapWidget``, and update the status-bar label.

Extracted from ``src/app.py:MainWindow`` in Chunk 5 of the strengthening
roadmap. The complex mode helpers — ``_enter_plant_mode`` (plant DB
lookup + polyculture-mix recipe handling), ``_enter_polyculture_mode``
+ ``_enter_polyculture_pattern_mode`` (MapBridge signal-connect
handshake), ``_cancel_draw`` (site-pin signal disconnect), and
``_enter_site_pin_mode`` — stay on MainWindow until a follow-up PR
tackles them with the same shim pattern.

The smoke test in tests/test_app_smoke.py keeps pinning all the
``_enter_*_mode`` method names on MainWindow; the extracted ones get
shims, the others stay native.
"""

from __future__ import annotations

from src import status_line
from src.project import kind_words


class ModeController:
    """Status-bar label + simple drawing-mode toggles.

    Holds a MainWindow reference so it can read ``map_widget``,
    ``toolbar``, and the ``_sb_mode`` QLabel + mutate the
    ``_current_mode`` flag.
    """

    def __init__(self, main_window):
        self._main = main_window

    def _set_mode_label(self, text: str):
        status_line.show_mode(self._main, text)

    def _enter_boundary_mode(self):
        self._main._current_mode = 'boundary'
        self._main.map_widget.set_mode('boundary')
        self._set_mode_label(
            "Drawing an outline — click its corners; double-click or click "
            "the first corner to close it"
        )

    def _enter_measure_mode(self):
        self._main._current_mode = 'measure'
        self._main.map_widget.set_mode('measure')
        self._set_mode_label("Measure — click two points to see distance")

    def _enter_annotate_mode(self):
        self._main._current_mode = 'annotate'
        self._main.map_widget.set_mode('annotate')
        self._set_mode_label("Annotate — click map to place a note")

    def _enter_select_mode(self):
        self._main._current_mode = 'select'
        self._main.map_widget.set_mode('select')
        self._set_mode_label(
            "Select — drag a box to select; drag the selection to move it, "
            "or press Delete"
        )

    def _enter_fill_mode(self):
        self._main._current_mode = 'fill'
        self._main.map_widget.set_mode('fill')
        self._main.toolbar.reset_draw_buttons()
        self._set_mode_label(
            "Fill area — click to draw a polygon, double-click to finish; "
            "the plants scatter inside it"
        )

    def _enter_structure_mode(self, struct_def: dict):
        self._main._current_mode = 'structure'
        # Stash height for existing tree/building marks (V1.49) — the JS
        # placement callback only echoes (id, name, lat, lng, size), so the
        # shade-relevant height is remembered here and read back in
        # map_events._on_existing_feature_placed. Tree foliage rides the same
        # stash for the leaf-off winter-shade model (V2.13).
        self._main._existing_feature_height_m = struct_def.get("height_m")
        self._main._existing_feature_foliage = struct_def.get("tree_foliage")
        # A tree's kind, said on the Yard tab's Already here (V3.81, F276), and
        # whether it is one to plant (V5.21, F527: src/fruit_trees.py).
        self._main._existing_feature_kind = {
            k: struct_def[k] for k in ("tree_species", "to_plant")
            if struct_def.get(k)}
        self._main._structure_width_m = struct_def.get("width_m")     # V5.21
        self._main.map_widget.set_structure_mode(struct_def)
        self._main.toolbar.reset_draw_buttons()
        self._set_mode_label(
            f"Placing: {struct_def.get('icon', '')} {struct_def.get('name', 'Structure')} — click map, Esc to cancel"
        )

    def _enter_hedgerow_mode(self, hedge_config: dict):
        self._main._current_mode = 'hedgerow'
        # Kept for the line when it is finished (V3.45): the map's callback
        # does not echo its width, spacing or colour, and until now every
        # line was saved 1.5 m wide and green whatever the person had set.
        self._main._hedge_config = dict(hedge_config or {})
        self._main.map_widget.set_hedgerow_mode(hedge_config)
        self._main.toolbar.reset_draw_buttons()
        self._set_mode_label(
            "Drawing a line — click to add points; double-click or click the "
            "last point to finish, or click the first point to close it")

    def _enter_shape_mode(self, shape_config: dict):
        self._main._current_mode = 'shape'
        # Foliage stash for drawn tree canopies — the shape-complete callback
        # doesn't echo custom config fields (V2.13, mirrors the height stash
        # in _enter_structure_mode).
        self._main._tree_canopy_foliage = shape_config.get("tree_foliage")
        # The Yard palette's kind and options (V3.72), stored on the area when
        # it is finished; anything else draws as it always did.
        if shape_config.get("kind"):
            shape_config = dict(shape_config, kind_words=kind_words(
                {"properties": dict(shape_config,
                                    element_type="custom_shape")})
                or shape_config.get("kind_words"))
        self._main._area_config = (dict(shape_config)
                                   if shape_config.get("kind") else {})
        self._main.map_widget.set_shape_mode(shape_config)
        self._main.toolbar.reset_draw_buttons()
        self._set_mode_label(shape_mode_words(shape_config))
        if (shape_config.get("place") in ("rectangle", "circle")
                and not shape_config.get("again")):
            # The next press is on the map, and R turns it there (V3.75); not
            # while a size is being typed in the form (V5.22).
            self._main.map_widget.setFocus()


def shape_mode_words(cfg: dict) -> str:
    """What the next click does while an area is being put on the map: drawn
    corner by corner, or a rectangle or circle of the size typed (V3.75)."""
    def _m(key: str) -> str:
        return f"{float(cfg.get(key) or 0):g}"
    if cfg.get("place") == "rectangle":
        return (f"Placing a {_m('place_length_m')} × {_m('place_width_m')} m "
                "rectangle — click to put it down; R turns it; Esc to stop")
    if cfg.get("place") == "circle" and cfg.get("place_half"):
        return (f"Placing a half circle {_m('place_across_m')} m across — "
                "click to put it down; R turns it; Esc to stop")
    if cfg.get("place") == "circle":
        return (f"Placing a circle {_m('place_across_m')} m across — click to "
                "put it down; Esc to stop")
    # Named by the Yard list's own word (V5.09): *Draw a bed* said "Drawing
    # an outline", which is the yard's.
    return (f"{cfg.get('kind_words') or 'Shape'} — click its corners on the "
            "map; double-click or click the first corner to close it")
