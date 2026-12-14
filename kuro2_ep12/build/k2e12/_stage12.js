
/* ================= OF. office at night (x=0) ================= */
const GO=grp(0);
const mOff=await L('x/sf_office'),mChair=await L('x/taskchair'),mPad=await L('x/sf_notepad'),mPen=await L('x/sf_pen');
const off=put(GO,mOff,[0,1.25,0],0,1,'off',false);
const DESKY=.85;
let deskPhoto=null,offWin=null,offLamp=null,offScreen=null;
off.traverse(c=>{if(!c.isMesh)return;c.material=c.material.clone();
  if(c.name.includes('_Chair_'))c.visible=false;
  if(c.name.includes('DeskPainting_'))deskPhoto=c;
  if(c.name.includes('_Window_'))offWin=c;
  if(c.name.includes('LightEmissive'))offLamp=c;
  if(c.name.includes('_Screen_'))offScreen=c;
  if(c.name.includes('Clock'))c.visible=c.name.includes('ClockOutside')?false:c.visible;});
// night outside
const nightTex=ctex(1024,512,(g,w,h)=>{const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#060b18');gr.addColorStop(1,'#16203a');g.fillStyle=gr;g.fillRect(0,0,w,h);
  const r=rnd0(5);for(let i=0;i<30;i++){const x=r()*w,bw=30+r()*80,bh=90+r()*300;g.fillStyle='#04070e';g.fillRect(x,h-bh,bw,bh);for(let k=0;k<16;k++)if(r()<.4){g.fillStyle=r()<.5?'#ffcf7a':'#9fc2ff';g.globalAlpha=.5+r()*.45;g.fillRect(x+4+r()*(bw-10),h-bh+8+r()*(bh-14),4,5);g.globalAlpha=1}}});
if(offWin)offWin.material=new THREE.MeshBasicMaterial({map:nightTex,toneMapped:false,color:0x9aa4c0});
if(offLamp){offLamp.material.emissive=new THREE.Color(0);offLamp.material.color.setHex(0x333333)}
const scrGlow=new THREE.MeshBasicMaterial({color:0xbcd2ff,toneMapped:false});
if(offScreen)offScreen.material=new THREE.MeshStandardMaterial({color:0x0b0d12,emissive:0x9fb8ff,emissiveIntensity:.55,roughness:.2});
const chair=put(GO,mChair,[.55,0,.5],Math.PI,1,'chair',false);fit(chair,1.05);chair.position.x=.55;chair.position.z=.52;
const offL1=ptLight(GO,[-.55,1.75,-.55],0xffc489,2.2,4,true),offL2=ptLight(GO,[.6,1.15,-.35],0x9fb8ff,1.0,2.2,false);
// me: the son at the desk
const ME=PERSON(GO,'eric','a','sit');ME.position.set(.55,0,.42);ME.rotation.y=Math.PI;const SEAT=.52;P.seat(ME,SEAT);
// notepad + pen + ink
const pad=put(GO,mPad,[0,0,0],0,1,'pad',false);{pad.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(pad);const c=b.getCenter(new THREE.Vector3());pad.position.set(.3-c.x,DESKY-b.min.y+.001,-.17-c.z)}
pad.rotation.y=0;
const PADC=new THREE.Vector3(.3,DESKY+.019,-.17);
let inkStrike=0,inkWrite=0;
const inkTex=ctex(1040,760,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='#1d2a55';g.textAlign='left';g.textBaseline='alphabetic';
  g.font='700 74px P';g.fillText('엄마가 원해서',120,250);
  if(inkStrike>0){g.strokeStyle='#1d2a55';g.lineWidth=7;g.lineCap='round';g.beginPath();g.moveTo(110,226);const tw=g.measureText('엄마가 원해서').width+30;g.lineTo(110+tw*inkStrike,222+4*Math.sin(inkStrike*9));g.stroke()}
  if(inkWrite>0){const s='내가 이 길을 가는 이유:';const n=Math.floor(s.length*inkWrite+.001);g.font='700 74px P';g.fillText(s.slice(0,n),120,440)}});
