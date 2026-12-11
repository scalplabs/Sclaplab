import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
A=os.environ.get('KA','/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
def WT(i,w):s=[x for x in TL['segments'] if x['id']==i][0];return [x['s'] for x in s['words'] if w in x['w']][0]
TOT=TL['total']
T_HAP=WT('p02','합격했어')-.12;T_TYP=WT('p03','축하해,')-.15;T_SEND=WT('p03','손가락은')+.05;T_TYP2=SG['p13']+.15;T_SEND2=WT('p13','볼까요?')-.1
T_L2=WT('p03','속은')-.1;T_C1=SG['p08']-.1;T_C2=SG['p09']-.1;T_S1=SG['p10']-.1;T_K2=SG['p13']-.1
ins=[os.path.join(H,'../vo/vo_fx.wav'),A+'music/G01_girard_bgm_v1.mp3',A+'music/M02_reflective_piano_ending.mp3']
# (name, time, vol, dur)
fx=[('S11_notification',T_HAP,.16,1.2),('S11_notification',T_HAP+.45,.07,1),('S11_notification',T_HAP+1.1,.06,1),
    ('typing',T_TYP,.13,T_SEND-.25-T_TYP+.05),('S28_ui_pop',T_SEND,.12,1),('S11_notification',T_SEND+.7,.05,1),
    ('heartbeat',T_L2,.12,2.6),('S01_whoosh',SG['p06']-.05,.06,1),('sub_drop',SG['p05']+2.2,.07,2),
    ('S04_crt_on',T_C1-.05,.07,1.5),('crackle',T_C1,.16,T_S1-T_C1+.4),('S17_crowd_murmur',T_C1+1,.03,6),
    ('S04_crt_on',T_S1-.05,.07,1.5),('clink',WT('p10','올라가면')-.1,.16,2.2),('clink',SG['p12']+.2,.07,2.2),
    ('typing',T_TYP2,.13,T_SEND2-.25-T_TYP2+.05),('S28_ui_pop',T_SEND2,.12,1),('S11_notification',T_SEND2+.75,.14,1.2)]
for n,*_ in fx:ins.append(os.path.join(H,'sfx',n+'.wav') if n.islower() else A+f'sfx/{n}.mp3')
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SG['p05']+2.5,SG['p06']-.05
F.append(f"[1:a]{R},atrim=0:{T_C1+1:.2f},volume=0.075,volume='if(between(t,{q0:.2f},{q1:.2f}),0.15,1)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={T_C1-.3:.2f}:d=1.1[m1]")
F.append(f"[2:a]{R},volume=0.085,afade=t=in:d=1.2,adelay={int(T_C1*1000)}|{int(T_C1*1000)},atrim=0:{TOT:.2f},afade=t=out:st={TOT-2.2:.2f}:d=2.2[m2]")
for i,(n,t,v,d) in enumerate(fx):
    F.append(f"[{i+3}:a]{R},atrim=0:{d:.2f},afade=t=out:st={max(0,d-.4):.2f}:d=0.4,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
F.append('[m1][m2]'+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={2+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
cmd=['ffmpeg','-y','-loglevel','error']+sum([['-i',x] for x in ins],[])+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok')
