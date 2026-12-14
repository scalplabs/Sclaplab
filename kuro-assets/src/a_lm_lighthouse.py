"""Landmark 2: striped lighthouse on a rocky islet (real scale, ~38 m tall), walk-in.
Outside: boulder islet, octagonal stone base with steps, red/white tapered tower with spiral of windows, watch room with portholes,
corbelled gallery with railing, glazed lantern with bronze astragals, Fresnel lens, red cap, wind vane; wooden jetty with lamps and a rowboat.
Inside: stone-floored keeper's room (desk, stove, shelf, barrels, rope, life ring, chart), 96-step spiral stair round a central newel
climbing to the watch room (telescope, oil cans) under the lantern.
Clips: 'beam' (lens + light beams turn, 8 s loop), 'illuminate' (windows, lamps and lens light up), 'open' (door), 'flythrough' (16 s:
jetty -> door -> looks up the spiral stair), props: 'bob' (rowboat), 'scan' (telescope), 'flicker' (oil lamp), 'spin' (vane).
Props also exported alone: ka_keeper_desk, ka_ship_in_bottle, ka_life_ring, ka_coiled_rope, ka_oil_barrel, ka_brass_telescope,
ka_harbor_rowboat, ka_cast_iron_stove.  run: python3 a_lm_lighthouse.py [name ...]"""
from lm_common import *

WHITE = lambda: mat('LhWhite', 0xf2f0ea, 0, .45, coat=.2)
RED = lambda: mat('LhRed', 0xb3262b, 0, .4, coat=.3)
BLACK = lambda: mat('LhBlack', 0x1c1e22, .6, .35)
WOODW = lambda: mat('JettyWood', 0x6b4a30, 0, .8)
OAK = lambda: mat('KeeperOak', 0x5a3a22, 0, .45, coat=.4)
LENS = lambda: mat('FresnelGlass', 0xdff6ff, 0, .02, transm=1, ior=1.5, alpha=.5, coat=1)
LANTERN_GLASS = lambda: mat('LanternGlass', 0xeaf6ff, 0, .02, transm=1, ior=1.45, alpha=.15, coat=1)
BRASS = lambda: mat('MuseumBrass', 0xb8903a, 1, .28)
IRON = lambda: mat('CastIron', 0x232326, .7, .5)

# ------------------------------------------------------------------ props
def keeper_desk(rt):
    box('kd_top', (1.4, .7, .05), (0, 0, .76), OAK(), rt, bev=.01)
    for sx in (-1, 1):
        box(f'kd_side{sx}', (.05, .66, .74), (sx * .66, 0, .37), OAK(), rt)
        box(f'kd_drawer{sx}', (.5, .02, .16), (sx * .3, -.36, .65), OAK(), rt, bev=.005)
        sphere(f'kd_knob{sx}', .015, (sx * .3, -.375, .65), BRASS(), rt, 8, 6)
    box('kd_back', (1.3, .03, .5), (0, .32, .45), OAK(), rt)
    book = node('kd_logbook', rt, (-.25, -.05, .785))
    box('kd_book_l', (.24, .32, .02), (-.12, 0, 0), mat('Leather', 0x2a1a14, 0, .35, coat=.5), book).rotation_euler = (0, .06, 0)
    box('kd_book_r', (.24, .32, .02), (.12, 0, 0), mat('Leather', 0x2a1a14, 0, .35, coat=.5), book).rotation_euler = (0, -.06, 0)
    box('kd_pages', (.46, .3, .012), (0, 0, .014), mat('Paper', 0xf3ead2, 0, .8), book)
    stick('kd_pen', (.05, -.1, .8), (.2, .05, .81), .005, mat('Ink', 0x101010, 0, .4), rt, 6)
    lamp = node('kd_oil_lamp', rt, (.45, .1, .785))
    lathe('kd_lamp_base', [(.08, 0), (.09, .02), (.06, .06), (.07, .1), (.03, .13), (0, .13)], (0, 0, 0), BRASS(), lamp, 24)
    lathe('kd_chimney', [(.035, .13), (.06, .2), (.045, .3), (.035, .36), (0.0, .36)], (0, 0, 0), mat('ChimneyGlass', 0xffffff, 0, .02, transm=1, alpha=.2, ior=1.5), lamp, 20, close_top=False)
    fl = node('kd_flame', lamp, (0, 0, .2))
    sphere('kd_flame_s', .018, (0, 0, 0), M_glow('CandleFlame', 0xffd28a, 8), fl, 8, 6, (1, 1, 2))
    clip(fl, 'flicker', 'scale', cyck(.9, [(1, 1, 1), (.85, .85, 1.15), (1.05, 1.05, .9)]))
    ch = node('kd_chair', rt, (0, -.6, 0))
    box('kd_seat', (.45, .45, .05), (0, 0, .46), OAK(), ch, bev=.01)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'kd_cleg{sx}{sy}', .02, .46, (sx * .19, sy * .19, 0), OAK(), ch, 8)
        stick(f'kd_cpost{sx}', (sx * .19, -.2, .46), (sx * .19, -.23, .98), .022, OAK(), ch, 8)
    for k in range(3): box(f'kd_slat{k}', (.38, .02, .05), (0, -.22, .62 + k * .13), OAK(), ch)
    rest(0)
