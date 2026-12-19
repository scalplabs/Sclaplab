// Renders a scene frame by frame with several browsers in parallel. Files are served from this folder via page.route.
// usage: SCENE=scene6.html WORKERS=4 node render.js full outdir   |   TIMES=0.4,1.3 node render.js test outdir
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = __dirname;
const TYPES = {'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.otf':'font/otf','.json':'application/json','.glb':'model/gltf-binary','.gltf':'model/gltf+json','.bin':'application/octet-stream','.hdr':'application/octet-stream'};
async function worker(jobs, out) {
  const b = await chromium.launch({args:['--no-proxy-server','--js-flags=--max-old-space-size=8000']});
  const p = await b.newPage({viewport: {width: +(process.env.VW||1440), height: +(process.env.VH||1080)}, deviceScaleFactor: 1});
  p.on('console',m=>{if(process.env.LOG)console.log('LOG',m.text())});p.on('pageerror', e => console.log('ERR', e.message));
  await p.route('http://local.test/**', async r => {
    const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) return r.fulfill({status: 404, body: ''});
    r.fulfill({status: 200, contentType: TYPES[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f)});
  });
  await p.goto('http://127.0.0.1:8765/' + (process.env.SCENE || 'scene2.html'));
  await p.waitForFunction('window.ready===true', null, {timeout: 900000});
  for (const [k, t] of jobs) {
    await p.evaluate(t => window.renderAt(t), t);
    await p.screenshot({path: `${out}/f_${String(k).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 95, timeout: 180000});
    if (k % 25 === 0) console.log('frame', k, new Date().toISOString().slice(11, 19));
  }
  await b.close();
}
(async () => {
  const [, , mode, out] = process.argv;
  fs.mkdirSync(out, {recursive: true});
  const times = mode === 'test' ? (process.env.TIMES||'').split(',').map(Number) : process.env.RANGES.split(',').flatMap(r=>{const [a,b]=r.split('-').map(Number);return [...Array(Math.round((b-a)*30)).keys()].map(i=>a+i/30)});
  const jobs = times.map((t, k) => [k, t]).filter(([k]) => !fs.existsSync(`${out}/f_${String(k).padStart(5, '0')}.jpg`));
  const n = Math.max(1, +(process.env.WORKERS || 1));
  const parts = [...Array(n)].map((_, w) => jobs.filter((_, i) => i % n === w));
  const CH=+(process.env.CHUNK||150);
  await Promise.all(parts.map(async j => { for (let i=0;i<j.length;i+=CH){ const c=j.slice(i,i+CH).filter(([k])=>!fs.existsSync(`${out}/f_${String(k).padStart(5,'0')}.jpg`)); if(!c.length) continue; try{ await worker(c,out); }catch(e){ console.log('WORKER ERR', String(e).slice(0,200)); } } }));
})();
