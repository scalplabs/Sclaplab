. ./env.sh
T=/home/user/work/t
$PY thair.py; $PY tcloth.py rest && $PY tcloth.py sim idle && (nohup $PY tcloth.py sim > $T/sim3.log 2>&1 &)
NOINK=1 $PY compose.py 4096 && TS=2048 SATIN=1 $PY tbuild.py idle && $PY tfilm.py still $T/p1.jpg 4 560x760 14 'idle@0|-5.2,0,.95,0,0,.55,130;idle@0|0,5.2,.95,0,0,.55,130;idle@0|F.25,1.0,.05,0,0,-.03,80;idle@0|-.45,-.6,.75,-.24,-.03,.75,80'; echo fin
