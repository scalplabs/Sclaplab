"""Set C2: space station 'KURO ORBITAL' (original design), walk-in, in orbit over a fictional blue planet.
An octagonal spine module (60 m) runs from a docking airlock (two sliding split doors, suit lockers) through a node
to a long lit corridor and an observation module with floor-to-ceiling side windows and a glass dome looking out
over the planet. Three side modules hang off the spine: the command bridge (+x, two pilot seats, wrap-around
consoles with live screens, a holo table with a spinning planet hologram, a big octagonal front window), the
hydroponics bay (-x, racks of glowing grow trays) and the cryo bay (+x at the far node, six sleep pods whose lids open).
Outside: white hull plating, a slowly turning habitat ring on four spokes, two solar wings, radiators, antennas and
running lights; the planet with an atmosphere glow; a star field.
Clips: 'illuminate', 'open' (airlock and module doors slide open), 'spin' (habitat ring, holo planet, 60 s loop),
'pods' (cryo lids lift, 4 s from 3 s), 'float' (astronauts drift, 6 s loop), 'flythrough' (40 s: approach from
space -> airlock opens -> through the airlock -> node -> the bridge and its window -> back along the corridor ->
observation dome over the planet).
Props also exported alone: ka_orbital_bridge_console, ka_holo_table ('spin'), ka_cryo_pod ('pods'),
ka_hydro_rack, ka_scifi_door ('open'), ka_solar_wing, ka_habitat_ring ('spin'), ka_orbital_planet.
Run `python3 src/textures9.py` once first.
run: python3 a_set_orbital.py [name ...]"""
from lm_common import *
from a_space import astronaut

U = math.pi / 2
GO = 3.0
A = 2.2                 # spine apothem (inner)
TH = .16                # wall thickness
FW = 2 * A * math.tan(math.pi / 8)   # face width
FLOOR = -1.35           # deck top
PANEL = lambda: mat('OrbPanel', 0xe9ebee, .05, .45)
HULL = lambda: mat('OrbHull', 0xffffff, .1, .5, tex='hull_panel.jpg')
RIB = lambda: mat('OrbRib', 0x8d939b, .7, .35)
DECKM = lambda: mat('OrbDeck', 0x3a3f46, .6, .45, ntex='tile_checker_nrm.jpg', nstr=.4)
DARK = lambda: mat('OrbDark', 0x1d2127, .3, .4)
ACC = lambda: mat('OrbAccent', 0xff8a1e, .1, .4)
GLASS = lambda: mat('OrbGlass', 0xcfe6ff, 0, .02, transm=1, alpha=.18, ior=1.45, double=True)
SCREEN_A = lambda: mat('OrbScreenA', 0x000000, 0, .3, emit=0xffffff, emit_s=1.6, tex='scifi_screen_a.jpg', emit_tex=True)
SCREEN_B = lambda: mat('OrbScreenB', 0x000000, 0, .3, emit=0xffffff, emit_s=1.6, tex='scifi_screen_b.jpg', emit_tex=True)

def uv_sph(o):
    """equirectangular UVs from vertex directions (seam-aware per face)"""
    me = o.data; uv = me.uv_layers[0] if len(me.uv_layers) else me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        us = []
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co.normalized()
            us.append((li, math.atan2(co.y, co.x) / (2 * math.pi) + .5, math.asin(max(-1, min(1, co.z))) / math.pi + .5))
        mx = max(u for _, u, _ in us)
        for li, u, v in us:
            if mx - u > .5: u += 1
            uv.data[li].uv = (u, v)
    return o

def frame3(axis):
    """unit axis vector and two perpendiculars (u, v) so that face k=0 is the floor (-z)"""
    ax = Vector(axis).normalized(); z = Vector((0, 0, 1))
    side = ax.cross(z).normalized()      # horizontal perpendicular
    return ax, side, z

def slab_items(c, ax, side, up, a0, a1, apo, th, faces, w_extra=.02):
    """quads (as 8-vert boxes) for the octagon faces listed, between axial coords a0..a1"""
    out = []
    for k in faces:
        th_ = k * math.pi / 4
        n = side * math.sin(th_) - up * math.cos(th_)
        t = side * math.cos(th_) + up * math.sin(th_)
        ctr = c + ax * ((a0 + a1) / 2) + n * (apo + th / 2)
        out.append((ctr, ax * ((a1 - a0) / 2), t * (FW * apo / A / 2 + w_extra), n * (th / 2)))
    return out

def gen_boxes(name, items, m, parent):
    """items: (centre, half-axis1, half-axis2, half-axis3) vectors -> one mesh"""
    verts, faces = [], []
    for c, a, b, d in items:
        base = len(verts)
        for sa in (-1, 1):
            for sb in (-1, 1):
                for sd in (-1, 1): verts.append(tuple(c + a * sa + b * sb + d * sd))
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        faces += [tuple(base + i for i in q) for q in f]
    o = mesh_obj(name, verts, faces, m, parent)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o

