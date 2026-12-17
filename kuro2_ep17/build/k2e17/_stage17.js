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

console.log('STAGE','sky',performance.now()|0);
/* ---------- sky + environment maps ---------- */
const {Sky}=await import('three/addons/objects/Sky.js');
const SKY=new Sky();SKY.scale.setScalar(9000);S.add(SKY);
const skyU=SKY.material.uniforms;
function skySet(elev,az,turb=6,ray=1.6){skyU.turbidity.value=turb;skyU.rayleigh.value=ray;skyU.mieCoefficient.value=.004;skyU.mieDirectionalG.value=.82;
  skyU.sunPosition.value.setFromSphericalCoords(1,THREE.MathUtils.degToRad(90-elev),THREE.MathUtils.degToRad(az))}
{const sc=new THREE.Scene();const s2=new Sky();s2.scale.setScalar(1000);sc.add(s2);const u2=s2.material.uniforms;
  const mk=(e,a,tb,ry)=>{u2.turbidity.value=tb;u2.rayleigh.value=ry;u2.mieCoefficient.value=.004;u2.mieDirectionalG.value=.82;u2.sunPosition.value.setFromSphericalCoords(1,THREE.MathUtils.degToRad(90-e),THREE.MathUtils.degToRad(a));return pm.fromScene(sc).texture};
  ENV.day=mk(38,160,6,1.6);ENV.dusk=mk(3,250,9,2.6)}
// night sky: gradient dome + stars
const NIGHT=new THREE.Group();S.add(NIGHT);NIGHT.visible=false;
{const g=ctex(16,512,(c,w,h)=>{const gr=c.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#02040b');gr.addColorStop(.42,'#08102a');gr.addColorStop(.5,'#2a2440');gr.addColorStop(.56,'#0a0c18');gr.addColorStop(1,'#050608');c.fillStyle=gr;c.fillRect(0,0,w,h)});
  const dome=new THREE.Mesh(new THREE.SphereGeometry(8000,32,16),new THREE.MeshBasicMaterial({map:g,side:THREE.BackSide,fog:false,depthWrite:false}));NIGHT.add(dome);
  const r=rnd0(77),pp=[];for(let i=0;i<2600;i++){const th=r()*Math.PI*2,ph=Math.acos(1-r()*.95);pp.push(7000*Math.sin(ph)*Math.cos(th),7000*Math.cos(ph),7000*Math.sin(ph)*Math.sin(th))}
  const sg=new THREE.BufferGeometry();sg.setAttribute('position',new THREE.Float32BufferAttribute(pp,3));NIGHT.add(new THREE.Points(sg,new THREE.PointsMaterial({color:0xffffff,size:2.2,sizeAttenuation:false,fog:false,transparent:true,opacity:.85})))}
// soft clouds (billboard sprites) high above the towers
const CLOUDS=new THREE.Group();S.add(CLOUDS);
{const ct=ctex(256,256,(g,w,h)=>{const r=rnd0(5);for(let i=0;i<26;i++){const x=w*(.2+r()*.6),y=h*(.35+r()*.3),rad=w*(.1+r()*.16);const gr=g.createRadialGradient(x,y,0,x,y,rad);gr.addColorStop(0,'rgba(255,255,255,.55)');gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(0,0,w,h)}});
  const r=rnd0(9);for(let i=0;i<46;i++){const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:ct,transparent:true,depthWrite:false,fog:false,opacity:.9}));const s=260+r()*380;sp.scale.set(s,s*.45,1);sp.position.set(-1400+r()*2800,330+r()*260,-1600+r()*2400);CLOUDS.add(sp)}}

console.log('STAGE','world',performance.now()|0);
/* ---------- K. Seongsu riverside world (x=0). +z = river, -z = towers ---------- */
const GSK=grp(0);
const NIGHTMATS=[];   // materials whose emissive turns on at night
// window textures: [base, lit-at-night]
function winTex(cols,rows,glass,band,frame,litP=.55,seed=1){const r=rnd0(seed);const L=[];for(let i=0;i<cols*rows;i++)L.push(r()<litP?.55+r()*.45:0);
  const base=ctex(256,256,(g,w,h)=>{const cw=w/cols,rh=h/rows;g.fillStyle=frame;g.fillRect(0,0,w,h);for(let y=0;y<rows;y++)for(let x=0;x<cols;x++){const gr=g.createLinearGradient(0,y*rh,0,(y+1)*rh);gr.addColorStop(0,glass[0]);gr.addColorStop(1,glass[1]);g.fillStyle=gr;g.fillRect(x*cw+2,y*rh+2,cw-4,rh*(1-band)-2)}});
  const lit=ctex(256,256,(g,w,h)=>{const cw=w/cols,rh=h/rows;g.fillStyle='#000';g.fillRect(0,0,w,h);for(let y=0;y<rows;y++)for(let x=0;x<cols;x++){const v=L[y*cols+x];if(v){g.fillStyle=`rgba(255,${190+40*v|0},${120+60*v|0},${v})`;g.fillRect(x*cw+3,y*rh+3,cw-6,rh*(1-band)-4)}}});
  for(const t of [base,lit]){t.wrapS=t.wrapT=THREE.RepeatWrapping}return [base,lit]}
function glassMat(tx,rx,ry,col,metal=.55,rough=.14){const [b,l]=tx.map(t=>{const c=t.clone();c.needsUpdate=true;c.repeat.set(rx,ry);c.wrapS=c.wrapT=THREE.RepeatWrapping;return c});
  const m=new THREE.MeshStandardMaterial({map:b,emissiveMap:l,emissive:0xffe0b0,emissiveIntensity:0,color:col,metalness:metal,roughness:rough});NIGHTMATS.push(m);return m}
