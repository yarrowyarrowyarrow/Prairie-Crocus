// html/scene3d_thread.js: a background thread of the 3D viewer (V4.86, F396).
//
// A garden's month is worked out in numbers before any of it is drawn: every
// leaf and petal of each kind of plant that stands in it, every branch of its
// trees and their bark. That is seconds of arithmetic, and it was done between one
// frame and the next, with the window frozen. A thread does it beside the page:
// the same chunks, the same functions, the same numbers
// (tests/test_quick_scene.py has both do every plant). What comes back is a
// thing the page then finds already made (28g-ahead.js).
//
// It is no chunk of the viewer's: scene3d/chunks.js says which of those it
// loads (SCENE3D_THREAD), the ones that are arithmetic and touch no page.
//
// Told {files, three} first. Then {n, what, ...}, answered {n, out} or {n, wrong}.

self.window = self;                      // the chunks put a few of their functions there

// 01-core.js's two, to the last bit (tests/test_quick_scene.py): that chunk makes a page's canvas as it loads.
function mulberry32(a) {
  return function() {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function hashPid(pid) {
  if (pid == null) return 0;
  if (typeof pid === 'number') return Math.abs(pid);
  let h = 0; const s = String(pid);
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
  return Math.abs(h);
}
// 04-quality.js's, as each job says it is; and 22f-spraylook.js's answer, for whoever asks here has asked there.
let QUALITY = 1;
self.woodySpraysCan = () => true;

let threadReady = null;
async function threadLoad(m) {
  self.THREE = await import(m.three);
  importScripts(...m.files);
}

const THREAD_DOES = {
  // One kind of made plant at one stage, or one part of a shrub's (`part`, `kind`); `shape`, with how its card is bent.
  plant(m) {
    let model = m.part ? WOODY_MODELS[m.model] : HAND_MODELS[m.model];
    if (m.part) model = _wpKit(model, model.parts.find((q) => q.name === m.part), m.kind);
    const out = handArrays(model, m.stage, m.v, m.lod, m.H, m.W);
    if (m.shape) {
      const whole = {};
      for (const n of HAND_PARTS) whole[n] = out[n] && { attributes: { position: { array: out[n].attrs[0][1] } }, index: { array: out[n].index } };
      out.shape = _hdCardShape(whole, m.H);
    }
    return out;
  },
  bark(m) { return barkBytes(m.name); },
  // The pieces of a square of ground, and what its picture comes to (02g-ground.js).
  ground(m) { return groundBuilt(m.kind); },
  square(m) { return groundRead(m.kind, m.map, m.face, m.W, m.H, m.want); },
  // A tree or a shrub, and the leafy ends its crown is a picture of (28gc-aheadwoody.js).
  bodies(m) { return bodiesGiven(m); },
  ends(m) { return endsGiven(m); },
  // A bird's feathers, painted (21i-birdplumage.js, asked for by 28p-animals.js).
  coat(m) { return plSheet(m.look, birdSkin(m.look)); },
};

// The arrays of an answer, handed over and not copied.
function threadGives(x, all) {
  if (ArrayBuffer.isView(x)) all.add(x.buffer);
  else if (x && typeof x === 'object') for (const k in x) threadGives(x[k], all);
  return all;
}

self.onmessage = (e) => {
  const m = e.data;
  if (m.files) { threadReady = threadLoad(m); return; }
  threadReady.then(() => {
    const out = THREAD_DOES[m.what](m);
    self.postMessage({ n: m.n, out: out }, [...threadGives(out, new Set())]);
  }).catch((err) => self.postMessage({ n: m.n, wrong: String((err && err.stack) || err).slice(0, 400) }));
};
