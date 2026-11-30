// The Butler Farm Show grounds at 6:11 p.m. on July 13, 2024, shared by the opening page and the explore page.
// Units are metres: x = east, y = up, z = south; the origin is the ground under the podium.
// Numbers come from the scene thread's solve (scene/camera_solve.json) and the 3D thread's head model and bullet path.
(function () {
const V = (...a) => new THREE.Vector3(...a);
const G = {
  head: [0, 3.30, 0],                 // Trump's ear canals (mid-point)
  muzzle: [45.0, 4.79, -131.9],       // Crooks's rifle on the AGR roof ridge
  rifleBearing: 18.8,                 // degrees from true north, seen from the podium
  headRel: 10,                        // his face 10 degrees short of the rifle when hit (the 3D thread's combined video and wound estimate)
  pivot: [0, -30, -15],               // the simulation turns the head about the top of the second neck vertebra (head frame, mm)
  cam: { pos: [-30.4, 3.8, -10.5], yaw: 108.872, pitch: -1.439, fpx: 26910 }, // RSBN camera, fitted to frame 15039
  stageFacing: 290.5,
  counterSniper: [41.4, 6.6, 31.4],   // Senate committee report, page 26, marker H1: west end of the south barn roof
  sun: { az: 275.5, el: 27.8 }        // computed for 6:11 p.m. EDT at the show grounds
};
function fwd(yawDeg, pitchDeg) { const y = yawDeg * Math.PI / 180, p = pitchDeg * Math.PI / 180; return V(Math.sin(y) * Math.cos(p), Math.sin(p), -Math.cos(y) * Math.cos(p)); }
const ARRIVAL = V(...G.head), M = V(...G.muzzle), CS = V(...G.counterSniper);
const FACE = fwd(G.stageFacing, 0), LAT = fwd(G.stageFacing - 270, 0);
const BROADCAST = { pos: V(...G.cam.pos), dir: fwd(G.cam.yaw, G.cam.pitch), vfov: 2 * Math.atan(540 / G.cam.fpx) * 180 / Math.PI };
const dirShot = ARRIVAL.clone().sub(M).normalize();
function headXf(p) { // head frame (mm; x his left, y up, z face) to world, face toward the rifle (rel 0)
  const th = Math.PI - G.rifleBearing * Math.PI / 180;
  return V(p[0] / 1000, p[1] / 1000, p[2] / 1000).applyAxisAngle(V(0, 1, 0), th).add(ARRIVAL);
}
// the 3D thread's bullet path through his right ear (top_down_view.json, head frame at rel 10): this is where it crosses the ear-canal plane
const EARPT = (() => { const th = Math.PI - (G.rifleBearing - G.headRel) * Math.PI / 180; return V(-93.4 / 1000, 7.15 / 1000, 0).applyAxisAngle(V(0, 1, 0), th).add(ARRIVAL); })();
const SHOT_A = EARPT.clone().addScaledVector(dirShot, -EARPT.distanceTo(M)), SHOT_B = EARPT.clone().addScaledVector(dirShot, 26);
const SHOT_EAR_FRAC = EARPT.distanceTo(SHOT_A) / SHOT_B.distanceTo(SHOT_A);

// ---- helpers ----
const loader = new THREE.GLTFLoader();
async function loadTxt(u) { if (/\.glb$/.test(u)) { const b = await (await fetch(u)).arrayBuffer(); return new Promise((res, rej) => loader.parse(b, '', res, rej)); }   /* binary models load as they are */
  const t = (await (await fetch(u)).text()).trim(); const bin = atob(t); const buf = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i); return new Promise((res, rej) => loader.parse(buf.buffer, '', res, rej)); }
// trimesh writes no normals and stores colours as sRGB bytes; three.js wants normals and linear colours
function fixGeom(g) { g = g.index ? g.toNonIndexed() : g; g.computeVertexNormals(); const ca = g.attributes.color; if (ca) { const k = ca.normalized ? (ca.array instanceof Uint8Array ? 255 : 65535) : 1, out = new Float32Array(ca.count * 3), c = new THREE.Color(); for (let i = 0; i < ca.count; i++) { c.setRGB(ca.getX(i) / k, ca.getY(i) / k, ca.getZ(i) / k).convertSRGBToLinear(); out.set([c.r, c.g, c.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(out, 3)); } return g; }
// A line from a to b drawn as short tube segments, each sized for its own distance from the camera, so the line keeps
// the same on-screen width from end to end. update() sets the width in pixels, a minimum radius in metres (applied near
// the ear, so close views show the bullet's real 5.7 mm calibre) and how much of the line is drawn (0 to 1).
function line(a, b, color, n = 48) {
  const g = new THREE.Group(), mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 1 }), d = b.clone().sub(a), segs = [];
  const geo = new THREE.CylinderGeometry(1, 1, 1, 8, 1, true); geo.translate(0, 0.5, 0); geo.rotateX(Math.PI / 2);
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(geo, mat); m.position.copy(a).addScaledVector(d, i / n); m.lookAt(b); m.userData.mid = a.clone().addScaledVector(d, (i + 0.5) / n); g.add(m); segs.push(m); }
  const len = d.length();
  g.userData.update = (cam, H, px, minR, frac) => {
    const k = Math.tan(cam.fov * Math.PI / 360) * 2 * px / H;
    segs.forEach((m, i) => { const f0 = i / n, f1 = (i + 1) / n; const vis = Math.max(0, Math.min(1, (frac - f0) / (f1 - f0)));
      const dc = cam.position.distanceTo(m.userData.mid); m.visible = vis > 0 && dc > (g.userData.near || 6); if (!m.visible) return; /* segments right at the camera would fill the view */ const r = Math.max(minR * Math.max(0, 1 - m.userData.mid.distanceTo(EARPT) / 6), cam.position.distanceTo(m.userData.mid) * k); /* the true calibre only near the ear */ m.scale.set(r, r, len / n * vis); });
  };
  g.userData.mat = mat; return g;
}
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// ---- sky and light ----
function skyTexture() {
  const c = document.createElement('canvas'); c.width = 4; c.height = 256; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 256);
  g.addColorStop(0, '#9fb0bf'); g.addColorStop(0.55, '#c9d0d4'); g.addColorStop(1, '#e4e3de'); x.fillStyle = g; x.fillRect(0, 0, 4, 256);
  const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return t;
}
function lights(scene, shadows) {
  scene.add(new THREE.HemisphereLight(0xe6e8ea, 0x5e5850, 0.66));
  const sun = new THREE.DirectionalLight(0xffeccc, 1.05), s = G.sun, az = s.az * Math.PI / 180, el = s.el * Math.PI / 180;
  const toSun = V(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
  const focus = V(5, 0, -30); sun.position.copy(focus).addScaledVector(toSun, 300); sun.target.position.copy(focus); scene.add(sun, sun.target);
  if (shadows) {
    sun.castShadow = true; const sc = sun.shadow.camera; sc.left = -150; sc.right = 150; sc.top = 150; sc.bottom = -150; sc.near = 50; sc.far = 600;
    sun.shadow.mapSize.set(shadows, shadows); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.04;
  }
  return sun;
}

// ---- people ----
let ROWS = [];   // bleacher rows, written by scripts/make_glb.py from the stands traced on the Task Force drone photograph
function crowdSpots() {
  seed = 7; const near = [], far = [];
  for (const r of ROWS) {            // bleacher rows: people stand on each step, facing out of the stand
    const c = V(...r.c), n = Math.floor(r.w / 0.58), face = V(r.face[0], 0, r.face[1]), lat = V(r.lat[0], 0, r.lat[1]);
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n - 0.5 + (rnd() - 0.5) * 0.02;
      const p = c.clone().addScaledVector(lat, u * r.w).addScaledVector(face, (rnd() - 0.5) * 0.2); p.y = r.h;
      near.push({ p, dir: face, turn: (rnd() - 0.5) * 0.6, k: 0.92 + rnd() * 0.14 });
    }
  }
  const riser = V(G.cam.pos[0], 0, G.cam.pos[2]);
  for (let i = 0; i < 4200; i++) {   // the crowd in the field in front of the stage
    const a = 7 + Math.pow(rnd(), 0.8) * 100, l = (rnd() - 0.5) * (34 + a * 0.55);
    const p = V().addScaledVector(FACE, a).addScaledVector(LAT, l); p.y = 0;
    if (p.distanceTo(riser) < 6.5) continue;
    (a < 14 ? near : far).push({ p, dir: FACE.clone().negate(), turn: (rnd() - 0.5) * 0.8, k: 0.9 + rnd() * 0.16 });
  }
  return { near, far };
}
// The palette: the grounds are drawn like an architect's model, in warm greys, so that only Trump, the bullet's path and
// the markers carry colour. GRADE pulls any colour most of the way to a warm grey of the same lightness.
const WARM = new THREE.Color(1.0, 0.93, 0.84);
function grade(c, k = 0.82) { const L = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b; return c.lerp(WARM.clone().multiplyScalar(L * 1.08), k); }
function gradeAttr(geo, k) { const a = geo.getAttribute('color'); if (!a) return; const c = new THREE.Color(); for (let i = 0; i < a.count; i++) { c.setRGB(a.getX(i), a.getY(i), a.getZ(i)); grade(c, k); a.setXYZ(i, c.r, c.g, c.b); } a.needsUpdate = true; }
const SHIRTS = [0xb04a44, 0x9c5a52, 0xe6e1d8, 0xe6e1d8, 0xd2ccc2, 0x3a3d44, 0x55565a, 0x8a8a86, 0x6f7a86, 0xa9a39a], SKINS = [0xd9b8a0, 0xd0ac92, 0xc9a387, 0xb68d70, 0x8f6c55];
function crowd(glb, spots, parent, shadows) {
  const poses = {}; glb.scene.traverse(o => { if (o.isMesh) { const [pid, part] = o.name.split('_'); const g = fixGeom(o.geometry); if (part === 'rest') gradeAttr(g, 0.7); (poses[pid] = poses[pid] || {})[part] = g; } });
  const pids = Object.keys(poses).sort(), byPose = pids.map(() => []); spots.forEach(sp => byPose[Math.floor(rnd() * pids.length)].push(sp));
  const restMat = new THREE.MeshLambertMaterial({ vertexColors: true }), tintMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const q = new THREE.Quaternion(), e = new THREE.Euler(), col = new THREE.Color(), X = new THREE.Matrix4();
  pids.forEach((pid, j) => { const list = byPose[j]; if (!list.length) return;
    const ims = ['rest', 'shirt', 'skin'].map(k => { const im = new THREE.InstancedMesh(poses[pid][k], k === 'rest' ? restMat : tintMat, list.length); im.castShadow = !!shadows; im.receiveShadow = false; return im; });
    list.forEach((sp, i) => { e.set(0, Math.atan2(sp.dir.x, sp.dir.z) + sp.turn, 0); q.setFromEuler(e); const h = 1.72 * sp.k; X.compose(sp.p, q, V(h, h, h)); ims.forEach(im => im.setMatrixAt(i, X));
      ims[1].setColorAt(i, grade(col.setHex(SHIRTS[Math.floor(rnd() * SHIRTS.length)]).convertSRGBToLinear(), 0.55)); ims[2].setColorAt(i, grade(col.setHex(SKINS[Math.floor(rnd() * SKINS.length)]).convertSRGBToLinear(), 0.5)); });
    parent.add(...ims); });
}

