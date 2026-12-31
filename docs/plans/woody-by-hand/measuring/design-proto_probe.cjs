// A throwaway proof of the design's first claim: a part built with the kit,
// set on the crown the woody layer already grows, along its twigs or hanging
// from them, in the real viewer. Nothing in the repository is changed: the
// parts are added in the page, from the body's own geometry.
//   NODE_PATH=/opt/node22/lib/node_modules node proto_probe.cjs OUTDIR
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = '/home/user/Prairie-Crocus/html';
const HERE = __dirname;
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
const PARTS = fs.readFileSync(path.join(HERE, 'picture_probe.cjs'), 'utf8').split('const PARTS = `')[1].split('`;')[0];

// In the page: set `n` parts on the plant's own twig ends.
const SET = `
window.__setParts = function (name, how, n, gainFar) {
  let leaves = null, wood = null;
  plantsGroup.traverse((o) => {
    if (!o.isInstancedMesh || !o.userData.pickId || o.userData.part) return;
    if (o.geometry.userData.woody) leaves = o; else if (o.geometry.userData.crown) wood = o;
  });
  const M = new THREE.Matrix4(); (wood || leaves).getMatrixAt(0, M);
  const sites = [], a = new THREE.Vector3(), b = new THREE.Vector3();
  const centre = new THREE.Vector3().setFromMatrixPosition(M);
  const bare = how === 'twig';
  if (!bare) {
    // A leafy shoot is one card: its foot is the middle of its first two corners, its end of its last two.
    const P = leaves.geometry.attributes.position;
    for (let i = 0; i + 3 < P.count; i += 4) {
      a.set((P.getX(i) + P.getX(i + 1)) / 2, (P.getY(i) + P.getY(i + 1)) / 2, (P.getZ(i) + P.getZ(i + 1)) / 2).applyMatrix4(M);
      b.set((P.getX(i + 2) + P.getX(i + 3)) / 2, (P.getY(i + 2) + P.getY(i + 3)) / 2, (P.getZ(i + 2) + P.getZ(i + 3)) / 2).applyMatrix4(M);
      sites.push({ at: b.clone(), dir: b.clone().sub(a).normalize(), far: Math.hypot(b.x - centre.x, b.z - centre.z) + 0.5 * (b.y - centre.y) });
    }
  } else {
    // Bare: the body keeps only where its twigs end, so the way a twig runs is guessed here
    // (out and up from the plant's middle). The design has the body say it.
    for (const e of wood.geometry.userData.crown) {
      b.set(e.x, e.y, e.z).applyMatrix4(M);
      const d = new THREE.Vector3(b.x - centre.x, (b.y - centre.y) * 0.45, b.z - centre.z).normalize();
      sites.push({ at: b.clone(), dir: d, far: 1 });
    }
  }
  sites.sort((p, q) => q.far - p.far);
  const use = sites.slice(0, Math.min(n, sites.length));
  const part = window.__parts[name];
  const eye = camera.position, order = use.map((s, i) => [s.at.distanceTo(eye), i]).sort((p, q) => p[0] - q[0]);
  const whole = new Set(order.slice(0, 40).map((p) => p[1]));
  const down = new THREE.Vector3(0, -1, 0), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3();
  const white = new THREE.Color(1, 1, 1), m = new THREE.Matrix4(), s = new THREE.Vector3();
  let tris = 0;
  for (const lod of [2, 1]) {
    const mine = use.filter((_, i) => (lod === 2) === whole.has(i));
    const g = handGeometry({ key: 'proto/' + name, build: part.build }, 'flower', 0, lod, part.len, part.wid);
    for (const body of ['pig', 'leaf', 'fuzz']) {
      if (!g[body] || !mine.length) continue;
      const mesh = new THREE.InstancedMesh(g[body], handMaterial(body, 'matte'), mine.length);
      mine.forEach((st, i) => {
        if (how === 'hang') {
          Y.copy(down); Z.set(st.at.x - centre.x, 0, st.at.z - centre.z).normalize();
        } else {
          Y.copy(st.dir);
          Z.copy(down).addScaledVector(Y, -down.dot(Y));
          if (Z.lengthSq() < 0.003) Z.set(st.at.x - centre.x, 0, st.at.z - centre.z);
          Z.normalize().negate();
        }
        X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y).normalize();
        m.makeBasis(X, Y, Z); m.setPosition(st.at);
        const k = part.len * (gainFar || 1);
        m.scale(s.set(k, k, k));
        mesh.setMatrixAt(i, m); mesh.setColorAt(i, white);
      });
      mesh.castShadow = false; mesh.receiveShadow = true; mesh.frustumCulled = false;
      mesh.userData.part = 'proto';
      plantsGroup.add(mesh);
      tris += g.tris * mine.length;
    }
  }
  plantsGroup.traverse((o) => { if (o.userData.part === 'bloom_card' || o.userData.part === 'fruit_card' || o.userData.part === 'bloom_near') o.visible = false; });
  return { sites: sites.length, set: use.length, triangles: tris };
};
`;