def aabb(size, loc):
    s = Vector(size) / 2; return (Vector(loc), Vector((s.x, 0, 0)), Vector((0, s.y, 0)), Vector((0, 0, s.z)))

def oct_module(name, parent, c, axis, a0, a1, skip=lambda k, s: False, glass=lambda k, s: False, apo=A, light=True, deck=True):
    """octagonal module along axis between a0..a1 (axial coords from c). 1 m segments; skip / glass decide per face.
    Adds ribs every 2 m, a floor deck, ceiling light strips and handrails."""
    c = Vector(c); ax, side, up = frame3(axis)
    wall, hull, gl, ribs, lights = [], [], [], [], []
    n = max(1, int(round(a1 - a0)))
    for i in range(n):
        s0 = a0 + (a1 - a0) * i / n; s1 = a0 + (a1 - a0) * (i + 1) / n; sm = (s0 + s1) / 2
        fw = [k for k in range(8) if not skip(k, sm) and not glass(k, sm)]
        fg = [k for k in range(8) if not skip(k, sm) and glass(k, sm)]
        wall += slab_items(c, ax, side, up, s0, s1, apo, .04, fw)
        hull += slab_items(c, ax, side, up, s0, s1, apo + .04, TH, fw)
        gl += slab_items(c, ax, side, up, s0, s1, apo + .08, .03, fg)
        if fg:   # window frames
            for k in fg: ribs += slab_items(c, ax, side, up, s0, s0 + .12, apo + .02, .12, [k], .0)
    for j in range(int(a0 + .999), int(a1) + 1, 2):
        if j <= a0 + .1 or j >= a1 - .1: continue
        ribs += slab_items(c, ax, side, up, j - .1, j + .1, apo - .1, .12, [k for k in range(8) if not skip(k, j)])
    gen_boxes(f'{name}_wall', wall, PANEL(), parent)
    gen_boxes(f'{name}_hull', hull, HULL(), parent)
    if gl: gen_boxes(f'{name}_glass', gl, GLASS(), parent)
    if ribs: gen_boxes(f'{name}_ribs', ribs, RIB(), parent)
    if deck:
        half = math.sqrt(max(.1, (apo / math.cos(math.pi / 8)) ** 2 - FLOOR ** 2)) * .92
        half = min(half, apo * .95)
        dk = [(c + ax * ((a0 + a1) / 2) + up * (FLOOR - .05), ax * ((a1 - a0) / 2), side * half, up * .05)]
        gen_boxes(f'{name}_deck', dk, DECKM(), parent)
        rail = []
        for s in (-1, 1):
            rail.append((c + ax * ((a0 + a1) / 2) + side * s * (apo - .12) + up * .1, ax * ((a1 - a0) / 2), side * .025, up * .025))
        gen_boxes(f'{name}_rails', rail, RIB(), parent)
    if light:
        ln = node(f'{name}_lights', parent)
        li = []
        for s in (-1, 1):
            th_ = 4 * math.pi / 4 - s * math.pi / 4
            nrm = side * math.sin(th_) - up * math.cos(th_)
            for j in range(int(a0) + 1, int(a1), 2):
                if skip(3 if s > 0 else 5, j + .5) or glass(3 if s > 0 else 5, j + .5): continue
                li.append((c + ax * (j + .5) + nrm * (apo - .03), ax * .7, (side * math.cos(th_) + up * math.sin(th_)) * .08, nrm * .02))
        li.append((c + ax * ((a0 + a1) / 2) + up * (apo - .03), ax * ((a1 - a0) / 2 - .4), side * .12, up * .02))
        if li: gen_boxes(f'{name}_lightstrip', li, M_glow('OrbLight', 0xeaf4ff, 5), ln)
        glow_on(ln, .3 + abs(a0) * .01)

def oct_cap(name, parent, c, axis, at, m, apo=A + .2, glass=False, hole=None):
    """octagonal end plate at axial coord at; hole=(w,h) leaves a door opening above the deck"""
    c = Vector(c); ax, side, up = frame3(axis); ctr = c + ax * at
    R = apo / math.cos(math.pi / 8)
    if hole is None:
        vs = []
        for k in range(8):
            a = -math.pi / 2 + math.pi / 8 + k * math.pi / 4
            vs.append(tuple(ctr + side * (R * math.cos(a)) + up * (R * math.sin(a))))
        o = mesh_obj(name, vs, [tuple(range(8))], m, parent)
        return o
    w, h = hole; z0 = FLOOR; items = []
    items.append((ctr + up * ((z0 + h + R) / 2), side * R, up * ((R - z0 - h) / 2), ax * .08))
    items.append((ctr + up * ((-R + z0) / 2), side * R, up * ((R + z0) / 2), ax * .08))
    for s in (-1, 1): items.append((ctr + side * s * ((w / 2 + R) / 2) + up * (z0 + h / 2), side * ((R - w / 2) / 2), up * (h / 2), ax * .08))
    return gen_boxes(name, items, m, parent)

