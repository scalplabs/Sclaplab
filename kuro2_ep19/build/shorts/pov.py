# 9:16 shorts overlay: "POV : <title>" in 픽셀꽉찬체13, centred just above the video. usage: pov.py out.png "title" VY
import sys,os
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;out,t,VY=sys.argv[1],sys.argv[2],int(sys.argv[3]);FT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'PixelKkwakchan13.ttf')
txt='POV : '+t;im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
for s in range(78,30,-1):
    f=ImageFont.truetype(FT,s)
    if d.textlength(txt,font=f)<=W-80:break
d.text((W/2,VY-36),txt,font=f,fill='white',anchor='mb');im.save(out);print('size',s)
