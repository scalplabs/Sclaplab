"""Landmark 3: Gothic-revival clock tower (real scale, ~66 m tall), walk-in.
Outside: stone plinth & entrance steps, buttressed square shaft with lancet windows and string courses, corbel table, clock stage with
four backlit dials (gold rims, numerals, hands), open belfry with pointed arches, louvres and a bronze bell, corner pinnacles,
slate spire with dormers, gold finial and weather vane.
Inside: entrance hall (clockmaker's bench, grandfather clock), square stair climbing the walls to the clock room: iron frame with turning
gear train, drive shafts to every dial, swinging pendulum, backlit dials seen from behind; hatch up to the bell.
Clips: 'time' (hands turn: minute hand once every 12 s, loop), 'run' (gears + shafts), 'swing' (pendulum), 'ring' (bell & clapper),
'illuminate' (dials, windows, lamps), 'open' (doors), 'flythrough' (18 s: square -> door -> up the stairwell -> clock room).
Props also exported alone: ka_grandfather_clock, ka_pocket_watch, ka_tower_bell, ka_clock_gearbox, ka_tower_hourglass, ka_clockmaker_bench.
run: python3 a_lm_clocktower.py [name ...]"""
from lm_common import *
from a_meta2 import gear_shape

SANDST = lambda: mat('Sandstone', 0xa88a62, 0, .72)
SANDST2 = lambda: mat('SandstoneDark', 0x7d6648, 0, .78)
SLATE = lambda: mat('Slate', 0x3a4250, .1, .55)
IRON = lambda: mat('CastIron', 0x232326, .7, .5)
STEEL = lambda: mat('GearSteel', 0x8a8e94, 1, .3)
BRASS = lambda: mat('MuseumBrass', 0xb8903a, 1, .28)
OAK = lambda: mat('KeeperOak', 0x5a3a22, 0, .45, coat=.4)
DIAL = lambda: mat('ClockDial', 0xf3ead2, 0, .4, emit=0xffe6b0, emit_s=.5)
INK = lambda: mat('DialInk', 0x15161a, .3, .4)
PLASTER = lambda: mat('LhPlaster', 0xeee8dc, 0, .7)
DAYG = lambda: M_glow('HeroDaylight', 0xe4eeff, 3.5)
RZD = {'-y': 0, '+y': math.pi, '-x': -math.pi / 2, '+x': math.pi / 2}

def clock_face(name, parent, R, hands=True, period=12.0, phase=0.0):
    """dial in the parent's XY plane facing +z: rim, numerals, hands (clip 'time')."""
    cyl(f'{name}_dial', R, .04, (0, 0, 0), DIAL(), parent, 64)
    torus(f'{name}_rim', R + .06, .09, (0, 0, .04), GOLD(), parent, 64, 10)
    torus(f'{name}_ring', R * .78, .015, (0, 0, .045), INK(), parent, 64, 6)
    ROM = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    for k in range(12):
        a = k * math.pi / 6; big = k % 3 == 0
        if R > .5:
            t = text(f'{name}_rom{k}', ROM[k], R * .13, (math.sin(a) * R * .64, math.cos(a) * R * .64, .045), INK(), parent, .01, rot=(0, 0, -a))
        bx = box(f'{name}_num{k}', (R * (.05 if big else .03), R * (.2 if big else .13), .02), (math.sin(a) * R * .86, math.cos(a) * R * .86, .05), INK(), parent)
        bx.rotation_euler = (0, 0, -a)
    for k in range(60):
        a = k * math.pi / 30
        if k % 5: box(f'{name}_tick{k}', (R * .012, R * .05, .015), (math.sin(a) * R * .95, math.cos(a) * R * .95, .05), INK(), parent).rotation_euler = (0, 0, -a)
    sphere(f'{name}_boss', R * .05, (0, 0, .1), GOLD(), parent, 12, 8, (1, 1, .5))
    if not hands: return
    hn = []
    for i, (L, w, z, f0, df) in enumerate(((R * .55, R * .07, .07, (10 + phase) / 12, 1 / 12), (R * .82, R * .045, .09, phase, 1.0))):
        h = node(f'{name}_hand{i}', parent, (0, 0, z), (0, 0, -f0 * 2 * math.pi))
        sh = extrude_shape(f'{name}_hand_s{i}', [(-w * .6, -L * .18), (w * .6, -L * .18), (w * .5, L * .7), (w * 1.1, L * .78), (0, L), (-w * 1.1, L * .78), (-w * .5, L * .7)], .025, INK(), h)
        sh.rotation_euler = (-math.pi / 2, 0, 0)
        clip(h, 'time', 'rotation_euler', [(0, (0, 0, -f0 * 2 * math.pi)), (period, (0, 0, -(f0 + df) * 2 * math.pi))], linear=True)
        hn.append(h)
    return hn

