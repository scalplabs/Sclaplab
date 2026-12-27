import sys,glob
from PIL import Image,ImageDraw
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]);f=sorted(glob.glob(d+'/*.jpg'));w=1920//c;h=w*9//16
im=Image.new('RGB',(1920,h*(-(-len(f)//c))))
for i,q in enumerate(f):
    p=Image.open(q).resize((w,h),3);ImageDraw.Draw(p).text((6,h-14),q.split('_')[-1],fill=(255,80,80));im.paste(p,(i%c*w,i//c*h))
im.save(o,quality=88)
