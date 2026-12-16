# KURO2 EP15 mix: VO + bed (G01 -> M08 hopeful ambient) + SFX, sidechain ducking, -14 LUFS
import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']};SE={s['id']:s['end'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total']
TZ=WT('p02','알베르')-.3;TN=WT('p10','편해지고')-.05
fx=[('traffic',0,.05,SG['p03']),('S17_crowd_murmur',.3,.025,SG['p03']),
    ('S01_whoosh',TZ-.05,.08,1),('S04_crt_on',TZ+.25,.05,1.2),
    ('traffic',SG['p03']-.1,.03,SG['p04']-SG['p03']),('S17_crowd_murmur',SG['p03']-.1,.04,SG['p04']-SG['p03']),('steps',SG['p03']-.1,.04,SG['p04']-SG['p03']),
    ('S28_ui_pop',WT('p03','"아'),.1,.6),('S28_ui_pop',WT('p03','부조리하다'),.1,.6),('S28_ui_pop',WT('p03','억울하거나'),.1,.6),
    ('S01_whoosh',SG['p04']-.3,.06,1.2),('S03_glitch',WT('p04','달라요')-.4,.05,.6),
    ('traffic',SG['p05']-.1,.06,SG['p06']-SG['p05']),('S17_crowd_murmur',SG['p05']-.1,.05,SG['p06']-SG['p05']),
    ('S28_ui_pop',WT('p06','"나'),.1,.6),('S28_ui_pop',WT('p06','내'),.1,.6),('S01_whoosh',WT('p06','내')+.1,.05,1.5),
    ('S10_phone_tap',WT('p06','아무리')+.05,.08,.4),('S10_phone_tap',WT('p06','아무리')+.35,.08,.4),('S10_phone_tap',WT('p06','아무리')+.6,.08,.4),
    ('S11_notification',WT('p06','우주는'),.06,1.0),('stamp',WT('p06','읽씹'),.12,1.2),
    ('S01_whoosh',SG['p07']-.3,.05,1),('traffic',SG['p07']-.1,.04,SG['p08']-SG['p07']),('S17_crowd_murmur',SG['p07']-.1,.04,SG['p08']-SG['p07']),
    ('roomtone',SG['p08']-.1,.04,SG['p09']-SG['p08']),('S17_crowd_murmur',SG['p08']-.1,.015,SG['p09']-SG['p08']),('S12_page_turn',WT('p08','주인공')-.05,.12,1.2),
    ('S17_crowd_murmur',SG['p09']-.1,.035,SG['p10']-SG['p09']),('stamp',WT('p09','재판을')+.2,.12,1),
    ('S28_ui_pop',WT('p09','"햇빛'),.1,.6),('stamp',WT('p09','장례식')+.3,.14,1.2),('stamp',WT('p09','냉혈한'),.15,1.2),
    ('S31_metal_door',SG['p10']-.1,.05,1.6),('roomtone',SG['p10']-.1,.05,TN-SG['p10']),('S01_whoosh',TN-.3,.06,1.2),('traffic',TN,.02,SG['p11']-TN),
    ('S17_crowd_murmur',SG['p11']-.1,.03,TOT-SG['p11']),('steps',SG['p11']-.1,.035,3.0)]
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G01_girard_bgm_v1.mp3',A+'music/M08_hopeful_ambient_closing.mp3']
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
M1E=SG['p10']+.4;T2=SG['p10']-.4
F.append(f"[1:a]{R},atrim=0:{M1E+1:.2f},volume=0.075,afade=t=in:d=0.4,afade=t=out:st={M1E-.6:.2f}:d=1.0[m1]")
F.append(f"[2:a]{R},volume=0.09,afade=t=in:d=1.5,adelay={int(T2*1000)}|{int(T2*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,d) in enumerate(fx):
    F.append(f"[{i+3}:a]{R},aloop=loop=-1:size=1440000,atrim=0:{d:.2f},afade=t=in:d=0.15,afade=t=out:st={max(0,d-.3):.2f}:d=0.3,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
