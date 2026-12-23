# EP19 파스칼 build notes
- Format: joodo v5 style (5:4 1350x1080). Home base = night one-room (B/W 17th-c. study at the open, colour after line 3); inserts: bus stop, elevator, white lab (Wilson et al. 2014); mirror with three.js Reflector.
- scene.html = head.part + room_build.part (room from ksong/room.html, album sleeve removed) + body.part. Assets live in the pipeline (k2e19/a, k2e19/h, ksong/h/max.glb); GLBs not copied.
- VO: vo/tts.py (Typecast 유성, ssfm-v30 smart, pitch -2) -> vo/build_tl.py -> timeline.json (53.83s).
- Render: `SCENE=k2e19/scene.html VW=1350 VH=1080 RANGES=0-53.83 WORKERS=2 CHUNK=120 node render6.js full k2e19/full` (RANGES is in seconds).
- Mix: mix/mix.py -> M02 piano bed + SFX, sidechain ducking, -14 LUFS. Encode crf 21, no CRT post.
