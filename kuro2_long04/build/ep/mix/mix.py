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
     ('M05_twist_build_45s',SG['b01']-1.75,SG['c01']-1.0,.075),('M03_eerie_drone_horror',SG['c01']-1.75,SG['c12']-.8,.085),
     ('M06_cold_electronic_tech',SG['c12']-1.2,SG['c15']-.4,.065),('M04_retro_lofi_crt',SG['c15']-.6,SG['d13']-.8,.07),
     ('M01_investigative_explainer_90bpm',SG['d13']-1.2,SG['e01']-1.0,.07),('M08_hopeful_ambient_closing',SG['e01']-1.75,SG['z01']-.8,.075),
     ('M02_reflective_piano_ending',SG['z01']-1.2,TOT,.085)]
fx=[('S04_crt_on',.05,.10)]
fx+=[('S04_crt_on',SG[i]-1.95,.08) for i in ['a01','b01','c01','e01']]
fx+=[('S01_whoosh',t-.15,.12) for t in [SG['h03'],SG['h06'],SG['a13'],SG['a20'],SG['c03'],SG['c12'],SG['d01'],SG['e04'],SG['e08'],SG['z05']]]
# data cards, hand-made newspaper, note page, falling loan flyers
NEWS=[SG['a18'],SG['c14'],WT('e02','KDI는')-.1,SG['z03']+1.2,WT('z03','이것')]+[SG['c08']+d for d in (0,.25,.5)]
fx+=[('S12_page_turn',max(0,t-.1),.13) for t in NEWS]
for i,w in [('h01','1,216억'),('h02','절반이'),('h03','97만'),('h05','80만'),('a03','576조'),('a04','57원은'),('a05','31원은'),('a06','7원입니다.'),('a07','5원은,'),('a09','77%는'),('a10','14%는'),('a11','5조'),
            ('a16','29만'),('a17','9만'),('b04','5.41명,'),('b04','4.85명입니다.'),('b05','1.86명입니다.'),('b07','65%가'),('b07','17%뿐이었죠.'),('b08','21만'),('b09','10만'),('c02','100만'),('c03','15곳이'),
            ('c04','장사가'),('c07','8,531만'),('c10','1,698만'),('c11','0.53%인데,'),('c11','4.2%.'),('c13','0.4%포인트'),('d02','2,538억'),('d09','372만'),('d10','여섯'),('e02','0.6%포인트'),('e06','2027년'),('z02','쌓여'),('z02','일자리로는'),('z02','2년이')]:
    fx.append(('S28_ui_pop',WT(i,w),.10))
fx+=[('S02_boom_impact',WT('h03','97만')-.05,.06),('S02_boom_impact',WT('b09','절반으로요.'),.07),('S02_boom_impact',WT('c09','1,097조')-.05,.08),
     ('S21_cash_register',WT('a03','576조')+.3,.08),('S21_cash_register',WT('c06','1,286만'),.08),('S29_paper_crumple',WT('c06','정리하고,'),.08),
     ('S33_ominous_drone',SG['c09']-.2,.07),('S17_crowd_murmur',SG['d03']-.1,.08),('S17_crowd_murmur',SG['d03']+2.4,.09),('S17_crowd_murmur',SG['a19'],.05),
     ('S02_boom_impact',SG['d04']+1.6,.07),('S02_boom_impact',SG['d05']-.1,.06),('S22_gavel',WT('d12','양극화라고'),.06),('S06_riser',SG['e01']-3.2,.05),
     ('S06_riser',WT('e05','2년쯤')-2.2,.05),('S14_clock_tick',SG['e08'],.10),('S14_clock_tick',WT('e04','시간입니다.')-.1,.08),('S05_crt_off',WT('c15','처음이')-.1,.08),('S05_crt_off',TL['voice_end']+.5 if 'voice_end' in TL else TOT-9.5,.07)]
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
