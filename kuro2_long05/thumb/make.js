// node make.js : draws every thumbnail in T as a 1280x720 PNG next to this file
// l1 / l2: [text, colour w|r|y, size factor]; size1 / size2: letter height; W: widest a line may get; tag: small red label; man: sad man on the right
const {chromium}=require('playwright');const fs=require('fs');
const T={
 A:{tag:'1988년 도쿄, 택시 잡는 법',l1:[['일본','box',1.5],['  월급','w']],l2:[['28년간 ','w'],['4%','y',1.06],[' 올랐다','w']],size1:100,size2:196,W:1090},
 B:{man:1,l1:[['일본','box',1.5],['  돈 뿌리더니','w']],l2:[['30년 뒤 ','w'],['이 꼴','y']],size1:100,size2:196,W:722},
 C:{tag:'땅값 83% 폭락',l1:[['일본','box',1.5],['  잔치 끝났다','w']],l2:[['계산서','y'],['가 왔다','w']],size1:100,size2:196,W:1080}};
const OUT=process.env.OUT||'none',DIR=process.env.DIR||__dirname;
const K=1;    // 1 = letters as designed, smaller = narrower
const FONT='jilju/Jilju-Regular.woff2',TAG='jilju/Jilju-Regular.woff2'; // files in fonts/
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1280,height:720}});
for(const [k,t] of Object.entries(T)){
// OUT: 'none' = bare letters, 'colour' = white letters get a red edge and red letters a white edge
const line=(a,y,s,id)=>['o','f'].map(m=>m=='o'&&OUT=='none'?'':`<text class="${m} ${id}" data-y=${y} transform="translate(38 ${y}) scale(${K} 1)" font-size=${s} stroke-width=${m=='o'?s*.075+7:0}>${a.map(([x,c,z=1])=>x.split(/(\d+%?)/).filter(Boolean).map(q=>`<tspan font-size=${s*z*(/\d/.test(q)?1.1:1)} letter-spacing="${/\d\d/.test(q)?'.10em':'.015em'}" ${m=='o'?`stroke="${c=='w'?'#e3000f':'#fff'}"`:`fill="${c=='box'?'#fff':`url(#${c})`}" class="${c}"`}>${q}</tspan>`).join('')).join('')}</text>`).join('');
const h=`<style>@font-face{font-family:F;src:url(fonts/${FONT})}@font-face{font-family:G;src:url(fonts/${TAG})}*{margin:0}body{width:1280px;height:720px;overflow:hidden;background:#000;font-family:F}
.bg{position:absolute;inset:0;background:url(bg/bubble88_gemini.png) 50% ${t.man?53:38}%/100% auto;filter:contrast(1.14) saturate(1.32) brightness(1.1)}
.dim{filter:contrast(.95) saturate(1.25) brightness(.46);-webkit-mask-image:linear-gradient(180deg,#0000 54%,#000 63%)}
.man{position:absolute;right:-50px;bottom:0;height:500px;filter:contrast(1.1) saturate(.8) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 0 14px #000)}
.tag{font-family:G;position:absolute;right:24px;top:22px;background:#e8101c;color:#fff;font-size:58px;line-height:1;padding:12px 24px;transform:none;transform-origin:100% 0}
svg{position:absolute;inset:0}text{white-space:pre;letter-spacing:.015em;word-spacing:-.04em;stroke-linejoin:round;paint-order:stroke}.o{fill:none}</style>
<div class=bg></div><div class='bg dim'></div>${t.man?'<img class=man src=bg/despair_cut.png>':''}${t.tag?`<div class=tag>${t.tag}</div>`:''}
<svg viewBox="0 0 1280 720"><defs><linearGradient id=w x2=0 y2=1><stop offset=.55 stop-color="#fff"/><stop offset=1 stop-color="#e4e4e4"/></linearGradient><linearGradient id=y x2=0 y2=1><stop offset=.3 stop-color="#ffe23a"/><stop offset=1 stop-color="#ffc400"/></linearGradient><linearGradient id=r x2=0 y2=1><stop offset=.3 stop-color="#ff4a38"/><stop offset=1 stop-color="#ff1420"/></linearGradient></defs>${line(t.l1,496,t.size1,'a')}${line(t.l2,692,t.size2,'b')}</svg>`;
fs.writeFileSync(__dirname+'/_t.html','<!doctype html><meta charset=utf8>'+h);await p.goto('file://'+__dirname+'/_t.html');await p.evaluate(()=>document.fonts.ready);
// a line that is too long gets narrower, never shorter
await p.evaluate(([W,K])=>document.querySelectorAll('text').forEach(e=>{const w=e.getComputedTextLength()*K;if(w>W)e.setAttribute('transform',`translate(38 ${e.dataset.y}) scale(${K*W/w} 1)`)}),[t.W,K]);
// 'box' words sit on a red slab that leans like the letters
await p.evaluate(()=>document.querySelectorAll('.f .box').forEach(e=>{const t=e.closest('text'),n=[...t.textContent].length,k=e.textContent.length,a=t.getStartPositionOfChar(0).x,b=t.getEndPositionOfChar(k-1).x,z=+e.getAttribute('font-size');const r=document.createElementNS('http://www.w3.org/2000/svg','polygon'),q=.19,y0=-z*.86,y1=z*.11,P=z*.10;r.setAttribute('points',[[a-P-q*y0*.0+z*.12,y0],[b+P+z*.12,y0],[b+P-z*.06,y1],[a-P-z*.06,y1]].map(v=>v.join()).join(' '));r.setAttribute('fill','#e8000f');r.setAttribute('transform',t.getAttribute('transform'));t.before(r)}));
await p.screenshot({path:`${DIR}/${k}.png`})}fs.unlinkSync(__dirname+'/_t.html');await b.close()})();
