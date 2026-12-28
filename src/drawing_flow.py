"""
drawing_flow.py — the corners being drawn, as the window knows them (V5.13,
F436).

An outline, a bed, a fence and a contour are drawn corner by corner in the page
(``html/map/05i-drawing.js``), and until V5.13 the window did not know that one
was half drawn. Ctrl+Z is the window's key, so it undid the last thing
*finished*, and the wrong corner, the one the person was looking at, stayed
where it was. A yard's outline went that way in the use test, for a bed's third
corner. Now the page says how many corners are down (``MapBridge.corners_down``)
and Undo, whichever way it is asked for, takes back the last of them first. With
none down it is what it was.

A new or an opened design puts the tool down: :func:`put_down`.
"""

from __future__ import annotations

from src import map_js


def install(main) -> None:
    """Hear the page. A page loading again has none down."""
    main._corners_down = 0
    main.map_widget.bridge.corners_down.connect(lambda n: heard(main, n))
    main.map_widget.loadStarted.connect(lambda: heard(main, 0))


def heard(main, n: int) -> None:
    main._corners_down = max(0, int(n))
    main._persistence._sync_undo_actions()


def corners(main) -> int:
    """How many corners are down in what is being drawn."""
    return int(getattr(main, "_corners_down", 0) or 0)


def take_back(main) -> bool:
    """Undo, while something is being drawn: its last corner. Returns whether
    there was one. Counted here at once, and not when the page has answered:
    a second Ctrl+Z may come before that."""
    n = corners(main)
    if not n:
        return False
    main.map_widget.run_js(map_js.take_back_corner())
    heard(main, n - 1)
    return True


def put_down(main) -> None:
    """Another design is taking this one's place: the tool in hand goes with
    the old one, and its corners. (Drawing the map again, for an undo, does
    neither: somebody may be half way round a bed.)"""
    main._cancel_draw()
    main.map_widget.run_js(map_js.forget_last_design())
    main._corners_down = 0