const ink=new THREE.Mesh(new THREE.PlaneGeometry(.26,.19),new THREE.MeshBasicMaterial({map:inkTex,transparent:true,depthWrite:false,color:0x9a9a9a}));
ink.rotation.x=-Math.PI/2;ink.position.copy(PADC);ink.position.y+=.0015;GO.add(ink);
const inkXY=(px,py)=>new THREE.Vector3(PADC.x+(px/1040-.5)*.26,PADC.y,PADC.z+(py/760-.5)*.19);
const pen=put(GO,mPen,[0,0,0],0,1,'pen',false);fit(pen,.145);
const PEN=new THREE.Group();GO.add(PEN);{pen.position.set(0,0,0);pen.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(pen);pen.position.set(-(b.min.x+b.max.x)/2,-(b.min.y+b.max.y)/2,-b.min.z);PEN.add(pen)}
// ID badge on the desk
const badgeTex=ctex(360,540,(g,w,h)=>{g.fillStyle='#f6f6f4';g.fillRect(0,0,w,h);g.fillStyle='#1f3d7a';g.fillRect(0,0,w,110);g.fillStyle='#fff';kfont(g,800,40);g.textAlign='center';g.textBaseline='middle';g.fillText('사원증',w/2,58);
  faceP(g,w/2-85,150,170,0);g.fillStyle='#222';kfont(g,800,44);g.fillText('김 도 윤',w/2,382);g.fillStyle='#666';kfont(g,500,28);g.fillText('경영지원팀 · 대리',w/2,432);g.fillStyle='#1f3d7a';g.fillRect(40,480,w-80,10)});
const BADGE=new THREE.Group();GO.add(BADGE);
{const card=new THREE.Mesh(new THREE.BoxGeometry(.072,.0015,.11),[0,0,new THREE.MeshStandardMaterial({map:badgeTex,roughness:.35}),0,0,0].map(x=>x||M(0xeeeeee,.4)));card.castShadow=true;BADGE.add(card);
  const cv=new THREE.CatmullRomCurve3([[0,.002,-.045],[-.03,.003,-.12],[.04,.003,-.22],[.14,.003,-.2],[.12,.003,-.08],[.03,.002,-.047]].map(p=>new THREE.Vector3(...p)));
  const strap=new THREE.Mesh(new THREE.TubeGeometry(cv,80,.006,6,false),M(0x1f3d7a,.7));strap.scale.y=.25;BADGE.add(strap)}
BADGE.position.set(-.28,DESKY+.005,-.28);BADGE.rotation.y=.5;
// hand-held phone for the POV
const mIP=await L('x/iphone');
const mHand=await L('x/sf_handphone');
const SW_=600,SH_=1084;let scrDraw=()=>{};
const scrTex=ctex(SW_,SH_,(g,w,h,t)=>scrDraw(g,w,h,t||0));
const HAND=new THREE.Group();GO.add(HAND);
{const o=mHand.scene.clone(true);o.traverse(c=>{if(c.isMesh){if(c.name.includes('pCube19'))c.visible=false;
    else if(c.material.name==='aiStandardSurface2'){c.material=new THREE.MeshStandardMaterial({color:0xb07a62,roughness:.6})}else c.material=M(0x121316,.25,.5)}});
  const sp=new THREE.Mesh(new THREE.PlaneGeometry(5.36,9.68),new THREE.MeshBasicMaterial({map:scrTex,toneMapped:false,color:0xd8d8d8}));sp.position.set(2.236,17.11,1.42);sp.rotation.set(-Math.PI/2,0,0);sp.rotateY(Math.PI/2);sp.rotateZ(Math.PI);o.add(sp);
  const inner=new THREE.Group();inner.add(o);o.position.set(-2.24,-17.11,-1.42);inner.rotation.set(-Math.PI/2,0,0);const r2=new THREE.Group();r2.add(inner);r2.rotation.y=-Math.PI/2;r2.scale.setScalar(.0155);HAND.add(r2)}
const handL=ptLight(GO,[0,0,0],0xdfe8ff,.22,1.4,false);

