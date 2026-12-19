/* ================= EP18 shots ================= */
const shotAt=t=>SH.filter(s=>s[0]<=t).pop();
const labC=(x,y,t,s,a,col='#fff',bg=0,fs=54)=>`<div class="lab" style="left:${x}px;top:${y}px;opacity:${a};${bg?'background:rgba(8,8,10,.5);padding:10px 26px 8px;border-radius:6px;':''}"><div class="t" style="font-size:${fs}px;color:${col};text-shadow:0 2px 8px rgba(0,0,0,.9)">${t}</div><div class="u" style="background:${col}"></div><div class="s" style="font-size:26px;color:#e8e8e8;text-shadow:0 2px 6px rgba(0,0,0,.9)">${s}</div></div>`;
const labS=(x,y,t,s,a,col='#fff')=>`<div class="lab" style="left:${x}px;top:${y}px;opacity:${a}"><div class="t" style="font-size:36px;color:${col};text-shadow:0 2px 8px rgba(0,0,0,.95)">${t}</div><div class="u" style="background:${col}"></div><div class="s" style="font-size:20px;color:#eee;text-shadow:0 2px 6px rgba(0,0,0,.95)">${s}</div></div>`;
const CRS=(p,u)=>{const n=p.length-1;const q=Math.min(n-1e-6,Math.max(0,u*n));const i=Math.floor(q),k=q-i;const P0=p[Math.max(0,i-1)],P1=p[i],P2=p[i+1],P3=p[Math.min(n,i+2)];return P1.map((_,j)=>.5*(2*P1[j]+(-P0[j]+P2[j])*k+(2*P0[j]-5*P1[j]+4*P2[j]-P3[j])*k*k+(-P0[j]+3*P1[j]-3*P2[j]+P3[j])*k*k*k))};
const eo=k=>1-Math.pow(1-c01(k),3),eio=k=>{k=c01(k);return k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2};
const headW=(w,dy=0)=>{const h=w.B.head.getWorldPosition(new THREE.Vector3());return [h.x,h.y+dy,h.z]};
const W3=(cam,p)=>{const v=new THREE.Vector3(...p).project(cam);return [(v.x*.5+.5)*W,(-v.y*.5+.5)*H,v.z<1]};
function camW(cam,pos,look,fov,near=.3,far=40000){cam.fov=fov;cam.near=near;cam.far=far;cam.position.set(...pos);cam.lookAt(...look);cam.updateProjectionMatrix();cam.updateMatrixWorld(true)}
// handheld drift (metres / radians), seeded
const shake=(t,a)=>[hh(t,1.3,a),hh(t+7,1.1,a*.7),hh(t+3,1.7,a*.5)];
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
function walker(w,x,z,ry,t,ph,head,gy){w.visible=true;P.reset(w);P.POSES.stand(w);const b=walkP(w,t/1.05+ph);if(head)P.aim(w,'neck','head',head);w.position.set(x,0,z);w.rotation.y=ry;P.ground(w,gy??0);w.position.y+=b*.3;w.updateMatrixWorld(true)}
// generic messenger card on the overlay
const PH_W=600,PH_H=1084;const phC=document.createElement('canvas');phC.width=PH_W;phC.height=PH_H;const phG=phC.getContext('2d');
PEOPLE['민수']=3;PEOPLE['지은']=4;PEOPLE['현우']=2;
function phoneDraw(x,y,sc,msgs,title){chatApp(phG,PH_W,PH_H,msgs,'',false,0,title);
  ov.save();ov.translate(x,y);ov.scale(sc,sc);ov.shadowColor='rgba(0,0,0,.55)';ov.shadowBlur=40;ov.fillStyle='#111';rr(ov,-PH_W/2-16,-PH_H/2-16,PH_W+32,PH_H+32,54);ov.fill();ov.shadowBlur=0;
  rr(ov,-PH_W/2,-PH_H/2,PH_W,PH_H,40);ov.clip();ov.drawImage(phC,-PH_W/2,-PH_H/2);ov.restore()}
