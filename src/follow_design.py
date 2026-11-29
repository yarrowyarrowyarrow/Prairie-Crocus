"""
follow_design.py — the windows that show the design follow it (F89, V3.08).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

The 3D preview had a *Refresh from design* button, and Growth Snapshots a
*Refresh*: change the design on the map, look at either window, and it still
showed the old one until the button was pressed. The V3.05 surface audit called
the preview's "a manual sync, the 3D form of finding 1" (a read-out that does
not follow the design), and the owner said yes to the window following edits.
Split view has followed them since V2.44 (``src/controllers/split_view.py``),
and these windows follow by the same rule:

  * every edit ends in ``_mark_modified`` (the hook split view uses), and a
    design opened or undone ends in ``_sync_planning_panel``; both call
    :func:`request_sync`;
  * an open window rebuilds once the edits pause (a drag is one rebuild, not
    one per mouse move), and a closed one pays nothing: opening it rebuilds.
"""

from __future__ import annotations

from PyQt6.QtCore import QTimer

#: After the last edit, before a rebuild. The 3D scene walks every feature and
#: re-instances every mesh, so this is longer than split view's 220 ms; a drag
#: of a plant is still one rebuild, after the mouse lets go.
DELAY_MS = 400

#: After the last edit, before the shade on the map is worked out again
#: (V3.78). The shade runs off the main thread, so this only keeps a drag of a
#: tree, or a community of eight going down, to one recompute.
SHADE_DELAY_MS = 600

#: ``(attribute on the main window, the method that rebuilds it)``.
WINDOWS = (("_scene3d_window", "follow_design"),
           ("_snapshot_window", "refresh"))


def request_sync(main) -> None:
    """The design changed: rebuild every open window once the edits pause."""
    # Share › Export names the years Growth Snapshots will draw, which follow
    # the design too (V3.19, QF-13).
    share = getattr(main, "share_panel", None)
    if share is not None and hasattr(share, "design_changed"):
        share.design_changed()
    # The line about the last plan goes with the plan (V3.29, PY-6).
    bar = getattr(main, "plan_bar", None)
    if bar is not None:
        bar.follow(getattr(main, "_project", None))
    # The map's mulch rings follow the plants (V3.76).
    if getattr(main, "map_widget", None) is not None:
        from src import mulch_rings_flow
        mulch_rings_flow.request(main)
    # Design › Overview, while it is on screen (V3.27, OV-2).
    live = getattr(main, "_overview_live", None)
    if live is not None:
        live.poke()
    # The shade on the map, while it is shown (V3.78).
    _follow_shade(main)
    for attr, method in WINDOWS:
        win = getattr(main, attr, None)
        if win is None:
            continue
        try:
            if not win.isVisible():
                continue
        except RuntimeError:                # deleted under us
            continue
        timer = getattr(win, "_follow_timer", None)
        if timer is None:
            timer = QTimer(win)
            timer.setSingleShot(True)
            timer.setInterval(DELAY_MS)
            timer.timeout.connect(
                lambda w=win, m=method: _rebuild(w, m))
            win._follow_timer = timer
        timer.start()


def settled(win) -> None:
    """``win`` rebuilt itself just now (an edit made in the 3D preview): drop
    the rebuild that edit queued."""
    timer = getattr(win, "_follow_timer", None)
    if timer is not None:
        timer.stop()


def _rebuild(win, method: str) -> None:
    """From a timer, so nothing may escape: an exception out of a Qt slot
    ends the process (the V2.38 and V2.40 aborts)."""
    from src.qt_safety import is_alive
    try:
        if is_alive(win) and win.isVisible():
            getattr(win, method)()
    except Exception:                                      # noqa: BLE001
        pass


def _follow_shade(main) -> None:
    """The shade on the map follows the design while it is shown (V3.78, the
    first part of F293). Until V3.78 a drawn area, a moved corner and a scan
    redrew it, and nothing else did: plant a tree with the shade showing and
    the map kept the shade from before (the owner, after V3.76). Every edit
    and every undo now asks for the same view again (the last request: its
    date, hour or season), once the edits pause; with no shade on screen
    nothing is worked out."""
    if not getattr(main, "_shade_overlay_active", False):
        return
    events = getattr(main, "_map_events", None)
    if events is None or not hasattr(events, "_refresh_shade_if_active"):
        return
    timer = getattr(main, "_shade_follow_timer", None)
    if timer is None:
        timer = QTimer(main if hasattr(main, "metaObject") else None)
        timer.setSingleShot(True)
        timer.setInterval(SHADE_DELAY_MS)
        timer.timeout.connect(lambda m=main: _refresh_shade(m))
        main._shade_follow_timer = timer
    timer.start()


def _refresh_shade(main) -> None:
    """From a timer, so nothing may escape. A shade still being worked out is
    let finish first: two at once could land out of order and leave the
    older shade on the map."""
    try:
        thread = getattr(main, "_shade_thread", None)
        from src.qt_safety import is_alive
        if thread is not None and is_alive(thread) and thread.isRunning():
            main._shade_follow_timer.start()
            return
        main._map_events._refresh_shade_if_active()
    except Exception:                                      # noqa: BLE001
        pass
