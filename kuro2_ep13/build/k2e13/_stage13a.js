/* ================= ST. subway passage with the life-departure board (x=0) ================= */
const GB=grp(0);
const mMetro=await L('x/sf_metro');
const metro=put(GB,mMetro,[0,0,0],0,1,'metro',false);
let adA=null,adB=null;const metroHide=[];
metro.traverse(c=>{if(!c.isMesh)return;c.material=c.material.clone();
  if(c.material.name==='Material.015')adA=c;if(c.material.name==='Material.016')adB=c});
// fictional in-world ads (replace the model's film posters)
const adTex=(draw)=>ctex(600,800,draw);
const AD1=adTex((g,w,h)=>{const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#fbe3e8');gr.addColorStop(1,'#f4b9c6');g.fillStyle=gr;g.fillRect(0,0,w,h);
  g.fillStyle='#fff';g.beginPath();g.arc(w/2,330,170,0,7);g.fill();g.fillStyle='#c43b5c';kfont(g,900,60);g.textAlign='center';g.textBaseline='middle';
  g.fillText('서른 전에,',w/2,290);g.fillText('늦기 전에.',w/2,370);g.fillStyle='#7a2238';kfont(g,800,44);g.fillText('결혼정보 인연역',w/2,600);kfont(g,500,28);g.fillText('지금 상담하면 가입비 0원',w/2,660);
  g.strokeStyle='#c43b5c';g.lineWidth=10;g.beginPath();g.moveTo(w/2,520);g.bezierCurveTo(w/2-60,470,w/2-120,520,w/2,575);g.bezierCurveTo(w/2+120,520,w/2+60,470,w/2,520);g.stroke()});
const AD2=adTex((g,w,h)=>{const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#16324f');gr.addColorStop(1,'#0b1a2c');g.fillStyle=gr;g.fillRect(0,0,w,h);
  const r=rnd0(9);for(let i=0;i<9;i++){const x=40+i*60,bh=180+r()*260;g.fillStyle='#22476e';g.fillRect(x,h-260-bh,50,bh);for(let k=0;k<8;k++){g.fillStyle='#ffd27a';g.globalAlpha=.6;g.fillRect(x+8+(k%2)*22,h-250-bh+12+Math.floor(k/2)*30,12,14);g.globalAlpha=1}}
  g.fillStyle='#fff';kfont(g,900,64);g.textAlign='center';g.textBaseline='middle';g.fillText('서른다섯,',w/2,120);g.fillText('내 집 마련',w/2,200);
  g.fillStyle='#e9c46a';kfont(g,800,40);g.fillText('리버 더 퍼스트 분양',w/2,h-170);g.fillStyle='#cfd8e3';kfont(g,500,26);g.fillText('청약 일정 안내 · 모델하우스 오픈',w/2,h-115)});
for(const [m,t] of [[adA,AD1],[adB,AD2]])if(m)m.material=new THREE.MeshStandardMaterial({map:t,roughness:.35,emissive:0xffffff,emissiveMap:t,emissiveIntensity:.35});

