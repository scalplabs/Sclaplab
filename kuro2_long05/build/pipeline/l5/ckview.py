# ckview.py OUT k id,id,.. : contact sheet of check stills with names
import sys,glob,os
from PIL import Image,ImageDraw,ImageFont
D='l5/'+sys.argv[1];k=sys.argv[2];ids=sys.argv[3].split(',');F=ImageFont.truetype('px/Pretendard-Bold.otf',26);W,H=640,360
L=[(i,f'{D}/still_{i}_{k}.jpg') for i in ids];L=[x for x in L if os.path.exists(x[1])]
s=Image.new('RGB',(W*3,H*-(-len(L)//3)));d=ImageDraw.Draw(s)
for n,(i,f) in enumerate(L):
    s.paste(Image.open(f).resize((W,H)),(n%3*W,n//3*H));d.text((n%3*W+8,n//3*H+4),i,font=F,fill='#ff0',stroke_width=3,stroke_fill='#000')
s.save(sys.argv[4],quality=88);print(len(L),[i for i in ids if i not in [x[0] for x in L]])
