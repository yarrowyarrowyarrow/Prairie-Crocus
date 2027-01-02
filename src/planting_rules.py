"""
planting_rules.py — the rules Plan My Yard plans by, in one place (F23, V4.42).

Design principle P1 — see docs/DESIGN_PHILOSOPHY.md

A plan is not a layout stamped on a yard: it is what a set of rules makes of
the yard, its ground and the plants that fit it (``llm_design.
generate_design_offline``). Until V4.42 the planner's own rules were numbers
scattered through ``llm_design`` and ``placement_score``, some named, some
written into the middle of an expression, while the newer ones (V3.80 on)
were public in the composition modules, each beside its source, in seven
places with nothing listing them together. Principle 1 claimed generative
rules; this module is where a reader can see them.

Two things live here:

* **The planner's own numbers**, moved from ``llm_design`` and
  ``placement_score`` unchanged, under public names, with the history their
  comments gave. Those modules import them under the names they had, so no
  caller changed and every plan is the one it was (V4.42 compared 27 plans
  whole, before and after).
* **RULES**: every rule a plan follows, one sentence each, its numbers filled
  in from wherever they live (here, or ``plan_layers``, ``bed_composition``,
  ``plan_cover``, ``sight_lines``, ``street_band``, ``open_ground``,
  ``rust_hosts``, ``design_critic``), so the numbers in the words cannot drift
  from the code. The composition modules keep their numbers beside the
  sources and measurements their comments give. The words around the numbers
  are prose, and are kept true by hand.

Numbers that only make the search work stay beside their code: the grids a
spot is searched on, the seeds, the rings a drift's neighbours are tried on,
and the curves of a cell's fit (``placement_score._shade_match`` and its
siblings, which the fit rule names). The V4.42 plan lists them.

**Changed in one place, not per plan.** A rule is changed by editing it here;
a plan cannot be made by other rules. Whether it should be waits on the
owner's own rules for planting (F380). Nothing here is shown in the app.

The list for a reader is ``docs/PLANTING_RULES.md``, made by
``python -m src.planting_rules > docs/PLANTING_RULES.md``.
``tests/test_planting_rules.py`` holds it equal to ``RULES``, holds every name
a rule reads to the code, and fails on a number here that no rule names, or a
number bound at the top of ``llm_design`` or ``placement_score``.

This module imports nothing from the app when it loads, so the planner can
import it first; the modules a sentence reads are imported when it is written
out. Qt-free.
"""

from __future__ import annotations

import importlib
import string
from dataclasses import dataclass


# ── The planner's own numbers (moved from llm_design and placement_score) ──

# What is offered, and in what order.

#: Habit buckets for the ranking, taken in turn (V2.20): the herbaceous matrix
#: carries a naturalistic design, but one pass across all buckets first
#: guarantees vertical layers (a habitat-score component and basic ecological
#: structure) before forbs and grasses fill the remaining slots.
OFFLINE_BUCKETS: tuple = (
    ("wildflower", "herb"),
    ("grass", "sedge", "rush"),
    ("shrub",),
    ("tree",),
    ("groundcover", "vine", "fern"),
)
#: What a plant feeds, in points (V2.20), and what needing standing or high
#: water costs (P9: with no site moisture known, a design does not gamble on a
#: bog). Since V3.26 the order inside a bucket is the plant list's own
#: (``plant_priority``), so the points order nothing: they decide only
#: whether a plant waits for the second round (below zero), and a wet plant
#: that is a keystone species, a caterpillar host and a pollinator plant (6)
#: does not wait. Found in V4.42 and left as it is: changing it changes plans.
VALUE_POINTS = {"keystone_species": 3, "host_plant": 2, "pollinator": 1,
                "bird_food": 1}
WET_PENALTY = 6

# Which seeded communities.

#: The most seeded communities a plan lays down (the planner's ``max_n``).
MAX_COMMUNITIES = 3
#: How a community is scored for a plan: each goal its name or description
#: answers, the region's own words (the whole lineage at most once, so a deep
#: region key never outvotes the goals), and, for one that fits at all, what
#: can be bought (V3.14): every member sold, one rarely sold, or more than
#: ``MANY_RARE`` of them. A community is placed whole, so one rare member is
#: a plant the owner cannot buy; availability alone never picks one.
COMMUNITY_POINTS = {"goal": 2, "region": 3, "all_sold": 1, "some_rare": -1,
                    "many_rare": -2}
MANY_RARE = 1 / 3
#: The most of a community's plants a plan may leave out and still plant it
#: (V5.05, F410).
MAX_LEFT_OUT = 1 / 3
#: The plantable capacity, in anchor cells, at which one community is placed
#: twice and a mix of them gets a pocket more, and two more at the second
#: (about four of the 6 m anchor cells to a pocket); and the most pockets one
#: mix is placed in (V2.23).
MIX_ROOM = (24, 48)
MAX_MIX_POCKETS = 12

# How many plants.

#: Density → fraction of the boundary's plantable capacity to fill (V1.50).
DENSITY_FRACTION = {"sparse": 0.30, "balanced": 0.60, "full": 0.90}
#: Absolute ceiling on generated plants regardless of how large the boundary
#: is: a generated starting design should be a workable seed the user refines,
#: not thousands of markers that stall the map. Scaled with the density since
#: V2.85, which keeps sparse below balanced and full at any size.
MAX_GENERATED_PLANTS = 300
#: Plants per square metre at "full" density, the unit the density fraction is
#: a fraction of (V2.85). Measured in anchor cells before, a unit that meant
#: one plant per 36 m²; a naturalistic home planting runs about one plant per
#: square metre once its drifts fill in. Since V3.80 a plan is sized by the
#: cover it aims at, and this capacity is used only where the ground it plants
#: measures nothing.
PLANTS_PER_M2 = 1.0
#: How fast a habit's quantity grows in the density pass (V2.20): a tree one,
#: a shrub or vine two, everything else (the herbaceous layers) four, so
#: density fills the ground with the matrix and drifts, not equal numbers of
#: every habit.
HABIT_WEIGHTS = {"tree": 1, "shrub": 2, "vine": 2}
HABIT_WEIGHT_DEFAULT = 4
#: No one species becomes the design: once a plan has ``SHARE_KINDS`` kinds,
#: the density pass grows none past ``FAIR_SHARE_TIMES`` its fair share
#: (V3.80: with twenty kinds a quarter of the plan was five times a fair
#: share), or past ``ONE_KIND_SHARE`` of the plants in a plan no cover sizes.
#: Never capped below ``DRIFT_MAX_DEFAULT``.
SHARE_KINDS = 4
FAIR_SHARE_TIMES = 2.0
ONE_KIND_SHARE = 0.25
#: A plan short of room drops its last-ranked kinds until each has a drift's
#: worth of the room the meadow and communities leave, keeping at least this
#: many.
FEWEST_KINDS = 4

# Where groups are anchored.

