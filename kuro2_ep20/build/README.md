# EP20 누군가를 싫어하려면 build notes
- joodo v5 style, 5:4 1350x1080. Sets: night apartment block (each front window an instanced light), white lab (Norton 2007 info cards + like gauge), B/W study (Demian), mirror room.
- scene.html = head.part + room_build.part + _loaders.part + body.part (EP19 helpers reused). Eric posed with pipeline person.js.
- Render: `SCENE=k2e20/scene.html VW=1350 VH=1080 RANGES=0-54.29 WORKERS=2 CHUNK=120 node render6.js full k2e20/full` (RANGES in seconds).
- Mix: mix/mix.py (-14 LUFS). Shorts: shorts/pov.py (픽셀꽉찬체13), video at y=528.
