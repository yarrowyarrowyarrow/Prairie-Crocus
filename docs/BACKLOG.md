# Prairie Crocus — the backlog

**Everything not yet built, in one place.** Rewritten in V3.77 to hold only that: each row says
what is left of it. Everything that shipped, closed or was folded into another row is in
[`BACKLOG_ARCHIVE.md`](BACKLOG_ARCHIVE.md), as it stood, with the history this file used to carry.
Checked against the ID ledger and the code on 27 November 2026.

**How this relates to the other documents.** This is the *index*: one line per thing, enough to
choose from. The **reasoning** for each entry stays where it was written:
[`ROADMAP_NEXT.md`](archive/ROADMAP_NEXT.md)'s ID ledger for F63 and up,
[`PHILOSOPHY_ROADMAP.md`](archive/PHILOSOPHY_ROADMAP.md) for F1–F62, and the plans under
[`plans/`](plans/). Follow the ID. New IDs come from the ledger's *Next free ID*, never from memory.

**The rule that keeps this file short.** When a row ships, move it to the archive with its version.
When part of it ships, cut the row to what is left. The groups keep their letters, because other
documents point at them ("group J", "group O", "group P"); a letter missing here had every row
ship, and is in the archive.

**Ratings.** Effort: **S** (hours to a day) · **M** (a few days) · **L** (a week or more) · **XL**
(a program of work). Risk: Low / Med / High, the chance of breakage, scope creep or a hard
dependency. **P** names the principle in [`DESIGN_PHILOSOPHY.md`](DESIGN_PHILOSOPHY.md).

**Open at V4.01: 68 features · 16 data jobs · 4 legacy items**, counted from the rows below, and 7 set aside for now.

---

## Waiting on the owner

