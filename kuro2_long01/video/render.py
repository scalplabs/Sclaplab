"""KURO2 long01 '돈으로 행복을 살 수 있을까' 16:9 렌더러.
사용: python3 -I render.py VO_DIR OUT.mp4 [--from SEC --to SEC] [--still SEC out.png]
VO_DIR: tts 결과(000.wav/000.json ..., lines.json)
"""
import sys, os, json, subprocess, math, wave, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(HERE, 'assets', *p)
R = lambda *p: os.path.join(ROOT, 'refs', *p)
W, H, FPS = 1920, 1080, 30
BG = (14, 11, 7); CREAM = (243, 230, 196); GOLD = (217, 180, 90); RED = (196, 20, 12); GRAY = (138, 125, 99); DIM = (70, 60, 44)

@functools.lru_cache(None)
def F(w, s): return ImageFont.truetype(A(f'Pretendard-{w}.otf'), s)
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3

# ---------------------------------------------------------------- 그리기 도구
def canvas(c=BG): return Image.new('RGB', (W, H), c)
def ctext(d, xy, s, font, fill, anchor='mm', **k): d.text(xy, s, font=font, fill=fill, anchor=anchor, **k)
def mix(c1, c2, a): return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))
def fade_in(t, t0, d=.35): return ease((t - t0) / d)

@functools.lru_cache(64)
def load(path, mode='RGB'): return Image.open(path).convert(mode)

def kenburns(path, t, dur, z0=1.0, z1=1.09, dx=0, dy=0, seed=0):
    im = load(path); iw, ih = im.size
    s0 = max(W / iw, H / ih); k = t / max(dur, .01); z = z0 + (z1 - z0) * k
    cw, ch = W / (s0 * z), H / (s0 * z)
    cx = iw / 2 + dx * iw * (k - .5) * .06; cy = ih / 2 + dy * ih * (k - .5) * .06
    x0 = min(max(cx - cw / 2, 0), iw - cw); y0 = min(max(cy - ch / 2, 0), ih - ch)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def label_top(img, s, t, sub=None):
    """ep06처럼 화면 위 가운데 키워드 + 밑줄"""
    d = ImageDraw.Draw(img); a = fade_in(t, .05, .3)
    f = F('Bold', 54); w = d.textlength(s, font=f); y = 118
    col = mix(BG, CREAM, a)
    ctext(d, (W / 2, y), s, f, col)
    d.rectangle([W / 2 - w / 2, y + 40, W / 2 - w / 2 + w * a, y + 43], fill=col)
    if sub: ctext(d, (W / 2, y + 74), sub, F('Medium', 28), mix(BG, GRAY, a))

def chyron(img, name, role, t, x=150, y=760):
    d = ImageDraw.Draw(img); a = ease((t - .2) / .5)
    d.rectangle([x, y, x + 8, y + 120], fill=RED)
    off = int((1 - a) * 40)
    ctext(d, (x + 36 - off, y + 8), name, F('Black', 64), mix(BG, CREAM, a), 'la')
    ctext(d, (x + 38 - off, y + 88), role, F('Medium', 32), mix(BG, GOLD, a), 'la')

def darken(img, k=.55): return Image.blend(canvas(), img, k)

# ---------------------------------------------------------------- 영상 소스
class Clip:
    def __init__(s, path, start, dur):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-stream_loop', '-1', '-ss', f'{start:.2f}', '-i', path, '-t', f'{dur + 1:.2f}',
                                '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               stdout=subprocess.PIPE); s.last = None
    def next(s):
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.last = Image.frombytes('RGB', (W, H), b)
        return s.last or canvas()
    def close(s): s.p.kill()

def clipdur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

# ---------------------------------------------------------------- 장면(카드)
def s_bars(t, stage, sub_t):
    im = canvas(); d = ImageDraw.Draw(im)
    base, top = 860, 260; mx = 40000; bw = 260; xs = [W / 2 - 330, W / 2 + 330]
    vals = [10000, 37000]; yrs = ['1994', '2024']
    ctext(d, (W / 2, 150), '한국 1인당 국민소득', F('Bold', 46), CREAM)
    d.line([(W / 2 - 640, base), (W / 2 + 640, base)], fill=DIM, width=3)
    for i in range(2):
        if stage < i: continue
        g = ease((sub_t - .1) / .9) if stage == i else 1
        h = (base - top) * vals[i] / mx * g
        d.rectangle([xs[i] - bw / 2, base - h, xs[i] + bw / 2, base], fill=GOLD if i else GRAY)
        ctext(d, (xs[i], base + 50), yrs[i], F('Bold', 44), CREAM)
        ctext(d, (xs[i], base - h - 50), f'${int(vals[i] * g):,}', F('Black', 64), CREAM)
    if stage >= 2:
        a = fade_in(sub_t if stage == 2 else 9, .1)
        ctext(d, (W / 2, 430), '×3.5', F('Black', 120), mix(BG, RED, a))
    return im

