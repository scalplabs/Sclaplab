// usage: node shots.js still OUT t1,t2,..        stills
//        WORKERS=3 node shots.js clip OUT id1,id2,..|all   one mp4 per shot (skips clips that exist)
//        node shots.js time OUT t                      time one frame, repeated
const {chromium}=require('playwright');const fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const ROOT=__dirname,TYPES={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.otf':'font/otf','.json':'application/json','.glb':'model/gltf-binary','.gltf':'model/gltf+json','.bin':'application/octet-stream','.hdr':'application/octet-stream','.wasm':'application/wasm'};
const SCENE=process.env.SCENE||'l5/scene.html',FPS=30,TOTAL=+(process.env.TOTAL||0);
async function open(){const b=await chromium.launch({args:['--js-flags=--max-old-space-size=6000']});const p=await b.newPage({viewport:{width:1920,height:1080}});
  p.on('console',m=>{if(/GPU stall/.test(m.text()))return;if(m.type()==='error'||m.type()==='warning'||process.env.LOG)console.log('LOG',m.text().slice(0,400))});p.on('pageerror',e=>console.log('ERR',e.message.slice(0,400)));
  await p.route('http://local.test/**',async r=>{const f=path.join(ROOT,decodeURIComponent(new URL(r.request().url()).pathname));if(!f.startsWith(ROOT)||!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:TYPES[path.extname(f)]||'application/octet-stream',body:fs.readFileSync(f)})});
  await p.goto('http://local.test/'+SCENE);await p.waitForFunction('window.ready===true',null,{timeout:180000});return {b,p}}
const grab=async(p,t,q)=>Buffer.from((await p.evaluate(([t,q])=>window.grab(t,q),[t,q])).split(',')[1],'base64');
(async()=>{const [,,mode,out,arg]=process.argv;fs.mkdirSync(out,{recursive:true});const W=+(process.env.WORKERS||3);
  if(mode==='still'){const T=arg.split(',').map(Number).sort((a,b)=>a-b);const n=Math.min(W,T.length);await Promise.all([...Array(n)].map(async(_,w)=>{const L=T.slice(Math.floor(w*T.length/n),Math.floor((w+1)*T.length/n));const {b,p}=await open();for(const t of L){try{fs.writeFileSync(`${out}/t_${t.toFixed(2).padStart(6,'0')}.jpg`,await grab(p,t,.93))}catch(e){console.log('FAIL',t,String(e).slice(0,500))}}await b.close()}));return}
  if(mode==='time'){const {b,p}=await open();const t=+arg;await grab(p,t,.9);const n=+(process.env.N||6);let s=Date.now();for(let i=0;i<n;i++)await grab(p,t+i/30,.9);console.log('ms/frame',(Date.now()-s)/n);await b.close();return}
  let q=null,tab=null;const run=async()=>{while(true){const {b,p}=await open();if(!tab){tab=await p.evaluate(()=>window.shotTable());q=(arg==='all'?tab.map(x=>x[0]):arg.split(',')).filter(id=>!fs.existsSync(`${out}/${id}.mp4`))}
      let n=0;while(q.length&&n<+(process.env.PER||4)){const id=q.shift();n++;const i=tab.findIndex(x=>x[0]===id);const f0=Math.ceil(tab[i][1]*FPS-1e-6),f1=i+1<tab.length?Math.ceil(tab[i+1][1]*FPS-1e-6):Math.ceil(TOTAL*FPS);const tmp=`${out}/${id}.part.mp4`;const t0=Date.now();
        const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r',''+FPS,'-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-r',''+FPS,tmp],{stdio:['pipe','inherit','inherit']});const done=new Promise(r=>ff.on('close',r));
        try{for(let f=f0;f<f1;f++){const j=await grab(p,f/FPS,.95);if(!ff.stdin.write(j))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();const c=await done;if(c===0)fs.renameSync(tmp,`${out}/${id}.mp4`);console.log(id,f1-f0,'frames',((Date.now()-t0)/1000).toFixed(0)+'s',new Date().toISOString().slice(11,19))}catch(e){console.log('FAIL',id,String(e).slice(0,300));ff.kill();break}}
      await b.close();if(!q.length)return}};
  const L=[run()];while(!tab)await new Promise(r=>setTimeout(r,200));for(let w=1;w<W;w++)if(q.length)L.push(run());await Promise.all(L)})();