/* ---- split-flap board ---- */
const BW=4.6,BH=1.72,BX=-6.7,BY=2.42,BZ=8.12;
const ROWS=[{age:'27',to:'취업 · 연봉 4천',st:'정시'},{age:'30',to:'결혼',st:'탑승 마감',red:1},{age:'33',to:'첫 아이',st:'대기'},{age:'35',to:'내 집 마련',st:'대기'}];
const POOL='0123456789가나다라마바사아자차카타파하결혼취업집아이연봉대기정시마감';
let BS={settle:[0,0,0,0],foot:'',footT:0,hi:-1,hiA:0,stop:0};   // board state set per frame
const boardTex=ctex(2048,768,(g,w,h,t)=>{t=t||0;g.fillStyle='#0d0e10';g.fillRect(0,0,w,h);
  g.fillStyle='#f2c94c';kfont(g,800,58);g.textAlign='left';g.textBaseline='middle';g.fillText('인생 출발 안내',60,70);
  g.fillStyle='#9aa0a8';kfont(g,600,34);g.fillText('나이',80,150);g.fillText('행선지',380,150);g.fillText('상태',1530,150);
  g.textAlign='right';g.fillStyle='#f2c94c';kfont(g,700,46);g.fillText('LIFE DEPARTURES',w-60,72);g.textAlign='left';
  g.fillStyle='#2a2c30';g.fillRect(40,180,w-80,3);
  const cell=(x,y,ch,col,on)=>{const cw=86,chh=104;g.fillStyle='#1b1c20';rr(g,x,y,cw,chh,8);g.fill();g.fillStyle='#232429';g.fillRect(x,y,cw,chh/2);
    g.fillStyle=col;kfont(g,800,74);g.textAlign='center';g.textBaseline='middle';g.fillText(ch,x+cw/2,y+chh/2+3);g.fillStyle='#050505';g.fillRect(x,y+chh/2-2,cw,4);
    if(on>0){g.fillStyle=`rgba(0,0,0,${.55*on})`;g.fillRect(x,y,cw,chh/2*on)}};
  const rnd=s=>{const k=Math.floor(t*16)+s*7;return POOL[(k*2654435761>>>0)%POOL.length]};
  ROWS.forEach((r,i)=>{const y=210+i*128;const s=BS.settle[i];const done=t>=s;const fl=done?0:1;
    const lit=BS.hi===i?BS.hiA:0;if(lit>0){g.strokeStyle=`rgba(242,201,76,${lit})`;g.lineWidth=8;rr(g,36,y-10,w-72,124,14);g.stroke()}
    const fields=[[80,r.age,2],[380,r.to,10],[1530,r.st,5]];
    fields.forEach(([x0,txt,n],fi)=>{const chars=[...txt.padEnd(n,' ')].slice(0,n);
      chars.forEach((ch,ci)=>{const cs=s+(fi*.12)+ci*.05;const show=t>=cs?ch:rnd(i*31+fi*7+ci);
        const col=fi===2&&r.red&&t>=cs?'#ff4d3d':fi===0?'#f2c94c':'#f4f4f0';cell(x0+ci*96,y,show===' '?'':show,col,t<cs?(t*16%1):0)})})});
  // footer: author row
  const fy=h-58;g.fillStyle='#9aa0a8';kfont(g,600,36);g.textAlign='left';g.textBaseline='middle';g.fillText('작성',80,fy);
  if(BS.foot){const ch=[...BS.foot];ch.forEach((c,ci)=>{const cs=BS.footT+ci*.07;const x=200+ci*64;g.fillStyle='#1b1c20';rr(g,x,fy-38,58,76,6);g.fill();
    g.fillStyle=BS.foot.includes('?')?'#ff4d3d':'#f4f4f0';kfont(g,800,52);g.textAlign='center';g.fillText(t>=cs?c:rnd(90+ci),x+29,fy+3)})}
  else{for(let ci=0;ci<5;ci++){const x=200+ci*64;g.fillStyle='#1b1c20';rr(g,x,fy-38,58,76,6);g.fill()}}
});
const BOARD=new THREE.Group();GB.add(BOARD);BOARD.position.set(BX,BY,BZ);BOARD.rotation.y=Math.PI;
{const frame=M(0x1a1b1e,.35,.6);const body=new THREE.Mesh(new THREE.BoxGeometry(BW+.16,BH+.16,.22),frame);body.castShadow=true;BOARD.add(body);
  const face=new THREE.Mesh(new THREE.PlaneGeometry(BW,BH),new THREE.MeshStandardMaterial({map:boardTex,emissive:0xffffff,emissiveMap:boardTex,emissiveIntensity:.55,roughness:.4}));face.position.z=.112;BOARD.add(face);
  for(const s of [-1,1]){const rod=new THREE.Mesh(new THREE.CylinderGeometry(.02,.02,1.2,8),M(0x222428,.4,.8));rod.position.set(s*1.6,BH/2+.6,0);BOARD.add(rod)}}
const boardLight=ptLight(GB,[BX,BY-.2,BZ-1.2],0xfff0c8,1.2,4,false);
// station clock (procedural, controllable hands)
const CLX=-3.55,CLY=3.0;let clockSec=0,clockMin=0,clockHr=0;
const clockTex=ctex(512,512,(g,w,h)=>{g.fillStyle='#f5f5f2';g.beginPath();g.arc(256,256,250,0,7);g.fill();g.fillStyle='#111';
  for(let i=0;i<60;i++){const a=i/60*Math.PI*2,l=i%5?18:44,wd=i%5?5:14;g.save();g.translate(256,256);g.rotate(a);g.fillRect(-wd/2,-236,wd,l);g.restore()}});
const CLOCK=new THREE.Group();GB.add(CLOCK);CLOCK.position.set(CLX,CLY,BZ-.02);CLOCK.rotation.y=Math.PI;
{const rim=new THREE.Mesh(new THREE.CylinderGeometry(.37,.37,.09,48),M(0x1c1d20,.3,.7));rim.rotation.x=Math.PI/2;rim.castShadow=true;CLOCK.add(rim);
  const fc=new THREE.Mesh(new THREE.CircleGeometry(.34,48),new THREE.MeshStandardMaterial({map:clockTex,roughness:.5,emissive:0xffffff,emissiveMap:clockTex,emissiveIntensity:.25}));fc.position.z=.046;CLOCK.add(fc)}
