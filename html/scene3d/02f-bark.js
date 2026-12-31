// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Bark: its patterns, and how one is worn round its own stem (V4.63, F369) ─
//
// Three things, in order: eleven patterns, painted; the few numbers every wood
// vertex carries, with the two shapes that need them (a twig too thin for a
// tube, and a cane's prickles); and the shader that puts the one on the other
// (applyBark, asked for by 01b-surface.js plantMaterial). Which plant wears
// what is 22e-woodybark.js's, or its class's below (BARK_LOOKS).
//
// **A pattern** is a square (or taller) sheet that tiles both ways, worked out
// from a height in metres so its relief is lit at its true depth. It has no
// colour of its own: it says, texel by texel,
//
//     tone  which of the bark's two face colours this is, 0 to 1
//     mark  how much of a dash, a pore or a furrow's dark it is
//     bare  how much the outer layer is gone and the one under it shows
//     and its relief, its roughness, and a soft noise two patterns are
//     blended by, in patches and not as a fade,
//
// and a bark's four colours are put on it in the shader, so an aspen, a young
// poplar and a cherry are one sheet or two and not twelve. `T` is the sheet's
// width in metres on a stem thick enough to wear it at life size.
//
// Read from the photographs the owner picked for the bark of four plants, and
// from what the general layers' five classes say in words (01b-surface.js).
// Painted once each, the first time a plant wears it. The patterns and the
// shapes are pure: tests/test_bark.py runs them under Node.

const BARK_PX = 512;                 // texels a side; at T 0.5 one is a millimetre

// ── fields ──────────────────────────────────────────────────────────────────

// `fx` by `fy` random cells over the sheet, smooth between them, tiling: a
// whole sheet of values 0 to 1.
function _bkField(S, seed, fx, fy) {
  const { w, h } = S, rnd = mulberry32(seed + S.seed), g = new Float32Array(fx * fy);
  for (let i = 0; i < g.length; i++) g[i] = rnd();
  const out = new Float32Array(w * h), xi = new Int32Array(w), xj = new Int32Array(w), xt = new Float32Array(w);
  const ease = (t) => t * t * (3 - 2 * t);
  for (let x = 0; x < w; x++) {
    const f = x * fx / w, i = Math.floor(f);
    xi[x] = i % fx; xj[x] = (i + 1) % fx; xt[x] = ease(f - i);
  }
  // One row of cells drawn out across the sheet, which every line between it and the next is made of.
  const drawn = (j, row) => { const a = (j % fy) * fx; for (let x = 0; x < w; x++) { const p = g[a + xi[x]]; row[x] = p + (g[a + xj[x]] - p) * xt[x]; } return row; };
  let at = -1, m = new Float64Array(w), n = new Float64Array(w);
  for (let y = 0, k = 0; y < h; y++) {
    const f = y * fy / h, j = Math.floor(f), t = ease(f - j);
    if (j !== at) { if (j === at + 1 && at >= 0) { const was = m; m = n; n = drawn(j + 1, was); } else { drawn(j, m); drawn(j + 1, n); } at = j; }
    for (let x = 0; x < w; x++, k++) out[k] = m[x] + (n[x] - m[x]) * t;
  }
  return out;
}

// Several fields together: `parts` is [[weight, fx, fy], …].
function _bkMix(S, seed, parts) {
  const out = new Float32Array(S.w * S.h);
  let sum = 0;
  parts.forEach(([k, fx, fy], i) => {
    const f = _bkField(S, seed + 101 * i, fx, fy);
    for (let n = 0; n < out.length; n++) out[n] += k * f[n];
    sum += k;
  });
  for (let n = 0; n < out.length; n++) out[n] /= sum;
  return out;
}

const _bkStep = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// A field cut into `steps` flats with a short steep edge between them: the
// ragged flakes of a surface that comes away in layers.
function _bkFlakes(f, steps, edge) {
  const out = new Float32Array(f.length);
  for (let n = 0; n < f.length; n++) {
    const t = f[n] * steps, i = Math.floor(t);
    out[n] = (i + _bkStep(1 - edge, 1, t - i)) / steps;
  }
  return out;
}

// Cells with a point jittered in each: for every texel its nearest point, how
// far the second nearest is beyond it (0 on the line between two cells), both
// in cells, and which cell it is. `bend` (two fields) pushes the lines about.
function _bkCells(S, seed, cx, cy, jitter, bendX, bendY, bend) {
  const { w, h } = S, rnd = mulberry32(seed + S.seed), px = new Float32Array(cx * cy), py = new Float32Array(cx * cy);
  for (let i = 0; i < px.length; i++) { px[i] = 0.5 + (rnd() - 0.5) * jitter; py[i] = 0.5 + (rnd() - 0.5) * jitter; }
  const gap = new Float32Array(w * h), who = new Uint16Array(w * h);
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const n = y * w + x;
      const fx = x * cx / w + (bendX ? (bendX[n] - 0.5) * bend : 0), fy = y * cy / h + (bendY ? (bendY[n] - 0.5) * bend : 0);
      const ix = Math.floor(fx), iy = Math.floor(fy);
      let d1 = 9, d2 = 9, id = -1, gy = ((iy - 1) % cy + cy) % cy;
      const left = ((ix - 1) % cx + cx) % cx;
      for (let j = -1; j <= 1; j++, gy = gy + 1 === cy ? 0 : gy + 1) {
        for (let i = -1, gx = left; i <= 1; i++, gx = gx + 1 === cx ? 0 : gx + 1) {
          const c = gy * cx + gx, dx = ix + i + px[c] - fx, dy = iy + j + py[c] - fy, d = Math.sqrt(dx * dx + dy * dy);
          // (A cell is not its own neighbour: in a single row each met its copy across a dark line.)
          if (d < d1) { if (c !== id) d2 = d1; d1 = d; id = c; } else if (d < d2 && c !== id) d2 = d;
        }
      }
      gap[n] = d2 - d1; who[n] = id;
    }
  }
  return { gap, who };
}

// A dash across the stem, `a` metres long and `b` thick, centred on the texel
// (cx, cy): `put(n, k)` for every texel it covers, k 1 at its middle to 0 at
// its ragged edge.
function _bkDash(S, cx, cy, a, b, rough, put) {
  const { w, h, mm } = S, ra = a / 2 / mm, rb = b / 2 / mm;
  const x0 = Math.floor(cx - ra - 2), x1 = Math.ceil(cx + ra + 2), y0 = Math.floor(cy - rb - 2), y1 = Math.ceil(cy + rb + 2);
  for (let y = y0; y <= y1; y++) {
    for (let x = x0; x <= x1; x++) {
      const n = ((y % h) + h) % h * w + ((x % w) + w) % w;
      const u = (x - cx) / Math.max(0.6, ra), v = (y - cy) / Math.max(0.6, rb);
      const d = Math.pow(Math.abs(u), 2.6) + v * v + (rough[n] - 0.5) * 0.9;
      const k = 1 - _bkStep(0.55, 1.15, d);
      if (k > 0) put(n, k);
    }
  }
}

// ── the eleven ──────────────────────────────────────────────────────────────
// Each fills S.tone, S.mark, S.bare (0 to 1), S.high (metres) and S.dull
// (roughness). S.w by S.h texels of S.mm metres.

