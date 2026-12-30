"""
pdf_planting_plan.py — the printed plan's *What to buy*: a card for every kind,
with its photograph, how many and what they may cost; the total; what of it is
poisonous; and where to buy it (F40, F415).

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

It is the sheet a person takes to the nursery. Until V5.11 it was a table of
six columns in 5-point type, then the same plants a second time in a paragraph
by phase. The cards stand in the order they are planted, a heading to each
phase saying when and in what form they are sold, so the list is told once. A
card says what a nursery needs: the plant's face, its two names, how many, how
far apart and the price. Its number is the one on the beds' drawings.

A long list goes on to another sheet (V5.05): it had stopped at the foot of the
first, and the example park printed 75 of its 106 kinds and no total.
"""

from __future__ import annotations

from collections import Counter

from PyQt6.QtCore import QRectF

from src import pdf_photos
from src.pdf_sheet import (
    BODY, CARE, HEAD, HEADING, INK, LATIN, NAME, SMALL, STRONG, WASH, Block,
    Paper, Type, fitted, folded, whole, wide,
)
from src.planting_spacing import spacing_words

TITLE = "What to buy"
AMOUNT = Type(13, True)
TOTAL = Type(13, True, HEAD)
OTHER = Type(9)                          # a second name, in brackets
_PHOTO_W, _PHOTO_H, _GAP = 22.8, 15.2, 2.5

#: ``planting_plan.PHASES`` in the order the plants go in: what each is called
#: here, the first by what is in it. The words after are the plants' own
#: (:func:`_when`).
_CALLED = ("First: {woody}", "Next: flowers and grasses",
           "Last: plants that spread to fill the gaps")
_WOODY = (("tree", "trees"), ("shrub", "shrubs"), ("vine", "vines"))
_SOLD = {"container": "Sold in pots.",
         "plug or seed": "Sold as small plants (plugs) or seed.",
         "bulb / tuber": "Sold as bulbs or tubers."}


_APART = "   ·   "


def total_lines(plan, site_config=None) -> list:
    """The planting plan page's total (V3.78, F287), the text plan's own
    figures (``render_plan_text``): the parts that are there, then the total
    and what a cost range is. The V3.69 review found the page never added its
    lines up."""
    from src.sourcing import format_cost as fc
    from src.planting_plan import price_words
    parts = ([f"Plants {fc(plan.plants_low, plan.plants_high)}"]
             if plan.items else [])
    if plan.struct_high > 0:             # a door already there costs nothing
        parts.append(f"Structures {fc(plan.struct_low, plan.struct_high)}")
    if plan.mulch_high > 0:
        parts.append(f"Mulch {fc(plan.mulch_low, plan.mulch_high)}")
    if plan.gravel.rows:                                   # V5.22 (F534)
        parts.append(f"Gravel {fc(plan.gravel.low, plan.gravel.high)}")
    words = price_words(site_config, plan)
    return [_APART.join(parts),
            f"Estimated total: {fc(plan.grand_low, plan.grand_high)}",
            words[:1].upper() + words[1:] + "."]


def _most(words) -> str:
    """The one most of them say, the first of equals."""
    return Counter(words).most_common(1)[0][0]


def _when(items) -> str:
    """When a phase's plants go in and how they are sold, from most of them."""
    window = _most(it.planting_window for it in items)
    if window.startswith(("Spring", "Late")):              # not "May"
        window = window[0].lower() + window[1:]
    sold = _SOLD.get(_most(it.form for it in items), "")
    return f"Plant in {window}. {sold}".strip()


def _named(name: str, room: float) -> list:
    """A plant's name on its card, ``[(line, how it is written)]``: what it is
    called, and a second name in brackets beneath it, smaller."""
    head, bracket, other = name.partition(" (")
    out = [(line, NAME) for line in folded(head, NAME, room)]
    if bracket:
        out.append((fitted("(" + other, OTHER, room), OTHER))
    return out


