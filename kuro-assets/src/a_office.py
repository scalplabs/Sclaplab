"""Batch 3: office / home props.  run: python3 a_office.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector

TEAL, MAG = 0x15aba4, 0xdb078f
def M_alu(): return mat('Aluminium', 0xbfc2c7, 1, .32, rtex='brushed_rgh.jpg')
def M_black(): return mat('BlackPlastic', 0x16171a, 0, .45)
def M_screen(): return mat('Screen', 0x0b0c10, 0, .12, emit=0x000000, emit_s=0)
def M_oak(): return mat('Oak', 0xffffff, 0, .5, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)
def M_walnut(): return mat('Walnut', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', rtex='wood_walnut_rgh.jpg', ntex='wood_walnut_nrm.jpg', nstr=.6, coat=.3)
def M_steel(): return mat('Steel', 0xb8bcc2, 1, .25)
def M_ceramic(c=0xf4f2ee): return mat('Ceramic' + hex(c), c, 0, .12, coat=1)

def screen_plane(name, w, h, loc, parent, rot=(0, 0, 0)):
    """flat quad facing -Y with 0..1 UV, material 'Screen'"""
    o = mesh_obj(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], M_screen(), parent)
    uv_plane(o, 'y'); o.location = loc; o.rotation_euler = rot
    return o

# ------------------------------------------------------------ laptop (lid opens)
def laptop(rt):
    A = M_alu(); K = M_black()
    W, D, T = .32, .222, .015
    b = box('base', (W, D, T), (0, 0, T / 2), A, rt, bev=.004, seg=3)
    box('well', (W - .03, .105, .002), (0, .025, T - .0005), K, rt, bev=.001)
    keys = []
    kw, gap = .0172, .0028
    rows = [14, 14, 13, 12, 11]
    for r, n in enumerate(rows):
        y = .068 - r * (kw + gap)
        x0 = -(n * kw + (n - 1) * gap) / 2
        for i in range(n):
            w = kw
            keys.append(box(f'k{r}_{i}', (w, kw, .0016), (x0 + i * (kw + gap) + w / 2, y, T + .0004), K, rt, bev=.0006, seg=1))
    keys.append(box('space', (.095, kw, .0016), (0, .068 - 5 * (kw + gap), T + .0004), K, rt, bev=.0006, seg=1))
    for i, x in enumerate([-.12, -.10, .10, .12]):
        keys.append(box(f'fn{i}', (kw, kw, .0016), (x, .068 - 5 * (kw + gap), T + .0004), K, rt, bev=.0006, seg=1))
    join('keyboard', keys, rt)
    box('trackpad', (.11, .068, .0006), (0, -.062, T), mat('Trackpad', 0xaeb1b6, .8, .5), rt, bev=.0015)
    box('notch', (.04, .006, .003), (0, -D / 2 + .002, T - .002), mat('Dark', 0x55585e, .8, .4), rt)
    lid = bpy.data.objects.new('lid', None); link(lid, rt); lid.location = (0, D / 2, T)
    lt = .0055
    box('lid_shell', (W, D, lt), (0, -D / 2, lt / 2), A, lid, bev=.003, seg=3)
    box('bezel', (W - .004, D - .004, .0008), (0, -D / 2, -.0002), K, lid, bev=.001)
    screen_plane('screen', W - .022, D - .03, (0, -D / 2 - .002, -.0007), lid, rot=(-math.pi / 2, 0, 0))
    sphere('logo', .012, (0, -D / 2, lt + .0001), mat('LogoGlow', 0xe6e8ec, .9, .2), lid, 32, 8, (1, 1, .02))
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (-math.radians(108), 0, 0))])
    rest(1.0)

# ------------------------------------------------------------ desk monitor
def monitor(rt):
    K = M_black(); A = M_alu()
    W, H = .62, .36
    b = lathe('foot', [(0, 0), (.11, 0), (.112, .004), (.105, .010), (0, .012)], m=A, parent=rt, n=64); b.scale = (1.3, .9, 1)
    box('neck', (.05, .025, .30), (0, .07, .16), A, rt, bev=.006).rotation_euler = (.12, 0, 0)
    box('back', (W - .02, .04, H - .03), (0, .055, .33), K, rt, bev=.015)
    box('panel', (W, .012, H), (0, .028, .33), K, rt, bev=.004)
    screen_plane('screen', W - .02, H - .03, (0, .0215, .335), rt)
    sphere('led', .002, (.27, .021, .155), mat('LED', 0xffffff, 0, .3, emit=0x6fe3ff, emit_s=4), rt, 8, 6)

# ------------------------------------------------------------ office chair (upper part swivels, casters roll)
def office_chair(rt):
    K = M_black(); S = M_steel()
    fab = mat('ChairFabric', 0xffffff, 0, .85, tex='fabric_gray_col.jpg', ntex='fabric_gray_nrm.jpg', nstr=.7)
    mesh = mat('ChairMesh', 0x202226, 0, .7)
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5
        L = .30
        leg = box(f'leg{i}', (L, .045, .03), (math.cos(a) * L / 2, math.sin(a) * L / 2, .085), K, rt, bev=.008, rot=(0, -.08, a))
        cst = bpy.data.objects.new(f'caster{i}', None); link(cst, rt); cst.location = (math.cos(a) * .29, math.sin(a) * .29, .03)
        box(f'fork{i}', (.035, .05, .028), (0, 0, .04), K, cst, bev=.008)
        for s in (-1, 1):
            w = cyl(f'wheel{i}{s}', .025, .014, (s * .009 - .007 * (s > 0), 0, .0), K, cst, 32, rot=(0, math.pi / 2, 0), bev=.004)
            w.location = (s * .011 - .007, 0, .025)
            w.location.x = s * .004 + (-.007 if s < 0 else 0)
        clip(cst, 'roll', 'rotation_euler', [(0, (0, 0, a)), (2, (0, 0, a + 2 * math.pi))], linear=True)
    lathe('hub', [(0, .06), (.055, .07), (.06, .09), (.045, .11), (0, .115)], m=K, parent=rt, n=48)
    lathe('gas_sleeve', [(.03, .11), (.03, .25), (0, .25)], m=K, parent=rt, n=32)
    lathe('gas_rod', [(.014, .25), (.014, .36), (0, .36)], m=S, parent=rt, n=32)
    up = bpy.data.objects.new('swivel', None); link(up, rt); up.location = (0, 0, .36)
    box('mech', (.20, .22, .04), (0, 0, .015), K, up, bev=.01)
    seat = box('seat', (.50, .48, .07), (0, -.02, .07), fab, up, bev=.03, seg=4); uv_box(seat, .5)
    subsurf(seat, 1)
    box('seat_shell', (.48, .46, .02), (0, -.02, .03), K, up, bev=.008)
    # backrest: curved mesh panel + frame
    nu, nv = 24, 16; Wb, Hb = .46, .55
    verts, faces = [], []
    for j in range(nv + 1):
        v = j / nv; z = .17 + v * Hb
        w = Wb * (.88 + .12 * math.sin(v * math.pi)) * (1 - .25 * max(0, v - .8) / .2)
        for i in range(nu + 1):
            u = i / nu; x = (u - .5) * w
            y = .23 + .09 * (x / (Wb / 2)) ** 2 + .05 * math.sin(v * math.pi) * -1 + .06 * v
            verts.append((x, y, z))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    bk = mesh_obj('back_mesh', verts, faces, mesh, up, smooth=True); solidify(bk, .012, 0)
    edge = [verts[i] for i in range(nu + 1)] + [verts[j * (nu + 1) + nu] for j in range(1, nv + 1)] + [verts[nv * (nu + 1) + i] for i in range(nu - 1, -1, -1)] + [verts[j * (nu + 1)] for j in range(nv - 1, 0, -1)]
    tube('back_frame', [Vector(e) for e in edge], .011, K, up, 12, closed=True)
    tube('spine', [Vector((0, .20, .05)), Vector((0, .27, .12)), Vector((0, .28, .2))], .018, K, up, 12)
    for s in (-1, 1):
        tube(f'arm{s}', [Vector((s * .22, .05, .05)), Vector((s * .25, .05, .16)), Vector((s * .25, .02, .22))], .014, K, up, 12)
        box(f'armpad{s}', (.06, .24, .025), (s * .25, -.01, .235), K, up, bev=.01)
    clip(up, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, 0, 2 * math.pi))])

# ------------------------------------------------------------ coffee mug
def mug(rt):
    C = M_ceramic()
    lathe('mug', [(0, 0), (.036, 0), (.040, .003), (.041, .010), (.042, .092), (.0425, .095), (.040, .096), (.0385, .094), (.0375, .010), (.034, .007), (0, .007)], m=C, parent=rt, n=64, angle=40)
    t = torus('handle', .028, .0065, (.046, 0, .05), C, rt, 40, 12, rot=(math.pi / 2, 0, 0), arc=math.pi * 1.25, a0=-math.pi * .62)
    t.scale = (.8, 1, 1.05)
    lathe('coffee', [(0, .080), (.0378, .080), (0, .0801)], m=mat('Coffee', 0x2a160b, 0, .06), parent=rt, n=48)

# ------------------------------------------------------------ wall clock (hands driven by clips or by code)
def wall_clock(rt):
    K = M_black(); W = mat('ClockFace', 0xf6f4ee, 0, .6)
    R = .15
    rim = lathe('rim', [(0, 0), (R * .96, 0), (R, .006), (R + .004, .02), (R, .045), (R * .95, .047), (R * .93, .04), (0, .04)], m=K, parent=rt, n=96)
    rim.rotation_euler = (-math.pi / 2, 0, 0); rim.location = (0, .045, R + .004)
    face = cyl('face', R * .93, .002, (0, .006, R + .004), W, rt, 96, rot=(math.pi / 2, 0, 0))
    cz = R + .004; fy = .0035
    for k in range(60):
        a = 2 * math.pi * k / 60; L = .018 if k % 5 == 0 else .007; th = .004 if k % 5 == 0 else .0015
        rr = R * .86 - L / 2
        box(f't{k}', (th, .001, L), (math.sin(a) * rr, fy, cz + math.cos(a) * rr), K, rt, rot=(0, a, 0))
    for h in range(1, 13):
        a = 2 * math.pi * h / 12; rr = R * .64
        tx = text(f'n{h}', str(h), .026, (math.sin(a) * rr, fy, cz + math.cos(a) * rr - .009), K, rt, depth=.0006)
        to_mesh(tx)
    gl = mat('ClockGlass', 0xffffff, 0, .02, transm=1, ior=1.5)
    sphere('glass', R * .95, (0, .015, cz), gl, rt, 64, 16, (1, .06, 1))
    def hand(name, L, wdt, col, y):
        p = bpy.data.objects.new(name, None); link(p, rt); p.location = (0, y, cz)
        box(name + '_m', (wdt, .0012, L), (0, 0, L / 2 - .015), col, p, bev=.0004)
        return p
    hh = hand('hand_hour', .075, .007, K, .0015); hm = hand('hand_min', .112, .0045, K, .0005); hs = hand('hand_sec', .12, .0015, mat('Red', 0xc8202a, 0, .4), -.0005)
    cyl('cap', .006, .006, (0, -.004, cz), K, rt, 24, rot=(math.pi / 2, 0, 0))
    # 10:10 at rest. Rotation is about -Y (clockwise seen from the front) = +Y euler
    h0, m0 = 2 * math.pi * (10 + 10 / 60) / 12, 2 * math.pi * 10 / 60
    hh.rotation_euler = (0, h0, 0); hm.rotation_euler = (0, m0, 0)
    clip(hs, 'realtime', 'rotation_euler', [(k, (0, 2 * math.pi * k / 60, 0)) for k in range(61)])
    clip(hm, 'realtime', 'rotation_euler', [(0, (0, m0, 0)), (60, (0, m0 + 2 * math.pi / 60, 0))], linear=True)
    clip(hh, 'timelapse', 'rotation_euler', [(0, (0, h0, 0)), (6, (0, h0 + 2 * math.pi / 6, 0))], linear=True)
    clip(hm, 'timelapse', 'rotation_euler', [(0, (0, m0, 0)), (6, (0, m0 + 4 * math.pi, 0))], linear=True)
    clip(hs, 'timelapse', 'rotation_euler', [(0, (0, 0, 0)), (6, (0, 2 * math.pi * 24, 0))], linear=True)

# ------------------------------------------------------------ twin-bell alarm clock (rings)
def alarm_clock(rt):
    Rd = mat('ClockRed', 0xc22a2a, .3, .3, coat=1); S = M_steel(); K = M_black(); W = mat('ClockFace', 0xf6f4ee, 0, .6)
    body = bpy.data.objects.new('body', None); link(body, rt); body.location = (0, 0, .085)
    b = lathe('case', [(0, -.022), (.058, -.022), (.062, -.018), (.064, -.010), (.064, .016), (.060, .022), (0, .022)], m=Rd, parent=body, n=72)
    b.rotation_euler = (math.pi / 2, 0, 0)
    f = cyl('face', .054, .002, (0, -.0225, 0), W, body, 72, rot=(math.pi / 2, 0, 0))
    for k in range(12):
        a = 2 * math.pi * k / 12
        box(f't{k}', (.003, .001, .009), (math.sin(a) * .045, -.0245, math.cos(a) * .045), K, body, rot=(0, a, 0))
    torus('bezel', .058, .004, (0, -.023, 0), S, body, 72, 10, rot=(math.pi / 2, 0, 0))
    for nm, L, w, ang in (('hand_hour', .028, .004, 2.2), ('hand_min', .042, .0025, -.6)):
        p = bpy.data.objects.new(nm, None); link(p, body); p.location = (0, -.026, 0); p.rotation_euler = (0, ang, 0)
        box(nm + '_m', (w, .001, L), (0, 0, L / 2 - .006), K, p)
    for s in (-1, 1):
        bell = lathe(f'bell{s}', [(0, 0), (.036, 0), (.034, .012), (.026, .024), (.012, .031), (0, .032)], m=S, parent=body, n=48)
        bell.location = (s * .036, .0, .066); bell.rotation_euler = (0, s * .45, 0)
        tube(f'leg{s}', [Vector((s * .04, -.01, -.04)), Vector((s * .052, -.018, -.07)), Vector((s * .056, -.022, -.085))], .0045, S, body, 10)
        sphere(f'foot{s}', .008, (s * .056, -.022, -.085), S, body, 16, 8)
    tube('legback', [Vector((0, .02, -.055)), Vector((0, .035, -.085))], .0045, S, body, 10)
    tube('handle', [Vector((-.03, 0, .068))] + [Vector((-.03 * math.cos(t * math.pi), 0, .068 + .028 * math.sin(t * math.pi))) for t in [k / 16 for k in range(1, 16)]] + [Vector((.03, 0, .068))], .003, S, body, 10)
    ham = bpy.data.objects.new('hammer', None); link(ham, body); ham.location = (0, .0, .062)
    tube('hammer_rod', [Vector((0, 0, 0)), Vector((0, 0, .03))], .0018, S, ham, 8)
    sphere('hammer_head', .0055, (0, 0, .031), S, ham, 16, 8)
    sh = [(i / 30, (0, random.uniform(-.06, .06) if i % 2 else 0, random.uniform(-.05, .05))) for i in range(31)]
    random.seed(4)
    clip(body, 'ring', 'rotation_euler', [(i / 30, ((-1) ** i * .02, (-1) ** i * .03, ((-1) ** (i // 2)) * .05)) for i in range(30)] + [(1, (0, 0, 0))])
    clip(ham, 'ring', 'rotation_euler', [(i / 30, (0, (-1) ** i * .55, 0)) for i in range(30)] + [(1, (0, 0, 0))])

# ------------------------------------------------------------ office desk with a drawer that opens
def desk(rt):
    O = M_oak(); K = mat('DeskMetal', 0x2a2b2e, .7, .4)
    W, D, H = 1.40, .70, .75
    t = box('top', (W, D, .035), (0, 0, H - .0175), O, rt, bev=.004); uv_box(t, 1.2)
    for x in (-W / 2 + .05, ):
        for y in (-D / 2 + .05, D / 2 - .05):
            box(f'leg{y}', (.05, .05, H - .035), (x, y, (H - .035) / 2), K, rt, bev=.006)
    box('bar', (.05, D - .1, .04), (-W / 2 + .05, 0, .06), K, rt, bev=.006)
    box('modesty', (W - .5, .015, .30), (-.2, D / 2 - .06, H - .2), K, rt, bev=.004)
    # drawer unit on the right
    cx = W / 2 - .23
    cb = box('cabinet', (.42, D - .04, H - .035), (cx, 0, (H - .035) / 2), O, rt, bev=.004); uv_box(cb, 1.2)
    hs = [.16, .2, .3]; z = H - .045
    for i, h in enumerate(hs):
        dr = bpy.data.objects.new(f'drawer{i}', None); link(dr, rt); dr.location = (cx, -(D - .04) / 2, z - h / 2)
        fr = box(f'front{i}', (.40, .02, h - .01), (0, -.01, 0), O, dr, bev=.004); uv_box(fr, 1.2)
        box(f'pull{i}', (.12, .012, .012), (0, -.028, h * .25 - .005), K, dr, bev=.004)
        box(f'tray{i}', (.36, .50, h - .05), (0, .25, -.005), mat('DrawerIn', 0x6e5a44, 0, .8), dr, bev=.002)
        if i == 0:
            clip(dr, 'open_drawer', 'location', [(0, tuple(dr.location)), (.6, (cx, -(D - .04) / 2 - .32, z - h / 2))])
        z -= h

# ------------------------------------------------------------ bookshelf, filled
def bookshelf(rt):
    Wd = M_walnut()
    W, D, H = .92, .32, 1.86; t = .025
    for nm, sz, loc in [('side_l', (t, D, H), (-W / 2 + t / 2, 0, H / 2)), ('side_r', (t, D, H), (W / 2 - t / 2, 0, H / 2)), ('top', (W, D + .02, .03), (0, -.01, H - .015)),
                        ('kick', (W - 2 * t, .02, .07), (0, -D / 2 + .03, .035)), ('back', (W - 2 * t, .01, H - .03), (0, D / 2 - .005, H / 2))]:
        o = box(nm, sz, loc, Wd, rt, bev=.003); uv_box(o, 1)
    levels = [.07, .42, .77, 1.12, 1.47]
    for i, z in enumerate(levels):
        o = box(f'shelf{i}', (W - 2 * t, D - .01, .022), (0, -.005, z), Wd, rt, bev=.002); uv_box(o, 1)
    random.seed(12)
    cols = [0x6b1d1d, 0x1f3a5a, 0x2d4a2b, 0x3b2a20, 0x1b1b1d, 0x7a5a2a, 0x8a7a5a, 0x3e3550, 0x9a3a2a, 0x2a5a5a, 0xcfc6b0, 0x4a4a4a]
    pg = mat('Pages', 0xf1e7cc, 0, .85, tex='paper_old_col.jpg')
    gold = mat('Gold', 0xd4a94a, 1, .3)
    for li, z in enumerate(levels):
        parts = []
        x = -W / 2 + t + .01; zz = z + .011
        xmax = W / 2 - t - .01
        while x < xmax - .03:
            if random.random() < .08 and li != 0:
                # horizontal stack
                n = random.randint(2, 4); bw = random.uniform(.16, .22); h0 = zz
                for k in range(n):
                    th = random.uniform(.025, .04); dd = random.uniform(.17, .22)
                    cm = mat('Cover_' + hex(cols[(li * 7 + k) % len(cols)]), cols[(li * 7 + k) % len(cols)], 0, .5, tex='leather_gray_col.jpg', rtex='leather_gray_rgh.jpg')
                    parts.append(box(f'h{li}_{k}', (bw, dd, th), (x + bw / 2, -D / 2 + dd / 2 + .03, h0 + th / 2), cm, rt, bev=.002))
                    h0 += th
                x += bw + .01; continue
            th = random.uniform(.022, .05); h = random.uniform(.20, .30); dd = random.uniform(.17, .23)
            col = random.choice(cols)
            cm = mat('Cover_' + hex(col), col, 0, .5, tex='leather_gray_col.jpg', rtex='leather_gray_rgh.jpg')
            lean = 0
            if x + th > xmax: break
            bk = box(f'b{li}_{x:.3f}', (th, dd, h), (x + th / 2, -D / 2 + dd / 2 + .03, zz + h / 2), cm, rt, bev=.002)
            uv_box(bk, .3)
            parts.append(bk)
            parts.append(box(f'p{li}_{x:.3f}', (th - .004, dd - .004, h - .008), (x + th / 2, -D / 2 + dd / 2 + .033, zz + h / 2), pg, rt))
            if random.random() < .5:
                parts.append(box(f'g{li}_{x:.3f}', (th + .001, .002, .006), (x + th / 2, -D / 2 + .029, zz + h * .8), gold, rt))
            x += th + random.uniform(0, .004)
            if random.random() < .04: x += random.uniform(.04, .1)
        join(f'books{li}', parts, rt)

# ------------------------------------------------------------ interior door with frame (door swings, handle presses)
def door(rt):
    Wp = mat('DoorPaint', 0xeeece6, 0, .45); S = M_steel()
    Wd, Hd, T = .82, 2.04, .04
    fr = .07
    for nm, sz, loc in [('jamb_l', (fr, .14, Hd), (-Wd / 2 - fr / 2, 0, Hd / 2)), ('jamb_r', (fr, .14, Hd), (Wd / 2 + fr / 2, 0, Hd / 2)),
                        ('head', (Wd + 2 * fr, .14, fr), (0, 0, Hd + fr / 2))]:
        box(nm, sz, loc, Wp, rt, bev=.006)
    leaf = bpy.data.objects.new('door', None); link(leaf, rt); leaf.location = (-Wd / 2, 0, 0)
    box('leaf', (Wd - .006, T, Hd - .01), (Wd / 2, 0, Hd / 2), Wp, leaf, bev=.004)
    for side in (-1, 1):
        for (zc, hh) in ((.55, .7), (1.45, .9)):
            box(f'panel{side}{zc}', (Wd - .22, .012, hh), (Wd / 2, side * (T / 2 + .002), zc), Wp, leaf, bev=.012, seg=3)
    hd = bpy.data.objects.new('handle', None); link(hd, leaf); hd.location = (Wd - .07, 0, 1.0)
    for side in (-1, 1):
        cyl(f'rose{side}', .026, .01, (0, side * (T / 2 + .001), 0), S, hd, 32, rot=(-side * math.pi / 2, 0, 0))
        tube(f'lever{side}', [Vector((0, side * (T / 2 + .012), 0)), Vector((0, side * (T / 2 + .045), 0)), Vector((-.03, side * (T / 2 + .055), 0)), Vector((-.11, side * (T / 2 + .055), 0))], .009, S, hd, 12)
    for z in (.25, 1.0, 1.8):
        cyl(f'hinge{z}', .008, .1, (-Wd / 2 + .002, -T / 2, z - .05), S, rt, 16)
    clip(hd, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.25, (0, .6, 0)), (.6, (0, .6, 0)), (.8, (0, 0, 0))])
    clip(leaf, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.6, (0, 0, math.radians(95)))])

# ------------------------------------------------------------ cardboard box (flaps open)
def cardboard_box(rt):
    cb = mat('Cardboard', 0xb8874f, 0, .85, tex='paper_old_col.jpg', double=True)
    tape = mat('Tape', 0xc9a26a, 0, .3)
    W, D, H = .46, .34, .32
    bm = bmesh.new(); vs = []
    for z in (0, H):
        for (x, y) in [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]: vs.append(bm.verts.new((x, y, z)))
    bm.faces.new([vs[3], vs[2], vs[1], vs[0]])
    for i in range(4):
        j = (i + 1) % 4; bm.faces.new([vs[i], vs[j], vs[j + 4], vs[i + 4]])
    b = from_bm('box', bm, cb, rt); solidify(b, .004, -1); uv_box(b, .6)
    box('tape_side', (.05, .001, .08), (0, -D / 2 - .0006, H - .04), tape, rt)
    # flaps hinge at the top edges; closed = lying over the opening, clip 'open' flips them outward
    F = [('flap_front', (0, -D / 2, H), (W - .004, D / 2, .004), (0, D / 4, .002), (2.75, 0, 0)),
         ('flap_back', (0, D / 2, H), (W - .004, D / 2, .004), (0, -D / 4, .004), (-2.75, 0, 0)),
         ('flap_left', (-W / 2, 0, H), (W / 2 * .92, D - .004, .004), (W / 4 * .92, 0, .006), (0, 2.75, 0)),
         ('flap_right', (W / 2, 0, H), (W / 2 * .92, D - .004, .004), (-W / 4 * .92, 0, .008), (0, -2.75, 0))]
    for i, (nm, hinge, size, off, opened) in enumerate(F):
        p = bpy.data.objects.new(nm, None); link(p, rt); p.location = hinge
        f = box(nm + '_m', size, off, cb, p); uv_box(f, .6)
        clip(p, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.15 * i, (0, 0, 0)), (.6 + .15 * i, opened)])
    rest(1.4)

# ------------------------------------------------------------ waste bin + crumpled paper
def trash_bin(rt):
    K = mat('BinMetal', 0x2b2c2f, .8, .4)
    R0, R1, H = .13, .155, .32
    n = 40
    for i in range(n):
        a = 2 * math.pi * i / n
        tube(f'rod{i}', [Vector((math.cos(a) * R0, math.sin(a) * R0, .012)), Vector((math.cos(a) * R1, math.sin(a) * R1, H))], .0022, K, rt, 6)
    torus('ring_b', R0, .006, (0, 0, .012), K, rt, 64, 10)
    torus('ring_m', (R0 + R1) / 2, .003, (0, 0, H / 2 + .006), K, rt, 64, 8)
    torus('ring_t', R1, .007, (0, 0, H), K, rt, 64, 10)
    cyl('floor', R0, .006, (0, 0, .006), K, rt, 48)
    pp = mat('Paper', 0xf3f1ea, 0, .85)
    random.seed(3)
    for k, (x, y, z) in enumerate([(-.04, .02, .25), (.05, -.01, .27), (0, .05, .31), (.25, -.08, .045), (-.2, -.15, .04)]):
        crumple(f'paper{k}', .045, (x, y, z), pp, rt, k * 3, 3, .32)
    join('papers', [o for o in rt.children if o.name.startswith('paper')], rt)

def crumpled_paper(rt):
    crumple('paper', .045, (0, 0, .04), mat('Paper', 0xf3f1ea, 0, .85), rt, 7, 4, .32)

# ------------------------------------------------------------ bed
def bed(rt):
    Wd = M_walnut(); fab = mat('Linen', 0xffffff, 0, .9, tex='fabric_gray_col.jpg', ntex='fabric_gray_nrm.jpg', nstr=.5)
    duv = mat('Duvet', 0xe9e5dc, 0, .92)
    W, L = 1.5, 2.05
    f = box('frame', (W + .08, L + .06, .22), (0, 0, .2), Wd, rt, bev=.01); uv_box(f, 1.2)
    for x in (-1, 1):
        for y in (-1, 1): box(f'foot{x}{y}', (.06, .06, .1), (x * (W / 2 - .02), y * (L / 2 - .02), .05), Wd, rt, bev=.005)
    hb = box('headboard', (W + .08, .06, .7), (0, L / 2 + .03, .55), Wd, rt, bev=.01); uv_box(hb, 1.2)
    box('headpad', (W - .1, .04, .45), (0, L / 2 - .005, .65), fab, rt, bev=.02, seg=3)
    m = box('mattress', (W, L, .22), (0, 0, .41), mat('Mattress', 0xf4f2ec, 0, .85), rt, bev=.04, seg=3)
    # duvet: subdivided slab draped over the edges, with soft wrinkles
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=40, y_segments=40, size=1)
    from mathutils import noise as nz
    for v in bm.verts:
        x, y = v.co.x * (W / 2 + .14), v.co.y * (L * .36) - L * .13
        over = max(0, abs(x) - W / 2)
        z = .53 + .02 * nz.noise(Vector((x * 3, y * 3, 0))) + .012 * nz.noise(Vector((x * 9, y * 9, 1)))
        if over > 0:
            z -= over * 2.2; x = math.copysign(W / 2 + .03 + over * .15, x)
        if y < -L * .48: z -= (-L * .48 - y) * 2
        v.co = Vector((x, y, z))
    du = from_bm('duvet', bm, duv, rt); solidify(du, .03, -1); shade(du, True, 80)
    fold = box('fold', (W + .1, .22, .05), (0, L * .26, .55), duv, rt, bev=.022, seg=3)
    for s in (-1, 1):
        pw = sphere(f'pillow{s}', .1, (s * .36, L / 2 - .25, .58), fab, rt, 32, 16, (3.2, 1.9, .65))
        uv_box(pw, .5)

ASSETS = {'ka_laptop': laptop, 'ka_monitor': monitor, 'ka_office_chair': office_chair, 'ka_mug': mug, 'ka_wall_clock': wall_clock,
          'ka_alarm_clock': alarm_clock, 'ka_desk': desk, 'ka_bookshelf': bookshelf, 'ka_door': door, 'ka_cardboard_box': cardboard_box,
          'ka_trash_bin': trash_bin, 'ka_crumpled_paper': crumpled_paper, 'ka_bed': bed}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
