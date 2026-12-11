
/* ================= LR. living room at night (x=0) ================= */
const GL=grp(0);
const mLR=await L('x/sf_lr_white'),mMon=await L('x/sf_monstera');
const lr=put(GL,mLR,[0,.21,0],0,1,'lr',false);
const LRM=[];lr.traverse(c=>{if(c.isMesh){c.material=c.material.clone();if(c.name.startsWith('TV_')){c.material.color.setHex(0x0a0a0c);c.material.roughness=.15;c.material.emissive=new THREE.Color(0)}else if(c.material.emissiveMap)LRM.push(c.material)}});
const lrGlow=k=>LRM.forEach(m=>m.emissiveIntensity=k);lrGlow(.05);
const mon=put(GL,mMon,[0,0,0],.5,1,'mon',false);fit(mon,1.25);mon.position.set(1.95,0,-1.95);
// night outside the windows
{const sky=new THREE.Mesh(new THREE.PlaneGeometry(9,4),new THREE.MeshBasicMaterial({color:0x0d1730,toneMapped:false}));sky.position.set(0,1.6,3.4);sky.rotation.y=Math.PI;GL.add(sky);
  const cv=ctex(1024,456,(g,w,h)=>{const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#070d1c');gr.addColorStop(1,'#1a2440');g.fillStyle=gr;g.fillRect(0,0,w,h);
    const r=rnd0(11);for(let i=0;i<26;i++){const x=r()*w,bw=30+r()*70,bh=80+r()*260;g.fillStyle='#05080f';g.fillRect(x,h-bh,bw,bh);for(let k=0;k<14;k++){if(r()<.35){g.fillStyle=r()<.5?'#ffcf7a':'#9fc2ff';g.globalAlpha=.55+r()*.4;g.fillRect(x+4+r()*(bw-10),h-bh+8+r()*(bh-14),4,5);g.globalAlpha=1}}}});
  sky.material.map=cv;sky.material.needsUpdate=true}
const sofaTop=(()=>{const h=hitDown([lr],.3,1.7);return h?h.point.y:.38})();
const ME=PERSON(GL,'claudia','c','sitPhone');ME.position.set(.3,0,1.68);ME.rotation.y=Math.PI;
ME.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.color.setHex(0x9a9aa0);o.userData.gm=1}});P.seat(ME,sofaTop-.05);ME.seatY=sofaTop-.05;
const lampL=ptLight(GL,[-1.45,1.55,-1.85],0xffbf78,0,6,true);
const phoneL=ptLight(GL,[0,1,0],0xbcd6ff,1.6,3.2,false);
const mIP=await L('x/iphone');
function dressPhone(o,scrMat){o.traverse(n=>{if(n.isMesh){const nm=n.material.name;
  if(nm==='Wallpaper')n.material=scrMat;else if(nm==='Logo')n.visible=false;
  else if(nm==='Screen_Glass'){n.material=n.material.clone();n.material.transparent=true;n.material.opacity=.1;n.material.depthWrite=false}}});return o}
const handScr=new THREE.MeshBasicMaterial({color:0xcfe2ff,toneMapped:false,side:THREE.DoubleSide});
const HP=dressPhone(put(GL,mIP,[0,0,0],0,1,'hp',false),handScr);fit(HP,.16);
const HPW=new THREE.Group();GL.add(HPW);HPW.add(HP);HP.updateMatrixWorld(true);{const b=new THREE.Box3().setFromObject(HP);const c=b.getCenter(new THREE.Vector3());HP.position.sub(c)}
const _p1=new THREE.Vector3(),_p2=new THREE.Vector3();
// kUp: 0 hunched over the phone .. 1 leaned back; slump: head drops
function poseMe(t,kUp=0,slump=0){P.reset(ME);P.POSES.sitPhone(ME);idle(ME,t,3,false);
  P.aim(ME,'neck','head',[.03*Math.sin(t*.7),1,lerp(lerp(.55,.15,kUp),.95,slump)]);
  if(kUp>0)P.aim(ME,'spine_03','neck',[0,1,lerp(.25,-.12,kUp)]);
  if(slump>0)P.aim(ME,'spine_01','spine_02',[0,1,lerp(.18,.42,slump)]);
  ME.updateMatrixWorld(true);P.seat(ME,ME.seatY);ME.updateMatrixWorld(true);
  ME.B.hand_l.getWorldPosition(_p1);ME.B.hand_r.getWorldPosition(_p2);const c=_p1.add(_p2).multiplyScalar(.5).sub(GL.position);
  const fw=new THREE.Vector3(Math.sin(ME.rotation.y),0,Math.cos(ME.rotation.y));
  HPW.position.set(c.x+fw.x*.04,c.y+.06,c.z+fw.z*.04);const hp=bonePos(ME,'head',GL);HPW.lookAt(GL.position.x+hp.x,hp.y,GL.position.z+hp.z);HPW.rotateY(Math.PI);
  phoneL.position.set(c.x+fw.x*.2,c.y+.2,c.z+fw.z*.2)}

