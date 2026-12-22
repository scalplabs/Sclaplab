"""Props HD batch 3: bank vault door (open: wheel spins, bolts retract, door swings), cash case (open), watch winder (wind),
dartboard (throw), passport set (open), dessert tower, patbingsu, cosmetics set (lipstick twist-up, compact opens),
tablet + stylus (draw), smartwatch (wake), air fryer (open: basket slides out), yoga mat (unroll).
run: python3 a_props_hd3.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONTR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'

# ---------------------------------------------------------------- generated textures (generic, no real brands or currency)
def _tex(name, size, draw):
    p = os.path.join(TEX, name)
    if not os.path.exists(p):
        im = Image.new('RGB', size, (255, 255, 255)); draw(im, ImageDraw.Draw(im)); im.save(p, quality=92)
    return name

def _bill(im, d):
    W, H = im.size
    d.rectangle([0, 0, W, H], fill=(238, 212, 150))
    for i in range(0, W, 5): d.line([(i, 0), (i - 160, H)], fill=(228, 198, 132))
    d.rectangle([14, 14, W - 14, H - 14], outline=(150, 96, 40), width=7)
    for k in range(16): d.ellipse([W * .6 - k * 8, H * .5 - 140 + k * 4, W * .6 + 170 - k * 3, H * .5 + 140 - k * 4], outline=(206, 160, 96), width=2)
    d.ellipse([W * .7, H * .2, W * .88, H * .8], fill=(228, 196, 130), outline=(150, 96, 40), width=4)
    f = ImageFont.truetype(FONT, 96); f2 = ImageFont.truetype(FONT, 44)
    d.text((60, 46), '50000', font=f, fill=(120, 70, 30)); d.text((60, H - 150), 'KURO BANK', font=f2, fill=(120, 70, 30))

def _band(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(246, 244, 236))
    f = ImageFont.truetype(FONT, 40); d.text((40, 20), 'KURO BANK  1,000,000', font=f, fill=(40, 60, 120))

def _boarding(im, d):
    W, H = im.size
    d.rectangle([0, 0, W, H], fill=(250, 250, 248)); d.rectangle([0, 0, W, 90], fill=(20, 52, 110)); d.rectangle([W * .72, 0, W * .725, H], fill=(200, 200, 200))
    f = ImageFont.truetype(FONT, 54); f2 = ImageFont.truetype(FONTR, 30); f3 = ImageFont.truetype(FONT, 110); fm = ImageFont.truetype(MONO, 34)
    d.text((30, 18), 'BOARDING PASS', font=f, fill=(255, 255, 255)); d.text((W * .74, 22), 'KURO AIR', font=f2, fill=(255, 255, 255))
    d.text((30, 120), 'ICN', font=f3, fill=(20, 52, 110)); d.text((330, 150), '->', font=f, fill=(120, 120, 120)); d.text((430, 120), 'CDG', font=f3, fill=(20, 52, 110))
    for i, (k, v) in enumerate((('FLIGHT', 'KR 2027'), ('GATE', '27'), ('SEAT', '3A'), ('BOARDING', '13:40'))):
        d.text((30 + i * 170, 290), k, font=f2, fill=(120, 120, 120)); d.text((30 + i * 170, 330), v, font=fm, fill=(20, 20, 20))
    rnd = random.Random(4); x = 30
    while x < 680:
        w = rnd.choice((2, 3, 5)); d.rectangle([x, 420, x + w, 490], fill=(0, 0, 0)); x += w + rnd.choice((2, 3, 4))
    d.text((W * .75, 130), 'ICN-CDG', font=fm, fill=(20, 20, 20)); d.text((W * .75, 190), 'SEAT 3A', font=fm, fill=(20, 20, 20))
    for yy in range(300, 480, 14): d.rectangle([W * .75, yy, W * .75 + 200 * random.Random(yy).random(), yy + 8], fill=(0, 0, 0))

def _tablet(im, d):
    W, H = im.size
    for y in range(H): d.line([(0, y), (W, y)], fill=(250 - y // 12, 244 - y // 14, 236 - y // 10))
    d.rectangle([0, 0, W, 48], fill=(40, 40, 46))
    for i, c in enumerate(((230, 70, 60), (240, 170, 40), (60, 160, 90), (50, 110, 220), (30, 30, 30))): d.ellipse([20 + i * 52, 8, 52 + i * 52, 40], fill=c)
    # a sketched KURO-style character
    d.ellipse([360, 160, 640, 440], outline=(30, 30, 30), width=8); d.ellipse([430, 260, 470, 300], fill=(30, 30, 30)); d.ellipse([530, 260, 570, 300], fill=(30, 30, 30))
    d.arc([440, 300, 560, 390], 20, 160, fill=(30, 30, 30), width=7)
    d.line([(500, 440), (500, 520)], fill=(30, 30, 30), width=8); d.line([(380, 600), (500, 520), (620, 600)], fill=(30, 30, 30), width=8)
    d.line([(420, 480), (500, 480), (580, 470)], fill=(230, 70, 60), width=10)
    for k in range(40): d.line([(700 + k * 6, 200 + int(40 * math.sin(k / 4))), (706 + k * 6, 200 + int(40 * math.sin((k + 1) / 4)))], fill=(50, 110, 220), width=6)

def _watchface(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(0, 0, 0))
    f = ImageFont.truetype(FONT, 150); f2 = ImageFont.truetype(FONTR, 40)
    d.text((W / 2, H * .42), '10:09', font=f, fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, H * .66), 'TUE 22', font=f2, fill=(255, 140, 60), anchor='mm')
    for i, c in enumerate(((255, 50, 90), (120, 255, 60), (40, 210, 255))):
        d.arc([60 + i * 28, 60 + i * 28, W - 60 - i * 28, H - 60 - i * 28], -90, -90 + 260 - i * 60, fill=c, width=16)

def _fryer_disp(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(8, 8, 10))
    f = ImageFont.truetype(FONT, 90); f2 = ImageFont.truetype(FONTR, 34)
    d.text((W / 2, H * .45), '200°C', font=f, fill=(255, 150, 40), anchor='mm'); d.text((W / 2, H * .78), '12:00', font=f2, fill=(255, 255, 255), anchor='mm')

def _uvfit(ob, axis='z'):
    """map the object's bbox to 0..1 looking down -axis"""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.verify()
    vs = [v.co for v in bm.verts]
    if axis == 'z': ax = (0, 1)
    elif axis == 'y': ax = (0, 2)
    else: ax = (1, 2)
    lo = [min(v[a] for v in vs) for a in ax]; hi = [max(v[a] for v in vs) for a in ax]
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = tuple((l.vert.co[a] - lo[i]) / (hi[i] - lo[i] + 1e-9) for i, a in enumerate(ax))
    bm.to_mesh(me); bm.free()

