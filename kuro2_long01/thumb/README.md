# long01 유튜브 썸네일 (1280×720)

- 문구: `돈으로|행복을|살까?` (3줄, 마지막 줄 강조색)
- 디자인: ep06 `cover_jamo_feed`와 같은 각진 자모(SQ=1). 왼쪽에 글자, 오른쪽에 에피쿠로스 흉상
- 배경: ep06처럼 금빛 톤. 흉상은 검은 배경을 지우고 세피아·금색으로 물들였다
- A: 진한 금색 배경, 흰 글자 + 빨강 / B: 밝은 금색 배경, 검정 글자 + 진한 빨강
- 16:9에서는 줄 높이가 낮아서 획 굵기를 TK=.10으로 줄였다(돈의 ㄷ이 뭉개지지 않게)
- 배경 사진: `refs/S15_epicurus_Epicurus_bust2.jpg` (Wikimedia Commons, 출처는 `refs/SOURCES.md`)

다시 만들기:
```
TK=.10 SQ=1 MY=10 python3 -I joodo_lib/code/jamo_cover.py mask.png "돈으로|행복을|살까?" 760 680 '#000000' '#ffffff' '#ff0000' 2
python3 -I kuro2_long01/thumb/compose_16x9_gold.py mask.png kuro2_long01/refs/S15_epicurus_Epicurus_bust2.jpg A.png '#ffffff' '#ff3b1f' '#9c7426' '#3a2708' '#f3d98e' 1.6
python3 -I kuro2_long01/thumb/compose_16x9_gold.py mask.png kuro2_long01/refs/S15_epicurus_Epicurus_bust2.jpg B.png '#0a0a0a' '#c4140c' '#d9b45a' '#6b4a14' '#fff0c2' 1.6
```
`jamo_cover.py`에 ㄷ ㅂ ㅅ ㅎ ㅐ ㅕ ㅢ를 추가했다.
