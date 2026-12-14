"""Landmark 6: glass skyscraper 'KURO TOWER' (real scale: 36 m square base, roof 164 m, spire to ~205 m), walk-in lobby.
Outside: plaza with reflecting pool and lit jets, trees in planters, benches and bollards; glass canopy on tension rods over the
entrance; three set-back glass shafts with vertical fins, floor spandrels with LED edge lines and scattered lit offices, roof
terraces at each setback, a glass crown of tall lit fins and a steel spire with a blinking beacon.
Inside: 14 m glass atrium lobby with polished granite floor, sliding entrance doors and two revolving doors, reception desk in
front of a backlit 'KURO TOWER' wall, security gates, two escalators to side mezzanines with glass balustrades, lounge sofas,
planters, steel columns, wood-slat ceiling with downlights, a giant LED media wall over a bank of six elevators, a kinetic
sculpture of 121 gilt discs hanging in the atrium, and one elevator cab you can step into.
Clips: 'illuminate' (lobby, LED lines and offices light up floor by floor, media wall, crown), 'open' (entrance doors slide,
gates, elevator), 'spin' (revolving doors), 'run' (escalators), 'wave' (kinetic sculpture), 'blink' (beacon),
'flythrough' (22 s: plaza -> doors -> under the sculpture -> through a gate -> into the elevator, turning to look out).
Props also exported alone: ka_lobby_revolving_door ('spin'), ka_lobby_escalator ('run'), ka_security_gate ('open'),
ka_elevator_cab ('open'), ka_kinetic_sculpture ('wave'), ka_lobby_lounge, ka_media_wall ('illuminate').
run: python3 a_lm_skyscraper.py [name ...]"""
from lm_common import *
from a_lm_cathedral import plate
from a_lm_operahouse import solid
from a_museum import potted_palm
from a_nature2 import summer_tree

TGLASS = lambda: mat('TowerGlass', 0x1d3550, .9, .04)
STEEL = lambda: mat('BrushedSteel', 0xb8bcc2, 1, .3)
DARKM = lambda: mat('DarkMetal', 0x2a2d33, .8, .4)
GRANITE = lambda: mat('Granite', 0x34363b, 0, .35, coat=.4)
FLOORG = lambda: mat('LobbyFloor', 0x9a968f, 0, .32, coat=.25)
STONEL = lambda: mat('LightStone', 0xd9d4ca, 0, .4)
WALNUT = lambda: mat('LobbyWalnut', 0x5a3a24, 0, .45, coat=.3)
LEATHER = lambda: mat('LoungeLeather', 0x3a2a22, 0, .45, coat=.2)
FABRIC = lambda: mat('LoungeFabric', 0xb9b2a5, 0, .9)
RUBBER = lambda: mat('Handrail', 0x111111, 0, .5)
WATER = lambda: mat('PoolWater', 0x14324a, 0, .03, coat=1)
CLEAR = lambda: mat('SkClearGlass', 0xeef5f8, 0, .02, transm=1.0, ior=1.45)
PAVE = lambda: mat('PlazaPaving', 0xbdb8ae, 0, .7)
LED = lambda: M_glow('LedStrip', 0xcfe6ff, 6)
OFFICE = lambda: mat('OfficeLight', 0x1c1a18, 0, .15, emit=0xffc47a, emit_s=1.4)
DOWN = lambda: M_glow('Downlight', 0xfff4e0, 8)
BEACON = lambda: M_glow('BeaconRed', 0xff2020, 14)
LOGO = lambda: M_glow('LogoBacklight', 0xffe2a8, 4)
GILD = lambda: mat('OperaGilt', 0xd9ae4c, 1, .25)
U = math.pi / 2

# ------------------------------------------------------------------ props
def revolving_door(rt, R=1.6, H=2.6):
    cyl('rd_floor', R + .1, .03, (0, 0, 0), STEEL(), rt, 48)
    tapered_shell('rd_drum_l', rt, R, R + .04, R, R + .04, 0, H, CLEAR(), math.radians(25), math.radians(155), 32)
    tapered_shell('rd_drum_r', rt, R, R + .04, R, R + .04, 0, H, CLEAR(), math.radians(205), math.radians(335), 32)
    for a in (25, 155, 205, 335):
        r_ = math.radians(a); cyl(f'rd_post{a}', .05, H, (math.cos(r_) * (R + .02), math.sin(r_) * (R + .02), 0), STEEL(), rt, 12)
    cyl('rd_canopy', R + .15, .35, (0, 0, H), STEEL(), rt, 48)
    torus('rd_canopy_led', R + .15, .02, (0, 0, H + .02), LED(), rt, 64, 6)
    wings = node('rd_wings', rt)
    cyl('rd_axis', .08, H, (0, 0, 0), STEEL(), wings, 16)
    for k in range(4):
        a = k * U
        w = node(f'rd_wing{k}', wings, (0, 0, 0), (0, 0, a))
        box(f'rd_wing_glass{k}', (R - .15, .03, H - .15), ((R - .15) / 2 + .08, 0, H / 2), CLEAR(), w)
        box(f'rd_wing_frame{k}', (.05, .06, H - .1), (R - .05, 0, H / 2), STEEL(), w)
        box(f'rd_wing_push{k}', (R - .5, .08, .04), ((R - .15) / 2 + .1, 0, 1.05), STEEL(), w)
    clip(wings, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (8, (0, 0, 2 * math.pi))], linear=True)
    rest(0)
