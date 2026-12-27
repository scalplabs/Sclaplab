#!/usr/bin/env python3
"""Sketchfab models for long05. m5.json maps name -> uid. Downloads m5/<name>.glb and writes m5_credits.md.
usage: python3 m5_get.py [name uid ...]"""
import json,subprocess,sys,os,concurrent.futures as F
D=os.path.dirname(os.path.abspath(__file__));J=D+'/m5.json';A=json.load(open(J)) if os.path.exists(J) else {}
def api(p):
    for _ in range(4):
        r=subprocess.run(['curl','-s','-m','25','https://api.sketchfab.com/v3/'+p],capture_output=True,text=True).stdout
        try:
            d=json.loads(r)
            if d: return d
        except Exception: pass
    return {}
a=sys.argv[1:]
for n,u in zip(a[::2],a[1::2]): A[n]={'uid':u}
def g(n):
    m=A[n]
    if 'by' not in m:
        d=api('models/'+m['uid'])
        if not d.get('name'): return n+' META FAIL'
        m.update(title=d['name'],by=d['user']['displayName'],url=d['viewerUrl'],lic=d['license']['label'],tri=d['faceCount'])
    f=f'{D}/m5/{n}.glb'
    if not os.path.exists(f):
        d=api(f"models/{m['uid']}/download");z=d.get('glb')
        if not z: return f'{n} NO GLB {str(d)[:100]}'
        r=subprocess.run(['curl','-s','-f','-m','100','-o',f+'.t',z['url']]).returncode
        if r or open(f+'.t','rb').read(4)!=b'glTF': return f'{n} DL FAIL {r}'
        os.rename(f+'.t',f)
    return f"{n} {os.path.getsize(f)/1e6:.1f}MB {m['tri']//1000}k {m['lic']} | {m['title']}"
with F.ThreadPoolExecutor(6) as p:
    for r in p.map(g,list(A)):print(r)
json.dump(A,open(J,'w'),ensure_ascii=False,indent=1)
open(D+'/m5_credits.md','w').write('# long05 3D 모델 출처 (Sketchfab)\n\n'+''.join(f"- \"{m['title']}\" by {m['by']} ({m['lic']}) {m['url']}\n" for m in A.values() if 'by' in m))