#: Grid cell size (m) between placed groups on large ground: wide enough that
#: adjacent communities don't overlap; the person fine-tunes after. Also the
#: spacing of a plant with none recorded, and the spacing a cell's looks are
#: judged at unless the plan gives its own (``placement_score`` kept a copy
#: of it until V4.42).
ANCHOR_SPACING_M = 6.0
#: Small lots (V2.85, F155). The 6 m grid suits acreage and starves a yard: a
#: 12 x 18 m front yard is 216 m², six cells, and the density pass targeted
#: 60% of six (traced on a yard with the pollinator goal: two plants placed
#: before the critic topped it up to five). Below SMALL_LOT_ANCHORS cells'
#: worth of ground the grid tightens, never below MIN_ANCHOR_SPACING_M, so a
#: yard gets as many anchors as a mid-size lot; about 1,300 m² or more keeps
#: the 6 m grid.
SMALL_LOT_ANCHORS = 36
MIN_ANCHOR_SPACING_M = 2.5
#: The finest anchor grid, used when a plan is steered into drawn beds (V3.28,
#: PY-2): on the 2.5 m yard grid a 15 x 6 m zone held about 14 anchors, a tree
#: and two shrubs reserved all of them, and the strawberries, violets and a
#: 31-plant mixed stand had nowhere to go. In beds the grid is laid as fine as
#: BED_ANCHORS_PER_GROUP anchors for each of the plan's groups needs (V3.80).
MIN_BED_ANCHOR_SPACING_M = 1.25
BED_ANCHORS_PER_GROUP = 2.0

# What is too big.

#: A species whose mature footprint (its spacing, squared) takes more than
#: this share of the plantable area is too big for the site (V2.85): on a
#: 216 m² yard a single Bur Oak, spacing 10 m, reserved nearly every anchor
#: and left room for one more plant.
MAX_FOOTPRINT_SHARE = 0.25
#: A plant taller at maturity than this many times the side of a square of the
#: site's area is too big for it too (V2.86). The footprint rule reads the
#: crown, and a narrow crown let a 25 m Lodgepole Pine and a 20 m Tamarack into
#: a 216 m² front yard, where the tree would shade every neighbour and fall
#: onto one. A judgement, like the footprint share: at 216 m² the ceiling is
#: about 14.7 m, at 900 m² 30 m, and nothing native here is excluded by it.
MAX_HEIGHT_PER_SIDE = 1.0

# Layers.

#: Ecological layer order (V1.51): canopy trees anchor first so later groups
#: fill the spaces around them (understory, groundcover last).
LAYER_ORDER: dict = {
    "tree": 0, "shrub": 1, "vine": 2,
    "grass": 3, "sedge": 3, "rush": 3, "herb": 4, "wildflower": 4,
    "root": 5, "groundcover": 6, "fern": 6,
}
#: A tree this tall (m, grown) is a canopy tree: once placed it draws the
#: understory to its drip-line, the cells in the ring from the first to the
#: second of DRIPLINE_RING times its crown's radius, which score
#: DRIPLINE_BONUS more (V1.51): ecologically the most productive zone under a
#: canopy tree.
CANOPY_TREE_M = 4.0
DRIPLINE_RING = (0.5, 1.5)
DRIPLINE_BONUS = 0.2
#: Trees, shrubs and vines together may cover this share of the ground by
#: mature footprint when the density pass multiplies them (V2.85, F155).
WOODY_TYPES = ("tree", "shrub", "vine")
WOODY_SHARE = 0.35
#: The meadow (V2.85; low since V3.88): one interleaved stand of a grass and
#: wildflowers, its members from the MEADOW_POOL best-ranked plants, lower
#: kinds taken from those down to MEADOW_RESERVE when the top are tall (twice
#: and six times the seven plants the planner placed until V3.80,
#: ``_OFFLINE_PLANT_CAP``), sized at MEADOW_SHARE of the plants the plan aims
#: at and held between the two MEADOW_PLANTS. Its grass is MEADOW_GRASS_PARTS
#: parts to one part each wildflower, POLLINATOR_GRASS_PARTS in a pollinator
#: plan, where grasses are a minority (V3.80).
MEADOW_MATRIX_TYPES = ("grass", "sedge", "rush")
MEADOW_FORB_TYPES = ("wildflower", "herb")
MEADOW_POOL = 14
MEADOW_RESERVE = 42
MEADOW_SHARE = 0.35
MEADOW_PLANTS = (8, 48)
MEADOW_GRASS_PARTS = 3
POLLINATOR_GRASS_PARTS = 1

# Massing.

#: A species repeats as several modest drifts distributed through the design
#: (V2.20), the Rainer/West "masses repeated in rhythm" pattern (P2, grown not
#: designed), rather than pooling its whole quantity in one blob at a single
#: anchor. Per-drift caps by habit: trees read as individuals or small groves,
#: shrubs as clumps, herbaceous plants as drifts. A composed plan sizes its
#: drifts by role instead (``bed_composition.DRIFT_CAP``).
DRIFT_MAX: dict = {"tree": 3, "shrub": 6}
DRIFT_MAX_DEFAULT = 9

# How a cell is chosen.

#: A cell's score for a group's anchor (V1.51; the spread term V2.20): its
#: ecological fit, its looks (``LOOK_WEIGHTS``) and how far it is from what
#: is already placed, so plantings spread. Ecology spans the full 0 to 1
#: while spread adds at most its weight, so a wet-obligate still beats the
#: pull to unused dry ground.
SCORED_WEIGHTS = (0.65, 0.15, 0.20)
#: How a composed plan scores a cell (V3.88, F301): ecology, depth in the
#: bed, arrangement beside the drifts laid (cohesion and rhythm), and room for
#: the whole drift there. Ecology still spans the most, so a plant never goes
#: where it would fail for the sake of its height; without site data the
#: depth leads (depth, arrangement, room).
COMPOSED_WEIGHTS = (0.45, 0.30, 0.05, 0.20)
COMPOSED_NO_SITE = (0.65, 0.10, 0.25)
#: A cell's ecological fit (V1.51, ``placement_score.score_cell_for_plant``):
#: shade, moisture, slope, and whether the plant likes an edge.
FIT_WEIGHTS = (0.35, 0.35, 0.15, 0.15)
#: A cell's looks (``placement_score.aesthetic_score``): tall plants to the
#: north and low ones to the south, joining a bed, a repeat at a rhythmic
#: distance; without the gradient (V3.88: a plan whose beds know where they
#: are seen from grades its heights by that) joining and rhythm alone. The
#: gradient's tall plant and low one, in metres grown, were
#: ``placement_score.TALL_HEIGHT_M`` and ``LOW_HEIGHT_M``.
LOOK_WEIGHTS = (0.40, 0.35, 0.25)
LOOK_WEIGHTS_FLAT = (0.58, 0.42)
BORDER_TALL_M = 3.0
BORDER_LOW_M = 1.0


