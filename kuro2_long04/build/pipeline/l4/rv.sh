# rv.sh start end step out : contact sheet of rendered frames (seconds)
cd "$(dirname "$0")"; python3 - $@ <<'P'
import sys,os
from PIL import Image,ImageDraw
a,b,st,o=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
T=[];t=a
while t<b:T.append(t);t+=st
w,h=320,180;S=Image.new('RGB',(6*w,h*-(-len(T)//6)))
for i,t in enumerate(T):
    f=f'full/f_{round(t*30):05d}.jpg'
    if os.path.exists(f):
        im=Image.open(f);im.draft('RGB',(480,270));im=im.resize((w,h));ImageDraw.Draw(im).text((3,3),f'{t:.1f}',fill='red',font_size=16);S.paste(im,(i%6*w,i//6*h))
S.save(o)
P
