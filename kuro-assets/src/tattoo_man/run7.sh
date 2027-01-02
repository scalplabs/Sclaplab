. ./env.sh
T=/home/user/work/t
$PY tcloth.py rest && $PY tcloth.py sim idle && (nohup $PY tcloth.py sim > $T/sim2.log 2>&1 &)
$PY thair.py && NOINK=1 $PY compose.py 4096 && BAKE=1 $PY view.py $T/h7.jpg 400x440 6 idle@0 'F0,-.95,.0,0,0,-.03,75' && TS=2048 SATIN=1 $PY tbuild.py idle && $PY tfilm.py still $T/body.jpg 4 620x1240 24 'idle@0|0,-5.2,.95,0,0,.90,90;idle@0|-3.7,-3.7,.95,0,0,.90,90;idle@0|-5.2,0,.95,0,0,.90,90;idle@0|0,5.2,.95,0,0,.90,90'; echo fin
