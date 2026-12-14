"""Landmark 5: grand opera house (real scale, ~60 m wide incl. terrace, dome ~38 m), walk-in.
Outside: broad front steps with bronze torcheres, rusticated arcade with hanging lanterns, upper loggia of paired columns,
gilt frieze 'KURO OPERA', attic with statues, corner pavilions with copper domes, copper hip roof over the foyer,
pilastered drum with oculi and a ribbed copper dome crowned by a lit lantern and a gilt lyre, tall stage house with gables.
Inside: grand foyer with a three-flight marble staircase (central flight, landing, two return flights), galleries on columns,
upper colonnade, painted glowing ceiling and two crystal chandeliers; horseshoe auditorium with raked velvet stalls
(13 curved rows), three tiers of boxes with gilt parapets and lamps, a royal box, top gallery benches, painted ceiling with a
giant crystal chandelier, gilt proscenium with paired columns and cartouche, red valance and curtain, orchestra pit
(conductor podium, chairs, lit music stands, harp, timpani), stage with footlights, wings, fly grid, borders,
street-scene set and a glowing night-sky backdrop with moon and city.
Clips: 'illuminate' (windows, lanterns, box lamps, chandeliers, footlights light up in a wave), 'open' (front doors),
'curtain' (main curtain parts), 'sway' (chandeliers), 'flythrough' (22 s: plaza -> doors -> grand stair -> royal box ->
over the stalls as the curtain opens).
Props also exported alone: ka_opera_seat ('fold'), ka_opera_chandelier ('sway'), ka_opera_curtain ('open'),
ka_conductor_podium ('turn'), ka_concert_harp ('pluck'), ka_opera_glasses ('extend'), ka_bronze_torchere.
run: python3 a_lm_operahouse.py [name ...]"""
from lm_common import *
from a_lm_cathedral import plate
from a_museum import winged_statue, grand_chandelier, CRYSTAL

OPST = lambda: mat('OperaStone', 0xd2c19c, 0, .65)
OPSTD = lambda: mat('OperaStoneDark', 0x9a8766, 0, .7)
COPPER = lambda: mat('CopperPatina', 0x5c9a84, .35, .45)
VEL = lambda: mat('OperaVelvet', 0x7c1020, 0, .85)
CURT = lambda: mat('CurtainVelvet', 0x8c0f1f, 0, .8, double=True)
DAMASK = lambda: mat('OperaDamask', 0x5a1019, 0, .7)
IVORY = lambda: mat('OperaIvory', 0xeee3cc, 0, .5, coat=.1)
GILT = lambda: mat('OperaGilt', 0xd9ae4c, 1, .25)
STAGEW = lambda: mat('StageBoards', 0x4a3220, 0, .6)
WOODD = lambda: mat('PitWalnut', 0x2e1b10, 0, .4, coat=.4)
BLACKV = lambda: mat('StageBlack', 0x0d0d10, 0, .9)
IRON = lambda: mat('OperaIron', 0x1e1e22, .7, .45)
BRONZED = lambda: mat('TorchBronze', 0x5a4226, .9, .35)
NACRE = lambda: mat('Nacre', 0xf1ede6, 0, .15, coat=1)
RMARB = lambda: mat('RedMarble', 0x7a2a26, 0, .2, coat=.6)
GMARB = lambda: mat('GreenMarble', 0x2b4a3e, 0, .2, coat=.6)
BULB = lambda: M_glow('OperaBulb', 0xffd9a0, 7)
GLOBE = lambda: M_glow('TorchGlobe', 0xffe6c0, 6)
FOOT = lambda: M_glow('Footlight', 0xffe2b0, 9)
SKY = lambda: M_glow('BackdropSky', 0x1b2a6e, 1.4)
SKY2 = lambda: M_glow('BackdropDusk', 0x6a3a7a, 1.4)
MOON = lambda: M_glow('BackdropMoon', 0xfff2d0, 5)
STAR = lambda: M_glow('BackdropStar', 0xffffff, 6)
WIN = lambda: M_glow('SetWindow', 0xffc870, 4)
PAINT = lambda: [M_glow('CeilPaintRose', 0xd88a8a, 1.1), M_glow('CeilPaintSky', 0x7fa6d8, 1.1), M_glow('CeilPaintGold', 0xe0c070, 1.1),
                 M_glow('CeilPaintLeaf', 0x8ab88a, 1.1)]
U = math.pi / 2
A0, A1, AM = math.pi - .878, 2 * math.pi + .878, 1.5 * math.pi     # horseshoe (box tiers) angular range, centre toward the foyer
TIERS = (4.0, 8.0, 12.0)
GAL, CEIL, PY = 15.0, 19.0, 20.0

def solid(name, verts, faces, m, parent, smooth=False):
    import bmesh
    o = mesh_obj(name, verts, faces, m, parent)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    shade(o, smooth); return o

def round_pts(cx, w, zs, n=12):
    return [(cx - w / 2 * math.cos(math.pi * i / n), zs + w / 2 * math.sin(math.pi * i / n)) for i in range(n + 1)]

def arch_wall(name, parent, x0, x1, z0, z1, thick, m, ops):
    """wall in node-local XZ (x0..x1, z0..z1) extruded along y (centred); ops=[(cx, w, zb, zs)] round-headed openings"""
    ops = sorted(ops)
    if not ops: return box(name, (x1 - x0, thick, z1 - z0), ((x0 + x1) / 2, 0, (z0 + z1) / 2), m, parent)
    cuts = [x0] + [(ops[i][0] + ops[i + 1][0]) / 2 for i in range(len(ops) - 1)] + [x1]
    for k, (cx, w, zb, zs) in enumerate(ops):
        s0, s1 = cuts[k], cuts[k + 1]
        if zb > z0 + 1e-6: box(f'{name}_sill{k}', (s1 - s0, thick, zb - z0), ((s0 + s1) / 2, 0, (z0 + zb) / 2), m, parent)
        A = round_pts(cx, w, zs)
        F = [[(s0, zb), (cx - w / 2, zb), (cx - w / 2, zs), (s0, zs)], [(cx + w / 2, zb), (s1, zb), (s1, zs), (cx + w / 2, zs)],
             [(s0, zs), (cx - w / 2, zs), (cx - w / 2, z1), (s0, z1)], [(cx + w / 2, zs), (s1, zs), (s1, z1), (cx + w / 2, z1)]]
        for a, b in zip(A[:-1], A[1:]): F.append([a, b, (b[0], z1), (a[0], z1)])
        plate(f'{name}_b{k}', F, thick, m, parent)

def arch_glass(name, parent, cx, w, zb, zs, y=0.0, t0=1.0, gm=None):
    """glass + glow pane + gilt archivolt filling a round-headed opening of arch_wall (same local frame)"""
    box(f'{name}_glass', (w, .06, zs - zb), (cx, y, (zb + zs) / 2), GLASS(), parent)
    cyl(f'{name}_fan', w / 2, .06, (cx, y + .03, zs), GLASS(), parent, 24, rot=(U, 0, 0))
    g = glow_on(node(f'{name}_glow', parent, (cx, y + .05, 0)), t0)
    gm = gm or WARM()
    box(f'{name}_glow_s', (w * .94, .02, zs - zb), (0, 0, (zb + zs) / 2), gm, g)
    cyl(f'{name}_glow_fan', w * .47, .02, (0, .01, zs), gm, g, 24, rot=(U, 0, 0))
    for k in (1, 2): box(f'{name}_mull{k}', (.06, .1, zs - zb + w * .4), (cx - w / 2 + k * w / 3, y, (zb + zs) / 2 + w * .2), BRONZE(), parent)
    box(f'{name}_transom', (w, .1, .07), (cx, y, zs), BRONZE(), parent)
    torus(f'{name}_archivolt', w / 2 + .12, .09, (cx, y - .32, zs), GILT(), parent, 32, 6, rot=(U, 0, 0), arc=math.pi)

def lathe_bal(name, parent, loc, h=.85, m=None):
    k = h / .85
    return lathe(name, [(.07 * k, 0), (.07 * k, .06 * k), (.045 * k, .12 * k), (.09 * k, .36 * k), (.04 * k, .62 * k), (.06 * k, .7 * k),
                        (.06 * k, .75 * k), (0, .75 * k)], loc, m or MARBLE(), parent, 8, smooth=True)

def balustrade(name, parent, a, b, h=1.0, m=None, step=.3, rail=None):
    """vertical balusters from a to b (3D; may slope) + handrail + base, joined into one mesh"""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; n = max(2, int(L / step))
    obs = [lathe_bal(f'{name}_b{k}', parent, tuple(a + d * ((k + .5) / n)), h * .88, m) for k in range(n)]
    up = Vector((0, 0, h * .88))
    obs.append(stick(f'{name}_rail', a + up, b + up, .07, rail or m or MARBLE(), parent, 8))
    obs.append(stick(f'{name}_base', a, b, .06, m or MARBLE(), parent, 6))
    return join(name, obs, parent)

