"""Batch 47: seasonal events & mystery story props: fireworks, christmas tree, snowman, jack-o'-lantern, detective evidence board,
crystal ball, tarot spread, potion shelf, flying spell book, interrogation lamp, music box, time capsule.
run: python3 a_events.py [name ...]"""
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

# ------------------------------------------------------------ fireworks: 3 shells rise, burst into glowing star sprays ('launch')
def fireworks(rt):
    cols = [0xff3b6b, 0x38e1ff, 0xffd23f]
    rnd = random.Random(4)
    box('launch_rack', (1.2, .4, .3), (0, 0, .15), mat('RackDark', 0x2a2a2a, 0, .7), rt)
    for i, c in enumerate(cols):
        x = (i - 1) * .4; delay = i * .8; H = 6 + i * 1.2
        cyl(f'tube{i}', .07, .4, (x, 0, .3), mat('TubeRed', 0xb02a2a, 0, .6), rt, 12)
        sh = node(f'shell{i}', rt, (x, 0, .7))
        sphere(f'shell_core{i}', .06, (0, 0, 0), M_glow(f'FwCore{i}', c, 12), sh, 8, 6)
        for k in range(4): sphere(f'trail{i}{k}', .04 - k * .008, (0, 0, -.2 - k * .2), M_glow(f'FwTrail{i}', 0xffe2a8, 4), sh, 6, 4)
        T = 4.4
        clip(sh, 'launch', 'location', [(0, (x, 0, .7)), (delay, (x, 0, .7)), (delay + 1.0, (x, 0, H)), (T, (x, 0, H))])
        clip(sh, 'launch', 'scale', [(0, (1, 1, 1)), (delay + 1.0, (1, 1, 1)), (delay + 1.01, (.001, .001, .001)), (T - .01, (.001, .001, .001)), (T, (1, 1, 1))])
        bu = node(f'burst{i}', rt, (x, 0, H))
        for k in range(36):
            u = rnd.uniform(-1, 1); a = rnd.uniform(0, 2 * math.pi); v = Vector((math.sqrt(1 - u * u) * math.cos(a), math.sqrt(1 - u * u) * math.sin(a), u))
            st = node(f'star{i}_{k}', bu)
            sphere(f'star_ball{i}_{k}', .05, (0, 0, 0), M_glow(f'FwStar{i}', c, 10), st, 6, 4)
            stick(f'star_tail{i}_{k}', (0, 0, 0), tuple(-v * .35), .012, M_glow(f'FwTail{i}', c, 4), st, 4)
            end = v * 2.2 + Vector((0, 0, -.6))
            clip(st, 'launch', 'location', [(0, (0, 0, 0)), (delay + 1.0, (0, 0, 0)), (delay + 1.8, tuple(v * 1.8)), (delay + 2.6, tuple(end)), (T, tuple(end))])
            st.rotation_euler = Vector((0, 0, -1)).rotation_difference(-v).to_euler()
        clip(bu, 'launch', 'scale', [(0, (.001, .001, .001)), (delay + 1.0, (.001, .001, .001)), (delay + 1.05, (1, 1, 1)), (delay + 2.5, (1, 1, 1)), (delay + 2.6, (.001, .001, .001)), (T, (.001, .001, .001))])
    rest(2.8)

