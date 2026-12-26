"""Medical sets: an intensive-care unit, and the patient compartment of an ambulance.
ka_set_icu: KURO 병원 중환자실 (about 12 x 8 m): four ICU bays with electric beds, patient monitors with ECG traces,
  ventilators, IV poles with drip bags, ceiling-track curtains, a central nurses' station with monitors, a crash
  cart, hand-sanitiser posts and cool clinical lighting.  Clips: 'illuminate', 'ecg' (bay 2 monitor goes flat),
  'curtain' (bay 1 curtain draws).
ka_set_ambulance_in: KURO 119 ambulance patient compartment (about 3.6 x 1.9 x 1.8 m inside): a stretcher on its
  mount, a bench and an attendant seat, overhead cabinets, an oxygen bottle with regulator, a wall monitor, a suction
  unit, grab rails, blue-white LED lights and rear doors with windows.  Clips: 'illuminate', 'siren' (red-blue
  beacons through the windows), 'bump' (the box rocks over the road), 'doors' (rear doors swing open).
All names fictional (KURO).  run: python3 a_set_icu_ambulance.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, tile_tex
from a_set_vipward_golf import ecg_tex

PI = math.pi
OFF = (.001, .001, .001)

def monitor(name, parent, loc, rz, flat_node=False):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_body', (.42, .1, .34), (0, 0, 0), mat('IC_Mon', 0xe8eaec, 0, .4), g, .02)
    on = node(f'{name}_on', g)
    plane_uv(f'{name}_scr', .36, .26, (0, -.052, .0), mat('IC_ECG', 0xffffff, 0, .4, emit_tex=_tex('ic_ecg.jpg', (512, 360), ecg_tex(False)), emit_s=2.5, tex='ic_ecg.jpg'), on)
    off = None
    if flat_node:
        off = node(f'{name}_flat', g)
        plane_uv(f'{name}_scrf', .36, .26, (0, -.053, .0), mat('IC_ECGFlat', 0xffffff, 0, .4, emit_tex=_tex('ic_ecg_flat.jpg', (512, 360), ecg_tex(True)), emit_s=2.5, tex='ic_ecg_flat.jpg'), off)
        off.scale = OFF
    return g, on, off

def icu_bed(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    frame = mat('IC_BedFrame', 0xd8dce0, .5, .35)
    box(f'{name}_base', (.95, 2.1, .25), (0, 0, .2), frame, g)
    box(f'{name}_deck', (.9, 2.0, .06), (0, 0, .58), frame, g)
    rbox(f'{name}_mat', (.88, 1.95, .14), (0, 0, .68), mat('IC_Mat', 0xf4f8f8, 0, .7), g, .04)
    rbox(f'{name}_back', (.86, .7, .12), (0, .65, .85), mat('IC_Mat', 0xf4f8f8, 0, .7), g, .04, rot=(-.5, 0, 0))
    rbox(f'{name}_pillow', (.5, .28, .1), (0, .82, 1.02), mat('IC_Pillow', 0xffffff, 0, .8), g, .04, rot=(-.5, 0, 0))
    rbox(f'{name}_blanket', (.88, 1.1, .05), (0, -.4, .77), mat('IC_Blanket', 0x8ab4d8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), g, .02)
    for sx in (-1, 1): box(f'{name}_rail{sx}', (.03, .9, .2), (sx * .47, .3, .85), frame, g)
    box(f'{name}_head', (.95, .05, .55), (0, 1.05, .8), mat('IC_HeadB', 0x6a8aa8, 0, .4), g)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_caster{sx}{sy}', .05, .04, (sx * .4, sy * .95, .05), M_blackmatte(), g, 10, rot=(0, PI / 2, 0))
    return g

def icu(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4, 4, 3.0
    box('floor', (12, 8, .04), (0, 0, -.02), mat('IC_Floor', 0xb8c8c4, 0, .3, coat=.6), rt)
    box('ceiling', (12, 8, .04), (0, 0, H + .02), mat('IC_Ceil', 0xf2f4f4, 0, .8), rt)
    wm = mat('IC_Wall', 0xe4eeec, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(5.0, 7.0, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('headwall', (12, .1, 1.2), (0, Y1 - .12, 1.4), mat('IC_HeadWall', 0xd0dce0, .2, .5), rt)
    curtains = []; flat = on2 = None
    for k in range(4):
        x = -4.5 + k * 3.0
        icu_bed(f'bed{k}', rt, (x, Y1 - 1.4, 0), 0)
        m, on, off = monitor(f'mon{k}', rt, (x + .75, Y1 - .25, 1.85), 0, flat_node=(k == 1))
        if k == 1: flat, on2 = off, on
        vt = node(f'vent{k}', rt, (x - .85, Y1 - .8, 0))
        rbox(f'vt{k}_body', (.45, .4, .9), (0, 0, .75), mat('IC_Vent', 0xf0f2f4, 0, .4), vt, .04)
        box(f'vt{k}_scr', (.3, .01, .22), (0, -.205, 1.0), glow('IC_VentScr', 0x50c0ff, 2), vt)
        for sx in (-1, 1): stick(f'vt{k}_tube{sx}', (sx * .1, -.15, 1.2), (.6, -.5, 1.0), .015, mat('IC_Tube', 0xb8d8f0, 0, .2, transm=.4), vt, 6)
        stick(f'vt{k}_post', (0, 0, 0), (0, 0, .3), .03, M_satin(), vt, 6)
        iv = node(f'iv{k}', rt, (x + .8, Y1 - 1.6, 0))
        stick(f'iv{k}_pole', (0, 0, 0), (0, 0, 2.0), .012, M_chrome(), iv, 6)
        for a in range(5): stick(f'iv{k}_foot{a}', (0, 0, .05), (.25 * math.cos(a * 1.26), .25 * math.sin(a * 1.26), .05), .01, M_chrome(), iv, 4)
        rbox(f'iv{k}_bag', (.12, .04, .2), (.08, 0, 1.85), mat('IC_Bag', 0xe8f4ff, 0, .1, transm=.6), iv, .02)
        stick(f'iv{k}_line', (.08, 0, 1.74), (-.4, -.3, .9), .003, mat('IC_Tube', 0xb8d8f0, 0, .2, transm=.4), iv, 4)
        stick(f'track{k}', (x - 1.4, Y1 - 2.7, H - .05), (x + 1.4, Y1 - 2.7, H - .05), .015, M_satin(), rt, 6)
        cn = node(f'curtain{k}', rt, (x, Y1 - 2.7, 0))
        for q in range(10): box(f'ct{k}_{q}', (.28, .03, 2.2), (-1.26 + q * .28, .015 * (q % 2), 1.6), mat('IC_Curtain', 0xa8d0c8, 0, .9, double=True), cn, rot=(0, 0, .3 * (1 if q % 2 else -1)))
        cn.scale = (.25, 1, 1); cn.location = (x - 1.05, Y1 - 2.7, 0)
        curtains.append(cn)
    # nurses' station
    ns = node('station', rt, (0, -2.2, 0))
    box('ns_desk', (4.0, .8, 1.05), (0, 0, .525), mat('IC_Desk', 0xe8e4dc, 0, .5), ns)
    box('ns_top', (4.1, .9, .04), (0, 0, 1.07), mat('IC_Top', 0x5a8a9a, 0, .3, coat=.6), ns)
    for q in range(4):
        box(f'ns_mon{q}', (.5, .04, .32), (-1.5 + q, .2, 1.32), M_blackgloss(), ns)
        plane_uv(f'ns_scr{q}', .46, .28, (-1.5 + q, .178, 1.32), mat('IC_ECG', 0xffffff, 0, .4, emit_tex='ic_ecg.jpg', emit_s=2.5, tex='ic_ecg.jpg'), ns)
        exec_chair(f'ns_chair{q}', ns, (-1.5 + q, -.85, 0), PI, 0x1a1410, 1.0)
    cc = node('crash_cart', rt, (X1 - .6, -.5, 0), (0, 0, -PI / 2))
    rbox('cc_body', (.7, .5, 1.0), (0, 0, .55), mat('IC_Red', 0xc82a2a, .2, .4), cc, .03)
    for q in range(4): box(f'cc_drawer{q}', (.65, .01, .2), (0, -.255, .25 + q * .22), mat('IC_RedD', 0xa82020, .2, .4), cc)
    rbox('cc_defib', (.35, .3, .2), (0, 0, 1.15), mat('IC_Defib', 0xf0c020, 0, .4), cc, .03)
    for q, x in enumerate((-2.6, 2.6)):
        stick(f'san_post{q}', (x, -1.0, 0), (x, -1.0, 1.1), .025, M_satin(), rt, 6)
        rbox(f'san_btl{q}', (.1, .08, .2), (x, -1.0, 1.2), mat('IC_San', 0xf8f8f8, 0, .3), rt, .02)
    sign('ic_name', ['KURO 병원  중환자실 (ICU)'], 3.0, .3, (0, Y0 + .085, 2.6), (228, 238, 236), (30, 100, 110), rt, rot=(0, 0, PI), res=(1100, 110), emit=0)
    lights = node('lights', rt)
    for x in (-4.5, -1.5, 1.5, 4.5):
        box(f'bay_light{x}', (1.4, .3, .03), (x, Y1 - 1.4, H - .03), glow('IC_Panel', 0xf4faff, 12), lights)
        box(f'aisle_light{x}', (1.4, .3, .03), (x, -1.4, H - .03), glow('IC_Panel', 0xf4faff, 12), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(on2, 'ecg', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF)])
    clip(flat, 'ecg', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    cn = curtains[0]; p = tuple(cn.location)
    clip(cn, 'curtain', 'scale', [(0, (.25, 1, 1)), (.3, (.25, 1, 1)), (2.2, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(cn, 'curtain', 'location', [(0, p), (.3, p), (2.2, (p[0] + 1.05, p[1], p[2])), (D_, (p[0] + 1.05, p[1], p[2]))])
    return rt

def ambulance_in(rt):
    L, W, Hh = 3.6, 1.9, 1.8
    box_ = node('box', rt)
    shell = mat('AM_Shell', 0xf2f4f6, 0, .4)
    box('am_floor', (L, W, .05), (0, 0, .025), mat('AM_Floor', 0x5a6a7a, 0, .5, ntex='concrete_nrm.jpg', nstr=.4), box_)
    box('am_ceil', (L, W, .05), (0, 0, Hh), shell, box_)
    box('am_wall_l', (L, .05, Hh), (0, W / 2, Hh / 2), shell, box_)
    box('am_wall_r_lo', (L, .05, .9), (0, -W / 2, .45), shell, box_)
    box('am_wall_r_hi', (L, .05, .3), (0, -W / 2, Hh - .15), shell, box_)
    for q, x in enumerate((-1.2, .2)): box(f'am_win_r{q}', (.9, .03, .6), (x, -W / 2, 1.2), mat('AM_Glass', 0x2a3440, .2, .05, coat=1, alpha=.6), box_)
    box('am_win_fill', (.5, .05, .6), (-.5, -W / 2, 1.2), shell, box_); box('am_win_fill2', (1.1, .05, .6), (1.2, -W / 2, 1.2), shell, box_); box('am_win_fill3', (.3, .05, .6), (-1.75, -W / 2, 1.2), shell, box_)
    box('am_front', (.05, W, Hh), (-L / 2, 0, Hh / 2), shell, box_)
    box('am_pass', (.06, .6, .3), (-L / 2 + .01, 0, 1.4), mat('AM_Glass', 0x2a3440, .2, .05, coat=1, alpha=.6), box_)
    # rear doors (at +x)
    doors = []
    for sy in (-1, 1):
        dn = node(f'rdoor{sy}', box_, (L / 2, sy * W / 2, 0))
        box(f'rd{sy}_slab', (.05, W / 2, Hh), (0, -sy * W / 4, Hh / 2), shell, dn)
        box(f'rd{sy}_win', (.06, .5, .45), (0, -sy * W / 4, 1.3), mat('AM_Glass', 0x2a3440, .2, .05, coat=1, alpha=.6), dn)
        box(f'rd{sy}_stripe', (.06, W / 2, .1), (.01, -sy * W / 4, .8), mat('AM_Stripe', 0xd82a2a, 0, .4), dn)
        doors.append((dn, sy))
    # stretcher on mount, centre-left
    st = node('stretcher', box_, (.2, .25, 0))
    box('st_mount', (2.0, .5, .3), (0, 0, .2), M_satin(), st)
    rbox('st_mat', (1.9, .55, .12), (0, 0, .45), mat('AM_Mat', 0xf0a020, 0, .5), st, .04)
    rbox('st_back', (.6, .55, .1), (-.75, 0, .6), mat('AM_Mat', 0xf0a020, 0, .5), st, .04, rot=(0, .6, 0))
    for sy in (-1, 1): stick(f'st_rail{sy}', (-.6, sy * .3, .55), (.7, sy * .3, .55), .015, M_chrome(), st, 6)
    rbox('st_blanket', (1.0, .56, .04), (.3, 0, .53), mat('AM_Blanket', 0x3a6ad8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), st, .02)
    for q in range(3): box(f'st_strap{q}', (.06, .6, .02), (-.2 + q * .5, 0, .565), M_blackmatte(), st)
    # bench along the left wall, attendant seat at head
    bench_m = mat('AM_Seat', 0x2a4a8a, 0, .5)
    rbox('bench', (1.6, .45, .1), (.5, W / 2 - .3, .5), bench_m, box_, .03)
    rbox('bench_back', (1.6, .08, .5), (.5, W / 2 - .06, .85), bench_m, box_, .03)
    rbox('att_seat', (.45, .45, .1), (-1.35, .0, .5), bench_m, box_, .03)
    rbox('att_back', (.08, .45, .55), (-1.58, .0, .85), bench_m, box_, .03)
    # cabinets and equipment on the right wall
    for q in range(4): rbox(f'cab{q}', (.75, .35, .35), (-1.3 + q * .85, -W / 2 + .2, Hh - .35), mat('AM_Cab', 0xe0e6ec, 0, .4), box_, .02)
    for q in range(4): box(f'cab_door{q}', (.7, .01, .3), (-1.3 + q * .85, -W / 2 + .375, Hh - .35), mat('AM_CabGlass', 0xffffff, 0, .05, transm=1, alpha=.3), box_)
    cyl('o2_bottle', .09, .9, (1.3, -W / 2 + .2, .05), mat('AM_O2', 0x2a8a3a, .3, .4, coat=.5), box_, 16)
    cyl('o2_reg', .04, .1, (1.3, -W / 2 + .2, 1.0), M_chrome(), box_, 12)
    mn, on, _ = monitor('am_mon', box_, (-1.0, -W / 2 + .1, 1.2), 0)
    mn.rotation_euler = (0, 0, PI)
    rbox('suction', (.3, .25, .3), (-.2, -W / 2 + .18, .65), mat('AM_Suct', 0xf0f0ee, 0, .4), box_, .03)
    for x in (-1.0, .5): stick(f'grab{x}', (x, -.2, Hh - .1), (x + 1.0, -.2, Hh - .1), .015, M_chrome(), box_, 6)
    sign('am_label', ['KURO 119  구급 1'], .7, .15, (.4, W / 2 - .03, 1.55), (242, 244, 246), (200, 30, 30), box_, rot=(0, 0, 0), res=(560, 120), emit=0)
    # beacon glow outside (through the windows)
    siren = node('siren', rt)
    for q, (x, c) in enumerate(((-1.2, 0xff2010), (.2, 0x2050ff))):
        box(f'beam{q}', (.9, .02, .6), (x, -W / 2 - .3, 1.2), glow(f'AM_Beam{q}', c, 6), siren)
    siren.scale = OFF
    road = node('road', rt)
    box('road_plane', (60, 30, .05), (0, 0, -.4), mat('AM_Road', 0x1a1a1c, 0, .8), road)
    lights = node('lights', box_)
    for x in (-1.0, .5): box(f'led{x}', (.8, .25, .02), (x, 0, Hh - .03), glow('AM_LED', 0xeaf4ff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(siren, 'siren', 'scale', [(0, OFF)] + [(t, (1, 1, 1) if int(t * 4) % 2 == 0 else OFF) for t in [i / 8 for i in range(1, 33)]])
    clip(box_, 'bump', 'rotation_euler', [(t, (.012 * math.sin(t * 7), .008 * math.sin(t * 5.3), 0)) for t in [i / 8 for i in range(33)]])
    for dn, sy in doors: clip(dn, 'doors', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (2.0, (0, 0, sy * 1.6)), (D_, (0, 0, sy * 1.6))])
    return rt

for f in (icu, ambulance_in): f.keep_origin = True
ASSETS = {'ka_set_icu': icu, 'ka_set_ambulance_in': ambulance_in}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
