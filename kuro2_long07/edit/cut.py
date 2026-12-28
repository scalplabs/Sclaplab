"""처음부터 끝까지 이어 붙이기.  python cut.py <클립폴더> <출력.mp4> <글꼴폴더> [가로] [줄 범위 h01-a05]
대본 ../lines_v1.txt | 컷 컷.txt | 화면 글씨 글씨.txt | 자막 자막모양.txt  <- 각각 따로 고친다.
클립이 아직 없으면 still/ 의 정지 화면을 천천히 다가가며 대신 보여 준다."""
import re,sys,os,itertools,subprocess as sp
from concurrent.futures import ThreadPoolExecutor
S,OUT,FD=sys.argv[1:4]; W=int(sys.argv[4]) if len(sys.argv)>4 else 1280; H=W*9//16; RNG=sys.argv[5].split('-') if len(sys.argv)>5 else None
os.chdir(os.path.dirname(os.path.abspath(__file__))); FPS=24; RATE=3851/559.77; GAP=.28; T=S+'/seg'; os.makedirs(T,exist_ok=True)
read=lambda f:[l.rstrip('\n').split('|') for l in open(f,encoding='utf8') if l.strip() and l[0]!='#']
L=[(a,'|'.join(b)) for a,*b in read('../lines_v1.txt')]; CUT={a:b for a,b in read('컷.txt')}; LAB={}
for r in read('글씨.txt'): LAB.setdefault(r[0],[]).append(r[1:])
if RNG: i=[a for a,_ in L]; L=L[i.index(RNG[0]):i.index(RNG[1])+1]
n_=lambda s:len(re.sub(r'[\s,.?!]','',s)); BLACK={'h08','c25','e14'}   # 뒤에 검정 0.3초
def frames(p): return int(sp.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(','))
t=0; seg=[]; line={}
for a,s in L:   # 줄마다 시작과 길이(프레임)
    n=round((n_(s)/RATE+GAP)*FPS); line[a]=(t,n); parts=[]
    for p in CUT[a].split(','): q=p.split('*'); parts.append((q[0],float(q[1]) if len(q)>1 else 1))
    tot=sum(w for _,w in parts); u=t
    for i,(p,w) in enumerate(parts):
        e=t+n if i==len(parts)-1 else u+round(n*w/tot)
        if p.endswith('+'): seg[-1][2]+=e-u
        else: seg.append([p.split('@')[0],u,e-u,a])
        u=e
    t+=n
    if a in BLACK: seg.append([None,t,8,a]); t+=8