# ================================================================ 1. bank vault door
def vault_door(rt):
    steel = mat('VD_Steel', 0xb9bec6, 1, .3, rtex='brushed_rgh.jpg')
    dark = mat('VD_DarkSteel', 0x3a3d42, .9, .35, rtex='rough_metal.jpg')
    conc = mat('VD_Concrete', 0xffffff, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg')
    R, H0 = .85, 1.05
    # wall with round opening
    wall = box('wall', (3.0, .5, 2.6), (0, .25, 1.3), conc, rt)
    cut = cyl('wall_hole', R + .02, .8, (0, .7, H0), None, rt, 96, rot=(math.pi / 2, 0, 0))
    boolean(wall, [cut]); uv_box(wall, 1.2)
    ring = lathe('frame_ring', [(R + .02, -.27), (R + .2, -.27), (R + .22, -.25), (R + .22, .25), (R + .02, .25)], (0, .25, H0), steel, rt, 96, close_top=False, close_bot=False)
    ring.rotation_euler = (math.pi / 2, 0, 0)
    # interior: deposit-box room
    room = MB()
    room.box((2.6, .05, 2.4), (0, 1.9, 1.2), 0); room.box((2.6, 1.7, .05), (0, 1.05, 0), 0); room.box((2.6, 1.7, .05), (0, 1.05, 2.4), 0)
    room.box((.05, 1.7, 2.4), (-1.3, 1.05, 1.2), 0); room.box((.05, 1.7, 2.4), (1.3, 1.05, 1.2), 0)
    for i in range(12):
        for j in range(9):
            x = -1.1 + i * .2; z = .25 + j * .22
            room.box((.19, .02, .21), (x, 1.87, z), 1)
            room.box((.04, .02, .012), (x, 1.85, z), 2)
    room.done('vault_room', [dark, mat('VD_Boxes', 0xc5a35a, 1, .35, rtex='rough_metal.jpg'), M_chrome()], rt, uv=1.0)
    l = cyl('vault_light', .25, .02, (0, 1.2, 2.37), M_glow('VD_Lamp', 0xfff2dc, 6), rt, 32)
    # hinge (column on the right) + door
    hx = R + .14
    for z in (H0 - .55, H0 + .55): cyl(f'hinge_knuckle{z}', .09, .28, (hx, -.08, z - .14), steel, rt, 40)
    hg = node('hinge', rt, (hx, -.08, H0))
    door = node('door', hg, (-hx, .08, 0))
    prof = [(0, -.2), (R - .01, -.2), (R - .01, -.05), (R - .06, -.04), (R - .06, .02), (R - .2, .04), (R - .22, .08), (.3, .1), (.28, .14), (0, .14)]
    d = lathe('door_body', prof, (0, 0, 0), steel, door, 128, angle=20); d.rotation_euler = (math.pi / 2, 0, 0)
    for k in range(3):
        torus(f'door_ring{k}', R - .25 - k * .14, .008, (0, -.09 - k * .005, 0), dark, door, 96, 8, (math.pi / 2, 0, 0))
    # rivets around the face
    for i in range(36):
        a = 2 * math.pi * i / 36
        sphere(f'rivet{i}', .016, (math.cos(a) * (R - .1), -.042, math.sin(a) * (R - .1)), steel, door, 12, 8)
    # locking bolts (retract into the door)
    bolts = []
    for i in range(10):
        a = 2 * math.pi * i / 10 + math.pi / 10
        b = node(f'bolt{i}', door, (math.cos(a) * (R - .04), .0, math.sin(a) * (R - .04)), (0, -a, 0))
        cyl(f'bolt_rod{i}', .045, .16, (0, 0, 0), M_chrome(), b, 24, rot=(0, math.pi / 2, 0))
        bolts.append((b, a))
    # wheel handle + combination dial
    wh = node('wheel', door, (0, -.17, 0))
    cyl('wheel_hub', .1, .08, (0, .0, 0), steel, wh, 48, rot=(math.pi / 2, 0, 0), bev=.01)
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        e = Vector((math.cos(a) * .38, 0, math.sin(a) * .38))
        stick(f'spoke{k}', (0, -.04, 0), tuple(e + Vector((0, -.04, 0))), .025, steel, wh, 20)
        sphere(f'spoke_knob{k}', .045, tuple(e + Vector((0, -.04, 0))), M_chrome(), wh, 24, 12)
    dl = node('dial', door, (0, -.17, .48))
    cyl('dial_ring', .09, .03, (0, 0, 0), steel, dl, 64, rot=(math.pi / 2, 0, 0))
    knurl('dial_knurl', .092, .02, (0, -.005, 0), dark, dl, 96, .003, (math.pi / 2, 0, 0))
    for i in range(20):
        a = 2 * math.pi * i / 20
        box(f'dial_tick{i}', (.004, .003, .015 if i % 5 == 0 else .008), (math.cos(a) * .07, -.032, math.sin(a) * .07), mat('VD_Tick', 0xffffff, 0, .5), dl, rot=(0, -a + math.pi / 2, 0))
    text_mesh('maker_plate', 'KURO VAULT CO.', .045, (0, -.072, -.5), dark, door, .003)
    D = 6.0
    clip(dl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 2.6, 0)), (.9, (0, -1.4, 0)), (1.3, (0, .9, 0)), (D, (0, .9, 0))])
    clip(wh, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.4, (0, 0, 0)), (2.8, (0, 6.0, 0)), (D, (0, 6.0, 0))])
    for b, a in bolts:
        p0 = b.location.copy(); p1 = p0 - Vector((math.cos(a), 0, math.sin(a))) * .14
        clip(b, 'open', 'location', [(0, tuple(p0)), (2.2, tuple(p0)), (3.0, tuple(p1)), (D, tuple(p1))])
    clip(hg, 'open', 'rotation_euler', [(0, (0, 0, 0)), (3.1, (0, 0, 0)), (5.4, (0, 0, 1.75)), (D, (0, 0, 1.75))])