def gear(name, parent, r, teeth, th, m, loc, axis='y', period=None, sign=1):
    g = node(name, parent, loc)
    if axis == 'x': g.rotation_euler = (0, 0, math.pi / 2)
    if axis == 'z': g.rotation_euler = (math.pi / 2, 0, 0)
    spin = node(f'{name}_spin', g)
    extrude_shape(f'{name}_body', gear_shape(r, r * .88, teeth), th, m, spin)
    cyl(f'{name}_hub', r * .18, th * 2.2, (0, -th * 1.1, 0), m, spin, 16, rot=(-math.pi / 2, 0, 0))
    for k in range(5 if r > .2 else 0):
        a = k * 2 * math.pi / 5
        box(f'{name}_spoke{k}', (r * .1, th * .8, r * .7), (math.sin(a) * r * .4, 0, math.cos(a) * r * .4), m, spin).rotation_euler = (0, a, 0)
    if period: clip(spin, 'run', 'rotation_euler', [(0, (0, 0, 0)), (period, (0, sign * 2 * math.pi, 0))], linear=True)
    return g

# ------------------------------------------------------------------ props
def grandfather_clock(rt):
    box('gf_plinth', (.6, .35, .3), (0, 0, .15), OAK(), rt, bev=.02)
    box('gf_trunk', (.48, .3, 1.15), (0, 0, .87), OAK(), rt, bev=.015)
    box('gf_glass', (.3, .02, .8), (0, -.155, .9), mat('CaseGlass', 0xeaf4ff, 0, .02, transm=1, alpha=.18, ior=1.5, coat=1), rt)
    box('gf_hood', (.58, .36, .55), (0, 0, 1.72), OAK(), rt, bev=.02)
    extrude_shape('gf_bonnet', [(-.3, 0), (.3, 0), (.22, .14), (0, .2), (-.22, .14)], .36, OAK(), rt).location = (0, 0, 2.0)
    for s in (-1, 1): cyl(f'gf_col{s}', .025, .5, (s * .25, -.17, 1.47), BRASS(), rt, 10)
    fc2 = node('gf_face', rt, (0, -.181, 1.72), (math.pi / 2, 0, 0))
    clock_face('gf_cf', fc2, .2, True, 12.0, .3)
    pd = node('gf_pendulum', rt, (0, -.05, 1.35))
    stick('gf_rod', (0, 0, 0), (0, 0, -.7), .006, BRASS(), pd, 6)
    cyl('gf_bob', .09, .02, (0, .01, -.72), BRASS(), pd, 24, rot=(math.pi / 2, 0, 0))
    clip(pd, 'swing', 'rotation_euler', cyck(2, [(0, .12, 0), (0, -.12, 0)]))
    for k in range(2):
        stick(f'gf_chain{k}', (-.08 + k * .16, -.05, 1.3), (-.08 + k * .16, -.05, .7 + k * .2), .004, BRASS(), rt, 4)
        cyl(f'gf_weight{k}', .03, .2, (-.08 + k * .16, -.05, .5 + k * .2), BRASS(), rt, 12)
    rest(0)
grandfather_clock.keep_origin = True

def pocket_watch(rt):
    w = node('pw_watch', rt, (0, 0, .012))
    cyl('pw_case', .025, .012, (0, 0, -.012), GOLD(), w, 40, bev=.004)
    fn = node('pw_facenode', w, (0, 0, .0005)); fn.scale = (.1, .1, .1)
    clock_face('pw_cf', fn, .22, True, 12.0, .1)
    torus('pw_bow', .008, .002, (0, .03, -.006), GOLD(), w, 16, 6, rot=(math.pi / 2, 0, 0))
    cyl('pw_crown', .004, .006, (0, .026, -.006), GOLD(), w, 10, rot=(-math.pi / 2, 0, 0))
    lid = node('pw_lid', w, (0, .025, 0))
    cyl('pw_lid_s', .025, .004, (0, -.025, 0), GOLD(), lid, 40)
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (-1.9, 0, 0)), (2, (-1.9, 0, 0))])
    pts = [(0, .035, -.006)] + [(math.sin(i * .5) * .01 + i * .01, .04 + i * .012, -.006) for i in range(12)]
    tube('pw_chain', pts, .0015, GOLD(), rt, 4)
    rest(2)
pocket_watch.keep_origin = True

def tower_bell(rt, s=1.0):
    hd = node('tb_yoke', rt, (0, 0, 2.6 * s))
    box('tb_headstock', (.5 * s, 1.9 * s, .35 * s), (0, 0, .1 * s), OAK(), hd, bev=.03)
    for k in (-1, 1): cyl(f'tb_gudgeon{k}', .07 * s, .3 * s, (0, k * .95 * s, .1 * s), IRON(), hd, 12, rot=(-k * math.pi / 2, 0, 0))
    lathe('tb_bell', [(0, -.08 * s), (.18 * s, -.08 * s), (.3 * s, -.25 * s), (.42 * s, -.8 * s), (.52 * s, -1.3 * s), (.68 * s, -1.62 * s), (.72 * s, -1.72 * s), (.62 * s, -1.7 * s),
                      (.47 * s, -1.3 * s), (.37 * s, -.8 * s), (.25 * s, -.3 * s), (0, -.25 * s)], (0, 0, 0), mat('BellBronze', 0x8a6a32, 1, .32), hd, 48, close_top=False, close_bot=False)
    for z in (-1.45, -1.55, -.3): torus(f'tb_band{z}', (.6 if z < -1 else .3) * s, .015 * s, (0, 0, z * s), mat('BellBronzeDark', 0x5a4220, 1, .4), hd, 48, 6)
    cl = node('tb_clapper', hd, (0, 0, -.3 * s))
    stick('tb_clapper_rod', (0, 0, 0), (0, 0, -1.2 * s), .03 * s, IRON(), cl, 8)
    sphere('tb_clapper_ball', .11 * s, (0, 0, -1.25 * s), IRON(), cl, 12, 8)
    clip(hd, 'ring', 'rotation_euler', cyck(3, [(0, 0, 0), (.6, 0, 0), (0, 0, 0), (-.6, 0, 0)]))
    clip(cl, 'ring', 'rotation_euler', cyck(3, [(0, 0, 0), (-.25, 0, 0), (0, 0, 0), (.25, 0, 0)]))
    for k in (-1, 1):
        box(f'tb_frame{k}', (.35 * s, .25 * s, 2.75 * s), (0, k * 1.15 * s, 1.37 * s), OAK(), rt, bev=.02)
        box(f'tb_brace{k}', (.2 * s, .2 * s, 1.4 * s), (.55 * s * k, 1.15 * s, .7 * s), OAK(), rt).rotation_euler = (0, -.5 * k, 0)
    box('tb_sill', (.5 * s, 2.7 * s, .2 * s), (0, 0, .1 * s), OAK(), rt)
    rest(0)
