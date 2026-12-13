"""Batch 49: sports & fitness set pieces with motion: soccer goal (shot into net), boxing bag, bowling lane (strike),
golf green (putt), skateboard (ollie), tennis court net & ball, swimming pool, scoreboard, hurdles, barbell (lift),
dumbbell rack, trampoline (bounce).  run: python3 a_sports.py [name ...]"""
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
def M_white(): return mat('PaintWhite', 0xf4f4f2, 0, .5)
def soccer_ball(name, r, parent, loc=(0, 0, 0)):
    g = node(name, parent, loc)
    sphere(f'{name}_white', r, (0, 0, 0), mat('BallWhite', 0xf6f6f4, 0, .45), g, 24, 12)
    phi = (1 + 5 ** .5) / 2
    for v in [(0, 1, phi), (0, -1, phi), (0, 1, -phi), (0, -1, -phi), (1, phi, 0), (-1, phi, 0), (1, -phi, 0), (-1, -phi, 0), (phi, 0, 1), (-phi, 0, 1), (phi, 0, -1), (-phi, 0, -1)]:
        d = Vector(v).normalized()
        o = cyl(f'{name}_pent{v}', r * .33, r * .06, tuple(d * r * .97), mat('BallBlack', 0x1a1a1a, 0, .45), g, 5)
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    return g
def net_grid(name, w, h, nx, nz, loc, parent, rot=(0, 0, 0), m=None):
    g = node(name, parent, loc, rot); m = m or mat('Net', 0xf2f2f2, 0, .6)
    for i in range(nx + 1): stick(f'{name}_v{i}', (-w / 2 + w * i / nx, 0, 0), (-w / 2 + w * i / nx, 0, h), .005, m, g, 4)
    for j in range(nz + 1): stick(f'{name}_h{j}', (-w / 2, 0, h * j / nz), (w / 2, 0, h * j / nz), .005, m, g, 4)
    return g

# ------------------------------------------------------------ soccer goal: ball shot into the net, net bulges ('shoot')
def soccer_goal(rt):
    lathe('turf', [(0, .01), (4.0, .01), (4.0, 0), (0, 0)], (0, 0, 0), mat('Turf', 0x3f8f3a, 0, .9), rt, 6)
    box('goal_line', (7.4, .1, .012), (0, 0, .01), M_white(), rt)
    box('box_line', (5, .1, .012), (0, -2.5, .01), M_white(), rt)
    for s in (-1, 1): box(f'box_side{s}', (.1, 2.5, .012), (s * 2.5, -1.25, .01), M_white(), rt)
    post = M_white()
    for s in (-1, 1):
        cyl(f'post{s}', .06, 2.44, (s * 3.66, 0, 0), post, rt, 16)
        stick(f'back_stay{s}', (s * 3.66, 0, 2.44), (s * 3.66, 1.8, 0), .03, post, rt, 8)
    stick('crossbar', (-3.66, 0, 2.44), (3.66, 0, 2.44), .06, post, rt, 16)
    nb = node('net_back', rt, (0, 1.8, 0))
    net_grid('back_net', 7.3, 1.4, 30, 8, (0, 0, 0), nb, (-.45, 0, 0))
    net_grid('roof_net', 7.3, 1.8, 30, 8, (0, 0, 2.44), rt, (-math.pi / 2, 0, 0))
    for s in (-1, 1): net_grid(f'side_net{s}', 1.8, 2.44, 8, 10, (s * 3.66, .9, 0), rt, (0, 0, math.pi / 2))
    clip(nb, 'shoot', 'location', [(0, (0, 1.8, 0)), (1.0, (0, 1.8, 0)), (1.15, (0, 2.3, 0)), (1.5, (0, 1.75, 0)), (1.8, (0, 1.85, 0)), (3, (0, 1.8, 0))])
    b = soccer_ball('ball', .11, rt, (1.2, -6, .11))
    clip(b, 'shoot', 'location', [(0, (1.2, -6, .11)), (.4, (1.2, -6, .11)), (1.0, (-2.4, 1.3, 1.9)), (1.3, (-2.3, 1.6, .5)), (1.7, (-2.2, 1.3, .11)), (3, (-2.2, 1.3, .11))])
    clip(b, 'shoot', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.7, (-12, 3, 0)), (3, (-13, 3, 0))])
    rest(0)

