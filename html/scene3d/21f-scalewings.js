// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── Butterflies, skippers and moths, built (V5.30, F173) ────────────────────
//
// The body is 21c-insectforms.js's plan (a head, a furred thorax, an abdomen in rings),
// the wings are the four of 06ca-lepwings.js on two plates to a side. How one holds them
// when it sits is the first thing that tells a butterfly from a moth: closed over the back
// or laid open, and slowly moved; a skipper's half open in two planes; a moth's folded
// back over it as a triangle or a roof, or pressed flat to what it sits on. Wings that are
// held and not folded stay on their pivots (`pose`), and restWings moves them. Python says
// how (`app.rest`) where a kind does not sit as its body's kin do.

const IN_POSES = {                       // [one end, the other, how many seconds there and back], up from flat, in radians
  up: [1.52, 1.22, 7.5], flat: [0.1, 0.95, 6], press: [-0.03, -0.03, 1],
};

const _LEP = { of: 'lep', stand: 0.16, head: [0.058, 0.056, 0.05, 0.014, -0.18], eye: [0.032, 0.042, 0.038, 0.044, 0.016, -0.186], feel: ['club', 0.66, 0.0075], tho: [0.07, 0.08, 0.14], waist: [0, 0.045],
  ab: { w: 0.046, h: 0.05, len: 0.62, up: 0, droop: 0.02, line: 'tube', ends: [0.05, 0.2], plates: 7 }, leg: [0.68, 0.0075, 1.1], sips: true,
  fur: { tho: [380, 0.05], head: [60, 0.03], ab: [90, 0.022] }, wing: { fore: [1.3, 0.92], hind: [0.98, 1.04], root: [0.03, 0.055, -0.05], rest: 'up', sweep: 0.03 },
  flap: { base: -1.05, amp: 2.2, speed: 0.028, skew: 0.64, hold: 0.18 } };
const _MOTH = _inLike(_LEP, { stand: 0.15, head: [0.085, 0.08, 0.055, 0, -0.21], eye: [0.036, 0.046, 0.04, 0.07, 0, -0.222], feel: ['thread', 0.58, 0.0075], tho: [0.125, 0.12, 0.17], waist: [0, 0.09],
  ab: { w: 0.095, h: 0.09, len: 0.56, up: -0.01, droop: 0.02, line: 'tube', ends: [0.08, 0.22], plates: 7 }, leg: [0.6, 0.0105, 1.1], sips: false, fur: { tho: [760, 0.06], head: [140, 0.045], ab: [420, 0.035] },
  wing: { fore: [1.02, 0.58], hind: [0.76, 0.68], root: [0.055, 0.07, -0.05], rest: 'delta', sweep: 0.14 }, flap: { base: -0.75, amp: 1.55, speed: 0.055, skew: 0.58, hold: 0.1 } });
