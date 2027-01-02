. ./env.sh
T=/home/user/work/t
$PY thair.py && $PY compose.py ${1:-4096} && BAKE=1 $PY view.py $T/v5.jpg 760x820 24 idle@0 'F0,-.60,-.01,0,0,-.03,80;F-.06,-.24,.01,-.018,0,-.004,80;0,-2.6,1.3,0,0,1.26,85;-.55,-.95,1.30,-.06,0,1.27,80'; echo fin
