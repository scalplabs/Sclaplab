# long01 유튜브 썸네일 (1280×720)

- 문구: `돈으로|행복을|살까?` (3줄, 마지막 줄 강조색)
- 디자인: ep06 `cover_jamo_feed`와 같은 각진 자모(SQ=1). 왼쪽에 글자, 오른쪽에 에피쿠로스 흉상
- A: 검정 배경, 흰 글자 + 빨강 / B: 밝은 배경, 검정 글자 + 진한 빨강
- 배경 사진: `refs/S15_epicurus_Epicurus_bust2.jpg` (Wikimedia Commons, 출처는 `refs/SOURCES.md`)

다시 만들기:
```
TK=.13 SQ=1 MY=10 python3 -I joodo_lib/code/jamo_cover.py mask.png "돈으로|행복을|살까?" 760 680 '#000000' '#ffffff' '#ff0000' 2
python3 -I kuro2_long01/thumb/compose_16x9.py mask.png kuro2_long01/refs/S15_epicurus_Epicurus_bust2.jpg A.png '#ffffff' '#ff2a1a' '#000000' .25 2 1.05 .60
python3 -I kuro2_long01/thumb/compose_16x9.py mask.png kuro2_long01/refs/S15_epicurus_Epicurus_bust2.jpg B.png '#0a0a0a' '#c4140c' '#e9e4da' .72 2 1.05 .60
```
`jamo_cover.py`에 ㄷ ㅂ ㅅ ㅎ ㅐ ㅕ ㅢ를 추가했다.
