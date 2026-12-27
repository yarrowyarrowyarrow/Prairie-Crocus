"""
pdf_work.py — the printed plan's pages of work: the walk, the ground, year by
year, the upkeep, and your own notes (F415, V5.11;
docs/plans/V5.11-a-plan-to-read-outdoors.md).

Design principle P11 — see docs/DESIGN_PHILOSOPHY.md.

They were columns of 5- to 7-point type under a dark bar, the foot of the page
cutting off whatever ran past it. The words are the app's own, as they were
(``field_notes``, ``site_prep``, ``conversion_plan``, ``maintenance_calendar``);
what is new is how they are set out:

* **The ways to clear a lawn are one choice**, side by side. They had been
  numbered 1, 2 and 3, as though each came after the last.
* **The jar test is told**, with its picture. The page has said "do the jar test
  below" since F43, with nothing below.
* **Year by year is the yard from the side** (``growth_view``, in the light for
  paper) beside what each stage asks, in the words of *Design › Over time*, with
  the plants each job is about.
* **The hours are bars**, so that they can be seen to fall.
"""

from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QPainterPath, QPen

from src.pdf_sheet import (
    BODY, CARE, HEAD, HEADING, INK, NAME, RULE, SMALL, STRONG, WASH,
    Block, Paper, Type, wide, wrapped,
)

WALK = "Walk your yard"
WALK_NOTE = "Write what you notice, then enter it in Site › Notes."
GROUND = "Get the ground ready"
YEARS = "Year by year"
UPKEEP = "Looking after it"
NOTES = "Your notes"

_ASK = Type(11, True)
_GREEN = Type(9, True, HEAD)
#: What the ruling on the walk's sheet is set between (mm): narrow enough to
#: hold every question on the one sheet, wide enough for a pencil outdoors.
_RULED = (6.0, 9.6)
#: Where a numbered step's words start (mm).
_IN = 6.4


# ── The walk ────────────────────────────────────────────────────────────────

def walk(paper: Paper, rows: list) -> None:
    """The walk's questions (F32), each with a box to tick, whatever is noted
    already, and lines to write on. A sheet of its own: it goes outside."""
    paper.section(WALK, WALK_NOTE, sheet=True)
    left, gap = 7.4, 2.4
    asked = []
    for row in rows:
        asked.append((row, wrapped(row["question"], _ASK, paper.width - left),
                      wrapped(row["note"], BODY, paper.width - left)
                      if row["note"] else [],
                      3 if row["key"] == "free_text" else 2))
    fixed = sum(len(q) * _ASK.leading + len(n) * BODY.leading + gap
                for _r, q, n, _l in asked)
    ruled = sum(n for _r, _q, _n, n in asked) or 1
    pitch = max(_RULED[0], min(_RULED[1], (paper.left() - fixed) / ruled))
    p = paper.painter
    for row, question, noted, lines in asked:
        paper.need(len(question) * _ASK.leading + len(noted) * BODY.leading
                   + lines * pitch)
        if row["key"] != "free_text":
            box = QRectF(0.3, paper.y + 0.7, 4.0, 4.0)
            paper.box(box, "", HEAD, 0.4, 0.6)
            if row["checked"]:
                p.setPen(QPen(QColor(HEAD), 0.7))
                p.drawLine(box.topLeft(), box.bottomRight())
                p.drawLine(box.topRight(), box.bottomLeft())
        for how, said in ((_ASK, question), (BODY, noted)):
            for line in said:
                paper.write(left, paper.y, line, how)
                paper.y += how.leading
        for _n in range(lines):
            paper.y += pitch
            paper.line(left, paper.y, paper.width, paper.y, "#9fae9f", 0.22)
        paper.y += gap


# ── The ground ──────────────────────────────────────────────────────────────

def _jobs(steps: list) -> list:
    """The steps as ``[(what it is, [(way, step)])]``: steps whose titles start
    with the same words before a dash are ways to do one job."""
    out: list = []
    for step in steps:
        head, dash, way = step.title.partition(" — ")
        if dash and out and out[-1][0] == head:
            out[-1][1].append((way, step))
        else:
            out.append((head if dash else step.title,
                        [(way if dash else "", step)]))
    return out


