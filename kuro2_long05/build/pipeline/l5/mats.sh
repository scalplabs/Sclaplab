#!/bin/bash
# mats.sh TIMES look... : stills of the solid-letter looks, three pages at a time
cd "$(dirname "$0")/.."; T=$1; shift
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c 'mkdir -p l5/sty_{}; rm -f l5/sty_{}/*; SCENE="l5/scene.html?ty=3&mat={}" VW=1920 VH=1080 LOG=1 WORKERS=1 TIMES='$T' timeout 110 node r5t.js test l5/sty_{} 2>&1 | grep -E "ERR" | head -3; ls l5/sty_{} | wc -l'
