"""Props HD batch 7 (furniture & home): chesterfield sofa, vanity dresser (open: drawer slides, bulbs glow), rocking chair (rock),
bean bag, hanging egg chair (sway), home aquarium (swim), coat rack, baby crib (mobile spins), bunk bed, hammock (sway),
arc floor lamp, TV console (on: screen lights up).
run: python3 a_props_hd7.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys
from a_props_hd3 import _tex, _uvfit

def M_oak(): return mat('H7_Oak', 0xffffff, 0, .45, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.5)
def M_whitewood(): return mat('H7_WhiteWood', 0xf2efe8, 0, .4, ntex='wood_oak_nrm.jpg', nstr=.3, coat=.3)

def tufted_panel(name, w, h, nx, nz, m, parent, loc, rot=(0, 0, 0), depth=.06):
    """quilted cushion: grid with dimples at button points (local plane xz, bulging to -y)"""
    nd = node(name, parent, loc, rot)
    NU, NV = nx * 6, nz * 6
    verts, faces = [], []
    for i in range(NU + 1):
        for j in range(NV + 1):
            u, v = i / NU, j / NV
            x = (u - .5) * w; z = v * h
            bu = abs(math.sin(math.pi * u * nx)); bv = abs(math.sin(math.pi * v * nz + (math.pi / 2 if (int(u * nx) % 2) else 0)))
            edge = min(1, 4 * min(u, 1 - u, v, 1 - v)) ** .5
            y = -depth * edge * (.55 + .45 * min(bu, bv) ** .5)
            verts.append((x, y, z))
    for i in range(NU):
        for j in range(NV):
            a = i * (NV + 1) + j
            faces.append((a, a + NV + 1, a + NV + 2, a + 1))
    o = mesh_obj(name + '_mesh', verts, faces, m, nd, smooth=True); solidify(o, .01, 1); uv_box(o, .3)
    for i in range(1, nx):
        for j in range(1, nz):
            sphere(f'{name}_btn{i}{j}', .009, ((i / nx - .5) * w, -depth * .55 - .003, j / nz * h), m, nd, 10, 6, (1, .5, 1))
    return nd

# ================================================================ 1. chesterfield sofa
def chesterfield_sofa(rt):
    lea = mat('CF_Leather', 0x5a2414, 0, .4, tex='leather_brown_col.jpg', rtex='leather_brown_rgh.jpg', ntex='leather_brown_nrm.jpg', nstr=.9, coat=.2)
    W, Dp = 2.1, .9
    rbox('base', (W, Dp, .3), (0, 0, .3), lea, rt, .05, 3)
    tufted_panel('back', W - .3, .5, 12, 3, lea, rt, (0, Dp / 2 - .08, .42), (-.08, 0, 0), .07)
    rbox('back_shell', (W, .15, .55), (0, Dp / 2 - .02, .68), lea, rt, .06, 4)
    for sx in (-1, 1):
        rbox(f'arm{sx}', (.2, Dp, .4), (sx * (W / 2 - .1), 0, .6), lea, rt, .05, 3)
        lathe(f'arm_roll{sx}', [(0, 0), (.13, 0), (.14, .02), (.14, Dp - .02), (.13, Dp), (0, Dp)], (0, 0, 0), lea, rt, 32).location = (sx * (W / 2 - .08), -Dp / 2, .8)
        bpy.data.objects[f'arm_roll{sx}'].rotation_euler = (-math.pi / 2, 0, 0)
        tufted_panel(f'arm_tuft{sx}', Dp - .1, .32, 5, 2, lea, rt, (sx * (W / 2 - .2), 0, .47), (0, 0, sx * math.pi / 2), .04)
        for y in (-Dp / 2 + .05, Dp / 2 - .05):
            lathe(f'leg{sx}{y}', [(0, 0), (.035, 0), (.04, .04), (.03, .09), (.035, .15), (0, .15)], (sx * (W / 2 - .08), y, 0), M_walnut(), rt, 16)
    for k in range(3):
        rbox(f'seat_cushion{k}', ((W - .42) / 3 - .01, Dp - .2, .14), (-(W - .42) / 3 + k * (W - .42) / 3, -.08, .52), lea, rt, .05, 4)
    # nailhead trim along the arm fronts
    for sx in (-1, 1):
        for k in range(14):
            a = math.pi * (k / 13) * 1.0
            sphere(f'nail{sx}{k}', .006, (sx * (W / 2 - .08) + math.cos(a) * .13 * sx, -Dp / 2 - .005, .8 + math.sin(a) * .13 - .0), M_brass(), rt, 8, 6)

# ================================================================ 2. vanity dresser
def vanity_dresser(rt):
    wd = M_whitewood(); g = M_gold()
    rbox('top', (1.1, .48, .03), (0, 0, .76), mat('VD_Marble', 0xffffff, 0, .25, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.3), rt, .008)
    for sx in (-1, 1):
        rbox(f'pedestal{sx}', (.36, .45, .7), (sx * .35, 0, .4), wd, rt, .01, 2)
        for k in range(3):
            rbox(f'drawer_front{sx}{k}', (.33, .02, .2), (sx * .35, -.235, .19 + k * .22), wd, rt, .01, 2)
            torus(f'knob{sx}{k}', .012, .004, (sx * .35, -.25, .19 + k * .22), g, rt, 20, 6, (math.pi / 2, 0, 0))
        lathe(f'leg{sx}', [(0, 0), (.02, 0), (.025, .05), (0, .05)], (sx * .5, -.2, 0), g, rt, 16)
    dr = node('centre_drawer', rt, (0, 0, .68))
    rbox('cd_front', (.3, .02, .1), (0, -.235, 0), wd, dr, .008, 2)
    rbox('cd_box', (.28, .42, .08), (0, -.02, 0), wd, dr, .006)
    for k in range(4): lathe(f'cd_lipstick{k}', [(0, 0), (.009, 0), (.009, .05), (0, .05)], (-.08 + k * .05, -.1, -.03), [g, M_blackgloss()][k % 2], dr, 16)
    torus('cd_knob', .012, .004, (0, -.25, 0), g, dr, 20, 6, (math.pi / 2, 0, 0))
    # Hollywood mirror with bulbs
    mf = node('mirror', rt, (0, .15, .78))
    rbox('mirror_frame', (.9, .04, 1.0), (0, 0, .52), wd, mf, .02, 2)
    rbox('mirror_glass', (.78, .01, .88), (0, -.021, .52), mat('VD_Mirror', 0xffffff, 1, .02), mf, .005)
    bulbs = []
    for k in range(5):
        for sx in (-1, 1):
            bulbs.append((sx * .42, .08 + k * .21))
    for k in range(3): bulbs.append((-.25 + k * .25, 1.0))
    bm = mat('VD_Bulb', 0xfff4e0, 0, .1, emit=0xfff0d8, emit_s=0.0)
    glow = node('bulb_glow', mf, (0, 0, 0)); glow.scale = (1, 1, 1)
    for i, (x, z) in enumerate(bulbs):
        cyl(f'socket{i}', .018, .015, (x, -.02, z), g, mf, 16, rot=(math.pi / 2, 0, 0))
        sphere(f'bulb{i}', .025, (x, -.045, z), bm, mf, 16, 10)
        h = node(f'halo{i}', glow, (x, -.045, z)); h.scale = (.01,) * 3
        sphere(f'halo_ball{i}', .03, (0, 0, 0), M_glow('VD_Glow', 0xffe8c0, 6), h, 12, 8)
    # stool
    lathe('stool_seat', [(0, 0), (.2, 0), (.22, .05), (.2, .09), (0, .1)], (0, -.55, .42), mat('VD_Velvet', 0xe8a6b8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt, 40)
    for k in range(4):
        a = math.pi / 2 * k + .785
        stick(f'stool_leg{k}', (math.cos(a) * .14, -.55 + math.sin(a) * .14, .42), (math.cos(a) * .18, -.55 + math.sin(a) * .18, 0), .012, g, rt, 8)
    D = 2.0
    clip(dr, 'open', 'location', [(0, (0, 0, .68)), (.3, (0, 0, .68)), (1.0, (0, -.25, .68)), (D, (0, -.25, .68))])
    for i in range(len(bulbs)):
        h = bpy.data.objects[f'halo{i}']
        clip(h, 'open', 'scale', [(0, (.01,) * 3), (1.0 + i * .03, (.01,) * 3), (1.1 + i * .03, (1,) * 3), (D, (1,) * 3)])
    rest(2.0)

# ================================================================ 3. rocking chair
def rocking_chair(rt):
    wd = M_walnut()
    ch = node('chair', rt, (0, 0, 0))
    for sx in (-1, 1):
        pts = [Vector((sx * .27, -.45 + .9 * t, .06 * ((t - .5) * 2) ** 2 * 2.2 + .02)) for t in [i / 20 for i in range(21)]]
        tube(f'rocker{sx}', pts, .02, wd, ch, 10).scale = (1, 1, 1)
        stick(f'front_leg{sx}', (sx * .25, -.22, .04), (sx * .25, -.24, .45), .02, wd, ch, 10)
        stick(f'back_leg{sx}', (sx * .25, .2, .05), (sx * .23, .32, 1.05), .02, wd, ch, 10)
        tube(f'armrest{sx}', [Vector((sx * .27, -.3, .64)), Vector((sx * .27, .0, .66)), Vector((sx * .25, .26, .7))], .02, wd, ch, 10).scale = (1, 1, 1)
        stick(f'arm_post{sx}', (sx * .26, -.25, .45), (sx * .27, -.28, .64), .016, wd, ch, 8)
    rbox('seat', (.5, .46, .03), (0, -.01, .45), wd, ch, .01)
    for k in range(7): stick(f'spindle{k}', (-.18 + k * .06, .22, .48), (-.18 + k * .06, .3, 1.0), .009, wd, ch, 8)
    rbox('top_rail', (.48, .05, .08), (0, .31, 1.03), wd, ch, .015, rot=(.15, 0, 0))
    rbox('cushion', (.46, .42, .06), (0, -.01, .49), mat('RC_Cushion', 0xa8584a, 0, .9, ntex='fabric_red_nrm.jpg', nstr=1.0), ch, .025, 3)
    D = 3.0
    clip(ch, 'rock', 'rotation_euler', [(0, (0, 0, 0)), (.75, (.09, 0, 0)), (1.5, (0, 0, 0)), (2.25, (-.08, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 4. bean bag
def bean_bag(rt):
    from mathutils import noise
    fab = mat('BG_Fabric', 0x3a6a8a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.4)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts:
        p = v.co.copy()
        z = p.z
        sag = .45 + .25 * max(0, z)
        dent = math.exp(-((p.x) ** 2 + (p.y + .2) ** 2) * 3) * .35 if z > 0 else 0
        wr = noise.noise(p * 4) * .05 + noise.noise(p * 11) * .02
        bulge = 1 + .18 * (1 - abs(z)) - (.12 * z if z > 0 else 0)
        v.co = Vector((p.x * .45 * bulge * (1 + wr), p.y * .45 * bulge * (1 + wr), max(0, .3 + z * .32 - dent * .12 + wr * .05)))
    o = from_bm('bag', bm, fab, rt); shade(o, True, 0); uv_box(o, .3)
    # seam piping + handle tab
    pts = [Vector((math.cos(a) * .52, math.sin(a) * .52, .12)) for a in [i * 2 * math.pi / 64 for i in range(64)]]
    rbox('handle', (.12, .02, .03), (0, .27, .55), mat('BG_Piping', 0x22445a, 0, .8), rt, .01)

# ================================================================ 5. hanging egg chair
def egg_chair(rt):
    rattan = mat('EC_Rattan', 0xc89a5a, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=1.6)
    steel = mat('EC_Steel', 0x1a1a1a, .7, .35)
    # stand
    lathe('base', [(0, 0), (.4, 0), (.42, .03), (.38, .06), (0, .07)], (0, 0, 0), steel, rt, 48)
    tube('stand_arc', bezier_pts([(0, .3, .06), (0, .45, 1.2), (0, .3, 2.0), (0, -.15, 1.95)], 30), .03, steel, rt, 12)
    sw = node('swing', rt, (0, -.15, 1.93))
    stick('chain', (0, 0, 0), (0, 0, -.35), .006, M_satin(), sw, 6)
    eg = node('egg', sw, (0, 0, -.35))
    # basket: woven rings forming an egg shell with an open front
    for k in range(20):
        t = k / 19; z = -.05 - t * 1.15
        r = .45 * math.sin(math.pi * (.08 + .9 * t)) ** .7
        torus(f'weave{k}', r, .012, (0, 0, z), rattan, eg, 48, 6, arc=math.pi * 1.35 if .25 < t < .85 else 2 * math.pi, a0=-math.pi * .175 + math.pi / 2 if .25 < t < .85 else 0)
    for k in range(16):
        a = 2 * math.pi * k / 16
        if math.sin(a) < -.75: continue
        pts = []
        for i in range(20):
            t = i / 19; z = -.05 - t * 1.15; r = .45 * math.sin(math.pi * (.08 + .9 * t)) ** .7
            pts.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
        tube(f'rib{k}', pts, .008, rattan, eg, 6)
    sculpt('cushion', [E((0, .05, -.95), 1, (.33, .3, .1)), E((0, .2, -.65), 1, (.3, .12, .3))], eg, mat('EC_Cushion', 0xf2ece0, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), .015, uv=.3)
    sphere('pillow', .12, (.1, .1, -.7), mat('EC_Pillow', 0x5a8a6a, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.5), eg, 20, 12, (1, .45, 1))
    D = 3.0
    clip(sw, 'sway', 'rotation_euler', [(0, (0, 0, 0)), (.75, (.06, 0, .05)), (1.5, (0, 0, 0)), (2.25, (-.05, 0, -.05)), (D, (0, 0, 0))])

# ================================================================ 6. home aquarium
def home_aquarium(rt):
    W, Dp, H = 1.0, .4, .5
    rbox('cabinet', (W + .04, Dp + .04, .75), (0, 0, .375), M_blackgloss(), rt, .01)
    rbox('tank_glass', (W, Dp, H), (0, 0, .75 + H / 2), mat('AQ_Glass', 0xf0fbff, 0, .01, transm=1, ior=1.5), rt, .005)
    rbox('water', (W - .02, Dp - .02, H - .06), (0, 0, .75 + (H - .06) / 2 + .005), mat('AQ_Water', 0xd6f2f6, 0, .01, transm=1, ior=1.33), rt, .002)
    rbox('lid', (W + .02, Dp + .02, .04), (0, 0, .75 + H + .02), M_blackgloss(), rt, .01)
    rbox('light_bar', (W - .1, .06, .01), (0, 0, .75 + H - .005), M_glow('AQ_Light', 0xd8f0ff, 4), rt, .003)
    # substrate, rocks, plants, driftwood
    from mathutils import noise
    rbox('sand', (W - .02, Dp - .02, .05), (0, 0, .78), mat('AQ_Sand', 0xffffff, 0, .9, tex='sand_col.jpg', ntex='sand_nrm.jpg'), rt, .01)
    stone = mat('AQ_Stone', 0xffffff, 0, .7, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg')
    for k, (x, y, r) in enumerate(((-.3, .08, .08), (-.2, .1, .05), (.25, .05, .07), (.35, .1, .05))):
        crumple(f'rock{k}', r, (x, y, .8 + r * .5), stone, rt, k, 3, .3).scale = (1.2, .9, 1)
    tube('driftwood', bezier_pts([(-.1, .1, .8), (0, .05, .95), (.1, .1, .9), (.2, .0, 1.05)], 20), .02, mat('AQ_Wood', 0x5a3a20, 0, .8, ntex='wood_dark_nrm.jpg'), rt, 8)
    rnd = random.Random(3)
    leaf = mat('AQ_Plant', 0x3a9a3a, 0, .5, double=True)
    for k in range(24):
        x = rnd.uniform(-.45, .45); y = rnd.uniform(.0, .15); h = rnd.uniform(.15, .4)
        pts = [Vector((x, y, .8)), Vector((x + rnd.uniform(-.03, .03), y, .8 + h * .5)), Vector((x + rnd.uniform(-.05, .05), y, .8 + h))]
        tube(f'stem{k}', pts, .003, leaf, rt, 4)
        for j in range(5):
            p = pts[0].lerp(pts[2], (j + 1) / 6)
            l = sphere(f'plant_leaf{k}{j}', 1, tuple(p), leaf, rt, 8, 6, (.006, .002, .025)); l.rotation_euler = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)
    # schools of fish swim around the tank
    fish_cols = [0xf28a1a, 0x1a8ad8, 0xe8264a, 0xf6d21a]
    swims = []
    for k in range(10):
        f = node(f'fish{k}', rt, (0, 0, .95 + (k % 4) * .06))
        body = sculpt(f'fish_body{k}', [E((0, 0, 0), 1, (.028, .01, .016)), E((-.03, 0, 0), 1, (.012, .003, .013))], f, mat(f'AQ_Fish{k % 4}', fish_cols[k % 4], .3, .3, coat=.5), .002, uv=.05)
        sphere(f'fish_eye{k}', .003, (.018, -.008, .004), M_blackgloss(), f, 8, 6)
        swims.append((f, k))
    sphere('bubble_stone', .02, (.4, .12, .82), stone, rt, 12, 8)
    D = 8.0
    for f, k in swims:
        rx, ry = .35 - (k % 3) * .05, .1; z0 = .95 + (k % 4) * .06; ph = k / 10 * 2 * math.pi; dr = 1 if k % 2 else -1
        keys, rk = [], []
        for i in range(17):
            t = i / 16; a = ph + dr * 2 * math.pi * t
            keys.append((D * t, (math.cos(a) * rx, math.sin(a) * ry, z0 + .02 * math.sin(a * 3))))
            rk.append((D * t, (0, 0, a + dr * math.pi / 2)))
        clip(f, 'swim', 'location', keys)
        clip(f, 'swim', 'rotation_euler', rk)

# ================================================================ 7. coat rack
def coat_rack(rt):
    wd = M_walnut()
    for k in range(3):
        a = 2 * math.pi * k / 3
        tube(f'foot{k}', bezier_pts([(0, 0, .2), (math.cos(a) * .15, math.sin(a) * .15, .08), (math.cos(a) * .28, math.sin(a) * .28, .02), (math.cos(a) * .3, math.sin(a) * .3, .0)], 12), .02, wd, rt, 10)
    lathe('pole', [(0, 0), (.025, 0), (.03, .2), (.022, .3), (.02, 1.65), (.03, 1.7), (.012, 1.8), (0, 1.81)], (0, 0, 0), wd, rt, 24)
    for k in range(6):
        a = 2 * math.pi * k / 6; z = 1.6 if k % 2 else 1.5
        tube(f'hook{k}', bezier_pts([(0, 0, z), (math.cos(a) * .1, math.sin(a) * .1, z + .02), (math.cos(a) * .16, math.sin(a) * .16, z + .06), (math.cos(a) * .17, math.sin(a) * .17, z + .1)], 10), .009, wd, rt, 8)
        sphere(f'hook_tip{k}', .015, (math.cos(a) * .17, math.sin(a) * .17, z + .1), wd, rt, 10, 6)
    # trench coat, hat, scarf, umbrella
    sculpt('coat', [E((.17, 0, 1.25), 1, (.06, .2, .3)), E((.2, 0, .95), 1, (.08, .24, .3)), E((.22, 0, .7), 1, (.07, .26, .2))], rt, mat('CR_Trench', 0xc8a878, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.2), .015, uv=.3)
    for i in range(4): sphere(f'coat_btn{i}', .012, (.29, -.05, 1.15 - i * .12), mat('CR_Btn', 0x3a2a1a, 0, .4), rt, 10, 6)
    hat = node('hat', rt, (-.08, .14, 1.72), (.3, -.2, 0))
    lathe('fedora', [(0, 0), (.16, 0), (.165, .008), (.11, .01), (.1, .1), (.06, .12), (0, .11)], (0, 0, 0), mat('CR_Felt', 0x2a2a2e, 0, .9, ntex='carpet_gray_nrm.jpg'), hat, 40)
    torus('hat_band', .103, .008, (0, 0, .025), mat('CR_Band', 0x111111, 0, .5), hat, 40, 6)
    tube('scarf', bezier_pts([(-.1, -.14, 1.55), (-.15, -.2, 1.3), (-.08, -.18, 1.1), (-.12, -.22, .9)], 20), .03, mat('CR_Scarf', 0xb3122a, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, 10).scale = (1, 1, 1)
    up = node('umbrella', rt, (-.15, .05, .0), (.15, .1, 0))
    lathe('umb_closed', [(0, .1), (.05, .2), (.045, .75), (.01, .85), (0, .86)], (0, 0, 0), mat('CR_Umb', 0x14234a, 0, .6, ntex='fabric_gray_nrm.jpg'), up, 8, smooth=False)
    stick('umb_shaft', (0, 0, 0), (0, 0, .95), .006, M_satin(), up, 8)
    torus('umb_handle', .04, .012, (.04, 0, .95), M_walnut(), up, 20, 8, (math.pi / 2, 0, 0), arc=math.pi)

# ================================================================ 8. baby crib
def baby_crib(rt):
    wd = M_whitewood()
    W, Dp = 1.25, .68
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'post{sx}{sy}', (sx * W / 2, sy * Dp / 2, 0), (sx * W / 2, sy * Dp / 2, .95), .025, wd, rt, 12)
        rbox(f'end_panel{sx}', (.04, Dp, .3), (sx * W / 2, 0, .75), wd, rt, .01)
    for sy in (-1, 1):
        for z in (.3, .85): rbox(f'rail{sy}{z}', (W, .04, .04), (0, sy * Dp / 2, z), wd, rt, .01)
        for k in range(16): stick(f'slat{sy}{k}', (-W / 2 + .07 + k * .074, sy * Dp / 2, .3), (-W / 2 + .07 + k * .074, sy * Dp / 2, .85), .012, wd, rt, 8)
    rbox('mattress', (W - .06, Dp - .06, .12), (0, 0, .36), mat('CB_Sheet', 0xf2f6f8, 0, .9, ntex='fabric_gray_nrm.jpg'), rt, .03)
    sculpt('blanket', [E((.2, 0, .43), 1, (.35, .32, .03)), E((.45, .05, .44), 1, (.15, .3, .04))], rt, mat('CB_Blanket', 0xa8d0e8, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.4), .01, uv=.2)
    sphere('pillow', .14, (-.45, 0, .45), mat('CB_Pillow', 0xffffff, 0, .9), rt, 20, 12, (1, 1.5, .4))
    # plush bunny
    sculpt('bunny', [E((-.2, .1, .48), 1, (.06, .05, .07)), E((-.2, .1, .58), 1, (.05, .045, .045)), E((-.22, .1, .66), 1, (.012, .01, .05)), E((-.18, .1, .66), 1, (.012, .01, .05))], rt, mat('CB_Plush', 0xf2d8e0, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.4), .006, uv=.1)
    # mobile that spins
    stick('mobile_arm', (W / 2, Dp / 2 - .05, .95), (W / 2 - .3, 0, 1.25), .01, wd, rt, 8)
    mb = node('mobile', rt, (W / 2 - .3, 0, 1.25))
    for k in range(5):
        a = 2 * math.pi * k / 5
        stick(f'mobile_spoke{k}', (0, 0, 0), (math.cos(a) * .2, math.sin(a) * .2, -.02), .004, wd, mb, 6)
        stick(f'string{k}', (math.cos(a) * .2, math.sin(a) * .2, -.02), (math.cos(a) * .2, math.sin(a) * .2, -.2), .0012, M_paper(), mb, 4)
        shape = ['star', 'moon', 'cloud', 'star', 'heart'][k]
        col = [0xf6d21a, 0xf2e8a0, 0xffffff, 0xf6d21a, 0xf2a6c2][k]
        sphere(f'charm{k}', .04, (math.cos(a) * .2, math.sin(a) * .2, -.24), mat(f'CB_Charm{k}', col, 0, .8, ntex='carpet_gray_nrm.jpg'), mb, 16, 10, (1, .4, 1))
    D = 6.0
    clip(mb, 'spin', 'rotation_euler', spin_keys(D, 2, (0, 0, 0), 1, 1), linear=True)

# ================================================================ 9. bunk bed
def bunk_bed(rt):
    wd = M_oak()
    W, Dp = 2.0, .95
    for sx in (-1, 1):
        for sy in (-1, 1): rbox(f'post{sx}{sy}', (.07, .07, 1.75), (sx * W / 2, sy * Dp / 2, .875), wd, rt, .01)
    for z in (.25, 1.15):
        for sy in (-1, 1): rbox(f'side_rail{sy}{z}', (W, .05, .15), (0, sy * Dp / 2, z), wd, rt, .01)
        for sx in (-1, 1): rbox(f'end_rail{sx}{z}', (.05, Dp, .15), (sx * W / 2, 0, z), wd, rt, .01)
        rbox(f'mattress{z}', (W - .08, Dp - .08, .16), (0, 0, z + .12), mat('BB_Mattress', 0xf2f2ee, 0, .9, ntex='fabric_gray_nrm.jpg'), rt, .04)
        sculpt(f'duvet{z}', [E((.25, 0, z + .23), 1, (.7, .44, .05))], rt, mat(f'BB_Duvet{z}', [0x5a8ab8, 0xe8a64a][z > 1], 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.2), .015, uv=.3)
        sphere(f'pillow{z}', .2, (-.75, 0, z + .26), mat('BB_Pillow', 0xffffff, 0, .9), rt, 20, 12, (.7, 1.6, .35))
    rbox('guard_rail', (W * .7, .04, .25), (.2, -Dp / 2, 1.45), wd, rt, .01)
    for sy in (-1, 1): stick(f'ladder_side{sy}', (W / 2 + .1, sy * .2 - .0, 0), (W / 2 + .1, sy * .2, 1.6), .022, wd, rt, 10)
    for k in range(5): stick(f'rung{k}', (W / 2 + .1, -.2, .3 + k * .28), (W / 2 + .1, .2, .3 + k * .28), .018, wd, rt, 8)
    # fairy lights along the top rail
    for k in range(18): sphere(f'fairy{k}', .012, (-W / 2 + k * W / 17, Dp / 2 + .03, 1.35 - .04 * math.sin(k * .7) ** 2), M_glow('BB_Fairy', 0xffd890, 5), rt, 8, 6)

# ================================================================ 10. hammock
def hammock(rt):
    wd = M_oak()
    rope = mat('HM_Rope', 0xe8dcc0, 0, .9)
    L = 3.0
    for sx in (-1, 1):
        tube(f'stand_arc{sx}', [Vector((sx * L / 2, -.4, 0)), Vector((sx * L / 2, 0, .3)), Vector((sx * L / 2 * .95, 0, 1.15))], .04, wd, rt, 10)
        tube(f'stand_arc2{sx}', [Vector((sx * L / 2, .4, 0)), Vector((sx * L / 2, 0, .3))], .04, wd, rt, 10)
    tube('base_beam', [Vector((-L / 2, 0, .04)), Vector((L / 2, 0, .04))], .04, wd, rt, 10)
    hm = node('hammock', rt, (0, 0, 1.12))
    NU, NV = 30, 10
    verts, faces = [], []
    for i in range(NU + 1):
        u = i / NU
        for j in range(NV + 1):
            v = j / NV
            x = (u - .5) * 2.1; y = (v - .5) * .9 * math.sin(math.pi * (.15 + .7 * u)) ** .5
            z = -.55 * math.sin(math.pi * u) ** 1.2 - .12 * math.sin(math.pi * v) * math.sin(math.pi * u)
            verts.append((x, y, z))
    for i in range(NU):
        for j in range(NV):
            a = i * (NV + 1) + j; faces.append((a, a + NV + 1, a + NV + 2, a + 1))
    o = mesh_obj('fabric', verts, faces, mat('HM_Fabric', 0xffffff, 0, .9, tex='fabric_red_col.jpg', ntex='fabric_red_nrm.jpg', double=True), hm, smooth=True); solidify(o, .006); uv_box(o, .4)
    for sx in (-1, 1):
        for j in range(5):
            stick(f'cord{sx}{j}', (sx * 1.05, (j - 2) * .08, -.02), (sx * 1.35, 0, .02), .004, rope, hm, 4)
        torus(f'ring{sx}', .04, .008, (sx * 1.37, 0, .03), M_satin(), hm, 20, 6, (math.pi / 2, 0, 0))
    sphere('hm_pillow', .15, (-.6, 0, -.4), mat('HM_Pillow', 0xf2ece0, 0, .95, ntex='carpet_gray_nrm.jpg'), hm, 20, 12, (1.3, 1.6, .5))
    D = 3.0
    clip(hm, 'sway', 'rotation_euler', [(0, (0, 0, 0)), (.75, (.12, 0, 0)), (1.5, (0, 0, 0)), (2.25, (-.12, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 11. arc floor lamp
def arc_lamp(rt):
    marble = mat('AL_Marble', 0xffffff, 0, .25, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.3)
    rbox('base', (.3, .3, .15), (0, 0, .075), marble, rt, .02)
    pts = bezier_pts([(0, 0, .15), (0, 0, 1.6), (0, -.6, 2.1), (0, -1.6, 1.85)], 40)
    tube('arc', pts, .012, M_chrome(), rt, 10)
    sh = node('shade', rt, tuple(pts[-1]))
    lathe('shade_mesh', [(.03, .03), (.2, -.12), (.21, -.14), (.19, -.14), (.025, .015)], (0, 0, 0), M_chrome(), sh, 48, close_top=False, close_bot=False)
    sphere('bulb', .045, (0, 0, -.07), mat('AL_Bulb', 0xfff2d8, 0, .1, emit=0xfff0d8, emit_s=6), sh, 16, 10)
    tube('cord', bezier_pts([(0, .1, .02), (.2, .3, .0), (.4, .5, .0), (.6, .6, .0)], 12), .005, M_blackmatte(), rt, 6)
    rbox('switch', (.03, .06, .02), (.3, .45, .01), M_blackgloss(), rt, .006)

# ================================================================ 12. TV console
def _tvscreen(im, d):
    W, H = im.size
    for y in range(H): d.line([(0, y), (W, y)], fill=(int(30 + 60 * y / H), int(60 + 100 * y / H), int(140 + 80 * y / H)))
    d.ellipse([W * .62, H * .15, W * .8, H * .45], fill=(255, 220, 150))
    for k in range(9): d.polygon([(k * W / 8 - 100, H), (k * W / 8, H * (.55 + .1 * (k % 3))), (k * W / 8 + 120, H)], fill=(30, 40, 70))
    from PIL import ImageFont
    d.text((40, 30), 'KURO TV', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 48), fill=(255, 255, 255))

def tv_console(rt):
    wd = M_walnut()
    rbox('console', (1.8, .42, .45), (0, 0, .3), wd, rt, .01)
    for k in range(4):
        rbox(f'door{k}', (.44, .02, .38), (-.67 + k * .445, -.215, .3), wd if k % 3 else mat('TC_Cane', 0xd8b878, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.4), rt, .005)
        rbox(f'pull{k}', (.1, .015, .012), (-.67 + k * .445, -.23, .45), M_brass(), rt, .004)
    for sx in (-1, 1):
        for sy in (-1, 1): lathe(f'leg{sx}{sy}', [(0, 0), (.015, 0), (.025, .08), (0, .08)], (sx * .8, sy * .17, 0), M_brass(), rt, 16)
    # wall TV above + soundbar + decor
    rbox('tv_frame', (1.45, .03, .84), (0, .12, 1.25), M_blackgloss(), rt, .006)
    tv_off = mat('TC_Off', 0x050507, .2, .05, coat=1)
    rbox('tv_panel', (1.42, .005, .8), (0, .104, 1.25), tv_off, rt, .002)
    on = node('screen_on', rt, (0, .1, 1.25)); on.scale = (.01, 1, .01)
    s = box('screen_img', (1.4, .002, .78), (0, 0, 0), mat('TC_Screen', 0xffffff, 0, .1, tex=_tex('hd_tv_screen.jpg', (1280, 720), _tvscreen), emit_tex=True, emit=0xffffff, emit_s=1.2), on); _uvfit(s, 'y')
    rbox('soundbar', (.9, .1, .07), (0, -.05, .56), mat('TC_Fabric', 0x2a2a2e, 0, .9, ntex='fabric_gray_nrm.jpg'), rt, .02)
    lathe('vase', [(0, 0), (.06, 0), (.08, .1), (.05, .25), (.035, .3), (.04, .32), (0, .32)], (.65, 0, .525), mat('TC_Ceramic', 0x3a6a5a, 0, .2, coat=.6), rt, 32)
    for k in range(3): stick(f'pampas{k}', (.65, 0, .8), (.65 + (k - 1) * .12, .02 * k, 1.25 + k * .05), .004, mat('TC_Pampas', 0xe8dcc0, 0, .9), rt, 6)
    for k in range(3): rbox(f'book{k}', (.22, .16, .035), (-.6, 0, .54 + k * .036), mat(f'TC_Book{k}', [0xd8c8a8, 0x2a4a6a, 0xa8584a][k], 0, .7), rt, .004)
    D = 1.5
    clip(on, 'on', 'scale', [(0, (.01, 1, .01)), (.3, (.01, 1, .01)), (.45, (1, 1, .02)), (.7, (1, 1, 1)), (D, (1, 1, 1))])
    rest(1.0)

for _k in ('chesterfield_sofa', 'vanity_dresser', 'rocking_chair', 'bean_bag', 'egg_chair', 'home_aquarium', 'coat_rack', 'baby_crib', 'bunk_bed', 'hammock', 'arc_lamp', 'tv_console'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_chesterfield_sofa': chesterfield_sofa, 'ka_vanity_dresser': vanity_dresser, 'ka_rocking_chair': rocking_chair, 'ka_bean_bag': bean_bag,
          'ka_egg_chair': egg_chair, 'ka_home_aquarium': home_aquarium, 'ka_coat_rack': coat_rack, 'ka_baby_crib': baby_crib,
          'ka_bunk_bed': bunk_bed, 'ka_hammock': hammock, 'ka_arc_lamp': arc_lamp, 'ka_tv_console': tv_console}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
