// Counts the triangles of the viewer's own near-cluster geometry for the reviewed woody plants.
// Reads the repository's chunks and its vendored three.js; writes nothing there.
import fs from 'node:fs';
import * as THREE from '/home/user/Prairie-Crocus/html/vendor/three/three.core.js';
const S = '/home/user/Prairie-Crocus/html/scene3d/';
// mergeGeometries for position-only, non-indexed parts (what _buildFloret hands it).
function mergeGeometries(parts) {
  const pos = [];
  for (const g of parts) { const a = (g.index ? g.toNonIndexed() : g).attributes.position.array; for (const v of a) pos.push(v); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return g;
}
const src = ['15-florets.js', '15g-petals.js', '15h-clusters.js'].map(f => fs.readFileSync(S + f, 'utf8')).join('\n');
const run = new Function('THREE', 'mergeGeometries', 'QUALITY_IN', 'SPECS', `
  let QUALITY = QUALITY_IN; const STYLISED = false; const window = {}; const module = undefined;
  function qn(n) { return Math.max(1, Math.round(n * (QUALITY === 2 ? 1.35 : 1))); }
  ${src}
  const out = {};
  for (const [name, spec] of SPECS) {
    const g = clusterGeometry(spec);
    out[name] = g.index.count / 3;
  }
  return out;`);
const share = (s) => Math.max(0.06, Math.min(1, Math.round(s * 16) / 16));
const LONG = { raceme: 1, spike: 1, panicle: 1, whorl: 1 };
const size = (arch, d, n) => (arch === 'solitary' || arch === 'head') ? d : LONG[arch] ? Math.max(d * 2.2, d * Math.pow(n, 0.8) * 0.55) : Math.max(d * 1.6, d * Math.sqrt(n) * (arch === 'cyme' ? 1.3 : 1.15));
const P = [
  ['Salix discolor (catkin)', 'spike', 0, 'narrow', 'radial', 0.3, 80, ''],
  ['Rubus idaeus', 'cyme', 5, 'oval', 'radial', 1.2, 4, '#e8e0c0'],
  ['Amelanchier alnifolia', 'raceme', 5, 'narrow', 'radial', 2.5, 12, '#e8e0c0'],
  ['Prunus virginiana', 'raceme', 5, 'oval', 'radial', 1.2, 30, '#e8e0c0'],
  ['Lonicera dioica', 'cyme', 5, 'tubular', 'bilateral', 1.2, 6, ''],
  ['Rosa woodsii', 'solitary', 5, 'notched', 'radial', 5.0, 3, '#e8c552'],
  ['Dasiphora fruticosa', 'cyme', 5, 'oval', 'radial', 3.0, 10, '#d8b83a'],
  ['Viburnum opulus', 'corymb', 5, 'oval', 'radial', 0.6, 120, ''],
  ['Cornus sericea', 'cyme', 4, 'narrow', 'radial', 0.6, 60, ''],
  ['Symphoricarpos albus', 'raceme', 5, 'oval', 'radial', 0.5, 8, ''],
  ['Lonicera involucrata', 'cyme', 5, 'tubular', 'bilateral', 1.6, 4, ''],
  ['Populus balsamifera (catkin)', 'spike', 0, 'narrow', 'radial', 0.4, 60, ''],
];
const specs = P.map(([name, arch, petals, shape, sym, dcm, n, centre]) => {
  const d = dcm / 100, nat = size(arch, d, n);
  return [name, { arch, petals, shape, sym, sh: share(d / nat), has: Math.max(1, Math.min(140, n)), centre, aspect: 1 / 1.1 }];
});
for (const q of [1, 2]) {
  const got = run(THREE, mergeGeometries, q, specs);
  console.log('Detail', q, JSON.stringify(got));
}
