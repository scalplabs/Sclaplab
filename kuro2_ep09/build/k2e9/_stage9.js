
/* ================= BED. bedroom at 2 a.m. (x=0) ================= */
const GB=grp(0);
const mSet=await L('x/sf_bedset'),mLamp=await L('x/sf_tablelamp'),mPot=await L('x/sf_pothos'),mRug=await L('x/sf_rug');
{ slab(GB,5,4.6,TEX('brown_planks_09',2.2,2.2,0x8a8a8a),.4,0x1d1915);
  const wm=TEX('beige_wall_001',3,1.8,0x7c8596);
  box(5,3,.2,wm,[0,1.5,-1.65],GB);box(.2,3,4.6,wm,[-2.4,1.5,0],GB);
  box(5,.12,.04,M(0xd9d4ca,.6),[0,.06,-1.53],GB);box(.04,.12,4.6,M(0xd9d4ca,.6),[-2.28,.06,0],GB);
  // window above the desk: night sky + frame + sill
  const win=new THREE.Mesh(new THREE.PlaneGeometry(1.2,1.2),new THREE.MeshBasicMaterial({color:0x1b2a47,toneMapped:false}));win.position.set(1.05,1.75,-1.545);GB.add(win);
  for(const [w,h,x,y] of [[1.32,.06,1.05,2.38],[1.32,.06,1.05,1.12],[.06,1.3,.42,1.75],[.06,1.3,1.68,1.75],[.04,1.2,1.05,1.75],[1.2,.04,1.05,1.75]])box(w,h,.06,M(0xe8e4dc,.6),[x,y,-1.52],GB);
  box(1.5,.04,.16,M(0xe8e4dc,.6),[1.05,1.09,-1.47],GB)}
const bedset=put(GB,mSet,[0,0,0],0,1,'bedset',false);bedset.traverse(c=>{if(c.isMesh&&c.name.startsWith('Plane'))c.visible=false});
const rug=put(GB,mRug,[-.7,.004,1.55],0,1,'rug',false);rug.traverse(c=>{if(c.isMesh){c.material=c.material.clone();c.material.color.setHex(0x6a6a6a)}});
const pot=put(GB,mPot,[0,0,0],-.6,1,'pot',false);fit(pot,.85);pot.position.set(1.95,0,1.7);
bedset.updateMatrixWorld(true);
const deskY=(()=>{const h=hitDown([bedset],1.1,-.75);return h?h.point.y:.78})();
const lamp=put(GB,mLamp,[0,0,0],.4,1,'lamp',false);fit(lamp,.48);lamp.position.set(1.15,deskY,-.95);
let shade=null;{let top=-1;lamp.updateMatrixWorld(true);lamp.traverse(c=>{if(c.isMesh){const b=new THREE.Box3().setFromObject(c);if(b.max.y>top){top=b.max.y;shade=c}}});shade.material=shade.material.clone();shade.material.emissive=new THREE.Color(0xffd7a0);shade.material.emissiveMap=shade.material.map;shade.material.emissiveIntensity=0}
const lampShade={material:shade.material};
const lampL=ptLight(GB,[1.15,deskY+.38,-.8],0xffc27a,0,7,true);
// the sleeper sits on the foot edge of the bed, hunched over the phone
const mattY=(()=>{const h=hitDown([bedset],-.78,.95);return h?h.point.y:.6})();
const ME=PERSON(GB,'claudia','c','sitPhone');ME.position.set(-.78,0,1.1);ME.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.color.setHex(0x8f8f94);o.userData.gm=1}});P.seat(ME,mattY-.05);ME.seatY=mattY-.05;
const phone=new THREE.Mesh(new THREE.BoxGeometry(.075,.155,.009),[0,0,0,0,new THREE.MeshBasicMaterial({color:0xcfe2ff,toneMapped:false,side:THREE.DoubleSide}),0].map(x=>x||M(0x111214,.3,.4)));phone.castShadow=true;GB.add(phone);
const phoneL=ptLight(GB,[0,1,0],0xbcd6ff,1.4,3.2,false);
const _p1=new THREE.Vector3(),_p2=new THREE.Vector3();
// pose: hunched (k=0) .. jolted upright (k=1); ghost = see-through amount
function poseMe(t,kUp=0,ghost=0){P.reset(ME);P.POSES.sitPhone(ME);idle(ME,t,3,false);
  const hd=lerp(.6,.12,kUp);P.aim(ME,'neck','head',[.03*Math.sin(t*.7),1,hd]);
  if(kUp>0){P.aim(ME,'spine_03','neck',[0,1,lerp(.25,-.02,kUp)]);}
  ME.updateMatrixWorld(true);P.seat(ME,ME.seatY);ME.updateMatrixWorld(true);
  ME.B.hand_l.getWorldPosition(_p1);ME.B.hand_r.getWorldPosition(_p2);const c=_p1.add(_p2).multiplyScalar(.5).sub(GB.position);
  phone.position.set(c.x,c.y+.06,c.z+.03);const hp=bonePos(ME,'head',GB);phone.lookAt(GB.position.x+hp.x,hp.y,GB.position.z+hp.z);if(typeof HPW!=='undefined'){HPW.position.copy(phone.position);HPW.quaternion.copy(phone.quaternion);HPW.rotateY(Math.PI)}
  phoneL.position.set(c.x,c.y+.2,c.z+.15);
  ME.traverse(o=>{if(o.isMesh){if(!o.userData.gm){o.material=o.material.clone();o.userData.gm=1}o.material.transparent=ghost>0;o.material.opacity=1-ghost*.85;o.material.depthWrite=ghost<.5}})}

