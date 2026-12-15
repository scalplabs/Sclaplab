"""Set D2: hyperscale data centre 'KURO DATA' (original design), walk-in. A 48 x 68 m concrete hall on a raised
perforated floor: four contained pods (480 server racks with lit fronts and blinking status LEDs), glass cold-aisle
roofs with sliding end doors, yellow fibre trays and black cable ladders overhead with cable drops, wall-mounted
cooling units, a bank of big exhaust fans, gas fire-suppression cylinders and red sprinkler pipes; at the front a
lobby with security turnstiles and a glass-walled network operations centre (NOC) with a 14 m video wall, two
tiers of operator desks with triple monitors and chairs. Outside: a plain concrete box with a glowing KURO DATA
sign, rooftop chillers with spinning fans, a generator yard with fuel tanks and a perimeter fence.
Clips: 'illuminate', 'blink' (rack LEDs, 2 s loop), 'spin' (exhaust and chiller fans, 1 s loop), 'open' (front door,
turnstiles, containment doors slide), 'flythrough' (36 s: approach from the car park -> front door -> lobby with a
look into the NOC -> into the hall -> down a cold aisle between the racks -> rise over the hall).
Props also exported alone: ka_rack_row (10 racks, 'blink'), ka_noc_desk, ka_crah_unit, ka_exhaust_fan ('spin'),
ka_rooftop_chiller ('spin'), ka_generator_set, ka_turnstile_gate ('open').
Run `python3 src/textures10.py` once first.
run: python3 a_set_datacenter.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb

U = math.pi / 2
GO = 3.0
FZ = .6                         # raised floor top
HX, HY0, HY1, HZ = 24.0, -8.0, 60.0, 7.0
CONC = lambda: mat('DcConcrete', 0xffffff, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.5)
WALLP = lambda: mat('DcWall', 0xd9dcdf, 0, .7)
TILE = lambda: mat('DcFloor', 0xffffff, .2, .5, tex='raised_floor.jpg')
RACK = lambda: mat('DcRack', 0x16171a, .5, .4)
FRONT = lambda: mat('DcRackFront', 0xffffff, .3, .35, tex='rack_front.jpg', emit=0xffffff, emit_s=.35, emit_tex=True)
STEEL = lambda: mat('DcSteel', 0x9aa0a8, .85, .35)
YEL = lambda: mat('DcFibre', 0xf0c020, .1, .45)
GLASS = lambda: mat('DcGlass', 0xdff0ff, 0, .03, transm=1, alpha=.15, ior=1.45, double=True)
RED = lambda: mat('DcRed', 0xc81e1e, .3, .35, coat=.5)
NOC = lambda: mat('DcNocWall', 0x000000, 0, .3, emit=0xffffff, emit_s=1.6, tex='noc_wall.jpg', emit_tex=True)
SCR = lambda: mat('DcScreen', 0x000000, 0, .3, emit=0xffffff, emit_s=1.4, tex='scifi_screen_b.jpg', emit_tex=True)
LED_C = [(0x40ff80, 'G'), (0x40b0ff, 'B'), (0xffb030, 'A')]

def quad(name, w, h, m, parent, loc, rz=0.0, urep=1.0, vrep=1.0):
    """textured quad facing -y before rz, bottom centre at loc"""
    o = mesh_obj(name, [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, parent)
    uv = o.data.uv_layers.new(name='UVMap')
    for li, u in zip(range(4), ((0, 0), (urep, 0), (urep, vrep), (0, vrep))): uv.data[li].uv = u
    o.location = loc; o.rotation_euler = (0, 0, rz); return o

def rack_row(rt, n, y0, x, face, name='rr', seed=1, leds=None):
    """n racks along +y from y0 at x; fronts face +x (face=1) or -x (face=-1). Returns nothing; LED boxes go to leds lists."""
    r = random.Random(seed); body, fronts = [], []
    W, D, H = .6, 1.2, 2.2
    for i in range(n):
        y = y0 + W / 2 + i * W
        body.append(aabb((D, W - .02, H), (x, y, FZ + H / 2)))
    gen_boxes(f'{name}_racks', body, RACK(), rt)
    # front panels as one mesh with UVs
    verts, faces, uvs = [], [], []
    fx = x + face * (D / 2 + .005)
    for i in range(n):
        y = y0 + i * W + .03; b = len(verts)
        ys = (y, y + W - .06) if face > 0 else (y + W - .06, y)
        verts += [(fx, ys[0], FZ + .05), (fx, ys[1], FZ + .05), (fx, ys[1], FZ + H - .08), (fx, ys[0], FZ + H - .08)]
        faces.append((b, b + 1, b + 2, b + 3))
    o = mesh_obj(f'{name}_fronts', verts, faces, FRONT(), rt)
    uv = o.data.uv_layers.new(name='UVMap')
    for p_ in o.data.polygons:
        for li, u in zip(p_.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = u
    # handles + top logo strips
    hd = [aabb((.03, .03, .5), (fx + face * .02, y0 + i * W + (.5 if face > 0 else .1), FZ + 1.1)) for i in range(n)]
    gen_boxes(f'{name}_handles', hd, STEEL(), rt)
    if leds is not None:
        for i in range(n):
            for k in range(6):
                g = r.randrange(3)
                leds[g].append(aabb((.012, .02, .02), (fx + face * .012, y0 + i * W + .12 + r.uniform(0, .36), FZ + .2 + r.uniform(0, 1.8))))

def blink_nodes(rt, leds, name='led'):
    for g, items in enumerate(leds):
        if not items: continue
        n = node(f'{name}_g{g}', rt); col, nm = LED_C[g]
        gen_boxes(f'{name}_b{g}', items, M_glow(f'DcLed{nm}', col, 14), n)
        pat = [(0, 1, 1, 0, 1, 1, 1, 0), (1, 0, 1, 1, 0, 1, 0, 1), (1, 1, 0, 1, 1, 0, 1, 1)][g]
        clip(n, 'blink', 'scale', [(k * .25, (1, 1, 1) if pat[k % 8] else OFF) for k in range(9)])
        glow_on(n, .5 + g * .1)

def rack_row_prop(rt):
    leds = [[], [], []]; rack_row(rt, 10, -3.0, 0, 1, leds=leds); blink_nodes(rt, leds); finish(1.0)

def fan(rt, R=.9, name='fan', speed=1.0, axis_rot=(U, 0, 0)):
    """fan in a square housing; spins about its axis (local z before axis_rot)"""
    f = node(name, rt, (0, 0, 0), axis_rot)
    box(f'{name}_housing', (2 * R + .3, 2 * R + .3, .3), (0, 0, 0), mat('DcFanBox', 0x5c6168, .6, .4), f, bev=.03)
    torus(f'{name}_shroud', R, .06, (0, 0, .16), STEEL(), f, 48, 8)
    rot = node(f'{name}_rotor', f, (0, 0, .1))
    cyl(f'{name}_hub', R * .2, .2, (0, 0, -.05), mat('DcFanHub', 0x2a2d32, .6, .4), rot, 24)
    for k in range(6):
        bl = box(f'{name}_blade{k}', (R * .75, R * .3, .02), (0, 0, 0), mat('DcBlade', 0x3a3e44, .5, .4), rot)
        a = k * math.pi / 3; bl.location = (math.cos(a) * R * .55, math.sin(a) * R * .55, .05); bl.rotation_euler = (.35, 0, a)
    for k in range(5): torus(f'{name}_grill{k}', R * (.25 + k * .17), .01, (0, 0, .2), STEEL(), f, 40, 4)
    for k in range(4): box(f'{name}_spoke{k}', (2 * R, .02, .02), (0, 0, .2), STEEL(), f).rotation_euler = (0, 0, k * math.pi / 4)
    clip(rot, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 2 * math.pi * speed))], linear=True)
    return f

def fan_prop(rt): n = node('fp', rt, (0, 0, 1.2)); fan(n); rest(0)

def crah(rt):
    box('cr_body', (2.6, .9, 2.2), (0, 0, 1.1), mat('DcCrah', 0xe8eaec, .2, .45), rt, bev=.03)
    for k in range(3): box(f'cr_grill{k}', (.78, .02, 1.6), (-.85 + k * .85, -.46, 1.15), mat('DcGrill', 0x8a9097, .6, .5, ntex='tile_checker_nrm.jpg', nstr=.6), rt)
    gl = node('cr_glow', rt)
    box('cr_scr', (.3, .02, .18), (.9, -.47, 2.0), SCR(), gl)
    box('cr_led', (.05, .02, .05), (.6, -.47, 2.0), M_glow('DcLedG', 0x40ff80, 14), gl)
    text('cr_tag', 'CRAH', .12, (-.9, -.47, 1.95), mat('DcInk', 0x2a2d32, 0, .5), rt, .003)
    glow_on(gl, .5)

def crah_prop(rt): crah(rt); finish(1.0)

def noc_desk(rt, chairs=True):
    box('nd_top', (3.2, .9, .05), (0, 0, .75), mat('DcDesk', 0x2b2f35, .3, .4), rt, bev=.01)
    box('nd_front', (3.2, .05, .7), (0, -.43, .37), mat('DcDesk', 0x2b2f35, .3, .4), rt)
    for s in (-1, 1): box(f'nd_leg{s}', (.05, .85, .72), (s * 1.55, 0, .36), mat('DcDesk', 0x2b2f35, .3, .4), rt)
    gl = node('nd_glow', rt)
    for k, xx in enumerate((-1.0, 0, 1.0)):
        for j in (0, 1):
            m = node(f'nd_mon{k}{j}', rt, (xx * .62 + (j - .5) * .6, -.22, .78), (0, 0, (j - .5) * .25))
            box(f'nd_monb{k}{j}', (.58, .04, .36), (0, 0, .3), mat('DcMon', 0x111214, .3, .4), m)
            box(f'nd_stand{k}{j}', (.05, .05, .14), (0, .03, .06), STEEL(), m)
            s = quad(f'nd_scr{k}{j}', .54, .32, SCR() if (k + j) % 2 else NOC(), gl, (xx * .62 + (j - .5) * .6, -.195, .9), math.pi + (j - .5) * .25, .5 if (k + j) % 2 == 0 else 1)
    box('nd_kb', (.45, .15, .02), (0, .2, .77), mat('DcKb', 0x1a1b1e, .2, .5), rt)
    glow_on(gl, .5)
    if chairs:
        for k, xx in enumerate((-1.0, 0, 1.0)):
            c = node(f'nd_chair{k}', rt, (xx, .8, 0))
            cyl(f'nd_cbase{k}', .3, .05, (0, 0, .03), STEEL(), c, 5)
            cyl(f'nd_cpost{k}', .03, .4, (0, 0, .05), STEEL(), c, 8)
            box(f'nd_cseat{k}', (.5, .5, .08), (0, 0, .48), mat('DcChair', 0x1c2026, 0, .7), c, bev=.03)
            box(f'nd_cback{k}', (.48, .07, .6), (0, .25, .85), mat('DcChair', 0x1c2026, 0, .7), c, bev=.03)

def noc_desk_prop(rt): noc_desk(rt); finish(1.0)

def chiller(rt):
    box('ch_body', (4.0, 2.2, 1.8), (0, 0, .9), mat('DcChiller', 0xe4e6e8, .3, .5), rt, bev=.04)
    for s in (-1, 1): box(f'ch_coil{s}', (3.8, .02, 1.4), (0, s * 1.11, .9), mat('DcCoil', 0x8f969e, .7, .45, ntex='tile_checker_nrm.jpg', nstr=.8), rt)
    for k in (-1, 1):
        f = node(f'ch_fann{k}', rt, (k * 1.0, 0, 1.8)); fan(f, .8, f'ch_fan{k}', 1.5, (0, 0, 0))

def chiller_prop(rt): chiller(rt); rest(0)

def generator(rt):
    box('gs_box', (12.0, 2.5, 2.9), (0, 0, 1.45), mat('DcGen', 0xd8dadb, .2, .5, tex='concrete_col.jpg'), rt, bev=.05)
    for k in range(5): box(f'gs_louver{k}', (1.6, .02, 1.6), (-4.6 + k * 2.3, -1.26, 1.5), mat('DcGrill', 0x8a9097, .6, .5, ntex='tile_checker_nrm.jpg', nstr=.6), rt)
    for k in (-1, 1): cyl(f'gs_stack{k}', .25, 1.6, (k * 4.5, .5, 2.9), STEEL(), rt, 16)
    text('gs_tag', 'GEN', .4, (4.8, -1.27, 2.2), mat('DcInk', 0x2a2d32, 0, .5), rt, .01)

def generator_prop(rt): generator(rt)

def turnstile(rt, t_open=GO, clipname='open', fly=None):
    for s in (-1, 1): box(f'ts_post{s}', (.25, 1.2, 1.0), (s * .55, 0, .5), STEEL(), rt, bev=.03)
    gl = node('ts_glow', rt)
    for s in (-1, 1): box(f'ts_led{s}', (.02, .8, .03), (s * .42, 0, 1.0), M_glow('DcLedG', 0x40ff80, 14), gl)
    glow_on(gl, .4)
    for s in (-1, 1):
        w = node(f'ts_wing{s}', rt, (s * .42, 0, .55))
        box(f'ts_glass{s}', (.4, .03, .7), (-s * .2, 0, 0), GLASS(), w)
        clip(w, clipname, 'rotation_euler', [(0, (0, 0, 0)), (t_open, (0, 0, 0)), (t_open + .5, (0, 0, s * U)), (t_open + 4, (0, 0, s * U)), (t_open + 4.5, (0, 0, 0))])
        if fly: clip(w, 'flythrough', 'rotation_euler', [(0, (0, 0, 0)), (fly[0], (0, 0, 0)), (fly[1], (0, 0, s * U)), (fly[1] + 2.5, (0, 0, s * U)), (fly[1] + 3, (0, 0, 0)), (36, (0, 0, 0))])

def turnstile_prop(rt): turnstile(rt, 1.0); finish(1.0)

def slide_pair(rt, name, loc, w, h, m, axis_x=True, t_open=GO, extra=None):
    """two leaves sliding apart along x (axis_x) or y. extra: (t0, t1) to also key in 'flythrough'"""
    n = node(name, rt, loc); leaves = []
    for s in (-1, 1):
        lv = node(f'{name}_l{s}', n, ((s * w / 4, 0, 0) if axis_x else (0, s * w / 4, 0)))
        box(f'{name}_p{s}', ((w / 2, .05, h) if axis_x else (.05, w / 2, h)), (0, 0, h / 2), m, lv)
        box(f'{name}_h{s}', ((.04, .08, .4) if axis_x else (.08, .04, .4)), ((-s * (w / 4 - .08), 0, h * .5) if axis_x else (0, -s * (w / 4 - .08), h * .5)), STEEL(), lv)
        p0 = tuple(lv.location); d = Vector(((s * (w / 2 - .05), 0, 0) if axis_x else (0, s * (w / 2 - .05), 0)))
        p1 = tuple(Vector(p0) + d)
        clip(lv, 'open', 'location', [(0, p0), (t_open, p0), (t_open + 1, p1), (t_open + 5, p1)])
        if extra: clip(lv, 'flythrough', 'location', [(0, p0), (extra[0], p0), (extra[1], p1), (36, p1)])
    return n

# ------------------------------------------------------------------ the building
PODS = (-15.0, -5.0, 5.0, 15.0)
RY0, NR = 10.0, 60
def datacenter(rt):
    random.seed(8)
    # slab + raised floor
    box('dc_slab', (2 * HX + 1, HY1 - HY0 + 1, FZ), (0, (HY0 + HY1) / 2, FZ / 2), CONC(), rt)
    fl = quad('dc_floor', 2 * HX, HY1 - HY0, TILE(), rt, (0, HY0, FZ + .002), 0, 2 * HX / .6, (HY1 - HY0) / .6)
    fl.rotation_euler = (-U, 0, 0); fl.location = (0, HY0, FZ + .002)
    # walls (front wall with door opening at x 8)
    W = []
    W.append(aabb((.4, HY1 - HY0, HZ), (-HX - .2, (HY0 + HY1) / 2, HZ / 2)))
    W.append(aabb((.4, HY1 - HY0, HZ), (HX + .2, (HY0 + HY1) / 2, HZ / 2)))
    W.append(aabb((2 * HX + .8, .4, HZ), (0, HY1 + .2, HZ / 2)))
    W.append(aabb((HX + 6.6, .4, HZ), ((-HX + 6.6) / 2 + .0 - .0, HY0 - .2, HZ / 2)))
    W.append(aabb((HX - 9.4, .4, HZ), ((9.4 + HX) / 2, HY0 - .2, HZ / 2)))
    W.append(aabb((2.8, .4, HZ - FZ - 2.6), (8.0, HY0 - .2, (FZ + 2.6 + HZ) / 2)))
    gen_boxes('dc_walls', W, CONC(), rt)
    box('dc_roof', (2 * HX + 1.2, HY1 - HY0 + 1.2, .4), (0, (HY0 + HY1) / 2, HZ + .2), CONC(), rt)
    box('dc_ceiling', (2 * HX, HY1 - HY0, .05), (0, (HY0 + HY1) / 2, HZ - .55), mat('DcCeiling', 0x2a2d31, .1, .7), rt)
    # interior wall lining for the hall (painted)
    IL = [aabb((.05, HY1, HZ - .6 - FZ), (s * (HX - .03), HY1 / 2, (HZ - .6 + FZ) / 2)) for s in (-1, 1)]
    IL.append(aabb((2 * HX, .05, HZ - .6 - FZ), (0, HY1 - .03, (HZ - .6 + FZ) / 2)))
    gen_boxes('dc_lining', IL, WALLP(), rt)
    # front zone: NOC (x -24..-4) + lobby (x -4..24), partition to hall at y 0
    P = [aabb((2 * HX, .15, HZ - .6 - FZ - 2.8), (0, 0, FZ + 2.8 + (HZ - .6 - FZ - 2.8) / 2))]
    P.append(aabb((.15, 8, HZ - .6 - FZ - 2.8), (-4.0, -4.0, FZ + 2.8 + (HZ - .6 - FZ - 2.8) / 2)))
    P.append(aabb((HX - 10, .15, 2.8), ((10 + HX) / 2, 0, FZ + 1.4)))
    P.append(aabb((10, .15, 2.8), (1.0, 0, FZ + 1.4)))
    gen_boxes('dc_partitions', P, WALLP(), rt)
    G = [aabb((HX - 4, .04, 2.8), ((-HX - 4) / 2, 0, FZ + 1.4)), aabb((.04, 8.0, 2.8), (-4.0, -4.0, FZ + 1.4))]
    gen_boxes('dc_glasswalls', G, GLASS(), rt)
    mull = [aabb((.08, .1, 2.8), (x, 0, FZ + 1.4)) for x in range(-24, -3, 2)] + [aabb((.1, .08, 2.8), (-4.0, y, FZ + 1.4)) for y in (-8, -6, -4, -2, 0)]
    gen_boxes('dc_mullions', mull, STEEL(), rt)
    # NOC: video wall + desks
    vw = node('noc_wall', rt); quad('noc_screen', 14.4, 4.5, NOC(), vw, (-14, HY0 + .05, FZ + .9), math.pi); glow_on(vw, .6)
    box('noc_bezel', (14.8, .06, 4.9), (-14, HY0 + .0, FZ + .9 + 2.25), mat('DcMon', 0x111214, .3, .4), rt)
    for j, y in enumerate((-4.6, -2.2)):
        if j: box('noc_tier', (16, 3.0, .3), (-14, y + .4, FZ + .15), mat('DcTier', 0x30343a, .2, .6), rt)
        for k, x in enumerate((-19.5, -14, -8.5)):
            place(noc_desk, rt, f'noc_desk{j}{k}', (x, y, FZ + (.3 if j else 0)))
    # lobby: reception, turnstiles, sign
    box('lb_desk', (3.0, .8, 1.1), (16, -5.0, FZ + .55), mat('DcReception', 0x2b2f35, .3, .35), rt, bev=.04)
    lg = node('lb_glow', rt)
    text('lb_logo', 'KURO DATA', .55, (16, -.12, FZ + 3.4), M_glow('DcSign', 0x40d8ff, 6), lg, .03)
    glow_on(lg, .3)
    for k, x in enumerate((7.0, 8.2, 9.4)):
        place(turnstile, rt, f'lb_turnstile{k}', (x, -1.2, FZ), t_open=GO + .5, fly=(12.8, 13.3) if k == 1 else None)
    # front door (glass, slides along x) and the hall door at y 0 (x 8)
    slide_pair(rt, 'door_front', (8.0, HY0 - .2, FZ), 2.4, 2.5, GLASS(), True, GO, (6.0, 7.0))
    # pods
    leds = [[], [], []]; trays, ladders, drops, cab = [], [], [], []
    for pi_, px in enumerate(PODS):
        for face, xr in ((1, px - 1.2), (-1, px + 1.2)):
            rack_row(rt, NR, RY0, xr, face, f'pod{pi_}{"A" if face > 0 else "B"}', seed=pi_ * 2 + (face > 0), leds=leds)
            trays.append(aabb((.6, NR * .6, .12), (xr, RY0 + NR * .3, 3.6)))
            ladders.append(aabb((.5, NR * .6, .06), (xr, RY0 + NR * .3, 4.3)))
            for i in range(0, NR, 3): drops.append(aabb((.08, .1, .8), (xr + random.uniform(-.2, .2), RY0 + i * .6 + .3, FZ + 2.2 + .4)))
            for k in range(4): cab.append(aabb((.06, NR * .6, .06), (xr - .18 + k * .12, RY0 + NR * .3, 4.37)))
        # containment roof + end doors
        gen_boxes(f'pod{pi_}_roof', [aabb((1.2, NR * .6, .03), (px, RY0 + NR * .3, FZ + 2.25))], GLASS(), rt)
        fr = [aabb((.06, NR * .6, .06), (px + s * .6, RY0 + NR * .3, FZ + 2.25)) for s in (-1, 1)]
        fr += [aabb((1.2, .06, .06), (px, RY0 + k * 3, FZ + 2.25)) for k in range(NR // 5 + 1)]
        gen_boxes(f'pod{pi_}_roofframe', fr, STEEL(), rt)
        for end, y in (('s', RY0), ('n', RY0 + NR * .6)):
            hdr = [aabb((1.3, .1, .3), (px, y, FZ + 2.1))]
            gen_boxes(f'pod{pi_}_hdr{end}', hdr, STEEL(), rt)
            ex = (16.0, 17.0) if (pi_ == 2 and end == 's') else ((29.0, 30.0) if (pi_ == 2 and end == 'n') else None)
            slide_pair(rt, f'pod{pi_}_door{end}', (px, y, FZ), 1.2, 1.95, GLASS(), True, GO + .3 * pi_, ex)
            gl = node(f'pod{pi_}_sign{end}', rt)
            text(f'pod{pi_}_label{end}', f'POD {chr(65 + pi_)}', .16, (px, y + (-.06 if end == 's' else .06), FZ + 2.12), M_glow('DcSign', 0x40d8ff, 6), gl, .01, rot=(0, 0, 0 if end == 's' else math.pi))
            glow_on(gl, .4)
    gen_boxes('dc_fibre', trays, YEL(), rt)
    gen_boxes('dc_ladders', ladders, STEEL(), rt)
    gen_boxes('dc_drops', drops, YEL(), rt)
    gen_boxes('dc_cables', cab, mat('DcCable', 0x111214, 0, .6), rt)
    blink_nodes(rt, leds, 'dc_led')
    # ceiling lights (rows over hot and cold aisles)
    li = node('dc_lights', rt)
    LT = [aabb((.15, 52, .05), (x, 34, HZ - .6)) for x in (-20, -15, -10, -5, 0, 5, 10, 15, 20)]
    gen_boxes('dc_lightstrips', LT, M_glow('DcLight', 0xf2f6ff, 4), li)
    LN = [aabb((.15, 7.6, .05), (x, -4, HZ - .6)) for x in (-20, -14, -8, 0, 8, 16)]
    gen_boxes('dc_lightfront', LN, M_glow('DcLight', 0xf2f6ff, 4), li)
    glow_on(li, .2)
    # cooling units along side walls, exhaust fans on the back wall
    for s in (-1, 1):
        for k in range(7):
            place(crah, rt, f'dc_crah{s}{k}', (s * (HX - .6), 8 + k * 7.0, FZ), rz=-s * U)
    for k in range(6):
        f = node(f'dc_exh{k}', rt, (-17.5 + k * 7, HY1 - .3, 4.6)); fan(f, 1.1, f'exh{k}', 1.0)
    # fire suppression: cylinders + red pipes with sprinkler heads
    for k in range(8):
        cyl(f'fs_cyl{k}', .22, 1.7, (HX - .6 - (k % 4) * .5, HY1 - 4 - (k // 4) * .5, FZ), RED(), rt, 20)
        sphere(f'fs_cap{k}', .12, (HX - .6 - (k % 4) * .5, HY1 - 4 - (k // 4) * .5, FZ + 1.75), STEEL(), rt, 12, 6)
    pipes = [aabb((.1, 56, .1), (x, 32, HZ - .9)) for x in (-12, 0, 12)]
    pipes += [aabb((.06, .06, .15), (x, y, HZ - 1.0)) for x in (-12, 0, 12) for y in range(6, 60, 4)]
    gen_boxes('fs_pipes', pipes, RED(), rt)
    # exterior: sign, rooftop chillers, generator yard, fence, car park lines, steps
    eg = node('ext_glow', rt)
    text('ext_sign', 'KURO DATA', 1.4, (-8, HY0 - .45, 4.8), M_glow('DcSign', 0x40d8ff, 6), eg, .1)
    box('ext_canopy', (5, 2.4, .2), (8, HY0 - 1.4, FZ + 3.0), CONC(), rt)
    box('ext_canopy_led', (4.8, .04, .04), (8, HY0 - 2.6, FZ + 2.9), M_glow('DcLight', 0xf2f6ff, 4), eg)
    glow_on(eg, .2)
    box('ext_landing', (4, 1.6, .6), (8, HY0 - 1.1, .3), CONC(), rt)
    for k in range(3): box(f'ext_step{k}', (4, .4, .2), (8, HY0 - 2.8 + k * .4 + .0, .1 + k * .2), CONC(), rt)
    for i in range(3):
        for j in range(4):
            place(chiller, rt, f'roof_chiller{i}{j}', (-14 + i * 14, 8 + j * 13, HZ + .4))
    for k in range(4):
        place(generator, rt, f'yard_gen{k}', (HX + 6.0, 4 + k * 8, 0), rz=U)
    for k in range(2):
        cyl(f'yard_tank{k}', 1.4, 7.0, (HX + 13, 16 + k * 10, 1.4), mat('DcTank', 0xd8dadb, .4, .4), rt, 32, rot=(U, 0, 0))
    fence = [aabb((.06, .06, 2.4), (HX + 16.5, y, 1.2)) for y in range(-14, 64, 3)]
    fence += [aabb((.04, 78, .04), (HX + 16.5, 25, z)) for z in (.3, 1.2, 2.3)]
    gen_boxes('yard_fence', fence, STEEL(), rt)
    box('ext_ground', (110, 110, .04), (0, 24, -.02), mat('DcAsphalt', 0xffffff, 0, .9, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.6), rt)
    lines = [aabb((.12, 5, .01), (x, -18, .005)) for x in range(-20, 22, 3)]
    gen_boxes('ext_lines', lines, mat('DcPaint', 0xf2f2f2, 0, .6), rt)
    for o in list(rt.children_recursive):
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(('DcConcrete', 'DcAsphalt', 'DcGen')):
            uv_box(o, 4.0)
    # fly-through (36 s): hall door at y 0, x 8 is an opening; turnstiles at y -1.2
    E = FZ + 1.6
    flycam(rt, [(0, (34, -46, 14), (U - .25, 0, .55)), (4.0, (14, -22, 4), (U - .08, 0, .2)), (7.0, (8, -11, E), (U, 0, 0)),
                (9.5, (8, -6.0, E), (U, 0, 0)), (11.0, (7.5, -4.5, E), (U - .04, 0, U * .9)), (12.5, (7.5, -4.5, E), (U - .04, 0, U * .9)),
                (14.0, (8.2, -2.0, E), (U, 0, 0)), (15.5, (6.0, 4.0, E), (U, 0, .25)), (17.0, (5.0, 9.0, E), (U, 0, 0)),
                (26.0, (5.0, 38.0, E), (U, 0, 0)), (30.5, (5.0, 47.5, E + .3), (U, 0, 0)), (36.0, (0, 56, 5.8), (U - .45, 0, math.pi * .92))])
    finish(2.0)
datacenter.keep_origin = True

ASSETS = {'ka_set_datacenter': datacenter, 'ka_rack_row': rack_row_prop, 'ka_noc_desk': noc_desk_prop, 'ka_crah_unit': crah_prop,
          'ka_exhaust_fan': fan_prop, 'ka_rooftop_chiller': chiller_prop, 'ka_generator_set': generator_prop, 'ka_turnstile_gate': turnstile_prop}
if __name__ == '__main__': run(ASSETS)
