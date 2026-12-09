import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))   # build/ep/mix
A=os.path.join(H,'../../pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
def WT(i,w):
    s=[x for x in TL['segments'] if x['id']==i][0];m=[x['s'] for x in s['words'] if w in x['w']];return m[0] if m else s['start']
TOT=TL['total']
MUSK,FXK=.4,.7  # BGM -8dB, SFX -3dB (배경음 너무 크다 피드백)
# music bed: (file, start, end, volume)
MUS=[('M01_investigative_explainer_90bpm',0,SG['p024']-1.0,.075),('M03_eerie_drone_horror',SG['p024']-1.75,SG['p031']+.4,.085),
     ('M06_cold_electronic_tech',SG['p031']-.6,SG['p084']-1.0,.07),('M05_twist_build_45s',SG['p084']-1.6,SG['p099']-1.0,.08),
     ('M04_retro_lofi_crt',SG['p099']-1.75,SG['p114']-1.0,.07),('M01_investigative_explainer_90bpm',SG['p114']-1.75,SG['p131']+.3,.07),
     ('M08_hopeful_ambient_closing',SG['p131']-.8,SG['p150']-1.0,.075),('M02_reflective_piano_ending',SG['p150']-1.75,TOT,.085)]
CH=['p009','p024','p048','p062','p074','p084','p099','p114','p139','p150']
CRT=['p017','p024','p031','a08','p045','p048','b06','p062','p074','p084','p099','p110','p114','p119','p127','p131','p135','p139','p150','p152','p153']
WHIP=['p004','p005','p036','k17','p080','p093','p113','p125','p147','p151']
fx=[('S04_crt_on',.05,.10),('S22_gavel',WT('p001','탄핵소추안을'),.09),('S17_crowd_murmur',SG['p004'],.07),('S33_ominous_drone',SG['p008']-.2,.09),('S33_ominous_drone',SG['p097']-.2,.07)]
fx+=[('S04_crt_on',SG[i]-.1,.07) for i in CRT if i not in CH]
fx+=[('S01_whoosh',SG[i]-.3,.13) for i in WHIP]
for i,w in [('p001','260쪽이'),('p003','12월'),('p009','2018년과'),('p021','한국언론진흥재단은,'),('a05','종이'),('a08','종이에는'),('p045','1979년,'),('b03','후보가'),('p060','다만'),('k02','표를'),('k18','미국에서'),('c10','이'),('p091','특히'),('p101','2017년'),('p103','2021년'),('p110','2023년,'),('p135','셰리프는'),('p136','같은'),('p138','다만')]:
    fx.append(('S12_page_turn',WT(i,w)-.15,.12))
for i,w in [('p011','2018년엔'),('p011','2023년엔'),('p013','61%,'),('p013','54%'),('p014','69%'),('p015','둘'),('p016','71%'),('p018','63%가'),('p019','43%였죠.'),('p020','48개국'),('p087','15%였습니다.'),('p089','21%였죠.'),('p109','여섯'),('p142','23개가,'),('a09','19점,'),('a09','25점.'),('a10','7점,'),('a10','1점.'),('k06','223명.'),('k06','107명.'),('k09','함정입니다.'),('k11','네'),('k12','여섯'),('k13','정답은,'),('k21','잘'),('k22','틀렸습니다.')]:
    fx.append(('S28_ui_pop',WT(i,w),.10))
fx+=[('S28_ui_pop',WT('p005','여섯은,')+k*.14,.08) for k in range(6)]
fx+=[('S11_notification',SG['p100'],.09),('S34_like_pop',WT('p104','67%쯤'),.10),('S34_like_pop',WT('p102','20%쯤'),.10),('S29_paper_crumple',WT('p129','음식'),.12),('S06_riser',WT('p095','세')-1.2,.06),('S05_crt_off',SG['p023']+2.0,.08)]
ins=[os.path.join(H,'../vo/vo_fx.wav')]
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=SG['p008']-.45,SG['p008']+.6
for k,(n,a,b,v) in enumerate(MUS):
    ins+=['LOOP',A+f'music/{n}.mp3'];d=b-a
    F.append(f"[{k+1}:a]{R},atrim=0:{d:.2f},asetpts=N/SR/TB,volume={v*MUSK},afade=t=in:d=1.0,afade=t=out:st={d-1.2:.2f}:d=1.2,adelay={int(a*1000)}|{int(a*1000)},volume='if(between(t,{q0:.2f},{q1:.2f}),0,1)':eval=frame[m{k}]")
nm=len(MUS)
for i,(n,t,v) in enumerate(fx):
    ins.append(A+f'sfx/{n}.mp3');d=3.3
    F.append(f'[{nm+1+i}:a]{R},atrim=0:{d},afade=t=out:st={d-.7}:d=0.7,volume={v*FXK},adelay={int(max(t,0)*1000)}|{int(max(t,0)*1000)}[s{i}]')
F.append(''.join(f'[m{k}]' for k in range(nm))+''.join(f'[s{i}]' for i in range(len(fx)))+f'amix=inputs={nm+len(fx)}:normalize=0[bed]')
F.append('[bed][sc]sidechaincompress=threshold=0.02:ratio=10:attack=20:release=300[duck]')
F.append(f'[vo][duck]amix=inputs=2:normalize=0,apad,atrim=0:{TOT:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]')
args=[];it=iter(ins)
for x in it:
    if x=='LOOP':args+=['-stream_loop','-1','-i',next(it)]
    else:args+=['-i',x]
cmd=['ffmpeg','-y','-loglevel','error']+args+['-filter_complex',';'.join(F),'-map','[out]','-ar','48000',os.path.join(H,'mix.wav')]
subprocess.run(cmd,check=True);print('ok',len(fx),'sfx')
