"""Batch 14: close-up hero props (higher detail, made to fill the frame).  run: python3 a_hero.py [name ...]
Swappable materials: 'Screen' (phone, 0..1 UV), 'PageL'/'PageR' (open book pages, 0..1 UV), 'LetterPaper' (0..1 UV).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from mathutils import noise as nz
import a_light

TEAL, MAG = 0x15aba4, 0xdb078f

def rounded_rect(w, h, r, n=8):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts

def slab(name, w, h, t, r, m, parent, bev=.0, n=8):
    """rounded-rectangle slab lying in xy, thickness t along z (bottom at 0)"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in rounded_rect(w, h, r, n)]
    f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=Vector((0, 0, t)), verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent)
    if bev: bevel(o, bev, 3, 60)
    return o

# ------------------------------------------------------------ smartphone (lying flat, screen up; stand it with rotation)
def smartphone(rt):
    W, H, T = .0715, .1475, .0078
    body = mat('PhoneFrame', 0x3a3d42, 1, .25)
    slab('frame', W, H, T, .011, body, rt, bev=.0012)
    g = slab('glass', W - .0012, H - .0012, .0004, .0105, mat('PhoneGlass', 0x07080a, 0, .05, coat=1), rt); g.location.z = T - .0001
    scr = slab('screen', W - .0045, H - .0045, .0002, .009, None, rt); scr.location.z = T + .0003
    scr.data.materials.append(mat('Screen', 0x101418, 0, .2, emit=0xffffff, emit_s=.0))
    me = scr.data; uvl = me.uv_layers.new()
    for poly in me.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            co = me.vertices[vi].co; uvl.data[li].uv = (co.x / (W - .0045) + .5, co.y / (H - .0045) + .5)
    isl = slab('island', .02, .0055, .0002, .00275, mat('PhoneIsland', 0x000000, 0, .1), rt); isl.location = (0, H / 2 - .011, T + .0006)
    back = slab('back_glass', W - .0012, H - .0012, .0003, .0105, mat('BackGlass', 0x2d4a5a, 0, .25, coat=1), rt); back.location.z = -.0002
    bump = slab('camera_bump', .032, .034, .0012, .007, mat('BackGlass', 0x2d4a5a, 0, .25, coat=1), rt, bev=.0004); bump.location = (-W / 2 + .021, H / 2 - .022, -.0013)
    for k, (dx, dy) in enumerate(((-.007, .008), (-.007, -.008), (.008, 0))):
        x, y = -W / 2 + .021 + dx, H / 2 - .022 + dy
        cyl(f'lens_ring{k}', .0058, .0016, (x, y, -.0029), mat('LensRing', 0x9aa0a6, 1, .2), rt, 32)
        cyl(f'lens{k}', .0042, .0004, (x, y, -.0031), mat('Lens', 0x05060a, .2, .02, coat=1), rt, 32)
        cyl(f'lens_iris{k}', .0016, .0002, (x, y, -.0033), mat('LensIris', 0x203050, .5, .1), rt, 24)
    cyl('flash', .0018, .0004, (-W / 2 + .034, H / 2 - .012, -.0017), mat('Flash', 0xf2e8c8, 0, .3), rt, 16)
    for k, (y, L) in enumerate(((.03, .012), (.012, .012), (.045, .006))):
        box(f'button{k}', (.0012, L, .0035), (-W / 2 - .0004, y, T / 2), body, rt, bev=.0005)
    box('power', (.0012, .018, .0035), (W / 2 + .0004, .025, T / 2), body, rt, bev=.0005)
    box('port', (.009, .0012, .0028), (0, -H / 2 - .0002, T / 2), mat('Port', 0x0a0a0a, 0, .5), rt)
    for k in range(6): cyl(f'grille{k}', .0006, .0014, (.012 + k * .0022, -H / 2 + .0004, T / 2 - .0007), mat('Port', 0x0a0a0a, 0, .5), rt, 8, rot=(math.pi / 2, 0, 0))