def _step(title: str, step, how: Type = HEADING, mark: str = "") -> Block:
    """What to do, when, and why. ``step.detail`` keeps the two apart with two
    spaces: the doing is read, the reason is smaller."""
    block = Block(after=4.2)
    indent = _IN if mark else 0.0
    block.add(title, how, indent=indent, mark=mark)
    if step.when:
        block.add(step.when, _GREEN, indent=indent, above=0.3)
    doing, _gap, why = step.detail.partition("  ")
    block.add(doing.strip(), BODY, indent=indent, above=0.4)
    if why.strip():
        block.add(why.strip(), SMALL, indent=indent, above=0.8)
    return block


def ground(paper: Paper, prep) -> None:
    """What to do to the ground before planting (F43), and how much of it the
    app can really know (P9)."""
    paper.section(GROUND, need=95)
    facts = [prep.lawn_line]
    if prep.mulch_m3_low:
        facts.append(f"{prep.mulch_m3_low:.1f}–{prep.mulch_m3_high:.1f} m³ of "
                     "wood chip to buy")
    facts += [f"Soil: {prep.soil_line}", prep.ph_line]
    paper.flow([Block(tint=WASH).add("   ·   ".join(f for f in facts if f),
                                     STRONG)], columns=1)
    paper.y += 4.6
    rest = []
    for number, (what, ways) in enumerate(_jobs(prep.steps), 1):
        if len(ways) == 1:
            rest.append(_step(ways[0][1].title, ways[0][1], mark=str(number)))
            continue
        blocks = [_step(way, step, NAME) for way, step in ways]
        paper.need(paper.measure(blocks, len(ways)) + HEADING.leading + 2)
        title = Block().add(f"{what}: choose one way", HEADING, indent=_IN,
                            mark=str(number))
        paper.flow([title], columns=1)
        paper.y += 1.2
        paper.flow(blocks, columns=len(ways), gutter=6.0)
        paper.y += 5.0
    paper.flow(rest)
    paper.y += 4.4
    sure = Block(tint=CARE).add("How sure is this?", HEADING)
    for n, caveat in enumerate(prep.caveats):
        sure.add(caveat, BODY, above=0.6 if n == 0 else 1.6)
    paper.flow([_jar_test(), sure])


# ── The jar test ────────────────────────────────────────────────────────────
#
# A jar of soil and water is the test every extension service gives: what is
# heaviest settles first. How long each layer takes is told differently from one
# to the next (silt from one hour to four, clay from a few hours to two days), so
# no time is printed closer than *minutes*, *hours* and *the next day* (P9).

_JAR = (("water", "#dcebf2", 0.28), ("clay", "#d3a07a", 0.20),
        ("silt", "#c0a37c", 0.24), ("sand", "#e3cf9f", 0.28))
_JAR_STEPS = (
    "Half fill a clear jar with soil from the bed, from below the grass roots.",
    "Fill it up with water and a little dish soap, and shake it hard.",
    "Leave it until the next day. Sand settles in minutes, silt in a few "
    "hours, clay last. See how thick each layer is.",
)
_JAR_READ = ("Mostly sand drains fast and dries out fast. Mostly clay holds "
             "water and packs hard. A good mix of the three is loam, the easy "
             "case.")
_JAR_W, _JAR_H = 19.0, 34.0


def _jar_test() -> Block:
    """The three steps with the jar beside them, then what the layers mean."""
    steps = Block()
    for n, step in enumerate(_JAR_STEPS, 1):
        steps.add(step, BODY, indent=5.0, mark=str(n),
                  above=0.0 if n == 1 else 0.7)
    column = (Paper.ACROSS - 8.0) / 2 - 6.0 - _JAR_W - 4.0
    tall = max(_JAR_H, steps.lay(None, column)[0])

    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        steps.lay(paper, w - _JAR_W - 4.0)[1](x, y)
        _jar(paper, x + w - _JAR_W, y + 0.6)
    return (Block(tint=WASH).add("The jar test: what is your soil?", HEADING)
            .draw(tall + 1.6, draw).add(_JAR_READ, BODY))