/* ================= HM. family holiday, living room (x=40) ================= */
const GH=grp(40);
const mLR=await L('x/sf_lr_white'),mMon=await L('x/sf_monstera'),mSob=await L('x/sf_soban'),mRice=await L('x/sf_ricesoup'),mSpn=await L('x/sf_spoon');
const lr=put(GH,mLR,[0,.21,0],0,1,'lr',false);
lr.traverse(c=>{if(c.isMesh){c.material=c.material.clone();if(c.name.startsWith('TV_')){c.material.color.setHex(0x0a0a0c);c.material.roughness=.15;c.material.emissive=new THREE.Color(0)}else if(c.material.emissiveMap)c.material.emissiveIntensity=.35}});
const mon=put(GH,mMon,[0,0,0],.5,1,'mon',false);fit(mon,1.25);mon.position.set(1.95,0,-1.95);
GH.updateMatrixWorld(true);
const sofaTop=(()=>{const h=hitDown([lr],GH.position.x+.3,1.7);return h?h.point.y:.38})();
const RELS=[['carla','b',-.55],['claudia','b',.05],['nathan','b',.62]].map(([s,v,x],i)=>{const w=PERSON(GH,s,v,'sit');w.position.set(x,0,1.68);w.rotation.y=Math.PI;P.seat(w,sofaTop-.05);w.sy=sofaTop-.05;return w});
const SOB=put(GH,mSob,[0,0,0],0,1,'sob',false);fit(SOB,.75);SOB.position.set(.05,0,.95);
GH.updateMatrixWorld(true);const SOBY=(()=>{const b=new THREE.Box3().setFromObject(SOB);return b.max.y})();
[[-.12,.92],[.2,.98]].forEach(([x,z],i)=>{const o=put(GH,mRice,[0,0,0],i,1,'rice'+i,false);fit(o,.15);o.position.set(x,SOBY,z)});
{const o=put(GH,mSpn,[0,0,0],.4,1,'spn',false);fit(o,.2);o.position.set(.02,SOBY,1.08)}
// jeon platter (procedural)
{const pl=new THREE.Mesh(new THREE.CylinderGeometry(.13,.11,.02,40),M(0xf3f1ec,.3));pl.position.set(.1,SOBY+.01,.84);GH.add(pl);
  const r=rnd0(3);for(let i=0;i<7;i++){const j=new THREE.Mesh(new THREE.CylinderGeometry(.035,.035,.012,20),new THREE.MeshStandardMaterial({color:0xd99a3e,roughness:.7}));j.scale.set(1,1,.75);j.position.set(.1+(r()-.5)*.14,SOBY+.025+i*.002,.84+(r()-.5)*.12);j.rotation.y=r()*3;j.castShadow=true;GH.add(j)}}
const MOM=PERSON(GH,'sophia','a','stand');MOM.position.set(-1.05,0,1.0);MOM.rotation.y=Math.PI*.62;
const SON=PERSON(GH,'eric','a','stand');SON.position.set(-1.35,0,.35);SON.rotation.y=Math.PI*.78;
const momPh=dressPhone(put(GH,mIP,[0,0,0],0,1,'mph',false),new THREE.MeshBasicMaterial({color:0xd6e4ff,toneMapped:false}));fit(momPh,.15);
const MPH=new THREE.Group();GH.add(MPH);MPH.add(momPh);momPh.updateMatrixWorld(true);{const b=new THREE.Box3().setFromObject(momPh);momPh.position.sub(b.getCenter(new THREE.Vector3()))}
const hmKey=ptLight(GH,[0,2.4,1.2],0xffe2bf,4,7,true);
function dressPhone(o,scrMat){o.traverse(n=>{if(n.isMesh){const nm=n.material.name;
  if(nm==='Wallpaper')n.material=scrMat;else if(nm==='Logo')n.visible=false;
  else if(nm==='Screen_Glass'){n.material=n.material.clone();n.material.transparent=true;n.material.opacity=.1;n.material.depthWrite=false}}});return o}

/* ================= PP. puppet studio (x=80) ================= */
const GP=grp(80);
{const fl=new THREE.Mesh(new THREE.PlaneGeometry(14,10),TEX('brown_planks_09',4,3,0x2c2c2c));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;GP.add(fl);
  const wall=new THREE.Mesh(new THREE.PlaneGeometry(14,7),TEX('beige_wall_001',4,2,0x2e323a));wall.position.set(0,3.5,-2.2);wall.receiveShadow=true;GP.add(wall)}
const SKU=await import('three/addons/utils/SkeletonUtils.js');const mMan=await L('x/sf_mannequin');
const MAN=SKU_clone(mMan.scene);GP.add(MAN);MAN.scale.setScalar(.28);MAN.traverse(c=>{if(c.isMesh){c.castShadow=c.receiveShadow=true;c.frustumCulled=false}});
function SKU_clone(o){return SKU.clone(o)}
MAN.B={};MAN.traverse(o=>{if(o.isBone)MAN.B[o.name]=o});MAN.rest=new Map();MAN.traverse(o=>{if(o.isBone)MAN.rest.set(o,o.quaternion.clone())});
const MB={waist:'waist_00',body:'body_01',head:'head_02',headE:'head_end_017',lsh:'l_shoulder_03',lfa:'l_forearm_04',lh:'l_hand_05',lhE:'l_hand_end_018',rsh:'r_shoulder_06',rfa:'r_forearm_07',rh:'r_hand_08',rhE:'r_hand_end_019',
  lth:'l_thigh_09',lsn:'l_shin_010',lan:'l_ankle_011',rth:'r_thigh_013',rsn:'r_shin_014',ran:'r_ankle_015'};
