// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Giant hyssop, made by hand (V4.50, F369) ────────────────────────────────
//
// *Agastache foeniculum*. The owner, on the reference page, 21 December 2026:
// *"This plant belongs in the mint family so it's leaves should be opposite
// on the stem. The flower also needs work. It also appears to me that each
// stem has 1 to a few flowers but that there should be more stems for
// multiple flowers (They do no all come off of 1). The "fruit" is really the
// dried out flower/seedhead which gradually turns brown."*
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the spike** (354283847, 295805876, 417901162, 416802903): a dense
//     upright brush 5 to 9 cm long at the tip of a stem, sometimes a smaller
//     one or two from the pair of leaves below it. It is whorl on whorl of
//     narrow calyx cups, violet at their teeth, and from them small lavender
//     two-lipped flowers with their stamens standing well out, so it is
//     fuzzy all over;
//   * **after flowering** (324605928): the flowers drop and the cups stay and
//     turn rust brown, from the foot of the spike upward;
//   * **the leaf** (136942199, 211115026): in opposite pairs, each pair
//     square to the last, on a square stem; a pointed oval 5 to 8 cm long,
//     coarsely saw-toothed, bright green, on a short stalk.
//
// **Through the year**, from the months recorded for it (flowering July to
// September): leafy stems; green spikes in June; in flower; in September the
// foot of each spike brown and its top still in flower; all brown in
// October; the dry stems holding them through the winter.
//
// Estimates, stated (P9): the stems of a grown plant (nine: the owner asks
// for more stems with a few spikes each where the catalogue's 24 spikes came
// off six), the cups drawn on a spike (about 130), and every colour here,
// read off the photographs by eye and by the owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        cup0: handRgb('#7f9a62'), cup1: handRgb('#7a5a9c'), flower: handRgb('#a99be0'), lip: handRgb('#b9aeea'),
        stamen: handRgb('#e6def4'), rust0: handRgb('#765238'), rust1: handRgb('#93704e'), dry: handRgb('#5a493c'),
        stem0: handRgb('#6f7f52'), stem1: handRgb('#86995e'),
      };
    }
    return K;
  }

  // A spike on the line `pts` (its own axis): `len` long, `rad` to the cups'
  // tips. `open` is the share of its cups with a flower out; `rust` the share
  // of it, from the foot, already brown.
  function spike(B, o, ax, len, rad, open, rust, dry, rnd) {
    const C = colours();
    if (!B.whole()) {
      // Far off: its shape in its colour, a little violet standing off it.
      const n = 5, prof = [];
      for (let i = 0; i <= n; i++) prof.push([len * i / n, rad * 0.85 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.12 + 0.9 * i / n)), 0.5)]);
      prof.push([len * 1.04, 0]);
      handLathe(B.pig, o, ax, prof, 6, (k) => handLit(dry ? C.dry : k < rust ? C.rust1 : open ? handMix(C.cup1, C.flower, 0.6) : handMix(C.cup0, C.cup1, 0.4), 0.3));
      return;
    }
    handTube(B.pig, [o, _hdAdd(o, _hdMul(ax, len))], rad * 0.16, 4, handLit(dry ? C.dry : C.stem1, 0.1));
    const rings = Math.max(6, Math.round(len / 0.0055)), per = 9;
    for (let i = 0; i < rings; i++) {
      const k = (i + 0.5) / rings, at = _hdAdd(o, _hdMul(ax, len * k));
      const fat = Math.pow(Math.sin(Math.PI * Math.min(1, 0.14 + 0.88 * k)), 0.5);
      const brown = dry || k < rust;
      for (let j = 0; j < per; j++) {
        const f = handRing(ax, j * 6.2832 / per + i * 0.35 + (rnd() - 0.5) * 0.2, 1.0 + 0.25 * rnd());
        const tip = _hdAdd(at, _hdMul(f.t, rad * fat * (0.82 + 0.2 * rnd())));
        // The calyx: a narrow cup, violet at its teeth.
        handTube(B.pig, [_hdAdd(at, _hdMul(f.t, rad * 0.12)), tip], (x) => rad * (0.07 + 0.06 * x), 3,
                 (x) => handLit(dry ? C.dry : brown ? handMix(C.rust0, C.rust1, x) : handMix(C.cup0, C.cup1, x), 0.25));
        if (brown || rnd() > open) continue;
        // The flower: a short tube, two lips, stamens well out of it.
        const e = handSheet(B.pig, tip, f.t, f.n, { len: rad * 0.42, wid: rad * 0.2, rows: 2, cols: 1,
                                                    profile: handOutline(0.7, 0.5, 0.6, 1), bend: [0, -0.4],
                                                    col: (x) => handLit(handMix(C.flower, C.lip, x), 0.8) });
        handSheet(B.pig, e.at, e.dir, e.up, { len: rad * 0.5, wid: rad * 0.03, rows: 1, cols: 1, profile: () => 1,
                                              col: () => handLit(C.stamen, 0.6) });
      }
    }
  }

  // What each spike is doing by stage: [share of flowers out, share gone brown].
  const STAGES = {
    leaf:   null,
    budded: [0, 0],
    flower: [0.6, 0],
    full:   [0.75, 0],
    late:   [0.45, 0.6],
    seed:   [0, 1],
    dry:    [0, 1],
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const what = STAGES[st], dry = st === 'dry';
    const stems = B.n(o.v ? 8 : 9, 6), leafLen = Math.min(0.075, H * 0.09), long = Math.min(0.085, H * 0.1);
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * 0.3 * out, 0, Math.sin(az) * W * 0.3 * out];
      const d0 = handDir(az, 1.571 - 0.04 - 0.12 * out);
      const tall = H * (0.78 + 0.2 * rnd()), body = tall - (what ? long : 0);
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.7)), body, B.n(6, 3), 1);
      // Square, as a mint's is.
      handTube(B.pig, pts, (k) => 0.0024 - 0.001 * k, 4, (k) => {
        const c = dry ? C.dry : handMix(C.stem0, C.stem1, k), v = 0.62 + 0.38 * Math.min(1, k * 4);
        return [c[0] * v, c[1] * v, c[2] * v, 0.1];
      });
      if (!dry) {
        handLeaves(B, pts, { n: B.n(9, 6), from: 0.12, to: 0.95, per: 2, turn: 1.571, lean: 1.0, leaf: (k) => {
          const l = leafLen * (k < 0.25 ? 0.75 : 1 - 0.5 * Math.pow(Math.max(0, k - 0.45) / 0.55, 1.4)) * (0.9 + 0.2 * rnd());
          return { len: l, wid: l * 0.52 * B.n(1, 1.3), stalk: l * 0.14, peak: 0.3, foot: 0.4, tip: 1.3, teeth: 7, rise: 0.1,
                   droop: 0.4 + 0.35 * rnd(), fold: 0.4, shade: (0.8 + 0.25 * rnd()) * (0.78 + 0.22 * k), rows: 7, cols: 2 };
        } }, rnd);
      }
      if (!what) continue;
      const top = handAlong(pts, 1);
      spike(B, top.at, top.dir, long * (0.8 + 0.3 * rnd()) * (st === 'budded' ? 0.6 : 1), 0.011 * (st === 'budded' ? 0.7 : 1),
            what[0], what[1], dry, rnd);
      // One stem in two carries a smaller spike or two from the pair of leaves below.
      for (let s = 0; s < (i % 2 ? 0 : 1 + (i % 4 === 0 ? 1 : 0)); s++) {
        const q = handAlong(pts, 0.9), f = handRing(q.dir, s * 3.1416 + i, 0.5);
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.6)), long * 0.7, 2, 1);
        handTube(B.pig, sp, 0.0011, 4, handLit(dry ? C.dry : C.stem1, 0.1));
        const e = handAlong(sp, 1);
        spike(B, e.at, e.dir, long * 0.5 * (st === 'budded' ? 0.6 : 1), 0.009 * (st === 'budded' ? 0.7 : 1),
              what[0], what[1], dry, rnd);
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 9);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.3) return 'flower';
    if (ph < 0.8) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  HAND_MODELS['agastache foeniculum'] = {
    key: 'agastache foeniculum', variants: 2, leaf: '#6c9a50', stage: stage, build: build,
    rises: { leaf: true, budded: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
