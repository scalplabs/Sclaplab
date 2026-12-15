"""Set A2: aquarium 'KURO AQUA' (original design), walk-in: glass entrance with a wave canopy and a whale-tail fountain,
lobby with a floor-to-ceiling jellyfish column and a hanging whale sculpture, a dark gallery facing a 32 m ocean
window, six small reef tanks, and a U-shaped acrylic tunnel (~70 m) through the big ocean tank. Inside the tank:
a shark, a manta ray, a sea turtle, three fish schools, kelp, rocks, brain/branch corals, sea fans, anemones, light rays.
Clips: 'illuminate' (lobby/gallery lights, signs, jelly column, tank light), 'open' (entrance doors),
'swim' (all animals; 30 s loop), 'pulse' (jellyfish), 'sway' (kelp), 'spray' (fountain),
'flythrough' (32 s: plaza -> doors open -> lobby under the whale -> gallery facing the ocean window -> into the tunnel,
shark overhead -> along the back of the tank under the manta).
Props also exported alone: ka_shark ('swim'), ka_manta_ray ('swim'), ka_sea_turtle ('swim'), ka_fish_school ('swim'),
ka_jellyfish ('pulse'), ka_clownfish, ka_reef_patch, ka_kelp ('sway'), ka_jellyfish_column ('pulse'),
ka_whale_sculpture, ka_reef_tank ('swim').
run: python3 a_set_aquarium.py [name ...]"""
from lm_common import *

U = math.pi / 2
LOOP = 30.0
CONCA = lambda: mat('AqConcrete', 0xdedbd5, 0, .7)
WALLD = lambda: mat('AqWallDark', 0x16233a, 0, .8)
FLOORA = lambda: mat('AqFloor', 0x5f6b78, .1, .25, coat=.4)
CARPETA = lambda: mat('AqCarpet', 0x1c2c4a, 0, .95)
WOODA = lambda: mat('AqWood', 0x9a6a3e, 0, .5, coat=.2)
STEELA = lambda: mat('AqSteel', 0xb7bdc4, .9, .3)
DARKA = lambda: mat('AqDark', 0x202328, .5, .5)
CLEARA = lambda: mat('AqClear', 0xe8f4f8, 0, .02, transm=1.0, ior=1.45)
ACRYL = lambda: mat('AqAcrylic', 0xd8eef6, 0, .03, transm=1.0, ior=1.33, double=True)
DEEP = lambda: mat('AqDeepWater', 0x0b3e6e, 0, .9, emit=0x0d4f8c, emit_s=.7)
SAND = lambda: mat('AqSand', 0xd8c79c, 0, .9)
ROCK = lambda: mat('AqRock', 0x5b5f63, 0, .9)
SURF = lambda: M_glow('AqSurface', 0x4fb4e6, 1.0)
RAYS = lambda: mat('AqLightRay', 0xbff0ff, 0, .5, emit=0xbff0ff, emit_s=.8, alpha=.06, double=True)
PANEL = lambda: M_glow('AqPanel', 0xdff2ff, 4)
SIGNA = lambda: M_glow('AqSign', 0x7fe3ff, 6)
JELLYL = lambda: M_glow('AqJellyLight', 0xb46cff, 5)
FIN = lambda col: mat(f'AqFin{col:06x}', col, 0, .4, double=True)

def tri(name, pts, m, parent): return mesh_obj(name, pts, [(0, 1, 2)], m, parent)
def quad(name, pts, m, parent): return mesh_obj(name, pts, [(0, 1, 2, 3)], m, parent)

def eyes(prefix, parent, x, y, z, r):
    for s in (-1, 1):
        sphere(f'{prefix}_eye{s}', r, (s * x, y, z), mat('AqEyeWhite', 0xf4f4f0, 0, .3), parent, 10, 8)
        sphere(f'{prefix}_pupil{s}', r * .6, (s * (x + r * .55), y + r * .15, z), mat('AqPupil', 0x0c0c10, 0, .1, coat=1), parent, 10, 8)

# ------------------------------------------------------------------ animals (all face +y)
def fish(rt, L=.25, col=0xc0c8d0, belly=0xf2f4f6, stripes=None, deep=.5, tail_col=None):
    b = mat(f'AqFish{col:06x}', col, .35 if col == 0xc0c8d0 else 0, .3, coat=.5)
    sphere('fi_body', L / 2, (0, 0, 0), b, rt, 14, 10, (.32, 1, deep))
    sphere('fi_belly', L / 2 * .95, (0, .02 * L, -.08 * L), mat(f'AqBelly{belly:06x}', belly, 0, .35), rt, 12, 8, (.3, .9, deep * .8))
    f = FIN(tail_col or col)
    tri('fi_tail_u', [(0, -.42 * L, 0), (0, -.72 * L, .26 * L), (0, -.6 * L, .02 * L)], f, rt)
    tri('fi_tail_d', [(0, -.42 * L, 0), (0, -.6 * L, -.02 * L), (0, -.72 * L, -.24 * L)], f, rt)
    tri('fi_dorsal', [(0, .12 * L, .2 * L * deep * 2), (0, -.2 * L, .38 * L * deep * 2), (0, -.3 * L, .16 * L * deep * 2)], f, rt)
    for s in (-1, 1):
        tri(f'fi_pect{s}', [(s * .12 * L, .14 * L, -.05 * L), (s * .26 * L, .0, -.12 * L), (s * .12 * L, .04 * L, -.1 * L)], f, rt)
    if stripes:
        for k, y in enumerate(stripes):
            sphere(f'fi_stripe{k}', L / 2 * 1.02, (0, 0, 0), mat('AqStripeWhite', 0xffffff, 0, .35), rt, 14, 10, (.33, .08, deep * 1.02)).location.y = y * L
    eyes('fi', rt, .13 * L, .32 * L, .05 * L, .05 * L)

def clownfish(rt): fish(rt, .11, 0xff7a1c, 0xff8a30, stripes=(.25, 0.0, -.3), deep=.55, tail_col=0xff7a1c)

