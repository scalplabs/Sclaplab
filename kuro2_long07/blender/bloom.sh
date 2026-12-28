#!/bin/bash
# 빛 번짐(bloom): 밝은 곳만 흐려서 더한다. bloom.sh <입력> <출력> [인코딩 옵션...]
i=$1; o=$2; shift 2
ffmpeg -loglevel error -y $PRE -i "$i" -filter_complex "[0]format=gbrp,split=3[a][b][c];[b]lutrgb=r='max(0,val-175)*2.4':g='max(0,val-175)*2.4':b='max(0,val-175)*2.4',gblur=sigma=5[b1];[c]lutrgb=r='max(0,val-190)*2.2':g='max(0,val-190)*2.2':b='max(0,val-190)*2.2',gblur=sigma=26[c1];[a][b1]blend=all_mode=screen:all_opacity=.45[x];[x][c1]blend=all_mode=screen:all_opacity=.55,noise=alls=3:allf=t" "$@" "$o"