revolving_door.keep_origin = True

def escalator(rt, rise=6.0, run=10.0, w=1.2):
    """origin at the bottom nosing point; travels toward +y"""
    e = node('es', rt, (0, 0, 0), (0, 0, U)); s = rise / run
    A, Bp, C, D, E, F, G = (-1.6, 0), (1 / s, 0), (run + 1.6, s * (run + 1.6) - 1), (run + 1.6, rise + .15), (run, rise + .15), (0, .15), (-1.6, .15)
    for sd in (-1, 1):
        sn = node(f'es_side{sd}', e, (0, sd * (w / 2 + .12), 0))
        plate(f'es_panel{sd}', [[A, Bp, F, G], [Bp, C, E, F], [C, D, E]], .2, STEEL(), sn)
        g = box(f'es_glass{sd}', (math.hypot(run, rise), .025, .85), (run / 2, 0, rise / 2 + .65), CLEAR(), sn, rot=(0, -math.atan(s), 0))
        for sx, zz in ((-1.2, .7), (run + 1.2, rise + .7)): box(f'es_glass_end{sd}{sx}', (1.6, .025, .85), (sx, 0, zz), CLEAR(), sn)
        pts = [(-1.5, 0, 1.0), (0, 0, 1.0), (run, 0, rise + 1.0), (run + 1.5, 0, rise + 1.0)]
        tube(f'es_rail{sd}', pts, .045, RUBBER(), sn, 8)
        for x, z in ((-1.5, 1.0), (run + 1.5, rise + 1.0)):
            torus(f'es_rail_end{sd}{x}', .25, .045, (x, 0, z - .25), RUBBER(), sn, 16, 6, rot=(U, 0, 0), arc=math.pi, a0=U if x < 0 else -U)
    box('es_comb_bot', (1.6, w, .06), (-.8, 0, .12), STEEL(), e)
    box('es_comb_top', (1.6, w, .06), (run + .8, 0, rise + .12), STEEL(), e)
    box('es_underside', (math.hypot(run, rise), w + .4, .2), (run / 2, 0, rise / 2 - .9), STEEL(), e, rot=(0, -math.atan(s), 0))
    st = node('es_steps', e); obs = []
    n = int(run / .4) - 1
    for k in range(1, n):
        x = k * .4
        obs.append(box(f'es_step{k}', (.4, w, .2), (x, 0, s * x - .02), DARKM(), st))
        obs.append(box(f'es_step_edge{k}', (.04, w, .02), (x - .18, 0, s * x + .085), mat('StepYellow', 0xe8c020, 0, .5), st))
    join('es_step_band', obs, st)
    clip(st, 'run', 'location', [(0, (0, 0, 0)), (.8, (.4, 0, .4 * s))], linear=True)
    rest(0)
escalator.keep_origin = True

def security_gate(rt, n=1, pitch=2.0):
    """row of n passages (centres at x = 0 .. ) with pedestals between; flaps open on 'open'"""
    xs = [(-n / 2 + .5 + k) * pitch for k in range(n)]
    for k in range(n + 1):
        x = (-n / 2 + k) * pitch
        p = node(f'sg_ped{k}', rt, (x, 0, 0))
        box(f'sg_ped_s{k}', (.26, 1.6, 1.0), (0, 0, .5), STEEL(), p, bev=.04)
        box(f'sg_ped_top{k}', (.28, 1.62, .03), (0, 0, 1.01), mat('GateGlassTop', 0x101418, .2, .1, coat=1), p)
        sphere(f'sg_reader{k}', .05, (0, -.65, 1.03), LED(), p, 10, 6, (1, 1, .3))
    for j, x in enumerate(xs):
        for sd in (-1, 1):
            h = node(f'sg_flap{j}{sd}', rt, (x + sd * (pitch / 2 - .14), 0, .55))
            box(f'sg_flap_g{j}{sd}', (pitch / 2 - .16, .02, .7), (-sd * (pitch / 2 - .16) / 2, 0, 0), CLEAR(), h)
            clip(h, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.0, (0, 0, sd * 1.45)), (2.4, (0, 0, sd * 1.45)), (3.0, (0, 0, 0))])
    rest(0)
security_gate.keep_origin = True

