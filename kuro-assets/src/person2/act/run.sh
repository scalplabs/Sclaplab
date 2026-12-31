# run.sh who clip,clip : cloth for the new clips, then the finished person
cd /home/user/work; . ve/bin/activate; export P2_WORK=/home/user/work/p9/ KURO_CLIPS=/home/user/work/o/act_$1.glb; P=/home/user/sclaplab/kuro-assets/src/person2
python $P/build.py $1 sim $2 && python $P/build.py $1 glb && echo OK $1
