#!/bin/bash
# still.sh OUT t1,t2,...
cd "$(dirname "$0")/.."; O=l5/$1; mkdir -p $O; rm -f $O/t_*.jpg
SCENE=l5/scene.html$QS VW=1920 VH=1080 LOG=1 WORKERS=${WK:-4} TIMES=$2 timeout ${TO:-110} node r5t.js test $O 2>&1 | grep -v "GL Driver" | grep -v "^frame" | sort | uniq -c | head -12; ls $O | wc -l