// A birch's bole: paper. Soft bands across it, sheets of it gone and the
// pinker layer under them showing, their lips lifted, and dark dashes, often
// several in a line.
function _bkPaper(S) {
  const { w, h, mm, rnd } = S, N = w * h;
  const big = _bkMix(S, 1, [[1, 3, 4], [0.7, 6, 11], [0.35, 11, 30]]);
  const line = _bkMix(S, 2, [[1, 5, 70], [0.7, 9, 150], [0.4, 40, 200]]);
  const shed = _bkMix(S, 3, [[1, 3, 6], [0.6, 7, 19], [0.5, 12, 64], [0.35, 34, 128]]);
  const rag = _bkMix(S, 4, [[1, 40, 60], [0.8, 90, 130]]);
  for (let n = 0; n < N; n++) {
    const e = shed[n] - 0.622;
    S.tone[n] = _bkStep(0.34, 0.74, big[n]) * 0.8 + (line[n] - 0.5) * 0.6;
    S.high[n] = 0.0005 * (line[n] - 0.5) + 0.0010 * (big[n] - 0.5);
    S.dull[n] = 0.78;
    if (e > 0) {                                     // the layer under, pinkest beside the lip it was torn from
      S.bare[n] = (0.62 - 0.30 * _bkStep(0, 0.10, e)) * _bkStep(0, 0.03, e) + 0.5 * (line[n] - 0.5);
      S.high[n] -= 0.00035 * _bkStep(0, 0.014, e);
    }
  }
  const dark = (k, deep) => (n, q) => {
    if (q * k > S.mark[n]) S.mark[n] = q * k;
    S.high[n] -= deep * q; S.dull[n] = 0.95; S.bare[n] *= 1 - q;
  };
  const area = w * h * mm * mm, many = Math.round(860 * area);
  for (let i = 0; i < many; i++) {
    let x = rnd() * w; const y = rnd() * h, run = rnd() < 0.24 ? 2 + Math.floor(rnd() * 5) : 1;
    for (let j = 0; j < run; j++) {
      const a = run > 1 ? 0.004 + 0.012 * rnd() : 0.007 + 0.036 * rnd() * (0.35 + 0.65 * rnd());
      const b = 0.0013 + 0.0019 * rnd() + a * 0.045;
      _bkDash(S, x + a / 2 / mm, y + (rnd() - 0.5) * 2, a, b, rag, dark(0.72 + 0.28 * rnd(), 0.0008));
      x += (a + 0.003 + 0.004 * rnd()) / mm;
    }
  }
  // Hairlines across it, where the next layer's edge shows through.
  for (let i = 0; i < Math.round(420 * area); i++) {
    _bkDash(S, rnd() * w, rnd() * h, 0.02 + 0.09 * rnd(), 0.0009, rag, (n, q) => {
      S.mark[n] = Math.max(S.mark[n], 0.20 * q); S.high[n] -= 0.0002 * q;
    });
  }
  // A few wide black breaks, where a twig was or the paper split.
  for (let i = 0; i < Math.round(9 * area); i++) {
    const x = rnd() * w, y = rnd() * h;
    for (let j = 0; j < 5; j++) {
      _bkDash(S, x + (rnd() - 0.5) * 0.03 / mm, y + (j - 2) * 0.0045 / mm, 0.018 + 0.04 * rnd(), 0.003 + 0.003 * rnd(), rag, dark(1, 0.0016));
    }
  }
  // Slips of paper curling off along their lower edge: a pale lip and its
  // shadow, with the pink of its under face between them.
  for (let i = 0; i < Math.round(75 * area); i++) {
    const x = rnd() * w, y = rnd() * h, a = 0.012 + 0.05 * rnd() * rnd();
    _bkDash(S, x, y, a, 0.0045, rag, (n, q) => { S.high[n] += 0.0020 * q; S.tone[n] = Math.min(S.tone[n], 1 - q); S.mark[n] *= 1 - q; });
    _bkDash(S, x + 1, y - 0.0042 / mm, a * 0.92, 0.0032, rag, (n, q) => { S.bare[n] = Math.max(S.bare[n], q); });
    _bkDash(S, x + 1, y - 0.0066 / mm, a * 0.9, 0.0018, rag, (n, q) => { S.mark[n] = Math.max(S.mark[n], q * 0.7); });
  }
}

// A young birch's or a cherry's: smooth and tight, a fine grain across it and
// short pale pores in lines across the stem.
function _bkPores(S) {
  const { w, h, mm, rnd } = S, N = w * h;
  const big = _bkMix(S, 11, [[1, 2, 5], [0.8, 4, 14]]), line = _bkMix(S, 12, [[1, 3, 60], [0.6, 6, 130]]);
  const rag = _bkMix(S, 13, [[1, 50, 80]]);
  for (let n = 0; n < N; n++) {
    S.tone[n] = 0.75 * _bkStep(0.2, 0.8, big[n]) + 0.35 * (line[n] - 0.5) + 0.12;
    S.bare[n] = 0.35 * _bkStep(0.70, 0.82, line[n]) * _bkStep(0.5, 0.7, big[n]);
    S.high[n] = 0.00010 * (line[n] - 0.5); S.dull[n] = 0.52;
  }
  const many = Math.round(9500 * w * h * mm * mm);
  for (let i = 0; i < many; i++) {
    const a = 0.0020 + 0.0100 * rnd() * rnd(), b = 0.0007 + 0.0006 * rnd();
    _bkDash(S, rnd() * w, rnd() * h, a, b, rag, (n, q) => {
      S.mark[n] = Math.max(S.mark[n], q); S.high[n] += 0.0003 * q; S.dull[n] = 0.52 + 0.4 * q;
    });
  }
}

// A young poplar's bole, a willow's, an alder's: smooth and matt, hardly mottled, with
// hair-thin lines across it, small dots, and a few dark eyes where limbs were.
function _bkSmooth(S) {
  const { w, h, mm, rnd } = S, N = w * h;
  const big = _bkMix(S, 21, [[1, 3, 4], [0.7, 6, 9], [0.4, 15, 22]]), line = _bkMix(S, 22, [[1, 4, 40], [0.5, 9, 90]]);
  const rag = _bkMix(S, 23, [[1, 40, 60], [0.7, 85, 120]]);
  for (let n = 0; n < N; n++) {
    S.tone[n] = _bkStep(0.25, 0.78, big[n]) * 0.85 + 0.3 * (line[n] - 0.5);
    S.high[n] = 0.0007 * (big[n] - 0.5) + 0.0002 * (line[n] - 0.5); S.dull[n] = 0.82;
  }
  const area = w * h * mm * mm, put = (k, deep) => (n, q) => {
    S.mark[n] = Math.max(S.mark[n], q * k); S.high[n] += deep * q; S.dull[n] = 0.92;
  };
  for (let i = 0; i < Math.round(1500 * area); i++) {          // pores, rough to the thumb
    const a = 0.0016 + 0.0035 * rnd() * rnd();
    _bkDash(S, rnd() * w, rnd() * h, a * (1 + rnd()), a, rag, put(0.25 + 0.5 * rnd(), 0.0005));
  }
  for (let i = 0; i < Math.round(130 * area); i++) {           // creases across it, a little bowed
    const x = rnd() * w, y = rnd() * h, a = 0.03 + 0.13 * rnd() * rnd(), bow = 0.14 * (rnd() - 0.5), k = 0.45 + 0.40 * rnd();
    for (let j = -3; j <= 3; j++) {
      _bkDash(S, x + j * a / 6.5 / mm, y + bow * a * j * j / 9 / mm, a / 5, 0.0021 * (1.1 - 0.12 * Math.abs(j)), rag, put(k, -0.0008));
    }
  }
  for (let i = 0; i < Math.max(1, Math.round(6 * area)); i++) { // an eye, with its brow
    const x = rnd() * w, y = rnd() * h, a = 0.030 + 0.035 * rnd();
    // (Two dashes of different lengths, one over the other: an almond and not a brick.)
    _bkDash(S, x, y, a * 1.05, a * 0.30, rag, put(0.95, 0.0012));
    _bkDash(S, x, y, a * 0.60, a * 0.62, rag, put(0.95, 0.0012));
    for (const s of [-1, 1]) {
      for (let j = 0; j < 8; j++) {
        _bkDash(S, x + s * a * (0.15 + 0.21 * j) / mm, y + a * (0.52 - 0.016 * j - 0.017 * j * j) / mm, a * 0.36, 0.0075 - 0.0007 * j, rag, put(0.92 - 0.07 * j, 0.0008));
      }
    }
  }
}

