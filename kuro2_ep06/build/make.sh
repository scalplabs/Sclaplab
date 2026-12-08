#!/bin/bash
# KURO2 EP06 「게으른 게 죄일까?」 전체 재현 스크립트.
# usage: bash make.sh                 # setup 빼고 전부 (vo mix render post encode cover shorts)
#        bash make.sh setup           # 처음 한 번
#        bash make.sh render post encode   # 원하는 단계만
set -e
B="$(cd "$(dirname "$0")" && pwd)"; P="$B/pipeline"; E="$B/ep06"; O="$B/out"; mkdir -p "$O"
FX="highpass=f=320,lowpass=f=3600,equalizer=f=1500:t=q:w=1.2:g=6,acompressor=threshold=-24dB:ratio=6:attack=3:release=80:makeup=4,asoftclip=type=tanh:threshold=0.55,acrusher=bits=11:mix=0.25:mode=log,aecho=0.6:0.3:18:0.12,volume=1.1"
steps="${@:-vo mix render post encode cover shorts}"
for s in $steps; do echo "== $s"; case $s in
setup)  bash "$P/setup.sh" ;;
vo)     cd "$E/vo"
        [ "$TTS_OK" = 1 ] && python3 run.py          # p01~p17.wav 가 이미 있으면 아무것도 안 함 (1테이크 원칙)
        python3 build_tl.py
        ffmpeg -v error -y -i vo_norm.wav -af "$FX" -ar 48000 -ac 1 vo_fx.wav
        cp timeline.json "$P/k2e6/timeline6.json" ;;
mix)    python3 "$E/mix/mix.py" ;;
render) cd "$P/k2e6"
        cat _head6.part _helpers.part _infra.part _tv6.part _body6.part _util6.part _shots6.part > scene.html
        sed 's#</style></head>#\#sub,\#labs{display:none!important}</style></head>#' scene.html > scene_nosub.html
        cd "$P" && SCENE=k2e6/scene.html VW=1350 VH=1080 RANGES=0-74 WORKERS=${WORKERS:-4} node render5.js full k2e6/full ;;
post)   cd "$P/k2e6" && mkdir -p post
        for i in 0 1 2 3; do PART=$i NPART=4 python3 ../k2e1/post.py full post & done; wait ;;
encode) ffmpeg -loglevel error -y -framerate 30 -i "$P/k2e6/post/f_%05d.jpg" -i "$E/mix/mix.wav" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart "$O/kuro2_ep06_5x4.mp4"
        cd "$O" && ffmpeg -loglevel error -y -i kuro2_ep06_5x4.mp4 -c:v libx264 -b:v 3900k -preset slow -pass 1 -an -f null /dev/null
        ffmpeg -loglevel error -y -i kuro2_ep06_5x4.mp4 -c:v libx264 -b:v 3900k -preset slow -pass 2 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart kuro2_ep06_5x4_share.mp4
        rm -f ffmpeg2pass-0.log* ;;
cover)  cd "$P"
        # (1) 도트 글자 썸네일 A/B: 자막 없는 장면 7.6s / 55.2s
        SCENE=k2e6/scene_nosub.html VW=1350 VH=1080 TIMES=7.6,55.2 node render5.js test k2e6/cvr >/dev/null 2>&1
        cp k2e6/cvr/f_00000.jpg k2e6/cv/A.jpg; cp k2e6/cvr/f_00001.jpg k2e6/cv/B.jpg
        for x in "A A 0.55" "B B 0.5"; do set -- $x
          OUT="$O" NAME=KURO2_ep06_cover_9x16_$1 LINES="게으른 게,정말,죄일까?" GREEN=2 PHOTO=k2e6/cv/$2.jpg CX=$3 TW=1080 TH=1920 BY=240 BH=1440 LS=560 LDY=380 ACCENT=226,22,22 DARK=.42 LOGOA=.22 python3 tools/make_cover.py
        done; rm -f "$O"/*_s.jpg
        # (2) 최종 썸네일: 각진 조립 글자 + 모자이크 배경, 3:4 피드 영역(y 240~1680)에 글자
        BY=240 BH=1440 MX=30 MY=40 SQ=1 python3 -I tools/jamo_cover.py "$O/_mask.png" "게으른게|정말|죄일까?" 1080 1920 '#000000' '#ffffff' '#ff0000' 2
        python3 -I tools/photo_jamo.py k2e6/cv/cover_bg_mosaic.jpg "$O/_mask.png" "$O/KURO2_ep06_cover_jamo_feed_A.png" '#ffffff' '#ff3b30' '#000000' .5 3 .3
        python3 -I tools/photo_jamo.py k2e6/cv/cover_bg_mosaic.jpg "$O/_mask.png" "$O/KURO2_ep06_cover_jamo_feed_B.png" '#0a0a0a' '#c8140c' '#ffffff' .4 3 .3
        rm -f "$O/_mask.png" ;;
shorts) ffmpeg -loglevel error -y -i "$O/kuro2_ep06_5x4.mp4" -vf "scale=1080:864:flags=lanczos,pad=1080:1920:0:528:black,setsar=1" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O/kuro2_ep06_shorts_9x16.mp4" ;;
*) echo "unknown step $s"; exit 1 ;;
esac; done
