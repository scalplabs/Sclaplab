"""Props HD batch 16 (HD animals 2, farm & wild): cow (walk, tail swish), pig (trot, snout sniff), sheep (woolly, walk), goat (horns, chew),
deer (antlers, walk), fox (bushy tail, trot), brown bear (lumbering walk), lion (mane, walk), elephant (trunk swing, ear flap),
panda (sits & munches bamboo), hen with chicks (peck), duck with ducklings (waddle).  run: python3 a_props_hd16.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_props_hd1 import node, stick, rbox, _grounded, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd2 import sculpt, E
from a_props_hd15 import quad, walk, eye, fur, bird, blink, M_nose

def horn(name, parent, base, s, curl, m, r=.02, n=8):
    pts = []
    for i in range(n):
        t = i / (n - 1)
        pts.append(Vector((base[0] + s * (.02 + curl[0] * t), base[1] + curl[1] * t, base[2] + curl[2] * math.sin(t * math.pi * .6))))
    for i in range(n - 1):
        tube(f'{name}{i}', [pts[i], pts[i + 1]], r * (1 - .7 * i / n), m, parent, 8)

# ================================================================ 1. cow
def hd_cow(rt):
    from a_props_hd3 import _tex
    def _holstein(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(246, 244, 238)); rnd = random.Random(4)
        for k in range(9):
            cx, cy, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(50, 120)
            d.polygon([(cx + r * (1 + .3 * math.sin(a * 3 + k)) * math.cos(a), cy + r * (1 + .3 * math.cos(a * 2 + k)) * math.sin(a)) for a in [i * .3 for i in range(21)]], fill=(28, 26, 26))
    m = mat('AN_Holstein', 0xffffff, 0, .6, tex=_tex('hd_holstein.jpg', (512, 512), _holstein), ntex='carpet_gray_nrm.jpg', nstr=.6)
    pink = mat('AN_CowPink', 0xf2b8b0, 0, .5)
    R = quad(rt, dict(L=1.25, H=.75, W=.3, tr=.34, m=m, nl=.25, neck_tilt=1.1, head_pitch=.9, hr=.17, snout=.14, muzzle_m=pink, ear='floppy', lw=.06, tail='horse', mane_m=mat('AN_Tuft', 0x1a1a1a, 0, .7), hoof=M_blackgloss(), res=.012, hres=.008))
    for e in R['ears']: e.rotation_euler = (0, 0, 0); e.scale = (1.2, .5, .7)
    for s in (-1, 1): horn(f'cow_horn{s}', R['head'], (s * .1, .05, .14), s, (.1 * s * 0 + .06, -.02, .06), mat('AN_Horn', 0xe8dcc0, 0, .4), .02, 5)
    cyl('bell_strap', .1, .03, (0, -.02, .06), mat('AN_Strap', 0x5a2a14, 0, .6), R['neck'], 24, rot=(.2, 0, 0))
    lathe('cowbell', [(0, 0), (.035, 0), (.025, .07), (0, .075)], (0, -.12, -.06), M_satin(), R['neck'], 16).rotation_euler = (math.pi, 0, 0)
    sculpt('udder', [E((0, .25, -.32), 1, (.12, .12, .08))], R['body'], pink, .01, uv=.1)
    D = 2.0
    walk(R, D, 1, .3, .015)
    clip(R['tail'], 'walk', 'rotation_euler', [(D * i / 12, (0, .4 * math.sin(i * 1.3), 0)) for i in range(13)])

# ================================================================ 2. pig
def hd_pig(rt):
    m = mat('AN_Pig', 0xf2b0b0, 0, .5, coat=.2, ntex='leather_brown_nrm.jpg', nstr=.2)
    R = quad(rt, dict(L=.7, H=.3, W=.2, tr=.22, m=m, nl=.06, neck_tilt=1.2, head_pitch=1.1, hr=.13, snout=.04, ear='floppy', lw=.04, tail='curl', ts=.6, hoof=mat('AN_Trotter', 0x8a5a4a, 0, .4), res=.007, hres=.005))
    for e in R['ears']: e.scale = (1.3, .7, .9); e.rotation_euler = (-.6, 0, 0)
    sn = node('snout', R['head'], (0, -.17, -.04))
    cyl('snout_disc', .05, .04, (0, 0, 0), mat('AN_PigSnout', 0xf29aa0, 0, .45), sn, 24, rot=(math.pi / 2, 0, 0))
    for s in (-1, 1): sphere(f'nostril{s}', .011, (s * .018, -.041, 0), mat('AN_Nostril', 0x5a2a2a, 0, .5), sn, 8, 6, (1, .3, 1.4))
    for k in range(6): sculpt(f'mud{k}', [E((random.Random(k).uniform(-.4, .4), random.Random(k + 2).uniform(-.4, .4), .0), 1, (.12, .1, .01))], rt, mat('AN_Mud', 0x3a2a1a, 0, .35, coat=.3, ntex='sand_nrm.jpg', nstr=1.5), .008, uv=.2)
    D = .8
    walk(R, D, 1, .45, .015)
    clip(sn, 'walk', 'location', [(i * .1, (0, -.17, -.04 + .005 * math.sin(i * 3))) for i in range(9)])

# ================================================================ 3. sheep
def hd_sheep(rt):
    wool = mat('AN_Wool', 0xf2ece0, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=2.5)
    face = mat('AN_SheepFace', 0x2a2420, 0, .6)
    R = quad(rt, dict(L=.7, H=.42, W=.2, tr=.22, m=face, nl=.12, neck_tilt=.9, head_pitch=.9, hr=.1, snout=.07, ear='floppy', lw=.025, tail='stub', res=.007, hres=.005))
    for e in R['ears']: e.rotation_euler = (0, 0, 0); e.scale = (1, .5, .5); e.location.z -= .02
    rnd = random.Random(3)
    puffs = []
    for k in range(70):
        a = rnd.uniform(0, 2 * math.pi); y = rnd.uniform(-.38, .4)
        r = .2 * math.sqrt(max(.2, 1 - (y / .45) ** 2))
        puffs.append(E((math.cos(a) * r * 1.0, y, math.sin(a) * r * 1.05 + .02), 1, (.07, .07, .07)))
    sculpt('fleece', puffs, R['body'], wool, .01, uv=.15)
    for o in R['body'].children + R['neck'].children:
        if o.type == 'MESH' and o.name in ('torso_m', 'neck_m'): o.data.materials.clear(); o.data.materials.append(wool)
    sculpt('topknot', [E((0, .02, .09), 1, (.08, .07, .05))], R['head'], wool, .006, uv=.1)
    D = 1.6
    walk(R, D, 1, .3, .01)

# ================================================================ 4. goat
def hd_goat(rt):
    m = fur('Goat', 0xd8ccb8, 1.6)
    R = quad(rt, dict(L=.7, H=.5, W=.15, tr=.17, m=m, nl=.22, neck_tilt=.5, head_pitch=.7, hr=.09, snout=.08, ear='prick', ear_splay=1.2, lw=.025, tail='stub', hoof=M_blackgloss(), res=.007, hres=.004, iris=0xd8a83a))
    for e in R['ears']: e.scale = (.8, 1, 1.3)
    for s in (-1, 1): horn(f'goat_horn{s}', R['head'], (s * .04, .04, .08), s, (.03, .12, .08), mat('AN_GoatHorn', 0x6a5a4a, 0, .5, ntex='stone_gray_nrm.jpg'), .016, 7)
    beard = node('beard', R['head'], (0, -.12, -.09))
    for k in range(8): tube(f'beard{k}', [Vector(((k - 4) * .004, 0, 0)), Vector(((k - 4) * .003, .0, -.05)), Vector(((k - 4) * .002, .01, -.09))], .004, m, beard, 4)
    D = 1.2
    walk(R, D, 1, .25, .008)
    clip(beard, 'walk', 'rotation_euler', [(i * .1, (.15 * math.sin(i * 2.2), 0, 0)) for i in range(13)])

# ================================================================ 5. deer
def hd_deer(rt):
    m = fur('Deer', 0xb8783a, 1.2); w = fur('DeerWhite', 0xf2ece0)
    R = quad(rt, dict(L=.9, H=.75, W=.15, tr=.2, m=m, m2=w, chest=True, nl=.35, neck_tilt=.4, head_pitch=.5, hr=.1, snout=.11, ear='prick', ear_splay=.9, lw=.025, tail='puff', hoof=M_blackgloss(), res=.008, hres=.005))
    for e in R['ears']: e.scale = (1.2, 1, 1.4)
    ant = mat('AN_Antler', 0xc8b89a, 0, .6, ntex='stone_gray_nrm.jpg', nstr=.8)
    for s in (-1, 1):
        main = [Vector((s * .04, .02, .08)), Vector((s * .1, .05, .2)), Vector((s * .14, .02, .32)), Vector((s * .12, -.03, .42))]
        tube(f'antler{s}', main, .012, ant, R['head'], 8)
        for k, (i, d) in enumerate(((1, (.02, -.08, .06)), (2, (-.04, -.06, .08)), (2, (.05, .04, .1)))):
            p = main[i]; tube(f'tine{s}{k}', [p, p + Vector((s * d[0], d[1], d[2]))], .007, ant, R['head'], 6)
    for k in range(10):
        sphere(f'spot{k}', .015, (((k % 2) * 2 - 1) * .155, -.25 + k * .05, .06 + (k % 3) * .03), w, R['body'], 8, 6, (.3, 1, 1))
    D = 1.6
    walk(R, D, 1, .35, .01)
    clip(R['ears'][0], 'walk', 'rotation_euler', [(0, R['ears'][0].rotation_euler[:]), (.8, (0, -1.3, .4)), (1.0, R['ears'][0].rotation_euler[:]), (D, R['ears'][0].rotation_euler[:])])

# ================================================================ 6. fox
def hd_fox(rt):
    m = fur('Fox', 0xd8641a, 1.6); w = fur('FoxWhite', 0xf6f0e6, 1.6); blk = fur('FoxBlack', 0x2a1a14, 1.2)
    R = quad(rt, dict(L=.55, H=.3, W=.09, tr=.1, m=m, m2=w, chest=True, nl=.1, neck_tilt=.6, hr=.08, snout=.1, muzzle_m=w, ear='prick', ear_splay=.2, lw=.02, tail='stub', socks=blk, res=.005, hres=.0035, iris=0xe8a81a))
    for e in R['ears']: e.scale = (1.1, 1, 1.5)
    tl = R['tail']
    sculpt('brush', [E((0, .12, -.04), 1, (.07, .16, .07)), E((0, .26, -.07), 1, (.06, .08, .06))], tl, m, .005, uv=.1)
    sculpt('brush_tip', [E((0, .32, -.08), 1, (.045, .05, .045))], tl, w, .005, uv=.1)
    D = .9
    walk(R, D, 1, .5, .012)
    clip(tl, 'walk', 'rotation_euler', [(D * i / 12, (-.1, 0, .25 * math.sin(2 * math.pi * i / 12))) for i in range(13)])

# ================================================================ 7. brown bear
def hd_bear(rt):
    m = fur('Bear', 0x5a3a20, 2.0); mz = fur('BearMuzzle', 0xb8885a, 1.5)
    R = quad(rt, dict(L=1.1, H=.55, W=.3, tr=.32, m=m, nl=.12, neck_tilt=1.1, head_pitch=1.0, hr=.17, snout=.09, muzzle_m=mz, ear='prick', ear_splay=.3, lw=.08, tail='stub', res=.012, hres=.008))
    for e in R['ears']: e.scale = (1.3, 1.3, .6)
    sculpt('hump', [E((0, -.3, .25), 1, (.25, .25, .12))], R['body'], m, .012, uv=.2)
    for lg, fy, sx in R['legs']:
        for k in range(4): cyl(f'claw{fy}{sx}{k}', .008, .04, ((k - 1.5) * .025, -.09, -.53), mat('AN_Claw', 0x2a2420, 0, .4), lg, 8, r2=.002, rot=(math.pi / 2 + .3, 0, 0))
    D = 2.0
    walk(R, D, 1, .3, .025)
    clip(R['root'], 'walk', 'rotation_euler', [(D * i / 12, (0, 0, .05 * math.sin(2 * math.pi * i / 12))) for i in range(13)])

# ================================================================ 8. lion
def hd_lion(rt):
    m = fur('Lion', 0xd8a85a, 1.4); mn = fur('Mane', 0x8a4a1a, 2.5); w = fur('LionMuzzle', 0xf2e0c0)
    R = quad(rt, dict(L=1.1, H=.6, W=.22, tr=.24, m=m, nl=.15, neck_tilt=.8, head_pitch=.6, hr=.15, snout=.08, muzzle_m=w, ear='prick', ear_splay=.6, lw=.055, tail='long', tail_tip_m=mn, res=.01, hres=.006, iris=0xd8a83a))
    for e in R['ears']: e.scale = (1.4, 1.4, .7)
    rnd = random.Random(8)
    mane = []
    for k in range(40):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(.16, .22)
        mane.append(E((math.cos(a) * r, .05 + rnd.uniform(-.03, .06), math.sin(a) * r * .95), 1, (.07, .1, .07)))
    sculpt('mane', mane, R['head'], mn, .01, uv=.15)
    sculpt('mane_chest', [E((0, -.4, -.05), 1, (.18, .14, .2))], R['body'], mn, .012, uv=.2)
    sculpt('tail_tuft', [E((0, .04, 0), 1, (.035, .045, .035))], R['tsegs'][-1], mn, .004, uv=.05)
    D = 1.6
    walk(R, D, 1, .35, .012)

# ================================================================ 9. elephant
def hd_elephant(rt):
    m = mat('AN_Elephant', 0x8a8a8e, 0, .75, ntex='leather_black_nrm.jpg', nstr=2.0)
    R = quad(rt, dict(L=2.2, H=1.4, W=.65, tr=.75, m=m, nl=.25, neck_tilt=.9, head_pitch=.9, hr=.45, snout=.01, ear='floppy', lw=.17, tail='stub', res=.03, hres=.02))
    for e in R['ears']: e.scale = (.3, 1, 1)
    ears = []
    for s in (-1, 1):
        en = node(f'big_ear{s}', R['head'], (s * .38, .1, .1))
        sculpt(f'big_ear_m{s}', [E((s * .05, .3, -.15), 1, (.05, .45, .5), (0, 0, 0))], en, m, .02, uv=.3)
        ears.append(en)
        tube(f'tusk{s}', [Vector((s * .15, -.35, -.3)), Vector((s * .18, -.55, -.45)), Vector((s * .15, -.75, -.35))], .045, mat('AN_Ivory', 0xf2ecd8, 0, .3, coat=.5), R['head'], 10)
    tr_root = node('trunk', R['head'], (0, -.5, -.05), (-1.2, 0, 0))
    segs = []
    par = tr_root
    for k in range(8):
        s = node(f'trunk{k}', par, (0, 0, 0) if k == 0 else (0, 0, -.14), (.1, 0, 0))
        sculpt(f'trunk_m{k}', [E((0, 0, -.07), 1, (.14 - k * .011, .14 - k * .011, .12))], s, m, .012, uv=.1)
        segs.append(s); par = s
    for lg, fy, sx in R['legs']:
        for k in range(3): sphere(f'toenail{fy}{sx}{k}', .04, ((k - 1) * .07, -.17, -1.22), mat('AN_Nail', 0xd8ccb8, 0, .5), lg, 10, 6, (1, .6, .8))
    D = 2.4
    walk(R, D, 1, .22, .02)
    for k, s in enumerate(segs):
        clip(s, 'walk', 'rotation_euler', [(D * i / 12, (.1 + .12 * math.sin(2 * math.pi * i / 12 - k * .4), .06 * math.sin(2 * math.pi * i / 12 * 2 - k * .3), 0)) for i in range(13)])
    for k, e in enumerate(ears):
        sg = -1 if k == 0 else 1
        clip(e, 'walk', 'rotation_euler', [(D * i / 12, (0, 0, sg * .35 * (.5 + .5 * math.sin(2 * math.pi * i / 12 * 2)))) for i in range(13)])

# ================================================================ 10. panda
def hd_panda(rt):
    wh = fur('PandaW', 0xf6f4ee, 1.8); bk = fur('PandaB', 0x1a1a1c, 1.8)
    p = node('panda', rt, (0, 0, 0))
    sculpt('p_body', [E((0, 0, .3), 1, (.3, .26, .32)), E((0, -.02, .55), 1, (.24, .2, .14))], p, wh, .01, uv=.2)
    sculpt('p_shoulders', [E((0, .0, .55), 1, (.29, .22, .1))], p, bk, .01, uv=.2)
    hd = node('p_head', p, (0, -.05, .78))
    sculpt('p_head_m', [E((0, 0, 0), 1, (.2, .18, .17)), E((0, -.15, -.05), 1, (.09, .07, .06))], hd, wh, .006, uv=.1)
    for s in (-1, 1):
        sculpt(f'p_patch{s}', [E((s * .075, -.15, .03), 1, (.05, .03, .065), (0, s * .4, 0))], hd, bk, .004, uv=.05)
        eye(f'p_eye{s}', hd, (s * .075, -.175, .035), .016)
        sculpt(f'p_ear{s}', [E((s * .15, .0, .15), 1, (.06, .04, .055))], hd, bk, .005, uv=.05)
    sphere('p_nose', .025, (0, -.22, -.02), M_nose(), hd, 12, 8, (1.3, .8, .8))
    for s in (-1, 1):
        sculpt(f'p_leg{s}', [E((s * .15, -.25, .09), 1, (.1, .17, .09))], p, bk, .008, uv=.1)
        sphere(f'p_pad{s}', .05, (s * .15, -.41, .1), mat('AN_Pad', 0x3a3438, 0, .6), p, 12, 8, (1, .3, 1))
    arms = []
    for s in (-1, 1):
        a = node(f'p_arm{s}', p, (s * .25, -.05, .52), (.9, 0, s * -.3))
        sculpt(f'p_arm_m{s}', [E((0, 0, -.15), 1, (.08, .08, .18))], a, bk, .007, uv=.1)
        arms.append(a)
    bam = node('bamboo', arms[1], (0, -.03, -.3), (-.9, 0, 0))
    for k in range(4): cyl(f'bam_seg{k}', .02, .14, (0, 0, -.25 + k * .142), mat('AN_Bamboo', 0x7ab83a, 0, .4, coat=.3), bam, 12)
    for k in range(3): torus(f'bam_node{k}', .021, .004, (0, 0, -.11 + k * .142), mat('AN_BambooN', 0x5a9a2a, 0, .5), bam, 12, 4)
    for k in range(3): sculpt(f'leaf{k}', [E((.04 + k * .02, 0, .3 + k * .02), 1, (.06, .01, .02), (0, .5 - k * .3, 0))], bam, mat('AN_BambooLeaf', 0x4a9a3a, 0, .5), .003, uv=.05)
    for k in range(6): cyl(f'pile{k}', .02, .5, (-.4 + k * .03, -.2 + (k % 2) * .05, .02), mat('AN_Bamboo', 0x7ab83a, 0, .4), rt, 12, rot=(math.pi / 2, 0, .3 * k))
    D = 2.0
    clip(arms[1], 'munch', 'rotation_euler', [(0, (.9, 0, .3)), (.5, (1.6, 0, .5)), (.9, (1.6, 0, .5)), (1.3, (.9, 0, .3)), (D, (.9, 0, .3))])
    clip(hd, 'munch', 'rotation_euler', [(i * .1, (.05 * math.sin(i * 2.5), 0, .05 * math.sin(i * .7))) for i in range(21)])

# ================================================================ 11. hen & chicks
def hd_hen(rt):
    B = bird(rt, 'hen', dict(H=.13, s=.3, m=mat('HN_Brown', 0xa85a2a, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=1.5), wing_m=mat('HN_Wing', 0x8a4a1a, 0, .7, ntex='carpet_gray_nrm.jpg'), tail_m=mat('HN_Tail', 0x3a2a1a, 0, .6), beak_m=mat('HN_Beak', 0xf2c23a, 0, .4), beak_l=.3, leg_m=mat('HN_Leg', 0xf2c23a, 0, .5), iris=0xf28a1a, res=.006))
    B['tail'].rotation_euler = (-.9, 0, 0); B['tail'].scale = (1, 1.3, 1.2)
    red = mat('HN_Comb', 0xd81a1a, 0, .4, coat=.3)
    for k in range(4): sphere(f'comb{k}', .025, (0, -.01 + k * .025, .1 + .01 * math.sin(k * 1.5)), red, B['head'], 10, 8, (.5, 1, 1.2))
    sculpt('wattle', [E((0, -.07, -.06), 1, (.015, .015, .03))], B['head'], red, .003, uv=.05)
    chicks = []
    for k in range(4):
        c = bird(rt, f'chick{k}', dict(loc=(-.25 + k * .17, -.35 - (k % 2) * .1, 0), rot=(0, 0, random.Random(k).uniform(-.8, .8)), H=.03, s=.08, m=mat('HN_Chick', 0xf2d83a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), beak_m=mat('HN_Beak', 0xf28a1a, 0, .4), beak_l=.25, leg_m=mat('HN_Leg', 0xf28a1a, 0, .5), res=.003))
        chicks.append(c)
    for k in range(20): sphere(f'grain{k}', .005, (random.Random(k).uniform(-.4, .4), random.Random(k + 5).uniform(-.5, -.1), .003), mat('HN_Grain', 0xe8c870, 0, .7), rt, 6, 4, (1, .6, .5))
    D = 1.6
    clip(B['body'], 'peck', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.4, (.8, 0, 0)), (.55, (0, 0, 0)), (.9, (0, 0, 0)), (1.0, (.8, 0, 0)), (1.15, (0, 0, 0)), (D, (0, 0, 0))])
    for k, c in enumerate(chicks):
        t0 = k * .3
        clip(c['body'], 'peck', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .1, (.7, 0, 0)), (t0 + .2, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 12. duck & ducklings
def hd_duck(rt):
    def duckling(name, loc, s, m, bk):
        return bird(rt, name, dict(loc=loc, H=s * .3, s=s, m=m, beak_m=bk, beak_l=.4, leg_m=mat('DK_Leg', 0xf28a1a, 0, .5), res=.003 if s < .1 else .006))
    mom = duckling('duck', (0, 0, 0), .32, mat('DK_White', 0xf6f4ee, 0, .7, ntex='carpet_gray_nrm.jpg', nstr=1.2), mat('DK_Bill', 0xf2a81a, 0, .4))
    for c in mom['head'].children:
        if c.name.endswith('_beak_u'): c.scale = (1.6, 1, .5)
    kids = [duckling(f'duckling{k}', (0, .35 + k * .17, 0), .1, mat('DK_Yellow', 0xf2d83a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), mat('DK_Bill', 0xf2a81a, 0, .4)) for k in range(4)]
    D = 1.2
    allb = [mom] + kids
    for k, b in enumerate(allb):
        r = b['root']; x0, y0 = r.location.x, r.location.y
        clip(r, 'waddle', 'rotation_euler', [(D * i / 8, (0, .12 * math.sin(2 * math.pi * i / 8 + k), 0)) for i in range(9)])
        clip(r, 'waddle', 'location', [(D * i / 8, (x0, y0 - .25 * i / 8, 0)) for i in range(9)])
        for j, lg in enumerate(b['legs']):
            clip(lg, 'waddle', 'rotation_euler', [(D * i / 8, (.5 * math.sin(2 * math.pi * i / 8 + j * math.pi + k), 0, 0)) for i in range(9)])

for _k in ('hd_cow', 'hd_pig', 'hd_sheep', 'hd_goat', 'hd_deer', 'hd_fox', 'hd_bear', 'hd_lion', 'hd_elephant', 'hd_panda', 'hd_hen', 'hd_duck'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('hd_cow', 'hd_pig', 'hd_sheep', 'hd_goat', 'hd_deer', 'hd_fox', 'hd_bear', 'hd_lion', 'hd_elephant', 'hd_panda', 'hd_hen', 'hd_duck')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