# ------------------------------------------------------------ christmas tree: layered boughs, baubles, star, light strand ('twinkle')
def christmas_tree(rt):
    lathe('pot', [(0, 0), (.32, 0), (.38, .45), (0, .45)], (0, 0, 0), mat('PotRed', 0xa8232a, 0, .4, coat=.4), rt, 32)
    cyl('trunk', .08, .4, (0, 0, .45), M_dark_wood(), rt, 12)
    green = mat('Fir', 0x1d5a3a, 0, .8); rnd = random.Random(12)
    for k in range(6):
        z = .75 + k * .38; r = 1.0 - k * .15
        lathe(f'bough{k}', [(0, .55), (r * .3, .45), (r, 0), (r * .85, -.05), (0, 0)], (0, 0, z), green, rt, 24)
        for j in range(int(10 - k)):
            a = j * 2 * math.pi / (10 - k) + k
            sphere(f'needle_tuft{k}{j}', .12, (math.cos(a) * r * .85, math.sin(a) * r * .85, z + .02), green, rt, 8, 4, (1.4, 1.4, .5))
    for k in range(26):
        t = rnd.random(); z = .8 + t * 2.0; r = (1 - t * .8) * .85; a = rnd.uniform(0, 2 * math.pi)
        c = [0xd9232f, 0xf2c14e, 0x3a7bd5, 0xe8e8e8][k % 4]
        sphere(f'bauble{k}', .06, (math.cos(a) * r, math.sin(a) * r, z), mat(f'Bauble{c:x}', c, .7, .2), rt, 12, 8)
    lg = node('lights', rt)
    pts = []
    for i in range(90):
        t = i / 89; z = .85 + t * 2.1; r = (1 - t * .78) * .92; a = t * 5.5 * 2 * math.pi
        pts.append((math.cos(a) * r, math.sin(a) * r, z))
    tube('light_wire', pts, .006, mat('Wire', 0x1a3a1a, 0, .6), lg, 4)
    for b in range(2):
        g = node(f'bulbs{b}', lg)
        for i in range(b, 90, 4):
            sphere(f'bulb{b}_{i}', .025, pts[i], M_glow(f'Bulb{b}', [0xffd98a, 0xff7a7a][b], 6), g, 6, 4)
        clip(g, 'twinkle', 'scale', cyck(1.2, [(1, 1, 1), (.4, .4, .4)] if b else [(.4, .4, .4), (1, 1, 1)]))
    sp = node('star', rt, (0, 0, 3.25))
    pts2 = [(math.cos(math.pi / 2 + k * math.pi / 5) * (.22 if k % 2 == 0 else .09), math.sin(math.pi / 2 + k * math.pi / 5) * (.22 if k % 2 == 0 else .09)) for k in range(10)]
    st = extrude_shape('star_shape', pts2, .05, M_glow('StarGold', 0xffcf3a, 4), sp)
    clip(sp, 'twinkle', 'rotation_euler', [(0, (0, 0, 0)), (6, (0, 0, 2 * math.pi))], linear=True)
    for k in range(3):
        c = [0x2f7bd6, 0xd9232f, 0x2ea86b][k]
        box(f'gift{k}', (.35, .3, .28), (-.6 + k * .55, -.6 + (k % 2) * .2, .14), mat(f'Gift{c:x}', c, 0, .5), rt, bev=.01)
        box(f'ribbon_a{k}', (.36, .05, .29), (-.6 + k * .55, -.6 + (k % 2) * .2, .14), mat('RibbonGold', 0xf2c14e, .5, .3), rt)
        box(f'ribbon_b{k}', (.05, .31, .29), (-.6 + k * .55, -.6 + (k % 2) * .2, .14), mat('RibbonGold', 0xf2c14e, .5, .3), rt)
    rest(0)

# ------------------------------------------------------------ snowman: three balls, scarf, coal, carrot, twig arms ('wave', 'melt')
def snowman(rt):
    snow = mat('Snowman', 0xf4f7fb, 0, .8)
    lathe('snow_patch', [(0, .03), (1.0, 0)], (0, 0, 0), snow, rt, 32)
    g = node('body', rt)
    sphere('base_ball', .55, (0, 0, .5), snow, g, 32, 16, (1, 1, .9))
    sphere('mid_ball', .4, (0, 0, 1.25), snow, g, 32, 16)
    hd = node('head', g, (0, 0, 1.85))
    sphere('head_ball', .28, (0, 0, 0), snow, hd, 32, 16)
    for s in (-1, 1): sphere(f'coal_eye{s}', .035, (s * .1, -.25, .07), mat('Coal', 0x161616, 0, .9), hd, 8, 6)
    stick('carrot', (0, -.26, 0), (0, -.55, -.03), .04, mat('Carrot', 0xf07c1e, 0, .6), hd, 10).scale = (1, 1, 1)
    for k in range(5):
        a = -.6 + k * .3
        sphere(f'coal_mouth{k}', .022, (math.sin(a) * .16, -.26 + abs(a) * .04, -.1 - math.cos(a) * .03 + .03), mat('Coal', 0x161616, 0, .9), hd, 6, 4)
    cyl('hat_brim', .26, .03, (0, 0, .22), mat('HatBlack', 0x1d1d1d, 0, .6), hd, 24)
    cyl('hat_top', .17, .3, (0, 0, .25), mat('HatBlack', 0x1d1d1d, 0, .6), hd, 24)
    cyl('hat_band', .172, .05, (0, 0, .27), mat('HatBand', 0xc02a2a, 0, .6), hd, 24)
    torus('scarf', .3, .07, (0, 0, 1.58), mat('ScarfRed', 0xc8283a, 0, .8), g, 32, 10)
    box('scarf_tail', (.12, .04, .45), (.18, -.28, 1.35), mat('ScarfRed', 0xc8283a, 0, .8), g, bev=.02).rotation_euler = (0, .2, 0)
    for k in range(3): sphere(f'button{k}', .04, (0, -.39 + abs(k - 1) * .02, 1.1 + k * .13), mat('Coal', 0x161616, 0, .9), g, 8, 6)
    for s in (-1, 1):
        a = node(f'arm{s}', g, (s * .36, 0, 1.35))
        stick(f'twig{s}', (0, 0, 0), (s * .6, 0, .3), .02, M_dark_wood(), a, 6)
        stick(f'twig_fork{s}', (s * .45, 0, .22), (s * .55, 0, .45), .012, M_dark_wood(), a, 6)
        if s > 0: clip(a, 'wave', 'rotation_euler', cyck(1.0, [(0, 0, 0), (0, -.5, 0)]))
    clip(hd, 'wave', 'rotation_euler', cyck(2.0, [(0, .1, 0), (0, -.1, 0)]))
    clip(g, 'melt', 'scale', [(0, (1, 1, 1)), (4, (1.15, 1.15, .55))])
    rest(0)