/* ---- POV: my hand holding the phone (lives in the living room, at my eyes) ---- */
const mHand=await L('x/sf_handphone');
const SW_=600,SH_=1084;let scrDraw=()=>{};
const scrTex=ctex(SW_,SH_,(g,w,h,t)=>scrDraw(g,w,h,t||0));
const HAND=new THREE.Group();GL.add(HAND);
{const o=mHand.scene.clone(true);o.traverse(c=>{if(c.isMesh){if(c.name.includes('pCube19'))c.visible=false;
    else if(c.material.name==='aiStandardSurface2'){c.material=new THREE.MeshStandardMaterial({color:0xb07a62,roughness:.6})}else c.material=M(0x121316,.25,.5)}});
  const sp=new THREE.Mesh(new THREE.PlaneGeometry(5.36,9.68),new THREE.MeshBasicMaterial({map:scrTex,toneMapped:false,color:0xd8d8d8}));sp.position.set(2.236,17.11,1.42);sp.rotation.set(-Math.PI/2,0,0);sp.rotateY(Math.PI/2);sp.rotateZ(Math.PI);o.add(sp);
  const inner=new THREE.Group();inner.add(o);o.position.set(-2.24,-17.11,-1.42);   // screen centre at origin
  inner.rotation.set(-Math.PI/2,0,0);const r2=new THREE.Group();r2.add(inner);r2.rotation.y=-Math.PI/2;r2.scale.setScalar(.0155);HAND.add(r2)}
const handL=ptLight(GL,[0,0,0],0xdfe8ff,.9,1.4,false);

/* ================= ST. studio: two phones side by side (x=40) ================= */
const GS=grp(40);
const SW2=600,SH2=1290;let scrDrawA=()=>{},scrDrawB=()=>{};
const texA=ctex(SW2,SH2,(g,w,h,t)=>scrDrawA(g,w,h,t||0)),texB=ctex(SW2,SH2,(g,w,h,t)=>scrDrawB(g,w,h,t||0));texA.flipY=texB.flipY=true;
const IPS=[texA,texB].map((tx,i)=>{const mat=new THREE.MeshBasicMaterial({map:tx,toneMapped:false,side:THREE.DoubleSide});const o=dressPhone(put(GS,mIP,[0,0,0],Math.PI,1,'ip'+i,false),mat);fit(o,1.0);
  const w=new THREE.Group();GS.add(w);w.add(o);o.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(o);o.position.sub(b.getCenter(new THREE.Vector3()));w.position.set(i?.62:-.62,1.2,0);return w});
{const fl=new THREE.Mesh(new THREE.PlaneGeometry(12,8),M(0x101114,.9));fl.rotation.x=-Math.PI/2;fl.position.y=.55;fl.receiveShadow=true;GS.add(fl)}
const stRim=ptLight(GS,[0,2.6,-1.2],0x9fb8ff,5,6,false);

