#!/bin/bash
# KURO2 EP17 「샤덴프로이데」 (Arthur Schopenhauer) — reproduce everything.
# Uses the shared pipeline in ../../kuro2_ep06/build/pipeline (run `bash ../../kuro2_ep06/build/make.sh setup` once).
# Sets are KURO hand-made assets on branch claude/project-thread-tv17b9 (kuro-assets/glb); luxury cars are in assets/ (Sketchfab CC BY, reduced).
# usage: bash make.sh                 # assets vo mix render post encode cover shorts
set -e
B="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$B/../../kuro2_ep06/build/pipeline" && pwd)"; E="$B/ep17"; O="$B/out"; mkdir -p "$O"
FX="highpass=f=320,lowpass=f=3600,equalizer=f=1500:t=q:w=1.2:g=6,acompressor=threshold=-24dB:ratio=6:attack=3:release=80:makeup=4,asoftclip=type=tanh:threshold=0.55,acrusher=bits=11:mix=0.25:mode=log,aecho=0.6:0.3:18:0.12,volume=1.1"
KA_BRANCH=origin/claude/project-thread-tv17b9
KA="ka_ginkgo_tree ka_street_lamp ka_park_bench ka_traffic_light ka_ped_signal ka_cafe ka_terrace_string_lights ka_coin_stacks ka_balance_scale"
mkdir -p "$P/k2e17"; cp -r "$B"/k2e17/* "$P/k2e17/"; cp "$B"/assets/lux_*.glb "$P/k2e1/a/x/"
TITLE="남의|불행은|나의|행복"
steps="${@:-assets vo mix render post encode cover shorts}"
for s in $steps; do echo "== $s"; case $s in
assets) cd "$B" && git fetch origin claude/project-thread-tv17b9 >/dev/null 2>&1 || true
        for a in $KA; do git show "$KA_BRANCH:kuro-assets/glb/$a.glb" > "$P/k2e1/a/x/$a.glb"; done ;;
vo)     cd "$E/vo"
        [ "$TTS_OK" = 1 ] && python3 run.py          # p01~p11.wav already exist: nothing is regenerated (one take)
        python3 build_tl.py
        ffmpeg -v error -y -i vo_norm.wav -af "$FX" -ar 48000 -ac 1 vo_fx.wav
        cp timeline.json "$P/k2e17/timeline17.json" ;;
mix)    python3 "$E/mix/mix.py" ;;
render) bash "$P/k2e17/build.sh"   # ~11 GB RAM for 3 workers; more workers can run out of memory
        cd "$P" && SCENE=k2e17/scene.html VW=1350 VH=1080 RANGES=0-45.95 WORKERS=${WORKERS:-3} node render5.js full k2e17/full ;;
post)   cd "$P/k2e17" && mkdir -p post
        for i in 0 1 2 3; do PART=$i NPART=4 python3 ../k2e1/post.py full post & done; wait ;;
encode) ffmpeg -loglevel error -y -framerate 30 -i "$P/k2e17/post/f_%05d.jpg" -i "$E/mix/mix.wav" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$O/kuro2_ep17_5x4.mp4"
        cd "$O" && ffmpeg -loglevel error -y -i kuro2_ep17_5x4.mp4 -c:v libx264 -b:v 3900k -preset slow -pass 1 -an -f null /dev/null
        ffmpeg -loglevel error -y -i kuro2_ep17_5x4.mp4 -c:v libx264 -b:v 3900k -preset slow -pass 2 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart kuro2_ep17_5x4_share.mp4
        rm -f ffmpeg2pass-0.log* ;;
cover)  cd "$P" && mkdir -p k2e17/cv
        # background: subtitle-free close-up of the friend with his switch on (t=28.6)
        SCENE=k2e17/scene_nosub.html VW=1350 VH=1080 TIMES=${COVER_T:-28.6} node render5.js test k2e17/cvr >/dev/null 2>&1
        BG="$P/k2e17/cvr/f_00000.jpg"
        BY=200 BH=1520 MX=30 MY=40 SQ=1 TK=.11 python3 -I "$B/tools/jamo_cover.py" "$O/_mask.png" "$TITLE" 1080 1920 '#000000' '#ffffff' '#ff0000' 3 1,1.45,1,1.25
        python3 -I "$B/tools/photo_jamo.py" "$BG" "$O/_mask.png" "$O/KURO2_ep17_cover_jamo_feed_A.png" '#ffffff' '#ff3b30' '#000000' .5 3 .3
        python3 -I "$B/tools/photo_jamo.py" "$BG" "$O/_mask.png" "$O/KURO2_ep17_cover_jamo_feed_B.png" '#0a0a0a' '#c8140c' '#ffffff' .4 3 .3
        BY=30 BH=1020 MX=300 MY=20 SQ=1 TK=.1 python3 -I "$B/tools/jamo_cover.py" "$O/_mask54.png" "$TITLE" 1350 1080 '#000000' '#ffffff' '#ff0000' 3 1,1.45,1,1.25
        python3 -I "$B/tools/photo_jamo.py" "$BG" "$O/_mask54.png" "$O/KURO2_ep17_thumb_5x4_A.png" '#ffffff' '#ff3b30' '#000000' .5 3 .3
        python3 -I "$B/tools/photo_jamo.py" "$BG" "$O/_mask54.png" "$O/KURO2_ep17_thumb_5x4_B.png" '#0a0a0a' '#c8140c' '#ffffff' .4 3 .3
        rm -f "$O/_mask.png" "$O/_mask54.png" ;;
shorts) python3 "$B/tools/shorts_pov.py" "$O/_pov.png" "가까운 사람이 내 몰락을 즐기는 이유" 640 120
        ffmpeg -loglevel error -y -i "$O/kuro2_ep17_5x4.mp4" -i "$O/_pov.png" -filter_complex "[0:v]scale=920:736:flags=lanczos,pad=1080:1920:80:640:black,setsar=1[b];[b][1:v]overlay=0:0" -c:v libx264 -preset slow -crf 20 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -profile:v high -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O/kuro2_ep17_shorts_9x16.mp4"; rm -f "$O/_pov.png" ;;
*) echo "unknown step $s"; exit 1 ;;
esac; done
