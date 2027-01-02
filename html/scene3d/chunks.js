// html/scene3d/chunks.js — the 3D viewer's chunks, in load order (V3.39).
//
// Out of scene3d.html (at its ceiling). A classic script read by the page's
// module; each chunk's onload loads the next, so global declarations pile up
// in this order. Load ORDER is dependency order (see any chunk's header).
window.SCENE3D_CHUNKS = [
  'scene3d/01-core.js',
  // Surfaces + plantMaterial: before 02-plants because everything downstream
  // of it builds geometry that wants a material.
  'scene3d/01b-surface.js',
  'scene3d/01c-leaves.js',   // V2.94: leaves let light through (F186)
  // V3.46: the season as the scene decided it (F263): one place colours a
  // plant body, says whether leaves are down and whether snow lies.
  'scene3d/01d-season.js',
  // V3.53: light that follows the sun: the ground's bounce, the exposure, and
  // the shadow map over the yard (F265, F187). After 01d-season.js, whose
  // ground it reflects.
  'scene3d/01e-light.js',
  // V4.92 (F400): what stands still is not worked out again, neither its shadow
  // nor its place. After the light it is cast by.
  'scene3d/01f-still.js',
  'scene3d/02-plants.js',
  // V3.45: what the ground is, the lines on it, the street and the houses
  // (F262). After 02-plants.js for terrainHeightAt and the ground's textures.
  'scene3d/02c-site.js',
  'scene3d/02d-kinds.js',   // V3.73 (F280): each drawn kind at its outline
  // V4.29 (F345, F348): a bench and the fire pit, drawn by the viewer, which
  // buildStructures (05-flowers.js) asks first.
  'scene3d/02e-furniture.js',
  // V4.63 (F369): bark's patterns, and how one is worn round its own stem. Used by
  // 01b-surface.js's material, 03d-woody.js and 03e-crowns.js, all at build.
  'scene3d/02f-bark.js',
  // V4.81 (F393): a square of each ground built of its own pieces and photographed
  // from above, and how the ground is lit by it. Called by 02c-site.js at build,
  // through typeof guards.
  'scene3d/02g-ground.js',
  'scene3d/02h-groundlook.js',
  // V4.82 (F393): hedges, boards and stone by the same means, on faces that stand.
  // Called by 02c-site.js and 02d-kinds.js at build, through typeof guards.
  'scene3d/02i-uprights.js',
  // V4.83 (F394): snow that lies: a layer over the ground, cut where it is
  // shovelled. Called by 02c-site.js at build, through a typeof guard.
  'scene3d/02j-snow.js',
  // And the leaves that came down before it (V4.83, F394). After 02i-uprights.js,
  // whose outlines of a leaf it uses.
  'scene3d/02k-litter.js',
  // A pond's water, and its stones (V4.83, F394). After 02j-snow.js, whose way of
  // measuring to an edge it uses.
  'scene3d/02l-water.js',
  // V5.12 (F431): what is placed in a yard, as it is put together, and the sheets of
  // wood, bark, steel and stone it wears. After 02j-snow.js, whose snow lies on it.
  'scene3d/02m-things.js',
  // V5.12 (F431): gravel round rocks, native grass, shredded bark, river stone. After
  // 02i-uprights.js and 02l-water.js, whose leaf and pebble they are built of.
  'scene3d/02o-wildground.js',
  // And how the ground lies (V5.12, F431): a dip, a mound. Asked by 02-plants.js and
  // 02c-site.js at build, through typeof guards.
  'scene3d/02n-lie.js',
  'scene3d/02p-tufts.js',
  'scene3d/02q-house.js',
  // And its garage door, its front door and its porch (V5.36, F580).
  'scene3d/02qa-doors.js',
  // V5.12 (F431): grass that stands within a few steps of the eye, over its print. After
  // 02h-groundlook.js, whose light and colours are its own. Stepped by the loop.
  'scene3d/02r-blades.js',
  // V5.12 (F431): leaves, chips, clods and pebbles that lie loose on the ground of their
  // kind and stray past its edge. Shapes under a light like anything that stands.
  'scene3d/02s-loose.js',
  'scene3d/02t-laid.js',
  // V5.13 (F476): a scanned yard's street, one piece of asphalt with one gutter round
  // it. After 02h-groundlook.js, whose marks it says the places of.
  'scene3d/02u-street.js',
  // V5.14 (F500): what the ground of each wild landscape is built of, and how it lies and
  // stands. After 02o-wildground.js, whose bunches of grass it is made of, and 02r-blades.js.
  'scene3d/02v-wildsquares.js',
  'scene3d/02w-wildwalk.js',
  // And what is past it: land that rises and falls, and more of its trees, into the haze.
  'scene3d/02x-horizon.js',
  // V5.21 (F528): what of a yard is walked into, a pergola and a cabana: their floors, walls and seats.
  'scene3d/02y-shelter.js',
  // V5.42 (F344): a deck at the height it was given: its posts, its stairs, its railing, and the door out to it.
  'scene3d/02ya-deck.js',
  'scene3d/03-herbs.js',
  'scene3d/03b-trees.js',   // V2.92: the procedural trees, split from 03-herbs
  // V3.48: a wildflower built from its own leaf, arrangement and stem count
  // where those were read (F268). After 03-herbs.js for its leaf outlines.
  'scene3d/03c-leafy.js',
  // V3.49: a shrub built from its own stem count and leaf where those were
  // read (F268), and the shrub layer, moved out of 04-quality.js. After
  // 03c-leafy.js for its leaf outlines and tubes.
  'scene3d/03d-woody.js',
  // V3.50: a tree built from its own crown where that was read (F268): its
  // trunks, bare bole, limbs and outline, on 03d-woody.js's shoots.
  // V3.66: a leafy wildflower's stems carry cut-out leafy shoots, as a shrub's
  // do, as many as cover its outline (F268). Called by 03c-leafy.js at build.
  'scene3d/03g-stemleaves.js',
  // V3.67b: the leafy body's rosettes and tufts, split from 03c-leafy.js (at
  // its ceiling), with an umbrella of one divided leaf and a fern's fronds.
  'scene3d/03h-leafyforms.js',
  'scene3d/03e-crowns.js',
  // V3.51: a grass, sedge or rush built from its own blades and seed head
  // where those were read (F268). After 03c-leafy.js for its blades and tubes.
  'scene3d/03f-tufts.js',
  'scene3d/04-quality.js',
  'scene3d/05-flowers.js',
  // V4.12 (F311): the year slider grows the plants, by wrapping the push
  // above; opt-in per push (`ease_growth`), and stills finish it first.
  'scene3d/05b-grow.js',
  'scene3d/06-fly.js',
  // V4.01 (F319): Tour the year, paced by its flowers. Called from 06-fly.js's
  // step and HUD, both typeof-guarded.
  'scene3d/06b-tour.js',
  // V5.30 (F173): a butterfly's four wings, above and below, painted mark by mark. Worn by
  // the one you fly as (06c-flyer.js) and by those in the yard (21f-scalewings.js).
  'scene3d/06ca-lepwings.js',
  // V4.34 (F357): the bee, butterfly and moth you fly as, built from their
  // parts. Called from 06-fly.js's ensureAvatar and 21-critters.js at run time.
  'scene3d/06c-flyer.js',
  // V4.92 (F400): the markers over the flowers it can drink from, one drawing for
  // all of them. Called from 06-fly.js at run time.
  'scene3d/06d-markers.js',
  // V5.47 (F118): the shadow of the insect one flies as, on whatever the sun lights. It adds to three.js's own
  // text for the light, so it comes before anything is drawn.
  'scene3d/06e-flyershade.js',
  'scene3d/06f-lamplight.js',
  'scene3d/07-wildlife.js',
  // V4.92 (F400): an animal, the flyer and the walker are one drawing between two
  // joints. Called when one is built, through typeof guards.
  'scene3d/07d-figures.js',
  'scene3d/08-modes.js',
  'scene3d/09-models.js',
  'scene3d/10-inspect.js',
  // V4.09 (F314): labels that do not pile up, for the threads above and
  // Identify's names (07-wildlife.js), both through typeof guards.
  'scene3d/10b-labels.js',
  // V4.10 (F323): a creature's round seen: its trail, the camera following
  // it, and its card listing the plants it visits.
  'scene3d/10c-rounds.js',
  // V5.30 (F568): how it follows, and that one chosen by its name is come near to.
  'scene3d/10d-cometo.js',
  'scene3d/11-fruit.js',
  'scene3d/12-seedheads.js',
  'scene3d/13-stylised.js',
  'scene3d/14-layers.js',
  'scene3d/15-florets.js',
  // V3.48: flowers and fruit on the stems and crowns that were drawn.
  'scene3d/15b-anchors.js',
  // V3.49: a shrub's flower clusters as cut-out cards on its shoots, where
  // the body is one of 03d-woody.js's (F268).
  'scene3d/15c-woodybloom.js',
  // V3.63: a shrub's or tree's fruit as cut-out bunches on its shoots, and
  // held on the bare twigs into the winter where that was read (F268).
  'scene3d/15d-woodyfruit.js',
  // V3.64: a daisy you can see and a spike drawn as a spike: a head's least
  // size and its facing, and a wildflower's dense clusters as cards (F268).
  'scene3d/15e-heads.js',
  // V3.67b: a flower that hangs, as a bell or a swept-back dart, where its
  // head_attitude was read nodding (F268). Called by 05-flowers.js at build.
  'scene3d/15f-nodding.js',
  // V4.34 (F358): a petal with its outline, its curve and its pigment, and a
  // flower's centre made of florets or stamens. Called by 15-florets.js at build.
  'scene3d/15g-petals.js',
  // V4.35 (F360): a flower cluster near the eye drawn as its flowers, the card
  // beyond. Called by 15c-woodybloom.js at build and by 08-modes.js's loop.
  'scene3d/15h-clusters.js',
  // V4.41 (F363): a flower has a back, a cup of bracts, a calyx or a neck, and
  // a stalk where nothing held it; a disc whose shape is its name. Called by
  // 15-florets.js at build, through typeof guards.
  'scene3d/15i-backs.js',
  // V4.48 (F369): a plant made by hand, for the species the owner starred: the
  // pen, the two distances and the layer, then one chunk a species. Called by
  // 04-quality.js at build and by 08-modes.js's loop, through typeof guards.
  // V4.54: a made plant from a distance, pictures of its whole model on cards.
  // Before the kit, because every chunk after the kit is a plant's.
  'scene3d/15ia-handcards.js',
  // V4.84 (F395): how much of the sky gets to each place in a made plant.
  'scene3d/15ib-handdepth.js',
  // V4.86 (F396): how those pictures are taken, and a branch end's and a woody
  // part's (22f, 22k): in one pass, and kept on the graphics card.
  'scene3d/15ic-photograph.js',
  // V4.86 (F396): a made plant's geometry, worked out here or by a thread.
  'scene3d/15id-handgeo.js',
  // V5.32 (F572): one that spreads stands as a patch. Called by 15j-byhand.js at build.
  'scene3d/15ie-patch.js',
  'scene3d/15j-byhand.js',
  'scene3d/15k-crocus.js',
  'scene3d/15l-bergamot.js',
  'scene3d/15m-avens.js',
  'scene3d/15n-fireweed.js',
  'scene3d/15o-aster.js',
  // V4.49: the next five (the anemone, both strawberries, the blazingstar;
  // Lindley's aster is the aster chunk's second kind).
  'scene3d/15p-anemone.js',
  'scene3d/15q-strawberry.js',
  'scene3d/15r-blazingstar.js',
  // V4.50: the last five starred herbs (four flat tops share a chunk).
  'scene3d/15s-flattops.js',
  'scene3d/15t-hyssop.js',
  // V4.51: the daisies (stiff sunflower, blanketflower), field chickweed and
  // evening primrose; the elegant goldenrod is a row of the flat tops' chunk.
  'scene3d/15u-daisies.js',
  'scene3d/15v-chickweed.js',
  'scene3d/15w-primrose.js',
  // V4.52 (F369): bearberry, harebell and the early blue violet (the prairie
  // goldenrod is a row of 15s-flattops.js, the swamp aster of 15o-aster.js).
  'scene3d/15x-bearberry.js',
  'scene3d/15y-harebell.js',
  'scene3d/15z-violet.js',
  // V4.55 (F369): the families that are left, kin together: the grasses, the
  // sedges and rushes, wild blue flax, the sageworts.
  'scene3d/15zb-grasses.js',
  'scene3d/15zc-sedges.js',
  'scene3d/15zd-flax.js',
  'scene3d/15ze-sageworts.js',
  'scene3d/15zf-alumroot.js',
  'scene3d/15zg-alexanders.js',
  'scene3d/15zh-meadowrue.js',
  'scene3d/15zi-solomons.js',
  'scene3d/15zj-raspberry.js',
  // V4.75 (F369): the rose family's small five-petalled herbs, one model: marsh
  // cinquefoil, the avens, silverweed and the two cinquefoils.
  'scene3d/15zk-cinquefoils.js',
  // The blue columbine: violet sepals, spurred petals with cream blades, a gold
  // tuft; leaves cut in three and three again (V4.75, F369).
  'scene3d/15zl-columbine.js',
  // The hooded ladies' tresses: white hooded flowers in three rows winding up a
  // stiff spike, narrow leaves at its foot (V4.75, F369).
  'scene3d/15zm-ladiestresses.js',
  // The ivy-leaved duckweed: chains of pointed fronds joined in threes, a
  // tangle lying on the water (V4.75, F369).
  'scene3d/15zn-duckweed.js',
  // The peas: golden bean, two milk vetches, wild vetch, two peavines, wild
  // licorice, hedysarum and locoweed, one model: a banner, two wings and a keel,
  // feather leaves, and each its own pod (V4.78, F369).
  'scene3d/15zo-peas.js',
  // The prairie thistle: a dome of magenta florets over an urn of spined scales,
  // white-woolly stems, leaves cut to spined lobes and white beneath (V4.79, F369).
  'scene3d/15zp-thistle.js',
  // The strawberry spinach: balls of shining crimson beads up arching stems,
  // triangular toothed leaves on long stalks (V4.79, F369).
  'scene3d/15zq-strawberryspinach.js',
  // The spreading dogbane: red-brown stems forking to flat sprays of hanging
  // leaves, small rolled-back pink bells, long pods in pairs (V4.79, F369).
  'scene3d/15zr-dogbane.js',
  // The bog cranberry: a mat of threads set with small leathery leaves, pink
  // flowers swept back off a gold beak, dark berries on the ground (V4.79, F369).
  'scene3d/15zs-bogcranberry.js',
  // The bunchberry: short stems, each one ring of four or six leaves with veins
  // curving to the tip, a four-bracted white flower, scarlet berries (V4.79, F369).
  'scene3d/15zt-bunchberry.js',
  // The bedstraws: thin square stems with a ring of leaves at every joint, one
  // lying in wheels on the ground, one standing under a pyramid of tiny
  // four-petalled white flowers; fruit in hairy pairs (V4.80, F369).
  'scene3d/15zu-bedstraw.js',
  // The mints: square stems, leaves in crossed pairs and two-lipped flowers in the
  // joints: wild mint, marsh hedge nettle, marsh skullcap and Ledingham's false
  // dragonhead, one model (V4.82, F369).
  'scene3d/15zv-mints.js',
  // Straps in a tuft and smooth stems bent over in a crook, a head of small
  // hanging bells on each that turn up as they go over: the nodding onion
  // (V4.83, F369).
  'scene3d/15zw-onion.js',
  // A vase of tall fronds, each side leaf a toothed strip, out of coils and
  // crooks in spring: the ostrich fern, which has no flowers (V4.83, F369).
  'scene3d/15zx-ostrichfern.js',
  // Loose balls of white flowers, each five petals folded down and five hoods
  // standing, and pods of silk: the oval-leaf milkweed (V4.83, F369).
  'scene3d/15zy-milkweed.js',
  // Arching stems hung with blue bells, pink in bud, over heart-footed leaves
  // at the ground: the tall lungwort (V4.83, F369).
  'scene3d/15zz-lungwort.js',
  // Rings of two-lipped violet flowers one over another on dark red stems, out of
  // a mat of small folded leaves: the slender blue beardtongue (V4.83, F369).
  'scene3d/15zza-beardtongue.js',
  // Leaves in crossed pairs up a colony of stems, and from their feet nodding yellow
  // flowers with ragged petals; bronze as it comes up: the fringed loosestrife
  // (V4.84, F369).
  'scene3d/15zzb-loosestrife.js',
  // Hairy stems over feather leaves, each ending in a narrow yellow spike that turns
  // from its foot up into hanging burs: the roadside agrimony (V4.84, F369).
  'scene3d/15zzc-agrimony.js',
  // Square stems in a patch, saw-toothed leaves in crossed pairs, and strings of green
  // beads that end as one tassel: the stinging nettle (V4.84, F369).
  'scene3d/15zzd-nettle.js',
  // Yellow flowers of five petals round a ring of threads: the marsh marigold, a mound
  // of round leaves whose flowers leave stars of pods, and the prairie buttercup, loose
  // stems of flowers that leave beaded globes (V4.85, F369).
  'scene3d/15zze-buttercups.js',
  // Grasses whose seeds carry a long bristle: needle and thread, whose bristles curl, western
  // porcupine grass, whose are bent and straight, and green needle grass (V4.88, F369).
  'scene3d/15zzf-needlegrasses.js',
  // Grasses that stand apart from a creeping root, each with one stiff spike: western
  // wheatgrass, blue and flat, and the woolly hairy wild rye (V4.88, F369).
  'scene3d/15zzg-wheatgrasses.js',
  // Grasses of loose hanging sprays: the ticklegrass's cloud of hairs, fowl manna grass's
  // strings of beads and the drooping wood-reed (V4.88, F369).
  'scene3d/15zzh-cloudgrasses.js',
  // The sweetgrass's shining open heads and the fringed brome's hanging spikelets (V4.88, F369).
  'scene3d/15zzi-sweetgrass.js',
  // Two grasses of dense narrow heads: the slough grass's stacked green coins and the June
  // grass's silvery plume, which shuts to a straw spike (V4.88, F369).
  'scene3d/15zzj-sloughgrass.js',
  // Sedges whose heads are bottle brushes of blown-up seed sacs: cyperus-like sedge, whose hang,
  // turned sedge, whose beaks bend back, and the beaked sedge's stiff blue stand (V4.88, F369).
  'scene3d/15zzk-bottlesedges.js',
  // The plains muhly's stiff fan of thread heads and the white-grained mountain rice grass's low
  // broad leaves (V4.88, F369).
  'scene3d/15zzl-muhly.js',
  // Small-headed sedges: the golden sedge's orange beads, the meadow sedge's nodding strings and
  // Sartwell's brown cylinders (V4.88, F369).
  'scene3d/15zzm-goldensedge.js',
  // The awned sedge, tall and leafy with long-toothed sacs, and the woolly sedge's felted ones
  // (V4.91, F369).
  'scene3d/15zzn-woollysedges.js',
  // Round green stems with a small brown head: needle spike-rush, a lawn of hairs, creeping
  // spikerush, and the knotted rush's spiky balls (V4.91, F369).
  'scene3d/15zzo-spikerushes.js',
  // Bulrushes: the great one's poles, the three-square's flat-sided stems and the small-fruited
  // one's broad leaves and starry heads (V4.91, F369).
  'scene3d/15zzp-bulrushes.js',
  // Horsetails: jointed stems, their sheaths, brushes and cones, all four from one builder (V4.96, F369).
  'scene3d/15zzq-horsetails.js',
  // Sword leaves in fans, and a head of its own for each: cattail, giant bur-reed, rat root (V4.96, F369).
  'scene3d/15zzr-cattails.js',
  // White flowers of three petals over leaves on long stalks: arum-leaved arrowhead, broad-leaved water-plantain (V4.96, F369).
  'scene3d/15zzs-arrowheads.js',
  // Mare's-tail, whorls of soft straps up a red-footed stem; and buckbean's threes and bearded stars (V4.96, F369).
  'scene3d/15zzt-marestail.js',
  'scene3d/15zzu-buckbean.js',
  // What lies on the water: the pond-lily's pads and yellow cups, and the little floating marsh-marigold (V4.96, F369).
  'scene3d/15zzv-pondlilies.js',
  // What grows in it and lies just under the top: milfoil's feathers, the combed pondweed, the bladderwort's yellow lips (V4.96, F369).
  'scene3d/15zzw-underwater.js',
  // Leaves at the root and a bare stalk of flowers: saline shooting star, pink pyrola, round-leaved sundew (V5.01, F369).
  'scene3d/15zzx-rosettes.js',
  // Twinflower, a mat of runners with a forked stalk and two bells (V5.01, F369).
  'scene3d/15zzy-twinflower.js',
  // Blue-eyed grass: flat fans of leaves, flat stems, six-pointed stars (V5.01, F369).
  'scene3d/15zzz-blueeyedgrass.js',
  // The western wood lily's cups and the yellow lady's slipper's pouch (V5.01, F369).
  'scene3d/15zzza-lilies.js',
  // White geranium: cut leaves, white petals veined purple, beaked fruit (V5.01, F369).
  'scene3d/15zzzb-geranium.js',
  // Leaves in threes over the forest floor: red baneberry and wild sarsaparilla (V5.01, F369).
  'scene3d/15zzzc-baneberry.js',
  // Upright and leafy, flowers at the top: northern gentian, yellow owl clover, seneca snakeroot, bastard toadflax (V5.01, F369).
  'scene3d/15zzzd-gentian.js',
  // Wet ground and water: water arum, water smartweed, american brooklime (V5.01, F369).
  'scene3d/15zzze-waterarum.js',
  // Palmate-leaved coltsfoot, whose flowers come before its leaves (V5.01, F369).
  'scene3d/15zzzf-coltsfoot.js',
  // The grasses that stand in the wild landscapes: three fescues, trisetum, two bluegrasses, manna grass, sideoats grama (V5.15, F501).
  'scene3d/15zzzg-wildgrasses.js',
  // The mountain avens: mats of scalloped leaves, a yellow bell or a white star, and feathered heads (V5.15, F501).
  'scene3d/15zzzh-mountainavens.js',
  // Scarlet globemallow: cut grey leaves and short spikes of orange-red cups (V5.15, F501).
  'scene3d/15zzzi-globemallow.js',
  // The Soapweed Yucca: half-globes of narrow blades, cream bells by the stalkful, ribbed pods (V5.19, F402).
  'scene3d/15zzzj-yucca.js',
  // V2.43: click-to-plant in the reference sandboxes, and the QWebChannel
  // the viewer never had. Last on purpose — its pointer handlers must
  // register after 10-inspect.js's so both see the same click.
  'scene3d/16-editing.js',
  // V2.44: the tween registry and the plant / pull / catch animations.
  // 16-editing.js only calls into these at click time, long after every
  // chunk has loaded, so it does not need to load first.
  'scene3d/17-anim.js',
  'scene3d/18-flight.js',   // V2.45: real wingbeats (src/flight_model.py)
  'scene3d/18b-ways.js',    // V5.30 (F569): the way past a house, for whatever flies or runs; called by 07 and 21h through guards
  // V2.46: the roster and labels (the spotlight went in V4.06), split out of 07-wildlife.js when
  // life-size scaling and creature collision took it past its ceiling.
  'scene3d/19-roster.js',
  // V2.46b: the walker's body and his net, split out of 08-modes.js when the
  // held net took it past its ceiling. Nothing here is called from the
  // animation loop — see the load-order note in the file.
  'scene3d/20-walker.js',
  // The walker himself: a man and his recorded movements, out of a file (V4.98,
  // F406; poseWalker, called from walkStep through a typeof guard). After
  // 20-walker.js, whose net he holds.
  'scene3d/20b-gardener.js',
  // V4.98 (F406): a bench to sit on, and the view from his own eyes (benchStep,
  // from walkStep through a typeof guard). After 02e-furniture.js, whose bench it
  // is, and 20b-gardener.js, whose movements sit him down.
  'scene3d/20d-bench.js',
  // V4.14 (F328): the garden answers him, plants leaning and insects lifting
  // (stepBrush, from the loop through a typeof guard). After 05b-grow.js,
  // whose nearestPlanting it uses, and 07-wildlife.js, whose creatures lift.
  'scene3d/20c-brush.js',
  // V2.46d: the procedural creature bodies, split out of 07-wildlife.js when
  // the bird flight attitude took it past its ceiling. Nothing here is called
  // from the animation loop — see 08-modes.js:_loopFault.
  'scene3d/21-critters.js',
  'scene3d/21b-insects.js',   // V5.30 (F173): what an insect is built with
  'scene3d/21c-insectforms.js',   // … bees, wasps and flies
  'scene3d/21d-crawlers.js',      // … beetles, true bugs, ants
  'scene3d/21e-hoppers.js',       // … grasshoppers, dragonflies, lacewings, aphids
  'scene3d/21f-scalewings.js',    // … butterflies, skippers, moths
  // V5.30 (F568): where on a plant an insect may sit, found from the plant's own shape, and
  // what it does there: in, down, from flower to flower, and off. Called from
  // 07-wildlife.js's animateWildlife and 05-flowers.js's still, each typeof-guarded.
  'scene3d/21g-seats.js',
  'scene3d/21h-goings.js',
  // V5.38 (F118): the birds: a sheet of painted feathers to a look, a body in two poses cut
  // from it, and the bill, eyes and legs. After 21b-insects.js, whose pen and sums they use.
  'scene3d/21i-birdplumage.js',
  'scene3d/21j-birdbody.js',
  'scene3d/21k-birds.js',
  // V5.41 (F584): where on its plant a bird sits, and how it comes down there. Called from
  // 07-wildlife.js's animateWildlife and 21h-goings.js's still, each typeof-guarded.
  'scene3d/21l-perches.js',
  // V5.49 (F119): the night's small animals: a mouse, a vole, a shrew and three bats. Built with
  // 21b-insects.js's kit; 07-wildlife.js has them run and fly.
  'scene3d/21m-mammals.js',
  // V2.89: vines on the tree or shrub beside them (F179). Called from
  // buildPlants after the trees and shrubs have noted where they stand.
  'scene3d/22-vines.js',
  // V3.50: a vine's own leafy shoots where its leaves were read (F268).
  'scene3d/22b-vineleaves.js',
  // V4.64 (F369): the leafy end of a tree's or a shrub's branch, at life size:
  // what a species' is like (22c), one built leaf by leaf and how large a crown
  // needs (22d), and its photograph, worn by the crown's cards (22f). Called by
  // 03d-woody.js, 03e-crowns.js and 04-quality.js at build.
  'scene3d/22c-leafrows.js',
  'scene3d/22d-woodysprays.js',
  // V4.65: a conifer's branch end, needles all round its twigs; called by 22c and 22d.
  'scene3d/22g-conifers.js',
  'scene3d/22h-habit.js',
  'scene3d/22f-spraylook.js',
  // V4.63 (F369): a species' own bark, by how thick the wood is and how near the
  // ground. Called by 03d-woody.js and 04-quality.js at build.
  'scene3d/22e-woodybark.js',
  // V4.69 (F369): a woody vine's shoots and stems at life size, in the frame of what
  // it climbs. Called by 22-vines.js at build, through a guard.
  'scene3d/22j-twining.js',
  // V4.57 (F369): a tree's or a shrub's parts made by hand, on the body the
  // layers above grow: the layer (the model table, where a part sits, the
  // part near the eye and its picture beyond). Called by 04-quality.js at
  // build and by 08-modes.js's loop, through guards. Every chunk between it
  // and 23-pond.js is a family's and registers a model.
  // The list of a month's parts, in columns, and what two months have the same (V4.95, F404).
  'scene3d/22kb-partlist.js',
  'scene3d/22k-woodyparts.js',
  'scene3d/22m-cherries.js',   // the chokecherry's raceme, blossom to dried fruit
  'scene3d/22n-willows.js',    // V4.59: the pussy willow's catkin twig, silver bud to seed head, male and female
  'scene3d/22p-roses.js',      // V4.66: the shrubby cinquefoil's round yellow flower and its winter cups, and the roses with their hips
  'scene3d/22q-plates.js',     // V4.66: the red osier dogwood's flat cluster and its white berries, and the viburnums' with their ring of false flowers
  'scene3d/22r-honeysuckles.js',  // V4.68: bells and tubes in the leaf axils and the berries they leave: the snowberries, the bracted honeysuckle
  'scene3d/22v-oleasters.js',  // V4.68: small flowers and close-set fruit at the nodes of a scurfy twig: the silverberry, the canada buffaloberry
  'scene3d/22t-cones.js',      // V4.65: the conifers' cones and berries
  'scene3d/22w-climbers.js',   // V4.69: the twining honeysuckle's dish of trumpets and berries, and the blue clematis's nodding flower and its silver seed head
  'scene3d/22x-catkins.js',    // V4.71: the birches', alders', hazel's and aspen's hanging catkins, cones and beaked nuts
  'scene3d/22y-currants.js',   // V4.72: the currants' strings of small flowers and then of berries, and the gooseberry's bells
  'scene3d/22z-heaths.js',     // V4.73: Labrador Tea's heads of white flowers, its capsules and buds, and the blueberry's bells and berries
  'scene3d/22za-elmoak.js',    // V5.02: the American Elm's flowers and round green seeds, the Bur Oak's catkins and fringed acorns
  'scene3d/22zb-sagebrush.js', // V5.16: the Silver Sagebrush's wands of yellow heads, brown and standing all winter
  'scene3d/22zc-maples.js',    // V5.17: the Manitoba and the Douglas Maple's flowers and winged keys, a male's and a female's on trees of their own
  'scene3d/22zd-woodland.js',  // V5.18: the Thimbleberry's, the Fragrant Sumac's and the Creeping Oregon Grape's flowers and fruit
  'scene3d/22ze-mountain.js',  // V5.18: the Western Mountain Ash's domes and berries, the Alder-leaved Buckthorn's stars and berries, the Birch-leaved Spirea's flat heads, the False Box's small red flowers
  'scene3d/22zf-drybrush.js',  // V5.19: the Rabbitbrush's and the Broomweed's flat tops of small heads, and the Winterfat's wands of cotton
  'scene3d/22zg-linden.js',  // V5.39: the Littleleaf Linden's pale bracts, its stars in July and its nutlets
  'scene3d/22zh-lilac.js',  // V5.46: the Japanese Tree Lilac's paired plumes, cream and then honey, and its pods, split like beaks all winter
  'scene3d/22zi-buckeye.js',  // V5.46: the Ohio Buckeye's upright candles in May and June, and its warty tan balls
  // V2.90: the pond (F175) — floating leaves on a pond's water, submerged
  // plants showing what reaches the surface, broad leaves on stalks.
  'scene3d/23-pond.js',
  // V3.67b: the water plants by their own parts (F268): feathery shoots and
  // threads on the water, flowering stalks out of it, duckweed chains, a
  // buckbean's leaflets, a water-plantain's panicle, a calla's spathe.
  'scene3d/23b-pondforms.js',
  'scene3d/24-succulents.js',   // V2.93: cacti, yucca and roseroot (F177)
  // V3.39: what a card says, its links and the trail back (F255). After
  // 16-editing.js, whose bridge Plant one calls, and after 10-inspect.js,
  // whose showCard draws through it.
  'scene3d/25-cards.js',
  // V3.43: the frame-rate readout (Ctrl+Shift+F). It wraps the render call
  // only while it is showing, and nothing calls into it.
  'scene3d/26-perf.js',
  // V3.44: the named viewpoints (from the street, the house, above) and the
  // moment in words (F261). 08-modes.js, where the camera presets live, was
  // at its ceiling; its two callers in earlier chunks are typeof-guarded.
  'scene3d/27-views.js',
  // V3.84 (F267): detail from the frame rate; it wraps permaSetScene (last).
  'scene3d/28-adapt.js',
  // V4.06 (F321): In this garden, the drawer of the month's plants and
  // animals, and the lights on the ground round a kind's plants. After
  // 25-cards.js, whose cards it opens; 29-camera.js stays the last.
  'scene3d/28b-garden.js',
  // V4.08 (F322): a month you can open, on a card and in the drawer's year.
  // After 28b-garden.js, whose drawer it opens; 25-cards.js draws its strip
  // (seasonBar) only when a card opens, long after load.
  'scene3d/28c-months.js',
  // V4.13 (F329): the field journal, the Walk door's 📓. After 28b-garden.js,
  // whose drawer it closes and whose showGarden it wraps.
  'scene3d/28d-journal.js',
  // V4.15 (F330): the rain moment, Look's 🌧. Its stepRain is called from the
  // render loop (08-modes.js), typeof-guarded; it wraps permaSetScene.
  'scene3d/28e-rain.js',
  // V5.43 (F284): the player in the picture, while the years or the seasons are played through,
  // and one moment melting into the next. Both wrap permaSetScene; 28h-quick.js asks the second in
  // each frame. The first stops Esc before 29-camera.js reads it, and after 10-inspect.js has.
  'scene3d/28ea-play.js',
  'scene3d/28eb-melt.js',
  // V4.37 (F377): the mode's instructions fold to a chip in the corner. After
  // 06-fly.js and 08-modes.js, whose hint it watches and whose state the
  // chip reads.
  'scene3d/28f-hint-fold.js',
  // V4.86 (F396): what a scene is made of, made before the scene is: in threads,
  // and a few ms of each frame. Asks 04-quality.js, 03d-woody.js, 15j-byhand.js
  // and 22k-woodyparts.js what a scene needs. Its steps are called by 28h-quick.js.
  'scene3d/28g-ahead.js',
  'scene3d/28ga-links.js',
  // V4.86 (F396): and the squares its ground is drawn with (02g-ground.js).
  'scene3d/28gb-aheadground.js',
  // V4.86 (F396): and its trees and shrubs, grown by a thread (03d-woody.js, 03e-crowns.js).
  'scene3d/28gc-aheadwoody.js',
  // V4.86 (F396): what a change of scene need not do, and when it does the
  // rest. After every chunk that wraps permaSetScene, which it wraps too: what
  // it skips they must not hear of. Its step is called from the render loop.
  'scene3d/28h-quick.js',
  // V4.88 (F397): a month put together beside the one that stands, a few ms to a
  // frame, and swapped in. 28h-quick.js and the render loop ask it, behind guards.
  'scene3d/28i-stands.js',
  // V4.88 (F397): a scene fetched from the app's own server instead of sent as a
  // script. 28g-ahead.js and 28h-quick.js hand it the notes of where one lies.
  'scene3d/28j-named.js',
  // V4.88 (F397): a month that a slider left is kept as it stood, and those next to
  // it are put together while nobody asks. The four before this one ask it; and it
  // sets what every cache may keep, so it comes after them all.
  'scene3d/28k-kept.js',
  // V4.90 (F398): a change of Detail is made beside the picture that stands, as a
  // month is. It wraps permaSetQuality, and asks the five before it.
  'scene3d/28l-detail.js',
  // V4.90 (F398): the whole plants that the eye comes near are grown by the threads.
  // 15j-byhand.js and 22k-woodyparts.js ask it from the loop, typeof-guarded.
  'scene3d/28m-near.js',
  // V4.93 (F401): a yard that is opened shows its plants as they are made.
  // 28g-ahead.js and 28h-quick.js call it, and nothing of a scene is offered before
  // the page has loaded.
  'scene3d/28n-waves.js',
  // V4.95 (F404): a month or a year stands as soon as its ground, its bodies and its plants are
  // there, and its pictures are put on as they come.
  'scene3d/28o-late.js',
  // One flower sharp and the garden behind it soft, in Fly (V5.45, F366): asked `typeof`-guarded by the loop
  // (08-modes.js) and by what a slow computer gives up (28-adapt.js).
  'scene3d/28p-soft.js',
  // V5.38 (F583): the animals of a month that are like none made before are made between the
  // frames. 07-wildlife.js and 28h-quick.js call it, and the loop asks nothing of the second before
  // this one is there.
  'scene3d/28p-animals.js',
  // V3.99 (F309): the camera moves instead of cutting, R for Reset view and
  // Space to pause the Flyover. Its callers in earlier chunks are typeof-
  // guarded, and only a person's click asks it for a move, long after load.
  'scene3d/29-camera.js',
];
// Those a background thread runs too (../scene3d_thread.js): bark, the ground, the trees and
// shrubs, the made plants with the shrubs' parts, and a bird's feathers. They are arithmetic, and touch no page.
window.SCENE3D_THREAD = window.SCENE3D_CHUNKS.filter((name, i, all) => {
  const at = (n) => all.findIndex((f) => f.endsWith(n)), from = (a, b) => i >= at(a) && i < at(b);
  const one = (...names) => names.some((n) => i === at(n));
  return one('/01b-surface.js') || from('/02f-bark.js', '/02m-things.js') || one('/02o-wildground.js', '/02q-house.js', '/02v-wildsquares.js', '/02x-horizon.js', '/03-herbs.js') || one('/03c-leafy.js', '/03d-woody.js', '/03e-crowns.js')
    || one('/15ia-handcards.js', '/15ib-handdepth.js', '/15id-handgeo.js') || from('/15j-byhand.js', '/16-editing.js')
    || one('/21b-insects.js', '/21i-birdplumage.js', '/21j-birdbody.js') || one('/22c-leafrows.js', '/22d-woodysprays.js', '/22g-conifers.js', '/22h-habit.js', '/22e-woodybark.js')
    || from('/22k-woodyparts.js', '/23-pond.js') || one('/28gc-aheadwoody.js');
});
// How many: half of what the machine has and one more, for the page and the graphics card's own
// work want some, and no more than three where there is little memory. And one of them, told what to load.
window.SCENE3D_THREADS = (function (cores, gb) {
  return Math.max(1, Math.min(gb >= 8 ? 6 : 3, cores - 1, Math.floor(cores / 2) + 1));
})(navigator.hardwareConcurrency || 4, navigator.deviceMemory || 4);
window.sceneThread = function () {
  const w = new Worker('scene3d_thread.js');
  w.postMessage({ files: window.SCENE3D_THREAD, three: new URL('vendor/three/three.core.js', document.baseURI).href });
  return w;
};
// The app's window asks for them in its address (src/map3d_widget.py), and they load
// beside the page: by the time it has a yard to make they have been ready a while.
// Elsewhere they start when something is first made ahead (scene3d/28g-ahead.js).
window.SCENE3D_STARTED = [];
if (/[?&]threads=1\b/.test(location.search) && typeof Worker === 'function') {
  try { while (window.SCENE3D_STARTED.length < window.SCENE3D_THREADS) window.SCENE3D_STARTED.push(window.sceneThread()); } catch (e) { /* then without */ }
}
