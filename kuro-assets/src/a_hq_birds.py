"""HQ rigged city birds: pigeon, magpie, sparrow, crow.  One sculpted body skin (body, neck, head, legs, toes) bound to a
bone rig with heat weights; wings are two feathered panels each (inner + outer, alpha-cut feather tips) and a tail fan,
rigid to their bones, so the wings fold along the flanks or spread to fly.  Rest pose = wings spread.
Clips: idle (folded, head turns, breathing), walk (pigeon head-bob walk in place), peck (pecks the ground),
fly (flapping loop, legs tucked), glide (wings spread, slow sway).  Forward is -y.  run: python3 a_hq_birds.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
import numpy as np
from PIL import Image, ImageDraw
from a_hero2 import sculpt, E, B
from a_human_hq3 import heat_skin, make_armature
from rig import bone_clip, cyc
from a_hq_pets import rigid
from human_parts2 import set_vcol, use_vcol, lin

def hexrgb(h): return ((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

SPECIES = {
    'ka_hq_bird_pigeon': dict(S=1.0, tail=.11, tailw=.11, body=0x646a74, breast=0x76707e, neck=0x3a6a62, head=0x545a66, belly=0x7e848e,
                              wing=((128, 134, 146), (46, 48, 56), 'bars'), tailc=((120, 126, 136), (40, 42, 48)), beak=0x2a2624, cere=0xe8e4dc, eye=0xd86a20, legs=0xc8505a),
    'ka_hq_bird_magpie': dict(S=1.02, tail=.24, tailw=.075, body=0x121418, breast=0x121418, neck=0x121418, head=0x0e1014, belly=0xeeeeec,
                              wing=((20, 24, 34), (30, 60, 110), 'magpie'), tailc=((20, 40, 60), (12, 16, 24)), beak=0x101010, cere=0x101010, eye=0x101010, legs=0x181818),
    'ka_hq_bird_sparrow': dict(S=.5, tail=.12, tailw=.1, body=0x8a6a48, breast=0xb8aa96, neck=0xb8aa96, head=0x7a4c2a, belly=0xc8bea8,
                               wing=((150, 108, 66), (60, 40, 26), 'sparrow'), tailc=((110, 80, 52), (60, 42, 28)), beak=0x2a2420, cere=0x2a2420, eye=0x101010, legs=0xb08868, bib=True),
    'ka_hq_bird_crow': dict(S=1.35, tail=.13, tailw=.12, body=0x0c0d10, breast=0x0c0d10, neck=0x0c0d10, head=0x0c0d10, belly=0x101114,
                            wing=((16, 18, 24), (10, 11, 14), 'plain'), tailc=((16, 18, 24), (8, 9, 12)), beak=0x101012, cere=0x101012, eye=0x080808, legs=0x101010, beakL=1.6),
}

def png(name, size, draw):
    p = os.path.join(TEX, name)
    if not os.path.exists(p):
        im = Image.new('RGBA', size, (0, 0, 0, 0)); draw(im, ImageDraw.Draw(im)); im.save(p)
    return name

def wing_tex(key, P):
    base, dark, style = P['wing']
    def fn(im, d):
        W, H = im.size; rr = random.Random(5)
        # u (x) along the span: 0 shoulder .. 1 tip; v (y) chord: 0 leading edge .. 1 trailing edge
        for x in range(W):
            u = x / W
            for y in range(H):
                v = y / H
                c = base
                if u > .42 and v > .38: c = dark                                         # primaries
                if style == 'bars' and u < .42 and (abs(v - .56) < .035 or abs(v - .76) < .035): c = (34, 36, 42)
                if style == 'magpie':
                    c = (14, 16, 22) if v < .3 else (28, 58, 108) if u < .42 else ((232, 234, 236) if .2 < v < .62 and u < .85 else (14, 18, 30))
                if style == 'sparrow':
                    c = (166, 120, 72) if v < .4 else (90, 62, 38) if u < .42 else (70, 48, 30)
                    if u < .42 and abs(v - .34) < .03: c = (236, 230, 220)
                im.putpixel((x, y), c + (255,))
        # feather shafts and edges
        n = 30
        for k in range(n):
            x = int(W * (k + .5) / n)
            d.line([(x, H * .3), (x + 6, H * .97)], fill=tuple(int(cc * .8) for cc in base) + (255,), width=1)
        # leading-edge coverts (small scalloped rows)
        for row in range(4):
            yy = H * (.08 + row * .07)
            for k in range(40):
                x = W * k / 40 + (row % 2) * W / 80
                c = im.getpixel((min(W - 1, int(x)), min(H - 1, int(yy))))
                d.arc([x - 8, yy - 6, x + 8, yy + 8], 10, 170, fill=tuple(int(cc * .78) for cc in c[:3]) + (255,), width=2)
        # cut feather tips at the trailing edge (scallops), rounder on the outer wing
        for x in range(W):
            u = x / W
            k = (u * n) % 1
            tip = H * (.95 + .045 * math.sin(k * math.pi)) if u > .42 else H * (.97 + .028 * math.sin(k * math.pi))
            for y in range(int(tip), H): im.putpixel((x, y), (0, 0, 0, 0))
    return png(f'bird_wing_{key}.png', (256, 128), fn)

def tail_tex(key, P):
    base, dark = P['tailc']
    def fn(im, d):
        W, H = im.size; n = 10
        for y in range(H):
            v = y / H
            for x in range(W):
                c = dark if v > .82 and key == 'pigeon' else base
                if key == 'magpie': c = tuple(int(base[i] + (dark[i] - base[i]) * v) for i in range(3))
                im.putpixel((x, y), c + (255,))
        for k in range(n + 1):
            x = int(W * k / n); d.line([(W / 2, 0), (x, H)], fill=tuple(int(c * .7) for c in base) + (255,), width=1)
        for x in range(W):
            k = (x / W * n) % 1; tip = H * (.9 + .09 * math.sin(k * math.pi))
            for y in range(int(tip), H): im.putpixel((x, y), (0, 0, 0, 0))
    return png(f'bird_tail_{key}.png', (128, 256), fn)

def panel(name, S, x0, x1, yl, yt, z, u0, u1, m, rt, nu=10, nv=6, camber=.006):
    """flat wing panel on the xy plane: x from x0 to x1 (signed), leading edge y = yl(t), trailing y = yt(t), t = 0..1 across"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    vs = []
    for i in range(nu + 1):
        t = i / nu; row = []
        for j in range(nv + 1):
            s = j / nv; y = yl(t) + (yt(t) - yl(t)) * s
            row.append(bm.verts.new((S * (x0 + (x1 - x0) * t), S * y, S * (z + camber * math.sin(math.pi * s) * (1 - .5 * t)))))
        vs.append(row)
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (u0 + (u1 - u0) * a / nu, 1 - b / nv)
    bm.normal_update()
    ob = from_bm(name, bm, m, rt); shade(ob, True, 0)
    return ob

