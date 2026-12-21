import subprocess
E='/home/user/kuro2/ep18/mix/sfx/';K='ksong/sfx/';WH='kuro_assets/sfx/S01_whoosh.mp3';TOT=49.66
fx=[(WH,t-.25,.12,.8) for t in [10.3,14.6,20.0,26.1,30.1,34.45,39.4,41.6]]
fx+=[(WH,.3,.12,1.0),(K+'needle.wav',3.72,.5,.35),(K+'crackle_long.wav',3.75,.16,37.85),(K+'crackle_long.wav',46.0,.1,3.66),
 (K+'knock.wav',15.72,.3,.25),(K+'knock.wav',15.95,.27,.25),(K+'knock.wav',16.18,.3,.25),
 (E+'click.wav',16.95,.25,.12),(E+'steps.wav',17.4,.3,1.4),(E+'wtick.wav',20.05,.18,5.9),
 (E+'roomtone.wav',0,.25,12),(E+'traffic.wav',41.6,.18,4.4)]
ins=['ksong/vo/vo.wav']+[n for n,*_ in fx]
R='aresample=48000,aformat=channel_layouts=stereo';F=[f'[0:a]{R},asplit=2[vo][sc]']
for i,(n,t,v,d) in enumerate(fx):F.append(f'[{i+1}:a]{R},atrim=0:{d},afade=t=in:d=0.05,afade=t=out:st={max(0,d-.4):.2f}:d=0.4,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]')
F.append(''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={len(fx)}:normalize=0,lowpass=f=9000[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000','ksong/mix0.wav'],check=True)
