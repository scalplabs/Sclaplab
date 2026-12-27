#!/bin/bash
# ckall.sh OUTDIR id1,id2,..|all : placement and flicker check, 3 workers, one log line set per group of 3 shots
cd "$(dirname "$0")"; mkdir -p "$1"
ids=$2; [ "$ids" = all ] && ids=$(python3 -c "import json;print(','.join(s['id'] for s in json.load(open('l5/timeline.json'))['segments']))")
echo $ids | tr ',' '\n' | xargs -n 4 | tr ' ' ',' | xargs -P 3 -I{} bash -c 'n=$(echo {}|cut -d, -f1); [ -s '"$1"'/$n.log ] && ! grep -q FAIL '"$1"'/$n.log && exit; WORKERS=1 node shots.js check '"$1"' {} > '"$1"'/$n.log 2>&1'
cat "$1"/*.log | grep -v "^clean$" | sort -u > "$1"/all.txt; echo done >> "$1"/all.txt
