// Measure the woody bodies through the real 3D viewer (read only): serve the
// repository's html/ on a loopback port, push a scene, and read each body's
// geometry back. No picture is taken and the render loop is stopped, so the
// software renderer draws one frame a scene at most.
//
//   node measure.cjs <scene.json> [<scene.json> ...]  > out.json
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = '/home/user/Prairie-Crocus/html';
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

(async () => {
  const files = process.argv.slice(2);
  const srv = await serve();
  const base = 'http://127.0.0.1:' + srv.address().port;
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-gpu-sandbox', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const out = { scenes: {} , errors: [] };
  try {
    const page = await browser.newPage({ viewport: { width: 320, height: 240 } });
    page.on('pageerror', (e) => out.errors.push('PAGEERROR ' + e.message));
    await page.addInitScript(() => {
      const start = window.setInterval;
      window.setInterval = function (fn, ms, ...rest) {
        if (typeof fn === 'function' && String(fn).indexOf('nextRung') >= 0) return 0;
        return start.call(window, fn, ms, ...rest);
      };
    });
    await page.goto(base + '/scene3d.html');
    await page.waitForFunction(() => typeof window.permaSetScene === 'function'
      && typeof window.permaSetQuality === 'function' && typeof window.permaModelsReady === 'function',
      null, { timeout: 180000 });
    await page.waitForFunction(() => window.permaModelsReady(), null, { timeout: 180000 });
    // No frames: geometry is built at the push, and a software frame of half a
    // million triangles is seconds long.
    await page.evaluate(() => { renderer.setAnimationLoop(null); });
    for (const f of files) {
      const scene = JSON.parse(fs.readFileSync(f, 'utf8'));
      const name = path.basename(f, '.json');
      out.scenes[name] = {};
      for (const q of [1, 2]) {
        const got = await page.evaluate(([sc, q]) => {
          const t0 = performance.now();
          if (QUALITY !== q) { window.permaSetQuality(q); }
          window.permaSetScene(sc);
          const built = performance.now() - t0;
          const rows = [];
          let meshes = 0;
          plantsGroup.traverse((o) => {
            if (!o.isInstancedMesh) return;
            meshes++;
            const g = o.geometry, u = g.userData || {}, w = u.woody || null;
            const tri = (g.index ? g.index.count : g.attributes.position.count) / 3;
            const row = { name: (o.userData.pick || [''])[0], part: o.userData.part || o.name || '',
                          instances: o.count, triangles: tri, verts: g.attributes.position.count,
                          cut: !!(o.material && o.material.alphaMap), shadow: !!o.castShadow,
                          depthCut: !!(o.customDepthMaterial && o.customDepthMaterial.alphaMap),
                          ends: (u.crown || []).length, hw: u.unitHalfWidth || null,
                          vineCards: o.userData.vineCards || null };
            if (w) {
              const P = w.plan;
              row.woody = { whole: w.triangles, stems: w.stemTriangles, shoots: w.shoots, crown: !!w.crown,
                            budget: P.budget, cards: P.cards, gain: +P.gain.toFixed(3), need: Math.round(P.need),
                            H: P.H, R: P.R, L: P.L, tier: P.tier, form: P.form, crownShape: P.crown || '',
                            nstems: P.stems || null, trunks: P.trunks || null, limbCount: P.limbCount || null,
                            sprayKey: P.spray.key, sprayW: P.spray.w, sprayH: P.spray.h,
                            cover: +P.spray.cover.toFixed(3), leaves: P.spray.leaves,
                            texW: P.spray.map.image.width, texH: P.spray.map.image.height };
            }
            rows.push(row);
          });
          let info = null;
          try {
            renderer.info.autoReset = true;
            renderer.render(scene, camera);
            info = { triangles: renderer.info.render.triangles, calls: renderer.info.render.calls,
                     geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures };
          } catch (e) { info = { error: String(e) }; }
          return { quality: QUALITY, built_ms: Math.round(built), meshes, rows, info,
                   budgets: { woody: WOODY_BUDGET, woodyH: WOODY_BUDGET_H, crown: CROWN_BUDGET, crownH: CROWN_BUDGET_H },
                   treeCache: TREE_CACHE.size, shrubCache: SHRUB_CACHE.size };
        }, [scene, q]);
        out.scenes[name]['q' + q] = got;
      }
    }
  } catch (e) {
    out.errors.push('FAILED ' + (e && e.message));
  } finally {
    await browser.close();
    srv.close();
  }
  console.log(JSON.stringify(out));
})();
