// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── The person (V4.98, F406) ────────────────────────────────────────────────
//
// The owner, 26 December 2026: "The 3d human figure in the 3d view needs work to
// be more realistic." He was drawn here from lofts and balls until then, twice
// (V4.14, V4.34), and walked by sines. Now he is an older gardener out of
// Microsoft's Rocketbox library (MIT, assets/people/LICENSE.txt), whose face and
// work clothes are photographs and whose steps were recorded from a person.
// tools/person/ makes his file from the library's, and its README says what was
// done to him: his size, the colours of his clothes, his straw hat.
//
// The file is two skins on one set of bones, `body` and `head` (with the hat: the
// view from his own eyes leaves it out, 20d-bench.js), and his movements: `stand`,
// `look` (about him, once), `walk` and `run` (on the spot, both from the left foot
// furthest ahead, so one goes over into the other in step), `left` and `right`
// (half a turn), `sitdown`, `sit`, `rest` (sitting, his ankles crossed), `standup`,
// and `hold`, which is only his right arm and hand, holding a net out ahead of him.
//
// makeWalker() answers at once, with the group that 08-modes.js walks about and
// 06-fly.js stands in the yard for scale; he comes into it when his file is there. That is
// asked for before a door is entered, while nobody waits (manAhead, from
// 28ga-links.js). Where it cannot be read, a yard is walked with nobody in it.
//
// The pose is set by poseWalker from walkStep (08-modes.js), through a typeof
// guard, since this chunk loads after the loop has begun; and by 20d-bench.js for
// as long as a bench is in play.

const MAN = {
  file: './assets/people/gardener.glb',
  stride: { walk: 1.7457, run: 3.3929 },   // m that both feet's steps cover, as they were recorded (his file says the same)
  ease: 8,                   // how quickly one movement goes over into the next, a second
  look: { first: 8, again: 19 },           // s he stands until he looks about him, and until he does again
  arm: 50,                   // how much more his arm heeds the net than the rest of him
  still: 0.012,              // m that one of his ends moves before his shadow is laid again (01f-still.js): a man who stands only breathes
  dot: 0.4,                  // and less where the shadow's map is finer: no more than this much of a dot of it (V5.12, 01e-light.js)
  shade: 0.6,                // m: what is nearer than this to him, toward the sun, throws no shadow on him: that is he himself,
                             // and the yard's shadow map is too coarse for a sleeve. A tree does.
};

// The ground that a stride covers, of both feet. walkStep goes through the
// movement by the ground he has covered, so his feet do not skate.
function strideOf(running) { return running ? MAN.stride.run : MAN.stride.walk; }

// ── his file ────────────────────────────────────────────────────────────────
let _manNext = null;                       // the next one of him, asked for ahead
function _manComes() { return _manNext || (_manNext = new window.GLTFLoader().loadAsync(MAN.file).then(_manMade)); }

const _manSun = { value: new THREE.Vector3() };       // toward the sun, `shade` long
function _manShade(sh) {
  sh.uniforms.uManSun = _manSun;
  sh.vertexShader = sh.vertexShader
    .replace('#include <common>', '#include <common>\nuniform vec3 uManSun;')
    .replace('#include <shadowmap_vertex>', THREE.ShaderChunk.shadowmap_vertex
      .replace(/worldPosition \+ vec4\(/g, 'worldPosition + vec4( uManSun, 0.0 ) + vec4('));
}

// What the loader made of the file, as this chunk needs him.
function _manMade(file) {
  const root = file.scene, man = { root: root, skins: [], bones: {}, acts: {}, long: {}, has: {}, at: {}, hold: 0, stood: 0,
                                   turns: {}, grip: new THREE.Vector3(0.08, 0.03, 0) };
  const says = root.userData || {};
  if (says.grip) man.grip.fromArray(says.grip);
  for (const n of ['left', 'right']) man.turns[n] = (says.moves && says.moves[n] && says.moves[n].turns) || [0, 1];
  root.traverse((o) => {
    if (o.isBone) man.bones[o.name] = o;
    if (!o.isSkinnedMesh) return;
    man.skins.push(o); man[o.name] = o;
    o.castShadow = o.receiveShadow = true;
    // (Round him in any of his movements: three.js would work it out from every point of his first pose, and keep it.)
    o.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.9, -0.2), 1.5);
    const m = o.material;
    if (m.map) m.map.anisotropy = 8;
    m.onBeforeCompile = _manShade; m.customProgramCacheKey = () => 'man';
  });
  man.mixer = new THREE.AnimationMixer(root);
  for (const clip of file.animations) {
    const a = man.acts[clip.name] = man.mixer.clipAction(clip);
    a.play(); a.setEffectiveWeight(0);
    man.long[clip.name] = clip.duration;
    if (clip.name !== 'hold') { man.has[clip.name] = 0; man.at[clip.name] = 0; }
  }
  man.has.stand = 1;
  man.ends = ['Head', 'L_Hand', 'R_Hand', 'L_Calf', 'R_Calf', 'L_Foot', 'R_Foot'].filter((n) => man.bones[n]).map((n) => ({ bone: man.bones[n], at: new THREE.Vector3(NaN, NaN, NaN) }));
  return man;
}

