# KURO 사람 2세대 (`ka_person2_*.glb`)

파일: `glb/ka_person2_<이름>_r2.glb`. 정장 남자 `suit`, 아저씨 `ajeossi`, 할머니 `grandma`, 경비원 `security_guard`, 배달원 `rider`, 꼬마 `kid_boy`, 과학 선생님 `science_teacher`.

- 크기는 미터, y가 위, 앞은 +z. 뼈 이름은 `ka_human_hq`와 같아서 예전 코드를 그대로 쓸 수 있음.
- 동작 45개가 모두 들어 있음 (`idle`, `talk`, `sit_idle` 등 예전 것 + 실제 사람 동작 `walk_real`, `jog_real`, `run_real`, `sprint_real`, `walk_turn`, `run_turn`, `run_stop_real`, `jump_real`, `pick_up`).
- `walk_real`, `jog_real`, `run_real`, `sprint_real`은 제자리 동작. 앞으로 갈 때는 애니메이션 `extras.speed_mps` 속도로 옮기면 발이 미끄러지지 않음.
- 옷 주름은 동작마다 천을 계산해서 `outfit` 메시의 `fold00…` 모양 가중치로 넣어 둠. 동작을 섞을 때(crossfade) 가중치도 같이 섞임.
- 표정: `mh_body`, `brow_hairs`, `lashes`의 `smile`, `angry`, `sad`, `surprised`.
- 2차 파일은 이름 끝에 `_r2`가 붙음. 피부가 `mh_body`(머리), `mh_hands`, `mh_skin`으로, 눈이 `eyes`(흰자), `iris`, `cornea`, `tear_line`으로 나뉨. 사람마다 걸음 속도가 달라 `extras.speed_mps`를 꼭 읽어야 함.
- `_range` 클립은 동작이 아님. Blender가 `fold` 가중치의 음수 쪽을 잘라 내지 않게 하는 표시이므로 재생 목록에서 빼면 됨.
- 피부를 더 부드럽게 보이게 하려면 피부 재질에 약한 Subsurface를 켬 (`src/person2/blmesh.py`의 `skin_light`).
- Blender로 불러오면 동작이 NLA 트랙으로 들어옴. 물체와 셰이프 키 양쪽에서 같은 이름의 트랙만 켜야 함.

만드는 법: `src/person2/cast.py`에 사람을 적고 `build.py <이름> sim`, `build.py <이름> glb`.
출처와 사용 조건: `third_party/makehuman_cc0/NOTICE.txt`, `third_party/cmu_mocap/NOTICE.txt`.

## 상황별 동작 (`ka_person2_*_act.glb`, 공유 폴더 `people/`)

| 파일 | 동작 |
|---|---|
| `suit_act` | `act_phone` (스마트폰 넘기기, 두 번 두드리기, 왼손으로 사진 확대) |
| `ajeossi_act` | `act_warm_neck`, `act_warm_wrist`, `act_warm_arms`, `act_warm_side`, `act_warm_twist`, `act_warm_squat`, `act_warm_ankle` |
| `security_guard_act` | `act_coffee` |
| `science_teacher_act` | `act_count` |
| `kid_boy_act` | `act_rps` |

- 폰(`phone`)과 종이컵(`cup`)은 `hand.R` 뼈의 자식이라 손을 따라감. 다른 동작에서는 크기가 0.
- 폰 화면은 GLB 안에서는 멈춘 그림. 영상에서는 `src/person2/act/props.py`의 `page()`로 프레임마다 그림을 바꿈.
- `act_warm_arms`, `side`, `twist`, `squat`는 실제 사람 동작 기록(CMU 14_20, 14_06), 나머지는 기록된 서 있는 자세 위에 팔과 손가락을 따로 만듦.
- 만드는 순서: `phone.py`/`warm.py`/`more.py` (동작) → `run.sh` (천 계산) → `cuff.py` (소매 정리) → `props.py` (소품) → `shots.py`, `compose.py` (영상).

## Running crew (nine people)
`glb/ka_person2_runner_leader_r4.glb` (use this one; r2 and r3 are older), `ka_person2_runner_m1_r2` to `_m3_r2`, `ka_person2_woman_r2`, `ka_person2_runner_w2_r2` to `_w5_r2`. 45 clips each, same names as the other person2 files.

- Leader only: `act_point_shout` and `act_kneel_cry` (knees on the floor; use it instead of `kneel` and `cry`).
- Tears: every part is called `tears_*` (`tears_streaks`, `tears_bead1-6`, `tears_drop1-12`). They show only in `act_kneel_cry`; hide those objects to switch them off.
- In every other file a clip without face keys keeps the last face in Blender: set the face shape keys to 0 after `cry`, `shock` and the like. Leader r4, w4 and w5 and w3 write the calm face out.
