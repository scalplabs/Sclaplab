. ./env.sh
export W=720 H=900 S=16
for st in 12 1; do for s in a c d e f; do STEP=$st $PY tfilm.py vid $s 0 999; done; echo pass$st; done
