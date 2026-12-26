# after the redo pass: fill remaining frames, post, encode
cd "$(dirname "$0")"
until grep -q FIN render.log; do sleep 10; done
bash run_full.sh 0-349; N=$(ls full | wc -l); echo frames $N; [ $N -ge 10470 ] || exit 1
cd ../..; rm -rf pipeline/l4/post; bash make.sh post encode