const hand=(len,wd,col,z)=>{const p=new THREE.Group();const m=new THREE.Mesh(new THREE.BoxGeometry(wd,len,.008),M(col,.4));m.position.y=len/2-.04;p.add(m);p.position.z=z;CLOCK.add(p);return p};
const HH=hand(.2,.035,0x111111,.055),HM=hand(.29,.024,0x111111,.062),HS=hand(.31,.008,0xd62828,.07);
function setClock(sec){HS.rotation.z=-sec/60*Math.PI*2;HM.rotation.z=-(sec/3600)*Math.PI*2-(47/60)*Math.PI*2;HH.rotation.z=-(11+47/60)/12*Math.PI*2-sec/43200*Math.PI*2}
// props
const mPay=await L('korean_public_payphone_01'),mBench=await L('modular_street_seating'),mBin=await L('metal_trash_can');
{const o=put(GB,mPay,[-1.35,.95,8.02],Math.PI,1.25,'pay',false);const o2=put(GB,mPay,[-.8,.95,8.02],Math.PI,1.25,'pay2',false)}
{const o=put(GB,mBench,[-10.3,0,7.55],Math.PI,.75,'bench',false)}
{const o=put(GB,mBin,[-12.6,0,7.7],Math.PI,.6,'bin',false)}
const stL=[[-9,3.6,6.5],[-5,3.6,6.5],[-1.5,3.6,5.5],[-6,3.6,2.5]].map(p=>ptLight(GB,p,0xeef4ff,5,9,false));
// people in the passage
const MINSU=PERSON(GB,'eric','b','stand');MINSU.position.set(-6.3,0,4.4);MINSU.rotation.y=0;
const BRIT=PERSON(GB,'nathan','d','stand');BRIT.position.set(-7.2,0,5.0);BRIT.rotation.y=0;
const COMM=[['sophia','b',-1],['claudia','c',1],['carla','a',-1],['nathan','c',1],['claudia','a',-1],['sophia','c',1]].map(([s,v,d],i)=>{const w=PERSON(GB,s,v,'stand');w.dir=d;w.lane=d>0?5.6:6.6;w.x0=-14+i*3.1;w.ph=i*.37;return w});
// my watch (smartwatch body + procedural band)
const mWatch=await L('x/sf_watch');
const watchTex=ctex(256,256,(g,w,h,sec)=>{sec=sec||0;g.fillStyle='#0a0a0c';g.fillRect(0,0,w,h);g.save();g.translate(128,128);g.strokeStyle='#e8e8e8';g.lineWidth=4;
  for(let i=0;i<12;i++){g.save();g.rotate(i/12*Math.PI*2);g.fillStyle='#e8e8e8';g.fillRect(-3,-112,6,i%3?14:26);g.restore()}
  const ang=a=>[Math.sin(a),-Math.cos(a)];let [x,y]=ang((10+12/60)/12*Math.PI*2);g.lineWidth=9;g.lineCap='round';g.beginPath();g.moveTo(0,0);g.lineTo(x*58,y*58);g.stroke();
  [x,y]=ang(12/60*Math.PI*2);g.lineWidth=6;g.beginPath();g.moveTo(0,0);g.lineTo(x*86,y*86);g.stroke();
  [x,y]=ang(Math.floor(sec)/60*Math.PI*2);g.strokeStyle='#ff9f1c';g.lineWidth=3;g.beginPath();g.moveTo(-x*16,-y*16);g.lineTo(x*100,y*100);g.stroke();g.fillStyle='#ff9f1c';g.beginPath();g.arc(0,0,7,0,7);g.fill();g.restore()});
const WATCH=new THREE.Group();GB.add(WATCH);
{const o=mWatch.scene.clone(true);let face=null;o.traverse(c=>{if(c.isMesh){c.castShadow=true;if(c.name.startsWith('Wrist_rubber')||c.name.startsWith('holder_rubber')||c.name.startsWith('Lock'))c.visible=false;
    if(c.material.name==='Screen_Watch_face_material'){c.material=new THREE.MeshBasicMaterial({map:watchTex,toneMapped:false});face=c}}});
  const inner=new THREE.Group();inner.add(o);o.updateMatrixWorld(true);const b=new THREE.Box3();o.traverse(c=>{if(c.isMesh&&c.visible)b.expandByObject(c)});const ce=b.getCenter(new THREE.Vector3());o.position.sub(ce);
  inner.scale.setScalar(.044/Math.max(.001,b.getSize(new THREE.Vector3()).y));inner.rotation.z=-Math.PI/2;WATCH.add(inner);WATCH.inner=inner;
  const band=new THREE.Mesh(new THREE.TorusGeometry(.036,.006,10,40),M(0x1a1a1c,.7));band.scale.set(1,1,1.9);WATCH.add(band);WATCH.band=band}