# ================================================================ 2. cash case
def cash_case(rt):
    alu = mat('CC_Alu', 0xd2d6dc, 1, .22, rtex='brushed_rgh.jpg')
    foam = mat('CC_Foam', 0x151515, 0, .95, ntex='sponge_nrm.jpg', nstr=.8)
    bill = mat('CC_Bill', 0xffffff, 0, .65, tex=_tex('hd_bill50k_col.jpg', (1024, 480), _bill))
    edge = mat('CC_BillEdge', 0xe8cc8c, 0, .8, ntex='paper_old_col.jpg', nstr=.2)
    band = mat('CC_Band', 0xffffff, 0, .6, tex=_tex('hd_band_col.jpg', (600, 90), _band))
    W, Dp, H = .46, .33, .09
    # shell: tray (open box) made of walls so the cash is visible
    tray = MB()
    tray.box((W, Dp, .008), (0, 0, .004), 0)
    for sx in (-1, 1): tray.box((.008, Dp, H), (sx * (W / 2 - .004), 0, H / 2), 0)
    for sy in (-1, 1): tray.box((W, .008, H), (0, sy * (Dp / 2 - .004), H / 2), 0)
    tray.done('tray', [alu], rt, uv=.3, bev=.002)
    for sx in (-1, 1):
        for sy in (-1, 1): sphere(f'corner{sx}{sy}', .012, (sx * (W / 2 - .002), sy * (Dp / 2 - .002), .006), M_chrome(), rt, 16, 8)
    # ribs on the outside of tray
    for k in range(6): box(f'tray_rib{k}', (W + .002, .004, .004), (0, -Dp / 2 - .001, .012 + k * .013), alu, rt)
    rbox('foam_bed', (W - .02, Dp - .02, .02), (0, 0, .018), foam, rt, .004)
    # 5 x 4 bundles of notes, each with paper band
    bw, bd, bh = .075, .155 / 2 * 1.0, .022
    for i in range(5):
        for j in range(2):
            x = -.17 + i * .085; y = -.075 + j * .15
            st = node(f'bundle{i}{j}', rt, (x, y, .028))
            body = box(f'bundle_body{i}{j}', (bw, .145, bh), (0, 0, bh / 2), edge, st)
            top = box(f'bundle_top{i}{j}', (bw, .145, .0006), (0, 0, bh + .0003), bill, st)
            top.rotation_euler = (0, 0, math.pi / 2); top.scale = (.145 / bw, bw / .145, 1)
            uv_box(top, 1.0); _uvfit(top, 'z')
            rbox(f'band{i}{j}', (bw + .002, .03, bh + .002), (0, 0, bh / 2), band, st, .0006, 1)
            for k in range(5): box(f'leaf{i}{j}{k}', (bw - .002, .144, .0005), (random.Random(i * 7 + j + k).uniform(-.001, .001), 0, .002 + k * .0045), mat('CC_Leaf', 0xf2dcaa, 0, .8), st)
    # lid hinged at back
    lid = node('lid', rt, (0, Dp / 2, H))
    lmb = MB()
    lmb.box((W, Dp, .008), (0, -Dp / 2, .03), 0)
    for sx in (-1, 1): lmb.box((.008, Dp, .03), (sx * (W / 2 - .004), -Dp / 2, .015), 0)
    for sy in (-1, 1): lmb.box((W, .008, .03), (0, -Dp / 2 + sy * (Dp / 2 - .004), .015), 0)
    lmb.done('lid_shell', [alu], lid, uv=.3, bev=.002)
    rbox('lid_foam', (W - .02, Dp - .02, .02), (0, -Dp / 2, .018), foam, lid, .004)
    for k in range(7): box(f'lid_rib{k}', (W - .03, .006, .004), (0, -Dp / 2 - .12 + k * .04, .036), alu, lid)
    # handle, latches with combo wheels
    for sx in (-1, 1): rbox(f'handle_mount{sx}', (.025, .02, .02), (sx * .065, -Dp / 2 - .01, H - .02), M_blackgloss(), rt, .004)
    tube('handle', bezier_pts([(-.065, -Dp / 2 - .02, H - .02), (-.065, -Dp / 2 - .06, H - .02), (.065, -Dp / 2 - .06, H - .02), (.065, -Dp / 2 - .02, H - .02)], 20), .011, M_blackgloss(), rt, 14)
    latches = []
    for sx in (-1, 1):
        rbox(f'latch_body{sx}', (.06, .012, .035), (sx * .16, -Dp / 2 - .006, H - .015), M_chrome(), rt, .003)
        for k in range(3): cyl(f'combo{sx}{k}', .006, .008, (sx * .16 - .012 + k * .012 - .004, -Dp / 2 - .012, H - .02), M_blackgloss(), rt, 16, rot=(0, math.pi / 2, 0))
        lt = node(f'latch{sx}', rt, (sx * .16, -Dp / 2 - .012, H - .002))
        rbox(f'latch_flap{sx}', (.04, .006, .03), (0, 0, .012), M_chrome(), lt, .003)
        latches.append(lt)
    D = 2.4
    for lt in latches: clip(lt, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.6, (1.4, 0, 0)), (D, (1.4, 0, 0))])
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.8, (-1.85, 0, 0)), (D, (-1.85, 0, 0))])
    rest(2.4)

# ================================================================ 3. watch winder
def _watch(name, parent, loc, rot, dial_col, gold=False):
    w = node(name, parent, loc, rot)
    case_m = M_gold() if gold else mat('WW_Steel', 0xdfe2e6, 1, .15)
    lathe(name + '_case', [(0, -.006), (.019, -.006), (.0205, -.002), (.0205, .004), (.019, .006), (0, .006)], (0, 0, 0), case_m, w, 64).rotation_euler = (math.pi / 2, 0, 0)
    torus(name + '_bezel', .0185, .0018, (0, -.0062, 0), case_m, w, 64, 8, (math.pi / 2, 0, 0))
    cyl(name + '_dial', .0172, .0006, (0, -.0058, 0), mat(name + '_DialM', dial_col, .3, .25), w, 64, rot=(math.pi / 2, 0, 0))
    for i in range(12):
        a = 2 * math.pi * i / 12
        box(f'{name}_idx{i}', (.0012, .0008, .0035 if i % 3 else .005), (math.sin(a) * .0145, -.0066, math.cos(a) * .0145), case_m, w, rot=(0, a, 0))
    for (ln, wd, a) in ((.011, .0011, math.radians(-60)), (.015, .0008, math.radians(50))):
        box(f'{name}_hand{ln}', (wd, .0006, ln), (math.sin(a) * ln / 2, -.0072, math.cos(a) * ln / 2), case_m, w, rot=(0, a, 0))
    cyl(name + '_crystal', .0175, .0015, (0, -.0065, 0), mat('WW_Sapphire', 0xffffff, 0, 0, transm=1, ior=1.77), w, 64, rot=(math.pi / 2, 0, 0))
    cyl(name + '_crown', .0025, .004, (.0205, 0, 0), case_m, w, 16, rot=(0, math.pi / 2, 0))
    # bracelet wrapped around the pillow (ellipse in the xz-plane behind the case)
    for i in range(34):
        t = .08 + .84 * i / 33; a = math.pi * 2 * t - math.pi / 2
        p = Vector((0, .018 - .018 * math.cos(2 * math.pi * t) - .0, 0))
        y = .03 * (1 - math.cos(2 * math.pi * t)) / 2 * 1.4
        z = .032 * math.sin(2 * math.pi * t) * -1
        link = box(f'{name}_link{i}', (.018, .0035, .0045), (0, .006 + y, z), case_m, w)
        link.rotation_euler = (-2 * math.pi * t + (0 if t < .5 else 0), 0, 0)
        bevel(link, .0006, 1)
    return w

def watch_winder(rt):
    lac = mat('WW_Lacquer', 0x1a0d08, 0, .12, coat=1, tex='wood_walnut_col.jpg')
    suede = mat('WW_Suede', 0x8a6a4a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=.8)
    W, Dp, H = .32, .19, .19
    sh = MB()
    sh.box((W, Dp, .015), (0, 0, .0075), 0); sh.box((W, .015, H), (0, Dp / 2 - .0075, H / 2), 0)
    for sx in (-1, 1): sh.box((.015, Dp, H), (sx * (W / 2 - .0075), 0, H / 2), 0)
    sh.box((W, .015, .05), (0, -Dp / 2 + .0075, .025), 0)
    sh.done('box_shell', [lac], rt, uv=.3, bev=.003)
    rbox('inner_lining', (W - .03, Dp - .03, .004), (0, 0, .017), suede, rt, .001)
    lid = node('lid', rt, (0, Dp / 2, H))
    rbox('lid_frame', (W, Dp, .02), (0, -Dp / 2, .01), lac, lid, .004)
    rbox('lid_glass', (W - .04, Dp - .04, .022), (0, -Dp / 2, .01), M_glass(), lid, .002)
    rbox('plaque', (.06, .002, .014), (0, -Dp / 2 - .0005, .03), M_gold(), rt, .0006)
    text_mesh('plaque_txt', 'KURO', .008, (0, -Dp / 2 - .0018, .027), M_blackgloss(), rt, .0002)
    # two rotating cradles
    pills = []
    for k, sx in enumerate((-1, 1)):
        rotor = node(f'rotor{k}', rt, (sx * .072, .0, .11))
        cyl(f'drum{k}', .055, .02, (0, .02, 0), M_blackgloss(), rotor, 64, rot=(math.pi / 2, 0, 0))
        torus(f'drum_ring{k}', .055, .002, (0, .0, 0), M_chrome(), rotor, 64, 6, (math.pi / 2, 0, 0))
        pl = rbox(f'pillow{k}', (.05, .04, .065), (0, -.005, 0), suede, rotor, .015, 4)
        _watch(f'watch{k}', rotor, (0, -.03, 0), (0, 0, 0), [0x0d2a5a, 0x101010][k], gold=(k == 1))
        pills.append(rotor)
    D = 4.0
    for k, r in enumerate(pills):
        clip(r, 'wind', 'rotation_euler', spin_keys(D, 1, (0, 0, 0), 1, 1 if k else -1), linear=True)