def split_door(name, parent, c, axis, at, t_open=None, w=1.5, h=2.3, clipname='open'):
    """two leaves sliding sideways, with a lit frame. Returns (left, right) leaf nodes"""
    c = Vector(c); ax, side, up = frame3(axis); ctr = c + ax * at
    yaw = math.atan2(-ax.x, ax.y)
    rt = node(name, parent, tuple(ctr), (0, 0, yaw))
    fr = [((w + .4, .3, .18), (0, 0, FLOOR + h + .09)), ((.2, .3, h), (-(w / 2 + .1), 0, FLOOR + h / 2)), ((.2, .3, h), ((w / 2 + .1), 0, FLOOR + h / 2))]
    for i, (sz, lc) in enumerate(fr): box(f'{name}_fr{i}', sz, lc, RIB(), rt, bev=.02)
    gl = node(f'{name}_glow', rt)
    box(f'{name}_frled', (w, .32, .03), (0, 0, FLOOR + h - .02), M_glow('OrbDoorLed', 0x40d8ff, 6), gl)
    glow_on(gl, .4)
    leaves = []
    for s in (-1, 1):
        lv = node(f'{name}_leaf{"L" if s < 0 else "R"}', rt, (s * w / 4, 0, 0))
        box(f'{name}_leafp{s}', (w / 2, .08, h), (0, 0, FLOOR + h / 2), mat('OrbDoor', 0xd7dbe0, .3, .35), lv, bev=.02)
        box(f'{name}_stripe{s}', (w / 2 - .1, .1, .18), (0, 0, FLOOR + h * .55), ACC(), lv)
        box(f'{name}_win{s}', (.18, .1, .7), (-s * (w / 4 - .2), 0, FLOOR + h * .72), GLASS(), lv)
        leaves.append((lv, s))
        if t_open is not None:
            p0 = (s * w / 4, 0, 0); p1 = (s * (w / 4 + w / 2 - .05), 0, 0)
            clip(lv, clipname, 'location', [(0, p0), (t_open, p0), (t_open + .9, p1), (t_open + 6, p1)])
    return rt, leaves

def door_prop(rt):
    oct_cap('dp_cap', rt, (0, 0, 0), (0, 1, 0), 0, PANEL(), hole=(1.5, 2.3))
    split_door('dp_door', rt, (0, 0, 0), (0, 1, 0), 0, t_open=1.0)
    finish(1.0)
door_prop.keep_origin = True

# ------------------------------------------------------------------ furniture
def pilot_seat(rt):
    cyl('ps_post', .08, .45, (0, 0, 0), RIB(), rt, 12)
    box('ps_seat', (.6, .6, .14), (0, 0, .52), DARK(), rt, bev=.05, seg=3)
    b = box('ps_back', (.6, .14, .85), (0, .3, .98), DARK(), rt, bev=.05, seg=3); b.rotation_euler = (-.15, 0, 0)
    box('ps_head', (.36, .12, .22), (0, .38, 1.5), DARK(), rt, bev=.04)
    for s in (-1, 1): box(f'ps_arm{s}', (.08, .5, .08), (s * .34, .02, .78), ACC(), rt, bev=.02)

def console(rt, scr=None, w=1.6):
    """desk-style console facing -y; screens tilt back"""
    box('cn_base', (w, .7, .8), (0, 0, .4), DARK(), rt, bev=.03)
    t = box('cn_top', (w, .62, .06), (0, -.05, .85), mat('OrbConsoleTop', 0x2b3038, .4, .3), rt, bev=.02); t.rotation_euler = (.25, 0, 0)
    gl = node('cn_glow', rt)
    for k in range(int(w / .2)): box(f'cn_btn{k}', (.12, .08, .015), (-w / 2 + .14 + k * .2, -.2, .9), M_glow(f'OrbBtn{k % 3}', (0x40d8ff, 0xff8a1e, 0x5cff8a)[k % 3], 3), gl).rotation_euler = (.25, 0, 0)
    s = node('cn_screen', rt, (0, .25, 1.25), (-.25, 0, 0))
    box('cn_bezel', (w * .9 + .06, .05, .62), (0, .03, 0), DARK(), s)
    sc = mesh_obj('cn_scr', [(-w * .45, 0, -.28), (w * .45, 0, -.28), (w * .45, 0, .28), (-w * .45, 0, .28)], [(0, 1, 2, 3)], scr or SCREEN_A(), s)
    uv = sc.data.uv_layers.new(name='UVMap')
    for li, uvv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = uvv
    glow_on(gl, .5); glow_on(s, .6)

def console_prop(rt): console(rt); finish(1.0)