const TX_TRI=winTex(2,1,['#6f8fa8','#3f5b74'],.3,'#f3f4f2',.5,3);
const TX_GF=winTex(3,1,['#7d97a6','#4a6170'],.08,'#d9dde0',.5,4);
const TX_AC=winTex(2,1,['#5f7486','#33475a'],.12,'#b9c0c6',.45,5);
const TX_CITY=winTex(6,10,['#59636c','#3c454e'],.28,'#d6d2c8',.35,6);
const TX_APT=winTex(8,15,['#5a6670','#3f4952'],.35,'#eeeae2',.42,7);
const WHITE_=M(0xf1f0ea,.5),CONC=M(0xc9c6bd,.8);
// PBR ground textures (Sketchfab, CC-BY; see caption credits)
const _TL=new THREE.TextureLoader();
async function pbrT(n){const ts=await Promise.all(['c','r','n'].map(k=>_TL.loadAsync(`k2e17/tex/${n}_${k}.jpg`)));ts[0].colorSpace=THREE.SRGBColorSpace;for(const t of ts){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=16}return {c:ts[0],r:ts[1],n:ts[2]}}
function pbrM(T,w,h,tile,o={}){const cl=t=>{const x=t.clone();x.repeat.set(w/tile,h/tile);x.needsUpdate=true;return x};const ns=o.ns??.7;const m=new THREE.MeshStandardMaterial({map:cl(T.c),roughnessMap:cl(T.r),normalMap:cl(T.n),normalScale:new THREE.Vector2(ns,ns),roughness:o.rough??1,metalness:0});if(o.tint)m.color.setRGB(...o.tint);return m}
const [TX_WET,TX_XPW,TX_SW,TX_PLZ,TX_PTH,TX_GRS,TX_CON]=await Promise.all(['asph_wet','asph05','tile3','tile4','pave','grass02','conc01'].map(pbrT));
// ground, river, banks
const GROUNDM=pbrM(TX_CON,9000,3100,6,{tint:[.62,.63,.6]});
{const g=new THREE.Mesh(new THREE.PlaneGeometry(9000,3100),GROUNDM);g.rotation.x=-Math.PI/2;g.position.set(0,-.4,78-1550);g.receiveShadow=true;GSK.add(g)}
const WATER=new THREE.MeshStandardMaterial({color:0x2d4a5a,roughness:.07,metalness:.9});
{const nt=ctex(512,512,(g,w,h)=>{const id=g.createImageData(w,h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const a=Math.sin(x*.09+Math.sin(y*.05)*2)*.5+Math.sin(y*.13+x*.02)*.5;const i=(y*w+x)*4;id.data[i]=128+a*30;id.data[i+1]=128+Math.cos(y*.11+x*.03)*30;id.data[i+2]=255;id.data[i+3]=255}g.putImageData(id,0,0)});
  nt.colorSpace=THREE.NoColorSpace;nt.wrapS=nt.wrapT=THREE.RepeatWrapping;nt.repeat.set(140,50);WATER.roughness=.16;
  const w=new THREE.Mesh(new THREE.PlaneGeometry(9000,3000),WATER);w.rotation.x=-Math.PI/2;w.position.set(0,-1.6,78+1500);GSK.add(w);
  box(9000,2.2,1.2,CONC,[0,-.5,77.6],GSK);box(9000,.9,.4,CONC,[0,.45,73],GSK)}
// expressway (z 54..72) + river path
const ASPH=M(0x3a3c3f,.9);
{const lane=ctex(256,256,(g,w,h)=>{g.fillStyle='#3b3d40';g.fillRect(0,0,w,h);const r=rnd0(2);for(let i=0;i<900;i++){g.fillStyle=`rgba(${r()<.5?0:255},${r()<.5?0:255},${r()<.5?0:255},.05)`;g.fillRect(r()*w,r()*h,2,2)}});lane.wrapS=lane.wrapT=THREE.RepeatWrapping;lane.repeat.set(400,2);
  const m=pbrM(TX_XPW,9000,18,3,{tint:[.78,.78,.8],ns:.6});const p=new THREE.Mesh(new THREE.PlaneGeometry(9000,18),m);p.rotation.x=-Math.PI/2;p.position.set(0,.05,63);p.receiveShadow=true;GSK.add(p);
  const dash=new THREE.InstancedMesh(new THREE.BoxGeometry(4,.02,.18),M(0xf2f2ee,.6),900);let n=0;for(const z of [57.5,60.8,66.7,69.9])for(let x=-1800;x<1800&&n<900;x+=16){_m4.makeTranslation(x,.09,z);dash.setMatrixAt(n++,_m4)}dash.count=n;GSK.add(dash);
  box(9000,.06,.25,M(0xe8c440,.6),[0,.09,63.8],GSK);box(9000,.06,.25,M(0xe8c440,.6),[0,.09,64.2],GSK);box(9000,.8,.5,CONC,[0,.4,54],GSK)}
// park strip (z 18..53): grass + path
const GRASS=new THREE.MeshStandardMaterial({color:0x5e7b3e,roughness:.95});
{const gt=ctex(256,256,(g,w,h)=>{g.fillStyle='#6a8a46';g.fillRect(0,0,w,h);const r=rnd0(3);for(let i=0;i<3000;i++){g.fillStyle=`rgba(${30+r()*60|0},${70+r()*60|0},${20+r()*30|0},.35)`;g.fillRect(r()*w,r()*h,2,3)}});GRASS.copy(pbrM(TX_GRS,9000,35,3,{tint:[.8,.85,.8],ns:.6}));
  const p=new THREE.Mesh(new THREE.PlaneGeometry(9000,35),GRASS);p.rotation.x=-Math.PI/2;p.position.set(0,.03,35.5);p.receiveShadow=true;GSK.add(p);
  const pth=new THREE.Mesh(new THREE.PlaneGeometry(9000,4),pbrM(TX_PTH,9000,4,1.6,{tint:[1.05,1,.95],ns:.8}));pth.rotation.x=-Math.PI/2;pth.position.set(0,.07,31);pth.receiveShadow=true;GSK.add(pth)}
// local street (z 0..14), sidewalks, crosswalk at x=0
const paveTex=(rx,ry)=>{const t=ctex(512,512,(g,w,h)=>{g.fillStyle='#b9b5ad';g.fillRect(0,0,w,h);const r=rnd0(8);for(let y=0;y<4;y++)for(let x=0;x<4;x++){const v=176+r()*18|0;g.fillStyle=`rgb(${v},${v-3},${v-8})`;g.fillRect(x*128+(y%2)*64+2,y*128+2,124,124)}
  for(let i=0;i<2500;i++){g.fillStyle=`rgba(0,0,0,${r()*.06})`;g.fillRect(r()*w,r()*h,2,2)}});t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);return new THREE.MeshStandardMaterial({map:t,roughness:.85})};
