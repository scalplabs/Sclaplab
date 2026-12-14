/* ================= RM. Minsu's one-room, night (x=40) ================= */
const GR=grp(40);
slab(GR,4.4,3.8,TEX('brown_planks_09',3,3,0xb59a80),.3,0x3a2e24);
{const wm=TEX('beige_wall_001',2,1.2,0xe7e1d6);const bw=new THREE.Mesh(new THREE.BoxGeometry(4.4,2.7,.14),wm);bw.position.set(0,1.35,-1.97);bw.receiveShadow=true;GR.add(bw);
  const lw=new THREE.Mesh(new THREE.BoxGeometry(.14,2.7,3.8),wm);lw.position.set(-2.27,1.35,0);lw.receiveShadow=true;GR.add(lw)}
const nightTex=ctex(1024,768,(g,w,h)=>{const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#060b18');gr.addColorStop(1,'#1a2440');g.fillStyle=gr;g.fillRect(0,0,w,h);
  const r=rnd0(5);for(let i=0;i<26;i++){const x=r()*w,bw=40+r()*90,bh=160+r()*420;g.fillStyle='#04070e';g.fillRect(x,h-bh,bw,bh);for(let k=0;k<22;k++)if(r()<.45){g.fillStyle=r()<.6?'#ffcf7a':'#9fc2ff';g.globalAlpha=.5+r()*.45;g.fillRect(x+4+r()*(bw-10),h-bh+8+r()*(bh-14),5,6);g.globalAlpha=1}}});
{const win=new THREE.Mesh(new THREE.PlaneGeometry(1.4,1.1),new THREE.MeshBasicMaterial({map:nightTex,toneMapped:false,color:0x8a94b0}));win.position.set(.45,1.62,-1.895);GR.add(win);
  const fm=M(0xf1efe9,.5);for(const [w,h,x,y] of [[1.52,.06,.45,2.2],[1.52,.06,.45,1.04],[.06,1.2,-.28,1.62],[.06,1.2,1.18,1.62],[.04,1.1,.45,1.62]]){const f=new THREE.Mesh(new THREE.BoxGeometry(w,h,.06),fm);f.position.set(x,y,-1.88);f.castShadow=true;GR.add(f)}}
const mCurt=await L('x/sf_curtains'),mBed=await L('x/sf_messybed'),mTL=await L('x/sf_tablelamp'),mPoth=await L('x/sf_pothos'),mCal=await L('x/sf_tearcal'),mPad=await L('x/sf_notepad'),mPen=await L('x/sf_pen'),mChair=await L('x/taskchair'),mIP=await L('x/iphone'),mHand=await L('x/sf_handphone');
{const o=put(GR,mCurt,[0,0,0],0,1,'curt',false);fit(o,2.0);o.position.set(.45,.62,-1.8)}
{const o=put(GR,mBed,[0,0,0],0,1,'bed',false);fit(o,2.05);o.position.set(-1.45,0,-.6)}
{const o=put(GR,mPoth,[0,0,0],.4,1,'poth',false);fit(o,.6);o.position.set(1.75,0,-1.55)}
// desk (white oak top, black steel legs)
const DESKY=.74;{const top=new THREE.Mesh(new THREE.BoxGeometry(1.3,.035,.62),TEX('wood_table_001',1,.5,0xe9dcc8));top.position.set(.45,DESKY-.0175,-1.52);top.castShadow=top.receiveShadow=true;GR.add(top);
  for(const [x,z] of [[-.17,-1.79],[1.07,-1.79],[-.17,-1.25],[1.07,-1.25]]){const l=new THREE.Mesh(new THREE.BoxGeometry(.035,DESKY-.035,.035),M(0x1c1c1e,.4,.6));l.position.set(x,(DESKY-.035)/2,z);l.castShadow=true;GR.add(l)}}
{const o=put(GR,mTL,[0,0,0],0,1,'tl',false);fit(o,.46);o.position.set(-.05,DESKY,-1.66)}
const rmLamp=ptLight(GR,[-.05,1.12,-1.55],0xffc48a,3.2,5,true);
// tear-off calendar on the wall
const calTex=ctex(512,640,(g,w,h)=>{g.fillStyle='#f7f5ef';g.fillRect(0,0,w,h);g.fillStyle='#c0392b';g.fillRect(0,0,w,110);g.fillStyle='#fff';kfont(g,800,58);g.textAlign='center';g.textBaseline='middle';g.fillText('2026 · 12월',w/2,58);
  g.fillStyle='#1a1a1a';kfont(g,900,300);g.fillText('14',w/2,330);g.fillStyle='#c0392b';kfont(g,700,60);g.fillText('일요일',w/2,540)});
{const o=put(GR,mCal,[0,0,0],0,1,'cal',false);o.traverse(c=>{if(c.isMesh&&c.material.name==='Material.049'){c.material=new THREE.MeshStandardMaterial({map:calTex,roughness:.8,side:THREE.DoubleSide})}});
  o.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(o);const s=b.getSize(new THREE.Vector3()),c=b.getCenter(new THREE.Vector3());const k=.42/s.y;o.scale.setScalar(k);o.position.set(-(c.x-GR.position.x)*k-1.05,-c.y*k+1.65,-(c.z-GR.position.z)*k-1.84);GR.CAL=o}
