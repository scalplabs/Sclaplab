# one take only: existing wavs are never regenerated; rate-limited lines are retried until they exist
import os,sys,time,io,contextlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lines import L
from tts import tts
T0=time.time(); LIM=float(os.environ.get('LIM','540'))
def one(l):
    n=0
    while not os.path.exists(l[0]+'.wav') and time.time()-T0<LIM:
        b=io.StringIO()
        with contextlib.redirect_stdout(b): tts(*l[:6])
        m=b.getvalue().strip()
        if 'RATE_LIMIT' in m: n+=1; time.sleep(min(30,4*n)); continue
        print(m,flush=True)
        if 'ERR' in m: return
with ThreadPoolExecutor(int(os.environ.get('TW','2'))) as ex: list(ex.map(one,[l for l in L if not os.path.exists(l[0]+'.wav')]))
print('have',sum(os.path.exists(l[0]+'.wav') for l in L),'of',len(L),round(time.time()-T0),'s')