tower_bell.keep_origin = True

def clock_gearbox(rt):
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'cg_leg{sx}{sy}', (.08, .08, 1.0), (sx * .55, sy * .35, .5), IRON(), rt)
        box(f'cg_plate{sx}', (.04, .8, .7), (sx * .5, 0, 1.25), IRON(), rt)
    box('cg_top', (1.2, .8, .06), (0, 0, 1.0), IRON(), rt)
    gear('cg_g0', rt, .32, 40, .04, BRASS(), (0, 0, 1.35), 'x', 6, 1)
    gear('cg_g1', rt, .16, 20, .04, STEEL(), (0, .44, 1.35), 'x', 3, -1)
    gear('cg_g2', rt, .22, 28, .04, BRASS(), (0, -.36, 1.55), 'x', 4.2, -1)
    gear('cg_esc', rt, .12, 15, .03, STEEL(), (.2, -.1, 1.75), 'x', 1.5, 1)
    pd = node('cg_pendulum', rt, (.0, -.1, .95))
    stick('cg_rod', (0, 0, 0), (0, 0, -.75), .01, STEEL(), pd, 6)
    cyl('cg_bob', .12, .04, (0, .02, -.78), BRASS(), pd, 24, rot=(math.pi / 2, 0, 0))
    clip(pd, 'swing', 'rotation_euler', cyck(2, [(.15, 0, 0), (-.15, 0, 0)]))
    rest(0)
clock_gearbox.keep_origin = True

def hourglass(rt):
    hg = node('hg_body', rt, (0, 0, .16))
    for s in (-1, 1):
        cyl(f'hg_cap{s}', .09, .025, (0, 0, s * .15 - (.025 if s > 0 else 0)), OAK(), hg, 24)
        for k in range(3):
            a = k * 2 * math.pi / 3
            stick(f'hg_post{k}', (math.cos(a) * .075, math.sin(a) * .075, -.13), (math.cos(a) * .075, math.sin(a) * .075, .13), .008, OAK(), hg, 6)
    lathe('hg_glass', [(.0, -.13), (.06, -.12), (.065, -.06), (.012, 0), (.065, .06), (.06, .12), (0, .13)], (0, 0, 0), mat('BottleGlass', 0xd8f0e0, 0, .02, transm=1, alpha=.25, ior=1.5), hg, 24)
    top = node('hg_sand_top', hg, (0, 0, .01)); bot = node('hg_sand_bot', hg, (0, 0, -.125))
    lathe('hg_sand_t', [(.012, 0), (.055, .05), (0, .05)], (0, 0, 0), mat('Sand', 0xe0c080, 0, .9), top, 20)
    lathe('hg_sand_b', [(.06, 0), (0, .05)], (0, 0, 0), mat('Sand', 0xe0c080, 0, .9), bot, 20)
    clip(top, 'flip', 'scale', [(0, (1, 1, 1)), (4, (.2, .2, .05)), (4.5, (.2, .2, .05))])
    clip(bot, 'flip', 'scale', [(0, (.2, .2, .1)), (4, (1, 1, 1)), (4.5, (1, 1, 1))])
    clip(hg, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 0, 0)), (4.5, (0, math.pi, 0))])
    rest(0)
hourglass.keep_origin = True