const mAim=(a,b,d)=>P.aim(MAN,MB[a],MB[b],d);
// k: 0 hanging on strings .. 1 collapsed on the floor
function poseMan(k,t){for(const [b,q] of MAN.rest)b.quaternion.copy(q);MAN.updateMatrixWorld(true);const e=ease(k);
  const sway=.04*Math.sin(t*1.3)*(1-e);
  mAim('waist','body',lv([sway,1,.02],[0,1,.35],e));mAim('body','head',lv([0,1,.12],[.15,.45,1],e));
  for(const [s,a,b,c] of [[1,'lsh','lfa','lh'],[-1,'rsh','rfa','rh']]){mAim(a,b,lv([s*.55,-.6,.2],[s*.55,-1,.15],e));mAim(b,c,lv([s*.15,.2,.5],[s*.3,-1,.25],e))}
  for(const [s,a,b,c] of [[1,'lth','lsn','lan'],[-1,'rth','rsn','ran']]){mAim(a,b,lv([s*.06,-1,.05],[s*.32,0,1],e));mAim(b,c,lv([s*.02,-1,0],[s*.12,-.12,1],e))}
  MAN.updateMatrixWorld(true);MAN.position.y=0;MAN.updateMatrixWorld(true);const bb=new THREE.Box3().setFromObject(MAN,true);MAN.position.y=lerp(.12,0,e)-bb.min.y;MAN.updateMatrixWorld(true)}
// control bar + strings
const wood=new THREE.MeshStandardMaterial({color:0x6b4528,roughness:.55});
const BAR=new THREE.Group();GP.add(BAR);BAR.position.set(0,2.05,0);
{const a=new THREE.Mesh(new THREE.BoxGeometry(.9,.045,.045),wood);a.castShadow=true;BAR.add(a);const b=new THREE.Mesh(new THREE.BoxGeometry(.045,.045,.6),wood);b.castShadow=true;BAR.add(b);
  const h=new THREE.Mesh(new THREE.CylinderGeometry(.015,.015,.7,10),M(0x222222,.6));h.position.y=.35;BAR.add(h)}
const strMat=new THREE.MeshStandardMaterial({color:0xe8e2d0,roughness:.6,emissive:0x221e14});
const STR=[['lh',[.42,0,0]],['rh',[-.42,0,0]],['headE',[0,0,0]],['lsn',[.12,0,.28]],['rsn',[-.12,0,.28]]].map(([b,o])=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.0022,.0022,1,6),strMat);GP.add(m);return {m,b,o}});
const _sa=new THREE.Vector3(),_sb=new THREE.Vector3(),_up=new THREE.Vector3(0,1,0);
function setStrings(cut){for(const s of STR){const A=BAR.localToWorld(new THREE.Vector3(...s.o)).sub(GP.position);MAN.B[MB[s.b]].getWorldPosition(_sb);_sb.sub(GP.position);
  const B=cut>0?A.clone().lerp(_sb,1-ease(cut)*.92):_sb.clone();const L=A.distanceTo(B);s.m.visible=L>.01;s.m.position.copy(A).add(B).multiplyScalar(.5);s.m.scale.set(1,L,1);
  s.m.quaternion.setFromUnitVectors(_up,B.clone().sub(A).normalize())}}
const ppKey=new THREE.SpotLight(0xfff0dd,0,12,.45,.6,1.2);ppKey.position.set(.6,4.5,2.2);ppKey.target.position.set(0,.8,0);ppKey.castShadow=true;GP.add(ppKey,ppKey.target);

