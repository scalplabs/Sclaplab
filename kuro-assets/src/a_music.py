"""Batch 50: music instruments & performance gear: grand piano (keys play), acoustic guitar (strum), drum kit (beat),
violin & bow (bow), DJ deck (spin), speaker stack (pump), saxophone (sway), metronome (tick), gramophone (play),
xylophone (mallets), conductor podium (baton), floating music notes FX (float).  run: python3 a_music.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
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
def M_black_lacq(): return mat('PianoBlack', 0x0c0c0e, 0, .08, coat=1)
def M_chrome(): return mat('Chrome', 0xdfe4ea, 1, .12)
def hit(dur, t, ang, axis=0, back=.08):
    v = [0, 0, 0]; v[axis] = ang; v = tuple(v)
    return [(0, (0, 0, 0)), (max(0, t - back), (0, 0, 0)), (t, v), (min(dur, t + back * 1.5), (0, 0, 0)), (dur, (0, 0, 0))]

# ------------------------------------------------------------ grand piano: curved case, lid prop, 52 white / 36 black keys, a melody ('play')
def grand_piano(rt):
    bl = M_black_lacq()
    outline = [(-.75, -.75), (.75, -.75), (.75, .1)] + [(.75 - .55 * (1 - math.cos(t * math.pi / 2)) - .0, .1 + 1.0 * math.sin(t * math.pi / 2)) for t in [k / 12 for k in range(1, 13)]] + \
              [(.2 - .5 * math.sin(t * math.pi / 2), 1.1 + .0 * t + .15 * math.sin(t * math.pi)) for t in [k / 8 for k in range(1, 9)]] + [(-.75, .9)]
    bm = bmesh.new(); top = [bm.verts.new((x, y, .98)) for x, y in outline]; bot = [bm.verts.new((x, y, .7)) for x, y in outline]
    n = len(outline)
    for i in range(n): bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    bm.faces.new(top); bm.faces.new(bot[::-1])
    case = from_bm('case', bm, bl, rt); shade(case, True, 40)
    bm = bmesh.new(); top = [bm.verts.new((x * .96, y * .96 + .01, .981)) for x, y in outline]
    bm.faces.new(top); from_bm('soundboard', bm, mat('Soundboard', 0xc99a5a, 0, .5), rt)
    for k in range(30): stick(f'string{k}', (-.6 + k * .042, -.5, .99), (-.6 + k * .042 + .0, .2 + .7 * math.sin((k / 29) * math.pi / 2), .99), .0025, M_brass(), rt, 4)
    lid = node('lid', rt, (-.75, 0, .98))
    bm = bmesh.new(); top = [bm.verts.new((x + .75, y, .02)) for x, y in outline]; bot = [bm.verts.new((x + .75, y, 0)) for x, y in outline]
    for i in range(n): bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    bm.faces.new(top); bm.faces.new(bot[::-1])
    from_bm('lid_board', bm, bl, lid)
    lid.rotation_euler = (0, -.6, 0)
    stick('lid_prop', (.55, .3, .98), (.55, .3, 1.73), .01, bl, rt, 6)
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (0, -.6, 0))])
    for (x, y) in ((-.6, -.6), (.6, -.6), (-.3, .8)):
        lathe(f'leg{x}{y}', [(0, 0), (.06, 0), (.07, .05), (.05, .3), (.07, .65), (0, .7)], (x, y, 0), bl, rt, 16)
        lathe(f'caster{x}{y}', [(0, 0), (.035, 0), (.035, .03), (0, .03)], (x, y, -.0), M_brass(), rt, 10)
    box('keybed', (1.5, .32, .08), (0, -.9, .74), bl, rt)
    box('key_slip', (1.5, .03, .06), (0, -1.06, .76), bl, rt)
    for s in (-1, 1): box(f'cheek{s}', (.06, .32, .16), (s * .78, -.9, .78), bl, rt)
    box('fallboard', (1.5, .1, .08), (0, -.78, .86), bl, rt)
    text('brand', 'KURO', .035, (0, -.835, .85), M_brass(), rt, .002)
    W = 1.44 / 52; kb = node('keys', rt, (-.72, -.95, .79))
    melody = [12, 14, 16, 17, 19, 17, 16, 14, 12, 19, 24, 19]
    for i in range(52):
        k = node(f'wkey{i}', kb, (i * W + W / 2, 0, 0))
        box(f'white_key{i}', (W * .94, .15, .022), (0, 0, 0), mat('Ivory', 0xf7f3e8, 0, .25, coat=.5), k)
        if i in melody:
            keys = [(0, (0, 0, 0))]
            for j, mk in enumerate(melody):
                if mk == i:
                    t = .25 + j * .35; keys += [(t - .02, (0, 0, 0)), (t, (-.06, 0, 0)), (t + .25, (-.06, 0, 0)), (t + .3, (0, 0, 0))]
            keys.append((4.6, (0, 0, 0))); keys.sort(key=lambda kv: kv[0])
            clip(k, 'play', 'rotation_euler', keys)
        if i % 7 not in (2, 6) and i < 51:
            box(f'black_key{i}', (W * .55, .09, .025), ((i + 1) * W, .03, .02), mat('Ebony', 0x111111, 0, .2, coat=.6), kb)
    box('music_desk', (.7, .03, .26), (0, -.72, 1.1), bl, rt).rotation_euler = (-.25, 0, 0)
    box('sheet_music', (.4, .005, .24), (0, -.74, 1.11), mat('Sheet', 0xf8f6ee, 0, .8), rt).rotation_euler = (-.25, 0, 0)
    box('bench', (.8, .35, .06), (0, -1.45, .5), bl, rt, bev=.01)
    box('bench_cushion', (.78, .33, .05), (0, -1.45, .55), mat('Velvet', 0x1a1a1a, 0, .95), rt, bev=.015)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'bench_leg{sx}{sy}', (.04, .04, .47), (sx * .35, -1.45 + sy * .14, .235), bl, rt)
    for k in range(3): cyl(f'pedal{k}', .012, .02, (-.05 + k * .05, -.72, .05), M_brass(), rt, 8, rot=(math.pi / 2, 0, 0)) if False else box(f'pedal{k}', (.035, .1, .01), (-.06 + k * .06, -.68, .06), M_brass(), rt)
    box('pedal_lyre', (.2, .04, .62), (0, -.62, .4), bl, rt)
    rest(4.6)

# ------------------------------------------------------------ acoustic guitar on a stand: strings vibrate on strum ('strum')
def guitar(rt):
    g = node('guitar', rt, (0, 0, .08), (-.2, 0, 0))
    def body_profile(t): return .19 + .06 * math.cos(t * 2 * math.pi) if True else 0
    def hw(z):  # half-width of a figure-8 body, z in [0, .58]
        lo = math.sqrt(max(0, .2 ** 2 - (z - .2) ** 2)); up = math.sqrt(max(0, .15 ** 2 - (z - .45) ** 2))
        return max(lo, up, .11 if .2 < z < .45 else 0)
    zs = [.58 * (1 - math.cos(math.pi * k / 30)) / 2 for k in range(31)]
    outline = [(hw(z) + .001, z) for z in zs] + [(-hw(z) - .001, z) for z in zs[::-1][1:-1]]
    bm = bmesh.new(); f = [bm.verts.new((x, -.05, z)) for x, z in outline]; b = [bm.verts.new((x, .05, z)) for x, z in outline]
    n = len(outline)
    for i in range(n): bm.faces.new((f[i], f[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(f[::-1]); bm.faces.new(b)
    o = from_bm('body', bm, mat('Spruce', 0xd8a85e, 0, .3, coat=.8), g); shade(o, True, 35)
    torus('soundhole_ring', .052, .006, (0, -.052, .42), mat('Rosette', 0x3a2a1a, 0, .4), g, 32, 4, rot=(math.pi / 2, 0, 0))
    cyl('soundhole', .045, .004, (0, -.051, .42), mat('Hole', 0x0a0806, 0, 1), g, 32, rot=(math.pi / 2, 0, 0))
    box('bridge', (.12, .015, .02), (0, -.055, .17), M_dark_wood(), g)
    box('pickguard', (.07, .002, .1), (.07, -.052, .36), mat('Pickguard', 0x2a1a10, 0, .3), g).rotation_euler = (0, .3, 0)
    box('neck', (.05, .03, .46), (0, -.04, .78), mat('Mahogany', 0x6a3a1e, 0, .5), g)
    box('fretboard', (.052, .006, .46), (0, -.058, .78), mat('Rosewood', 0x2a1a12, 0, .5), g)
    for k in range(14): box(f'fret{k}', (.052, .007, .002), (0, -.06, .57 + k * .03), mat('Nickel', 0xc8ccd0, 1, .3), g)
    box('headstock', (.07, .02, .16), (0, -.035, 1.09), mat('Mahogany', 0x6a3a1e, 0, .5), g).rotation_euler = (.2, 0, 0)
    for s in (-1, 1):
        for k in range(3): cyl(f'tuner{s}{k}', .008, .03, (s * .035, -.025, 1.04 + k * .045), mat('Nickel', 0xc8ccd0, 1, .3), g, 8, rot=(0, s * math.pi / 2, 0))
    for k in range(6):
        x = -.0175 + k * .007
        sn = node(f'string{k}', g, (x, -.064, .17))
        stick(f'string_wire{k}', (0, 0, 0), (0, 0, .85), .0008 + (5 - k) * .00015, mat('StringSteel', 0xd8dade, 1, .25), sn, 4)
        clip(sn, 'strum', 'scale', [(0, (1, 1, 1)), (.2 + k * .02, (1, 1, 1))] + [(.22 + k * .02 + j * .03, (1 + (6 - j % 6) * .5 if j % 2 else 1, 1, 1)) for j in range(12)] + [(1.5, (1, 1, 1))])
    stand = node('stand', rt)
    for s in (-1, 1): stick(f'stand_leg{s}', (s * .2, .15, 0), (0, .05, .55), .01, mat('StandBlack', 0x1a1a1a, .4, .5), stand, 6)
    stick('stand_front', (0, -.2, 0), (0, .05, .55), .01, mat('StandBlack', 0x1a1a1a, .4, .5), stand, 6)
    stick('stand_cradle', (-.15, -.06, .08), (.15, -.06, .08), .015, mat('StandFoam', 0x222222, 0, .9), stand, 8)
    rest(0)

# ------------------------------------------------------------ drum kit: kick, snare, toms, hi-hat, crash/ride; a beat ('beat')
def drum_kit(rt):
    shell = mat('DrumShell', MAG, .3, .3, coat=.8); head = mat('DrumHead', 0xf2efe8, 0, .6); chrome = M_chrome()
    box('rug', (2.6, 2.2, .01), (0, .1, .005), mat('DrumRug', 0x2a2a3a, 0, .95), rt)
    def drum(name, r, depth, loc, rot=(0, 0, 0), parent=rt):
        d = node(name, parent, loc, rot)
        cyl(f'{name}_shell', r, depth, (0, 0, -depth / 2), shell, d, 32)
        for s in (-1, 1):
            cyl(f'{name}_head{s}', r * .99, .004, (0, 0, s * depth / 2 - (.004 if s > 0 else 0)), head, d, 32)
            torus(f'{name}_hoop{s}', r, .008, (0, 0, s * depth / 2), chrome, d, 32, 4)
        for k in range(8):
            a = k * math.pi / 4
            box(f'{name}_lug{k}', (.015, .025, depth * .5), (math.cos(a) * (r + .01), math.sin(a) * (r + .01), 0), chrome, d).rotation_euler = (0, 0, a)
        return d
    kick = drum('kick', .28, .45, (0, .2, .29), (math.pi / 2, 0, 0))
    text('kick_logo', 'KURO', .1, (0, -.007, 0), M_glow('KickLogo', 0xffffff, 1), kick, .002, rot=(math.pi, 0, 0)) if False else None
    for s in (-1, 1): stick(f'kick_spur{s}', (s * .22, .05, .15), (s * .32, -.1, 0), .008, chrome, rt, 6)
    sn = drum('snare', .18, .14, (-.45, -.2, .62), (-.15, 0, 0))
    for s in (-1, 1): stick(f'snare_stand{s}', (-.45 + s * .12, -.2, 0), (-.45, -.2, .55), .008, chrome, rt, 6)
    t1 = drum('tom1', .13, .15, (-.17, .15, .82), (-.4, 0, .2))
    t2 = drum('tom2', .14, .16, (.17, .15, .82), (-.4, 0, -.2))
    ft = drum('floor_tom', .2, .3, (.6, -.1, .45))
    for k in range(3): stick(f'ft_leg{k}', (.6 + math.cos(k * 2.1) * .21, -.1 + math.sin(k * 2.1) * .21, .4), (.6 + math.cos(k * 2.1) * .28, -.1 + math.sin(k * 2.1) * .28, 0), .008, chrome, rt, 6)
    def cymbal(name, r, loc, tilt):
        stick(f'{name}_stand', (loc[0], loc[1], 0), loc, .01, chrome, rt, 6)
        for k in range(3): stick(f'{name}_tripod{k}', (loc[0], loc[1], .3), (loc[0] + math.cos(k * 2.1) * .25, loc[1] + math.sin(k * 2.1) * .25, 0), .008, chrome, rt, 6)
        c = node(name, rt, loc, (tilt, 0, 0))
        lathe(f'{name}_disc', [(0, .02), (.03, .02), (.04, .01), (r, -.01), (r, -.013), (0, .005)], (0, 0, 0), mat('Bronze', 0xd6a64a, 1, .25), c, 48)
        return c
    hh = node('hihat', rt, (-.75, .05, .85))
    stick('hh_stand', (-.75, .05, 0), (-.75, .05, .85), .01, chrome, rt, 6)
    lathe('hh_bottom', [(0, 0), (.17, -.015), (0, .01)], (0, 0, 0), mat('Bronze', 0xd6a64a, 1, .25), hh, 40)
    hht = node('hihat_top', hh, (0, 0, .03))
    lathe('hh_top', [(0, .015), (.17, 0), (0, -.01)], (0, 0, 0), mat('Bronze', 0xd6a64a, 1, .25), hht, 40)
    crash = cymbal('crash', .22, (-.55, .4, 1.2), -.35)
    ride = cymbal('ride', .26, (.65, .35, 1.1), -.3)
    st = node('throne', rt, (0, -.75, 0))
    cyl('throne_post', .02, .45, (0, 0, 0), chrome, st, 8)
    cyl('throne_seat', .17, .08, (0, 0, .45), mat('SeatBlack', 0x151515, 0, .8), st, 24)
    D = 2.0
    for t in (0, 1.0): clip(kick, 'beat', 'scale', [(0, (1, 1, 1)), (t, (1, 1, 1)), (t + .04, (1.03, 1.03, 1)), (t + .12, (1, 1, 1)), (D, (1, 1, 1))])
    for t in (.5, 1.5): clip(sn, 'beat', 'rotation_euler', [(0, (-.15, 0, 0)), (t, (-.15, 0, 0)), (t + .04, (-.2, 0, 0)), (t + .15, (-.15, 0, 0)), (D, (-.15, 0, 0))])
    clip(hht, 'beat', 'location', cyck(D, [(0, 0, .03), (0, 0, .005)] * 4))
    clip(crash, 'beat', 'rotation_euler', [(0, (-.35, 0, 0)), (.05, (-.5, .1, 0)), (.4, (-.25, -.05, 0)), (.8, (-.38, .02, 0)), (D, (-.35, 0, 0))])
    clip(ride, 'beat', 'rotation_euler', cyck(D, [(-.3, 0, 0), (-.33, .02, 0)] * 4))
    for s, (x, y, z) in ((-1, (-.35, -.45, .9)), (1, (-.1, -.45, .95))):
        sk = node(f'stick{s}', rt, (x, y, z))
        stick(f'stick_body{s}', (0, 0, 0), (0, .38, -.1), .007, M_wood(), sk, 8)
        clip(sk, 'beat', 'rotation_euler', cyck(D / 4, [(.0, 0, 0), (.45 * (1 if s < 0 else .7), 0, 0)]))
    rest(0)

# ------------------------------------------------------------ violin + bow on a music stand, bow strokes ('bow')
def violin(rt):
    st = node('music_stand', rt)
    stick('ms_post', (0, .3, 0), (0, .3, 1.1), .012, mat('StandBlack', 0x1a1a1a, .4, .5), st, 8)
    for k in range(3): stick(f'ms_leg{k}', (0, .3, .2), (math.cos(k * 2.1) * .25, .3 + math.sin(k * 2.1) * .25, 0), .01, mat('StandBlack', 0x1a1a1a, .4, .5), st, 6)
    box('ms_desk', (.5, .02, .34), (0, .3, 1.25), mat('StandBlack', 0x1a1a1a, .4, .5), st).rotation_euler = (-.3, 0, 0)
    box('ms_sheet', (.42, .005, .3), (0, .285, 1.26), mat('Sheet', 0xf8f6ee, 0, .8), st).rotation_euler = (-.3, 0, 0)
    for k in range(5): box(f'staff{k}', (.36, .006, .002), (0, .282 - k * .0005, 1.34 - k * .012), mat('Ink', 0x222222, 0, .7), st).rotation_euler = (-.3, 0, 0)
    v = node('violin', rt, (0, -.1, 1.0), (-.9, 0, .2))
    vw = mat('ViolinVarnish', 0xb5541e, .1, .25, coat=1)
    outline = []
    for k in range(48):
        a = 2 * math.pi * k / 48; c = math.cos(a)
        r = (.105 if c < 0 else .085) - .035 * math.exp(-((math.sin(a) ** 2 - 1) ** 2) * 0 - (c * 1.0) ** 2 * 6)
        outline.append((math.sin(a) * r, .18 * c))
    for side, y in (('top', -.02), ('back', .02)):
        bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, z in outline]; bm.faces.new(vs if side == 'back' else vs[::-1])
        from_bm(f'{side}_plate', bm, vw, v)
    bm = bmesh.new(); f = [bm.verts.new((x, -.02, z)) for x, z in outline]; b = [bm.verts.new((x, .02, z)) for x, z in outline]
    for i in range(48): bm.faces.new((f[i], f[(i + 1) % 48], b[(i + 1) % 48], b[i]))
    from_bm('ribs', bm, vw, v)
    for s in (-1, 1):
        tube(f'f_hole{s}', [(s * .035, -.021, .05), (s * .03, -.021, 0), (s * .04, -.021, -.05)], .003, mat('Hole', 0x0a0806, 0, 1), v, 4)
    box('fingerboard', (.03, .01, .26), (0, -.03, .24), mat('Ebony', 0x111111, 0, .2, coat=.6), v)
    box('neck', (.025, .02, .12), (0, -.015, .25), vw, v)
    cyl('scroll', .022, .025, (-.0125, -.015, .37), vw, v, 16, rot=(0, math.pi / 2, 0))
    box('pegbox', (.02, .025, .06), (0, -.015, .33), vw, v)
    box('bridge', (.05, .004, .025), (0, -.032, -.03), mat('Maple', 0xe8cfa0, 0, .5), v)
    box('tailpiece', (.035, .006, .08), (0, -.026, -.12), mat('Ebony', 0x111111, 0, .2, coat=.6), v)
    sphere('chinrest', .03, (.03, -.025, -.16), mat('Ebony', 0x111111, 0, .2, coat=.6), v, 12, 6, (1, .4, .8))
    for k in range(4): stick(f'vstring{k}', (-.009 + k * .006, -.036, -.1), (-.006 + k * .004, -.036, .33), .0007, mat('StringSteel', 0xd8dade, 1, .25), v, 4)
    bw = node('bow', v, (0, -.06, -.03))
    stick('bow_stick', (-.35, 0, 0), (.35, 0, 0), .004, M_dark_wood(), bw, 6)
    stick('bow_hair', (-.33, -.008, -.012), (.33, -.008, -.012), .002, mat('BowHair', 0xf6f2e6, 0, .7), bw, 4)
    box('frog', (.04, .012, .025), (-.33, -.005, -.01), mat('Ebony', 0x111111, 0, .2, coat=.6), bw)
    clip(bw, 'bow', 'location', cyck(2.0, [(-.25, -.06, -.03), (.25, -.06, -.03)]))
    rest(0)

# ------------------------------------------------------------ DJ deck: 2 turntables + mixer, platters spin, crossfader slides ('spin')
def dj_deck(rt):
    box('booth', (1.6, .7, .95), (0, 0, .475), mat('Booth', 0x15151a, .2, .5), rt, bev=.02)
    box('booth_front', (1.6, .02, .5), (0, -.36, .5), M_glow('BoothLED', TEAL, 1.5), rt)
    for k in range(8): box(f'led_bar{k}', (.12, .025, .4), (-.7 + k * .2, -.365, .5), M_glow('BoothMag', MAG, 3), rt)
    for s in (-1, 1):
        tt = node(f'turntable{s}', rt, (s * .5, 0, .95))
        box(f'tt_base{s}', (.45, .36, .06), (0, 0, .03), mat('TTBase', 0x2a2a2e, .5, .4), tt, bev=.01)
        pl = node(f'platter{s}', tt, (-.04, 0, .065))
        cyl(f'platter_disc{s}', .15, .015, (0, 0, 0), M_chrome(), pl, 48)
        cyl(f'vinyl{s}', .148, .004, (0, 0, .015), mat('Vinyl', 0x0a0a0c, 0, .25, coat=.8), pl, 48)
        cyl(f'label{s}', .045, .005, (0, 0, .016), mat(f'Label{s}', MAG if s > 0 else TEAL, 0, .5), pl, 24)
        box(f'label_mark{s}', (.04, .008, .0055), (.015, 0, .0165), mat('LabelWhite', 0xffffff, 0, .5), pl)
        clip(pl, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (1.8, (0, 0, -2 * math.pi))], linear=True)
        arm = node(f'tonearm{s}', tt, (.17, .13, .08))
        cyl(f'arm_pivot{s}', .02, .03, (0, 0, -.02), M_chrome(), arm, 12)
        stick(f'arm_tube{s}', (0, 0, .015), (-.1, -.18, .015), .004, M_chrome(), arm, 6)
        box(f'cartridge{s}', (.02, .03, .015), (-.105, -.19, .01), mat('Cart', 0x111111, 0, .5), arm)
        arm.rotation_euler = (0, 0, .15)
    mx = node('mixer', rt, (0, 0, .95))
    box('mixer_body', (.32, .36, .07), (0, 0, .035), mat('Mixer', 0x1d1d22, .4, .4), mx, bev=.008)
    for c in range(3):
        for r in range(4): cyl(f'knob{c}{r}', .012, .02, (-.08 + c * .08, .12 - r * .05, .07), mat('Knob', 0x444444, .3, .5), mx, 12)
    for c in range(2): box(f'channel_fader{c}', (.012, .03, .02), (-.04 + c * .08, -.08, .075), mat('FaderCap', 0xeeeeee, 0, .5), mx)
    xf = node('crossfader', mx, (0, -.14, .075))
    box('xf_cap', (.03, .015, .02), (0, 0, 0), mat('FaderCap', 0xeeeeee, 0, .5), xf)
    clip(xf, 'spin', 'location', cyck(1.8, [(-.06, -.14, .075), (.06, -.14, .075)]))
    for c in range(2):
        vu = node(f'vu{c}', mx, (-.13 + c * .26, .05, .075))
        box(f'vu_bar{c}', (.01, .1, .004), (0, .05, 0), M_glow('VU', 0x5aff7a, 4), vu)
        clip(vu, 'spin', 'scale', cyck(.45, [(1, .3, 1), (1, 1, 1), (1, .6, 1)]))
    lap = node('laptop', rt, (0, .25, .95))
    box('lap_base', (.32, .22, .015), (0, 0, .0075), mat('Alu', 0xc8ccd2, .8, .3), lap)
    box('lap_screen', (.32, .01, .21), (0, .11, .11), mat('Alu', 0xc8ccd2, .8, .3), lap).rotation_euler = (-.25, 0, 0)
    box('lap_display', (.3, .002, .19), (0, .102, .11), M_glow('Display', 0x3050ff, 1.5), lap).rotation_euler = (-.25, 0, 0)
    rest(0)

# ------------------------------------------------------------ speaker stack: 4 cabinets, woofers pump to the beat ('pump')
def speaker_stack(rt):
    cab = mat('Cabinet', 0x1a1a1c, 0, .85); grill = mat('Grill', 0x2a2a2e, .4, .6)
    for i, (w, h, z, x) in enumerate(((.7, .7, .35, -.4), (.7, .7, .35, .4), (.6, .5, .95, -.4), (.6, .5, .95, .4), (1.3, .35, 1.375, 0))):
        box(f'cab{i}', (w, .55, h), (x, 0, z), cab, rt, bev=.015)
        for cx in ((-.1, .1) if w > 1 else (0,)):
            for k in range(2 if w > 1 else 1):
                pass
        if i < 2:
            wf = node(f'woofer{i}', rt, (x, -.28, z))
            torus(f'woofer_surround{i}', .25, .025, (0, 0, 0), mat('Rubber', 0x111111, 0, .9), wf, 40, 8, rot=(math.pi / 2, 0, 0))
            lathe(f'woofer_cone{i}', [(0, -.04), (.07, -.04), (.25, .0)], (0, 0, 0), mat('Cone', 0x222224, 0, .7), wf, 40).rotation_euler = (math.pi / 2, 0, 0)
            sphere(f'dust_cap{i}', .07, (0, .02, 0), mat('DustCap', 0x333336, .2, .4), wf, 16, 8, (1, .4, 1))
            clip(wf, 'pump', 'location', cyck(.5, [(x, -.28, z), (x, -.31, z), (x, -.28, z), (x, -.285, z)]))
        elif i < 4:
            for k in range(2):
                tw = node(f'mid{i}{k}', rt, (x + (k - .5) * .26, -.28, z))
                torus(f'mid_ring{i}{k}', .1, .012, (0, 0, 0), mat('Rubber', 0x111111, 0, .9), tw, 24, 6, rot=(math.pi / 2, 0, 0))
                lathe(f'mid_cone{i}{k}', [(0, -.02), (.03, -.02), (.1, 0)], (0, 0, 0), mat('Cone', 0x222224, 0, .7), tw, 24).rotation_euler = (math.pi / 2, 0, 0)
                clip(tw, 'pump', 'location', cyck(.25, [(x + (k - .5) * .26, -.28, z), (x + (k - .5) * .26, -.29, z)]))
        else:
            for k in range(3):
                box(f'horn{k}', (.3, .02, .18), (-.4 + k * .4, -.28, z), mat('HornMouth', 0x0c0c0e, 0, .8), rt, bev=.01)
                sphere(f'tweeter{k}', .03, (-.4 + k * .4, -.29, z), M_chrome(), rt, 12, 8, (1, .4, 1))
        for sx in (-1, 1):
            for sz in (-1, 1): sphere(f'corner{i}{sx}{sz}', .025, (x + sx * (w / 2 - .01), -.27, z + sz * (h / 2 - .01)), M_chrome(), rt, 8, 6)
    text('stack_logo', 'KURO', .07, (0, -.282, 1.5), M_glow('LogoTeal', TEAL, 4), rt, .003)
    rest(0)

# ------------------------------------------------------------ saxophone on a stand, sways ('sway') and keys pulse
def saxophone(rt):
    br = mat('SaxBrass', 0xd8a53a, 1, .22)
    sx = node('sax', rt, (0, 0, .1))
    pts = [Vector((0, 0, .95)), Vector((0, -.02, .85)), Vector((0, 0, .7)), Vector((0, .0, .5)), Vector((0, .02, .3)), Vector((0, .07, .14)), Vector((0, .17, .1)), Vector((0, .25, .18)), Vector((0, .28, .35))]
    rads = [.012, .016, .025, .033, .042, .05, .058, .066, .07]
    for i in range(len(pts) - 1):
        cyl_ = stick(f'body_seg{i}', pts[i], pts[i + 1], rads[i], br, sx, 20)
        if hasattr(cyl_, 'data'): pass
    lathe('bell', [(.07, 0), (.08, .05), (.1, .1), (.13, .13), (.135, .14), (.0, .14)], (0, .28, .35), br, sx, 32, close_top=False)
    torus('bell_rim', .135, .006, (0, .28, .49), br, sx, 32, 6)
    stick('neck', (0, 0, .95), (0, -.12, 1.08), .011, br, sx, 12)
    stick('mouthpiece', (0, -.12, 1.08), (0, -.2, 1.1), .012, mat('Mouthpiece', 0x111111, 0, .3), sx, 12)
    keys = node('keys', sx)
    for k in range(9):
        p = pts[2] + (pts[5] - pts[2]) * (k / 8)
        cyl(f'key{k}', .018, .008, tuple(p + Vector((0, -rads[3] - .005, 0))), mat('KeyPearl', 0xf4f0e4, .2, .3), keys, 16, rot=(math.pi / 2, 0, 0))
        stick(f'key_rod{k}', p + Vector((.02, -.03, 0)), p + Vector((.02, -.03, .05)), .003, br, keys, 4)
    clip(keys, 'sway', 'scale', cyck(.5, [(1, 1, 1), (1, .9, 1)]))
    clip(sx, 'sway', 'rotation_euler', cyck(3, [(0, .08, 0), (.05, -.06, 0)]))
    stand = node('stand', rt)
    for k in range(3): stick(f'stand_leg{k}', (0, .1, .2), (math.cos(k * 2.1) * .25, .1 + math.sin(k * 2.1) * .25, 0), .01, mat('StandBlack', 0x1a1a1a, .4, .5), stand, 6)
    stick('stand_post', (0, .1, 0), (0, .1, .5), .01, mat('StandBlack', 0x1a1a1a, .4, .5), stand, 6)
    rest(0)

# ------------------------------------------------------------ metronome: pyramid wooden case, pendulum ticks ('tick')
def metronome(rt):
    w = mat('MetroWood', 0x6a3a1e, 0, .35, coat=.6)
    bm = bmesh.new()
    b = [bm.verts.new(v) for v in ((-.12, -.09, 0), (.12, -.09, 0), (.12, .09, 0), (-.12, .09, 0))]
    t = [bm.verts.new(v) for v in ((-.035, -.03, .38), (.035, -.03, .38), (.035, .03, .38), (-.035, .03, .38))]
    for i in range(4): bm.faces.new((b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i]))
    bm.faces.new(b[::-1]); bm.faces.new(t)
    from_bm('case', bm, w, rt)
    box('cap', (.09, .075, .02), (0, 0, .39), w, rt, bev=.005)
    bm = bmesh.new(); f = [bm.verts.new(v) for v in ((-.075, -.0751, .04), (.075, -.0751, .04), (.026, -.0751, .33), (-.026, -.0751, .33))]
    bm.faces.new(f[::-1]); from_bm('face_panel', bm, mat('FaceCream', 0xefe4c8, 0, .5), rt)
    for k in range(10): box(f'scale_tick{k}', (.016, .002, .002), (.035, -.076, .12 + k * .02), mat('Ink', 0x222222, 0, .7), rt)
    pd = node('pendulum', rt, (0, -.08, .06))
    stick('rod', (0, 0, 0), (0, 0, .34), .003, M_chrome(), pd, 6)
    box('weight', (.03, .015, .03), (0, -.004, .22), M_brass(), pd, bev=.004)
    clip(pd, 'tick', 'rotation_euler', cyck(1.0, [(0, .35, 0), (0, -.35, 0)]))
    cyl('wind_key', .012, .04, (.12, 0, .1), M_brass(), rt, 8, rot=(0, math.pi / 2, 0))
    rest(0)

# ------------------------------------------------------------ gramophone: brass horn, spinning 78 record, crank ('play')
def gramophone(rt):
    box('cabinet', (.45, .45, .2), (0, 0, .1), mat('GramWood', 0x6a3a1e, 0, .35, coat=.6), rt, bev=.01)
    for s in (-1, 1): box(f'trim{s}', (.46, .005, .03), (0, s * .226, .18), M_brass(), rt)
    rec = node('record', rt, (0, 0, .2))
    cyl('turntable', .17, .01, (0, 0, 0), mat('Felt', 0x2a5a2a, 0, .95), rec, 40)
    cyl('disc78', .16, .004, (0, 0, .01), mat('Shellac', 0x0a0a0c, 0, .2, coat=.8), rec, 40)
    cyl('disc_label', .045, .005, (0, 0, .011), mat('LabelRed', 0xb82a2a, 0, .5), rec, 24)
    box('disc_mark', (.04, .008, .0055), (.015, 0, .0115), mat('LabelWhite', 0xffffff, 0, .5), rec)
    clip(rec, 'play', 'rotation_euler', [(0, (0, 0, 0)), (.77, (0, 0, -2 * math.pi))], linear=True)
    cr = node('crank', rt, (.23, 0, .1))
    stick('crank_arm', (0, 0, 0), (.05, 0, .07), .006, M_brass(), cr, 6)
    cyl('crank_knob', .012, .03, (.05, 0, .07), M_dark_wood(), cr, 8, rot=(0, math.pi / 2, 0))
    clip(cr, 'play', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (2 * math.pi, 0, 0))], linear=True)
    stick('horn_support', (.15, .15, .2), (.15, .15, .32), .012, M_brass(), rt, 8)
    stick('tone_arm', (.15, .15, .32), (.03, .03, .24), .01, M_brass(), rt, 8)
    hn = node('horn', rt, (.15, .15, .32))
    pts = [Vector((0, 0, 0)), Vector((0, .04, .12)), Vector((0, .1, .28)), Vector((0, .2, .42))]
    stick('horn_throat', pts[0], pts[1], .02, M_brass(), hn, 16)
    stick('horn_mid', pts[1], pts[2], .035, M_brass(), hn, 16)
    hb = lathe('horn_bell', [(.04, 0), (.06, .06), (.12, .14), (.24, .22), (.3, .25)], (0, 0, 0), M_brass(), hn, 12, close_top=False, close_bot=False)
    hb.location = tuple(pts[2]); hb.rotation_euler = (-.6, 0, 0)
    for k in range(12):
        a = k * math.pi / 6
        stick(f'horn_rib{k}', pts[2] + Vector((math.cos(a) * .04, 0, math.sin(a) * .04)), pts[2] + Vector((math.cos(a) * .3, .2, math.sin(a) * .3 * .7 + .12)), .003, mat('BrassDark', 0xa8823a, 1, .3), hn, 4) if False else None
    clip(hn, 'play', 'scale', cyck(.5, [(1, 1, 1), (1.01, 1.01, 1.01)]))
    rest(0)

# ------------------------------------------------------------ xylophone: rainbow bars on a frame, mallets play a scale ('play')
def xylophone(rt):
    cols = [0xe63946, 0xf3722c, 0xf9c74f, 0x90be6d, 0x43aa8b, 0x4d96ff, 0x9b5de5, 0xf15bb5]
    fr = M_dark_wood()
    for s in (-1, 1): box(f'rail{s}', (.9, .03, .04), (0, s * (.08 + (.03 if s > 0 else .07)), .3), fr, rt).rotation_euler = (0, 0, s * .06)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'leg{sx}{sy}', (sx * .4, sy * .12, .3), (sx * .45, sy * .2, 0), .015, fr, rt, 8)
    bars = []
    for k in range(8):
        L = .3 - k * .022; x = -.35 + k * .1
        b = node(f'bar{k}', rt, (x, .01 - k * .004, .33))
        box(f'bar_body{k}', (.08, L, .02), (0, 0, 0), mat(f'Bar{k}', cols[k], .3, .3, coat=.6), b, bev=.004)
        for s in (-1, 1): sphere(f'bar_nail{k}{s}', .006, (0, s * L * .35, .011), M_chrome(), b, 6, 4)
        t = .2 + k * .3
        clip(b, 'play', 'location', [(0, (x, .01 - k * .004, .33)), (t, (x, .01 - k * .004, .33)), (t + .03, (x, .01 - k * .004, .325)), (t + .15, (x, .01 - k * .004, .33)), (2.8, (x, .01 - k * .004, .33))])
        bars.append((x, t))
    for s in (0, 1):
        m = node(f'mallet{s}', rt, (0, -.4, .5))
        stick(f'mallet_stick{s}', (0, 0, 0), (0, .35, -.1), .005, M_wood(), m, 6)
        sphere(f'mallet_head{s}', .02, (0, .36, -.105), mat('MalletRed', 0xd62020, 0, .6), m, 12, 8)
        keys = []
        for k, (x, t) in enumerate(bars):
            if k % 2 != s: continue
            keys += [(t - .15, (x, -.4, .55)), (t, (x, -.4, .45))]
        keys = [(0, keys[0][1])] + keys + [(2.8, keys[0][1])]
        clip(m, 'play', 'location', keys)
    rest(0)

# ------------------------------------------------------------ conductor podium & baton, sheet stand; baton beats 4/4 ('conduct')
def conductor(rt):
    box('podium', (.9, .9, .2), (0, 0, .1), mat('PodiumRed', 0x8a1f2a, 0, .8), rt, bev=.02)
    box('podium_trim', (.92, .92, .03), (0, 0, .2), M_brass(), rt)
    for k in range(3): stick(f'rail_post{k}', ((k - 1) * .4, .42, .2), ((k - 1) * .4, .42, 1.15), .015, M_brass(), rt, 8)
    stick('rail_top', (-.4, .42, 1.15), (.4, .42, 1.15), .015, M_brass(), rt, 8)
    st = node('score_stand', rt, (0, -.65, 0))
    stick('score_post', (0, 0, 0), (0, 0, 1.0), .02, mat('StandBlack', 0x1a1a1a, .4, .5), st, 8)
    box('score_desk', (.6, .04, .4), (0, 0, 1.15), mat('StandBlack', 0x1a1a1a, .4, .5), st).rotation_euler = (-.5, 0, 0)
    box('score_book', (.5, .02, .34), (0, .02, 1.17), mat('Sheet', 0xf8f6ee, 0, .8), st).rotation_euler = (-.5, 0, 0)
    bt = node('baton_hand', rt, (.25, -.35, 1.45))
    sphere('glove_hand', .045, (0, 0, 0), mat('GloveWhite', 0xf8f8f8, 0, .6), bt, 12, 8, (1, 1.2, .8))
    stick('baton', (0, -.02, 0), (0, -.42, .08), .004, mat('BatonWhite', 0xfafafa, 0, .4), bt, 6)
    sphere('baton_cork', .012, (0, -.03, 0), mat('Cork', 0xb98a55, 0, .95), bt, 8, 6)
    pts = [(.25, -.35, 1.45), (.25, -.35, 1.2), (.05, -.35, 1.3), (.45, -.35, 1.3), (.25, -.35, 1.55)]
    clip(bt, 'conduct', 'location', [(i * .5, pts[i % 5] if i < 4 else pts[4]) for i in range(5)] + [(2.0, pts[0])])
    clip(bt, 'conduct', 'rotation_euler', cyck(.5, [(.2, 0, 0), (-.15, 0, 0)]))
    rest(0)

# ------------------------------------------------------------ floating music notes FX ('float'): notes rise, sway and fade
def music_notes(rt):
    cols = [MAG, TEAL, 0xffd23f, 0xffffff]
    for k in range(10):
        g = node(f'note{k}', rt, ((k % 5 - 2) * .25, 0, 0))
        m = M_glow(f'NoteGlow{k % 4}', cols[k % 4], 3)
        kind = k % 3
        sphere(f'note_head{k}', .045, (0, 0, 0), m, g, 16, 8, (1.3, .5, 1)).rotation_euler = (0, -.4, 0)
        box(f'note_stem{k}', (.008, .008, .2), (.05, 0, .1), m, g)
        if kind == 1:
            box(f'note_flag{k}', (.05, .008, .03), (.075, 0, .18), m, g).rotation_euler = (0, .5, 0)
        if kind == 2:
            sphere(f'note_head2{k}', .045, (.16, 0, .04), m, g, 16, 8, (1.3, .5, 1)).rotation_euler = (0, -.4, 0)
            box(f'note_stem2{k}', (.008, .008, .2), (.21, 0, .14), m, g)
            box(f'note_beam{k}', (.17, .008, .03), (.13, 0, .23), m, g).rotation_euler = (0, -.25, 0)
        D = 4.0; ph = k / 10
        x0 = (k % 5 - 2) * .25
        keys = []
        for j in range(9):
            t = j / 8; u = (t + ph) % 1
            keys.append((t * D, (x0 + .08 * math.sin(u * 2 * math.pi * 2), 0, u * 1.6)))
        clip(g, 'float', 'location', keys, linear=True)
        sc = []
        for j in range(9):
            t = j / 8; u = (t + ph) % 1; s = min(1, u * 6, (1 - u) * 6) + .001
            sc.append((t * D, (s, s, s)))
        clip(g, 'float', 'scale', sc, linear=True)
        g.location = keys[0][1]; g.scale = sc[0][1]
    rest(1)
music_notes.keep_origin = True

ASSETS = {'ka_grand_piano': grand_piano, 'ka_guitar': guitar, 'ka_drum_kit': drum_kit, 'ka_violin': violin, 'ka_dj_deck': dj_deck,
          'ka_speaker_stack': speaker_stack, 'ka_saxophone': saxophone, 'ka_metronome': metronome, 'ka_gramophone': gramophone,
          'ka_xylophone': xylophone, 'ka_conductor': conductor, 'ka_music_notes': music_notes}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
