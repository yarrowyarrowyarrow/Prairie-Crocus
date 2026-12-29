// html/scene3d/02x-horizon.js — what is past a wild landscape's own stand (V5.14, F500).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// A walk is twenty-six metres of a community, and round it was a flat table to a line: no wood
// ends like that, and no prairie is a table. So past where a person may walk the land rises and
// falls as such country does, and more trees of the forms its own have stand on it, in groves
// where they stand in groves, out into the haze.
//
//   landRise(sc)             (x, y) -> how far the land out there is over the walk's, metres
//   horizonWants(sc)         the squares its trees are in (28gb-aheadground.js)
//   buildHorizon(group, sc)  the land and its trees, after buildWildSward (02w-wildwalk.js)
//
// It is a backdrop. None of it is within the fence, none is counted or named or can be pressed,
// and no kind of tree is meant by a picture of one (P9); how high the land comes and how its trees
// stand are stated estimates. From outside no tree of it is ever between the eye and the stand:
// only those beyond are drawn (`far`, 02h-groundlook.js). None at Stylised, and none round a yard,
// whose own neighbours are known.
//
// A tree is photographed as a hedge's shoot is (02g-ground.js): a few to a square, built of limbs
// and leaves and lit by which way each faces. The building is arithmetic alone, for a thread.

// `rise`: how high the land comes to and how long one swell of it is, in metres, from FAR_FLAT out. `trees`, `needles`: the
// squares. `groves`: how many, how wide (m) and how many trees to a hundred square metres; `out`: from how far to how far.
// `scrub`: low thickets between them, how many and how many bushes to one, and `low` where all of it gathers in the hollows.
// `thick`: a wood all round instead, a tree to so many square metres near and far. `along`: those that follow the water.
const FAR_FLAT = [44, 105];
// Grass that stands goes on up the first of the slopes, fewer and larger: `most` by Detail, out to `to` metres.
const FAR_GRASS = { most: [0, 1500, 2600], to: 84, big: 2.1 };
const HORIZON = {
  parkland: { rise: [3.2, 62], trees: 'far_aspen', groves: [15, 9, 7.5], out: [56, 116], scrub: [70, 5] },
  mixedgrass: { rise: [4.6, 78], trees: 'far_scrub', out: [50, 118], scrub: [46, 7], low: true },
  foothills: { rise: [14, 70], trees: 'far_aspen', groves: [11, 8, 7.5], out: [58, 122], low: true, scrub: [90, 7] },
  forest: { rise: [2.4, 60], trees: 'far_mixed', needles: 'far_spruce', thick: [17, 34], out: [35, 92], needled: 0.52 },
  streamside: { rise: [8, 60], trees: 'far_poplar', along: [4, 17], out: [43, 124], each: 1.9, scrub: [34, 5] },
  sedge_meadow: { rise: [2, 80], trees: 'far_willow', groves: [20, 6, 9], out: [48, 112], scrub: [40, 4] },
  mountain: { rise: [34, 74], needles: 'far_pine', thick: [22, 44], out: [38, 124], needled: 1 },
};
// Eight to a square, each cell twice as high as wide.
const _FAR = (trees, more) => Object.assign({ make: 'far', laid: true, alone: true, size: 1.0, cols: 4, rows: 2, px: 1024, deep: 0.22, through: 0.42, trees }, more);
const _FAR_OF = {
  far_aspen: ['aspen', 'aspen', 'aspen', 'poplar', 'aspen', 'aspen', 'brush', 'brush'],
  far_mixed: ['aspen', 'birch', 'aspen', 'poplar', 'birch', 'aspen', 'brush', 'willow'],
  far_poplar: ['poplar', 'poplar', 'poplar', 'poplar', 'willow', 'willow', 'brush', 'brush'],
  far_scrub: ['brush', 'brush', 'brush', 'brush', 'brush', 'brush', 'brush', 'brush'],
  far_willow: ['willow', 'willow', 'willow', 'willow', 'brush', 'willow', 'brush', 'brush'],
};
for (const k in _FAR_OF) { GROUND_OF[k] = _FAR(_FAR_OF[k]); GROUND_OF[k + '_bare'] = _FAR(_FAR_OF[k], { bare: true, through: 0.35 }); }
GROUND_OF.far_spruce = _FAR(['spruce', 'spruce', 'spruce', 'spruce', 'spruce', 'spruce', 'spruce', 'spruce'], { through: 0.25 });
GROUND_OF.far_pine = _FAR(['pine', 'spruce', 'pine', 'fir', 'spruce', 'pine', 'fir', 'pine'], { through: 0.25 });

