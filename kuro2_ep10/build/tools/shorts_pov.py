# 9:16 Shorts frame: "POV :" in a dotted pixel font + Korean title in bold sans, video placed lower.
# usage: python3 shorts_pov.py title.png "친구가 잘되면|왜 배가 아플까?"   -> 1080x1920 RGBA overlay
import sys
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
VY=int(sys.argv[3]) if len(sys.argv)>3 else 600          # top of the 1080x864 video
FONT='/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/px/Pretendard-Bold.otf'
G={'P':["1111.","1...1","1...1","1111.","1....","1....","1...."],
   'O':[".111.","1...1","1...1","1...1","1...1","1...1",".111."],
   'V':["1...1","1...1","1...1","1...1",".1.1.",".1.1.","..1.."],
   ':':[".","1",".",".",".","1","."],' ':["..","..","..","..","..","..",".."]}
def pix(d,x,y,txt,cell,col):
    for ch in txt:
        g=G[ch]
        for r,row in enumerate(g):
            for c,v in enumerate(row):
                if v=='1':d.rectangle([x+c*cell+1,y+r*cell+1,x+(c+1)*cell-2,y+(r+1)*cell-2],fill=col)
        x+=(len(g[0])+1)*cell
    return x
def pixw(txt,cell):return sum((len(G[ch][0])+1)*cell for ch in txt)-cell
out,title=sys.argv[1],sys.argv[2].split('|')
im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
f=ImageFont.truetype(FONT,74);cell=11;gap=28
lines=[('POV :',title[0])]+[(None,t) for t in title[1:]]
lh=96;y0=VY-50-lh*len(lines)
for i,(p,t) in enumerate(lines):
    tw=d.textlength(t,font=f);pw=pixw(p,cell)+gap if p else 0;x=(W-(pw+tw))/2;y=y0+i*lh
    if p:pix(d,x,y+12,p,cell,(255,255,255,255));x+=pw
    d.text((x,y+lh/2),t,font=f,fill=(255,255,255,255),anchor='lm')
im.save(out)
