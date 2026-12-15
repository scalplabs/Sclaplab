# KURO2 EP14 mix: VO + bed (M07 noir jazz -> M02 reflective piano) + SFX, sidechain ducking, -14 LUFS
import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']};SE={s['id']:s['end'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total']
T_STOP=WT('p11','멈춘');T_DEL=WT('p11','있나요?')+.25;T_HOME=WT('p11','사람이')+.05
sw=[SG['p11']-.1+k*.42+.3 for k in range(10) if SG['p11']-.1+k*.42+.3<T_STOP]
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/M01_investigative_explainer_90bpm.mp3',A+'music/M02_reflective_piano_ending.mp3']
fx=[('roomtone',0,.05,SG['p05']-.1),('S11_notification',SG['p02']-.05,.12,1.2),
    ('S28_ui_pop',WT('p02','하트를'),.11,.6),('S28_ui_pop',WT('p02','하트를')+.22,.09,.6),('S28_ui_pop',WT('p02','하트를')+.44,.08,.6),
    ('S11_notification',WT('p02','차가')+.1,.1,1.2),('S28_ui_pop',WT('p02','정색하죠.'),.1,.8),
    ('S01_whoosh',SG['p03']-.3,.05,1),('S14_clock_tick',SE['p03']+.1,.07,SG['p04']-SE['p03']),
    ('stamp',WT('p04','아닌데')+.05,.14,1.2),('stamp',WT('p04','반칙일까요.')+.05,.16,1.2),
    ('S04_crt_on',SG['p05']-.2,.06,1.4),('S17_crowd_murmur',SG['p05']-.1,.04,SG['p07']-SG['p05']),
    ('S28_ui_pop',SG['p06']+.05,.1,.6),('S28_ui_pop',WT('p06','누구'),.1,.6),('S28_ui_pop',WT('p06','통장에'),.1,.6),('S28_ui_pop',WT('p06','있어도'),.1,.6),
    ('S21_cash_register',WT('p06','똑같은'),.1,1.5),
    ('S01_whoosh',SG['p07']-.3,.05,1),('S17_crowd_murmur',SG['p07']-.1,.025,SG['p08']-SG['p07']),('S21_cash_register',WT('p07','산')+.05,.12,1.5),
    ('S01_whoosh',SG['p08']-.3,.05,1),('roomtone',SG['p08']-.1,.04,SG['p09']-SG['p08']),
    ('shutter',WT('p08','더')-.1,.09,.8),('shutter',WT('p08','내일도'),.09,.8),('shutter',WT('p08','나옵니다.'),.09,.8),
    ('S17_crowd_murmur',SG['p09']-.1,.03,SG['p10']-SG['p09']),
    ('shutter',WT('p09','얼굴도'),.08,.8),('shutter',WT('p09','귀여움도'),.08,.8),
    ('shutter',WT('p09','전부'),.07,.5),('shutter',WT('p09','전부')+.18,.07,.5),('shutter',WT('p09','전부')+.36,.07,.5),
    ('S01_whoosh',SG['p10']-.3,.05,1),('S17_crowd_murmur',SG['p10']-.1,.035,SG['p11']-SG['p10']),('steps',SG['p10']-.1,.04,SG['p11']-SG['p10']),
    ('S01_whoosh',WT('p10','안')-.4,.05,1.8),
    ('S28_ui_pop',T_HOME,.08,.6),('S10_phone_tap',T_DEL-.6,.1,.6),('S29_paper_crumple',T_DEL,.08,.9),('roomtone',SG['p11']-.1,.04,TOT-SG['p11'])]
fx+= [('S10_phone_tap',t,.06,.4) for t in sw]
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SE['p03']+.05,SG['p04']+.1
M1E=SG['p09']+.3; T2=SG['p09']-.3
F.append(f"[1:a]{R},atrim=0:{M1E+1:.2f},volume=0.075,volume='if(between(t,{q0:.2f},{q1:.2f}),0.2,1)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={M1E-.5:.2f}:d=0.8[m1]")
F.append(f"[2:a]{R},volume=0.09,afade=t=in:d=1.2,adelay={int(T2*1000)}|{int(T2*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,d) in enumerate(fx):
    F.append(f"[{i+3}:a]{R},aloop=loop=-1:size=1440000,atrim=0:{d:.2f},afade=t=out:st={max(0,d-.3):.2f}:d=0.3,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
