// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Scarlet globemallow, made by hand (V5.15, F501) ─────────────────────────
// *Sphaeralcea coccinea*: a loose, low patch of grey shoots that lean out and turn
// up, each set with small leaves cut like a bird's foot, and at the end of each a
// short close spike, woolly in bud, with one to three orange-red cups open low in it.
//
// What each photograph (iNaturalist, by id) gave:
//   70782417   one leaf, large: five lobes from the end of its stalk, cut to the foot;
//              the middle three cut again in two or three, the outer two whole or with
//              a tooth; each lobe about 5 mm broad and blunt, a pale sunk line down it,
//              starry hairs all over; a stalk of 17 mm; the stem 4 mm thick, pale and
//              felted, and last year's dead stems broken off beside it.
//   261644419  the top of a shoot: leaves narrower, folded in a channel, a white line of
//              hairs along every edge; the spike in bud, 22 by 28 mm, all white wool with
//              coral tips; one flower at its side, orange-red, five broad petals lapped
//              in a cup, its column white.
//   398515129  three flowers open together, about 22 mm across, salmon-orange, yellow at
//              the foot and in the middle, a notch in each petal; trailing leafy stems.
//   279375847  spring: half a dozen shoots, close to the ground, leaves 4 to 6 cm across
//              with broader lobes, grey-green; grey dead twigs among them.
//   142830640  a whole plant in bud: a bushy clump, some sixty leaves in sight on stalks
//              of two centimetres, very grey, every edge pale.
//   572981719  shoots in dry grass, greener, their lobes narrow.
//
// Estimated: how many shoots a plant has (ten) and how far it spreads; how many cups are
// open in each month; its look once it is over, dry stems and curled leaves; and the
// fruit, a grey woolly cup closed on a ring of seeds, because the one photograph
// said to show it (443424500) shows the heads of another plant.

