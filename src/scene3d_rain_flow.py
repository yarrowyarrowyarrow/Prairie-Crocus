"""
src/scene3d_rain_flow.py — the rain moment in the 3D window (V4.15, F330;
docs/plans/V4.15-the-house-working.md): the window's part. Since V4.16 a beat
of the Flyover, not a button (docs/plans/V4.16-fewer-buttons.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md (water off a roof made
visible).

What the water does is the Water page's (``src/runoff.py`` in
``src/runoff_flow.py``'s worker, kept as ``main._runoff``); what the 3D is
handed is ``src/scene_water.py``; how the rain falls is
``html/scene3d/28e-rain.js``. This is the glue: the Flyover's shower
(:func:`play`, from ``scene3d_flyover_flow.begin`` on
``scene3d_stops.RAIN_BEAT``, once the month it falls in has been asked for;
the page waits for that month to stand, F433), the water handed over on every
scene push and whenever the Water page's traces come back, and a trace asked
for when the design has downspouts and none has been made yet.
"""

from __future__ import annotations

from src import scene_water


def has_downspouts(win) -> bool:
    """Whether the window's design has a downspout: the Flyover shows a
    shower only then (with none, there is no roof water to follow)."""
    from src import runoff
    try:
        return bool(runoff.downspouts(
            (getattr(win._main, "_project", None) or {}).get("features")))
    except Exception:                                      # noqa: BLE001
        return False


def _ask_for_trace(main) -> None:
    """Downspouts and no trace yet (the design was just opened): ask the
    Water page's worker, as an edit would."""
    from src import runoff
    if getattr(main, "_runoff", None) or getattr(main, "_runoff_job", None):
        return
    if getattr(main, "_runoff_panel", None) is None:
        return
    if runoff.downspouts((getattr(main, "_project", None) or {})
                         .get("features")):
        from src import runoff_flow
        runoff_flow.request(main)


def push(win) -> None:
    """Hand the viewer each downspout's water as the Water page has it.
    Never raises: the rain is a moment, not the scene."""
    try:
        main = win._main
        _ask_for_trace(main)
        win.viewer.set_water(scene_water.for_scene(
            getattr(main, "_runoff", None) or [],
            getattr(win, "_last_origin", None)))
    except Exception:                                      # noqa: BLE001
        pass


def play(win) -> None:
    """The Flyover reached its shower: the water as it is now, then the
    rain."""
    push(win)
    win.viewer.show_rain(True)


def traced(main) -> None:
    """The Water page's traces came back: an open 3D window takes them."""
    win = getattr(main, "_scene3d_window", None)
    if win is not None:
        push(win)