def holo_table(rt):
    cyl('ht_base', .55, .8, (0, 0, 0), DARK(), rt, 32)
    cyl('ht_top', .8, .08, (0, 0, .8), RIB(), rt, 48)
    gl = node('ht_glow', rt)
    torus('ht_ring', .72, .02, (0, 0, .89), M_glow('OrbHolo', 0x40d8ff, 6), gl, 48, 6)
    cyl('ht_emitter', .3, .02, (0, 0, .88), M_glow('OrbHolo', 0x40d8ff, 6), gl, 32)
    lathe('ht_cone', [(.3, 0), (.62, .55)], (0, 0, .9), mat('OrbHoloCone', 0x40d8ff, 0, .5, emit=0x40d8ff, emit_s=1.2, alpha=.08, double=True), gl, 32, close_top=False, close_bot=False)
    p = node('ht_planet', gl, (0, 0, 1.55))
    uv_sph(sphere('ht_globe', .42, (0, 0, 0), mat('OrbHoloPlanet', 0xffffff, 0, .4, emit=0xffffff, emit_s=1.4, tex='planet_col.jpg', emit_tex=True, alpha=.75), p, 48, 24))
    o = node('ht_orbit', p, (0, 0, 0), (.4, 0, 0))
    torus('ht_orbitline', .62, .006, (0, 0, 0), M_glow('OrbHoloAmber', 0xffaa40, 8), o, 64, 4)
    sphere('ht_sat', .03, (.62, 0, 0), M_glow('OrbHoloAmber', 0xffaa40, 8), o, 12, 6)
    clip(p, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (60, (0, 0, 2 * math.pi))], linear=True)
    clip(o, 'spin', 'rotation_euler', [(0, (.4, 0, 0)), (60, (.4, 0, 8 * math.pi))], linear=True)
    glow_on(gl, .5)

def holo_prop(rt): holo_table(rt); finish(1.0)

def cryo_pod(rt, t0=GO, sleeper=True):
    box('cp_plinth', (2.3, 1.0, .5), (0, 0, .25), DARK(), rt, bev=.04)
    tub = [aabb((2.1, .9, .12), (0, 0, .56)), aabb((.08, .9, .42), (-1.05, 0, .77)), aabb((.08, .9, .42), (1.05, 0, .77))]
    tub += [aabb((2.18, .08, .42), (0, s * .46, .77)) for s in (-1, 1)]
    gen_boxes('cp_tub', tub, PANEL(), rt)
    inner = node('cp_inner', rt)
    box('cp_mattress', (1.9, .74, .1), (0, 0, .88), mat('OrbMattress', 0x30536e, 0, .7), inner, bev=.04)
    if sleeper:
        sphere('cp_head', .13, (-.72, 0, 1.05), mat('OrbSkin', 0xe8c4a2, 0, .55), inner, 20, 12)
        box('cp_body', (1.25, .42, .2), (.05, 0, 1.03), mat('OrbSuit', 0x2e6fa0, 0, .6), inner, bev=.08, seg=3)
    gl = node('cp_glow', rt)
    box('cp_led', (1.9, .03, .03), (0, -.5, .58), M_glow('OrbCryo', 0x80e8ff, 6), gl)
    box('cp_ledb', (1.9, .03, .03), (0, .5, .58), M_glow('OrbCryo', 0x80e8ff, 6), gl)
    box('cp_panel', (.3, .05, .2), (1.0, -.52, .4), SCREEN_B(), gl)
    glow_on(gl, .4)
    hinge = node('cp_hinge', rt, (0, .44, .9))
    lid = lathe('cp_lid', [(0, -1.0), (.28, -.95), (.42, -.7), (.44, 0), (.42, .7), (.28, .95), (0, 1.0)], (0, 0, 0), mat('OrbFrost', 0xd8f4ff, 0, .25, transm=.6, alpha=.45, emit=0x80e8ff, emit_s=.4, double=True), hinge, 32)
    lid.rotation_euler = (0, U, 0); lid.location = (0, -.44, 0); lid.scale = (1, 1, 1)
    clip(hinge, 'pods', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + 3, (-1.25, 0, 0)), (t0 + 4, (-1.25, 0, 0))])

def cryo_prop(rt): cryo_pod(rt, 1.0); finish(1.0)

def hydro_rack(rt, L=3.0, seed=1):
    r = random.Random(seed)
    for x in (-L / 2, L / 2):
        for y in (-.3, .3): stick(f'hr_post{x}{y}', (x, y, 0), (x, y, 2.2), .025, RIB(), rt, 6)
    gl = node('hr_glow', rt); leaves = []
    for j, z in enumerate((.35, 1.0, 1.65)):
        box(f'hr_tray{j}', (L, .62, .12), (0, 0, z), mat('OrbTray', 0x2a2f36, .4, .4), rt, bev=.02)
        box(f'hr_soil{j}', (L - .1, .55, .03), (0, 0, z + .065), mat('OrbSoil', 0x3a2a1e, 0, .95), rt)
        box(f'hr_led{j}', (L - .1, .1, .03), (0, 0, z + .58), M_glow('OrbGrow', 0xd040ff, 7), gl)
        for k in range(int(L / .16)):
            for yy in (-.15, .15):
                x = -L / 2 + .1 + k * .16 + r.uniform(-.03, .03); h = r.uniform(.12, .32)
                leaves.append(((.12, .12, h), (x, yy + r.uniform(-.04, .04), z + .08 + h / 2)))
                if r.random() < .25: leaves.append(((.05, .05, .05), (x, yy, z + .1 + h)))
    boxes = [aabb(s, l) for s, l in leaves]
    gen_boxes('hr_plants', boxes, mat('OrbLeaf', 0x4fb848, 0, .55), rt)
    glow_on(gl, .4)

