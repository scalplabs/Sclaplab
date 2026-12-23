# KURO2 EP19 mix: VO + M02 piano bed + SFX (photo ticks, whooshes, clock, button zap, phone-off), sidechain ducking, -14 LUFS
import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__));PL=os.path.abspath(os.path.join(H,'../..'))
A=PL+'/kuro_assets/';SY=PL+'/ksong2/sfx/'
TL=json.load(open(os.path.join(H,'../timeline.json')));TOT=TL['total']
def WT(i,w,n=0):
    s=TL['segments'][i-1];c=lambda z:z.strip('.,?!');return [x['s'] for x in s['words'] if c(x['w'])==w][n]
tp=WT(7,'눌렀어요')
fx=[]
for k in range(9):fx.append(('S10_phone_tap',k*.25,.05,.3))
fx+=[('S01_whoosh',2.35,.08,1.1),('S12_page_turn',4.05,.05,1.0),('S01_whoosh',6.3,.08,1.0),('S04_crt_on',6.5,.04,1.0),
     ('S01_whoosh',8.25,.06,.9),('S01_whoosh',9.85,.06,.9),('S11_notification',11.9,.05,1.0),
     ('S01_whoosh',12.8,.09,1.1),('S14_clock_tick',15.0,.06,TOT and 6.0),('S28_ui_pop',WT(6,'버튼'),.05,.6),
     ('S10_phone_tap',tp-.02,.12,.4),('S03_glitch',tp+.02,.07,.7),('thud',tp,.12,.9),('hum',tp+.6,.03,3.5),
     ('S01_whoosh',26.45,.09,1.2),('S29_paper_crumple',WT(9,'할'),.04,1.2),('subdrop',30.0,.07,1.5),
     ('S28_ui_pop',WT(12,'사냥도'),.06,.6),('S28_ui_pop',WT(12,'도박도'),.06,.6),('S28_ui_pop',WT(12,'수다도'),.06,.6),
     ('S01_whoosh',WT(13,'소음이')-.2,.08,1.1),('S10_phone_tap',43.55,.14,.4),('drone',43.7,.03,3.2),('S01_whoosh',46.8,.05,1.0)]
ins=[os.path.join(H,'../vo/vo.wav'),A+'music/M02_reflective_piano_ending.mp3']
for n,*_ in fx:ins.append(SY+n+'.wav' if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
# piano drops out at the phone-off (43.6) and returns softly for the question card
F.append(f"[1:a]{R},aloop=loop=-1:size=2880000,atrim=0:{TOT:.2f},volume=0.09,afade=t=in:st=2.4:d=1.5,volume='if(between(t,43.6,46.8),0.25,1)':eval=frame,afade=t=out:st={TOT-2.6:.2f}:d=2.6[m1]")
for i,(n,t,v,d) in enumerate(fx):
    fd=f",afade=t=in:d=0.15,afade=t=out:st={max(0,d-.4):.2f}:d=0.4" if d>=.8 else ""
    F.append(f"[{i+2}:a]{R},aloop=loop=-1:size=1440000,atrim=0:{d:.2f}{fd},volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={1+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
