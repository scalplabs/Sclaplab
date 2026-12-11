# KURO2 EP10 「친구가 잘되면 왜 배가 아플까?」 recipe

- Format: 1350x1080 (5:4), 30fps, 53.9s. Shorts are 1080x1920 with the video at y=600 and a "POV :" title above it (tools/shorts_pov.py).
- Voice: Typecast ssfm-v30, tempo 1.1. The hook line p01 is spoken as "하 씨발, 친구가…"; in the subtitle the `_` tokens are dropped, so only "친구가 잘되는 게…" shows (vo/build_tl.py).
- Subtitles: a whole line appears at once (no per-word reveal).

## Shots (k2e10/_shots10.part)

| Shot | Lines | Scene | 3D |
|---|---|---|---|
| L1 | p01 | Living room at night, she leans back on the sofa with a sigh and goes back to the phone | White Modern Living Room, Monstera, Renderpeople Claudia, iPhone |
| K1 | p02–p03 | POV: phone in my hand, chat-app group chat. "나 합격했어" plus an acceptance-notice photo arrive, keyboard typing, "축하해 대박!!" sent, unread counts | Hand holding phone (screen replaced with a canvas UI) |
| L2 | p03–p04 | Close-up of her slumped over the phone ("속은 쓰림", "남의 성공 = 내 실패?") | |
| IG | p05–p06 | POV: photo-feed app, a stranger's acceptance post, then scrolled past in 0.5s | |
| TW | p07 | Two iPhones side by side: friend's chat vs stranger's feed, "같은 합격", the friend side turns red | iPhone ×2 |
| C1/C2 | p08–p09 | Rousseau's campfire: six people on log benches, the singer stands up, every head turns to him, "허영" / "수치·질투" | Campfire (tripod and pot hidden), Log Bench, Tent, Pine ×12, String Lights, Renderpeople ×6; flames and embers are procedural |
| S1–S3 | p10–p12 | A procedural brass balance scale: the friend's pan rises, mine sinks; a stranger figurine stands off the scale | Scale is KURO-built, wood table plus Poly Haven textures, book set, iPhone |
| K2 | p13 | POV: type and send "진짜 축하해. 그동안 고생 많았다", the friend replies, the unread count clears | |

## Notes

- Messenger and SNS screens are generic: no logos, no service names. Screens, accounts and posts are all fictional.
- three r160 ignores `scene.environmentIntensity`, so `envX()` sets each material's `envMapIntensity` instead.
- The living room's baked lighting (an emissive map) is dimmed with `lrGlow()` to make it night.
- Sound effects: typing, crackle and clink are synthesized with numpy (`mix/synth.py`). Mix is -14 LUFS with sidechain ducking.