def make_bird(key, P):
    S = P['S']; TL = P['tail']
    def X(v): return (v[0] * S, v[1] * S, v[2] * S)
    def fn(rt):
        up = (0, 0, 1); fw = (0, -1, 0)
        Bn = [('root', X((0, 0, 0)), X((0, 0, .05)), None, fw),
              ('body', X((0, .07, .2)), X((0, -.06, .215)), 'root', up),
              ('neck', X((0, -.07, .23)), X((0, -.1, .29)), 'body', fw),
              ('head', X((0, -.1, .29)), X((0, -.155, .31)), 'neck', up),
              ('tail', X((0, .09, .2)), X((0, .09 + TL, .185)), 'body', up),
              ('wingfold', X((0, 0, .21)), X((0, .05, .21)), 'body', up)]
        for sd, sx in (('L', 1), ('R', -1)):
            Bn += [(f'wing_up.{sd}', X((sx * .05, -.045, .25)), X((sx * .15, -.035, .25)), 'body', up),
                   (f'wing_fo.{sd}', X((sx * .15, -.035, .25)), X((sx * .31, -.005, .25)), f'wing_up.{sd}', up),
                   (f'thigh.{sd}', X((sx * .025, .0, .165)), X((sx * .026, -.005, .09)), 'body', fw),
                   (f'shin.{sd}', X((sx * .026, -.005, .09)), X((sx * .026, .0, .022)), f'thigh.{sd}', fw),
                   (f'foot.{sd}', X((sx * .026, .0, .022)), X((sx * .026, -.035, .006)), f'shin.{sd}', up)]
        arm = make_armature(rt, Bn)
        el = [E(X((0, .02, .2)), .066 * S, (1.0, 1.75, 1.0)),               # body
              E(X((0, -.055, .215)), .064 * S, (1.1, 1.0, 1.08)),           # breast
              E(X((0, .07, .205)), .045 * S, (1.0, 1.2, .8)),               # rump
              E(X((0, -.02, .165)), .05 * S, (.95, 1.6, .7))]               # belly
        for i in range(5):
            t = i / 4; el.append(B(X((0, -.075 - .03 * t, .235 + .06 * t)), (.042 - .012 * t) * S))   # neck
        el += [E(X((0, -.115, .305)), .034 * S, (.95, 1.1, .95)), E(X((0, -.135, .3)), .022 * S, (.8, 1.0, .75))]   # head + face
        for sx in (1, -1):
            x = .026 * sx
            el += [E(X((x, .0, .15)), .022 * S, (.9, 1.0, 1.3))]          # feathered thigh
            for i in range(12):
                t = i / 11; el.append(B(X((x, -.004 + .004 * t, .11 - .088 * t)), (.0075 - .001 * t) * S))
            for dx, dy in ((0, -.042), (.014, -.03), (-.014, -.03), (0, .02)):  # toes
                for i in range(8):
                    t = i / 7; el.append(B(X((x + dx * sx * t, dy * t, .009 - .003 * t)), (.0055 - .0015 * t) * S))
        body = sculpt('bird_body', el, rt, use_vcol(mat('BIRD_Body_' + key, 0xffffff, 0, .62, ntex='fabric_gray_nrm.jpg', nstr=.8)), res=.0032 * S, smooth_it=8)
        uv_box(body, .1)
        V = np.array([v.co[:] for v in body.data.vertices]) / S
        c = {k: np.array(hexrgb(P[k])) ** 2.2 for k in ('body', 'breast', 'neck', 'head', 'belly', 'legs')}
        cols = np.tile(c['body'], (len(V), 1))
        cols = cols + (c['breast'] - c['body']) * (ss(-.02, -.07, V[:, 1]) * ss(.27, .24, V[:, 2]))[:, None]
        cols = cols + (c['belly'] - cols) * (ss(.19, .15, V[:, 2]) * ss(.12, .09, V[:, 2]) ** 0 * ss(.08, -.02, V[:, 1]))[:, None]
        cols = cols + (c['neck'] - cols) * (ss(.235, .255, V[:, 2]) * ss(-.06, -.085, V[:, 1]) * ss(.3, .28, V[:, 2]))[:, None]
        cols = cols + (c['head'] - cols) * ss(.275, .29, V[:, 2])[:, None]
        if P.get('bib'):
            cols = cols + (np.array(lin((.08, .07, .06))) - cols) * (ss(-.11, -.125, V[:, 1]) * ss(.3, .285, V[:, 2]) * ss(.03, .01, np.abs(V[:, 0])))[:, None]
            cols = cols + (np.array(lin((.86, .84, .8))) - cols) * (ss(.022, .03, np.abs(V[:, 0])) * ss(-.11, -.125, V[:, 1]) * ss(.29, .3, V[:, 2]) * ss(.32, .31, V[:, 2]))[:, None]
        cols = cols + (c['legs'] - cols) * ss(.115, .1, V[:, 2])[:, None]
        set_vcol(body, cols)
        heat_skin(body, arm, ['body', 'neck', 'head'] + [f'{b}.{s}' for b in ('thigh', 'shin', 'foot') for s in 'LR'])
        # folded wings: one closed feathered shape per flank, rigid to 'wingfold' (shown when perched, collapsed in flight)
        fel = []
        for sx in (1, -1):
            for i in range(10):
                t = i / 9
                y = -.045 + .25 * t; z = .238 - .022 * t; xw = .058 - .046 * t ** 1.3 + .01 * math.sin(math.pi * min(t * 1.6, 1))
                fel.append(E(X((sx * xw, y, z)), (.034 - .016 * t) * S, (.38, 1.25, 1.0 - .25 * t)))
        fw_ = sculpt('wing_folded', fel, rt, use_vcol(mat('BIRD_Fold_' + key, 0xffffff, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=1.4)), res=.0028 * S, smooth_it=6)
        uv_box(fw_, .04)
        Wv = np.array([v.co[:] for v in fw_.data.vertices]) / S
        set_vcol(fw_, fold_cols(P['wing'], Wv))
        rigid(fw_, arm, 'wingfold')
        # wings + tail panels (rigid)
        wm = mat('BIRD_Wing_' + key, 0xffffff, 0, .7, tex=wing_tex(key, P), tex_alpha=True, double=True)
        for sd, sx in (('L', 1), ('R', -1)):
            up_ = panel(f'wing_in.{sd}', S, sx * .045, sx * .152, lambda t: -.05 + .012 * t, lambda t: .088 - .012 * t, .248, 0, .42, wm, rt)
            fo_ = panel(f'wing_out.{sd}', S, sx * .148, sx * .33, lambda t: -.038 + .03 * t * t, lambda t: .076 - .05 * t ** 2.2, .25, .42, 1, wm, rt)
            rigid(up_, arm, f'wing_up.{sd}'); rigid(fo_, arm, f'wing_fo.{sd}')
            if sx < 0:
                for o in (up_, fo_):
                    o.data.flip_normals()
        tm = mat('BIRD_Tail_' + key, 0xffffff, 0, .7, tex=tail_tex(key.split('_')[-1] if False else key, P), tex_alpha=True, double=True)
        tw = P['tailw']
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); rows = []
        for j in range(7):
            s = j / 6; row = []
            for i in range(7):
                t = i / 6; w = (.022 + (tw / 2 - .022) * s) * (t * 2 - 1)
                row.append(bm.verts.new(X((w, .075 + TL * s, .205 - .02 * s + .004 * (1 - (t * 2 - 1) ** 2)))))
            rows.append(row)
        for j in range(6):
            for i in range(6):
                f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
                for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (a / 6, 1 - b / 6)
        tl = from_bm('tail_fan', bm, tm, rt); shade(tl, True, 0); rigid(tl, arm, 'tail')
        # face: beak, cere, eyes
        bl = P.get('beakL', 1.0)
        bmc = bmesh.new()
        bmesh.ops.create_cone(bmc, cap_ends=True, segments=12, radius1=.0085 * S, radius2=.0012 * S, depth=.026 * S * bl)
        for v in bmc.verts: v.co = Vector((v.co.x, -v.co.z - .013 * S * bl, v.co.y * .75))
        bk = from_bm('beak', bmc, mat('BIRD_Beak_' + key, P['beak'], 0, .35, coat=.3), rt); shade(bk)
        bk.location = X((0, -.142, .302)); rigid(bk, arm, 'head')
        ce = sphere('cere', .006 * S, X((0, -.146, .307)), mat('BIRD_Cere_' + key, P['cere'], 0, .7), rt, 12, 8, (1.1, 1.3, .7)); rigid(ce, arm, 'head')
        for sx in (1, -1):
            e = sphere(f'eye{sx}', .0062 * S, X((sx * .022, -.126, .313)), mat('BIRD_Eye_' + key, P['eye'], 0, .05, coat=1), rt, 14, 10); rigid(e, arm, 'head')
            p = sphere(f'pupil{sx}', .0032 * S, X((sx * .0262, -.128, .3135)), mat('BIRD_Pupil', 0x050505, 0, .05, coat=1), rt, 10, 8); rigid(p, arm, 'head')
        clips(arm, S)
    fn.keep_origin = False
    return fn