Object.assign(IN_FORMS, {
  butterfly: _LEP,
  blue: _inLike(_LEP, { wing: { fore: [1.16, 0.86], hind: [0.9, 0.98] }, fur: { tho: [460, 0.055], head: [80, 0.035], ab: [200, 0.03] } }),
  swallowtail: _inLike(_LEP, { wing: { fore: [1.42, 0.98], hind: [1.0, 1.5] } }),
  skipper: _inLike(_LEP, { stand: 0.17, head: [0.1, 0.085, 0.06, 0.006, -0.215], eye: [0.042, 0.05, 0.046, 0.082, 0.004, -0.222], feel: ['hook', 0.5, 0.009], tho: [0.115, 0.115, 0.17], waist: [0, 0.07],
    ab: { w: 0.08, h: 0.08, len: 0.55, line: 'tube' }, leg: [0.7, 0.0095, 1.1], fur: { tho: [700, 0.055], head: [130, 0.04], ab: [300, 0.03] }, wing: { fore: [0.96, 0.68], hind: [0.74, 0.7], root: [0.05, 0.07, -0.05], rest: 'jet' } }),
  // ── moths: `geometer` slight and broad-winged, `micro` a few millimetres, its wings wrapped round it, `plume` a T of a moth
  moth: _MOTH,
  geometer: _inLike(_MOTH, { head: [0.062, 0.058, 0.045, 0.004, -0.17], eye: [0.03, 0.036, 0.032, 0.05, 0.004, -0.176], tho: [0.075, 0.075, 0.135], ab: { w: 0.05, h: 0.05, len: 0.62 }, leg: [0.72, 0.008, 1.1], fur: { tho: [360, 0.045], head: [60, 0.03], ab: [120, 0.02] },
    wing: { fore: [1.34, 0.84], hind: [1.08, 0.9], root: [0.035, 0.05, -0.04], rest: 'press', sweep: 0.22 } }),
  silkmoth: _inLike(_MOTH, { stand: 0.195, feel: ['feather', 0.34, 0.01], head: [0.085, 0.08, 0.05, -0.01, -0.2], tho: [0.16, 0.15, 0.2], waist: [0, 0.14], ab: { w: 0.135, h: 0.13, len: 0.52 }, leg: [0.6, 0.016, 1], fur: { tho: [1100, 0.085], head: [200, 0.06], ab: [700, 0.05] },
    wing: { fore: [1.72, 1.12], hind: [1.3, 1.18], root: [0.07, 0.08, -0.06], rest: 'flat', sweep: 0.02 } }),
  hawkmoth: _inLike(_MOTH, { stand: 0.16, head: [0.09, 0.085, 0.07, 0.004, -0.24], eye: [0.042, 0.052, 0.048, 0.072, 0.004, -0.25], feel: ['horn', 0.3, 0.013], tho: [0.125, 0.125, 0.2], ab: { w: 0.105, h: 0.1, len: 0.58, up: 0, line: [[0, 1], [0.4, 0.94], [0.75, 0.62], [1, 0.2]], ends: [0.06, 0.06] }, leg: [0.6, 0.012, 1],
    fur: { tho: [900, 0.045], head: [160, 0.035], ab: [420, 0.024] }, wing: { fore: [0.98, 0.5], hind: [0.58, 0.5], root: [0.07, 0.08, -0.06], rest: 'delta', sweep: 0.12 }, flap: { base: -0.5, amp: 1.3, speed: 0.07, hold: 0.1 } }),
  clearhawk: _inLike(_MOTH, { stand: 0.16, head: [0.1, 0.09, 0.07, 0, -0.24], eye: [0.046, 0.056, 0.05, 0.076, 0, -0.25], feel: ['horn', 0.36, 0.014], tho: [0.15, 0.145, 0.21], waist: [0, 0.14], ab: { w: 0.135, h: 0.12, len: 0.54, up: -0.005, line: [[0, 0.92], [0.4, 1], [0.75, 0.86], [1, 0.6]], ends: [0.1, 0.12] }, leg: [0.5, 0.012, 1],
    fur: { tho: [1300, 0.06], head: [220, 0.045], ab: [900, 0.045] }, tail: null, wing: { fore: [0.9, 0.44], hind: [0.52, 0.4], root: [0.08, 0.09, -0.06], rest: 'delta', sweep: 0.12 }, flap: { base: -0.35, amp: 1.1, speed: 0.08, hold: 0.1 } }),
  clearwing: _inLike(_MOTH, { stand: 0.17, head: [0.078, 0.07, 0.05, 0, -0.2], eye: [0.036, 0.044, 0.04, 0.056, 0, -0.208], feel: ['horn', 0.42, 0.011], tho: [0.085, 0.085, 0.16], waist: [0, 0.055], ab: { w: 0.066, h: 0.066, len: 0.6, up: 0.002, line: [[0, 0.8], [0.3, 1], [0.8, 0.9], [1, 0.8]], ends: [0.08, 0.1] }, leg: [0.85, 0.011, 1.2],
    fur: { tho: [90, 0.025], head: [30, 0.02], ab: [60, 0.03] }, wing: { fore: [0.84, 0.3], hind: [0.66, 0.36], root: [0.05, 0.07, -0.05], rest: 'side', sweep: 0.2 }, flap: { base: -0.1, amp: 0.9, speed: 0.09 } }),
  micro: _inLike(_MOTH, { stand: 0.13, head: [0.07, 0.065, 0.05, 0, -0.2], eye: [0.03, 0.036, 0.032, 0.056, 0, -0.206], feel: ['thread', 0.72, 0.0065], tho: [0.08, 0.08, 0.16], ab: { w: 0.062, h: 0.06, len: 0.56 }, fur: { tho: [160, 0.035], head: [60, 0.03], ab: null }, wing: { fore: [1.02, 0.44], hind: [0.84, 0.4], root: [0.04, 0.06, -0.05], rest: 'wrap', sweep: 0.2 } }),
  longhornmoth: _inLike(_MOTH, { stand: 0.14, head: [0.07, 0.065, 0.05, 0, -0.2], eye: [0.034, 0.04, 0.036, 0.05, 0.004, -0.206], feel: ['thread', 2.3, 0.0045], tho: [0.08, 0.08, 0.16], ab: { w: 0.06, h: 0.06, len: 0.52 }, fur: { tho: [160, 0.035], head: [120, 0.05], ab: null }, wing: { fore: [1.0, 0.42], hind: [0.8, 0.4], root: [0.04, 0.06, -0.05], rest: 'wrap', sweep: 0.2 } }),
  plume: _inLike(_MOTH, { stand: 0.2, head: [0.05, 0.05, 0.045, 0, -0.19], eye: [0.024, 0.03, 0.028, 0.04, 0, -0.196], feel: ['thread', 0.5, 0.006], tho: [0.055, 0.055, 0.14], ab: { w: 0.032, h: 0.032, len: 0.7 }, leg: [1, 0.0075, 1.5], fur: { tho: [70, 0.02], head: null, ab: null }, wing: { fore: [1.05, 0.2], hind: [0.84, 0.2], root: [0.03, 0.04, -0.06], rest: 'tee', sweep: 0.1 } }),
});

