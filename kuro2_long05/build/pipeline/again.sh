#!/bin/bash
# waits for the running full render, then renders whatever clip is still missing (used after moving a clip to .old)
cd "$(dirname "$0")"; while pgrep -f "shots.js clip l5/clips all" >/dev/null; do sleep 15; done
for i in 1 2 3; do PER=3 TOTAL=559.804 WORKERS=3 node shots.js clip l5/clips all; [ $(ls l5/clips/*.mp4 | grep -vc part) -ge 135 ] && break; done; echo again done
