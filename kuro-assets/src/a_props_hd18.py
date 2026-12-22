"""Props HD batch 18 (fantasy & sci-fi): UFO (spins, tractor beam), humanoid robot (waves, eyes glow), magic portal (swirl spins),
time machine (rings spin, lights), wizard staff (orb floats & glows), sword in the stone (sword rises), knight's shield & crossed swords,
dragon egg (wobbles & cracks), little alien (waves, antenna bob), cartoon bomb (fuse burns, shakes), jetpack (flames), magic lamp (genie smoke).
run: python3 a_props_hd18.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd5 import puffs
from a_props_hd15 import eye

def beam_mat(name, c, a=.15): return mat(name, c, 0, .9, alpha=a, emit=c, emit_s=3, double=True)

# ================================================================ 1. UFO
def ufo(rt):
    hull = mat('UF_Hull', 0xb8c0c8, 1, .2, coat=.6)
    u = node('ufo', rt, (0, 0, 1.6))
    sp = node('spin', u, (0, 0, 0))
    lathe('saucer', [(0, -.12), (.35, -.1), (.85, -.02), (.9, 0), (.85, .03), (.4, .1), (0, .12)], (0, 0, 0), hull, sp, 64)
    lathe('dome', [(0, .1), (.32, .1), (.3, .2), (.2, .3), (0, .34)], (0, 0, 0), mat('UF_Dome', 0x8ad8ff, 0, .02, transm=.8, ior=1.4, coat=1), sp, 48)
    lights = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        l = node(f'light{k}', sp, (math.cos(a) * .86, math.sin(a) * .86, 0))
        sphere(f'light_m{k}', .035, (0, 0, 0), M_glow(f'UF_Light{k % 3}', [0xff3a5a, 0x3affa8, 0xffd83a][k % 3], 12), l, 12, 8)
        lights.append(l)
    for k in range(3): torus(f'panel_ring{k}', .45 + k * .14, .006, (0, 0, .06 - k * .025), M_satin(), sp, 64, 4)
    lathe('underside_glow', [(0, -.12), (.3, -.12), (.28, -.13), (0, -.13)], (0, 0, 0), M_glow('UF_Under', 0x8affd8, 8), u, 48)
    beam = node('beam', u, (0, 0, -.13))
    cyl('beam_cone', .28, 1.45, (0, 0, -1.45), beam_mat('UF_Beam', 0x8affd8, .12), beam, 48, r2=.28, cap=False).scale = (1, 1, 1)
    bm = beam.children[0]; bm.data.vertices.foreach_set('co', [c for v in bm.data.vertices for c in (v.co.x * (1.8 if v.co.z < .5 else 1), v.co.y * (1.8 if v.co.z < .5 else 1), v.co.z)])
    cow = node('abductee', rt, (0, 0, .1))
    sculpt('cow_m', [E((0, 0, .12), 1, (.08, .14, .08)), E((0, -.15, .17), 1, (.05, .06, .05))], cow, mat('UF_Cow', 0xf6f2ec, 0, .7), .006, uv=.1)
    for k in range(4): stick(f'cow_leg{k}', ((k % 2 - .5) * .1, (k // 2 - .5) * .18, .08), ((k % 2 - .5) * .1, (k // 2 - .5) * .18, 0), .015, mat('UF_Cow', 0xf6f2ec, 0, .7), cow, 6)
    D = 3.0
    clip(sp, 'hover', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)
    clip(u, 'hover', 'location', [(i * .3, (0, 0, 1.6 + .05 * math.sin(i * .9))) for i in range(11)])
    clip(u, 'hover', 'rotation_euler', [(i * .3, (.04 * math.sin(i * .7), .04 * math.cos(i * .9), 0)) for i in range(11)])
    clip(cow, 'hover', 'location', [(0, (0, 0, .1)), (D, (0, 0, 1.2))])
    clip(cow, 'hover', 'rotation_euler', [(0, (0, 0, 0)), (D, (.6, .3, 2.0))])
    for k, l in enumerate(lights):
        clip(l, 'hover', 'scale', [(i * .1, (1.4,) * 3 if (i + k) % 6 < 2 else (.7,) * 3) for i in range(31)])

# ================================================================ 2. humanoid robot
def humanoid_robot(rt):
    wh = mat('RB_White', 0xf2f2f0, 0, .2, coat=.8)
    gr = mat('RB_Joint', 0x2a2a30, .6, .35)
    ac = mat('RB_Accent', 0x1a8ad8, 0, .3, coat=.6)
    r = node('robot', rt, (0, 0, 0))
    sculpt('torso', [E((0, 0, 1.05), 1, (.2, .14, .22)), E((0, 0, .8), 1, (.16, .11, .1))], r, wh, .006, uv=.2)
    rbox('chest_panel', (.16, .01, .1), (0, -.14, 1.08), M_blackgloss(), r, .02)
    core = node('core', r, (0, -.145, 1.08))
    cyl('core_m', .035, .01, (0, 0, 0), M_glow('RB_Core', 0x3ac8ff, 10), core, 32, rot=(math.pi / 2, 0, 0))
    cyl('pelvis', .13, .1, (0, 0, .62), gr, r, 32)
    hd = node('head', r, (0, 0, 1.32))
    cyl('neck', .04, .08, (0, 0, -.06), gr, hd, 16)
    sculpt('head_m', [E((0, 0, .12), 1, (.13, .12, .12))], hd, wh, .005, uv=.1)
    rbox('visor', (.2, .03, .08), (0, -.1, .13), M_blackgloss(), hd, .03)
    eyes = []
    for s in (-1, 1):
        e = node(f'eye{s}', hd, (s * .045, -.118, .13))
        sphere(f'eye_m{s}', .018, (0, 0, 0), M_glow('RB_Eye', 0x3ac8ff, 14), e, 12, 8, (1, .3, .7))
        eyes.append(e)
    for s in (-1, 1): cyl(f'ear{s}', .035, .03, (s * .13, 0, .12), ac, hd, 24, rot=(0, math.pi / 2, 0))
    arms = {}
    for s in (-1, 1):
        sh = node(f'shoulder{s}', r, (s * .24, 0, 1.18), (0, s * .1, 0))
        sphere(f'sh_ball{s}', .06, (0, 0, 0), gr, sh, 16, 10)
        sculpt(f'upper_arm{s}', [E((0, 0, -.14), 1, (.05, .05, .13))], sh, wh, .005, uv=.1)
        el = node(f'elbow{s}', sh, (0, 0, -.29))
        sphere(f'el_ball{s}', .045, (0, 0, 0), gr, el, 16, 10)
        sculpt(f'forearm{s}', [E((0, 0, -.13), 1, (.045, .045, .12))], el, wh, .005, uv=.1)
        hn = node(f'hand{s}', el, (0, 0, -.27))
        rbox(f'palm{s}', (.06, .03, .06), (0, 0, -.03), gr, hn, .01)
        for f in range(3): stick(f'finger{s}{f}', ((f - 1) * .018, 0, -.06), ((f - 1) * .02, -.005, -.1), .007, gr, hn, 6)
        arms[s] = (sh, el, hn)
    for s in (-1, 1):
        hp = node(f'hip{s}', r, (s * .08, 0, .58))
        sculpt(f'thigh{s}', [E((0, 0, -.13), 1, (.06, .06, .14))], hp, wh, .005, uv=.1)
        sphere(f'knee{s}', .045, (0, 0, -.28), gr, hp, 16, 10)
        sculpt(f'shin{s}', [E((0, 0, -.42), 1, (.05, .05, .13))], hp, wh, .005, uv=.1)
        rbox(f'foot{s}', (.1, .17, .05), (0, -.03, -.555), gr, hp, .02)
        rbox(f'stripe{s}', (.005, .1, .14), (s * .061, 0, -.13), ac, hp, .002)
    D = 2.4
    sh, el, hn = arms[1]
    clip(sh, 'wave', 'rotation_euler', [(0, (0, .1, 0)), (.4, (0, 2.6, 0)), (D - .4, (0, 2.6, 0)), (D, (0, .1, 0))])
    clip(el, 'wave', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, .5, 0))] + [(.6 + i * .2, (0, .5 if i % 2 else -.3, 0)) for i in range(7)] + [(D, (0, 0, 0))])
    clip(hd, 'wave', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, -.15, .3)), (1.8, (0, -.15, .3)), (D, (0, 0, 0))])
    for e in eyes: clip(e, 'wave', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (1.05, (1, 1, .1)), (1.12, (1, 1, 1)), (D, (1, 1, 1))])
    clip(core, 'wave', 'scale', [(i * .2, (1 + .2 * math.sin(i * 1.5),) * 3) for i in range(13)])

# ================================================================ 3. magic portal
def magic_portal(rt):
    stone = mat('MP_Stone', 0xffffff, 0, .8, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg', nstr=1.5)
    for k in range(13):
        a = math.pi * k / 12
        rbox(f'arch_stone{k}', (.3, .35, .22), (math.cos(a) * 1.05, 0, 1.1 + math.sin(a) * 1.05), stone, rt, .03, 3, (0, -a + math.pi / 2, 0))
    for s in (-1, 1): rbox(f'pillar{s}', (.32, .38, 1.1), (s * 1.05, 0, .55), stone, rt, .03)
    for k in range(6): sphere(f'rune{k}', .03, (math.cos(math.pi * (k + .5) / 6) * 1.05, -.18, 2.15 - 1.0 + math.sin(math.pi * (k + .5) / 6) * 1.05), M_glow('MP_Rune', 0x9a5aff, 12), rt, 10, 8, (1, .3, 1))
    sw = node('swirl', rt, (0, 0, 1.1), (math.pi / 2, 0, 0))
    for k in range(5):
        pts = [Vector((math.cos(t * .25 + k * 1.26) * (.05 + t * .0175), math.sin(t * .25 + k * 1.26) * (.05 + t * .0175), 0)) for t in range(50)]
        tube(f'arm{k}', pts, .03, M_glow(f'MP_Swirl{k % 2}', [0x8a3aff, 0x3ac8ff][k % 2], 8), sw, 6).scale = (1, 1, .2)
    cyl('disc', .92, .01, (0, 0, -.01), mat('MP_Void', 0x2a0a5a, 0, .3, emit=0x5a1aaa, emit_s=2, alpha=.8, double=True), sw, 64)
    sparks = []
    rnd = random.Random(4)
    for k in range(16):
        s = node(f'mote{k}', rt, (rnd.uniform(-.8, .8), -.2, rnd.uniform(.4, 1.8)))
        sphere(f'mote_m{k}', .015, (0, 0, 0), M_glow('MP_Mote', 0xd8b8ff, 15), s, 8, 6)
        sparks.append(s)
    D = 3.0
    clip(sw, 'swirl', 'rotation_euler', [(0, (math.pi / 2, 0, 0)), (D, (math.pi / 2, 0, -2 * math.pi))], linear=True)
    for k, s in enumerate(sparks):
        x, y, z = s.location
        clip(s, 'swirl', 'location', [(i * .3, (x * (1 - .08 * i), y - .02 * i, z + .03 * math.sin(i + k))) for i in range(11)])

# ================================================================ 4. time machine
def time_machine(rt):
    brass = M_brass(); cu = mat('TM_Copper', 0xc87a4a, 1, .3)
    lathe('platform', [(0, 0), (1.0, 0), (1.0, .12), (.95, .15), (0, .15)], (0, 0, 0), mat('TM_Base', 0x2a2a30, .7, .35, rtex='rough_metal.jpg'), rt, 64)
    for k in range(8):
        a = 2 * math.pi * k / 8; stick(f'rivet_post{k}', (math.cos(a) * .9, math.sin(a) * .9, .15), (math.cos(a) * .85, math.sin(a) * .85, 1.8), .025, brass, rt, 8)
    lathe('canopy', [(0, 1.8), (.92, 1.8), (.9, 1.85), (.5, 2.05), (0, 2.1)], (0, 0, 0), cu, rt, 64)
    rings = []
    for k, (r, ax) in enumerate(((.75, (0, 0, 0)), (.65, (math.pi / 2, 0, 0)), (.55, (0, math.pi / 2, 0)))):
        n = node(f'gyro{k}', rt, (0, 0, 1.0), ax)
        torus(f'gyro_m{k}', r, .025, (0, 0, 0), brass, n, 64, 10)
        for j in range(8): sphere(f'gyro_bulb{k}{j}', .02, (math.cos(j * .785) * r, math.sin(j * .785) * r, 0), M_glow('TM_Bulb', 0xffc86a, 8), n, 8, 6)
        rings.append(n)
    rbox('seat', (.4, .4, .08), (0, .2, .55), M_walnut(), rt, .02)
    rbox('seat_back', (.4, .06, .4), (0, .4, .78), mat('TM_Leather', 0x6a1a1a, 0, .4, ntex='leather_brown_nrm.jpg'), rt, .03)
    stick('seat_post', (0, .2, .15), (0, .2, .51), .04, brass, rt, 12)
    cons = node('console', rt, (0, -.35, .9), (.5, 0, 0))
    rbox('console_m', (.6, .25, .05), (0, 0, 0), M_walnut(), cons, .02)
    dials = []
    for k in range(3):
        cyl(f'dial_face{k}', .05, .01, (-.18 + k * .18, 0, .026), mat('TM_Dial', 0xf2ead8, 0, .4), cons, 32)
        torus(f'dial_rim{k}', .05, .006, (-.18 + k * .18, 0, .03), brass, cons, 32, 6)
        nd = node(f'needle{k}', cons, (-.18 + k * .18, 0, .033))
        rbox(f'needle_m{k}', (.003, .04, .002), (0, .018, 0), mat('TM_Red', 0xc81a1a, 0, .4), nd, .0008)
        dials.append(nd)
    rbox('date_display', (.3, .01, .06), (0, -.13, 0), M_blackgloss(), cons, .006)
    text_mesh('date_txt', '1988.10.24', .03, (0, -.137, -.012), M_glow('TM_Date', 0xff5a2a, 8), cons, .0005, (math.pi / 2, 0, 0))
    lv = node('lever', cons, (.25, .05, .03))
    stick('lever_m', (0, 0, 0), (0, 0, .15), .008, brass, lv, 8)
    sphere('lever_knob', .025, (0, 0, .16), mat('TM_Red', 0xc81a1a, 0, .3, coat=.6), lv, 12, 8)
    stick('console_post', (0, -.35, .15), (0, -.35, .88), .03, brass, rt, 10)
    D = 3.0
    for k, n in enumerate(rings):
        base = n.rotation_euler[:]
        axis = [2, 0, 1][k]
        keys = []
        for i in range(13):
            r = list(base); r[axis] += (2 * math.pi * (1 + k * .5)) * (i / 12) ** 2 * (1 if k % 2 == 0 else -1); keys.append((D * i / 12, tuple(r)))
        clip(n, 'travel', 'rotation_euler', keys)
    clip(lv, 'travel', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.6, (-.9, 0, 0)), (D, (-.9, 0, 0))])
    for k, nd in enumerate(dials):
        clip(nd, 'travel', 'rotation_euler', [(i * .25, (0, 0, -1.2 + .2 * i * (1 + k * .3) + .1 * math.sin(i * 3))) for i in range(13)])

# ================================================================ 5. wizard staff
def wizard_staff(rt):
    wood = mat('WS_Wood', 0xffffff, 0, .7, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=1.5)
    pts = [Vector((math.sin(t * .9) * .015, math.cos(t * 1.3) * .012, t * .18)) for t in range(10)]
    tube('shaft', pts, .022, wood, rt, 10)
    for k in range(5):
        a = k * 1.25
        tube(f'claw{k}', [pts[-1], pts[-1] + Vector((math.cos(a) * .06, math.sin(a) * .06, .08)), pts[-1] + Vector((math.cos(a) * .045, math.sin(a) * .045, .2))], .012, wood, rt, 6)
    for k in range(3): torus(f'wrap{k}', .025, .004, tuple(pts[3 + k] + Vector((0, 0, .02))), M_gold(), rt, 16, 4)
    orb = node('orb', rt, tuple(pts[-1] + Vector((0, 0, .13))))
    sphere('orb_glass', .07, (0, 0, 0), mat('WS_Orb', 0x8ad8ff, 0, .02, transm=.7, emit=0x3a8aff, emit_s=4), orb, 32, 16)
    sphere('orb_core', .035, (0, 0, 0), M_glow('WS_Core', 0xd8f2ff, 20), orb, 16, 10)
    for k in range(3): torus(f'orbit{k}', .1, .003, (0, 0, 0), M_glow('WS_Rune', 0x8ac8ff, 10), orb, 48, 4, (k * 1.0, k * .6, 0))
    lathe('stand', [(0, 0), (.18, 0), (.17, .04), (.04, .06), (0, .06)], (0, 0, -.06), mat('WS_StandStone', 0xffffff, 0, .8, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg'), rt, 32)
    D = 3.0
    p0 = orb.location.copy()
    clip(orb, 'glow', 'location', [(i * .25, (p0.x, p0.y, p0.z + .04 * math.sin(i * .8))) for i in range(13)])
    clip(orb, 'glow', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * math.pi))], linear=True)
    clip(orb, 'glow', 'scale', [(i * .25, (1 + .08 * math.sin(i * 1.7),) * 3) for i in range(13)])

# ================================================================ 6. sword in the stone
def sword_in_stone(rt):
    stone = mat('SI_Stone', 0xffffff, 0, .85, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg', nstr=2)
    for k in range(6): crumple(f'rock{k}', .25 - k * .025, (random.Random(k).uniform(-.15, .15), random.Random(k + 2).uniform(-.12, .12), .15 + k * .03), stone, rt, k, 3, .3)
    for k in range(10): crumple(f'pebble{k}', .04, (math.cos(k) * .45, math.sin(k) * .45, .02), stone, rt, k + 10, 2, .4)
    moss = mat('SI_Moss', 0x4a7a2a, 0, .9, ntex='grass_nrm.jpg', nstr=1.5)
    for k in range(6): sculpt(f'moss{k}', [E((math.cos(k * 1.1) * .22, math.sin(k * 1.1) * .18, .08), 1, (.08, .06, .02))], rt, moss, .008, uv=.1)
    sw = node('sword', rt, (0, 0, .25))
    steel = mat('SI_Steel', 0xd8dce2, 1, .12)
    rbox('blade', (.05, .012, .7), (0, 0, .1), steel, sw, .004)
    rbox('fuller', (.012, .013, .5), (0, 0, .15), mat('SI_Fuller', 0xa8acb2, 1, .2), sw, .002)
    rbox('guard', (.26, .04, .035), (0, 0, .47), M_gold(), sw, .01)
    for s in (-1, 1): sphere(f'guard_end{s}', .025, (s * .13, 0, .47), M_gold(), sw, 12, 8)
    cyl('grip', .018, .16, (0, 0, .49), mat('SI_Grip', 0x3a1a0a, 0, .6, ntex='leather_brown_nrm.jpg'), sw, 16)
    for k in range(6): torus(f'grip_wrap{k}', .019, .002, (0, 0, .5 + k * .025), M_gold(), sw, 16, 4)
    sphere('pommel', .03, (0, 0, .67), M_gold(), sw, 16, 10)
    sphere('gem', .015, (0, -.025, .47), mat('SI_Ruby', 0xd81a2a, 0, 0, transm=.8, ior=1.8, emit=0x8a0a1a, emit_s=1), sw, 12, 8)
    glow = node('glow', rt, (0, 0, .7)); glow.scale = (.001,) * 3
    sphere('glow_m', .5, (0, 0, 0), mat('SI_Glow', 0xfff2c8, 0, .9, alpha=.06, emit=0xfff2c8, emit_s=4), glow, 24, 12, (.5, .5, 1.2))
    D = 3.0
    clip(sw, 'draw', 'location', [(0, (0, 0, .25)), (.5, (0, 0, .25)), (.6, (0, 0, .26)), (.7, (0, 0, .25)), (2.2, (0, 0, .75)), (D, (0, 0, .8))])
    clip(glow, 'draw', 'scale', [(0, (.001,) * 3), (1.4, (.001,) * 3), (2.2, (1, 1, 1)), (D, (1.1, 1.1, 1.1))])

# ================================================================ 7. knight's shield & swords
def knight_shield(rt):
    rbox('plaque', (.9, .05, .9), (0, .05, .45), M_walnut(), rt, .03)
    pts = [(-.28, .62), (.28, .62), (.28, .25), (.18, .05), (0, -.05), (-.18, .05), (-.28, .25)]
    sh = extrude_shape('shield', [(x, z) for x, z in pts], .04, mat('SH_Blue', 0x1a3a8a, .2, .3, coat=.6), rt)
    sh.location = (0, -.01, .2); bevel(sh, .012, 3)
    rim = extrude_shape('shield_rim', [(x * 1.06, z * 1.04 - .01) for x, z in pts], .03, M_gold(), rt)
    rim.location = (0, .01, .2); bevel(rim, .01, 3)
    rbox('chevron_l', (.03, .01, .35), (-.1, -.035, .55), M_gold(), rt, .004, 2, (0, -.7, 0))
    rbox('chevron_r', (.03, .01, .35), (.1, -.035, .55), M_gold(), rt, .004, 2, (0, .7, 0))
    sculpt('lion_crest', [E((0, -.04, .4), 1, (.07, .02, .08)), E((0, -.04, .5), 1, (.045, .02, .045))], rt, M_gold(), .004, uv=.05)
    steel = mat('SH_Steel', 0xd0d4da, 1, .15)
    for s in (-1, 1):
        sw = node(f'sword{s}', rt, (0, .0, .45), (0, s * .8, 0))
        rbox(f'blade{s}', (.04, .008, .8), (0, 0, 0), steel, sw, .003)
        rbox(f'guard{s}', (.18, .03, .025), (0, 0, .41), M_gold(), sw, .008)
        cyl(f'grip{s}', .014, .13, (0, 0, .42), mat('SH_Grip', 0x3a1a0a, 0, .6), sw, 12)
        sphere(f'pommel{s}', .022, (0, 0, .56), M_gold(), sw, 12, 8)
    rbox('banner', (.6, .005, .1), (0, -.06, .1), mat('SH_Banner', 0xd8c89a, 0, .7, double=True), rt, .003)
    text_mesh('motto', 'KURO', .05, (0, -.064, .08), mat('SH_Ink', 0x3a1a0a, 0, .6), rt, .0006)

# ================================================================ 8. dragon egg
def dragon_egg(rt):
    nest_m = mat('DE_Twig', 0x5a3a20, 0, .85, ntex='wood_dark_nrm.jpg', nstr=1.5)
    rnd = random.Random(5)
    for k in range(40):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(.2, .3); h = rnd.uniform(.02, .12)
        tube(f'twig{k}', [Vector((math.cos(a) * r, math.sin(a) * r, h)), Vector((math.cos(a + .8) * (r + .03), math.sin(a + .8) * (r + .03), h + .02)), Vector((math.cos(a + 1.5) * r, math.sin(a + 1.5) * r, h - .01))], .008, nest_m, rt, 4)
    eg = node('egg', rt, (0, 0, .06))
    def _scales_mat():
        return mat('DE_Shell', 0x2a6a4a, .3, .3, coat=.8, ntex='stone_gray_nrm.jpg', nstr=1.2, emit=0x0a3a2a, emit_s=.3)
    lathe('shell', [(0, 0), (.08, .01), (.13, .08), (.14, .16), (.12, .25), (.07, .32), (0, .34)], (0, 0, 0), _scales_mat(), eg, 48)
    for k in range(30):
        a = k * 2.4; z = .04 + (k / 30) * .26
        r = .14 * math.sin(math.pi * min(1, z / .34)) ** .6
        sphere(f'scale{k}', .02, (math.cos(a) * r, math.sin(a) * r, z), mat('DE_Scale', 0x3a9a6a, .4, .25, coat=.8), eg, 10, 6, (1, .4, 1.3))
    cracks = node('cracks', eg, (0, 0, 0)); cracks.scale = (.001,) * 3
    for k in range(4):
        a = k * 1.6
        tube(f'crack{k}', [Vector((math.cos(a) * .14, math.sin(a) * .14, .17)), Vector((math.cos(a + .2) * .13, math.sin(a + .2) * .13, .22)), Vector((math.cos(a + .1) * .1, math.sin(a + .1) * .1, .28))], .004, M_glow('DE_Crack', 0xffa83a, 15), cracks, 4)
    glow = node('glow', rt, (0, 0, .2)); glow.scale = (.001,) * 3
    sphere('glow_m', .25, (0, 0, 0), mat('DE_Glow', 0xffa83a, 0, .9, alpha=.06, emit=0xffa83a, emit_s=3), glow, 20, 12)
    D = 3.0
    clip(eg, 'hatch', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (.9, (.12, 0, 0)), (1.0, (-.1, 0, 0)), (1.1, (0, 0, 0)), (1.8, (0, 0, 0)), (1.9, (0, .15, 0)), (2.0, (0, -.12, 0)), (2.1, (0, .08, 0)), (2.2, (0, 0, 0)), (D, (0, 0, 0))])
    clip(cracks, 'hatch', 'scale', [(0, (.001,) * 3), (.95, (.001,) * 3), (1.0, (1, 1, 1)), (D, (1, 1, 1))])
    clip(glow, 'hatch', 'scale', [(0, (.001,) * 3), (1.0, (.001,) * 3), (2.0, (1, 1, 1)), (D, (1.2,) * 3)])

# ================================================================ 9. little alien
def little_alien(rt):
    skin = mat('AL_Skin', 0x8ad86a, 0, .35, coat=.4)
    a = node('alien', rt, (0, 0, 0))
    sculpt('body', [E((0, 0, .22), 1, (.11, .09, .14)), E((0, 0, .1), 1, (.09, .08, .06))], a, skin, .004, uv=.1)
    hd = node('head', a, (0, 0, .42))
    sculpt('head_m', [E((0, 0, .08), 1, (.15, .13, .12)), E((0, -.06, -.01), 1, (.07, .06, .05))], hd, skin, .004, uv=.1)
    for s in (-1, 1):
        e = node(f'eye{s}', hd, (s * .07, -.105, .08), (0, 0, s * -.3))
        sphere(f'eye_m{s}', .045, (0, 0, 0), mat('AL_Eye', 0x0a0a0e, 0, .03, coat=1), e, 16, 10, (1, .5, 1.3))
        sphere(f'eye_hi{s}', .01, (.012, -.02, .025), mat('AL_Hi', 0xffffff, 0, .2, emit=0xffffff, emit_s=2), e, 8, 6)
    ants = []
    for s in (-1, 1):
        an = node(f'antenna{s}', hd, (s * .05, 0, .18), (0, s * .3, 0))
        stick(f'ant_m{s}', (0, 0, 0), (0, 0, .1), .005, skin, an, 6)
        sphere(f'ant_ball{s}', .018, (0, 0, .11), M_glow('AL_Glow', 0xff5ad8, 8), an, 12, 8)
        ants.append(an)
    arms = []
    for s in (-1, 1):
        ar = node(f'arm{s}', a, (s * .1, 0, .3), (0, s * .4, 0))
        sculpt(f'arm_m{s}', [E((0, 0, -.08), 1, (.025, .025, .09)), E((0, -.005, -.17), 1, (.03, .02, .025))], ar, skin, .003, uv=.05)
        arms.append(ar)
        sculpt(f'leg{s}', [E((s * .05, 0, .04), 1, (.03, .03, .06)), E((s * .05, -.02, .01), 1, (.035, .05, .015))], a, skin, .003, uv=.05)
    rbox('suit_belt', (.2, .17, .02), (0, 0, .14), mat('AL_Suit', 0xc8ccd8, 1, .2), a, .02)
    D = 2.0
    clip(arms[1], 'wave', 'rotation_euler', [(0, (0, .4, 0)), (.3, (0, 2.5, 0))] + [(.5 + i * .2, (0, 2.5 + (.3 if i % 2 else -.3), 0)) for i in range(6)] + [(D, (0, .4, 0))])
    for k, an in enumerate(ants):
        b = an.rotation_euler.y
        clip(an, 'wave', 'rotation_euler', [(i * .1, (.2 * math.sin(i * 1.7 + k), b, 0)) for i in range(21)])
    clip(a, 'wave', 'location', [(i * .1, (0, 0, .02 * abs(math.sin(i * .8)))) for i in range(21)])

# ================================================================ 10. cartoon bomb
def cartoon_bomb(rt):
    b = node('bomb', rt, (0, 0, .15))
    sphere('ball', .15, (0, 0, 0), mat('CB_Iron', 0x1a1a1e, .4, .3, coat=.6), b, 40, 20)
    sphere('shine', .03, (-.06, -.09, .08), mat('CB_Shine', 0xffffff, 0, .1, emit=0xffffff, emit_s=1), b, 12, 8, (1, .4, 1.4))
    cyl('cap', .045, .04, (0, 0, .14), mat('CB_Cap', 0x3a3a40, .8, .3), b, 24)
    fuse_pts = [Vector((0, 0, .18)), Vector((.02, .0, .24)), Vector((.06, .02, .27)), Vector((.1, .01, .26))]
    fz = node('fuse', b, (0, 0, 0))
    tube('fuse_m', fuse_pts, .007, mat('CB_Fuse', 0xc8a878, 0, .8), fz, 6)
    sp = node('spark', b, tuple(fuse_pts[-1]))
    sphere('spark_core', .015, (0, 0, 0), M_glow('CB_Spark', 0xffd83a, 30), sp, 10, 6)
    rnd = random.Random(3)
    for k in range(10):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.2, 1))).normalized()
        tube(f'spark_ray{k}', [Vector((0, 0, 0)), d * rnd.uniform(.03, .06)], .0015, M_glow('CB_Ray', 0xffa83a, 25), sp, 3)
    D = 2.0
    clip(fz, 'fuse', 'scale', [(0, (1, 1, 1)), (D, (.35, .35, .7))])
    clip(sp, 'fuse', 'location', [(0, tuple(fuse_pts[-1])), (D, (.02, 0, .2))])
    clip(sp, 'fuse', 'scale', [(i * .1, (1 + .3 * math.sin(i * 3.3),) * 3) for i in range(21)])
    clip(b, 'fuse', 'location', [(i * .1, (.006 * math.sin(i * 5.1) * (i / 20), .006 * math.cos(i * 4.3) * (i / 20), .15)) for i in range(21)])
    clip(b, 'fuse', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.8, (1.1, 1.1, 1.1)), (1.9, (1, 1, 1)), (D, (1.15, 1.15, 1.15))])

# ================================================================ 11. jetpack
def jetpack(rt):
    body = mat('JP_Red', 0xc81a1a, .3, .25, coat=.8)
    j = node('jetpack', rt, (0, 0, .1))
    for s in (-1, 1):
        lathe(f'tank{s}', [(0, 0), (.07, .02), (.08, .1), (.08, .45), (.06, .52), (0, .55)], (s * .1, 0, .1), body, j, 32)
        lathe(f'nozzle{s}', [(.04, 0), (.06, -.08), (.065, -.1), (.055, -.1), (.035, 0)], (s * .1, 0, .1), M_satin(), j, 32, close_top=False, close_bot=False)
        fl = node(f'flame{s}', j, (s * .1, 0, .0))
        lathe(f'flame_m{s}', [(0, 0), (.05, -.02), (.035, -.25), (0, -.45)], (0, 0, 0), mat('JP_Flame', 0xffa83a, 0, .9, alpha=.85, emit=0xffa83a, emit_s=12), fl, 24)
        lathe(f'flame_core{s}', [(0, 0), (.025, -.02), (.015, -.12), (0, -.2)], (0, 0, -.01), M_glow('JP_Core', 0xfff2c8, 25), fl, 16)
        for k in range(3): torus(f'band{s}{k}', .081, .006, (s * .1, 0, .2 + k * .14), M_satin(), j, 32, 4)
    rbox('backplate', (.32, .06, .45), (0, .08, .38), M_blackmatte(), j, .03)
    for s in (-1, 1): tube(f'strap{s}', [Vector((s * .1, .1, .6)), Vector((s * .1, .25, .7)), Vector((s * .1, .3, .3)), Vector((s * .1, .1, .2))], .012, M_blackmatte(), j, 6)
    rbox('gauge_box', (.1, .04, .08), (0, -.05, .55), M_blackgloss(), j, .01)
    cyl('gauge', .025, .005, (0, -.072, .56), M_glow('JP_Gauge', 0x3aff8a, 4), j, 24, rot=(math.pi / 2, 0, 0))
    text_mesh('logo', 'KURO', .035, (0, -.082, .35), M_gold(), j, .0005)
    D = 1.0
    for k in range(2):
        fl = [o for o in j.children if o.name == f'flame{(-1, 1)[k]}'][0]
        clip(fl, 'thrust', 'scale', [(i * .05, (1 + .1 * math.sin(i * 2.3 + k), 1 + .1 * math.cos(i * 2.9 + k), 1 + .25 * math.sin(i * 3.7 + k))) for i in range(21)])
    clip(j, 'thrust', 'location', [(i * .1, (0, 0, .1 + .03 * math.sin(i * 1.4))) for i in range(11)])

# ================================================================ 12. magic lamp
def magic_lamp(rt):
    g = M_gold()
    lp = node('lamp', rt, (0, 0, .0))
    lathe('foot', [(0, 0), (.06, 0), (.05, .02), (.03, .04), (0, .04)], (0, 0, 0), g, lp, 40)
    body = lathe('body', [(0, .04), (.06, .05), (.11, .09), (.12, .12), (.08, .16), (.05, .17), (0, .17)], (0, 0, 0), g, lp, 48)
    body.scale = (1, 1.3, 1)
    lathe('lid', [(0, 0), (.05, 0), (.03, .03), (.01, .06), (.015, .07), (0, .08)], (0, 0, .17), g, lp, 32)
    tube('spout', [Vector((0, -.12, .1)), Vector((0, -.2, .12)), Vector((0, -.26, .17)), Vector((0, -.29, .2))], .022, g, lp, 16)
    tube('spout_tip', [Vector((0, -.29, .2)), Vector((0, -.3, .21))], .01, g, lp, 10)
    tube('handle', [Vector((0, .13, .14)), Vector((0, .2, .17)), Vector((0, .22, .1)), Vector((0, .14, .07))], .01, g, lp, 8)
    for k in range(6): sphere(f'jewel{k}', .009, (math.cos(k * 1.05) * .1, math.sin(k * 1.05) * .13, .12), mat(f'ML_Jewel{k % 3}', [0xd81a3a, 0x1a6ad8, 0x2ad87a][k % 3], 0, 0, transm=.7, ior=1.7), lp, 10, 6)
    rbox('cushion', (.45, .4, .06), (0, -.05, -.03), mat('ML_Velvet', 0x6a1a5a, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, .03)
    for k in range(4): sphere(f'tassel{k}', .015, ((k % 2 - .5) * .45, -.05 + (k // 2 - .5) * .4, -.03), g, rt, 10, 6)
    smoke = []
    for k in range(14):
        s = node(f'smoke{k}', rt, (0, -.3, .22)); s.scale = (.001,) * 3
        sphere(f'smoke_m{k}', .04 + k * .006, (0, 0, 0), mat('ML_Smoke', 0xb88aff, 0, .9, alpha=.35, emit=0x8a5aff, emit_s=1.5), s, 12, 8)
        smoke.append(s)
    D = 3.0
    for k, s in enumerate(smoke):
        t0 = k * .12; f = k / 13
        end = (.12 * math.sin(f * 6), -.3 + .15 * f, .22 + .9 * f)
        clip(s, 'summon', 'location', [(0, (0, -.3, .22)), (t0, (0, -.3, .22)), (t0 + 1.2, end), (D, end)])
        clip(s, 'summon', 'scale', [(0, (.001,) * 3), (t0, (.001,) * 3), (t0 + .5, (1, 1, 1)), (D, (1.2, 1.2, 1.2))])
    clip(lp, 'summon', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, .1, 0)), (.3, (0, -.1, 0)), (.4, (0, .06, 0)), (.5, (0, 0, 0)), (D, (0, 0, 0))])

for _k in ('ufo', 'humanoid_robot', 'magic_portal', 'time_machine', 'wizard_staff', 'sword_in_stone', 'knight_shield', 'dragon_egg',
           'little_alien', 'cartoon_bomb', 'jetpack', 'magic_lamp'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('ufo', 'humanoid_robot', 'magic_portal', 'time_machine', 'wizard_staff', 'sword_in_stone',
                                            'knight_shield', 'dragon_egg', 'little_alien', 'cartoon_bomb', 'jetpack', 'magic_lamp')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
