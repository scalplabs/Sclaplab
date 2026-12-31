import subprocess,sys; from PIL import Image
D='/mnt/project-files/kuro-assets/previews/person2/'; sys.path.insert(0,'act'); from shots import S; import glob
n=0; T={}
for s in S: k=len(glob.glob(f'o/V/{s[0]}/body/*.jpg')); T[s[0]]=(n,k); n+=k
def fr(k,u): t=(T[k][0]+int(u*T[k][1]))/24; subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',f'{t:.3f}','-i',D+'act_situations.mp4','-frames:v','1','/tmp/st.png']); return Image.open('/tmp/st.png').copy()
def sheet(L,out,c): A=[fr(k,u).resize((540,672),Image.LANCZOS) for k,u in L]; s=Image.new('RGB',(548*c-8,680*-(-len(A)//c)-8),'white'); [s.paste(a,(548*(i%c),680*(i//c))) for i,a in enumerate(A)]; s.save(out if out[0]=='/' else D+out,quality=90)

sheet([(s[0],u) for s in S for u in (.08,.45,.9)],'/tmp/chk.jpg',10)