# ================================================================ 4. dartboard + darts
def dartboard(rt):
    blk = mat('DB_Black', 0x141414, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.5)
    cream = mat('DB_Cream', 0xe9dcc0, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.5)
    red = mat('DB_Red', 0xc0161c, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=1.2)
    grn = mat('DB_Green', 0x0e7a34, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=1.2)
    wire = M_satin()
    bd = node('board', rt, (0, 0, 1.73), (math.pi / 2, 0, 0))   # board faces -y, centre at 1.73 m
    rings = [(0, .00635, None), (.00635, .016, None), (.016, .099, 'S'), (.099, .107, 'T'), (.107, .162, 'S'), (.162, .17, 'D')]
    for (r0, r1, kind) in rings:
        if kind is None:
            m = red if r1 < .007 else grn
            lathe(f'bull{r1}', [(r0, .0), (r1, .0), (r1, .012), (r0, .012)] if r0 else [(0, 0), (r1, 0), (r1, .012), (0, .012)], (0, 0, 0), m, bd, 48)
            continue
        for k in range(20):
            a0 = 2 * math.pi * (k - .5) / 20 + math.pi / 2; a1 = 2 * math.pi * (k + .5) / 20 + math.pi / 2
            n = 6; vs, fs = [], []
            for i in range(n + 1):
                a = a0 + (a1 - a0) * i / n
                for rr in (r0, r1):
                    for z in (0, .012): vs.append((math.cos(a) * rr, math.sin(a) * rr, z))
            for i in range(n):
                b = i * 4; c = b + 4
                fs += [(b + 1, b + 3, c + 3, c + 1), (b, c, c + 2, b + 2), (b + 2, c + 2, c + 3, b + 3), (b, b + 1, c + 1, c)]
            fs += [(0, 2, 3, 1), (n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2)]
            even = (k % 2 == 0)
            m = (blk if even else cream) if kind == 'S' else (red if even else grn)
            mesh_obj(f'seg{kind}{r0}_{k}', vs, fs, m, bd)
    # spider wire: rings + radial wires
    for r in (.00635, .016, .099, .107, .162, .17):
        torus(f'wire_ring{r}', r, .0007, (0, 0, .0125), wire, bd, 96, 6)
    for k in range(20):
        a = 2 * math.pi * (k - .5) / 20 + math.pi / 2
        stick(f'wire_rad{k}', (math.cos(a) * .016, math.sin(a) * .016, .0125), (math.cos(a) * .17, math.sin(a) * .17, .0125), .0006, wire, bd, 6)
    lathe('surround', [(.17, 0), (.225, 0), (.226, .015), (.17, .013)], (0, 0, 0), blk, bd, 96)
    order = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
    for k, nmb in enumerate(order):
        a = -2 * math.pi * k / 20 + math.pi / 2
        text_mesh(f'num{nmb}', str(nmb), .022, (math.cos(a) * .195, math.sin(a) * .195 - .008, .016), mat('DB_Num', 0xf2f2f2, .8, .3), bd, .001, (0, 0, 0))
    # cabinet (open doors)
    cab = MB()
    cab.box((.56, .06, .02), (0, .05, 1.73 + .28), 0); cab.box((.56, .06, .02), (0, .05, 1.73 - .28), 0)
    for sx in (-1, 1): cab.box((.02, .06, .58), (sx * .28, .05, 1.73), 0)
    cab.box((.56, .01, .58), (0, .08, 1.73), 0)
    cab.done('cabinet', [M_walnut()], rt, uv=.5)
    for sx in (-1, 1):
        dr = node(f'cab_door{sx}', rt, (sx * .29, .02, 1.73), (0, 0, sx * 1.9))
        rbox(f'door_panel{sx}', (.28, .02, .58), (-sx * .14, 0, 0), M_walnut(), dr, .004)
        for i, sc in enumerate(('T1', 'T2')): text_mesh(f'chalk{sx}{i}', ('301', '187')[i] if sx < 0 else ('KURO', 'ME')[i], .04, (-sx * .14, -.011, .12 - i * .08), mat('DB_Chalk', 0xf4f4f0, 0, .9), dr, .0005)
        rbox(f'chalkboard{sx}', (.22, .004, .4), (-sx * .14, -.0105, 0), mat('DB_Board', 0x1e2a22, 0, .9), dr, .002)
    # darts: two stuck, one flying in
    def dart(name, parent, loc, rot):
        d = node(name, parent, loc, rot)
        stick(name + '_point', (0, 0, 0), (0, -.032, 0), .0012, M_satin(), d, 8)
        lathe(name + '_barrel', [(.0015, 0), (.0034, .004), (.0036, .03), (.0026, .04), (.0018, .042)], (0, -.032, 0), mat('DB_Tungsten', 0x6a6f78, 1, .3), d, 24).rotation_euler = (math.pi / 2, 0, 0)
        stick(name + '_shaft', (0, -.073, 0), (0, -.11, 0), .0017, mat('DB_Shaft', 0x111111, 0, .3), d, 8)
        for k in range(4):
            fl = box(f'{name}_flight{k}', (.02, .035, .0005), (0, -.1, 0), mat('DB_Flight', [0xd61a1f, 0xffd23a][k % 2], 0, .4, double=True), d)
            fl.rotation_euler = (0, k * math.pi / 2, 0); fl.location = (math.cos(k * math.pi / 2) * .01, -.1, math.sin(k * math.pi / 2) * .01)
        return d
    dart('dart_a', rt, (.003, -.012, 1.73 + .006), (.06, 0, .04))
    dart('dart_b', rt, (-.05, -.012, 1.73 + .1), (.1, 0, -.05))
    fly = dart('dart_c', rt, (.06, -.012, 1.73 - .04), (.05, 0, .02))
    D = 1.2
    clip(fly, 'throw', 'location', [(0, (.2, -2.4, 1.6)), (.45, (.06, -.012, 1.73 - .04)), (D, (.06, -.012, 1.73 - .04))])
    clip(fly, 'throw', 'rotation_euler', [(0, (-.2, 2.0, .02)), (.45, (.05, 0, .02)), (.5, (.09, 0, .02)), (.56, (.04, 0, .02)), (D, (.05, 0, .02))])
    rest(1.2)

