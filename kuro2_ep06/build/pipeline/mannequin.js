// KURO mannequin: modeled from scratch (primitives + own bone hierarchy). No external model or animation data.
// Same handle API as before: mkX(o) -> {root,B,pose(clips,bends),opacity,tint,clip,mats}
// Character space: x = character's left, y = up, z = forward. Rest pose = standing, arms down.
import * as THREE from 'three';
const _q = new THREE.Quaternion(), _pq = new THREE.Quaternion(), _rq = new THREE.Quaternion(), _ax = new THREE.Vector3();
// bone layout: [name, parent, offset]
const RIG = [
  ['Hips', null, [0, .98, 0]], ['Spine', 'Hips', [0, .10, 0]], ['Spine1', 'Spine', [0, .12, 0]], ['Spine2', 'Spine1', [0, .12, 0]],
  ['Neck', 'Spine2', [0, .17, 0]], ['Head', 'Neck', [0, .09, 0]],
  ['LeftArm', 'Spine2', [.185, .115, -.01]], ['LeftForeArm', 'LeftArm', [0, -.29, 0]], ['LeftHand', 'LeftForeArm', [0, -.255, 0]],
  ['RightArm', 'Spine2', [-.185, .115, -.01]], ['RightForeArm', 'RightArm', [0, -.29, 0]], ['RightHand', 'RightForeArm', [0, -.255, 0]],
  ['LeftUpLeg', 'Hips', [.095, -.06, 0]], ['LeftLeg', 'LeftUpLeg', [0, -.43, 0]], ['LeftFoot', 'LeftLeg', [0, -.43, 0]],
  ['RightUpLeg', 'Hips', [-.095, -.06, 0]], ['RightLeg', 'RightUpLeg', [0, -.43, 0]], ['RightFoot', 'RightLeg', [0, -.43, 0]],
];
// shared geometries
const G = {
  sph: new THREE.SphereGeometry(1, 28, 20),
  cap: (r, l) => new THREE.CapsuleGeometry(r, l, 8, 20),
};
const tapered = (r0, r1, len) => { // lathe profile from y=0 (r0) down to y=-len (r1), rounded ends
  const pts = []; const n = 14;
  for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + Math.PI / 2 * i / n; pts.push(new THREE.Vector2(r1 * Math.cos(a), -len + r1 * Math.sin(a) + r1)); }
  for (let i = 0; i <= n; i++) { const a = Math.PI / 2 * i / n; pts.push(new THREE.Vector2(r0 * Math.cos(a), -r0 + r0 * Math.sin(a))); }
  const g = new THREE.LatheGeometry(pts, 24); g.computeVertexNormals(); return g;
};
const GEO = {
  upArm: tapered(.052, .043, .27), foreArm: tapered(.043, .032, .24), thigh: tapered(.08, .058, .41), shin: tapered(.058, .04, .41),
  neck: new THREE.CylinderGeometry(.042, .05, .12, 20),
};
export async function loadMan() { return true; }
export function mkX(o = {}) {
  const root = new THREE.Group(); const B = {}; const mats = [];
  const surf = new THREE.MeshStandardMaterial({color: o.surface ?? 0xb3b6bb, roughness: o.rough ?? .42, metalness: o.metal ?? .12});
  const jnt = new THREE.MeshStandardMaterial({color: o.joints ?? 0x25272b, roughness: .3, metalness: .35});
  if (o.envInt != null) surf.envMapIntensity = jnt.envMapIntensity = o.envInt;
  mats.push(surf, jnt);
  for (const [n, p, off] of RIG) { const b = new THREE.Bone(); b.name = n; b.position.set(...off); (p ? B[p] : root).add(b); B[n] = b; }
  const REST = Object.fromEntries(RIG.map(([n]) => [n, B[n].position.clone()]));
  const add = (bone, geo, m, pos = [0, 0, 0], sc = [1, 1, 1], rot = [0, 0, 0]) => {
    const me = new THREE.Mesh(geo, m); me.position.set(...pos); me.scale.set(...sc); me.rotation.set(...rot);
    me.castShadow = true; me.receiveShadow = false; me.frustumCulled = false; B[bone].add(me); return me;
  };
  if (o.smooth) {
    // joodo-style figure: one smooth faceless body, no visible joints (spheres sized to the limb they join)
    const T = {upArm: tapered(.058, .047, .28), foreArm: tapered(.047, .036, .25), thigh: tapered(.088, .062, .42), shin: tapered(.062, .044, .42)};
    add('Hips', G.sph, surf, [0, .01, -.005], [.165, .14, .12]);
    add('Spine', G.sph, surf, [0, .04, -.004], [.15, .13, .108]);
    add('Spine1', G.sph, surf, [0, 0, .0], [.155, .16, .11]);
    add('Spine2', G.sph, surf, [0, .07, -.006], [.195, .14, .12]);
    add('Neck', GEO.neck, surf, [0, .03, 0], [1.15, 1.2, 1.15]);
    add('Head', G.sph, surf, [0, .108, .006], [.092, .12, .102]);
    for (const s of ['Left', 'Right']) {
      add(`${s}Arm`, G.sph, surf, [0, 0, 0], [.064, .064, .064]);
      add(`${s}Arm`, T.upArm, surf, [0, -.004, 0]);
      add(`${s}ForeArm`, G.sph, surf, [0, 0, 0], [.047, .047, .047]);
      add(`${s}ForeArm`, T.foreArm, surf, [0, 0, 0]);
      add(`${s}Hand`, G.sph, surf, [0, -.05, .004], [.033, .07, .045]);
    }
    for (const s of ['Left', 'Right']) {
      add(`${s}UpLeg`, G.sph, surf, [0, 0, 0], [.088, .088, .088]);
      add(`${s}UpLeg`, T.thigh, surf, [0, -.004, 0]);
      add(`${s}Leg`, G.sph, surf, [0, 0, 0], [.062, .062, .062]);
      add(`${s}Leg`, T.shin, surf, [0, 0, 0]);
      add(`${s}Foot`, G.sph, surf, [0, -.025, .05], [.055, .04, .125]);
    }
  } else {
  // torso: overlapping volumes so the silhouette reads as one body
    add('Hips', G.sph, surf, [0, .015, -.008], [.158, .13, .118]);
    add('Spine', G.sph, jnt, [0, .03, -.005], [.112, .06, .088]);
    add('Spine1', G.sph, surf, [0, -.015, .0], [.132, .16, .1]);
    add('Spine2', G.sph, surf, [0, .075, -.008], [.188, .15, .118]);
    add('Spine2', G.sph, surf, [0, .02, .02], [.15, .12, .1]);
    add('Neck', GEO.neck, jnt, [0, .04, 0]);
    add('Head', G.sph, surf, [0, .112, .008], [.09, .118, .1]);
    // arms
    for (const s of ['Left', 'Right']) {
      const sx = s === 'Left' ? 1 : -1;
      add(`${s}Arm`, G.sph, jnt, [0, 0, 0], [.062, .062, .062]);
      add(`${s}Arm`, GEO.upArm, surf, [0, -.012, 0]);
      add(`${s}ForeArm`, G.sph, jnt, [0, 0, 0], [.044, .044, .044]);
      add(`${s}ForeArm`, GEO.foreArm, surf, [0, -.008, 0]);
      add(`${s}Hand`, G.sph, jnt, [0, 0, 0], [.03, .03, .03]);
      add(`${s}Hand`, G.sph, surf, [0, -.065, .005], [.021, .066, .041]);              // palm + fingers (mitten)
      add(`${s}Hand`, G.cap(.012, .045), surf, [-sx * .006, -.045, .045], [1, 1, 1], [.5, 0, 0]); // thumb
    }
    // legs
    for (const s of ['Left', 'Right']) {
      add(`${s}UpLeg`, G.sph, jnt, [0, 0, 0], [.078, .078, .078]);
      add(`${s}UpLeg`, GEO.thigh, surf, [0, -.012, 0]);
      add(`${s}Leg`, G.sph, jnt, [0, 0, 0], [.056, .056, .056]);
      add(`${s}Leg`, GEO.shin, surf, [0, -.01, 0]);
      add(`${s}Foot`, G.sph, jnt, [0, 0, 0], [.04, .04, .04]);
      add(`${s}Foot`, G.sph, surf, [0, -.03, .055], [.048, .032, .12]);
    }
  }
  root.traverse(n => { n.matrixAutoUpdate = true; });
  // procedural clips: angle offsets [bone, axis, angle] in character space
  const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1];
  const CLIPS = {
    idle: t => {
      const b = Math.sin(t * 1.7), s = Math.sin(t * .55);
      return {bends: [['Spine', X, .012 * b], ['Spine2', X, .015 * b], ['Neck', X, -.01 * b], ['Head', Y, .03 * s], ['Hips', Z, .012 * s],
        ['LeftArm', Z, .07 + .01 * b], ['RightArm', Z, -.07 - .01 * b], ['LeftForeArm', X, -.12], ['RightForeArm', X, -.12],
        ['LeftUpLeg', Z, -.012 * s], ['RightUpLeg', Z, -.012 * s], ['LeftLeg', X, .03], ['RightLeg', X, .03]], dy: .004 * b, dx: .012 * s};
    },
    walk: t => {
      const p = t * Math.PI * 2 / 1.05, sn = Math.sin(p), cs = Math.cos(p);
      const kneeL = .08 + .7 * Math.max(0, Math.sin(p + 2.0)), kneeR = .08 + .7 * Math.max(0, Math.sin(p + 2.0 + Math.PI));
      const thL = -.42 * sn, thR = .42 * sn;
      return {bends: [['Hips', Y, .08 * sn], ['Spine', X, .06], ['Spine2', Y, -.12 * sn], ['Neck', Y, .04 * sn],
        ['LeftUpLeg', X, thL], ['RightUpLeg', X, thR], ['LeftLeg', X, kneeL], ['RightLeg', X, kneeR],
        ['LeftFoot', X, -(thL + kneeL) * .55], ['RightFoot', X, -(thR + kneeR) * .55],
        ['LeftArm', X, .38 * sn], ['RightArm', X, -.38 * sn], ['LeftArm', Z, .08], ['RightArm', Z, -.08],
        ['LeftForeArm', X, -.25 - .15 * Math.max(0, -sn)], ['RightForeArm', X, -.25 - .15 * Math.max(0, sn)]], dy: .025 * Math.abs(cs) - .02, dx: .015 * sn};
    },
  };
  const applyBend = (bn, ax, ang) => {
    const b = B[bn]; if (!b || !ang) return;
    b.parent.getWorldQuaternion(_pq);
    _ax.set(ax[0], ax[1], ax[2]).normalize().applyQuaternion(_rq).applyQuaternion(_pq.invert());
    _q.setFromAxisAngle(_ax, ang); b.quaternion.premultiply(_q); b.updateMatrixWorld(true);
  };
  const h = {
    root, B, mats, A: {},
    pose(clips = {}, bends = []) {
      for (const [n] of RIG) { B[n].quaternion.identity(); B[n].position.copy(REST[n]); }
      root.updateMatrixWorld(true); root.getWorldQuaternion(_rq);
      for (const k in clips) {
        const c = clips[k], f = CLIPS[k]; if (!f || !c[1]) continue; const r = f(c[0]);
        B.Hips.position.y += r.dy * c[1]; B.Hips.position.x += r.dx * c[1]; B.Hips.updateMatrixWorld(true);
        for (const [bn, ax, ang] of r.bends) applyBend(bn, ax, ang * c[1]);
      }
      for (const [bn, ax, ang] of bends) applyBend(bn, ax, ang);
      root.updateMatrixWorld(true);
    },
    opacity(a) { for (const m of mats) { m.transparent = a < .999; m.opacity = a; m.depthWrite = a > .5; } root.visible = a > .005; },
    clip(planes) { for (const m of mats) m.clippingPlanes = planes; },
    tint(col, amt) { for (const m of mats) { m.emissive.setHex(col); m.emissiveIntensity = amt; } },
  };
  h.pose({idle: [0, 1]});
  return h;
}
const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1];
export const BEND = {
  lean: k => [['Spine', X, .22 * k], ['Spine1', X, .18 * k], ['Spine2', X, .12 * k]],
  headDown: k => [['Neck', X, .25 * k], ['Head', X, .25 * k]],
  headUp: k => [['Neck', X, -.22 * k], ['Head', X, -.3 * k]],
  headTurn: k => [['Neck', Y, .35 * k], ['Head', Y, .35 * k]],
  push: k => [['Spine', X, .3 * k], ['Spine1', X, .2 * k], ['Neck', X, -.3 * k], ['Head', X, -.25 * k],
    ['LeftArm', X, -1.25 * k], ['RightArm', X, -1.25 * k], ['LeftArm', Y, -.25 * k], ['RightArm', Y, .25 * k],
    ['LeftForeArm', X, -.35 * k], ['RightForeArm', X, -.35 * k], ['LeftHand', X, -.9 * k], ['RightHand', X, -.9 * k]],
  lookHands: k => [['LeftArm', X, -.7 * k], ['RightArm', X, -.7 * k], ['LeftForeArm', X, -1.0 * k], ['RightForeArm', X, -1.0 * k],
    ['LeftForeArm', Z, .9 * k], ['RightForeArm', Z, -.9 * k], ['Neck', X, .25 * k], ['Head', X, .3 * k]],
  touchHead: k => [['RightArm', X, -.6 * k], ['RightArm', Z, -1.1 * k], ['RightForeArm', X, -2.0 * k], ['Head', Z, -.12 * k]],
  reach: k => [['RightArm', X, -1.3 * k], ['RightForeArm', X, -.25 * k], ['RightHand', X, -1.0 * k]],
  wave: (k, t) => [['RightArm', Z, -2.3 * k], ['RightArm', X, -.3 * k], ['RightForeArm', Z, (-.5 + .35 * Math.sin(t * 9)) * k]],
  armsOut: k => [['LeftArm', Z, .35 * k], ['RightArm', Z, -.35 * k], ['LeftArm', X, -.15 * k], ['RightArm', X, -.15 * k]],
};
export const cat = (...xs) => xs.flat();