/* ================= KEY. Sartre's hallway (x=60) ================= */
const GK=grp(60);
const mHall=await L('x/sf_vichall'),mKey=await L('x/sf_keyhole'),mWL=await L('x/sf_walllamp');
const hall=put(GK,mHall,[0,0,0],0,1,'hall',false);
{const sl=new THREE.Mesh(new THREE.BoxGeometry(3.3,.3,5.2),M(0x1d1915,.9));sl.position.set(0,-.151,0);GK.add(sl)}
const KH=[1.497,1.08,-.62];   // keyhole on the door in the right wall (stage coords)
const esc=put(GK,mKey,[0,0,0],-Math.PI/2,.12,'esc',false);esc.position.set(1.505,KH[1]-.06,KH[2]);
const keyGlow=new THREE.Mesh(new THREE.CircleGeometry(.009,16),new THREE.MeshBasicMaterial({color:0xffd9a0,toneMapped:false}));keyGlow.position.set(KH[0]-.012,KH[1],KH[2]);keyGlow.rotation.y=-Math.PI/2;GK.add(keyGlow);
const keyL=ptLight(GK,[KH[0]-.12,KH[1],KH[2]],0xffc98a,.8,1.2,false);
const wl=put(GK,mWL,[0,0,0],-Math.PI/2,1,'wl',false);fit(wl,.32);wl.position.set(1.44,1.85,.9);
const sconceL=ptLight(GK,[-1.2,1.95,0],0xffc68a,3.2,6,true),sconceR=ptLight(GK,[1.25,1.95,.9],0xffc68a,2.2,5,false);
// beyond the archway: a lit room + the one who arrives
const far=new THREE.Mesh(new THREE.PlaneGeometry(2.4,3),new THREE.MeshBasicMaterial({color:0xfff1d6,toneMapped:false}));far.position.set(.07,1.4,2.95);far.rotation.y=Math.PI;GK.add(far);
const farL=ptLight(GK,[.07,1.7,2.75],0xffe2b0,0,9,true);
const PEEP=PERSON(GK,'eric','a','stand');PEEP.position.set(1.1,0,KH[2]);PEEP.rotation.y=Math.PI/2;
const OTHER=PERSON(GK,'nathan','b','stand');OTHER.position.set(.07,0,2.2);OTHER.rotation.y=Math.PI;
OTHER.traverse(o=>{if(o.isMesh){o.material=new THREE.MeshStandardMaterial({color:0x0b0b0c,roughness:1,transparent:true,opacity:1})}});
// crouched at the door, eye to the keyhole; turn = straightens up and looks back down the hallway
function posePeep(t,turn=0){const k=ease(turn);P.reset(PEEP);PEEP.position.set(1.1,0,KH[2]);PEEP.rotation.y=Math.PI/2-1.1*k;
  const b=.012*Math.sin(t*1.4);
  for(const [sx,s2] of [[1,'l'],[-1,'r']]){P.aim(PEEP,'upperleg_'+s2,'lowerleg_'+s2,lv([sx*.1,-.7,.7],[sx*.06,-1,.12],k));P.aim(PEEP,'lowerleg_'+s2,'foot_'+s2,lv([sx*.02,-1,-.42],[sx*.02,-1,-.08],k));
    P.aim(PEEP,'upperarm_'+s2,'lowerarm_'+s2,lv([sx*.18,-1,.3],[sx*.12,-1,.05],k));P.aim(PEEP,'lowerarm_'+s2,'hand_'+s2,lv([sx*.02,-.75,.65],[sx*.05,-1,.2],k))}
  P.aim(PEEP,'spine_01','spine_02',lv([0,.9,.42+b],[0,1,.08],k));P.aim(PEEP,'spine_03','neck',lv([0,.93,.36],[0,1,.12],k));
  P.ground(PEEP,0);PEEP.updateMatrixWorld(true);
  // slide so the eye sits at the keyhole (fades out as he straightens)
  const ky=new THREE.Vector3(GK.position.x+KH[0],KH[1],KH[2]);const hp=PEEP.B.head.getWorldPosition(new THREE.Vector3());
  PEEP.position.x+=(ky.x-.16-hp.x)*(1-k);PEEP.position.z+=(ky.z-hp.z)*(1-k);PEEP.updateMatrixWorld(true);
  const hp2=PEEP.B.head.getWorldPosition(new THREE.Vector3());
  const toKey=ky.clone().sub(hp2).normalize(),toHall=new THREE.Vector3(GK.position.x+.07,1.6,2.2).sub(hp2).normalize();
  const gz=toKey.lerp(toHall,k).normalize();aimW(PEEP,'neck','head',new THREE.Vector3(gz.x*.55,1+gz.y*.4,gz.z*.55));PEEP.updateMatrixWorld(true)}