const PAVE=paveTex(2200,1.5);
{const r=new THREE.Mesh(new THREE.PlaneGeometry(9000,14),pbrM(TX_WET,9000,14,3.5,{tint:[.95,1,1.1],ns:.9,rough:.6}));r.rotation.x=-Math.PI/2;r.position.set(0,-.13,7);r.receiveShadow=true;GSK.add(r);
  for(const z of [7-.15,7+.15])box(9000,.02,.15,M(0xe8c440,.6),[0,-.11,z],GSK);
  const dsh=new THREE.InstancedMesh(new THREE.BoxGeometry(3,.02,.15),M(0xf0f0ec,.6),800);let n=0;for(const z of [3.5,10.5])for(let x=-1500;x<1500;x+=9){if(Math.abs(x)<8)continue;_m4.makeTranslation(x,-.11,z);dsh.setMatrixAt(n++,_m4)}dsh.count=n;GSK.add(dsh);
  const zebra=new THREE.InstancedMesh(new THREE.BoxGeometry(.55,.025,5.2),M(0xf4f4f0,.5),30);n=0;for(let z=.8;z<13.6;z+=1.0){_m4.makeRotationY(Math.PI/2).setPosition(0,-.105,z);zebra.setMatrixAt(n++,_m4)}zebra.count=n;zebra.receiveShadow=true;GSK.add(zebra);
  for(const x of [-3.4,3.4])box(.35,.02,14,M(0xf4f4f0,.5),[x,-.105,7],GSK);
  const sw1=new THREE.Mesh(new THREE.BoxGeometry(9000,.15,6.2),pbrM(TX_SW,9000,6.2,2,{tint:[1.75,1.72,1.66],ns:.8}));sw1.position.set(0,-.075,-3.1);sw1.receiveShadow=true;GSK.add(sw1);
  const sw2=new THREE.Mesh(new THREE.BoxGeometry(9000,.15,4.2),pbrM(TX_SW,9000,4.2,2,{tint:[1.75,1.72,1.66],ns:.8}));sw2.position.set(0,-.075,16.1);sw2.receiveShadow=true;GSK.add(sw2);
  box(9000,.17,.25,M(0xbdbab2,.7),[0,-.07,.05],GSK);box(9000,.17,.25,M(0xbdbab2,.7),[0,-.07,13.95],GSK)}
// plaza (z -6..-47) in front of the podium building
{const t=pbrM(TX_PLZ,130,42,3.2,{tint:[1.95,1.92,1.85],ns:.8});const p=new THREE.Mesh(new THREE.PlaneGeometry(130,42),t);p.rotation.x=-Math.PI/2;p.position.set(0,.012,-27);p.receiveShadow=true;GSK.add(p)}
// podium building with the vertical LED screen
const POD={x0:-48,x1:48,z0:-75,z1:-48,h:24};
{const w=POD.x1-POD.x0,d=POD.z1-POD.z0;const body=box(w,POD.h,d,M(0xa9a59c,.8),[0,POD.h/2,(POD.z0+POD.z1)/2],GSK);
  const gl_=glassMat(TX_CITY,24,1,0x8aa0b0,.5,.12);box(w-1,5,.4,gl_,[0,2.6,POD.z1+.1],GSK);
  for(let i=0;i<4;i++){box(w-6,2.2,.3,M(0x34404a,.2,.6),[-3,7.5+i*4.2,POD.z1+.12],GSK);box(w,.5,.9,M(0x8f8b83,.7),[0,6+i*4.2,POD.z1+.3],GSK)}
  box(w+1,1.2,d+1,M(0xbab6ab,.7),[0,POD.h+.6,(POD.z0+POD.z1)/2],GSK)}
const BB={x:20,y:15.2,z:POD.z1+.9,w:9.6,h:12.16};
const camusImg=await loadImg('k2e17/schopenhauer.jpg');
let bbMode=0,bbT=0;   // 0 ad, 1 camus ; bbT = seconds since switch
const bbTex=ctex(400,507,(g,w,h)=>{
  if(bbMode===0){const k=(bbT%4)/4;const gr=g.createLinearGradient(0,0,w,h);gr.addColorStop(0,'#ff4d6d');gr.addColorStop(.5,'#ffb347');gr.addColorStop(1,'#2f7bff');g.fillStyle=gr;g.fillRect(0,0,w,h);
    g.save();g.globalAlpha=.25;g.fillStyle='#fff';for(let i=0;i<6;i++){g.beginPath();g.arc(w*((i*.37+k)%1),h*(.2+i*.13),40+i*12,0,7);g.fill()}g.restore();
    g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';kfont(g,900,64);g.fillText('SEONGSU',w/2,h*.36);kfont(g,900,92);g.fillText('POP-UP',w/2,h*.5);kfont(g,700,34);g.fillText('12.20 OPEN',w/2,h*.66);
    g.fillStyle='rgba(255,255,255,.85)';g.fillRect(w*.2,h*.78,w*.6*((bbT*.7)%1),6)}
  else{g.fillStyle='#000';g.fillRect(0,0,w,h);const a=c01(bbT/.25);g.globalAlpha=a;g.drawImage(camusImg,0,0,w,h);g.globalAlpha=1;
    if(bbT<.25){g.fillStyle=`rgba(255,255,255,${(.25-bbT)*2})`;for(let y=0;y<h;y+=6)if(((y/6)+(bbT*60|0))%3===0)g.fillRect(0,y,w,3)}}
  // LED pixel grid
  g.fillStyle='rgba(0,0,0,.42)';for(let x=0;x<w;x+=4)g.fillRect(x,0,1.3,h);for(let y=0;y<h;y+=4)g.fillRect(0,y,w,1.3)});
bbTex.anisotropy=16;
const BBM=new THREE.MeshBasicMaterial({map:bbTex,toneMapped:false,color:new THREE.Color(1.05,1.05,1.05)});
{box(BB.w+.7,BB.h+.7,.6,M(0x15171a,.4,.6),[BB.x,BB.y,BB.z-.35],GSK);const s=new THREE.Mesh(new THREE.PlaneGeometry(BB.w,BB.h),BBM);s.position.set(BB.x,BB.y,BB.z+.01);GSK.add(s);
  box(.5,BB.y-BB.h/2,.5,M(0x22252a,.5,.5),[BB.x,(BB.y-BB.h/2)/2,BB.z-.6],GSK)}