# ================================================================ 5. passport set
def passport_set(rt):
    navy = mat('PP_Cover', 0x14234a, 0, .55, ntex='leather_black_nrm.jpg', nstr=.8)
    gold = mat('PP_Foil', 0xd8b25a, 1, .25)
    W, Hh = .088, .125
    pp = node('passport', rt, (0, 0, 0), (0, 0, .15))
    rbox('back_cover', (W, Hh, .002), (W / 2, 0, .001), navy, pp, .0008, 1)
    rbox('pages', (W - .004, Hh - .004, .006), (W / 2, 0, .005), mat('PP_Pages', 0xece6d6, 0, .8, ntex='paper_old_col.jpg', nstr=.1), pp, .0006, 1)
    cv = node('front_cover', pp, (0, 0, .0085))
    rbox('front_cover_mesh', (W, Hh, .002), (W / 2, 0, .001), navy, cv, .0008, 1)
    text_mesh('cv_t1', 'REPUBLIC OF KUROLAND', .0055, (W / 2, .045, .0021), gold, cv, .0002, (0, 0, 0))
    text_mesh('cv_t2', 'PASSPORT', .008, (W / 2, -.04, .0021), gold, cv, .0002, (0, 0, 0))
    torus('cv_emblem', .012, .0012, (W / 2, .005, .0022), gold, cv, 48, 6)
    for k in range(8):
        a = 2 * math.pi * k / 8
        sphere(f'cv_petal{k}', .004, (W / 2 + math.cos(a) * .006, .005 + math.sin(a) * .006, .0022), gold, cv, 10, 6, (1, .5, .2))
    rbox('cv_chip', (.012, .008, .0003), (W / 2, -.055, .0021), gold, cv, .0002, 1)
    # opened page shows photo + MRZ lines (visible when cover opens)
    rbox('photo', (.025, .032, .0004), (.02, .02, .0083), mat('PP_Photo', 0x8a9aaa, 0, .6), pp, .0002, 1)
    for i in range(2): rbox(f'mrz{i}', (.075, .004, .0003), (W / 2, -.045 - i * .008, .0083), mat('PP_MRZ', 0x2a2a2a, 0, .7), pp, .0001, 1)
    for i in range(5): rbox(f'field{i}', (.04, .0025, .0003), (.06, .03 - i * .009, .0083), mat('PP_Field', 0x4a4a5a, 0, .7), pp, .0001, 1)
    # boarding pass tucked under
    bp = mat('PP_Boarding', 0xffffff, 0, .7, tex=_tex('hd_boarding_col.jpg', (1024, 512), _boarding))
    b = box('boarding_pass', (.2, .1, .0004), (.04, -.07, .0002), bp, rt, rot=(0, 0, -.12)); _uvfit(b, 'z')
    # leather luggage tag + strap
    rbox('tag', (.06, .1, .004), (-.11, .02, .002), M_leather('brown'), rt, .003, 2)
    rbox('tag_window', (.045, .06, .0006), (-.11, .015, .0043), M_glass(), rt, .0003, 1)
    rbox('tag_card', (.044, .058, .0004), (-.11, .015, .0041), M_paper(), rt, .0002, 1)
    text_mesh('tag_name', 'KURO', .008, (-.11, .02, .0047), M_blackgloss(), rt, .0002, (0, 0, 0))
    tube('tag_strap', bezier_pts([(-.11, .07, .003), (-.11, .11, .003), (-.07, .15, .003), (-.02, .14, .003)], 16), .004, M_leather('brown'), rt, 8).scale = (1, 1, .35)
    torus('tag_ring', .006, .001, (-.11, .066, .0045), M_brass(), rt, 20, 6)
    # pen
    stick('pen', (.08, .1, .005), (.2, .06, .005), .0045, M_blackgloss(), rt, 20)
    stick('pen_clip', (.17, .07, .0095), (.195, .062, .0095), .0009, M_chrome(), rt, 6)
    D = 1.6
    clip(cv, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.1, (0, -2.9, 0)), (D, (0, -2.9, 0))])

# ================================================================ 6. dessert tower
def dessert_tower(rt):
    g = M_gold(); por = mat('DT_Porcelain', 0xf7f5f0, 0, .12, coat=.6)
    # three plates on a central rod with a loop handle
    for k, (z, r) in enumerate(((.02, .16), (.17, .125), (.3, .095))):
        lathe(f'plate{k}', [(0, 0), (r * .5, 0), (r, .012), (r * 1.02, .018), (r * .98, .018), (r * .5, .006), (0, .006)], (0, 0, z), por, rt, 64)
        torus(f'plate_rim{k}', r * 1.0, .0015, (0, 0, z + .018), g, rt, 64, 6)
    stick('rod', (0, 0, 0), (0, 0, .4), .006, g, rt, 16)
    torus('handle', .025, .004, (0, 0, .43), g, rt, 32, 8, (math.pi / 2, 0, 0))
    lathe('foot', [(0, 0), (.05, 0), (.04, .02), (.008, .025), (0, .025)], (0, 0, 0), g, rt, 48)
    rnd = random.Random(11)
    # macarons on top tier
    cols = [0xf2a6c2, 0xa6d8b8, 0xf6e08a, 0xc8b2e8, 0xf4c49a]
    for i in range(6):
        a = 2 * math.pi * i / 6; x, y = math.cos(a) * .058, math.sin(a) * .058
        mc = node(f'macaron{i}', rt, (x, y, .307), (0, rnd.uniform(-.2, .2), a))
        sm = mat(f'DT_Shell{i % 5}', cols[i % 5], 0, .55, ntex='concrete_nrm.jpg', nstr=.25)
        for zz, sgn in ((.0, 1), (.016, -1)):
            lathe(f'mac_shell{i}{zz}', [(0, 0), (.019, 0), (.0205, .003), (.02, .006), (.014, .009), (0, .0095)] if sgn > 0 else [(0, .0095), (.014, .0095), (.02, .0065), (.0205, .0035), (.019, .0005), (0, 0)], (0, 0, zz if sgn > 0 else zz - .0095 + .0095), sm, mc, 40)
        cyl(f'mac_feet{i}', .0195, .003, (0, 0, .0085), mat(f'DT_Feet{i % 5}', cols[i % 5], 0, .9, ntex='sponge_nrm.jpg', nstr=1.0), mc, 40)
        cyl(f'mac_fill{i}', .017, .005, (0, 0, .011), mat('DT_Ganache', 0xfdf3e4, 0, .4), mc, 40)
    # mini cakes on middle tier
    for i in range(5):
        a = 2 * math.pi * i / 5; x, y = math.cos(a) * .078, math.sin(a) * .078
        ck = node(f'cake{i}', rt, (x, y, .186))
        if i % 2 == 0:
            cyl(f'cake_sponge{i}', .022, .03, (0, 0, 0), mat('DT_Chocolate', 0x3a1a0c, 0, .3, coat=.6), ck, 40, bev=.002)
            sphere(f'cake_berry{i}', .009, (0, 0, .036), mat('DT_Raspberry', 0xb0122a, 0, .4, ntex='sponge_nrm.jpg', nstr=1.2), ck, 16, 10)
            torus(f'cake_gold{i}', .022, .0012, (0, 0, .03), g, ck, 40, 6)
        else:
            rbox(f'cake_slice{i}', (.04, .03, .03), (0, 0, .015), mat('DT_Sponge', 0xf2d59a, 0, .8, ntex='bread_nrm.jpg', nstr=.6), ck, .002)
            box(f'cake_cream{i}', (.041, .031, .004), (0, 0, .016), mat('DT_Cream', 0xfffaf0, 0, .5), ck)
            box(f'cake_top{i}', (.041, .031, .004), (0, 0, .031), mat('DT_Cream', 0xfffaf0, 0, .5), ck)
            s = sphere(f'cake_strawberry{i}', .011, (0, 0, .043), mat('DT_Strawberry', 0xd2142a, 0, .35, coat=.4, ntex='sponge_nrm.jpg', nstr=.6), ck, 16, 10, (1, 1, 1.25))
    # bottom tier: croissants, donuts, strawberries
    for i in range(3):
        a = 2 * math.pi * i / 3 + .3; x, y = math.cos(a) * .1, math.sin(a) * .1
        cr = node(f'croissant{i}', rt, (x, y, .042), (0, 0, a + math.pi / 2))
        segs = 7
        for k in range(segs):
            t = k / (segs - 1); ang = -1.2 + 2.4 * t
            rr = .013 * (1 - .65 * abs(t - .5) * 2) + .004
            sphere(f'cr_seg{i}{k}', rr, (math.sin(ang) * .035, -math.cos(ang) * .02 + .02, rr * .8), mat('DT_Croissant', 0xc77a2e, 0, .45, coat=.5, ntex='bread_nrm.jpg', nstr=.8), cr, 24, 12, (1.2, 1, .85))
    for i in range(3):
        a = 2 * math.pi * i / 3 + 1.35; x, y = math.cos(a) * .1, math.sin(a) * .1
        dn = node(f'donut{i}', rt, (x, y, .042))
        torus(f'donut_dough{i}', .022, .011, (0, 0, .011), mat('DT_Dough', 0xd99a52, 0, .6, ntex='bread_nrm.jpg', nstr=.6), dn, 40, 16)
        torus(f'donut_glaze{i}', .022, .0105, (0, 0, .0135), mat(f'DT_Glaze{i}', [0xf2a6c2, 0x4a2414, 0xfaf6ee][i], 0, .25, coat=.8), dn, 40, 16).scale = (1, 1, .7)
        for k in range(18):
            aa = rnd.uniform(0, 2 * math.pi); rr = .022 + rnd.uniform(-.008, .008)
            sp = box(f'sprinkle{i}{k}', (.005, .0012, .0012), (math.cos(aa) * rr, math.sin(aa) * rr, .0215), mat(f'DT_Spr{k % 4}', [0xff3a5a, 0x3ab0ff, 0xffe03a, 0x6aff5a][k % 4], 0, .4), dn)
            sp.rotation_euler = (0, 0, rnd.uniform(0, 3))
    for i in range(4):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(.02, .05)
        sculpt(f'strawberry{i}', [E((0, 0, .013), .012, (1, 1, 1.15)), E((0, 0, .004), .007, (1, 1, 1.2))], rt, mat('DT_Strawberry', 0xd2142a, 0, .35, coat=.4, ntex='sponge_nrm.jpg', nstr=.6), .0015, uv=.03).location = (math.cos(a) * r, math.sin(a) * r, .04)

