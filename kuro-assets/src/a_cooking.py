"""Batch 51: cooking action set. Frying pan (flip: pancake tossed), wok (toss: stir-fry jumps, flame), stock pot (boil: lid rattles,
bubbles, steam), chopping board (chop: knife chops a carrot), stand mixer (whisk), toaster (pop), blender (blend),
oven (open: door drops, glow), espresso machine (brew: shot pours), kettle (whistle: steam), Korean BBQ grill (sizzle: pork belly flips),
bamboo steamer (steam: lid lifts off dumplings).  run: python3 a_cooking.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_meta2 import M_glow, M_wood, M_dark_wood, M_brass

TEAL, MAG = 0x15aba4, 0xdb078f
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def stick(name, a, b, r, m, parent, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o
def M_steel(): return mat('Steel', 0xc9ced4, 1, .25)
def M_cast(): return mat('CastIron', 0x1e1e20, .6, .55)
def M_steam(): return mat('Steam', 0xffffff, 0, .9, alpha=.35, emit=0xffffff, emit_s=.4)

def steam(parent, loc, n=6, D=3.0, rise=.5, r=.05, name='steam'):
    """puffs that rise, grow and vanish, looping ('<clip>' is set by caller via returned list)."""
    puffs = []
    for k in range(n):
        p = node(f'{name}{k}', parent, loc)
        sphere(f'{name}_puff{k}', r, (0, 0, 0), M_steam(), p, 12, 8)
        ph = k / n; keys_l, keys_s = [], []
        for j in range(9):
            t = j / 8; u = (t + ph) % 1
            keys_l.append((t * D, (loc[0] + .04 * math.sin(u * 7 + k), loc[1] + .03 * math.cos(u * 5 + k), loc[2] + u * rise)))
            s = (.3 + 1.7 * u) * min(1, (1 - u) * 4) + .001; keys_s.append((t * D, (s, s, s)))
        p.location = keys_l[0][1]; p.scale = keys_s[0][1]
        puffs.append((p, keys_l, keys_s))
    return puffs
def steam_clip(puffs, cname):
    for p, kl, ks in puffs:
        clip(p, cname, 'location', kl, linear=True); clip(p, cname, 'scale', ks, linear=True)

def burner(rt, loc, flame=True, cname=None, D=1.0):
    box('cooktop', (.5, .5, .04), (loc[0], loc[1], loc[2] - .02), mat('Cooktop', 0x111114, .3, .3, coat=.8), rt, bev=.01)
    torus('burner_ring', .1, .012, (loc[0], loc[1], loc[2] + .005), M_cast(), rt, 24, 6)
    for k in range(4): box(f'grate{k}', (.34, .02, .02), (loc[0], loc[1], loc[2] + .02), M_cast(), rt).rotation_euler = (0, 0, k * math.pi / 4)
    if flame:
        fl = node('flames', rt, (loc[0], loc[1], loc[2] + .005))
        for k in range(16):
            a = k * 2 * math.pi / 16
            sphere(f'flame{k}', .018, (math.cos(a) * .1, math.sin(a) * .1, .008), M_glow('GasFlame', 0x3a8cff, 6), fl, 8, 6, (.7, .7, 1.2))
        if cname: clip(fl, cname, 'scale', cyck(D / 3, [(1, 1, 1), (1.04, 1.04, 1.25), (.98, .98, .9)]))

# ------------------------------------------------------------ frying pan + pancake flip
def frying_pan(rt):
    burner(rt, (0, 0, .04), True, 'flip', 1.6)
    pan = node('pan', rt, (0, 0, .07))
    lathe('pan_body', [(0, 0), (.15, 0), (.17, .01), (.19, .05), (.185, .05), (.165, .012), (0, .008)], (0, 0, 0), M_cast(), pan, 40, close_top=False)
    stick('pan_handle', (.18, 0, .04), (.45, 0, .07), .014, M_cast(), pan, 10)
    stick('handle_grip', (.33, 0, .055), (.47, 0, .075), .018, mat('HandleWood', 0x5a3418, 0, .5), pan, 10)
    pc = node('pancake', pan, (0, 0, .015))
    lathe('pancake_body', [(0, 0), (.12, 0), (.125, .01), (.12, .018), (0, .02)], (0, 0, 0), mat('Pancake', 0xd99a4a, 0, .6), pc, 32)
    cyl('pancake_top', .1, .002, (0, 0, .019), mat('PancakeTop', 0xf0c070, 0, .6), pc, 32)
    D = 1.6
    clip(pan, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, .08, 0)), (.42, (0, -.12, 0)), (.6, (0, 0, 0)), (1.15, (0, 0, 0)), (1.25, (0, .05, 0)), (D, (0, 0, 0))])
    clip(pc, 'flip', 'location', [(0, (0, 0, .015)), (.4, (0, 0, .015)), (.75, (-.02, 0, .35)), (1.15, (0, 0, .015)), (D, (0, 0, .015))])
    clip(pc, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.15, (0, -2 * math.pi, 0)), (D, (0, -2 * math.pi, 0))])
    clip(pc, 'flip', 'scale', [(0, (1, 1, 1)), (1.15, (1, 1, 1)), (1.2, (1.06, 1.06, .7)), (1.35, (1, 1, 1)), (D, (1, 1, 1))])
    rest(.75)

# ------------------------------------------------------------ wok toss with stir-fry and a flame burst
def wok(rt):
    burner(rt, (0, 0, .04), True, 'toss', 1.4)
    w = node('wok', rt, (0, 0, .07))
    lathe('wok_body', [(0, 0), (.06, 0), (.18, .05), (.27, .14), (.265, .14), (.17, .055), (0, .006)], (0, 0, 0), mat('Carbon', 0x2a2522, .7, .4), w, 48, close_top=False)
    stick('wok_handle', (-.26, 0, .12), (-.6, 0, .2), .016, M_steel(), w, 10)
    stick('wok_grip', (-.42, 0, .155), (-.62, 0, .205), .02, mat('HandleWood', 0x5a3418, 0, .5), w, 10)
    for s in (-1, 1): torus(f'helper_ear{s}', .03, .007, (.27, 0, .13), M_steel(), w, 12, 4, rot=(math.pi / 2, 0, 0)) if s > 0 else None
    food = node('food', w, (0, 0, .03))
    random.seed(51); cols = [0xe23a2a, 0x3faa3a, 0xf0d040, 0xf5e6c8, 0x8a4a2a]
    pieces = []
    for k in range(22):
        a = random.uniform(0, 6.28); r = random.uniform(0, .12)
        c = cols[k % 5]; base = (math.cos(a) * r, math.sin(a) * r, .01 + r * .25)
        p = node(f'bit{k}', food, base)
        box(f'bit_body{k}', (.04, .018, .012) if k % 5 in (0, 1, 2) else (.03, .03, .02), (0, 0, 0), mat(f'Food{k % 5}', c, 0, .5, coat=.3), p, bev=.004).rotation_euler = (random.random(), random.random(), random.random())
        pieces.append((p, base))
    D = 1.4
    clip(w, 'toss', 'location', [(0, (0, 0, .07)), (.25, (.05, 0, .08)), (.35, (-.05, 0, .1)), (.55, (0, 0, .07)), (D, (0, 0, .07))])
    clip(w, 'toss', 'rotation_euler', [(0, (0, 0, 0)), (.25, (0, -.08, 0)), (.35, (0, .15, 0)), (.55, (0, 0, 0)), (D, (0, 0, 0))])
    for k, (p, b) in enumerate(pieces):
        h = .2 + (k % 4) * .05; dx = -.05 + (k % 3) * .03
        clip(p, 'toss', 'location', [(0, b), (.33, b), (.6, (b[0] + dx, b[1], b[2] + h)), (.9, b), (D, b)])
        clip(p, 'toss', 'rotation_euler', [(0, (0, 0, 0)), (.33, (0, 0, 0)), (.9, (3 + k % 3, 2, 1)), (D, (3 + k % 3, 2, 1))])
    fb = node('flame_burst', rt, (.15, 0, .25))
    for k in range(7): sphere(f'burst{k}', .05 + k * .01, (math.cos(k) * .04, math.sin(k) * .04, k * .035), M_glow('FireOrange', 0xff5a00, 2.5), fb, 10, 8, (1, 1, 1.4))
    clip(fb, 'toss', 'scale', [(0, (.001, .001, .001)), (.33, (.001, .001, .001)), (.42, (1, 1, 1.2)), (.7, (.6, .6, 1.4)), (.85, (.001, .001, .001)), (D, (.001, .001, .001))])
    fb.scale = (.001, .001, .001)
    rest(.5)

# ------------------------------------------------------------ stock pot boiling: lid rattles, bubbles, steam
def stock_pot(rt):
    burner(rt, (0, 0, .04), True, 'boil', 3.0)
    pt = node('pot', rt, (0, 0, .07))
    lathe('pot_body', [(0, 0), (.18, 0), (.19, .01), (.19, .3), (.2, .31), (.185, .31), (.18, .3), (.18, .012), (0, .01)], (0, 0, 0), M_steel(), pt, 48, close_top=False)
    for s in (-1, 1): torus(f'pot_handle{s}', .04, .009, (s * .21, 0, .26), M_steel(), pt, 16, 6, rot=(math.pi / 2, 0, 0))
    cyl('soup', .178, .005, (0, 0, .25), mat('Broth', 0xd88a30, 0, .15, coat=1), pt, 40)
    bub = node('bubbles', pt, (0, 0, .255))
    random.seed(7)
    for k in range(12):
        b = node(f'bubble{k}', bub, (random.uniform(-.12, .12), random.uniform(-.12, .12), 0))
        sphere(f'bubble_s{k}', .015, (0, 0, 0), mat('Bubble', 0xf0b060, 0, .1, coat=1), b, 10, 6, (1, 1, .6))
        ph = random.random() * .6
        clip(b, 'boil', 'scale', cyck(.6, [(1, 1, 1) if (j / 4 + ph) % 1 < .5 else (.2, .2, .2) for j in range(4)]))
    ld = node('lid', pt, (0, 0, .31))
    lathe('lid_body', [(0, 0), (.195, 0), (.19, .015), (.12, .04), (0, .045)], (0, 0, 0), M_steel(), ld, 48)
    sphere('lid_knob', .025, (0, 0, .06), mat('KnobBlack', 0x111111, 0, .4), ld, 12, 8, (1, 1, .7))
    ld.rotation_euler = (0, .03, 0)
    clip(ld, 'boil', 'location', cyck(.3, [(.02, 0, .31), (.02, 0, .325), (.02, 0, .31), (.02, 0, .318)]))
    clip(ld, 'boil', 'rotation_euler', cyck(.3, [(0, .03, 0), (0, .07, 0), (.02, .02, 0)]))
    steam_clip(steam(rt, (-.17, 0, .42), 6, 3.0, .6, .05), 'boil')
    rest(.5)

# ------------------------------------------------------------ chopping board: chef knife chops a carrot into slices
def chopping_board(rt):
    box('board', (.6, .38, .03), (0, 0, .015), mat('BoardWood', 0xc89a5a, 0, .6), rt, bev=.008)
    box('board_groove', (.56, .34, .002), (0, 0, .031), mat('BoardDark', 0xa87a3a, 0, .6), rt)
    car = mat('Carrot', 0xf07a1a, 0, .5, coat=.3)
    N = 7; D = 2.8
    for k in range(N):
        sl = node(f'slice{k}', rt, (.05 + k * .03, 0, .06))
        cyl(f'slice_body{k}', .025 - k * .0015, .027, (-.0135, 0, 0), car, sl, 16, rot=(0, math.pi / 2, 0))
        t = .4 + k * .35
        clip(sl, 'chop', 'location', [(0, (.05 + k * .03, 0, .06)), (t, (.05 + k * .03, 0, .06)), (t + .1, (.06 + k * .03 + .02, 0, .057)), (D, (.06 + k * .03 + .02, 0, .057))])
        clip(sl, 'chop', 'rotation_euler', [(0, (0, 0, 0)), (t, (0, 0, 0)), (t + .12, (0, .25, 0)), (D, (0, .25, 0))])
    lathe('carrot_body', [(0, 0), (.026, 0), (.024, .1), (.012, .18), (0, .2)], (-.03, 0, .06), car, rt, 16).rotation_euler = (0, -math.pi / 2, 0)
    for k in range(4): stick(f'carrot_top{k}', (.05 + N * .03 - .01, 0, .06), (.05 + N * .03 + .06, (k - 1.5) * .02, .09 + k * .01), .004, mat('CarrotLeaf', 0x3a9a2a, 0, .6), rt, 5) if False else None
    for k in range(3): sphere(f'tomato{k}', .03, (-.2 + k * .07, .12, .06), mat('Tomato', 0xd92a1a, 0, .25, coat=.8), rt, 16, 10, (1, 1, .85))
    kn = node('knife', rt, (.05, -.02, .2))
    bm_blade = [(0, 0), (.24, 0), (.26, .01), (.24, .05), (0, .05)]
    from_bm_blade = extrude_shape('blade', [(x - .26, z) for x, z in bm_blade], .003, M_steel(), kn)
    from_bm_blade.rotation_euler = (math.pi / 2, 0, 0); from_bm_blade.location = (0, .0015, -.03)
    box('knife_handle', (.12, .02, .028), (.06, 0, -.005), mat('KnifeHandle', 0x1a1a1a, 0, .4), kn, bev=.006)
    for k in range(3): cyl(f'rivet{k}', .004, .022, (.02 + k * .04, -.011, -.005), M_steel(), kn, 8, rot=(-math.pi / 2, 0, 0))
    keys_l, keys_r = [(0, (.05, -.02, .2))], [(0, (0, 0, 0))]
    for k in range(N):
        t = .4 + k * .35; x = .05 + k * .03 + .06
        keys_l += [(t - .2, (x, -.02, .2)), (t, (x, -.02, .095))]; keys_r += [(t - .2, (0, .15, 0)), (t, (0, -.05, 0))]
    keys_l.append((D, (.05, -.02, .2))); keys_r.append((D, (0, 0, 0)))
    clip(kn, 'chop', 'location', keys_l); clip(kn, 'chop', 'rotation_euler', keys_r)
    rest(1.2)

# ------------------------------------------------------------ stand mixer: head tilts down, whisk spins
def stand_mixer(rt):
    body = mat('MixerRed', 0xd8283a, .2, .25, coat=1)
    lathe('mixer_base', [(0, 0), (.13, 0), (.14, .02), (.12, .05), (0, .05)], (0, 0, 0), body, rt, 32).scale = (1.3, 1, 1)
    box('mixer_column', (.09, .1, .26), (.12, 0, .16), body, rt, bev=.04)
    bowl = lathe('bowl', [(0, 0), (.05, 0), (.1, .03), (.12, .1), (.12, .16), (.125, .165), (0, .02)], (-.04, 0, .05), M_steel(), rt, 40, close_top=False)
    lathe('batter', [(0, 0), (.1, 0), (0, .02)], (-.04, 0, .14), mat('Batter', 0xf5e6c0, 0, .6), rt, 32)
    hd = node('head', rt, (.12, 0, .3))
    sphere('head_body', .1, (-.1, 0, .03), body, hd, 24, 16, (1.6, .85, .75))
    torus('speed_ring', .04, .006, (.03, 0, .03), M_steel(), hd, 16, 4, rot=(0, math.pi / 2, 0))
    wh = node('whisk', hd, (-.16, 0, -.03))
    stick('whisk_shaft', (0, 0, 0), (0, 0, -.06), .008, M_steel(), wh, 8)
    for k in range(6):
        a = k * math.pi / 6
        pts = [(math.cos(a) * .045 * math.sin(t * math.pi) * (1.2 - t * .4), math.sin(a) * .045 * math.sin(t * math.pi) * (1.2 - t * .4), -.06 - t * .11) for t in [i / 8 for i in range(9)]]
        tube(f'whisk_wire{k}', pts, .0018, M_steel(), wh, 4)
    clip(hd, 'whisk', 'rotation_euler', [(0, (0, .35, 0)), (.6, (0, 0, 0)), (3.4, (0, 0, 0)), (4, (0, .35, 0))])
    clip(wh, 'whisk', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (3.4, (0, 0, 40 * math.pi)), (4, (0, 0, 40 * math.pi))])
    rest(2)

# ------------------------------------------------------------ toaster: lever down, glow, toast pops
def toaster(rt):
    tb = mat('ToasterChrome', 0xd5dae0, 1, .15)
    box('toaster_body', (.28, .16, .17), (0, 0, .095), tb, rt, bev=.04)
    box('toaster_base', (.3, .18, .015), (0, 0, .0075), mat('ToasterBase', 0x1a1a1a, 0, .5), rt, bev=.005)
    for s in (-1, 1):
        box(f'slot{s}', (.2, .025, .005), (0, s * .035, .181), mat('Slot', 0x050505, 0, 1), rt)
        box(f'slot_glow{s}', (.19, .02, .004), (0, s * .035, .179), M_glow('Coil', 0xff4a10, 8), rt)
    for k in range(3): cyl(f'dial{k}', .012, .01, (.08 - k * .05, -.085, .06), mat('KnobBlack', 0x111111, 0, .4), rt, 12, rot=(math.pi / 2, 0, 0))
    lv = node('lever', rt, (.145, 0, .15))
    box('lever_knob', (.03, .03, .02), (.01, 0, 0), mat('KnobBlack', 0x111111, 0, .4), lv, bev=.006)
    D = 3.0
    clip(lv, 'pop', 'location', [(0, (.145, 0, .15)), (.3, (.145, 0, .06)), (2.2, (.145, 0, .06)), (2.25, (.145, 0, .15)), (D, (.145, 0, .15))])
    for s in (-1, 1):
        ts = node(f'toast{s}', rt, (0, s * .035, .17))
        box(f'toast_body{s}', (.12, .018, .11), (0, 0, 0), mat('Toast', 0xc8843a, 0, .8), ts, bev=.012)
        box(f'toast_crust{s}', (.125, .016, .005), (0, 0, .055), mat('Crust', 0x7a4a1e, 0, .8), ts)
        clip(ts, 'pop', 'location', [(0, (0, s * .035, .17)), (.3, (0, s * .035, .1)), (2.2, (0, s * .035, .1)), (2.4, (0, s * .035, .36 + (s + 1) * .02)), (2.6, (0, s * .035, .24)), (D, (0, s * .035, .24))])
        clip(ts, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (2.2, (0, 0, 0)), (2.45, (s * .3, 0, 0)), (2.6, (s * .1, 0, 0)), (D, (s * .1, 0, 0))])
    rest(2.4)

# ------------------------------------------------------------ blender: fruit spins into a smoothie vortex
def blender(rt):
    box('blender_base', (.17, .17, .13), (0, 0, .065), mat('BlenderBlack', 0x1c1c20, .3, .35), rt, bev=.02)
    box('blender_panel', (.12, .005, .05), (0, -.086, .07), M_glow('Panel', TEAL, 2), rt)
    lathe('jar', [(0, 0), (.065, 0), (.08, .05), (.095, .26), (0, .26)], (0, 0, .13), mat('JarGlass', 0xe8f4ff, 0, .05, transm=1, alpha=.25, ior=1.45), rt, 32, close_top=False)
    cyl('jar_lid', .097, .02, (0, 0, .39), mat('LidBlack', 0x111111, 0, .4), rt, 32)
    smo = node('smoothie', rt, (0, 0, .14))
    lathe('smoothie_body', [(0, 0), (.07, 0), (.085, .14), (0, .1)], (0, 0, 0), mat('Smoothie', 0xe2407a, 0, .3), smo, 32)
    clip(smo, 'blend', 'scale', [(0, (1, 1, .001)), (.8, (1, 1, .001)), (2.4, (1, 1, 1)), (3.5, (1, 1, 1))])
    smo.scale = (1, 1, .001)
    fr = node('fruit', rt, (0, 0, .2))
    cols = [0xd8283a, 0xf2d34a, 0x4aa03a, 0x8a3aa0]
    for k in range(8):
        a = k * math.pi / 4
        p = node(f'fruit_chunk{k}', fr, (math.cos(a) * .045, math.sin(a) * .045, (k % 3) * .04))
        sphere(f'chunk{k}', .022, (0, 0, 0), mat(f'Fruit{k % 4}', cols[k % 4], 0, .4, coat=.6), p, 10, 6)
        clip(p, 'blend', 'scale', [(0, (1, 1, 1)), (.8, (1, 1, 1)), (1.8, (.001, .001, .001)), (3.5, (.001, .001, .001))])
    clip(fr, 'blend', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (2.0, (0, 0, 30)), (3.5, (0, 0, 30))])
    clip(rt.children[0] if False else fr, 'blend', 'location', [(0, (0, 0, .2)), (2.0, (0, 0, .17)), (3.5, (0, 0, .17))])
    rest(1.2)

# ------------------------------------------------------------ oven: door drops open, interior glows, tray of cookies
def oven(rt):
    body = mat('OvenSteel', 0xbfc5cc, .9, .3)
    for s_ in (-1, 1): box(f'oven_side{s_}', (.07, .66, .9), (s_ * .345, 0, .45), body, rt, bev=.01)
    box('oven_back', (.76, .05, .9), (0, .305, .45), body, rt)
    box('oven_floor', (.76, .66, .12), (0, 0, .06), body, rt)
    box('oven_roof', (.76, .66, .32), (0, 0, .74), body, rt, bev=.01)
    box('cavity', (.62, .02, .46), (0, .275, .36), mat('Cavity', 0x111111, 0, .8), rt)
    box('cavity_floor', (.62, .6, .01), (0, 0, .125), mat('Cavity', 0x111111, 0, .8), rt)
    box('oven_light', (.58, .5, .01), (0, .0, .575), M_glow('OvenGlow', 0xff9a3a, 6), rt)
    box('heating_el', (.5, .01, .01), (0, .04, .17), M_glow('Element', 0xff3a10, 8), rt)
    box('rack', (.6, .5, .01), (0, .04, .3), mat('Rack', 0x888888, 1, .4), rt)
    box('tray', (.5, .4, .015), (0, .02, .31), mat('Tray', 0x555555, .8, .4), rt)
    for i in range(3):
        for j in range(3): lathe(f'cookie{i}{j}', [(0, 0), (.045, 0), (.042, .012), (0, .016)], (-.15 + i * .15, -.11 + j * .13, .318), mat('Cookie', 0xc8873a, 0, .7), rt, 16)
    box('control_panel', (.76, .1, .14), (0, -.0, .97), mat('PanelBlack', 0x15151a, .2, .3), rt, bev=.01)
    for k in range(4): cyl(f'oven_knob{k}', .022, .03, (-.27 + k * .18, -.05, .97), body, rt, 16, rot=(math.pi / 2, 0, 0))
    box('oven_clock', (.12, .005, .04), (0, -.051, .97), M_glow('Clock', 0x3aff6a, 3), rt)
    dr = node('door', rt, (0, -.335, .1))
    box('door_panel', (.74, .03, .66), (0, 0, .33), body, dr, bev=.01)
    box('door_window', (.5, .035, .3), (0, 0, .36), mat('OvenGlass', 0x1a1a1a, 0, .05, transm=.6, alpha=.5), dr)
    stick('door_handle', (-.3, -.06, .6), (.3, -.06, .6), .015, M_steel(), dr, 12)
    for s in (-1, 1): stick(f'handle_post{s}', (s * .28, -.015, .6), (s * .28, -.06, .6), .01, M_steel(), dr, 8)
    clip(dr, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (1.45, 0, 0)), (2.5, (1.45, 0, 0))])
    steam_clip(steam(rt, (0, -.3, .5), 5, 2.5, .5, .05), 'open')
    rest(1.6)

# ------------------------------------------------------------ espresso machine: portafilter, shot pours into cup, steam wand
def espresso(rt):
    sm = mat('EspSteel', 0xd8dde2, 1, .18)
    box('esp_body', (.4, .36, .38), (0, .03, .19), sm, rt, bev=.02)
    box('esp_top', (.42, .38, .02), (0, .03, .39), mat('CupRail', 0x333333, .8, .3), rt)
    box('drip_tray', (.32, .16, .03), (0, -.17, .015), mat('Drip', 0x2a2a2a, .8, .4), rt)
    box('esp_front', (.4, .01, .14), (0, -.15, .3), mat('EspBlack', 0x1a1a1a, .2, .3), rt)
    cyl('gauge', .035, .01, (.12, -.155, .32), mat('Gauge', 0xfafafa, 0, .4), rt, 24, rot=(math.pi / 2, 0, 0))
    torus('gauge_ring', .035, .006, (.12, -.16, .32), sm, rt, 24, 4, rot=(math.pi / 2, 0, 0))
    gh = node('group_head', rt, (0, -.18, .24))
    cyl('gh_body', .045, .04, (0, 0, 0), sm, gh, 24)
    cyl('portafilter', .042, .03, (0, 0, -.03), sm, gh, 24)
    stick('pf_handle', (0, -.04, -.015), (0, -.18, -.03), .013, mat('KnobBlack', 0x111111, 0, .4), gh, 10)
    cup = node('cup', rt, (0, -.18, .03))
    lathe('cup_body', [(0, 0), (.03, 0), (.04, .055), (.037, .055), (.027, .005), (0, .005)], (0, 0, 0), mat('Porcelain', 0xfafafa, 0, .2, coat=1), cup, 24, close_top=False)
    torus('cup_handle', .015, .004, (.045, 0, .03), mat('Porcelain', 0xfafafa, 0, .2, coat=1), cup, 12, 4, rot=(math.pi / 2, 0, 0))
    cf = node('coffee', cup, (0, 0, .006))
    cyl('coffee_fill', .034, .04, (0, 0, 0), mat('Espresso', 0x3a1e0e, 0, .2), cf, 24)
    cyl('crema', .036, .003, (0, 0, .04), mat('Crema', 0xc8884a, 0, .4), cf, 24)
    D = 4.0
    clip(cf, 'brew', 'scale', [(0, (1, 1, .001)), (.8, (1, 1, .001)), (3.2, (1, 1, 1)), (D, (1, 1, 1))])
    cf.scale = (1, 1, .001)
    for s in (-1, 1):
        st = node(f'stream{s}', rt, (s * .012, -.18, .21))
        cyl(f'stream_body{s}', .003, .15, (0, 0, -.15), mat('Espresso', 0x3a1e0e, 0, .2), st, 6)
        clip(st, 'brew', 'scale', [(0, (1, 1, .001)), (.7, (1, 1, .001)), (.9, (1, 1, 1)), (3.0, (1, 1, 1)), (3.2, (1, 1, .001)), (D, (1, 1, .001))])
        st.scale = (1, 1, .001)
    stick('steam_wand', (.17, -.15, .3), (.2, -.2, .1), .006, sm, rt, 8)
    steam_clip(steam(rt, (0, -.18, .09), 4, D, .3, .025), 'brew')
    rest(2.5)

# ------------------------------------------------------------ whistling kettle on a burner: whistle flips, steam jets
def kettle(rt):
    burner(rt, (0, 0, .04), True, 'whistle', 2.0)
    k = node('kettle', rt, (0, 0, .07))
    lathe('kettle_body', [(0, 0), (.12, 0), (.14, .05), (.13, .14), (.08, .19), (.03, .2), (0, .2)], (0, 0, 0), mat('KettleTeal', TEAL, .3, .2, coat=1), k, 40)
    lathe('kettle_lid', [(0, 0), (.035, 0), (.03, .015), (0, .02)], (0, 0, .2), M_steel(), k, 24)
    sphere('lid_knob', .015, (0, 0, .225), mat('KnobBlack', 0x111111, 0, .4), k, 10, 6)
    stick('spout', (.1, 0, .08), (.2, 0, .2), .02, mat('KettleTeal', TEAL, .3, .2, coat=1), k, 16)
    wh = node('whistle_cap', k, (.205, 0, .205))
    cyl('whistle_body', .02, .02, (0, 0, 0), M_steel(), wh, 12, rot=(0, .9, 0))
    tube('kettle_handle', [(-.07, 0, .17), (-.05, 0, .3), (.05, 0, .3), (.07, 0, .17)], .012, mat('KnobBlack', 0x111111, 0, .4), k, 8)
    D = 2.0
    clip(k, 'whistle', 'location', cyck(.1, [(0, 0, .07), (.002, 0, .072), (-.002, 0, .07)]))
    clip(wh, 'whistle', 'rotation_euler', cyck(.2, [(0, 0, 0), (0, -.2, 0)]))
    jet = steam(rt, (.24, 0, .3), 8, 1.0, .25, .03, 'jet')
    for p, kl, ks in jet:
        kl2 = [(t * 2, (l[0] + (l[2] - .3) * 1.4, l[1], l[2])) for t, l in kl]
        clip(p, 'whistle', 'location', kl2, linear=True); clip(p, 'whistle', 'scale', [(t * 2, s) for t, s in ks], linear=True)
    rest(.8)

# ------------------------------------------------------------ Korean BBQ grill: pork belly flips with tongs, garlic, sizzle smoke
def bbq_grill(rt):
    box('table_top', (.8, .6, .04), (0, 0, .02), mat('TableWood', 0x7a4a2a, 0, .5, coat=.4), rt, bev=.01)
    lathe('gas_ring', [(0, 0), (.2, 0), (.2, .04), (0, .04)], (0, 0, .04), mat('Stove', 0x2a2a2a, .5, .4), rt, 32)
    gr = node('grill_plate', rt, (0, 0, .09))
    lathe('plate', [(0, 0), (.22, 0), (.23, .015), (.22, .02), (0, .03)], (0, 0, 0), M_cast(), gr, 40)
    for k in range(9): box(f'rib{k}', (.4 - abs(k - 4) * .05, .01, .006), (0, (k - 4) * .045, .028), mat('CastRib', 0x2a2a2c, .6, .5), gr)
    random.seed(3)
    for k in range(4):
        m = node(f'pork{k}', gr, (-.11 + k * .075, -.04, .04))
        box(f'pork_lean{k}', (.05, .16, .008), (0, 0, 0), mat('PorkLean', 0xc8603a, 0, .45, coat=.5), m, bev=.003)
        box(f'pork_fat{k}', (.05, .16, .006), (0, 0, .007), mat('PorkFat', 0xf4d6b0, 0, .35, coat=.6), m, bev=.003)
        box(f'pork_lean2{k}', (.05, .16, .006), (0, 0, .013), mat('PorkSear', 0xa0482a, 0, .5, coat=.5), m, bev=.003)
        if k == 1:
            clip(m, 'sizzle', 'location', [(0, (-.11 + k * .075, -.04, .04)), (.6, (-.11 + k * .075, -.04, .04)), (.9, (-.11 + k * .075, -.04, .14)), (1.2, (-.11 + k * .075, -.04, .04)), (2.5, (-.11 + k * .075, -.04, .04))])
            clip(m, 'sizzle', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.2, (math.pi, 0, 0)), (2.5, (math.pi, 0, 0))])
    for k in range(5): sphere(f'garlic{k}', .012, (.1 + (k % 2) * .03, .1 + k * .02, .045), mat('Garlic', 0xf2e8c8, 0, .5), gr, 10, 6, (1, .8, .7))
    for k in range(3): cyl(f'kimchi{k}', .02, .006, (-.1 + k * .03, .13, .045), mat('Kimchi', 0xd83a1a, 0, .4, coat=.6), gr, 10)
    tg = node('tongs', rt, (-.035, -.04, .2))
    for s in (-1, 1): stick(f'tong_arm{s}', (0, s * .01, 0), (0, s * .02 - .25, .1), .005, M_steel(), tg, 6)
    clip(tg, 'sizzle', 'location', [(0, (-.035, -.04, .2)), (.5, (-.035, -.04, .09)), (.9, (-.035, -.04, .19)), (1.2, (-.035, -.04, .1)), (1.6, (-.035, -.04, .2)), (2.5, (-.035, -.04, .2))])
    for k, (x, y) in enumerate(((-.1, -.1), (.08, -.05), (-.02, .06))):
        pass
    sm = steam(rt, (0, 0, .15), 6, 2.5, .5, .04, 'smoke')
    steam_clip(sm, 'sizzle')
    for k in range(4):
        dish = (-.32 + k * .2, .22, .04) if k < 2 else (.32, -.2 + (k - 2) * .14, .04)
        lathe(f'banchan_dish{k}', [(0, 0), (.04, 0), (.055, .025), (0, .006)], dish, mat('Dish', 0xf2f2f2, 0, .2, coat=1), rt, 20, close_top=False)
        cyl(f'banchan{k}', .04, .01, (dish[0], dish[1], dish[2] + .006), mat(f'Banchan{k}', [0x3aa03a, 0xd83a1a, 0xf2d34a, 0x6a3a1a][k], 0, .5), rt, 16)
    rest(.9)

# ------------------------------------------------------------ bamboo steamer: lid lifts, dumplings inside, steam billows
def steamer(rt):
    bam = mat('Bamboo', 0xd8b878, 0, .6)
    for i in range(2):
        z = i * .09
        lathe(f'tier{i}', [(.17, 0), (.18, 0), (.18, .085), (.17, .085)], (0, 0, z), bam, rt, 40, close_top=False, close_bot=False)
        cyl(f'tier_floor{i}', .17, .005, (0, 0, z + .005), mat('BambooSlat', 0xc8a868, 0, .7), rt, 40)
        torus(f'tier_band{i}', .182, .005, (0, 0, z + .04), mat('BambooBand', 0xa88848, 0, .6), rt, 40, 4)
    for i in range(6):
        a = i * math.pi / 3 + .3; r = .09 if i else 0
        x, y = (math.cos(a) * .09, math.sin(a) * .09)
        d = node(f'dumpling{i}', rt, (x, y, .185))
        sphere(f'dumpling_body{i}', .035, (0, 0, 0), mat('Dough', 0xfaf2e2, 0, .45, coat=.3), d, 16, 10, (1, 1, .75))
        for k in range(6): sphere(f'pleat{i}{k}', .008, (math.cos(k) * .012, math.sin(k) * .012, .024), mat('Dough', 0xfaf2e2, 0, .45, coat=.3), d, 6, 4)
    sphere('dumpling_c', .035, (0, 0, .185), mat('Dough', 0xfaf2e2, 0, .45, coat=.3), rt, 16, 10, (1, 1, .75))
    ld = node('lid', rt, (0, 0, .18))
    lathe('lid_ring', [(.17, 0), (.18, 0), (.18, .04), (.17, .04)], (0, 0, 0), bam, ld, 40, close_top=False, close_bot=False)
    lathe('lid_dome', [(0, .06), (.12, .055), (.175, .035), (0, .035)], (0, 0, 0), mat('BambooWeave', 0xc8a060, 0, .7), ld, 40)
    D = 3.0
    clip(ld, 'steam', 'location', [(0, (0, 0, .18)), (.6, (0, 0, .18)), (1.3, (.18, 0, .4)), (2.6, (.18, 0, .4)), (D, (0, 0, .18))])
    clip(ld, 'steam', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.3, (0, .6, 0)), (2.6, (0, .6, 0)), (D, (0, 0, 0))])
    steam_clip(steam(rt, (0, 0, .23), 8, D, .55, .06), 'steam')
    rest(1.5)

for _f in (frying_pan, wok, stock_pot, chopping_board, stand_mixer, toaster, blender, oven, espresso, kettle, bbq_grill, steamer): _f.keep_origin = True

ASSETS = {'ka_frying_pan': frying_pan, 'ka_wok': wok, 'ka_stock_pot': stock_pot, 'ka_chopping_board': chopping_board,
          'ka_stand_mixer': stand_mixer, 'ka_toaster': toaster, 'ka_blender': blender, 'ka_oven': oven,
          'ka_espresso_machine': espresso, 'ka_kettle': kettle, 'ka_bbq_grill': bbq_grill, 'ka_steamer': steamer}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