def clockmaker_bench(rt):
    box('cb_top', (1.6, .7, .06), (0, 0, .9), OAK(), rt, bev=.01)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'cb_leg{sx}{sy}', (.07, .07, .87), (sx * .74, sy * .3, .435), OAK(), rt)
    box('cb_shelf', (1.5, .6, .03), (0, 0, .25), OAK(), rt)
    box('cb_back', (1.6, .04, .6), (0, .33, 1.23), OAK(), rt)
    for k in range(6): stick(f'cb_tool{k}', (-.6 + k * .12, .3, 1.35), (-.6 + k * .12, .3, 1.1), .008, STEEL() if k % 2 else BRASS(), rt, 6)
    lp = node('cb_lamp', rt, (.55, .1, .93))
    cyl('cb_lamp_base', .07, .03, (0, 0, 0), IRON(), lp, 16)
    tube('cb_lamp_arm', [(0, 0, .03), (0, 0, .35), (-.2, -.1, .5)], .012, IRON(), lp, 6)
    lathe('cb_lamp_shade', [(.02, .0), (.1, -.12), (0, -.12)], (-.2, -.1, .52), mat('ShadeGreen', 0x1a5a3a, .2, .3), lp, 20, close_bot=False)
    g = node('cb_lamp_glow', lp, (-.2, -.1, .41))
    cyl('cb_lamp_glow_s', .08, .01, (0, 0, 0), M_glow('DeskLamp', 0xfff0c8, 5), g, 16)
    place(hourglass, rt, 'cb_hourglass', (-.5, -.1, .93))
    place(pocket_watch, rt, 'cb_watch', (.1, -.15, .93), .4)
    loupe = node('cb_loupe', rt, (-.15, -.1, .93))
    lathe('cb_loupe_s', [(.015, 0), (.02, .03), (0.0, .03)], (0, 0, 0), mat('Ink', 0x101010, 0, .4), loupe, 16)
    for k in range(4): cyl(f'cb_part{k}', .02 + k * .01, .005, (.3 - k * .08, -.2, .93), BRASS(), rt, 24)
    rest(2)
clockmaker_bench.keep_origin = True