# ------------------------------------------------------------ jack-o'-lantern with flickering candle glow and lid ('flicker', 'peek')
def jack_o_lantern(rt):
    org = mat('Pumpkin', 0xe8761e, 0, .55)
    g = node('pumpkin', rt)
    for k in range(10):
        a = k * 2 * math.pi / 10
        sphere(f'lobe{k}', .32, (math.cos(a) * .17, math.sin(a) * .17, .32), org, g, 24, 12, (.75, .75, 1)).rotation_euler = (0, 0, a)
    sphere('inner_glow', .3, (0, 0, .32), M_glow('PumpkinFire', 0xffa030, 6), g, 16, 8)
    dark = mat('CarveDark', 0x2a1400, 0, 1)
    for s in (-1, 1):
        extrude_shape(f'eye{s}', [(-.07, 0), (.07, 0), (0, .1)], .08, M_glow('CarveGlow', 0xffb640, 8), g).location = (s * .14, -.42, .4)
    extrude_shape('nose', [(-.04, 0), (.04, 0), (0, .06)], .08, M_glow('CarveGlow', 0xffb640, 8), g).location = (0, -.43, .3)
    mpts = [(-.2, 0), (-.12, -.05), (-.08, -.0), (-.04, -.06), (0, -.01), (.04, -.06), (.08, 0), (.12, -.05), (.2, 0), (.12, -.1), (0, -.12), (-.12, -.1)]
    extrude_shape('mouth', mpts, .08, M_glow('CarveGlow', 0xffb640, 8), g).location = (0, -.41, .24)
    ld = node('lid', g, (0, 0, .62))
    sphere('lid_cap', .18, (0, 0, 0), org, ld, 20, 8, (1, 1, .35))
    stick('stem', (0, 0, 0), (.03, 0, .15), .035, mat('Stem', 0x4f6b2a, 0, .8), ld, 8)
    tube('vine', [(.03, 0, .12), (.12, .05, .12), (.15, -.04, .06)], .008, mat('Stem', 0x4f6b2a, 0, .8), ld, 4)
    clip(g, 'flicker', 'scale', cyck(.5, [(1, 1, 1), (1.005, 1.005, .995), (1, 1, 1.004)]))
    clip(ld, 'peek', 'location', [(0, (0, 0, .62)), (.4, (0, 0, .9)), (1.2, (0, 0, .9)), (1.6, (0, 0, .62)), (2.5, (0, 0, .62))])
    clip(ld, 'peek', 'rotation_euler', [(0, (0, 0, 0)), (.4, (.3, 0, 0)), (1.2, (.3, 0, 0)), (1.6, (0, 0, 0)), (2.5, (0, 0, 0))])
    rest(0)