def shark(rt, L=3.4):
    grey = mat('AqSharkGrey', 0x6f7d8a, 0, .45, coat=.2)
    white = mat('AqSharkBelly', 0xe9ecef, 0, .5)
    body = node('sk_body_n', rt)
    sphere('sk_body', L / 2, (0, 0, 0), grey, body, 28, 16, (.2, 1, .23))
    sphere('sk_belly', L / 2 * .97, (0, .02, -.06), white, body, 24, 14, (.18, .96, .18))
    sphere('sk_snout', L * .13, (0, L * .42, .0), grey, body, 16, 10, (.85, 1.3, .7))
    for s in (-1, 1):
        for k in range(5): box(f'sk_gill{s}{k}', (.01, .012, .14), (s * L * .095, L * .27 - k * .05, -.01), mat('AqGill', 0x3a434c, 0, .6), body)
        tri(f'sk_pect{s}', [(s * L * .08, L * .2, -.12), (s * L * .32, L * .02, -.3), (s * L * .08, L * .06, -.12)], grey, body)
    eyes('sk', body, L * .085, L * .38, .06, .035)
    tri('sk_dorsal', [(0, L * .14, L * .1), (0, -L * .05, L * .32), (0, -L * .1, L * .09)], grey, body)
    tri('sk_dorsal2', [(0, -L * .3, L * .06), (0, -L * .36, L * .13), (0, -L * .38, L * .05)], grey, body)
    tail = node('sk_tail', rt, (0, -L * .38, 0))
    sphere('sk_peduncle', L * .1, (0, -L * .05, 0), grey, tail, 14, 8, (.5, 1.4, .6))
    tri('sk_caudal_u', [(0, -L * .1, 0), (0, -L * .26, L * .22), (0, -L * .2, 0)], grey, tail)
    tri('sk_caudal_d', [(0, -L * .1, 0), (0, -L * .2, 0), (0, -L * .2, -L * .12)], grey, tail)
    clip(tail, 'swim', 'rotation_euler', cyck(LOOP, [(0, 0, .3 * math.sin(2 * math.pi * k / 30 * 12)) for k in range(30)]))
    clip(body, 'swim', 'rotation_euler', cyck(LOOP, [(0, 0, -.06 * math.sin(2 * math.pi * k / 30 * 12)) for k in range(30)]))

def manta(rt, W=4.0):
    top = mat('AqMantaTop', 0x2d3238, 0, .5, coat=.2)
    bot = mat('AqMantaBelly', 0xe8e6e0, 0, .5)
    sphere('mt_body', W * .2, (0, 0, 0), top, rt, 24, 12, (1, 1.3, .3))
    sphere('mt_belly', W * .19, (0, 0, -.03), bot, rt, 22, 10, (1, 1.25, .27))
    for s in (-1, 1):
        wg = node(f'mt_wing{s}', rt, (s * W * .15, 0, 0))
        mesh_obj(f'mt_wing_t{s}', [(0, W * .2, .03), (s * W * .35, -W * .02, .0), (0, -W * .22, .02), (0, W * .2, -.04), (s * W * .35, -W * .02, -.02), (0, -W * .22, -.03)],
                 [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2)], top, wg)
        cyl(f'mt_horn{s}', .07, W * .14, (s * W * .07, W * .24, 0), top, rt, 10, r2=.03, rot=(-U + .2, 0, 0))
        clip(wg, 'swim', 'rotation_euler', cyck(LOOP, [(0, -s * .45 * math.sin(2 * math.pi * k / 30 * 6), 0) for k in range(30)]))
    stick('mt_tail', (0, -W * .2, 0), (0, -W * .55, .02), .025, top, rt, 6)
    eyes('mt', rt, W * .14, W * .2, .03, .04)

def turtle(rt, L=1.1):
    shell = mat('AqShell', 0x6b5a32, 0, .45, coat=.4)
    skin = mat('AqTurtleSkin', 0x8a8a5a, 0, .6)
    sphere('tu_shell', L / 2, (0, 0, .04), shell, rt, 20, 12, (.75, 1, .3))
    sphere('tu_plastron', L / 2 * .95, (0, 0, 0), mat('AqPlastron', 0xd8c890, 0, .6), rt, 18, 10, (.7, .95, .16))
    for k in range(6):
        a = 2 * math.pi * k / 6
        sphere(f'tu_scute{k}', L * .12, (L * .22 * math.cos(a), L * .28 * math.sin(a), .16), mat('AqScute', 0x7d6a3e, 0, .45, coat=.4), rt, 10, 6, (1, 1, .25))
    sphere('tu_scute_c', L * .13, (0, 0, .2), mat('AqScute', 0x7d6a3e, 0, .45, coat=.4), rt, 10, 6, (1, 1.3, .25))
    sphere('tu_head', L * .13, (0, L * .58, .03), skin, rt, 14, 10, (.85, 1.2, .8))
    eyes('tu', rt, L * .08, L * .66, .07, .02)
    for s in (-1, 1):
        fn = node(f'tu_flipper{s}', rt, (s * L * .3, L * .18, 0))
        sphere(f'tu_flip{s}', L * .3, (s * L * .22, -L * .05, 0), skin, fn, 12, 8, (1, .35, .1)).rotation_euler = (0, 0, s * -.5)
        clip(fn, 'swim', 'rotation_euler', cyck(LOOP, [(0, -s * .5 * math.sin(2 * math.pi * k / 30 * 8), 0) for k in range(30)]))
        sphere(f'tu_rear{s}', L * .12, (s * L * .25, -L * .38, 0), skin, rt, 10, 8, (1, .6, .25))

def orbit(name, parent, center, R, z, period, fn, ccw=True, tilt=0.0, phase=0.0, **kw):
    """node at center rotating about z; animal at (R,0) facing the tangent"""
    o = node(name, parent, (center[0], center[1], z), (0, 0, phase))
    a = node(name + '_animal', o, (R, 0, 0), (tilt, 0, 0 if ccw else math.pi))
    fn(a, **kw)
    sgn = 1 if ccw else -1
    clip(o, 'swim', 'rotation_euler', [(0, (0, 0, phase)), (LOOP, (0, 0, phase + sgn * 2 * math.pi * LOOP / period))], linear=True)
    return o