def elevator_cab(rt, W=2.0, Dp=2.2, H=2.8, door_w=1.4, door_h=2.6, frame=True):
    """door plane at y=0, cab behind it (+y); leaves slide apart on 'open'. Returns the two leaves."""
    if frame:
        for s in (-1, 1): box(f'ec_jamb{s}', (.15, .25, door_h + .15), (s * (door_w / 2 + .075), -.05, (door_h + .15) / 2), STEEL(), rt)
        box('ec_head', (door_w + .3, .25, .15), (0, -.05, door_h + .075), STEEL(), rt)
        box('ec_sill', (door_w + .3, .3, .02), (0, -.05, .01), STEEL(), rt)
    leaves = []
    for s in (-1, 1):
        lf = node(f'ec_leaf{s}', rt, (s * door_w / 4, .05, 0))
        box(f'ec_leaf_s{s}', (door_w / 2, .04, door_h), (0, 0, door_h / 2), STEEL(), lf)
        clip(lf, 'open', 'location', [(0, (s * door_w / 4, .05, 0)), (.5, (s * door_w / 4, .05, 0)), (1.6, (s * door_w * .74, .05, 0)),
                                       (4.0, (s * door_w * .74, .05, 0)), (5.0, (s * door_w / 4, .05, 0))])
        leaves.append(lf)
    y0 = .12
    box('ec_floor', (W, Dp, .05), (0, y0 + Dp / 2, .0), mat('CabStone', 0x3a3530, 0, .2, coat=.6), rt)
    for s in (-1, 1):
        box(f'ec_wall{s}', (.06, Dp, H), (s * W / 2, y0 + Dp / 2, H / 2), WALNUT(), rt)
        box(f'ec_front{s}', ((W - door_w) / 2, .06, H), (s * (door_w / 2 + (W - door_w) / 4), y0, H / 2), STEEL(), rt)
        stick(f'ec_rail{s}', (s * (W / 2 - .08), y0 + .3, .95), (s * (W / 2 - .08), y0 + Dp - .3, .95), .02, STEEL(), rt, 8)
    box('ec_back', (W, .06, H), (0, y0 + Dp, H / 2), mat('Mirror', 0xdde6ee, 1, .03), rt)
    box('ec_front_top', (door_w, .06, H - door_h), (0, y0, (H + door_h) / 2), STEEL(), rt)
    box('ec_ceiling', (W, Dp, .06), (0, y0 + Dp / 2, H), STEEL(), rt)
    g = glow_on(node('ec_light', rt, (0, y0 + Dp / 2, H - .04)), .5)
    box('ec_light_s', (W - .4, Dp - .4, .02), (0, 0, 0), DOWN(), g)
    pn = node('ec_panel', rt, (W / 2 - .04, y0 + .5, 1.2), (0, 0, U))
    box('ec_panel_s', (.3, .02, .8), (0, 0, 0), STEEL(), pn)
    for k in range(12):
        sphere(f'ec_btn{k}', .022, (-.06 + (k % 2) * .12, -.015, -.3 + (k // 2) * .1), LED() if k == 7 else mat('BtnSteel', 0x9aa0a8, 1, .2), pn, 8, 6, (1, .4, 1))
    box('ec_display', (.2, .02, .08), (0, -.015, .33), M_glow('FloorDisplay', 0xff9a30, 5), pn)
    rest(0)
    return leaves
elevator_cab.keep_origin = True

def kinetic_sculpture(rt, nx=11, ny=11, pitch=.6, top=4.0, depth=3.0):
    """hangs from z=top (origin at the floor below the centre); rows ripple on 'wave'"""
    for j in range(ny):
        y = (j - (ny - 1) / 2) * pitch
        row = node(f'ks_row{j}', rt, (0, y, 0))
        for i in range(nx):
            x = (i - (nx - 1) / 2) * pitch
            r = math.hypot(x, y)
            z = top - 1.2 - depth * .5 * (1 + math.cos(min(r, 3.2) / 3.2 * math.pi)) * .7
            stick(f'ks_cable{j}_{i}', (x, 0, z), (x, 0, top + .8), .004, STEEL(), row, 4)
            d = cyl(f'ks_disc{j}_{i}', .21, .025, (x, 0, z - .012), GILD(), row, 20)
            d.rotation_euler = (.25 * math.sin(i * .9), .25 * math.cos(j * .7), 0)
        ph = j / ny * 2 * math.pi
        clip(row, 'wave', 'location', [(t, (0, y, .45 * math.sin(ph + t / 6 * 2 * math.pi))) for t in (0, 1, 2, 3, 4, 5, 6)])
    rest(0)
kinetic_sculpture.keep_origin = True

def lobby_lounge(rt):
    box('ll_rug', (5.2, 3.6, .015), (0, 0, .008), mat('LoungeRug', 0x6e6a62, 0, .95), rt)
    for k, (x, y, rz, L) in enumerate(((0, 1.2, math.pi, 2.6), (-1.9, -.2, -U, 1.8), (1.9, -.2, U, 1.8))):
        s = node(f'll_sofa{k}', rt, (x, y, 0), (0, 0, rz))
        box(f'll_base{k}', (L, .9, .38), (0, 0, .25), FABRIC(), s, bev=.05)
        for c in range(int(L / .85)):
            box(f'll_cush{k}{c}', (L / int(L / .85) - .04, .8, .14), (-L / 2 + (c + .5) * L / int(L / .85), .02, .5), FABRIC(), s, bev=.05)
        box(f'll_back{k}', (L, .2, .45), (0, -.36, .65), LEATHER(), s, bev=.06)
        for sx in (-1, 1): box(f'll_arm{k}{sx}', (.18, .9, .3), (sx * (L / 2 - .09), 0, .55), LEATHER(), s, bev=.05)
        for sx in (-1, 1): box(f'll_leg{k}{sx}', (.04, .7, .06), (sx * (L / 2 - .15), 0, .03), DARKM(), s)
    box('ll_table', (1.4, .8, .04), (0, -.4, .42), mat('TableStone', 0xe8e4dc, 0, .2, coat=.6), rt, bev=.01)
    for sx in (-1, 1): box(f'll_table_leg{sx}', (.04, .7, .4), (sx * .6, -.4, .2), DARKM(), rt)
    lathe('ll_vase', [(.05, 0), (.09, .08), (.08, .25), (.04, .32), (0, .32)], (.35, -.4, .44), mat('VaseCeramic', 0x2f5a6a, 0, .2, coat=.8), rt, 16)
    for k in range(5): stick(f'll_stem{k}', (.35, -.4, .7), (.35 + .1 * math.cos(k), -.4 + .1 * math.sin(k), 1.05), .006, mat('Stem', 0x3a6a2a, 0, .6), rt, 4)
    rest(0)
lobby_lounge.keep_origin = True

PAL = [0x1d2b6e, 0x283f9a, 0x3a5fd0, 0x2f8fd0, 0x30c0c8, 0x58d0a8, 0xe0a050, 0xf07840, 0xe04a6a, 0x9a3aa8, 0x5a2a90, 0x2a1d60]
def media_wall(rt, W=24.0, H=9.0, nx=24, ny=8, t0=1.0):
    """LED wall in the XZ plane facing -y, bottom centre at origin"""
    tw, th = W / nx, H / ny
    box('mw_back', (W + .3, .2, H + .3), (0, .12, H / 2), DARKM(), rt)
    groups = {}
    for i in range(nx):
        for j in range(ny):
            u, v = i / nx, j / ny
            val = .5 + .5 * math.sin(u * 5.5 + v * 2.2) * math.cos(v * 3.1 - u * 2.0)
            ci = min(len(PAL) - 1, int(val * len(PAL)))
            groups.setdefault(i * 6 // nx, []).append((i, j, ci))
    for gi, cells in groups.items():
        g = glow_on(node(f'mw_col{gi}', rt, (-W / 2 + (gi + .5) * W / 6, 0, H / 2)), t0 + gi * .15)
        tl = []
        for i, j, ci in cells:
            tl.append(box(f'mw_tile{i}_{j}', (tw - .04, .03, th - .04), (-W / 2 + (i + .5) * tw - g.location.x, 0, (j + .5) * th - H / 2),
                M_glow(f'Led{PAL[ci]:06x}', PAL[ci], 1.6), g))
        join(f'mw_colmesh{gi}', tl, g)
    rest(0)
media_wall.keep_origin = True

def media_wall_prop(rt):
    media_wall(rt, 8.0, 4.5, 16, 9, .2)
    finish(3.0)
media_wall_prop.keep_origin = True

# ------------------------------------------------------------------ tower helpers
def shaft(name, parent, half, z0, z1, floor_h=4.0, seed=0, glow_t=(.4, 2.6), HT=165.0):
    """four glass faces with fins, spandrels, LED lines and random lit offices; glow per floor"""
    random.seed(seed); H = z1 - z0
    obs = []
    for f, rz in (('s', 0), ('e', U), ('n', math.pi), ('w', -U)):
        fc = node(f'{name}_{f}', parent, (0, 0, 0), (0, 0, rz))
        obs.append(box(f'{name}_{f}_glass', (2 * half, .2, H), (0, -half, (z0 + z1) / 2), TGLASS(), fc))
        nb = int(2 * half / 1.5)
        for k in range(nb + 1):
            x = -half + k * 2 * half / nb
            obs.append(box(f'{name}_{f}_fin{k}', (.14, .7, H), (x, -half - .35, (z0 + z1) / 2), STEEL(), fc))
        nf = int(H / floor_h)
        for j in range(nf + 1):
            z = z0 + j * floor_h
            obs.append(box(f'{name}_{f}_spand{j}', (2 * half + .2, .4, .45), (0, -half - .1, z), DARKM(), fc))
    join(f'{name}_skin', obs, parent)
    nf = int(H / floor_h)
    for j in range(nf):
        z = z0 + j * floor_h
        g = glow_on(node(f'{name}_lvl{j}', parent, (0, 0, z)), glow_t[0] + (glow_t[1] - glow_t[0]) * z / HT)
        lit = []
        for f, rz in (('s', 0), ('e', U), ('n', math.pi), ('w', -U)):
            c, s_ = math.cos(rz), math.sin(rz)
            def W(x, y): return (x * c - y * s_, x * s_ + y * c)
            p = W(0, -half - .33)
            lit.append(box(f'{name}_led{f}{j}', (2 * half + .2, .03, .05), (p[0], p[1], -.24), LED(), g, rot=(0, 0, rz)))
            nb = int(2 * half / 1.5)
            for k in range(nb):
                if random.random() < .22:
                    x = -half + (k + .5) * 2 * half / nb
                    q = W(x, -half - .115)
                    lit.append(box(f'{name}_off{f}{j}_{k}', (2 * half / nb - .2, .02, floor_h - .7), (q[0], q[1], floor_h / 2), OFFICE(), g, rot=(0, 0, rz)))
        if lit: join(f'{name}_lvlmesh{j}', lit, g)
    box(f'{name}_roof', (2 * half, 2 * half, .6), (0, 0, z1 - .3), GRANITE(), parent)

def terrace(name, parent, outer, inner, z):
    """roof terrace ring between two shaft sizes: glass balustrade + planters"""
    for f, rz in (('s', 0), ('e', U), ('n', math.pi), ('w', -U)):
        fc = node(f'{name}_{f}', parent, (0, 0, z), (0, 0, rz))
        box(f'{name}_{f}_bal', (2 * outer, .04, 1.1), (0, -outer + .1, .55), CLEAR(), fc)
        box(f'{name}_{f}_cap', (2 * outer, .1, .06), (0, -outer + .1, 1.12), STEEL(), fc)
        for k in range(4):
            x = -outer + 4 + k * (2 * outer - 8) / 3
            box(f'{name}_{f}_planter{k}', (2.2, .9, .6), (x, -inner - 1.2, .3), GRANITE(), fc)
            sphere(f'{name}_{f}_shrub{k}', .7, (x, -inner - 1.2, .8), mat('Shrub', 0x3f6a30, 0, .8), fc, 10, 8, (1.4, .6, .7))

def tree_planter(name, parent, loc, seed=0):
    n = node(name, parent, loc)
    cyl(f'{name}_pot', 1.6, .6, (0, 0, 0), GRANITE(), n, 32)
    cyl(f'{name}_soil', 1.5, .05, (0, 0, .58), mat('Soil', 0x3a2a1e, 0, .95), n, 32)
    t = node(f'{name}_tree', n, (0, 0, .6)); t.scale = (.9, .9, .9)
    summer_tree(t)
    return n

# ------------------------------------------------------------------ the building
def skyscraper(rt):
    random.seed(3)
    box('sk_plaza', (110, 110, .2), (0, -25, -.1), PAVE(), rt)
    for k in range(-8, 9):
        box(f'sk_pave_line{k}', (.08, 70, .01), (k * 4.5, -45, .005), mat('PaveJoint', 0x9a958c, 0, .8), rt)
    # reflecting pool with lit jets
    box('sk_pool_rim', (26, 12, .5), (0, -38, .25), GRANITE(), rt)
    box('sk_pool_water', (25, 11, .05), (0, -38, .47), WATER(), rt)
    jets = glow_on(node('sk_jets', rt, (0, -38, .5)), .3)
    for k in range(9):
        x = -10 + k * 2.5
        lathe(f'sk_jet{k}', [(.12, 0), (.06, .6), (.04, 1.4 + (k % 3) * .4), (0, 1.5 + (k % 3) * .4)], (x, 0, 0), M_glow('JetWater', 0xd8f0ff, 2.5), jets, 10)
        cyl(f'sk_jet_light{k}', .2, .02, (x, 0, .0), LED(), jets, 12)
    for i, (x, y) in enumerate(((-20, -30), (20, -30), (-20, -48), (20, -48))):
        tree_planter(f'sk_tree{i}', rt, (x, y, 0), i)
    for i, x in enumerate((-12, -6, 6, 12)):
        b = node(f'sk_bench{i}', rt, (x, -27.5, 0))
        box(f'sk_bench_s{i}', (3.0, .6, .45), (0, 0, .225), GRANITE(), b, bev=.03)
        box(f'sk_bench_wood{i}', (2.8, .5, .06), (0, 0, .48), WALNUT(), b)
    for k in range(10):
        cyl(f'sk_bollard{k}', .14, .9, (-13.5 + k * 3, -22, 0), STEEL(), rt, 16)
        sphere(f'sk_bollard_led{k}', .1, (-13.5 + k * 3, -22, .9), LED(), rt, 10, 6, (1, 1, .4))
    # ================= lobby shell =================
    LH = 14.0
    box('sk_lobby_floor', (35.6, 35.6, .1), (0, 0, -.03), FLOORG(), rt)
    for k in range(-5, 6):
        box(f'sk_floor_stripe{k}', (.12, 22.4, .006), (k * 3.0, -6.8, .023), STONEL(), rt)
    # front glass wall with sliding doors and two revolving doors
    gaps = [(-2.0, 2.0), (-7.75, -4.25), (4.25, 7.75)]
    obs = []
    for k in range(24):
        x0 = -18 + k * 1.5; x1 = x0 + 1.5; xc = (x0 + x1) / 2
        obs.append(box(f'sk_fg_up{k}', (1.48, .04, LH - 3.4), (xc, -18, 3.4 + (LH - 3.4) / 2), CLEAR(), rt))
        lo = [(x0, x1)]
        for g0, g1 in gaps:
            nl = []
            for a, b in lo:
                if b <= g0 or a >= g1: nl.append((a, b))
                else:
                    if a < g0: nl.append((a, g0))
                    if b > g1: nl.append((g1, b))
            lo = nl
        for a, b in lo:
            if b - a > .05: obs.append(box(f'sk_fg_lo{k}_{a:.2f}', (b - a - .02, .04, 3.4), ((a + b) / 2, -18, 1.7), CLEAR(), rt))
    join('sk_front_glass', obs, rt)
    obs = []
    for k in range(25):
        x = -18 + k * 1.5
        if any(g0 + .05 < x < g1 - .05 for g0, g1 in gaps): obs.append(box(f'sk_fm_up{k}', (.08, .25, LH - 3.4), (x, -18, 3.4 + (LH - 3.4) / 2), STEEL(), rt))
        else: obs.append(box(f'sk_fm{k}', (.08, .25, LH), (x, -18, LH / 2), STEEL(), rt))
    for z in (3.4, 7.2, LH):
        obs.append(box(f'sk_ftransom{z}', (36, .25, .12), (0, -18, z), STEEL(), rt))
    join('sk_front_mullions', obs, rt)
    DOORS = []
    for s in (-1, 1):
        lf = node(f'sk_slide{s}', rt, (s * 1.0, -18.0, 0))
        box(f'sk_slide_g{s}', (1.95, .05, 3.3), (0, 0, 1.65), CLEAR(), lf)
        box(f'sk_slide_fr{s}', (1.95, .08, .1), (0, 0, .05), STEEL(), lf)
        box(f'sk_slide_bar{s}', (.04, .08, 1.6), (-s * .85, -.05, 1.3), STEEL(), lf)
        clip(lf, 'open', 'location', [(0, (s * 1.0, -18, 0)), (.5, (s * 1.0, -18, 0)), (1.5, (s * 2.9, -18, 0))])
        DOORS.append((lf, 'location', (s * 1.0, -18, 0), (s * 2.9, -18, 0)))
        place(revolving_door, rt, f'sk_revolve{s}', (s * 6.0, -18.0, 0))
    box('sk_door_header', (4.4, .3, .2), (0, -18.1, 3.4), STEEL(), rt)
    # canopy on tension rods
    box('sk_canopy_glass', (20, 6.0, .06), (0, -21.2, 5.6), CLEAR(), rt)
    for k in range(6):
        x = -10 + k * 4
        box(f'sk_canopy_beam{k}', (.14, 6.2, .3), (x, -21.2, 5.45), STEEL(), rt)
        stick(f'sk_canopy_rod{k}', (x, -24.2, 5.6), (x, -18.1, 9.5), .025, STEEL(), rt, 6)
    cl = glow_on(node('sk_canopy_lights', rt, (0, -21.2, 5.3)), .5)
    for k in range(10): cyl(f'sk_canopy_dl{k}', .15, .02, (-9 + k * 2, 0, 0), DOWN(), cl, 16)
    # side glass walls (lobby zone) and granite core cladding
    for s in (-1, 1):
        sn = node(f'sk_side{s}', rt, (s * 18.0, 0, 0), (0, 0, s * U))
        obs = []
        for k in range(15):
            y0 = -18 + k * 1.5
            if y0 >= 4.5: break
            obs.append(box(f'sk_sg{s}_{k}', (1.48, .04, LH), (s * (y0 + .75), 0, LH / 2), CLEAR(), sn))
        join(f'sk_side_glass{s}', obs, sn)
        box(f'sk_side_core{s}', (.5, 13.5, LH), (s * 17.8, 11.25, LH / 2), GRANITE(), rt)
        for k in range(16): box(f'sk_sm{s}_{k}', (.25, .08, LH), (s * 18.0, -18 + k * 1.5, LH / 2), STEEL(), rt)
    box('sk_back_core', (36, .5, LH), (0, 17.8, LH / 2), GRANITE(), rt)
    box('sk_lobby_ceiling_slab', (36.0, 36.0, 1.0), (0, 0, LH + .5), DARKM(), rt)
    # ceiling: wood slats + downlights
    obs = []
    for k in range(120):
        x = -17.7 + k * .3
        obs.append(box(f'sk_slat{k}', (.12, 22.4, .25), (x, -6.8, LH - .13), WALNUT(), rt))
    join('sk_ceiling_slats', obs, rt)
    dl = glow_on(node('sk_downlights', rt, (0, 0, LH - .27)), .9)
    for i in range(6):
        for j in range(4):
            if abs(-15 + i * 6) < 4 and -16 + j * 4.5 > -12: continue
            cyl(f'sk_dl{i}_{j}', .12, .02, (-15 + i * 6, -16 + j * 4.5, 0), DOWN(), dl, 16)
    # columns
    for x in (-7.5, 7.5):
        for y in (-12.0, -1.0):
            cyl(f'sk_col{x}{y}', .45, LH, (x, y, 0), STEEL(), rt, 32)
            cyl(f'sk_col_base{x}{y}', .55, .1, (x, y, 0), DARKM(), rt, 32)
    # core wall with elevator bank, media wall and slat panels
    CW = 4.8
    box('sk_core_l', (18.7, .6, LH), (-17.4 + 9.35, CW, LH / 2), GRANITE(), rt)
    box('sk_core_r', (14.7, .6, LH), (2.7 + 7.35, CW, LH / 2), GRANITE(), rt)
    box('sk_core_lintel', (1.4, .6, LH - 2.6), (2.0, CW, 2.6 + (LH - 2.6) / 2), GRANITE(), rt)
    lift_leaves = None
    for k, x in enumerate((-10, -6, -2, 2, 6, 10)):
        en = node(f'sk_lift{k}', rt, (x, CW - .32, 0))
        if x == 2:
            lift_leaves = elevator_cab(en, 2.0, 2.2, 2.8, 1.4, 2.6)
        else:
            for s in (-1, 1): box(f'sk_lift_jamb{k}{s}', (.15, .25, 2.75), (s * .775, -.05, 1.375), STEEL(), en)
            box(f'sk_lift_head{k}', (1.7, .25, .15), (0, -.05, 2.675), STEEL(), en)
            for s in (-1, 1): box(f'sk_lift_leaf{k}{s}', (.7, .04, 2.6), (s * .35, .05, 1.3), STEEL(), en)
        ind = glow_on(node(f'sk_lift_ind{k}', en, (0, -.1, 3.1)), .8 + .06 * k)
        box(f'sk_lift_ind_s{k}', (.5, .02, .16), (0, 0, 0), M_glow('FloorDisplay', 0xff9a30, 5), ind)
        box(f'sk_lift_call{k}', (.12, .04, .25), (1.05, -.1, 1.2), STEEL(), en)
        sphere(f'sk_lift_btn{k}', .03, (1.05, -.13, 1.25), LED(), en, 8, 6)
    mw = node('sk_mediawall', rt, (0, CW - .45, 4.2))
    media_wall(mw, 24.0, 9.0, 48, 18, 1.4)
    obs = []
    for s in (-1, 1):
        for k in range(17):
            x = s * (12.3 + k * .3)
            obs.append(box(f'sk_wslat{s}{k}', (.14, .1, LH - 3.4), (x, CW - .35, 3.4 + (LH - 3.4) / 2), WALNUT(), rt))
    join('sk_core_slats', obs, rt)
    box('sk_core_band', (35, .2, .3), (0, CW - .35, 3.3), STEEL(), rt)
    # reception with backlit logo wall
    rc = node('sk_reception', rt, (-11.0, -6.0, 0))
    arc_slab('sk_desk', 0, 3.0, 3.0, 3.8, math.radians(235), math.radians(305), 0, 1.1, STONEL(), rc, 24)
    arc_slab('sk_desk_top', 0, 3.0, 2.85, 3.9, math.radians(233), math.radians(307), 1.1, 1.16, mat('TableStone', 0xe8e4dc, 0, .2, coat=.6), rc, 24)
    led = glow_on(node('sk_desk_led', rc), .7)
    arc_slab('sk_desk_ledstrip', 0, 3.0, 3.82, 3.86, math.radians(236), math.radians(304), .12, .18, LED(), led, 24)
    for k, xx in enumerate((-.7, .7)):
        mn = node(f'sk_monitor{k}', rc, (xx, -.1, 1.16))
        box(f'sk_mon_s{k}', (.6, .03, .38), (0, 0, .35), DARKM(), mn)
        box(f'sk_mon_scr{k}', (.56, .01, .33), (0, -.02, .35), M_glow('Screen', 0x8ab4ff, 2), mn)
        cyl(f'sk_mon_st{k}', .02, .16, (0, .02, 0), DARKM(), mn, 8)
    lw = node('sk_logo_wall', rt, (-11.0, -2.6, 0))
    box('sk_logo_panel', (9.0, .4, 4.6), (0, 0, 2.3), WALNUT(), lw)
    lg = glow_on(node('sk_logo_glow', lw, (0, -.22, 0)), .6)
    box('sk_logo_back', (7.0, .02, 1.3), (0, 0, 3.0), LOGO(), lg)
    text('sk_logo_txt', 'KURO TOWER', .8, (0, -.25, 2.7), mat('LogoMetal', 0x1a1a1a, .9, .3), lw, .05)
    # security gates (centre passage x=1 used by the fly-through)
    gn = node('sk_gates', rt, (0, 0.5, 0))
    gl = []
    for k in range(5):
        x = -4 + k * 2
        p = node(f'sk_gped{k}', gn, (x, 0, 0))
        box(f'sk_gped_s{k}', (.26, 1.6, 1.0), (0, 0, .5), STEEL(), p, bev=.04)
        sphere(f'sk_greader{k}', .05, (0, -.65, 1.03), LED(), p, 10, 6, (1, 1, .3))
    for j, x in enumerate((-3, -1, 1, 3)):
        for sd in (-1, 1):
            h = node(f'sk_gflap{j}{sd}', gn, (x + sd * .86, 0, .55))
            box(f'sk_gflap_g{j}{sd}', (.84, .02, .7), (-sd * .42, 0, 0), CLEAR(), h)
            if x == 1: gl.append((h, sd))
            clip(h, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.0, (0, 0, sd * 1.45))])
    # escalators to the mezzanines + mezzanine decks with glass balustrades
    for s in (-1, 1):
        place(escalator, rt, f'sk_esc{s}', (s * 14.5, -14.0, 0))
        box(f'sk_mezz{s}', (6.4, 8.5, .4), (s * 14.2, .25, 5.8), DARKM(), rt)
        box(f'sk_mezz_top{s}', (6.4, 8.5, .02), (s * 14.2, .25, 6.0), FLOORG(), rt)
        box(f'sk_mezz_bal_side{s}', (.04, 8.5, 1.1), (s * 11.0, .25, 6.55), CLEAR(), rt)
        box(f'sk_mezz_cap_side{s}', (.08, 8.5, .06), (s * 11.0, .25, 7.12), STEEL(), rt)
        box(f'sk_mezz_bal_f{s}', (2.6, .04, 1.1), (s * 12.3, -4.0, 6.55), CLEAR(), rt)
        box(f'sk_mezz_bal_f2{s}', (2.0, .04, 1.1), (s * 16.4, -4.0, 6.55), CLEAR(), rt)
        place(lobby_lounge, rt, f'sk_mezz_lounge{s}', (s * 14.3, 1.5, 6.0), s * U)
        place(potted_palm, rt, f'sk_palm_front{s}', (s * 10.5, -16.0, 0))
        place(potted_palm, rt, f'sk_palm_mid{s}', (s * 4.5, 3.4, 0))
    place(lobby_lounge, rt, 'sk_lounge', (11.0, -8.5, 0), 0)
    # kinetic sculpture in the atrium
    place(kinetic_sculpture, rt, 'sk_sculpture', (0, -8.0, 0), 0, 1.0, top=LH - .3, depth=2.6)
    # ================= tower =================
    shaft('sk_shA', rt, 18.0, LH, 66.0, seed=1)
    terrace('sk_terrA', rt, 18.0, 15.0, 66.0)
    shaft('sk_shB', rt, 15.0, 66.0, 114.0, seed=2)
    terrace('sk_terrB', rt, 15.0, 12.0, 114.0)
    shaft('sk_shC', rt, 12.0, 114.0, 150.0, seed=3)
    # crown: tall lit fins and glass screen
    for f, rz in (('s', 0), ('e', U), ('n', math.pi), ('w', -U)):
        fc = node(f'sk_crown_{f}', rt, (0, 0, 150.0), (0, 0, rz))
        box(f'sk_crown_glass{f}', (20.0, .15, 12.0), (0, -10.0, 6.0), TGLASS(), fc)
        cg = glow_on(node(f'sk_crown_glow{f}', fc, (0, -10.5, 0)), 2.8)
        for k in range(11):
            x = -10 + k * 2
            h = 14.0 + 4.0 * math.cos(x / 10 * U)
            box(f'sk_crown_fin{f}{k}', (.3, .8, h), (x, -10.4, h / 2), STEEL(), fc)
            box(f'sk_crown_led{f}{k}', (.06, .05, h - .4), (0, 0, h / 2), LED(), cg).location = (x, -.42, h / 2)
    box('sk_crown_roof', (20, 20, .4), (0, 0, 162.0), GRANITE(), rt)
    lathe('sk_spire', [(1.4, 162.0), (1.0, 166.0), (.7, 175.0), (.45, 185.0), (.25, 195.0), (.08, 204.0), (0, 204.5)], (0, 0, 0), STEEL(), rt, 24)
    for z in (170.0, 180.0, 190.0): torus(f'sk_spire_ring{z}', .7 - (z - 170) * .022, .06, (0, 0, z), STEEL(), rt, 24, 6)
    bc = node('sk_beacon', rt, (0, 0, 204.8))
    sphere('sk_beacon_s', .35, (0, 0, 0), BEACON(), bc, 16, 10)
    clip(bc, 'blink', 'scale', [(0, (1, 1, 1)), (.3, (1, 1, 1)), (.35, OFF), (1.5, OFF), (1.55, (1, 1, 1))])
    # ================= fly-through =================
    gate_keys = [(gh, 'rotation_euler', (0, 0, 0), (0, 0, sd * 1.45)) for gh, sd in gl]
    flycam(rt, [(0, (0, -175, 62), (U + .22, 0, 0)), (5, (0, -112, 30), (U + .28, 0, 0)), (8, (0, -46, 4.0), (U + .06, 0, 0)),
                (10, (0, -24, 2.2), (U, 0, 0)), (11.5, (0, -17, 2.0), (U + .05, 0, 0)), (13.5, (0, -12.5, 3.2), (U + .75, 0, 0)),
                (15.5, (0, -6.5, 4.0), (U + .2, 0, 0)), (17, (1.0, -1.2, 1.7), (U, 0, 0)), (18.5, (2.0, 3.2, 1.7), (U, 0, 0)),
                (20, (2.0, 6.2, 1.65), (U, 0, 0)), (22, (2.0, 6.4, 1.65), (U, 0, math.pi))],
           DOORS, (9.0, 10.5))
    for gh, sd in gl:
        clip(gh, 'flythrough', 'rotation_euler', [(0, (0, 0, 0)), (15.6, (0, 0, 0)), (16.3, (0, 0, sd * 1.45)), (22, (0, 0, sd * 1.45))])
    for s, lf in zip((-1, 1), lift_leaves):
        clip(lf, 'flythrough', 'location', [(0, (s * .35, .05, 0)), (16.8, (s * .35, .05, 0)), (18.0, (s * 1.04, .05, 0)), (22, (s * 1.04, .05, 0))])
    finish(3.0)
skyscraper.keep_origin = True

def elevator_cab_prop(rt):
    elevator_cab(rt)
    finish(3.0)
elevator_cab_prop.keep_origin = True

ASSETS = {'ka_lm_skyscraper': skyscraper, 'ka_lobby_revolving_door': revolving_door, 'ka_lobby_escalator': escalator,
          'ka_security_gate': lambda rt: security_gate(rt, 3), 'ka_elevator_cab': elevator_cab_prop, 'ka_kinetic_sculpture': kinetic_sculpture,
          'ka_lobby_lounge': lobby_lounge, 'ka_media_wall': media_wall_prop}
for _k in ('ka_security_gate',): ASSETS[_k].keep_origin = True
if __name__ == '__main__': run(ASSETS)