// procedural towers ----------------------------------------------------------
const TOWERS={};
// Trimage-like: 4 elliptical blue-glass towers with white floor bands
TOWERS.tri=[[-250,-72,150],[-214,-104,162],[-178,-70,156],[-142,-102,166]].map(([x,z,h],i)=>{const g=new THREE.Group();g.position.set(x,0,z);GSK.add(g);
  const geo=new THREE.CylinderGeometry(1,1,h,56,1,true);geo.translate(0,h/2,0);geo.scale(16,1,10.5);
  const m=new THREE.Mesh(geo,glassMat(TX_TRI,28,h/3.3,0xbfd3e6,.5,.1));m.castShadow=m.receiveShadow=true;g.add(m);
  const cap=new THREE.Mesh(new THREE.CylinderGeometry(1,1,1,56),WHITE_);cap.scale.set(16.6,5,11.1);cap.position.y=h+2.5;cap.castShadow=true;g.add(cap);
  const crown=new THREE.Mesh(new THREE.CylinderGeometry(1,1,1,56,1,true),new THREE.MeshStandardMaterial({color:0xffffff,roughness:.4,side:THREE.DoubleSide}));crown.scale.set(14,7,9);crown.position.y=h+8;g.add(crown);
  const base=new THREE.Mesh(new THREE.CylinderGeometry(1,1,1,56),M(0xd8d6cf,.6));base.scale.set(17.5,7,12);base.position.y=3.5;g.add(base);return {g,h,x,z,top:h+11.5}});
// Galleria-Foret-like: two towers of stacked wavy white slabs around a glass core
TOWERS.gf=[[-82,-150,172,0],[-24,-172,166,1.3]].map(([x,z,h,ph])=>{const g=new THREE.Group();g.position.set(x,0,z);GSK.add(g);const FL=45,fh=h/FL;const gs=[];
  for(let i=0;i<FL;i++){const sh=new THREE.Shape();const N=96;for(let k=0;k<=N;k++){const a=k/N*Math.PI*2;const c=Math.cos(a),s=Math.sin(a);
      const rx=21,rz=12.5,se=2/3.2;const bx=Math.sign(c)*Math.pow(Math.abs(c),se)*rx,bz=Math.sign(s)*Math.pow(Math.abs(s),se)*rz;const wv=1+.06*Math.sin(a*7+i*.42+ph)+.03*Math.sin(a*13-i*.3);
      k?sh.lineTo(bx*wv,bz*wv):sh.moveTo(bx*wv,bz*wv)}
    const eg=new THREE.ExtrudeGeometry(sh,{depth:.55,bevelEnabled:false,curveSegments:1});eg.rotateX(-Math.PI/2);eg.translate(0,i*fh+fh,0);for(const k of Object.keys(eg.attributes))if(!['position','normal'].includes(k))eg.deleteAttribute(k);gs.push(eg.toNonIndexed?eg.toNonIndexed():eg)}
  const slabs=new THREE.Mesh(BGU.mergeGeometries(gs),new THREE.MeshStandardMaterial({color:0xf4f3ee,roughness:.45}));slabs.castShadow=slabs.receiveShadow=true;g.add(slabs);
  const cg=new THREE.CylinderGeometry(1,1,h,48,1,true);cg.translate(0,h/2,0);cg.scale(19,1,11);const core=new THREE.Mesh(cg,glassMat(TX_GF,34,FL,0xcad7df,.5,.1));core.receiveShadow=true;g.add(core);
  const roof=new THREE.Mesh(new THREE.CylinderGeometry(1,1,1,48),M(0xe8e6df,.6));roof.scale.set(17,6,10);roof.position.y=h+3.5;g.add(roof);return {g,h,x,z,top:h+7}});
// Acro-like: two tall square towers, white vertical fins, bands every 4 floors, open crown frame
TOWERS.ac=[[52,-178,200],[104,-158,192]].map(([x,z,h])=>{const g=new THREE.Group();g.position.set(x,0,z);GSK.add(g);const W_=30,D_=24;
  const core=new THREE.Mesh(new THREE.BoxGeometry(W_,h,D_),glassMat(TX_AC,1,1,0xb7c6d2,.55,.1));core.position.y=h/2;core.castShadow=core.receiveShadow=true;
  {const mat=core.material;const mats=[0,1,2,3,4,5].map(i=>{const mm=mat.clone();const rx=(i<2?D_:W_)/3;mm.map=mat.map.clone();mm.map.repeat.set(rx,h/4.1);mm.map.needsUpdate=true;mm.emissiveMap=mat.emissiveMap.clone();mm.emissiveMap.repeat.set(rx,h/4.1);mm.emissiveMap.needsUpdate=true;NIGHTMATS.push(mm);return mm});core.material=mats}
  g.add(core);const fins=new THREE.InstancedMesh(new THREE.BoxGeometry(.7,h-4,1.3),WHITE_,200);let n=0;
  for(let x2=-W_/2;x2<=W_/2+.01;x2+=3){for(const zz of [-D_/2-.5,D_/2+.5]){_m4.makeTranslation(x2,h/2-2,zz);fins.setMatrixAt(n++,_m4)}}
  for(let z2=-D_/2+3;z2<=D_/2-3+.01;z2+=3){for(const xx of [-W_/2-.5,W_/2+.5]){_m4.makeRotationY(Math.PI/2).setPosition(xx,h/2-2,z2);fins.setMatrixAt(n++,_m4)}}fins.count=n;fins.castShadow=true;g.add(fins);
  const bands=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),WHITE_,200);n=0;for(let y=16.4;y<h-6;y+=16.4){for(const [sx,sz,px,pz] of [[W_+3,1.4,0,-D_/2-.7],[W_+3,1.4,0,D_/2+.7],[1.4,D_+3,-W_/2-.7,0],[1.4,D_+3,W_/2+.7,0]]){_m4.makeScale(sx,1.1,sz).setPosition(px,y,pz);bands.setMatrixAt(n++,_m4)}}
  for(const [sx,sy,sz,px,py,pz] of [[2,16,2,-W_/2,h+6,-D_/2],[2,16,2,W_/2,h+6,-D_/2],[2,16,2,-W_/2,h+6,D_/2],[2,16,2,W_/2,h+6,D_/2],[W_+2,2,2,0,h+14,-D_/2],[W_+2,2,2,0,h+14,D_/2],[2,2,D_+2,-W_/2,h+14,0],[2,2,D_+2,W_/2,h+14,0],[W_+3,1.5,D_+3,0,h,0]]){_m4.makeScale(sx,sy,sz).setPosition(px,py,pz);bands.setMatrixAt(n++,_m4)}
  bands.count=n;bands.castShadow=true;g.add(bands);return {g,h,x,z,top:h+15}});
