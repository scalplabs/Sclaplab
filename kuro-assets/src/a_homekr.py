"""Batch 20: Korean home life & desk setup (things that make a room look lived in).  run: python3 a_homekr.py [name ...]
Real sizes in meters. Front faces -Y. Moving parts have named pivots and clips (see README)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, noise

TEAL, MAG = 0x15aba4, 0xdb078f
def M_glow(name, col, s=6.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def M_white_plastic(): return mat('WhitePlastic', 0xf3f3f1, 0, .35, coat=.3)
def M_gray_plastic(): return mat('GrayPlastic', 0x8d9298, 0, .45)
def M_dark(): return mat('DarkPlastic', 0x1d1f22, 0, .45)
def M_steel(): return mat('Steel', 0xc8ccd1, 1, .22)
def M_chrome(): return mat('Chrome', 0xe8eaec, 1, .08)
def M_fab(name, col): return mat(name, col, 0, .92, ntex='fabric_gray_nrm.jpg', nstr=.5, double=True)
def M_oak(): return mat('Oak', 0xffffff, 0, .5, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)
def M_walnut(): return mat('Walnut', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', rtex='wood_walnut_rgh.jpg', ntex='wood_walnut_nrm.jpg', nstr=.5)
def M_screen(col=0x111418): return mat('Screen', col, 0, .2, emit=col, emit_s=1.0)

def cloth(name, W, H, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), plane='xz', amp=.01, freq=6.0, seed=0, nx=24, ny=24, droop=0.0, sag=0.0, thick=.002):
    """a soft sheet: grid with noise waves. plane 'xz' hangs (waves along y), 'xy' lies flat (waves along z).
    droop bends the two side edges down (xy), sag dips the middle (xz)."""
    vs, fs = [], []
    off = Vector((seed * 3.1, seed * 1.7, seed * .9))
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx - .5, j / ny - .5
            n = noise.noise(Vector((u * freq, v * freq, 0)) + off)
            n2 = noise.noise(Vector((u * freq * 2.3, v * freq * .5, 1)) + off)
            w = amp * (n + .5 * n2)
            if plane == 'xz':
                vs.append((u * W, w + sag * (1 - 4 * u * u) * (v + .5), (v + .5) * H))
            else:
                e = max(0, abs(u) * 2 - .7) / .3
                vs.append((u * W, v * H, w * (1 - e * .5) - droop * e * e))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = mesh_obj(name, vs, fs, m, parent, smooth=True)
    ob.location = loc; ob.rotation_euler = rot
    uv_plane(ob, 'y' if plane == 'xz' else 'z')
    if thick: solidify(ob, thick, 0)
    subsurf(ob, 1)
    return ob

def pillowish(name, size, loc, m, parent, puff=.35, rot=(0, 0, 0)):
    """box -> subsurf -> squashed so the edges pinch like a cushion"""
    ob = box(name, size, loc, m, parent, rot=rot)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    for v in bm.verts:
        x, y, z = v.co.x / (size[0] / 2), v.co.y / (size[1] / 2), v.co.z / (size[2] / 2)
        k = (1 - min(1, x * x)) * (1 - min(1, y * y))
        v.co.z *= (1 - puff) + puff * k * 1.6
    bm.to_mesh(ob.data); bm.free()
    subsurf(ob, 2); shade(ob)
    return ob

# ------------------------------------------------------------ electric fan
def electric_fan(rt):
    W = M_white_plastic(); T = mat('FanTeal', TEAL, 0, .35, coat=.4); G = mat('CageWire', 0xf0f0ee, .2, .35)
    lathe('base', [(0, 0), (.15, 0), (.155, .006), (.15, .03), (.12, .045), (0, .048)], (0, 0, 0), W, rt, 64)
    for k in range(4):
        cyl(f'btn{k}', .011, .008, (-.045 + k * .03, -.11, .036), T if k == 1 else M_gray_plastic(), rt, 20, rot=(.5, 0, 0))
    cyl('pole_lo', .022, .45, (0, 0, .045), W, rt, 32)
    cyl('pole_hi', .016, .38, (0, 0, .49), M_chrome(), rt, 24)
    cyl('collar', .026, .03, (0, 0, .48), W, rt, 32)
    hd = bpy.data.objects.new('head', None); link(hd, rt); hd.location = (0, 0, .88)
    lathe('motor', [(0, 0), (.06, 0), (.07, .04), (.065, .1), (.04, .14), (0, .15)], (0, .0, 0), W, hd, 48).rotation_euler = (-math.pi / 2, 0, 0)
    box('motor_neck', (.05, .06, .08), (0, .06, -.05), W, hd, bev=.015)
    cyl('osc_knob', .012, .03, (0, .13, .045), M_gray_plastic(), hd, 16)
    # cage: rim band + front/back domes of wire
    R = .2
    lathe('rim', [(R - .004, -.012), (R + .004, -.012), (R + .006, 0), (R + .004, .012), (R - .004, .012)], (0, 0, 0), W, hd, 96, close_top=False, close_bot=False).rotation_euler = (math.pi / 2, 0, 0)
    for side, y0, bulge in (('f', -.012, -.055), ('b', .012, .04)):
        for k in range(32):
            a = k * 2 * math.pi / 32
            pts = []
            for i in range(9):
                t = i / 8; r = R * (1 - t) + .035 * t
                pts.append(Vector((math.cos(a) * r, y0 + bulge * (1 - ((r - .035) / (R - .035)) ** 2), math.sin(a) * r)))
            tube(f'wire_{side}{k}', pts, .0012, G, hd, 5, caps=False)
        for rr in (.08, .14):
            yy = y0 + bulge * (1 - ((rr - .035) / (R - .035)) ** 2)
            torus(f'ring_{side}{rr}', rr, .0014, (0, yy, 0), G, hd, 64, 6, rot=(math.pi / 2, 0, 0))
    cyl('badge', .038, .012, (0, -.065, 0), T, hd, 40, rot=(math.pi / 2, 0, 0))
    text('badge_txt', 'KURO', .016, (0, -.072, -.006), W, hd, .0008)
    # blades on their own spinning pivot
    bl = bpy.data.objects.new('blades', None); link(bl, hd); bl.location = (0, -.015, 0)
    BM = mat('FanBlade', 0xbfe9e6, 0, .15, transm=.6, ior=1.45, coat=.5)
    cyl('hub', .03, .03, (0, .015, 0), W, bl, 32, rot=(math.pi / 2, 0, 0))
    for k in range(5):
        a = k * 2 * math.pi / 5
        b = sphere(f'blade{k}', 1, (math.cos(a) * .1, 0, math.sin(a) * .1), BM, bl, 32, 12, scale=(.085, .005, .055))
        b.rotation_euler = (0, -a, 0); b.rotation_mode = 'YXZ'; b.rotation_euler = (.35, -a, 0)
    clip(bl, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 2 * math.pi, 0))], linear=True)
    clip(hd, 'swing', 'rotation_euler', [(0, (0, 0, -.6)), (4, (0, 0, .6)), (8, (0, 0, -.6))])

# ------------------------------------------------------------ rice cooker
def rice_cooker(rt):
    W = mat('CookerWhite', 0xf5f3ee, 0, .3, coat=.6); D = mat('CookerDark', 0x2b2d31, 0, .3, coat=.6); S = M_steel()
    lathe('body', [(0, 0), (.13, 0), (.14, .01), (.145, .05), (.145, .17), (.138, .2), (.12, .205), (0, .205)], (0, 0, 0), W, rt, 72)
    torus('trim', .14, .004, (0, 0, .2), S, rt, 72, 8)
    # front panel with a screen + buttons
    p = box('panel', (.13, .02, .085), (0, -.13, .11), D, rt, bev=.01, rot=(-.12, 0, 0))
    box('lcd', (.06, .004, .025), (0, -.141, .13), M_screen(0x6fd3c9), rt, rot=(-.12, 0, 0))
    text('lcd_txt', '12:30', .014, (0, -.1445, .124), mat('LcdInk', 0x0b3330, 0, .5), rt, .0004, rot=(math.pi / 2 - .12, 0, 0))
    for k, c in enumerate((0xd93a2e, 0xf5f3ee, 0xf5f3ee)):
        cyl(f'btn{k}', .009, .006, (-.035 + k * .035, -.137, .085), mat(f'CookBtn{k}', c, 0, .35), rt, 20, rot=(math.pi / 2 - .12, 0, 0))
    for s in (-1, 1): box(f'handle{s}', (.02, .06, .015), (s * .15, 0, .17), D, rt, bev=.006)
    # inner pot + rice (seen when the lid opens)
    lathe('pot', [(.11, .2), (.115, .205), (.112, .21), (.105, .205), (.1, .06), (0, .06)], (0, 0, 0), S, rt, 64, close_top=False)
    r = lathe('rice', [(0, .175), (.06, .177), (.1, .172), (.102, .168), (0, .168)], (0, 0, 0), mat('Rice', 0xffffff, 0, .55, tex='rice_col.jpg', ntex='rice_nrm.jpg', nstr=.6), rt, 48)
    uv_box(r, .12)
    # lid on a hinge at the back edge (opens with negative x)
    hg = bpy.data.objects.new('lid', None); link(hg, rt); hg.location = (0, .125, .205)
    lathe('lid_shell', [(0, .045), (.06, .043), (.11, .03), (.135, .012), (.14, 0), (0, 0)], (0, -.125, 0), W, hg, 72)
    lathe('lid_inner', [(0, -.002), (.12, -.002), (.12, .0), (0, 0)], (0, -.125, 0), S, hg, 64)
    cyl('steam_vent', .018, .012, (0, -.07, .04), D, hg, 24, rot=(.25, 0, 0))
    box('lid_latch', (.05, .02, .025), (0, -.265, .01), D, hg, bev=.006)
    clip(hg, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.25, (0, 0, 0)), (.9, (-1.75, 0, 0)), (1.0, (-1.7, 0, 0))])
    # steam cards out of the vent
    m = mat('SteamCard', 0xffffff, 0, 1, emit=0xffffff, emit_s=.6, tex='fog_card.png', tex_alpha=True, double=True)
    for i in range(3):
        q = mesh_obj(f'steam{i}', [(-.04, 0, 0), (.04, 0, 0), (.04, 0, .1), (-.04, 0, .1)], [(0, 1, 2, 3)], m, rt)
        uv_plane(q, 'y'); x = (i - 1) * .015
        q.location = (x, -.06, .26); q.rotation_euler = (0, 0, i * .8)
        clip(q, 'steam', 'location', [(0, (x, -.06, .26)), (3, (x + .01, -.06, .42))], linear=True)
        clip(q, 'steam', 'scale', [(0, (.4, .4, .4)), (1, (1, 1, 1)), (2.6, (1.3, 1.3, 1.3)), (3, (.01, .01, .01))])
    rest(0)

# ------------------------------------------------------------ floor table + cushions (좌식)
def floor_table(rt):
    O = M_oak()
    t = cyl('top', .4, .025, (0, 0, .3), O, rt, 96, bev=.008); uv_box(t, .8)
    lathe('edge_band', [(.398, .296), (.404, .296), (.404, .327), (.398, .327)], (0, 0, 0), mat('Walnut', 0xffffff, 0, .45, tex='wood_walnut_col.jpg'), rt, 96, close_top=False, close_bot=False)
    for s in (-1, 1):
        lg = bpy.data.objects.new(f'leg_{"l" if s < 0 else "r"}', None); link(lg, rt); lg.location = (s * .24, 0, .3)
        box('leg_rail', (.035, .46, .03), (0, 0, -.02), O, lg, bev=.004)
        for y in (-.2, .2): box(f'leg_post{y}', (.035, .035, .27), (0, y, -.15), O, lg, bev=.004)
        box('leg_foot', (.04, .5, .025), (0, 0, -.285), O, lg, bev=.006)
        clip(lg, 'fold', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, s * 1.55, 0))])
    rest(0)

def floor_cushions(rt):
    cols = [(0x2f6f6b, 'CushionTeal'), (0xc9b089, 'CushionBeige'), (0x8a3b46, 'CushionWine')]
    for k, (c, n) in enumerate(cols):
        m = M_fab(n, c)
        pillowish(f'cushion{k}', (.5, .5, .09), ((k - 1) * .58, (k % 2) * .08, .045), m, rt, rot=(0, 0, (k - 1) * .12))
        for sx in (-1, 1):
            for sy in (-1, 1):
                sphere(f'tassel{k}{sx}{sy}', .012, ((k - 1) * .58 + sx * .25 * math.cos((k - 1) * .12) - sy * .25 * math.sin((k - 1) * .12),
                                                     (k % 2) * .08 + sx * .25 * math.sin((k - 1) * .12) + sy * .25 * math.cos((k - 1) * .12), .045), m, rt, 12, 8)
        cyl(f'button{k}', .02, .006, ((k - 1) * .58, (k % 2) * .08, .1), m, rt, 16)

# ------------------------------------------------------------ floor bedding (요 + 이불 + 베개)
def floor_bedding(rt):
    random.seed(4)
    pillowish('yo_mattress', (.95, 2.0, .07), (0, 0, .035), M_fab('YoCream', 0xeee6d6), rt, puff=.2)
    ib = cloth('ibul_blanket', 1.15, 1.45, M_fab('IbulBlue', 0x7fa3c8), rt, (0, .3, .1), plane='xy', amp=.035, freq=3.5, seed=2, nx=30, ny=36, droop=.06, thick=.012)
    ib.rotation_euler = (0, 0, .06)
    # folded-back top edge
    cloth('ibul_fold', 1.1, .3, M_fab('IbulBlue', 0x7fa3c8), rt, (0, -.47, .125), plane='xy', amp=.015, freq=4, seed=5, nx=24, ny=8, droop=.03, thick=.012).rotation_euler = (0, 0, .06)
    pillowish('pillow', (.55, .32, .12), (0, -.78, .13), M_fab('PillowWhite', 0xf6f4ef), rt, puff=.45, rot=(0, 0, -.08))
    # a phone left on the floor + slippers
    box('phone', (.072, .15, .008), (.62, -.6, .004), mat('PhoneBlack', 0x15171a, .3, .2, coat=1), rt, bev=.004)
    box('phone_screen', (.066, .14, .001), (.62, -.6, .0085), M_screen(0x2a3a55), rt)

# ------------------------------------------------------------ drying rack with laundry
def drying_rack(rt):
    A = mat('RackSteel', 0xdfe3e7, .8, .3); C = mat('RackCap', 0x9fb7c9, 0, .4)
    L, H = 1.4, .95
    for s in (-1, 1):
        tube(f'xleg_a{s}', [Vector((s * .69, -.3, 0)), Vector((s * .69, .3, H))], .011, A, rt, 10)
        tube(f'xleg_b{s}', [Vector((s * .69, .3, 0)), Vector((s * .69, -.3, H))], .011, A, rt, 10)
        for y in (-.3, .3): sphere(f'foot{s}{y}', .016, (s * .69, y, .008), C, rt, 12, 8)
        cyl(f'pivot{s}', .016, .03, (s * .705, 0, H / 2), C, rt, 16, rot=(0, math.pi / 2, 0))
    for y in (-.3, .3):
        tube(f'top_rail{y}', [Vector((-.7, y, H)), Vector((.7, y, H))], .011, A, rt, 10)
    for k in range(5):
        y = -.3 + k * .15
        tube(f'rod{k}', [Vector((-.7, y, H + .002)), Vector((.7, y, H + .002))], .006, A, rt, 8)
    # wings
    for s in (-1, 1):
        wg = bpy.data.objects.new(f'wing_{"f" if s < 0 else "b"}', None); link(wg, rt); wg.location = (0, s * .3, H)
        for k in range(4):
            tube(f'wing_rod{k}', [Vector((-.7, s * (.08 + k * .08), -.03 * k)), Vector((.7, s * (.08 + k * .08), -.03 * k))], .005, A, wg, 8)
        for x in (-.7, .7): tube(f'wing_side{x}', [Vector((x, 0, 0)), Vector((x, s * .32, -.09))], .007, A, wg, 8)
        clip(wg, 'fold', 'rotation_euler', [(0, (0, 0, 0)), (.8, (s * -1.4, 0, 0))])
    # laundry: towels and a tee hung over the rods
    cols = [0xf2f0ea, 0x6fb3c9, 0xf0c9c9, 0x2f3a4a, 0xf2f0ea, 0xe8d38a]
    xs = [-.5, -.28, -.05, .2, .42, .58]
    for i, (x, c) in enumerate(zip(xs, cols)):
        y = -.3 + (i % 4) * .15
        h = .32 + (i % 3) * .07; w = .2 + (i % 2) * .08
        m = M_fab(f'Laundry{i}', c)
        cloth(f'laundry{i}_f', w, h, m, rt, (x, y - .006, H - h), plane='xz', amp=.006, freq=5, seed=i, nx=12, ny=16, thick=.003)
        cloth(f'laundry{i}_b', w, h * .8, m, rt, (x, y + .006, H - h * .8), plane='xz', amp=.006, freq=5, seed=i + 9, nx=12, ny=14, thick=.003)
        torus(f'laundry{i}_fold', .007, .004, (x, y, H + .004), m, rt, 12, 6, rot=(0, math.pi / 2, 0)).scale = (w / .022, 1, 1)
    # socks on a pin hanger
    for k in range(3):
        tube(f'sock_hanger_peg{k}', [Vector((.3 + k * .06, -.15, H)), Vector((.3 + k * .06, -.15, H - .04))], .002, A, rt, 6)
        box(f'clothespin{k}', (.008, .012, .03), (.3 + k * .06, -.15, H - .05), mat('PinPink', 0xf29ab8, 0, .4), rt, bev=.002)
        sock = tube(f'sock{k}', [Vector((.3 + k * .06, -.15, H - .06)), Vector((.3 + k * .06, -.15, H - .2)), Vector((.3 + k * .06 + .05, -.15, H - .23))], .018, M_fab(f'Sock{k}', (0x2b2d31, 0xf2f0ea, 0x6fb3c9)[k]), rt, 12)

# ------------------------------------------------------------ shoe rack + sneakers
def sneaker(name, parent, loc, rz, col, sole=0xf2f2f0):
    g = bpy.data.objects.new(name, None); link(g, parent); g.location = loc; g.rotation_euler = (0, 0, rz)
    S = mat(f'Sole{sole:x}', sole, 0, .6); U = mat(f'Upper{col:x}', col, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.3)
    sole_pts = [(-.045, -.13), (-.04, -.145), (0, -.155), (.035, -.145), (.045, -.11), (.042, .05), (.038, .12), (0, .135), (-.035, .12), (-.042, .05)]
    s = extrude_shape(f'{name}_sole', [(x, y) for x, y in sole_pts], .025, S, g); s.rotation_euler = (math.pi / 2, 0, 0); s.location.z = .0125; bevel(s, .006, 3)
    up = sphere(f'{name}_upper', 1, (0, .01, .045), U, g, 32, 16, scale=(.044, .13, .05))
    boolean(up, [box(f'{name}_cut', (.2, .4, .1), (0, 0, -.025))], 'DIFFERENCE')
    box(f'{name}_collar', (.07, .06, .02), (0, .08, .085), U, g, bev=.008)
    sphere(f'{name}_toe', 1, (0, -.1, .035), S, g, 24, 12, scale=(.04, .045, .028))
    for k in range(4): box(f'{name}_lace{k}', (.04, .006, .004), (0, -.04 + k * .025, .09 - k * .002), mat('Lace', 0xffffff, 0, .6), g)
    return g

def shoe_rack(rt):
    O = M_oak(); W = M_white_plastic()
    for z in (0, .25, .5): b = box(f'shelf{z}', (.9, .3, .025), (0, 0, z + .0125), O, rt, bev=.003); uv_box(b, .6)
    for s in (-1, 1): box(f'side{s}', (.025, .3, .55), (s * .45, 0, .275), O, rt, bev=.003)
    sneaker('sneaker_a', rt, (-.28, -.01, .025), .04, 0xf2f2f0)
    sneaker('sneaker_b', rt, (-.16, -.01, .025), -.03, 0xf2f2f0)
    sneaker('sneaker_c', rt, (.12, 0, .275), .02, 0x2f3a4a)
    sneaker('sneaker_d', rt, (.24, .01, .275), -.05, 0x2f3a4a)
    sneaker('sneaker_e', rt, (-.25, 0, .525), .0, TEAL & 0xffffff, 0xf2f2f0)
    sneaker('sneaker_f', rt, (-.13, 0, .525), -.04, TEAL & 0xffffff, 0xf2f2f0)
    # slippers on the floor in front
    for k, x in enumerate((.15, .27)):
        sl = extrude_shape(f'slipper{k}', [(-.045, -.12), (.045, -.12), (.05, .1), (0, .13), (-.05, .1)], .02, mat('SlipperSole', 0x4a4f57, 0, .7), rt)
        sl.rotation_euler = (math.pi / 2, 0, .1 * (k - .5)); sl.location = (x, -.3, .01); bevel(sl, .006, 3)
        st = torus(f'slipper_strap{k}', .05, .014, (x, -.38, .015), mat('SlipperStrap', 0x2f6f6b, 0, .6), rt, 32, 10, rot=(0, math.pi / 2, 0), arc=math.pi)
        st.scale = (1, 1.3, .7)

# ------------------------------------------------------------ wall air conditioner
def aircon(rt):
    W = mat('ACWhite', 0xf6f6f4, 0, .3, coat=.4)
    b = box('body', (.9, .24, .29), (0, 0, .145), W, rt, bev=.04, seg=4)
    box('grille_top', (.8, .16, .004), (0, .01, .292), M_gray_plastic(), rt)
    for k in range(18): box(f'slot{k}', (.004, .14, .006), (-.38 + k * .045, .01, .292), M_dark(), rt)
    box('front_line', (.86, .004, .004), (0, -.121, .16), mat('ACLine', 0xd6d8da, 0, .3), rt)
    box('display', (.08, .004, .025), (.3, -.121, .2), M_dark(), rt, bev=.002)
    text('display_txt', '24', .016, (.3, -.124, .193), M_glow('ACDigits', 0x5fe0ff, 6), rt, .0004)
    sphere('led', .004, (.36, -.121, .2), M_glow('ACLed', 0x6cff9a, 6), rt, 8, 6)
    text('brand', 'KURO', .02, (-.33, -.122, .2), mat('ACBrand', 0xa7acb2, 0, .4), rt, .0004)
    lv = bpy.data.objects.new('louver', None); link(lv, rt); lv.location = (0, -.1, .035)
    box('louver_blade', (.78, .09, .008), (0, -.04, 0), W, lv, bev=.003)
    clip(lv, 'swing', 'rotation_euler', [(0, (-.2, 0, 0)), (2, (-.9, 0, 0)), (4, (-.2, 0, 0))])
    # cool air streaks (soft cards, scale-animated)
    m = mat('AirCard', 0xbfeeff, 0, 1, emit=0xbfeeff, emit_s=.4, tex='beam_grad.png', tex_alpha=True, double=True)
    for i in range(3):
        q = mesh_obj(f'air{i}', [(-.35, 0, 0), (.35, 0, 0), (.35, -.5, -.6), (-.35, -.5, -.6)], [(0, 1, 2, 3)], m, rt)
        q.location = (0, -.12, .02 - i * .01)
        uv_plane(q, 'z')
        clip(q, 'blow', 'scale', [(0, (1, .2, .2)), (1.2, (1, 1, 1)), (2.4, (1, .2, .2))]) if i == 0 else clip(q, 'blow', 'scale', [(0, (1, 1, 1)), (1.2 + i * .2, (1, .3, .3)), (2.4, (1, 1, 1))])
    rest(0)

# ------------------------------------------------------------ water purifier
def water_purifier(rt):
    W = mat('PurifierWhite', 0xf7f7f5, 0, .25, coat=.6); S = M_chrome()
    box('body', (.17, .45, .4), (0, .02, .2), W, rt, bev=.03, seg=4)
    box('front_band', (.172, .02, .4), (0, -.205, .2), mat('PurifierSilver', 0xd5d9dd, .8, .2), rt, bev=.008)
    box('panel', (.13, .03, .07), (0, -.215, .33), M_dark(), rt, bev=.01)
    for k, (c, t) in enumerate(((0x5fb8ff, 'COLD'), (0xfafafa, 'PURE'), (0xff6a3d, 'HOT'))):
        sphere(f'btn{k}', .007, (-.04 + k * .04, -.23, .34), M_glow(f'PurBtn{k}', c, 3), rt, 12, 8)
        text(f'btn_lbl{k}', t, .007, (-.04 + k * .04, -.231, .323), mat('PurLabel', 0xd0d4d8, 0, .5), rt, .0003)
    tube('faucet', [Vector((0, -.215, .28)), Vector((0, -.27, .28)), Vector((0, -.29, .26)), Vector((0, -.29, .24))], .012, S, rt, 16)
    cyl('drip_tray', .06, .01, (0, -.27, .0), S, rt, 40)
    # water stream (scale clip 'pour') + glass
    st = cyl('stream', .004, .2, (0, -.29, .03), mat('WaterStream', 0xe6f4ff, 0, .02, transm=1, ior=1.33), rt, 12)
    st.location.z = .24; st.rotation_euler = (math.pi, 0, 0)
    clip(st, 'pour', 'scale', [(0, (1, 1, 0)), (.3, (1, 1, 1)), (2.5, (1, 1, 1)), (2.8, (1, 1, 0))])
    lathe('glass', [(0, .01), (.03, .01), (.034, .12), (.032, .12), (.028, .014), (0, .014)], (0, -.29, 0), mat('Glass', 0xf2f8fb, 0, .02, transm=1, ior=1.45), rt, 48)
    rest(1.0)

# ------------------------------------------------------------ wall calendar (pages flip)
def wall_calendar(rt):
    P = mat('CalPaper', 0xfbfaf6, 0, .7); R = mat('CalRed', 0xd93a2e, 0, .5); K = mat('CalInk', 0x2b2d31, 0, .5)
    box('backboard', (.32, .006, .46), (0, .006, .23), mat('CalBoard', 0xe8e2d4, 0, .7), rt)
    cyl('nail', .004, .02, (0, .01, .5), M_steel(), rt, 12, rot=(math.pi / 2, 0, 0))
    tube('hang_string', [Vector((-.1, 0, .45)), Vector((0, .005, .5)), Vector((.1, 0, .45))], .0015, K, rt, 6)
    for k in range(16): torus(f'ring{k}', .007, .0012, (-.14 + k * .0187, 0, .45), M_steel(), rt, 16, 6, rot=(0, math.pi / 2, 0))
    months = ['DEC', 'NOV', 'OCT']
    for i, mo in enumerate(months):
        pv = bpy.data.objects.new(f'page_{mo}', None); link(pv, rt); pv.location = (0, -.002 - i * -.001, .445)
        box(f'{mo}_sheet', (.31, .0015, .44), (0, 0, -.22), P, pv)
        text(f'{mo}_title', mo, .04, (-.1, -.002, -.06), R, pv, .0005, align='LEFT')
        text(f'{mo}_year', '2026', .02, (.1, -.002, -.06), K, pv, .0005)
        for r in range(5):
            for c in range(7):
                d = r * 7 + c + 1
                if d > 31: continue
                col = R if c == 0 else K
                text(f'{mo}_d{d}', str(d), .016, (-.12 + c * .04, -.002, -.13 - r * .055), col, pv, .0003)
        if i == 0:
            torus('circle_mark', .016, .0015, (.04, -.003, -.235), mat('MarkerMag', MAG, 0, .5), pv, 32, 6, rot=(math.pi / 2, 0, 0))
            clip(pv, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.0, (-math.pi * .95, 0, 0)), (1.2, (-math.pi * .95, 0, 0))])
    rest(0)

# ------------------------------------------------------------ keyboard + mouse + desk mat
def keyboard_mouse(rt):
    K = mat('KbCase', 0x2b2d31, .3, .35); C = mat('Keycap', 0xe9e6df, 0, .45); A = mat('KeycapTeal', TEAL, 0, .4)
    mt = box('desk_mat', (.9, .4, .003), (0, 0, .0015), mat('DeskMat', 0x30353b, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.3), rt, bev=.0015)
    g = bpy.data.objects.new('keyboard', None); link(g, rt); g.location = (-.08, .0, .003); g.rotation_euler = (.06, 0, 0)
    box('case', (.36, .125, .022), (0, 0, .011), K, g, bev=.004)
    rows = [14, 14, 13, 12, 11]
    u = .0185
    for r, n in enumerate(rows):
        y = .045 - r * u
        x0 = -.165 + r * .004
        x = x0
        for c in range(n):
            w = u * (1.6 if (c == n - 1 and r > 0) else 1) if r < 4 else (u * 5.8 if c == 4 else u)
            if r == 4 and c > 7: break
            mcap = A if (r == 0 and c == 0) or (r == 3 and c == n - 1) else C
            box(f'key{r}_{c}', (w - .0025, u - .0025, .009), (x + w / 2, y, .026), mcap, g, bev=.0018)
            x += w
    box('led_strip', (.34, .002, .002), (0, -.0625, .006), M_glow('KbGlow', TEAL, 4), g)
    # mouse
    ms = bpy.data.objects.new('mouse', None); link(ms, rt); ms.location = (.3, -.02, .003)
    sh = sphere('mouse_shell', 1, (0, 0, 0), K, ms, 40, 20, scale=(.033, .062, .02))
    boolean(sh, [box('mouse_cut', (.1, .2, .05), (0, 0, -.025))], 'DIFFERENCE')
    box('mouse_split', (.001, .05, .02), (0, -.03, .01), M_dark(), ms)
    cyl('wheel', .006, .006, (-.003, -.03, .018), M_gray_plastic(), ms, 16, rot=(0, math.pi / 2, 0))
    box('mouse_glow', (.05, .002, .002), (0, .055, .004), M_glow('KbGlow', TEAL, 4), ms)
    tube('kb_cable', [Vector((-.08, .07, .015)), Vector((-.08, .15, .004)), Vector((-.2, .19, .004)), Vector((-.4, .2, .004))], .0025, M_dark(), rt, 6)
    clip(ms, 'move', 'location', [(0, (.3, -.02, .003)), (1, (.33, .01, .003)), (2, (.28, .03, .003)), (3, (.3, -.02, .003))])

# ------------------------------------------------------------ architect desk lamp (jointed)
def desk_lamp(rt):
    B = mat('LampBlack', 0x1d1f22, .2, .35); C = M_chrome()
    cyl('base', .08, .02, (0, 0, 0), B, rt, 48, bev=.004)
    cyl('base_joint', .015, .03, (0, 0, .02), C, rt, 20)
    j1 = bpy.data.objects.new('arm_lower', None); link(j1, rt); j1.location = (0, 0, .05); j1.rotation_euler = (-.35, 0, 0)
    for s in (-1, 1): cyl(f'rod1{s}', .005, .3, (s * .012, 0, 0), C, j1, 12)
    tube('spring1', [Vector((0, .02, .03)), Vector((0, .02, .2))], .004, mat('Spring', 0x9aa0a6, 1, .3), j1, 8)
    j2 = bpy.data.objects.new('arm_upper', None); link(j2, j1); j2.location = (0, 0, .3); j2.rotation_euler = (1.2, 0, 0)
    cyl('elbow', .012, .035, (-.0175, 0, 0), C, j2, 20, rot=(0, math.pi / 2, 0))
    for s in (-1, 1): cyl(f'rod2{s}', .005, .28, (s * .012, 0, 0), C, j2, 12)
    hd = bpy.data.objects.new('lamp_head', None); link(hd, j2); hd.location = (0, 0, .28); hd.rotation_euler = (1.2, 0, 0)
    lathe('shade', [(.012, 0), (.03, .01), (.055, .06), (.075, .12), (.073, .122), (.052, .062), (.028, .013), (0, .012)], (0, 0, 0), B, hd, 48, close_top=False)
    lathe('shade_inner', [(.011, .015), (.05, .065), (.07, .118)], (0, 0, 0), mat('ShadeInner', 0xf2efe6, 0, .5), hd, 48, close_top=False, close_bot=False)
    sphere('bulb', .025, (0, 0, .06), M_glow('LampBulb', 0xfff1d6, 18), hd, 24, 12)
    clip(j1, 'nod', 'rotation_euler', [(0, (-.35, 0, 0)), (1.5, (-.15, 0, 0)), (3, (-.35, 0, 0))])
    clip(hd, 'nod', 'rotation_euler', [(0, (1.2, 0, 0)), (1.5, (1.6, 0, 0)), (3, (1.2, 0, 0))])

# ------------------------------------------------------------ smart speaker
def smart_speaker(rt):
    F = M_fab('SpeakerFabric', 0x4a4f57)
    c = cyl('body', .05, .16, (0, 0, 0), F, rt, 64, bev=.008); uv_cyl(c, .2)
    cyl('top', .049, .006, (0, 0, .16), M_dark(), rt, 64)
    ring = torus('light_ring', .042, .003, (0, 0, .1665), M_glow('RingGlow', TEAL, 10), rt, 64, 8)
    for k in range(4): cyl(f'top_btn{k}', .005, .002, (math.cos(k * math.pi / 2) * .02, math.sin(k * math.pi / 2) * .02, .166), M_gray_plastic(), rt, 12)
    clip(ring, 'listen', 'scale', [(0, (1, 1, 1)), (.4, (1.06, 1.06, 1.3)), (.8, (1, 1, 1)), (1.2, (1.06, 1.06, 1.3)), (1.6, (1, 1, 1))])
    clip(ring, 'listen', 'rotation_euler', [(0, (0, 0, 0)), (1.6, (0, 0, math.pi))], linear=True)

# ------------------------------------------------------------ recycling bins (분리수거)
def recycle_bins(rt):
    specs = [('PLASTIC', 0x3d7fd6, '플'), ('CAN', 0xe0a526, '캔'), ('PAPER', 0x3aa56b, '종이'), ('GENERAL', 0x6f757b, '일반')]
    for k, (lbl, col, _) in enumerate(specs):
        x = (k - 1.5) * .36
        M = mat(f'Bin{lbl}', col, 0, .4, coat=.3)
        lathe(f'bin{k}', [(0, 0), (.13, 0), (.15, .5), (.155, .52), (.148, .52), (.128, .02), (0, .02)], (x, 0, 0), M, rt, 4, smooth=False).rotation_euler = (0, 0, math.pi / 4)
        lid = bpy.data.objects.new(f'lid{k}', None); link(lid, rt); lid.location = (x, .11, .52)
        box(f'lid{k}_top', (.23, .23, .025), (0, -.11, .0125), M, lid, bev=.008)
        box(f'lid{k}_slot', (.12, .03, .004), (0, -.15, .025), M_dark(), lid)
        clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (-1.2, 0, 0)), (1.5, (-1.2, 0, 0)), (2, (0, 0, 0))])
        box(f'label{k}', (.15, .002, .08), (x, -.117, .33), mat('BinLabel', 0xffffff, 0, .5), rt)
        text(f'label_txt{k}', lbl, .022, (x, -.119, .322), mat(f'BinInk{lbl}', col, 0, .5), rt, .0004)
    # a crushed can and a bottle next to them
    lathe('can', [(0, 0), (.033, 0), (.033, .07), (.03, .085), (.033, .1), (.033, .12), (0, .12)], (.78, -.1, 0), mat('CanRed', 0xd93a2e, .7, .3), rt, 24).rotation_euler = (math.pi / 2, 0, .6)
    lathe('pet_bottle', [(0, 0), (.035, 0), (.037, .02), (.035, .15), (.015, .2), (.014, .22), (0, .22)], (-.8, -.12, .037), mat('PET', 0xeaf6fb, 0, .05, transm=1, ior=1.4), rt, 32).rotation_euler = (math.pi / 2, 0, -.4)
    rest(0)

# ------------------------------------------------------------ umbrella (open / close)
def umbrella(rt):
    Cn = mat('UmbrellaCanopy', 0x1f2f45, 0, .45, coat=.3, double=True); S = M_steel(); H = mat('UmbrellaHandle', 0x6b3f1d, 0, .35, coat=.5)
    cyl('shaft', .007, .88, (0, 0, .1), S, rt, 12)
    tube('handle', [Vector((0, 0, .12)), Vector((0, 0, .03)), Vector((0, .02, -.02)), Vector((0, .06, -.025)), Vector((0, .08, 0))], .014, H, rt, 16)
    cyl('tip', .005, .05, (0, 0, .98), S, rt, 8)
    cp = bpy.data.objects.new('canopy', None); link(cp, rt); cp.location = (0, 0, .97)
    n = 8; R = .52
    vs = [(0, 0, 0)]; fs = []
    for k in range(n * 4):
        a = k * 2 * math.pi / (n * 4)
        rib = (k % 4 == 0)
        r = R if rib else R * (.97 if k % 2 else .955)
        for t in (.33, .66, 1.0):
            rr = r * t; z = -.25 * t ** 1.6 - (0 if rib else .01 * t)
            vs.append((math.cos(a) * rr, math.sin(a) * rr, z))
    m3 = n * 4
    for k in range(m3):
        k2 = (k + 1) % m3
        a, b = 1 + k * 3, 1 + k2 * 3
        fs.append((0, a, b))
        fs += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1)]
    ob = mesh_obj('canopy_cloth', vs, fs, Cn, cp, smooth=True); solidify(ob, .002, 0)
    for k in range(n):
        a = k * 2 * math.pi / n
        tube(f'rib{k}', [Vector((0, 0, 0))] + [Vector((math.cos(a) * R * t, math.sin(a) * R * t, -.25 * t ** 1.6 - .004)) for t in (.33, .66, 1.0)], .0025, S, cp, 5)
        sphere(f'rib_tip{k}', .006, (math.cos(a) * R, math.sin(a) * R, -.254), H, cp, 8, 6)
    clip(cp, 'open', 'scale', [(0, (.14, .14, 1.9)), (.6, (.14, .14, 1.9)), (1.2, (1.05, 1.05, .95)), (1.4, (1, 1, 1))])
    rest(1.4)

ASSETS = {'ka_electric_fan': electric_fan, 'ka_rice_cooker': rice_cooker, 'ka_floor_table': floor_table, 'ka_floor_cushions': floor_cushions,
          'ka_floor_bedding': floor_bedding, 'ka_drying_rack': drying_rack, 'ka_shoe_rack': shoe_rack, 'ka_aircon': aircon,
          'ka_water_purifier': water_purifier, 'ka_wall_calendar': wall_calendar, 'ka_keyboard_mouse': keyboard_mouse, 'ka_desk_lamp': desk_lamp,
          'ka_smart_speaker': smart_speaker, 'ka_recycle_bins': recycle_bins, 'ka_umbrella': umbrella}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
