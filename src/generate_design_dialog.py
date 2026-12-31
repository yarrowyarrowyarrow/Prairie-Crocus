"""
generate_design_dialog.py — the Plan My Yard dialog (PY-1, PY-9, V3.28;
docs/homeowner/07-plan-my-yard.md §4.2-§4.3, §4.7).

It opens whatever the state of the design and says first what is missing,
with a button that does it: no pin, nothing outlined, or a pin outside the two
provinces (:func:`state_for`). Ready, it asks four plain questions: front or
back yard (V3.29, PY-7), where in it the plants go (new beds laid for them,
since V5.29, F567; the beds there are; or the yard outline), how full (by
cover once grown: *Fill it now*, 70%, or *Over two or three summers*, 40%;
:mod:`src.plan_cover`), what it must do (the must-haves, worded as the data
supports them) and an optional budget. The goals a beginner should not have to
pick (native here, food for pollinators) are applied without a box. With the
Advanced tools on it adds the rest: the densities as cover targets, the other
goals, the wildlife picker and *Match to site conditions*.

**A yard with no bed is offered new ones** (``new_beds``, a
:class:`src.bed_preview.Offer`), ticked until a person says otherwise: laid
here, so that their size and price are said before they are seen, and shown on
the map by the button (:mod:`src.bed_preview_flow`), where they are kept or not.

The class keeps its old name, which the controller and tests import. The AI
wording, the brief only the AI read, and *Build without AI* went in V3.22
(RM-3). Structure mirrors :mod:`src.preferences_dialog`.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QButtonGroup, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFrame,
    QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QPushButton, QRadioButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget,
)

from src.design_goals import GOALS, LOCAL_KEY
from src.plan_cover import COVER_TARGETS, SHORT_BY, estimate, plants_for
from src.poison_words import CHECK_FIRST

TITLE = "Plan my yard"

#: The states of §4.2, in the order they are asked about.
NEEDS_PIN, OUTSIDE, NEEDS_OUTLINE, READY = "pin", "outside", "outline", "ready"

#: §4.2's first line for each state that is not ready (OUTSIDE says the
#: region's message instead).
FIRST_LINES = {
    NEEDS_PIN: "Find your yard first, so the plan can use your soil and sun.",
    NEEDS_OUTLINE: ("Outline where you want to plant: your whole yard, or "
                    "just the beds."),
}

#: The buttons that do what is missing: ``(label, target)``, the target in
#: :func:`src.yard_overview_flow.run_action`'s words.
NEXT_STEPS = {
    NEEDS_PIN: (("Find my yard", "site"),),
    NEEDS_OUTLINE: (("Outline my yard", "draw"),
                    ("Draw a bed", "draw:bed")),
}

#: What the map lacks (V5.13): ``(words, button, target, the answers to *Where*
#: it is said of)``. Both were found by planning yards in the app. With no house
#: drawn a plan plants through where it stands, and lays its beds there (F567);
#: with no bed, a plan for anywhere in the outline stands its plants in the
#: lawn, where in the 3D view they read as weeds, and with one the same plants
#: are a garden. Said, never insisted on: a front lawn outlined by itself has no
#: house in it. Who takes the Water page's advice first has a rain garden and no
#: bed, and it takes what stands wet and dry, and nothing else (F508).
NOT_DRAWN = {
    "house": ("Your house is not drawn. If it is inside the outline, draw it "
              "first, or plants go where it stands.",
              "Draw my house", "draw:building=house", ("new", "yard")),
    "beds": ("No bed is drawn, so the plants would stand in your lawn, where "
             "they can look like weeds. In a bed they look like a garden.",
             "Draw a bed", "draw:bed", ("yard",)),
    "bed beside the rain garden": (
        "No bed is drawn beside the rain garden, so the other plants would "
        "stand in your lawn, where they can look like weeds. In a bed they "
        "look like a garden.", "Draw a bed", "draw:bed", ("yard",)),
}

#: What :meth:`exec` returns when a next-step button closed the dialog.
NEXT_STEP = 2

#: The goal whose plan has a price of its own (``plan_cover.FOOD_COSTS``).
FOOD = "food_producing"
#: The must-haves (§4.3, decision Y6): ``(goal key, words)``. The words say
#: what the data supports: most plants have no toxicity record, so a box
#: leaves out plants *known* to be poisonous and promises nothing more.
LEAVE_OUT = "Leave out plants known to"
#: What stands beside each box under :data:`LEAVE_OUT`, said once (V5.28).
_LEFT_OUT = {"well_behaved": "spread", "pet_friendly": "poison pets",
             "kid_friendly": "poison people"}
MUST_HAVES = (
    ("well_behaved", "Leave out plants known to spread"),
    ("low_cost", "Easy to buy around {place}"),
    ("pet_friendly", "Leave out plants known to be poisonous to pets"),
    ("kid_friendly", "Leave out plants known to be poisonous to people"),
    (FOOD, "Food for people: berries and fruit"),
)
_MUST_TIPS = {
    "well_behaved": ("By their roots or by heavy seeding. Plants with no "
                     "record are kept."),
    "pet_friendly": ("Cats and dogs. Most plants have no record either way, "
                     "so this does not promise the rest are safe."),
    # Every plan leaves out what is rated highly poisonous (F410, V5.05).
    "kid_friendly": ("Thorny plants go too. Every plan leaves out the most "
                     "poisonous. Most plants have no record either way, so "
                     "this does not promise the rest are safe."),
    # F447 (V5.13).
    "food_producing": ("Plants with fruit, berries or nuts people eat come "
                       "first. The flowers between them are for the bees, not "
                       f"for eating. {CHECK_FIRST}"),
}

#: How full (§4.3, decision Y3): ``(key, density for the main pass)``. The
#: cover each aims for is :data:`src.plan_cover.COVER_TARGETS`'s.
FULLNESS = (("now", "balanced"), ("summers", "balanced"))
#: What the Advanced tools add (§4.7): the densities as cover targets.
ADVANCED_FULLNESS = (("sparse", "sparse"), ("balanced", "balanced"))


#: Front or back (§4.3, Y2): ``(key, label, what it means)``.
YARDS = (
    ("front", "Front yard",
     "Seen from the street: a neat edge, and shorter plants along it."),
    ("back", "Back yard",
     "Room for a wilder look, a brush pile and a bee hotel."),
)
#: The street sides, in the compass order ``frontage`` uses.
STREET_SIDES = ("north", "north-east", "east", "south-east", "south",
                "south-west", "west", "north-west")


def state_for(*, has_pin: bool, has_area: bool, outside: bool) -> str:
    """Which of §4.2's states the design is in."""
    if not has_pin:
        return NEEDS_PIN
    if outside:
        return OUTSIDE
    if not has_area:
        return NEEDS_OUTLINE
    return READY