# ------------------------------------------------------------ coffee cup with saucer and rising steam
def coffee_cup(rt):
    C = mat('Ceramic', 0xf4f1ea, 0, .18, coat=.6)
    lathe('saucer', [(0, 0), (.05, 0), (.052, .004), (.075, .008), (.078, .014), (.074, .015), (.05, .009), (.032, .0095), (0, .0095)], (0, 0, 0), C, rt, 64)
    cup = lathe('cup', [(0, .01), (.026, .01), (.028, .014), (.031, .02), (.042, .06), (.045, .084), (.0465, .09), (.044, .091), (.0425, .084), (.039, .058), (.028, .02), (0, .018)], (0, 0, 0), C, rt, 64)
    tube('handle', bezier_pts([Vector((.041, 0, .078)), Vector((.075, 0, .085)), Vector((.074, 0, .035)), Vector((.036, 0, .04))], 24), .0045, C, rt, 12)
    lathe('coffee', [(0, .078), (.0405, .078)], (0, 0, 0), mat('Coffee', 0x3a2214, 0, .15, coat=1), rt, 64, close_bot=False)
    crema = lathe('crema', [(0, .0782), (.03, .0782), (.04, .0781)], (0, 0, 0), mat('Crema', 0xb07a48, 0, .4), rt, 48, close_bot=False)
    heart = lathe('latte_heart', [(0, .0784), (.014, .0784)], (0, 0, 0), mat('Foam', 0xf3e6d0, 0, .5), rt, 32, close_bot=False)
    heart.scale = (1.0, .8, 1); heart.location = (0, .002, 0)
    box('spoon_bowl', (.012, .028, .002), (.055, -.03, .016), mat('Spoon', 0xd8dadc, 1, .15), rt, bev=.0009, rot=(0, 0, .6))
    tube('spoon_handle', [Vector((.06, -.018, .016)), Vector((.03, .04, .018))], .0018, mat('Spoon', 0xd8dadc, 1, .15), rt, 8)
    m = a_light.M_card('Steam', 'fog_card.png', 0xffffff, .5)
    rnd = random.Random(3)
    for k in range(4):
        st = bpy.data.objects.new(f'steam{k}', None); link(st, rt); st.location = (rnd.uniform(-.012, .012), rnd.uniform(-.01, .01), .09)
        q = mesh_obj(f'steam_card{k}', [(-.02, 0, 0), (.02, 0, 0), (.03, 0, .12), (-.03, 0, .12)], [(0, 1, 2, 3)], m, st)
        uv_plane(q, 'y'); q.rotation_euler = (0, 0, k * math.pi / 4)
        for v in q.data.vertices: v.co.x += .012 * math.sin(v.co.z * 40 + k)
        o = k * .6
        clip(st, 'rise', 'location', [(0, (st.location.x, st.location.y, .085)), (2.4, (st.location.x + .01, st.location.y, .11))], linear=True)
        clip(st, 'rise', 'scale', [(0, (.6, .6, .4)), (.6, (1, 1, 1)), (2.0, (1.3, 1.3, 1.2)), (2.4, (.6, .6, .4))])