def school(rt, n=40, R=3.0, spread=.9, L=.22, col=0xc0c8d0, seed=1, ccw=True, **kw):
    """fish in a torus-shaped cloud around the node, all heading along the circle"""
    random.seed(seed)
    for k in range(n):
        a = 2 * math.pi * k / n + random.uniform(-.08, .08)
        r = R + random.uniform(-spread, spread); z = random.uniform(-spread, spread) * .7
        f = node(f'sc_fish{k}', rt, (r * math.cos(a), r * math.sin(a), z), (random.uniform(-.1, .1), 0, a + (0 if ccw else math.pi)))
        fish(f, L * random.uniform(.85, 1.15), col, **kw)

def school_prop(rt):
    s = node('fs_orbit', rt, (0, 0, 1.5)); school(s, 36, 2.0, .6)
    clip(s, 'swim', 'rotation_euler', [(0, (0, 0, 0)), (LOOP, (0, 0, 2 * math.pi * 2))], linear=True)

def jellyfish(rt, R=.18, col=0xf2a6ff, ph=0.0):
    m = mat(f'AqJelly{col:06x}', col, 0, .15, emit=col, emit_s=1.2, alpha=.55, double=True)
    bell = node('jf_bell', rt)
    lathe('jf_bell_m', [(0, R * .9), (R * .55, R * .82), (R * .9, R * .5), (R, R * .1), (R * .92, 0), (R * .7, R * .1), (0, R * .35)], (0, 0, 0), m, bell, 24)
    for k in range(4): torus(f'jf_gonad{k}', R * .2, R * .05, (R * .35 * math.cos(k * U), R * .35 * math.sin(k * U), R * .45), m, bell, 12, 6)
    tm = mat(f'AqTentacle{col:06x}', col, 0, .2, emit=col, emit_s=.8, alpha=.5, double=True)
    random.seed(int(col) % 97)
    for k in range(10):
        a = 2 * math.pi * k / 10; r = R * .85
        pts = [Vector((r * math.cos(a), r * math.sin(a), 0))]
        for j in range(1, 7):
            pts.append(Vector((r * math.cos(a) * (1 - j * .05) + .02 * math.sin(j + k), r * math.sin(a) * (1 - j * .05), -R * .55 * j)))
        tube(f'jf_tent{k}', pts, .006, tm, rt, 5)
    for k in range(4):
        pts = [Vector((0, 0, R * .2)), Vector((.02 * math.cos(k), .02 * math.sin(k), -R)), Vector((.05 * math.cos(k), .05 * math.sin(k), -R * 2.2))]
        tube(f'jf_arm{k}', pts, .02, m, rt, 6)
    clip(bell, 'pulse', 'scale', cyck(2.0, [(1 + .12 * math.sin(2 * math.pi * (k / 12 + ph)), 1 + .12 * math.sin(2 * math.pi * (k / 12 + ph)), 1 - .15 * math.sin(2 * math.pi * (k / 12 + ph))) for k in range(12)]))
    clip(rt, 'pulse', 'location', cyck(2.0, [(rt.location.x, rt.location.y, rt.location.z + .05 * math.sin(2 * math.pi * (k / 12 + ph))) for k in range(12)])) if rt.parent else None

def jellyfish_prop(rt):
    j = node('jp', rt, (0, 0, .7)); jellyfish(j, .25)

# ------------------------------------------------------------------ reef pieces
CORALS = [0xff6f61, 0xffa94d, 0xb46cff, 0xff9ec7, 0x6fd3c7, 0xf2d24a]
def branch_coral(rt, col, h=.6, seed=1, depth=3):
    random.seed(seed); m = mat(f'AqCoral{col:06x}', col, 0, .55)
    def grow(p, d, L, dep, k):
        q = p + d * L
        stick(f'bc_{k}', tuple(p), tuple(q), .03 * (dep + 1) / 3 + .01, m, rt, 6)
        if dep == 0:
            sphere(f'bc_tip{k}', .03, tuple(q), m, rt, 6, 4); return
        for j in range(2 if dep < 3 else 3):
            nd = (d + Vector((random.uniform(-.6, .6), random.uniform(-.6, .6), random.uniform(.1, .5)))).normalized()
            grow(q, nd, L * .72, dep - 1, f'{k}{j}')
    grow(Vector((0, 0, 0)), Vector((0, 0, 1)), h * .4, depth, 'r')

def brain_coral(rt, R=.35, col=0xc8a24a):
    m = mat(f'AqBrain{col:06x}', col, 0, .7)
    sphere('br_dome', R, (0, 0, 0), m, rt, 24, 14, (1, 1, .65))
    for k in range(7):
        torus(f'br_groove{k}', R * (.2 + .12 * k), .012, (0, 0, R * .62 * math.sqrt(max(0, 1 - (.2 + .12 * k) ** 2))), mat('AqBrainGroove', 0x8a6a2a, 0, .8), rt, 32, 4)

def sea_fan(rt, H=.9, col=0xb43a6a):
    m = mat(f'AqFan{col:06x}', col, 0, .6, double=True)
    random.seed(5)
    for k in range(9):
        a = -1.0 + k * .25
        pts = [Vector((0, 0, 0))]
        for j in range(1, 6):
            pts.append(Vector((math.sin(a) * H * .18 * j + random.uniform(-.02, .02), random.uniform(-.02, .02), H * .19 * j * math.cos(a * .6))))
        tube(f'sf_branch{k}', pts, .012, m, rt, 5)
    for j in range(1, 5):
        pts = [Vector((math.sin(-1 + k * .25) * H * .18 * j, 0, H * .19 * j * math.cos((-1 + k * .25) * .6))) for k in range(9)]
        tube(f'sf_web{j}', pts, .006, m, rt, 4)

def anemone(rt, R=.18, col=0x9be08a):
    m = mat(f'AqAnemone{col:06x}', col, 0, .5)
    cyl('an_foot', R * .7, R * .6, (0, 0, 0), mat('AqAnemoneBase', 0xd86a7a, 0, .6), rt, 16, r2=R * .9)
    for k in range(28):
        a = 2 * math.pi * k / 28 * 3.1; r = R * (.25 + .7 * (k / 28))
        p0 = Vector((r * math.cos(a), r * math.sin(a), R * .6)); p1 = p0 + Vector((math.cos(a) * .05, math.sin(a) * .05, R * .9))
        stick(f'an_t{k}', tuple(p0), tuple(p1), .012, m, rt, 5)
        sphere(f'an_tip{k}', .018, tuple(p1), mat('AqAnemoneTip', 0xfff07a, 0, .5), rt, 6, 4)

