"""Sets: a building site and its container site office.
ka_set_construction: KURO 리버파크 신축공사 site (26 x 20 m): a four-storey concrete frame with columns, slabs, rebar
  starters and formwork, scaffolding with green safety mesh on the front, a tower crane with counter-jib weights and a
  hook carrying a rebar bundle, a material hoist, stacked site-office containers with stairs, a hoarding fence with a
  gate and a safety board, rebar and cement stacks, a wheelbarrow, cones and floodlights.
  Clips: 'illuminate' (floodlights), 'crane' (the crane slews and lowers its load), 'beacon' (rotating warning lights),
  'hoist' (the hoist cage climbs).
ka_set_site_office: the inside of a site-office container (6 x 2.4 m): desks with rolled drawings, a pinned schedule
  board, hard hats and vests on hooks, a CCTV monitor, a water dispenser with coffee sticks, a small heater, a window
  with blinds and corrugated walls.  Clips: 'illuminate', 'heater' (the heater glows), 'cctv' (camera views cycle),
  'door' (the door opens).
All names fictional (KURO).  run: python3 a_set_construction_office.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def mesh_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(40, 120, 70))
    for x in range(0, W, 6): d.line([(x, 0), (x, H_)], fill=(30, 96, 56), width=2)
    for y in range(0, H_, 6): d.line([(0, y), (W, y)], fill=(30, 96, 56), width=2)

def corrugated_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(220, 222, 220))
    for x in range(0, W, 32): d.rectangle([x, 0, x + 12, H_], fill=(196, 198, 198)); d.line([(x + 14, 0), (x + 14, H_)], fill=(236, 238, 236), width=3)

def lattice(name, parent, a, b, w, m, step=2.0):
    """square lattice tower/boom from a to b (axis aligned along z only for the mast)"""
    n = max(1, int((b - a) / step))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_c{sx}{sy}', (sx * w / 2, sy * w / 2, a), (sx * w / 2, sy * w / 2, b), .05, m, parent, 6)
    for i in range(n):
        z0 = a + i * step; z1 = z0 + step
        for (p, q) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            stick(f'{name}_d{i}{p}{q}', (p[0] * w / 2, p[1] * w / 2, z0), (q[0] * w / 2, q[1] * w / 2, z1), .025, m, parent, 4)
            stick(f'{name}_h{i}{p}{q}', (p[0] * w / 2, p[1] * w / 2, z1), (q[0] * w / 2, q[1] * w / 2, z1), .025, m, parent, 4)

def construction(rt):
    rr = random.Random(81)
    uv_box(box('ground', (26, 20, .1), (0, 0, -.05), mat('CS_Dirt', 0x8a7a62, 0, .95, ntex='concrete_nrm.jpg', nstr=2.0), rt), 3.0)
    uv_box(box('haul_road', (26, 4, .03), (0, -6.5, .01), mat('CS_Gravel', 0x8a8880, 0, .9, ntex='concrete_nrm.jpg', nstr=2.2), rt), 1.5)
    conc = mat('CS_Conc', 0xffffff, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.2)
    # concrete frame: 4 storeys, 12 x 8 m
    bx, by = 1.0, 4.0
    for f in range(4):
        z = f * 3.2
        if f < 4: uv_box(box(f'slab{f}', (12.4, 8.4, .25), (bx, by, z + .12), conc, rt), 3.0)
        for i in range(4):
            for j in range(3):
                x = bx - 6 + i * 4; y = by - 4 + j * 4
                if f == 3 and (i + j) % 2: continue
                uv_box(box(f'col{f}{i}{j}', (.5, .5, 3.0 if f < 3 else 1.6), (x, y, z + .25 + (1.5 if f < 3 else .8)), conc, rt), 1.5)
                if f == 3:
                    for q in range(4): stick(f'rebar{i}{j}{q}', (x - .15 + (q % 2) * .3, y - .15 + (q // 2) * .3, z + 1.85), (x - .15 + (q % 2) * .3 + rr.uniform(-.05, .05), y - .15 + (q // 2) * .3, z + 3.0), .012, mat('CS_Rebar', 0x6a3a22, .7, .6), rt, 4)
    for q in range(6): box(f'formwork{q}', (1.2, .05, 1.0), (bx - 5 + q * 2, by + 3.8, 9.6 + .75), mat('CS_Form', 0xc8a060, 0, .7, tex='wood_pine_col.jpg'), rt)
    # scaffolding with safety mesh on the front face
    sm = mat('CS_Scaf', 0xc8ccd0, .8, .35)
    yf = by - 4.6
    for i in range(9):
        x = bx - 6.2 + i * 1.55
        for yy in (yf, yf - .9): stick(f'sc_up{i}{yy}', (x, yy, 0), (x, yy, 11.5), .024, sm, rt, 5)
    for k in range(7):
        z = .2 + k * 1.8
        for yy in (yf, yf - .9): stick(f'sc_led{k}{yy}', (bx - 6.2, yy, z), (bx + 6.2, yy, z), .024, sm, rt, 5)
        uv_box(box(f'sc_board{k}', (12.4, .85, .04), (bx, yf - .45, z + .02), mat('CS_Plank', 0xb0a080, .2, .7, tex='wood_pine_col.jpg'), rt), 1.0)
    plane_uv('safety_mesh', 12.6, 11.5, (bx, yf - .95, 5.75), mat('CS_Mesh', 0x9ab89a, 0, .8, tex=_tex('cs_mesh.jpg', (256, 256), mesh_fn), alpha=.55, double=True), rt, uv=(0, 0, 12, 11))
    sign('cs_banner', ['KURO 건설', '안전은 기본 · 품질은 자부심'], 6.0, 1.2, (bx, yf - .97, 9.0), (255, 255, 255), (20, 60, 140), rt, res=(1500, 300), emit=0)
    # tower crane at the back right
    cx, cy = 10.0, 7.0
    red = mat('CS_CraneY', 0xf0b018, .3, .45)
    crane = node('crane', rt, (cx, cy, 0))
    uv_box(box('crane_base', (3, 3, .8), (0, 0, .4), conc, crane), 2.0)
    lattice('mast', crane, .8, 24.0, 1.6, red, 2.4)
    slew = node('crane_slew', crane, (0, 0, 24.0), (0, 0, .9))
    box('slew_ring', (1.8, 1.8, .4), (0, 0, .2), red, slew)
    rbox('crane_cab', (1.3, 1.4, 1.5), (1.4, -.2, .9), mat('CS_Cab', 0xf4f4f0, .2, .4), slew, .05)
    box('cab_glass', (.02, 1.2, .9), (2.06, -.2, 1.0), mat('CS_CabGlass', 0x3a4a5a, .2, .05, coat=1), slew)
    for sy in (-1, 1): stick(f'jib_top{sy}', (0, sy * .5, .4), (-30, sy * .5, .4), .05, red, slew, 6)
    stick('jib_low', (0, 0, 1.4), (-30, 0, 1.4), .05, red, slew, 6)
    for i in range(15):
        x0 = -i * 2.0; x1 = x0 - 2.0
        for sy in (-1, 1): stick(f'jib_d{i}{sy}', (x0, sy * .5, .4), (x1, 0, 1.4), .025, red, slew, 4)
        stick(f'jib_r{i}', (x1, -.5, .4), (x1, .5, .4), .025, red, slew, 4)
    for sy in (-1, 1): stick(f'cjib{sy}', (0, sy * .6, .4), (9, sy * .6, .4), .06, red, slew, 6)
    for q in range(3): uv_box(box(f'cweight{q}', (1.0, 1.6, 1.6), (6.4 + q * 1.05, 0, -.4), conc, slew), 1.0)
    stick('apex', (0, 0, .4), (0, 0, 6.0), .1, red, slew, 6)
    stick('tie_jib', (0, 0, 6.0), (-18, 0, 1.4), .02, M_satin(), slew, 4); stick('tie_cj', (0, 0, 6.0), (8.5, 0, .4), .02, M_satin(), slew, 4)
    trolley = node('trolley', slew, (-18.0, 0, .3))
    box('trolley_b', (.8, 1.0, .3), (0, 0, 0), mat('CS_Steel', 0x5a5e62, .7, .4), trolley)
    hookc = node('hook_cable', trolley, (0, 0, 0))
    stick('hook_cable_s', (0, 0, 0), (0, 0, -1.0), .015, M_blackmatte(), hookc, 4)
    hook = node('hook', trolley, (0, 0, -12.0))
    rbox('hook_block', (.4, .25, .5), (0, 0, .25), mat('CS_Hook', 0xd82a2a, .3, .5), hook, .04)
    torus('hook_h', .12, .03, (0, 0, -.1), M_satin(), hook, 16, 6, rot=(PI / 2, 0, 0), arc=PI * 1.5)
    for q in range(2): stick(f'sling{q}', (0, 0, -.2), ((q * 2 - 1) * 1.2, 0, -1.2), .01, M_blackmatte(), hook, 4)
    for q in range(12): stick(f'load_rebar{q}', (-1.5, -.15 + (q % 4) * .1, -1.25 - (q // 4) * .06), (1.5, -.15 + (q % 4) * .1, -1.25 - (q // 4) * .06), .02, mat('CS_Rebar', 0x6a3a22, .7, .6), hook, 4)
    hookc.scale = (1, 1, 12.0)
    # material hoist on the left side of the frame
    hx, hy = bx - 7.2, by
    for sx in (-1, 1): stick(f'hoist_rail{sx}', (hx, hy + sx * .4, 0), (hx, hy + sx * .4, 12.5), .06, red, rt, 6)
    for q in range(6): stick(f'hoist_tie{q}', (hx, hy - .4, 1 + q * 2), (hx, hy + .4, 1 + q * 2), .03, red, rt, 4)
    cage = node('hoist_cage', rt, (hx - .9, hy, .1))
    box('cage_floor', (1.5, 1.4, .08), (0, 0, .04), mat('CS_Steel', 0x5a5e62, .7, .4), cage)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'cage_post{sx}{sy}', (sx * .72, sy * .67, 0), (sx * .72, sy * .67, 2.2), .02, sm, cage, 4)
    box('cage_roof', (1.5, 1.4, .05), (0, 0, 2.2), mat('CS_Steel', 0x5a5e62, .7, .4), cage)
    plane_uv('cage_mesh', 1.4, 2.1, (0, -.68, 1.1), mat('CS_CageMesh', 0x9aa0a4, .5, .5, alpha=.4, double=True), cage)
    # stacked containers with stairs (site office)
    cm = mat('CS_Container', 0xffffff, .3, .5, tex=_tex('cs_corr.jpg', (512, 256), corrugated_fn))
    for lvl in range(2):
        g = node(f'container{lvl}', rt, (-9.0, 6.5, lvl * 2.6))
        uv_box(box(f'ct{lvl}_body', (6.0, 2.4, 2.55), (0, 0, 1.275), cm, g), 2.5)
        for q in range(2): box(f'ct{lvl}_win{q}', (1.0, .02, .8), (-1.5 + q * 2.5, -1.21, 1.5), mat('CS_CWin', 0x3a4a5a, .2, .05, coat=1), g)
        box(f'ct{lvl}_door', (.9, .03, 2.0), (2.2, -1.22, 1.05), mat('CS_CDoor', 0x8a9096, .5, .4), g)
    sign('ct_sign', ['현장사무소 · KURO 건설'], 2.4, .35, (-9.0, 6.5 - 1.23, 2.25), (20, 60, 140), (255, 255, 255), rt, res=(1000, 145), emit=0)
    for q in range(9): box(f'stair{q}', (1.0, .3, .05), (-5.5, 5.0 + q * .28, .29 * (q + 1)), M_satin(), rt)
    stick('stair_rail', (-5.0, 5.0, 1.0), (-5.0, 7.5, 3.6), .02, M_satin(), rt, 4)
    # hoarding fence with gate and safety board
    fm = mat('CS_Fence', 0xf0f0ec, .3, .5)
    for q in range(26):
        x = -12.5 + q * 1.0
        if -1.5 < x < 3.5: continue
        box(f'hoard{q}', (.98, .06, 2.4), (x, -9.4, 1.2), fm, rt)
        box(f'hoard{q}_band', (.98, .065, .3), (x, -9.4, 1.9), mat('CS_Band', 0x2a8a4a, 0, .5), rt)
    for sx in (-1, 1): box(f'gate_post{sx}', (.3, .3, 3.2), (1.0 + sx * 2.5, -9.4, 1.6), mat('CS_Steel', 0x5a5e62, .7, .4), rt)
    sign('gate_sign', ['KURO 리버파크 신축공사', '공사기간 2026.03 ~ 2028.02 · 시공 KURO 건설'], 5.0, .8, (1.0, -9.48, 3.6), (20, 60, 140), (255, 255, 255), rt, res=(1500, 240), emit=.3)
    sign('safety_board', ['안전제일', '무재해 D+127', '안전모 · 안전화 · 안전대 필수'], 2.4, 1.6, (-6.0, -9.44, 1.6), (255, 255, 255), (200, 30, 30), rt, res=(900, 600), fs=70, emit=0)
    # materials, wheelbarrow, cones
    for q in range(30): stick(f'rebar_stack{q}', (-4.5, -4.0 + (q % 10) * .06, .05 + (q // 10) * .05), (3.5, -4.0 + (q % 10) * .06, .05 + (q // 10) * .05), .014, mat('CS_Rebar', 0x6a3a22, .7, .6), rt, 4)
    for q in range(2): box(f'pallet{q}', (1.2, 1.0, .12), (6.0, -3.5 + q * 1.4, .06), mat('CS_Pallet', 0xb08a5a, 0, .8, tex='wood_pine_col.jpg'), rt)
    for q in range(16): rbox(f'cement{q}', (.55, .35, .14), (6.0 - .28 + (q % 2) * .56, -3.5 + ((q // 2) % 2) * .4 - .2 + (q // 8) * 1.4, .19 + ((q // 4) % 2) * .15), mat('CS_Cement', 0xd8d4c8, 0, .8), rt, .05)
    wb = node('wheelbarrow', rt, (4.0, -1.5, 0), (0, 0, .6))
    rbox('wb_tub', (.7, .55, .3), (0, 0, .55), mat('CS_WB', 0x2a8a4a, .3, .4), wb, .08)
    cyl('wb_wheel', .18, .08, (-.48, -.04, .18), M_blackmatte(), wb, 16, rot=(PI / 2, 0, 0))
    for sy in (-1, 1): stick(f'wb_handle{sy}', (-.3, sy * .2, .45), (.8, sy * .25, .6), .02, M_satin(), wb, 6)
    for q in range(6):
        cg = node(f'cone{q}', rt, (-1.0 + q * .9, -8.2, 0))
        lathe(f'cone{q}_s', [(0, 0), (.18, 0), (.18, .03), (.04, .7), (0, .7)], (0, 0, 0), mat('CS_Cone', 0xf05a20, 0, .5), cg, 16)
        torus(f'cone{q}_band', .09, .012, (0, 0, .42), mat('CS_ConeBand', 0xf4f4f4, 0, .4), cg, 16, 4)
    # floodlight towers and beacons
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-11, -8), (11.5, -8))):
        stick(f'flood{k}_pole', (x, y, 0), (x, y, 7.0), .1, mat('CS_Steel', 0x5a5e62, .7, .4), rt, 8)
        box(f'flood{k}_head', (1.2, .3, .6), (x, y, 7.2), mat('CS_Steel', 0x5a5e62, .7, .4), rt, rot=(.5, 0, 0))
        box(f'flood{k}_glow', (1.1, .02, .5), (x, y + .2, 7.1), glow('CS_Flood', 0xfff8e8, 40), lights, rot=(.5 + PI / 2 - PI / 2, 0, 0))
    beacons = []
    for k, (x, y, z) in enumerate(((-3.5, -9.4, 3.3), (5.5, -9.4, 3.3))):
        cyl(f'beacon{k}_base', .1, .08, (x, y, z), M_blackmatte(), rt, 12)
        bn = node(f'beacon{k}', rt, (x, y, z + .08))
        cyl(f'beacon{k}_dome', .09, .12, (0, 0, 0), mat('CS_BeaconDome', 0xffa020, 0, .1, alpha=.7), bn, 14)
        box(f'beacon{k}_ref', (.14, .02, .08), (0, .03, .06), glow('CS_Beacon', 0xff9010, 30), bn)
        beacons.append(bn)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(slew, 'crane', 'rotation_euler', [(0, (0, 0, .9)), (2.4, (0, 0, .33)), (D_, (0, 0, .33))])
    clip(trolley, 'crane', 'location', [(0, (-18, 0, .3)), (2.4, (-16, 0, .3)), (D_, (-16, 0, .3))])
    clip(hook, 'crane', 'location', [(0, (0, 0, -12)), (2.4, (0, 0, -12)), (D_, (0, 0, -13.0))])
    clip(hookc, 'crane', 'scale', [(0, (1, 1, 12)), (2.4, (1, 1, 12)), (D_, (1, 1, 13.0))])
    for bn in beacons: clip(bn, 'beacon', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 8 * PI))], linear=True)
    clip(cage, 'hoist', 'location', [(0, (hx - .9, hy, .1)), (.4, (hx - .9, hy, .1)), (3.6, (hx - .9, hy, 9.7)), (D_, (hx - .9, hy, 9.7))])
    return rt

def cctv_fn(k):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(k)
        for i in range(2):
            for j in range(2):
                x0, y0 = i * W // 2, j * H_ // 2; g = r.randint(60, 110)
                d.rectangle([x0, y0, x0 + W // 2 - 2, y0 + H_ // 2 - 2], fill=(g, g, g + 6))
                d.rectangle([x0 + 20, y0 + H_ // 4, x0 + W // 2 - 30, y0 + H_ // 2 - 10], fill=(g - 30, g - 30, g - 24))
                d.line([(x0 + 40, y0 + 10), (x0 + 60, y0 + H_ // 2 - 20)], fill=(200, 160, 40), width=4)
                d.text((x0 + 8, y0 + 6), f'CAM {k * 4 + i * 2 + j + 1}', font=ImageFont.truetype(FK, 16), fill=(240, 240, 240))
    return fn

def schedule_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 246)); f = ImageFont.truetype(FK, 22)
    d.text((20, 14), '공정표 · KURO 리버파크', font=ImageFont.truetype(FK, 30), fill=(20, 40, 90))
    tasks = ('토공사', '기초', '골조 1-4층', '골조 5-8층', '외벽', '설비', '마감')
    for i, t in enumerate(tasks):
        y = 70 + i * 44; d.text((20, y), t, font=f, fill=(30, 30, 30))
        a = 160 + i * 70; d.rectangle([a, y + 4, a + 160, y + 28], fill=(60, 130, 200) if i < 3 else (220, 220, 220))
    d.line([(420, 60), (420, H_ - 10)], fill=(220, 40, 40), width=3)

def site_office(rt):
    X0, X1, Y0, Y1, H = -3, 3, -1.2, 1.2, 2.4
    rr = random.Random(83)
    uv_box(box('floor', (6, 2.4, .04), (0, 0, -.02), mat('SO_Floor', 0x6a6a64, 0, .7, ntex='concrete_nrm.jpg', nstr=.6), rt), 1.0)
    box('ceiling', (6, 2.4, .04), (0, 0, H + .02), mat('SO_Ceil', 0xe8e8e4, 0, .8), rt)
    wm = mat('SO_Wall', 0xffffff, .2, .6, tex=_tex('cs_corr.jpg', (512, 256), corrugated_fn))
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(1.0, 2.0, .9, 1.7), (3.5, 4.5, .9, 1.7), (4.8, 5.7, 0, 2.05)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.08)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.5)
    for q, x in enumerate((-1.5, 1.0)):
        box(f'win{q}', (1.0, .02, .8), (x, Y0, 1.3), mat('SO_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
        for s in range(10): box(f'blind{q}{s}', (1.0, .03, .01), (x, Y0 + .06, 1.66 - s * .075), mat('SO_Blind', 0xf0eee8, 0, .6), rt, rot=(.7, 0, 0))
    # desks with drawings
    for k, x in enumerate((-2.0, -.4)):
        box(f'desk{k}', (1.4, .7, .74), (x, Y1 - .4, .37), mat('SO_Desk', 0xd8d4c8, .2, .5), rt)
        box(f'desk{k}_top', (1.42, .72, .03), (x, Y1 - .4, .755), mat('SO_DeskTop', 0x9a8a70, 0, .6), rt)
        box(f'drawing{k}', (.8, .55, .003), (x - .1, Y1 - .4, .772), mat('SO_Drawing', 0xd8e4f4, 0, .7), rt, rot=(0, 0, .1 * (k * 2 - 1)))
        for q in range(3): cyl(f'roll{k}{q}', .03, .7, (x + .45 - q * .07, Y1 - .5 - q * .05, .8), mat('SO_Roll', 0xf4f0e4, 0, .7), rt, 10, rot=(0, PI / 2, .2))
        cg = node(f'chair{k}', rt, (x, Y1 - 1.0, 0), (0, 0, PI))
        rbox(f'ch{k}_seat', (.45, .43, .06), (0, 0, .46), mat('SO_Chair', 0x2a2a2c, 0, .6), cg, .02)
        rbox(f'ch{k}_back', (.43, .05, .45), (0, .2, .76), mat('SO_Chair', 0x2a2a2c, 0, .6), cg, .02)
        cyl(f'ch{k}_post', .025, .44, (0, 0, 0), M_chrome(), cg, 10)
    rbox('laptop', (.32, .22, .015), (-.2, Y1 - .45, .775), mat('SO_Alu', 0xb8bcc0, .8, .3), rt, .005)
    rbox('helmet_desk', (.28, .32, .16), (-1.6, Y1 - .3, .85), mat('SO_Helmet', 0xf4f4f0, 0, .3, coat=.6), rt, .12)
    # schedule board and CCTV monitor
    plane_uv('schedule', 1.4, .8, (1.6, Y1 - .045, 1.6), mat('SO_Schedule', 0xffffff, 0, .5, tex=_tex('so_schedule.jpg', (700, 400), schedule_fn)), rt)
    for q in range(6): sphere(f'pin{q}', .01, (1.0 + q * .24, Y1 - .055, 1.97), mat('SO_Pin', 0xd82a2a, 0, .4), rt, 6, 4)
    box('cctv_bez', (.7, .05, .45), (-1.2, Y1 - .07, 1.75), M_blackgloss(), rt)
    cams = []
    for k in range(2): cams.append(plane_uv(f'cctv{k}', .66, .41, (-1.2, Y1 - .1 - k * .0005, 1.75), mat(f'SO_CCTV{k}', 0xffffff, 0, .3, tex=_tex(f'so_cctv{k}.jpg', (640, 400), cctv_fn(k)), emit=0xffffff, emit_s=1.0, emit_tex=True), rt))
    # hooks with hard hats and vests on the left wall
    for q in range(4):
        y = -.7 + q * .45
        stick(f'hook{q}', (X0 + .04, y, 1.7), (X0 + .14, y, 1.72), .008, M_satin(), rt, 4)
        rbox(f'hat{q}', (.26, .3, .14), (X0 + .2, y, 1.76), mat(f'SO_Hat{q % 3}', (0xf0c020, 0xf4f4f0, 0x2a6ad8)[q % 3], 0, .3, coat=.6), rt, .11)
        box(f'vest{q}', (.04, .4, .55), (X0 + .1, y, 1.3), mat('SO_Vest', 0xe8f020, 0, .5, emit=0xd8ff20, emit_s=.15), rt)
        box(f'vest{q}_band', (.045, .4, .05), (X0 + .1, y, 1.25), mat('SO_Reflect', 0xd8dcde, .8, .2), rt)
    # water dispenser, coffee, heater
    rbox('water_disp', (.32, .32, 1.0), (X1 - .3, .6, .5), mat('SO_WD', 0xf4f4f2, 0, .3), rt, .03)
    cyl('water_bottle', .14, .4, (X1 - .3, .6, 1.0), mat('SO_Bottle', 0x9ad0f0, 0, .05, transm=.6, alpha=.5), rt, 16)
    rbox('coffee_box', (.25, .12, .12), (X1 - .7, Y1 - .3, .82), mat('SO_Coffee', 0xd8a020, 0, .4), rt, .01)
    box('side_table', (.5, .4, .76), (X1 - .7, Y1 - .3, .38), mat('SO_Desk', 0xd8d4c8, .2, .5), rt)
    ht = node('heater', rt, (.9, -.5, 0), (0, 0, PI))
    rbox('ht_body', (.4, .25, .55), (0, 0, .3), mat('SO_Heater', 0xc8ccd0, .5, .4), ht, .05)
    torus('ht_guard', .14, .006, (0, -.13, .32), M_satin(), ht, 20, 4, rot=(PI / 2, 0, 0))
    hglow = node('ht_glow', ht)
    cyl('ht_coil', .12, .01, (0, -.12, .32), glow('SO_Coil', 0xff6020, 12), hglow, 18, rot=(PI / 2, 0, 0))
    dr = node('door', rt, (X0 + 4.8, Y0, 0))
    box('door_p', (.9, .04, 2.0), (.45, 0, 1.0), mat('SO_Door', 0x8a9096, .5, .4), dr)
    stick('door_h', (.8, -.04, 1.0), (.8, -.04, 1.1), .012, M_satin(), dr, 4)
    lights = node('lights', rt)
    for x in (-1.5, 1.5): box(f'cl{x}', (1.2, .15, .03), (x, 0, H - .03), glow('SO_Tube', 0xf8fcff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    hglow.scale = OFF
    clip(hglow, 'heater', 'scale', [(0, OFF), (.3, OFF), (1.5, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, sc in enumerate(cams):
        clip(sc, 'cctv', 'scale', [(0, (1, 1, 1) if k == 0 else OFF), (2.0, (1, 1, 1) if k == 0 else OFF), (2.05, OFF if k == 0 else (1, 1, 1)), (D_, OFF2 if k == 0 else (1, 1, 1))])
    cams[1].scale = OFF
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, 0, -1.4)), (2.8, (0, 0, -1.4)), (D_, (0, 0, 0))])
    return rt

for f in (construction, site_office): f.keep_origin = True
ASSETS = {'ka_set_construction': construction, 'ka_set_site_office': site_office}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
