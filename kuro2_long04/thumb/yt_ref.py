"""레퍼런스(슈카월드·YTN)형 썸네일 1280x720: 고채도 배경, 왼쪽 아래 2줄 큰 글씨, 단어별 색(흰/빨강), 검정 두꺼운 테두리 + 그림자.
사용: python3 -I yt_ref.py 배경.jpg out.png "흰:AI가 뺏는 건" "빨:신입 자리|흰:다" [cx cy zoom]
줄 = '|'로 나눈 조각, 각 조각 '흰:' 또는 '빨:' 로 시작."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
bg, out, L1, L2 = sys.argv[1:5]
cx, cy, zm = (list(map(float, sys.argv[5:8])) + [.5, .5, 1.0][len(sys.argv[5:8]):])
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../build/pipeline/px/Pretendard-Black.otf')
W, H = 1280, 720; COL = {'흰': (255, 255, 255), '빨': (238, 24, 32)}
p = Image.open(bg).convert('RGB'); s = max(W / p.width, H / p.height) * zm; cw, ch = W / s, H / s
x0 = min(max(cx * p.width - cw / 2, 0), p.width - cw); y0 = min(max(cy * p.height - ch / 2, 0), p.height - ch)
a = np.asarray(p.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)), np.float32) / 255
lum = (a @ [.299, .587, .114])[..., None]; a = lum + (a - lum) * 1.35; a = np.clip((a - .48) * 1.2 + .52, 0, 1)
yy, xx = np.mgrid[0:H, 0:W]; a *= (1 - .45 * np.clip((yy / H - .45) / .55, 0, 1) ** 1.5)[..., None]   # 아래쪽 살짝 어둡게(글씨 자리)
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 60, 2))
lines = [[(seg[:1], seg[2:]) for seg in L.split('|')] for L in (L1, L2)]
d = ImageDraw.Draw(im); TR = -.035
def w(t, f): return sum(d.textlength(c, font=f) for c in t) + TR * f.size * len(t)
sz = 170
while sz > 60 and max(sum(w(t, ImageFont.truetype(F, sz)) for _, t in ln) for ln in lines) > W - 70: sz -= 3
f = ImageFont.truetype(F, sz); asc = f.getbbox('가')[1]; lh = int(sz * 1.04); SW = int(sz * .09)
X0, Yb = 34, H - 36                      # 왼쪽 아래 정렬
ys = [Yb - lh * (len(lines) - i) for i in range(len(lines))]
def draw(dr, mode, off=(0, 0), sw=SW):
    for ln, y in zip(lines, ys):
        x = X0 + off[0]
        for k, t in ln:
            for c in t:
                fill = (12, 12, 14) if mode == 'stroke' else COL[k]
                dr.text((x, y - asc + off[1]), c, font=f, fill=fill, stroke_width=sw if mode == 'stroke' else 0, stroke_fill=(12, 12, 14))
                x += dr.textlength(c, font=f) + TR * sz
sh = Image.new('L', (W, H), 0); dsh = ImageDraw.Draw(sh)
for ln, y in zip(lines, ys):
    x = X0 + 7
    for k, t in ln:
        for c in t: dsh.text((x, y - asc + 12), c, font=f, fill=255, stroke_width=SW + 5, stroke_fill=255); x += dsh.textlength(c, font=f) + TR * sz
im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .8)))
dd = ImageDraw.Draw(im); draw(dd, 'stroke'); draw(dd, 'fill')
im.save(out); print('ok', out, sz)
