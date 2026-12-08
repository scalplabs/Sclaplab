# long01 영상 만들기

1. 내레이션: Typecast `Hanjun`(tc_618b1849ef7827cfea34ea1e), ssfm-v30, smart 감정, 템포 1.0. 대본 `script_long01_narration.txt` 한 줄 = 한 파일(`000.wav` + 단어 타임스탬프 `000.json`).
2. 화면: `python3 -I render.py VO_DIR out.mp4 [--from 초 --to 초]` (문장별 화면 계획은 `PLAN`, 장 카드는 `CHAPTERS`)
3. 음악: `python3 -I bgm.py 395 bgm.wav` (직접 합성한 패드, 저작권 없음)
4. 믹스: 내레이션 + 음악 −17dB(사이드체인 더킹) → loudnorm −14 LUFS
5. 최종: `KURO2_long01_16x9.mp4` 1920×1080 30fps, 6분 35초 (깃허브 100MB 제한 때문에 그레인을 줄여 crf 26으로 인코딩)
