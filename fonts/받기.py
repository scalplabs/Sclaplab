"""눈누 글꼴 받기: python3 -I 받기.py 번호 번호 ... (noonnu.cc/font_page/번호). 파일은 files/, 목록은 목록.json"""
import sys,re,html,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));J=H+'/목록.json'
def get(u,o=None):
    r=subprocess.run(['curl','-sSL','--fail','-m','40','-A','Mozilla/5.0',u]+(['-o',o] if o else []),capture_output=True)
    return r.returncode==0 if o else r.stdout.decode('utf8','ignore')
def one(i):
    s=html.unescape(get(f'https://noonnu.cc/font_page/{i}'))
    m=re.search(r'<title>(.*?) \|',s)
    if not m:return i,None
    t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S)))
    F={}
    for b in re.findall(r'@font-face\s*\{.*?\}',s,re.S):
        u=re.search(r"url\(['\"]?((?:https?:)?//[^'\")]+)",b);w=re.search(r'font-weight:\s*(\w+)',b);u=u and (u[1] if not u[1].startswith('//') else 'https:'+u[1])
        if u and u not in F:F[u]=w[1] if w else '400'
    out=[]
    for u,w in F.items():
        n=re.sub(r'[^\w.\-]','_',u.split('/')[-1].split('?')[0])
        if os.path.exists(f'{H}/files/{n}') or get(u,f'{H}/files/{n}'):out.append([n,w])
    k=t.find('라이선스 본문');lic=t[k+8:k+260] if k>0 else ''
    k=t.find('카테고리 사용 범위');tab=t[k:k+700] if k>0 else ''
    return i,dict(이름=m[1],파일=out,라이선스=lic,표=tab)
D=json.load(open(J)) if os.path.exists(J) else {}
with ThreadPoolExecutor(6) as p:
    for i,d in p.map(one,[a for a in sys.argv[1:] if a not in D]):
        if d and d['파일']:D[i]=d
        else:print('없음',i,d and d['이름'])
json.dump(D,open(J,'w'),ensure_ascii=False,indent=1);print(len(D),'종')
