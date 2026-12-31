"""
src/machine_memory.py — how much memory this computer has (V4.88, F397).

The 3D preview keeps what it has made for the months and years either side for
as long as there is room (``html/scene3d/28g-ahead.js``, ``aheadMayKeep``), and
the window the scenes it was made from (``scene3d_make_flow.KEPT_BYTES``). How
much room there is, a page is not told: a browser says 8 gigabytes for 8 and for
everything that is more, and a month of a large garden is half a gigabyte of
photographs. So the app reads it from the system and says it in the address of
its own page (``map3d_widget.memory_query``), which the app serves to itself.
It goes nowhere else.

No Qt, no network, nothing started: one question to the system, asked once.
"""

from __future__ import annotations

import ctypes
import os
import sys
from functools import lru_cache
from typing import Optional


class _Status(ctypes.Structure):
    """What Windows fills in (``MEMORYSTATUSEX``)."""

    _fields_ = [("dwLength", ctypes.c_uint32), ("dwMemoryLoad", ctypes.c_uint32),
                *((name, ctypes.c_uint64) for name in (
                    "ullTotalPhys", "ullAvailPhys", "ullTotalPageFile", "ullAvailPageFile",
                    "ullTotalVirtual", "ullAvailVirtual", "ullAvailExtendedVirtual"))]


def _on_windows(kernel32) -> int:
    status = _Status()
    status.dwLength = ctypes.sizeof(_Status)
    return int(status.ullTotalPhys) if kernel32.GlobalMemoryStatusEx(ctypes.byref(status)) else 0


@lru_cache(maxsize=1)
def gigabytes() -> Optional[float]:
    """The machine's memory, in gigabytes of 2³⁰; ``None`` where the system
    does not say. (One sold as 16 says a little less.)"""
    try:
        if sys.platform == "win32":
            size = _on_windows(ctypes.windll.kernel32)
        else:
            size = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    except (AttributeError, OSError, ValueError):
        return None
    return size / 2 ** 30 if size > 2 ** 20 else None        # (-1 is "I do not know", for each of the two)


def at_least(sold_as: float) -> bool:
    """Whether it is a machine sold as having that many gigabytes, or more. One
    that does not say has not."""
    has = gigabytes()
    return has is not None and has >= 0.875 * sold_as