def _jar(paper: Paper, x: float, y: float) -> None:
    """The jar the next day, each layer named on it."""
    p = paper.painter
    top, tall = y + 2.8, _JAR_H - 4.0
    glass = QPainterPath()
    glass.addRoundedRect(QRectF(x, top, _JAR_W, tall), 2.4, 2.4)
    p.save()
    p.setClipPath(glass, Qt.ClipOperation.IntersectClip)
    at, room = top + 1.8, tall - 1.8
    marks = []
    for words, colour, share in _JAR:
        p.fillRect(QRectF(x, at, _JAR_W, share * room + 0.1), QColor(colour))
        marks.append((at + share * room / 2, words))
        at += share * room
    p.restore()
    p.setPen(QPen(QColor("#7f8f86"), 0.45))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(glass)
    p.drawRoundedRect(QRectF(x + 1.8, top - 2.6, _JAR_W - 3.6, 2.6), 0.6, 0.6)
    for mid, words in marks:
        paper.middle(x + _JAR_W / 2, mid, words, SMALL._replace(ink=INK))


# ── Year by year ────────────────────────────────────────────────────────────

_SEEN = (78.0, 35.0)                    # a stage's picture (mm)
_DOTS = 5                               # the pixels it is laid out in, to a mm


def years(paper: Paper, schedule, project: dict) -> None:
    """What the yard looks like and what it asks of you, stage by stage (F17):
    the stages and the jobs of *Design › Over time*, and the plants each job is
    about."""
    from src.conversion_plan import MILESTONES, _area_str
    side = _side(paper, project)
    paper.section(YEARS, f"The yard {side.seen}, in front of a pale outline of "
                  "it full grown." if side else "", need=100)
    if schedule.has_zones:
        said = (f"Turning about {_area_str(schedule.target_m2)} of lawn into "
                "habitat")
        if schedule.converted_m2 > 0:
            said += f", {_area_str(schedule.converted_m2)} of it already begun"
        paper.para(said + ".", BODY)
        paper.y += 2.4
    seen: list = []
    if side:
        from src.growth_view import on_paper
        seen = on_paper(side, [year for year, _label in MILESTONES],
                        round(_SEEN[0] * _DOTS), round(_SEEN[1] * _DOTS))
    left = _SEEN[0] + 6.0 if seen else 0.0
    for n, stage in enumerate(schedule.stages):
        height, put = _stage(stage).lay(paper, paper.width - left)
        tall = max(height, _SEEN[1] if seen else 0.0)
        paper.need(tall)
        if seen:
            _framed(paper, QRectF(0, paper.y, *_SEEN), seen[n])
        put(left, paper.y)
        paper.y += tall + 4.6


def _side(paper: Paper, project: dict):
    """The yard from the side that shows the most of its planting, or None."""
    from src import growth_picture
    try:
        sides = growth_picture.sides_of(project)
    except Exception:                                      # noqa: BLE001
        paper.without("the pictures of the years")
        return None
    return next((s for s in sides if not s.empty), None)


def _framed(paper: Paper, rect: QRectF, pix) -> None:
    p = paper.painter
    p.drawPixmap(rect, pix, QRectF(pix.rect()))
    paper.box(rect, "", RULE, 0.25, 1.6)


def _stage(stage) -> Block:
    """A stage's years and name, then its jobs: each its sign, a few words, and
    the plants it is about beneath."""
    from src.conversion_plan import names_words
    block = Block().add(f"{stage.year_label}: {stage.stage[:1].lower()}"
                        f"{stage.stage[1:]}", HEADING)
    for job in stage.jobs:
        block.draw(0.0, _sign(job.sign)).add(job.words, BODY, indent=6.4,
                                             above=0.9)
        if job.names:
            block.add(names_words(job.names), SMALL, indent=6.4)
    return block


def _sign(key: str):
    from src import glyphs

    def draw(paper: Paper, x: float, y: float, _w: float) -> None:
        glyphs.job(paper.painter, QRectF(x, y + 0.9, 4.6, 4.6), key, HEAD)
    return draw


# ── Looking after it ────────────────────────────────────────────────────────

