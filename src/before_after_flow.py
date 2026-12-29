"""
before_after_flow.py — capturing the three panels (F76, V2.56).

Design principle P13 (a native planting has to be loved to survive) — see
docs/DESIGN_PHILOSOPHY.md.

The Qt-free half is :mod:`src.before_after`: which panels, which years, which
camera, what to caption them. This is the half that needs the viewer — set the
scene to each panel's moment, wait for a frame, capture it, move on — and it
lives outside ``scene3d_window``, which is large enough, for it is ~90 lines of
asynchronous chaining.

**Why it is a chain rather than three calls.** For one picture the sliders have to
re-push the scene and the camera preset has to land in the viewer before the
renderer is asked for a frame. Three panels is that, three times, each waiting on
the last.

Two safeguards, both taken from ``sprite_gallery_window``, which solved this
first for its contact sheet:

* **A run token.** A second export started while the first is in flight would
  otherwise interleave — two runs pushing scenes at one viewer and filling one
  result list. Every callback checks the token and a stale run returns.
* **Waiting for the models.** Baked GLB archetypes load asynchronously and
  rebuild the scene when they arrive. Capture before that and you get the
  procedural fallback — *which looks like a finished answer and is not the one
  the app draws.* Bounded retries, then go with what is there, because a
  slightly wrong picture beats a export that silently never finishes.
"""

from __future__ import annotations

from typing import Callable, Optional

#: Milliseconds between setting a panel's moment and asking for its frame: the
#: scene push and the camera preset both have to land.
SETTLE_MS = 450

#: The hour they are all taken at, the one the window opens at: whoever pressed
#: it at night had a page of three dark yards.
HOUR = 15

#: How long to wait for the baked models, in 100 ms ticks, before giving up and
#: rendering whatever geometry is loaded.
MODEL_TRIES = 60


def on_before_after(win) -> None:
    """Take the three pictures and hand them to the main window.

    Stored on the main window rather than written to a file: the page belongs in
    the PDF beside the planting plan and the buy list, and ``export_pdf`` is
    synchronous while this capture is a chain of callbacks — the same reason the
    picture of a view is passed in rather than rendered during export.

    **It says what it does where one is looking, and gives back what it took**
    (V5.13, F485). The view goes to the street and through the years for it,
    twenty seconds of that without a graphics card. Until V5.13 it stayed there,
    in the fifth summer, whatever one had been looking at, and the only word of
    it all was in the main window's status bar, behind this window. From Share,
    which opens the window, it waits until the yard has come up, as the saved
    view does.
    """
    from src import before_after as ba
    from src import scene3d_doors_flow as doors_flow
    from src import scene3d_picture_flow as picture_flow
    doors_flow.back_to_look(win)           # Share may find a walk, or the Flyover
    panels = ba.panel_specs(win._main._project)
    picture_flow.when_it_stands(win, lambda: _take(win, panels))


def _take(win, panels: list) -> None:
    from src import scene3d_flyover_flow as flyover_flow
    from src.before_after import page_caption
    from src.scene3d_edit_flow import _say
    home = flyover_flow._moment(win)
    win._ba_btn.setEnabled(False)
    win.viewer.set_camera_preset("here")

    def _this_one(panel_id, taken, of):
        title = next(p["title"] for p in panels if p.get("id") == panel_id)
        _say(win, f"Picture {taken + 1} of {of}: {title[:1].lower()}"
                  f"{title[1:]}, from the street.")

    def _done(captured):
        win._ba_btn.setEnabled(True)
        win.viewer.set_camera_preset("back")
        flyover_flow.give_back(win, home)
        # Fewer than two panels is not a comparison, so it is a failure rather
        # than a thinner page.
        if len(captured) < 2:
            _say(win, "The pictures could not be taken. Try again when the "
                      "view has come up.")
            return
        win._main._before_after = (captured, page_caption(panels))
        _say(win, f"{len(captured)} pictures ready. The plan you print next "
                  "will have them, side by side.")

    capture_panels(win, panels, _done, on_progress=_this_one)


def _later(ms: int, fn) -> None:
    """Run ``fn`` after ``ms`` milliseconds.

    Indirected through one function so a test can drive the whole chain
    synchronously by replacing it. That is not a convenience: driving this chain
    with a real Qt event loop means calling ``processEvents`` mid-suite, and
    with the full test suite's modules imported that **segfaults** — verified
    with ``-X faulthandler``, which put the abort inside the test's own pump.
    The sequencing is what has bugs in it; the one-line ``QTimer.singleShot``
    below is not, and it is not worth crashing the suite to assert.
    """
    from PyQt6.QtCore import QTimer
    QTimer.singleShot(ms, fn)


