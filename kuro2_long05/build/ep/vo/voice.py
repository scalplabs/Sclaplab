# pitch -1 for the whole line and a raised sentence ending ("끝음"), done locally so every line gets the same treatment
import sys,json,re,wave
import numpy as np, parselmouth
from parselmouth.praat import call
PITCH=-1.0      # semitones
def treat(name,out,tail=1.0,pitch=PITCH,src=''):
    s=parselmouth.Sound(src+name+'.wav'); j=json.load(open(src+name+'.json')); T=s.xmax
    man=call(s,'To Manipulation',.01,70,420); pt=call(man,'Extract pitch tier')
    n=call(pt,'Get number of points')
    P=[(call(pt,'Get time from index',i),call(pt,'Get value at index',i)) for i in range(1,n+1)]
    ends=[w['end'] for w in (j['words'] or []) if re.search(r'[.?!]["\']?$',w['text'])] or [T]
    starts=[w['start'] for w in (j['words'] or []) if re.search(r'[.?!]["\']?$',w['text'])] or [0]
    call(pt,'Remove points between',0,T)
    # last voiced instant of each sentence, ramp up over the last .30 s before it
    voiced=[]
    for a,e in zip(starts,ends):
        v=[t for t,_ in P if a-.02<=t<=e+.12]; 
        if v: voiced.append((max(a,v[-1]-.30),v[-1]))
    for t,f in P:
        k=0
        for a,e in voiced:
            if a<=t<=e+.001: x=(t-a)/max(e-a,.05); k=tail*min(1,x/.6)
        call(pt,'Add point',t,f*2**((pitch+k)/12))
    call([man,pt],'Replace pitch tier'); r=call(man,'Get resynthesis (overlap-add)')
    r.save(out,'WAV'); return len(P),voiced
if __name__=='__main__':
    print(treat(sys.argv[1],sys.argv[2],float(sys.argv[3])))
