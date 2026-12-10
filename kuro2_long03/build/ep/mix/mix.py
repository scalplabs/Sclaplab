import json,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))   # build/ep/mix
A=os.path.join(H,'../../pipeline/kuro_assets/')
TL=json.load(open(os.path.join(H,'../vo/timeline.json')));SG={s['id']:s['start'] for s in TL['segments']}
def WT(i,w):
    s=[x for x in TL['segments'] if x['id']==i][0];m=[x['s'] for x in s['words'] if w in x['w']];return m[0] if m else s['start']
TOT=TL['total']
MUSK,FXK=.4,.7  # BGM -8dB, SFX -3dB (배경음 너무 크다 피드백)
# music bed: (file, start, end, volume)
MUS=[('M06_cold_electronic_tech',0,SG['a01']-1.0,.07),('M01_investigative_explainer_90bpm',SG['a01']-1.75,SG['b01']-1.0,.07),
     ('M03_eerie_drone_horror',SG['b01']-1.75,SG['b10']-1.0,.085),('M05_twist_build_45s',SG['b10']-1.6,SG['b23']-1.0,.075),
     ('M04_retro_lofi_crt',SG['b23']-1.75,SG['b35']-1.0,.07),('M03_eerie_drone_horror',SG['b35']-1.6,SG['b41']-.6,.075),
     ('M01_investigative_explainer_90bpm',SG['b41']-1.2,SG['c01']-1.0,.07),('M06_cold_electronic_tech',SG['c01']-1.75,SG['c14']-1.0,.07),
     ('M05_twist_build_45s',SG['c14']-1.6,SG['c20']-1.0,.075),('M08_hopeful_ambient_closing',SG['c20']-1.6,SG['z05']-1.0,.075),
     ('M02_reflective_piano_ending',SG['z05']-1.75,TOT,.085)]
CH=['a01','b01','c01','z01']
fx=[('S04_crt_on',.05,.10)]
fx+=[('S04_crt_on',SG[i]-1.95,.08) for i in CH]
fx+=[('S01_whoosh',SG[i]-.3,.13) for i in ['h04','a08','a12','a25','b15','b16','b23','b35','b41','c02','c14','c20','z05']]
for i,w in [('a02','경총,'),('a08','미국에는,'),('a10','스탠퍼드'),('b10','경제사학자'),('b16','1964년,'),('b17','노벨상'),('c02','스탠퍼드와')]:
    fx.append(('S12_page_turn',WT(i,w)-.15,.12))
for i,w in [('h02','네'),('a04','44%,'),('a04','38%였습니다.'),('a05','절반이었습니다.'),('a19','11%'),('a20','10%'),('b11','50년'),('b18','3%대까지'),('b26','50만'),('b26','55만'),
            ('b31','2백'),('b31','182명.'),('b36','2천만'),('b40','3백만'),('c08','14%'),('c10','34%나'),('c11','거의'),('c13','두'),('c13','여섯')]:
    fx.append(('S28_ui_pop',WT(i,w),.10))
fx+=[('S17_crowd_murmur',SG['b05'],.07),('S02_boom_impact',WT('b05','부쉈습니다.'),.07),('S22_gavel',WT('b07','법을'),.09),
     ('S21_cash_register',WT('b24','돈을'),.09),('S21_cash_register',WT('b25','ATM이'),.07),('S33_ominous_drone',WT('a19','11%')-.3,.07),
     ('S33_ominous_drone',SG['b40']-.2,.07),('S11_notification',WT('c07','화면'),.09),('S06_riser',SG['c14']-1.2,.06),('S29_paper_crumple',WT('b18','사라지기는커녕,'),.10)]
ins=[os.path.join(H,'../vo/vo_fx.wav')]
F=[];R='aresample=48000,aformat=channel_layouts=stereo'
F.append(f'[0:a]{R},asplit=2[vo][sc]')
q0,q1=-9,-8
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