def kelp(rt, H=6.0, seed=1):
    random.seed(seed); m = mat('AqKelp', 0x6b7a2a, 0, .6, double=True)
    sw = node('kp_sway', rt)
    pts = [Vector((math.sin(j * .7 + seed) * .15, math.cos(j * .5) * .08, H * j / 12)) for j in range(13)]
    tube('kp_stipe', pts, .03, m, sw, 6)
    for j in range(2, 13):
        p = pts[j]
        for s in (-1, 1):
            a = random.uniform(0, 6.28)
            quad(f'kp_blade{j}{s}', [tuple(p), tuple(p + Vector((s * .35 * math.cos(a), .35 * math.sin(a), .25))), tuple(p + Vector((s * .45 * math.cos(a), .45 * math.sin(a), .55))),
                                    tuple(p + Vector((0, 0, .3)))], m, sw)
        sphere(f'kp_float{j}', .045, tuple(p + Vector((0, 0, .02))), m, sw, 8, 6)
    ph = random.uniform(0, 6.28)
    clip(sw, 'sway', 'rotation_euler', cyck(6.0, [(.08 * math.sin(2 * math.pi * k / 12 + ph), .06 * math.cos(2 * math.pi * k / 12 + ph), 0) for k in range(12)]))

def reef_patch(rt, R=2.0, seed=4, n=14):
    random.seed(seed)
    rocks('rp_rock', rt, 8, .25, .6, 0, R * .8, 0, seed, ROCK())
    for k in range(n):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(.2, R)
        p = (r * math.cos(a), r * math.sin(a), 0); kind = k % 4
        if kind == 0: place(branch_coral, rt, f'rp_branch{k}', p, sc=random.uniform(.8, 1.3), col=CORALS[k % 6], seed=seed * 10 + k)
        elif kind == 1: place(brain_coral, rt, f'rp_brain{k}', p, sc=random.uniform(.7, 1.2))
        elif kind == 2: place(sea_fan, rt, f'rp_fan{k}', p, rz=random.uniform(0, 3), col=(0xb43a6a, 0xff8a3a, 0x8a4fd8)[k % 3])
        else: place(anemone, rt, f'rp_anem{k}', p, sc=random.uniform(.8, 1.4), col=(0x9be08a, 0xff9ec7, 0x7ad0ff)[k % 3])

def reef_prop(rt):
    cyl('rpp_sand', 2.4, .1, (0, 0, -.1), SAND(), rt, 48); reef_patch(rt)

def kelp_prop(rt): kelp(rt, 4.0)

# ------------------------------------------------------------------ tanks, column, sculpture
def reef_tank(rt, W=3.0, H=1.6, D=1.2, kind=0):
    """wall tank, glass front at y=0 facing -y, bottom at z .8"""
    z0 = .8
    box('rt_cabinet', (W + .4, D + .3, z0), (0, D / 2, z0 / 2), WALLD(), rt)
    box('rt_back', (W, .1, H), (0, D + .05, z0 + H / 2), DEEP(), rt)
    for s in (-1, 1): box(f'rt_side{s}', (.1, D, H), (s * (W / 2 + .05), D / 2, z0 + H / 2), DEEP(), rt)
    box('rt_sand', (W, D, .12), (0, D / 2, z0 + .06), SAND(), rt)
    box('rt_glass', (W, .04, H), (0, 0, z0 + H / 2), CLEARA(), rt)
    box('rt_light', (W, D, .08), (0, D / 2, z0 + H + .04), PANEL(), rt)
    box('rt_frame_top', (W + .4, D + .3, .5), (0, D / 2, z0 + H + .33), WALLD(), rt)
    box('rt_label', (.6, .03, .3), (W / 2 - .3, -.18, z0 - .3), mat('AqLabel', 0xe8eef4, 0, .5), rt)
    rocks('rt_rock', rt, 5, .1, .22, .1, W * .4, z0 + .1, kind + 3, ROCK(), 0, D * .6)
    sw = node('rt_swim', rt, (0, D / 2, z0 + H * .55))
    if kind == 0:
        place(anemone, rt, 'rt_anem', (-.6, D * .5, z0 + .12), sc=1.6)
        for k in range(4): place(clownfish, sw, f'rt_clown{k}', (.5 * math.cos(k * 1.6), .3 * math.sin(k * 1.6), -.25 + .1 * k), rz=k * 1.6 + U)
    elif kind == 1:
        place(branch_coral, rt, 'rt_coral', (.5, D * .6, z0 + .12), col=0xffa94d, seed=3)
        for k in range(5): place(fish, sw, f'rt_tang{k}', (.6 * math.cos(k * 1.25), .3 * math.sin(k * 1.25), -.2 + .08 * k), rz=k * 1.25 + U, L=.2, col=0x2b6fe0, belly=0x2b6fe0, tail_col=0xf2d24a, deep=.7)
    elif kind == 2:
        for k in range(5): place(kelp, rt, f'rt_seagrass{k}', (-1.2 + k * .6, D * .7, z0 + .1), sc=.22, seed=k)
        for k in range(6): place(fish, sw, f'rt_gold{k}', (.6 * math.cos(k), .3 * math.sin(k), -.1 + .06 * k), rz=k + U, L=.14, col=0xf2c12e, belly=0xf6d870)
    else:
        for k in range(3): place(jellyfish, sw, f'rt_jelly{k}', (-.8 + k * .8, 0, -.1 + .15 * k), R=.12, col=(0xf2a6ff, 0x9fe0ff, 0xffc0a0)[k], ph=k * .3)
    clip(sw, 'swim', 'rotation_euler', [(0, (0, 0, 0)), (LOOP, (0, 0, 2 * math.pi * 3))], linear=True) if kind < 3 else None

def reef_tank_prop(rt): reef_tank(rt, kind=0)

