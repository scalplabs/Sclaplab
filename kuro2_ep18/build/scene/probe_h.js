const {chromium}=require('playwright');const fs=require('fs'),path=require('path');const ROOT=process.cwd();
(async()=>{const b=await chromium.launch({args:(process.env.CARGS||'').split(' ').filter(Boolean)});const p=await b.newPage({viewport:{width:1350,height:1080}});
p.on('console',m=>{const s=m.text();if(!/GPU stall/.test(s))console.log('LOG',s.slice(0,200))});p.on('crash',()=>console.log('PAGE CRASH'));p.on('pageerror',e=>console.log('ERR',e.message));
await p.route('http://local.test/**',async r=>{const f=path.join(ROOT,decodeURIComponent(new URL(r.request().url()).pathname));if(!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream',path:f});});
await p.goto('http://127.0.0.1:8765/'+process.env.SCENE);await p.waitForFunction('window.ready===true',null,{timeout:900000});
for(const t of process.env.TIMES.split(',').map(Number)){const t0=Date.now();try{await Promise.race([p.evaluate(t=>window.renderAt(t),t),new Promise((_,j)=>setTimeout(()=>j(new Error('TIMEOUT')),60000))]);await p.screenshot({path:`${process.env.OUT}/p_${t}.jpg`,type:'jpeg',quality:90,timeout:180000});console.log('OK',t,Date.now()-t0)}catch(e){console.log('FAIL',t,e.message.slice(0,200));break}}
await b.close()})();
