#!/bin/bash
# tri.sh NAME t1,t2,...   stills on 3 browsers at once, joined into l5/sheet_NAME.jpg (3 columns)
cd "$(dirname "$0")"; python3 - "$1" "$2" <<'P'
import sys,subprocess,glob
from PIL import Image
n,T=sys.argv[1],sys.argv[2].split(',');k=-(-len(T)//3);G=[T[i:i+k] for i in range(0,len(T),k)]
P=[subprocess.Popen(['timeout','116','bash','chk.sh',f'{n}{"abc"[i]}',','.join(g)],env={**__import__('os').environ,'W':'1'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for i,g in enumerate(G)]
for p in P:
    o=p.communicate()[0]
    e=[l for l in o.splitlines() if 'ERR' in l or 'FAIL' in l or 'Error' in l]
    if e:print('\n'.join(e[:4]))
f=sorted(f for i in range(len(G)) for f in glob.glob(f'l5/chk_{n}{"abc"[i]}/*.jpg'));W,H=640,360
if f:
    s=Image.new('RGB',(W*3,H*((len(f)+2)//3)))
    for i,p in enumerate(f):s.paste(Image.open(p).resize((W,H)),(i%3*W,i//3*H))
    s.save(f'l5/sheet_{n}.jpg',quality=88)
print(' '.join(p[-10:-4] for p in f))
P
