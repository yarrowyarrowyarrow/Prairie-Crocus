"""
picture_style.py — the colours and sizes the Design tab's pictures share
(F408, V5.03; docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

One place, so a flower is the same pink on the year's chart, down the Planted
list and on a card's edge, and so the colours can be checked once:

* **Colour follows the thing.** Flowers, fruit and what a person can harvest
  have one colour each wherever they are drawn; so have leaf cover and water.
  What is drawn together is told apart by somebody with red-green colour
  blindness too, and every mark stands 3:1 on the card's own green:
  ``tests/test_pictures.py`` measures both. (Bare ground was a tan first, and
  beside the leaves it was the same colour to them.)
* **Words are never in a data colour.** A figure is :data:`INK`, a caption
  :data:`MUTED`; the mark beside them carries the colour.
* **A status is a word** (*Looks good*, *Worth a look*, *To plan for*): its
  colour is only beside it.

Qt-free.
"""

from __future__ import annotations

#: The panel, the card on it, the card's edge, and the empty part of a bar.
PANEL = "#1e2a1e"
CARD = "#1e2e1e"
EDGE = "#2e4a2e"
WELL = "#2c422e"
#: A card the pointer is on, and the one chosen.
HOVER = "#253a26"
CHOSEN = "#2b442c"

#: Text: a figure or a heading, a sentence, a caption, a section's name.
INK = "#e8f5e9"
BODY = "#c8e6c9"
MUTED = "#a5bfa8"
HEAD = "#a5d6a7"
#: A link, and the keyboard's ring.
LINK = "#ffe082"

#: What is drawn, by what it is.
FLOWER = "#e24d8b"
FRUIT = "#d28e05"
HARVEST = "#338ced"
LEAF = "#57a85c"
WATER = "#338ced"
#: Snow on the year's rain (V5.13): white, and softer than the figures over it.
SNOW = "#cfe2f1"
HOURS = "#b0a45a"
#: Ground nothing will cover, and what a hose does not reach.
BARE = "#9b683c"
FAR = "#637a66"

#: A status's colour, always beside its word.
STATUS = {"good": "#a5d6a7", "look": "#ffcc80", "plan": "#b0bec5"}

#: The app's least text size (px), a sentence's, a title's, a page's one
#: large number.
SMALL, TEXT, TITLE, HERO = 12, 13, 14, 40

MONTH_INITIALS = ("J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D")


def mix(over: str, under: str, share: float) -> str:
    """``over`` laid on ``under`` at ``share`` (0 to 1), as one colour."""
    def parts(c):
        c = c.lstrip("#")
        return [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    a, b = parts(over), parts(under)
    return "#" + "".join(f"{round(x * share + y * (1 - share)):02x}"
                         for x, y in zip(a, b))
