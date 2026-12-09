# long02 유튜브 썸네일 (1280×720)

- 문구: 왼쪽 위 절반 `언제부터|사람을`(검정) + 아래 한 줄 `미워했을까?`(빨강). long01 4차와 같은 배치.
- A: 폴라이우올로 「벌거벗은 남자들의 싸움」 판화 윗부분(칼을 치켜든 사람들). `bg/pollaiuolo_battle_nude_men.jpg`
  - The Met 339971, Antonio Pollaiuolo, Battle of the Nude Men, ca. 1470–90, 퍼블릭 도메인(Open Access, CC0)
- B: 렘브란트 「기병의 싸움」 에칭. `bg/rembrandt_cavalry_fight.jpg`
  - The Met 391538, Rembrandt, A Cavalry Fight, 1629, 퍼블릭 도메인(Open Access, CC0)
- jamo_cover.py에 ㅌ, ㅝ 추가.

다시 만들기 (kuro2_long02/thumb 에서):
```
J=../../joodo_lib/code/jamo_cover.py; W=../../kuro2_long01/thumb/compose_16x9_wash.py
TK=.10 SQ=1 MY=0 python3 -I $J m_top.png "언제부터|사람을" 640 450 '#000000' '#ffffff' '#ff0000' ''
TK=.10 SQ=1 MY=0 python3 -I $J m_bot.png "미워했을까?" 1224 220 '#000000' '#ffffff' '#ff0000' 0
# m_top(0,0) + m_bot(0,466) 을 1224×686 검정 캔버스에 붙여 mask.png
python3 -I $W mask.png bg/pollaiuolo_battle_nude_men.jpg A.png '#0a0a0a' '#c4140c' .62 .28 1.9 .32
python3 -I $W mask.png bg/rembrandt_cavalry_fight.jpg B.png '#0a0a0a' '#c4140c' .6 .55 1.0 .22
```
