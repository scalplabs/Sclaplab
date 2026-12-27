# clipview.py ids OUT [n] : n frames per finished clip in one row, with a frame-to-frame jump measure
import sys,subprocess,json
from PIL import Image,ImageDraw,ImageFont
ids=sys.argv[1].split(',');n=int(sys.argv[3]) if len(sys.argv)>3 else 5;W,H=384,216;F=ImageFont.truetype('px/Pretendard-Bold.otf',22)
s=Image.new('RGB',(W*n,H*len(ids)));d=ImageDraw.Draw(s)
for r,i in enumerate(ids):
    f=f'l5/clips/{i}.mp4';raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout;z=W*H*3;N=len(raw)//z
    fr=[Image.frombytes('RGB',(W,H),raw[k*z:k*z+z]) for k in range(N)]
    import numpy as np
    A=np.frombuffer(raw,np.uint8).reshape(N,H,W,3).astype(np.int16);D=np.abs(np.diff(A,axis=0)).mean((1,2,3))
    # a one-frame flash: frame k differs from both neighbours while the neighbours agree
    fl=[k for k in range(1,N-1) if D[k-1]>6 and D[k]>6 and np.abs(A[k+1]-A[k-1]).mean()<min(D[k-1],D[k])*.5]
    dark=[k for k in range(N) if A[k].mean()<3]
    print(i,N,'max jump %.1f'%(D.max() if N>1 else 0),'at',int(D.argmax()) if N>1 else 0,'flash',fl[:6],'dark',len(dark))
    for c in range(n):s.paste(fr[round(c*(N-1)/(n-1))],(c*W,r*H))
    d.text((6,r*H+4),i,font=F,fill='#ff0',stroke_width=3,stroke_fill='#000')
s.save(sys.argv[2],quality=88)