// Each form, in shares of its own height: `fills` how much of its cell that is; `tall` in metres, least and most; `half` how wide its
// crown is to one side; `clear` where that begins; `peak` where up the crown it is widest. A leaf stands for a few of them.
const FAR_TREES = {
  aspen: { tall: [11, 18], half: 0.185, clear: 0.4, peak: 0.5, limbs: 32, up: 0.62, clumps: 4, leaves: 62, leaf: 0.0047, long: 1, stem: 0.0085, bark: '#c4c1ae', scar: '#3a372f', twig: '#7d7668', tones: ['#758f43', '#849d4e', '#67823b', '#90a857', '#718c46'] },
  poplar: { tall: [15, 22], half: 0.216, clear: 0.2, peak: 0.46, limbs: 40, up: 0.5, clumps: 4, full: 1.25, leaves: 74, leaf: 0.005, long: 1.25, stem: 0.0135, bark: '#8f887a', twig: '#6f675b', tones: ['#5a7a3c', '#678746', '#4d6c34', '#73914e', '#587742'] },
  birch: { tall: [10, 16], half: 0.2, clear: 0.24, peak: 0.42, limbs: 34, up: 0.55, clumps: 4, leaves: 62, leaf: 0.0043, long: 1.2, droop: 0.05, stem: 0.008, bark: '#ded9cb', scar: '#38332d', twig: '#5d473d', tones: ['#64863c', '#739449', '#577834', '#7f9f54'] },
  willow: { tall: [2.6, 5.5], fills: 0.52, half: 0.4, clear: 0.02, bushy: 28, clumps: 5, leaves: 52, leaf: 0.0095, long: 2.4, stem: 0.008, bark: '#7d6c52', twig: '#94703f', tones: ['#7f9460', '#8fa371', '#6f8552', '#9aab80', '#778f5c'] },
  brush: { tall: [1.0, 2.4], fills: 0.36, half: 0.56, clear: 0.01, bushy: 32, clumps: 5, leaves: 46, leaf: 0.0122, long: 1.4, stem: 0.008, bark: '#6d5c4c', twig: '#785c4c', tones: ['#56733c', '#648047', '#4a6533', '#718b50', '#5b7a4a'] },
  spruce: { tall: [9, 19], half: 0.165, clear: 0.02, whorls: 40, sprays: 7, spray: 0.0165, sag: 0.32, taper: 0.88, stem: 0.009, bark: '#6a5a4b', tones: ['#33483a', '#3d5342', '#2b3e33', '#475d49', '#364d44'] },
  fir: { tall: [12, 18], half: 0.17, clear: 0.07, whorls: 34, sprays: 7, spray: 0.0185, sag: 0.42, taper: 0.8, stem: 0.0105, bark: '#5d4e42', tones: ['#374a32', '#425739', '#2d3f2a', '#4c6240'] },
  pine: { tall: [13, 19], half: 0.13, clear: 0.46, whorls: 22, sprays: 7, spray: 0.0135, sag: -0.42, taper: 0.6, stem: 0.0085, bark: '#8a6f58', tones: ['#4a5b34', '#56693d', '#3e4e2c', '#637648'] },
};

// ── the pieces ──────────────────────────────────────────────────────────────

// A few leaves together, or a spray of needles: one flat piece about `q`, facing `m`, `len` along `d` and `half` to either side.
function _fzPiece(P, q, d, m, len, half, col, light) {
  const s = _upUnit(_upCross(m, d)), i = P.at(q[0] - d[0] * len, q[1] - d[1] * len, q[2] - d[2] * len, m[0], m[1], m[2], col, light * 0.94, 0, 0);
  P.at(q[0] + s[0] * half, q[1] + s[1] * half, q[2] + s[2] * half, m[0] + s[0] * 0.3, m[1] + s[1] * 0.3, m[2] + s[2] * 0.3, col, light, 0.5, 1);
  P.at(q[0] + d[0] * len, q[1] + d[1] * len, q[2] + d[2] * len, m[0], m[1], m[2], col, light * 1.08, 1, 0);
  P.at(q[0] - s[0] * half, q[1] - s[1] * half, q[2] - s[2] * half, m[0] - s[0] * 0.3, m[1] - s[1] * 0.3, m[2] - s[2] * 0.3, col, light, 0.5, -1);
  P.tri(i, i + 1, i + 2); P.tri(i, i + 2, i + 3);
}
// A stem through `pts`, each [x, y, z, half its width there], round to the light.
function _fzStem(P, pts, col, light) {
  let was = -1;
  pts.forEach(([x, y, z, w], k) => {
    const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, sx = (b[1] - a[1]) / l, sy = -(b[0] - a[0]) / l;
    const i = P.at(x - sx * w, y - sy * w, z, -sx, -sy, 0.45, col, light * 0.9, 0, -1); P.at(x, y, z + w, 0, 0, 1, col, light, 0, 0); P.at(x + sx * w, y + sy * w, z, sx, sy, 0.45, col, light * 0.9, 0, 1);
    if (was >= 0) for (const j of [0, 1]) { P.tri(was + j, was + j + 1, i + j); P.tri(was + j + 1, i + j + 1, i + j); }
    was = i;
  });
}
const _fzBall = (rng) => { const u = 2 * rng() - 1, a = rng() * 6.283, r = Math.sqrt(1 - u * u); return [r * Math.cos(a), u, r * Math.sin(a)]; };
// How wide a crown is `t` of the way up it, a share of its widest.
const _fzOutline = (t, peak) => Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(Math.min(1, 0.06 + 0.93 * t), Math.log(0.5) / Math.log(0.06 + 0.93 * peak)))), 0.72);

