"""Sets (HD upgrades of the old cutaway rooms ka_room_pcbang / ka_room_reading_hall):
ka_set_pcbang: KURO PC방 (about 14 x 9 m): four rows of gaming stations (curved monitor with a game screen, RGB keyboard,
  mouse on a lit pad, headset, tower with glowing fans, gaming chair), partitions, a counter with a menu board, a ramen
  cooker and a drink fridge, a smoking-booth door, neon sign and RGB ceiling strips in a dark room.
  Clips: 'illuminate', 'rgb' (keyboards, fans and strips cycle colour), 'screens' (game screens switch).
ka_set_study_cafe: study cafe / reading hall (about 12 x 8 m): rows of private study booths with partitions, desk lamps,
  shelves and chairs, a silent room with open desks, a locker wall, an entrance kiosk, a small lounge with a coffee machine,
  and quiet signs.  Clips: 'illuminate', 'lamps'.
All names fictional (KURO).  run: python3 a_set_pcbang_study.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont, Image, ImageDraw
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair

PI = math.pi
OFF = (.001, .001, .001)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def game_tex(k):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(k)
        if k % 3 == 0:                                  # fantasy battlefield
            for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(60 + 120 * t), int(30 + 60 * t), int(90 - 30 * t)))
            for q in range(4): d.polygon([(r.randint(0, W), H_), (r.randint(0, W), r.randint(H_ // 3, H_ // 1)), (r.randint(0, W), H_)], fill=(30, 20, 40))
            for q in range(30): x, y = r.randint(0, W), r.randint(H_ // 2, H_); d.ellipse([x, y, x + 8, y + 8], fill=(255, r.randint(80, 200), 40))
        elif k % 3 == 1:                                # shooter HUD
            for y in range(H_): t = y / H_; d.line([(0, y), (W, y)], fill=(int(140 - 60 * t), int(150 - 50 * t), int(160 - 40 * t)))
            for q in range(6): x = r.randint(0, W - 120); d.rectangle([x, H_ * .35, x + r.randint(60, 140), H_], fill=(70 + q * 8, 70, 74))
            d.line([(W / 2 - 18, H_ / 2), (W / 2 + 18, H_ / 2)], fill=(80, 255, 80), width=3); d.line([(W / 2, H_ / 2 - 18), (W / 2, H_ / 2 + 18)], fill=(80, 255, 80), width=3)
            d.rectangle([20, H_ - 50, 220, H_ - 30], fill=(40, 200, 80)); d.text((W - 170, H_ - 60), '30 / 120', font=ImageFont.truetype(FB, 28), fill=(255, 255, 255))
        else:                                           # strategy map
            d.rectangle([0, 0, W, H_], fill=(40, 90, 50))
            for q in range(40): x, y = r.randint(0, W), r.randint(0, H_); d.ellipse([x, y, x + r.randint(20, 80), y + r.randint(20, 60)], fill=(30, 70, 40))
            for q in range(12): x, y = r.randint(0, W), r.randint(0, H_); d.rectangle([x, y, x + 14, y + 14], fill=(200, 60, 60) if q % 2 else (60, 120, 220))
            d.rectangle([W - 160, H_ - 120, W - 10, H_ - 10], fill=(10, 10, 10), outline=(200, 200, 200))
    return fn

def station(name, parent, loc, rz, k, keys_g, fans_g, scr_sets):
    g = node(name, parent, loc, (0, 0, rz))
    dm = mat('PC_Desk', 0x1a1a1e, 0, .35)
    rbox(f'{name}_desk', (1.0, .7, .04), (0, 0, .74), dm, g, .005)
    for s in (-1, 1): box(f'{name}_side{s}', (.03, .7, .72), (s * .5, 0, .36), dm, g)
    box(f'{name}_part', (.02, .7, .45), (.5, 0, .98), mat('PC_Part', 0x2a2a30, 0, .4), g)
    mon = node(f'{name}_mon', g, (0, .22, .76))
    stick(f'{name}_monpost', (0, .04, 0), (0, .04, .2), .018, M_blackmatte(), mon, 8)
    box(f'{name}_monfoot', (.3, .2, .015), (0, .04, .008), M_blackmatte(), mon)
    # curved screen: three tilted panels
    for q, a in ((-1, .22), (0, 0), (1, -.22)):
        p = node(f'{name}_pan{q}', mon, (q * .26 * math.cos(.22 if q else 0), q * q * .03, .36), (0, 0, a))
        box(f'{name}_panb{q}', (.27, .03, .34), (0, .015, 0), M_blackgloss(), p)
    sets = []
    for v in range(2):
        tx = _tex(f'pc_game{(k + v) % 6}.jpg', (960, 400), game_tex((k + v) % 6))
        o = plane_uv(f'{name}_scr{v}', .78, .32, (0, -.005 - v * .001, .36), mat(f'PC_Game{(k + v) % 6}', 0xffffff, 0, .3, tex=tx, emit_tex=True, emit=0xffffff, emit_s=1.6), mon)
        if v: o.scale = OFF
        sets.append(o)
    scr_sets.append(sets)
    rbox(f'{name}_kb', (.44, .14, .025), (-.03, -.12, .765), M_blackmatte(), g, .004)
    for c, col in enumerate(('r', 'g', 'b')):
        kg = box(f'{name}_kbglow{col}', (.42, .12, .004), (-.03, -.12, .779), glow(f'PC_RGB{col}', {'r': 0xff2a4a, 'g': 0x2aff8a, 'b': 0x3a6aff}[col], 6), g)
        if c: kg.scale = OFF
        keys_g[col].append(kg)
    box(f'{name}_pad', (.32, .26, .004), (.33, -.1, .762), glow('PC_PadGlow', 0x3a2aff, 1.2), g)
    sculpt_mouse = rbox(f'{name}_mouse', (.065, .11, .035), (.33, -.1, .78), M_blackgloss(), g, .015)
    hs = node(f'{name}_headset', g, (-.38, .1, .77))
    torus(f'{name}_hsband', .09, .012, (0, 0, .09), M_blackmatte(), hs, 24, 8, rot=(PI / 2, 0, 0), arc=PI)
    for s in (-1, 1): cyl(f'{name}_hscup{s}', .045, .03, (s * .09, -.015, .03), M_blackmatte(), hs, 16, rot=(PI / 2, 0, 0))
    tw = node(f'{name}_tower', g, (.35, .15, 0))
    rbox(f'{name}_case', (.22, .45, .48), (0, 0, .24), M_blackgloss(), tw, .01)
    box(f'{name}_glass', (.005, .42, .44), (-.112, 0, .25), mat('PC_SideGlass', 0x101014, 0, .05, transm=.6, alpha=.5), tw)
    for c, col in enumerate(('r', 'g', 'b')):
        for q in range(2):
            fg = cyl(f'{name}_fan{col}{q}', .06, .01, (-.1, -.1 + q * .17, .3), glow(f'PC_RGB{col}', {'r': 0xff2a4a, 'g': 0x2aff8a, 'b': 0x3a6aff}[col], 6), tw, 18, rot=(0, PI / 2, 0))
            if c: fg.scale = OFF
            fans_g[col].append(fg)
    ch = exec_chair(f'{name}_chair', g, (0, -.65, 0), PI)
    return g

def pcbang(rt):
    X0, X1, Y0, Y1, H = -7, 7, -4.5, 4.5, 3.0
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('PC_Floor', 0x2a2a2e, 0, .5, tex='tile_checker_col.jpg', coat=.3), rt), 1.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('PC_Ceil', 0x101014, 0, .9), rt)
    wm = mat('PC_Wall', 0x3a3a46, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(1.0, 2.2, 0, 2.2)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    keys_g = {'r': [], 'g': [], 'b': []}; fans_g = {'r': [], 'g': [], 'b': []}; scr_sets = []
    k = 0
    for row, y in enumerate((-1.6, .3, 2.2)):
        for c in range(8):
            x = -5.6 + c * 1.02
            rz = 0 if row != 1 else PI
            yy = y + (.0 if row != 1 else .7)
            station(f'st{row}{c}', rt, (x, yy if row != 1 else y, 0), rz, k, keys_g, fans_g, scr_sets); k += 1
    box('back_divider', (8.4, .04, 1.25), (-2.0, .65, .62 + .3), mat('PC_Div', 0x2a2a30, 0, .4), rt)
    # counter at front-right
    ct = node('counter', rt, (5.0, -3.4, 0))
    rbox('ct_body', (2.8, .6, 1.05), (0, 0, .52), mat('PC_Counter', 0x18181c, 0, .35), ct, .01)
    box('ct_led', (2.8, .01, .04), (0, -.305, .9), glow('PC_CtLED', 0x2aa0ff, 6), ct)
    rbox('ct_pos', (.35, .3, .14), (-.8, .05, 1.12), M_blackmatte(), ct, .01)
    rbox('ramen_cooker', (.5, .45, .35), (.6, .05, 1.23), M_satin(), ct, .02)
    box('drink_fridge', (.8, .6, 1.9), (6.3, -2.2, .95), mat('PC_Fridge', 0xe8e8ec, 0, .4), rt)
    box('drink_fridge_lit', (.7, .02, 1.6), (5.89, -2.2, 1.0), glow('PC_FridgeLit', 0xf0f4ff, 2.5), rt, rot=(0, 0, PI / 2))
    menu = sign('menu', ['MENU', '라면 4,000  핫도그 3,000', '음료 2,000  1시간 1,500'], 2.4, 1.0, (5.0, Y0 + .085, 2.1), (14, 14, 18), (255, 220, 60), rt, rot=(0, 0, PI), res=(900, 380), emit=1.4)
    neon = sign('neon', ['KURO PC'], 2.6, .5, (-2.0, Y1 - .085, 2.35), (8, 8, 12), (255, 60, 200), rt, res=(900, 170), emit=3.0)
    box('smoke_door', (1.0, .06, 2.1), (X0 + .06, 3.0, 1.05), mat('PC_SmokeDoor', 0x3a3a42, .3, .4), rt, rot=(0, 0, PI / 2))
    sign('smoke_sign', ['흡연실'], .5, .16, (X0 + .1, 3.0, 2.3), (30, 30, 36), (255, 255, 255), rt, rot=(0, 0, PI / 2), res=(400, 130), emit=.8)
    strips = {'r': [], 'g': [], 'b': []}
    for c, col in enumerate(('r', 'g', 'b')):
        for q in range(4):
            sg = box(f'strip{col}{q}', (12.5, .04, .03), (0, -3.5 + q * 2.3, H - .02), glow(f'PC_RGB{col}', {'r': 0xff2a4a, 'g': 0x2aff8a, 'b': 0x3a6aff}[col], 6), rt)
            if c: sg.scale = OFF
            strips[col].append(sg)
    lights = node('lights', rt)
    for i in range(4): box(f'dl{i}', (.6, .6, .03), (-5 + i * 3.3, -3.6, H - .02), glow('PC_DL', 0xfff0e0, 6), lights)
    for y in (-2.2, .3, 2.8):
        for i in range(5): cyl(f'rowdl{y}{i}', .08, .01, (-5.4 + i * 1.9, y, H - .01), glow('PC_RowDL', 0xffe4c8, 9), lights, 16)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for c, col in enumerate(('r', 'g', 'b')):
        on, off_ = (1, 1, 1), OFF
        keys = []
        for q in range(7):
            t = q * 1.0; act = (q % 3) == c
            keys += [(t, on if act else off_), (t + .99, on if act else off_)]
        for o in keys_g[col] + fans_g[col] + strips[col]: clip(o, 'rgb', 'scale', keys)
    for i, (a, b) in enumerate(scr_sets):
        t0 = 1.0 + (i % 6) * .4
        clip(a, 'screens', 'scale', [(0, (1, 1, 1)), (t0, (1, 1, 1)), (t0 + .01, OFF), (4.0, OFF)])
        clip(b, 'screens', 'scale', [(0, OFF), (t0, OFF), (t0 + .01, (1, 1, 1)), (4.0, (1, 1, 1))])
    return rt

def study_cafe(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4, 4, 2.8
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('SC_Floor', 0xffffff, 0, .45, tex='wood_pine_col.jpg', coat=.3), rt), 1.2)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('SC_Ceil', 0xf4f4f0, 0, .9), rt)
    wm = mat('SC_Wall', 0xe8e6e0, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(9.6, 10.8, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    tm = mat('SC_Desk', 0xffffff, 0, .4, tex='wood_pine_col.jpg')
    pm = mat('SC_Part', 0xd8dcd4, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.5)
    lamps = []
    for row in range(3):
        for c in range(8):
            x = -5.2 + c * .95; y = -1.6 + row * 1.8
            g = node(f'booth{row}{c}', rt, (x, y, 0))
            rbox(f'b{row}{c}_desk', (.9, .6, .03), (0, .1, .74), tm, g, .005)
            for s in (-1, 1): box(f'b{row}{c}_side{s}', (.025, .7, 1.35), (s * .46, .05, .68), pm, g)
            box(f'b{row}{c}_front', (.9, .025, 1.35), (0, .4, .68), pm, g)
            box(f'b{row}{c}_shelf', (.86, .2, .02), (0, .3, 1.15), tm, g)
            for q in range(3): box(f'b{row}{c}_bk{q}', (.035, .16, .22), (-.3 + q * .05, .3, 1.27), mat(f'SC_Book{q}', [0x8a2a24, 0x24406a, 0xd8c8a0][q], 0, .6), g)
            box(f'b{row}{c}_lamp', (.5, .04, .02), (0, .25, 1.12), mat('SC_LampBody', 0xf0f0f0, 0, .4), g)
            lg = box(f'b{row}{c}_lampglow', (.48, .03, .005), (0, .25, 1.108), glow('SC_LampGlow', 0xfff4dc, 8), g); lg.scale = OFF; lamps.append(lg)
            ch = node(f'b{row}{c}_chair', g, (0, -.35, 0))
            cm = mat('SC_Chair', 0x4a5a6a, 0, .5)
            rbox(f'b{row}{c}_seat', (.42, .42, .06), (0, 0, .45), cm, ch, .02); rbox(f'b{row}{c}_back', (.4, .05, .4), (0, -.2, .72), cm, ch, .02)
            cyl(f'b{row}{c}_post', .02, .4, (0, 0, .04), M_satin(), ch, 8)
            if (row + c) % 3 == 0: rbox(f'b{row}{c}_book', (.3, .21, .015), (0, 0, .76), mat('SC_Pages', 0xf2eee4, 0, .8), g, .003)
    # silent room open desks at the left
    for k in range(3):
        uv_box(rbox(f'open_desk{k}', (2.0, .7, .04), (-4.9, 2.6 + 0 * k, .74), tm, rt, .005), 1.0) if k == 0 else None
    lk = node('lockers', rt, (X1 - .25, -.5, 0))
    for q in range(4):
        for z in range(4): rbox(f'lk{q}{z}', (.38, .45, .45), (0, -1.0 + q * .5, .25 + z * .47), mat('SC_Locker', 0x8ab0c8, .3, .4), lk, .01)
    ks = node('kiosk', rt, (X1 - .6, Y0 + .6, 0))
    rbox('ks_body', (.4, .4, 1.1), (0, 0, .55), M_satin(), ks, .01); box('ks_scr', (.34, .02, .26), (0, -.2, 1.0), glow('SC_Kiosk', 0xe8f0ff, 1.5), ks, rot=(.5, 0, 0))
    lg_ = node('lounge', rt, (-4.6, -3.2, 0))
    rbox('lg_table', (1.2, .6, .04), (0, 0, .74), tm, lg_, .01)
    rbox('coffee_machine', (.35, .4, .5), (1.2, .1, .99), M_blackgloss(), lg_, .02)
    box('lg_counter', (.8, .5, .74), (1.2, .1, .37), mat('SC_Counter', 0xf0f0ec, 0, .4), lg_)
    sign('quiet', ['쉿! 조용히 해 주세요'], 1.8, .3, (0, Y1 - .085, 2.25), (250, 250, 246), (40, 40, 40), rt, res=(900, 150), emit=.2)
    sign('cafe_name', ['KURO 스터디카페'], 2.0, .35, (2.0, Y0 + .085, 2.3), (40, 60, 90), (255, 255, 255), rt, rot=(0, 0, PI), res=(900, 160), emit=.6)
    plant('plant0', rt, (X0 + .4, Y0 + .4, 0), 1.4)
    lights = node('lights', rt)
    for i in range(4):
        for j in range(2): box(f'panel{i}{j}', (1.2, .6, .04), (-4.5 + i * 3, -1.8 + j * 3.6, H - .03), glow('SC_Panel', 0xfff8ec, 4), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, b in enumerate(lamps):
        t0 = .3 + k * .12
        clip(b, 'lamps', 'scale', [(0, OFF), (t0, OFF), (t0 + .02, (1, 1, 1)), (4.0, (1, 1, 1))])
    return rt

for f in (pcbang, study_cafe): f.keep_origin = True
ASSETS = {'ka_set_pcbang': pcbang, 'ka_set_study_cafe': study_cafe}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