keeper_desk.keep_origin = True

def ship_in_bottle(rt):
    box('sb_stand', (.32, .1, .02), (0, 0, .01), OAK(), rt)
    for s in (-1, 1): box(f'sb_cradle{s}', (.02, .1, .05), (s * .09, 0, .035), OAK(), rt)
    bt = node('sb_bottle', rt, (-.17, 0, .1), (0, math.pi / 2, 0))
    lathe('sb_glass', [(.0, 0), (.055, .0), (.06, .03), (.06, .24), (.04, .28), (.018, .31), (.018, .36), (0, .36)], (0, 0, 0), mat('BottleGlass', 0xd8f0e0, 0, .02, transm=1, alpha=.25, ior=1.5), bt, 24)
    cyl('sb_cork', .02, .04, (0, 0, .35), mat('Cork', 0xa07848, 0, .8), bt, 10)
    sh = node('sb_ship', rt, (0, 0, .085))
    hull = extrude_shape('sb_hull', [(-.1, 0), (.11, 0), (.13, .03), (-.12, .03)], .03, mat('HullBrown', 0x5a3420, 0, .6), sh)
    for i, x in enumerate((-.05, .03)):
        stick(f'sb_mast{i}', (x, 0, .03), (x, 0, .13), .002, OAK(), sh, 4)
        box(f'sb_sail{i}', (.05, .002, .06), (x, 0, .09), mat('Sailcloth', 0xf4efe0, 0, .8, double=True), sh)
    rest(0)
ship_in_bottle.keep_origin = True

def life_ring(rt):
    g = node('lr_ring', rt, (0, 0, 0), (math.pi / 2, 0, 0))
    for k in range(4):
        torus(f'lr_seg{k}', .32, .075, (0, 0, 0), RED() if k % 2 == 0 else WHITE(), g, 24, 12, arc=math.pi / 2, a0=k * math.pi / 2)
    torus('lr_rope', .33, .012, (0, 0, 0), mat('Rope', 0xd8c49a, 0, .9), g, 48, 6)
    rest(0)
life_ring.keep_origin = True

def coiled_rope(rt):
    rp = mat('Rope', 0xd8c49a, 0, .9)
    pts = []
    for i in range(160):
        a = i * .35; layer = i // 18
        r = .28 - layer * .02; pts.append((math.cos(a) * r, math.sin(a) * r, .03 + layer * .045))
    tube('cr_coil', pts, .028, rp, rt, 8)
    tube('cr_tail', [pts[-1], (.1, .2, .4), (.3, .3, .3), (.5, .2, .03)], .028, rp, rt, 8)
    rest(0)
coiled_rope.keep_origin = True

def oil_barrel(rt):
    lathe('ob_body', [(.26, 0), (.3, .2), (.32, .42), (.3, .65), (.26, .85), (0, .85)], (0, 0, 0), OAK(), rt, 24)
    for z in (.08, .3, .55, .77): torus(f'ob_hoop{z}', .3 if .2 < z < .7 else .275, .012, (0, 0, z), IRON(), rt, 32, 6)
    cyl('ob_bung', .03, .02, (.12, 0, .85), IRON(), rt, 10)
    rest(0)
oil_barrel.keep_origin = True

