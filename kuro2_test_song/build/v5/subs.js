// shared overlay text for the song test: whole-phrase subtitles + closing question over the footage
// draw(ctx, W, H, tGlobal)
export async function mkSubs(opt={}){
  const TL=await (await fetch(opt.tl||'ksong/timeline.json')).json();
  const CH=[];for(const s of TL.segments){let cur=[],n=0;for(const w of s.words){const len=w.w.length;if(cur.length&&n+len>16){CH.push(cur);cur=[];n=0}cur.push(w);n+=len+1;if(/[,.?]$/.test(w.w)&&n>=6){CH.push(cur);cur=[];n=0}}if(cur.length)CH.push(cur)}
  const c01=x=>Math.max(0,Math.min(1,x));
  const Q=opt.q||[[46.0,'당신에게도'],[46.45,'빈손으로는 만나본 적 없는'],[47.0,'사람이 있나요?']];const QS=opt.qStart??45.7,QF=opt.qSize||70,QG=opt.qGap||100;
  return function draw(g,W,H,t){
    // closing question over the footage (from 46.0s): soft dark gradient, lines fade up one by one
    const qa=c01((t-QS)/.8);
    if(qa>0){if(opt.noQ)return;const gr=g.createLinearGradient(0,H*.25,0,H*.75);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(.5,`rgba(0,0,0,${(.5*qa).toFixed(3)})`);gr.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=gr;g.fillRect(0,0,W,H);
      g.textAlign='center';g.textBaseline='middle';
      Q.forEach(([t0,s],i)=>{const a=c01((t-t0)/.6);if(a<=0)return;g.save();g.globalAlpha=a;g.font=`700 ${QF}px P`;g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=24;
        g.fillStyle=i===Q.length-1?'#ff5a5f':'#fff';g.fillText(s,W/2,H/2-QG*(Q.length-1)/2+i*QG+(1-a)*14);g.restore()});
      return}
    // whole phrase at once, soft fade in/out
    let cur=null,next=null;for(let i=0;i<CH.length;i++)if(t>=CH[i][0].s-.08){cur=CH[i];next=CH[i+1]}
    if(!cur)return;const end=Math.min(next?next[0].s-.08:99,cur[cur.length-1].e+.6);if(t>end)return;
    const a=c01((t-cur[0].s+.08)/.15)*c01((end-t)/.15);
    const txt=cur.map(w=>w.w.replace(/[,.]$/,'')).join(' ');
    g.save();g.globalAlpha=a;g.textAlign='center';g.textBaseline='middle';g.font='600 46px P';
    g.shadowColor='rgba(0,0,0,.85)';g.shadowBlur=18;g.fillStyle='#fff';const Y=opt.y??Math.round(H*.528);g.fillText(txt,W/2,Y);g.shadowBlur=6;g.fillText(txt,W/2,Y);g.restore()};
}
