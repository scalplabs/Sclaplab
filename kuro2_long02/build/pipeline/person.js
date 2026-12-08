// Real scanned people (RenderPeople free samples via Sketchfab, CC BY 4.0): pose them by aiming bones in world space.
import * as THREE from 'three';
import * as SKU from 'three/addons/utils/SkeletonUtils.js';
const _a=new THREE.Vector3(),_b=new THREE.Vector3(),_q=new THREE.Quaternion(),_pq=new THREE.Quaternion(),_wq=new THREE.Quaternion();
export function prep(gltf,h=1.76){const g=gltf.scene;g.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;o.frustumCulled=false}});
  g.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(g);g.scale.multiplyScalar(h/(b.max.y-b.min.y));g.updateMatrixWorld(true);
  const b2=new THREE.Box3().setFromObject(g);g.position.y-=b2.min.y;g.position.x-=(b2.min.x+b2.max.x)/2;g.position.z-=(b2.min.z+b2.max.z)/2;
  const wrap=new THREE.Group();wrap.add(g);return wrap}
export function make(src){const w=SKU.clone(src);w.B={};w.traverse(o=>{if(o.isBone){const m=o.name.match(/(hip|spine_0\d|neck|head|shoulder_[lr]|upperarm_[lr]|lowerarm_[lr]|hand_[lr]|upperleg_[lr]|lowerleg_[lr]|foot_[lr])_\d+$/);if(m&&!w.B[m[1]])w.B[m[1]]=o}if(o.isMesh)o.material=o.material.clone()});
  w.rest=new Map();w.traverse(o=>{if(o.isBone)w.rest.set(o,o.quaternion.clone())});w.mesh=null;w.traverse(o=>{if(o.isSkinnedMesh)w.mesh=o});return w}
export function reset(w){for(const [b,q] of w.rest)b.quaternion.copy(q);w.updateMatrixWorld(true)}
// rotate bone so the direction to its child joint points along dir (in the person's own space: +z forward, +x = person's left, +y up)
export function aim(w,name,child,dir){const b=w.B[name],c=w.B[child];if(!b||!c)return;w.updateMatrixWorld(true);
  b.getWorldPosition(_a);c.getWorldPosition(_b);const cur=_b.sub(_a).normalize();
  w.getWorldQuaternion(_wq);const tgt=new THREE.Vector3(...dir).normalize().applyQuaternion(_wq);
  _q.setFromUnitVectors(cur,tgt);b.getWorldQuaternion(_pq);const nw=_q.multiply(_pq);
  b.parent.getWorldQuaternion(_pq);b.quaternion.copy(_pq.invert().multiply(nw));b.updateMatrixWorld(true)}
const L=(s,v)=>[s*v[0],v[1],v[2]];
export const POSES={
  stand:w=>{for(const [s,k] of [[1,'l'],[-1,'r']]){aim(w,`upperarm_${k}`,`lowerarm_${k}`,L(s,[.12,-1,.02]));aim(w,`lowerarm_${k}`,`hand_${k}`,L(s,[.05,-1,.18]))}},
  sit:w=>{for(const [s,k] of [[1,'l'],[-1,'r']]){aim(w,`upperleg_${k}`,`lowerleg_${k}`,L(s,[.1,-.08,1]));aim(w,`lowerleg_${k}`,`foot_${k}`,L(s,[.03,-1,.12]));
      aim(w,`upperarm_${k}`,`lowerarm_${k}`,L(s,[.1,-1,.28]));aim(w,`lowerarm_${k}`,`hand_${k}`,L(s,[-.05,-.35,1]))}},
  sitPhone:w=>{POSES.sit(w);aim(w,'spine_01','spine_02',[0,1,.18]);aim(w,'spine_03','neck',[0,1,.25]);aim(w,'neck','head',[0,1,.55]);
    for(const [s,k] of [[1,'l'],[-1,'r']]){aim(w,`upperarm_${k}`,`lowerarm_${k}`,L(s,[.18,-1,.35]));aim(w,`lowerarm_${k}`,`hand_${k}`,L(s,[-.55,.25,1]))}},
  sitSlump:w=>{POSES.sit(w);aim(w,'spine_01','spine_02',[0,1,.1]);aim(w,'neck','head',[0,1,.3]);for(const [s,k] of [[1,'l'],[-1,'r']]){aim(w,`upperarm_${k}`,`lowerarm_${k}`,L(s,[.15,-1,.15]));aim(w,`lowerarm_${k}`,`hand_${k}`,L(s,[.05,-.6,1]))}},
};
POSES.standDown=w=>{POSES.stand(w);aim(w,'neck','head',[0,1,.45]);aim(w,'spine_03','neck',[0,1,.2])};
export function pose(w,p){reset(w);POSES[p](w);w.updateMatrixWorld(true)}
// put the lowest point of the posed body on y (feet on floor) or put the seat (hip) at a height
export function ground(w,y=0){w.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(w,true);w.position.y+=y-b.min.y}
export function seat(w,seatY){w.updateMatrixWorld(true);const hy=w.B.hip.getWorldPosition(_a).y;w.position.y+=seatY+.1-hy}
// bake the posed skinned mesh into a static geometry (for instanced crowds)
export function bake(w){w.updateMatrixWorld(true);const m=w.mesh;const g=m.geometry;const pos=g.attributes.position,n=pos.count;const out=new Float32Array(n*3);const v=new THREE.Vector3();
  const inv=new THREE.Matrix4().copy(w.matrixWorld).invert();
  for(let i=0;i<n;i++){v.fromBufferAttribute(pos,i);m.applyBoneTransform(i,v);v.applyMatrix4(m.matrixWorld).applyMatrix4(inv);out.set([v.x,v.y,v.z],i*3)}
  const ng=new THREE.BufferGeometry();ng.setAttribute('position',new THREE.BufferAttribute(out,3));ng.setAttribute('uv',g.attributes.uv);ng.setIndex(g.index);ng.computeVertexNormals();return ng}
const _TL=new THREE.TextureLoader(),_TC={};
export async function outfit(url){if(!_TC[url]){const t=await _TL.loadAsync(url);t.flipY=false;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;_TC[url]=t}return _TC[url]}
export function dress(w,tex){w.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.map=tex;o.material.needsUpdate=true}});return w}
export const VARS={eric:'abcde',nathan:'abcd',carla:'abc',claudia:'abc',sophia:'abc'};
