"""Sets: a subway station exit on a rainy night street, and an apartment balcony at night.
ka_set_subway_exit: KURO역 3번 출구 (20 x 14 m street corner): a stair-and-escalator mouth going down under a curved
  glass canopy with a lit exit number sign, handrails, a station name board, a wet sidewalk with tactile paving, a
  bus-lane road with lane marks, shop fronts with signs, a street lamp row, a bike rack and a kiosk.  Clips:
  'illuminate', 'rain' (rain falls), 'escalator' (the escalator steps move), 'flicker' (a shop sign flickers).
ka_set_apt_balcony: KURO 아파트 베란다 (4.8 x 1.8 m enclosed balcony): a sliding window band with frames, a floor-tile
  utility side with a washing machine and dryer, a standing laundry rack hung with clothes and towels, pot plants,
  a folding chair, a storage cabinet, and outside a night view of apartment towers with lit windows.  Clips:
  'illuminate', 'laundry' (the clothes sway), 'window' (a sliding window opens), 'city' (far windows switch on and off).
All names fictional.  run: python3 a_set_subwayexit_balcony.py [name ...]"""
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
OFF2 = (.0012, .0012, .0012)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def tactile_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(220, 180, 40))
    for i in range(8):
        for j in range(8): d.ellipse([i * 32 + 8, j * 32 + 8, i * 32 + 24, j * 32 + 24], fill=(240, 200, 60))

