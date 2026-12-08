# KURO2 EP06 「게으른 게 죄일까?」 제작 레시피

이 폴더(`kuro2_ep06/build/`)만 있으면 EP06 영상·썸네일·숏츠를 **처음부터 똑같이** 다시 만들 수 있다.
대본·연출 노트·캡션도 `ep06/`에 같이 들어 있다.

## 재현 검증 (2026-12-08, 이 폴더에서 실제로 다시 만들어 비교)
| 단계 | 결과 |
|---|---|
| 내레이션 타임라인 `timeline.json`, 오래된 마이크 음성 `vo_fx.wav` | 원본과 바이트 단위로 동일 |
| 오디오 믹스 `mix.wav` (BGM·효과음·더킹·−14 LUFS) | 원본과 바이트 단위로 동일 |
| 3D 프레임 렌더 (1, 7.6, 20.5, 40, 55.2, 70초) | 원본과 동일 (평균 픽셀 차이 0.01~0.46, JPEG 노이즈 수준) |
| 최종 썸네일 `cover_jamo_feed_A/B` | 원본과 픽셀 단위로 동일 |
| 도트 썸네일 `cover_9x16_A/B` | 원본과 동일 (평균 차이 0.04~0.08) |
| CRT 후처리 | 화면 동일. 필름 그레인만 매번 달라짐 |

## 최종 결과물
| 파일 | 내용 |
|---|---|
| `kuro2_ep06_5x4.mp4` | 마스터. 1350×1080 (5:4), 30fps, 74.0초, x264 crf 16, AAC 256k |
| `kuro2_ep06_5x4_share.mp4` | 공유용. 2-pass 3900k, AAC 192k |
| `kuro2_ep06_shorts_9x16.mp4` | 유튜브 숏츠용. 1080×1920, 5:4 영상을 가운데 두고 위아래 검정 |
| `KURO2_ep06_cover_jamo_feed_A/B.png` | 최종 썸네일. 각진 조립 글자 + 모자이크 배경 (A 어두움, B 밝음) |
| `KURO2_ep06_cover_9x16_A/B.png` | 초기 도트 글자 썸네일 |

## 준비 (처음 한 번)
필요한 것: Node + Playwright(Chromium), Python3, ffmpeg. Claude Code 클라우드 환경에는 기본으로 있다.
```bash
cd kuro2_ep06/build
bash make.sh setup     # three.js r160 → pipeline/node/, numpy·scipy·pillow 설치
```

## 한 번에 만들기
```bash
bash make.sh                        # vo → mix → render → post → encode → cover → shorts
bash make.sh render post encode     # 원하는 단계만
```
결과물은 `build/out/`에 생긴다.

| 단계 | 하는 일 | 시간 |
|---|---|---|
| `vo` | 저장된 TTS 원본(p01~p17)으로 타임라인 생성 → 오래된 마이크 필터 → `pipeline/k2e6/timeline6.json` 복사 | 수 초 |
| `mix` | 음성 + BGM 2곡 + 효과음, 사이드체인 더킹, 라우드니스 −14 LUFS / 피크 −1.5 dBTP | 수 초 |
| `render` | 파트 7개를 합쳐 `scene.html` 생성 → Playwright로 2220프레임 렌더 (`WORKERS=4` 기본) | 수십 분 이상 |
| `post` | CRT 후처리(배럴 왜곡, 스캔라인, 그레인) 4분할 병렬 | 수 분 |
| `encode` | 마스터 + 2-pass 공유용 | 수 분 |
| `cover` | 도트 썸네일 A/B + 최종 조립 글자 썸네일 A/B | 1~2분 |
| `shorts` | 9:16 검정 레터박스 버전 | 2~3분 |

**TTS는 다시 부르지 않는다.** `ep06/vo/p01~p17.wav`(1테이크 원본)와 단어 타임스탬프 `.json`이 이미 들어 있다.
대사를 바꿀 때만 해당 wav/json을 지우고 `TTS_OK=1 bash make.sh vo`. Typecast 키는 프록시가 넣어 주며 코드·로그에 키를 쓰지 않는다(`X-API-KEY: dummy`).

