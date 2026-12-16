# timeline at joodo speed: atempo TEMPO, GAP between lines, BEAT at story turns
import json,subprocess,numpy as np,wave,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lines import L,SUB,TEMPO,GAP,BEAT
SR=48000
def load(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-af',f'atempo={TEMPO},highpass=f=70,acompressor=threshold=-20dB:ratio=2:attack=10:release=120:makeup=1.5','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).astype(np.float32)/32768
t=.35;out=[];clips=[]
for x in L:
    i=x[0]
    if out: t+=BEAT.get(i,GAP)
    a=load(f'{i}.wav');j=json.load(open(f'{i}.json'))
    sub=SUB.get(i,x[2]); sw=sub.split(); tw=x[2].split()
    ws=j['words'] or []
    # subtitle words follow SUB spelling; map by index when counts match
    # align subtitle tokens (SUB spelling) to TTS words by their letters; one token may span several TTS words
    import re
    nz=lambda x:re.sub(r'[^0-9A-Za-z가-힣]','',x)
    words=[];k=0
    tt=[]
    for tok in tw:   # align spoken tokens to TTS words by letters
        acc='';s0=None
        while k<len(ws) and len(acc)<len(nz(tok)):
            s0=ws[k]['start'] if s0 is None else s0; acc+=nz(ws[k]['text']); e0=ws[k]['end']; k+=1
        assert acc==nz(tok),(i,tok,acc)
        tt.append((s0,e0))
    for tok,(s0,e0) in zip(sw,tt):   # subtitle token j takes spoken token j's timing
        words.append({'w':tok,'s':round(t+s0/TEMPO,3),'e':round(t+e0/TEMPO,3)})
    words=[w for w in words if w['w']!='_'];sub=' '.join(x for x in sub.split() if x!='_')   # '_' = spoken but not subtitled
    out.append({'id':i,'start':round(t,3),'end':round(t+len(a)/SR,3),'text':sub,'words':words})
    clips.append((t,a));t+=len(a)/SR
end=t;total=end+3.8
buf=np.zeros(int(total*SR)+1,np.float32)
for s,a in clips:k=int(s*SR);buf[k:k+len(a)]+=a
buf*=0.89/np.abs(buf).max()
with wave.open('vo_norm.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((buf*32767).astype(np.int16).tobytes())
json.dump({'segments':out,'voice_end':round(end,3),'total':round(total,3)},open('timeline.json','w'),ensure_ascii=False,indent=1)
for s in out:print(f"{s['start']:6.2f} {s['end']:6.2f} {s['id']} {len(s['words'])}w {s['text'][:34]}")
print('voice_end',round(end,2),'total',round(total,2))