def upkeep(paper: Paper, cal) -> None:
    """The care calendar (F42): each band's hours, falling, and what fills them;
    the habitat features' yearly jobs; and the one instruction most often got
    backwards."""
    from src.maintenance_calendar import _MONTH_NAME
    paper.section(UPKEEP, "Hours are for the whole yard, in a year.", need=95)
    most = max((b.hours_high for b in cal.bands), default=0) or 1.0
    blocks = []
    for band in cal.bands:
        block = Block(after=4.6).add(
            band.label, HEADING, right=f"{band.hours_low:.0f}–"
            f"{band.hours_high:.0f} hours", right_how=STRONG)
        block.draw(3.4, _hours(band, most)).add(band.headline, STRONG,
                                                above=0.4)
        for task in band.tasks:                # the note is in its own box here
            block.add(task.replace(" — see the note below", ""), BODY,
                      indent=3.6, mark="•", above=0.5)
        blocks.append(block)
    care = getattr(cal, "structure_care", None) or []
    if care:
        block = Block(after=4.6).add("Every year", HEADING)
        for entry in care:
            block.add(f"{_MONTH_NAME[entry['month']]}: {entry['task']}.", BODY,
                      indent=3.6, mark="•", above=0.5)
        blocks.append(block)
    head, why = "Cut back in spring, not fall", cal.overwintering_note
    spring = Block(tint=WASH).add(head, HEADING).add(
        why.removeprefix(f"{head}.").strip(), BODY, above=0.4)
    if cal.overwintering_species:
        spring.add("In this design, documented nesting or cover: "
                   + ", ".join(cal.overwintering_species[:8]) + ".", BODY,
                   above=1.4)
    paper.flow(blocks + [spring])


def _hours(band, most: float):
    """The hours as a bar from none to ``most``: sure as far as the low figure,
    paler on to the high one."""
    def draw(paper: Paper, x: float, y: float, w: float) -> None:
        for far, ink in ((most, "#e9eee6"), (band.hours_high, "#a9cfa6"),
                         (band.hours_low, "#4f8f53")):
            paper.box(QRectF(x, y + 0.7, w * far / most, 2.0), ink)
    return draw


# ── Your notes ──────────────────────────────────────────────────────────────

def notes(paper: Paper, words: str) -> None:
    """The design's own notes, every line of them, in two columns: across the
    whole page a line of 10-point type is too long to read back from."""
    blocks: list = []
    for line in words.strip("\n").split("\n"):
        said = line.strip()
        if not said:
            if blocks:
                blocks[-1].after = 3.2
            continue
        indent = min(12.0, wide(line[:len(line) - len(line.lstrip())], BODY))
        block = Block(after=0.8)
        if said[:2] in ("• ", "- ", "* "):
            block.add(said[2:].strip(), BODY, indent=indent + 3.6, mark="•")
        else:
            block.add(said, BODY, indent=indent)
        blocks.append(block)
    paper.section(NOTES, need=min(50.0, 16 + paper.measure(blocks)))
    paper.flow(blocks)


# ── Pictures of the design ──────────────────────────────────────────────────

def picture(paper: Paper, pixmap, caption: str) -> None:
    """The 3D window's still (F69) across the page, with its caption."""
    k = paper.width / pixmap.width()
    paper.section("What it will look like",
                  need=min(paper.height - 12, pixmap.height() * k + 16))
    lines = wrapped(caption, BODY, paper.width) if caption else []
    k = min(k, (paper.left() - len(lines) * BODY.leading - 4)
            / pixmap.height())
    w, h = pixmap.width() * k, pixmap.height() * k
    paper.painter.drawPixmap(QRectF((paper.width - w) / 2, paper.y, w, h),
                             pixmap, QRectF(pixmap.rect()))
    paper.y += h + 3.0
    paper.para(caption, BODY)


def before_after(paper: Paper, panels: list, caption: str) -> None:
    """The place before, and in the years after (F76, P4), side by side, each
    picture as large as a row of them lets it be."""
    gutter = 5.0
    across = (paper.width - gutter * (len(panels) - 1)) / len(panels)
    tall = min(across * 0.75, max(p[1].height() * across / p[1].width()
                                  for p in panels))
    paper.section("Before, and in five years", need=tall + 40)
    if caption:
        paper.para(caption, BODY)
        paper.y += 2.6
    deepest = 0.0
    for n, (title, pixmap, words) in enumerate(panels):
        x = n * (across + gutter)
        k = min(across / pixmap.width(), tall / pixmap.height())
        w, h = pixmap.width() * k, pixmap.height() * k
        paper.painter.drawPixmap(
            QRectF(x + (across - w) / 2, paper.y + (tall - h) / 2, w, h),
            pixmap, QRectF(pixmap.rect()))
        height, put = Block().add(title, STRONG).add(words, SMALL).lay(
            paper, across)
        put(x, paper.y + tall + 1.6)
        deepest = max(deepest, height)
    paper.y += tall + 1.6 + deepest