# ------------------------------------------------------------ detective evidence board: cork board, photos, notes, red strings ('reveal')
def detective_board(rt):
    box('board_frame', (2.4, .08, 1.5), (0, 0, 1.4), M_dark_wood(), rt, bev=.02)
    box('cork', (2.25, .09, 1.36), (0, 0, 1.4), mat('Cork', 0xb98a55, 0, .95), rt)
    for s in (-1, 1): stick(f'easel_leg{s}', (s * .9, .3, 0), (s * .8, .05, 1.0), .03, M_dark_wood(), rt, 8)
    stick('easel_back', (0, .8, 0), (0, .07, 1.6), .03, M_dark_wood(), rt, 8)
    rnd = random.Random(9); pins = []
    items = [(-.8, 1.75, 'photo'), (.1, 1.85, 'photo'), (.85, 1.7, 'photo'), (-.55, 1.15, 'note'), (.45, 1.2, 'map'), (-.95, .85, 'note'), (.9, .9, 'photo'), (0, .85, 'note')]
    for i, (x, z, kind) in enumerate(items):
        it = node(f'item{i}', rt, (x, -.05, z), (0, rnd.uniform(-.12, .12), 0))
        if kind == 'photo':
            box(f'photo_border{i}', (.32, .01, .38), (0, 0, 0), mat('PhotoWhite', 0xf2f0ea, 0, .6), it)
            box(f'photo_img{i}', (.26, .012, .26), (0, 0, .04), mat(f'PhotoImg{i % 3}', [0x4a5560, 0x6b5a4a, 0x3d4f45][i % 3], 0, .5), it)
            sphere(f'photo_head{i}', .06, (0, -.008, .08), mat('PhotoFace', 0x9a8a7a, 0, .6), it, 10, 6, (1, .1, 1))
        elif kind == 'map':
            box(f'map{i}', (.5, .01, .38), (0, 0, 0), mat('MapPaper', 0xe9dcb8, 0, .8), it)
            tube(f'map_route{i}', [(-.2, -.007, -.1), (-.05, -.007, .05), (.1, -.007, -.02), (.2, -.007, .12)], .006, mat('MapRoute', 0x2a5bb3, 0, .6), it, 4)
            torus(f'map_circle{i}', .05, .006, (.2, -.008, .12), mat('RedMark', 0xd62020, 0, .6), it, 16, 4, rot=(math.pi / 2, 0, 0))
        else:
            box(f'note{i}', (.24, .01, .24), (0, 0, 0), mat('Sticky', 0xffe873, 0, .8), it)
            for k in range(3): box(f'note_line{i}{k}', (.16, .012, .01), (0, -.001, .06 - k * .05), mat('Ink', 0x333333, 0, .7), it)
        pin = sphere(f'pin{i}', .025, (0, -.03, .15 if kind != 'note' else .1), mat('PinRed', 0xd62020, 0, .4), it, 8, 6)
        pins.append(Vector((x, -.09, z + (.15 if kind != 'note' else .1))))
    sg = node('strings', rt)
    pairs = [(0, 3), (3, 4), (1, 4), (4, 6), (2, 6), (5, 7), (7, 4), (0, 1)]
    for j, (a, b) in enumerate(pairs):
        s = node(f'string{j}', sg)
        stick(f'red_string{j}', tuple(pins[a]), tuple(pins[b]), .005, mat('RedString', 0xd11a1a, 0, .6), s, 4)
        clip(s, 'reveal', 'scale', [(0, (0, 0, 0)), (.3 + j * .35, (0, 0, 0)), (.31 + j * .35, (1, 1, 1)), (5, (1, 1, 1))])
    box('question_card', (.3, .01, .2), (0, -.06, 1.45), mat('QCard', 0xffffff, 0, .6), rt)
    text('qmark', '?', .16, (0, -.07, 1.39), mat('RedMark', 0xd62020, 0, .6), rt, .003)
    rest(5)

# ------------------------------------------------------------ fortune teller crystal ball with swirling inner mist & hands-cloth ('swirl')
def crystal_ball(rt):
    box('table', (1.1, 1.1, .7), (0, 0, .35), mat('TableCloth', 0x3a1d5a, 0, .9), rt, bev=.05)
    for k in range(16):
        side = k // 4; t = (k % 4 + .5) / 4 * 1.1 - .55
        x, y = [(t, -.56), (.56, t), (-t, .56), (-.56, -t)][side]
        stick(f'tassel_cord{k}', (x, y, .1), (x, y, .03), .005, mat('TasselGold', 0xd9a83a, .6, .3), rt, 4)
        sphere(f'tassel{k}', .02, (x, y, .03), mat('TasselGold', 0xd9a83a, .6, .3), rt, 8, 6, (1, 1, 1.6))
    lathe('stand', [(0, .7), (.18, .7), (.22, .74), (.15, .82), (.18, .88), (0, .88)], (0, 0, 0), M_brass(), rt, 32)
    for k in range(3):
        a = k * 2 * math.pi / 3
        stick(f'claw{k}', (math.cos(a) * .15, math.sin(a) * .15, .86), (math.cos(a) * .2, math.sin(a) * .2, 1.0), .015, M_brass(), rt, 6)
    sphere('ball', .25, (0, 0, 1.1), mat('Crystal', 0xd8e8ff, 0, .02, transm=1, ior=1.45, alpha=.35), rt, 40, 20)
    mi = node('mist', rt, (0, 0, 1.1))
    for k in range(10):
        a = k * .63
        sphere(f'mist_puff{k}', .06 + (k % 3) * .015, (math.cos(a) * .1, math.sin(a) * .1, -.08 + k * .018), M_glow(f'Mist{k % 2}', [0x9a6bff, 0x4fd8ff][k % 2], 3), mi, 10, 6)
    clip(mi, 'swirl', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 0, 2 * math.pi))], linear=True)
    clip(mi, 'swirl', 'scale', cyck(2, [(1, 1, 1), (1.2, 1.2, .9)]))
    for s in (-1, 1): lathe(f'candle{s}', [(0, .7), (.04, .7), (.04, .9), (0, .9)], (s * .4, .3, 0), mat('CandleWax', 0xf1e6cf, 0, .7), rt, 12)
    for s in (-1, 1):
        f = node(f'flame{s}', rt, (s * .4, .3, .93))
        sphere(f'flame_ball{s}', .02, (0, 0, 0), M_glow('Flame', 0xffb340, 10), f, 8, 6, (1, 1, 2))
        clip(f, 'swirl', 'scale', cyck(.4, [(1, 1, 1), (.85, .85, 1.2)]))
    rest(0)

