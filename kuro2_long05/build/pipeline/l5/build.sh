#!/bin/bash
cd "$(dirname "$0")" && cat _head.part _helpers.part _infra.part _util.part _core5.part _kit5.part _kit5b.part _kit5c.part $(ls _sets5_*.part) _shots5.part $(ls _shots5_*.part 2>/dev/null) _tail5.part > scene.html.new && mv scene.html.new scene.html && echo built $(wc -c < scene.html)
python3 - <<'P'
import re,subprocess
s=open('scene.html').read();m=max(re.findall(r'<script type="module">(.*?)</script>',s,re.S),key=len)
open('/tmp/scene_chk.mjs','w').write(m);r=subprocess.run(['node','--check','/tmp/scene_chk.mjs'],capture_output=True,text=True);print(r.stderr[-400:] if r.returncode else 'syntax ok')
P