def stairs(name, parent, x0, x1, y0, y1, z0, z1, m, n=None):
    """straight flight; treads from (y0, z0) to (y1, z1) (y may decrease); sloped soffit underneath"""
    n = n or max(2, int(abs(z1 - z0) / .17)); obs = []
    dy = (y1 - y0) / n; dz = (z1 - z0) / n
    for k in range(n):
        zt = z0 + dz * (k + 1); yc = y0 + dy * (k + .5)
        obs.append(box(f'{name}_s{k}', (x1 - x0, abs(dy) + .02, .4), ((x0 + x1) / 2, yc, zt - .2), m, parent))
        obs.append(box(f'{name}_n{k}', (x1 - x0 + .04, .05, .04), ((x0 + x1) / 2, y0 + dy * k + (.02 if dy > 0 else -.02), zt - .01), m, parent))
    L = math.hypot(y1 - y0, z1 - z0); ang = math.atan2(z1 - z0, abs(y1 - y0)) * (1 if dy > 0 else -1)
    obs.append(box(f'{name}_soffit', (x1 - x0, L, .25), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - .45), m, parent, rot=(ang, 0, 0)))
    return join(name, obs, parent)

def mk_seat(p, parent, anim=False):
    """theatre seat (faces +y) built at node p; returns list of meshes"""
    obs = []
    for s in (-1, 1):
        obs.append(box(f'{p.name}_std{s}', (.06, .5, .64), (s * .28, .0, .32), IRON(), p, bev=.01 if anim else 0))
        obs.append(box(f'{p.name}_arm{s}', (.08, .42, .05), (s * .28, .02, .66), WOODD(), p, bev=.015 if anim else 0))
    bk = node(f'{p.name}_backn', p, (0, -.2, .4), (.14, 0, 0))
    obs.append(box(f'{p.name}_back', (.5, .09, .62), (0, 0, .3), VEL(), bk, bev=.03 if anim else 0))
    obs.append(box(f'{p.name}_shell', (.52, .03, .66), (0, -.055, .3), WOODD(), bk))
    obs.append(box(f'{p.name}_plate', (.07, .01, .03), (0, -.075, .55), GILT(), bk))
    hn = node(f'{p.name}_hinge', p, (0, -.16, .42))
    obs.append(box(f'{p.name}_cush', (.5, .44, .1), (0, .22, 0), VEL(), hn, bev=.03 if anim else 0))
    if anim:
        clip(hn, 'fold', 'rotation_euler', [(0, (0, 0, 0)), (.6, (1.45, 0, 0)), (1.6, (1.45, 0, 0)), (2.2, (0, 0, 0))])
    return obs

# ------------------------------------------------------------------ props
def opera_seat(rt):
    p = node('os', rt)
    mk_seat(p, rt, anim=True)
    rest(0)
opera_seat.keep_origin = True

def opera_chandelier(rt, drop=2.0):
    """origin at the ceiling hook; returns the four light-tier nodes"""
    top = node('oc_hang', rt)
    stick('oc_chain', (0, 0, 0), (0, 0, -drop), .04, GILT(), top, 8)
    body = node('oc_body', top, (0, 0, -drop))
    lathe('oc_crown', [(0, 0), (.5, -.05), (.75, -.3), (.6, -.5), (.3, -.55), (.35, -.9), (.2, -1.2), (.45, -1.6), (.3, -2.0), (.55, -2.6),
                       (.25, -3.1), (.12, -3.6), (0, -3.7)], (0, 0, 0), GILT(), body, 32)
    glows = []; random.seed(8)
    for tier, (R, z, n) in enumerate(((2.4, -2.9, 24), (1.9, -2.2, 18), (1.4, -1.5, 14), (.9, -.8, 10))):
        torus(f'oc_ring{tier}', R, .06, (0, 0, z), GILT(), body, 96, 8)
        torus(f'oc_ringb{tier}', R * .92, .035, (0, 0, z - .15), GILT(), body, 96, 6)
        g = node(f'oc_lights{tier}', body, (0, 0, z)); glows.append(g)
        tips = []
        for k in range(n):
            a = 2 * math.pi * k / n + tier * .13; c, s_ = math.cos(a), math.sin(a)
            tip = (c * R, s_ * R, z); tips.append(tip)
            tube(f'oc_arm{tier}_{k}', [(c * .3, s_ * .3, z + .4), (c * R * .7, s_ * R * .7, z + .12), tip], .025, GILT(), body, 6)
            cyl(f'oc_cup{tier}_{k}', .05, .07, tip, GILT(), body, 10, r2=.08)
            sphere(f'oc_bulb{tier}_{k}', .065, (c * R, s_ * R, .16), BULB(), g, 10, 8, (1, 1, 1.4))
            for d in range(3):
                sphere(f'oc_drop{tier}_{k}_{d}', .035 - d * .006, (c * R, s_ * R, z - .12 - d * .09), CRYSTAL(), body, 6, 4, (1, 1, 1.5))
        for k in range(n):
            a, b = Vector(tips[k]), Vector(tips[(k + 1) % n])
            for j in range(1, 5):
                u = j / 5; p = a.lerp(b, u); p.z -= .35 * math.sin(math.pi * u)
                sphere(f'oc_swag{tier}_{k}_{j}', .026, tuple(p), CRYSTAL(), body, 6, 4)
    for k in range(32):
        a = 2 * math.pi * k / 32
        for j in range(6):
            r = 2.2 - j * .3; z = -3.05 - j * .2
            sphere(f'oc_casc{k}_{j}', .032, (math.cos(a) * r, math.sin(a) * r, z), CRYSTAL(), body, 6, 4, (1, 1, 1.4))
    lathe('oc_bowl', [(0, -4.4), (.4, -4.3), (.7, -4.1), (.8, -3.9), (.6, -3.8)], (0, 0, 0), CRYSTAL(), body, 24, close_top=False)
    sphere('oc_finial', .18, (0, 0, -4.6), CRYSTAL(), body, 12, 8, (1, 1, 1.6))
    clip(top, 'sway', 'rotation_euler', cyck(8, [(.008, 0, 0), (0, .008, 0), (-.008, 0, 0), (0, -.008, 0)]))
    rest(0)
    return glows
opera_chandelier.keep_origin = True

def drape(name, parent, W, H, sgn, m):
    nx = int(W / .07); nz = 10; V = []; F = []
    for i in range(nx + 1):
        u = i / nx; x = sgn * u * W
        y = .16 * math.sin(u * W * 2 * math.pi / .55) * (1 + .4 * u)
        for j in range(nz + 1): V.append((x, y, H * j / nz))
    for i in range(nx):
        for j in range(nz):
            a = i * (nz + 1) + j; b = (i + 1) * (nz + 1) + j
            F.append((a, b, b + 1, a + 1) if sgn > 0 else (a, a + 1, b + 1, b))
    o = mesh_obj(name, V, F, m, parent); shade(o, True, 0); return o

def curtain_rig(rt, W=7.6, H=11.5, cname='open', keys=None):
    """two drape halves hinged at the outer edges + valance; returns the two half nodes"""
    halves = []
    for s in (-1, 1):
        h = node(f'cu_half{s}', rt, (s * W, 0, 0))
        drape(f'cu_drape{s}', h, W, H, -s, CURT())
        box(f'cu_trim{s}', (W, .42, .12), (-s * W / 2, 0, .45), GILT(), h)
        box(f'cu_fringe{s}', (W, .4, .14), (-s * W / 2, 0, .07), GILT(), h)
        halves.append(h)
        clip(h, cname, 'scale', keys or [(0, (1, 1, 1)), (1, (1, 1, 1)), (3.5, (.18, 1, 1))])
    val = node('cu_valance', rt, (0, -.35, H))
    box('cu_pelmet', (2 * W + .8, .3, 1.3), (0, 0, .2), CURT(), val)
    box('cu_pelmet_fringe', (2 * W + .8, .34, .18), (0, 0, -.45), GILT(), val)
    for k in range(3):
        x = -W + W / 3 + k * 2 * W / 3
        torus(f'cu_swag{k}', W / 3, .16, (x, -.2, -.25), CURT(), val, 32, 8, rot=(U, 0, 0), arc=math.pi, a0=math.pi)
    for k in range(4):
        x = -W + k * 2 * W / 3
        tn = node(f'cu_tassel{k}', val, (x, -.3, -.45))
        stick(f'cu_tcord{k}', (0, 0, 0), (0, 0, -.5), .015, GILT(), tn, 6)
        lathe(f'cu_tas{k}', [(.04, -.5), (.08, -.6), (.06, -.75), (.12, -.95), (0, -1.0)], (0, 0, 0), GILT(), tn, 12)
    return halves

def opera_curtain(rt):
    curtain_rig(rt, 3.0, 4.5, 'open', [(0, (1, 1, 1)), (1, (1, 1, 1)), (3.5, (.2, 1, 1)), (5.5, (.2, 1, 1)), (8, (1, 1, 1))])
    rest(0)
opera_curtain.keep_origin = True