# ------------------------------------------------------------ tarot spread: 3 cards flip face-up one by one on a cloth ('flip')
def tarot_spread(rt):
    box('cloth', (1.4, .9, .02), (0, 0, .01), mat('Velvet', 0x1d1235, 0, .95), rt)
    for k in range(5): box(f'deck_card{k}', (.18, .3, .004), (.55, .25, .022 + k * .005), mat('CardBack', 0x5a2a7a, 0, .5), rt)
    syms = ['☉', '☾', '★']
    for i in range(3):
        c = node(f'card{i}', rt, ((i - 1) * .3, -.1, .025))
        hinge = node(f'card_hinge{i}', c)
        box(f'card_back{i}', (.2, .34, .004), (0, 0, .002), mat('CardBack', 0x5a2a7a, 0, .5), hinge)
        box(f'card_back_border{i}', (.17, .31, .0045), (0, 0, .0022), mat('CardGoldLine', 0xd6a83a, .6, .3), hinge)
        box(f'card_back_inner{i}', (.15, .29, .005), (0, 0, .0024), mat('CardBack', 0x5a2a7a, 0, .5), hinge)
        box(f'card_face{i}', (.19, .33, .002), (0, 0, -.001), mat('CardFace', 0xf4ead4, 0, .6), hinge)
        sphere(f'card_emblem{i}', .05, (0, 0, -.003), mat(f'Emblem{i}', [0xffb320, 0x8fa8ff, 0xff5a8a][i], .4, .3), hinge, 12, 6, (1, 1, .05))
        t0 = .5 + i * .7
        clip(hinge, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .4, (0, math.pi, 0)), (4, (0, math.pi, 0))])
        clip(hinge, 'flip', 'location', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .2, (0, 0, .1)), (t0 + .4, (0, 0, .005)), (4, (0, 0, .005))])
    lathe('candle_stub', [(0, 0), (.04, 0), (.04, .12), (0, .12)], (-.55, .25, .02), mat('CandleWax', 0xf1e6cf, 0, .7), rt, 12)
    sphere('candle_flame', .018, (-.55, .25, .16), M_glow('Flame', 0xffb340, 10), rt, 8, 6, (1, 1, 2))
    rest(4)

