// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC script by
// the bootstrap in scene3d.html (html/scene3d/chunks.js) — it shares the
// global scope with its siblings, so load ORDER is dependency order. Do not
// add ES `import`/`export` here.

// ── Labels that do not pile up (V4.09, F314) ────────────────────────────────
// Design principle P5 (perception is constructed, not received) — see
// docs/DESIGN_PHILOSOPHY.md: a pile of words over a plant shows nothing.
//
// From the V3.98 polish review: labels hidden where they collide on screen,
// the nearest winning, and one species repeated said once, with its count.
// Two kinds of label are left since V4.06 took Show its plants' away: the
// food-web threads a card draws in Look closer (10-inspect.js, staggered along
// their threads by index and nothing else until now), and the name labels of
// the reference window's 🔎 Identify (07-wildlife.js, 19-roster.js). Both are
// put through one rule here, every frame, after they have been sized:
//
//   0. none is drawn smaller than the app's 12 px of text (LABEL_MIN_PX);
//   1. of the labels with the same words (the same species, or the same
//      plant and use), keep the nearest, and say how many there are: "×3";
//   2. nearest first, show a label only where it overlaps none already shown.
//
// A label that loses is hidden, never moved: a moved label points at the
// wrong thing. The rectangles are worked out on screen from each sprite's
// world size and the camera (labelRect), so the rule holds from the street
// and from above. `pickLabels` is pure, and runs under Node in
// tests/test_label_declutter.py word for word.

// The gap, in CSS pixels, two labels must keep to both be shown.
const LABEL_GAP_PX = 2;
// A label's box is never drawn shorter than this on screen: its words are
// 40 of setSpriteText's 60 canvas pixels (06-fly.js), so 18 px of box is the
// app's 12 px of text. The threads' labels were sized in metres alone and
// measured 10–11 px of box, 7 px of text, from a metre or two off (V4.09).
const LABEL_MIN_PX = 18;

// items: [{id, key, d, x, y, w, h}], a rectangle centred on (x, y) in pixels,
// d its distance from the camera. Returns {id: count} for the labels to show,
// count being how many items shared the shown one's key.
function pickLabels(items, gap) {
  const g = gap == null ? LABEL_GAP_PX : gap;
  const best = new Map(), count = new Map();
  const before = (a, b) => a.d - b.d || (String(a.id) < String(b.id) ? -1 : 1);
  for (const it of items || []) {
    if (!it || !isFinite(it.x) || !isFinite(it.y) || !isFinite(it.d)) continue;
    count.set(it.key, (count.get(it.key) || 0) + 1);
    const b = best.get(it.key);
    if (!b || before(it, b) < 0) best.set(it.key, it);
  }
  const kept = [], out = {};
  for (const it of [...best.values()].sort(before)) {
    const hit = kept.some((k) => Math.abs(k.x - it.x) * 2 < k.w + it.w + 2 * g
                              && Math.abs(k.y - it.y) * 2 < k.h + it.h + 2 * g);
    if (hit) continue;
    kept.push(it);
    out[it.id] = count.get(it.key);
  }
  return out;
}

// The words a label shows for a count.
function labelWords(text, n) { return n > 1 ? text + ' ×' + n : text; }

// A sprite's rectangle on screen, in CSS pixels, or null when it is behind
// the camera. A sprite always faces the camera, so its height on screen is its
// world height over the view's height at its depth.
function labelRect(sprite) {
  const v = sprite.position.clone().project(camera);
  if (!(v.z > -1 && v.z < 1)) return null;
  const el = renderer.domElement;
  const W = el.clientWidth || el.width, H = el.clientHeight || el.height;
  const fwd = new THREE.Vector3();
  camera.getWorldDirection(fwd);
  const depth = sprite.position.clone().sub(camera.position).dot(fwd);
  if (!(depth > 0)) return null;
  const h = sprite.scale.y / (2 * depth * Math.tan(camera.fov * Math.PI / 360)) * H;
  return { x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H,
           w: h * (sprite.scale.x / (sprite.scale.y || 1)), h: h,
           d: camera.position.distanceTo(sprite.position) };
}

// entries: [{sprite, key, text}], the labels wanted this frame, already sized.
// Raises any to the readable size, hides the ones that lose, and writes the
// count on the ones that stay.
function declutterLabels(entries) {
  const items = [];
  entries.forEach((e, i) => {
    let r = labelRect(e.sprite);
    if (r && r.h > 0 && r.h < LABEL_MIN_PX) {
      const k = LABEL_MIN_PX / r.h;
      e.sprite.scale.x *= k; e.sprite.scale.y *= k;
      r = labelRect(e.sprite);
    }
    if (r) items.push(Object.assign({ id: i, key: e.key }, r));
  });
  const shown = pickLabels(items);
  entries.forEach((e, i) => {
    const n = shown[i];
    e.sprite.visible = !!n;
    if (!n) return;
    const want = labelWords(e.text, n);
    if (e.sprite.userData.shownText !== want) {
      setSpriteText(e.sprite, want);
      e.sprite.userData.shownText = want;
      // The words changed width: keep the height, follow the new aspect.
      e.sprite.scale.x = (e.sprite.userData.aspect || 4) * e.sprite.scale.y;
    }
  });
}

// The threads' labels (10-inspect.js), keyed by their words.
function declutterThreadLabels(group) {
  if (!group) return;
  const entries = [];
  for (const o of group.children) {
    if (o.userData && o.userData.threadLabel) {
      entries.push({ sprite: o, key: o.userData.labelText, text: o.userData.labelText });
    }
  }
  declutterLabels(entries);
}

// Identify's name labels (07-wildlife.js), keyed by the creature's name, of
// the ones the wildlife loop left visible (labelWanted, within 13 m).
function declutterWildLabels(critters) {
  const entries = [];
  for (const c of critters || []) {
    if (!c.label || !c.label.visible) continue;
    const name = (c.obj && c.obj.userData.critterInfo && c.obj.userData.critterInfo.name) || '?';
    entries.push({ sprite: c.label, key: name, text: name });
  }
  declutterLabels(entries);
}
