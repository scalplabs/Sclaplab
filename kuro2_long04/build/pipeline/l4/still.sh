#!/bin/bash
# still.sh OUT t1,t2,...  : 4 parallel still renders
cd "$(dirname "$0")/.."; O=l4/$1; mkdir -p $O
SCENE=l4/${SC:-scene}.html VW=1920 VH=1080 LOG=1 WORKERS=4 TIMES=$2 timeout 540 node r5t.js test $O 2>&1 | grep -iE 'err|404' | grep -v 'GL Driver' | sort | uniq -c | head -8; ls $O | wc -l
