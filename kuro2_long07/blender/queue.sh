#!/bin/bash
# 이어뽑기 대기열.  queue.sh <작업폴더> <파이썬> <코어>   작업폴더/jobs.txt 한 줄 = "스크립트 샷 가로 샘플"
# 끝난 샷은 <샷>.ok 표시가 생기고 다시 안 뽑는다. 끊기면 마지막 프레임부터 이어서 뽑는다. 80분이 넘으면 샷 하나를 끝낸 뒤 멈춘다.
S=$1; PY=$2; C=$3; cd "$(dirname "$0")"; T0=$SECONDS
while read -r -u 8 P s W N; do   # 목록은 8번으로 읽는다. 안에서 도는 프로그램이 표준입력을 먹지 못하게
  [ -z "$s" ] || [ -f $S/$s.ok ] && continue
  exec 9>$S/$s.lock; flock -n 9 || continue
  [ -f $S/$s.ok ] && continue
  D=$S/c_$s; mkdir -p $D; n=$(ls $D | wc -l); k=$((n>0?n-1:0))
  FRAMES=$k- taskset -c $C $PY -W ignore $P $s $W $N $D 2>&1 | grep -E 'Error:|  File'; rc=${PIPESTATUS[0]}
  [ $rc -eq 0 ] || { echo "$s 실패 $rc"; continue; }
  PRE="-framerate 24" bash bloom.sh $D/${s}_%04d.png $S/$s.mp4 -c:v libx264 -crf 17 -pix_fmt yuv420p && touch $S/$s.ok; n=$(ls $D | wc -l)
  echo "$s ${n}프레임, $((SECONDS-T0))초째"; ffmpeg -loglevel error -i $S/$s.mp4 -vf "tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - | grep YAVG | cut -d= -f2 | awk '{printf "%.1f ",$1}'; echo
  [ -f $S/$s.ok ] && [ -s $S/$s.mp4 ] && rm -r "$S/c_$s"   # 디스크가 작아서 끝난 샷의 낱장은 지운다
  [ $((SECONDS-T0)) -gt 5000 ] && break
done 8< $S/jobs.txt < /dev/null