// One tree of `of`'s form, `H` high from (x, y), `z` its middle's depth. `bare`: with its leaves down.
function _fzTree(P, of, x, y, z, H, rng, bare) {
  const tones = of.tones.map(_gdRgb), bark = _gdRgb(of.bark), lean = (rng() - 0.5) * 0.05, bow = (rng() - 0.5) * 0.03, at = (t) => x + H * (lean * t + bow * Math.sin(t * 5)), half = of.half * H * (0.86 + 0.16 * rng()), pick = () => tones[Math.floor(rng() * tones.length)];
  const top = of.bushy ? 0 : of.whorls ? 1 : 0.95;
  P.grain = [0, 0, 0.3];
  if (top) _fzStem(P, Array.from({ length: 9 }, (_, k) => { const t = k / 8 * top; return [at(t), y + t * H, z, of.stem * H * (k ? 1 - 0.82 * t : 1.35)]; }), bark, 1);
  if (of.scar) for (let k = 0; k < 26; k++) {        // where a limb fell, and what is black about its foot
    const t = 0.02 + (of.clear + 0.3) * Math.pow(rng(), 1.3), w = of.stem * H * (1 - 0.8 * t), l = (0.3 + 0.7 * rng()) * w, x0 = at(t) + (rng() - 0.5) * 2 * (w - l * 0.6), h = H * (0.0012 + 0.0026 * rng()), c = _gdRgb(of.scar);
    const i = P.at(x0 - l, y + t * H - h, z + w * 1.02, 0, 0, 1, c, 1, 0, 0); P.at(x0 + l, y + t * H - h, z + w * 1.02, 0, 0, 1, c, 1, 0, 0); P.at(x0 + l, y + t * H + h, z + w * 1.02, 0, 0, 1, c, 1.1, 0, 0); P.at(x0 - l, y + t * H + h, z + w * 1.02, 0, 0, 1, c, 1.1, 0, 0);
    P.tri(i, i + 1, i + 2); P.tri(i, i + 2, i + 3);
  }
  if (of.whorls) return _fzNeedles(P, of, at, y, z, H, half, tones, bark, rng);
  const limbs = of.bushy || of.limbs, twig = _gdRgb(of.twig), cy = y + H * (of.clear + (1 - of.clear) * 0.48);
  for (let i = 0; i < limbs; i++) {
    let foot, tip;
    if (of.bushy) {        // many stems out of one root, each to its own place on a dome
      const up = Math.pow((i + rng()) / limbs, 0.8), a = i * 2.4 + rng() * 0.7, out = half * Math.sqrt(1 - Math.pow(up, 2.2)) * (0.8 + 0.3 * rng());
      foot = [x + (rng() - 0.5) * half * 0.5, y, z]; tip = [x + Math.cos(a) * out, y + H * (0.1 + 0.86 * up) * (0.86 + 0.18 * rng()), z + Math.sin(a) * out * 0.42];
    } else {
      const t = (i + rng()) / limbs, h = of.clear + (0.97 - of.clear) * t, a = i * 2.4 + rng() * 0.9, out = half * _fzOutline(t, of.peak) * (0.62 + 0.5 * rng()), rise = out * of.up * (0.6 + 0.8 * rng()) * (bare ? 1.75 : 1), from = Math.max(of.clear * 0.85, h - rise / H);
      foot = [at(from), y + H * from, z]; tip = [at(h) + Math.cos(a) * out, y + H * h + rise * 0.1, z + Math.sin(a) * out];
    }
    const sweep = bare && !of.bushy ? 0.14 : 0.08, mid = [(foot[0] + tip[0]) / 2 + (tip[0] - foot[0]) * sweep, (foot[1] + tip[1]) / 2 - (tip[1] - foot[1]) * sweep, (foot[2] + tip[2]) / 2], w = of.stem * H * (of.bushy ? 0.55 : bare ? 0.2 : 0.34);
    P.grain = [0, 0, 0.3]; _fzStem(P, [[...foot, w], [...mid, w * 0.7], [...tip, w * 0.3]], bare ? twig : bark, 0.86);
    const on = (s) => (s < 0.5 ? [0, 1, 2].map((k) => foot[k] + (mid[k] - foot[k]) * 2 * s) : [0, 1, 2].map((k) => mid[k] + (tip[k] - mid[k]) * (2 * s - 1)));
    if (bare) {
      for (let k = 0; k < (of.bushy ? 9 : 17); k++) {        // what is left of a crown is its twigs, which reach up
        const q = on(0.3 + 0.7 * rng()), d = _upUnit([(tip[0] - foot[0]) + (rng() - 0.5) * half * 1.7, Math.abs(tip[1] - foot[1]) * 0.6 + half * (0.35 + 0.6 * rng()) - (of.droop ? half * 0.5 * rng() : 0), (rng() - 0.5) * half]), len = half * (of.bushy ? 0.24 + 0.3 * rng() : 0.16 + 0.26 * rng()), e = _upAdd(q, d, len);
        _upTwig(P, q, e, w * (of.bushy ? 0.2 : 0.26), twig, 0.95);
        for (let j = 0; j < 4; j++) { const r = _upAdd(q, d, len * (0.3 + 0.7 * rng())), g = _upUnit([d[0] + (rng() - 0.5) * 1.6, d[1] + (rng() - 0.3) * 0.9, 0]); _upTwig(P, r, _upAdd(r, g, len * (0.25 + 0.4 * rng())), w * (of.bushy ? 0.13 : 0.17), twig, 1.05); }
      }
      continue;
    }
    for (let k = 0; k < of.clumps; k++) {
      const c = on(1 - 0.24 * k * (0.7 + 0.6 * rng())), r = half * (of.bushy ? 0.2 : 0.26) * (of.full || 1) * (0.75 + 0.55 * rng()), own = pick(), shade = 0.9 + 0.2 * rng();
      for (let j = 0; j < of.leaves; j++) {
        const b = _fzBall(rng), f = r * Math.cbrt(rng()), q = [c[0] + b[0] * f * 1.15, c[1] + b[1] * f * 0.8 - (of.droop || 0) * H * rng() * rng(), c[2] + b[2] * f];
        if (q[1] < y) continue;
        const out = _upUnit([q[0] - x, (q[1] - cy) * 0.8 + 0.25 * half, q[2] - z + 0.2 * half]), w3 = _fzBall(rng), m = _upUnit([out[0] * 0.8 + b[0] * 0.4 + w3[0] * 0.55, out[1] * 0.8 + b[1] * 0.4 + w3[1] * 0.55 + 0.15, out[2] * 0.8 + b[2] * 0.4 + w3[2] * 0.55 + 0.12]);
        const d = _upUnit(_upCross(m, _fzBall(rng))), len = of.leaf * H * (0.7 + 0.6 * rng());
        _fzPiece(P, q, d, m, len * Math.sqrt(of.long), len / Math.sqrt(of.long), rng() < 0.75 ? own : pick(), shade * (0.84 + 0.3 * rng()) * (0.92 + 0.14 * (q[1] - y) / H));
      }
    }
  }
}
// A needled one: rings of boughs, long at the foot and short at the top, that sag (a spruce's) or reach up (a pine's).
function _fzNeedles(P, of, at, y, z, H, half, tones, bark, rng) {
  for (let i = 0; i < of.whorls; i++) {
    const t = of.clear + (0.985 - of.clear) * Math.pow((i + 0.7 * rng()) / of.whorls, 0.94), u = (t - of.clear) / (1 - of.clear), reach = half * (of.sag < 0 ? _fzOutline(u, 0.34) : Math.pow(1 - u, of.taper)) + 0.006 * H, many = 5 + Math.round(reach / half * (of.sag < 0 ? 4 : 9)), turn = rng() * 6.283;
    for (let k = 0; k < many; k++) {
      const a = turn + (k + 0.6 * rng()) / many * 6.283, l = reach * (0.72 + 0.42 * rng()), c = Math.cos(a), s = Math.sin(a), tone = tones[Math.floor(rng() * tones.length)], light = 0.86 + 0.26 * rng();
      const on = (q) => [at(t) + c * l * q, y + t * H - of.sag * l * q * (1.25 - 0.5 * q), z + s * l * q];
      if (of.sag < 0) { P.grain = [0, 0, 0.3]; _upTwig(P, on(0), on(0.9), of.stem * H * 0.2, bark, 0.9); }
      for (let j = 0; j < of.sprays; j++) {
        const q = (j + 0.5 + 0.5 * (rng() - 0.5)) / of.sprays, near = of.sag < 0 ? 0.5 + 0.5 * q : 0.12 + 0.88 * q, p = on(near), side = (j % 2 ? 1 : -1) * (1 - 0.75 * near) * l * 0.42 * rng(), big = of.spray * H * (of.sag < 0 ? 1 : 1.12 - 0.35 * near) * (0.75 + 0.5 * rng());
        const d = _upUnit([c + (rng() - 0.5) * 0.9, of.sag < 0 ? 0.35 + 0.6 * rng() : -0.42 + 0.45 * near + 0.3 * (rng() - 0.5), s + (rng() - 0.5) * 0.9]), w = _fzBall(rng), m = _upUnit([c * 0.6 + w[0] * 0.5, 0.75 + w[1] * 0.4, s * 0.6 + w[2] * 0.5 + 0.2]);
        P.grain = [0, 0, 0.6]; for (let e = 0; e < (of.sag < 0 ? 7 : 2); e++) _fzPiece(P, [p[0] - s * side + (e ? (rng() - 0.5) * big * (of.sag < 0 ? 2.2 : 1) : 0), p[1] + (e ? (rng() - (of.sag < 0 ? 0.35 : 0.6)) * big * (of.sag < 0 ? 1.7 : 0.7) : 0), p[2] + c * side], e ? _upUnit([d[0] + (rng() - 0.5) * 1.1, d[1] + (rng() - 0.5) * 0.8, d[2]]) : d, m, big, big * (of.sag < 0 ? 0.24 : 0.36), tone, light * (0.86 + 0.2 * near + 0.1 * rng()));
      }
    }
  }
}
Object.assign(GROUND_MAKE, {
  far: (P, of, rng) => {
    const cw = of.size / of.cols, ch = of.size / of.rows, H = ch * (1 - 2 * SWARD_GAP), room = cw * 0.5 - SWARD_GAP * ch;
    of.trees.forEach((form, i) => {
      const its = FAR_TREES[form], h = H * (its.fills || 1), fits = Object.assign({}, its, { half: Math.min(its.half, room / h) });
      _fzTree(P, fits, (i % of.cols + 0.5) * cw, Math.floor(i / of.cols) * ch + SWARD_GAP * ch, of.deep / 2, h, rng, of.bare);
    });
  },
});