def must_have_words(place: str = "") -> list:
    """``[(key, words)]``, the place named where the pin is in a region."""
    out = []
    for key, words in MUST_HAVES:
        if "{place}" in words:
            words = (words.format(place=place) if place
                     else "Easy to buy")
        out.append((key, words))
    return out


def fullness_words(key: str, ground, food: bool = False) -> str:
    """A How-full choice with its estimate (§4.3): "Fill it now: about 230
    plants, about $2,100–$4,100". A plan of berries (``food``) said "up to"
    until V5.13, when flowers began to fill the ground they leave (F447), and
    has a price of its own since V5.25 (F551)."""
    est = estimate(ground, COVER_TARGETS[key], food)
    n = f"about {est['plants']:,} plant{'s' if est['plants'] != 1 else ''}"
    cost = f"about ${est['low']:,}–${est['high']:,}"
    if key == "now":
        return f"Fill it now: {n}, {cost}"
    if key == "summers":
        return f"Over two or three summers: {n} now, mulch between"
    share = f"{COVER_TARGETS[key]:.0%}"
    name = "Sparse" if key == "sparse" else "Balanced"
    return f"{name}: {share} covered once grown, {n}"


def ceiling_words(key: str, ground) -> str:
    """What the choice comes to on ground one plan cannot fill (F411, V5.05),
    or ``""`` on ground it can. The app had promised to fill any yard, at a
    price for plants no plan would hold. That a bed says where they go is
    :data:`NOT_DRAWN`'s to say, above (V5.13)."""
    reach = estimate(ground, COVER_TARGETS[key])["cover"]
    if COVER_TARGETS[key] - reach < SHORT_BY:
        return ""
    return (f"The most one plan holds: about {round(reach, 1):.0%} of this "
            "ground once grown.")