# ── A card ──────────────────────────────────────────────────────────────────

def _facts(it, items) -> str:
    """A card's last line: how far apart, and whatever is not so of the rest of
    its phase."""
    said = [f"{spacing_words(it.spacing_m)} apart"] if it.spacing_m else []
    if it.planting_window != _most(i.planting_window for i in items):
        said.append(_plant_when(it.planting_window))
    if it.form != _most(i.form for i in items):
        said.append({"container": "in pots",
                     "plug or seed": "plugs or seed"}.get(it.form, it.form))
    if it.source_bucket == "cultivated":
        said.append("at a garden centre")
    return ", ".join(said)


def _plant_when(window: str) -> str:
    """``planting_plan.planting_window``'s words, short enough for a card."""
    _before, about, rest = window.partition("(about ")
    if about:
        return f"plant after about {rest.split(')')[0]}"
    if window.startswith("Spring"):
        return "plant in spring or early fall"
    return f"plant in {window}"


def _card(paper: Paper, it, number: int, row: dict, items, width: float,
          printed: list) -> Block:
    from src.pdf_places import number_mark
    from src.sourcing import format_cost
    left = _PHOTO_W + 3.0
    many, price = f"×{it.qty}", format_cost(it.ext_low, it.ext_high)
    side = max(wide(many, AMOUNT), wide(price, SMALL)) + 2.5
    room = width - left - side
    name = _named(it.common_name, room)
    latin = fitted(it.scientific_name, LATIN, room if len(name) == 1
                   else width - left)
    facts = folded(_facts(it, items), SMALL, width - left)
    tall = max(_PHOTO_H, sum(how.leading for _line, how in name)
               + LATIN.leading + len(facts) * SMALL.leading - 1.0)

    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        if pdf_photos.draw(paper, QRectF(x, y, _PHOTO_W, _PHOTO_H), row):
            printed.append((number, row))
        number_mark(paper, x + 3.6, y + 3.5, number,
                    row.get("_colour") or "#66bb6a")
        at = y - 0.6
        for line, how in name:
            paper.write(x + left, at, line, how)
            at += how.leading
        paper.write(x + left, at, latin, LATIN)
        at += LATIN.leading
        for line in facts:
            paper.write(x + left, at, line, SMALL)
            at += SMALL.leading
        paper.write(x + w - wide(many, AMOUNT), y - 1.0, many, AMOUNT)
        paper.write(x + w - wide(price, SMALL), y + 4.9, price,
                    SMALL._replace(ink=INK))
    return Block(after=_GAP).draw(tall, draw)


# ── The section ─────────────────────────────────────────────────────────────

def draw(paper: Paper, plan, *, site_config=None, sources=None,
         heading: str = "Where to buy", colours=None) -> list:
    """The whole list, from the top of a sheet of its own. ``sources`` is
    ``planting_plan.sources_near``'s; ``colours`` the colour each plant is drawn
    in on the beds, by id. Returns ``[(number, row)]`` of the photographs
    printed, for their credits at the document's end."""
    from src.photo_tiles import plant_rows
    from src.planting_plan import PHASES
    many, kinds = plan.total_plants, plan.species_count
    paper.section(TITLE, f"{many:,} plant{'' if many == 1 else 's'} of {kinds} "
                  f"kind{'' if kinds == 1 else 's'}" if many else "", sheet=True)
    rows = plant_rows(it.plant_id for it in plan.items)
    numbers = {it.plant_id: n for n, it in enumerate(plan.items, 1)}
    printed: list = []
    width = (paper.width - 8.0) / 2
    for (phase, _season), called in zip(PHASES, _CALLED):
        items = plan.items_by_phase(phase)
        if not items:
            continue
        paper.need(30)
        paper.write(0, paper.y, called.format(woody=_woody(items)), HEADING)
        paper.y += HEADING.leading
        paper.para(_when(items), SMALL._replace(ink=INK))
        paper.y += 2.4
        cards = []
        for it in items:
            row = dict(rows.get(it.plant_id) or {})
            row["_colour"] = (colours or {}).get(it.plant_id) or ""
            cards.append(_card(paper, it, numbers[it.plant_id], row, items,
                               width, printed))
        paper.flow(cards)
        paper.y += 4.5
    if plan.gravel.rows or plan.chips.rows:
        paper.flow([_landscape_yard(plan)], columns=1)
        paper.y += 2.0
    boxes = [_total(plan, site_config)] + _poison(plan)
    paper.flow(boxes, columns=len(boxes))
    paper.y += 5.5
    if plan.items or plan.structures_detail:   # no nursery sells a path (V5.22)
        _sources(paper, sources, heading)
    return printed


