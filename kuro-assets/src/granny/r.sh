# r.sh WxH smp jobs out
rm -f /tmp/rr*.jpg; python3 grender.py ${GLB:-/home/user/work/g/ka_person2_country_grandma.glb} /tmp/rr $1 $2 "$3" 2>&1 | grep -iE "error|Traceback" -A6; python3 - "$4" <<'P'
import glob,sys; from PIL import Image
f=sorted(glob.glob('/tmp/rr*.jpg'),key=lambda p:int(p[7:-4])); i=[Image.open(x) for x in f]; w,h=i[0].size; n=min(len(i),max(1,1950//w)); r=-(-len(i)//n); s=Image.new('RGB',(w*n,h*r)); [s.paste(x,(w*(k%n),h*(k//n))) for k,x in enumerate(i)]; s.save(sys.argv[1])
P
