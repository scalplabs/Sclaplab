#!/usr/bin/env python3
"""One-at-a-time Sketchfab download that backs off on the rate limit. usage: python3 m5_slow.py name uid name uid ..."""
import json,subprocess,sys,os,time
D=os.path.dirname(os.path.abspath(__file__));J=D+'/m5.json';a=sys.argv[1:]
def api(p):
    r=subprocess.run(['curl','-s','-m','25','https://api.sketchfab.com/v3/'+p],capture_output=True,text=True).stdout
    try:return json.loads(r)
    except Exception:return {}
def credits(A):
    open(D+'/m5_credits.md','w').write('# long05 3D 모델 출처 (Sketchfab)\n\n'+''.join(f"- \"{m['title']}\" by {m['by']} ({m['lic']}) {m['url']}\n" for k,m in A.items() if 'by' in m and os.path.exists(f'{D}/m5/{k}.glb')))
Q=list(zip(a[::2],a[1::2]));wait=60;t0=time.time()
while Q and time.time()-t0<6600:
    n,u=Q[0];f=f'{D}/m5/{n}.glb'
    if os.path.exists(f):Q.pop(0);continue
    d=api(f'models/{u}/download')
    if 'Too many' in str(d):print(time.strftime('%H:%M'),'limited, waiting',wait,flush=True);time.sleep(wait);wait=min(600,wait*2);continue
    wait=60;Q.pop(0);z=d.get('glb')
    if not z:print(n,'NO GLB',str(d)[:80],flush=True);continue
    r=subprocess.run(['curl','-s','-f','-m','200','-o',f+'.t',z['url']]).returncode
    if r or open(f+'.t','rb').read(4)!=b'glTF':print(n,'FAIL',r,flush=True);continue
    os.rename(f+'.t',f);m=api('models/'+u);A=json.load(open(J))
    if m.get('name'):A[n]=dict(uid=u,title=m['name'],by=m['user']['displayName'],url=m['viewerUrl'],lic=m['license']['label'],tri=m['faceCount'])
    json.dump(A,open(J,'w'),ensure_ascii=False,indent=1);credits(A);print(n,os.path.getsize(f)//1000000,'MB',flush=True);time.sleep(4)
print('left',[q[0] for q in Q])
