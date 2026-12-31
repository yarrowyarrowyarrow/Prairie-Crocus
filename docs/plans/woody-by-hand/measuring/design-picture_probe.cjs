// Does the herbs' own picture-taker (15ia-handcards.js _hdCardPicture) take a
// usable far picture of a PART built with the kit, unchanged? Builds three
// parts in the real viewer's page (nothing in the repository is changed),
// photographs each, reports the sheet's cover and writes the sheets as PNGs.
//   NODE_PATH=/opt/node22/lib/node_modules node picture_probe.cjs OUTDIR
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = '/home/user/Prairie-Crocus/html';
const OUT = process.argv[2];
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json',
                '.css': 'text/css', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg',
                '.svg': 'image/svg+xml', '.bin': 'application/octet-stream' };
function serve() {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      const rel = decodeURIComponent(req.url.split('?')[0]);
      const file = path.normalize(path.join(ROOT, rel));
      if (!file.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
      fs.readFile(file, (err, data) => {
        if (err) { res.writeHead(404); res.end(); return; }
        res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
        res.end(data);
      });
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}

// The same builders part_prices.cjs priced.
const PARTS = `
const W = handRgb('#f4f2ea'), G = handRgb('#6f8a4c'), Y = handRgb('#d8a020'), K = handRgb('#131111'),
      R = handRgb('#8a2a22'), BR = handRgb('#8a6a3c'), SIL = handRgb('#c9cacd'), DK = handRgb('#2a2224');
function flower(B, o, ax, d) {
  const r = d / 2;
  for (let k = 0; k < 5; k++) { const f = handRing(ax, k * 1.2566 + 0.3, 1.3);
    handSheet(B.pig, o, f.t, f.n, { len: r, wid: r * 0.95, rows: B.n(3, 1), cols: B.n(2, 1),
      profile: (x) => (x < 0.55 ? 0.35 + 0.65 * Math.sin(1.5708 * x / 0.55) : 0.5 + 0.5 * Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.55) / 0.45, 2)))),
      bend: [0, 0.2], cup: 0.3, col: () => handLit(W, 0.8) }); }
  if (B.whole()) handLathe(B.pig, o, ax, [[0, r * 0.1], [r * 0.08, r * 0.24], [r * 0.14, 0]], 6, () => handLit(Y, 0.2));
  if (B.whole()) for (let i = 0; i < 8; i++) { const f = handRing(ax, i * 2.39996, 0.55);
    handTube(B.pig, [o, _hdAdd(o, _hdMul(f.t, r * 0.6))], r * 0.035, 3, handLit(W, 0.4), 2); }
}
function blossomRaceme(B, rnd, n) {
  const ax = handPath([0, 0, 0], [0, 1, 0], [0, 0.8, -0.6], 0.09, B.n(6, 3), 1.4);
  handTube(B.pig, ax, 0.0009, B.n(4, 3), handLit(G, 0.15));
  for (let j = 0; j < n; j++) {
    const k = 0.1 + 0.9 * j / n, q = handAlong(ax, k), f = handRing(q.dir, j * 2.39996, 1.2);
    const end = _hdAdd(q.at, _hdMul(f.t, 0.011));
    if (B.whole()) handTube(B.pig, [q.at, end], 0.0004, 3, handLit(G, 0.15));
    if (k > 0.86) handLathe(B.pig, end, f.t, handEgg(0.005, 0.0022, B.n(3, 2), 1, 0.7), B.n(5, 4), () => handLit(W, 0.5));
    else flower(B, end, f.t, 0.011);
  }
}
function berry(B, o, ax, r, col, glint) {
  handLathe(B.pig, o, ax, handEgg(r * 2, r, B.n(7, 3), 1, 0.55), B.n(10, 5),
            (k, a) => handLit(glint && k > 0.25 && k < 0.45 && a > 0.6 && a < 1.9 ? handMix(col, W, 0.8) : col, 0.1));
}
function fruitRaceme(B, rnd, n) {
  const ax = handPath([0, 0, 0], [0, 1, 0], [0, 1, 0], 0.08, B.n(5, 3), 1);
  handTube(B.pig, ax, 0.0008, B.n(4, 3), handLit(R, 0.15));
  for (let j = 0; j < n; j++) {
    const q = handAlong(ax, 0.15 + 0.85 * (j + 0.3 * rnd()) / n), f = handRing(q.dir, j * 2.39996, 1.1);
    const end = _hdAdd(q.at, _hdMul(f.t, 0.007));
    handTube(B.pig, [q.at, end], 0.00035, 3, handLit(R, 0.15));
    berry(B, end, f.t, 0.004, j % 4 === 0 ? R : K, true);
  }
}
function catkin(B, o, ax, len, rad, stage, rnd) {
  handLathe(B.pig, o, ax, handEgg(len, rad, B.n(7, 3), 0.85, 0.75), B.n(8, 5), () => handLit(SIL, 0.35));
  handSheet(B.pig, o, ax, _hdPerp(ax), { len: len * 0.35, wid: rad * 1.6, rows: B.n(2, 1), cols: B.n(2, 1), cup: 0.9,
                                           col: () => handLit(DK, 0.1) });
}
function willowTwig(B, rnd, stage) {
  const pts = handPath([0, 0, 0], [0, 1, 0], [0, 0.95, -0.3], 0.28, B.n(7, 3), 1);
  handTube(B.pig, pts, (k) => 0.0019 * (1 - 0.45 * k), B.n(5, 3), handLit(BR, 0.1), 1);
  for (let j = 0; j < 9; j++) {
    const q = handAlong(pts, 0.12 + 0.86 * j / 8), f = handRing(q.dir, j * 2.39996, 0.35);
    catkin(B, q.at, f.t, 0.013, 0.0045, stage, rnd);
  }
}
window.__parts = {
  raceme: { len: 0.09, wid: 0.035, build: (B, o) => blossomRaceme(B, o.rnd, 40) },
  fruit: { len: 0.08, wid: 0.03, build: (B, o) => fruitRaceme(B, o.rnd, 14) },
  twig: { len: 0.28, wid: 0.04, build: (B, o) => willowTwig(B, o.rnd, 'bud') },
};
`;

(async () => {
  const srv = await serve();
  const base = 'http://127.0.0.1:' + srv.address().port;
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-gpu-sandbox', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const out = { parts: {}, errors: [] };
  try {
    const page = await browser.newPage({ viewport: { width: 320, height: 240 } });
    page.on('pageerror', (e) => out.errors.push('PAGEERROR ' + e.message));
    await page.goto(base + '/scene3d.html');
    await page.waitForFunction(() => typeof window.permaSetScene === 'function'
      && typeof window.permaModelsReady === 'function' && typeof handGeometry === 'function'
      && typeof _hdCardPicture === 'function', null, { timeout: 180000 });
    await page.waitForFunction(() => window.permaModelsReady(), null, { timeout: 180000 });
    await page.evaluate(() => { renderer.setAnimationLoop(null); });
    await page.addScriptTag({ content: PARTS });
    for (const name of ['raceme', 'fruit', 'twig']) {
      const got = await page.evaluate((name) => {
        const part = window.__parts[name], t0 = performance.now();
        const whole = handGeometry({ key: 'probe/' + name, build: part.build }, 'flower', 0, 2, part.len, part.wid);
        const light = handGeometry({ key: 'probe/' + name, build: part.build }, 'flower', 0, 1, part.len, part.wid);
        const built = performance.now() - t0;
        const [R, y0, y1] = _hdCardBounds(whole);
        const px = 128, t1 = performance.now();
        const tex = _hdCardPicture(whole, 'matte', new THREE.Color('#5f8a54'), R, y0, y1, px, false, _hdCardSoft());
        const shot = performance.now() - t1;
        if (!tex) return { failed: true };
        const d = tex.image.data, Wd = tex.image.width, Ht = tex.image.height, cover = [];
        for (let k = 0; k < 9; k++) {
          let n = 0;
          const x0 = (k % 3) * px, yy0 = Math.floor(k / 3) * px;
          for (let y = 0; y < px; y++) for (let x = 0; x < px; x++) if (d[((yy0 + y) * Wd + x0 + x) * 4 + 3] >= 77) n++;
          cover.push(+(n / (px * px)).toFixed(3));
        }
        const cv = document.createElement('canvas'); cv.width = Wd; cv.height = Ht;
        const g = cv.getContext('2d'), im = g.createImageData(Wd, Ht);
        for (let y = 0; y < Ht; y++) for (let x = 0; x < Wd; x++) {      // the sheet's rows run bottom up
          const s = ((Ht - 1 - y) * Wd + x) * 4, t = (y * Wd + x) * 4, a = d[s + 3] / 255;
          im.data[t] = d[s] * a + 40 * (1 - a); im.data[t + 1] = d[s + 1] * a + 48 * (1 - a);
          im.data[t + 2] = d[s + 2] * a + 60 * (1 - a); im.data[t + 3] = 255;
        }
        g.putImageData(im, 0, 0);
        return { tris: whole.tris, light: light.tris, R: +R.toFixed(3), y0: +y0.toFixed(3), y1: +y1.toFixed(3),
                 built_ms: Math.round(built), picture_ms: Math.round(shot), sheet: [Wd, Ht], copies: tex.mipmaps.length,
                 cover, soft: _hdCardSoft(), png: cv.toDataURL('image/png') };
      }, name);
      if (got.png) { fs.writeFileSync(path.join(OUT, 'sheet_' + name + '.png'), Buffer.from(got.png.split(',')[1], 'base64')); delete got.png; }
      out.parts[name] = got;
    }
  } catch (e) {
    out.errors.push('FAILED ' + (e && e.message));
  } finally {
    await browser.close();
    srv.close();
  }
  console.log(JSON.stringify(out, null, 1));
})();
