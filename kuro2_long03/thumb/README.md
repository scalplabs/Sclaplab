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

## v4 (유튜브형: 고채도 선명 배경 + 중앙 빨간 극굵은 글씨, 검정 두꺼운 테두리 + 그림자) — yt_red.py
- v4/A: AI 쓰는 회사 / 신입부터 안 뽑는다 (bg/door_queue3.jpg .62 .3 1.1 .72)
- v4/B: 말은 사라졌다 / 다음은 당신? (bg/horse_farmer.jpg .4 .32 1.05 .74)
- v4/C: AI가 뺏는 건 / 첫 직장이다 (bg/office_night2.jpg .42 .3 1.05 .74)
- v4/D: 200년 전에도 / 기계를 부쉈다 (bg/notts_night.jpg .5 .4 1.0 .72)
v3(cine_red.py)는 어두운 시네마 톤 시안.

## v5 문구 시안 (yt_red.py, v4와 같은 틀)
- A 「AI가 먼저 / 노리는 나이」 문 앞 줄 · B 「은행원은 살았고 / 말은 사라졌다」 말 · C 「잘리는 게 아니다 / 안 뽑는 거다」 야근 사무실
- D 「20대 초반만 / 문이 닫혔다」 도시 · E 「베테랑은 멀쩡 / 신입만 위험」 콜센터

## v6 — 레퍼런스(슈카/YTN) 레이아웃
- `yt_ref.py`: 좌하단 2줄, 흰 줄 + 빨강 키워드, 검정 외곽선, 배경 채도/대비 업 + 하단 그라데이션
- `v6/A.png`: 빈 의자 사무실(반전) · "AI가 뺏는 건 / 신입 자리다"
- `v6/B.png`: 회사 문 앞 줄 서기
- `v6/C.png`: A 배경, 둘째 줄 전부 빨강