# ------------------------------------------------------------ open book with a turning page (clip 'turn')
def open_book(rt):
    W, H = .15, .22
    cov = mat('BookCloth', 0x6a2a2a, 0, .7, ntex='fabric_red_nrm.jpg', nstr=.6)
    for s in (-1, 1):
        c = box(f'cover{s}', (W + .006, H + .01, .003), (s * (W / 2 + .004), 0, .0015), cov, rt, bev=.001)
        c.rotation_euler = (0, -s * .05, 0)
    cyl('spine', .012, H + .01, (0, -(H + .01) / 2, .004), cov, rt, 24, rot=(-math.pi / 2, 0, 0))
    def page_block(name, s, n=12):
        bm = bmesh.new(); rows = []
        for i in range(n + 1):
            u = i / n; x = s * W * u
            z = .012 + .016 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u * .5) - .004 * u
            rows.append([bm.verts.new((x, y, z)) for y in (-H / 2, H / 2)])
        for i in range(n):
            a, b = rows[i], rows[i + 1]
            f = bm.faces.new([a[0], b[0], b[1], a[1]] if s > 0 else [a[1], b[1], b[0], a[0]])
        o = from_bm(name, bm, None, rt)
        uvl = o.data.uv_layers.new()
        for poly in o.data.polygons:
            for li, vi in zip(poly.loop_indices, poly.vertices):
                co = o.data.vertices[vi].co; uvl.data[li].uv = (abs(co.x) / W if s > 0 else 1 - abs(co.x) / W, co.y / H + .5)
        shade(o, True, 60)
        return o
    PL = mat('PageL', 0xffffff, 0, .85, tex='page_text_col.jpg'); PR = mat('PageR', 0xffffff, 0, .85, tex='page_text_col.jpg')
    l = page_block('page_left', -1); l.data.materials.append(PL)
    r = page_block('page_right', 1); r.data.materials.append(PR)
    edge = mat('PageEdge', 0xf1ead8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.3)
    for s in (-1, 1):
        box(f'block{s}', (W - .01, H - .004, .012), (s * (W / 2 + .002), 0, .007), edge, rt)
    piv = bpy.data.objects.new('turning_page', None); link(piv, rt); piv.location = (0, 0, .03)
    bm = bmesh.new(); rows = []
    for i in range(13):
        u = i / 12; rows.append([bm.verts.new((W * u, y, .012 * math.sin(math.pi * u))) for y in (-H / 2 + .002, H / 2 - .002)])
    for i in range(12): bm.faces.new([rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]])
    tp = from_bm('page_sheet', bm, mat('PageTurn', 0xffffff, 0, .85, tex='page_text_col.jpg', double=True), piv)
    uvl = tp.data.uv_layers.new()
    for poly in tp.data.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            co = tp.data.vertices[vi].co; uvl.data[li].uv = (co.x / W, co.y / H + .5)
    shade(tp, True, 60)
    clip(piv, 'turn', 'rotation_euler', [(0, (0, -.05, 0)), (.8, (0, -1.6, 0)), (1.6, (0, -3.09, 0)), (2.0, (0, -3.09, 0))])
    rib = tube('ribbon', [Vector((.02, H / 2 - .01, .03)), Vector((.03, H / 2 + .02, .01)), Vector((.035, H / 2 + .06, .0))], .002, mat('Ribbon', 0xc8a040, 0, .5), rt, 6)
    rib.scale = (1, 1, .4)

