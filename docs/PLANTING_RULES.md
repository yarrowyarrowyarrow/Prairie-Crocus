# The rules Plan My Yard plans by

*Made from `src/planting_rules.py` (F23, V4.42) by `python -m src.planting_rules > docs/PLANTING_RULES.md`: change a rule there, never here. `tests/test_planting_rules.py` fails when this file and the code differ.*

A plan is what these rules make of a yard: its ground, its beds and the plants that fit it (principle 1, *encode generative rules, not fixed layouts*). Every number below is read from the code that plans. Each is a judgement with its reason, not a measurement, and each is the owner's to change. A plan cannot yet be made by other rules than these (F380).

## What is offered

- **A plan offers native plants only: native to the province the pin is in, where the catalogue records the province, else those the catalogue's own native flag marks. With the region's natives-only goal ticked, only those its pack lists as native near the pin. When the yard and the goals leave no plant, the goals are let go first, then the yard's other filters but that list; a native rule holds at every step.**
  Before V2.85 a goal with a filter of its own (pollinators, pet-safe) dropped the native requirement, and one province's flag was read wherever the pin was: a yard could be handed a plant native only to the next province (Bur Oak was), and a yard there could never get one. *The province since V2.85 (F154); the region's list since V3.12 (F220), the pin's own pack's since V3.24. In `llm_design._site_filters`, `llm_design._native_default`, `llm_design._without_superseded_native`, `plan_leaves_out.refusals`.*

- **A plan leaves out every plant rated highly poisonous to people, and everything a ticked box says to leave out (poisonous to pets or people at all, known to spread, hard to buy), at every step that chooses a plant, communities and repairs included. Only an animal the person chose, whose young eat nothing else here, lifts the first; nothing lifts a box.**
  All seven default plans the V5.04 review made of 106 m² or more held Spreading Dogbane, up to 36 of it, and none said what it is; with the people's box ticked a plan still held Golden Bean, brought by a community nobody had checked. The rating decides, not a list of names. Most plants have no record either way and are kept: a blank is not a promise (P9). *The boxes since V1.44, and at every step since V5.05 (F410), with the plan's own rule. In `plan_leaves_out.OWN_RULE`, `plan_leaves_out.BOXES`, `plan_leaves_out.needed`.*

- **Plants come in the plant list's own order. When the pin is in a region pack's area its bands come first: top picks, good picks, little recorded, then plants for a pond and plants not native around the pin. Within a band a plant recorded near the yard comes first, then what a plant feeds (its Impact), then a plant a local seller lists.**
  The owner: the plants "should focus on and lead with those making the greatest impact ecologically and most feasibly to plant". Until V3.26 every list a beginner saw first was A to Z. *Since V3.26 (the bands, PR-6); recorded near since V2.85. In `plant_priority.assess`, `plant_priority.BANDS`, `llm_design._priority`, `site_fit.locality_rank`.*

- **A plant with no record near the yard ranks level with one recorded only elsewhere, and none is left out for it: an empty map square is not an absence.**
  A keystone species nobody has recorded within a hundred kilometres is a worse suggestion for a yard than a good one somebody has; a ranking, never a filter (P9). *Since V2.85 (F154). In `site_fit.locality_rank`.*

- **The ranked plants are taken in turn from the habit buckets (wildflowers and herbs; grasses, sedges and rushes; shrubs; trees; groundcovers, vines and ferns), so the first picks span the layers. Water plants and plants of no known habit come last.**
  Before, the planner took the first plants of the catalogue in alphabetical order. *Since V2.20. In `planting_rules.OFFLINE_BUCKETS`.*

- **A plant hard to find for sale waits until every bucket has given its good picks, and so does an aquatic plant or one of high water needs, unless what it feeds outweighs the wet: a keystone species counts 3, a caterpillar host 2, a pollinator plant 1, bird food 1, the wet -6.**
  With no site moisture known, a design does not gamble on a bog (P9). The owner, V3.14: "more focus on getting the most useful and available plants into the designs". *Since V2.20; hard to find since V3.14. In `planting_rules.VALUE_POINTS`, `planting_rules.WET_PENALTY`.*

