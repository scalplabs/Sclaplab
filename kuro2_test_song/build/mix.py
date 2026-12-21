import subprocess
E='/home/user/kuro2/ep18/mix/sfx/';K='ksong/sfx/';WH='kuro_assets/sfx/S01_whoosh.mp3';TOT=49.66
fx=[(K+'needle.wav',3.38,.45,.35),(K+'crackle_long.wav',3.4,.15,46.2),
 (E+'roomtone.wav',0,.3,12),(E+'roomtone.wav',11.9,.15,1.3),(WH,12.2,.1,1.2),
 (E+'traffic.wav',12.6,.16,20),(E+'traffic.wav',32.4,.16,17.3)]
ins=['ksong/vo/vo.wav']+[n for n,*_ in fx]
R='aresample=48000,aformat=channel_layouts=stereo';F=[f'[0:a]{R},asplit=2[vo][sc]']
for i,(n,t,v,d) in enumerate(fx):F.append(f'[{i+1}:a]{R},atrim=0:{d},afade=t=in:d={.05 if d<1 else 1.0},afade=t=out:st={max(0,d-(.2 if d<1 else 1.2)):.2f}:d={.2 if d<1 else 1.2},volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]')
F.append(''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={len(fx)}:normalize=0,lowpass=f=9000[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000','ksong/mix0.wav'],check=True)
