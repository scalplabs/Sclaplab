"""Batch 24: cartoon / motion-graphics FX for punchy edits (manga marks, bursts, bubbles).
All face -y (camera), origin at the effect's center (keep_origin), sized ~0.3-1 m: scale freely.
Every asset has a one-shot or looping clip named in ASSETS_DOC.  run: python3 a_fx.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector

TEAL, MAG = 0x15aba4, 0xdb078f
def G(name, c, r=.25): return mat('Fx_' + name, c, 0, r, coat=1.0)
def E(name, c, s=3.0): return mat('FxGlow_' + name, c, 0, .4, emit=c, emit_s=s)
INK = lambda: mat('Fx_Ink', 0x121316, 0, .5)
WHITE = lambda: G('White', 0xfbfbfb)

def plate(name, pts, depth, m, parent, y=0.0, bev=.006):
    o = extrude_shape(name, pts, depth, m, parent, 'y', bev); o.location.y += y; return o

def outlined(name, pts, depth, m, parent, w=.025):
    """front plate + slightly fattened black plate behind it (comic outline)"""
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    n = len(pts); fat = []
    for i, (x, z) in enumerate(pts):
        (x0, z0), (x1, z1) = pts[i - 1], pts[(i + 1) % n]
        tx, tz = x1 - x0, z1 - z0; L = math.hypot(tx, tz) or 1
        nx, nz = tz / L, -tx / L
        if (x - cx) * nx + (z - cz) * nz < 0: nx, nz = -nx, -nz
        fat.append((x + nx * w, z + nz * w))
    a = plate(name, pts, depth, m, parent, -depth * .15)
    b = plate(name + '_ink', fat, depth * .7, INK(), parent, depth * .2)
    return a, b

def circ(r, n=40, cx=0, cz=0, a0=0, a1=2 * math.pi, closed=True):
    m = n if closed else n + 1
    return [(cx + math.cos(a0 + (a1 - a0) * k / n) * r, cz + math.sin(a0 + (a1 - a0) * k / n) * r) for k in range(m)]

def star_pts(R, r, k=5, rot=math.pi / 2, jitter=0.0, seed=0):
    rnd = random.Random(seed); out = []
    for i in range(2 * k):
        a = rot + math.pi * i / k; rr = (R if i % 2 == 0 else r) * (1 + rnd.uniform(-jitter, jitter))
        out.append((math.cos(a) * rr, math.sin(a) * rr))
    return out

def heart_pts(s, n=48):
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        out.append((16 * math.sin(t) ** 3 * s / 16, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * s / 16))
    return out

def pivot(rt, name='fx'):
    p = bpy.data.objects.new(name, None); link(p, rt); return p

def pop(ob, name='pop', t0=0.0, over=1.2):
    clip(ob, name, 'scale', [(t0, (0, 0, 0)), (t0 + .18, (over,) * 3), (t0 + .3, (.92,) * 3), (t0 + .4, (1, 1, 1))])

def keep(fn): fn.keep_origin = True; return fn

# ------------------------------------------------------------ 1 impact burst (POW)
@keep
def impact_burst(rt):
    p = pivot(rt)
    outlined('burst_outer', star_pts(.5, .3, 12, jitter=.18, seed=3), .04, G('BurstYellow', 0xffd23a), p, .03)
    plate('burst_inner', star_pts(.3, .19, 10, rot=.3, jitter=.15, seed=5), .05, G('BurstRed', 0xe8402c), p, -.03)
    plate('burst_core', star_pts(.14, .09, 8, rot=.1, jitter=.1, seed=7), .06, WHITE(), p, -.05)
    clip(p, 'hit', 'scale', [(0, (0, 0, 0)), (.08, (1.35, 1.35, 1.35)), (.16, (.9, .9, .9)), (.24, (1.05, 1.05, 1.05)), (.32, (1, 1, 1))])
    clip(p, 'hit', 'rotation_euler', [(0, (0, -.3, 0)), (.16, (0, .08, 0)), (.32, (0, 0, 0))])
    rest(.32)

# ------------------------------------------------------------ 2 speed / focus lines
@keep
def speed_lines(rt):
    p = pivot(rt); rnd = random.Random(4); ink = INK()
    verts, faces = [], []
    for i in range(64):
        a = 2 * math.pi * i / 64 + rnd.uniform(-.03, .03)
        r0 = .55 + rnd.uniform(0, .35); r1 = 1.6; w = .012 + rnd.uniform(0, .03)
        c, s = math.cos(a), math.sin(a); nx, nz = -s, c
        b = len(verts)
        verts += [(c * r0, 0, s * r0), (c * r1 + nx * w, 0, s * r1 + nz * w), (c * r1 - nx * w, 0, s * r1 - nz * w)]
        faces.append((b, b + 1, b + 2))
    lines = mesh_obj('focus_lines', verts, faces, mat('Fx_InkLines', 0x121316, 0, .5, double=True), p)
    clip(p, 'flicker', 'rotation_euler', [(k * .1, (0, (k % 2) * .05, 0)) for k in range(11)], linear=True)
    clip(p, 'flicker', 'scale', [(k * .1, ((1.04, 1, 1.04) if k % 2 else (1, 1, 1))) for k in range(11)], linear=True)

# ------------------------------------------------------------ 3 sweat drop
@keep
def sweat_drop(rt):
    p = pivot(rt)
    pts = []
    for k in range(40):
        t = 2 * math.pi * k / 40
        x = .09 * math.sin(t) * (1 - math.cos(t)) * .75; z = .12 * math.cos(t)
        pts.append((x, z))
    outlined('drop', pts, .05, mat('Fx_Sweat', 0x8fd6f5, 0, .05, coat=1, transm=.2), p, .014)
    plate('drop_shine', circ(.018, 16, -.03, .04), .055, WHITE(), p, -.01)
    clip(p, 'drip', 'location', [(0, (0, 0, .05)), (.6, (0, 0, -.06)), (1.2, (0, 0, .05))])
    clip(p, 'drip', 'scale', [(0, (.9, 1, 1.1)), (.6, (1, 1, 1)), (1.2, (.9, 1, 1.1))])

# ------------------------------------------------------------ 4 anger vein mark
@keep
def anger_mark(rt):
    p = pivot(rt); red = G('AngerRed', 0xe0302c)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        cx, cz = math.cos(a) * .25, math.sin(a) * .25
        pts = circ(.15, 20, cx, cz, a + math.pi - .48, a + math.pi + .48, closed=False)
        tube(f'vein_arc{i}', [Vector((x, 0, z)) for x, z in pts], .026, red, p, 12)
        tube(f'vein_ink{i}', [Vector((x, .012, z)) for x, z in pts], .036, INK(), p, 12)
    clip(p, 'throb', 'scale', [(0, (1, 1, 1)), (.12, (1.25, 1, 1.25)), (.3, (.95, 1, .95)), (.5, (1, 1, 1)), (.9, (1, 1, 1))])

# ------------------------------------------------------------ 5 sparkles / twinkles
@keep
def sparkles(rt):
    p = pivot(rt); rnd = random.Random(8)
    for i in range(7):
        s = pivot(p, f'spark{i}')
        s.location = (rnd.uniform(-.45, .45), 0, rnd.uniform(-.35, .35))
        R = rnd.uniform(.05, .12)
        pts = []
        for k in range(32):
            a = 2 * math.pi * k / 32; rr = R * (abs(math.cos(a)) ** 3 + abs(math.sin(a)) ** 3) ** -1 * .25 + R * .05
            pts.append((math.cos(a) * R * abs(math.cos(a)) ** 2.5 + math.cos(a) * R * .08, math.sin(a) * R * abs(math.sin(a)) ** 2.5 + math.sin(a) * R * .08))
        plate(f'star{i}', pts, .02, E('Sparkle' + 'AB'[i % 2], (0xfff2b0, 0xffffff)[i % 2], 4), s)
        ph = i * 2.1
        clip(s, 'twinkle', 'scale', [(k * .2, ((.3 + .9 * max(0, math.sin(2 * math.pi * k / 8 + ph))),) * 3) for k in range(9)])
        clip(s, 'twinkle', 'rotation_euler', [(0, (0, 0, 0)), (1.6, (0, 1.5, 0))], linear=True)
    rest(0)

# ------------------------------------------------------------ 6 confetti burst
@keep
def confetti_burst(rt):
    p = pivot(rt); rnd = random.Random(11)
    cols = [0xdb078f, 0x15aba4, 0xffd23a, 0xffffff, 0x3d6fd6, 0xff7a3a]
    for i in range(70):
        m = mat(f'Confetti{i % 6}', cols[i % 6], 0, .4, double=True)
        c = box(f'conf{i}', (.06, .002, .035), (0, 0, 0), m, p)
        a = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(.3, 1.3); sp = rnd.uniform(.9, 1.8)
        dx, dy, dz = math.cos(a) * math.cos(el) * sp, math.sin(a) * math.cos(el) * sp * .6, math.sin(el) * sp
        keys = []
        for k in range(9):
            t = k * .25; T_ = min(t, .5)
            pos = (dx * (1 - math.exp(-t * 3)) + math.sin(t * 6 + i) * .04 * t, dy * (1 - math.exp(-t * 3)), dz * (1 - math.exp(-t * 3)) - .35 * max(0, t - .3) ** 1.2)
            keys.append((t, pos))
        clip(c, 'burst', 'location', keys)
        r0 = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
        clip(c, 'burst', 'rotation_euler', [(0, r0), (2, (r0[0] + rnd.uniform(6, 14), r0[1] + rnd.uniform(4, 10), r0[2]))], linear=True)
        clip(c, 'burst', 'scale', [(0, (0, 0, 0)), (.05, (1, 1, 1)), (1.7, (1, 1, 1)), (2, (0, 0, 0))])
    rest(.5)

# ------------------------------------------------------------ 7 shockwave ring (ground)
@keep
def shockwave(rt):
    p = pivot(rt)
    r1 = torus('wave_ring', .5, .03, (0, 0, 0), E('Shock', 0xbff6ff, 3), p, 96, 10)
    r2 = torus('wave_ring2', .5, .012, (0, 0, 0), E('ShockMag', MAG, 3), p, 96, 8)
    clip(r1, 'blast', 'scale', [(0, (.05, .05, 1)), (.25, (1, 1, .8)), (.6, (1.6, 1.6, .1)), (.7, (1.65, 1.65, 0))])
    clip(r2, 'blast', 'scale', [(0, (0, 0, 1)), (.1, (.05, .05, 1)), (.4, (1.1, 1.1, .8)), (.8, (1.8, 1.8, 0))])
    rest(.25)

# ------------------------------------------------------------ 8 smoke poof
@keep
def smoke_poof(rt):
    p = pivot(rt); rnd = random.Random(2); M = mat('Fx_Poof', 0xf4f4f2, 0, .9)
    for i in range(11):
        a = 2 * math.pi * i / 11; r = .14 + rnd.uniform(0, .08)
        s = sphere(f'puff{i}', rnd.uniform(.09, .15), (math.cos(a) * r, rnd.uniform(-.05, .05), math.sin(a) * r * .8), M, p, 20, 12)
        d = (math.cos(a) * .22, 0, math.sin(a) * .18 + .05)
        clip(s, 'poof', 'location', [(0, (math.cos(a) * r * .3, 0, math.sin(a) * r * .3)), (.35, (math.cos(a) * r + d[0] * .6, 0, math.sin(a) * r * .8 + d[2] * .6)), (.9, (math.cos(a) * r + d[0], 0, math.sin(a) * r * .8 + d[2] + .06))])
        clip(s, 'poof', 'scale', [(0, (0, 0, 0)), (.15, (1.2, 1.2, 1.2)), (.5, (1, 1, 1)), (.9, (0, 0, 0))])
    sphere('puff_core', .18, (0, 0, 0), M, p, 24, 14)
    clip(bpy.data.objects['puff_core'], 'poof', 'scale', [(0, (0, 0, 0)), (.12, (1.3, 1.3, 1.3)), (.4, (.8, .8, .8)), (.7, (0, 0, 0))])
    rest(.3)

# ------------------------------------------------------------ 9 heart burst
@keep
def heart_burst(rt):
    p = pivot(rt); rnd = random.Random(5)
    for i in range(9):
        h = pivot(p, f'heart{i}')
        col = (0xff4f8a, MAG, 0xff8fb5)[i % 3]
        outlined(f'heart_shape{i}', heart_pts(rnd.uniform(.06, .1)), .03, G(f'Heart{i % 3}', col), h, .01)
        a = math.pi / 2 + rnd.uniform(-1.1, 1.1); sp = rnd.uniform(.35, .6); t0 = rnd.uniform(0, .25)
        end = (math.cos(a) * sp, 0, math.sin(a) * sp)
        clip(h, 'burst', 'location', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .5, (end[0] * .8, 0, end[2] * .8)), (t0 + 1.1, (end[0], 0, end[2] + .12))])
        clip(h, 'burst', 'scale', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .2, (1.2, 1.2, 1.2)), (t0 + .8, (1, 1, 1)), (t0 + 1.1, (0, 0, 0))])
        clip(h, 'burst', 'rotation_euler', [(0, (0, 0, 0)), (1.4, (0, rnd.uniform(-.6, .6), 0))])
    rest(.6)

# ------------------------------------------------------------ 10 Zzz
@keep
def zzz(rt):
    p = pivot(rt)
    for i, s in enumerate((.16, .12, .08)):
        z = pivot(p, f'z{i}')
        w, h, t = s, s, s * .24
        pts = [(-w / 2, h / 2), (w / 2, h / 2), (w / 2, h / 2 - t), (-w / 2 + t * 1.3, -h / 2 + t), (w / 2, -h / 2 + t), (w / 2, -h / 2), (-w / 2, -h / 2), (-w / 2, -h / 2 + t), (w / 2 - t * 1.3, h / 2 - t), (-w / 2, h / 2 - t)]
        outlined(f'zshape{i}', pts, .03, G('ZBlue', 0x6fa8ff), z, .012)
        t0 = i * .6; base = (i * .14, 0, i * .17)
        clip(z, 'sleep', 'location', [(0, base), (1.8, (base[0] + .1, 0, base[2] + .25))], linear=True)
        clip(z, 'sleep', 'scale', [(0, (.0, .0, .0)), (.3, (1, 1, 1)), (1.4, (1, 1, 1)), (1.8, (0, 0, 0))])
        clip(z, 'sleep', 'rotation_euler', [(0, (0, .2, 0)), (.9, (0, -.2, 0)), (1.8, (0, .2, 0))])
        z.location = base
    rest(.9)

# ------------------------------------------------------------ 11 dizzy stars
@keep
def dizzy_stars(rt):
    p = pivot(rt)
    torus('dizzy_orbit', .28, .004, (0, 0, 0), mat('Fx_Orbit', 0xffe27a, 0, .4, emit=0xffe27a, emit_s=1), p, 64, 6)
    for i in range(5):
        a = 2 * math.pi * i / 5
        s = pivot(p, f'dstar{i}'); s.location = (math.cos(a) * .28, math.sin(a) * .28, 0)
        st = plate(f'dstar_shape{i}', star_pts(.06, .028, 5), .025, G('StarYellow', 0xffd23a), s, 0, .004)
        st.rotation_euler = (0, 0, 0)
    p.rotation_euler = (.35, 0, 0)
    clip(p, 'spin', 'rotation_euler', [(0, (.35, 0, 0)), (1.5, (.35, 0, 2 * math.pi))], linear=True)

# ------------------------------------------------------------ 12 confusion scribble
@keep
def scribble(rt):
    p = pivot(rt); pts = []
    for k in range(160):
        t = k / 159 * 7 * math.pi
        r = .05 + .17 * (k / 159)
        pts.append(Vector((math.cos(t) * r * 1.2 + math.sin(t * 2.3) * .015, 0, math.sin(t) * r + math.cos(t * 3.1) * .012)))
    tube('scribble_line', pts, .009, INK(), p, 8)
    clip(p, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (2, (0, -2 * math.pi, 0))], linear=True)

# ------------------------------------------------------------ 13 speech + thought bubbles
def bubble_pts(w, h, tail=True):
    pts = []
    n = 64
    for k in range(n):
        a = 2 * math.pi * k / n
        x, z = math.cos(a) * w / 2, math.sin(a) * h / 2
        pts.append((x, z))
    if tail:   # cut the tail in at the lower left
        i0, i1 = int(n * .66), int(n * .70)
        tip = (-w * .42, -h * .82)
        pts = pts[:i0] + [tip] + pts[i1:]
    return pts

@keep
def speech_bubble(rt):
    p = pivot(rt)
    outlined('speech', bubble_pts(.9, .55), .05, WHITE(), p, .025)
    for i in range(3): sphere(f'dot{i}', .035, (-.18 + i * .18, -.04, 0), INK(), p, 16, 10)
    pop(p); rest(.4)

@keep
def thought_bubble(rt):
    p = pivot(rt); pts = []
    for k in range(9):   # scalloped cloud
        a0 = 2 * math.pi * k / 9; a1 = 2 * math.pi * (k + 1) / 9
        cx, cz = math.cos((a0 + a1) / 2) * .38, math.sin((a0 + a1) / 2) * .24
        for j in range(8):
            a = (a0 + a1) / 2 - 1.6 + 3.2 * j / 7
            pts.append((cx + math.cos(a) * .12, cz + math.sin(a) * .1))
    # keep only the outer hull points (drop inward lobes)
    pts = [q for q in pts if (q[0] / .5) ** 2 + (q[1] / .34) ** 2 > .62]
    pts.sort(key=lambda q: math.atan2(q[1] / .34, q[0] / .5))
    outlined('cloud', pts, .05, WHITE(), p, .022)
    for i, (r, x, z) in enumerate(((.06, -.3, -.42), (.035, -.4, -.55))):
        outlined(f'puff{i}', circ(r, 24, x, z), .04, WHITE(), p, .015)
    pop(p); rest(.4)

# ------------------------------------------------------------ 14 tears streams
@keep
def tear_streams(rt):
    p = pivot(rt); M = mat('Fx_Tear', 0x7fcdf5, 0, .05, coat=1, transm=.3)
    for sx in (-1, 1):
        g = pivot(p, f'stream{"LR"[sx > 0]}'); g.location = (sx * .09, 0, 0)
        pts = [Vector((sx * (.0 + .22 * (k / 15) ** .7), -.01, -.3 * (k / 15) ** 1.8 + .02 * math.sin(k))) for k in range(16)]
        tube(f'tear{sx}', pts, .022, M, g, 10)
        clip(g, 'flow', 'scale', [(0, (.9, 1, 1)), (.15, (1.05, 1, 1.05)), (.3, (.9, 1, 1))])
        for d in range(3):
            dr = sphere(f'droplet{sx}{d}', .02, (0, 0, 0), M, g, 12, 8)
            t0 = d * .2
            clip(dr, 'flow', 'location', [(0, (sx * .2, -.01, -.25)), (t0, (sx * .2, -.01, -.25)), (t0 + .3, (sx * .3, -.01, -.45))])

# ------------------------------------------------------------ 15 gloom lines
@keep
def gloom_lines(rt):
    p = pivot(rt); M = mat('Fx_Gloom', 0x5b4a9a, 0, .5)
    for i in range(7):
        x = -.36 + i * .12
        pts = [Vector((x + .02 * math.sin(k * .9 + i), 0, .5 - k * .045)) for k in range(18)]
        l = tube(f'gloom{i}', pts, .007, M, p, 6)
        clip(l, 'wobble', 'scale', [(0, (1, 1, 1)), (.5 + i * .05, (1, 1, .9)), (1.2, (1, 1, 1))])
    clip(p, 'wobble', 'location', [(0, (0, 0, 0)), (.6, (0, 0, -.02)), (1.2, (0, 0, 0))])

# ------------------------------------------------------------ 16 soul leaving
@keep
def soul_ghost(rt):
    p = pivot(rt)
    M = mat('Fx_Soul', 0xeef8ff, 0, .3, emit=0xdfefff, emit_s=.6, alpha=.75)
    prof = [(0, 0), (.1, 0), (.13, .08), (.12, .18), (.08, .25), (0, .27)]
    body = lathe('soul_head', prof, (0, 0, 0), M, p, 32)
    pts = [Vector((math.sin(k * .5) * .03 * (k / 10), 0, -k * .03)) for k in range(12)]
    tube('soul_tail', pts, .07, M, p, 12).scale = (1, 1, 1)
    for sx in (-1, 1): sphere(f'soul_eye{sx}', .018, (sx * .045, -.11, .15), INK(), p, 12, 8)
    clip(p, 'rise', 'location', [(0, (0, 0, 0)), (2, (0, 0, .5))])
    clip(p, 'rise', 'rotation_euler', [(0, (0, -.12, 0)), (.5, (0, .12, 0)), (1, (0, -.12, 0)), (1.5, (0, .12, 0)), (2, (0, -.12, 0))])

ASSETS = {'ka_fx_impact_burst': impact_burst, 'ka_fx_speed_lines': speed_lines, 'ka_fx_sweat_drop': sweat_drop,
          'ka_fx_anger_mark': anger_mark, 'ka_fx_sparkles': sparkles, 'ka_fx_confetti_burst': confetti_burst,
          'ka_fx_shockwave': shockwave, 'ka_fx_smoke_poof': smoke_poof, 'ka_fx_heart_burst': heart_burst,
          'ka_fx_zzz': zzz, 'ka_fx_dizzy_stars': dizzy_stars, 'ka_fx_scribble': scribble,
          'ka_fx_speech_bubble': speech_bubble, 'ka_fx_thought_bubble': thought_bubble,
          'ka_fx_tear_streams': tear_streams, 'ka_fx_gloom_lines': gloom_lines, 'ka_fx_soul_ghost': soul_ghost}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
