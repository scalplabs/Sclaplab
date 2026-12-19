# EP18 르상티망 build notes
- scene/: three.js parts; `build.sh` concatenates into scene.html. Yeouido set GLBs (ka_set_yeouido*.glb, ka_yd_ifc.glb) come from branch claude/project-thread-tv17b9 `kuro-assets/glb/` (103MB island, not copied here).
- Serve via local http (srv.sh, 127.0.0.1:8765); Playwright route() crashes on >60MB bodies. Render: `SCENE=k2e18/scene.html VW=1350 VH=1080 RANGES=0-48.15 WORKERS=2 CHUNK=60 node render6.js full k2e18/full` (3 workers = OOM).
- Post: k2e1/post.py (CRT). Mix: mix/mix.py -> mix.wav (-14 LUFS).
- Cover: jamo_cover.py (kuro2_ep17/build/tools, now with ㅛ) on cover_bg.jpg, title "르상|티망" (all white).