// background city: instanced boxes (offices + apartment slabs) and far hills
{const r=rnd0(21);const off=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),glassMat(TX_CITY,1,1,0xffffff,.2,.5),900),apt=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),glassMat(TX_APT,1,1,0xffffff,.05,.7),900);let no=0,na=0;
  const free=(x,z,s)=>{for(const T of [...TOWERS.tri,...TOWERS.gf,...TOWERS.ac])if(Math.hypot(T.x-x,T.z-z)<s+32)return false;if(x>POD.x0-10&&x<POD.x1+10&&z>-95)return false;return true};
  for(let i=0;i<2600&&(no<900||na<900);i++){const x=-1700+r()*3400,z=-60-Math.pow(r(),.8)*2100;if(z>-95&&Math.abs(x)<420)continue;if(z>-40)continue;
    const isA=r()<.55;const w=isA?50+r()*25:16+r()*26,d=isA?13+r()*4:16+r()*22,h=isA?45+r()*45:18+r()*60*(1-Math.min(1,Math.abs(z)/2600));if(!free(x,z,Math.max(w,d)/2))continue;
    _q4.setFromAxisAngle(_Y,(r()-.5)*.3);_s4.set(w,h,d);_p4.set(x,h/2,z);_m4.compose(_p4,_q4,_s4);if(isA&&na<900)apt.setMatrixAt(na++,_m4);else if(no<900)off.setMatrixAt(no++,_m4)}
  off.count=no;apt.count=na;for(const m of [off,apt]){m.castShadow=m.receiveShadow=true;GSK.add(m)}
  const hill=M(0x55665a,1);for(let i=0;i<9;i++){const m=new THREE.Mesh(new THREE.SphereGeometry(1,24,12),hill);m.scale.set(500+r()*500,160+r()*180,300);m.position.set(-2600+i*650+r()*200,-30,-2700-r()*300);GSK.add(m)}}
// trees, lamps, benches, signals, cafe
const mGink=await L('x/ka_ginkgo_tree'),mLamp=await L('x/ka_street_lamp'),mBench=await L('x/ka_park_bench'),mTL=await L('x/ka_traffic_light'),mPed=await L('x/ka_ped_signal');
const TREES=INST(mGink,260,GSK,true);{const r=rnd0(31);TREES.begin();
  for(let x=-600;x<600;x+=14+r()*8){TREES.add(x,0,22+r()*5,r()*6,.8+r()*.4);TREES.add(x+5,0,40+r()*10,r()*6,.8+r()*.5)}
  for(let x=-300;x<300;x+=12){if(Math.abs(x)<7)continue;const _s=.75+r()*.15;if(x<-45||x>65)TREES.add(x,0,-1.2,r()*6,_s);TREES.add(x+3,0,17.2,r()*6,.75+r()*.15)}
  for(const [x,z] of [[-34,-12],[-34,-32],[34,-12],[34,-32],[-12,-40],[12,-40],[44,-22],[-44,-22]])TREES.add(x,0,z,r()*6,.9);TREES.end()}
const LAMPS=INST(mLamp,120,GSK,false);LAMPS.begin();for(let x=-300;x<300;x+=22){LAMPS.add(x+11,0,-.6,Math.PI);LAMPS.add(x,0,14.6,0)}LAMPS.end();
const BENCH=INST(mBench,20,GSK,true);BENCH.begin();for(const [x,z,ry] of [[-30,-20,Math.PI/2],[30,-20,-Math.PI/2],[-30,-28,Math.PI/2],[30,-28,-Math.PI/2],[-8,-40,0],[8,-40,0],[-50,31,0],[-30,31,0],[20,31,0],[40,31,0]])BENCH.add(x,0,z,ry);BENCH.end();
{for(const [x,z,ry] of [[4.2,-.4,Math.PI],[-4.2,14.4,0]]){const o=mTL.scene.clone(true);o.position.set(x,0,z);o.rotation.y=ry;GSK.add(o)}
  for(const [x,z,ry] of [[-3.6,-.8,0],[3.6,14.8,Math.PI]]){const o=mPed.scene.clone(true);fit(o,3);o.position.set(x,0,z);o.rotation.y=ry;GSK.add(o)}}
const mCafe=await L('x/ka_cafe');const CAFE=mCafe.scene;GSK.add(CAFE);CAFE.position.set(-24,0,-21);
const cafeMix=MIX(mCafe,CAFE);cafeMix.at({open:{t:5}});
GSK.updateMatrixWorld(true);
const BIS=new THREE.Vector3(-1.75,0,4.39).add(CAFE.position);   // bistro table centre
let BIS_Y=.76;{const h=hitDown([CAFE],BIS.x,BIS.z,3);if(h)BIS_Y=h.point.y}
console.log('BIS_Y',BIS_Y.toFixed(3));
// vehicles ------------------------------------------------------------------
const LUX={modely:4.75,cyber:5.7,m4:4.8,m3:4.85,rolls:5.3,lambo:4.95,g63:4.9,porsche:4.6};const LUXF={};
async function luxLoad(n,len){const g=await L('x/lux_'+n);const r=g.scene;r.updateMatrixWorld(true);let b=new THREE.Box3().setFromObject(r),sz=b.getSize(new THREE.Vector3());
  if(sz.x>sz.z){r.rotation.y=Math.PI/2;r.updateMatrixWorld(true);b=new THREE.Box3().setFromObject(r);sz=b.getSize(new THREE.Vector3())}
  if(LUXF[n])r.rotation.y+=Math.PI;r.scale.multiplyScalar(len/sz.z);r.updateMatrixWorld(true);b=new THREE.Box3().setFromObject(r);const c=b.getCenter(new THREE.Vector3());r.position.x-=c.x;r.position.z-=c.z;r.position.y-=b.min.y;r.updateMatrixWorld(true);return g}
