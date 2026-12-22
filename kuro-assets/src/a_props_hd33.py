"""Props HD batch 33 (garden & farm): watering can (tilts, water pours), mini greenhouse (door swings), beehive with bees (bees orbit),
chicken coop (ramp door drops), compost bin (lid lifts, steam), raised veggie bed (leaves sway), hay bales with pitchfork,
hand water pump (handle pumps, water gushes), birdhouse (bird pops out), harvest crate (veggies), water trough, pumpkin patch.
run: python3 a_props_hd33.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs

def M_plank(): return mat('GF_Plank', 0xffffff, 0, .7, tex='wood_pine_col.jpg')
def M_soil(): return mat('GF_Soil', 0x3a2a1a, 0, 1, ntex='sand_nrm.jpg', nstr=2)
def M_leaf(c=0x3a9a2a): return mat(f'GF_Leaf{c:x}', c, 0, .5, double=True)
def plank_box(name, size, loc, parent, rot=(0, 0, 0)):
    b = rbox(name, size, loc, M_plank(), parent, .006, 2, rot); uv_box(b, .6); return b

# ================================================================ 1. watering can
def watering_can(rt):
    wc = node('can', rt, (0, 0, 0))
    gm = mat('GF_Green', 0x2a8a4a, .6, .35, coat=.4)
    lathe('body', [(0, 0), (.1, 0), (.105, .02), (.1, .22), (.09, .24), (0, .24)], (0, 0, 0), gm, wc, 40)
    tube('spout', [Vector((.09, 0, .04)), Vector((.2, 0, .14)), Vector((.3, 0, .26))], .014, gm, wc, 12)
    lathe('rose', [(0, 0), (.02, 0), (.035, .03), (0, .03)], (.3, 0, .26), mat('GF_Brass', 0xc8a050, 1, .3), wc, 20).rotation_euler = (0, math.pi / 2 - .6, 0)
    tube('handle', [Vector((-.1, 0, .2)), Vector((-.12, 0, .3)), Vector((0, 0, .34)), Vector((.08, 0, .26))], .012, gm, wc, 10)
    wt = node('water', wc, (.32, 0, .27))
    for k in range(10):
        sphere(f'drop{k}', .006, (.02 + (k % 3) * .015, ((k % 5) - 2) * .01, -k * .03), mat('GF_Water', 0xa8e0ff, 0, .05, transm=.7, alpha=.7), wt, 8, 6, (1, 1, 2))
    D = 2.0
    clip(wc, 'pour', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, .55, 0)), (1.4, (0, .55, 0)), (D, (0, 0, 0))])
    clip(wt, 'pour', 'scale', [(0, (.01, .01, .01)), (.6, (.01, .01, .01)), (.7, (1, 1, 1)), (1.3, (1, 1, 1)), (1.4, (.01, .01, .01)), (D, (.01, .01, .01))], linear=True)
    rest(1.0)

# ================================================================ 2. mini greenhouse
def greenhouse(rt):
    fm = mat('GF_Frame', 0xf2f2ee, .3, .4)
    gl = mat('GF_GHGlass', 0xffffff, 0, .03, transm=.9, alpha=.25, double=True)
    W, L, H, R = 1.0, 1.4, .8, .35
    for x in (-W / 2, W / 2):
        for y in (-L / 2, L / 2): stick(f'post{x}{y}', (x, y, 0), (x, y, H), .012, fm, rt, 6)
    for y in (-L / 2, 0, L / 2):
        tube(f'rafter{y}', [Vector((-W / 2, y, H)), Vector((0, y, H + R)), Vector((W / 2, y, H))], .012, fm, rt, 6)
    stick('ridge', (0, -L / 2, H + R), (0, L / 2, H + R), .012, fm, rt, 6)
    for s in (-1, 1):
        rbox(f'wall{s}', (.005, L, H), (s * W / 2, 0, H / 2), gl, rt, .001)
        rbox(f'roof{s}', (math.hypot(W / 2, R), L, .005), (s * W / 4, 0, H + R / 2), gl, rt, .001, 1, (0, s * math.atan2(R, W / 2), 0))
    rbox('back', (W, .005, H), (0, L / 2, H / 2), gl, rt, .001)
    gable = extrude_shape('gable_back', [(-W / 2, 0), (W / 2, 0), (0, R)], .005, gl, rt); gable.location = (0, L / 2, H)
    g2 = extrude_shape('gable_front', [(-W / 2, 0), (W / 2, 0), (0, R)], .005, gl, rt); g2.location = (0, -L / 2, H)
    rbox('front_l', (W / 2 - .3, .005, H), (-W / 4 - .15, -L / 2, H / 2), gl, rt, .001)
    rbox('front_r', (W / 2 - .3, .005, H), (W / 4 + .15, -L / 2, H / 2), gl, rt, .001)
    dr = node('door', rt, (-.3, -L / 2, 0))
    rbox('door_glass', (.6, .005, H - .02), (.3, 0, H / 2), gl, dr, .001)
    for (sx, sz, x, z) in ((.6, .02, .3, 0), (.6, .02, .3, H - .02), (.02, H, 0, H / 2), (.02, H, .6, H / 2)): rbox(f'door_frame{x}{z}', (sx, .02, sz), (x, 0, z), fm, dr, .004)
    for s in (-1, 1):
        plank_box(f'bench{s}', (.3, L - .2, .05), (s * .32, 0, .5), rt)
        for k in range(4):
            y = -.45 + k * .3
            lathe(f'pot{s}{k}', [(0, 0), (.05, 0), (.065, .1), (0, .1)], (s * .32, y, .525), mat('GF_Terracotta', 0xc8683a, 0, .8), rt, 16)
            sculpt(f'plant{s}{k}', [E((s * .32 + (j - 1) * .02, y + (j % 2) * .02, .65 + j * .02), 1, (.03, .025, .05), (0, (j - 1) * .3, 0)) for j in range(3)], rt, M_leaf(0x4ab83a if k % 2 else 0x2a8a2a), .004, uv=.05)
    D = 2.0
    clip(dr, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (0, 0, -1.3)), (D, (0, 0, -1.3))])
    rest(1.5)

# ================================================================ 3. beehive with bees
def beehive(rt):
    st = mat('GF_Hive', 0xf2d23a, 0, .5)
    for k in range(4): stick(f'stand_leg{k}', ((k % 2 - .5) * .4, (k // 2 - .5) * .3, 0), ((k % 2 - .5) * .4, (k // 2 - .5) * .3, .3), .02, M_walnut(), rt, 6)
    rbox('stand_top', (.5, .4, .04), (0, 0, .32), M_walnut(), rt, .006)
    for k in range(3): rbox(f'super{k}', (.45, .35, .18), (0, 0, .43 + k * .185), mat(f'GF_Super{k}', [0xf2d23a, 0xf6e6a0, 0xf2d23a][k], 0, .5), rt, .008)
    rbox('roof', (.52, .42, .06), (0, 0, .99), mat('GF_HiveRoof', 0xd8d8dc, .9, .4), rt, .008)
    rbox('entrance', (.25, .02, .025), (0, -.176, .36), M_blackmatte(), rt, .004)
    bees = []
    for k in range(8):
        o = node(f'orbit{k}', rt, (0, -.2, .45 + (k % 3) * .15))
        b = node(f'bee{k}', o, (.25 + (k % 3) * .08, 0, 0))
        sculpt(f'bee_body{k}', [E((0, 0, 0), 1, (.014, .009, .009)), E((.012, 0, .002), 1, (.007, .007, .007))], b, mat('GF_Bee', 0xf2b81a, 0, .4), .0015, uv=.02)
        for j in range(2): rbox(f'stripe{k}{j}', (.003, .019, .019), (-.004 + j * .007, 0, 0), M_blackmatte(), b, .003, 2)
        for s in (-1, 1): sphere(f'wing{k}{s}', .01, (0, s * .01, .008), mat('GF_Wing', 0xffffff, 0, .05, alpha=.4), b, 8, 6, (1, .4, .1))
        bees.append((o, k))
    D = 3.0
    for o, k in bees:
        sgn = 1 if k % 2 else -1
        clip(o, 'buzz', 'rotation_euler', [(i * D / 8, (.2 * math.sin(i + k), .1 * math.cos(i * 1.3 + k), sgn * i * math.pi / 4 + k)) for i in range(9)], linear=True)

# ================================================================ 4. chicken coop
def chicken_coop(rt):
    for k in range(4): stick(f'leg{k}', ((k % 2 - .5) * .8, (k // 2 - .5) * .6, 0), ((k % 2 - .5) * .8, (k // 2 - .5) * .6, .45), .03, M_walnut(), rt, 6)
    plank_box('floor', (.85, .65, .04), (0, 0, .45), rt)
    for (sx, sy, x, y) in ((.85, .03, 0, .31), (.03, .65, -.41, 0), (.03, .65, .41, 0)):
        plank_box(f'wall{x}{y}', (sx, sy, .5), (x, y, .72), rt)
    plank_box('front', (.85, .03, .5), (0, -.31, .72), rt)
    for s in (-1, 1): rbox(f'roof{s}', (.5, .8, .03), (s * .22, 0, 1.08), mat('GF_RoofRed', 0x8a2a1a, 0, .6), rt, .006, 2, (0, s * .55, 0))
    gable = extrude_shape('gable', [(-.43, 0), (.43, 0), (0, .3)], .66, M_plank(), rt); gable.location = (0, 0, .97)
    cyl('pophole_dark', .08, .01, (.0, -.326, .62), mat('GF_Dark', 0x1a140e, 0, 1), rt, 20, rot=(math.pi / 2, 0, 0))
    rp = node('ramp', rt, (0, -.33, .5))
    plank_box('ramp_m', (.25, .6, .02), (0, -.3, 0), rp)
    for k in range(6): rbox(f'cleat{k}', (.24, .015, .015), (0, -.05 - k * .1, .015), M_walnut(), rp, .003, 1)
    for k in range(3):
        sp = node(f'nest_egg{k}', rt, (-.25 + k * .05, 0, .49))
        sphere(f'egg{k}', .022, (0, 0, 0), mat('GF_Egg', 0xf2e0c8, 0, .4), sp, 16, 10, (1, 1, 1.3))
    hen = node('hen', rt, (.3, -.8, 0))
    sculpt('hen_m', [E((0, 0, .12), 1, (.11, .08, .09)), E((.09, 0, .22), 1, (.045, .04, .05)), E((-.1, 0, .19), 1, (.04, .03, .06), (0, .4, 0))], hen, mat('GF_Hen', 0xc86a2a, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=1.5), .005, uv=.05)
    sculpt('comb', [E((.1, 0, .27), 1, (.02, .005, .02))], hen, mat('GF_Comb', 0xd81a1a, 0, .5), .002, uv=.02)
    sculpt('beak', [E((.14, 0, .22), 1, (.02, .008, .008))], hen, mat('GF_Beak', 0xf2a01a, 0, .4), .002, uv=.02)
    for s in (-1, 1): stick(f'hen_leg{s}', (0, s * .03, .05), (0, s * .03, 0), .006, mat('GF_Beak', 0xf2a01a, 0, .4), hen, 6)
    D = 2.0
    clip(rp, 'open', 'rotation_euler', [(0, (-1.5, 0, 0)), (.4, (-1.5, 0, 0)), (1.1, (.85, 0, 0)), (D, (.85, 0, 0))])
    clip(hen, 'open', 'rotation_euler', [(i * .25, (0, (.3 if i % 2 else 0), 0)) for i in range(9)])
    rest(1.5)

# ================================================================ 5. compost bin
def compost_bin(rt):
    gm = mat('GF_Compost', 0x2a4a2a, 0, .7)
    lathe('bin', [(0, 0), (.35, 0), (.32, .8), (.3, .8), (.33, .03), (0, .03)], (0, 0, 0), gm, rt, 32)
    for k in range(5): torus(f'rib{k}', .345 - k * .006, .008, (0, 0, .1 + k * .16), gm, rt, 32, 6)
    lid = node('lid', rt, (0, .32, .8))
    lathe('lid_m', [(0, 0), (.34, 0), (.3, .06), (0, .08)], (0, -.32, 0), gm, lid, 32)
    sculpt('compost', [E((0, 0, .74), 1, (.3, .3, .06))], rt, mat('GF_Mulch', 0x4a3a1a, 0, 1, ntex='sand_nrm.jpg', nstr=3), .02, uv=.2)
    for k in range(6): sculpt(f'peel{k}', [E((math.cos(k) * .15, math.sin(k * 1.4) * .15, .79), 1, (.04, .02, .008), (0, 0, k))], rt, mat(f'GF_Peel{k % 3}', [0xf28a1a, 0xf2d23a, 0x6ac83a][k % 3], 0, .6), .003, uv=.03)
    puffs(rt, (0, 0, .85), 5, 2.0, .4, .018, 'steam', .6, .12)
    D = 2.0
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.0, (-1.4, 0, 0)), (D, (-1.4, 0, 0))])
    rest(1.5)

# ================================================================ 6. raised veggie bed
def veggie_bed(rt):
    for (sx, sy, x, y) in ((1.4, .05, 0, -.4), (1.4, .05, 0, .4), (.05, .85, -.7, 0), (.05, .85, .7, 0)):
        plank_box(f'side{x}{y}', (sx, sy, .3), (x, y, .15), rt)
    rbox('soil', (1.35, .75, .05), (0, 0, .26), M_soil(), rt, .01)
    plants = []
    rnd = random.Random(5)
    for i in range(5):
        for j in range(2):
            x, y = -.55 + i * .27, -.18 + j * .36
            p = node(f'plant{i}{j}', rt, (x, y, .28))
            kind = (i + j) % 3
            if kind == 0:
                for k in range(6):
                    a = k * 1.047
                    sculpt(f'lettuce{i}{j}{k}', [E((math.cos(a) * .04, math.sin(a) * .04, .04), 1, (.05, .03, .02), (0, -.5, a))], p, M_leaf(0x6ac83a), .004, uv=.03)
            elif kind == 1:
                sphere(f'cabbage{i}{j}', .07, (0, 0, .06), M_leaf(0x8ac86a), p, 20, 12, (1, 1, .85))
                for k in range(4): sculpt(f'outer{i}{j}{k}', [E((math.cos(k * 1.57) * .07, math.sin(k * 1.57) * .07, .05), 1, (.05, .03, .012), (0, -.8, k * 1.57))], p, M_leaf(0x4a9a3a), .004, uv=.03)
            else:
                for k in range(3):
                    stick(f'carrot_top{i}{j}{k}', ((k - 1) * .02, 0, 0), ((k - 1) * .04, rnd.uniform(-.02, .02), .15), .006, M_leaf(0x3ab83a), p, 4)
                cyl(f'carrot_crown{i}{j}', .018, .02, (0, 0, -.01), mat('GF_Carrot', 0xf28a1a, 0, .5), p, 12)
            plants.append(p)
    stick('stake', (.6, .3, .25), (.6, .3, .5), .008, M_walnut(), rt, 6)
    rbox('stake_tag', (.08, .005, .05), (.6, .29, .48), M_paper(), rt, .002)
    D = 3.0
    for k, p in enumerate(plants):
        clip(p, 'sway', 'rotation_euler', [(i * .375, (.05 * math.sin(i * .9 + k), .05 * math.cos(i * .7 + k), 0)) for i in range(9)])

# ================================================================ 7. hay bales & pitchfork
def hay_bales(rt):
    hm = mat('GF_Hay', 0xd0a848, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=6)
    for k, (x, y, z, rz) in enumerate(((-.4, 0, 0, 0), (.4, .05, 0, .1), (0, 0, .4, -.05))):
        b = rbox(f'bale{k}', (.75, .45, .4), (x, y, z + .2), hm, rt, .05, 3, (0, 0, rz))
        for j in range(40):
            r2 = random.Random(k * 100 + j); px, py = r2.uniform(-.36, .36), r2.uniform(-.21, .21)
            stick(f'tuft{k}{j}', (x + px, y + py, z + .4), (x + px + r2.uniform(-.06, .06), y + py + r2.uniform(-.06, .06), z + .41 + r2.uniform(0, .02)), .0025, mat('GF_Straw', 0xe8c868, 0, .9), rt, 3)
        for s in (-1, 1): rbox(f'twine{k}{s}', (.02, .46, .41), (x + s * .2, y, z + .2), mat('GF_Twine', 0xc8a050, 0, .8), rt, .006, 2, (0, 0, rz))
    rnd = random.Random(3)
    for k in range(30): stick(f'straw{k}', (rnd.uniform(-.8, .8), rnd.uniform(-.5, .5), .002), (rnd.uniform(-.8, .8), rnd.uniform(-.5, .5), .004), .003, hm, rt, 3)
    pf = node('pitchfork', rt, (.85, -.25, 0), (-.3, 0, -.2))
    stick('pf_handle', (0, 0, 0), (0, 0, 1.3), .015, M_walnut(), pf, 8)
    for k in range(4): tube(f'tine{k}', [Vector(((k - 1.5) * .03, 0, 1.3)), Vector(((k - 1.5) * .035, -.02, 1.45)), Vector(((k - 1.5) * .035, -.01, 1.55))], .005, M_satin(), pf, 6)

# ================================================================ 8. hand water pump
def water_pump(rt):
    gm = mat('GF_PumpGreen', 0x2a6a4a, .7, .4, ntex='rough_metal.jpg', nstr=.6)
    cyl('slab', .3, .08, (0, 0, 0), mat('GF_Stone', 0x8a8a84, 0, .9, ntex='concrete_nrm.jpg'), rt, 24)
    lathe('body', [(0, 0), (.08, 0), (.07, .1), (.06, .7), (.07, .75), (0, .78)], (0, 0, .08), gm, rt, 24)
    tube('spout', [Vector((0, -.05, .65)), Vector((0, -.18, .64)), Vector((0, -.22, .58))], .025, gm, rt, 12)
    hd = node('handle', rt, (0, .05, .82))
    tube('handle_m', [Vector((0, 0, 0)), Vector((0, .15, .02)), Vector((0, .35, -.04)), Vector((0, .45, -.1))], .016, gm, hd, 8)
    lathe('bucket', [(0, 0), (.1, 0), (.12, .2), (.115, .2), (.095, .006), (0, .006)], (0, -.25, .08), mat('GF_Bucket', 0xa8aab0, .8, .35), rt, 24)
    cyl('bucket_water', .11, .005, (0, -.25, .23), mat('GF_Water', 0xa8e0ff, 0, .05, transm=.7, alpha=.7), rt, 24)
    wt = node('gush', rt, (0, -.22, .58))
    cyl('gush_m', .018, .32, (0, 0, -.32), mat('GF_Gush', 0xc8eaff, 0, .02, transm=.7, alpha=.6), wt, 12)
    D = 1.6
    clip(hd, 'pump', 'rotation_euler', [(0, (-.4, 0, 0)), (.4, (.4, 0, 0)), (.8, (-.4, 0, 0)), (1.2, (.4, 0, 0)), (D, (-.4, 0, 0))])
    clip(wt, 'pump', 'scale', [(i * .2, ((1, 1, 1) if i % 4 in (1, 2) else (.6, .6, .7))) for i in range(9)])

# ================================================================ 9. birdhouse
def birdhouse(rt):
    stick('pole', (0, 0, 0), (0, 0, 1.2), .025, M_walnut(), rt, 8)
    hs = node('house', rt, (0, 0, 1.2))
    bm = mat('GF_Birdhouse', 0x5ab8d8, 0, .5)
    rbox('box', (.2, .2, .22), (0, 0, .11), bm, hs, .01)
    for s in (-1, 1): rbox(f'roof{s}', (.16, .26, .02), (s * .065, 0, .27), mat('GF_RoofRed', 0x8a2a1a, 0, .6), hs, .004, 2, (0, s * .7, 0))
    gable = extrude_shape('gable', [(-.1, 0), (.1, 0), (0, .08)], .2, bm, hs); gable.location = (0, 0, .22)
    cyl('hole', .03, .01, (0, -.102, .14), mat('GF_Dark', 0x1a140e, 0, 1), hs, 20, rot=(math.pi / 2, 0, 0))
    stick('perch', (0, -.1, .08), (0, -.16, .08), .005, M_walnut(), hs, 6)
    bd = node('bird', hs, (0, -.07, .13))
    sculpt('bird_m', [E((0, 0, 0), 1, (.025, .025, .022)), E((0, -.025, .015), 1, (.018, .018, .018))], bd, mat('GF_Bird', 0xc86a3a, 0, .6), .002, uv=.03)
    sculpt('bird_beak', [E((0, -.045, .015), 1, (.004, .01, .004))], bd, mat('GF_Beak', 0xf2a01a, 0, .4), .001, uv=.02)
    for s in (-1, 1): sphere(f'bird_eye{s}', .003, (s * .01, -.038, .022), M_blackgloss(), bd, 8, 6)
    D = 2.0
    clip(bd, 'peek', 'location', [(0, (0, -.07, .13)), (.4, (0, -.07, .13)), (.7, (0, -.115, .13)), (1.4, (0, -.115, .13)), (1.7, (0, -.07, .13)), (D, (0, -.07, .13))])
    clip(bd, 'peek', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, .4)), (1.1, (0, 0, -.4)), (1.4, (0, 0, 0)), (D, (0, 0, 0))])
    rest(1.0)

# ================================================================ 10. harvest crate
def harvest_crate(rt):
    for k in range(3): plank_box(f'slat_f{k}', (.6, .02, .07), (0, -.2, .05 + k * .09), rt)
    for k in range(3): plank_box(f'slat_b{k}', (.6, .02, .07), (0, .2, .05 + k * .09), rt)
    for s in (-1, 1): plank_box(f'end{s}', (.02, .42, .28), (s * .3, 0, .14), rt)
    plank_box('bottom', (.6, .4, .02), (0, 0, .01), rt)
    rnd = random.Random(8)
    veg = [('tomato', 0xd81a1a, .035), ('pepper', 0xf2c21a, .03), ('eggplant', 0x5a1a6a, .03), ('potato', 0xc8a060, .035), ('onion', 0xd8a86a, .035)]
    for k in range(20):
        name, c, r = veg[k % len(veg)]
        x, y = rnd.uniform(-.24, .24), rnd.uniform(-.15, .15)
        sc = (1.8, 1, 1) if name == 'eggplant' else (1.1, 1, .9)
        sphere(f'{name}{k}', r, (x, y, .05 + r + (k // 10) * .05), mat(f'GF_{name}', c, 0, .35, coat=.5), rt, 16, 10, sc).rotation_euler = (0, 0, rnd.uniform(0, 3))
    for k in range(3):
        cr = node(f'carrot{k}', rt, (-.1 + k * .1, .32, .03), (0, math.pi / 2 - .1, .3 * k))
        cyl(f'carrot_m{k}', .02, .18, (0, 0, 0), mat('GF_Carrot', 0xf28a1a, 0, .5), cr, 12, r2=.004)
        for j in range(3): stick(f'carrot_leaf{k}{j}', (0, 0, 0), ((j - 1) * .02, 0, -.1), .004, M_leaf(0x3ab83a), cr, 4)
    text_mesh('stencil', 'KURO FARM', .04, (0, -.212, .14), mat('GF_Stencil', 0x2a2a2a, 0, .8), rt, .0005)

# ================================================================ 11. water trough
def water_trough(rt):
    sm = mat('GF_Galv', 0xb8bcc2, .8, .4, ntex='rough_metal.jpg', nstr=.5)
    lathe('trough', [(0, 0), (.4, 0), (.45, .35), (.44, .36), (.39, .01), (0, .01)], (0, 0, 0), sm, rt, 40).scale = (1.8, 1, 1)
    rings = []
    wt = node('water', rt, (0, 0, .3))
    cyl('water_m', .43, .005, (0, 0, 0), mat('GF_TroughWater', 0x6a9ab8, 0, .02, transm=.6, coat=1), wt, 40).scale = (1.8, 1, 1)
    for k in range(2):
        r = torus(f'ripple{k}', .1, .002, (.2, .05, .303), mat('GF_Ripple', 0xffffff, 0, .05, alpha=.5), rt, 32, 4); rings.append(r)
    for k in range(3): sculpt(f'leaf{k}', [E((-.3 + k * .2, -.1 + k * .08, .306), 1, (.025, .015, .002), (0, 0, k))], rt, M_leaf(0xc8a03a), .002, uv=.02)
    stick('hose', (.6, .3, .5), (.55, .2, .35), .015, mat('GF_Hose', 0x2ac86a, 0, .4), rt, 8)
    D = 1.5
    for k, r in enumerate(rings): clip(r, 'ripple', 'scale', [(0, (.3 + k * .4,) * 2 + (1,)), (D, (1.6 + k * .4,) * 2 + (1,))], linear=True)

# ================================================================ 12. pumpkin patch
def pumpkin_patch(rt):
    sculpt('ground', [E((0, 0, -.02), 1, (1.0, .8, .03))], rt, M_soil(), .03, uv=.3)
    rnd = random.Random(10)
    pm = mat('GF_Pumpkin', 0xe8761a, 0, .45, coat=.3)
    pumps = []
    for k, (x, y, r) in enumerate(((-.45, -.2, .18), (.1, .15, .24), (.5, -.25, .14), (-.2, .4, .12), (.55, .35, .1))):
        p = node(f'pumpkin{k}', rt, (x, y, 0))
        for j in range(8):
            a = j * math.pi / 4
            sphere(f'lobe{k}{j}', r * .55, (math.cos(a) * r * .45, math.sin(a) * r * .45, r * .75), pm, p, 20, 12, (1, 1, 1.35))
        sphere(f'core{k}', r * .6, (0, 0, r * .75), pm, p, 20, 12, (1, 1, 1.2))
        tube(f'stem{k}', [Vector((0, 0, r * 1.45)), Vector((.01, 0, r * 1.6)), Vector((.03, .01, r * 1.7))], r * .08, mat('GF_Stem', 0x5a6a2a, 0, .7), p, 6)
        pumps.append(p)
    for k in range(10):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(.2, .7)
        sculpt(f'leaf{k}', [E((math.cos(a) * d, math.sin(a) * d, .02), 1, (.09, .08, .006), (0, 0, a))], rt, M_leaf(0x3a8a2a), .006, uv=.05)
    tube('vine', [Vector((-.45, -.2, .02)), Vector((-.2, 0, .02)), Vector((.1, .15, .02)), Vector((.3, -.1, .02)), Vector((.5, -.25, .02))], .012, M_leaf(0x4a7a2a), rt, 6)
    D = 3.0
    for k, p in enumerate(pumps):
        clip(p, 'wobble', 'rotation_euler', [(i * .375, (.02 * math.sin(i + k), .02 * math.cos(i * 1.2 + k), 0)) for i in range(9)])

for _k in ('watering_can', 'greenhouse', 'beehive', 'chicken_coop', 'compost_bin', 'veggie_bed', 'hay_bales', 'water_pump', 'birdhouse', 'harvest_crate',
           'water_trough', 'pumpkin_patch'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('watering_can', 'greenhouse', 'beehive', 'chicken_coop', 'compost_bin', 'veggie_bed', 'hay_bales', 'water_pump',
                                            'birdhouse', 'harvest_crate', 'water_trough', 'pumpkin_patch')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