// ── the land ────────────────────────────────────────────────────────────────

// How far the land is over the walk's own at (x, y): nought where a person walks, and along water, which runs in its lowest part.
function landRise(sc) {
  const row = HORIZON[openGround(sc)]; if (!row || !row.rise) return () => 0;
  const b = sc.bounds, cx = (b.min_x + b.max_x) / 2, cy = (b.min_y + b.max_y) / 2, [most, long] = row.rise, slow = groundWave(91, 16), quick = groundWave(92, 16), runs = (sc.surfaces || []).filter((s) => s.kind === 'water' && s.ring && s.ring.length > 40).map((s) => s.ring), ease = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
  return (x, y) => {
    let k = ease((Math.hypot(x - cx, y - cy) - FAR_FLAT[0]) / (FAR_FLAT[1] - FAR_FLAT[0])); if (!k) return 0;
    for (const ring of runs) { let d = 1e9; for (let i = 0; i < ring.length; i += 2) d = Math.min(d, Math.hypot(ring[i][0] - x, ring[i][1] - y)); k *= ease((d - 5) / 36); }
    return most * k * Math.min(1, Math.max(0, 0.12 + 1.5 * (0.68 * slow(x / long / 4, y / long / 4) + 0.32 * quick((x + 0.5 * y) / long / 1.9, (y - 0.5 * x) / long / 1.9) - 0.26)));
  };
}
// The land itself, in rings: under the walk's own ground wherever it is no higher than that.
function _hzLand(sc, rise) {
  const b = sc.bounds, cx = (b.min_x + b.max_x) / 2, cy = (b.min_y + b.max_y) / 2, rs = []; for (let r = FAR_FLAT[0]; r < 215; r *= 1.065) rs.push(r);
  const n = 128, pos = new Float32Array(rs.length * (n + 1) * 3), uv = new Float32Array(rs.length * (n + 1) * 2), ix = [];
  rs.forEach((r, j) => { for (let i = 0; i <= n; i++) { const a = (i % n) / n * 6.28319, x = cx + r * Math.cos(a), y = cy + r * Math.sin(a), k = j * (n + 1) + i; pos.set([x, rise(x, y) - 0.06, -y], k * 3); uv.set([x / 7, y / 7], k * 2); if (j && i < n) ix.push(k, k + 1, k - n - 1, k + 1, k - n, k - n - 1); } });
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(ix); geo.computeVertexNormals();
  return geo;
}

