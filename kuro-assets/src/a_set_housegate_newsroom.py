"""Sets: the front gate of a detached house on a quiet street, and a newspaper newsroom.
ka_set_house_gate: KURO 단독주택 대문 앞 (16 x 12 m): a brick boundary wall with ivy, a steel double gate with an
  intercom and camera, a nameplate, a mailbox and milk box, a roll-up garage door, a tiled roof and windows of the
  house showing over the wall, a persimmon tree, a street with a manhole, a street lamp and parked cars.
  Clips: 'illuminate', 'gate' (the gate leaves swing open), 'intercom' (the intercom screen lights and blinks),
  'garage' (the garage door rolls up), 'leaves' (the tree sways).
ka_set_newsroom: KURO일보 편집국 (18 x 12 m): rows of reporter desks with monitors, paper piles and phones, a long news
  wall of TVs, a deadline clock board, an editor's glass office, a front-page proof wall, a printer and a water
  cooler.  Clips: 'illuminate', 'tvs' (the news TVs change), 'clock' (the deadline clock hands turn), 'papers'
  (loose sheets drift off a desk).
All names fictional.  run: python3 a_set_housegate_newsroom.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def brick_fn(im, d):
    W, H_ = im.size; rr = random.Random(216); d.rectangle([0, 0, W, H_], fill=(190, 180, 168))
    bh = 32; bw = 96
    for r in range(H_ // bh + 1):
        off = (r % 2) * bw // 2
        for c in range(-1, W // bw + 1):
            x = c * bw + off; y = r * bh
            col = tuple(max(0, min(255, v + rr.randint(-14, 14))) for v in (150, 72, 52))
            d.rectangle([x + 3, y + 3, x + bw - 3, y + bh - 3], fill=col)

def house_gate(rt):
    rr = random.Random(2161)
    asph = mat('HG_Asph', 0x2a2c30, 0, .7)
    box('street', (30, 8, .04), (0, -5, -.02), asph, rt)
    cyl('manhole', .35, .01, (3, -5, .002), mat('HG_Man', 0x3a3a3a, .7, .5), rt, 24)
    uv_box(box('walk', (30, 1.6, .12), (0, -.8, .06), mat('HG_Walk', 0xffffff, 0, .7, tex=_tex('hg_walk.jpg', (512, 512), tile_tex((150, 146, 140), (110, 108, 104), 8))), rt), 1.0)
    bm = mat('HG_Brick', 0xffffff, 0, .8, tex=_tex('hg_brick.jpg', (768, 512), brick_fn))
    for nm, (x0, x1) in (('wall_l', (-8, -1.8)), ('wall_r', (1.8, 4.0))):
        uv_box(box(nm, (x1 - x0, .3, 2.0), ((x0 + x1) / 2, .15, 1.0), bm, rt), 1.0)
        box(nm + '_cap', (x1 - x0 + .1, .4, .08), ((x0 + x1) / 2, .15, 2.04), mat('HG_Cap', 0x8a8a86, 0, .6), rt)
    for sx in (-1, 1):
        uv_box(box(f'pillar{sx}', (.5, .5, 2.4), (sx * 1.55, .15, 1.2), bm, rt), 1.0)
        box(f'pillar{sx}_cap', (.6, .6, .1), (sx * 1.55, .15, 2.45), mat('HG_Cap', 0x8a8a86, 0, .6), rt)
        sphere(f'pillar{sx}_lamp', .12, (sx * 1.55, .15, 2.62), glow('HG_PLamp', 0xffd8a0, 14), rt, 10, 8)
    # ivy
    for k in range(260):
        x = rr.uniform(-8, -2); z = rr.uniform(.3, 2.0) * (1 if x > -6 else rr.uniform(.4, 1))
        sphere(f'ivy{k}', rr.uniform(.05, .09), (x, -.02, z), mat(f'HG_Ivy{k % 2}', (0x2a5a2a, 0x3a6a2a)[k % 2], 0, .7), rt, 6, 4, scale=(1, .4, 1))
    # gate leaves
    gates = []
    for sx in (-1, 1):
        g = node(f'gate{sx}', rt, (sx * 1.3, .1, 0))
        box(f'g{sx}_frame', (1.28, .06, 1.9), (-sx * .64, 0, 1.05), mat('HG_Gate', 0x2a2e34, .7, .35), g)
        for k in range(8): box(f'g{sx}_bar{k}', (.03, .07, 1.6), (-sx * (.12 + k * .14), -.01, 1.05), mat('HG_GateB', 0x3a3e44, .7, .35), g)
        box(f'g{sx}_plate', (1.2, .07, .5), (-sx * .64, -.005, .5), mat('HG_Gate', 0x2a2e34, .7, .35), g)
        gates.append((g, sx))
    box('g_handle', (.04, .06, .25), (-.12, -.06, 1.05), M_chrome(), rt)
    # intercom
    ic = node('intercom', rt, (1.55, -.11, 1.35))
    rbox('ic_b', (.18, .04, .3), (0, 0, 0), mat('HG_IC', 0xd8d8d4, .2, .4), ic, .01)
    icscr = node('ic_scr', ic, (0, -.022, .05)); box('ic_s', (.12, .005, .09), (0, 0, 0), glow('HG_ICS', 0x6ab8ff, 3), icscr); icscr.scale = OFF
    cyl('ic_btn', .02, .01, (0, -.022, -.08), M_chrome(), ic, 12, rot=(PI / 2, 0, 0))
    sphere('ic_cam', .015, (0, -.022, .12), M_blackgloss(), ic, 8, 6)
    sign('nameplate', ['KURO 宅'], .4, .14, (-1.55, -.11, 1.6), (200, 170, 110), (40, 30, 20), rt, fs=70, emit=.2, res=(400, 140))
    box('mailbox', (.36, .2, .4), (2.4, -.11, 1.25), mat('HG_Mail', 0xc82a2a, .3, .4), rt)
    box('milkbox', (.3, .25, .3), (2.9, -.11, 1.1), mat('HG_Milk', 0xf4f0e8, .1, .4), rt)
    box('cctv', (.12, .25, .1), (1.55, .1, 2.35), mat('HG_IC', 0xd8d8d4, .2, .4), rt, rot=(.4, 0, 0))
    # garage
    for sx in (-1, 1): box(f'gar_post{sx}', (.2, .4, 2.6), (5.9 + sx * 1.6, .2, 1.3), mat('HG_Cap', 0x8a8a86, 0, .6), rt)
    box('gar_lintel', (3.4, .4, .25), (5.9, .2, 2.48), mat('HG_Cap', 0x8a8a86, 0, .6), rt)
    gar = node('garage', rt, (5.9, -.02, 2.4))
    for k in range(22): box(f'gd{k}', (3.0, .04, .1), (0, 0, -.05 - k * .105), mat('HG_Slat', 0xc8ccd0, .6, .4), gar)
    box('gar_void', (3.0, .1, 2.35), (5.9, .3, 1.18), mat('HG_Void', 0x0a0a0c, 0, .9), rt)
    # house beyond
    hs = node('house', rt, (-2, 6, 0))
    box('hs_body', (12, 7, 5.6), (0, 0, 2.8), mat('HG_House', 0xe8e0d0, 0, .8), hs)
    for sx in (-1, 1): box(f'hs_roof{sx}', (12.8, 4.4, .25), (0, sx * 1.85, 6.4), mat('HG_Tile', 0x3a4a5a, .2, .5), hs, rot=(-sx * .45, 0, 0))
    for k in range(4):
        box(f'hs_win{k}', (1.4, .05, 1.2), (-4.5 + k * 3.0, -3.52, 4.0), mat('HG_HWin', 0x2a2a22, 0, .05, emit=0xffe0a8, emit_s=1.2 if k % 2 else .2), hs)
        box(f'hs_winf{k}', (1.5, .06, 1.3), (-4.5 + k * 3.0, -3.51, 4.0), mat('HG_HWinF', 0xf4f4f0, .1, .4), hs)
    # tree
    tr = node('tree', rt, (-5.5, 1.6, 0))
    stick('tr_trunk', (0, 0, 0), (.2, 0, 3.0), .14, mat('HG_Bark', 0x4a3a2a, 0, .9), tr, 10)
    crown = node('crown', tr, (.2, 0, 3.0))
    for k in range(70):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(0, 1.4); z = rr.uniform(-.4, 1.0)
        sphere(f'tr_l{k}', rr.uniform(.2, .35), (r * math.cos(a), r * math.sin(a), z), mat('HG_Leaf', 0x5a7a2a, 0, .7), crown, 8, 6)
    for k in range(16):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(.5, 1.4)
        sphere(f'tr_p{k}', .07, (r * math.cos(a), r * math.sin(a), rr.uniform(-.3, .8)), mat('HG_Persim', 0xf06a14, 0, .4, coat=.4), crown, 8, 6)
    for k, (x, col) in enumerate(((-6, 0x1a1a1e), (9, 0xd8d8d4))):
        cg = node(f'pcar{k}', rt, (x, -3.0, 0), (0, 0, PI / 2))
        rbox(f'pc{k}_b', (1.8, 4.4, .75), (0, 0, .6), mat(f'HG_Car{k}', col, .5, .25, coat=1), cg, .22)
        rbox(f'pc{k}_c', (1.6, 2.3, .6), (0, .3, 1.2), mat('HG_CarG', 0x1a2430, .3, .05, coat=1), cg, .2)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(f'pc{k}_w{sx}{sy}', .33, .22, (sx * .82, sy * 1.4, .33), M_blackmatte(), cg, 18, rot=(0, PI / 2, 0))
    lights = node('lights', rt)
    stick('sl_pole', (-9, -1.3, 0), (-9, -1.3, 6), .08, mat('HG_Pole', 0x5a5e64, .5, .4), rt, 10)
    stick('sl_arm', (-9, -1.3, 6), (-8, -2.2, 6.2), .05, mat('HG_Pole', 0x5a5e64, .5, .4), rt, 8)
    sphere('sl_lamp', .18, (-7.9, -2.3, 6.1), glow('HG_SL', 0xffc880, 30), lights, 10, 8, scale=(1.4, 1, .5))
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for g, sx in gates: clip(g, 'gate', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (3.0, (0, 0, sx * 1.4)), (D_, (0, 0, sx * 1.4))])
    clip(icscr, 'intercom', 'scale', [(i / 5, (1, 1, 1) if (i % 4) < 3 else OFF) if i > 2 else (i / 5, OFF) for i in range(31)])
    clip(gar, 'garage', 'scale', [(0, (1, 1, 1)), (.8, (1, 1, 1)), (3.6, (1, 1, .07)), (D_, (1, 1, .07))])
    clip(crown, 'leaves', 'rotation_euler', [(i / 10, (.04 * math.sin(i / 10 * 1.3), .05 * math.sin(i / 10 * 1.7), 0)) for i in range(61)])
    return rt

def tvwall_fn(im, d):
    W, H_ = im.size; rr = random.Random(2162)
    from PIL import ImageFont
    f = ImageFont.truetype(FK, 30)
    cols = [(40, 60, 120), (120, 30, 30), (30, 90, 60), (90, 70, 20), (60, 30, 90), (30, 80, 110)]
    for i in range(6):
        x0 = i * W / 6
        d.rectangle([x0 + 4, 4, x0 + W / 6 - 4, H_ - 4], fill=cols[i])
        d.rectangle([x0 + 4, H_ - 60, x0 + W / 6 - 4, H_ - 4], fill=(240, 240, 240))
        d.text((x0 + 16, H_ - 52), ('속보', 'LIVE', '경제', '날씨', '스포츠', '국제')[i], fill=(200, 20, 20), font=f)
        for k in range(3): d.rectangle([x0 + 30 + k * 40, 60 + k * 30, x0 + 110 + k * 40, 120 + k * 30], fill=tuple(min(255, c + 60) for c in cols[i]))

def proof_fn(im, d):
    W, H_ = im.size; rr = random.Random(2163)
    from PIL import ImageFont
    f = ImageFont.truetype(FK, 46)
    for p in range(4):
        x0 = p * W / 4 + 10; d.rectangle([x0, 10, x0 + W / 4 - 20, H_ - 10], fill=(244, 240, 228))
        d.text((x0 + 14, 20), 'KURO일보', fill=(20, 20, 20), font=f)
        d.rectangle([x0 + 14, 80, x0 + W / 4 - 34, 84], fill=(20, 20, 20))
        for k in range(18):
            y = 100 + k * 26
            if k in (2, 3, 4, 5): d.rectangle([x0 + 14, 100 + 2 * 26, x0 + W / 8, 100 + 6 * 26], fill=(150, 150, 150)); continue
            d.rectangle([x0 + 14, y, x0 + 14 + rr.randint(120, int(W / 4 - 60)), y + 8], fill=(80, 80, 80))

def newsroom(rt):
    X0, X1, Y0, Y1, H = -9, 9, -6, 6, 3.2
    rr = random.Random(2164)
    uv_box(box('floor', (18, 12, .04), (0, 0, -.02), mat('NR_Carpet', 0xffffff, 0, .9, tex=_tex('nr_carpet.jpg', (512, 512), tile_tex((70, 76, 86), (60, 66, 76), 6))), rt), 1.0)
    box('ceiling', (18, 12, .04), (0, 0, H + .02), mat('NR_Ceil', 0xe4e4e0, 0, .9), rt)
    wm = mat('NR_Wall', 0xd8d4cc, 0, .8)
    for nm, a, b, op in (('w_l', (X0, Y0), (X0, Y1), []), ('w_r', (X1, Y0), (X1, Y1), [(1, 11, .9, 2.8)]), ('w_n', (X0, Y1), (X1, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('win_r', (.03, 10, 1.9), (X1, 0, 1.85), mat('NR_Glass', 0x2a3a5a, 0, .05, emit=0x3a4a7a, emit_s=.8), rt)
    # TV wall
    plane_uv('tvwall_bg', 9.0, 1.6, (0, Y1 - .09, 2.15), mat('NR_TVB', 0x0a0a0c, 0, .4), rt)
    tvs = node('tvs', rt, (0, Y1 - .1, 2.15))
    plane_uv('tvwall', 8.6, 1.3, (0, 0, 0), mat('NR_TV', 0xffffff, 0, .3, tex=_tex('nr_tvwall.jpg', (1800, 280), tvwall_fn), emit=0xffffff, emit_tex=True, emit_s=1.4), tvs)
    for k in range(5): box(f'tv_bezel{k}', (.05, .03, 1.32), (-2.87 + k * 1.435, -.01, 0), M_blackgloss(), tvs)
    # clock board
    ck = node('clockboard', rt, (-6.2, Y1 - .1, 2.2))
    box('ck_board', (2.0, .05, 1.0), (0, 0, 0), M_blackgloss(), ck)
    sign('ck_label', ['마감까지'], 1.0, .2, (0, -.03, .35), (10, 10, 12), (250, 60, 40), ck, fs=90, emit=2.0, res=(500, 100))
    cyl('ck_face', .32, .02, (0, -.03, -.1), mat('NR_ClockF', 0xf4f4f0, 0, .4, emit=0xffffff, emit_s=.4), ck, 32, rot=(PI / 2, 0, 0))
    hands = []
    for k, (ln, w) in enumerate(((.26, .012), (.18, .02))):
        hd = node(f'hand{k}', ck, (0, -.045, -.1))
        box(f'hand{k}_b', (w, .005, ln), (0, 0, ln / 2), mat('NR_Hand', 0x1a1a1a, 0, .4), hd)
        hands.append(hd)
    # proof wall
    plane_uv('proof', 6.0, 1.4, (X0 + .09, 0, 1.8), mat('NR_Proof', 0xffffff, 0, .7, tex=_tex('nr_proof.jpg', (1600, 520), proof_fn)), rt, rot=(0, 0, PI / 2))
    # desks in 3 rows x 5
    papers = None
    for r in range(3):
        for c in range(5):
            x = -6 + c * 2.6; y = -3.6 + r * 2.3
            dk = node(f'desk{r}{c}', rt, (x, y, 0))
            rbox(f'dk{r}{c}_top', (1.8, .9, .04), (0, 0, .74), mat('NR_Desk', 0xe8e2d6, 0, .4), dk, .01)
            for sx in (-1, 1): box(f'dk{r}{c}_leg{sx}', (.04, .8, .72), (sx * .85, 0, .36), M_satin(), dk)
            box(f'dk{r}{c}_screen', (1.8, .03, .4), (0, .45, .96), mat('NR_Div', 0x8a9aa8, 0, .6), dk)
            for m_ in range(2):
                mn = node(f'dk{r}{c}_mon{m_}', dk, (-.35 + m_ * .7, .25, 1.05), (0, 0, (m_ - .5) * .3))
                box(f'dk{r}{c}_m{m_}', (.55, .03, .34), (0, 0, 0), M_blackgloss(), mn)
                box(f'dk{r}{c}_ms{m_}', (.51, .005, .3), (0, -.017, 0), mat(f'NR_Scr{(r + c + m_) % 3}', 0x0a0a10, 0, .2, emit=(0xe8ecf0, 0x8aa8d8, 0xd8d0b8)[(r + c + m_) % 3], emit_s=1.1), mn)
                stick(f'dk{r}{c}_ms{m_}_st', (0, 0, -.17), (0, 0, -.3), .015, M_satin(), mn, 6)
            for k in range(rr.randint(2, 5)): box(f'dk{r}{c}_pp{k}', (.3, .22, .012), (.6, -.15, .77 + k * .013), mat('NR_Paper', 0xf4f2ec, 0, .8), dk, rot=(0, 0, rr.uniform(-.3, .3)))
            box(f'dk{r}{c}_phone', (.2, .16, .06), (-.7, -.2, .79), mat('NR_Phone', 0x2a2a2e, .2, .4), dk)
            box(f'dk{r}{c}_kb', (.42, .14, .02), (0, -.15, .77), M_blackmatte(), dk)
            if r == 1 and c == 2: papers = dk
            ch = node(f'ch{r}{c}', rt, (x + rr.uniform(-.2, .2), y - .7, 0), (0, 0, rr.uniform(-.4, .4)))
            rbox(f'ch{r}{c}_s', (.48, .46, .08), (0, 0, .48), mat('NR_Chair', 0x1a1a20, 0, .6), ch, .03)
            rbox(f'ch{r}{c}_b', (.46, .07, .55), (0, .22, .82), mat('NR_Chair', 0x1a1a20, 0, .6), ch, .03)
            stick(f'ch{r}{c}_p', (0, 0, .08), (0, 0, .46), .025, M_chrome(), ch, 8)
            for j in range(5): stick(f'ch{r}{c}_f{j}', (0, 0, .08), (.28 * math.cos(j * 1.257), .28 * math.sin(j * 1.257), .03), .015, M_chrome(), ch, 4)
    drift = node('drift', papers, (.6, -.15, .85))
    sheets = []
    for k in range(6):
        sg = node(f'sheet{k}', drift, (0, 0, 0)); box(f'sh{k}', (.21, .29, .002), (0, 0, 0), mat('NR_Paper', 0xf4f2ec, 0, .8), sg); sheets.append(sg)
    # editor office (glass box)
    eo = node('editor', rt, (6.2, 3.6, 0))
    for sx, sy, w, d_ in ((-1.5, 0, .04, 3.6), (0, -1.8, 3.0, .04)):
        box(f'eo_glass{sx}{sy}', (w, d_, 2.7), (sx, sy, 1.35), mat('NR_EGlass', 0xc8d8e0, 0, .05, alpha=.18), eo)
    rbox('eo_desk', (1.8, .8, .05), (.3, .6, .74), M_walnut(), eo, .01)
    sign('eo_sign', ['편집국장'], .9, .2, (-.3, -1.82, 2.2), (30, 30, 36), (250, 250, 250), eo, fs=80, emit=.8, res=(400, 90))
    box('printer', (.7, .6, 1.1), (-8.3, -4.5, .55), mat('NR_Printer', 0xe8e8e4, .1, .4), rt)
    cyl('cooler', .17, 1.1, (-8.4, -3.4, 0), mat('NR_Cooler', 0xf4f4f0, .1, .4), rt, 16)
    lathe('cooler_btl', [(.0, 0), (.16, 0), (.16, .32), (.05, .4), (.05, .45)], (-8.4, -3.4, 1.1), mat('NR_Water', 0x8ac0e8, 0, .05, alpha=.4), rt, 16)
    sign('nr_sign', ['KURO일보 편집국'], 3.0, .5, (0, -5.91, 2.6), (20, 40, 90), (250, 250, 250), rt, rot=(0, 0, PI), fs=90, emit=1.0)
    lights = node('lights', rt)
    for r in range(3):
        for c in range(4): box(f'cl{r}{c}', (1.2, .3, .03), (-5 + c * 3.3, -3.6 + r * 2.3, H - .03), glow('NR_CL', 0xf4f8ff, 9), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tvs, 'tvs', 'location', [(0, (0, Y1 - .1, 2.15)), (2.0, (0, Y1 - .1, 2.15)), (2.05, (0, Y1 - .1, -5)), (2.25, (0, Y1 - .1, -5)), (2.3, (0, Y1 - .1, 2.15)), (D_, (0, Y1 - .1, 2.15))])
    clip(hands[0], 'clock', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 6 * PI, 0))], linear=True)
    clip(hands[1], 'clock', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, PI / 2, 0))], linear=True)
    for k, sg in enumerate(sheets):
        ex = rr.uniform(-1.2, 1.2); ey = rr.uniform(-1.6, -.4)
        kk = [(0, (0, 0, 0)), (.5 + k * .3, (0, 0, 0))]; rk = [(0, (0, 0, 0)), (.5 + k * .3, (0, 0, 0))]
        for i in range(1, 9):
            u = i / 8; kk.append((.5 + k * .3 + u * 1.8, (ex * u, ey * u, -.83 * u + .25 * math.sin(PI * u))))
            rk.append((.5 + k * .3 + u * 1.8, (.4 * math.sin(u * 6), .3 * math.sin(u * 5), u * 2)))
        kk.append((D_, kk[-1][1])); rk.append((D_, (0, 0, 2)))
        clip(sg, 'papers', 'location', kk); clip(sg, 'papers', 'rotation_euler', rk)
    return rt

for f in (house_gate, newsroom): f.keep_origin = True
ASSETS = {'ka_set_house_gate': house_gate, 'ka_set_newsroom': newsroom}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