*Most rows wait on engineering. These wait on a step only the owner can take, or one number to
confirm. The owner answered the 23 questions on the
[decisions page](https://claude.ai/artifact/2bm9oj98vH8qGc3M4cR2cz) on 27 November 2026; each answer
and what it means for the work is in
[the V3.77 plan](plans/V3.77-slope-and-the-yard-from-use.md#the-owners-answers-27-november-2026),
and the rows below carry them. A new question goes on that page, and a session reads the answers
there (`ArtifactData list` on `answers`).*

| What | Holds up |
|---|---|
| Your eye on the plants made by hand ([V4.48's sheets](plans/V4.48/), [V4.49's](plans/V4.49/), [V4.50's](plans/V4.50/), and each release's after). The owner, 21 December 2026, of the first five: "Do the next five"; then "go ahead with the rest of the most popular in batches of 5 at a time", so the batches go on without waiting, each shown the same way, and a correction to any plant is taken when it comes. The review itself is done (73 plants, 19 starred, [the notes](feedback/2026-12-21-reference-page-notes.txt)) and the five questions are answered | corrections to any plant made; whether *the most popular* meant the stars alone ([V4.50](plans/V4.50-the-last-starred-herbs.md) reads it as the stars, then the reviewed plants most likely to be planted); which of F362, F364, F371 comes next |
| **Your eye on a made plant from across the yard** (V4.54: beyond 5 m it is pictures of its own whole model; made again in V4.61, taken from where you look at a yard from: [before and after](plans/V4.61/bed_open.jpg), [what to look for](OWNER_CHECKS.md)). The owner answered V4.53's four questions on 22 December 2026 ([word for word](feedback/2026-12-22-kin-together-and-the-distance.txt)): *"Kin together is fine just batch the work. Models look good in 3d up close. Would like them to look better at a distance too. The trees and shrubs work is very important as is the remaining most common edmonton plants"*. So: the order is kin together; the distance is V4.54, V4.56 and V4.61; **the woody 44 have their design** (V4.57) and nine are made (V4.62); and the most common that are left (twelve of them woody, five grasses, a sedge, wild blue flax, prairie sagewort) come first within their kin. Surface and light on the kit was not answered and is not started | F369: whether the far pictures are right |
| **Four things the catalogue records that the photographs do not show** (V4.55, [the plan](plans/V4.55-three-families-by-several-hands.md)); each is a number or a word a person sees, so none was changed: **Canada Wild Rye is 0.45 m across** (in your own best photograph the clump is as wide as it is tall, and the model made inside 0.45 m is a column for it); **Small Bottle Sedge is filed as an aquatic** where its kin are sedges; **Bluejoint and Blue Grama are recorded with nodding heads** (upright, and held out sideways); **Wire Rush is recorded with leaves** (it has none). Also: every grass and sedge made records its flower colour as straw, which is its seed's | F369 |
| **A shade of its own for 36 more flowers, or not.** The rows below list flowers whose recorded colour their photographs do not show. The furthest out were corrected in V5.07 and V5.08. **Most of what is left is in the group you answered in October, and fits the photographs you answered from** (looked at again in V5.07): it wants a colour nearer its own in place of its group's one swatch, and no other group. So a search by colour and the website would stay as they are, and a plant's 3D card, its dot in *In this garden* and its small sign would change | F172 |
| **Twenty-six plant pages say "Little is recorded yet about what it feeds" above a list of the animals recorded on that plant** (seen on the Common Alumroot's in V5.08, which lists 13; ten of the pages list five or more, up to the Smooth Fleabane's 27). The line was meant for a plant with nothing recorded; the page counts caterpillars, birds, and native bees from five kinds up, so a plant with four kinds of bee, or with wasps, flies and visiting butterflies, falls through to it. **The 3D card has a sentence ready for all 26**, and says of the alumroot "Its flowers are recorded as food for 11 kinds: 4 bees, 3 butterflies and moths, 4 other insects." The simplest mend is to say that on the page too (`src/plant_priority.py`, `src/scene_dossier.py`; the Creeping Juniper's would want "pollen", having no flowers). It changes words you see, so it is yours to say | F238 |
| **Five flower colours the catalogue records that your photographs and clicks do not show** (V4.58, [the plan](plans/V4.58-ten-flowering-kin.md)); the models use the photographs', and none was changed, since the filter and the website read them (the Western Canada Violet's was corrected in V5.08): **Marsh Violet** the early blue violet's purple (palest lilac), **Dwarf Raspberry** pale pink (magenta), **Cut-leaved Anemone** pink (your clicks are on a cream flower; your note also asks whether it is native here), **Long-fruited Anemone** off-white (greenish white), **Field Pussytoes'** centre cream (you clicked the male's dark red-brown anthers). Also: nothing records that the pussytoes carry male and female on separate plants | F369 |
| **Five more flowers the catalogue records otherwise than your photographs show** (V4.60, [the plan](plans/V4.60-six-flowering-plants-four-models.md)); again the models use the photographs' and none was changed (the Common Alumroot's was corrected in V5.08): **Bishop's Cap** white (grey-green with a green middle), **Heart-leaved Alexanders** an orange yellow (lemon), **Veiny Meadow-Rue** cream (a male is pale green with yellow stamens, a female green) with a blue-grey leaf (yellow-green in sun), **Tall Meadow Rue** white (right for a male; a female is green), **False Solomon's Seal** a spike (a branched plume). The Alexanders and the Veiny Meadow-Rue have no fruiting months, and nothing records that the meadow-rues have two sexes | F369 |
| **Five things the catalogue or its pictures say of the seven shrubs that their photographs do not** (V4.62, [the plan](plans/V4.62-seven-kin-of-two-shrubs.md)); none was changed: the picture the app shows for **Sandbar Willow** (iNaturalist 1689270) is silver buds on bare twigs and looks like another willow; the one for **Basket Willow** (4377926) is a grey pressed specimen, and 499068095 is the plant; **Saskatoon Berry** keeps two to four dried berries a bunch through the winter and none is recorded (they are built, and wait for the record); **Round-leaved Hawthorn's** haws are orange-red, not dark red; **Bebb's Willow** has no month recorded for its seed. Changing a picture or a month is your word | F369 |
| **Two things the conifers' photographs show and the record or the season does not** (V4.65, [the plan](plans/V4.65-the-conifers.md)); neither was changed: **Jack Pine's needles** are recorded as 3 cm and measure 3.5 to 4.5 in photographs with fingers in them (the model draws 1.3 times the record); and **the Tamarack is bare by the middle of October**, with every other plant that drops its leaves, where a real one is among the last to turn and often still gold. A leaf-fall of its own for one species is your word | F369 |
| **Four things the catalogue records of the roses and the flat-headed shrubs that their photographs do not show** (V4.66, [the plan](plans/V4.66-roses-and-plates.md)); the models use the photographs', and none was changed: **the three wild roses' pink** is one salmon pink for all of them (Woods' is mauve-pink, as you clicked; the Prickly cerise to magenta; the Prairie pink with a white middle) and **their size** 5 cm for all (Woods' 4 to 5, the Prickly 5 to 6); **the Shrubby Cinquefoil keeps its brown cups until spring** and nothing is recorded as staying on it (they are drawn); **the Red Osier Dogwood flowers and carries white berries at once**, where its months follow each other. Also: 243321205, filed under the Low-bush Cranberry, looks like a Highbush Cranberry's fruit | F369 |
| **What the catalogue records of the last shrubs, trees and vines that their photographs do not show** (from [V4.68](plans/V4.68-berries-in-the-axils.md) on, a release at a time; the Bracted Honeysuckle's flower was corrected in V5.08): **the Silverberry's and the Canada Buffaloberry's** flower form is recorded as none (small yellow funnels, and yellow-green stars before the leaves: both are drawn); **the Blue Clematis's flower** is recorded blue (violet, in every photograph); **the Beaked Hazelnut's flower** is recorded pink (only the red threads of its female bud, half a centimetre, are anything but straw); **three currants' flowers**: the Bristly Black's green (cream-pink with a dark middle), the Wild Black's golden (pale yellow-green), the Wild Red's pink (salmon). The models use the photographs', and none of these was changed. **The Dwarf Birch's fall colour** is yellow (scarlet to orange in the one photograph of it turned, [V5.16](plans/V5.16-the-mountains-conifers-and-the-walks-shrubs.md)); that one is drawn as it is recorded. **The Thimbleberry is recorded as thorny**, and no photograph shows a prickle; **the Fragrant Sumac's fruit** a dark red-brown (orange-red in every photograph of it ripe) and its flower as none (small yellow spikes in April); the False Box's flower a brighter red than the dark rose it is ([V5.18](plans/V5.18-eight-shrubs-of-wood-and-mountain.md#where-the-catalogue-and-the-photographs-disagree)). **The Big Sagebrush's flower** is recorded the golden yellow of the Rabbitbrush's (a pale greenish yellow in every photograph, and so it is drawn), **the Wild Clematis's** as a single bell of three centimetres (clusters of white stars of two), and the Silver Buffaloberry's form as none (small gold balls before the leaves) ([V5.19](plans/V5.19-the-last-eight-shrubs.md#where-the-catalogue-and-the-photographs-disagree)) | F369 |
| **What the catalogue records of the wildflowers made since V4.75 that their photographs do not show** (each plan has the full list: [V4.75](plans/V4.75-nine-flowering-plants.md), [V4.78](plans/V4.78-the-peas.md), [V4.79](plans/V4.79-five-of-their-own-kinds.md), [V4.80](plans/V4.80-thirteen-flowers.md), [V4.82](plans/V4.82-daisies-and-mints.md), [V4.83](plans/V4.83-five-more-of-their-own-kinds.md), [V4.84](plans/V4.84-the-last-six-likely-ones.md), [V4.85](plans/V4.85-lilies-and-buttercups.md)). Colours (the Tall Cinquefoil's was corrected in V5.08): **Marsh Cinquefoil** scarlet (wine), **Blue Columbine** pale blue (violet and cream), **Wild Vetch** and **Alpine Hedysarum** pink (violet-magenta; rose-purple), **Yellow-flowered Locoweed** purple first and cream second, **Prairie Thistle** purple first and pink second (magenta-pink), **Spreading Dogbane** pink first and white second and **Bog Cranberry** pink (both nearly white, flushed pink), **Strawberry Spinach** its fruit's scarlet (the fruit is crimson), **Philadelphia Fleabane** pink (white, lilac-pink at the tips), **Arctic Aster** and **Western Willow Aster** violet (pale lilac; lilac-blue), **Marsh Hedge Nettle** purple (a pale lilac-pink), **Nodding Onion** rose pink (lilac to nearly white), **Tall Lungwort** blue (its buds are pink, which nothing records), **Purple Avens** violet and a star (a hanging bell, dusky red over flesh pink). Forms: **Marsh Marigold** and **Prairie Buttercup** a daisy's (five petals round a boss of threads), **Star-flowered Solomon's Seal** and **Rough-fruited Fairy Bells** none (a white star; a white bell). Sizes: the Marsh Skullcap's and the False Dragonhead's flowers have their length recorded as their width; the Flat-topped White Aster's top 15 cm across (about 25), the Tall Showy Yarrow's flower 0.5 cm (about 0.8), the Slender Blue Beardtongue's its length again. Stems: Tall Lungwort sixteen to a plant (no photograph has more than two on a crown; eight are drawn), Water Parsnip and Purple Avens eight each (one seen, five drawn; seven drawn), the beardtongue six (eight or nine), the Slender Wheatgrass twenty (22 to 45). Surfaces: **a leaf's surface is blank for 94 of the 121 plants made whole**, and photographs show it for seventeen: fourteen are hairy and dull (Boreal Yarrow, Roadside Agrimony, three anemones, Field Chickweed, Tall and Slender Cinquefoil, Silverweed, Philadelphia Fleabane, Three Flowered Avens, Common Alumroot, Early Blue Violet, Wild Vetch), three shine (Ivy-leaved Duckweed, Slender Blue Beardtongue, Bog Cranberry); and the Star-flowered Solomon's Seal is recorded glossy where three photographs show it dull, with a blue bloom. Months: twenty-seven of them have no fruiting months and the Ostrich Fern has none of any kind, and most of those are in fruit in their photographs; the dogbane and the Bunchberry have no autumn colour recorded (clear yellow, and plum). The models use the photographs', and none was changed | F369 |
| **What the catalogue records of the grasses, sedges and rushes made in V4.88 and V4.91 that their photographs do not show** ([the list](plans/V4.91-the-last-eight-sedges-and-rushes.md#where-the-catalogue-and-the-photographs-disagree)). **One colour stands for 22 of the 28**: a pale straw (`#cbbd80`), where they flower lime, silver-green, wine-red, violet, white or dark brown. (The Creeping Spikerush's red was corrected in V5.08.) **June Grass and Green Needle Grass** nearly white (both pale green). One form for 25: a plume, which a coin-stacked Slough Grass, a sedge's cylinders and a rush's balls are not. **Every one's leaves are recorded at its foot**: Western Wheatgrass, Fringed Brome, Slough Grass, Drooping Wood-reed, Awned and Woolly Sedge and Small-fruited Bulrush carry them up the stem, and Great Bulrush, recorded with leaves of 60 cm, has none to see. **Knotted Rush and Small-fruited Bulrush are recorded as tufts** and creep. The models use the photographs', and none was changed | F369 |
| **What the catalogue records of the horsetails and water plants made in V4.96 that their photographs do not show** ([the list](plans/V4.96-horsetails-and-water-plants.md#where-the-catalogue-and-the-photographs-disagree)). **A name first: *Myriophyllum sibiricum* is "Spiked Water-milfoil" here, which is also an English name of the invasive Eurasian one** (*M. spicatum*); iNaturalist calls the native Siberian or northern water-milfoil, and somebody who asks a nursery for it by the first name could be sold the weed. **Giant Bur-reed and Rat Root** are recorded pond-lily yellow (white to cream threads; cream-green, then olive). **Common Mare's-tail** as a white cluster (one dark red speck in the crook of a leaf). **Floating Marsh-marigold's** flower 3 cm and a daisy (about 1.2 cm, five white petals), and its leaves at the root (they stand along a floating stem). **Common Bladderwort** 10 cm tall (its flower stalks stand 15 to 20). **The Arrowhead's, the Buckbean's, the Pond-lily's and the Marsh-marigold's** leaves glossy (satin: each has a white gleam in the sun that its photographs do not). No fruit is recorded for the Cattail, the Rat Root, the Mare's-tail, the Buckbean or the Bladderwort. The models use the photographs', and none was changed | F369 |
| **What the catalogue records of the plants of the wild landscapes that their photographs do not show** ([the list](plans/V5.15-the-plants-of-the-wild-landscapes.md#what-the-photographs-say-against-the-catalogue)). **Yellow Mountain Avens'** flower 3 cm across (1 to 1.5), and a daisy (a nodding bell). **Both mountain avens** with four flowering stems (some two dozen to a mat), and the white one's leaves hairy (they shine). **Leafy Aster** with forty (a few). **Eleven grasses and sedges** in the one pale straw (green, purple or wine in flower). **One photograph on record is of another plant**: iNaturalist 443424500, under the Scarlet Globemallow. The models use the photographs', and none was changed | F501 |
| **Willows, pussytoes and meadow-rues: a coin for each plant's sex, or dealt in turn?** You asked for both sexes made and mixed (22 December 2026). Each plant is now female or male by where it stands, half and half, so it stays what it is when you add or move another; but three pussy willows are all one sex one time in four ([V4.59](plans/V4.59-the-pussy-willow-both-sexes.md)). Dealing them in turn among a yard's plants of one species would always mix them, and a plant's sex could then change when another is added. Until you say, it is the coin | F369 |
| **Wild Raspberry: which is too large?** Your note is "These appear smaller in the pictures than in the graphic", and to "the flowers and fruit, or the plant?" you answered "not sure" (22 December 2026). **It is made** (V4.70: [before and after](plans/V4.70/rubus_idaeus.jpg)) at its recorded size, 1.2 m by 0.9 m, with a flower 1.5 cm and a berry 1.2 cm across, which is life size; before, a berry was drawn 3.5 cm. If it still looks too large, the plant's recorded size is what you meant, and changing that is your word. The other four questions on the trees and shrubs are answered ([word for word](feedback/2026-12-22-trees-and-shrubs-five-answers.txt)): both sexes made and mixed; blossom and fruit enlarged to match the leaves; the balsam poplar's trunk and limbs; the common juniper low and spreading | F369 |
| **Are the hedges the colours and sizes yours are?** Since V4.82 a hedge is made of its kind's own leaves, and those leaves and greens are estimates, not read from photographs: cotoneaster 3 cm and dark, turning red and orange; caragana pale, turning yellow; lilac 7 cm, barely turning; cedar bronzed in winter. Say which looks wrong beside a real one, or send a photograph. Default until you say: as they are ([the sheet](plans/V4.82/uprights_1.jpg)) | F393 |
| One pass over [the reference page](https://claude.ai/artifact/FwTwW89RiQgZpxyQnxuJe6) ([how](../tools/flower_refs/README.md)): a photograph for each part of each native, colours where wanted, a ☆ on about thirty; the next step can start on thirty plants (V4.35, V4.36) | F371, F362, F364, F369, F373 |
| The page's **Five questions, once** (a session reads them at `answers/decisions`): may the catalogue record more of how a flower is drawn; may fruit and seed be drawn for more plants from the picked colours; which photograph licences may ship as a petal's texture; where the credit shows; depth of field in the Fly view | F362, F364, F373, F368, F366 |
| Review each walk's lead species (V3.38's D7) | F255 |
| Approve the light from its before/after sheet (V3.53's D6; shipped, pending approval). V4.84 changed it again for the plants made by hand: darker inside and at the foot of a bed, with a gleam on the leaves that face the sun ([before and after](plans/V4.84/light.jpg)) | the 3D look |
| The site's Umami website ID and feedback URL | F157 |
| **Before the app is shared** (V5.04's review, [the plan](plans/V5.04-plainer-names-and-a-review.md#before-it-is-published)): an address for Send Feedback (one line in `data/edition.json`); promoting a release, last (the newest is V3.96, with over a hundred pre-releases after it), and merging it to `main`, whose README is the front page people see (V3.98's today); and a second maintainer, which can wait | F242 |
| **Before the app is shared**: three to five usability sessions with homeowners, one at least on their own Windows laptop | F243 |
| **Before the app is shared**: Esri's terms (D4). Its own pages say a key is needed for the map and the satellite the app uses without one. Recommended: ask Esri; if no answer comes, OpenStreetMap's map first and the satellite off until a person adds a key of their own ([the plan](plans/V5.04-plainer-names-and-a-review.md#before-it-is-published)) | D4 |
| Merge four animals the catalogue holds twice under two names (F391), as the fritillaries were in V4.07: the Greenish Blue (*Plebejus* and *Icaricia saepiolus*), the Blue Copper (*Lycaena* and *Tharsalea heteronea*), *Dioxyna* and *Campiglossa picciola*, *Herpetogramma abdominalis* and *H. thestealis*. Recommended, each into the row with the English name or else iNaturalist's name, with `scripts/rename_animal.py` (it reports before it applies). It lowers "animals fed" by one wherever a design feeds both names | F391 |
| **What a plant the catalogue has lost costs.** A design can hold one: a plant whose record was merged or renamed since, when its name finds nothing. The Overview counts it at nothing and *What to buy* at $8 to $16, so the two totals differ. Recommended: count it in both, as the shopping list does; the Overview's price then rises by that much, and only for such a design ([V5.11](plans/V5.11-a-plan-to-read-outdoors.md#what-is-left-alone)) | F429 |
| Ask the 295 animal photographs that shipped before V4.47 again, by V4.47's rule: an adult's photograph first. A random twelve of their butterflies and moths had two caterpillars (the Canadian Tiger Swallowtail's, the Pearl Crescent's), and the Black Swallowtail's is a pale, washed-out swallowtail. Recommended: yes, `--force` on the fetch and the fold, about an hour in a session now that iNaturalist is allowed. It changes photographs people see today | F257 |
| Correct the 28 familiar animals drafted in V3.37 | F249 |
| More nursery lists on the stock review page | F227 |
| Own photograph picks on the photo review page (optional: every native has photographs) | F247, F251 |
| Suggest or place a rain garden (V3.83 built it as a suggestion with one click to add, recommended), and whether its figures fit Edmonton: a downspout's water 2 m out, a rain garden 3 m from a foundation, 5 to 10% of the roof, 1 m inside the lot line, quoted from search summaries of the City's, EPCOR's and Saskatoon's pages ([plan](plans/V3.83-water-in-the-design.md#for-the-owner)) | F281's figures |
| A look at the rain garden's floor list (62 natives filed wet but not standing water) by someone who has planted rain gardens here | F281 |
| The barrel and roof figures (a barrel 200 L, at a downspout's foot within 1.5 m, a roof shedding 80% of a summer's rain) and what counts as wet on the City's heights (a basin over 5 cm deep, a draw gathering 400 m² of runoff), each one line in `src/runoff.py` or `src/zoning.py` ([plan](plans/V3.86-the-water-work-finished.md#for-the-owner)) | F281, F295's figures |
| What the water goes round (buildings, walls, raised beds, solid objects; not fences, hedges or decks), an extension's range (0.5 to 15 m, stopped 0.3 m short of a wall and 0.15 m inside the lot line), when water by a wall is said (standing within 1 m of it, or running within 1 m of it for 2 m), and the sentence asking that a downspout's water not be sent onto a neighbour's property, against Bylaw 18093's own words ([plan](plans/V3.87-water-that-goes-round.md#for-the-owner)) | F297, F298's figures |
| The 3D view on the laptop it is for: open it, press Ctrl+Shift+F and send a screenshot of the readout (frames a second, the renderer, what was turned down); and, where the 3D view says it has no graphics, which of the error screen's buttons worked ([plan](plans/V3.84-the-laptop-it-is-for.md#for-the-owner)) | F266's budgets |
| How big Plan My Yard's shrubs may be on an open yard: since V3.80 trees and shrubs carry at most half a plan's cover, so *Over two or three summers* on an open 150 m² yard plans about 153 plants where V3.79 planned 79, two thirds of whose cover was two 4.5 m shrubs and a willow ([plan](plans/V3.80-more-kinds-fewer-plants.md#for-the-owner)) | Plan My Yard's plan sizes |
| Plan My Yard's planting grammar (V3.88): the tall share (a fifth of a plan, where the sources say a tenth or less), the 300-plant ceiling, which six of the 32 plans measured reach short of the cover asked for, a yard with no front known seen from the south, the two-look-alikes limit for the whole plan and not only the kinds it picks, the open yard's band of Canada Anemone along its back lot lines, and the blank `spread_habit` of Canada Anemone and Spreading Dogbane, which spread by runners ([plan](plans/V3.88-plans-with-intention.md#for-the-owner)) | F301's numbers, F302 |
| The 3D preview's next shape, the V3.100 plan's questions still open (Y1 was the owner's start, built in V4.01, the version is V4.01 on, and Fly as a bee is in the default app since V4.03): the net's nearest insect within 5 m and never a bird (YD3, built so in V4.01); three reference photographs a plant for the 40 placed most (YD8); sound (YD10, *not yet* in V4.15). The rest are answered: the year and season sliders and the growth sources (V4.11), one walker (V4.14), houses by rule (YD4, V4.15; built V4.17) ([plan](plans/V3.100-from-a-demo-to-a-place.md#for-the-owner)) | F268's next step, sound |
| What a person on a drawn path sees over (V3.89): the sight line's numbers (a flower, grass or groundcover no taller than 20 cm plus two thirds of its distance from the path, `sight_lines.SIGHT` and `BASE_M`), which drawn kinds are places to stand (path, patio, deck, lawn, native lawn; a large lawn makes every bed's lawn edge low), a trail walked *through* with tall plants close on both sides as a per-path choice, a tall shrub with nowhere clear of the line (placed where it fits best, or left out), "beside" at 1.5 m, and whether to re-plant the example yard by V3.88 and V3.89's rules ([plan](plans/V3.89-seen-from-the-path.md#for-the-owner)) | F304's numbers |
| Four calls from the review of the 3D increments (V4.23), each with the review's recommendation: which house is yours when the yard outline holds only part of the lot (the building under the yard's pin as the tie-breaker); Look's 15 controls, the test's ceiling (the four viewpoints folded into one); *Beside the map* following a plant clicked on the map (follow there); the Flyover's months running November, the June shower, a July evening (the shower right after high summer) ([plan](plans/V4.23-where-the-features-meet.md#for-the-owner)) | the 3D preview's polish |
| Ask the City about the three raised beds inside its 10 m, and the tap ([plan](plans/V4.28-the-parks-third-version.md#for-the-owner)). Which park stays was answered on 19 December: version 3 alone, as *Look at an example park* (V4.37, F374); a second stands beside it since V5.21, at your asking (F530) | the park |
| **If it is the second park you take to the City** ([what it asks](THE_SECOND_PARK.md#what-this-park-does-not-settle)): may a rain garden be dug 10 m behind the top of the bank, and its way out inside those ten metres? That is an engineer's to say, of the ground and of the bank, before anybody digs. Who prunes and picks six fruit trees. And may the six benches stand 2 m from the fire pit, if they are of wood (the City asks 3 m of anything that can burn) | F530, F561 |
| **How much ground should Plan My Yard keep clear round a fire pit?** (found in V5.26, [measured](plans/V5.26-fruit-trees-away-from-the-fire.md#f562-a-plan-and-a-fire-pit)) It keeps off the pit's own ring and no farther: in six plans of two open yards a grass or a flower stood 0.3 to 0.7 m from the edge and a shrub's or a tree's crown came to 0.8 m at the nearest. The City asks for 3 m between a pit and anything that can burn. Recommended: nothing within 3 m that grows over 30 cm or stands dry through winter, and no shrub's or tree's crown at all, grown; gravel or lawn there reads as part of the fire circle. On a small back yard that is a circle 7 m wide, which is why it is asked | F562 |
| Your own rules for planting the park, as a list: which you would want Plan My Yard to follow on another landscape (the sight line, the step at a fence, flowers along every path, and any the app has not been told) | F380 |
| Whether the first split of the park's planting over the years reads right to you, and what order you would build it in | F378, F380 |
| Sweetgrass and prairie sage in the park's flower ring, named as native plants with nothing said of a use: the owner asked for them by name on 18 December, and V4.28 planted them so, on the owner's go-ahead for the layout as shown ("Plant it with 20 beds"). Anything said of them beyond their names, and whether the park is planned with Indigenous partners and with their consent, stays open (P12). The space held for them stood bare until the owner asked for it to be planted "in a fitting manner" (25 December): since V4.94 it is "Flowers, until a garden is planned here with partners", neither plant among them. Whether those words stay is the owner's to say | sweetgrass and sage (P12) |
| **Answered, 19 December 2026.** Four plants' edible-parts text carries use-tradition wording on the plant page and the website (Canada Rice Grass and Smooth Wild Rye: "historically used/ground into flour by Indigenous peoples"; Yellow Angelica and Yellow Flax: "traditional use"), found by the whole-repo review. Asked alone: "Should I reword those four to the plant part alone?" The owner: "Leave as they are". They stay; do not reword them and do not add to them. Still open from the same review: the website footer's sentence that the catalogue holds no plant-use tradition, which these four contradict | nothing |
| Whether Plan My Yard should choose each plant's kind by the shade where it stands (F382; since V5.13 the late fit plants again what it bares, so a shaded plan reaches its cover, but the choice itself is still made without the shade): V4.38 made the planner see a house's and a tree's shade, and measured that the plans hardly change, because most plants are placed without asking it; the late shade fit then trades about a third of a plan on a lot with a house. Recommended: yes, as the planner's next step ([plan](plans/V4.38-the-planner-sees-the-lot.md#f382--the-planting-chooses-kinds-by-the-shade-where-it-stands-found-not-built)) | F382 |
| The plant notes shown in a community member's detail (`src/polyculture_panel.py`), the one surface where the free-text notes still reach a person: keep it or take it out (the whole-repo review, V4.33) | the notes rule in CLAUDE.md |
| The Slope page where the City's bare ground is read (V4.38, F342): whether its *Interval* should default to 0.25 m, as the park's maps were drawn, rather than the 0.5 m it has always shown (0.25 can be typed in now), and whether its help line should drop "0.5 m" from "Edmonton has the City's 0.5 m LiDAR" (the status line says what was read: the bare ground, sampled every 0.4 m) ([plan](plans/V4.38-the-planner-sees-the-lot.md#f342--the-slope-and-water-maps-drawn-by-the-app)) | the Slope page's defaults |
| **Two questions about facts still open** (V5.24, [each with its sources](plans/V5.24-facts-with-a-source.md#what-is-left-and-whose-it-is); the four others you answered on 30 December 2026: "Make all five changes", [V5.25](plans/V5.25-the-five-changes.md)). 1. The six arnicas for people, "low" or "poisonous" (the grave warnings are about the European plant)? Recommended: low. 2. The newer rain figures, 1991 to 2020 (423 mm a year, not 456), once the official table can be read? Recommended: yes | F248 |
| **Eighteen more plants native in Saskatchewan too?** (V5.25, [the list](plans/V5.25-the-five-changes.md#nineteen-plants-and-eighteen-more)). Canada's plant list records them there under their varieties, so its answer for the plain name says nothing, and you were asked about the nineteen it does answer for: Alpine Bluegrass, Butte Primrose, Desert Shooting Star, Early Yellow Oxytropis, Hooker's Oat Grass, Late Yellow Oxytropis, Moss Phlox, Mountain Brome, Needle and Thread Grass, Pale Agoseris, Pink Pussytoes, Rocky Mountain Fescue, Showy Pussytoes, Silvery Lupine, Woodland Strawberry, Yellow Buckwheat, Yellow Flax and Yellow-flowered Locoweed. Nothing changes in Edmonton. Recommended: yes | F554 |
| **What "full sun" means.** Where *Classify planting zones* and the planner say full sun, part shade and full shade they count how many of nine moments are shaded (9, 12 and 15 h in March, June and September). The app's own lesson says six hours of direct summer sun is full sun and under three is shade. By the lesson's rule, May to September, six hours or more fall on 47% of the "full shade" on the pie lot, 22% in the new suburb, 18% on the bungalow's and 12% on the infill's. **On the five real yards the app calls 71 to 94% of the open ground "full shade".** Counted in hours from May to September, 38 to 68% is; and a back bed it calls full shade from end to end has 5.5 hours of sun on the middle day. Recommended: count hours from May to September. It would move plants in every plan with a house in it ([report](USE_TEST_2026-12.md#sun-and-shade-the-question-for-you)) | the planner's zones, F382 |
| **Should a plan lay its own beds when none are drawn?** Without one the plants stand in the lawn and read as weeds, in 3D and on the ground; with one the same plan is a garden. Since V5.13 the plan window says so and offers to draw one (F451). Recommended: yes, the plan's own groups drawn as beds, shown before they are kept ([report](USE_TEST_2026-12.md#what-matters-most)) | the first plan everybody sees |
| One figure the use test would put right, which changes a number people see (its two others are done since V5.24, the rain and the Blue Grama Grass's light): the Overview counts the ground under a conifer as ground to plant and calls it "bare" (on the pie lot 50 of 82 m² covered, and 20 of the other 32 under a spruce, where a plan plants nothing; since F463 the ground under a leafy tree is planted, and *Fill the gaps* leaves a conifer's alone) | the Overview |
| **What the app says leaves your computer, after V5.13's address search** (F453, [plan](plans/V5.13-a-use-test-and-the-rain.md)). Every Edmonton address is in the app now, so one typed there is found on the person's own computer and goes nowhere; the words (`services.PRIVACY`, with copies in the README, the guide and both release workflows) still say every one goes to OpenStreetMap, which is more than is sent. They are your promise, so they were not touched. Recommended, for the first two sentences: *"An Edmonton address is looked up on your own computer. Any other goes to OpenStreetMap's address search when you press Find, and so does a yard you click on the map outside the city, to look up its address."* | a true promise that says too much |
| Two doors the use test would open: 3D from the simple app's View menu (M2 keeps it with the Advanced tools; once the plan's strip is closed the only way there is a link at the foot of the Overview), and *Sun & Shade* opening on June in winter (it opens on the date nearest today, on purpose since V3.97; people plan a garden in winter for summer) | M2, V3.97's rule |
| **How full the example yard should be** (F491, [plan](plans/V5.13-a-use-test-and-the-rain.md#the-example-yard-f491)). You chose "over two or three summers" on 29 November, and on 28 December "feel free to upgrade and improve the example yard". It has 516 plants of 40 kinds now for 141 of 20, reads as planted in its first summer and is full in its third; it also says what that costs: $4,400 to $8,800 at a nursery and 128 to 265 hours in the first year, for $1,250 to $2,500 and 64 to 133. **Three ways**: keep it; go back to a light one; or the same garden over three summers, the front bed first ($1,600 to $3,300), the rest of the front next ($900 to $1,800), the back last ($1,900 to $3,700). Recommended: the three summers, once the row below is a yes | the first garden most people will open |
| **A yard planted over the years counted by the year** (F378, its first part). *Planted over the years* sets what goes in when, and the 3D shows it; the Overview's cost and hours, *Hours of work* and the Water page still count all of it in the first year, so staging a garden seems to save nothing. Recommended: yes, each year's plants and ground counted from their own year. It changes the numbers of staged designs and of no other | cost, hours and water of a staged design |
| ***Native only* beside *Edmonton natives only*** in the plan window's *More goals*, with the Advanced tools on. The first means native to the province; you ruled in V3.58 that Edmonton's own natives are the catalogue. Recommended: take *Native only* out where a region has its own list | V3.58's rule, one tick |

---

## C · Photographs and observations

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F73** | **"In my yard, on this date."** Tag a person's photo to a *placed plant* and a *date*, so it becomes an observation: F51's phenology prompt ("we predict X in bloom around now: early, late, on time?") lands there, the old F33 journal is delivered with the best possible entries, and after two or three seasons the person owns their own site's bloom dates. The `taken_on` column exists (`src/db/photos.py`, schema v55): UI work, no schema bump | M | Low | P11, P4 |
| **F74** | **The seedling sheet.** In May a first-year conversion is forty green rosettes and the beginner weeds their own milkweed. The `seedling` photo slot, keyed to the planting map's numbers (F41), printed with the plan; honest where there is no photo (P9). **Blocked on content**: almost no species has a seedling photograph | S–M | Low | P11, P8 |

## D · The designer's workflow

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F113** | **Design variants, side by side.** *(F90 until V2.52; F90 is the plant directory.)* "Duplicate as a variant", then a comparison: habitat score, cost range, first-year and steady-state hours, food-web status, species and wildlife counts, native ratio, with the differences named. Every number exists; holding two projects at once and comparing them is the missing part. Options with their trade-offs rather than one confident answer is P9 at the scale of a design | L | Med | P9, P1 |
| **F93** | **Reusable palettes.** Save the current selection as a named palette and apply it to a new site **with site fit checked again**, which a person cannot do quickly and the app can. Extends `polycultures`, which already keeps user rows through a reseed | M | Low | P1 |
| **F350** | **The overlays' labels without the dark pill.** Found by V4.30 ([plan](plans/V4.30-the-maps-labels-given-room.md#found-on-the-way-the-overlays-labels-f350)): a shadow's name on the sun path, a spot height, "▼ downhill", the shelter zone and a contour's height (`06-overlays.js`, `06b-contours.js`) borrow the object label's class `structure-label` with `iconSize: [0, 0]`, so each is a dark pill beside its words, the fault V4.30 took off the design's own labels; a contour's label has its own pale ground under the pill. Their own class each, sized to their words, and a look at each of the five overlays drawn with real data before and after; whether the overlays' labels should also give each other room (`labelRoom`, `11c-label-room.js`) is the same look | S | Low | P5 |

## E · The Learn side

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F105** | **Challenges and achievements.** Briefs with win conditions over the sandbox ("support 5 bee species on 20 m²", "something in bloom every week April to October"), scored by `habitat_score`, `forage_calendar` and `habitat_nudges`. **Achievements for going outside**, or the game argues against P11. F32 and F73 are the hooks | M | Med | P11, P13 |
| **F85** | **The companion.** *(Absorbed F106, the same feature filed twice.)* A fauna guide (a caterpillar, a bee, a chickadee) that explains the app as you go, starting with Site Info. Reuses `onboarding.py`'s progress model, `docent.py`'s beat shape and `learn_state`. New: a widget-anchoring idea, tour progress kept, **and the art**. It should push people outside, not keep them at the screen (P11) | L | Med | P5, P13 |
| **F107** | **Hand-painted butterfly and moth wings.** `scripts/tune_fauna.py` already edits wing shape, colours and pattern with drawn vocabularies. Missing: the painting. The animal models ship with **no UVs and no textures by contract**, so the wing material needs its own path in `09-models.js`, plus a template, an import path (`photo_import`, which strips a yard's coordinates) and a slot that survives a reseed. A conversation about the template first | L | Med | P13, P5 |
| **F83** | **Know the plant by its characters.** Show a photograph, ask for the leaf shape or flower arrangement, score it, with the 64 drawn vocabularies in `html/botany/`. Field Study's topics (V3.40) name plants from photographs; asking for the *character* is what is left | M | Low | P5, P7 |
| **F88** | **The Learn tab as a curriculum.** Three lessons were drafted in V3.41 for the owner's rewrite ([plan](plans/V3.41-three-lessons.md)). Left: the app and the fauna tracks, and progress kept between sessions (`learn_state` can hold it). **P12 applies**: a flora track must not become a route to plant-use knowledge, and every new learning surface joins the scan in `tests/test_plant_directory.py` | L | Low | P5, P7 |

## G · Notes and going outside

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F86** | **Notes that add up.** *"Make a note from any menu or on the design itself and have all these notes feed a master note doc that can use this info in a functional way."* Site › Notes shows the site walk, the design journal and the map's pinned notes on one page since V3.08; the stores are still separate. The hard half is "functional": decide what a note can *do* (become a task, pin to a plant, date an observation) before joining the storage | M | Med | P11, P4 |

## H · Depth and relationships

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F49** | **Ornamental to native swap card.** The garden-centre moment. A curated `native_swaps_master.json` (ornamental, the role it plays, the native keyed to a real plant, the gain), a table and a lookup; a 25-row list of what Alberta garden centres sell proves it | S–M | Med | P6, P8 |
| **F38** | **Notes for degraded ground.** Cited restoration techniques for contaminated and compacted ground. Content, directional | S | Low | P8 |
| **F18** | **A repair sequence from the soil.** From measured soil and disturbance, recommend pioneer cover, soil builders, then the target community: `property_data.fetch_soil`'s pH and texture against the plants' pH ranges and `succession.successional_role` | M | Med | P8, P4 |
| **F25** | **Mycorrhizal and symbiosis edges.** Frankia, ericoid, AMF from plant notes as data: a table, a `UNION ALL` arm in the `relationship_edges` view and an `EdgeKind`, and the web and the API carry it. The data is the bottleneck (mostly genus-level) | M | Med (schema) | P3 |
| **F26** | **Successional-sequence edges.** "Pioneer A prepares the ground for climax B", directed, driving planting order and the timeline | M | Med (schema) | P3, P4 |
| **F21** | **Ecosystem services as ranges.** Carbon, stormwater, cooling, pollination beside the habitat score, **only if the ranges stay wide and said** | M | Med | P6, P9 |
| **F36** | **Community spacing from competition.** Offsets from canopy and competition rules rather than fixed ones, refining F22/F35's naturalistic spacing; partly met since V3.59, when the seeded communities are laid out by rule (`community_layout`) | L | Med (schema) | P1, P4 |
| **F27** | **Habitat corridors.** The design against natural features nearby; needs outside data | L | Med | P3 |

## I · 3D fidelity

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F397** | **An opening that remembers.** The 3D view works a yard out from nothing each time it opens: 17 s of the background threads' time for the example yard and 57 for the park, spread over three or four of them (V4.86). What they make could be kept on disk, by the app's own loopback server, and read back, so a yard opened again waits for the graphics card alone. It is some hundreds of megabytes, so it needs a limit, and a name for each piece that changes when its plant's model or facts do. With it: an opening whose trees stand before its flowers ([V4.86](plans/V4.86-the-3d-scene-quicker.md#what-is-left)). The other half of this row came with [V4.88](plans/V4.88-a-month-beside-the-one-that-stands.md): a month put together in slices beside the one that stands, months kept as they stood, a second opening that builds nothing, and a first one that is begun before the click, which leaves this row to a computer just started and to a design never looked at | L | Med | P4 |
| **F399** | **The last waits of the 3D view**, as V4.90 left them, each measured in the example park ([plan](plans/V4.90-an-edit-that-asks-for-what-is-seen.md#what-is-left)): ~~the Fly door's markers are three things each, drawn one by one~~ (one drawing since [V4.92](plans/V4.92-a-frame-of-fewer-drawings.md)); a plant placed in 3D shows with the whole scene after 2 to 3 s (it could be drawn where it was put at once); and the map takes its 2,300 markers one call at a time after such an edit (0.06–0.15 s of the window) | M | Low | P13 |
| **F400** | **What a frame of the 3D view is still made of.** The example park is 608 drawings from the street since [V4.92](plans/V4.92-a-frame-of-fewer-drawings.md), for 2,130. Nearly half of those are the bodies of its trees and shrubs, each a shape of its own, and most of the rest its plants' pictures, each with a texture of its own. One buffer for many shapes, and one texture of many layers, would make them a few dozen. It changes how every plant is drawn, so it waits for what the owner's graphics card says of V4.92 (the box of Ctrl+Shift+F) | L | Med | P13 |
| **F35, the rest** | **A colony that knows what it stands on.** A spreading plant's young are set round it in a spiral as the years go by (`spreadPlacements`, `html/scene3d/04-quality.js`), and nothing asks what is there already. At year 10, in the owner's walk of the flowers, 9 of the 32 stand on the flagstone path; and two of a coltsfoot's planted beside a pond stand in the water. Each should take the next place in its spiral, or none, where there is water, paving or a building. Found by [V5.01](plans/V5.01-the-last-eighteen.md#how-it-was-checked) and left alone: that file was another session's at the time | S | Low | P1, P4 |
| **F114** | **Wing patterns as geometry**: eyespots and bands, deferred from F84. Written and removed once (the marks would not render, a coplanar ordering problem); the data, vocabulary and bench are in place | M | Med | P13 |
| **F117** | **Fruit drawn at its size.** A shrub's fruit is a card held into winter since V3.63 (`15d-woodyfruit.js`); every other fruit is still a point sized by its form (3–16 cm since V3.43), estimates until a fruit's own size is recorded | S–M | Low (schema for the size) | P13 |
| **F118** | **Better creature models.** As filed, the bee is spheres and two flat discs; the birds were rebuilt in V2.97 (F174). Blender work in `scripts/blender/assetlib/fauna.py`, driven by the morphology all flying groups now have. The V3.98 review adds a soft shadow under the flyer, so its height over the plants can be judged | M | Med | P13 |
| **F119** | **Birds and mammals from data, not name tables.** Birds take their body from their genus since V2.97, their colours still from a name table; one span-to-length ratio per build draws long- and short-tailed birds 14–25% off, and `bird_morphology` records no body length | M | Med (schema) | P13 |

## J · Data jobs

*Jobs that move data rather than code, most with tooling that exists. The owner's decisions they
wait on are in the table at the top.*

| Job | What is left |
|---|---|
| **Photographs** (F257) | Every plant has one since V5.24 (F545). **172 of 1,140 animals** have none since V4.47's run, made in a session ([plan](plans/V4.47-the-animals-photographed-and-the-birds-read.md)): 133 of 338 bees, 36 of 406 other insects, 3 of 341 butterflies and moths, no bird or mammal. Of the 172, one's owner took it down (the Great Golden Digger Wasp's; the next run asks for another), 8 are genus rows (*Bombus spp.* and seven more), where which species stands for the genus is a person's choice, and 163 are species iNaturalist holds no photograph of that may ship. The fetch asks every species, bees first, under iNaturalist's own name where it differs, an adult's photograph first (`scripts/fetch_animal_photos.py`); left is asking the 163 again in a year or two (`--misses`), and the 295 photographs from before V4.47 by the adult rule if the owner agrees (the table at the top) |
| **F247 lead photographs for the top 60** | Every one has photographs since V3.55; left is the owner choosing the one that leads, for beauty, on the photo review page (F251) |
| **F248 poison ratings, the rest** | 73 of 424 plants are rated for pets or people. V5.24 looked up 93 with no rating and wrote the 24 a named authority answers for ([every one](plans/V5.24/poison-and-thorns.md)). Left: the ones whose sources conflict or are thin (Labrador Tea, Tall Lungwort, MacKenzie's Hedysarum, Water Parsnip and more), better read at the pages than through a search engine; and the owner's calls, in the table at the top |
| **F249 the animals an Edmonton homeowner knows** | 28 drafted in the V3.37 plan for the owner to correct into the pack's `overview.familiar_animals` |
| **F243 usability sessions** | Three to five Edmonton homeowners, seven tasks; the notes page and a pre-flight test exist (V3.32) |
| **F227 where each plant can be bought** | The mechanism and the first five lists shipped (V3.25–V3.26: 70 of 250 natives Available). Left: more nurseries' lists, pasted on the [stock review page](https://claude.ai/artifact/M34LyMq1RPqXcNRTLuDmwW) and folded in (`tools/stock_review/README.md`). For *Where to buy*, V5.24 found three more: Bedrock Seed Bank ([Saskatchewan's list of suppliers](https://wsask.ca/wp-content/uploads/2025/05/Native-Plant-Material-and-Services-Supplier-List.pdf)), Clark Ecoscience and Sustainability ([the City of Edmonton's](https://www.edmonton.ca:443/sites/default/files/public-files/assets/PDF/NativePlants-Suppliers-AvailabilityList.pdf)) and the Alberta Native Plant Council's [map of suppliers](https://emeraldfoundation.ca/aef_awards/connecting-albertans-with-native-plant-suppliers/). Adding a shop is the owner's |
| **Larval-host records from life stage** | GloBI's life stage came back for 41% of records (F128, V2.62): the route to about 700 refused `larval_host` edges, and to the 18 admitted animals with no row because every record of them is an adult nectaring |
| **Three names that need a flora** | The 18 recombinations VASCAN accepts keep their familiar names, and 16 show the newer one on the plant page since V3.79 (`src/newer_names.py`, [plan](plans/V3.79-the-numbers-move-once.md); *Carex raymondii* and *Spiraea betulifolia* are held back, their matches in doubt). Left: look-ups in a printed flora: *Carex rostrata* / *utriculata*, and "Indigenous Ricegrass" and "Rat Root" / "Bear Root" as P12 questions ([plan](plans/V2.82-the-harebells-were-not-swapped.md)), and the two held back |
| **F168 candidate species** | 50 natives the catalogue does not carry, in [`CANDIDATE_SPECIES.md`](CANDIDATE_SPECIES.md); in through the pending file and a VASCAN run |
| **F171 the real Green Milkweed** | The row is Oval-leaf Milkweed since V3.18; add *Asclepias viridiflora* through the pending file, which needs VASCAN |
| **F201 the soil pH ranges' source** | All 424 rows carry a range and none says where it came from (102 at exactly 5.5–7.5). Since V3.79 the pH only orders ([plan](plans/V3.79-the-numbers-move-once.md)), so a range no longer hides a plant; recording a source per row stays a data job. The USDA's ranges for some 200 plants should be in [the owner's USDA file](DATA_GAPS.md#the-one-file-that-would-settle-most) (F549) |
| **The labels behind the Edmonton specimens (F220)** | The point cache keeps a sheet's place and year, not its label, where "cultivated" is written. The text of the ~2,000 sheets within 50 km would settle questions like Manitoba Maple's 14 collections. Needs egress (GBIF answers 403 in a session) |
| **F391 four animals listed twice** | Found by V4.47's photo fetch: iNaturalist answered each pair of names with one species, and each name carries plant links from a different GloBI source. Merging waits on the owner (the table at the top) |
| **Bird morphology** | All 49 rows `verified = 0`, entered from the literature with no network; wing area null for every row. AVONET (CC BY 4.0) and Dunning's handbook, in a session with egress |
| **F334 Alberta by its own outline** | `scripts/fetch_fauna_nativity.py` asks Alberta and Saskatchewan as boxes (`PROVINCE_BOXES`), and Alberta's, 49–60° N by 110–120° W, takes in the BC interior west of the divide: an animal's `ab_records`, the nativity verdict made from them and each pack's province count (`animal_records.json`, `fauna_fit`'s *elsewhere*) count BC's records as Alberta's. V4.07 found it in the bird months (64,447 Spotted Towhee records in the box, a bird scarce in Alberta) and asks by GADM outline there (`gadmGid` `CAN.1_1`, `CAN.12_1`). The same change in `fetch_fauna_nativity.py`, a long run on the owner's PC, then the verdicts compared before any is changed, the Regal Fritillary first (*Speyeria idalia*, native here on one Alberta record) ([plan](plans/V4.07-the-birds-checked.md#3-what-the-records-say-25-agree-13-changed-11-unread)) |
| **F326 where the growth rates come from (the rest)** | V4.20 sourced the 200 plants the USDA PLANTS database rates ([plan](plans/V4.20-the-growth-rates-sourced.md)); the band and the words are `src/growth_sources.py`. Left: **224 plants** whose years are still the catalogue's estimate (the USDA lists 206 of them with no growth characteristics, five only as cultivars), and **nine** the USDA files under older names (*Anemonastrum canadense* is its *Anemone canadensis*, *Erythranthe guttata* its *Mimulus guttatus*, …): a name table in `scripts/fetch_growth_sources.py` and one more run. Beyond the USDA, YD7's extension pages and growers' guides, which a session's network does not reach |
| **F549 a source for how a plant grows** | V5.24 looked up the light and soil of 39 plants and the flowering months of 19 ([each](plans/V5.24/light-soil-and-months.md)); [which facts have a source](DATA_GAPS.md#where-the-facts-stand) is counted from the data. The light, soil, cold zone, height, flowering and fruiting months of the rest have none. **First step, and the owner's:** attach [the owner's USDA file](DATA_GAPS.md#the-one-file-that-would-settle-most), which should answer for some 200 plants at once. Then two documents from here, whose sites a session cannot open: the [University of Saskatchewan's catalogue](https://research-groups.usask.ca/urban-ecoservices/documents/pollinators-catalogue.pdf), which gives flowering months by number for plants of Alberta and Saskatchewan, and the City of Edmonton's [list of native perennials](https://www.edmonton.ca/residential_neighbourhoods/PDF/NaturalYards-NativePerennials.pdf), early, middle or late. The rows go in `scripts/seed_growing_facts.py` |
| **"Pioneer" in 40 plants' notes** | What WD-6 (V3.19) left: the word is in the free-text `notes` of 40 rows, which no screen shows (L8). Tidy when those rows are next touched |

## K · Legacy ledger

*Still "Planned" in [`ROADMAP.md`](archive/ROADMAP.md), which is otherwise history. Not ranked.*

| ID | Feature | Note |
|----|---------|---|
| **X1** | Google Earth KML/KMZ import and export | The scan and OSM imports cover most of what it was for |
| **X4** | Sharing designs through an online library | `.perma.geojson` is portable; the missing part is a place to put it |
| **V1** | Vegetation layer indicators | Partly covered by the relationship web's layer filter and the 3D layers |
| **P4 / P5** | Crop rotation tracker · "energy leak" mapping | **Retirement candidates**, from before the move to native habitat |

## M · Found by the V2.83 review

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F157** | **A site build anybody can repeat.** The published site has no analytics and no feedback form because the flags are typed by hand. A checked-in config and a build that refuses to publish without it; needs the owner's Umami ID and feedback URL | S | Low | P9 |

## N · Found by the Bur Oak question (V2.86)

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F166** | **Larval-host records by genus.** The butterfly and moth file names host genera (*Salix*, *Populus*) that `src/db/derived_edges.py` never expands, as it does for nectar. A new tree would get edges on arrival; it moves the edge layer and every score that reads it | M | Med | P3, P9 |

## O · Found by the 3D model audit (V2.87)

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F172** | **Catalogue corrections the audit found.** The flower colours are done (V3.34). Left, as listed in V3.34 and not checked again since the V3.48–V3.67 model work: three habit records (Northern Bedstraw "sprawling", Western Wood Lily "grassy", Water Arum's spathe counted as 40 flowers), 21 bird colour rows, 21 bee genera missing from the look table (64 bees wear the default), Spiked Water-milfoil's English name (the usual name of the Eurasian invasive), Buckbean's leaf size, Wild Clematis's flower | S | Low (reseed) | P9, P13 |
| **F173** | **Insect body plans.** A wasp, a true bug, an ant, a grasshopper, a moth at rest; V2.88 put these on the nearest model and flagged them `interim`. Reaches 92 wasps and sawflies, 33 bugs, 6 ants, 7 grasshoppers and 189 moths | M | Med (Blender) | P5, P10 |

## P · Found by the V2.98 review of picking and placing

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F202** | **A community drawn as one thing.** Nothing outlines a placed community: its members share an id the move tool reads, and nothing else. An outline (the members' hull or the community's radius), on placement and load, following a move, with the name on hover | M | Low | P10 |
| **F204** | **3D terrain past the boundary, where only the coarse model answers.** Since V4.26 the 3D reads the fine heights (the City's LiDAR contours, HRDEM where read) out to what stands round the outline, 60 m at most. Where only the coarse model answers it still covers the outline's box, and past it the ground is a level terrace. Widening it multiplies the Open-Meteo requests, for a model whose cells are 30 m and which reads tree canopy as ground | S | Low | P9 |
| **F219** | **A colour per species, as a third legend mode.** Set aside by the owner once the numbers could be seen (V3.11). Needs its own marker style (measured: about a dozen colours stay apart; today's marker is three quarters outline) | M | Low | P5 |

## Q · From the owner's answers to the V3.05 surface audit

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F206** | **A community's page, the rest.** The page beside the list shipped in V3.09–V3.11. Left (T9): two pages side by side, and editing a community from its page ([plan](plans/V3.09-community-page-and-features-scan.md)) | M | Med | P10, P13 |
| **F207** | **Buildings and trees from the map and the satellite together, the heavier steps.** *Scan this area* shipped in V3.10. Left (T6–T8): open building footprints, the satellite lined up automatically, buildings from the owner's own imagery; a licensing question about Esri pixels stands in front of T7. **Inside a region pack with a city's LiDAR, V3.95 (F306) does all three from the survey**: roofs no map has, outlines moved onto the roofs, heights measured. What is left is for everywhere else | L | High | P5, P11 |

## R · Updating an installed copy

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F229** | **One click on macOS.** Today the disk image opens and the person drags, replaces, quits and reopens. A helper that waits for the app to quit, swaps the bundle with a rollback and reopens it; today's steps when Applications is not writable. Try it on a real Mac before it ships | M | Med | — |

## S · The homeowner's path (the V3.17 plan)

*The plan's code is finished; what is left is below, the owner's steps in the table at the top,
and its data jobs (F243, F247–F249) in group J.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F242** | **Finishing, the owner's steps.** Everything buildable shipped V3.18–V3.32 (licence, services, prereleases with a promote step, the guide, the runbook, pinned libraries). Left: the feedback mailbox, a second maintainer, and promoting a release | S | High (outside parties) | — |
| **F250** | **Your yard month by month, as the eye has it** ("your June is all yellow"). The chart is built (V5.03, F408): each month a column in its own flowers' colours, **by kinds**, so a hundred coneflowers and one aster count the same in it. Left: the month by how many of each stand there and how wide they are | S | Low | P13, P4 |

## T · The owner's test run of V3.37 (the V3.38 plan)

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F255** | **The walk teaches one plant at a time, the last step.** Built V3.38–V3.39. Left: the owner's review of each walk's lead species (D7) | S | Low | P3, P5, P10 |
| **F256** | **The score and features in the walk.** Animals fed and the Habitat Value Score above the walk with their change; a bee hotel, brush pile, snag, leaf litter or bare ground added and pulled. The points by what each does, leaf litter and bare ground in the Yard tab and a bee hotel's yearly tubes shipped in V3.79 ([plan](plans/V3.79-the-numbers-move-once.md)) | M | Med | P6, P9 |

## U · The 3D preview (the V3.43 plan)

*Six of the eight increments shipped (V3.43–V3.53). [The V3.43 plan](plans/V3.43-the-3d-preview-reviewed.md) is the handover.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F266** | **Big trees, full beds** (3D-7). Triangle budgets by crown size, herb bodies with leaf mass, detail levels that differ (D7). Also, from the V3.98 review: each plant turned and tinted a little, its drawn size within ±5 % (so the size a card states is the size drawn), and crowns kept off walls. Blender | L | Med | P5, P13 |
| **F268** | **The plant models against photographs**, ongoing. All 250 Edmonton natives read and drawn from their own numbers (V3.48–V3.67: wildflowers, shrubs, trees, vines, grasses; mean score 5.86 after V3.67c). Left (every plant of today's Edmonton list has a model made by hand since V5.01): prickly-pear, cones and the clematis's seed heads, the jack pine at 4, and the 174 plants outside the Edmonton list, unread. The V3.62 and V3.67 plans' tables rank what is still wrong. Absorbed F115, F116 and F180 in V3.77. **Next (V3.100, the owner: "I'm happy to select the best images to base design off of")**: the owner picks three reference photographs a plant for the 40 Plan My Yard places most, on a page like the photo picks (V3.35), and those plants are read again against them (YD8) | L, ongoing | Low | P5, P13 |
| **F270** | **Who is eating here, by the animal's own season.** *Through the year* shipped in V3.55 and its animal photographs in V3.76; a month is still the plant's month, because only bees record a flight season | S | Med | P10 |

## V · A new tester (the V3.69 plan)

*Verbatim in [`USER_FEEDBACK.md`](USER_FEEDBACK.md); traced and ordered in
[the V3.69 plan](plans/V3.69-a-new-tester.md). Each section is planned before it is built.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F277** | **The scan in seconds**, what is left: the region's buildings, treetops and slope shipped with its pack, for a scan with no network. (Since V3.81 the first tree scan no longer downloads Meta's 15 MB tile index; since V3.95 a scan in Edmonton reads the map tiles and the City's LiDAR at once, 2–4 s the first time in a neighbourhood and under one after, F306) | L | Med (installer size, licences) | P8 |
| **F278** | **Sun and shade as one path**, what is left: the page's steps in order (what casts shade, show it, move through the day), the time scrubber on the map in a bar like the placement bar with a play button, and the sun's arc drawn at the slider's time so it explains the shadow. (*Already here* on the Yard tab, Site › Features retired and Sun & Shade's first line linking there shipped in V3.81, [plan](plans/V3.81-a-site-you-can-trust.md)) | M | Low | P5, P11 |
| **F299** | **How much water a rain garden holds**, not only where the water goes: a garden's depth and the storm it holds, so the offer is a choice rather than the 5–10% rule; how often its overflow runs; a building with no downspout drawn, whose roof's water is counted nowhere (found in V3.87, [plan](plans/V3.87-water-that-goes-round.md#found-f299-and-f300-f296-stays-open)) | S–M | Low | P4, P9 |
| **F300** | **Shaping the ground**: a berm, or ground graded away from a wall, as a kind the water's walk reads as a change in height, so water standing against a foundation can be fixed in the design and not only led away (found in V3.87, [plan](plans/V3.87-water-that-goes-round.md#found-f299-and-f300-f296-stays-open)) | M | Med (the heights are the City's; a drawn change must say it is the design's) | P8, P9 |
| **F302** | **A seeded community laid out by the bed's depth**: a community Plan My Yard places keeps its own layout (`community_layout`, V3.59) and is seated by the plain cell score, so its tall members can stand at a bed's front; every other plant is graded from where the bed is seen since V3.88 (found in V3.88, [plan](plans/V3.88-plans-with-intention.md#found-f302)) | M | Med (changes the library's pages too) | P2, P13 |
| **F305** | **A drawn path's edge planted on purpose**: since V3.89 nothing taller than the sight line stands beside a drawn path, patio, deck or lawn, but nothing plants that edge either, as the street's 1 m band of low plants is planted (`street_band`). In a yard big enough that the plan reaches the 300-plant ceiling before its fill gets to the path, the metre beside a trail is left nearly bare: 11% → 2% covered on a 25 × 18 m back yard, 13% → 8% on the 20 × 15 m trail yard (the small front yards held at about half covered). A band of low plants in repeated drifts along each path, what the path-edge guides plant, which spends part of the plant ceiling on the edges; the owner's call how much (found in V3.89, [plan](plans/V3.89-seen-from-the-path.md#found-f305)) | M | Med (the ceiling's share) | P2, P13 |
| **F382** | **The planting chooses kinds by the shade where it stands.** Found by V4.38's measurement of F296 ([plan](plans/V4.38-the-planner-sees-the-lot.md#f382--the-planting-chooses-kinds-by-the-shade-where-it-stands-found-not-built)): since V4.38 the planner's zones and scored cells see the house's shade, but the scored cells seat only each drift's first plant; the drift's other members, the seeded communities and the fill (`plan_cover.fill_to_cover`) place most of a plan by geometry, so on a 30 x 20 m lot with an 8 m house 85 of the 117 sun-only plants still stand in its shade, and the late shade fit (`plan_shade.fit`) trades about a third of the plan for kinds that take it (82.6 of 300 over five variants), undoing part of the bed's grammar. A fill and drifts that ask the spot's shade when they choose a kind would leave the late fit little to do. **The owner's call**: it changes every plan on a lot with a building or a tree, in the grammar whose numbers wait on the owner | M | Med | P2, P9 |
| **F283** | **The walk as a game in the simple app**: net, plant, smell | M | Low | P5, P13 |
| **F284** | **The years passing, in every view**: a play button on When and Season | S–M | Low | P4 |
| **F286** | **The first launch says it is working**: no (Not Responding) at start | S–M | Low (needs a Windows measurement) | — |
| **F288** | **Structures you can believe**, part 2: the objects that stay objects rebuilt ([review](plans/V3.69-structures-and-shapes-reviewed.md); part 1 shipped V3.70). (The owner's fire pit "drawn as a shed" in V3.77 was the map placing the previous object: F294.) | M | Low | P9, P13 |

## W · The owner's scan of their own yard (the V3.95 plan)

*The owner, V3.94: the scan "took over a minute", its trees "not properly scanned whatsoever",
and its review list could not say which row was which. Speed and accuracy shipped in V3.95
(F306), and the review's numbers, rings and hiding in V3.96 ([plan](plans/V3.96-which-row-is-which.md)).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F307** | **The rest of the scan's review**: a crown's edge dragged on the map (its width is a number beside the list since V3.96), and a tree the scan missed added with a click while the review is open (the map's *Tree* tool does it now, outside the review). V3.96 shipped the numbers, rings, hover, map clicks and hiding ([plan](plans/V3.96-which-row-is-which.md)) | S | Low | P5, P11 |

## X · The 3D and UI polish review (V3.98)

*An outside review the owner passed on, 11 December 2026, kept word for word in
[`feedback/2026-12-11-3d-and-ui-polish-spec.txt`](feedback/2026-12-11-3d-and-ui-polish-spec.txt). About a
third of it was already built; [the plan](plans/V3.98-the-3d-polish-review.md) gives each ask its verdict and says what
was not taken and why (cascaded shadows, an orthographic camera, a 60-frame target, four detail
steps).*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F316** | **The first second.** Check a cold start on Windows for a white flash before the dark window paints; if there is one, set the window and web views' background before they show | S | Low | P13 |

## Y · The owner's notes from using the 3D preview (V3.100)

*The owner's own notes after many sessions with the 3D preview, 12 December 2026, kept word for
word in [`feedback/2026-12-12-owner-3d-notes.txt`](feedback/2026-12-12-owner-3d-notes.txt):
"The current state of the 3d is like a demo and I want to work toward a final product."
[The plan](plans/V3.100-from-a-demo-to-a-place.md) walks the preview as a newcomer meets it, gives each note its
cause in the code, and orders these rows as eight increments, Y1 to Y8. The growth sources are a
data job, F326, in group J.*

*Every row of group Y has shipped: the last, F331, in V4.17 ([plan](plans/V4.17-houses-by-rule.md)).
What is left of the owner's notes is the rest of F326 (group J; the USDA's half shipped in V4.20), F268 (group X) and the open questions in
the table at the top.*

## Z · The owner's notes on the example park (V4.27)

*The owner, 17 December 2026, on the park's second version and the maps drawn for it: "I really
love the improved slope and water visuals you generated as part of the process. Perhaps there is
room to integrate that work flow/style into the app itself?" The layout comes first ("I'd like to
just solidify the layout before building everything out"); [the plan](plans/V4.27-the-parks-second-version.md)
has the maps and what they were made of.*

*Then, the same day, with two layouts asked for, three notes for later: "The human figure walking walks all wrong, facing backwards from the direction he is heading. I want the platform to be raised and the benches to be benches not just rectangles." They are F343 to F345.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F344** | **A deck can be raised.** The park's overlook, which raised it, left the park on 18 December (V4.28); the feature stands for any deck. The park's overlook is a deck, drawn as boards on the ground: the design records no deck height, so `02d-kinds.js` draws none (P9). A height on the deck kind, as a raised bed has `raised_cm` (the Yard palette's option, one stated default): in the 3D on posts with a fascia, a railing past a stated height, and the walker stepping up onto it as onto a raised bed's soil (`siteRiseAt`). The park's overlook raised at the top of the bank | M | Low | P13 |

*F346, the park's third version, shipped in V4.28, and F343 and F345, the walker and the benches, in V4.29 with the fire pit as a steel fire ring (F348); the map's labels given room (F349) in V4.30; the plan, keyed (F351) in V4.31; the slope and water maps (F342) in V4.38, which found F386 and F387; the contours joined whole (F387) in V4.43; the fine heights on the City's bare ground (F386) in V5.13; all in the archive.*

## AA · Found by the whole-repo review (V4.32)

*A design file somebody sends could run script in the map and read the person's files. V4.32 closed the routes found (F352, [plan](plans/V4.32-a-design-file-is-not-trusted.md)); V4.40 took the map off `file://`, so script in it reads no file (F353, [plan](plans/V4.40-the-map-off-file.md)); V4.44 gave the map and the 3D viewer a Content-Security-Policy, so script in either can send nothing to a host the page does not name (F388, [plan](plans/V4.44-a-policy-for-the-pages.md)), both moved to the archive. F354 is what V4.32 left.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F354** | **The updater checks what it downloaded.** A SHA-256 published beside each installer and compared before it is opened; then a signature whose key is not on GitHub. Pin the release workflows' actions by commit. The owner's part first: two-factor on the account, and a rule protecting `V*` branches and `release-*` tags | M | Med | – |

## AB · The road to 9.8 for flowers (the V4.35 programme)

*The owner, 19 December 2026: "scheme up ways to get to the 9.8/10 for the flowers because I am serious about improving how they look". [the road to 9.8](plans/V4.35-the-road-to-9.8-for-flowers.md) is the reasoning, the order and what each step needs; step 1 (F360) and the picking page (F361) shipped in V4.35, step 4 (F363, a flower's back) in V4.41, which left F389. **The owner holds every row here until their review is done** (20 December 2026, under *Waiting on the owner*). A flower is scored on seven parts by its lowest, about 3 to 4 today.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F371** | **A score that can be checked.** A session reads each plant the owner has picked references for and scores its flower on the programme's seven parts, beside the form readings (`scripts/model_review.py`); the model's flower colour against the picked photograph's as a number CI can hold. Waits on the owner's picks (thirty plants to start) | M | Low | P9 |
| **F362** | **Colour from the photographs, and a second colour.** A petal's colour at base and tip, how far the base runs, its markings: drawing-only characters read off the picked photographs; `flower_color` is the filter's and stays. The cheapest large gain. **Ask first** (new data, a schema bump) | M | Low | P5, P9 |
| **F364** | **A grammar of the flower's own characters.** Ten more recorded characters (ray attitude, disc shape, petal tip, corolla type, tube, lips, stamens, doubling, attitude, bracts), each a builder every flower layer shares. Several releases, by corolla type: composites, pea flowers, two-lipped | XL | Med | P1, P5 |
| **F366** | **Light at a flower's scale.** In the Fly door: depth of field, shadow and occlusion at a petal's size, a tone curve that keeps hot colours. Lifts every flower at once. Behind the adaptive quality; the owner measures the frame rate before it is the default | L | High | P5, P13 |
| **F368** | **Petal surfaces, and photographs as texture.** A recorded surface (matte, satin, waxy, velvet, papery); then a petal's texture cut from the owner's picked close-up. The second half **waits on the owner**: which licences may ship in the app, and where the credit goes | L | Med | P13 |
| **F369** | **The plants by hand.** The owner starred 19 on the reference page and asked for the most planted of the rest, kin together. **All 233 of the Edmonton list are made, since V5.01** (which, and in which release, is the [ledger's](ID_LEDGER.md) row): every tree, shrub and woody vine, 43 of them, by [the woody design](plans/woody-by-hand/design.md), every plant the owner has reviewed, and every plant the app counts likely to be planted in an Edmonton yard. None is at the owner's 9.8: each release's plan has its readers' marks and what holds each plant back, and [V5.01's](plans/V5.01-the-last-eighteen.md) the last eighteen's. **Left**: another round on the lowest of them; the eight grasses made before V4.88, whose tufts stand straight by a fault of the kit found since (`hang: true` lets a blade bend, [V4.88](plans/V4.88-grasses-sedges-and-rushes.md); each would need looking at again, for the owner has seen them as they are); a far plant does not sway, and a tall thin one seen from 65 degrees up is only its tops (`html/scene3d/15ia-handcards.js`'s to mend, [V4.61](plans/V4.61-the-far-pictures-from-where-the-eye-is.md)); **three things the pond showed** ([V4.96](plans/V4.96-horsetails-and-water-plants.md#left-alone-and-why)): a still picture (`permaSnapshot`, the gallery's and the PDF's) can leave out a floating plant that stands more than five metres off, where a live view never does; the plants a creeping kind sends up are set down without asking what is there (`spreadPlacements`, `html/scene3d/04-quality.js`), so a horsetail planted beside a pond stands on its lily pads ten years on; and the pond one *places* is a flat blue disc with faceted stones, much plainer than the pond one *draws*; the shade inside and between plants (F395) for the herbs not made by hand, whose feet are lighter in a mixed bed; veins that arch, and hair and wax that are more than a surface; the Cut-leaved Anemone's two colour forms, red here and cream there (`card: { each: true }` can hold them); a model's own landing places for the animals; fewer flowers on a young plant; leaves with sunk veins built as the milkweed's are ([V4.83](plans/V4.83-five-more-of-their-own-kinds.md)); and some thirty trees and shrubs off the list that keep a stub for a body until their leaves are measured into the catalogue, which is the owner's word | XL | Med | P13 |
| **F365** | **A card is a picture of the flowers.** Each cluster's geometry drawn into its card's texture: one look at every distance, no swap to see. After F364 | M | Med | P5 |
| **F367** | **Flowers that move.** A flower nods on its stem in the site's wind, a petal flutters | S | Low | P4, P13 |
| **F370** | **A cluster in time.** Buds, open from the foot, seed below: drawn by how far through its flowering the month is | M | Low | P4 |
| **F373** | **Fruit and seed on more plants.** 42 of the region's 233 natives have a recorded fruit colour, which is every one with a fleshy fruit that colours as it ripens (the last six in V5.07 and V5.08); 99 more have a fruit season and none (counted in V5.08). The job left: a seed head drawn for the 99 that go to seed (never a `fruit_color`: that hangs berries), from the colours and references the owner picks on the reference page, each checked against its photograph. **With it, a colour for a seed head's months on the 3D card**: they are the brick red the card gives any fruit nobody recorded, 231 plants, all 70 grasses, sedges and rushes with a fruit season among them. **And a second, small: a plant's page never names a fruit's colour.** `season_words` (`src/plant_page_sections.py`) passes over a hex and all 52 recorded are, so "then red fruit" has never been shown (found in V5.07). It needs words of its own: a flower's groups would call the Chokecherry pink and the black currants brown. **And a third, smaller: a dark fruit's months are hard to see on the 3D card.** On ten plants (the Wild Sarsaparilla, the Wild Gooseberry, the Black Hawthorn, the Saskatoon, the Chokecherry, the Bracted Honeysuckle and four currants) a fruit month stands at 1.04 to 1.32 to 1 against an empty one; a thin light edge round a lit month would mend all ten (`html/scene3d/28c-months.js`, measured in V5.07 and V5.08). **And in the 3D's *In this garden*, the dot beside a plant in fruit is its flower's colour**, not its fruit's (`src/garden_list.py`, seen in V5.08). With F370. *Ask first: it changes what a person sees; the page's second question is the asking* | M | Low | P4, P5, P9 |
| **F389** | **The green parts of a cluster's flowers.** A pea's calyx tube, a mint's calyx, the sepals on a rose's or a saskatoon's cards and in the near clusters (`15h-clusters.js`), a calyx held under fruit (a rose hip's). Most *Geum*, *Linum* and *Potentilla* are drawn as clusters, so their calyx waits here. Left by F363 ([V4.41](plans/V4.41-a-flower-has-a-back.md)) | M | Low | P5 |

## AC · The owner's notes of 19 December on the park and the map (V4.37)

*The owner, 19 December 2026, word for word in [`feedback/`](feedback/2026-12-19-one-park-half-circles-and-the-years.txt). Six of the seven asks shipped in V4.37 ([plan](plans/V4.37-one-park-half-circles-and-the-years.md)): one park (F374), the half circle (F375), a group picked and a selection turned (F376), the fly view's instructions folded (F377), planting over the years in its first part (F378), the planted areas switched off and the park explained (F379). These are what is left.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F380** | **The owner's own planting rules in Plan My Yard.** "I'd like to be able to recreate some of the rules that i have for planting in the creation of the MCHP design that could be applied to other landscapes. (Just note this, later work.)" The rules the park was planted by are written down ([V4.28](plans/V4.28-the-parks-third-version.md), [`THE_EXAMPLE_PARK.md`](THE_EXAMPLE_PARK.md)): no plant taller than 20 cm plus two thirds of its distance from the nearest path, a 45-degree step at a fence, 4 m between trees, low flowers at a path and taller behind, a ribbon of flowers along every path the beds do not line, rings round a centre. The planner has sight lines (`src/sight_lines.py`) and none of the rest as a rule a person can switch on. **The owner's list comes first**: which rules, and which are this park's alone. Then each as a rule of the planner's with its number stated, never a layout (P1) | L | Med | P1, P2, P13 |
| **F378** | **What is left of planting over the years.** (1) **The hours by year**: Over time's *Hours of work* still reads the whole design in its first year; hours come from the ground (`maintenance_calendar.ground_of`), so a year's share is the ground planted by then. (2) **The map's own Year slider** sizes plants by kind (`timeline_growth`), so it shows every plant at every year: it needs a plant's own year. (3) **The shade model** (`SuccessionEngine`) ages every plant from year 1. (4) **The PDF and the planting plan** print no years. (5) The Year slider's stops skip 6, 8 and 9. **Ask first** for (1): it changes numbers a person sees (at the top; V5.13 staged the example yard by hand and it works but for the numbers). Its way: group the placed plants by `stage_year` in `maintenance_calendar`, share the ground by each year's grown spread, age each part from its own year; `water_budget` counts first-summer litres for what went in that year; `yard_overview_items.item_cost` names the first year's money | M | Med | P4, P9 |
| **F375** | **What is left of the half circle.** The plants' own *Circle* pattern (a ring or a disc of one plant) goes all the way round only | S | Low | P1 |
| **F376** | **What is left of turning.** A handle to turn a selection by dragging, with the angle shown; *Whole group* on a drawn area's own right-click (`05-features.js` is at its number) | S | Low | P13 |
| **F381** | **An area summed where the numbers are small.** `yard_kinds.ring_area_m2` runs the shoelace formula at the map's full coordinates (seven million metres east), so on the Python 3.11 the installers ship a small area reads up to about 0.01 m² out (a 2 m² bed: 1.9921875). Sum about the ring's first corner, in `yard_kinds` and wherever else a ring's area is taken at full coordinates. Stored areas are rounded to 0.1 m², so nothing shown was found wrong. **Ask first**: a number people see. `yard_kinds.py` is at its line limit | S | Low | P9 |

## AD · Before the app is shared (the V5.04 review)

*The owner, 26 December 2026: "I want to know what needs work before this can be officially shared
and published." The evidence for each is in [the plan](plans/V5.04-plainer-names-and-a-review.md#the-review). In the order
recommended; the owner's own steps are in the table at the top.*

| ID | Feature | Effort | Risk | P |
|----|---------|--------|------|---|
| **F418** | **What is left of the leftovers** (the words themselves went in V5.09), behind Advanced tools: creatures by Latin name alone in Site Info's *Details*; and Growth Snapshots, which *Over time* replaces (the owner's call). **No picture on the start screen**: the owner, 28 December 2026, "Keep the opening screen as it is … the simplistic aesthetic is nice" ([word for word](feedback/2026-12-28-yard-list-pictures-and-realism.txt)) | S | Low | P5 |
| **F422** | **A community that wants wet ground, only where the ground is wet.** The second *Try another* of a 200 m² yard plants the *Easy Rain Garden*, sixteen plants that want it wet, where nothing says it is. A community is picked by the goal's and the region's words in its name and description, never by whether the ground suits it ([V5.05](plans/V5.05-four-fixes-before-it-is-shared.md)) | S | Low | P9 |
| **F424** | **An installed copy stops asking Natural Resources Canada for what it cannot read.** Outside Edmonton a plan, the 3D and the Slope page send the yard's box to its catalogue of detailed heights, and only then find that the library which reads them (`rasterio`) is not in the installers. Ask first (`hrdem.fetch_hrdem_grid`): less is sent, and nothing a person sees changes ([V5.06](plans/V5.06-the-privacy-words.md#found-on-the-way)) | S | Low | P9 |
| **F428** | **A release's "Source code" is the release's.** GitHub leaves a release's tag on the commit of the branch's first push, so on V5.03 to V5.05 and V5.07 to V5.10, each pushed once to reserve its number, *Source code (zip)* on the download page is the plan and not the program. The installers are built from the last push and are right. The workflow should move the tag it made (`.github/workflows/release-windows.yml`), or a branch be pushed only when finished, as V5.11 was | S | Low | — |
| **F430** | **A plant the catalogue has lost has its name on the *Planted* page.** Its row reads "Plant #0 ×5", and two such kinds are one row, because that list is counted by the plant's number and every lost plant is 0 (`on_this_design_panel.set_plants_counts`). The shopping list, the bed drawings and the Overview name each since V5.11 (`design_plants.told_apart`); here the row's own actions, find and remove, go by the number too | S | Low | — |
| **F414** | **What is left of Placement in pictures** (*Plants* and *Communities* went in V5.10, *Yard* in V5.12): *Your soil: pH 6.5* is on above the plant list before anybody chose it, though it hides none of the 233 there | S | Low | P5 |
| **F419** | **A Mac build for Apple's own chips**, before macOS 28 (autumn 2027) stops opening the Intel one there; and somebody to run it | M | Med | — |
| **F420** | **Outside Edmonton the list and the plan agree.** A plan there draws on everything native to the province (415 kinds in Alberta) and the Plants list shows Edmonton's 233, so 3 to 5 kinds of a plan cannot be found in the list | S | Low | P9 |

## AE · Found by using the app on Edmonton yards (V5.13)

*The owner, 28 December 2026: "A true use test by you before I reach out to humans to use it." The
[report](USE_TEST_2026-12.md) says what each feature is worth; what was plainly broken was mended in V5.13 (from
F436 on). What is left, in the order recommended; the owner's own questions are in the table at the top.
IDs are given when a row is taken up.*

| What | Effort | Risk | P |
|------|--------|------|---|
| **The addresses of the towns round Edmonton** (St. Albert, Sherwood Park, Spruce Grove, Leduc, Beaumont and the rest). F453 put every address of the city in the app; a yard next door is still looked for at OpenStreetMap, which knows fewer than half of the houses by number. What was found: St. Albert's parcels are on the City of Edmonton's portal, from 2019 and with no licence stated, so they were left out. The province's own address layer, if one is open, would do all of them at once. `scripts/build_address_list.py` takes another list as a second source | S | Low | P5 |
| **The yard's outline typed as length by width**, as a building's is: a person holds a lot plan that says 15.2 by 38.1 | S | Low | P5 |
| **What stands on an Edmonton lot**: a driveway (the largest hard surface of a new one, and it sheds water), a concrete path, a front door offered with the house, and among the trees Green Ash, blue spruce, crabapple and mayday. And no garage door on a house with its garage in front, in 3D | M | Low | P5 |
| ***Delete* takes away what was clicked.** A bed clicked shows its corners, a bench and a plant answer too, and *Delete* does nothing to any of them: it takes only what *Select* or a Shift-click picked, as the guide says. A right-click removes each. A person who draws on computers will press *Delete* first. What a plan's plant would take with it (itself, its drift, the plan) wants a ruling | S | Low | P5 |
| **The plan window counts beds that hold plants as empty** (V5.25): for the example yard's six beds, two thirds covered, it says "Fill it now: about 300 plants, about $2,700–$5,400", and the plan adds 186. What is open in them is known (`yard_overview.cover`): say what would be added | S | Low | P3 |
| **Fewer communities for a plan that leaves out what spreads** (V5.25): as the plan window opens, 21 of the 52 ready-made communities pass, where 43 did until 77 more plants were known to spread (on 100 to 200 m² of beds 18, where 34 did); *Try another* has fewer to choose from. Seven of the best known lose a third to half of their plants or the one at their centre (the Prairie Pollinator Garden, the Boulevard Pollinator Strip, the Easy Rain Garden, the Easy Shady Corner, the Parkland Sunny Meadow, the Edmonton Aspen Grove, the Backyard Meadow Patch). A sister of each without runners, or a kin put in the gap | M | Low | P3 |
| **A yard with an outline and no bed counts all of its outline as ground under wood chips** (`yard_overview.bed_area_m2`): one plant on 600 m² reads "Mulch $2,130–$5,316". Older than the price of V5.25, which made it show. The chips round what is planted (`src/mulch_rings.py`), or none till a bed is drawn | S | Low | P9 |
| **A front and a back in one plan**: with the whole lot outlined "Is this a front yard or a back yard?" has no true answer. A bed on the street's side follows the front's rules, any other the back's | M | Med | P3 |
| **A bed's depth chooses its shrubs**: a 4.5 m chokecherry in a bed 1 m deep is the one plant of 155 still over the lot line (F446) | S | Low | P4 |
| **A garage or a porch one storey high** stands as high as the two-storey house behind it, in 3D: a scan keeps one height for a building. The survey has the heights to tell the parts apart (`lidar_features.measure`), and `src/scene_roofs.py` already roofs a house part by part | M | Low | P5 |
| **Mats knit together in 3D** (Wild Strawberry, Field Chickweed): in the fifth summer they stand as separate tufts, and a bed the plan calls 70% covered looks half bare. A plant's model, and not the plan | M | Low | P5 |
| **Words**: the wishes are *Won't take over the yard* and *Kid friendly* in *More goals* and other words on the plan window's own ticks; *Before / after…* says "the first summer", then "Year 3" and "Year 5", over the picture and in print; the map's right-click *Find a substitute…* names plants and leaves the changing to you, where *Swap…* on the plant's page does it | S | Low | P5 |
| **F536: plant a rock garden as dry ground.** *Plan My Yard* fills a rock garden, or since V5.22 a bed *Covered with* gravel, with the kinds it would give any bed of that sun and soil: `yard_kinds` knows the ground as dry and nothing that plans reads it. The rule for wet ground is the pattern (`own_planting`, `rain_garden_planting.py`). Gravel suits plants that like a dry crown ([Wild Ones Front Range](https://frontrange.wildones.org/mulch-for-your-colorado-native-plant-garden/), read through a search engine's summary) | M | Med | P3, P4 |
| **The drawing tool stays in hand**: each further bed, fence or path is a trip back to the button; and how to draw is said in small type at the window's far corner | S | Low | P5 |
| **The half of a deep front bed along the street** (F491). A plan keeps the band by the sidewalk low, and in a bed 5 m deep that is most of what is seen: low plants with soil between them in every month. A drift of one kind behind the edge, and a shrub or two set back from it, as the example yard's front bed was planted by hand | M | Med | P13 |
| **Where the snow will lie, in words**, as the Wind page says the wind since F504 (V5.13): which bed is under a drift till April and which is blown bare. Between close houses *Live wind shadow* and *Snow catch* are nearly one colour each and look alike | S | Low | P5 |
| **A downspout says where its water goes when you ask the downspout**: its tip and its right-click menu say nothing of it; the answer is under Placement › Yard › Downspout. And the side a rain garden spills over cannot be chosen, though the panel advises it | S | Low | P5 |
| **What a staged garden takes with it**: a box drawn round a bed for *Planted over the years* takes the lawn and the deck it touches into that year too, and "What is built" counts the lawns | S | Low | P4 |
| **Small things in the 3D**: the note for a slow computer stays after Lifelike has been chosen in spite of it; W held in Fly goes on past the garden; drawn slowly, a bee's trail is a straight pale line from plant to plant; a climber with nothing to climb (a Twining Honeysuckle put in a bed by a plan) stands 2.5 m up in the air by itself, where a real one sprawls | S | Low | P5 |
| **The server's tests have an hour, and have needed 59 and a half minutes of it** (V5.12; 51 for V5.20's second push, 27 on a quick machine): `timeout-minutes: 60` in `.github/workflows/tests.yml`. Over it the run is cut off and reads as red, with no test at fault. Two jobs side by side, the slow tier in one of them, or 90 minutes; not as the last commit of a push | S | Low | — |
| **F564: the crack between two beds in 3D** (V5.26). Both example parks have strips about 4 cm wide between their beds and paths that lie in no area, and where two heaped beds meet, the pale ground of outside the yard shows through as a hard-edged patch: plain from a hand's height, hardly there from standing. A bed's soil painted 5 cm past its line, over the lawn and under the paths, closes nearly all of them ([measured](plans/V5.26-fruit-trees-away-from-the-fire.md#f564-the-crack-between-two-beds)) | S | Low | P2 |
| **The planting zones stay as they were read** when something is built or moved after; the Yard list opens on a new design where the last one left it | S | Low | P5 |

## Set aside for now

*Not built, and not on the list either. The owner, V3.77: "The focus is on Edmonton and questions
of other areas will be dropped for the time being." Each comes back as it stands when the app goes
past Edmonton; until then nothing here is planned.*

| ID | What | Why it waits |
|----|------|---|
| **F170 widen the under-claimed provinces** | 37 rows VASCAN records in Saskatchewan that the catalogue calls Alberta-only; a `widen` bucket, reported before applied | Another province |
| **F160** | **Communities a province's natives cannot fill.** A seeded community is offered only when every member is native to the yard's province; since V3.59 the seeded communities are Edmonton's, so for Saskatchewan the answer is communities written for it | Another province |
| **F165 Bur Oak's Saskatchewan animals** | 2 caterpillar-host edges against Chokecherry's 17; a sourcing pass on a machine with egress | Another province |
| **Manitoba** | `tools/ecoregions/common.py` names Alberta and Saskatchewan only. A rebuild with Manitoba as a subject province, a wider GBIF window and a full re-derivation; `interlake_plain` is the only region with no species rows | Another province |
| **F244** | **The Calgary edition** (ED-15): a second region pack, about a developer-week plus a local reviewer of about 230 species | Another region pack |
| **F245** | **The Regina edition** (ED-16): waits for the University of Regina herbarium on GBIF | Another region pack |
| **F230** | **An update with no Windows prompt.** One Yes per update remains because the program lives in Program Files. A per-user install removes it and the *Unknown publisher* prompt, but needs a move out of the old folder that pinned icons still point at. The owner's decision | The owner, V3.77: not now; revisit when there are more users |

---

## Where to start: the recommended order (V3.77, after the owner's answers)

**Since V5.04 the first thing on this list is group AD**, what the app needs before it is shared.

The pick is the owner's. This is the recommendation, made in V3.77 and redrawn once the owner had
answered the decisions page. It reads one fact first: installed copies are on **V3.68**, the last
promoted release (25 November 2026, six downloads), so nothing since has reached anyone, and the
user base is small enough that watching a few people use the app is worth more than any feature.

**1. V3.78, the map tells the truth.** ✅ Built ([plan](plans/V3.78-the-map-tells-the-truth.md)). Each was small, its cause found, and most were hit by the
owner or a tester:

| Win | Row |
|---|---|
| The shade on screen redraws after placing a plant, object or line | F293's first part |
| Contour labels on screen and inside the boundary, on every 5th line from round heights; the *Slope grid* box gone | F289 |
| Fences, walls, hedges and swales caught by the selection box, Select All and Delete | F279's lines |
| Choosing another Yard kind while placing switches to it (the fire pit) | F294 |
| An emoji for every Yard kind | F292's first half |
| Brighter outlines on fields and buttons | F203 |
| The PDF's status words in colour and a total cost on *What to buy* | F287's part |
| The bee game takes the keyboard at once and says what the orbs are | F282's two small fixes |

**2. V3.79, the owner's answers that change numbers and records.** ✅ Built ([plan](plans/V3.79-the-numbers-move-once.md)). One increment, so the headline
score moves once and its plan measures the before and after together: grasses out of bloom
continuity (F184), feature points by what each does with the bee items raised (F256), food counts
by the yard (F190), the juniper rule (F169), the German yellowjacket removed (F159, a reseed), soil
pH ranks and never hides (F201), the newer names as synonyms on the plant page, Share › Present
retired (F258), and the bee photo licence widened so the owner can fetch bee photographs.

**3. V3.80, the example lighter and more varied** (F269's rest), because the sessions open on it. ✅ Built ([plan](plans/V3.80-more-kinds-fewer-plants.md)): on the owner's answers it became Plan My Yard's own change, so every new plan holds kinds by layer and bed size (the example: 399 plants of 16 kinds to 95 of 21), a pollinator plan holds grasses as a minority, the main pass aims at the cover it was asked for, and the hours come from the bed's ground (the example's first year 679–1,409 hours to 60–125).

**4. Promote a release**, after trying its installer on a real Windows machine: V3.76's first
build stopped at launch, and the tests in a session cannot open the real window.

**5. Watch three to five people use it** (F243): both outside testers found what nobody inside
could, mostly tools that exist and could not be found.

**6. V3.81, a site you can trust** (F276, F278 with *Already here*, F293 with the planting at the
3D's year). ✅ Built ([plan](plans/V3.81-a-site-you-can-trust.md)): rasterio was not needed (the
canopy-height tiles are read in plain Python, equal to rasterio's read); a tree is said and drawn
by its kind; *Already here* opens the Yard list and Site › Features is gone; the map's shade counts
objects and the design's trees and shrubs at the 3D's year. A first plan reads the same shade it
did; Plan My Yard now counts its own objects' shade.

**7. V3.82, placing yard things** (F290 with every pattern in the simple app, F291, F292's lawn
half). ✅ Built ([plan](plans/V3.82-placing-yard-things.md)): a row, grid, circle or fill of any yard
object or area placed whole, one undo step; Row, Grid and Circle in the simple app for plants too;
a path drawn along its middle; the Lawn conversion group retired into a bed's *There now*.

**8. V3.83, water in the design** (F281): downspouts exist since V3.76; a rain garden planted,
water routed by the slope. ✅ Built ([plan](plans/V3.83-water-in-the-design.md)): a rain garden
planted with what takes a soaking and dry weeks; each downspout's water followed on the City's
LiDAR heights, drawn on the map and said in the Yard tab; a rain garden offered where it runs and
added with one click.

**9. 3D on the laptop it is for** (F267, before F266): on a machine whose graphics driver Chromium
blocks, the 3D shows only an error. ✅ Built ([plan](plans/V3.84-the-laptop-it-is-for.md)): the error
screen offers the card anyway or, on Windows, WARP, chosen at launch and undone if a launch never
settles; detail turned down from the measured frame rate; 60 frames only with an animal in view.

**10. V3.85, the small asks** (F285, F287, F279, F214). ✅ Built ([plan](plans/V3.85-the-small-asks.md)):
a drag moves everything selected while what marks what is really there stays, and a line's corners
move; the relationship web answers under the plants; the PDF's planting map in colour with a key;
the Advanced tools switch under the side panel and *Fruit or nuts to pick*.

**11. V3.86, the water work finished** (F281's rest, F295). ✅ Built
([plan](plans/V3.86-the-water-work-finished.md)): a rain barrel offered at a downspout's foot; the
Water page counting the roof's water by where it goes; a hand-placed plant that would drown in a
rain garden's floor said on the bar; Plan My Yard's wet and dry ground from the City's LiDAR
heights, wet where water gathers. Found on the way: F296.

**12. V3.87, water that goes round things** (F297, F298). ✅ Built
([plan](plans/V3.87-water-that-goes-round.md)): the owner's review of the water work. A downspout's water goes round buildings,
walls, raised beds and solid objects on a 0.5 m grid; an extension's length per downspout; a swale
that falls carries the water; a full rain garden's overflow followed; water sent back against a
wall, or running beside one, said; where it leaves said when the street's side is known; the same routing for Plan My
Yard's wet ground and the map's water overlay. Found on the way: F299 and F300.

**13. V3.88, plans with intention** (F301). ✅ Built
([plan](plans/V3.88-plans-with-intention.md)): the owner found the plans lacking intention. Plan My
Yard lays every plan by a planting grammar from garden-design sources and preference studies: each
bed seen from a side, heights rising from it, tall plants a fifth, drifts sized by height and run
along the bed, the fill growing them and adding its last plants in clumps. Found on the way: F302.

**14. V3.89, seen from the path** (F303, F304). ✅ Built
([plan](plans/V3.89-seen-from-the-path.md)): the owner liked V3.88's height drawing and asked for
it in the PDF, and for the paths they draw to count as places the planting is seen from. A sight
line from every drawn path, patio, deck and lawn, kept by every step that places a plant, and a
height page in the design PDF after the planting map. Found on the way: F305 (a path's edge
planted on purpose). Fixed on the way: tall plants at a back yard's back door, where an outline
drawn to the house read as a backdrop, and a brush pile seated over the lot line.

**15. Next**: ~~F296~~ (shipped in V4.38: the zones see the lot, and measured no gain in the plans, which is
**F382**, the owner's call), then F302 and F305 (communities by depth and a path's edge planted, which
finish the grammar), then F299 (how
much water a garden holds), then F266 (3D-7, big trees and full beds), which F267 held back, now
that the readout and the ladder can say what it costs on the laptop it is for. If a tester is due
first: F278 and F284 (time on the map).

**16. The 3D window, alongside** (V3.98's review, group X): F309, F310, F312, F313 and F315
shipped in V3.99 (the camera eased, the walker kept in, halos, the ground's fade, sliders marked);
next **F308** (one strip of controls) before F266 adds anything to the window, then F311 and F314 (shipped V4.09). F308's strip and overlays shipped in V4.03 with the doors (item 17).

**17. The 3D preview, from a demo to a place** (the owner's notes, group Y; [plan](plans/V3.100-from-a-demo-to-a-place.md)): **Y1**, what feels broken, shipped in V4.01 (F317 the bee's start and walls, F318 the net, F319 the tour, F320 the card; [plan](plans/V4.01-what-feels-broken.md)); **Y2** the three doors (F327, which builds F308, with F282's short picker), planned in V4.02 ([plan](plans/V4.02-three-doors.md)) and shipped in V4.03 ([plan](plans/V4.03-the-three-doors-built.md)); the 3D beside the map shipped in V4.04 ([plan](plans/V4.04-beside-the-map.md)); **Y3** the list and the month (F321, F322, F314) planned in V4.05 ([plan](plans/V4.05-the-list-and-the-month.md)), its first half, one rule for who is out in a month (F332) and *In this garden* (F321), shipped in V4.06 ([plan](plans/V4.06-in-this-garden.md)), V4.07 checked the birds' seasons against the owner's GBIF records and filed the fritillaries under *Speyeria* (F333; [plan](plans/V4.07-the-birds-checked.md)), F322, a month you can open, shipped in V4.08 ([plan](plans/V4.08-a-month-you-can-open.md)), and F314 (labels that do not pile up) and F335 (*Plant one* from a month) shipped in V4.09 ([plan](plans/V4.09-labels-and-plant-one.md)); **Y4**, creatures with somewhere to go (F323), shipped in V4.10 ([plan](plans/V4.10-creatures-with-somewhere-to-go.md)); **Y5**'s sliders, the year by what changes (F324) and the season by what flowers (F325), shipped in V4.11 ([plan](plans/V4.11-time-where-things-happen.md)) with YD5 to YD7 answered; F311, the plants growing between the years, in V4.12 ([plan](plans/V4.12-the-plants-grow.md)); **Y6**'s net and field journal (F329) in V4.13 ([plan](plans/V4.13-a-net-and-a-journal.md)) and its gardener (F328, YD9 answered: one first) in V4.14 ([plan](plans/V4.14-a-gardener-in-the-garden.md)); **Y7**'s example with its house working (F330: windows by rule, eavestroughs, the example's doors, downspouts, spigot and barrel, a rain moment, the example re-planted) in V4.15 ([plan](plans/V4.15-the-house-working.md)), YD4 answered yes; the 🌧 button became a beat of the Flyover in V4.16 ([plan](plans/V4.16-fewer-buttons.md)), and the houses dressed by rule with nothing to choose (F331: yours painted, the neighbours quieter, the roofs the City's LiDAR saw) in V4.17 ([plan](plans/V4.17-houses-by-rule.md)); the Flyover as the presentation mode (F308) and the creatures' faces and cards (F282) in V4.18 ([plan](plans/V4.18-the-flyover-presents.md)); the growth sources from the USDA (F326) in V4.20 ([plan](plans/V4.20-the-growth-rates-sourced.md)), drawn on the timeline (F29) in V4.21, and the 3D opened at the plant chosen on the map, F308's last, in V4.22 ([plan](plans/V4.22-the-3d-at-the-chosen-plant.md)); left: the rest of F326's sources and the plants against the owner's pictures (F268). Eleven questions for the owner first, YD1 to YD11, Y2's own, YD12 to YD15, and Y3's, YD16 to YD19; YD1, YD2, YD4 (V4.15), YD5 to YD7 (V4.11), YD9 (V4.14), YD11, YD12 to YD15 and YD16 to YD19 are answered, and YD10 (sound) is answered *not yet*.

**Held back, on purpose:** more model polish (F268) until F266; the designer's workflow
(F113, F93), written for professionals before the V3.17 turn to the Edmonton homeowner; everything
in *Set aside for now*.

The plans whose orders this draws on: [V3.77](plans/V3.77-slope-and-the-yard-from-use.md#a-suggested-order),
[V3.69](plans/V3.69-a-new-tester.md#recommended-order),
[V3.43](plans/V3.43-the-3d-preview-reviewed.md). The V3.17 homeowner-path plan is finished as
code; what it left is the owner's (the table at the top) and group J's data jobs.