def s_text(t, lines, sub=None, bgimg=None, color=CREAM, size=96):
    im = darken(kenburns(bgimg, t, 8), .28) if bgimg else canvas(); d = ImageDraw.Draw(im)
    n = len(lines); y0 = H / 2 - (n - 1) * size * .65 - (30 if sub else 0)
    for i, ln in enumerate(lines):
        a = fade_in(t, .08 + i * .35)
        col = color if not isinstance(ln, tuple) else ln[1]; s = ln if not isinstance(ln, tuple) else ln[0]
        ctext(d, (W / 2, y0 + i * size * 1.3 + (1 - a) * 20), s, F('Black', size), mix(BG if not bgimg else (30, 25, 18), col, a))
    if sub: ctext(d, (W / 2, y0 + n * size * 1.3 + 10), sub, F('Medium', 36), mix(BG, GRAY, fade_in(t, .5)))
    return im

def s_rank(t):
    im = canvas(); d = ImageDraw.Draw(im)
    ctext(d, (W / 2, 190), '세계행복보고서 2025 · 한국', F('Bold', 44), GRAY)
    a = ease(t / 1.2); n = int(147 - (147 - 67) * a)
    ctext(d, (W / 2 - 40, 520), f'{n}', F('Black', 300), CREAM, 'rm')
    ctext(d, (W / 2 + 10, 580), '위', F('Black', 120), CREAM, 'lm')
    ctext(d, (W / 2 + 160, 600), '/ 147개국', F('Bold', 60), GRAY, 'lm')
    return im

def s_three(t, items):
    im = canvas(); d = ImageDraw.Draw(im); cw = 500
    for i, (path, cap) in enumerate(items):
        a = fade_in(t, .15 + i * .4); x = W / 2 + (i - 1) * 580
        ph = ImageOps.fit(load(path), (cw, 560), Image.LANCZOS)
        ph = Image.blend(Image.new('RGB', ph.size, BG), ph, a)
        im.paste(ph, (int(x - cw / 2), 200 + int((1 - a) * 30)))
        ctext(d, (x, 840), cap, F('Black', 60), mix(BG, CREAM, a))
    return im

