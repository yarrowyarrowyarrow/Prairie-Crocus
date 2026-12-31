# What the owner asks and what is drawn now: the 18 woody plants the owner reviewed

Written plant by plant as each was looked at (22 December 2026), so that what was
seen is on disk. Sources for every plant:

- the owner's note, ticks, clicked colours and picked photographs:
  `/tmp/claude-0/s/546886672340/scratchpad/wfw/brief.json`
- the photographs: `/tmp/claude-0/s/546886672340/scratchpad/wfw/refs/sheet_<slug>.jpg`
  and `refs/<slug>/<photo id>.jpg` (other people's work: looked at, not committed)
- the present drawing (general layers, `by_rule`), 800 px, software renderer:
  `/tmp/claude-0/s/546886672340/scratchpad/wfw/now/<slug>_m<month>_<close|whole|far>.jpg`
  and `/tmp/claude-0/s/546886672340/scratchpad/wfw/near/<slug>_m<month>_<what>.jpg`
- what the scene builder sends for each (July):
  `/tmp/claude-0/s/546886672340/scratchpad/wfw/work/asks_scene_rows.txt`

Sizes in the photographs are my reading against a hand, a twig or a leaf in the
same picture, never a measurement. Nothing here was seen on a graphics card.

## What draws a woody plant now (read in the code, for the names used below)

- **A shrub's body**: `html/scene3d/03d-woody.js`. `_woodyStems` (l.466) sends up
  `drawn.stems` stems (at most `WOODY_STEMS_MAX` 36, l.53) as tubes of radius
  `WOODY_PIPE 0.019 x sqrt(R x H / stems)` (l.69, l.468); each carries 2 to 9 child
  axes (`_wdChild` l.443, `_wdAxis` l.424); a branch thinner than
  `max(0.004, 0.0022 H)` is a flat strip no narrower than `0.0026 H` (l.641, `_wdStrip`
  l.415). Leaves are **cards a shoot at a time** (`_wdSpray` l.280, `_woodyLeaves`
  l.547): one mask a leaf shape and arrangement, 6 to 64 leaves a card, drawn up to
  `WOODY_GAIN_MAX` 3 times life size (l.47) inside `WOODY_BUDGET` 5,000 to 10,000
  triangles a shrub at Lifelike (l.43). The outline is `_wdCrownEnvelope` (l.96) by
  `drawn.crown`.
- **Flowers**: `html/scene3d/15c-woodybloom.js buildWoodyBlooms` (l.260): one card
  (two crossed for a raceme, spike, panicle, whorl) a cluster, painted by `_wbMask`
  (l.122) from the catalogue's `flower_arch`, petal count and flowers a cluster; a
  catkin is "one soft column" of 260 dots (l.151-157). `WOODY_BLOOM_PER_M2` 14 of the
  crown's surface, at most 500 (l.36-37), on the shoot ends
  (`15b-anchors.js bloomAnchors` l.124), larger than life by `woodyBloomGain`
  (15b-anchors.js l.163: 1 to 2.5 by height; 1.8 for a vine), held to 1.5 on a
  shrub (`WOODY_BLOOM_GAIN_MAX`, 15c-woodybloom.js l.38 and l.277; a tree's and a
  vine's take the whole of it). Within reach (`NEAR_BLOOMS.reach`, 2.6 m at
  Balanced and 4.2 m at Lifelike, `15h-clusters.js` l.50) the nearest clusters
  become flowers built in three dimensions (that chunk's header and constants
  were read, l.1-75; the rest of it was not read here).
- **Fruit**: `html/scene3d/15d-woodyfruit.js buildWoodyFruit` (l.149): one card a
  bunch, a 64 px painting by form (`_wfTexture` l.79: 5 balls for a berry or pome, 3
  for a hip; the others from `11-fruit.js makeFruitTexture`), **one colour**
  (`fruit_color`, l.166) for the whole season, roughness 0.38 (l.124), 14 a square
  metre, at most 400, sizes in `WOODY_FRUIT_SIZE` (l.50).
- **Bark**: a colour (`bark_color`) times one of five tiling patterns by
  `bark_texture` (`html/scene3d/01b-surface.js` l.42-184: smooth, furrowed, papery,
  shaggy, scaly). Added on the second reading (22 December, code read): the
  pattern is one 512 px grey sheet a class (`DETAIL_PX` l.73), looked up as
  `dUV = vec2(atan(vDetailPos.x, vDetailPos.z) * 0.6, vDetailPos.y * 3.0)`
  (l.408-409, with `MAT_PRESETS.bark.detailScale` 1.0, `04-quality.js` l.401-402)
  where the position is in the plant's own unit frame (height 1:
  `03e-crowns.js` l.371, `03d-woody.js` l.659). So the sheet repeats three times
  up the PLANT whatever its height (one sheet is 6.7 m of a 20 m birch's trunk,
  8.3 m of a 25 m poplar's), the angle is taken about the plant's middle and
  not each limb's or stem's own axis, and the same sheet clothes trunk, limbs
  and twigs. And `vDetailPos = position + fract(dOff * 0.37) * 3.1` (l.401)
  adds the plant's place in the yard BEFORE the angle is taken: the agent
  mapping the surfaces measured 1,925 texels round a birch's trunk at the
  origin and 1.4 round the same tree standing at (5, -7)
  (`/tmp/claude-0/s/546886672340/scratchpad/wfw/notes_bark_kit.md` section 1;
  I read the lines, I did not run its script). **Every trunk picture named
  below is of a plant at the origin** (`work/asks_scene_rows.txt`: `'x': 0.0,
  'y': 0.0`), the one place the pattern shows at all.
- **A tree's crown**: `html/scene3d/03e-crowns.js`; **a vine**: `html/scene3d/22-vines.js`
  and `22b-vineleaves.js` (both described where their plants are, below).

---

## 1. Pussy Willow, *Salix discolor* (shrub, starred; 6.0 m x 3.0 m; in 72% of test plans; flowers March-April, no fruit months recorded)

**The note, word for word:** "This one is unqiue in that it has buds that progressively open then turn into green fruit/seed heads. The white buds are the most distinct part of the pussy willow which i selected the colours for as a flower."
Ticked: nothing. Colours clicked: tip `#c9cacd`, centre `#bebcc0`, base `#867f83` (the silver bud, all off photo 49108731), fruit `#505b08`, leaf `#9daf31`, bark `#816d5b`. The catalogue's flower colour is cream `#ece6c8`, its leaf `#4f7a42`.

**What the photographs show**
- *Bud (49108731, 245558131)*: a furry silver-white oval about 1 to 1.5 cm long sitting directly on the twig (no stalk), each out of a near-black bud scale that stays as a cap at its foot; alternate, 1.5 to 3 cm apart, 8 to 15 along the outer 20 to 40 cm of every twig, pressed close to the twig and pointing along it. The twigs are slender, yellow-brown to red-brown, shining, forking at 30 to 50 degrees.
- *Opened (63688620, male; 372421342 and 197480442, female)*: the same bud grown to 2 to 5 cm: the male a fluffy cream-grey egg with yellow anthers standing out all round, the female a slimmer grey-green cylinder of flask-shaped pistils; opened ones and still-silver ones on the same twig at once, the lowest opening first. They stand at every angle, not all upright.
- *Green seed head (499068171)*: a 3 to 5 cm column of 30 to 50 beaked green capsules, each 6 to 8 mm, standing out at 60 to 90 degrees from a woolly axis; twig red-brown.
- *Leaf (567193919, 521136629, 676905381, 672623985)*: simple, long-elliptic to lance-shaped, 6 to 10 cm by 2 to 3 cm, pointed at both ends, edge wavy to faintly toothed, dull mid green above with a yellow midrib, whitish-grey beneath (521136629 shows the pale backs turned); new leaves at the shoot tips yellow-green to red-bronze; alternate, 8 to 14 on a shoot, held out and up.
- *Bark (45959867)*: grey-brown, smooth on stems to wrist thickness, roughening at the foot.
- *Form and size (45959867, 387166551)*: several trunks 5 to 10 cm thick from one foot, leaning apart, each forking again and again from below a metre; a broad rounded crown as wide as tall, leafy to within a metre of the ground, twigs to the very outside. In 387166551 the whole crown is yellow-green with catkins before the leaves.

**What the present drawing gets wrong, most important first**
1. *The catkins are not on the plant* (`now/salix_discolor_m3_close.jpg`, `near/salix_discolor_m3_bud_surf.jpg`, `near/salix_discolor_m3_bud_macro.jpg`): cream teardrop cards hang in the air between the stems, every one upright, touching no twig. They are `15c-woodybloom.js` cards on the bare stems' anchors pushed out by `it.ox * it.out` (l.341); with the leaves down there is nothing where they stand.
2. *No bud, and no progression*: March and April are the same picture (`now/salix_discolor_m3_far.jpg` against `now/salix_discolor_m4_far.jpg`). There is no silver bud with its dark scale, no opening, and after April nothing: May (`now/salix_discolor_m5_close.jpg`, `_m5_far.jpg`) is leaves only, no green seed head (the catalogue has no fruit months for it, so `15d-woodyfruit.js fruitInSeason` l.58 returns null).
3. *The colour is the catalogue's cream, not the owner's silver*, and the shape a smooth pointed teardrop with a serrated edge close to (`now/salix_discolor_m4_close.jpg`): nothing furry.
4. *The form*: eight straight poles in a narrow fan (`now/salix_discolor_m1_whole.jpg`, `near/salix_discolor_m1_foot.jpg`), each a three-sided prism (`03c-leafy.js _lbTube` l.259 gives a tube three sides) cut off flat at the ground, about 4 cm across (corrected on the second reading: `WOODY_PIPE` 0.019 x sqrt(1.5 x 6 / 8) is a RADIUS of 2.0 cm, `03d-woody.js` l.66-69 and l.468; the photographs show trunks of 5 to 10 cm), standing within 17 cm of the middle (`rb`, l.469-470), and its branches dark flat slivers (the strips of `_wdStrip`, at least 1.6 cm wide on a 6 m shrub). In leaf it is a column about 2.6 m wide on 6 m (`now/salix_discolor_m7_whole.jpg`). The photographs show a broad many-forked crown as wide as tall.
5. *The leaf*: the spray card reads as a pinnate leaf of small blunt ovals on a green stalk (`near/salix_discolor_m7_leaf_macro.jpg`), not a wand of long pointed leaves; no pale underside, no bronze tips.
6. *Bark*: one flat tan, no lenticels or roughening (`near/salix_discolor_m1_foot.jpg`).

**Read from the viewer** (`asks_tools/asks_numbers.txt`): the body is 10,000 triangles (2,496 of them stems), 8 stems, 3,752 leaf cards of six leaves each drawn 1.51 times life size; in March 383 catkin cards (two crossed, 4 triangles each) 7 to 9.5 cm long, mean 8.3 cm: five to eight times the silver bud's length.

**To make by hand:** the catkin through its year on the twig (dark scale, silver bud, opened male or female, green seed head, gone), which is the whole of the note; the twig that carries it (colour, forking, 8 to 15 buds a twig); the leaf (long, pointed, pale-backed) as a shoot; the plant's form (trunks that fork). Bark least.

## 2. Wild Raspberry, *Rubus idaeus* (shrub; 1.2 m x 0.9 m; in 70% of test plans; flowers June-July, fruit July-August)

**The note, word for word:** "These appear smaller in the pictures than in the graphic."
Ticked as most wrong: habit, leaves, bark, cluster. Colours clicked: flower tip `#c5dfd2`, centre `#c7ddd6`, base `#edf9f1` (a green-white, not the catalogue's `#f2f2ea`), fruit `#af1828` (catalogue `#a82a47`), leaf `#768c62`, bark `#bf608a` (a pink-magenta cane; catalogue `#9a8a72`).

**What the photographs show**
- *Flower and its cluster (44299574, 44296934)*: nodding on a thin stalk, about 1 cm; five narrow white petals shorter than the five long-pointed green-white sepals, which spread as a star and then fold back; a ring of many stamens round a green middle. Loose bunches of 2 to 6 at the end of a leafy side shoot and in its upper leaf axils. It reads green-white, small, half hidden under the leaves.
- *Fruit (358785151, 416102306, 415639096)*: one thimble of 30 to 60 small drupelets, 1 to 1.5 cm, dull and finely downy, hanging on a 1 to 2 cm stalk under the dried star of sepals; green-white, then yellow-orange, pink, red, with every stage in one bunch at once (415639096); loose bunches of 3 to 8.
- *Leaf (306919869, 415934796, 416102306)*: compound, 3 to 5 leaflets; each egg-shaped with a long point, sharply double-toothed, the veins sunken so the blade is quilted; white-felted beneath. The end leaflet is the largest (5 to 8 cm) on a stalk of its own, the side ones stalkless. Alternate up the whole cane.
- *Cane ("bark": 81983727, 262059181)*: round, green in its first year and pink-red to purple on the sunny side, thick with red bristles and slender prickles 2 to 4 mm long, a pale bloom on it.
- *Form and size (298342059, 415639096, 44296934)*: single upright canes 0.5 to 1.5 m, a hand's width or more apart in a patch (it suckers), little branched, leafy from the ground up, the tops arching over with the fruit. Not a sheaf from one foot.

**What the present drawing gets wrong, most important first**
1. *The leaf is a clover* (`now/rubus_idaeus_m7_close.jpg`, `near/rubus_idaeus_m7_flower_macro.jpg`): three blunt smooth-edged ovals from one point (`03d-woody.js _wdLeafShape` 'trifoliate', l.190: three ellipses 0.62 by 0.4 of the leaf), no teeth, no point, no quilting, no pale back, never five leaflets. It is the plant's whole look close to and across the yard.
2. *The fruit is too big, too dark and the wrong thing* (`near/rubus_idaeus_m8_fruit_macro.jpg`): a ball of 16 large shining drupelets (`11-fruit.js makeFruitTexture` 'aggregate', l.142) drawn 3.5 cm across (`WOODY_FRUIT_SIZE.aggregate` 0.025 x 1.4), about three times a raspberry, in a near-black maroon; it reads as a blackberry or a bunch of grapes. No stalk, no sepals, no orange and pink ones beside the red. 39 of them.
3. *The habit* (`now/rubus_idaeus_m1_whole.jpg`, `near/rubus_idaeus_m1_foot.jpg`): 18 hair-thin straw-coloured wands in one tight sheaf from a foot about 20 cm wide, fountaining out at the top; in leaf a narrow cone (`now/rubus_idaeus_m7_whole.jpg`). The photographs show separate canes standing apart.
4. *The cane*: smooth tan, no bristles, none of the owner's pink-red (`near/rubus_idaeus_m1_foot.jpg`).
5. *The flower*: a flat white five-petalled disc facing out, some loose in the air beside the bush (`near/rubus_idaeus_m7_flower_surf.jpg`, left side); no sepals, not nodding, and fruit and flower cards sit on the same anchors in July.
6. *Size, which is the note*: leaves are at life size (gain 1) but only 208 cards on the whole plant, so each leaf is a large share of what is seen; the fruit is 3 times life and the flower cluster 3.1 cm for four 1.2 cm flowers.

**Read from the viewer:** 920 triangles of a 5,333 budget (504 stems), 18 stems, 208 leaf cards at gain 1; 39 flower cards 2.7 to 3.6 cm; 39 fruit cards.

**To make by hand:** the leaf (3 to 5 toothed, pointed, quilted leaflets, pale beneath); the fruit at its own size with its stalk and sepal star, passing green-white, orange, pink, red in one bunch; the flower (nodding, sepals longer than petals); the bristly cane in the owner's colour; and the habit, canes apart. All four ticks are parts the general layers cannot draw.

## 3. Saskatoon, *Amelanchier alnifolia* (shrub, starred; 4.0 m x 3.75 m; in 66% of test plans; flowers May-June, fruit July-August)

**The note:** none written. Ticked as most wrong: habit, size, count, cluster. Colours clicked: flower tip `#b4c3c9`, base `#bcc2b0`, centre `#a39356` (a green-tan middle), fruit `#3b4366` (blue with its bloom; catalogue `#46295e`), leaf `#7ba067`, bark `#3c1312` (the dark red-brown twig; catalogue `#7d7a72`).

**What the photographs show**
- *Blossom and its cluster (129855499, 381573038, 507075410)*: an upright raceme 4 to 6 cm long of 5 to 12 flowers at the end of nearly every short side shoot; each flower 2 to 2.5 cm across with five narrow strap petals, about four times as long as wide, set well apart and a little twisted, so the cluster is spidery, not a ball; a green-tan middle with short stamens. The half-grown leaves below it are folded, bronze-green and silky. In 507075410 the whole outside of the bush carries one, a hand's width apart.
- *Fruit and its cluster (415606419, 307195210, 552933810, 41709199)*: a short hanging raceme of 4 to 10 round berries, each 8 to 12 mm, on its own red stalk 1 to 2 cm long, with a five-toothed crown at its far end; green (41709199), then red, then purple, then blue-black under a pale bloom; red and dark ones together in one cluster and all over the bush (552933810). Dried black ones hang on into the snow (595528162).
- *Leaf (41709204, 41709199)*: nearly round to broad-oval, 3 to 5 cm, blunt at the tip, toothed round the upper half only and smooth below; 8 to 12 straight side veins; a thin stalk 1 to 2 cm; matte blue-green; alternate, 4 to 7 on a shoot.
- *Bark (183960155)*: smooth grey trunks; the young twigs dark red-brown.
- *Form and size (183960155, 507075410, 41709210)*: many stems of very unequal thickness (wrist to finger) from the ground, standing nearly upright and forking at narrow angles all the way up; twiggy to the outside; leafy from knee height.

**What the present drawing gets wrong, most important first**
1. *The cluster* (`now/amelanchier_alnifolia_m5_far.jpg`): a white column of 6 to 10 dots drawn 12.8 to 17.3 cm long (mean 15 cm, three times the raceme), thin, standing among the leaves; 500 of them, and still the bush reads green with white flecks, not in blossom. Within reach each becomes two to four small round-petalled white flowers (`near/amelanchier_alnifolia_m5_flower_macro.jpg`, `_m5_flower_surf.jpg`): no strap petals, no raceme, no tan middle. This is "count", "size" and "cluster" at once.
2. *The fruit* (`near/amelanchier_alnifolia_m7_fruit_surf.jpg`, `now/amelanchier_alnifolia_m7_far.jpg`): five black-purple balls on dark stalks, a bunch about 9 cm (`WOODY_FRUIT_SIZE.pome` 0.05 x 1.8), each ball 2 to 3 cm, twice to three times a berry; no crown on the berry, no bloom, no red ones, July and August the same picture (`_m7_far` against `_m8_far`). 400 bunches.
3. *The habit* (`now/amelanchier_alnifolia_m1_whole.jpg`, `_m1_far.jpg`, `near/amelanchier_alnifolia_m1_foot.jpg`): 18 poles of one thickness (about 2.4 cm) fanning from a tight foot, straight, with dark slivers for twigs; in leaf a ball on a bundle of sticks (`_m5_whole.jpg`). No trunks of different ages, no forking, no twigs.
4. *The leaf* (`near/amelanchier_alnifolia_m5_flower_macro.jpg`, `now/amelanchier_alnifolia_m5_close.jpg`): six pointed ovals to a card, drawn 2.96 times life size (a 4 cm leaf at 12 cm), which is the largest gain of the 18; the leaf is round and toothed at the top in the photographs.
5. *Bark*: tan poles; neither the grey trunk nor the red-brown twig.
6. October is drawn bare (`now/amelanchier_alnifolia_m10_whole.jpg`); no picture of the autumn colour was among those taken, so I did not see it.

**Read from the viewer:** 9,998 triangles (3,672 stems), 18 stems, 3,164 leaf cards at gain 2.96; 500 flower cards (two crossed); 400 fruit cards.

**To make by hand:** the blossom raceme (strap petals, 5 to 12 flowers, on its spur with the folded young leaves) and enough of them to whiten the crown; the berry raceme with crowned berries passing green, red, purple, blue-black in one cluster; the round half-toothed leaf at its own size; the stems (unequal, forking, red-brown twigs). All four ticks.

## 4. Chokecherry, *Prunus virginiana* (shrub, starred; 5.0 m x 4.5 m; in 59% of test plans; flowers May-June, fruit August-September, held to November)

**The note, word for word:** "The flowers appear in large dense clusters. The berries are also in clusters but more sparse. Fruit develops from green to red to black. The berries are shiny rather than matte black so this should be reflected."
Ticked: nothing. Colours clicked: flower tip `#a1a89a`, base `#b1b9b1` (white in shade), centre `#b79a1a` (gold), fruit `#131111` (black; the catalogue has a maroon `#3a1426`), leaf `#88b059`, bark `#7a5d3c`.

**What the photographs show**
- *Blossom and its cluster (76751529, 503698506, 503699005, 208731123)*: a dense cylinder 8 to 10 cm long and about 3 cm through, round-ended, of some 40 flowers packed all the way round the axis; each flower 8 to 10 mm, five round white petals, a gold-orange ring in the middle and stamens standing out; round white buds still shut at the tip. At the end of a leafy shoot, held at every angle: upright, level, arching over, drooping. On the bush (382754909) one at the end of most outer shoots.
- *Fruit and its cluster (146282565, 309667527, 429186404, 332919099)*: the same raceme hanging, 6 to 10 cm, with 8 to 20 round berries of 7 to 9 mm, each on a 5 to 8 mm stalk off a red-brown axis, with gaps where flowers set nothing: sparser than the blossom. Yellow-green, then translucent orange-red and red (309667527, several colours on one string), then black with a hard bright highlight (146282565). Shrivelled black strings stay on the bare twigs (332919099).
- *Leaf (146282566, 429186404)*: oval to broadest above the middle, 5 to 10 cm, drawn to a short sharp point, finely saw-toothed all round, dark and a little glossy above, paler beneath, on a reddish stalk; alternate, 5 to 8 to a shoot.
- *Bark and bud (256995118)*: grey-brown twig, sharp cone-shaped brown buds 5 to 8 mm with pale-edged scales. No photograph of the trunk's bark was picked.
- *Form and size (382754909, 555457196, 332919099)*: a tall shrub or small tree of several slender trunks, an irregular crown as wide as tall, the outer twigs fine and dense and drooping at their ends; leafy nearly to the ground where it stands in the open.

**What the present drawing gets wrong, most important first**
1. *The blossom is a string, not a dense cluster* (`now/prunus_virginiana_m5_far.jpg`, `near/prunus_virginiana_m5_flower_surf.jpg`, `_m5_flower_macro.jpg`): a column one or two small flowers wide (`15c-woodybloom.js _wbMask` 'raceme', l.160: at most 30 painted in two staggered rows), 12.8 to 17.3 cm long, every one bolt upright. The photographs show a fat cylinder, shorter and three times as thick, at every angle. 500 cards and the bush still reads green.
2. *No green and no red fruit* (`now/prunus_virginiana_m7_far.jpg`, `near/prunus_virginiana_m7_green_surf.jpg`): July has nothing on it at all; in August every berry is already the one dark maroon (`15d-woodyfruit.js` l.166, one `fruit_color`). "Green to red to black" is not drawn.
3. *The berries are matte, maroon and far too big* (`near/prunus_virginiana_m8_fruit_macro.jpg`, `now/prunus_virginiana_m8_far.jpg`): eight balls zigzagged on a card about 18 cm long (`WOODY_FRUIT_SIZE.raceme` 0.1 x 1.8), each ball about 3.8 cm (0.21 of the card), four to five times a berry; a painted grey highlight under roughness 0.38, which in these pictures shows no shine. Dense and regular where the note says "more sparse". 400 strings, all hanging straight down.
4. *The habit* (`now/prunus_virginiana_m1_whole.jpg`, `near/prunus_virginiana_m1_foot.jpg`, `now/prunus_virginiana_m5_whole.jpg`): twelve straight poles from one tight foot, bare for a quarter of the height, then a ball of leaves; in winter poles and slivers, no fine twigs.
5. *The leaf*: blunt ovals, six to a card, 1.73 times life size, no teeth, no point (`now/prunus_virginiana_m5_close.jpg`, `_m8_close.jpg`).
6. October (`now/prunus_virginiana_m10_whole.jpg`) is bare with the fruit held: that much agrees with 332919099.

**Read from the viewer:** 10,000 triangles (3,096 stems), 12 stems, 3,452 leaf cards at gain 1.73; 500 flower cards (two crossed) mean 15.1 cm; 400 fruit cards.

**To make by hand:** the blossom raceme as a solid body (some 40 round-petalled flowers round an axis, buds at the tip, any angle); the fruit raceme, sparse, passing green, red, black, with a real highlight (a surface that shines, which only a graphics card can judge); the toothed pointed leaf; the stems and fine twigs. The note is wholly bud-to-fruit: blossom cluster and fruit cluster first.

## 5. Twining Honeysuckle, *Lonicera dioica* (woody vine; brief 3.0 m x 3.0 m, the scene sends 2.5 m climb and 1.5 m spread; in 54% of test plans; flowers June-July, fruit August-September)

**The note, word for word:** "This whole plant but especially the flowers need work. Aaron Carlson's photo is a good representation"
(Aaron Carlson's photograph is `refs/lonicera_dioica/711842.jpg`, CC BY.) Ticked as most wrong: all eleven (colour, petals, size, centre, count, cluster, place, fruit, leaves, bark, habit). Colours clicked: flower tip `#c55d3a`, base `#ed8888`, centre `#df6f7b` (off the red cluster 15219603), fruit `#b84e5d`, leaf `#6e9424`, bark `#c0ca6e` (the young yellow-green stem). The catalogue's flower colour is orange `#e07020` with "orange,yellow,red" listed.

**What the photographs show**
- *The flower (711842, 512310046, 15219603)*: a slim tube 1.5 to 2.5 cm with a small swelling at its foot, opening into two lips rolled back: a broad upper one of four lobes and a single strap below; five long stamens with yellow anthers and a style ending in a green knob stand a centimetre clear of the mouth. Buds are ribbed clubs. Yellow on opening, then orange, then red to maroon (15219603), so one cluster holds two or three colours.
- *The cluster and where it sits (711842, 396804633, 398851917, 134917906)*: 6 to 15 flowers, stalkless, in a tight whorled knot 4 to 5 cm across, **standing in a dish made of the topmost pair of leaves joined into one round-diamond blade 5 to 8 cm across**, the stem passing through its middle. One at the end of each flowering shoot. This dish is what the plant is known by.
- *Fruit (307197154, 233235155)*: 3 to 8 stalkless berries of 8 to 10 mm in the middle of the same dish, each with a small dark nipple; green, then orange-red, then clear red.
- *Leaf (222220774, 419191264, 415940076)*: simple, opposite pairs, oval, 5 to 8 cm, smooth-edged, blunt or short-pointed, nearly stalkless, green above and whitened beneath; the one or two pairs under the flowers joined.
- *Bark and winter (341676603, 256178609)*: slender grey-tan woody stems; the dish dries to tan paper and stays on the bare stem with the fruit's remains at its middle.
- *Form and size (415940076, 419191264, 181601975)*: a few slim stems that twine through a shrub or trail over the ground, 1 to 3 m, with a flower knot at every shoot end; where it has light (181601975) a dozen clusters in a square metre.

**What the present drawing gets wrong, most important first**
1. *The flower* (`near/lonicera_dioica_m7_flower_ground_macro.jpg`, `_m7_flower_ground.jpg`): an orange five-sided funnel with square-cut lobes, three to five standing in a bunch; one flat orange; no two lips, no stamens or style, no bud, no change of colour. Far off they are orange dashes (`now/lonicera_dioica_m7_far.jpg`): 164 cards of mean 6.9 cm.
2. *Where the cluster sits*: on a leaf spray's end like any shrub's (`near/lonicera_dioica_m7_flower_surf.jpg`); **no joined leaf dish under it**, nor under the fruit. Nothing in the general layers can draw it.
3. *The fruit* (`near/lonicera_dioica_m8_fruit_macro.jpg`, `_m8_fruit_ground_macro.jpg`): three to five dark red balls hanging on dark stalks (`15d-woodyfruit.js` 'berry' bunch, l.95), not a stalkless knot in a dish; hard to find among the leaves.
4. *The leaves*: nine in pairs along a straight twig, which reads as one pinnate leaf (`near/lonicera_dioica_m7_flower_macro.jpg`); the same green on both faces.
5. *The stems and habit* (`now/lonicera_dioica_m1_whole.jpg`, `near/lonicera_dioica_m8_fruit_ground_macro.jpg`): brown three-sided rods laid in straight runs with sharp kinks, in winter a wire tangle hung on the host's side and a "tent" down to the root; on the ground a star of kinked rods. It covers the whole south-east side of a 3 m host (`now/lonicera_dioica_m7_whole.jpg`) where the photographs show a few slim twining stems.
6. *Bark*: brown, not the owner's yellow-green young stem.

**Read from the viewer** (the reference scene holds a host, a climbing vine and one sprawling): vine stems 7,536 and 1,952 triangles, vine leaves 1,306 and 262; 164 flower cards 5.9 to 7.9 cm for the two; 164 fruit cards.

**To make by hand:** everything the owner ticked, and in this order: the flower (tube, two lips, stamens, style, the yellow-orange-red change), the knot of them in the joined leaf dish, the berries in the same dish, the paired leaf and its pale back, then the twining stem. The dish and what stands in it is one part that serves flower, fruit and winter.

## 6. Woods' Rose, *Rosa woodsii* (shrub; 1.5 m x 2.25 m; in 44% of test plans; flowers June-July, hips August-October, held to March)

**The note, word for word:** "This one is pretty decent. The leaves could sue work."
Ticked as most wrong: leaves, habit, bark, place. Colours clicked: petal tip `#e475da`, base `#e570d2` (a magenta-lilac; the catalogue's `#e58fb0` is a salmon pink), centre `#eeca89`, hip `#e84736` (catalogue `#c14a2e`), leaf `#6c8340`, bark `#8d5b5c`.

**What the photographs show**
- *Flower (316891188, 4560367, 578675782, 210895098)*: 4 to 5 cm, five broad overlapping petals each notched at the tip, magenta-lilac to pale pink, lighter toward the base; a boss of many yellow stamens round a yellow-green middle. The drawing's flower is close to this.
- *Where it sits ("place", 210895098, 40080674)*: singly or in twos and threes at the end of short leafy side shoots all through the outer half of the bush, among the leaves and facing every way; never standing clear above it.
- *Hip (25139074, 237519799)*: round to egg-shaped, 1 to 1.2 cm, glossy orange-red, the five long sepals staying on as a tan beak pointing forward; 1 to 4 together on red stalks at a side shoot's end, held out or up, not hanging.
- *Leaf (4560367, 662101560, 578675782, 346990394)*: 5 to 7 leaflets (9 on strong shoots), each 1.5 to 3 cm, broadest above the middle, wedge-shaped and smooth at the foot, coarsely saw-toothed round the upper two thirds; dull blue-green; a pair of narrow wings (stipules) where the leaf stalk meets the cane; the stalk and midrib reddish. Alternate, in tufts at the nodes of the red shoots.
- *Bark (253336945, 346990394, 474196655)*: the cane is glossy wine-red to red-brown with straight pale prickles 5 to 10 mm, paired under each node and scattered between; old canes at the foot grey and very prickly.
- *Form and size (210895098, 474196270, 40080674)*: a thicket of many thin canes, arching and branching again and again, twiggy, leafy from the ground up; knee to chest high, wider than tall.

**What the present drawing gets wrong, most important first**
1. *The leaf* (`now/rosa_woodsii_m7_close.jpg`, `near/rosa_woodsii_m7_flower_macro.jpg`): a feather of seven narrow smooth-edged blunt leaflets all the same size (`03d-woody.js _wdLeafShape` 'compound_pinnate', l.184: ellipses 0.34 by 0.16 of the leaf at fixed places), six such leaves fanned on a card, so the bush reads as a fern or a vetch. No teeth, no broad-topped leaflet, no stipules, no red stalk.
2. *The habit* (`now/rosa_woodsii_m1_far.jpg`, `_m1_whole.jpg`, `_m7_far.jpg`): fifteen separate straight canes standing apart like posts, each bare below and tufted above; in winter a stand of poles with hips on their tips. The photographs show a branching, arching tangle.
3. *Bark* (`near/rosa_woodsii_m1_foot.jpg`): a smooth orange-brown rod, three-sided; no red, no gloss, no prickles.
4. *Place* (`near/rosa_woodsii_m7_flower_surf.jpg`, `now/rosa_woodsii_m7_far.jpg`): the flowers sit on the outermost shoot ends and stand proud of the crown, some loose in the air at its edge; none are down among the leaves.
5. *The hips* (`near/rosa_woodsii_m9_fruit_macro.jpg`, `now/rosa_woodsii_m1_far.jpg`): three dark-red drops in a bunch drawn about 7.7 cm (`WOODY_FRUIT_SIZE.hip` 0.055 x 1.4), each some 2.5 cm, twice life; their stalks run up to a point in the air above the bunch (the painting's stalks meet at the card's top, `15d-woodyfruit.js` l.98, and the card stands on the shoot), so they hang from nothing. No sepal beak, no gloss, darker than the owner's orange-red.
6. *Flower colour*: the catalogue's salmon pink where the owner clicked magenta-lilac. A model takes the photograph's colour; the catalogue's is not changed.
7. September (`now/rosa_woodsii_m9_far.jpg`) is one flat tan on every leaf.

**Read from the viewer:** 5,352 triangles (1,320 stems), 15 stems, 2,016 leaf cards at gain 1; 143 flower cards 4.3 to 5.7 cm; 143 hip cards (86 held in January).

**To make by hand:** the leaf first (the note): 5 to 7 toothed, broad-topped leaflets with stipules on a red stalk; then the cane (wine-red, prickles) and how the canes branch and arch; the hip with its sepal beak, upright on a stalk; the flower kept much as it is but set on side shoots among the leaves, in the photograph's colour.

## 7. Shrubby Cinquefoil, *Dasiphora fruticosa* (shrub; 1.0 m x 1.5 m; in 35% of test plans; flowers June-September, no fruit months recorded)

**The note, word for word:** "Petals should be more round than pointy. Leaves could be improved to represent the shape and structure."
Ticked as most wrong: leaves, habit. No colours clicked.

**What the photographs show**
- *Flower (89356357, 22186391, 470443938)*: flat and wide open like a buttercup, 2 to 3 cm; five petals each as wide as long, round, just touching or overlapping; butter yellow; a small tuft of some 25 stamens, a shade deeper, in the middle. Borne singly or two or three together at shoot ends.
- *How many and where (102915988)*: a metre-wide bush dotted evenly all over its dome with some 60 to 100 open flowers, a hand's width apart, each just clear of the leaves, from June to September.
- *Seed head (435120696, 24611663, 348172800, 167642720)*: a dry tan hairy button in a star of ten pointed parts (five sepals and five narrower bractlets), 3 to 5 at a shoot end on red stalks; they turn dark brown and stay on the twigs all winter as little open cups.
- *Leaf (18913095, 89356357)*: five (three to seven) narrow leaflets, each 1 to 2 cm by 3 to 5 mm, pointed, edges rolled under, grey-green and silky, paler beneath; the three at the end run together at their bases, so the leaf reads as five fingers, not a feather; a papery sheath at the stalk's foot. Alternate, crowded on short side shoots.
- *Bark (235572426, 348172800)*: young twigs red-brown and hairy; older wood brown, peeling in shreds.
- *Form and size (102915988, 235572426)*: a dense, finely twiggy, rounded bush from many thin branching stems, leafy to the ground, 0.5 to 1 m, wider than tall.

**What the present drawing gets wrong, most important first**
1. *The petals are pointed* (`now/dasiphora_fruticosa_m7_close.jpg`, top right; `near/dasiphora_fruticosa_m7_flower_macro.jpg`): within reach each flower is a faceted yellow cup with five angular points on a thick green stalk, not a flat ring of round petals. This is the note's first sentence.
2. *The leaf is a feather* (`now/dasiphora_fruticosa_m7_close.jpg`): seven blunt smooth ovals in pairs along a stalk (`03d-woody.js _wdLeafShape` 'compound_pinnate', l.184), drawn 2.78 times life size (a 2 cm leaf at 5.6 cm), so the bush reads as a small locust. The five narrow fingers and their grey silk are not there.
3. *The flowers stand off the bush* (`now/dasiphora_fruticosa_m7_whole.jpg`, `near/dasiphora_fruticosa_m7_flower_surf.jpg`): 63 clusters of about ten (mean 12.4 cm across, from `woodyClusterSize` for a cyme of ten 3 cm flowers) on the outermost shoot ends, a ring of yellow out beyond the leaves and loose petals in the air. The photographs show single flowers evenly over the dome.
4. *The habit* (`now/dasiphora_fruticosa_m1_far.jpg`, `near/dasiphora_fruticosa_m10_seed_surf.jpg`): twenty arching wands from one foot, like a tuft of grass, with a few slivers; no fine twigs, no shreddy bark.
5. *No seed heads at all* (`near/dasiphora_fruticosa_m10_seed_macro.jpg`, `now/dasiphora_fruticosa_m1_whole.jpg`): the catalogue has no fruit months, so October and winter are bare wands.

**Read from the viewer:** 4,998 triangles (2,160 stems), 20 stems, 1,420 leaf cards at gain 2.78; 63 flower cards 10.6 to 14.2 cm. Within `NEAR_BLOOMS.reach` (4.2 m at Lifelike, `15h-clusters.js` l.50) a card is swapped for its flowers built in three dimensions, and those are what the close pictures show.

**To make by hand:** the flower (five round flat petals, stamen tuft) one to a shoot end; the leaf (five narrow silky fingers); the twiggy dome that carries both; the brown seed-head cup for autumn and winter. Bark least.

## 8. Highbush Cranberry, *Viburnum opulus* (shrub; 3.5 m x 3.0 m; in 30% of test plans; flowers May-June, fruit August-October, held to March)

**The note, word for word:** "Flowers have the distinct false flowers surrounding the actual much smaller flowers in the center of the cluster. Leaves ought to resemble a maple leaf somewhat.  Karannina Schonwetter photo is the best representation."
(Karannina Schonwetter's photograph is `refs/viburnum_opulus/208033299.jpg`, CC BY: the leaves beside a hand, a flower cluster behind.) Ticked: nothing. No colours clicked.

**What the photographs show**
- *Blossom and its cluster (517977602, 353432172)*: one flat plate 8 to 10 cm across at the end of a shoot above a pair of leaves. Its middle is a lace of a hundred or more tiny cream flowers and round buds, 3 to 4 mm each, in five to seven little groups on green rays. Round its rim stand 8 to 12 **large pure-white sterile flowers, 1.5 to 2 cm, each of five round flat petals**, on longer stalks: the "false flowers". Two sizes and two whites in one cluster.
- *Fruit and its cluster (179640181, 428325926, 58344451, 252165656)*: the plate droops into a hanging bunch of 8 to 25 berries, each 8 to 10 mm, a little longer than wide, clear glossy red and half translucent against the light, on reddish stalks. They stay all winter, shrivelling to dark red raisins (252165656).
- *Leaf (208033299, 677454238, 428325926)*: maple-like: three long-pointed lobes spread from a rounded or squared base, a few coarse teeth on each lobe's sides, three main veins from the stalk; 8 to 10 cm, as wide as long; a reddish stalk 2 to 3 cm; in opposite pairs. In autumn wine-red to pink from the edge inward (428325926).
- *Bark and winter (252165656, 58344451)*: grey, smooth; the twigs stout and **forking in twos at every node** (opposite), which is the winter outline.
- *Form and size (51178525, 428325926)*: a broad upright-arching bush of several stems, leafy to the ground, its bunches of red all over the outside in September.

**What the present drawing gets wrong, most important first**
1. *No false flowers* (`near/viburnum_opulus_m5_flower_macro.jpg`, `_m5_flower_surf.jpg`): the cluster is an umbrella of some forty equal small white five-petalled flowers on rays from one point (`15c-woodybloom.js _wbMask` 'corymb', l.181: one size of flower scattered in a band), so it reads as a carrot-family umbel. Neither the big rim flowers nor the fine cream middle exists. The size is right (9.6 to 13 cm).
2. *The leaf is a blob* (`now/viburnum_opulus_m5_close.jpg`, `_m9_close.jpg`): a round-lobed shape of five soft bumps, smooth-edged (`03d-woody.js _wdLeafShape` 'palmately_lobed', l.198: five cosine lobes), more a geranium than a maple; seven to a card. No points, no teeth, no veins from the base.
3. *The fruit* (`near/viburnum_opulus_m9_fruit_macro.jpg`, `now/viburnum_opulus_m9_far.jpg`): 15 opaque balls in a flat ellipse on a card about 16 cm wide (`WOODY_FRUIT_SIZE.flat_cluster` 0.09 x 1.8), each ball about 2.7 cm, three times a berry; standing up on the shoot, not drooping; matte.
4. *Autumn colour* (`now/viburnum_opulus_m9_whole.jpg`, `_m9_far.jpg`): every leaf one orange-brown; the photograph is wine-red and pink. (The catalogue's `fall_color` is a red, `#b8402e`; what the picture shows is browner.)
5. *The habit* (`now/viburnum_opulus_m1_whole.jpg`, `near/viburnum_opulus_m1_foot.jpg`): ten straight poles from one foot; no paired forking. The held fruit in January (`now/viburnum_opulus_m1_far.jpg`) is right in kind, wrong in that the bunches stand in the air off the poles.

**Read from the viewer:** 6,028 triangles (2,040 stems), 10 stems, 1,995 leaf cards at gain 1 (seven leaves each); 393 flower cards 9.6 to 13 cm; 393 fruit cards (236 held in January).

**To make by hand:** the blossom plate with its two kinds of flower (the whole of the note's first sentence); the three-lobed toothed leaf in pairs (its second); the drooping bunch of glossy translucent berries, kept through winter as raisins; stems that fork in twos. Bark least.

## 9. Red Osier Dogwood, *Cornus sericea* (shrub; 3.0 m x 3.0 m; in 28% of test plans; flowers June-July, fruit August-September)

**The note:** none written. Ticked as most wrong: all eleven (habit, bark, leaves, colour, petals, size, centre, count, cluster, place, fruit). Colours clicked: bark `#fb607f` (a pink crimson; catalogue `#b5402e`, a brick red), flower tip `#dedaba`, base `#d2cebf`, centre `#8d8b73` (cream), fruit `#b8bfc5` (blue-white; catalogue `#e7eae4`), leaf `#c2d471`.

**What the photographs show**
- *Flower and its cluster (301866430, 302586019)*: a flat-topped to low-domed cluster 4 to 6 cm across at a shoot's end above the last pair of leaves, of 30 to 80 flowers and oval cream buds; each open flower a four-pointed star, four narrow pointed cream petals 3 to 4 mm long with four stamens standing between them. Not a ball.
- *Fruit and its cluster (554377561, 561155284, 739074715)*: 10 to 25 round berries of 6 to 8 mm on red stalks, porcelain white with a blue cast, each with a dark dot at its tip; yellow-green before they whiten (739074715). The cluster keeps the flower cluster's flat shape.
- *Leaf (561155284, 148408129, 739074715)*: oval, 6 to 10 cm, drawn to a point, smooth-edged, with five or six pairs of side veins that bend forward and run along the margin; paler beneath; in opposite pairs. In autumn wine-purple to red (739074715).
- *Bark (2256716, 611148120, 617348929)*: smooth crimson to pink-red with scattered white dashes (lenticels) and a pale ring at every node; brightest on young wood in winter; green where shaded in summer (148408129).
- *Form and size (48219792, 548737684, 611148120)*: a broad spreading thicket wider than tall; stems arch out and **fork in pairs** at about 45 degrees; leafy to the ground, the red showing through.

**What the present drawing gets wrong, most important first**
1. *The stems, which are the plant* (`now/cornus_sericea_m1_whole.jpg`, `_m1_far.jpg`, `near/cornus_sericea_m1_foot.jpg`): 25 straight three-sided wands in a fan from one tight foot, an orange brick-red, unbranched but for a few slivers, no lenticels, no node rings, no paired forks. The owner's crimson is pinker. In winter this is all there is to see.
2. *The flower cluster is a spotted ball* (`near/cornus_sericea_m7_flower_macro.jpg`, `_m7_flower_surf.jpg`): within reach, white square flecks scattered over a dark sphere 8 to 10 cm (the 'cyme' laid "over a ball", `15h-clusters.js` l.30-31); far off, small white flecks (`now/cornus_sericea_m7_far.jpg`). No four-pointed stars, no cream buds, not flat. 346 cards of mean 9.1 cm, half again the real cluster.
3. *The fruit* (`near/cornus_sericea_m8_fruit_macro.jpg`, `now/cornus_sericea_m8_far.jpg`): 15 grey balls like pebbles in a flat patch about 16 cm wide (`WOODY_FRUIT_SIZE.flat_cluster` 0.09 x 1.78), each ball about 2.7 cm, four times a berry; the catalogue's white is shaded to grey by the painting's ramp (`11-fruit.js _fruitBall` l.33); no dark dot, no red stalks, no blue cast.
4. *The leaf* (`now/cornus_sericea_m7_close.jpg`): nine in pairs along a straight twig, which reads as one pinnate leaf at any distance; the forward-bending veins are straight ribs.
5. *Habit and place* (`now/cornus_sericea_m7_whole.jpg`): an egg on a bundle of red sticks, taller than wide; flowers and fruit ringed on the outermost shoot ends, some loose beyond the leaves (`now/cornus_sericea_m8_far.jpg`, left edge).
6. October is drawn bare (`now/cornus_sericea_m10_whole.jpg`); I did not see its autumn colour drawn.

**Read from the viewer:** 4,724 triangles of an 8,333 budget (1,500 stems), 25 stems, 1,613 leaf cards at gain 1 (nine leaves each); 346 flower cards 7.7 to 10.4 cm; 346 fruit cards.

**To make by hand:** the red stem with its lenticels, node rings and paired forks (winter is four months of the year here); the flat cluster of four-pointed stars and buds; the white berries with their dot on red stalks; the paired leaf with its curved veins; the spreading form. Every part was ticked.

## 10. Silverberry, *Elaeagnus commutata* (shrub; 3.0 m x 3.0 m; in 28% of test plans; flowers June, fruit August-September, held to March)

**The note, word for word:** "Should look more branched and like a shrub"
Ticked as most wrong: habit. Colours clicked: leaf `#cad9c3` (catalogue `#a8ae9c`), fruit `#f7f8f2` (catalogue `#b5b6a4`), bark `#64636c` (a grey; catalogue `#7a5a42`, a brown). The owner picked no flower photograph; the catalogue's `flower_form` is "none".

**What the photographs show**
- *Flower (397099785, 511773331, 286774448; picked as leaf and plant pictures)*: a small four-pointed funnel about 1 cm, yellow inside and silver-scaled outside, one to three in each leaf axil all the way up the year's shoots, so a flowering twig is lined with yellow (511773331).
- *Fruit (209892866, 7857934, 26884015, 117211969, 345424582)*: a dry mealy silver oval about 1 cm, nearly stalkless, sitting on the twig singly or packed three to eight together along it; the dried flower tube stays as a short tail at its tip. Silver-white on the bare grey twigs all winter (117211969), where it is the most visible thing on the plant.
- *Leaf (286774448, 397099785, 209892866)*: oval to lance-shaped, 3 to 7 cm, wavy-edged, silver on both faces with a dull metal sheen, on a short stalk; alternate, clustered toward the ends of the twigs.
- *Bark (7857934, 26884015, 117211969)*: the young twig rusty brown and scurfy; older wood dark grey.
- *Form and size (176680359)*: a colony of separate shrubs, each on one or a few dark crooked leaning trunks that fork irregularly into a broad open crown much wider than its foot, the silver gathered at the branch ends and the dark branching seen through it.

**What the present drawing gets wrong, most important first**
1. *The habit, which is the note* (`now/elaeagnus_commutata_m1_whole.jpg`, `_m1_far.jpg`, `_m6_whole.jpg`, `near/elaeagnus_commutata_m1_foot.jpg`): twelve straight vertical poles standing apart over the 3 m patch (`03d-woody.js _woodyStems`, the 'thicket' branch l.484: upright, `_WD_BASE.thicket` 0.82), each bare below and plumed above, like a stand of saplings or bamboo. Its side branches are slivers at half the reach of other forms (`reach ... * 0.55`, l.475). Nothing forks, nothing is crooked, and the crown is no wider than the foot.
2. *The fruit* (`near/elaeagnus_commutata_m8_fruit_macro.jpg`, `now/elaeagnus_commutata_m1_far.jpg`): five olive-brown balls in a hanging bunch on dark stalks (`15d-woodyfruit.js` 'berry' bunch), where the photographs show silver ovals pressed to the twig. In winter they are small dark ornaments on pole tops, not silver.
3. *No flower* (`near/elaeagnus_commutata_m6_flower_surf.jpg`, `_m6_flower_macro.jpg`): June is leaves only, because the catalogue records the form as "none". The yellow-lined twig of 511773331 is absent. (Not ticked by the owner.)
4. *The leaf*: six flat ovals to a card at 2.03 times life size (a 5 cm leaf at 10 cm); the silver colour itself reads well in the far picture (`now/elaeagnus_commutata_m6_far.jpg`), but there is no sheen and no wavy edge.
5. *Bark*: smooth orange-brown rods (`near/elaeagnus_commutata_m1_foot.jpg`); the owner clicked grey.

**Read from the viewer:** 8,330 triangles (2,448 stems), 12 stems, 2,942 leaf cards at gain 2.03; no flower cards; 346 fruit cards (208 held in January).

**To make by hand:** the form first and almost alone: crooked forking trunks carrying an open crown. Then the silver fruit on the twig (winter's whole show), the axil flowers, the silver leaf with its sheen. Whether silver reads as silver is a graphics-card question.

## 11. Common Snowberry, *Symphoricarpos albus* (shrub; 1.5 m x 1.5 m; in 28% of test plans; flowers June-July, fruit September-October, held to March)

**The note, word for word:** "The outside of the flower petal is pink whereas the inside is white. Not all clusters of berries look the same"
Ticked as most wrong: cluster, count, petals, centre, size, colour, habit. Colours clicked: flower tip `#dcbabd`, base `#f9e2e5` (pinks), centre `#dee8dc` (white-green), fruit `#cdd2c3`, leaf `#63a65d`, bark `#aa8375` (a pink-tan twig; catalogue `#75695c`).

**What the photographs show**
- *Flower (22872785, 21409592, 40205082, 219017687)*: a small bell 5 to 7 mm long with five rounded lobes; rose-pink outside, deepest on the round buds, white and hairy inside (22872785 looks into two open ones: white). They hang or face sideways.
- *Its cluster (40205082, 219017687, 148965971)*: a short tight spike of 2 to 10 bells and buds at the shoot's end and in the top leaf axils, opening a few at a time, so buds, flowers and the first green berries share a cluster.
- *Fruit and its cluster (41394, 243742110, 429186446, 619629103, 113240756, 436546401)*: waxy matte white berries, 8 to 15 mm, round but pressed out of shape against each other, each with a dark dot at its tip. **No two clusters alike**: one berry, a pair, a tight knot of five, a string of small groups down a twig (243742110), and berries of two or three sizes in one knot (41394). White on the bare twigs into winter, then tan and brown-blotched (113240756).
- *Leaf (702501346, 624415681)*: small, round-oval, 2 to 4 cm, thin, dull blue-green, smooth-edged (a few lobed on strong shoots), on a 3 mm stalk; in opposite pairs; yellow in September (436546401).
- *Bark*: thin pink-tan to brown twigs; no photograph of old bark was picked.
- *Form and size (436546401, 148965971)*: a low dense thicket of very slender arching, much-forked twigs, leafy to the ground, as wide as tall, the white berries dotted all through it and not only on top.

**What the present drawing gets wrong, most important first**
1. *The flower can hardly be found* (`near/symphoricarpos_albus_m7_flower_macro.jpg`, `now/symphoricarpos_albus_m7_close.jpg`, `_m7_far.jpg`): 87 cards of 1.2 to 1.7 cm (`woodyClusterSize` for a raceme of eight 5 mm flowers, gain 1), a few pink flecks on the whole bush; no bell, no white inside, no buds. "Colour", "petals", "centre", "size", "count" and "cluster" are all this.
2. *Every berry cluster is the same, and grey* (`near/symphoricarpos_albus_m9_fruit_macro.jpg`, `_m9_fruit_surf.jpg`): five equal balls on a dark forked stalk, the one painting for every bunch (`15d-woodyfruit.js _wfTexture` l.95), about 4.9 cm, shaded to grey (the catalogue's `#eff0ea` under the ball's grey ramp); 87 on the bush, on the outer shoot ends only. The note's second sentence is exactly what a single card cannot do.
3. *The habit* (`now/symphoricarpos_albus_m1_whole.jpg`, `near/symphoricarpos_albus_m1_foot.jpg`, `now/symphoricarpos_albus_m7_whole.jpg`): twenty straight poles from one foot under an egg of leaves; no slender arching forked twigs. In winter (`now/symphoricarpos_albus_m1_far.jpg`) the held berries are specks on pole tips: the plant's winter look is missing.
4. *The leaf* (`now/symphoricarpos_albus_m7_close.jpg`): nine pointed ovals in pairs on a straight twig, reading as a pinnate leaf; the real one is round and blunt.
5. *Bark*: brown rods; the owner's pink-tan is not used.

**Read from the viewer:** 5,832 triangles (2,440 stems), 20 stems, 1,696 leaf cards at gain 1.3 (nine leaves each); 87 flower cards (two crossed) of mean 1.4 cm; 87 fruit cards (52 held in January).

**To make by hand:** the bell (pink outside, white inside) in its short spike with buds; berry clusters built berry by berry so that count and size differ from one to the next, white not grey; the small round paired leaf; fine arching twigs. Flower and fruit clusters first: they carry six of the seven ticks and both sentences of the note.

## 12. Jack Pine, *Pinus banksiana* (tree; 15 m x 4.5 m; in 10% of test plans; evergreen; cones recorded August-September)

**The note, word for word:** "Needles should be in clumps, The tree form look sparse and deciduous. I'm not sure if the model includes cones"
Ticked as most wrong: habit, leaves. Colours clicked: leaf `#5d6c40` (olive), cone `#330a03` (the open cone's inner face), bark `#af846e` (orange-brown; catalogue `#6f6154`).

**What the photographs show**
- *Needles (320040430, 320220525, 180484401, 157274970)*: in pairs from a small sheath, each 2 to 4 cm, stiff, a little twisted, the two spreading apart in a V; set all round the twig and pointing forward, so the last 10 to 25 cm of every branch end is a dense bottle-brush about 6 to 8 cm through. That brush is the "clump". Olive to yellow-green.
- *Cones (250013190, 261133829, 157275056, 320040430)*: 3 to 5 cm, lopsided and curved, lying along the branch and pointing toward its tip; tan and shut tight for years (250013190), then grey and weathered, still on the branch (the grey ones behind the hand in 320040430); open, the scales show a red-brown inner face (261133829). Several ages on one branch.
- *Bark (625857260, 157274970)*: the upper trunk and limbs orange-brown and flaky; the lower trunk dark and scaly-ridged; the twig rough with old bundle scars.
- *Form and size (625857260)*: a straight trunk bare for half to two thirds of its height, sometimes with dead stubs; above it a tall irregular crown, a quarter to a third as wide as the tree is high, of separate dense dark masses with sky between: dense in the mass, open between masses.

**What the present drawing gets wrong, most important first**
1. *It reads as a broadleaf sapling* (`now/pinus_banksiana_m5_whole.jpg`, `_m1_whole.jpg`, `near/pinus_banksiana_m8_under.jpg`): a thin pole with a narrow sparse crown of flat hand-shaped pieces; in January it looks like a tree in leaf. Each piece is a "tuft" card 54 cm square (`03e-crowns.js _crNeedles` 'tuft', l.120: 34 strokes fanned from one point; `SPRAY_UNIT.tuft` 18 needles long, l.54), its strokes 14 to 25 cm long where a needle is 3 cm, lying flat. There are 2,232 of them at half the cover asked of other crowns (`CROWN_OPEN.tuft` 0.5, l.63).
2. *No clumps* (`near/pinus_banksiana_m8_needle_macro.jpg`, `_m8_needle_surf.jpg`, `now/pinus_banksiana_m5_close.jpg`): close to, a fan of thick straight green bars like a palm leaf; nothing round, nothing along a twig, no pairs.
3. *No cones*: none is drawn in any month (`asks_tools/asks_numbers.txt` has no fruit row for it: the catalogue has fruit months but no `fruit_color`, and `15d-woodyfruit.js woodyFruitApplies` l.69 needs one). The owner's doubt is right.
4. *The limbs* (`now/pinus_banksiana_m5_far.jpg`, `near/pinus_banksiana_m8_under.jpg`): straight level rods off the trunk at even steps like ladder rungs, nearly bare, each ending in a few fans. (Corrected on the second reading: 29 limbs is `limbCount`, `03e-crowns.js` l.206, round(10 + 1.5 x 15 x (1 - 0.4 x 0.4)); an 'irregular' crown is not `P.conifer` (l.202, conical and spire only), so `WHORL_GAP` does not apply: one limb about every 0.31 m up the 9 m of trunk above the bare 40%, leaving it at `LIMB_RISE.spreading` 0.12 radians, l.49.)
5. *Bark* (`near/pinus_banksiana_m5_trunk.jpg`, `_m5_trunk_near.jpg`): a smooth dark-brown cylinder with faint streaks, about 28 cm across; no plates, none of the orange-brown the owner clicked.

**Read from the viewer:** 5,592 triangles of a 19,333 budget (1,130 trunk and limbs), 1 trunk, 29 limbs, 2,232 tuft cards at gain 1; no flower or fruit cards.

**To make by hand:** the branch end as a round brush of paired needles (the clump), and enough of them massed to make dark bodies with sky between; cones of several ages lying along the branches; the limb structure (bare bole, a few long limbs, dead stubs); the two-toned flaky bark. Needles and form are the ticks; cones are the question the owner asked.

## 13. Common Juniper, *Juniperus communis* (shrub; 1.5 m x 2.25 m; in 3% of test plans; evergreen; fruit September-October, held to April)

**The note, word for word:** "The shape is the least accurate aspect as it looks disconnected."
Ticked as most wrong: habit. Colours clicked: leaf `#a1cb42` (the bright new growth; catalogue `#74876a`), fruit `#97b8da` (powder blue; catalogue `#4a5a7a`), bark `#ba8669`.

**What the photographs show**
- *Needles (267513931, 111614425, 9389026, 599899827)*: awl-shaped, 8 to 15 mm, sharp, straight, in whorls of three standing out from the twig at 60 to 90 degrees, each with one white stripe on its inner face; so every twig is a prickly brush 2 to 2.5 cm through, and the twigs are many and close. Bright yellow-green when new (9389026), bronzed under snow (599899827).
- *Fruit (267513931, 326823075, 111614425)*: a round berry-like cone of 6 to 9 mm sitting stalkless in a needle axil, singly, many along a twig (some forty in 326823075); green in its first year (111614425), then blue-black under a pale blue bloom; green and blue together.
- *Bark (9389026)*: tan to red-brown twigs; old stems shreddy.
- *Form and size (112059387, 93082546)*: the owner picked both an upright form (three dense cone-shaped bushes, chest to head high, green to the ground) and a low one spreading over a rock with its tips turned up. In both the foliage is **one continuous dense mass**, no bare limb showing, no hole in the middle.

**What the present drawing gets wrong, most important first**
1. *It is a wheel, not a bush* (`near/juniperus_communis_m5_above.jpg`, `now/juniperus_communis_m5_whole.jpg`, `_m5_far.jpg`): ten bare brown limbs run out from the centre like spokes (`03d-woody.js _woodyStems`, the 'mat' branch l.488, `_WD_BASE.mat` 0.1) to a ring of plumes, with open ground in the middle and a gap in the ring; loose frond cards stand in the air above it (`now/juniperus_communis_m5_close.jpg`, top). This is "disconnected".
2. *The foliage is feathers* (`near/juniperus_communis_m9_fruit_macro.jpg`, `now/juniperus_communis_m5_close.jpg`): each card a twig with two flat rows of needles, a comb or a fern frond (`_wdSpray` needle layout, 64 needles, l.135), drawn 2.96 times life size (a 1.2 cm needle at 3.6 cm, a card about 8 by 16 cm). Nothing stands round the twig, so there is no prickly brush and no mass.
3. *The fruit* (`near/juniperus_communis_m9_fruit_surf.jpg`): five navy balls in a bunch hanging on a stalk (`15d-woodyfruit.js` 'berry' bunch), 143 of them; the photographs show single stalkless berries, powder blue, with green ones beside them.
4. *Colour*: one grey-green; no bright new tips, no white stripe, no winter bronze. January (`now/juniperus_communis_m1_whole.jpg`) is the summer plant on snow, which for an evergreen is right in kind.
5. *Bark*: the bare red-brown spokes are the most visible wood on any of the 18, where the photographs show none.

**Read from the viewer:** 5,832 triangles (2,072 stems), 10 stems, 1,880 needle cards at gain 2.96; no flower cards; 143 fruit cards (86 held in January).

**To make by hand:** the form first: a closed mass (upright cone or low spreading cushion: the owner picked both, so which is a question for the owner) clothed to the middle; then the twig as a brush of whorled needles with their white stripe; then single blue and green berries along the twigs. Bark hardly shows.

## 14. Paper Birch, *Betula papyrifera* (tree, starred; 20 m x 7.5 m; on the list as most likely but in 0% of test plans; catkins April-May, no fruit months recorded)

**The note, word for word:** "The paper birch has a very unique papery appearance which changes as the plant ages and grows."
Ticked as most wrong: bark. Colours clicked: bark `#dfdad1` (catalogue `#e8e4d8`), fruit `#979965` (the green seed catkin), leaf `#7ca4b3`.

**What the photographs show**
- *Bark, by age (the owner picked five)*:
  - *young or freshly peeled (8683551)*: copper to salmon-pink, smooth, ruled with fine pale horizontal lines, under a grey crust of lichen where the outer layer remains;
  - *grown (571664145, 348354478, 253558234, 7963576)*: chalk white to cream; rows of **black horizontal dashes 1 to 4 cm long** all over; larger black eye-shaped patches; a **dark inverted V over every branch or branch stub**; thin sheets lifting and **curling back at their edges** in strips a hand long, cream-pink beneath;
  - *old, at the foot (41011289)*: no longer white: stacked rough dark grey and pink-brown plates, shaggy, lichened.
  On one tree all three are present at once: dark at the foot, white up the bole, red-brown on the limbs and twigs.
- *Catkins and seed (230578240, 149514833, 74028416)*: green seed catkins 3 to 5 cm long and about 1 cm thick hanging singly on a short stalk from a spur among two or three leaves; in winter small stiff catkins in twos and threes at the twig tips.
- *Leaf (230578240, 149514833, 154260425, 7963576)*: egg-shaped to nearly triangular, 5 to 8 cm, drawn to a point, rounded at the base, double-toothed all round, 5 to 9 pairs of straight veins, dull dark green, on a slim 2 cm stalk so it hangs and turns; two or three together on a spur. Yellow to orange in autumn (253558234).
- *Twigs and winter (651403988, 74028416)*: fine, many, dark purple-brown with pale dots, drooping a little at the tips; white only on wood thicker than a wrist.
- *Form and size (165906643, 215141429, 651403988)*: one slender white trunk or a clump of two to four, often leaning, bare for half the height, with a narrow open crown in the upper third.

**What the present drawing gets wrong, most important first**
1. *The bark is a blur* (`near/betula_papyrifera_m7_trunk_near.jpg`, `_m7_trunk.jpg`, `_m1_trunk_winter.jpg`): a grey-beige column with soft pale bands a hand high and vague vertical smears. None of the dashes, eyes, branch chevrons or curling sheets; one pattern from the ground to the last twig (`01b-surface.js _barkPapery` l.131 is 26 bands and 150 lines on one 512 px tile, the same for every tree, age and height). Nothing changes "as the plant ages and grows".
2. *The limbs and twigs are the trunk's colour* (`now/betula_papyrifera_m4_far.jpg`, `_m1_whole.jpg`): pale rods and pale flat slivers to the tips, where the photographs show dark fine twigs on white limbs. The winter tree is a pale wire frame.
3. *No catkins in any month* (`now/betula_papyrifera_m4_close.jpg`, `near/betula_papyrifera_m5_catkin_surf.jpg`; no flower rows in `asks_tools/asks_numbers.txt`): the catalogue's `flower_form` is "none" and it has no `flower_arch`, so `15c-woodybloom.js woodyBloomApplies` (l.70) is false, though the scene carries `catkins_hang: true` for it.
4. *The leaf* (`near/betula_papyrifera_m7_leaf_macro.jpg`, `_m7_leaf_surf.jpg`): small blunt smooth ovals strung along twigs on a branchlet card (`03e-crowns.js`, key `branchlet-cut:ovate|1`, a card 6.45 leaf lengths square drawn 1.29 times life size), reading as compound leaves; no point, no teeth, no hanging on a stalk.
5. *Form*: two straight trunks about 27 cm each forking in a narrow V with straight limbs (`near/betula_papyrifera_m7_under.jpg`, `now/betula_papyrifera_m7_whole.jpg`): the outline is roughly a birch's; nothing leans, nothing droops.
6. October is drawn bare (`now/betula_papyrifera_m10_whole.jpg`); I did not see its yellow drawn.

**Read from the viewer:** 23,998 triangles of 24,000 (2,760 trunks and limbs), 2 trunks, 41 limbs, 10,620 branchlet cards at gain 1.29; no flower or fruit cards. One birch alone is a twentieth of the 520,000 triangles the made herbs share.

**To make by hand:** the bark, and as a thing that varies: by the tree's age (the year slider grows it) and by height on one tree (dark rough foot, white bole with dashes, chevrons and curls, dark limbs and twigs). Then the hanging catkin, the toothed pointed leaf on its stalk, the fine dark twigs. Bark is the tick and the note; whether its curls and dashes read is a graphics-card question.

## 15. Blue Clematis, *Clematis occidentalis* (woody vine; brief 3.0 m x 3.0 m, the scene sends 3.0 m climb and 1.5 m spread; rare, in 0% of test plans; the brief gives flowers June-July, the catalogue's own period is "May-Jun" and the scene blooms it May-June; seed August-September)

**The note, word for word:** "The leaves are more pointy as are the flowers. The flowers should be more open and have a greenish tan centre. The flowers turn into these beautiful pillowy seed heads "
Ticked as most wrong: leaves, fruit, centre, size, petals, colour. Colours clicked: flower base `#9175b3`, tip `#7d6883` (a mauve violet; the catalogue's `#6f8fd6` is a sky blue), centre `#a59b62`, seed head `#c4b99c`, leaf `#81b369`, bark `#615a41`.

**What the photographs show**
- *Flower (139657102, 204995081, 662838741)*: four lance-shaped sepals 4 to 5 cm long and 1 to 1.5 cm at their widest, each drawn out to a long point, a little twisted, mauve-violet with darker veins; they hang from a hooked stalk and **spread wide**, 45 to 90 degrees apart, an open four-pointed lantern. In the middle a brush 1 to 1.5 cm long of cream to green-tan stamens and narrow inner pieces. One flower to a stalk, from a leaf node.
- *Seed head (47313381, 538198221, 64409328)*: a silky ball 5 to 6 cm across of 30 to 60 curling feathered tails, each 4 to 5 cm, from a small brown middle; silver-white when fresh, cream in winter, and it stays on the bare stem under snow (64409328). The "pillowy seed heads".
- *Leaf (229312431, 417626925, 298297864)*: three leaflets, each on its own stalk, 4 to 7 cm, egg-shaped with a heart or rounded base and a **long drawn-out point**, with one or two coarse teeth or a side lobe; thin, bright green; in opposite pairs at the nodes; the leaf stalks bend round whatever they touch.
- *Bark and winter (447737925, 417626925)*: thin stems, purple-red when young, tan and stringy when old, with dry brown leaves hanging on in winter.
- *Form and size (662838741, 204995081)*: sparse: one or a few thin stems up a sapling or over rocks, a pair of leaves and one flower at a node, a metre or three long.

**What the present drawing gets wrong, most important first**
1. *The flower is shut and blunt* (`near/clematis_occidentalis_m5_flower_macro.jpg`, `_m5_flower_surf.jpg`): a faceted closed lampshade hanging mouth down with four short flared corners, one flat sky blue; no long pointed sepals, not open, no centre at all. It is drawn 1.8 times its recorded 5 cm, about 9 cm (`15f-nodding.js` l.152: on a vine, `woodyBloomGain`), twice a sepal's length; the bell itself is `_nodBellGeo` (l.69), "cupped round its opening ... narrow and a little flared at the mouth" (l.23). "Pointy", "more open", "centre", "size", "colour" are all here.
2. *No seed head* (`near/clematis_occidentalis_m8_fruit_macro.jpg`, `_m8_fruit_surf.jpg`, `_m8_fruit_ground.jpg`): in August the vine carries nothing; the grey balls in those pictures are the host dogwood's berries. The catalogue has fruit months but no `fruit_color`, so `15d-woodyfruit.js woodyFruitApplies` (l.69) is false, and no form in `WOODY_FRUIT_SIZE` is a plume. The note's last sentence is not drawn.
3. *The leaf is a clover* (`near/clematis_occidentalis_m5_flower_ground_macro.jpg`, `_m8_fruit_macro.jpg`): three blunt round leaflets from one point (the 'trifoliate' painting, `03d-woody.js` l.190, the raspberry's too); no points, no teeth, no stalked leaflets.
4. *The habit* (`now/clematis_occidentalis_m5_whole.jpg`, `_m1_whole.jpg`): a solid leafy mantle over the whole south-east side of a 3 m shrub and a tent down to the root, with 187 flowers on it; in winter a kinked brown wire cage beside the host. The photographs show a few thin stems.
5. *Stems*: brown three-sided rods with sharp bends (`near/clematis_occidentalis_m5_flower_ground_macro.jpg`).

**Read from the viewer:** vine stems 10,288 and 1,984 triangles (climbing and sprawling), vine leaves 1,240 and 188; 187 flowers of 48 triangles each on 187 stalks (the nodding-flower layer, `15f-nodding.js buildNodding` l.171; only its header and the lines cited were read), no cards; nothing of the vine's in August.

**To make by hand:** the open four-sepalled flower with its green-tan brush, in the photograph's violet; the plumed seed head, which nothing in the general layers can stand for and which lasts from August through winter; the pointed three-part leaf; a thin twining stem. Flower and seed head first.

## 16. Bracted Honeysuckle, *Lonicera involucrata* (shrub; 2.0 m x 2.25 m; rare, in 0% of test plans; flowers June-July, fruit July-August)

**The note, word for word:** "The flowers are more complex than the current ones reflect. The fruits have coloured petals around it."
Ticked: nothing. Colours clicked: tip `#a04d3c`, base `#5c3527` (the red bracts), centre `#bab839` (yellow-green), fruit `#23231a`, leaf `#12671d`. The catalogue's flower colour is red `#d6453a` with "red,yellow" listed; in both flower photographs the flowers are yellow.

**What the photographs show**
- *Flower (249312756, 677166766)*: always a **pair**: two yellow tubes 1 to 1.5 cm long, side by side, with five short lobes and a knobbed style just out of the mouth, hanging from one stalk 2 to 4 cm long that comes from a leaf axil. Behind the pair stand **two pairs of broad leafy bracts**, green and sticky-hairy at flowering, cupping it. That cup is the "complex" part.
- *Fruit (29855, 53021406, 397181360, 718294007)*: the same pair becomes **two shining black berries**, 8 to 10 mm, touching, and the bracts swell, turn deep red to wine-purple and bend back like a collar or two wings: the owner's "coloured petals around it". Red bracts with the berries gone are still on the bush (718294007).
- *Leaf (718294007, 552603563, 53021406)*: oval to broad lance-shaped, 8 to 12 cm, pointed, with a strong midrib and sunken side veins, bright to dark green, softly hairy; in opposite pairs.
- *Bark and winter (172128465, 450890650)*: straw to tan stems, shreddy, four-angled when young, **forking in opposite pairs**; the dried black bracts hang on the bare twig (450890650).
- *Form and size (106729239, 181757474)*: an upright leafy bush, chest high, of many straight stems; pairs in the leaf axils all along the upper shoots, not only at the tips, so a bush in fruit is dotted with red and black through its whole depth.

**What the present drawing gets wrong, most important first**
1. *The flower is the wrong thing* (`asks_look/lonicera_involucrata_near2.jpg`, made from `now/lonicera_involucrata_m7_close.jpg` and `near/lonicera_involucrata_m7_flower_macro.jpg`): a loose group of four small red five-pointed funnels standing at a shoot's end; no pair, no bracts, no hanging stalk; the catalogue's red where the photographs show yellow tubes in green bracts. 178 cards of 4.1 to 5.6 cm.
2. *The fruit is a black blot with no bracts* (same pictures, and `near/lonicera_involucrata_m8_fruit_macro.jpg`): a bunch of five balls on a stalk (`15d-woodyfruit.js` 'berry' bunch, l.95) in the catalogue's `#1c1a22`, which leaves no shading at all: flat black silhouettes, like ink. The plant bears two, and the red collar that makes them visible is absent. "Coloured petals around it" is not drawn.
3. *Flower and fruit together in July on the same shoot ends* (`now/lonicera_involucrata_m7_far.jpg`): red specks and black blots side by side on the outer tips only; in the photographs the pairs sit in the axils along the shoots.
4. *The bush is thin* (`now/lonicera_involucrata_m7_whole.jpg`, `_m1_whole.jpg`): ten poles and 623 leaf cards, 1,864 triangles of a 6,667 budget, because at life size nine 10 cm leaves a card "cover" it; it reads as a sparse sapling clump. Winter is ten bare wands, no opposite forking, nothing held.
5. *The leaf*: the outline is near enough; nine in pairs on a straight twig read as one pinnate leaf; no sunken veins.

**Read from the viewer:** 1,864 triangles (620 stems), 10 stems, 623 leaf cards at gain 1; 178 flower cards and, in the same month, 178 fruit cards.

**To make by hand:** one part through its year, borne in the axils: stalk, two pairs of bracts (green, then red, then dry and black), two yellow tubes, then two glossy black berries. Then the large veined paired leaf and stems that fork in twos. The note is wholly that one part.

## 17. Balsam Poplar, *Populus balsamifera* (tree; 25 m x 12 m; rare, in 0% of test plans; catkins April-May, no fruit months recorded)

**The note, word for word:** "Tree form is too skinny at maturity. The bark of a mature one is cracked and 2 toned. The flowers are maybe more like catkins that come from buds."
Ticked as most wrong: bark, habit. No colours clicked. The catalogue's `flower_form` is "none", with `flower_arch` "spike" and a red `#d6453a`.

**What the photographs show**
- *Catkin from its bud (652100112, the one "cluster" pick)*: two to four catkins hang curved out of large glossy dark red-brown bud scales at a twig's tip, each 5 to 8 cm long and 1 to 1.5 cm thick, a dense column of anthers that are deep red before they open and cream-yellow after, so one catkin is two colours along its length. Beside them a leaf bud opens gold-green.
- *Seed catkin (385798827, 75980996)*: strings 10 to 15 cm long of 30 to 60 green egg-shaped capsules, each 6 to 8 mm, spaced like beads on a thin axis, several from a twig among the half-grown leaves. (The owner picked them as "fruit"; the catalogue has no fruit months.)
- *Leaf (715376301, 75980996, 385798827)*: egg-shaped with a rounded base and a drawn-out point, 7 to 12 cm, finely round-toothed, dark shining green above and **pale whitish beneath, often rust-stained**; on a round stalk 3 to 5 cm, hanging; alternate.
- *Bark, by age (five picked)*: on a mature trunk (446686561, 349412119, 361491683, 630754539) deep furrows between long thick flat-topped ridges, **the ridge tops pale ash-grey and the furrows near black**: the "cracked and 2 toned"; on a young trunk and the upper limbs (715376301) smooth pale olive-grey.
- *Form and size (446686561, 361491683, 630754539)*: a massive straight column of a trunk, by my reading 0.7 to 1 m through at chest height on a 25 m tree, bare for half its height; then a few very heavy crooked limbs and coarse twigs in a broad open crown.

**What the present drawing gets wrong, most important first**
1. *Skinny* (`now/populus_balsamifera_m7_whole.jpg`, `_m1_whole.jpg`, `near/populus_balsamifera_m7_under.jpg`): the trunk is 47.5 cm across at the ground and tapers to a tenth of that (`03e-crowns.js _crTrunks` l.255: `TRUNK_PIPE` 0.0095 x 25 m, and `_crTube(... r, r * 0.1 ...)` l.267), about half what the photographs show; 41 limbs leave it as thin straight rods at one angle (`LIMB_RISE.ascending` 0.8, l.49), like a diagram of a tree. The crown's outline measures about 0.44 of the height in `_m7_whole` (12 m of 25 m was asked), so it is the trunk and limbs that are skinny, not the outline.
2. *The bark is one tone* (`near/populus_balsamifera_m7_trunk_near.jpg`, `_m7_trunk.jpg`): a dark olive-brown cylinder with fine vertical pinstripes; no ridges, no pale tops against dark furrows; and the same pattern on every limb (`now/populus_balsamifera_m4_close.jpg`), where the young wood should be smooth and pale. One tile for the whole tree at every age (`01b-surface.js _barkFurrowed` l.116).
3. *The catkins do not come from buds* (`now/populus_balsamifera_m4_close.jpg`, `near/populus_balsamifera_m4_catkin_macro.jpg`, `now/populus_balsamifera_m4_whole.jpg`): thin red slivers hanging in the air off the twig ends, one flat red, no bud scales, no yellow; from the ground they are a few red specks. 374 cards of 12.4 to 16.7 cm, twice the catkin's length. No green seed strings afterwards.
4. *The winter tree* (`now/populus_balsamifera_m4_far.jpg`, `near/populus_balsamifera_m4_catkin_surf.jpg`): straight rods and dark flat slivers; no coarse twigs, no big sticky buds.
5. *The leaf* (`near/populus_balsamifera_m7_leaf_surf.jpg`, `now/populus_balsamifera_m7_far.jpg`): small ovals strung along twigs on branchlet cards, reading as a locust's compound leaves; no point, no pale underside, no long stalk.

**Read from the viewer:** 23,998 triangles of 24,000 (2,790 trunk and limbs), 1 trunk, 41 limbs, 10,605 branchlet cards at gain 1.29; 374 catkin cards (two crossed) in April.

**To make by hand:** the trunk and limbs (thick, tapering little, a few heavy limbs); the bark by age and by height (furrowed two-toned bole, smooth pale upper limbs); the catkin hanging from its open bud, red then yellow, and the green beaded seed string; the pointed pale-backed leaf on its stalk. Habit and bark are the ticks; the catkin is the note's third sentence.

## 18. Bebb's Willow, *Salix bebbiana* (filed as a tree; 8.0 m x 4.5 m; rare, in 0% of test plans; catkins April-May, no fruit months recorded)

**The note, word for word:** "It's mostly the way the satkin/flowers sit on the branches that is wrong."
Ticked as most wrong: cluster, place. Colours clicked: catkin base `#938d16`, centre `#8c8816`, tip `#bfc59d` (yellow-olive; the catalogue's is cream `#ece6c8`), fruit `#c0c114`, leaf `#829b93`, bark `#834046` (the wine-red twig; catalogue `#7a7264`).

**What the photographs show**
- *How the catkins sit (510637765)*: **all along last year's twig, alternately, one at every bud 2 to 4 cm apart**, each on a short stalk of its own carrying two or three small leaves, standing out from the twig at 45 to 90 degrees and pointing every way, up, out and down. A flowering twig is lined both sides for 30 cm and more.
- *The catkin itself (510637765, 672623335)*: a loose bristly cylinder 3 to 6 cm long and 1.5 to 2 cm through, pale yellow-green: long-beaked pistils each on a thread of a stalk, so the axis shows between them. Then green beaked capsules, spreading (672623335).
- *Seed (79354690, 44476295, 303664635)*: the capsules split to cream-tan cotton, and for a while every branch is wrapped in fluffy masses 5 to 8 cm long (44476295). A dried grey catkin can hang on a twig into the next spring (3081066).
- *Leaf (511234151, 303664635, 79354690)*: elliptic to broadest above the middle, 4 to 7 cm, short-pointed, dull green with a net of sunken veins, grey-white beneath, nearly smooth-edged; alternate; yellow in autumn (578105182).
- *Bark and bud (258743871, 184711816, 44476295)*: the twig wine-red and finely hairy with an orange-red bud pressed to it; trunks grey-brown, roughening.
- *Form and size (184711816, 664867591, 578105182)*: a big shrub or small tree: several crooked leaning trunks 5 to 15 cm thick, forking low into an irregular open crown.

**What the present drawing gets wrong, most important first**
1. *The catkins sit on nothing* (`now/salix_bebbiana_m4_close.jpg`, `near/salix_bebbiana_m4_catkin_macro.jpg`, `_m4_catkin_surf.jpg`, `now/salix_bebbiana_m4_far.jpg`): cream pointed spindles hanging in the air a hand's width from any twig, every one upright, one to a shoot end. `15c-woodybloom.js` stands one card on each shoot end (`15b-anchors.js bloomAnchors` l.124, the bare branch geometry's ends), 0.27 of its height below it and 0.6 of its width out from the tree (l.320, l.341-342), always upright unless `catkins_hang` (false here); the shoot ends themselves are hairline strips. Nothing puts a catkin along a twig, on a stalk, or at an angle.
2. *Size and number*: 197 cards on an 8 m tree, each 11.7 to 15.8 cm (mean 13.6), two to three times a catkin's length; in the photographs one twig carries a dozen.
3. *Colour and substance*: a smooth cream teardrop with a toothed edge; the photographs show bristly yellow-green. In May the same cards stand among the new leaves (`now/salix_bebbiana_m5_close.jpg`, `_m5_far.jpg`); no green capsules, no cotton afterwards.
4. *Form* (`now/salix_bebbiana_m1_whole.jpg`, `_m7_whole.jpg`, `near/salix_bebbiana_m4_trunk.jpg`): five straight trunks 6.8 cm thick (`TRUNK_PIPE` 0.0095 x 8 m over the square root of 5) in a tight bundle with thin rod limbs, a narrow column; nothing crooked or leaning.
5. *Leaf and bark* (`near/salix_bebbiana_m7_leaf_surf.jpg`): small ovals strung on branchlet cards at 1.45 times life size, reading as compound leaves, one flat green; dark olive poles where the owner clicked a wine-red twig.

**Read from the viewer:** 12,798 triangles of 12,800 (1,718 trunks and limbs), 5 trunks, 32 limbs, 5,541 branchlet cards at gain 1.45; 197 catkin cards (two crossed) in April.

**To make by hand:** the flowering twig as one part: a wine-red twig with a catkin on its leafy stalk at every bud, at every angle; the catkin through its stages (bristly yellow-green, green capsules, cotton); then the veined pale-backed leaf and the crooked trunks. The note and both ticks are the first of these. It is the pussy willow's kin: the same twig-with-catkins part, with a different catkin and a different way of sitting.


---

## A third run's reading of these notes (22 December 2026, after the machine restarted)

The eighteen entries above were complete when the second run was cut off; none
stopped short. On this run I read them whole against `brief.json` and the code
they cite, and looked again at eight plants: the four the owner starred (Pussy
Willow, Saskatoon, Chokecherry, Paper Birch), the three written last (Bracted
Honeysuckle, Balsam Poplar, Bebb's Willow) and the Wild Raspberry, whose note
does not say what "these" are. For each I looked at `asks_look/<slug>_refs.jpg`,
`_now.jpg` and `_near.jpg` (the birch's `_refs2.jpg`, the honeysuckle's
`_near2.jpg`). What those entries say is what the pictures show; nothing in them
had to be withdrawn. The other ten I did not look at again: their entries stand
as the second run wrote them. No new picture was taken.

**Checked against the brief**: every note, every tick and every clicked colour
quoted above is word for word and digit for digit what `brief.json` holds. Every
photograph the owner picked is cited in its plant's entry (184 in all). Seven
photographs cited above are NOT picks: they are the ones a colour was clicked on
(`/tmp/claude-0/s/546886672340/scratchpad/picks.json`, `colours.<key>.photo`):
Pussy Willow's fruit colour `#505b08` off 499068171 (the green seed head, which
is the note's "green fruit/seed heads"); Chokecherry's petal and centre colours
off 208731123 and its leaf off 503699005; Silverberry's bark and fruit off
26884015; Snowberry's petal base off 219017687 and tip off 40205082; Bracted
Honeysuckle's fruit off 397181360.

**Checked against the code** (each file opened and the lines read on this run):
`03d-woody.js` whole; `03e-crowns.js` whole; `15c-woodybloom.js` whole;
`15b-anchors.js` whole; `15d-woodyfruit.js` whole; `01d-season.js` whole;
`01b-surface.js` l.20-530; `11-fruit.js` l.25-253; `15h-clusters.js` l.1-75;
`15f-nodding.js` l.1-80 and l.140-180; `03c-leafy.js` l.259-278; `04-quality.js`
l.392-461. Not read: `22-vines.js` past l.60, `22b-vineleaves.js`, the rest of
`15h-clusters.js` and `15f-nodding.js`, `src/shrub_habit.py`, `src/tree_habit.py`.
The line numbers above hold, with these corrections, made in place and marked:

1. Pussy Willow's stems are about 4 cm across, not 2 (`WOODY_PIPE` gives a radius).
2. Jack Pine's 29 limbs come from `limbCount` (03e-crowns.js l.206), not from a
   conifer's whorls: an 'irregular' crown is not `P.conifer` (l.202).
3. `15h-clusters.js`: "over a ball on a cyme" is l.30-31 and `NEAR_BLOOMS.reach` l.50.
4. A shrub's flower cluster is held to 1.5 times life (`WOODY_BLOOM_GAIN_MAX`,
   15c-woodybloom.js l.38, l.277); only a tree's and a vine's take 2.5 and 1.8.
5. Bark: see the paragraph added under "What draws a woody plant now". The
   birch's "vague vertical smears" and the poplar's "pinstripes" are the pattern
   stretched (a sheet 6.7 m or 8.3 m tall and about 22 cm or 40 cm wide round the
   trunk) on a tree standing at the origin; in a yard, off the origin, a trunk
   shows less than that.

**Three things the code adds to what the pictures show**

- *Nothing with no `fruit_color` bears anything* (`11-fruit.js buildFruit` l.201
  skips it before any layer is asked), and nothing with no fruit months does
  (`15d-woodyfruit.js fruitInSeason` l.58-66). Of the 18 that is seven: no fruit
  months for Pussy Willow, Shrubby Cinquefoil, Paper Birch, Balsam Poplar and
  Bebb's Willow; months but no colour for Jack Pine and Blue Clematis. The owner
  picked "fruit" photographs for six of the seven (seed cup, seed catkin, seed
  string, cotton, cone, plume) and for the seventh, the Pussy Willow, clicked a
  fruit colour on the green seed head (499068171). The owner's standing answer
  of 20 December to the reference page's question "May fruit and seed be drawn
  for more plants, from what you pick here?" is **yes**
  (`docs/feedback/2026-12-21-reference-page-notes.txt` l.22;
  the question's words are `tools/flower_refs/index.html` l.248-250).
- *Autumn is one colour a plant*: `01d-season.js SEASON_LOOK.turning` (l.83-89)
  moves the plant's one leaf colour 0.8 of the way to `fall_color`, and a body
  has one instance colour (`bodyColor` l.101). That is the "one flat tan on every
  leaf" of the rose in September and the cranberry's one orange-brown.
- *A flower or fruit card knows a point and the way out from the plant's middle,
  not its twig* (`15b-anchors.js _toScene` l.102-119: `{x, y, z, nx, nz, top}`).
  The body does know each shoot as a segment while it is built (`03d-woody.js`
  `G.shoots.push({a, b})` l.430, l.515) and keeps only the ends
  (`woodyEnds`, l.596). So "sits on nothing", "every one upright" and "stands
  proud of the crown" are one cause in ten of the eighteen entries.

## What the ticks mean, and how often each was ticked

The page's own words for each key (`tools/flower_refs/index.html` l.227-230):
colour "Flower colour", petals "Petal shape", size "Flower size", centre "The
centre", count "How many flowers", cluster "How they are held", place "Where they
sit", fruit "Fruit or seed", leaves "The leaves", bark "Bark or stems", habit
"The whole shape". One note box a plant ("What the photographs show that the
model lacks", l.545), so a note is about the plant, not about one part.

| tick | plants of the 18 | which |
|---|---|---|
| habit | 11 | Raspberry, Saskatoon, Twining Honeysuckle, Woods' Rose, Cinquefoil, Dogwood, Silverberry, Snowberry, Jack Pine, Juniper, Balsam Poplar |
| leaves | 7 | Raspberry, Twining Honeysuckle, Woods' Rose, Cinquefoil, Dogwood, Jack Pine, Blue Clematis |
| bark | 6 | Raspberry, Twining Honeysuckle, Woods' Rose, Dogwood, Paper Birch, Balsam Poplar |
| cluster | 6 | Raspberry, Saskatoon, Twining Honeysuckle, Dogwood, Snowberry, Bebb's Willow |
| size | 5 | Saskatoon, Twining Honeysuckle, Dogwood, Snowberry, Blue Clematis |
| count | 4 | Saskatoon, Twining Honeysuckle, Dogwood, Snowberry |
| colour, petals, centre | 4 each | Twining Honeysuckle, Dogwood, Snowberry, Blue Clematis |
| place | 4 | Twining Honeysuckle, Woods' Rose, Dogwood, Bebb's Willow |
| fruit | 3 | Twining Honeysuckle, Dogwood, Blue Clematis |

Four ticked nothing and said it in the note (Pussy Willow, Chokecherry,
Highbush Cranberry, Bracted Honeysuckle); two wrote no note and ticked
(Saskatoon four, Dogwood all eleven). Nobody ticked "It looks right".

## The eighteen grouped by what they need

A plant is in every group it needs. In each group the owner's starred come
first, then by how often the plant is planted. "Kin not yet reviewed" are the
other 26 woody plants of the list (`brief.json`, `owner_reviewed` false) that
the same part would serve; I read their catalogue rows, not their photographs.

### 1. A catkin on its twig, through its year
**Pussy Willow (starred, 72%), Paper Birch (starred), Bebb's Willow, Balsam Poplar.**
Kin not yet reviewed: Basket Willow, Sandbar Willow, Trembling Aspen, Water
Birch, Green Alder, Thinleaf Alder, Beaked Hazelnut. Eleven of the 44.
- The owner: "buds that progressively open then turn into green fruit/seed
  heads. The white buds are the most distinct part"; "It's mostly the way the
  satkin/flowers sit on the branches that is wrong"; "more like catkins that
  come from buds".
- The part, as the photographs show it: a length of twig in its own colour
  (yellow-brown to red-brown and shining on the pussy willow, wine-red on
  Bebb's, dark purple-brown on the birch) with a bud at every node, 1.5 to 4 cm
  apart, and from each bud one catkin: sitting on the twig and pointing along
  it (pussy willow), on a leafy stalk standing out at 45 to 90 degrees every
  way (Bebb's), hanging curved out of big dark bud scales two to four together
  at the twig's tip (poplar), hanging singly from a spur (birch). It passes
  through stages over three months and two or three stages are on one twig at
  once: dark scale, silver bud 1 to 1.5 cm, opened catkin 2 to 6 cm (a male's
  yellow anthers or a female's green pistils; the poplar's red then yellow
  along one catkin), a column or beaded string of green capsules, cotton, a
  dried grey remnant.
- What draws it now cannot: one "soft column" of 260 dots on a crossed card,
  the catalogue's cream, 8 to 15 cm long, on a shoot's end pushed out from the
  plant, upright unless `catkins_hang`; the same in every month of the window
  and nothing after it; none at all on the birch.
- Needs with it: the stage after flowering lies outside the catalogue's months
  for all four (none has fruit months), and the colour is the photograph's, not
  `flower_color` (silver against the catalogue's cream; yellow-olive against cream).

### 2. A blossom cluster built of its own flower, and the fruit cluster it becomes
**Saskatoon (starred, 66%), Chokecherry (starred, 59%), Wild Raspberry (70%),
Highbush Cranberry (30%), Red Osier Dogwood (28%), Common Snowberry (28%).**
Kin not yet reviewed: Pin Cherry, Round-leaved Hawthorn, Low-bush Cranberry,
Western Snowberry, the six currants and gooseberries, Velvet-leaf Blueberry,
Canada Buffaloberry, Labrador Tea. Nineteen of the 44.
- The owner: "The flowers appear in large dense clusters. The berries are also
  in clusters but more sparse. Fruit develops from green to red to black. The
  berries are shiny rather than matte black"; "the distinct false flowers
  surrounding the actual much smaller flowers in the center of the cluster";
  "The outside of the flower petal is pink whereas the inside is white. Not all
  clusters of berries look the same"; Saskatoon's ticks (size, count, cluster).
- The blossom part: an axis that carries stalked flowers all round it with buds
  still shut at its tip (chokecherry a fat cylinder 8 to 10 cm by 3 cm of some
  40 flowers; saskatoon a spidery raceme 4 to 6 cm of 5 to 12 strap-petalled
  flowers), or a flat plate on rays (cranberry 8 to 10 cm with 8 to 12 large
  sterile flowers round a hundred tiny ones; dogwood 4 to 6 cm of 30 to 80
  four-pointed stars), or a short knot (snowberry's 2 to 10 bells; raspberry's
  2 to 6 nodding flowers). Held at every angle: upright, level, arching, drooping.
  One at the end of nearly every outer shoot, so the crown reads white.
- The fruit part is the same axis later: fewer fruit than there were flowers,
  each on its own stalk (red on saskatoon, dogwood and cranberry), with its
  mark (saskatoon's five-toothed crown, the dogwood's and snowberry's dark dot,
  the raspberry's sepal star), in colours that pass and are mixed inside one
  cluster (green, red, black; green, red, purple, blue-black under a bloom;
  green-white, orange, pink, red; yellow-green to porcelain white), with a
  surface that matters (chokecherry shines, snowberry is matte wax, saskatoon
  is bloomed, cranberry half translucent), clusters that differ in count and
  berry size (snowberry), and what is left dried on the bare twig in winter.
- What draws it now cannot: a cluster is a painting from four catalogue
  characters on a card (a raceme at most 30 flowers in two rows, one flower
  wide; a corymb one size of flower), 1.5 times life, upright; a fruit bunch is
  one 64 px painting a form in one colour for the whole season at 1.4 to 1.8
  times life with balls two to five times a berry.

### 3. A flower that stands in a cup of leaves or bracts, which then holds the fruit
**Twining Honeysuckle (54%, all eleven ticks), Bracted Honeysuckle.** No other
honeysuckle is on the list.
- The owner: "This whole plant but especially the flowers need work. Aaron
  Carlson's photo is a good representation"; "The flowers are more complex than
  the current ones reflect. The fruits have coloured petals around it."
- The part: on the vine a whorled knot of 6 to 15 two-lipped tubes, yellow
  then orange then red, standing in a dish made of the top pair of leaves
  joined round the stem, 5 to 8 cm across; the berries sit stalkless in the
  same dish, and it dries to tan paper on the winter stem. On the shrub a pair
  of yellow tubes hanging from one stalk out of a leaf axil, cupped by two
  pairs of bracts that are green in flower, swell and turn deep red round two
  shining black berries, and dry black on the twig. One part serves flower,
  fruit and winter, and it sits in the axils along the shoot (the shrub) or
  ends each shoot (the vine).
- What draws it now cannot: a funnel of five square lobes in one flat colour on
  a card at a shoot's end; five balls on a forked stalk for the fruit; no leaf
  or bract belongs to any flower.

### 4. One flower of its own shape, and the seed head or fruit that stays
**Woods' Rose (44%), Shrubby Cinquefoil (35%), Silverberry (28%), Blue Clematis.**
Kin not yet reviewed: Prickly Wild Rose, Prairie Rose.
- The owner: "Petals should be more round than pointy"; "The leaves are more
  pointy as are the flowers. The flowers should be more open and have a
  greenish tan centre. The flowers turn into these beautiful pillowy seed
  heads"; the rose's tick "place"; "This one is pretty decent" (the rose's flower).
- The part: a single flower borne at a node or a short side shoot among the
  leaves, not out past them (five round flat butter-yellow petals 2 to 3 cm;
  four long-pointed violet sepals 4 to 5 cm spread wide round a green-tan
  brush; five notched pink petals round a boss of stamens; a 1 cm yellow funnel
  in every leaf axil), and what it becomes, which lasts far longer than the
  flower: a brown seed cup held all winter, a silky plumed ball 5 to 6 cm held
  under snow, a glossy orange-red hip with its sepal beak held to March, a
  silver oval pressed to the twig held to March.
- What draws it now: the rose's flower is close; the cinquefoil's is a faceted
  cup with five points in clusters of ten out past the leaves; the clematis is
  a shut blunt lampshade twice its size with no centre; the silverberry has no
  flower (`flower_form` "none"); the cinquefoil and the clematis have nothing
  after flowering, and the silverberry's fruit is five olive balls hanging.

### 5. A leaf of its own outline, on a shoot that reads as that plant's
**Every one of the 18**; the owner named or ticked it for nine: Wild Raspberry,
Twining Honeysuckle, Woods' Rose ("The leaves could sue work"), Shrubby
Cinquefoil ("Leaves could be improved to represent the shape and structure"),
Highbush Cranberry ("Leaves ought to resemble a maple leaf somewhat"), Dogwood,
Jack Pine, Blue Clematis ("The leaves are more pointy"), and by size Raspberry.
Three kinds of fault:
- *A compound or lobed leaf painted as ellipses*: three blunt ovals from one
  point for the raspberry and the clematis (`_wdLeafShape` 'trifoliate'), seven
  equal blunt ovals for the rose and the cinquefoil ('compound_pinnate'), five
  soft bumps for the cranberry ('palmately_lobed'). The photographs: 3 to 5
  double-toothed quilted pointed leaflets; 5 to 7 toothed broad-topped leaflets
  with stipules on a red stalk; five narrow silky fingers 1 to 2 cm; three
  stalked long-pointed leaflets; three long-pointed toothed lobes in opposite pairs.
  Kin not yet reviewed: two roses, six currants and gooseberries, Low-bush
  Cranberry, Round-leaved Hawthorn.
- *A simple leaf whose card reads as one feather-shaped leaf*: nine in pairs on a
  straight twig (dogwood, snowberry, both honeysuckles), six small blunt ovals
  (both willows on the shrub card), and the tree's branchlet card of three such
  shoots (birch, poplar, Bebb's willow). No tooth, no drawn-out point, no stalk
  it hangs on, no paler underside (both willows, poplar, raspberry, twining
  honeysuckle, dogwood), no bronze or yellow new growth.
- *Drawn two to three times life*: saskatoon 2.96 (a 4 cm leaf at 12 cm), juniper
  2.96, cinquefoil 2.78, silverberry 2.03, chokecherry 1.73, pussy willow 1.51
  (`plan.gain`, read from the viewer), because the budget buys too few cards to
  cover the crown at life size (`_woodyCards`, `03d-woody.js` l.406).

### 6. A conifer's needles and cones
**Jack Pine (10%), Common Juniper (3%).** Kin not yet reviewed: White Spruce,
Black Spruce, Tamarack, Creeping Juniper.
- The owner: "Needles should be in clumps, The tree form look sparse and
  deciduous. I'm not sure if the model includes cones"; "The shape is the least
  accurate aspect as it looks disconnected."
- The part: needles standing ALL ROUND a twig, so a branch end is a brush with
  thickness (the pine's pairs of 2 to 4 cm needles a bottle-brush 6 to 8 cm
  through and 10 to 25 cm long; the juniper's whorls of three 8 to 15 mm awls a
  prickly brush 2 to 2.5 cm through, each needle white-striped), and many of
  them massed: on the pine separate dense dark bodies with sky between, above a
  bole bare for half its height; on the juniper one closed mass with no limb
  showing. Cones: the pine's 3 to 5 cm, lopsided, lying along the branch, of
  several ages at once (tan and shut, grey and weathered, open and red-brown
  within); the juniper's single stalkless 6 to 9 mm berries in the needle
  axils, green the first year and powder blue the second, both together.
- What draws it now cannot: a flat card of 34 strokes fanned from a point, 54 cm
  square, each stroke 14 to 25 cm (pine); a flat comb of 64 needles in two rows
  at 2.96 times life (juniper); no cone on the pine (no `fruit_color`), five
  navy balls in a hanging bunch on the juniper.

### 7. Bark, and the stem's own skin
**Paper Birch (starred; the tick and the whole note), Balsam Poplar, Red Osier
Dogwood, Woods' Rose, Wild Raspberry, Twining Honeysuckle** (the six "bark"
ticks), and by a clicked colour or by what the photographs show: Jack Pine,
Saskatoon, both willows, Silverberry, Snowberry. Two different things:
- *A trunk's bark, where a person stands beside it, changing with the tree's age
  and with height on one tree.* The owner: "a very unique papery appearance
  which changes as the plant ages and grows"; "The bark of a mature one is
  cracked and 2 toned". Birch: copper-pink and smooth when young, chalk white
  with black dashes 1 to 4 cm, black eyes, a dark chevron over every branch
  and sheets curling back when grown, dark rough plates at an old foot, and
  dark fine twigs above white limbs. Poplar: deep furrows near black between
  flat pale-grey ridge tops on the bole, smooth pale olive on the upper limbs.
  Pine: orange-brown and flaky above, dark scaly ridges below. Kin not yet
  reviewed: Trembling Aspen, Water Birch, both spruces, Tamarack.
- *A cane's or a young stem's skin, which on a shrub is what winter shows.*
  Dogwood: smooth crimson to pink-red with white dashes and a pale ring at
  every node, brightest on young wood (the owner clicked `#fb607f`; the
  catalogue has a brick `#b5402e`). Rose: glossy wine-red with straight pale
  prickles 5 to 10 mm, paired under each node. Raspberry: green to pink-purple,
  thick with red bristles 2 to 4 mm (clicked `#bf608a`; catalogue a tan).
  And twigs of another colour than the trunk: saskatoon's dark red-brown on
  grey, the birch's purple-brown on white, the willows' red and yellow-brown.
- What draws it now cannot: one colour a plant (`bark_color`) for trunk, limb
  and twig alike, times one of five grey sheets that repeat three times up the
  plant whatever its height and are looked up about the plant's middle; no
  prickle, bristle, lenticel or node; stems three-sided.

### 8. The form of the whole plant
**The most ticked part: 11 of the 18** (Raspberry, Saskatoon, Twining
Honeysuckle, Woods' Rose, Cinquefoil, Dogwood, Silverberry, Snowberry, Jack
Pine, Juniper, Balsam Poplar), and the whole of three notes: "Should look more
branched and like a shrub" (Silverberry); "The shape is the least accurate
aspect as it looks disconnected" (Juniper); "Tree form is too skinny at
maturity" (Poplar); with "The tree form look sparse and deciduous" (Jack Pine).
On my reading of the pictures the other seven have the same fault.
- What the photographs show, by kind: several trunks of unequal thickness that
  fork again and again into a crown as wide as tall (pussy willow, saskatoon,
  chokecherry, Bebb's willow, and crooked and leaning on the silverberry);
  stems that fork in twos at every node (dogwood, cranberry, both
  honeysuckles, snowberry); canes standing apart in a patch (raspberry); an
  arching, branching tangle (rose); a fine twiggy dome leafy to the ground
  (cinquefoil, snowberry); a closed cushion or cone (juniper); a bare bole
  under dense masses (pine); a column of a trunk 0.7 to 1 m through with a few
  heavy limbs (poplar); a leaning clump of white trunks (birch); a few thin
  twining stems (the two vines).
- What is drawn: `_woodyStems` sends up straight tubes of one radius from one
  tight foot (a clump), posts standing apart (a thicket: silverberry, rose) or
  spokes on the ground (a mat: juniper), three-sided and cut off flat, with
  flat strips for twigs; a tree is one tapering pole (a tenth of its radius at
  the top) with thin straight limbs at one angle. With the leaves down that is
  all there is to see, and in these pictures the leaves are down on 21 October
  and on 21 April alike: seven of the twelve months as the scene draws them
  (`src/scene_season.py _woody` l.160, from the region's frost dates).
- This is not a part that can be set on the crown the woody layers grow: it IS
  that crown. A blossom, a fruit, a catkin and a leaf made by hand would stand
  on these poles.

### Which groups answer which of the starred four
Pussy Willow: group 1 (the whole note), then 8 and 5. Saskatoon: group 2 (three
of four ticks), then 8 (the fourth), 5 and 7. Chokecherry: group 2 (the whole
note), then 8 and 5. Paper Birch: group 7 (the tick and the note), then 1 and 5.
So two parts, a catkin on its twig and a raceme that turns to fruit, with bark
for the birch, answer what the owner wrote about all four; none of the four
notes asks for the form, though Saskatoon's "habit" tick does.

### What only a graphics card can settle, from these eighteen
Whether the chokecherry's black shines and the snowberry's white stays matte;
the cranberry's berries against the light; the silverberry's metal sheen and
the silver of the pussy willow's bud (it must not go grey under the software
renderer's shading, as the white fruit did); the rose cane's gloss; the birch's
curls and dashes at a trunk's distance; whether fine twigs read as twigs or
flicker; fur on a catkin (the kit's hair has shown as scratches). Each is a
line for `docs/OWNER_CHECKS.md` when it is built, never a claim here.

### Four things a design has to settle that the pictures raise (third run)

- *The two photographs the owner named are confirmed by their credits*
  (`refs/index.json`): Aaron Carlson's is `refs/lonicera_dioica/711842.jpg`
  (CC BY, picked as "flower"): an orange knot of two-lipped tubes and ribbed
  club-shaped buds with long yellow stamens and green-knobbed styles, standing
  in the dish of a joined leaf pair with the stem through its middle. Karannina
  Schonwetter's is `refs/viburnum_opulus/208033299.jpg` (CC BY, picked as
  "leaf"): three-lobed, coarsely toothed leaves a hand's width across on red
  stalks in opposite pairs, a white cluster behind. I looked at both on this run.
- *A clicked colour is one pixel of a photograph in that photograph's light, not
  a paint.* The white flowers were clicked in shade and came out grey: Saskatoon
  petal `#b4c3c9`, Chokecherry `#a1a89a` and `#b1b9b1`; the birch's leaf is
  `#7ca4b3`, a grey-blue; the dogwood's leaf `#c2d471`, a yellow-green. Used as
  they are they would draw a grey blossom. They say which photograph and which
  part the owner meant, and the hue where the catalogue's is wrong (the pussy
  willow's silver, the dogwood's pink-crimson stem, the rose's magenta-lilac,
  the clematis' violet, the juniper's powder blue).
- *Four of the 18 bear male and female flowers on separate plants*, and the
  owner's photographs show both: Pussy Willow (male 63688620, female 372421342
  and 197480442, and the green seed head only a female has), Bebb's Willow
  (female catkins and cotton), Balsam Poplar (the red male catkins picked as
  "cluster", the female's green seed strings picked as "fruit"), Common Juniper
  (berries only on a female). The Pussy Willow's
  note describes a female's year (silver bud, then green seed heads) and its
  "cluster" pick is a male's. Whether one plant shows one sex, or each plant in
  a yard one or the other, nobody has said. (This is my reading of the
  photographs and of what a willow, a poplar and a juniper are; the catalogue
  records nothing of it that I found in the scene rows.)
- *The standard three pictures do not show a woody plant's parts.* "close" on a
  6 m shrub is inside the leaves (the huge leaves across
  `now/salix_discolor_m7_close.jpg` and `now/prunus_virginiana_m5_close.jpg`),
  and "far" cuts off the crown. What settled each entry above were the extra
  pictures of `work/near_shots.py`: the crown's surface (`*_surf`), a hand's
  distance from a cluster (`*_macro`), the stems' foot, the trunk, and from
  under and above. A process for woody parts needs those cameras, and a tree
  standing off the origin for its bark.