(function () {
  const GREEN = '#8b9583';
  // The leaf: its lobes' length and breadth (m); each lobe's angle off the middle one, its length as a share and how many times it is cut.
  const LEAF = { long: 0.0255, wide: 0.0068, stalk: 0.017, lobes: [[0, 1, 2], [-0.92, 0.94, 2], [0.92, 0.94, 2], [-1.95, 0.68, 0], [1.95, 0.68, 0]],
                 lobe: [0.42, 0.7, 1, 0.98, 0.64], cut: [0.6, 1, 0.68] };
  const TONE = { low: '#79866e', high: '#9ba397', pale: '#cbcfc5', gone: '#a3955a', dead: '#8f7f66' };
  const STEM = { foot: '#94826a', top: '#a1a493', dead: ['#8d8175', '#b0a596'], dry: ['#8a7658', '#b09c78'] };
  const CUP = { long: 0.0145, wide: 0.0138, shape: [0.28, 0.72, 1, 0.88], foot: '#eebb62', mid: ['#dc5230', '#dd6b45'], edge: ['#e27350', '#e68e6c'], back: '#d27f62', column: ['#f0d27c', '#f6ecc6'], wool: ['#a0a594', '#cccdc1'], coral: '#d27257' };
  // By stage: how tall the shoots stand, how many of their leaves they have, what a spike carries (closed, open, in bud), and how far leaves have gone.
  const STAGES = {
    leaf:   { up: 0.62, leaves: 0.62, broad: 1, gone: 0 },
    budded: { up: 0.86, leaves: 0.9, buds: 9, broad: 0.4, gone: 0 },
    flower: { up: 0.95, leaves: 1, closed: 0.6, open: 1.5, buds: 8, gone: 0.02 },
    full:   { up: 1, leaves: 1, closed: 2.2, open: 2.1, buds: 8.5, gone: 0.04 },
    late:   { up: 1, leaves: 1, closed: 6, open: 1.2, buds: 3.4, gone: 0.09 },
    seed:   { up: 1, leaves: 0.92, closed: 9, fruit: 1, gone: 0.24 },
    dry:    { up: 0.74, leaves: 0.3, closed: 5, fruit: 1, gone: 1, dead: 1 },
  };
  const _C = {}, C = (hex) => _C[hex] || (_C[hex] = handRgb(hex)), BASE = C(GREEN);
  const own = (rnd) => mulberry32(1 + Math.floor(rnd() * 1e9));   // dice of its own: one part's rolls do not move the next's
  const table = (t, x) => { const f = Math.max(0, Math.min(1, x)) * (t.length - 1), i = Math.min(t.length - 2, Math.floor(f)); return t[i] + (t[i + 1] - t[i]) * (f - i); };
  const count = (x, q) => Math.floor((x || 0) + q());             // 1.5 is one or two
  const tinted = (rgb, k) => [rgb[0] / BASE[0] * k, rgb[1] / BASE[1] * k, rgb[2] / BASE[2] * k];

  // ── the leaf ────────────────────────────────────────────────────────────────
  // One lobe: a strip folded in a channel, pale along both edges, its end round.
  function lobe(B, at, d, up, len, wid, rows, shape, c, e, fold, q) {
    const P = B.leaf, r = handSheet(P, at, d, up, { len: len, wid: wid, rows: rows, cols: 2, profile: (x) => table(shape, x), bend: [0.2, -0.25 - 0.75 * q()], cup: fold, twist: 0.7 * (q() - 0.5), col: (x, u) => (u ? e : c) });
    for (let a = 0, k = P.pos.length - 6; a < 3; a++) P.pos[k + a] += r.dir[a] * wid * 0.32;
  }

  // A leaf whose blade starts at `at` and heads along `d`, its upper face to `up`.
  function leaf(B, at, d, up, size, broad, look, fine, q) {
    const side = _hdUnit(_hdCross(d, up)), n = _hdCross(side, d), long = LEAF.long * size, wide = LEAF.wide * Math.pow(size, 0.6) * (0.78 + 0.4 * broad), c = look.c, e = look.e, fold = (look.dead ? 1.5 : 0.8) - 0.35 * broad + 0.3 * q();
    for (const [an, share, cuts] of LEAF.lobes) {
      const a = an + 0.24 * (q() - 0.5), l = long * share * (0.86 + 0.28 * q()), t = _hdUnit(_hdAdd(_hdAdd(_hdMul(d, Math.cos(a)), _hdMul(side, Math.sin(a))), _hdMul(n, look.dead ? 0.7 + 1.1 * q() : 0.05 + 0.4 * q())));
      lobe(B, at, t, n, l, wide * (cuts ? 1 : 0.92), fine ? 3 : 2, LEAF.lobe, c, e, fold, q);
      if (!cuts) continue;
      // Its cuts: smaller lobes leaving it at two fifths to three fifths of the way, one a side.
      const s = _hdUnit(_hdCross(t, n));
      for (let k = 0; k < cuts; k++) {
        if (!fine && k && an) continue;
        const way = k ? -1 : 1, x = 0.36 + 0.22 * q(), turn = way * (0.62 + 0.35 * q()), o = _hdAdd(_hdAdd(at, _hdMul(t, l * x)), _hdAdd(_hdMul(s, way * wide * 0.2), _hdMul(n, 0.012 * l - 0.0004)));
        lobe(B, o, _hdUnit(_hdAdd(_hdMul(t, Math.cos(turn)), _hdMul(s, Math.sin(turn)))), n, l * (0.36 + 0.16 * q()), wide * 0.8, fine ? 2 : 1, fine ? LEAF.cut : [0.7, 0.8], c, e, fold, q);
      }
    }
  }

  // ── the spike ───────────────────────────────────────────────────────────────
  // A cup facing `ax`: five broad petals, each lapped under the next, a notch at the end.
  function flower(B, o, ax, g, q) {
    const P = B.pig, spin = q() * 6.283, open = q(), tone = 0.92 + 0.14 * q(), hue = q(), foot = C(CUP.foot), mid = _hdMul(handMix(C(CUP.mid[0]), C(CUP.mid[1]), hue), tone), edge = _hdMul(handMix(C(CUP.edge[0]), C(CUP.edge[1]), hue), tone), bk = _hdMul(C(CUP.back), tone);
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566 + 0.14 * (q() - 0.5), 0.52 + 0.42 * open + 0.1 * q()), from = P.pos.length, own_ = 0.93 + 0.14 * q();
      const e = handSheet(P, _hdAdd(o, _hdAdd(_hdMul(ax, 0.0022 * g), _hdMul(f.r, 0.0012 * g))), f.t, f.n, { len: CUP.long * g * (0.92 + 0.16 * q()), wid: CUP.wide * g, rows: 3, cols: 4, profile: (x) => table(CUP.shape, x), bend: [0.12, -0.3 - 0.45 * q()], cup: 0.42, twist: 0.2, wave: { amp: 0.09, k: 0.8, ph: q() * 6 },
        col: (x, u) => handLit(_hdMul(x < 0.2 ? foot : handMix(mid, edge, Math.max(x * x * 0.55, Math.abs(u) * x)), own_ - 0.07 * (Math.round(2 * u + 2) % 2)), 0.5), back: (x) => (x < 0.2 ? handMix(foot, bk, 0.4) : bk) });
      for (let i = 1; i <= 3; i++) for (let j = 0; j < 5; j++) {     // round shoulders, and the notch
        const u = Math.abs(-1 + j / 2), x = i / 3, s = CUP.long * g * (0.24 * x * x * u * u + (i === 3 ? 0.11 * Math.max(0, 1 - 2 * u) : 0)), at = from + 3 * (i * 5 + j);
        for (let a = 0; a < 3; a++) P.pos[at + a] -= e.dir[a] * s;
      }
      const s = handRing(ax, spin + (k + 0.5) * 1.2566, 0.75 + 0.42 * open);   // the cup's own lobe behind the gap
      handKite(P, _hdAdd(o, _hdMul(s.r, 0.0012 * g)), s.t, _hdCross(s.t, s.n), 0.0075 * g, 0.0046 * g, 0.42, handLit(C(CUP.wool[0]), 0.8), handLit(C(CUP.wool[1]), 0.8));
    }
    // The column: a pale rod with its anthers in a small brush round the end.
    const c0 = C(CUP.column[0]), c1 = C(CUP.column[1]);
    handLathe(P, _hdAdd(o, _hdMul(ax, 0.0015 * g)), ax, [[0, 0.0014 * g], [0.0032 * g, 0.0008 * g], [0.0052 * g, 0.0013 * g], [0.0066 * g, 0.0002 * g]], 5, (k) => handLit(handMix(c0, c1, k), 0.4));
    for (let i = 0; i < 9; i++) {
      const f = handRing(ax, i * 2.39996, 0.35 + 0.95 * q()), p = _hdAdd(o, _hdMul(ax, (0.0052 + 0.0016 * q()) * g));
      handSliver(P, p, f.t, _hdUnit(_hdCross(f.t, f.n)), 0.0022 * g, 0.0009 * g, 1, handLit(c1, 0.4), handLit(handMix(c0, c1, q()), 0.4));
    }
  }

  // One that is shut, before (`coral`, the share of petal at its tip) or after; `dry`, how brown.
  function shut(B, o, ax, size, fat, coral, dry, lobes, q) {
    const P = B.pig, l = 0.0092 * size, r = 0.0041 * size * fat, a = handMix(C(CUP.wool[0]), C(TONE.dead), dry), b = handMix(C(CUP.wool[1]), C(STEM.dry[1]), dry), tip = coral ? C(CUP.coral) : handMix(b, C(TONE.dead), 0.4 * dry);
    handLathe(P, o, ax, [[0, r * 0.36], [l * 0.28, r], [l * 0.66, r * 0.74], [l, r * 0.08]], 5, (k, an) => handLit(k > 0.99 ? tip : k > 0.6 ? handMix(b, tip, coral * 0.6) : _hdMul(handMix(a, b, 0.25 + 0.6 * k), 0.9 + 0.05 * (Math.round(an / 1.2566) % 4)), 0.7));
    for (let i = 0; i < (lobes ? 5 : 0); i++) {                    // the cup's lobes, drawn to points over it
      const f = handRing(ax, i * 1.2566 + 0.6, 0.05 + 0.25 * q()), s = _hdAdd(o, _hdAdd(_hdMul(ax, l * 0.36), _hdMul(f.r, r * 0.96)));
      handKite(P, s, _hdUnit(_hdSub(f.t, _hdMul(f.r, 0.35))), _hdCross(f.t, f.n), l * (0.62 + 0.26 * q()), r * 0.92, 0.35, handLit(handMix(a, b, 0.5), 0.9), handLit(b, 0.9));
    }
    for (let i = 0, n = Math.round(11 * size); i < n; i++) {        // its wool, lying forward on it
      const k = (i + 0.5) / n, f = handRing(ax, i * 2.39996, 1.571), p = _hdAdd(o, _hdAdd(_hdMul(ax, l * (0.05 + 0.7 * k)), _hdMul(f.r, r * 0.95 * Math.sin(Math.PI * (0.2 + 0.6 * k))))), t = _hdUnit(_hdAdd(_hdMul(f.r, 0.5 + 0.4 * q()), ax));
      handSliver(P, p, t, _hdUnit(_hdCross(t, ax)), 0.0034 * size * (0.6 + 0.7 * q()), 0.0003, 0, handLit(b, 0.5), handLit(_hdMul(b, 1.08), 0.6));
    }
  }

  // The spike on from the shoot's end `at` along `d`: what is over at its foot, what is open above that, what is still in bud at its end, close.
  function spike(B, at, d, S, g, q) {
    const over = count(S.closed, q), open = count(S.open, q), buds = count(S.buds, q), n = over + open + buds, dry = S.dead ? 1 : S.fruit ? 0.45 : 0, spin = q() * 6.283;
    if (!n) return;
    const long = 0.0075 + 0.0026 * (over + open) + 0.0011 * buds, line = [at, _hdAdd(at, _hdMul(d, long * 0.5)), _hdAdd(at, _hdMul(d, long))], c = handLit(S.dead ? C(STEM.dry[1]) : C(STEM.top), 0.2);
    if (B.whole()) handTube(B.pig, line, (k) => 0.0011 - 0.0005 * k, 4, c);
    for (let i = 0; i < n; i++) {
      const k = n > 1 ? i / (n - 1) : 0.5, what = i < over ? 'over' : i < over + open ? 'open' : 'bud', late = what === 'bud' ? (i - over - open) / Math.max(1, buds - 1) : 0;
      const o = _hdAdd(at, _hdMul(d, long * Math.pow(k, 0.9) * 0.97)), f = handRing(d, spin + i * 2.39996, what === 'open' ? 0.95 + 0.25 * q() : 1.15 - 0.95 * Math.pow(k, 1.5) + 0.15 * (q() - 0.5)), foot = what === 'open' ? 0.0085 : what === 'over' ? 0.0036 : 0.0034 - 0.0022 * late, e = _hdAdd(o, _hdMul(f.t, foot * g));
      if (!B.whole()) { if (what === 'open') handStar(B.pig, e, _hdUnit(_hdAdd(f.t, [0, 0.5, 0])), spin, 5, [0.0145, 0.004], null, handLit(C(CUP.mid[0]), 0.4), handLit(C(CUP.edge[0]), 0.4), 0); continue; }
      handSliver(B.pig, o, f.t, _hdUnit(_hdCross(f.t, f.n)), foot * g * 1.15, 0.0018 * g, 0, c, c);
      if (what === 'open') flower(B, e, _hdUnit(_hdAdd(f.t, [0, 0.35, 0])), g * (0.92 + 0.16 * q()), q);
      else if (what === 'over') shut(B, e, _hdUnit(_hdAdd(f.t, _hdMul(d, 0.7))), g * (0.95 + 0.25 * q()) * (S.dead ? 0.85 : 1), S.fruit ? 1.16 : 1, !S.fruit && q() < 0.3 ? 0.5 : 0, dry, true, q);
      else shut(B, e, _hdUnit(_hdAdd(f.t, _hdMul(d, 0.9))), g * (1.24 - 0.6 * late), 0.98, late < 0.4 ? 0.9 : 0.3, 0, late < 0.5, q);
    }
    if (!B.whole() && buds + over > 2) handLathe(B.pig, _hdAdd(at, _hdMul(d, long * 0.2)), d, handEgg(long * 0.9, 0.0075, 3, 0.9, 0.7), 4, () => handLit(C(CUP.wool[1]), 0.2));
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, n = whole ? (o.v ? 11 : 10) : 7, spin = rnd() * 6.283;
    for (let i = 0; i < n; i++) {
      const q = own(rnd), a = spin + i * 2.39996, k = Math.sqrt((i + 0.35) / n), r = 0.24 * W * k * (0.8 + 0.4 * q()), h = a + 1.5 * (q() - 0.5);
      const long = H * (0.52 + 0.42 * q()) * (1.08 - 0.22 * k) * S.up, lean = (S.broad === 1 ? 0.2 : 0.28 + 0.75 * k * k) + 0.35 * q(), near = Math.min(1, 0.55 * W / long);
      const foot = [Math.cos(a) * r, 0, Math.sin(a) * r], d0 = handDir(h, 1.571 - lean * near), d1 = handDir(h + 0.9 * (q() - 0.5), 1.571 - (0.1 + 0.3 * q()) * near);
      const line = handPath(foot, d0, d1, long, whole ? 6 : 2, 0.8), thick = 0.0016 + 0.0004 * q(), c0 = C(S.dead ? STEM.dry[0] : STEM.foot), c1 = C(S.dead ? STEM.dry[1] : STEM.top);
      handTube(B.pig, line, (x) => thick * (1.1 - 0.5 * x), whole ? 5 : 3, (x) => handLit(handMix(c0, c1, Math.min(1, x * 2.6)), 0.15), 1);
      shoot(B, line, S, q);
      if (!S.dead || q() < 0.6) spike(B, line[line.length - 1], handAlong(line, 1).dir, S, 0.9 + 0.2 * q(), q);
    }
    // Between them short shoots that are all leaf, and fill its foot.
    for (let i = 0; whole && !S.dead && i < 8; i++) {
      const q = own(rnd), a = spin + 1.3 + i * 2.39996, r = 0.22 * W * Math.sqrt((i + 0.4) / 8), h = a + 1.2 * (q() - 0.5), near = Math.min(1, 0.55 * W / H);
      const line = handPath([Math.cos(a) * r, 0, Math.sin(a) * r], handDir(h, 1.571 - (0.5 + 0.4 * q()) * near), handDir(h, 1.571 - 0.35 * near), H * (0.13 + 0.17 * q()) * (0.4 + 0.6 * S.up), 3, 1);
      handTube(B.pig, line, (x) => 0.0014 - 0.0005 * x, 4, (x) => handLit(handMix(C(STEM.foot), C(STEM.top), Math.min(1, 1.6 * x)), 0.15), 1);
      shoot(B, line, S, q, 0.36, 0.8);
    }
    if (whole) litter(B, W, S, own(rnd));
  }

  // The leaves of one shoot, from its foot up, each on its stalk, round it by the golden angle.
  function shoot(B, line, S, q, few, wide) {
    const whole = B.whole(), n = Math.round((whole ? 14 + 3 * q() : 7) * S.leaves * (few || 1)), spin = q() * 6.283, broad = Math.max(S.broad || 0, wide || 0);
    for (let j = 0; j < n; j++) {
      const k = 0.05 + 0.93 * Math.pow((j + 0.5 * q()) / n, 0.95), p = handAlong(line, k), f = handRing(p.dir, spin + j * 2.39996 + 0.5 * (q() - 0.5), 0.75 + 0.5 * q()), low = 1 - k;
      const size = (0.62 + 0.5 * Math.sin(Math.PI * Math.min(1, 0.25 + 0.75 * low))) * (0.8 + 0.4 * q()) * (1 + 0.18 * broad), t0 = _hdUnit(_hdAdd(f.t, [0, 0.15, 0])), t1 = _hdUnit(_hdAdd(_hdMul(f.r, 1), [0, 0.12 + 0.5 * q() + (S.dead ? -1.1 : 0), 0]));
      const stalk = handPath(p.at, t0, t1, LEAF.stalk * size * (0.65 + 0.85 * low + 0.3 * q()), 2, 1), gone = q() < S.gone * (0.35 + 1.3 * low) || S.dead, tone = handMix(C(TONE.high), C(TONE.low), Math.min(1, 1.25 * low * (0.6 + 0.6 * q()))), m = 0.86 + 0.28 * q();
      const at = stalk[2]; at[1] = Math.max(0.003, at[1]);
      const body = gone ? handMix(C(S.dead ? TONE.dead : TONE.gone), tone, 0.35 * q()) : tone, look = { c: tinted(body, m), e: tinted(handMix(body, C(TONE.pale), gone ? 0.25 : 0.5), m), dead: !!S.dead };
      const d = _hdUnit(_hdAdd(_hdUnit(_hdSub(stalk[2], stalk[1])), [0, S.dead ? -0.2 : -0.25 * q(), 0]));
      if (at[1] < 0.02 && d[1] < 0) d[1] = 0.05;
      const face = _hdTurn(_hdUnit(_hdAdd(_hdSub([0, 1, 0], _hdMul(d, d[1])), [1e-4, 0, 0])), d, 1.1 * (q() - 0.5));
      if (!whole) { handStar(B.leaf, at, _hdUnit(face), q() * 6, 5, [LEAF.long * size * 1.15, 0.004], [LEAF.long * size * 0.42, 0], look.c, look.e, 0.2); continue; }
      const m0 = B.pig.pos.length / 3, sd = _hdUnit(_hdCross(d, face)), c = handLit(handMix(gone ? C(TONE.gone) : C(STEM.top), body, 0.35), 0.7);
      for (let i = 0; i < 3; i++) for (const s of [-1, 1]) _hdVert(B.pig, _hdAdd(stalk[i], _hdMul(sd, s * (0.0009 - 0.0002 * i))), c, 9, 0);
      for (let i = 0; i < 2; i++) B.pig.idx.push(m0 + 2 * i, m0 + 2 * i + 1, m0 + 2 * i + 2, m0 + 2 * i + 1, m0 + 2 * i + 3, m0 + 2 * i + 2);
      leaf(B, at, d, face, S.dead ? size * 0.55 : size, Math.max(broad, 0.75 * low * low), look, size > 0.72 && !S.dead, q);
      // Here and there a shoot of two small leaves in the crook of a stalk.
      if (!S.dead && k > 0.3 && q() < 0.3) {
        const s = handRing(p.dir, spin + j * 2.39996 + 0.9 * (q() - 0.5), 0.35), pale = { c: tinted(C(TONE.high), 1.02), e: tinted(handMix(C(TONE.high), C(TONE.pale), 0.6), 1.02) };
        leaf(B, _hdAdd(p.at, _hdMul(s.t, 0.007)), s.t, _hdMul(s.n, 1), 0.42 + 0.15 * q(), 0, pale, false, q);
      }
    }
  }

  // Last year's stems, broken off grey and short, and what lies at the foot of them all.
  function litter(B, W, S, q) {
    for (let i = 0; i < 9; i++) {
      const a = i * 2.39996 + 1, r = 0.22 * W * Math.sqrt((i + 0.5) / 9), flat = q() < 0.4, l = flat ? 0.05 + 0.05 * q() : 0.025 + 0.05 * q(), o = [Math.cos(a) * r, flat ? 0.003 : 0, Math.sin(a) * r], h = q() * 6.283;
      const line = handPath(o, handDir(h, flat ? 0.05 : 1.1), handDir(h + 0.8 * (q() - 0.5), flat ? 0.02 : 0.9 + 0.5 * q()), l, 2, 1), c = handMix(C(STEM.dead[0]), C(STEM.dead[1]), q());
      handTube(B.pig, line, (k) => 0.0014 - 0.0004 * k, 4, (k) => handLit(_hdMul(c, 0.7 + 0.4 * k), 0.1), 0.6);
    }
    for (let i = 0; i < (S.dead ? 34 : 14); i++) {                 // curled dead lobes on the ground
      const a = q() * 6.283, r = 0.36 * W * Math.sqrt(q()), t = handDir(q() * 6.283, 0.12), c = _hdMul(handMix(C(TONE.dead), C(STEM.dead[1]), q()), 0.75 + 0.4 * q());
      handKite(B.pig, [Math.cos(a) * r, 0.002 + 0.003 * q(), Math.sin(a) * r], t, _hdUnit([t[2], 0.5 * (q() - 0.5), -t[0]]), 0.012 + 0.012 * q(), 0.005, 0.5, handLit(c, 0.1), handLit(_hdMul(c, 0.8), 0.1));
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    const start = p.bloom_start || 6, end = p.bloom_end || start, long = (end - start + 12) % 12, k = handPhase(month, start, end);
    if (k < 0) return k >= -1 ? 'budded' : 'leaf';
    if (k <= 1) return !long || k === 0 ? 'flower' : k === 1 ? 'late' : 'full';
    return k <= 3 ? 'seed' : 'dry';
  }

  HAND_MODELS['sphaeralcea coccinea'] = {
    key: 'sphaeralcea coccinea', variants: 2, leaf: GREEN, leafAt: { leaf: '#7e897d', budded: '#818b7c' }, under: ['#b3b8ab', 0.6], rises: { leaf: true, budded: true }, skin: 'pubescent', stage: stage, card: { texel: 0.0025 }, build: build };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES };
})();
