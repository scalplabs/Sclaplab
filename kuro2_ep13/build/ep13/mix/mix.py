import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']};SE={s['id']:s['end'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total']
T_STOP=WT('p09','끝난다는');T_WR=WT('p09','그때,')-.12;T_I1=WT('p03','단톡방엔')+.15;T_I3=WT('p03','올라옵니다.')+.25;T_POV=WT('p03','단톡방엔')-.15
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G01_girard_bgm_v1.mp3',A+'music/M08_hopeful_ambient_closing.mp3']
fx=[('flap',.05,.16,2.2),('S17_crowd_murmur',0,.045,SG['p03']-.1),('steps',0,.035,SG['p03']-.1),('S01_whoosh',SG['p02']-.25,.05,1),
    ('S01_whoosh',SG['p03']-.25,.05,1),('roomtone',SG['p03']-.1,.05,SG['p04']-SG['p03']),('S01_whoosh',T_POV-.15,.05,1),
    ('S11_notification',T_I1-.5,.12,1.2),('S11_notification',T_I1,.14,1.2),('S11_notification',T_I3,.14,1.2),
    ('S01_whoosh',SG['p04']-.25,.05,1),('roomtone',SG['p04']-.1,.04,SG['p05']-SG['p04']),('S28_ui_pop',WT('p04','몇인데.'),.12,.8),
    ('S17_crowd_murmur',SG['p05']-.1,.04,SG['p06']-SG['p05']),('flap',WT('p05','정했어?')-.15,.1,1.0),
    ('roomtone',SG['p06']-.1,.04,SG['p07']-SG['p06']),('S04_crt_on',WT('p06','뉴스에서.')-.05,.07,1.4),
    ('S04_crt_on',SG['p07']-.15,.06,1.5),('steps',SG['p07']-.1,.09,SG['p09']-SG['p07']),('S17_crowd_murmur',SG['p07']-.1,.025,SG['p09']-SG['p07']),
    ('S01_whoosh',SG['p09']-.25,.05,1),('S14_clock_tick',SG['p09']-.1,.09,T_STOP-SG['p09']+.1),
    ('wtick',T_WR+.1,.12,SG['p10']-T_WR),('S01_whoosh',SG['p10']-.25,.05,1),('S17_crowd_murmur',SG['p10']-.1,.03,SG['p11']-SG['p10']),
    ('S12_page_turn',SG['p11']-.05,.06,1),('pen',WT('p11','숨')-.1,.11,1.3),('roomtone',SG['p11']-.1,.04,TOT-SG['p11'])]
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SE['p04']+.05,SG['p05']+.15
M1E=T_STOP+.2
F.append(f"[1:a]{R},atrim=0:{M1E+1:.2f},volume=0.075,volume='if(between(t,{q0:.2f},{q1:.2f}),0.15,1)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={M1E-.2:.2f}:d=0.6[m1]")
F.append(f"[2:a]{R},volume=0.085,afade=t=in:d=1.0,adelay={int(T_WR*1000)}|{int(T_WR*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,d) in enumerate(fx):
    F.append(f"[{i+3}:a]{R},aloop=loop=-1:size=1440000,atrim=0:{d:.2f},afade=t=out:st={max(0,d-.3):.2f}:d=0.3,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
