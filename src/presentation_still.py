"""
src/presentation_still.py — the 3D view as an image in a document (V2.33, F69).

Design principle P13 (a native planting has to be loved to survive) — see
docs/DESIGN_PHILOSOPHY.md.

A landscape designer's deliverable is not an interactive viewer; it is an image
in a document. This module holds what a picture of the 3D view has to know,
Qt-free: how large it is on paper, and the cameras a page of several pictures may
ask the viewer for. Two take pictures: *Save a picture › This view…*
(``src/scene3d_picture_flow.py``) from where the person stands, and *Before /
after…* (``src/before_after.py``) from one place at three moments.

Why P13 rather than P5. Making the design *legible* is P5 and this does that
too, but the reason it earns its place is Nassauer's: a planting nobody finds
beautiful gets removed, and the person who has to be convinced — a spouse, a
neighbour, a board, a client — is never going to open a 3D viewer. Handing them
an image is the mechanism by which the ecology survives contact with people.

(Until V5.13 it turned the docent's beats into a list of moments to choose from.
The list was never there: F485.)
"""

from __future__ import annotations

# Camera presets the viewer knows (html/scene3d/08-modes.js permaSetCameraPreset).
# The first three are the docent's own vocabulary (src/docent.py, which the
# scripting API hands out); `sidewalk` is the neighbour's-eye view (F77).
CAMERA_PRESETS = ("overview", "orbit", "walk", "sidewalk")
DEFAULT_CAMERA = "overview"

# Print sizing. A page-wide image on Letter at 300 dpi is ~2,550 px wide; the
# viewer's snapshot hook clamps to 2048 per edge and inherits a device pixel
# ratio it does not control, so the still is rendered at an explicit ratio and
# the two multiply. See src/map3d_js.py:snapshot.
PRINT_WIDTH_PX = 1600
PRINT_PIXEL_RATIO = 2          # → 3200 px on the long edge, ~300 dpi at 10.5"
PRINT_ASPECT = 16 / 10


def view_size(width: int, height: int) -> tuple:
    """How large a view of ``width`` by ``height`` is asked for: its own shape,
    :data:`PRINT_WIDTH_PX` on its longer edge."""
    width, height = max(1, int(width)), max(1, int(height))
    k = PRINT_WIDTH_PX / max(width, height)
    return round(width * k), round(height * k)


def render_request(still: dict, *, width: int = PRINT_WIDTH_PX,
                   pixel_ratio: int = PRINT_PIXEL_RATIO) -> dict:
    """What the 3D window has to be told to draw one picture of a page."""
    w = max(320, min(2048, int(width)))
    return {
        "year": still.get("year", 0),
        "month": still.get("month", 7),
        "camera": still.get("camera", DEFAULT_CAMERA),
        "width": w,
        "height": int(round(w / PRINT_ASPECT)),
        # Multiplied by the renderer's own size, so this is the lever that gets
        # a print-resolution image out of a viewport-sized capture.
        "pixel_ratio": max(1, min(4, int(pixel_ratio))),
    }
