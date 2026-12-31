"""
graphics_mode.py — how the 3D view gets its pictures drawn, chosen at launch
(V3.84, F267; the owner's yes to F211).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

On a computer whose graphics driver Chromium distrusts, the 3D view showed
only an error: Chromium keeps a blocklist of drivers it will not use, and with
the driver blocked WebGL is off. Chromium used to draw WebGL in software
instead (SwiftShader), but no longer does so on its own, and Qt does not ship
SwiftShader at all: measured on the installed Windows build's own files (Qt
6.11, Chromium 140), there is no ``vk_swiftshader.dll``, while ANGLE inside
``Qt6WebEngineCore.dll`` knows ``d3d11-warp``, Windows's own software
rasteriser, which every Windows computer has. In a container with no graphics
card the blocklist is what stands in the way: ``--ignore-gpu-blocklist`` alone
turns WebGL on.

These are Chromium switches, read once when the web engine starts, and they
reach the map as well as the 3D view, so the app never sets one unasked. The
person chooses on the 3D view's error screen (``html/scene3d/01-core.js``):

* :data:`AUTO` (the default): nothing added; the card where Chromium trusts
  it, no 3D where it does not;
* :data:`CARD`: *Try the graphics card anyway* (``--ignore-gpu-blocklist``):
  fast, and may draw wrongly, which is why Chromium blocked it;
* :data:`SOFTWARE`: *Draw without the graphics card (slower)*, Windows only
  (``--use-angle=d3d11-warp``, WARP): slow, and always there.

**A launch that never settles is undone** (:func:`at_launch`): a choice is
marked pending before the web engine starts and confirmed once the app has
run for :data:`SETTLE_S` seconds (:func:`confirm`); if the next launch finds
it still pending, that choice is dropped and the app starts as it used to, and
says so. So a driver that hangs or crashes the app with the blocklist ignored
costs one bad launch, not every launch after it.

Qt-free: the settings are any object with ``value`` and ``setValue`` (a
``QSettings``), so it runs before the application exists.
"""

from __future__ import annotations

import re
import sys
from typing import Optional

AUTO, CARD, SOFTWARE = "auto", "card", "software"
MODES = (AUTO, CARD, SOFTWARE)

#: The settings keys (QSettings, the app's own organisation and name).
MODE_KEY = "graphics/mode"
PENDING_KEY = "graphics/pending"
REVERTED_KEY = "graphics/reverted"
RENDERER_KEY = "graphics/renderer"

#: How long a launch must run before its choice counts as working, seconds.
SETTLE_S = 12

#: The environment variable QtWebEngine reads its Chromium switches from.
ENV = "QTWEBENGINE_CHROMIUM_FLAGS"

#: What the page sets its title to when a button asks for a mode.
TITLE_PREFIX = "prairie-crocus:graphics:"

#: The words on the error screen's buttons and in the restart question.
WORDS = {CARD: "Try the graphics card anyway",
         SOFTWARE: "Draw without the graphics card (slower)",
         AUTO: "Use the graphics card as before"}


def _windows(platform: Optional[str] = None) -> bool:
    return (platform or sys.platform).startswith("win")


def flags_for(mode: str, platform: Optional[str] = None) -> list:
    """The Chromium switches a mode adds on ``platform`` (``sys.platform``)."""
    if mode == CARD:
        return ["--ignore-gpu-blocklist"]
    if mode == SOFTWARE:
        if _windows(platform):
            # WARP is a "graphics card" to Chromium, and on its blocklist.
            return ["--use-angle=d3d11-warp", "--ignore-gpu-blocklist"]
        return ["--ignore-gpu-blocklist"]      # the system's own software GL
    return []


def choices(platform: Optional[str] = None) -> tuple:
    """The modes the error screen offers: both on Windows; elsewhere software
    is what *Try the card* already gives (Mesa's on Linux), so one."""
    return (CARD, SOFTWARE) if _windows(platform) else (CARD,)


def merged(existing: str, add: list) -> str:
    """``existing`` (a person's own ``QTWEBENGINE_CHROMIUM_FLAGS``) with
    ``add`` after it, none twice; nothing of theirs is dropped."""
    have = (existing or "").split()
    keys = {f.split("=", 1)[0] for f in have}
    out = list(have)
    for flag in add:
        if flag.split("=", 1)[0] not in keys:
            out.append(flag)
            keys.add(flag.split("=", 1)[0])
    return " ".join(out)


def is_software(renderer: str) -> bool:
    """Whether what drew the 3D view (:data:`RENDERER_KEY`) is the processor
    and no graphics card. The page's own test, word for word
    (``html/scene3d/28-adapt.js`` ``isSoftwareRenderer``;
    ``tests/test_graphics_adapt.py`` holds the two together)."""
    return bool(re.search(r"swiftshader|llvmpipe|softpipe|lavapipe|basic render|\bwarp\b|software",
                          renderer or "", re.IGNORECASE | re.ASCII))


def mode_of(settings) -> str:
    m = str(settings.value(MODE_KEY, AUTO) or AUTO)
    return m if m in MODES else AUTO


def at_launch(settings, environ, platform: Optional[str] = None) -> str:
    """Before the web engine starts: undo a choice the last launch did not
    settle with, mark this one pending, and put its switches in ``environ``.
    Returns the mode this launch runs with."""
    mode = mode_of(settings)
    pending = str(settings.value(PENDING_KEY, "") or "")
    if mode != AUTO and pending == mode:
        settings.setValue(MODE_KEY, AUTO)
        settings.setValue(REVERTED_KEY, mode)
        settings.setValue(PENDING_KEY, "")
        mode = AUTO
    elif mode != AUTO:
        settings.setValue(PENDING_KEY, mode)
    add = flags_for(mode, platform)
    if add:
        environ[ENV] = merged(environ.get(ENV, ""), add)
    return mode


def confirm(settings) -> None:
    """This launch has run long enough: its choice works."""
    settings.setValue(PENDING_KEY, "")


def take_reverted(settings) -> str:
    """The choice the last launch undid, once (``""`` when none): the 3D
    view's line says it was dropped."""
    got = str(settings.value(REVERTED_KEY, "") or "")
    if got:
        settings.setValue(REVERTED_KEY, "")
    return got


def choose(settings, mode: str) -> bool:
    """Keep ``mode`` for the next launch. Returns whether it changed."""
    if mode not in MODES or mode == mode_of(settings):
        return False
    settings.setValue(MODE_KEY, mode)
    settings.setValue(PENDING_KEY, "")
    return True


def from_title(title: str) -> Optional[str]:
    """The mode a page title asks for (``prairie-crocus:graphics:card:17``),
    or ``None`` for any other title."""
    if not (title or "").startswith(TITLE_PREFIX):
        return None
    mode = title[len(TITLE_PREFIX):].split(":", 1)[0]
    return mode if mode in MODES else None


def restart_words(mode: str) -> str:
    """The question before the restart a new mode needs."""
    from src.branding import APP_NAME
    lead = {CARD: "the graphics card, even though its driver is on "
                  "Chromium's list of drivers it will not use. It may draw "
                  "wrongly; if it will not start, it goes back on its own",
            SOFTWARE: "Windows's own software drawing instead of the "
                      "graphics card. It always works, slowly",
            AUTO: "the graphics card as it did before"}[mode]
    return (f"{APP_NAME} starts again to draw the 3D view with {lead}.\n\n"
            "Restart now? You'll be asked to save any unsaved changes first.")
