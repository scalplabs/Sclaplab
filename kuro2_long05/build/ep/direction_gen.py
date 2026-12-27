import json,re
R='/home/user/Sclaplab/kuro2_long05/'
T=json.load(open(R+'build/ep/vo/timeline.json'));S={s['id']:s for s in T['segments']}
L=[l.strip().split('|') for l in open(R+'lines_v3.txt') if '|' in l]
D={}
for l in open(R+'build/ep/direction_spec.txt'):
    a=l.rstrip('\n').split('~')
    if len(a)>6: # tilde used as a range: keep it by rejoining is ambiguous -> report
        print('EXTRA',a[0],len(a))
    D[a[0]]=a[1:]
def f(t): return f'{int(t//60)}:{t%60:04.1f}'
def cue(i,s):
    seg=S[i]
    def g(m):
        w=m[1]
        if w=='0': return f'**[{f(seg["start"])}]**'
        c=[x for x in seg['words'] if x['w']==w] or [x for x in seg['words'] if w in x['w']]
        if not c: print('NOCUE',i,w); return '?'
        return f'**[{f(c[0]["s"])}]**'
    return re.sub(r'\{([^}]+)\}',g,s)
CH={'h':('훅','컬러. 컷이 빠르고 물건이 툭툭 튀어나온다. 첫 3초는 글자 없이 아이스바만.'),'a':('1부 돈이 미쳤던 5년','흑백. 카메라가 갈수록 빨라지고 계속 위로 올라간다. 80년대풍 신스가 점점 커진다.'),'b':('2부 꺼지는 데 걸린 시간','더 어두운 흑백. 1부와 같은 장소를 반대로, 느리게, 아래로 간다.'),'c':('3부 월급이 멈춘 나라','차가운 흑백에 하늘색 하나. 카메라가 거의 멈춰 있고 피아노 몇 음만 남는다.'),'d':('4부 버블을 넘은 일본','컬러. 크게 돌며 올라가다가 d07에서 뚝 멈추고, 번호 달린 문 셋으로 이유를 찾는다.'),'g':('5부 2026년, 일본의 하루','아침 노랑에서 밤 남색으로. 동네를 왼쪽에서 오른쪽으로 계속 걷는다. 생활 소음이 음악을 대신한다.'),'e':('6부 일본이 서 있는 외줄','검은 배경에 줄 하나. 낮은 현악. 화면 자체가 좌우로 기운다.'),'z':('엔딩','훅의 구멍가게로 돌아온다. 저녁 햇빛. 카메라는 아주 느리다.')}
o=['# KURO2 long05 상세 연출 v2','','대사 135줄 전부, 1.05배 녹음의 실제 시간 기준. **[분:초]** 는 그 단어를 말하는 순간이고, 화면이 거기에 맞춰 움직인다. 굵은 화면 글자에는 형광펜을 긋는다.','',
'## 끝까지 지키는 규칙','','- 1985~2023년은 흑백이고 하늘색 아이스바만 색이 있다. d02에서 색이 돌아온다.','- 같은 구도를 다시 쓰는 짝: h02·c09·z06(가게), a04·d10(저울), a05·d11(창구), a07·b02(레버), a12·b05(회전판), c07·d23(톱니), c15·d27(의자).','- 회색 외투를 입은 한 사람이 c15에서 처음 나와 c16, c17, c19, c20, g09, g10, z04까지 이어진다. 얼굴은 끝까지 안 보인다.','- 무음: b01, b16 인용, d27, g16. h09 뒤와 z08 뒤에도 음악을 뺀다.','- 체크 표시, 뉴스 사진, 갈라지는 화면 전환은 쓰지 않는다. 실제 있었던 장면에는 "3D로 재현"을 적는다.','']
prev=None
for i,tx in L:
    if i[0]!=prev:
        prev=i[0];ids=[x for x,_ in L if x[0]==prev];n,d=CH[prev]
        o+=[f'## {n} ({f(S[ids[0]]["start"])}~{f(S[ids[-1]]["end"])})','',d,'']
    if i not in D: print('MISSING',i);continue
    a=[cue(i,x) for x in D[i]]
    o+=[f'### {i} · {f(S[i]["start"])}~{f(S[i]["end"])}',f'> {tx}','']+[f'- **{k}:** {v}' for k,v in zip(['화면','카메라','글자','소리','넘김'],a)]+['']
print('extra ids',set(D)-{x for x,_ in L},'bad',[k for k,v in D.items() if len(v)!=5],len(D))
s='\n'.join(o).replace('∼','–').replace('~','–')
open(R+'direction_long05_v2.md','w').write(s);print(len(s))
