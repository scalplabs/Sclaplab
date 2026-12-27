#!/usr/bin/env python3
"""바뀐 것만 다시 뽑는다.
  python3 edit/build.py              글씨·자막·소리·장면 중 바뀐 것만 다시 만들고 완성 영상까지
  python3 edit/build.py 글씨없이      글씨와 자막 없는 깨끗한 완성본
  python3 edit/build.py 레이어 g05    그 컷의 글씨·자막을 투명 배경 mov로 (편집 프로그램용). 컷 이름을 안 쓰면 전부
  python3 edit/build.py 장면 g05,g06  3D 장면을 다시 렌더링 (edit/글씨_3D.json 이나 장면 코드를 고쳤을 때)
"""
import json,os,subprocess,sys,hashlib,shutil
from concurrent.futures import ThreadPoolExecutor
E=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(E);P=R+'/build/pipeline';M=R+'/build/ep/mix';CL=P+'/l5/clips';O=R+'/build/out';os.makedirs(O+'/cuts',exist_ok=True)
TL=json.load(open(P+'/l5/timeline.json'));IDS=[s[0] for s in json.load(open(P+'/l5/shots.json'))];VO=[s['id'] for s in TL['segments']]
def run(c,**k):return subprocess.run(c,check=True,**k)
def key(*fs):
    h=hashlib.md5()
    for f in fs:
        if os.path.exists(f):h.update(open(f,'rb').read()) if os.path.getsize(f)<3e6 else h.update(f'{os.path.getsize(f)}{os.path.getmtime(f)}'.encode())
    return h.hexdigest()
def stale(n,k):
    f=O+'/key_'+n
    return not(os.path.exists(f) and open(f).read()==k)
def done(n,k):open(O+'/key_'+n,'w').write(k)
def scenes(ids):
    shutil.copy(E+'/글씨_3D.json',P+'/l5/text3d.json')
    for i in ids:
        f=f'{CL}/{i}.mp4'
        if os.path.exists(f):os.replace(f,f+'.old')
    run(['node','shots.js','clip','l5/clips',','.join(ids)],cwd=P,env={**os.environ,'TOTAL':str(TL['total']),'WORKERS':'2'})
def text():run(['node','ov/render.js'],cwd=P)
def cut(i,clean=False):
    c=f'{CL}/{i}.mp4'
    if clean:return c
    g,s=(f'{P}/ov/out/{k}/{i}' for k in ('글씨','자막'));k=key(c,g+'/key',s+'/key');o=f'{O}/cuts/{i}.mp4'
    if os.path.exists(o) and not stale('cut_'+i,k):return o
    n=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',c]).decode().strip().strip(','))
    run(['ffmpeg','-y','-v','error','-i',c,'-f','concat','-safe','0','-i',g+'/list.txt','-f','concat','-safe','0','-i',s+'/list.txt','-filter_complex','[1:v]fps=30,format=rgba[a];[2:v]fps=30,format=rgba[b];[0:v][a]overlay=eof_action=repeat[x];[x][b]overlay=eof_action=repeat,format=yuv420p[v]','-map','[v]','-frames:v',str(n),'-r','30','-c:v','libx264','-preset','veryfast','-crf','16','-threads','2',o+'.t.mp4']);os.replace(o+'.t.mp4',o);done('cut_'+i,k);print('컷',i,flush=True);return o
def sound():
    vo=[f'{E}/목소리/{i}.wav' for i in VO];k=key(E+'/소리.json',M+'/mix.py',*vo)
    if stale('sound',k) or not os.path.exists(M+'/mix.wav'):run([sys.executable,M+'/mix.py']);done('sound',k)
def join(fs,o):
    open(O+'/list.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
    run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',O+'/list.txt','-i',M+'/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',o]);print('완성',o)
def layers(ids):
    d=O+'/레이어';os.makedirs(d,exist_ok=True)
    for i in ids:
        for k in ('글씨','자막'):run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{P}/ov/out/{k}/{i}/list.txt','-vf','fps=30,format=yuva444p10le','-c:v','prores_ks','-profile:v','4444','-r','30',f'{d}/{i}_{k}.mov'])
        print('레이어',i)
a=sys.argv[1:]
if a[:1]==['장면']:scenes(a[1].split(','))
if a[:1]==['레이어']:text();layers(a[1].split(',') if len(a)>1 else IDS);sys.exit()
clean=a[:1]==['글씨없이'];miss=[i for i in IDS if not os.path.exists(f'{CL}/{i}.mp4')]
if miss:sys.exit('아직 렌더링 안 된 장면: '+' '.join(miss))
if not clean:text()
sound()
with ThreadPoolExecutor(2) as ex:fs=list(ex.map(lambda i:cut(i,clean),IDS))
join(fs,O+('/완성_글씨없음.mp4' if clean else '/완성.mp4'))