# ------------------------------------------------------------ apothecary potion shelf with bubbling bottles ('bubble')
def potion_shelf(rt):
    w = M_dark_wood()
    for s in (-1, 1): box(f'side{s}', (.05, .35, 1.6), (s * .8, 0, .8), w, rt)
    for k in range(4): box(f'shelf{k}', (1.6, .35, .04), (0, 0, .02 + k * .5), w, rt)
    box('back', (1.6, .02, 1.6), (0, .17, .8), mat('ShelfBack', 0x3b2a1e, 0, .9), rt)
    rnd = random.Random(7)
    cols = [0x3cff9a, 0xff4fd8, 0x4fb3ff, 0xffd23f, 0xff6a3c, 0x9a6bff]
    for row in range(3):
        x = -.65
        while x < .65:
            kind = rnd.randint(0, 2); c = cols[rnd.randint(0, 5)]; zb = .04 + row * .5
            g = node(f'bottle{row}_{x:.2f}', rt, (x, rnd.uniform(-.05, .05), zb))
            if kind == 0:
                prof = [(0, 0), (.07, 0), (.08, .1), (.03, .2), (.03, .28), (0, .28)]; liq = [(0, .005), (.065, .005), (.072, .09), (0, .09)]
            elif kind == 1:
                prof = [(0, 0), (.05, 0), (.05, .18), (.025, .22), (.025, .3), (0, .3)]; liq = [(0, .005), (.045, .005), (.045, .15), (0, .15)]
            else:
                prof = [(0, 0), (.04, 0), (.09, .08), (.04, .16), (.025, .22), (0, .22)]; liq = [(0, .005), (.04, .005), (.08, .07), (0, .07)]
            lathe(f'glass{row}{x:.2f}', prof, (0, 0, 0), mat('Glass', 0xe8f4ff, 0, .03, transm=1, ior=1.45, alpha=.25), g, 24)
            lathe(f'liquid{row}{x:.2f}', liq, (0, 0, 0), M_glow(f'Potion{c:x}', c, 1.5), g, 20)
            cyl(f'cork{row}{x:.2f}', .025, .04, (0, 0, prof[-1][1] - .01), mat('Cork', 0xb98a55, 0, .95), g, 10)
            if rnd.random() < .5:
                b = node(f'bubbles{row}{x:.2f}', g)
                for k in range(3):
                    p = node(f'bub{row}{x:.2f}{k}', b)
                    sphere(f'bub_ball{row}{x:.2f}{k}', .008, (0, 0, 0), mat('BubbleW', 0xffffff, 0, .1, alpha=.6), p, 6, 4)
                    clip(p, 'bubble', 'location', [(0, ((k - 1) * .015, 0, .01)), (1.2, ((k - 1) * .015, 0, liq[-2][1] * .9))], linear=True)
            x += .16 + rnd.random() * .06
    for k in range(3):
        box(f'label_tag{k}', (.12, .005, .06), (-.5 + k * .5, -.18, .3 + k * .5), mat('Label', 0xf4ead4, 0, .7), rt)
    rest(0)

# ------------------------------------------------------------ flying spell book: pages flutter, glowing runes orbit ('fly')
def spell_book(rt):
    g = node('book', rt, (0, 0, 1.0))
    for s in (-1, 1):
        cov = node(f'cover{s}', g, (0, 0, 0))
        box(f'cover_board{s}', (.32, .45, .025), (s * .16, 0, 0), mat('Leather', 0x5a1f2a, 0, .6), cov, bev=.008)
        for k in range(2): box(f'cover_corner{s}{k}', (.05, .05, .03), (s * .3, (k * 2 - 1) * .2, 0), M_brass(), cov)
        clip(cov, 'fly', 'rotation_euler', cyck(2, [(0, s * .25, 0), (0, s * .45, 0)]))
        bl = node(f'block{s}', cov)
        box(f'page_block{s}', (.3, .42, .05), (s * .155, 0, .035), mat('Parchment', 0xf1e3c2, 0, .8), bl)
    box('spine', (.03, .45, .07), (0, 0, .01), mat('Leather', 0x5a1f2a, 0, .6), g)
    for k in range(5):
        p = node(f'page{k}', g, (0, 0, .07))
        box(f'page_sheet{k}', (.3, .42, .002), (.15, 0, 0), mat('Parchment', 0xf1e3c2, 0, .8, double=True), p)
        clip(p, 'fly', 'rotation_euler', [(0, (0, -.2, 0)), (k * .3 + .2, (0, -.2, 0)), (k * .3 + .8, (0, -math.pi + .3, 0)), (3, (0, -math.pi + .3, 0))])
    clip(g, 'fly', 'location', cyck(3, [(0, 0, 1.0), (0, 0, 1.12)]))
    ru = node('runes', g)
    for k in range(8):
        a = k * 2 * math.pi / 8
        torus(f'rune{k}', .04, .006, (math.cos(a) * .45, math.sin(a) * .45, .15 + math.sin(a * 2) * .05), M_glow('Rune', TEAL, 6), ru, 12, 4, rot=(math.pi / 2, 0, a))
    clip(ru, 'fly', 'rotation_euler', [(0, (0, 0, 0)), (3, (0, 0, 2 * math.pi))], linear=True)
    lathe('lectern_glow', [(0, .01), (.35, 0)], (0, 0, 0), M_glow('MagicCircle', MAG, 2), rt, 32)
    torus('magic_ring', .3, .006, (0, 0, .02), M_glow('Rune', TEAL, 6), rt, 48, 4)
    rest(0)

