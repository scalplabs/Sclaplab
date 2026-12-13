"""Batch 18: food & drink close-ups (Korean everyday food first).  run: python3 a_food.py [name ...]
Sizes are real (a plate is ~26 cm). Front faces -Y."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, noise

TEAL, MAG = 0x15aba4, 0xdb078f
def M_glow(name, col, s=6.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def M_ceramic(col=0xf4f2ee, name='Ceramic'): return mat(name, col, 0, .18, coat=.8)
def M_steel(): return mat('Steel', 0xc8ccd1, 1, .22)
def M_rice(): return mat('Rice', 0xffffff, 0, .55, tex='rice_col.jpg', ntex='rice_nrm.jpg', nstr=.6)
def M_seaweed(): return mat('Seaweed', 0xffffff, 0, .45, tex='seaweed_col.jpg', ntex='seaweed_nrm.jpg', nstr=.5, coat=.3)
def M_fried(): return mat('Fried', 0xffffff, 0, .55, tex='fried_col.jpg', ntex='fried_nrm.jpg', nstr=1.0, coat=.4)
def M_sauce(col=0xc0261a, name='RedSauce'): return mat(name, col, 0, .12, coat=1.0)
def M_plastic_clear(): return mat('ClearPlastic', 0xf6f9fa, 0, .04, transm=1.0, ior=1.45)
def M_wood(): return mat('Oak', 0xffffff, 0, .5, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)

def plate(name, r, parent, loc=(0, 0, 0), m=None, depth=.02):
    return lathe(name, [(0, 0), (r * .62, 0), (r * .64, .006), (r * .8, depth * .5), (r, depth), (r * .985, depth + .003), (r * .78, depth * .55 + .004), (r * .6, .009), (0, .009)],
                 loc, m or M_ceramic(), parent, 64, close_top=False, close_bot=False)

def bowl(name, r, h, parent, loc=(0, 0, 0), m=None, foot=.35):
    return lathe(name, [(0, 0), (r * foot, 0), (r * foot, .008), (r * .55, .012), (r * .85, h * .45), (r, h), (r * .96, h + .002), (r * .8, h * .45 + .004), (r * .5, .016), (0, .016)],
                 loc, m or M_ceramic(), parent, 64, close_top=False, close_bot=False)

def blob(name, r, loc, m, parent, scale=(1, 1, 1), amt=.18, seed=0, sub=3):
    ob = crumple(name, r, loc, m, parent, seed, sub, amt); ob.scale = scale
    return ob

def chopsticks(parent, loc, rz=0, m=None):
    m = m or M_steel(); g = bpy.data.objects.new('chopsticks', None); link(g, parent); g.location = loc; g.rotation_euler = (0, 0, rz)
    for i, x in enumerate((-.006, .006)):
        c = cyl(f'chopstick{i}', .0028, .21, (x, -.105, .003), m, g, 8, r2=.0016, rot=(-math.pi / 2, 0, 0))
        box(f'chopstick{i}_flat', (.0058, .21, .002), (x, 0, .0015), m, g)
    return g

def spoon(parent, loc, rz=0):
    g = bpy.data.objects.new('spoon', None); link(g, parent); g.location = loc; g.rotation_euler = (0, 0, rz)
    box('spoon_handle', (.009, .15, .0025), (0, .06, .006), M_steel(), g, bev=.001)
    b = sphere('spoon_bowl', .022, (0, -.03, .008), M_steel(), g, 24, 12, (1, 1.35, .3))
    return g

def steam(parent, loc, n=3, h=.15, name='steam'):
    """soft emissive steam cards that rise and fade by scale ('steam' clip, 3s loop)"""
    m = mat('SteamCard', 0xffffff, 0, 1, emit=0xffffff, emit_s=.6, tex='fog_card.png', tex_alpha=True, double=True)
    for i in range(n):
        q = mesh_obj(f'{name}{i}', [(-.04, 0, 0), (.04, 0, 0), (.04, 0, .1), (-.04, 0, .1)], [(0, 1, 2, 3)], m, parent)
        uv_plane(q, 'y'); x = loc[0] + (i - 1) * .025
        q.location = (x, loc[1], loc[2]); q.rotation_euler = (0, 0, i * .7)
        ph = i / n * 3
        clip(q, name, 'location', [(0, (x, loc[1], loc[2])), (3, (x + .01, loc[1], loc[2] + h))], linear=True)
        clip(q, name, 'scale', [(0, (.4, .4, .4)), (1, (1, 1, 1)), (2.6, (1.3, 1.3, 1.3)), (3, (.01, .01, .01))])

# ------------------------------------------------------------ kimbap plate
def kimbap_slice(parent, name, loc, rot, seed):
    g = bpy.data.objects.new(name, None); link(g, parent); g.location = loc; g.rotation_euler = rot
    R, T = .022, .016
    cyl(f'{name}_nori', R, T, (0, 0, 0), M_seaweed(), g, 32, cap=False)
    r = cyl(f'{name}_rice', R - .0012, T + .0008, (0, 0, -.0004), M_rice(), g, 32); uv_cyl(r, .06)
    fill = [('Danmuji', 0xf3d22b, (.006, .006)), ('Carrot', 0xe7772b, (.004, .004)), ('Spinach', 0x2e7d2e, (.005, .0045)),
            ('Ham', 0xe8838a, (.005, .005)), ('Egg', 0xf2c84b, (.006, .005)), ('Gobo', 0x7a4a26, (.003, .003))]
    rnd = random.Random(seed)
    pts = [(0, 0), (.0075, .002), (-.007, .003), (.002, -.0075), (-.004, -.006), (.006, -.006)]
    for (nm, col, (w, h)), (x, y) in zip(fill, pts):
        box(f'{name}_{nm}', (w, h, T + .0018), (x + rnd.uniform(-.001, .001), y + rnd.uniform(-.001, .001), T / 2 - .0004), mat(nm, col, 0, .35, coat=.4), g, bev=.0008)
    return g

def kimbap_plate(rt):
    plate('plate', .14, rt, m=M_ceramic(0xf3f1ec))
    # one whole roll end at the back, sliced rounds in a row leaning like dominoes
    roll = cyl('roll', .022, .1, (-.03, .065, .033), M_seaweed(), rt, 32, rot=(0, math.pi / 2, 0)); uv_cyl(roll, .08)
    bpy.data.objects['roll'].location = (-.1, .06, .031)
    for i in range(9):
        x = -.085 + i * .021
        kimbap_slice(rt, f'slice{i}', (x, -.01 - .006 * math.sin(i), .031), (0, math.radians(68), 0), i)
    blob('danmuji_side', .012, (.08, .07, .016), mat('Danmuji', 0xf3d22b, 0, .35, coat=.4), rt, (2.2, 1, .5), .05, 3)
    for k in range(3): box(f'sesame{k}', (.002, .001, .001), (-.02 + k * .03, -.03, .0505), mat('Sesame', 0xf4e6c5, 0, .5), rt)
    chopsticks(rt, (.11, -.06, .0), .35)

# ------------------------------------------------------------ triangle kimbap in its wrapper
def triangle_kimbap(rt):
    def tri(name, s, th, m, z0=0, y=0):
        a = [(-s / 2, 0), (s / 2, 0), (0, s * .88)]
        ob = extrude_shape(name, [(x, z) for x, z in a], th, m, rt); ob.location = (0, y, z0); bevel(ob, s * .12, 4)
        return ob
    r = tri('rice', .1, .035, M_rice()); uv_box(r, .06)
    n = tri('nori', .104, .028, M_seaweed(), -.003); n.scale = (1, 1.3, .55)
    wrap = tri('wrapper', .108, .04, M_plastic_clear(), -.003)
    box('label', (.05, .001, .03), (0, -.021, .05), mat('LabelWhite', 0xf8f8f8, 0, .4), rt)
    box('label_band', (.05, .0012, .008), (0, -.0212, .04), mat('LabelRed', 0xd3232d, 0, .4), rt)
    text('label_txt', 'TUNA MAYO', .006, (0, -.0216, .052), mat('Ink', 0x1d1d22, 0, .5), rt, .0003)
    box('tear_tab', (.012, .042, .004), (0, 0, .093), mat('LabelRed', 0xd3232d, 0, .4), rt, bev=.001)

# ------------------------------------------------------------ tteokbokki pan
def tteokbokki(rt):
    pan = lathe('pan', [(0, 0), (.13, 0), (.15, .045), (.152, .047), (.146, .047), (.126, .004), (0, .004)], (0, 0, 0), mat('PanBlack', 0x1c1d20, .6, .35), rt, 64, close_top=False, close_bot=False)
    for s in (-1, 1): box(f'handle{s}', (.06, .02, .012), (s * .18, 0, .04), mat('PanBlack', 0x1c1d20, .6, .35), rt, bev=.005)
    sauce = cyl('sauce', .138, .012, (0, 0, .004), M_sauce(), rt, 64)
    rnd = random.Random(3)
    T = mat('Tteok', 0xf1e7d8, 0, .25, coat=.9)
    glaze = M_sauce(0xd6331f, 'Glaze')
    for i in range(22):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, .105)
        c = cyl(f'tteok{i}', .0085, .055, (r * math.cos(a), r * math.sin(a), .018), glaze if i % 3 else T, rt, 16, rot=(math.pi / 2, 0, rnd.uniform(0, math.pi)))
        c.location.z = .02 + rnd.uniform(0, .006)
        bevel(c, .003, 2)
    for i in range(5):
        a = i * 1.25 + .3; r = .07
        e = extrude_shape(f'eomuk{i}', [(-.025, 0), (.025, 0), (0, .035)], .006, mat('Eomuk', 0xd9b06a, 0, .45, coat=.4), rt)
        e.location = (r * math.cos(a), r * math.sin(a), .02); e.rotation_euler = (math.pi / 2 - .15, 0, a); bevel(e, .002, 2)
    for k, (x, y) in enumerate(((.04, -.03), (-.05, .04))):
        sphere(f'egg_white{k}', .022, (x, y, .022), mat('EggWhite', 0xf6f3ec, 0, .3, coat=.6), rt, 24, 12, (1, 1.3, .55))
        sphere(f'egg_yolk{k}', .011, (x, y, .03), mat('Yolk', 0xf2a51e, 0, .3, coat=.6), rt, 16, 8, (1, 1.2, .5))
    G = mat('GreenOnion', 0x4f9e3a, 0, .4, coat=.3)
    for i in range(12):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(.01, .11)
        cyl(f'onion{i}', .004, .012, (r * math.cos(a), r * math.sin(a), .032), G, rt, 10, rot=(math.pi / 2, 0, a))
    for i in range(30):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .12)
        sphere(f'sesame{i}', .0016, (r * math.cos(a), r * math.sin(a), .03), mat('Sesame', 0xf4e6c5, 0, .5), rt, 6, 3, (1, 1.8, .5))
    steam(rt, (0, 0, .04), 3, .18)

# ------------------------------------------------------------ fried chicken box + pickled radish
def fried_chicken(rt):
    K = mat('BoxKraft', 0xc79a64, 0, .8); box('box_base', (.26, .2, .004), (0, 0, .002), K, rt)
    for s in (-1, 1):
        box(f'box_side_x{s}', (.004, .2, .06), (s * .13, 0, .03), K, rt); box(f'box_side_y{s}', (.26, .004, .06), (0, s * .1, .03), K, rt)
    lid = bpy.data.objects.new('lid', None); link(lid, rt); lid.location = (0, .1, .06)
    box('lid_panel', (.262, .2, .004), (0, -.1, 0), K, lid)
    text('lid_logo', 'KURO CHICKEN', .022, (0, -.1, .003), mat('LogoRed', 0xc8262c, 0, .5), lid, .0005, rot=(0, 0, 0))
    lid.rotation_euler = (-1.9, 0, 0)
    mesh_obj('paper', [(-.125, -.095, .006), (.125, -.095, .006), (.13, .095, .009), (-.13, .095, .009)], [(0, 1, 2, 3)], mat('OilPaper', 0xf0ead8, 0, .7, double=True), rt)
    rnd = random.Random(5)
    for i in range(9):
        x, y = rnd.uniform(-.09, .09), rnd.uniform(-.06, .06)
        p = blob(f'piece{i}', .03, (x, y, .03 + (i % 3) * .012), M_fried(), rt, (1.25, .9, .75), .28, i, 3)
        uv_box(p, .08); p.rotation_euler = (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, 3))
    # drumstick with bone tip
    d = blob('drumstick', .028, (.05, -.04, .055), M_fried(), rt, (1.7, 1, .9), .22, 11, 3); uv_box(d, .08)
    d.rotation_euler = (0, -.25, .4)
    cyl('bone', .006, .035, (.095, -.02, .07), mat('Bone', 0xefe6d2, 0, .45), rt, 12, rot=(0, math.pi / 2 - .25, .4))
    sphere('bone_knob', .009, (.128, -.006, .078), mat('Bone', 0xefe6d2, 0, .45), rt, 12, 6)
    # radish cup
    cup = lathe('radish_cup', [(0, 0), (.035, 0), (.04, .045), (.038, .045), (.033, .002), (0, .002)], (.2, -.05, 0), M_plastic_clear(), rt, 32, close_top=False, close_bot=False)
    cyl('radish_juice', .036, .03, (.2, -.05, .002), mat('PickleJuice', 0xf8f5e4, 0, .05, transm=.8), rt, 32)
    for i in range(8):
        box(f'radish{i}', (.014, .014, .014), (.2 + (i % 3 - 1) * .015, -.05 + (i // 3 - 1) * .015, .02 + (i % 2) * .012), mat('Radish', 0xf6f3e8, 0, .2, coat=.8, transm=.3), rt, bev=.002, rot=(i * .4, i * .7, i))

# ------------------------------------------------------------ beer mug
def beer_mug(rt):
    G = mat('MugGlass', 0xf7fbfb, 0, .02, transm=1.0, ior=1.5)
    lathe('glass', [(0, 0), (.04, 0), (.042, .01), (.044, .16), (.041, .16), (.039, .012), (0, .012)], (0, 0, 0), G, rt, 48, close_top=False, close_bot=False)
    b = lathe('beer', [(0, .012), (.039, .012), (.0408, .13), (0, .13)], (0, 0, 0), mat('Beer', 0xe8a227, 0, .05, transm=.85, ior=1.33), rt, 48)
    f = lathe('foam', [(0, .13), (.0408, .13), (.0418, .152), (.035, .164), (.02, .168), (0, .169)], (0, 0, 0), mat('Foam', 0xfbf7ee, 0, .7), rt, 48)
    torus('handle', .035, .009, (.055, 0, .085), G, rt, 32, 12, rot=(math.pi / 2, 0, 0), arc=math.pi, a0=-math.pi / 2)
    rnd = random.Random(2)
    for i in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .035)
        sphere(f'bubble{i}', .0015, (r * math.cos(a), r * math.sin(a), rnd.uniform(.02, .12)), mat('Bubble', 0xffffff, 0, .05, transm=1, ior=1.0), rt, 8, 4)
    for i in range(6):
        a = i; sphere(f'drop{i}', .002, (.0445 * math.cos(a), .0445 * math.sin(a), .05 + i * .015), mat('Condensation', 0xffffff, 0, .02, transm=1, ior=1.33), rt, 8, 4, (1, 1, 1.4))
    clip(rt, 'clink', 'rotation_euler', [(0, (0, 0, 0)), (.25, (0, .12, 0)), (.45, (0, -.04, 0)), (.7, (0, 0, 0))])

# ------------------------------------------------------------ samgyeopsal on a portable gas grill
def samgyeopsal(rt):
    K = mat('StoveBlack', 0x222327, .4, .4); S = M_steel()
    box('stove', (.34, .28, .09), (0, 0, .045), mat('StoveSilver', 0xb6bcc2, .7, .35), rt, bev=.015)
    box('stove_panel', (.1, .005, .05), (.11, -.141, .05), K, rt)
    cyl('knob', .015, .015, (.11, -.145, .05), K, rt, 16, rot=(math.pi / 2, 0, 0))
    grill = lathe('grill', [(0, 0), (.15, 0), (.16, .012), (.158, .014), (.148, .004), (0, .004)], (0, 0, .09), mat('GrillPan', 0x2a2b2f, .6, .4), rt, 64, close_top=False, close_bot=False)
    for i in range(-6, 7):
        box(f'rib{i}', (.29 * math.cos(math.asin(min(1, abs(i) * .022 / .145))), .004, .004), (0, i * .022, .096), mat('GrillPan', 0x2a2b2f, .6, .4), rt)
    PB = mat('PorkBelly', 0xffffff, 0, .4, tex='porkbelly_col.jpg', ntex='porkbelly_nrm.jpg', nstr=.6, coat=.5)
    rnd = random.Random(9)
    for i in range(6):
        sl = box(f'pork{i}', (.11, .035, .009), (rnd.uniform(-.06, .06), -.09 + i * .035, .104), PB, rt, bev=.003)
        sl.rotation_euler = (0, 0, rnd.uniform(-.25, .25)); uv_box(sl, .05)
    for i in range(5):
        sphere(f'garlic{i}', .007, (.1 + rnd.uniform(-.02, .02), rnd.uniform(-.05, .05), .103), mat('Garlic', 0xf2e6c2, 0, .35, coat=.4), rt, 12, 6, (1, 1.2, .7))
    KI = mat('Kimchi', 0xffffff, 0, .35, tex='kimchi_col.jpg', ntex='kimchi_nrm.jpg', coat=.6)
    for i in range(3):
        k = blob(f'kimchi{i}', .02, (-.1 + i * .015, .07, .104), KI, rt, (1.6, 1, .35), .3, i, 2); uv_box(k, .05)
    plate('lettuce_plate', .08, rt, (.27, .05, 0))
    for i in range(4):
        l = blob(f'lettuce{i}', .04, (.27 + rnd.uniform(-.02, .02), .05 + rnd.uniform(-.02, .02), .015 + i * .004), mat('Lettuce', 0x6fbf4a, 0, .45, coat=.3, double=True), rt, (1, 1.2, .15), .4, i + 4, 3)
    bowl('ssamjang', .03, .025, rt, (-.25, -.06, 0))
    cyl('ssamjang_paste', .026, .015, (-.25, -.06, .008), mat('Ssamjang', 0x8a3d1c, 0, .4), rt, 24)
    steam(rt, (0, 0, .11), 3, .2, 'sizzle')

# ------------------------------------------------------------ dolsot bibimbap
def bibimbap(rt):
    dol = lathe('dolsot', [(0, 0), (.06, 0), (.085, .02), (.095, .07), (.098, .08), (.092, .08), (.088, .07), (.08, .022), (0, .022)], (0, 0, .015), mat('StonePot', 0x2b2a29, 0, .7), rt, 48, close_top=False, close_bot=False)
    box('trivet', (.24, .24, .015), (0, 0, .0075), M_wood(), rt, bev=.004)
    r = cyl('rice_top', .088, .05, (0, 0, .037), M_rice(), rt, 48); uv_cyl(r, .1)
    tops = [('Spinach', 0x2e7d2e), ('Carrot', 0xe7772b), ('Bracken', 0x6b4a2a), ('Sprouts', 0xf1e9c8), ('Radish', 0xc8352a), ('Mushroom', 0x5c4232)]
    for i, (nm, col) in enumerate(tops):
        a0 = i / 6 * 2 * math.pi
        for k in range(10):
            a = a0 + (k % 5) * .17 + .1; rr = .035 + (k // 5) * .025
            cyl(f'{nm}{k}', .0035, .03, (rr * math.cos(a), rr * math.sin(a), .089), mat(nm, col, 0, .35, coat=.4), rt, 8, rot=(math.pi / 2, 0, a + 1.3))
    sphere('egg_white', .035, (0, 0, .09), mat('EggWhite', 0xf6f3ec, 0, .3, coat=.6), rt, 32, 16, (1.1, 1, .16))
    sphere('egg_yolk', .014, (0, 0, .093), mat('Yolk', 0xf2a51e, 0, .2, coat=.8), rt, 24, 12, (1, 1, .55))
    cyl('gochujang', .012, .006, (.03, -.035, .092), M_sauce(0xb3261a, 'Gochujang'), rt, 16)
    spoon(rt, (.15, -.02, .015), .25)
    steam(rt, (0, 0, .1), 3, .18)

# ------------------------------------------------------------ rice + soup + banchan tray
def hansik_tray(rt):
    box('tray', (.46, .32, .015), (0, 0, .0075), M_wood(), rt, bev=.004)
    for s in (-1, 1): box(f'tray_rim{s}', (.46, .012, .02), (0, s * .154, .02), M_wood(), rt, bev=.003)
    bowl('rice_bowl', .055, .055, rt, (-.1, -.06, .015), M_steel())
    rr = sphere('rice', .05, (-.1, -.06, .065), M_rice(), rt, 32, 16, (1, 1, .55)); uv_box(rr, .06)
    bowl('soup_bowl', .065, .06, rt, (.1, -.06, .015), M_ceramic(0x3b2a20, 'Earthen'))
    cyl('soup', .058, .045, (.1, -.06, .02), mat('Doenjang', 0xa76a2e, 0, .1, coat=1), rt, 32)
    rnd = random.Random(4)
    for i in range(5): box(f'tofu{i}', (.014, .014, .014), (.1 + rnd.uniform(-.03, .03), -.06 + rnd.uniform(-.03, .03), .062), mat('Tofu', 0xf6f2e6, 0, .35), rt, bev=.002)
    sides = [('Kimchi', 'kimchi'), ('Spinach', None), ('Danmuji', None), ('Myeolchi', None)]
    cols = {'Spinach': 0x2e7d2e, 'Danmuji': 0xf3d22b, 'Myeolchi': 0xb08a4e}
    for i, (nm, tex) in enumerate(sides):
        x = -.16 + i * .105; y = .08
        plate(f'dish{i}', .042, rt, (x, y, .015), M_ceramic(), .012)
        m = mat('Kimchi', 0xffffff, 0, .35, tex='kimchi_col.jpg', ntex='kimchi_nrm.jpg', coat=.6) if tex else mat(nm, cols[nm], 0, .35, coat=.4)
        b = blob(f'banchan{i}', .025, (x, y, .03), m, rt, (1.2, 1, .45), .35, i, 3); uv_box(b, .05)
    spoon(rt, (.2, -.02, .015), 0); chopsticks(rt, (.215, -.02, .015), 0)

# ------------------------------------------------------------ iced americano ('sip' lowers the coffee)
def iced_americano(rt):
    P = M_plastic_clear()
    lathe('cup', [(0, 0), (.03, 0), (.031, .003), (.045, .15), (.047, .152), (.044, .152), (.042, .149), (.029, .004), (0, .004)], (0, 0, 0), P, rt, 48, close_top=False, close_bot=False)
    lev = bpy.data.objects.new('coffee_level', None); link(lev, rt); lev.location = (0, 0, .004)
    lathe('coffee', [(0, 0), (.0288, 0), (.0405, .12), (0, .12)], (0, 0, 0), mat('Coffee', 0x2a1208, 0, .05, transm=.5, ior=1.33, coat=1), lev, 48)
    clip(lev, 'sip', 'scale', [(0, (1, 1, 1)), (3, (1, 1, .45))])
    I = mat('Ice', 0xf7fbff, 0, .05, transm=1.0, ior=1.31)
    rnd = random.Random(8)
    for i in range(9):
        box(f'ice{i}', (.022, .022, .022), (rnd.uniform(-.018, .018), rnd.uniform(-.018, .018), .04 + i * .011), I, rt, bev=.004, rot=(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 1)))
    lathe('lid', [(0, .155), (.047, .152), (.049, .156), (.046, .16), (.012, .168), (0, .168)], (0, 0, 0), P, rt, 48)
    tube('straw', [(.008, .0, .02), (.01, .0, .17), (.012, 0, .23)], .0035, mat('StrawBlack', 0x1d1d22, 0, .3), rt, 12)
    lathe('cup_sleeve', [(.036, .045), (.0395, .095)], (0, 0, 0), mat('Sleeve', 0xb98d5d, 0, .8), rt, 48, close_top=False, close_bot=False)
    for i in range(10):
        a = i * .63; sphere(f'drop{i}', .0018, (.043 * math.cos(a), .043 * math.sin(a), .1 + (i % 4) * .012), mat('Condensation', 0xffffff, 0, .02, transm=1, ior=1.33), rt, 8, 4, (1, 1, 1.5))
    rest(0)

# ------------------------------------------------------------ convenience-store dosirak
def dosirak(rt):
    B = mat('TrayBlack', 0x1c1c1f, .1, .35)
    box('tray', (.22, .16, .035), (0, 0, .0175), B, rt, bev=.006)
    box('tray_rim', (.226, .166, .004), (0, 0, .035), B, rt, bev=.002)
    wall = mat('TrayBlack', 0x1c1c1f, .1, .35)
    box('divider_x', (.004, .156, .03), (-.02, 0, .02), wall, rt); box('divider_y', (.116, .004, .03), (.038, 0, .02), wall, rt)
    r = box('rice', (.096, .148, .025), (-.07, 0, .024), M_rice(), rt, bev=.008); uv_box(r, .06)
    sphere('umeboshi', .008, (-.07, 0, .038), mat('Ume', 0xa31c2a, 0, .2, coat=.8), rt, 12, 6)
    c = blob('karaage', .02, (.01, .04, .036), M_fried(), rt, (1.2, 1, .8), .3, 1); uv_box(c, .06)
    c2 = blob('karaage2', .018, (.045, .045, .036), M_fried(), rt, (1.2, 1, .8), .3, 2); uv_box(c2, .06)
    box('egg_roll', (.03, .02, .02), (.08, .045, .03), mat('EggRoll', 0xf2c84b, 0, .35, coat=.4), rt, bev=.005)
    box('sausage', (.04, .012, .012), (.02, -.035, .028), mat('Sausage', 0xb5473a, 0, .3, coat=.6), rt, bev=.005)
    KI = mat('Kimchi', 0xffffff, 0, .35, tex='kimchi_col.jpg', ntex='kimchi_nrm.jpg', coat=.6)
    k = blob('kimchi', .02, (.07, -.035, .028), KI, rt, (1.3, 1, .5), .3, 3); uv_box(k, .05)
    lid = bpy.data.objects.new('lid', None); link(lid, rt); lid.location = (0, .08, .037)
    lv = box('lid_clear', (.226, .166, .02), (0, -.083, .01), M_plastic_clear(), lid, bev=.006)
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.8, (-1.9, 0, 0))])
    rest(.8)

# ------------------------------------------------------------ pizza box ('open', slice 'lift')
def pizza_box(rt):
    K = mat('PizzaBox', 0xdcc29a, 0, .85); W = .36
    box('base', (W, W, .004), (0, 0, .002), K, rt)
    for s in (-1, 1):
        box(f'wall_x{s}', (.004, W, .04), (s * W / 2, 0, .02), K, rt); box(f'wall_y{s}', (W, .004, .04), (0, s * W / 2, .02), K, rt)
    lid = bpy.data.objects.new('lid', None); link(lid, rt); lid.location = (0, W / 2, .042)
    box('lid_panel', (W, W, .004), (0, -W / 2, 0), K, lid)
    box('lid_front', (W, .004, .035), (0, -W, -.017), K, lid)
    text('lid_logo', 'KURO PIZZA', .035, (0, -W / 2, .003), mat('LogoRed', 0xc8262c, 0, .5), lid, .0005, rot=(0, 0, 0))
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (-1.75, 0, 0))])
    PZ = mat('PizzaTop', 0xffffff, 0, .35, tex='pizza_col.jpg', ntex='pizza_nrm.jpg', coat=.5)
    CR = mat('Crust', 0xffffff, 0, .5, tex='bread_col.jpg', ntex='bread_nrm.jpg')
    R = .16
    # 7 fixed slices + 1 that lifts
    for i in range(8):
        a0 = i / 8 * 2 * math.pi; a1 = (i + 1) / 8 * 2 * math.pi
        g = bpy.data.objects.new(f'slice{i}', None); link(g, rt); g.location = (0, 0, .004)
        pts = [(0, 0)] + [(R * math.cos(a0 + (a1 - a0) * k / 8), R * math.sin(a0 + (a1 - a0) * k / 8)) for k in range(9)]
        bm = bmesh.new(); vs = [bm.verts.new((x * .985, y * .985, .012)) for x, y in pts]
        f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=Vector((0, 0, -.008)), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        top = from_bm(f'slice{i}_top', bm, PZ, g); uv_box(top, .25)
        crust = torus(f'slice{i}_crust', R - .008, .011, (0, 0, .01), CR, g, 64, 12, arc=a1 - a0 - .01, a0=a0 + .005); uv_cyl(crust, .1)
        rnd = random.Random(i)
        for k in range(2):
            a = rnd.uniform(a0 + .15, a1 - .15); rr = rnd.uniform(.05, .12)
            cyl(f'slice{i}_pep{k}', .016, .003, (rr * math.cos(a), rr * math.sin(a), .012), mat('Pepperoni', 0xa8321f, 0, .35, coat=.6), g, 24)
        for k in range(2):
            a = rnd.uniform(a0 + .1, a1 - .1); rr = rnd.uniform(.03, .13)
            sphere(f'slice{i}_olive{k}', .005, (rr * math.cos(a), rr * math.sin(a), .013), mat('Olive', 0x1d1a1a, 0, .2, coat=.8), g, 12, 6, (1, 1, .5))
        if i == 0:
            am = (a0 + a1) / 2
            clip(g, 'lift', 'location', [(0, (0, 0, .004)), (1.2, (.05 * math.cos(am), .05 * math.sin(am), .09))])
            clip(g, 'lift', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (-.35 * math.sin(am), .35 * math.cos(am), 0))])
    rest(1.0)

# ------------------------------------------------------------ burger + fries
def burger_fries(rt):
    BN = mat('Bun', 0xffffff, 0, .45, tex='bread_col.jpg', ntex='bread_nrm.jpg', coat=.5)
    paper = mesh_obj('wrap_paper', [(-.16, -.12, .001), (.16, -.12, .001), (.16, .12, .001), (-.16, .12, .001)], [(0, 1, 2, 3)], mat('WrapPaper', 0xf1ead9, 0, .7, double=True), rt)
    x0 = -.05
    b = lathe('bun_bottom', [(0, 0), (.055, 0), (.06, .01), (.058, .022), (0, .022)], (x0, 0, .002), BN, rt, 48); uv_box(b, .1)
    p = blob('patty', .058, (x0, 0, .032), mat('Patty', 0x4a2a1a, 0, .6), rt, (1.05, 1.05, .2), .08, 1, 3)
    mesh_obj('cheese', [(x0 - .055, -.055, .045), (x0 + .055, -.055, .045), (x0 + .055, .055, .045), (x0 - .055, .055, .045)], [(0, 1, 2, 3)], mat('Cheese', 0xf2b230, 0, .3, coat=.5, double=True), rt).rotation_euler = (0, 0, .4)
    bpy.data.objects['cheese'].location = (0, 0, 0)
    for i in range(2): cyl(f'tomato{i}', .028, .007, (x0 + (i - .5) * .03, 0, .047), mat('Tomato', 0xd8352a, 0, .25, coat=.8), rt, 24)
    l = blob('lettuce', .062, (x0, 0, .058), mat('Lettuce', 0x6fbf4a, 0, .45, coat=.3, double=True), rt, (1.05, 1.05, .12), .35, 7, 3)
    top = lathe('bun_top', [(0, .0), (.06, 0), (.062, .012), (.055, .035), (.035, .05), (0, .056)], (x0, 0, .062), BN, rt, 48); uv_box(top, .1)
    rnd = random.Random(6)
    for i in range(40):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .05); z = .062 + .056 * (1 - (r / .062) ** 2) ** .9
        s = sphere(f'seed{i}', .0022, (x0 + r * math.cos(a), r * math.sin(a), z), mat('Sesame', 0xf4e6c5, 0, .5), rt, 6, 3, (1, 1.8, .5)); s.rotation_euler = (0, 0, a)
    # fries carton
    R = mat('CartonRed', 0xd3232d, 0, .5)
    bm = bmesh.new()
    for (x, y, z) in [(-.035, -.02, 0), (.035, -.02, 0), (.035, .02, 0), (-.035, .02, 0), (-.045, -.025, .1), (.045, -.025, .1), (.045, .025, .1), (-.045, .025, .1)]: bm.verts.new((x, y, z))
    bm.verts.ensure_lookup_table(); v = bm.verts
    for f in ((0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in f])
    ct = from_bm('carton', bm, R, rt); ct.location = (.09, .02, .002); solidify(ct, .002)
    text('carton_logo', 'K', .04, (.09, -.0035, .04), mat('White', 0xffffff, 0, .4), rt, .001)
    F = mat('Fries', 0xf0b84a, 0, .45, coat=.3)
    for i in range(22):
        x = .09 + rnd.uniform(-.035, .035); y = .02 + rnd.uniform(-.017, .017)
        box(f'fry{i}', (.008, .008, rnd.uniform(.09, .13)), (x, y, .06 + rnd.uniform(0, .03)), F, rt, bev=.0015, rot=(rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), rnd.uniform(0, 1)))
    cyl('ketchup_cup', .02, .018, (.1, -.08, .001), mat('White', 0xffffff, 0, .4), rt, 24)
    cyl('ketchup', .018, .003, (.1, -.08, .016), M_sauce(0xb81f12, 'Ketchup'), rt, 24)

# ------------------------------------------------------------ birthday cake (candles 'flicker')
def birthday_cake(rt):
    plate('cake_board', .15, rt, m=mat('CakeBoard', 0xe8e2d4, .2, .4), depth=.008)
    cake = cyl('cake', .11, .085, (0, 0, .008), mat('Icing', 0xfdf7f0, 0, .35, coat=.5), rt, 64)
    torus('top_border', .1, .009, (0, 0, .093), mat('Icing', 0xfdf7f0, 0, .35, coat=.5), rt, 48, 12)
    torus('base_border', .11, .009, (0, 0, .013), mat('Icing', 0xfdf7f0, 0, .35, coat=.5), rt, 48, 12)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        sphere(f'swirl{i}', .009, (.1 * math.cos(a), .1 * math.sin(a), .1), mat('Cream', 0xfffaf2, 0, .35, coat=.4), rt, 12, 8, (1, 1, 1.3))
    ST = mat('Strawberry', 0xd5222f, 0, .25, coat=.9)
    for i in range(8):
        a = i / 8 * 2 * math.pi + .2
        s = sphere(f'berry{i}', .012, (.075 * math.cos(a), .075 * math.sin(a), .103), ST, rt, 16, 10, (1, 1, 1.35))
        cyl(f'berry{i}_leaf', .007, .003, (.075 * math.cos(a), .075 * math.sin(a), .118), mat('Leaf', 0x3f8f3a, 0, .4), rt, 6)
    cyl('drip_band', .1105, .012, (0, 0, .078), mat('Choco', 0x4b2a1a, 0, .2, coat=.9), rt, 64)
    text('plaque', 'KURO', .022, (0, -.02, .096), mat('Choco', 0x4b2a1a, 0, .2, coat=.9), rt, .002, rot=(0, 0, 0))
    cols = [0x5ab8ff, 0xff7ab0, 0xffd24a, 0x7be07b, TEAL]
    for i in range(5):
        a = i / 5 * 2 * math.pi + .6; x, y = .04 * math.cos(a), .04 * math.sin(a)
        cyl(f'candle{i}', .0035, .055, (x, y, .093), mat(f'Candle{i}', cols[i], 0, .4), rt, 12)
        cyl(f'wick{i}', .0006, .006, (x, y, .148), mat('Wick', 0x1d1d22, 0, .6), rt, 6)
        fl = sphere(f'flame{i}', .004, (x, y, .157), M_glow('Flame', 0xffb347, 12), rt, 12, 8, (1, 1, 2.2))
        ph = i * .13
        clip(fl, 'flicker', 'scale', [(0, (1, 1, 1)), (.17 + ph * .2, (.85, .85, 1.15)), (.33, (1.08, 1.08, .9)), (.5 + ph * .1, (.9, .9, 1.1)), (.7, (1, 1, 1))])
    knife = box('cake_knife', (.022, .16, .002), (.16, -.05, .006), M_steel(), rt, bev=.0008, rot=(0, 0, .5))

# ------------------------------------------------------------ fruit bowl
def fruit_bowl(rt):
    bowl('bowl', .14, .07, rt, (0, 0, 0), mat('BowlWood', 0xffffff, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', coat=.4), .45)
    def apple(nm, loc, col, s=.038):
        a = lathe(nm, [(0, 0), (s * .35, s * .05), (s * .85, s * .35), (s, s * .9), (s * .85, s * 1.5), (s * .45, s * 1.75), (s * .15, s * 1.6), (0, s * 1.55)], loc, mat(f'Apple{col:06x}', col, 0, .3, coat=.8), rt, 32)
        cyl(nm + '_stem', .0025, .018, (loc[0], loc[1], loc[2] + s * 1.5), mat('Stem', 0x5a3c22, 0, .6), rt, 6, rot=(.2, 0, 0))
        return a
    apple('apple0', (-.04, -.02, .03), 0xc8232c); apple('apple1', (.035, -.03, .03), 0xd93a2a); apple('apple2', (.0, .05, .045), 0x8ec43a)
    for i, (x, y) in enumerate(((.07, .04), (-.07, .045))):
        o = sphere(f'orange{i}', .036, (x, y, .065), mat('Orange', 0xf28c1e, 0, .45, coat=.3, ntex='sponge_nrm.jpg', nstr=.4), rt, 32, 16); uv_box(o, .08)
    # banana bunch draped over the rim
    Y = mat('Banana', 0xf2d23c, 0, .45, coat=.3)
    for i in range(4):
        pts = [(-.1 + i * .012, -.05 + i * .02, .09 + i * .004), (-.02 + i * .012, -.075 + i * .02, .11), (.06 + i * .012, -.06 + i * .02, .1), (.12 + i * .01, -.03 + i * .02, .07)]
        tube(f'banana{i}', bezier_pts(pts, 20), .014, Y, rt, 10)
    cyl('banana_crown', .012, .02, (-.105, -.03, .085), mat('Stem', 0x5a3c22, 0, .6), rt, 8, rot=(0, -1.2, 0))
    G = mat('Grape', 0x5b2a6b, 0, .2, coat=.9)
    rnd = random.Random(1)
    for i in range(18):
        z = .1 - (i // 5) * .013
        sphere(f'grape{i}', .0095, (-.02 + rnd.uniform(-.02, .02) * (1 - i / 22), .0 + rnd.uniform(-.02, .02), z + .03), G, rt, 14, 8)

# ------------------------------------------------------------ bread board
def bread_set(rt):
    box('board', (.42, .26, .02), (0, 0, .01), M_wood(), rt, bev=.005)
    BR = mat('Bread', 0xffffff, 0, .5, tex='bread_col.jpg', ntex='bread_nrm.jpg', coat=.3)
    loaf = blob('loaf', .07, (-.08, .02, .07), BR, rt, (1.8, 1, .75), .08, 2); uv_box(loaf, .15)
    for i in range(4):
        box(f'score{i}', (.008, .09, .005), (-.17 + i * .06, .02, .118), mat('Crumb', 0xf3dfb2, 0, .7), rt, rot=(0, .3, .25))
    for k, (x, y, rz) in enumerate(((.1, .05, .3), (.14, -.06, -.4))):
        g = bpy.data.objects.new(f'croissant{k}', None); link(g, rt); g.location = (x, y, .02); g.rotation_euler = (0, 0, rz)
        for i in range(7):
            t = (i - 3) / 3; r = .022 * (1 - .55 * abs(t))
            s = sphere(f'croissant{k}_seg{i}', r, (t * .05, -.018 * t * t, r * .8), BR, g, 20, 10, (1.2, 1, .9)); uv_box(s, .1)
    sl = box('slice', (.012, .09, .085), (.0, -.085, .062), mat('Crumb', 0xf3dfb2, 0, .7, ntex='sponge_nrm.jpg', nstr=.6), rt, bev=.02, rot=(0, 1.35, .2)); uv_box(sl, .1)
    box('knife', (.03, .22, .002), (.06, -.1, .022), M_steel(), rt, bev=.001, rot=(0, 0, 1.2))

# ------------------------------------------------------------ bubble tea
def bubble_tea(rt):
    P = M_plastic_clear()
    lathe('cup', [(0, 0), (.032, 0), (.034, .003), (.043, .14), (.041, .14), (.032, .004), (0, .004)], (0, 0, 0), P, rt, 48, close_top=False, close_bot=False)
    lev = bpy.data.objects.new('tea_level', None); link(lev, rt); lev.location = (0, 0, .004)
    lathe('milk_tea', [(0, 0), (.0315, 0), (.0405, .125), (0, .125)], (0, 0, 0), mat('MilkTea', 0xc79b6c, 0, .3, transm=.15), lev, 48)
    clip(lev, 'sip', 'scale', [(0, (1, 1, 1)), (3, (1, 1, .5))])
    PE = mat('Tapioca', 0x1c120c, 0, .08, coat=1, transm=.3)
    rnd = random.Random(12)
    for i in range(34):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .026); z = .012 + (i // 11) * .013 + rnd.uniform(0, .004)
        sphere(f'pearl{i}', .0055, (r * math.cos(a), r * math.sin(a), z), PE, rt, 12, 8)
    cyl('seal', .042, .001, (0, 0, .14), mat('SealFilm', 0xffffff, 0, .3, alpha=.7, double=True), rt, 48)
    text('seal_logo', 'KURO', .012, (0, 0, .1412), mat('LogoTeal', TEAL, 0, .4), rt, .0002, rot=(0, 0, 0))
    tube('straw', [(.008, .005, .01), (.012, .005, .2)], .006, mat('StrawPink', 0xf06aa0, 0, .3, alpha=.85), rt, 16)

# ------------------------------------------------------------ drinks set: soda can, water bottle, banana milk
def drinks_set(rt):
    can = lathe('can', [(0, 0), (.026, 0), (.033, .01), (.033, .11), (.027, .122), (.027, .124), (0, .124)], (-.09, 0, 0), mat('CanTeal', TEAL, .8, .25, coat=.6), rt, 48)
    lathe('can_top', [(0, .1235), (.025, .1235), (.026, .126), (0, .126)], (-.09, 0, 0), mat('Alu', 0xd7dadd, 1, .25), rt, 48)
    box('pull_tab', (.012, .02, .001), (-.09, -.006, .1265), mat('Alu', 0xd7dadd, 1, .25), rt, bev=.0004)
    text('can_logo', 'KURO', .018, (-.09, -.0335, .06), mat('White', 0xffffff, 0, .4), rt, .0005)
    W = mat('BottleClear', 0xf2f8fb, 0, .03, transm=1, ior=1.45)
    lathe('bottle', [(0, 0), (.03, 0), (.032, .01), (.032, .14), (.028, .16), (.012, .19), (.012, .2), (0, .2)], (0, 0, 0), W, rt, 48)
    lathe('water', [(0, .002), (.0305, .002), (.0305, .16), (0, .16)], (0, 0, 0), mat('Water', 0xe6f4ff, 0, .02, transm=1, ior=1.33), rt, 48)
    cyl('cap', .0135, .016, (0, 0, .2), mat('CapBlue', 0x2a6ad6, 0, .4), rt, 24)
    cyl('label', .0325, .05, (0, 0, .07), mat('LabelBlue', 0x7cc4f2, 0, .4), rt, 48, cap=False)
    # banana milk (yellow jar with a short neck, foil top)
    lathe('banana_milk', [(0, 0), (.025, 0), (.035, .02), (.04, .055), (.036, .085), (.02, .1), (.016, .108), (.016, .112), (0, .112)], (.09, 0, 0),
          mat('BananaMilk', 0xf7dd55, 0, .3, transm=.25, coat=.5), rt, 48)
    cyl('foil', .0165, .002, (.09, 0, .112), mat('Foil', 0xe1e4e7, 1, .3), rt, 24)
    text('bm_label', 'BANANA', .011, (.09, -.0405, .05), mat('BrownInk', 0x6b3f1d, 0, .5), rt, .0004)

ASSETS = {'ka_kimbap_plate': kimbap_plate, 'ka_triangle_kimbap': triangle_kimbap, 'ka_tteokbokki': tteokbokki, 'ka_fried_chicken': fried_chicken,
          'ka_beer_mug': beer_mug, 'ka_samgyeopsal': samgyeopsal, 'ka_bibimbap': bibimbap, 'ka_hansik_tray': hansik_tray,
          'ka_iced_americano': iced_americano, 'ka_dosirak': dosirak, 'ka_pizza_box': pizza_box, 'ka_burger_fries': burger_fries,
          'ka_birthday_cake': birthday_cake, 'ka_fruit_bowl': fruit_bowl, 'ka_bread_set': bread_set, 'ka_bubble_tea': bubble_tea,
          'ka_drinks_set': drinks_set}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
