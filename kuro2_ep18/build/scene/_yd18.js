/* ================= EP18 「르상티망」 · Yeouido city set ================= */
console.log('STAGE yd',performance.now()|0);
const {Sky}=await import('three/addons/objects/Sky.js');
// sky dome + matching environment maps (golden hour, dusk, blue hour)
const SKY=new Sky();SKY.scale.setScalar(90000);S.add(SKY);const SU=SKY.material.uniforms;
const sunDir=(el,az)=>new THREE.Vector3().setFromSphericalCoords(1,THREE.MathUtils.degToRad(90-el),THREE.MathUtils.degToRad(az));
const LOOK={gold:{el:9,az:292,turb:7,ray:1.7,mie:.006,exp:.62,sun:[0xffc48a,3.2],hemi:[0xc9d8ff,0x4a3a2a,.55],fog:[0xd9b896,.00016],win:.12,lamp:0},
            dusk:{el:2.2,az:296,turb:9,ray:2.6,mie:.008,exp:1.0,sun:[0xff9a5a,1.7],hemi:[0x9fb0e0,0x3a2a24,.45],fog:[0xc08a72,.00018],win:.55,lamp:.6},
            blue:{el:-2.5,az:300,turb:5,ray:3.2,mie:.005,exp:1.25,sun:[0x8aa0ff,.25],hemi:[0x7f95d0,0x1d1a22,.4],fog:[0x55607e,.0002],win:1,lamp:1}};
const envScene=new THREE.Scene();const SKY2=new Sky();SKY2.scale.setScalar(1000);envScene.add(SKY2);
function skyU(u,L){u.sunPosition.value.copy(sunDir(L.el,L.az));u.turbidity.value=L.turb;u.rayleigh.value=L.ray;u.mieCoefficient.value=L.mie;u.mieDirectionalG.value=.86}
const SKYENV={};for(const [k,L] of Object.entries(LOOK)){skyU(SKY2.material.uniforms,L);SKYENV[k]=pm.fromScene(envScene,0,.1,2000).texture}
const HEMI=new THREE.HemisphereLight(0xffffff,0x333333,.5);S.add(HEMI);

/* ---------- Yeouido: island, far banks, parked cars, moving traffic (one origin) ---------- */
const YD={};
for(const n of ['ka_set_yeouido','ka_set_yeouido_banks','ka_set_yeouido_cars','ka_set_yeouido_traffic']){
  const g=await gl.loadAsync(`k2e18/yd/${n}.glb`);const far=n==='ka_set_yeouido_banks';
  g.scene.traverse(o=>{if(o.isMesh){o.castShadow=!far;o.receiveShadow=true;for(const m of [o.material].flat())if(m&&/Asphalt|Paving|Curb|Line/.test(m.name))m.side=THREE.DoubleSide}});S.add(g.scene);YD[n]=g;console.log('YD',n,performance.now()|0)}
const ISL=YD.ka_set_yeouido.scene;
const TRAF=MIX(YD.ka_set_yeouido_traffic,YD.ka_set_yeouido_traffic.scene);
// window glow and street lamps follow the time of day
const EMS=[],LAMPS=[];S.traverse(o=>{if(!o.isMesh)return;for(const m of (Array.isArray(o.material)?o.material:[o.material])){if(!m||!m.emissive||m._em)continue;
  if(m.emissive.r+m.emissive.g+m.emissive.b<=0&&!m.emissiveMap)continue;m._em=m.emissiveIntensity;(/Lamp|Pendant|HeadL|Sign|Aviation|Cross|KBSSign/i.test(m.name)?LAMPS:EMS).push(m)}});
console.log('EMS',EMS.length,LAMPS.length);
function lookSet(k,mix=0,k2){const A=LOOK[k],B=LOOK[k2||k];const L={};for(const key of Object.keys(A))L[key]=typeof A[key]==='number'?lerp(A[key],B[key],mix):A[key];
  skyU(SU,L);S.environment=mix>.5&&k2?SKYENV[k2]:SKYENV[k];S.environmentIntensity=.75;S.background=null;
  R.toneMappingExposure=L.exp;HEMI.color.setHex(A.hemi[0]);HEMI.groundColor.setHex(A.hemi[1]);HEMI.intensity=L.hemi?A.hemi[2]:.5;
  S.fog=new THREE.FogExp2(A.fog[0],lerp(A.fog[1],B.fog[1],mix));
  sun.color.setHex(A.sun[0]);sun.intensity=lerp(A.sun[1],B.sun[1],mix);
  for(const m of EMS)m.emissiveIntensity=m._em*L.win;for(const m of LAMPS)m.emissiveIntensity=m._em*Math.max(.15,L.lamp);return L}
