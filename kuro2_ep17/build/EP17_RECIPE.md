# KURO2 EP17 「샤덴프로이데」 (아르투어 쇼펜하우어) recipe

- Script: 10 lines (build/ep17/vo/lines.py), Typecast tc_663c68c34652f4195ddea850 (근석), ssfm-v30, one take per line (p10 re-taken once after a script change), TEMPO 1.1. Total 45.95 s.
- Scene: reuses the EP16 stage (k2e17/_stage17.js): cafe terrace with string lights, the "기분 스위치" (mood switch) for the hero (SW) and the friend (SWS[0]),
  giant balance scale, fail / report-card boards ("폐업", "성적표"), plaza LED screen showing the Schopenhauer photo (k2e17/schopenhauer.jpg).
- Shots (k2e17/_s_body.txt): S1 night terrace, my switch OFF, the friend's ON "안심" · S2 crane up, "Schadenfreude = Schaden + Freude" · S3 crash zoom onto Schopenhauer ·
  S4 plaza, strangers far vs the friend close · S5 scale, my success = his report card · S6 a "폐업" board lands on my pan, his side rises ·
  S7 phone: the longest comfort · S7B close on his face, switch glowing "묘하게 신남" · S8 pull back "그냥 옆에 있어서" · S9 scale: when I rise his switch goes OFF ·
  S10 dusk, I walk off with my own switch on, crane out, question card.
- Shots file: k2e17/build.sh concatenates _s_top + _mid_all (EP16 helpers) + _s_body + _h3.
- Render: 3 workers (~11 GB RAM). RANGES is in seconds (0-45.95).
- Mix: G03 → M08 at p09, synthesized click.wav / snap.wav + library SFX, sidechain ducking, -14 LUFS.
- Cover title "제일 먼저|안심하는|친구" (third line in red). "몰락을/즐긴다" was tried but reads poorly in the jamo font.
