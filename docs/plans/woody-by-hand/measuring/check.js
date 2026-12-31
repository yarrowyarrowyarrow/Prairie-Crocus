// Runs the viewer's own pure functions (read from the repository, nothing written there).
const fs = require('fs');
const S = '/home/user/Prairie-Crocus/html/scene3d/';
const cut = (file, from, to) => { const c = fs.readFileSync(S + file, 'utf8'); const a = c.indexOf(from); return c.slice(a, to ? c.indexOf(to, a) : undefined); };
let code = '';
code += 'const WOODY_BLOOM_PER_M2 = 14, WOODY_BLOOM_MAX = 500, WOODY_BLOOM_GAIN_MAX = 1.5;\n';
code += 'const _WB_LONG = { raceme: 1, spike: 1, panicle: 1, whorl: 1 };\n';
code += 'const bodyHeightOf = (p) => p.height_m;\n';
code += cut('15b-anchors.js', 'const WOODY_BLOOMS_MAX', 'window.woodyBloomCards');
code += cut('15c-woodybloom.js', 'function woodyClusterSize', '// A shrub with its own body');
code += cut('15c-woodybloom.js', 'function _wbShare', '\nfunction woodyClusterSize');
code += cut('15d-woodyfruit.js', 'const WOODY_FRUIT_PER_M2', '// A shrub drawn from its own numbers');
code += cut('15d-woodyfruit.js', 'function woodyFruitCards', 'function buildWoodyFruit');
code += cut('15h-clusters.js', 'const NEAR_BLOOMS = {', "// ── a cluster's geometry");
const P = [
 ['Salix discolor','shrub',6,3,'spike',0.3,80,0,14,null],
 ['Amelanchier alnifolia','shrub',4,3.75,'raceme',2.5,12,5,14,'pome'],
 ['Prunus virginiana','shrub',5,4.5,'raceme',1.2,30,5,14,'raceme'],
 ['Viburnum opulus','shrub',3.5,3,'corymb',0.6,120,5,14,'flat_cluster'],
 ['Cornus sericea','shrub',3,3,'cyme',0.6,60,4,14,'flat_cluster'],
 ['Symphoricarpos albus','shrub',1.5,1.5,'raceme',0.5,8,5,14,'berry'],
 ['Rubus idaeus','shrub',1.2,0.9,'cyme',1.2,4,5,14,'aggregate'],
 ['Rosa woodsii','shrub',1.5,2.25,'solitary',5,3,5,14,'hip'],
 ['Dasiphora fruticosa','shrub',1,1.5,'cyme',3,10,5,14,null],
 ['Lonicera involucrata','shrub',2,2.25,'cyme',1.6,4,5,14,'berry'],
 ['Populus balsamifera','tree',25,12,'spike',0.4,60,0,0,null],
 ['Salix bebbiana','tree',8,4.5,'spike',0.3,80,0,14,null],
];
code += 'const P = ' + JSON.stringify(P) + ';\nconst out = [];\n' + `
for (const [name, pt, h, w, arch, dcm, n, petals, stems, fruit] of P) {
  const p = { plant_type: pt, height_m: h, canopy_m: w, flowering_stems: stems };
  const d = dcm / 100, nat = woodyClusterSize(arch, d, n);
  const sh = _wbShare(d / nat);
  out.push({ name, natural_cm: +(nat * 100).toFixed(2), gain: +woodyBloomGain(p).toFixed(3), cards: woodyBloomCards(p),
             count_old: woodyBloomCount(p), share: sh,
             near: [clusterFlorets(arch, sh, Math.min(140, n), 30), clusterFlorets(arch, sh, Math.min(140, n), 48)],
             fruit_on: fruit ? woodyFruitCards(p, false) : null, fruit_held: fruit ? woodyFruitCards(p, true) : null });
}
console.log(JSON.stringify(out, null, 0));
console.log(JSON.stringify([9,10,11,12,1,2,3,4].map(m => fruitInSeason({fruit_start: 8, fruit_end: 9, fruit_held_until: 11}, m))));
console.log(JSON.stringify(clusterPlan('raceme', 27, 0.125, () => 0.5).filter(f => f.bud).length));
`;
new Function(code)();
