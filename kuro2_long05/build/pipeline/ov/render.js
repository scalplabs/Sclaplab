// node ov/render.js : draws only the shots whose text changed. Out: ov/out/<글씨|자막>/<id>/NNNN.png + list.txt (ffconcat)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),crypto=require('crypto');const P=path.join(__dirname,'..'),E=path.join(P,'../../edit'),FPS=30;
const TL=JSON.parse(fs.readFileSync(P+'/l5/timeline.json')),S=TL.segments,F0=i=>i<S.length?(i?Math.ceil(S[i].start*FPS-1e-6):0):Math.ceil(TL.total*FPS);
const only=process.argv[2]?process.argv[2].split(','):null;
const cue=(s,v)=>{if(v==null)return null;if(typeof v==='number')return s.start+v;const m=/^(.*?)([+-]\d+(?:\.\d+)?)?$/.exec(v);const w=s.words.find(x=>x.w.includes(m[1]));if(!w){console.log('단어를 못 찾음:',s.id,v);return s.start}return w.s+(+(m[2]||0))};
const T=s=>{const [h,m,x]=s.trim().replace(',','.').split(':');return h*3600+m*60+ +x};
const srt=fs.readFileSync(E+'/자막.srt','utf8').replace(/\r/g,'').trim().split(/\n\n+/).map(b=>{const l=b.split('\n');const [a,z]=l[1].split('-->').map(T);return {a,z,t:l.slice(2).join('\n')}});
const G=JSON.parse(fs.readFileSync(E+'/글씨.json')).목록;
(async()=>{const b=await chromium.launch();const p=await b.newPage();const TY={'.html':'text/html','.otf':'font/otf','.png':'image/png'};p.on('pageerror',e=>console.log('ERR',e.message));
 await p.route('http://local.test/**',r=>{const f=path.join(P,decodeURIComponent(new URL(r.request().url()).pathname));if(!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:TY[path.extname(f)],body:fs.readFileSync(f)})});
 await p.goto('http://local.test/ov/overlay.html');await p.evaluate(()=>window.ready);const H=fs.readFileSync(__dirname+'/overlay.html');let made=0;
 for(let i=0;i<S.length;i++){const s=S[i];if(only&&!only.includes(s.id))continue;const f0=F0(i),f1=F0(i+1);
  const L=G.filter(g=>g.컷===s.id).map(o=>({o,a:cue(s,o.언제??0),z:o.까지==null?1e9:cue(s,o.까지)}));const last=i===S.length-1;
  const ts=[],ss=[];for(let f=f0;f<f1;f++){const t=f/FPS;const A=L.filter(l=>t>=l.a&&t<l.z).map(l=>({o:l.o,k:Math.min(1,(t-l.a)/.22,l.z<1e8?(l.z-t)/.15:1),hk:Math.max(0,Math.min(1,(t-l.a-.16)/.24))}));const e=last?Math.max(0,Math.min(1,(t-TL.voice_end-1.95)/.4)):0;ts.push([A.map(x=>({...x,k:+x.k.toFixed(3),hk:+x.hk.toFixed(3)})),{logo:!(last&&t>TL.voice_end+1.5),end:+e.toFixed(3),endText:'영상에 쓴 자료와 모델 출처는 설명란에 있습니다'}]);const c=srt.find(c=>t>=c.a-1e-3&&t<c.z);ss.push(c?c.t:'')}
  for(const [kind,seq] of [['글씨',ts],['자막',ss]]){const key=crypto.createHash('md5').update(H).update(JSON.stringify(seq)).digest('hex');const d=path.join(__dirname,'out',kind,s.id);if(fs.existsSync(d+'/key')&&fs.readFileSync(d+'/key','utf8')===key)continue;fs.mkdirSync(d,{recursive:true});let n=0,prev=null,L_=['ffconcat version 1.0'],cnt=0;const flush=()=>{if(prev!==null)L_.push(`file '${String(n).padStart(4,'0')}.png'`,'option framerate 30',`duration ${(cnt/FPS).toFixed(6)}`)};
   for(const x of seq){const k=JSON.stringify(x);if(k!==prev){if(prev!==null){flush();n++}prev=k;cnt=0;const u=await p.evaluate(([kind,x])=>kind==='글씨'?window.frame(x[0],x[1]):window.sub(x),[kind,x]);fs.writeFileSync(`${d}/${String(n).padStart(4,'0')}.png`,Buffer.from(u.split(',')[1],'base64'))}cnt++}flush();L_.push(`file '${String(n).padStart(4,'0')}.png'`);fs.writeFileSync(d+'/list.txt',L_.join('\n')+'\n');fs.writeFileSync(d+'/key',key);made++}}
 await b.close();console.log('바뀐 레이어',made)})();