def conductor_podium(rt):
    cyl('cp_base', .62, .24, (0, 0, 0), WOODD(), rt, 8, smooth=False)
    cyl('cp_top', .6, .03, (0, 0, .24), VEL(), rt, 8, smooth=False)
    pts = [(math.cos(a) * .56, math.sin(a) * .56, 1.15) for a in [math.radians(d) for d in range(205, 340, 15)]]
    tube('cp_rail', pts, .025, GILT(), rt, 8)
    for k in (0, len(pts) // 2, len(pts) - 1): stick(f'cp_post{k}', (pts[k][0], pts[k][1], .25), pts[k], .02, GILT(), rt, 8)
    st = node('cp_stand', rt, (0, .72, 0))
    lathe('cp_stand_base', [(.25, 0), (.25, .03), (.05, .08), (.035, .9), (0, .9)], (0, 0, 0), WOODD(), st, 16)
    desk = node('cp_desk', st, (0, 0, 1.1), (.5, 0, 0))
    box('cp_desk_s', (.7, .5, .03), (0, 0, 0), WOODD(), desk, bev=.01)
    box('cp_lip', (.7, .05, .05), (0, -.25, .03), WOODD(), desk)
    box('cp_page_l', (.25, .34, .006), (-.13, .02, .02), mat('Paper', 0xf3ead2, 0, .8), desk)
    pg = node('cp_page_hinge', desk, (0, .02, .025))
    box('cp_page_r', (.25, .34, .006), (.13, 0, 0), mat('Paper', 0xf3ead2, 0, .8), pg)
    for k in range(5):
        box(f'cp_staff{k}', (.2, .004, .002), (.13, -.1 + k * .05, .004), mat('Ink', 0x101010, 0, .4), pg)
    clip(pg, 'turn', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (2.0, (0, -math.pi, 0))])
    stick('cp_baton', (-.25, -.22, .06), (.12, -.24, .06), .005, mat('BatonWhite', 0xf8f8f4, 0, .3), desk, 6)
    cyl('cp_baton_grip', .014, .07, (-.25, -.22, .06), mat('Cork', 0xa07848, 0, .8), desk, 10, rot=(0, U, 0))
    lp = node('cp_lamp', st, (0, -.05, 1.45))
    stick('cp_lamp_arm', (0, .1, -.2), (0, -.05, 0), .01, GILT(), lp, 6)
    cyl('cp_shade', .05, .1, (0, -.05, -.05), GILT(), lp, 12, r2=.09)
    sphere('cp_bulb', .03, (0, -.05, -.03), BULB(), lp, 8, 6)
    rest(0)
conductor_podium.keep_origin = True

def concert_harp(rt):
    G = GILT(); W_ = mat('HarpMaple', 0xc9955a, 0, .35, coat=.6)
    box('hp_base', (.55, .4, .14), (.1, 0, .07), W_, rt, bev=.02)
    for k in range(7): box(f'hp_pedal{k}', (.05, .1, .02), (-.1 + k * .06, -.22, .04), G, rt)
    lathe('hp_column', [(.06, .14), (.08, .25), (.045, .4), (.045, 1.55), (.08, 1.62), (.1, 1.72), (.06, 1.82), (0, 1.84)], (-.42, 0, 0), G, rt, 16)
    # sound box: tapered loft from the base up to the neck
    import bmesh
    V = []
    for (x, z, w) in ((.15, .15, .2), (.55, 1.5, .06)):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((x + sx * w * .5, sy * w, z + sx * w * .4))
    solid('hp_soundbox', V, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], W_, rt)
    neck = [(-.42, 0, 1.78), (-.22, 0, 1.62), (0, 0, 1.74), (.25, 0, 1.66), (.55, 0, 1.52)]
    tube('hp_neck', neck, .045, G, rt, 10)
    def nz(x):
        for a, b in zip(neck[:-1], neck[1:]):
            if a[0] <= x <= b[0]: u = (x - a[0]) / (b[0] - a[0]); return a[2] + (b[2] - a[2]) * u
        return neck[-1][2]
    sn = node('hp_strings', rt)
    for k in range(26):
        x = -.3 + k * .031
        zb = .15 + (min(max(x, .15), .55) - .15) / .4 * 1.35 if x > .15 else .2 + .0
        if x < .15: zb = .2
        col = 0xc02020 if k % 7 == 0 else (0x2030a0 if k % 7 == 4 else 0xeeeeee)
        o = cyl(f'hp_str{k}', .0035, nz(x) - zb - .04, (x, 0, zb), mat(f'HarpStr{col}', col, 0, .4), sn, 4)
        if k in (8, 13, 19):
            clip(o, 'pluck', 'scale', cyck(.5, [(1, 1, 1), (2.5, 2.5, 1), (1, 1, 1), (1.8, 1.8, 1)]))
    rest(0)
concert_harp.keep_origin = True

def opera_glasses(rt):
    gb = node('og_body', rt, (0, 0, .12), (U, 0, 0))
    for s in (-1, 1):
        lathe(f'og_barrel{s}', [(.019, -.03), (.021, -.025), (.017, 0), (.017, .02), (.02, .03), (.0, .03)], (s * .026, 0, 0), NACRE(), gb, 20)
        torus(f'og_ring_f{s}', .021, .0025, (s * .026, 0, -.026), GILT(), gb, 20, 6)
        torus(f'og_ring_b{s}', .02, .0025, (s * .026, 0, .028), GILT(), gb, 20, 6)
        cyl(f'og_lens{s}', .016, .002, (s * .026, 0, .029), mat('LensGlass', 0xccddee, 0, .02, transm=1, alpha=.4, ior=1.5), gb, 16)
    box('og_bridge', (.035, .012, .02), (0, 0, .02), GILT(), gb)
    cyl('og_wheel', .008, .012, (-.006, .0, .02), GILT(), gb, 12, rot=(0, U, 0))
    hd = node('og_handle_hinge', rt, (.045, 0, .12))
    stick('og_handle', (0, 0, 0), (0, 0, -.12), .004, GILT(), hd, 8)
    sphere('og_knob', .006, (0, 0, -.123), NACRE(), hd, 8, 6)
    clip(hd, 'extend', 'rotation_euler', [(0, (0, 2.6, 0)), (.8, (0, 2.6, 0)), (1.8, (0, 0, 0))])
    rest(2.0)
opera_glasses.keep_origin = True

def bronze_torchere(rt, H=1.0):
    lathe('bt_base', [(.55, 0), (.55, .12), (.45, .16), (.42, .5), (.5, .56), (.36, .62), (.3, .7), (0, .7)], (0, 0, 0), MARBLE(), rt, 32)
    lathe('bt_shaft', [(.26, .7), (.2, .85), (.14, 1.2), (.19, 1.4), (.12, 1.6), (.09, 2.3), (.16, 2.42), (.08, 2.55), (0, 2.57)], (0, 0, 0),
          BRONZED(), rt, 24)
    torus('bt_acanthus', .17, .03, (0, 0, 1.4), GILT(), rt, 24, 6)
    g = node('bt_lights', rt, (0, 0, 2.6))
    for k in range(6):
        a = 2 * math.pi * k / 6; c, s_ = math.cos(a), math.sin(a)
        tube(f'bt_arm{k}', [(0, 0, 2.45), (c * .3, s_ * .3, 2.5), (c * .55, s_ * .55, 2.75)], .025, BRONZED(), rt, 8)
        cyl(f'bt_cup{k}', .05, .08, (c * .55, s_ * .55, 2.75), BRONZED(), rt, 12, r2=.08)
        sphere(f'bt_globe{k}', .14, (c * .55, s_ * .55, .3), GLOBE(), g, 14, 10)
    stick('bt_mid', (0, 0, 2.55), (0, 0, 3.0), .04, BRONZED(), rt, 8)
    sphere('bt_globe_c', .18, (0, 0, .58), GLOBE(), g, 16, 12)
    rest(0)
    return g
bronze_torchere.keep_origin = True

def pit_chair(name, parent, loc, rz):
    p = node(name, parent, loc, (0, 0, rz)); obs = []
    obs.append(box(f'{name}_seat', (.42, .4, .05), (0, 0, .46), WOODD(), p))
    obs.append(box(f'{name}_back', (.4, .04, .38), (0, -.2, .72), WOODD(), p))
    for sx in (-1, 1):
        for sy in (-1, 1): obs.append(cyl(f'{name}_l{sx}{sy}', .018, .46, (sx * .18, sy * .17, 0), IRON(), p, 6))
    # music stand with a little lamp in front
    obs.append(cyl(f'{name}_mpole', .012, 1.0, (0, .55, 0), IRON(), p, 6))
    obs.append(box(f'{name}_mdesk', (.5, .02, .34), (0, .55, 1.08), IRON(), p, rot=(-.35, 0, 0)))
    obs.append(box(f'{name}_mscore', (.44, .01, .3), (0, .53, 1.09), mat('Paper', 0xf3ead2, 0, .8), p, rot=(-.35, 0, 0)))
    return obs

def gilt_lyre(name, parent, loc, s=1.0):
    ly = node(name, parent, loc); ly.scale = (s,) * 3
    for sx in (-1, 1):
        tube(f'{name}_arm{sx}', [(sx * .2, 0, 0), (sx * .55, 0, .5), (sx * .45, 0, 1.1), (sx * .6, 0, 1.5)], .07, GILT(), ly, 10)
        sphere(f'{name}_scroll{sx}', .12, (sx * .62, 0, 1.55), GILT(), ly, 12, 8)
    lathe(f'{name}_base', [(.35, -.2), (.4, -.1), (.2, 0), (0, 0)], (0, 0, 0), GILT(), ly, 16)
    box(f'{name}_bar', (1.1, .1, .1), (0, 0, 1.3), GILT(), ly)
    for k in range(5): cyl(f'{name}_str{k}', .015, 1.15, (-.2 + k * .1, 0, .12), GILT(), ly, 4)
    return ly

def oriented(name, parent, loc, a):
    """node whose local -y points radially outward at polar angle a"""
    return node(name, parent, loc, (0, 0, a + U))

