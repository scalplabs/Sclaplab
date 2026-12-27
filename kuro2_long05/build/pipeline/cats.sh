#!/bin/bash
# cats.sh OUT name,name,.. [height] : model catalogue sheet (front view, size)
cd "$(dirname "$0")"; L=$(echo "$2" | sed 's/\([^,]*\)/m5\/\1.glb/g')
SCENE="l5/cat.html?m=$L" VW=1920 VH=${3:-900} TIMES=0 WORKERS=1 timeout 110 node r5t.js test l5/cat_$1
