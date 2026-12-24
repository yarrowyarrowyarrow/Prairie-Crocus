// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//

(function () {
  const G = globalThis.handGrass;

  // A scale in the round (a glume, a floret's lemma): from `o` along `d`, its
  // back to `n`. `a` is half its width, `b` how far its back stands out, `us`
  // its corners across, each -1 to 1 of `arc` radians round to either side;
  // `rows` [along, how wide] between its foot and its point; `out` how far its
  // point bends away from its back's side. paint(k, u): its colour.
  function husk(B, o, d, n, len, a, b, arc, us, rows, paint, out) {
    const P = B.pig, at = P.pos.length / 3, s = _hdUnit(_hdCross(n, d)), m = us.length;
    const mid = (k) => _hdAdd(o, _hdAdd(_hdMul(d, len * k), _hdMul(n, (out || 0) * len * k * k)));
    _hdVert(P, o, paint(0, 0), 9, 0);
    for (const [k, w] of rows) {
      const c = mid(k);
      for (const u of us) _hdVert(P, _hdAdd(c, _hdAdd(_hdMul(s, Math.sin(u * arc) * a * w), _hdMul(n, Math.cos(u * arc) * b * w))), paint(k, u), 9, 0);
    }
    _hdVert(P, mid(1), paint(1, 0), 9, 0);
    for (let j = 0; j < m - 1; j++) {
      P.idx.push(at, at + 1 + j, at + 2 + j);
      for (let r = 0; r < rows.length - 1; r++) {
        const l = at + 1 + r * m + j, u = l + m;
        P.idx.push(l, u, l + 1, l + 1, u, u + 1);
      }
      const l = at + 1 + (rows.length - 1) * m + j;
      P.idx.push(l, at + 1 + rows.length * m, l + 1);
    }
  }

  // What a part's fresh colour has come to: its own ripe one by the tone the
  // season has reached (its edges stay pale and its veins dark, where the one
  // straw for all of `aged` drew a head cut out of card), greyer in winter.
  function ripen(fresh, ripe) {
    const c = handMix(fresh, ripe, G.S.tone);
    return G.S.dry ? handMix(c, G.colours().dry, 0.45) : c;
  }

  // The frame a spike of two ranks is built on: `n` joints along `line`, each
  // with where it is, the way on, the way out to its own side (left and right
  // by turns) and the way across. It is carried along the line, so that a
  // spike that leans over does not turn its ranks half way, and wound `twist`
  // radians from its foot to its tip.
  function ranks(line, n, face, twist) {
    const out = [];
    let side = null;
    for (let j = 0; j < n; j++) {
      const k = j / n, p = handAlong(line, k);
      if (!side) side = _hdTurn(_hdPerp(p.dir), p.dir, face);
      side = _hdUnit(_hdSub(side, _hdMul(p.dir, _hdDot(side, p.dir))));
      const w = _hdTurn(side, p.dir, twist * k), r = j % 2 ? _hdMul(w, -1) : w;
      out.push({ k: k, at: p.at, d: p.dir, r: r, w: _hdCross(p.dir, r) });
    }
    return out;
  }

  // An anther hung out of a floret at `at`: a thread out along `out`, and the
  // anther from its end, straight down, as two narrow blades that cross.
  function stamen(B, at, out, len, wid, rgb, rnd) {
    const c = handLit(rgb, 0.5), w = _hdUnit([out[0] + 0.7 * (rnd() - 0.5), out[1] - 0.25 - 0.5 * rnd(), out[2] + 0.7 * (rnd() - 0.5)]), e = _hdAdd(at, _hdMul(w, 0.0008 + 0.0008 * rnd()));
    handSliver(B.pig, e, _hdMul(w, -1), _hdPerp(w), _hdLen(_hdSub(e, at)), 0.0002, 0, c, c);
    const d = _hdUnit([0.7 * (rnd() - 0.5), -1, 0.7 * (rnd() - 0.5)]), s = _hdTurn(_hdPerp(d), d, rnd() * 3.1416);
    for (const q of [s, _hdCross(s, d)]) handKite(B.pig, _hdSub(e, _hdMul(d, len * 0.12)), d, q, len, wid, 0.35, c, c);
  }

  // ── Western Wheatgrass ──
  function flat(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.78 + 0.42 * rnd()) * (0.5 + 0.5 * S.grow);
    const lean = _hdUnit(_hdAdd(q.dir, _hdMul(handDir(az + (rnd() - 0.5) * 2, 0), 0.05 + 0.16 * rnd() * S.nod)));
    const sp = handPath(q.at, q.dir, lean, len, B.n(7, 2), 1.3);
    // The light plant casts the shadow: its spike is a thin tube as thick as the spike, where a flat ribbon threw a black bar.
    if (!B.whole()) { handTube(B.pig, sp, (k) => 0.0031 * (1 - 0.55 * k * k), 4, handLit(G.aged(C.h0), 0.35), 1); return; }
    const joints = Math.max(5, Math.round(len / (T.joint * (0.88 + 0.24 * rnd())))), axis = [];
    const green = ripen(C.h0, C.r0), pale = ripen(C.h1, C.r1), edge = ripen(C.h2, C.r2), top = ripen(C.top, C.r1), tip = ripen(C.tip, C.rt), pad = handMix(C.pad, ripen(C.pad, C.r0), S.tone), vein = ripen(handMix(C.h0, C.h2, 0.62), C.rn);
    const fr = ranks(sp, joints, rnd() * 6.283, (rnd() - 0.5) * 1.6);
    fr.forEach((f, j) => {
      const last = j === joints - 1;
      axis.push(_hdAdd(f.at, _hdMul(f.r, 0.0004)));
      // One spikelet: `t` the way it points, `v` across it (its florets go left and right along that), `u` its outer side.
      const off = last ? 0 : 0.1 + 0.19 * S.open + 0.12 * (rnd() - 0.5), t = _hdUnit(_hdAdd(_hdMul(f.d, Math.cos(off)), _hdMul(f.r, Math.sin(off))));
      const v = _hdTurn(_hdUnit(_hdSub(f.w, _hdMul(t, _hdDot(f.w, t)))), t, (rnd() - 0.5) * 1.3), u = _hdCross(v, t);
      const L = T.seed * (0.86 + 0.22 * rnd()) * (0.8 + 0.2 * Math.sin(3.1416 * Math.min(1, 0.2 + f.k))), o = _hdAdd(f.at, last ? _hdMul(f.d, -0.0016) : _hdMul(f.r, 0.0006));
      const own = 0.9 + 0.2 * rnd(), n = 5, fan = 0.7 + 0.35 * S.open;
      let shade = own;
      const paint = (x, e) => {
        // Darker low down, where it comes out from under the scales below it: that is what parts one scale from the next.
        const a = Math.abs(e), low = x > 0.05 && x < 0.4, c = x < 0.05 ? pad : a > 0.95 ? edge : handMix(a > 0.5 ? green : pale, top, x > 0.9 ? 0.7 : 0.5 * x);
        return handLit(_hdMul(c, shade * (low ? (a > 0.95 ? 0.92 : a > 0.5 ? 0.66 : 0.8) : 1)), 0.35);
      };
      // A scale with its purple-brown point and a pale nerve down each flank.
      const scale = (at, d, back, l, a, b, arc, us, rows, out, nerved) => {
        husk(B, at, d, back, l, a, b, arc, us, rows, paint, out);
        const mid = (k) => _hdAdd(at, _hdAdd(_hdMul(d, l * k), _hdMul(back, out * l * k * k)));
        handSliver(B.pig, mid(0.94), _hdUnit(_hdAdd(d, _hdMul(back, 2.4 * out))), u, 0.0019, 0.0003, 0, handLit(handMix(top, tip, 0.55), 0.3), handLit(tip, 0.3));
        const nerve = handLit(_hdMul(vein, shade), 0.35), k = rows[0][0], w = rows[0][1], s = _hdUnit(_hdCross(back, d)), th = 0.44 * arc, h = Math.cos(0.42 * arc) * 1.06;
        for (const g of nerved ? [-1, 1] : []) {
          const p = _hdAdd(mid(k * 0.7), _hdAdd(_hdMul(s, g * Math.sin(th) * a * w * h), _hdMul(back, Math.cos(th) * b * w * h))), e = _hdAdd(mid(0.86), _hdAdd(_hdMul(s, g * 0.2 * a), _hdMul(back, 0.32 * b)));
          const t = _hdSub(e, p), m = _hdLen(t);
          handSliver(B.pig, p, _hdMul(t, 1 / m), _hdUnit(_hdSub(_hdMul(s, Math.cos(th)), _hdMul(back, g * Math.sin(th)))), m, 0.00016, 0, nerve, nerve);
        }
      };
      for (const g of [-1, 1]) {
        shade = own * (0.96 + 0.1 * rnd());
        scale(_hdAdd(o, _hdAdd(_hdMul(v, g * 0.00055), _hdMul(t, -0.0004))), _hdUnit(_hdAdd(t, _hdMul(v, g * 0.055 * fan))), _hdUnit(_hdAdd(_hdMul(v, g), _hdMul(u, 0.45))), L * (0.56 + 0.1 * rnd()), 0.0008, 0.00085, 1.35, [-1, -0.8, 0.8, 1], [[0.2, 0.95], [0.64, 0.8]], 0.035, false);
      }
      for (let i = 0; i < n; i++) {
        const g = i % 2 ? 1 : -1, x = i / (n - 1), at = _hdAdd(_hdAdd(o, _hdMul(t, L * (0.045 + 0.35 * x))), _hdMul(v, g * 0.0002));
        shade = own * (0.94 + 0.12 * rnd());
        scale(at, _hdUnit(_hdAdd(t, _hdMul(v, g * (0.1 - 0.075 * x * x + 0.03 * (rnd() - 0.5)) * fan))), _hdUnit(_hdAdd(_hdMul(v, g), _hdMul(u, 0.12))), L * (0.62 - 0.02 * x) * (0.95 + 0.1 * rnd()),
              0.0011 - 0.0002 * x, 0.0009 - 0.0001 * x, 1.7, [-1, -0.84, 0, 0.84, 1], [[0.25, 0.95], [0.62, 0.8 - 0.1 * x]], 0.05 * (1 - x), true);
      }
      for (const g of [-1, 1]) {
        if (rnd() < 0.26 * S.anth) stamen(B, _hdAdd(_hdAdd(o, _hdMul(t, L * (0.42 + 0.3 * rnd()))), _hdMul(v, g * 0.001)), _hdMul(v, g), 0.0033, 0.0007, C.anther, rnd);
      }
    });
    axis.unshift(q.at);
    const strap = handLit(ripen(C.axis, C.r1), 0.2);
    handTube(B.pig, axis, (k) => 0.00064 - 0.00026 * k, 4, () => strap);
  }

  const KINDS = {
    'pascopyrum smithii': {
      green: '#86a3a0', head: flat, foot: 0.4, apart: 1, spread: 0.42, tall: [0.76, 0.24], culms: [22, 20, 6], thick: 0.0012,
      blade: { n: 8, far: 6, len: 0.17, most: 0.3, wid: 0.005, lean: 0.8, arch: 0.3, cols: 2, fat: 1.6 },
      stem: { n: 4, to: 0.62, len: 0.17, out: 0.55, uneven: 0.08, sheath: 0.13, wrap: 1.3, knee: 1.6 }, shoots: 25, thatch: 8, spike: 0.105, over: 1, fling: 0.15,
      joint: 0.0065, seed: 0.0195,
      col: { culm: '#a4bfaa', sheath: '#8aa79a', joint: '#6f7f58', h0: '#93bd8f', h1: '#cbe3bb', h2: '#f4fbe9', top: '#dcecab', tip: '#6e4640', pad: '#bcd694', axis: '#a8cbac',
             low: '#a08a72', seed: '#d9bf90', dry: '#c4b48e', anther: '#e8dc7c', r0: '#b8925f', r1: '#e4c898', r2: '#faecca', rn: '#8e6058', rt: '#74503e' },
      say: { skin: 'glaucous' } },
  };
  HAND_MODELS['pascopyrum smithii'] = G.model('pascopyrum smithii', KINDS['pascopyrum smithii']);
})();