// sun from the look's direction, shadow box around a point
function sunAround(c,size,L){const d=sunDir(Math.max(L.el,6),L.az);sun.target.position.set(...c);sun.position.set(c[0]+d.x*1500,c[1]+d.y*1500,c[2]+d.z*1500);sun.target.updateMatrixWorld();
  Object.assign(sun.shadow.camera,{left:-size,right:size,top:size,bottom:-size,near:10,far:4000});sun.shadow.camera.updateProjectionMatrix()}
const groundAt=(x,z,from=120)=>{const h=hitDown([ISL],x,z,from);return h?h.point.y:0};

/* ---------- people ---------- */
const HERO=mkP(S,'HERO');HERO.visible=false;
const CROWD=['C1','C2','C3','C4','T1','T2','T3','T4'].map(k=>{const w=mkP(S,k);w.visible=false;return w});
// a luxury car of our own for the hero shot
const mLam=await L('x/lux_lambo');const LAMBO=clone(mLam);fit(LAMBO,4.8);S.add(LAMBO);LAMBO.visible=false;
const mPor=await L('x/lux_porsche');const PORS=clone(mPor);fit(PORS,4.6);S.add(PORS);PORS.visible=false;
// bench + coffee for the river scenes
const mBench=await L('x/ka_park_bench');const BENCH=clone(mBench);S.add(BENCH);BENCH.visible=false;
const mCup=await L('x/ka_coffee_cup_hero');const CUP=clone(mCup);fit(CUP,.14);S.add(CUP);CUP.visible=false;
const mPhone=await L('x/ka_smartphone_hero');const PHONE=clone(mPhone);fit(PHONE,.155);S.add(PHONE);PHONE.visible=false;

/* ---------- LED screen on the Parc1 podium: Nietzsche ---------- */
const nImg=await loadImg('k2e18/nietzsche.jpg');
const ledTex=ctex(1600,1000,(g,w,h)=>{g.fillStyle='#050505';g.fillRect(0,0,w,h);
  const ih=h*.92,iw=ih*nImg.width/nImg.height;g.filter='grayscale(1) contrast(1.15) brightness(1.05)';g.drawImage(nImg,w*.06,(h-ih)/2,iw,ih);g.filter='none';
  g.fillStyle='rgba(0,0,0,.18)';for(let y=0;y<h;y+=5)g.fillRect(0,y,w,2);
  g.fillStyle='#fff';kfont(g,800,74);g.textAlign='left';g.textBaseline='alphabetic';g.fillText('Ressentiment',w*.06+iw+70,h*.42);
  kfont(g,500,34);g.fillStyle='#d9d9d9';g.fillText('Friedrich Nietzsche',w*.06+iw+74,h*.53);g.fillText('Zur Genealogie der Moral, 1887',w*.06+iw+74,h*.6)});
const LED=new THREE.Group();{const fr=new THREE.Mesh(new THREE.BoxGeometry(33,21,.8),M(0x111214,.5,.6));LED.add(fr);
  const sc=new THREE.Mesh(new THREE.PlaneGeometry(32,20),new THREE.MeshBasicMaterial({map:ledTex,toneMapped:false,color:0x6e6e6e}));sc.position.z=.42;LED.add(sc);
  const post=new THREE.Mesh(new THREE.BoxGeometry(1.2,30,1.2),M(0x2a2b2e,.6,.5));post.position.set(0,-25,-.8);LED.add(post);}
{S.updateMatrixWorld(true);RC.set(new THREE.Vector3(296,24,0),new THREE.Vector3(0,0,-1));const h=RC.intersectObjects([ISL],true)[0];const fz=h?h.point.z:-31;console.log('FACADE z',fz.toFixed(2),h&&h.object.name);LED.position.set(296,24,fz+4.2);LED.children[2].visible=false}S.add(LED);
{const a=[];for(let z=-640;z>=-740;z-=10)a.push(z+':'+groundAt(300,z).toFixed(1));console.log('GSAMP',a.join(' '))}
console.log('STAGE18 done',performance.now()|0);