const chair=put(GR,mChair,[0,0,0],Math.PI,1,'chair',false);fit(chair,1.0);chair.position.set(.5,0,-.82);
const RMIN=PERSON(GR,'eric','b','sit');RMIN.position.set(.5,0,-.9);RMIN.rotation.y=Math.PI;const SEAT=.5;P.seat(RMIN,SEAT);
RMIN.traverse(o=>{if(o.isBone){const m=o.name.match(/^(middle_01_[lr])_\d+$/);if(m)RMIN.B[m[1]]=o}});
// notepad + pen + ink (END)
const pad=put(GR,mPad,[0,0,0],0,1,'pad',false);{pad.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(pad);const c=b.getCenter(new THREE.Vector3());pad.position.set(.6-(c.x-GR.position.x),DESKY-b.min.y+.001,-1.38-(c.z-GR.position.z))}
const PADC=new THREE.Vector3(.6,DESKY+.019,-1.38);
let inkCirc=0;
const inkTex=ctex(1040,760,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='#1d2a55';g.textAlign='left';g.textBaseline='alphabetic';kfont(g,700,68);
  [['27','취업'],['30','결혼'],['33','아이'],['35','집']].forEach(([a,b],i)=>{g.fillText(a,150,190+i*150);g.fillText('— '+b,300,190+i*150)});
  if(inkCirc>0){g.strokeStyle='#c8140c';g.lineWidth=9;g.lineCap='round';g.beginPath();g.ellipse(330,318,235,78,-.04,-1.2,-1.2+inkCirc*Math.PI*2.15);g.stroke()}});
const ink=new THREE.Mesh(new THREE.PlaneGeometry(.26,.19),new THREE.MeshBasicMaterial({map:inkTex,transparent:true,depthWrite:false,color:0x9a9a9a}));
ink.rotation.x=-Math.PI/2;ink.position.copy(PADC);ink.position.y+=.0015;GR.add(ink);
const inkXY=(px,py)=>new THREE.Vector3(PADC.x+(px/1040-.5)*.26,PADC.y,PADC.z+(py/760-.5)*.19);
const pen=put(GR,mPen,[0,0,0],0,1,'pen',false);fit(pen,.145);
const PEN=new THREE.Group();GR.add(PEN);{pen.position.set(0,0,0);pen.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(pen);pen.position.set(-(b.min.x+b.max.x)/2+GR.position.x,-(b.min.y+b.max.y)/2,-b.min.z+GR.position.z);PEN.add(pen)}
// hand-held phone for the POV
const SW_=600,SH_=1084;let scrDraw=()=>{};
const scrTex=ctex(SW_,SH_,(g,w,h,t)=>scrDraw(g,w,h,t||0));
const HAND=new THREE.Group();GR.add(HAND);
{const o=mHand.scene.clone(true);o.traverse(c=>{if(c.isMesh){if(c.name.includes('pCube19'))c.visible=false;
    else if(c.material.name==='aiStandardSurface2'){c.material=new THREE.MeshStandardMaterial({color:0xb07a62,roughness:.6})}else c.material=M(0x121316,.25,.5)}});
  const sp=new THREE.Mesh(new THREE.PlaneGeometry(5.36,9.68),new THREE.MeshBasicMaterial({map:scrTex,toneMapped:false,color:0xd8d8d8}));sp.position.set(2.236,17.11,1.42);sp.rotation.set(-Math.PI/2,0,0);sp.rotateY(Math.PI/2);sp.rotateZ(Math.PI);o.add(sp);
  const inner=new THREE.Group();inner.add(o);o.position.set(-2.24,-17.11,-1.42);inner.rotation.set(-Math.PI/2,0,0);const r2=new THREE.Group();r2.add(inner);r2.rotation.y=-Math.PI/2;r2.scale.setScalar(.0155);HAND.add(r2)}