// ── and its trees ───────────────────────────────────────────────────────────

// Where each stands: [x, y, how tall (m), which of `needles` or `trees`, which picture, its tone].
function _hzTrees(sc, kind) {
  const row = HORIZON[kind], b = sc.bounds, cx = (b.min_x + b.max_x) / 2, cy = (b.min_y + b.max_y) / 2, rng = mulberry32(0x71a3 + kind.length * 131), out = [], rise = landRise(sc), wet = (sc.surfaces || []).filter((s) => s.kind === 'water' && s.ring && s.ring.length > 2).map((s) => inRingOf(s.ring)), few = QUALITY > 1 ? 1 : 0.7;
  const cells = (name) => { const by = {}; (name ? GROUND_OF[name].trees : []).forEach((t, i) => (by[t] = by[t] || []).push(i)); return by; }, leafy = cells(row.trees), needled = cells(row.needles), woods = (by) => Object.values(by).flat(), low = (t) => FAR_TREES[t].fills;
  const put = (x, y, set, cell, share, big) => {
    if (Math.max(Math.abs(x - cx) - (b.max_x - b.min_x) / 2, Math.abs(y - cy) - (b.max_y - b.min_y) / 2) < 4 || wet.some((has) => has(x, y))) return;        // (none within the fence: a circle round a square cuts its corners)
    const form = FAR_TREES[GROUND_OF[set ? row.needles : row.trees].trees[cell]];
    out.push([x, y, (form.tall[0] + (form.tall[1] - form.tall[0]) * share) * (big || 1), set, cell, 0.88 + 0.24 * rng()]);
  };
  const any = (list) => list[Math.floor(rng() * list.length)], tall = woods(Object.fromEntries(Object.entries(leafy).filter(([t]) => !low(t)))), bushes = woods(Object.fromEntries(Object.entries(leafy).filter(([t]) => low(t))));
  // A place at random, or where water gathers the lowest of a few.
  const spot = (i, many, tries) => { let best = null; for (let k = 0; k < tries; k++) { const a = (i + rng()) / many * 6.283, r = row.out[0] + (row.out[1] - row.out[0]) * Math.sqrt(((i * 0.618) % 1) * 0.8 + 0.2 * rng()), x = cx + r * Math.cos(a), y = cy + r * Math.sin(a), h = rise(x, y); if (!best || h < best[2]) best = [x, y, h]; } return best; };
  if (row.groves) {
    const [many, wide, per] = row.groves;
    for (let i = 0; i < many; i++) {
      const best = spot(i, many, row.low ? 5 : 1);
      const R = wide * (0.55 + 0.9 * rng()), long = 0.7 + 0.9 * rng(), way = rng() * 3.1416, all = Math.round(Math.PI * R * R / 100 * per * 1.6), its = tall.length ? tall : bushes, spots = [];
      for (let k = 0; k < all * 4 && spots.length < all; k++) {
        const d = Math.sqrt(rng()), a = rng() * 6.283, u = d * R * long * Math.cos(a), v = d * R / long * Math.sin(a), x = best[0] + u * Math.cos(way) - v * Math.sin(way), y = best[1] + u * Math.sin(way) + v * Math.cos(way);
        if (spots.some(([p, q]) => Math.hypot(p - x, q - y) < (tall.length ? 1.7 : 1.2))) continue;
        spots.push([x, y]); put(x, y, 0, any(its), rng(), 1 - 0.42 * d * d);       // of one root, the oldest in the middle
      }
      if (tall.length && bushes.length) for (let k = 0, n = Math.round(R * 4.5); k < n; k++) { const a = (k + rng()) / n * 6.283, d = 0.82 + 0.34 * rng(), u = d * R * long * Math.cos(a), v = d * R / long * Math.sin(a); put(best[0] + u * Math.cos(way) - v * Math.sin(way), best[1] + u * Math.sin(way) + v * Math.cos(way), 0, any(bushes), rng()); }
    }
  }
  if (row.scrub) for (let i = 0; i < row.scrub[0]; i++) {
    const [x, y] = spot(i, row.scrub[0], row.low ? 3 : 1), n = 1 + Math.floor(row.scrub[1] * 1.6 * rng() * few), wide = 0.8 + 0.7 * Math.sqrt(n), tall_ = 0.35 + 0.5 * rng();
    for (let k = 0; k < n; k++) { const a = rng() * 6.283, d = wide * Math.sqrt(rng()); put(x + 1.5 * d * Math.cos(a), y + d * Math.sin(a), 0, any(bushes), rng(), tall_ * (1 - 0.25 * d / wide)); }
  }
  if (row.thick) for (let r = row.out[0]; r < row.out[1];) {
    const t = (r - row.out[0]) / (row.out[1] - row.out[0]), each = Math.sqrt((row.thick[0] + (row.thick[1] - row.thick[0]) * t) / few), n = Math.round(6.283 * r / each);
    for (let i = 0; i < n; i++) {
      const a = (i + 0.9 * rng()) / n * 6.283, d = r + (rng() - 0.3) * each * 1.3, x = cx + d * Math.cos(a), y = cy + d * Math.sin(a), young = rng() < 0.22 ? 0.45 + 0.3 * rng() : 1;
      if (rng() < row.needled) put(x, y, 1, any(woods(needled)), rng(), young); else put(x, y, 0, any(tall), rng(), young);
      if (bushes.length && t < 0.35 && rng() < 0.75) put(x + (rng() - 0.5) * 4, y + (rng() - 0.5) * 4, 0, any(bushes), rng());
    }
    r += each;
  }
  if (row.along) for (const s of (sc.surfaces || []).filter((q) => q.kind === 'water' && q.ring && q.ring.length > 40)) for (let i = 0; i < s.ring.length; i++) {
    const [ax, ay] = s.ring[i], [bx, by] = s.ring[(i + 1) % s.ring.length], l = Math.hypot(bx - ax, by - ay); if (l < 0.01) continue;
    const nx = (by - ay) / l, ny = -(bx - ax) / l, side = inRingOf(s.ring)((ax + bx) / 2 + nx * 0.2, (ay + by) / 2 + ny * 0.2) ? -1 : 1;
    for (let t = rng() * row.each; t < l; t += row.each * (0.5 + rng()) / few) {
      const off = side * (row.along[0] * 0.5 + (row.along[1] - row.along[0]) * rng() * rng()), x = ax + (bx - ax) * t / l + nx * off, y = ay + (by - ay) * t / l + ny * off, r = Math.hypot(x - cx, y - cy);
      if (r > row.out[0] && r < row.out[1]) { if (Math.abs(off) > 4 && rng() < 0.4) put(x, y, 0, any(tall), rng()); else if (rng() < 0.6) put(x, y, 0, any(bushes), rng()); }
    }
  }
  return out.sort((p, q) => Math.hypot(p[0] - cx, p[1] - cy) - Math.hypot(q[0] - cx, q[1] - cy));        // the nearest first: what they hide is not worked out
}
// Their cards, each facing the walk's middle, a little to one side or the other.
function _hzCards(list, of, rise, cx, cy) {
  const n = list.length, pos = new Float32Array(n * 12), nor = new Float32Array(n * 12), tan = new Float32Array(n * 12), face = new Float32Array(n * 16), col = new Float32Array(n * 12), ix = new Uint32Array(n * 6), cw = of.size / of.cols, ch = of.size / of.rows, rng = mulberry32(977);
  list.forEach(([x, y, tall, , cell, tone], k) => {
    const its = FAR_TREES[of.trees[cell]], fills = its.fills || 1, card = tall / fills / (1 - 0.3 * SWARD_GAP), top = Math.min(1, fills * 1.12), a = Math.atan2(cy - y, cx - x) + (rng() - 0.5) * 0.5, tx = -Math.sin(a), tz = -Math.cos(a), half = card * of.rows / of.cols / 2, turn = k % 2 ? -1 : 1;
    const u0 = (cell % of.cols + 0.5) * cw, v0 = Math.floor(cell / of.cols) * ch, g = rise(x, y) - 0.08, hue = (rng() - 0.5) * 0.12;
    [[0, -1], [0, 1], [1, 1], [1, -1]].forEach(([q, p], c) => {
      const v = k * 4 + c;
      pos.set([x + tx * p * half, g + q * top * card, -y + tz * p * half], v * 3); nor.set([Math.cos(a), 0, -Math.sin(a)], v * 3); tan.set([tx * turn, 0, tz * turn], v * 3); col.set([tone * (1 + hue), tone, tone * (1 - hue)], v * 3);
      face.set([u0 + turn * p * cw * (0.5 - SWARD_GAP * 0.7), v0 + (SWARD_GAP * 0.9 + q * top * (1 - 1.7 * SWARD_GAP)) * ch, q * top * card, 0], v * 4);
    });
    ix.set([k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3], k * 6);
  });
  const geo = new THREE.BufferGeometry();
  for (const [name, of_, m] of [['position', pos, 3], ['normal', nor, 3], ['aTan', tan, 3], ['color', col, 3], ['aFace', face, 4], ['uv', new Float32Array(n * 8), 2]]) geo.setAttribute(name, new THREE.BufferAttribute(of_, m));
  geo.setIndex(new THREE.BufferAttribute(ix, 1));
  return geo;
}
// The grass on the first slopes: as the walk's own stands (wildTufts, 02w-wildwalk.js), thinner and thinner, so that no line is where it ends.
function _hzGrass(sc, kind, of, rise) {
  const row = TUFTS[kind], as = GROUND_OF[of], b = sc.bounds, cx = (b.min_x + b.max_x) / 2, cy = (b.min_y + b.max_y) / 2, rng = mulberry32(0x2e91), wet = (sc.surfaces || []).filter((s) => s.kind === 'water' && s.ring && s.ring.length > 2).map((s) => inRingOf(s.ring)), out = [], patch = groundWave(78, 16);
  for (let i = 0; i < FAR_GRASS.most[QUALITY]; i++) {
    const r = WILD.far - 5 + (FAR_GRASS.to - WILD.far + 5) * Math.pow(rng(), 1.35), a = rng() * 6.283, x = cx + r * Math.cos(a), y = cy + r * Math.sin(a); if (wet.some((has) => has(x, y))) continue;
    const tall = (row.tall[0] + (row.tall[1] - row.tall[0]) * (0.2 + 0.8 * patch(x / 23, y / 23))) * FAR_GRASS.big * (0.7 + 0.5 * rng());
    out.push([x, y, tall, a + 1.5708 + (rng() - 0.5) * 1.6, Math.floor(rng() * as.cols * as.rows), 1, 1, row.deep * 0.8]);
  }
  const geo = tuftCards(out, as, null), pos = geo.attributes.position; out.forEach(([x, y], k) => { const up = rise(x, y) - 0.05; for (let v = k * 4; v < k * 4 + 4; v++) pos.setY(v, pos.getY(v) + up); });
  return { cards: geo, count: out.length };
}
// Few and far between, from above they would be dashes on a hill: they are for an eye no higher than a person's.
for (const kind in HORIZON) if (UPRIGHT_LOOK[kind]) UPRIGHT_LOOK[kind + '_slope'] = Object.assign({}, UPRIGHT_LOOK[kind], { low: [0.12, 0.3] });
UPRIGHT_LOOK.far = { vary: [0, 0, 0], shine: 0, glow: 0.3, face: true, flat: true, fine: true, haze: true, far: true };

