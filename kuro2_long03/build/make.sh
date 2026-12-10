#!/bin/bash
# KURO2 롱폼 03 「AI가 내 일자리를 뺏을까?」 (16:9, 8분 34초) 전체 재현 스크립트.
# usage: bash make.sh                     # vo mix render post encode
#        bash make.sh render post encode  # 원하는 단계만
set -e
B="$(cd "$(dirname "$0")" && pwd)"; P="$B/pipeline"; E="$B/ep"; O="$B/out"; mkdir -p "$O"
FX="highpass=f=320,lowpass=f=3600,equalizer=f=1500:t=q:w=1.2:g=6,acompressor=threshold=-24dB:ratio=6:attack=3:release=80:makeup=4,asoftclip=type=tanh:threshold=0.55,acrusher=bits=11:mix=0.25:mode=log,aecho=0.6:0.3:18:0.12,volume=1.1"
steps="${@:-vo mix render post encode}"
for s in $steps; do echo "== $s"; case $s in
setup)  bash "$P/setup.sh" ;;
vo)     cd "$E/vo"
        [ "$TTS_OK" = 1 ] && python3 run.py          # h01~z06.wav 가 이미 있으면 아무것도 안 함 (1테이크 원칙)
        python3 build_tl.py
        ffmpeg -v error -y -i vo_norm.wav -af "$FX" -ar 48000 -ac 1 vo_fx.wav
        cp timeline.json "$P/l3/timeline.json" ;;
mix)    python3 "$E/mix/mix.py" ;;
render) bash "$P/l3/build.sh"
        cd "$P" && SCENE=l3/scene.html VW=1920 VH=1080 RANGES=0-514.43 WORKERS=${WORKERS:-4} node render5.js full l3/full ;;
post)   cd "$P/l2" && mkdir -p post
        for i in 0 1 2 3; do PW=1920 PH=1080 PART=$i NPART=4 python3 ../k2e1/post.py full post & done; wait ;;
encode) ffmpeg -loglevel error -y -framerate 30 -i "$P/l3/post/f_%05d.jpg" -i "$E/mix/mix.wav" -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$O/kuro2_long03_16x9.mp4"
        cd "$O" && ffmpeg -loglevel error -y -i kuro2_long03_16x9.mp4 -c:v libx264 -b:v 1250k -preset slow -pass 1 -an -f null /dev/null
        ffmpeg -loglevel error -y -i kuro2_long03_16x9.mp4 -c:v libx264 -b:v 1250k -preset slow -pass 2 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart kuro2_long03_16x9_share.mp4
        rm -f ffmpeg2pass-0.log* ;;
*) echo "unknown step $s"; exit 1 ;;
esac; done
