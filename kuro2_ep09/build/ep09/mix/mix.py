import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total'];SW=SG['p12']-.1
T_B1=SG['p02']-.1;T_B2=SG['p04']-.1;T_B3=SG['p07']-.1;T_K=SG['p08']-.1;T_B4=SG['p10']-.1;T_END=WT('p13','볼까요?')+.45
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G02_girard_bgm_v2.mp3',A+'music/M02_reflective_piano_ending.mp3']
# (name, time, vol, dur)
fx=[('S10_phone_tap',WT('p01','걸까요?')-.2,.14,1),('S10_phone_tap',WT('p02','검색창에'),.1,1),
    ('S28_ui_pop',WT('p03','바뀌었나,'),.1,1),('S28_ui_pop',WT('p03','새'),.1,1),('S28_ui_pop',WT('p03','부계정으로'),.1,1),
    ('heartbeat',T_B2,.13,2.6),('like_pop',SG['p06']-.03,.2,1.5),('sub_drop',SG['p06']+.05,.11,2),('heartbeat',T_B3,.18,2.6),
    ('S04_crt_on',T_K-.05,.08,1.5),('footsteps',WT('p09','발소리가')-.4,.22,2.8),('S04_crt_on',T_B4-.05,.08,1.5),
    ('S10_phone_tap',WT('p13','지워')-.05,.14,1),('S04_crt_on',T_END-.05,.08,1.5)]
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SG['p05']+1.6,SG['p06']-.05
F.append(f"[1:a]{R},atrim=0:{SW+1:.2f},volume=0.075,volume='if(between(t,{q0:.2f},{q1:.2f}),0.15,1)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={SW:.2f}:d=0.9[m1]")
F.append(f"[2:a]{R},volume=0.09,afade=t=in:d=0.6,adelay={int(SW*1000)}|{int(SW*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,d) in enumerate(fx):
    F.append(f"[{i+3}:a]{R},atrim=0:{d},afade=t=out:st={max(0,d-.6)}:d=0.6,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
