# lines_v1.txt + src.md -> script_long06_v1.md  (시간은 long05 완성본 말 속도: 공백·문장부호 뺀 글자 6.88자/초)
import re
R=3851/559.77; t=0; n=0; out=[]
for l in open('lines_v1.txt',encoding='utf8'):
    a,b=l.rstrip('\n').split('|',1)
    if a[0]=='#': out+=['',f'## {a[1:]}','',f'*화면: {b}*','']; continue
    out.append(f'- {a} ({int(t//60)}:{int(t%60):02d}) {b}'); n+=1; t+=len(re.sub(r'[\s,.?!]','',b))/R
head=f'''# KURO2 long06 대본 v1 「온 세상에 다 파는데, 중국인만 안 산다」

{n}줄, 예상 {int(t//60)}분 {int(t%60):02d}초 (long05 완성본 말 속도 기준). 시간은 예상값.

- 중심 소품: 0위안짜리 밀크티 한 잔. 훅 → 5부에서 이유 → 엔딩에서 다시.
- 큰 장면: 끝없는 아파트 숲, 수백 명 취업 박람회, 배달 오토바이 떼, 차로 꽉 찬 항구, 텅 빈 쇼핑몰.
- 부 번호는 작업용. 영상에는 챕터 표시나 챕터 설명을 넣지 않는다.
- 뉴스 사진 없이 3D, 픽사베이, 직접 만든 카드만.
- 제목 후보: 「온 세상에 다 파는데, 중국인만 안 산다」 / 「밀크티가 0원이 된 나라, 중국」 / 「1,500조 원을 벌고도 지갑을 닫은 중국」'''
open('script_long06_v1.md','w',encoding='utf8').write(head+'\n'+'\n'.join(out)+'\n'+open('src.md',encoding='utf8').read())
print(n,t/60)
