"""Walk-in sets: a hospital operating room and a high-speed train cabin.
ka_set_operating_room: KURO hospital operating room (about 7 x 7 m): green-tiled walls, an epoxy floor, a ceiling laminar-
  flow panel, two surgical lights on articulated arms, an operating table with a draped patient, an anesthesia machine
  with gas cylinders and a breathing bag, a patient monitor with an ECG trace, an IV pole, an instrument trolley with
  tools, a back table, an X-ray light box, a wall clock, sliding doors with a window and a red 'surgery in progress'
  sign outside.  Clips: 'illuminate', 'lights_on' (surgical lights switch on), 'ecg', 'flatline', 'sign_on'.
ka_set_ktx_cabin: KURO 고속열차 standard car (about 20 x 3 m): 15 rows of 2+2 reclining seats with headrest covers and
  armrests, an aisle carpet, overhead luggage racks with bags, a curved ceiling with light strips, window rows with a
  landscape that streams past, an end vestibule with a sliding glass door and a destination display.
  Clips: 'illuminate', 'travel' (the landscape outside streams past), 'door' (sliding door opens).
All names fictional (KURO).  run: python3 a_set_or_ktx.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex
from a_set_vipward_golf import ecg_tex

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def surg_light(name, parent, loc, rz, on_nodes):
    g = node(name, parent, loc, (0, 0, rz))
    cyl(f'{name}_mount', .12, .12, (0, 0, -.06), M_satin(), g, 16)
    stick(f'{name}_drop', (0, 0, -.1), (0, 0, -.5), .035, M_satin(), g, 10)
    stick(f'{name}_arm1', (0, 0, -.5), (.8, 0, -.55), .035, M_satin(), g, 10)
    sphere(f'{name}_joint', .06, (.8, 0, -.55), M_satin(), g, 10, 8)
    stick(f'{name}_arm2', (.8, 0, -.55), (.9, 0, -1.0), .03, M_satin(), g, 10)
    hd = node(f'{name}_head', g, (.9, 0, -1.05), (.25, 0, 0))
    lathe(f'{name}_dome', [(0, .12), (.34, .1), (.4, 0), (.38, -.02), (0, .02)], (0, 0, 0), mat('OR_Dome', 0xf0f2f4, .2, .3), hd, 32)
    lens_off = mat('OR_LensOff', 0x8a9098, .2, .15)
    for q in range(7):
        a = q * 2 * PI / 6; r = 0 if q == 6 else .22
        cyl(f'{name}_lens{q}', .07, .02, (r * math.cos(a), r * math.sin(a), -.03), lens_off, hd, 16)
    on = node(f'{name}_on', hd)
    for q in range(7):
        a = q * 2 * PI / 6; r = 0 if q == 6 else .22
        cyl(f'{name}_glow{q}', .065, .01, (r * math.cos(a), r * math.sin(a), -.045), glow('OR_SurgGlow', 0xfff8ee, 40), on, 16)
    on.scale = OFF; on_nodes.append(on)
    stick(f'{name}_handle', (0, 0, -.04), (0, 0, -.16), .02, mat('OR_Handle', 0x2a8a9a, 0, .4), hd, 10)
    return g

def operating_room(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -3.5, 3.5, 3.0
    box('floor', (7, 7, .04), (0, 0, -.02), mat('OR_Floor', 0x8aa8a0, 0, .25, coat=.6), rt)
    box('ceiling', (7, 7, .04), (0, 0, H + .02), mat('OR_Ceil', 0xf4f6f6, 0, .8), rt)
    tm = mat('OR_Tile', 0xffffff, 0, .25, tex=_tex('or_walltile.jpg', (512, 512), tile_tex((150, 196, 182), (210, 220, 216), 8)), coat=.3)
    for nm, a, b, ops in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []),
                          ('w_front', (X0, Y0), (X1, Y0), [(2.6, 4.4, 0, 2.3)])):
        w = wall(nm, a, b, rt, ops, z1=H, m=tm, t=.12)
    for o in rt.children_recursive:
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.0)
    # laminar panel + ceiling lights
    lights = node('lights', rt)
    box('laminar', (2.8, 3.4, .06), (0, 0, H - .03), mat('OR_Laminar', 0xe8eef0, .1, .5), rt)
    for k in range(9): box(f'laminar_hole{k}', (2.6, .02, .005), (0, -1.6 + k * .4, H - .062), mat('OR_Grid', 0xb8c0c4, .3, .5), rt)
    for sx in (-2.6, 2.6):
        for sy in (-2.4, 0, 2.4):
            box(f'ceil_light{sx}{sy}', (.6, 1.2, .03), (sx, sy, H - .02), mat('OR_PanelOff', 0xdfe4e6, 0, .4), rt)
            box(f'ceil_glow{sx}{sy}', (.56, 1.16, .01), (sx, sy, H - .04), glow('OR_Panel', 0xf4fbff, 16), lights)
    lights.scale = OFF
    ons = []
    surg_light('surg_a', rt, (-.3, .3, H - .06), -.4, ons)
    surg_light('surg_b', rt, (.3, -.4, H - .06), PI - .2, ons)
    # table + patient
    tb = node('table', rt, (0, 0, 0))
    cyl('table_base', .35, .08, (0, 0, .04), M_satin(), tb, 24)
    box('table_col', (.3, .3, .7), (0, 0, .43), M_satin(), tb)
    rbox('table_top', (.6, 2.0, .1), (0, 0, .85), mat('OR_Pad', 0x2a3a48, 0, .6), tb, .03)
    for sy in (-1, 1): box(f'table_rail{sy}', (.04, 1.8, .03), (sy * .32, 0, .85), M_chrome(), tb)
    drape = mat('OR_Drape', 0x3a8aa8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    rbox('drape', (.95, 1.8, .14), (0, -.15, .98), drape, tb, .05)
    sphere('drape_torso', .2, (0, .25, 1.04), drape, tb, 16, 10, scale=(1.15, 1.6, .45))
    sphere('drape_legs', .16, (0, -.6, 1.02), drape, tb, 16, 10, scale=(1.2, 2.2, .35))
    for sx in (-1, 1): sphere(f'drape_foot{sx}', .06, (sx * .1, -1.0, 1.08), drape, tb, 10, 8, scale=(1, 1, 1.6))
    sphere('patient_head', .1, (0, .82, .97), mat('OR_Skin', 0xd8a888, 0, .6), tb, 16, 12, scale=(1, 1.1, .95))
    sphere('patient_cap', .105, (0, .85, 1.0), mat('OR_Cap', 0x6ab0d0, 0, .9), tb, 16, 12, scale=(1, 1.1, .8))
    box('ether_screen', (.9, .03, .45), (0, .62, 1.22), drape, tb)
    stick('ether_bar', (-.45, .62, .9), (-.45, .62, 1.45), .012, M_chrome(), tb, 8)
    stick('ether_bar2', (.45, .62, .9), (.45, .62, 1.45), .012, M_chrome(), tb, 8)
    box('sterile_field', (.5, .5, .005), (0, -.15, 1.06), mat('OR_Field', 0xe8ecec, 0, .7), tb)
    # anesthesia machine
    an = node('anesthesia', rt, (-.9, 1.6, 0), (0, 0, -.3))
    rbox('an_body', (.75, .6, 1.1), (0, 0, .65), mat('OR_Machine', 0xe4e8ea, 0, .4), an, .04)
    rbox('an_top', (.7, .55, .35), (0, 0, 1.4), mat('OR_Machine', 0xe4e8ea, 0, .4), an, .04)
    plane_uv('an_screen', .45, .28, (0, -.28, 1.42), mat('OR_AnScreen', 0xffffff, 0, .2, tex=_tex('or_anscreen.jpg', (512, 320), lambda im, d: (d.rectangle([0, 0, 512, 320], fill=(10, 20, 30)), [d.line([(x, 60 + 40 * math.sin(x / 18)) for x in range(0, 512, 4)], fill=c, width=3) for c in [(255, 220, 60)]], d.text((20, 200), 'VT 450  RR 12  FiO2 50%', font=ImageFont.truetype(FK, 36), fill=(120, 230, 255)))), emit_tex=True, emit_s=2), an)
    for q, c in enumerate((0x2aa858, 0x2a6ad8, 0xf4f4f0)): cyl(f'an_gas{q}', .07, .55, (-.25 + q * .25, .3, .3), mat(f'OR_Gas{q}', c, .2, .4), an, 16)
    sphere('an_bag', .1, (.42, -.1, 1.0), mat('OR_Bag', 0x2a2a2e, 0, .6), an, 14, 10, scale=(1, 1, 1.5))
    for q in range(4): cyl(f'an_wheel{q}', .04, .03, ((q % 2 - .5) * .6, (q // 2 - .5) * .45, .04), M_blackmatte(), an, 12, rot=(0, PI / 2, 0))
    stick('an_tube', (.3, -.25, 1.15), (.0, -.9 + 1.6, 1.0), .015, mat('OR_Tube', 0x9ac8e0, 0, .3, alpha=.7), rt, 8)
    # monitor on boom
    mn = node('monitor', rt, (.9, 1.7, 0), (0, 0, .35))
    stick('mon_pole', (0, 0, 0), (0, 0, 1.5), .03, M_satin(), mn, 10)
    rbox('mon_body', (.5, .08, .36), (0, 0, 1.65), mat('OR_MonBody', 0x3a3e44, 0, .4), mn, .02)
    ecg = []
    for flat in (0, 1):
        sm = mat(f'OR_ECG{flat}', 0xffffff, 0, .2, tex=_tex(f'or_ecg{flat}.jpg', (640, 420), ecg_tex(flat)), emit_tex=True, emit_s=2.5)
        s_ = plane_uv(f'mon_screen{flat}', .44, .3, (0, -.042 - flat * .001, 1.65), sm, mn)
        ecg.append(s_)
    ecg[1].scale = OFF
    alarm = sphere('mon_alarm', .02, (.2, -.04, 1.86), glow('OR_Alarm', 0xff2020, 30), mn, 10, 8); alarm.scale = OFF
    # IV pole
    iv = node('iv', rt, (-.6, -1.0, 0))
    stick('iv_pole', (0, 0, 0), (0, 0, 2.0), .012, M_chrome(), iv, 8)
    for q in range(5): stick(f'iv_leg{q}', (0, 0, .05), (.25 * math.cos(q * 1.257), .25 * math.sin(q * 1.257), .02), .012, M_chrome(), iv, 6)
    rbox('iv_bag', (.14, .04, .22), (.08, 0, 1.82), mat('OR_IV', 0xe8f4f8, 0, .1, transm=.6, alpha=.6), iv, .02)
    stick('iv_line', (.08, 0, 1.7), (.35, .8, .98), .004, mat('OR_Tube', 0x9ac8e0, 0, .3, alpha=.7), iv, 6)
    # instrument trolley
    tr = node('trolley', rt, (.9, -1.4, 0), (0, 0, .2))
    box('tr_top', (.9, .55, .03), (0, 0, .9), M_chrome(), tr)
    box('tr_shelf', (.9, .55, .02), (0, 0, .3), M_chrome(), tr)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'tr_leg{sx}{sy}', (sx * .43, sy * .26, .04), (sx * .43, sy * .26, .9), .012, M_chrome(), tr, 8)
    box('tr_towel', (.8, .48, .01), (0, 0, .92), mat('OR_Towel', 0x3a8aa8, 0, .9), tr)
    for q in range(9):
        x = -.33 + q * .085; l = .14 + (q % 3) * .03
        stick(f'tool{q}', (x, -.12, .93), (x, -.12 + l, .93), .006, M_chrome(), tr, 6)
        if q % 3 == 0: torus(f'tool_ring{q}', .014, .003, (x - .008, -.14, .93), M_chrome(), tr, 10, 6)
    lathe('tr_bowl', [(0, 0), (.08, .01), (.1, .05), (.095, .05), (.075, .012), (0, .006)], (.25, .12, .92), M_chrome(), tr, 20)
    # back table
    bt = node('back_table', rt, (2.4, .6, 0))
    box('bt_top', (.8, 1.8, .03), (0, 0, .9), M_chrome(), bt)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'bt_leg{sx}{sy}', (sx * .38, sy * .86, 0), (sx * .38, sy * .86, .9), .015, M_chrome(), bt, 8)
    rbox('bt_drape', (.82, 1.82, .05), (0, 0, .93), drape, bt, .02)
    for q in range(4): rbox(f'bt_tray{q}', (.3, .4, .04), (0, -.6 + q * .4, .97), mat('OR_Tray', 0xb8c0c4, .7, .3), bt, .01)
    # x-ray lightbox + clock + doors
    xb = node('xray', rt, (X0 + .07, .4, 1.6))
    def xfn(im, d):
        d.rectangle([0, 0, 600, 400], fill=(18, 22, 26))
        for k in range(2):
            ox = 40 + k * 290; d.ellipse([ox + 60, 40, ox + 200, 360], fill=(70, 80, 88))
            for r in range(9): d.arc([ox + 20, 60 + r * 30, ox + 240, 140 + r * 30], 200, 340, fill=(190, 200, 206), width=6)
            d.line([(ox + 130, 40), (ox + 130, 360)], fill=(210, 220, 226), width=10)
    plane_uv('xray_film', 1.2, .8, (0, 0, 0), mat('OR_Xray', 0xffffff, 0, .3, tex=_tex('or_xray.jpg', (600, 400), xfn), emit_tex=True, emit_s=2.0), xb, rot=(0, 0, PI / 2))
    sign('clock', ['10:42'], .5, .2, (X0 + .07, -1.6, 2.4), (20, 20, 24), (255, 60, 60), rt, (0, 0, PI / 2), res=(500, 200))
    dm = mat('OR_Door', 0xd8dee0, .4, .35)
    doors = []
    for s in (-1, 1):
        dg = node(f'door{s}', rt, (s * .45, Y0, 0))
        box(f'door{s}_slab', (.9, .06, 2.3), (0, 0, 1.15), dm, dg)
        box(f'door{s}_win', (.4, .07, .4), (0, 0, 1.55), mat('OR_DoorGlass', 0xdfeaf0, 0, .05, transm=.9, alpha=.25), dg)
        doors.append(dg)
    son = node('sign_on', rt)
    box('sign_box', (1.2, .12, .3), (0, Y0 - .12, 2.55), M_blackmatte(), rt)
    sign('sign_dim', ['수술중'], 1.1, .26, (0, Y0 - .19, 2.55), (60, 20, 20), (120, 60, 60), rt, (0, 0, 0), res=(600, 150), emit=0)
    sign('sign_lit', ['수술중'], 1.1, .26, (0, Y0 - .195, 2.55), (230, 20, 30), (255, 255, 255), son, (0, 0, 0), res=(600, 150), emit=8)
    son.scale = OFF
    box('corridor_floor', (7, 3, .04), (0, Y0 - 1.6, -.02), mat('OR_CorrFloor', 0xc8ccc8, 0, .3, coat=.4), rt)
    box('corridor_glow', (2, .3, .02), (0, Y0 - 2.8, 2.98), glow('OR_Corr', 0xf4fbff, 10), rt)
    cw = mat('OR_CorrWall', 0xe4e8e6, 0, .6)
    for sx in (-1, 1): box(f'corr_wall{sx}', (.1, 3.0, H), (sx * 3.5, Y0 - 1.6, H / 2), cw, rt)
    box('corr_back', (7, .1, H), (0, Y0 - 3.1, H / 2), cw, rt)
    box('corr_ceil', (7, 3.0, .04), (0, Y0 - 1.6, H + .02), mat('OR_Ceil', 0xf4f6f6, 0, .8), rt)
    box('corr_rail', (7, .05, .12), (0, Y0 - 3.03, .9), mat('OR_Rail', 0x7aa8a0, 0, .4), rt)
    for k in range(3): sign(f'corr_bench_sign{k}', ['보호자 대기'], .6, .16, (-2.5, Y0 - 3.04, 1.8), (240, 244, 242), (40, 90, 80), rt, res=(600, 160), emit=0) if k == 0 else None
    for k in range(4): rbox(f'corr_chair{k}', (.45, .45, .08), (-1.6 + k * .55, Y0 - 2.8, .45), mat('OR_Chair', 0x2a6a8a, 0, .5), rt, .03)
    box('corr_bench', (2.3, .4, .4), (-.75, Y0 - 2.85, .2), M_satin(), rt)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for o in ons: clip(o, 'lights_on', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(son, 'sign_on', 'scale', [(0, OFF), (.8, OFF), (.85, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(ecg[0], 'ecg', 'scale', [(0, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(alarm, 'ecg', 'scale', [(t, (1, 1, 1) if int(t * 1.2) % 2 == 0 and (t * 1.2) % 1 < .15 else OFF) for t in [i * .1 for i in range(41)]])
    clip(ecg[0], 'flatline', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.55, OFF), (D_, OFF)])
    clip(ecg[1], 'flatline', 'scale', [(0, OFF), (1.5, OFF), (1.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(alarm, 'flatline', 'scale', [(t, OFF if t < 1.5 else ((1, 1, 1) if int(t * 4) % 2 == 0 else OFF)) for t in [i * .125 for i in range(33)]])
    return rt

def landscape_png(p):
    W, H_ = 4096, 512; im = Image.new('RGB', (W, H_)); d = ImageDraw.Draw(im); r = random.Random(7)
    for y in range(H_):
        t = y / H_; d.line([(0, y), (W, y)], fill=(int(150 + 80 * t), int(190 + 40 * t), int(235 - 10 * t)))
    for layer, (col, base, amp) in enumerate((((120, 150, 150), 230, 70), ((80, 120, 90), 290, 50), ((70, 110, 60), 340, 30))):
        pts = [(0, H_)]
        for x in range(0, W + 64, 64): pts.append((x, base + amp * math.sin(x / (300 - layer * 60) + layer) + r.uniform(-12, 12)))
        pts.append((W, H_)); d.polygon(pts, fill=col)
    for x in range(0, W, 8): d.line([(x, 370), (x, H_)], fill=(r.randint(110, 160), r.randint(150, 190), r.randint(60, 90)))
    for k in range(40):
        x = r.randint(0, W); h = r.randint(30, 80)
        d.ellipse([x - h * .4, 370 - h, x + h * .4, 380], fill=(40, 80, 50))
    for k in range(12):
        x = r.randint(0, W - 100); d.rectangle([x, 330, x + 70, 372], fill=(220, 210, 196)); d.polygon([(x - 6, 332), (x + 35, 310), (x + 76, 332)], fill=(160, 70, 60))
    for x in range(0, W, 180): d.line([(x, 250), (x, 372)], fill=(90, 90, 90), width=4)
    im.save(p, quality=90)

def ktx_cabin(rt):
    L, W, H = 20.0, 3.0, 2.4
    box('floor', (L, W, .04), (0, 0, -.02), mat('KT_Floor', 0x6a6e74, 0, .6), rt)
    box('aisle', (L - 1, .55, .012), (0, 0, .006), mat('KT_Carpet', 0xffffff, 0, .95, tex='carpet_blue_col.jpg', ntex='carpet_blue_nrm.jpg', nstr=1.0), rt)
    wm = mat('KT_Wall', 0xe8e6e0, 0, .5)
    # side walls with window band
    for s in (-1, 1):
        box(f'wall_lo{s}', (L, .08, .8), (0, s * W / 2, .4), wm, rt)
        box(f'wall_hi{s}', (L, .08, .5), (0, s * W / 2, 1.75), wm, rt)
        for k in range(16): box(f'pillar{s}{k}', (.3, .1, .7), (-9.5 + k * 1.27, s * (W / 2 - .01), 1.15), wm, rt)
        box(f'sill{s}', (L, .14, .03), (0, s * (W / 2 - .07), .8), mat('KT_Sill', 0x9a9ea4, .3, .4), rt)
        rack = node(f'rack{s}', rt)
        box(f'rack{s}_shelf', (L - 1, .45, .02), (0, s * (W / 2 - .3), 1.95), mat('KT_Rack', 0xc8ccd0, .6, .3), rack)
        for k in range(10): stick(f'rack{s}_br{k}', (-9 + k * 2, s * (W / 2 - .05), 2.1), (-9 + k * 2, s * (W / 2 - .5), 1.95), .012, M_satin(), rack, 6)
        for k in range(6):
            r_ = random.Random(k * 3 + s)
            rbox(f'bag{s}{k}', (r_.uniform(.4, .7), .35, r_.uniform(.2, .3)), (-8 + k * 3.1 + r_.uniform(-.5, .5), s * (W / 2 - .3), 2.08), mat(f'KT_Bag{k % 3}', (0x2a2e36, 0x6a3a2a, 0x3a4a6a)[k % 3], 0, .6), rack, .04)
    # curved ceiling
    for s in (-1, 1): box(f'ceil_side{s}', (L, .8, .04), (0, s * .95, 2.25), mat('KT_Ceil', 0xf2f0ec, 0, .7), rt, rot=(s * .25, 0, 0))
    box('ceil_mid', (L, 1.2, .04), (0, 0, 2.38), mat('KT_Ceil', 0xf2f0ec, 0, .7), rt)
    lights = node('lights', rt)
    for s in (-1, 1): box(f'light_strip{s}', (L - .5, .08, .02), (0, s * .55, 2.34), glow('KT_Light', 0xfff4e4, 12), lights)
    lights.scale = OFF
    # windows glass + landscape strips (two copies so it can stream past)
    box('glass_l', (L, .02, .7), (0, -W / 2 + .04, 1.15), mat('KT_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.1), rt)
    box('glass_r', (L, .02, .7), (0, W / 2 - .04, 1.15), mat('KT_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.1), rt)
    lp = os.path.join(TEX, 'kt_landscape.jpg')
    if not os.path.exists(lp): landscape_png(lp)
    lm_ = mat('KT_Land', 0xffffff, 0, .9, tex='kt_landscape.jpg', emit_tex=True, emit_s=1.2)
    scen = node('scenery', rt)
    for s in (-1, 1):
        for k in range(2):
            plane_uv(f'land{s}{k}', 40, 5, (-20 + k * 40, s * (W / 2 + 3), 1.2), lm_, scen, rot=(0, 0, PI if s < 0 else 0))
    # seats
    seat_m = mat('KT_Seat', 0xffffff, 0, .85, tex='fabric_red_col.jpg', ntex='fabric_red_nrm.jpg', nstr=.8)
    cover = mat('KT_Cover', 0xf4f4f0, 0, .9)
    arm_m = mat('KT_Arm', 0x4a4e54, 0, .5)
    for r in range(15):
        x = -8.6 + r * 1.15
        for s in (-1, 1):
            for c in (0, 1):
                y = s * (.55 + c * .5)
                sg = node(f'seat{r}_{s}_{c}', rt, (x, y, 0))
                box(f'seat{r}{s}{c}_leg', (.3, .3, .3), (0, 0, .15), M_blackmatte(), sg)
                rbox(f'seat{r}{s}{c}_cush', (.5, .46, .14), (0, 0, .43), seat_m, sg, .05)
                rbox(f'seat{r}{s}{c}_back', (.12, .46, .78), (.3, 0, .85), seat_m, sg, .05, rot=(0, -.18, 0))
                rbox(f'seat{r}{s}{c}_head', (.08, .4, .2), (.4, 0, 1.25), cover, sg, .04, rot=(0, -.18, 0))
                box(f'seat{r}{s}{c}_tray', (.02, .38, .26), (.37, 0, .85), arm_m, sg, rot=(0, -.18, 0))
            box(f'arm{r}{s}', (.4, .05, .06), (x, s * .3, .62), arm_m, rt)
            box(f'armmid{r}{s}', (.4, .05, .06), (x, s * .8, .62), arm_m, rt)
    # end vestibule wall with sliding door + display
    ew = node('endwall', rt, (L / 2 - .3, 0, 0))
    box('end_l', (.1, 1.0, H), (0, -1.0, H / 2), wm, ew); box('end_r', (.1, 1.0, H), (0, 1.0, H / 2), wm, ew)
    box('end_top', (.1, 1.0, .4), (0, 0, H - .2), wm, ew)
    dr = node('door', ew)
    box('door_glass', (.04, .95, 1.95), (-.03, 0, 1.0), mat('KT_DoorGlass', 0xcfe0e8, .1, .05, transm=.9, alpha=.3), dr)
    box('door_frame', (.05, .98, .05), (-.03, 0, 1.97), M_satin(), dr)
    sign('display', ['KURO 고속열차  서울 → 부산', '다음 역: 대전'], .95, .22, (-.06, 0, 2.15), (12, 14, 18), (255, 170, 40), ew, (0, 0, -PI / 2), res=(900, 210))
    box('vest_floor', (2, W, .04), (L / 2 + .7, 0, -.02), mat('KT_Floor', 0x6a6e74, 0, .6), rt)
    box('vest_back', (.1, W, H), (L / 2 + 1.7, 0, H / 2), wm, rt)
    box('far_end', (.1, W, H), (-L / 2, 0, H / 2), wm, rt)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(scen, 'travel', 'location', [(0, (0, 0, 0)), (D_, (40, 0, 0))], linear=True)
    clip(dr, 'door', 'location', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.4, (0, .95, 0)), (D_, (0, .95, 0))])
    return rt

for f in (operating_room, ktx_cabin): f.keep_origin = True
ASSETS = {'ka_set_operating_room': operating_room, 'ka_set_ktx_cabin': ktx_cabin}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
