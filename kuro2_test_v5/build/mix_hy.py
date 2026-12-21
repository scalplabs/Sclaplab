import subprocess
A='kuro_assets/'
fx=[('S01_whoosh',0,.06,.8),('/home/user/kuro2/ep18/mix/sfx/shutter.wav',.27,.05,.4),('/home/user/kuro2/ep18/mix/sfx/shutter.wav',.54,.05,.4),('S01_whoosh',.78,.08,1.0),('S28_ui_pop',1.65,.06,.6)]
fx+=[('/home/user/kuro2/ep18/mix/sfx/stamp.wav',t+.2,.03,.5) for t in [2.8,3.31,3.8,4.38,4.85,5.35]]
fx+=[('/home/user/kuro2/ep18/mix/sfx/riser.wav',4.5,.04,1.5),('/home/user/kuro2/ep18/mix/sfx/stamp.wav',6.12,.09,1.0),('S17_crowd_murmur',6.15,.03,1.6),('S01_whoosh',7.62,.09,.9),('S28_ui_pop',8.84,.05,.6),('S28_ui_pop',9.44,.06,.6)]
ins=['k2t10/vo_hy/vo.wav',A+'music/M01_investigative_explainer_90bpm.mp3']+[n if n.startswith('/') else A+f'sfx/{n}.mp3' for n,*_ in fx]
R='aresample=48000,aformat=channel_layouts=stereo';F=[f'[0:a]{R},asplit=2[vo][sc]',f'[1:a]{R},atrim=0:11,volume=0.09,afade=t=in:d=0.6,afade=t=out:st=10.0:d=1[m]']
for i,(n,t,v,d) in enumerate(fx):F.append(f'[{i+2}:a]{R},atrim=0:{d},afade=t=out:st={max(0,d-.25):.2f}:d=0.25,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]')
F.append('[m]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={1+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append('[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:11,loudnorm=I=-14:TP=-1.5:LRA=11[out]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000','k2t10/mix_hy.wav'],check=True)