def jelly_column(rt, R=1.6, H=8.0, glow=True):
    cyl('jc_base', R + .3, .6, (0, 0, 0), WALLD(), rt, 48)
    cyl('jc_top', R + .3, .5, (0, 0, H - .5), WALLD(), rt, 48)
    cyl('jc_back', .35, H - 1.1, (0, 0, .6), mat('AqJellyCore', 0x1a0d36, 0, .8, emit=0x2a1460, emit_s=.8), rt, 24)
    cyl('jc_glass', R, H - 1.1, (0, 0, .6), CLEARA(), rt, 64)
    gl = node('jc_glow', rt)
    torus('jc_ring_b', R - .05, .06, (0, 0, .66), JELLYL(), gl, 64, 8)
    torus('jc_ring_t', R - .05, .06, (0, 0, H - .56), JELLYL(), gl, 64, 8)
    if glow: glow_on(gl, .3)
    random.seed(11)
    for k in range(9):
        a = random.uniform(0, 6.28); r = random.uniform(.6, R - .35)
        j = node(f'jc_jelly{k}', rt, (r * math.cos(a), r * math.sin(a), random.uniform(1.6, H - 1.4)))
        jellyfish(j, random.uniform(.16, .26), (0xf2a6ff, 0xffc0e0, 0xc0a0ff)[k % 3], k * .13)

def jelly_column_prop(rt): jelly_column(rt, 1.2, 4.0); finish(1.0)

def whale(rt, L=9.0):
    m = mat('AqWhaleSculpt', 0x34587e, .1, .4, coat=.5)
    w = mat('AqWhaleBelly', 0xdfe8ee, 0, .5)
    sphere('wh_body', L / 2, (0, 0, 0), m, rt, 40, 20, (.2, 1, .2))
    sphere('wh_head', L * .16, (0, L * .32, -.05), m, rt, 24, 14, (1.05, 1.3, .9))
    sphere('wh_belly', L / 2 * .96, (0, .1, -.1), w, rt, 36, 16, (.17, .95, .15))
    for k in range(9): box(f'wh_groove{k}', (.03, L * .4, .02), ((k - 4) * .14, L * .12, -L * .095 + abs(k - 4) * .02), mat('AqWhaleGroove', 0xb8c8d4, 0, .6), rt)
    for s in (-1, 1):
        fl = mesh_obj(f'wh_flipper{s}', [(s * L * .08, L * .2, -.2), (s * L * .38, -L * .02, -L * .1), (s * L * .4, -L * .08, -L * .11), (s * L * .08, L * .1, -.3)],
                      [(0, 1, 2, 3)], mat('AqWhaleFin', 0x34587e, .1, .4, double=True), rt)
        sphere(f'wh_eye{s}', .08, (s * L * .095, L * .3, -.15), mat('AqPupil', 0x0c0c10, 0, .1, coat=1), rt, 10, 8)
    tail = node('wh_tail', rt, (0, -L * .48, 0))
    sphere('wh_peduncle', L * .07, (0, 0, 0), m, tail, 16, 10, (.7, 2.0, .7))
    for s in (-1, 1):
        mesh_obj(f'wh_fluke{s}', [(0, -L * .08, 0), (s * L * .22, -L * .2, .05), (s * L * .18, -L * .1, 0), (s * L * .05, -L * .14, 0)], [(0, 3, 1, 2)],
                 mat('AqWhaleFin', 0x34587e, .1, .4, double=True), tail)
    tri('wh_dorsal', [(0, -L * .18, L * .09), (0, -L * .26, L * .16), (0, -L * .3, L * .07)], m, rt)

def whale_prop(rt):
    w = node('ws_whale', rt, (0, 0, 3.0), (.08, 0, 0)); whale(w)
    for y in (-2.5, 2.5): stick(f'ws_cable{y}', (0, y, 3.8), (0, y, 7.0), .01, STEELA(), rt, 4)

# ------------------------------------------------------------------ building + tank + tunnel
BX0, BX1, BY0, BY1, BH = -26.0, 26.0, -36.0, 28.0, 10.0
TR = 2.3; TZC = .35; TW = 1.7       # tunnel radius, centre height, half floor width
TX = 20.0; TY = 21.5                 # tunnel legs at x = +-TX, back run at y = TY

def tunnel_path():
    P = []
    for k in range(int(TY - 4 - 0) + 1): P.append(Vector((TX, -0.5 + k * (TY - 4.5) / int(TY - 4), 0)))
    for k in range(1, 12):
        a = math.pi * k / 12; P.append(Vector((TX - 4 + 4 * math.cos(a * .5) - 0, 0, 0)))
    P = [Vector((TX, -0.5 + (TY - 4 + .5) * k / 16, 0)) for k in range(17)]
    for k in range(1, 9):
        a = U * k / 8
        P.append(Vector((TX - 4 + 4 * math.cos(a), TY - 4 + 4 * math.sin(a), 0)))
    for k in range(1, 21): P.append(Vector((TX - 4 - (2 * TX - 8) * k / 20, TY, 0)))
    for k in range(1, 9):
        a = U + U * k / 8
        P.append(Vector((-TX + 4 + 4 * math.cos(a), TY - 4 + 4 * math.sin(a), 0)))
    for k in range(1, 17): P.append(Vector((-TX, TY - 4 - (TY - 4 + .5) * k / 16, 0)))
    return P