// While nobody waits for anything: his file is read, his programs are asked for (LINKS, 28ga-links.js) and
// his pictures are given to the graphics card, one at a time. `ask` is what asks for them.
function manAhead(ask) {
  _manComes().then((man) => {
    ask((fn) => man.skins.forEach(fn));
    const pics = man.skins.flatMap((o) => [o.material.map, o.material.normalMap, o.material.roughnessMap]).filter(Boolean);
    const next = () => { const p = pics.shift(); if (p) { renderer.initTexture(p); setTimeout(next, 60); } };
    next();
  }).catch(_manFailed);
}
function _manFailed(e) {
  _manNext = null;
  console.warn('scene3d: nobody to walk the yard: ' + e);
}

// ── the walker ──────────────────────────────────────────────────────────────
// A group standing on its own origin, its front toward −z (walkerTurn, 08-modes.js).
function makeWalker() {
  const g = new THREE.Group();
  g.name = 'walker';
  const net = makeNet();                   // 20-walker.js; in his hand as soon as he has one
  net.visible = false;
  g.userData.net = net;
  g.userData.netSwing = 0;                 // rad, added to his shoulder by a swing of it
  g.userData.man = null;
  const comes = _manComes();
  _manNext = null;                         // (whoever makes a second gets a second)
  comes.then((man) => {
    man.root.rotation.y = Math.PI;         // his file's front is +z
    g.add(man.root);
    _manNet(g, man, net);
    manStep(man, { stand: 1 }, 1);
    g.userData.man = man;
  }).catch(_manFailed);
  return g;
}

// The net in his fist, pointing the way a net is held out (NET_HELD, 20-walker.js) when his arm holds it so.
const _mnA = new THREE.Matrix4(), _mnQ = new THREE.Quaternion(), _mnP = new THREE.Quaternion(), _mnV = new THREE.Vector3(), _mnW = new THREE.Vector3();
function _manNet(g, man, net) {
  man.hold = 1;
  manStep(man, { stand: 1 }, 1);
  const hand = man.bones.R_Hand;
  if (!hand) return;
  g.updateMatrixWorld(true);
  _mnA.copy(g.matrixWorld).invert().multiply(hand.matrixWorld).decompose(_mnV, _mnQ, _mnW);     // the hand, as the walker has it
  net.quaternion.copy(_mnQ.invert()).multiply(NET_HELD);
  net.position.copy(man.grip).sub(_mnV.set(0, NET_GRIP_M, 0).applyQuaternion(net.quaternion));
  hand.add(net);
  man.hold = 0;
}