# ------------------------------------------------------------ boxing bag on chain from a ceiling beam, swings after a hit ('hit')
def boxing_bag(rt):
    box('beam', (1.2, .2, .2), (0, 0, 3.0), mat('BeamBlack', 0x222222, .5, .5), rt)
    sw = node('swing', rt, (0, 0, 2.9))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        stick(f'chain{k}', (0, 0, 0), (math.cos(a) * .17, math.sin(a) * .17, -.45), .008, mat('Steel', 0xb8bec4, 1, .25), sw, 6)
    torus('swivel', .04, .012, (0, 0, -.02), mat('Steel', 0xb8bec4, 1, .25), sw, 12, 6)
    leather = mat('BagRed', 0xa8201f, 0, .45, coat=.3)
    lathe('bag', [(0, -.45), (.18, -.45), (.19, -.5), (.19, -1.5), (.17, -1.55), (0, -1.55)], (0, 0, 0), leather, sw, 40)
    for z in (-.6, -1.4): torus(f'bag_band{z}', .19, .012, (0, 0, z), mat('BagBand', 0x1a1a1a, 0, .6), sw, 40, 6)
    text('bag_logo', 'KURO', .1, (0, -.195, -1.0), M_white(), sw, .004)
    clip(sw, 'hit', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.55, (-.35, 0, .05)), (1.0, (.25, 0, -.03)), (1.5, (-.15, 0, 0)), (2.0, (.08, 0, 0)), (2.6, (0, 0, 0))])
    rest(0)

# ------------------------------------------------------------ bowling lane end: pins, ball rolls in and scatters them ('strike')
def bowling(rt):
    lane = mat('LaneWood', 0xd9b382, 0, .15, coat=.8)
    box('lane', (1.06, 6, .05), (0, -2, .025), lane, rt)
    for i in range(12): box(f'board{i}', (.003, 6, .051), (-.53 + i * .088, -2, .025), mat('BoardLine', 0xb89060, 0, .3), rt)
    for s in (-1, 1): box(f'gutter{s}', (.24, 6, .04), (s * .65, -2, .02), mat('Gutter', 0x3a3a3e, .5, .4), rt)
    for k in range(7): extrude_shape(f'arrow{k}', [(-.025, 0), (.025, 0), (0, .07)], .002, mat('Arrow', 0x3a2a1a, 0, .5), rt).location = (-.36 + k * .12, -2.8, .052)
    box('pit_back', (1.6, .1, .8), (0, 1.3, .4), mat('PitBlack', 0x101010, 0, .9), rt)
    box('masking', (1.6, .2, .4), (0, .9, 1.0), mat('Mask', 0x2a4aa8, 0, .6), rt)
    text('mask_text', 'STRIKE', .14, (0, .79, .95), M_glow('MaskNeon', MAG, 4), rt, .004)
    pos = []
    for r in range(4):
        for c in range(r + 1): pos.append(((c - r / 2) * .3, r * .26))
    rnd = random.Random(10)
    for i, (x, y) in enumerate(pos):
        p = node(f'pin{i}', rt, (x, y, .05))
        lathe(f'pin_body{i}', [(0, 0), (.026, 0), (.055, .1), (.06, .14), (.03, .25), (.022, .28), (.035, .33), (.03, .37), (0, .38)], (0, 0, 0), mat('PinWhite', 0xf8f6f0, 0, .25, coat=.8), p, 24)
        for z in (.245, .265): torus(f'pin_stripe{i}{z}', .024 + (z - .245) * .3, .005, (0, 0, z), mat('PinRed', 0xd02020, 0, .4), p, 20, 4)
        ang = math.atan2(y + .2, x) ; d = rnd.uniform(.4, .9); tz = rnd.uniform(-2, 2)
        end = (x + math.cos(ang) * d * .8, y + .3 + rnd.uniform(.1, .5), .08)
        clip(p, 'strike', 'location', [(0, (x, y, .05)), (1.4 + y * .2, (x, y, .05)), (1.7 + y * .2, ((x + end[0]) / 2, (y + end[1]) / 2, .35)), (2.1 + y * .2, end), (4, end)])
        clip(p, 'strike', 'rotation_euler', [(0, (0, 0, 0)), (1.4 + y * .2, (0, 0, 0)), (2.1 + y * .2, (-1.57 + rnd.uniform(-.3, .3), rnd.uniform(-1, 1), tz)), (4, (-1.57, 0, tz))])
    b = node('bowling_ball', rt, (.08, -4.5, .16))
    sphere('ball_shell', .109, (0, 0, 0), mat('BallSwirl', 0x2a3ab8, .2, .1, coat=1), b, 32, 16)
    for k in range(3): cyl(f'finger_hole{k}', .013, .03, (math.cos(k * 2.1) * .03 - .0, -.1, math.sin(k * 2.1) * .03 + .03), mat('Hole', 0x050505, 0, 1), b, 10, rot=(math.pi / 2, 0, 0))
    clip(b, 'strike', 'location', [(0, (.08, -4.5, .16)), (1.4, (.02, -.12, .16)), (2.0, (-.05, 1.1, .16)), (2.01, (-.05, 1.25, -.3)), (4, (-.05, 1.25, -.3))])
    clip(b, 'strike', 'rotation_euler', [(0, (0, 0, 0)), (2.0, (-38, 0, 0)), (4, (-38, 0, 0))])
    rest(0)

