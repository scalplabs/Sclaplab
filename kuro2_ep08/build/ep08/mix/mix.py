import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA',os.path.join(H,'../../../../kuro2_ep06/build/pipeline/kuro_assets/'))
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total'];SW=SG['p12']-.1
T_ST=SG['p04']-.1;T_CUT=SG['p06']-.1;T_TR=SG['p08']-.1;T_RM=SG['p10']-.1;T_RC=SG['p11']-.1;T_ST2=SG['p13']-.1
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G02_girard_bgm_v2.mp3',A+'music/M02_reflective_piano_ending.mp3']
# (name, time, vol, reverse)
fx=[('S28_ui_pop',.3,.12,0),('S29_paper_crumple',WT('p01','개쌉소리입니다.'),.14,0),
    ('S01_whoosh',WT('p02','성공')-.3,.1,0),('S28_ui_pop',WT('p03','새벽'),.1,0),('S28_ui_pop',WT('p03','스물다섯에'),.1,0),('S28_ui_pop',WT('p03','하면'),.12,0),
    ('S04_crt_on',T_ST-.05,.09,0),('S28_ui_pop',T_ST+.15,.12,0),
    ('S12_page_turn',WT('p05','패배자라고요.')-.05,.13,0),('S12_page_turn',WT('p05','패배자라고요.')+.13,.1,0),('S12_page_turn',WT('p05','패배자라고요.')+.31,.1,0),
    ('S14_clock_tick',SG['p05']+2.0,.22,0),
    ('S01_whoosh',WT('p06','잘라')-.2,.16,1),('S28_ui_pop',WT('p07','부모의'),.1,0),('S28_ui_pop',WT('p07','건강,'),.1,0),('S28_ui_pop',WT('p07','시간.'),.1,0),
    ('S01_whoosh',T_TR-.2,.15,0)]+[('S29_paper_crumple',WT('p09',w),.08,0) for w in ['노력할','힘조차,','어느','운이었습니다.']]+[
    ('S04_crt_on',T_RM-.05,.08,0),('S12_page_turn',T_RC,.14,0),('S14_clock_tick',WT('p11','노력으로'),.18,0),
    ('S12_page_turn',SW,.15,0),('S29_paper_crumple',WT('p12',"'나는"),.09,0),
    ('S04_crt_on',T_ST2-.05,.08,0),('S29_paper_crumple',WT('p13','붙인')+.1,.14,0)]
for n,*_ in fx:ins.append(A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SG['p05']+1.95,SG['p06']-.05
F.append(f"[1:a]{R},atrim=0:{SW+1:.2f},volume=0.075,volume='if(between(t,{q0:.2f},{q1:.2f}),0.15,1)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={SW:.2f}:d=0.9[m1]")
F.append(f"[2:a]{R},volume=0.09,afade=t=in:d=0.6,adelay={int(SW*1000)}|{int(SW*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,rv) in enumerate(fx):
    d=2.6
    F.append(f"[{i+3}:a]{R},atrim=0:{d}{',areverse' if rv else ''},afade=t={'in' if rv else 'out'}:st={0 if rv else d-.7}:d=0.7,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