# ------------------------------------------------------------ hourglass (clip 'flow', 6 s)
def hourglass(rt):
    W = mat('HourglassWood', 0xffffff, 0, .5, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', nstr=.5)
    for z in (0, .27):
        cyl(f'plate{z}', .075, .025, (0, 0, z), W, rt, 6, bev=.003)
    for k in range(3):
        a = k * 2 * math.pi / 3 + math.pi / 6
        lathe(f'post{k}', [(0, 0), (.009, 0), (.012, .04), (.008, .09), (.011, .13), (.008, .17), (.012, .21), (.009, .245), (0, .245)], (math.cos(a) * .06, math.sin(a) * .06, .025), W, rt, 16)
    prof = [(.005, 0), (.045, .01), (.05, .04), (.042, .08), (.012, .115), (.004, .1225), (.012, .13), (.042, .165), (.05, .205), (.045, .235), (.005, .245)]
    lathe('glass', prof, (0, 0, .025), mat('HourGlass', 0xf4f8f8, 0, .02, transm=1.0, ior=1.5, double=True), rt, 48, close_top=False, close_bot=False)
    S = mat('Sand', 0xd9b27a, 0, .9)
    top = bpy.data.objects.new('sand_top', None); link(top, rt); top.location = (0, 0, .025 + .125)
    lathe('sand_top_mesh', [(0, 0), (.01, .004), (.038, .04), (.04, .06), (0, .06)], (0, 0, 0), S, top, 32)
    bot = bpy.data.objects.new('sand_bottom', None); link(bot, rt); bot.location = (0, 0, .025 + .004)
    lathe('sand_bottom_mesh', [(0, 0), (.046, 0), (.046, .01), (.03, .03), (0, .045)], (0, 0, 0), S, bot, 32)
    stream = cyl('stream', .0012, .11, (0, 0, .025 + .015), S, rt, 8)
    clip(top, 'flow', 'scale', [(0, (1, 1, 1)), (6, (.15, .15, .05))], linear=True)
    clip(bot, 'flow', 'scale', [(0, (.4, .4, .15)), (6, (1, 1, 1))], linear=True)
    clip(stream, 'flow', 'scale', [(0, (1, 1, 1)), (5.8, (1, 1, 1)), (6, (1, 1, 0))])

# ------------------------------------------------------------ wristwatch (clip 'tick')
def wristwatch(rt):
    St = mat('WatchSteel', 0xc8ccd0, 1, .18)
    top = rt; rt = bpy.data.objects.new('watch_head', None); link(rt, top); rt.location = (0, 0, .0605)
    lathe('case', [(0, 0), (.019, 0), (.021, .003), (.021, .008), (.019, .011), (0, .011)], (0, 0, 0), St, rt, 64)
    lathe('bezel', [(.0165, .011), (.0195, .011), (.019, .0125), (.0165, .0128)], (0, 0, 0), St, rt, 64)
    cyl('dial', .0165, .0005, (0, 0, .0105), mat('Dial', 0x1d2b3a, .2, .35), rt, 64)
    for k in range(12):
        a = k * math.pi / 6
        box(f'index{k}', (.0012, .0035 if k % 3 else .005, .0004), (math.sin(a) * .0135, math.cos(a) * .0135, .0112), mat('Lume', 0xf2f2ea, .3, .3, emit=0xe8f0d8, emit_s=.3), rt, rot=(0, 0, -a))
    cyl('crystal', .0168, .0008, (0, 0, .0125), mat('Crystal', 0xf4f8f8, 0, .02, transm=1, ior=1.5), rt, 64)
    hands = {}
    for name, L, w in (('hour_hand', .008, .0013), ('minute_hand', .0125, .001), ('second_hand', .0135, .0004)):
        p = bpy.data.objects.new(name, None); link(p, rt); p.location = (0, 0, .0112 + len(hands) * .0003)
        box(name + '_mesh', (w, L, .0002), (0, L / 2 - .0015, 0), mat('Hand' + name[0], 0xff5a3a if name[0] == 's' else 0xf2f2f0, .3, .3), p)
        hands[name] = p
    cyl('hub', .0011, .0008, (0, 0, .0112), St, rt, 16)
    lathe('crown', [(0, 0), (.0022, 0), (.0022, .0035), (0, .0035)], (.021, 0, .0055), St, rt, 16).rotation_euler = (0, math.pi / 2, 0)
    S = mat('Strap', 0x3a2418, 0, .6, ntex='leather_brown_nrm.jpg', nstr=.8)
    # strap: one closed loop under the case (watch displayed standing, as in a shop shot)
    ry, rz, cz, T, Wd = .034, .031, .031, .003, .02
    n = 72; bm = bmesh.new(); rings = []
    for i in range(n):
        th = 2 * math.pi * i / n
        y, z = ry * math.cos(th), max(cz + rz * math.sin(th), .0012)
        ny, nz = math.cos(th) / ry, math.sin(th) / rz; l = math.hypot(ny, nz); ny, nz = ny / l, nz / l
        rings.append([bm.verts.new((x, y - ny * d, z - nz * d)) for x, d in ((-Wd / 2, 0), (Wd / 2, 0), (Wd / 2, T), (-Wd / 2, T))])
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    st = from_bm('strap', bm, S, top); shade(st, True, 40)
    box('buckle', (.024, .012, .0025), (0, .008, .0015), St, top, bev=.0008)
    box('keeper', (.022, .004, .0042), (0, -.01, .0021), S, top, bev=.0008)
    for k in range(4): cyl(f'strap_hole{k}', .0011, .0006, (0, .02 + k * .006, .0011), mat('Hole', 0x120c08, 0, .8), top, 8)
    clip(hands['second_hand'], 'tick', 'rotation_euler', [(k, (0, 0, -k * 2 * math.pi / 60)) for k in range(61)])
    clip(hands['minute_hand'], 'tick', 'rotation_euler', [(0, (0, 0, -1.2)), (60, (0, 0, -1.2 - 2 * math.pi / 60))], linear=True)
    clip(hands['hour_hand'], 'tick', 'rotation_euler', [(0, (0, 0, -2.6)), (60, (0, 0, -2.6 - 2 * math.pi / 720))], linear=True)

# ------------------------------------------------------------ letter + envelope (flap 'open', letter slides out)
def envelope(rt):
    W, H = .22, .11
    P = mat('EnvelopePaper', 0xf3ead6, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.2, double=True)
    box('env_back', (W, H, .001), (0, 0, .0005), P, rt)
    mesh_obj('env_front', [(-W / 2, -H / 2, .0035), (W / 2, -H / 2, .0035), (0, .005, .0035)], [(0, 1, 2)], P, rt)
    for s in (-1, 1): mesh_obj(f'env_side{s}', [(s * W / 2, -H / 2, .003), (s * W / 2, H / 2, .003), (s * .01, 0, .003)], [(0, 1, 2) if s < 0 else (2, 1, 0)], P, rt)
    fl = bpy.data.objects.new('flap', None); link(fl, rt); fl.location = (0, H / 2, .004)
    mesh_obj('flap_mesh', [(-W / 2, 0, 0), (W / 2, 0, 0), (0, -.065, 0)], [(0, 1, 2)], P, fl)
    cyl('wax_seal', .012, .003, (0, H / 2 - .062, .004), mat('WaxRed', 0x8a1a1a, 0, .35, coat=.5), fl, 24)
    lt = bpy.data.objects.new('letter', None); link(lt, rt); lt.location = (0, 0, .002)
    q = mesh_obj('letter_sheet', [(-W / 2 + .008, -H / 2 + .005, 0), (W / 2 - .008, -H / 2 + .005, 0), (W / 2 - .008, H / 2 - .008, 0), (-W / 2 + .008, H / 2 - .008, 0)], [(0, 1, 2, 3)], mat('LetterPaper', 0xffffff, 0, .85, tex='paper_old_col.jpg', double=True), lt)
    uv_plane(q, 'z')
    clip(fl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (-2.9, 0, 0)), (2.0, (-2.9, 0, 0))])
    clip(lt, 'open', 'location', [(0, (0, 0, .002)), (.6, (0, 0, .002)), (1.6, (0, .1, .006)), (2.0, (0, .1, .006))])

