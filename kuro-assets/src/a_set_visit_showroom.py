"""Walk-in sets: a prison visiting room, and a luxury car showroom.
ka_set_visit_room: KURO 교도소 접견실 (about 7 x 6 m): a glass partition with four booths, counters, wall phones with coiled
  cords on both sides, booth dividers, stools, a guard desk, a barred door, a wall clock, a CCTV camera and a red
  'time up' lamp.  Clips: 'illuminate', 'phone' (inmate-side handset of booth 2 lifts to the ear), 'buzzer'.
ka_set_showroom: KURO MOTORS flagship showroom (about 18 x 12 m): polished floor, a full-height glass facade with a
  night street, a black flagship sedan on a turntable, a red coupe and a premium SUV on plinths, spec stands,
  a consultation lounge with leather chairs, a reception desk with a backlit logo wall and track spots.
  Clips: 'illuminate', 'turntable' (hero car rotates), 'spot' (stage spot fades up).
All names fictional (KURO).  run: python3 a_set_visit_showroom.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, tile_tex
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)

def handset(name, parent, loc, m):
    h = node(name, parent, loc)
    rbox(f'{name}_grip', (.05, .045, .2), (0, 0, 0), m, h, .02)
    for sz in (-1, 1): rbox(f'{name}_cup{sz}', (.07, .06, .055), (0, -.015, sz * .11), m, h, .025)
    return h

def visit_room(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -3, 3, 2.7
    box('floor', (7, 6, .04), (0, 0, -.02), mat('VR_Floor', 0xffffff, 0, .4, tex=_tex('vr_tile.jpg', (512, 512), tile_tex((176, 178, 170), (130, 132, 126), 6)), coat=.3), rt)
    uv_box(rt.children[-1], 1.5)
    box('ceiling', (7, 6, .04), (0, 0, H + .02), mat('VR_Ceil', 0xdcdcd6, 0, .8), rt)
    wm = mat('VR_Wall', 0xc8ccc0, 0, .8); wl = mat('VR_WallLow', 0x6a7a6e, 0, .6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(5.4, 6.4, 0, 2.1)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.6, 1.6, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    for x in (X0 + .08, X1 - .08): box(f'dado{x}', (.02, 6, 1.1), (x, 0, .55), wl, rt)
    # partition along y=0: lower wall + glass, booth dividers both sides
    box('part_low', (7, .2, 1.0), (0, 0, .5), mat('VR_PartLow', 0x8a948a, .2, .5), rt)
    box('part_counter_a', (7, .45, .04), (0, -.3, 1.0), mat('VR_Counter', 0x5a5e5a, .3, .4), rt)
    box('part_counter_b', (7, .45, .04), (0, .3, 1.0), mat('VR_Counter', 0x5a5e5a, .3, .4), rt)
    for q in range(5):
        x = -3.2 + q * 1.6
        box(f'part_post{q}', (.06, .1, 1.7), (x, 0, 1.85), M_satin(), rt)
        for sy in (-1, 1): box(f'divider{q}{sy}', (.03, .6, 1.4), (x, sy * .35, 1.7), mat('VR_Divider', 0x7a8478, .2, .5), rt)
    box('part_glass', (7, .03, 1.65), (0, 0, 1.85), mat('VR_Glass', 0xffffff, 0, .02, transm=1, alpha=.18), rt)
    box('part_top', (7, .2, .05), (0, 0, 2.7), M_satin(), rt)
    hand_m = mat('VR_Phone', 0x1a1a1c, 0, .4, coat=.4)
    lifted = None
    for q in range(4):
        x = -2.4 + q * 1.6
        for sy in (-1, 1):
            box(f'ph_box{q}{sy}', (.14, .06, .28), (x + .5, sy * .13, 1.55), mat('VR_PhoneBox', 0x3a3a3e, .4, .4), rt)
            h = handset(f'hs{q}{sy}', rt, (x + .5, sy * .17, 1.55), hand_m)
            pts = [(x + .5, sy * .165, 1.44)] + [(x + .5 + .03 * math.cos(t * 1.3), sy * (.2 + .02 * math.sin(t * 1.3)), 1.42 - t * .015) for t in range(18)] + [(x + .5, sy * .14, 1.2)]
            for i in range(len(pts) - 1): stick(f'cord{q}{sy}{i}', pts[i], pts[i + 1], .004, M_blackmatte(), rt, 4)
            cyl(f'stool{q}{sy}', .2, .04, (x, sy * .9, .48), mat('VR_Stool', 0x3a4a6a, .3, .4), rt, 18)
            stick(f'stool_leg{q}{sy}', (x, sy * .9, 0), (x, sy * .9, .46), .03, M_satin(), rt, 8)
            sign(f'vr_booth{q}{sy}', [f'{q + 1}'], .16, .16, (x, sy * .052, 2.55), (230, 230, 220), (30, 40, 30), rt, rot=(0, 0, PI if sy > 0 else 0), res=(120, 120), emit=0)
            if q == 1 and sy > 0: lifted = h
    # guard desk on visitor side
    gd = node('guard_desk', rt, (2.6, -2.4, 0), (0, 0, PI / 2))
    box('gd_top', (1.2, .6, .05), (0, 0, .76), M_walnut(), gd); box('gd_front', (1.2, .04, .74), (0, -.28, .37), M_walnut(), gd)
    box('gd_log', (.25, .33, .02), (-.2, .05, .79), mat('VR_Log', 0x2a4a2a, 0, .7), gd)
    exec_chair('guard_chair', rt, (3.05, -2.4, 0), PI / 2, 0x1a1410, 1.0)
    # barred door on inmate side
    dr = node('inmate_door', rt, (X0 + 5.9, Y1 - .08, 0))
    box('dr_slab', (1.0, .06, 2.1), (-.0, 0, 1.05), mat('VR_Door', 0x5a6658, .5, .4), dr)
    for q in range(6): stick(f'dr_bar{q}', (-.3 + q * .12, -.04, 1.3), (-.3 + q * .12, -.04, 1.9), .01, M_satin(), dr, 6)
    box('dr_win', (.7, .02, .6), (0, -.02, 1.6), mat('VR_DGlass', 0xffffff, 0, .05, transm=1, alpha=.3), dr)
    ck = node('clock', rt, (0, Y0 + .085, 2.3))
    cyl('ck_face', .18, .03, (0, 0, 0), mat('VR_Clock', 0xf8f8f4, 0, .4), ck, 24, rot=(PI / 2, 0, 0))
    stick('ck_h', (0, -.02, 0), (.06, -.02, .07), .006, M_blackmatte(), ck, 4); stick('ck_m', (0, -.022, 0), (-.02, -.022, .14), .004, M_blackmatte(), ck, 4)
    cam = node('cctv', rt, (X0 + .2, Y1 - .2, 2.5))
    rbox('cc_body', (.12, .25, .12), (0, -.05, -.05), mat('VR_Cam', 0xf0f0ec, 0, .4), cam, .02, rot=(-.5, 0, -.6))
    sign('vr_name', ['KURO 교도소 일반 접견실'], 2.4, .3, (-1.5, Y0 + .085, 2.3), (40, 60, 50), (240, 240, 230), rt, rot=(0, 0, PI), res=(1000, 125), emit=0)
    sign('vr_rule', ['접견 시간 10분'], 1.0, .2, (-1.0, Y1 - .085, 2.3), (240, 240, 230), (160, 30, 30), rt, rot=(0, 0, 0), res=(600, 120), emit=0)
    buzz = node('buzzer', rt)
    cyl('bz_base', .07, .03, (1.6, Y0 + .1, 2.45), M_satin(), rt, 12, rot=(PI / 2, 0, 0))
    sphere('bz_lamp', .06, (1.6, Y0 + .14, 2.45), glow('VR_Buzz', 0xff2010, 30), buzz, 12, 8)
    buzz.scale = OFF
    lights = node('lights', rt)
    for x in (-2.4, 0, 2.4):
        for y in (-1.6, 1.6): box(f'tube{x}{y}', (1.2, .15, .03), (x, y, H - .03), glow('VR_Tube', 0xeaf4ee, 16), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    p = tuple(lifted.location)
    clip(lifted, 'phone', 'location', [(0, p), (.5, p), (1.6, (p[0] - .25, p[1] + .25, p[2] + .05)), (D_, (p[0] - .25, p[1] + .25, p[2] + .05))])
    clip(lifted, 'phone', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.6, (.3, 0, .9)), (D_, (.3, 0, .9))])
    lifted.location = p; lifted.rotation_euler = (0, 0, 0)
    clip(buzz, 'buzzer', 'scale', [(t, (1, 1, 1) if int(t * 3) % 2 == 0 else OFF) for t in [i / 6 for i in range(25)]])
    return rt

def logo_wall(im, d):
    from PIL import ImageFont
    from a_set_platform_board import FK
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 10, 12))
    d.ellipse([W / 2 - 90, 60, W / 2 + 90, 240], outline=(220, 220, 225), width=10)
    d.polygon([(W / 2, 90), (W / 2 + 50, 210), (W / 2 - 50, 210)], outline=(220, 220, 225), width=8)
    d.text((W / 2, 300), 'KURO MOTORS', font=ImageFont.truetype(FK, 80), fill=(235, 235, 240), anchor='mm')

def showroom(rt):
    import a_props_hd_cars2 as C2, a_props_hd43 as H43
    X0, X1, Y0, Y1, H = -9, 9, -6, 6, 5.5
    box('floor', (18, 12, .04), (0, 0, -.02), mat('SR_Floor', 0x2a2a2e, .1, .08, coat=1), rt)
    box('ceiling', (18, 12, .04), (0, 0, H + .02), mat('SR_Ceil', 0x18181a, 0, .7), rt)
    wm = mat('SR_Wall', 0x3a3a3e, 0, .5)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [], z1=H, m=wm, t=.2)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.2)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.2)
    # glass facade on the front (y = Y0) with mullions
    for q in range(10): box(f'mull{q}', (.08, .12, H), (X0 + q * 2.0, Y0, H / 2), M_blackmatte(), rt)
    box('fac_glass', (18, .03, H), (0, Y0, H / 2), mat('SR_Glass', 0xffffff, 0, .02, transm=1, alpha=.12), rt)
    box('street', (40, 14, .04), (0, Y0 - 7.5, -.05), mat('SR_Street', 0x1a1a1e, 0, .6, coat=.3), rt)
    skyline_png(os.path.join(TEX, 'ra_skyline.png'))
    plane_uv('skyline', 60, 20, (0, Y0 - 28, 9), mat('SR_Sky', 0xffffff, 0, 1, emit_tex='ra_skyline.png', emit_s=2.5, tex='ra_skyline.png'), rt, rot=(0, 0, PI))
    # hero turntable
    tt = node('turntable', rt, (-2.5, 1.0, 0))
    cyl('tt_base', 3.4, .12, (0, 0, .06), mat('SR_TT', 0x1a1a1c, .6, .2, coat=1), tt, 64)
    torus('tt_ring', 3.4, .02, (0, 0, .12), glow('SR_TTRing', 0xdce8ff, 8), rt if False else tt, 64, 6)
    hero = node('hero_car', tt, (0, 0, .12), (0, 0, .5))
    C2.luxury_sedan(hero)
    for k, (fn, loc, rz) in enumerate(((C2.sports_car, (4.5, 2.5, 0), -.6), (H43.hd_suv, (4.8, -2.2, 0), .9))):
        pl = node(f'plinth{k}', rt, loc)
        rbox(f'pl{k}_top', (5.6, 3.0, .15), (0, 0, .075), mat('SR_Plinth', 0xe8e8ea, 0, .25, coat=.8), pl, .03)
        car = node(f'car{k}', pl, (0, 0, .15), (0, 0, rz))
        fn(car)
        st = node(f'spec{k}', rt, (loc[0] - 2.3, loc[1] - 1.9, 0))
        stick(f'sp{k}_pole', (0, 0, 0), (0, 0, 1.0), .02, M_satin(), st, 8)
        box(f'sp{k}_panel', (.45, .02, .6), (0, 0, 1.3), M_blackgloss(), st, rot=(-.3, 0, 0))
        sign(f'sr_spec{k}', [('KURO GT', 'KURO X9')[k], '0-100  3.%d초' % (6 - k * 2), '510 마력'], .4, .5, (0, -.02, 1.3), (14, 14, 16), (230, 230, 235), st, rot=(-.3, 0, 0), fs=56, res=(400, 500), emit=2)
    # lounge
    ln = node('lounge', rt, (-6.5, -3.0, 0))
    lm = mat('PB_Leather6a4020', 0xffffff, 0, .35, tex='leather_brown_col.jpg', ntex='leather_brown_nrm.jpg', nstr=.5, coat=.3)
    cyl('ln_table', .5, .04, (0, 0, .5), mat('SR_Marble', 0xf0eeea, 0, .2, coat=1), ln, 32)
    stick('ln_tleg', (0, 0, 0), (0, 0, .5), .05, M_chrome(), ln, 12)
    for q, a in enumerate((0, 2.1, 4.2)):
        exec_chair(f'ln_chair{q}', ln, (1.0 * math.sin(a), -1.0 * math.cos(a), 0), a, 0x6a4020, 1.05)
    box('ln_brochure', (.21, .3, .01), (.1, 0, .525), mat('SR_Brochure', 0x101010, 0, .3, coat=.6), ln, rot=(0, 0, .4))
    # reception + logo wall at back
    rc = node('reception', rt, (4.0, Y1 - 1.8, 0))
    rbox('rc_desk', (3.2, .8, 1.05), (0, 0, .525), mat('SR_Desk', 0xf4f4f2, 0, .25, coat=.8), rc, .05)
    box('rc_strip', (3.2, .02, .04), (0, -.41, .2), glow('SR_Strip', 0xdce8ff, 10), rc)
    plane_uv('logo', 5.0, 2.6, (4.0, Y1 - .11, 3.0), mat('SR_Logo', 0xffffff, 0, .5, emit_tex=_tex('sr_logo.jpg', (1000, 520), logo_wall), emit_s=3, tex='sr_logo.jpg'), rt)
    plant('sr_plant_a', rt, (X0 + .8, Y1 - .8, 0)); plant('sr_plant_b', rt, (X1 - .8, Y1 - .8, 0))
    lights = node('lights', rt)
    for x in (-6, -2, 2, 6):
        stick(f'track{x}', (x, Y0 + 1, H - .1), (x, Y1 - 1, H - .1), .03, M_blackmatte(), rt, 6)
        for y in (-3, 0, 3): cyl(f'spot{x}{y}', .09, .04, (x, y, H - .2), glow('SR_Spot', 0xfff4e0, 220), lights, 16)
    for x in (X0 + .12, X1 - .12): box(f'wash{x}', (.03, 11, .05), (x, 0, H - .15), glow('SR_Wash', 0xdce8ff, 14), lights)
    box('wash_b', (17, .03, .05), (0, Y1 - .12, H - .15), glow('SR_Wash', 0xdce8ff, 14), lights)
    lights.scale = OFF
    stage = node('stage_spot', rt)
    cyl('stage_disc', 1.0, .02, (-2.5, 1.0, H - .05), glow('SR_Stage', 0xffffff, 30), stage, 48)
    stage.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tt, 'turntable', 'rotation_euler', [(0, (0, 0, 0)), (4.0, (0, 0, PI / 2))], linear=True)
    clip(stage, 'spot', 'scale', [(0, OFF), (.5, OFF), (1.5, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (visit_room, showroom): f.keep_origin = True
ASSETS = {'ka_set_visit_room': visit_room, 'ka_set_showroom': showroom}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
