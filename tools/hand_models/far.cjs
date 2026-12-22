// tools/hand_models/far.cjs — how like the whole plant its far picture is.
//
//   node far.cjs <base url> <job.json>
//
// job: {px, plants: [{name, scene (a URL under the base), height, width}], up: [degrees], round: [degrees],
//       dist, screen (how many pixels tall, or 0 to fill the picture), look (a folder, or ""),
//       opts (settings of HAND_CARD's, or null)}.
// Each plant is drawn whole and as its far picture through the real viewer from
// the same places, over black and then over white, so that what it covers of
// each pixel is exact. One JSON line a plant. Run by far.py, which says what
// the numbers mean.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const [base, jobFile] = process.argv.slice(2);
  const job = JSON.parse(fs.readFileSync(jobFile, 'utf8'));
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-gpu-sandbox', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 400, height: 400 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push('PAGEERROR ' + e.message));
  // A shader that will not compile draws nothing and says so only here.
  page.on('console', (m) => { if (m.type() === 'error' && /THREE|shader/i.test(m.text())) errors.push('CONSOLE ' + m.text().slice(0, 900)); });
  await page.addInitScript(() => {
    const start = window.setInterval;
    window.setInterval = function (fn, ms, ...rest) {
      if (typeof fn === 'function' && String(fn).indexOf('nextRung') >= 0) return 0;
      return start.call(window, fn, ms, ...rest);
    };
  });
  await page.goto(base + '/scene3d.html');
  await page.waitForFunction(() => typeof window.permaSetScene === 'function'
    && typeof window.permaModelsReady === 'function' && typeof window.handNearNow === 'function', null, { timeout: 120000 });
  for (const plant of job.plants) {
    const sc = await (await fetch(base + plant.scene)).json();
    await page.evaluate(([s, opts]) => {
      if (opts) Object.assign(HAND_CARD, opts);
      // The picture is the model's first variant's: every plant is, so that the picture is what is judged.
      for (const key in HAND_MODELS) HAND_MODELS[key].variants = 1;
      window.permaSetQuality(2); window.permaSetScene(s);
    }, [sc, job.opts || null]);
    await page.waitForFunction(() => window.permaModelsReady(), null, { timeout: 120000 });
    const got = await page.evaluate(([plant, job]) => {
      const px = job.px, H = plant.height, W = plant.width, size = Math.max(H, W), out = [], pics = [];
      const rt = new THREE.WebGLRenderTarget(px, px, { samples: 4, depthBuffer: true });
      const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial());
      // Everything but the plants and the lights goes; a floor of one colour comes.
      const keep = [], back = scene.background, fog = scene.fog;
      const under = (o) => { for (let p = o; p; p = p.parent) if (p === plantsGroup) return true; return false; };
      scene.traverse((o) => { if ((o.isMesh || o.isPoints || o.isLine || o.isSprite) && !under(o)) keep.push([o, o.visible]); });
      for (const k of keep) k[0].visible = false;
      scene.background = null; scene.fog = null; scene.add(floor);
      const cam = camera, was = { fov: cam.fov, aspect: cam.aspect };
      const reach = HAND_NEAR.reach.slice(), tris = HAND_NEAR.tris.slice(), buf = new Uint8Array(px * px * 4);
      const draw = (whole) => {
        HAND_NEAR.reach = whole ? [0, 1e6, 1e6] : [0, 0, 0]; HAND_NEAR.tris = whole ? [0, 1e9, 1e9] : tris.slice();
        window.handNearNow();
        const got = [];
        for (const bg of [0, 1]) {
          floor.material.color.setScalar(bg); renderer.setClearColor(bg ? 0xffffff : 0x000000, 1);
          renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, cam);
          renderer.readRenderTargetPixels(rt, 0, 0, px, px, buf); got.push(new Uint8Array(buf));
        }
        renderer.setRenderTarget(null);
        const cover = new Float32Array(px * px), rgb = [0, 0, 0];
        let sum = 0;
        for (let i = 0; i < px * px; i++) {
          let c = 0;
          for (let k = 0; k < 3; k++) c += 1 - (got[1][i * 4 + k] - got[0][i * 4 + k]) / 255;
          c = Math.max(0, Math.min(1, c / 3)); cover[i] = c < 0.01 ? 0 : c; sum += cover[i];
          for (let k = 0; k < 3; k++) if (cover[i]) rgb[k] += got[0][i * 4 + k] / 255;
        }
        // How much light and dark there is in it: the spread of its brightness over its mean, by cover.
        let m = 0, q = 0, n = 0;
        for (let i = 0; i < px * px; i++) {
          if (cover[i] < 0.5) continue;
          const l = (0.2126 * got[0][i * 4] + 0.7152 * got[0][i * 4 + 1] + 0.0722 * got[0][i * 4 + 2]) / 255 / cover[i];
          m += l * cover[i]; q += l * l * cover[i]; n += cover[i];
        }
        const mean = n ? m / n : 0, spread = n && mean ? Math.sqrt(Math.max(0, q / n - mean * mean)) / mean : 0;
        return { cover, sum, rgb: rgb.map((v) => (sum ? v / sum : 0)), black: got[0], spread };
      };
      const srgb = (v) => Math.round(255 * (v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055));
      const block = Math.max(2, Math.round(px / 40));
      let metres = 0;                                              // a pixel's side, at the plant
      for (const up of job.up) {
        const row = { up: up, whole: 0, far: 0, apart: 0, rgbW: [0, 0, 0], rgbF: [0, 0, 0], sW: 0, sF: 0 };
        for (const round of job.round) {
          const e = up * Math.PI / 180, a = round * Math.PI / 180, mid = 0.5 * H;
          cam.position.set(job.dist * Math.cos(e) * Math.sin(a), mid + job.dist * Math.sin(e), job.dist * Math.cos(e) * Math.cos(a));
          cam.up.set(0, 1, 0); cam.lookAt(0, mid, 0);
          // The plant filling the picture, or, for `screen`, as large as a screen that many pixels tall shows it.
          const half = job.screen ? px / job.screen * Math.tan(27.5 * Math.PI / 180) : 0.72 * size / job.dist;
          cam.fov = 2 * Math.atan(half) * 180 / Math.PI; cam.aspect = 1; metres = 2 * half * job.dist / px;
          cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
          const w = draw(true), f = draw(false);
          row.whole += w.sum; row.far += f.sum; row.sW += w.spread; row.sF += f.spread;
          for (let k = 0; k < 3; k++) { row.rgbW[k] += w.rgb[k]; row.rgbF[k] += f.rgb[k]; }
          let off = 0;
          for (let y = 0; y < px; y += block) for (let x = 0; x < px; x += block) {
            let d = 0;
            for (let j = y; j < Math.min(px, y + block); j++) for (let i = x; i < Math.min(px, x + block); i++) d += w.cover[j * px + i] - f.cover[j * px + i];
            off += Math.abs(d);
          }
          row.apart += off / Math.max(1, w.sum + f.sum);
          if (job.look && round === job.round[0]) pics.push([up, w, f]);
        }
        const n = job.round.length, m = metres;
        out.push({ up: up, whole_cm2: Math.round(row.whole / n * m * m * 1e4), far_cm2: Math.round(row.far / n * m * m * 1e4),
                   apart: +(row.apart / n).toFixed(3), spread_whole: +(row.sW / n).toFixed(3), spread_far: +(row.sF / n).toFixed(3), rgb_whole: row.rgbW.map((v) => srgb(v / n)), rgb_far: row.rgbF.map((v) => srgb(v / n)) });
      }
      let url = null;
      if (pics.length) {
        // Whole on top, its far picture under it, a column an elevation, over the lawn's green.
        const c = document.createElement('canvas'); c.width = px * pics.length; c.height = px * 2;
        const g = c.getContext('2d'), lawn = [0.29, 0.42, 0.15];
        pics.forEach(([up, w, f], n) => [w, f].forEach((d, r) => {
          const im = g.createImageData(px, px);
          for (let y = 0; y < px; y++) for (let x = 0; x < px; x++) {
            const i = ((px - 1 - y) * px + x), o = (y * px + x) * 4;
            for (let k = 0; k < 3; k++) im.data[o + k] = srgb(Math.min(1, d.black[i * 4 + k] / 255 + lawn[k] * (1 - d.cover[i])));
            im.data[o + 3] = 255;
          }
          g.putImageData(im, n * px, r * px);
          if (!r) { g.fillStyle = '#fff'; g.font = '16px sans-serif'; g.fillText(up + ' degrees up', n * px + 8, 20); }
        }));
        url = c.toDataURL('image/jpeg', 0.92);
      }
      HAND_NEAR.reach = reach; HAND_NEAR.tris = tris; cam.fov = was.fov; cam.aspect = was.aspect; cam.updateProjectionMatrix();
      scene.remove(floor); scene.background = back; scene.fog = fog; for (const k of keep) k[0].visible = k[1];
      rt.dispose();
      const sheets = typeof handCardsNow === 'function' ? handCardsNow() : [];
      return { rows: out, url: url, side: sheets.length ? sheets[sheets.length - 1].side : 0 };
    }, [plant, job]);
    if (got.url && job.look) fs.writeFileSync(path.join(job.look, plant.name + '_far.jpg'), Buffer.from(got.url.split(',')[1], 'base64'));
    console.log(JSON.stringify({ name: plant.name, side: got.side, rows: got.rows }));
  }
  for (const e of new Set(errors)) console.log(e);
  await browser.close();
})().catch((e) => { console.log('FAILED ' + (e && e.message)); process.exit(1); });
