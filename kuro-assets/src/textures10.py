"""Textures for the data centre and trading floor sets: rack_front.jpg (server faces, 42U), raised_floor.jpg,
noc_wall.jpg (network operations video wall), ticker_tape.jpg, market_wall.jpg (index chart + quote board)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont
TEX = os.path.join(os.path.dirname(__file__), '..', 'tex')

def font(sz, bold=True):
    for p in (('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
              '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def rack_front():
    W, H = 512, 1792; im = Image.new('RGB', (W, H), (14, 15, 18)); d = ImageDraw.Draw(im); r = random.Random(3)
    u = H / 42; y = 0
    while y < 42:
        n = r.choice((1, 1, 2, 2, 2, 4)) if y < 40 else 42 - y
        y0, y1 = int(y * u) + 2, int((y + n) * u) - 2
        g = r.choice((34, 40, 46, 28))
        d.rectangle((14, y0, W - 15, y1), fill=(g, g + 2, g + 5), outline=(70, 74, 80))
        if n >= 2:
            for k in range(12):
                x = 60 + k * 33; d.rectangle((x, y0 + 6, x + 28, y1 - 6), fill=(22, 23, 26), outline=(60, 62, 66))
                d.rectangle((x + 4, y1 - 14, x + 8, y1 - 10), fill=(60, 255, 120) if r.random() < .8 else (255, 170, 40))
        else:
            for k in range(24): d.rectangle((60 + k * 16, y0 + 8, 72 + k * 16, y1 - 8), fill=(20, 20, 24))
            d.rectangle((W - 60, y0 + 8, W - 40, y1 - 8), fill=(40, 160, 255))
        d.rectangle((20, y0 + 6, 34, y1 - 6), fill=(80, 84, 90)); d.rectangle((W - 35, y0 + 6, W - 21, y1 - 6), fill=(80, 84, 90))
        y += n
    im.save(os.path.join(TEX, 'rack_front.jpg'), quality=90)

def raised_floor():
    W = H = 512; im = Image.new('RGB', (W, H), (196, 200, 204)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(120, 124, 130), width=6)
    for i in range(24):
        for j in range(24):
            x, y = 40 + i * 18, 40 + j * 18; d.ellipse((x, y, x + 8, y + 8), fill=(70, 74, 80))
    im.save(os.path.join(TEX, 'raised_floor.jpg'), quality=90)

def chart(d, box, pts, col, fill=None):
    x0, y0, x1, y1 = box; lo, hi = min(pts), max(pts)
    P = [(x0 + (x1 - x0) * i / (len(pts) - 1), y1 - (y1 - y0) * (v - lo) / (hi - lo + 1e-9)) for i, v in enumerate(pts)]
    if fill: d.polygon(P + [(x1, y1), (x0, y1)], fill=fill)
    d.line(P, fill=col, width=4)

def noc_wall():
    W, H = 2048, 640; im = Image.new('RGB', (W, H), (6, 10, 16)); d = ImageDraw.Draw(im); r = random.Random(7)
    C, G, A, R = (80, 200, 255), (70, 240, 140), (255, 180, 60), (255, 80, 80)
    for k in range(4):
        x0 = k * 512
        d.rectangle((x0 + 6, 6, x0 + 505, H - 7), outline=(40, 60, 80), width=3)
    d.text((30, 24), 'KURO DATA  /  LIVE TRAFFIC', font=font(40), fill=C)
    v = 50; pts = []
    for i in range(120): v += r.uniform(-4, 4.4); pts.append(v)
    chart(d, (30, 120, 990, 560), pts, C, (12, 40, 60))
    nodes = [(1100 + r.randint(0, 400), 120 + r.randint(0, 440)) for _ in range(18)]
    for a in nodes:
        for b in r.sample(nodes, 2): d.line((a, b), fill=(30, 90, 120), width=2)
    for a in nodes: d.ellipse((a[0] - 9, a[1] - 9, a[0] + 9, a[1] + 9), fill=G if r.random() < .85 else A)
    d.text((1560, 30), 'CLUSTER HEALTH', font=font(34), fill=C)
    for k in range(48):
        x, y = 1560 + (k % 8) * 58, 100 + (k // 8) * 80
        c = G if r.random() < .9 else (A if r.random() < .6 else R)
        d.rectangle((x, y, x + 48, y + 64), fill=c)
    for k, s in enumerate(('PUE 1.12', 'LOAD 78 %', 'TEMP 22.4 C')):
        d.text((1560 + k * 160, 590), s, font=font(24), fill=C)
    im.save(os.path.join(TEX, 'noc_wall.jpg'), quality=92)

TICKS = [('KURO', 248.6, 3.2), ('ALPH', 91.2, -1.1), ('NOVA', 33.8, .8), ('ORBT', 120.4, 2.4), ('LUMN', 12.9, -3.6), ('VOLT', 64.1, 1.7),
         ('HAVN', 210.3, -.4), ('MERC', 77.7, .9), ('ZENI', 18.4, 5.1), ('PIKO', 45.0, -2.2), ('TERA', 150.2, .3), ('QUIL', 8.7, -.9)]

def ticker():
    W, H = 4096, 128; im = Image.new('RGB', (W, H), (4, 6, 10)); d = ImageDraw.Draw(im); x = 20; f = font(68)
    while x < W - 300:
        for s, p, c in TICKS:
            col = (70, 240, 120) if c >= 0 else (255, 80, 80)
            t = f'{s} {p:.1f} {"+" if c >= 0 else ""}{c:.1f}%  '
            d.text((x, 26), t, font=f, fill=col); x += int(d.textlength(t, font=f)) + 30
            if x > W - 300: break
    im.save(os.path.join(TEX, 'ticker_tape.jpg'), quality=92)

def market_wall():
    W, H = 2048, 768; im = Image.new('RGB', (W, H), (4, 8, 14)); d = ImageDraw.Draw(im); r = random.Random(12)
    d.text((40, 24), 'KURO EXCHANGE  INDEX 3,284.17  +1.84%', font=font(52), fill=(70, 240, 120))
    v = 100; pts = []
    for i in range(200): v += r.uniform(-2.2, 2.6); pts.append(v)
    chart(d, (40, 120, 1180, 720), pts, (70, 240, 120), (10, 50, 30))
    for k in range(10): d.line((40, 120 + k * 60, 1180, 120 + k * 60), fill=(20, 32, 40))
    y = 120
    for s, p, c in TICKS:
        col = (70, 240, 120) if c >= 0 else (255, 80, 80)
        d.rectangle((1240, y, 2010, y + 44), fill=(10, 16, 24))
        d.text((1260, y + 4), s, font=font(34), fill=(220, 230, 240)); d.text((1520, y + 4), f'{p:.2f}', font=font(34), fill=(220, 230, 240))
        d.text((1800, y + 4), f'{"+" if c >= 0 else ""}{c:.2f}%', font=font(34), fill=col)
        y += 50
    im.save(os.path.join(TEX, 'market_wall.jpg'), quality=92)

if __name__ == '__main__':
    rack_front(); raised_floor(); noc_wall(); ticker(); market_wall(); print('ok')
