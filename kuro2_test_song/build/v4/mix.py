import subprocess
E='/home/user/kuro2/ep18/mix/sfx/';K='ksong/sfx/';S='kuro_assets/sfx/';TOT=66.35
WH=S+'S01_whoosh.mp3'
fx=[(E+'shutter.wav',0.0,.25,.5),(E+'shutter.wav',.44,.2,.45),
 (E+'roomtone.wav',.9,.25,5.6),(K+'needle.wav',3.38,.45,.35),(K+'crackle_long.wav',3.4,.13,3.2),
 (WH,6.25,.22,1.0),(K+'crackle_long.wav',6.4,.08,5.3),(S+'S28_ui_pop.mp3',9.05,.25,.5),('ksong2/sfx/thud.wav',9.64,.18,1.5),
 (WH,11.55,.22,1.0),(E+'roomtone.wav',11.7,.3,9.4),(S+'S28_ui_pop.mp3',13.7,.18,.4),(S+'S28_ui_pop.mp3',13.92,.18,.4),(S+'S28_ui_pop.mp3',14.14,.18,.4),
 (K+'ring.wav',16.2,.35,1.7),(K+'fail.wav',17.95,.35,1.0),(WH,18.6,.18,1.2),(K+'knock.wav',20.1,.6,1.0),
 (WH,21.0,.2,1.0),(E+'roomtone.wav',21.15,.25,6),(E+'steps.wav',22.3,.45,1.3),('ksong2/sfx/heart.wav',23.3,.4,3.6),
 (WH,26.95,.2,1.0),(E+'wtick.wav',27.1,.35,4.5),
 (WH,31.45,.2,1.0),(E+'traffic.wav',31.6,.08,5.4),
 (WH,36.85,.2,1.0),(E+'roomtone.wav',37.0,.25,7.2),(S+'S21_cash_register.mp3',40.55,.12,.8),(S+'S29_paper_crumple.mp3',40.75,.2,.6),
 (WH,44.15,.2,1.0),(S+'S29_paper_crumple.mp3',45.4,.25,1.2),('ksong2/sfx/drone.wav',46.8,.3,2.6),(E+'riser.wav',47.9,.2,1.5),('ksong2/sfx/subdrop.wav',49.35,.4,1.5),
 (S+'S04_crt_on.mp3',49.5,.15,.8),('ksong2/sfx/hum.wav',49.6,.12,4.4),
 (WH,53.85,.25,1.2),(E+'traffic.wav',54.0,.18,12.3),(S+'S28_ui_pop.mp3',54.16,.18,.4),(S+'S28_ui_pop.mp3',54.99,.18,.4)]
ins=['ksong2/vo/vo.wav']+[n for n,*_ in fx]
R='aresample=48000,aformat=channel_layouts=stereo';F=[f'[0:a]{R},asplit=2[vo][sc]']
for i,(n,t,v,d) in enumerate(fx):F.append(f'[{i+1}:a]{R},atrim=0:{d},afade=t=in:d={.02 if d<1.5 else .8},afade=t=out:st={max(0,d-(.2 if d<1.5 else 1.0)):.2f}:d={.2 if d<1.5 else 1.0},volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]')
F.append(''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={len(fx)}:normalize=0,lowpass=f=9000[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000','ksong2/mix0.wav'],check=True)