/* ================= CF. Rousseau's campfire (x=80) ================= */
const GC=grp(80);
const mCF=await L('x/sf_campfire'),mLog=await L('x/sf_logscan'),mTent=await L('x/sf_tent'),mPine=await L('x/sf_pine'),mStr=await L('x/sf_strlights');
{const gm=TEX('forrest_ground_01',5,5,0x7a7a7a);const sl=new THREE.Mesh(new THREE.CylinderGeometry(6.5,6.5,.5,64),[M(0x2a2119,.95),gm,M(0x2a2119,.95)]);sl.position.y=-.25;sl.receiveShadow=true;GC.add(sl)}
const cf=put(GC,mCF,[0,0,0],0,.01,'cf',false);cf.traverse(c=>{if(c.isMesh&&/wooden_log|ropes|kauchi|kettle/.test(c.name))c.visible=false});
// fire: stacked additive flame cards + embers
const FR=(()=>{const r=rnd0(9);return Array.from({length:70},()=>[r(),r(),r(),r()])})();
const flameTex=ctex(256,512,(g,w,h,t)=>{g.clearRect(0,0,w,h);g.globalCompositeOperation='lighter';
  for(const [a,b,c,d] of FR){const k=(t*(.9+b*.8)+a)%1;const x=w/2+(c-.5)*90*(1-k)+Math.sin(t*5+d*9)*14*k,y=h*.93-k*h*(.55+.3*d),r=(1-k)*(44+46*b)+8;
    const col=k<.25?[255,236,180]:k<.55?[255,160,50]:[210,60,12];const al=Math.min(1,(1-k)*(.9+.3*d));
    const gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(${col},${al})`);gr.addColorStop(1,`rgba(${col},0)`);g.fillStyle=gr;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
  const gr=g.createRadialGradient(w/2,h*.93,0,w/2,h*.93,90);gr.addColorStop(0,'rgba(255,240,200,.8)');gr.addColorStop(1,'rgba(255,120,30,0)');g.fillStyle=gr;g.beginPath();g.arc(w/2,h*.93,90,0,7);g.fill();g.globalCompositeOperation='source-over'});
flameTex.colorSpace=THREE.SRGBColorSpace;
const FL=[];for(let i=0;i<6;i++){const m=new THREE.Mesh(new THREE.PlaneGeometry(.75,1.5),new THREE.MeshBasicMaterial({map:flameTex,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false,side:THREE.DoubleSide}));m.position.set(0,.7,0);m.rotation.y=i*Math.PI/6;GC.add(m);FL.push(m)}
const EMB=(()=>{const n=90,g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));const m=new THREE.Points(g,new THREE.PointsMaterial({color:0xffa040,size:.03,map:ctex(32,32,(g)=>{const gr=g.createRadialGradient(16,16,0,16,16,16);gr.addColorStop(0,'#fff');gr.addColorStop(.4,'rgba(255,255,255,.6)');gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(0,0,32,32)}),transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false}));GC.add(m);m.n=n;return m})();
function fireAt(t){flameTex.draw(t);const r=rnd0(5);const a=EMB.geometry.attributes.position;for(let i=0;i<EMB.n;i++){const sp=.4+r()*.6,ph=r(),k=(t*sp*.45+ph)%1;const an=r()*6.3,rr=.08+r()*.25;
  a.setXYZ(i,Math.cos(an+t*.6)*rr*(1+k),.35+k*2.6,Math.sin(an+t*.6)*rr*(1+k))}a.needsUpdate=true}
const fireL=ptLight(GC,[0,.9,0],0xff8a35,14,14,true);const fireL2=ptLight(GC,[.3,.5,.3],0xff6a20,4,6,false);
// log benches around the fire
const LOGS=[[0,-2.3,0],[2.1,.9,-1.15],[-2.1,.9,1.15]].map(([x,z,ry],i)=>{const o=put(GC,mLog,[x,0,z],ry,.55,'log'+i,false);return o});
const logY=(()=>{const h=hitDown([LOGS[0]],0,-2.3);return h?h.point.y:.25})();
const tent=put(GC,mTent,[-2.6,0,-3.9],.5,.0075,'tent',false);
const PINES=[];{const r=rnd0(3);for(let i=0;i<14;i++){const a=i/14*Math.PI*2+r()*.3,d=4.6+r()*1.5;if(Math.abs(Math.atan2(Math.sin(a+2.2),Math.cos(a+2.2)))<.5)continue;
  PINES.push(put(GC,mPine,[Math.cos(a)*d,0,Math.sin(a)*d],r()*6,1.1+r()*.6,'pine'+i,false))}}
const strl=put(GC,mStr,[0,0,0],-.3,.55,'str',false);strl.position.set(.4,2.6,-3.5);
strl.traverse(c=>{if(c.isMesh&&/Light/.test(c.material.name)){c.material=new THREE.MeshBasicMaterial({color:0xffd28a,toneMapped:false})}});
// the people around the fire
const LOGD=[[0,-2.3,0],[2.1,.9,-1.15],[-2.1,.9,1.15]];const onLog=(i,u)=>{const [x,z,ry]=LOGD[i];return [x+Math.cos(ry)*u,z-Math.sin(ry)*u]};
const RING=[['eric','a',...onLog(0,-.6)],['carla','b',...onLog(0,.55)],['sophia','a',...onLog(1,-.55)],['claudia','b',...onLog(1,.6)],['nathan','c',...onLog(2,.55)],['eric','c',...onLog(2,-.6)]];
const SITTERS=RING.map(([s,v,x,z])=>{const w=PERSON(GC,s,v,'sit');w.position.set(x,0,z);w.rotation.y=Math.atan2(-x,-z);const h=hitDown(LOGS,x,z);w.sy=(h?h.point.y:logY)-.02;P.seat(w,w.sy);return w});
const SINGER=PERSON(GC,'nathan','a','stand');SINGER.position.set(.25,0,2.55);SINGER.rotation.y=Math.PI;
function poseRing(t,look){SITTERS.forEach((w,i)=>{P.reset(w);P.POSES.sit(w);idle(w,t,i,false);
  for(const [s,k] of [[1,'l'],[-1,'r']]){P.aim(w,'upperarm_'+k,'lowerarm_'+k,LS(s,[.12,-1,.3]));P.aim(w,'lowerarm_'+k,'hand_'+k,LS(s,[-.25,-.25,1]))}
  w.updateMatrixWorld(true);P.seat(w,w.sy);w.updateMatrixWorld(true);
  const hp=w.B.head.getWorldPosition(new THREE.Vector3());const tF=new THREE.Vector3(GC.position.x,.5,0),tS=SINGER.B.head.getWorldPosition(new THREE.Vector3());
  const gz=tF.sub(hp).normalize().lerp(tS.sub(hp).normalize(),ease(c01(look*1.3-i*.06))).normalize();aimW(w,'neck','head',new THREE.Vector3(gz.x*.6,1+gz.y*.5,gz.z*.6));w.updateMatrixWorld(true)})}
function poseSinger(t,k){P.reset(SINGER);P.POSES.stand(SINGER);SINGER.position.y=0;
  const sw=Math.sin(t*2.2)*.06;P.aim(SINGER,'spine_01','spine_02',[sw,1,-.05]);
  P.aim(SINGER,'upperarm_r','lowerarm_r',lv([-.1,-1,.1],[-.55,.55,.35],ease(k)));P.aim(SINGER,'lowerarm_r','hand_r',lv([0,-1,.1],[-.2,1,.25],ease(k)));
  P.aim(SINGER,'upperarm_l','lowerarm_l',lv([.1,-1,.1],[.35,-.6,.5],ease(k)));P.aim(SINGER,'lowerarm_l','hand_l',lv([0,-1,.1],[.1,.1,1],ease(k)));
  P.aim(SINGER,'neck','head',[sw*.6,1,lerp(.05,-.2,k)]);P.ground(SINGER,0);SINGER.updateMatrixWorld(true)}
const spotS=new THREE.SpotLight(0xffd9a8,0,9,.45,.6,1.5);spotS.position.set(.25,4.2,4.2);spotS.target.position.set(.25,1,2.55);spotS.castShadow=true;GC.add(spotS,spotS.target);

/* ================= SC. the scale (x=120) ================= */
const GSC=grp(120);
{const tm=TEX('wood_table_001',2,1,0x9a8a7a);const top=new THREE.Mesh(new THREE.BoxGeometry(2.6,.06,1.3),[M(0x3a2a1e,.7),M(0x3a2a1e,.7),tm,M(0x3a2a1e,.7),M(0x3a2a1e,.7),M(0x3a2a1e,.7)]);top.position.y=.72;top.castShadow=top.receiveShadow=true;GSC.add(top);
  for(const [x,z] of [[-1.2,-.55],[1.2,-.55],[-1.2,.55],[1.2,.55]])box(.07,.69,.07,M(0x2e2118,.6),[x,.345,z],GSC);
  const fl=new THREE.Mesh(new THREE.PlaneGeometry(14,10),TEX('brown_planks_09',4,3,0x555555));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;GSC.add(fl);
  const wall=new THREE.Mesh(new THREE.PlaneGeometry(14,6),TEX('beige_wall_001',4,2,0x4a4f5a));wall.position.set(0,3,-2.2);wall.receiveShadow=true;GSC.add(wall)}
const TY=.75;
const brass=new THREE.MeshStandardMaterial({color:0xc9a25a,roughness:.28,metalness:1}),brassD=new THREE.MeshStandardMaterial({color:0x8a6a32,roughness:.4,metalness:1});
const SCALE=new THREE.Group();SCALE.position.set(0,TY,-.05);GSC.add(SCALE);
const cyl=(r1,r2,h,mat,y,par)=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(r1,r2,h,48),mat);m.position.y=y;m.castShadow=m.receiveShadow=true;par.add(m);return m};
cyl(.17,.19,.03,brassD,.015,SCALE);cyl(.12,.15,.04,brass,.05,SCALE);cyl(.022,.03,.08,brass,.11,SCALE);cyl(.012,.016,.62,brass,.45,SCALE);
{const k=new THREE.Mesh(new THREE.SphereGeometry(.03,32,16),brass);k.position.y=.79;k.castShadow=true;SCALE.add(k);const f=new THREE.Mesh(new THREE.ConeGeometry(.018,.07,24),brass);f.position.y=.85;SCALE.add(f)}
const BEAM=new THREE.Group();BEAM.position.y=.75;SCALE.add(BEAM);
{const bm=new THREE.Mesh(new THREE.CylinderGeometry(.009,.009,.86,24),brass);bm.rotation.z=Math.PI/2;bm.castShadow=true;BEAM.add(bm);
  for(const s of [-1,1]){const e=new THREE.Mesh(new THREE.SphereGeometry(.016,20,12),brass);e.position.x=s*.43;BEAM.add(e)}
  }
const PANS=[-1,1].map(s=>{const g=new THREE.Group();GSC.add(g);
  const pan=new THREE.Mesh(new THREE.SphereGeometry(.16,48,16,0,Math.PI*2,Math.PI*.62,Math.PI*.38),new THREE.MeshStandardMaterial({color:0xc9a25a,roughness:.3,metalness:1,side:THREE.DoubleSide}));pan.position.y=.16*Math.cos(Math.PI*.62)*-1+.0;pan.castShadow=pan.receiveShadow=true;g.add(pan);
  const rimY=pan.position.y+.16*Math.cos(Math.PI*.62);const rimR=.16*Math.sin(Math.PI*.62);
  const disk=new THREE.Mesh(new THREE.CircleGeometry(rimR*.98,48),brassD);disk.rotation.x=-Math.PI/2;disk.position.y=rimY-.02;g.add(disk);
  g.rimY=rimY;g.chains=[];const CH=.36;
  for(let i=0;i<3;i++){const a=i/3*Math.PI*2;const top=new THREE.Vector3(0,rimY+CH,0),bot=new THREE.Vector3(Math.cos(a)*rimR,rimY,Math.sin(a)*rimR);
    const len=top.distanceTo(bot);const c=new THREE.Mesh(new THREE.CylinderGeometry(.0025,.0025,len,6),brassD);c.position.copy(top).add(bot).multiplyScalar(.5);c.lookAt(bot);c.rotateX(Math.PI/2);c.castShadow=true;g.add(c)}
  g.hang=rimY+CH;g.side=s;return g});
// tiny figurines on the pans: friend (left) and me (right); a stranger standing off the scale
const FIGS=[['eric','b'],['claudia','c']].map(([s,v],i)=>{const h=new THREE.Group();h.scale.setScalar(.085);PANS[i].add(h);const w=PERSON(h,s,v,'stand');w.rotation.y=i?-.35:.35;h.position.y=PANS[i].rimY-.02;return w});
const STR=new THREE.Group();STR.scale.setScalar(.085);GSC.add(STR);STR.position.set(.85,TY,.2);const STRANGER=PERSON(STR,'sophia','b','stand');STRANGER.rotation.y=-.5;
const BOOKS=put(GSC,await L('book_encyclopedia_set_01'),[-.95,TY,-.3],.25,1,'books',false);
const TPH=dressPhone(put(GSC,mIP,[0,0,0],0,1,'tph',false),new THREE.MeshBasicMaterial({map:texA,toneMapped:false,side:THREE.DoubleSide}));fit(TPH,.16);
TPH.rotation.x=-Math.PI/2;TPH.updateMatrixWorld(true);{const b=new THREE.Box3().setFromObject(TPH);TPH.position.y+=TY-b.min.y+.002}TPH.position.x=-.62;TPH.position.z=.32;TPH.rotation.z=.4;
const scKey=new THREE.SpotLight(0xffe2bf,0,8,.5,.55,1.5);scKey.position.set(.6,3.2,1.6);scKey.target.position.set(0,TY+.4,0);scKey.castShadow=true;scKey.shadow.mapSize.set(2048,2048);GSC.add(scKey,scKey.target);
function setBeam(a){BEAM.rotation.z=a;SCALE.updateMatrixWorld(true);PANS.forEach(p=>{const e=new THREE.Vector3(p.side*.43,0,0);BEAM.localToWorld(e);GSC.worldToLocal(e);p.position.set(e.x,e.y-p.hang,e.z)})}
setBeam(0);
