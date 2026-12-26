"""Walk-in sets: a private wine cellar with a tasting room, and a golf course hole.
ka_set_wine_cellar: KURO private cellar (about 8 x 6 m): a vaulted brick ceiling, floor-to-ceiling wine racks with
  hundreds of bottles, oak barrels, a long tasting table with leather chairs, decanters and glasses, a cigar humidor
  cabinet, a sommelier's cart, wrought-iron chandelier and wall sconces, and a glass door.
  Clips: 'illuminate', 'pour' (wine pours from the decanter into a glass).
ka_set_golf_hole: KURO CC par-4 hole (about 60 x 160 m): a fairway with mowing stripes, the rough, two sand bunkers, a
  pond with a fountain, a putting green with the pin and flag, tee box with markers and a ball washer, an electric golf
  cart on the cart path, pines and maples, and a clubhouse in the distance.  Clips: 'flag' (flag waves),
  'cart' (cart drives along the path), 'putt' (ball rolls into the cup).
All names fictional (KURO).  run: python3 a_set_cellar_golf.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from PIL import Image, ImageDraw
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, exec_chair
from a_set_beach_summit import pine, noise2, grid_mesh

PI = math.pi
OFF = (.001, .001, .001)
WINE = (0x3a0a14, 0x1a2a14, 0x2a0a10, 0xd8c890, 0x4a1a1a)

def wine_cellar(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.0
    brick = mat('WC_Brick', 0xffffff, 0, .85, tex='brick_red_col.jpg', ntex='brick_red_nrm.jpg', nstr=1.0)
    box('floor', (8, 6, .04), (0, 0, -.02), mat('WC_Floor', 0x5a4a3a, 0, .6, ntex='sand_nrm.jpg', nstr=1.0), rt)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1))):
        w = wall(nm, a, b, rt, z1=2.2, m=brick, t=.15)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.0)
    # barrel vault
    verts = []; faces = []; n = 16
    for i in range(n + 1):
        a = PI * i / n; y = -3.0 * math.cos(a); z = 2.2 + .8 * math.sin(a)
        verts += [(X0, y, z), (X1, y, z)]
    for i in range(n): faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new('vault'); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            v = verts[me.loops[li].vertex_index]; uv.data[li].uv = (v[0] / 1.0, (v[1] + v[2]) / 1.0)
    o = bpy.data.objects.new('vault', me); bpy.context.collection.objects.link(o); o.parent = rt; o.data.materials.append(brick)
    for gx in (X0 + .01, X1 - .01):
        gv = [(gx, 0.0, 2.2)] + [(gx, -3.0 * math.cos(PI * i / n), 2.2 + .8 * math.sin(PI * i / n)) for i in range(n + 1)]
        gf = [(0, i + 1, i + 2) for i in range(n)]
        gm = bpy.data.meshes.new(f'gable{gx}'); gm.from_pydata(gv, [], gf); gm.update()
        go = bpy.data.objects.new(f'gable{gx}', gm); bpy.context.collection.objects.link(go); go.parent = rt; go.data.materials.append(mat('WC_Gable', 0x6a3a2a, 0, .85, double=True))
    for k in range(5):
        torus(f'rib{k}', 3.0, .08, (-3.2 + k * 1.6, 0, 2.2), mat('WC_Stone', 0xc8b898, 0, .8), rt, 24, 6, rot=(PI / 2, 0, PI / 2), arc=PI)
    oak = mat('WC_Oak', 0xffffff, 0, .55, tex='wood_oak_col.jpg')
    # racks on back + left walls
    def rack(name, parent, loc, rz, w, cols):
        g = node(name, parent, loc, (0, 0, rz))
        box(f'{name}_back', (w, .04, 2.1), (0, .22, 1.05), oak, g)
        for c in range(cols + 1): box(f'{name}_div{c}', (.03, .42, 2.1), (-w / 2 + c * w / cols, 0, 1.05), oak, g)
        r = random.Random(hash(name) % 100)
        for row in range(10):
            z = .12 + row * .2
            box(f'{name}_sh{row}', (w, .42, .015), (0, 0, z - .05), oak, g)
            for c in range(cols):
                for q in range(3):
                    x = -w / 2 + c * w / cols + (q + .5) * w / cols / 3
                    if r.random() < .9:
                        col = WINE[r.randrange(5)]
                        cyl(f'{name}_b{row}{c}{q}', .037, .3, (x, -.05, z + .02), mat(f'WC_Wine{col:06x}', col, 0, .1, coat=1), g, 10, rot=(PI / 2, 0, 0))
                        cyl(f'{name}_cap{row}{c}{q}', .015, .02, (x, -.21, z + .02), mat('WC_Foil', 0x8a1a1a, .7, .3), g, 8, rot=(PI / 2, 0, 0))
        return g
    rack('rack_back', rt, (-.6, Y1 - .3, 0), 0, 5.4, 6)
    rack('rack_left', rt, (X0 + .3, .3, 0), PI / 2, 4.0, 4)
    # barrels on right wall
    for k in range(3):
        for lv in range(2 if k < 2 else 1):
            b = node(f'barrel{k}{lv}', rt, (X1 - .55, -1.6 + k * 1.1, .42 + lv * .82))
            lathe(f'barrel{k}{lv}_body', [(0, -.5), (.36, -.5), (.42, 0), (.36, .5), (0, .5)], (0, 0, 0), oak, b, 20).rotation_euler = (0, PI / 2, 0)
            for s in (-.42, 0, .42): torus(f'barrel{k}{lv}_hoop{s}', .38 if s else .425, .015, (s * .95, 0, 0), M_blackmatte(), b, 20, 4, rot=(0, PI / 2, 0))
    for k in range(2): box(f'barrel_cradle{k}', (.8, .1, .1), (X1 - .55, -1.6 + k * 1.1, .05), oak, rt)
    # tasting table + chairs
    tb = node('table', rt, (0, -.6, 0))
    box('tb_top', (3.2, 1.0, .08), (0, 0, .76), mat('WC_TableTop', 0xffffff, 0, .4, tex='wood_oak_col.jpg', coat=.4), tb)
    for sx in (-1, 1): box(f'tb_leg{sx}', (.15, .8, .72), (sx * 1.3, 0, .36), M_walnut(), tb)
    for k in range(3):
        for s in (-1, 1): exec_chair(f'chair{k}{s}', rt, (-1.0 + k * 1.0, -.6 + s * .85, 0), 0 if s > 0 else PI, 0x5a3a24, 1.1)
    dec = node('decanter', tb, (-.3, 0, .8))
    lathe('dec_body', [(0, 0), (.13, 0), (.15, .05), (.1, .14), (.03, .22), (.03, .34), (0, .34)], (0, 0, 0), mat('WC_Crystal', 0xf4f8fa, 0, .02, transm=.95, alpha=.25), dec, 22)
    lathe('dec_wine', [(0, .005), (.125, .005), (.14, .05), (.1, .11), (0, .11)], (0, 0, 0), mat('WC_WineIn', 0x5a0a18, 0, .1, alpha=.9), dec, 20)
    gl_pos = [(-.9, .25), (-.1, .3), (.6, .25), (-.6, -.25), (.2, -.3), (1.0, -.25)]
    glasses = []
    for q, (x, y) in enumerate(gl_pos):
        lathe(f'glass{q}', [(0, 0), (.04, 0), (.005, .01), (.005, .12), (.045, .15), (.05, .23), (.047, .23), (.042, .16), (0, .135)], (x, y, .8), mat('WC_Crystal', 0xf4f8fa, 0, .02, transm=.95, alpha=.25), tb, 18)
        wi = cyl(f'glass{q}_wine', .04, .03, (x, y, .95), mat('WC_WineIn', 0x5a0a18, 0, .1, alpha=.9), tb, 14)
        glasses.append(wi)
    stream = node('pour_stream', tb, (.05, .3, 1.15))
    stick('stream_line', (0, 0, 0), (0, 0, -.2), .006, mat('WC_WineIn', 0x5a0a18, 0, .1, alpha=.9), stream, 6)
    stream.scale = OFF
    # humidor + cart
    hm = node('humidor', rt, (2.6, Y1 - .5, 0))
    box('hm_body', (1.0, .5, 1.8), (0, 0, .9), M_walnut(), hm)
    box('hm_glass', (.9, .02, 1.5), (0, -.26, 1.0), mat('WC_HumGlass', 0xd8c8a0, 0, .05, transm=.8, alpha=.3), hm)
    for z in (.5, .9, 1.3):
        for q in range(4): rbox(f'hm_box{z}{q}', (.2, .3, .08), (-.3 + q * .2, 0, z), mat('WC_CigarBox', 0x8a5a2a, 0, .5), hm, .01)
    ct = node('somm_cart', rt, (2.3, -2.2, 0))
    box('ct_top', (.8, .5, .03), (0, 0, .85), M_walnut(), ct)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'ct_leg{sx}{sy}', (sx * .36, sy * .22, .05), (sx * .36, sy * .22, .85), .015, mat('WC_Brass', 0xc8a050, 1, .3), ct, 6)
    lathe('ct_bucket', [(0, 0), (.1, 0), (.12, .22), (0, .2)], (.15, 0, .865), M_chrome(), ct, 16)
    cyl('ct_bottle', .037, .32, (.15, 0, 1.05), mat('WC_Wine3a0a14', 0x3a0a14, 0, .1, coat=1), ct, 10)
    # glass door at front
    dr = node('door', rt, (-.6, Y0 + .05, 0))
    box('door_frame', (1.4, .05, 2.2), (0, 0, 1.1), mat('WC_Iron', 0x1a1a1a, .6, .4), dr)
    box('door_glass', (1.2, .06, 2.0), (0, 0, 1.1), mat('WC_DoorGlass', 0xd8e0e0, 0, .05, transm=.9, alpha=.2), dr)
    sign('wc_plate', ['KURO CELLAR  1987'], 1.2, .2, (-.6, Y0 - .02, 2.45), (30, 26, 22), (220, 190, 120), rt, res=(800, 133), emit=.4)
    box('front_wall_l', (2.6, .15, 3.0), (-2.7, Y0, 1.5), brick, rt); box('front_wall_r', (3.4, .15, 3.0), (2.3, Y0, 1.5), brick, rt)
    lights = node('lights', rt)
    ch = node('chandelier', rt, (0, -.6, 2.6))
    torus('ch_ring', .6, .02, (0, 0, 0), M_blackmatte(), ch, 24, 6)
    stick('ch_chain', (0, 0, 0), (0, 0, .4), .01, M_blackmatte(), ch, 4)
    for q in range(8):
        a = q * PI / 4
        cyl(f'ch_candle{q}', .02, .12, (.6 * math.cos(a), .6 * math.sin(a), .06), mat('WC_Candle', 0xf4f0e0, 0, .6), ch, 8)
        sphere(f'ch_flame{q}', .025, (.6 * math.cos(a), .6 * math.sin(a), .15), glow('WC_Flame', 0xffb050, 40), lights, 6, 4).location = (.6 * math.cos(a), -.6 + .6 * math.sin(a), 2.75)
    for x in (-3, 3):
        for y in (-1.2, 1.2):
            if x == 3: continue
            sphere(f'sconce{x}{y}', .06, (x - .2 * (1 if x < 0 else -1) + .05, y, 1.9), glow('WC_Sconce', 0xffb050, 60), lights, 8, 6)
    for k in range(6): box(f'rack_led{k}', (.9, .02, .01), (-3.3 + k * .9, Y1 - .5, 2.15), glow('WC_RackLED', 0xffc890, 20), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(dec, 'pour', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.3, (-1.1, 0, 0)), (2.6, (-1.1, 0, 0)), (3.2, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(dec, 'pour', 'location', [(0, (-.3, 0, .8)), (.5, (-.3, 0, .8)), (1.3, (-.1, .1, 1.0)), (2.6, (-.1, .1, 1.0)), (3.2, (-.3, 0, .8)), (D_, (-.3, 0, .8))])
    clip(stream, 'pour', 'scale', [(0, OFF), (1.3, OFF), (1.35, (1, 1, 1)), (2.5, (1, 1, 1)), (2.55, OFF), (D_, OFF)])
    g1 = glasses[1]
    clip(g1, 'pour', 'scale', [(0, (1, 1, .2)), (1.35, (1, 1, .2)), (2.5, (1, 1, 1.6)), (D_, (1, 1, 1.6))])
    return rt

def stripes_tex(im, d):
    W, H_ = im.size
    for k in range(0, H_, 64): d.rectangle([0, k, W, k + 32], fill=(84, 150, 60)); d.rectangle([0, k + 32, W, k + 64], fill=(70, 132, 50))

def golf_hole(rt):
    xs = np.linspace(-40, 40, 81); ys = np.linspace(-30, 140, 171)
    N = noise2(len(xs), len(ys), 51, 4)
    X, Y = np.meshgrid(xs, ys); Z = (N - .5) * 2.0 + np.sin(Y / 30) * 1.0
    Z[np.abs(X) < 14] = -.03
    Z[np.hypot(X + 22, Y - 75) < 11] = -.12
    rough = mat('GH_Rough', 0xffffff, 0, .95, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8)
    grid_mesh('rough', xs, ys, Z - .05, rough, rt)
    fw_m = mat('GH_Fairway', 0xffffff, 0, .7, tex=_tex('gh_stripes.jpg', (256, 512), stripes_tex))
    fw = plane_uv('fairway', 24, 120, (0, 55, .02), fw_m, rt, rot=(-PI / 2, 0, 0))
    lathe('green', [(0, .06), (11, .06), (12, 0)], (2, 118, 0), mat('GH_Green', 0x5ab040, 0, .5, coat=.2), rt, 40)
    lathe('fringe', [(0, .03), (13, .03), (14.5, -.02)], (2, 118, 0), mat('GH_Fringe', 0x4a9a38, 0, .7), rt, 40)
    cyl('cup', .055, .1, (5, 121, .02), M_blackmatte(), rt, 16)
    stick('pin', (5, 121, 0), (5, 121, 2.3), .012, mat('GH_Pin', 0xf4f4f0, 0, .4), rt, 6)
    fl = node('flag', rt, (5, 121, 2.25))
    plane_uv('flag_cloth', .6, .4, (.3, 0, -.2), mat('GH_Flag', 0xd82a2a, 0, .7, double=True), fl)
    sand = mat('GH_Sand', 0xffffff, 0, .9, tex='sand_col.jpg', ntex='sand_nrm.jpg', nstr=1.0)
    for k, (x, y, sx, sy) in enumerate(((-10, 108, 6, 4), (14, 112, 5, 3.5), (9, 62, 7, 4))):
        sphere(f'bunker{k}', 1, (x, y, -.15), sand, rt, 24, 8, scale=(sx, sy, .25))
    cyl('pond', 10, .05, (-22, 75, -.06), mat('GH_Pond', 0x2a5a6a, 0, .03, coat=1, transm=.3), rt, 40)
    for q in range(6): sphere(f'fountain_jet{q}', .3, (-22, 75, .5 + q * .5), mat('GH_Spray', 0xffffff, 0, .3, alpha=.35), rt, 8, 6, scale=(1 + q * .3, 1 + q * .3, 1))
    # tee box
    tee = node('tee', rt, (0, -18, 0))
    box('tee_box', (10, 7, .1), (0, 0, .05), mat('GH_Tee', 0x5ab040, 0, .5), tee)
    for s in (-1, 1): sphere(f'tee_marker{s}', .12, (s * 2.5, 0, .15), mat('GH_Marker', 0xf4f4f0, 0, .4), tee, 10, 8)
    stick('washer_pole', (4.5, -2.5, 0), (4.5, -2.5, 1.0), .03, M_satin(), tee, 6)
    rbox('washer', (.2, .15, .25), (4.5, -2.5, 1.05), mat('GH_Washer', 0x2a6a3a, 0, .5), tee, .03)
    sign('gh_hole', ['HOLE 7  PAR 4  385m'], 1.6, .6, (-4.5, -2.5, .8), (30, 70, 40), (250, 240, 210), tee, res=(800, 300), emit=0)
    stick('gh_sign_post', (-4.5, -2.45, 0), (-4.5, -2.45, .5), .04, M_walnut(), tee, 6)
    # cart path + cart
    for k in range(30):
        y = -14 + k * 4.6; x = 16 + 2 * math.sin(k / 4)
        box(f'path{k}', (2.4, 4.7, .03), (x, y, .03), mat('GH_Path', 0x9a948a, 0, .8), rt, rot=(0, 0, .1 * math.cos(k / 4)))
    cart = node('cart', rt, (16, -8, 0))
    cm = mat('GH_Cart', 0xf4f4f0, 0, .3, coat=.6)
    rbox('cart_body', (1.3, 2.6, .5), (0, 0, .55), cm, cart, .1)
    rbox('cart_seat', (1.2, .6, .2), (0, .2, .9), mat('GH_CartSeat', 0x2a4a3a, 0, .6), cart, .06)
    rbox('cart_back', (1.2, .15, .5), (0, .5, 1.15), mat('GH_CartSeat', 0x2a4a3a, 0, .6), cart, .05)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'cart_post{sx}{sy}', (sx * .6, sy * .9 - .2, .8), (sx * .6, sy * .9 - .2, 2.0), .02, M_satin(), cart, 6)
    rbox('cart_roof', (1.4, 2.2, .06), (0, -.2, 2.0), mat('GH_CartRoof', 0x1a3a2a, 0, .5), cart, .03)
    box('cart_glass', (1.2, .02, .8), (0, -1.15, 1.45), mat('GH_CartGlass', 0xd8e8f0, 0, .02, transm=.9, alpha=.2), cart, rot=(.15, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'cart_wheel{sx}{sy}', .22, .18, (sx * .62, sy * .85, .22), M_blackmatte(), cart, 16, rot=(0, PI / 2, 0))
    for q in range(2):
        lathe(f'cart_bag{q}', [(0, 0), (.15, 0), (.16, .9), (0, .9)], (-.3 + q * .6, 1.25, .5), mat(f'GH_Bag{q}', (0x1a1a1a, 0xd82a2a)[q], 0, .5), cart, 14).rotation_euler = (-.35, 0, 0)
    # trees + clubhouse
    r = random.Random(11)
    for k in range(40):
        side = r.choice((-1, 1)); x = side * r.uniform(17, 36); y = r.uniform(-25, 135)
        if 13 < x < 20: continue
        if k % 3: pine(f'pine{k}', rt, (x, y, 0), r.uniform(8, 13), 0)
        else:
            g = node(f'maple{k}', rt, (x, y, 0))
            stick(f'maple{k}_t', (0, 0, 0), (0, 0, 3.5), .25, mat('GH_Bark', 0x5a4030, 0, .9), g, 8)
            sphere(f'maple{k}_c', 3.2, (0, 0, 5.5), mat(f'GH_Maple{k % 2}', (0xd84a1a, 0xe8a020)[k % 2], 0, .85), g, 14, 10, scale=(1, 1, .8))
    cbh = node('clubhouse', rt, (-30, -30, 0))
    box('cb_body', (24, 12, 7), (0, 0, 3.5), mat('GH_Club', 0xe8e0d0, 0, .6), cbh)
    box('cb_roof', (26, 14, .5), (0, 0, 7.3), mat('GH_ClubRoof', 0x3a3a3e, 0, .5), cbh)
    box('cb_glass', (20, .05, 4), (0, 6.02, 3), mat('GH_ClubGlass', 0x3a5a6a, .3, .05, coat=1), cbh)
    sign('gh_club', ['KURO COUNTRY CLUB'], 8, 1.0, (0, 6.07, 6.2), (232, 224, 208), (30, 60, 40), cbh, rot=(0, 0, PI), res=(1200, 150), emit=0)
    ball = node('ball', rt, (1.0, 117.2, .1))
    sphere('ball_mesh', .021, (0, 0, 0), mat('GH_Ball', 0xf8f8f8, 0, .3, coat=.6), ball, 12, 10)
    D_ = 4.0
    clip(fl, 'flag', 'rotation_euler', [(t, (0, 0, .3 * math.sin(t * 3))) for t in [i * .25 for i in range(17)]])
    clip(cart, 'cart', 'location', [(t, (16 + 2 * math.sin((-8 + t * 6 + 14) / 4.6 / 4), -8 + t * 6, 0)) for t in [i * .5 for i in range(9)]], linear=True)
    clip(ball, 'putt', 'location', [(0, (1.0, 117.2, .1)), (.3, (1.0, 117.2, .1)), (2.4, (4.95, 120.95, .1)), (2.6, (5.0, 121.0, .03)), (D_, (5.0, 121.0, .03))])
    return rt

for f in (wine_cellar, golf_hole): f.keep_origin = True
ASSETS = {'ka_set_wine_cellar': wine_cellar, 'ka_set_golf_hole': golf_hole}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