- **Up to 3 seeded communities are chosen for how they fit: +2 for each goal their name or description answers, +3 once for the region's own words; and among those that fit, +1 when every member is sold, -1 with one rarely sold, -2 with more than 33% rarely sold.**
  A community is placed whole, so one rare member is a plant the owner cannot buy; availability alone never picks one. *What can be bought since V3.14; the scores' first release is not recorded. In `planting_rules.MAX_COMMUNITIES`, `planting_rules.COMMUNITY_POINTS`, `planting_rules.MANY_RARE`.*

- **A community is offered when every plant in it is native here and its centre plant fits the ground. It is planted without the plants the plan leaves out, while its centre plant stays and no more than 33% of its plants go; past that it is not planted at all.**
  Refusing a community for any one plant cost the default plan both its flower borders, over three Blanketflowers, and put a berry hedge in their place. Planting one however much it lost gave a Peavine & Aster Thicket with no peavine in it. *Native since V2.85 (F154) and V3.12 (F220); the plants left out since V5.05 (F410). In `planting_rules.MAX_LEFT_OUT`, `plan_leaves_out.communities_for_site`, `plan_leaves_out.still_itself`.*

- **A community 75% or more of whose plants are recorded for wet ground, and not for dry, is planted only at wet ground: its edge within 2 m of a pond, a rain garden or a swale somebody drew, or its middle within that of a spot where the fine heights say water stands or gathers. Where there is none, or no room there, it is left out, and the plan's other plants have its place.**
  With plants known to spread and to poison pets left out, the first plan of a 200 m² yard held fifteen asters of a wet meadow where nothing was known to be wet (P9). *Since V5.48 (F422). In `planting_rules.WET_COMMUNITY`, `planting_rules.WET_REACH_M`, `wet_ground.ground_of`, `wet_ground.WetGround`.*

## How many

- **A plan aims to cover a share of the ground it plants, once grown: 70% for Fill it now, 40% for Over two or three summers; at the advanced densities, sparse 25%, balanced 45%, full 70%.**
  The density setting had changed how many plants a plan placed and not how much of the bed they covered: 31%, 32% and 34% at sparse, balanced and full on a 15 x 10 m yard. *Since V3.28 (PY-4). In `plan_cover.COVER_TARGETS`.*