// What its leaves are this month, by a tree or a shrub of the walk's own: down or not, and how much of July's green they have.
function _hzYear(sc) {
  const own = (sc.plants || []).filter((p) => !/evergreen/.test(p.foliage_type || '')), p = own.find((q) => q.plant_type === 'tree') || own.find((q) => q.plant_type === 'shrub');
  if (!p) return { bare: seasonLeavesDown(sc.month), tint: [1, 1, 1] };
  const now = bodyColor(p, sc.month).clone(), july = bodyColor(Object.assign({}, p, { season: null }), 7), part = (k) => Math.min(3, Math.max(0.4, now[k] / Math.max(0.01, july[k])));
  return { bare: leafless(p, sc.month), tint: [part('r'), part('g'), part('b')].map((v) => Math.round(v * 50) / 50) };
}
function horizonWants(sc) {
  const row = typeof QUALITY !== 'undefined' && QUALITY > 0 && HORIZON[openGround(sc)]; if (!row) return [];
  return [row.trees && row.trees + (_hzYear(sc).bare ? '_bare' : ''), row.needles].filter(Boolean);
}
// What each of the two is drawn in this month, and the grass on the slopes: asked for once here, so that an opening makes these and no others (28gb-aheadground.js).
function horizonMats(sc) {
  const kind = openGround(sc), row = QUALITY > 0 && HORIZON[kind]; if (!row) return { trees: [], grass: null };
  const year = _hzYear(sc);
  return { trees: [row.trees && row.trees + (year.bare ? '_bare' : ''), row.needles].map((of, i) => of && [of, uprightMat(of, 'far', i || year.bare ? null : year.tint, false)]),
    grass: !seasonSnow(sc.month) && TUFTS[kind] ? uprightMat(tuftsOf(kind, sc.month), kind + '_slope', wildTone(kind, sc.month), false) : null };
}
function buildHorizon(group, sc) {
  const kind = openGround(sc), row = HORIZON[kind], ground = group.children.find((o) => o.name === 'ground');
  if (!row || !QUALITY || !ground || typeof uprightMat !== 'function') return 0;
  const b = sc.bounds, cx = (b.min_x + b.max_x) / 2, cy = (b.min_y + b.max_y) / 2, rise = landRise(sc), mats = horizonMats(sc);
  const land = new THREE.Mesh(lieKept('land|' + kind, () => _hzLand(sc, rise)).clone(), ground.material); land.name = 'horizon:land'; land.renderOrder = ground.renderOrder; group.add(land);
  const stand = lieKept(['far', kind, QUALITY].join('|'), () => { const all = _hzTrees(sc, kind); return [row.trees, row.needles].map((of, i) => { const list = of ? all.filter((t) => t[3] === i) : []; return list.length ? { cards: _hzCards(list, GROUND_OF[of], rise, cx, cy), count: list.length } : null; }); });
  const grass = tuftsOf(kind, sc.month);
  if (mats.grass) { const on = lieKept(['slopes', grass, QUALITY].join('|'), () => _hzGrass(sc, kind, grass, rise)), mesh = new THREE.Mesh(on.cards.clone(), mats.grass); mesh.name = 'horizon:grass'; mesh.receiveShadow = false; mesh.renderOrder = 1; mesh.userData.count = on.count; group.add(mesh); }
  let count = 0;
  mats.trees.forEach((its, i) => {
    if (!stand[i] || !its || !its[1]) return; const [of, mat] = its;
    const mesh = new THREE.Mesh(stand[i].cards.clone(), mat); mesh.name = 'horizon:' + of; mesh.userData.count = stand[i].count; group.add(mesh); count += stand[i].count;
  });
  return count;
}
