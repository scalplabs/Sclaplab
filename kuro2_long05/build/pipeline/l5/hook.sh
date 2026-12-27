#!/bin/bash
# hook.sh OUT t1,t2,.. : stills on three pages at once
cd "$(dirname "$0")/.."; O=$1; mkdir -p l5/$O; IFS=, read -ra A <<<"$2"; rm -rf l5/$O/*.jpg
for w in 0 1 2; do L=""; for i in "${!A[@]}"; do ((i%3==w)) && L="$L,${A[i]}"; done; [ -n "$L" ] && (SCENE="l5/scene.html" VW=1920 VH=1080 LOG=1 WORKERS=1 TIMES=${L:1} timeout 110 node r5t.js test l5/$O 2>&1 | grep -E "ERR|LITE" | cut -c1-200 | head -30) & done; wait; ls l5/$O | wc -l
