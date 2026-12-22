"""Props HD batch 30 (space exploration): mars rover (6 wheels roll, mast pans), lunar lander (gold foil, thruster glow), space helmet (visor lifts),
radar dish (rotates & nods), re-entry capsule under 3 parachutes (sways), moon flag with bootprints (flag ripples), space food tray (pouches float),
asteroid (tumbles), comet (glowing tail), mars habitat dome (windows glow, airlock opens), cubesat (solar panels unfold),
planetarium star projector (rotates).  All logos fictional (KURO).  run: python3 a_props_hd30.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

def M_foil(): return mat('SP_Foil', 0xd8a838, 1, .25, ntex='rough_metal.jpg', nstr=1.2)
def M_white(): return mat('SP_White', 0xf2f2ee, .1, .4)
def M_panel(): return mat('SP_Solar', 0x1a2a5a, .6, .2, coat=.8)
def M_regolith(): return mat('SP_Regolith', 0x9a9690, 0, .95, ntex='sand_nrm.jpg', nstr=2)

def solar(name, w, h, loc, parent, rot=(0, 0, 0), cells=(4, 3)):
    p = node(name, parent, loc, rot)
    rbox(name + '_m', (w, .006, h), (0, 0, 0), M_panel(), p, .002)
    for i in range(1, cells[0]): rbox(name + f'_gx{i}', (.002, .007, h), (-w / 2 + i * w / cells[0], 0, 0), M_satin(), p, .0005, 1)
    for j in range(1, cells[1]): rbox(name + f'_gz{j}', (w, .007, .002), (0, 0, -h / 2 + j * h / cells[1]), M_satin(), p, .0005, 1)
    return p

# ================================================================ 1. mars rover
def mars_rover(rt):
    rv = node('rover', rt, (0, 0, 0))
    rbox('body', (.5, .75, .2), (0, 0, .42), M_white(), rv, .02)
    rbox('deck', (.52, .77, .02), (0, 0, .53), M_foil(), rv, .006)
    solar('deck_panel', .4, .5, (0, .05, .55), rv, (math.pi / 2, 0, 0), (5, 6))
    wheels = []
    for s in (-1, 1):
        tube(f'rocker{s}', [Vector((s * .27, -.35, .17)), Vector((s * .3, -.15, .35)), Vector((s * .3, .1, .38)), Vector((s * .3, .3, .25)), Vector((s * .27, .4, .17))], .015, M_satin(), rv, 8)
        for k, y in enumerate((-.38, .02, .4)):
            w = node(f'wheel{s}{k}', rv, (s * .32, y, .12))
            cyl(f'tire{s}{k}', .12, .1, (-.05, 0, 0), mat('SP_Wheel', 0xb8bcc2, .9, .35), w, 32, rot=(0, math.pi / 2, 0))
            for g in range(16): rbox(f'grouser{s}{k}{g}', (.1, .008, .012), (0, math.cos(g * .393) * .12, math.sin(g * .393) * .12), M_satin(), w, .002, 1, (g * .393, 0, 0))
            cyl(f'hub{s}{k}', .04, .102, (-.051, 0, 0), M_blackmatte(), w, 16, rot=(0, math.pi / 2, 0))
            wheels.append(w)
    mast = node('mast', rv, (.15, -.28, .55))
    stick('mast_pole', (0, 0, 0), (0, 0, .5), .02, M_white(), mast, 10)
    hd = node('mast_head', mast, (0, 0, .52))
    rbox('cam_head', (.16, .08, .08), (0, 0, 0), M_white(), hd, .01)
    for s in (-1, 1): cyl(f'cam_eye{s}', .018, .02, (s * .04, -.04, 0), mat('SP_Lens', 0x1a2a3a, .4, .05, coat=1), hd, 16, rot=(math.pi / 2, 0, 0))
    arm = node('arm', rv, (-.15, -.38, .38))
    tube('arm_m', [Vector((0, 0, 0)), Vector((0, -.15, .05)), Vector((0, -.3, -.05)), Vector((0, -.35, -.15))], .015, M_satin(), arm, 8)
    rbox('drill', (.06, .06, .08), (0, -.35, -.2), M_blackmatte(), arm, .01)
    stick('antenna', (-.15, .2, .55), (-.15, .2, .75), .006, M_satin(), rv, 6)
    lathe('hga', [(0, 0), (.08, .01), (0, .012)], (-.15, .25, .62), M_white(), rv, 24).rotation_euler = (1.2, 0, 0)
    text_mesh('logo', 'KURO', .05, (.0, -.376, .42), mat('SP_Ink', 0x1a3a8a, 0, .4), rv, .001)
    sculpt('ground', [E((0, 0, -.02), 1, (1.1, 1.2, .03))] + [E((x, y, -.01), 1, (.12, .1, .05)) for x, y in ((.7, .6), (-.8, -.5), (.6, -.9))], rt, mat('SP_Mars', 0xb8603a, 0, .95, ntex='sand_nrm.jpg', nstr=2), .03, uv=.3)
    D = 3.0
    for w in wheels: clip(w, 'drive', 'rotation_euler', [(0, (0, 0, 0)), (D, (-4 * math.pi, 0, 0))], linear=True)
    clip(hd, 'drive', 'rotation_euler', [(0, (0, 0, -.6)), (1.5, (0, 0, .6)), (D, (0, 0, -.6))])

# ================================================================ 2. lunar lander
def lunar_lander(rt):
    ld = node('lander', rt, (0, 0, 0))
    oct_pts = [(math.cos(k * math.pi / 4 + math.pi / 8) * .55, math.sin(k * math.pi / 4 + math.pi / 8) * .55) for k in range(8)]
    stage = mesh_obj('descent', [(x, y, .5) for x, y in oct_pts] + [(x, y, 1.0) for x, y in oct_pts], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8)), tuple(range(15, 7, -1))], M_foil(), ld)
    uv_box(stage, .4)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        tube(f'leg{k}', [Vector((math.cos(a) * .5, math.sin(a) * .5, .8)), Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, .2)), Vector((math.cos(a) * 1.05, math.sin(a) * 1.05, .05))], .03, M_gold(), ld, 8)
        stick(f'strut{k}', (math.cos(a) * .55, math.sin(a) * .55, .5), (math.cos(a) * .85, math.sin(a) * .85, .4), .015, M_satin(), ld, 6)
        lathe(f'foot{k}', [(0, 0), (.15, .0), (.1, .06), (0, .07)], (math.cos(a) * 1.05, math.sin(a) * 1.05, 0), M_satin(), ld, 24)
    asc = node('ascent', ld, (0, 0, 1.0))
    rbox('cabin', (.9, .8, .6), (0, 0, .35), mat('SP_Cabin', 0xc8c8c2, .5, .4, ntex='rough_metal.jpg', nstr=.6), asc, .04)
    for s in (-1, 1): rbox(f'window{s}', (.15, .02, .2), (s * .2, -.41, .45), mat('SP_Window', 0x1a2a3a, .4, .05, coat=1), asc, .02, 2, (0, 0, s * .2))
    rbox('hatch', (.3, .02, .3), (0, -.41, .2), mat('SP_Hatch', 0xa8a8a2, .5, .4), asc, .02)
    for k in range(6): stick(f'rung{k}', (-.12, -.9, .25 + k * .1), (.12, -.9, .25 + k * .1), .008, M_satin(), ld, 6)
    for s in (-1, 1): stick(f'ladder_rail{s}', (s * .12, -1.0, .1), (s * .12, -.6, .9), .01, M_satin(), ld, 6)
    lathe('antenna_dish', [(0, 0), (.15, .03), (0, .035)], (.3, .2, 1.75), M_white(), ld, 24)
    stick('antenna_mast', (.3, .2, 1.6), (.3, .2, 1.75), .01, M_satin(), ld, 6)
    lathe('engine_bell', [(.08, 0), (.2, -.25), (.22, -.27), (.1, -.02)], (0, 0, .5), mat('SP_Bell', 0x3a3a3e, .8, .4), ld, 32, close_top=False, close_bot=False)
    fl = node('thrust', ld, (0, 0, .2))
    lathe('flame', [(0, 0), (.16, .02), (.08, -.3), (0, -.45)], (0, 0, 0), mat('SP_Thrust', 0xffc87a, 0, .5, emit=0xffa84a, emit_s=8, alpha=.6), fl, 24)
    text_mesh('flag_txt', 'KURO', .1, (.0, -.401, 1.65), mat('SP_Ink', 0x1a3a8a, 0, .4), ld, .002)
    D = 1.0
    clip(fl, 'thrust', 'scale', [(i * .1, (1 + .06 * math.sin(i * 2.7), 1 + .06 * math.sin(i * 2.7), 1 + .2 * math.sin(i * 3.3))) for i in range(11)])

# ================================================================ 3. space helmet
def space_helmet(rt):
    lathe('stand', [(0, 0), (.12, 0), (.11, .02), (.03, .03), (.025, .12), (0, .12)], (0, 0, 0), M_blackgloss(), rt, 32)
    hm = node('helmet', rt, (0, 0, .28))
    sphere('shell', .16, (0, 0, 0), M_white(), hm, 48, 24)
    torus('neck_ring', .12, .02, (0, 0, -.13), M_chrome(), hm, 40, 10)
    torus('visor_frame', .135, .012, (0, -.06, .01), M_white(), hm, 40, 8, (1.3, 0, 0))
    vs = node('visor', hm, (0, 0, .02))
    vm = mat('SP_Visor', 0xd8a838, 1, .05, coat=1)
    lathe('visor_m', [(math.sin(t) * .165, math.cos(t) * .165) for t in [.35 + i * .1 for i in range(13)]], (0, 0, 0), vm, vs, 40, close_top=False, close_bot=False).rotation_euler = (math.pi / 2, 0, 0)
    for s in (-1, 1): cyl(f'light{s}', .02, .03, (s * .13, -.04, .08), M_glow('SP_Light', 0xf6f8ff, 6), hm, 16, rot=(0, s * math.pi / 2, 0))
    rbox('patch', (.06, .005, .04), (.1, -.1, -.05), mat('SP_Patch', 0x1a3a8a, 0, .5), hm, .004, 2, (0, 0, -.6))
    text_mesh('patch_txt', 'KURO', .015, (.103, -.104, -.052), M_white(), hm, .0004, (math.pi / 2, 0, -.6))
    D = 2.0
    clip(vs, 'visor', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (-1.1, 0, 0)), (D, (-1.1, 0, 0))])
    rest(0)

# ================================================================ 4. radar dish
def radar_dish(rt):
    rbox('pad', (1.0, 1.0, .1), (0, 0, .05), mat('SP_Concrete', 0xb8b8b2, 0, .9, ntex='concrete_nrm.jpg'), rt, .02)
    cyl('pedestal', .15, .8, (0, 0, .1), M_white(), rt, 32)
    az = node('azimuth', rt, (0, 0, .9))
    rbox('yoke', (.5, .2, .1), (0, 0, .05), M_white(), az, .02)
    for s in (-1, 1): rbox(f'fork{s}', (.06, .2, .4), (s * .22, 0, .25), M_white(), az, .02)
    el = node('elevation', az, (0, 0, .4))
    lathe('dish', [(r, .3 * (r / 1.0) ** 2) for r in [i / 12 for i in range(13)]], (0, 0, 0), mat('SP_Dish', 0xf2f2ee, .2, .45), el, 48, close_top=False, close_bot=True).rotation_euler = (-(math.pi / 2 - .5), 0, 0)
    feed = node('feed', el, (0, 0, 0), (-(math.pi / 2 - .5), 0, 0))
    for k in range(3):
        a = k * 2.094
        stick(f'feed_strut{k}', (math.cos(a) * .9, math.sin(a) * .9, .25), (0, 0, .7), .01, M_satin(), feed, 6)
    cyl('feed_horn', .05, .1, (0, 0, .65), M_satin(), feed, 16)
    D = 6.0
    clip(az, 'scan', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)
    clip(el, 'scan', 'rotation_euler', [(i * .75, (.15 * math.sin(i * .8), 0, 0)) for i in range(9)])

# ================================================================ 5. re-entry capsule
def capsule_chutes(rt):
    cp = node('capsule', rt, (0, 0, .4))
    lathe('capsule_m', [(0, 0), (.45, .0), (.47, .05), (.25, .55), (.15, .62), (0, .62)], (0, 0, 0), mat('SP_Capsule', 0x2a2a2e, .3, .5, ntex='rough_metal.jpg', nstr=1), cp, 40)
    lathe('heatshield', [(0, -.08), (.42, -.02), (.47, .0), (0, .0)], (0, 0, 0), mat('SP_Shield', 0x5a3a24, 0, .8, ntex='sand_nrm.jpg', nstr=2), cp, 40)
    text_mesh('logo', 'KURO', .1, (0, -.37, .2), M_white(), cp, .002, (math.pi / 2 - .45, 0, 0))
    ch = node('chutes', cp, (0, 0, .62))
    cols = [(0xd81a1a, 0xf6f6f6), (0xf6f6f6, 0xd81a1a), (0xd81a1a, 0xf6f6f6)]
    for k in range(3):
        a = k * 2.094 + .3
        cx, cy, cz = math.cos(a) * .7, math.sin(a) * .7, 1.6
        cn = node(f'chute{k}', ch, (cx, cy, cz), (math.sin(a) * .3, -math.cos(a) * .3, 0))
        N = 12
        for j in range(N):
            a0, a1 = j * 2 * math.pi / N, (j + 1) * 2 * math.pi / N
            v = [(0, 0, .25)] + [(math.cos(a0) * .6 * t, math.sin(a0) * .6 * t, .25 - .35 * t * t) for t in (.5, 1)] + [(math.cos(a1) * .6 * t, math.sin(a1) * .6 * t, .25 - .35 * t * t) for t in (.5, 1)]
            mesh_obj(f'gore{k}{j}', v, [(0, 1, 3), (1, 2, 4, 3)], mat(f'SP_Chute{j % 2}', cols[k][j % 2], 0, .7, double=True), cn, smooth=True)
        for j in range(6):
            b = j * math.pi / 3
            tube(f'line{k}{j}', [Vector((cx + math.cos(b) * .58, cy + math.sin(b) * .58, cz - .1)), Vector((0, 0, 0))], .0025, mat('SP_Line', 0xf6f2e6, 0, .6), ch, 3)
    D = 3.0
    clip(cp, 'descend', 'rotation_euler', [(i * .375, (.05 * math.sin(i * .9), .04 * math.cos(i * .7), .05 * i)) for i in range(9)])
    clip(cp, 'descend', 'location', [(0, (0, 0, .6)), (D, (0, 0, .4))])

# ================================================================ 6. moon flag & bootprints
def moon_flag(rt):
    sculpt('ground', [E((0, 0, -.02), 1, (1.1, 1.0, .03))] + [E((x, y, .0), -1, (r, r, r * .4)) for x, y, r in ((.6, .5, .15), (-.7, -.4, .2), (.5, -.6, .1))], rt, M_regolith(), .025, uv=.3)
    stick('pole', (0, 0, -.05), (0, 0, 1.4), .012, M_satin(), rt, 10)
    stick('crossbar', (0, 0, 1.38), (.75, 0, 1.38), .008, M_satin(), rt, 8)
    fl = node('flag', rt, (0, 0, 1.38))
    W, H = .75, .5
    def fn(u, v): return (u * W, .03 * math.sin(u * 7) * u, -v * H)
    verts, faces, uvs = [], [], []
    nx, ny = 16, 8
    for j in range(ny + 1):
        for i in range(nx + 1): verts.append(fn(i / nx, j / ny))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    f = mesh_obj('flag_m', verts, faces, mat('SP_Flag', 0x1a3a8a, 0, .6, double=True), fl, smooth=True)
    text_mesh('flag_txt', 'KURO', .12, (.37, -.02, -.25), M_white(), fl, .001)
    for s in (-1, 1): text_mesh(f'star{s}', '*', .1, (.37 + s * .25, -.02, -.1), mat('SP_Star', 0xf2c21a, 0, .4), fl, .001)
    for k in range(6):
        x, y = -.3 + k * .12, -.3 + (k % 2) * .12
        for g in range(5): rbox(f'tread{k}{g}', (.08, .01, .006), (x, y - .08 + g * .04, .002), mat('SP_Tread', 0x6a6660, 0, .95), rt, .002, 1)
    D = 2.0
    clip(fl, 'ripple', 'scale', [(i * .25, (1, 1 + .8 * math.sin(i * 1.9), 1)) for i in range(9)])

# ================================================================ 7. space food tray
def space_food(rt):
    rbox('tray', (.5, .35, .02), (0, 0, .01), mat('SP_Tray', 0xc8ccd2, .6, .35), rt, .006)
    for s in (-1, 1): rbox(f'velcro{s}', (.08, .03, .003), (s * .15, -.12, .021), mat('SP_Velcro', 0x2a2a2e, 0, .9), rt, .001, 1)
    pouches = []
    cols = [0xd81a1a, 0xf2c21a, 0x2ac86a, 0x1a6ad8]
    labels = ['KIMCHI', 'RAMEN', 'BIBIM', 'JUICE']
    for k, (c, l) in enumerate(zip(cols, labels)):
        p = node(f'pouch{k}', rt, (-.18 + k * .12, .03, .1 + (k % 2) * .05))
        sculpt(f'pouch_m{k}', [E((0, 0, 0), 1, (.045, .012, .07))], p, mat('SP_Pouch', 0xe8ecf0, .5, .35), .003, uv=.05)
        rbox(f'pouch_lbl{k}', (.06, .002, .04), (0, -.013, 0), mat(f'SP_Lbl{k}', c, 0, .4), p, .002)
        text_mesh(f'pouch_txt{k}', l, .009, (0, -.0145, 0), M_white(), p, .0002)
        cyl(f'straw_cap{k}', .006, .02, (0, 0, .07), M_white(), p, 12)
        pouches.append(p)
    cyl('tube_food', .014, .14, (.15, -.06, .035), mat('SP_TubeFood', 0xe8ecf0, .6, .3), rt, 16, rot=(0, math.pi / 2, .3))
    cyl('tube_cap', .008, .02, (.22, -.04, .035), M_white(), rt, 12, rot=(0, math.pi / 2, .3))
    for k in range(4): sphere(f'floating_crumb{k}', .006, (-.1 + k * .07, .1, .2 + k * .02), mat('SP_Crumb', 0xc8883a, 0, .7), rt, 8, 6)
    D = 4.0
    for k, p in enumerate(pouches):
        x, y, z = p.location
        clip(p, 'float', 'location', [(i * .5, (x + .01 * math.sin(i + k), y, z + .03 * math.sin(i * .8 + k))) for i in range(9)])
        clip(p, 'float', 'rotation_euler', [(i * .5, (.2 * math.sin(i * .6 + k), .3 * math.sin(i * .5 + k), .2 * math.cos(i * .4 + k))) for i in range(9)])

# ================================================================ 8. asteroid
def asteroid(rt):
    rk = node('rock', rt, (0, 0, .6))
    rnd = random.Random(9)
    el = [E((0, 0, 0), 1, (.5, .38, .35))] + [E((rnd.uniform(-.35, .35), rnd.uniform(-.25, .25), rnd.uniform(-.25, .25)), 1, (rnd.uniform(.15, .3),) * 3) for k in range(8)]
    for k in range(9):
        th = rnd.uniform(0, 2 * math.pi); ph = rnd.uniform(-1.2, 1.2)
        el.append(E((math.cos(th) * math.cos(ph) * .5, math.sin(th) * math.cos(ph) * .38, math.sin(ph) * .35), -1, (rnd.uniform(.06, .12),) * 3))
    sculpt('rock_m', el, rk, mat('SP_Rock', 0x6a625a, 0, .9, ntex='concrete_nrm.jpg', nstr=2.5), .015, uv=.2)
    for k in range(6): sphere(f'ore{k}', .02, (rnd.uniform(-.3, .3), -.33 + rnd.uniform(0, .05), rnd.uniform(-.2, .2)), mat('SP_Ore', 0x5ac8f0, .4, .2, emit=0x3a9ad8, emit_s=.6), rk, 8, 6)
    D = 8.0
    clip(rk, 'tumble', 'rotation_euler', [(0, (0, 0, 0)), (D, (1.2, 2 * math.pi, .6))], linear=True)

# ================================================================ 9. comet
def comet(rt):
    cm = node('comet', rt, (0, 0, .8), (0, -.3, 0))
    sculpt('nucleus', [E((0, 0, 0), 1, (.12, .1, .1)), E((.05, .03, .03), 1, (.07, .07, .06))], cm, mat('SP_Ice', 0xb8c8d0, 0, .6, ntex='concrete_nrm.jpg', nstr=2), .008, uv=.1)
    sphere('coma', .3, (0, 0, 0), mat('SP_Coma', 0xa8e0ff, 0, .5, emit=0x8ad0ff, emit_s=1.5, alpha=.15), cm, 24, 12)
    tl = node('tail', cm, (0, 0, 0))
    for k, (r, L, c, a) in enumerate(((.25, 2.2, 0x8ad0ff, .12), (.15, 2.8, 0xf6faff, .18), (.08, 1.8, 0xf2e0a0, .2))):
        lathe(f'tail{k}', [(r * (1 - t) ** .5 + .02, t * L) for t in [i / 10 for i in range(11)]], (0, 0, 0), mat(f'SP_Tail{k}', c, 0, .5, emit=c, emit_s=2, alpha=a, double=True), tl, 24, close_top=False, close_bot=False).rotation_euler = (0, math.pi / 2 + k * .08, 0)
    D = 2.0
    clip(tl, 'glow', 'scale', [(i * .25, (1 + .05 * math.sin(i * 2), 1 + .08 * math.sin(i * 1.7), 1 + .08 * math.cos(i * 1.5))) for i in range(9)])
    clip(cm, 'glow', 'rotation_euler', [(i * .25, (.03 * math.sin(i), -.3, .03 * math.cos(i))) for i in range(9)])

# ================================================================ 10. mars habitat
def mars_habitat(rt):
    sculpt('ground', [E((0, 0, -.03), 1, (2.0, 1.8, .04))], rt, mat('SP_Mars', 0xb8603a, 0, .95, ntex='sand_nrm.jpg', nstr=2), .05, uv=.4)
    lathe('dome', [(1.0 * math.cos(t), 1.0 * math.sin(t)) for t in [i * math.pi / 2 / 16 for i in range(17)]], (0, 0, 0), M_white(), rt, 48, close_top=True, close_bot=False)
    for k in range(8):
        a = k * math.pi / 4
        tube(f'rib{k}', [Vector((math.cos(a) * math.cos(t) * 1.005, math.sin(a) * math.cos(t) * 1.005, math.sin(t) * 1.005)) for t in [i * math.pi / 2 / 10 for i in range(11)]], .015, M_satin(), rt, 6)
    for k in range(6):
        a = k * math.pi / 3 + .3
        w = rbox(f'window{k}', (.22, .04, .12), (math.cos(a) * .9, math.sin(a) * .9, .42), mat('SP_HabWin', 0x1a2a3a, 0, .1, emit=0xffd08a, emit_s=1.5), rt, .03, 2, (0, 0, a + math.pi / 2))
        w.rotation_euler = (math.pi / 2 - .45, 0, a + math.pi / 2); w.rotation_mode = 'ZXY'
    tun = node('airlock', rt, (0, -1.0, 0))
    lathe('airlock_m', [(0, 0), (.35, 0), (.35, .6), (0, .6)], (0, 0, .35), M_white(), tun, 32).rotation_euler = (math.pi / 2, 0, 0)
    dr = node('airlock_door', tun, (0, -.6, .35))
    cyl('door_m', .3, .03, (0, 0, 0), mat('SP_Door', 0xc8c8c2, .5, .4), dr, 32, rot=(math.pi / 2, 0, 0))
    rbox('door_stripe', (.5, .035, .06), (0, -.01, 0), mat('SP_Warn', 0xf2c21a, 0, .4), dr, .01)
    for k in range(2): solar(f'array{k}', .6, .4, (1.6 + k * .7, .4, .35), rt, (math.pi / 2 - .5, 0, 0), (4, 3))
    for k in range(2): stick(f'array_post{k}', (1.6 + k * .7, .4, 0), (1.6 + k * .7, .4, .3), .02, M_satin(), rt, 6)
    stick('mast', (-.8, .6, .7), (-.8, .6, 1.5), .015, M_satin(), rt, 6)
    bc = node('beacon', rt, (-.8, .6, 1.52))
    sphere('beacon_m', .04, (0, 0, 0), M_glow('SP_Beacon', 0xff2a1a, 10), bc, 12, 8)
    D = 2.0
    clip(dr, 'cycle', 'location', [(0, (0, -.6, .35)), (.5, (0, -.6, .35)), (1.2, (.55, -.6, .35)), (D, (.55, -.6, .35))])
    clip(bc, 'cycle', 'scale', [(0, (1, 1, 1)), (.45, (1, 1, 1)), (.5, (.01, .01, .01)), (.95, (.01, .01, .01)), (1.0, (1, 1, 1)), (1.45, (1, 1, 1)), (1.5, (.01, .01, .01)), (D, (.01, .01, .01))], linear=True)
    rest(1.5)

# ================================================================ 11. cubesat
def cubesat(rt):
    cs = node('cubesat', rt, (0, 0, .25))
    rbox('frame', (.1, .1, .2), (0, 0, 0), M_satin(), cs, .004)
    for s in (-1, 1):
        rbox(f'side_cells{s}', (.088, .002, .18), (0, s * .051, 0), M_panel(), cs, .001)
        rbox(f'side_cells_x{s}', (.002, .088, .18), (s * .051, 0, 0), M_panel(), cs, .001)
    panels = []
    for k, (x, y, rz) in enumerate(((.05, 0, 0), (-.05, 0, math.pi), (0, .05, math.pi / 2), (0, -.05, -math.pi / 2))):
        h = node(f'hinge{k}', cs, (x, y, -.1), (0, 0, rz))
        p = node(f'panel{k}', h, (0, 0, 0))
        rbox(f'panel_m{k}', (.003, .095, .2), (0, 0, .1), M_panel(), p, .001)
        rbox(f'panel_back{k}', (.001, .095, .2), (-.0015, 0, .1), M_foil(), p, .0005, 1)
        panels.append(p)
    stick('ant', (0, 0, .1), (0, 0, .25), .002, M_satin(), cs, 4)
    text_mesh('logo', 'KURO-1', .012, (0, -.0525, .07), M_white(), cs, .0003)
    D = 2.0
    for k, p in enumerate(panels):
        clip(p, 'deploy', 'rotation_euler', [(0, (0, 0, 0)), (.3 + k * .1, (0, 0, 0)), (1.2 + k * .1, (0, math.pi / 2 + .1, 0)), (D, (0, math.pi / 2 + .1, 0))])
    clip(cs, 'deploy', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, .6))], linear=True)
    rest(2.0)

# ================================================================ 12. planetarium star projector
def star_projector(rt):
    for s in (-1, 1): stick(f'leg{s}', (s * .35, 0, 0), (s * .25, 0, .9), .03, M_blackgloss(), rt, 10)
    stick('base_bar', (-.35, 0, .02), (.35, 0, .02), .03, M_blackgloss(), rt, 10)
    pj = node('projector', rt, (0, 0, .9))
    stick('axis', (-.6, 0, 0), (.6, 0, 0), .05, M_blackgloss(), pj, 16)
    rnd = random.Random(1)
    for s in (-1, 1):
        g = node(f'globe{s}', pj, (s * .5, 0, 0))
        sphere(f'ball{s}', .22, (0, 0, 0), mat('SP_Proj', 0x2a2a30, .7, .3), g, 40, 20)
        for k in range(36):
            th = rnd.uniform(0, 2 * math.pi); ph = rnd.uniform(-1.3, 1.3)
            d = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph)))
            c = cyl(f'lens{s}{k}', .018, .02, tuple(d * .215), M_glow('SP_StarLens', 0xd8e8ff, 5), g, 12)
            c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    D = 8.0
    clip(pj, 'turn', 'rotation_euler', [(0, (0, 0, 0)), (D, (2 * math.pi, 0, .3))], linear=True)

for _k in ('mars_rover', 'lunar_lander', 'space_helmet', 'radar_dish', 'capsule_chutes', 'moon_flag', 'space_food', 'asteroid', 'comet', 'mars_habitat',
           'cubesat', 'star_projector'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('mars_rover', 'lunar_lander', 'space_helmet', 'radar_dish', 'capsule_chutes', 'moon_flag', 'space_food', 'asteroid',
                                            'comet', 'mars_habitat', 'cubesat', 'star_projector')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
