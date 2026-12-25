cd "$(dirname "$0")/.."; rm -rf l4/$1; bash l4/still.sh $1 $2 > l4/$1.log 2>&1; python3 l4/sheet.py l4/$1 4 20; cat l4/$1.log