# ── The rules ──────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Rule:
    """One rule a plan follows.

    ``says`` is a sentence whose numbers are fields naming where they live:
    ``{rules.DRIFT_MAX[tree]}`` reads this module's ``DRIFT_MAX["tree"]``,
    ``{plan_layers.GRASS_SHARE:.0%}`` that module's (the short names in
    ``MODULES``). ``also`` names what the rule rests on that is not a number
    in the sentence (a function, a table of names). ``since`` says when it
    was set, as far as the records say; ``why`` is its reason, in the
    owner's words where the owner set it."""
    key: str
    group: str
    says: str
    since: str
    why: str
    also: tuple = ()


#: The modules a sentence may read, by the short name it uses.
MODULES = {
    "rules": "src.planting_rules",
    "llm_design": "src.llm_design",
    "placement_score": "src.placement_score",
    "plan_layers": "src.plan_layers",
    "bed_composition": "src.bed_composition",
    "bed_layout": "src.bed_layout",
    "plan_cover": "src.plan_cover",
    "bed_shares": "src.bed_shares",
    "plan_budget": "src.plan_budget",
    "plan_leaves_out": "src.plan_leaves_out",
    "plan_structures": "src.plan_structures",
    "plan_food": "src.plan_food",
    "plan_shade": "src.plan_shade",
    "sight_lines": "src.sight_lines",
    "lot_line": "src.lot_line",
    "street_band": "src.street_band",
    "exclusion": "src.exclusion",
    "under_trees": "src.under_trees",
    "open_ground": "src.open_ground",
    "rust_hosts": "src.rust_hosts",
    "design_critic": "src.design_critic",
    "plant_priority": "src.plant_priority",
    "site_fit": "src.site_fit",
}

#: The groups, in the order the list gives them.
GROUPS = ("What is offered", "How many", "Variety", "Layers",
          "Where a plant stands", "How a drift is laid", "Mending")

