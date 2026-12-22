# Trees and shrubs by hand: the reading and the design

**[`design.md`](design.md) is the design** (22 December 2026, written by one
agent from the reading below, which it checked against the code as it went;
its last section says what it verified and what it took on trust). The rest
of this folder is the reading it was written from, kept here the same day so
that a restart of the machine could not lose it. The owner, the same day: "The trees and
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
| `design.workflow.js` | The script that ran the readers; its designers, judge and reviewers never ran (the account's limit, twice) | Superseded by `design.md`, which one agent wrote instead; it names scratch paths a new session will not have |
| `design.md` | **The design**: parts made by hand on the body the woody layers already grow, in ten increments, the first Chokecherry and Pussy Willow | Written; reviewed by one session against the code (the plan of the release that builds its first increment says what that found) |
| `proto/` | Three sheets from the design's throwaway trial in the real viewer: kit-built racemes, berry bunches and catkins set on a real chokecherry's and pussy willow's own twig ends (top row before, bottom after; software-drawn, true-size parts, no far pictures, no wind) | Evidence for the design's size rule and its second question for the owner |
| `measuring/design-*` | The design agent's probes: what a part costs, whether the herbs' picture-taker photographs a part, the trial itself | As left |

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

## What the design found wrong in this reading

- `map-crowns.json` says making a tree by hand would take the crown test's
  subjects: it would not, the test marks them `by_rule`.
- "3 woody vines": the list has two vines and a woody ground cover.
- `notes-bark-and-kit.md`: its own section 11 corrects its sections 5 and 7,
  and its "leaf cards finer than a millimetre a texel" is 1 to 3 mm.

## What is left

The design's ten increments. Its five questions were answered on 22
December 2026 (`docs/feedback/2026-12-22-trees-and-shrubs-five-answers.txt`).
**Built so far**: the first half of increment 1, the parts layer and the
Chokecherry, in V4.57 (`docs/plans/V4.57-parts-on-the-crown.md` says where
the build departed from the design, and what its builder told the next one).
Next of it: the Pussy Willow, both sexes.
