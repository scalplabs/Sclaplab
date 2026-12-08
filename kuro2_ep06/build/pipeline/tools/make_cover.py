"""KURO thumbnail: photo washed out with a white/grey haze (lifted, low-contrast), dot letters on top."""
import numpy as np, sys
REDLOGO=0; LOGO_DY=0
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
import os
SC=2; W,H=int(os.environ.get('TW','1080'))*SC,int(os.environ.get('TH','1350'))*SC
BY=int(os.environ.get('BY','0'))*SC; BH=int(os.environ.get('BH','1350'))*SC
LINES=os.environ.get('LINES','당신의,욕망은,누구의,것인가').split(','); GREEN=int(os.environ.get('GREEN','2'))
font=ImageFont.truetype(S+'px/Pretendard-Black.otf',400*SC)
mask=Image.new('L',(W,H),0); top=BY+40*SC; lh=(BH-80*SC)//len(LINES)
WTS=[float(x) for x in os.environ.get('LSCALE',','.join(['1']*len(LINES))).split(',')]
LHS=[int((BH-80*SC)*w/sum(WTS)) for w in WTS]; Y0=[top+sum(LHS[:i]) for i in range(len(LINES))]
def lineof(y):
    for i in range(len(LINES)):
        if Y0[i]<=y<Y0[i]+LHS[i]: return i
    return -1
for i,t in enumerate(LINES):
    bb=font.getbbox(t); im=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]),0)
    ImageDraw.Draw(im).text((-bb[0],-bb[1]),t,font=font,fill=255)
    if os.environ.get('KEEPASPECT'):
        bw,bh=W-60*SC,LHS[i]-6*SC; k=min(bw/im.width,bh/im.height*1.15); nw,nh=int(min(bw,im.width*k)),int(min(bh,im.height*k/1.15*1.0+0)); nh=min(bh,int(im.height*min(bw/im.width,bh/im.height*1.15)));
        mask.paste(im.resize((nw,nh),Image.LANCZOS),((W-nw)//2,Y0[i]+(bh-nh)//2))
    else: mask.paste(im.resize((W-60*SC,lh-6*SC),Image.LANCZOS),(30*SC,top+i*lh))
f=Image.open(S+os.environ.get('PHOTO','px/g/faces.jpg')).convert('L'); sc=max(H/f.height,W/f.width); f=f.resize((int(f.width*sc),int(f.height*sc)),Image.LANCZOS)
cx=int(f.width*float(os.environ.get('CX','0.525'))); cy=int(f.height*float(os.environ.get('CY','0.5'))); cy=min(max(cy,H//2),f.height-H//2); cx=min(max(cx,W//2),f.width-W//2); base=f.crop((cx-W//2,cy-H//2,cx+W//2,cy+H//2)).filter(ImageFilter.GaussianBlur(2*SC))
base=ImageOps.autocontrast(base,cutoff=1)
m=np.asarray(mask,np.float32)/255
def make(name,haze,lift,dot,green):
    b=np.asarray(base,np.float32)/255
    b=lift+(1-lift)*b                       # lift the blacks -> grey
    b=b*(1-haze)+haze                       # white haze over everything
    b=b*float(os.environ.get('DARK','1'))
    bg=Image.fromarray((np.stack([b,b,b*0.985],-1)*255).clip(0,255).astype(np.uint8))
    if REDLOGO:   # big red KURO logo stamped on the photo, behind the dot letters
        lg=Image.open(S+'px/logo_white.png').convert('RGBA'); k=REDLOGO*SC/max(lg.size); lg=lg.resize((int(lg.width*k),int(lg.height*k)),Image.LANCZOS)
        LA=float(os.environ.get('LOGOA','0.55')); al=lg.getchannel('A').point(lambda v:int(v*LA)); red=Image.new('RGBA',lg.size,tuple(int(x) for x in os.environ.get('LOGORGB','226,35,38').split(','))+(255,)); red.putalpha(al)
        bg=bg.convert('RGBA'); bg.alpha_composite(red,((W-lg.width)//2,BY+(BH-lg.height)//2+LOGO_DY*SC)); bg=bg.convert('RGB')
    sh=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10*SC))   # dark halo behind letters
    bga=np.asarray(bg,np.float32)*(1-0.55*np.asarray(sh,np.float32)[...,None]/255); bg=Image.fromarray(bga.clip(0,255).astype(np.uint8))
    out=bg.copy(); d=ImageDraw.Draw(out); step=10*SC; r=step*0.49
    for y in range(step//2,H,step):
        for x in range(step//2,W,step):
            if m[y,x]<0.5: continue
            d.ellipse((x-r,y-r,x+r,y+r),fill=green if lineof(y)==GREEN else dot)
    a=np.asarray(out,np.float32)+np.random.default_rng(1).normal(0,4,(H,W,1))   # light film grain
    out=Image.fromarray(a.clip(0,255).astype(np.uint8)).resize((W//SC,H//SC),Image.LANCZOS)
    os.makedirs(os.environ.get('OUT','out'),exist_ok=True); out.save(os.path.join(os.environ.get('OUT','out'),f'{name}.png')); return out
REDLOGO=int(os.environ.get('LS','530')); LOGO_DY=int(os.environ.get('LDY','350'))
o=make(os.environ['NAME'],haze=0.08,lift=0.10,dot=(250,250,246),green=tuple(int(x) for x in os.environ.get('ACCENT','60,255,154').split(',')))
o.resize((o.width//2,o.height//2)).save(os.path.join(os.environ.get('OUT','out'),os.environ['NAME']+'_s.jpg')); print('ok',o.size)