**일부 프레임만 고칠 때:** `pipeline/k2e6/full/`에서 해당 `f_XXXXX.jpg`(번호 = 초×30)를 지우고 `render` → `post` → `encode`.
이미 있는 프레임은 건너뛴다. `RANGES`는 반드시 전체 `0-74`로 둔다(일부만 주면 번호가 어긋난다). `post/`도 같은 번호를 지워야 다시 처리된다.

## 영상 사양 (시리즈 규칙)
- 5:4, 1350×1080, 30fps. 사실적인 단면 디오라마, 3D 라벨, 단어 단위 자막, CRT 후처리, 종이 카드 + 파란 손그림 동그라미, 차갑고 흰 빛.
- **찢김(crack) 전환 쓰지 않음.**
- 자막: `top:868px; font-size:56px; font-weight:700`, 글자 테두리 7px(어두운 장면은 흰 글자+검은 테두리, 밝은 장면은 반대).
- 마지막 카드: 저장 문구 + 팔로우 유도.

## 음성 (`ep06/vo/`)
- Typecast `tc_663c68c34652f4195ddea850`, ssfm-v30. p01~p15 `normal`, p16~p17 `tonedown`.
- `lines.py`: 발음용 문장(숫자를 한글로)과 자막용 문장(숫자·따옴표) 두 벌. 띄어쓰기 토큰 수가 같아야 한다(assert).
- `build_tl.py`: `TEMPO=1.1`, 줄 사이 `GAP=0.16`, 이야기 전환점 `BEAT`(p03 .45, p04 .7, p05 .3, p07 .5, p08 .45, p11 .4, p12 .6, p16 .45, p17 .3). 시작 0.35초, 끝에 3.8초 여유 → 총 74.01초.
- 오래된 마이크 필터 (make.sh의 `FX`): highpass 320 / lowpass 3600 / 1.5kHz +6dB / 컴프레서 / 소프트클립 / 비트크러셔 11bit 25% / 짧은 에코.

| 줄 | 시작(초) | 대사 |
|---|---|---|
| p01 | 0.35 | 한국인은 지난해 1,833시간을 일했습니다. OECD 평균보다 97시간 깁니다. |
| p02 | 5.33 | 그런데 우리는 쉬는 날에도, 아무것도 안 했다며 죄책감을 느낍니다. |
| p03 | 8.94 | 게으른 건, 정말 죄일까요? |
| p04 | 11.40 | 4세기 사막의 수도사 에바그리우스는 … '아케디아'를 꼽았습니다. 훗날 일곱 대죄의 '나태'가 되는 말이죠. |
| p05 | 18.65 | 그런데 그가 말한 나태는, 일을 안 하는 게 아니었습니다. |
| p06 | 21.58 | 무엇을 해도 의미가 없어, 한낮이 끝없이 길게 느껴지는 마음. 그는 이걸 '한낮의 악마'라고 불렀습니다. |
| p07 | 27.39 | 쉬는 게 죄가 된 건, 훨씬 뒤입니다. |
| p08 | 30.03 | 1905년 막스 베버는, 근대인의 신조로 프랭클린의 말을 인용합니다. "시간은 돈이다." |
| p09 | 34.85 | 부지런히 일해 성공하는 게 구원의 증거처럼 여겨지면서, 노는 시간은 낭비가 됐죠. |
| p10 | 39.22 | 반대편도 있었습니다. 라파르그는 하루 세 시간, 러셀은 하루 네 시간이면 충분하다고 했습니다. |
| p11 | 44.04 | 사실 학교, 'school'의 어원인 그리스어 '스콜레'의 뜻은, 여가였습니다. |
| p12 | 48.40 | 다시 지금. 정부는 올해 324억 원을 들여, 주 4.5일제 시범사업을 시작했습니다. |
| p13 | 53.31 | 그런데 '그냥 쉬었다'고 답한 청년은, 지난해 59만 9천 명. |
| p14 | 56.72 | 그중 열에 여덟은, 이미 일해 본 사람들이었습니다. |
| p15 | 59.57 | 게을러서라기보다, 한 번 달려 본 뒤에 멈춘 거죠. |
| p16 | 62.85 | 1,833시간을 일하고도 죄책감이 드는 건, 쉬어서가 아니라 의미를 잃어서일지도 모릅니다. |
| p17 | 68.11 | 에바그리우스가 말한, 진짜 나태처럼요. |

