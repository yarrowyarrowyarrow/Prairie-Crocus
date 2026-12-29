"""
export_place.py — where a file a person asks for is offered to be put, what it
is called, and where one is looked for (F440, V5.13;
docs/plans/V5.13-a-use-test-and-the-rain.md).

Every save box in the app opened in the folder the program had been started
from, and called every yard's plan ``design.pdf``. On an installed app that is
the program's own folder on Windows and the top of the disk on a Mac, and
neither may be written to: the first *Print the plan* could only fail. So:

* **The folder** is the one the last such file went to, else *Documents*, else
  the person's home. Only one that is there and can be written to is offered.
* **The name** is the design's and what the file is: ``Bungalow on a lane -
  plan.pdf``. A design nobody has named gives only the second half.
* **The ending is put on** when it was left off.

A design's own file is not one of these: it goes to the saves folder
(``src/saves.py``).

The boxes that open a file had the same fault: *Open a file…* on the start
screen looked in the program's own folder. :func:`pick` looks where the last one
of its kind was found.
"""

from __future__ import annotations

import os

_KEY = "export_folder"                  # in the settings file (src/settings.py)
_FROM = "open_{}_folder"


def folder() -> str:
    """Where to offer to put it, or ``""``."""
    from PyQt6.QtCore import QStandardPaths

    from src.settings import load_config
    documents = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.DocumentsLocation)
    for path in (load_config().get(_KEY), documents, os.path.expanduser("~")):
        if _there(path, os.W_OK):
            return path
    return ""


def _there(path, how: int) -> bool:
    return (isinstance(path, str) and os.path.isdir(path)
            and os.access(path, how))


def file_name(project, what: str, ending: str) -> str:
    """``Bungalow on a lane - plan.pdf``; ``Plan.pdf`` for a design with no
    name of its own."""
    from src import design_name, saves
    name = ((project or {}).get("properties") or {}).get("project_name") or ""
    if design_name.is_placeholder(name):
        return what[:1].upper() + what[1:] + ending
    return f"{saves.slugify(name)} - {what}{ending}"


def ask(parent, title: str, name: str, filters: str, *endings: str) -> str:
    """Ask where to put a file called ``name``. Returns its path, ending in one
    of ``endings`` (the first is put on where there is none), or ``""`` when
    the box was closed."""
    from PyQt6.QtWidgets import QFileDialog
    path, _ = QFileDialog.getSaveFileName(
        parent, title, os.path.join(folder(), name), filters)
    if not path:
        return ""
    if not path.lower().endswith(tuple(endings)):
        path += endings[0]
    _remember(os.path.dirname(path))
    return path


def pick(parent, title: str, filters: str, what: str) -> str:
    """Ask for a file to open. Returns its path, or ``""`` when the box was
    closed. It opens where the last ``what`` (``design``, ``photo``) was found,
    else at a person's pictures for a photo and at :func:`folder` for the
    rest."""
    from PyQt6.QtCore import QStandardPaths
    from PyQt6.QtWidgets import QFileDialog

    from src.settings import load_config
    key = _FROM.format(what)
    pictures = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.PicturesLocation)
    places = [load_config().get(key)] + [pictures] * (what == "photo")
    path, _ = QFileDialog.getOpenFileName(
        parent, title,
        next((p for p in places if _there(p, os.R_OK)), None) or folder(),
        filters)
    if path:
        _remember(os.path.dirname(path), key)
    return path or ""


def _remember(where: str, key: str = _KEY) -> None:
    from src.settings import load_config, save_config
    config = load_config()
    if where and config.get(key) != where:
        try:
            save_config(dict(config, **{key: where}))
        except OSError:                   # a settings file that is read-only
            pass
