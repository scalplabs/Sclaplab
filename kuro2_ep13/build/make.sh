#!/bin/bash
# KURO2 EP13 「지금 네 나이가 몇인데」 — reproduce everything.
# Uses the shared pipeline in ../../kuro2_ep06/build/pipeline (run `bash ../../kuro2_ep06/build/make.sh setup` once).
# usage: bash make.sh                 # vo mix render post encode cover shorts
#        bash make.sh render post encode
set -e
B="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$B/../../kuro2_ep06/build/pipeline" && pwd)"; E="$B/ep13"; O="$B/out"; mkdir -p "$O"
FX="highpass=f=320,lowpass=f=3600,equalizer=f=1500:t=q:w=1.2:g=6,acompressor=threshold=-24dB:ratio=6:attack=3:release=80:makeup=4,asoftclip=type=tanh:threshold=0.55,acrusher=bits=11:mix=0.25:mode=log,aecho=0.6:0.3:18:0.12,volume=1.1"
# EP12 files go into the shared pipeline
mkdir -p "$P/k2e13"; cp "$B"/k2e13/* "$P/k2e13/"; cp "$B"/assets/*.glb "$P/k2e1/a/x/"; cp -r "$B"/assets/tex/* "$P/k2e1/a/ph/textures/"; cp -r "$B"/assets/ph/* "$P/k2e1/a/ph/models/"
steps="${@:-vo mix render post encode cover shorts}"
for s in $steps; do echo "== $s"; case $s in
vo)     cd "$E/vo"
        [ "$TTS_OK" = 1 ] && python3 run.py          # p01~p11.wav already exist: nothing is regenerated (one take)
        python3 build_tl.py
        ffmpeg -v error -y -i vo_norm.wav -af "$FX" -ar 48000 -ac 1 vo_fx.wav
        cp timeline.json "$P/k2e13/timeline13.json" ;;
mix)    python3 "$E/mix/synth.py"; python3 "$E/mix/mix.py" ;;
render) cd "$P/k2e13"
        cat _common13.js _stage13a.js _stage13b.js _ui.part > _body13.part
        cat _head13.part _helpers.part _infra.part _body13.part _util10.part _shots13.part > scene.html
        sed 's#</style></head>#\#sub,\#labs{display:none!important}</style></head>#' scene.html > scene_nosub.html
        cd "$P" && SCENE=k2e13/scene.html VW=1350 VH=1080 RANGES=0-55.84 WORKERS=${WORKERS:-4} node render5.js full k2e13/full ;;
post)   cd "$P/k2e13" && mkdir -p post
        for i in 0 1 2 3; do PART=$i NPART=4 python3 ../k2e1/post.py full post & done; wait ;;
encode) ffmpeg -loglevel error -y -framerate 30 -i "$P/k2e13/post/f_%05d.jpg" -i "$E/mix/mix.wav" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$O/kuro2_ep13_5x4.mp4"
        cd "$O" && ffmpeg -loglevel error -y -i kuro2_ep13_5x4.mp4 -c:v libx264 -b:v 3900k -preset slow -pass 1 -an -f null /dev/null
        ffmpeg -loglevel error -y -i kuro2_ep13_5x4.mp4 -c:v libx264 -b:v 3900k -preset slow -pass 2 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart kuro2_ep13_5x4_share.mp4
        rm -f ffmpeg2pass-0.log* ;;
cover)  cd "$P" && mkdir -p k2e13/cv
        # background: subtitle-free frame (see COVER_T)
        SCENE=k2e13/scene_nosub.html VW=1350 VH=1080 TIMES=${COVER_T:-17.3} node render5.js test k2e13/cvr >/dev/null 2>&1
        cp k2e13/cvr/f_00000.jpg k2e13/cv/bg.jpg
        BY=240 BH=1440 MX=30 MY=40 SQ=1 python3 -I "$B/tools/jamo_cover.py" "$O/_mask.png" "지금은|결혼할|나이야" 1080 1920 '#000000' '#ffffff' '#ff0000' 2 1,1.3,1
        python3 -I "$B/tools/photo_jamo.py" k2e13/cv/bg.jpg "$O/_mask.png" "$O/KURO2_ep13_cover_jamo_feed_A.png" '#ffffff' '#ff3b30' '#000000' .5 3 .3
        python3 -I "$B/tools/photo_jamo.py" k2e13/cv/bg.jpg "$O/_mask.png" "$O/KURO2_ep13_cover_jamo_feed_B.png" '#0a0a0a' '#c8140c' '#ffffff' .4 3 .3
        rm -f "$O/_mask.png" ;;
shorts) python3 "$B/tools/shorts_pov.py" "$O/_pov.png" "지금은 결혼할 나이야" 640 120
        ffmpeg -loglevel error -y -i "$O/kuro2_ep13_5x4.mp4" -i "$O/_pov.png" -filter_complex "[0:v]scale=920:736:flags=lanczos,pad=1080:1920:80:640:black,setsar=1[b];[b][1:v]overlay=0:0" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O/kuro2_ep13_shorts_9x16.mp4"; rm -f "$O/_pov.png" ;;
*) echo "unknown step $s"; exit 1 ;;
esac; done
# 5:4 thumbnail (1350x1080), same text:
#   BY=40 BH=1000 MX=260 MY=24 SQ=1 TK=.14 python3 -I tools/jamo_cover.py out/_mask54.png "지금은|결혼할|나이야" 1350 1080 '#000000' '#ffffff' '#ff0000' 2 1,1.3,1
#   photo_jamo.py bg.jpg out/_mask54.png KURO2_ep13_thumb_5x4_{A,B}.png  (same color args as cover A/B)
