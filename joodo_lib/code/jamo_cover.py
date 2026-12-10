"""Constructed block lettering like the reference poster: every stroke has the same thickness T, and the jamo
(initial / vowel / final) stretch to fill each syllable cell. Supports the jamo used here; extend JAMO for more.
usage: python3 -I jamo_cover.py out.png "게으른게|정말|죄일까?" [W H bg fg accent accentLines weights]"""
import sys
from PIL import Image, ImageDraw
out, text = sys.argv[1], sys.argv[2]
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1080, 1920)
bg = sys.argv[5] if len(sys.argv) > 5 else '#ffffff'; fg = sys.argv[6] if len(sys.argv) > 6 else '#0a0a0a'
ac = sys.argv[7] if len(sys.argv) > 7 else fg
acl = {int(x) for x in sys.argv[8].split(',')} if len(sys.argv) > 8 and sys.argv[8] else set()
lines = text.split('|'); wts = [float(x) for x in sys.argv[9].split(',')] if len(sys.argv) > 9 else [1] * len(lines)
SS = 3; W2, H2 = W * SS, H * SS
im = Image.new('RGB', (W2, H2), bg); d = ImageDraw.Draw(im)
maxc = max(len([c for c in l if c != ' ']) for l in lines)
import os
M = int(float(os.environ.get('MX', W * .03)) * SS)                 # side margin
BY = int(float(os.environ.get('BY', 0)) * SS); BH = int(float(os.environ.get('BH', H)) * SS)   # text band (feed-safe area)
MY = int(float(os.environ.get('MY', W * .03)) * SS)
T = int((W2 - 2 * M) / maxc * float(__import__('os').environ.get('TK','.175')))          # one stroke weight for the whole poster
G = int(T * .42)                              # gap between jamo and between syllables
col = fg
def R(x, y, w, h): d.rectangle([x, y, x + max(w, 1) - 1, y + max(h, 1) - 1], fill=col)
def ring(x, y, w, h):   # ㅇ: rounded, or square with SQ=1
    if __import__('os').environ.get('SQ') == '1':          # octagon ring: angular but still reads as ㅇ, not ㅁ
        c = min(w, h) * .32
        oct_ = lambda x0, y0, x1, y1, c: [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
        d.polygon(oct_(x, y, x + w, y + h, c), fill=col)
        if w > 2 * T + 2 and h > 2 * T + 2: d.polygon(oct_(x + T, y + T, x + w - T, y + h - T, max(0, c - T * .414)), fill=bg)
        return
    r = min(w, h) / 2; d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=col)
    if w <= 2 * T + 2 or h <= 2 * T + 2: return
    ri = max(0, r - T); d.rounded_rectangle([x + T, y + T, x + w - T, y + h - T], radius=ri, fill=bg)
def thick(p, q):
    d.line([p, q], fill=col, width=T)