_bf = [float(v) for v in os.environ.get('BF', '-2.618,-1.309,-2.094,0,0,-.2').split(',')]
FOLD = {'wing_up.L': tuple(_bf[:3]), 'wing_up.R': (_bf[0], -_bf[1], -_bf[2]), 'wing_fo.L': tuple(_bf[3:]), 'wing_fo.R': (_bf[3], -_bf[4], -_bf[5])}
def fold_cols(wing, V):
    base, dark, style = wing
    f = lambda c: np.array([cc / 255 for cc in c]) ** 2.2
    y = V[:, 1]; z = V[:, 2]
    cols = np.tile(f(base), (len(V), 1))
    prim = ss(.1, .13, y)
    cols = cols * (1 - prim[:, None]) + f(dark) * prim[:, None]
    if style == 'bars':
        bar = np.clip(ss(.012, 0, np.abs(y - .035)) + ss(.012, 0, np.abs(y - .075)), 0, 1) * ss(.24, .2, z)
        cols = cols * (1 - bar[:, None]) + f((30, 32, 38)) * bar[:, None]
    if style == 'magpie':
        white = ss(.235, .225, z) * ss(-.02, .0, y) * ss(.09, .07, y)
        cols = np.tile(f((14, 16, 22)), (len(V), 1)) * (1 - prim[:, None]) + f((26, 52, 100)) * prim[:, None]
        cols = cols * (1 - white[:, None]) + f((236, 236, 234)) * white[:, None]
    if style == 'sparrow':
        streak = (np.sin(y * 260) > .3) * ss(.12, .08, y) * .6
        cols = cols * (1 - streak[:, None]) + f((52, 34, 20)) * streak[:, None]
        wb = ss(.008, 0, np.abs(y - .02)) * ss(.24, .21, z)
        cols = cols * (1 - wb[:, None]) + f((236, 230, 220)) * wb[:, None]
    return cols

