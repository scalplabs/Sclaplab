import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']};SE={s['id']:s['end'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total']
T_TYP=WT('p03','엄마')-.25;T_TE=WT('p03','거잖아.')+.45;T_DEL0=SG['p03']+3.75;T_DEL1=SG['p04']-.15;T_M1=SG['p04']+.25;T_M2=WT('p04','이제')-.15
T_MB=SG['p10']-.1;T_CUT=WT('p06','사라지면')+.05;T_END=SG['p11']-.1
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G02_girard_bgm_v2.mp3',A+'music/M08_hopeful_ambient_closing.mp3']
fx=[('roomtone',0,.05,SG['p02']-.1),('S17_crowd_murmur',SG['p02']-.1,.05,SG['p03']-SG['p02']),('S01_whoosh',SG['p02']-.2,.05,1),
    ('roomtone',SG['p03']-.1,.05,SG['p06']-SG['p03']),('typing',T_TYP,.12,T_TE-T_TYP),('backspace',T_DEL0,.10,T_DEL1-T_DEL0),
    ('S11_notification',T_M1,.13,1.2),('S11_notification',T_M2,.15,1.2),
    ('S04_crt_on',SG['p06']-.15,.07,1.5),('snap',T_CUT,.16,1.4),('clatter',T_CUT+.2,.16,1.6),
    ('S04_crt_on',SG['p07']-.15,.07,1.5),('roomtone',SG['p07']-.1,.06,SG['p10']-SG['p07']),
    ('plank',WT('p09','남')-.05,.18,1.3),('S01_whoosh',SG['p10']-.2,.05,1),('roomtone',SG['p10']-.1,.05,TOT-SG['p10']),
    ('S12_page_turn',T_END+.2,.06,1),('pen',WT('p11','오늘은,')+.2,.10,.7),('pen',WT('p11','이유를,')-.1,.12,1.9)]
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SE['p03']+.05,SG['p04']+.1;q2,q3=SG['p05']-.1,SE['p05']+.2
F.append(f"[1:a]{R},atrim=0:{T_MB+1:.2f},volume=0.075,volume='if(between(t,{q0:.2f},{q1:.2f})+between(t,{q2:.2f},{q3:.2f}),0.15,1)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={T_MB-.3:.2f}:d=1.1[m1]")
F.append(f"[2:a]{R},volume=0.085,afade=t=in:d=1.2,adelay={int(T_MB*1000)}|{int(T_MB*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,d) in enumerate(fx):
    F.append(f"[{i+3}:a]{R},aloop=loop=-1:size=1440000,atrim=0:{d:.2f},afade=t=out:st={max(0,d-.4):.2f}:d=0.4,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