# ------------------------------------------------------------ eyeglasses
def eyeglasses(rt):
    F = mat('GlassesFrame', 0x1c1814, .1, .3, coat=.6)
    lens = mat('GlassesLens', 0xf4f8f8, 0, .02, transm=1.0, ior=1.5)
    for s in (-1, 1):
        r = torus(f'rim{s}', .024, .0028, (s * .033, 0, 0), F, rt, 48, 10, rot=(math.pi / 2, 0, 0))
        r.scale = (1.15, 1, .9)
        l = cyl(f'lens{s}', .024, .002, (s * .033, .001, 0), lens, rt, 48, rot=(math.pi / 2, 0, 0)); l.scale = (1.15, .9, 1)
        tube(f'temple{s}', bezier_pts([Vector((s * .061, 0, .006)), Vector((s * .068, .04, .008)), Vector((s * .068, .1, .006)), Vector((s * .062, .135, -.018))], 20), .0022, F, rt, 8)
        box(f'pad{s}', (.004, .008, .012), (s * .01, .006, -.01), mat('NosePad', 0xe8ecec, 0, .3, transm=.5), rt, bev=.002)
    tube('bridge', bezier_pts([Vector((-.006, 0, .008)), Vector((-.003, 0, .013)), Vector((.003, 0, .013)), Vector((.006, 0, .008))], 12), .0025, F, rt, 8)