# ================================================================ 7. patbingsu
def patbingsu(rt):
    bowl_m = mat('BS_Brass', 0xc89a48, 1, .22, rtex='rough_metal.jpg')
    lathe('bowl', [(0, 0), (.04, 0), (.045, .01), (.035, .016), (.06, .03), (.095, .075), (.098, .08), (.093, .08), (.056, .034), (0, .03)], (0, 0, 0), bowl_m, rt, 64)
    lathe('plate', [(0, 0), (.13, 0), (.14, .008), (.125, .006), (0, .004)], (0, 0, -.006), mat('BS_Plate', 0xf4f1ea, 0, .2, coat=.5), rt, 64)
    ice = mat('BS_Ice', 0xf6f9fc, 0, .65, transm=.15, ntex='sponge_nrm.jpg', nstr=1.8)
    # shaved-ice mound: displaced icosphere
    from mathutils import noise
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts:
        p = v.co.copy(); h = max(0, p.z)
        n = noise.noise(p * 11) * .025 + noise.noise(p * 37) * .018 + noise.noise(p * 90) * .01
        v.co = Vector((p.x * .09 * (1 + n), p.y * .09 * (1 + n), (.035 + h * .085) * (1 + n * .6) if p.z > -.3 else .035))
    mo = from_bm('ice_mound', bm, ice, rt); mo.location = (0, 0, .045); shade(mo, True, 0)
    # red beans + rice cakes + nuts + condensed milk drizzle
    def surf(r): return .045 + .035 + .085 * math.sqrt(max(0, 1 - (r / .092) ** 2)) + .004
    bean = mat('BS_Bean', 0x4a0e12, 0, .35, coat=.5)
    rnd = random.Random(8)
    for k in range(70):
        a = rnd.uniform(0, 2 * math.pi); r = .035 * math.sqrt(rnd.random())
        z = surf(r) + rnd.uniform(0, .008)
        s = sphere(f'bean{k}', .0055, (math.cos(a) * r, math.sin(a) * r, z), bean, rt, 10, 6, (1.25, .9, .9)); s.rotation_euler = (0, 0, rnd.uniform(0, 3))
    rc = mat('BS_Tteok', 0xf6efe0, 0, .5, ntex='concrete_nrm.jpg', nstr=.2)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rnd.uniform(-.2, .2); r = .05
        rbox(f'tteok{k}', (.012, .012, .012), (math.cos(a) * r, math.sin(a) * r, surf(r) + .002), [rc, mat('BS_TteokPink', 0xf2b8c6, 0, .5)][k % 2], rt, .003, 2).rotation_euler = (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), a)
    pw = mat('BS_Injeolmi', 0xd9b878, 0, .95, ntex='sand_nrm.jpg', nstr=1.0)
    for k in range(60):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(.035, .075)
        sphere(f'powder{k}', .004, (math.cos(a) * r, math.sin(a) * r, surf(r) - .001), pw, rt, 6, 4, (1, 1, .4))
    pts = []
    for i in range(80):
        t = i / 79; a = t * 6 * math.pi; r = .038 + t * .035
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, surf(r) + .003)))
    tube('milk_drizzle', pts, .0022, mat('BS_Milk', 0xfbf6ea, 0, .15, coat=.6), rt, 8)
    lathe('spoon', [(0, 0), (.02, .002), (.022, .01), (.004, .014), (.003, .15), (.005, .155), (0, .156)], (0, 0, 0), M_satin(), rt, 24).location = (.11, -.04, .01)
    bpy.data.objects['spoon'].rotation_euler = (math.radians(-80), 0, .6)