(async () => {
  const srv = await serve();
  const base = 'http://127.0.0.1:' + srv.address().port;
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-gpu-sandbox', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const log = [];
  try {
    const page = await browser.newPage({ viewport: { width: 800, height: 800 } });
    page.on('pageerror', (e) => log.push('PAGEERROR ' + e.message));
    await page.addInitScript(() => {
      const start = window.setInterval;
      window.setInterval = function (fn, ms, ...rest) {
        if (typeof fn === 'function' && String(fn).indexOf('nextRung') >= 0) return 0;
        return start.call(window, fn, ms, ...rest);
      };
    });
    await page.goto(base + '/scene3d.html');
    await page.waitForFunction(() => typeof window.permaSetScene === 'function' && typeof window.permaModelsReady === 'function'
      && typeof handGeometry === 'function' && typeof moveCamera === 'function', null, { timeout: 180000 });
    await page.waitForFunction(() => window.permaModelsReady(), null, { timeout: 180000 });
    await page.addScriptTag({ content: PARTS });
    await page.addScriptTag({ content: SET });
    const TH = 50 * Math.PI / 180, CS = Math.cos(TH), SN = Math.sin(TH);
    const surf = (c, h, u, env, dist, lift) => { const r = 0.47 * c * env;
      return { to: [r * CS, u * h, r * SN], at: [(r + dist) * CS, u * h + (lift == null ? 0.25 : lift) * dist, (r + dist) * SN] }; };
    const jobs = [
      { scene: 'prunus_virginiana_m5.json', part: 'raceme', how: 'along', n: 700, h: 5, c: 4.5, tag: 'chokecherry_may' },
      { scene: 'prunus_virginiana_m8.json', part: 'fruit', how: 'hang', n: 500, h: 5, c: 4.5, tag: 'chokecherry_aug' },
      { scene: 'salix_discolor_m3.json', part: 'twig', how: 'twig', n: 600, h: 6, c: 3.0, tag: 'pussywillow_mar' },
    ];
    for (const job of jobs) {
      const scene = JSON.parse(fs.readFileSync(path.join(HERE, job.scene), 'utf8'));
      const views = { macro: surf(job.c, job.h, 0.55, 0.95, 0.3, 0.15), surf: surf(job.c, job.h, 0.55, 0.95, 1.0, 0.2),
                      m4: surf(job.c, job.h, 0.5, 0.95, 4.0, -0.1), m10: { at: [7.5, 1.7, 9.5], to: [0, job.h * 0.5, 0] } };
      for (const mode of ['before', 'after']) {
        await page.evaluate((sc) => { window.permaSetQuality(2); window.permaSetScene(sc); }, scene);
        await page.waitForTimeout(600);
        for (const name of Object.keys(views)) {
          const v = views[name];
          const got = await page.evaluate(([v, job, mode]) => {
            camera.position.set(...v.at); controls.target.set(...v.to); controls.update();
            let said = null;
            NEAR_BLOOMS.reach = mode === 'after' ? [0, 0, 0] : [0, 2.6, 4.2];
            if (mode === 'after') {
              const old = []; plantsGroup.traverse((o) => { if (o.userData.part === 'proto') old.push(o); });
              old.forEach((o) => plantsGroup.remove(o));
              said = window.__setParts(job.part, job.how, job.n, 1);
            }
            const url = window.permaSnapshot({ width: 800, height: 800, pixelRatio: 1, mime: 'image/jpeg', quality: 0.9 });
            return { url, said };
          }, [v, job, mode]);
          fs.writeFileSync(path.join(OUT, job.tag + '_' + name + '_' + mode + '.jpg'), Buffer.from(got.url.split(',')[1], 'base64'));
          log.push(job.tag + ' ' + name + ' ' + mode + ' ' + JSON.stringify(got.said));
        }
      }
    }
  } catch (e) {
    log.push('FAILED ' + (e && e.message));
  } finally {
    await browser.close();
    srv.close();
  }
  console.log(log.join('\n'));
})();
