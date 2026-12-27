# makes edit/자막.srt from the word timings. Run by hand only: it overwrites edits made in the srt.
import json,re,os
P=os.path.dirname(os.path.abspath(__file__));S=json.load(open(P+'/../l5/timeline.json'))['segments']
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
ln=lambda g:len(' '.join(w['w'] for w in g));C=[]
def cost(g,k):
    a,b=g[k-1]['w'],g[k]['w'];c=abs(ln(g[:k])-ln(g)/(2 if ln(g)<=52 else 3))
    if re.search(r'[만억조]$',a) and re.match(r'\d',b):c+=50
    if re.match(r'(엔|명|채|날|밖에|버스를|왔습니다|않는|못 )',b) or a in('여섯','인건비를','여유가','흔들며','모자란'):c+=50
    if len(a)==1:c+=6
    return c
SKIP={'h09':0,'a18':'땅값은,','b16':'저희가'}  # these words are on screen as large text
for s in S:
    W=s['words'];k=SKIP.get(s['id'])
    if k==0:continue
    if k:W=W[:[k in w['w'] for w in W].index(True)]
    G=[];seg=[]
    for w in W:
        seg.append(w)
        if re.search(r'[.,?!]$',w['w']):G.append(seg);seg=[]
    if seg:G.append(seg)
    out=[]
    for g in G:
        while ln(g)>26:
            n=min(range(1,len(g)),key=lambda k:cost(g,k));out.append(g[:n]);g=g[n:]
        out.append(g)
    m=[]
    for g in out:
        if m and ln(m[-1])+1+ln(g)<=20 and not re.search(r'[.?!]$',m[-1][-1]['w']):m[-1]=m[-1]+g
        else:m.append(g)
    C+=[(g[0]['s']-.04,g[-1]['e'],' '.join(w['w'] for w in g)) for g in m]
o=[]
for k,(a,z,t) in enumerate(C):
    n=C[k+1][0] if k+1<len(C) else z+.6
    z=n if n-z<.7 else z+.35
    o.append(f"{k+1}\n{f(max(0,a))} --> {f(z)}\n{re.sub(r'[.,]$','',t)}")
open(P+'/../../../edit/자막.srt','w').write('\n\n'.join(o)+'\n');print(len(o))
