# edit/소리.json + voice -> stems (목소리.wav 배경음악.wav 효과음.wav) and mix.wav at -14 LUFS
import json,subprocess,os,re,sys
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));E=os.path.join(H,'../../../edit');A=os.path.join(H,'../../pipeline/kuro_assets');R=48000
TL=json.load(open(os.path.join(H,'../../pipeline/l5/timeline.json')));S={s['id']:s for s in TL['segments']};N=int(TL['total']*R)
J=json.load(open(E+'/소리.json'));G=J['전체크기'];bad=[]
def when(i,v):
    s=S[i]
    if not isinstance(v,str):return s['start']+v
    m=re.match(r'^(.*?)([+-]\d+(?:\.\d+)?)?$',v);w=[x for x in s['words'] if m[1] in x['w']]
    if not w:bad.append((i,v));return s['start']
    return w[0]['s']+float(m[2] or 0)
C={}
def load(f):
    if f not in C:C[f]=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(R),'-']),np.float32).reshape(-1,2)
    return C[f]
def find(n):
    for f in [f'{E}/소리추가/{n}',f'{E}/소리추가/{n}.wav',f'{E}/소리추가/{n}.mp3',f'{H}/fx/{n}.wav',f'{A}/sfx/{n}.mp3',f'{A}/music/{n}.mp3']:
        if os.path.isfile(f):return f
    sys.exit('소리 파일 없음: '+n)
def put(o,x,t):
    i=int(t*R)
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i)
    if n>0:o[i:i+n]+=x[:n]
def rms(x):
    x=x[np.abs(x).max(1)>1e-4] if len(x) else x
    return float(np.sqrt((x**2).mean()))+1e-9 if len(x) else 1e-9
vo=np.zeros((N,2),np.float32)
for s in TL['segments']:
    f=f"{E}/목소리/{s['id']}.wav";put(vo,load(f if os.path.exists(f) else f"{H}/../vo/{s['id']}.wav"),s['start'])
v0=rms(vo);bg=np.zeros_like(vo);fx=np.zeros_like(vo)
for m in J['배경음악']:
    a=max(0,when(m['시작컷'],m['시작']));b=when(m['끝컷'],m['끝']);x=load(find(m['파일']));n=int((b-a)*R);x=np.tile(x,(n//len(x)+1,1))[:n].copy()
    k=min(n//3,int(.9*R));x[:k]*=np.linspace(0,1,k)[:,None]**.7;k=min(n//3,int(.45*R));x[-k:]*=np.linspace(1,0,k)[:,None];put(bg,x*(v0/rms(x))*10**(-16/20)*m['크기'],a)
for c in J['효과음']:
    x=load(find(c['소리']))[:int(3.4*R)].copy();k=min(len(x),int(.5*R)) if len(x)>=int(3.3*R) else min(len(x),240);x[-k:]*=np.linspace(1,0,k)[:,None];put(fx,x/np.abs(x).max()*.115*c['크기'],when(c['컷'],c['언제']))
# duck the bed under the voice: 40 ms attack, 350 ms release
h=R//100;e=np.sqrt(np.add.reduceat((vo**2).mean(1),np.arange(0,N,h))/h);g=np.empty_like(e);y=1.;
for i,z in enumerate(e):
    q=.62 if z>v0*.12 else 1.25;y+=(q-y)*(.25 if q<y else .03);g[i]=y
g=np.interp(np.arange(N)/h,np.arange(len(g)),g)[:,None].astype(np.float32);bg*=g;fx*=np.minimum(1,.55+.45*g)
L=[('목소리',vo*G['목소리']),('배경음악',bg*G['배경음악']),('효과음',fx*G['효과음'])]
def save(n,x):
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar',str(R),'-i','-','-c:a','pcm_s16le',n],stdin=subprocess.PIPE);p.communicate(np.clip(x,-1,1).astype(np.float32).tobytes())
os.makedirs(H+'/stems',exist_ok=True)
for n,x in L:save(f'{H}/stems/{n}.wav',x)
save(H+'/raw.wav',sum(x for _,x in L)*.7)
r=subprocess.run(['ffmpeg','-hide_banner','-i',H+'/raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(r[r.rindex('{'):])
subprocess.run(['ffmpeg','-y','-v','error','-i',H+'/raw.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true",'-ar',str(R),H+'/mix.wav'],check=True);os.remove(H+'/raw.wav')
print('못 찾은 단어',bad,'| 목소리',round(20*np.log10(rms(vo)),1),'음악',round(20*np.log10(rms(bg)),1),'효과음',round(20*np.log10(rms(fx)),1))
