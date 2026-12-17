# KURO2 EP17 mix: VO + bed (G03 -> M08 hopeful ambient) + SFX, sidechain ducking, -14 LUFS
import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total']
def WE(i,w,n=0):
    s=[x for x in TL['segments'] if x['id']==i][0];c=lambda z:z.strip('.,?!"\'');return [x['s'] for x in s['words'] if c(x['w'])==c(w)][n]
T7=WE('p07','그');T10=SG['p10']-.1;TWK=SG['p10']-.1+1.5
fx=[('S17_crowd_murmur',0,.02,SG['p03']-.1),('traffic',0,.015,SG['p03']-.1),
    ('S28_ui_pop',.15,.07,.6),('click',WE('p01','무너지면'),.45,.15),('click',WE('p01','안심하는')+.1,.55,.15),
    ('S01_whoosh',SG['p02']-.1,.05,.9),('S28_ui_pop',WE('p02','남의'),.07,.6),('S28_ui_pop',WE('p02','몰래'),.06,.6),
    ('S01_whoosh',SG['p03']+.05,.08,1),('S04_crt_on',SG['p03']+.6,.05,1.2),('stamp',WE('p03','가장'),.1,1.0),
    ('traffic',SG['p03']-.1,.03,SG['p07']-SG['p03']),('S17_crowd_murmur',SG['p03']-.1,.035,SG['p07']-SG['p03']),
    ('S28_ui_pop',WE('p04','모르는'),.06,.6),('S28_ui_pop',WE('p04','가까운'),.08,.6),('S03_glitch',WE('p04','세게'),.03,.7),
    ('S28_ui_pop',SG['p05'],.06,.6),('click',WE('p05','잘되면',1),.4,.15),('S01_whoosh',WE('p05','성적표가')-.2,.05,.8),('stamp',WE('p05','성적표가')+.25,.1,1.0),
    ('S01_whoosh',WE('p06','넘어지면')-.1,.06,.8),('stamp',WE('p06','넘어지면')+.3,.13,1.0),('click',WE('p06','넘어지면')+.3,.4,.15),('S21_cash_register',WE('p06','올라가요'),.035,1.2),
    ('S17_crowd_murmur',SG['p07']-.1,.02,SG['p09']-SG['p07']),
    ('S11_notification',WE('p07','망했다고')-.25,.07,1.0),*[('S28_ui_pop',WE('p07','망했다고')-.25+d,.05,.6) for d in (.55,.8,1.25,1.65,2.05,2.45)],
    ('S01_whoosh',T7-.15,.05,.8),('S03_glitch',WE('p07','신나'),.025,.7),
    ('S28_ui_pop',WE('p08','아니에요'),.06,.6),('S28_ui_pop',WE('p08','옆에'),.07,.6),
    ('traffic',SG['p09']-.1,.03,SG['p10']-SG['p09']),('click',WE('p09','잘됐을')+.2,.45,.15),('click',WE('p09','잘됐을')+.5,.35,.15),('S05_off',WE('p09','잘됐을')+.5,0,0),
    ('click',T10+.3,.45,.15),('steps',TWK,.04,3.5),('S28_ui_pop',WE('p10','박수'),.07,.6),('S17_crowd_murmur',T10,.02,TOT-T10)]
fx=[f for f in fx if f[3]>0]
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G03_girard_bgm_v3.mp3',A+'music/M08_hopeful_ambient_closing.mp3']
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
M1E=SG['p09']+.4;T2=SG['p09']-.4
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
