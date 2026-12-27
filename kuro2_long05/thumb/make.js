// node make.js : draws every thumbnail below as a 1280x720 PNG next to this file
const {chromium}=require('playwright');const path=require('path'),fs=require('fs');
// y: how far down the 4:3 photo the 16:9 crop starts (0..1), z: zoom, ox: horizontal origin
const T={
 A:{y:.53,z:1,ox:'50%',tag:'1988년 도쿄, 택시 잡는 법',l:[['일본인 월급','w']],b:[['28년간 ','w'],['4%','r'],[' 올랐다','w']],mb:1090},
 B:{y:.53,z:1,ox:'50%',tag:'',man:1,l:[['돈 뿌리던 일본','w']],b:[['30년 뒤 ','w'],['이 꼴','r']],mb:800},
 C:{y:.53,z:1,ox:'50%',tag:'땅값 83% 폭락',l:[['잔치는 끝났고','w']],b:[['계산서','r'],['가 왔다','w']],mb:1080}};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});
for(const [k,t] of Object.entries(T)){const s=a=>a.map(([x,c])=>`<i class=${c} data-t="${x}">${x}</i>`).join('');
const h=`<link rel=stylesheet href=fonts/bhs.css><style>*{margin:0;box-sizing:border-box}body{width:1280px;height:720px;overflow:hidden;background:#000;font-family:'Black Han Sans'}
.bg{position:absolute;inset:0;background:url(bg/bubble88_gemini.png) 50% ${t.y*100}%/100% auto;transform:scale(${t.z});transform-origin:${t.ox} 30%;filter:contrast(1.14) saturate(1.32) brightness(1.1)}
.sh{position:absolute;inset:0;background:linear-gradient(180deg,#0000 52%,#000b 74%,#000f 98%)}
.x{position:absolute;left:36px;bottom:12px;white-space:pre}
.man{position:absolute;right:-50px;bottom:0;height:500px;filter:contrast(1.1) saturate(.8) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 0 14px #000)}.tag{position:absolute;right:28px;top:24px;background:#e8101c;color:#fff;font-size:50px;line-height:1;padding:12px 20px 10px}
.l{font-size:96px;line-height:1.02}.b{font-size:158px;line-height:1.02;letter-spacing:-3px;transform-origin:0 100%}
i{font-style:normal;position:relative;-webkit-text-stroke:20px #000;paint-order:stroke fill;filter:drop-shadow(0 6px 8px #000c)}.w{color:#fff}.r{color:#ff1f1f}</style>
<div class=bg></div><div class=sh></div>${t.man?'<img class=man src=bg/despair_cut.png>':''}${t.tag?`<div class=tag>${t.tag}</div>`:''}<div class=x><div class=l>${s(t.l)}</div><div class=b><span>${s(t.b)}</span></div></div>`;
fs.writeFileSync(__dirname+'/_t.html','<!doctype html><meta charset=utf8>'+h);await p.goto('file://'+__dirname+'/_t.html');await p.evaluate(()=>document.fonts.ready);
await p.evaluate(mb=>{const e=document.querySelector('.b span'),w=e.getBoundingClientRect().width;document.querySelector('.b').style.fontSize=Math.min(186,158*mb/w)+'px'},t.mb);
await p.screenshot({path:path.join(__dirname,k+'.png')})}fs.unlinkSync(__dirname+'/_t.html');await b.close()})();
