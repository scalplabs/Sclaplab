/* ================= EP16 stages ================= */
function MIX(gltf,root){const mx=new THREE.AnimationMixer(root);mx.A={};for(const c of gltf.animations){const a=mx.clipAction(c);a.setLoop(THREE.LoopRepeat);mx.A[c.name]=a}
  mx.at=(set)=>{for(const [n,a] of Object.entries(mx.A)){if(set[n]===undefined){a.stop();continue}a.play();a.paused=false;a.enabled=true;a.weight=1;const d=a.getClip().duration;a.time=set[n].loop?((set[n].t%d)+d)%d:Math.max(0,Math.min(d-1e-3,set[n].t))}mx.update(0)};return mx}
function sitAt(w,t,seed,head){P.reset(w);P.POSES.sit(w);idle(w,t,seed,false);
  for(const [s,k] of [[1,'l'],[-1,'r']]){P.aim(w,'upperarm_'+k,'lowerarm_'+k,LS(s,[.18,-1,.3]));P.aim(w,'lowerarm_'+k,'hand_'+k,LS(s,[-.3,-.4,1]))}
  w.updateMatrixWorld(true);P.seat(w,w.sy);if(head)P.aim(w,'neck','head',head);w.updateMatrixWorld(true)}
function standAt(w,t,seed,head){P.reset(w);P.POSES.stand(w);idle(w,t,seed,!head);if(head)P.aim(w,'neck','head',head);P.ground(w,w.gy||0);w.updateMatrixWorld(true)}
function walkP(w,ph,amp=1){const c=Math.cos(ph*Math.PI*2);
  for(const [sg,k,o] of [[1,'l',0],[-1,'r',Math.PI]]){const a=Math.sin(ph*Math.PI*2+o);const knee=Math.max(0,Math.sin(ph*Math.PI*2+o+2.0));
    P.aim(w,'upperleg_'+k,'lowerleg_'+k,[sg*.02,-1,.42*a*amp]);P.aim(w,'lowerleg_'+k,'foot_'+k,[sg*.02,-1,(.42*a-.75*knee)*amp]);
    P.aim(w,'upperarm_'+k,'lowerarm_'+k,LS(sg,[.12,-1,-.35*a*amp]));P.aim(w,'lowerarm_'+k,'hand_'+k,LS(sg,[.05,-1,.25-.3*a*amp]))}
  w.updateMatrixWorld(true);return .02*Math.abs(c)*amp}
const LOOKS={HERO:['eric','c'],FR:['nathan','d'],C1:['carla','a'],C2:['claudia','b'],C3:['eric','d'],C4:['sophia','b'],T1:['nathan','a'],T2:['claudia','c'],T3:['carla','b'],T4:['sophia','c'],RIV:['nathan','b']};
const mkP=(par,k,pose='stand')=>PERSON(par,LOOKS[k][0],LOOKS[k][1],pose);
const loadImg=p=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=p});
const _Y=new THREE.Vector3(0,1,0),_m4=new THREE.Matrix4(),_m4b=new THREE.Matrix4(),_q4=new THREE.Quaternion(),_s4=new THREE.Vector3(),_p4=new THREE.Vector3();
// draw every mesh of a gltf as InstancedMesh (one call per part, however many copies)
function INST(gltf,n,par,shadow=true){const root=gltf.scene;root.updateMatrixWorld(true);const parts=[];
  root.traverse(o=>{if(o.isMesh){const im=new THREE.InstancedMesh(o.geometry,o.material,n);im.castShadow=shadow;im.receiveShadow=true;im.frustumCulled=false;im.count=0;par.add(im);parts.push([im,o.matrixWorld.clone()])}});
  return {parts,n:0,begin(){this.n=0},add(x,y,z,ry=0,s=1){if(this.n>=n)return;_q4.setFromAxisAngle(_Y,ry);_s4.setScalar(s);_p4.set(x,y,z);_m4.compose(_p4,_q4,_s4);
      for(const [im,lm] of parts){_m4b.multiplyMatrices(_m4,lm);im.setMatrixAt(this.n,_m4b)}this.n++},
    end(){for(const [im] of parts){im.count=this.n;im.instanceMatrix.needsUpdate=true}},vis(v){for(const [im] of parts)im.visible=v}}}

