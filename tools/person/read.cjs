// read.cjs FOLDER OUT.json PERSON 'BONE,BONE,...' 'FILE:fps FILE:fps ...': read.html in headless Chromium.
// FOLDER holds data/ (the .fbx files) and three/ (npm pack three@0.180.0, unpacked). Prints how big each came out.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [folder, out, person, bones, moves] = process.argv.slice(2);
  const root = fs.realpathSync(folder), page0 = fs.readFileSync(path.join(__dirname, 'read.html'));
  const type = { '.js': 'text/javascript', '.html': 'text/html' };
  const server = http.createServer((q, a) => {
    if (q.url === '/') { a.setHeader('Content-Type', 'text/html'); return a.end(page0); }
    const f = path.join(root, path.normalize(decodeURIComponent(q.url.split('?')[0])));
    if (!f.startsWith(root) || !fs.existsSync(f)) { a.statusCode = 404; return a.end(); }
    a.setHeader('Content-Type', type[path.extname(f)] || 'application/octet-stream'); a.end(fs.readFileSync(f));
  }).listen(0, '127.0.0.1');
  await new Promise((r) => server.on('listening', r));
  const b = await chromium.launch({ args: ['--disk-cache-size=1'] }), p = await b.newPage();
  p.on('pageerror', (e) => { console.error(e.message); process.exitCode = 1; });
  await p.goto(`http://127.0.0.1:${server.address().port}/`); await p.waitForFunction(() => document.title === 'ready');
  const all = { person: await p.evaluate((n) => window.person(n), person), moves: {} };
  const names = bones ? bones.split(',') : all.person.bones.map((x) => x.name);
  all.names = names;
  for (const m of moves.split(' ')) {
    const [file, fps] = m.split(':');
    all.moves[file] = await p.evaluate(([f, n, k]) => window.movement(f, n, k), [file, names, Number(fps)]);
    console.log(file, all.moves[file].duration.toFixed(2) + ' s', all.moves[file].frames, 'frames', all.moves[file].missing.length ? 'without ' + all.moves[file].missing : '');
  }
  fs.writeFileSync(out, JSON.stringify(all)); console.log(out, (fs.statSync(out).size / 1e6).toFixed(1), 'MB');
  await b.close(); server.close();
})();
