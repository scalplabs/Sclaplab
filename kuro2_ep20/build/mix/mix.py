# KURO2 EP20 mix: VO + M02 piano bed + SFX (photo ticks, whooshes, clock, button zap, phone-off), sidechain ducking, -14 LUFS
import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__));PL=os.path.abspath(os.path.join(H,'../..'))
A=PL+'/kuro_assets/';SY=PL+'/ksong2/sfx/'
TL=json.load(open(os.path.join(H,'../timeline.json')));TOT=TL['total']
def WT(i,w,n=0):
    s=TL['segments'][i-1];c=lambda z:z.strip('.,?!');return [x['s'] for x in s['words'] if c(x['w'])==w][n]
fx=[('S01_whoosh',0.0,.05,1.0),('hum',0.2,.02,14.0),('S28_ui_pop',WT(2,'1976년'),.05,.6),('S28_ui_pop',WT(2,'좋아하는'),.06,.6),('S28_ui_pop',WT(2,'싫어하는'),.07,.6),
     ('S01_whoosh',9.0,.06,1.0),('S28_ui_pop',WT(3,'가까운'),.05,.6),('S01_whoosh',12.0,.07,1.2),
     ('S01_whoosh',14.25,.09,1.1)]
fx+=[('S12_page_turn',WT(5,w),.05,.7) for w in ['낯선','사람에','정보를','하나씩','더','알려줬어요']]
fx+=[('subdrop',WT(6,'떨어졌어요'),.07,1.5)]+[('S03_glitch',WT(7,w),.04,.5) for w in ['다른','하나씩','눈에','들어오니까요']]
fx+=[('drone',24.6,.03,4.0),('S01_whoosh',28.45,.1,1.2),('S12_page_turn',29.0,.06,1.0),('S01_whoosh',31.05,.07,1.0),
     ('S28_ui_pop',WT(11,'말'),.06,.6),('S28_ui_pop',WT(11,'잘난'),.06,.6),('S28_ui_pop',WT(11,'눈치'),.06,.6),('S01_whoosh',WT(12,'유독')+.2,.06,1.2),
     ('S01_whoosh',45.4,.07,1.0),('S01_whoosh',47.5,.05,1.0)]
ins=[os.path.join(H,'../vo/vo.wav'),A+'music/M02_reflective_piano_ending.mp3']
for n,*_ in fx:ins.append(SY+n+'.wav' if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
# piano drops out at the phone-off (43.6) and returns softly for the question card
F.append(f"[1:a]{R},aloop=loop=-1:size=2880000,atrim=0:{TOT:.2f},volume=0.09,afade=t=in:st=2.4:d=1.5,volume='if(between(t,24.6,28.5),0.4,1)':eval=frame,afade=t=out:st={TOT-2.6:.2f}:d=2.6[m1]")
for i,(n,t,v,d) in enumerate(fx):
    fd=f",afade=t=in:d=0.15,afade=t=out:st={max(0,d-.4):.2f}:d=0.4" if d>=.8 else ""
    F.append(f"[{i+2}:a]{R},aloop=loop=-1:size=1440000,atrim=0:{d:.2f}{fd},volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={1+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
