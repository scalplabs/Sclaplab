#!/bin/bash
# chk.sh NAME t1,t2,.. [cols] : stills into a new folder l5/chk_NAME plus one contact sheet
cd "$(dirname "$0")"; O=l5/chk_$1; [ -e "$O" ] && { echo "$O exists, pick a new name"; exit 1; }; mkdir -p "$O"
WORKERS=${W:-3} timeout 118 node shots.js still "$O" "$2" 2>&1 | grep -v "404\|Unknown extension" ; python3 sh.py "$O" "l5/sheet_$1.jpg" "${3:-3}"; ls "$O" | wc -l