// Feelers: a butterfly's ends in a club, a skipper's in a bent one, and a silk moth's is a feather.
IN_FEEL.club = (P, s, [x, y, z], k, r, col, end) => {
  const a = [x + s * k * 0.5, y + k * 0.42, z - k * 0.72], b = [a[0] + s * k * 0.05, a[1] + k * 0.035, a[2] - k * 0.085];
  inLimb(P, [[x, y, z], [x + s * k * 0.14, y + k * 0.18, z - k * 0.24], a], [r, r * 0.85, r * 0.9], 4, col);
  inLimb(P, [[a[0] - s * k * 0.03, a[1] - k * 0.025, a[2] + k * 0.05], a, b, [b[0] + s * 0.004, b[1] + 0.002, b[2] - 0.008]], [r * 0.9, r * 2.1, r * 2.4, r * 0.8], 5, end);
};
IN_FEEL.hook = (P, s, [x, y, z], k, r, col, end) => {
  const o = s * 0.04, a = [x + o + s * k * 0.62, y + k * 0.34, z - k * 0.56];
  inLimb(P, [[x + o, y, z], [x + o + s * k * 0.26, y + k * 0.18, z - k * 0.24], a], [r, r * 0.9, r], 4, col);
  inLimb(P, [[a[0] - s * k * 0.05, a[1] - k * 0.03, a[2] + k * 0.05], a, [a[0] + s * k * 0.1, a[1] + k * 0.05, a[2] - k * 0.1], [a[0] + s * k * 0.19, a[1] + k * 0.05, a[2] - k * 0.07]], [r, r * 1.9, r * 1.7, r * 0.5], 5, end);
};
IN_FEEL.feather = (P, s, [x, y, z], k, r, col, end) => {
  const line = [[x, y, z], [x + s * k * 0.3, y + k * 0.2, z - k * 0.4], [x + s * k * 0.72, y + k * 0.24, z - k * 0.72]];
  inLimb(P, line, [r, r * 0.8, r * 0.4], 4, col);
  for (let i = 1; i < 15; i++) {                                              // its comb, a sliver to either side
    const u = i / 15, [a, b, t] = u < 0.5 ? [line[0], line[1], u * 2] : [line[1], line[2], u * 2 - 1], p = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], w = k * 0.27 * Math.sin(Math.PI * Math.pow(u, 0.8));
    for (const d of [-1, 1]) {
      const from = P.pos.length / 3, q = [p[0] + s * d * w * 0.72, p[1] + w * 0.1, p[2] + d * w * 0.5 - w * 0.5];
      for (const v of [[p[0], p[1], p[2] - 0.009], [p[0], p[1], p[2] + 0.009], q]) _inPut(P, v, [0, 1, 0], end, IN_MATT);
      P.idx.push(from, from + 1, from + 2, from + 1, from, from + 2);
    }
  }
};

