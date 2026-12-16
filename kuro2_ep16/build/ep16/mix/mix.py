# KURO2 EP16 mix: VO + bed (G03 -> M08 hopeful ambient) + SFX, sidechain ducking, -14 LUFS
import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total']
TN=WT('p05','다음');TY=WT('p02','여러분도');TF=WT('p08','떨어져야');TU=WT('p08','올라가면');TW=WT('p11','가져오세요.')+.5
fx=[('S17_crowd_murmur',0,.02,TN),('traffic',0,.02,TN),
    ('S28_ui_pop',WT('p01','떨어지면,')-.2,.08,.6),('click',WT('p01','좋아집니다.')-.15,.5,.15),
    *[('click',TY+.12+i*.22,.22,.15) for i in range(4)],
    ('S28_ui_pop',WT('p03','"나만')-.1,.07,.6),('S28_ui_pop',WT('p03','아니구나"'),.09,.6),
    ('S12_page_turn',WT('p04','안')-.3,.1,1.0),('S01_whoosh',WT('p04','증거를,')-.25,.05,.8),('S12_page_turn',WT('p04','급하게'),.08,1.4),
    ('S03_glitch',WT('p05','딱'),.03,.9),
    ('traffic',TN-.1,.05,SG['p06']-TN),('S17_crowd_murmur',TN-.1,.04,SG['p06']-TN),('steps',TN-.1,.04,SG['p06']-TN),
    ('S11_notification',WT('p05','승진')-.35,.07,1.0),('click',WT('p05','털리거든요.')-.05,.5,.15),('S29_paper_crumple',WT('p05','털리거든요.'),.08,1.0),('S01_whoosh',WT('p05','털리거든요.'),.05,1.0),
    ('S01_whoosh',WT('p06','루소는')-.35,.08,1),('S04_crt_on',WT('p06','루소는')-.05,.05,1.2),
    ('traffic',SG['p06']-.1,.03,SG['p09']-SG['p06']),('S17_crowd_murmur',SG['p06']-.1,.03,SG['p09']-SG['p06']),
    ('S21_cash_register',WT('p07','배부르지')-.2,.04,1.2),
    ('stamp',TF+.2,.12,1.0),('click',TF+.4,.4,.15),('stamp',TU+.25,.12,1.0),('click',TU+.45,.4,.15),('S01_whoosh',WT('p08','스위치를')-.3,.05,1),
    ('S28_ui_pop',WT('p09','결국'),.08,.6),('S14_clock_tick',WT('p09','진통제일')-.1,.05,1.7),
    ('S17_crowd_murmur',SG['p10']-.1,.025,TOT-SG['p10']),
    ('S28_ui_pop',WT('p10','진짜'),.07,.6),('S28_ui_pop',WT('p10','필요한'),.07,.6),('S28_ui_pop',WT('p10','챙기는'),.07,.6),
    ('S04_crt_on',WT('p11','끄고,'),.05,.8),('snap',WT('p11','스위치부터')-.2,.12,.35),('click',WT('p11','다시'),.55,.15),('steps',TW,.04,3.0)]
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G03_girard_bgm_v3.mp3',A+'music/M08_hopeful_ambient_closing.mp3']
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
M1E=SG['p10']+.4;T2=SG['p10']-.4
F.append(f"[1:a]{R},atrim=0:{M1E+1:.2f},volume=0.075,afade=t=in:d=0.4,afade=t=out:st={M1E-.6:.2f}:d=1.0[m1]")
F.append(f"[2:a]{R},volume=0.09,afade=t=in:d=1.5,adelay={int(T2*1000)}|{int(T2*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,d) in enumerate(fx):
    fd=f",afade=t=in:d=0.15,afade=t=out:st={max(0,d-.3):.2f}:d=0.3" if d>=.6 else ""
    F.append(f"[{i+3}:a]{R},aloop=loop=-1:size=1440000,atrim=0:{d:.2f}{fd},volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
