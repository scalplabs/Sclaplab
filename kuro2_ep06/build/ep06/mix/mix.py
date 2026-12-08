import json,subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__))   # build/ep06/mix
A=os.path.join(H,'../../pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total'];SW=SG['p12']-.1
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G02_girard_bgm_v2.mp3',A+'music/M02_reflective_piano_ending.mp3']
fx=[('S01_whoosh',SG['p04']-.25,.16),('S01_whoosh',SG['p08']-.25,.16),('S01_whoosh',SG['p15']-.25,.14),
    ('S04_crt_on',SG['p02']-.1,.10),('S04_crt_on',SG['p06']-.1,.08),('S04_crt_on',SG['p10']-.1,.10),('S04_crt_on',SG['p16']-.12,.08),
    ('S28_ui_pop',.3,.12),('S28_ui_pop',WT('p01','97시간'),.16),('S12_page_turn',WT('p02','아무것도'),.14),('S12_page_turn',SG['p12']-.1,.16),
    ('S29_paper_crumple',WT('p05','아니었습니다.')-.2,.10),('S14_clock_tick',WT('p08','"시간은'),.20),('S21_cash_register',WT('p09','노는'),.10),
    ('S14_clock_tick',WT('p17','진짜'),.22)]
fx+=[('S28_ui_pop',WT('p14','여덟은,')+i*.16,.10) for i in range(8)]
for n,_,_ in fx:ins.append(A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SG['p03']-.45,SG['p03']
F.append(f"[1:a]{R},atrim=0:{SW+1:.2f},volume=0.075,volume='if(between(t,{q0:.2f},{q1+.6:.2f}),0,1)':eval=frame,afade=t=in:d=0.4,afade=t=out:st={SW:.2f}:d=1.0[m1]")
F.append(f"[2:a]{R},volume=0.085,afade=t=in:d=0.8,adelay={int(SW*1000)}|{int(SW*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v) in enumerate(fx):
    d=3.3 if n!='S19_night_room_tone' else 3.2
    F.append(f'[{i+3}:a]{R},atrim=0:{d},afade=t=out:st={d-.7}:d=0.7,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]')
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
