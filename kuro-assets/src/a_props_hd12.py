"""Props HD batch 12 (beauty, fashion & shopping): barber chair + pole (chair swivels, pole spins), salon styling station (scissors snip),
nail bar (UV lamp glows), clothing rack (garments sway), shoe boutique wall, jewellery showcase (ring tray turns), fitting room (curtain slides),
supermarket checkout (belt moves, scanner flashes), lipstick tester (bullets twist up), hat stand, gift-wrap table (ribbon unrolls),
folded-tee display table.
run: python3 a_props_hd12.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut, M_leather)
from a_props_hd2 import sculpt, E, spin_keys
from a_props_hd8 import blob

def M_fabric(name, c, tex=None): return mat(f'H12_Fab_{name}', c, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8, double=True)

TEE = [(-.1, 0), (.1, 0), (.1, .26), (.17, .24), (.21, .31), (.12, .38), (.05, .38), (.03, .36), (0, .355), (-.03, .36), (-.05, .38), (-.12, .38), (-.21, .31), (-.17, .24), (-.1, .26)]
DRESS = [(-.2, 0), (.2, 0), (.1, .45), (.09, .6), (.11, .78), (.06, .82), (.03, .78), (0, .76), (-.03, .78), (-.06, .82), (-.11, .78), (-.09, .6), (-.1, .45)]
COAT = [(-.17, 0), (.17, 0), (.16, .7), (.26, .55), (.29, .6), (.2, .8), (.08, .86), (0, .74), (-.08, .86), (-.2, .8), (-.29, .6), (-.26, .55), (-.16, .7)]

def garment(name, outline, m, parent, loc, thick=.03, scale=1.0):
    o = extrude_shape(name, [(x * scale, z * scale) for x, z in outline], thick, m, parent)
    o.location = loc; bevel(o, thick * .45, 3); subsurf(o, 1); uv_box(o, .3)
    return o

def hanger(name, parent, loc, m=None):
    h = node(name, parent, loc)
    m = m or M_walnut()
    tube(name + '_bar', [Vector((-.2, 0, -.07)), Vector((0, 0, -.015)), Vector((.2, 0, -.07)), Vector((-.2, 0, -.07))], .006, m, h, 6)
    tube(name + '_hook', [Vector((0, 0, -.015)), Vector((0, 0, .03)), Vector((.02, 0, .05)), Vector((0, 0, .065)), Vector((-.015, 0, .05))], .0025, M_chrome(), h, 6)
    return h

# ================================================================ 1. barber chair + pole
def barber_chair(rt):
    red = mat('BC_Leather', 0x8a1a1a, 0, .35, coat=.5, ntex='leather_black_nrm.jpg', nstr=.6)
    lathe('base', [(0, 0), (.3, 0), (.31, .02), (.28, .05), (.08, .07), (0, .07)], (0, 0, 0), M_chrome(), rt, 64)
    cyl('pump_col', .07, .35, (0, 0, .07), M_chrome(), rt, 32)
    cyl('pedal', .02, .18, (.0, -.1, .1), M_chrome(), rt, 12, rot=(math.pi / 2 + .3, 0, 0))
    sw = node('swivel', rt, (0, 0, .42))
    rbox('seat_frame', (.6, .55, .08), (0, 0, .04), M_chrome(), sw, .02)
    rbox('seat', (.52, .5, .14), (0, 0, .15), red, sw, .05)
    for k in range(4): rbox(f'seat_tuft{k}', (.48, .005, .01), (0, -.18 + k * .12, .22), mat('BC_Seam', 0x5a0a0a, 0, .4), sw, .002)
    rbox('back', (.5, .14, .62), (0, .25, .53), red, sw, .06, 4, (-.12, 0, 0))
    for k in range(5): rbox(f'back_tuft{k}', (.44, .005, .01), (0, .19 + k * .007, .32 + k * .1), mat('BC_Seam', 0x5a0a0a, 0, .4), sw, .002, 2, (-.12, 0, 0))
    rbox('headrest', (.26, .1, .14), (0, .36, .95), red, sw, .04, 3, (-.2, 0, 0))
    stick('head_post', (0, .33, .82), (0, .36, .9), .012, M_chrome(), sw, 8)
    for s in (-1, 1):
        rbox(f'arm{s}', (.1, .5, .07), (s * .33, -.02, .38), red, sw, .03)
        for y in (-.2, .17): stick(f'arm_post{s}{y}', (s * .33, y, .08), (s * .33, y, .34), .015, M_chrome(), sw, 10)
        rbox(f'arm_chrome{s}', (.1, .5, .02), (s * .33, -.02, .335), M_chrome(), sw, .008)
    rbox('footrest', (.45, .2, .03), (0, -.45, -.18), M_chrome(), sw, .01, 3, (.25, 0, 0))
    for s in (-1, 1): stick(f'foot_post{s}', (s * .2, -.3, .02), (s * .2, -.45, -.16), .015, M_chrome(), sw, 8)
    text_mesh('badge', 'KURO BARBER', .025, (0, -.27, -.1), M_gold(), sw, .0005, (math.pi / 2 + .25, 0, 0))
    # barber pole beside
    pb = node('pole', rt, (.75, .3, 0))
    lathe('pole_base', [(0, 0), (.1, 0), (.1, .04), (.06, .08), (0, .08)], (0, 0, 1.0), M_chrome(), pb, 32)
    cyl('pole_glass', .075, .6, (0, 0, 1.08), mat('BC_Glass', 0xffffff, 0, .02, transm=.92, ior=1.4), pb, 40)
    lathe('pole_cap', [(0, 0), (.1, 0), (.08, .06), (0, .12)], (0, 0, 1.68), M_chrome(), pb, 32)
    stick('pole_wall', (0, .0, 1.4), (0, .2, 1.4), .015, M_chrome(), pb, 8)
    sp = node('stripes', pb, (0, 0, 1.08))
    cyl('stripe_core', .06, .6, (0, 0, 0), mat('BC_White', 0xffffff, 0, .4, emit=0xffffff, emit_s=.6), sp, 32)
    for k, c in enumerate((0xd81a1a, 0x1a3ad8)):
        pts = [Vector((math.cos(t * .2 + k * math.pi) * .062, math.sin(t * .2 + k * math.pi) * .062, t * .006)) for t in range(101)]
        tube(f'stripe{k}', pts, .012, mat(f'BC_Stripe{k}', c, 0, .4, emit=c, emit_s=.8), sp, 6).scale = (1, 1, 1)
    D = 3.0
    clip(sw, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (2.0, (0, 0, -.6)), (D, (0, 0, -.6))])
    spin_keys(sp, 2, 0, 2, 1) if False else clip(sp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi * 1.5))], linear=True)

# ================================================================ 2. salon station
def salon_station(rt):
    wood = mat('SS_Ash', 0xe8dcc8, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4)
    rbox('counter', (1.0, .4, .05), (0, .1, .82), mat('SS_Marble', 0xf2f0ec, 0, .2, coat=.8, ntex='stone_gray_nrm.jpg', nstr=.2), rt, .01)
    rbox('cabinet', (.96, .36, .78), (0, .12, .39), wood, rt, .01)
    for k in range(2): rbox(f'drawer{k}', (.45, .01, .3), (-.235 + k * .47, -.065, .55), wood, rt, .004); rbox(f'pull{k}', (.12, .015, .012), (-.235 + k * .47, -.075, .65), M_gold(), rt, .004)
    rbox('mirror_frame', (.9, .04, 1.1), (0, .3, 1.45), mat('SS_Frame', 0x1a1a1a, 0, .3), rt, .02)
    rbox('mirror', (.82, .01, 1.02), (0, .275, 1.45), mat('SS_Mirror', 0xffffff, 1, .02), rt, .004)
    bulbs = []
    for k in range(6):
        for s in (-1, 1):
            sphere(f'bulb{s}{k}', .028, (s * .43, .25, .98 + k * .19), M_glow('SS_Bulb', 0xfff2d8, 5), rt, 16, 10)
    # tools
    lathe('spray', [(0, 0), (.03, 0), (.03, .16), (.012, .18), (.012, .2), (0, .2)], (-.35, .05, .845), mat('SS_Spray', 0x1a1a1a, 0, .2, coat=.6), rt, 24)
    for k in range(4): cyl(f'brush_round{k}', .02 + k * .004, .08, (-.2 + k * .06, .2, .845), mat(f'SS_Brush{k}', [0x1a1a1a, 0xc8a878, 0x1a1a1a, 0x8a1a3a][k], 0, .7, ntex='carpet_gray_nrm.jpg', nstr=2), rt, 16)
    for k in range(4): stick(f'comb_tooth{k}', (.05 + k * .006, -.05, .848), (.05 + k * .006, -.02, .848), .0012, M_blackmatte(), rt, 4)
    rbox('comb', (.18, .02, .004), (.1, -.06, .848), M_blackmatte(), rt, .001)
    lathe('product_jar', [(0, 0), (.04, 0), (.04, .05), (0, .05)], (.3, .15, .845), mat('SS_Jar', 0xf2f2f2, 0, .2, coat=.8), rt, 32)
    lathe('jar_lid', [(0, 0), (.042, 0), (.042, .02), (0, .02)], (.3, .15, .895), M_gold(), rt, 32)
    # straightener
    for s in (-1, 1): rbox(f'iron_arm{s}', (.025, .22, .015), (.38, -.05, .855 + s * .009), M_blackgloss(), rt, .006)
    tube('iron_cord', [Vector((.38, .07, .86)), Vector((.42, .2, .9)), Vector((.46, .3, .7))], .004, M_blackmatte(), rt, 6)
    # scissors: two blades on a pivot, snipping
    sc = node('scissors', rt, (-.05, -.02, .852))
    for k, s in enumerate((-1, 1)):
        bl = node(f'blade{k}', sc, (0, 0, k * .002), (0, 0, s * .08))
        rbox(f'blade_m{k}', (.11, .012, .002), (.06, 0, 0), M_chrome(), bl, .001)
        torus(f'ring{k}', .018, .004, (-.04, s * .012, 0), M_blackgloss(), bl, 24, 6)
        stick(f'shank{k}', (-.02, s * .008, 0), (0, 0, 0), .0035, M_chrome(), bl, 6)
    cyl('pivot', .004, .006, (0, 0, -.001), M_chrome(), sc, 12)
    blades = [o for o in sc.children if o.name.startswith('blade')]
    # styling chair in front (simple)
    ch = node('chair', rt, (0, -.7, 0))
    lathe('chair_base', [(0, 0), (.27, 0), (.25, .03), (.06, .05), (0, .05)], (0, 0, 0), M_chrome(), ch, 48)
    cyl('chair_col', .05, .4, (0, 0, .05), M_chrome(), ch, 24)
    rbox('chair_seat', (.48, .46, .12), (0, 0, .5), mat('SS_Vinyl', 0x1a1a1a, 0, .3, coat=.4, ntex='leather_black_nrm.jpg'), ch, .05)
    rbox('chair_back', (.46, .1, .5), (0, -.2, .8), mat('SS_Vinyl', 0x1a1a1a, 0, .3, coat=.4), ch, .05, 3, (.1, 0, 0))
    D = 1.2
    for k, b in enumerate(blades):
        s = -1 if k == 0 else 1
        clip(b, 'snip', 'rotation_euler', [(i * .15, (0, 0, s * (.08 if i % 2 == 0 else .005))) for i in range(9)])

# ================================================================ 3. nail bar
def nail_station(rt):
    rbox('table', (.9, .45, .04), (0, 0, .74), mat('NS_Top', 0xf6f0f2, 0, .2, coat=.8), rt, .01)
    for s in (-1, 1): rbox(f'pedestal{s}', (.3, .42, .72), (s * .29, 0, .36), mat('NS_Cab', 0xf2c8d4, 0, .35, coat=.4), rt, .01)
    rbox('hand_rest', (.16, .1, .05), (0, -.08, .785), mat('NS_Pillow', 0xffffff, 0, .7, ntex='fabric_gray_nrm.jpg'), rt, .025)
    rbox('towel', (.3, .2, .006), (0, -.08, .763), mat('NS_Towel', 0xf28aa8, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, .003)
    # UV lamp: tunnel with glowing inside
    rbox('uv_shell', (.22, .2, .1), (.25, 0, .81), mat('NS_Lamp', 0xffffff, 0, .2, coat=.8), rt, .045)
    rbox('uv_mouth', (.17, .05, .06), (.25, -.08, .79), M_blackgloss(), rt, .02)
    gl = node('uv_glow', rt, (.25, -.06, .79)); gl.scale = (.001, .001, .001)
    rbox('uv_light', (.16, .14, .05), (0, .05, 0), M_glow('NS_UV', 0x8a5aff, 8), gl, .02)
    rbox('uv_display', (.05, .002, .02), (.25, -.1, .845), mat('NS_LCD', 0x1a1a1a, 0, .2, emit=0xffffff, emit_s=1), rt, .002)
    # polish rack
    rbox('rack', (.4, .08, .3), (-.25, .17, .9), mat('NS_Acrylic', 0xffffff, 0, .05, transm=.8), rt, .005)
    cols = [0xd81a3a, 0xf28aa8, 0x8a1a5a, 0xf2c8a8, 0x2a1a3a, 0xc83a1a, 0x8ac8f2, 0xf2e8d8, 0x6a2a8a, 0xd8a81a]
    for r in range(3):
        rbox(f'rack_shelf{r}', (.4, .08, .006), (-.25, .17, .76 + r * .1), mat('NS_Acrylic', 0xffffff, 0, .05, transm=.8), rt, .002)
        for k in range(7):
            c = cols[(k + r * 3) % len(cols)]
            x = -.42 + k * .055
            lathe(f'polish{r}{k}', [(0, 0), (.016, 0), (.018, .025), (.012, .035), (.005, .036), (0, .036)], (x, .17, .763 + r * .1), mat(f'NS_Pol{(k + r * 3) % 10}', c, 0, .05, coat=1, transm=.15), rt, 20)
            cyl(f'polish_cap{r}{k}', .006, .03, (x, .17, .799 + r * .1), M_blackgloss(), rt, 12)
    # a hand-model with painted nails
    hand = sculpt('hand_model', [E((-.02, -.08, .81), 1, (.04, .05, .015)), E((-.02, -.03, .81), 1, (.035, .02, .012))] + [E((-.045 + f * .015, .0 + (f in (1, 2)) * .01, .812), 1, (.0065, .025, .0065)) for f in range(4)] + [E((.02, -.07, .81), 1, (.008, .025, .008), (0, 0, -.7))], rt, mat('NS_Skin', 0xf2c8a8, 0, .45, coat=.2), .002, uv=.05)
    for f in range(4): sphere(f'nail{f}', .0055, (-.045 + f * .015, .02 + (f in (1, 2)) * .01, .818), mat('NS_Pol0', 0xd81a3a, 0, .05, coat=1, transm=.15), rt, 10, 6, (1, 1.4, .3))
    for k in range(3): stick(f'tool{k}', (-.15 + k * .02, -.18, .762), (-.15 + k * .02, -.05, .762), .002 + k * .0005, M_chrome(), rt, 6)
    rbox('file', (.012, .15, .003), (-.2, -.12, .762), mat('NS_File', 0xf2a8c8, 0, .9, ntex='sand_nrm.jpg', nstr=2), rt, .001)
    D = 1.5
    clip(gl, 'cure', 'scale', [(0, (.001, .001, .001)), (.3, (.001, .001, .001)), (.32, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 4. clothing rack
def clothing_rack(rt):
    ch = M_chrome()
    for s in (-1, 1):
        stick(f'upright{s}', (s * .7, 0, .08), (s * .7, 0, 1.6), .015, ch, rt, 12)
        stick(f'foot{s}', (s * .7, -.25, .06), (s * .7, .25, .06), .015, ch, rt, 12)
        for y in (-.25, .25): sphere(f'castor{s}{y}', .03, (s * .7, y, .03), M_blackmatte(), rt, 12, 8)
    stick('rail', (-.72, 0, 1.6), (.72, 0, 1.6), .013, ch, rt, 12)
    stick('base_rail', (-.7, 0, .15), (.7, 0, .15), .012, ch, rt, 12)
    items = [(TEE, 0xf2f2ee, .8), (DRESS, 0xd83a5a, 1.0), (COAT, 0xc8a878, .95), (TEE, 0x1a2a4a, .8), (DRESS, 0x2a6a4a, 1.0), (COAT, 0x2a2a2a, .95), (TEE, 0xf2c21a, .8), (DRESS, 0xf2e8d8, 1.0)]
    hs = []
    for k, (shape, c, sc) in enumerate(items):
        x = -.6 + k * .17
        h = hanger(f'hanger{k}', rt, (x, 0, 1.56), M_walnut() if k % 2 else mat('CR_HangerB', 0x1a1a1a, 0, .4))
        h.rotation_euler = (0, 0, math.pi / 2 + random.Random(k).uniform(-.12, .12))
        top = max(z for _, z in shape) * sc
        garment(f'garment{k}', shape, M_fabric(f'G{k}', c), h, (0, .015, -.06 - top), .035 if shape is not COAT else .05, sc)
        if shape is COAT:
            for b in range(3): sphere(f'button{k}{b}', .008, (0, -.012, -.2 - b * .12), M_gold(), h, 10, 6)
        hs.append(h)
    rbox('size_tag', (.03, .002, .04), (-.68, -.015, 1.55), mat('CR_Tag', 0xf2f2f2, 0, .5), rt, .001)
    D = 2.0
    for k, h in enumerate(hs):
        rz = h.rotation_euler.z; ph = k * .7
        clip(h, 'sway', 'rotation_euler', [(i * .25, (.05 * math.sin(i * 1.6 + ph), 0, rz + .06 * math.sin(i * 1.3 + ph))) for i in range(9)])

# ================================================================ 5. shoe boutique wall
def heel(name, parent, loc, c, rz=0):
    h = node(name, parent, loc, (0, 0, rz))
    m = mat(f'HE_{c:06x}', c, 0, .2, coat=.9)
    sculpt(name + '_upper', [E((0, -.07, .025), 1, (.035, .05, .025)), E((0, .02, .045), 1, (.032, .06, .02)), E((0, -.075, .028), 1, (.03, .045, .018), neg=True), E((0, .03, .06), 1, (.027, .055, .02), neg=True)], h, m, .0035, uv=.05)
    sole = tube(name + '_sole', [Vector((0, -.11, .003)), Vector((0, -.05, .006)), Vector((0, .02, .045)), Vector((0, .08, .075))], .022, M_blackgloss(), h, 8); sole.scale = (1.15, 1, .18)
    cyl(name + '_heel', .008, .075, (0, .075, 0), m, h, 12, r2=.012)
    return h

def shoe_wall(rt):
    wood = mat('SW_Walnut', 0xffffff, 0, .4, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', coat=.4)
    rbox('backboard', (1.6, .04, 2.0), (0, .2, 1.0), mat('SW_Wall', 0xece4d8, 0, .8), rt, .006)
    shelves = []
    for r in range(4):
        z = .35 + r * .42
        rbox(f'shelf{r}', (1.5, .3, .025), (0, .05, z), wood, rt, .006)
        sphere(f'spot{r}', .015, (0, .17, z + .35), M_glow('SW_Spot', 0xfff2d8, 6), rt, 12, 8)
        rbox(f'led{r}', (1.4, .01, .008), (0, .17, z + .4), M_glow('SW_LED', 0xfff2d8, 4), rt, .002)
    cols = [0xd81a3a, 0x1a1a1a, 0xf2d8c8, 0xc8a878, 0x2a4ac8, 0xf2f2f2]
    rnd = random.Random(8)
    for r in range(3):
        for k in range(4):
            x = -.55 + k * .37; z = .35 + r * .42 + .013
            kind = (r + k) % 3
            if kind == 0:
                heel(f'heel{r}{k}', rt, (x - .04, .05, z), cols[(r * 4 + k) % 6], .4); heel(f'heelb{r}{k}', rt, (x + .05, .07, z), cols[(r * 4 + k) % 6], .5)
            elif kind == 1:   # loafer / sneaker
                m = mat(f'SW_Leather{k}', [0x5a2a14, 0x1a1a1a, 0xf2f2f2, 0x8a5a3a][k], 0, .35, coat=.4, ntex='leather_brown_nrm.jpg')
                for j in range(2):
                    sculpt(f'loafer{r}{k}{j}', [E((x - .04 + j * .08, .05, z + .03), 1, (.04, .12, .03)), E((x - .04 + j * .08, .1, z + .045), 1, (.03, .045, .02), neg=True)], rt, m, .004, uv=.05)
                    rbox(f'loafer_sole{r}{k}{j}', (.075, .24, .012), (x - .04 + j * .08, .05, z + .006), mat('SW_Sole', 0xe8dcc8, 0, .6), rt, .02)
            else:             # ankle boot
                m = mat(f'SW_Boot{k}', [0x3a2414, 0x1a1a1a, 0x8a6a4a, 0x5a1a1a][k], 0, .4, coat=.3, ntex='leather_brown_nrm.jpg')
                for j in range(2):
                    sculpt(f'boot{r}{k}{j}', [E((x - .04 + j * .08, .03, z + .04), 1, (.04, .1, .04)), E((x - .04 + j * .08, .08, z + .12), 1, (.04, .045, .1))], rt, m, .004, uv=.05)
                    rbox(f'boot_heel{r}{k}{j}', (.05, .05, .03), (x - .04 + j * .08, .1, z + .015), M_blackmatte(), rt, .006)
    # bench and foot measurer
    rbox('bench', (1.0, .4, .06), (0, -.7, .42), mat('SW_Velvet', 0x2a4a3a, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, .03)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'bench_leg{sx}{sy}', (sx * .45, -.7 + sy * .16, 0), (sx * .45, -.7 + sy * .16, .39), .015, M_gold(), rt, 8)
    rbox('measurer', (.12, .32, .02), (.3, -1.05, .01), M_satin(), rt, .01)
    rbox('mirror_floor', (.3, .02, .5), (.6, -.9, .25), mat('SW_Mirror', 0xffffff, 1, .02), rt, .02, 3, (.2, 0, -.3))

# ================================================================ 6. jewellery showcase
def jewelry_showcase(rt):
    rbox('case_body', (1.2, .55, .8), (0, 0, .4), mat('JS_Body', 0x1a1a1e, 0, .2, coat=.8), rt, .01)
    rbox('case_trim', (1.22, .57, .02), (0, 0, .81), M_gold(), rt, .005)
    rbox('velvet', (1.12, .48, .01), (0, 0, .825), mat('JS_Velvet', 0x1a2a4a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.2), rt, .004)
    rbox('glass_top', (1.18, .53, .01), (0, 0, 1.06), mat('JS_Glass', 0xffffff, 0, .01, transm=1, ior=1.5), rt, .003)
    for s in (-1, 1):
        rbox(f'glass_side{s}', (.01, .53, .23), (s * .59, 0, .945), mat('JS_Glass', 0xffffff, 0, .01, transm=1, ior=1.5), rt, .002)
        rbox(f'glass_fb{s}', (1.18, .01, .23), (0, s * .265, .945), mat('JS_Glass', 0xffffff, 0, .01, transm=1, ior=1.5), rt, .002)
    rbox('led_strip', (1.1, .01, .006), (0, .25, 1.05), M_glow('JS_LED', 0xfff8ee, 8), rt, .002)
    # rotating ring tray
    tr = node('ring_tray', rt, (-.3, 0, .83))
    lathe('tray_m', [(0, 0), (.16, 0), (.16, .03), (0, .03)], (0, 0, 0), mat('JS_Velvet', 0x1a2a4a, 0, .9), tr, 48)
    for k in range(8):
        a = 2 * math.pi * k / 8
        r = node(f'ring{k}', tr, (math.cos(a) * .11, math.sin(a) * .11, .045), (math.pi / 2, 0, a + math.pi / 2))
        torus(f'band{k}', .012, .0022, (0, 0, 0), M_gold() if k % 2 else M_chrome(), r, 32, 8)
        sphere(f'stone{k}', .0045, (0, .0145, 0), mat('JS_Diamond', 0xffffff, 0, 0, transm=1, ior=2.4) if k % 3 else mat('JS_Ruby', 0xd81a3a, 0, 0, transm=.8, ior=1.8), r, 12, 8)
    # necklace bust & watch pillows
    sculpt('bust', [E((.15, .0, .95), 1, (.07, .04, .1)), E((.15, .0, 1.04), 1, (.025, .025, .04))], rt, mat('JS_BustVel', 0x1a1a1e, 0, .8, ntex='carpet_gray_nrm.jpg'), .004, uv=.1)
    pts = [Vector((.15 + math.cos(t) * .055, -.035 + math.sin(t) * .02 - .015, 1.0 - .06 * math.sin(t))) for t in [math.pi + i * math.pi / 20 for i in range(21)]]
    for i, p in enumerate(pts): sphere(f'pearl{i}', .005, p, mat('JS_Pearl', 0xf6f2ea, 0, .15, coat=1), rt, 10, 6)
    sphere('pendant', .012, (.15, -.06, .935), mat('JS_Emerald', 0x1ab86a, 0, 0, transm=.8, ior=1.6), rt, 12, 8, (1, .5, 1.3))
    for k in range(3):
        x = .35 + k * .09
        rbox(f'pillow{k}', (.06, .05, .04), (x, 0, .85), mat('JS_Pillow', 0xf2ece0, 0, .8, ntex='leather_brown_nrm.jpg'), rt, .018)
        torus(f'watchband{k}', .028, .006, (x, 0, .85), M_chrome() if k != 1 else M_gold(), rt, 32, 6, (0, math.pi / 2, 0)).scale = (1, 1, 1.3)
        cyl(f'watchcase{k}', .018, .01, (x, -.002, .893), M_chrome() if k != 1 else M_gold(), rt, 32)
        cyl(f'dial{k}', .015, .002, (x, -.002, .903), mat(f'JS_Dial{k}', [0x1a2a4a, 0xf2f2f2, 0x1a1a1a][k], 0, .2), rt, 32)
    rbox('price_card', (.05, .002, .03), (-.1, -.15, .84), mat('JS_Card', 0xf2f2f2, 0, .5), rt, .001, 2, (-.4, 0, 0))
    D = 6.0
    clip(tr, 'turn', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)

# ================================================================ 7. fitting room
def fitting_room(rt):
    wall = mat('FR_Wall', 0xf2ece4, 0, .8)
    rbox('floor', (1.1, 1.1, .02), (0, 0, .01), mat('FR_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg'), rt, .004)
    for s in (-1, 1): rbox(f'side{s}', (.04, 1.1, 2.2), (s * .55, 0, 1.1), wall, rt, .005)
    rbox('back', (1.1, .04, 2.2), (0, .55, 1.1), wall, rt, .005)
    rbox('mirror', (.5, .01, 1.5), (0, .525, 1.1), mat('FR_Mirror', 0xffffff, 1, .02), rt, .01)
    rbox('mirror_frame', (.54, .015, 1.54), (0, .53, 1.1), M_gold(), rt, .01)
    for k in range(3): stick(f'hook{k}', (.53, -.2 + k * .2, 1.7), (.48, -.2 + k * .2, 1.72), .006, M_gold(), rt, 8)
    garment('hung_dress', DRESS, M_fabric('FRDress', 0x1a1a1a), rt, (.5, -.2, .85), .03, .9).rotation_euler = (0, 0, math.pi / 2)
    rbox('stool', (.35, .35, .05), (-.3, .3, .45), mat('FR_Velvet', 0xd8a8b8, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, .02)
    for k in range(4): stick(f'stool_leg{k}', (-.3 + (k % 2 - .5) * .28, .3 + (k // 2 - .5) * .28, 0), (-.3 + (k % 2 - .5) * .28, .3 + (k // 2 - .5) * .28, .43), .012, M_gold(), rt, 8)
    sculpt('shopping_bag', [E((-.35, .3, .58), 1, (.09, .04, .1))], rt, mat('FR_Bag', 0xf2f2f2, 0, .6), .004, uv=.1)
    stick('rod', (-.55, -.55, 2.1), (.55, -.55, 2.1), .012, M_gold(), rt, 10)
    rbox('header', (1.12, .06, .14), (0, -.55, 2.27), wall, rt, .01)
    text_mesh('header_txt', 'FITTING', .05, (0, -.582, 2.25), M_gold(), rt, .0006)
    # curtain: pleated sheet whose x-scale gathers to one side
    cur = node('curtain', rt, (-.53, -.55, 2.08))
    verts, faces = [], []
    NX, NZ = 48, 8
    for i in range(NX + 1):
        for j in range(NZ + 1):
            x = i / NX * 1.06; z = -j / NZ * 1.95
            verts.append((x, .025 * math.sin(i * math.pi / 2), z))
    for i in range(NX):
        for j in range(NZ):
            a = i * (NZ + 1) + j; faces.append((a, a + 1, a + NZ + 2, a + NZ + 1))
    c = mesh_obj('curtain_mesh', verts, faces, mat('FR_Curtain', 0x8a1a2a, 0, .85, ntex='fabric_red_nrm.jpg', nstr=.6, double=True), cur, smooth=True); solidify(c, .004); uv_box(c, .4)
    for i in range(0, NX + 1, 4): torus(f'ring{i}', .014, .003, (i / NX * 1.06, 0, .02), M_gold(), cur, 16, 4, (0, math.pi / 2, 0))
    D = 1.6
    clip(cur, 'open', 'scale', [(0, (1, 1, 1)), (.3, (1, 1, 1)), (1.2, (.25, 1.8, 1)), (D, (.25, 1.8, 1))])
    rest(1.6)

# ================================================================ 8. supermarket checkout
def checkout_counter(rt):
    body = mat('CK_Body', 0xd8d8d2, .2, .4)
    rbox('counter', (1.8, .6, .85), (0, 0, .425), body, rt, .01)
    rbox('belt_frame', (1.2, .5, .03), (-.3, 0, .86), M_satin(), rt, .006)
    # belt: textured band whose items slide toward the scanner
    rbox('belt', (1.15, .44, .006), (-.3, 0, .875), mat('CK_Belt', 0x1a1a1a, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=2), rt, .002)
    for s in (-1, 1): rbox(f'belt_rail{s}', (1.2, .02, .04), (-.3, s * .24, .89), M_satin(), rt, .006)
    rbox('divider', (.04, .4, .04), (-.65, 0, .9), mat('CK_Divider', 0xf2c21a, 0, .4), rt, .01)
    items = node('items', rt, (0, 0, .878))
    rbox('cereal', (.16, .06, .24), (-.75, .08, .12), mat('CK_Cereal', 0xf28a1a, 0, .5), items, .004)
    text_mesh('cereal_txt', 'KURO', .03, (-.75, .049, .18), M_blackgloss(), items, .0005)
    lathe('milk_jug', [(0, 0), (.05, 0), (.05, .16), (.02, .19), (.02, .21), (0, .21)], (-.55, -.1, 0), mat('CK_Milk', 0xf6f6ff, 0, .3, coat=.3), items, 6)
    cyl('milk_cap', .022, .02, (-.55, -.1, .21), mat('CK_Cap', 0x1a6ac8, 0, .4), items, 16)
    for k in range(3): blob(f'apple{k}', .04, (-.42 + k * .07, .1, .04), mat('CK_Apple', 0xc81a1a, 0, .25, coat=.6), items, k, .08, 3)
    sculpt('bread', [E((-.3, -.12, .05), 1, (.12, .05, .05))], items, mat('CK_Bread', 0xc8803a, 0, .6, ntex='bread_nrm.jpg'), .004, uv=.1)
    rbox('egg_carton', (.12, .25, .06), (-.95, -.1, .03), mat('CK_Carton', 0xc8b89a, 0, .9), items, .01)
    # scanner glass + flash
    rbox('scanner_glass', (.25, .25, .005), (.45, 0, .853), mat('CK_ScanGlass', 0x1a2a1a, 0, .05, coat=1), rt, .004)
    rbox('scanner_tower', (.25, .06, .2), (.45, .22, .95), M_blackgloss(), rt, .01)
    fl = node('scan_flash', rt, (.45, 0, .857)); fl.scale = (.001, .001, .001)
    rbox('flash_plane', (.22, .22, .002), (0, 0, 0), M_glow('CK_Red', 0xff2a1a, 10), fl, .001)
    # POS screen, card reader, bag carousel
    stick('pos_pole', (.75, .2, .85), (.75, .2, 1.2), .02, M_satin(), rt, 10)
    rbox('pos_screen', (.3, .03, .22), (.75, .18, 1.3), M_blackgloss(), rt, .01, 3, (.3, 0, 0))
    rbox('pos_display', (.27, .005, .19), (.75, .163, 1.3), mat('CK_Screen', 0x1a4a8a, 0, .2, emit=0x3a8ae8, emit_s=1.2), rt, .004, 2, (.3, 0, 0))
    rbox('card_reader', (.08, .14, .05), (.75, -.15, .88), M_blackgloss(), rt, .01, 3, (.4, 0, 0))
    rbox('bag_rack', (.3, .3, .02), (.75, -.6, .7), M_satin(), rt, .005)
    for s in (-1, 1): stick(f'bag_post{s}', (.75 + s * .14, -.6, .7), (.75 + s * .14, -.6, 1.05), .008, M_satin(), rt, 8)
    sculpt('bag', [E((.75, -.6, .85), 1, (.14, .12, .16))], rt, mat('CK_Bag', 0xf2f2f2, 0, .6, alpha=.85), .006, uv=.1)
    rbox('lane_sign', (.25, .03, .2), (-.85, .2, 1.6), mat('CK_Sign', 0x1a8a4a, 0, .4), rt, .01)
    text_mesh('lane_num', '3', .12, (-.85, .183, 1.56), mat('CK_White', 0xffffff, 0, .4, emit=0xffffff, emit_s=1), rt, .001)
    stick('sign_pole', (-.85, .2, .85), (-.85, .2, 1.5), .015, M_satin(), rt, 8)
    D = 2.0
    clip(items, 'scan', 'location', [(0, (0, 0, .878)), (D, (.35, 0, .878))], linear=True)
    clip(fl, 'scan', 'scale', [(0, (.001, .001, .001)), (.9, (.001, .001, .001)), (.95, (1, 1, 1)), (1.05, (.001, .001, .001)), (1.6, (.001, .001, .001)), (1.65, (1, 1, 1)), (1.75, (.001, .001, .001)), (D, (.001, .001, .001))])

# ================================================================ 9. lipstick tester
def lipstick_display(rt):
    rbox('stand', (.5, .25, .08), (0, 0, .04), mat('LS_Stand', 0xf2f2f2, 0, .15, coat=.9), rt, .015, 3, (-.15, 0, 0))
    rbox('stand_back', (.5, .03, .3), (0, .12, .15), mat('LS_Stand', 0xf2f2f2, 0, .15, coat=.9), rt, .012)
    text_mesh('brand', 'KURO BEAUTY', .03, (0, .104, .25), M_gold(), rt, .0006)
    cols = [0xc8102a, 0xd83a5a, 0xa81a3a, 0xf28aa0, 0x8a1a2a, 0xe85a3a, 0xd88a8a, 0x5a1a2a]
    bullets = []
    for r in range(2):
        for k in range(4):
            x = -.15 + k * .1; y = -.05 + r * .08; z = .085 + r * .012
            c = cols[r * 4 + k]
            lathe(f'tube{r}{k}', [(0, 0), (.011, 0), (.011, .055), (0, .055)], (x, y, z), M_gold(), rt, 24)
            lathe(f'collar{r}{k}', [(0, 0), (.0095, 0), (.0095, .012), (0, .012)], (x, y, z + .055), M_chrome(), rt, 24)
            b = node(f'bullet{r}{k}', rt, (x, y, z + .045))
            lathe(f'bullet_m{r}{k}', [(0, 0), (.008, 0), (.008, .025), (.004, .034), (0, .036)], (0, 0, 0), mat(f'LS_Bullet{r * 4 + k}', c, 0, .25, coat=.5), b, 24).rotation_euler = (0, .35, 0)
            bullets.append(b)
            cyl(f'swatch{r}{k}', .012, .002, (x, -.115, .07 + r * .0), mat(f'LS_Bullet{r * 4 + k}', c, 0, .25), rt, 20)
    # one open lipstick lying with its cap
    lathe('lying_tube', [(0, 0), (.011, 0), (.011, .07), (0, .07)], (.33, -.12, .011), M_gold(), rt, 24).rotation_euler = (0, math.pi / 2, .3)
    lathe('lying_cap', [(0, 0), (.012, 0), (.012, .05), (0, .05)], (.36, .02, .012), M_blackgloss(), rt, 24).rotation_euler = (0, math.pi / 2, .4)
    for k in range(3): cyl(f'compact{k}', .035, .012, (-.32 + k * .03, -.05 + k * .02, k * .012), mat(f'LS_Compact{k}', [0x1a1a1a, 0xf2d8c8, 0xd8a8b8][k], 0, .2, coat=.8), rt, 32)
    rbox('mirror', (.12, .005, .16), (-.25, .1, .1), mat('LS_Mirror', 0xffffff, 1, .02), rt, .02, 3, (-.2, 0, 0))
    D = 2.0
    for k, b in enumerate(bullets):
        t0 = .1 + k * .15; z = b.location.z
        clip(b, 'twist', 'location', [(0, (b.location.x, b.location.y, z)), (t0, (b.location.x, b.location.y, z)), (t0 + .4, (b.location.x, b.location.y, z + .03)), (D, (b.location.x, b.location.y, z + .03))])
        clip(b, 'twist', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .4, (0, 0, 3.0)), (D, (0, 0, 3.0))])
    rest(2.0)

# ================================================================ 10. hat stand
def hat_stand(rt):
    lathe('base', [(0, 0), (.22, 0), (.22, .03), (.04, .05), (0, .05)], (0, 0, 0), M_walnut(), rt, 48)
    stick('pole', (0, 0, .05), (0, 0, 1.75), .02, M_walnut(), rt, 12)
    sphere('finial', .035, (0, 0, 1.77), M_gold(), rt, 16, 10)
    hats = []
    for k, (h, a) in enumerate(((1.68, 0), (1.5, 2.1), (1.35, 4.2))):
        stick(f'peg{k}', (0, 0, h - .05), (math.cos(a) * .18, math.sin(a) * .18, h + .02), .01, M_walnut(), rt, 8)
        sphere(f'peg_end{k}', .016, (math.cos(a) * .18, math.sin(a) * .18, h + .02), M_walnut(), rt, 12, 8)
        hats.append((math.cos(a) * .2, math.sin(a) * .2, h + .03, a))
    # fedora
    x, y, z, a = hats[0]
    f = node('fedora', rt, (x, y, z), (.25, 0, a))
    lathe('fedora_m', [(0, 0), (.17, 0), (.175, .008), (.165, .01), (.1, .012), (.095, .09), (.06, .11), (.0, .1)], (0, 0, 0), mat('HS_Felt', 0x3a3a42, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.2), f, 48).scale = (1, 1.15, 1)
    cyl('fedora_band', .098, .025, (0, 0, .012), mat('HS_Band', 0x1a1a1a, 0, .5), f, 48).scale = (1, 1.15, 1)
    # beret
    x, y, z, a = hats[1]
    b = node('beret', rt, (x, y, z), (.3, -.1, a))
    sculpt('beret_m', [E((0, 0, .03), 1, (.13, .13, .035))], b, mat('HS_Beret', 0xc81a2a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.2), .004, uv=.1)
    stick('beret_stalk', (0, 0, .06), (0, 0, .075), .004, mat('HS_Beret', 0xc81a2a, 0, .9), b, 6)
    # bucket hat
    x, y, z, a = hats[2]
    bk = node('bucket', rt, (x, y, z), (.2, .1, a))
    lathe('bucket_m', [(0, 0), (.15, -.02), (.155, -.012), (.1, .0), (.09, .08), (0, .085)], (0, 0, 0), mat('HS_Canvas', 0xd8c8a0, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1), bk, 48)
    for k in range(3): torus(f'bucket_stitch{k}', .13 + k * .007, .001, (0, 0, -.012 + k * .004), mat('HS_Stitch', 0xb8a880, 0, .8), bk, 48, 3)
    # cap on the base
    cp = node('cap', rt, (.12, -.1, .05), (0, 0, .6))
    sculpt('cap_crown', [E((0, 0, .0), 1, (.09, .1, .07)), E((0, 0, -.04), 1, (.1, .11, .04), neg=True)], cp, mat('HS_Cap', 0x1a2a5a, 0, .7, ntex='fabric_gray_nrm.jpg'), .004, uv=.1)
    rbox('cap_brim', (.15, .1, .006), (0, -.13, .003), mat('HS_Cap', 0x1a2a5a, 0, .7), cp, .04)
    text_mesh('cap_logo', 'K', .04, (0, -.085, .04), mat('HS_White', 0xffffff, 0, .5), cp, .001, (math.pi / 2 - .5, 0, 0))

# ================================================================ 11. gift-wrap table
def gift_wrap(rt):
    rbox('table', (1.2, .6, .04), (0, 0, .78), M_walnut(), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'leg{sx}{sy}', (sx * .55, sy * .25, 0), (sx * .55, sy * .25, .76), .02, M_walnut(), rt, 8)
    # paper rolls on a rack
    for k, c in enumerate((0xd81a3a, 0x1a6a4a, 0xf2c21a, 0x1a2a5a)):
        cyl(f'roll{k}', .035, .6, (-.3, .25 - k * .0, .84 + k * .0), mat(f'GW_Paper{k}', c, 0, .4, coat=.3), rt, 32, rot=(0, math.pi / 2, 0)).location = (-.3, .22, .84 + k * .075)
    for s in (-1, 1): rbox(f'rack_side{s}', (.02, .1, .33), (-.3 + s * .31, .22, .95), M_walnut(), rt, .005)
    # sheet unrolling across the table
    sh = node('sheet', rt, (-.3, .19, .802)); sh.scale = (1, .05, 1)
    rbox('sheet_m', (.55, .4, .001), (0, -.2, 0), mat('GW_Paper0', 0xd81a3a, 0, .4, coat=.3), sh, .0004)
    # wrapped gifts with ribbons & bows
    def gift(name, loc, size, pc, rc, rz):
        g = node(name, rt, loc, (0, 0, rz))
        rbox(name + '_box', size, (0, 0, size[2] / 2), mat(f'GW_{pc:06x}', pc, 0, .4, coat=.4), g, .004)
        rbox(name + '_rib1', (size[0] + .002, .015, size[2] + .002), (0, 0, size[2] / 2), mat(f'GW_R{rc:06x}', rc, 0, .2, coat=.8), g, .002)
        rbox(name + '_rib2', (.015, size[1] + .002, size[2] + .002), (0, 0, size[2] / 2), mat(f'GW_R{rc:06x}', rc, 0, .2, coat=.8), g, .002)
        for s in (-1, 1):
            sculpt(f'{name}_loop{s}', [E((s * .025, 0, size[2] + .015), 1, (.025, .008, .014), (0, s * .5, 0))], g, mat(f'GW_R{rc:06x}', rc, 0, .2, coat=.8), .002, uv=.05)
        sphere(name + '_knot', .008, (0, 0, size[2] + .008), mat(f'GW_R{rc:06x}', rc, 0, .2, coat=.8), g, 12, 8)
    gift('gift0', (.3, .05, .8), (.18, .18, .12), 0xf2f2ee, 0xd81a3a, .2)
    gift('gift1', (.5, -.15, .8), (.12, .2, .08), 0x1a2a5a, 0xf2c21a, -.3)
    gift('gift2', (.32, .05, .92), (.1, .1, .07), 0xd81a3a, 0xf2f2ee, .7)
    # ribbon spool, scissors, tape
    sp = node('spool', rt, (.1, .2, .85), (math.pi / 2, 0, 0))
    cyl('spool_m', .05, .03, (0, 0, -.015), mat('GW_Spool', 0xd81a3a, 0, .2, coat=.8), sp, 32)
    for s in (-1, 1): cyl(f'spool_flange{s}', .06, .004, (0, 0, s * .017 - .002), mat('GW_Card', 0xe8dcc0, 0, .8), sp, 32)
    rbox('ribbon_tail', (.02, .3, .001), (.1, .03, .8005), mat('GW_Rd81a3a', 0xd81a3a, 0, .2, coat=.8), rt, .0004)
    lathe('tape', [(.02, 0), (.04, 0), (.04, .02), (.02, .02)], (-.05, -.2, .8), mat('GW_Tape', 0xf2f2f2, 0, .1, transm=.5), rt, 32)
    rbox('blade', (.12, .015, .003), (.05, -.22, .802), M_chrome(), rt, .001, 1, (0, 0, .4))
    D = 1.5
    clip(sh, 'wrap', 'scale', [(0, (1, .05, 1)), (D, (1, 1, 1))])
    clip(sp, 'wrap', 'rotation_euler', [(0, (math.pi / 2, 0, 0)), (D, (math.pi / 2, 0, 0))])

# ================================================================ 12. folded-tee display table
def tee_table(rt):
    rbox('table', (1.4, .8, .05), (0, 0, .75), mat('TT_White', 0xf6f6f2, 0, .3, coat=.5), rt, .01)
    rbox('plinth', (1.3, .7, .72), (0, 0, .36), mat('TT_Oak', 0xffffff, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg'), rt, .01)
    cols = [0xf2f2ee, 0x1a1a1a, 0x8a9aa8, 0x2a4a8a, 0xd8c8a8, 0x6a8a5a, 0xd88a8a, 0x1a2a4a]
    for k in range(4):
        x = -.48 + k * .32
        for j in range(5):
            c = cols[(k * 2 + j) % len(cols)]
            m = M_fabric(f'Tee{(k * 2 + j) % 8}', c)
            rbox(f'tee{k}{j}', (.26, .3, .028), (x, -.12, .79 + j * .03), m, rt, .012)
            rbox(f'fold{k}{j}', (.26, .005, .005), (x, -.27, .79 + j * .03 + .006), m, rt, .002)
        rbox(f'tag{k}', (.04, .002, .06), (x + .1, -.272, .93), mat('TT_Tag', 0xf2f2f2, 0, .5), rt, .001)
        text_mesh(f'price{k}', '29.9', .012, (x + .1, -.274, .93), M_blackmatte(), rt, .0003)
    # jeans stacks at the back
    denim = mat('TT_Denim', 0x2a4a7a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5)
    for k in range(3):
        for j in range(4):
            rbox(f'jeans{k}{j}', (.3, .26, .035), (-.4 + k * .4, .22, .79 + j * .036), denim, rt, .014)
            rbox(f'patch{k}{j}', (.03, .002, .02), (-.4 + k * .4 + .1, .089, .79 + j * .036), mat('TT_Patch', 0x8a5a3a, 0, .5), rt, .001)
    rbox('sign_stand', (.2, .02, .26), (.55, .25, .92), mat('TT_Acrylic', 0xffffff, 0, .05, transm=.8), rt, .004)
    text_mesh('sign_txt', 'NEW', .05, (.55, .238, .96), M_blackmatte(), rt, .0006)
    text_mesh('sign_txt2', 'SEASON', .03, (.55, .238, .9), M_blackmatte(), rt, .0006)

for _k in ('barber_chair', 'salon_station', 'nail_station', 'clothing_rack', 'shoe_wall', 'jewelry_showcase', 'fitting_room', 'checkout_counter',
           'lipstick_display', 'hat_stand', 'gift_wrap', 'tee_table'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_barber_chair': barber_chair, 'ka_salon_station': salon_station, 'ka_nail_station': nail_station, 'ka_clothing_rack': clothing_rack,
          'ka_shoe_wall': shoe_wall, 'ka_jewelry_showcase': jewelry_showcase, 'ka_fitting_room': fitting_room, 'ka_checkout_counter': checkout_counter,
          'ka_lipstick_display': lipstick_display, 'ka_hat_stand': hat_stand, 'ka_gift_wrap': gift_wrap, 'ka_tee_table': tee_table}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