# ================================================================ 8. cosmetics set
def cosmetics_set(rt):
    g = M_gold(); bl = M_blackgloss()
    lip = mat('CS_Lipstick', 0xb0122a, 0, .25, coat=.4)
    ls = node('lipstick', rt, (0, 0, 0))
    lathe('lip_base', [(0, 0), (.0105, 0), (.0105, .045), (0, .045)], (0, 0, 0), bl, ls, 48)
    lathe('lip_collar', [(.0095, .045), (.0098, .045), (.0098, .06), (.0095, .06)], (0, 0, 0), g, ls, 48, close_top=False, close_bot=False)
    bullet = node('bullet', ls, (0, 0, .045))
    lathe('bullet_mesh', [(0, 0), (.0075, 0), (.0075, .018), (.005, .026), (.0015, .03), (0, .03)], (0, 0, 0), lip, bullet, 40).scale = (1, 1, 1)
    bullet.rotation_euler = (0, 0, 0)
    cap = node('lip_cap', rt, (.03, .02, 0))
    lathe('cap_mesh', [(0, 0), (.0108, 0), (.0108, .045), (.009, .047), (0, .047)], (0, 0, 0), g, cap, 48)
    text_mesh('cap_logo', 'K', .008, (0, -.0109, .03), bl, cap, .0002)
    # compact: base + mirrored lid on hinge
    cp = node('compact', rt, (-.07, .01, 0))
    lathe('compact_base', [(0, 0), (.035, 0), (.036, .004), (.035, .008), (0, .008)], (0, 0, 0), g, cp, 64)
    cyl('powder', .029, .002, (0, 0, .0075), mat('CS_Powder', 0xe8c0a4, 0, .95, ntex='sand_nrm.jpg', nstr=.5), cp, 64)
    cyl('puff', .024, .004, (0, 0, .009), mat('CS_Puff', 0xf6e6dc, 0, .95, ntex='fabric_gray_nrm.jpg'), cp, 48, bev=.002)
    hl = node('compact_lid', cp, (0, .035, .008))
    lathe('lid_mesh', [(0, 0), (.035, 0), (.036, .003), (.033, .007), (0, .008)], (0, -.035, 0), g, hl, 64)
    cyl('lid_mirror', .031, .0006, (0, -.035, -.0003), mat('CS_Mirror', 0xffffff, 1, .02), hl, 64)
    text_mesh('lid_logo', 'KURO', .008, (0, -.035, .0082), bl, hl, .0002, (0, 0, 0))
    # nail polish
    np = node('nail_polish', rt, (.06, -.03, 0))
    lathe('np_bottle', [(0, 0), (.014, 0), (.015, .004), (.015, .024), (.009, .03), (.006, .032), (0, .032)], (0, 0, 0), M_glass(), np, 8, smooth=False)
    lathe('np_lacquer', [(0, .002), (.0132, .002), (.0132, .022), (0, .022)], (0, 0, 0), mat('CS_Nail', 0xc01a40, 0, .05, coat=1, transm=.3), np, 8, smooth=False)
    cyl('np_cap', .0065, .034, (0, 0, .031), bl, np, 32, bev=.001)
    # brushes in a cup
    cup = node('brush_cup', rt, (-.02, .07, 0))
    lathe('cup_mesh', [(0, 0), (.024, 0), (.025, .065), (.022, .065), (.021, .004), (0, .004)], (0, 0, 0), mat('CS_Cup', 0xe8d8d0, 0, .2, coat=.6), cup, 48)
    for k, (dx, dy, tilt) in enumerate(((-.008, 0, .12), (.008, .004, -.1), (0, -.008, .05))):
        b = node(f'brush{k}', cup, (dx, dy, .01), (tilt, tilt * .5, 0))
        stick(f'brush_handle{k}', (0, 0, 0), (0, 0, .09), .004, [bl, g, M_walnut()][k], b, 12)
        lathe(f'brush_ferrule{k}', [(.0042, .09), (.005, .1), (.005, .11), (.0045, .112)], (0, 0, 0), g, b, 24, close_top=False, close_bot=False)
        sculpt(f'brush_hair{k}', [E((0, 0, .125), .009, (1.0, .9, 1.9 - k * .3))], b, mat('CS_Bristle', 0x5a3a2a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.4), .0012, uv=.02)
    D = 2.0
    clip(bullet, 'open', 'location', [(0, (0, 0, .045 - .022)), (.3, (0, 0, .045 - .022)), (1.2, (0, 0, .045)), (D, (0, 0, .045))])
    clip(bullet, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (0, 0, 6.28)), (D, (0, 0, 6.28))])
    clip(hl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (-1.9, 0, 0)), (D, (-1.9, 0, 0))])
    rest(2.0)

# ================================================================ 9. tablet + stylus
def tablet_stylus(rt):
    alu = mat('TB_Alu', 0x8d9199, 1, .3, rtex='brushed_rgh.jpg')
    scr = mat('TB_Screen', 0xffffff, 0, .05, tex=_tex('hd_tablet_screen.jpg', (1024, 736), _tablet), emit_tex=True, emit=0xffffff, emit_s=.6)
    W, Dp = .248, .179
    rbox('body', (W, Dp, .0064), (0, 0, .0032), alu, rt, .0028, 3)
    rbox('bezel', (W - .004, Dp - .004, .0004), (0, 0, .0064), M_blackgloss(), rt, .002, 1)
    s = box('screen', (W - .02, Dp - .02, .0003), (0, 0, .0067), scr, rt); _uvfit(s, 'z')
    cyl('cam', .0012, .0002, (0, Dp / 2 - .005, .0067), mat('TB_Cam', 0x0a0a14, .4, .1), rt, 16)
    # folio cover stand behind
    cv = node('stand', rt, (0, Dp / 2 + .004, 0))
    rbox('cover', (W, .004, Dp * .5), (0, 0, Dp * .25), mat('TB_Folio', 0x2a3a5a, 0, .7, ntex='leather_black_nrm.jpg'), cv, .002)
    cv.rotation_euler = (.35, 0, 0)
    # stylus: hex body, matte, conical tip; 'draw' moves it in a loop on the screen
    pen = node('stylus', rt, (.03, -.01, .0075), (0, math.radians(60), math.radians(-30)))
    lathe('stylus_tip', [(0, 0), (.0035, .012), (.0045, .016)], (0, 0, 0), mat('TB_Tip', 0xf8f8f8, 0, .3), pen, 24, close_bot=False)
    lathe('stylus_body', [(.0045, .016), (.0045, .165), (.0042, .17), (0, .171)], (0, 0, 0), mat('TB_Pencil', 0xf6f6f6, 0, .35), pen, 6, smooth=False)
    box('stylus_flat', (.0045, .03, .0004), (0, -.0043, .1), alu, pen).rotation_euler = (math.pi / 2, 0, 0)
    D = 3.0
    ks = []
    for k in range(13):
        t = k / 12; a = 2 * math.pi * t
        ks.append((D * t, (.03 + .03 * math.cos(a), -.01 + .02 * math.sin(2 * a), .0075 + (.003 if k in (0, 12) else 0))))
    clip(pen, 'draw', 'location', ks)

# ================================================================ 10. smartwatch
def smartwatch(rt):
    case_m = mat('SW_Case', 0x2a2c30, .9, .25)
    band_m = mat('SW_Band', 0xe86a2a, 0, .55, ntex='rubber' and 'leather_black_nrm.jpg', nstr=.3)
    face = mat('SW_Face', 0xffffff, 0, .05, tex=_tex('hd_watchface.jpg', (512, 600), _watchface), emit_tex=True, emit=0xffffff, emit_s=1.2)
    w = node('watch', rt, (0, 0, .045), (math.pi / 2, 0, 0))
    rbox('case', (.04, .046, .011), (0, 0, 0), case_m, w, .009, 6)
    sc = box('screen', (.034, .04, .0004), (0, 0, .0056), face, w); _uvfit(sc, 'z')
    rbox('glass', (.036, .042, .0012), (0, 0, .0055), mat('SW_Glass', 0x050507, .2, .02, coat=1, alpha=.25), w, .006, 3)
    cr = node('crown', w, (.021, .008, 0))
    knurl('crown_mesh', .0035, .004, (0, 0, 0), case_m, cr, 24, .0003, (0, math.pi / 2, 0))
    rbox('button', (.0015, .008, .003), (.0205, -.008, 0), case_m, w, .0007, 2)
    # sport loop band: elliptical loop under the case
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        pts.append(Vector((0, .034 - .034 * math.cos(a) + .004, .045 * math.sin(a) + .045)))
    verts, faces = [], []
    for i, p in enumerate(pts):
        verts += [(-.011, p.y, p.z - .045), (.011, p.y, p.z - .045)]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n; faces.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    bd = mesh_obj('band', verts, faces, band_m, rt, smooth=True); solidify(bd, .0025, 0)
    bd.location = (0, 0, .045 + .0); bd.rotation_euler = (0, 0, 0)
    # watch screen wakes (scale in a black cover plate down to nothing)
    cover = node('sleep_cover', w, (0, 0, .00585))
    box('cover_black', (.0342, .0402, .0002), (0, 0, 0), mat('SW_Off', 0x000000, 0, .3), cover)
    D = 1.6
    clip(cover, 'wake', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (.6, (.01, .01, 1)), (D, (.01, .01, 1))])
    clip(cr, 'wake', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.4, (3.0, 0, 0)), (D, (3.0, 0, 0))])
    rest(1.0)