const VEH={};for(const [n,len] of Object.entries(LUX))VEH[n]=INST(await luxLoad(n,len),40,GSK);
const KINDS=Object.keys(LUX);
const XPW=[];{const r=rnd0(61);const kinds=KINDS;
  for(const [z,dir] of [[56,-1],[59.2,-1],[62.4,-1],[65.8,1],[69,1],[72,1]])for(let i=0;i<7;i++)XPW.push({z,dir,x0:-700+i*200+r()*120,v:19+r()*6,k:kinds[(r()*kinds.length)|0]})}
const LOC=[];{const r=rnd0(62);const kinds=KINDS;
  for(const [z,dir] of [[1.9,-1],[5.2,-1],[8.8,1],[12.1,1]])for(let i=0;i<7;i++)LOC.push({z,dir,x0:-180+i*55+r()*20,v:9+r()*3,k:kinds[(r()*kinds.length)|0],q:i})}
const wrap=(x,a,b)=>{const L_=b-a;return ((x-a)%L_+L_)%L_+a};
function trafficAt(wt,stopped){for(const v of Object.values(VEH))v.begin();
  for(const c of XPW){const x=wrap(c.x0+c.dir*c.v*wt,-750,750);VEH[c.k].add(x,0,c.z,c.dir>0?Math.PI/2:-Math.PI/2)}
  for(const c of LOC){let x;if(stopped){const per=Object.fromEntries(KINDS.map(k=>[k,LUX[k]+1.3]));const lanes=LOC.filter(o=>o.z===c.z);const j=lanes.indexOf(c);let off=0;for(let i=0;i<j;i++)off+=per[lanes[i].k];x=c.dir>0?-(4.8+off+per[c.k]/2):(4.8+off+per[c.k]/2);x+=c.dir*Math.sin(wt*.7+j)*.03}
    else x=wrap(c.x0+c.dir*c.v*wt,-200,200);VEH[c.k].add(x,-.13,c.z,c.dir>0?Math.PI/2:-Math.PI/2)}
  for(const v of Object.values(VEH))v.end()}
// faceless crowd (baked mannequins, instanced per walk phase, coloured per person)
const NPH=12;
const crowdGeo=[...Array(NPH)].map((_,i)=>bakeFig(0xffffff,f=>f.pose({walk:[i/NPH*1.05,1]})));
const crowdMat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.6});
const NCR=420;const CIM=crowdGeo.map(g=>{const m=new THREE.InstancedMesh(g,crowdMat,NCR);m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;m.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(NCR*3),3);GSK.add(m);return m});
const CPAL=[0x2a2d33,0x3b3f47,0xd9d3c7,0x8a7a66,0x1f2a3a,0x6b6e74,0xb7b1a5,0x5a4636,0xe9e6df,0x30373f,0x7d8a96,0x9c3b3b].map(c=>new THREE.Color(c));
const WALK=[];{const r=rnd0(44);
  const add=(n,f)=>{for(let i=0;i<n;i++){const p=f(i);p.ph=r();p.sp=1.15+r()*.35;p.s=.95+r()*.1;p.col=CPAL[(r()*CPAL.length)|0];WALK.push(p)}};
  add(110,()=>{const z=-1.6-r()*3.6,d=r()<.5?1:-1;return {a:[-160*d,z],b:[160*d,z],kind:'side'}});
  add(40,()=>{const z=15+r()*2.2,d=r()<.5?1:-1;return {a:[-160*d,z],b:[160*d,z],kind:'side'}});
  add(26,()=>{const x=-2.2+r()*4.4,d=r()<.5?1:-1;return {a:[x,7-8.5*d],b:[x+(r()-.5)*1.5,7+8.5*d],kind:'cross'}});
  add(150,()=>{const a=r()*Math.PI*2,R_=26+r()*12;const cx=(r()-.5)*40,cz=-26+(r()-.5)*10;return {a:[cx+Math.cos(a)*R_,cz+Math.sin(a)*R_*.45],b:[cx-Math.cos(a)*R_,cz-Math.sin(a)*R_*.45],kind:'plaza'}});
  add(60,()=>{const d=r()<.5?1:-1;const z=30+r()*2;return {a:[-200*d,z],b:[200*d,z],kind:'park'}})}
const HERO_P=[0,-24];
function crowdAt(wt,{cross=false,plaza=true,clear=null}={}){const cnt=Array(NPH).fill(0);
  for(const c of WALK){if(c.kind==='cross'&&!cross)continue;if(c.kind==='plaza'&&!plaza)continue;
    const dx=c.b[0]-c.a[0],dz=c.b[1]-c.a[1],len=Math.hypot(dx,dz);let u=((c.ph+wt*c.sp/len)%1+1)%1;
    if(c.kind==='cross'&&!cross)continue;
    const x=c.a[0]+dx*u,z=c.a[1]+dz*u;if(x>-30&&x<-17&&z>-28&&z<-13)continue;if(POD&&z<POD.z1+1)continue;if(clear&&Math.hypot(x-clear[0],z-clear[1])<clear[2])continue;
    const p=((wt*c.sp/1.25/1.05+c.ph*7)%1+1)%1;const k=Math.floor(p*NPH)%NPH;const y=c.kind==='side'||c.kind==='plaza'?0:c.kind==='cross'?-.13:0;
    _q4.setFromAxisAngle(_Y,Math.atan2(dx,dz));_s4.setScalar(c.s);_p4.set(x,y,z);_m4.compose(_p4,_q4,_s4);CIM[k].setMatrixAt(cnt[k],_m4);CIM[k].setColorAt(cnt[k],c.col);cnt[k]++}
  CIM.forEach((m,i)=>{m.count=cnt[i];m.instanceMatrix.needsUpdate=true;m.instanceColor.needsUpdate=true})}