print('길이 %d:%02d, 컷 %d개'%(t//FPS//60,t//FPS%60,len(seg)))
def make(k):
    i,(s,u,n,a)=k; o=f'{T}/{i:03d}.mp4'; enc=['-frames:v',str(n),'-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-threads','1',o]; b=['ffmpeg','-nostdin','-loglevel','error','-y']; note=''
    if s is None: sp.run(b+['-f','lavfi','-i',f'color=black:s={W}x{H}:r={FPS}']+enc,check=True); return ''
    c=f'{S}/{s}.mp4'; g=f'{S}/still/{s}_0085.png'
    if os.path.exists(c):   # 길이가 안 맞으면 0.7배까지만 늦추고, 모자란 만큼 끝 화면에 머문다
        m=frames(c); r=min(1/.7,max(1/1.6,n/m)); left=n-m*r
        if left>FPS: note=f'{a} {s} 끝에서 {left/FPS:.1f}초 머묾'
        sp.run(b+['-i',c,'-vf',f'setpts={r:.4f}*PTS,fps={FPS},scale={W}:{H}:flags=lanczos,tpad=stop_mode=clone:stop=-1,setsar=1']+enc,check=True)
    elif os.path.exists(g):
        z=f"zoompan=z='1+0.05*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={n}:s={W}x{H}:fps={FPS}"; note=f'{a} {s} 정지 화면'
        sp.run(b+['-i',g,'-vf',f'scale={W*2}:-1:flags=lanczos,{z},setsar=1']+enc,check=True)
    else: note=f'{a} {s} 없음'; sp.run(b+['-f','lavfi','-i',f'color=0x202020:s={W}x{H}:r={FPS}']+enc,check=True)
    return note
with ThreadPoolExecutor(4) as p: notes=[x for x in p.map(make,enumerate(seg)) if x]
print('\n'.join(notes))
# 자막과 화면 글씨 (ASS). 좌표는 1920x1080 기준
def tc(f): s=f/FPS; return f'{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}'
A=['[Script Info]','ScriptType: v4.00+','PlayResX: 1920','PlayResY: 1080','WrapStyle: 2','ScaledBorderAndShadow: yes','','[V4+ Styles]','Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding']+[l.rstrip('\n') for l in open('자막모양.txt',encoding='utf8') if l.startswith('Style:')]+['','[Events]','Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
def chunks(s):   # 한 화면 17자 안팎. 쉼표와 마침표에서 우선 끊고, 긴 구절은 고르게 나눈다. 숫자와 단위는 안 떨어뜨린다
    out=[]; size=lambda c:sum(map(len,c))
    for ph in re.findall(r'(?:[^,.?!]|(?<=\d)[,.](?=\d))+[,.?!]*',s):
        w=ph.split()
        if not w: continue
        k=max(1,-(-size(w)//17)); best=None
        for cut in itertools.combinations(range(1,len(w)),min(k-1,len(w)-1)):
            c=[w[x:y] for x,y in zip((0,)+cut,cut+(len(w),))]; cost=sum(size(x)**2 for x in c)+sum(400 for x in c[:-1] if re.search(r'^\d[\d,.]*[조억만천]*$|^(한|두|세|열|안|못|그|이|몇)$',x[-1]))
            if best is None or cost<best[0]: best=(cost,c)
        out+=best[1]
    m=[]
    for c in out:   # 짧은 토막은 앞과 합친다
        if m and (size(m[-1])+size(c)<=18) and not re.search(r'[.?!]$',m[-1][-1]): m[-1]=m[-1]+c
        else: m.append(c)
    return m
for a,s in L:
    t0,n=line[a]; k=(n-GAP*FPS)/max(1,n_(s)); c=0; C=chunks(s); st=[]
    for ch in C: st.append((c,ch)); c+=sum(n_(w) for w in ch)
    for i,(c0,ch) in enumerate(st):
        b=t0+c0*k; e=t0+st[i+1][0]*k if i+1<len(st) else t0+n; x=[]; q=c0
        for w in ch: ms=int((q-c0)*k/FPS*1000); x.append('{\\alpha&HFF&\\blur5\\t(%d,%d,\\alpha&H00&\\blur1.2)}%s'%(ms,ms+130,re.sub(r'(?<!\d)[,.]$|[,.]$','',w))); q+=n_(w)
        A.append(f'Dialogue: 1,{tc(b)},{tc(e)},Sub,,0,0,0,,'+'{\\an5\\pos(960,930)}'+'\\h\\h'.join(x))
    for r in LAB.get(a,[]):   # 값|작은 글씨|x,y(가리키는 점)|방향(위·오른쪽 위 = 글씨가 놓이는 쪽)|나오는 때(0~1)[-끝]
        val,sub,pt,off,wh=(r+['']*5)[:5]; x,y=map(float,pt.split(',')); dx,dy=map(float,off.split(',')); w0,_,w1=(wh or '0.35').partition('-'); b=t0+float(w0)*n; e=t0+float(w1 or 1)*n; X,Y=x+dx,y+dy; al=4 if dx>=0 else 6; sg=1 if dx>=0 else -1
        A.append(f'Dialogue: 2,{tc(b)},{tc(e)},Line,,0,0,0,,'+'{\\an7\\pos(0,0)\\p1\\alpha&HFF&\\t(0,160,\\alpha&H10&)}'+f'm {x-1.5:.0f} {y:.0f} l {X-1.5:.0f} {Y:.0f} l {X+sg*46:.0f} {Y:.0f} l {X+sg*46:.0f} {Y+3:.0f} l {X+1.5:.0f} {Y+3:.0f} l {x+1.5:.0f} {y:.0f}')
        A.append(f'Dialogue: 2,{tc(b)},{tc(e)},Line,,0,0,0,,'+'{\\an7\\pos(0,0)\\p1\\alpha&HFF&\\t(0,160,\\alpha&H10&)}'+f'm {x-7:.0f} {y:.0f} b {x-7:.0f} {y-9:.0f} {x+7:.0f} {y-9:.0f} {x+7:.0f} {y:.0f} b {x+7:.0f} {y+9:.0f} {x-7:.0f} {y+9:.0f} {x-7:.0f} {y:.0f}')
        for txt,yy,st,fs in ((val,Y-8,'Val',16),(sub,Y+58,'Src',12)):   # 글씨 뒤의 부드러운 그늘
            if txt: A.append(f'Dialogue: 2,{tc(b)},{tc(e)},{st},,0,0,0,,'+f'{{\\an{al}\\pos({X+sg*62:.0f},{yy:.0f})\\1a&HFF&\\shad0\\bord{fs}\\blur{fs}\\3a&HFF&\\t(120,400,\\3a&H58&)}}{txt}')
        ms=120; A.append(f'Dialogue: 3,{tc(b)},{tc(e)},Val,,0,0,0,,'+f'{{\\an{al}\\move({X+sg*40:.0f},{Y-8:.0f},{X+sg*62:.0f},{Y-8:.0f},{ms},{ms+260})\\alpha&HFF&\\blur6\\t({ms},{ms+260},\\alpha&H00&\\blur1.2)}}{val}')
        if sub: A.append(f'Dialogue: 3,{tc(b)},{tc(e)},Src,,0,0,0,,'+f'{{\\an{al}\\pos({X+sg*64:.0f},{Y+58:.0f})\\alpha&HFF&\\t(300,560,\\alpha&H00&)}}{sub}')
open(T+'/글자.ass','w',encoding='utf8').write('\n'.join(A)+'\n'); open(T+'/list.txt','w').write(''.join(f"file '{i:03d}.mp4'\n" for i in range(len(seg))))
sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',T+'/list.txt','-vf',f"ass={T}/글자.ass:fontsdir={FD}",'-c:v','libx264','-preset','fast','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',OUT],check=True); print(OUT,os.path.getsize(OUT)//2**20,'MB')