# ------------------------------------------------------------ golf green: putter swing, ball rolls in the cup, flag ('putt')
def golf_green(rt):
    lathe('green', [(0, .03), (2.2, .03), (2.4, 0), (0, 0)], (0, 0, 0), mat('Green', 0x4fa84a, 0, .8), rt, 48)
    lathe('fringe', [(2.2, .035), (2.8, .02), (2.9, 0), (2.2, 0)], (0, 0, 0), mat('Fringe', 0x3a8a3a, 0, .9), rt, 48)
    lathe('cup', [(0, .02), (.054, .02), (.054, .031), (.06, .031), (.06, .0), (0, 0)], (0, .8, 0), mat('CupDark', 0x111111, 0, 1), rt, 24)
    stick('flagstick', (0, .8, .03), (0, .8, 2.1), .012, mat('FlagPole', 0xf2f2f2, 0, .4), rt, 8)
    fl = node('flag', rt, (0, .8, 1.85))
    box('flag_cloth', (.4, .005, .28), (.2, 0, .1), mat('FlagRed', 0xd62020, 0, .6, double=True), fl)
    clip(fl, 'putt', 'rotation_euler', cyck(1.2, [(0, 0, .12), (0, 0, -.12)]))
    b = node('golf_ball', rt, (0, -1.0, .051))
    sphere('golf_ball_body', .0214, (0, 0, 0), mat('GolfWhite', 0xf8f8f6, 0, .35), b, 20, 10)
    clip(b, 'putt', 'location', [(0, (0, -1.0, .051)), (.8, (0, -1.0, .051)), (1.2, (.04, -.4, .051)), (2.0, (.02, .55, .051)), (2.3, (0, .78, .051)), (2.4, (0, .8, .02)), (3.5, (0, .8, .02))])
    pt = node('putter', rt, (.06, -1.0, 0))
    stick('putter_shaft', (0, .03, .06), (.0, .03, .95), .007, mat('Steel', 0xb8bec4, 1, .25), pt, 8)
    box('putter_head', (.11, .025, .03), (0, .02, .025), mat('Steel', 0xb8bec4, 1, .25), pt, bev=.004)
    cyl('putter_grip', .013, .25, (0, .03, .72), mat('Grip', 0x1a1a1a, 0, .7), pt, 10)
    clip(pt, 'putt', 'rotation_euler', [(0, (0, 0, 0)), (.5, (.25, 0, 0)), (.8, (-.15, 0, 0)), (1.2, (-.2, 0, 0)), (3.5, (0, 0, 0))])
    rest(0)