// real people near the camera
const HERO=mkP(GSK,'HERO');
const COMM=['C1','C2','C3','C4'].map(k=>mkP(GSK,k));
// lit-ring under the hero for the bird's-eye shot
const HRING=new THREE.Mesh(new THREE.RingGeometry(1.3,1.75,48),new THREE.MeshBasicMaterial({color:0x2f7bff,toneMapped:false,transparent:true,opacity:.9}));HRING.rotation.x=-Math.PI/2;HRING.position.set(HERO_P[0],.03,HERO_P[1]);GSK.add(HRING);
// night lights along the street (only on at night)
const NL=[];for(const [x,z] of [[0,-1],[-60,-1],[60,-1],[0,15],[-60,15],[60,15]])NL.push(ptLight(GSK,[x,4.5,z],0xffc985,0,40,false));


console.log('STAGE','props16',performance.now()|0);
/* ---------- EP16 props ---------- */
// terrace night ambience
const mStr=await L('x/ka_terrace_string_lights');const STR=mStr.scene;GSK.add(STR);
{STR.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(STR),sz=b.getSize(new THREE.Vector3());console.log('STRSZ',sz.x.toFixed(2),sz.y.toFixed(2),sz.z.toFixed(2));
  const k=7/Math.max(sz.x,sz.z);STR.scale.setScalar(k);STR.position.set(BIS.x+.5,0,BIS.z-.5);STR.rotation.y=Math.PI/2;
  STR.traverse(o=>{if(o.isMesh){o.castShadow=false;const m=o.material;if(m&&m.emissive&&(m.emissive.r+m.emissive.g+m.emissive.b)>0){o.material=m.clone();NIGHTMATS.push(o.material)}}})}
const TERL=ptLight(GSK,[BIS.x,2.7,BIS.z],0xffc27a,0,9,true);
// diners at the bistro table: hero + friend (who just failed an interview)
const SEAT=[[BIS.x-.62,BIS.z+.18,Math.PI/2],[BIS.x+.62,BIS.z-.1,-Math.PI/2]];
const FR=mkP(GSK,'FR');
const TBL=['T1','T2','T3','T4'].map(k=>mkP(GSK,k));     // people at the other terrace tables
const RIV=mkP(GSK,'RIV');                                  // the friend on the far pan of the scale
// the mood switch (a real wall rocker switch, floating)
function mkSwitch(){const g=new THREE.Group();
  const plate=new THREE.Mesh(new RoundedBoxGeometry(.09,.13,.012,3,.005),new THREE.MeshPhysicalMaterial({color:0xf3f1ec,roughness:.32,clearcoat:.5,clearcoatRoughness:.2}));g.add(plate);
  const well=new THREE.Mesh(new RoundedBoxGeometry(.046,.074,.01,2,.004),M(0xd9d6cf,.5));well.position.z=.004;g.add(well);
  const rk=new THREE.Group();rk.position.z=.01;g.add(rk);const rock=new THREE.Mesh(new RoundedBoxGeometry(.04,.068,.014,3,.005),new THREE.MeshPhysicalMaterial({color:0xfbfaf7,roughness:.25,clearcoat:.6}));rk.add(rock);
  const ledM=new THREE.MeshStandardMaterial({color:0x222222,emissive:0x35ff7a,emissiveIntensity:0,roughness:.3});const led=new THREE.Mesh(new THREE.SphereGeometry(.0045,12,8),ledM);led.position.set(0,.05,.008);g.add(led);
  const glow=new THREE.PointLight(0x6dff9e,0,1.2,2);glow.position.set(0,0,.08);g.add(glow);
  g.traverse(o=>{if(o.isMesh)o.castShadow=true});
  g.set=(k,col=0x35ff7a)=>{rk.rotation.x=lerp(.2,-.2,k);ledM.emissive.setHex(col);ledM.emissiveIntensity=k*2.2;glow.color.setHex(col===0x35ff7a?0x6dff9e:0xff6a5a);glow.intensity=k*.035};
  g.off=(k)=>{rk.rotation.x=lerp(-.2,.2,k);ledM.emissive.setHex(0xff3b30);ledM.emissiveIntensity=k*2.2;glow.color.setHex(0xff5a4a);glow.intensity=k*.03};
  g.set(0);return g}
const SW=mkSwitch();GSK.add(SW);SW.scale.setScalar(2.2);
const SWS=[...Array(4)].map(()=>{const s=mkSwitch();s.scale.setScalar(2);GSK.add(s);return s});
// place a switch floating in front of a person's chest
function swAt(sw,w,fwd=.32,dy=0,side=0){w.updateMatrixWorld(true);const c=bonePos(w,'spine_03',GSK);const ry=w.rotation.y;sw.position.set(c.x+Math.sin(ry)*fwd+Math.cos(ry)*side,c.y+dy,c.z+Math.cos(ry)*fwd-Math.sin(ry)*side);sw.rotation.set(0,ry,0);sw.visible=true}
// paper textures
function paperTex(title,sub,stamp,stampCol){return ctex(420,594,(g,w,h)=>{g.fillStyle='#fbfaf6';g.fillRect(0,0,w,h);g.fillStyle='#24345a';g.fillRect(0,0,w,46);
  g.fillStyle='#1a1a1a';g.textAlign='center';g.textBaseline='middle';kfont(g,800,40);g.fillText(title,w/2,120);kfont(g,500,20);g.fillStyle='#666';g.fillText(sub,w/2,168);
  g.fillStyle='#c9c9c9';for(let i=0;i<7;i++)g.fillRect(56,220+i*34,(i===6?160:308),10);
  if(stamp){g.save();g.translate(w*.66,h*.8);g.rotate(-.14);g.strokeStyle=stampCol;g.fillStyle=stampCol;g.lineWidth=7;rr(g,-92,-44,184,88,10);g.stroke();kfont(g,900,48);g.fillText(stamp,0,3);g.restore()}})}