## 오디오 믹스 (`ep06/mix/mix.py`)
- BGM: `G02_girard_bgm_v2`(처음 ~ p12 직전) → `M02_reflective_piano_ending`(p12부터). 질문(p03) 직전에 BGM을 잠깐 뺀다.
- 효과음: whoosh(p04·p08·p15 전환), crt_on(p02·p06·p10·p16), ui_pop(시작, "97시간", "여덟은" 8번 연타), page_turn, paper_crumple, clock_tick("시간은", "진짜"), cash_register("노는").
- `S25_footsteps_hall`, `S19_night_room_tone`은 라이브러리 파일이 LFS 포인터(빈 파일)라서 뺐다.
- 음성으로 BGM을 사이드체인 더킹, 마지막에 `loudnorm=I=-14:TP=-1.5:LRA=11`.

## 장면 (`pipeline/k2e6/`)
`scene.html` = `_head6 + _helpers + _infra + _tv6 + _body6 + _util6 + _shots6` 를 이어 붙인 것(make.sh가 생성). **수정은 파트 파일에서.**

| 파트 | 내용 |
|---|---|
| `_head6.part` | 렌더러, 조명, 자막 CSS, 타임라인 로드(`k2e6/timeline6.json`), 엔딩 카드 |
| `_helpers.part` / `_infra.part` | 시간·이징 헬퍼, 텍스처·모델 로더, 후처리 패스 |
| `_tv6.part` | 브라운관 TV 세트 |
| `_body6.part` | 무대 전체(아래 표), 인물 배치 `PERSON()`, 군중 `MIXCROWD()` |
| `_util6.part` | 파란 동그라미 `ringAt`, 3D 라벨 `lab2`, 종이 카드, 플래시 |
| `_shots6.part` | 샷 목록 `SH`와 샷별 카메라·자막 |

**무대 (x 위치)**
- GT 방 (x=960): 소파에 앉아 휴대폰 보는 Nathan(옷 `nathana`, 자세 `sitPhone`), 시계, 창문 빛.
- GB 책상 세계 (x=0): 상자탑 한국 1,833 / OECD 1,736과 차이 상자, GB3 도시 + 군중 140명, GB4 10명(옷 바꾼 변형) + 청록 동그라미·배지, GB5 트랙(달리는 Nathan `nathand` + 서서 고개 숙인 사람).
- GC 사막 (x=−120): 수도원, 석판, 큰 석판, GC3 점토색 Eric 수도사.
- GD 공장 (x=120): 종탑, 시계, 정장 군중 24명.
- GS 저울 (x=180): 동전, 해먹.

**샷 순서** (`SH`, 시작 시점 = 해당 줄 시작 기준)
B1(0) → A1(p02) → Q(p02+3.17, 질문) → C1(p04) → C2(p05) → C3(p06) → W1(p07) → D1(p08) → D2(p09) → TV(p10) → W2(p11) → B2(p12) → B3(p13) → B4(p14) → B5(p15) → A2(p16) → A3(p17).
GB3/GB4/GB5는 해당 샷에서만 보이게(`visible=sh==='B3'` 등) 해서 다른 샷에 군중이 새지 않게 했다.

