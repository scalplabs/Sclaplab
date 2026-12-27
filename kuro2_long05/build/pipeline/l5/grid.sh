#!/bin/bash
# grid.sh DIR OUT cols : contact sheet of stills
cd "$(dirname "$0")"; ffmpeg -v error -y -pattern_type glob -i "$1/t_*.jpg" -vf "scale=960:-1,tile=${3:-2}x$(( ($(ls $1/t_*.jpg | wc -l)+${3:-2}-1)/${3:-2} ))" -frames:v 1 $2
