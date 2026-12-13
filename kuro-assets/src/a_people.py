"""Batch 12: more people (same 17-bone skeleton and clips as batch 6) + low-poly background crowds.
run: python3 a_people.py [name ...]
Rigged people: every clip from ka_person_man (idle, walk, run, wave, raise_hand, point, nod, cheer, slump, stand_phone, sit, sit_phone) works.
Crowds: static low-poly people (no skeleton) for far background; each person has a small 'sway' clip (object level), so one mixer plays them all.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from rig import armature, Skin
from a_characters import human_bones, human_mesh, human_clips, M, SKIN
from mathutils import Vector

TEAL, MAG = 0x15aba4, 0xdb078f
EYES = lambda: M('Eyes', 0x111111, .2)

def person(rt, mats, style, s=1.0, extras=None, extra_mats=None):
    """extras(sk, P) adds skinned parts; their material indices count from len(mats)"""
    arm = armature('rig', rt, human_bones(s))
    human_mesh(arm, s, mats, style)
    if extras:
        sk = Skin()
        def P(x, y, z): return (x * s, y * s, z * s)
        extras(sk, P, s)
        sk.done('extras', extra_mats, arm)
    human_clips(arm)
    return arm

def coat(sk, P, s, mi, length=.55, flare=.27):
    sk.lathe([(.17, 0), (.19, -.12), (.23, -length * .6), (flare, -length)], P(0, 0, 1.0), 'hips', mi, n=28, scale=(1.08 * s, .82 * s))

# ------------------------------------------------------------ rigged variants
def student(rt):
    def ex(sk, P, s):
        sk.box(P(0, .17, 1.22), (.3 * s, .14 * s, .38 * s), 'chest', 0)                     # backpack
        for sx in (-1, 1): sk.capsule(P(.1 * sx, -.02, 1.45), P(.11 * sx, .12, 1.36), .012 * s, .012 * s, 'chest', 1, seg=6, ring=4)
        sk.lathe([(.06, .0), (.125, -.03), (.13, -.12), (.0, -.13)], P(0, .03, 1.62), 'head', 0, n=20, scale=(1.0 * s, 1.0 * s))   # hood
    person(rt, [SKIN(0xe6b896), M('HoodieGray', 0x7d8590, .85), M('Jeans', 0x4f5f78, .8), M('Sneakers', 0xf0f0ee, .5), M('Hair', 0x1d1612, .7), EYES()],
           {}, .97, ex, [M('Backpack', 0x2e5a87, .6), M('Strap', 0x1c1c1e, .6)])

def schoolgirl(rt):
    def ex(sk, P, s):
        sk.lathe([(.16, 0), (.2, -.12), (.24, -.3)], P(0, 0, .98), 'hips', 0, n=24, scale=(1.1 * s, .85 * s))    # pleated skirt
        sk.box(P(0, -.13, 1.36), (.08 * s, .01 * s, .05 * s), 'chest', 1)                     # ribbon
        for sx in (-1, 1): sk.capsule(P(.09 * sx, 0, .42), P(.09 * sx, .01, .12), .044 * s, .042 * s, f'shin.{"L" if sx > 0 else "R"}', 2)  # socks
    person(rt, [SKIN(0xf0c8a8), M('BlazerNavy', 0x26304a, .7), M('SkinLegs', 0xf0c8a8, .55), M('Loafers', 0x2a1d16, .35), M('Hair', 0x1a120c, .7), EYES()],
           {'hair': 'long'}, .93, ex, [M('SkirtPlaid', 0x5a6077, .8), M('Ribbon', 0xc8323c, .5), M('SocksWhite', 0xf3f3f0, .8)])

def businesswoman(rt):
    def ex(sk, P, s):
        sk.lathe([(.16, 0), (.18, -.15), (.185, -.42)], P(0, 0, .98), 'hips', 0, n=24, scale=(1.1 * s, .85 * s))      # pencil skirt
        sk.box(P(-.06, -.125, 1.36), (.05 * s, .008 * s, .2 * s), 'chest', 1); sk.box(P(.06, -.125, 1.36), (.05 * s, .008 * s, .2 * s), 'chest', 1)  # lapels
    person(rt, [SKIN(0xe8bd9c), M('BlazerCharcoal', 0x34373d, .6), M('Stockings', 0x3a3230, .5), M('Heels', 0x111113, .3), M('Hair', 0x2c1c14, .6), EYES()],
           {'hair': 'bun'}, .96, ex, [M('SkirtCharcoal', 0x2e3136, .65), M('Lapel', 0x26292e, .5)])

def elder(rt):
    def ex(sk, P, s):
        for sx in (-1, 1): sk.box(P(.05 * sx, -.13, 1.3), (.03 * s, .012 * s, .28 * s), 'chest', 0)   # cardigan edges
        sk.capsule(P(-.035, -.105, 1.69), P(.035, -.105, 1.69), .02 * s, .02 * s, 'head', 1, seg=8, ring=6)   # glasses bar
    arm = person(rt, [SKIN(0xdcb092), M('Cardigan', 0x7a5a48, .9), M('Slacks', 0x6a6458, .8), M('Shoes', 0x3a2a20, .5), M('HairWhite', 0xd8d6d2, .8), EYES()],
                 {}, .95, ex, [M('CardiganEdge', 0x5f4536, .9), M('Glasses', 0x2a2a2a, .3, .6)])

def jogger(rt):
    def ex(sk, P, s):
        sk.capsule(P(-.1, -.05, 1.75), P(.1, -.05, 1.75), .02 * s, .02 * s, 'head', 0, seg=8, ring=6)   # headband
    person(rt, [SKIN(0xc98f6c), M('Tank', MAG, .6), M('Shorts', 0x1e2026, .7), M('Runners', 0xf2f2f2, .4), M('Hair', 0x15100c, .7), EYES()],
           {'short_sleeve': True, 'bare_legs': True}, 1.0, ex, [M('Headband', 0xffffff, .6)])

def winter_coat(rt):
    def ex(sk, P, s):
        coat(sk, P, s, 0, .6, .26)
        sk.capsule(P(-.09, -.02, 1.47), P(.09, -.02, 1.47), .05 * s, .05 * s, 'chest', 1)        # scarf
        sk.capsule(P(.05, -.09, 1.46), P(.07, -.12, 1.25), .03 * s, .025 * s, 'chest', 1)
        sk.lathe([(.0, .1), (.1, .07), (.118, .0), (.12, -.04)], P(0, .0, 1.72), 'head', 2, n=20, scale=(1.0 * s, 1.0 * s))   # beanie
    person(rt, [SKIN(0xe4b593), M('CoatCamel', 0xa47b52, .85), M('PantsBlack', 0x1d1e22, .8), M('Boots', 0x2a1e17, .5), M('Hair', 0x2a211c, .7), EYES()],
           {}, 1.0, ex, [M('CoatCamel', 0xa47b52, .85), M('ScarfRed', 0xa8323a, .9), M('Beanie', 0x2b3a4c, .9)])

def chef(rt):
    def ex(sk, P, s):
        sk.lathe([(.1, 0), (.11, .08), (.15, .16), (.14, .22), (0, .24)], P(0, .0, 1.75), 'head', 0, n=24)   # toque
        sk.lathe([(.17, 0), (.19, -.1), (.21, -.45)], P(0, -.01, 1.15), 'spine', 1, n=24, scale=(1.05 * s, .85 * s))  # apron
    person(rt, [SKIN(0xe3b190), M('ChefWhite', 0xf6f6f4, .7), M('ChefPants', 0x2b2d33, .8), M('Clogs', 0x1b1b1d, .5), M('Hair', 0x1d1612, .7), EYES()],
           {}, 1.0, ex, [M('ChefWhite', 0xf6f6f4, .7), M('Apron', 0xf0efeb, .8)])

def delivery_rider(rt):
    def ex(sk, P, s):
        sk.sphere(P(0, .0, 1.71), .135 * s, 'head', 0, (1.0, 1.1, .95))                         # helmet
        sk.box(P(0, -.12, 1.68), (.2 * s, .02 * s, .07 * s), 'head', 1)                         # visor
        sk.box(P(0, .2, 1.25), (.42 * s, .3 * s, .42 * s), 'chest', 2)                          # delivery box backpack
    person(rt, [SKIN(0xd9a684), M('Jacket', 0x2f6db5, .6), M('PantsBlack', 0x1d1e22, .8), M('Shoes', 0x1b1b1d, .45), M('Hair', 0x15100c, .7), EYES()],
           {}, 1.0, ex, [M('Helmet', 0xf2f2f0, .3), M('Visor', 0x1a2430, .1, .2), M('DeliveryBox', 0xf2b524, .5)])

def desert_monk(rt):
    """4th-century desert father (Evagrius): dark robe, hood down, long beard"""
    def ex(sk, P, s):
        coat(sk, P, s, 0, .9, .3)
        sk.lathe([(.07, .0), (.14, -.04), (.2, -.12), (.18, -.2)], P(0, .05, 1.58), 'chest', 0, n=24)   # hood lying on shoulders
        sk.capsule(P(-.16, 0, 1.0), P(.16, 0, 1.0), .025 * s, .025 * s, 'hips', 1, seg=8, ring=6)        # rope belt
        sk.capsule(P(0, -.07, 1.58), P(0, -.09, 1.42), .06 * s, .03 * s, 'head', 2)                       # long beard
    person(rt, [SKIN(0xc28b66), M('MonkRobe', 0x4a3b2e, .95), M('MonkRobe', 0x4a3b2e, .95), M('Sandals', 0x6b4a2e, .7), M('HairGrayDark', 0x6d675f, .8), EYES()],
           {'beard': True, 'bare_legs': True}, .98, ex, [M('MonkRobe', 0x4a3b2e, .95), M('Rope', 0xa88b5c, .9), M('HairGrayDark', 0x6d675f, .8)])

def rousseau(rt):
    """18th-century gentleman: frock coat, waistcoat, breeches, stockings, tied powdered hair"""
    def ex(sk, P, s):
        coat(sk, P, s, 0, .5, .3)
        sk.box(P(0, -.125, 1.3), (.12 * s, .01 * s, .3 * s), 'chest', 1)                             # waistcoat front
        sk.sphere(P(0, -.11, 1.47), .045 * s, 'chest', 2, (1.2, .6, .9))                             # cravat
        sk.sphere(P(0, .11, 1.62), .035 * s, 'head', 3)                                              # queue ribbon
        for sx, sd in ((1, 'L'), (-1, 'R')): sk.capsule(P(.09 * sx, 0, .5), P(.09 * sx, .01, .12), .05 * s, .042 * s, f'shin.{sd}', 2)  # stockings
    person(rt, [SKIN(0xe2b496), M('FrockCoat', 0x3c4a3e, .7), M('Breeches', 0x6d5a44, .7), M('BuckleShoes', 0x141416, .3), M('HairPowder', 0xdedbd2, .8), EYES()],
           {}, 1.0, ex, [M('FrockCoat', 0x3c4a3e, .7), M('Waistcoat', 0xb89a5a, .6), M('Cravat', 0xf4f2ec, .8), M('Ribbon', 0x1c1c1e, .5)])

def greek_youth(rt):
    person(rt, [SKIN(0xd9a37e), M('ChitonBlue', 0x9fb4c8, .85), M('ChitonBlue', 0x9fb4c8, .85), M('Sandals', 0x6b4a2e, .7), M('HairCurly', 0x2a1d14, .9), EYES(), M('Himation', 0xe9dfc8, .85)],
           {'tunic': True, 'bare_legs': True, 'short_sleeve': True}, .97)

# ------------------------------------------------------------ low-poly background crowd (no skeleton)
PALETTE = [0x2d3440, 0x7d8590, 0xf1eee8, 0x5f6f8a, TEAL, 0xa47b52, 0x34373d, 0xc8423b, 0x2f6db5, 0x6b7a4a, 0x8b5a7a, 0xd8c8a8, 0x1d1e22, MAG]
SKINS = [0xe0b08f, 0xeac0a0, 0xc98f6c, 0xd9a684, 0x9a6a4c, 0xf0c8a8]
HAIRS = [0x1d1612, 0x2a211c, 0x3a2619, 0x6d675f, 0xb98a5a, 0x15100c]

def lowpoly_person(parent, name, loc, rnd, pose='stand', h=1.7, rz=0.0):
    g = bpy.data.objects.new(name, None); link(g, parent); g.location = loc; g.rotation_euler = (0, 0, rz)
    top = mat('Crowd_%06x' % (c := rnd.choice(PALETTE)), c, 0, .8)
    bot = mat('Crowd_%06x' % (c2 := rnd.choice(PALETTE[:4] + PALETTE[6:7] + PALETTE[12:13])), c2, 0, .8)
    sk = mat('CrowdSkin_%06x' % (c3 := rnd.choice(SKINS)), c3, 0, .6)
    hr = mat('CrowdHair_%06x' % (c4 := rnd.choice(HAIRS)), c4, 0, .8)
    s = h / 1.7
    if pose == 'sit':
        cyl(name + '_legs', .13 * s, .45 * s, (0, -.12 * s, 0), bot, g, 8, r2=.12 * s).rotation_euler = (0, 0, 0)
        cyl(name + '_body', .16 * s, .58 * s, (0, 0, .45 * s), top, g, 10, r2=.13 * s)
        zh = 1.18 * s
    else:
        for sx in (-1, 1):
            leg = cyl(f'{name}_leg{sx}', .065 * s, .85 * s, (sx * .08 * s, 0, 0), bot, g, 8, r2=.07 * s)
            if pose == 'walk': leg.rotation_euler = (sx * .25, 0, 0); leg.location.z = .02 * s
        cyl(name + '_body', .17 * s, .62 * s, (0, 0, .82 * s), top, g, 10, r2=.14 * s)
        for sx in (-1, 1):
            a = cyl(f'{name}_arm{sx}', .045 * s, .55 * s, (sx * .2 * s, 0, .88 * s), top, g, 6, r2=.04 * s)
            a.rotation_euler = (math.pi + (sx * .3 if pose == 'walk' else 0), sx * .12, 0); a.location.z = 1.42 * s
        zh = 1.6 * s
    sphere(name + '_head', .11 * s, (0, 0, zh), sk, g, 12, 8, (.9, 1, 1.1))
    sphere(name + '_hair', .113 * s, (0, .015 * s, zh + .03 * s), hr, g, 12, 8, (.92, 1, .9))
    ph = rnd.uniform(0, 2)
    clip(g, 'sway', 'rotation_euler', [(0, (0, 0, rz)), (1 + ph * .5, (0, .03 if pose != 'walk' else 0, rz + rnd.uniform(-.1, .1))), (4, (0, 0, rz))])
    return g

def crowd_street(rt):
    rnd = random.Random(21)
    for k in range(36):
        pose = rnd.choice(('stand', 'stand', 'walk'))
        lowpoly_person(rt, f'p{k}', (rnd.uniform(-8, 8), rnd.uniform(-3, 3), 0), rnd, pose, rnd.uniform(1.55, 1.85), rnd.uniform(-math.pi, math.pi))

def crowd_audience(rt):
    """seated audience seen from the stage (faces -y): 5 rows x 9 seats on stepped risers"""
    rnd = random.Random(22)
    seat = mat('SeatRed', 0x7a1f2a, 0, .8); riser = mat('Riser', 0x2a2b30, 0, .9)
    for r in range(5):
        y, z = r * 1.0, r * .35
        box(f'riser{r}', (10, 1.0, .35 * (r + 1)), (0, y, .35 * (r + 1) / 2), riser, rt)
        for c in range(9):
            x = (c - 4) * 1.05
            box(f'seat{r}_{c}', (.5, .45, .45), (x, y + .05, z + .35 + .225), seat, rt, bev=.03)
            box(f'back{r}_{c}', (.5, .08, .55), (x, y + .3, z + .35 + .55), seat, rt, bev=.03)
            if rnd.random() < .85:
                lowpoly_person(rt, f'a{r}_{c}', (x, y + .05, z + .35 + .2), rnd, 'sit', rnd.uniform(1.55, 1.8), math.pi)

def crowd_queue(rt):
    """people waiting in a line along +x (bus stop, cafe counter, ticket office)"""
    rnd = random.Random(23)
    for k in range(10):
        lowpoly_person(rt, f'q{k}', (k * .7 + rnd.uniform(-.08, .08), rnd.uniform(-.1, .1), 0), rnd, 'stand', rnd.uniform(1.55, 1.85), math.pi / 2 + rnd.uniform(-.3, .3))

ASSETS = {'ka_person_student': student, 'ka_person_schoolgirl': schoolgirl, 'ka_person_businesswoman': businesswoman, 'ka_person_elder': elder,
          'ka_person_jogger': jogger, 'ka_person_winter': winter_coat, 'ka_person_chef': chef, 'ka_person_delivery': delivery_rider,
          'ka_person_desert_monk': desert_monk, 'ka_person_rousseau': rousseau, 'ka_person_greek_youth': greek_youth,
          'ka_crowd_street': crowd_street, 'ka_crowd_audience': crowd_audience, 'ka_crowd_queue': crowd_queue}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
