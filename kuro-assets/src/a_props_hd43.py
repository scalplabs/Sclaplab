"""Props HD batch 43 (Korean street vehicles, HD rebuild of the early toy-like cars): lofted smooth bodies with real wheel arches, glass
greenhouse, pillars, lamps, mirrors, door seams, handles and Korean-style plates.  Brand taxi (roof sign glows), police patrol car
(light bar flashes), compact hatchback, SUV, 1-ton cabover cargo truck (tailgate drops), low-floor city bus (doors fold open),
green village bus (doors open), delivery scooter with food box (box lid opens).  Every vehicle faces -y and has a 'drive' clip
that spins the wheels in place (move the root yourself).  All names fictional (KURO).  run: python3 a_props_hd43.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_rubber)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
PI = math.pi

def paint(name, col): return mat(name, col, .55, .22, coat=1.0)
def M_glassc(): return mat('VH_Glass', 0x0a0e12, .3, .03, coat=1, alpha=.9)
def M_trim(): return mat('VH_Trim', 0x0c0c0e, 0, .45)
def M_head(): return mat('VH_Headlamp', 0xf4f8ff, 0, .05, emit=0xeef4ff, emit_s=3)
def M_drl(): return mat('VH_DRL', 0xffffff, 0, .1, emit=0xffffff, emit_s=8)
def M_tail(): return mat('VH_Tail', 0xa00810, 0, .1, emit=0xff1a1a, emit_s=4)
def M_amber(): return mat('VH_Amber', 0xff9a20, 0, .1, emit=0xff9a20, emit_s=3)
def M_tyre(): return mat('VH_Tyre', 0x141414, 0, .85)
def M_rim(): return mat('VH_Rim', 0xb8bcc0, .95, .25)

def interp(pts, y):
    ys = [p[0] for p in pts]; vs = [p[1] for p in pts]
    return float(np.interp(y, ys, vs))

def loft(name, ys, wf, z0f, z1f, m, parent, n=40, p=4.0, pz=None, cap=True):
    """smooth body: superellipse sections along y. wf/z0f/z1f are functions of y."""
    pz = pz or p
    bm = bmesh.new(); rings = []
    for y in ys:
        w, z0, z1 = wf(y), z0f(y), z1f(y); zc = (z0 + z1) / 2; h = max((z1 - z0) / 2, 1e-4)
        ring = []
        for i in range(n):
            t = 2 * PI * i / n; c, s = math.cos(t), math.sin(t)
            x = w * math.copysign(abs(c) ** (2 / p), c); z = zc + h * math.copysign(abs(s) ** (2 / pz), s)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if cap:
        for ring, rev in ((rings[0], False), (rings[-1], True)):
            ctr = bm.verts.new(tuple(sum((v.co for v in ring), Vector()) / n))
            for i in range(n):
                f = (ctr, ring[(i + 1) % n], ring[i]) if not rev else (ctr, ring[i], ring[(i + 1) % n])
                bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); shade(o, True, 50); return o

def arch_z0(base, axles, R):
    def f(y):
        z = base(y)
        for (ay, az) in axles:
            d = y - ay
            if abs(d) < R: z = max(z, az + math.sqrt(R * R - d * d) * .98)
        return z
    return f

def greenhouse(name, ya, yr0, yr1, yb, zb, zt, wb, wt, m, parent, n=10):
    """glass cabin from windshield base ya to rear-window base yb; flat roof between yr0..yr1"""
    bm = bmesh.new(); rings = []
    ys = list(np.linspace(ya, yb, 26))
    for y in ys:
        if y < yr0: t = (y - ya) / (yr0 - ya); zt_ = zb + (zt - zb) * t; wt_ = wb + (wt - wb) * t
        elif y > yr1: t = (yb - y) / (yb - yr1); zt_ = zb + (zt - zb) * t; wt_ = wb + (wt - wb) * t
        else: zt_, wt_ = zt, wt
        ring = []
        pts = [(-wb, zb), (-(wb + (wt_ - wb) * .6), zb + (zt_ - zb) * .6), (-wt_, zt_ - .02 * (zt_ > zb + .03)), (-wt_ * .6, zt_), (0, zt_ + .005),
               (wt_ * .6, zt_), (wt_, zt_ - .02 * (zt_ > zb + .03)), ((wb + (wt_ - wb) * .6), zb + (zt_ - zb) * .6), (wb, zb)]
        for x, z in pts: ring.append(bm.verts.new((x, y, max(z, zb))))
        rings.append(ring)
    k = len(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(k - 1):
            try: bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); shade(o, True, 40); return o

def wheel(name, parent, loc, R=.33, W=.22, side=1, spokes=5, rimcol=None):
    g = node(name, parent, loc)
    sp = node(f'{name}_spin', g)
    lathe(f'{name}_tyre', [(R * .66, -W / 2), (R * .93, -W / 2), (R, -W * .3), (R, W * .3), (R * .93, W / 2), (R * .66, W / 2)], (0, 0, 0), M_tyre(), sp, 48, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
    rim = lathe(f'{name}_rim', [(0, W * .32), (R * .2, W * .36), (R * .64, W * .28), (R * .67, W * .1), (R * .67, -W * .4)], (0, 0, 0), rimcol or M_rim(), sp, 40, close_bot=False)
    rim.rotation_euler = (0, side * PI / 2, 0)
    for i in range(spokes):
        a = i * 2 * PI / spokes
        o = rbox(f'{name}_sp{i}', (.045, .012, R * .5), (side * W * .33, math.cos(a) * R * .38, math.sin(a) * R * .38), M_rim(), sp, .004, 2, rot=(a - PI / 2, 0, 0))
    cyl(f'{name}_cap', R * .12, .012, (side * W * .36, 0, 0), M_satin(), sp, 24, rot=(0, side * PI / 2, 0))
    cyl(f'{name}_disc', R * .5, .02, (side * -W * .05, 0, 0), mat('VH_Brake', 0x5a5a5a, .8, .4), g, 32, rot=(0, PI / 2, 0))
    return sp

def plate_tex(txt, yellow=False):
    def f(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 214, 40) if yellow else (248, 248, 244)); d.rectangle([4, 4, W - 5, H - 5], outline=(20, 20, 20), width=4)
        d.text((W / 2, H / 2), txt, font=ImageFont.truetype(FK, int(H * .7)), fill=(20, 20, 20), anchor='mm')
    return f

def plate(name, parent, loc, txt, rear=False, yellow=False, w=.52, h=.11):
    m = mat(f'VH_Plate_{name}', 0xffffff, .2, .4, tex=_tex(f'vh_plate_{name}.jpg', (520, 110), plate_tex(txt, yellow)))
    return plane_uv(name, w, h, loc, m, parent, rot=(0, 0, PI) if rear else (0, 0, 0))

def mirror(name, parent, loc, s, col):
    g = node(name, parent, loc)
    stick(f'{name}_arm', (0, 0, 0), (s * .12, .02, .02), .015, M_trim(), g, 8)
    sculpt(f'{name}_cap', [E((s * .17, .02, .04), 1, (.08, .05, .055))], g, col, res=.006)
    plane_uv(f'{name}_glass', .1, .07, (s * .17, .072, .04), mat('VH_Mirror', 0xd8dce0, 1, .02), g, rot=(0, 0, PI))
    box(f'{name}_blink', (.08, .012, .012), (s * .17, -.03, .015), M_amber(), g)

def interior(rt, yf, yr, zb, half, rows=2):
    sm = mat('VH_SeatFab', 0x2a2a2e, 0, .8)
    rbox('dash', (half * 2 - .1, .3, .1), (0, yf + .22, zb + .02), M_trim(), rt, .03)
    torus('steer_wheel', .17, .015, (-half * .45, yf + .42, zb + .14), M_trim(), rt, 32, 8, rot=(1.1, 0, 0))
    ys = [yf + .75, yr] if rows == 2 else [yf + .75]
    for k, y in enumerate(ys):
        for x in ((-half * .45, half * .45) if k == 0 else (0,)):
            w = .5 if k == 0 else half * 1.7
            rbox(f'seatback{k}{x}', (w, .12, .5), (x, y, zb + .12), sm, rt, .05, rot=(-.2, 0, 0))
            for hx in ((x,) if k == 0 else (-half * .5, 0, half * .5)):
                rbox(f'headrest{k}{hx}', (.26, .1, .16), (hx, y + .08, zb + .45), sm, rt, .04)

def spin_wheels(wheels, D=3.0, turns=3):
    for w in wheels:
        clip(w, 'drive', 'rotation_euler', [(0, (0, 0, 0)), (D, (-turns * 2 * PI, 0, 0))], linear=True)

# ================================================================ sedan family
def _sedan(rt, col, plate_txt='12가 3456', taxi=False, police=False):
    P = paint('VH_Paint_' + ('taxi' if taxi else 'police' if police else 'sedan'), col)
    L2 = 2.45; ax = [(-1.45, .34), (1.4, .34)]
    ys = list(np.linspace(-L2, L2, 70))
    wf = lambda y: .92 - .14 * (abs(y + .1) / L2) ** 3.5
    z1 = lambda y: interp([(-2.45, .6), (-2.42, .74), (-2.3, .83), (-2.0, .87), (-1.6, .9), (-1.2, .96), (1.6, .99), (2.15, 1.01), (2.36, .95), (2.45, .76)], y)
    z0b = lambda y: interp([(-2.45, .42), (-2.32, .3), (-1.9, .26), (1.9, .26), (2.32, .3), (2.45, .44)], y)
    loft('body', ys, wf, arch_z0(z0b, ax, .4), z1, P, rt, 48, 4.2, 3.0)
    greenhouse('cabin', -1.18, -.42, 1.0, 1.72, .955, 1.47, .87, .7, M_glassc(), rt)
    interior(rt, -1.0, .85, .95, .8)
    loft('roof', list(np.linspace(-.44, 1.04, 20)), lambda y: .71, lambda y: 1.44, lambda y: interp([(-.44, 1.47), (-.32, 1.485), (.94, 1.485), (1.04, 1.47)], y) + .003, P, rt, 40, 6, 3)
    for s in (-1, 1):
        tube(f'a_pillar{s}', [(s * .865, -1.16, .96), (s * .79, -.8, 1.22), (s * .715, -.44, 1.45)], .03, P, rt, 10)
        tube(f'c_pillar{s}', [(s * .715, 1.0, 1.45), (s * .79, 1.4, 1.22), (s * .865, 1.7, .98)], .055, P, rt, 10)
        tube(f'b_pillar{s}', [(s * .875, .3, .96), (s * .705, .3, 1.47)], .035, M_trim(), rt, 8)
        tube(f'belt{s}', [(s * .876, -1.16, .955), (s * .878, 1.7, .975)], .012, M_trim(), rt, 8)
        for k, y in enumerate((-1.1, .3, 1.5)):
            box(f'seam{s}_{k}', (.004, .006, .5), (s * (wf(y) - .002), y, .66), M_trim(), rt)
        for k, y in enumerate((-.05, 1.05)):
            rbox(f'handle{s}_{k}', (.02, .14, .03), (s * (wf(y) + .004), y, .86), M_chrome(), rt, .008)
        mirror(f'mirror{s}', rt, (s * .85, -1.02, 1.0), s, P)
        rbox(f'headlamp_hous{s}', (.36, .06, .08), (s * .6, -2.335, .785), M_trim(), rt, .015, rot=(.55, 0, s * -.22))
        box(f'headlamp{s}', (.3, .05, .045), (s * .6, -2.345, .79), M_head(), rt, rot=(.55, 0, s * -.22))
        box(f'drl{s}', (.3, .02, .01), (s * .6, -2.37, .76), M_drl(), rt, rot=(.55, 0, s * -.22))
        sculpt(f'taillamp{s}', [E((s * .56, 2.36, .9), 1, (.22, .05, .045))], rt, M_tail(), res=.008)
        rbox(f'fog{s}', (.12, .03, .04), (s * .6, -2.44, .46), M_trim(), rt, .01)
    rbox('grille', (.9, .05, .16), (0, -2.43, .62), M_trim(), rt, .03)
    for k in range(5): box(f'grille_bar{k}', (.86, .01, .008), (0, -2.457, .56 + k * .03), M_satin(), rt)
    rbox('intake', (1.2, .04, .12), (0, -2.43, .38), M_trim(), rt, .03)
    rbox('diffuser', (1.3, .05, .1), (0, 2.43, .36), M_trim(), rt, .02)
    box('tail_bar', (1.0, .02, .03), (0, 2.43, .9), M_tail(), rt)
    text_mesh('badge', 'KURO', .05, (0, 2.445, .78), M_chrome(), rt, .002, rot=(PI / 2, 0, PI))
    plate('plate_f', rt, (0, -2.47, .47), plate_txt)
    plate('plate_r', rt, (0, 2.452, .62), plate_txt, rear=True)
    for s in (-1, 1):
        for (ay, az) in ax:
            lathe(f'liner{s}{ay}', [(.39, -.12), (.41, .12)], (s * .8, ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax): wh.append(wheel(f'wheel{s}_{k}', rt, (s * .8, ay, az), .34, .23, s))
    box('under', (1.6, 4.4, .02), (0, 0, .25), M_blackmatte(), rt)
    D = 3.0; spin_wheels(wh, D)
    if taxi:
        for s in (-1, 1):
            text_mesh(f'door_t{s}', 'KURO TAXI', .1, (s * (wf(.3) + .005), .3, .7), mat('VH_TaxiInk', 0x1a1a1a, 0, .5), rt, .002, rot=(PI / 2, 0, -s * PI / 2))
        sg = node('roof_sign', rt, (0, .35, 1.48))
        rbox('sign_base', (.5, .16, .03), (0, 0, .015), M_trim(), sg, .01)
        rbox('sign_box', (.46, .13, .15), (0, 0, .1), mat('VH_TaxiSign', 0xfff2a0, 0, .3, emit=0xffe060, emit_s=0.6), sg, .03)
        text_mesh('sign_t', 'TAXI', .08, (0, -.068, .07), mat('VH_TaxiSignInk', 0x1a1a1a, 0, .4), sg, .003)
        lit = rbox('sign_lit', (.465, .135, .155), (0, 0, .1), mat('VH_TaxiSignOn', 0xfff2a0, 0, .3, emit=0xffe060, emit_s=5, alpha=.5), sg, .03)
        clip(lit, 'drive', 'scale', [(0, (.001,) * 3), (.5, (.001,) * 3), (.55, (1, 1, 1)), (D, (1, 1, 1))])
    if police:
        for s in (-1, 1):
            box(f'stripe_b{s}', (.006, 4.2, .1), (s * (.93), .0, .7), mat('VH_PoliceBlue', 0x1a3aa0, .3, .3, coat=1), rt)
            box(f'stripe_y{s}', (.006, 4.2, .03), (s * (.932), .0, .63), mat('VH_PoliceYellow', 0xf0c020, .3, .3, coat=1), rt)
            text_mesh(f'door_t{s}', 'POLICE', .16, (s * .94, .2, .66), mat('VH_PoliceInk', 0xffffff, 0, .4), rt, .003, rot=(PI / 2, 0, -s * PI / 2))
        lb = node('lightbar', rt, (0, .3, 1.48))
        rbox('lb_base', (1.1, .26, .05), (0, 0, .025), M_trim(), lb, .02)
        cr = rbox('lb_red', (.5, .22, .08), (-.27, 0, .09), mat('VH_LbRed', 0xff1a2a, 0, .1, emit=0xff1a2a, emit_s=8, alpha=.85), lb, .03)
        cb = rbox('lb_blue', (.5, .22, .08), (.27, 0, .09), mat('VH_LbBlue', 0x1a5aff, 0, .1, emit=0x1a5aff, emit_s=8, alpha=.85), lb, .03)
        for o, ph in ((cr, 0), (cb, .25)):
            k = []
            for i in range(6):
                t = i * .5 + ph; k += [(t, (1, 1, 1)), (t + .24, (1, 1, 1)), (t + .25, (.001,) * 3), (t + .49, (.001,) * 3)]
            clip(o, 'drive', 'scale', [(0, (1, 1, 1) if ph == 0 else (.001,) * 3)] + [kk for kk in k if kk[0] <= D])
        text_mesh('hood_t', 'POLICE', .12, (0, -2.0, .845), mat('VH_PoliceInk', 0xffffff, 0, .4), rt, .002, rot=(.05, 0, 0))

def hd_taxi(rt): _sedan(rt, 0xe8701a, '서울 33바 1047', taxi=True)
def hd_police_car(rt): _sedan(rt, 0xf2f2f0, '12가 0112', police=True)

# ================================================================ compact hatchback
def hd_compact_car(rt):
    P = paint('VH_Paint_compact', 0x8ac8d8)
    L2 = 1.9; ax = [(-1.18, .3), (1.22, .3)]
    ys = list(np.linspace(-L2, L2, 60))
    wf = lambda y: .82 - .12 * (abs(y + .05) / L2) ** 3
    z1 = lambda y: interp([(-1.9, .55), (-1.86, .68), (-1.7, .78), (-1.2, .86), (-.75, .95), (1.6, .98), (1.86, .95), (1.9, .7)], y)
    z0b = lambda y: interp([(-1.9, .4), (-1.78, .26), (1.78, .26), (1.9, .42)], y)
    loft('body', ys, wf, arch_z0(z0b, ax, .36), z1, P, rt, 48, 3.8, 3)
    greenhouse('cabin', -.72, .0, 1.5, 1.84, .95, 1.52, .78, .66, M_glassc(), rt)
    interior(rt, -.55, 1.05, .94, .72)
    loft('roof', list(np.linspace(-.02, 1.55, 18)), lambda y: .68, lambda y: 1.49, lambda y: interp([(-.02, 1.52), (.1, 1.535), (1.45, 1.535), (1.55, 1.52)], y) + .003, P, rt, 40, 6, 3)
    box('spoiler', (1.2, .14, .04), (0, 1.62, 1.53), P, rt, rot=(-.2, 0, 0))
    for s in (-1, 1):
        tube(f'a_pillar{s}', [(s * .78, -.7, .96), (s * .72, -.35, 1.25), (s * .67, 0, 1.51)], .03, P, rt, 10)
        tube(f'c_pillar{s}', [(s * .67, 1.5, 1.51), (s * .74, 1.7, 1.25), (s * .79, 1.84, .97)], .06, P, rt, 10)
        tube(f'b_pillar{s}', [(s * .785, .55, .96), (s * .665, .55, 1.52)], .035, M_trim(), rt, 8)
        tube(f'belt{s}', [(s * .785, -.7, .955), (s * .79, 1.84, .975)], .012, M_trim(), rt, 8)
        box(f'seam{s}', (.004, .006, .5), (s * (wf(.55) - .002), .55, .66), M_trim(), rt)
        rbox(f'handle{s}', (.02, .13, .03), (s * (wf(.3) + .004), .3, .87), M_chrome(), rt, .008)
        mirror(f'mirror{s}', rt, (s * .76, -.58, 1.0), s, P)
        box(f'headlamp{s}', (.26, .04, .07), (s * .5, -1.835, .8), M_head(), rt, rot=(0, 0, s * -.35))
        box(f'drl{s}', (.22, .02, .012), (s * .5, -1.86, .76), M_drl(), rt, rot=(0, 0, s * -.35))
        sculpt(f'taillamp{s}', [E((s * .64, 1.84, 1.05), 1, (.09, .05, .13))], rt, M_tail(), res=.007)
    rbox('grille', (.6, .05, .1), (0, -1.875, .62), M_trim(), rt, .02)
    for k in range(3): box(f'grille_bar{k}', (.56, .01, .008), (0, -1.902, .59 + k * .03), M_satin(), rt)
    rbox('bumper_r', (1.4, .05, .12), (0, 1.88, .42), M_trim(), rt, .03)
    plate('plate_f', rt, (0, -1.915, .44), '58허 2210')
    plate('plate_r', rt, (0, 1.912, .62), '58허 2210', rear=True)
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax):
            lathe(f'liner{s}{k}', [(.35, -.1), (.37, .1)], (s * .7, ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
            wh.append(wheel(f'wheel{s}_{k}', rt, (s * .7, ay, az), .3, .19, s, 4, mat('VH_RimWhite', 0xf0f0ec, .3, .3)))
    box('under', (1.4, 3.4, .02), (0, 0, .25), M_blackmatte(), rt)
    spin_wheels(wh)

# ================================================================ SUV
def hd_suv(rt):
    P = paint('VH_Paint_suv', 0x1e2228)
    L2 = 2.38; ax = [(-1.45, .38), (1.42, .38)]
    ys = list(np.linspace(-L2, L2, 70))
    wf = lambda y: .96 - .1 * (abs(y) / L2) ** 4
    z1 = lambda y: interp([(-2.38, .72), (-2.34, .88), (-2.15, .98), (-1.0, 1.08), (2.2, 1.12), (2.36, 1.08), (2.38, .9)], y)
    z0b = lambda y: interp([(-2.38, .5), (-2.2, .36), (2.2, .36), (2.38, .52)], y)
    loft('body', ys, wf, arch_z0(z0b, ax, .46), z1, P, rt, 48, 5.0, 3.5)
    greenhouse('cabin', -1.0, -.25, 2.0, 2.26, 1.08, 1.74, .9, .78, M_glassc(), rt)
    interior(rt, -.82, .95, 1.07, .84)
    loft('roof', list(np.linspace(-.28, 2.08, 22)), lambda y: .79, lambda y: 1.71, lambda y: interp([(-.28, 1.74), (-.15, 1.755), (2.0, 1.755), (2.08, 1.74)], y) + .003, P, rt, 40, 7, 3)
    for s in (-1, 1):
        stick(f'rail{s}', (s * .62, -.1, 1.8), (s * .62, 1.95, 1.8), .018, M_satin(), rt, 10)
        for y in (-.1, 1.95): stick(f'rail_post{s}{y}', (s * .62, y, 1.755), (s * .62, y, 1.8), .02, M_trim(), rt, 8)
        tube(f'a_pillar{s}', [(s * .9, -.98, 1.09), (s * .84, -.6, 1.42), (s * .785, -.25, 1.745)], .035, P, rt, 10)
        tube(f'd_pillar{s}', [(s * .785, 2.0, 1.745), (s * .84, 2.15, 1.42), (s * .9, 2.26, 1.11)], .05, P, rt, 10)
        for y in (.45, 1.3): tube(f'pillar{s}{y}', [(s * .905, y, 1.08), (s * .79, y, 1.745)], .035, M_trim(), rt, 8)
        tube(f'belt{s}', [(s * .905, -.98, 1.075), (s * .905, 2.26, 1.1)], .012, M_trim(), rt, 8)
        tube(f'cladding{s}', [(s * .93, -1.0, .5), (s * .93, 1.0, .5)], .05, M_blackmatte(), rt, 8)
        for k, y in enumerate((-.9, .45, 1.35)):
            box(f'seam{s}_{k}', (.004, .006, .6), (s * (wf(y) - .002), y, .78), M_trim(), rt)
        for k, y in enumerate((.1, 1.0)): rbox(f'handle{s}_{k}', (.02, .15, .035), (s * (wf(y) + .004), y, 1.0), M_chrome(), rt, .008)
        mirror(f'mirror{s}', rt, (s * .9, -.85, 1.14), s, P)
        box(f'headlamp{s}', (.34, .04, .07), (s * .6, -2.36, .93), M_head(), rt, rot=(0, 0, s * -.1))
        box(f'drl{s}', (.3, .02, .012), (s * .6, -2.385, .88), M_drl(), rt, rot=(0, 0, s * -.1))
        box(f'taillamp{s}', (.3, .04, .1), (s * .7, 2.36, 1.02), M_tail(), rt)
    rbox('grille', (1.0, .05, .3), (0, -2.37, .72), M_trim(), rt, .03)
    for k in range(6): box(f'grille_bar{k}', (.96, .01, .012), (0, -2.398, .6 + k * .045), M_chrome(), rt)
    rbox('skid_f', (1.2, .05, .12), (0, -2.37, .45), M_satin(), rt, .03)
    rbox('skid_r', (1.2, .05, .12), (0, 2.37, .5), M_satin(), rt, .03)
    text_mesh('badge', 'KURO', .07, (0, -2.4, .84), M_chrome(), rt, .003)
    plate('plate_f', rt, (0, -2.4, .55), '160누 7788')
    plate('plate_r', rt, (0, 2.392, .78), '160누 7788', rear=True)
    wh = []
    for s in (-1, 1):
        for k, (ay, az) in enumerate(ax):
            lathe(f'liner{s}{k}', [(.45, -.13), (.47, .13)], (s * .82, ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
            wh.append(wheel(f'wheel{s}_{k}', rt, (s * .82, ay, az), .38, .26, s, 6, mat('VH_RimDark', 0x3a3c40, .9, .3)))
    box('under', (1.6, 4.3, .02), (0, 0, .34), M_blackmatte(), rt)
    spin_wheels(wh)

# ================================================================ 1-ton cabover cargo truck
def hd_cargo_truck(rt):
    P = paint('VH_Paint_truck', 0xe8ecf0)
    ax = [(-1.3, .3), (1.25, .3)]
    # cab: lofted short box with sloped windshield
    loft('cab', list(np.linspace(-2.45, -.95, 30)), lambda y: .86 - .06 * max(0, (-2.2 - y) / .25) ** 2,
         arch_z0(lambda y: .45, [ax[0]], .38), lambda y: interp([(-2.45, 1.05), (-2.4, 1.15), (-2.1, 1.3), (-1.5, 1.95), (-1.0, 2.0), (-.95, 1.9)], y), P, rt, 48, 5.0, 4)
    gm = M_glassc()
    plane_uv('windshield', 1.5, .62, (0, -2.03, 1.62), gm, rt, rot=(-.95, 0, 0))
    for s in (-1, 1):
        plane_uv(f'side_win{s}', .55, .5, (s * .862, -1.45, 1.62), gm, rt, rot=(0, 0, s * PI / 2))
        box(f'door_seam{s}', (.004, .006, 1.1), (s * .861, -1.0, 1.2), M_trim(), rt)
        box(f'door_seam2{s}', (.004, .006, 1.1), (s * .861, -1.95, 1.2), M_trim(), rt)
        rbox(f'handle{s}', (.02, .14, .03), (s * .865, -1.15, 1.25), M_trim(), rt, .008)
        g = node(f'mirror{s}', rt, (s * .86, -1.9, 1.7))
        stick(f'm_arm{s}', (0, 0, 0), (s * .2, -.05, 0), .012, M_trim(), g, 8)
        stick(f'm_post{s}', (s * .2, -.05, -.18), (s * .2, -.05, .18), .01, M_trim(), g, 8)
        rbox(f'm_head{s}', (.04, .14, .3), (s * .24, -.05, 0), M_trim(), g, .015)
        box(f'headlamp{s}', (.26, .05, .14), (s * .58, -2.43, .98), M_head(), rt)
        box(f'blinker{s}', (.1, .05, .1), (s * .78, -2.42, .98), M_amber(), rt)
        stick(f'step{s}', (s * .8, -1.6, .55), (s * .8, -1.1, .55), .025, M_satin(), rt, 8)
    rbox('grille', (.7, .04, .3), (0, -2.44, .98), M_trim(), rt, .02)
    for k in range(4): box(f'grille_bar{k}', (.66, .01, .02), (0, -2.462, .88 + k * .07), M_satin(), rt)
    rbox('bumper_f', (1.75, .14, .2), (0, -2.47, .62), mat('VH_BumperGrey', 0x5a5e62, .1, .5), rt, .03)
    text_mesh('badge', 'KURO 1T', .07, (0, -2.462, 1.22), M_chrome(), rt, .003)
    plate('plate_f', rt, (0, -2.55, .58), '83노 5521', yellow=True)
    # chassis + drop-side bed
    box('frame', (.9, 3.2, .12), (0, .1, .5), M_blackmatte(), rt)
    rbox('bed_floor', (1.74, 2.9, .06), (0, .55, .72), mat('VH_BedFloor', 0x8a8e92, .6, .4), rt, .01)
    bm = mat('VH_BedSide', 0xd8dce0, .7, .35)
    for s in (-1, 1):
        rbox(f'bed_side{s}', (.04, 2.9, .38), (s * .87, .55, .94), bm, rt, .008)
        for k in range(4): box(f'side_rib{s}{k}', (.046, .01, .36), (s * .87, -.8 + k * .9, .94), M_satin(), rt)
    rbox('bed_front', (1.74, .05, .7), (0, -.88, 1.08), bm, rt, .008)
    for k in range(5): stick(f'guard{k}', (-.85 + k * .425, -.9, 1.43), (-.85 + k * .425, -.9, 1.7), .012, M_satin(), rt, 6)
    stick('guard_top', (-.86, -.9, 1.7), (.86, -.9, 1.7), .014, M_satin(), rt, 8)
    tg = node('tailgate', rt, (0, 2.0, .75))
    rbox('tg_m', (1.74, .04, .38), (0, 0, .19), bm, tg, .008)
    for k in range(3): box(f'tg_rib{k}', (.01, .046, .36), (-.6 + k * .6, 0, .19), M_satin(), tg)
    for s in (-1, 1): box(f'taillamp{s}', (.18, .04, .1), (s * .7, 2.03, .55), M_tail(), rt)
    plate('plate_r', rt, (0, 2.04, .45), '83노 5521', rear=True, yellow=True)
    cols = [0xc89a5a, 0xb8884a, 0xd8aa6a]
    r = random.Random(5)
    for i in range(7):
        x = -.5 + (i % 3) * .5; y = -.4 + (i // 3) * .7; z = .75
        rbox(f'cargo{i}', (.45, .55, .4), (x + r.uniform(-.03, .03), y, z + .2), mat(f'VH_Box{i % 3}', cols[i % 3], 0, .8), rt, .01)
        box(f'cargo_tape{i}', (.46, .06, .402), (x, y, z + .2), mat('VH_Tape', 0xd8c890, 0, .4), rt)
    wh = []
    for s in (-1, 1):
        wh.append(wheel(f'wheel_f{s}', rt, (s * .76, ax[0][0], ax[0][1]), .3, .19, s, 6, mat('VH_RimSteel', 0xd8d8d4, .6, .4)))
        wh.append(wheel(f'wheel_r{s}', rt, (s * .72, ax[1][0], ax[1][1]), .3, .3, s, 6, mat('VH_RimSteel', 0xd8d8d4, .6, .4)))
    D = 3.0; spin_wheels(wh, D)
    clip(tg, 'drive', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.8, (1.55, 0, 0)), (D, (1.55, 0, 0))])

# ================================================================ buses
def _dest(txt, col=(255, 160, 30)):
    def f(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(8, 8, 8))
        for x in range(0, W, 6):
            for y in range(0, H, 6): d.point((x, y), fill=(26, 20, 10))
        d.text((W / 2, H / 2), txt, font=ImageFont.truetype(FK, int(H * .62)), fill=col, anchor='mm')
    return f

def _bus(rt, L, W, H, col, stripe, route, dest_txt, doors_y, axles, R=.5, small=False):
    P = paint(f'VH_Paint_bus_{route}', col)
    L2 = L / 2; half = W / 2
    loft('body', list(np.linspace(-L2, L2, 80)), lambda y: half - .04 * (abs(y) / L2) ** 8, arch_z0(lambda y: .32, axles, R + .06), lambda y: H - .04 * (abs(y) / L2) ** 10, P, rt, 56, 10, 10)
    gm = M_glassc()
    plane_uv('windshield', W - .2, H * .5, (0, -L2 - .005, H * .58), gm, rt)
    plane_uv('rear_win', W - .4, H * .25, (0, L2 + .005, H * .7), gm, rt, rot=(0, 0, PI))
    plane_uv('dest', W * .7, .22, (0, -L2 - .008, H - .2), mat(f'VH_Dest{route}', 0xffffff, 0, .2, tex=_tex(f'vh_dest_{route}.jpg', (700, 140), _dest(dest_txt)), emit_tex=True, emit=0xffffff, emit_s=2.5), rt)
    box('stripe_f', (W - .1, .01, .14), (0, -L2 - .006, H * .28), mat('VH_Stripe', stripe, .3, .3, coat=1), rt)
    text_mesh('route_f', route, .16, (W * .3, -L2 - .012, H * .2), mat('VH_RouteInk', 0xffffff, 0, .4), rt, .004)
    for s in (-1, 1):
        y = -L2 + .4; n = 0
        while y < L2 - .6:
            near_door = any(abs(y + .35 - dy) < .7 for dy in doors_y) and s == -1
            if not near_door:
                plane_uv(f'win{s}_{n}', .95, H * .36, (s * (half + .003), y + .5, H * .66), gm, rt, rot=(0, 0, s * PI / 2))
                box(f'mullion{s}_{n}', (.012, .05, H * .36), (s * (half + .005), y + 1.0, H * .66), M_trim(), rt)
            y += 1.05; n += 1
        box(f'stripe{s}', (.012, L - .4, .12), (s * (half + .004), 0, H * .42), mat('VH_Stripe', stripe, .3, .3, coat=1), rt)
        text_mesh(f'side_t{s}', f'KURO BUS  {route}', .18, (s * (half + .01), .8, H * .42 - .07), mat('VH_SideInk', 0xffffff, 0, .4), rt, .004, rot=(PI / 2, 0, -s * PI / 2))
        box(f'headlamp{s}', (.3, .04, .14), (s * (half - .3), -L2 - .01, .62), M_head(), rt)
        box(f'taillamp{s}', (.14, .04, .4), (s * (half - .12), L2 + .01, .9), M_tail(), rt)
        g = node(f'mirror{s}', rt, (s * (half - .05), -L2 - .05, H - .3))
        tube(f'm_arm{s}', [(0, 0, 0), (s * .2, -.25, -.05), (s * .32, -.4, -.25)], .02, M_trim(), g, 8)
        rbox(f'm_head{s}', (.06, .16, .34), (s * .34, -.42, -.42), M_trim(), g, .02)
    plate('plate_f', rt, (0, -L2 - .012, .42), f'서울 70사 {route}', yellow=False)
    plate('plate_r', rt, (0, L2 + .012, .5), f'서울 70사 {route}', rear=True)
    D = 3.0; doors = []
    for k, dy in enumerate(doors_y):
        for j in (-1, 1):
            hinge = node(f'door{k}_{j}', rt, (-half - .02, dy + j * .45, .3))
            box(f'door{k}_{j}_frame', (.03, .44, H * .72), (0, -j * .22, H * .36), M_trim(), hinge)
            plane_uv(f'door{k}_{j}_glass', .36, H * .6, (-.018, -j * .22, H * .38), gm, hinge, rot=(0, 0, -PI / 2))
            clip(hinge, 'drive', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.3, (0, 0, j * 1.4)), (2.4, (0, 0, j * 1.4)), (D, (0, 0, 0))])
    wh = []
    for k, (ay, az) in enumerate(axles):
        for s in (-1, 1):
            lathe(f'liner{s}{k}', [(R + .05, -.18), (R + .07, .18)], (s * (half - .2), ay, az), M_blackmatte(), rt, 24, close_top=False, close_bot=False).rotation_euler = (0, PI / 2, 0)
            wh.append(wheel(f'wheel{k}{s}', rt, (s * (half - .22), ay, az), R, .3, s, 8, mat('VH_RimBus', 0xd8d8d4, .7, .35)))
    box('under', (W - .2, L - .5, .02), (0, 0, .34), M_blackmatte(), rt)
    box('roof_ac', (1.4, 2.4, .22), (0, .5, H + .1), mat('VH_RoofAC', 0xe0e2e4, .3, .4), rt)
    spin_wheels(wh, D, 2)

def hd_city_bus(rt):
    _bus(rt, 11.0, 2.49, 3.1, 0x2a5ac8, 0x8ad0ff, '470', '470 KURO STN', [-4.3, 0.3], [(-3.4, .5), (2.6, .5)])

def hd_village_bus(rt):
    _bus(rt, 7.2, 2.1, 2.75, 0x3aa04a, 0xf0e020, '07', '마을 07  KURO', [-2.7], [(-2.0, .42), (2.0, .42)], R=.42, small=True)

# ================================================================ delivery scooter
def hd_delivery_scooter(rt):
    P = paint('VH_Paint_scoot', 0xf0f0ec)
    wf = wheel('wheel_f', rt, (0, -.62, .25), .25, .12, 1, 5, M_rim())
    wr = wheel('wheel_r', rt, (0, .58, .25), .25, .13, 1, 5, M_rim())
    sculpt('floor_board', [E((0, .0, .38), 1, (.2, .42, .05))], rt, M_trim(), res=.01)
    sculpt('rear_body', [E((0, .45, .55), 1, (.2, .42, .2)), E((0, .62, .5), 1, (.17, .25, .18))], rt, P, res=.012)
    sculpt('front_shield', [E((0, -.46, .7), 1, (.22, .08, .36)), E((0, -.52, .38), 1, (.15, .1, .18))], rt, P, res=.012)
    rbox('seat', (.3, .6, .1), (0, .42, .8), mat('VH_Seat', 0x141416, 0, .6), rt, .045, 3)
    fork = node('steer', rt, (0, -.52, .9))
    stick('fork_l', (-.06, -.1, -.65), (-.06, 0, 0), .02, M_chrome(), fork, 8)
    stick('fork_r', (.06, -.1, -.65), (.06, 0, 0), .02, M_chrome(), fork, 8)
    rbox('head', (.36, .16, .14), (0, -.02, .2), P, fork, .05)
    sculpt('headlamp', [E((0, -.1, .2), 1, (.08, .02, .05))], fork, M_head(), res=.005)
    stick('bar', (-.34, .02, .26), (.34, .02, .26), .014, M_satin(), fork, 8)
    for s in (-1, 1):
        stick(f'grip{s}', (s * .3, .02, .26), (s * .38, .02, .26), .02, M_rubber(), fork, 8)
        stick(f'mirror_post{s}', (s * .2, .02, .26), (s * .26, .04, .48), .007, M_satin(), fork, 6)
        sculpt(f'mirror{s}', [E((s * .27, .04, .5), 1, (.05, .012, .035))], fork, M_trim(), res=.004)
    sculpt('mudguard_f', [E((0, -.62, .48), 1, (.08, .2, .04))], rt, P, res=.006)
    box('taillamp', (.14, .03, .05), (0, .87, .66), M_tail(), rt)
    plate('plate_r', rt, (0, .9, .48), '서울 강남 가 1234', rear=True, w=.24, h=.13)
    rack = node('rack', rt, (0, .68, .86))
    for s in (-1, 1): stick(f'rack_bar{s}', (s * .16, -.2, 0), (s * .16, .2, 0), .012, M_blackmatte(), rack, 6)
    bx = node('box', rack, (0, 0, .02))
    rbox('box_m', (.44, .42, .38), (0, 0, .19), mat('VH_FoodBox', 0x2ac8b8, 0, .4, coat=.3), bx, .03)
    text_mesh('box_t', 'KURO EATS', .055, (0, -.212, .22), mat('VH_BoxInk', 0xffffff, 0, .4), bx, .002)
    text_mesh('box_t2', 'KURO EATS', .055, (0, .212, .22), mat('VH_BoxInk', 0xffffff, 0, .4), bx, .002, rot=(PI / 2, 0, PI))
    lid = node('lid', bx, (0, .21, .38))
    rbox('lid_m', (.45, .43, .04), (0, -.21, .02), mat('VH_FoodBoxLid', 0x1aa898, 0, .4, coat=.3), lid, .02)
    rbox('lid_handle', (.12, .02, .02), (0, -.42, .02), M_trim(), lid, .006)
    stick('kickstand', (.12, .1, .3), (.2, .14, .02), .012, M_blackmatte(), rt, 6)
    D = 3.0
    spin_wheels([wf, wr], D)
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.2, (-1.4, 0, 0)), (2.2, (-1.4, 0, 0)), (D, (0, 0, 0))])

_NAMES = ('hd_taxi', 'hd_police_car', 'hd_compact_car', 'hd_suv', 'hd_cargo_truck', 'hd_city_bus', 'hd_village_bus', 'hd_delivery_scooter')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
