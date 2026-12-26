#!/bin/bash
# patch.sh RANGES : re-render + re-post only these seconds, then encode
cd "$(dirname "$0")"; R=$1
python3 - "$R" <<'P'
import sys,os
f0=0 if os.path.exists('full/f_00000.jpg') else 1
n=0
for r in sys.argv[1].split(','):
    a,b=map(float,r.split('-'))
    for i in range(round(a*30),round(b*30)):
        for d in ('full','post'):
            p=f'{d}/f_{i+f0:05d}.jpg'
            if os.path.exists(p): os.remove(p); n+=d=='full'
print('removed',n,'base',f0)
P
bash run_full.sh 0-349
N=$(ls full | wc -l); echo frames $N; [ $N -ge 10470 ] || exit 1
cd ../..; SKIP=1 bash make.sh post encode
