
/* ================= CF. the cafe (x=0) ================= */
const GT=grp(0);
const mCafe=await L('x/sf_eurocafe'),mTS=await L('x/sf_tablestools'),mCup=await L('x/sf_cup');
const cafe=put(GT,mCafe,[0,0,0],0,5,'cafe',false);
{cafe.updateMatrixWorld(true);const h=hitDown([cafe],.6,.8);cafe.position.y-=h?h.point.y:-2.0}
{const sl=new THREE.Mesh(new THREE.BoxGeometry(5.2,.3,5.0),M(0x2a1d14,.9));sl.position.set(0,-.16,0);sl.receiveShadow=true;GT.add(sl)}
const TC=[.45,0,.75];
const tsT=put(GT,mTS,[0,0,0],0,.85,'ts',false);tsT.traverse(c=>{if(c.isMesh&&c.name.includes('stool'))c.visible=false});tsT.position.set(TC[0],0,TC[2]);
const STOOLS=[];{let st=null;mTS.scene.traverse(c=>{if(c.isMesh&&c.name.includes('stool_1'))st=c});
  const b=new THREE.Box3().setFromObject(st);const cx=(b.min.x+b.max.x)/2,cz=(b.min.z+b.max.z)/2;
  for(const [dx,dz] of [[0,-.62],[-.62,0],[.62,0],[0,.62]]){const g=new THREE.Group();const m=st.clone();m.position.set(-cx,0,-cz);g.add(m);g.scale.setScalar(.85);g.position.set(TC[0]+dx,0,TC[2]+dz);GT.add(g);STOOLS.push(g)}}
const TOPY=1.14*.85,SEATY=.87*.85;
const CUPS=[[.12,-.16],[-.15,.02],[.15,.05]].map(([dx,dz],i)=>{const o=put(GT,mCup,[TC[0]+dx,TOPY,TC[2]+dz],i*1.3,1,'cup'+i,false);fit(o,.15);o.position.y=TOPY;return o});
const cafeL=ptLight(GT,[.4,2.6,.6],0xffd39a,6,7,true),cafeL2=ptLight(GT,[-1.2,2.4,-1.2],0xffc27a,3,6,false);
// people: me (back to the wall), two friends, the late one
const ME=PERSON(GT,'claudia','c','sit');ME.position.set(TC[0],0,TC[2]-.62);ME.rotation.y=0;P.seat(ME,SEATY);ME.sy=SEATY;
const FR=[['carla','b',-1],['nathan','b',1]].map(([s,v,sx])=>{const w=PERSON(GT,s,v,'sit');w.position.set(TC[0]+sx*.62,0,TC[2]);w.rotation.y=-sx*Math.PI/2;P.seat(w,SEATY);w.sy=SEATY;return w});
const LATE=PERSON(GT,'eric','e','stand');LATE.position.set(TC[0]+.15,0,TC[2]+.75);LATE.rotation.y=Math.PI;
// the name tag "착한 애" (canvas: crack k, heal)
let tagCrack=0;
const tagTex=ctex(600,260,(g,w,h)=>{g.fillStyle='#f4f2ec';g.fillRect(0,0,w,h);g.fillStyle='#c0392b';g.fillRect(0,0,w,58);g.fillStyle='#fff';kfont(g,700,30);g.textAlign='center';g.textBaseline='middle';g.fillText('HELLO, I AM',w/2,30);
  g.fillStyle='#1b1b1b';kfont(g,900,104);g.fillText('착한 애',w/2,162);
  if(tagCrack>0){const r=rnd0(7);g.strokeStyle='#111';g.lineCap='round';const pts=[[w*.5,58]];for(let i=1;i<9;i++)pts.push([w*.5+(r()-.5)*90,58+i*(h-58)/8]);
    const n=pts.length*tagCrack;g.lineWidth=5;g.beginPath();pts.forEach(([x,y],i)=>{if(i<=n)i?g.lineTo(x,y):g.moveTo(x,y)});g.stroke();
    if(tagCrack>.6){g.lineWidth=3;for(const [i,dx] of [[3,70],[5,-80],[6,60]]){if(!pts[i])continue;g.beginPath();g.moveTo(...pts[i]);g.lineTo(pts[i][0]+dx*(tagCrack-.6)/.4,pts[i][1]+30);g.stroke()}}}});
