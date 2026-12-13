"""Batch 8: living room / bedroom / kitchen furniture and home props.  run: python3 a_home.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from mathutils import noise as nz

TEAL, MAG = 0x15aba4, 0xdb078f
def M_fabtex(name, col): return mat(name, col, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.7)
def M_terracotta(): return mat('Terracotta', 0xb5653e, 0, .8)
def M_soil(): return mat('Soil', 0x3a2a1e, 0, 1)
def M_leaf(c=0x2f6b33): return mat('Leaf' + hex(c), c, 0, .45, coat=.3, double=True)

def cushion(name, size, loc, m, parent, r=.05):
    return box(name, size, loc, m, parent, bev=r, seg=4)

# ------------------------------------------------------------ sofa
def sofa(rt):
    F = M_fabtex('SofaFabric', 0x8a9aa8); L = mat('SofaLeg', 0x2a1e16, 0, .5)
    W, D = 2.2, .92
    cushion('base', (W - .38, D - .04, .26), (0, -.01, .28), F, rt, .03)
    for s in (-1, 1): cushion(f'arm{s}', (.2, D, .62), (s * (W / 2 - .1), 0, .5), F, rt, .06)
    cushion('backrest', (W - .4, .2, .5), (0, D / 2 - .1, .62), F, rt, .06)
    for i in range(3):
        x = (i - 1) * (W - .4) / 3
        cushion(f'seat{i}', ((W - .4) / 3 - .02, D - .25, .16), (x, -.1, .49), F, rt, .06)
        cushion(f'back{i}', ((W - .4) / 3 - .04, .18, .42), (x, D / 2 - .28, .78), F, rt, .08).rotation_euler = (-.18, 0, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'leg{sx}{sy}', .025, .15, (sx * (W / 2 - .1), sy * (D / 2 - .1), 0), L, rt, 16, r2=.018)
    cushion('throw_pillow', (.42, .14, .42), (-.62, .12, .72), mat('PillowTeal', TEAL, 0, .85), rt, .07).rotation_euler = (-.3, 0, .2)

def armchair(rt):
    F = M_fabtex('ArmchairFabric', 0xc7a27a); L = mat('SofaLeg', 0x2a1e16, 0, .5)
    W, D = .85, .85
    cushion('base', (W - .3, D - .04, .22), (0, -.01, .3), F, rt, .03)
    for s in (-1, 1): cushion(f'arm{s}', (.16, D, .55), (s * (W / 2 - .08), 0, .5), F, rt, .06)
    cushion('backrest', (W, .18, .7), (0, D / 2 - .09, .72), F, rt, .07).rotation_euler = (-.1, 0, 0)
    cushion('seat', (W - .34, D - .22, .15), (0, -.08, .48), F, rt, .06)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'leg{sx}{sy}', .022, .19, (sx * (W / 2 - .08), sy * (D / 2 - .08), 0), L, rt, 16, r2=.015)

def coffee_table(rt):
    mb = MB()
    mb.box((1.1, .6, .04), (0, 0, .4), 0)
    mb.box((1.0, .5, .02), (0, 0, .12), 0)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.cyl(.022, .38, (sx * .5, sy * .25, 0), 1, n=14)
    mb.done('table', [M_oak(), mat('BlackSteel', 0x1e1f21, .7, .4)], rt, uv=.8, bev=.003)
    box('magazine', (.3, .22, .01), (-.25, .05, .425), mat('Magazine', 0xd94c3d, 0, .4), rt).rotation_euler = (0, 0, .2)
    lathe('bowl', [(0, 0), (.06, 0), (.11, .04), (.13, .08), (.12, .08), (.1, .045), (0, .01)], (.3, -.05, .42), mat('BowlCeramic', 0xf2eee6, 0, .15, coat=1), rt, 48)

def tv_stand(rt):
    mb = MB()
    mb.box((1.8, .42, .45), (0, 0, .28), 0)
    for x in (-.6, 0, .6): mb.box((.58, .01, .4), (x, -.21, .28), 1)
    for sx in (-1, 1): mb.box((.04, .38, .06), (sx * .85, 0, .03), 2)
    mb.done('stand', [M_walnut(), mat('StandFront', 0xe8e4dc, 0, .5), mat('BlackSteel', 0x1e1f21, .7, .4)], rt, uv=.8, bev=.003)
    tv = MB()
    tv.box((1.45, .04, .84), (0, .02, 1.04), 0)
    tv.box((.3, .2, .02), (0, .02, .51), 0); tv.box((.05, .03, .12), (0, .05, .57), 0)
    tv.done('tv', [mat('TVBlack', 0x111214, .3, .35)], rt, uv=0, bev=.004)
    screen_plane('screen', 1.41, .8, (0, -.002, 1.04), rt)

def floor_lamp(rt):
    B = mat('BlackSteel', 0x1e1f21, .7, .4)
    cyl('base', .16, .03, (0, 0, 0), B, rt, 48)
    cyl('pole', .012, 1.45, (0, 0, .03), B, rt, 16)
    lathe('shade', [(.12, 0), (.22, 0), (.17, .32), (.11, .32)], (0, 0, 1.3), mat('LampShade', 0xf1e7d0, 0, .8, emit=0xffd9a0, emit_s=.6, double=True), rt, 48, close_top=False, close_bot=False)
    sphere('bulb', .045, (0, 0, 1.45), mat('Bulb', 0xfff4dd, 0, .2, emit=0xffd9a0, emit_s=8), rt, 16, 8)
    box('switch', (.03, .05, .015), (0, -.2, .5), B, rt)

def rug(rt):
    W, D = 2.4, 1.7
    r = box('rug', (W, D, .012), (0, 0, .006), mat('Rug', 0xffffff, 0, .95, tex='carpet_blue_col.jpg', ntex='carpet_blue_nrm.jpg', nstr=.8), rt, bev=.004)
    uv_box(r, .8)
    for s in (-1, 1):
        box(f'border{s}', (W - .1, .06, .013), (0, s * (D / 2 - .12), .0065), mat('RugBorder', 0xe6dcc6, 0, .95), rt)
    fr = MB()
    for s in (-1, 1):
        for k in range(48): fr.box((.008, .07, .004), (-W / 2 + .03 + k * (W - .06) / 47, s * (D / 2 + .03), .002), 0)
    fr.done('fringe', [mat('RugBorder', 0xe6dcc6, 0, .95)], rt, uv=0)

def pot(rt, r, h, m=None, z=0):
    lathe('pot', [(0, 0), (r * .78, 0), (r, h * .92), (r * 1.06, h * .92), (r * 1.06, h), (r * .95, h), (r * .93, h * .9), (0, h * .9)], (0, 0, z), m or M_terracotta(), rt, 48)
    cyl('soil', r * .9, .01, (0, 0, z + h * .85), M_soil(), rt, 32)
    return z + h * .86

def leaf_shape(L, Wd, slits=0, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        w = Wd * math.sin(math.pi * t) ** .8 * (1 - .25 * t)
        pts.append((t * L, w))
    out = [(p[0], p[1]) for p in pts] + [(p[0], -p[1]) for p in reversed(pts[1:-1])]
    return out

def leaf_mesh(name, L, Wd, m, parent, bend=.25, holes=0, seed=0):
    """flat leaf in the xy plane (tip along +x), bent downward along length"""
    bm = bmesh.new()
    nx, ny = 16, 8
    rnd = random.Random(seed)
    grid = []
    for i in range(nx + 1):
        t = i / nx; w = Wd * math.sin(math.pi * min(.999, t * .97 + .02)) ** .7 * (1 - .3 * t)
        row = []
        for j in range(ny + 1):
            v = (j / ny - .5) * 2
            x = t * L; y = v * w
            z = -bend * L * t * t - abs(v) * w * .15 + .02 * L * math.sin(v * 3)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    cut = set()
    if holes:
        for k in range(holes):
            i0 = 3 + k * 2
            for side in (0, 1):
                cut.add((i0, 0 if side == 0 else ny - 1)); cut.add((i0, 1 if side == 0 else ny - 2))
    for i in range(nx):
        for j in range(ny):
            if (i, j) in cut: continue
            bm.faces.new([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]])
    ob = from_bm(name, bm, m, parent); shade(ob, True, 80)
    return ob

def monstera(rt):
    top = pot(rt, .2, .32, mat('PotWhite', 0xefece6, 0, .3, coat=.5))
    stem = mat('Stem', 0x4c7a3a, 0, .5); lf = M_leaf(0x2e6b34)
    rnd = random.Random(7)
    for k in range(9):
        a = k / 9 * 2 * math.pi + rnd.uniform(-.2, .2)
        h = rnd.uniform(.55, 1.05); out = rnd.uniform(.15, .38)
        p0 = Vector((0, 0, top)); p1 = Vector((math.cos(a) * out * .3, math.sin(a) * out * .3, top + h * .6)); p2 = Vector((math.cos(a) * out, math.sin(a) * out, top + h))
        pts = bezier_pts([p0, p1, (p1 + p2) / 2, p2], 10)
        tube(f'stem{k}', pts, .008, stem, rt, 8)
        L = rnd.uniform(.32, .45)
        l = leaf_mesh(f'leaf{k}', L, L * .48, lf, rt, bend=.35, holes=3, seed=k)
        l.location = p2; l.rotation_euler = (0, rnd.uniform(-.2, .25), a)

def snake_plant(rt):
    top = pot(rt, .14, .26, mat('PotGrey', 0x8d8f91, 0, .8))
    lf = mat('SnakeLeaf', 0x3f6b3a, 0, .4, coat=.4, double=True)
    rnd = random.Random(3)
    for k in range(11):
        h = rnd.uniform(.45, .85); w = rnd.uniform(.045, .07)
        bm = bmesh.new(); ny = 10
        rows = []
        for i in range(ny + 1):
            t = i / ny; ww = w * (1 - t ** 3) * (.7 + .3 * math.sin(math.pi * min(1, t * 1.4)))
            tw = t * rnd.uniform(.4, 1.2)
            rows.append([bm.verts.new((math.cos(tw) * u * ww, math.sin(tw) * u * ww + .01 * math.sin(u * 3), t * h)) for u in (-1, 0, 1)])
        for i in range(ny):
            for j in range(2): bm.faces.new([rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]])
        ob = from_bm(f'leaf{k}', bm, lf, rt); shade(ob, True, 80)
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0, .07)
        ob.location = (math.cos(a) * rr, math.sin(a) * rr, top - .01); ob.rotation_euler = (rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), rnd.uniform(0, 3.14))

def cactus(rt):
    top = pot(rt, .1, .14)
    g = mat('Cactus', 0x4f8a45, 0, .55)
    def col(name, r, h, loc, rot=(0, 0, 0)):
        prof = []
        for i in range(13):
            t = i / 12; prof.append((r * (1 - (max(0, t - .75) / .25) ** 2 * .9) + 1e-4, t * h))
        ob = lathe(name, prof, loc, g, rt, 64)
        me = ob.data
        for v in me.vertices:
            a = math.atan2(v.co.y, v.co.x); rr = math.hypot(v.co.x, v.co.y)
            f = 1 + .08 * math.cos(10 * a)
            v.co.x, v.co.y = math.cos(a) * rr * f, math.sin(a) * rr * f
        ob.rotation_euler = rot
        return ob
    col('trunk', .05, .32, (0, 0, top - .01))
    col('arm_l', .032, .14, (-.045, 0, top + .12), (0, -.9, 0))
    col('arm_l2', .03, .1, (-.13, 0, top + .19))
    col('arm_r', .03, .1, (.04, 0, top + .18), (0, .8, 0))
    sp = MB()
    rnd = random.Random(2)
    for k in range(60):
        a = rnd.uniform(0, 2 * math.pi); z = rnd.uniform(.02, .3)
        sp.box((.002, .002, .012), (math.cos(a) * .056, math.sin(a) * .056, top + z), 0, ry=math.pi / 2, rz=a)
    sp.done('spines', [mat('Spine', 0xf0ead6, 0, .5)], rt, uv=0)
    sphere('flower', .018, (0, 0, top + .32), mat('CactusFlower', MAG, 0, .5), rt, 16, 8, (1, 1, .6))

# ------------------------------------------------------------ fridge (doors open)
def fridge(rt):
    W, D, H = .75, .7, 1.8
    body = mat('FridgeSteel', 0xd6d9dc, .85, .3); inner = mat('FridgeInner', 0xf4f6f6, 0, .3)
    mb = MB()
    mb.box((W, .04, H), (0, D / 2 - .02, H / 2), 0)
    for s in (-1, 1): mb.box((.04, D, H), (s * (W / 2 - .02), 0, H / 2), 0)
    mb.box((W, D, .04), (0, 0, H - .02), 0); mb.box((W, D, .08), (0, 0, .04), 0)
    mb.box((W - .08, D - .04, .03), (0, 0, .62), 1)
    for z in (.95, 1.25, 1.52): mb.box((W - .1, D - .1, .01), (0, .02, z), 2)
    mb.done('body', [body, inner, mat('ShelfGlass', 0xe8f2f2, 0, .05, alpha=.5)], rt, uv=0)
    box('inner_back', (W - .08, .01, H - .12), (0, D / 2 - .045, H / 2), inner, rt)
    food = MB(); rnd = random.Random(5)
    for k, (x, z, c) in enumerate([(-.2, .97, 0), (.0, .97, 1), (.2, .97, 2), (-.15, 1.27, 1), (.15, 1.27, 0), (0, 1.54, 2)]):
        food.box((.12, .12, .15 + .05 * (k % 2)), (x, .1, z + .08), c)
    food.done('food', [mat('MilkCarton', 0xf3f3f0, 0, .4), mat('JarRed', 0xc0392b, 0, .3), mat('Lettuce', 0x6aa84f, 0, .6)], rt, uv=0)
    for nm, z0, h in (('door_top', .62, H - .62), ('door_bottom', 0, .6)):
        pv = bpy.data.objects.new(nm, None); link(pv, rt); pv.location = (W / 2, -D / 2, z0)
        box(nm + '_panel', (W, .05, h - .01), (-W / 2, -.025, h / 2), body, pv, bev=.008)
        box(nm + '_liner', (W - .08, .02, h - .1), (-W / 2, .01, h / 2), inner, pv)
        hz = .1 if nm == 'door_top' else h - .25
        box(nm + '_handle', (.025, .03, .3 if nm == 'door_top' else .2), (-W + .06, -.07, hz + .15), M_steel(), pv, bev=.005)
        clip(pv, 'open' if nm == 'door_top' else 'open_bottom', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, -math.radians(105)))])

def kitchen_counter(rt):
    L = 2.6; D = .62
    cab = mat('CabinetSage', 0x9fb09b, 0, .5); top = mat('Counter', 0xffffff, 0, .35, tex='marble_white_col.jpg')
    mb = MB()
    mb.box((L, D - .02, .82), (0, 0, .41 + .05), 0)
    mb.box((L, D - .08, .1), (0, .03, .05), 2)
    for k in range(4):
        x = -L / 2 + (k + .5) * L / 4
        mb.box((L / 4 - .01, .015, .7), (x, -D / 2, .48), 0)
        mb.box((.18, .025, .018), (x, -D / 2 - .02, .78), 1)
    mb.done('cabinets', [cab, M_steel(), mat('Plinth', 0x333333, 0, .6)], rt, uv=.6, bev=.002)
    t = MB()
    t.box((L + .02, D + .02, .04), (0, 0, .9), 0)
    t.box((L, .02, .6), (0, D / 2 - .01, 1.22), 1)
    t.done('countertop', [top, mat('Backsplash', 0xffffff, 0, .3, tex='tile_white_col.jpg', ntex='tile_white_nrm.jpg', nstr=.6)], rt, uv=.6)
    sink = MB()
    sink.box((.55, .4, .02), (-.6, .0, .9), 0)
    sink.box((.5, .36, .18), (-.6, .0, .82), 1)
    sink.done('sink', [mat('SinkSteel', 0x9aa0a6, 1, .3), mat('SinkInside', 0x6b7076, 1, .35)], rt, uv=0)
    tube('faucet', [Vector((-.6, .22, .92)), Vector((-.6, .22, 1.18)), Vector((-.6, .12, 1.22)), Vector((-.6, .06, 1.12))], .014, M_steel(), rt, 12)
    hob = MB()
    hob.box((.6, .5, .01), (.65, 0, .925), 0)
    for (x, y, r) in ((.5, -.1, .09), (.8, -.1, .07), (.5, .12, .07), (.8, .12, .09)): hob.cyl(r, .002, (x, y, .93), 1, n=32)
    hob.done('cooktop', [mat('HobGlass', 0x0d0d0e, .2, .08, coat=1), mat('HobRing', 0x3a3a3a, 0, .4)], rt, uv=0)
    lathe('kettle', [(0, 0), (.09, 0), (.1, .05), (.08, .17), (.03, .2), (0, .21)], (.8, .12, .93), mat('KettleRed', 0xc0392b, .3, .3, coat=1), rt, 48)
    cutting = box('cutting_board', (.4, .26, .02), (.05, -.02, .93), M_oak(), rt, bev=.006)

def microwave(rt):
    W, D, H = .5, .38, .3
    body = mat('MicroBody', 0x2b2d30, .3, .35)
    mb = MB()
    mb.box((W, D, .02), (0, 0, .01), 0); mb.box((W, D, .02), (0, 0, H - .01), 0)
    mb.box((.02, D, H), (-W / 2 + .01, 0, H / 2), 0); mb.box((.14, D, H), (W / 2 - .07, 0, H / 2), 0)
    mb.box((W, .02, H), (0, D / 2 - .01, H / 2), 0)
    mb.box((W - .16, D - .04, H - .04), (-.07, 0, H / 2), 1)
    mb.done('body', [body, mat('MicroInner', 0xd9d9d6, 0, .5, double=True)], rt, uv=0)
    box('panel', (.12, .005, .24), (W / 2 - .07, -D / 2 - .002, H / 2), mat('MicroPanel', 0x111111, 0, .2), rt)
    box('display', (.08, .003, .03), (W / 2 - .07, -D / 2 - .005, H - .06), mat('MicroDisplay', 0x30ff9a, 0, .2, emit=0x30ff9a, emit_s=3), rt)
    for k in range(6): cyl(f'button{k}', .008, .004, (W / 2 - .09 + (k % 2) * .04, -D / 2 - .005, .16 - (k // 2) * .035), mat('MicroBtn', 0x777777, 0, .4), rt, 12, rot=(math.pi / 2, 0, 0))
    tray = bpy.data.objects.new('turntable', None); link(tray, rt); tray.location = (-.07, 0, .03)
    cyl('plate', .13, .008, (0, 0, 0), mat('PlateGlass', 0xeaf2f2, 0, .05, alpha=.6), tray, 48)
    lathe('food_bowl', [(0, 0), (.05, 0), (.08, .05), (0, .05)], (.04, 0, .008), mat('BowlCeramic', 0xf2eee6, 0, .15, coat=1), tray, 32)
    clip(tray, 'run', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 0, 2 * math.pi))], linear=True)
    pv = bpy.data.objects.new('door', None); link(pv, rt); pv.location = (-W / 2, -D / 2, 0)
    box('door_frame', (W - .14, .02, H - .01), ((W - .14) / 2, -.01, H / 2), body, pv)
    box('door_glass', (W - .24, .005, H - .1), ((W - .14) / 2, -.022, H / 2), mat('MicroGlass', 0x080808, .2, .05, alpha=.85), pv)
    box('door_handle', (.02, .025, .2), (W - .17, -.04, H / 2), M_steel(), pv)
    clip(pv, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, math.radians(100)))])

def dining_set(rt):
    t = MB(); table(t, 0, 0, 1.5, .85, .75, 0, 0, top=.04, leg=.06)
    t.done('table', [M_oak()], rt, uv=.8, bev=.003)
    c = MB()
    for x in (-.4, .4):
        chair(c, x, -.6, math.pi, 0, 0, w=.42, back=.4); chair(c, x, .6, 0, 0, 0, w=.42, back=.4)
    c.done('chairs', [M_oak()], rt, uv=.6, bev=.002)
    for i, (x, y) in enumerate(((-.4, -.22), (.4, -.22), (-.4, .22), (.4, .22))):
        cyl(f'plate{i}', .12, .012, (x, y, .75), mat('PlateWhite', 0xf6f4f0, 0, .15, coat=1), rt, 48)
    lathe('vase', [(0, 0), (.05, 0), (.07, .1), (.03, .2), (.035, .24), (0, .24)], (0, 0, .75), mat('VaseTeal', TEAL, 0, .2, coat=1), rt, 32)

def window_curtains(rt):
    W, H, zb = 1.8, 1.6, .8
    mb = MB(); window(mb, 'x', 0, 0, W, zb, H, 0, 1, t=.12)
    mb.done('window', [M_glass(), M_fw()], rt, uv=0)
    sky = box('sky', (W, .01, H), (0, .08, zb + H / 2), mat('DaySky', 0x9fc8e8, 0, .5, emit=0xbfe0ff, emit_s=1.2), rt)
    cyl('rod', .014, W + .9, (-(W + .9) / 2, -.16, zb + H + .25), M_steel(), rt, 12, rot=(0, math.pi / 2, 0))
    cm = M_fab('CurtainBlue', 0x5f7f9a)
    for s in (-1, 1):
        piv = bpy.data.objects.new(f'curtain_{"lr"[s > 0]}', None); link(piv, rt)
        piv.location = (s * (W / 2 + .45), -.18, 0)
        cv = curtain(f'curtain_mesh_{"lr"[s > 0]}', W / 2 + .45, zb + H + .2, cm, piv, (0, 0, .02))
        if s > 0: cv.location = (-(W / 2 + .45), 0, .02)
        clip(piv, 'open', 'scale', [(0, (1, 1, 1)), (1.6, (.3, 1, 1))])
    rest(1.6)

def wardrobe(rt):
    W, D, H = 1.2, .58, 2.0
    w = M_oak(); inner = mat('WardrobeInner', 0xe9e4da, 0, .6)
    mb = MB()
    mb.box((W, .02, H), (0, D / 2 - .01, H / 2), 1)
    for s in (-1, 1): mb.box((.025, D, H), (s * (W / 2 - .0125), 0, H / 2), 0)
    mb.box((W, D, .025), (0, 0, H - .0125), 0); mb.box((W, D, .08), (0, 0, .04), 0)
    mb.box((.02, D - .03, H - .1), (0, 0, H / 2), 0)
    mb.box((W / 2 - .04, D - .04, .02), (W / 4, 0, 1.4), 0)
    mb.cyl(.012, W / 2 - .05, (-W / 2 + .03, 0, 1.75), 2, n=12, axis='x')
    mb.done('carcass', [w, inner, M_steel()], rt, uv=.8)
    cl = MB(); cols = [0, 1, 2, 0, 1]
    for k in range(5):
        x = -W / 2 + .1 + k * .1
        cl.box((.02, .42, .7), (x, 0, 1.33), cols[k])
    cl.done('clothes', [mat('ShirtWhite', 0xf0f0ee, 0, .9), mat('ShirtNavy', 0x2c3e5a, 0, .9), mat('ShirtTeal', TEAL, 0, .9)], rt, uv=0)
    for s, nm in ((-1, 'door_l'), (1, 'door_r')):
        pv = bpy.data.objects.new(nm, None); link(pv, rt); pv.location = (s * W / 2, -D / 2, 0)
        box(nm + '_panel', (W / 2 - .005, .025, H - .03), (-s * W / 4, -.0125, H / 2), w, pv, bev=.003)
        box(nm + '_handle', (.02, .03, .25), (-s * (W / 2 - .05), -.04, 1.05), M_steel(), pv)
        clip(pv, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, 0, s * math.radians(100)))])

def mirror(rt):
    fr = mat('MirrorFrame', 0xc8a050, 1, .3)
    sh = MB()
    pts = [(math.cos(a) * .3, math.sin(a) * .55) for a in [k / 48 * 2 * math.pi for k in range(48)]]
    bm = bmesh.new(); vv = [bm.verts.new((x, 0, z + .95)) for x, z in pts]; bm.faces.new(vv)
    g = from_bm('glass', bm, mat('Mirror', 0xffffff, 1, .02), rt); solidify(g, .008, 1)
    for f in g.data.polygons: f.use_smooth = False
    tube('frame', [Vector((x * 1.04, -.008, z * 1.03 + .95)) for (x, z) in pts] + [Vector((pts[0][0] * 1.04, -.008, pts[0][1] * 1.03 + .95))], .02, fr, rt, 12, caps=False)
    for s in (-1, 1): tube(f'leg{s}', [Vector((s * .3, .02, 1.0)), Vector((s * .32, .25, 0))], .012, fr, rt, 8)
    tube('leg_back', [Vector((0, .02, 1.5)), Vector((0, .45, 0))], .012, fr, rt, 8)

def washing_machine(rt):
    W, D, H = .6, .6, .85
    body = mat('WasherWhite', 0xf2f2f0, 0, .3, coat=.6)
    mb = MB()
    mb.box((W, D, H - .15), (0, .02, H / 2 - .075 + .0), 0)
    mb.box((W, D, .15), (0, .02, H - .075), 0)
    mb.done('body', [body], rt, uv=0, bev=.006)
    box('control_panel', (W - .04, .01, .1), (0, -D / 2 + .015, H - .08), mat('PanelGrey', 0xdadcdd, 0, .3), rt)
    cyl('knob', .035, .025, (.18, -D / 2 + .005, H - .08), mat('Knob', 0xb0b3b6, .8, .3), rt, 32, rot=(math.pi / 2, 0, 0))
    box('display', (.1, .005, .035), (-.05, -D / 2 + .006, H - .08), mat('WasherDisplay', 0x111111, 0, .2, emit=0x48c9ff, emit_s=2), rt)
    drum = bpy.data.objects.new('drum', None); link(drum, rt); drum.location = (0, -D / 2 + .1, .4)
    cyl('drum_back', .2, .01, (0, .25, 0), mat('DrumSteel', 0xa5abb0, 1, .3), drum, 48, rot=(math.pi / 2, 0, 0))
    for k in range(3):
        a = k * 2 * math.pi / 3
        box(f'paddle{k}', (.03, .2, .05), (math.cos(a) * .17, .15, math.sin(a) * .17), mat('DrumSteel', 0xa5abb0, 1, .3), drum, rot=(0, -a, 0))
    cl = crumple('laundry', .1, (0, .17, -.08), mat('Laundry', 0x6e8fb3, 0, .9), drum, seed=2)
    clip(drum, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (1, (0, 2 * math.pi, 0))], linear=True)
    torus('gasket', .2, .025, (0, -D / 2 + .01, .4), mat('Gasket', 0x9a9ea2, 0, .6), rt, 48, 12, rot=(math.pi / 2, 0, 0))
    pv = bpy.data.objects.new('door', None); link(pv, rt); pv.location = (-.24, -D / 2 - .005, .4)
    torus('door_ring', .22, .03, (.24, -.02, 0), mat('DoorRing', 0xc9cdd1, .9, .25), pv, 48, 12, rot=(math.pi / 2, 0, 0))
    sphere('door_glass', .2, (.24, .03, 0), mat('WasherGlass', 0x1c2a33, 0, .05, alpha=.55), pv, 32, 16, (1, .35, 1))
    clip(pv, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.9, (0, 0, math.radians(105)))])

def ramen_pot(rt):
    pot_m = mat('PotYellow', 0xe5b62a, .85, .3)
    lathe('pot', [(0, 0), (.1, 0), (.105, .005), (.105, .09), (.11, .095), (.1, .095), (.1, .006), (0, .006)], (0, 0, 0), pot_m, rt, 48)
    for s in (-1, 1): tube(f'handle{s}', [Vector((s * .1, 0, .085)), Vector((s * .135, 0, .088)), Vector((s * .14, 0, .07))], .008, pot_m, rt, 8)
    cyl('broth', .098, .01, (0, 0, .07), mat('Broth', 0xc8501e, 0, .1, coat=1), rt, 48)
    nd = MB(); rnd = random.Random(1)
    for k in range(40):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, .07)
        nd.box((.004, .06, .004), (math.cos(a) * r, math.sin(a) * r, .08 + rnd.uniform(0, .006)), 0, rz=rnd.uniform(0, 3.1))
    nd.done('noodles', [mat('Noodle', 0xf1d58a, 0, .5)], rt, uv=0)
    lathe('egg', [(0, 0), (.025, 0), (.025, .01), (0, .012)], (.04, .02, .078), mat('EggWhite', 0xfaf7ee, 0, .3), rt, 24)
    cyl('yolk', .012, .004, (.04, .02, .09), mat('Yolk', 0xf2a516, 0, .3), rt, 16)
    for k in range(5): box(f'scallion{k}', (.008, .008, .004), (-.03 + k * .012, -.04 + (k % 2) * .01, .085), mat('Scallion', 0x4f9a3a, 0, .5), rt)
    for s in (-1, 1): cyl(f'chopstick{s}', .004, .26, (s * .015, -.05, .095), mat('ChopstickSteel', 0xb8bcc2, 1, .25), rt, 8, r2=.0025, rot=(math.pi / 2 - .15, 0, s * .06))
    pv = bpy.data.objects.new('lid', None); link(pv, rt); pv.location = (.16, 0, 0)
    lathe('lid_dome', [(0, .012), (.105, .0), (.11, .004), (.0, .02)], (0, 0, 0), pot_m, pv, 48)
    cyl('lid_knob', .012, .015, (0, 0, .018), mat('KnobBlack', 0x111111, 0, .4), pv, 16)
    pv.rotation_euler = (0, -.25, 0)

def soju_set(rt):
    g = mat('SojuGlass', 0x3c9a4a, 0, .05, transm=.85, ior=1.5, coat=1)
    lathe('bottle', [(0, 0), (.032, 0), (.034, .005), (.034, .13), (.03, .16), (.013, .2), (.012, .225), (.013, .228), (0, .228)], (0, 0, 0), g, rt, 48)
    cyl('cap', .0135, .02, (0, 0, .225), mat('CapGreen', 0x2e7d32, .8, .3), rt, 24)
    lbl = cyl('label', .0345, .06, (0, 0, .05), mat('SojuLabel', 0xf3f1e8, 0, .5), rt, 48, cap=False)
    gl = mat('ShotGlass', 0xffffff, 0, .02, transm=1, ior=1.5)
    for i, (x, y) in enumerate(((.07, -.03), (-.065, -.04))):
        lathe(f'shot{i}', [(0, 0), (.02, 0), (.022, .006), (.025, .05), (.022, .05), (.019, .008), (0, .008)], (x, y, 0), gl, rt, 32)
        cyl(f'soju{i}', .02, .03, (x, y, .008), mat('SojuLiquid', 0xf6fbf8, 0, .05, transm=.9, ior=1.33), rt, 32)

def cup_noodle(rt):
    cup = mat('CupNoodle', 0xf6f2ea, 0, .5); red = mat('CupRed', 0xc8201a, 0, .5)
    lathe('cup', [(0, 0), (.04, 0), (.048, .105), (.046, .105), (.038, .004), (0, .004)], (0, 0, 0), cup, rt, 48)
    lathe('band', [(.0445, .035), (.0485, .085)], (0, 0, 0), red, rt, 48, close_top=False, close_bot=False)
    cyl('noodles', .045, .01, (0, 0, .09), mat('Noodle', 0xf1d58a, 0, .5), rt, 32)
    pv = bpy.data.objects.new('lid', None); link(pv, rt); pv.location = (0, .048, .106)
    cyl('lid_foil', .05, .002, (0, -.048, 0), mat('LidFoil', 0xd9d9d6, .9, .35, double=True), pv, 48)
    box('lid_tab', (.03, .02, .002), (0, -.105, 0), mat('LidFoil', 0xd9d9d6, .9, .35, double=True), pv)
    clip(pv, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.8, (-math.radians(110), 0, 0))])
    cyl('fork', .002, .14, (.02, 0, .06), mat('ForkPlastic', 0xf2f2f2, 0, .3), rt, 8, rot=(.25, 0, 0))

def nightstand(rt):
    W, D, H = .48, .4, .55
    w = M_walnut()
    mb = MB()
    mb.box((W, D, .03), (0, 0, H - .015), 0)
    for s in (-1, 1): mb.box((.025, D, H - .1), (s * (W / 2 - .0125), 0, (H - .1) / 2 + .1), 0)
    mb.box((W, .02, H - .1), (0, D / 2 - .01, (H - .1) / 2 + .1), 0); mb.box((W, D, .02), (0, 0, .11), 0)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.cyl(.015, .1, (sx * (W / 2 - .04), sy * (D / 2 - .04), 0), 1, n=12)
    mb.done('body', [w, mat('BrassLeg', 0xc8a050, 1, .3)], rt, uv=.6)
    dr = bpy.data.objects.new('drawer', None); link(dr, rt); dr.location = (0, 0, .35)
    box('drawer_front', (W - .06, .02, .17), (0, -D / 2 + .01, 0), w, dr, bev=.003)
    box('drawer_box', (W - .08, D - .06, .14), (0, 0, -.01), mat('DrawerInner', 0xd8cbb5, 0, .6), dr)
    cyl('drawer_knob', .015, .02, (0, -D / 2 - .01, 0), mat('BrassLeg', 0xc8a050, 1, .3), dr, 16, rot=(math.pi / 2, 0, 0))
    clip(dr, 'open', 'location', [(0, (0, 0, .35)), (.6, (0, -.25, .35))])
    lathe('lamp_base', [(0, 0), (.06, 0), (.07, .1), (.03, .2), (.015, .22), (0, .22)], (.1, .05, H), mat('LampCeramic', 0xdfe6e2, 0, .2, coat=1), rt, 32)
    lathe('lamp_shade', [(.06, 0), (.11, 0), (.09, .14), (.06, .14)], (.1, .05, H + .2), mat('LampShade', 0xf1e7d0, 0, .8, emit=0xffd9a0, emit_s=.6, double=True), rt, 32, close_top=False, close_bot=False)
    box('phone_dummy', (.075, .155, .008), (-.12, -.02, H + .004), mat('PhoneBlack', 0x111214, .3, .3), rt, bev=.005).rotation_euler = (0, 0, .3)

ASSETS = {'ka_sofa': sofa, 'ka_armchair': armchair, 'ka_coffee_table': coffee_table, 'ka_tv_stand': tv_stand, 'ka_floor_lamp': floor_lamp,
          'ka_rug': rug, 'ka_plant_monstera': monstera, 'ka_plant_snake': snake_plant, 'ka_cactus': cactus, 'ka_fridge': fridge,
          'ka_kitchen_counter': kitchen_counter, 'ka_microwave': microwave, 'ka_dining_set': dining_set, 'ka_window_curtains': window_curtains,
          'ka_wardrobe': wardrobe, 'ka_mirror': mirror, 'ka_washing_machine': washing_machine, 'ka_ramen_pot': ramen_pot,
          'ka_soju_set': soju_set, 'ka_cup_noodle': cup_noodle, 'ka_nightstand': nightstand}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