# ------------------------------------------------------------ skateboard on a little ramp: ollie ('ollie', 'roll')
def skateboard(rt):
    box('ramp_floor', (3, 1.5, .02), (0, 0, .01), mat('Concrete', 0xa0a0a0, 0, .85), rt)
    rp = [(-1.5, 0), (-1.5, .02)] + [(-1.5 + .8 * (1 - math.cos(k / 10 * math.pi / 2)), .02 + .6 * (1 - math.sin(k / 10 * math.pi / 2 + math.pi / 2)) + .0) for k in range(11)]
    sb = node('board', rt, (.4, 0, .06))
    deck = mat('Deck', 0x2a2a2a, 0, .7); grip = mat('GripTape', 0x111111, 0, .95)
    box('deck', (.78, .2, .015), (0, 0, .06), mat('DeckWood', TEAL, 0, .5), sb, bev=.006)
    box('grip_tape', (.74, .19, .002), (0, 0, .069), grip, sb)
    for s in (-1, 1): box(f'tail{s}', (.1, .2, .015), (s * .43, 0, .075), mat('DeckWood', TEAL, 0, .5), sb, bev=.006).rotation_euler = (0, s * -.35, 0)
    for s in (-1, 1):
        box(f'truck{s}', (.05, .16, .025), (s * .27, 0, .04), mat('Steel', 0xb8bec4, 1, .25), sb)
        for t in (-1, 1):
            w = node(f'wheel{s}{t}', sb, (s * .27, t * .09, .026))
            cyl(f'wheel_body{s}{t}', .026, .03, (0, -t * .015 if t > 0 else .0, 0), mat('Urethane', 0xf2e6c8, 0, .4), w, 16, rot=(-math.pi / 2, 0, 0))
            clip(w, 'roll', 'rotation_euler', [(0, (0, 0, 0)), (1, (0, 2 * math.pi, 0))], linear=True)
    clip(sb, 'ollie', 'location', [(0, (.4, 0, .06)), (.3, (.4, 0, .06)), (.5, (.4, 0, .4)), (.8, (.4, 0, .45)), (1.1, (.4, 0, .06)), (2, (.4, 0, .06))])
    clip(sb, 'ollie', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.4, (0, .45, 0)), (.6, (0, -.1, 0)), (.9, (0, 0, 0)), (2, (0, 0, 0))])
    for s in (-1, 1): box(f'cone_marker{s}', (.04, .04, .002), (s * .9, .5, .021), mat('Mark', 0xffd23f, 0, .6), rt)
    rest(0)

# ------------------------------------------------------------ tennis net + court corner, ball rallies over the net ('rally')
def tennis_net(rt):
    box('court', (6, 6, .02), (0, 0, .01), mat('HardCourt', 0x2f6ab0, 0, .7), rt)
    box('outer', (8, 8, .015), (0, 0, .0075), mat('CourtOuter', 0x3e8a5a, 0, .8), rt)
    for x in (-2.7, 2.7): box(f'line_side{x}', (.05, 6, .022), (x, 0, .011), M_white(), rt)
    for y in (-2.9, 2.9): box(f'line_base{y}', (5.45, .05, .022), (0, y, .011), M_white(), rt)
    box('line_center', (.05, 3.6, .022), (0, 0, .011), M_white(), rt)
    for s in (-1, 1): cyl(f'net_post{s}', .04, 1.07, (s * 3.2, 0, 0), mat('PostGreen', 0x1f4a2a, .4, .5), rt, 12)
    net_grid('net', 6.4, .9, 64, 9, (0, 0, .07), rt, m=mat('NetDark', 0x1a1a1a, 0, .6))
    box('net_tape', (6.4, .02, .06), (0, 0, .98), M_white(), rt)
    b = node('tennis_ball', rt, (1, -2.5, 1))
    sphere('tball', .034, (0, 0, 0), mat('TennisYellow', 0xd9f04a, 0, .9), b, 16, 8)
    torus('tball_seam', .034, .003, (0, 0, 0), M_white(), b, 24, 4, rot=(.6, .3, 0))
    pts = [(0, (1, -2.5, 1)), (.6, (.5, -.3, 1.4)), (1.0, (.1, 1.4, .04)), (1.4, (-.3, 2.6, .9)), (2.0, (-.6, .2, 1.4)), (2.4, (-.8, -1.6, .04)), (2.8, (1, -2.5, 1))]
    clip(b, 'rally', 'location', pts)
    for k, (t, p) in enumerate(((0, (1.05, -2.7, 1)), (1.4, (-.35, 2.8, .9)))):
        r = node(f'racket{k}', rt, p, (0, 0, math.pi * k))
        torus(f'racket_frame{k}', .14, .012, (0, 0, .2), mat('RacketFrame', [MAG, TEAL][k], .3, .4), r, 32, 6, rot=(math.pi / 2, 0, 0)).scale = (1, 1, 1.25)
        stick(f'racket_handle{k}', (0, 0, -.25), (0, 0, .03), .015, mat('Grip', 0x1a1a1a, 0, .7), r, 8)
        for i in range(-4, 5): stick(f'string_v{k}{i}', (i * .028, 0, .05), (i * .028, 0, .35), .002, M_white(), r, 4)
        for j in range(-5, 6): stick(f'string_h{k}{j}', (-.12, 0, .2 + j * .028), (.12, 0, .2 + j * .028), .002, M_white(), r, 4)
        clip(r, 'rally', 'rotation_euler', [(0, (0, 0, math.pi * k)), ((t - .2) % 2.8, (0, .0, math.pi * k + .9)), (t % 2.8 + .1, (0, 0, math.pi * k - .7)), (2.8, (0, 0, math.pi * k))] if k else
             [(0, (0, 0, -.7)), (.15, (0, 0, -.7)), (2.4, (0, 0, .9)), (2.8, (0, 0, -.7))])
    rest(0)

