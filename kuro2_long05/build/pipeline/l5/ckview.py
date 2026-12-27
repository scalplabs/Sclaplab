# ckview.py OUT k id,id,.. : contact sheet of check stills with names
import sys,glob,os
from PIL import Image,ImageDraw,ImageFont
D='l5/'+sys.argv[1];k=sys.argv[2];ids=sys.argv[3].split(',');F=ImageFont.truetype('px/Pretendard-Bold.otf',26);W,H=640,360
L=[(i,f'{D}/still_{i}_{k}.jpg') for i in ids];L=[x for x in L if os.path.exists(x[1])]
def ov(im,i):
    for lay in ('글씨','자막'):
        p=f'ov/out/{lay}/{i}/'
        if not os.path.exists(p+'list.txt'):continue
        q=[];cur=None
        for l in open(p+'list.txt'):
            if l.startswith('file'):cur=l.split("'")[1]
            if l.startswith('duration'):q.append((cur,float(l.split()[1])))
        t=float(k)*sum(b for _,b in q);f=q[-1][0];a=0
        for n,b in q:
            a+=b
            if t<a:f=n;break
        o=Image.open(p+f).convert('RGBA').resize((W,H));im.paste(o,(0,0),o)
    return im
OV='ov' in sys.argv[5:]
s=Image.new('RGB',(W*3,H*-(-len(L)//3)));d=ImageDraw.Draw(s)
for n,(i,f) in enumerate(L):
    s.paste((ov if OV else lambda a,b:a)(Image.open(f).convert('RGB').resize((W,H)),i),(n%3*W,n//3*H));d.text((n%3*W+8,n//3*H+4),i,font=F,fill='#ff0',stroke_width=3,stroke_fill='#000')
s.save(sys.argv[4],quality=88);print(len(L),[i for i in ids if i not in [x[0] for x in L]])