## 인물 (`pipeline/person.js`)
- RenderPeople 무료 스캔 5명: eric, nathan, carla, claudia, sophia (Sketchfab, CC BY 4.0). 뼈 이름을 정규식으로 찾아 월드 좌표 `aim()`으로 자세를 잡는다.
- 자세: `stand`, `sit`, `sitPhone`, `sitSlump`, `standDown`. 군중은 `bake()`로 정지 메시를 만들어 InstancedMesh로.
- 옷 바꾸기: `tools/outfits.py`로 텍스처 아틀라스의 옷 부분만 색을 바꾼 jpg(피부·머리 유지)를 `k2e1/a/x/outfit/{이름}_{a~e}.jpg`에 저장해 두었다. 변형 수: eric 5, nathan 4, carla 3, claudia 3, sophia 3.

## 썸네일
- **최종 (`cover_jamo_feed_A/B`)**: `tools/jamo_cover.py`가 모든 획 굵기를 같게 하고 자모를 칸에 꽉 차게 늘려 글자를 직접 조립한다. `SQ=1`은 각진 버전(ㅇ = 팔각형, 네모로 하면 ㅁ과 헷갈림).
  글자는 인스타 피드 3:4 영역(y 240~1680, 위아래 여백 40, 좌우 30) 안에만 둔다.
  `tools/photo_jamo.py`가 배경을 흐리게(반경 3) + 어둡게/밝게 덮고 글자를 얹는다. 죄일까?만 빨강.
- **배경 `k2e6/cv/cover_bg_mosaic.jpg`**: 사용자가 준 이미지. 비문 「Ο ΑΓΙΟΣ ΒΑΣΙΛΕΙΟΣ」 → 에바그리우스가 아니라 **대 바실리우스** 모자이크(11세기, 키이우 성 소피아 대성당으로 추정). 캡션에 밝힌다.
- **도트 썸네일 (`cover_9x16_A/B`)**: 자막 없는 장면 7.6초/55.2초를 흑백 처리 + `tools/make_cover.py` 도트 글자.

## 폴더 구성
```
build/
  make.sh               전체 실행
  EP06_RECIPE.md        이 문서
  ep06/
    ep06_script.md, ep06_direction.md, lines.txt, caption_ep06.txt
    vo/  lines.py build_tl.py run.py tts.py  p01~p17.wav/.json(TTS 원본)  timeline.json
    mix/ mix.py
  pipeline/
    render5.js  person.js  mannequin.js  setup.sh  package.json  requirements.txt
    k2e6/       장면 파트 7개, timeline6.json, scene.html, scene_nosub.html, cv/cover_bg_mosaic.jpg
    k2e1/post.py               CRT 후처리
    k2e1/a/x/                  인물 5명 + 수도원·해시계·종탑·해먹·삼각대 glb, outfit/, LICENSE.txt
    k2e1/a/ph/                 Poly Haven 소파·TV·벽·바닥 텍스처, HDRI 2개 (CC0)
    t10/a/studio_small_09_2k.hdr
    px/                        Pretendard 폰트, KURO 로고
    kuro_assets/               BGM·효과음 라이브러리
    tools/  tts.py make_cover.py jamo_cover.py photo_jamo.py outfits.py
```
`.gitignore`로 렌더 프레임(`full/`, `post/`), `node/`, `out/`, 중간 wav는 저장소에 올리지 않는다.

## 출처·라이선스
- 인물: Renderpeople "Eric Rigged 001", "Nathan Animated 003", "Carla Rigged 001", "Claudia Rigged 002", "Sophia Animated 003" (Sketchfab, CC BY 4.0) — 캡션에 표기 필수.
- 수도원·해시계·종탑·해먹: 3dassets.dev (CC0). 가구·TV·텍스처·HDRI: Poly Haven (CC0).
- BGM·효과음: KURO 라이브러리.
- 사실 확인이 남은 것: 59만 9천 명 / 80.3% (한국고용정보원 원문), 모자이크 소장처.
