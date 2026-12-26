"""Walk-in sets for nightlife and luxury scenes.
ka_set_nightclub: KURO club (about 16 x 12 m): an LED-tile dance floor, a raised DJ booth with decks, mixer and an LED wall,
  a long backlit bar with bottle shelves and stools, curved VIP booths with tables, ice buckets and champagne, a mezzanine
  rail, moving-head lights, laser fans, speaker stacks, haze, and a neon logo.
  Clips: 'illuminate', 'floor' (dance-floor tiles change colour), 'lasers' (laser fans sweep), 'strobe', 'led_wall'.
ka_set_boutique: luxury boutique (about 10 x 7 m): polished stone floor, gold-trimmed wall shelves with handbags, shoes and
  boxes, glass jewellery counters with watches and rings, a centre display table, mannequins in dresses and a suit, a
  velvet sofa, a mirror, fitting-room curtains, a cash desk and the KURO MAISON logo.  Clips: 'illuminate', 'display'
  (counter glow and shelf lights fade up).
All names fictional (KURO).  run: python3 a_set_club_boutique.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow
from a_hero2 import sculpt, E, B, C

PI = math.pi
OFF = (.001, .001, .001)
NEON = [0xff2a8a, 0x2a8aff, 0x8a2aff, 0x2affd8, 0xffd82a]

def ledwall_tex(k):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(k)
        for y in range(H_):
            t = y / H_; d.line([(0, y), (W, y)], fill=(int(40 + 160 * abs(math.sin(t * 3 + k))), 20, int(120 + 120 * t)))
        for q in range(40):
            x = r.randint(0, W); c = (255, r.randint(60, 255), 255)
            d.line([(W / 2, H_), (x, 0)], fill=c, width=r.randint(2, 6))
        d.text((W / 2, H_ / 2), 'KURO', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 120), fill=(255, 255, 255), anchor='mm')
    return fn

def nightclub(rt):
    X0, X1, Y0, Y1, H = -8, 8, -6, 6, 5.0
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('NC_Floor', 0x141418, 0, .2, coat=.8), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('NC_Ceil', 0x08080a, 0, .9), rt)
    wm = mat('NC_Wall', 0x18181e, 0, .6)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, z1=H, m=wm, t=.2)
    # LED dance floor 6x6 tiles of .8m
    df = node('dancefloor', rt, (0, -.5, 0))
    tiles = {c: [] for c in range(3)}
    for i in range(8):
        for j in range(7):
            for c in range(3):
                col = NEON[(i + j + c) % 5]
                t = box(f'tile{i}{j}_{c}', (.76, .76, .02), (-2.8 + i * .8, -2.4 + j * .8, .012 + c * .0005), glow(f'NC_Tile{col:06x}', col, 1.1), df)
                if c: t.scale = OFF
                tiles[c].append(t)
    box('df_frame', (6.5, 5.7, .01), (0, 0, .002), M_blackgloss(), df)
    # DJ booth
    dj = node('dj', rt, (0, Y1 - 1.6, 0))
    box('dj_stage', (5.0, 2.6, .6), (0, .3, .3), mat('NC_Stage', 0x101014, 0, .4), dj)
    rbox('dj_desk', (2.6, .7, 1.1), (0, -.2, 1.15), M_blackgloss(), dj, .02)
    box('dj_desk_led', (2.6, .01, .05), (0, -.556, 1.2), glow('NC_DeskLED', 0x2a8aff, 8), dj)
    for s in (-1, 1):
        cyl(f'deck{s}', .17, .02, (s * .75, -.2, 1.71), M_satin(), dj, 32); cyl(f'platter{s}', .15, .01, (s * .75, -.2, 1.73), M_blackmatte(), dj, 32)
        rbox(f'deck_body{s}', (.5, .45, .05), (s * .75, -.2, 1.68), M_blackmatte(), dj, .01)
    rbox('mixer', (.4, .4, .07), (0, -.2, 1.7), M_blackmatte(), dj, .01)
    for q in range(12): cyl(f'knob{q}', .012, .02, (-.15 + (q % 4) * .1, -.35 + (q // 4) * .08, 1.74), M_chrome(), dj, 8)
    lw = node('ledwall', dj, (0, 1.5, 2.8))
    lws = []
    for v in range(2):
        tx = _tex(f'nc_led{v}.jpg', (1200, 500), ledwall_tex(v))
        o = plane_uv(f'ledwall{v}', 7.0, 2.9, (0, -v * .002, 0), mat(f'NC_LedWall{v}', 0xffffff, 0, .3, tex=tx, emit_tex=True, emit=0xffffff, emit_s=3.0), lw)
        if v: o.scale = OFF
        lws.append(o)
    for s in (-1, 1):
        sp = node(f'speaker{s}', rt, (s * 4.2, Y1 - 1.0, .6))
        for q in range(3):
            rbox(f'spk{s}{q}', (.9, .7, .8), (0, 0, .4 + q * .82), M_blackmatte(), sp, .02)
            for c_ in range(2): cyl(f'cone{s}{q}{c_}', .16 if c_ == 0 else .08, .02, (0, -.36, .55 + q * .82 - c_ * .32), mat('NC_Cone', 0x2a2a2e, .2, .5), sp, 24, rot=(PI / 2, 0, 0))
    # bar along the left wall
    bar = node('bar', rt, (X0 + 1.4, .5, 0), (0, 0, -PI / 2))
    rbox('bar_front', (7.0, .7, 1.1), (0, 0, .55), mat('NC_BarFront', 0x1a1a1e, .5, .3), bar, .02)
    box('bar_led', (7.0, .01, .04), (0, -.356, .15), glow('NC_BarLED', 0xff2a8a, 10), bar)
    box('bar_top', (7.2, .8, .05), (0, 0, 1.12), mat('NC_BarTop', 0xffffff, 0, .15, tex='marble_white_col.jpg', coat=.8), bar)
    box('back_shelf_glow', (6.8, .02, 1.8), (0, 1.3, 1.9), glow('NC_ShelfGlow', 0xffb860, 2.2), bar)
    bm = MB(); r_ = random.Random(3)
    for row in range(3):
        box(f'shelf{row}', (6.8, .3, .03), (0, 1.15, 1.2 + row * .55), mat('NC_Glass', 0xe8f2f4, 0, .02, transm=.9, alpha=.3), bar)
        x = -3.3
        while x < 3.3:
            h = r_.uniform(.25, .34); rr = r_.uniform(.035, .05); ci = r_.randrange(4)
            bm.cyl(rr, h * .7, (x, 1.15, 1.22 + row * .55), ci, 10); bm.cyl(rr, h * .2, (x, 1.15, 1.22 + row * .55 + h * .7), ci, 10, r2=rr * .3); x += rr * 2 + .03
    bm.done('bottles', [mat(f'NC_Bottle{c}', c, 0, .05, transm=.6, alpha=.8, coat=1) for c in (0x6a3a10, 0x2a6a3a, 0xd8e4e8, 0x8a1a2a)], bar)
    for q in range(7):
        st = node(f'bar_stool{q}', bar, (-3 + q * 1.0, -.75, 0))
        cyl(f'bst{q}_seat', .2, .06, (0, 0, .76), mat('NC_StoolSeat', 0x2a2a30, 0, .4, coat=.4), st, 20); cyl(f'bst{q}_post', .025, .74, (0, 0, .02), M_chrome(), st, 10); cyl(f'bst{q}_foot', .2, .02, (0, 0, 0), M_chrome(), st, 20)
    # VIP booths along the right wall
    vm = mat('NC_Velvet', 0x4a0a2a, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.6)
    for k, y in enumerate((-3.6, -.4, 2.6)):
        vb = node(f'vip{k}', rt, (X1 - 1.3, y, 0))
        torus(f'vip{k}_seat', .9, .3, (0, 0, .25), vm, vb, 32, 10, rot=(0, 0, PI / 2), arc=PI * 1.1, a0=-PI * .05) .scale = (1, 1, .9)
        torus(f'vip{k}_back', 1.15, .12, (0, 0, .75), vm, vb, 32, 8, rot=(0, 0, PI / 2), arc=PI * 1.1, a0=-PI * .05)
        cyl(f'vip{k}_table', .45, .04, (-.2, 0, .55), M_blackgloss(), vb, 32); cyl(f'vip{k}_tpost', .06, .53, (-.2, 0, .02), M_chrome(), vb, 12)
        lathe(f'vip{k}_bucket', [(0, 0), (.1, 0), (.13, .2), (.12, .2), (.09, .01), (0, .01)], (-.3, .15, .59), M_chrome(), vb, 20)
        lathe(f'vip{k}_champ', [(0, 0), (.04, 0), (.042, .2), (.014, .28), (.014, .34), (0, .34)], (-.3, .15, .62), mat('NC_Champ', 0x1a3a1a, 0, .1, coat=1), vb, 16).rotation_euler = (.25, 0, 0)
        for q in range(3): lathe(f'vip{k}_flute{q}', [(0, 0), (.03, 0), (.005, .01), (.005, .1), (.025, .15), (.03, .26), (0, .26)], (-.05 + q * .1, -.2, .59), mat('NC_Flute', 0xeef4f4, 0, .02, transm=.95, alpha=.3), vb, 14)
        box(f'vip{k}_glow', (.02, 2.0, .05), (.3, 0, .05), glow('NC_VipLED', 0x8a2aff, 6), vb)
    # mezzanine rail at the front
    box('mezz', (16, 2.0, .2), (0, Y0 + 1.0, 3.2), mat('NC_Mezz', 0x101014, 0, .4), rt)
    box('mezz_glass', (16, .03, 1.0), (0, Y0 + 2.0, 3.8), mat('NC_MezzGlass', 0xe8f2f4, 0, .02, transm=.9, alpha=.2), rt)
    box('mezz_led', (16, .02, .03), (0, Y0 + 2.0, 3.31), glow('NC_MezzLED', 0x2affd8, 8), rt)
    # moving heads + lasers
    rig = node('rig', rt)
    box('truss', (10, .3, .3), (0, -.5, H - .5), mat('NC_Truss', 0x3a3a3e, .7, .4), rig)
    heads = []
    for q in range(6):
        hd = node(f'mh{q}', rig, (-4 + q * 1.6, -.5, H - .7))
        rbox(f'mh{q}_yoke', (.25, .2, .2), (0, 0, 0), M_blackmatte(), hd, .02)
        beam = node(f'mh{q}_beam', hd, (0, 0, -.1))
        cyl(f'mh{q}_lens', .07, .01, (0, 0, -.05), glow(f'NC_MH{q}', NEON[q % 5], 25), beam, 16)
        cone = cyl(f'mh{q}_cone', .02, 4.0, (0, 0, -4.1), mat(f'NC_Beam{q}', NEON[q % 5], 0, .5, emit=NEON[q % 5], emit_s=.35, alpha=.025, double=True), beam, 16, r2=.6)
        heads.append(beam)
    lasers = []
    for s in (-1, 1):
        lz = node(f'laser{s}', rt, (s * 3.5, Y1 - .3, 4.2))
        rbox(f'laser{s}_box', (.3, .3, .15), (0, 0, 0), M_blackmatte(), lz, .02)
        fan = node(f'laser{s}_fan', lz, (0, -.15, 0))
        for q in range(9):
            a = -.6 + q * .15
            o = cyl(f'laser{s}_ray{q}', .004, 14, (0, 0, 0), glow('NC_Laser', 0x2aff4a, 30), fan, 4, rot=(PI / 2 + .15, 0, a))
        lasers.append(fan)
    sign('club_logo', ['KURO'], 3.0, .9, (0, Y0 + .11, 2.2), (6, 6, 8), (255, 42, 138), rt, rot=(0, 0, PI), res=(900, 270), emit=4.0)
    haze = plane_uv('haze', 14, 4, (0, 0, 2.5), mat('NC_Haze', 0xa0a0c0, 0, 1, alpha=.04, double=True), rt, rot=(PI / 2, 0, 0))
    lights = node('lights', rt)
    for i in range(5): cyl(f'dl{i}', .1, .01, (-6 + i * 3, Y0 + 3.2, H - .01), glow('NC_DL', 0xffe0c0, 6), lights, 16)
    strobe = box('strobe', (1.0, .2, .1), (0, -.5, H - .9), glow('NC_Strobe', 0xffffff, 60), rig); strobe.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for c in range(3):
        keys = []
        for q in range(8):
            t = q * .5; act = q % 3 == c
            keys += [(t, (1, 1, 1) if act else OFF), (t + .49, (1, 1, 1) if act else OFF)]
        for o in tiles[c]: clip(o, 'floor', 'scale', keys)
    for s, fan in zip((-1, 1), lasers):
        clip(fan, 'lasers', 'rotation_euler', [(0, (0, 0, 0)), (1, (.3 * s, 0, .4)), (2, (0, 0, 0)), (3, (-.3 * s, 0, -.4)), (4, (0, 0, 0))])
    for q, b in enumerate(heads):
        ph = q * .7
        clip(b, 'lasers', 'rotation_euler', [(t, (.5 * math.sin(t * 1.6 + ph), .5 * math.cos(t * 1.3 + ph), 0)) for t in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4)])
    sk = []
    for q in range(12):
        t = q * .33; sk += [(t, OFF), (t + .03, (1, 1, 1)), (t + .08, OFF)]
    clip(strobe, 'strobe', 'scale', [(0, OFF)] + sk + [(4.0, OFF)])
    clip(lws[0], 'led_wall', 'scale', [(0, (1, 1, 1)), (2, (1, 1, 1)), (2.01, OFF), (4, OFF)])
    clip(lws[1], 'led_wall', 'scale', [(0, OFF), (2, OFF), (2.01, (1, 1, 1)), (4, (1, 1, 1))])
    return rt

def handbag(name, parent, loc, col, s=1.0):
    g = node(name, parent, loc); m = mat(f'BQ_Leather{col:06x}', col, 0, .35, coat=.5)
    rbox(f'{name}_body', (.3 * s, .12 * s, .22 * s), (0, 0, .11 * s), m, g, .03 * s)
    torus(f'{name}_handle', .08 * s, .008 * s, (0, 0, .22 * s), m, g, 20, 6, rot=(PI / 2, 0, 0), arc=PI)
    box(f'{name}_clasp', (.05 * s, .01 * s, .03 * s), (0, -.062 * s, .17 * s), mat('BQ_Gold', 0xd0a850, .95, .2), g)
    return g

def mannequin(name, parent, loc, rz, dress_col, suit=False):
    g = node(name, parent, loc, (0, 0, rz))
    sk = mat('BQ_Mannequin', 0xf0ece4, 0, .3, coat=.5)
    cyl(f'{name}_base', .2, .02, (0, 0, 0), M_satin(), g, 24); stick(f'{name}_rod', (0, 0, 0), (0, 0, .9), .01, M_chrome(), g, 8)
    dm = mat(f'BQ_Dress{dress_col:06x}', dress_col, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.5)
    if suit:
        sculpt(f'{name}_torso', [E((0, 0, 1.35), .2, (1.0, .6, 1.4)), E((0, 0, 1.05), .17, (1.0, .6, 1.0))], g, dm, res=.012)
        for s in (-1, 1): sculpt(f'{name}_leg{s}', [C((s * .09, 0, .5), .075, .9, (0, PI / 2, 0))], g, dm, res=.012)
    else:
        sculpt(f'{name}_torso', [E((0, 0, 1.38), .17, (1.0, .6, 1.3)), E((0, 0, 1.15), .12, (1.0, .7, 1))], g, dm, res=.012)
        lathe(f'{name}_skirt', [(0, 1.12), (.15, 1.12), (.32, .25), (0, .25)], (0, 0, 0), dm, g, 32)
    sculpt(f'{name}_neck', [C((0, 0, 1.66), .045, .12)], g, sk, res=.012)
    sculpt(f'{name}_head', [E((0, 0, 1.82), .1, (.85, .95, 1.15))], g, sk, res=.012)
    for s in (-1, 1): sculpt(f'{name}_arm{s}', [C((s * .22, 0, 1.25), .04, .5, (0, PI / 2 + s * .12, 0))], g, dm if suit else sk, res=.012)
    return g

def boutique(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3.5, 3.5, 3.6
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('BQ_Floor', 0xffffff, 0, .08, tex='marble_white_col.jpg', coat=1), rt), 2.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('BQ_Ceil', 0xf8f6f0, 0, .9), rt)
    wm = mat('BQ_Wall', 0xe8dccc, 0, .6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(3.8, 6.2, 0, 3.0)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    gold = mat('BQ_Gold', 0xd0a850, .95, .2)
    shelf_lights = []
    # back wall niches with handbags
    for k in range(5):
        x = -4 + k * 2.0
        nk = node(f'niche{k}', rt, (x, Y1 - .25, 0))
        box(f'niche{k}_back', (1.6, .05, 2.6), (0, .2, 1.5), mat('BQ_NicheBack', 0x2a2420, 0, .5), nk)
        for s in (-1, 1): box(f'niche{k}_side{s}', (.04, .4, 2.6), (s * .8, 0, 1.5), gold, nk)
        for z in (.9, 1.7, 2.5):
            box(f'niche{k}_shelf{z}', (1.56, .4, .03), (0, 0, z), gold, nk)
            gl = box(f'niche{k}_light{z}', (1.5, .3, .005), (0, 0, z + .78 - .035 if z < 2.5 else z + .7), glow('BQ_ShelfLight', 0xfff0d0, 6), nk); gl.scale = OFF; shelf_lights.append(gl)
        cols = [0x1a1a1a, 0xc8a070, 0x8a1a1a, 0xf4f0e8, 0x2a3a5a, 0x5a3a2a]
        for i, z in enumerate((.92, 1.72)):
            handbag(f'bag{k}{i}', nk, (-.3 + i * .5 * 0, 0, z), cols[(k + i) % 6]) if False else None
            for j in range(2): handbag(f'bag{k}{i}{j}', nk, (-.35 + j * .7, 0, z), cols[(k * 2 + i + j) % 6], .9 + .2 * j)
        for j in range(3): rbox(f'box{k}{j}', (.3, .25, .12), (-.4 + j * .4, 0, 2.53 + .0), mat('BQ_Box', 0xf07a2a if (k + j) % 2 else 0x1a1a1a, 0, .4), nk, .005)
    # left wall shoes
    sh = node('shoe_wall', rt, (X0 + .25, 0, 0), (0, 0, PI / 2))
    box('sw_back', (4.0, .05, 2.6), (0, .2, 1.5), mat('BQ_NicheBack', 0x2a2420, 0, .5), sh)
    for z in (.7, 1.2, 1.7, 2.2):
        box(f'sw_shelf{z}', (3.9, .32, .025), (0, 0, z), gold, sh)
        for q in range(6):
            col = [0x1a1a1a, 0x8a1a1a, 0xf4f0e8, 0xc8a070][(q + int(z * 10)) % 4]
            sm_ = mat(f'BQ_Shoe{col:06x}', col, 0, .25, coat=.8)
            for pr in (-.06, .06):
                xx = -1.6 + q * .64 + pr
                rbox(f'shoe{z}{q}{pr}', (.08, .22, .05), (xx, 0, z + .04), sm_, sh, .02, rot=(.25, 0, 0))
                stick(f'heel{z}{q}{pr}', (xx, .08, z + .01), (xx, .085, z + .1), .008, sm_, sh, 6)
    # jewellery counters (glass)
    jg = []
    for k, x in enumerate((-1.6, 1.6)):
        jc = node(f'jewel{k}', rt, (x, -.6, 0))
        rbox(f'jc{k}_base', (1.8, .6, .8), (0, 0, .4), mat('BQ_CounterBase', 0x1a1814, 0, .3, coat=.6), jc, .01)
        box(f'jc{k}_glass', (1.8, .6, .3), (0, 0, .96), mat('BQ_JGlass', 0xeef4f4, 0, .02, transm=.95, alpha=.15), jc)
        box(f'jc{k}_velvet', (1.7, .5, .02), (0, 0, .82), mat('BQ_JVelvet', 0x1a1a3a, 0, .8), jc)
        g_ = box(f'jc{k}_glow', (1.7, .5, .005), (0, 0, 1.1), glow('BQ_JGlow', 0xfff4e0, 5), jc); g_.scale = OFF; jg.append(g_)
        for q in range(5):
            torus(f'jc{k}_watch{q}', .03, .008, (-.7 + q * .35, -.1, .85), mat('BQ_Watch', 0xd8d8dc, 1, .15) if q % 2 else gold, jc, 20, 8, rot=(PI / 2, 0, 0))
            torus(f'jc{k}_ring{q}', .012, .003, (-.7 + q * .35, .12, .84), gold, jc, 16, 6)
            sphere(f'jc{k}_gem{q}', .006, (-.7 + q * .35, .12, .855), mat('BQ_Gem', 0xffffff, 0, 0, transm=1, coat=1), jc, 8, 6)
    ct = node('centre_table', rt, (0, 1.4, 0))
    rbox('ctab', (2.2, 1.0, .04), (0, 0, .78), mat('BQ_TableTop', 0xffffff, 0, .1, tex='marble_white_col.jpg', coat=1), ct, .01)
    for s in (-1, 1): box(f'ctab_leg{s}', (.06, .8, .76), (s * 1.0, 0, .38), gold, ct)
    for q in range(3): handbag(f'ct_bag{q}', ct, (-.7 + q * .7, 0, .8), [0xc8a070, 0x1a1a1a, 0x8a1a1a][q], 1.1)
    for k, (x, y, r, c, suit) in enumerate(((3.4, 1.2, PI * 1.1, 0x1a1a1a, False), (4.0, -.2, PI * 1.3, 0x8a1a2a, False), (-3.6, -2.2, PI * .2, 0x24242c, True))):
        mannequin(f'mannequin{k}', rt, (x, y, 0), r, c, suit)
    sofa = node('sofa', rt, (2.4, -2.6, 0))
    vm = mat('BQ_Velvet', 0x2a5a4a, 0, .65, ntex='fabric_gray_nrm.jpg', nstr=.6)
    rbox('sofa_seat', (1.8, .7, .4), (0, 0, .25), vm, sofa, .1); rbox('sofa_back', (1.8, .2, .5), (0, -.3, .6), vm, sofa, .08)
    for s in (-1, 1): rbox(f'sofa_arm{s}', (.2, .7, .55), (s * .9, 0, .32), vm, sofa, .08)
    mr = node('mirror', rt, (X1 - .1, 2.0, 0), (0, 0, PI / 2))
    box('mirror_glass', (1.0, .02, 2.0), (0, 0, 1.2), mat('BQ_Mirror', 0xffffff, 1, .02), mr)
    torus('mirror_frame', .6, .03, (0, -.01, 1.2), gold, mr, 40, 8, rot=(PI / 2, 0, 0)) .scale = (.9, 1, 1.75)
    for k in range(2):
        fr = node(f'fitting{k}', rt, (X1 - .6, -1.6 + k * 1.2 - .0, 0))
        stick(f'fit{k}_rail', (-.5, 0, 2.3), (.5, 0, 2.3), .01, gold, fr, 8)
        plane_uv(f'fit{k}_curtain', 1.0, 2.2, (0, 0, 1.15), mat('BQ_Curtain', 0xe8dcc4, 0, .9, double=True), fr, rot=(0, 0, PI / 2))
    desk = node('cash_desk', rt, (-3.6, 2.0, 0))
    rbox('desk', (1.4, .6, .95), (0, 0, .48), mat('BQ_Desk', 0x1a1814, 0, .3, coat=.6), desk, .01)
    box('desk_band', (1.4, .01, .05), (0, -.306, .85), gold, desk)
    rbox('desk_tablet', (.25, .18, .015), (0, 0, .97), M_blackgloss(), desk, .005)
    sign('maison_logo', ['KURO MAISON'], 2.6, .35, (0, Y1 - .5, 3.15), (232, 220, 204), (60, 46, 30), rt, res=(900, 120), emit=0)
    sign('maison_out', ['KURO MAISON'], 3.0, .4, (0, Y0 - .09, 3.25), (24, 20, 16), (220, 180, 100), rt, res=(900, 120), emit=1.0)
    for q in range(3): plant(f'plant{q}', rt, ((-4.4, 4.4, -1.2)[q], (-3.0, -3.0, -3.0)[q], 0), 1.3)
    lights = node('lights', rt)
    for i in range(4):
        for j in range(3): cyl(f'dl{i}{j}', .07, .01, (-3.6 + i * 2.4, -2.2 + j * 2.0, H - .01), glow('BQ_DL', 0xfff0dc, 14), lights, 16)
    cyl('chandelier_ring', .7, .06, (0, .4, H - .5), gold, lights, 40)
    for q in range(16):
        a = q / 16 * 2 * PI; sphere(f'ch_crystal{q}', .035, (math.cos(a) * .7, .4 + math.sin(a) * .7, H - .58), glow('BQ_Crystal', 0xfff4e0, 6), lights, 10, 8)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, o in enumerate(shelf_lights + jg):
        t0 = .5 + (k % 8) * .12
        clip(o, 'display', 'scale', [(0, OFF), (t0, OFF), (t0 + .3, (1, 1, 1)), (4.0, (1, 1, 1))])
    return rt

for f in (nightclub, boutique): f.keep_origin = True
ASSETS = {'ka_set_nightclub': nightclub, 'ka_set_boutique': boutique}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
