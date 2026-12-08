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

## 2차 (ep06 쇼츠 표지 느낌: 고대 그림 전면 + 하얗게 바램)
- `KURO2_long01_thumb_A.png`: 비잔틴 모자이크(데이시스, 그리스도) 배경
  - 그림: `bg/deesis_mosaic_copy.jpg` — The Met, "Painted Copy of Deesis Mosaic" (원본 1261–1300, 1930년대 사본), 퍼블릭 도메인(CC0)
  - 명령: `python3 -I compose_16x9_wash.py mask.png bg/deesis_mosaic_copy.jpg out.png '#0a0a0a' '#c4140c' .38 .33 2.3 .38`
- `KURO2_long01_thumb_B.png`: 금박 이콘(성모자) 배경
  - 그림: `bg/icon_virgin_hodegetria.jpg` — The Met, "Icon of the Virgin and Child, Hodegetria variant" (13세기), 퍼블릭 도메인(CC0)
  - 명령: `python3 -I compose_16x9_wash.py mask.png bg/icon_virgin_hodegetria.jpg out.png '#0a0a0a' '#c4140c' .3 .3 1.3 .40`
- 이전 금색 버전은 `old_gold_A.png`, `old_gold_B.png`로 보관.

## 3차 (문구 "돈으로 행복을 / 살 수 있을까?", 두 줄 화면 가득)
- 마스크: `TK=.10 SQ=1 MY=8 python3 -I joodo_lib/code/jamo_cover.py mask.png "돈으로 행복을|살 수 있을까?" 1224 660 '#000000' '#ffffff' '#ff0000' 1`
- A: `compose_16x9_wash.py mask.png bg/deesis_mosaic_copy.jpg out.png '#0a0a0a' '#c4140c' .5 .3 2.0 .40`
- B: `compose_16x9_wash.py mask.png bg/icon_virgin_hodegetria.jpg out.png '#0a0a0a' '#c4140c' .45 .3 1.15 .42`
- jamo_cover.py에 ㅜ, ㅆ 추가.

## 4차 (현재) "돈으로 / 행복을 / 살 수 있을까?" 세 줄
- 윗부분: `jamo_cover.py m_top.png "돈으로|행복을" 640 450 '#000000' '#ffffff' '#ff0000' ''` (TK=.10 SQ=1 MY=0)
- 아랫줄: `jamo_cover.py m_bot.png "살 수 있을까?" 1224 220 '#000000' '#ffffff' '#ff0000' 0`
- 두 마스크를 16px 간격으로 위아래로 붙여 mask.png (1224×686)
- A: `compose_16x9_wash.py mask.png bg/deesis_mosaic_copy.jpg out.png '#0a0a0a' '#c4140c' .4 .3 2.0 .38`
- B: `compose_16x9_wash.py mask.png bg/icon_virgin_hodegetria.jpg out.png '#0a0a0a' '#c4140c' .3 .25 1.3 .40`
