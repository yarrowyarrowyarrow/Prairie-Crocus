"""
tests package — and the suite's offline guard (V2.38).

Measured: a full run made **771 live internet requests**.

    api.open-meteo.com                     465   llm_design._zone_context
                                                 fetching a real elevation grid
    inaturalist-open-data.s3.amazonaws.com 306   analysis_panel's photo warmer
                                                 downloading plant photographs
    archive-api.open-meteo.com               5   climate history

Not one test needed any of them. Every caller already degrades gracefully when
offline — that is the whole offline-first design — so the downloads bought
nothing and cost a slow, flaky suite that depends on somebody else's uptime and
burns a public API's quota on every run. A user running the suite on Windows
started getting ``HTTP 429 Too Many Requests`` back from Open-Meteo, which is
how this was found.

So the suite is offline by default. Anything reaching past the machine raises
``URLError``, which is exactly the shape of "no network" the app is written to
survive, so the code under test takes the same path a real offline user does.

**Still allowed**, because they are not the internet:

  * ``file://`` — several tests serve fixtures from a temp file this way
  * ``localhost`` / ``127.0.0.1`` — ``test_web_assets`` starts its own server

Set ``SITEANDPATTERN_ALLOW_NETWORK=1`` to lift the guard for a run, e.g. when
deliberately testing a fetcher against the real endpoint. Nothing in the suite
needs it today.

This lives in ``tests/__init__.py`` because ``unittest discover`` imports the
package before any test module, and there is no pytest conftest to hang it on.
"""

import os
import shutil
import sys
import tempfile
import urllib.error
import urllib.request

_ALLOWED_HOSTS = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}


def _install_offline_guard() -> None:
    if os.environ.get("SITEANDPATTERN_ALLOW_NETWORK") == "1":
        return

    real_urlopen = urllib.request.urlopen

    def guarded(url, *args, **kwargs):
        full = url.full_url if hasattr(url, "full_url") else str(url)
        if full.startswith("file:"):
            return real_urlopen(url, *args, **kwargs)
        host = ""
        if "//" in full:
            host = full.split("//", 1)[1].split("/", 1)[0].split("@")[-1]
        if host.split(":")[0] in _ALLOWED_HOSTS:
            return real_urlopen(url, *args, **kwargs)
        raise urllib.error.URLError(
            f"offline: the test suite does not reach the network "
            f"({host or full!r}). Stub the fetcher, or set "
            f"SITEANDPATTERN_ALLOW_NETWORK=1 if you really mean it.")

    urllib.request.urlopen = guarded


def _chromium_without_the_graphics_card() -> None:
    """The suite's QtWebEngine draws without the graphics card (V3.90).

    On the owner's Windows PC a whole run died in ``test_app_smoke``, which
    shows the window to walk every tab: Chromium lost its Direct3D 11 context
    and took the Python process with it, with no summary printed. QtWebEngine
    runs Chromium's GPU thread inside the process, so a driver fault there is
    the test process's fault. CI and the containers never saw it because they
    have no graphics card to lose. ``--disable-gpu`` makes every machine draw
    the way they do. ``test_undo_redo`` had set it for itself since V2.40.

    As root on Linux, Chromium's sandbox will not start (CLAUDE.md, "Running
    tests"), so ``--no-sandbox`` is added there too rather than left for every
    person to remember. Flags already set are kept. The app itself sets no
    Chromium switch unasked (``src/graphics_mode.py``): this is the suite's.
    """
    flags = os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "").split()
    wanted = ["--disable-gpu"]
    if sys.platform.startswith("linux") and getattr(os, "geteuid", lambda: 1)() == 0:
        wanted.append("--no-sandbox")
    flags += [f for f in wanted if f not in flags]
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = " ".join(flags)