const TAG=mkTag(GT,tagTex);TAG.scale.setScalar(.55);
function tagOnChest(){placeTag(ME,GT,TAG)}
// candy (procedural twist wrap)
function mkCandy(){const g=new THREE.Group();const wrap=new THREE.MeshPhysicalMaterial({color:0xe23a4a,roughness:.18,metalness:.05,clearcoat:1,clearcoatRoughness:.08,iridescence:.4});
  const body=new THREE.Mesh(new THREE.SphereGeometry(.022,32,16),wrap);body.scale.set(1.35,1,1);g.add(body);
  const stripe=new THREE.Mesh(new THREE.TorusGeometry(.0222,.0028,8,40),new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:.2,clearcoat:1}));stripe.rotation.y=Math.PI/2;stripe.scale.set(1,1,1);g.add(stripe);
  for(const s of [-1,1]){const tw=new THREE.Mesh(new THREE.ConeGeometry(.007,.014,12),wrap);tw.rotation.z=s*Math.PI/2;tw.position.x=s*.033;g.add(tw);
    const fan=new THREE.Mesh(new THREE.ConeGeometry(.017,.022,14,1,true),new THREE.MeshPhysicalMaterial({color:0xe23a4a,roughness:.15,clearcoat:1,side:THREE.DoubleSide,transparent:true,opacity:.92}));fan.rotation.z=-s*Math.PI/2;fan.position.x=s*.05;g.add(fan)}
  g.traverse(c=>{if(c.isMesh)c.castShadow=true});return g}
const CANDY=mkCandy();GT.add(CANDY);
// hand-held phone for the POV
const mIP=await L('x/iphone');
function dressPhone(o,scrMat){o.traverse(n=>{if(n.isMesh){const nm=n.material.name;
  if(nm==='Wallpaper')n.material=scrMat;else if(nm==='Logo')n.visible=false;
  else if(nm==='Screen_Glass'){n.material=n.material.clone();n.material.transparent=true;n.material.opacity=.1;n.material.depthWrite=false}}});return o}
const mHand=await L('x/sf_handphone');
const SW_=600,SH_=1084;let scrDraw=()=>{};
const scrTex=ctex(SW_,SH_,(g,w,h,t)=>scrDraw(g,w,h,t||0));
const HAND=new THREE.Group();GT.add(HAND);
{const o=mHand.scene.clone(true);o.traverse(c=>{if(c.isMesh){if(c.name.includes('pCube19'))c.visible=false;
    else if(c.material.name==='aiStandardSurface2'){c.material=new THREE.MeshStandardMaterial({color:0xb07a62,roughness:.6})}else c.material=M(0x121316,.25,.5)}});
  const sp=new THREE.Mesh(new THREE.PlaneGeometry(5.36,9.68),new THREE.MeshBasicMaterial({map:scrTex,toneMapped:false,color:0xd8d8d8}));sp.position.set(2.236,17.11,1.42);sp.rotation.set(-Math.PI/2,0,0);sp.rotateY(Math.PI/2);sp.rotateZ(Math.PI);o.add(sp);
  const inner=new THREE.Group();inner.add(o);o.position.set(-2.24,-17.11,-1.42);inner.rotation.set(-Math.PI/2,0,0);const r2=new THREE.Group();r2.add(inner);r2.rotation.y=-Math.PI/2;r2.scale.setScalar(.0155);HAND.add(r2)}
const handL=ptLight(GT,[0,0,0],0xdfe8ff,.22,1.4,false);
const _p1=new THREE.Vector3(),_p2=new THREE.Vector3();

/* ================= ST. studio: plinths + expectation bars (x=40) ================= */
const GS=grp(40);
{const fl=new THREE.Mesh(new THREE.PlaneGeometry(16,10),TEX('brown_planks_09',4,3,0x3a3a3a));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;GS.add(fl);
  const wall=new THREE.Mesh(new THREE.PlaneGeometry(16,7),TEX('beige_wall_001',4,2,0x3c414c));wall.position.set(0,3.5,-2.4);wall.receiveShadow=true;GS.add(wall)}