// A mature poplar's: blocks a few centimetres wide and a hand long, ranged up
// the trunk, each rounded off into the ones beside it and standing at its own
// height, its face wrinkled across and coming away in layers. Browner where
// it goes down between two, and dark only in the narrow cleft itself.
function _bkFurrow(S) {
  const { w, h } = S, N = w * h, cx = 9, cy = 3;
  const bx = _bkMix(S, 31, [[1, 5, 3], [0.55, 12, 9], [0.32, 30, 26], [0.16, 80, 70]]);
  const by = _bkMix(S, 32, [[1, 5, 5], [0.55, 12, 16], [0.32, 34, 40], [0.16, 90, 90]]);
  const cell = _bkCells(S, 33, cx, cy, 0.85, bx, by, 1.35);
  const fold = _bkMix(S, 35, [[1, 18, 60], [0.8, 44, 120], [0.55, 110, 230]]), lump = _bkMix(S, 36, [[1, 14, 10], [0.7, 30, 26]]);
  const lay = _bkFlakes(_bkMix(S, 37, [[1, 13, 9], [0.6, 30, 24], [0.4, 66, 60]]), 5, 0.20);
  const gape = _bkMix(S, 38, [[1, 6, 4], [0.8, 14, 10]]), grit = _bkMix(S, 39, [[1, 90, 90], [0.8, 200, 200]]);
  const rnd = mulberry32(40 + S.seed), up = [], hue = [];
  for (let i = 0; i < cx * cy; i++) { up.push(rnd()); hue.push(rnd()); }
  for (let n = 0; n < N; n++) {
    const e = Math.max(0, cell.gap[n] + 0.10 * (grit[n] - 0.5) + 0.08 * (lump[n] - 0.5)), k = 1 - Math.exp(-4.4 * e), id = cell.who[n];
    const cleft = 1 - _bkStep(0.015, 0.045 + 0.13 * _bkStep(0.35, 0.75, gape[n]), e);
    S.high[n] = 0.016 * (k - 1) + 0.009 * (up[id] - 0.5) * k + 0.0052 * (lay[n] - 0.5) * k + 0.0030 * (fold[n] - 0.5)
      + 0.0040 * (lump[n] - 0.5) + 0.0008 * (grit[n] - 0.5);
    S.mark[n] = 0.94 * Math.pow(cleft, 1.3);
    S.tone[n] = 0.35 * hue[id] + 0.45 * _bkStep(0.62, 0.36, lay[n]) + 0.9 * (fold[n] - 0.5) + 0.05;
    S.bare[n] = 0.8 * (1 - _bkStep(0.25, 0.75, k)) * (1 - cleft);
    S.dull[n] = 0.95;
  }
}

// A pine's or a spruce's: thin plates one on another, each its own tone,
// their lower edges lifted off a darker, redder layer.
function _bkPlates(S) {
  const { w, h } = S, N = w * h;
  const bx = _bkMix(S, 41, [[1, 6, 6], [0.6, 15, 15], [0.4, 40, 40], [0.2, 90, 90]]);
  const by = _bkMix(S, 42, [[1, 6, 6], [0.6, 15, 15], [0.4, 40, 40], [0.2, 90, 90]]);
  const big = _bkCells(S, 43, 11, 7, 0.95, bx, by, 2.2);
  const grit = _bkMix(S, 45, [[1, 70, 90], [0.8, 150, 200]]), open = _bkMix(S, 46, [[1, 7, 7], [0.8, 18, 18]]);
  const lay = _bkFlakes(_bkMix(S, 47, [[1, 10, 9], [0.8, 23, 21], [0.55, 55, 50]]), 8, 0.30);
  const rnd = mulberry32(48 + S.seed), t1 = [];
  for (let i = 0; i < 77; i++) t1.push(rnd());
  for (let n = 0; n < N; n++) {
    const a = 1 - _bkStep(0.0, 0.10 + 0.20 * open[n], big.gap[n] + 0.14 * (grit[n] - 0.5)), p = t1[big.who[n]];
    S.high[n] = -0.0052 * a + 0.0022 * p + 0.0070 * (lay[n] - 0.5) + 0.0007 * (grit[n] - 0.5);
    S.mark[n] = 0.95 * Math.pow(a, 1.5);
    S.tone[n] = 0.45 * p + 0.54 * _bkStep(0.65, 0.35, lay[n]) + 0.4 * (grit[n] - 0.5);
    // Where a flake has just come away the layer under it is redder.
    S.bare[n] = 0.8 * _bkStep(0.40, 0.30, lay[n]) * (1 - a) * _bkStep(0.35, 0.65, open[n]);
    S.dull[n] = 0.92;
  }
}

// A juniper's, an old currant's: long flat strips peeling lengthwise, torn
// across here and there, the newer layer redder between them.
function _bkStrips(S) {
  const { w, h } = S, N = w * h;
  const bx = _bkMix(S, 51, [[1, 4, 3], [0.5, 10, 6], [0.3, 26, 12]]), by = _bkMix(S, 52, [[1, 9, 5]]);
  const wide = _bkCells(S, 53, 14, 1, 0.95, bx, by, 1.1), thin = _bkCells(S, 54, 40, 3, 0.95, bx, by, 1.6);
  const fibre = _bkMix(S, 55, [[1, 90, 6], [0.8, 200, 10]]), torn = _bkMix(S, 56, [[1, 18, 5], [0.7, 45, 12], [0.4, 110, 30]]);
  const rnd = mulberry32(57 + S.seed), t1 = [], t2 = [];
  for (let i = 0; i < 14; i++) t1.push(rnd());
  for (let i = 0; i < 120; i++) t2.push(rnd());
  for (let n = 0; n < N; n++) {
    const a = 1 - _bkStep(0.03, 0.24, wide.gap[n] + 0.10 * (fibre[n] - 0.5)), b = 1 - _bkStep(0.02, 0.22, thin.gap[n]);
    const p = t1[wide.who[n]], q = t2[thin.who[n]], gone = _bkStep(0.585, 0.62, torn[n] + 0.14 * (q - 0.5));
    S.high[n] = 0.0030 * p + 0.0014 * q - 0.0022 * a - 0.0009 * b - 0.0014 * gone + 0.0009 * (fibre[n] - 0.5);
    S.mark[n] = Math.min(1, 0.85 * a * a + 0.45 * b * b);
    S.tone[n] = 0.40 * p + 0.3 * q + 0.9 * (fibre[n] - 0.5) + 0.15;
    S.bare[n] = 0.7 * gone * (1 - a);
    S.dull[n] = 0.93;
  }
}

// The foot of an old birch or aspen: the smooth bark broken into rough dark
// blocks, with rags of it left between them.
function _bkOld(S) {
  const { w, h } = S, N = w * h;
  const bx = _bkMix(S, 61, [[1, 5, 5], [0.7, 13, 13], [0.45, 36, 36], [0.2, 90, 90]]);
  const by = _bkMix(S, 62, [[1, 5, 7], [0.7, 13, 19], [0.45, 36, 50], [0.2, 90, 90]]);
  const cell = _bkCells(S, 63, 8, 6, 0.95, bx, by, 2.4);
  const rag = _bkMix(S, 65, [[1, 5, 6], [0.8, 12, 24], [0.7, 28, 72], [0.3, 70, 150]]);
  const grit = _bkMix(S, 66, [[1, 60, 80], [0.8, 140, 180]]), open = _bkMix(S, 67, [[1, 6, 6], [0.8, 14, 16]]);
  const lay = _bkFlakes(_bkMix(S, 68, [[1, 8, 14], [0.8, 18, 40], [0.6, 44, 90]]), 7, 0.35);
  for (let n = 0; n < N; n++) {
    const a = 1 - _bkStep(0.0, 0.14 + 0.36 * open[n], cell.gap[n] + 0.18 * (grit[n] - 0.5));
    const left = _bkStep(0.555, 0.60, rag[n]) * (1 - _bkStep(0.2, 0.5, a));
    S.high[n] = -0.011 * a + 0.0075 * (lay[n] - 0.5) + 0.0024 * (grit[n] - 0.5) + 0.0015 * left;
    S.mark[n] = Math.pow(a, 1.2) * (1 - 0.7 * left);
    S.tone[n] = 0.85 * _bkStep(0.65, 0.35, lay[n]) + 0.6 * (grit[n] - 0.5);
    S.bare[n] = left * (0.75 + 0.25 * grit[n]);      // here: a rag of the old smooth bark
    S.dull[n] = 0.96;
  }
}

