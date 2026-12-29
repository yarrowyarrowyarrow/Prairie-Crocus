"""
qt_safety.py — work beside the window without crashing the app (V2.37) or
stopping it for good (:func:`thread_for`, V5.13), and taking a widget off its
page without it opening as a window (V5.10).

Photographs are fetched on threads of their own (`image_cache.Fetches`; the
quiz's, on Qt's pool), which signal the UI when one lands. The fetch outlives
the widget whenever the user closes a panel, switches tabs, or quits while it
is in flight — and a signal emitted on a QObject whose C++ half has already
been destroyed is a use-after-free, which shows up as a segfault with no
traceback rather than an exception anyone can catch.

Python-side `try/except` is not enough on its own: it catches the RuntimeError
PyQt raises when the *wrapper* knows the object is gone, but not the case where
C++ ownership deleted the object without Python being told. `sip.isdeleted` is
the check that actually answers "is this still there?".

Kept tiny and Qt-import-lazy so it can be used from any of the workers without
dragging Qt into a Qt-free module.
"""

from __future__ import annotations


def is_alive(obj) -> bool:
    """True if ``obj``'s underlying C++ object still exists."""
    if obj is None:
        return False
    try:
        from PyQt6 import sip
    except ImportError:                      # pragma: no cover — no PyQt6
        return True
    try:
        return not sip.isdeleted(obj)
    except (TypeError, RuntimeError):
        # Not a sip-wrapped object, or already unusable — either way, do not
        # touch it.
        return False


def emit_if_alive(owner, signal_name: str, *args) -> bool:
    """Emit ``owner.<signal_name>(*args)`` only if ``owner`` still exists.

    Returns whether the emit happened. Never raises: this is called from worker
    threads, where an escaping exception is at best a silent thread death and at
    worst a crash.
    """
    if not is_alive(owner):
        return False
    try:
        getattr(owner, signal_name).emit(*args)
        return True
    except (RuntimeError, AttributeError, TypeError):
        # The object went away between the check and the emit, which is exactly
        # the race this exists for — losing the update is the correct outcome.
        return False


_BESIDE = None


def thread_for(worker, owner):
    """A thread of ``owner``'s, not started yet, that does ``worker.run()`` and
    ends: how the window has work done beside it. Connect the worker's signals,
    and the thread's ``finished``, before ``start()``; both are let go of when
    it is over, so whoever keeps the thread asks :func:`is_alive` first.

    **The worker stays on the window's thread.** It was moved to its own
    (``moveToThread``) in fourteen places, and died there once it had
    answered. A Qt object that dies holds one of Qt's 131 locks while it tells
    whatever it was connected from; where that is a thread made in Python, and
    ``run`` a declared slot (five of the fourteen), the telling waits for
    Python's lock. The window has that one, and when it needs the same one of
    Qt's, each waits for the other and the app stands still for good (F505).
    Opening a design did it in a use test, and on a small copy it took some
    three thousand edits. Here nothing of Qt's dies beside the window, and the
    thread asks nothing of Qt but a signal's ``emit``, which lets Python's lock
    go first.

    A *Cancel* button reaches a worker at work, too: a slot of an object on
    another thread is called when that thread has time, which was when the
    download was over."""
    global _BESIDE
    if _BESIDE is None:
        from PyQt6.QtCore import QThread

        class _Beside(QThread):
            def __init__(self, worker, owner):
                super().__init__(owner)
                self.worker = worker

            def start(self):
                # Last, so that whoever else hears of the end still finds it.
                self.finished.connect(self._over)
                super().start()

            def run(self):
                self.worker.run()

            def _over(self):
                self.worker = None
                self.deleteLater()

        _BESIDE = _Beside
    return _BESIDE(worker, owner)


def put_away(widget) -> None:
    """Take ``widget`` out of the window now, and delete it when Qt can: how a
    page is emptied to be filled again.

    **Hidden first.** What a page is given Qt shows a moment later, and it does
    so even when the page has been emptied by then. With no page to be on it
    opens as a window of its own, for an instant, and takes the keyboard with
    it: a plant's page filled twice in one go opened its every line (V5.10).
    """
    widget.hide()
    widget.setParent(None)
    widget.deleteLater()


def stop_threads(owner, timeout_ms: int = 5000) -> list[str]:
    """Quit and join every ``QThread`` parented to ``owner``. Returns the names
    of any that would not stop.

    Qt's response to a ``QThread`` object being destroyed while its thread is
    still running is ``qFatal()`` — the process aborts. The window has work
    done beside it in fourteen places (:func:`thread_for`: the ground, the
    downloads, shade, a plan, the water, the scan) and until V2.38 stopped
    **none** of them on close, so quitting mid-fetch aborted instead of
    exiting. It showed up first as a test suite dying after its last test with
    "QThread: Destroyed while thread '' is still running", which is the same
    event: the window goes away, a worker is still going.

    A worker that can be cancelled is, first (V5.13): a download went on to its
    end, or to the end of the timeout, with the window waiting for it.

    **No ``terminate()``.** Killing a thread mid-statement can leave a SQLite
    write half-applied, and corrupting the user's catalogue to make an exit
    tidy is a bad trade. A worker that will not stop inside the timeout is
    reported and left alone.
    """
    if not is_alive(owner):
        return []
    try:
        from PyQt6.QtCore import QThread
    except ImportError:                      # pragma: no cover — no PyQt6
        return []
    stubborn: list[str] = []
    for thread in owner.findChildren(QThread):
        try:
            if not thread.isRunning():
                continue
            cancel = getattr(getattr(thread, "worker", None), "cancel", None)
            if cancel is not None:
                cancel()
            thread.quit()
            if not thread.wait(timeout_ms):
                stubborn.append(thread.objectName() or thread.__class__.__name__)
        except RuntimeError:
            # Already destroyed between findChildren and here — nothing to do.
            continue
    return stubborn