def subway_exit(rt):
    rr = random.Random(2101)
    asph = mat('SE_Asph', 0x1c1e22, 0, .32, coat=.5)
    box('road', (30, 8, .04), (0, 4, -.02), asph, rt)
    for k in range(10): box(f'dash{k}', (1.6, .14, .005), (-13 + k * 3, 4, .003), mat('SE_Lane', 0xe8e8e8, 0, .4), rt)
    box('busline', (30, .2, .005), (0, 1.6, .003), mat('SE_Bus', 0x2a5ad8, 0, .4), rt)
    wmat = mat('SE_Walk', 0xffffff, 0, .35, tex=_tex('se_walk.jpg', (512, 512), tile_tex((120, 116, 110), (80, 78, 74), 8)), coat=.45)
    for nm, (xa, xb, ya, yb) in (('walk_l', (-15, -3.7, -7, 0)), ('walk_r', (-.3, 15, -7, 0)), ('walk_m', (-3.7, -.3, -2.0, 0)), ('walk_b', (-3.7, -.3, -7, -6.3))):
        uv_box(box(nm, (xb - xa, yb - ya, .16), ((xa + xb) / 2, (ya + yb) / 2, .08), wmat, rt), 1.0)
    box('curb', (30, .2, .18), (0, -.05, .09), mat('SE_Curb', 0x8a8a86, 0, .6), rt)
    plane_uv('tactile', 30, .4, (0, -1.4, .165), mat('SE_Tact', 0xffffff, 0, .5, tex=_tex('se_tact.jpg', (256, 256), tactile_fn)), rt, rot=(-PI / 2, 0, 0))
    # exit mouth
    ex = node('exit', rt, (-2, -3.6, .16))
    for sx in (-1, 1): box(f'ex_wall{sx}', (.2, 4.6, 3.5), (sx * 1.6, -.4, -.85), mat('SE_Gran', 0x6a6a6e, .1, .4), ex)
    box('ex_back', (3.4, .2, 3.5), (0, -2.6, -.85), mat('SE_Gran', 0x6a6a6e, .1, .4), ex)
    box('ex_pit', (3.4, 1.0, .05), (0, -2.1, -2.42), mat('SE_Step', 0x8a8a8a, 0, .5), ex)
    box('ex_tunnel', (3.0, .05, 2.4), (0, -2.48, -1.2), mat('SE_Tun2', 0x2a2a2a, 0, .4, emit=0xf0f4ff, emit_s=.5), ex)
    for k in range(14):
        z = -k * .17; y = 1.4 - k * .3
        box(f'step{k}', (1.6, .32, .17), (-.6, y, z - .085), mat('SE_Step', 0x8a8a8a, 0, .5), ex)
        box(f'nose{k}', (1.6, .04, .01), (-.6, y + .14, z), mat('SE_Nose', 0xd8b020, 0, .5), ex)
    esc = node('escalator', ex, (.85, 0, 0))
    box('esc_skirt', (.05, 4.6, .9), (-.5, -.6, -.9), M_satin(), esc, rot=(-.52, 0, 0))
    box('esc_skirt2', (.05, 4.6, .9), (.5, -.6, -.9), M_satin(), esc, rot=(-.52, 0, 0))
    steps = node('esc_steps', esc, (0, 0, 0))
    for k in range(16): box(f'es{k}', (.9, .28, .04), (0, 1.4 - k * .3, -k * .17), mat('SE_EscStep', 0x3a3a3e, .6, .4), steps)
    for sx in (-1, 1): stick(f'esc_rail{sx}', (sx * .5, 1.8, .9), (sx * .5, -3.0, -1.7), .04, mat('SE_Rubber', 0x1a1a1a, 0, .5), esc, 8)
    for sx in (-1.45, .3):
        stick(f'rail{sx}', (sx, 1.8, .9), (sx, -3.0, -1.7), .025, M_chrome(), ex, 8)
    # canopy: arched glass on a steel frame
    for k in range(5):
        y = 1.6 - k * 1.0
        torus(f'arch{k}', 1.75, .05, (0, y, 2.2), mat('SE_Steel', 0x3a4a5a, .7, .35), ex, 32, 6, rot=(PI / 2, 0, 0), arc=PI)
    for k in range(7):
        a = k * PI / 6
        stick(f'purlin{k}', (1.75 * math.cos(a), 1.6, 2.2 + 1.75 * math.sin(a)), (1.75 * math.cos(a), -2.4, 2.2 + 1.75 * math.sin(a)), .03, mat('SE_Steel', 0x3a4a5a, .7, .35), ex, 6)
    glass = lathe('canopy_glass', [(1.73, 0), (1.73, 4.0)], (0, 1.6, 2.2), mat('SE_CGlass2', 0xa8c8d8, 0, .05, alpha=.08, transm=.6, double=True), ex, 32, angle=PI, close_top=False, close_bot=False)
    glass.rotation_euler = (PI / 2, 0, 0)
    for sx in (-1, 1): stick(f'post{sx}', (sx * 1.75, 1.6, 0), (sx * 1.75, 1.6, 2.2), .06, mat('SE_Steel', 0x3a4a5a, .7, .35), ex, 10)
    nb = node('num', ex, (1.75, 1.7, 2.5))
    sign('num_sign', ['3'], .5, .5, (0, 0, 0), 0x1a6a3a, 0xffffff, nb, rot=(0, 0, PI), fs=150, emit=3.0, res=(256, 256))
    sign('ex_name', ['KURO역  3번 출구', 'KURO Stn. Exit 3'], 2.6, .45, (0, 1.75, 1.85), 0x1a3a6a, 0xffffff, ex, rot=(0, 0, PI), fs=52, emit=2.5)
    # shops
    names = [('KURO 편의점', 0x1a8a4a), ('구로 김밥', 0xd83a2a), ('KURO 약국', 0x2a6ad8), ('카페 쿠로', 0x3a2a1a), ('KURO 안경', 0xd8a020)]
    flick = None
    for k, (nm, c) in enumerate(names):
        x = -12 + k * 6
        uv_box(box(f'shop{k}', (5.8, .3, 4.0), (x, -7.2, 2.0), mat('SE_Facade', 0xffffff, 0, .7, tex='concrete_col.jpg'), rt), 1.0)
        box(f'shop{k}_glass', (5.0, .05, 2.6), (x, -7.03, 1.45), mat(f'SE_ShopH{k}', 0x2a2a22, 0, .05, emit=(0xfff0d0, 0xffe0b0, 0xe8f4ff, 0xffd8a0, 0xf8f8f8)[k], emit_s=.9), rt)
        sgn = node(f'ssign{k}', rt, (x, -7.0, 3.2))
        sign(f'ssign{k}_p', [nm], 4.0, .7, (0, 0, 0), c, 0xffffff, sgn, rot=(0, 0, PI), fs=90, emit=2.5)
        if k == 1: flick = sgn
        box(f'awning{k}', (5.6, .9, .06), (x, -6.6, 2.9), mat(f'SE_Awn{k}', c, 0, .6), rt, rot=(.25, 0, 0))
    for k in range(5):
        x = -12 + k * 6
        lp = node(f'lamp{k}', rt, (x + 3, -.5, .16))
        stick(f'lamp{k}_p', (0, 0, 0), (0, 0, 6.0), .07, mat('SE_Pole', 0x3a3e44, .6, .4), lp, 10)
        stick(f'lamp{k}_a', (0, 0, 6.0), (0, 1.2, 6.2), .05, mat('SE_Pole', 0x3a3e44, .6, .4), lp, 8)
        box(f'lamp{k}_h', (.3, .6, .12), (0, 1.3, 6.15), mat('SE_Pole', 0x3a3e44, .6, .4), lp)
    for k in range(4): torus(f'bike{k}', .35, .02, (6 + k * .6, -2.4, .5), M_chrome(), rt, 16, 4, rot=(PI / 2, 0, PI / 2), arc=PI)
    kiosk = node('kiosk', rt, (9, -4.2, .16))
    rbox('ki_b', (1.8, 1.4, 2.2), (0, 0, 1.1), mat('SE_Kiosk', 0x2a6a4a, .2, .4), kiosk, .05)
    box('ki_win', (1.4, .04, .8), (0, -.71, 1.3), mat('SE_KWin', 0x2a2a22, 0, .05, emit=0xfff0d0, emit_s=1.6), kiosk)
    for k in range(5): box(f'ki_mag{k}', (.22, .02, .3), (-.55 + k * .27, -.75, .7), mat(f'SE_Mag{k}', (0xd83a2a, 0x2a6ad8, 0xf0c020, 0x3a8a3a, 0xe8e8e8)[k], 0, .5), kiosk)
    lights = node('lights', rt)
    for k in range(5):
        x = -12 + k * 6 + 3
        sphere(f'lamp{k}_l', .14, (x, .8, 6.3), glow('SE_LampG', 0xffd8a0, 30), lights, 10, 8, scale=(1, 1.8, .5))
    box('can_l', (1.6, 3.0, .03), (-2, -4.6, 2.3), glow('SE_CanL', 0xf0f4ff, 6), lights)
    lights.scale = OFF
    rain = node('rain', rt, (0, 0, 0))
    rm = mat('SE_Rain', 0xc8d8e8, 0, .1, alpha=.25)
    for k in range(380):
        x = rr.uniform(-14, 14); y = rr.uniform(-7, 7); z = rr.uniform(0, 9)
        stick(f'drop{k}', (x, y, z), (x - .03, y, z - .45), .006, rm, rain, 3)
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    kk = []
    for c_ in range(6): kk += [(c_ * 1.0, (0, 0, 0)), (c_ * 1.0 + .999, (0, 0, -9))]
    clip(rain, 'rain', 'location', kk, linear=True)
    kk = []
    for c_ in range(12): kk += [(c_ * .5, (0, 0, 0)), (c_ * .5 + .499, (0, -.3, -.17))]
    clip(steps, 'escalator', 'location', kk, linear=True)
    clip(flick, 'flicker', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (1.05, OFF2), (1.15, (1, 1, 1)), (1.2, OFF2), (1.5, (1, 1, 1)), (3.6, (1, 1, 1)), (3.65, OFF2), (3.9, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def cityview_fn(im, d):
    W, H_ = im.size; rr = random.Random(2102)
    for y in range(H_):
        t = y / H_; d.line([(0, y), (W, y)], fill=(int(14 + 30 * t), int(18 + 30 * t), int(40 + 40 * t)))
    for b in range(14):
        x0 = b * W / 14 + rr.uniform(-10, 10); bw = W / 14 - 18; top = rr.uniform(.12, .4) * H_
        d.rectangle([x0, top, x0 + bw, H_], fill=(26, 28, 36))
        d.rectangle([x0 + bw * .1, top - 18, x0 + bw * .5, top], fill=(30, 32, 40))
        for fl in range(int((H_ - top) / 22)):
            for c in range(5):
                if rr.random() < .45: d.rectangle([x0 + 6 + c * bw / 5, top + 10 + fl * 22, x0 + c * bw / 5 + bw / 5 - 4, top + 22 + fl * 22], fill=rr.choice([(255, 220, 150), (240, 240, 230), (255, 200, 120)]))
        d.text((x0 + bw * .2, top + 4), str(101 + b), fill=(180, 180, 190))

def apt_balcony(rt):
    X0, X1, Y0, Y1, H = -2.4, 2.4, -.9, .9, 2.4
    rr = random.Random(2103)
    uv_box(box('floor', (4.8, 1.8, .04), (0, 0, -.02), mat('AB_Tile', 0xffffff, 0, .4, tex=_tex('ab_tile.jpg', (512, 512), tile_tex((176, 170, 160), (140, 136, 128), 4))), rt), 1.0)
    box('ceiling', (4.8, 1.8, .04), (0, 0, H + .02), mat('AB_Ceil', 0xf0eee8, 0, .9), rt)
    wm = mat('AB_Wall', 0xe8e4dc, 0, .85)
    wall('w_in', (X0, Y1), (X1, Y1), rt, [(1.6, 3.8, 0, 2.15)], z1=H, m=wm, t=.15)
    box('in_glass', (2.2, .03, 2.15), (.1, Y1, 1.08), mat('AB_InGlass', 0xd8e4e8, 0, .03, alpha=.15, transm=.8), rt)
    box('in_room', (2.2, .04, 2.0), (.1, Y1 + .9, 1.0), mat('AB_Room2', 0x3a3028, 0, .8, emit=0xc89868, emit_s=.18), rt)
    for sx in (-1, 1): wall(f'w_end{sx}', (sx * 2.4, Y0), (sx * 2.4, Y1), rt, [], z1=H, m=wm, t=.12)
    box('parapet', (4.8, .15, .9), (0, Y0, .45), mat('AB_Wall', 0xe8e4dc, 0, .85), rt)
    # sliding windows
    fr = mat('AB_Frame', 0xf4f4f0, .2, .35)
    gl = mat('AB_Glass', 0xd8e4e8, 0, .02, alpha=.12, transm=.9)
    box('sill', (4.8, .25, .06), (0, Y0, .93), fr, rt)
    box('head', (4.8, .25, .08), (0, Y0, H - .04), fr, rt)
    slider = None
    for k in range(4):
        x = -1.8 + k * 1.2; yy = Y0 - .04 + (k % 2) * .07
        g = node(f'win{k}', rt, (x, yy, 0))
        for sx in (-1, 1): box(f'win{k}_st{sx}', (.05, .05, 1.38), (sx * .6, 0, 1.65), fr, g)
        box(f'win{k}_t', (1.25, .05, .05), (0, 0, 2.32), fr, g); box(f'win{k}_b', (1.25, .05, .05), (0, 0, .98), fr, g)
        box(f'win{k}_g', (1.15, .01, 1.3), (0, 0, 1.65), gl, g)
        if k == 2: slider = g
    view = node('view', rt, (0, -40, 0))
    plane_uv('city', 90, 36, (0, 0, 12), mat('AB_City', 0xffffff, 0, .9, tex=_tex('ab_city.jpg', (2048, 820), cityview_fn), emit=0xffffff, emit_tex=True, emit_s=1.0), view, rot=(0, 0, PI))
    cityb = node('city_blink', rt, (0, -38, 0))
    for k in range(40): box(f'cw{k}', (.6, .05, .4), (rr.uniform(-30, 30), 0, rr.uniform(3, 20)), glow('AB_Win', 0xffe0a0, 5), cityb)
    # utility side
    wm_ = node('washer', rt, (-1.9, .4, 0))
    rbox('wa_b', (.6, .6, .85), (0, 0, .43), mat('AB_App', 0xf4f4f2, .1, .3, coat=.5), wm_, .04)
    torus('wa_door', .2, .03, (0, -.31, .45), M_chrome(), wm_, 24, 6, rot=(PI / 2, 0, 0))
    cyl('wa_glass', .19, .01, (0, -.305, .45), mat('AB_WGlass', 0x2a3a4a, 0, .05, alpha=.5), wm_, 24, rot=(PI / 2, 0, 0))
    box('wa_panel', (.56, .02, .1), (0, -.31, .8), M_blackgloss(), wm_)
    rbox('dr_b', (.6, .6, .85), (0, 0, 1.3), mat('AB_App', 0xf4f4f2, .1, .3, coat=.5), wm_, .04)
    torus('dr_door', .2, .03, (0, -.31, 1.3), M_chrome(), wm_, 24, 6, rot=(PI / 2, 0, 0))
    box('cab', (.5, .5, 1.9), (-1.1, .55, .95), mat('AB_Cab', 0xe8e2d4, 0, .5), rt)
    for k in range(3): box(f'cab_l{k}', (.48, .01, .005), (-1.1, .3, .4 + k * .6), M_satin(), rt)
    # laundry rack
    rk = node('rack', rt, (.4, -.1, 0))
    for sx in (-1, 1):
        stick(f'rk_leg{sx}a', (sx * .8, -.35, 0), (sx * .8, 0, 1.6), .012, M_chrome(), rk, 6)
        stick(f'rk_leg{sx}b', (sx * .8, .35, 0), (sx * .8, 0, 1.6), .012, M_chrome(), rk, 6)
    for k in range(3): stick(f'rk_bar{k}', (-.85, -.1 + k * .1, 1.6 - abs(k - 1) * .04), (.85, -.1 + k * .1, 1.6 - abs(k - 1) * .04), .01, M_chrome(), rk, 6)
    clothes = []
    cols = (0xf4f4f0, 0x2a3a6a, 0xd85a6a, 0x6a8a5a, 0xe8d8a0, 0x8aa8c8, 0x3a3a3a)
    for k in range(7):
        cg = node(f'cloth{k}', rk, (-.72 + k * .24, (k % 3 - 1) * .1, 1.6))
        typ = k % 3
        if typ == 0:
            box(f'cl{k}_t', (.2, .015, .55), (0, 0, -.3), mat(f'AB_Cl{k}', cols[k], 0, .9), cg)
        elif typ == 1:
            box(f'cl{k}_body', (.22, .02, .45), (0, 0, -.28), mat(f'AB_Cl{k}', cols[k], 0, .9), cg)
            for sx in (-1, 1): box(f'cl{k}_sl{sx}', (.08, .02, .2), (sx * .14, 0, -.15), mat(f'AB_Cl{k}', cols[k], 0, .9), cg, rot=(0, sx * .5, 0))
        else:
            for sx in (-1, 1): box(f'cl{k}_leg{sx}', (.08, .02, .38), (sx * .05, 0, -.22), mat(f'AB_Cl{k}', cols[k], 0, .9), cg)
        for sx in (-1, 1): box(f'cl{k}_pin{sx}', (.012, .03, .04), (sx * .07, 0, 0), mat('AB_Pin', 0xd83a8a, 0, .5), cg)
        clothes.append(cg)
    for k, (x, s) in enumerate(((1.6, 1.0), (2.0, .8), (1.2, .7))):
        lathe(f'pot{k}', [(.0, 0), (.13 * s, 0), (.17 * s, .3 * s), (.18 * s, .32 * s)], (x, .55, 0), mat('AB_Pot', 0xb86a3a, 0, .7), rt, 16, close_top=False)
        for j in range(9):
            a = j * 2 * PI / 9
            sphere(f'pl{k}_{j}', .09 * s, (x + .09 * s * math.cos(a), .55 + .09 * s * math.sin(a), .38 * s + rr.uniform(0, .25) * s), mat('AB_Leaf', 0x3a7a3a, 0, .7), rt, 8, 6, scale=(1, 1, 1.6))
    ch = node('chair', rt, (1.6, -.3, 0), (0, 0, .4))
    box('ch_s', (.42, .4, .03), (0, 0, .45), mat('AB_Chair', 0x2a6a8a, 0, .6), ch)
    box('ch_b', (.42, .03, .4), (0, .2, .7), mat('AB_Chair', 0x2a6a8a, 0, .6), ch, rot=(-.2, 0, 0))
    for sx in (-1, 1): stick(f'ch_l{sx}', (sx * .2, -.2, 0), (sx * .2, .2, .9), .012, M_satin(), ch, 6); stick(f'ch_m{sx}', (sx * .2, .2, 0), (sx * .2, -.2, .45), .012, M_satin(), ch, 6)
    lights = node('lights', rt)
    sphere('bulb', .12, (0, 0, H - .1), glow('AB_Bulb', 0xffe4c0, 22), lights, 12, 8, scale=(1, 1, .5))
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, cg in enumerate(clothes): clip(cg, 'laundry', 'rotation_euler', [(i / 10, (.12 * math.sin(i / 10 * 2.2 + k), 0, .05 * math.sin(i / 10 * 1.7 + k))) for i in range(61)])
    x, y, z = slider.location
    clip(slider, 'window', 'location', [(0, (x, y, z)), (.8, (x, y, z)), (2.4, (x - 1.1, y, z)), (D_, (x - 1.1, y, z))])
    for k, ob in enumerate(cityb.children):
        t0 = rr.uniform(.5, 5)
        clip(ob, 'city', 'scale', [(0, (1, 1, 1) if k % 2 else OFF), (t0, (1, 1, 1) if k % 2 else OFF), (t0 + .05, OFF if k % 2 else (1, 1, 1)), (D_, OFF if k % 2 else (1, 1, 1))])
    return rt

for f in (subway_exit, apt_balcony): f.keep_origin = True
ASSETS = {'ka_set_subway_exit': subway_exit, 'ka_set_apt_balcony': apt_balcony}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
