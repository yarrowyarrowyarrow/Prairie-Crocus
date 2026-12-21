// tools/hand_models/shot.cjs — photograph scenes through the real 3D viewer.
//
//   node shot.cjs <base url> <job.json>
//
// job: {px, shots: [{name, scene (a URL under the base), at, looks_at, fov, out}]}.
// One page for the whole job, Detail at Lifelike, each picture taken by the
// viewer's own permaSnapshot. Run by shoot.py; see README.md.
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
      await page.evaluate((sc) => { window.permaSetQuality(2); window.permaSetScene(sc); }, scene);
      await page.waitForFunction(() => window.permaModelsReady(), null, { timeout: 120000 });
      await page.waitForTimeout(500);
      shown = s.scene;
    }
    const got = await page.evaluate((s) => {
      camera.position.set(...s.at); controls.target.set(...s.looks_at); controls.update();
      if (!window.__fov0) window.__fov0 = camera.fov;
      camera.fov = s.fov || window.__fov0; camera.updateProjectionMatrix();
      const url = window.permaSnapshot({ width: s.px, height: s.px, pixelRatio: 1, mime: 'image/jpeg', quality: 0.92 });
      const whole = typeof handNearNow === 'function' ? handNearNow() : null;
      return { url: url, whole: whole ? whole.whole : null, triangles: renderer.info.render.triangles };
    }, Object.assign({ px: job.px }, s));
    fs.writeFileSync(s.out, Buffer.from(got.url.split(',')[1], 'base64'));
    console.log(JSON.stringify({ name: s.name, triangles: got.triangles, whole: got.whole }));
  }
  for (const e of new Set(errors)) console.log(e);
  await browser.close();
})().catch((e) => { console.log('FAILED ' + (e && e.message)); process.exit(1); });