def sweep(name, P, prof, m, parent, closed_prof=False):
    """prof: list of (lateral, z) pairs; lateral measured along the left side vector of the path"""
    verts, faces = [], []
    n = len(prof); N = len(P)
    for i in range(N):
        t = (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized()
        side = Vector((-t.y, t.x, 0))
        for (l, z) in prof: verts.append(tuple(P[i] + side * l + Vector((0, 0, z))))
    for i in range(N - 1):
        for j in range(n - (0 if closed_prof else 1)):
            j2 = (j + 1) % n
            faces.append((i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j))
    o = mesh_obj(name, verts, faces, m, parent); shade(o, True, 40); return o

def aquarium(rt):
    random.seed(2)
    # ---- plaza + fountain outside
    box('aq_plaza', (90, 40, .02), (0, BY0 - 20, .01), mat('AqPlaza', 0xc4c0b8, 0, .75), rt)
    for k in range(12): box(f'aq_plaza_line{k}', (.12, 40, .006), (-33 + k * 6, BY0 - 20, .023), mat('AqPlazaLine', 0x9a968e, 0, .8), rt)
    fn = node('aq_fountain', rt, (0, BY0 - 18, 0))
    lathe('aqf_basin', [(0, 0), (6.0, 0), (6.0, .55), (5.7, .55), (5.7, .25), (0, .25)], (0, 0, .02), CONCA(), fn, 64)
    cyl('aqf_water', 5.7, .02, (0, 0, .42), mat('AqPoolWater', 0x5fb8d8, 0, .03, transm=.7, ior=1.33), fn, 64)
    tl = node('aqf_tail', fn, (0, 0, .4), (0, 0, .3))
    m = mat('AqWhaleSculpt', 0x34587e, .1, .4, coat=.5)
    tube('aqf_tail_stock', [Vector((0, 0, 0)), Vector((.2, 0, 1.4)), Vector((.1, 0, 2.8))], .45, m, tl, 16)
    for s in (-1, 1):
        mesh_obj(f'aqf_fluke{s}', [(0, 0, 2.6), (s * 2.6, .2, 3.6), (s * 2.0, 0, 2.9), (s * .5, 0, 2.7)], [(0, 3, 2, 1)], mat('AqWhaleFin', 0x34587e, .1, .4, double=True), tl)
    jets = node('aqf_jets', fn)
    for k in range(10):
        a = 2 * math.pi * k / 10
        tube(f'aqf_jet{k}', [Vector((4.6 * math.cos(a), 4.6 * math.sin(a), .42)), Vector((3.2 * math.cos(a), 3.2 * math.sin(a), 1.8)), Vector((1.8 * math.cos(a), 1.8 * math.sin(a), .5))],
             .05, mat('AqJetWater', 0xe8f8ff, 0, .05, transm=.6, emit=0xcff0ff, emit_s=.4, alpha=.7), jets, 6)
    clip(jets, 'spray', 'scale', cyck(1.2, [(1, 1, 1), (1.03, 1.03, 1.08), (1, 1, .95)]))
    # ---- building shell
    G = CONCA()
    box('aq_floor', (BX1 - BX0, BY1 - BY0, .2), (0, (BY0 + BY1) / 2, -.08), FLOORA(), rt)
    for x in (BX0, BX1): box(f'aq_wall_side{x}', (.4, BY1 - BY0, BH), (x, (BY0 + BY1) / 2, BH / 2), G, rt)
    box('aq_wall_back', (BX1 - BX0, .4, BH), (0, BY1, BH / 2), G, rt)
    box('aq_roof', (BX1 - BX0 + 1.2, BY1 - BY0 + 1.2, .6), (0, (BY0 + BY1) / 2, BH + .3), G, rt, bev=.1)
    box('aq_roof_band', (BX1 - BX0 + 1.3, BY1 - BY0 + 1.3, .25), (0, (BY0 + BY1) / 2, BH - .1), mat('AqBand', 0x2a6fb0, .2, .35), rt)
    # front: glass curtain wall with entrance doors at x -3..3
    DW = 3.0
    for s in (-1, 1):
        box(f'aq_front_glass{s}', (BX1 - DW - .2, .1, BH - .4), (s * (DW + (BX1 - DW) / 2), BY0, (BH - .4) / 2 + .05), CLEARA(), rt)
        for k in range(8): box(f'aq_mull{s}{k}', (.12, .2, BH - .4), (s * (DW + .1 + k * (BX1 - DW) / 8), BY0, (BH - .4) / 2), DARKA(), rt)
    box('aq_front_top', (2 * DW + .2, .4, BH - 3.6), (0, BY0, 3.6 + (BH - 3.6) / 2), CLEARA(), rt)
    box('aq_door_head', (2 * DW + .4, .3, .3), (0, BY0, 3.55), DARKA(), rt)
    DOORS = []
    for s in (-1, 1):
        d = node(f'aq_door{s}', rt, (s * DW / 2, BY0, 0))
        box(f'aq_door_glass{s}', (DW - .06, .06, 3.4), (0, 0, 1.72), CLEARA(), d)
        box(f'aq_door_frame{s}', (DW, .08, .1), (0, 0, 3.4), DARKA(), d); box(f'aq_door_framb{s}', (DW, .08, .1), (0, 0, .05), DARKA(), d)
        clip(d, 'open', 'location', [(0, (s * DW / 2, BY0, 0)), (1.2, (s * DW * 1.45, BY0, 0))])
        DOORS.append((d, 'location', (s * DW / 2, BY0, 0), (s * DW * 1.45, BY0, 0)))
    # wave canopy
    mb = []
    for i in range(25):
        x = -15 + 30 * i / 24
        mb.append(Vector((x, BY0 - 3.5 - .8 * math.sin(i * .5), 5.0 + .5 * math.sin(i * .4))))
    sweep('aq_canopy', mb, [(-3.5, 0), (-3.0, .2), (3.0, .2), (3.5, 0), (3.0, -.15), (-3.0, -.15)], mat('AqCanopy', 0xf4f6f8, .2, .3), rt, closed_prof=True)
    for x in (-12, -4, 4, 12): cyl(f'aq_canopy_post{x}', .12, 5.0, (x, BY0 - 5.5, 0), STEELA(), rt, 12)
    sg = node('aq_sign', rt)
    text('aq_sign_t', 'KURO AQUA', 1.6, (0, BY0 - .55, 7.4), SIGNA(), sg, .15)
    glow_on(sg, .2)
    # ---- lobby (y BY0..-16)
    box('aq_lobby_ceiling', (BX1 - BX0, BY0 * -1 - 16, .3), (0, (BY0 - 16) / 2, 8.0), mat('AqCeiling', 0xe9ecef, 0, .6), rt)
    lg = node('aq_lights', rt)
    for i in range(4):
        for j in range(3): box(f'aq_lobby_panel{i}{j}', (3.0, 1.2, .06), (-15 + i * 10, -32 + j * 6, 7.83), PANEL(), lg)
    place(jelly_column, rt, 'aq_jelly_col', (0, -25, 0), H=8.0, glow=False)
    wn = node('aq_whale', rt, (-9, -24, 5.2), (.1, 0, -.4)); whale(wn, 8.0)
    for dy in (-2.3, 2.3):
        p = wn.matrix_world @ Vector((0, dy, .6)) if False else Vector((-9 + math.sin(.4) * dy, -24 + math.cos(.4) * dy, 6.0))
        stick(f'aq_whale_cable{dy}', tuple(p), (p.x, p.y, 7.85), .012, STEELA(), rt, 4)
    # ticket counter (wave front)
    box('aq_counter', (8.0, 1.0, 1.1), (12, -28, .55), mat('AqCounter', 0xf4f6f8, .1, .3, coat=.5), rt, bev=.1)
    box('aq_counter_top', (8.2, 1.2, .06), (12, -28, 1.13), WOODA(), rt, bev=.02)
    box('aq_counter_band', (8.05, 1.05, .12), (12, -28, .3), SIGNA(), lg)
    box('aq_counter_wall', (10, .3, 3.5), (12, -24, 1.75), mat('AqBlueWall', 0x2a6fb0, 0, .5), rt)
    text('aq_counter_sign', 'TICKETS  OCEAN GALLERY', .42, (12, -24.17, 2.9), mat('AqWhiteLetters', 0xffffff, 0, .4), rt, .02)
    # partition between lobby and gallery with an opening
    for s in (-1, 1): box(f'aq_part{s}', (BX1 - 5 - .0, .4, 8.0), (s * (5 + (BX1 - 5) / 2), -16, 4.0), WALLD(), rt)
    box('aq_part_head', (10, .4, 4.5), (0, -16, 5.75), WALLD(), rt)
    text('aq_gal_sign', 'OCEAN GALLERY', .6, (0, -16.22, 3.9), SIGNA(), lg, .03)
    # ---- gallery (y -16..0): carpet, stepped seating, wall tanks
    box('aq_gal_carpet', (BX1 - BX0 - .4, 15.6, .03), (0, -8, .035), CARPETA(), rt)
    box('aq_gal_ceiling', (BX1 - BX0, 16, .3), (0, -8, 8.6), WALLD(), rt)
    for k in range(3):
        box(f'aq_seat_step{k}', (22 - k * 2, 1.4, .45 * (k + 1)), (0, -6.5 - k * 1.4, .225 * (k + 1) + .02), mat('AqStepWood', 0x8a6040, 0, .5, coat=.2), rt, bev=.03)
        box(f'aq_seat_cush{k}', (20 - k * 2, .8, .08), (0, -6.4 - k * 1.4, .45 * (k + 1) + .06), mat('AqCushion', 0x2a6fb0, 0, .9), rt, bev=.03)
    for k in range(10): box(f'aq_step_light{k}', (1.0, .02, .04), (-9 + k * 2, -5.78, .2), SIGNA(), lg)
    for s in (-1, 1):
        for k in range(3):
            place(reef_tank, rt, f'aq_wtank{s}{k}', (s * (BX1 - .2 - 1.35), -13 + k * 4.5, 0), rz=s * U, kind=(k + (s > 0) * 3) % 4)
    # ---- ocean window + tank
    box('aq_window', (32, .3, 7.6), (0, 0, 4.2), CLEARA(), rt)
    box('aq_window_sill', (33, .8, .4), (0, -.3, .2), WALLD(), rt)
    box('aq_window_head', (33, .8, .5), (0, -.3, 8.25), WALLD(), rt)
    for s in (-1, 1):
        box(f'aq_wall_y0_{s}a', (1.4, .5, BH), (s * 16.9, 0, BH / 2), WALLD(), rt)
        box(f'aq_wall_y0_{s}b', (3.7, .5, BH), (s * (TX + TR + 1.85), 0, BH / 2), WALLD(), rt)
        box(f'aq_wall_y0_{s}c', (2 * TR + .4, .5, BH - TR - TZC - .1), (s * TX, 0, (TR + TZC + .1) + (BH - TR - TZC - .1) / 2), WALLD(), rt)
        text(f'aq_tun_sign{s}', 'OCEAN TUNNEL' if s > 0 else 'EXIT', .4, (s * TX, -.27, 3.3), SIGNA(), lg, .02)
    # tank inner box: sand below the tunnel, deep blue walls, bright surface
    box('aq_tank_sand', (2 * BX1 - .8, BY1 - .4, .3), (0, BY1 / 2, -1.15), SAND(), rt)
    box('aq_tank_back', (2 * BX1 - .8, .1, BH + 1.2), (0, BY1 - .3, BH / 2 - .6), DEEP(), rt)
    for s in (-1, 1): box(f'aq_tank_side{s}', (.1, BY1, BH + 1.2), (s * (BX1 - .3), BY1 / 2, BH / 2 - .6), DEEP(), rt)
    box('aq_tank_front_low', (2 * BX1 - .8, .1, 1.4), (0, .3, -.5), DEEP(), rt)
    tg = node('aq_tank_light', rt)
    box('aq_tank_surface', (2 * BX1 - .8, BY1 - .4, .05), (0, BY1 / 2, BH - .25), SURF(), tg)
    glow_on(tg, .1)
    # water tint: a clear blue volume filling the tank (no refraction), so everything seen through it reads as underwater
    box('aq_tank_water', (2 * BX1 - .9, BY1 - .9, BH - .5), (0, BY1 / 2, (BH - .5) / 2 - .9),
        mat('AqWaterTint', 0x3c94d4, 0, .0, transm=1.0, ior=1.0, double=True), rt)
    for k in range(9):
        x = -18 + k * 4.5 + random.uniform(-1, 1); y = random.uniform(4, 20)
        mesh_obj(f'aq_ray{k}', [(x - .6, y, BH - .4), (x + .6, y, BH - .4), (x + 1.8 + .6, y + 1.0, -.6), (x + 1.8 - 1.4, y + 1.0, -.6)], [(0, 1, 2, 3)], RAYS(), rt)
    # reef across the tank floor
    for k, (x, y) in enumerate([(-11, 6), (-4, 9), (5, 7), (12, 5), (-12, 15), (0, 16), (11, 14), (-6, 3.5), (7, 18)]):
        place(reef_patch, rt, f'aq_reef{k}', (x, y, -1.0), R=2.6, seed=k + 2, n=16)
    rocks('aq_bigrock', rt, 14, .8, 1.8, 2, 12, -1.0, 9, ROCK(), 0, 12, skip=None)
    for k in range(16):
        place(kelp, rt, f'aq_kelp{k}', (-22 + k * 2.9 + random.uniform(-.6, .6), BY1 - 1.2 - random.uniform(0, 1.2), -1.0), H=random.uniform(6, 9), seed=k)
    # ---- U tunnel
    P = tunnel_path()
    prof = [(-(TR), TZC)] + [(-TR * math.cos(math.pi * j / 16), TZC + TR * math.sin(math.pi * j / 16)) for j in range(1, 16)] + [(TR, TZC)]
    sweep('aq_tun_acrylic', P, prof, ACRYL(), rt)
    sweep('aq_tun_floor', P, [(-TW - .6, .02), (TW + .6, .02)], mat('AqTunnelFloor', 0x3a4450, .1, .4, coat=.3), rt)
    sweep('aq_tun_base', P, [(-TR - .3, TZC), (-TR - .3, -1.0), (TR + .3, -1.0), (TR + .3, TZC)], WALLD(), rt)
    sweep('aq_tun_curb_l', P, [(-TR + .02, TZC), (-TR + .02, .02), (-TW - .6, .02), (-TW - .6, TZC)], WALLD(), rt)
    sweep('aq_tun_curb_r', P, [(TW + .6, TZC), (TW + .6, .02), (TR - .02, .02), (TR - .02, TZC)], WALLD(), rt)
    sweep('aq_tun_walk', [p for p in P if p.y > TY - .1 and abs(p.x) < TX - 4.5], [(-1.0, .05), (1.0, .05)], mat('AqWalkway', 0x26292e, .2, .6), rt) if True else None
    for s in (-1, 1):
        sweep(f'aq_tun_strip{s}', P, [(s * (TW + .55), .05), (s * (TW + .45), .05)], SIGNA(), lg)
        sweep(f'aq_tun_rail{s}', P, [(s * (TW + .3), .95), (s * (TW + .3), 1.0), (s * (TW + .25), 1.0), (s * (TW + .25), .95)], STEELA(), rt, closed_prof=True)
    for i in range(0, len(P), 3):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); side = Vector((-t.y, t.x, 0))
        pts = [P[i] + side * (-(TR + .04) * math.cos(math.pi * j / 16)) + Vector((0, 0, TZC + (TR + .04) * math.sin(math.pi * j / 16))) for j in range(17)]
        tube(f'aq_tun_rib{i}', pts, .05, DARKA(), rt, 6)
    # ---- animals
    orbit('aq_shark', rt, (0, 12.5), 7.5, 3.6, 15.0, shark)
    orbit('aq_shark2', rt, (2, 11.5), 9.0, 5.4, 30.0, shark, ccw=False, phase=2.0, L=2.6)
    orbit('aq_manta', rt, (0, 14.5), 8.2, 5.6, 30.0, manta, ccw=False, phase=1.0)
    orbit('aq_turtle', rt, (-7, 9.5), 4.5, 2.6, 15.0, turtle, phase=3.0)
    for k, (c, R, z, per, col, ccw) in enumerate([((6, 9), 3.2, 2.8, 10.0, 0xc0c8d0, True), ((-6, 14), 2.6, 4.6, 7.5, 0xf2c12e, False),
                                                  ((0, 11), 5.0, 6.8, 15.0, 0x9fc4dc, True)]):
        o = node(f'aq_school{k}', rt, (c[0], c[1], z))
        school(o, 48 if k != 1 else 30, R, .9, .22 if k != 1 else .16, col, seed=k + 5, ccw=ccw,
               belly=0xf2f4f6 if col != 0xf2c12e else 0xf6d870, tail_col=None)
        clip(o, 'swim', 'rotation_euler', [(0, (0, 0, 0)), (LOOP, (0, 0, (1 if ccw else -1) * 2 * math.pi * LOOP / per))], linear=True)
    # ---- fly-through (32 s)
    flycam(rt, [(0, (0, BY0 - 40, 6), (U - .04, 0, 0)), (5.0, (0, BY0 - 9, 1.8), (U + .05, 0, 0)), (7.5, (0, BY0 + 2, 1.7), (U + .12, 0, 0)),
                (10.0, (-3.5, -27, 1.8), (U + .45, 0, .45)), (12.5, (2.5, -20, 1.7), (U + .05, 0, -.25)), (15.5, (0, -11, 2.4), (U - .02, 0, 0)),
                (18.0, (0, -3.0, 2.0), (U + .06, 0, 0)), (20.0, (12, -3.0, 1.7), (U, 0, -.9)), (22.0, (TX, -3.0, 1.6), (U, 0, 0)),
                (25.0, (TX, 9, 1.6), (U + .75, 0, .2)), (27.0, (TX, 16.5, 1.6), (U + .35, 0, .35)), (29.0, (TX - 4.5, TY, 1.6), (U + .5, 0, .9)),
                (32.0, (4, TY, 1.6), (U + .85, 0, U))], DOORS, (5.2, 6.4))
    finish(3.0)
aquarium.keep_origin = True

def shark_prop(rt):
    s = node('sp', rt, (0, 0, 1.0)); shark(s)
def manta_prop(rt):
    s = node('mp', rt, (0, 0, 1.0)); manta(s)
def turtle_prop(rt):
    s = node('tp', rt, (0, 0, .6)); turtle(s)

ASSETS = {'ka_set_aquarium': aquarium, 'ka_shark': shark_prop, 'ka_manta_ray': manta_prop, 'ka_sea_turtle': turtle_prop,
          'ka_fish_school': school_prop, 'ka_jellyfish': jellyfish_prop, 'ka_clownfish': clownfish, 'ka_reef_patch': reef_prop,
          'ka_kelp': kelp_prop, 'ka_jellyfish_column': jelly_column_prop, 'ka_whale_sculpture': whale_prop, 'ka_reef_tank': reef_tank_prop}
if __name__ == '__main__': run(ASSETS)
