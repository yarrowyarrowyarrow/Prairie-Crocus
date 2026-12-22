// Emulates 01b-surface.js plantMaterial's bark lookup (lines 401, 408-410) to
// see what part of the 512-texel bark sheet a trunk shows.
//   vDetailPos = position + fract(dOff * 0.37) * 3.1     (unit frame + per-instance offset)
//   dUV = vec2(atan(vDetailPos.x, vDetailPos.z) * 0.6, vDetailPos.y * 3.0)
const fract = (v) => v - Math.floor(v);
function span(H, trunkR, wx, wz, axisOff) {
  // unit frame: 1 = the plant's height. A trunk of radius trunkR (m) standing axisOff (m) from the plant's axis.
  const r = trunkR / H, ox = fract(wx * 0.37) * 3.1, oz = fract(wz * 0.37) * 3.1, a0 = axisOff / H;
  let lo = Infinity, hi = -Infinity;
  for (let k = 0; k < 360; k++) {
    const a = k * Math.PI / 180, x = a0 + Math.cos(a) * r + ox, z = Math.sin(a) * r + oz;
    const u = Math.atan2(x, z) * 0.6;
    lo = Math.min(lo, u); hi = Math.max(hi, u);
  }
  return { offset: [ox.toFixed(2), oz.toFixed(2)], uSpan: hi - lo, texelsAcross: (hi - lo) * 512 };
}
const cases = [
  ['paper birch 20 m, trunk r 0.134 m (TRUNK_PIPE 0.0095*20/sqrt(2)), plant at the origin, trunk on the axis', 20, 0.134, 0, 0, 0],
  ['same, plant at (5.0, -7.0)', 20, 0.134, 5.0, -7.0, 0],
  ['same, plant at (12.3, 4.1)', 20, 0.134, 12.3, 4.1, 0],
  ['same at the origin, second trunk 0.14 m off the axis', 20, 0.134, 0, 0, 0.14],
  ['balsam poplar 25 m, trunk r 0.2375 m, at the origin', 25, 0.2375, 0, 0, 0],
  ['balsam poplar 25 m at (-3.4, 9.2)', 25, 0.2375, -3.4, 9.2, 0],
  ['saskatoon 4 m, stem r 0.019*sqrt(1.875*4/18)=0.0123 m, at (2.0, 3.0), stem 0.3 m off the axis', 4, 0.0123, 2.0, 3.0, 0.3],
  ['saskatoon 4 m stem at the origin, 0.3 m off the axis', 4, 0.0123, 0, 0, 0.3],
];
for (const [name, H, r, x, z, off] of cases) {
  const s = span(H, r, x, z, off);
  console.log(name + '\n   per-instance offset (unit frame) x,z = ' + s.offset.join(', ')
    + '   u spans ' + s.uSpan.toFixed(4) + ' of the sheet = ' + s.texelsAcross.toFixed(1) + ' texels round the whole stem');
}
// Vertical: 3 repeats of the 512-texel sheet in the plant's height, whatever the height.
for (const H of [0.5, 1.5, 4, 6, 8, 15, 20, 25]) {
  console.log('height ' + H + ' m: one sheet = ' + (H / 3).toFixed(2) + ' m of stem, a texel = ' + (H / 3 / 512 * 1000).toFixed(1) + ' mm; '
    + 'a papery band (3 to 16 texels) = ' + (3 * H / 3 / 512 * 100).toFixed(1) + ' to ' + (16 * H / 3 / 512 * 100).toFixed(1) + ' cm tall');
}
// Brightness: diffuse *= 1 + (d - 0.5) * 2 * amount, amount 0.5 for bark.
console.log('bark brightness multiplier range: ' + (1 + (0 - 0.5) * 2 * 0.5) + ' to ' + (1 + (1 - 0.5) * 2 * 0.5));
