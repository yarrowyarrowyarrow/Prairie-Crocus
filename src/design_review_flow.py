"""
design_review_flow.py — On This Design ↔ map/tab cross-link glue (V2.13).

Free functions taking ``main`` (the MainWindow), mirroring wind_shadow_flow /
site_photo_flow: MainWindow is at its method ceiling
(tests/test_architecture_guard.py), so the review-tab behaviours live here
and app.py wires panel signals through thin lambdas.

Everything routes through existing pipelines: species selection uses the map's
unified selection model, removal goes selection → deleteSelected() so the JS
bridge's batch-removal path (store update + undo) runs exactly as it does for
a marquee + Delete.
"""

from __future__ import annotations

from typing import Optional

# Fallback half-size (degrees, ~5 m) so a single-plant "zoom to" still frames
# something sensible instead of a zero-area box.
_MIN_PAD_DEG = 0.00005


def _bounds(records) -> Optional[tuple]:
    """(south, west, north, east) over record lat/lng, padded to non-zero."""
    lats = [r["lat"] for r in records if r.get("lat") is not None]
    lngs = [r["lng"] for r in records if r.get("lng") is not None]
    if not lats or not lngs:
        return None
    south, north = min(lats), max(lats)
    west, east = min(lngs), max(lngs)
    if north - south < _MIN_PAD_DEG:
        south -= _MIN_PAD_DEG
        north += _MIN_PAD_DEG
    if east - west < _MIN_PAD_DEG:
        west -= _MIN_PAD_DEG
        east += _MIN_PAD_DEG
    return south, west, north, east


def _species_records(main, plant_id: int) -> list:
    """The design's plants of the kind a row stands for. One the catalogue has
    lost goes by a number below nought (``design_plants.told_apart``)."""
    from src.design_plants import kind_of
    return kind_of(main._placed_plants, plant_id)


def _pick(main, plant_id: int) -> None:
    """Pick one kind on the map, where every plant the catalogue has lost is
    number 0: one of those kinds by its name (V5.48, F430). *Remove all* on
    three Black-eyed Susans had taken two tufts of Sheep Fescue too."""
    if plant_id < 0:
        names = {r["common_name"] for r in _species_records(main, plant_id)}
        main.map_widget.select_plants_by_species(0, sorted(names))
    else:
        main.map_widget.select_plants_by_species(plant_id)


def focus_species(main, plant_id: int) -> None:
    """Click a species row: light its markers up and frame them on the map."""
    recs = _species_records(main, plant_id)
    if not recs:
        return
    _pick(main, plant_id)
    b = _bounds(recs)
    if b:
        main.map_widget.fit_bounds(*b)
    name = recs[0].get("common_name") or f"plant #{plant_id}"
    main.statusBar().showMessage(
        f"{name}: {len(recs)} on the map, selected (Delete removes them; "
        "Esc / map click clears)", 4000)
    # And its page, so the list leads to what the plant is (V3.55, the owner:
    # "clicking the individual plant ... brought to the read out").
    open_plant(main, plant_id)


def open_plant(main, plant_id: int) -> None:
    """The plant's page over the map, as a click on it there opens it, from a
    name on Design › Through the year or a row on Planted (V3.55). Not while
    placing, when the plant list is a palette and no page opens (V2.99)."""
    from src.placement_bar_flow import PLACING_MODES
    fly = getattr(main, "species_flyout", None)
    if fly is None or getattr(main, "_current_mode", "none") in PLACING_MODES:
        return
    placed = sum(1 for p in getattr(main, "_placed_plants", []) or []
                 if p.get("plant_id") == plant_id)
    fly.show_plant({"id": int(plant_id)}, placed=placed)


def select_species(main, plant_id: int) -> None:
    """Context-menu 'Select on map' — selection only, no zoom."""
    _pick(main, plant_id)


