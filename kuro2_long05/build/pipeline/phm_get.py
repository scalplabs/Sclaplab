#!/usr/bin/env python3
"""Poly Haven (CC0) models: python3 phm_get.py name ... -> phm/<name>/<name>.gltf (2k). With no names, refetches phm.txt."""
import json,subprocess,sys,os,concurrent.futures as F
D=os.path.dirname(os.path.abspath(__file__));L=D+'/phm.txt';N=set(open(L).read().split()) if os.path.exists(L) else set();N|=set(sys.argv[1:])
get=lambda u,o=None:subprocess.run(['curl','-sf','-m','90']+(['-o',o] if o else [])+[u],capture_output=True)
def g(n):
    b=f'{D}/phm/{n}'
    if os.path.exists(b+f'/{n}.gltf'): return n+' ok'
    try:d=json.loads(get('https://api.polyhaven.com/files/'+n).stdout)['gltf']
    except Exception: return n+' FAIL'
    x=(d.get('2k') or d['1k'])['gltf'];os.makedirs(b,exist_ok=True)
    for p,f in x['include'].items():
        os.makedirs(os.path.dirname(f'{b}/{p}'),exist_ok=True)
        if get(f['url'],f'{b}/{p}').returncode: return f'{n} FAIL {p}'
    if get(x['url'],f'{b}/{n}.gltf').returncode: return n+' FAIL gltf'
    return n+' new'
with F.ThreadPoolExecutor(10) as p:
    R=list(p.map(g,sorted(N)));print(len(R),[r for r in R if 'FAIL' in r])
open(L,'w').write('\n'.join(sorted(N))+'\n')
