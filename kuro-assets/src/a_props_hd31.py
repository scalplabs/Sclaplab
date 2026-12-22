"""Props HD batch 31 (pet life): cat tower (dangling toys swing), dog house with bowl (name plate KURO), hooded litter box (flap swings),
auto feeder (kibble drops), hamster cage with wheel (wheel spins), pet carrier (door swings open), donut dog bed, scratching post with spring ball
(ball wobbles), laser pointer (red dot darts), leash wall hook (leashes sway), pet water fountain (water flows), chew toys (ball rolls).
run: python3 a_props_hd31.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

def M_sisal(): return mat('PT_Sisal', 0xd8c090, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=3)
def M_plush(name, c): return mat(name, c, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=2.5)
def coil(name, r, h, turns, wr, m, parent, loc=(0, 0, 0)):
    pts = [Vector((loc[0] + math.cos(t) * r, loc[1] + math.sin(t) * r, loc[2] + h * t / (turns * 2 * math.pi))) for t in [i * .3 for i in range(int(turns * 2 * math.pi / .3) + 1)]]
    return tube(name, pts, wr, m, parent, 6)

# ================================================================ 1. cat tower
def cat_tower(rt):
    pl = M_plush('PT_Beige', 0xd8c8b0)
    rbox('base', (.6, .5, .05), (0, 0, .025), pl, rt, .02)
    for (x, y, h) in ((-.18, -.12, .55), (.18, .12, 1.05), (-.15, .15, .85)):
        cyl(f'post{x}{y}', .055, h, (x, y, .05), M_sisal(), rt, 24)
    rbox('shelf1', (.45, .35, .04), (-.05, 0, .62), pl, rt, .02)
    rbox('shelf2', (.4, .3, .04), (0, .05, .9), pl, rt, .02)
    cyl('top_bed', .2, .05, (.18, .12, 1.1), pl, rt, 32)
    torus('top_rim', .19, .04, (.18, .12, 1.17), pl, rt, 32, 10)
    cb = node('cubby', rt, (.12, -.1, .05))
    rbox('cubby_m', (.32, .28, .3), (0, 0, .15), pl, cb, .03)
    cyl('cubby_hole', .1, .02, (0, -.141, .15), mat('PT_Dark', 0x2a2420, 0, 1), cb, 32, rot=(math.pi / 2, 0, 0))
    toys = []
    for k, (x, y, z, c) in enumerate(((-.25, -.1, .6, 0xd81a5a), (.2, -.12, .88, 0x1a6ad8))):
        t = node(f'toy{k}', rt, (x, y, z))
        stick(f'toy_string{k}', (0, 0, 0), (0, 0, -.2), .0015, mat('PT_String', 0xf6f2e6, 0, .6), t, 3)
        sphere(f'toy_ball{k}', .03, (0, 0, -.22), M_plush(f'PT_Pom{k}', c), t, 16, 10)
        for j in range(5): stick(f'feather{k}{j}', (0, 0, -.24), ((j - 2) * .01, 0, -.3), .002, mat(f'PT_Feather{k}', c, 0, .8), t, 3)
        toys.append(t)
    D = 2.0
    for k, t in enumerate(toys):
        clip(t, 'swing', 'rotation_euler', [(i * .25, (.35 * math.sin(i * 1.5 + k), .2 * math.cos(i * 1.2 + k), 0)) for i in range(9)])

# ================================================================ 2. dog house
def dog_house(rt):
    wm = mat('PT_HouseWood', 0xffffff, 0, .6, tex='wood_pine_col.jpg')
    for (sx, sy, x, y) in ((.8, .04, 0, -.4), (.8, .04, 0, .4), (.04, .84, -.4, 0), (.04, .84, .4, 0)):
        b = rbox(f'wall{x}{y}', (sx, sy, .55), (x, y, .3), wm, rt, .006); uv_box(b, .6)
    gable = [(-.42, 0), (.42, 0), (0, .3)]
    for s in (-1, 1):
        g = extrude_shape(f'gable{s}', gable, .04, wm, rt); g.location = (0, s * .4, .575); uv_box(g, .6)
    rf = mat('PT_Roof', 0xc83a2a, 0, .5)
    for s in (-1, 1):
        rbox(f'roof{s}', (.56, .95, .03), (s * .215, 0, .745), rf, rt, .008, 2, (0, s * .62, 0))
    rbox('floor', (.8, .84, .05), (0, 0, .025), wm, rt, .006)
    door = [(-.15, 0), (.15, 0), (.15, .25)] + [(math.cos(t) * .15, .25 + math.sin(t) * .15) for t in [i * math.pi / 10 for i in range(11)]] + [(-.15, .25)]
    dr = extrude_shape('door_hole', door, .05, mat('PT_Dark', 0x2a2420, 0, 1), rt); dr.location = (0, -.41, .05)
    rbox('plate', (.2, .01, .06), (0, -.43, .52), M_walnut(), rt, .004)
    text_mesh('plate_txt', 'KURO', .035, (0, -.436, .505), mat('PT_Ink', 0xf6f2e6, 0, .5), rt, .0008)
    lathe('bowl', [(0, 0), (.08, 0), (.11, .06), (.1, .065), (.07, .01), (0, .01)], (.45, -.6, 0), mat('PT_BowlSteel', 0xd8d8dc, 1, .2), rt, 32)
    for k in range(10): sphere(f'kibble{k}', .009, (.45 + (k % 4 - 1.5) * .025, -.6 + (k // 4 - 1) * .025, .045), mat('PT_Kibble', 0x8a5a2a, 0, .7), rt, 8, 6)
    bn = node('bone', rt, (-.4, -.65, .02), (0, 0, .5))
    stick('bone_shaft', (-.06, 0, 0), (.06, 0, 0), .012, mat('PT_Bone', 0xf6f0e0, 0, .5), bn, 12)
    for sx in (-1, 1):
        for sy in (-1, 1): sphere(f'knob{sx}{sy}', .016, (sx * .065, sy * .012, 0), mat('PT_Bone', 0xf6f0e0, 0, .5), bn, 12, 8)

# ================================================================ 3. hooded litter box
def litter_box(rt):
    pm = mat('PT_Litter', 0x8ac8d8, 0, .35, coat=.4)
    rbox('tray', (.55, .42, .12), (0, 0, .06), pm, rt, .03)
    rbox('sand', (.5, .37, .02), (0, 0, .11), mat('PT_Sand', 0xe8dcc0, 0, .95, ntex='sand_nrm.jpg', nstr=2), rt, .01)
    hood = [(-.27, 0)] + [(math.cos(t) * .27, math.sin(t) * .32) for t in [i * math.pi / 14 for i in range(15)]]
    hd = extrude_shape('hood', hood[1:], .42, mat('PT_Hood', 0xf2f2ee, 0, .35, coat=.4), rt); hd.location = (0, 0, .12)
    fl = node('flap', rt, (0, -.215, .38))
    rbox('flap_m', (.22, .008, .22), (0, 0, -.11), mat('PT_Flap', 0xffffff, 0, .05, transm=.6, alpha=.5), fl, .01)
    rbox('handle', (.12, .03, .02), (0, 0, .45), M_blackmatte(), rt, .008)
    rbox('scoop', (.08, .12, .015), (.38, -.15, .0075), mat('PT_Scoop', 0xd81a5a, 0, .4), rt, .006, 2, (0, 0, .4))
    D = 2.0
    clip(fl, 'flap', 'rotation_euler', [(0, (0, 0, 0)), (.3, (-.9, 0, 0)), (.6, (.3, 0, 0)), (.9, (-.2, 0, 0)), (1.2, (.08, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 4. auto feeder
def auto_feeder(rt):
    wm = mat('PT_Feeder', 0xf6f6f2, 0, .35, coat=.4)
    rbox('base', (.25, .3, .12), (0, 0, .06), wm, rt, .03)
    lathe('hopper', [(0, 0), (.09, 0), (.1, .22), (.095, .23), (0, .23)], (0, .04, .12), mat('PT_Hopper', 0xffffff, 0, .05, transm=.7, alpha=.5), rt, 32)
    for k in range(40): sphere(f'hop_kib{k}', .009, ((k % 5 - 2) * .025, .04 + (k // 5 % 3 - 1) * .02, .14 + k // 15 * .03 + (k % 3) * .005), mat('PT_Kibble', 0x8a5a2a, 0, .7), rt, 8, 6)
    cyl('lid', .1, .02, (0, .04, .35), M_satin(), rt, 32)
    rbox('display', (.08, .005, .03), (0, -.151, .08), mat('PT_LCD', 0x1a3a1a, 0, .2, emit=0x3aff6a, emit_s=1.5), rt, .003)
    text_mesh('time', '08:00', .014, (0, -.154, .074), M_glow('PT_Digits', 0x5aff7a, 5), rt, .0003)
    lathe('tray', [(0, 0), (.08, 0), (.09, .035), (.085, .035), (.075, .006), (0, .006)], (0, -.25, 0), mat('PT_TrayS', 0xd8d8dc, 1, .2), rt, 32)
    rbox('chute', (.05, .08, .04), (0, -.17, .08), wm, rt, .01, 2, (.5, 0, 0))
    dr = node('drop', rt, (0, -.22, .07))
    for k in range(5): sphere(f'drop_kib{k}', .009, ((k % 2 - .5) * .015, (k % 3 - 1) * .01, -k * .015), mat('PT_Kibble', 0x8a5a2a, 0, .7), dr, 8, 6)
    D = 2.0
    clip(dr, 'dispense', 'location', [(0, (0, -.22, .09)), (.3, (0, -.22, .09)), (.9, (0, -.25, .015)), (D, (0, -.25, .015))])
    clip(dr, 'dispense', 'scale', [(0, (.01, .01, .01)), (.29, (.01, .01, .01)), (.3, (1, 1, 1)), (D, (1, 1, 1))], linear=True)
    rest(1.2)

# ================================================================ 5. hamster cage
def hamster_cage(rt):
    rbox('tray', (.6, .4, .1), (0, 0, .05), mat('PT_CageBase', 0x6ac8a8, 0, .35, coat=.4), rt, .02)
    rbox('bedding', (.56, .36, .02), (0, 0, .1), mat('PT_Bedding', 0xe8d8b0, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=3), rt, .005)
    wire = M_chrome()
    for k in range(25): stick(f'bar_f{k}', (-.29 + k * .024, -.19, .1), (-.29 + k * .024, -.19, .45), .0018, wire, rt, 4)
    for k in range(25): stick(f'bar_b{k}', (-.29 + k * .024, .19, .1), (-.29 + k * .024, .19, .45), .0018, wire, rt, 4)
    for k in range(16): stick(f'bar_l{k}', (-.29, -.19 + k * .025, .1), (-.29, -.19 + k * .025, .45), .0018, wire, rt, 4)
    for k in range(16): stick(f'bar_r{k}', (.29, -.19 + k * .025, .1), (.29, -.19 + k * .025, .45), .0018, wire, rt, 4)
    for z in (.1, .45):
        for (a, b) in (((-.29, -.19), (.29, -.19)), ((-.29, .19), (.29, .19)), ((-.29, -.19), (-.29, .19)), ((.29, -.19), (.29, .19))):
            stick(f'rim{z}{a}{b}', (a[0], a[1], z), (b[0], b[1], z), .003, wire, rt, 6)
    for k in range(16): stick(f'roof{k}', (-.29, -.19 + k * .025, .45), (.29, -.19 + k * .025, .45), .0018, wire, rt, 4)
    wh = node('wheel', rt, (.12, .05, .25))
    torus('wheel_rim', .13, .006, (0, 0, 0), mat('PT_Wheel', 0xf28a1a, 0, .35), wh, 40, 8, (0, math.pi / 2, 0))
    torus('wheel_rim2', .13, .006, (.06, 0, 0), mat('PT_Wheel', 0xf28a1a, 0, .35), wh, 40, 8, (0, math.pi / 2, 0))
    for k in range(24):
        a = k * math.pi / 12
        stick(f'rung{k}', (0, math.cos(a) * .13, math.sin(a) * .13), (.06, math.cos(a) * .13, math.sin(a) * .13), .003, mat('PT_Wheel', 0xf28a1a, 0, .35), wh, 4)
    cyl('wheel_back', .13, .004, (0, 0, 0), mat('PT_Wheel', 0xf28a1a, 0, .35), wh, 40, rot=(0, math.pi / 2, 0))
    stick('wheel_stand', (.03, .05, .1), (.03, .05, .25), .008, mat('PT_Wheel', 0xf28a1a, 0, .35), rt, 6)
    rbox('house', (.14, .12, .1), (-.18, .08, .16), mat('PT_House', 0xd81a5a, 0, .4), rt, .03)
    cyl('house_door', .03, .01, (-.18, .019, .16), mat('PT_Dark', 0x2a2420, 0, 1), rt, 20, rot=(math.pi / 2, 0, 0))
    lathe('bottle', [(0, 0), (.025, .01), (.025, .14), (0, .15)], (-.25, .2, .2), mat('PT_Bottle', 0x8ac8f0, 0, .05, transm=.7), rt, 20)
    stick('bottle_spout', (-.25, .2, .2), (-.25, .17, .14), .004, M_satin(), rt, 6)
    D = 1.0
    clip(wh, 'run', 'rotation_euler', [(0, (0, 0, 0)), (D, (2 * math.pi, 0, 0))], linear=True)

# ================================================================ 6. pet carrier
def pet_carrier(rt):
    sm = mat('PT_Carrier', 0x8ac8d8, 0, .35, coat=.4)
    rbox('bottom', (.5, .35, .15), (0, 0, .075), sm, rt, .03)
    rbox('top', (.5, .35, .17), (0, 0, .235), mat('PT_CarrierTop', 0xf2f2ee, 0, .35, coat=.4), rt, .04)
    for k in range(5): rbox(f'vent{k}', (.012, .36, .06), (-.15 + k * .075, 0, .24), M_blackmatte(), rt, .004)
    rbox('handle', (.22, .04, .04), (0, 0, .345), M_blackmatte(), rt, .015)
    dr = node('door', rt, (-.17, -.176, .02))
    gm = M_chrome()
    for k in range(9): stick(f'gate_v{k}', (.02 + k * .035, 0, 0), (.02 + k * .035, 0, .28), .0025, gm, dr, 4)
    for z in (0, .14, .28): stick(f'gate_h{z}', (.02, 0, z), (.3, 0, z), .003, gm, dr, 4)
    rbox('latch', (.03, .01, .04), (.3, -.005, .14), M_satin(), dr, .004)
    sculpt('blanket', [E((0, 0, .03), 1, (.22, .15, .025))], rt, M_plush('PT_Blanket', 0xf28aa8), .008, uv=.05)
    D = 2.0
    clip(dr, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (0, 0, -1.7)), (D, (0, 0, -1.7))])
    rest(1.5)

# ================================================================ 7. donut dog bed
def dog_bed(rt):
    torus('rim', .4, .13, (0, 0, .13), M_plush('PT_BedRim', 0xc8b098), rt, 48, 20).scale = (1, 1, .8)
    cyl('cushion', .38, .08, (0, 0, .0), M_plush('PT_BedIn', 0xe8dcc8), rt, 48)
    sculpt('pillow', [E((0, 0, .1), 1, (.25, .22, .04))], rt, M_plush('PT_BedPillow', 0xf2e8d8), .01, uv=.05)
    bn = node('toy_bone', rt, (.1, -.05, .14), (0, 0, .7))
    stick('tb_shaft', (-.05, 0, 0), (.05, 0, 0), .012, mat('PT_ToyBone', 0x1a6ad8, 0, .5), bn, 12)
    for sx in (-1, 1):
        for sy in (-1, 1): sphere(f'tb_knob{sx}{sy}', .015, (sx * .055, sy * .011, 0), mat('PT_ToyBone', 0x1a6ad8, 0, .5), bn, 12, 8)

# ================================================================ 8. scratching post
def scratch_post(rt):
    rbox('base', (.4, .4, .04), (0, 0, .02), M_plush('PT_Base2', 0x6a6a70), rt, .015)
    cyl('post', .06, .55, (0, 0, .04), M_sisal(), rt, 24)
    for k in range(18): torus(f'rope{k}', .061, .006, (0, 0, .07 + k * .028), M_sisal(), rt, 24, 6)
    rbox('top', (.22, .22, .03), (0, 0, .6), M_plush('PT_Base2', 0x6a6a70), rt, .01)
    sp = node('spring', rt, (.15, .15, .04))
    coil('spring_m', .006, .35, 30, .0015, M_chrome(), sp)
    bl = node('ball', sp, (0, 0, .36))
    sphere('ball_m', .035, (0, 0, 0), M_plush('PT_Ball', 0xd81a5a), bl, 16, 10)
    D = 1.6
    clip(sp, 'boing', 'rotation_euler', [(i * .1, (.35 * math.sin(i * 1.7) * math.exp(-i * .1), .25 * math.cos(i * 1.3) * math.exp(-i * .1), 0)) for i in range(17)])

# ================================================================ 9. laser pointer
def laser_pointer(rt):
    rbox('floor', (1.6, 1.0, .01), (0, .3, .005), mat('PT_Floor', 0xc8a070, 0, .5, tex='wood_pine_col.jpg'), rt, .003)
    lp = node('pointer', rt, (-.6, -.15, .02), (0, 0, .3))
    cyl('body', .008, .1, (0, 0, 0), M_satin(), lp, 16, rot=(math.pi / 2, 0, 0))
    cyl('btn', .003, .003, (0, -.05, .008), mat('PT_Red', 0xd81a1a, 0, .4), lp, 8)
    dot = node('dot', rt, (0, .3, .011))
    cyl('dot_m', .012, .001, (0, 0, 0), M_glow('PT_Laser', 0xff1a1a, 30), dot, 16)
    cyl('dot_halo', .03, .0005, (0, 0, -.0002), mat('PT_Halo', 0xff3a3a, 0, .5, emit=0xff3a3a, emit_s=3, alpha=.3), dot, 16)
    D = 3.0
    pts = [(0, .3), (.3, .5), (.5, .2), (.2, .0), (-.2, .4), (.1, .7), (.4, .45), (-.1, .2), (0, .3)]
    clip(dot, 'dart', 'location', [(i * D / 8, (x, y, .011)) for i, (x, y) in enumerate(pts)])

# ================================================================ 10. leash wall hook
def leash_hook(rt):
    rbox('board', (.5, .03, .15), (0, 0, 1.2), M_walnut(), rt, .008)
    rbox('wall', (.9, .02, 1.5), (0, .03, .75), mat('PT_Wall', 0xe8e4dc, 0, .9, ntex='concrete_nrm.jpg', nstr=.3), rt, .005)
    cols = [0xd81a3a, 0x1a6ad8, 0x2ac86a]
    lshs = []
    for k, c in enumerate(cols):
        x = -.15 + k * .15
        tube(f'hook{k}', [Vector((x, -.015, 1.2)), Vector((x, -.06, 1.19)), Vector((x, -.07, 1.22))], .006, M_brass(), rt, 8)
        l = node(f'leash{k}', rt, (x, -.06, 1.19))
        tube(f'leash_m{k}', [Vector((0, 0, 0)), Vector((-.015, -.005, -.3)), Vector((0, -.01, -.6)), Vector((.015, -.005, -.35)), Vector((0, 0, 0))], .006, mat(f'PT_Leash{k}', c, 0, .5), l, 6)
        torus(f'clasp{k}', .012, .003, (0, -.01, -.62), M_satin(), l, 16, 4, (math.pi / 2, 0, 0))
        lshs.append(l)
    D = 2.0
    for k, l in enumerate(lshs):
        clip(l, 'sway', 'rotation_euler', [(i * .25, (.08 * math.sin(i * 1.3 + k), .05 * math.sin(i * .9 + k * 2), 0)) for i in range(9)])

# ================================================================ 11. pet water fountain
def pet_fountain(rt):
    lathe('basin', [(0, 0), (.12, 0), (.15, .08), (.145, .085), (.115, .01), (0, .01)], (0, 0, 0), mat('PT_Fountain', 0xf2f2ee, 0, .3, coat=.5), rt, 40)
    cyl('water', .14, .004, (0, 0, .07), mat('PT_Water', 0x8ad0ff, 0, .02, transm=.8, coat=1), rt, 40)
    lathe('tower', [(0, 0), (.05, 0), (.04, .1), (.03, .12), (0, .12)], (0, 0, .07), mat('PT_Fountain', 0xf2f2ee, 0, .3), rt, 24)
    fl = node('flow', rt, (0, 0, .19))
    for k in range(6):
        a = k * math.pi / 3
        tube(f'stream{k}', [Vector((0, 0, 0)), Vector((math.cos(a) * .04, math.sin(a) * .04, .01)), Vector((math.cos(a) * .07, math.sin(a) * .07, -.04)), Vector((math.cos(a) * .08, math.sin(a) * .08, -.12))], .004, mat('PT_Stream', 0xc8eaff, 0, .02, transm=.7, alpha=.7), fl, 6)
    rings = []
    for k in range(2):
        r = torus(f'ripple{k}', .1, .002, (0, 0, .073), mat('PT_Ripple', 0xffffff, 0, .05, alpha=.5), rt, 40, 4); rings.append(r)
    D = 1.0
    clip(fl, 'flow', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, math.pi / 3))], linear=True)
    for k, r in enumerate(rings): clip(r, 'flow', 'scale', [(0, (.6 + k * .2,) * 2 + (1,)), (D, (1.3 + k * .2,) * 2 + (1,))], linear=True)

# ================================================================ 12. chew toys
def chew_toys(rt):
    bl = node('ball', rt, (-.3, 0, .035))
    sp = node('ball_spin', bl, (0, 0, 0))
    sphere('ball_m', .035, (0, 0, 0), mat('PT_Tennis', 0xc8e81a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), sp, 24, 16)
    torus('seam', .035, .002, (0, 0, 0), mat('PT_Seam', 0xf6f6f2, 0, .6), sp, 32, 4, (.5, .3, 0))
    rp = node('rope', rt, (.1, .05, .02), (0, 0, .4))
    for k in range(3): tube(f'rope_strand{k}', [Vector((-.15 + t * .3, math.sin(t * 12 + k * 2.1) * .008, .012 + math.cos(t * 12 + k * 2.1) * .008)) for t in [i / 20 for i in range(21)]], .007, mat(f'PT_Rope{k}', [0xd81a3a, 0xf6f2e6, 0x1a6ad8][k], 0, .9), rp, 6)
    for s in (-1, 1): sphere(f'rope_knot{s}', .025, (s * .16, 0, .02), mat('PT_Knot', 0xf6f2e6, 0, .9), rp, 16, 10)
    ck = node('squeaky', rt, (-.05, -.2, 0))
    sculpt('chicken', [E((0, 0, .04), 1, (.05, .035, .04)), E((.04, 0, .08), 1, (.025, .025, .025))], ck, mat('PT_Squeak', 0xf2c21a, 0, .3, coat=.5), .003, uv=.03)
    D = 2.0
    clip(bl, 'roll', 'location', [(0, (-.45, 0, .035)), (D, (.0, .1, .035))])
    clip(sp, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (D, (-2.5, 12, 0))])
    clip(ck, 'roll', 'scale', [(0, (1, 1, 1)), (.5, (1.15, 1.15, .7)), (.7, (1, 1, 1)), (D, (1, 1, 1))])

for _k in ('cat_tower', 'dog_house', 'litter_box', 'auto_feeder', 'hamster_cage', 'pet_carrier', 'dog_bed', 'scratch_post', 'laser_pointer', 'leash_hook',
           'pet_fountain', 'chew_toys'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('cat_tower', 'dog_house', 'litter_box', 'auto_feeder', 'hamster_cage', 'pet_carrier', 'dog_bed', 'scratch_post',
                                            'laser_pointer', 'leash_hook', 'pet_fountain', 'chew_toys')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
