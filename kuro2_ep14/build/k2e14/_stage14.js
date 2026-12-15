/* ================= EP14 stages ================= */
// mixer helper: drive named clips of one gltf at explicit times
function MIX(gltf,root){const mx=new THREE.AnimationMixer(root);mx.A={};for(const c of gltf.animations){const a=mx.clipAction(c);a.setLoop(THREE.LoopRepeat);mx.A[c.name]=a}
  mx.at=(set)=>{for(const [n,a] of Object.entries(mx.A)){if(set[n]===undefined){a.stop();continue}a.play();a.paused=false;a.enabled=true;a.weight=1;const d=a.getClip().duration;a.time=set[n].loop?((set[n].t%d)+d)%d:Math.max(0,Math.min(d-1e-3,set[n].t))}mx.update(0)};return mx}
const SEATP=(w,seatY)=>{w.updateMatrixWorld(true);P.seat(w,seatY);w.updateMatrixWorld(true)};
function sitAt(w,t,seed,head,arms='table'){P.reset(w);P.POSES.sit(w);idle(w,t,seed,false);
  if(arms==='table'){for(const [s,k] of [[1,'l'],[-1,'r']]){P.aim(w,'upperarm_'+k,'lowerarm_'+k,LS(s,[.14,-1,.42]));P.aim(w,'lowerarm_'+k,'hand_'+k,LS(s,[-.45,-.05-(w.armDown||0),1]))}}
  w.updateMatrixWorld(true);P.seat(w,w.sy);if(head)P.aim(w,'neck','head',head);w.updateMatrixWorld(true)}