# ================================================================ 11. air fryer
def air_fryer(rt):
    body_m = mat('AF_Body', 0x1c1d20, .3, .3, coat=.5)
    disp = mat('AF_Display', 0xffffff, 0, .1, tex=_tex('hd_fryer_disp.jpg', (512, 320), _fryer_disp), emit_tex=True, emit=0xffffff, emit_s=1.0)
    rbox('body', (.28, .3, .3), (0, .02, .16), body_m, rt, .06, 6)
    rbox('top_panel', (.2, .11, .012), (0, -.04, .31), M_blackgloss(), rt, .02, 3)
    d = box('display', (.07, .04, .001), (0, -.04, .3165), disp, rt); _uvfit(d, 'z')
    for k, x in enumerate((-.065, .065)):
        cyl(f'touch{k}', .01, .001, (x, -.04, .316), M_glow(f'AF_Touch{k}', 0x40c8ff, 1.2), rt, 24)
    for i in range(14): box(f'vent{i}', (.004, .006, .05), (-.06 + i * .009, .171, .22), mat('AF_Vent', 0x050505, 0, .9), rt)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'foot{sx}{sy}', .012, .008, (sx * .09, sy * .09, 0), M_rubber(), rt, 16)
    # basket drawer
    dw = node('drawer', rt, (0, -.08, .02))
    rbox('drawer_front', (.27, .04, .17), (0, -.055, .085), body_m, dw, .03, 4)
    lathe('basket', [(0, 0), (.1, 0), (.105, .01), (.105, .1), (.1, .1), (.095, .01), (0, .008)], (0, .04, .0), mat('AF_Basket', 0x26272a, .4, .4), dw, 48).scale = (1, .9, 1)
    for i in range(10):
        a = 2 * math.pi * i / 10
        for j in range(3): cyl(f'hole{i}{j}', .004, .002, (math.cos(a) * (.025 + j * .025), .04 + math.sin(a) * (.025 + j * .025) * .9, .009), mat('AF_Hole', 0x050505, 0, .9), dw, 8)
    hd = rbox('drawer_handle', (.06, .05, .1), (0, -.095, .1), M_blackgloss(), dw, .015, 3)
    rbox('handle_trim', (.062, .002, .08), (0, -.121, .1), M_chrome(), dw, .001, 1)
    fried = mat('AF_Chicken', 0xffffff, 0, .55, tex='fried_col.jpg', ntex='fried_nrm.jpg', nstr=1.4)
    rnd = random.Random(2)
    for k in range(9):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .065)
        crumple(f'chicken{k}', rnd.uniform(.022, .03), (math.cos(a) * r, .04 + math.sin(a) * r * .9, .03 + (k % 3) * .012), fried, dw, k, 3, .3).scale = (1.25, .9, .75)
    D = 2.0
    clip(dw, 'open', 'location', [(0, (0, -.08, .02)), (.3, (0, -.08, .02)), (1.3, (0, -.3, .02)), (D, (0, -.3, .02))])

# ================================================================ 12. yoga mat set (unroll)
def yoga_mat(rt):
    mm = mat('YM_Mat', 0x6a4c9c, 0, .8, ntex='rough_soft.jpg' and 'leather_black_nrm.jpg', nstr=.4)
    L, Wm, T = 1.83, .61, .006
    flat = node('mat_flat', rt, (0, -L / 2, 0)); flat.scale = (1, .02, 1)
    box('mat_sheet', (Wm, L, T), (0, L / 2, T / 2), mm, flat)
    roll = node('mat_roll', rt, (0, -L / 2 + .0, .05))
    cyl('roll_body', .05, Wm, (-Wm / 2, 0, 0), mm, roll, 48, rot=(0, math.pi / 2, 0))
    # spiral end caps to show the rolled layers
    for sx in (-1, 1):
        pts = []
        for i in range(120):
            t = i / 119; a = t * 2 * math.pi * 6; r = .008 + .042 * t
            pts.append(Vector((sx * (Wm / 2 + .0005), math.cos(a) * r, math.sin(a) * r)))
        tube(f'roll_spiral{sx}', pts, .0012, mat('YM_Edge', 0x4a3270, 0, .8), roll, 6)
    # foam blocks and a bottle
    for k in range(2):
        rbox(f'block{k}', (.23, .15, .076), (.55, .1 + k * .17, .038), mat('YM_Foam', 0xd9c8ea, 0, .9, ntex='sponge_nrm.jpg', nstr=.5), rt, .012, 3).rotation_euler = (0, 0, .15 * k)
    bt = node('bottle', rt, (.52, -.25, 0))
    lathe('bottle_body', [(0, 0), (.036, 0), (.037, .01), (.037, .2), (.03, .23), (0, .23)], (0, 0, 0), mat('YM_Bottle', 0x2a8a7a, .7, .25, coat=.6), bt, 48)
    cyl('bottle_cap', .022, .03, (0, 0, .228), M_satin(), bt, 32, bev=.002)
    torus('bottle_loop', .012, .003, (0, 0, .266), M_satin(), bt, 24, 8, (math.pi / 2, 0, 0))
    D = 2.4
    clip(roll, 'unroll', 'location', [(0, (0, -L / 2, .05)), (.2, (0, -L / 2, .05)), (D - .3, (0, L / 2, .03)), (D, (0, L / 2, .03))])
    clip(roll, 'unroll', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, 0, 0)), (D - .3, (-L / .045, 0, 0)), (D, (-L / .045, 0, 0))])
    clip(roll, 'unroll', 'scale', [(0, (1, 1, 1)), (.2, (1, 1, 1)), (D - .3, (1, .5, .5)), (D, (1, .5, .5))])
    clip(flat, 'unroll', 'scale', [(0, (1, .02, 1)), (.2, (1, .02, 1)), (D - .3, (1, 1, 1)), (D, (1, 1, 1))])
    rest(0)
yoga_mat.keep_origin = True

for _k in ('vault_door', 'watch_winder', 'passport_set', 'dessert_tower', 'patbingsu', 'tablet_stylus', 'smartwatch', 'air_fryer'):
    globals()[_k] = _grounded(globals()[_k])
for _k in ('cash_case', 'dartboard', 'cosmetics_set'):
    globals()[_k].keep_origin = True

ASSETS = {'ka_vault_door': vault_door, 'ka_cash_case': cash_case, 'ka_watch_winder': watch_winder, 'ka_dartboard': dartboard,
          'ka_passport_set': passport_set, 'ka_dessert_tower': dessert_tower, 'ka_patbingsu': patbingsu, 'ka_cosmetics_set': cosmetics_set,
          'ka_tablet_stylus': tablet_stylus, 'ka_smartwatch': smartwatch, 'ka_air_fryer': air_fryer, 'ka_yoga_mat': yoga_mat}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