def budget_words(key: str, ground, budget: float | None,
                 food: bool = False) -> str:
    """What a budget buys of the choice ticked (F466, V5.13), or ``""`` with
    none, or one that buys it all: said here, so a plan of eight plants for
    $100 surprises nobody."""
    n = plants_for(ground, COVER_TARGETS[key], budget, food)
    if not n:
        return ""
    whole = estimate(ground, COVER_TARGETS[key])["plants"]
    return f"Your ${budget:,.0f} buys about {n:,} of the {whole:,} plants."


def new_beds_budget_words(beds, budget: float) -> str:
    """:func:`budget_words` of new beds the budget made smaller
    (``bed_preview.Preview.cut``): it buys all that goes in them."""
    return f"Your ${budget:,.0f} fills {_area_words(beds.m2)} of bed."


def _area_words(m2: float) -> str:
    from src.yard_overview import about_m2
    return about_m2(m2) if m2 > 0 else "size not known"


def new_beds_words(beds) -> str:
    """The choice of new beds, with what would be laid
    (``bed_preview.Preview``)."""
    n, size = len(beds.beds), _area_words(beds.m2)
    return (f"In new beds, laid out for me ({n} beds, {size})" if n != 1
            else f"In a new bed, laid out for me ({size})")


class GenerateDesignDialog(QDialog):
    """Plan My Yard: what is missing, else four questions and one button."""

    def __init__(self, *, has_boundary: bool, has_pin: bool,
                 preselected: list | None = None,
                 fauna_options: list | None = None,
                 last_plan: int = 0,
                 goals: list | None = None,
                 coverage: str = "", outside: bool = False,
                 coverage_warns: bool = False,
                 areas: dict | None = None, place: str = "",
                 advanced: bool = False,
                 setting: str = "front", street_side: str = "south",
                 mulch_rings: bool = False, fullness: str = "now",
                 new_beds=None, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(TITLE)
        self.setMinimumWidth(520)
        areas = dict(areas or {})
        self._areas = areas
        self._advanced = bool(advanced)
        self._preselected = set(preselected or [])
        self._goals = [g for g in (goals or GOALS) if g.backed]
        self._offer = new_beds              # bed_preview.Offer, or None
        self._last_plan = int(last_plan)
        self._said: set = set()             # what a person has answered
        self._settling = False
        self._add_check: QCheckBox | None = None
        self._ok: QPushButton | None = None         # with it, all are here
        self._budget: QSpinBox | None = None
        self._fauna_list: QListWidget | None = None
        self._fauna_find: QLineEdit | None = None
        self._match_site_check: QCheckBox | None = None
        self._where: dict = {}
        self._full: dict = {}
        self._ceiling: dict = {}
        self._buys: QLabel | None = None
        self._musts: dict = {}
        self._yard: dict = {}
        self._street: QComboBox | None = None
        self._more: dict = {}
        self._mulch_start = bool(mulch_rings)
        self._full_start = fullness
        self._mulch_check: QCheckBox | None = None
        self.next_step = ""
        self.state = state_for(
            has_pin=has_pin, outside=outside,
            has_area=bool(has_boundary or areas.get("beds")))

        outer = QVBoxLayout(self)
        heading = QLabel(f"<b>{TITLE}</b>")
        outer.addWidget(heading)
        if self.state != READY:
            self._build_missing(outer, coverage)
            return

        # V3.05: the questions scroll, the buttons stay put, so on a
        # 1366 x 768 laptop the button is never below the screen's edge.
        body = QWidget()
        layout = QVBoxLayout(body)
        layout.setContentsMargins(0, 0, 6, 0)
        # Where the pin is (V3.25, ED-8): the region's name, or how far
        # outside it and what that changes (src/region.message).
        if coverage:
            where = QLabel(coverage)
            where.setWordWrap(True)
            where.setObjectName("plan_coverage")
            if coverage_warns:
                where.setStyleSheet("color: #ffcc80;")
            layout.addWidget(where)
        self._build_yard(layout, setting, street_side)
        self._build_where(layout, has_boundary)
        self._build_fullness(layout)
        self._build_musts(layout, place)
        self._build_budget(layout)
        if self._advanced:
            self._build_advanced(layout, fauna_options or [])
        layout.addStretch(1)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel)
        self._ok = buttons.button(QDialogButtonBox.StandardButton.Ok)
        # V3.18 (PY-5): a second run replaces the last plan, and says so
        # before it does. Plants placed by hand are never part of a plan.
        replace_h = 0
        self._replaces = QLabel()
        self._replaces.setWordWrap(True)
        self._replaces.hide()
        outer.addWidget(self._replaces)
        if last_plan:
            self._add_check = QCheckBox("Add to it instead")
            self._add_check.setToolTip(
                "Keep the last plan and put this one beside it.")
            self._add_check.toggled.connect(lambda: self._answered("add"))
            outer.addWidget(self._add_check)
        self._settle()
        if last_plan:
            replace_h = (self._replaces.sizeHint().height()
                         + self._add_check.sizeHint().height())
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        outer.addWidget(buttons)
        self.resize(self.width(), fitted_height(
            heading.sizeHint().height() + body.sizeHint().height()
            + replace_h + buttons.sizeHint().height() + 56, self))

    # ── What is missing (§4.2, PY-9) ─────────────────────────────────────────

    def _build_missing(self, outer, coverage: str) -> None:
        line = QLabel(coverage if self.state == OUTSIDE
                      else FIRST_LINES[self.state])
        line.setWordWrap(True)
        line.setObjectName("plan_first_line")
        outer.addWidget(line)
        row = QHBoxLayout()
        self._step_buttons = []
        for label, target in NEXT_STEPS.get(self.state, ()):
            b = QPushButton(label)
            b.clicked.connect(
                lambda _c=False, t=target: self._go(t))
            row.addWidget(b)
            self._step_buttons.append(b)
        row.addStretch(1)
        outer.addLayout(row)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        buttons.rejected.connect(self.reject)
        outer.addWidget(buttons)
        if self._step_buttons:
            self._step_buttons[0].setDefault(True)

    def _go(self, target: str) -> None:
        self.next_step = target
        self.done(NEXT_STEP)

    # ── The four questions (§4.3) ────────────────────────────────────────────

    def _build_where(self, layout, has_boundary: bool) -> None:
        beds, rain = (self._areas.get(k, 0) for k in ("beds", "rain_gardens"))
        box = QGroupBox("Where should the plants go?")
        col = QVBoxLayout(box)
        group = QButtonGroup(self)
        if beds:
            size = _area_words(self._areas.get("beds_m2", 0))
            mine = f"beds ({beds} beds, {size})" if beds != 1 \
                else f"bed ({size})"
            if rain >= beds:                # and no other bed (F508)
                mine = f"rain garden{'s' if rain != 1 else ''} ({size})"
            self._where["beds"] = QRadioButton(f"In my {mine}")
        if self._offer is not None:
            self._where["new"] = QRadioButton()     # _say_new_beds words it
            self._where["new"].setToolTip(
                "You see them on the map first, and keep the ones you like.")
        if has_boundary:
            self._where["yard"] = QRadioButton(
                "Anywhere in my yard outline ("
                f"{_area_words(self._areas.get('yard_m2', 0))} to plant)")
        for r in self._where.values():
            group.addButton(r)
            col.addWidget(r)
            r.toggled.connect(lambda: self._answered("where"))
        self._not_drawn = QWidget()
        self._build_not_drawn(self._not_drawn)
        col.addWidget(self._not_drawn)
        next(r for k, r in self._where.items() if k != "new").setChecked(True)
        layout.addWidget(box)

    def _answered(self, what: str) -> None:
        """Moved, and not by :meth:`_settle`: it is a person's answer."""
        if self._ok is not None and not self._settling:
            self._said.add(what)
            self._settle()

    def _settle(self, *_args) -> None:
        """Every line follows an answer. What nobody has answered is what is
        likeliest for the yard named: its own beds, or new ones where it has
        none (F567), beside the last plan when that is in the other yard."""
        if self._ok is None or self._settling:
            return
        self._settling = True               # its own changes, all at once
        self._settle_where()
        if self._add_check is not None and "add" not in self._said:
            self._add_check.setChecked(not self._replaced_by(self.where()))
        self._settling = False
        self._say_fullness()
        self._say_not_drawn()
        self._say_replaced()

    def _settle_where(self) -> None:
        new, beds = self._where.get("new"), self.new_beds()
        if new is not None:
            new.setVisible(beds is not None)
            if "where" not in self._said or (beds is None and new.isChecked()):
                has_one, _plan = self._offer.stands(self.setting(),
                                                    self.street_side())
                other = next(r for k, r in self._where.items() if k != "new")
                (new if beds is not None and not has_one
                 else other).setChecked(True)
        # One place to plant: said, not asked.
        shown = [r for r in self._where.values()
                 if r is not new or beds is not None]
        for r in shown:
            r.setEnabled(len(shown) > 1)
        shown[-1].setToolTip("" if len(shown) > 1 else
                             "Draw a bed to plant only part of your yard.")

    def _replaced_by(self, where: str) -> bool:
        """Whether the last plan goes, should the plants go ``where``."""
        if self._add_check is None:
            return False
        if "add" in self._said:
            return not self._add_check.isChecked()
        return where != "new" or self._offer.stands(
            self.setting(), self.street_side())[1]

    def new_beds(self):
        """The new beds for the yard answered (``bed_preview.Preview``), or
        ``None``: none are offered, or it has no room for one."""
        return self._offer.beds(
            self.setting(), self.street_side(),
            self._replaced_by("new")) if self._offer is not None else None

    def _say_replaced(self) -> None:
        """What becomes of the last plan, and the button's words."""
        where, replaced = self.where(), self.replace_last()
        self._ok.setText("Show me the beds" if where == "new" else
                         TITLE if self._add_check is None else
                         "Replace my plan" if replaced else "Add to my plan")
        n = self._last_plan
        beds = (self._offer.going if self._offer is not None
                and where != "beds" else 0)
        self._replaces.setText(
            f"Your last plan ({n} plant{'s' if n != 1 else ''}"
            + (f" and {beds} bed{'s' if beds != 1 else ''}" if beds else "")
            + ") will be replaced. Plants you placed yourself stay.")
        self._replaces.setVisible(replaced)

    def _build_not_drawn(self, box: QWidget) -> None:
        """:data:`NOT_DRAWN`, for what this map lacks: the words, then a button
        for each thing."""
        rain = self._areas.get("rain_gardens", 0)
        lacks = [] if self._areas.get("house") else ["house"]
        if self._areas.get("beds", 0) <= rain:
            lacks.append("bed beside the rain garden" if rain else "beds")
        col = QVBoxLayout(box)
        col.setContentsMargins(24, 0, 0, 0)
        row = QHBoxLayout()
        self._draw_first, self._said_of = [], []
        for key in lacks:
            words, label, target, where = NOT_DRAWN[key]
            said = QLabel(words)
            said.setWordWrap(True)
            col.addWidget(said)
            b = QPushButton(label)
            b.setAutoDefault(False)         # Return is still "Plan my yard"
            b.clicked.connect(lambda _c=False, t=target: self._go(t))
            row.addWidget(b)
            self._draw_first.append(b)
            self._said_of.append((where, said, b))
        row.addStretch(1)
        col.addLayout(row)

    def _say_not_drawn(self) -> None:
        """Only of a plan it matters to: beds have their own place."""
        where = self.where()
        for places, *widgets in self._said_of:
            for w in widgets:
                w.setVisible(where in places)
        self._not_drawn.setVisible(
            any(where in places for places, *_w in self._said_of))

    def _build_yard(self, layout, setting: str, street_side: str) -> None:
        """Front or back (PY-7, Y2): what a beginner can answer, where a
        named style asks for a vocabulary they do not have yet."""
        box = QGroupBox("Is this a front yard or a back yard?")
        col = QVBoxLayout(box)
        group = QButtonGroup(self)
        for key, label, words in YARDS:
            r = QRadioButton(label)
            group.addButton(r)
            col.addWidget(r)
            note = QLabel(words)
            note.setWordWrap(True)
            note.setIndent(24)
            col.addWidget(note)
            self._yard[key] = r
        # Asked of either yard since V5.29: which side of the house is the
        # back is the street's to say, and new beds are laid there.
        row = QHBoxLayout()
        row.addWidget(QLabel("The street is to the"))
        self._street = QComboBox()
        self._street.setAccessibleName("Which side the street is on")
        for side in STREET_SIDES:
            self._street.addItem(side[0].upper() + side[1:], side)
        self._street.setCurrentIndex(
            max(0, self._street.findData(street_side)))
        row.addWidget(self._street)
        row.addStretch(1)
        col.addLayout(row)
        self._yard.get(setting, self._yard["front"]).setChecked(True)
        self._yard["front"].toggled.connect(self._settle)
        self._street.currentIndexChanged.connect(self._settle)
        layout.addWidget(box)

    def _build_fullness(self, layout) -> None:
        box = QGroupBox("How full?")
        col = QVBoxLayout(box)
        group = QButtonGroup(self)
        choices = FULLNESS + (ADVANCED_FULLNESS if self._advanced else ())
        for key, _density in choices:
            r = QRadioButton()
            group.addButton(r)
            col.addWidget(r)
            self._full[key] = r
            # Under the choice it is said of, while that one is ticked.
            note = self._ceiling[key] = QLabel()
            note.setWordWrap(True)
            note.setIndent(24)
            col.addWidget(note)
        # As answered last, remembered with the design like the rest: the back
        # yard, planned after the front, came out twice as full (V5.13).
        self._full.get(self._full_start, self._full["now"]).setChecked(True)
        self._full["summers"].setToolTip(
            "Fewer plants now, which fill in as they grow. Mulch the ground "
            "between them meanwhile.")
        for r in self._full.values():
            r.toggled.connect(self._say_fullness)
        layout.addWidget(box)

    def _say_fullness(self, *_args) -> None:
        if self._ok is None:
            return
        self._say_new_beds()
        ground = self.ground()
        for key, r in self._full.items():
            r.setText(fullness_words(key, ground, self.food()))
            said = r.isChecked() and ceiling_words(key, ground)
            self._ceiling[key].setText(said or "")
            self._ceiling[key].setVisible(bool(said))
        self._say_budget()

    def _say_new_beds(self) -> None:
        """New beds follow the answers: no bigger than the budget fills."""
        beds = self.new_beds()
        if beds is not None:
            from src.bed_preview import Asked
            beds.ask(Asked(self.cover(), self.budget(), self.food()))
            self._where["new"].setText(new_beds_words(beds))

    def _say_budget(self) -> None:
        beds = self.new_beds() if self.where() == "new" else None
        said = (new_beds_budget_words(beds, self.budget())
                if beds is not None and beds.cut else
                budget_words(self.fullness(), self.ground(), self.budget(),
                             self.food()))
        self._buys.setText(said)
        self._buys.setVisible(bool(said))

    def _build_musts(self, layout, place: str) -> None:
        box = QGroupBox("Anything it must do?")
        col = QVBoxLayout(box)
        offered = {g.key for g in self._goals}
        musts = [(k, w) for k, w in must_have_words(place) if k in offered]
        if any(k in _LEFT_OUT for k, _w in musts):
            col.addWidget(QLabel(LEAVE_OUT + ":"))
        boxes = {}
        for key, words in sorted(musts, key=lambda m: m[0] not in _LEFT_OUT):
            cb = QCheckBox(_LEFT_OUT.get(key, words))
            cb.setAccessibleName(words)
            cb.setChecked(key in self._preselected)
            if key in _MUST_TIPS:
                cb.setToolTip(_MUST_TIPS[key])
            col.addWidget(cb)
            boxes[key] = cb
            if key == FOOD:             # the price above is with it, or without
                cb.toggled.connect(self._say_fullness)
        # In the table's order, which is the order the goals are handed on in.
        self._musts = {k: boxes[k] for k, _w in musts}
        layout.addWidget(box)

    def _build_budget(self, layout) -> None:
        row = QHBoxLayout()
        row.addWidget(QLabel("Budget (optional):"))
        self._budget = QSpinBox()
        self._budget.setRange(0, 100000)
        self._budget.setSingleStep(25)
        self._budget.setPrefix("$ ")
        self._budget.setSpecialValueText("no limit")  # shown at value 0
        self._budget.setAccessibleName("Budget for plants, optional")
        self._budget.setToolTip(
            "About how much to spend on plants. The plan is made smaller to "
            "fit. Prices are estimates, not quotes.")
        row.addWidget(self._budget)
        row.addStretch(1)
        layout.addLayout(row)
        self._buys = QLabel()
        self._buys.setIndent(24)
        self._buys.setVisible(False)
        layout.addWidget(self._buys)
        self._budget.valueChanged.connect(self._say_fullness)
        # A ring of mulch round each plant (V3.76, the owner's Q4): off until
        # ticked, remembered with the design.
        self._mulch_check = QCheckBox("A ring of mulch round each plant")
        self._mulch_check.setChecked(self._mulch_start)
        self._mulch_check.setToolTip(
            "Wood chips round each plant outside a bed: drawn on the map and "
            "in 3D, and counted in the mulch to buy.")
        layout.addWidget(self._mulch_check)

    # ── What the Advanced tools add (§4.7) ───────────────────────────────────

    def _build_advanced(self, layout, fauna_options: list) -> None:
        musts = {k for k, _w in MUST_HAVES}
        more = [g for g in self._goals if g.key not in musts]
        if more:
            box = QGroupBox("More goals")
            col = QVBoxLayout(box)
            for g in more:
                cb = QCheckBox(g.label)
                cb.setChecked(g.key in self._preselected)
                if g.caveat:
                    cb.setToolTip(g.caveat)
                col.addWidget(cb)
                self._more[g.key] = cb
            layout.addWidget(box)
        if fauna_options:
            self._build_fauna(layout, fauna_options)
        self._match_site_check = QCheckBox(
            "Match to site conditions && terrain")
        self._match_site_check.setChecked(True)
        self._match_site_check.setToolTip(
            "Puts plants that like it wet in low ground, dry ones on "
            "slopes and shade ones in shade. Needs the internet.")
        layout.addWidget(self._match_site_check)

    def _build_fauna(self, layout, fauna_options: list) -> None:
        # The controller passes fauna_options (so the dialog stays DB-free):
        # a list of {"id", "common_name", "taxon", "icon"} dicts.
        box = QGroupBox("Design for wildlife (optional)")
        col = QVBoxLayout(box)
        hint = QLabel("Tick animals to make sure the plan includes plants "
                      "that feed or host them.")
        hint.setWordWrap(True)
        col.addWidget(hint)
        # Hundreds of animals: typing finds one (the Monarch was entry
        # 446 of a list nobody could search; F196 names the same list).
        self._fauna_find = QLineEdit()
        self._fauna_find.setPlaceholderText("Find an animal…")
        self._fauna_find.setAccessibleName("Find an animal in the list")
        self._fauna_find.setClearButtonEnabled(True)
        self._fauna_find.textChanged.connect(self._filter_fauna)
        col.addWidget(self._fauna_find)
        self._fauna_list = QListWidget()
        self._fauna_list.setMaximumHeight(140)
        taxon_label = {"lepidoptera": "butterfly/moth", "bird": "bird",
                       "bee": "bee", "other_insect": "insect",
                       "mammal": "mammal"}
        for f in fauna_options:
            fid = f.get("id")
            if fid is None:
                continue
            icon = f.get("icon") or ""
            taxon = taxon_label.get(f.get("taxon", ""), f.get("taxon", ""))
            label = f"{icon} {f.get('common_name', '?')}".strip()
            if taxon:
                label += f"  ({taxon})"
            item = QListWidgetItem(label)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, int(fid))
            self._fauna_list.addItem(item)
        col.addWidget(self._fauna_list)
        layout.addWidget(box)

    def _filter_fauna(self, text: str) -> None:
        needle = text.strip().lower()
        for i in range(self._fauna_list.count()):
            item = self._fauna_list.item(i)
            item.setHidden(bool(needle) and needle not in item.text().lower())

    # ── The answers ──────────────────────────────────────────────────────────

    def replace_last(self) -> bool:
        """Whether this run replaces the design's last plan: yes when it has
        one, unless *Add to it instead* is ticked."""
        return self._add_check is not None and not self._add_check.isChecked()

    def mulch_rings(self) -> bool:
        """Whether the plan's plants get a ring of mulch (V3.76)."""
        return self._mulch_check is not None and self._mulch_check.isChecked()

    def where(self) -> str:
        """Where the plants go: ``"beds"``, those there are; ``"new"``, those
        :meth:`new_beds` lays; or ``"yard"``."""
        for key, r in self._where.items():
            if r.isChecked():
                return key
        return "yard"

    def setting(self) -> str:
        """``"front"`` or ``"back"``."""
        return "back" if self._yard.get("back") and \
            self._yard["back"].isChecked() else "front"

    def street_side(self) -> str:
        """The street side the person confirmed: one of :data:`STREET_SIDES`."""
        return (self._street.currentData() if self._street is not None
                else "south") or "south"

    def area_m2(self) -> float:
        if self.where() == "new":
            return self.new_beds().m2
        return float(self._areas.get(
            "beds_m2" if self.where() == "beds" else "yard_m2", 0.0) or 0.0)

    def ground(self):
        """The ground asked for, as its figures read it (F471, V5.13):
        ``plan_cover.Ground``, or its m² as drawn where that is not known or
        nothing of it is open."""
        found = (self.new_beds().ground() if self.where() == "new" else
                 (self._areas.get("ground") or {}).get(self.where()))
        return found if found and found.open_m2 > 0 else self.area_m2()

    def food(self) -> bool:
        """Whether *Food for people* is ticked."""
        box = self._musts.get(FOOD)
        return box is not None and box.isChecked()

    def fullness(self) -> str:
        """*How full?* as ticked: a key of :data:`FULLNESS`."""
        for key, r in self._full.items():
            if r.isChecked():
                return key
        return "now"

    def cover(self) -> float:
        """The cover once grown the plan aims for (PY-4)."""
        return COVER_TARGETS[self.fullness()]

    def density(self) -> str:
        """The main pass's density: 'sparse' | 'balanced' (V1.50)."""
        return dict(FULLNESS + ADVANCED_FULLNESS).get(
            self.fullness(), "balanced")

    def match_site(self) -> bool:
        """Whether to derive wet/dry/shaded micro-zones from the terrain and
        place plants/structures accordingly (V1.48). Always, in the simple
        app."""
        return (self._match_site_check is None
                or self._match_site_check.isChecked())

    def selected_goals(self) -> list:
        """The goals the plan reads: the must-haves ticked, and, in the simple
        app, the defaults with no box (native here, food for pollinators);
        with the Advanced tools on, the More goals ticked instead."""
        offered = {g.key for g in self._goals}
        if self._advanced:
            base = [k for k, cb in self._more.items() if cb.isChecked()]
        else:
            native = LOCAL_KEY if LOCAL_KEY in offered else "native_only"
            base = [k for k in (native, "pollinator") if k in offered]
        return base + [k for k, cb in self._musts.items() if cb.isChecked()]

    def selected_fauna(self) -> list:
        """Fauna ids the user ticked (empty if none / no picker shown)."""
        if self._fauna_list is None:
            return []
        out = []
        for i in range(self._fauna_list.count()):
            item = self._fauna_list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                out.append(item.data(Qt.ItemDataRole.UserRole))
        return out

    def budget(self) -> float | None:
        """Total plant budget in CAD, or ``None`` for no limit (value 0)."""
        if self._budget is None:
            return None
        v = self._budget.value()
        return float(v) if v > 0 else None


def fitted_height(wanted: int, widget: QWidget | None = None) -> int:
    """``wanted``, or the height of the screen the dialog opens on less room
    for a title bar and a margin, whichever is smaller."""
    screen = (widget.screen() if widget is not None else None) \
        or QApplication.primaryScreen()
    if screen is None:
        return wanted
    return max(320, min(wanted, screen.availableGeometry().height() - 72))
