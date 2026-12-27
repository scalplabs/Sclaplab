# first draft of edit/소리.json. Run by hand only: it overwrites edits.
import json,os
H=os.path.dirname(os.path.abspath(__file__));O=os.path.join(H,'../../../edit/소리.json')
L=[]
def c(i,w,f,v=1.0):L.append({'컷':i,'언제':w,'소리':f,'크기':v})
def many(i,w,f,n,step,v=1.0):
    import re
    if isinstance(w,str):m=re.match(r'^(.*?)([+-]\d+(?:\.\d+)?)?$',w)
    for k in range(n):c(i,f'{m[1]}{float(m[2] or 0)+k*step:+.2f}' if isinstance(w,str) else round(w+k*step,2),f,v)
for i in 'h01':pass
c('h01',.0,'S14_clock_tick',.5);c('h02',.0,'S14_clock_tick',.5);many('h02','1991년에도',"S12_page_turn",3,.75,.5)
c('h03','90엔입니다.-0.05','flap',1.6);c('h03','1.5배가','p4',.8);c('h04','버블','flaps',.7);c('h04','6만을-0.9','flaps',.9);c('h04','6만을','thud',1.2)
c('h06','467만','coins',.6);c('h06','487만','coins',.6);c('h07','4%','stamp',1);c('h08',.2,'S17_crowd_murmur',.8);c('h08','절반은','S33_ominous_drone',.6);c('h09','있었던+0.6','thud',.9)
c('a01',-.05,'S01_whoosh',.7);c('a01','플라자호텔입니다.','S17_crowd_murmur',.5);c('a02','합의하죠.-0.1','stamp',1);c('a03',.1,'buzz',.25);c('a04','127엔이-0.7','flaps',.9);c('a04','127엔이','creak',.5)
c('a05','1달러를','coin',1);c('a05','절반으로','slide',.8);c('a06',.3,'horn',.55);c('a07','금리','lever',1.1);many('a08','5%였던',"lever",1,.5,.8);c('a08','2.5%까지-1.2','lever',.8);c('a08','2.5%까지-0.6','lever',.9);c('a08','2.5%까지','lever',1.1);c('a08','나라','S06_riser',.4)
c('a09',.1,'S01_whoosh',.7);c('a10','땅과','thud',1.1);c('a10','주식이었죠.','thud',1.1);c('a11','담보로','stamp',1.2)
for k,w in enumerate(['땅값이','담보가','빌릴','샀습니다.']):c('a12',w,f'p{k+1}',.8)
c('a13','한','thud',.8);c('a13','돌','thud',.9);c('a13','땅값이','thud',1.1);c('a14','네','S02_boom_impact',.8);many('a14','1985년부터','switch',4,.45,.7);c('a15','캘리포니아를','creak',.6);c('a16','1만','flaps',.7);c('a16','3만-0.9','flaps',1);c('a16','3만','S17_crowd_murmur',1);c('a16','세','applause',.6)
c('a17',.0,'rain',.6);c('a17','만','S17_crowd_murmur',.6);c('a18','땅값은,','S06_riser',.4)
c('b02','거꾸로','lever',1);c('b03','1년','lever',.8);c('b03','2.5%에서','lever',.9);c('b03','6%로요.','lever',1.3);c('b04','막습니다.','thud',1.4)
for k,w in enumerate(['땅값이','담보가','담보가+1.0','땅을']):c('b05',w,f'p{4-k}',.8)
many('b06','39%가-0.8','flap',5,.17,1);c('b06','39%가','thud',1.2);c('b07',.3,'wind',.8);c('b07','83%','thud',.8);c('b08','빚이었죠.','S02_boom_impact',.8);c('b09','땅값은','thud',.5);c('b09','해마다','thud',.5);c('b10','버티게','creak',.8);c('b11','구멍이','S29_paper_crumple',.7);c('b12','좀비','buzz',.6)
c('b13','못','creak',.9);c('b14','야마이치입니다.','S01_whoosh',.5);c('b15','숨겨','S12_page_turn',.9);c('b15','2,648억','S21_cash_register',.7);c('b16',.1,'shutter',.7);c('b16','발표하던','shutter',.6)
c('b17','무너졌습니다.-0.4','switch',1.4);c('b17','무너졌습니다.','switch',1.4);c('b18','100조-0.3','S29_paper_crumple',.9)
c('c01',.1,'p1',.8);c('c02','467만','coin',.8);many('c03','2024년입니다.-0.8','p1',1,.2,.6);c('c03','2024년입니다.','p6',.9);c('c05','쌓았습니다.','lever',1);c('c05','안','switch',1.2);c('c06','싼','flap',1.3);c('c07','못','lever',.7);c('c07','또','lever',.6);c('c08',.1,'S14_clock_tick',.35);c('c09','2016년에야','creak',.6);c('c09','10엔을','flap',1.6)
c('c10',.2,'wind',.8);c('c11','10엔' if 0 else '값을','coin',.8);many('c12',.2,'steps',1,1,.7);c('c13','졸업한','applause',.7);c('c13','취업','wind',.9);c('c14','안','creak',.6);c('c15','한','slide',.6);c('c16','놓치면,','stamp',1);c('c17','시작했고,','steps',.6);c('c18',.1,'wind',.7);c('c18','1,689만','thud',.9);c('c20','계산서는','S12_page_turn',1);c('c21','비정규직은,','slide',.6);c('c21','세','p2',.7);c('c22','0으로','lever',.6);c('c22','0보다','lever',.6);c('c23',.1,'wind',.8);c('c24','7,054까지-0.7','flaps',.9);c('c24','7,054까지','buzz',.6);c('c25','30년이라고','p1',1)
c('d01','달라졌습니다.','switch',1.4);c('d02','기록을','S02_boom_impact',.7);c('d02','기록을+0.1','applause',.6);c('d03','7만','wind',.6);c('d03','7만','flaps',.6)
for k in range(5):c('d04',f'평균+{k*.22:.2f}',f'p{k+1}',.5)
c('d05',.2,'S17_crowd_murmur',1.1);c('d05','3,826만','flaps',.7);c('d06','완벽한','applause',1);c('d07','없어졌다는','S33_ominous_drone',.7);c('d08',.1,'switch',1.6)
for i,w in [('d09','엔화입니다.'),('d14','누가'),('d17','회사가')]:c(i,w,'creak',.6);
c('d10','161엔입니다.-0.7','flaps',.9);c('d10','161엔입니다.','coin',.9);c('d11','엔화로','coins',.9);many('d12','장바구니가','flap',3,.16,1.3);c('d13','80엔,','flap',1.5);c('d13','90엔이','flap',1.6);c('d15','35%는,','slide',.9);c('d15','17%죠.','slide',.9);c('d16',.2,'S17_crowd_murmur',.6);c('d16','남의','thud',.6);c('d18','655조','S21_cash_register',.7);c('d18','655조','coins',.6);c('d19','줄었습니다.','S12_page_turn',.7)
for k in range(5):c('d21',f'10월까지,+{k*.18:.2f}',f'p{k+1}',.55)
c('d22',.2,'S17_crowd_murmur',1.3);c('d22','5%를','stamp',.9);c('d23','움직이기-0.3','creak',.7);c('d23','움직이기','lever',1.1);c('d24',.2,'creak',.4);c('d25','예순다섯이','creak',.5);many('d26','471곳.-0.8','switch',6,.28,1)
c('g01',.1,'birds',.5);c('g01','하루를','bell',.45);c('g02',.05,'chime',.8);many('g03','28.6%를-1.6','switch',7,.22,.7);c('g03','28.6%를','stamp',.8);c('g04',.4,'beep',.6);c('g04','닫혀','flap',1.4);c('g04','덜','beep',.5);c('g05','8%에서','slide',.7);c('g05','1%로','stamp',1.1);c('g05','2027년','slide',.5);c('g05','2년','slide',.5);c('g06',.05,'S17_crowd_murmur',.9);many('g07','열여섯-1.4','switch',8,.21,.8);c('g07','첫','slide',.8);c('g08','올리는','coins',1);c('g08','중장년','coin',.7);c('g10','밀렸고,-0.1','stamp',1.1);c('g10','밀리는-0.1','stamp',1.1);many('g11',.15,'switch',6,.16,.9);c('g12','173편','slide',.8);many('g12','여섯-0.2','switch',6,.25,1.1);c('g13',.1,'wind',.5);c('g14','도쿄-0.3','S01_whoosh',.6)
for k in range(4):c('g15',f'태어나는+{.3+k*.35:.2f}',f'p{3+k%3}',.45)
c('g17',.1,'chime',.8);c('g18','편의점에서도,','p3',.7);c('g18','공장에서도,','p4',.7);c('g18','요양원에서도,','p6',.7);c('g19','갈라졌습니다.','S02_boom_impact',.9);c('g19','갈라졌습니다.','tension',.7);c('g20',.05,'thud',.9);c('g20','도쿄와','thud',.9);c('g20','신입과','thud',.9);c('g21',.2,'wind',.8)
c('e01',.1,'wind',.8);c('e01',.4,'tension',.6);c('e02','1.5%로','lever',1.3);c('e03','물가를','creak',.7);c('e03','엔화가','creak',.7);c('e04','두','thud',1);c('e04','두+0.22','thud',1);c('e05','35년','flaps',.9);c('e05','0.25%포인트','lever',1.1);c('e05','4,900엔쯤','coins',1.1);c('e06','34조-1.4','S29_paper_crumple',.8);c('e06','34조','thud',1);many('e07','150조-1.4','thud',4,.36,.5);many('e07','39조','thud',4,.26,.8);c('e08','안','creak',.9);c('e08','빚진-0.9','creak',.9);c('e09','계산서가,-0.4','S12_page_turn',.9)
c('z01','5년','S06_riser',.3);c('z01','5년','S02_boom_impact',.8);c('z02',.1,'S14_clock_tick',.6);c('z03','돌아왔고,','thud',.9);c('z03','돌아왔습니다.','thud',.9);c('z05','사람이-0.4','slide',.5);c('z06','90엔입니다.','flap',1.7);c('z06','90엔입니다.+0.6','drip',.8);c('z07','살아났다고','applause',.3);c('z07',.8,'drip',.6);c('z08','말할까요?+0.75','S21_cash_register',.8)
M=[('M06_cold_electronic_tech','h01',0,'h09',.0,1),('M04_retro_lofi_crt','a01',-.6,'b01',-.05,1),('M05_twist_build_45s','b02',-.1,'b08',-.5,1),('M03_eerie_drone_horror','b08',-.8,'b16','저희가-0.2',1.2),
('M03_eerie_drone_horror','b17',.0,'c01',-.2,1.1),('M02_reflective_piano_ending','c01',-.3,'c12',-.5,1),('M06_cold_electronic_tech','c12',-.7,'c25',2.6,.95),('M08_hopeful_ambient_closing','d01',-.2,'d08',-.2,1.1),('M06_cold_electronic_tech','d09',-.2,'d24',-.3,1),('M02_reflective_piano_ending','d24',-.5,'d27','지금은-0.1',.9),
('M01_investigative_explainer_90bpm','g01',-.4,'g16',-.1,1),('M08_hopeful_ambient_closing','g17',-.1,'g19',-.2,1),('M03_eerie_drone_horror','g19',-.3,'e01',-.2,1.1),('M05_twist_build_45s','e01',-.3,'z01',-.2,1),('M02_reflective_piano_ending','z01',-.5,'z08','말할까요?+0.3',1.15)]
o={'설명':'언제 = 컷 시작부터 초, 또는 "단어+초". 크기 1이 기본. 목소리는 edit/목소리/컷이름.wav',
 '전체크기':{'목소리':1.0,'배경음악':1.0,'효과음':1.0},'배경음악':[dict(zip(['파일','시작컷','시작','끝컷','끝','크기'],m)) for m in M],'효과음':L}
s=json.dumps(o,ensure_ascii=False,indent=1);import re;s=re.sub(r'\{\n\s+("(?:컷|파일)"[^{}]*?)\n\s+\}',lambda m:'{'+re.sub(r'\n\s+',' ',m.group(1))+'}',s);open(O,'w').write(s);print(len(L),len(M))