/* ================= PR. Paris 1940s crossroads (x=120) ================= */
const GQ=grp(120);
{const cob=TEX('cobblestone_01',8,8,0x8a8a8a);const sl=new THREE.Mesh(new THREE.CylinderGeometry(16,16,.4,80),[M(0x1a1a1c,.9),cob,M(0x1a1a1c,.9)]);sl.position.y=-.2;sl.receiveShadow=true;GQ.add(sl)}
// facades with lit windows
{const br=TEX('brick_wall_04',3,2,0x6a6560);const r=rnd0(17);
  for(const [x,z,ry,w] of [[-4.8,-5.5,.45,6],[4.8,-5.5,-.45,6],[-8.2,-.5,Math.PI/2,6],[8.2,-.5,-Math.PI/2,6]]){const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;GQ.add(g);
    const b=new THREE.Mesh(new THREE.BoxGeometry(w,8,.6),br);b.position.y=4;b.receiveShadow=b.castShadow=true;g.add(b);
    for(let i=0;i<4;i++)for(let j=0;j<3;j++){const lit=r()<.45;const wm=new THREE.Mesh(new THREE.PlaneGeometry(.7,1.1),lit?new THREE.MeshBasicMaterial({color:0xffb860,toneMapped:false}):M(0x0c0f16,.2,.4));wm.position.set(-w/2+.9+i*(w-1.8)/3,1.4+j*2.3,.31);g.add(wm)}}}
const mLamp=await L('x/sf_lamp');
const LAMPS=[[-2.3,-1.6],[2.5,-2.2]].map(([x,z],i)=>{const o=put(GQ,mLamp,[0,0,0],0,1,'lamp'+i,false);fit(o,3.6);o.position.x=x;o.position.z=z;o.traverse(c=>{if(c.isMesh){c.material=c.material.clone();c.material.color.setHex(0x3a3d44)}});
  const l=ptLight(GQ,[x,3.3,z+.05],0xffc070,9,9,i===0);const glow=new THREE.Mesh(new THREE.SphereGeometry(.09,16,8),new THREE.MeshBasicMaterial({color:0xffd9a0,toneMapped:false}));glow.position.set(x,3.32,z);GQ.add(glow);return l});
// signpost: pole, two arrows, one hanging plank
const boardTex=(txt,sub,dir)=>ctex(900,200,(g,w,h)=>{g.fillStyle='#e9dfc8';g.fillRect(0,0,w,h);g.strokeStyle='#5a3d22';g.lineWidth=10;g.strokeRect(10,10,w-20,h-20);
  g.fillStyle='#2a1c10';g.textAlign='center';g.textBaseline='middle';kfont(g,900,74);g.fillText(txt,w/2+(dir<0?40:-40),sub?h/2-22:h/2);if(sub){kfont(g,600,34);g.fillStyle='#5a3d22';g.fillText(sub,w/2+(dir<0?40:-40),h/2+46)}});
function arrowBoard(txt,sub,dir){const g=new THREE.Group();const tex=boardTex(txt,sub,dir);const sh=new THREE.Shape();const Lx=1.05,Hy=.24;
  if(dir>0){sh.moveTo(0,-Hy/2);sh.lineTo(Lx-.16,-Hy/2);sh.lineTo(Lx,0);sh.lineTo(Lx-.16,Hy/2);sh.lineTo(0,Hy/2)}else{sh.moveTo(0,-Hy/2);sh.lineTo(-Lx+.16,-Hy/2);sh.lineTo(-Lx,0);sh.lineTo(-Lx+.16,Hy/2);sh.lineTo(0,Hy/2)}
  const geo=new THREE.ExtrudeGeometry(sh,{depth:.035,bevelEnabled:false});geo.translate(0,0,-.0175);
  // planar uv on the front
  const p=geo.attributes.position,uv=geo.attributes.uv;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i);uv.setXY(i,dir>0?x/Lx:(x+Lx)/Lx,(y+Hy/2)/Hy)}
  const m=new THREE.Mesh(geo,[new THREE.MeshStandardMaterial({map:tex,roughness:.8}),new THREE.MeshStandardMaterial({color:0x8a6a48,roughness:.8})]);m.castShadow=true;g.add(m);return g}
const POST=new THREE.Group();GQ.add(POST);
{const pole=new THREE.Mesh(new THREE.CylinderGeometry(.055,.065,2.7,16),TEX('brown_planks_05',.3,2,0x8a6a4a));pole.position.y=1.35;pole.castShadow=true;POST.add(pole);
  const capm=new THREE.Mesh(new THREE.ConeGeometry(.09,.12,16),wood);capm.position.y=2.76;POST.add(capm)}