const conc=M(0x8d8b86,.85);
const PL=[-.75,.75].map(x=>{const b=box(.62,1.0,.62,conc,[x,.5,0],GS);b.material=new THREE.MeshStandardMaterial({color:0x9a968f,roughness:.9});return b});
// left plinth: a phone showing the refusal; right plinth: the candy
const SW2=600,SH2=1290;let scrDrawA=()=>{};const texA=ctex(SW2,SH2,(g,w,h,t)=>scrDrawA(g,w,h,t||0));texA.flipY=true;
const PH1=dressPhone(put(GS,mIP,[0,0,0],0,1,'ph1',false),new THREE.MeshBasicMaterial({map:texA,toneMapped:false,side:THREE.DoubleSide}));fit(PH1,.3);
const PH1W=new THREE.Group();GS.add(PH1W);PH1W.add(PH1);PH1.updateMatrixWorld(true);{const b=new THREE.Box3().setFromObject(PH1);PH1.position.sub(b.getCenter(new THREE.Vector3()))}
PH1W.position.set(-.75,1.17,0);PH1W.rotation.set(-.35,.15,0);
{const st=box(.08,.03,.08,M(0x222,.5),[-.75,1.01,.02],GS)}
const CANDY2=mkCandy();CANDY2.scale.setScalar(3.4);CANDY2.position.set(.75,1.08,0);GS.add(CANDY2);
// expectation bars (glass tubes) + same-size act blocks
const glass=new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:.05,transmission:.9,thickness:.05,transparent:true,opacity:.35});
const BARS=[-.6,.6].map((x,i)=>{const g=new THREE.Group();g.position.set(x,0,-1.0);GS.add(g);
  const tube=new THREE.Mesh(new THREE.CylinderGeometry(.16,.16,2.0,48,1,true),glass);tube.position.y=1.0;g.add(tube);
  const base=new THREE.Mesh(new THREE.CylinderGeometry(.2,.22,.06,48),M(0x202124,.4,.6));base.position.y=.03;g.add(base);
  const fill=new THREE.Mesh(new THREE.CylinderGeometry(.15,.15,1,48),new THREE.MeshStandardMaterial({color:i?0x3fae6a:0xd9534f,roughness:.3,emissive:i?0x0d3a1e:0x3a0d0d}));fill.position.y=.06;g.add(fill);g.fill=fill;
  const exp=new THREE.Mesh(new THREE.CylinderGeometry(.2,.2,.012,48),new THREE.MeshBasicMaterial({color:0xffffff,toneMapped:false}));g.add(exp);g.exp=exp;return g});
function setBars(eL,eR,act){BARS.forEach((g,i)=>{const e=i?eR:eL;g.exp.position.y=.06+1.9*e;const h=Math.max(.001,1.9*act);g.fill.scale.y=h;g.fill.position.y=.06+h/2})}
const stKey=new THREE.SpotLight(0xfff0dd,0,10,.6,.5,1.5);stKey.position.set(.5,4,3);stKey.target.position.set(0,1,-.4);stKey.castShadow=true;GS.add(stKey,stKey.target);

/* ================= FD. Aristotle's field (x=80) ================= */
const GF=grp(80);
const mOak=await L('x/sf_oak'),mCh=await L('x/sf_cherry'),mSw=await L('x/sf_swallow');
const fgm=TEX('forrest_ground_01',26,26,0x8a8478);
{const sl=new THREE.Mesh(new THREE.CylinderGeometry(30,30,.5,96),[M(0x2e261d,.95),fgm,M(0x2e261d,.95)]);sl.position.y=-.25;sl.receiveShadow=true;GF.add(sl)}
const grassTex=ctex(64,256,(g,w,h)=>{g.clearRect(0,0,w,h);const gr=g.createLinearGradient(0,h,0,0);gr.addColorStop(0,'#2f5a1f');gr.addColorStop(1,'#8cc45a');g.fillStyle=gr;g.beginPath();g.moveTo(w*.35,h);g.quadraticCurveTo(w*.45,h*.4,w*.55,0);g.quadraticCurveTo(w*.6,h*.45,w*.65,h);g.fill()});
const GRASS=(()=>{const n=2600,geo=new THREE.PlaneGeometry(.05,.22);geo.translate(0,.11,0);const m=new THREE.InstancedMesh(geo,new THREE.MeshStandardMaterial({map:grassTex,alphaTest:.4,side:THREE.DoubleSide,roughness:.8}),n);
  const r=rnd0(21),d=new THREE.Object3D();for(let i=0;i<n;i++){const a=r()*6.283,rr=Math.sqrt(r())*6.6;d.position.set(Math.cos(a)*rr,0,Math.sin(a)*rr);d.rotation.set(0,r()*6.3,(r()-.5)*.3);d.scale.set(1,.6+r()*.9,1);d.updateMatrix();m.setMatrixAt(i,d.matrix)}
  m.receiveShadow=true;GF.add(m);return m})();