const handL=ptLight(GR,[0,0,0],0xdfe8ff,.22,1.4,false);
// phone in Minsu's hand for the wide shot
const scrMat=new THREE.MeshBasicMaterial({map:scrTex,toneMapped:false,color:0xb0b0b0});
function dressPhone(o,sm){o.traverse(n=>{if(n.isMesh){const nm=n.material.name;
  if(nm==='Wallpaper')n.material=sm;else if(nm==='Logo')n.visible=false;
  else if(nm==='Screen_Glass'){n.material=n.material.clone();n.material.transparent=true;n.material.opacity=.1;n.material.depthWrite=false}}});return o}
const rPh=dressPhone(put(GR,mIP,[0,0,0],0,1,'rph',false),scrMat);fit(rPh,.15);
const RPH=new THREE.Group();GR.add(RPH);RPH.add(rPh);rPh.updateMatrixWorld(true);{const b=new THREE.Box3().setFromObject(rPh);rPh.position.sub(b.getCenter(new THREE.Vector3()))}

/* ================= HM. holiday living room (x=80) ================= */
const GH=grp(80);
const mLR=await L('x/sf_lr_white'),mMon=await L('x/sf_monstera'),mSob=await L('x/sf_soban'),mRice=await L('x/sf_ricesoup'),mSpn=await L('x/sf_spoon');
const lr=put(GH,mLR,[0,.21,0],0,1,'lr',false);
lr.traverse(c=>{if(c.isMesh){c.material=c.material.clone();if(c.name.startsWith('TV_')){c.material.color.setHex(0x0a0a0c);c.material.roughness=.15;c.material.emissive=new THREE.Color(0)}else if(c.material.emissiveMap)c.material.emissiveIntensity=.35}});
const mon=put(GH,mMon,[0,0,0],.5,1,'mon',false);fit(mon,1.25);mon.position.set(1.95,0,-1.95);
GH.updateMatrixWorld(true);
const sofaTop=(()=>{const h=hitDown([lr],GH.position.x+.3,1.7);return h?h.point.y:.38})();
const RELS=[['carla','b',-.55],['sophia','c',.05],['nathan','b',.62]].map(([s,v,x],i)=>{const w=PERSON(GH,s,v,'sit');w.position.set(x,0,1.68);w.rotation.y=Math.PI;P.seat(w,sofaTop-.05);w.sy=sofaTop-.05;return w});
const SOB=put(GH,mSob,[0,0,0],0,1,'sob',false);fit(SOB,.75);SOB.position.set(.05,0,.95);
GH.updateMatrixWorld(true);const SOBY=(()=>{const b=new THREE.Box3().setFromObject(SOB);return b.max.y})();
[[-.12,.92],[.2,.98]].forEach(([x,z],i)=>{const o=put(GH,mRice,[0,0,0],i,1,'rice'+i,false);fit(o,.15);o.position.set(x,SOBY,z)});
{const o=put(GH,mSpn,[0,0,0],.4,1,'spn',false);fit(o,.2);o.position.set(.02,SOBY,1.08)}
{const pl=new THREE.Mesh(new THREE.CylinderGeometry(.13,.11,.02,40),M(0xf3f1ec,.3));pl.position.set(.1,SOBY+.01,.84);GH.add(pl);
  const r=rnd0(3);for(let i=0;i<7;i++){const j=new THREE.Mesh(new THREE.CylinderGeometry(.035,.035,.012,20),new THREE.MeshStandardMaterial({color:0xd99a3e,roughness:.7}));j.scale.set(1,1,.75);j.position.set(.1+(r()-.5)*.14,SOBY+.025+i*.002,.84+(r()-.5)*.12);j.rotation.y=r()*3;j.castShadow=true;GH.add(j)}}
