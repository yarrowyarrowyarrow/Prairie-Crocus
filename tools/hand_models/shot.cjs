// tools/hand_models/shot.cjs — photograph scenes through the real 3D viewer.
//
//   node shot.cjs <base url> <job.json>
//
// job: {px, shots: [{name, scene (a URL under the base), at, looks_at, fov, out}]}; a shot may
// have its own `px`, and be `tall` pixels high where it is not square.
// One page for the whole job, Detail at Lifelike (or the job's `quality`), each
// picture taken by the viewer's own permaSnapshot. Run by shoot.py; see README.md.
// `draw` 'parts' and 'pictures' are for a tree's or a shrub's parts made by
// hand (html/scene3d/22k-woodyparts.js): every part itself whatever its
// distance, or none (its picture, even close to), for a side by side.
// `still` holds the air still for each picture: the wind's clock is the
// wall's, and the top of a 5 m shrub swings by more than the 0.3 m its close
// camera stands off, so the same camera framed another picture every run and
// a "before" never had its leaves where the "after" has them.
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const [base, jobFile] = process.argv.slice(2);
  const job = JSON.parse(fs.readFileSync(jobFile, 'utf8'));
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-gpu-sandbox', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const page = await browser.newPage({ viewport: { width: job.px, height: job.px } });
  const errors = [];
  page.on('pageerror', (e) => errors.push('PAGEERROR ' + e.message));
  // Drawn in software the viewer would step its own Detail down mid-shoot
  // (28-adapt.js): the timer that does it is not started.
  await page.addInitScript(() => {
    const start = window.setInterval;
    window.setInterval = function (fn, ms, ...rest) {
      if (typeof fn === 'function' && String(fn).indexOf('nextRung') >= 0) return 0;
      return start.call(window, fn, ms, ...rest);
    };
  });
  await page.goto(base + '/scene3d.html');
  await page.waitForFunction(() => typeof window.permaSetScene === 'function'
    && typeof window.permaShowView === 'function' && typeof moveCamera === 'function', null, { timeout: 120000 });
  let shown = null;
  for (const s of job.shots) {
    if (s.scene !== shown) {
      const scene = await (await fetch(base + s.scene)).json();
      await page.evaluate(([sc, draw, quality]) => {
        // 'light': the cards off, so the light plant is what a distance shows (as before V4.54).
        // 'cut': the cards cut out, as on a canvas with one sample a pixel (and as before V4.56).
        if (typeof HAND_CARD !== 'undefined') { HAND_CARD.on = draw !== 'light'; HAND_CARD.soft = draw === 'cut' ? false : null; }
        window.permaSetQuality(quality); window.permaSetScene(sc);
      }, [scene, job.draw || '', job.quality || 2]);
      await page.waitForFunction(() => window.permaModelsReady(), null, { timeout: 120000 });
      await page.waitForTimeout(500);
      shown = s.scene;
    }
    const got = await page.evaluate((s) => {
      // `draw`: 'whole' has every made plant drawn whole whatever its distance,
      // 'far' none (its cards, even close to), 'light' none and no cards.
      if (typeof HAND_NEAR !== 'undefined') {
        if (!window.__reach0) window.__reach0 = HAND_NEAR.reach.slice();
        HAND_NEAR.reach = s.draw === 'whole' ? [0, 1e6, 1e6] : (s.draw === 'far' || s.draw === 'cut') ? [0, 0, 0] : window.__reach0.slice();
        if (s.draw === 'whole') { if (!window.__tris0) window.__tris0 = HAND_NEAR.tris.slice(); HAND_NEAR.tris = [0, 1e9, 1e9]; }
        else if (window.__tris0) HAND_NEAR.tris = window.__tris0.slice();
      }
      // A woody plant's parts: all themselves (the nearest in full, the rest in
      // their lighter build), or all their pictures.
      if (typeof WOODY_PARTS !== 'undefined') {
        if (!window.__parts0) window.__parts0 = JSON.stringify(WOODY_PARTS);
        Object.assign(WOODY_PARTS, JSON.parse(window.__parts0));
        if (s.draw === 'parts') Object.assign(WOODY_PARTS, { reach: [0, 1e6, 1e6], tris: [0, 1e9, 1e9], near: 1e9, full: 1, pool: [0, 1e6, 1e6] });
        if (s.draw === 'pictures') WOODY_PARTS.reach = [0, 0, 0];
      }
      // `part` (metres): stand that far off ONE part, on the bearing asked for:
      // of the twig ends within 0.6 m of the point asked for, the one standing
      // furthest toward the camera, which nothing is in front of. Where the part
      // would be is worked out from the body and the species' model, so a plant
      // drawn by rule is photographed from the same place as the made one.
      if (s.part && typeof partFrames === 'function') {
        // A vine is photographed on a shrub that may be made by hand too: the vine's part, not its host's (V4.69).
        const made = (lastSceneObj.plants || []).filter((q) => standing(q) && WOODY_MODELS[(q.species || '').toLowerCase()]);
        const p = made.find((q) => q.drawn && q.drawn.habit === 'climbing') || made[0];
        const model = p && WOODY_MODELS[p.species.toLowerCase()], all = p && partFrames(p, sceneMonth, 1, 0, model.over);
        if (all && all.frames.length) {
          // Drawn by rule it is no kind: then the first its model names, which is what the made one standing there is.
          // (`aim` names the part a row wants looked at; else the first it carries this month.)
          const kind = woodyKindOf(p) || (model.kinds || [''])[0], on = (q) => q.stage(p, sceneMonth, kind);
          const part = model.parts.find((q) => q.name === s.aim && on(q)) || model.parts.find(on) || model.parts[0], stage = on(part);
          const of = (x, d, q) => (typeof x === 'function' ? x(q ? on(q) : stage, kind) : x == null ? d : x);
          // The ends that carry one, where those are all over its crown; else the outermost. A plant's parts are dealt its ends in turn.
          const dealt = (q) => (on(q) ? Math.min(of(q.sit.most, 900, q), Math.round(of(q.sit.share, 1, q) * all.total)) : 0);
          const carry = stage ? dealt(part) : 200, before = model.spread ? model.parts.slice(0, model.parts.indexOf(part)).reduce((n, q) => n + dealt(q), 0) : 0;
          const F = partFrames(p, sceneMonth, before + (model.spread ? carry : 200), model.spread, model.over);      // (`over`: a spruce's cones are in its top)
          F.frames.splice(0, before);
          const to = new THREE.Vector3(...s.looks_at), v = new THREE.Vector3(), m = new THREE.Matrix4();
          const toward = new THREE.Vector3(...s.at).sub(to).normalize();
          let best = null, bd = -Infinity, nearest = null, nd = Infinity;
          for (const fr of F.frames) {
            const d = v.set(fr.x, fr.y, fr.z).sub(to).length(), out = v.dot(toward);
            if (d < nd) { nd = d; nearest = fr; }
            if (d < 0.6 && out > bd) { bd = out; best = fr; }
          }
          best = best || nearest;
          const mid = new THREE.Vector3(best.x, best.y, best.z);
          if (stage) {
            const size = part.len * F.scale * (F.bare ? 1 : 1 + (F.gain - 1) * WOODY_PARTS.size);
            _wpPlace(m, best, of(part.sit.how, 'along'), of(part.sit.back, 0), size);
            // Its middle as it is built this month: a cherry's fruit hangs in the first sixth of its box.
            const as = part.alike && part.alike.indexOf(stage) >= 0 ? '' : kind;
            const [, y0, y1] = _hdCardBounds(handGeometry(_wpKit(model, part, as), stage, 0, 2, part.len, part.wid));
            mid.setFromMatrixPosition(m).addScaledVector(v.setFromMatrixColumn(m, 1).normalize(), size * (y0 + y1) / 2);
          }
          const off = new THREE.Vector3(...s.at).sub(to).normalize().multiplyScalar(s.part);
          s.looks_at = mid.toArray(); s.at = mid.clone().add(off).toArray();
        }
      }
      // `loupe` (V4.88): of the made plant's own shapes between two heights, the thickest
      // cluster that stands nearest the camera, from `off` metres and `field` across.
      if (s.loupe) {
        const q = s.loupe, it = typeof _hand !== 'undefined' && _hand && _hand.items[0];
        if (!it) return { error: 'no plant made by hand stands here' };
        const b = it.b, g = handGeometry(b.model, b.stage, b.v, 2, b.mh, b.mw)[q.part];
        if (!g) return { error: `nothing of its ${q.part} in ${b.stage}` };
        const P = g.attributes.position, m = new THREE.Matrix4(), v = new THREE.Vector3(), turn = q.turn * Math.PI / 180;
        const ax = 0.62 * Math.cos(turn) + 0.79 * Math.sin(turn), az = 0.79 * Math.cos(turn) - 0.62 * Math.sin(turn);
        const pts = [], cell = Math.max(0.008, q.field * 0.3), by = new Map();
        b.ref.getMatrixAt(it.i, m);
        let top = 0;
        for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m); pts.push(v.toArray()); top = Math.max(top, v.y); }
        for (const p of pts) {
          if (p[1] < q.up[0] * top || p[1] > q.up[1] * top) continue;
          const k = p.map((x) => Math.floor(x / cell)).join(), c = by.get(k) || [0, 0, 0, 0];
          c[0]++; for (let a = 0; a < 3; a++) c[a + 1] += p[a];
          by.set(k, c);
        }
        const all = [...by.values()].map((c) => ({ n: c[0], at: [c[1] / c[0], c[2] / c[0], c[3] / c[0]] }));
        if (!all.length) return { error: `nothing of its ${q.part} between those heights: its top is at ${top.toFixed(2)} m` };
        const full = all.reduce((n, c) => Math.max(n, c.n), 0), toward = (c) => c.at[0] * ax + c.at[2] * az;
        const thick = all.filter((c) => c.n > full * 0.45).sort((c, d) => toward(d) - toward(c));
        s.looks_at = thick[Math.min(thick.length - 1, q.nth)].at;
        s.at = v.set(ax, 0.3, az).normalize().multiplyScalar(q.off).add(new THREE.Vector3(...s.looks_at)).toArray();
        s.fov = 2 * Math.atan(q.field / 2 / q.off) * 180 / Math.PI;
      }
      camera.position.set(...s.at); controls.target.set(...s.looks_at); controls.update();
      if (!window.__fov0) window.__fov0 = camera.fov;
      camera.fov = s.fov || window.__fov0; camera.updateProjectionMatrix();
      const blowing = windUniforms.uWindAmp.value;
      let url = '';
      if (s.still) windUniforms.uWindAmp.value = 0;
      // The viewer keeps its shadows from frame to frame (01f-still.js), and a frame that draws none of them can be
      // one behind in what it was last told of a plant that casts one: a floating plant that had just been near
      // was in no picture from far off (V4.96). So the shadows are drawn again for each.
      if (typeof castsAgain === 'function') castsAgain();
      try { url = window.permaSnapshot({ width: s.px, height: s.tall || s.px, pixelRatio: 1, mime: 'image/jpeg', quality: 0.92, alone: true }); }
      finally { windUniforms.uWindAmp.value = blowing; }
      const whole = typeof handNearNow === 'function' ? handNearNow() : null;
      return { url: url, at: s.at, looks_at: s.looks_at, whole: whole ? whole.whole : null, cards: whole ? whole.cards : null,
               parts: typeof woodyPartsNow === 'function' ? woodyPartsNow() : null,
               triangles: renderer.info.render.triangles };
    }, Object.assign({ px: job.px, draw: job.draw || '', still: !!job.still }, s));
    if (got.error) { console.log(`FAILED ${s.name}: ${got.error}`); continue; }
    fs.writeFileSync(s.out, Buffer.from(got.url.split(',')[1], 'base64'));
    console.log(JSON.stringify({ name: s.name, at: got.at, looks_at: got.looks_at, triangles: got.triangles, whole: got.whole, cards: got.cards, parts: got.parts }));
  }
  for (const e of new Set(errors)) console.log(e);
  await browser.close();
})().catch((e) => { console.log('FAILED ' + (e && e.message)); process.exit(1); });