// ---- Trump's body: a rigged suited figure posed with its hands on the podium; the project's head replaces its own ----
const DECK = 1.5;
const podC = V().addScaledVector(FACE, 0.45).addScaledVector(LAT, 0.18);
// Bone names lose their dots in the loader. Quaternius "Ultimate Animated Character Pack", Suit_Male (public domain).
const RIG = { neck: 'Neck', head: 'Head', arms: [['UpperArmL', 'LowerArmL', 'FistL'], ['UpperArmR', 'LowerArmR', 'FistR']], suit: ['Black'], shirt: ['Shirt'], shoulderW: 0.36 };
// Trump himself: 3designer94's Character Creator model (RenderHub, bought by Sam for personal use), centimetres, z up
const CLIP_HAIR = true;   // hair above the cap rim is cut away so strands cannot poke through the crown
const TRUMP = { height: 1.90, torsoTurn: 20, lean: 9, roll: 0, bodyUp: 0, hands: [[0.38, -0.2, 1.37], [0.38, -0.2, 1.37]],   /* palms down on the lectern's top corners */ handRoll: -150, neckShare: 0.4, hide: /Leg|Scalp|Hair|Skin_Head|Eye|Cornea|Brow|Eyelash|Teeth|Tongue|FS_Tie/,   // his own head is replaced by the project's head model, the one the simulation uses (see build)
    // no tie at Butler: he wore an open collar
  headMats: /Skin_Head|Eye|Cornea|Brow|Eyelash|Hair|Scalp/, cap: { width: 0.205, len: 1.15, tall: 0.82, up: 0.03, fwd: 0.0, tilt: -4, bill: 0.8, crown: 0.3 }, capFit: { gap: 0.006, blend: 0.05, centreUp: 0.05, centreFwd: 0.0 } /* pulled well down, the brim low over his eyes, as he wore it */, look: { skin: 0xa99f93, hair: 0xb8afa2, capSat: 0.5, capDark: 0.85 } /* Sam 2026-10-16: his head, hair and hands in the model's warm grey; the cap toned down */, bones: { neck: 'CC_Base_NeckTwist01', head: 'CC_Base_Head', arms: [['CC_Base_L_Upperarm', 'CC_Base_L_Forearm', 'CC_Base_L_Hand'], ['CC_Base_R_Upperarm', 'CC_Base_R_Forearm', 'CC_Base_R_Hand']] } };