def brass_telescope(rt):
    for k in range(3):
        a = k * 2 * math.pi / 3
        stick(f'bt_leg{k}', (math.cos(a) * .45, math.sin(a) * .45, 0), (0, 0, 1.15), .02, OAK(), rt, 8)
    cyl('bt_head', .05, .08, (0, 0, 1.12), BRASS(), rt, 12)
    sc = node('bt_scope', rt, (0, 0, 1.22))
    lathe('bt_tube', [(.0, -.55), (.04, -.55), (.04, -.2), (.05, -.2), (.05, .15), (.065, .15), (.065, .5), (.075, .55), (0, .55)], (0, 0, 0), BRASS(), sc, 24).rotation_euler = (math.pi / 2, 0, 0)
    for z in (-.2, .15): torus(f'bt_ring{z}', .066 if z > 0 else .051, .008, (0, z, 0), mat('BrassDark', 0x7a5a20, 1, .35), sc, 24, 6, rot=(math.pi / 2, 0, 0))
    clip(sc, 'scan', 'rotation_euler', cyck(8, [(.04, 0, 0), (.08, 0, .6), (.02, 0, 0), (.06, 0, -.6)]))
    rest(0)
brass_telescope.keep_origin = True

def rowboat(rt):
    b = node('rb_boat', rt)
    prof = [(-2.0, .55), (-1.9, .2), (-1.4, .02), (0, 0), (1.4, .05), (1.95, .3), (2.1, .7)]
    pts_l, pts_r = [], []
    import bmesh
    bm = bmesh.new(); ribs = []
    for i in range(13):
        x = -2.0 + 4.1 * i / 12; u = i / 12
        w = .75 * math.sin(math.pi * min(.98, .08 + u * .9)) ** .7
        zb = .05 + .35 * (abs(u - .45) ** 2) * 2.4
        ring = [bm.verts.new((x, -w, .7)), bm.verts.new((x, -w * .9, zb + .25)), bm.verts.new((x, -w * .4, zb)), bm.verts.new((x, 0, zb - .05)),
                bm.verts.new((x, w * .4, zb)), bm.verts.new((x, w * .9, zb + .25)), bm.verts.new((x, w, .7))]
        ribs.append(ring)
    for i in range(12):
        A, B = ribs[i], ribs[i + 1]
        for k in range(6): bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    o = from_bm('rb_hull', bm, mat('BoatTeal', 0x1f6f74, 0, .5, coat=.3, double=True), b); shade(o, True, 40)
    for i, x in enumerate((-.9, .3)): box(f'rb_thwart{i}', (.22, 1.3, .05), (x, 0, .5), WOODW(), b)
    for s in (-1, 1):
        tube(f'rb_gunwale{s}', [(-2.0 + 4.1 * i / 12, s * .75 * math.sin(math.pi * min(.98, .08 + i / 12 * .9)) ** .7, .72) for i in range(13)], .035, WOODW(), b, 6)
        stick(f'rb_oar{s}', (-.3, s * .7, .74), (-.6, s * 2.3, .25), .025, WOODW(), b, 8)
        box(f'rb_blade{s}', (.18, .5, .02), (-.62, s * 2.35, .24), WOODW(), b).rotation_euler = (s * .35, 0, -.2 * s)
    clip(b, 'bob', 'location', cyck(4, [(0, 0, 0), (0, 0, .06), (0, 0, -.02)]))
    clip(b, 'bob', 'rotation_euler', cyck(4, [(.03, 0, 0), (-.02, .015, 0), (0, -.01, 0)]))
    rest(0)
rowboat.keep_origin = True