# ------------------------------------------------------------------ the tower
H0, HI, HO = .3, 4.2, 5.0           # floor level, inner half, outer half of the shaft
CZ0 = 34.0                         # clock room floor
def clocktower(rt):
    random.seed(7)
    # plinth, steps, shaft
    box('ct_plaza', (30, 30, .2), (0, -4, .1), mat('HeroPaving', 0xcdc3b2, 0, .7), rt)
    frame('ct_plinth', rt, 5.6, HI, .2, 1.6, SANDST2())
    for k in range(5):
        h = (k + 1) * .28; box(f'ct_step{k}', (3.6, .4, h), (0, -5.8 - (4 - k) * .4, .2 + h / 2), SANDST2(), rt)
    frame('ct_shaft', rt, HO, HI, 1.6, CZ0 - .4, SANDST(), (1.1, 1.6 + 3.6))
    for k in range(int((CZ0 - 2.2) / .75)):   # ashlar coursing lines on each face
        zc = 2.3 + k * .75
        for face in range(4):
            sz = (8.6, .03, .035) if face < 2 else (.03, 8.6, .035)
            box(f'ct_ashlar{face}_{k}', sz, ((0, -HO - .005, zc), (0, HO + .005, zc), (-HO - .005, 0, zc), (HO + .005, 0, zc))[face], SANDST2(), rt)
    for i, z in enumerate((8.0, 16.0, 24.0, 31.6)):
        frame(f'ct_course{i}', rt, HO + .22, HO - .05, z, z + .35, SANDST2())
    for sx in (-1, 1):
        for sy in (-1, 1):
            for j, (w, z0, z1) in enumerate(((1.3, .2, 12), (1.05, 12, 24), (.8, 24, CZ0 - .4))):
                box(f'ct_buttress{sx}{sy}{j}', (w, w, z1 - z0), (sx * (HO + w / 2 - .2), sy * (HO + w / 2 - .2), (z0 + z1) / 2), SANDST2(), rt, bev=.04)
                box(f'ct_buttress_cap{sx}{sy}{j}', (w + .1, w + .1, .3), (sx * (HO + w / 2 - .2), sy * (HO + w / 2 - .2), z1), SANDST(), rt, bev=.04)
    # entrance
    for s in (-1, 1): box(f'ct_door_jamb{s}', (.4, 1.0, 3.9), (s * 1.3, -HO + .3, 1.6 + 1.95), SANDST2(), rt, bev=.03)
    arch = extrude_shape('ct_door_arch', [(-1.5, 0), (1.5, 0), (1.5, .3)] + [(1.5 * math.cos(t), .3 + 1.6 * math.sin(t)) for t in [i / 10 * math.pi for i in range(11)]] + [(-1.5, .3)], 1.0, SANDST2(), rt)
    arch.location = (0, -HO + .3, 5.2)
    text('ct_sign', 'KURO TIME', .38, (0, -HO - .25, 5.85), GOLD(), rt, .04)
    DOORS = []
    for s in (-1, 1):
        dl = node(f'ct_door{s}', rt, (s * 1.1, -HO + .1, 1.6))
        box(f'ct_door_leaf{s}', (1.1, .1, 3.55), (-s * .55, 0, 1.78), OAK(), dl, bev=.02)
        for k in range(3): box(f'ct_door_strap{s}{k}', (1.0, .04, .08), (-s * .52, -.06, .6 + k * 1.2), IRON(), dl)
        sphere(f'ct_door_ring{s}', .07, (-s * .95, -.08, 1.7), IRON(), dl, 10, 6)
        DOORS.append((dl, s))
        clip(dl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (2.4, (0, 0, s * 1.5)), (3, (0, 0, s * 1.5))])
    # lancet windows (outside + inside daylight)
    wi = 0
    for face in ('-y', '+y', '-x', '+x'):
        for z in (10.6, 18.6, 26.6):
            if face == '-y' and z < 11: z = 12.0
            sgn = -1 if face[0] == '-' else 1
            loc = (0, sgn * HO, z) if face[1] == 'y' else (sgn * HO, 0, z)
            glow_on(arched_window(f'ct_win{wi}', rt, loc, 1.2, 3.6, face), .4 + wi * .04)
            iloc = (0, sgn * HI, z) if face[1] == 'y' else (sgn * HI, 0, z)
            inward = ('+' if sgn < 0 else '-') + face[1]
            glow_on(arched_window(f'ct_wini{wi}', rt, iloc, 1.2, 3.6, inward, frame=False, glowm=DAYG()), .4 + wi * .04); wi += 1
    # interior lining, floor, square stair round the walls
    frame('ct_lining', rt, HI, HI - .02, 1.6, CZ0 - .4, PLASTER(), (1.1, 1.6 + 3.6))
    box('ct_floor', (2 * HI, 2 * HI, .08), (0, 0, 1.6), mat('FloorMarbleA', 0xece4d4, 0, .18, coat=.6), rt)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if (i + j) % 2: box(f'ct_tile{i}{j}', (1.2, 1.2, .005), (i * 1.2, j * 1.2, 1.682), mat('FloorMarbleB', 0x24453c, 0, .15, coat=.7), rt)
    SW, B = 1.15, HI - 1.15 / 2       # stair width, band centre
    NF, NS = 10, 18; rise = (CZ0 - 1.68) / (NF * NS)
    sides = [((B, -3.0), (0, 1)), ((3.0, B), (-1, 0)), ((-B, 3.0), (0, -1)), ((-3.0, -B), (1, 0))]
    corners = [(B, B), (-B, B), (-B, -B), (B, -B)]
    z = 1.68; rail = []; STEP = mat('StairStone', 0xb7a88a, 0, .7)
    for f in range(NF):
        (x0, y0), (dx, dy) = sides[f % 4]
        for k in range(NS):
            z += rise; u = (k + .5) / NS * 6.0
            cx, cy = x0 + dx * u, y0 + dy * u
            box(f'ct_stair{f}_{k}', (SW if dx == 0 else .34, .34 if dx == 0 else SW, .14), (cx, cy, z - .07), STEP, rt)
            ix, iy = cx - (dx == 0) * math.copysign(SW / 2 - .08, x0) , cy - (dy == 0) * math.copysign(SW / 2 - .08, y0)
            if k % 3 == 0:
                stick(f'ct_bal{f}_{k}', (ix, iy, z), (ix, iy, z + .95), .015, IRON(), rt, 6)
            rail.append((ix, iy, z + .95))
        cx, cy = corners[f % 4]
        box(f'ct_landing{f}', (SW, SW, .16), (cx, cy, z - .08), STEP, rt)
        if f < NF - 1:
            for k in range(1):
                pass
    tube('ct_handrail', rail, .03, BRASS(), rt, 6)
    for f in range(NF):   # stringers under the flights
        (x0, y0), (dx, dy) = sides[f % 4]
        za = 1.68 + f * NS * rise; zb = za + NS * rise
        a = Vector((x0 - dx * .0, y0, za - .2)); b = Vector((x0 + dx * 6, y0 + dy * 6, zb - .2))
        st = stick(f'ct_stringer{f}', tuple(a), tuple(b), .09, SANDST2(), rt, 4)
    # entrance hall furniture
    place(clockmaker_bench, rt, 'ct_bench', (-2.4, 3.6, 1.68), math.pi)
    place(grandfather_clock, rt, 'ct_gfclock', (2.6, 3.8, 1.68), math.pi)
    for k, (x, y) in enumerate(((0, 0),)):
        hl = node(f'ct_hlamp{k}', rt, (x, y, 7.5))
        stick(f'ct_hlamp_chain{k}', (0, 0, 0), (0, 0, CZ0 - .3 - 7.5), .015, IRON(), hl, 4)
        lathe(f'ct_hlamp_shade{k}', [(.1, .0), (.6, -.45), (.62, -.5)], (0, 0, 0), IRON(), hl, 16, close_bot=False, close_top=False)
        g = glow_on(node(f'ct_hlamp_glow{k}', hl, (0, 0, -.2)), .2)
        sphere(f'ct_hlamp_glow_s{k}', .22, (0, 0, 0), M_glow('LampGlobe', 0xfff0d0, 6), g, 16, 10)
    # corbel table + clock stage
    for face in range(4):
        for k in range(11):
            v = -5.0 + k * 1.0
            loc = [(v, -HO - .2), (v, HO + .2), (-HO - .2, v), (HO + .2, v)][face]
            box(f'ct_corbel{face}_{k}', (.4, .4, .6), (loc[0], loc[1], CZ0 - .7), SANDST2(), rt, bev=.04)
    CO, CI, CT = 5.6, 4.8, CZ0 + 8.5
    DCZ = CZ0 + 4.25
    for face in ('-y', '+y', '-x', '+x'):
        fn = node(f'ct_cwall{face}', rt, ((0, -CI, DCZ) if face == '-y' else (0, CI, DCZ) if face == '+y' else (-CI, 0, DCZ) if face == '-x' else (CI, 0, DCZ)),
                  (math.pi / 2, 0, RZD[face]))
        square_ring(f'ct_cwall_ring{face}', fn, 4.25, 3.2, 0, CO - CI, SANDST(), 96)
        for s in (-1, 1): box(f'ct_cwall_side{face}{s}', (1.4, 8.5, CO - CI), (s * (4.25 + .7), 0, (CO - CI) / 2), SANDST(), fn)
        torus(f'ct_cwall_moulding{face}', 3.3, .14, (0, 0, CO - CI), SANDST2(), fn, 64, 8)
        df = node(f'ct_dial{face}', fn, (0, 0, CO - CI - .12))
        clock_face(f'ct_clock{face}', df, 3.1, True, 12.0, .35)
        bl = glow_on(node(f'ct_dial_back{face}', fn, (0, 0, CO - CI - .2)), 1.6)
        cyl(f'ct_dial_back_s{face}', 3.08, .02, (0, 0, 0), M_glow('DialBacklight', 0xffe2a8, 2.2), bl, 64)
        for s in (-1, 1):  # pinnacled gablets flanking each dial
            p = node(f'ct_gablet{face}{s}', fn, (s * 4.9, 3.6, CO - CI))
            lathe(f'ct_gablet_s{face}{s}', [(.35, 0), (.3, .8), (0, 2.2)], (0, 0, 0), SANDST2(), p, 4).rotation_euler = (-math.pi / 2, 0, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'ct_cpier{sx}{sy}', (1.3, 1.3, 8.9), (sx * (CO - .4), sy * (CO - .4), CZ0 - .4 + 4.45), SANDST2(), rt, bev=.04)
    frame('ct_cstage_base', rt, CO + .2, CI, CZ0 - .4, CZ0, SANDST2())
    frame('ct_cstage_top', rt, CO + .3, CI, CT - .3, CT + .4, SANDST2())
    # clock room floor (stairwell hole over the last flight), mechanism, shafts, pendulum
    box('ct_cfloor_main', (2 * CI, CI + 3.05, .3), (0, (-CI + 3.05) / 2, CZ0 - .15), OAK(), rt)
    for s in (-1, 1): box(f'ct_cfloor_corner{s}', (CI - 3.0, CI - 3.05, .3), (s * (3.0 + (CI - 3.0) / 2), (3.05 + CI) / 2, CZ0 - .15), OAK(), rt)
    for k in range(8): stick(f'ct_well_rail_post{k}', (-3 + k * 6 / 7, 3.05, CZ0), (-3 + k * 6 / 7, 3.05, CZ0 + 1.0), .02, IRON(), rt, 6)
    stick('ct_well_rail', (-3, 3.05, CZ0 + 1.0), (3, 3.05, CZ0 + 1.0), .03, BRASS(), rt, 6)
    mech = node('ct_mech', rt, (0, -.4, CZ0))
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'ct_mframe_leg{sx}{sy}', (.14, .14, 1.6), (sx * 1.3, sy * .7, .8), IRON(), mech)
        box(f'ct_mframe_side{sx}', (.1, 1.5, 2.2), (sx * 1.25, 0, 2.7), IRON(), mech)
        for k in range(3): cyl(f'ct_mframe_bolt{sx}{k}', .05, .14, (sx * 1.25 - .07, -.6 + k * .6, 3.7), BRASS(), mech, 8, rot=(0, math.pi / 2, 0))
    box('ct_mframe_top', (2.8, 1.6, .12), (0, 0, 1.6), IRON(), mech)
    box('ct_mframe_cap', (2.6, 1.5, .1), (0, 0, 3.85), IRON(), mech)
    for k in range(3): cyl(f'ct_arbor{k}', .03, 2.5, (-1.25, (-.95, 0, .98)[k], (3.1, 2.5, 2.5)[k]), STEEL(), mech, 8, rot=(0, math.pi / 2, 0))
    gear('ct_g0', mech, .7, 72, .07, BRASS(), (0, 0, 2.5), 'x', 24, 1)
    gear('ct_g1', mech, .32, 30, .07, STEEL(), (0, .98, 2.5), 'x', 10.7, -1)
    gear('ct_g2', mech, .45, 44, .06, BRASS(), (0, -.95, 3.1), 'x', 15, -1)
    gear('ct_g3', mech, .2, 18, .05, STEEL(), (0, -.4, 3.62), 'x', 4, 1)
    gear('ct_escape', mech, .25, 30, .04, STEEL(), (.3, .25, 3.35), 'x', 2, 1)
    gear('ct_g4', mech, .38, 36, .05, BRASS(), (-.3, .6, 3.2), 'x', 9, 1)
    # leading-off: vertical drop to a crown wheel, four pinions and rods out to the dials
    SZ = DCZ - CZ0
    stick('ct_shaft_drop', (0, -.4, CZ0 + 3.9), (0, -.4, CZ0 + SZ - .15), .05, IRON(), rt, 8)
    crown = node('ct_crown', rt, (0, -.4, CZ0 + SZ - .15))
    cs = node('ct_crown_spin', crown)
    extrude_shape('ct_crown_s', gear_shape(.32, .28, 32), .06, BRASS(), cs).rotation_euler = (math.pi / 2, 0, 0)
    clip(cs, 'run', 'rotation_euler', [(0, (0, 0, 0)), (12, (0, 0, 2 * math.pi))], linear=True)
    for k, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        tx = dx * (CI + .5); ty = dy * (CI + .5)
        L = abs(tx - 0) if dx else abs(ty + .4)
        sh = node(f'ct_shaft{k}', rt, (dx * .36, -.4 + dy * .36, CZ0 + SZ))
        rod = cyl(f'ct_shaft_rod{k}', .045, L - .36, (0, 0, 0), STEEL(), sh, 10)
        rod.rotation_euler = (0, dx * math.pi / 2, 0) if dx else (-dy * math.pi / 2, 0, 0)
        if dx: cyl(f'ct_pinion{k}', .14, .05, (0, 0, 0), BRASS(), sh, 14, rot=(0, dx * math.pi / 2, 0))
        else: cyl(f'ct_pinion{k}', .14, .05, (0, 0, 0), BRASS(), sh, 14, rot=(-dy * math.pi / 2, 0, 0))
        for j in range(3):
            d = (L - .36) * (j + 1) / 4
            box(f'ct_shaft_coupling{k}_{j}', (.12, .12, .12), (dx * d, dy * d, 0), BRASS(), sh)
            if j == 1: stick(f'ct_shaft_hanger{k}', (dx * (d + .36), -.4 + dy * (d + .36), CZ0 + SZ), (dx * (d + .36), -.4 + dy * (d + .36), CT - .3), .02, IRON(), rt, 4)
        clip(sh, 'run', 'rotation_euler', [(0, (0, 0, 0)), (12, ((2 * math.pi if dx else 0), (0 if dx else 2 * math.pi), 0))], linear=True)
    ml = node('ct_mech_lamp', rt, (2.6, 2.4, CT - .3))
    stick('ct_mech_lamp_cord', (0, 0, 0), (0, 0, -1.8), .01, IRON(), ml, 4)
    lathe('ct_mech_lamp_shade', [(.05, -1.8), (.32, -2.05), (.34, -2.1)], (0, 0, 0), mat('ShadeGreen', 0x1a5a3a, .2, .3), ml, 20, close_bot=False, close_top=False)
    g = glow_on(node('ct_mech_lamp_glow', ml, (0, 0, -2.0)), 1.5)
    sphere('ct_mech_lamp_glow_s', .1, (0, 0, 0), M_glow('LampGlobe', 0xfff0d0, 6), g, 12, 8)
    box('ct_toolchest', (1.0, .5, .9), (-3.6, -3.9, CZ0 + .45), mat('ChestRed', 0x7a1e1a, .3, .4), rt, bev=.02)
    oc = node('ct_oilcan', rt, (-3.4, -3.8, CZ0 + .9))
    lathe('ct_oilcan_body', [(.09, 0), (.09, .12), (.03, .2), (.012, .2)], (0, 0, 0), BRASS(), oc, 20)
    stick('ct_oilcan_spout', (0, 0, .19), (.18, 0, .34), .008, BRASS(), oc, 6)
    # belfry floor with hatch, piers, pointed arches, louvres, bell
    BZ = CT + .1
    frame('ct_bfloor', rt, CI, 1.3, CT - .3, BZ, OAK())
    BT = BZ + 7.0
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'ct_bpier{sx}{sy}', (1.5, 1.5, BT - BZ), (sx * (CO - .65), sy * (CO - .65), (BZ + BT) / 2), SANDST(), rt, bev=.03)
    zs, top, w = BZ + 2.2, BT - .6, 4.2
    for face in ('-y', '+y', '-x', '+x'):
        fn = node(f'ct_bface{face}', rt, ((0, -CO + .4, 0) if face == '-y' else (0, CO - .4, 0) if face == '+y' else (-CO + .4, 0, 0) if face == '-x' else (CO - .4, 0, 0)), (0, 0, RZD[face]))
        for j, (x0, x1) in enumerate(((-w, 0), (0, w))):
            pts = [(x0, zs)] + [(x1 + w * math.cos(t), zs + w * math.sin(t)) for t in [math.pi - i / 10 * math.pi / 3 for i in range(1, 11)]]
            pts += [(x0 + w * math.cos(t), zs + w * math.sin(t)) for t in [math.pi / 3 - i / 10 * math.pi / 3 for i in range(1, 11)]]
            pts += [(x1, top), (x0, top)]
            extrude_shape(f'ct_spandrel{face}{j}', pts, .7, SANDST(), fn)
            xc = (x0 + x1) / 2
            for k in range(7): box(f'ct_louvre{face}{j}{k}', (w - .3, .05, .35), (xc, 0, BZ + .5 + k * .36), SLATE(), fn).rotation_euler = (.6, 0, 0)
        box(f'ct_bmullion{face}', (.5, .8, top - BZ), (0, 0, (BZ + top) / 2), SANDST(), fn)
        box(f'ct_bsill{face}', (2 * w, .9, .3), (0, 0, BZ + .15), SANDST2(), fn)
    frame('ct_bcornice', rt, CO + .25, CO - 1.4, BT - .6, BT, SANDST2())
    place(tower_bell, rt, 'ct_bell', (0, 0, BZ), 0, 1.4)
    # corner pinnacles, spire, dormers, finial, vane
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = node(f'ct_pinnacle{sx}{sy}', rt, (sx * (CO - .65), sy * (CO - .65), BT))
            lathe(f'ct_pinnacle_s{sx}{sy}', [(1.0, 0), (.95, .6), (.55, .75), (0, 5.0)], (0, 0, 0), SANDST2(), p, 4, smooth=False).rotation_euler = (0, 0, math.pi / 4)
            for k in range(5): sphere(f'ct_crocket{sx}{sy}{k}', .13, (sx * (.4 - k * .07), sy * (.4 - k * .07), 1.1 + k * .75), SANDST(), p, 8, 6)
            sphere(f'ct_pin_finial{sx}{sy}', .16, (0, 0, 5.1), GOLD(), p, 10, 6)
    SH, R0 = 16.0, CI * 1.414 - .2
    sp = lathe('ct_spire', [(R0, BT), (R0 - .25, BT + .35), (0, BT + SH)], (0, 0, 0), SLATE(), rt, 4, smooth=False)
    sp.rotation_euler = (0, 0, math.pi / 4)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        tube(f'ct_spire_ridge{k}', [(math.cos(a) * (R0 - .25), math.sin(a) * (R0 - .25), BT + .35), (0, 0, BT + SH)], .09, GOLD(), rt, 6)
    hs = (R0 - .25) * .7071
    for k in range(4):
        a = k * math.pi / 2
        for lvl, (zz, sc) in enumerate(((3.0, 1.0), (8.0, .7))):
            rr = hs * (1 - (zz - .35) / (SH - .35)) + .35 * sc
            dm = node(f'ct_dormer{k}_{lvl}', rt, (math.sin(a) * rr, -math.cos(a) * rr, BT + zz), (0, 0, a))
            dm.scale = (sc,) * 3
            box(f'ct_dormer_body{k}_{lvl}', (1.2, 1.4, 1.4), (0, .2, 0), SLATE(), dm)
            extrude_shape(f'ct_dormer_roof{k}_{lvl}', [(-.75, .7), (.75, .7), (0, 1.6)], 1.6, SLATE(), dm).location = (0, .1, 0)
            box(f'ct_dormer_frame{k}_{lvl}', (.8, .1, 1.1), (0, -.52, -.05), SANDST(), dm)
            g = glow_on(node(f'ct_dormer_glow{k}_{lvl}', dm, (0, -.58, -.05)), 2.0 + lvl * .2)
            box(f'ct_dormer_glow_s{k}_{lvl}', (.6, .01, .9), (0, 0, 0), WARM(), g)
    TZ = BT + SH
    for k in range(3): torus(f'ct_finial_ring{k}', .3 - k * .06, .05, (0, 0, TZ - .4 + k * .25), GOLD(), rt, 20, 6)
    sphere('ct_orb', .45, (0, 0, TZ + .3), GOLD(), rt, 20, 12)
    stick('ct_spike', (0, 0, TZ + .6), (0, 0, TZ + 3.4), .05, GOLD(), rt, 8)
    for k in range(4): stick(f'ct_compass{k}', (0, 0, TZ + 1.4), (math.cos(k * math.pi / 2) * .7, math.sin(k * math.pi / 2) * .7, TZ + 1.4), .02, GOLD(), rt, 4)
    vane = node('ct_vane', rt, (0, 0, TZ + 2.4))
    extrude_shape('ct_vane_s', [(-1.0, -.15), (.5, -.18), (1.0, 0), (.5, .18), (-1.0, .15), (-.75, 0)], .03, GOLD(), vane)
    clip(vane, 'spin', 'rotation_euler', cyck(10, [(0, 0, 0), (0, 0, .5), (0, 0, -.3)]))
    # fly-through: square -> door -> up the hollow core -> along the last flight -> clock room
    U = math.pi / 2
    flycam(rt, [(0, (0, -34, 3.0), (U + .28, 0, 0)), (4, (0, -17, 3.2), (U + .18, 0, 0)), (6.5, (0, -9, 3.3), (U + .06, 0, 0)),
                (9, (0, -3.5, 3.4), (U + .05, 0, 0)), (11.5, (0, -.8, 3.8), (U + 1.2, 0, .2)), (13.5, (.3, .3, 22.0), (U + 1.35, 0, .9)),
                (15.2, (2.3, 2.7, 30.6), (U + .45, 0, 1.4)), (16.8, (2.4, 3.6, 33.0), (U + .12, 0, U)), (18.4, (-1.2, 3.6, 35.4), (U + .02, 0, 2.4)),
                (20, (-1.9, 3.3, 35.7), (U - .2, 0, 3.58))],
           [(d, 'rotation_euler', (0, 0, 0), (0, 0, s * 1.5)) for d, s in DOORS], (5.0, 7.0))
    finish(3.0)
clocktower.keep_origin = True

ASSETS = {'ka_lm_clocktower': clocktower, 'ka_grandfather_clock': grandfather_clock, 'ka_pocket_watch': pocket_watch, 'ka_tower_bell': tower_bell,
          'ka_clock_gearbox': clock_gearbox, 'ka_tower_hourglass': hourglass, 'ka_clockmaker_bench': clockmaker_bench}
if __name__ == '__main__': run(ASSETS)
