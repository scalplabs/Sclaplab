import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']};SE={s['id']:s['end'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total']
T_TYP=SG['p02']+.05;T_SEND=WT('p02','거절하면')+.1;T_REP=WT('p02','착한')-.15
T_M2=SG['p10']-.1;T_PEEL=WT('p11','이름표')-.3
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G03_girard_bgm_v3.mp3',A+'music/M08_hopeful_ambient_closing.mp3']
fx=[('S17_crowd_murmur',0,.035,SG['p05']-.1),('crack',WT('p01','손해')-.1,.22,.7),
    ('typing',T_TYP,.13,T_SEND-.25-T_TYP+.05),('S28_ui_pop',T_SEND,.12,1),('S11_notification',T_REP,.14,1.2),('S11_notification',T_REP+.6,.07,1),
    ('S29_paper_crumple',WT('p03','사탕')-.25,.10,1.2),('S01_whoosh',SG['p04']-.15,.05,1),
    ('S01_whoosh',SG['p05']-.15,.06,1),('S28_ui_pop',WT('p06','위반이죠')-.05,.08,1),
    ('S04_crt_on',SG['p07']-.15,.07,1.5),('wind',SG['p07']-.1,.06,SG['p08']-SG['p07']+.6),('birds',SG['p08']+.4,.07,SG['p09']-SG['p08']-.2),
    ('S01_whoosh',SG['p09']-.15,.05,1),('S17_crowd_murmur',SG['p09']-.1,.03,TOT-SG['p09']),
    ('peel',T_PEEL+.6,.16,.9),('S12_page_turn',T_PEEL+1.9,.07,1)]
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SE['p03']+.05,SG['p04']+.1
F.append(f"[1:a]{R},atrim=0:{T_M2+1:.2f},volume=0.075,volume='if(between(t,{q0:.2f},{q1:.2f}),0.12,1)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={T_M2-.3:.2f}:d=1.1[m1]")
F.append(f"[2:a]{R},volume=0.085,afade=t=in:d=1.2,adelay={int(T_M2*1000)}|{int(T_M2*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,d) in enumerate(fx):
    F.append(f"[{i+3}:a]{R},aloop=loop=-1:size=480000,atrim=0:{d:.2f},afade=t=out:st={max(0,d-.4):.2f}:d=0.4,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
