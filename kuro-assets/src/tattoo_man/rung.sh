. ./env.sh
T=/home/user/work/t
BAKE=1 $PY view.py $T/_x.jpg 300x300 2 idle@0 'F0,-.60,-.01,0,0,-.03,80'; TS=4096 SATIN=1 $PY tbuild.py && echo built
rm -rf /home/user/work/o/?
W=720 H=900 S=16 $PY tfilm.py vid a 0 4; echo t1
$PY tfilm.py still $T/g3.jpg 3 900x1000 40 'idle@0|F0,-.62,-.01,0,0,-.02,80;idle@0|F-.42,-.48,.04,0,0,-.01,80;idle@0|F.28,.62,.06,0,0,-.03,80'; $PY tfilm.py still $T/g4.jpg 2 620x900 14 'run_real@.3|-2.4,-2.6,1.2,0,0,.95,60;sit_idle@1|-1.8,-3.0,1.2,0,0,.7,60'; echo fin