# ------------------------------------------------------------ interrogation table: swinging hanging lamp, chairs, folder ('swing')
def interrogation(rt):
    box('table_top', (1.4, .8, .05), (0, 0, .75), mat('MetalTable', 0x6e7377, .7, .4), rt)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'table_leg{sx}{sy}', .025, .73, (sx * .65, sy * .35, 0), mat('MetalTable', 0x6e7377, .7, .4), rt, 8)
    for s in (-1, 1):
        c = node(f'chair{s}', rt, (0, s * .75, 0), (0, 0, math.pi if s < 0 else 0))
        box(f'seat{s}', (.45, .42, .04), (0, 0, .46), mat('ChairMetal', 0x3d4145, .6, .5), c)
        box(f'backrest{s}', (.45, .04, .45), (0, .2, .7), mat('ChairMetal', 0x3d4145, .6, .5), c)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(f'chair_leg{s}{sx}{sy}', .015, .45, (sx * .2, sy * .18, 0), mat('ChairMetal', 0x3d4145, .6, .5), c, 6)
    box('folder', (.32, .24, .02), (-.2, -.05, .785), mat('Manila', 0xd8b875, 0, .8), rt).rotation_euler = (0, 0, .2)
    box('folder_photo', (.12, .16, .003), (-.15, -.02, .797), mat('PhotoImg', 0x4a5560, 0, .5), rt).rotation_euler = (0, 0, .25)
    lathe('paper_cup', [(0, 0), (.035, 0), (.045, .1), (0, .1)], (.35, .1, .775), mat('CupWhite', 0xf2f2f2, 0, .6), rt, 16)
    box('cuffs', (.18, .06, .02), (.15, -.2, .785), M_chrome() if False else mat('Steel', 0xb8bec4, 1, .25), rt)
    lp = node('lamp', rt, (0, 0, 2.6))
    stick('lamp_cord', (0, 0, 0), (0, 0, -.9), .008, mat('Cord', 0x111111, 0, .6), lp, 6)
    lathe('lamp_shade', [(.03, -.88), (.08, -.9), (.28, -1.12), (.26, -1.12), (.07, -.92)], (0, 0, 0), mat('LampGreen', 0x2f4a3a, .4, .5, double=True), lp, 32, close_top=False, close_bot=False)
    sphere('lamp_bulb', .06, (0, 0, -1.02), M_glow('Bulb', 0xfff2c8, 20), lp, 12, 8)
    cn = node('cone', lp)
    lathe('light_cone', [(.0, -1.0), (.26, -1.12), (.75, -2.5)], (0, 0, 0), mat('LightCone', 0xfff2c8, 0, 1, emit=0xfff2c8, emit_s=.4, alpha=.12), cn, 32, close_top=False, close_bot=False)
    clip(lp, 'swing', 'rotation_euler', cyck(3, [(.12, 0, 0), (-.12, 0, 0)]))
    rest(0)

# ------------------------------------------------------------ music box: wound key, opening lid, spinning ballerina, comb & cylinder ('play')
def music_box(rt):
    w = mat('MusicBoxWood', 0x7a3b2a, 0, .35, coat=.6)
    box('box_body', (.5, .34, .18), (0, 0, .09), w, rt, bev=.01)
    box('inlay', (.46, .002, .12), (0, -.171, .09), mat('InlayGold', 0xd6a83a, .7, .3), rt)
    box('inner_tray', (.46, .3, .01), (0, 0, .17), mat('VelvetRed', 0x8a1f2a, 0, .95), rt)
    ld = node('lid', rt, (0, .17, .18))
    box('lid_board', (.5, .34, .03), (0, -.17, .015), w, ld, bev=.01)
    box('lid_mirror', (.4, .26, .003), (0, -.17, -.002), mat('Mirror', 0xdfe6ee, 1, .03), ld)
    clip(ld, 'play', 'rotation_euler', [(0, (0, 0, 0)), (.8, (-1.9, 0, 0)), (6, (-1.9, 0, 0))])
    bl = node('ballerina', rt, (0, -.02, .175))
    cyl('pedestal', .03, .02, (0, 0, 0), mat('InlayGold', 0xd6a83a, .7, .3), bl, 16)
    sk = mat('Porcelain', 0xf6efe8, 0, .3)
    stick('leg', (0, 0, .02), (0, 0, .1), .006, sk, bl, 6)
    stick('leg_up', (0, 0, .08), (.04, 0, .1), .005, sk, bl, 6)
    lathe('tutu', [(0, .1), (.05, .095), (.055, .1), (0, .11)], (0, 0, 0), mat('TutuPink', 0xffb8cf, 0, .6), bl, 24)
    sphere('torso', .015, (0, 0, .125), sk, bl, 10, 6, (1, .8, 1.4))
    sphere('head', .011, (0, 0, .157), sk, bl, 10, 6)
    for s in (-1, 1): stick(f'arm{s}', (s * .01, 0, .135), (s * .015, 0, .18), .003, sk, bl, 4)
    clip(bl, 'play', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (6, (0, 0, 4 * math.pi))], linear=True)
    clip(bl, 'play', 'location', [(0, (0, -.02, .12)), (.8, (0, -.02, .175)), (6, (0, -.02, .175))])
    ky = node('key', rt, (.25, 0, .09), (0, math.pi / 2, 0))
    cyl('key_shaft', .006, .05, (0, 0, 0), M_brass(), ky, 8)
    torus('key_bow', .022, .005, (0, 0, .07), M_brass(), ky, 16, 4, rot=(0, math.pi / 2, 0))
    clip(ky, 'play', 'rotation_euler', [(0, (0, math.pi / 2, 0)), (6, (-2 * math.pi, math.pi / 2, 0))], linear=True)
    rest(2)