const AUNT=PERSON(GH,'claudia','b','stand');AUNT.position.set(-.75,0,1.1);
const HMIN=PERSON(GH,'eric','b','stand');HMIN.position.set(-1.5,0,.3);
AUNT.rotation.y=Math.atan2(-1.5+.75,.3-1.1);HMIN.rotation.y=Math.atan2(-.75+1.5,1.1-.3)+.35;
const hmKey=ptLight(GH,[0,2.4,1.2],0xffe2bf,4,7,true);
// the "29" tag
const ageTex=ctex(512,320,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='#c8140c';rr(g,10,10,w-20,h-20,36);g.fill();g.fillStyle='#fff';kfont(g,900,230);g.textAlign='center';g.textBaseline='middle';g.fillText('29',w/2,h/2+14)});
const AGE=new THREE.Mesh(new THREE.BoxGeometry(.42,.26,.02),[0,0,0,0,new THREE.MeshBasicMaterial({map:ageTex,transparent:true}),0].map(x=>x||new THREE.MeshStandardMaterial({color:0xa01008,roughness:.5})));GH.add(AGE);

/* ================= RL. who wrote the table: a relay (x=120) ================= */
const GL=grp(120);
{const fl=new THREE.Mesh(new THREE.PlaneGeometry(16,16),TEX('brown_planks_09',6,6,0x3a342e));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;GL.add(fl)}
const tableTex=ctex(420,600,(g,w,h)=>{g.fillStyle='#fbfaf6';g.fillRect(0,0,w,h);g.fillStyle='#222';kfont(g,800,40);g.textAlign='left';g.textBaseline='middle';g.fillText('나이표',36,60);
  g.fillStyle='#333';kfont(g,700,46);[['27','취업'],['30','결혼'],['33','아이'],['35','집']].forEach(([a,b],i)=>{g.fillText(a,40,170+i*105);g.fillText(b,150,170+i*105)});g.strokeStyle='#c8140c';g.lineWidth=6;g.strokeRect(24,120+105,w-48,95)});
const mkSheet=()=>{const m=new THREE.Mesh(new THREE.BoxGeometry(.21,.3,.003),[0,0,0,0,new THREE.MeshStandardMaterial({map:tableTex,roughness:.85}),0].map(x=>x||M(0xf4f2ec,.8)));m.castShadow=true;return m};
const mTV=await L('Television_01'),mStool=await L('WoodenTable_02');
const RELAY=[['sophia','a',[0,0,0]],['carla','c',[-1.25,0,-1.7]],['claudia','a',[-2.5,0,-3.4]]].map(([s,v,p])=>{const w=PERSON(GL,s,v,'stand');w.position.set(...p);w.rotation.y=.45;const sh=mkSheet();GL.add(sh);w.sheet=sh;
  const sp=new THREE.SpotLight(0xfff0dd,0,9,.32,.55,1.2);sp.position.set(p[0]+.9,4.2,p[2]+1.6);sp.target.position.set(p[0],1,p[2]);sp.castShadow=true;GL.add(sp,sp.target);w.spot=sp;return w});
const TVG=new THREE.Group();GL.add(TVG);TVG.position.set(-3.75,0,-5.1);TVG.rotation.y=.45;
{const st=put(TVG,mStool,[0,0,0],0,1,'stool',false);fit(st,.62);const tv=put(TVG,mTV,[0,0,0],Math.PI,1,'tv',false);fit(tv,.75);tv.position.y=.62;TVG.TV=tv}
const newsTex=ctex(640,480,(g,w,h,t)=>{t=t||0;g.fillStyle='#14233f';g.fillRect(0,0,w,h);g.fillStyle='#c8140c';g.fillRect(0,0,150,52);g.fillStyle='#fff';kfont(g,800,32);g.textAlign='center';g.textBaseline='middle';g.fillText('뉴스',75,27);
  g.fillStyle='#24375c';g.fillRect(40,90,w-80,220);faceP(g,w/2-70,110,140,3);g.fillStyle='#fff';g.fillRect(0,h-150,w,96);g.fillStyle='#111';kfont(g,900,44);g.textAlign='left';g.fillText('결혼, 몇 살이 적당할까?',28,h-102);
  g.fillStyle='#c8140c';g.fillRect(0,h-54,w,54);g.fillStyle='#fff';kfont(g,600,26);const s='  ·  서른 넘으면 늦다?  ·  내 집 마련 평균 나이는  ·  출산 적령기 논쟁  ';g.fillText(s+s,10-(t*90)%g.measureText(s).width,h-27)});