def hydro_prop(rt): hydro_rack(rt); finish(1.0)

def solar_wing(rt, L=26.0, W=5.0):
    stick('sw_mast', (0, 0, 0), (L, 0, 0), .08, RIB(), rt, 8)
    for s in (-1, 1):
        for k in range(int(L / 4.2)):
            x = 1.5 + k * 4.2
            p = mesh_obj(f'sw_panel{s}_{k}', [(x, 0, 0), (x + 4, 0, 0), (x + 4, s * W, 0), (x, s * W, 0)], [(0, 1, 2, 3) if s > 0 else (0, 3, 2, 1)], mat('OrbSolar', 0xffffff, .5, .25, tex='solar_cells.jpg', double=True), rt)
            uv = p.data.uv_layers.new(name='UVMap')
            for li, uvv in zip(range(4), ((0, 0), (2, 0), (2, 2.5), (0, 2.5))): uv.data[li].uv = uvv
            box(f'sw_fr{s}{k}', (4.0, .05, .05), (x + 2, s * W, 0), RIB(), rt)

def solar_prop(rt): solar_wing(rt, 13.0)

def habitat_ring(rt, R=24.0, r=1.6, spin=True):
    h = node('hab_ring', rt, (0, 0, 0))
    torus('hab_tube', R, r, (0, 0, 0), HULL(), h, 96, 16, rot=(U, 0, 0))
    gl = node('hab_windows', h)
    wins = []
    for k in range(96):
        a = k * 2 * math.pi / 96
        c = Vector((math.cos(a) * (R + r * .98), 0, math.sin(a) * (R + r * .98)))
        t = Vector((-math.sin(a), 0, math.cos(a))); n = Vector((math.cos(a), 0, math.sin(a)))
        for yy in (-.6, .6): wins.append((c + Vector((0, yy, 0)), t * .35, Vector((0, .2, 0)), n * .03))
    gen_boxes('hab_win', wins, M_glow('OrbWindow', 0xffd9a0, 4), gl)
    glow_on(gl, .6)
    for k in range(4):
        a = k * U + math.pi / 4
        stick(f'hab_spoke{k}', (math.cos(a) * 2.6, 0, math.sin(a) * 2.6), (math.cos(a) * (R - r), 0, math.sin(a) * (R - r)), .55, HULL(), h, 12)
    torus('hab_hub', 2.8, .5, (0, 0, 0), RIB(), h, 48, 10, rot=(U, 0, 0))
    if spin: clip(h, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (60, (0, 2 * math.pi / 3, 0))], linear=True)

def ring_prop(rt): habitat_ring(rt, 12.0, 1.0); finish(1.0)

PL_R, PL_C = 420.0, (0.0, 260.0, -470.0)
def planet(rt, R=PL_R, loc=PL_C):
    p = node('planet', rt, loc, (1.4, 0, .6))
    uv_sph(sphere('planet_surface', R, (0, 0, 0), mat('OrbPlanet', 0xffffff, 0, .7, tex='planet_col.jpg', emit=0xffffff, emit_s=.05, emit_tex=True), p, 128, 64))
    sphere('planet_atmo', R * 1.025, (0, 0, 0), mat('OrbAtmo', 0x6ab8ff, 0, .5, emit=0x5aa8ff, emit_s=.6, alpha=.16, double=True), p, 96, 48)
    clip(p, 'spin', 'rotation_euler', [(0, (1.4, 0, .6)), (60, (1.4, 0, .66))], linear=True)

def planet_prop(rt): planet(rt, 6.0, (0, 0, 0))

def stars(rt, n=2600, R=1800.0):
    r = random.Random(21); it = []
    for k in range(n):
        v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        if v.z < -.35 and v.y > .2: continue
        s = r.choice((.9, 1.2, 1.6, 2.4, 3.4))
        c = Vector((0, 120, 0)) + v * R
        t1 = v.cross(Vector((0, 0, 1))).normalized() if abs(v.z) < .95 else Vector((1, 0, 0)); t2 = v.cross(t1)
        it.append((c, t1 * s, t2 * s, v * .1))
    gn = node('starfield', rt); gen_boxes('stars', it, M_glow('OrbStar', 0xf4f6ff, 12), gn); glow_on(gn, 0)

