# after the redo pass: fill remaining frames, post, encode
cd "$(dirname "$0")"
until grep -q FIN render.log && ! pgrep -f "render5.js full" >/dev/null; do sleep 10; done
bash run_full.sh; N=$(ls full | wc -l); echo frames $N; [ $N -ge 10606 ] || exit 1
cd ../..; rm -rf pipeline/l4/post; bash make.sh post encode