// ── a frame of him ──────────────────────────────────────────────────────────
// `wants`: how much of each movement there is to be, together 1. He goes over to it within a moment
// (`ease`, else MAN.ease); where in a movement he is, is `man.at`, in seconds, and whoever plays it says so.
function manStep(man, wants, dt, ease) {
  const k = 1 - Math.exp(-(ease || MAN.ease) * dt);
  let all = 0;
  for (const n in man.has) {
    const want = wants[n] || 0;
    man.has[n] += (want - man.has[n]) * k;
    if (!want && man.has[n] < 2e-3) man.has[n] = 0;
    all += man.has[n];
  }
  for (const n in man.has) {
    const a = man.acts[n];
    a.time = Math.min(man.at[n], man.long[n]);
    a.setEffectiveWeight(man.has[n] / (all || 1));
  }
  if (man.acts.hold) man.acts.hold.setEffectiveWeight(man.hold < 2e-3 ? 0 : man.hold / (1 - man.hold + 1 / MAN.arm));
  man.mixer.update(0);
  _manSun.value.copy(sun.position).sub(sun.target.position).normalize().multiplyScalar(MAN.shade);
  if (_manStirs(man)) for (const o of man.skins) o.skeleton.turns = (o.skeleton.turns || 0) + 1;
}
// Has he moved, in himself, since his shadow was last laid? (Where his bones are, as they were last drawn, in his own frame.)
function _manStirs(man) {
  const frame = sun.shadow.camera, still = Math.min(MAN.still, MAN.dot * (frame.right - frame.left) / sun.shadow.mapSize.x); let far = !still;
  _mnA.copy(man.root.matrixWorld).invert();
  for (const o of man.ends) {
    _mnV.setFromMatrixPosition(o.bone.matrixWorld).applyMatrix4(_mnA);
    far = far || !(_mnV.distanceToSquared(o.at) < still * still);
  }
  if (far) for (const o of man.ends) o.at.setFromMatrixPosition(o.bone.matrixWorld).applyMatrix4(_mnA);
  return far;
}
// A movement that goes round and round is `dt` further on.
function manOn(man, name, dt) { man.at[name] = (man.at[name] + dt) % man.long[name]; }

// His arm goes out for the net, and back when it is put away; and a swing of it (swingNet, 20-walker.js) turns his
// shoulder, over whatever the movement has put there, about the walker's own x.
function manHolds(av, man, dt) {
  const net = av.userData.net;
  man.hold += ((net && net.visible ? 1 : 0) - man.hold) * (1 - Math.exp(-9 * dt));
}
function manSwings(av, man) {
  const by = av.userData.netSwing, arm = man.bones.R_UpperArm;
  if (!by || !arm) return;
  av.updateMatrixWorld(true);
  _mnP.copy(av.getWorldQuaternion(_mnQ).invert()).multiply(arm.parent.getWorldQuaternion(new THREE.Quaternion()));     // what he hangs by, as the walker has it
  _mnQ.setFromAxisAngle(_mnV.set(1, 0, 0), by);
  arm.quaternion.premultiply(_mnP.clone().invert().multiply(_mnQ).multiply(_mnP));
}

// He goes or stands. `stride` is walkStep's: 2π for the two steps of a stride; `moving` whether he does, `running` with Shift.
function poseWalker(av, stride, moving, running, dt, t) {
  const man = av && av.userData.man;
  if (!man) return false;
  dt = dt || 0.016;
  const round = ((stride / (2 * Math.PI)) % 1 + 1) % 1;
  man.at.walk = round * man.long.walk; man.at.run = round * man.long.run;
  manOn(man, 'stand', dt);
  // Standing for a while he looks about him, and goes on standing.
  man.stood = moving ? 0 : man.stood + dt;
  const since = (man.stood - MAN.look.first) % MAN.look.again, looks = man.stood > MAN.look.first && since < man.long.look - 0.4;
  man.at.look = looks ? since : man.at.look + dt;
  manHolds(av, man, dt);
  manStep(man, moving ? { [running ? 'run' : 'walk']: 1 } : looks ? { look: 1 } : { stand: 1 }, dt, looks || man.has.look ? 4 : 0);
  manSwings(av, man);
  return true;
}

// Where his eyes are, in the scene; null while he has not come.
function manEyes(man, out) {
  if (!man || !man.bones.LEye || !man.bones.REye) return null;
  man.root.updateWorldMatrix(true, true);
  return out.setFromMatrixPosition(man.bones.LEye.matrixWorld).add(_mnV.setFromMatrixPosition(man.bones.REye.matrixWorld)).multiplyScalar(0.5);
}