if (typeof window !== 'undefined' && window.FIT) { const F = window.FIT; if (F.cap) Object.assign(TRUMP.cap, F.cap); Object.keys(F).forEach(k => { if (k !== 'cap') TRUMP[k] = F[k]; }); }   // test hook for fitting the figure to the broadcast frame
const HANDS = [-1, 1].map((sd, i) => { const [lat, face, up] = TRUMP.hands[i]; const h = podC.clone().addScaledVector(LAT, sd * lat).addScaledVector(FACE, face); h.y = DECK + up; return h; });   // where each hand rests on the lectern
function poseTrump(gl, shadows, capGl) {
  const root = new THREE.Group(), W = gl.scene; W.rotation.x = -Math.PI / 2; root.add(W);
  const hairCut = new THREE.Plane(V(0, -1, 0), 0), bones = {}, headMats = [], hairMats = []; W.traverse(o => { if (o.name && !bones[o.name]) bones[o.name] = o; });
  W.traverse(o => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = !!shadows; const m = o.material, n = m.name;
    if (TRUMP.hide.test(n) || (o.name.startsWith('Slick') )) { o.visible = false; return; }
    m.metalness = 0; m.roughness = /Skin/.test(n) ? 0.62 : 0.8; if (/Std_Skin|Std_Nails/.test(n)) { m.map = null; m.color.set(TRUMP.look.skin).convertSRGBToLinear(); } m.transparent = true; m.depthWrite = true; m.userData.fixed = true;
    if (/Hair|Brow|Eyelash/.test(n)) { m.alphaTest = /Hair/.test(n) ? 0.22 : 0.45; m.side = THREE.DoubleSide; m.roughness = 0.9;
      // the cut-out test scales with the fade, so hair strands fade smoothly instead of vanishing at the threshold (and no shader rebuild)
      m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <alphatest_fragment>', '#ifdef ALPHATEST\n if ( diffuseColor.a < ALPHATEST * opacity ) discard;\n#endif'); }; }
    if (/Hair/.test(n)) { o.renderOrder = 1; hairMats.push(m); }   // hair draws after the skin, so the ear shows through it when it fades
    if (/Hair/.test(n)) m.clippingPlanes = [hairCut];   // hair under the cap's crown is cut away so it cannot poke through
    if (TRUMP.headMats.test(n)) { m.userData.alphaTest = m.alphaTest; headMats.push(m); } });
  root.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(root); root.scale.setScalar(TRUMP.height / (box.max.y - box.min.y));
  // torso turned part of the way to his right; the neck and head make up the rest of the turn to the angle at the shot
  const torso = fwd(G.stageFacing + TRUMP.torsoTurn, 0); root.rotation.y = Math.atan2(torso.x, torso.z); root.updateMatrixWorld(true);
  // his mid-porion (between the ear canals), found on the head mesh in the rest pose and carried by the head bone
  const headMesh = []; W.traverse(o => { if (o.isMesh && /Skin_Head/.test(o.material.name)) headMesh.push(o); });
  let top = -1e9; const P = [], v = V(); headMesh.forEach(o => { const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); P.push(v.clone()); top = Math.max(top, v.y); } });
  const hs = TRUMP.height / 1.9, band = P.filter(p => p.y < top - 0.105 * hs && p.y > top - 0.15 * hs), side = V().crossVectors(V(0, 1, 0), torso).normalize();
  const sd = p => p.dot(side), L = band.reduce((a, p) => sd(p) > sd(a) ? p : a), R = band.reduce((a, p) => sd(p) < sd(a) ? p : a);
  const porion = L.clone().add(R).multiplyScalar(0.5); porion.y = top - 0.125 * hs;
  const porLocal = bones[TRUMP.bones.head].worldToLocal(porion.clone());
  // the red campaign cap he wore at Butler, carried by the head bone: vanart's Sketchfab "Baseball Cap" (CC BY), painted red with the
  // lettering on the front and the flag on his left side (capscripts/paint.py). Its local frame: band at y 0, bill toward +z.
  const cap = new THREE.Group(), C = TRUMP.cap; let capMat;
  { const cs = capGl.scene; cs.updateMatrixWorld(true); const crown = cs.getObjectByName('mainCap') || cs;
    // reshape the stock cap toward his structured campaign cap: a taller front crown and a shorter bill
    { const cb = new THREE.Box3().setFromObject(crown), y0 = cb.min.y, yb = y0 + 0.3 * (cb.max.y - y0), z0 = cb.min.z, z1 = cb.max.z, bill = cs.getObjectByName('bill'), zb = bill ? new THREE.Box3().setFromObject(bill).min.z : 0, w = V();
      cs.traverse(o => { if (!o.isMesh) return; const g = o.geometry = o.geometry.clone(), inv = o.matrixWorld.clone().invert();
        { const q = g.attributes.position, qa = q.isInterleavedBufferAttribute ? q.data.array : q.array, k = q.normalized ? (qa instanceof Int16Array ? 1 / 32767 : qa instanceof Int8Array ? 1 / 127 : qa instanceof Uint16Array ? 1 / 65535 : 1) : 1;   // the cap is stored quantized; edit it in floats
          const f = new Float32Array(q.count * 3); for (let i = 0; i < q.count; i++) { f[3 * i] = q.getX(i) * k; f[3 * i + 1] = q.getY(i) * k; f[3 * i + 2] = q.getZ(i) * k; } g.setAttribute('position', new THREE.BufferAttribute(f, 3)); }
        const pa = g.attributes.position;
        for (let i = 0; i < pa.count; i++) { w.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld);
          if (o === bill) w.z = zb + (w.z - zb) * C.bill;
          else { const t = Math.min(1, Math.max(0, (w.z - z0) / (z1 - z0))); w.y += C.crown * t * t * Math.max(0, w.y - yb); }   // only above the band, so the bill stays joined
          w.applyMatrix4(inv); pa.setXYZ(i, w.x, w.y, w.z); }
        g.deleteAttribute('normal'); g.computeVertexNormals(); g.computeBoundingBox(); g.computeBoundingSphere(); }); }
    const bb = new THREE.Box3().setFromObject(crown);
    const k = C.width / (bb.max.x - bb.min.x), c = bb.getCenter(V()); cs.position.set(-c.x * k, -bb.min.y * k * C.tall, -c.z * k * C.len); cs.scale.multiplyScalar(k); cs.scale.z *= C.len; cs.scale.y *= C.tall;
    const tilt = new THREE.Group(); tilt.rotation.x = -C.tilt * Math.PI / 180; tilt.add(cs); cap.add(tilt);
    cs.traverse(o => { if (!o.isMesh) return; o.castShadow = !!shadows; capMat = o.material; o.material.transparent = true; o.material.depthWrite = true; o.material.side = THREE.DoubleSide; o.material.roughness = 0.95;
      const L = TRUMP.look; o.material.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>\n{ float l = dot(diffuseColor.rgb, vec3(0.299, 0.587, 0.114)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(l), ${L.capSat.toFixed(2)}) * ${L.capDark.toFixed(2)}; }`); }; o.material.customProgramCacheKey = () => 'captone'; }); }   // the cap toned down: less saturated, a little darker
  cap.material = capMat;
  cap.position.set(0, C.up, C.fwd);   // in the project head's frame (metres, y up, z toward his face); build() puts it on that head, so it turns and tilts with it
  // he leaned into the lectern: the lean is shared between the two spine joints, about his left-right axis
  { const sideAx = V().crossVectors(V(0, 1, 0), torso).normalize(); ['CC_Base_Spine01', 'CC_Base_Spine02'].forEach(n => { const b = bones[n]; if (!b) return; root.updateMatrixWorld(true);
    const pw = b.parent.getWorldQuaternion(new THREE.Quaternion()), qr = new THREE.Quaternion().setFromAxisAngle(sideAx, TRUMP.lean / 2 * Math.PI / 180).multiply(new THREE.Quaternion().setFromAxisAngle(torso, TRUMP.roll / 2 * Math.PI / 180)); b.quaternion.premultiply(pw.clone().invert().multiply(qr).multiply(pw)); }); root.updateMatrixWorld(true); }
  // turn the neck and head to a given angle (degrees short of the rifle) and keep the mid-porion on the bullet's model head
  const rest = { neck: bones[TRUMP.bones.neck].quaternion.clone(), head: bones[TRUMP.bones.head].quaternion.clone() };
  const turnBone = (b, deg) => { const pw = b.parent.getWorldQuaternion(new THREE.Quaternion()), qr = new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), deg * Math.PI / 180); b.quaternion.premultiply(pw.clone().invert().multiply(qr).multiply(pw)); };
  const setTurn = rel => {
    bones[TRUMP.bones.neck].quaternion.copy(rest.neck); bones[TRUMP.bones.head].quaternion.copy(rest.head); root.updateMatrixWorld(true);
    let d = (G.stageFacing + TRUMP.torsoTurn) - (G.rifleBearing - rel); d = ((d + 540) % 360) - 180;   // compass degrees to turn; a turn to his right is clockwise from above
    turnBone(bones[TRUMP.bones.neck], d * TRUMP.neckShare); root.updateMatrixWorld(true); turnBone(bones[TRUMP.bones.head], d * (1 - TRUMP.neckShare)); root.updateMatrixWorld(true);
    const now = bones[TRUMP.bones.head].localToWorld(porLocal.clone()); root.position.add(ARRIVAL.clone().sub(now)); root.position.y += TRUMP.bodyUp; root.updateMatrixWorld(true);   // bodyUp: his shoulders sit higher on the project's head than the model's long neck allows
  };
  setTurn(G.headRel);
  // hands onto the lectern by two-bone IK, elbows hanging down and back like a man leaning on it
  const aimBone = (b, from, to) => { root.updateMatrixWorld(true); const qr = new THREE.Quaternion().setFromUnitVectors(from.clone().normalize(), to.clone().normalize()), pw = b.parent.getWorldQuaternion(new THREE.Quaternion()); b.quaternion.premultiply(pw.clone().invert().multiply(qr).multiply(pw)); root.updateMatrixWorld(true); };
  const HR_ = V().crossVectors(torso, V(0, 1, 0));   // his right
  TRUMP.bones.arms.forEach(([up, lo, hand]) => { root.updateMatrixWorld(true);
    const S = bones[up].getWorldPosition(V()), E = bones[lo].getWorldPosition(V()), Hn = bones[hand].getWorldPosition(V()), a = S.distanceTo(E), c = E.distanceTo(Hn);
    const out = S.clone().sub(root.getWorldPosition(V())).setY(0).normalize(), R0 = root.getWorldPosition(V());   // each hand takes the lectern corner on its own side
    const tgt = HANDS.slice().sort((p, q) => q.clone().sub(R0).dot(out) - p.clone().sub(R0).dot(out))[0], d = Math.min(tgt.distanceTo(S), (a + c) * 0.98), dir = tgt.clone().sub(S).normalize();
    const pole = V(0, -1, 0).addScaledVector(torso, -0.6).addScaledVector(out, 0.35);
    const perp = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize(), cosA = (a * a + d * d - c * c) / (2 * a * d), elbow = S.clone().addScaledVector(dir, a * cosA).addScaledVector(perp, a * Math.sqrt(Math.max(0, 1 - cosA * cosA)));
    aimBone(bones[up], E.clone().sub(S), elbow.clone().sub(S));
    const E2 = bones[lo].getWorldPosition(V()), H2 = bones[hand].getWorldPosition(V()); aimBone(bones[lo], H2.clone().sub(E2), tgt.clone().sub(E2));
    // roll the hand palm-down onto the lectern, about the forearm's own line
    { const b = bones[hand], ax = tgt.clone().sub(E2).normalize(), pw = b.parent.getWorldQuaternion(new THREE.Quaternion());
      const qr = new THREE.Quaternion().setFromAxisAngle(ax, TRUMP.handRoll * Math.PI / 180); b.quaternion.premultiply(pw.clone().invert().multiply(qr).multiply(pw)); root.updateMatrixWorld(true); }
  });
  root.updateMatrixWorld(true);
  root.userData.setTurn = setTurn; root.userData.hairCut = hairCut; root.userData.cap = cap;
  root.userData.updateCut = () => { if (!cap.parent) return; cap.updateMatrixWorld(true); const up = V(0, 1, 0).applyQuaternion(cap.getWorldQuaternion(new THREE.Quaternion())), rim = cap.localToWorld(V(0, 0.016, 0)); hairCut.normal.copy(up).negate(); hairCut.constant = up.dot(rim); };
  let headA = 1, hairA = 1;
  const fade = () => { if (root.userData.hairMesh) root.userData.hairMesh.userData.setFade(headA, hairA); headMats.forEach(m => { m.opacity = headA * (hairMats.includes(m) ? hairA : 1); m.visible = m.opacity > 0.002; m.depthWrite = headA > 0.5; }); cap.material.opacity = headA; cap.visible = headA > 0.002; cap.material.depthWrite = headA > 0.5; };   // a fading head stops hiding the skull behind it
  root.userData.setHead = a => { headA = a; fade(); };
  root.userData.setHair = a => { hairA = a; fade(); };   // the hair alone, so the right ear can be seen from behind
  return root;
}
function poseBody(gl, shadows) {
  const root = gl.scene, bones = {}; root.traverse(o => { if (o.isBone) bones[o.name] = o; });
  root.traverse(o => { if (o.isMesh) { o.frustumCulled = false; o.castShadow = !!shadows; const n = o.material.name; o.material = new THREE.MeshLambertMaterial({ color: RIG.suit.includes(n) ? 0x121827 : RIG.shirt.includes(n) ? 0xf4f2ee : n === 'Skin' ? 0xe0a98a : 0x222222, skinning: o.isSkinnedMesh }); } });
  const wp = b => { root.updateMatrixWorld(true); return b.getWorldPosition(V()); };
  const sw = wp(bones[RIG.arms[0][0]]).distanceTo(wp(bones[RIG.arms[1][0]])); root.scale.multiplyScalar(RIG.shoulderW / sw);
  root.rotation.y = Math.atan2(FACE.x, FACE.z);
  const nk = wp(bones[RIG.neck]); root.position.add(headXf([0, -105, -30]).sub(nk));   // the body's neck under the head model's neck, so the skull stays out of the torso
  bones[RIG.head].scale.setScalar(0.01); RIG.arms.forEach(a => bones[a[2]].scale.setScalar(0.6));   // the stylised fists are oversized
  RIG.arms.forEach(([up, lo, fist]) => {   // hands onto the podium by cyclic coordinate descent
    const tgt = HANDS.slice().sort((a, b) => a.distanceTo(wp(bones[up])) - b.distanceTo(wp(bones[up])))[0];
    for (let k = 0; k < 30; k++) for (const bn of [lo, up]) {
      const b = bones[bn], bp = wp(b), e = wp(bones[fist]).sub(bp).normalize(), t = tgt.clone().sub(bp).normalize();
      const qr = new THREE.Quaternion().setFromUnitVectors(e, t), pw = b.parent.getWorldQuaternion(new THREE.Quaternion());
      b.quaternion.premultiply(pw.clone().invert().multiply(qr).multiply(pw));
    }
  });
  root.updateMatrixWorld(true); return root;
}

// ---- the head: see-through skin over skull, brain and vessels ----
const HEADCOL = { skull: [0.92, 0.89, 0.8], jaw_teeth: [0.92, 0.89, 0.8], spine: [0.92, 0.89, 0.8], brain: [0.86, 0.5, 0.6], vessels: [0.82, 0.12, 0.14], airway: [0.45, 0.7, 0.8], eyes: [0.95, 0.95, 0.95] };
// the bust's hair is a layer of separate strands with bare scalp between them, which reads as bald from behind;
// the scalp under the strands takes the hair's colour, fading out over the last few millimetres, so the hair reads as a full head of hair
function hairBase(inner) {
  const skins = inner.children.filter(m => m.renderOrder === 3), hairs = inner.children.filter(m => m.renderOrder === 4), C = 6, grid = new Map(), key = (x, y, z) => x + ',' + y + ',' + z;
  hairs.forEach(h => { const a = h.geometry.attributes.position; for (let i = 0; i < a.count; i += 2) { const k = key(Math.floor(a.getX(i) / C), Math.floor(a.getY(i) / C), Math.floor(a.getZ(i) / C)); let c = grid.get(k); if (!c) grid.set(k, c = []); c.push(a.getX(i), a.getY(i), a.getZ(i)); } });
  const col = new THREE.Color(TRUMP.look.hair).convertSRGBToLinear();
  skins.forEach(m => { const a = m.geometry.attributes.position, w = new Float32Array(a.count);
    for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i), z = a.getZ(i), gx = Math.floor(x / C), gy = Math.floor(y / C), gz = Math.floor(z / C); let d2 = 1e9;
      for (let dx = -2; dx <= 2; dx++) for (let dy = -2; dy <= 2; dy++) for (let dz = -2; dz <= 2; dz++) { const c = grid.get(key(gx + dx, gy + dy, gz + dz)); if (c) for (let j = 0; j < c.length; j += 3) { const e = (c[j] - x) ** 2 + (c[j + 1] - y) ** 2 + (c[j + 2] - z) ** 2; if (e < d2) d2 = e; } }
      const t = Math.min(1, Math.max(0, (Math.sqrt(d2) - 2.5) / 3.5)); w[i] = 0.9 * (1 - t * t * (3 - 2 * t)); }
    m.geometry.setAttribute('hairW', new THREE.BufferAttribute(w, 1));
    m.material.onBeforeCompile = sh => { sh.uniforms.hairCol = { value: col };
      sh.vertexShader = 'attribute float hairW;\nvarying float vHairW;\nvarying vec3 vHairP;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvHairW = hairW; vHairP = position;');
      sh.fragmentShader = 'uniform vec3 hairCol;\nvarying float vHairW;\nvarying vec3 vHairP;\n' + sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nfloat hs = 0.93 + 0.07 * sin(vHairP.y * 2.1 + 3.0 * sin(vHairP.z * 0.11) + 1.7 * sin(vHairP.x * 0.37)) * sin(vHairP.y * 0.9 + vHairP.x * 0.23);   // faint combed streaks\ndiffuseColor.rgb = mix(diffuseColor.rgb, hairCol * hs, vHairW);'); };
    m.material.customProgramCacheKey = () => 'hairbase'; });
}
// fit the cap to his head: every point of the crown near the band is pulled in (or pushed out) to sit a few millimetres outside his scalp,
// blending back to the cap's own shape toward the top, so the band is snug all the way round; the bill moves with the front of the band
function conformCap(bh, cap) {
  const F = TRUMP.capFit, c = V(0, F.centreUp, F.centreFwd), NA = 96, NE = 48, E0 = -0.6, E1 = Math.PI / 2, R = new Float32Array(NA * NE), v = V();
  const bin = d => { const az = Math.atan2(d.x, d.z), el = Math.asin(Math.max(-1, Math.min(1, d.y))); if (el < E0) return -1;
    return Math.min(NE - 1, Math.floor((el - E0) / (E1 - E0) * NE)) * NA + Math.min(NA - 1, Math.floor((az + Math.PI) / (2 * Math.PI) * NA)); };
  bh.updateMatrixWorld(true); const toB = bh.matrixWorld.clone().invert();
  bh.traverse(o => { if (!o.isMesh || o.renderOrder !== 3) return; const pa = o.geometry.attributes.position, m = toB.clone().multiply(o.matrixWorld);
    for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i).applyMatrix4(m).sub(c); const r = v.length(), b = bin(v.divideScalar(r)); if (b >= 0 && r > R[b]) R[b] = r; } });
  for (let k = 0; k < 4; k++) for (let e = 0; e < NE; e++) for (let a = 0; a < NA; a++) { const b = e * NA + a; if (R[b]) continue;   // fill empty bins from their neighbours
    const n = [R[e * NA + (a + 1) % NA], R[e * NA + (a + NA - 1) % NA], e > 0 ? R[b - NA] : 0, e < NE - 1 ? R[b + NA] : 0].filter(x => x); if (n.length) R[b] = n.reduce((p, q) => p + q) / n.length; }
  const meshes = []; cap.traverse(o => { if (o.isMesh) meshes.push(o); }); cap.updateMatrixWorld(true);
  const bill = meshes.find(o => o.name === 'bill'), bandY = (() => { let lo = 1e9; meshes.forEach(o => { if (o === bill) return; const pa = o.geometry.attributes.position, m = toB.clone().multiply(o.matrixWorld); for (let i = 0; i < pa.count; i++) lo = Math.min(lo, v.fromBufferAttribute(pa, i).applyMatrix4(m).y); }); return lo; })();
  let front = null, frontZ = -1e9;
  meshes.forEach(o => { if (o === bill) return; const pa = o.geometry.attributes.position, m = toB.clone().multiply(o.matrixWorld), mi = m.clone().invert();
    for (let i = 0; i < pa.count; i++) { const p = v.fromBufferAttribute(pa, i).applyMatrix4(m), h = p.y - bandY, d = p.clone().sub(c), r = d.length(); d.divideScalar(r);
      const b = bin(d), rh = b >= 0 ? R[b] : 0; if (!rh) continue;
      const k = Math.min(1, Math.max(0, h / F.blend)), w = k * k * (3 - 2 * k), want = rh + F.gap, rn = want + Math.max(0, r - want) * w + Math.min(0, r - want) * 0;   // never inside the scalp
      const q = c.clone().addScaledVector(d, w < 1 ? rn : r); if (h < 0.01 && p.z > frontZ) { frontZ = p.z; front = q.clone().sub(p); }
      q.applyMatrix4(mi); pa.setXYZ(i, q.x, q.y, q.z); }
    pa.needsUpdate = true; o.geometry.computeVertexNormals(); o.geometry.computeBoundingSphere(); });
  if (bill && front) { const pa = bill.geometry.attributes.position, m = toB.clone().multiply(bill.matrixWorld), mi = m.clone().invert();
    for (let i = 0; i < pa.count; i++) { const q = v.fromBufferAttribute(pa, i).applyMatrix4(m).add(front).applyMatrix4(mi); pa.setXYZ(i, q.x, q.y, q.z); } pa.needsUpdate = true; bill.geometry.computeBoundingSphere(); }
}
function head(hg, hair, solid = false) {   // solid: his skin and hair only, opaque, for the scene; otherwise the see-through head with skull and vessels
  const group = new THREE.Group(), inner = new THREE.Group(), mats = [], cut = [new THREE.Plane(V(0, 1, 0), -(ARRIVAL.y - 0.140))];   // neck cut 140 mm below the ear canals
  hg.scene.traverse(o => { if (o.isMesh && o.name !== 'suit' && !(solid && HEADCOL[o.name])) {
    o.updateWorldMatrix(true, false); const m = new THREE.Mesh(o.geometry.clone().applyMatrix4(o.matrixWorld), null);
    if (!m.geometry.attributes.normal) m.geometry.computeVertexNormals();
    const c = solid ? null : HEADCOL[o.name], outer = !c;
    m.material = c ? new THREE.MeshLambertMaterial({ color: new THREE.Color(...c), side: THREE.DoubleSide, transparent: true, opacity: 1 })
                   : new THREE.MeshLambertMaterial({ map: solid ? null : o.material.map || null, color: solid ? new THREE.Color(TRUMP.look.skin).convertSRGBToLinear() : 0xffffff, side: THREE.DoubleSide, transparent: !solid, opacity: solid ? 1 : o.name === 'skin' ? 0.3 : 0.4, depthWrite: solid });
    m.name = o.name; m.material.clippingPlanes = cut; m.material.userData.base = m.material.opacity; if (outer) m.renderOrder = 3; mats.push(m.material); inner.add(m);
  } });
  if (hair) hair.scene.traverse(o => { if (o.isMesh) {   // his hair, see-through as on the infographic pages
    o.updateWorldMatrix(true, false); const hgeo = o.geometry.clone().applyMatrix4(o.matrixWorld); if (!hgeo.attributes.normal) hgeo.computeVertexNormals();
    const m = new THREE.Mesh(hgeo, new THREE.MeshLambertMaterial({ color: new THREE.Color(solid ? TRUMP.look.hair : 0xd8bd78).convertSRGBToLinear(), emissive: new THREE.Color(0xd8bd78).convertSRGBToLinear().multiplyScalar(solid ? 0 : 0.25), side: THREE.DoubleSide, transparent: !solid, opacity: solid ? 1 : 0.3, depthWrite: solid }));
    m.material.clippingPlanes = cut; m.material.userData.base = m.material.opacity; m.renderOrder = 4; mats.push(m.material); inner.add(m); } });
  if (solid && hair) hairBase(inner);
  inner.scale.setScalar(0.001); group.add(inner); group.position.copy(ARRIVAL);
  // turn the head about the neck: rel is degrees short of the rifle (0 = face at the rifle, negative = past it, toward the chart)
  const piv = V(...G.pivot).multiplyScalar(0.001), th0 = Math.PI - (G.rifleBearing - G.headRel) * Math.PI / 180, W = piv.clone().applyAxisAngle(V(0, 1, 0), th0).add(ARRIVAL);
  // pitch: chin up positive, about his left-right axis, applied after the turn as in the simulation (model/sim3d.py)
  group.userData.setTurn = (rel, pitch = 0) => { const th = Math.PI - (G.rifleBearing - rel) * Math.PI / 180;
    const q = new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), th).multiply(new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), -pitch * Math.PI / 180));
    group.quaternion.copy(q); group.position.copy(W).sub(piv.clone().applyQuaternion(q)); group.updateMatrixWorld(true); };
  group.userData.setTurn(G.headRel);
  // the skull point nearest a line, in world coordinates: { d (metres from the centreline), p (on the skull), foot (on the line) }
  group.userData.skullNear = (a, b) => {
    const sk = inner.children.find(m => m.name === 'skull'); if (!sk) return null; group.updateMatrixWorld(true);
    const pos = sk.geometry.attributes.position, v = V(), ab = b.clone().sub(a), L2 = ab.lengthSq(); let best = { d: 1e9 };
    for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(sk.matrixWorld); const t = v.clone().sub(a).dot(ab) / L2, f = a.clone().addScaledVector(ab, t), d = v.distanceTo(f); if (d < best.d) best = { d, p: v.clone(), foot: f }; }
    return best;
  };
  group.userData.setOpacity = solid
    ? a => mats.forEach(m => { const t = a < 0.999; if (m.transparent !== t) { m.transparent = t; m.needsUpdate = true; } m.depthWrite = !t; m.opacity = a; m.visible = a > 0.002; })
    : a => mats.forEach(m => { m.opacity = m.userData.base * a; m.visible = a > 0.002; });
  return group;
}

// ---- build everything: world (opaque, shadowed) and overlay (annotations: head, bullet path, markers) ----
async function build({ world, overlay, shadows = 2048, files = {}, focus = false }) {   // focus: draw Trump's body and the podium on the overlay too
  const f = Object.assign({ trump: 'trump.glb.txt', cap: 'cap.glb.txt', scene: 'scene.glb.txt', head: 'head_model.glb.txt', hair: 'hair.glb.txt', crowd: 'crowd.glb.txt', crowdLo: 'crowd_lo.glb.txt', body: 'suit.glb.txt', rows: 'rows.json', chart: 'chart.jpg' }, files);
  world.background = skyTexture(); world.fog = new THREE.Fog(0xdcdcd6, 420, 1600);
  const sun = lights(world, shadows); if (overlay !== world) lights(overlay, 0);
  // ground: the July 28, 2024 aerial photograph over 700 metres, on a wider plain that fades into haze
  const plain = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshLambertMaterial({ color: grade(new THREE.Color(92 / 255, 99 / 255, 82 / 255).convertSRGBToLinear(), 0.72) }));   // the photograph's average edge colour, graded like the photograph
  plain.rotation.x = -Math.PI / 2; plain.position.y = -0.4; plain.receiveShadow = !!shadows; world.add(plain);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(700, 700), new THREE.MeshLambertMaterial({ color: 0xffffff }));
  ground.rotation.x = -Math.PI / 2; ground.position.set(10, -0.02, -60); ground.receiveShadow = !!shadows; world.add(ground);
  const tex = new Promise(res => new THREE.ImageLoader().load('ground.jpg', img => {   // the photograph, drained of most of its colour
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height; const x = cv.getContext('2d'); x.drawImage(img, 0, 0);
    const d = x.getImageData(0, 0, cv.width, cv.height), p = d.data;
    for (let i = 0; i < p.length; i += 4) { const L = 0.2126 * p[i] + 0.7152 * p[i + 1] + 0.0722 * p[i + 2]; p[i] = p[i] + (L * 1.04 - p[i]) * 0.72; p[i + 1] = p[i + 1] + (L * 0.99 - p[i + 1]) * 0.72; p[i + 2] = p[i + 2] + (L * 0.9 - p[i + 2]) * 0.72; }
    x.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(cv); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8; ground.material.map = t; ground.material.needsUpdate = true; res(); }, undefined, res));
  const [sg, hg, cg, cl, bg, hair, rows, capG] = await Promise.all([loadTxt(f.scene), loadTxt(f.head), loadTxt(f.crowd), loadTxt(f.crowdLo), loadTxt(f.trump), loadTxt(f.hair), fetch(f.rows).then(r => r.json()), loadTxt(f.cap), tex]);
  ROWS = rows;
  sg.scene.traverse(o => { if (o.isMesh) { o.geometry = fixGeom(o.geometry); gradeAttr(o.geometry, o.name === 'trees' ? 0.62 : 0.8); o.material = new THREE.MeshLambertMaterial({ vertexColors: true }); o.castShadow = !!shadows; o.receiveShadow = !!shadows; } });
  world.add(sg.scene);
  const podium = sg.scene.getObjectByName('podium');
  if (podium) podium.traverse(o => { if (o.isMesh) o.material = new THREE.MeshLambertMaterial({ color: new THREE.Color(0x34363b).convertSRGBToLinear() }); });   // a dark lectern, so his white shirt and the head read against it
  // the two screens that showed his chart: a panel on a trailer, turned to face the crowd in the field
  const chart = new THREE.TextureLoader().load(f.chart, t => { t.encoding = THREE.sRGBEncoding; t.anisotropy = 8; });
  const crowdMid = V().addScaledVector(FACE, 45);
  const screens = [[18.43, -19.05], [0.68, 28.1]].map(([x, z]) => {
    const g = new THREE.Group(), p = V(x, 0, z); g.position.copy(p); g.lookAt(crowdMid.x, 0, crowdMid.z);
    const panel = new THREE.Mesh(new THREE.PlaneGeometry(7.5, 4.2), new THREE.MeshBasicMaterial({ map: chart, color: 0xdddddd })); panel.position.set(0, 4.6 + 2.1, 0.32); g.add(panel);
    const back = new THREE.Mesh(new THREE.BoxGeometry(7.9, 4.6, 0.6), new THREE.MeshLambertMaterial({ color: 0x1b1d21 })); back.position.set(0, 6.7, 0); back.castShadow = !!shadows; g.add(back);
    const trailer = new THREE.Mesh(new THREE.BoxGeometry(7.5, 1.4, 2.4), new THREE.MeshLambertMaterial({ color: 0x2a2c30 })); trailer.position.set(0, 0.9, -0.4); trailer.castShadow = !!shadows; g.add(trailer);
    const mast = new THREE.Mesh(new THREE.BoxGeometry(0.4, 3.0, 0.4), new THREE.MeshLambertMaterial({ color: 0x2a2c30 })); mast.position.set(0, 3.0, 0); g.add(mast);
    world.add(g); return g;
  });
  const sp = crowdSpots(); crowd(cg, sp.near, world, shadows); crowd(cl, sp.far, world, shadows);
  const body = poseTrump(bg, shadows, capG); (focus ? overlay : world).add(body);
  const focusMats = []; if (focus) [body, podium].forEach(r => r && r.traverse(o => { if (o.isMesh) focusMats.push(o.material); }));
  [body, podium].forEach(r => r && (r.userData.figure = true));   // the figure, for the line-drawing style
  focusMats.forEach(m => { m.transparent = true; m.depthWrite = true; });
  const setFocus = a => focusMats.forEach(m => { m.opacity = a; });   // opacity only: switching transparency recompiles shaders mid-fade   // fades Trump's body and the lectern in with the model
  if (focus && podium) { podium.updateWorldMatrix(true, false); podium.matrix.copy(podium.matrixWorld); podium.matrixAutoUpdate = false; overlay.add(podium); }
  // the gunman: a dark prone figure on the ridge (1.8 m long), rifle forward
  const crooks = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.32, 1.8), new THREE.MeshLambertMaterial({ color: 0x1d2026 }));
  crooks.position.copy(M).add(V(0, -0.12, 0)).addScaledVector(dirShot.clone().setY(0).normalize(), -0.9); crooks.lookAt(M.x, crooks.position.y, M.z); crooks.castShadow = !!shadows; world.add(crooks);
  // overlay: head, the first bullet's path, the counter-sniper's shot, a tracer and position markers
  const hd = head(hg, hair); overlay.add(hd);
  // the project's head model (the simulation's head) with its hair, solid, on the full-body figure in place of its own head; it follows
  // his head's turn, and the hair is cut away under the cap
  const bh = head(hg, hair, true); (focus ? overlay : world).add(bh); bh.userData.figure = true;
  bh.traverse(o => { if (o.isMesh) { o.material.transparent = true; o.material.depthWrite = true; if (o.renderOrder === 4 && CLIP_HAIR) o.material.clippingPlanes = o.material.clippingPlanes.concat([body.userData.hairCut]); o.castShadow = !!shadows; } });
  bh.userData.setFade = (headA, hairA) => bh.traverse(o => { if (o.isMesh) { o.material.opacity = headA * (o.renderOrder === 4 ? hairA : 1); o.visible = o.material.opacity > 0.002; o.material.depthWrite = headA > 0.5; } });
  body.userData.hairMesh = bh; const bodyTurn = body.userData.setTurn; body.userData.setTurn = (rel, pitch = TRUMP.pitch || 0) => { bodyTurn(rel); bh.userData.setTurn(rel, pitch); body.userData.updateCut(); };   // pitch (chin up, degrees) is for display; the simulation's head is level
  bh.add(body.userData.cap); bh.updateMatrixWorld(true); conformCap(bh, body.userData.cap); body.userData.updateCut();
  const hs = null;   // Trump's own head now comes with his body
  const shot = line(SHOT_A, SHOT_B, 0xe2432a, 64); overlay.add(shot);
  const counter = line(CS, M, 0x6f9fc4, 32); overlay.add(counter);
  const tracer = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffe2a8, transparent: true })); overlay.add(tracer);
  const marker = (p, color) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), new THREE.MeshBasicMaterial({ color, transparent: true, depthWrite: false })); m.position.copy(p); m.renderOrder = 20; overlay.add(m); return m; };
  const pinTrump = marker(ARRIVAL, 0xe2432a), pinCrooks = marker(M, 0xe2432a), pinCS = marker(CS, 0x6f9fc4);
  return { sun, ground, hd, shot, counter, tracer, pinTrump, pinCrooks, pinCS, body, crooks, screens, setFocus, hs };
}

// width of a line or marker that should look about px pixels on screen at point p
function screenSize(cam, p, px, viewH) { return cam.position.distanceTo(p) * Math.tan(cam.fov * Math.PI / 360) * 2 * px / viewH; }

window.Grounds = { G, V, fwd, ARRIVAL, M, CS, FACE, LAT, BROADCAST, EARPT, SHOT_A, SHOT_B, SHOT_EAR_FRAC, dirShot, build, screenSize };
})();
