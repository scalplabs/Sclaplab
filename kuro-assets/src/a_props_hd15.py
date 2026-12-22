"""Props HD batch 15 (HD animals, sculpted & rigged): shiba (walk + tail), corgi (trot), tabby cat (walk, tail sway), horse (walk, mane),
rabbit (hop), hamster in wheel (run), parrot on perch (flap, head tilt), pigeon (peck), penguin (waddle), owl (head turn & blink),
goldfish bowl (swim), tortoise (crawl).  Higher-detail replacements for the older simple animals.
run: python3 a_props_hd15.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

def fur(name, c, nstr=1.4): return mat(f'AN_{name}', c, 0, .75, ntex='carpet_gray_nrm.jpg', nstr=nstr)
def M_eye(): return mat('AN_Eye', 0x120a06, 0, .05, coat=1)
def M_hi(): return mat('AN_EyeHi', 0xffffff, 0, .2, emit=0xffffff, emit_s=2)
def M_nose(): return mat('AN_Nose', 0x1a1414, 0, .25, coat=.6)

def eye(name, parent, loc, r, iris=None):
    e = node(name, parent, loc)
    if iris:
        sphere(name + '_ball', r, (0, 0, 0), mat('AN_Sclera', 0xf2ead0, 0, .1, coat=1), e, 16, 10)
        sphere(name + '_iris', r * .75, (0, -r * .45, 0), mat(f'AN_Iris{iris:06x}', iris, 0, .05, coat=1), e, 16, 10, (1, .5, 1))
        sphere(name + '_pupil', r * .42, (0, -r * .78, 0), M_eye(), e, 12, 8, (.55 if iris == 0x9ac83a else 1, .3, 1))
    else:
        sphere(name + '_ball', r, (0, 0, 0), M_eye(), e, 16, 10)
    sphere(name + '_hi', r * .22, (r * .3, -r * .9, r * .35), M_hi(), e, 8, 6)
    return e

def quad(rt, P):
    """sculpted quadruped. forward = -y. returns dict of rig nodes"""
    L, H, W = P['L'], P['H'], P['W']           # body length, shoulder/hip height, half body width
    m, m2 = P['m'], P.get('m2', P['m'])
    tr = P.get('tr', W)
    root = node('body_root', rt, (0, 0, 0))
    body = node('torso', root, (0, 0, H))
    sculpt('torso_m', [E((0, -L * .28, tr * .15), 1, (W * 1.05, L * .3, tr * 1.05)), E((0, 0, 0), 1, (W * .95, L * .32, tr * .9)), E((0, L * .3, tr * .1), 1, (W, L * .26, tr * .95))], body, m, P.get('res', .005), uv=.2)
    if P.get('chest'):
        sculpt('chest_m', [E((0, -L * .4, -tr * .2), 1, (W * .75, L * .15, tr * .75)), E((0, -L * .1, -tr * .55), 1, (W * .6, L * .32, tr * .4))], body, m2, P.get('res', .005), uv=.2)
    # neck + head
    nk = node('neck', body, (0, -L * .48, tr * .55), (P.get('neck_tilt', .5), 0, 0))
    sculpt('neck_m', [E((0, 0, P['nl'] * .45), 1, (W * .6, W * .65, P['nl'] * .55))], nk, m, P.get('res', .005), uv=.2)
    hd = node('head', nk, (0, -.0, P['nl']), (-P.get('neck_tilt', .5) + P.get('head_pitch', 0), 0, 0))
    hr = P['hr']; sl = P['snout']
    sculpt('head_m', [E((0, 0, 0), 1, (hr * .95, hr, hr * .9)), E((0, -hr * .6 - sl * .5, -hr * .3), 1, (hr * .5, sl * .7 + .001, hr * .42)), E((hr * .45, -hr * .3, -hr * .2), 1, (hr * .38, hr * .4, hr * .4)), E((-hr * .45, -hr * .3, -hr * .2), 1, (hr * .38, hr * .4, hr * .4))], hd, m, P.get('hres', .004), uv=.1)
    if P.get('muzzle_m'):
        sculpt('muzzle_m', [E((0, -hr * .7 - sl * .55, -hr * .38), 1, (hr * .46, sl * .62 + .001, hr * .32))], hd, P['muzzle_m'], P.get('hres', .004), uv=.1)
    sphere('nose', hr * .16, (0, -hr * .62 - sl * 1.15, -hr * .2), M_nose(), hd, 16, 10, (1.2, .8, .8))
    eyes = []
    for s in (-1, 1): eyes.append(eye(f'eye{s}', hd, (s * hr * .42, -hr * .72, hr * .12), hr * .16, P.get('iris')))
    ears = []
    for s in (-1, 1):
        en = node(f'ear{s}', hd, (s * hr * .55, hr * .05, hr * .7), (0, s * P.get('ear_splay', .3), 0))
        et = P['ear']
        if et == 'prick':
            sculpt(f'ear_m{s}', [E((0, 0, hr * .35), 1, (hr * .32, hr * .1, hr * .45)), E((0, -hr * .05, hr * .25), 1, (hr * .2, hr * .06, hr * .32), neg=True)], en, m, P.get('hres', .004), uv=.1)
            sculpt(f'ear_in{s}', [E((0, -hr * .07, hr * .3), 1, (hr * .17, hr * .03, hr * .3))], en, P.get('ear_in', mat('AN_EarIn', 0xe8b0a0, 0, .6)), P.get('hres', .004), uv=.1)
        elif et == 'floppy':
            en.location = (s * hr * .8, hr * .1, hr * .4)
            sculpt(f'ear_m{s}', [E((s * hr * .1, 0, -hr * .35), 1, (hr * .15, hr * .35, hr * .55))], en, P.get('ear_m', m), P.get('hres', .004), uv=.1)
        elif et == 'long':
            sculpt(f'ear_m{s}', [E((0, 0, hr * 1.1), 1, (hr * .3, hr * .12, hr * 1.1))], en, m, P.get('hres', .004), uv=.1)
            sculpt(f'ear_in{s}', [E((0, -hr * .09, hr * 1.1), 1, (hr * .18, hr * .04, hr * .9))], en, mat('AN_EarIn', 0xe8b0a0, 0, .6), P.get('hres', .004), uv=.1)
        ears.append(en)
    # legs: pivot at top, one sculpt each (thigh, shin, paw)
    legs = []
    lw = P['lw']
    for fy, sy in ((-1, -L * .33), (1, L * .3)):
        for sx in (-1, 1):
            lg = node(f'leg{fy}{sx}', body, (sx * W * .6, sy, -tr * .2))
            h = H - tr * .2
            el = [E((0, 0, -h * .2), 1, (lw * 1.5, lw * 1.8, h * .32)), E((0, fy * lw * .3, -h * .62), 1, (lw, lw, h * .35)), E((0, -lw * .6, -h + lw * .6), 1, (lw * 1.15, lw * 1.6, lw * .7))]
            sculpt(f'leg_m{fy}{sx}', el, lg, m if not P.get('socks') else m, P.get('res', .005), uv=.1)
            if P.get('socks'): sculpt(f'sock{fy}{sx}', [E((0, -lw * .6, -h + lw * .62), 1, (lw * 1.2, lw * 1.65, lw * .75))], lg, P['socks'], P.get('res', .005), uv=.1)
            if P.get('hoof'): cyl(f'hoof{fy}{sx}', lw * 1.05, lw * .9, (0, -lw * .1, -h), P['hoof'], lg, 16)
            legs.append((lg, fy, sx))
    # tail
    tl = node('tail', body, (0, L * .55, tr * .45))
    tt = P['tail']
    if tt == 'curl':
        pts = [Vector((0, 0, 0)), Vector((0, .04, .06)), Vector((0, .02, .12)), Vector((0, -.04, .13)), Vector((0, -.06, .09))]
        tube('tail_m', [p * P.get('ts', 1) for p in pts], .028 * P.get('ts', 1), m, tl, 10)
        sphere('tail_tip', .03 * P.get('ts', 1), tuple(pts[-1] * P.get('ts', 1)), m2, tl, 12, 8)
    elif tt == 'long':
        segs = []
        par = tl
        for k in range(6):
            s = node(f'tseg{k}', par, (0, 0, 0) if k == 0 else (0, .036, .0))
            sculpt(f'tseg_m{k}', [E((0, .02, 0), 1, (.014 - k * .001, .034, .014 - k * .001))], s, m if k < 5 else P.get('tail_tip_m', m), .003, uv=.05)
            segs.append(s); par = s
        P['_tsegs'] = segs
    elif tt == 'stub':
        sculpt('tail_m', [E((0, .02, .0), 1, (.03, .03, .03))], tl, m, .004, uv=.05)
    elif tt == 'puff':
        sculpt('tail_m', [E((0, .02, .02), 1, (.045, .045, .045))], tl, m2, .004, uv=.05)
    elif tt == 'horse':
        for k in range(14):
            a = (k - 7) * .02
            tube(f'tail_hair{k}', [Vector((a, 0, 0)), Vector((a * 1.5, .12, -.2)), Vector((a * 2.5, .14, -.55 - (k % 3) * .04))], .012, P['mane_m'], tl, 6)
    return dict(root=root, body=body, neck=nk, head=hd, legs=legs, tail=tl, ears=ears, eyes=eyes, tsegs=P.get('_tsegs'))

def walk(R, D, cycles, swing=.45, bob=.015, H=None, clipname='walk', tail_wag=.35, travel=0.0):
    n = 24
    for lg, fy, sx in R['legs']:
        ph = (0 if (fy * sx) > 0 else math.pi)
        clip(lg, clipname, 'rotation_euler', [(D * i / n, (swing * math.sin(2 * math.pi * cycles * i / n + ph), 0, 0)) for i in range(n + 1)])
    b = R['body']; z0 = b.location.z
    clip(b, clipname, 'location', [(D * i / n, (0, 0, z0 + bob * abs(math.sin(2 * math.pi * cycles * i / n)))) for i in range(n + 1)])
    clip(R['head'], clipname, 'rotation_euler', [(D * i / n, (R['head'].rotation_euler.x + .06 * math.sin(4 * math.pi * cycles * i / n), 0, .05 * math.sin(2 * math.pi * i / n))) for i in range(n + 1)])
    if R['tsegs']:
        for k, s in enumerate(R['tsegs']):
            clip(s, clipname, 'rotation_euler', [(D * i / n, (.25 if k == 0 else .1, 0, .25 * math.sin(2 * math.pi * i / n * 2 - k * .6))) for i in range(n + 1)])
    else:
        clip(R['tail'], clipname, 'rotation_euler', [(D * i / n, (0, 0, tail_wag * math.sin(2 * math.pi * cycles * 2 * i / n))) for i in range(n + 1)])
    if travel:
        clip(R['root'], clipname, 'location', [(0, (0, 0, 0)), (D, (0, -travel, 0))], linear=True)

def blink(eyes, clipname, D, times):
    for e in eyes:
        keys = [(0, (1, 1, 1))]
        for t in times: keys += [(t, (1, 1, 1)), (t + .05, (1, 1, .1)), (t + .12, (1, 1, 1))]
        keys.append((D, (1, 1, 1)))
        clip(e, clipname, 'scale', sorted(dict(keys).items()))

# ================================================================ 1. shiba
def hd_shiba(rt):
    m = fur('Shiba', 0xd8843a); w = fur('ShibaCream', 0xf6ead2)
    R = quad(rt, dict(L=.48, H=.3, W=.1, tr=.11, m=m, m2=w, chest=True, nl=.12, hr=.085, snout=.06, muzzle_m=w, ear='prick', ear_splay=.25, lw=.028, tail='curl', ts=1.1, socks=w, iris=None))
    torus('collar', .055, .008, (0, -.02, .04), mat('AN_Collar', 0xc81a2a, 0, .4), R['neck'], 24, 6, (.3, 0, 0))
    sphere('tag', .012, (0, -.07, .0), M_gold(), R['neck'], 12, 8, (1, .3, 1))
    D = 1.0
    walk(R, D, 1, .5, .012)
    blink(R['eyes'], 'walk', D, [.6])

# ================================================================ 2. corgi
def hd_corgi(rt):
    m = fur('Corgi', 0xe0903a); w = fur('CorgiWhite', 0xf8f4ec)
    R = quad(rt, dict(L=.52, H=.17, W=.12, tr=.12, m=m, m2=w, chest=True, nl=.1, hr=.095, snout=.07, muzzle_m=w, ear='prick', ear_splay=.4, lw=.03, tail='stub', socks=w))
    for e in R['ears']: e.scale = (1.3, 1, 1.35)
    D = .6
    walk(R, D, 1, .55, .02)
    clip(R['root'], 'walk', 'rotation_euler', [(D * i / 12, (0, 0, .04 * math.sin(2 * math.pi * i / 12 * 2))) for i in range(13)])

# ================================================================ 3. tabby cat
def hd_cat(rt):
    from a_props_hd3 import _tex
    def _tabby(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(196, 150, 96))
        rnd = random.Random(2)
        for k in range(26):
            y = k * H / 26 + rnd.uniform(-6, 6)
            pts = [(x, y + 10 * math.sin(x / 40 + k)) for x in range(0, W + 20, 20)]
            d.line(pts, fill=(110, 76, 42), width=rnd.randint(7, 14))
    tab = mat('AN_Tabby', 0xffffff, 0, .75, tex=_tex('hd_tabby.jpg', (512, 512), _tabby), ntex='carpet_gray_nrm.jpg', nstr=1.4)
    w = fur('CatWhite', 0xf6f0e6)
    R = quad(rt, dict(L=.36, H=.2, W=.065, tr=.075, m=tab, m2=w, chest=True, nl=.07, hr=.06, snout=.012, muzzle_m=w, ear='prick', ear_splay=.15, lw=.017, tail='long', tail_tip_m=tab, iris=0x9ac83a, res=.0035, hres=.003, socks=w))
    for s in (-1, 1):
        for k in range(3): stick(f'whisker{s}{k}', (s * .025, -.075, -.03 + k * .006), (s * .09, -.085, -.035 + k * .015), .0006, mat('AN_Whisker', 0xffffff, 0, .4), R['head'], 4)
    D = 1.2
    walk(R, D, 1, .45, .008)
    blink(R['eyes'], 'walk', D, [.8])

# ================================================================ 4. horse
def hd_horse(rt):
    m = mat('AN_Bay', 0x6a3418, 0, .35, coat=.3, ntex='leather_brown_nrm.jpg', nstr=.4)
    mane = mat('AN_Mane', 0x1a100a, 0, .6)
    R = quad(rt, dict(L=1.3, H=1.0, W=.24, tr=.32, m=m, chest=False, nl=.6, neck_tilt=.7, head_pitch=.75, hr=.13, snout=.3, ear='prick', ear_splay=.1, lw=.055, tail='horse', mane_m=mane, hoof=M_blackgloss(), res=.012, hres=.008, socks=fur('Sock', 0xf6f0e6, .8)))
    for e in R['ears']: e.scale = (.7, 1, 1.2)
    for k in range(16):   # mane along the neck
        t = k / 15
        tube(f'mane{k}', [Vector((0, .07, .1 + t * .55)), Vector((.03, .14, .05 + t * .5)), Vector((.06, .17, -.05 + t * .48))], .018, mane, R['neck'], 6)
    for k in range(5): tube(f'forelock{k}', [Vector(((k - 2) * .02, -.02, .12)), Vector(((k - 2) * .025, -.1, .05)), Vector(((k - 2) * .03, -.13, -.04))], .01, mane, R['head'], 5)
    # saddle & bridle
    sculpt('saddle', [E((0, -.05, .32), 1, (.26, .28, .06)), E((0, .12, .36), 1, (.15, .06, .06)), E((0, -.25, .36), 1, (.12, .05, .07))], R['body'], mat('AN_Saddle', 0x3a1a0a, 0, .45, coat=.4, ntex='leather_brown_nrm.jpg'), .01, uv=.2)
    for s in (-1, 1):
        stick(f'stirrup_strap{s}', (s * .27, -.05, .3), (s * .29, -.05, -.15), .01, mat('AN_Strap', 0x2a140a, 0, .5), R['body'], 6)
        torus(f'stirrup{s}', .05, .008, (s * .29, -.05, -.2), M_satin(), R['body'], 16, 4, (0, math.pi / 2, 0))
    D = 1.6
    walk(R, D, 1, .32, .02)

# ================================================================ 5. rabbit
def hd_rabbit(rt):
    m = fur('Bunny', 0xf6f2ec, 1.8); p = mat('AN_Pink', 0xf2a8b0, 0, .5)
    root = node('hop', rt, (0, 0, 0))
    body = node('torso', root, (0, 0, .11))
    sculpt('body_m', [E((0, .04, 0), 1, (.09, .12, .1)), E((0, -.06, .03), 1, (.07, .08, .08))], body, m, .004, uv=.1)
    hd = node('head', body, (0, -.12, .1))
    sculpt('head_m', [E((0, 0, 0), 1, (.065, .07, .06)), E((0, -.05, -.02), 1, (.045, .04, .035)), E((.03, -.03, -.02), 1, (.03, .03, .03)), E((-.03, -.03, -.02), 1, (.03, .03, .03))], hd, m, .003, uv=.05)
    sphere('nose', .008, (0, -.09, -.01), p, hd, 10, 6, (1.2, .8, 1))
    eyes = [eye(f'eye{s}', hd, (s * .04, -.045, .015), .012, 0xc81a3a) for s in (-1, 1)]
    ears = []
    for s in (-1, 1):
        en = node(f'ear{s}', hd, (s * .025, .02, .04), (-.2, s * .15, 0))
        sculpt(f'ear_m{s}', [E((0, 0, .08), 1, (.025, .012, .09))], en, m, .003, uv=.05)
        sculpt(f'ear_in{s}', [E((0, -.008, .08), 1, (.015, .005, .07))], en, p, .003, uv=.05)
        ears.append(en)
    hl = []
    for s in (-1, 1):
        h = node(f'hind{s}', body, (s * .06, .07, -.03))
        sculpt(f'hind_m{s}', [E((0, 0, 0), 1, (.035, .06, .055)), E((0, -.04, -.075), 1, (.025, .06, .015))], h, m, .003, uv=.05)
        hl.append(h)
        f = node(f'front{s}', body, (s * .04, -.08, -.04))
        sculpt(f'front_m{s}', [E((0, 0, -.03), 1, (.016, .018, .045))], f, m, .003, uv=.05)
        hl.append(f)
    sculpt('tail', [E((0, .16, .02), 1, (.03, .03, .03))], body, m, .003, uv=.05)
    for k in range(4): stick(f'whisk{k}', ((k % 2 - .5) * .02, -.085, -.015), ((k % 2 - .5) * .12, -.09, -.02 + (k // 2) * .015), .0005, mat('AN_Whisker', 0xffffff, 0, .4), hd, 4)
    D = 1.0
    clip(root, 'hop', 'location', [(0, (0, 0, 0)), (.2, (0, -.05, .0)), (.45, (0, -.15, .12)), (.7, (0, -.25, 0)), (D, (0, -.28, 0))])
    clip(body, 'hop', 'rotation_euler', [(0, (0, 0, 0)), (.2, (.2, 0, 0)), (.45, (-.15, 0, 0)), (.7, (.1, 0, 0)), (D, (0, 0, 0))])
    for k, h in enumerate(hl):
        hind = k % 2 == 0
        clip(h, 'hop', 'rotation_euler', [(0, (0, 0, 0)), (.2, (-.3 if hind else .2, 0, 0)), (.4, (.9 if hind else -.6, 0, 0)), (.7, (0, 0, 0)), (D, (0, 0, 0))])
    for e in ears:
        clip(e, 'hop', 'rotation_euler', [(0, e.rotation_euler[:]), (.45, (e.rotation_euler.x + .4, e.rotation_euler.y, 0)), (.75, (e.rotation_euler.x - .15, e.rotation_euler.y, 0)), (D, e.rotation_euler[:])])
    clip(hd, 'hop', 'rotation_euler', [(i * .1, (0, 0, 0) if i % 3 else (.05, 0, 0)) for i in range(11)])

# ================================================================ 6. hamster in wheel
def hd_hamster(rt):
    m = fur('Hamster', 0xe8a85a, 1.8); w = fur('HamWhite', 0xf8f2e8, 1.8)
    rbox('cage_base', (.5, .35, .06), (0, 0, .03), mat('HM_Base', 0x5ac8e8, 0, .3, coat=.5), rt, .02)
    rbox('bedding', (.48, .33, .015), (0, 0, .065), mat('HM_Bedding', 0xe8d8b0, 0, .95, ntex='sand_nrm.jpg', nstr=2), rt, .005)
    for k in range(14):
        x = -.24 + k * .037
        stick(f'bar_f{k}', (x, -.17, .06), (x, -.17, .4), .002, M_satin(), rt, 4)
        stick(f'bar_b{k}', (x, .17, .06), (x, .17, .4), .002, M_satin(), rt, 4)
    for k in range(10):
        y = -.17 + k * .038
        stick(f'bar_l{k}', (-.24, y, .06), (-.24, y, .4), .002, M_satin(), rt, 4)
        stick(f'bar_r{k}', (.24, y, .06), (.24, y, .4), .002, M_satin(), rt, 4)
    rbox('roof', (.5, .35, .015), (0, 0, .41), mat('HM_Base', 0x5ac8e8, 0, .3, coat=.5), rt, .006)
    # wheel
    stand = node('wheel_stand', rt, (.08, .0, .07))
    stick('wheel_post', (0, .06, 0), (0, .06, .12), .006, mat('HM_Pink', 0xf28ac8, 0, .3), stand, 8)
    wh = node('wheel', stand, (0, 0, .12))
    for s in (-1, 1): torus(f'rim{s}', .1, .005, (0, s * .03, 0), mat('HM_Pink', 0xf28ac8, 0, .3), wh, 40, 6, (math.pi / 2, 0, 0))
    for k in range(24):
        a = 2 * math.pi * k / 24
        stick(f'rung{k}', (math.cos(a) * .1, -.03, math.sin(a) * .1), (math.cos(a) * .1, .03, math.sin(a) * .1), .002, M_satin(), wh, 4)
    for k in range(6):
        a = 2 * math.pi * k / 6; stick(f'spoke{k}', (0, .03, 0), (math.cos(a) * .1, .03, math.sin(a) * .1), .003, mat('HM_Pink', 0xf28ac8, 0, .3), wh, 4)
    # hamster at the bottom of the wheel, running
    hm = node('hamster', stand, (0, 0, .07), (0, 0, math.pi / 2))
    sculpt('ham_body', [E((0, 0, 0), 1, (.03, .045, .032)), E((0, -.035, .008), 1, (.026, .026, .026))], hm, m, .0022, uv=.03)
    sculpt('ham_belly', [E((0, -.01, -.012), 1, (.022, .035, .02))], hm, w, .0022, uv=.03)
    for s in (-1, 1):
        eye(f'heye{s}', hm, (s * .014, -.054, .016), .005)
        sculpt(f'hear{s}', [E((s * .017, -.03, .034), 1, (.01, .004, .01))], hm, mat('AN_EarIn', 0xe8b0a0, 0, .6), .002, uv=.02)
    sphere('hnose', .004, (0, -.06, .006), mat('AN_Pink', 0xf2a8b0, 0, .5), hm, 8, 6)
    feet = []
    for fy in (-1, 1):
        for sx in (-1, 1):
            f = node(f'hfoot{fy}{sx}', hm, (sx * .015, fy * .025, -.025))
            sphere(f'hfoot_m{fy}{sx}', .006, (0, 0, -.004), mat('AN_Pink', 0xf2a8b0, 0, .5), f, 8, 6, (1, 1.4, .6))
            feet.append((f, fy * sx))
    lathe('bowl', [(0, 0), (.03, 0), (.04, .02), (.037, .02), (.028, .003), (0, .003)], (-.15, -.06, .072), mat('HM_Bowl', 0xf2c21a, 0, .3, coat=.6), rt, 24)
    for k in range(10): sphere(f'seed{k}', .005, (-.15 + random.Random(k).uniform(-.02, .02), -.06 + random.Random(k + 3).uniform(-.02, .02), .085), mat('HM_Seed', 0x3a3a2a, 0, .5), rt, 6, 4, (1, .6, .5))
    stick('bottle_spout', (-.2, .165, .2), (-.18, .12, .14), .004, M_satin(), rt, 6)
    cyl('bottle', .025, .15, (-.2, .19, .2), mat('HM_Bottle', 0xd8f0ff, 0, .05, transm=.8), rt, 24)
    D = 1.0
    clip(wh, 'run', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 2 * math.pi, 0))], linear=True)
    for f, ph in feet:
        clip(f, 'run', 'rotation_euler', [(D * i / 16, (.7 * math.sin(2 * math.pi * 4 * i / 16 + (0 if ph > 0 else math.pi)), 0, 0)) for i in range(17)])
    clip(hm, 'run', 'location', [(D * i / 16, (0, 0, .07 + .004 * abs(math.sin(2 * math.pi * 4 * i / 16)))) for i in range(17)])

# ================================================================ birds
def bird(rt, name, P):
    m, m2 = P['m'], P.get('m2', P['m'])
    b = node(name, rt, P.get('loc', (0, 0, 0)), P.get('rot', (0, 0, 0)))
    bd = node(name + '_body', b, (0, 0, P['H']))
    s = P['s']
    sculpt(name + '_torso', [E((0, 0, 0), 1, (s * .55, s * .8, s * .6)), E((0, -s * .35, s * .25), 1, (s * .45, s * .45, s * .5))], bd, m, P.get('res', .004), uv=.05)
    if P.get('belly'): sculpt(name + '_belly', [E((0, -s * .25, -s * .1), 1, (s * .42, s * .55, s * .5))], bd, m2, P.get('res', .004), uv=.05)
    hd = node(name + '_head', bd, (0, -s * .55, s * .7))
    sculpt(name + '_head_m', [E((0, 0, 0), 1, (s * .38, s * .4, s * .38))], hd, P.get('head_m', m), P.get('res', .004), uv=.05)
    bk = P['beak_m']
    cyl(name + '_beak_u', s * .12, s * P.get('beak_l', .35), (0, -s * .3, -s * .02), bk, hd, 12, r2=.0005, rot=(math.pi / 2 + P.get('beak_curve', 0), 0, 0))
    eyes = [eye(f'{name}_eye{k}', hd, (k * s * .28, -s * .18, s * .1), s * .07, P.get('iris')) for k in (-1, 1)]
    wings = []
    for k in (-1, 1):
        w = node(f'{name}_wing{k}', bd, (k * s * .42, -s * .2, s * .28))
        sculpt(f'{name}_wing_m{k}', [E((k * s * .02, s * .38, -s * .08), 1, (s * .09, s * .58, s * .3), (-.2, 0, 0))], w, P.get('wing_m', m), P.get('res', .004), uv=.05)
        wings.append(w)
    tail = node(name + '_tail', bd, (0, s * .7, s * .05))
    sculpt(name + '_tail_m', [E((0, s * .3, -s * .05), 1, (s * .25, s * .45, s * .06), (.3, 0, 0))], tail, P.get('tail_m', m), P.get('res', .004), uv=.05)
    legs = []
    for k in (-1, 1):
        lg = node(f'{name}_leg{k}', bd, (k * s * .2, 0, -s * .45))
        stick(f'{name}_shank{k}', (0, 0, 0), (0, 0, -(P['H'] - s * .45)), s * .04, P['leg_m'], lg, 6)
        for t in (-.6, 0, .6): stick(f'{name}_toe{k}{t}', (0, 0, -(P['H'] - s * .45)), (math.sin(t) * s * .25, -math.cos(t) * s * .25, -(P['H'] - s * .45) - .002), s * .03, P['leg_m'], lg, 4)
        legs.append(lg)
    return dict(root=b, body=bd, head=hd, wings=wings, tail=tail, legs=legs, eyes=eyes)

def hd_parrot(rt):
    stick('perch_post', (0, 0, 0), (0, 0, .9), .015, M_walnut(), rt, 10)
    lathe('perch_base', [(0, 0), (.2, 0), (.19, .03), (0, .04)], (0, 0, 0), M_walnut(), rt, 32)
    stick('perch_bar', (-.2, 0, .9), (.2, 0, .9), .014, M_walnut(), rt, 10)
    for s in (-1, 1): lathe(f'cup{s}', [(0, 0), (.04, 0), (.05, .04), (0, .04)], (s * .22, 0, .9), mat('PR_Cup', 0xf2f2f2, 0, .3, coat=.6), rt, 24)
    B = bird(rt, 'parrot', dict(loc=(0, 0, .914), H=.06, s=.12, m=mat('PR_Red', 0xd81a1a, 0, .4, coat=.3, ntex='carpet_gray_nrm.jpg', nstr=.8), wing_m=mat('PR_Wing', 0x1a6ad8, 0, .4, coat=.3, ntex='carpet_gray_nrm.jpg'), tail_m=mat('PR_Tail', 0x1a6ad8, 0, .4), head_m=mat('PR_Red', 0xd81a1a, 0, .4, coat=.3), beak_m=mat('PR_Beak', 0xf2ead8, 0, .3, coat=.4), beak_l=.4, beak_curve=.9, leg_m=mat('PR_Leg', 0x5a5a5a, 0, .6), iris=0xf2e8c8))
    B['body'].rotation_euler = (-.4, 0, 0)
    B['tail'].scale = (1, 1.8, 1)
    for k, w in enumerate(B['wings']):
        sculpt(f'wing_yellow{k}', [E(((k * 2 - 1) * .012, .03, .0), 1, (.012, .04, .025))], w, mat('PR_Yellow', 0xf2c21a, 0, .4), .004, uv=.05)
    sphere('face_patch', .035, (0, -.045, -.005), mat('PR_Face', 0xf6f2ea, 0, .5), B['head'], 12, 8, (1.1, .6, .9))
    D = 2.0
    for k, w in enumerate(B['wings']):
        sg = -1 if k == 0 else 1
        clip(w, 'flap', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0))] + [(.6 + i * .08, (0, sg * (1.2 if i % 2 == 0 else -.2), 0)) for i in range(8)] + [(1.3, (0, 0, 0)), (D, (0, 0, 0))])
    clip(B['head'], 'flap', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, .5, 0)), (.55, (0, .5, 0)), (.6, (0, 0, 0)), (1.5, (0, -.4, .3)), (1.8, (0, -.4, .3)), (D, (0, 0, 0))])
    blink(B['eyes'], 'flap', D, [.4, 1.6])

def hd_pigeon(rt):
    grey = mat('PG_Grey', 0x8a8e98, 0, .55, ntex='carpet_gray_nrm.jpg', nstr=.8)
    neck = mat('PG_Neck', 0x3a6a6a, .4, .3, coat=.6)
    B = bird(rt, 'pigeon', dict(H=.07, s=.11, m=grey, head_m=mat('PG_Head', 0x5a5e6a, 0, .5), wing_m=mat('PG_Wing', 0xa8acb6, 0, .55, ntex='carpet_gray_nrm.jpg'), tail_m=mat('PG_TailD', 0x3a3a42, 0, .5), beak_m=mat('PG_Beak', 0x2a2a2a, 0, .5), beak_l=.25, leg_m=mat('PG_Leg', 0xd84a5a, 0, .5), iris=0xf28a1a))
    sculpt('neck_sheen', [E((0, -.05, .05), 1, (.045, .035, .04))], B['body'], neck, .003, uv=.05)
    for k, w in enumerate(B['wings']):
        for j in range(2): rbox(f'bar{k}{j}', (.004, .025, .008), ((k * 2 - 1) * .013, .035 + j * .022, -.005), mat('PG_Bar', 0x1a1a1e, 0, .5), w, .002)
    for k in range(12): sphere(f'crumb{k}', .005, (random.Random(k).uniform(-.15, .15), -.15 + random.Random(k + 1).uniform(-.08, .08), .003), mat('PG_Crumb', 0xe8c890, 0, .8), rt, 6, 4, (1, 1, .6))
    D = 1.6
    clip(B['body'], 'peck', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.4, (.7, 0, 0)), (.5, (0, 0, 0)), (.9, (0, 0, 0)), (1.0, (.7, 0, 0)), (1.1, (0, 0, 0)), (D, (0, 0, 0))])
    clip(B['head'], 'peck', 'location', [(i * .1, (0, -.06 + (.012 if i % 4 < 2 else 0), .077)) for i in range(17)])
    clip(B['root'], 'peck', 'location', [(0, (0, 0, 0)), (D, (0, -.12, 0))])
    for k, lg in enumerate(B['legs']):
        clip(lg, 'peck', 'rotation_euler', [(i * .1, (.35 * math.sin(i * 1.6 + k * math.pi), 0, 0)) for i in range(17)])

def hd_penguin(rt):
    blk = mat('PN_Black', 0x1a1c24, 0, .35, coat=.3, ntex='carpet_gray_nrm.jpg', nstr=.4)
    wht = mat('PN_White', 0xf6f6f2, 0, .45, ntex='carpet_gray_nrm.jpg', nstr=.4)
    p = node('penguin', rt, (0, 0, 0))
    sculpt('pn_body', [E((0, 0, .3), 1, (.15, .14, .26)), E((0, -.01, .57), 1, (.1, .1, .1))], p, blk, .005, uv=.1)
    sculpt('pn_belly', [E((0, -.04, .28), 1, (.13, .12, .22)), E((0, -.06, .52), 1, (.07, .06, .06))], p, wht, .005, uv=.1)
    for s in (-1, 1):
        sculpt(f'pn_cheek{s}', [E((s * .05, -.07, .58), 1, (.03, .02, .03))], p, mat('PN_Yellow', 0xf2c21a, 0, .4), .004, uv=.05)
        eye(f'pn_eye{s}', p, (s * .045, -.085, .6), .012)
    cyl('pn_beak', .022, .08, (0, -.085, .56), mat('PN_Beak', 0xe85a1a, 0, .3, coat=.4), p, 12, r2=.001, rot=(math.pi / 2 + .15, 0, 0))
    fl = []
    for s in (-1, 1):
        f = node(f'flipper{s}', p, (s * .14, 0, .42))
        sculpt(f'flipper_m{s}', [E((s * .02, 0, -.12), 1, (.02, .06, .13))], f, blk, .004, uv=.05)
        fl.append(f)
        sculpt(f'foot{s}', [E((s * .06, -.06, .01), 1, (.04, .06, .012))], p, mat('PN_Foot', 0xe8801a, 0, .5), .004, uv=.05)
    D = 1.0
    clip(p, 'waddle', 'rotation_euler', [(D * i / 8, (0, .12 * math.sin(2 * math.pi * i / 8), .08 * math.sin(2 * math.pi * i / 8))) for i in range(9)])
    clip(p, 'waddle', 'location', [(D * i / 8, (0, -.1 * i / 8, .01 * abs(math.sin(2 * math.pi * i / 8)))) for i in range(9)])
    for k, f in enumerate(fl):
        s = -1 if k == 0 else 1
        clip(f, 'waddle', 'rotation_euler', [(D * i / 8, (0, s * (.3 + .25 * math.sin(2 * math.pi * i / 8 * 2)), 0)) for i in range(9)])

def hd_owl(rt):
    brown = mat('OW_Brown', 0x8a6040, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=1.5)
    cream = mat('OW_Cream', 0xe8d8b8, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=1.5)
    stick('branch', (-.3, 0, .4), (.3, .02, .42), .025, mat('OW_Bark', 0x4a3424, 0, .9, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=2), rt, 10)
    for k in range(3): stick(f'twig{k}', (-.2 + k * .2, 0, .41), (-.25 + k * .22, -.05, .52), .008, mat('OW_Bark', 0x4a3424, 0, .9), rt, 6)
    o = node('owl', rt, (0, 0, .435))
    sculpt('ow_body', [E((0, 0, .12), 1, (.1, .09, .14))], o, brown, .004, uv=.1)
    sculpt('ow_chest', [E((0, -.04, .1), 1, (.07, .06, .1))], o, cream, .004, uv=.1)
    for k in range(10): sphere(f'spot{k}', .006, ((k % 3 - 1) * .03, -.098, .05 + (k // 3) * .03), brown, o, 6, 4, (1, .4, 1.4))
    hd = node('ow_head', o, (0, 0, .26))
    sculpt('ow_head_m', [E((0, 0, 0), 1, (.1, .085, .08))], hd, brown, .004, uv=.1)
    for s in (-1, 1):
        sculpt(f'ow_disc{s}', [E((s * .045, -.06, 0), 1, (.045, .02, .045))], hd, cream, .003, uv=.05)
        sculpt(f'ow_tuft{s}', [E((s * .07, 0, .08), 1, (.018, .015, .04), (0, s * .4, 0))], hd, brown, .003, uv=.05)
    eyes = [eye(f'ow_eye{s}', hd, (s * .045, -.075, .005), .022, 0xf2a81a) for s in (-1, 1)]
    cyl('ow_beak', .012, .03, (0, -.082, -.02), mat('OW_Beak', 0x3a3a3a, 0, .4), hd, 10, r2=.001, rot=(math.pi / 2 + 1.2, 0, 0))
    for s in (-1, 1):
        sculpt(f'ow_wing{s}', [E((s * .095, .01, .12), 1, (.025, .07, .12))], o, brown, .004, uv=.05)
        for t in (-.4, 0, .4): stick(f'talon{s}{t}', (s * .035, 0, .0), (s * .035 + math.sin(t) * .02, -.025, -.012), .004, mat('OW_Talon', 0x2a2a2a, 0, .4), o, 4)
    D = 3.0
    clip(hd, 'look', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.1, (0, 0, 2.6)), (1.8, (0, 0, 2.6)), (2.3, (0, .2, 0)), (D, (0, 0, 0))])
    blink(eyes, 'look', D, [.3, 2.5])

def hd_goldfish(rt):
    lathe('bowl', [(0, 0), (.09, 0), (.15, .06), (.17, .14), (.14, .24), (.11, .27), (.115, .28), (.105, .28), (.13, .24), (.16, .14), (.14, .065), (.085, .008), (0, .008)], (0, 0, 0), mat('GF_Glass', 0xffffff, 0, .0, transm=1, ior=1.45), rt, 64)
    lathe('water', [(0, .008), (.085, .008), (.14, .065), (.155, .14), (.14, .21), (0, .21)], (0, 0, 0), mat('GF_Water', 0xd8f0ff, 0, .02, transm=.95, ior=1.33), rt, 64)
    for k in range(40): sphere(f'gravel{k}', .012, (random.Random(k).uniform(-.08, .08), random.Random(k + 7).uniform(-.08, .08), .016), mat(f'GF_Gravel{k % 3}', [0xd8a8c8, 0x8ac8e8, 0xf2f2e8][k % 3], 0, .4, coat=.4), rt, 8, 6, (1, 1, .7))
    for k in range(3): tube(f'weed{k}', [Vector((.05 - k * .04, .05, .02)), Vector((.06 - k * .04, .04, .08)), Vector((.04 - k * .04, .06, .14))], .006, mat('GF_Weed', 0x3a8a3a, 0, .5), rt, 6)
    fishes = []
    for k in range(2):
        orb = node(f'orbit{k}', rt, (0, 0, .1 + k * .04))
        f = node(f'fish{k}', orb, (.07 + k * .02, 0, 0), (0, 0, 0))
        c = mat(f'GF_Orange{k}', [0xf27a1a, 0xf2f2e8][k], 0, .25, coat=.8)
        sculpt(f'fish_body{k}', [E((0, 0, 0), 1, (.014, .03, .02)), E((0, -.022, .002), 1, (.012, .015, .014))], f, c, .0022, uv=.02)
        tl = node(f'fish_tail{k}', f, (0, .03, 0))
        sculpt(f'fish_tail_m{k}', [E((0, .02, 0), 1, (.003, .022, .02))], tl, mat(f'GF_Fin{k}', [0xf2a85a, 0xf6f2ea][k], 0, .3, alpha=.8, transm=.3), .0018, uv=.02)
        for s in (-1, 1): sphere(f'feye{k}{s}', .004, (s * .011, -.025, .006), M_eye(), f, 8, 6)
        fishes.append((orb, tl, k))
    rbox('mat', (.4, .4, .006), (0, 0, -.003), mat('GF_Mat', 0x2a4a6a, 0, .8), rt, .004)
    D = 4.0
    for orb, tl, k in fishes:
        sg = 1 if k == 0 else -1
        clip(orb, 'swim', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, sg * 2 * math.pi))], linear=True)
        tl.parent.rotation_euler = (0, 0, 0 if sg > 0 else math.pi)
        clip(tl, 'swim', 'rotation_euler', [(i * .1, (0, 0, .5 * math.sin(i * 2.2))) for i in range(41)])

def hd_tortoise(rt):
    skin = mat('TT_Skin', 0x8a8a5a, 0, .6, ntex='leather_black_nrm.jpg', nstr=1.5)
    t = node('tortoise', rt, (0, 0, .0))
    shell = mat('TT_Shell', 0x6a4a24, 0, .35, coat=.5, ntex='stone_gray_nrm.jpg', nstr=.6)
    sculpt('shell', [E((0, 0, .08), 1, (.15, .2, .1))], t, shell, .005, uv=.1)
    for i in range(3):
        for j in range(3):
            x = (i - 1) * .08; y = (j - 1) * .1
            z = .08 + .1 * math.sqrt(max(0, 1 - (x / .15) ** 2 - (y / .2) ** 2)) - .005
            cyl(f'scute{i}{j}', .035, .008, (x, y, z), mat('TT_Scute', 0xa87a3a, 0, .35, coat=.5), t, 6)
    rbox('plastron', (.24, .32, .02), (0, 0, .04), mat('TT_Plastron', 0xc8a86a, 0, .6), t, .05)
    hd = node('t_head', t, (0, -.2, .07))
    sculpt('t_neck', [E((0, .02, 0), 1, (.03, .05, .03)), E((0, -.04, .015), 1, (.035, .04, .03))], hd, skin, .003, uv=.05)
    for s in (-1, 1): eye(f't_eye{s}', hd, (s * .025, -.055, .025), .006)
    legs = []
    for fy in (-1, 1):
        for sx in (-1, 1):
            lg = node(f't_leg{fy}{sx}', t, (sx * .12, fy * .13, .05))
            sculpt(f't_leg_m{fy}{sx}', [E((sx * .02, 0, -.02), 1, (.035, .035, .04)), E((sx * .03, -.01, -.045), 1, (.035, .04, .015))], lg, skin, .003, uv=.05)
            legs.append((lg, fy * sx))
    sculpt('t_tail', [E((0, .21, .05), 1, (.015, .03, .012))], t, skin, .003, uv=.05)
    for k in range(3): sculpt(f'lettuce{k}', [E((.1 - k * .03, -.35, .005), 1, (.05, .04, .006))], rt, mat('TT_Lettuce', 0x8ac83a, 0, .5, coat=.3), .003, uv=.05)
    D = 3.0
    clip(t, 'crawl', 'location', [(0, (0, 0, 0)), (D, (0, -.12, 0))], linear=True)
    clip(hd, 'crawl', 'location', [(0, (0, -.17, .06)), (.6, (0, -.22, .07)), (D, (0, -.22, .07))])
    for lg, ph in legs:
        clip(lg, 'crawl', 'rotation_euler', [(D * i / 12, (.35 * math.sin(2 * math.pi * 2 * i / 12 + (0 if ph > 0 else math.pi)), 0, 0)) for i in range(13)])

for _k in ('hd_shiba', 'hd_corgi', 'hd_cat', 'hd_horse', 'hd_rabbit', 'hd_hamster', 'hd_parrot', 'hd_pigeon', 'hd_penguin', 'hd_owl', 'hd_goldfish', 'hd_tortoise'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_hd_shiba': hd_shiba, 'ka_hd_corgi': hd_corgi, 'ka_hd_cat': hd_cat, 'ka_hd_horse': hd_horse, 'ka_hd_rabbit': hd_rabbit,
          'ka_hd_hamster': hd_hamster, 'ka_hd_parrot': hd_parrot, 'ka_hd_pigeon': hd_pigeon, 'ka_hd_penguin': hd_penguin, 'ka_hd_owl': hd_owl,
          'ka_hd_goldfish': hd_goldfish, 'ka_hd_tortoise': hd_tortoise}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
