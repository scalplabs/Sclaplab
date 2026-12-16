# KURO2 EP15 「부조리」 (알베르 카뮈) recipe

- Script: 11 lines (build/ep15/vo/lines.py), Typecast tc_663c68c34652f4195ddea850, ssfm-v30, one take per line, TEMPO 1.1.
- Scene: k2e15/_stage15.js builds Seongsu riverside (procedural Trimage / Galleria Foret / Acro Seoul Forest style towers, river, expressway, park, crosswalk, plaza, podium with a vertical LED screen),
  the 3D 『이방인』 book (cover = k2e15/etranger.jpg), courtroom and prison cell (kuro-assets).
- Shots (k2e15/_shots15.part): S1 drone over the river · S2 crosswalk, crash zoom into the LED screen showing Camus on '알베르' · S3 sidewalk tracking with bubbles ·
  S4 crane up the wavy tower, rooftop sign flips · S5 plaza, world fast-forwards, hero still · S6 crane to sky + chat with '우주' (읽음, 읽씹) ·
  S7 bird's-eye · S8 cafe terrace book push-in, cover opens · S9 courtroom stamps · S10 cell at night → Seongsu night skyline · S11 sunset walk off, crane out.
- Cars: Sketchfab CC BY luxury models (assets/lux_*.glb) reduced with gltf-transform (copy, flatten, join, weld, simplify 0.3, resize 512, dedup, prune).
- Render: 3 workers (~11 GB RAM). 4 workers run out of memory. RANGES is in seconds (0-56.45).
- Mix: G01 → M08, traffic synth + library SFX, sidechain ducking, -14 LUFS.
- Cover title "인생엔|정답이|없다" (jamo_cover.py got a ㅄ final; ㅢ is still unsupported).