def _a_folder_of_its_own() -> str:
    """The app's data folder, for this test process alone (V3.90).

    The suite redirected the plant database and nothing else, so on the owner's
    PC the tests read the app's real data folder (``%APPDATA%\\Site & Pattern``):
    the elevation the app had cached around Edmonton gave Plan My Yard site data
    that no other machine has, and ``test_why_here`` failed there and nowhere
    else. That folder also holds the person's saved designs and the recovery
    copy of their unsaved work, which no test should be able to touch.
    ``src/user_paths.py`` builds it on ``APPDATA`` on Windows and
    ``XDG_DATA_HOME`` on Linux; both now point here. (macOS keeps
    ``~/Library/Application Support``, which no variable moves.)"""
    folder = tempfile.mkdtemp(prefix="prairie_crocus_tests_")
    data = os.path.join(folder, "data")
    os.makedirs(data)
    if os.name == "nt":
        import site
        # A Python a test starts still finds packages installed with --user,
        # which Windows keeps under APPDATA as well.
        os.environ.setdefault("PYTHONUSERBASE", site.getuserbase())
        os.environ["APPDATA"] = data
    else:
        os.environ["XDG_DATA_HOME"] = data
    return folder


def _settings_of_its_own(folder: str) -> None:
    """QSettings in files in that folder, the same on every system (V3.90).

    On Windows the app's settings are the registry, and a QSettings made with
    no organisation name, as every test's is, can neither save nor read there:
    ``test_doors_taps_and_mulch`` ticked the mulch box and read it back
    unticked, on the owner's PC only. As INI files in a folder of the process's
    own they behave as they always did on Linux, start empty, and are shared
    with no other test process running beside it."""
    try:
        from PyQt6.QtCore import QSettings
    except ImportError:
        return
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    for scope in (QSettings.Scope.UserScope, QSettings.Scope.SystemScope):
        QSettings.setPath(QSettings.Format.IniFormat, scope,
                          os.path.join(folder, "settings"))


#: The fonts the suite's Qt draws in on Windows: Segoe UI, which the app's
#: style asks for first and Windows draws it in, else Arial.
_WINDOWS_FONTS = (("segoeui.ttf", "segoeuib.ttf", "segoeuii.ttf", "segoeuiz.ttf"),
                  ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"))


def _fonts_for_qt_on_windows(env=os.environ, on_windows: bool = os.name == "nt",
                             windows_fonts: str = None, temp: str = None) -> None:
    """Give Qt's offscreen platform fonts on Windows (V3.90).

    Offscreen, which the suite runs Qt on, reads fonts on Windows from Qt's own
    ``lib/fonts`` folder, which PyQt6 does not ship ("QFontDatabase: Cannot find
    font directory"), and with none it draws every character as a box a whole
    em wide. On the owner's PC the window measured 1898 px where it is 1366,
    "Place Wild Bergamot on the map" read "Place Wi… on the map", and twenty
    tests of what fits failed there and nowhere else; with no fonts here they
    fail with the same numbers. ``QT_QPA_FONTDIR`` is where that platform looks
    instead: a folder holding copies of Segoe UI, made once and shared, since
    a family that is not there falls back to the first font that is. A run
    that set ``QT_QPA_FONTDIR`` itself is left as it is."""
    if not on_windows or env.get("QT_QPA_FONTDIR"):
        return
    windows = windows_fonts or os.path.join(env.get("WINDIR", r"C:\Windows"),
                                            "Fonts")
    for names in _WINDOWS_FONTS:
        found = [n for n in names if os.path.isfile(os.path.join(windows, n))]
        if found:
            break
    else:
        return
    folder = os.path.join(temp or tempfile.gettempdir(),
                          "prairie_crocus_test_fonts")
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        return
    for name in found:
        target = os.path.join(folder, name)
        if os.path.isfile(target):
            continue
        # Copied under a name of this process's own, then moved into place, so
        # eight processes starting at once never read half a font. The move
        # fails when another process has just put the font there and its Qt
        # has it open, which is as good.
        part = f"{target}.{os.getpid()}.part"
        try:
            shutil.copyfile(os.path.join(windows, name), part)
            os.replace(part, target)
        except OSError:
            if os.path.exists(part):
                try:
                    os.remove(part)
                except OSError:
                    pass
            if not os.path.isfile(target):
                return
    env["QT_QPA_FONTDIR"] = folder


_install_offline_guard()
_chromium_without_the_graphics_card()
_fonts_for_qt_on_windows()
_settings_of_its_own(_a_folder_of_its_own())
