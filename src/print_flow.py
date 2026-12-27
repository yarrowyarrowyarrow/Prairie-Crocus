"""
print_flow.py — *File › Print the Plan (PDF)…*: asks where, gets the photographs
the plan is to show, writes it and says how long it is (F415, V5.11;
docs/plans/V5.11-a-plan-to-read-outdoors.md).

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

The shopping list shows each plant to buy, and a person's first plan is made
before most of its plants have ever been on their screen. So what this computer
lacks is fetched first:

* **Only what will be printed**: the light copy of each kind of plant in the
  design and of the first page's three animals, a few at a time, so that
  stopping sends for no more. The privacy words say iNaturalist's photo store
  sees which photographs a person is shown, and that stays so.
* **It never waits long**: a small box counts them in and offers *Print without
  them*; where the first few do not come there is no connection to wait for;
  and :data:`MOST_S` seconds is the end of it. A plant without its photograph
  is printed with its drawn flower.

``pdf_export`` reads only what is on this computer. The map's picture is taken
while the save box is up (``map_furniture_flow.offline_notice_held``); the
document uses it only for a design with nothing on it to draw.
"""

from __future__ import annotations

import os

from PyQt6.QtCore import QEventLoop, QObject, Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import QApplication, QFileDialog, QProgressDialog

#: Longest wait for the photographs (seconds), and how many must fail, with none
#: come, before the connection is taken to be down.
MOST_S, DOWN = 15, 4
WITHOUT = "Print without them"


def print_plan(main) -> None:
    from src import image_cache, map_furniture_flow, plain_messages
    with map_furniture_flow.offline_notice_held(main):
        path, _ = QFileDialog.getSaveFileName(
            main, "Save the plan as a PDF", "design.pdf",
            "PDF Files (*.pdf);;All Files (*)")
        pixmap = main.map_widget.grab() if path else None
    if not path:
        return
    if not path.lower().endswith(".pdf"):
        path += ".pdf"
    try:
        from src.pdf_export import export_pdf
        from src.yard_kinds import structure_defs
        placed = [dict(p) for p in main._placed_plants]
        seen = _overview(main._project)
        wanted = missing(placed, seen)
        if wanted:
            get(main, wanted)
        # The 3D window's still and its before and after (F69, F76), where it
        # has made them: the viewer answers later than this can wait.
        still, still_caption = getattr(main, "_presentation_still", (None, ""))
        panels, caption = getattr(main, "_before_after", (None, ""))
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            paper = export_pdf(
                path, main._project, placed, structure_defs(main._project),
                main.planning_panel.get_notes(), pixmap, still_pixmap=still,
                still_caption=still_caption, before_after=panels,
                before_after_caption=caption, seen=seen)
        finally:
            QApplication.restoreOverrideCursor()
        without = sum(1 for t in wanted
                      if not image_cache.get_cached_image(t.url))
        main.statusBar().showMessage(done_words(path, paper, without), 9000)
        lacking = list(getattr(paper, "lacking", None) or ())
    except Exception:                                      # noqa: BLE001
        plain_messages.tell_export_failed(main, os.path.basename(path))
        return
    if lacking:
        plain_messages.tell_printed_without(main, os.path.basename(path),
                                            lacking)


def done_words(path: str, paper, without: int = 0) -> str:
    """"Open plan.pdf to print the plan: 11 pages"."""
    pages = getattr(paper, "page", 0)
    words = f"Open {path} to print the plan"
    if pages:
        words += f": {pages} page{'' if pages == 1 else 's'}"
    if without == 1:
        words += ". 1 photograph could not be fetched: a drawing stands in"
    elif without:
        words += (f". {without} photographs could not be fetched: drawings "
                  "stand in")
    return words


def _overview(project: dict):
    """The Overview's items, worked out once for the photographs and the page;
    ``None`` leaves them to the page, which can do without them."""
    from src.yard_overview_items import overview
    try:
        return overview(project)
    except Exception:                                      # noqa: BLE001
        return None


def missing(placed_plants: list, seen) -> list:
    """The photographs the plan will show that are not on this computer, as
    ``photo_tiles.Tile``s with the light copy's address."""
    from src import image_cache, pdf_cover
    from src import photo_tiles as pt
    ids = {p.get("plant_id") for p in placed_plants}
    tiles = [pt.plant_tile(row) for row in pt.plant_rows(ids).values()]
    tiles += [pt.animal_tile(row) for row in pdf_cover.animals(seen or [])]
    return [t._replace(url=pt.light(t.url)) for t in tiles
            if t.url and not image_cache.get_cached_image(t.url)
            and not image_cache.get_cached_image(pt.light(t.url))]


class _Word(QObject):
    """Brings a photograph's arrival from the thread that fetched it."""
    came = pyqtSignal(bool)


def get(parent, tiles: list, *, most_s: float = MOST_S) -> None:
    """Fetch ``tiles`` while a box counts them in, for as long as it is worth
    waiting."""
    from src.image_cache import fetches
    from src.qt_safety import emit_if_alive
    word, loop, waiting = _Word(), QEventLoop(), list(tiles)
    counts = {True: 0, False: 0}
    box = QProgressDialog(
        f"Getting {len(tiles)} photograph{'' if len(tiles) == 1 else 's'} for "
        "the plan…", WITHOUT, 0, len(tiles), parent)
    box.setWindowTitle("Print the plan")
    box.setWindowModality(Qt.WindowModality.WindowModal)
    box.setMinimumDuration(0)
    box.setAutoClose(False)
    box.setAutoReset(False)

    def ask() -> None:
        tile = waiting.pop(0)
        fetches.ask(tile.url, tile.attribution, tile.licence,
                    lambda path: emit_if_alive(word, "came", bool(path)))

    def came(there: bool) -> None:
        counts[there] += 1
        box.setValue(sum(counts.values()))
        if (sum(counts.values()) >= len(tiles)
                or (counts[False] >= DOWN and not counts[True])):
            loop.quit()
        elif waiting:
            ask()

    word.came.connect(came, Qt.ConnectionType.QueuedConnection)
    box.canceled.connect(loop.quit)
    QTimer.singleShot(int(most_s * 1000), loop.quit)
    box.setValue(0)
    for _n in range(min(fetches.AT_ONCE, len(waiting))):
        ask()
    loop.exec()
    waiting.clear()
    word.came.disconnect(came)
    box.canceled.disconnect(loop.quit)
    box.close()
    box.deleteLater()
