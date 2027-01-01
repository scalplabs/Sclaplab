# v.sh pkl WxH smp shots out  -> sheet
rm -f /tmp/vv*.jpg; python3 gview.py $1 /tmp/vv $2 $3 "$4" $6 2>&1 | grep -iE "error|Trace|line " ; python3 - "$5" <<'P'
import glob,sys; from PIL import Image
f=sorted(glob.glob('/tmp/vv*.jpg'),key=lambda p:int(p[7:-4])); i=[Image.open(x) for x in f]; w,h=i[0].size; n=min(len(i),max(1,1900//w)); r=-(-len(i)//n); s=Image.new('RGB',(w*n,h*r)); [s.paste(x,(w*(k%n),h*(k//n))) for k,x in enumerate(i)]; s.save(sys.argv[1])
P
