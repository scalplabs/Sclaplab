"""Hero piece: grand domed rotunda (neoclassical, real scale in meters). Stepped podium & grand stair, 8-column portico with pediment,
cella with arched windows & pilasters, drum peristyle of 24 columns, ribbed slate-blue dome with gilded ribs, lantern & finial,
curved twin colonnades with statues embracing a long reflecting pool, lamp posts and cypress rows.
Walk-in interior: bronze doors open onto a marble hall (verde/rosso medallion floor, 16-column inner colonnade, coffered ceiling),
an open well with a balcony up into the drum and a coffered inner dome with a sky oculus, furnished with the a_museum props
(winged statue in a rope ring, crystal chandelier, display cases, benches, info desk, sconces, paintings, banners, palms).
Clips: 'illuminate' (windows, oculi, lamps and pool lights come on in a wave, 0-3 s; rest pose is lit),
'open' (doors swing open, 0-3 s), 'flythrough' (20 s: node cam_flythrough glides from the plaza up the stair, through the
doors and tilts up into the dome; doors open on the way. Parent a camera to its child node cam_lens),
plus the props' own clips (statue 'glint', chandelier 'sway'/'flicker', cases 'spin', sconces 'flicker', palms/banners/ropes 'sway').
run: python3 a_hero_arch.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_meta2 import M_glow

OFF = (.001,) * 3
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
MARBLE = lambda: mat('HeroMarble', 0xf1ebdf, 0, .45, coat=.15)
STONE = lambda: mat('HeroStone', 0xd9cfbd, 0, .6)
PAVE = lambda: mat('HeroPaving', 0xcdc3b2, 0, .7)
DOME = lambda: mat('HeroDome', 0x37536b, .35, .32, coat=.4)
GOLD = lambda: mat('HeroGold', 0xd8b04a, 1, .22)
BRONZE = lambda: mat('HeroBronze', 0x5a3e24, .8, .35)
GLASS = lambda: mat('HeroWindowGlass', 0x18202c, .3, .08, coat=1)
WARM = lambda: M_glow('HeroWarmLight', 0xffc47a, 5)
GLOWS = []

def column(name, loc, H, R, parent, n=24, cap_gold=False):
    x, y, z = loc
    c = node(name, parent, (x, y, z))
    box(f'{name}_plinth', (R * 2.6, R * 2.6, R * .35), (0, 0, R * .175), MARBLE(), c, bev=R * .03)
    sh = H - R * .35 - R * 1.0
    prof = [(R * 1.2, R * .35), (R * 1.22, R * .45), (R * 1.08, R * .55), (R * 1.12, R * .65), (R * 1.0, R * .75)]
    for i in range(1, 9):
        u = i / 8; prof.append((R * (1.0 - .14 * u ** 1.6), R * .75 + sh * u))
    zt = R * .75 + sh
    prof += [(R * .95, zt + R * .08), (R * .9, zt + R * .14), (R * 1.15, zt + R * .45), (R * 1.32, zt + R * .62), (0, zt + R * .62)]
    lathe(f'{name}_shaft', prof, (0, 0, 0), MARBLE(), c, n, smooth=True, angle=50)
    box(f'{name}_abacus', (R * 2.9, R * 2.9, R * .22), (0, 0, zt + R * .73), GOLD() if cap_gold else MARBLE(), c, bev=R * .02)
    for s in (-1, 1):
        cyl(f'{name}_volute{s}', R * .28, R * 2.7, (s * R * 1.25, -R * 1.35, zt + R * .5), MARBLE(), c, 12, rot=(-math.pi / 2, 0, 0))
    return c

def glow_on(o, t0):
    GLOWS.append((o, t0))

def arched_window(name, parent, loc, w, h, face='-y', frame=True, glowm=None):
    """window centered at loc on a wall facing `face`; recess, glass, warm glow panel, gold keystone"""
    x, y, z = loc
    rz = {'-y': 0, '+y': math.pi, '-x': -math.pi / 2, '+x': math.pi / 2}[face]
    g = node(name, parent, loc, (0, 0, rz))
    box(f'{name}_surround', (w + .5, .25, h + w * .5 + .3), (0, -.1, 0), STONE(), g, bev=.04)
    box(f'{name}_glass', (w, .1, h), (0, -.2, -w * .25), GLASS(), g)
    cyl(f'{name}_arch', w / 2, .1, (0, -.15, h / 2 - w * .25), GLASS(), g, 24, rot=(math.pi / 2, 0, 0))
    gl = node(f'{name}_glow', g, (0, -.26, 0))
    gm = glowm or WARM()
    box(f'{name}_glow_s', (w * .92, .02, h * .95), (0, 0, -w * .25), gm, gl)
    cyl(f'{name}_glow_arch', w * .46, .02, (0, .01, h / 2 - w * .25), gm, gl, 24, rot=(math.pi / 2, 0, 0))
    for k in range(1, 4): box(f'{name}_mullion{k}', (.06, .05, h), (-w / 2 + k * w / 4, -.29, -w * .25), BRONZE(), g)
    box(f'{name}_transom', (w, .05, .06), (0, -.29, h * .1), BRONZE(), g)
    if frame:
        box(f'{name}_keystone', (.35, .3, .55), (0, -.25, h / 2 + w * .25 + .05), GOLD(), g, bev=.03)
        box(f'{name}_sill', (w + .8, .5, .2), (0, -.3, -h / 2 - w * .25 - .1), MARBLE(), g, bev=.03)
    return gl

def dentil_band(name, parent, x0, x1, y, z, axis='x', step=.55):
    n = int(abs(x1 - x0) / step)
    for k in range(n + 1):
        v = x0 + (x1 - x0) * k / n
        box(f'{name}{k}', (.25, .3, .35) if axis == 'x' else (.3, .25, .35), (v, y, z) if axis == 'x' else (y, v, z), MARBLE(), parent)

def cornice_ring(name, parent, r_in, r_out, z, h, m, n=96):
    prof = [(r_in, z), (r_out, z), (r_out * 1.01, z + h * .3), (r_out * 1.03, z + h * .7), (r_out * 1.03, z + h), (r_in, z + h)]
    if r_in > 0:   # open ring (hollow building): close the profile loop instead of capping the hole
        return lathe(name, prof + [(r_in, z)], (0, 0, 0), m, parent, n, smooth=True, angle=40, close_top=False, close_bot=False)
    return lathe(name, prof, (0, 0, 0), m, parent, n, smooth=True, angle=40)

def annulus(name, parent, r0, r1, z0, z1, m, n=96):
    return lathe(name, [(r0, z0), (r1, z0), (r1, z1), (r0, z1), (r0, z0)], (0, 0, 0), m, parent, n, smooth=True, angle=40, close_top=False, close_bot=False)

def frame(name, parent, ho, hi, z0, z1, m, door=None, bev=0):
    """square ring of 4 boxes (outer half ho, inner half hi); door=(half_w, z_top) cuts an opening in the -y side"""
    t = ho - hi; zc, h = (z0 + z1) / 2, z1 - z0
    for s in (-1, 1): box(f'{name}_x{s}', (t, 2 * ho, h), (s * (ho - t / 2), 0, zc), m, parent, bev=bev)
    box(f'{name}_yp', (2 * hi, t, h), (0, ho - t / 2, zc), m, parent, bev=bev)
    if door is None:
        box(f'{name}_ym', (2 * hi, t, h), (0, -(ho - t / 2), zc), m, parent, bev=bev)
    else:
        w, ztop = door
        for s in (-1, 1): box(f'{name}_ym{s}', (hi - w, t, h), (s * (w + (hi - w) / 2), -(ho - t / 2), zc), m, parent, bev=bev)
        if ztop < z1: box(f'{name}_ym_lintel', (2 * w, t, z1 - ztop), (0, -(ho - t / 2), (ztop + z1) / 2), m, parent, bev=bev)

def square_ring(name, parent, half, r, z0, z1, m, n=96):
    """square slab (half size) with a round hole of radius r"""
    import bmesh
    bm = bmesh.new(); R = []
    for i in range(n):
        a = 2 * math.pi * i / n; c, s_ = math.cos(a), math.sin(a); k = half / max(abs(c), abs(s_))
        R.append([bm.verts.new(v) for v in ((r * c, r * s_, z0), (k * c, k * s_, z0), (k * c, k * s_, z1), (r * c, r * s_, z1))])
    for i in range(n):
        A, B = R[i], R[(i + 1) % n]
        for j in range(4): bm.faces.new((A[j], B[j], B[(j + 1) % 4], A[(j + 1) % 4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); shade(o, False); return o


def arc_slab(name, cx, cy, r0, r1, a0, a1, z0, z1, m, parent, n=40):
    """annular sector solid (curved entablature / step) centred at (cx, cy)"""
    import bmesh
    bm = bmesh.new(); rings = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; c, s_ = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((cx + r * c, cy + r * s_, z)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    for i in range(n):
        A, B = rings[i], rings[i + 1]
        for k in range(4): bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); shade(o, True, 30); return o


# ==================================================================== interior (walk-in: door, hall, colonnade, coffered dome)
import a_museum as MU
DAY = lambda: M_glow('HeroDaylight', 0xe4eeff, 3.5)
FLOOR_A = lambda: mat('FloorMarbleA', 0xece4d4, 0, .18, coat=.6)
FLOOR_B = lambda: mat('FloorMarbleB', 0x24453c, 0, .15, coat=.7)
FLOOR_C = lambda: mat('FloorMarbleC', 0x8a2a2a, 0, .2, coat=.6)
DADO = lambda: mat('DadoMarble', 0x6a5a48, 0, .25, coat=.5)
DOME_IN = lambda: mat('DomeInterior', 0xf2ead8, 0, .5, double=True)
COFFER = lambda: mat('CofferShade', 0xc9bea6, 0, .6)
CEIL_BLUE = lambda: mat('CofferBlue', 0x2f4a66, 0, .5)
RZD = {'-y': 0, '+y': math.pi, '-x': -math.pi / 2, '+x': math.pi / 2}

def place(fn, parent, name, loc, rz=0, sc=1, **kw):
    n = node(name, parent, loc, (0, 0, rz)); n.scale = (sc,) * 3
    fn(n, **kw); return n

def wall_pt(wall, v, z, d=8.5):
    """wall in -x,+x,+y,-y; returns (location on inner face, inward direction)"""
    sgn = -1 if wall[0] == '-' else 1
    loc = (sgn * d, v, z) if wall[1] == 'x' else (v, sgn * d, z)
    inward = ('+' if sgn < 0 else '-') + wall[1]
    return loc, inward

def interior(rt, CZ0, CZ1, DZ0, RZ, DB, DOORS):
    DW = 2.2; FZ = CZ0 + .06
    # ---------------- floor: marble with verde border, rosso/verde medallion and star
    box('in_floor', (17, 17, .06), (0, 0, CZ0 + .03), FLOOR_A(), rt)
    for k in range(-5, 6):
        box(f'in_joint_x{k}', (.025, 15, .004), (k * 1.5, 0, FZ + .001), mat('FloorJoint', 0xc8bca6, 0, .4), rt)
        box(f'in_joint_y{k}', (15, .025, .004), (0, k * 1.5, FZ + .001), mat('FloorJoint', 0xc8bca6, 0, .4), rt)
    frame('in_border', rt, 8.5, 7.7, FZ, FZ + .006, FLOOR_B())
    frame('in_border_gold', rt, 7.62, 7.5, FZ, FZ + .006, GOLD())
    for i, (r0, r1, m) in enumerate(((0, 1.6, FLOOR_B()), (1.6, 1.75, GOLD()), (1.75, 3.4, FLOOR_C()), (3.4, 3.55, GOLD()), (3.55, 4.4, FLOOR_B()), (4.4, 4.52, GOLD()))):
        if r0 == 0: cyl(f'in_medal{i}', r1, .006, (0, 0, FZ), m, rt, 96)
        else: annulus(f'in_medal{i}', rt, r0, r1, FZ, FZ + .006, m)
    for k in range(16):
        a = k * 2 * math.pi / 16
        st = extrude_shape(f'in_star{k}', [(-.42, 0), (.42, 0), (0, 1.62)], .004, FLOOR_A() if k % 2 else GOLD(), rt)
        st.rotation_euler = (math.pi / 2, 0, a); st.location = (1.75 * math.sin(a), -1.75 * math.cos(a), FZ + .008)
    # ---------------- walls: dado, rails, mid band, cornice, pilasters
    frame('in_dado', rt, 8.5, 8.4, CZ0, CZ0 + 1.2, DADO(), (DW, CZ0 + 99))
    frame('in_dado_rail', rt, 8.5, 8.34, CZ0 + 1.2, CZ0 + 1.32, GOLD(), (DW, CZ0 + 99))
    frame('in_band', rt, 8.5, 8.38, CZ0 + 6.0, CZ0 + 6.35, MARBLE(), (DW, CZ0 + 99))
    frame('in_cornice', rt, 8.5, 8.15, CZ1 - .45, CZ1, MARBLE())
    frame('in_cornice_gold', rt, 8.16, 8.1, CZ1 - .5, CZ1 - .44, GOLD())
    pil = [('-x', v) for v in (-3, 3)] + [('+x', v) for v in (-3, 3)] + [('-y', v) for v in (-4.2, 4.2)]
    for i, (w, v) in enumerate(pil):
        loc, inward = wall_pt(w, v, (CZ0 + 1.32 + CZ1 - .45) / 2, 8.35)
        rz = RZD[inward]
        g = node(f'in_pilaster{i}', rt, loc, (0, 0, rz))
        box(f'in_pilaster_s{i}', (1.0, .3, CZ1 - .45 - CZ0 - 1.32), (0, 0, 0), STONE(), g, bev=.03)
        for k in (-1, 1): box(f'in_pilaster_flute{i}{k}', (.08, .05, CZ1 - CZ0 - 2.6), (k * .25, -.16, 0), MARBLE(), g)
        box(f'in_pilaster_cap{i}', (1.3, .45, .35), (0, -.05, (CZ1 - .45 - CZ0 - 1.32) / 2 - .17), GOLD(), g, bev=.03)
        sloc, _ = wall_pt(w, v, CZ0 + 5.0, 8.2)
        place(MU.wall_sconce, rt, f'in_sconce{i}', sloc, rz)
    # ---------------- windows seen from inside (daylight), paintings, banners
    wi = 0
    for w in ('-x', '+x'):
        for v in (-6, 0, 6):
            for zc, h in ((CZ0 + 3.3, 3.6), (CZ0 + 9.0, 3.2)):
                loc, inward = wall_pt(w, v, zc)
                glow_on(arched_window(f'in_win{wi}', rt, loc, 2.0, h, inward, glowm=DAY()), .6 + .05 * wi); wi += 1
    for w, vs in (('+y', (-6, 0, 6)), ('-y', (-6, 6))):
        for v in vs:
            loc, inward = wall_pt(w, v, CZ0 + 9.0)
            glow_on(arched_window(f'in_win{wi}', rt, loc, 2.0, 3.2, inward, glowm=DAY()), .6 + .05 * wi); wi += 1
    for i, v in enumerate((-6, 0, 6)):
        place(MU.framed_painting, rt, f'in_painting{i}', (v, 8.5, CZ0 + 3.7), 0, W=2.6, H=1.75)
    for i, (v, col) in enumerate(((-3, MU.TEAL), (3, MU.MAG))):
        place(MU.hanging_banner, rt, f'in_banner{i}', (v, 8.3, CZ1 - .75), 0, col=col, label='KURO', L=5.6, W=1.5)
    # ---------------- inner colonnade (16 Corinthian-ish columns) + ring entablature
    for k in range(16):
        a = k * 2 * math.pi / 16 + math.pi / 16
        c = column(f'in_col{k}', (math.cos(a) * 6.4, math.sin(a) * 6.4, FZ), 14.3 - FZ, .4, rt, 24, cap_gold=True)
        c.rotation_euler = (0, 0, a - math.pi / 2)
    cornice_ring('in_entab', rt, 5.9, 7.0, 14.3, .7, MARBLE())
    torus('in_entab_gold', 5.88, .05, (0, 0, 14.62), GOLD(), rt, 96, 6)
    torus('in_entab_gold2', 5.88, .035, (0, 0, 14.4), GOLD(), rt, 96, 6)
    # ---------------- coffered ceiling around the well
    square_ring('in_ceiling', rt, 8.5, 7.0, CZ1, CZ1 + .3, CEIL_BLUE())
    for i in range(11):
        c = -8.5 + 1.7 * i
        for axis in 'xy':
            segs = [(-8.5, 8.5)] if abs(c) >= 7.25 else [(-8.5, -math.sqrt(7.25 ** 2 - c * c)), (math.sqrt(7.25 ** 2 - c * c), 8.5)]
            for j, (u0, u1) in enumerate(segs):
                if u1 - u0 < .05: continue
                L, um = u1 - u0, (u0 + u1) / 2
                box(f'in_beam{axis}{i}_{j}', (.24, L, .35) if axis == 'x' else (L, .24, .35), (c, um, CZ1 - .175) if axis == 'x' else (um, c, CZ1 - .175), COFFER(), rt)
    for i in range(10):
        for j in range(10):
            x, y = -7.65 + 1.7 * i, -7.65 + 1.7 * j
            if math.hypot(x, y) < 7.9: continue
            sphere(f'in_rosette{i}_{j}', .16, (x, y, CZ1 - .02), GOLD(), rt, 10, 6, (1, 1, .45))
    # ---------------- well up to the drum: shaft, balcony, drum interior with oculi
    annulus('in_shaft', rt, 7.0, 7.3, CZ1, DZ0 + .8, MARBLE())
    torus('in_shaft_gold', 6.99, .05, (0, 0, CZ1 + .32), GOLD(), rt, 96, 6)
    annulus('in_balcony', rt, 6.1, 7.0, DZ0 + .62, DZ0 + .8, MARBLE())
    torus('in_balcony_edge', 6.1, .06, (0, 0, DZ0 + .71), GOLD(), rt, 96, 6)
    for k in range(24):
        a = k * 2 * math.pi / 24
        box(f'in_corbel{k}', (.35, .55, .45), (math.cos(a) * 6.75, math.sin(a) * 6.75, DZ0 + .4), STONE(), rt, bev=.04, rot=(0, 0, a + math.pi / 2))
    for k in range(72):
        a = k * 2 * math.pi / 72
        lathe(f'in_baluster{k}', [(.08, 0), (.05, .1), (.11, .38), (.05, .7), (.08, .78), (0, .78)], (math.cos(a) * 6.22, math.sin(a) * 6.22, DZ0 + .8), STONE(), rt, 8)
    annulus('in_balcony_rail', rt, 6.1, 6.34, DZ0 + 1.58, DZ0 + 1.7, MARBLE())
    for k in range(24):
        a = k * 2 * math.pi / 24 + math.pi / 24
        if k % 2 == 0:
            ow = node(f'in_oculus{k}', rt, (math.cos(a) * 6.98, math.sin(a) * 6.98, DZ0 + 3.4), (0, 0, a - math.pi / 2))
            torus(f'in_oculus_ring{k}', .78, .12, (0, 0, 0), GOLD(), ow, 24, 8, rot=(math.pi / 2, 0, 0))
            og = node(f'in_oculus_glow{k}', ow, (0, -.01, 0))
            cyl(f'in_oculus_glow_s{k}', .68, .02, (0, 0, 0), DAY(), og, 24, rot=(math.pi / 2, 0, 0))
            glow_on(og, 1.4 + k * .03)
        else:
            box(f'in_drum_pil{k}', (.5, .2, 4.4), (math.cos(a) * 6.92, math.sin(a) * 6.92, DZ0 + 3.3), STONE(), rt, rot=(0, 0, a + math.pi / 2))
    torus('in_drum_gold', 6.98, .07, (0, 0, RZ + 1.0), GOLD(), rt, 96, 6)
    torus('in_dome_base_gold', 6.98, .09, (0, 0, DB), GOLD(), rt, 96, 6)
    # ---------------- inner coffered dome with sky oculus
    RI, HI = 7.0, 7.6
    t1 = math.acos(1.0 / RI)
    prof = [(RI * math.cos(t), DB + HI * math.sin(t)) for t in [t1 * i / 32 for i in range(33)]]
    lathe('in_dome', prof, (0, 0, 0), DOME_IN(), rt, 128, smooth=True, angle=60, close_top=False, close_bot=False)
    ztop = prof[-1][1]
    rows = [math.radians(d) for d in (7, 18, 29, 40, 51, 62)]
    dt = math.radians(11)
    for ri, t in enumerate(rows):
        r = RI * math.cos(t); z = DB + HI * math.sin(t)
        w = 2 * math.pi * r / 28 * .74; h = .74 * dt * math.hypot(RI * math.sin(t), HI * math.cos(t))
        for k in range(28):
            a = k * 2 * math.pi / 28
            nrm = Vector((math.cos(t) * math.cos(a) / RI, math.cos(t) * math.sin(a) / RI, math.sin(t) / HI)).normalized()
            pos = Vector((r * math.cos(a), r * math.sin(a), z)) - nrm * .02
            cf = node(f'in_coffer{ri}_{k}', rt, tuple(pos)); cf.rotation_mode = 'QUATERNION'; cf.rotation_quaternion = nrm.to_track_quat('Y', 'Z')
            box(f'in_coffer_f{ri}_{k}', (w, .1, h), (0, 0, 0), COFFER(), cf)
            box(f'in_coffer_p{ri}_{k}', (w * .66, .08, h * .66), (0, -.06, 0), CEIL_BLUE(), cf)
            sphere(f'in_coffer_r{ri}_{k}', min(w, h) * .14, (0, -.11, 0), GOLD(), cf, 8, 6, (1, .5, 1))
    torus('in_oculus_top_ring', 1.0, .1, (0, 0, ztop), GOLD(), rt, 48, 8)
    sk = node('in_sky', rt, (0, 0, ztop + .15))
    cyl('in_sky_s', 1.02, .02, (0, 0, 0), M_glow('OculusSky', 0xfff6e0, 9), sk, 48)
    glow_on(sk, 2.0)
    # ---------------- furnishing
    place(MU.winged_statue, rt, 'in_statue', (0, 0, FZ), 0, 1.35)
    N = 10
    for k in range(N):
        a = k * 2 * math.pi / N + math.pi / N
        MU.stanchion(f'in_stanchion{k}', rt, (math.cos(a) * 2.9, math.sin(a) * 2.9, FZ))
    for k in range(N):
        a0, a1 = k * 2 * math.pi / N + math.pi / N, (k + 1) * 2 * math.pi / N + math.pi / N
        MU.velvet_rope(f'in_rope{k}', rt, (math.cos(a0) * 2.9, math.sin(a0) * 2.9, FZ + .9), (math.cos(a1) * 2.9, math.sin(a1) * 2.9, FZ + .9), .15)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        place(MU.display_case, rt, f'in_case{k}', (math.cos(a) * 4.3, math.sin(a) * 4.3, FZ), a + math.pi / 2)
    for k, a in enumerate((0, math.pi, math.pi / 2)):
        place(MU.museum_bench, rt, f'in_bench{k}', (math.cos(a) * 4.7, math.sin(a) * 4.7, FZ), a + math.pi / 2)
    place(MU.reception_desk, rt, 'in_desk', (-6.3, -6.3, FZ), 3 * math.pi / 4)
    for k, (x, y) in enumerate(((7.2, 7.2), (-7.2, 7.2), (7.2, -7.2), (-5.8, -7.6), (5.8, -7.6))):
        place(MU.potted_palm, rt, f'in_palm{k}', (x, y, FZ), k * .7, 1.15)
    cz = 17.4 - 2.4 * 1.6
    place(MU.grand_chandelier, rt, 'in_chandelier', (0, 0, cz), 0, 1.6, drop=(ztop - cz) / 1.6 - 2.4)
    # ---------------- doors: 'open' clip + camera fly-through
    for dl, s in DOORS:
        clip(dl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.5, (0, 0, s * 1.4)), (3.0, (0, 0, s * 1.4))])
        clip(dl, 'flythrough', 'rotation_euler', [(0, (0, 0, 0)), (5.0, (0, 0, 0)), (7.5, (0, 0, s * 1.4)), (20, (0, 0, s * 1.4))])
    cam = node('cam_flythrough', rt, (0, -62, 4.5), (math.pi / 2, 0, 0))
    node('cam_lens', cam, (0, 0, 0), (-math.pi / 2, 0, 0))   # attach a three.js camera here (looks along -Z after export)
    keys = [(0, (0, -62, 4.6), (math.pi / 2 + .06, 0, 0)), (4.5, (0, -32, 4.8), (math.pi / 2 + .08, 0, 0)),
            (7.5, (0, -19.5, 5.0), (math.pi / 2 + .05, 0, 0)), (10, (0, -12.5, 4.9), (math.pi / 2 + .02, 0, 0)),
            (12.5, (0, -8.0, 5.0), (math.pi / 2 + .06, 0, 0)), (15.5, (0, -4.9, 5.2), (math.pi / 2 + .6, 0, 0)),
            (18.5, (0, -4.5, 5.6), (math.pi / 2 + 1.22, 0, -.12)), (20, (0, -4.4, 5.8), (math.pi / 2 + 1.36, 0, -.18))]
    clip(cam, 'flythrough', 'location', [(t, l) for t, l, _ in keys])
    clip(cam, 'flythrough', 'rotation_euler', [(t, r) for t, _, r in keys])

def grand_rotunda(rt):
    random.seed(2026)
    # ---------------------------------------------------------------- plaza & reflecting pool
    box('plaza', (64, 72, .3), (0, -14, .15), PAVE(), rt)
    for k in range(-15, 16):
        box(f'paving_x{k}', (.06, 72, .01), (k * 2.0, -14, .305), mat('PavingJoint', 0xb3a898, 0, .8), rt)
    for k in range(0, 36):
        box(f'paving_y{k}', (64, .06, .01), (0, -49 + k * 2.0, .305), mat('PavingJoint', 0xb3a898, 0, .8), rt)
    for s in (-1, 1):
        box(f'pool_rim_x{s}', (.5, 22.6, .55), (s * 4.05, -36, .575), MARBLE(), rt, bev=.05)
        box(f'pool_rim_y{s}', (8.6, .5, .55), (0, -36 + s * 11.05, .575), MARBLE(), rt, bev=.05)
    box('pool_water', (7.6, 21.6, .1), (0, -36, .78), mat('HeroWater', 0x1d3a4c, .1, .02, coat=1, alpha=.92), rt)
    box('pool_floor', (7.6, 21.6, .05), (0, -36, .62), mat('PoolTile', 0x2a5a70, 0, .3), rt)
    for k in range(9):
        y = -46 + k * 2.5
        for s in (-1, 1):
            p = node(f'pool_light{k}{s}', rt, (s * 3.85, y, .7))
            sphere(f'pool_light_s{k}{s}', .09, (0, 0, 0), M_glow('PoolLight', 0x9ad8ff, 6), p, 10, 6)
            glow_on(p, .2 + k * .08)
    # ---------------------------------------------------------------- grand stair & podium
    PZ = 3.0
    box('podium', (28, 29, PZ - .3), (0, -2, .3 + (PZ - .3) / 2), STONE(), rt, bev=.05)
    box('podium_cap', (28.6, 29.6, .35), (0, -2, PZ - .17), MARBLE(), rt, bev=.06)
    box('podium_base_mould', (28.8, 29.8, .45), (0, -2, .52), MARBLE(), rt, bev=.08)
    for k in range(13):
        z = .3 + k * (PZ - .3) / 13
        box(f'stair{k}', (17 + (12 - k) * .08, .42, (PZ - .3) / 13), (0, -16.5 - (12 - k) * .42 - .21, z + (PZ - .3) / 26), MARBLE(), rt, bev=.015)
    for s in (-1, 1):
        box(f'stair_cheek{s}', (1.4, 6.2, PZ - .3), (s * 9.2, -19.3, .3 + (PZ - .3) / 2), STONE(), rt, bev=.05)
        box(f'stair_cheek_cap{s}', (1.6, 6.4, .3), (s * 9.2, -19.3, PZ + .0), MARBLE(), rt, bev=.05)
        lion = node(f'stair_urn{s}', rt, (s * 9.2, -21.8, PZ + .15))
        lathe(f'urn{s}', [(.35, 0), (.25, .15), (.5, .5), (.6, .9), (.45, 1.25), (.55, 1.35), (0, 1.4)], (0, 0, 0), BRONZE(), lion, 24)
        uf = node(f'urn_flame{s}', lion, (0, 0, 1.65))
        sphere(f'urn_flame_s{s}', .3, (0, 0, 0), M_glow('UrnFlame', 0xffb04a, 6), uf, 12, 8, (1, 1, 1.4))
        glow_on(uf, .1)
    # ---------------------------------------------------------------- cella (main block)
    CZ0, CZ1 = PZ, PZ + 12.0
    DW, DZT = 2.2, CZ0 + 7.8           # door opening half-width / top
    frame('cella', rt, 9.5, 8.5, CZ0, CZ1, MARBLE(), (DW, DZT))
    frame('cella_base', rt, 9.75, 9.45, CZ0, CZ0 + .8, STONE(), (DW + .55, CZ0 + 99))
    frame('cella_band', rt, 9.65, 9.45, CZ0 + 6.0, CZ0 + 6.4, STONE(), (DW + .55, CZ0 + 99))
    frame('entab_frieze', rt, 9.8, 8.5, CZ1, CZ1 + 1.2, MARBLE())
    frame('entab_cornice', rt, 10.3, 8.5, CZ1 + 1.2, CZ1 + 1.7, MARBLE())
    frame('entab_attic', rt, 9.6, 8.5, CZ1 + 1.7, CZ1 + 3.1, STONE())
    square_ring('cella_roof', rt, 9.6, 7.0, CZ1 + 2.95, CZ1 + 3.1, STONE())
    for s in (-1, 1):
        dentil_band(f'dentil_x{s}_', rt, -9.8, 9.8, s * 9.95, CZ1 + 1.05, 'x')
        dentil_band(f'dentil_y{s}_', rt, -9.8, 9.8, s * 9.95, CZ1 + 1.05, 'y')
    wi = 0
    for face, (axis, sgn) in {'-x': ('x', -1), '+x': ('x', 1), '+y': ('y', 1)}.items():
        for b in range(3):
            v = -6 + b * 6
            for fl, (zc, h) in enumerate(((CZ0 + 3.3, 3.6), (CZ0 + 9.0, 3.2))):
                loc = (sgn * 9.5, v, zc) if axis == 'x' else (v, sgn * 9.5, zc)
                gl = arched_window(f'win{wi}', rt, loc, 2.0, h, face)
                glow_on(gl, .5 + .12 * wi); wi += 1
        for b in range(4):
            v = -9 + b * 6
            loc = (sgn * 9.6, v, (CZ0 + CZ1) / 2) if axis == 'x' else (v, sgn * 9.6, (CZ0 + CZ1) / 2)
            box(f'pilaster_{face}{b}', (.5 if axis == 'x' else 1.1, 1.1 if axis == 'x' else .5, CZ1 - CZ0 - .4), loc, STONE(), rt, bev=.04)
            box(f'pilaster_cap_{face}{b}', (.8 if axis == 'x' else 1.4, 1.4 if axis == 'x' else .8, .35), (loc[0], loc[1], CZ1 - .2), GOLD(), rt, bev=.03)
    # front facade (behind portico): great bronze door + windows
    for s in (-1, 1):
        box(f'door_jamb{s}', (.55, 1.3, DZT - CZ0), (s * (DW + .27), -9.0, (CZ0 + DZT) / 2), GOLD(), rt, bev=.05)
        box(f'door_reveal{s}', (.05, 1.0, DZT - CZ0), (s * (DW - .02), -9.0, (CZ0 + DZT) / 2), BRONZE(), rt)
    box('door_lintel', (2 * DW + 1.1, 1.3, .6), (0, -9.0, DZT + .3), GOLD(), rt, bev=.05)
    box('door_threshold', (2 * DW, 1.3, .06), (0, -9.0, CZ0 + .03), mat('Threshold', 0x2a2a2e, .4, .3), rt)
    DOORS = []
    for s in (-1, 1):
        dl = node(f'door_leaf{s}', rt, (s * 2.15, -9.6, CZ0)); DOORS.append((dl, s))
        box(f'door_leaf_s{s}', (2.1, .15, 7.6), (-s * 1.05, 0, 3.8), BRONZE(), dl, bev=.03)
        for r in range(4):
            box(f'door_panel{s}{r}', (1.5, .05, 1.4), (-s * 1.05, -.09, 1.1 + r * 1.85), mat('DoorPanelGold', 0xb8903a, 1, .3), dl, bev=.05)
        sphere(f'door_knob{s}', .12, (-s * 1.9, -.15, 3.6), GOLD(), dl, 12, 8)
    for s in (-1, 1):
        for fl, (zc, h) in enumerate(((CZ0 + 3.3, 3.6), (CZ0 + 9.0, 3.2))):
            gl = arched_window(f'win_front{s}{fl}', rt, (s * 6, -9.5, zc), 2.0, h, '-y')
            glow_on(gl, .45 + .1 * fl)
    # ---------------------------------------------------------------- portico
    PY0, PY1 = -16.2, -9.6
    for i in range(8):
        x = -8.4 + i * 2.4
        column(f'portico_col{i}', (x, PY0 + .9, PZ), 11.0, .62, rt, 24)
    for s in (-1, 1):
        column(f'portico_ret{s}', (s * 8.4, PY0 + 3.6, PZ), 11.0, .62, rt, 24)
    EZ = PZ + 11.0
    box('portico_architrave', (19.4, 6.8, 1.0), (0, (PY0 + PY1) / 2, EZ + .5), MARBLE(), rt, bev=.04)
    box('portico_frieze', (19.6, 6.9, .9), (0, (PY0 + PY1) / 2, EZ + 1.45), MARBLE(), rt)
    text('frieze_text', 'MVSEVM KVRO', .7, (0, PY0 - .2, EZ + 1.15), GOLD(), rt, .06)
    dentil_band('portico_dentil', rt, -9.6, 9.6, PY0 - .1, EZ + 2.0, 'x')
    box('portico_cornice', (20.4, 7.4, .45), (0, (PY0 + PY1) / 2, EZ + 2.3), MARBLE(), rt, bev=.08)
    PH = 4.2
    ped = extrude_shape('pediment', [(-10.2, 0), (10.2, 0), (0, PH)], 7.2, MARBLE(), rt)
    ped.location = (0, (PY0 + PY1) / 2, EZ + 2.52)
    tymp = extrude_shape('tympanum', [(-8.6, .35), (8.6, .35), (0, PH - .8)], .1, STONE(), rt)
    tymp.location = (0, PY0 - .35, EZ + 2.52)
    for s in (-1, 1):
        a = math.atan2(PH, 10.2)
        rk = box(f'raking_cornice{s}', (10.9, .5, .4), (s * 5.05, PY0 - .45, EZ + 2.6 + PH / 2), MARBLE(), rt, bev=.06)
        rk.rotation_euler = (0, s * a, 0)
    emb = node('pediment_emblem', rt, (0, PY0 - .5, EZ + 2.52 + 1.5))
    torus('emblem_wreath', .9, .14, (0, 0, 0), GOLD(), emb, 48, 10, rot=(math.pi / 2, 0, 0))
    for k in range(14):
        a = k / 14 * 2 * math.pi
        sphere(f'emblem_leaf{k}', .2, (math.cos(a) * .9, -.05, math.sin(a) * .9), GOLD(), emb, 8, 6, (1, .4, .55))
    sphere('emblem_core', .45, (0, 0, 0), GOLD(), emb, 24, 12, (1, .4, 1))
    for i, (x, z) in enumerate(((-10.2, 0), (10.2, 0), (0, PH))):
        ac = node(f'acroterion{i}', rt, (x, PY0 - .3, EZ + 2.52 + z + .2))
        lathe(f'acroterion_s{i}', [(.6, 0), (.4, .3), (.7, .9), (.3, 1.4), (.5, 1.7), (0, 2.1)], (0, 0, 0), GOLD(), ac, 20)
    box('portico_ceiling', (19.0, 6.4, .2), (0, (PY0 + PY1) / 2, EZ - .1), mat('CofferCeiling', 0xe6dcc8, 0, .6), rt)
    # ---------------------------------------------------------------- drum, peristyle, dome, lantern
    DZ0 = CZ1 + 3.1
    annulus('drum_base', rt, 7.0, 9.6, DZ0, DZ0 + .8, STONE())
    annulus('drum', rt, 7.0, 7.6, DZ0 + .8, DZ0 + 6.4, MARBLE())
    for k in range(24):
        a = k * 2 * math.pi / 24 + math.pi / 24
        column(f'drum_col{k}', (math.cos(a) * 8.7, math.sin(a) * 8.7, DZ0 + .8), 4.6, .3, rt, 16)
        if k % 2 == 0:
            ow = node(f'oculus{k}', rt, (math.cos(a) * 7.62, math.sin(a) * 7.62, DZ0 + 3.4), (0, 0, a - math.pi / 2))
            torus(f'oculus_ring{k}', .75, .14, (0, 0, 0), GOLD(), ow, 24, 8, rot=(math.pi / 2, 0, 0))
            cyl(f'oculus_glass{k}', .72, .05, (0, .02, 0), GLASS(), ow, 24, rot=(math.pi / 2, 0, 0))
            og = node(f'oculus_glow{k}', ow, (0, -.04, 0))
            cyl(f'oculus_glow_s{k}', .66, .02, (0, 0, 0), WARM(), og, 24, rot=(math.pi / 2, 0, 0))
            glow_on(og, 1.4 + k * .03)
    RZ = DZ0 + .8 + 4.6
    cornice_ring('drum_entablature', rt, 7.4, 9.3, RZ, 1.0, MARBLE())
    for k in range(64):
        a = k * 2 * math.pi / 64
        lathe(f'baluster{k}', [(.12, 0), (.07, .12), (.16, .45), (.08, .75), (.12, .85), (0, .85)], (math.cos(a) * 9.0, math.sin(a) * 9.0, RZ + 1.0), STONE(), rt, 8)
    cornice_ring('balustrade_rail', rt, 8.7, 9.25, RZ + 1.85, .25, MARBLE())
    annulus('dome_attic', rt, 7.0, 7.6, RZ + 1.0, RZ + 2.2, STONE())
    DB, DRr, DH = RZ + 2.2, 7.8, 8.6
    prof = [(DRr * math.cos(t), DB + DH * math.sin(t)) for t in [i / 24 * math.pi / 2 * .94 for i in range(25)]]
    top_r = prof[-1][0]; top_z = prof[-1][1]
    lathe('dome', prof + [(0, top_z)], (0, 0, 0), DOME(), rt, 128, smooth=True, angle=60, close_bot=False)
    for k in range(16):
        a = k * 2 * math.pi / 16
        pts = [((r + .12) * math.cos(a), (r + .12) * math.sin(a), z) for r, z in prof]
        tube(f'dome_rib{k}', pts, .13, GOLD(), rt, 8)
        for j in (6, 12):
            r, z = prof[j]; a2 = a + math.pi / 16
            dw = node(f'dormer{k}_{j}', rt, ((r + .05) * math.cos(a2), (r + .05) * math.sin(a2), z), (0, 0, a2 - math.pi / 2))
            sphere(f'dormer_s{k}_{j}', .42 - j * .015, (0, 0, 0), GOLD(), dw, 12, 8, (1, .5, 1.25))
    for k in range(3):
        torus(f'dome_band{k}', prof[8 * k][0] + .1, .09, (0, 0, prof[8 * k][1]), GOLD(), rt, 96, 6)
    LZ = top_z
    cyl('lantern_base', top_r + .25, .45, (0, 0, LZ - .15), MARBLE(), rt, 32)
    cyl('lantern_core', 1.05, 2.4, (0, 0, LZ + .3), MARBLE(), rt, 32)
    lg = node('lantern_glow', rt, (0, 0, LZ + .3))
    cyl('lantern_glow_s', 1.07, 1.6, (0, 0, .4), WARM(), lg, 32)
    glow_on(lg, 2.2)
    for k in range(8):
        a = k * 2 * math.pi / 8
        column(f'lantern_col{k}', (math.cos(a) * 1.35, math.sin(a) * 1.35, LZ + .3), 2.4, .13, rt, 12)
    cornice_ring('lantern_cornice', rt, 0, 1.8, LZ + 2.7, .35, MARBLE(), 32)
    lathe('lantern_cupola', [(1.5, LZ + 3.05), (1.35, LZ + 3.6), (.9, LZ + 4.1), (.3, LZ + 4.4), (0, LZ + 4.45)], (0, 0, 0), DOME(), rt, 48)
    lathe('finial', [(.25, LZ + 4.4), (.12, LZ + 4.7), (.32, LZ + 5.1), (.12, LZ + 5.45), (.06, LZ + 6.6), (0, LZ + 6.8)], (0, 0, 0), GOLD(), rt, 24)
    sphere('finial_orb', .38, (0, 0, LZ + 5.15), GOLD(), rt, 24, 12)
    # ---------------------------------------------------------------- twin curved colonnades with statues
    CX, CY = 0, -36.0
    for side, (a0, a1) in enumerate(((math.radians(130), math.radians(230)), (math.radians(-50), math.radians(50)))):
        N = 11
        for ring, R in enumerate((15.0, 17.2)):
            for i in range(N):
                a = a0 + (a1 - a0) * i / (N - 1)
                column(f'arc_col{side}_{ring}_{i}', (CX + math.cos(a) * R, CY + math.sin(a) * R, .3), 7.0, .38, rt, 16)
        e0, e1 = a0 - .02, a1 + .02
        arc_slab(f'arc_architrave{side}', CX, CY, 14.5, 17.7, e0, e1, 7.3, 8.0, MARBLE(), rt)
        arc_slab(f'arc_cornice{side}', CX, CY, 14.3, 17.9, e0 - .005, e1 + .005, 8.0, 8.5, MARBLE(), rt)
        arc_slab(f'arc_attic{side}', CX, CY, 14.6, 17.6, e0, e1, 8.5, 9.1, STONE(), rt)
        arc_slab(f'arc_ceiling{side}', CX, CY, 14.6, 17.6, e0, e1, 7.2, 7.3, mat('ArcCeiling', 0xe6dcc8, 0, .6), rt)
        for k in range(int((a1 - a0) / .03)):
            a = e0 + .015 + k * .03
            box(f'arc_dentil{side}_{k}', (.25, .3, .3), (CX + math.cos(a) * 14.35, CY + math.sin(a) * 14.35, 7.85), MARBLE(), rt).rotation_euler = (0, 0, a + math.pi / 2)
        for i in range(N):
            a = a0 + (a1 - a0) * i / (N - 1)
            if i % 2: continue
            st = node(f'statue{side}_{i}', rt, (CX + math.cos(a) * 16.1, CY + math.sin(a) * 16.1, 9.1), (0, 0, a + math.pi / 2 + math.pi))
            box(f'statue_ped{side}{i}', (.9, .9, .4), (0, 0, .2), STONE(), st, bev=.04)
            lathe(f'statue_robe{side}{i}', [(.42, .4), (.38, 1.0), (.3, 1.6), (.36, 1.95), (.15, 2.15), (0, 2.15)], (0, 0, 0), MARBLE(), st, 16)
            sphere(f'statue_head{side}{i}', .19, (0, 0, 2.35), MARBLE(), st, 12, 8)
            stick_a = cyl(f'statue_arm{side}{i}', .07, .8, (.28, 0, 1.75), MARBLE(), st, 8); stick_a.rotation_euler = (0, -.9 + (i % 4) * .3, 0)
        arc_slab(f'arc_step{side}', CX, CY, 14.0, 18.2, a0 - .04, a1 + .04, .3, .6, STONE(), rt)
    # ---------------------------------------------------------------- lamp posts along the pool, cypress rows
    for k in range(5):
        y = -45 + k * 4.5
        for s in (-1, 1):
            lp = node(f'lamp{k}{s}', rt, (s * 5.6, y, .3))
            cyl(f'lamp_base{k}{s}', .28, .5, (0, 0, 0), BRONZE(), lp, 16)
            cyl(f'lamp_pole{k}{s}', .09, 3.6, (0, 0, .5), BRONZE(), lp, 12, r2=.07)
            for j in range(4):
                aj = j * math.pi / 2
                tube(f'lamp_arm{k}{s}{j}', [(0, 0, 3.6), (math.cos(aj) * .35, math.sin(aj) * .35, 3.85), (math.cos(aj) * .5, math.sin(aj) * .5, 3.7)], .035, BRONZE(), lp, 6)
                gl = node(f'lamp_globe{k}{s}{j}', lp, (math.cos(aj) * .5, math.sin(aj) * .5, 3.55))
                sphere(f'lamp_globe_s{k}{s}{j}', .17, (0, 0, 0), M_glow('LampGlobe', 0xfff0d0, 6), gl, 12, 8)
                glow_on(gl, .15 + k * .1)
            sphere(f'lamp_top{k}{s}', .1, (0, 0, 4.0), GOLD(), lp, 10, 6)
    cyp = mat('Cypress', 0x2a4a2e, 0, .8)
    for k in range(10):
        y = -46 + k * 6.0
        for s in (-1, 1):
            h = random.uniform(7.5, 9.5)
            t = node(f'cypress{k}{s}', rt, (s * 27.0, y, .3))
            cyl(f'cypress_trunk{k}{s}', .2, .8, (0, 0, 0), mat('Bark', 0x4a3424, 0, .9), t, 8)
            lathe(f'cypress_crown{k}{s}', [(0, .6), (.9, 1.2), (1.15, h * .35), (.95, h * .7), (.45, h * .92), (0, h)], (0, 0, 0), cyp, t, 14, smooth=True)
            box(f'planter{k}{s}', (2.2, 2.2, .5), (0, 0, .25), STONE(), t, bev=.05)
    interior(rt, CZ0, CZ1, DZ0, RZ, DB, DOORS)
    # ---------------------------------------------------------------- lighting clip
    D = 3.0
    for o, t0 in GLOWS:
        clip(o, 'illuminate', 'scale', [(0, OFF), (t0, OFF), (t0 + .25, (1, 1, 1)), (D, (1, 1, 1))])
    rest(D)
grand_rotunda.keep_origin = True

ASSETS = {'ka_hero_grand_rotunda': grand_rotunda}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
