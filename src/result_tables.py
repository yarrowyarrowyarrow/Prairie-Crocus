"""
result_tables.py — the small tables behind the Hours and Water cards' *The
numbers* (Planning's own until V5.03, F408).

A picture leads each card now, and the table it is drawn from is a fold away:
every figure in one place, for reading off, for a screen reader, and for
whoever wants the row the picture has no room for. Qt's rich text, so the
width is an attribute (Qt ignores ``width`` in a style, and the tables stopped
short of the card). A cell is markup, so a name out of a design is escaped
before it comes here (V4.32). Qt-free: strings in, a string out.
"""

from __future__ import annotations

import html

from src import picture_style as ps

#: A plant type, as a table's row names it.
TYPE_PLURAL = {
    "tree": "Trees", "shrub": "Shrubs", "wildflower": "Wildflowers",
    "herb": "Herbs", "groundcover": "Groundcovers", "grass": "Grasses",
    "sedge": "Sedges", "rush": "Rushes", "vine": "Vines", "fern": "Ferns",
    "aquatic": "Water plants", "root": "Roots and bulbs",
}
_CELL = "padding:3px 6px; white-space:nowrap;"


def plural(ptype) -> str:
    return TYPE_PLURAL.get(ptype) or html.escape(
        str(ptype).replace("_", " ").title(), quote=False)


def counted(slot: dict) -> str:
    """How many plants a type's row stands for, and how many are native."""
    n, native = slot["count"], slot["native"]
    return (f"{n:,}" + (f" <span style='color:{ps.MUTED};'>({native:,} "
                        "native)</span>" if native else ""))


def head(*cells) -> str:
    """A header row, its first cell to the left."""
    return (f"<tr style='background:{ps.EDGE}; color:{ps.HEAD};'>"
            + "".join(f"<th align='{'right' if i else 'left'}' "
                      f"style='padding:3px 6px;'>{words}</th>"
                      for i, words in enumerate(cells)) + "</tr>")


def row(label: str, *cells, strong: bool = False) -> str:
    """A row: its name to the left, its figures to the right."""
    ink = (f"color:{ps.INK}; font-weight:bold;" if strong
           else f"color:{ps.BODY};")
    return ("<tr>" + f"<td style='{ink} padding:3px 6px;'>{label}</td>"
            + "".join(f"<td align='right' style='{ink} {_CELL}'>{c}</td>"
                      for c in cells) + "</tr>")


def note(words: str, columns: int = 1) -> str:
    """A line of explanation across a table."""
    return (f"<tr><td colspan='{columns}' style='color:{ps.MUTED}; "
            f"padding:3px 6px;'>{words}</td></tr>")


def table(*rows) -> str:
    return ("<table width='100%' cellpadding='0' cellspacing='0'>"
            + "".join(rows) + "</table>")