// A lepidopteran's body where nothing is said of it: in the colours of its wings, and a moth in fur.
function _lepBody(app) {
  const moth = app.kind === 'moth', fore = app.fore || (moth ? '#b8a274' : '#e6912f'), edge = app.edge || (moth ? '#5c4a30' : '#2a1c10');
  const skin = moth ? lepMix(fore, edge, 0.4) : lepMix(edge, '#5c564e', 0.2), hair = moth ? lepMix(fore, edge, 0.14) : lepMix(lepMix(edge, '#8a8074', 0.35), fore, 0.22);
  const legs = moth ? lepMix(fore, edge, 0.55) : lepMix('#3a2e26', fore, 0.12);
  return Object.assign({ body: skin, thorax: skin, abdomen: moth ? lepMix(app.hind || fore, edge, 0.28) : skin, hair: hair, hairab: moth ? lepMix(app.hind || fore, edge, 0.12) : hair, hairhead: hair, legs: legs, feel: moth ? lepMix(fore, edge, 0.6) : '#2a211b', feelend: moth ? lepMix(fore, edge, 0.5) : '#3a2a1e', eyes: moth ? '#2e2018' : '#33241a', shine: 'matt' }, app.look);
}

function inScaleWings(F, L, g, air, rest, app) {
  const W = Object.assign({}, F.wing, app.rest && { rest: app.rest }), S = F.stand, [rx, ry, rz] = W.root, sheet = lepSheet(app), wings = [], F4 = [0, 0, 0.5, 0.5], H4 = [0.5, 0, 1, 0.5], [fl, fw] = W.fore, [hl, hw] = W.hind;
  for (const s of [-1, 1]) {
    const Q = inWingPen(), pivot = new THREE.Group();
    pivot.position.set(rx * s, S + ry, rz);
    inWing(Q, s, { root: [0, 0, 0.1], len: hl, wid: hw, yaw: W.sweep * 0.5, cup: 0.035, sag: 0.02, hinge: 0.2, box: H4 });
    inWing(Q, s, { root: [0, 0.007, 0], len: fl, wid: fw, yaw: W.sweep, cup: 0.05, sag: 0.02, hinge: 0.62, box: F4 });
    const wing = inWingMesh(Q, sheet);
    wing.userData.blur = 0.75;
    pivot.add(wing); g.add(pivot);
    wings.push({ pivot: pivot, sign: s });
  }
  g.userData.pose = IN_POSES[W.rest] || null;
  if (!g.userData.pose) {
    const Q = inWingPen(), back = S + F.ab.h + 0.02, [brow, hem] = lepHems(app.wing_shape, app.kind === 'moth');
    for (const s of [-1, 1]) {
      const over = s > 0 ? 0.008 : 0, root = [rx * 0.8, S + ry + over, rz];
      if (W.rest === 'jet') {                 // a skipper's: the hind pair flat, the fore pair half up
        inWing(Q, s, { root: [rx, S + ry - 0.01, rz + 0.1], len: hl, wid: hw, yaw: 0.42, rise: 0.16, cup: 0.02, hinge: 0.2, box: H4 });
        inWing(Q, s, { root: [rx * 0.7, S + ry + 0.01, rz], len: fl, wid: fw, yaw: 0.62, rise: 0.85, cup: 0.02, hinge: 0.62, box: F4 });
      } else if (W.rest === 'side') {         // a clearwing's, a wasp's pose
        inWing(Q, s, { root: [rx, S + ry - 0.01, rz + 0.07], len: hl, wid: hw, yaw: 1.02, roll: 0.15, rise: -0.05, cup: 0.02, hinge: 0.2, box: H4 });
        inWing(Q, s, { root: root, len: fl, wid: fw, yaw: 1.16, roll: 0.3, rise: -0.05, cup: 0.02, hinge: 0.62, box: F4 });
      } else if (W.rest === 'tee') {          // a plume moth's, straight out and rolled up thin
        inWing(Q, s, { root: root, len: fl, wid: fw * 0.5, yaw: 0.06, rise: 0.05, cup: 0, hinge: 0.5, box: F4 });
      } else if (F.feel[0] === 'horn') {      // a hawk moth's, swept back to either side of it
        inWing(Q, s, { root: root, len: fl, wid: fw, yaw: 0.98, roll: 0.2, rise: -0.07, cup: 0.015, sag: 0.04, hinge: 0.62, box: F4 });
      } else {                                // laid back with the hind edges together along its back, and the hind pair under them: near flat (`delta`), a roof down to what it sits on, or drawn in about it (`wrap`)
        const [narrow, sag, up, fall] = W.rest === 'wrap' ? [0.7, 0.1, 0.035, 0.03] : [1, 0.04, 0.02, 0.06], wide = fw * narrow, top = back + over + up + sag * wide;
        const roll = Math.min(W.rest === 'delta' ? 0.26 : 1, inRoof(top - fall * 0.7 - sag * wide * 0.8 - S - F.ab.up, F.ab.w + 0.02, F.ab.h + 0.005, top - fall - 0.02 - 2 * sag * wide, (hem - brow) * wide));
        inWing(Q, s, { root: [0.03, top, rz], len: fl, wid: wide, yaw: 1.69, roll: roll, rise: -fall / fl, cup: 0, sag: sag, hinge: hem, box: F4 });
      }
    }
    const fold = inWingMesh(Q, sheet, 'fold');
    g.add(fold); rest.push(fold);
  }
  if (F.sips) {                               // the tongue it drinks with, let down
    const P = inPen(), z = F.head[4] - F.head[2];
    inLimb(P, [[0, S - 0.02, z], [0, S - 0.045, z - 0.06], [0, 0.03, z - 0.05], [0, 0.006, z - 0.02]], [0.007, 0.006, 0.005, 0.004], 4, inRgb('#241a14'));
    const sip = inMesh(P, 'tongue'); g.add(sip); rest.push(sip);
  }
  return wings;
}
function makeLep(app, F) { return makeWinged(Object.assign({}, app, { look: _lepBody(app) }), F, inScaleWings); }

// Wings that are held while it sits: closed or open, and slowly moved between the two. (`share`: how much
// of the way there from where they are, for one that has just come down; all of it where nothing is said.)
function restWings(o, t, phase, share) {
  const p = o.userData.pose;
  if (!p) return;
  const w = p[0] + (p[1] - p[0]) * Math.pow(0.5 - 0.5 * Math.cos((t / 1000 / p[2] + (phase || 0)) * Math.PI * 2), 2);
  for (const { pivot, sign } of o.userData.wings) pivot.rotation.z += (sign * w - pivot.rotation.z) * (share == null ? 1 : share);
}
IN_MAKERS.lep = makeLep;
Object.assign(IN_PLAIN, { butterfly: 'butterfly', moth: 'moth' });