function standAt(w,t,seed,head){P.reset(w);P.POSES.stand(w);idle(w,t,seed,!head);if(head)P.aim(w,'neck','head',head);P.ground(w,w.gy||0);w.updateMatrixWorld(true)}
// people pool: [src,variant]
const LOOKS={HIM:['nathan','b'],HER:['sophia','a'],W1:['carla','b'],W2:['claudia','c'],W3:['sophia','c'],M1:['eric','c'],M2:['nathan','d'],M3:['eric','e'],X1:['carla','a'],X2:['claudia','a'],X3:['eric','a'],X4:['nathan','a']};
const mkP=(par,k,pose='stand')=>PERSON(par,LOOKS[k][0],LOOKS[k][1],pose);
// gold-ish 3D tag card with text (big readable label living in the scene)
function tagTex(txt,sub,bg='#111',fg='#fff',acc='#e6b84a'){return ctex(512,256,(g,w,h)=>{g.fillStyle=bg;rr(g,0,0,w,h,28);g.fill();g.strokeStyle=acc;g.lineWidth=10;rr(g,8,8,w-16,h-16,22);g.stroke();
  g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';kfont(g,900,sub?96:110);g.fillText(txt,w/2,sub?h*.42:h/2);if(sub){g.fillStyle=acc;kfont(g,700,40);g.fillText(sub,w/2,h*.78)}})}
function tag3(par,tex,w=.5,emi=1.2){const m=new THREE.Mesh(new THREE.PlaneGeometry(w,w/2),new THREE.MeshBasicMaterial({map:tex,toneMapped:false,transparent:true,side:THREE.DoubleSide,color:new THREE.Color(emi,emi,emi)}));par.add(m);m.visible=false;return m}

console.log('STAGE','/* ---------- C. cafe',performance.now()|0);
/* ---------- C. cafe (x=0): ka_cafe_interior + real people ---------- */
const GC=grp(0);
const mCafe=await L('x/ka_cafe_interior');const cafe=mCafe.scene;GC.add(cafe);
cafe.traverse(o=>{if(o.isMesh){o.material=o.material.clone();const n=o.material.name||'';if(o.name.startsWith('floor')){o.material.roughness=.35}}});
const TBL=[-.37,.63],CTY=.8;   // the couple's table (top at .8), chairs at x=-.95 (her) / .15 (him)
const HER=mkP(GC,'HER','sit');HER.position.set(-1.0,0,.63);HER.rotation.y=Math.PI/2;HER.sy=.47;HER.armDown=.32;
const HIM=mkP(GC,'HIM','sit');HIM.position.set(.2,0,.63);HIM.rotation.y=-Math.PI/2;HIM.sy=.47;
const mCup=await L('x/ka_coffee_cup_hero');
for(const [x,z] of [[-.62,.55],[-.1,.7]]){const o=put(GC,mCup,[0,0,0],0,1,'cup',false);fit(o,.11);o.position.set(x,CTY,z)}
const cafeL=[ptLight(GC,[-.4,2.4,.6],0xffc78a,5,6,true),ptLight(GC,[1.3,2.4,1.5],0xffc78a,3,6,false),ptLight(GC,[-2.2,2.4,1.6],0xffc78a,3,6,false)];
// balance scale on the table (p04)
const mScale=await L('x/ka_balance_scale');const SCALE=mScale.scene.clone(true);GC.add(SCALE);fit(SCALE,.42);SCALE.position.set(TBL[0],CTY,TBL[1]);SCALE.rotation.y=0;
const scMix=new THREE.AnimationMixer(SCALE);const scA={};for(const c of mScale.animations)scA[c.name]=scMix.clipAction(c);
const pans=[];SCALE.traverse(o=>{if(/pan/i.test(o.name)&&!o.isMesh)pans.push(o)});
const SC_L=tag3(GC,tagTex('얼굴','',  '#fbfaf6','#1a1a1a','#1f5fd6'),.16,1),SC_R=tag3(GC,tagTex('돈','',  '#fbfaf6','#1a1a1a','#1f5fd6'),.16,1);

/* POV hand + phone (her eyes) */
const SW_=600,SH_=1084;let scrDraw=()=>{};
const scrTex=ctex(SW_,SH_,(g,w,h,t)=>scrDraw(g,w,h,t||0));
const mHand=await L('x/sf_handphone');
const HAND=new THREE.Group();GC.add(HAND);
{const o=mHand.scene.clone(true);o.traverse(c=>{if(c.isMesh){if(c.name.includes('pCube19'))c.visible=false;
    else if(c.material.name==='aiStandardSurface2'){c.material=new THREE.MeshStandardMaterial({color:0xc99a80,roughness:.6})}else c.material=M(0x121316,.25,.5)}});
  const sp=new THREE.Mesh(new THREE.PlaneGeometry(5.36,9.68),new THREE.MeshBasicMaterial({map:scrTex,toneMapped:false,color:0xd8d8d8}));sp.position.set(2.236,17.11,1.42);sp.rotation.set(-Math.PI/2,0,0);sp.rotateY(Math.PI/2);sp.rotateZ(Math.PI);o.add(sp);
  const inner=new THREE.Group();inner.add(o);o.position.set(-2.24,-17.11,-1.42);inner.rotation.set(-Math.PI/2,0,0);const r2=new THREE.Group();r2.add(inner);r2.rotation.y=-Math.PI/2;r2.scale.setScalar(.0155);HAND.add(r2)}
const handL=ptLight(GC,[0,0,0],0xdfe8ff,.25,1.4,false);

console.log('STAGE','/* ---------- T. MVSEV',performance.now()|0);
/* ---------- T. MVSEVM KVRO, the user's grand rotunda (x=1000) ---------- */
const GT=grp(1000);
const mRot=await L('x/ka_hero_grand_rotunda');const ROT=mRot.scene;GT.add(ROT);
ROT.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true}});
const rotMix=MIX(mRot,ROT);const CAMLENS=ROT.getObjectByName('cam_lens');
const HALLY=3.0;
// hall: four people around the medallion, one gold 8천 tag that hops between them
const HALLP=['M1','X2','M3','W1'].map((k,i)=>{const w=mkP(GT,k);const a=i*Math.PI/2+Math.PI/4;w.position.set(Math.cos(a)*3.1,HALLY,Math.sin(a)*3.1+0);w.rotation.y=Math.atan2(-w.position.x,-w.position.z);w.gy=HALLY;return w});
const GOLD=tag3(GT,tagTex('8천','연봉','#1a1408','#ffe08a','#e6b84a'),.9,1.6);
// plaza at night: faceless crowd + the couple standing still
const NPH=12,CRC=0xd9d6cf;
const crowdGeo=[...Array(NPH)].map((_,i)=>bakeFig(CRC,f=>f.pose({walk:[i/NPH*1.05,1]})));
const crowdMat=new THREE.MeshStandardMaterial({color:0xcfccc4,roughness:.55});
const NCR=56;const CR_=[];{const r=rnd0(41);for(let i=0;i<NCR;i++){const dir=r()<.5?1:-1;const lane=r();const z=22.6+r()*1.9;CR_.push({x0:-8.5+r()*17,z,dir,ph:r(),sp:1.2+r()*.25,s:.95+r()*.12})}}
const CIM=crowdGeo.map(g=>{const m=new THREE.InstancedMesh(g,crowdMat,NCR);m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;GT.add(m);m.visible=false;return m});
const _cm=new THREE.Matrix4(),_cq=new THREE.Quaternion(),_cs=new THREE.Vector3(),_cp=new THREE.Vector3(),_cy=new THREE.Vector3(0,1,0);
const PLAZAY=.3;
function crowdAt(t,on){CIM.forEach(m=>m.visible=on);if(!on)return;const cnt=Array(NPH).fill(0);for(const c of CR_){let x=c.x0+c.dir*t*c.sp;x=((x+8.5)%17+17)%17-8.5;
  if(Math.abs(c.z-PZ_C[1])<1.3&&Math.abs(x-PZ_C[0])<1.4)continue;const p=((t/1.05+c.ph)%1+1)%1;const k=Math.floor(p*NPH)%NPH;
  _cp.set(x,PLAZAY,c.z);_cq.setFromAxisAngle(_cy,c.dir>0?Math.PI/2:-Math.PI/2);_cs.setScalar(c.s);_cm.compose(_cp,_cq,_cs);CIM[k].setMatrixAt(cnt[k]++,_cm)}
  CIM.forEach((m,i)=>{m.count=cnt[i];m.instanceMatrix.needsUpdate=true})}