def _landscape_yard(plan) -> Block:
    """What is bought by the load: the gravel, the road crush under it, the
    wood chips and what it costs to bring (V5.22, F534), with what it is for,
    so that a person can check the amounts."""
    from src import loose_ground
    from src.sourcing import format_cost
    block = Block(after=4.0).add("From a landscape yard", HEADING)
    block.add(loose_ground.what_for(plan.ground), SMALL._replace(ink=INK),
              above=0.2)
    for words, cost in loose_ground.to_buy(plan.gravel, plan.chips):
        block.add(words, BODY, right=format_cost(*cost), right_how=STRONG,
                  above=0.6)
    if plan.gravel.rows:
        block.add(loose_ground.NOT_COUNTED, SMALL, above=0.6)
    return block


def _woody(items: list) -> str:
    """"trees, shrubs and vines", of the ones among ``items``."""
    types = {(it.plant_type or "").strip().lower() for it in items}
    there = [words for kind, words in _WOODY if kind in types]
    if len(there) < 2:
        return there[0] if there else "trees and shrubs"
    return f"{', '.join(there[:-1])} and {there[-1]}"


#: Beside the heading of where to buy, and its columns.
STOCK = "Stock is seasonal and often grown to order: check before you go."
_SHOPS = 3


def _total(plan, site_config) -> Block:
    parts, total, words = total_lines(plan, site_config)
    block = Block(tint=WASH, after=4.0).add(total, TOTAL)
    if parts:
        block.add(_APART.join(whole(p) for p in parts.split(_APART)), BODY,
                  above=0.6)
    return block.add(words, SMALL, above=0.4)


def _poison(plan) -> list:
    """What the plan holds that is recorded as poisonous (V5.05, F410), beside
    the total. Nothing when none of it is rated."""
    from src import poison_words
    said = poison_words.lines(it.plant_id for it in plan.items)
    if not said:
        return []
    block = Block(tint=CARE, after=4.0).add("Poisonous plants", HEADING)
    for line in said:
        block.add(line, BODY, above=0.5)
    return [block]


def _sources(paper: Paper, sources, heading: str) -> None:
    """Where to buy: the same directory list the order file reads (EDF-1), all
    of it on one page."""
    from src.planting_plan import NO_PIN_SOURCES
    blocks = []
    for name, reach, url in sources or ():
        block = Block(after=2.4).add(name, STRONG)
        if reach:
            block.add(reach, SMALL._replace(ink=INK))
        if url:
            block.add(url, SMALL)
        blocks.append(block)
    paper.need(HEADING.leading + 0.8 + max(
        12.0, paper.measure(blocks, _SHOPS, 6.0)))
    paper.write(0, paper.y, heading, HEADING)
    if blocks and wide(heading, HEADING) + wide(STOCK, SMALL) + 6 < paper.width:
        paper.write(paper.width - wide(STOCK, SMALL), paper.y + 0.9, STOCK,
                    SMALL)
    paper.y += HEADING.leading + 0.8
    if blocks:
        paper.flow(blocks, _SHOPS, 6.0)
    else:
        paper.para(NO_PIN_SOURCES, BODY)