# ------------------------------------------------------------ time capsule: buried metal canister half-dug, lid unscrews, glow ('open')
def time_capsule(rt):
    lathe('dirt_mound', [(0, .25), (.6, .2), (1.2, 0)], (0, 0, 0), mat('Dirt', 0x6b4a2e, 0, .95), rt, 40)
    lathe('hole', [(0, .1), (.35, .1), (.4, .27), (0, .27)], (0, 0, 0), mat('DirtDark', 0x3b2818, 0, 1), rt, 32)
    g = node('capsule', rt, (0, 0, .15), (.25, 0, 0))
    cyl('can_body', .22, .5, (0, 0, 0), mat('CapsuleSteel', 0x8c949b, .8, .4), g, 32)
    for k in range(3): torus(f'can_rib{k}', .222, .01, (0, 0, .1 + k * .15), mat('CapsuleSteel', 0x8c949b, .8, .4), g, 32, 6)
    text('capsule_year', '2026', .06, (0, -.225, .25), mat('Stencil', 0xe8e8e8, 0, .6), g, .002)
    ld = node('cap_lid', g, (0, 0, .5))
    cyl('lid_body', .235, .08, (0, 0, 0), mat('CapsuleSteel', 0x8c949b, .8, .4), ld, 32)
    for k in range(12): box(f'lid_grip{k}', (.02, .01, .07), (math.cos(k * math.pi / 6) * .235, math.sin(k * math.pi / 6) * .235, .04), mat('CapsuleSteel', 0x8c949b, .8, .4), ld).rotation_euler = (0, 0, k * math.pi / 6)
    clip(ld, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (0, 0, 3 * math.pi)), (2.5, (.6, 0, 3 * math.pi)), (4, (.6, 0, 3 * math.pi))])
    clip(ld, 'open', 'location', [(0, (0, 0, .5)), (1.5, (0, 0, .56)), (2.5, (.25, 0, .62)), (4, (.25, 0, .62))])
    gl = node('glow', g, (0, 0, .5))
    sphere('glow_ball', .18, (0, 0, 0), M_glow('CapsuleGlow', 0xffe9a8, 6), gl, 16, 8, (1, 1, .3))
    clip(gl, 'open', 'scale', [(0, (.001, .001, .001)), (1.5, (.001, .001, .001)), (2.5, (1, 1, 1)), (4, (1, 1, 1))])
    sh = node('shovel', rt, (.7, .1, 0), (0, -.35, .4))
    stick('shovel_handle', (0, 0, .15), (0, 0, 1.2), .02, M_wood(), sh, 8)
    box('shovel_blade', (.2, .02, .26), (0, 0, .1), mat('Steel', 0xb8bec4, 1, .25), sh, bev=.01)
    rest(3)

ASSETS = {'ka_fireworks': fireworks, 'ka_christmas_tree': christmas_tree, 'ka_snowman': snowman, 'ka_jack_o_lantern': jack_o_lantern,
          'ka_detective_board': detective_board, 'ka_crystal_ball': crystal_ball, 'ka_tarot_spread': tarot_spread, 'ka_potion_shelf': potion_shelf,
          'ka_spell_book': spell_book, 'ka_interrogation': interrogation, 'ka_music_box': music_box, 'ka_time_capsule': time_capsule}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