RULES: tuple = (
    # ── What is offered ──
    Rule("natives", "What is offered",
         "A plan offers native plants only: native to the province the pin "
         "is in, where the catalogue records the province, else those the "
         "catalogue's own native flag marks. With the region's natives-only "
         "goal ticked, only those its pack lists as native near the pin. "
         "When the yard and the goals leave no plant, the goals are let go "
         "first, then the yard's other filters but that list; a native rule "
         "holds at every step.",
         "The province since V2.85 (F154); the region's list since V3.12 "
         "(F220), the pin's own pack's since V3.24",
         "Before V2.85 a goal with a filter of its own (pollinators, "
         "pet-safe) dropped the native requirement, and one province's flag "
         "was read wherever the pin was: a yard could be handed a plant "
         "native only to the next province (Bur Oak was), and a yard there "
         "could never get one.",
         also=("llm_design._site_filters", "llm_design._native_default",
               "llm_design._without_superseded_native",
               "plan_leaves_out.refusals")),
    Rule("left_out", "What is offered",
         "A plan leaves out every plant rated highly poisonous to people, "
         "and everything a ticked box says to leave out (poisonous to pets "
         "or people at all, known to spread, hard to buy), at every step "
         "that chooses a plant, communities and repairs included. Only an "
         "animal the person chose, whose young eat nothing else here, lifts "
         "the first; nothing lifts a box.",
         "The boxes since V1.44, and at every step since V5.05 (F410), with "
         "the plan's own rule",
         "All seven default plans the V5.04 review made of 106 m² or more "
         "held Spreading Dogbane, up to 36 of it, and none said what it is; "
         "with the people's box ticked a plan still held Golden Bean, "
         "brought by a community nobody had checked. The rating decides, not "
         "a list of names. Most plants have no record either way and are "
         "kept: a blank is not a promise (P9).",
         also=("plan_leaves_out.OWN_RULE", "plan_leaves_out.BOXES",
               "plan_leaves_out.needed")),
    Rule("order", "What is offered",
         "Plants come in the plant list's own order. When the pin is in a "
         "region pack's area its bands come first: top picks, good picks, "
         "little recorded, then plants for a pond and plants not native "
         "around the pin. Within a band a plant recorded near the yard comes "
         "first, then what a plant feeds (its Impact), then a plant a local "
         "seller lists.",
         "Since V3.26 (the bands, PR-6); recorded near since V2.85",
         "The owner: the plants \"should focus on and lead with those making "
         "the greatest impact ecologically and most feasibly to plant\". "
         "Until V3.26 every list a beginner saw first was A to Z.",
         also=("plant_priority.assess", "plant_priority.BANDS",
               "llm_design._priority", "site_fit.locality_rank")),
    Rule("unknown_is_level", "What is offered",
         "A plant with no record near the yard ranks level with one recorded "
         "only elsewhere, and none is left out for it: an empty map square "
         "is not an absence.",
         "Since V2.85 (F154)",
         "A keystone species nobody has recorded within a hundred kilometres "
         "is a worse suggestion for a yard than a good one somebody has; a "
         "ranking, never a filter (P9).",
         also=("site_fit.locality_rank",)),
    Rule("layers_in_turn", "What is offered",
         "The ranked plants are taken in turn from the habit buckets "
         "(wildflowers and herbs; grasses, sedges and rushes; shrubs; trees; "
         "groundcovers, vines and ferns), so the first picks span the "
         "layers. Water plants and plants of no known habit come last.",
         "Since V2.20",
         "Before, the planner took the first plants of the catalogue in "
         "alphabetical order.",
         also=("rules.OFFLINE_BUCKETS",)),
    Rule("second_round", "What is offered",
         "A plant hard to find for sale waits until every bucket has given "
         "its good picks, and so does an aquatic plant or one of high water "
         "needs, unless what it feeds outweighs the wet: a keystone species "
         "counts {rules.VALUE_POINTS[keystone_species]}, a caterpillar host "
         "{rules.VALUE_POINTS[host_plant]}, a pollinator plant "
         "{rules.VALUE_POINTS[pollinator]}, bird food "
         "{rules.VALUE_POINTS[bird_food]}, the wet -{rules.WET_PENALTY}.",
         "Since V2.20; hard to find since V3.14",
         "With no site moisture known, a design does not gamble on a bog "
         "(P9). The owner, V3.14: \"more focus on getting the most useful "
         "and available plants into the designs\"."),
    Rule("communities_chosen", "What is offered",
         "Up to {rules.MAX_COMMUNITIES} seeded communities are chosen for "
         "how they fit: {rules.COMMUNITY_POINTS[goal]:+d} for each goal "
         "their name or description answers, "
         "{rules.COMMUNITY_POINTS[region]:+d} once for the region's own "
         "words; and among those that fit, "
         "{rules.COMMUNITY_POINTS[all_sold]:+d} when every member is sold, "
         "{rules.COMMUNITY_POINTS[some_rare]:+d} with one rarely sold, "
         "{rules.COMMUNITY_POINTS[many_rare]:+d} with more than "
         "{rules.MANY_RARE:.0%} rarely sold.",
         "What can be bought since V3.14; the scores' first release is not "
         "recorded",
         "A community is placed whole, so one rare member is a plant the "
         "owner cannot buy; availability alone never picks one."),
    Rule("communities_offered", "What is offered",
         "A community is offered when every plant in it is native here and "
         "its centre plant fits the ground. It is planted without the plants "
         "the plan leaves out, while its centre plant stays and no more than "
         "{rules.MAX_LEFT_OUT:.0%} of its plants go; past that it is not "
         "planted at all.",
         "Native since V2.85 (F154) and V3.12 (F220); the plants left out "
         "since V5.05 (F410)",
         "Refusing a community for any one plant cost the default plan both "
         "its flower borders, over three Blanketflowers, and put a berry "
         "hedge in their place. Planting one however much it lost gave a "
         "Peavine & Aster Thicket with no peavine in it.",
         also=("plan_leaves_out.communities_for_site",
               "plan_leaves_out.still_itself")),
    # ── How many ──
    Rule("cover", "How many",
         "A plan aims to cover a share of the ground it plants, once grown: "
         "{plan_cover.COVER_TARGETS[now]:.0%} for Fill it now, "
         "{plan_cover.COVER_TARGETS[summers]:.0%} for Over two or three "
         "summers; at the advanced densities, sparse "
         "{plan_cover.COVER_TARGETS[sparse]:.0%}, balanced "
         "{plan_cover.COVER_TARGETS[balanced]:.0%}, full "
         "{plan_cover.COVER_TARGETS[full]:.0%}.",
         "Since V3.28 (PY-4)",
         "The density setting had changed how many plants a plan placed and "
         "not how much of the bed they covered: 31%, 32% and 34% at sparse, "
         "balanced and full on a 15 x 10 m yard."),
    Rule("ceiling", "How many",
         "The density pass places at most {rules.MAX_GENERATED_PLANTS} "
         "plants at full density, and fewer in proportion below it (sparse "
         "is {rules.DENSITY_FRACTION[sparse]:.0%} against full's "
         "{rules.DENSITY_FRACTION[full]:.0%}); the fill to a cover stops at "
         "{rules.MAX_GENERATED_PLANTS} plants whatever the answer.",
         "Since V1.50; scaled by density since V2.85",
         "A plan is a start the person refines, not thousands of markers "
         "that stall the map; scaled, sparse stays below balanced and full "
         "at any size."),
    Rule("per_m2", "How many",
         "Where the ground a plan plants measures nothing, so no cover can "
         "size it, the density pass fills the outline at "
         "{rules.PLANTS_PER_M2:g} plant to the square metre at full density "
         "and at {rules.DENSITY_FRACTION[sparse]:.0%} and "
         "{rules.DENSITY_FRACTION[balanced]:.0%} of that at sparse and "
         "balanced.",
         "Since V2.85; the cover sizes every other plan since V3.80",
         "Counted in anchor cells before, a unit that meant one plant per "
         "36 m²; a naturalistic home planting runs about one plant to the "
         "square metre once its drifts fill in."),
    Rule("habit_weights", "How many",
         "The density pass grows a tree's quantity by "
         "{rules.HABIT_WEIGHTS[tree]}, a shrub's or vine's by "
         "{rules.HABIT_WEIGHTS[shrub]} and anything else's by "
         "{rules.HABIT_WEIGHT_DEFAULT} in each round.",
         "Since V2.20",
         "So density fills the ground with the herbaceous matrix and drifts, "
         "not with equal numbers of every habit."),
    Rule("anchor_grid", "How many",
         "Groups are anchored on a grid of {rules.ANCHOR_SPACING_M:g} m. On "
         "ground smaller than {rules.SMALL_LOT_ANCHORS} such cells the grid "
         "tightens, never below {rules.MIN_ANCHOR_SPACING_M:g} m; in drawn "
         "beds it is laid fine enough for {rules.BED_ANCHORS_PER_GROUP:g} "
         "anchors to each of the plan's groups, never below "
         "{rules.MIN_BED_ANCHOR_SPACING_M:g} m. A plant with no spacing "
         "recorded is given {rules.ANCHOR_SPACING_M:g} m.",
         "Since V2.85 (small lots) and V3.28 (beds)",
         "The 6 m grid suits acreage and starved a yard: a 216 m² front yard "
         "was six cells, and a plan placed two plants."),
    Rule("fill", "How many",
         "Short of its cover after placing, a plan fills with its own low "
         "and middle plants and the best-ranked dry plants of its pool, "
         "herbaceous only and the widest first: {plan_cover.FILLER_KINDS} "
         "kinds taking turns, from the {plan_cover.POOL_FILLERS} "
         "best-ranked and, where those find no more room, from the next "
         "{plan_cover.POOL_FILLERS} and so on, passing over a plant that "
         "spreads less than {plan_cover.MIN_SPREAD_M:g} m once grown while "
         "bigger ones are on offer. A spot that adds less than "
         "{plan_cover.MIN_GAIN:.0%} of a plant's own spread in new cover is "
         "not open ground.",
         "Since V3.28 (PY-4); the widest first since V3.29, down the whole "
         "list since V5.13",
         "A fill that could take shrubs filled a yard with 4.5 m "
         "chokecherries; 64 violets, 22 cm each, added 2 m² to a 150 m² "
         "yard. A dozen that were all tall, or all at their share, left a "
         "third of a bed bare with sixty more plants on the list.",
         also=("plan_cover.FILLER_TYPES",)),
    Rule("each_bed", "How many",
         "Of several drawn beds none is planted past the cover asked for "
         "while another is short of it and has room, and a plan is not done "
         "while one of them is short by {plan_cover.SHORT_BY:.0%} of its "
         "ground and takes more. Of what a bed is owed the crowns of its "
         "trees and shrubs count for {plan_layers.WOODY_COVER_SHARE:.0%} at "
         "most: flowers, grasses and groundcovers are the rest, and the next "
         "shrub goes to a bed with fewer.",
         "Since V5.13 (F477, F484)",
         "A plan stopped when its ground as a whole had enough. Planned for "
         "Over two or three summers, a yard of six beds had 101 of its 127 "
         "plants in the two at the front, and 5% of its side strip and 4% of "
         "its back bed covered. And with a shrub's grown crown for all of a "
         "bed's share, one Chokecherry stood in 30 m² of bare soil.",
         also=("bed_shares.BedShares",)),
    Rule("budget", "How many",
         "A plan given a budget costs no more than it, at the middle of its "
         "plants' price ranges. The money goes by size to the open ground, "
         "the ground under trees already there and a rain garden; a front "
         "yard's street edge takes at most {plan_budget.EDGE_SHARE:.0%} of "
         "the open ground's. The open ground is planned to the largest share "
         "of its cover the money buys: fewer kinds, two at least, still in "
         "groups, and none of which one plant costs more than "
         "{plan_budget.ONE_PLANT_SHARE:.0%} of the budget while others are "
         "on offer. Money for fewer than {plan_layers.MIN_KINDS} groups of "
         "{plan_layers.MIN_DRIFT} goes on low flowers and a groundcover. The "
         "plan's review adds at most a plant for each "
         "{plan_budget.PLANTS_A_REPAIR}, and what the last steps add past "
         "the budget comes back out of the biggest groups. A budget that "
         "covers the plan changes nothing.",
         "Since V5.13 (F466)",
         "One plant of each kind was held to the budget and its groups were "
         "not: $100 for a large yard came back as 202 plants at about "
         "$2,450. A plan with any budget was never filled, so $5,000 bought "
         "28 plants for a bed that gets 55 with none.",
         also=("plan_budget.afford", "plan_budget.few",
               "plan_budget.keep_to")),
    Rule("berries", "How many",
         "A plan asked for berries chooses only plants with fruit or nuts to "
         "pick. What the fill adds to them comes from the yard's other "
         "plants too, none of them recorded as poisonous to people.",
         "Since V5.13 (F447)",
         "Few berries are low enough to fill a bed: with every box ticked a "
         "plan was 68 strawberries and a third of the bed bare. A berry "
         "needs a bee to set fruit, and somebody will be picking there.",
         also=("plan_food.FRUIT", "plan_food.PICKED_AMONG")),
    # ── Variety ──
    Rule("kinds", "Variety",
         "One kind of plant for about every {plan_layers.M2_PER_KIND:g} m² "
         "of ground planted, from {plan_layers.MIN_KINDS} to "
         "{plan_layers.MAX_KINDS} kinds, and never more kinds than the "
         "plants can make groups of {plan_layers.MIN_DRIFT} of. A plan short "
         "of room drops its last-ranked kinds, keeping at least "
         "{rules.FEWEST_KINDS}.",
         "Since V3.80",
         "The owner asked for the example \"more varied\"; seven kinds was "
         "the whole rule before."),
    Rule("kind_share", "Variety",
         "Once a plan has {rules.SHARE_KINDS} kinds, the density pass grows "
         "none past {rules.FAIR_SHARE_TIMES:g} times its fair share of the "
         "plants ({rules.ONE_KIND_SHARE:.0%} of them in a plan no cover "
         "sizes), never capping one below {rules.DRIFT_MAX_DEFAULT}; the "
         "fill grows none past {plan_layers.KIND_SHARE:.0%} of the plants, "
         "or {plan_layers.KIND_FAIR:g} times the average share where that "
         "is more.",
         "The fair share since V3.80, the fill's cap since V3.88; the flat "
         "share's release is not recorded",
         "With twenty kinds a quarter of the plan was five times a fair "
         "share; growing the drifts took one aster to 24 of 157 plants."),
    Rule("genus_and_look", "Variety",
         "Within the next {plan_layers.WINDOW} candidates of a layer's "
         "ranked list, a kind whose genus the plan already holds "
         "{plan_layers.GENUS_MAX} times, or whose look (flower colour and "
         "form) it holds {plan_layers.LOOK_MAX} times, waits. Before rank, "
         "a kind that flowers in a month the plan has no flower in comes "
         "first, then one that spreads at least "
         "{plan_cover.MIN_SPREAD_M:g} m, then a genus the plan does not "
         "hold.",
         "Since V3.80; the look since V3.88",
         "A plan should be the best plants for the site spread over the year "
         "and over more than three genera; a look-alike adds a name to the "
         "list and nothing a person sees (five yellow goldenrod plumes "
         "across three genera)."),
    Rule("too_big", "Variety",
         "A species is not planted where its grown footprint would take more "
         "than {rules.MAX_FOOTPRINT_SHARE:.0%} of the ground, or where it "
         "would grow taller than {rules.MAX_HEIGHT_PER_SIDE:g} times the "
         "side of a square of the site's area.",
         "Since V2.85 (the footprint) and V2.86 (the height)",
         "A single Bur Oak reserved nearly every anchor of a 216 m² yard; a "
         "narrow crown let a 25 m Lodgepole Pine into one."),
    Rule("rust", "Variety",
         "A plan never holds both a juniper and a saskatoon or hawthorn. "
         "{rust_hosts.RISK}. What fills the ground comes from the side the "
         "plan is on, and what is taken out is planted again.",
         "Since V3.79 (F169; planted again since V5.25)",
         "The owner's answer to V3.77's decisions.",
         also=("rust_hosts.GENERA",)),
    Rule("communities", "Variety",
         "A community is extra kinds, placed as one and kept out of the "
         "drifts: planned only where some bed has room for it, all of them "
         "at most {plan_layers.COMMUNITY_SHARE:.0%} of the plants, and none "
         "whose one pocket would be more than "
         "{plan_layers.COMMUNITY_MAX_SHARE:.0%} of the plan. One community "
         "is placed twice where the ground holds {rules.MIX_ROOM[0]} "
         "anchors; a mix of them goes in a pocket each, one more at "
         "{rules.MIX_ROOM[0]} anchors and two more at {rules.MIX_ROOM[1]}, "
         "at most {rules.MAX_MIX_POCKETS}.",
         "Pockets since V2.23; the room and the shares since V3.80",
         "A community counted but never fitted left a back bed two kinds; on "
         "the whole lot's anchors three pockets were planned in one front "
         "bed, and placed last none fitted."),
    # ── Layers ──
    Rule("layer_share", "Layers",
         "The woody, ground and grass layers each take about "
         "{plan_layers.LAYER_SHARE:.0%} of a plan's kinds, at least one each "
         "where the plants on offer have one; the wildflowers take the rest.",
         "Since V3.80",
         "A layered planting's proportions (Rainer & West, Planting in a "
         "Post-Wild World, 2015: structural plants a minority, theme flowers "
         "and a ground layer the rest), counted in kinds.",
         also=("plan_layers.LAYERS",)),
    Rule("grasses", "Layers",
         "In a pollinator plan grasses, sedges and rushes are let in as a "
         "minority: at most {plan_layers.GRASS_SHARE:.0%} of its plants, its "
         "meadow's included, and its meadow "
         "{rules.POLLINATOR_GRASS_PARTS} part grass to one part each "
         "wildflower, where other plans' are {rules.MEADOW_GRASS_PARTS} "
         "parts grass.",
         "Since V3.80",
         "The owner, V3.80, on grasses in a pollinator plan: \"Yes, a "
         "minority\". They stand for structure, winter cover and nest "
         "material; the catalogue records almost no caterpillar on a grass "
         "here (P9).",
         also=("plan_layers.GRASS_TYPES",)),
    Rule("tall", "Layers",
         "Tall herbaceous plants ({bed_composition.STRUCTURE_M:g} m and up "
         "grown) are at most {plan_layers.TALL_SHARE:.0%} of a composed "
         "plan's plants, in the density pass and the fill.",
         "Since V3.88",
         "The sources put a planting's structure layer at about a tenth of "
         "its plants; plans ranked for wildlife held a third or more, more "
         "than a bed has a back for."),
    Rule("woody", "Layers",
         "Trees and shrubs carry at most "
         "{plan_layers.WOODY_COVER_SHARE:.0%} of the cover a plan aims at; "
         "where the density pass multiplies them, trees, shrubs and vines "
         "take at most {rules.WOODY_SHARE:.0%} of the ground by grown "
         "footprint (spacing squared).",
         "The footprint since V2.85 (F155), the cover since V3.80",
         "Weighting alone gave a 216 m² yard ten chokecherries, eleven "
         "saskatoons and seventeen honeysuckle vines; at 40% cover a Pin "
         "Cherry, a Chokecherry and a willow were 65% of the cover.",
         also=("rules.WOODY_TYPES",)),
    Rule("meadow", "Layers",
         "Any plan but a front yard's holds a meadow where its plants allow: "
         "one interleaved stand of a low grass and wildflowers, or "
         "wildflowers alone, mixed from the {rules.MEADOW_POOL} best-ranked "
         "plants (lower kinds from those down to {rules.MEADOW_RESERVE} when "
         "the top ones are tall), sized at {rules.MEADOW_SHARE:.0%} of the "
         "plants the plan aims at and held between {rules.MEADOW_PLANTS[0]} "
         "and {rules.MEADOW_PLANTS[1]} plants.",
         "Since V2.85; low since V3.88",
         "The matrix of Rainer & West's layers. A stand of 1.8 m asters "
         "through 30 cm grama had put a plan's tallest plants along a bed's "
         "front.",
         also=("rules.MEADOW_MATRIX_TYPES", "rules.MEADOW_FORB_TYPES")),
    Rule("layer_order", "Layers",
         "Plants are placed layer by layer: trees first, then shrubs, vines, "
         "grasses, wildflowers, roots, and the ground layer last. A tree "
         "{rules.CANOPY_TREE_M:g} m or taller draws what comes after it: "
         "cells from {rules.DRIPLINE_RING[0]:g} to "
         "{rules.DRIPLINE_RING[1]:g} times its crown's radius from it score "
         "{rules.DRIPLINE_BONUS:g} more.",
         "Since V1.51",
         "Canopy trees anchor first so the rest fill the spaces round them; "
         "the drip-line is the most productive zone under a canopy tree.",
         also=("rules.LAYER_ORDER",)),
    Rule("back_yard", "Layers",
         "A back yard's plan adds a brush pile and a bee hotel, each where "
         "the plan is most open: the spot farthest from any plant or "
         "structure.",
         "Since V3.29 (PY-7)",
         "Decision Y5 (docs/homeowner/07): at most two.",
         also=("plan_structures.BACK_YARD",)),
    # ── Where a plant stands ──
    Rule("new_beds", "Where a plant stands",
         "Asked for new beds, it lays them before it plans, along the lot "
         "line, the house's front wall and a shed: {bed_layout.SHARE:.0%} of "
         "the open ground and {bed_layout.MOST_M2:g} m² at most, none under "
         "{bed_layout.NARROWEST_M:g} m wide, {bed_layout.LAWN_M:g} m of lawn "
         "between two, {bed_layout.STREET_M:g} m mown along the street, "
         "{bed_layout.WALK_M:g} m to walk round the house, the way to the "
         "front door, to the garage's and down a deck's stairs left open, and "
         "no part of the yard shut off. A person sees them and says which to "
         "keep.",
         "Since V5.29 (F567); the garage's since V5.36 (F580), a deck's since "
         "V5.42 (F344)",
         "With no bed, a plan stood in the lawn and its plants read as "
         "weeds. A line drawn round its groups took in two thirds of a yard.",
         also=("bed_layout.MOST", "bed_layout.PASSAGE_M")),
    Rule("composed", "Where a plant stands",
         "A plant its bed gives a depth (in a plan with an outline, every "
         "plant but those of the next rule) takes the free cell that scores "
         "best on {rules.COMPOSED_WEIGHTS[0]:.0%} how well its ground suits "
         "it, {rules.COMPOSED_WEIGHTS[1]:.0%} how near the cell is to that "
         "depth, {rules.COMPOSED_WEIGHTS[2]:.0%} its place beside the drifts "
         "laid and {rules.COMPOSED_WEIGHTS[3]:.0%} room for its whole drift; "
         "with no site data, {rules.COMPOSED_NO_SITE[0]:.0%} depth, "
         "{rules.COMPOSED_NO_SITE[1]:.0%} place and "
         "{rules.COMPOSED_NO_SITE[2]:.0%} room.",
         "Since V3.88 (F301)",
         "The owner: \"Currently the designs lack intention.\" Ecology still "
         "weighs most, so a plant never goes where it would fail for the "
         "sake of its height."),
    Rule("cell_score", "Where a plant stands",
         "Trees, vines, water plants, a plant whose height is not recorded "
         "and a community's pockets take the free cell that scores best on "
         "{rules.SCORED_WEIGHTS[0]:.0%} how well its ground suits them, "
         "{rules.SCORED_WEIGHTS[1]:.0%} its looks and "
         "{rules.SCORED_WEIGHTS[2]:.0%} how far it is from what is placed, "
         "so plantings spread; so does every plant in a plan whose beds "
         "cannot be worked out.",
         "Since V1.51; the spread term since V2.20; for these alone since "
         "V3.88",
         "Before the spread term every plan crammed along the outline's "
         "north edge. Ecology spans the whole range while spread adds at "
         "most its weight, so a wet-obligate still beats the pull to dry "
         "ground."),
    Rule("ground_fit", "Where a plant stands",
         "How well a cell's ground suits a plant: its shade against the "
         "plant's sun {rules.FIT_WEIGHTS[0]:.0%}, its moisture (low ground "
         "wetter, a south slope drier) {rules.FIT_WEIGHTS[1]:.0%}, its slope "
         "{rules.FIT_WEIGHTS[2]:.0%}, and an edge for a plant that likes one "
         "{rules.FIT_WEIGHTS[3]:.0%}.",
         "Since V1.51",
         "Read off the site's own shade, heights and edges, worked out once "
         "a plan, so nothing is fetched while cells are scored.",
         also=("placement_score._shade_match",
               "placement_score._moisture_match",
               "placement_score._slope_suitability",
               "placement_score._edge_preference")),
    Rule("looks", "Where a plant stands",
         "A cell's looks: for a plant with a depth, joining a bed "
         "{rules.LOOK_WEIGHTS_FLAT[0]:.0%} and a repeat of its kind at a "
         "rhythmic distance {rules.LOOK_WEIGHTS_FLAT[1]:.0%}; for the rest, "
         "plants {rules.BORDER_TALL_M:g} m and over to the north and under "
         "{rules.BORDER_LOW_M:g} m to the south "
         "{rules.LOOK_WEIGHTS[0]:.0%}, joining {rules.LOOK_WEIGHTS[1]:.0%} "
         "and rhythm {rules.LOOK_WEIGHTS[2]:.0%}.",
         "Without the gradient since V3.88; the gradient's own release is "
         "not recorded",
         "Tall plants to the north shade none of the low ones; a plant with "
         "a depth in its bed is graded by that, not by north."),
    Rule("depth", "Where a plant stands",
         "A bed's front is where it is seen from: the street, a path, patio, "
         "deck or lawn, in a back yard the house, and with none known the "
         "sun's side ({bed_composition.SUN_SIDE:g}°). Its back is a fence, "
         "wall, hedge, building or a lot line not on the street, within "
         "{bed_composition.BACKDROP_M:g} m. Each kind stands at the depth of "
         "its height's rank among the plan's kinds, the lowest along the "
         "front.",
         "Since V3.88 (F301)",
         "Measured on four yards, the tallest flowers stood as often on the "
         "street edge as at the back.",
         also=("bed_composition.FRONT_DEPTH", "bed_composition.BACK_DEPTH",
               "bed_composition.DEPTH_TOLERANCE", "bed_composition.MISFIT")),
    Rule("roles", "Where a plant stands",
         "Shrubs, and herbaceous plants {bed_composition.STRUCTURE_M:g} m "
         "and up grown, are a bed's structure; plants under "
         "{bed_composition.GROUND_M:g} m are its ground layer, in long bands "
         "along the front; those between are its theme plants. Trees, vines "
         "and water plants keep their own rules.",
         "Since V3.88 (F301)",
         "The roles of the German mixed plantings, whose structure plants "
         "stand over 70 cm and whose ground-covering plants are 5 to 40 cm.",
         also=("bed_composition.OWN_RULES",)),
    Rule("sight_line", "Where a plant stands",
         "From a path, patio, deck or lawn a person drew, a plant may be "
         "{sight_lines.BASE_M:g} m tall at the edge and "
         "{sight_lines.SIGHT:.2f} m taller for each metre farther in.",
         "Since V3.89 (F304)",
         "The owner, V3.89: \"So the height is considered for these vantage "
         "points.\" Extension guides put a border's tallest plant at two "
         "thirds of its width."),
    Rule("lot_line", "Where a plant stands",
         "A tree or a shrub stands half its grown width inside the lot line, "
         "so its crown stays in the yard. Where the bed is not deep enough "
         "for that it stands in the middle of it, in the deepest part there "
         "is. A stem moved in keeps {lot_line.APART:g} of its spacing from "
         "the next; one of a group that finds no such place is left out where "
         "more than {lot_line.HANG:.0%} of its reach would be over the line.",
         "Since V5.13 (F446)",
         "On four city lots two thirds of the plans' big shrubs stood "
         "with their crowns over the line, by up to 2 m: through the fence, "
         "and the neighbour's to cut. Half the grown width is what extension "
         "services answer when they are asked.",
         also=("lot_line.WOODY", "lot_line.NEAR_M")),
    Rule("the_beds", "Where a plant stands",
         "With beds drawn, a plan plants them and nothing beside them, "
         "however narrow: where its grid has no spot in a bed it looks "
         "again, to every {exclusion.SPOT_STEPS_M[2]:g} m. A lawn gives way "
         "to a bed drawn on it, and paving to a raised bed; a path through a "
         "bed stays a path, and a patch of lawn left in a bed stays lawn. A "
         "bed that reaches past the outline by {exclusion.OUTSIDE_M2:g} m² or "
         "more (a boulevard's garden) is planted too. Beds with no open "
         "ground at all are said to have none. Nobody is taken to stand in a "
         "bed to look at it, nor on a strip of lawn under "
         "{sight_lines.STAND_M:g} m wide between it and its fence.",
         "V3.28 (PY-2); small beds, beds on a lawn and beds past the outline "
         "V5.13 (F467, F468)",
         "In a strip 40 cm wide 12 plants of 18 stood out on the lawn. A bed "
         "in the middle of a drawn lawn was read as lawn: a plan put 6 kinds "
         "in 40 m², nearly all under 20 cm, where it now puts 15.",
         also=("exclusion.SPOT_STEPS_M",)),
    Rule("the_way", "Where a plant stands",
         "A plan for anywhere in the yard leaves the way past a building "
         "open. Where the ground beside its wall is {exclusion.SIDE_M:g} m "
         "wide or less, {exclusion.WAY_M:g} m along the wall stays clear, and "
         "all of it where less than {exclusion.ROW_M:g} m would be left "
         "beside that. Not where it is under {exclusion.WAY_LONG_M:g} m long, "
         "nor where a path is drawn, nor where it would be half of the open "
         "ground. A bed drawn there is planted.",
         "V5.13 (F472)",
         "A plan lays no path, and 130 of the 300 plants of one stood in the "
         "two metres beside a house, the only way to its back yard. Of 576 "
         "real lots 98 in 100 have a side of 3 m or less."),
    Rule("under_trees", "Where a plant stands",
         "The ground under a tree already in the yard is planted by a rule of "
         "its own, before the rest: with herbaceous plants "
         "{under_trees.MAX_HEIGHT_M:g} m tall or less that take the shade "
         "there and ground that dries, those recorded for full shade first; "
         "about one kind to {under_trees.M2_PER_KIND:g} m², "
         "{under_trees.MAX_KINDS} at most, each in patches of about "
         "{under_trees.M2_PER_PATCH:g} m², to the cover asked for. The trunk "
         "keeps clear {exclusion.TRUNK_SHARE:.0%} of the crown's radius, and "
         "{exclusion.TRUNK_MIN_M:g} m at least. Trees, shrubs and the drifts "
         "of the rest of the plan keep out of the whole crown. Under a "
         "conifer, or a tree lower than {exclusion.UNDER_FROM_M:g} m, "
         "nothing is planted.",
         "Since V5.13 (F463)",
         "A bed round the front yard's own tree came back with a bare circle "
         "as wide as its crown. The caterpillars a tree feeds drop to pupate "
         "in the leaf litter and low plants under it. Small plants between "
         "the roots do an established tree no harm; a shrub's hole does. A "
         "conifer is best left its low branches and its ground.",
         also=("under_trees.PER_PATCH", "under_trees.MIN_PIECE_M2",
               "under_trees.EDGE_M", "under_trees.TIGHTEN")),
    Rule("street_band", "Where a plant stands",
         "A front yard keeps a {street_band.DEPTH_M:g} m band along the "
         "street for plants no taller than {street_band.MAX_HEIGHT_M:g} m "
         "that stay where they are put, in drifts of {street_band.DRIFT} at "
         "{street_band.SPACING_M:g} m. What stands less than half that from "
         "one of them makes room for it, unless it is of that kind or the "
         "plan's last of its own, and the rest of the plan leaves the band "
         "its share of the cover, half of it at most. Then each plant "
         "{street_band.TALL_M:g} m or taller in the street's half trades "
         "places with a short one in the back half, the tallest nearest the "
         "street first, so a passer-by sees the whole planting.",
         "Since V3.29 (PY-7; the room and the share since V5.25)",
         "A front yard is read from the sidewalk, and a planting there "
         "survives when it looks meant (Nassauer's cues to care)."),
    # ── How a drift is laid ──
    Rule("drifts", "How a drift is laid",
         "A kind repeats as drifts, not one mass: at most "
         "{rules.DRIFT_MAX[tree]} trees and {rules.DRIFT_MAX[shrub]} shrubs "
         "to a group and {rules.DRIFT_MAX_DEFAULT} of anything else; in "
         "composed beds by role, {bed_composition.DRIFT_CAP[structure]} "
         "structure plants, {bed_composition.DRIFT_CAP[theme]} theme plants "
         "and {bed_composition.DRIFT_CAP[ground]} of the ground layer.",
         "Since V2.20; by role since V3.88",
         "Masses repeated in rhythm (Rainer and West); Hansen and Stahl's "
         "sociability, as a German planting paper quotes it."),
    Rule("drift_shape", "How a drift is laid",
         "A drift is longer than it is wide, by role: "
         "{bed_composition.ASPECT[structure]:g} times for a structure "
         "plant's clump, {bed_composition.ASPECT[theme]:g} for a theme "
         "drift, {bed_composition.ASPECT[ground]:g} for a band of the ground "
         "layer; it runs along the bed, turned at most "
         "{bed_composition.BEARING_JITTER_DEG:g}° from it.",
         "Since V3.88 (F301)",
         "So the front is a band of low plants and the drifts overlap as "
         "seen from the front, as Jekyll drew them."),
    Rule("touching", "How a drift is laid",
         "Drifts touch and interlock at their edges: a drift's plant is laid "
         "no nearer one already placed than {bed_composition.CROWD:g} of the "
         "two plants' spacings, and one that would be moves to its own "
         "drift's edge. A mixed stand is graded low to tall from its front, "
         "each spot's depth taken give or take "
         "{bed_composition.MINGLE:g}, so its plants mingle where they meet.",
         "Since V3.88 (F301)",
         "0.85 cost the front yard plants and massing; 0.7 kept both.",
         also=("bed_composition.MASS_REACH",)),
    Rule("fill_clumps", "How a drift is laid",
         "The fill grows the plan's own drifts first, the "
         "{bed_composition.GROW_KINDS} widest at a time, then knits the last "
         "gaps with {bed_composition.MATRIX_KINDS} kinds, one for each third "
         "of a bed's depth, adding a structure plant alone, a theme plant in "
         "runs of {bed_composition.FILL_RUN[theme]} and the ground layer in "
         "runs of {bed_composition.FILL_RUN[ground]}. A kind the plan has "
         "none of starts only where the nearest plant is "
         "{open_ground.SEED_ROOM:g} times the room the two need.",
         "Since V3.88 (F301)",
         "Started in any gap, 26 of 27 new kinds stayed one plant.",
         also=("open_ground.RUN_ROOM", "open_ground.BUD_STEPS")),
    # ── Mending ──
    Rule("repairs", "Mending",
         "Once placed, a plan is mended at most "
         "{design_critic._MAX_REPAIRS} times, each on open ground: a "
         "keystone species if it has none, a caterpillar host if it has "
         "none, plants flowering in months nothing else does.",
         "Since V1.62",
         "The critic mends gaps; it does not take over the design (P8)."),
    Rule("shade_trade", "Mending",
         "A plant that would stand in more shade from a building or a tree "
         "already there than its recorded needs take becomes a kind of the "
         "same layer that takes it, where it stands: the plan's own kinds "
         "first, and at most {plan_shade.TALLER_TIMES:g} times as tall or "
         "{plan_shade.TALLER_M:g} m taller where one is to be had. Where "
         "nothing takes it the plant is left out. If that bares "
         "{plan_cover.SHORT_BY:.0%} of the ground or more, it is filled "
         "again, each plant in light that it takes.",
         "Since V3.52 (F264); filled again since V5.13 (F448)",
         "Sun plants put where the house shades the ground most of the day "
         "were gone by the fifth summer in the app's own 3D view. The kinds "
         "that take shade are fewer and narrower: a narrow lot between two "
         "tall houses fell from 70% cover to 50.",
         also=("plan_shade.SHORTER_SHARE", "plan_shade.PASSES",
               "plan_shade.JUDGED_YEAR", "plan_shade.SPOT_M")),
)


