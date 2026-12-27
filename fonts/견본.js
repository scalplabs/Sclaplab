// node 견본.js : 목록.json의 글꼴을 전부 한 장(견본.png)에 그린다
const {chromium}=require('playwright');const fs=require('fs');const D=JSON.parse(fs.readFileSync(__dirname+'/목록.json'));
const w=x=>/^\d+$/.test(x)?+x:400;
const L=Object.entries(D).map(([i,d])=>[i,d.이름,[...d.파일].sort((a,b)=>w(b[1])-w(a[1]))[0][0]]);
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1800,height:200}});
fs.writeFileSync(__dirname+'/_s.html',`<!doctype html><meta charset=utf8><style>${L.map(([i,,f])=>`@font-face{font-family:f${i};src:url("files/${f}")}`).join('')}
body{margin:16px;background:#17181b;color:#fff;display:grid;grid-template-columns:repeat(4,1fr);gap:8px}div{background:#24262b;padding:8px 14px;overflow:hidden;white-space:nowrap}b{display:block;font:14px sans-serif;color:#ffd84a}span{font-size:44px;line-height:1.25}i{font-style:normal;color:#ff3b30}</style>${L.map(([i,n])=>`<div><b>${n}</b><span style="font-family:f${i}">30년 뒤 <i>이 꼴</i> 4%</span></div>`).join('')}`);
await p.goto('file://'+__dirname+'/_s.html');await p.evaluate(()=>document.fonts.ready);
console.log('안 열린 글꼴:',await p.evaluate(()=>[...document.fonts].filter(f=>f.status!='loaded').map(f=>f.family)));
await p.screenshot({path:__dirname+'/견본.png',fullPage:true});fs.unlinkSync(__dirname+'/_s.html');await b.close()})();
