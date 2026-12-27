// node make.js : draws every thumbnail in T as a 1280x720 PNG next to this file
// l1 / l2: [text, colour w|r]; size1 / size2: letter height; W: widest a line may get; tag: small red label; man: sad man on the right
const {chromium}=require('playwright');const fs=require('fs');
const T={
 A:{tag:'1988년 도쿄, 택시 잡는 법',l1:[['일본인 월급','w']],l2:[['28년간 ','w'],['4%','r'],[' 올랐다','w']],size1:104,size2:204,W:1080},
 B:{man:1,l1:[['돈 뿌리던 일본','w']],l2:[['30년 뒤 ','w'],['이 꼴','r']],size1:104,size2:204,W:790},
 C:{tag:'땅값 83% 폭락',l1:[['잔치는 끝났고','w']],l2:[['계산서','r'],['가 왔다','w']],size1:104,size2:204,W:1080}};
const K=.80; // how narrow the letters are drawn
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1280,height:720}});
for(const [k,t] of Object.entries(T)){
const line=(a,y,s,id)=>['o','f'].map(m=>`<text class="${m} ${id}" data-y=${y} transform="translate(30 ${y}) scale(${K} 1)" font-size=${s} stroke-width=${m=='o'?s*.12+8:s*.018}>${a.map(([x,c])=>`<tspan ${m=='o'?'':`fill="url(#${c})" stroke="url(#${c})"`}>${x}</tspan>`).join('')}</text>`).join('');
const h=`<link rel=stylesheet href=fonts/900.css><style>*{margin:0}body{width:1280px;height:720px;overflow:hidden;background:#000;font-family:'Noto Sans KR';font-weight:900}
.bg{position:absolute;inset:0;background:url(bg/bubble88_gemini.png) 50% ${t.man?53:45}%/100% auto;filter:contrast(1.14) saturate(1.32) brightness(1.1)}
.man{position:absolute;right:-50px;bottom:0;height:500px;filter:contrast(1.1) saturate(.8) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 0 14px #000)}
.tag{position:absolute;right:24px;top:22px;background:#e8101c;color:#fff;font-size:58px;line-height:1;letter-spacing:-.055em;word-spacing:.02em;padding:9px 24px 15px;transform:scaleX(.86);transform-origin:100% 0}
svg{position:absolute;inset:0}text{white-space:pre;letter-spacing:-.05em;word-spacing:.02em;stroke-linejoin:round;paint-order:stroke}.o{fill:#000;stroke:#000;filter:drop-shadow(0 5px 9px #000)}</style>
<div class=bg></div>${t.man?'<img class=man src=bg/despair_cut.png>':''}${t.tag?`<div class=tag>${t.tag}</div>`:''}
<svg viewBox="0 0 1280 720"><defs><linearGradient id=w x2=0 y2=1><stop offset=.55 stop-color="#fff"/><stop offset=1 stop-color="#e4e4e4"/></linearGradient><linearGradient id=r x2=0 y2=1><stop offset=.3 stop-color="#ff3527"/><stop offset=1 stop-color="#e00010"/></linearGradient></defs>${line(t.l1,494,t.size1,'a')}${line(t.l2,684,t.size2,'b')}</svg>`;
fs.writeFileSync(__dirname+'/_t.html','<!doctype html><meta charset=utf8>'+h);await p.goto('file://'+__dirname+'/_t.html');await p.evaluate(()=>document.fonts.ready);
// a line that is too long gets narrower, never shorter
await p.evaluate(([W,K])=>document.querySelectorAll('text').forEach(e=>{const w=e.getComputedTextLength()*K;if(w>W)e.setAttribute('transform',`translate(30 ${e.dataset.y}) scale(${K*W/w} 1)`)}),[t.W,K]);
await p.screenshot({path:`${__dirname}/${k}.png`})}fs.unlinkSync(__dirname+'/_t.html');await b.close()})();
