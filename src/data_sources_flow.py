"""
data_sources_flow.py — the "where this data came from" screen (V2.42).

Design principle P9 (uncertainty is a feature — ship ranges and confidence,
never false precision) — see docs/DESIGN_PHILOSOPHY.md.

The app's licensing and sourcing position is careful and, in the case of the
photographs, mechanically enforced — and it was written down only in
``docs/DATA_SOURCES.md``, a file referenced from code comments and reachable by
a user exactly never. The About dialog showed a version and a commit hash.

So a user had no way to answer either of the two questions they are entitled to
ask about an app that tells them what to plant: *is this real*, and *is this
yours to give me*. This dialog answers both from inside the app.

Called as a lambda from the Help menu (``src/app.py``), so it costs MainWindow
no method — the same pattern as ``feedback_flow`` and ``onboarding_flow``.
"""

from __future__ import annotations

import html

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QLabel, QScrollArea, QVBoxLayout, QWidget,
)

from src import window_place
from src.branding import APP_NAME


def _counts() -> dict:
    """Live coverage numbers, read from the database rather than hardcoded.

    A page about data honesty that quotes stale numbers would be its own
    counter-example. Degrades to an empty dict if the DB is unavailable.
    """
    try:
        from src.db.plants import get_connection            # noqa: PLC0415
        conn = get_connection()
        try:
            q = lambda sql: conn.execute(sql).fetchone()[0]  # noqa: E731
            return {
                "plants": q("SELECT COUNT(*) FROM plants"),
                "fauna": q("SELECT COUNT(*) FROM fauna"),
                "documented": q("SELECT COUNT(*) FROM plant_fauna"),
                "derived": q("SELECT COUNT(*) FROM plant_fauna_derived"),
                "photos": q("SELECT COUNT(*) FROM plants "
                            "WHERE COALESCE(image_url,'') <> ''"),
            }
        finally:
            conn.close()
    except Exception:                                        # noqa: BLE001
        return {}


def _lead_html() -> str:
    """What the window says before anything is opened (V5.28: it was 1,754
    words, a page about the build among them)."""
    c = _counts()
    said = ""
    if c:
        said = (f"<p>{c['plants']} plants and {c['fauna']:,} animals. "
                f"{c['documented']:,} links between them come from published "
                f"records, and {c['derived']:,} more are worked out from "
                "records for a plant's wider group. These are marked as "
                "such.</p>")
    return said + (
        "<p>Nothing here has been checked in your yard. Ask someone local "
        "before you eat anything, or plant near children or livestock.</p>")


def _works_html() -> str:
    from src.citations import all_sources, disclaimer, format_citation

    parts = []
    grouped: dict = {}
    unnamed = False
    for rec in all_sources():
        if (rec.get("kind") or "") == "NOT_A_WORK":
            unnamed = True
            continue
        grouped.setdefault((rec.get("covers") or "other"), []).append(rec)
    label = {"lepidoptera": "Butterflies &amp; moths", "bees": "Bees",
             "birds": "Birds", "mammals": "Mammals",
             "insects_general": "Insects", "pollination": "Pollination",
             "other": "Other"}
    for covers in sorted(grouped):
        parts.append(f"<p><b>{label.get(covers, covers.title())}</b></p><ul>")
        for rec in grouped[covers]:
            parts.append(f"<li>{format_citation(rec['key'])}</li>")
        parts.append("</ul>")
    if unnamed:
        parts.append("<p>A few links name no work, and are marked "
                     "unattributed.</p>")
    parts.append(f"<p><i>{disclaimer()}</i></p>")
    return "".join(parts)


def _services_html() -> str:
    # FN-5 (V3.31): every service the app asks, credited as each asks, and
    # what it is sent (src/services.py, which a test holds to the code).
    from src.services import SERVICES, privacy_html
    parts = [f"<p>{privacy_html()}</p><ul>"]
    for s in SERVICES:
        credit = f" <i>{html.escape(s.credit)}</i>." if s.credit else ""
        parts.append(f"<li><b>{html.escape(s.name)}</b>: "
                     f"{html.escape(s.used_for)}.{credit} Sent: "
                     f"{html.escape(s.sent)}.</li>")
    return "".join(parts) + "</ul>"


def _photos_html() -> str:
    n = _counts().get("photos")
    return ((f"<p>{n} of the plants have a photograph. " if n else "<p>")
            + "Each is Creative Commons (CC0, CC&nbsp;BY or CC&nbsp;BY-SA) "
              "and shown with its photographer's name.</p>")


#: ``(the line that opens it, its words)``, closed when the window opens.
FOLDS = (("The works cited", _works_html),
         ("Services and what they are sent", _services_html),
         ("Photographs", _photos_html))


def _body_html() -> str:
    """Everything the window holds, opened or not."""
    return _lead_html() + "".join(
        f"<h4>{title}</h4>{words()}" for title, words in FOLDS)


def _label(words: str) -> QLabel:
    body = QLabel(words)
    body.setWordWrap(True)
    body.setTextFormat(Qt.TextFormat.RichText)
    body.setTextInteractionFlags(
        Qt.TextInteractionFlag.TextBrowserInteraction)
    body.setOpenExternalLinks(True)
    body.setAlignment(Qt.AlignmentFlag.AlignTop)
    body.setContentsMargins(4, 4, 12, 4)
    return body


def show_data_sources(parent=None):
    """Open the data-provenance dialog."""
    dlg = QDialog(parent)
    dlg.setWindowTitle(f"Where {APP_NAME}'s data comes from")
    window_place.fit(dlg, 620, 480)

    holder = QWidget()
    inner = QVBoxLayout(holder)
    inner.setContentsMargins(0, 0, 0, 0)
    inner.addWidget(_label(_lead_html()))
    from src.design_cards import Fold
    for title, words in FOLDS:
        inner.addWidget(Fold(title, _label(words())))
    inner.addStretch(1)

    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setWidget(holder)

    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
    buttons.rejected.connect(dlg.reject)
    buttons.accepted.connect(dlg.accept)

    col = QVBoxLayout(dlg)
    col.addWidget(scroll)
    col.addWidget(buttons)
    dlg.exec()