- **The density pass places at most 300 plants at full density, and fewer in proportion below it (sparse is 30% against full's 90%); the fill to a cover stops at 300 plants whatever the answer.**
  A plan is a start the person refines, not thousands of markers that stall the map; scaled, sparse stays below balanced and full at any size. *Since V1.50; scaled by density since V2.85. In `planting_rules.MAX_GENERATED_PLANTS`, `planting_rules.DENSITY_FRACTION`.*

- **Where the ground a plan plants measures nothing, so no cover can size it, the density pass fills the outline at 1 plant to the square metre at full density and at 30% and 60% of that at sparse and balanced.**
  Counted in anchor cells before, a unit that meant one plant per 36 m²; a naturalistic home planting runs about one plant to the square metre once its drifts fill in. *Since V2.85; the cover sizes every other plan since V3.80. In `planting_rules.PLANTS_PER_M2`, `planting_rules.DENSITY_FRACTION`.*

- **The density pass grows a tree's quantity by 1, a shrub's or vine's by 2 and anything else's by 4 in each round.**
  So density fills the ground with the herbaceous matrix and drifts, not with equal numbers of every habit. *Since V2.20. In `planting_rules.HABIT_WEIGHTS`, `planting_rules.HABIT_WEIGHT_DEFAULT`.*

- **Groups are anchored on a grid of 6 m. On ground smaller than 36 such cells the grid tightens, never below 2.5 m; in drawn beds it is laid fine enough for 2 anchors to each of the plan's groups, never below 1.25 m. A plant with no spacing recorded is given 6 m.**
  The 6 m grid suits acreage and starved a yard: a 216 m² front yard was six cells, and a plan placed two plants. *Since V2.85 (small lots) and V3.28 (beds). In `planting_rules.ANCHOR_SPACING_M`, `planting_rules.SMALL_LOT_ANCHORS`, `planting_rules.MIN_ANCHOR_SPACING_M`, `planting_rules.BED_ANCHORS_PER_GROUP`, `planting_rules.MIN_BED_ANCHOR_SPACING_M`.*

- **Short of its cover after placing, a plan fills with its own low and middle plants and the best-ranked dry plants of its pool, herbaceous only and the widest first: 4 kinds taking turns, from the 12 best-ranked and, where those find no more room, from the next 12 and so on, passing over a plant that spreads less than 0.4 m once grown while bigger ones are on offer. A spot that adds less than 10% of a plant's own spread in new cover is not open ground.**
  A fill that could take shrubs filled a yard with 4.5 m chokecherries; 64 violets, 22 cm each, added 2 m² to a 150 m² yard. A dozen that were all tall, or all at their share, left a third of a bed bare with sixty more plants on the list. *Since V3.28 (PY-4); the widest first since V3.29, down the whole list since V5.13. In `plan_cover.FILLER_KINDS`, `plan_cover.POOL_FILLERS`, `plan_cover.MIN_SPREAD_M`, `plan_cover.MIN_GAIN`, `plan_cover.FILLER_TYPES`.*

- **Of several drawn beds none is planted past the cover asked for while another is short of it and has room, and a plan is not done while one of them is short by 5% of its ground and takes more. Of what a bed is owed the crowns of its trees and shrubs count for 50% at most: flowers, grasses and groundcovers are the rest, and the next shrub goes to a bed with fewer.**
  A plan stopped when its ground as a whole had enough. Planned for Over two or three summers, a yard of six beds had 101 of its 127 plants in the two at the front, and 5% of its side strip and 4% of its back bed covered. And with a shrub's grown crown for all of a bed's share, one Chokecherry stood in 30 m² of bare soil. *Since V5.13 (F477, F484). In `plan_cover.SHORT_BY`, `plan_layers.WOODY_COVER_SHARE`, `bed_shares.BedShares`.*

- **A plan given a budget costs no more than it, at the middle of its plants' price ranges. The money goes by size to the open ground, the ground under trees already there and a rain garden; a front yard's street edge takes at most 33% of the open ground's. The open ground is planned to the largest share of its cover the money buys: fewer kinds, two at least, still in groups, and none of which one plant costs more than 20% of the budget while others are on offer. Money for fewer than 7 groups of 3 goes on low flowers and a groundcover. The plan's review adds at most a plant for each 8, and what the last steps add past the budget comes back out of the biggest groups. A budget that covers the plan changes nothing.**
  One plant of each kind was held to the budget and its groups were not: $100 for a large yard came back as 202 plants at about $2,450. A plan with any budget was never filled, so $5,000 bought 28 plants for a bed that gets 55 with none. *Since V5.13 (F466). In `plan_budget.EDGE_SHARE`, `plan_budget.ONE_PLANT_SHARE`, `plan_layers.MIN_KINDS`, `plan_layers.MIN_DRIFT`, `plan_budget.PLANTS_A_REPAIR`, `plan_budget.afford`, `plan_budget.few`, `plan_budget.keep_to`.*

- **A plan asked for berries chooses only plants with fruit or nuts to pick. What the fill adds to them comes from the yard's other plants too, none of them recorded as poisonous to people.**
  Few berries are low enough to fill a bed: with every box ticked a plan was 68 strawberries and a third of the bed bare. A berry needs a bee to set fruit, and somebody will be picking there. *Since V5.13 (F447). In `plan_food.FRUIT`, `plan_food.PICKED_AMONG`.*

## Variety

- **One kind of plant for about every 2.5 m² of ground planted, from 7 to 24 kinds, and never more kinds than the plants can make groups of 3 of. A plan short of room drops its last-ranked kinds, keeping at least 4.**
  The owner asked for the example "more varied"; seven kinds was the whole rule before. *Since V3.80. In `plan_layers.M2_PER_KIND`, `plan_layers.MIN_KINDS`, `plan_layers.MAX_KINDS`, `plan_layers.MIN_DRIFT`, `planting_rules.FEWEST_KINDS`.*

- **Once a plan has 4 kinds, the density pass grows none past 2 times its fair share of the plants (25% of them in a plan no cover sizes), never capping one below 9; the fill grows none past 15% of the plants, or 3 times the average share where that is more.**
  With twenty kinds a quarter of the plan was five times a fair share; growing the drifts took one aster to 24 of 157 plants. *The fair share since V3.80, the fill's cap since V3.88; the flat share's release is not recorded. In `planting_rules.SHARE_KINDS`, `planting_rules.FAIR_SHARE_TIMES`, `planting_rules.ONE_KIND_SHARE`, `planting_rules.DRIFT_MAX_DEFAULT`, `plan_layers.KIND_SHARE`, `plan_layers.KIND_FAIR`.*

- **Within the next 6 candidates of a layer's ranked list, a kind whose genus the plan already holds 2 times, or whose look (flower colour and form) it holds 2 times, waits. Before rank, a kind that flowers in a month the plan has no flower in comes first, then one that spreads at least 0.4 m, then a genus the plan does not hold.**
  A plan should be the best plants for the site spread over the year and over more than three genera; a look-alike adds a name to the list and nothing a person sees (five yellow goldenrod plumes across three genera). *Since V3.80; the look since V3.88. In `plan_layers.WINDOW`, `plan_layers.GENUS_MAX`, `plan_layers.LOOK_MAX`, `plan_cover.MIN_SPREAD_M`.*

- **A species is not planted where its grown footprint would take more than 25% of the ground, or where it would grow taller than 1 times the side of a square of the site's area.**
  A single Bur Oak reserved nearly every anchor of a 216 m² yard; a narrow crown let a 25 m Lodgepole Pine into one. *Since V2.85 (the footprint) and V2.86 (the height). In `planting_rules.MAX_FOOTPRINT_SHARE`, `planting_rules.MAX_HEIGHT_PER_SIDE`.*

- **A plan never holds both a juniper and a saskatoon or hawthorn. Junipers carry a rust that spots saskatoon and hawthorn leaves and berries, and its spores travel hundreds of metres, so one yard cannot keep them apart. What fills the ground comes from the side the plan is on, and what is taken out is planted again.**
  The owner's answer to V3.77's decisions. *Since V3.79 (F169; planted again since V5.25). In `rust_hosts.RISK`, `rust_hosts.GENERA`.*

- **A community is extra kinds, placed as one and kept out of the drifts: planned only where some bed has room for it, all of them at most 30% of the plants, and none whose one pocket would be more than 50% of the plan. One community is placed twice where the ground holds 24 anchors; a mix of them goes in a pocket each, one more at 24 anchors and two more at 48, at most 12.**
  A community counted but never fitted left a back bed two kinds; on the whole lot's anchors three pockets were planned in one front bed, and placed last none fitted. *Pockets since V2.23; the room and the shares since V3.80. In `plan_layers.COMMUNITY_SHARE`, `plan_layers.COMMUNITY_MAX_SHARE`, `planting_rules.MIX_ROOM`, `planting_rules.MAX_MIX_POCKETS`.*

## Layers

- **The woody, ground and grass layers each take about 15% of a plan's kinds, at least one each where the plants on offer have one; the wildflowers take the rest.**
  A layered planting's proportions (Rainer & West, Planting in a Post-Wild World, 2015: structural plants a minority, theme flowers and a ground layer the rest), counted in kinds. *Since V3.80. In `plan_layers.LAYER_SHARE`, `plan_layers.LAYERS`.*

- **In a pollinator plan grasses, sedges and rushes are let in as a minority: at most 20% of its plants, its meadow's included, and its meadow 1 part grass to one part each wildflower, where other plans' are 3 parts grass.**
  The owner, V3.80, on grasses in a pollinator plan: "Yes, a minority". They stand for structure, winter cover and nest material; the catalogue records almost no caterpillar on a grass here (P9). *Since V3.80. In `plan_layers.GRASS_SHARE`, `planting_rules.POLLINATOR_GRASS_PARTS`, `planting_rules.MEADOW_GRASS_PARTS`, `plan_layers.GRASS_TYPES`.*

- **Tall herbaceous plants (0.9 m and up grown) are at most 20% of a composed plan's plants, in the density pass and the fill.**
  The sources put a planting's structure layer at about a tenth of its plants; plans ranked for wildlife held a third or more, more than a bed has a back for. *Since V3.88. In `bed_composition.STRUCTURE_M`, `plan_layers.TALL_SHARE`.*

- **Trees and shrubs carry at most 50% of the cover a plan aims at; where the density pass multiplies them, trees, shrubs and vines take at most 35% of the ground by grown footprint (spacing squared).**
  Weighting alone gave a 216 m² yard ten chokecherries, eleven saskatoons and seventeen honeysuckle vines; at 40% cover a Pin Cherry, a Chokecherry and a willow were 65% of the cover. *The footprint since V2.85 (F155), the cover since V3.80. In `plan_layers.WOODY_COVER_SHARE`, `planting_rules.WOODY_SHARE`, `planting_rules.WOODY_TYPES`.*

- **Any plan but a front yard's holds a meadow where its plants allow: one interleaved stand of a low grass and wildflowers, or wildflowers alone, mixed from the 14 best-ranked plants (lower kinds from those down to 42 when the top ones are tall), sized at 35% of the plants the plan aims at and held between 8 and 48 plants.**
  The matrix of Rainer & West's layers. A stand of 1.8 m asters through 30 cm grama had put a plan's tallest plants along a bed's front. *Since V2.85; low since V3.88. In `planting_rules.MEADOW_POOL`, `planting_rules.MEADOW_RESERVE`, `planting_rules.MEADOW_SHARE`, `planting_rules.MEADOW_PLANTS`, `planting_rules.MEADOW_MATRIX_TYPES`, `planting_rules.MEADOW_FORB_TYPES`.*

- **Plants are placed layer by layer: trees first, then shrubs, vines, grasses, wildflowers, roots, and the ground layer last. A tree 4 m or taller draws what comes after it: cells from 0.5 to 1.5 times its crown's radius from it score 0.2 more.**
  Canopy trees anchor first so the rest fill the spaces round them; the drip-line is the most productive zone under a canopy tree. *Since V1.51. In `planting_rules.CANOPY_TREE_M`, `planting_rules.DRIPLINE_RING`, `planting_rules.DRIPLINE_BONUS`, `planting_rules.LAYER_ORDER`.*

- **A back yard's plan adds a brush pile and a bee hotel, each where the plan is most open: the spot farthest from any plant or structure.**
  Decision Y5 (docs/homeowner/07): at most two. *Since V3.29 (PY-7). In `plan_structures.BACK_YARD`.*

## Where a plant stands

- **Asked for new beds, it lays them before it plans, along the lot line, the house's front wall and a shed: 30% of the open ground and 110 m² at most, none under 1.3 m wide, 2.4 m of lawn between two, 1 m mown along the street, 1.2 m to walk round the house, the way to the front door, to the garage's and down a deck's stairs left open, and no part of the yard shut off. A person sees them and says which to keep.**
  With no bed, a plan stood in the lawn and its plants read as weeds. A line drawn round its groups took in two thirds of a yard. *Since V5.29 (F567); the garage's since V5.36 (F580), a deck's since V5.42 (F344). In `bed_layout.SHARE`, `bed_layout.MOST_M2`, `bed_layout.NARROWEST_M`, `bed_layout.LAWN_M`, `bed_layout.STREET_M`, `bed_layout.WALK_M`, `bed_layout.MOST`, `bed_layout.PASSAGE_M`.*

- **A plant its bed gives a depth (in a plan with an outline, every plant but those of the next rule) takes the free cell that scores best on 45% how well its ground suits it, 30% how near the cell is to that depth, 5% its place beside the drifts laid and 20% room for its whole drift; with no site data, 65% depth, 10% place and 25% room.**
  The owner: "Currently the designs lack intention." Ecology still weighs most, so a plant never goes where it would fail for the sake of its height. *Since V3.88 (F301). In `planting_rules.COMPOSED_WEIGHTS`, `planting_rules.COMPOSED_NO_SITE`.*

- **Trees, vines, water plants, a plant whose height is not recorded and a community's pockets take the free cell that scores best on 65% how well its ground suits them, 15% its looks and 20% how far it is from what is placed, so plantings spread; so does every plant in a plan whose beds cannot be worked out.**
  Before the spread term every plan crammed along the outline's north edge. Ecology spans the whole range while spread adds at most its weight, so a wet-obligate still beats the pull to dry ground. *Since V1.51; the spread term since V2.20; for these alone since V3.88. In `planting_rules.SCORED_WEIGHTS`.*

- **How well a cell's ground suits a plant: its shade against the plant's sun 35%, its moisture (low ground wetter, a south slope drier) 35%, its slope 15%, and an edge for a plant that likes one 15%.**
  Read off the site's own shade, heights and edges, worked out once a plan, so nothing is fetched while cells are scored. *Since V1.51. In `planting_rules.FIT_WEIGHTS`, `placement_score._shade_match`, `placement_score._moisture_match`, `placement_score._slope_suitability`, `placement_score._edge_preference`.*

- **A cell's looks: for a plant with a depth, joining a bed 58% and a repeat of its kind at a rhythmic distance 42%; for the rest, plants 3 m and over to the north and under 1 m to the south 40%, joining 35% and rhythm 25%.**
  Tall plants to the north shade none of the low ones; a plant with a depth in its bed is graded by that, not by north. *Without the gradient since V3.88; the gradient's own release is not recorded. In `planting_rules.LOOK_WEIGHTS_FLAT`, `planting_rules.BORDER_TALL_M`, `planting_rules.BORDER_LOW_M`, `planting_rules.LOOK_WEIGHTS`.*

- **A bed's front is where it is seen from: the street, a path, patio, deck or lawn, in a back yard the house, and with none known the sun's side (180°). Its back is a fence, wall, hedge, building or a lot line not on the street, within 1.5 m. Each kind stands at the depth of its height's rank among the plan's kinds, the lowest along the front.**
  Measured on four yards, the tallest flowers stood as often on the street edge as at the back. *Since V3.88 (F301). In `bed_composition.SUN_SIDE`, `bed_composition.BACKDROP_M`, `bed_composition.FRONT_DEPTH`, `bed_composition.BACK_DEPTH`, `bed_composition.DEPTH_TOLERANCE`, `bed_composition.MISFIT`.*

- **Shrubs, and herbaceous plants 0.9 m and up grown, are a bed's structure; plants under 0.4 m are its ground layer, in long bands along the front; those between are its theme plants. Trees, vines and water plants keep their own rules.**
  The roles of the German mixed plantings, whose structure plants stand over 70 cm and whose ground-covering plants are 5 to 40 cm. *Since V3.88 (F301). In `bed_composition.STRUCTURE_M`, `bed_composition.GROUND_M`, `bed_composition.OWN_RULES`.*

- **From a path, patio, deck or lawn a person drew, a plant may be 0.2 m tall at the edge and 0.67 m taller for each metre farther in.**
  The owner, V3.89: "So the height is considered for these vantage points." Extension guides put a border's tallest plant at two thirds of its width. *Since V3.89 (F304). In `sight_lines.BASE_M`, `sight_lines.SIGHT`.*

- **A tree or a shrub stands half its grown width inside the lot line, so its crown stays in the yard. Where the bed is not deep enough for that it stands in the middle of it, in the deepest part there is. A stem moved in keeps 0.7 of its spacing from the next; one of a group that finds no such place is left out where more than 50% of its reach would be over the line.**
  On four city lots two thirds of the plans' big shrubs stood with their crowns over the line, by up to 2 m: through the fence, and the neighbour's to cut. Half the grown width is what extension services answer when they are asked. *Since V5.13 (F446). In `lot_line.APART`, `lot_line.HANG`, `lot_line.WOODY`, `lot_line.NEAR_M`.*

- **With beds drawn, a plan plants them and nothing beside them, however narrow: where its grid has no spot in a bed it looks again, to every 0.12 m. A lawn gives way to a bed drawn on it, and paving to a raised bed; a path through a bed stays a path, and a patch of lawn left in a bed stays lawn. A bed that reaches past the outline by 1 m² or more (a boulevard's garden) is planted too. Beds with no open ground at all are said to have none. Nobody is taken to stand in a bed to look at it, nor on a strip of lawn under 0.4 m wide between it and its fence.**
  In a strip 40 cm wide 12 plants of 18 stood out on the lawn. A bed in the middle of a drawn lawn was read as lawn: a plan put 6 kinds in 40 m², nearly all under 20 cm, where it now puts 15. *V3.28 (PY-2); small beds, beds on a lawn and beds past the outline V5.13 (F467, F468). In `exclusion.SPOT_STEPS_M`, `exclusion.OUTSIDE_M2`, `sight_lines.STAND_M`.*

- **A plan for anywhere in the yard leaves the way past a building open. Where the ground beside its wall is 3 m wide or less, 0.9 m along the wall stays clear, and all of it where less than 0.7 m would be left beside that. Not where it is under 3 m long, nor where a path is drawn, nor where it would be half of the open ground. A bed drawn there is planted.**
  A plan lays no path, and 130 of the 300 plants of one stood in the two metres beside a house, the only way to its back yard. Of 576 real lots 98 in 100 have a side of 3 m or less. *V5.13 (F472). In `exclusion.SIDE_M`, `exclusion.WAY_M`, `exclusion.ROW_M`, `exclusion.WAY_LONG_M`.*

- **The ground under a tree already in the yard is planted by a rule of its own, before the rest: with herbaceous plants 0.6 m tall or less that take the shade there and ground that dries, those recorded for full shade first; about one kind to 4 m², 6 at most, each in patches of about 5 m², to the cover asked for. The trunk keeps clear 15% of the crown's radius, and 0.6 m at least. Trees, shrubs and the drifts of the rest of the plan keep out of the whole crown. Under a conifer, or a tree lower than 2.5 m, nothing is planted.**
  A bed round the front yard's own tree came back with a bare circle as wide as its crown. The caterpillars a tree feeds drop to pupate in the leaf litter and low plants under it. Small plants between the roots do an established tree no harm; a shrub's hole does. A conifer is best left its low branches and its ground. *Since V5.13 (F463). In `under_trees.MAX_HEIGHT_M`, `under_trees.M2_PER_KIND`, `under_trees.MAX_KINDS`, `under_trees.M2_PER_PATCH`, `exclusion.TRUNK_SHARE`, `exclusion.TRUNK_MIN_M`, `exclusion.UNDER_FROM_M`, `under_trees.PER_PATCH`, `under_trees.MIN_PIECE_M2`, `under_trees.EDGE_M`, `under_trees.TIGHTEN`.*

- **A front yard keeps a 1 m band along the street for plants no taller than 0.6 m that stay where they are put, in drifts of 3 at 0.45 m. What stands less than half that from one of them makes room for it, unless it is of that kind or the plan's last of its own, and the rest of the plan leaves the band its share of the cover, half of it at most. Then each plant 1.2 m or taller in the street's half trades places with a short one in the back half, the tallest nearest the street first, so a passer-by sees the whole planting.**
  A front yard is read from the sidewalk, and a planting there survives when it looks meant (Nassauer's cues to care). *Since V3.29 (PY-7; the room and the share since V5.25). In `street_band.DEPTH_M`, `street_band.MAX_HEIGHT_M`, `street_band.DRIFT`, `street_band.SPACING_M`, `street_band.TALL_M`.*

## How a drift is laid

- **A kind repeats as drifts, not one mass: at most 3 trees and 6 shrubs to a group and 9 of anything else; in composed beds by role, 3 structure plants, 7 theme plants and 12 of the ground layer.**
  Masses repeated in rhythm (Rainer and West); Hansen and Stahl's sociability, as a German planting paper quotes it. *Since V2.20; by role since V3.88. In `planting_rules.DRIFT_MAX`, `planting_rules.DRIFT_MAX_DEFAULT`, `bed_composition.DRIFT_CAP`.*

- **A drift is longer than it is wide, by role: 1.6 times for a structure plant's clump, 2.6 for a theme drift, 4 for a band of the ground layer; it runs along the bed, turned at most 15° from it.**
  So the front is a band of low plants and the drifts overlap as seen from the front, as Jekyll drew them. *Since V3.88 (F301). In `bed_composition.ASPECT`, `bed_composition.BEARING_JITTER_DEG`.*

- **Drifts touch and interlock at their edges: a drift's plant is laid no nearer one already placed than 0.7 of the two plants' spacings, and one that would be moves to its own drift's edge. A mixed stand is graded low to tall from its front, each spot's depth taken give or take 0.15, so its plants mingle where they meet.**
  0.85 cost the front yard plants and massing; 0.7 kept both. *Since V3.88 (F301). In `bed_composition.CROWD`, `bed_composition.MINGLE`, `bed_composition.MASS_REACH`.*

- **The fill grows the plan's own drifts first, the 4 widest at a time, then knits the last gaps with 3 kinds, one for each third of a bed's depth, adding a structure plant alone, a theme plant in runs of 3 and the ground layer in runs of 5. A kind the plan has none of starts only where the nearest plant is 2 times the room the two need.**
  Started in any gap, 26 of 27 new kinds stayed one plant. *Since V3.88 (F301). In `bed_composition.GROW_KINDS`, `bed_composition.MATRIX_KINDS`, `bed_composition.FILL_RUN`, `open_ground.SEED_ROOM`, `open_ground.RUN_ROOM`, `open_ground.BUD_STEPS`.*

## Mending

- **Once placed, a plan is mended at most 3 times, each on open ground: a keystone species if it has none, a caterpillar host if it has none, plants flowering in months nothing else does.**
  The critic mends gaps; it does not take over the design (P8). *Since V1.62. In `design_critic._MAX_REPAIRS`.*

- **A plant that would stand in more shade from a building or a tree already there than its recorded needs take becomes a kind of the same layer that takes it, where it stands: the plan's own kinds first, and at most 2 times as tall or 0.5 m taller where one is to be had. Where nothing takes it the plant is left out. If that bares 5% of the ground or more, it is filled again, each plant in light that it takes.**
  Sun plants put where the house shades the ground most of the day were gone by the fifth summer in the app's own 3D view. The kinds that take shade are fewer and narrower: a narrow lot between two tall houses fell from 70% cover to 50. *Since V3.52 (F264); filled again since V5.13 (F448). In `plan_shade.TALLER_TIMES`, `plan_shade.TALLER_M`, `plan_cover.SHORT_BY`, `plan_shade.SHORTER_SHARE`, `plan_shade.PASSES`, `plan_shade.JUDGED_YEAR`, `plan_shade.SPOT_M`.*