def cast_iron_stove(rt):
    box('cs_body', (.6, .5, .55), (0, 0, .45), IRON(), rt, bev=.03)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'cs_leg{sx}{sy}', .03, .17, (sx * .25, sy * .2, 0), IRON(), rt, 8, r2=.04)
    box('cs_top', (.66, .56, .04), (0, 0, .74), IRON(), rt, bev=.01)
    for k in (-1, 1): torus(f'cs_hob{k}', .1, .012, (k * .15, 0, .765), IRON(), rt, 24, 6)
    dr = node('cs_door', rt, (-.18, -.255, .3))
    box('cs_door_s', (.36, .02, .28), (.18, 0, .14), IRON(), dr, bev=.01)
    for k in range(4): box(f'cs_vent{k}', (.25, .022, .02), (.18, -.002, .06 + k * .06), mat('IronDark', 0x111112, .6, .6), dr)
    gl = node('cs_fire', rt, (0, -.24, .42))
    box('cs_fire_s', (.3, .01, .2), (0, 0, 0), M_glow('StoveFire', 0xff7a2a, 6), gl)
    clip(gl, 'flicker', 'scale', cyck(1.2, [(1, 1, 1), (.9, 1, .85), (1.05, 1, 1.05)]))
    cyl('cs_pipe', .07, 2.2, (0, .1, .76), IRON(), rt, 16)
    kt = node('cs_kettle', rt, (.15, 0, .77))
    lathe('cs_kettle_s', [(.07, 0), (.1, .04), (.1, .1), (.05, .15), (.02, .16), (0, .17)], (0, 0, 0), mat('Enamel', 0x2a5a8a, 0, .3, coat=.6), kt, 20)
    tube('cs_kettle_spout', [(.08, 0, .07), (.15, 0, .12), (.18, 0, .16)], .012, mat('Enamel', 0x2a5a8a, 0, .3, coat=.6), kt, 6)
    rest(0)
cast_iron_stove.keep_origin = True

# ------------------------------------------------------------------ the lighthouse
Z0, ZT = 2.0, 28.0          # tower floor / top of the shaft
def r_out(z): return 4.2 - 1.6 * (z - Z0) / (ZT - Z0)
WT = .45
def r_in(z): return r_out(z) - WT

