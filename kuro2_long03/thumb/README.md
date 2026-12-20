# long03 유튜브 썸네일 (1280×720)

배경은 영상 장면 프레임(자막·라벨 없는 l3/scene_thumb.html로 렌더): bg/door_queue.jpg(122.05s), bg/horse_field.jpg(346.3s), bg/call_center.jpg(380.0s)
jamo_cover.py에 ㅃ 추가. 글꼴이 한글 전용이라 "AI" 대신 "인공지능".

- A: `인공지능은|신입부터` / `안 뽑는다` (신입부터 빨강)
- B: `말은|사라졌다` / `다음은 누구?` (아랫줄 빨강)
- C: `인공지능이|내 일자리를` / `뺏을까?` (아랫줄 빨강)

```
python3 -I compose_vs.py bg/door_queue.jpg A.png "인공지능은" "신입부터" "안 뽑는다" '#0a0a0a' '#d0141a' '#0a0a0a' .6 .5 1.0 .30
python3 -I compose_vs.py bg/horse_field.jpg B.png "말은" "사라졌다" "다음은 누구?" '#0a0a0a' '#0a0a0a' '#d0141a' .5 .5 1.0 .30
python3 -I compose_vs.py bg/call_center.jpg C.png "인공지능이" "내 일자리를" "뺏을까?" '#0a0a0a' '#0a0a0a' '#d0141a' .5 .5 1.0 .30
```

## v2 (중앙 빨간 글씨, Pretendard Black + 흰 테두리, 배경 어둡게) — center_red.py
- v2/A: AI 쓰는 회사 10곳 중 4곳 / 신입부터 안 뽑는다 (bg/door_queue2.jpg)
- v2/B: 말은 사라졌다 / 다음은 당신? (bg/horse_field2.jpg)
- v2/C: AI가 뺏는 건 / 첫 직장이다 (bg/office_wide.jpg)
- v2/D: 22~25세 일자리 -11% / 취업문 닫히는 중 (bg/city.jpg)
