"""시네마틱 중앙 빨간 글씨 썸네일 (1280x720).
사용: python3 -I cine_red.py 배경.jpg out.png "1줄" "2줄" "작은줄" [cx cy zoom]
배경은 선명하게 두고 색보정(채도↓, 대비↑, 그림자 푸른끼) + 비네트 + 중앙 어둠, 글씨는 Pretendard Black 자간 좁게,
빨강 세로 그라데이션 + 부드러운 그림자, 위에 흰 작은줄과 빨간 가는 선."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
bg, out, l1, l2, kick = sys.argv[1:6]
cx, cy, zm = (list(map(float, sys.argv[6:9])) + [.5, .5, 1.0][len(sys.argv[6:9]):])
HERE = os.path.dirname(os.path.abspath(__file__)); FB = os.path.join(HERE, '../build/pipeline/px/Pretendard-Black.otf'); FS = os.path.join(HERE, '../build/pipeline/px/Pretendard-SemiBold.otf')
W, H = 1280, 720
p = Image.open(bg).convert('RGB'); s = max(W / p.width, H / p.height) * zm; cw, ch = W / s, H / s
x0 = min(max(cx * p.width - cw / 2, 0), p.width - cw); y0 = min(max(cy * p.height - ch / 2, 0), p.height - ch)
a = np.asarray(p.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)), np.float32) / 255
lum = (a @ [.299, .587, .114])[..., None]; a = lum + (a - lum) * .55                      # 채도 낮춤
a = np.clip((a - .5) * 1.18 + .5, 0, 1); a = a * np.array([.92, .97, 1.06]) * .78            # 대비, 차가운 그림자
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
a *= (1 - .55 * np.clip(r - .35, 0, 1))[..., None]                                       # 비네트
band = np.exp(-((yy - H * .52) / (H * .26)) ** 2)[..., None]; a *= 1 - .5 * band          # 글씨 뒤 어둠
a += np.random.default_rng(2).normal(0, .018, (H, W, 1)); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def run(d, txt, f, track):  # 자간 조절 폭
    return sum(d.textlength(c, font=f) for c in txt) + track * f.size * (len(txt) - 1)
def draw(d, x, y, txt, f, track, **kw):
    for c in txt: d.text((x, y), c, font=f, **kw); x += d.textlength(c, font=f) + track * f.size
d0 = ImageDraw.Draw(im); TR = -.045
sz = 200
while sz > 60 and max(run(d0, l, ImageFont.truetype(FB, sz), TR) for l in (l1, l2) if l) > 1120: sz -= 4
F = ImageFont.truetype(FB, sz); lines = [l for l in (l1, l2) if l]; lh = int(sz * 1.02)
fk = ImageFont.truetype(FS, 34); kh = 64 if kick else 0
top = (H - (lh * len(lines) + kh)) // 2 + 10
mask = Image.new('L', (W, H), 0); md = ImageDraw.Draw(mask); y = top + kh
asc = F.getbbox('가')[1]
for l in lines: draw(md, (W - run(md, l, F, TR)) / 2, y - asc, l, F, TR, fill=255); y += lh
sh = mask.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .9)); im.paste((0, 0, 0), (0, 10), sh)
sh2 = mask.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .8)); im.paste((10, 0, 0), (0, 4), sh2)
g = np.zeros((H, W, 3), np.float32); t = np.clip((yy - top) / max(1, (lh * len(lines) + kh)), 0, 1)[..., None]
g[:] = np.array([255, 52, 44]) * (1 - t) + np.array([196, 8, 14]) * t                     # 위 밝은 빨강 → 아래 진한 빨강
im.paste(Image.fromarray(g.astype(np.uint8)), (0, 0), mask)
d = ImageDraw.Draw(im)
if kick:
    kw = run(d, kick, fk, .02); kx = (W - kw) / 2; ky = top - 4
    draw(d, kx, ky, kick, fk, .02, fill=(240, 240, 240))
    for sgn in (-1, 1): x1 = W / 2 + sgn * (kw / 2 + 22); d.line([(x1, ky + 22), (x1 + sgn * 60, ky + 22)], fill=(225, 30, 30), width=3)
im.save(out); print('ok', out, sz)
