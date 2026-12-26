"""Sets: a fishing pond and a dry cleaner.
ka_set_fishing_pond: KURO 낚시터 (22 x 16 m): a square pond with a concrete rim, covered wooden decks with plastic
  chairs, rods on holders with lines and glowing float tips, bait and tackle boxes, keep nets, parasols, reeds, a
  snack hut with a price board, lamp posts and a fishing-net fence.  Clips: 'illuminate' (lamps and float tips),
  'bite' (a float dips, the rod bends and is struck), 'cast' (a rod swings and the float flies out), 'ripple' (rings
  spread on the water).
ka_set_drycleaner: KURO 세탁 · 수선 dry cleaner (7 x 5 m): a ceiling conveyor loop of clothes in plastic covers, a
  counter with a ticket book and a cash tray, a steam press, an ironing board with a steam iron, a sewing machine
  for alterations, shelves of folded bedding and a tag board.  Clips: 'illuminate', 'conveyor' (the clothes loop
  turns), 'press' (the press head closes and steams), 'iron' (the iron glides).
All names fictional (KURO).  run: python3 a_set_fishing_cleaner.py [name ...]"""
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

def plastic_chair(name, parent, loc, rz, col):
    g = node(name, parent, loc, (0, 0, rz)); m_ = mat(f'FP_Chair{col:06x}', col, 0, .35, coat=.4)
    rbox(f'{name}_seat', (.44, .42, .04), (0, 0, .42), m_, g, .02)
    rbox(f'{name}_back', (.44, .04, .38), (0, .21, .66), m_, g, .02, rot=(-.15, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_leg{sx}{sy}', (sx * .2, sy * .19, .42), (sx * .23, sy * .23, 0), .015, m_, g, 6)
    return g

def fishing_pond(rt):
    rr = random.Random(31)
    PX, PY, WZ = 7.0, 5.0, -.35   # pond half sizes and water level
    gm = mat('FP_Ground', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.2)
    E = PY + .3; F = PX + .3
    for nm, sz, lc in (('ground_n', (22, 8 - E, .1), (0, (8 + E) / 2, -.05)), ('ground_s', (22, 8 - E, .1), (0, -(8 + E) / 2, -.05)),
                       ('ground_w', (11 - F, 2 * E, .1), (-(11 + F) / 2, 0, -.05)), ('ground_e', (11 - F, 2 * E, .1), ((11 + F) / 2, 0, -.05))):
        uv_box(box(nm, sz, lc, gm, rt), 2.0)
    box('pond_bed', (2 * PX, 2 * PY, .1), (0, 0, -1.2), mat('FP_Bed', 0x1a2418, 0, 1), rt)
    for nm, sz, lc in (('rim_n', (2 * PX + .6, .3, .5), (0, PY + .15, -.2)), ('rim_s', (2 * PX + .6, .3, .5), (0, -PY - .15, -.2)),
                       ('rim_e', (.3, 2 * PY, .5), (PX + .15, 0, -.2)), ('rim_w', (.3, 2 * PY, .5), (-PX - .15, 0, -.2))):
        uv_box(box(nm, sz, lc, mat('FP_Rim', 0xb8b4aa, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.2), rt), 1.5)
    uv_box(box('water', (2 * PX, 2 * PY, .02), (0, 0, WZ), mat('FP_Water', 0x2a3e2c, .1, .12, coat=1, ntex='concrete_nrm.jpg', nstr=.5), rt), 3.0)
    for q in range(30):
        x = rr.choice((-1, 1)) * rr.uniform(PX - .6, PX - .1) if q % 2 else rr.uniform(-PX + .2, PX - .2); y = rr.uniform(-PY + .2, PY - .2) if q % 2 else rr.choice((-1, 1)) * rr.uniform(PY - .5, PY - .1)
        for k in range(5): stick(f'reed{q}_{k}', (x, y, WZ), (x + rr.uniform(-.15, .15), y + rr.uniform(-.15, .15), WZ + rr.uniform(.8, 1.4)), .008, mat('FP_Reed', 0x8a9a4a, 0, .7), rt, 4)
    # covered decks along the north and south banks
    wd = mat('FP_Deck', 0xffffff, 0, .7, tex='wood_pine_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.6)
    lamps = node('lights', rt)
    rods = []
    seats = [(-5.0, 1), (-2.5, 1), (0.0, 1), (2.5, 1), (5.0, 1), (-4.0, -1), (-1.2, -1), (1.6, -1), (4.4, -1)]
    for k, (x, side) in enumerate(seats):
        g = node(f'deck{k}', rt, (x, side * (PY - .4), 0), (0, 0, 0 if side > 0 else PI))
        uv_box(box(f'dk{k}_floor', (2.2, 1.6, .08), (0, .3, .04), wd, g), 1.0)
        for sx in (-1, 1):
            for sy in (-1, 1): box(f'dk{k}_post{sx}{sy}', (.08, .08, 2.3), (sx * 1.05, .3 + sy * .75, 1.15), wd, g)
        rbox(f'dk{k}_roof', (2.5, 1.9, .06), (0, .3, 2.35), mat(f'FP_Roof{k % 3}', (0x2a6ab0, 0x3a8a4a, 0xc84030)[k % 3], 0, .5), g, .02, rot=(.12, 0, 0))
        stick(f'dk{k}_rail', (-1.05, -.45, .6), (1.05, -.45, .6), .025, wd, g, 6)
        plastic_chair(f'dk{k}_chair', g, (.2, .5, .08), 0, (0x2a6ad0, 0xf0f0f0, 0x3aa050)[k % 3])
        rbox(f'dk{k}_box', (.45, .3, .3), (-.6, .6, .23), mat(f'FP_Tackle{k % 2}', (0x3a5a8a, 0xd8d8d0)[k % 2], 0, .4, coat=.4), g, .03)
        rbox(f'dk{k}_bait', (.16, .16, .1), (.7, .2, .13), mat('FP_Bait', 0xe8c040, 0, .5), g, .02)
        cyl(f'dk{k}_lamp', .05, .12, (x, side * (PY - .1), 2.18), glow('FP_DeckLamp', 0xffd890, 12), lamps, 10)
        # rod on its holder, three segments for bending, line and float
        rod = node(f'rod{k}', g, (.1, -.45, .62), (-.3, 0, rr.uniform(-.25, .25)))
        r1 = node(f'rod{k}_a', rod); stick(f'rod{k}_s1', (0, 0, 0), (0, -1.4, 0), .015, mat('FP_Rod', 0x1a1a1a, .3, .3, coat=.6), r1, 6)
        r2 = node(f'rod{k}_b', r1, (0, -1.4, 0)); stick(f'rod{k}_s2', (0, 0, 0), (0, -1.3, 0), .01, mat('FP_Rod', 0x1a1a1a, .3, .3, coat=.6), r2, 6)
        r3 = node(f'rod{k}_c', r2, (0, -1.3, 0)); stick(f'rod{k}_s3', (0, 0, 0), (0, -1.0, 0), .006, mat('FP_Rod', 0x1a1a1a, .3, .3, coat=.6), r3, 4)
        stick(f'rod{k}_holder', (.1, -.45, .62), (.1, -.5, .2), .02, M_satin(), g, 6)
        cyl(f'rod{k}_reel', .05, .05, (.0, -.1, -.04), M_satin(), r1, 12, rot=(0, PI / 2, 0))
        rods.append((k, g, r1, r2, r3))
    # floats on the water (world space), with glowing tips
    floats = []; tips = []
    bpy.context.view_layer.update()
    from mathutils import Vector
    for k, g, r1, r2, r3 in rods:
        x, side = seats[k]
        tw = rt.matrix_world.inverted() @ (r3.matrix_world @ Vector((0, -1.0, 0)))
        fl = node(f'float{k}', rt, (tw.x + rr.uniform(-.2, .2), tw.y - side * rr.uniform(.6, 1.0), WZ + .01))
        stick(f'float{k}_body', (0, 0, -.12), (0, 0, .1), .008, mat('FP_Float', 0xf04020, 0, .4), fl, 6)
        tips.append(cyl(f'float{k}_tip', .014, .09, (0, 0, .1), glow('FP_Tip', 0x60ff60, 60), fl, 8))
        floats.append(fl)
        stick(f'line{k}', tuple(tw), (fl.location.x, fl.location.y, WZ + .21), .0015, mat('FP_Line', 0xe8e8e8, 0, .3), rt, 3)
    # keep nets and parasol on the east bank
    for q in range(3):
        torus(f'keepnet{q}', .25, .012, (PX - .3 - q * .9 + .0, -PY + 1.2, WZ + .05), M_satin(), rt, 18, 6)
        cyl(f'keepnet{q}_mesh', .24, .5, (PX - .3 - q * .9, -PY + 1.2, WZ - .45), mat('FP_Net', 0x2a4a2a, 0, .7, alpha=.6), rt, 14)
    pz = node('parasol', rt, (PX + 1.6, 1.0, 0))
    stick('ps_pole', (0, 0, 0), (0, 0, 2.3), .025, M_satin(), pz, 8)
    lathe('ps_canopy', [(0, .55), (1.1, 0), (1.12, -.03), (0, .5)], (0, 0, 1.9), mat('FP_Parasol', 0xf0f0e8, 0, .6, double=True), pz, 12)
    plastic_chair('ps_chair', pz, (.5, .3, 0), PI / 2, 0xf0f0f0)
    # snack hut
    hut = node('hut', rt, (-PX - 2.2, 2.0, 0))
    hm = mat('FP_Hut', 0xe8e0cc, 0, .8, ntex='concrete_nrm.jpg', nstr=.6)
    for nm, a, b, op in (('hw_f', (-1.4, -1.5), (1.4, -1.5), []), ('hw_b', (1.4, 1.5), (-1.4, 1.5), []), ('hw_l', (-1.4, 1.5), (-1.4, -1.5), []), ('hw_r', (1.4, -1.5), (1.4, 1.5), [(1.2, 2.6, .9, 1.9)])):
        wall(nm, a, b, hut, op, z1=2.4, m=hm, t=.12)
    box('hut_roof', (3.2, 3.4, .1), (0, 0, 2.5), mat('FP_HutRoof', 0x2a5a9a, .3, .5), hut)
    box('hut_counter', (.4, 1.4, .08), (1.55, .4, .95), mat('FP_Counter', 0x8a6a40, 0, .5, tex='wood_pine_col.jpg'), hut)
    sign('fp_sign', ['KURO 낚시터'], 2.6, .5, (1.47, 0, 2.15), (40, 90, 160), (255, 255, 255), hut, rot=(0, 0, PI / 2), res=(1000, 190), emit=.6)
    sign('fp_price', ['이용 안내', '1일권 30,000 · 반일권 20,000', '떡밥 3,000 · 라면 4,000', '살림망 대여 무료'], .9, .9, (1.47, -.95, 1.4), (250, 248, 240), (30, 30, 40), hut, rot=(0, 0, PI / 2), res=(540, 540), fs=34, emit=0)
    for q in range(6): cyl(f'cup_ramen{q}', .05, .1, (1.55, .3 + q * .12, .99), mat(f'FP_Cup{q % 2}', (0xd83020, 0xf0f0f0)[q % 2], 0, .4), hut, 12)
    # lamp posts and net fence
    for k, (x, y) in enumerate(((-PX - .8, -PY - .8), (PX + .8, -PY - .8), (PX + .8, PY + .8), (-PX - .8, PY + .8))):
        stick(f'lp{k}', (x, y, 0), (x, y, 4.0), .06, mat('FP_Lamp', 0x3a3a3a, .5, .5), rt, 8)
        box(f'lp{k}_head', (.5, .2, .12), (x, y, 4.05), mat('FP_Lamp', 0x3a3a3a, .5, .5), rt)
        box(f'lp{k}_glow', (.44, .16, .02), (x, y, 3.98), glow('FP_PostLamp', 0xfff0d0, 25), lamps)
    for q in range(12):
        x = -10 + q * 1.8; stick(f'fence_post{q}', (x, -7.6, 0), (x, -7.6, 1.6), .03, M_satin(), rt, 6)
    box('fence_net', (19.8, .01, 1.5), (-.1, -7.6, .8), mat('FP_FenceNet', 0x3a6a3a, 0, .7, alpha=.35, double=True), rt)
    # ripples
    rip = []
    for q in range(3):
        rp = node(f'ripple{q}', rt, (floats[2].location.x, floats[2].location.y, WZ + .012))
        torus(f'ripple{q}_r', .1, .006, (0, 0, 0), mat('FP_Ripple', 0xc8d8d0, 0, .1, alpha=.5), rp, 32, 4)
        rip.append(rp)
    lamps.scale = OFF
    D_ = 4.0
    clip(lamps, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for t in tips:
        t.scale = OFF; clip(t, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    # bite on rod 2
    k, g, r1, r2, r3 = rods[2]; fl = floats[2]; z0 = fl.location.z
    clip(fl, 'bite', 'location', [(0, tuple(fl.location)), (.6, tuple(fl.location)), (.7, (fl.location.x, fl.location.y, z0 - .05)), (.8, tuple(fl.location)), (1.2, tuple(fl.location)),
                                  (1.4, (fl.location.x, fl.location.y, z0 - .14)), (1.6, (fl.location.x, fl.location.y + .2, z0 - .2)), (2.2, (fl.location.x, fl.location.y + .5, z0 - .1)), (3.0, (fl.location.x, fl.location.y + 1.2, z0)), (D_, (fl.location.x, fl.location.y + 1.6, z0))])
    for node_, amt in ((r1, -.05), (r2, -.25), (r3, -.4)):
        clip(node_, 'bite', 'rotation_euler', [(0, (0, 0, 0)), (1.6, (0, 0, 0)), (1.75, (amt, 0, 0)), (2.4, (amt * .8, 0, 0)), (3.2, (amt * .5, 0, 0)), (D_, (amt * .3, 0, 0))])
    clip(r1.parent, 'bite', 'rotation_euler', [(0, (-.3, 0, r1.parent.rotation_euler.z)), (1.5, (-.3, 0, r1.parent.rotation_euler.z)), (1.7, (-.85, 0, r1.parent.rotation_euler.z)), (D_, (-.9, 0, r1.parent.rotation_euler.z))])
    # cast on rod 6
    k, g, r1, r2, r3 = rods[6]; fl = floats[6]; rz = r1.parent.rotation_euler.z
    clip(r1.parent, 'cast', 'rotation_euler', [(0, (-.3, 0, rz)), (.4, (-.3, 0, rz)), (1.0, (-1.3, 0, rz)), (1.3, (-.1, 0, rz)), (1.6, (-.3, 0, rz)), (D_, (-.3, 0, rz))])
    clip(r3, 'cast', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (.35, 0, 0)), (1.3, (-.3, 0, 0)), (1.7, (0, 0, 0)), (D_, (0, 0, 0))])
    p0 = tuple(fl.location); pt = (p0[0], p0[1] - 2.0, p0[2])
    clip(fl, 'cast', 'location', [(0, pt), (1.25, pt), (1.6, ((pt[0] + p0[0]) / 2, (pt[1] + p0[1]) / 2, 2.5)), (2.0, (p0[0], p0[1], p0[2] + .3)), (2.15, p0), (D_, p0)])
    for q, rp in enumerate(rip):
        t0 = q * 1.1
        clip(rp, 'ripple', 'scale', [(0, OFF), (t0, OFF), (t0 + .02, (.5, .5, 1)), (t0 + 2.0, (9, 9, 1)), (t0 + 2.05, OFF), (D_, OFF2)])
        rp.scale = OFF
    return rt

def conveyor_pos(u, cx, cy, a, b):
    """point on a stadium loop (straights along x) at fraction u"""
    L = 2 * a * 2 + 2 * PI * b; s = (u % 1.0) * L
    if s < 2 * a: return (cx - a + s, cy - b, PI / 2)
    s -= 2 * a
    if s < PI * b: t = s / b; return (cx + a + b * math.sin(t), cy - b * math.cos(t), PI / 2 + t)
    s -= PI * b
    if s < 2 * a: return (cx + a - s, cy + b, -PI / 2)
    s -= 2 * a; t = s / b; return (cx - a - b * math.sin(t), cy + b * math.cos(t), -PI / 2 + t)

def drycleaner(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.8
    uv_box(box('floor', (7, 5, .04), (0, 0, -.02), mat('DC_Floor', 0xffffff, 0, .4, tex=_tex('dc_floor.jpg', (512, 512), tile_tex((206, 196, 180), (170, 160, 146), 4)), coat=.3), rt), 1.2)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('DC_Ceil', 0xf0f0ec, 0, .9), rt)
    wm = mat('DC_Wall', 0xe8ecee, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.6, 4.4, .8, 2.4), (4.9, 6.1, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('front_glass', (3.8, .02, 1.6), (-.9, Y0, 1.6), mat('DC_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    sign('dc_window', ['KURO 세탁 · 수선', '드라이클리닝 · 운동화 · 이불 · 수선'], 3.2, .36, (-.9, Y0 - .07, 2.6), (30, 90, 160), (255, 255, 255), rt, res=(1300, 200), emit=.6)
    # counter
    box('counter', (3.0, .6, 1.0), (-.6, -1.2, .5), mat('DC_Counter', 0xf4f4f0, 0, .4), rt)
    box('counter_top', (3.1, .7, .04), (-.6, -1.2, 1.02), mat('DC_Top', 0x8a6a40, 0, .5, tex='wood_oak_col.jpg', coat=.3), rt)
    rbox('ticket_book', (.15, .22, .03), (-.2, -1.2, 1.055), mat('DC_Ticket', 0xf0d860, 0, .7), rt, .005)
    rbox('cash_tray', (.3, .2, .03), (.4, -1.25, 1.055), mat('DC_Tray', 0x3a3a3a, .3, .5), rt, .01)
    rbox('bell', (.08, .08, .05), (-1.6, -1.35, 1.065), mat('DC_Bell', 0xd8b048, .9, .25), rt, .03)
    for q in range(3): rbox(f'parcel{q}', (.4, .3, .15), (-1.4 + q * .45, -1.0, 1.12), mat(f'DC_Bag{q}', (0x3a70c0, 0xf0f0f0, 0x3a70c0)[q], 0, .3, coat=.4), rt, .03)
    # conveyor loop on the ceiling, back half of the shop
    cx, cy, a, b = .3, 1.25, 2.2, .55
    pts = [conveyor_pos(i / 80, cx, cy, a, b) for i in range(81)]
    for i in range(80): stick(f'rail{i}', (pts[i][0], pts[i][1], 2.3), (pts[i + 1][0], pts[i + 1][1], 2.3), .02, M_satin(), rt, 6)
    for q in range(4):
        p = conveyor_pos(q / 4 + .12, cx, cy, a, b); stick(f'rail_hang{q}', (p[0], p[1], 2.3), (p[0], p[1], H), .015, M_satin(), rt, 6)
    hangers = []; N = 22; rr = random.Random(4)
    for i in range(N):
        u0 = i / N; x, y, ang = conveyor_pos(u0, cx, cy, a, b)
        hg = node(f'hanger{i}', rt, (x, y, 2.28), (0, 0, ang))
        torus(f'hg{i}_hook', .03, .004, (0, 0, -.03), M_satin(), hg, 12, 4, rot=(0, PI / 2, 0))
        stick(f'hg{i}_bar', (0, -.2, -.1), (0, .2, -.1), .005, M_satin(), hg, 4)
        c = rr.choice((0x1a1a24, 0x3a4a6a, 0xe8e4dc, 0x6a2a2a, 0x2a4a3a, 0xc8b8a0, 0x101010))
        ln = rr.uniform(.7, 1.15)
        cm_ = mat(f'DC_Cloth{c:06x}', c, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.5)
        rbox(f'hg{i}_shoulder', (.12, .44, .14), (0, 0, -.18), cm_, hg, .05)
        rbox(f'hg{i}_cloth', (.09, .36, ln), (0, 0, -.2 - ln / 2), cm_, hg, .035)
        for sx in (-1, 1): rbox(f'hg{i}_sleeve{sx}', (.07, .07, ln * .7), (0, sx * .2, -.2 - ln * .35), cm_, hg, .03, rot=(sx * .08, 0, 0))
        rbox(f'hg{i}_cover', (.15, .5, ln + .12), (0, 0, -.15 - ln / 2), mat('DC_Cover', 0xf4f8fa, 0, .05, alpha=.12, double=True), hg, .04)
        box(f'hg{i}_tag', (.005, .05, .03), (.06, .2, -.15), mat('DC_Tag', 0xf0d860, 0, .7), hg)
        hangers.append((hg, u0))
    # steam press on the right
    pr = node('steam_press', rt, (2.7, -.9, 0))
    box('pr_base', (.9, .7, .85), (0, 0, .425), mat('DC_Press', 0xa8b0b8, .5, .4), pr)
    rbox('pr_buck', (.8, .4, .08), (0, -.05, .9), mat('DC_Pad', 0x3a6ac8, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.5), pr, .04)
    head = node('pr_head', pr, (0, .25, 1.25), (-.9, 0, 0))
    rbox('pr_head_p', (.8, .45, .08), (0, -.27, -.05), mat('DC_PressHead', 0xc8ccd0, .7, .3), head, .04)
    stick('pr_arm', (0, .25, .9), (0, .25, 1.25), .04, mat('DC_Press', 0xa8b0b8, .5, .4), pr, 8)
    stick('pr_handle', (-.35, -.5, -.02), (.35, -.5, -.02), .015, M_blackmatte(), head, 6)
    stm = node('steam', pr, (0, -.1, 1.0)); puffs = []
    for q in range(12):
        p_ = node(f'steam{q}', stm, (rr.uniform(-.3, .3), rr.uniform(-.15, .15), 0)); sphere(f'steam{q}_s', .05, (0, 0, 0), mat('DC_Steam', 0xf4f8fa, 0, 1, alpha=.15), p_, 10, 6); puffs.append(p_)
    # ironing board with an iron
    ib = node('ironing', rt, (-2.6, -.3, 0))
    rbox('ib_board', (.4, 1.3, .03), (0, 0, .88), mat('DC_IBoard', 0xd8d0c0, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6), ib, .1)
    for sx in (-1, 1): stick(f'ib_leg{sx}', (sx * .15, -.4, .87), (-sx * .15, .4, 0), .012, M_satin(), ib, 6)
    iron = node('iron', ib, (0, -.2, .9))
    ib_ = lathe('iron_base', [(0, 0), (.08, 0), (.085, .025), (0, .03)], (0, 0, 0), mat('DC_Sole', 0xd8dcde, .9, .2), iron, 3)
    ib_.scale = (1, 1.8, 1)
    rbox('iron_body', (.1, .2, .07), (0, .02, .06), mat('DC_IronB', 0x3a70c0, 0, .35, coat=.5), iron, .03)
    stick('iron_handle', (0, -.06, .12), (0, .1, .12), .015, M_blackmatte(), iron, 6)
    rbox('shirt_on_board', (.36, .6, .01), (0, .25, .9), mat('DC_Shirt', 0xf4f6f8, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.4), ib, .02)
    # sewing machine on a small table in the corner
    box('sew_table', (.9, .55, .75), (-2.9, -1.9, .375), mat('DC_SewT', 0x8a6a40, 0, .5, tex='wood_oak_col.jpg'), rt)
    sm = node('sewing', rt, (-2.9, -1.9, .75))
    rbox('sm_base', (.45, .2, .08), (0, 0, .04), mat('DC_SewM', 0xf0ece4, 0, .35, coat=.4), sm, .02)
    rbox('sm_col', (.1, .16, .26), (.18, 0, .21), mat('DC_SewM', 0xf0ece4, 0, .35, coat=.4), sm, .02)
    rbox('sm_arm', (.42, .14, .1), (0, 0, .32), mat('DC_SewM', 0xf0ece4, 0, .35, coat=.4), sm, .03)
    stick('sm_needle', (-.17, 0, .27), (-.17, 0, .1), .004, M_chrome(), sm, 4)
    cyl('sm_spool', .02, .05, (.1, 0, .37), mat('DC_Spool', 0xd83a5a, 0, .5), sm, 10)
    # shelves of folded bedding on the left wall
    for q in range(3): box(f'shelf{q}', (.45, 1.6, .03), (X0 + .26, .7, .6 + q * .6), M_walnut(), rt)
    for q in range(9):
        c = (0xe8e0d0, 0x9ab8d8, 0xf0c8c8)[q % 3]
        rbox(f'quilt{q}', (.38, .45, .2), (X0 + .26, .2 + (q % 3) * .5, .72 + (q // 3) * .6), mat(f'DC_Quilt{q % 3}', c, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.6), rt, .05)
    sign('dc_board', ['수선 맡기신 옷', '찾아가실 날짜를 꼭 확인하세요'], 1.4, .5, (1.6, Y1 - .07, 1.9), (250, 248, 240), (30, 60, 120), rt, res=(900, 320), emit=0)
    for q in range(10): box(f'tagslip{q}', (.08, .005, .1), (1.05 + (q % 5) * .25, Y1 - .065, 1.45 - (q // 5) * .16), mat('DC_Slip', 0xf0d860, 0, .7), rt)
    lights = node('lights', rt)
    for x in (-2.2, 0, 2.2):
        for y in (-1.2, 1.2): box(f'cl{x}{y}', (1.2, .25, .03), (x, y, H - .03), glow('DC_Panel', 0xf8fcff, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for hg, u0 in hangers:
        lk, rk = [], []
        prev = None
        for i in range(21):
            t = i * D_ / 20; x, y, ang = conveyor_pos(u0 + .18 * t / D_, cx, cy, a, b)
            if prev is not None:
                while ang - prev > PI: ang -= 2 * PI
                while ang - prev < -PI: ang += 2 * PI
            prev = ang
            lk.append((t, (x, y, 2.28))); rk.append((t, (0, 0, ang)))
        clip(hg, 'conveyor', 'location', lk, linear=True); clip(hg, 'conveyor', 'rotation_euler', rk, linear=True)
    clip(head, 'press', 'rotation_euler', [(0, (-.9, 0, 0)), (.6, (-.9, 0, 0)), (1.1, (0, 0, 0)), (2.6, (0, 0, 0)), (3.2, (-.9, 0, 0)), (D_, (-.9, 0, 0))])
    for p_ in puffs:
        t0 = 1.2 + rr.random() * .4
        clip(p_, 'press', 'scale', [(0, OFF), (t0, OFF), (t0 + .2, (1, 1, 1)), (t0 + 1.5, (1.8, 1.8, 2.2)), (t0 + 1.6, OFF), (D_, OFF2)])
        clip(p_, 'press', 'location', [(0, tuple(p_.location)), (t0, tuple(p_.location)), (t0 + 1.6, (p_.location.x, p_.location.y, .9)), (D_, (p_.location.x, p_.location.y, .9))])
        p_.scale = OFF
    clip(iron, 'iron', 'location', [(0, (0, -.2, .9)), (1.0, (0, .35, .91)), (2.0, (0, -.2, .9)), (3.0, (0, .35, .91)), (D_, (0, -.2, .9))])
    return rt

for f in (fishing_pond, drycleaner): f.keep_origin = True
ASSETS = {'ka_set_fishing_pond': fishing_pond, 'ka_set_drycleaner': drycleaner}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