const NEWS=new THREE.Mesh(new THREE.PlaneGeometry(.5,.375),new THREE.MeshBasicMaterial({map:newsTex,toneMapped:false,color:0xcfcfcf}));TVG.add(NEWS);
const tvSpot=new THREE.SpotLight(0xfff0dd,0,9,.35,.55,1.2);tvSpot.position.set(-2.8,4.2,-3.4);tvSpot.target.position.set(-3.75,.8,-5.1);tvSpot.castShadow=true;GL.add(tvSpot,tvSpot.target);
const tvGlow=ptLight(GL,[-3.6,1.0,-4.7],0x9fc2ff,0,3,false);

/* ================= DM. das Man: the faceless crowd (x=170) ================= */
const GD=grp(170);
{const cm=TEX('asphalt_02',10,10,0x9a9a98);const sl=new THREE.Mesh(new THREE.CylinderGeometry(22,22,.4,96),[M(0x2a2a2c,.9),cm,M(0x2a2a2c,.9)]);sl.position.y=-.2;sl.receiveShadow=true;GD.add(sl)}
const NPH=12,CRC=0xd9d6cf;
const crowdGeo=[...Array(NPH)].map((_,i)=>bakeFig(CRC,f=>f.pose({walk:[i/NPH*1.05,1]})));
const crowdMat=new THREE.MeshStandardMaterial({color:CRC,roughness:.55});
const NCR=190;const CR_=[];{const r=rnd0(21);for(let i=0;i<NCR;i++){let z;do{z=-7.5+r()*15}while(Math.abs(z)<.6);CR_.push({x0:-24+r()*48,z,ph:r(),sp:1.25+r()*.2,s:.95+r()*.12})}}
const CIM=crowdGeo.map(g=>{const m=new THREE.InstancedMesh(g,crowdMat,NCR);m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;GD.add(m);return m});
const _cm=new THREE.Matrix4(),_cq=new THREE.Quaternion(),_cs=new THREE.Vector3(),_cp=new THREE.Vector3(),_cy=new THREE.Vector3(0,1,0);
const CR_DIR=-Math.PI/2;   // everyone walks toward -x
function crowdAt(t){const cnt=Array(NPH).fill(0);for(const c of CR_){let x=c.x0-t*c.sp;x=((x+24)%48+48)%48-24;const p=((t/1.05+c.ph)%1+1)%1;const k=Math.floor(p*NPH)%NPH;
  _cp.set(x,0,c.z);_cq.setFromAxisAngle(_cy,CR_DIR);_cs.setScalar(c.s);_cm.compose(_cp,_cq,_cs);CIM[k].setMatrixAt(cnt[k]++,_cm)}
  CIM.forEach((m,i)=>{m.count=cnt[i];m.instanceMatrix.needsUpdate=true})}
const DMIN=PERSON(GD,'eric','b','stand');DMIN.position.set(0,0,0);DMIN.rotation.y=CR_DIR;
// procedural walk for the real people (renderpeople rig)
function walkP(w,ph,amp=1){const s=Math.sin(ph*Math.PI*2),c=Math.cos(ph*Math.PI*2);
  for(const [sg,k,o] of [[1,'l',0],[-1,'r',Math.PI]]){const a=Math.sin(ph*Math.PI*2+o);const knee=Math.max(0,Math.sin(ph*Math.PI*2+o+2.0));
    P.aim(w,'upperleg_'+k,'lowerleg_'+k,[sg*.02,-1,.42*a*amp]);P.aim(w,'lowerleg_'+k,'foot_'+k,[sg*.02,-1,(.42*a-.75*knee)*amp]);
    P.aim(w,'upperarm_'+k,'lowerarm_'+k,LS(sg,[.12,-1,-.35*a*amp]));P.aim(w,'lowerarm_'+k,'hand_'+k,LS(sg,[.05,-1,.25-.3*a*amp]))}
  w.updateMatrixWorld(true);return .02*Math.abs(c)*amp}