J = {}
J['ㄱ'] = lambda x, y, w, h: (R(x, y, w, T), R(x + w - T, y, T, h))
J['ㄲ'] = lambda x, y, w, h: (J['ㄱ'](x, y, (w - G) // 2, h), J['ㄱ'](x + (w + G) // 2, y, (w - G) // 2, h))
J['ㄴ'] = lambda x, y, w, h: (R(x, y, T, h), R(x, y + h - T, w, T))
J['ㅁ'] = lambda x, y, w, h: (R(x, y, w, h), d.rectangle([x + T, y + T, x + w - T - 1, y + h - T - 1], fill=bg))
J['ㅇ'] = ring
J['ㄷ'] = lambda x, y, w, h: (R(x, y, w, T), R(x, y, T, h), R(x, y + h - T, w, T))
J['ㅂ'] = lambda x, y, w, h: (R(x, y, T, h), R(x + w - T, y, T, h), R(x, y + (h - T) * .45, w, T), R(x, y + h - T, w, T))
J['ㅃ'] = lambda x, y, w, h: (J['ㅂ'](x, y, (w - G) // 2, h), J['ㅂ'](x + (w + G) // 2, y, (w - G) // 2, h))
def siot(x, y, w, h):
    import math
    cx = x + w / 2
    for ex in (x, x + w):
        dx, dy = ex - cx, h; k = T / math.cos(math.atan2(abs(dx), dy)); sgn = 1 if dx > 0 else -1
        d.polygon([(cx - k / 2, y), (cx + k / 2, y), (ex if sgn > 0 else ex + k, y + h), (ex - k if sgn > 0 else ex, y + h)], fill=col)
J['ㅅ'] = siot
J['ㅆ'] = lambda x, y, w, h: (siot(x, y, (w - G) // 2, h), siot(x + (w + G) // 2, y, (w - G) // 2, h))
def hieut(x, y, w, h):
    t2 = int(T * .75); bw = w * .42; R(x + (w - bw) / 2, y, bw, t2); R(x, y + t2 + G * .4, w, t2)
    top = y + 2 * t2 + G * .8; ring(x + w * .1, top, w * .8, y + h - top)
J['ㅎ'] = hieut
def rieul(x, y, w, h):
    y1 = y + (h - T) // 2; y2 = y + h - T
    R(x, y, w, T); R(x + w - T, y, T, y1 - y + T); R(x, y1, w, T); R(x, y1, T, y2 - y1 + T); R(x, y2, w, T)
J['ㄹ'] = rieul
def jieut(x, y, w, h):
    import math
    R(x, y, w, T); cx = x + w / 2; top = y + T
    for ex in (x, x + w):
        dx, dy = ex - cx, y + h - top; k = T / math.cos(math.atan2(abs(dx), dy))   # horizontal width for perpendicular T
        sgn = 1 if dx > 0 else -1
        d.polygon([(cx - k / 2, top), (cx + k / 2, top), (ex if sgn > 0 else ex + k, y + h), (ex - k if sgn > 0 else ex, y + h)], fill=col)
J['ㅈ'] = jieut
J['ㅌ'] = lambda x, y, w, h: (J['ㄷ'](x, y, w, h), R(x, y + (h - T) // 2, w, T))
# vowels: (draw, kind, size) kind V = right column of width size(T); H = bottom band of height size(T)
def v_i(x, y, w, h): R(x + w - T, y, T, h)
def v_a(x, y, w, h): R(x, y, T, h); R(x + T, y + h * .42, w - T, T)                 # ㅏ
def v_eo(x, y, w, h): R(x, y + h * .42, w - T, T); R(x + w - T, y, T, h)            # ㅓ
def v_e(x, y, w, h):                                                                 # ㅔ = stub + | + gap + |
    g2 = int(G * .8); s = w - 2 * T - g2; R(x, y + h * .42, s, T); R(x + s, y, T, h); R(x + w - T, y, T, h)
def v_eu(x, y, w, h): R(x, y + h - T, w, T)                                         # ㅡ
def v_o(x, y, w, h): R(x + (w - T) / 2, y, T, h - T); R(x, y + h - T, w, T)          # ㅗ
def v_u(x, y, w, h): R(x, y, w, T); R(x + (w - T) / 2, y + T, T, h - T)                # ㅜ
def v_ae(x, y, w, h):                                                                # ㅐ = | + stub + gap + |
    g2 = int(G * .8); R(x, y, T, h); R(x + T, y + h * .42, w - 2 * T - g2, T); R(x + w - T, y, T, h)
def v_yeo(x, y, w, h): R(x, y + h * .28, w - T, T); R(x, y + h * .58, w - T, T); R(x + w - T, y, T, h)   # ㅕ
V = {'ㅣ': (v_i, 'V', 1), 'ㅏ': (v_a, 'V', 2.0), 'ㅓ': (v_eo, 'V', 2.0), 'ㅔ': (v_e, 'V', 2.55), 'ㅡ': (v_eu, 'H', 1), 'ㅗ': (v_o, 'H', 1.9), 'ㅜ': (v_u, 'H', 1.9), 'ㅐ': (v_ae, 'V', 3.4), 'ㅕ': (v_yeo, 'V', 2.0)}
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; JONG = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
def syl(ch, x, y, w, h):
    if ch == '?':
        bw = w; R(x, y, bw, T); R(x + bw - T, y, T, h * .5); R(x + (bw - T) / 2, y + h * .5 - T, bw / 2 + T / 2, T)
        R(x + (bw - T) / 2, y + h * .5 - T, T, h * .25); R(x + (bw - T) / 2, y + h - T * 1.2, T, T * 1.2); return
    c = ord(ch) - 0xAC00; i, m, f = c // 588, (c % 588) // 28, c % 28
    ci, mi, fi = CHO[i], JUNG[m], JONG[f].strip()
    fh = 0
    if fi: fh = max(int(h * .36), 3 * T + 2 * G) if fi == 'ㄹ' else int(h * (.30 if ci == 'ㅎ' else .34))
    th = h - (fh + G if fi else 0)                          # top part height
    if fi and V.get(mi, (0, 'V'))[1] == 'H':                # bottom vowel + final: keep the initial readable
        need = 3 * T + 2 * G if ci in 'ㄷㅂㄹㅁㅎㅌ' else 2 * T + G
        s_ = int(T * V[mi][2]); short = need - (th - s_ - G)
        if short > 0:
            fh = max(2 * T + G, fh - short); th = h - fh - G
    if mi == 'ㅢ':
        lw = w - T - G; J[ci](x, y, lw, th - T - G); v_eu(x, y + th - T, lw, T); R(x + w - T, y, T, th)
    elif mi == 'ㅝ':                                          # ㅜ under the initial, ㅓ on the right
        s = int(T * 2.0); lw = w - s - G; uh = int(max(T * 2.4, th * .32)); J[ci](x, y, lw, th - uh - G); v_u(x, y + th - uh, lw, uh); v_eo(x + w - s, y, s, th)
    elif mi == 'ㅚ':                                          # ㅈ over ㅗ, ㅣ on the right
        lw = w - T - G; oh = int(max(T * 2.6, th * .3)); J[ci](x, y, lw, th - oh - G); v_o(x, y + th - oh, lw, oh); R(x + w - T, y, T, th)
    else:
        fn, kind, sz = V[mi]; s = int(T * sz) + (G if mi == 'ㅔ' else 0)
        if kind == 'V': J[ci](x, y, w - s - G, th); fn(x + w - s, y, s, th)
        else: J[ci](x, y, w, th - s - G); fn(x, y + th - s, w, s)
    if fi: J[fi](x, y + th + G, w, fh)
def cwt(ch):                     # cell width weight: syllables with more vertical strokes get wider cells
    if ch == '?': return .62
    c = ord(ch) - 0xAC00; ci, mi = CHO[c // 588], JUNG[(c % 588) // 28]
    k = 1.0
    if mi in 'ㅔㅐ': k += .3
    if mi in 'ㅢ': k += .05
    if mi in 'ㅝ': k += .35
    if ci in 'ㄲㄸㅃㅆㅉ': k += .25
    if mi in 'ㅡㅗㅜ': k -= .12
    return k
avail = BH - 2 * MY - G * (len(lines) - 1); y = BY + MY
for li, ln in enumerate(lines):
    lh = int(avail * wts[li] / sum(wts)); chars = [c for c in ln if c != ' ']
    ww = [cwt(c) for c in chars]; unit = (W2 - 2 * M - G * (len(chars) - 1)) / sum(ww)
    col = ac if li in acl else fg; x = M
    for ch, k in zip(chars, ww): syl(ch, int(x), y, int(unit * k), lh); x += unit * k + G
    y += lh + G
im.resize((W, H), Image.LANCZOS).save(out); print('ok', out)
