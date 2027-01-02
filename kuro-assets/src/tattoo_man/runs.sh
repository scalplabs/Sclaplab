. ./env.sh
T=/home/user/work/t
rm -f $T/g1*.jpg $T/g2*.jpg
$PY compose.py 8192 && BAKE=1 $PY view.py $T/_x.jpg 300x300 2 idle@0 'F0,-.60,-.01,0,0,-.03,80'; TS=4096 SATIN=1 $PY tbuild.py idle && $PY tfilm.py still $T/g1.jpg 4 620x1240 28 'idle@0|0,-5.2,.95,0,0,.90,90;idle@0|-3.7,-3.7,.95,0,0,.90,90;idle@0|-5.2,0,.95,0,0,.90,90;idle@0|0,5.2,.95,0,0,.90,90' && $PY tfilm.py still $T/g2.jpg 3 900x1000 40 'idle@0|-.35,-1.55,1.42,0,0,1.33,70;idle@0|F0,-.62,-.01,0,0,-.02,80;idle@0|F-.42,-.48,.04,0,0,-.01,80'; echo fin
