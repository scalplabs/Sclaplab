"""Batch 2: money / economy props.  run: python3 a_money.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, noise
from PIL import Image, ImageDraw, ImageFont

TEAL, MAG = 0x15aba4, 0xdb078f
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

def M_gold(): return mat('Gold', 0xe0b04a, 1, .22, rtex='rough_metal.jpg')
def M_glass(): return mat('Glass', 0xf4f8f8, 0, .03, transm=1.0, ior=1.5)

# ------------------------------------------------------------ generated label textures (generic, no real currency or brand)
def make_bill_tex():
    p = os.path.join(TEX, 'bill_col.jpg')
    W, H = 1024, 480
    im = Image.new('RGB', (W, H), (206, 222, 196)); d = ImageDraw.Draw(im)
    for i in range(0, W, 6): d.line([(i, 0), (i - 200, H)], fill=(196, 214, 186))
    d.rectangle([16, 16, W - 16, H - 16], outline=(60, 96, 70), width=8)
    d.rectangle([34, 34, W - 34, H - 34], outline=(90, 126, 96), width=3)
    for k in range(18):
        d.ellipse([W * .62 - k * 9, H * .5 - 150 + k * 4, W * .62 + 180 - k * 3, H * .5 + 150 - k * 4], outline=(150, 176, 150), width=2)
    d.ellipse([W * .66, H * .2, W * .86, H * .8], fill=(186, 204, 176), outline=(60, 96, 70), width=5)
    f = ImageFont.truetype(SERIF, 110); f2 = ImageFont.truetype(SERIF, 54)
    d.text((70, 50), '100', font=f, fill=(48, 84, 60)); d.text((70, H - 170), '100', font=f, fill=(48, 84, 60))
    d.text((330, 200), 'KURO BANK', font=f2, fill=(60, 96, 70))
    im.save(p, quality=90)

def make_ticket_tex():
    p = os.path.join(TEX, 'ticket_col.jpg')
    W, H = 1024, 420
    im = Image.new('RGB', (W, H), (238, 226, 196)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 70], fill=(150, 28, 38)); d.rectangle([0, H - 70, W, H], fill=(150, 28, 38))
    for y in range(80, H - 80, 22): d.ellipse([760, y, 770, y + 10], fill=(170, 150, 120))
    f = ImageFont.truetype(SERIF, 96); f2 = ImageFont.truetype(SERIF, 40)
    d.text((60, 120), 'ADMIT ONE', font=f, fill=(150, 28, 38))
    d.text((60, 250), 'ROW F   SEAT 12', font=f2, fill=(80, 50, 40))
    d.text((800, 150), 'No.', font=f2, fill=(80, 50, 40)); d.text((800, 210), '0427', font=f2, fill=(150, 28, 38))
    im.save(p, quality=90)

# ------------------------------------------------------------ coins
def coin_obj(name, parent, R=.0135, T=.0022, m=None):
    prof = [(0, 0), (R * .80, 0), (R * .82, -.0002 + .0002), (R * .93, .0001), (R, .0003), (R, T - .0003), (R * .93, T - .0001), (R * .82, T), (R * .80, T - .0002 + .0002), (0, T - .0002)]
    # reorder so the profile goes bottom -> top along the outside
    prof = [(0, .0002), (R * .80, .0002), (R * .86, 0), (R * .95, 0), (R, .0004), (R, T - .0004), (R * .95, T), (R * .86, T), (R * .80, T - .0002), (0, T - .0002)]
    o = lathe(name, prof, m=m or M_gold(), parent=parent, n=120, angle=30)
    # reeded edge: push alternate edge verts in
    for v in o.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r > R * .995 and .0003 < v.co.z < T - .0003:
            a = math.atan2(v.co.y, v.co.x); k = round(a / (2 * math.pi) * 120)
            if k % 2: v.co.x *= .985; v.co.y *= .985
    # embossed star on both faces
    star = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; rr = R * (.55 if i % 2 == 0 else .23)
        star.append((rr * math.cos(a), rr * math.sin(a)))
    for side, z0, h in (('t', T - .0002, .00035), ('b', .0002, -.00035)):
        n = len(star); verts = [(0, 0, z0 + h)] + [(x, y, z0 + h) for x, y in star] + [(x, y, z0 - (.0001 if h > 0 else -.0001)) for x, y in star]
        faces = []
        for i in range(n):
            j = (i + 1) % n
            faces.append((0, 1 + i, 1 + j) if h > 0 else (0, 1 + j, 1 + i))
            q = (1 + i, 1 + n + i, 1 + n + j, 1 + j)
            faces.append(q if h > 0 else tuple(reversed(q)))
        s_ = mesh_obj(name + '_star' + side, verts, faces, mat('GoldMatte', 0xb8872e, 1, .55), parent)
        s_.location = o.location
    return o

def coin(rt):
    c = coin_obj('coin_body', rt)
    stars = [o for o in rt.children if o.name.startswith('coin_body_star')]
    g = join('coin', [c] + stars, rt)
    set_origin(g, .0011)
    clip(g, 'flip', 'location', [(0, (0, 0, .0011)), (.45, (0, 0, .22)), (.9, (0, 0, .0011))])
    clip(g, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (.9, (6 * math.pi, 0, 0))], linear=True)

def coin_stacks(rt):
    random.seed(3)
    c = coin_obj('c0', rt)
    stars = [o for o in rt.children if o.name.startswith('c0_star')]
    base = join('coin_src', [c] + stars, rt)
    T = .0022
    stacks = [(0, 0, 14), (.030, .008, 9), (-.028, .012, 6), (.012, -.03, 11), (-.018, -.026, 3)]
    k = 0
    for (x, y, n) in stacks:
        for i in range(n):
            dup(base, f'coin{k}', (x + random.uniform(-.0012, .0012), y + random.uniform(-.0012, .0012), i * T), (random.uniform(-.02, .02), random.uniform(-.02, .02), random.uniform(0, 6.28))); k += 1
    for j in range(5):
        a = random.uniform(0, 6.28); r = random.uniform(.05, .075)
        dup(base, f'loose{j}', (math.cos(a) * r, math.sin(a) * r, .0002), (0, random.uniform(-.05, .05), random.uniform(0, 6.28))); k += 1
    # one coin leaning on the tall stack
    dup(base, 'lean', (.019, -.004, .004), (0, -1.1, .3))
    bpy.data.objects.remove(base)

# ------------------------------------------------------------ piggy bank
def piggy_bank(rt):
    pink = mat('PigCeramic', 0xf0a0b2, 0, .14, coat=1.0)
    dark = mat('PigDark', 0x2a1416, 0, .3)
    body = sphere('body', .10, (0, 0, .115), pink, rt, 64, 32, (1, 1.28, .96))
    sn = lathe('snout', [(0, -.001), (.036, -.001), (.040, .006), (.040, .026), (.037, .030), (0, .030)], m=pink, parent=rt, n=48)
    sn.rotation_euler = (math.pi / 2, 0, 0); sn.location = (0, -.112, .118)
    for s in (-1, 1):
        sphere(f'nostril{s}', .0075, (s * .013, -.1425, .118), dark, rt, 20, 10, (1, .35, 1.25))
        sphere(f'eye{s}', .0085, (s * .045, -.095, .165), mat('PigEye', 0x111111, 0, .08, coat=1), rt, 20, 12)
        ear = lathe(f'ear{s}', [(.028, 0), (.026, .008), (.012, .03), (0, .042)], m=pink, parent=rt, n=24)
        ear.scale = (1, .45, 1); ear.location = (s * .052, -.05, .195); ear.rotation_euler = (-.5, s * -.35, s * -.25)
        for fz in (-1, 1):
            lg = lathe(f'leg{s}{fz}', [(0, 0), (.023, 0), (.025, .004), (.024, .045), (0, .05)], m=pink, parent=rt, n=32)
            lg.location = (s * .055, fz * .075, 0)
            sphere(f'hoof{s}{fz}', .0235, (s * .055, fz * .075, .006), dark, rt, 24, 12, (1, 1, .28))
    pts = [Vector((0, .125, .125))] + [Vector((.018 * math.cos(t * 9), .135 + .02 * t, .135 + .018 * math.sin(t * 9))) for t in [i / 16 for i in range(1, 17)]]
    tube('tail', pts, .004, pink, rt, 10)
    box('slot', (.045, .006, .02), (0, .01, .208), dark, rt, bev=.002)
    # coin half inserted (separate, for a 'drop' clip)
    c = coin_obj('cn', rt, R=.015, T=.0024)
    stars = [o for o in rt.children if o.name.startswith('cn_star')]
    cg = join('coin', [c] + stars, rt); set_origin(cg, co=(0, 0, .0012))
    cg.rotation_euler = (0, math.pi / 2, 0); cg.location = (0, .01, .232)
    clip(cg, 'drop', 'location', [(0, (0, .01, .30)), (.5, (0, .01, .232)), (.8, (0, .01, .19))])
    rest(.5)
    clip(body, 'drop', 'scale', [(0, (1, 1.28, .96)), (.8, (1, 1.28, .96)), (.9, (1.03, 1.3, .92)), (1.1, (1, 1.28, .96))])

# ------------------------------------------------------------ cookie jar (Worchel's scarcity experiment: 10 vs 2 cookies)
def cookie(name, parent, loc, rot, seed):
    dough = mat('Cookie', 0xc58a48, 0, .82); choc = mat('Choc', 0x3b2215, 0, .5)
    o = lathe(name, [(0, 0), (.030, 0), (.034, .002), (.0355, .005), (.033, .0085), (.026, .0105), (0, .011)], m=dough, parent=parent, n=40, angle=60)
    for v in o.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        nz = noise.noise(Vector((v.co.x * 60 + seed, v.co.y * 60, v.co.z * 60)))
        if r > .001:
            k = 1 + .05 * nz
            v.co.x *= k; v.co.y *= k
        v.co.z += .0012 * nz
    random.seed(seed)
    parts = [o]
    for i in range(7):
        a = random.uniform(0, 6.28); r = random.uniform(0, .026)
        z = .0105 if r < .022 else .008
        ch = lathe(f'{name}_chip{i}', [(0, 0), (.0035, 0), (.0025, .003), (0, .0045)], (math.cos(a) * r, math.sin(a) * r, z - .001), choc, parent, 12)
        parts.append(ch)
    c = join(name, parts, parent)
    c.location = loc; c.rotation_euler = rot
    return c

def jar(rt, n_cookies):
    G = M_glass()
    lathe('jar', [(.060, 0), (.068, .004), (.070, .012), (.070, .150), (.064, .168), (.054, .178), (.054, .190), (.057, .192), (.057, .196), (0.0538, .197)], m=G, parent=rt, n=72, angle=50, close_top=False)
    lathe('jar_floor', [(0, .004), (.066, .004), (.066, .006), (0, .006)], m=G, parent=rt, n=48)
    lid = lathe('lid', [(0, .196), (.060, .196), (.061, .200), (.058, .206), (.040, .210), (.010, .212), (.016, .218), (.017, .228), (.010, .234), (0, .235)], m=mat('LidGlass', 0xe8f0ee, 0, .05, transm=.9, ior=1.5), parent=rt, n=64)
    set_origin(lid, co=(.058, 0, .200))
    clip(lid, 'open', 'location', [(0, (.058, 0, .200)), (.6, (.058, 0, .26)), (1.0, (.10, 0, .24))])
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, .25, 0)), (1.0, (0, .9, 0))])
    random.seed(n_cookies)
    pos = [(0, 0, .007, 0), (-.024, .012, .019, .4), (.026, .008, .02, -.35), (.004, -.03, .03, .5), (-.02, -.016, .04, -.4), (.02, .024, .045, .45),
           (-.006, .022, .06, -.5), (.024, -.016, .062, .3), (-.026, -.004, .075, .5), (.004, .006, .088, -.25)]
    if n_cookies == 2:
        pos = [(-.01, .006, .0075, .05), (.02, -.012, .014, -.45)]
    for i, (x, y, z, t) in enumerate(pos[:n_cookies]):
        cookie(f'cookie{i}', rt, (x, y, z), (t, random.uniform(-.2, .2) + t * .3, random.uniform(0, 6.28)), i + 10)

def cookie_jar_full(rt): jar(rt, 10)
def cookie_jar_two(rt): jar(rt, 2)

# ------------------------------------------------------------ banknote bundles
def money_bills(rt):
    make_bill_tex()
    bm_ = mat('Banknote', 0xffffff, 0, .7, tex='bill_col.jpg')
    edge = mat('BillEdge', 0xc6d9bc, 0, .8)
    band = mat('Band', 0xd9c79a, 0, .75)
    Wb, Db, Tb = .156, .072, .011
    def bundle(name, loc, rz):
        g = bpy.data.objects.new(name, None); link(g, rt); g.location = loc; g.rotation_euler = (0, 0, rz)
        b = box(name + '_b', (Wb, Db, Tb), (0, 0, Tb / 2), edge, g, bev=.0015)
        # top / bottom faces with the note texture
        for z, nm in ((Tb + .0002, 't'), (-.0002, 'b')):
            pl = mesh_obj(name + '_' + nm, [(-Wb / 2 + .001, -Db / 2 + .001, z), (Wb / 2 - .001, -Db / 2 + .001, z), (Wb / 2 - .001, Db / 2 - .001, z), (-Wb / 2 + .001, Db / 2 - .001, z)],
                          [(0, 1, 2, 3) if nm == 't' else (3, 2, 1, 0)], bm_, g)
            uv_plane(pl, 'z')
        box(name + '_band', (.028, Db + .003, Tb + .003), (0, 0, Tb / 2), band, g, bev=.0008)
    random.seed(8)
    lay = [(0, 0, 0, .05), (.005, .078, 0, -.04), (-.004, .034, .011, .6), (.09, .03, 0, 1.4), (.07, .02, .011, 1.35), (-.02, .05, .022, .2)]
    for i, (x, y, z, r) in enumerate(lay): bundle(f'bundle{i}', (x, y, z), r)
    # a few loose notes, slightly curled
    for j in range(3):
        nv, nf = [], []
        for i in range(21):
            u = i / 20; x = -Wb / 2 + u * Wb; z = .003 * math.sin(u * math.pi) + .002 * j
            nv += [(x, -Db / 2, z), (x, Db / 2, z)]
        for i in range(20): nf.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        nt = mesh_obj(f'note{j}', nv, nf, mat('BanknoteDS', 0xffffff, 0, .7, tex='bill_col.jpg', double=True), rt, smooth=True)
        uv_plane(nt, 'z'); nt.location = (-.12 + j * .02, -.06 - j * .01, 0); nt.rotation_euler = (0, 0, -.5 + j * .35)

# ------------------------------------------------------------ safe with an opening door
def safe(rt):
    P = mat('SafePaint', 0xffffff, .2, .45, tex='paint_green_col.jpg', rtex='paint_green_rgh.jpg')
    S = mat('Steel', 0xb8bcc2, 1, .25); B = mat('Brass', 0xc9a25a, 1, .28); BL = mat('SafeInside', 0x1c1d1f, 0, .7)
    W, D, H = .50, .48, .62
    # shell: 5 walls (front open)
    t = .04
    for nm, sz, loc in [('back', (W, t, H - .06), (0, D / 2 - t / 2, .06 + (H - .06) / 2)), ('left', (t, D, H - .06), (-W / 2 + t / 2, 0, .06 + (H - .06) / 2)),
                        ('right', (t, D, H - .06), (W / 2 - t / 2, 0, .06 + (H - .06) / 2)), ('top', (W, D, t), (0, 0, H - t / 2)), ('bottom', (W, D, t), (0, 0, .06 + t / 2))]:
        o = box(nm, sz, loc, P, rt, bev=.008); uv_box(o, .8)
    box('inner', (W - 2 * t - .002, .002, H - .06 - 2 * t), (0, D / 2 - t - .001, .06 + (H - .06) / 2), BL, rt)
    box('shelf', (W - 2 * t, D - t - .02, .012), (0, .01, .34), BL, rt)
    for fx in (-1, 1):
        for fy in (-1, 1):
            cyl(f'foot{fx}{fy}', .03, .06, (fx * (W / 2 - .05), fy * (D / 2 - .05), 0), S, rt, 24)
    # gold bars on the bottom
    for i in range(3):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=Vector((.11, .05, .03)), verts=bm.verts)
        for v in bm.verts:
            if v.co.z > 0: v.co.x *= .82; v.co.y *= .72
        gb = from_bm(f'goldbar{i}', bm, mat('Gold', 0xe0b04a, 1, .22, rtex='rough_metal.jpg'), rt)
        gb.location = (-.1 + i * .1 if i < 2 else -.05, .02, .115 if i < 2 else .145); bevel(gb, .002)
    # door (pivot on the left hinge)
    door = bpy.data.objects.new('door', None); link(door, rt); door.location = (-W / 2 + .005, -D / 2, 0)
    dp = box('door_plate', (W - .01, .05, H - .07), (W / 2 - .005, -.025, .065 + (H - .07) / 2), P, door, bev=.01); uv_box(dp, .8)
    box('door_panel', (W - .12, .006, H - .18), (W / 2 - .005, -.051, .065 + (H - .07) / 2), P, door, bev=.006)
    dc = Vector((W / 2 - .005, -.055, .40))
    dl = lathe('dial', [(0, 0), (.050, 0), (.052, .004), (.050, .016), (.038, .020), (.020, .024), (0, .026)], m=S, parent=door, n=64)
    dl.rotation_euler = (math.pi / 2, 0, 0); dl.location = dc
    for k in range(40):
        a = 2 * math.pi * k / 40
        L = .008 if k % 5 else .013
        box(f'tick{k}', (L, .0016, .002), (math.cos(a) * (.047 - L / 2), math.sin(a) * (.047 - L / 2), .0175), mat('Tick', 0xf0f0f0, 0, .4), dl, rot=(0, 0, a))
    clip(dl, 'dial', 'rotation_euler', [(0, (math.pi / 2, 0, 0)), (1.2, (math.pi / 2, 2.4, 0)), (2.2, (math.pi / 2, -1.1, 0)), (3.0, (math.pi / 2, .6, 0))])
    hb = Vector((W / 2 - .005, -.055, .24))
    cyl('hub', .022, .03, hb + Vector((0, 0, 0)), S, door, 32, rot=(math.pi / 2, 0, 0))
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        e = hb + Vector((math.cos(a) * .075, -.03, math.sin(a) * .075))
        tube(f'spoke{k}', [hb + Vector((0, -.02, 0)), e], .007, S, door, 12)
        sphere(f'knob{k}', .014, e, B, door, 24, 12)
    for z in (.15, .52):
        cyl(f'hinge{z}', .014, .08, (-W / 2 + .002, -D / 2 - .004, z - .04), S, rt, 24)
    box('plate', (.12, .004, .035), (0, -D / 2 - .052, .56), B, door, bev=.001)
    # the door group origin is at the hinge; move children so door local frame starts at the hinge
    for c in door.children: c.location.x -= 0
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.6, (0, 0, -1.9))])

# ------------------------------------------------------------ charts
def ribbon_outline(pts, w):
    """polyline in 2D -> closed polygon of width w (miter joins)"""
    P = [Vector((x, y)) for x, y in pts]
    L, R = [], []
    for i in range(len(P)):
        if i == 0: d = (P[1] - P[0]).normalized(); n = Vector((-d.y, d.x)); k = 1
        elif i == len(P) - 1: d = (P[-1] - P[-2]).normalized(); n = Vector((-d.y, d.x)); k = 1
        else:
            d1 = (P[i] - P[i - 1]).normalized(); d2 = (P[i + 1] - P[i]).normalized()
            n1 = Vector((-d1.y, d1.x)); n2 = Vector((-d2.y, d2.x)); n = (n1 + n2).normalized(); k = 1 / max(.3, n.dot(n1))
        L.append(P[i] + n * w / 2 * k); R.append(P[i] - n * w / 2 * k)
    return L, R

def trend_arrow(rt, up=True):
    col = TEAL if up else MAG
    m = mat('ArrowTeal' if up else 'ArrowMagenta', col, 0, .3, coat=.5)
    pts = [(0, .05), (.22, .28), (.36, .18), (.58, .52), (.72, .40), (1.00, .82)] if up else [(0, .82), (.22, .60), (.36, .70), (.58, .34), (.72, .46), (1.00, .06)]
    L, R = ribbon_outline(pts, .08)
    d = (Vector(pts[-1]) - Vector(pts[-2])).normalized(); n = Vector((-d.y, d.x)); tip = Vector(pts[-1]) + d * .16
    poly = [tuple(p) for p in L] + [tuple(L[-1] + n * .06), tuple(tip), tuple(R[-1] - n * .06)] + [tuple(p) for p in reversed(R)]
    a = extrude_shape('arrow', poly, .07, m, rt, bev=.008)
    set_origin(a, co=(0, 0, 0))
    # grow clip: scale X from the left end
    clip(a, 'grow', 'scale', [(0, (.001, 1, 1)), (1.2, (1, 1, 1))]); rest(1.2)

def arrow_up(rt): trend_arrow(rt, True)
def arrow_down(rt): trend_arrow(rt, False)

def bar_chart(rt):
    base = box('base', (1.0, .3, .03), (0, 0, .015), mat('ChartBase', 0x222326, 0, .5), rt, bev=.006)
    hs = [.18, .30, .26, .46, .62, .86]
    cols = [0x3a3c42, 0x3a3c42, 0x3a3c42, 0x3a3c42, 0x3a3c42, TEAL]
    for i, (h, c) in enumerate(zip(hs, cols)):
        x = -.40 + i * .16
        b = box(f'bar{i}', (.11, .11, h), (x, 0, .03 + h / 2), mat('Bar' + hex(c), c, 0, .35, coat=.4), rt, bev=.008)
        set_origin(b, co=(0, 0, -h / 2))
        clip(b, 'grow', 'scale', [(0, (1, 1, .001)), (.15 * i, (1, 1, .001)), (.15 * i + .7, (1, 1, 1)), (2.0, (1, 1, 1))])
    rest(2.0)

# ------------------------------------------------------------ theater tickets
def tickets(rt):
    make_ticket_tex()
    tm = mat('Ticket', 0xffffff, 0, .7, tex='ticket_col.jpg', double=True)
    for i in range(2):
        nv, nf = [], []
        W, D = .15, .062
        for k in range(21):
            u = k / 20; x = -W / 2 + u * W; z = .002 * math.sin(u * math.pi)
            nv += [(x, -D / 2, z), (x, D / 2, z)]
        for k in range(20): nf.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
        t = mesh_obj(f'ticket{i}', nv, nf, tm, rt, smooth=True); uv_plane(t, 'z'); solidify(t, .0004, -1)
        t.location = (i * .03, i * .035, i * .0015); t.rotation_euler = (0, 0, .15 - i * .3)

# ------------------------------------------------------------ theater seats (row of 3, seats fold up)
def theater_seats(rt):
    V = mat('Velvet', 0xffffff, 0, .9, tex='fabric_red_col.jpg', ntex='fabric_red_nrm.jpg', nstr=.6)
    Wd = mat('Walnut', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', rtex='wood_walnut_rgh.jpg', ntex='wood_walnut_nrm.jpg', nstr=.6, coat=.3)
    Ir = mat('CastIron', 0x1e1f22, .6, .5)
    gold = mat('Gold', 0xe0b04a, 1, .22)
    w = .56
    for i in range(4):
        x = -w * 1.5 + i * w
        side = extrude_shape(f'standard{i}', [(-.30, 0), (.30, 0), (.30, .08), (.22, .50), (.24, .62), (-.12, .66), (-.30, .62)], .05, Ir, rt, bev=.006)
        side.rotation_euler = (0, 0, math.pi / 2); side.location = (x, 0, 0)
        ar = box(f'arm{i}', (.07, .52, .045), (x, -.05, .66), Wd, rt, bev=.012); uv_box(ar, .5)
        sphere(f'armcap{i}', .03, (x, -.31, .66), Wd, rt, 24, 12, (1.1, 1, .8))
    for i in range(3):
        x = -w + i * w
        bk = box(f'back{i}', (w - .08, .10, .62), (x, .22, .72), V, rt, bev=.04, seg=4); uv_box(bk, .5)
        bk.rotation_euler = (-.16, 0, 0)
        sh = box(f'backshell{i}', (w - .06, .03, .64), (x, .29, .71), Wd, rt, bev=.01); sh.rotation_euler = (-.16, 0, 0); uv_box(sh, .5)
        box(f'numplate{i}', (.07, .004, .03), (x, .314, 1.0), gold, rt, bev=.001).rotation_euler = (-.16, 0, 0)
        seat = bpy.data.objects.new(f'seat{i}', None); link(seat, rt); seat.location = (x, .14, .40)
        cu = box(f'cushion{i}', (w - .09, .48, .11), (0, -.25, 0), V, seat, bev=.045, seg=4); uv_box(cu, .5)
        box(f'seatpan{i}', (w - .08, .46, .03), (0, -.25, -.065), Wd, seat, bev=.01)
        clip(seat, 'fold', 'rotation_euler', [(0, (0, 0, 0)), (.5, (1.45, 0, 0))])

# ------------------------------------------------------------ paper shopping bag
def shopping_bag(rt):
    kraft = mat('Kraft', 0xb88a58, 0, .85, tex='paper_old_col.jpg', double=True)
    W, D, H = .32, .17, .38
    bm = bmesh.new()
    vs = []
    for z in (0, H):
        for (x, y) in [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]:
            vs.append(bm.verts.new((x, y, z)))
    bm.faces.new([vs[3], vs[2], vs[1], vs[0]])
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vs[i], vs[j], vs[j + 4], vs[i + 4]])
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6], cuts=6, use_grid_fill=True)
    bg = from_bm('bag', bm, kraft, rt); solidify(bg, .0012, -1); uv_box(bg, .5)
    # side gussets fold line (slight inward crease)
    for v in bg.data.vertices:
        if abs(abs(v.co.x) - W / 2) < 1e-4 and abs(v.co.y) < 1e-3 and v.co.z > .02:
            v.co.x *= .97
    # top fold band
    rope = mat('Rope', 0xe8dcc0, 0, .9)
    for s in (-1, 1):
        pts = [Vector((-.06, s * (D / 2 + .002), H - .02))] + [Vector((-.06 * math.cos(t * math.pi), s * (D / 2 + .004), H - .02 + .12 * math.sin(t * math.pi))) for t in [k / 20 for k in range(1, 20)]] + [Vector((.06, s * (D / 2 + .002), H - .02))]
        tube(f'handle{s}', pts, .0035, rope, rt, 10)

ASSETS = {'ka_coin': coin, 'ka_coin_stacks': coin_stacks, 'ka_piggy_bank': piggy_bank, 'ka_cookie_jar_full': cookie_jar_full,
          'ka_cookie_jar_two': cookie_jar_two, 'ka_money_bills': money_bills, 'ka_safe': safe, 'ka_arrow_up': arrow_up,
          'ka_arrow_down': arrow_down, 'ka_bar_chart': bar_chart, 'ka_tickets': tickets, 'ka_theater_seats': theater_seats,
          'ka_shopping_bag': shopping_bag}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