const PZ_C=[0,23.5];
const PZ_HER=mkP(GT,'HER'),PZ_HIM=mkP(GT,'HIM');
// passers-by with better 'conditions' (real people walking past the couple)
const PASS=[['M2','연봉 1억'],['X3','키 187'],['W3','더 예쁨']].map(([k,l],i)=>{const w=mkP(GT,k);w.lab=l;w.i=i;return w});

console.log('STAGE','/* ---------- X. stock',performance.now()|0);
/* ---------- X. stock exchange (x=2000) ---------- */
const GX=grp(2000);
const mEx=await L('x/ka_set_exchange');const EXS=mEx.scene;GX.add(EXS);const exMix=MIX(mEx,EXS);
const EXF=1.8;
const EX_HER=mkP(GX,'HER'),EX_HIM=mkP(GX,'HIM');EX_HER.gy=EX_HIM.gy=EXF;
EX_HER.position.set(-.45,EXF,-18);EX_HER.rotation.y=Math.PI/2;EX_HIM.position.set(.45,EXF,-18);EX_HIM.rotation.y=-Math.PI/2;
const TICK=tag3(GX,ctex(1024,256,(g,w,h,t)=>{g.fillStyle='#050807';g.fillRect(0,0,w,h);g.strokeStyle='#1f8f4e';g.lineWidth=6;g.strokeRect(6,6,w-12,h-12);
  g.textBaseline='middle';kfont(g,900,104);g.textAlign='left';g.fillStyle='#ffffff';g.fillText('LOVE',40,h/2);g.fillStyle='#2bd46a';g.fillText('▲ 8,000',360,h/2);
  if(t>0){g.fillStyle='rgba(230,60,60,'+t+')';kfont(g,900,60);g.textAlign='right';g.fillText('체결',w-40,h/2)}}),2.4,1.5);
TICK.geometry=new THREE.PlaneGeometry(2.4,.6);

