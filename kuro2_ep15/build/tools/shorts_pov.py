# 9:16 Shorts frame, matched to the posted EP09 short: ONE line "POV : <title>" sitting just above the video.
# "POV :" in a dot-matrix pixel font, the title in bold sans with wide word spacing; size auto-fits the width.
# usage: python3 shorts_pov.py title.png "친구가 잘되면 왜 배가 아플까?" [VY]   -> 1080x1920 RGBA overlay
import sys
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
VY=int(sys.argv[3]) if len(sys.argv)>3 else 600          # top of the video
SM=int(sys.argv[4]) if len(sys.argv)>4 else 35           # side margin: Instagram's full-screen player crops ~40-60px each side
FONT='/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/px/Pretendard-Bold.otf'
G={'P':["1111.","1...1","1...1","1111.","1....","1....","1...."],
   'O':[".111.","1...1","1...1","1...1","1...1","1...1",".111."],
   'V':["1...1","1...1","1...1","1...1","1...1",".1.1.","..1.."],
   ':':[".",".","1",".",".","1","."]}
def pix(d,x,y,txt,cell,col):
    for ch in txt:
        g=G[ch];gp=max(1,round(cell*.12))
        for r,row in enumerate(g):
            for c,v in enumerate(row):
                if v=='1':d.rectangle([x+c*cell+gp,y+r*cell+gp,x+(c+1)*cell-gp-1,y+(r+1)*cell-gp-1],fill=col)
        x+=(len(g[0])+1)*cell
    return x
def pixw(txt,cell):return sum((len(G[ch][0])+1)*cell for ch in txt)-cell
out,title=sys.argv[1],sys.argv[2].replace('|',' ')
words=title.split()
im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
for size in range(84,40,-1):                              # biggest size that fits in one line
    f=ImageFont.truetype(FONT,size);cap=int(size*.86);cell=cap/7
    sp=size*.42                                           # wide word spacing like the reference
    tw=sum(d.textlength(w,font=f) for w in words)+sp*(len(words)-1)
    pw=pixw('POV',cell)+cell*3.2+pixw(':',cell)+cell*3.4
    if pw+tw<=W-2*SM:break
x=(W-(pw+tw))/2;cy=VY-34-size*.55                         # line centre: ~34px gap above the video
x=pix(d,x,cy-cap/2,'POV',cell,(255,255,255,255))-cell+cell*3.2
x=pix(d,x,cy-cap/2,':',cell,(255,255,255,255))-cell+cell*3.4
for w in words:
    d.text((x,cy),w,font=f,fill=(255,255,255,255),anchor='lm');x+=d.textlength(w,font=f)+sp
im.save(out);print('size',size)