def lighthouse(rt):
    random.seed(11)
    # islet & base
    rocks('lh_rock', rt, 70, .9, 2.6, 6.0, 12.5, 0, 3, skip=lambda a: abs(a + math.pi / 2) < .32)
    rocks('lh_pebble', rt, 60, .25, .7, 9.0, 14.0, 0, 5, mat('RockWet', 0x3e3b38, 0, .55, coat=.4))
    cyl('lh_base', 6.4, Z0 - .2, (0, 0, 0), mat('BaseStone', 0xa59a88, 0, .85), rt, 8, bev=.05).rotation_euler = (0, 0, math.pi / 8)
    cyl('lh_base_cap', 6.7, .2, (0, 0, Z0 - .2), mat('BaseCap', 0xc9bfae, 0, .7), rt, 8).rotation_euler = (0, 0, math.pi / 8)
    for k in range(8):
        box(f'lh_step{k}', (2.6, .4, (Z0 - .2) / 8), (0, -6.2 - (7 - k) * .4, (k + .5) * (Z0 - .2) / 8), mat('BaseCap', 0xc9bfae, 0, .7), rt)
    for s in (-1, 1):
        for k in range(6): stick(f'lh_rail_post{s}{k}', (s * 1.3, -6.3 - k * .55, Z0 - .2 - k * .3), (s * 1.3, -6.3 - k * .55, Z0 + .8 - k * .3), .035, BLACK(), rt, 8)
        stick(f'lh_rail{s}', (s * 1.3, -6.3, Z0 + .8), (s * 1.3, -9.05, Z0 - .7), .03, BLACK(), rt, 8)
    # tower shell with door opening (front, -y)
    DA = -math.pi / 2; gap = .95 / r_out(Z0)
    DZ = Z0 + 2.6
    tapered_shell('lh_tower0', rt, r_in(Z0), r_out(Z0), r_in(DZ), r_out(DZ), Z0, DZ, WHITE(), DA + gap, DA + 2 * math.pi - gap, 96)
    zs = [DZ, 6.2, 10.0, 13.8, 17.6, 21.4, 25.2, ZT]
    for i in range(len(zs) - 1):
        z0, z1 = zs[i], zs[i + 1]
        tapered_shell(f'lh_tower{i + 1}', rt, r_in(z0), r_out(z0), r_in(z1), r_out(z1), z0, z1, RED() if i % 2 == 0 else WHITE(), n=96)
    PLASTER = mat('LhPlaster', 0xeee8dc, 0, .7)
    tapered_shell('lh_lining0', rt, r_in(Z0) - .03, r_in(Z0) - .01, r_in(DZ) - .03, r_in(DZ) - .01, Z0, DZ, PLASTER, DA + gap, DA + 2 * math.pi - gap, 96)
    tapered_shell('lh_lining1', rt, r_in(DZ) - .03, r_in(DZ) - .01, r_in(ZT) - .03, r_in(ZT) - .01, DZ, ZT, PLASTER, n=96)
    # door surround + door
    for s in (-1, 1):
        a = DA + s * gap
        box(f'lh_jamb{s}', (.25, WT + .2, DZ - Z0), (math.cos(a) * (r_out(Z0) - WT / 2), math.sin(a) * (r_out(Z0) - WT / 2), (Z0 + DZ) / 2), STONE(), rt, rot=(0, 0, a + math.pi / 2))
    box('lh_lintel', (2.4, .7, .4), (0, -r_out(DZ) + .2, DZ + .2), STONE(), rt, bev=.04)
    box('lh_door_hood', (2.6, .9, .12), (0, -r_out(DZ) - .1, DZ + .45), BLACK(), rt)
    text('lh_sign', 'KURO POINT', .28, (0, -r_out(DZ) - .2, DZ + .7), BLACK(), rt, .02)
    door = node('lh_door', rt, (.88, -r_out(Z0) + .25, Z0))
    box('lh_door_s', (1.76, .08, 2.55), (-.88, 0, 1.28), mat('DoorGreen', 0x1f4a3a, 0, .5, coat=.4), door, bev=.02)
    for k in range(3): box(f'lh_door_plank{k}', (.02, .1, 2.4), (-.3 - k * .55, -.01, 1.28), mat('DoorGreenDark', 0x163428, 0, .5), door)
    sphere('lh_door_knob', .05, (-1.6, -.08, 1.1), BRASS(), door, 10, 6)
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (2.0, (0, 0, 1.6)), (3, (0, 0, 1.6))])
    # windows spiralling up (outside frame + inside glow)
    for k in range(7):
        z = 5.0 + k * 3.2; a = DA + math.pi * .65 * (k + 1)
        ro, ri = r_out(z), r_in(z)
        wo = node(f'lh_win{k}', rt, (math.cos(a) * ro, math.sin(a) * ro, z), (0, 0, a + math.pi / 2))
        box(f'lh_win_frame{k}', (.9, .14, 1.5), (0, -.04, 0), BLACK(), wo, bev=.03)
        box(f'lh_win_glass{k}', (.7, .05, 1.25), (0, -.12, 0), GLASS(), wo)
        box(f'lh_win_sill{k}', (1.1, .3, .1), (0, -.15, -.8), STONE(), wo)
        g = glow_on(node(f'lh_win_glow{k}', wo, (0, -.155, 0)), .3 + k * .1)
        box(f'lh_win_glow_s{k}', (.66, .01, 1.2), (0, 0, 0), WARM(), g)
        wi = node(f'lh_wini{k}', rt, (math.cos(a) * ri, math.sin(a) * ri, z), (0, 0, a - math.pi / 2))
        box(f'lh_wini_frame{k}', (.95, .12, 1.55), (0, 0, 0), WHITE(), wi, bev=.03)
        g2 = glow_on(node(f'lh_wini_glow{k}', wi, (0, -.07, 0)), .3 + k * .1)
        box(f'lh_wini_glow_s{k}', (.7, .01, 1.25), (0, 0, 0), M_glow('HeroDaylight', 0xe4eeff, 3.5), g2)
    # interior: floor, newel, spiral stair, rail
    cyl('lh_floor', r_in(Z0) + .02, .08, (0, 0, Z0), mat('Flagstone', 0x8a8070, 0, .8), rt, 64)
    for k in range(10):
        box(f'lh_flag_joint{k}', (.02, 2 * r_in(Z0), .005), (-3.2 + k * .72, 0, Z0 + .081), mat('FlagJoint', 0x5a5248, 0, .9), rt)
    cyl('lh_newel', .32, ZT - Z0, (0, 0, Z0 + .08), WHITE(), rt, 24)
    NS = 96; A0 = 0.0; dA = 2 * math.pi / 16; rise = (ZT - .3 - Z0) / NS
    rail = []
    for k in range(NS):
        z0 = Z0 + .08 + k * rise; a0 = A0 + k * dA
        ro = r_in(z0) - .06
        arc_slab(f'lh_stair{k}', 0, 0, .32, ro, a0, a0 + dA * 1.02, z0 + rise - .12, z0 + rise, mat('StairIron', 0x5a6670, .5, .45), rt, 4)
        if k % 2 == 0:
            ar = a0 + dA * .5; rr = ro - .12
            stick(f'lh_baluster{k}', (math.cos(ar) * rr, math.sin(ar) * rr, z0 + rise), (math.cos(ar) * rr, math.sin(ar) * rr, z0 + rise + .95), .015, BLACK(), rt, 6)
            rail.append((math.cos(ar) * rr, math.sin(ar) * rr, z0 + rise + .95))
    tube('lh_handrail', rail, .03, BRASS(), rt, 8)
    # keeper's room furniture (under the upper turns of the stair)
    def at(adeg, rr, z=Z0 + .08): a = math.radians(adeg); return (math.cos(a) * rr, math.sin(a) * rr, z)
    place(keeper_desk, rt, 'lh_desk', at(215, 2.95), math.radians(215) + math.pi / 2)
    place(cast_iron_stove, rt, 'lh_stove', at(318, 3.1), math.radians(318) + math.pi / 2)
    place(oil_barrel, rt, 'lh_barrel0', at(300, 3.3))
    place(oil_barrel, rt, 'lh_barrel1', at(292, 3.25))
    place(coiled_rope, rt, 'lh_rope', at(240, 3.0))
    shelf = node('lh_shelf', rt, at(178, 3.4, Z0 + 1.6), (0, 0, math.radians(178) + math.pi / 2))
    box('lh_shelf_board', (1.2, .3, .04), (0, 0, 0), OAK(), shelf)
    box('lh_shelf_board2', (1.2, .3, .04), (0, 0, .45), OAK(), shelf)
    place(ship_in_bottle, shelf, 'lh_bottle', (-.25, 0, .02))
    for k in range(5): box(f'lh_book{k}', (.05, .2, .26 + .02 * (k % 2)), (.15 + k * .06, 0, .15), mat(f'Book{k % 3}', [0x6a1a1a, 0x1a3a6a, 0x2a5a2a][k % 3], 0, .6), shelf)
    lr = place(life_ring, rt, 'lh_lifering', at(255, r_in(Z0 + 1.8) - .1, Z0 + 1.8), math.radians(255) + math.pi / 2)
    chart = node('lh_chart', rt, at(196, r_in(Z0 + 1.7) - .04, Z0 + 1.7), (0, 0, math.radians(196) - math.pi / 2))
    box('lh_chart_s', (1.0, .01, .7), (0, -.01, 0), mat('ChartPaper', 0xe8d8b0, 0, .8), chart)
    for k in range(6): box(f'lh_chart_line{k}', (.8 - k * .1, .005, .01), (0, -.017, -.25 + k * .1), mat('ChartInk', 0x3a6a8a, 0, .6), chart).rotation_euler = (0, .3 * math.sin(k), 0)
    hang = node('lh_hang_lamp', rt, (1.6, 1.0, Z0 + 2.9))
    cyl('lh_hl_cap', .12, .06, (0, 0, .25), BRASS(), hang, 16)
    hg = glow_on(node('lh_hl_glow', hang, (0, 0, .12)), .2)
    sphere('lh_hl_glow_s', .1, (0, 0, 0), M_glow('LanternFlame', 0xffcf8a, 7), hg, 12, 8)
    # watch room
    WZ = ZT
    annulus('lh_watch_wall', rt, 2.35, 2.75, WZ, WZ + 2.6, WHITE(), 64)
    cyl('lh_watch_floor', 2.4, .1, (0, 0, WZ - .1), OAK(), rt, 48)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        po = node(f'lh_port{k}', rt, (math.cos(a) * 2.76, math.sin(a) * 2.76, WZ + 1.5), (0, 0, a + math.pi / 2))
        torus(f'lh_port_ring{k}', .38, .07, (0, 0, 0), BRASS(), po, 24, 8, rot=(math.pi / 2, 0, 0))
        g = glow_on(node(f'lh_port_glow{k}', po, (0, .02, 0)), 1.2)
        cyl(f'lh_port_glow_s{k}', .33, .02, (0, 0, 0), WARM(), g, 24, rot=(math.pi / 2, 0, 0))
    place(brass_telescope, rt, 'lh_telescope', (1.1, -.9, WZ), math.radians(-40))
    for k in range(3): place(oil_barrel, rt, f'lh_oilcan{k}', (-1.5 + k * .35, 1.2, WZ), 0, .45)
    cyl('lh_watch_ceiling', 2.36, .04, (0, 0, WZ + 2.55), mat('LhPlaster', 0xeee8dc, 0, .7), rt, 48)
    wl = glow_on(node('lh_watch_lamp', rt, (0, 0, WZ + 2.3)), 1.0)
    sphere('lh_watch_lamp_s', .16, (0, 0, 0), M_glow('LanternFlame', 0xffcf8a, 7), wl, 12, 8)
    for s in (-1, 1): stick(f'lh_ladder_rail{s}', (-1.2 + s * .25, .9, WZ), (-1.2 + s * .25, .9, WZ + 2.55), .025, BRASS(), rt, 6)
    for k in range(7): stick(f'lh_ladder_rung{k}', (-1.45, .9, WZ + .3 + k * .33), (-.95, .9, WZ + .3 + k * .33), .018, BRASS(), rt, 6)
    # gallery deck, corbels, railing
    GZ = WZ + 2.6
    cyl('lh_gallery', 3.95, .3, (0, 0, GZ), BLACK(), rt, 64)
    for k in range(16):
        a = k * 2 * math.pi / 16
        br = node(f'lh_corbel{k}', rt, (math.cos(a) * 2.95, math.sin(a) * 2.95, GZ - .45), (0, 0, a))
        extrude_shape(f'lh_corbel_s{k}', [(-.25, 0), (.95, .45), (.95, .5), (-.25, .5)], .18, BLACK(), br).location = (0, 0, 0)
    for k in range(40):
        a = k * 2 * math.pi / 40
        stick(f'lh_gpost{k}', (math.cos(a) * 3.8, math.sin(a) * 3.8, GZ + .3), (math.cos(a) * 3.8, math.sin(a) * 3.8, GZ + 1.35), .025, BLACK(), rt, 6)
    for z in (.8, 1.35): torus(f'lh_grail{z}', 3.8, .035, (0, 0, GZ + z), BLACK(), rt, 96, 6)
    # lantern
    LZ = GZ + .3
    annulus('lh_parapet', rt, 1.95, 2.25, LZ, LZ + .9, RED(), 64)
    lathe('lh_glass', [(2.02, LZ + .9), (2.02, LZ + 4.0)], (0, 0, 0), LANTERN_GLASS(), rt, 64, close_top=False, close_bot=False)
    for k in range(12):
        a0 = k * 2 * math.pi / 12
        tube(f'lh_astragal{k}', [(math.cos(a0 + j * .06) * 2.06, math.sin(a0 + j * .06) * 2.06, LZ + .9 + j * .62) for j in range(6)], .035, BRONZE(), rt, 6)
    for z in (LZ + .9, LZ + 2.45, LZ + 4.0): torus(f'lh_lring{z:.1f}', 2.06, .05, (0, 0, z), BRONZE(), rt, 64, 6)
    beam = node('lh_beam', rt, (0, 0, LZ + 2.4))
    cyl('lh_pedestal', .45, 1.3, (0, 0, LZ), BRASS(), rt, 24, r2=.3)
    for k in range(7):
        torus(f'lh_lens{k}', .95 - abs(k - 3) * .1, .09, (0, 0, -.9 + k * .3), LENS(), beam, 48, 8)
    lathe('lh_lens_body', [(.6, -1.0), (.85, -.4), (.88, .4), (.6, 1.0), (.0, 1.05)], (0, 0, 0), LENS(), beam, 48, close_bot=False)
    bulb = glow_on(node('lh_bulb', beam, (0, 0, 0)), 2.0)
    sphere('lh_bulb_s', .3, (0, 0, 0), M_glow('LighthouseLamp', 0xfff2c0, 25), bulb, 16, 12)
    for s in (-1, 1):
        bl = glow_on(node(f'lh_beamcone{s}', beam, (0, 0, 0), (0, 0, 0 if s > 0 else math.pi)), 2.2)
        lathe(f'lh_beamcone_s{s}', [(.25, .0), (2.8, 26.0), (0, 26.0)], (0, 0, 0), mat('BeamLight', 0xfff4d0, 0, 1, emit=0xfff4d0, emit_s=.7, alpha=.025, double=True), bl, 32, close_bot=False).rotation_euler = (-math.pi / 2, 0, 0)
    clip(beam, 'beam', 'rotation_euler', [(0, (0, 0, 0)), (8, (0, 0, 2 * math.pi))], linear=True)
    # cap, vent, vane, rod
    CZ = LZ + 4.0
    lathe('lh_cap', [(2.35, CZ), (2.2, CZ + .25), (1.6, CZ + 1.1), (.7, CZ + 1.7), (.3, CZ + 1.85), (0, CZ + 1.9)], (0, 0, 0), RED(), rt, 64)
    sphere('lh_vent', .38, (0, 0, CZ + 2.15), BLACK(), rt, 16, 12)
    stick('lh_rod', (0, 0, CZ + 2.4), (0, 0, CZ + 4.4), .03, BLACK(), rt, 6)
    vane = node('lh_vane', rt, (0, 0, CZ + 3.4))
    extrude_shape('lh_vane_s', [(-.6, -.1), (.3, -.12), (.6, 0), (.3, .12), (-.6, .1), (-.45, 0)], .02, BLACK(), vane)
    clip(vane, 'spin', 'rotation_euler', cyck(10, [(0, 0, 0), (0, 0, .5), (0, 0, -.3)]))
    # jetty, lamps, rowboat
    for k in range(18):
        box(f'lh_plank{k}', (2.4, .38, .08), (0, -10.0 - k * .42, 1.1), WOODW(), rt)
    for k in range(4):
        for s in (-1, 1): cyl(f'lh_pile{k}{s}', .12, 2.2, (s * 1.25, -10.4 - k * 2.2, -.9), mat('PileWood', 0x3e2a1a, 0, .9), rt, 10)
    for s in (-1, 1):
        lp = node(f'lh_jlamp{s}', rt, (s * 1.25, -17.2, 1.14))
        cyl(f'lh_jlamp_pole{s}', .05, 2.4, (0, 0, 0), BLACK(), lp, 8)
        g = glow_on(node(f'lh_jlamp_glow{s}', lp, (0, 0, 2.55)), .15)
        sphere(f'lh_jlamp_glow_s{s}', .16, (0, 0, 0), M_glow('LampGlobe', 0xfff0d0, 6), g, 12, 8)
        cyl(f'lh_jlamp_cap{s}', .2, .08, (0, 0, 2.72), BLACK(), lp, 12)
    place(rowboat, rt, 'lh_rowboat', (2.6, -15.0, .15), math.pi / 2 + .15)
    place(life_ring, rt, 'lh_jetty_ring', (1.3, -12.0, 1.7), math.pi / 2)
    # fly-through: jetty -> door -> look up the stair
    U = math.pi / 2
    flycam(rt, [(0, (0, -30, 2.6), (U + .02, 0, 0)), (4, (0, -18, 2.9), (U + .08, 0, 0)), (7, (0, -10, 3.4), (U + .12, 0, 0)),
                (9.5, (0, -5.4, 3.7), (U + .05, 0, 0)), (11.5, (0, -2.5, 3.6), (U + .4, 0, 0)), (14, (.6, -.9, 3.4), (U + 1.2, 0, .5)),
                (16, (.7, -.6, 3.5), (U + 1.45, 0, 1.2))],
           [(door, 'rotation_euler', (0, 0, 0), (0, 0, 1.6))], (6.5, 8.5))
    finish(3.0)
lighthouse.keep_origin = True

ASSETS = {'ka_lm_lighthouse': lighthouse, 'ka_keeper_desk': keeper_desk, 'ka_ship_in_bottle': ship_in_bottle, 'ka_life_ring': life_ring,
          'ka_coiled_rope': coiled_rope, 'ka_oil_barrel': oil_barrel, 'ka_brass_telescope': brass_telescope, 'ka_harbor_rowboat': rowboat,
          'ka_cast_iron_stove': cast_iron_stove}
if __name__ == '__main__': run(ASSETS)