# ── Reading and writing the rules out ──────────────────────────────────────

def _module(short: str):
    return importlib.import_module(MODULES[short])


def fields(rule: Rule) -> list:
    """The names a rule's sentence reads, ``module.NAME``, an index dropped:
    ``rules.DRIFT_MAX[tree]`` is ``rules.DRIFT_MAX``."""
    out = []
    for _, field, _, _ in string.Formatter().parse(rule.says):
        if field:
            out.append(field.split("[")[0])
    return out


def names(rule: Rule) -> list:
    """Every ``module.NAME`` a rule rests on, its sentence's and ``also``'s,
    each once, in order."""
    seen: list = []
    for n in fields(rule) + list(rule.also):
        if n not in seen:
            seen.append(n)
    return seen


def resolve(name: str):
    """The live object ``module.NAME`` names."""
    short, attr = name.split(".", 1)
    return getattr(_module(short), attr)


def say(rule: Rule) -> str:
    """The rule's sentence with its numbers as the code has them now."""
    shorts = {n.split(".")[0] for n in fields(rule)}
    mods = {short: _module(short) for short in shorts}
    return string.Formatter().vformat(rule.says, (), mods)


def _code(name: str) -> str:
    short, attr = name.split(".", 1)
    return f"`{MODULES[short].split('.')[-1]}.{attr}`"


def markdown() -> str:
    """``docs/PLANTING_RULES.md``: every rule by group, with its reason,
    when it was set and where its numbers live."""
    out = [
        "# The rules Plan My Yard plans by",
        "",
        "*Made from `src/planting_rules.py` (F23, V4.42) by "
        "`python -m src.planting_rules > docs/PLANTING_RULES.md`: change a "
        "rule there, never here. `tests/test_planting_rules.py` fails when "
        "this file and the code differ.*",
        "",
        "A plan is what these rules make of a yard: its ground, its beds and "
        "the plants that fit it (principle 1, *encode generative rules, not "
        "fixed layouts*). Every number below is read from the code that "
        "plans. Each is a judgement with its reason, not a measurement, and "
        "each is the owner's to change. A plan cannot yet be made by other "
        "rules than these (F380).",
        "",
    ]
    for group in GROUPS:
        out += [f"## {group}", ""]
        for rule in (r for r in RULES if r.group == group):
            where = ", ".join(_code(n) for n in names(rule))
            out += [f"- **{say(rule)}**",
                    f"  {rule.why} *{rule.since}. In {where}.*", ""]
    return "\n".join(out).rstrip() + "\n"


if __name__ == "__main__":
    import sys
    sys.stdout.write(markdown())