console.log('STAGE','/* ---------- S. rooft',performance.now()|0);
/* ---------- S. rooftop restaurant 'KURO 72', night (x=3000) ---------- */
const GS=grp(3000);
const mRs=await L('x/ka_set_restaurant');const RS=mRs.scene;GS.add(RS);const rsMix=MIX(mRs,RS);
const RT=[-13,-13];
GS.updateMatrixWorld(true);RS.traverse(o=>{if(o.isMesh&&/^ft_d\d/.test(o.parent?.name||'')){const b=new THREE.Box3().setFromObject(o),c=b.getCenter(new THREE.Vector3());if(Math.hypot(c.x-GS.position.x-RT[0],c.z-RT[1])<1.6)o.visible=false}});
{const T2=RS.getObjectByName('rs_t2');for(const g of T2.children.filter(o=>/^ft_ch\d/.test(o.name))){const seat=g.children.find(o=>/seat/.test(o.name));const c=new THREE.Box3().setFromObject(seat).getCenter(new THREE.Vector3());g.parent.worldToLocal(c);g.applyMatrix4(new THREE.Matrix4().makeTranslation(c.x,c.y,c.z).multiply(new THREE.Matrix4().makeRotationY(Math.PI)).multiply(new THREE.Matrix4().makeTranslation(-c.x,-c.y,-c.z)))}}
const RS_HER=mkP(GS,'HIM','sit');RS_HER.position.set(RT[0],0,RT[1]-.86);RS_HER.rotation.y=0;RS_HER.sy=.47;
const RS_M=['X1','W2','W3'].map(k=>{const w=mkP(GS,k,'sit');w.position.set(RT[0],0,RT[1]+.86);w.rotation.y=Math.PI;w.sy=.47;return w});
const rsL=ptLight(GS,[RT[0]+.3,1.9,RT[1]],0xffb877,2.6,5,true);

console.log('STAGE','/* ---------- W. weddi',performance.now()|0);
/* ---------- W. wedding hall (x=4000) ---------- */
const GW=grp(4000);
const mWd=await L('x/ka_set_wedding');const WD=mWd.scene;GW.add(WD);const wdMix=MIX(mWd,WD);
const STG=.6,WZ=-32.6;
const WD_G=['HIM','M1','M2','M3'].map(k=>{const w=mkP(GW,k);w.position.set(.55,STG,WZ);w.rotation.y=-Math.PI/2;w.gy=STG;return w});
const WD_B=['HER','W1','W2','W3'].map(k=>{const w=mkP(GW,k);w.position.set(-.55,STG,WZ);w.rotation.y=Math.PI/2;w.gy=STG;return w});
const wdL=ptLight(GW,[0,4.2,WZ+2.5],0xfff1dc,6,12,true);
console.log('STAGE','// p03: the two reason',performance.now()|0);
// p03: the two reasons as tags over him
const CTAG=[tag3(GC,tagTex('웃는 얼굴','','#fbfaf6','#1a1a1a','#1f5fd6'),.34,1),tag3(GC,tagTex('좋은 차','','#fbfaf6','#1a1a1a','#1f5fd6'),.34,1)];
const GOLDS=[0,1,2,3].map(()=>tag3(GT,GOLD.material.map,.9,1.6));
ptLight(GT,[0,9,0],0xfff0d8,40,26,false);ptLight(GT,[0,HALLY+2.5,5],0xffe6c0,8,12,false);
function walkP(w,ph,amp=1){const s=Math.sin(ph*Math.PI*2),c=Math.cos(ph*Math.PI*2);
  for(const [sg,k,o] of [[1,'l',0],[-1,'r',Math.PI]]){const a=Math.sin(ph*Math.PI*2+o);const knee=Math.max(0,Math.sin(ph*Math.PI*2+o+2.0));
    P.aim(w,'upperleg_'+k,'lowerleg_'+k,[sg*.02,-1,.42*a*amp]);P.aim(w,'lowerleg_'+k,'foot_'+k,[sg*.02,-1,(.42*a-.75*knee)*amp]);
    P.aim(w,'upperarm_'+k,'lowerarm_'+k,LS(sg,[.12,-1,-.35*a*amp]));P.aim(w,'lowerarm_'+k,'hand_'+k,LS(sg,[.05,-1,.25-.3*a*amp]))}
  w.updateMatrixWorld(true);return .02*Math.abs(c)*amp}
