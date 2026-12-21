# KURO2 v5 style test (10s)

This is a 10-second test made against `joodo_lib/joodo_style_spec_v5.md`. It runs 1350x1080 at 30fps, with the CRT post (k2e1/post.py) and audio at -14 LUFS.

| Time | Content | v5 rule |
|---|---|---|
| 0–0.8s | Cold-open montage of Nietzsche photo crops, 0.27s each, with a negative flash between them. Big title "르상티망" | Cold open, real footage |
| 0.8–2.0s | Pull back from the 3D portrait frame, roll 14°→0° | Photo-to-3D transition |
| 0.8–5.8s | Black-and-white philosopher's desk with a scale. Black stones (원한) drop onto the 약자 pan and it sinks. Candle flicker. In-set 3D keyword plate | Home base, quantity as objects, past in B&W |
| 3.3–5.8s | Dive toward the stone pan (about +300%), roll -9° | One dive per paragraph |
| 5.8s | White flash | Era transition |
| 5.8–7.4s | Same scale, in color, in a 2026 Seoul miniature. A red thread runs from the stones (나의 원한) to a glass tower (남의 성공) | Present in color, connecting motif |
| 7.4–10s | White question card: "그럼 우리는, / 왜 남을 / 미워할까요?" | Question card |

- **Voice:** Typecast Jinheon `tc_6af54d77f4d336c400d1370d`, smart mode, tempo 1.0.
- **BGM:** M01. SFX: shutter, whoosh, stamp, riser. Sidechain ducking.
- **3D models:** Poly Haven book_encyclopedia_set_01 and round_spectacles (CC0). Everything else is procedural.

## v2: joodo-only rebuild (`kuro2_v5_test10s_joodo.mp4`, `build/scene_joodo.html`)

This version was rebuilt following only the joodo v5 spec, then reviewed with Letmewatch against joodo 04 and 09.

Old KURO techniques removed:
- CRT post
- Underlined big labels
- Thick-outline phrase subtitles
- Empty black space
- Box-city switch

joodo rules applied:
- **Cold open:** a montage of real Nietzsche photos, 6 cuts at 0.25s each, with a negative flash. The original word gets white kinetic type with a blur-in.
- **Photo to 3D:** the last photo becomes the portrait frame on the desk.
- **Full room set:** walls, a window with moonlight, a bookshelf and a desk. The desk is the home base.
- **Era change on the same set:** the past is in black and white. After a white flash, the same desk turns color in the present, with a smartphone feed and coffee added.
- **Labels on things:**
  - A real-person photo card with a white glow outline and a name label.
  - Labels in small white text with a thin leader line and a source line.
- **Subtitles:** white, about 3% of frame height, no box, building up word by word.
- **Connecting motif:** a red thread from the stones to the phone.
- **Camera:** a dive with -8° roll. The era change uses a +44° roll whip.
- **Question card:** black background, bold gothic, blur-in per line, last line in red.

Photos (Wikimedia Commons, public domain):
- Nietzsche1882.jpg
- Nietzsche187a.jpg
- Friedrich_Nietzsche-1872.jpg
- Nietzsche_Olde_04.JPG

## v3: Hoyoung voice (`kuro2_v5_test_hoyoung.mp4`, 11s)

- **Voice:** Typecast Hoyoung (호영), `tc_6583e03a2b34c151305ff09d`. ssfm-v30, smart mode, tempo 1.0. The user picked it from the top-50 list.
- **Timing:** Hoyoung reads about 1s longer, so the video was stretched to 11s:
  - The era change moved to 6.1s.
  - The question card moved to 7.7s.
  - The stone drops and labels now follow the spoken words.
- **Audio:** -14.0 LUFS.

## v4: Hoyoung at 1.1x speed (`kuro2_v5_test_hoyoung_x1.1.mp4`, 10.5s)

- Same Hoyoung takes, sped up with ffmpeg `atempo=1.1`. No extra credits were used.
- Timing is back to the v2 cut (era change at 5.72s, question card at 7.38s). The stone drops, labels and question lines follow the new word times.
- Audio: -14.0 LUFS.
