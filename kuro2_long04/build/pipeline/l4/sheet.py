import sys,glob,os
from PIL import Image,ImageDraw
d,cols=sys.argv[1],int(sys.argv[2]);F=sorted(glob.glob(d+'/t_*.jpg'));per=int(sys.argv[3])
for p in range(0,len(F),per):
    G=F[p:p+per];w=1920//cols;h=w*9//16;S=Image.new('RGB',(1920,h*-(-len(G)//cols)))
    for i,f in enumerate(G):
        im=Image.open(f).resize((w,h));ImageDraw.Draw(im).text((4,4),os.path.basename(f)[2:8],fill='red',font_size=20);S.paste(im,((i%cols)*w,(i//cols)*h))
    S.save(f'{d}/s{p//per}.png')
