# lines_v1.txt + src.md -> script_long07_v1.md  (시간은 long05 완성본 말 속도: 공백·문장부호 뺀 글자 6.88자/초)
import re
R=3851/559.77; t=0; n=0; out=[]
for l in open('lines_v1.txt',encoding='utf8'):
    a,b=l.rstrip('\n').split('|',1)
    if a[0]=='#': out+=['',f'## {a[1:]}','',f'*화면: {b}*','']; continue
    out.append(f'- {a} ({int(t//60)}:{int(t%60):02d}) {b}'); n+=1; t+=len(re.sub(r'[\s,.?!]','',b))/R
head=f'''# KURO2 long07 대본 v1 「나라는 신기록인데, 내 통장은 왜 이럴까?」

{n}줄, 예상 {int(t//60)}분 {int(t%60):02d}초 (long05 완성본 말 속도 기준). 시간은 예상값.

- 중심 소품: 서울 김밥 한 줄 3,923원. 훅 → 2부 성과급 환산 → 3부 김밥집 계산 → 엔딩. 짝은 손톱만 한 반도체 칩.
- 큰 장면: 끝없는 서버 복도, 거대한 클린룸, 반이 반도체인 항구, 빈 상가 거리, 채용 게시판 앞 수백 명.
- 부 번호는 작업용. 영상에는 챕터 표시나 챕터 설명을 넣지 않는다.
- 뉴스 사진 없이 3D, 픽사베이, 직접 만든 카드만. 정치인이나 정당 이름은 안 나온다.
- 제목 후보: 「나라는 신기록인데, 내 통장은 왜 이럴까?」 / 「하루 2조 버는 나라의 3,923원짜리 김밥」 / 「수출 1조 달러, 그 돈은 어디서 멈췄나」'''
open('script_long07_v1.md','w',encoding='utf8').write(head+'\n'+'\n'.join(out)+'\n'+open('src.md',encoding='utf8').read())
print(n,t/60)