// A young shrub's: smooth, faintly striped along its length, with small raised
// pores longer than wide, and a pale ring at each joint.
function _bkStem(S) {
  const { w, h, mm, rnd } = S, N = w * h;
  const along = _bkMix(S, 71, [[1, 9, 2], [0.7, 24, 4]]), big = _bkMix(S, 72, [[1, 2, 5], [0.6, 4, 12]]), rag = _bkMix(S, 73, [[1, 40, 80]]);
  for (let n = 0; n < N; n++) {
    S.tone[n] = 0.7 * _bkStep(0.25, 0.75, big[n]) + 0.4 * (along[n] - 0.5) + 0.1;
    S.high[n] = 0.00008 * (along[n] - 0.5); S.dull[n] = 0.50;
  }
  const many = Math.round(11000 * w * h * mm * mm);
  for (let i = 0; i < many; i++) {
    const b = 0.0008 + 0.0017 * rnd() * rnd();
    _bkDash(S, rnd() * w, rnd() * h, b * (0.5 + 0.3 * rnd()), b, rag, (n, q) => {
      S.mark[n] = Math.max(S.mark[n], 0.8 * q); S.high[n] += 0.0002 * q; S.dull[n] = 0.5 + 0.4 * q;
    });
  }
  const joint = Math.round(h * 0.5);                 // one joint a sheet
  for (let y = -7; y <= 7; y++) {
    for (let x = 0; x < w; x++) {
      const n = (joint + y + Math.round(3 * Math.sin(x * 6.2832 / w * 2)) + h) % h * w + x;
      const k = Math.exp(-(y * y) / 5) * (0.25 + 0.6 * rag[n]);
      S.mark[n] = Math.max(S.mark[n], k); S.high[n] += 0.0006 * Math.exp(-(y * y) / 16);
    }
  }
}

// A grown cherry's bole: satin, fine lines across it like the grain of silk,
// and across them dark pores shaped like a half-shut eye, two or three
// centimetres long, each with pale corky lips standing up round it, some in
// short rows; a pale patch of lichen here and there.
function _bkLens(S) {
  const { w, h, mm, rnd } = S, N = w * h;
  const big = _bkMix(S, 81, [[1, 2, 13], [0.7, 4, 29]]), line = _bkMix(S, 82, [[1, 4, 180], [0.7, 9, 380], [0.4, 30, 500]]);
  const rag = _bkMix(S, 83, [[1, 50, 180], [0.7, 110, 360]]), spot = _bkMix(S, 84, [[1, 4, 13], [0.7, 9, 31], [0.5, 26, 80]]), grit = _bkMix(S, 85, [[1, 140, 320]]);
  for (let n = 0; n < N; n++) {
    const lichen = _bkStep(0.665, 0.70, spot[n]);
    S.tone[n] = 0.8 * _bkStep(0.28, 0.75, big[n]) + 0.55 * (line[n] - 0.5) + 0.06;
    S.bare[n] = lichen * (0.42 + 0.4 * grit[n]);
    S.high[n] = 0.00022 * (line[n] - 0.5) + 0.0006 * (big[n] - 0.5) + 0.0004 * lichen; S.dull[n] = 0.58 + 0.35 * lichen;
  }
  // One of them, `a` metres long: its own dark, and the lips, half as high again.
  const eye = (cx, cy, a, open) => {
    const ra = a / 2 / mm, rb = Math.max(1.2, ra * open), x0 = Math.floor(cx - 1.35 * ra), x1 = Math.ceil(cx + 1.35 * ra);
    for (let y = Math.floor(cy - 2.6 * rb); y <= cy + 2.6 * rb; y++) {
      for (let x = x0; x <= x1; x++) {
        const n = ((y % h) + h) % h * w + ((x % w) + w) % w, u = Math.abs(x - cx) / ra, v = Math.abs(y - cy) / rb;
        const e = u < 1 ? Math.pow(1 - u * u, 0.8) : 0, d = v - e + (rag[n] - 0.5) * 0.55, tip = _bkStep(1.32, 0.9, u);
        const hole = u < 1 ? 1 - _bkStep(-0.22, 0.10, d) : 0, lip = (1 - hole) * tip * (1 - _bkStep(0.25, 0.95, d)) * (0.35 + 0.65 * _bkStep(0.40, 0.62, rag[n]));
        if (hole > 0) {                              // (with a crumb of cork left in it)
          S.mark[n] = Math.max(S.mark[n], hole * (0.96 - 0.55 * _bkStep(0.60, 0.72, grit[n]) * _bkStep(0.5, 0.1, v)));
          S.bare[n] *= 1 - hole; S.high[n] -= 0.0016 * hole; S.dull[n] = 0.95;
        }
        if (lip > 0) { S.bare[n] = Math.max(S.bare[n], 0.27 * lip); S.tone[n] *= 1 - 0.7 * lip; S.high[n] += 0.0014 * lip; S.dull[n] = 0.85; }
      }
    }
  };
  const area = w * h * mm * mm;
  for (let i = 0; i < Math.round(1500 * area); i++) {          // the small ones, a dash of cork each
    const a = 0.003 + 0.007 * rnd() * rnd();
    _bkDash(S, rnd() * w, rnd() * h, a, 0.0012 + 0.0008 * rnd(), rag, (n, q) => { S.bare[n] = Math.max(S.bare[n], 0.45 * q); S.high[n] += 0.0003 * q; });
  }
  for (let i = 0; i < Math.round(290 * area); i++) {
    let x = rnd() * w;
    const y = rnd() * h, run = rnd() < 0.3 ? 2 + Math.floor(rnd() * 2) : 1;
    for (let j = 0; j < run; j++) {
      const a = (0.012 + 0.024 * rnd() * (0.4 + 0.6 * rnd())) * (run > 1 ? 0.8 : 1);
      eye(x, y + (rnd() - 0.5) * 0.004 / mm, a, 0.20 + 0.11 * rnd());
      x += (1.25 * a + 0.003 * rnd()) / mm;
    }
  }
  for (let i = 0; i < Math.round(9 * area); i++) {             // a crack up it
    const x = rnd() * w, y = rnd() * h;
    for (let j = 0; j < 4; j++) {
      _bkDash(S, x + (rnd() - 0.5) * 0.006 / mm, y + j * 0.016 / mm, 0.0022, 0.022, rag, (n, q) => { S.mark[n] = Math.max(S.mark[n], 0.75 * q); S.high[n] -= 0.0012 * q; });
    }
  }
}

// An aspen's bole: chalk-smooth, ringed with fine bowed creases, freckled
// black, and black and broken where each limb was: a ragged scar a hand wide,
// cork standing out of it, cracks running on from both its ends, and the lines
// of the collar bent down over it.
function _bkAspen(S) {
  const { w, h, mm, rnd } = S, N = w * h;
  const big = _bkMix(S, 91, [[1, 3, 5], [0.7, 6, 12], [0.4, 15, 30]]), line = _bkMix(S, 92, [[1, 4, 70], [0.6, 9, 150]]);
  const rag = _bkMix(S, 93, [[1, 40, 60], [0.7, 85, 120]]), tear = _bkMix(S, 94, [[1, 9, 22], [0.8, 20, 50], [0.6, 48, 110]]);
  const cork = _bkMix(S, 95, [[1, 60, 90], [0.8, 130, 200]]);
  for (let n = 0; n < N; n++) {
    S.tone[n] = _bkStep(0.25, 0.78, big[n]) * 0.8 + 0.35 * (line[n] - 0.5);
    S.high[n] = 0.0007 * (big[n] - 0.5) + 0.0003 * (line[n] - 0.5); S.dull[n] = 0.86;
  }
  const area = w * h * mm * mm, put = (k, deep) => (n, q) => {
    S.mark[n] = Math.max(S.mark[n], q * k); S.high[n] += deep * q; S.dull[n] = 0.94;
  };
  // A line across it, bowed by `bow` of its length, thinning to both ends.
  const crease = (x, y, a, bow, thick, k, deep) => {
    const steps = Math.max(5, Math.round(a / 0.012));
    for (let j = 0; j <= steps; j++) {
      const t = 2 * j / steps - 1;
      _bkDash(S, x + t * a / 2 / mm, y + bow * a * t * t / mm, 1.5 * a / steps, thick * (1.1 - 0.75 * Math.abs(t)), rag, put(k * (1 - 0.6 * t * t), deep));
    }
  };
  for (let i = 0; i < Math.round(3600 * area); i++) {          // freckles, most in rows
    const a = 0.0014 + 0.0046 * rnd() * rnd() * rnd(), row = rnd() < 0.3 ? 3 + Math.floor(rnd() * 4) : 1, y = rnd() * h;
    let x = rnd() * w;
    for (let j = 0; j < row; j++) { _bkDash(S, x, y + (rnd() - 0.5) * 0.003 / mm, a * (1 + 0.8 * rnd()), a, rag, put(0.4 + 0.55 * rnd(), 0.0004)); x += (0.004 + 0.008 * rnd()) / mm; }
  }
  for (let i = 0; i < Math.round(70 * area); i++) crease(rnd() * w, rnd() * h, 0.06 + 0.26 * rnd() * rnd(), 0.10 * (rnd() - 0.3), 0.0024, 0.50 + 0.35 * rnd(), -0.0011);
  for (let i = 0; i < Math.round(26 * area); i++) {            // a small one, healed over
    const a = 0.008 + 0.013 * rnd();
    _bkDash(S, rnd() * w, rnd() * h, a * (1.1 + 0.6 * rnd()), a, tear, put(0.95, 0.0016));
  }
  const scars = Math.max(3, Math.round(8.5 * area));
  for (let i = 0; i < scars; i++) {
    // (Each in its own share of the height, or two of the few meet and the rest is bare.)
    const cx = rnd() * w, cy = (i + 0.15 + 0.7 * rnd()) / scars * h, a = 0.070 + 0.075 * rnd(), ra = a / 2 / mm, rb = ra * (0.48 + 0.34 * rnd());
    for (let y = Math.floor(cy - 2.2 * rb); y <= cy + 2.2 * rb; y++) {
      for (let x = Math.floor(cx - 2.4 * ra); x <= cx + 2.4 * ra; x++) {
        const n = ((y % h) + h) % h * w + ((x % w) + w) % w, u = Math.abs(x - cx) / ra, v = Math.abs(y - cy) / rb;
        // (Wide where it is thin: the torn ends run on along the creases.)
        const d = Math.pow(u, 1.5) * (0.42 + 0.9 * v) + Math.pow(v, 1.6) + 2.1 * (tear[n] - 0.5) + 0.7 * (rag[n] - 0.5), q = 1 - _bkStep(0.72, 0.94, d);
        if (q <= 0) continue;
        const crumb = _bkStep(0.50, 0.66, cork[n]) * _bkStep(0.9, 0.3, d);
        S.mark[n] = Math.max(S.mark[n], q * (1 - 0.7 * crumb)); S.bare[n] = Math.max(S.bare[n], 0.8 * crumb * q);
        S.high[n] += q * (0.0014 + 0.0075 * (cork[n] - 0.42)); S.dull[n] = 0.97;
      }
    }
    for (let j = 0; j < 3; j++) crease(cx + 0.2 * (rnd() - 0.5) * ra, cy + (1.15 + 0.40 * j) * rb, a * (1.45 + 0.35 * j), -0.15 + 0.03 * j, 0.0052 - 0.0010 * j, 1 - 0.14 * j, 0.0006);
  }
}