def remove_species(main, plant_id: int) -> None:
    """Context-menu 'Remove all …' with confirmation. Deletion runs through
    the map's normal selection→delete pipeline so the store and undo stack
    see exactly the same events as a manual marquee + Delete."""
    from PyQt6.QtWidgets import QMessageBox
    from src.pictures import plain           # a name from a file is words (V4.32)
    recs = _species_records(main, plant_id)
    if not recs:
        return
    name = recs[0].get("common_name") or f"plant #{plant_id}"
    n = len(recs)
    resp = QMessageBox.question(
        main, "Remove plants", plain(
            f"Remove all {n} {name} plants from the design? (Undo puts them back.)"
            if n > 1 else
            f"Remove the {name} from the design? (Undo puts it back.)"),
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No)
    if resp != QMessageBox.StandardButton.Yes:
        return
    _pick(main, plant_id)
    main.map_widget.delete_selected()


def show_in_library(main, plant_id: int) -> None:
    """Context-menu 'Show in Plant Library' — jump to Placement › Plants with
    the species name in the search box."""
    try:
        from src.db.plants import get_plant
        plant = get_plant(plant_id) or {}
    except Exception:  # noqa: BLE001
        plant = {}
    name = plant.get("common_name") or ""
    from src.keyboard_help import show_panel
    show_panel(main.plant_panel)
    if name:
        main.plant_panel._search_box.setText(name)


def substitute_species(main, plant_id: int) -> None:
    """Context-menu 'Find a substitute…' — the nursery is out (F91).

    A dialog rather than a panel block, because this is a question asked at a
    moment ("can I swap this?") and answered once, not a standing readout. The
    trade is shown in full: every line says what the swap keeps *and* what it
    costs, because a substitution list that only sells the alternative is
    asking to be trusted on a judgement it has not shown.
    """
    from PyQt6.QtWidgets import QMessageBox

    from src import substitution

    try:
        from src.db.plants import get_plant
        original = get_plant(plant_id) or {}
    except Exception:      # noqa: BLE001
        original = {}
    name = original.get("common_name") or "this plant"

    try:
        lines = substitution.swap_lines(plant_id, limit=5)
    except Exception:      # noqa: BLE001
        lines = []

    box = QMessageBox(main)
    box.setWindowTitle(f"Substitutes for {name}")
    if lines:
        box.setText(f"<b>If you cannot get {name}:</b>")
        box.setInformativeText("\n\n".join(f"• {ln}" for ln in lines))
    else:
        # Say which of the two reasons it is. "No substitutes" reads as a
        # verdict on the plant; usually it is a gap in what we know.
        box.setText(f"<b>No ecological substitute found for {name}.</b>")
        box.setInformativeText(
            "Nothing in the catalogue shares its layer, its site conditions "
            "and enough of the wildlife it supports. That can mean the plant "
            "is genuinely irreplaceable here, or simply that too little is "
            "recorded about what it supports to compare it with anything.")
    box.exec()


def focus_community(main, name: str) -> None:
    """Click a community row: frame every placed member of that community."""
    recs = [r for r in (main._placed_plants or [])
            if (r.get("polyculture_name") or "").strip() == name]
    b = _bounds(recs)
    if b:
        main.map_widget.fit_bounds(*b)
        main.statusBar().showMessage(
            f"{name}: {len(recs)} plants framed on the map", 3000)


def browse_communities(main, eco_keys) -> None:
    """Site tab's ecoregion cross-link → open the Plant Community Library
    pre-filtered to communities of the detected ecoregion(s).

    Takes a list since V2.38 (a boundary site is in more than one); a bare
    string is still accepted, because the signal carried one until then.
    """
    if isinstance(eco_keys, str):
        eco_keys = [eco_keys] if eco_keys else []
    from src.keyboard_help import show_panel
    show_panel(main.polyculture_panel)
    main.polyculture_panel.set_habitat_filter(list(eco_keys or []))