FOLD_LOC = {'wing_up.L': (0, 0, .028), 'wing_up.R': (0, 0, .028)}
def fold_keys(d, extra=None):
    out = {k: [(0, v), (d, v)] for k, v in FOLD.items()}
    if extra: out.update(extra)
    return out
def fold_loc(d, S, extra=None):
    out = {k: [(0, tuple(c * S for c in v)), (d, tuple(c * S for c in v))] for k, v in FOLD_LOC.items()}
    if extra: out.update(extra)
    return out

def scale_keys(arm, act_name, sc):
    act = bpy.data.actions[act_name + '__' + arm.name]
    ad = arm.animation_data; ad.action = act
    for bn, keys in sc.items():
        pb = arm.pose.bones[bn]
        for t, v in keys:
            pb.scale = v; pb.keyframe_insert('scale', frame=1 + t * 30)
        pb.scale = (1, 1, 1)
    ad.action = None

HIDE = (.001, .001, .001)
def clips(arm, S):
    d = 4.0
    bone_clip(arm, 'idle', fold_keys(d, {'head': cyc(d, [(0, 0, 0), (0, 0, .5), (0, 0, .5), (.1, 0, 0), (0, 0, -.5), (0, 0, 0)]),
                                         'body': cyc(d, [(0, 0, 0), (.02, 0, 0)] * 2), 'tail': cyc(d, [(0, 0, 0), (.08, 0, 0), (0, 0, 0), (0, 0, 0)])}), fold_loc(d, S), dur=d)
    d = .6
    bone_clip(arm, 'walk', fold_keys(d, {'neck': cyc(d, [(-.25, 0, 0), (.15, 0, 0)]), 'head': cyc(d, [(.25, 0, 0), (-.12, 0, 0)]),
                                         'thigh.L': cyc(d, [(.5, 0, 0), (-.4, 0, 0)]), 'thigh.R': cyc(d, [(-.4, 0, 0), (.5, 0, 0)]),
                                         'shin.L': cyc(d, [(-.3, 0, 0), (0, 0, 0)]), 'shin.R': cyc(d, [(0, 0, 0), (-.3, 0, 0)]),
                                         'body': cyc(d, [(0, 0, .06), (0, 0, -.06)])}), fold_loc(d, S), dur=d)
    d = 1.6
    bone_clip(arm, 'peck', fold_keys(d, {'body': [(0, (0, 0, 0)), (.3, (-.45, 0, 0)), (.5, (-.4, 0, 0)), (.65, (-.45, 0, 0)), (.85, (-.4, 0, 0)), (1.2, (0, 0, 0)), (d, (0, 0, 0))],
                                         'neck': [(0, (0, 0, 0)), (.3, (1.35, 0, 0)), (.5, (1.1, 0, 0)), (.65, (1.4, 0, 0)), (.85, (1.1, 0, 0)), (1.2, (0, 0, 0)), (d, (0, 0, 0))],
                                         'head': [(0, (0, 0, 0)), (.3, (-.35, 0, 0)), (1.2, (0, 0, 0)), (d, (0, 0, 0))],
                                         'tail': [(0, (0, 0, 0)), (.3, (.5, 0, 0)), (1.2, (0, 0, 0)), (d, (0, 0, 0))],
                                         'thigh.L': [(0, (0, 0, 0)), (.3, (.45, 0, 0)), (1.2, (0, 0, 0)), (d, (0, 0, 0))],
                                         'thigh.R': [(0, (0, 0, 0)), (.3, (.45, 0, 0)), (1.2, (0, 0, 0)), (d, (0, 0, 0))]}), fold_loc(d, S), dur=d)
    d = .36; a = .75
    bone_clip(arm, 'fly', {'wing_up.L': cyc(d, [(a, 0, 0), (-a, 0, 0)]), 'wing_up.R': cyc(d, [(a, 0, 0), (-a, 0, 0)]),
                           'wing_fo.L': cyc(d, [(.25, 0, 0), (-.5, 0, .25)]), 'wing_fo.R': cyc(d, [(.25, 0, 0), (-.5, 0, -.25)]),
                           'body': cyc(d, [(-.05, 0, 0), (.05, 0, 0)]), 'tail': cyc(d, [(0, 0, 0), (.1, 0, 0)]),
                           'thigh.L': cyc(d, [(-1.3, 0, 0)] * 2), 'thigh.R': cyc(d, [(-1.3, 0, 0)] * 2), 'shin.L': cyc(d, [(1.6, 0, 0)] * 2), 'shin.R': cyc(d, [(1.6, 0, 0)] * 2),
                           'neck': cyc(d, [(.3, 0, 0)] * 2)}, {'root': cyc(d, [(0, 0, .012), (0, 0, -.012)])}, dur=d)
    for nm, dd in (('idle', 4.0), ('walk', .6), ('peck', 1.6)):
        scale_keys(arm, nm, {b: [(0, HIDE), (dd, HIDE)] for b in ('wing_up.L', 'wing_up.R')})
    scale_keys(arm, 'fly', {'wingfold': [(0, HIDE), (.36, HIDE)]})
    d = 3.0
    bone_clip(arm, 'glide', {'wing_up.L': cyc(d, [(.12, 0, 0), (.06, 0, 0)]), 'wing_up.R': cyc(d, [(.12, 0, 0), (.06, 0, 0)]),
                             'wing_fo.L': cyc(d, [(-.05, 0, 0), (.02, 0, 0)]), 'wing_fo.R': cyc(d, [(-.05, 0, 0), (.02, 0, 0)]),
                             'root': cyc(d, [(0, .12, 0), (0, -.12, 0)]), 'thigh.L': cyc(d, [(-1.3, 0, 0)] * 2), 'thigh.R': cyc(d, [(-1.3, 0, 0)] * 2),
                             'shin.L': cyc(d, [(1.6, 0, 0)] * 2), 'shin.R': cyc(d, [(1.6, 0, 0)] * 2), 'neck': cyc(d, [(.3, 0, 0)] * 2), 'tail': cyc(d, [(0, 0, 0), (0, 0, .1)])}, dur=d)
    scale_keys(arm, 'glide', {'wingfold': [(0, HIDE), (d, HIDE)]})

from mathutils import Vector
ASSETS = {n: make_bird(n.split('_')[-1], P) for n, P in SPECIES.items()}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