// An elm's or an oak's (V5.02): long flat-topped ridges that wander up the
// trunk, part and join, with a dark cleft between them, split across into
// plates and fibrous up their length. What lies between the zeros of a noise
// drawn out up the trunk, and not cells of their own, as a poplar's are: on a
// bole as stout as these the same few of those stood in rings one over another.
function _bkRidge(S) {
  const { w, h } = S, N = w * h;
  const way = _bkMix(S, 61, [[1, 14, 4], [0.38, 31, 15], [0.16, 70, 48]]), part = _bkMix(S, 62, [[1, 24, 7], [0.4, 52, 26]]);
  const split = _bkMix(S, 63, [[1, 8, 40], [0.5, 25, 90]]), fibre = _bkMix(S, 64, [[1, 64, 9], [0.8, 140, 24]]);
  const lay = _bkFlakes(_bkMix(S, 65, [[1, 13, 14], [0.6, 32, 44]]), 5, 0.22), gape = _bkMix(S, 66, [[1, 5, 6], [0.8, 12, 16]]);
  const grit = _bkMix(S, 67, [[1, 90, 180], [0.8, 200, 400]]), hue = _bkMix(S, 68, [[1, 7, 6], [0.6, 18, 22]]);
  for (let n = 0; n < N; n++) {
    const rag = 0.035 * (grit[n] - 0.5) + 0.03 * (fibre[n] - 0.5), a = Math.max(0, Math.abs(way[n] - 0.5) + rag), b = Math.max(0, Math.abs(part[n] - 0.5) + rag);
    const top = 1 - Math.exp(-17 * a), less = 1 - Math.exp(-22 * b), wide = 0.022 + 0.065 * _bkStep(0.35, 0.72, gape[n]);
    const cleft = 1 - _bkStep(0.3 * wide, wide, a), fine = (1 - _bkStep(0.006, 0.042, b)) * _bkStep(0.36, 0.56, gape[n]);
    const across = (1 - _bkStep(0.004, 0.022, Math.abs(split[n] - 0.5))) * _bkStep(0.45, 0.62, hue[n]) * _bkStep(0.5, 0.85, top);
    S.high[n] = 0.018 * (top - 1) + 0.0085 * (less - 1) * top + 0.0045 * (lay[n] - 0.5) * top + 0.0024 * (fibre[n] - 0.5) - 0.0022 * across + 0.0008 * (grit[n] - 0.5);
    S.mark[n] = Math.min(0.95, 0.94 * Math.pow(cleft, 1.1) + 0.72 * fine * (1 - cleft) + 0.36 * across);
    S.tone[n] = 0.10 + 0.75 * _bkStep(0.66, 0.34, hue[n]) + 0.45 * _bkStep(0.62, 0.36, lay[n]) - 0.15 + 0.7 * (fibre[n] - 0.5);
    S.bare[n] = 0.8 * (1 - _bkStep(0.35, 0.90, top)) * (1 - cleft);
    S.dull[n] = 0.96;
  }
}

// ── one sheet ───────────────────────────────────────────────────────────────

// `T` metres wide, `tall` times as high; `deep` how much of the relief's own
// slope is kept (1: as it is), below 1 where a slope is steeper than a flat
// face can carry.
const BARK_SHEETS = {
  paper:  { T: 0.56, tall: 1, deep: 0.9, paint: _bkPaper },
  pores:  { T: 0.16, tall: 1, deep: 1.0, paint: _bkPores },
  smooth: { T: 0.60, tall: 2, deep: 1.0, paint: _bkSmooth },
  furrow: { T: 0.50, tall: 1, deep: 0.80, paint: _bkFurrow },
  plates: { T: 0.42, tall: 1, deep: 0.8, paint: _bkPlates },
  strips: { T: 0.22, tall: 1, deep: 0.8, paint: _bkStrips },
  old:    { T: 0.56, tall: 1, deep: 0.75, paint: _bkOld },
  stem:   { T: 0.05, tall: 3, deep: 1.0, px: 256, paint: _bkStem },      // (a fifth of a millimetre a texel)
  lens:   { T: 0.44, tall: 2, deep: 1.0, paint: _bkLens },
  aspen:  { T: 0.60, tall: 2, deep: 0.9, paint: _bkAspen },
  ridge:  { T: 0.50, tall: 2, deep: 0.80, paint: _bkRidge },
};

// The bytes of one sheet: `skin` is tone, mark, bare and how high it stands
// (0 to 1 over its own range); `relief` is its normal's two slopes, its
// roughness, and the noise two sheets are blended by.
function barkBytes(name, px) {
  const K = BARK_SHEETS[name], w = px || K.px || BARK_PX, h = w * K.tall, N = w * h;
  const seed = 1009 * (Object.keys(BARK_SHEETS).indexOf(name) + 1);
  const S = { w, h, mm: K.T / w, seed, rnd: mulberry32(seed + 5), tone: new Float32Array(N), mark: new Float32Array(N),
              bare: new Float32Array(N), high: new Float32Array(N), dull: new Float32Array(N) };
  K.paint(S);
  const veil = _bkMix(S, 91, [[1, 4, 4 * K.tall], [0.6, 11, 11 * K.tall], [0.35, 34, 34 * K.tall]]);
  const skin = new Uint8Array(N * 4), relief = new Uint8Array(N * 4), H = S.high;
  let lo = Infinity, hi = -Infinity;
  for (let n = 0; n < N; n++) { if (H[n] < lo) lo = H[n]; if (H[n] > hi) hi = H[n]; }
  const byte = (x) => Math.max(0, Math.min(255, Math.round(x * 255)));
  for (let y = 0; y < h; y++) {
    const up = ((y + 1) % h) * w, dn = ((y + h - 1) % h) * w, at = y * w;
    for (let x = 0; x < w; x++) {
      const n = at + x, r = (x + 1) % w, l = (x + w - 1) % w;
      const gx = -(H[at + r] - H[at + l]) / (2 * S.mm) * K.deep, gy = -(H[up + x] - H[dn + x]) / (2 * S.mm) * K.deep;
      const s = 1 / Math.sqrt(gx * gx + gy * gy + 1), i = n * 4;
      skin[i] = byte(S.tone[n]); skin[i + 1] = byte(S.mark[n]); skin[i + 2] = byte(S.bare[n]);
      skin[i + 3] = byte((H[n] - lo) / Math.max(1e-9, hi - lo));
      relief[i] = byte(gx * s * 0.5 + 0.5); relief[i + 1] = byte(gy * s * 0.5 + 0.5);
      relief[i + 2] = byte(S.dull[n]); relief[i + 3] = byte(_bkStep(0.24, 0.76, veil[n]));
    }
  }
  return { w, h, skin, relief };
}

