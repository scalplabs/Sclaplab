# KURO2 EP18 mix: VO + bed (M02 reflective piano -> M08 hopeful ambient) + city/river SFX, sidechain ducking, -14 LUFS
import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
TOT=TL['total']
def WE(i,w,n=0):
    s=[x for x in TL['segments'] if x['id']==i][0];c=lambda z:z.strip('.,?!"\'');return [x['s'] for x in s['words'] if c(x['w'])==c(w)][n]
S2=SG['p02']-.1;S3=SG['p03']-.1;S5=SG['p05']-.1;S6=SG['p06']-.1;S7=SG['p07']-.1;S9=SG['p09']-.1;S10=SG['p10']-.1
fx=[('S01_whoosh',0,.05,1.2),('riser',.1,.03,S2-.2),('S28_ui_pop',WE('p01','르상티망이라는'),.06,.6),
    ('traffic',S2,.05,S7-S2),('S17_crowd_murmur',S2,.025,S7-S2),('S01_whoosh',S2+2.6,.09,1.0),
    ('S11_notification',WE('p03','잘나가는')-.2,.07,1.0),('S28_ui_pop',WE('p03','잘나가는')+.3,.05,.6),('S28_ui_pop',WE('p03','부자들'),.05,.6),
    ('sigh',WE('p03','한숨')-.15,.06,1.0),('S10_phone_tap',WE('p03','한마디')-.9,.05,.7),('S28_ui_pop',WE('p03','한마디')-.3,.06,.6),
    ('S28_ui_pop',WE('p04','부러움과'),.05,.6),('S28_ui_pop',WE('p04','초라함'),.05,.6),
    ('S01_whoosh',WE('p05','니체는')-.25,.1,.9),('stamp',WE('p05','니체는')+.05,.08,1.0),('S04_crt_on',WE('p05','니체는')+.1,.04,1.2),('S28_ui_pop',WE('p05','이길'),.06,.6),
    ('riser',S6,.03,S7-S6),('S28_ui_pop',WE('p06','나를'),.07,.6),
    ('roomtone',S7,.05,TOT-S7),('traffic',S7,.012,TOT-S7),
    ('S28_ui_pop',WE('p07','요즘은'),.05,.6),('S28_ui_pop',WE('p08','원하던'),.05,.6),
    ('steps',S9+.3,.05,S10+2.5-S9),('S28_ui_pop',WE('p09','솔직해지고'),.05,.6),('S01_whoosh',S10+.3,.05,1.2),('S28_ui_pop',WE('p10','깎아내린'),.06,.6)]
fx=[f for f in fx if f[3]>0]
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/M02_reflective_piano_ending.mp3',A+'music/M08_hopeful_ambient_closing.mp3']
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
M1E=S9+.6;T2=S9-.6
F.append(f"[1:a]{R},aloop=loop=-1:size=2880000,atrim=0:{M1E+1:.2f},volume=0.085,afade=t=in:d=1.2,afade=t=out:st={M1E-.8:.2f}:d=1.4[m1]")
F.append(f"[2:a]{R},volume=0.095,afade=t=in:d=1.8,adelay={int(T2*1000)}|{int(T2*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.4:.2f}:d=2.4[m2]")
for i,(n,t,v,d) in enumerate(fx):
    fd=f",afade=t=in:d=0.2,afade=t=out:st={max(0,d-.4):.2f}:d=0.4" if d>=.8 else ""
    F.append(f"[{i+3}:a]{R},aloop=loop=-1:size=1440000,atrim=0:{d:.2f}{fd},volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