def pixmap_from_data_url(url):
    """``QPixmap`` from a ``data:image/...;base64,...`` URL, or ``None``.

    An unloaded viewer returns ``''``, so this has to degrade to None rather
    than raise in the middle of a three-panel chain.
    """
    import base64

    from PyQt6.QtGui import QPixmap

    if not url or "," not in url:
        return None
    try:
        raw = base64.b64decode(url.split(",", 1)[1])
    except Exception:                                      # noqa: BLE001
        return None
    pix = QPixmap()
    return pix if pix.loadFromData(raw) else None


def capture_panels(win, panels: list, on_done: Callable,
                   *, on_progress: Optional[Callable] = None) -> int:
    """Render every render-panel in ``panels``, then call ``on_done``.

    ``on_done`` receives ``[(title, pixmap, caption), …]`` in panel order, with
    any panel that failed to render dropped — so a caller gets a short list
    rather than a list with holes in it. Returns the run token.

    Photo panels need no viewer and are decoded up front.
    """
    win._ba_run = getattr(win, "_ba_run", 0) + 1
    run = win._ba_run
    results: dict = {}

    from src.before_after import (
        KIND_PHOTO, render_requests, without_photo,
    )

    # Photo panels need no viewer — decode them up front. A photo that will not
    # decode falls back to the first-summer render **in place**, rather than
    # being dropped: losing the before-panel would leave a two-panel page with
    # no before, which is the whole argument gone, and silently.
    for i, p in enumerate(list(panels)):
        if p.get("kind") != KIND_PHOTO:
            continue
        pix = pixmap_from_data_url(p.get("image"))
        if pix is not None:
            results[p.get("id")] = pix
        else:
            # Match the camera the rest of the page uses, or the fallback
            # renders from a different viewpoint and stops being a comparison.
            cam = next((q.get("camera") for q in panels
                        if q.get("kind") != KIND_PHOTO and q.get("camera")),
                       None)
            without_photo(panels, cam) if cam else without_photo(panels)

    queue = list(render_requests(panels))
    if not queue:
        _finish(win, run, panels, results, on_done)
        return run
    _wait_for_models(win, run, 0, queue, panels, results, on_done, on_progress)
    return run


def _stale(win, run: int) -> bool:
    return getattr(win, "_ba_run", 0) != run


def _wait_for_models(win, run, tries, queue, panels, results, on_done,
                     on_progress):
    if _stale(win, run):
        return
    if tries > MODEL_TRIES:
        _render_next(win, run, queue, panels, results, on_done, on_progress)
        return

    def got(ready):
        if _stale(win, run):
            return
        if ready:
            _render_next(win, run, queue, panels, results, on_done, on_progress)
        else:
            _later(100, lambda: _wait_for_models(
                win, run, tries + 1, queue, panels, results, on_done,
                on_progress))

    try:
        win.viewer.models_ready(got)
    except Exception:                                      # noqa: BLE001
        _render_next(win, run, queue, panels, results, on_done, on_progress)


def _render_next(win, run, queue, panels, results, on_done, on_progress):
    """Set the next panel's moment, let it land, capture it, recurse."""
    if _stale(win, run):
        return
    if not queue:
        _finish(win, run, panels, results, on_done)
        return

    panel_id, req = queue.pop(0)
    if on_progress is not None:
        on_progress(panel_id, len(results), len(panels))

    for widget, value in ((win._year, req["year"]),
                          (win._month, req.get("month", 7)),
                          (win._hour, HOUR)):
        widget.blockSignals(True)
        widget.setValue(value)
        widget.blockSignals(False)
    win._update_labels()
    win._push_scene(now=True)
    win.viewer.set_camera_preset(req["camera"])

    def _capture():
        if _stale(win, run):
            return

        def _done(url):
            if _stale(win, run):
                return
            pix = pixmap_from_data_url(url)
            if pix is not None:
                results[panel_id] = pix
            _later(0, lambda: _render_next(
                win, run, queue, panels, results, on_done, on_progress))

        win.viewer.set_camera_preset(req["camera"])    # a hand may have moved it
        win.viewer.snapshot(_done, px=req["width"], height=req["height"],
                            pixel_ratio=req["pixel_ratio"],
                            mime="image/png", quality=1.0)

    _later(SETTLE_MS, _capture)


def _finish(win, run, panels, results, on_done):
    if _stale(win, run):
        return
    out = [(p.get("title", ""), results[p["id"]], p.get("caption", ""))
           for p in panels if p.get("id") in results]
    on_done(out)
