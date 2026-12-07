"""Block-typography cover: each glyph cropped to its ink and stretched into a grid cell so the words fill the frame edge to edge.
usage: python3 -I block_cover.py font.ttf out.png "줄1|줄2|줄3" [W H] [bg fg accent accentLines] [weights]
"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
font, out, text = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1080, 1920)
bg = sys.argv[6] if len(sys.argv) > 6 else '#ffffff'
fg = sys.argv[7] if len(sys.argv) > 7 else '#0a0a0a'
ac = sys.argv[8] if len(sys.argv) > 8 else fg
acl = {int(x) for x in sys.argv[9].split(',')} if len(sys.argv) > 9 and sys.argv[9] else set()
lines = text.split('|')
wts = [float(x) for x in sys.argv[10].split(',')] if len(sys.argv) > 10 else [1] * len(lines)
M, G = int(W * .035), int(W * .018)          # outer margin, gap between cells (about a third of a stroke)
F = ImageFont.truetype(font, 600)
def glyph(ch):
    bb = F.getbbox(ch); im = Image.new('L', (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), 0)
    ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), ch, font=F, fill=255); return im.crop(im.getbbox())
img = Image.new('RGB', (W, H), bg)
avail = H - 2 * M - G * (len(lines) - 1); y = M
for li, ln in enumerate(lines):
    lh = int(avail * wts[li] / sum(wts)); chars = [c for c in ln if c != ' ']
    cw = (W - 2 * M - G * (len(chars) - 1)) / len(chars)
    for ci, ch in enumerate(chars):
        g0 = glyph(ch); sx, sy = cw / g0.width, lh / g0.height
        g = g0.resize((int(cw), lh), Image.LANCZOS)
        k = int(float(os.environ.get('STROKE', '80')) * max(0, sy - sx) * float(os.environ.get('EQ', '.8')))   # thicken vertical strokes to match the stretched horizontals
        if k > 1:
            a = np.asarray(g, np.uint8); o = a.copy(); h = k // 2
            for d in range(1, h + 1): o = np.maximum(o, np.roll(a, d, 1)); o = np.maximum(o, np.roll(a, -d, 1))
            o[:, :h] = a[:, :h]; o[:, -h:] = a[:, -h:]
            g = Image.fromarray(o)
        col = Image.new('RGB', g.size, ac if li in acl else fg)
        img.paste(col, (int(M + ci * (cw + G)), y), g)
    y += lh + G
img.save(out); print('ok', out)