# ------------------------------------------------------------ swimming pool lanes with rippling water, ladder & lane ropes ('ripple')
def swimming_pool(rt):
    tile = mat('PoolTile', 0xe8f0f4, 0, .3)
    dk = mat('PoolDeck', 0xd8d2c4, 0, .7)
    for s in (-1, 1):
        box(f'deck_x{s}', (8, 1.0, .2), (0, s * 2.5, -.1), dk, rt)
        box(f'deck_y{s}', (1.0, 4.0, .2), (s * 3.5, 0, -.1), dk, rt)
    box('basin', (6.0, 4.0, 1.4), (0, 0, -.7), mat('PoolBlue', 0x58b8e0, 0, .3), rt)
    for s in (-1, 1):
        box(f'coping_x{s}', (6.3, .15, .06), (0, s * 2.07, .02), tile, rt)
        box(f'coping_y{s}', (.15, 4.3, .06), (s * 3.07, 0, .02), tile, rt)
    for k in range(4): box(f'lane_mark{k}', (5.0, .12, .01), (0, -1.5 + k * 1.0, -1.39), mat('LaneMark', 0x1a3a7a, 0, .6), rt)
    wg = node('water', rt, (0, 0, -.06))
    bm = bmesh.new() if False else None
    nx, ny = 40, 26
    import bmesh as _bm
    bm = _bm.new(); vs = [[bm.verts.new((-3 + 6 * i / nx, -2 + 4 * j / ny, .012 * math.sin(i * .9) * math.cos(j * 1.1))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    w = from_bm('water_surface', bm, mat('PoolWater', 0x6fd0f0, 0, .05, transm=.8, ior=1.33, alpha=.55, coat=.5), wg); shade(w, True, 60)
    clip(wg, 'ripple', 'location', cyck(3, [(0, 0, -.06), (.08, .05, -.055), (0, .08, -.06)]))
    for k in range(3):
        y = -1 + k * 1.0
        rp = node(f'lane_rope{k}', rt, (0, y, -.05))
        for i in range(48): sphere(f'float{k}_{i}', .04, (-2.95 + i * .125, 0, 0), mat(f'Float{i % 2}', [0xd62020, 0xf4f4f2][(i // 4) % 2], 0, .5), rp, 8, 6, (1.2, 1, 1))
        clip(rp, 'ripple', 'location', cyck(2.5 + k * .3, [(0, y, -.05), (0, y, -.035)]))
    ld = node('ladder', rt, (2.4, 2.0, 0))
    for s in (-1, 1): tube(f'ladder_rail{s}', [(s * .25, .2, .9), (s * .25, -.05, 1.0), (s * .25, -.18, .7), (s * .25, -.15, -1.0)], .025, mat('Steel', 0xb8bec4, 1, .25), ld, 8)
    for k in range(3): box(f'ladder_step{k}', (.5, .08, .02), (0, -.15, -.2 - k * .3), mat('Steel', 0xb8bec4, 1, .25), ld)
    sb = node('starting_block', rt, (-3.25, .5, 0))
    box('block_base', (.4, .5, .5), (0, 0, .25), M_white(), sb)
    box('block_top', (.45, .55, .05), (0, 0, .52), mat('BlockTop', 0x2a8ab8, 0, .6), sb).rotation_euler = (0, .15, 0)
    text('block_num', '4', .2, (.2, -.26, .3), mat('Navy', 0x1a2a5a, 0, .6), sb, .005)
    rest(0)

# ------------------------------------------------------------ stadium scoreboard: digits roll, clock ticks, glowing panel ('goal')
def scoreboard(rt):
    for s in (-1, 1): box(f'leg{s}', (.25, .25, 3.0), (s * 1.6, 0, 1.5), mat('Steel', 0xb8bec4, 1, .25), rt)
    box('frame', (4.2, .4, 2.0), (0, 0, 3.9), mat('BoardBlack', 0x111214, .3, .5), rt, bev=.03)
    box('panel', (4.0, .02, 1.8), (0, -.205, 3.9), mat('Panel', 0x050608, 0, .3), rt)
    text('home', 'HOME', .22, (-1.1, -.22, 4.5), M_glow('ScoreWhite', 0xf8f8ff, 3), rt, .004)
    text('away', 'AWAY', .22, (1.1, -.22, 4.5), M_glow('ScoreWhite', 0xf8f8ff, 3), rt, .004)
    text('colon', ':', .45, (0, -.22, 3.75), M_glow('ScoreAmber', 0xffb020, 5), rt, .004)
    for side, x in (('home', -1.1), ('away', 1.1)):
        for d in range(4):
            dg = node(f'{side}_digit{d}', rt, (x, -.22, 3.55))
            text(f'{side}_num{d}', str(d if side == 'home' else 2), .75, (0, 0, 0), M_glow('ScoreAmber', 0xffb020, 5), dg, .004)
            if side == 'home':
                vis = [(0, (1, 1, 1) if d == 1 else (.001, .001, .001)), (1.0, (1, 1, 1) if d == 1 else (.001, .001, .001)), (1.01, (1, 1, 1) if d == 2 else (.001, .001, .001)), (4, (1, 1, 1) if d == 2 else (.001, .001, .001))]
            else:
                vis = [(0, (1, 1, 1) if d == 0 else (.001, .001, .001)), (4, (1, 1, 1) if d == 0 else (.001, .001, .001))]
            clip(dg, 'goal', 'scale', vis); dg.scale = vis[0][1]
    fl = node('goal_flash', rt, (0, -.23, 3.0))
    text('goal_text', 'GOAL!', .3, (0, 0, 0), M_glow('GoalMag', MAG, 8), fl, .004)
    clip(fl, 'goal', 'scale', [(0, (.001, .001, .001)), (1.0, (.001, .001, .001)), (1.2, (1.2, 1.2, 1.2)), (1.4, (1, 1, 1)), (1.7, (1.1, 1.1, 1.1)), (2.0, (1, 1, 1)), (3.5, (1, 1, 1)), (3.6, (.001, .001, .001)), (4, (.001, .001, .001))])
    for k in range(10):
        sphere(f'bulb{k}', .05, (-1.9 + k * .42, -.21, 4.85), M_glow('BulbWarm', 0xfff0c0, 6), rt, 8, 6)
    rest(2)

# ------------------------------------------------------------ track hurdles row on lanes ('topple': one hurdle knocked over)
def hurdles(rt):
    box('track', (6, 3, .02), (0, 0, .01), mat('TrackRed', 0xb4452e, 0, .85), rt)
    for k in range(4): box(f'lane_line{k}', (6, .04, .022), (0, -1.2 + k * .8, .011), M_white(), rt)
    for k in range(3): text(f'lane_num{k}', str(k + 1), .3, (-2.7, -.8 + k * .8, .023), M_white(), rt, .002, rot=(0, 0, 0))
    for row in range(3):
        for k in range(3):
            y = -.8 + row * .8; x = -1.5 + k * 1.6
            h = node(f'hurdle{row}{k}', rt, (x, y, 0), (0, 0, math.pi / 2))
            for s in (-1, 1):
                stick(f'h_leg{row}{k}{s}', (s * .38, 0, 0), (s * .38, 0, .84), .015, mat('Steel', 0xb8bec4, 1, .25), h, 8)
                stick(f'h_foot{row}{k}{s}', (s * .38, 0, .02), (s * .38, .5, .02), .018, mat('Steel', 0xb8bec4, 1, .25), h, 8)
            box(f'h_bar{row}{k}', (.8, .02, .1), (0, 0, .82), M_white(), h)
            for st in range(4): box(f'h_stripe{row}{k}{st}', (.1, .022, .1), (-.3 + st * .2, 0, .82), mat('StripeBlack', 0x111111, 0, .6), h)
            if row == 1 and k == 1:
                clip(h, 'topple', 'rotation_euler', [(0, (0, 0, math.pi / 2)), (.5, (0, 0, math.pi / 2)), (.9, (1.45, 0, math.pi / 2)), (1.1, (1.3, 0, math.pi / 2)), (1.3, (1.5, 0, math.pi / 2)), (3, (1.5, 0, math.pi / 2))])
    rest(0)

# ------------------------------------------------------------ barbell on a platform: lifted overhead and dropped ('lift')
def barbell(rt):
    box('platform', (2.6, 2.6, .05), (0, 0, .025), mat('PlatformWood', 0xb88a55, 0, .6), rt)
    for s in (-1, 1): box(f'rubber{s}', (.7, 2.6, .052), (s * .95, 0, .026), mat('Rubber', 0x1d1d1f, 0, .9), rt)
    bb = node('bar', rt, (0, 0, .275))
    cyl('bar_shaft', .014, 2.2, (-1.1, 0, 0), mat('Steel', 0xb8bec4, 1, .25), bb, 12, rot=(0, math.pi / 2, 0))
    cols = [0xd62020, 0x2a5bd6, 0xf2c14e]
    for s in (-1, 1):
        cyl(f'sleeve{s}', .025, .42, (s * .58 if s > 0 else -1.0, 0, 0), mat('Chrome', 0xdfe4ea, 1, .15), bb, 16, rot=(0, math.pi / 2, 0))
        for k in range(3):
            x = s * (.62 + k * .07)
            cyl(f'plate{s}{k}', .225 - k * .03, .055, (x - (.0275 if s > 0 else .0275), 0, 0), mat(f'Plate{k}', cols[k], 0, .5), bb, 40, rot=(0, math.pi / 2, 0))
        cyl(f'collar{s}', .04, .04, (s * .85 - .02, 0, 0), mat('Chrome', 0xdfe4ea, 1, .15), bb, 16, rot=(0, math.pi / 2, 0))
    clip(bb, 'lift', 'location', [(0, (0, 0, .275)), (.6, (0, 0, .275)), (1.1, (0, 0, 1.0)), (1.4, (0, 0, 1.45)), (1.7, (0, 0, 1.2)), (2.3, (0, 0, 2.1)), (3.6, (0, 0, 2.1)), (4.0, (0, 0, .275)), (4.15, (0, 0, .36)), (4.3, (0, 0, .275)), (5, (0, 0, .275))])
    ch = node('chalk_bowl', rt, (1.6, 1.0, 0))
    lathe('chalk_stand', [(0, 0), (.15, 0), (.04, .02), (.04, .85), (.2, .9), (.22, 1.0), (0, .95)], (0, 0, 0), mat('Steel', 0xb8bec4, 1, .25), ch, 24)
    lathe('chalk', [(0, .96), (.2, .97), (0, 1.0)], (0, 0, 0), mat('Chalk', 0xf8f8f8, 0, .95), ch, 16)
    rest(0)

# ------------------------------------------------------------ dumbbell rack with hex dumbbells, one curls up ('curl')
def dumbbell_rack(rt):
    st = mat('RackSteel', 0x2a2c30, .6, .4)
    for s in (-1, 1):
        box(f'rack_side{s}', (.06, .5, .9), (s * 1.0, 0, .45), st, rt)
    for t in range(2):
        z = .4 + t * .35; y = -.06 + t * .12
        box(f'rack_tier{t}', (2.0, .2, .04), (0, y, z), st, rt).rotation_euler = (.25, 0, 0)
        for k in range(5):
            x = -.8 + k * .4; size = .045 + (k + t * 5) * .006
            d = node(f'dumbbell{t}{k}', rt, (x, y, z + size + .02))
            stick(f'db_handle{t}{k}', (-.12, 0, 0), (.12, 0, 0), .015, mat('Chrome', 0xdfe4ea, 1, .15), d, 10)
            for s in (-1, 1): cyl(f'db_head{t}{k}{s}', size, .08 + size * .5, (s * .12 if s > 0 else -.12 - .08 - size * .5, 0, 0), mat('HexRubber', 0x1d1d1f, 0, .7), d, 6, rot=(0, math.pi / 2, 0))
            text(f'db_kg{t}{k}', str(2 + (k + t * 5) * 2), .03, (.18 + size * .3, -size * .87, 0), M_white(), d, .002)
            if t == 1 and k == 2:
                clip(d, 'curl', 'location', [(0, (x, y, z + size + .02)), (.5, (x, y - .35, z + .3)), (1.2, (x, y - .4, z + .8)), (1.8, (x, y - .4, z + .3)), (2.4, (x, y - .4, z + .8)), (3.2, (x, y, z + size + .02))])
                clip(d, 'curl', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, 0, .3)), (1.8, (0, 0, 0)), (2.4, (0, 0, .3)), (3.2, (0, 0, 0))])
    rest(0)

# ------------------------------------------------------------ trampoline: mat stretches as a ball bounces ('bounce')
def trampoline(rt):
    fr = mat('TrampFrame', 0x2a2c30, .6, .4)
    torus('frame_ring', 1.6, .04, (0, 0, .8), fr, rt, 64, 8)
    torus('pad_ring', 1.6, .12, (0, 0, .83), mat('PadBlue', 0x2a6ad6, 0, .6), rt, 64, 10).scale = (1, 1, .3)
    for k in range(6):
        a = k * math.pi / 3
        stick(f'leg{k}', (math.cos(a) * 1.6, math.sin(a) * 1.6, .8), (math.cos(a) * 1.65, math.sin(a) * 1.65, 0), .03, fr, rt, 8)
    for k in range(24):
        a = k * 2 * math.pi / 24
        stick(f'spring{k}', (math.cos(a) * 1.35, math.sin(a) * 1.35, .8), (math.cos(a) * 1.58, math.sin(a) * 1.58, .8), .012, mat('Spring', 0xc8ccd0, 1, .3), rt, 6)
    mt = node('mat', rt, (0, 0, .8))
    lathe('mat_surface', [(0, -.0), (1.35, 0)], (0, 0, 0), mat('MatBlack', 0x111111, 0, .8, double=True), mt, 48)
    clip(mt, 'bounce', 'scale', [(0, (1, 1, 1)), (.35, (1, 1, 1)), (.45, (1, 1, 1)), (.55, (1, 1, 1)), (1.2, (1, 1, 1))])
    dip = node('dip', mt)
    lathe('mat_dip', [(0, -.001), (.6, -.0005), (1.3, 0)], (0, 0, 0), mat('MatBlack', 0x111111, 0, .8, double=True), dip, 48)
    clip(dip, 'bounce', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (.6, (1, 1, 250)), (.7, (1, 1, 1)), (1.2, (1, 1, 1))])
    b = node('ball', rt, (0, 0, 2.8))
    sphere('beach_ball', .2, (0, 0, 0), mat('BallMag', MAG, 0, .4), b, 24, 12)
    for k in range(3): torus(f'ball_band{k}', .2, .012, (0, 0, 0), mat('BallWhite', 0xf6f6f4, 0, .45), b, 32, 4, rot=(0, math.pi / 2, k * math.pi / 3))
    clip(b, 'bounce', 'location', [(0, (0, 0, 2.8)), (.6, (0, 0, .6)), (1.2, (0, 0, 2.8))])
    rest(0)

swimming_pool.keep_origin = True
ASSETS = {'ka_soccer_goal': soccer_goal, 'ka_boxing_bag': boxing_bag, 'ka_bowling': bowling, 'ka_golf_green': golf_green,
          'ka_skateboard': skateboard, 'ka_tennis_net': tennis_net, 'ka_swimming_pool': swimming_pool, 'ka_scoreboard': scoreboard,
          'ka_hurdles': hurdles, 'ka_barbell': barbell, 'ka_dumbbell_rack': dumbbell_rack, 'ka_trampoline': trampoline}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