# ------------------------------------------------------------ headphones
def headphones(rt):
    B = mat('HPBlack', 0x1c1d20, 0, .45); Pd = mat('HPPad', 0x2a2b2e, 0, .9, ntex='leather_black_nrm.jpg', nstr=.8); A = mat('HPMetal', 0xb8bcc2, 1, .25)
    R = .1
    band = [Vector((math.sin(t) * R, 0, .03 + math.cos(t) * R)) for t in [(-1.45 + 2.9 * k / 36) for k in range(37)]]
    tube('headband', band, .011, B, rt, 16).scale = (1, 1.8, 1)
    tube('band_pad', [Vector((p.x * .93, p.y, p.z * .93 + .002)) for p in band[9:28]], .01, Pd, rt, 12).scale = (1, 1.6, 1)
    zc = -.045
    for s in (-1, 1):
        xe = s * math.sin(1.45) * R
        tube(f'slider{s}', [Vector((xe, 0, .04)), Vector((xe, 0, zc + .03))], .0032, A, rt, 8)
        # yoke: half ring around the cup from the slider down both sides
        yk = torus(f'yoke{s}', .056, .004, (s * .093, 0, zc), A, rt, 48, 8, rot=(0, math.pi / 2, 0), arc=math.pi, a0=0)
        cup = lathe(f'cup{s}', [(0, 0), (.038, 0), (.045, .008), (.046, .026), (.04, .034), (0, .034)], (s * .077, 0, zc), B, rt, 48)
        cup.rotation_euler = (0, s * math.pi / 2, 0); cup.scale = (1.25, 1, 1)
        pad = torus(f'pad{s}', .034, .011, (s * .074, 0, zc), Pd, rt, 48, 12, rot=(0, math.pi / 2, 0)); pad.scale = (1, 1, 1.25)
        cyl(f'logo{s}', .014, .001, (s * .1112, 0, zc), mat('HPLogo', TEAL, .5, .3), rt, 32, rot=(0, s * math.pi / 2, 0))

# ------------------------------------------------------------ notebook + pen
def notebook_pen(rt):
    W, H = .15, .21
    slab('cover', W, H, .004, .006, mat('NotebookCover', 0x2b4c6e, 0, .6, ntex='leather_gray_nrm.jpg', nstr=.6), rt)
    p = slab('paper', W - .006, H - .006, .006, .005, mat('NotebookPaperEdge', 0xf2efe6, 0, .9), rt); p.location.z = .004
    top = mesh_obj('page_top', [(-W / 2 + .004, -H / 2 + .003, .0101), (W / 2 - .003, -H / 2 + .003, .0101), (W / 2 - .003, H / 2 - .003, .0101), (-W / 2 + .004, H / 2 - .003, .0101)], [(0, 1, 2, 3)], mat('LinedPage', 0xffffff, 0, .9, tex='page_text_col.jpg'), rt)
    uv_plane(top, 'z')
    for k in range(18): torus(f'ring{k}', .005, .0009, (-W / 2 + .002, -H / 2 + .012 + k * .0108, .006), mat('Wire', 0xb8bcc2, 1, .3), rt, 16, 6, rot=(math.pi / 2, 0, 0))
    pen = bpy.data.objects.new('pen', None); link(pen, rt); pen.location = (.03, -.02, .014); pen.rotation_euler = (0, math.pi / 2, .5)
    lathe('pen_body', [(0, 0), (.0035, .002), (.0045, .02), (.0045, .12), (.004, .135), (0, .137)], (0, 0, 0), mat('PenBody', 0x1d1d22, .2, .25, coat=.8), pen, 24)
    lathe('pen_grip', [(.0046, .02), (.0048, .05), (.0046, .05)], (0, 0, 0), mat('PenGrip', 0x2a2b2e, 0, .7), pen, 24)
    lathe('pen_tip', [(0, -.012), (.001, -.008), (.0035, .002), (0, .002)], (0, 0, 0), mat('PenTip', 0xd8dadc, 1, .2), pen, 16)
    box('pen_clip', (.0016, .0018, .045), (.0048, 0, .1), mat('PenTip', 0xd8dadc, 1, .2), pen, bev=.0005)

ASSETS = {'ka_smartphone_hero': smartphone, 'ka_coffee_cup_hero': coffee_cup, 'ka_open_book': open_book, 'ka_hourglass_hero': hourglass,
          'ka_wristwatch': wristwatch, 'ka_envelope_letter': envelope, 'ka_eyeglasses': eyeglasses, 'ka_headphones': headphones,
          'ka_notebook_pen': notebook_pen}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
