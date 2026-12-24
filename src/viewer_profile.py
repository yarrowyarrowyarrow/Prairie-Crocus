"""
viewer_profile.py — what the 3D view's browser may keep between launches
(V4.86, F396).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

Drawing a yard takes some thirty to fifty small programs that the graphics
driver has to compile, on Windows the slowest part of opening the 3D view. A browser
keeps the compiled ones and hands them back the next time; Qt's default
profile is "off the record", and keeps nothing once the app has closed, so
every launch compiled them all again. The 3D view has a profile of its own
here, whose folder is :data:`FOLDER` in the app's data folder: what the driver
made, and nothing a person did. (Web pages, cookies and the map's tiles are
not in it: the page is the app's own, served from this computer; the map keeps
the default profile.)

**It is only a cache, and may never be why the 3D view does not open:**

* :func:`get` gives None, and the page then uses the default profile as it
  always did, where the folder cannot be made, where another copy of the app
  is using it, and wherever :func:`install` was not called: only ``main.py``
  does that, so no test and no script writes in anyone's data folder.
* a launch that ended without :func:`release` leaves its mark
  (:data:`OPEN_MARK`), and the next starts with an empty cache: a program that
  brings the driver down is not handed back to it for ever.

Qt asks that a profile goes after its pages and before the application:
:func:`release` does both, when the application is about to quit.
"""

from __future__ import annotations

import os
import shutil
import weakref

from src.log import get_logger

_log = get_logger("viewer_profile")

#: In the app's data folder.
FOLDER = "3d-view"
#: Held while a copy of the app uses the folder.
LOCK = "in-use.lock"
#: There from the first page until the application has let the profile go.
OPEN_MARK = "open"
#: What Chromium keeps the compiled programs in.
KEPT = "GPUCache"

_app = None          # the application whose end is ours too: None, and there is no profile
_profile = None
_lock = None
_asked = False
_pages = weakref.WeakSet()


def install(app) -> None:
    """From ``main.py``: this run may keep a profile, until ``app`` quits."""
    global _app, _asked
    _app, _asked = app, False
    app.aboutToQuit.connect(release)


def folder() -> str:
    """Where it is kept. Makes nothing."""
    from src.user_paths import data_dir_path
    return str(data_dir_path() / FOLDER)


def _prepare(path: str) -> bool:
    """Take the folder for this run: False where somebody else has it, or it
    cannot be made. Empties the cache after a run that did not end well."""
    global _lock
    from PyQt6.QtCore import QLockFile
    from src.user_paths import user_data_dir
    user_data_dir()                       # (a folder of the old name is moved first)
    os.makedirs(path, exist_ok=True)
    lock = QLockFile(os.path.join(path, LOCK))
    lock.setStaleLockTime(0)              # stale when its program is gone, however long it ran
    if not lock.tryLock(0):
        return False
    _lock = lock
    mark = os.path.join(path, OPEN_MARK)
    if os.path.exists(mark):
        _log.info("the last run did not close the 3D view: its compiled "
                  "programs are made again")
        shutil.rmtree(os.path.join(path, "store", KEPT), ignore_errors=True)
    with open(mark, "w", encoding="utf-8") as f:
        f.write(str(os.getpid()))
    return True


def get():
    """The 3D view's profile, or None: use the default."""
    global _profile, _asked
    if _app is None or _asked:
        return _profile
    _asked = True
    path = folder()
    try:
        if not _prepare(path):
            _log.info("another copy of the app is using %s", path)
            return None
        from PyQt6.QtWebEngineCore import QWebEngineProfile
        from src.http_utils import user_agent
        p = QWebEngineProfile("viewer")
        p.setPersistentStoragePath(os.path.join(path, "store"))
        p.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        p.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        p.setHttpUserAgent(user_agent())
        _profile = p
    except Exception as exc:              # noqa: BLE001 - a cache is never worth a view
        _log.warning("the 3D view keeps nothing this time: %s", exc)
    return _profile


def page(cls, parent):
    """A page of class ``cls`` for ``parent``, on the kept profile where there
    is one."""
    profile = get()
    if profile is None:
        return cls(parent)
    made = cls(profile, parent)
    _pages.add(made)
    return made


def release() -> None:
    """The application is about to quit: the pages first, then the profile,
    then the folder is anyone's."""
    global _profile, _lock, _app
    from PyQt6 import sip
    for made in list(_pages):
        if not sip.isdeleted(made):
            sip.delete(made)
    _pages.clear()
    if _profile is not None and not sip.isdeleted(_profile):
        sip.delete(_profile)
    _profile, _app = None, None
    if _lock is not None:
        try:
            os.remove(os.path.join(folder(), OPEN_MARK))
        except OSError:
            pass
        _lock.unlock()
        _lock = None
