. ./env.sh
T=/home/user/work/t
TS=4096 SATIN=1 $PY tbuild.py && echo built
$PY tfilm.py blend $T/ka_person3_man_tattoo.blend && echo blended
export W=720 H=900 S=16
for s in a c d e f; do $PY tfilm.py vid $s 0 999; done; echo fin