const OAKS=[[-2.6,-2.2,.9],[2.9,-1.6,1.1],[.4,-4.0,1.3]].map(([x,z,s],i)=>{const o=put(GF,mOak,[x,0,z],i*1.7,s*.55,'oak'+i,false);o.leaves=[];o.traverse(c=>{if(c.isMesh&&/leaf/.test(c.name)){c.material=c.material.clone();o.leaves.push(c)}});return o});
const CHERRY=put(GF,mCh,[.1,0,.2],.3,1.0,'ch',false);
// swallows perched on branches (positions found on the trees)
const BARK=[CHERRY];OAKS.forEach(o=>o.traverse(c=>{if(c.isMesh&&/bark/i.test(c.name))BARK.push(c)}));
// trunk base of the scanned cherry: mean of its lowest vertices
const TRK=(()=>{GF.updateMatrixWorld(true);let sx=0,sz=0,n=0;const v=new THREE.Vector3();CHERRY.traverse(c=>{if(c.isMesh){const p=c.geometry.attributes.position;for(let i=0;i<p.count;i+=7){v.fromBufferAttribute(p,i).applyMatrix4(c.matrixWorld);if(v.y<.6){sx+=v.x;sz+=v.z;n++}}}});return [sx/n-GF.position.x,sz/n]})();
const SWP=[];{const r=rnd0(13);
  for(let k=0;k<3000&&SWP.length<1;k++){const a=r()*6.283,d=.9+r()*1.2;const x=TRK[0]+Math.cos(a)*d,z=TRK[1]+Math.sin(a)*d;RC.set(new THREE.Vector3(GF.position.x+x,12,z),DOWN);const h=RC.intersectObject(CHERRY,true)[0];
    if(h&&h.point.y>1.8&&h.point.y<3.6&&Math.sin(a)>-.2)SWP.push([x,h.point.y,z])}
  const cands=[[OAKS[0],-2.6,-2.2,1.6],[OAKS[1],2.9,-1.6,1.9],[OAKS[2],.4,-4.0,2.2]];
  for(let k=0;k<900&&SWP.length<14;k++){const [o,cx,cz,rad]=cands[k%3];const x=cx+(r()-.5)*2*rad,z=cz+(r()-.5)*2*rad;
    RC.set(new THREE.Vector3(GF.position.x+x,12,z),DOWN);const h=RC.intersectObjects(BARK.slice(1),true)[0];
    if(h&&h.point.y>1.6&&h.point.y<5.5&&!SWP.some(p=>Math.hypot(p[0]-x,p[2]-z)<.5))SWP.push([x,h.point.y,z])}
  // two more on the cherry
  for(let k=0;k<3000&&SWP.length<16;k++){const a=r()*6.283,d=.7+r()*1.3;const x=TRK[0]+Math.cos(a)*d,z=TRK[1]+Math.sin(a)*d;RC.set(new THREE.Vector3(GF.position.x+x,12,z),DOWN);const h=RC.intersectObject(CHERRY,true)[0];
    if(h&&h.point.y>1.6&&!SWP.some(p=>Math.hypot(p[0]-x,p[2]-z)<.4))SWP.push([x,h.point.y,z])}}
const SWS=SWP.map(([x,y,z],i)=>{const o=put(GF,mSw,[x,y,z],1.2+i*.9,1.0,'sw'+i,false);fit(o,.2);o.position.y=y-.01;o.visible=i===0;return o});
// a clear line of sight to the first swallow (no trunk or branch in the way)
const SWDIR=new THREE.Vector3(SWP[0][0]-TRK[0],0,SWP[0][2]-TRK[1]).normalize();SWDIR.applyAxisAngle(new THREE.Vector3(0,1,0),.5);SWDIR.y=.08;
const fieldSun=new THREE.DirectionalLight(0xffffff,0);GF.add(fieldSun,fieldSun.target);
function season(k){const c=new THREE.Color(0x6d6a63).lerp(new THREE.Color(0xffffff),k);fgm.color.copy(new THREE.Color(0xc9c4ba).lerp(new THREE.Color(0x8fa070),k));
  GRASS.scale.y=Math.max(.001,k);GRASS.visible=k>.02;OAKS.forEach((o,j)=>{const kk=c01(k*1.4-j*.15);o.leaves.forEach(l=>{l.visible=kk>.02;const at=kk>=.999?.2888:lerp(.97,.2888,kk);if(l.material.alphaTest!==at){l.material.alphaTest=at;l.material.needsUpdate=true}})})}