// cinematic bars + grade on the overlay (thin, so 5:4 keeps its picture)
function vign(a=.55){const g=ov.createRadialGradient(W/2,H/2,H*.35,W/2,H/2,H*.85);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${a})`);ov.fillStyle=g;ov.fillRect(0,0,W,H)}

const WE=(id,w,n=0)=>{const s=TL.segments.find(x=>x.id===id);const m=s.words.filter(x=>x.w.replace(/[.,?!"']/g,'')===w.replace(/[.,?!"']/g,''))[n];return m?m.s:s.start};
const SH=[[0,'S1'],[SG.p02-.1,'S2'],[SG.p03-.1,'S3'],[SG.p04-.1,'S4'],[SG.p05-.1,'S5'],[SG.p06-.1,'S6'],[SG.p07-.1,'S7'],[SG.p08-.1,'S8'],[SG.p09-.1,'S9'],[SG.p10-.1,'S10']];
const HX=300,HZ=23.2,HY=groundAt(HX,HZ);                 // hero's spot: south sidewalk of the spine, between IFC and Parc1
const BX=Number(Q.get('bx')||300),BZ=Number(Q.get('bz')||-699);const BY=groundAt(BX,BZ);   // river bench (north bank)
console.log('GROUND hero',HY.toFixed(2),'bench',BY.toFixed(2));
const CROWDP=[[0,21.4,1,1.25],[1,24.6,-1,1.15],[2,22.3,1,1.35],[3,24.0,-1,1.2],[4,21.8,-1,1.3],[5,23.6,1,1.1],[6,22.6,-1,1.25],[7,24.4,1,1.3]];
function crowd(t,clear=4){CROWDP.forEach(([i,z,d,v],k)=>{let x=HX-60+((k*37+d*t*v)%120+120)%120;if(Math.abs(x-HX)<clear&&Math.abs(z-HZ)<2)x+=clear*2*Math.sign(x-HX||1);walker(CROWD[i],x,z,d>0?Math.PI/2:-Math.PI/2,t,k*.37,null,HY)})}
const hideAll=()=>{HERO.visible=false;CROWD.forEach(w=>w.visible=false);LAMBO.visible=false;PORS.visible=false;BENCH.visible=false;CUP.visible=false;PHONE.visible=false};
function heroStand(t,x,z,ry,head){HERO.visible=true;HERO.position.set(x,0,z);HERO.rotation.y=ry;HERO.gy=HY;standAt(HERO,t,2,head)}
function heroPhone(t){heroStand(t,HX,HZ,Math.PI,[0,1,.55]);const f=new THREE.Vector3(Math.sin(HERO.rotation.y),0,Math.cos(HERO.rotation.y));
  const T=HERO.B.spine_03.getWorldPosition(new THREE.Vector3()).add(f.clone().multiplyScalar(.3)).add(new THREE.Vector3(-.05,.02,0));
  ik2(HERO,'r',T,new THREE.Vector3(1,-1,0));const hp=HERO.B.hand_r.getWorldPosition(new THREE.Vector3());PHONE.visible=true;PHONE.position.copy(hp).add(new THREE.Vector3(0,.03,0));PHONE.rotation.set(-1.0,HERO.rotation.y,0,'YXZ')}

window.renderAt=async t=>{
  ov.clearRect(0,0,W,H);let html='';camA.clearViewOffset();
  const [s0,sh]=shotAt(t);const tN=t-s0;let f=60,ap=0,tr='none';
  hideAll();TRAF.at({traffic:{t:t+12,loop:true}});
  const look=['S7','S8'].includes(sh)?'dusk':sh==='S9'?'dusk':sh==='S10'?'blue':'gold';
  const L=lookSet(look,sh==='S9'?eio(tN/4):0,sh==='S9'?'blue':null);
  if(sh==='S1'){ // drone over the Han, diving toward the towers
    const u=eio(tN/(SG.p02-.1));const pos=CRS([[1500,300,-1900],[1150,200,-1350],[780,140,-850],[560,115,-480]],u);
    const lk=lv([360,120,-100],[330,120,40],u);camW(camA,pos,lk,lerp(42,34,u),2,60000);sunAround([400,0,-200],700,L);f=2000;ap=0;
    const k=c01((t-WE('p01','르상티망이라는')+.1)/.5)*c01((SG.p02-.25-t)/.25);
    const ki=c01((t-WE('p01','르상티망이라는')+.1)/.9),sc=lerp(1.18,1,eo(ki)),ls=lerp(34,10,eo(ki));
    ov.fillStyle=`rgba(0,0,0,${.5*k})`;ov.fillRect(0,0,W,H);{const g=ov.createLinearGradient(0,330,0,700);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.5,`rgba(0,0,0,${.45*k})`);g.addColorStop(1,'rgba(0,0,0,0)');ov.fillStyle=g;ov.fillRect(0,330,W,370)}
    html+=`<div style="position:absolute;left:0;width:${W}px;top:360px;text-align:center;opacity:${k};transform:scale(${sc});transform-origin:50% 120px;font-family:P,sans-serif">
      <div style="font-size:150px;font-weight:900;letter-spacing:${ls}px;color:#fff;text-shadow:0 0 40px rgba(255,190,90,.55),0 6px 24px rgba(0,0,0,.95);line-height:1">Ressentiment</div>
      <div style="margin:26px auto 22px;width:${lerp(0,560,eo(ki))}px;height:5px;background:#ffb347;box-shadow:0 0 18px #ffb347"></div>
      <div style="font-size:64px;font-weight:700;letter-spacing:18px;color:#ffcf7a;text-shadow:0 4px 16px rgba(0,0,0,.95)">르상티망</div></div>`}
  else if(sh==='S2'){ // car-to-car: tracking a Lamborghini, then the camera stops and finds him on the kerb
    const cx=228+15*tN;LAMBO.visible=true;LAMBO.position.set(cx,0,14.5);LAMBO.rotation.y=Number(Q.get('lr')||0);
    PORS.visible=true;PORS.position.set(cx-14,0,10.9);PORS.rotation.y=Math.PI/2;
    const T_TURN=WE('p02','깎아내리는')-.2;const kt=eio((t-T_TURN)/.9);
    const hl=[cx-HX,0,14.5-HZ];const n=Math.hypot(hl[0],hl[2]);
    heroStand(t,HX,HZ,lerp(Math.PI,.35,kt),kt<.3?[hl[0]/n*.7,1,hl[2]/n*.7+.05]:[0,1,.15]);crowd(t,5);
    const TS=2.3;const camX=228+15*Math.min(tN,TS)-2.8;const sk=shake(t,.015);
    const carL=[cx+.6,.75,14.5],heroL=headW(HERO,-.15);const v=eio((tN-TS)/1.3);
    camW(camA,[camX+sk[0],.62+sk[1],10.9],lv(carL,heroL,v),lerp(30,7.5,v),.1,60000);sunAround([HX,0,HZ],80,L);
    f=lerp(dist(camA.position.toArray(),carL),dist(camA.position.toArray(),heroL),v);ap=lerp(.0012,.0016,v)}
  else if(sh==='S3'){ // over the phone: friends doing well, and the line he adds
    heroPhone(t);crowd(t,4);const sk=shake(t,.008);
    camW(camA,[HX-.95+sk[0],1.5+sk[1],HZ-1.95],[HX-.05,1.42,HZ],32,.05,60000);sunAround([HX,0,HZ],40,L);f=2.1;ap=.0028;
    const T0=WE('p03','잘나가는')-.25,T1=WE('p03','부자들')-.1,T2=WE('p03','한마디')-.35;const pk=eo((t-T0)/.35);
    const ms=[[T0+.1,'나 이번에 팀장 됐다 ㅎㅎ','민수'],[T0+.55,'헐 대박 축하해!!','지은'],[T1,'민수 여의도에 집도 샀대','현우'],[T2,'운이 좋았네 ㅋㅋ',null]];
    const M_=[{date:'오늘'}];ms.forEach(([d,tx,who])=>{if(t>d)M_.push(who?{who,txt:tx,time:'오후 5:41',k:c01((t-d)/.2)}:{me:1,txt:tx,time:'오후 5:42',k:c01((t-d)/.2)})});
    if(pk>0)phoneDraw(1020,lerp(1500,560,pk),.6,M_,'동기 모임 4');
    if(t>WE('p03','한숨')-.05)html+=labS(330,250,'하…','',c01((t-WE('p03','한숨'))/.3)*c01((T1-t)/.3),'#cfd6dc')}
  else if(sh==='S4'){ // long lens across eight lanes: traffic keeps cutting between us and him
    heroStand(t,HX,HZ,Math.PI,[0,1,lerp(.15,.45,eio(tN/3))]);crowd(t,4);
    const u=eio(tN/4.4);const sk=shake(t,.004);const hd=headW(HERO,-.25);
    camW(camA,[HX+7+sk[0],1.45+sk[1],-24],[hd[0],hd[1]-lerp(.2,.05,u),hd[2]],lerp(8.5,6,u),1,60000);sunAround([HX,0,HZ],60,L);f=dist(camA.position.toArray(),hd);ap=.0009;
    const [x,y]=W3(camA,hd);
    if(t>WE('p04','부러움과')-.05)html+=labS(x-260,y+40,'부러움','',c01((t-WE('p04','부러움과'))/.3),'#ffd36b');
    if(t>WE('p04','초라함')-.05)html+=labS(x+260,y+40,'초라함','',c01((t-WE('p04','초라함'))/.3),'#9fc3ff');
    if(t>WE('p04','닿지')-.05)html+=labC(675,150,'닿지 못한 우리','',c01((t-WE('p04','닿지'))/.3),'#fff',1)}
  else if(sh==='S5'){ // whip and crash zoom onto the screen: Nietzsche
    heroStand(t,HX,HZ,Math.PI,[0,1,-.25]);crowd(t,4);const T_N=WE('p05','니체는');const z=eo((t-T_N+.05)/.35);
    const cp=[HX+3.5,1.7,HZ+3];const lk=lv(headW(HERO,.1),[LED.position.x,LED.position.y,LED.position.z],eio((t-SG.p05+.1)/.5));
    camW(camA,cp,lk,lerp(62,21,z),.3,60000);sunAround([HX,0,0],90,L);f=z>.5?dist(cp,LED.position.toArray()):2;ap=z>.5?.0004:.001;flash(t,T_N-.08,'whip');
    if(t>T_N+.3)html+=labS(1040,780,'프리드리히 니체','(1844–1900)',c01((t-T_N-.3)/.3)*c01((WE('p05','이길')-t)/.2),'#fff');
    if(t>WE('p05','이길')-.05)html+=labC(675,150,'이길 수 없는 사람은','상대를 나쁘게 만들어 버틴다 · 『도덕의 계보』, 1887',c01((t-WE('p05','이길'))/.3),'#ffd36b',1)}
  else if(sh==='S6'){ // crane up off his face until he is one dot in the city
    heroStand(t,HX,HZ,Math.PI,[0,1,.35]);crowd(t,4);const u=eio(tN/3.5);
    const hd=headW(HERO,-.05);const pos=CRS([[HX-.25,1.62,HZ-1.3],[HX-2,6,HZ-6],[HX-16,50,HZ-26],[HX-40,130,HZ-55]],u);
    camW(camA,pos,lv(hd,[HX,0,HZ],eio((tN-.4)/2.6)),lerp(34,42,u),.1,60000);sunAround([HX,0,HZ],lerp(30,250,u),L);f=dist(pos,hd);ap=lerp(.0022,0,u);
    if(t<WE('p06','나를')-.05)html+=labC(675,150,'남이 아니라','',c01((t-WE('p06','남이'))/.3)*c01((WE('p06','나를')-t)/.2),'#cfd6dc',1);
    else html+=labC(675,150,'나를 향한 실망','',c01((t-WE('p06','나를'))/.3),'#ff6a5a',1)}
  else if(sh==='S7'||sh==='S8'){ // dusk, the river bench
    BENCH.visible=true;BENCH.position.set(BX,BY,BZ);BENCH.rotation.y=Math.PI;
    HERO.visible=true;HERO.position.set(BX,0,BZ+.05);HERO.rotation.y=Math.PI;HERO.sy=BY+.47;
    const lift=sh==='S8'?eio((t-WE('p08','압니다')+.4)/.9):0;sitAt(HERO,t,2,[0,1,lerp(.5,.12,lift)]);
    CUP.visible=true;CUP.position.set(BX+.42,BY+.47,BZ-.05);
    if(sh==='S7'){const u=eio(tN/5.3);const pos=lv([BX-2.4,1.55,BZ+4.8],[BX-1.6,1.3,BZ+3.2],u);
      camW(camA,pos,[BX+12,3.5,BZ-60],34,.1,60000);sunAround([BX,0,BZ],40,L);f=dist(pos,[BX,1.1,BZ]);ap=.0012;
      if(t>WE('p07','요즘은')-.05)html+=labS(840,330,'저만 제자리','',c01((t-WE('p07','요즘은'))/.3),'#ffd36b')}
    else{const u=eio(tN/5);const hd=headW(HERO,-.02);const pos=lv([BX+.9,1.2,BZ-2.6],[BX+.45,1.25,BZ-1.35],u);
      camW(camA,pos,hd,lerp(30,24,u),.05,60000);sunAround([BX,0,BZ],20,L);const rk=eio((tN-.6)/1.2);f=lerp(600,dist(pos,hd),rk);ap=lerp(.0006,.0024,rk);
      if(t>WE('p08','원하던')-.05)html+=labS(1000,300,'사실 원하던 것','',c01((t-WE('p08','원하던'))/.3),'#ffd36b')}}
  else if(sh==='S9'){ // he gets up and walks back toward the towers; steadicam behind him
    const k=tN;const hz=BZ+.6+1.25*Math.max(0,k-.3);BENCH.visible=true;BENCH.position.set(BX,BY,BZ);BENCH.rotation.y=Math.PI;CUP.visible=true;CUP.position.set(BX+.42,BY+.47,BZ-.05);
    walker(HERO,BX,hz,0,t,0,[0,1,.08],groundAt(BX,hz));const sk=shake(t,.02);
    const pos=[BX-.6+sk[0],1.55+sk[1],hz-3.2];camW(camA,pos,[BX+.3,1.4,hz+6],38,.1,60000);sunAround([BX,0,hz],40,L);f=3.3;ap=.0012;
    if(t>WE('p09','솔직해지고')-.05)html+=labS(675,250,'아, 나도 저게 갖고 싶구나','',c01((t-WE('p09','솔직해지고'))/.3),'#fff')}
  else{ // S10: the drone pulls away; the whole island in blue hour
    const hz=BZ+.6+1.25*(tN+3.9);walker(HERO,BX,hz,0,t,0,[0,1,.08],groundAt(BX,hz));const u=eio(tN/(TL.total-s0));
    const pos=CRS([[BX-.8,2.2,hz-4],[BX-6,60,hz-40],[BX-40,220,hz-260],[BX-120,420,hz-800]],u);
    camW(camA,pos,lv([BX,1.2,hz+3],[380,60,0],eio((tN-.2)/2.2)),lerp(36,42,u),.2,60000);sunAround([BX,0,hz],lerp(30,900,u),L);f=dist(pos,[BX,1,hz]);ap=lerp(.0015,0,u*3);
    if(t>WE('p10','깎아내린')-.05&&t<VEND+.2)html+=labC(675,150,'당신이 깎아내린 그것',t>WE('p10','원하는')-.05?'어쩌면 가장 원하는 것':'',c01((t-WE('p10','깎아내린'))/.3)*c01((VEND+.2-t)/.3),'#ffd36b',1)}
  if(tr!=='none')flash(t,s0,tr);shoot(camA,f,ap);applyTR();vign(.5);
  labs.innerHTML=html;
  const ph=PH.filter(p=>p[0].s-.05<=t).pop();const lineEnd=ph?ph[ph.length-1].e:0;const nextStart=(PH[PH.indexOf(ph)+1]||[{s:99}])[0].s;
  if(ph&&t<Math.min(nextStart,lineEnd+1.0)){const a=c01((t-ph[0].s+.05)/.08);
    sub.innerHTML=`<span style="opacity:${a};transform:translateY(${((1-a)*10).toFixed(1)}px);color:#fff;-webkit-text-stroke:7px rgba(0,0,0,.72);text-shadow:0 3px 12px rgba(0,0,0,.7)">${ph.map(w=>w.w).join(' ')}</span>`}else sub.innerHTML='';
  const e=c01((t-VEND-.4)/.4);endc.style.opacity=e;endc.style.background=`rgba(0,0,0,${.6*e})`;
};
const PH=[];for(const l of TL.segments){let cur=[],n=0;l.words.forEach((w,i)=>{cur.push(w);n+=w.w.length;const last=i===l.words.length-1;
  if(last||(/[,.?"]$/.test(w.w)&&n>=6&&l.words.slice(i+1).reduce((a,x)=>a+x.w.length,0)>=5)||n>=17){PH.push(cur);cur=[];n=0}})}
await new Promise(r=>setTimeout(r,800));console.log('READY',performance.now()|0);window.ready=true;
</script></body></html>