const _BK_MADE = new Map();
// The two textures of a sheet, painted when first worn; or of `b`, one that a thread has painted (28g-ahead.js).
function barkHas(name) { return _BK_MADE.has(name); }
function barkSheet(name, b) {
  let got = _BK_MADE.get(name);
  if (got) return got;
  b = b || barkBytes(name);
  const tex = (data) => {
    const t = new THREE.DataTexture(data, b.w, b.h, THREE.RGBAFormat, THREE.UnsignedByteType);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
    t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
    return t;
  };
  got = { skin: tex(b.skin), relief: tex(b.relief), T: BARK_SHEETS[name].T, tall: BARK_SHEETS[name].tall };
  _BK_MADE.set(name, got);
  return got;
}

// ── worn round its own stem ─────────────────────────────────────────────────
//
// Every wood vertex of a body the app grows (03d-woody.js, 03e-crowns.js)
// says where it is on ITS stem, as `aWood`: the cosine and sine of its turn
// round it, how many of its own girths along it, and its radius. So a dash
// that runs round a birch's bole runs round a limb that lies level too, at
// its true size on both. Until V4.63 the pattern was looked up from the
// plant's middle, with where the plant stands added before the angle was
// taken: a trunk 5 m from the scene's origin showed 1.4 texels of its bark
// all the way round, and one at the origin (every picture ever taken of one)
// 1,925.
//
// (turn, girths) is the same shape at every thickness, so a sheet goes a
// whole number of times round and has no seam: once round a stem thinner than
// it, 2 times, 4, 8 round a thicker one. Where one number gives way to the
// next the two are blended in patches, by the noise in the sheet.

