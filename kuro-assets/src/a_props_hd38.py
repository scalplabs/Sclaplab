"""Props HD batch 38 (fish market / 수산시장): ice fish stall with price cards (a fish flops), live fish tank (fish swim, bubbles),
king crab on ice (legs twitch), live octopus plate (tentacles wiggle), hanging dial scale (needle swings with a fish),
rubber apron + boots on a hook (sway), styrofoam ice boxes (lid opens), clam basins (clams spit water),
fish filleting board (knife chops), market bulb lamps (swing, glow), sashimi platter (turns), ice cart with shovel (scoops).
All names and prices fictional (KURO).  run: python3 a_props_hd38.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd3 import _tex
from a_props_hd5 import puffs
from a_props_hd36 import plane_uv

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PI = math.pi

# ---------------------------------------------------------------- textures
def _mackerel(im, d):
    W, H = im.size
    for y in range(H):
        t = y / H; c = (int(40 + 150 * t), int(70 + 140 * t), int(80 + 140 * t)); d.line([(0, y), (W, y)], fill=c)
    r = random.Random(4)
    for k in range(26):
        x0 = r.uniform(0, W); pts = [(x0 + 18 * math.sin(i * .5 + k), i * 8) for i in range(int(H * .5 / 8))]
        d.line(pts, fill=(12, 26, 34), width=r.choice((3, 4, 5)))
def _hairtail(im, d):
    W, H = im.size
    for y in range(H):
        t = abs(y / H - .5) * 2; c = int(235 - 60 * t); d.line([(0, y), (W, y)], fill=(c, c, min(255, c + 12)))
    for x in range(0, W, 3): d.line([(x, 0), (x, H)], fill=(250, 250, 255) if x % 9 == 0 else None)
def _snapper(im, d):
    W, H = im.size
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(220 - 30 * t), int(80 + 110 * t), int(80 + 110 * t)))
    r = random.Random(9)
    for k in range(120): x, y = r.uniform(0, W), r.uniform(0, H * .6); d.ellipse([x, y, x + 6, y + 6], fill=(120, 180, 230))
def _price(text, sub, col=(200, 30, 30)):
    def f(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(252, 250, 240))
        d.rectangle([6, 6, W - 6, H - 6], outline=(30, 30, 30), width=4)
        d.text((W / 2, H * .34), text, font=ImageFont.truetype(FB, int(H * .26)), fill=(20, 20, 20), anchor='mm')
        d.text((W / 2, H * .72), sub, font=ImageFont.truetype(FB, int(H * .22)), fill=col, anchor='mm')
    return f
def _styro(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(244, 244, 240)); r = random.Random(2)
    for k in range(5000): x, y = r.uniform(0, W), r.uniform(0, H); c = r.randint(226, 250); d.point((x, y), fill=(c, c, c))
    d.text((W / 2, H / 2), 'KURO FRESH  -  JEJU', font=ImageFont.truetype(FB, int(H * .12)), fill=(30, 80, 170), anchor='mm')
def _sign(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(20, 60, 140))
    d.text((W / 2, H * .45), 'KURO SUSAN 37', font=ImageFont.truetype(FB, int(H * .38)), fill=(255, 240, 120), anchor='mm')
    d.text((W / 2, H * .84), 'FRESH FISH  /  SASHIMI', font=ImageFont.truetype(FR, int(H * .14)), fill=(255, 255, 255), anchor='mm')

def M_ice(): return mat('FM_Ice', 0xeef6ff, 0, .22, transm=.35, ior=1.31, coat=.5, ntex='stone_gray_nrm.jpg', nstr=.3)
def M_steel(): return mat('FM_Steel', 0xb8bcc0, .95, .28)
def M_redtub(): return mat('FM_RedTub', 0xc8281e, 0, .45, coat=.2)
def M_eyeball(): return mat('FM_Eye', 0x0a0a0a, 0, .05, coat=1)
def M_water(): return mat('FM_Water', 0xcfe8f2, 0, .02, transm=.95, ior=1.33)

def ice_bed(name, size, loc, parent, n=160, seed=1):
    """crushed ice: a slab plus scattered chunks"""
    w, d, h = size
    rbox(name, (w, d, h), loc, M_ice(), parent, .01)
    r = random.Random(seed); ice = M_ice()
    for k in range(n):
        s = r.uniform(.008, .02)
        sphere(f'{name}_c{k}', s * 1.3, (loc[0] + r.uniform(-w / 2 + .01, w / 2 - .01), loc[1] + r.uniform(-d / 2 + .01, d / 2 - .01), loc[2] + h / 2 + s * .3), ice, parent, 6, 4, (1, r.uniform(.7, 1.2), .6))

def fish(name, parent, L, tex_name, tex_fn, loc=(0, 0, 0), rot=(0, 0, 0), slim=1.0, deep=1.0, fin_col=0x5a6a70):
    """whole fish lying on its side along local +Y (head at -Y), with tail node for wagging"""
    f = node(name, parent, loc, rot)
    m = mat(f'FM_{tex_name}', 0xffffff, .2, .28, coat=.7, tex=_tex(tex_name + '.jpg', (512, 512), tex_fn))
    w = .085 * L * slim; h = .12 * L * deep
    sculpt(f'{name}_body', [E((0, -.22 * L, 0), 1, (w * .8, .2 * L, h * .85)), E((0, 0, 0), 1, (w, .3 * L, h)), E((0, .25 * L, 0), 1, (w * .55, .2 * L, h * .55)),
                            E((0, -.42 * L, -.01 * L), 1, (w * .6, .07 * L, h * .5))], f, m, max(.0015, L * .006), uv=L * .8)
    t = node(f'{name}_tail', f, (0, .42 * L, 0))
    fm = mat(f'FM_Fin_{name}', fin_col, .1, .4, alpha=.85)
    sculpt(f'{name}_tailfin', [E((0, .06 * L, .045 * L), 1, (w * .12, .07 * L, .05 * L), (-.5, 0, 0)), E((0, .06 * L, -.045 * L), 1, (w * .12, .07 * L, .05 * L), (.5, 0, 0))], t, fm, max(.0012, L * .004), uv=L)
    sculpt(f'{name}_dorsal', [E((0, -.05 * L, h * .95), 1, (w * .1, .16 * L, .035 * L))], f, fm, max(.0012, L * .004), uv=L)
    for s in (-1, 1):
        sphere(f'{name}_eye{s}', .022 * L, (s * w * .62, -.42 * L, .02 * L), M_eyeball(), f, 10, 8)
        sphere(f'{name}_iris{s}', .03 * L, (s * w * .58, -.42 * L, .02 * L), mat('FM_Iris', 0xd8c890, .4, .3), f, 10, 8, (.5, 1, 1))
    return f, t

# ================================================================ 1. ice fish stall
def fish_stall(rt):
    st = M_steel()
    box('table', (1.4, .8, .05), (0, 0, .78), st, rt)
    for x in (-.65, .65):
        for y in (-.35, .35): stick(f'leg{x}{y}', (x, y, 0), (x, y, .78), .02, st, rt, 10)
    rbox('tray', (1.36, .76, .06), (0, 0, .83), mat('FM_Tray', 0x2a4a8a, 0, .4), rt, .01)
    ice_bed('ice', (1.3, .7, .03), (0, 0, .85), rt, 220)
    fishes = [('mackerel', _mackerel, .32, 1, 1), ('hairtail', _hairtail, .55, .5, .45), ('snapper', _snapper, .36, 1.2, 1.4)]
    flop = None
    for i in range(12):
        nm, fn, L, sl, dp = fishes[(i // 4) % 3]
        x = -.48 + (i % 4) * .32 + (i // 4) * .03; y = -.2 + (i // 4) * .2
        f, t = fish(f'f{i}', rt, L, nm, fn, (x, y, .88), (0, PI / 2, PI / 2 + .25 * (-1) ** i), sl, dp)
        if i == 5: flop = (f, t)
    # price cards on picks
    for i, (txt, sub) in enumerate((('MACKEREL', '3 FOR 10,000'), ('HAIRTAIL', '15,000 K'), ('SNAPPER', '28,000 K'))):
        x = -.45 + i * .45
        stick(f'pick{i}', (x, -.3, .86), (x, -.3, 1.0), .003, M_walnut(), rt, 6)
        plane_uv(f'card{i}', .14, .08, (x, -.304, 1.0), mat(f'FM_Card{i}', 0xffffff, 0, .6, tex=_tex(f'fm_price{i}.jpg', (420, 240), _price(txt, sub))), rt)
    D = 2.0
    f, t = flop
    clip(f, 'flop', 'location', [(0, f.location[:]), (.15, (f.location[0], f.location[1], f.location[2] + .06)), (.32, f.location[:]), (D, f.location[:])])
    clip(f, 'flop', 'rotation_euler', [(0, f.rotation_euler[:]), (.15, (f.rotation_euler[0] + .5, f.rotation_euler[1], f.rotation_euler[2] + .3)), (.32, f.rotation_euler[:]), (D, f.rotation_euler[:])])
    clip(t, 'flop', 'rotation_euler', [(k * .08, (0, 0, .6 * math.sin(k * 1.9) * max(0, 1 - k * .08 / .6))) for k in range(26)])

# ================================================================ 2. live fish tank
def live_tank(rt):
    fr = M_steel()
    for x in (-.5, .5):
        for y in (-.25, .25): stick(f'leg{x}{y}', (x, y, 0), (x, y, .55), .018, fr, rt, 8)
    box('base', (1.04, .54, .04), (0, 0, .57), fr, rt)
    gl = mat('FM_TankGlass', 0xffffff, 0, 0, transm=1, ior=1.45, alpha=.35)
    for (sz, lc) in (((1.0, .01, .5), (0, -.25, .84)), ((1.0, .01, .5), (0, .25, .84)), ((.01, .5, .5), (-.5, 0, .84)), ((.01, .5, .5), (.5, 0, .84))):
        box('glass', sz, lc, gl, rt)
    box('water', (.98, .48, .42), (0, 0, .8), mat('FM_TankWater', 0xa8d8e8, 0, .02, transm=.9, ior=1.33, alpha=.55), rt)
    for k in range(30): sphere(f'peb{k}', .015, (random.Random(k).uniform(-.45, .45), random.Random(k + 3).uniform(-.2, .2), .6), mat('FM_Pebble', 0x8a8478, 0, .6), rt, 8, 6, (1, 1, .6))
    stick('pipe', (.42, .18, 1.12), (.42, .18, .62), .012, mat('FM_PipeBlue', 0x2a6ab0, 0, .4), rt, 10)
    rbox('pump', (.12, .08, .08), (.42, .18, 1.14), mat('FM_Pump', 0x222222, 0, .5), rt, .01)
    D = 4.0
    for k in range(4):
        orb = node(f'swim{k}', rt, (0, 0, .7 + k * .06))
        nm, fn = (('mackerel', _mackerel), ('snapper', _snapper))[k % 2]
        f, t = fish(f'tf{k}', orb, .22 - k * .015, nm, fn, (.28 - k * .03, 0, 0), (0, 0, PI / 2), 1, 1)
        sg = 1 if k % 2 == 0 else -1
        orb.scale = (1, .45, 1)
        clip(orb, 'swim', 'rotation_euler', [(0, (0, 0, k)), (D, (0, 0, k + sg * 2 * PI))], linear=True)
        clip(t, 'swim', 'rotation_euler', [(i * .1, (0, 0, .4 * math.sin(i * 2.6 + k))) for i in range(41)])
    for k in range(10):
        b = sphere(f'bub{k}', .006, (.42 + random.Random(k).uniform(-.02, .02), .18, .62), mat('FM_Bubble', 0xffffff, 0, 0, transm=1, ior=1.1), rt, 8, 6)
        t0 = D * k / 10
        clip(b, 'swim', 'location', [(0, (b.location.x, .18, .62 + ((0 - t0) % D) / D * .38)), (D - t0 - .001 if D - t0 > .01 else .01, (b.location.x, .18, 1.0)),
                                     (D - t0 if D - t0 > .02 else .02, (b.location.x, .18, .62)), (D, (b.location.x, .18, .62 + (1 - t0 / D) * .38))], linear=True)

# ================================================================ 3. king crab on ice
def king_crab(rt):
    rbox('tray', (.7, .5, .04), (0, 0, .02), mat('FM_TrayBlk', 0x1a1a1a, 0, .4), rt, .01)
    ice_bed('ice', (.66, .46, .02), (0, 0, .045), rt, 90, 3)
    shell = mat('FM_Crab', 0xc8401e, 0, .45, coat=.5, ntex='stone_gray_nrm.jpg', nstr=.8)
    c = node('crab', rt, (0, 0, .1))
    sculpt('carapace', [E((0, 0, 0), 1, (.09, .08, .035)), E((0, -.06, .0), 1, (.05, .03, .025))], c, shell, .003, uv=.1)
    for k in range(18):
        r = random.Random(k); a = r.uniform(0, 2 * PI); rr = r.uniform(.02, .07)
        sphere(f'spike{k}', .006, (math.cos(a) * rr, math.sin(a) * rr * .8, .03), shell, c, 6, 4, (1, 1, 1.6))
    legs = []
    for s in (-1, 1):
        for i in range(3):
            g = node(f'leg{s}{i}', c, (s * .07, -.03 + i * .035, 0), (0, 0, s * (.3 - i * .35)))
            p0 = Vector((0, 0, 0)); p1 = Vector((s * .14, 0, .03)); p2 = Vector((s * .28, 0, -.06))
            stick(f'lg_a{s}{i}', p0, p1, .013, shell, g, 10); stick(f'lg_b{s}{i}', p1, p2, .011, shell, g, 10)
            sphere(f'lg_j{s}{i}', .015, tuple(p1), shell, g, 10, 8)
            legs.append(g)
        cl = node(f'claw{s}', c, (s * .04, -.08, 0), (0, 0, s * -.5))
        stick(f'cl_a{s}', (0, 0, 0), (s * .02, -.12, .02), .015, shell, cl, 10)
        sculpt(f'cl_p{s}', [E((s * .02, -.15, .02), 1, (.022, .035, .018))], cl, shell, .002, uv=.1)
        legs.append(cl)
    for s in (-1, 1): stick(f'eyestalk{s}', (s * .015, -.085, .015), (s * .018, -.1, .035), .003, shell, c, 6); sphere(f'ceye{s}', .005, (s * .018, -.1, .037), M_eyeball(), c, 8, 6)
    D = 2.0
    for k, g in enumerate(legs):
        r0 = g.rotation_euler[:]
        clip(g, 'twitch', 'rotation_euler', [(i * D / 8, (r0[0] + .08 * math.sin(i * 1.7 + k), r0[1], r0[2] + .1 * math.sin(i * 2.1 + k * .7))) for i in range(9)])

# ================================================================ 4. live octopus plate (sannakji)
def octopus_plate(rt):
    lathe('plate', [(0, 0), (.14, 0), (.16, .015), (.17, .02), (.165, .022), (.15, .012), (0, .012)], (0, 0, 0), mat('FM_PlateW', 0xf6f4ee, 0, .15, coat=.6), rt, 64)
    sk = mat('FM_Octo', 0xd8a0a8, 0, .25, coat=.7, ntex='leather_black_nrm.jpg', nstr=.4)
    tents = []
    for k in range(9):
        a = 2 * PI * k / 9 + .2
        g = node(f'tent{k}', rt, (math.cos(a) * .03, math.sin(a) * .03, .02), (0, 0, a))
        els = []
        for j in range(12):
            t = j / 11; x = .012 + .105 * t; y = .014 * math.sin(t * 5 + k); rr = .011 * (1 - .78 * t)
            els.append(E((x, y, .004 + rr * .5), 1, (rr * 1.3, rr * 1.1, rr * .85)))
        sculpt(f'tm{k}', els, g, sk, .0012, uv=.05)
        for j in range(7): sphere(f'sucker{k}{j}', .0024 * (1 - j * .1), (.02 + j * .013, .014 * math.sin((.02 + j * .013 - .012) / .105 * 5 + k), .0012), mat('FM_Sucker', 0xf4dede, 0, .3), g, 6, 4, (1, 1, .5))
        tents.append(g)
    sculpt('octo_head', [E((0, 0, .02), 1, (.028, .03, .018))], rt, sk, .0015, uv=.05)
    sphere('sesame_oil', .03, (0, 0, .013), mat('FM_Oil', 0xc89a3a, 0, .05, coat=1, alpha=.6), rt, 20, 8, (1, 1, .08))
    for k in range(30): sphere(f'sesame{k}', .0018, (random.Random(k).uniform(-.08, .08), random.Random(k + 1).uniform(-.08, .08), .028), mat('FM_Sesame', 0xf2e6c8, 0, .5), rt, 6, 4, (1, .6, .5))
    lathe('dip', [(0, 0), (.035, 0), (.038, .03), (0, .03)], (.12, .1, 0), mat('FM_DipBowl', 0x2a2a2a, 0, .3), rt, 32)
    cyl('dip_sauce', .033, .004, (.12, .1, .024), mat('FM_Gochu', 0xb8301a, 0, .2, coat=.8), rt, 32)
    for s in (-1, 1): stick(f'chop{s}', (-.2, -.12 + s * .01, .02), (.02, -.04 + s * .006, .022), .003, M_brass(), rt, 8)
    D = 2.4
    for k, g in enumerate(tents):
        r0 = g.rotation_euler[2]
        clip(g, 'wiggle', 'rotation_euler', [(i * D / 12, (.12 * math.sin(i * 1.3 + k), .1 * math.sin(i * .9 + k * 2), r0 + .25 * math.sin(i * 1.1 + k))) for i in range(13)])

# ================================================================ 5. hanging dial scale with a fish
def dial_scale(rt):
    stick('hook_bar', (-.15, 0, 1.6), (.15, 0, 1.6), .01, M_steel(), rt, 10)
    torus('hook', .02, .004, (0, 0, 1.58), M_steel(), rt, 16, 6, (PI / 2, 0, 0))
    sc = node('scale', rt, (0, 0, 1.56))
    cyl('dial', .1, .04, (0, 0, -.12), mat('FM_DialRed', 0xc82a1e, 0, .35, coat=.4), sc, 48, rot=(PI / 2, 0, 0))
    def _face(im, d):
        W, H = im.size; d.ellipse([0, 0, W, H], fill=(250, 250, 244))
        for i in range(40):
            a = -PI * .8 + PI * 1.6 * i / 40; L = 30 if i % 5 == 0 else 14
            cx, cy = W / 2, H / 2; r = W / 2 - 16
            d.line([(cx + math.sin(a) * r, cy - math.cos(a) * r), (cx + math.sin(a) * (r - L), cy - math.cos(a) * (r - L))], fill=(20, 20, 20), width=4 if i % 5 == 0 else 2)
            if i % 10 == 0: d.text((cx + math.sin(a) * (r - 60), cy - math.cos(a) * (r - 60)), str(i // 10 * 5), font=ImageFont.truetype(FB, 34), fill=(20, 20, 20), anchor='mm')
        d.text((W / 2, H * .7), 'KURO kg', font=ImageFont.truetype(FB, 30), fill=(200, 30, 30), anchor='mm')
    plane_uv('face', .14, .14, (0, -.0415, -.12), mat('FM_DialFace', 0xffffff, 0, .4, tex=_tex('fm_dial.jpg', (512, 512), _face)), sc)
    cyl('glass', .086, .003, (0, -.042, -.12), M_glass(), sc, 48, rot=(PI / 2, 0, 0))
    nd = node('needle', sc, (0, -.0465, -.12))
    box('needle_m', (.004, .002, .075), (0, 0, .03), mat('FM_Needle', 0x101010, 0, .4), nd)
    cyl('hub', .008, .006, (0, -.042, -.12), M_brass(), sc, 16, rot=(PI / 2, 0, 0))
    stick('rod', (0, 0, -.22), (0, 0, -.3), .005, M_steel(), sc, 8)
    torus('rod_hook', .018, .003, (0, 0, -.31), M_steel(), sc, 16, 6, (PI / 2, 0, 0))
    lathe('pan', [(0, 0), (.16, 0), (.18, .04), (.175, .045), (.155, .006), (0, .006)], (0, 0, -.62), M_steel(), sc, 48)
    for k in range(3):
        a = 2 * PI * k / 3; stick(f'chain{k}', (0, 0, -.32), (math.cos(a) * .165, math.sin(a) * .165, -.58), .002, M_steel(), sc, 4)
    f, t = fish('weighed', sc, .4, 'snapper', _snapper, (0, 0, -.56), (0, PI / 2, .3), 1.2, 1.4)
    D = 3.0
    clip(nd, 'weigh', 'rotation_euler', [(0, (0, -2.4, 0)), (.3, (0, .9, 0)), (.7, (0, .2, 0)), (1.0, (0, .55, 0)), (1.3, (0, .38, 0)), (1.6, (0, .45, 0)), (D, (0, .45, 0))])
    clip(sc, 'weigh', 'rotation_euler', [(i * D / 12, (.04 * math.sin(i * 1.5) * max(0, 1 - i / 10), .03 * math.sin(i * 1.1), 0)) for i in range(13)])

# ================================================================ 6. rubber apron + boots on a hook
def apron_boots(rt):
    rbox('wall', (.8, .03, 1.6), (0, .1, .8), mat('FM_Tile', 0xffffff, 0, .25, tex='tile_white.jpg' if os.path.exists(os.path.join(TEX, 'tile_white.jpg')) else None, coat=.3), rt, .005)
    stick('peg', (0, .085, 1.5), (0, .02, 1.52), .01, M_steel(), rt, 8)
    ap = node('apron', rt, (0, .03, 1.5))
    rub = mat('FM_ApronRub', 0xe8c01a, 0, .35, coat=.4)
    bm = bmesh.new(); cols, rows = 14, 20
    for j in range(rows + 1):
        t = j / rows; w = .14 + .14 * min(1, t * 2.2)
        for i in range(cols + 1):
            u = i / cols - .5; bm.verts.new((u * 2 * w, -.01 * math.sin(PI * u * 2) * 0 - .02 * math.cos(u * 3) * t, -.08 - .85 * t))
    bm.verts.ensure_lookup_table()
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i; bm.faces.new((bm.verts[a], bm.verts[a + 1], bm.verts[a + cols + 2], bm.verts[a + cols + 1]))
    o = from_bm('apron_m', bm, rub, ap); solidify(o, .004); shade(o, True, 40)
    for s in (-1, 1): tube(f'strap{s}', [Vector((s * .13, -.005, -.08)), Vector((s * .05, -.01, .02)), Vector((0, -.012, .04))], .005, rub, ap, 6)
    for s in (-1, 1): stick(f'tie{s}', (s * .27, -.01, -.42), (s * .32, -.02, -.6), .006, rub, ap, 6)
    boot = mat('FM_BootRub', 0x1e1e1e, 0, .4, coat=.3)
    for s in (-1, 1):
        b = node(f'boot{s}', rt, (s * .12, -.08, 0), (0, 0, s * .15))
        lathe(f'shaft{s}', [(0, .03), (.055, .03), (.058, .36), (.06, .38), (0, .38)], (0, .05, 0), boot, b, 32)
        sculpt(f'foot{s}', [E((0, 0, .045), 1, (.055, .13, .05)), E((0, -.06, .03), 1, (.05, .08, .035))], b, boot, .004, uv=.2)
        rbox(f'sole{s}', (.11, .27, .02), (0, -.02, .01), mat('FM_BootSole', 0x5a3a20, 0, .8), b, .01)
        torus(f'cuff{s}', .058, .004, (0, .05, .375), mat('FM_BootCuff', 0xd8d8d8, 0, .5), b, 32, 6)
    D = 3.0
    clip(ap, 'sway', 'rotation_euler', [(0, (.06, 0, .05)), (D / 2, (-.04, 0, -.05)), (D, (.06, 0, .05))])

# ================================================================ 7. styrofoam ice boxes (lid opens)
def styro_boxes(rt):
    sm = mat('FM_Styro', 0xffffff, 0, .85, tex=_tex('fm_styro.jpg', (512, 256), _styro))
    for k in range(3):
        rbox(f'box{k}', (.6, .4, .28), (.02 * (k % 2), 0, .14 + k * .29), sm, rt, .015)
        rbox(f'lid{k}', (.62, .42, .03), (.02 * (k % 2), 0, .29 + k * .29), sm, rt, .01)
    o = node('open_box', rt, (.75, 0, 0))
    rbox('obox', (.6, .4, .28), (0, 0, .14), sm, o, .015)
    rbox('inner', (.54, .34, .02), (0, 0, .24), M_ice(), o, .004)
    for k in range(5):
        fish(f'sf{k}', o, .26, 'mackerel', _mackerel, (-.2 + k * .1, 0, .27), (0, PI / 2, .1 * k), 1, 1)
    for k in range(40): sphere(f'oice{k}', .015, (random.Random(k).uniform(-.26, .26), random.Random(k + 5).uniform(-.16, .16), .27), M_ice(), o, 6, 4, (1, 1, .6))
    hinge = node('hinge', o, (0, .21, .28))
    rbox('olid', (.62, .42, .03), (0, -.21, .015), sm, hinge, .01)
    D = 3.0
    clip(hinge, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.3, (-1.9, 0, 0)), (2.3, (-1.9, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 8. clam basins (clams spit water)
def clam_basins(rt):
    tub = M_redtub(); shell = mat('FM_Clam', 0x8a7a6a, 0, .4, coat=.4, ntex='stone_gray_nrm.jpg', nstr=.8)
    water = M_water()
    spit = mat('FM_Spit', 0xdff4ff, 0, .05, transm=.8, alpha=.7)
    jets = []
    for b, (x, y) in enumerate(((-.3, 0), (.3, 0), (0, .45))):
        g = node(f'basin{b}', rt, (x, y, 0))
        lathe(f'tub{b}', [(0, 0), (.2, 0), (.26, .16), (.27, .17), (.255, .165), (.19, .01), (0, .01)], (0, 0, 0), tub, g, 48)
        cyl(f'water{b}', .23, .01, (0, 0, .105), water, g, 48)
        r = random.Random(b)
        for k in range(26):
            a = r.uniform(0, 2 * PI); rr = r.uniform(0, .18)
            sphere(f'clam{b}_{k}', .022, (math.cos(a) * rr, math.sin(a) * rr, .115 + r.uniform(0, .015)), shell, g, 10, 6, (1, .8, .5))
        for k in range(2):
            a = r.uniform(0, 2 * PI); rr = r.uniform(.03, .15)
            j = node(f'jet{b}{k}', g, (math.cos(a) * rr, math.sin(a) * rr, .12))
            stick(f'jet_m{b}{k}', (0, 0, 0), (0, 0, .08), .003, spit, j, 6)
            jets.append(j)
    D = 2.0
    for k, j in enumerate(jets):
        t0 = (k * .37) % D
        clip(j, 'spit', 'scale', [(0, (1, 1, .01)), (t0, (1, 1, .01)), (min(D, t0 + .1), (1, 1, 1)), (min(D, t0 + .3), (1, 1, .01)), (D, (1, 1, .01))])

# ================================================================ 9. filleting board (knife chops)
def fillet_board(rt):
    rbox('board', (.6, .35, .05), (0, 0, .025), mat('FM_Board', 0xd8c8a0, 0, .6, tex='wood_pine_col.jpg'), rt, .008)
    f, t = fish('fillet_fish', rt, .45, 'snapper', _snapper, (-.03, .02, .08), (0, PI / 2, 0), 1.2, 1.2)
    for k in range(5):
        rbox(f'slice{k}', (.045, .1, .012), (.17 + k * .006, -.09 + k * .035, .056 + k * .003), mat('FM_SliceW', 0xf2d8cc, 0, .25, coat=.6), rt, .004, rot=(0, .2, .4))
    kn = node('knife', rt, (.12, -.02, .2))
    box('blade', (.004, .26, .05), (0, -.08, 0), M_chrome(), kn)
    rbox('handle', (.022, .12, .026), (0, .1, .01), M_walnut(), kn, .008)
    cyl('ferrule', .014, .02, (0, .035, .01), M_steel(), kn, 16, rot=(PI / 2, 0, 0))
    D = 1.2
    clip(kn, 'chop', 'location', [(0, (.12, -.02, .2)), (.25, (.12, -.02, .08)), (.4, (.12, -.02, .08)), (.7, (.14, -.02, .2)), (D, (.12, -.02, .2))])
    clip(kn, 'chop', 'rotation_euler', [(0, (-.3, 0, 0)), (.25, (0, 0, 0)), (.4, (0, 0, 0)), (.7, (-.3, 0, 0)), (D, (-.3, 0, 0))])

# ================================================================ 10. market bulb lamps + sign
def market_lamps(rt):
    sg = _tex('fm_sign.jpg', (1024, 300), _sign)
    rbox('sign', (1.8, .06, .5), (0, .05, 2.4), mat('FM_SignBoard', 0x204a8a, 0, .4), rt, .01)
    plane_uv('sign_face', 1.76, .46, (0, .019, 2.4), mat('FM_SignFace', 0xffffff, 0, .4, tex=sg, emit_tex=True, emit_s=1.4) if 'emit_tex' in mat.__code__.co_varnames else mat('FM_SignFace', 0xffffff, 0, .4, tex=sg), rt)
    stick('wire', (-.9, -.15, 2.1), (.9, -.15, 2.1), .004, M_blackmatte(), rt, 6)
    lamps = []
    for k in range(4):
        x = -.6 + k * .4
        g = node(f'lamp{k}', rt, (x, -.15, 2.1))
        stick(f'cord{k}', (0, 0, 0), (0, 0, -.35), .004, M_blackmatte(), g, 6)
        lathe(f'shade{k}', [(0, 0), (.03, 0), (.12, -.1), (.13, -.11), (.0, -.11)], (0, 0, -.35), mat('FM_Shade', 0xe8e8e4, .6, .35, double=True), g, 32, close_bot=False)
        sphere(f'bulb{k}', .035, (0, 0, -.47), mat('FM_Bulb', 0xffd8a0, 0, .2, emit=0xffc070, emit_s=18), g, 16, 12)
        try:
            bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); L = bpy.context.object; L.name = f'light{k}'
            L.data.energy = 25; L.data.color = (1, .78, .5); L.data.shadow_soft_size = .05; link(L, g); L.location = (0, 0, -.5)
        except Exception: pass
        lamps.append(g)
    D = 4.0
    for k, g in enumerate(lamps):
        clip(g, 'swing', 'rotation_euler', [(i * D / 8, (.08 * math.sin(i * PI / 4 + k), .06 * math.cos(i * PI / 4 + k * .5), 0)) for i in range(9)])

# ================================================================ 11. sashimi platter
def sashimi_platter(rt):
    lathe('plate', [(0, 0), (.2, 0), (.22, .02), (.24, .035), (.235, .038), (.21, .02), (0, .015)], (0, 0, 0), mat('FM_PlateBlk', 0x141414, 0, .12, coat=.8), rt, 64)
    pl = node('plat', rt, (0, 0, .015))
    rad = mat('FM_Radish', 0xf8f8f4, 0, .3, transm=.15)
    sculpt('radish', [E((-.02, 0, .012), 1, (.06, .06, .022))], pl, rad, .002, uv=.03)
    for k in range(40):
        r = random.Random(k); a = r.uniform(0, 2 * PI); rr = r.uniform(.01, .055)
        c = Vector((math.cos(a) * rr - .02, math.sin(a) * rr, .02 + .012 * (1 - rr / .06)))
        tube(f'rad_s{k}', [c, c + Vector((math.cos(a + 1) * .02, math.sin(a + 1) * .02, .004)), c + Vector((math.cos(a + 1.8) * .035, math.sin(a + 1.8) * .03, -.002))], .0011, rad, pl, 4)
    salmon = mat('FM_Salmon', 0xf0805a, 0, .25, coat=.7, tex=_tex('fm_salmon.jpg', (256, 256), lambda im, d: [d.line([(0, y), (256, y)], fill=(240, 128 + 40 * ((y // 18) % 2), 90 + 40 * ((y // 18) % 2)), width=1) for y in range(256)]))
    white = mat('FM_WhiteFish', 0xf4ece6, 0, .2, coat=.8, transm=.2)
    tuna = mat('FM_Tuna', 0xb8283a, 0, .25, coat=.6)
    for ring, (m, n, rr, z) in enumerate(((salmon, 9, .14, .012), (white, 10, .1, .018), (tuna, 7, .16, .01))):
        for k in range(n):
            a = 2 * PI * k / n + ring * .4
            if ring == 2 and not (PI * .6 < a % (2 * PI) < PI * 1.4): continue
            rbox(f'sl{ring}_{k}', (.05, .03, .008), (math.cos(a) * rr, math.sin(a) * rr, z + .01), m, pl, .004, rot=(.25, 0, a))
    sculpt('wasabi', [E((.12, .1, .015), 1, (.018, .015, .012))], pl, mat('FM_Wasabi', 0x8ab83a, 0, .6), .002, uv=.02)
    for k in range(3): sphere(f'lemon{k}', .022, (-.12 + k * .02, .12, .012), mat('FM_Lemon', 0xf2d23a, 0, .4, coat=.5), pl, 16, 8, (1, .3, 1))
    for k in range(4): sphere(f'perilla{k}', .04, (.06 * math.cos(k * 1.5), .06 * math.sin(k * 1.5) - .02, .006), mat('FM_Perilla', 0x2a6a24, 0, .5), pl, 12, 6, (1, .65, .08))
    D = 6.0
    clip(pl, 'turn', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * PI))], linear=True)

# ================================================================ 12. ice cart with shovel
def ice_cart(rt):
    st = M_steel()
    rbox('bin', (.8, .5, .45), (0, 0, .4), mat('FM_CartBlue', 0x2a5ab0, 0, .35, coat=.3), rt, .02)
    for (sz, lc) in (((.84, .03, .03), (0, -.255, .63)), ((.84, .03, .03), (0, .255, .63)), ((.03, .54, .03), (-.405, 0, .63)), ((.03, .54, .03), (.405, 0, .63))):
        rbox('rim', sz, lc, st, rt, .008)
    ice_bed('ice', (.74, .44, .03), (0, 0, .6), rt, 120, 7)
    for s in (-1, 1):
        for y in (-.2, .2):
            cyl(f'wheel{s}{y}', .07, .04, (s * .34, y, .07), M_rubber(), rt, 24, rot=(0, PI / 2, 0))
    stick('handle', (-.42, -.25, .62), (-.55, -.25, .9), .015, st, rt, 10); stick('handle2', (-.42, .25, .62), (-.55, .25, .9), .015, st, rt, 10)
    stick('handle_bar', (-.55, -.25, .9), (-.55, .25, .9), .016, M_rubber(), rt, 10)
    sh = node('shovel', rt, (.1, 0, .62))
    stick('sh_handle', (0, 0, .0), (-.3, 0, .45), .012, M_walnut(), sh, 10)
    rbox('sh_scoop', (.22, .2, .04), (.08, 0, -.04), st, sh, .01, rot=(0, .5, 0))
    scoop_ice = node('scoop_ice', sh, (.08, 0, -.01))
    for k in range(12): sphere(f'si{k}', .015, (random.Random(k).uniform(-.07, .07), random.Random(k + 2).uniform(-.07, .07), .0), M_ice(), scoop_ice, 6, 4, (1, 1, .6))
    D = 2.4
    clip(sh, 'scoop', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, .45, 0)), (1.0, (0, -.35, 0)), (1.6, (0, -.35, 0)), (D, (0, 0, 0))])
    clip(scoop_ice, 'scoop', 'scale', [(0, (.01, .01, .01)), (.5, (.01, .01, .01)), (.7, (1, 1, 1)), (1.5, (1, 1, 1)), (1.7, (.01, .01, .01)), (D, (.01, .01, .01))])

_NAMES = ('fish_stall', 'live_tank', 'king_crab', 'octopus_plate', 'dial_scale', 'apron_boots', 'styro_boxes', 'clam_basins', 'fillet_board',
          'market_lamps', 'sashimi_platter', 'ice_cart')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
