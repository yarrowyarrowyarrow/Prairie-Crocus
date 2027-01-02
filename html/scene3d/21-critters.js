// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings, so load ORDER is dependency order. Do not add ES
// `import`/`export` here.

// ── The creature bodies (V2.46d split) ──────────────────────────────────────
//
// Split out of 07-wildlife.js when that file reached its 800-line ceiling for
// the second increment running (the bird flight attitude was the last straw).
// The seam is the one 20-walker.js established: **this file is what an animal
// is made of; 07 is how it behaves.**
//
// Load-order note, which is the property that actually matters after the
// 19-roster.js regression: nothing here is called from the animation loop.
// `rebuildWildlife` reads `_CRITTER_FACTORY` at runtime — when Python pushes a
// wildlife list, long after every chunk has loaded — and guards for it anyway.
//
// An insect's are in 21b-insects.js to 21f-scalewings.js (V5.30), a bird's in
// 21i-birdplumage.js to 21k-birds.js (V5.38) and a bat's and a mouse's in 21m-mammals.js
// (V5.49): this file only asks for one. Everything is reached through the shared global
// scope, as everywhere else in this viewer.

// A bird, built and painted from what Python says of it (src/bird_forms.py; `app.look`).
function makeBirdCritter(app) { return app.look ? makeBird(app) : null; }

// A bat, a mouse, a vole or a shrew, by what Python says of it (src/mammal_forms.py; `app.look`).
function makeMammalCritter(app) { return app.look ? makeMammal(app) : null; }

// An insect, by the form Python names for it (src/insect_forms.py; `app.form`), or the
// plainest of its kind for a scene that names none.
const IN_PLAIN = { bee: 'bee', fly: 'hoverfly', wasp: 'yellowjacket' };
function makeInsect(app) {
  const F = IN_FORMS[app.form] || IN_FORMS[IN_PLAIN[app.kind]];
  return F ? (IN_MAKERS[F.of] || makeWinged)(app, F) : null;
}

const _CRITTER_FACTORY = {
  bee: makeInsect, butterfly: makeInsect, moth: makeInsect, fly: makeInsect, wasp: makeInsect, beetle: makeInsect,
  bug: makeInsect, ant: makeInsect, grasshopper: makeInsect,
  bird: makeBirdCritter, mammal: makeMammalCritter,
};
