import sys,os
from concurrent.futures import ProcessPoolExecutor
from lines import L
from voice import treat
tail=float(sys.argv[1]) if len(sys.argv)>1 else 0.0  # chosen: ending 0, pitch -2
def f(i): return i,treat(i,f'v1/{i}.wav',tail)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(f,[x[0] for x in L]))
    print(len(r),'treated; no voiced ending found:',[i for i,(n,v) in r if not v])