def s_person(t, dur, path, name, role, focus=(.5, .4)):
    im = canvas()
    ph = load(path); z = 1 + .05 * t / dur
    pw, phh = 860, 860
    p = ImageOps.fit(ph, (int(pw * z), int(phh * z)), Image.LANCZOS, centering=focus)
    p = p.crop(((p.width - pw) // 2, (p.height - phh) // 2, (p.width - pw) // 2 + pw, (p.height - phh) // 2 + phh))
    im.paste(p, (W - pw - 130, (H - phh) // 2))
    # 사진 왼쪽 가장자리를 배경으로 녹임
    g = np.linspace(0, 1, 160)[None, :, None]
    arr = np.asarray(im).astype(np.float32); x0 = W - pw - 130
    arr[(H - phh) // 2:(H + phh) // 2, x0:x0 + 160] = arr[(H - phh) // 2:(H + phh) // 2, x0:x0 + 160] * g + np.array(BG) * (1 - g)
    im = Image.fromarray(arr.astype(np.uint8))
    chyron(im, name, role, t, 150, 430)
    return im

def axes(d, x0, y0, x1, y1, xl, yl):
    d.line([(x0, y1), (x1, y1)], fill=DIM, width=3); d.line([(x0, y0), (x0, y1)], fill=DIM, width=3)
    ctext(d, (x1, y1 + 46), xl, F('Medium', 32), GRAY, 'rm'); ctext(d, (x0 - 20, y0), yl, F('Medium', 32), GRAY, 'rm')

def poly(d, pts, frac, col, w=10):
    n = max(2, int(len(pts) * frac));
    if frac > 0: d.line(pts[:n], fill=col, width=w, joint='curve')
    return pts[n - 1]

def s_easterlin(t, stage, st):
    im = canvas(); d = ImageDraw.Draw(im); x0, y0, x1, y1 = 330, 250, 1600, 860
    ctext(d, (W / 2, 140), '미국 1946–1970', F('Bold', 46), CREAM)
    axes(d, x0, y0, x1, y1, '연도', '')
    for i, yr in enumerate(['1946', '1958', '1970']): ctext(d, (x0 + (x1 - x0) * i / 2, y1 + 46), yr, F('Medium', 32), GRAY)
    xs = np.linspace(x0 + 10, x1 - 10, 60)
    inc = [(x, y1 - 60 - (y1 - y0 - 120) * ((x - x0) / (x1 - x0)) ** 1.1) for x in xs]
    hap = [(x, y1 - 330 + 12 * math.sin(i / 4)) for i, x in enumerate(xs)]
    fr = ease((st - .1) / 1.6)
    e = poly(d, inc, fr if stage == 0 else 1, GOLD)
    ctext(d, (e[0] + 20, e[1] - 30), '소득', F('Bold', 44), GOLD, 'lm')
    if stage >= 1:
        e = poly(d, hap, ease((st - .1) / 1.6) if stage == 1 else 1, CREAM)
        ctext(d, (e[0] + 20, e[1]), '"행복하다"', F('Bold', 44), CREAM, 'lm')
    return im

def s_richpoor(t):
    im = canvas(); d = ImageDraw.Draw(im)
    ctext(d, (W / 2, 160), '같은 시기, 같은 나라 안에서', F('Bold', 46), CREAM)
    base = 840
    for i, (lab, v, c) in enumerate([('가난한 사람', .45, GRAY), ('부자', .8, GOLD)]):
        x = W / 2 + (i - .5) * 560; h = 520 * v * ease((t - .2 - i * .3) / .8)
        d.rectangle([x - 140, base - h, x + 140, base], fill=c)
        ctext(d, (x, base + 50), lab, F('Bold', 46), CREAM)
    ctext(d, (W / 2, base - 600), '"행복하다" 응답', F('Medium', 34), GRAY)
    return im

KIDS = [.62, .75, .55, .7, .8, .5, .67]; ME = 3
def s_height(t, stage, st):
    im = canvas(); d = ImageDraw.Draw(im); base = 880; n = len(KIDS)
    ctext(d, (W / 2, 140), '모두 키가 10cm씩 크면?', F('Bold', 50), CREAM)
    g = ease((st - .3) / 1.2) if stage == 0 else 1
    for i, h0 in enumerate(KIDS):
        x = W / 2 + (i - (n - 1) / 2) * 200; h = 560 * h0 + 90 * g
        c = RED if i == ME else GRAY
        d.rounded_rectangle([x - 55, base - h, x + 55, base], 16, fill=c)
        d.ellipse([x - 45, base - h - 100, x + 45, base - h - 10], fill=c)
        if g > 0 and stage == 0: ctext(d, (x, base - h - 140), '+10', F('Bold', 34), mix(BG, GOLD, g))
    ctext(d, (W / 2 + (ME - (n - 1) / 2) * 200, base + 50), '나', F('Black', 48), RED)
    if stage >= 1:
        a = fade_in(st, .1)
        order = sorted(range(n), key=lambda i: -KIDS[i]).index(ME) + 1
        ctext(d, (W / 2, 250), f'줄 서면 내 자리는 그대로 {order}번째', F('Black', 64), mix(BG, CREAM, a))
    return im

def s_baseline(t):
    im = canvas(); d = ImageDraw.Draw(im); base = 860
    items = [('친구랑 수다', .38), ('아침밥', .3), ('산책', .34), ('좋아하는 노래', .4)]
    ctext(d, (W / 2, 140), '작은 기쁨들', F('Bold', 50), CREAM)
    for i, (lab, v) in enumerate(items):
        x = W / 2 + (i - 1.5) * 330; h = 600 * v
        d.rectangle([x - 90, base - h, x + 90, base], fill=GOLD)
        ctext(d, (x, base + 46), lab, F('Bold', 38), CREAM)
    ly = base - 120 - 360 * ease((t - .5) / 2.2)
    for x in range(260, W - 260, 50): d.line([(x, ly), (x + 28, ly)], fill=RED, width=6)
    ctext(d, (W - 250, ly - 34), '기준선', F('Black', 46), RED, 'rm')
    return im

def s_ab(t, stage, st):
    im = canvas(); d = ImageDraw.Draw(im)
    data = [('A 세상', 5000, 2500, '5천만', '2천5백만'), ('B 세상', 10000, 20000, '1억', '2억')]
    base = 860; mx = 20000
    for k, (nm, me, oth, ml, ol) in enumerate(data):
        if stage < k and stage < 3: continue
        cx = W / 2 + (k - .5) * 820
        hl = (stage == 3 and k == 0)
        col = RED if hl else CREAM
        ctext(d, (cx, 160), nm, F('Black', 80), col)
        g = ease((st - .1) / .9) if stage == k else 1
        for j, (lab, v, vl) in enumerate([('나', me, ml), ('남들', oth, ol)]):
            x = cx + (j - .5) * 260; h = 560 * v / mx * g
            d.rectangle([x - 90, base - h, x + 90, base], fill=(GOLD if j == 0 else GRAY))
            ctext(d, (x, base + 46), lab, F('Bold', 40), CREAM)
            ctext(d, (x, base - h - 40), vl, F('Black', 48), CREAM)
        if hl:
            a = fade_in(st, .2)
            d.rounded_rectangle([cx - 360, 90, cx + 360, 960], 30, outline=mix(BG, RED, a), width=8)
            ctext(d, (cx, 270), '≈ 절반이 선택', F('Bold', 46), mix(BG, RED, a))
    if stage == 2:
        ctext(d, (W / 2, 280), '물가는 둘 다 똑같다', F('Bold', 44), mix(BG, GOLD, fade_in(st, .1)))
    return im

def curve_pts(x0, x1, y1, ymax, fn, n=80): return [(x0 + (x1 - x0) * i / n, y1 - ymax * fn(i / n)) for i in range(n + 1)]
def s_kahneman(t, stage, st):
    im = canvas(); d = ImageDraw.Draw(im); x0, y0, x1, y1 = 330, 230, 1600, 860
    ctext(d, (W / 2, 130), '카너먼·디턴 2010 · 미국인 45만 명', F('Bold', 44), CREAM)
    axes(d, x0, y0, x1, y1, '연 소득', '하루 기분')
    xc = x0 + (x1 - x0) * .375
    fn = lambda u: min(math.log1p(u * 8) / math.log1p(3), 1) * .75
    pts = curve_pts(x0, x1, y1, y1 - y0, fn)
    fr = ease((st - .1) / 1.5) if stage == 0 else 1
    poly(d, pts[:31], min(fr * 2, 1), GOLD)
    if stage >= 1: poly(d, pts[30:], ease((st - .1) / 1.2) if stage == 1 else 1, RED if stage >= 1 else GOLD)
    ctext(d, (xc, y1 + 46), '$75,000', F('Bold', 36), CREAM)
    if stage >= 2:
        a = fade_in(st, .1)
        for y in range(y0, y1, 30): d.line([(xc, y), (xc, y + 14)], fill=mix(BG, RED, a), width=4)
        ctext(d, (xc + 30, y0 + 20), '행복의 상한선?', F('Black', 64), mix(BG, RED, a), 'lm')
    return im

def s_2023(t, stage, st):
    im = canvas(); d = ImageDraw.Draw(im); x0, y0, x1, y1 = 330, 230, 1600, 860
    ctext(d, (W / 2, 130), '카너먼·킬링스워스 2023 공동 결론', F('Bold', 44), CREAM)
    axes(d, x0, y0, x1, y1, '연 소득', '행복')
    up = lambda u: .25 + .7 * math.log1p(u * 6) / math.log1p(6)
    low = lambda u: .05 + min(math.log1p(u * 6) / math.log1p(6 * .5), 1) * .42
    p1 = curve_pts(x0, x1, y1, y1 - y0, up); p2 = curve_pts(x0, x1, y1, y1 - y0, low)
    e = poly(d, p1, ease((st - .1) / 1.4) if stage == 0 else 1, GOLD)
    ctext(d, (e[0] - 10, e[1] - 50), '대부분의 사람', F('Bold', 42), GOLD, 'rm')
    if stage >= 1:
        e = poly(d, p2, ease((st - .1) / 1.4) if stage == 1 else 1, RED)
        ctext(d, (e[0] - 10, e[1] + 50), '가장 불행한 20%', F('Bold', 42), RED, 'rm')
        xc = x0 + (x1 - x0) * .5; ctext(d, (xc, y1 + 46), '$100,000', F('Bold', 36), CREAM)
    return im

def s_steps(t, stage, st):
    im = canvas(); d = ImageDraw.Draw(im); base = 860
    ctext(d, (W / 2, 140), '같은 만큼 더 행복해지려면', F('Bold', 50), CREAM)
    def bar(x, v, lab, c, g=1):
        h = 600 * v / 12000 * g; d.rectangle([x - 100, base - h, x + 100, base], fill=c)
        ctext(d, (x, base + 46), lab, F('Black', 46), CREAM)
    g0 = ease((st - .1) / .8) if stage == 0 else 1
    bar(W / 2 - 600, 3000, '3천', GRAY); bar(W / 2 - 300, 6000, '6천', GOLD, g0)
    ctext(d, (W / 2 - 450, 300), '×2', F('Black', 80), mix(BG, CREAM, g0))
    if stage >= 1:
        g = ease((st - .1) / .8)
        bar(W / 2 + 200, 9000, '9천', DIM, g); ctext(d, (W / 2 + 200, 330), '✕', F('Black', 90), mix(BG, GRAY, g))
        g2 = ease((st - .9) / .9)
        bar(W / 2 + 560, 12000, '1억 2천', RED, g2); ctext(d, (W / 2 + 560, 200), '×2', F('Black', 80), mix(BG, RED, g2))
    return im

def s_split(t, stage, st):
    im = canvas(); d = ImageDraw.Draw(im)
    for k, (lab, sub) in enumerate([('나에게 쓰기', '"오늘 안에 본인한테"'), ('남에게 쓰기', '"다른 사람을 위해"')]):
        if stage < k: continue
        cx = W / 2 + (k - .5) * 760; a = fade_in(st, .1) if stage == k else 1
        ctext(d, (cx, 260), lab, F('Black', 84), mix(BG, CREAM if k == 0 else GOLD, a))
        ctext(d, (cx, 360), sub, F('Medium', 40), mix(BG, GRAY, a))
        d.rounded_rectangle([cx - 160, 450, cx + 160, 640], 16, outline=mix(BG, GOLD, a), width=6)
        d.line([(cx - 160, 450), (cx, 560), (cx + 160, 450)], fill=mix(BG, GOLD, a), width=6)
        ctext(d, (cx, 700), '$5 또는 $20', F('Bold', 40), mix(BG, CREAM, a))
        if stage >= 2:
            g = ease((st - .2) / 1) if stage == 2 else 1
            v = .4 if k == 0 else .85; w = 500 * v * g
            d.rectangle([cx - 250, 800, cx - 250 + w, 850], fill=GOLD if k else GRAY)
            ctext(d, (cx - 250, 890), '그날 저녁 행복', F('Medium', 32), GRAY, 'lm')
    if stage == 3:
        ctext(d, (W / 2, 120), '$5 ≈ $20  액수는 별 차이 없음', F('Bold', 46), mix(BG, CREAM, fade_in(st, .1)))
    return im

def s_quote(t, lines, who, bgimg=None):
    im = darken(kenburns(bgimg, t, 8), .25) if bgimg else canvas(); d = ImageDraw.Draw(im)
    n = len(lines); y0 = H / 2 - (n - 1) * 60 - 30
    ctext(d, (W / 2, y0 - 150), '“', F('Black', 200), GOLD)
    for i, ln in enumerate(lines):
        a = fade_in(t, .1 + i * .4)
        ctext(d, (W / 2, y0 + i * 120), ln, F('Bold', 76), mix((20, 16, 10), CREAM, a))
    ctext(d, (W / 2, y0 + n * 120 + 30), who, F('Medium', 40), mix(BG, GOLD, fade_in(t, .6)))
    return im

def s_fraction(t, stage, st, end=False):
    im = canvas(); d = ImageDraw.Draw(im); cx = W / 2 + 120
    ctext(d, (360, H / 2), '행복 =', F('Black', 110), CREAM, 'lm')
    num = 130; den = 130
    if stage == 3: num = 130 + 90 * ease((st - .2) / 1.2)
    if stage >= 4: den = 130 - 60 * ease((st - .2) / 1.2) if stage == 4 else 70
    if stage == 5: num = 130 + 90 * ease((st - .2) / 1.0); den = 130
    if stage == 6: num = 220; den = 130 + 110 * ease((st - .2) / 2.0)
    a = fade_in(st, .1) if stage == 0 else 1
    ctext(d, (cx, H / 2 - 30), '가진 것', F('Black', int(num)), mix(BG, GOLD, a), 'mb')
    d.rectangle([cx - 380, H / 2 - 6, cx + 380, H / 2 + 6], fill=mix(BG, CREAM, a))
    ctext(d, (cx, H / 2 + 30), '원하는 것', F('Black', int(den)), mix(BG, CREAM if stage < 6 else RED, a), 'mt')
    if stage == 2:
        b = fade_in(st, .3)
        ctext(d, (cx + 480, H / 2 - 120), '↑ 키우거나', F('Bold', 50), mix(BG, GOLD, b), 'lm')
        ctext(d, (cx + 480, H / 2 + 120), '↓ 줄이거나', F('Bold', 50), mix(BG, CREAM, fade_in(st, 1.2)), 'lm')
    if stage == 3: ctext(d, (cx + 480, H / 2 - 120), '경제학', F('Black', 60), mix(BG, GOLD, fade_in(st, .3)), 'lm')
    if stage == 4: ctext(d, (cx + 480, H / 2 + 120), '에피쿠로스', F('Black', 60), mix(BG, CREAM, fade_in(st, .3)), 'lm')
    return im

def s_chapter(t, dur, num, title):
    im = canvas((6, 5, 3)); d = ImageDraw.Draw(im)
    a = fade_in(t, .2, .5) * (1 - fade_in(t, dur - .45, .45))
    ctext(d, (W / 2, H / 2 - 80), num, F('Bold', 44), mix((6, 5, 3), GOLD, a))
    ctext(d, (W / 2, H / 2 + 20), title, F('Black', 96), mix((6, 5, 3), CREAM, a))
    return im

LOGO = None
def s_end(t, dur):
    global LOGO
    im = canvas((6, 5, 3)); d = ImageDraw.Draw(im); a = fade_in(t, .3, .6)
    lg = load(A('logo_mask.png'), 'L'); s = 300 / lg.height; lg = lg.resize((int(lg.width * s), 300), Image.LANCZOS)
    im.paste(Image.new('RGB', lg.size, mix((6, 5, 3), CREAM, a)), ((W - lg.width) // 2, 300), lg)
    ctext(d, (W / 2, 700), '돈으로 행복을 살 수 있을까 — KURO', F('Bold', 44), mix((6, 5, 3), CREAM, a))
    ctext(d, (W / 2, 770), '자세한 내용과 출처는 설명란에서', F('Medium', 34), mix((6, 5, 3), GRAY, a))
    return im

ART = lambda n: R('art_gold', n + '_gold.jpg')
VID = lambda n: R('video', n)
SCR = lambda n: R('screen', n)

# ---------------------------------------------------------------- 문장별 화면 계획
# (첫 문장 번호, 종류, 인자, 위 라벨)
PLAN = [
 (0, 'bars', 0, None), (1, 'bars', 1, None), (2, 'bars', 2, None),
 (3, 'rank', None, None), (4, 'text', (['3년 연속 하락'], '세계행복보고서 한국 순위'), None),
 (5, 'img', ART('S12_goldsmith_met1'), None),
 (6, 'text', (['돈은 3.5배', ('행복은?', RED)],), None),
 (7, 'three', None, None),
 (9, 'person', (R('people', 'S05_easterlin_profile1.png'), '리처드 이스털린', '미국 경제학자 · 1974', (.5, .3)), None),
 (10, 'easter', 0, None), (11, 'easter', 1, None), (12, 'richpoor', None, None),
 (13, 'vid', SCR('R01_wiki_easterlin_paradox_en.mp4'), None),
 (14, 'text', (['이스털린의 역설'], 'Easterlin paradox', ART('S92_ruins_met1')), None),
 (15, 'vid', VID('V18_classroom_pixabay_v215471.mp4'), None),
 (16, 'height', 0, None), (17, 'height', 1, None),
 (18, 'text', ([('왜?', RED)],), None), (19, 'text', (['이유는 두 가지'],), None),
 (20, 'text', (['익숙해짐', ('비교', GOLD)],), None),
 (21, 'vid', VID('V05_unboxing_phone_pixabay_v202987.mp4'), None),
 (22, 'vid', VID('V07_hamster_wheel_pixabay_v115804.mp4'), '쾌락의 쳇바퀴'),
 (23, 'img', ART('S23_tantalus_met2'), None),
 (24, 'img', ART('S08_lottery_met1'), '1978 · 브릭먼 연구팀'),
 (25, 'vid', VID('V06_lottery_draw_pixabay_v148033.mp4'), '복권 1등 당첨자 22명'),
 (26, 'img', ART('S26_fortuna_met2'), None),
 (27, 'vid', VID('V13_coffee_friends_pixabay_v232496.mp4'), None),
 (28, 'baseline', None, None),
 (29, 'img', ART('S30_hercules_choice_met1'), None),
 (30, 'ab', 0, None), (31, 'ab', 1, None), (32, 'ab', 2, None),
 (33, 'vid', VID('V10_calculator_pixabay_v209854.mp4'), None),
 (34, 'img', ART('S16_school_met2'), '1998 · 하버드 연구팀'),
 (35, 'ab', 3, None),
 (37, 'vid', VID('V03_mobile_banking_pixabay_v2988.mp4'), None),
 (38, 'height', 1, None),
 (40, 'img', ART('S85_midas_met2'), None),
 (42, 'person', (R('S11_kahneman_Daniel_Kahneman__3283955327___cropped_.jpg'), '대니얼 카너먼', '2002 노벨 경제학상', (.5, .3)), None),
 (43, 'kahn', 0, None), (44, 'kahn', 1, None), (45, 'kahn', 2, None),
 (46, 'person', (R('people', 'S12_killingsworth_profile6.jpg'), '매튜 킬링스워스', '펜실베이니아대 와튼스쿨', (.5, .3)), None),
 (47, 'vid', VID('V11_phone_notification_pixabay_v304045.mp4'), None),
 (48, 'img', ART('S74_alexander_diogenes_met2'), None),
 (50, 'y23', 0, None), (52, 'y23', 1, None),
 (53, 'text', (['돈으로 해결되는 불행', ('돈으로도 못 푸는 불행', RED)],), None),
 (54, 'text', (['하나 더'],), None),
 (55, 'text', ([('얼마나', GRAY), ('몇 배', GOLD)],), None),
 (56, 'steps', 0, None), (57, 'steps', 1, None),
 (59, 'vid', SCR('R05_wiki_marginal_utility_ko.mp4'), '한계효용 체감'),
 (60, 'img', ART('S02_gold_coin_met2'), None), (61, 'img', ART('S02_coins_met1'), None),
 (62, 'person', (R('people', 'S13_dunn_profile2.jpg'), '엘리자베스 던', '캐나다 심리학자 · 2008', (.5, .35)), None),
 (63, 'vid', VID('V09_counting_money_pixabay_v50622.mp4'), None),
 (64, 'split', 0, None), (65, 'split', 1, None), (66, 'split', 2, None), (67, 'split', 3, None),
 (68, 'vid', VID('V02_mobile_shopping_pixabay_v108458.mp4'), None),
 (69, 'vid', VID('V14_airplane_travel_pixabay_v995.mp4'), '경험'),
 (70, 'vid', VID('V20_office_night_pixabay_v365916.mp4'), '시간'),
 (71, 'vid', VID('V15_cleaning_service_pixabay_v38116.mp4'), '2017 · 시간을 산 사람들'),
 (72, 'vid', VID('V07_hamster_wheel_pixabay_v115804.mp4'), None),
 (73, 'img', ART('S92_ruins_met2'), None),
 (74, 'person', (R('art', 'S15_epicurus_met1.jpg'), '에피쿠로스', '고대 그리스 철학자 · 기원전 341–270', (.5, .35)), None),
 (75, 'vid', SCR('R09_wiki_epicureanism_en.mp4'), '쾌락주의'),
 (76, 'img', ART('S15_epicurus_met2'), None),
 (77, 'img', ART('S79_garden_fresco_met1'), None),
 (78, 'img', ART('S79_bread_met1'), None),
 (79, 'quote', (['치즈 한 덩이만 보내 주게.', '잔치 좀 벌이고 싶을 때 쓰려고.'], '— 에피쿠로스의 편지', ART('S16_feast_met1')), None),
 (80, 'vid', VID('V17_cheese_pixabay_v170912.mp4'), None),
 (81, 'img', ART('S15_philosopher_head_met2'), None),
 (82, 'quote', (['누굴 부자로 만들고 싶으면,', '돈을 더해 주지 말고', '욕심을 덜어 주라.'], '— 에피쿠로스', None), None),
 (83, 'frac', 0, None), (85, 'frac', 2, None), (86, 'frac', 3, None), (87, 'frac', 4, None),
 (88, 'text', (['친구 · 자유 · 생각하는 시간'], None, ART('S79_garden_fresco_met3')), None),
 (89, 'img', ART('S63_alms_met2'), None),
 (90, 'bars', 2, None), (91, 'frac', 5, None), (92, 'frac', 6, None),
]
CHAPTERS = {9: ('1장', '부자 나라의 수수께끼'), 21: ('2장', '복권 당첨자의 아침'), 29: ('3장', '5천만 원과 1억 원 중 하나를 고르라면'),
            40: ('4장', '그래도 돈은 중요하다'), 62: ('5장', '얼마를 쓰느냐보다 어디에 쓰느냐'), 73: ('6장', '치즈 한 덩이의 잔치')}
SHRINK = {'bars', 'rank', 'easter', 'richpoor', 'height', 'baseline', 'ab', 'kahn', 'y23', 'steps', 'split', 'three'}
GAP, CHAP, LEAD, TAIL, ENDC = .28, 2.4, .5, 1.2, 4.0

def timeline(vo):
    lines = json.load(open(os.path.join(vo, 'lines.json'), encoding='utf-8'))
    T = LEAD; L = []; chaps = []
    for x in lines:
        i = x['i']
        if i in CHAPTERS: chaps.append((T, CHAP) + CHAPTERS[i]); T += CHAP
        j = json.load(open(os.path.join(vo, f'{i:03d}.json'), encoding='utf-8'))
        L.append(dict(i=i, t=T, dur=j['dur'], words=j['words'], text=j['text'])); T += j['dur'] + GAP
    T += TAIL - GAP
    return L, chaps, T

def shots(L, chaps, Tend):
    st = {x['i']: x['t'] for x in L}; S = []
    for k, (li, kind, arg, lab) in enumerate(PLAN):
        t0 = st[li] if k else 0
        t1 = st[PLAN[k + 1][0]] if k + 1 < len(PLAN) else Tend
        for (ct, cd, *_ ) in chaps:  # 장 카드 앞에서 끊기
            if t0 < ct < t1: t1 = ct
        S.append(dict(t0=t0, t1=t1, kind=kind, arg=arg, lab=lab))
    return S

# ---------------------------------------------------------------- 자막
def chunks(L):
    out = []
    for x in L:
        cur = []
        for w in x['words']:
            cur.append(dict(w, base=x['t']))
            txt = ' '.join(c['text'] for c in cur)
            if w['text'][-1] in ',.?!"' and len(txt) > 6 or len(cur) >= 5 or len(txt) >= 20:
                out.append(cur); cur = []
        if cur: out.append(cur)
    res = []
    for k, c in enumerate(out):
        b = c[0]['base']; s = b + c[0]['start']; e = b + c[-1]['end'] + .25
        if k + 1 < len(out): e = min(e, out[k + 1][0]['base'] + out[k + 1][0]['start'])
        res.append(dict(s=s, e=e, words=[(w['text'], b + w['start']) for w in c]))
    return res

SUBF = None
def draw_sub(img, t, CH):
    c = next((c for c in CH if c['s'] - .02 <= t < c['e']), None)
    if not c: return img
    f = F('Bold', 46); sp = 24
    ws = [w for w, _ in c['words']]; tw = sum(f.getlength(w) for w in ws) + sp * (len(ws) - 1)
    lay = Image.new('L', (W, 140)); shd = Image.new('L', (W, 140)); dl = ImageDraw.Draw(lay); ds = ImageDraw.Draw(shd)
    x = (W - tw) / 2
    for w, ws_t in c['words']:
        a = min(max((t - ws_t + .04) / .14, 0), 1)
        if a > 0:
            dl.text((x, 70), w, font=f, fill=int(255 * a), anchor='lm'); ds.text((x, 74), w, font=f, fill=int(200 * a), anchor='lm')
        x += f.getlength(w) + sp
    y = int(H * .86) - 70
    shd = shd.filter(ImageFilter.GaussianBlur(6))
    img.paste(Image.new('RGB', (W, 140), (0, 0, 0)), (0, y), shd)
    img.paste(Image.new('RGB', (W, 140), (255, 255, 255)), (0, y), lay)
    return img

# ---------------------------------------------------------------- 마무리 효과
rng = np.random.default_rng(1)
GRAIN = [rng.normal(0, 5, (H, W, 1)).astype(np.float32) for _ in range(4)]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - .32 * ((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2) ** 1.3)[..., None].astype(np.float32)
def post(img, fi, logo=True):
    a = np.asarray(img, np.float32) * VIG + GRAIN[fi % 4]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if logo:
        lg = load(A('logo_mask.png'), 'L'); s = 78 / lg.height; lg = lg.resize((int(lg.width * s), 78), Image.LANCZOS)
        im.paste(Image.new('RGB', lg.size, (240, 236, 226)), (48, 40), lg.point(lambda v: int(v * .9)))
    return im

def render_frame(t, sh, CH, clips, chaps, Tend):
    for (ct, cd, num, title) in chaps:
        if ct <= t < ct + cd: return post(s_chapter(t - ct, cd, num, title), int(t * FPS), logo=False)
    if t >= Tend: return post(s_end(t - Tend, ENDC), int(t * FPS), logo=False)
    s = next(s for s in sh if s['t0'] <= t < s['t1'] + 1e-6); lt = t - s['t0']; dur = s['t1'] - s['t0']; k = s['kind']; a = s['arg']
    if k == 'img': im = kenburns(a, lt, dur, dx=(1 if hash(a) % 2 else -1))
    elif k == 'vid':
        key = id(s)
        if key not in clips:
            cd_ = clipdur(a); start = max(0, cd_ - dur - .6) if '/screen/' in a else min(1.0, max(0, cd_ - dur))
            [c.close() for c in clips.values()]; clips.clear(); clips[key] = Clip(a, start, dur)
        im = ImageEnhance.Color(clips[key].next()).enhance(.8)
        im = Image.blend(im, Image.new('RGB', (W, H), (60, 45, 20)), .12)
    elif k == 'bars': im = s_bars(t, a, lt)
    elif k == 'rank': im = s_rank(lt)
    elif k == 'text': im = s_text(lt, *a)
    elif k == 'three': im = s_three(lt, [(R('art', 'S02_gold_coin_met2.jpg'), '경제학자'), (R('art', 'S23_tantalus_met2.jpg'), '심리학자'), (R('art', 'S15_epicurus_met1.jpg'), '철학자')])
    elif k == 'person': im = s_person(lt, dur, *a)
    elif k == 'easter': im = s_easterlin(t, a, lt)
    elif k == 'richpoor': im = s_richpoor(lt)
    elif k == 'height': im = s_height(t, a, lt)
    elif k == 'baseline': im = s_baseline(lt)
    elif k == 'ab': im = s_ab(t, a, lt)
    elif k == 'kahn': im = s_kahneman(t, a, lt)
    elif k == 'y23': im = s_2023(t, a, lt)
    elif k == 'steps': im = s_steps(t, a, lt)
    elif k == 'split': im = s_split(t, a, lt)
    elif k == 'quote': im = s_quote(lt, *a)
    elif k == 'frac': im = s_fraction(t, a, lt)
    else: im = canvas()
    if k in SHRINK:  # 아래 자막 자리 비우기
        sm = im.resize((int(W * .84), int(H * .84)), Image.LANCZOS); im = canvas(); im.paste(sm, ((W - sm.width) // 2, 20))
    if s['lab']: label_top(im, s['lab'], lt)
    if k == 'frac' and a == 6:  # 마지막: 암전
        fa = ease((lt - (dur - 1.4)) / 1.2); im = Image.blend(im, canvas((6, 5, 3)), fa)
    im = draw_sub(im, t, CH)
    return post(im, int(t * FPS))

def build_audio(L, Tend, vo, out):
    sr = 44100; total = int((Tend + ENDC) * sr); buf = np.zeros(total, np.float32)
    for x in L:
        with wave.open(os.path.join(vo, f"{x['i']:03d}.wav")) as w:
            assert w.getframerate() == sr and w.getnchannels() == 1
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        s = int(x['t'] * sr); buf[s:s + len(a)] += a[:total - s]
    with wave.open(out, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((buf.clip(-1, 1) * 32767).astype(np.int16).tobytes())

def main():
    vo, out = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    L, chaps, Tend = timeline(vo); SH = shots(L, chaps, Tend); CH = chunks(L)
    total = Tend + ENDC
    if '--still' in args:
        t = float(args[args.index('--still') + 1]); render_frame(t, SH, CH, {}, chaps, Tend).save(args[args.index('--still') + 2]); return
    t0 = float(args[args.index('--from') + 1]) if '--from' in args else 0
    t1 = float(args[args.index('--to') + 1]) if '--to' in args else total
    vo_wav = out + '.vo.wav'; build_audio(L, Tend, vo, vo_wav)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', vo_wav,
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    clips = {}
    n0, n1 = int(t0 * FPS), int(t1 * FPS)
    for fi in range(n0, n1):
        p.stdin.write(render_frame(fi / FPS, SH, CH, clips, chaps, Tend).tobytes())
        if fi % 300 == 0: print(f'{fi / FPS:.0f}s / {t1:.0f}s', flush=True)
    p.stdin.close(); p.wait()
    print('ok', out, f'{total:.1f}s')

if __name__ == '__main__': main()
