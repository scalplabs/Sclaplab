/* ================= EP10 「친구가 잘되면 왜 배가 아플까?」 ================= */
R.localClippingEnabled=true;
function fit(o,size){o.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(o),s=b.getSize(new THREE.Vector3());const k=size/Math.max(s.x,s.y,s.z);o.scale.multiplyScalar(k);o.updateMatrixWorld(true);const b2=new THREE.Box3().setFromObject(o);o.position.y-=b2.min.y;return o}
const P=await import('../person.js');
const SRC={};for(const n of ["eric","nathan","claudia","carla","sophia"])SRC[n]=P.prep(await gl.loadAsync(`k2e1/a/x/${n}.glb`));
const OUT={};for(const [n,vs] of Object.entries(P.VARS))for(const v of vs)OUT[n+v]=await P.outfit(`k2e1/a/x/outfit/${n}_${v}.jpg`);
function PERSON(par,src,dressV,pose='stand'){const w=P.make(SRC[src]);P.pose(w,pose);P.ground(w,0);if(dressV)P.dress(w,OUT[src+dressV]);par.add(w);w.src=src;return w}
const LS=(s,v)=>[s*v[0],v[1],v[2]];
// sit, then lift the right arm by k (0 = on the table, 1 = straight up)
function poseSitHand(w,k,headDown=0){P.reset(w);P.POSES.sit(w);
  if(k>0){P.aim(w,'upperarm_r','lowerarm_r',lv([-.1,-1,.28],[-.28,1,.12],ease(k)));P.aim(w,'lowerarm_r','hand_r',lv([.05,-.35,1],[-.08,1,.05],ease(k)))}
  if(headDown)P.aim(w,'neck','head',[0,1,headDown]);w.updateMatrixWorld(true)}
const _v1=new THREE.Vector3(),_v2=new THREE.Vector3();
// small idle motion so nobody freezes: breathing lean + slow head drift (seeded per person)
function idle(w,t,seed,head=true){const a=t*1.3+seed*2.1;P.aim(w,'spine_03','neck',[.025*Math.sin(a*.7),1,.06+.025*Math.sin(a)]);
  if(head)P.aim(w,'neck','head',[.08*Math.sin(a*.45+seed),1,.1+.05*Math.sin(a*.6)]);w.updateMatrixWorld(true)}
const bonePos=(w,b,par)=>par.worldToLocal(w.B[b].getWorldPosition(new THREE.Vector3()));

const mkTag=(par,tex)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(.3,.13,.004),[0,0,0,0,new THREE.MeshStandardMaterial({map:tex,roughness:.8}),0].map(x=>x||M(0xf2f1ec,.8)));m.castShadow=true;par.add(m);return m};

function placeTag(w,par,tag){w.updateMatrixWorld(true);const s=bonePos(w,'spine_03',par),n=bonePos(w,'neck',par);const ry=w.rotation.y;
  const p=s.clone().lerp(n,.15);p.x+=Math.sin(ry)*.15;p.z+=Math.cos(ry)*.15;p.y-=.04;tag.position.copy(p);tag.rotation.set(-.12,ry,0,'YXZ');tag.rotation.order='YXZ';tag.rotation.y=ry;tag.rotation.x=-.12}
const _wq=new THREE.Quaternion(),_ik=[new THREE.Vector3(),new THREE.Vector3(),new THREE.Vector3()];
function aimW(w,b,c,dirW){w.getWorldQuaternion(_wq);const d=dirW.clone().applyQuaternion(_wq.invert());P.aim(w,b,c,[d.x,d.y,d.z])}
function ik2(w,k,T,pole){w.updateMatrixWorld(true);const [S,E0,H0]=_ik;w.B['upperarm_'+k].getWorldPosition(S);w.B['lowerarm_'+k].getWorldPosition(E0);w.B['hand_'+k].getWorldPosition(H0);
  const L1=S.distanceTo(E0),L2=E0.distanceTo(H0);const d=T.clone().sub(S);const dl=Math.min(d.length(),L1+L2-1e-3),dn=d.normalize();
  const a=(L1*L1-L2*L2+dl*dl)/(2*dl),h=Math.sqrt(Math.max(0,L1*L1-a*a));const pv=pole.clone().sub(dn.clone().multiplyScalar(pole.dot(dn))).normalize();
  const E=S.clone().add(dn.clone().multiplyScalar(a)).add(pv.multiplyScalar(h));aimW(w,'upperarm_'+k,'lowerarm_'+k,E.clone().sub(S));
  w.updateMatrixWorld(true);w.B['lowerarm_'+k].getWorldPosition(E0);aimW(w,'lowerarm_'+k,'hand_'+k,T.clone().sub(E0));w.updateMatrixWorld(true)}
