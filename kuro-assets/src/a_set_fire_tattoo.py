"""Walk-in sets: a fire station truck bay, and a tattoo studio.
ka_set_fire_station: KURO 119 안전센터 apparatus bay (about 14 x 11 m): a red pumper truck with cab, glazing, chrome
  bumper, roof light bar, ladder, side compartments and hose reel; two roll-up doors, turnout-gear lockers with yellow
  coats and helmets, a hose rack, a slide pole from the ceiling hatch, a dispatch board, red beacons.
  Clips: 'illuminate', 'alarm' (beacons and truck light bar flash), 'door' (right roll-up door rises).
ka_set_tattoo: KURO INK tattoo studio (about 7 x 5.5 m): a reclining tattoo chair, artist stool, rolling tray with a coil
  machine and ink bottles, an arm lamp, a wall of framed flash art, a neon 'KURO INK' sign, a mirror, a leather sofa,
  a glass display case and plants.  Clips: 'illuminate', 'neon' (neon flickers on), 'machine' (machine buzzes).
All names fictional (KURO).  run: python3 a_set_fire_tattoo.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex

PI = math.pi
OFF = (.001, .001, .001)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def fire_station(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5.5, 5.5, 6.0
    box('floor', (14, 11, .04), (0, 0, -.02), mat('FS_Floor', 0x8a8682, 0, .35, coat=.4), rt)
    for k, x in enumerate((-3.5, 3.5)):
        box(f'lane{k}', (.12, 9, .003), (x - 1.7, -.5, .002), mat('FS_Lane', 0xf0c020, 0, .5), rt)
        box(f'laneb{k}', (.12, 9, .003), (x + 1.7, -.5, .002), mat('FS_Lane', 0xf0c020, 0, .5), rt)
    box('ceiling', (14, 11, .04), (0, 0, H + .02), mat('FS_Ceil', 0xd8d8d4, 0, .8), rt)
    wm = mat('FS_Wall', 0xe8e4dc, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(4.2, 5.6, 0, 2.2)]), ('w_left', (X0, Y0), (X0, Y1), []),
                         ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(1.3, 5.7, 0, 4.6), (8.3, 12.7, 0, 4.6)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    box('wainscot_l', (.02, 11, 1.2), (X0 + .11, 0, .6), mat('FS_Wains', 0xb82a22, 0, .6), rt)
    box('wainscot_r', (.02, 11, 1.2), (X1 - .11, 0, .6), mat('FS_Wains', 0xb82a22, 0, .6), rt)
    # roll-up doors (segmented panels) + outside
    doors = []
    for k, cx in enumerate((-3.5, 3.5)):
        dn = node(f'rollup{k}', rt, (cx, Y0, 0))
        for q in range(12):
            box(f'ru{k}_{q}', (4.4, .05, .38), (0, 0, .19 + q * .38), mat('FS_Rollup', 0xc8ccd0, .7, .4), dn)
            box(f'ru{k}_g{q}', (4.4, .06, .02), (0, 0, .38 + q * .38), M_satin(), dn)
        for q in range(4): box(f'ru{k}_win{q}', (.7, .06, .22), (-1.5 + q, 0, 2.9), mat('FS_Glass', 0xffffff, 0, .05, transm=1, alpha=.4), dn)
        doors.append(dn)
    box('apron_out', (20, 6, .04), (0, Y0 - 3, -.03), mat('FS_Apron', 0x7a7a78, 0, .8), rt)
    # fire truck in left bay, nose toward the doors (-y)
    tk = node('truck', rt, (-3.5, -.3, 0))
    red = mat('FS_Red', 0xb8100c, .4, .25, coat=1)
    box('tk_body', (2.5, 6.0, 2.3), (0, 1.0, 1.65), red, tk)
    box('tk_cab', (2.5, 2.4, 2.4), (0, -3.2, 1.75), red, tk)
    box('tk_cab_roof', (2.4, 1.4, .3), (0, -2.9, 3.05), red, tk)
    glass = mat('FS_TkGlass', 0x101418, .2, .05, coat=1)
    box('tk_windshield', (2.3, .04, 1.0), (0, -4.42, 2.3), glass, tk)
    for sx in (-1, 1):
        box(f'tk_sidewin{sx}', (.04, 1.8, .8), (sx * 1.26, -3.2, 2.3), glass, tk)
        for q in range(4):
            box(f'tk_comp{sx}{q}', (.03, 1.25, 1.5), (sx * 1.26, -1.3 + q * 1.45, 1.4), mat('FS_Comp', 0xc0c4c8, .9, .25), tk)
            box(f'tk_comph{sx}{q}', (.04, .2, .04), (sx * 1.28, -1.3 + q * 1.45, 1.1), M_chrome(), tk)
        box(f'tk_stripe{sx}', (.02, 8.3, .12), (sx * 1.27, -.15, .95), mat('FS_Stripe', 0xf4f0e0, 0, .3, emit=0x404030, emit_s=.5), tk)
    for (y, sx) in [(-3.0, -1), (-3.0, 1), (1.2, -1), (1.2, 1), (2.6, -1), (2.6, 1)]:
        cyl(f'tk_tire{y}{sx}', .5, .35, (sx * 1.1, y, .5), mat('FS_Tire', 0x111111, 0, .8), tk, 20, rot=(0, PI / 2, 0))
        cyl(f'tk_rim{y}{sx}', .28, .37, (sx * 1.1, y, .5), M_chrome(), tk, 16, rot=(0, PI / 2, 0))
    for sx in (-1, 1):
        box(f'tk_doorline{sx}', (.035, .02, 1.9), (sx * 1.262, -2.3, 1.8), M_blackmatte(), tk)
        stick(f'tk_mirarm{sx}', (sx * 1.25, -4.1, 2.4), (sx * 1.55, -4.2, 2.4), .02, M_chrome(), tk, 6)
        rbox(f'tk_mirror{sx}', (.08, .2, .45), (sx * 1.6, -4.2, 2.3), M_chrome(), tk, .03)
        box(f'tk_step{sx}', (.3, .7, .05), (sx * 1.3, -3.2, .75), mat('FS_Tread', 0xc0c4c8, .9, .4), tk)
    box('tk_bumper', (2.7, .2, .35), (0, -4.5, .65), M_chrome(), tk)
    box('tk_grille', (1.6, .04, .7), (0, -4.42, 1.25), M_chrome(), tk)
    for sx in (-1, 1): box(f'tk_head{sx}', (.3, .04, .18), (sx * 1.0, -4.43, 1.3), glow('FS_Head', 0xfff6e0, 6), tk)
    sign('fs_truck_no', ['KURO 119  펌프 1'], 2.0, .25, (1.272, 1.0, 2.25), (184, 16, 12), (250, 240, 220), tk, rot=(0, 0, PI / 2), res=(900, 110), emit=0)
    lbar = node('lightbar', tk)
    for q in range(6):
        box(f'tk_lb{q}', (.32, .3, .15), (-.85 + q * .34, -3.1, 3.27), glow(f'FS_LB{q % 2}', (0xff1a10, 0x2a50ff)[q % 2], 25), lbar)
    for sx in (-.5, .5): stick(f'tk_ladrail{sx}', (sx, -2.5, 2.95), (sx, 4.2, 2.95), .04, mat('FS_Alu', 0xd8dcdf, .9, .3), tk, 6)
    for q in range(22): stick(f'tk_rung{q}', (-.5, -2.4 + q * .3, 2.95), (.5, -2.4 + q * .3, 2.95), .015, mat('FS_Alu', 0xd8dcdf, .9, .3), tk, 4)
    cyl('tk_reel', .35, .9, (0, 4.05, 1.5), mat('FS_Hose', 0xd8c890, 0, .7), tk, 18, rot=(0, PI / 2, 0))
    # gear lockers on right wall facing -x
    gl = node('gear', rt, (X1 - .5, 1.0, 0), (0, 0, -PI / 2))
    for q in range(8):
        x = -3.5 + q * 1.0
        box(f'gl_back{q}', (.95, .05, 2.2), (x, .35, 1.1), mat('FS_Locker', 0x4a4e52, .5, .5), gl)
        box(f'gl_shelf{q}', (.95, .45, .03), (x, .12, 1.9), M_satin(), gl)
        rbox(f'gl_coat{q}', (.6, .25, .9), (x, .1, 1.3), mat('FS_Turnout', 0xc8a020, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.8), gl, .06)
        box(f'gl_tape{q}', (.6, .01, .06), (x, -.03, 1.15), mat('FS_Refl', 0xe0f0e0, .5, .2, emit=0x606860, emit_s=.4), gl)
        rbox(f'gl_pants{q}', (.55, .3, .4), (x, .05, .2), mat('FS_Turnout', 0xc8a020, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.8), gl, .05)
        sphere(f'gl_helmet{q}', .17, (x, .12, 2.05), mat('FS_Helmet', (0xd8d0c0, 0x1a1a1a, 0xc8a020)[q % 3], .1, .3, coat=1), gl, 14, 10, scale=(1, 1.2, .8))
        rbox(f'gl_boots{q}', (.3, .3, .35), (x, -.05, .175), M_blackmatte(), gl, .04)
    # hose rack on left wall
    hr = node('hoserack', rt, (X0 + .35, 1.5, 0), (0, 0, PI / 2))
    for q in range(5):
        torus(f'hr_coil{q}', .32, .07, (-1.6 + q * .8, .05, 1.3), mat('FS_HoseC', (0xd8c890, 0xb82a22)[q % 2], 0, .7), hr, 20, 8, rot=(PI / 2, 0, 0))
    box('hr_bar', (4.2, .08, .08), (0, .15, 1.7), M_satin(), hr)
    # pole + hatch
    stick('pole', (2.0, 3.8, 0), (2.0, 3.8, H), .05, M_chrome(), rt, 16)
    cyl('pole_mat', .8, .08, (2.0, 3.8, .04), mat('FS_Mat', 0x1a1a1a, 0, .9), rt, 24)
    cyl('pole_hatch', .7, .05, (2.0, 3.8, H - .01), mat('FS_Hatch', 0x3a3a3e, .4, .5), rt, 24)
    sign('fs_name', ['KURO 소방서  119 안전센터'], 5.0, .6, (0, Y1 - .11, 4.8), (184, 16, 12), (250, 245, 235), rt, res=(1400, 168), emit=0)
    sign('fs_board', ['출동 현황', '펌프 1  대기', '구급 1  출동', '구조 1  대기'], 1.6, 1.0, (-2.5, Y1 - .11, 2.0), (20, 30, 40), (120, 255, 140), rt, res=(640, 400), emit=3)
    box('fs_board_frame', (1.7, .04, 1.1), (-2.5, Y1 - .09, 2.0), M_blackmatte(), rt)
    beacons = node('beacons', rt)
    for x in (-5.5, 0, 5.5):
        cyl(f'beacon_base{x}', .1, .06, (x, Y1 - .15, 4.0), M_satin(), rt, 12, rot=(PI / 2, 0, 0))
        sphere(f'beacon{x}', .12, (x, Y1 - .25, 4.0), glow('FS_Beacon', 0xff1a10, 30), beacons, 12, 8)
    beacons.scale = OFF
    lights = node('lights', rt)
    for x in (-5, -1.7, 1.7, 5):
        for y in (-3, 0, 3): box(f'hb{x}{y}', (1.4, .3, .05), (x, y, H - .06), glow('FS_Panel', 0xf4f8ff, 18), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    on = [(t, (1, 1, 1) if int(t * 4) % 2 == 0 else OFF) for t in [i / 8 for i in range(33)]]
    clip(beacons, 'alarm', 'scale', on)
    clip(lbar, 'alarm', 'scale', [(t, s if s != OFF else (1, 1, .001)) for t, s in on])
    d = doors[1]; p = tuple(d.location)
    clip(d, 'door', 'location', [(0, p), (.3, p), (3.0, (p[0], p[1] + .3, p[2] + 4.3)), (D_, (p[0], p[1] + .3, p[2] + 4.3))])
    d.location = p
    return rt

def flash_tex(seed):
    def fn(im, d):
        r = random.Random(seed); W, H_ = im.size
        d.rectangle([0, 0, W, H_], fill=(236, 226, 204))
        for k in range(4):
            cx, cy = (k % 2) * W / 2 + W / 4, (k // 2) * H_ / 2 + H_ / 4; s = W / 6
            c = [(170, 30, 30), (30, 90, 60), (30, 50, 120), (190, 130, 20)][r.randrange(4)]
            kind = r.randrange(4)
            if kind == 0:   # rose
                for j in range(5): d.ellipse([cx - s + j * 8, cy - s + j * 8, cx + s - j * 8, cy + s - j * 8], outline=(20, 20, 20), width=5, fill=c if j == 4 else None)
                d.polygon([(cx - s, cy + s * .6), (cx - s * 1.6, cy + s * 1.2), (cx - s * .6, cy + s)], fill=(30, 90, 60), outline=(20, 20, 20))
            elif kind == 1: # dagger
                d.polygon([(cx, cy - s * 1.4), (cx + s * .25, cy + s * .3), (cx - s * .25, cy + s * .3)], fill=(200, 205, 210), outline=(20, 20, 20), width=5)
                d.rectangle([cx - s * .6, cy + s * .3, cx + s * .6, cy + s * .45], fill=c, outline=(20, 20, 20), width=4)
                d.rectangle([cx - s * .12, cy + s * .45, cx + s * .12, cy + s * 1.1], fill=(90, 50, 30), outline=(20, 20, 20), width=4)
            elif kind == 2: # heart with banner
                d.ellipse([cx - s, cy - s * .7, cx, cy + s * .3], fill=c, outline=(20, 20, 20), width=5)
                d.ellipse([cx, cy - s * .7, cx + s, cy + s * .3], fill=c, outline=(20, 20, 20), width=5)
                d.polygon([(cx - s * .97, cy), (cx + s * .97, cy), (cx, cy + s * 1.1)], fill=c, outline=(20, 20, 20))
                d.rectangle([cx - s * 1.2, cy - s * .1, cx + s * 1.2, cy + s * .25], fill=(240, 230, 200), outline=(20, 20, 20), width=4)
            else:           # swallow / star
                pts = [(cx + s * math.cos(a) * (1 if i % 2 == 0 else .45), cy + s * math.sin(a) * (1 if i % 2 == 0 else .45)) for i, a in enumerate([-PI / 2 + j * PI / 5 for j in range(10)])]
                d.polygon(pts, fill=c, outline=(20, 20, 20), width=5)
    return fn

def tattoo(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.75, 2.75, 3.0
    box('floor', (7, 5.5, .04), (0, 0, -.02), mat('TT_Floor', 0xffffff, 0, .45, tex='wood_dark_col.jpg' if os.path.exists(os.path.join(TEX, 'wood_dark_col.jpg')) else None, coat=.3), rt)
    box('ceiling', (7, 5.5, .04), (0, 0, H + .02), mat('TT_Ceil', 0x1a1a1a, 0, .8), rt)
    dark = mat('TT_Wall', 0x24262a, 0, .85)
    brick = mat('TT_Brick', 0xffffff, 0, .85, tex='brick_red_col.jpg', ntex='brick_red_nrm.jpg', nstr=.8)
    for nm, a, b, m in (('w_back', (X0, Y1), (X1, Y1), brick), ('w_left', (X0, Y0), (X0, Y1), dark), ('w_right', (X1, Y0), (X1, Y1), dark), ('w_front', (X0, Y0), (X1, Y0), dark)):
        wall(nm, a, b, rt, [(5.6, 6.6, 0, 2.2)] if nm == 'w_front' else [], z1=H, m=m, t=.12)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_back'): uv_box(o, 1.0)
    # chair
    ch = node('tat_chair', rt, (-.3, .4, 0), (0, 0, .3))
    leather = mat('TT_Leather', 0x0e0e10, 0, .35, coat=.4, ntex='leather_black_nrm.jpg', nstr=.6)
    cyl('tc_base', .35, .06, (0, 0, .03), M_chrome(), ch, 24)
    stick('tc_col', (0, 0, .05), (0, 0, .5), .07, M_chrome(), ch, 12)
    rbox('tc_seat', (.6, .7, .14), (0, 0, .6), leather, ch, .05)
    rbox('tc_back', (.6, .8, .12), (0, .7, .85), leather, ch, .05, rot=(-1.1, 0, 0))
    rbox('tc_leg', (.55, .7, .12), (0, -.6, .5), leather, ch, .05, rot=(.35, 0, 0))
    rbox('tc_head', (.35, .25, .1), (0, 1.12, 1.07), leather, ch, .04, rot=(-1.1, 0, 0))
    for sx in (-1, 1): rbox(f'tc_arm{sx}', (.12, .55, .08), (sx * .42, .1, .78), leather, ch, .03)
    st = node('stool', rt, (.8, -.4, 0))
    cyl('st_base', .25, .03, (0, 0, .03), M_chrome(), st, 16)
    stick('st_col', (0, 0, .05), (0, 0, .5), .03, M_chrome(), st, 8)
    cyl('st_seat', .2, .08, (0, 0, .54), leather, st, 20)
    # rolling tray
    tr = node('tray', rt, (.9, .6, 0))
    cyl('tr_base', .25, .03, (0, 0, .03), M_satin(), tr, 16)
    stick('tr_col', (0, 0, .05), (0, 0, .95), .02, M_satin(), tr, 8)
    box('tr_top', (.5, .38, .02), (0, 0, .96), M_satin(), tr)
    box('tr_film', (.46, .34, .002), (0, 0, .972), mat('TT_Film', 0xd0e8ff, 0, .1, transm=.6, alpha=.6), tr)
    mach = node('machine', tr, (-.1, -.05, 1.0))
    box('mc_frame', (.04, .1, .06), (0, 0, .03), mat('TT_Machine', 0x8a2a8a, .8, .3), mach)
    for sx in (-1, 1): cyl(f'mc_coil{sx}', .014, .05, (sx * .016, -.02, .03), mat('TT_Coil', 0xc89040, .8, .35), mach, 10, rot=(PI / 2, 0, 0))
    stick('mc_grip', (0, .05, .02), (0, .16, .02), .012, M_chrome(), mach, 10)
    stick('mc_cord', (0, -.05, .03), (.3, -.4, -.6), .004, M_blackmatte(), tr, 4)
    for q, c in enumerate((0x111111, 0xc82020, 0x2050c0, 0x20a040, 0xe0b020, 0x8a2aa0)):
        cyl(f'ink{q}', .016, .07, (.06 + (q % 3) * .045, -.08 + (q // 3) * .05, 1.005), mat(f'TT_Ink{c:06x}', c, 0, .2, coat=.8), tr, 10)
        cyl(f'inkcap{q}', .01, .02, (.06 + (q % 3) * .045, -.08 + (q // 3) * .05, 1.05), M_blackmatte(), tr, 8)
    box('glove_box', (.14, .08, .07), (.15, .12, 1.005), mat('TT_GloveBox', 0x2a2a6a, 0, .6), tr)
    # arm lamp
    lm = node('armlamp', rt, (-1.2, 1.2, 0))
    cyl('lm_base', .25, .04, (0, 0, .02), M_blackgloss(), lm, 16)
    stick('lm_pole', (0, 0, .04), (0, 0, 1.6), .02, M_blackgloss(), lm, 8)
    stick('lm_arm', (0, 0, 1.6), (.6, -.5, 1.75), .015, M_blackgloss(), lm, 8)
    torus('lm_ring', .14, .03, (.65, -.55, 1.65), M_blackgloss(), lm, 24, 8, rot=(.4, 0, 0))
    # flash wall
    for q in range(8):
        x = -2.6 + (q % 4) * .95; z = 2.15 - (q // 4) * .78
        box(f'fl_frame{q}', (.8, .03, .66), (x, Y1 - .075, z), M_blackgloss(), rt)
        plane_uv(f'fl_art{q}', .7, .56, (x, Y1 - .092, z), mat(f'TT_Flash{q}', 0xffffff, 0, .7, tex=_tex(f'tt_flash{q}.jpg', (512, 400), flash_tex(q * 7 + 3))), rt)
    neon = node('neon', rt)
    sign('tt_neon', ['KURO INK'], 1.6, .4, (1.9, Y1 - .08, 2.3), (12, 6, 16), (255, 60, 200), neon, res=(800, 200), emit=10)
    box('mirror', (.02, 1.2, 1.6), (X1 - .07, .2, 1.4), mat('TT_Mirror', 0xffffff, 1, .03), rt)
    box('mirror_frame', (.03, 1.3, 1.7), (X1 - .06, .2, 1.4), mat('TT_Gold', 0xc8a050, 1, .3), rt)
    sf = node('sofa', rt, (-2.6, -1.5, 0), (0, 0, PI / 2))
    rbox('sf_seat', (1.8, .75, .42), (0, 0, .21), leather, sf, .06)
    rbox('sf_back', (1.8, .2, .5), (0, .3, .62), leather, sf, .06)
    for sx in (-1, 1): rbox(f'sf_arm{sx}', (.18, .75, .55), (sx * .9, 0, .3), leather, sf, .06)
    dc = node('display', rt, (1.5, -2.25, 0))
    box('dc_base', (1.6, .5, .9), (0, 0, .45), M_blackmatte(), dc)
    box('dc_glass', (1.6, .5, .3), (0, 0, 1.05), mat('TT_DGlass', 0xffffff, 0, .02, transm=1, alpha=.25), dc)
    for q in range(6): torus(f'dc_ring{q}', .025, .006, (-.6 + q * .24, 0, .93), M_chrome() if q % 2 else mat('TT_GoldR', 0xd8b060, 1, .2), dc, 16, 6, rot=(PI / 2, 0, 0))
    sign('tt_price', ['MINI 10만 · HALF SLEEVE 상담'], 1.0, .14, (1.5, -2.51, .7), (20, 20, 22), (230, 220, 200), rt, rot=(0, 0, 0), res=(700, 98), emit=0)
    plant('plant_a', rt, (3.0, 2.3, 0))
    plant('plant_b', rt, (-3.0, 2.3, 0))
    lights = node('lights', rt)
    for x in (-2, 0, 2):
        stick(f'pend{x}', (x, .8, H), (x, .8, 2.3), .005, M_blackmatte(), rt, 4)
        sphere(f'pbulb{x}', .06, (x, .8, 2.27), glow('TT_Bulb', 0xffd8a0, 140), lights, 10, 8)
    for x in (-2.4, 0, 2.4):
        for y in (-1.6, .2): cyl(f'dl{x}{y}', .08, .02, (x, y, H - .01), glow('TT_Down', 0xfff0d8, 60), lights, 16)
    for x in (X0 + .09, X1 - .09): box(f'wwash{x}', (.03, 5.0, .04), (x, 0, H - .1), glow('TT_Wash', 0xff9a60, 8), lights)
    box('cove', (6.6, .05, .03), (0, Y1 - .1, H - .05), glow('TT_Cove', 0xffb070, 10), lights)
    sphere('lm_glow', .1, (.65, -.55, 1.62), glow('TT_Lamp', 0xf4f8ff, 80), lights, 10, 6, scale=(1, 1, .2))
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(neon, 'neon', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (.55, OFF), (.7, (1, 1, 1)), (.75, OFF), (1.0, (1, 1, 1)), (D_, (1, 1, 1))])
    p = tuple(mach.location)
    clip(mach, 'machine', 'location', [(t, (p[0] + .002 * math.sin(t * 90), p[1], p[2] + .002 * math.cos(t * 70))) for t in [i / 24 for i in range(49)]])
    return rt

for f in (fire_station, tattoo): f.keep_origin = True
ASSETS = {'ka_set_fire_station': fire_station, 'ka_set_tattoo': tattoo}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
