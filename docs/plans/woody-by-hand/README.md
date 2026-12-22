# Trees and shrubs by hand: the research so far

Not a plan yet. This folder is the reading that a design for making woody
plants by hand will be written from, kept here on 22 December 2026 so that a
restart of the machine cannot lose it. The owner, the same day: "The trees and
shrubs work is very important as is the remaining most common edmonton plants".

Forty-four woody plants are on the region's list (31 shrubs, 10 trees, 3 woody
vines). The owner reviewed 18 on the reference page and starred four (Pussy
Willow, Saskatoon, Chokecherry, Paper Birch). Twelve of the nineteen plants
left in the most-planted tier are woody. The kit that makes the herbs
(`html/scene3d/15j-byhand.js`) builds one plant in units of its own height,
95,000 triangles at most, drawn whole within 5 m: it does not fit a shrub of
4 m or a tree of 20 m as it stands, which is why a design comes first.

## What is here

Four agents each read one part of the present code and the owner's asks. One
finished and returned; three were cut off twice (the account's usage limit,
then a restart of the machine) and their notes are as they left them: long,
nearly whole, and **not checked by anybody else**. Treat every claim in them
as a lead to verify against the code, not as a finding.

| file | what it is | state |
|---|---|---|
| `map-crowns.json` | How a woody plant's body is built and drawn: trunk, branches, crown, leaves, with file and line for each fact, the hooks a design could use, the limits it must respect, and eleven open questions | Finished and returned |
| `measured-bodies.csv` | Triangles of all 44 bodies through the real viewer, grown and young, at two Detail levels | Measured by that reader |
| `notes-asks.md` | For each of the 18 reviewed plants: the owner's note, what the photographs show part by part, what the present drawing gets wrong, and which parts would have to be made by hand | All 18 written; the closing grouping may be missing |
| `notes-blossom-and-fruit.md` | How blossom, fruit and catkins are drawn and attached now, what the catalogue's fields drive, and what the present machinery can and cannot give each of the 18 notes | Nearly whole |
| `notes-bark-and-kit.md` | What bark can look like now, and what the hand kit assumes that a tree breaks; what of the kit could make a part (a catkin, a blossom cluster, a berry, a needle bundle) set many times on a crown | Nearly whole |
| `blossom-first-summary.txt` | The blossom reader's first summary, before the notes above | Superseded by the notes |
| `brief.json` | The 44 plants: size, months, the catalogue's facts, and for the 18 the owner's note word for word, ticks, clicked colours and picked photographs | Written by `tools/hand_models/brief.py`'s forerunner |
| `measuring/` | The scripts the readers measured with | As left; they wrote only to a scratch folder |
| `design.workflow.js` | The script that runs the readers, three designers from different angles, a judge, four reviewers and a reviser | Stopped after the readers; it names scratch paths that a new session will not have |

The photographs the readers looked at are other people's work under their own
licences and are not here: `tools/hand_models/refs.py` fetches them again. The
pictures of what the app draws now are not here either:
`tools/hand_models/shoot.py --by-rule` takes them again.

## What the one finished reader concluded

That the code favours **parts made by hand on the body the woody layers
already grow** (a species' own leaf picture, bark, and bud, catkin, blossom
and fruit set on the crown's own ends) over a whole plant in the herbs' kit:
the second breaks the vines' fit to their hosts, the contact shadow, the crown
tests' subjects and the kit's size floor. That is one reader's view from the
body's side. The notes on blossom and on what the owner asks say where it
would fall short: a part chosen by species, two colours in one flower, stages
inside a window of months (a willow's bud to its seed head, fruit from green
to red to black), parts set along a twig and turned with it, cones, seed
heads, bunches that differ. None of that is decided.

## What is left

1. Read the three sets of notes against the code and settle what holds.
2. The design: what a woody plant made by hand is close to, at middle
   distance, across a yard and from above; what a species' model consists of;
   every change to shared code; the budget for a yard of twenty shrubs and
   five trees; how each of the owner's 18 notes is answered; the order of
   work, its first increment as small as it can be.
3. The questions only the owner can answer (`map-crowns.json` lists eleven
   candidates; most can be settled by a test or a measurement instead).