// The four numbers of a ring of `sides` vertices; `far` is its girths along.
// Where a stem starts along the sheet is its own, or every limb would carry
// the same dashes at its foot.
function woodStart(B) { return (B.wd.length * 0.0618034) % 9; }
function woodGirths(a, b, ra, rb) {
  const d = _lbLen(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / 6.28318;
  return Math.abs(ra - rb) < 1e-6 ? d / Math.max(1e-5, ra) : d * Math.log(ra / rb) / (ra - rb);
}

// ── a twig too thin for a tube ──────────────────────────────────────────────
//
// Until V4.63 it was one flat diamond, seen from one side only: walking round
// a shrub half its twigs were missing and the rest were dark swords, up to
// three times as wide as the twig. It is now a strip of the same two
// triangles that the shader turns to face the eye and lights as if it were
// round. Its four vertices are written flat, for anything that does not (its
// shadow), and say they are a strip by `aWood.x`, their side times
// WOOD_STRIP; the way the twig runs is in their normals (woodFrame).
//
// A strip is drawn at its true thickness. One thinner than a pixel is drawn a
// pixel wide and covers only its own share of it (alpha to coverage), so a
// bare crown across the yard is a soft haze and not dashes.
const WOOD_STRIP = 10, WOOD_COMB = 20;            // a comb: the prickles along a cane

// Wood is drawn after the ground and the soft shadow laid on it (04-quality.js),
// whose own order is one less.
const WOOD_ORDER = 51;

// The way across a twig that runs along `T`, as the shader works it out too.
function _bkAcross(T) {
  const k = _lbLen2(T[2] + 1e-4, T[0]);
  return [(T[2] + 1e-4) / k, 0, -T[0] / k];
}
function woodStrip(B, a, b, ra, rb, shade) {
  const S = _bkAcross(_lbUnit(_lbAdd(b, a, -1))), base = B.pos.length / 3, start = woodStart(B), end = start + woodGirths(a, b, ra, rb);
  for (let k = 0; k < 4; k++) {
    const q = k < 2 ? a : b, r = k < 2 ? ra : rb, s = k % 2 ? 1 : -1;
    B.pos.push(q[0] + S[0] * s * r, q[1], q[2] + S[2] * s * r);
    B.col.push(shade, shade, shade); B.wd.push(s * WOOD_STRIP, 0, k < 2 ? start : end, r);
  }
  B.idx.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
}
// The prickles along a cane, `far` metres of cane before it: one strip as wide
// as they stand out either side, which the shader cuts into prickles (`_bkComb`)
// at the cane's edges, where they are seen. Two triangles for any number.
function woodComb(B, a, b, ra, rb, far) {
  const d = _lbAdd(b, a, -1), S = _bkAcross(_lbUnit(d)), base = B.pos.length / 3, len = _lbLen(d[0], d[1], d[2]);
  for (const [q, along, r] of [[a, far, ra], [b, far + len, rb]]) {
    for (const s of [-1, 1]) {
      B.pos.push(q[0] + S[0] * s * r, q[1], q[2] + S[2] * s * r);
      B.col.push(1, 1, 1); B.wd.push(s * WOOD_COMB, 0, along, r);
    }
  }
  B.idx.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
}

// The wood's own attribute on a finished body, `sxz` what its width was scaled
// by, and each strip laid again on its scaled axis with the way it runs as its
// normal.
function woodFrame(g, B, sxz) {
  const P = g.attributes.position.array, N = g.attributes.normal.array;
  const W = new Float32Array(B.wd.length);
  for (let i = 0; i < W.length; i++) W[i] = i % 4 === 3 ? B.wd[i] * sxz : B.wd[i];
  const mid = (a, b) => [(P[3 * a] + P[3 * b]) / 2, (P[3 * a + 1] + P[3 * b + 1]) / 2, (P[3 * a + 2] + P[3 * b + 2]) / 2];
  for (let i = 0; i < W.length / 4;) {
    const kind = Math.abs(W[4 * i]);
    if (kind < 5) { i++; continue; }
    const A = mid(i, i + 1), E = mid(i + 2, i + 3), T = _lbUnit(_lbAdd(E, A, -1)), S = _bkAcross(T);
    for (let j = 0; j < 4; j++) {
      const q = j < 2 ? A : E, r = Math.sign(W[4 * (i + j)]) * W[4 * (i + j) + 3], at = 3 * (i + j);
      for (let k = 0; k < 3; k++) { P[at + k] = q[k] + S[k] * r; N[at + k] = T[k]; }
    }
    i += 4;
  }
  g.setAttribute('aWood', new THREE.BufferAttribute(W, 4));
}

// What a body's wood wears. A `look` is one sheet with a bark's four colours:
// two for its face, one for the layer under it, one for its marks. `looks`
// run from the thinnest wood to the thickest, each after the first with
// `from`, the two radii (metres) between which it takes over, and `grow` times
// its sheet's own size where that is not once; `foot` is worn
// near the ground by an old trunk, `up` metres up it; `twig` is a plain
// colour, whole at the first radius and gone at the second. A colour is a
// hex, or a number that multiplies the plant's own bark colour (the five
// general classes below).
const BARK_LOOKS = {
  smooth:   { looks: [{ sheet: 'smooth', face: [1.06, 0.88], under: 1.15, mark: 0.42 }] },
  furrowed: { looks: [{ sheet: 'smooth', face: [1.06, 0.90], under: 1.15, mark: 0.55 },
                      { sheet: 'furrow', from: [0.035, 0.085], face: [1.30, 0.90], under: 0.75, mark: 0.30 }] },
  papery:   { looks: [{ sheet: 'pores', face: [0.80, 0.95], under: 1.1, mark: 1.2 },
                      { sheet: 'paper', from: [0.012, 0.030], face: [1.08, 0.92], under: 0.80, mark: 0.10 }] },
  shaggy:   { looks: [{ sheet: 'stem', face: [1.05, 0.88], under: 1.1, mark: 1.25 },
                      { sheet: 'strips', from: [0.004, 0.012], face: [1.18, 0.82], under: 0.95, mark: 0.32 }] },
  scaly:    { looks: [{ sheet: 'smooth', face: [1.06, 0.88], under: 1.1, mark: 0.6 },
                      { sheet: 'plates', from: [0.030, 0.075], face: [1.22, 0.86], under: 1.05, mark: 0.30 }] },
};
for (const k in BARK_LOOKS) BARK_LOOKS[k].key = k;

// A look's colour as its three numbers.
const _bkRgb = (c) => {
  if (typeof c === 'number') return [0, 1, 2].map(() => Number(c.toFixed(4)));
  const q = new THREE.Color(c);
  return [q.r, q.g, q.b].map((x) => Number(x.toFixed(5)));
};

const _BK_FRAG = [
  'varying vec4 vWood;', 'varying float vWoodUp;', 'varying float vWoodThin;', 'uniform float uBkSnow;',
  'vec4 bkS, bkR; vec2 bkTilt = vec2(0.0), bkDx = vec2(0.0), bkDy = vec2(0.0); float bkDull = 0.9;',
  // One sheet round a stem of this girth, the two nearest numbers of turns in patches.
  'void bkRead(sampler2D skin, sampler2D rel, float T, float tall, vec2 at, float girth) {',
  '  float o = log2(max(girth / T, 1.0)), n = exp2(floor(o));',
  '  vec2 s = vec2(n, n / tall);',
  '  bkS = textureGrad(skin, at * s, bkDx * s, bkDy * s);',
  '  bkR = textureGrad(rel, at * s, bkDx * s, bkDy * s);',
  '  float w = smoothstep(-0.16, 0.16, fract(o) - 0.5 + (bkR.a - 0.5) * 0.62);',
  '  if (w > 0.004) {',
  '    s *= 2.0;',
  '    bkS = mix(bkS, textureGrad(skin, at * s, bkDx * s, bkDy * s), w);',
  '    bkR = mix(bkR, textureGrad(rel, at * s, bkDx * s, bkDy * s), w);',
  '  }',
  '}',
  'vec3 bkPaint(vec3 a, vec3 b, vec3 under, vec3 mark) {',
  '  return mix(mix(mix(a, b, bkS.r), under, bkS.b), mark, bkS.g);',
  '}',
  // How far a look has taken over, in patches: 0 before it starts, 1 when it
  // is done. The patches are the sheet's soft noise at two lengths that never
  // come round together: read with the sheet, it was the one patch again at
  // every turn up a thin limb, as the links of a chain.
  'float bkOver(float t, sampler2D rel, vec2 at, float tall) {',
  '  if (t >= 1.0) return 1.0;',
  '  vec2 p = vec2(1.0, 0.41 / tall), q = vec2(2.0, 0.153 / tall);',
  '  float n = 0.7 * smoothstep(0.6, 1.4, textureGrad(rel, at * p, bkDx * p, bkDy * p).a + textureGrad(rel, at * q + 0.37, bkDx * q, bkDy * q).a);',
  '  return smoothstep(n, n + 0.3, t);',
  '}',
].join('\n');

// How many pixels high the picture being drawn is (set by the material as it is drawn).
const BARK_VIEW = { value: 800 };

const _BK_VERT = ['attribute vec4 aWood;', 'uniform float uBkView;', 'uniform float uBkComb;', 'varying vec4 vWood;', 'varying float vWoodUp;',
                  'varying float vWoodThin;', ''].join('\n');
const _BK_VERT_AT = [
  '#include <begin_vertex>',
  'float bkWide = 1.0, bkTall = 1.0, bkOwn = 0.0, bkSide = sign(aWood.x), bkKind = abs(aWood.x);',
  '#ifdef USE_INSTANCING',
  '  bkWide = length(instanceMatrix[0].xyz); bkTall = length(instanceMatrix[1].xyz);',
  '  bkOwn = fract(dot(instanceMatrix[3].xz, vec2(0.3719, 0.7253))) * 7.0;',          // no two the same
  '#endif',
  'vWood = vec4(aWood.xy, aWood.z + bkOwn, aWood.w * bkWide);',
  'vWoodUp = position.y * bkTall; vWoodThin = 1.0;',
  // What stands off a bark is not there on wood too thin to carry it (22e-woodybark.js).
  'if (aWood.w < 0.0 && -aWood.w * bkWide < 1.0) transformed = vec3(0.0);',
  // A strip: back to the twig's axis, to be laid across it below, facing the eye.
  'if (bkKind > 5.0) {',
  '  transformed -= normalize(vec3(normal.z + 1e-4, 0.0, -normal.x)) * bkSide * aWood.w;',
  '  vWood = vec4(0.5, 0.87 * bkSide, vWood.z, vWood.w);',
  '}'].join('\n');
// (`uBkComb`: how far a cane's longest prickle stands out, metres; applyBark.)
const _BK_VERT_FACE = [
  '#include <project_vertex>',
  'if (bkKind > 5.0) {',
  '  vec3 bkT = normal;',
  '  #ifdef USE_INSTANCING',
  '  bkT = mat3(instanceMatrix) * bkT;',
  '  #endif',
  '  bkT = normalize(mat3(modelViewMatrix) * bkT);',
  '  vec3 bkEye = isOrthographic ? vec3(0.0, 0.0, 1.0) : normalize(-mvPosition.xyz), bkS = cross(bkT, bkEye);',
  '  float bkL = length(bkS), bkFar = isOrthographic ? 1.0 : max(0.01, -mvPosition.z);',
  '  bkS = bkL > 1e-4 ? bkS / bkL : vec3(1.0, 0.0, 0.0);',
  // Half a pixel and a little, in metres where the twig is.
  '  float bkR = aWood.w * bkWide, bkLeast = 1.1 * bkFar / (projectionMatrix[1][1] * uBkView);',
  '  if (bkKind > 15.0) {',                                  // a comb: how far across it, the cane's own radius, how far along, and its mark
  '    vWood = vec4(bkSide * (bkR + uBkComb), bkR, aWood.z * bkTall + bkOwn, -2.0); bkR += uBkComb;',
  '  } else if (bkR < bkLeast) { vWoodThin = clamp(bkR / bkLeast, 0.25, 1.0); bkR = bkLeast; }',
  '  mvPosition.xyz += bkS * bkSide * bkR;',
  '  gl_Position = projectionMatrix * mvPosition;',
  '  vNormal = normalize(bkS * bkSide * 0.87 + cross(bkS, bkT) * 0.5);',
  '}'].join('\n');

// A comb cut into its prickles: one in each stretch of cane `every` long and on
// each side, its own length and place, a little turned down, tapering to a
// point. Finer than the screen can draw they are the haze they add up to.
// (`num`: writes a number down where the program will find it, and says where that is; `per`: for
// what is to be divided by it: barkWords.)
function _bkComb(K, num, per) {
  const f = (x) => num(x, 6);
  const c = new THREE.Color(K.hex), all = f(2 * K.wide / K.every * 1.5);
  return ['if (vWood.w < -1.5) {',
    '  float cbOut = abs(vWood.x) - vWood.y, cbSide = vWood.x < 0.0 ? 0.0 : 17.0;',
    '  float cbAt = vWood.z * ' + per(K.every, 6) + ' + cbOut * ' + f(0.35 / K.every) + ' + cbSide * 0.29, cbNo = floor(cbAt);',
    '  vec3 cbH = fract(sin(vec3(cbNo + cbSide) * vec3(12.9898, 78.233, 39.425)) * 43758.5453);',
    '  float cbLong = mix(' + f(K.len[0]) + ', ' + f(K.len[1]) + ', cbH.x), cbX = abs(cbAt - cbNo - 0.5 - (cbH.y - 0.5) * 0.5) * ' + f(K.every) + ';',
    '  float cbPx = max(1e-6, length(vec2(length(dFdx(vWood.xz)), length(dFdy(vWood.xz)))) * 0.7);',
    '  float cbHalf = ' + f(K.wide) + ' * max(0.0, 1.0 - cbOut / cbLong);',
    '  float cbOne = clamp(0.5 + (cbHalf - cbX) / cbPx, 0.0, 1.0) * min(1.0, 2.0 * cbHalf / cbPx);',
    '  float cbMany = ' + all + ' * max(0.0, 1.0 - cbOut * ' + per(0.5 * (K.len[0] + K.len[1]), 6) + ');',
    '  float cbA = cbOut < 0.0 ? 0.0 : mix(cbOne, cbMany, smoothstep(0.35, 0.9, cbPx * ' + per(K.every, 6) + '));',
    '  if (cbA < 0.04) discard;',
    '  diffuseColor = vec4(' + [c.r, c.g, c.b].map(x => num(x, 4)).join(', ') + ', cbA); diffuseColor.rgb *= 0.75 + 0.5 * cbH.z;',
    '}'];
}

// What a program says of a bark, `spec` as BARK_LOOKS' rows: its `text`, the
// `sheets` it reads, in their order, and its `numbers`, which are handed to it in
// one list (`uBk`) and not written into it (01b-surface.js). So barks that are put
// together the same way are one program, whatever their colours and girths: `key`
// tells the ways apart, being drawn from the text itself. (`per`: what is divided by a
// number is handed its inverse and multiplied, as a compiler does with one that is
// written in: it is quicker, and the same to the last bit.)
const _BK_WORDS = new Map();             // spec.key -> {text, sheets, numbers, key}
function barkWords(spec) {
  let w = _BK_WORDS.get(spec.key);
  if (w) return w;
  const sheets = [], numbers = [], id = (name) => {
    let i = sheets.indexOf(name);
    if (i < 0) { i = sheets.length; sheets.push(name); }
    return i;
  };
  const put_ = (v) => { const i = numbers.push(v) - 1; return 'uBk[' + (i >> 2) + '].' + 'xyzw'[i & 3]; };
  const num = (x, places) => put_(Number(x.toFixed(places || 5))), per = (x, places) => put_(1 / Math.fround(Number(x.toFixed(places || 5))));
  const vec = (c) => 'vec3(' + _bkRgb(c).map((x) => num(x)).join(', ') + ')';
  const read = (L) => {
    const K = BARK_SHEETS[L.sheet], i = id(L.sheet);
    return 'bkRead(uBkSkin' + i + ', uBkRel' + i + ', ' + num(K.T * (L.grow || 1)) + ', ' + num(K.tall) + ', bkAt, bkGirth);';
  };
  const paint = (L) => 'bkPaint(' + [L.face[0], L.face[1], L.under, L.mark].map(vec).join(', ') + ')';
  const lg = (r) => num(Math.log2(r));
  const span = (L) => 'clamp((bkLog - ' + lg(L.from[0]) + ') * ' + per(Math.log2(L.from[1] / L.from[0])) + ', 0.0, 1.0)';
  const over = (L) => 'bkOver(bkT, uBkRel' + id(L.sheet) + ', bkAt, ' + num(BARK_SHEETS[L.sheet].tall) + ')';
  const put = 'bkCol = mix(bkCol, bkNew, bkW); bkTilt = mix(bkTilt, bkR.xy * 2.0 - 1.0, bkW); bkDull = mix(bkDull, bkR.z, bkW);';
  const code = ['if (vWood.w > 0.0) {',
    '  vec2 bkAt = vec2(atan(vWood.y, vWood.x) * 0.15915494, vWood.z);',
    // The turn jumps by one where it closes: the step a texel takes there is not that jump.
    '  bkDx = dFdx(bkAt); bkDy = dFdy(bkAt);',
    '  bkDx.x -= floor(bkDx.x + 0.5); bkDy.x -= floor(bkDy.x + 0.5);',
    '  float bkRad = vWood.w, bkGirth = 6.2831853 * bkRad, bkLog = log2(bkRad), bkT, bkW;',
    '  vec3 bkCol = vec3(1.0), bkNew;'];
  spec.looks.forEach((L, i) => {
    if (!i) {
      // The thinnest wood's is not read where the next has wholly taken over.
      const next = spec.looks[1];
      code.push('  ' + (next ? 'if (' + span(next) + ' < 1.0) ' : '') + '{ ' + read(L) + ' bkNew = ' + paint(L) + '; bkW = 1.0; ' + put + ' }');
    } else {
      code.push('  bkT = ' + span(L) + ';',
                '  if (bkT > 0.0) { ' + read(L) + ' bkNew = ' + paint(L) + '; bkW = ' + over(L) + '; ' + put + ' }');
    }
  });
  if (spec.foot) {
    const L = spec.foot;
    code.push('  bkT = ' + span(L) + ' * clamp(1.25 * (1.0 - vWoodUp * ' + per(L.up) + '), 0.0, 1.0);',
              '  if (bkT > 0.0) { ' + read(L) + ' bkNew = ' + paint(L) + '; bkW = ' + over(L) + '; ' + put + ' }');
  }
  if (spec.twig) {
    code.push('  bkW = 1.0 - smoothstep(' + num(spec.twig[1]) + ', ' + num(spec.twig[2]) + ', bkRad);',
              '  bkCol = mix(bkCol, ' + vec(spec.twig[0]) + ', bkW); bkTilt *= 1.0 - bkW; bkDull = mix(bkDull, 0.85, bkW);');
  }
  // `lift`: the stems are shaded darker than one toward the plant's middle, so
  // a colour read off a photograph is given that back.
  code.push('  diffuseColor.rgb *= bkCol' + (spec.lift ? ' * ' + num(spec.lift) : '') + ';', '}',
            'diffuseColor.a = vWoodThin;', ...(spec.prickles ? _bkComb(spec.prickles, num, per) : []));
  const list = new Float32Array(4 * Math.ceil(numbers.length / 4)), text = code.join('\n');
  list.set(numbers);
  let mark = 5381;
  for (let i = 0; i < text.length; i++) mark = Math.imul(mark, 33) ^ text.charCodeAt(i);
  w = { text: text, sheets: sheets, numbers: list, key: sheets.length + '.' + list.length / 4 + '.' + text.length + '.' + (mark >>> 0).toString(36) };
  _BK_WORDS.set(spec.key, w);
  return w;
}
// Put a bark on a compiling material.
function applyBark(shader, spec) {
  const { text, sheets, numbers } = barkWords(spec);
  sheets.forEach((name, i) => {
    const t = barkSheet(name);
    shader.uniforms['uBkSkin' + i] = { value: t.skin };
    shader.uniforms['uBkRel' + i] = { value: t.relief };
  });
  shader.uniforms.uBk = { value: numbers }; shader.uniforms.uBkComb = { value: spec.prickles ? Number(spec.prickles.len[1].toFixed(5)) : 0 };
  shader.uniforms.uBkView = BARK_VIEW; shader.uniforms.uBkSnow = typeof SNOW_ON !== 'undefined' ? SNOW_ON : { value: 0 };      // 02j-snow.js
  shader.vertexShader = _BK_VERT + shader.vertexShader
    .replace('#include <begin_vertex>', _BK_VERT_AT).replace('#include <project_vertex>', _BK_VERT_FACE);
  shader.fragmentShader = sheets.map((n, i) => 'uniform sampler2D uBkSkin' + i + ';\nuniform sampler2D uBkRel' + i + ';\n').join('')
    + 'uniform vec4 uBk[' + numbers.length / 4 + '];\n' + _BK_FRAG + '\n' + shader.fragmentShader
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + text)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nif (vWood.w > 0.0) roughnessFactor = bkDull;')
      // Its relief, lit: the sheet's slopes on the stem's own face, by how the turn and the length run on the screen.
      .replace('#include <normal_fragment_maps>', ['#include <normal_fragment_maps>', '{',
        '  vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition), n = normal;',
        '  vec3 a = cross(q1, n), b = cross(n, q0);',
        '  vec3 T = a * bkDx.x + b * bkDy.x, B = a * bkDx.y + b * bkDy.y;',
        '  float t2 = dot(T, T), b2 = dot(B, B);',
        '  if (t2 > 0.0 && b2 > 0.0) normal = normalize(n + (T * inversesqrt(t2) * bkTilt.x + B * inversesqrt(b2) * bkTilt.y)',
        '                                               / max(0.35, sqrt(max(0.0, 1.0 - dot(bkTilt, bkTilt)))));',
        // Snow lies along the top of a limb (V4.83), and on no twig.
        '  if (uBkSnow > 0.0 && vWood.w > 0.0) {',
        '    float bkLies = uBkSnow * smoothstep(0.5, 0.78, dot(n, (viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz) + 0.1 * (bkTilt.x + bkTilt.y)) * smoothstep(0.004, 0.012, vWood.w);',
        '    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.78, 0.82, 0.88), bkLies);', '  }', '}'].join('\n'));
}

window.barkBytes = barkBytes;
window.BARK_SHEETS = BARK_SHEETS;
window.BARK_LOOKS = BARK_LOOKS;