# ------------------------------------------------------------------ the building
def operahouse(rt):
    random.seed(5)
    box('op_plaza', (120, 150, .2), (0, -20, -.1), mat('HeroPaving', 0xcdc3b2, 0, .7), rt)
    B = node('op_bld', rt, (0, 0, 1.0))
    # plinth under the whole footprint + front steps
    for nm, sz, lc in (('front', (48.8, 12.4, 1), (0, -24.2, -.5)), ('foyer', (28.8, 13, 1), (0, -11.5, -.5)),
                       ('stage', (35.6, 19, 1), (0, 29.5, -.5))):
        box(f'op_plinth_{nm}', sz, lc, OPSTD(), B)
    cyl('op_plinth_drum', 16.0, 1.0, (0, 10, -1), OPSTD(), B, 96)
    for k in range(6):
        box(f'op_step{k}', (40 - k * .5, 8 - k * 1.33, (k + 1) / 6), (0, -38 + (8 - k * 1.33) / 2, -1 + (k + 1) / 12), OPSTD() if k % 2 else OPST(), B)
    for i, x in enumerate((-19.5, -15.5, 15.5, 19.5)):
        n = node(f'op_torch{i}', B, (x, -37.2, -1 + 1 / 6))
        glow_on(bronze_torchere(n), .2 + .1 * i)
    # ================= facade block: ground arcade + upper loggia ===================
    fw = node('op_front', B, (0, -29.4, 0))
    bays = [(-12 + 4 * k) for k in range(7)]
    arch_wall('op_arcade', fw, -14.4, 14.4, 0, 8.0, 1.2, OPST(), [(x, 2.8, 0, 5.0) for x in bays])
    for k, x in enumerate(bays):
        torus(f'op_arcade_vol{k}', 1.55, .13, (x, -.62, 5.0), OPSTD(), fw, 32, 8, rot=(U, 0, 0), arc=math.pi)
        box(f'op_arcade_key{k}', (.5, .4, .8), (x, -.6, 6.6), GILT(), fw, bev=.04)
        for s in (-1, 1): box(f'op_impost{k}{s}', (.35, 1.3, .25), (x + s * 1.55, 0, 5.0), OPSTD(), fw)
        ln = glow_on(node(f'op_lantern{k}', B, (x, -28.2, 5.6)), .5 + .08 * k)
        stick(f'op_lantern_ch{k}', (x, -28.2, 7.6), (x, -28.2, 6.1), .015, IRON(), B, 4)
        lathe(f'op_lantern_cage{k}', [(.05, -.45), (.25, -.3), (.3, .1), (.18, .35), (.03, .5), (0, .5)], (x, -28.2, 5.6), BRONZE(), B, 6, smooth=False)
        sphere(f'op_lantern_glow{k}', .2, (0, 0, 0), GLOBE(), ln, 12, 8, (1, 1, 1.3))
    for z in (1.2, 2.4, 3.6):
        for s in (-1, 1): box(f'op_rust{z}{s}', (.4, .05, .04), (s * 14.0, -.62, z), OPSTD(), fw)
    box('op_arcade_band', (29.6, 1.5, .5), (0, -.05, 8.0), OPSTD(), fw)
    box('op_loggia_floor', (28.8, 4.0, .4), (0, -27.9, 7.8), OPST(), B)
    # paired columns of the upper order and balustrade
    piers = [-14 + 4 * k for k in range(8)]
    for k, x in enumerate(piers):
        sg = 1 if x > 0 else -1
        for s in (-1, 1):
            px = x + s * .55 if abs(x) < 14 else x - sg * (1.1 if s > 0 else 0) - sg * .55
            box(f'op_ped{k}{s}', (1.0, 1.0, 1.4), (px, -29.6, 8.95), OPST(), B, bev=.03)
            column(f'op_col{k}{s}', (px, -29.6, 9.65), 9.6, .42, B, cap_gold=True)
    for k in range(7):
        x0 = piers[k] + (2.2 if k == 0 else 1.15); x1 = piers[k + 1] - (2.2 if k == 6 else 1.15)
        balustrade(f'op_log_bal{k}', B, (x0, -29.6, 8.25), (x1, -29.6, 8.25), 1.1, OPST())
    box('op_entab', (29.6, 1.6, 1.4), (0, -29.4, 19.95), OPST(), B)
    box('op_frieze', (28.6, .1, .9), (0, -30.25, 19.95), GMARB(), B)
    text('op_frieze_txt', 'KURO  OPERA', .75, (0, -30.32, 19.62), GILT(), B, .04)
    box('op_cornice', (30.6, 2.4, .45), (0, -29.2, 20.85), OPST(), B, bev=.05)
    for k in range(48): box(f'op_dentil{k}', (.25, .3, .3), (-14.6 + k * .62, -30.45, 20.45), OPST(), B)
    # attic with gilt garlands, cartouche and statues
    box('op_attic', (29.2, 1.4, 4.0), (0, -29.4, 23.1), OPST(), B)
    for k in range(6):
        x = -12 + k * 4.8
        if abs(x) < 3: continue
        box(f'op_attic_panel{k}', (3.4, .1, 2.2), (x, -30.15, 23.1), GMARB(), B)
        tube(f'op_garland{k}', [(x - 1.4, -30.25, 23.9), (x - .7, -30.35, 23.0), (x, -30.4, 22.7), (x + .7, -30.35, 23.0), (x + 1.4, -30.25, 23.9)], .14, GILT(), B, 8)
    cart = node('op_cartouche', B, (0, -30.2, 23.3))
    torus('op_cart_ring', 1.6, .18, (0, 0, 0), GILT(), cart, 48, 8, rot=(U, 0, 0)); cart.scale = (1.2, 1, .8)
    cyl('op_cart_disc', 1.55, .12, (0, .05, 0), GMARB(), cart, 48, rot=(U, 0, 0))
    gilt_lyre('op_cart_lyre', cart, (0, -.15, -1.0), .9)
    box('op_attic_cap', (30, 1.8, .4), (0, -29.4, 25.3), OPST(), B, bev=.04)
    for s in (-1, 1):
        place(winged_statue, B, f'op_attic_statue{s}', (s * 12.0, -29.6, 25.5), 0, .9)
    # inner wall with the three doors (ground) and seven windows (upper)
    iw = node('op_innerwall', B, (0, -25.6, 0))
    arch_wall('op_iw_low', iw, -14.4, 14.4, 0, 8.0, .8, OPST(), [(x, 2.6, 0, 3.4) for x in (-6, 0, 6)])
    arch_wall('op_iw_up', iw, -14.4, 14.4, 8.0, 21.0, .8, OPST(), [(x, 2.4, 10.0, 15.0) for x in bays])
    for k, x in enumerate(bays): arch_glass(f'op_iw_win{k}', iw, x, 2.4, 10.0, 15.0, 0, .9 + .05 * k)
    DOORS = []
    for k, x in enumerate((-6, 0, 6)):
        cyl(f'op_door_fan{k}', 1.3, .1, (x, 0, 3.4), GLASS(), iw, 24, rot=(U, 0, 0))
        torus(f'op_door_arch{k}', 1.38, .1, (x, -.45, 3.4), GILT(), iw, 32, 6, rot=(U, 0, 0), arc=math.pi)
        for s in (-1, 1):
            lf = node(f'op_door{k}{s}', iw, (x + s * 1.3, .2, 0))
            box(f'op_door_leaf{k}{s}', (1.28, .1, 3.38), (-s * .64, 0, 1.69), WOODD(), lf, bev=.01)
            for j, (zz, hh) in enumerate(((.9, 1.2), (2.5, 1.3))):
                box(f'op_door_pan{k}{s}{j}', (.9, .14, hh), (-s * .64, 0, zz), mat('DoorGlassGilt', 0xe8d8a8, .8, .2), lf)
            sphere(f'op_door_knob{k}{s}', .05, (-s * 1.15, -.09, 1.1), GILT(), lf, 10, 8)
            DOORS.append((lf, s))
            clip(lf, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.5, (0, 0, -s * 1.5))])
    # corner pavilions (solid) with copper domes
    for s in (-1, 1):
        pv = node(f'op_pav{s}', B, (s * 19.2, -24.2, 0))
        box(f'op_pav_body{s}', (9.6, 12.4, 22), (0, 0, 11), OPST(), pv)
        box(f'op_pav_base{s}', (10.0, 12.8, 1.2), (0, 0, .6), OPSTD(), pv)
        box(f'op_pav_cornice{s}', (10.6, 13.0, .6), (0, 0, 22.2), OPST(), pv, bev=.05)
        for z in (8.0, 15.5):
            box(f'op_pav_band{s}{z}', (9.8, 12.6, .35), (0, 0, z), OPSTD(), pv)
        for sx in (-1, 1):
            box(f'op_pav_pil{s}{sx}', (.8, .3, 13.0), (sx * 4.2, -6.3, 14.7), OPST(), pv)
        glow_on(arched_window(f'op_pav_win{s}', pv, (0, -6.2, 12.5), 2.6, 5.0, '-y'), .7)
        glow_on(arched_window(f'op_pav_win_s{s}', pv, (s * 4.8, -2, 12.5), 2.0, 4.6, '+x' if s > 0 else '-x'), .8)
        glow_on(arched_window(f'op_pav_win_s2{s}', pv, (s * 4.8, 2.6, 12.5), 2.0, 4.6, '+x' if s > 0 else '-x'), .85)
        box(f'op_pav_niche{s}', (2.6, .4, 5.0), (0, -6.1, 3.6), OPSTD(), pv)
        torus(f'op_pav_oculus{s}', 1.1, .15, (0, -6.3, 18.8), GILT(), pv, 32, 8, rot=(U, 0, 0))
        cyl(f'op_pav_oc_glass{s}', 1.0, .1, (0, -6.15, 18.8), GLASS(), pv, 32, rot=(U, 0, 0))
        cyl(f'op_pav_drum{s}', 3.4, 2.2, (0, 0, 22.5), OPST(), pv, 32)
        lathe(f'op_pav_dome{s}', [(3.8, 24.7), (3.6, 25.6), (3.0, 26.9), (2.0, 28.0), (.8, 28.6), (0, 28.7)], (0, 0, 0), COPPER(), pv, 32)
        for k in range(8):
            a = k * math.pi / 4
            tube(f'op_pav_rib{s}{k}', [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((3.85, 24.7), (3.4, 26.4), (2.1, 28.0), (.6, 28.7))], .07, GILT(), pv, 6)
        lathe(f'op_pav_fin{s}', [(.3, 28.6), (.15, 29.2), (.25, 29.6), (0, 30.6)], (0, 0, 0), GILT(), pv, 12)
    # ================= foyer shell ===================
    for s in (-1, 1):
        sw = node(f'op_sidewall{s}', B, (s * 14.0, -15.5, 0), (0, 0, U))
        arch_wall(f'op_sw{s}', sw, -10.5, 10.5, 0, 21.0, .8, OPST(), [(x, 2.4, 11.0, 16.0) for x in (-5.5, 0, 5.5)])
        for k, x in enumerate((-5.5, 0, 5.5)):
            arch_glass(f'op_sw_win{s}{k}', sw, x, 2.4, 11.0, 16.0, 0, 1.0 + .05 * k)
            box(f'op_sw_pil{s}{k}', (.9, 1.1, 13.0), (x + 2.75, 0, 14.5), OPST(), sw)
        box(f'op_sw_cornice{s}', (21.4, 1.6, .6), (0, 0, 21.0), OPST(), sw)
        box(f'op_sw_dado{s}', (21.0, 1.0, 1.4), (0, 0, .7), RMARB(), sw)
    bw = node('op_backwall', B, (0, -5.9, 0))
    arch_wall('op_bw_low', bw, -14.4, 14.4, 0, 8.0, .8, IVORY(), [(0, 4.4, 0, 3.2)])
    arch_wall('op_bw_up', bw, -14.4, 14.4, 8.0, 21.0, .8, IVORY(), [(0, 5.0, 8.0, 11.0)])
    for nm, w, zs in (('low', 4.4, 3.2), ('up', 5.0, 11.0)):
        torus(f'op_bw_arch_{nm}', w / 2 + .2, .14, (0, -.45, zs), GILT(), bw, 32, 8, rot=(U, 0, 0), arc=math.pi)
    for s in (-1, 1):
        mr = node(f'op_bw_mirror{s}', bw, (s * 9.5, -.45, 0))
        box(f'op_mirror_glass{s}', (3.0, .05, 5.0), (0, 0, 13.8), mat('Mirror', 0xdde6ee, 1, .03), mr)
        for zz in (11.25, 16.35): box(f'op_mirror_fr{s}{zz}', (3.4, .12, .25), (0, 0, zz), GILT(), mr)
        for xx in (-1.6, 1.6): box(f'op_mirror_fv{s}{xx}', (.25, .12, 5.3), (xx, 0, 13.8), GILT(), mr)
    # floor
    box('op_foyer_floor', (27.2, 21.0, .1), (0, -15.5, -.05), mat('FloorMarbleA', 0xece4d4, 0, .18, coat=.6), B)
    for i in range(-5, 6):
        for j in range(8):
            if (i + j) % 2: box(f'op_ftile{i}_{j}', (1.6, 1.6, .005), (i * 2.2, -24 + j * 2.2, .002), mat('FloorMarbleC', 0x8a2a2a, 0, .2, coat=.6), B, rot=(0, 0, math.pi / 4))
    box('op_loggia_ground', (28.8, 4.0, .1), (0, -27.9, -.05), mat('FloorMarbleA', 0xece4d4, 0, .18, coat=.6), B)
    # grand staircase: central flight, landing on a podium, two return flights
    stairs('op_stair_c', B, -3.5, 3.5, -20.0, -12.0, 0, 4.0, MARBLE(), 24)
    RUN = lambda: mat('StairRunner', 0x8e1424, 0, .85)
    stairs('op_runner_c', B, -2.2, 2.2, -20.0, -12.0, .025, 4.025, RUN(), 24)
    box('op_runner_land', (4.4, 5.0, .02), (0, -9.5, 4.01), RUN(), B)
    box('op_landing', (18.0, 5.0, 4.0), (0, -9.5, 2.0), MARBLE(), B)
    box('op_landing_face', (7.0, .1, 3.0), (0, -12.05, 1.6), RMARB(), B)
    for s in (-1, 1):
        stairs(f'op_stair_r{s}', B, min(s * 4.5, s * 7.5), max(s * 4.5, s * 7.5), -12.0, -19.2, 4.0, 8.0, MARBLE(), 24)
        stairs(f'op_runner_r{s}', B, min(s * 5.1, s * 6.9), max(s * 5.1, s * 6.9), -12.0, -19.2, 4.025, 8.025, RUN(), 24)
        balustrade(f'op_bal_ro{s}', B, (s * 7.55, -12.3, 4.0), (s * 7.55, -19.2, 8.0), 1.0, MARBLE(), rail=RMARB())
        box(f'op_stair_top{s}', (4.6, 3.4, .5), (s * 6.7, -20.9, 7.75), MARBLE(), B)
        balustrade(f'op_bal_c{s}', B, (s * 3.55, -20.0, 0), (s * 3.55, -12.0, 4.0), 1.0, MARBLE(), rail=RMARB())
        balustrade(f'op_bal_r{s}', B, (s * 4.45, -12.3, 4.0), (s * 4.45, -19.2, 8.0), 1.0, MARBLE(), rail=RMARB())
        balustrade(f'op_bal_land{s}', B, (s * 3.6, -12.05, 4.0), (s * 4.4, -12.05, 4.0), 1.0, MARBLE())
        lathe(f'op_newel{s}', [(.4, 0), (.35, .2), (.28, .3), (.3, 1.2), (.38, 1.3), (0, 1.32)], (s * 3.55, -20.3, 0), RMARB(), B, 16)
        place(bronze_torchere, B, f'op_newel_torch{s}', (s * 3.55, -20.3, 1.32), 0, .7)
    # galleries at +8 m on columns, balustrades, upper colonnade
    box('op_gal_front', (27.2, 3.1, .5), (0, -24.05, 7.75), MARBLE(), B)
    box('op_gal_back', (27.2, 2.2, .5), (0, -7.4, 7.75), MARBLE(), B)
    for s in (-1, 1): box(f'op_gal_side{s}', (4.6, 14.0, .5), (s * 11.3, -15.5, 7.75), MARBLE(), B)
    balustrade('op_bal_gf', B, (-4.4, -22.5, 8.0), (4.4, -22.5, 8.0), 1.0, MARBLE(), rail=RMARB())
    balustrade('op_bal_gb', B, (-9.0, -8.4, 8.0), (9.0, -8.4, 8.0), 1.0, MARBLE(), rail=RMARB())
    for s in (-1, 1):
        balustrade(f'op_bal_gs{s}', B, (s * 9.0, -19.2, 8.0), (s * 9.0, -8.4, 8.0), 1.0, MARBLE(), rail=RMARB())
        for y in (-22.4, -17.0, -12.5, -8.6):
            column(f'op_gcol{s}{y}', (s * 9.0, y, 0), 7.5, .36, B)
            column(f'op_ucol{s}{y}', (s * 9.0, y, 8.0), 11.6, .32, B, cap_gold=True)
        for x in (4.5,):
            column(f'op_ucolf{s}', (s * x, -22.6, 8.0), 11.6, .32, B, cap_gold=True)
            column(f'op_ucolb{s}', (s * x, -8.5, 8.0), 11.6, .32, B, cap_gold=True)
    for s in (-1, 1):
        box(f'op_arch_beam_s{s}', (.8, 14.6, 1.0), (s * 9.0, -15.5, 19.9), IVORY(), B)
    box('op_arch_beam_f', (18.8, .8, 1.0), (0, -22.6, 19.9), IVORY(), B)
    box('op_arch_beam_b', (18.8, .8, 1.0), (0, -8.5, 19.9), IVORY(), B)
    # ceiling with painted glowing panels and two chandeliers
    box('op_foyer_ceil', (28.8, 21.6, .6), (0, -15.5, 21.1), IVORY(), B)
    pm = PAINT()
    for k, (yc, L) in enumerate(((-19.0, 6.4), (-12.0, 6.4))):
        box(f'op_ceil_paint{k}', (16.8, L, .04), (0, yc, 20.78), pm[k % 4], B)
        for xx in (-8.6, 8.6): box(f'op_ceil_frv{k}{xx}', (.35, L + .7, .25), (xx, yc, 20.7), GILT(), B)
        for yy in (yc - L / 2 - .17, yc + L / 2 + .17): box(f'op_ceil_frh{k}{yy}', (17.6, .35, .25), (0, yy, 20.7), GILT(), B)
    box('op_ceil_mid', (16.8, .5, .3), (0, -15.5, 20.65), GILT(), B)
    for k, y in enumerate((-19.0, -12.0)): place(grand_chandelier, B, f'op_foyer_chand{k}', (0, y, 20.75 - 5.4), 0, 1.0, drop=3.0)
    # ================= auditorium ===================
    AU = node('op_aud', B, (0, 10, 0))
    cyl('au_floor', 15.8, .1, (0, 0, -.1), mat('AudCarpet', 0x5c0d18, 0, .9), AU, 96)
    for nm, z0, z1, gap in (('l0', 0, TIERS[0], .2), ('l1', TIERS[0], TIERS[1], 0), ('l2', TIERS[1], TIERS[2], .2), ('l3', TIERS[2], CEIL + .3, 0)):
        if gap:
            tapered_shell(f'au_liner_{nm}a', AU, 12.95, 13.2, 12.95, 13.2, z0, z1, DAMASK(), A0, AM - gap, 72)
            tapered_shell(f'au_liner_{nm}b', AU, 12.95, 13.2, 12.95, 13.2, z0, z1, DAMASK(), AM + gap, A1, 72)
        else:
            tapered_shell(f'au_liner_{nm}', AU, 12.95, 13.2, 12.95, 13.2, z0, z1, DAMASK(), A0, A1, 144)
    D0, D1 = math.pi - .73, 2 * math.pi + .73
    for nm, z0, z1, gap in (('d0', 0, 5.5, .17), ('d0b', 5.5, 8.0, 0), ('d1', 8.0, 12.6, .17), ('d2', 12.6, 27.0, 0)):
        if gap:
            tapered_shell(f'au_drum_{nm}a', AU, 15.0, 15.8, 15.0, 15.8, z0, z1, OPST(), D0, AM - gap, 72)
            tapered_shell(f'au_drum_{nm}b', AU, 15.0, 15.8, 15.0, 15.8, z0, z1, OPST(), AM + gap, D1, 72)
        else:
            tapered_shell(f'au_drum_{nm}', AU, 15.0, 15.8, 15.0, 15.8, z0, z1, OPST(), D0, D1, 144)
    arc_slab('au_royal_pass', 0, 0, 13.2, 15.0, AM - .3, AM + .3, 7.7, 8.0, MARBLE(), AU, 12)
    # box tiers
    for t, z in enumerate(TIERS):
        arc_slab(f'au_tier{t}', 0, 0, 10.5, 12.95, A0, A1, z - .35, z, IVORY(), AU, 120)
        arc_slab(f'au_tier_soffit{t}', 0, 0, 10.38, 10.62, A0, A1, z - .55, z - .35, GILT(), AU, 120)
        arc_slab(f'au_parapet{t}', 0, 0, 10.35, 10.6, A0, A1, z, z + 1.0, IVORY(), AU, 120)
        for zz in (.15, .8): arc_slab(f'au_parapet_band{t}_{zz}', 0, 0, 10.3, 10.36, A0, A1, z + zz, z + zz + .1, GILT(), AU, 120)
        arc_slab(f'au_parapet_cush{t}', 0, 0, 10.28, 10.66, A0, A1, z + 1.0, z + 1.12, VEL(), AU, 120)
        hgt = (TIERS[t + 1] if t < 2 else GAL) - z - .55
        lamps = glow_on(node(f'au_lamps{t}', AU), 1.2 + .25 * t)
        a = A0 + .09; obs = []
        while a < A1 - .05:
            royal = t == 1 and abs(a - AM) < .26
            c, s_ = math.cos(a), math.sin(a)
            if not royal:
                obs.append(box(f'au_div{t}_{a:.2f}', (2.45, .1, hgt), (11.72 * c, 11.72 * s_, z + hgt / 2), DAMASK(), AU, rot=(0, 0, a)))
                obs.append(box(f'au_divcap{t}_{a:.2f}', (.18, .16, hgt), (10.5 * c, 10.5 * s_, z + hgt / 2), IVORY(), AU, rot=(0, 0, a)))
                sphere(f'au_lamp{t}_{a:.2f}', .09, (10.42 * c, 10.42 * s_, z + 1.75), BULB(), lamps, 8, 6, (1, 1, 1.3))
                obs.append(stick(f'au_lamparm{t}_{a:.2f}', (10.5 * c, 10.5 * s_, z + 1.5), (10.42 * c, 10.42 * s_, z + 1.65), .015, GILT(), AU, 4))
            a += .19
        for k in range(int((A1 - A0) / .07)):
            aa = A0 + .035 + k * .07
            obs.append(sphere(f'au_medal{t}_{k}', .1, (10.32 * math.cos(aa), 10.32 * math.sin(aa), z + .5), GILT(), AU, 8, 6, (1, .35, 1.3)))
        join(f'au_tierdeco{t}', obs, AU)
    # royal box canopy
    for s in (-1, 1):
        a = AM + s * .26
        column(f'au_royal_col{s}', (10.5 * math.cos(a), 10.5 * math.sin(a), 8.0), 3.4, .16, AU, cap_gold=True)
    arc_slab('au_royal_canopy', 0, 0, 10.2, 12.9, AM - .3, AM + .3, 11.15, 11.6, VEL(), AU, 16)
    arc_slab('au_royal_fringe', 0, 0, 10.18, 10.25, AM - .3, AM + .3, 10.9, 11.2, GILT(), AU, 16)
    cr = node('au_royal_crown', AU, (0, -10.25, 11.8))
    lathe('au_crown_s', [(.45, 0), (.5, .15), (.35, .25), (.42, .55), (.2, .7), (.12, .95), (0, 1.0)], (0, 0, 0), GILT(), cr, 16)
    # top gallery with stepped benches
    arc_slab('au_gallery', 0, 0, 10.5, 12.95, A0, A1, GAL - .35, GAL, IVORY(), AU, 120)
    arc_slab('au_gal_parapet', 0, 0, 10.35, 10.6, A0, A1, GAL, GAL + 1.0, IVORY(), AU, 120)
    arc_slab('au_gal_cush', 0, 0, 10.28, 10.66, A0, A1, GAL + 1.0, GAL + 1.12, VEL(), AU, 120)
    arc_slab('au_gal_band', 0, 0, 10.3, 10.36, A0, A1, GAL + .4, GAL + .5, GILT(), AU, 120)
    for j in range(3):
        r0 = 10.9 + j * .7
        arc_slab(f'au_gal_step{j}', 0, 0, r0, 12.95, A0, A1, GAL, GAL + .35 * (j + 1), IVORY(), AU, 100)
        arc_slab(f'au_gal_bench{j}', 0, 0, r0 + .1, r0 + .5, A0 + .02, A1 - .02, GAL + .35 * (j + 1), GAL + .35 * (j + 1) + .42, VEL(), AU, 100)
    # ceiling, painted ring, rosette, chandelier
    cyl('au_ceiling', 13.3, .5, (0, 0, CEIL), IVORY(), AU, 96)
    lathe('au_ceil_cornice', [(13.0, CEIL - .7), (12.6, CEIL - .6), (12.5, CEIL - .3), (12.2, CEIL - .1), (12.9, CEIL), (13.0, CEIL)], (0, 0, 0), GILT(), AU, 96,
          close_top=False, close_bot=False)
    for k in range(12):
        a0 = k * math.pi / 6
        arc_slab(f'au_ceil_paint{k}', 0, 0, 4.3, 12.0, a0 + .03, a0 + math.pi / 6 - .03, CEIL - .06, CEIL - .01, pm[k % 4], AU, 10)
        box(f'au_ceil_rib{k}', (7.9, .3, .25), (8.15 * math.cos(a0), 8.15 * math.sin(a0), CEIL - .12), GILT(), AU, rot=(0, 0, a0))
    torus('au_ceil_ring_o', 12.1, .18, (0, 0, CEIL - .1), GILT(), AU, 128, 8)
    torus('au_ceil_ring_i', 4.2, .22, (0, 0, CEIL - .12), GILT(), AU, 64, 8)
    cyl('au_ceil_centre', 4.1, .04, (0, 0, CEIL - .06), pm[2], AU, 48)
    torus('au_rosette', 1.0, .25, (0, 0, CEIL - .15), GILT(), AU, 32, 8)
    ch = node('au_chandelier', AU, (0, 0, CEIL - .1))
    for g in opera_chandelier(ch, drop=1.6): glow_on(g, 1.0)
    # raked stalls: 13 curved rows around the stage front, seats joined per row
    S = Vector((0, 9.0))
    for k in range(13):
        R = 5.2 + k * 1.05; z = k * .14
        smax = min((161.0 - 81 - (R + .55) ** 2) / (18 * (R + .55)), -4.2 / R)
        ph = max(.08, math.asin(min(1, max(-1, -smax))))
        t0, t1 = math.pi + ph, 2 * math.pi - ph
        if k: arc_slab(f'au_rake{k}', 0, 9.0, R - .53, R + .53, t0, t1, 0, z, mat('AudCarpet', 0x5c0d18, 0, .9), AU, 48)
        box(f'au_aisle{k}', (1.2, 1.06, .012), (0, 9.0 - R, z + .006), mat('AisleRunner', 0xa01828, 0, .8), AU)
        obs = []; seats = []; dth = .58 / R; th = t0 + dth / 2
        while th < t1 - dth / 3:
            x = R * math.cos(th); y = 9.0 + R * math.sin(th)
            if abs(x) > .75 and abs(abs(th - AM) - .62) * R > .5:
                p = node(f'au_seat{k}_{len(obs)}', AU, (x, y, z), (0, 0, math.atan2(math.cos(th), -math.sin(th))))
                obs += mk_seat(p, AU); seats.append(p)
            th += dth
        if obs:
            join(f'au_seatrow{k}', obs, AU)
            for p in seats:
                for c in list(p.children_recursive): bpy.data.objects.remove(c, do_unlink=True)
                bpy.data.objects.remove(p, do_unlink=True)
    # orchestra pit
    box('au_pit_front', (14.4, .25, 1.1), (0, 5.5, .55), WOODD(), AU)
    box('au_pit_front_cap', (14.6, .35, .08), (0, 5.5, 1.14), GILT(), AU)
    for s in (-1, 1):
        box(f'au_pit_side{s}', (.25, 4.1, 1.1), (s * 7.2, 7.55, .55), WOODD(), AU)
        box(f'au_pit_side_cap{s}', (.35, 4.1, .08), (s * 7.2, 7.55, 1.14), GILT(), AU)
    place(conductor_podium, AU, 'au_conductor', (0, 6.2, 0))
    obs = []; stand_l = glow_on(node('au_stand_lamps', AU), 1.8)
    for ring, (R, n) in enumerate(((1.7, 7), (2.8, 11))):
        for j in range(n):
            a = math.radians(25 + j * 130 / (n - 1)); x = math.cos(a) * R * 2.1; y = 6.2 + math.sin(a) * R
            if abs(x) > 6.6 or y > 9.3: continue
            rz = math.atan2(x, 6.2 - y)
            obs += pit_chair(f'au_pchair{ring}_{j}', AU, (x, y, 0), rz)
            sphere(f'au_slamp{ring}_{j}', .035, (x - .5 * math.sin(rz), y + .5 * math.cos(rz), 1.32), BULB(), stand_l, 6, 4)
    join('au_pit_chairs', obs, AU)
    place(concert_harp, AU, 'au_harp', (5.9, 8.6, 0), .3)
    for s, xx in enumerate((-6.2, -5.1)):
        tp = node(f'au_timpani{s}', AU, (xx, 8.7, 0))
        lathe(f'au_timp_bowl{s}', [(.05, .3), (.35, .35), (.5, .55), (.55, .8), (.56, .88)], (0, 0, 0), mat('Copper', 0xb8703a, 1, .3), tp, 32)
        cyl(f'au_timp_head{s}', .56, .02, (0, 0, .88), mat('DrumHead', 0xf0e8d8, 0, .5), tp, 32)
        for k in range(3): stick(f'au_timp_leg{s}{k}', (math.cos(k * 2.1) * .2, math.sin(k * 2.1) * .2, .3), (math.cos(k * 2.1) * .45, math.sin(k * 2.1) * .45, 0), .02, IRON(), tp, 6)
    # ================= proscenium, curtain, stage ===================
    box('pr_wall_l', (9.5, 1.0, 22.0), (-12.25, PY + .5, 11.0), IVORY(), B)
    box('pr_wall_r', (9.5, 1.0, 22.0), (12.25, PY + .5, 11.0), IVORY(), B)
    box('pr_lintel', (15.0, 1.0, 8.5), (0, PY + .5, 17.75), IVORY(), B)
    for s in (-1, 1):
        box(f'pr_frame_v{s}', (.7, .5, 12.0), (s * 7.85, PY - .15, 7.5), GILT(), B, bev=.05)
        box(f'pr_frame_v2{s}', (.25, .5, 12.6), (s * 8.45, PY - .2, 7.8), GILT(), B)
        for x in (9.3, 11.1):
            box(f'pr_colped{s}{x}', (1.0, 1.0, 1.5), (s * x, PY - .55, .75), RMARB(), B)
            column(f'pr_col{s}{x}', (s * x, PY - .55, 1.5), 12.0, .38, B, cap_gold=True)
        box(f'pr_colentab{s}', (3.2, 1.2, .9), (s * 10.2, PY - .55, 13.95), GILT(), B)
        place(winged_statue, B, f'pr_statue{s}', (s * 14.2, PY - 1.0, 0), 0, .75)
    box('pr_frame_top', (16.4, .5, .7), (0, PY - .15, 13.85), GILT(), B, bev=.05)
    box('pr_frame_top2', (17.6, .6, .5), (0, PY - .2, 14.5), GILT(), B)
    pc = node('pr_cartouche', B, (0, PY - .4, 16.6))
    torus('pr_cart_ring', 1.4, .16, (0, 0, 0), GILT(), pc, 48, 8, rot=(U, 0, 0)); pc.scale = (1.4, 1, .9)
    cyl('pr_cart_disc', 1.35, .1, (0, .06, 0), RMARB(), pc, 48, rot=(U, 0, 0))
    text('pr_cart_txt', 'KURO', .9, (0, -.12, -.35), GILT(), pc, .05)
    for s in (-1, 1):
        tube(f'pr_garland{s}', [(s * 2.2, PY - .45, 16.8), (s * 3.6, PY - .5, 15.6), (s * 5.2, PY - .45, 15.5), (s * 6.6, PY - .45, 16.6)], .18, GILT(), B, 8)
        sphere(f'pr_mask{s}', .55, (s * 7.6, PY - .45, 16.4), GILT(), B, 16, 12, (1, .4, 1.25))
    # stage floor, apron, footlights
    box('st_floor', (34.0, 18.8, 1.5), (0, 29.4, .75), STAGEW(), B)
    box('st_apron', (15.0, .9, 1.5), (0, 19.55, .75), STAGEW(), B)
    box('st_apron_face', (15.0, .05, 1.3), (0, 19.08, .7), WOODD(), B)
    box('st_foot_hood', (14.4, .3, .18), (0, 19.3, 1.56), GILT(), B)
    fl = glow_on(node('st_footlights', B, (0, 19.45, 1.5)), 2.0)
    for k in range(36): sphere(f'st_foot{k}', .06, (-7.0 + k * .4, 0, .05), FOOT(), fl, 8, 6)
    # curtain (parts on 'curtain' and in the fly-through)
    cn = node('st_curtain', B, (0, PY + 1.3, 1.5))
    halves = curtain_rig(cn, 7.6, 11.6, 'curtain', [(0, (1, 1, 1)), (1, (1, 1, 1)), (3.0, (.18, 1, 1))])
    # stage house shell
    for s in (-1, 1):
        box(f'st_side{s}', (.8, 18.8, 33.0), (s * 17.4, 29.4, 16.5), OPST(), B)
        for z in (11.0, 22.0): box(f'st_side_band{s}{z}', (1.0, 19.0, .4), (s * 17.4, 29.4, z), OPSTD(), B)
        for k, y in enumerate((24.5, 29.4, 34.3)):
            n = node(f'st_oculus{s}{k}', B, (s * 17.85, y, 27.0), (0, 0, s * U))
            torus(f'st_oc_ring{s}{k}', 1.0, .14, (0, 0, 0), GILT(), n, 32, 8, rot=(U, 0, 0))
            g = glow_on(node(f'st_oc_glow{s}{k}', n, (0, .05, 0)), 1.6)
            cyl(f'st_oc_glow_s{s}{k}', .92, .04, (0, 0, 0), WARM(), g, 32, rot=(U, 0, 0))
        box(f'st_flygal{s}', (2.0, 17.0, .2), (s * 16.0, 29.4, 12.0), IRON(), B)
        box(f'st_flygal_rail{s}', (.06, 17.0, 1.0), (s * 15.05, 29.4, 12.6), IRON(), B)
    box('st_back', (35.6, .8, 33.0), (0, 38.4, 16.5), OPST(), B)
    box('st_front_upper', (35.6, 1.0, 11.0), (0, PY + .5, 27.5), OPST(), B)
    for s in (-1, 1): box(f'st_roof{s}', (19.6, 19.6, .4), (s * 9.15, 29.4, 36.0), COPPER(), B, rot=(0, s * .317, 0))
    for y in (PY + .5, 38.4):
        gn = node(f'st_gable{y}', B, (0, y, 0))
        plate(f'st_gable_p{y}', [[(-17.8, 33.0), (17.8, 33.0), (0, 38.8)]], .8, OPST(), gn)
    gilt_lyre('st_lyre', B, (0, PY + .5, 39.0), 2.2)
    for s in (-1, 1): place(winged_statue, B, f'st_gable_statue{s}', (s * 17.0, PY + .5, 33.0), 0, .9)
    # fly grid, battens, borders, legs
    for k in range(9): box(f'st_grid_y{k}', (.2, 18.0, .3), (-16 + k * 4, 29.4, 30.5), IRON(), B)
    for k in range(5): box(f'st_grid_x{k}', (32, .2, .3), (0, 21.5 + k * 4, 30.6), IRON(), B)
    for k, y in enumerate((23.0, 26.5, 30.0, 33.5)):
        box(f'st_border{k}', (24.0, .1, 4.0), (0, y, 20.0), BLACKV(), B)
        stick(f'st_batten{k}', (-12.5, y, 22.0), (12.5, y, 22.0), .05, IRON(), B, 6)
        for x in (-10, 0, 10): stick(f'st_line{k}{x}', (x, y, 22.0), (x, y, 30.5), .01, IRON(), B, 4)
        for s in (-1, 1): box(f'st_leg{k}{s}', (2.6, .1, 13.0), (s * (9.2 + k * .3), y, 8.0), BLACKV(), B)
        hang = node(f'st_spots{k}', B, (0, y - .4, 18.0))
        for x in (-6, -2, 2, 6):
            sp = node(f'st_spot{k}{x}', hang, (x, 0, 0), (-.6, 0, 0))
            cyl(f'st_spot_b{k}{x}', .18, .45, (0, 0, -.45), BLACKV(), sp, 12)
    # backdrop: glowing night sky over a painted city, moon and stars
    box('st_backdrop', (28.0, .1, 17.0), (0, 36.6, 10.0), SKY(), B)
    box('st_backdrop_low', (28.0, .1, 4.0), (0, 36.5, 3.5), SKY2(), B)
    sphere('st_moon', 1.5, (6.0, 36.4, 13.5), MOON(), B, 24, 16, (1, .2, 1))
    for k in range(60): sphere(f'st_star{k}', random.uniform(.04, .09), (random.uniform(-13, 13), 36.45, random.uniform(7, 18)), STAR(), B, 6, 4, (1, .3, 1))
    city = []
    x = -14.0
    while x < 14.0:
        w = random.uniform(1.2, 2.8); h = random.uniform(3.0, 8.5)
        city.append(box(f'st_city{x:.1f}', (w, .1, h), (x + w / 2, 36.3, 1.5 + h / 2), mat('CityInk', 0x141228, 0, .9), B))
        for j in range(int(h / 1.1)):
            if random.random() < .55: sphere(f'st_cw{x:.1f}_{j}', .1, (x + random.uniform(.3, w - .3), 36.22, 2.3 + j * 1.0), WIN(), B, 6, 4, (1, .3, 1.4))
        x += w + random.uniform(-.2, .4)
    join('st_city', city, B)
    # set: two house flats, a staircase with balcony, a lamp post and a bench
    for s in (-1, 1):
        hf = node(f'st_house{s}', B, (s * 6.0, 29.0, 1.5))
        box(f'st_house_f{s}', (4.6, .2, 9.0), (0, 0, 4.5), mat('SetPlaster', 0xc9b48e, 0, .8), hf)
        box(f'st_house_roof{s}', (5.0, .3, .6), (0, 0, 9.2), COPPER(), hf)
        for i in range(2):
            for j in range(3):
                wx = -1.2 + i * 2.4; wz = 2.0 + j * 2.4
                box(f'st_hw{s}{i}{j}', (.9, .06, 1.4), (wx, -.12, wz), WIN() if (i + j + (s > 0)) % 2 else mat('SetShutter', 0x2a4a3a, 0, .7), hf)
                box(f'st_hws{s}{i}{j}', (1.2, .3, .12), (wx, -.2, wz - .8), mat('SetPlaster', 0xc9b48e, 0, .8), hf)
    stairs('st_setstair', B, -2.0, 2.0, 27.0, 32.0, 1.5, 5.5, mat('SetStone', 0x9a8c74, 0, .8), 16)
    box('st_set_balcony', (6.0, 2.4, .3), (0, 33.2, 5.35), mat('SetStone', 0x9a8c74, 0, .8), B)
    balustrade('st_set_bal', B, (-3.0, 34.3, 5.5), (3.0, 34.3, 5.5), 1.0, mat('SetStone', 0x9a8c74, 0, .8))
    lp = node('st_lamppost', B, (3.6, 25.0, 1.5))
    lathe('st_lp_post', [(.18, 0), (.12, .3), (.06, .4), (.05, 3.6), (.09, 3.7), (0, 3.72)], (0, 0, 0), IRON(), lp, 12)
    lathe('st_lp_cage', [(.06, 3.7), (.22, 3.85), (.25, 4.3), (.1, 4.5), (0, 4.6)], (0, 0, 0), IRON(), lp, 6, smooth=False)
    g = glow_on(node('st_lp_glow', lp, (0, 0, 4.1)), 2.4)
    sphere('st_lp_glow_s', .17, (0, 0, 0), GLOBE(), g, 12, 8, (1, 1, 1.3))
    bn = node('st_bench', B, (-4.0, 24.5, 1.5))
    for k in range(4): box(f'st_bench_slat{k}', (1.8, .1, .04), (0, -.15 + k * .1, .45), STAGEW(), bn)
    for k in range(3): box(f'st_bench_back{k}', (1.8, .04, .08), (0, .22, .6 + k * .14), STAGEW(), bn)
    for s in (-1, 1): box(f'st_bench_leg{s}', (.06, .45, .45), (s * .8, 0, .22), IRON(), bn)
    # ================= exterior of the drum and dome ===================
    for z in (8.0, 16.0): tapered_shell(f'au_drum_band{z}', AU, 15.75, 16.0, 15.75, 16.0, z - .2, z + .2, OPSTD(), D0, D1, 120)
    cornice_ring('au_drum_cornice', AU, 15.0, 16.3, 27.0, .8, OPST(), 128)
    for k in range(16):
        a = k * 2 * math.pi / 16
        aa = (a - D0) % (2 * math.pi)
        if aa > (D1 - D0): continue
        on = oriented(f'au_pilaster{k}', AU, (16.0 * math.cos(a), 16.0 * math.sin(a), 0), a)
        box(f'au_pil_s{k}', (1.0, .4, 26.0), (0, 0, 13.6), OPST(), on)
        box(f'au_pil_cap{k}', (1.3, .55, .5), (0, -.05, 26.4), GILT(), on)
        a2 = a + math.pi / 16; aa2 = (a2 - D0) % (2 * math.pi)
        if aa2 > (D1 - D0) - .05 or aa2 < .05: continue
        on2 = oriented(f'au_bay{k}', AU, (15.85 * math.cos(a2), 15.85 * math.sin(a2), 0), a2)
        box(f'au_niche{k}', (2.0, .25, 5.0), (0, -.05, 11.5), OPSTD(), on2)
        torus(f'au_niche_arch{k}', 1.0, .12, (0, -.18, 14.0), GILT(), on2, 24, 6, rot=(U, 0, 0), arc=math.pi)
        torus(f'au_oculus{k}', .8, .12, (0, -.2, 21.5), GILT(), on2, 24, 6, rot=(U, 0, 0))
        g = glow_on(node(f'au_oc_glow{k}', on2, (0, -.12, 21.5)), 1.3 + .04 * k)
        cyl(f'au_oc_glow_s{k}', .72, .04, (0, 0, 0), WARM(), g, 24, rot=(U, 0, 0))
    prof = [(16.2, 27.8), (15.9, 28.6), (14.6, 30.8), (12.2, 32.9), (8.6, 34.6), (4.6, 35.6), (2.4, 35.9), (0, 35.9)]
    lathe('au_dome', prof, (0, 0, 0), COPPER(), AU, 96)
    for k in range(24):
        a = k * 2 * math.pi / 24
        tube(f'au_dome_rib{k}', [(math.cos(a) * (r + .08), math.sin(a) * (r + .08), z + .08) for r, z in prof[:-1]], .1, GILT(), AU, 6)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        if math.sin(a) > .6: continue
        n = node(f'au_dormer{k}', AU, (14.9 * math.cos(a), 14.9 * math.sin(a), 30.3), (U - .55, 0, a + U))
        torus(f'au_dormer_r{k}', .75, .14, (0, 0, 0), GILT(), n, 24, 6)
        g = glow_on(node(f'au_dormer_g{k}', n, (0, 0, .02)), 1.5)
        cyl(f'au_dormer_gs{k}', .65, .05, (0, 0, 0), WARM(), g, 24)
    # lantern on top + gilt lyre
    cyl('au_lantern', 2.2, 2.4, (0, 0, 35.8), OPST(), AU, 32)
    lg = glow_on(node('au_lantern_glow', AU, (0, 0, 37.0)), 2.6)
    for k in range(12):
        a = k * math.pi / 6
        box(f'au_lantern_win{k}', (.7, .1, 1.5), (2.22 * math.cos(a), 2.22 * math.sin(a), 0), WARM(), lg, rot=(0, 0, a + U))
    lathe('au_lantern_cap', [(2.6, 38.2), (2.4, 38.6), (1.4, 39.4), (.4, 39.8), (0, 39.9)], (0, 0, 0), COPPER(), AU, 32)
    gilt_lyre('au_lyre', AU, (0, 0, 39.8), 1.6)
    # ================= foyer hip roof ===================
    z0, zr = 21.4, 25.5
    solid('op_foyer_roof', [(-14.4, -25.6, z0), (14.4, -25.6, z0), (14.4, -4.6, z0), (-14.4, -4.6, z0), (0, -21, zr), (0, -10, zr)],
          [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)], COPPER(), B)
    box('op_loggia_roof', (29.4, 4.6, .5), (0, -27.9, 21.2), OPST(), B)
    # ================= fly-through =================
    cam_doors = [(lf, 'rotation_euler', (0, 0, 0), (0, 0, -s * 1.5)) for lf, s in DOORS]
    flycam(rt, [(0, (0, -96, 7.0), (U + .06, 0, 0)), (4, (0, -64, 5.0), (U + .06, 0, 0)), (7, (0, -38, 2.9), (U + .03, 0, 0)),
                (8.6, (0, -29, 2.8), (U + .05, 0, 0)), (10, (0, -24, 2.9), (U + .22, 0, 0)), (12.5, (0, -17.5, 6.2), (U + .15, 0, 0)),
                (14.5, (0, -11.5, 9.6), (U + .05, 0, 0)), (16, (0, -6.5, 10.6), (U + .0, 0, 0)), (17.5, (0, -2.5, 10.7), (U - .05, 0, 0)),
                (19.5, (0, 5.0, 10.2), (U - .12, 0, 0)), (22, (0, 11.5, 8.2), (U - .08, 0, 0))],
           cam_doors, (7.0, 9.0))
    for h in halves:
        clip(h, 'flythrough', 'scale', [(0, (1, 1, 1)), (18.0, (1, 1, 1)), (21.0, (.18, 1, 1)), (22, (.18, 1, 1))])
    finish(3.0)
operahouse.keep_origin = True

ASSETS = {'ka_lm_operahouse': operahouse, 'ka_opera_seat': opera_seat, 'ka_opera_chandelier': opera_chandelier,
          'ka_opera_curtain': opera_curtain, 'ka_conductor_podium': conductor_podium, 'ka_concert_harp': concert_harp,
          'ka_opera_glasses': opera_glasses, 'ka_bronze_torchere': bronze_torchere}
if __name__ == '__main__': run(ASSETS)
