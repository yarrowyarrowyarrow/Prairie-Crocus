// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Western wheatgrass and hairy wild rye, made by hand (V4.88) ──────────────
//
// Two stiff blue-green grasses. Their stems stand apart on creeping roots, so they have a body of their own here (`colony`)
// and not the shared kit's bunch (`handGrass`, 15zb-grasses.js), whose slender wheatgrass (`braid`) is their near kin: a tight
// tuft with a thread of a head, which neither may be taken for. The owner has reviewed neither. The numbers are iNaturalist
// photo ids; what no photograph settles is called an estimate.
//
//   * **Western wheatgrass** (*Pascopyrum smithii*): 21 stems with a spike and 38 leafy shoots among them (75151056: 24 spikes in
//     half a metre; 623939519: some 35 blades over 15 by 10 cm of ground). A blade is stiff, 5 mm wide and 10 to 20 cm long, its
//     upper face eight or more pale waxy ribs with a dark furrow between (623939519); it clasps the stem by two purple-red claws
//     a millimetre long (153103467).
//     The spike (512731357, 152692735, 398512516): upright, flat, 8 to 13 cm, one spikelet to a joint, left and right by turns,
//     on a zigzag blue-green strap. A spikelet is two narrow glumes and five or six florets whose points stand free one above
//     another like a stair, each with a pale edge and a purple-brown tip. Yellow anthers in June; ripe, cream straw (742623729,
//     340414593) on culms that are still half green (75151056).
//   * **Northern wheat grass** (*Elymus lanceolatus*; V5.15, F501): the western one's slighter kin of dry hills: powder-blue blades 3 to 4 mm wide,
//     folded, on thin stems that stand apart out of bare ground (466711052, 83486859, 417174087). Its spikelets are shorter (16 mm) and lie closer to the
//     axis, their scales grey-green and mauve under a fine down, with a wide pale edge (152530007). Purple-red claws it has none.
//   * **Hairy wild rye** (*Leymus innovatus*): 15 thin bare stems well clear of the leaves (739449889), which are narrower
//     (3 to 5 mm) and rolled. The spike, 7 to 11 cm by 10 to 14 mm with its hair on, has two spikelets of four florets at each
//     joint, 6 mm apart (345423854: 21 points to be counted down one edge). What it is known by is the hair (739449933): white,
//     1.3 to 1.8 mm, standing off every scale's back and thickest at its edges, so that a face is frosted and an edge has a
//     halo. Green-cream with a rose blush and red-violet points (163954125), anthers of 5 to 6 mm hung out in pairs (96291529); ripe,
//     mauve-tan and woolly yet (688238357, 688238376); a grey straw over the snow (444991896, 345423854).
//
// Estimates: how many leafy shoots either has; how many blades have turned to straw by August; the wheatgrass in winter.
//
(function () {
  const G = globalThis.handGrass;

  // A scale in the round (a glume, a floret's lemma): from `o` along `d`, its
  // back to `n`. `a` is half its width, `b` how far its back stands out, `us`
  // its corners across, each -1 to 1 of `arc` radians round to either side;
  // `rows` [along, how wide] between its foot and its point; `out` how far its
  // point bends away from its back's side. paint(k, u): its colour. `open`: no point at its foot, which is out of sight.
  function husk(B, o, d, n, len, a, b, arc, us, rows, paint, out, open) {
    const P = B.pig, at = P.pos.length / 3 - (open ? 1 : 0), s = _hdUnit(_hdCross(n, d)), m = us.length;
    const mid = (k) => _hdAdd(o, _hdAdd(_hdMul(d, len * k), _hdMul(n, (out || 0) * len * k * k)));
    if (!open) _hdVert(P, o, paint(0, 0), 9, 0);
    for (const [k, w] of rows) {
      const c = mid(k);
      for (const u of us) _hdVert(P, _hdAdd(c, _hdAdd(_hdMul(s, Math.sin(u * arc) * a * w), _hdMul(n, Math.cos(u * arc) * b * w))), paint(k, u), 9, 0);
    }
    _hdVert(P, mid(1), paint(1, 0), 9, 0);
    for (let j = 0; j < m - 1; j++) {
      if (!open) P.idx.push(at, at + 1 + j, at + 2 + j);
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
    return G.S.dry ? handMix(c, G.colours().dry, G.T.bleach || 0.45) : c;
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
      const off = last ? 0 : 0.07 + 0.12 * S.open + 0.08 * (rnd() - 0.5), t = _hdUnit(_hdAdd(_hdMul(f.d, Math.cos(off)), _hdMul(f.r, Math.sin(off))));
      const v = _hdTurn(_hdUnit(_hdSub(f.w, _hdMul(t, _hdDot(f.w, t)))), t, (rnd() - 0.5) * 1.3), u = _hdCross(v, t);
      const L = T.seed * (0.86 + 0.22 * rnd()) * (0.8 + 0.2 * Math.sin(3.1416 * Math.min(1, 0.2 + f.k))), o = _hdAdd(f.at, last ? _hdMul(f.d, -0.0016) : _hdMul(f.r, 0.0006));
      const own = 0.9 + 0.2 * rnd(), n = 5, fan = 0.35 + 0.3 * S.open;
      let shade = own;
      const paint = (x, e) => {
        // Darker low down, where it comes out from under the scales below it: that is what parts one scale from the next.
        const a = Math.abs(e), low = x > 0.05 && x < 0.4, c = x < 0.05 ? pad : a > 0.95 ? edge : handMix(a > 0.5 ? green : pale, top, x > 0.9 ? 0.7 : 0.5 * x);
        return handLit(_hdMul(c, shade * (low ? (a > 0.95 ? 0.94 : a > 0.5 ? 0.74 : 0.86) : 1)), 0.35);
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

  // ── Hairy Wild Rye ──
  // A spike one closed column: two spikelets side by side at a joint, every scale twice as long as the joints are apart, so
  // that no joint, gap or single spikelet is to be seen, only their points down both edges.
  function wool(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.8 + 0.4 * rnd()) * (0.5 + 0.5 * S.grow);
    // (`lone`: its lowest spikelet by itself, a joint's room under the rest.) It bows over toward one side: a little in flower, by a third of a turn when ripe, some by more and a few hardly.
    const to = az + (rnd() - 0.5) * 2, bow = S.nod * (0.16 + 0.44 * rnd()) + S.tone * (0.1 + 1.1 * rnd());
    const sp = handPath(q.at, q.dir, _hdTurn(q.dir, [Math.sin(to), 0, -Math.cos(to)], bow), len, B.n(8, 3), 1.2);
    if (!B.whole()) { handTube(B.pig, sp, (k) => 0.0052 * (1 - 0.6 * k * k), 4, handLit(ripen(C.h1, C.r1), 0.35), 1); return; }
    const joints = Math.max(7, Math.round(len / (T.joint * (0.94 + 0.12 * rnd())))), blush = (0.3 + 0.7 * rnd()) * (S.tone > 0 && S.tone < 1 ? 1 : S.tone ? 0.15 : 0.4), rosy = rnd() < 0.4 ? rnd() : 0, busy = 0.4 + 1.2 * rnd(), lone = rnd() < 0.5;
    // Its colours by the season: silvery in bud, cream with a rose flush just after flowering, then the ripe ones.
    const young = 2.4 * (1 - S.grow), past = S.tone > 0 && S.tone < 1, turn = (fresh, after, ripe) => (past ? after : ripen(handMix(fresh, C.hair, young), ripe));
    const mids = turn(C.h1, C.m1, C.r1), flank = turn(C.h2, C.m2, C.r2), shade0 = turn(C.deep, C.m0, C.r0);
    const point = ripen(handMix(C.tip, C.awn, past ? 1 : rosy), C.rt), pollen = C.anther, fr = ranks(sp, joints, rnd() * 6.283, (rnd() - 0.5) * 1.2);
    const girth = (k) => Math.min(1, 0.5 + 2.6 * k) * (1 - 0.55 * Math.pow(k, 2.6)), W = T.scale[1], D = T.scale[2];
    const wide = (k) => (k < 0.36 ? 0.25 + 2.08 * k : 1 - 1.55 * (k - 0.36));          // of a scale, `k` of the way to its point
    fr.forEach((f, j) => {
      const full = girth(f.k), last = j === joints - 1;
      if (j === 1 && lone) return;
      for (const a of last ? [0] : j || !lone ? [-1, 1] : [1]) {
        // One spikelet of the pair: `t` the way it points, `o` its outer side, `v` across it, its scales left and right by turns along that.
        const z = a * (T.pair[0] + T.pair[1] * (rnd() - 0.5)), w = _hdAdd(_hdMul(f.r, Math.cos(z)), _hdMul(f.w, Math.sin(z))), off = last ? 0 : (T.off[0] + T.off[1] * S.open + (S.dry ? 0.05 : 0)) * (0.6 + 0.7 * rnd());
        const t = _hdUnit(_hdAdd(_hdMul(f.d, Math.cos(off)), _hdMul(w, Math.sin(off)))), o = _hdUnit(_hdSub(w, _hdMul(t, _hdDot(w, t)))), v = _hdTurn(_hdCross(o, t), t, (rnd() - 0.5) * 0.7);
        const at = _hdAdd(_hdAdd(f.at, _hdMul(f.d, T.joint * 0.6 * (rnd() - 0.5))), _hdMul(w, last ? 0 : T.seat[0] * full)), own = 0.92 + 0.16 * rnd(), first = rnd() < 0.5 ? 1 : -1;
        for (let i = 0; i < T.scales; i++) {
          const g = i % 2 ? -first : first, shade = own * (0.93 + 0.14 * rnd()), l = T.scale[0] * (1 + 0.22 * S.tone) * (0.72 + 0.28 * full) * (1 - 0.06 * i) * (0.93 + 0.14 * rnd()), half = W * (0.55 + 0.45 * full) * (0.93 + 0.14 * rnd()), out = 0.02 + 0.03 * rnd();
          const foot = _hdAdd(at, _hdAdd(_hdMul(t, l * T.stair * i), _hdMul(v, g * T.seat[1] * (1 - 0.15 * i) * full))), d = _hdUnit(_hdAdd(t, _hdAdd(_hdMul(v, g * T.splay * (1 - 0.2 * i) * (S.dry ? 1.3 : 1)), _hdMul(o, 0.03)))), n = _hdUnit(_hdAdd(_hdMul(v, g * (T.turned + 0.2 * rnd())), _hdMul(o, 0.85)));
          // Its back is bare and green, its two flanks frosted; darker at the foot, where it comes out from under the points below it.
          const pink = rnd() < blush ? 0.7 * rnd() : 0, back = handMix(mids, C.h0, pink), dim = handMix(shade0, C.h0, pink), pale = handMix(flank, C.h0, pink * 0.4);
          husk(B, foot, d, n, l, half, D, 1.4, [-1, 0, 1], i < 2 ? [[0.07, 0.4], [0.36, 1], [0.68, 0.52]] : [[0.12, 0.5], [0.42, 1]],
               (x, e) => handLit(_hdMul(x > 0.95 ? handMix(back, point, 0.4) : x < 0.2 ? handMix(e ? pale : back, dim, 0.75) : x < 0.5 ? (e ? pale : back) : e ? handMix(pale, back, 0.55) : _hdMul(back, 0.9), shade), 0.4), out, true);
          const mid = (k) => _hdAdd(foot, _hdAdd(_hdMul(d, l * k), _hdMul(n, out * l * k * k))), s = _hdUnit(_hdCross(n, d)), tip = handLit(_hdMul(handMix(back, point, 0.65), shade), 0.4);
          const on = (k, e, up) => _hdAdd(mid(k), _hdAdd(_hdMul(s, e * half * wide(k)), _hdMul(n, D * wide(k) * (1 - 0.8 * Math.abs(e)) + up)));      // on its back, `e` of the way to an edge
          handSliver(B.pig, mid(0.9), _hdUnit(_hdAdd(d, _hdMul(n, 0.08))), s, T.awn * (0.6 + 0.8 * rnd()) + l * 0.1, 0.00045, 0, tip, tip);
          // The hair: its frosted edges; a low fin down its back, and single hairs off back and edges, out and on toward the point. Fin and hairs
          // lie in the planes that run out from the spike, so they are seen where its edge stands against what is behind and are lines across a back.
          const edge = handLit(_hdMul(handMix(pale, C.hair, S.tone ? 0.1 : 0.2), shade), 0.4), fine = handLit(_hdMul(handMix(pale, C.hair, S.tone ? 0.35 : 0.85), shade), 0.7);
          for (const e of [-0.8, 0.8]) {
            const p = on(0.36, e, 0.0001), r = _hdSub(on(0.92, e, 0.0001), p), m = _hdLen(r);
            handSliver(B.pig, p, _hdMul(r, 1 / m), _hdUnit(_hdSub(s, _hdMul(n, Math.sign(e) * 0.7))), m, 0.0005, 0, edge, edge);
          }
          const fin = B.pig.pos.length / 3;
          for (const p of [on(0.06, 0, -0.0002), on(0.42, 0, 0.0006), on(0.94, 0, 0)]) _hdVert(B.pig, p, fine, 9, 0);
          B.pig.idx.push(fin, fin + 1, fin + 2);
          for (let h = 0; h < T.hairs[i]; h++) {
            const k = 0.06 + 0.82 * (h + rnd()) / T.hairs[i], e = [0, 0.5 * g, 0.9 * g, 0.1 * g, -0.6 * g][h % 5], face = _hdUnit(_hdAdd(_hdMul(n, 1.1 - Math.abs(e)), _hdMul(s, e)));
            const way = _hdUnit(_hdAdd(_hdMul(face, 1 - 0.3 * k), _hdMul(d, 0.45 + 0.7 * rnd())));
            handSliver(B.pig, _hdSub(on(k, e, 0), _hdMul(way, 0.0003)), way, _hdUnit(_hdSub(d, _hdMul(way, _hdDot(d, way)))), T.nap * (0.7 + 0.6 * rnd()), 0.00027, 0, fine, fine);
          }
          // Its anthers, two or three from a floret and nearly as long as its hairs are far apart, hang clear of the scales (529748169).
          if (rnd() < T.anthers * busy * S.anth) for (let h = rnd() < 0.5 ? 3 : 2; h > 0; h--) {
            stamen(B, mid(0.45 + 0.4 * rnd()), _hdUnit(_hdAdd(n, _hdMul(s, 1.2 * (rnd() - 0.5)))), 0.0042 * (0.85 + 0.3 * rnd()), 0.00055, pollen, rnd);
          }
        }
        // Its two glumes: awls two thirds as long as itself.
        for (const h of last ? [] : [-1, 1]) {
          const d = _hdUnit(_hdAdd(t, _hdAdd(_hdMul(v, h * 0.14), _hdMul(o, 0.1)))), c = handLit(_hdMul(mids, own), 0.5);
          handSliver(B.pig, _hdAdd(at, _hdAdd(_hdMul(o, 0.0015), _hdMul(v, h * 0.0009))), d, v, T.scale[0] * 0.95 * full, 0.0009, 0, c, c);
        }
      }
    });
    // What is seen between the scales is more of them: at each joint a whorl of eight points in one piece, standing in the one below it.
    const inner = handLit(handMix(shade0, mids, S.tone ? 0 : 0.6), 0.3), ends = handLit(handMix(mids, flank, 0.4), 0.4);
    for (const f of fr) {
      const g = girth(f.k), up = T.joint * (1.5 + 0.3 * rnd());
      handStar(B.pig, _hdSub(f.at, _hdMul(f.d, 0.001)), f.d, rnd() * 0.785, 8, [T.core * g * 1.15, up], [T.core * g, up * 0.62], inner, ends, 0.12);
    }
    handTube(B.pig, sp, (k) => 0.0009 - 0.0005 * k, 4, handLit(ripen(C.axis, C.r1), 0.2));
  }

  // ── the stand ──

  // A stiff ribbed blade from `o`, out along `az` and up at `el`: as wide for its first half, then a long point. The leaf's
  // own shading draws parallel veins by how far across they lie, so to be read half as far again across gives a blade the
  // eight pale ribs these have, for no triangle. Shortened until it stays off the ground and inside the plant's room.
  // `gone`: it has turned to straw, and is no longer a leaf to the season, which would brown it a second time.
  function strap(B, o, az, el, len, wid, arch, sh, rnd, gone) {
    for (let t = 0; t < 6; t++) {
      const e = el - 0.38 * arch, out = Math.hypot(o[0] + Math.cos(az) * len * Math.cos(e), o[2] + Math.sin(az) * len * Math.cos(e));
      if (o[1] + len * Math.sin(e) < 0.006 || o[1] + len * 0.5 * Math.sin(el) < 0.003) { el += 0.16; arch *= 0.7; } else if (out > G.LIM) len *= 0.85; else break;
    }
    const L = gone ? B.pig : B.leaf, from = gone ? 0 : L.uv.length, roll = (rnd() - 0.5) * 0.8, tw = (rnd() - 0.5) * 0.9;
    handSheet(L, o, handDir(az, el), handDir(az, el + 1.5708), { len: len, wid: wid * B.n(1, 1.6), rows: B.n(5, 2), cols: B.n(2, 1),
      profile: (x) => (x < 0.08 ? 0.7 + 3.7 * x : x < 0.5 ? 1 : Math.pow(Math.max(0, (1 - x) / 0.5), 0.85)), bend: (x) => -arch * Math.pow(x, 1.5), cup: 0.4, twist: (x) => roll + tw * x, uv: 'par',
      col: (x) => { const v = sh * (0.88 + 0.16 * x); return gone ? handLit(_hdMul(G.colours().thatch, 1.5 * v), 0.4) : [v, v, v]; } });
    for (let i = from; !gone && i < L.uv.length; i += 2) L.uv[i] *= 1.45;
  }

  // A leaf's sheath: from its joint at `a` of the culm to its blade's foot at `b`, half as stout again as the culm it clasps
  // at the joint, which stands out as a ring, and widening a little to its mouth. `c0`, `c1`: its colour low and high.
  function sheath(B, cp, a, b, r, c0, c1, ring) {
    const at = (k) => handAlong(cp, k).at, wide = [1.15, 1.55, 1.24, 1.3, 1.42];
    handTube(B.pig, [at(a), at(a + 0.003), at(a + 0.007), at((a + b) / 2), at(b)], (k) => r(a + (b - a) * k) * wide[Math.round(k * 4)], 5,
             (k) => handLit(k < 0.3 ? ring : handMix(c0, c1, k), 0.25));
  }

  // Stems apart on creeping roots: as many leafy shoots as culms or more, evenly over a wide foot, each leaning its own way
  // and all of them a little the way the wind has them. A culm's leaves clasp it by their sheaths, a joint under each, and
  // where a blade leaves its sheath are its two claws. In spring its blades are steeper, for the viewer draws a plant coming
  // up an eighth as tall and three fifths as wide, and blades at their own angle lay flat as a mat. T.stand: [culms, shoots] of the whole plant and of the light one.
  function colony(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, T = G.T, S = G.S, C = G.colours(), st = T.stem, sh = T.shoot, low = !!S.dry, foot = W * T.foot;
    const heads = S.head ? B.n(T.stand[0], T.stand[2]) : 0, bare = B.n(T.stand[1], T.stand[3]) + (S.head ? 0 : Math.round(heads * 0.5)), n = heads + bare, blow = rnd() * 6.283, claw = handLit(C.claw, 0.3), lay = low ? 1.35 : S.head ? 1 : 0.4;
    const wide = Math.min(W * T.spread, W * 0.77 - T.spike * 0.35);
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + rnd() * 0.7, shoot = Math.floor((i + 1) * bare / n) > Math.floor(i * bare / n), r0 = foot * Math.sqrt(u) * (0.9 + 0.2 * rnd());
      const p0 = [Math.cos(az) * r0, 0, Math.sin(az) * r0];
      const up = shoot ? H * (sh.tall[0] + sh.tall[1] * rnd()) * (S.head ? 1 : 0.8) : Math.max(H * 0.2, (H * (T.tall[0] + T.tall[1] * (1 - 0.7 * u) * (0.55 + 0.45 * rnd())) - T.spike) * S.grow);
      const lean = up * (T.lean * (0.5 + rnd())), own = rnd() * 6.283, sway = up * 0.05 * (0.4 + rnd());
      let tx = p0[0] + Math.cos(az) * sway + Math.cos(blow) * lean + Math.cos(own) * sway, tz = p0[2] + Math.sin(az) * sway + Math.sin(blow) * lean + Math.sin(own) * sway;
      const far = Math.hypot(tx, tz); if (far > wide) { tx *= wide / far; tz *= wide / far; }
      const cp = G.bow(p0, [tx, up, tz], B.n(shoot ? 4 : 8, shoot ? 1 : 3)), dirs = rnd() * 6.283, dead = shoot && low && rnd() < 0.45;
      const cc = S.dry ? C.dry : handMix(C.culm, C.seed, S.tone * (shoot ? 0.2 : 0.5)), thick = T.thick * (shoot ? 0.85 : 1);
      if (dead) continue;
      const rad = (k) => thick * B.n(1, 1.6) * (1 - (shoot ? 0.7 : 0.5) * k), coat = S.dry ? cc : handMix(C.sheath, C.seed, S.tone * 0.4), old = handMix(coat, C.low, 0.55), ring = S.dry ? _hdMul(cc, 0.8) : handMix(C.joint, C.seed, S.tone * 0.5);
      handTube(B.pig, cp, rad, B.n(4, 3), (k) => handLit(shoot && !S.dry ? handMix(old, cc, k * 4) : cc, 0.15));
      const nl = B.n(shoot ? sh.n : st.n, 2), plan = shoot ? sh : st, tone = 0.86 + 0.24 * rnd();
      for (let j = 0; j < nl; j++) {
        const x = nl > 1 ? j / (nl - 1) : 0, k = Math.min(1, plan.from + (plan.to - plan.from) * x + plan.uneven * (rnd() - 0.5)), p = handAlong(cp, k), spear = shoot && j === nl - 1;
        if (!shoot && B.whole()) sheath(B, cp, Math.max(0.004, k - st.sheath), k, rad, j ? coat : old, coat, ring);
        if (low && rnd() < 0.35) continue;
        const a = dirs + j * 3.1416 + (rnd() - 0.5) * 1.1, el = Math.min(1.45, Math.asin(Math.max(-1, Math.min(1, p.dir[1]))) - (spear ? 0.14 : plan.out[0] + plan.out[1] * rnd()) * lay);
        const len = Math.min(T.blade.len, H * 0.45) * (plan.long[0] + (plan.long[1] - plan.long[0]) * x) * (0.75 + 0.4 * rnd());
        strap(B, p.at, a, el, len, T.blade.wid * (0.85 + 0.3 * rnd()), T.blade.arch * (0.3 + rnd()) * (low ? 3 : 1), tone * (0.94 + 0.12 * rnd()), rnd,
              S.tone > 0.6 && !low && (i * 0.6180 + j * 0.3819) % 1 < (T.straw || 0.15) * (1.5 - x));
        if (!B.whole() || low) continue;
        const out = handDir(a, 0), across = [-out[2], 0, out[0]];
        for (const g of [-1, 1]) handSliver(B.pig, _hdAdd(p.at, _hdMul(across, g * 0.0012)), _hdUnit(_hdAdd(_hdMul(across, -g * 0.35), _hdMul(out, -0.9))), p.dir, 0.0026, 0.0009, 0, claw, claw);
      }
      if (shoot) continue;
      const from = B.pig.pos.length;
      T.head(B, cp, az, rnd);
      G.pull(B.pig, from, cp[cp.length - 1], W * 0.77);
    }
    // Last year's blades on the ground among the stems: short, bent, no two alike.
    for (let i = 0; i < (B.whole() ? T.thatch : 0); i++) {
      const az = rnd() * 6.283, r = foot * 1.1 * Math.sqrt(rnd());
      G.blade(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], rnd() * 6.283, 0.1 + 0.5 * rnd(), T.blade.len * (0.25 + 0.4 * rnd()), 0.4 + 0.5 * rnd(), rnd, true);
    }
  }

  const KINDS = {
    'pascopyrum smithii': {
      green: '#7490a0', head: flat, build: colony, stand: [21, 38, 9, 14], foot: 0.44, spread: 0.6, lean: 0.11, tall: [0.78, 0.22], thick: 0.0012, thatch: 9, spike: 0.105,
      blade: { len: 0.215, wid: 0.0052, arch: 1.1 }, straw: 0.34,
      stem: { n: 4, from: 0.14, to: 0.6, out: [0.5, 0.32], long: [0.7, 1.15], uneven: 0.05, sheath: 0.135 },
      shoot: { n: 5, from: 0.2, to: 1, tall: [0.24, 0.24], out: [0.4, 0.35], long: [0.55, 1.1], uneven: 0.06 },
      joint: 0.0078, seed: 0.0238,
      col: { culm: '#9db8a2', sheath: '#92ad94', joint: '#8a8560', claw: '#8a4a58', h0: '#8fb093', h1: '#c2d6bb', h2: '#e7eedb', top: '#cbdab2', tip: '#6e4640', pad: '#a9c486', axis: '#9dc0a2',
             low: '#a08a72', thatch: '#90806a', seed: '#d9bf90', dry: '#c4b48e', anther: '#e8dc7c', r0: '#bfa577', r1: '#e8d8b0', r2: '#f8f1da', rn: '#b2937a', rt: '#957a60' },
      say: { skin: 'glaucous' } },
    'elymus lanceolatus': {
      green: '#869f86', head: flat, build: colony, stand: [20, 48, 9, 15], foot: 0.45, spread: 0.6, lean: 0.14, tall: [0.72, 0.28], thick: 0.0009, thatch: 9, spike: 0.105,
      blade: { len: 0.19, wid: 0.0034, arch: 0.8 }, straw: 0.4,
      stem: { n: 4, from: 0.12, to: 0.55, out: [0.45, 0.32], long: [0.7, 1.15], uneven: 0.05, sheath: 0.13 },
      shoot: { n: 5, from: 0.18, to: 1, tall: [0.22, 0.24], out: [0.35, 0.35], long: [0.55, 1.1], uneven: 0.06 },
      joint: 0.0084, seed: 0.0165,
      col: { culm: '#a6bca4', sheath: '#9ab39c', joint: '#8a8560', claw: '#a08a72', h0: '#93a78f', h1: '#c3c8ba', h2: '#efece2', top: '#cfd2c0', tip: '#8c6a76', pad: '#a9c08a', axis: '#a3bba0',
             low: '#a58e72', thatch: '#94836c', seed: '#d6c096', dry: '#c6b795', anther: '#e6da80', r0: '#bda982', r1: '#e6d8b6', r2: '#f6efdc', rn: '#b09a7e', rt: '#97806a' },
      say: { skin: 'glaucous' } },
    'leymus innovatus': {
      green: '#6f8f86', head: wool, build: colony, stand: [15, 30, 7, 11], foot: 0.42, spread: 0.6, lean: 0.12, tall: [0.74, 0.26], thick: 0.0011, thatch: 9, spike: 0.092,
      blade: { len: 0.21, wid: 0.0038, arch: 0.75 },
      stem: { n: 3, from: 0.07, to: 0.3, out: [0.35, 0.4], long: [0.8, 1.1], uneven: 0.04, sheath: 0.12 },
      shoot: { n: 5, from: 0.15, to: 1, tall: [0.13, 0.15], out: [0.25, 0.4], long: [0.65, 1.15], uneven: 0.06 },
      joint: 0.0057, bleach: 0.8, pair: [0.78, 0.5], seat: [0.0017, 0.0012], splay: 0.13, turned: 0.5, stair: 0.2,
      scales: 4, scale: [0.0136, 0.00158, 0.0014], off: [0.1, 0.13], awn: 0.0024, nap: 0.0023, hairs: [19, 19, 13, 5], core: 0.003, anthers: 0.45,
      col: { culm: '#a3b58c', sheath: '#93a988', joint: '#8a7f66', claw: '#8a6a5a', h0: '#d8959f', h1: '#c2d196', h2: '#e3e9c8', hair: '#f3f4e6', deep: '#8ea45e', awn: '#a0606a', rose: '#bf8f80', axis: '#a9b98a', tip: '#c4bd84',
             low: '#9a8468', thatch: '#90806a', seed: '#bba98f', dry: '#a29a85', anther: '#e0bb4e', m0: '#a8a06c', m1: '#ebe5ae', m2: '#fff8db', r0: '#96826f', r1: '#c2ad9b', r2: '#e0d3c4', rt: '#8f7663' },
      say: { skin: 'glaucous' } },
  };
  HAND_MODELS['pascopyrum smithii'] = G.model('pascopyrum smithii', KINDS['pascopyrum smithii']);
  HAND_MODELS['elymus lanceolatus'] = G.model('elymus lanceolatus', KINDS['elymus lanceolatus']);
  HAND_MODELS['leymus innovatus'] = G.model('leymus innovatus', KINDS['leymus innovatus']);
})();
