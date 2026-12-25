# joodo 학습 라이브러리 (KURO용)

| 파일 | 내용 |
|---|---|
| `joodo_style_spec_v3.md` | **32편 샷 재학습: 톤 4종, 히어로 장치, 숫자별 장치, 엔딩 화면** |
| `joodo_style_spec_v2.md` | 대본 공식과 문장별 화면 문법 |
| `joodo_style_spec.md` | v1 수치 사양(컷 길이, 라우드니스, 자막 크기 등) |
| `catalog.json` / `catalog.md` | 훅·카메라·전환·화면 장치·에셋 항목과 가중치 (`catalog.md`는 자동 생성) |
| `assets.md` | 3D 에셋: joodo 구성 비율, 소스, 검증된 레시피 R1–R8 |
| `pick.py` | 무작위 레시피 뽑기 (`--save EP06`, `--short`, `--md`) |
| `code/assetlab.html` | 에셋 레시피 검증 장면 (KURO 파이프라인 render5.js용) |
| `code/countries.json` | Natural Earth 50m 국경 22개국 |
| `code/cam_motion.py` | 샷별 카메라 움직임 측정 |
| `data/transcripts/NN.json` | 32개 영상 전사 (s, e, t, w=단어 타임스탬프) |
| `data/shots.json` | 샷 873개 카메라 분류 |
| `data/cuts/NN.txt` | 컷 시각 (ffmpeg scene>0.25) |
| `img/` | 참고 이미지 |

## 분석 범위

- **전부 분석:** 전사 32개, 카메라 수치
- **영상별 전체 분석:** 01–32 전부 완료 (`analysis/NN.md`). 06–32는 샷 그리드(샷당 1프레임 + 문장 라벨)로 확인.

영상 원본(joodo.zip, 316MB)은 저장소에 없다. 사용자가 첨부해야 한다.

## 영상별 전체 분석 방법 (추천 방식)

1. 샷마다 중간 프레임 1장을 뽑는다. 32×24 축소 이미지의 평균 차이가 6 미만이면 중복으로 보고 제외한다.
2. 각 프레임을 전사 문장 번호와 맞춘다.
3. 컷마다 앞뒤 ±0.3초에서 6프레임의 밝기와 차이를 잰다. 검정, 흰색, 여러 단계에 걸친 변화만 "특수 전환"으로 골라 눈으로 확인한다. 하드컷은 개수만 센다.
4. 오프닝 4초와 엔딩을 확인한다.
5. 장면 목록을 `analysis/NN.md`로 남긴다. 열은 시각, 문장, 화면, 에셋, 카메라, 전환이다.
6. 새로 발견한 항목은 `catalog.json`에 추가하고 `pick.py --md`로 `catalog.md`를 다시 만든다.
