# KURO 사람 2세대 (`ka_person2_*.glb`)

정장 남자 `suit`, 아저씨 `ajeossi`, 할머니 `grandma`, 경비원 `security_guard`, 배달원 `rider`, 꼬마 `kid_boy`, 과학 선생님 `science_teacher`.

- 크기는 미터, y가 위, 앞은 +z. 뼈 이름은 `ka_human_hq`와 같아서 예전 코드를 그대로 쓸 수 있음.
- 동작 45개가 모두 들어 있음 (`idle`, `talk`, `sit_idle` 등 예전 것 + 실제 사람 동작 `walk_real`, `jog_real`, `run_real`, `sprint_real`, `walk_turn`, `run_turn`, `run_stop_real`, `jump_real`, `pick_up`).
- `walk_real`, `jog_real`, `run_real`, `sprint_real`은 제자리 동작. 앞으로 갈 때는 애니메이션 `extras.speed_mps` 속도로 옮기면 발이 미끄러지지 않음.
- 옷 주름은 동작마다 천을 계산해서 `outfit` 메시의 `fold00…` 모양 가중치로 넣어 둠. 동작을 섞을 때(crossfade) 가중치도 같이 섞임.
- 표정: `mh_body`, `brow_hairs`, `lashes`의 `smile`, `angry`, `sad`, `surprised`.
- Blender로 불러오면 동작이 NLA 트랙으로 들어옴. 물체와 셰이프 키 양쪽에서 같은 이름의 트랙만 켜야 함.

만드는 법: `src/person2/cast.py`에 사람을 적고 `build.py <이름> sim`, `build.py <이름> glb`.
출처와 사용 조건: `third_party/makehuman_cc0/NOTICE.txt`, `third_party/cmu_mocap/NOTICE.txt`.
