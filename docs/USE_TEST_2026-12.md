# A true use test on Edmonton yards, December 2026

You asked for the app to be used as a person would use it, on several Edmonton yards, before you put it in
front of people ([your words](feedback/2026-12-28-a-true-use-test-and-the-precipitation.txt)). This is what
happened. It was opened on a screen and driven with a mouse and a keyboard, nothing else, one yard after
another, in a window the size of a laptop's. How each fault was mended is in
[the plan](plans/V5.13-a-use-test-and-the-rain.md).

## Is it ready for people?

**With this release, yes, for a first handful you can talk to. With the version before it, no**: a corner
clicked while drawing the yard was often not there, and drawing the yard is the first thing anyone does.

Where the app is strongest is the end of the road: the Design tab's pages, the printed plan, the 3D of a
yard with beds in it. Where people will stop is the beginning, before there is anything to look at.

**Before you show it to anybody, in this order:**

1. **Promote the release this branch builds.** An installed copy sees nothing until you do.
2. **Say which plants spread** (F246). *Leave out plants known to spread* is ticked from the start, and the
   first plan I made had 39 Canada Anemones, 14 Fireweeds and 11 Wild Raspberries. Only 16 of the 424 plants
   have anything recorded; the notes of some fifty more say it. A gardener will see this in the first minute,
   and will not trust the rest.
3. **Say which plants are poisonous** (F248). Some twenty have a warning in their own notes and no rating, so
   the boxes for pets and for people let them in. They are named in the [backlog](BACKLOG.md)'s first table.
4. **Decide what "full sun" means** (below, *Sun and shade*). It decides what is planted where.

## What each feature is worth today

