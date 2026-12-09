"""진보(파랑)/보수(빨강) 썸네일: 왼쪽 위 두 줄 + 아래 한 줄, 줄마다 색을 따로.
사용: python3 -I compose_vs.py 그림.jpg out.png "윗줄1" "윗줄2" "아랫줄" 색1 색2 색3 [cx cy zoom wash]"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
Image.MAX_IMAGE_PIXELS = None
ph, out, l1, l2, l3, c1, c2, c3 = sys.argv[1:9]
cx, cy, zm, wa = (list(map(float, sys.argv[9:13])) + [.5, .4, 1.0, .42][len(sys.argv[9:13]):])
HERE = os.path.dirname(os.path.abspath(__file__)); J = os.path.join(HERE, '..', '..', 'joodo_lib', 'code', 'jamo_cover.py')
env = dict(os.environ, TK='.10', SQ='1', MY='0')
def mask(txt, w, h, fn):
    subprocess.run([sys.executable, '-I', J, fn, txt, str(w), str(h), '#000000', '#ffffff', '#ffffff', ''], env=env, check=True, capture_output=True)
    return np.asarray(Image.open(fn).convert('L'), np.float32)[..., None] / 255
W, H = 1280, 720
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
p = Image.open(ph).convert('RGB'); s = max(W / p.width, H / p.height) * zm; cw, ch = W / s, H / s
x0 = min(max(cx * p.width - cw / 2, 0), p.width - cw); y0 = min(max(cy * p.height - ch / 2, 0), p.height - ch)
p = p.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
p = ImageEnhance.Color(p).enhance(.85).filter(ImageFilter.GaussianBlur(1.2))
a = np.asarray(p, np.float32); a = a * (1 - wa) + hx('#f3e6c4') * wa; a += np.random.default_rng(3).normal(0, 4, (H, W, 1))
tmp = '/tmp/claude-0/s/556377925600/scratchpad/'
for txt, w, h, x, y, c in [(l1, 640, 217, 28, 17, c1), (l2, 640, 217, 28, 250, c2), (l3, 1224, 220, 28, 483, c3)]:
    m = mask(txt, w, h, tmp + 'm.png'); reg = a[y:y + h, x:x + w]; a[y:y + h, x:x + w] = reg * (1 - m) + hx(c) * m
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(out); print('ok', out)