const TX_FAIL=paperTex('면접 결과 안내','2026 하반기 신입 공채','불합격','#d23b2f');
const TX_LIFE=paperTex('내 인생 점검표','아직 괜찮은 이유','','');
const mkPaper=(tx,s=1)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(.21*s,.297*s),new THREE.MeshStandardMaterial({map:tx,roughness:.85,side:THREE.DoubleSide}));m.castShadow=true;m.receiveShadow=true;return m};
// the evidence folder on the table
const FOLD=new THREE.Group();GSK.add(FOLD);
{const man=M(0xd6ae6a,.75);const back=new THREE.Mesh(new THREE.BoxGeometry(.25,.004,.33),man);back.position.y=.002;FOLD.add(back);
  const tabT=ctex(512,128,(g,w,h)=>{g.fillStyle='#d6ae6a';g.fillRect(0,0,w,h);g.fillStyle='#fbfaf4';rr(g,20,18,w-40,h-36,10);g.fill();g.fillStyle='#1b1b1b';kfont(g,800,44);g.textAlign='center';g.textBaseline='middle';g.fillText('내 인생 아직 괜찮음',w/2,h/2+2)});
  FOLD.hinge=new THREE.Group();FOLD.hinge.position.set(-.125,.012,0);FOLD.add(FOLD.hinge);
  const front=new THREE.Mesh(new THREE.BoxGeometry(.25,.004,.33),man);front.position.x=.125;FOLD.hinge.add(front);
  const lab=new THREE.Mesh(new THREE.PlaneGeometry(.2,.05),new THREE.MeshStandardMaterial({map:tabT,roughness:.7}));lab.rotation.x=-Math.PI/2;lab.position.set(.125,.0025,-.1);FOLD.hinge.add(lab);
  FOLD.papers=[];for(let i=0;i<9;i++){const p=mkPaper(i===0?TX_FAIL:TX_LIFE,1);p.rotation.x=-Math.PI/2;FOLD.add(p);FOLD.papers.push(p)}
  FOLD.traverse(o=>{if(o.isMesh)o.castShadow=true})}
FOLD.visible=false;
// the giant balance in the plaza (KURO-made model, beam and pans animate)
const mScale=await L('x/ka_balance_scale');const SCALE=mScale.scene;SCALE.scale.setScalar(15);const SC_P=[0,-31];SCALE.position.set(SC_P[0],0,SC_P[1]);GSK.add(SCALE);
SCALE.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});
const SB=SCALE.getObjectByName('beam'),SPL=SCALE.getObjectByName('pan_l'),SPR=SCALE.getObjectByName('pan_r');
function scaleSet(a){SB.rotation.set(0,0,a);SPL.rotation.set(0,0,-a);SPR.rotation.set(0,0,-a);SCALE.updateMatrixWorld(true)}
const panTop=n=>{SCALE.updateMatrixWorld(true);const p=SCALE.getObjectByName(n).getWorldPosition(new THREE.Vector3());p.y+=.025*15;return p};
SCALE.visible=false;
// news boards dropped on the far pan
function boardTex(a,b,col){return ctex(640,400,(g,w,h)=>{g.fillStyle='#fbfaf6';g.fillRect(0,0,w,h);g.fillStyle=col;g.fillRect(0,0,w,58);g.fillStyle='#fff';kfont(g,800,30);g.textAlign='left';g.textBaseline='middle';g.fillText('새 소식',26,30);
  g.fillStyle='#111';g.textAlign='center';kfont(g,900,96);g.fillText(a,w/2,h*.5);g.fillStyle='#666';kfont(g,600,36);g.fillText(b,w/2,h*.78)})}
const mkBoard=tx=>{const m=new THREE.Mesh(new THREE.BoxGeometry(2.6,1.62,.08),[0,0,0,0,new THREE.MeshStandardMaterial({map:tx,roughness:.7}),0].map(x=>x||M(0xe8e6e0,.7)));m.castShadow=true;GSK.add(m);m.visible=false;return m};
const BD_FAIL=mkBoard(boardTex('폐업','당신 · 사업 결과','#d23b2f')),BD_PROMO=mkBoard(boardTex('성적표','친구 기준 · 나와 비교','#2f7bff'));
// the wire from the hero's switch to someone else's hand
const WIRE=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshStandardMaterial({color:0x17181a,roughness:.45,metalness:.1}));WIRE.castShadow=true;GSK.add(WIRE);WIRE.visible=false;
function wireSet(a,b,sag,r=.025){const m=a.clone().lerp(b,.5);m.y-=sag;const c=new THREE.QuadraticBezierCurve3(a,m,b);WIRE.geometry.dispose();WIRE.geometry=new THREE.TubeGeometry(c,80,r,8,false);WIRE.visible=true}
// pill bottle + capsule (painkiller)
const PILL=new THREE.Group();GSK.add(PILL);
{const amber=new THREE.MeshPhysicalMaterial({color:0xa45a14,roughness:.18,transmission:.35,thickness:.01,transparent:true,opacity:.92});
  const bot=new THREE.Mesh(new THREE.CylinderGeometry(.03,.03,.085,40),amber);bot.position.y=.0425;PILL.add(bot);
  const lab=ctex(512,160,(g,w,h)=>{g.fillStyle='#f6f4ee';g.fillRect(0,0,w,h);g.fillStyle='#1b1b1b';kfont(g,900,56);g.textAlign='center';g.textBaseline='middle';g.fillText('비교',w*.3,h*.45);g.fillStyle='#d23b2f';kfont(g,700,30);g.fillText('진통제',w*.3,h*.8)});
  const lb=new THREE.Mesh(new THREE.CylinderGeometry(.0305,.0305,.045,40,1,true),new THREE.MeshStandardMaterial({map:lab,roughness:.7}));lb.position.y=.04;lb.rotation.y=-1.2;PILL.add(lb);
  const cap=new THREE.Mesh(new THREE.CylinderGeometry(.033,.033,.022,40),M(0xf4f4f2,.45));cap.position.y=.096;PILL.add(cap);PILL.cap=cap;
  const pg=new THREE.Group();PILL.add(pg);PILL.pill=pg;
  const h1=new THREE.Mesh(new THREE.CapsuleGeometry(.006,.012,6,16),M(0xd8402f,.35));h1.rotation.z=Math.PI/2;h1.position.x=-.004;pg.add(h1);
  const h2=new THREE.Mesh(new THREE.CapsuleGeometry(.0061,.012,6,16),M(0xf2f0ea,.35));h2.rotation.z=Math.PI/2;h2.position.x=.006;pg.add(h2);
  PILL.traverse(o=>{if(o.isMesh)o.castShadow=true})}
PILL.visible=false;
const BB_IMG=camusImg;