| Feature | Useful now? | Why |
|---|---|---|
| **Drawing the yard** | Yes, since this release | It keeps every corner, and each side's length stands beside the pointer. A building or a deck can be typed as length by width; **the yard itself still cannot**, and that is what a person with a lot plan in hand will want |
| **Plan my yard** | Yes, very | A plan in two to four seconds that keeps off the house and the walks, puts tall plants behind low ones, and says in plain words what it did and what it could not do. **It needs a drawn bed**: see *What matters most* |
| **The Design tab** (Overview, Through the year, Planted, Habitat, Over time, Water) | Yes: the best part of the app | One picture, one line, one next step on each card. "About 2 hours at the tap" is the kind of line people repeat to each other |
| **The printed plan** | Yes, very | Eleven or twelve pages in a second: the drawing, what to buy with a photograph, a price and where, each bed on a grid to plant from, the first years' work. For some people this alone is the app |
| **Water off the roof** | Yes, very | Put a downspout on a wall and it says how much comes down it (2,820 L in a 25 mm rain off the bungalow's roof), and offers a rain garden of the right size in the right place, an extension or a barrel. This works even with no internet |
| **Rain and snow** | Yes, new | The year is a picture now, and the shower and the snowfall in 3D look like weather |
| **Sun and shade** | Yes, for buildings and trees | Drag the clock and every shadow moves. Between tall houses it is the best answer there is to "which of my beds is dark". It opens on December in December, when people are planning July |
| **Wind** | Yes, since this release | It had left out the house, the garage and the fence, which are most of the shelter a city yard has. It now shows the calm corners, for a seat or for a plant that dries out, and where the snow will drift. Few people will ask it unprompted; it belongs behind *Advanced tools*, where it is |
| **Slope** | **Not to a homeowner** | It is an engineer's form (interval, aspect, ramp, opacity). Nobody asks for an aspect. They ask "which way does my yard fall, and does the water go to my house?", and the page has what it takes to answer and never does |
| **3D: looking** | Yes, when there are beds | See the four yards below. From the house, over a deck or through a back door, is the picture to show people first |
| **3D: walking and flying** | Yes, for delight | A gardener walks in from the street, and through the fence now. The bee's count of nectar, flower by flower, is the one thing nobody else has |
| **3D: the Flyover** | Yes, since this release | It goes round the garden, close, and not round the neighbours' roofs |
| **Saving and losing** | Yes, very | I killed the app with a plan unsaved. The next start offered it back, by name, at the top |

## What matters most

**A plan without a bed looks like weeds in a lawn. The same plan in beds is a garden.** This is the largest
difference anything makes in the app, and only the Help page told a person to draw a bed: the steps over the
map and the plan window did not.

![The same bungalow, planned with no beds and with three](plans/V5.13/beds-or-none.jpg)

The plan window now says so, with a button that starts drawing one. What would be better is **the plan laying
its own beds** when there are none: it knows already where its groups of plants go. That changes what every
first plan looks like, so it is yours to say.

## The yards

**A 1950s bungalow on a lane** (41 × 16 m, a garage on the lane, an elm on the boulevard). The commonest
older lot, and the app suits it: a front bed, a rain garden, a border along the back fence, 267 plants of 32
kinds, a habitat score of 88.

**A new suburb with a front garage** (34 × 11 m, a family with a dog and small children, every box ticked).
The hardest to plan for: no poison, no thorns, nothing that spreads, easy to buy, with berries. The first
plan was 8 kinds and a third of the bed bare; now 134 plants of 14 kinds, in flower from March to October.

**A pie lot on a cul-de-sac** (419 m², a tall spruce, chain link). 154 plants of 33 kinds, food for
587 kinds of animals. The most convincing picture of all the yards is from its back door in summer, and the
second is the same view in January.

**A narrow infill** (7.6 × 40 m, a tall house on each side). Three buildings go down in a minute by typing
their sizes, and the shade falls where it would. 114 plants of 19 kinds in beds a metre wide.

![The four yards in 3D, each in its fifth summer](plans/V5.13/four-yards.jpg)

A fifth, on a ravine's edge, was left for the round with the internet, because there it is all about slope.

## Sun and shade: the question for you

*Classify planting zones* and the planner call a spot full sun, part shade or full shade by how many of nine
moments it is shaded (three hours of the day, in March, June and September). The app's own lesson says six
hours of summer sun is full sun and under three is shade. Counted that way from May to September, **some of
the ground called "full shade" has full sun**: 47% of it on the pie lot, 22% in the new suburb, 18% on the
bungalow's lot and 12% on the infill's. I would count hours from May to September. It would move plants in
every plan, so I have not.

## What I met and did not mend

Smaller, or not mine to change. Each is in the [backlog](BACKLOG.md).

- **"Is this a front yard or a back yard?"** has no true answer when the whole lot is outlined.
- **No driveway, no concrete path, no front door** unless you know to place one, and among the trees no Green
  Ash, blue spruce, crabapple or mayday, which are most of what stands on an Edmonton street.
- **Once the strip over the map is closed there is no plain way to 3D** in the simple app: a link at the foot
  of the Overview. (You decided the View menu keeps it for *Advanced tools*. I would look at that again.)
- **Strawberries and other mats stay separate tufts in 3D**, so a bed the plan calls 70% covered looks half
  bare in its fifth summer.
- **The Overview counts the ground under a spruce as "bare"**, though a plan is right to plant nothing there.
- **A plan does not remember** *Over two or three summers* when you plan again.
- **A tree's card on the map says "American Elm · 11m"**: that is its crown's width, and reads as its height.
- **Twelve months of rain add up to 472 mm** where the year beside them says 456, in the figures the app ships
  for Edmonton. The picture shows both.

## What I could not judge

- **The map with the internet**: the address search, the satellite picture, the scan of what is already
  there, real ground heights and a real wind. The machine this ran on was not allowed to reach those services.
- **How it feels on a real computer.** Everything here was drawn without a graphics card, a few frames a
  second. What to look at is in [`OWNER_CHECKS.md`](OWNER_CHECKS.md).
- **Whether a botanist agrees with the plants.** Blue Grama Grass, for one, is recorded as taking part shade,
  and a plan puts it in the house's. No plant's sun needs say where they came from.

## For the first people you ask

Sit beside them if you can, and say nothing. Five things to ask of them, and where I would expect each to
stop:

1. *"Find your yard and draw round it."* They will look for a way to type its size.
2. *"Draw your house and whatever is staying."* They will look for the driveway.
3. *"Plan it."* See whether they press *Draw a bed*, or go straight on.
4. *"Look at it in ten years, from your kitchen window."* See whether they find 3D again after closing the strip.
5. *"Print it, and tell me what you would buy first."* This is where I would expect them to smile.