# ------------------------------------------------------------------ the station
def orbital(rt):
    random.seed(4)
    S = Vector((0, 0, 0))
    # spine: y -10 .. 50. Junction windows: node1 at y 2 (+x bridge, -x hydro), node2 at y 34 (+x cryo)
    J = [(2.0, (1, 2, 3)), (2.0, (5, 6, 7)), (34.0, (1, 2, 3))]
    def sk(k, s):
        for y, ks in J:
            if abs(s - y) < 1.2 and k in ks: return True
        return False
    obs_glass = lambda k, s: s > 41 and k in (1, 2, 3, 5, 6, 7)
    oct_module('sp', rt, S, (0, 1, 0), -10, 47, sk, obs_glass)
    # airlock bulkheads and doors
    oct_cap('sp_cap_out', rt, S, (0, 1, 0), -10, PANEL(), hole=(1.5, 2.3))
    oct_cap('sp_cap_in', rt, S, (0, 1, 0), -3, PANEL(), hole=(1.5, 2.3))
    DOORS = {}
    DOORS['outer'] = split_door('door_outer', rt, S, (0, 1, 0), -10, t_open=GO)[1]
    DOORS['inner'] = split_door('door_inner', rt, S, (0, 1, 0), -3, t_open=GO + 1.0)[1]
    DOORS['corr'] = split_door('door_corr', rt, S, (0, 1, 0), 5, t_open=GO + 2.0)[1]
    oct_cap('sp_cap_corr', rt, S, (0, 1, 0), 5, PANEL(), hole=(1.5, 2.3))
    # airlock: suit lockers + warning stripes + a red light
    for s in (-1, 1):
        for k in range(3):
            lk = node(f'al_locker{s}{k}', rt, (s * 1.5, -8.6 + k * 1.6, FLOOR), (0, 0, -s * U))
            box(f'al_lk{s}{k}', (1.1, .5, 2.2), (0, .1, 1.1), mat('OrbLocker', 0xc9cdd3, .4, .4), lk, bev=.03)
            box(f'al_lkglass{s}{k}', (.9, .05, 1.8), (0, -.16, 1.1), GLASS(), lk)
            place(astronaut, lk, f'al_suit{s}{k}', (0, .1, -.05), rz=0, sc=1.0)
    stripes = [aabb((.3, .06, .01), (-.9 + i * .45, -10 + .3 + j * 6.4, FLOOR + .005)) for i in range(5) for j in range(2)]
    gen_boxes('al_stripes', stripes, ACC(), rt)
    ab = node('al_beacon', rt); sphere('al_beacon_l', .12, (0, -6.5, A - .15), M_glow('OrbRed', 0xff3020, 12), ab, 16, 8); glow_on(ab, .2)
    clip(ab, 'open', 'scale', [(0, (1, 1, 1)), (GO - .6, (1, 1, 1)), (GO - .3, OFF), (GO, (1, 1, 1)), (GO + .3, OFF), (GO + .6, (1, 1, 1))])
    # node 1 (y -3..5): wall screens + signs
    text('sign_bridge', 'BRIDGE', .28, (2.15, 2.0, 1.35), M_glow('OrbSign', 0x40d8ff, 5), rt, .01, rot=(0, 0, -U))
    text('sign_hydro', 'HYDROPONICS', .24, (-2.15, 2.0, 1.35), M_glow('OrbSign', 0x40d8ff, 5), rt, .01, rot=(0, 0, U))
    text('sign_cryo', 'CRYO BAY', .26, (2.15, 34.0, 1.35), M_glow('OrbSign', 0x40d8ff, 5), rt, .01, rot=(0, 0, -U))
    text('sign_obs', 'OBSERVATION', .3, (0, 30.0, 1.6), M_glow('OrbSign', 0x40d8ff, 5), rt, .01)
    # corridor detail: cable trays, wall screens, a floating crew member
    trays = []
    for s in (-1, 1):
        for yy in range(6, 32): trays.append(aabb((.18, .9, .08), (s * 1.75, yy + .5, 1.55)))
    gen_boxes('cr_trays', trays, DARK(), rt)
    for k, y in enumerate((10, 18, 26)):
        for s in (-1, 1):
            sn = node(f'cr_screen{k}{s}', rt, (s * 1.98, y, .3), (0, 0, s * U))
            box(f'cr_sbz{k}{s}', (1.3, .06, .8), (0, .04, 0), DARK(), sn)
            sc = mesh_obj(f'cr_scr{k}{s}', [(-.6, 0, -.35), (.6, 0, -.35), (.6, 0, .35), (-.6, 0, .35)], [(0, 1, 2, 3)], SCREEN_A() if (k + s) % 2 else SCREEN_B(), sn)
            uv = sc.data.uv_layers.new(name='UVMap')
            for li, uvv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = uvv
            glow_on(sn, .5 + k * .1)
    a1 = place(astronaut, rt, 'crew_float', (.4, 21, -.9), rz=math.pi * .8)
    a1.rotation_euler = (.5, .2, math.pi * .8)
    # side modules
    def side_module(nm, y, sx, L, floor_fn):
        c = Vector((sx * A, y, 0))
        # collar between spine and module
        col = []
        R = A + .2
        col.append(aabb((1.4, 2.8, R - FLOOR - 2.3), (sx * (A + .7), y, (FLOOR + 2.3 + R) / 2)))
        col.append(aabb((1.4, 2.8, R + FLOOR), (sx * (A + .7), y, (-R + FLOOR) / 2)))
        for s in (-1, 1): col.append(aabb((1.4, .65, 2.3), (sx * (A + .7), y + s * 1.075, FLOOR + 1.15)))
        gen_boxes(f'{nm}_collar', col, HULL(), rt)
        dk = gen_boxes(f'{nm}_collar_deck', [aabb((1.6, 1.6, .1), (sx * (A + .7), y, FLOOR - .05))], DECKM(), rt)
        m0 = Vector((sx * (A + 1.4), y, 0))
        oct_module(nm, rt, m0, (sx, 0, 0), 0, L)
        oct_cap(f'{nm}_capin', rt, m0, (sx, 0, 0), 0, PANEL(), hole=(1.5, 2.3))
        DOORS[nm] = split_door(f'{nm}_door', rt, m0, (sx, 0, 0), .1, t_open=GO + 2.5)[1]
        floor_fn(m0, sx, L)
    def bridge_fn(m0, sx, L):
        oct_cap('br_window', rt, m0, (sx, 0, 0), L, GLASS())
        wf = []
        ax, side, up = frame3((sx, 0, 0))
        R = (A + .2) / math.cos(math.pi / 8)
        for k in range(8):
            a = -math.pi / 2 + math.pi / 8 + k * math.pi / 4; b = a + math.pi / 4
            p = m0 + ax * L + side * (R * .97 * math.cos((a + b) / 2)) + up * (R * .97 * math.sin((a + b) / 2))
            t = side * (-math.sin((a + b) / 2)) + up * math.cos((a + b) / 2)
            wf.append((p, t * (R * math.sin(math.pi / 8) + .05), (side * math.cos((a + b) / 2) + up * math.sin((a + b) / 2)) * .12, ax * .1))
        wf.append((m0 + ax * L + up * .4, side * R * .92, up * .05, ax * .08))
        gen_boxes('br_winframe', wf, RIB(), rt)
        for k, dy in enumerate((-.75, .75)):
            place(pilot_seat, rt, f'br_seat{k}', tuple(m0 + ax * (L - 2.6) + Vector((0, dy, FLOOR))), rz=U)
        place(console, rt, 'br_console_front', tuple(m0 + ax * (L - 1.4) + Vector((0, 0, FLOOR))), rz=-U, w=2.6)
        for s in (-1, 1):
            place(console, rt, f'br_console_side{s}', tuple(m0 + ax * (L * .5) + Vector((0, s * 1.55, FLOOR))), rz=(0 if s > 0 else math.pi), w=2.2, scr=SCREEN_B() if s > 0 else SCREEN_A())
        place(holo_table, rt, 'br_holo', tuple(m0 + ax * (L * .25) + Vector((0, -.9, FLOOR))))
    def hydro_fn(m0, sx, L):
        for s in (-1, 1):
            for k in range(2):
                place(hydro_rack, rt, f'hy_rack{s}{k}', tuple(m0 + Vector((sx * (2.6 + k * 3.6), s * 1.35, FLOOR))), seed=k * 2 + (s > 0))
        oct_cap('hy_cap', rt, m0, (sx, 0, 0), L, PANEL())
        hg = node('hy_tankn', rt); cyl('hy_tank', .5, 2.0, tuple(m0 + Vector((sx * (L - .9), 0, FLOOR))), mat('OrbWaterTank', 0x7ad0ff, 0, .1, transm=.8, alpha=.4), hg, 24)
    def cryo_fn(m0, sx, L):
        for k in range(3):
            for s in (-1, 1):
                p = place(cryo_pod, rt, f'cr_pod{k}{s}', tuple(m0 + Vector((sx * (2.0 + k * 2.8), s * 1.15, FLOOR))), rz=(math.pi if s < 0 else 0), sc=.85, t0=GO + k * .4)
        oct_cap('cy_cap', rt, m0, (sx, 0, 0), L, PANEL())
    side_module('br', 2.0, 1, 11.0, bridge_fn)
    side_module('hy', 2.0, -1, 10.0, hydro_fn)
    side_module('cy', 34.0, 1, 9.5, cryo_fn)
    # observation: glass dome at y 47 and a ring bench
    dm = node('ob_dome', rt, (0, 47, 0), (-U, 0, 0))
    R = (A + .2) / math.cos(math.pi / 8)
    lathe('ob_glass', [(R * math.cos(t), R * math.sin(t)) for t in [i * U / 10 for i in range(11)]], (0, 0, 0), GLASS(), dm, 48, close_bot=False)
    for k in range(8):
        a = k * math.pi / 4
        pts = [(R * 1.01 * math.cos(t) * math.cos(a), R * 1.01 * math.cos(t) * math.sin(a), R * 1.01 * math.sin(t)) for t in [i * U / 10 for i in range(11)]]
        tube(f'ob_rib{k}', pts, .05, RIB(), dm, 6)
    torus('ob_flange', R, .14, (0, 0, 0), RIB(), dm, 48, 8)
    gen_boxes('ob_deckx', [aabb((A * 1.6, 3.0, .1), (0, 47.8, FLOOR - .05))], DECKM(), rt)
    for s in (-1, 1): place(pilot_seat, rt, f'ob_seat{s}', (s * .9, 45.5, FLOOR), rz=math.pi)
    place(astronaut, rt, 'ob_float', (-.6, 46.5, -.6), rz=math.pi * .9)
    # exterior: habitat ring, solar wings, radiators, antenna, running lights
    hr = node('ext_ring', rt, (0, 18, 0)); habitat_ring(hr)
    for s in (-1, 1):
        mast = node(f'ext_solar{s}', rt, (0, 26, A + 3.0), (0, 0, 0 if s > 0 else math.pi)); solar_wing(mast)
    stick('ext_solar_post', (0, 26, A + .1), (0, 26, A + 3.0), .2, RIB(), rt, 10)
    for k in range(4):
        rad = mesh_obj(f'ext_rad{k}', [(-1.5, 0, 0), (1.5, 0, 0), (1.5, 0, 6), (-1.5, 0, 6)], [(0, 1, 2, 3)], mat('OrbRadiator', 0xf2f2f2, .2, .5, double=True), rt)
        rad.location = (0, 10 + k * 4, -A - .1); rad.rotation_euler = (math.pi, 0, 0)
    stick('ext_antenna', (0, 40, A), (0, 40, A + 5), .05, RIB(), rt, 6)
    lathe('ext_dish', [(0, 0), (.9, .3), (1.2, .5)], (0, 40, A + 5), PANEL(), rt, 32, close_top=False)
    rl = node('ext_runlights', rt)
    for y in (-9.5, 12, 30, 46):
        for s in (-1, 1): sphere(f'rl{y}{s}', .1, (s * (A + .25), y, 0), M_glow('OrbRunRed' if s < 0 else 'OrbRunGreen', 0xff2020 if s < 0 else 0x20ff60, 14), rl, 10, 6)
    glow_on(rl, .1)
    clip(rl, 'spin', 'scale', [(t, (1, 1, 1) if (int(t) % 2 == 0) else OFF) for t in [i * .5 for i in range(121)]])
    planet(rt)
    stars(rt)
    for o in list(rt.children_recursive):
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(('OrbHull', 'OrbDeck')):
            uv_box(o, 2.0)
    # fly-through (40 s)
    for key, (t0, t1) in {'outer': (7.0, 7.9), 'inner': (10.3, 11.2), 'br': (14.4, 15.3), 'corr': (24.6, 25.5)}.items():
        for lv, s in DOORS[key]:
            p0 = tuple(lv.location); p1 = (p0[0] + s * .70, p0[1], p0[2])
            clip(lv, 'flythrough', 'location', [(0, p0), (t0, p0), (t1, p1), (40, p1)])
    flycam(rt, [(0, (22, -42, 9), (U - .12, 0, .35)), (5.0, (3, -20, 1.2), (U - .03, 0, .12)), (8.0, (0, -13.5, .3), (U, 0, 0)),
                (10.5, (0, -7, .3), (U, 0, 0)), (12.5, (0, -1, .3), (U, 0, 0)), (14.0, (0, 1.8, .35), (U, 0, -U * .85)),
                (16.0, (3.0, 2.4, .35), (U, 0, -U)), (19.5, (8.5, 2.4, .35), (U - .02, 0, -U)), (22.0, (10.8, 2.4, .35), (U + .02, 0, -U)),
                (24.0, (7.5, 2.4, .35), (U, 0, -U * .3)), (26.0, (1.0, 2.4, .35), (U, 0, 0)), (27.5, (0, 6, .35), (U, 0, 0)), (34.0, (0, 33, .35), (U, 0, 0)),
                (37.5, (0, 43.5, .25), (U - .12, 0, 0)), (40.0, (.5, 46.3, .05), (U - .22, 0, .2))])
    finish(2.0)
orbital.keep_origin = True

ASSETS = {'ka_set_orbital': orbital, 'ka_orbital_bridge_console': console_prop, 'ka_holo_table': holo_prop, 'ka_cryo_pod': cryo_prop,
          'ka_hydro_rack': hydro_prop, 'ka_scifi_door': door_prop, 'ka_solar_wing': solar_prop, 'ka_habitat_ring': ring_prop,
          'ka_orbital_planet': planet_prop}
if __name__ == '__main__': run(ASSETS)