function legsStraight(w){for(const k of ['l','r']){P.aim(w,'upperleg_'+k,'lowerleg_'+k,[k==='l'?.05:-.05,-1,0]);P.aim(w,'lowerleg_'+k,'foot_'+k,[0,-1,.02])}}

/* ================= PH. the phone close-up (x=120) ================= */
const GP=grp(120);
const mIP=await L('x/iphone');
const SW_=600,SH_=1290;let scrDraw=()=>{};
const scrTex=ctex(SW_,SH_,(g,w,h,t)=>scrDraw(g,w,h,t||0));scrTex.flipY=true;
function dressPhone(o,scrMat){o.traverse(n=>{if(n.isMesh){const nm=n.material.name;
  if(nm==='Wallpaper')n.material=scrMat;else if(nm==='Logo')n.visible=false;
  else if(nm==='Screen_Glass'){n.material=n.material.clone();n.material.transparent=true;n.material.opacity=.1;n.material.depthWrite=false}}});return o}
const scrMat=new THREE.MeshBasicMaterial({map:scrTex,toneMapped:false,side:THREE.DoubleSide});
const IP=dressPhone(put(GP,mIP,[0,0,0],Math.PI,1,'ip',false),scrMat);fit(IP,1.0);
const IPW=new THREE.Group();GP.add(IPW);IPW.add(IP);IP.updateMatrixWorld(true);{const b=new THREE.Box3().setFromObject(IP);const c=b.getCenter(new THREE.Vector3());IP.position.sub(c)}
IPW.position.set(0,1.2,0);
const rimL=ptLight(GP,[-1.2,2.2,-.6],0x9fb8ff,5,6,false),fillL=ptLight(GP,[1.4,1.6,1.4],0xffffff,1.2,6,false);
// the phone in her hands (screen = plain glow, switched off at the end)
const handScr=new THREE.MeshBasicMaterial({color:0xcfe2ff,toneMapped:false,side:THREE.DoubleSide});
const HP=dressPhone(put(GB,mIP,[0,0,0],0,1,'hp',false),handScr);fit(HP,.16);
const HPW=new THREE.Group();GB.add(HPW);HPW.add(HP);HP.updateMatrixWorld(true);{const b=new THREE.Box3().setFromObject(HP);const c=b.getCenter(new THREE.Vector3());HP.position.sub(c)}
phone.visible=false;