const ARL=arrowBoard('어머니 곁','남는다',-1);ARL.position.set(-.06,2.28,0);POST.add(ARL);
const ARR=arrowBoard('자유 프랑스군','런던으로 간다',1);ARR.position.set(.06,1.95,0);POST.add(ARR);
const plankTex=ctex(600,200,(g,w,h)=>{g.fillStyle='#d8cdb3';g.fillRect(0,0,w,h);g.strokeStyle='#5a3d22';g.lineWidth=8;g.strokeRect(8,8,w-16,h-16);g.fillStyle='#7a1d14';g.textAlign='center';g.textBaseline='middle';kfont(g,900,76);g.fillText('엄마 때문에',w/2,h/2+4)});
const PLANK=new THREE.Group();POST.add(PLANK);
{const pm=new THREE.Mesh(new THREE.BoxGeometry(.6,.2,.03),[0,0,0,0,new THREE.MeshStandardMaterial({map:plankTex,roughness:.85}),0].map(x=>x||M(0x8a6a48,.8)));pm.position.y=-.2;pm.castShadow=true;PLANK.add(pm);
  for(const s of [-1,1]){const ch=new THREE.Mesh(new THREE.CylinderGeometry(.004,.004,.1,6),M(0x777777,.4,.8));ch.position.set(s*.22,-.05,0);PLANK.add(ch)}}
PLANK.position.set(0,1.62,.08);
const STU=PERSON(GQ,'nathan','c','stand');STU.position.set(0,0,.75);STU.rotation.y=0;
const qMoon=new THREE.DirectionalLight(0x8fa6d8,0);GQ.add(qMoon,qMoon.target);

/* ================= PH. graduation photo (x=160), rendered once into the desk frame ================= */
const GPh=grp(160);
{const bd=new THREE.Mesh(new THREE.PlaneGeometry(6,4),new THREE.MeshStandardMaterial({color:0x5b6f8a,roughness:.95}));bd.position.set(0,2,-1);GPh.add(bd);
  const fl=new THREE.Mesh(new THREE.PlaneGeometry(6,4),new THREE.MeshStandardMaterial({color:0x5b6f8a,roughness:.95}));fl.rotation.x=-Math.PI/2;fl.position.z=1;GPh.add(fl)}
const PHP=[['nathan','a',-.48],['eric','a',0],['sophia','a',.48]].map(([s,v,x])=>{const w=PERSON(GPh,s,v,'stand');w.position.set(x,0,0);w.rotation.y=x*-.25;return w});
{const son=PHP[1];son.updateMatrixWorld(true);const hp=bonePos(son,'head',GPh);
  const cap=new THREE.Group();const brd=new THREE.Mesh(new THREE.BoxGeometry(.27,.012,.27),M(0x111111,.5));brd.rotation.y=.785;brd.position.y=.06;cap.add(brd);
  const cup=new THREE.Mesh(new THREE.CylinderGeometry(.1,.105,.08,24),M(0x111111,.6));cup.position.y=.02;cap.add(cup);
  const tas=new THREE.Mesh(new THREE.CylinderGeometry(.005,.005,.12,6),M(0xd4a017,.4,.3));tas.position.set(.12,0,.05);cap.add(tas);
  cap.position.set(hp.x,hp.y+.11,hp.z-.01);GPh.add(cap)}
const photoRT=new THREE.WebGLRenderTarget(560,760,{samples:4});photoRT.texture.colorSpace=THREE.SRGBColorSpace;
{const pc=new THREE.PerspectiveCamera(24,560/760,.1,40);pc.position.set(GPh.position.x,1.42,3.4);pc.lookAt(GPh.position.x,1.32,0);
  const vis=[];S.children.forEach(c=>{vis.push([c,c.visible]);if(c.isGroup&&c!==GPh)c.visible=false});
  const l1=new THREE.DirectionalLight(0xffffff,2.2);l1.position.set(GPh.position.x+1.5,3,4);l1.target.position.set(GPh.position.x,1,0);S.add(l1,l1.target);
  env('studio',.9,0x5b6f8a);for(const m of [])m;S.traverse(o=>{if(o.isMesh)(Array.isArray(o.material)?o.material:[o.material]).forEach(m=>{if(m&&'envMapIntensity' in m)m.envMapIntensity=.9})});
  const sI=sun.intensity;sun.intensity=0;R.setRenderTarget(photoRT);R.render(S,pc);R.setRenderTarget(null);sun.intensity=sI;S.remove(l1,l1.target);
  vis.forEach(([c,v])=>c.visible=v);GPh.visible=false}
if(deskPhoto)deskPhoto.material=new THREE.MeshBasicMaterial({map:photoRT.texture,color:0xb8b8b8});
