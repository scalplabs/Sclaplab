"""Sets: a school science lab and a school broadcasting room.
ka_set_science_lab: KURO 고등학교 과학실 (9 x 7 m): six black-topped lab benches with sinks, gas taps and stools,
  glassware with coloured liquids, an alcohol lamp, microscopes, a fume hood, a glass specimen cabinet, a skeleton
  model on a stand, a periodic-table poster, a blackboard with formulas and window blinds.  Clips: 'illuminate',
  'flame' (lamp flame flickers), 'bubble' (bubbles rise in a flask), 'skeleton' (the skull slowly turns).
ka_set_school_broadcast: KURO 고등학교 방송실 (5 x 4 m): a mixing desk with faders and level meters, a boom mic,
  an ON AIR light, a glass window to a tiny booth with its own mic, CCTV and PC monitors, a CD rack, a chime panel,
  a bell timetable and acoustic foam.  Clips: 'illuminate', 'onair' (the light comes on), 'fader' (faders slide up),
  'meter' (level meters bounce).
All names fictional (KURO).  run: python3 a_set_sciencelab_broadcast.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def ptable_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 246)); f = ImageFont.truetype(FK, 16)
    d.text((W / 2, 22), '원소 주기율표', font=ImageFont.truetype(FK, 28), fill=(20, 20, 20), anchor='mm')
    sym = 'H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr'.split()
    pos = [(0, 0), (17, 0)] + [(c, 1) for c in (0, 1, 12, 13, 14, 15, 16, 17)] + [(c, 2) for c in (0, 1, 12, 13, 14, 15, 16, 17)] + [(c, 3) for c in range(18)]
    cols = [(240, 140, 140), (140, 200, 240), (160, 220, 140), (240, 210, 120), (200, 160, 230)]
    cw, ch = (W - 40) / 18, (H_ - 80) / 7
    for i, (c, r) in enumerate(pos):
        x, y = 20 + c * cw, 50 + r * ch; d.rectangle([x + 1, y + 1, x + cw - 1, y + ch - 1], fill=cols[(c // 4) % 5])
        d.text((x + cw / 2, y + ch / 2), sym[i], font=f, fill=(20, 20, 20), anchor='mm')
    for r in range(4, 6):
        for c in range(18):
            x, y = 20 + c * cw, 50 + r * ch; d.rectangle([x + 1, y + 1, x + cw - 1, y + ch - 1], fill=(220, 220, 214))

def board_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(34, 60, 44)); f = ImageFont.truetype(FK, 44)
    for i, t in enumerate(('2H₂ + O₂ → 2H₂O', '산화 · 환원 실험', 'pH = -log[H⁺]', '보안경 착용 필수!')):
        d.text((50, 40 + i * 90), t, font=f, fill=(240, 240, 230) if i < 3 else (250, 220, 90))
    d.text((W - 40, H_ - 50), '3학년 2반 · 화학', font=ImageFont.truetype(FK, 30), fill=(200, 220, 200), anchor='ra')

def skeleton(name, parent, loc):
    g = node(name, parent, loc)
    bone = mat('SL_Bone', 0xeee6d2, 0, .45, coat=.3)
    cyl(f'{name}_base', .25, .04, (0, 0, 0), M_blackmatte(), g, 20)
    stick(f'{name}_pole', (0, .12, 0), (0, .12, 1.65), .015, M_satin(), g, 6)
    head = node(f'{name}_head', g, (0, 0, 1.6))
    sphere(f'{name}_skull', .1, (0, 0, .05), bone, head, 16, 12, scale=(.85, 1, 1.05))
    sphere(f'{name}_jaw', .06, (0, -.04, -.04), bone, head, 10, 8, scale=(1, .9, .6))
    for sx in (-1, 1): sphere(f'{name}_eye{sx}', .022, (sx * .035, -.075, .06), M_blackmatte(), head, 8, 6)
    for q in range(10): sphere(f'{name}_vert{q}', .022, (0, .02, 1.5 - q * .07), bone, g, 8, 6, scale=(1.2, 1, .7))
    for q in range(6): torus(f'{name}_rib{q}', .13 - q * .008, .008, (0, -.02, 1.38 - q * .05), bone, g, 20, 4, arc=PI * 1.6, a0=-PI * 1.3)
    sphere(f'{name}_pelvis', .085, (0, 0, .87), bone, g, 12, 8, scale=(1.5, .7, .6))
    for sx in (-1, 1):
        stick(f'{name}_clav{sx}', (0, -.03, 1.42), (sx * .18, 0, 1.43), .01, bone, g, 4)
        stick(f'{name}_hum{sx}', (sx * .19, 0, 1.42), (sx * .22, -.02, 1.12), .014, bone, g, 6)
        stick(f'{name}_rad{sx}', (sx * .22, -.02, 1.12), (sx * .24, -.08, .86), .011, bone, g, 6)
        sphere(f'{name}_hand{sx}', .03, (sx * .24, -.09, .82), bone, g, 8, 6, scale=(.7, .5, 1.3))
        stick(f'{name}_fem{sx}', (sx * .1, 0, .84), (sx * .11, -.02, .45), .018, bone, g, 6)
        stick(f'{name}_tib{sx}', (sx * .11, -.02, .45), (sx * .11, 0, .07), .014, bone, g, 6)
        box(f'{name}_foot{sx}', (.06, .16, .03), (sx * .11, -.05, .05), bone, g)
    return g, head

def science_lab(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.0
    rr = random.Random(179)
    uv_box(box('floor', (9, 7, .04), (0, 0, -.02), mat('SL_Floor', 0xffffff, 0, .45, tex=_tex('sl_floor.jpg', (512, 512), tile_tex((196, 196, 186), (160, 160, 150), 4)), coat=.3), rt), 1.6)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('SL_Ceil', 0xeeeeea, 0, .9), rt)
    wm = mat('SL_Wall', 0xe8eee4, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(1.0, 6.0, .9, 2.4)]), ('w_right', (X1, Y0), (X1, Y1), [(.4, 1.4, 0, 2.2)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.14)
    box('wain', (9, .02, 1.0), (0, Y1 - .075, .5), mat('SL_Wain', 0x7a9a7a, 0, .6), rt)
    box('win', (.02, 5.0, 1.5), (X0, -.0, 1.65), mat('SL_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    for q in range(22): box(f'blind{q}', (.04, 5.0, .012), (X0 + .09, 0, 2.35 - q * .07), mat('SL_Blind', 0xdcd8c8, 0, .6), rt, rot=(0, .7, 0))
    plane_uv('board', 3.6, 1.2, (-.4, Y1 - .097, 1.7), mat('SL_Board', 0xffffff, 0, .7, tex=_tex('sl_board.jpg', (1200, 400), board_fn)), rt)
    box('board_frame', (3.7, .02, 1.3), (-.4, Y1 - .08, 1.7), mat('SL_Frame', 0xb0b4b0, .5, .4), rt)
    plane_uv('ptable', 1.6, 1.0, (X1 - .075, 1.6, 1.7), mat('SL_PTable', 0xffffff, 0, .6, tex=_tex('sl_ptable.jpg', (960, 600), ptable_fn)), rt, rot=(0, 0, -PI / 2))
    # benches
    top = mat('SL_Top', 0x1a1a1c, 0, .35, coat=.5); body = mat('SL_Body', 0xd8d4c0, 0, .6, tex='wood_pine_col.jpg')
    liquids = (0x2a8ae8, 0xe83a5a, 0x3ae86a, 0xe8c02a, 0x9a3ae8)
    flame = None; bub = []
    for k in range(6):
        x = -2.2 + (k % 3) * 2.4; y = -1.9 + (k // 3) * 2.2
        box(f'bn{k}', (2.0, 1.1, .84), (x, y, .42), body, rt)
        box(f'bn{k}_top', (2.06, 1.16, .04), (x, y, .86), top, rt)
        box(f'bn{k}_sink', (.4, .32, .02), (x + .7, y, .87), M_satin(), rt)
        stick(f'bn{k}_tap', (x + .7, y + .25, .88), (x + .7, y + .25, 1.15), .012, M_chrome(), rt, 6)
        stick(f'bn{k}_tapn', (x + .7, y + .25, 1.15), (x + .7, y + .1, 1.12), .01, M_chrome(), rt, 6)
        for q in range(2): rbox(f'bn{k}_gas{q}', (.06, .06, .08), (x - .2 + q * .4, y, .92), mat('SL_Gas', 0xe8c020, .3, .4), rt, .01)
        for sy in (-1, 1):
            for sx in (-1, 0, 1): cyl(f'bn{k}_st{sx}{sy}', .16, .55, (x + sx * .65, y + sy * .8, 0), mat('SL_Stool', 0x3a5a8a, .2, .4), rt, 14)
        for q in range(4):
            cx, cy = x - .8 + q * .22, y + rr.uniform(-.3, .3); col = liquids[(k + q) % 5]
            if q % 2 == 0:
                cyl(f'bn{k}_bk{q}', .045, .12, (cx, cy, .88), mat('SL_GlassB', 0xeef6f8, 0, .02, alpha=.25, transm=.8), rt, 16)
                cyl(f'bn{k}_bkl{q}', .042, .06, (cx, cy, .882), mat(f'SL_Liq{col:06x}', col, 0, .1, alpha=.7), rt, 16)
            else:
                lathe(f'bn{k}_fl{q}', [(.0, 0), (.06, .0), (.065, .02), (.02, .13), (.015, .18)], (cx, cy, .88), mat('SL_GlassB', 0xeef6f8, 0, .02, alpha=.25, transm=.8), rt, 16, close_top=False)
                lathe(f'bn{k}_fll{q}', [(.0, 0), (.058, .0), (.06, .015), (.035, .06), (0, .06)], (cx, cy, .882), mat(f'SL_Liq{col:06x}', col, 0, .1, alpha=.7), rt, 16)
        if k == 1:
            cyl('lamp_glass', .045, .07, (x + .1, y - .3, .88), mat('SL_GlassB', 0xeef6f8, 0, .02, alpha=.25, transm=.8), rt, 16)
            cyl('lamp_wick', .005, .03, (x + .1, y - .3, .95), M_blackmatte(), rt, 6)
            flame = node('flame', rt, (x + .1, y - .3, .985))
            sphere('flame_s', .012, (0, 0, .015), glow('SL_Flame', 0x5aa0ff, 30), flame, 8, 6, scale=(1, 1, 2.2))
            for q in range(3):
                b = node(f'bubble{q}', rt, (x - .58, y, .9)); sphere(f'bubble{q}_s', .008, (0, 0, 0), mat('SL_Bub', 0xffffff, 0, .05, alpha=.5), b, 6, 4)
                bub.append(b)
            stick('ring_stand', (x + .1, y - .45, .88), (x + .1, y - .45, 1.2), .006, M_satin(), rt, 4)
            torus('ring', .05, .004, (x + .1, y - .3, 1.08), M_satin(), rt, 16, 4)
        rbox(f'bn{k}_scope', (.1, .14, .05), (x + .25, y - .3, .9), mat('SL_Scope', 0xe8e8e4, .3, .3), rt, .01)
        stick(f'bn{k}_scope_arm', (x + .25, y - .25, .93), (x + .25, y - .3, 1.15), .014, mat('SL_Scope', 0xe8e8e4, .3, .3), rt, 6)
        cyl(f'bn{k}_scope_tube', .018, .12, (x + .25, y - .33, 1.08), M_blackmatte(), rt, 10, rot=(-.4, 0, 0))
        if k % 2: box(f'bn{k}_goggles', (.16, .06, .04), (x - .3, y + .35, .9), mat('SL_Goggle', 0x9ad8e8, 0, .1, alpha=.6), rt)
    # fume hood, cabinet, skeleton
    fh = node('fume_hood', rt, (2.2, Y1 - .5, 0))
    box('fh_base', (1.6, .8, .85), (0, 0, .425), body, fh); box('fh_top', (1.6, .8, .04), (0, 0, .87), top, fh)
    box('fh_hood', (1.6, .8, .9), (0, 0, 2.2), mat('SL_Hood', 0xe0e4e0, .2, .5), fh)
    for sx in (-1, 1): box(f'fh_side{sx}', (.04, .8, .9), (sx * .78, 0, 1.3), mat('SL_Hood', 0xe0e4e0, .2, .5), fh)
    box('fh_sash', (1.5, .02, .6), (0, -.38, 1.45), mat('SL_GlassB', 0xeef6f8, 0, .02, alpha=.25, transm=.8), fh)
    cb = node('cabinet', rt, (-2.6, Y0 + .3, 0), (0, 0, PI))
    box('cb_frame', (1.8, .45, 2.0), (0, 0, 1.0), mat('SL_Cab', 0x9a7a52, 0, .5, tex='wood_oak_col.jpg'), cb)
    box('cb_glass', (1.7, .02, 1.6), (0, -.235, 1.2), mat('SL_GlassB', 0xeef6f8, 0, .02, alpha=.25, transm=.8), cb)
    for lv in range(3):
        box(f'cb_shelf{lv}', (1.7, .4, .02), (0, 0, .55 + lv * .5), M_satin(), cb)
        for q in range(5):
            cyl(f'cb_jar{lv}{q}', .06, .16 + .03 * (q % 2), (-.65 + q * .32, 0, .56 + lv * .5), mat('SL_Jar', 0xe8e0c0, 0, .1, alpha=.6), cb, 14)
            sphere(f'cb_spec{lv}{q}', .035, (-.65 + q * .32, 0, .63 + lv * .5), mat(f'SL_Spec{q % 3}', (0x8a7a5a, 0xa85a4a, 0x6a8a5a)[q % 3], 0, .5), cb, 8, 6, scale=(1, 1, 1.4))
    sk, skull = skeleton('skeleton', rt, (-3.8, 2.6, 0))
    sk.rotation_euler = (0, 0, -.8)
    lights = node('lights', rt)
    for x in (-2.4, 0, 2.4):
        for y in (-1.9, .3): box(f'cl{x}{y}', (1.4, .3, .03), (x, y, H - .03), glow('SL_Panel', 0xf6faff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(flame, 'flame', 'scale', [(t, (1 + .15 * math.sin(t * 17), 1 + .15 * math.sin(t * 13), 1 + .3 * math.sin(t * 11))) for t in [i / 10 for i in range(41)]])
    for q, b in enumerate(bub):
        x, y, z = b.location; t0 = q * .45
        ks = [(0, OFF)] + ([(t0 - .01, OFF)] if t0 > .01 else []) + [(t0, (1, 1, 1)), (t0 + 1.2, (1.4, 1.4, 1.4)), (t0 + 1.22, OFF2)]
        if t0 + 1.22 < D_: ks.append((D_, OFF2))
        clip(b, 'bubble', 'scale', ks)
        clip(b, 'bubble', 'location', [(0, (x, y, z)), (t0, (x, y, z)), (t0 + 1.2, (x + .005, y, z + .1)), (D_, (x + .005, y, z + .1))])
    clip(skull, 'skeleton', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (3.0, (.1, 0, -.9)), (D_, (.1, 0, -.9))])
    return rt

def bell_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 244)); f = ImageFont.truetype(FK, 22)
    d.text((W / 2, 26), '종 시간표', font=ImageFont.truetype(FK, 30), fill=(20, 20, 20), anchor='mm')
    for i, (p, t) in enumerate((('조회', '08:30'), ('1교시', '08:50'), ('2교시', '09:50'), ('3교시', '10:50'), ('4교시', '11:50'), ('점심', '12:40'), ('5교시', '13:40'), ('6교시', '14:40'), ('종례', '15:40'))):
        y = 60 + i * 34; d.text((30, y), p, font=f, fill=(30, 30, 30)); d.text((W - 30, y), t, font=f, fill=(30, 60, 160), anchor='ra')

def cctv_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 10, 12)); r = random.Random(4)
    for k in range(4):
        x0, y0 = (k % 2) * W / 2, (k // 2) * H_ / 2
        d.rectangle([x0 + 3, y0 + 3, x0 + W / 2 - 3, y0 + H_ / 2 - 3], fill=(60 + k * 10, 66, 60))
        d.polygon([(x0 + 20, y0 + H_ / 2 - 10), (x0 + W / 4, y0 + 40), (x0 + W / 2 - 20, y0 + H_ / 2 - 10)], fill=(90, 96, 90))
        d.text((x0 + 10, y0 + 8), ('복도 1층', '운동장', '정문', '급식실')[k], font=ImageFont.truetype(FK, 16), fill=(255, 255, 255))

def school_broadcast(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2, 2, 2.6
    rr = random.Random(1792)
    uv_box(box('floor', (5, 4, .04), (0, 0, -.02), mat('SB_Floor', 0x5a5e66, 0, .8, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg'), rt), 1.5)
    box('ceiling', (5, 4, .04), (0, 0, H + .02), mat('SB_Ceil', 0xe4e4e0, 0, .9), rt)
    wm = mat('SB_Wall', 0xdcdad0, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(1.4, 3.6, .9, 2.0)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(3.8, 4.7, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('booth_glass', (2.2, .03, 1.1), (0, Y1, 1.45), mat('SB_Glass', 0xe8f0f4, 0, .03, transm=.9, alpha=.2, double=True), rt)
    # booth behind the glass
    bt = node('booth', rt, (0, Y1 + .9, 0))
    box('bt_floor', (2.4, 1.6, .04), (0, 0, -.02), mat('SB_Floor', 0x5a5e66, 0, .8, tex='carpet_gray_col.jpg'), bt)
    for nm, sz, lc in (('bt_back', (2.4, .1, H), (0, .8, H / 2)), ('bt_l', (.1, 1.6, H), (-1.2, 0, H / 2)), ('bt_r', (.1, 1.6, H), (1.2, 0, H / 2)), ('bt_ceil', (2.4, 1.6, .05), (0, 0, H))):
        box(nm, sz, lc, mat('SB_Foam', 0x3a3a44, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=3.0), bt)
    for q in range(12): box(f'bt_wedge{q}', (.18, .05, .18), (-1.0 + (q % 6) * .4, .73, 1.0 + (q // 6) * .45), mat('SB_Foam2', 0x2a2a34, 0, .95), bt, rot=(0, .785, 0))
    box('bt_desk', (1.4, .6, .75), (0, -.35, .375), M_walnut(), bt)
    exec_chair('bt_chair', bt, (0, .3, 0), 0, 0x2a2a30, 1.1)
    stick('bt_mic_post', (0, -.45, .75), (0, -.2, 1.05), .008, M_blackmatte(), bt, 6)
    cyl('bt_mic', .025, .12, (0, -.17, 1.02), M_blackmatte(), bt, 12, rot=(1.2, 0, 0))
    # mixing desk facing the booth glass
    dk = node('desk', rt, (0, Y1 - .55, 0))
    box('dk_body', (2.4, .7, .75), (0, 0, .375), mat('SB_Desk', 0x7a8a9a, .2, .5), dk)
    box('dk_top', (2.45, .75, .03), (0, 0, .765), mat('SB_DeskTop', 0x2a2a2e, .2, .4), dk)
    rbox('console', (1.1, .5, .08), (0, -.02, .82), mat('SB_Console', 0x2a2c30, .4, .4), dk, .015, rot=(-.15, 0, 0))
    faders = []; meters = []
    for q in range(8):
        x = -.45 + q * .13
        box(f'slot{q}', (.012, .22, .003), (x, -.12, .86), M_blackmatte(), dk, rot=(-.15, 0, 0))
        f = node(f'fader{q}', dk, (x, -.2, .865)); box(f'fader{q}_k', (.04, .025, .02), (0, 0, 0), mat('SB_Fader', 0xe8e8e8 if q < 6 else 0xd83a3a, .2, .4), f)
        faders.append(f)
        for kq in range(3): cyl(f'knob{q}_{kq}', .012, .015, (x, .05 + kq * .05, .855), mat(f'SB_Knob{kq}', (0xd8d8d8, 0x3a8ad8, 0xd8a03a)[kq], .3, .4), dk, 10)
        m = node(f'meter{q}', dk, (x, .2, .87))
        box(f'meter{q}_bar', (.02, .01, .1), (0, 0, .05), glow('SB_Meter', 0x3ae83a, 6), m)
        m.scale = (1, 1, .2); meters.append(m)
    for k, x in enumerate((-.85, .85)):
        rbox(f'mon{k}', (.5, .03, .32), (x, .15, 1.05), M_blackgloss(), dk, .01)
        if k == 0: plane_uv('cctv', .47, .29, (x, .133, 1.05), mat('SB_CCTV', 0xffffff, 0, .3, tex=_tex('sb_cctv.jpg', (480, 300), cctv_fn), emit=0xffffff, emit_s=1.2, emit_tex=True), dk)
        else: box('pc_scr', (.47, .002, .29), (x, .133, 1.05), glow('SB_PC', 0x8ab4e8, 1.3), dk)
    stick('boom_post', (1.05, .2, .78), (1.05, .2, 1.1), .012, M_blackmatte(), dk, 6)
    stick('boom_arm', (1.05, .2, 1.1), (.55, -.15, 1.05), .01, M_blackmatte(), dk, 6)
    cyl('boom_mic', .03, .14, (.55, -.15, 1.05), M_blackmatte(), dk, 14, rot=(0, -1.2, .6))
    exec_chair('op_chair', rt, (0, Y1 - 1.4, 0), PI, 0x2a2a30, 1.1)
    # ON AIR
    oa = node('onair', rt, (0, Y1 - .07, 2.25))
    box('oa_box', (.6, .08, .2), (0, 0, 0), M_blackmatte(), rt.children[0] if False else oa)
    on = node('onair_lit', oa, (0, -.045, 0))
    sign('onair_txt', ['ON AIR'], .55, .17, (0, 0, 0), (220, 20, 20), (255, 255, 255), on, res=(330, 100), emit=4.0)
    sign('onair_off', ['ON AIR'], .55, .17, (0, -.042, 0), (60, 20, 20), (120, 90, 90), oa, res=(330, 100), emit=0)
    # CD rack, chime panel, timetable, foam
    box('cd_rack', (.35, .9, 1.8), (X0 + .25, .3, .9), M_walnut(), rt)
    for lv in range(6):
        for q in range(16): box(f'cd{lv}_{q}', (.14, .012, .125), (X0 + .3, -.08 + q * .05, .2 + lv * .28), mat(f'SB_CD{q % 4}', (0xd84a4a, 0x3a6ad8, 0xe8e8e4, 0x2a2a2a)[q % 4], 0, .4), rt, rot=(0, 0, PI / 2))
    rbox('chime_panel', (.5, .06, .35), (X1 - .07, .8, 1.4), mat('SB_Chime', 0xe8e8e4, .2, .4), rt, .02, rot=(0, 0, PI / 2))
    for q in range(6): cyl(f'chime_btn{q}', .025, .02, (X1 - .1, .62 + (q % 3) * .1, 1.33 + (q // 3) * .12), mat(f'SB_Btn{q % 3}', (0xd83a3a, 0x3ad83a, 0xd8d83a)[q % 3], .1, .4), rt, 12, rot=(0, -PI / 2, 0))
    plane_uv('bell_table', .45, .65, (X1 - .07, -.4, 1.5), mat('SB_Bell', 0xffffff, 0, .6, tex=_tex('sb_bell.jpg', (300, 420), bell_fn)), rt, rot=(0, 0, -PI / 2))
    sign('room_sign', ['KURO 고등학교 방송실'], 1.6, .22, (0, Y0 + .065, 2.3), (30, 60, 120), (255, 255, 255), rt, rot=(0, 0, PI), res=(800, 110), emit=0)
    for q in range(8): box(f'foam{q}', (.4, .05, .4), (-2.0 + (q % 4) * .45, Y0 + .085, 1.2 + (q // 4) * .45), mat('SB_Foam', 0x3a3a44, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=3.0), rt)
    lights = node('lights', rt)
    for x in (-1.2, 1.2): box(f'cl{x}', (1.0, .3, .03), (x, -.4, H - .03), glow('SB_Panel', 0xf6f8ff, 10), lights)
    box('bt_light', (.8, .3, .03), (0, Y1 + .9, H - .06), glow('SB_Warm', 0xffe0b8, 8), lights)
    lights.scale = OFF; on.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(on, 'onair', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, f in enumerate(faders):
        y1 = -.2 + (.14 if q in (0, 1, 6) else .07 if q in (2, 3) else 0)
        clip(f, 'fader', 'location', [(0, (f.location.x, -.2, .865)), (.6 + q * .08, (f.location.x, -.2, .865)), (1.6 + q * .08, (f.location.x, y1, .865 + (y1 + .2) * .15)), (D_, (f.location.x, y1, .865 + (y1 + .2) * .15))])
    for q, m in enumerate(meters):
        clip(m, 'meter', 'scale', [(t, (1, 1, .15 + .85 * abs(math.sin(t * (5 + q) + q)) * (.7 if q < 6 else .3))) for t in [i / 10 for i in range(41)]])
    return rt

for f in (science_lab, school_broadcast): f.keep_origin = True
ASSETS = {'ka_set_science_lab': science_lab, 'ka_set_school_broadcast': school_broadcast}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
