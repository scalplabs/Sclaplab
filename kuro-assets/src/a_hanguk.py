"""Batch 46: Korean heritage & folk pieces: Cheomseongdae, turtle ship, Haetae statue, temple bell pavilion, lotus lanterns,
jangseung guardian posts, onggi jar terrace, janggu drum, Hahoe mask, spinning top & kite, sotdae poles, traditional fan.
run: python3 a_hanguk.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_meta2 import M_glow, M_wood, M_dark_wood, M_brass
from a_clutter import ktext

TEAL, MAG = 0x15aba4, 0xdb078f
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def stick(name, a, b, r, m, parent, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o
def M_granite(): return mat('Granite', 0xbdb5a6, 0, .85)
DAN = {'green': 0x2e8b6e, 'red': 0xb7312c, 'blue': 0x2f5d9a, 'yellow': 0xe3b23c, 'white': 0xf2efe6}

# ------------------------------------------------------------ Cheomseongdae: 27 courses of stone, window, well-frame top (static + 'stars')
def cheomseongdae(rt):
    st = M_granite(); rnd = random.Random(27)
    box('base_lower', (5.2, 5.2, .4), (0, 0, .2), st, rt)
    box('base_upper', (4.4, 4.4, .4), (0, 0, .6), st, rt)
    z = .8; h = .3
    for c in range(27):
        t = c / 26; r = 1.5 + 1.0 * (1 - t) ** 2.2 - .05 * t
        lathe(f'course{c}', [(r - .28, 0), (r, 0), (r + .01, h * .5), (r, h - .015), (r - .28, h - .015)], (0, 0, z), mat('Granite' if c % 3 else 'GraniteB', 0xbdb5a6 if c % 3 else 0xb1a998, 0, .85), rt, 40, close_top=False, close_bot=False)
        for k in range(10):
            a = 2 * math.pi * k / 10 + (c % 2) * .3
            box(f'joint{c}_{k}', (.012, .06, h - .02), (math.cos(a) * (r + .004), math.sin(a) * (r + .004), z + h / 2), mat('Mortar', 0x8e877a, 0, .9), rt).rotation_euler = (0, 0, a)
        z += h
    box('window', (1.0, .5, 1.0), (0, -(1.5 + 1.0 * (.5) ** 2.2) + .05, .8 + 13.5 * h), mat('Shadow', 0x1b1b1b, 0, 1), rt)
    for k in range(2):
        zz = z + k * .32
        for s in (-1, 1):
            box(f'jeong_x{k}{s}', (3.4, .32, .3), (0, s * 1.45, zz + .15), st, rt)
            box(f'jeong_y{k}{s}', (.32, 3.4, .3), (s * 1.45, 0, zz + .15), st, rt)
    sg = node('stars', rt, (0, 0, z + 4.0))
    for k in range(20):
        a = k * 2.4; r = 1 + (k % 5) * .8
        sphere(f'star{k}', .05, (math.cos(a) * r, math.sin(a) * r, (k % 4) * .5), M_glow('StarW', 0xffffff, 8), sg, 8, 4)
    clip(sg, 'stars', 'rotation_euler', [(0, (0, 0, 0)), (20, (0, 0, 2 * math.pi))], linear=True)
    rest(0)

# ------------------------------------------------------------ turtle ship (geobukseon): hull, spiked roof, dragon head, oars ('row', 'smoke')
def turtle_ship(rt):
    wood = mat('ShipWood', 0x6b4426, 0, .7); dark = M_dark_wood(); roof = mat('ShipRoof', 0x4a3a2a, 0, .7)
    g = node('ship', rt, (0, 0, .6))
    secs = []
    for s in range(17):
        t = s / 16; y = -6 + 12 * t; w = 2.2 * math.sin(math.pi * (.08 + .84 * t)) ** .6
        sec = [(-w, y, .0), (-w * .9, y, -.6), (-w * .4, y, -.9), (w * .4, y, -.9), (w * .9, y, -.6), (w, y, .0)]
        secs.append(sec)
    bm = bmesh.new(); rows = [[bm.verts.new(p) for p in s] for s in secs]
    for a, b in zip(rows, rows[1:]):
        for i in range(5): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    o = from_bm('hull', bm, wood, g); shade(o, True, 35)
    for s in (-1, 1): box(f'wale{s}', (.08, 11.0, .2), (s * 2.15, 0, -.1), dark, g)
    for s in (-1, 1): box(f'gunport_band{s}', (.06, 10.0, .7), (s * 2.0, 0, .35), mat('PanelRed', DAN['red'], 0, .6), g)
    # turtle-back roof: half-ellipsoid with hexagon plate studs & spikes
    sphere('roof_shell', 1.0, (0, 0, .7), roof, g, 32, 16, (2.0, 5.4, 1.1))
    bpy.ops.object.select_all(action='DESELECT')
    rnd = random.Random(5)
    for k in range(70):
        u = rnd.uniform(-.9, .9); a = rnd.uniform(.25, math.pi - .25)
        p = Vector((2.0 * math.cos(a) * math.sqrt(1 - u * u), 5.4 * u, .7 + 1.1 * math.sin(a) * math.sqrt(1 - u * u)))
        nrm = Vector((math.cos(a) / 2.0, u / 5.4, math.sin(a) / 1.1)).normalized()
        stick(f'spike{k}', p, p + nrm * .22, .025, M_brass(), g, 6)
    stick('ridge', (0, -5.0, 1.75), (0, 5.0, 1.75), .06, dark, g, 8)
    for s in (-1, 1):
        for k in range(9):
            y = -4.0 + k * 1.0
            box(f'gunport{s}{k}', (.05, .25, .22), (s * 2.04, y, .4), mat('PortDark', 0x150f0a, 0, 1), g)
    hd = node('dragon_head', g, (0, -6.0, 1.0))
    stick('neck', (0, 0, -.2), (0, -.9, .5), .35, mat('DragonGreen', DAN['green'], 0, .5), hd, 16)
    sphere('head', .45, (0, -1.0, .6), mat('DragonGreen', DAN['green'], 0, .5), hd, 20, 12, (1, 1.3, .9))
    for s in (-1, 1):
        sphere(f'eye{s}', .08, (s * .25, -1.35, .78), mat('DragonEye', 0xffd000, 0, .3), hd, 10, 6)
        stick(f'horn{s}', (s * .15, -.9, .95), (s * .3, -.6, 1.4), .05, M_brass(), hd, 6)
    sm = node('smoke', hd, (0, -1.55, .55))
    for k in range(4):
        p = node(f'puff{k}', sm)
        sphere(f'puff_ball{k}', .2 + k * .06, (0, 0, 0), mat('Smoke', 0xb8b4ae, 0, 1, alpha=.6), p, 12, 8)
        keys = [(t / 4 * 2.0, (0, -(((t / 4) + k / 4) % 1) * 1.6, (((t / 4) + k / 4) % 1) * .6)) for t in range(5)]
        clip(p, 'smoke', 'location', keys, linear=True); p.location = keys[0][1]
    for s in (-1, 1):
        for k in range(8):
            o = node(f'oar{s}{k}', g, (s * 2.1, -3.5 + k * 1.0, -.1))
            stick(f'oar_shaft{s}{k}', (0, 0, 0), (s * 1.8, 0, -1.0), .04, wood, o, 6)
            clip(o, 'row', 'rotation_euler', cyck(2.0, [(0, 0, -.3 * s), (0, 0, .3 * s)]))
    box('mast_flag_pole', (.06, .06, 2.5), (0, 3.5, 2.6), dark, g)
    box('flag', (.02, .8, .5), (0, 3.9, 3.6), mat('FlagRed', DAN['red'], 0, .6, double=True), g)
    clip(g, 'row', 'location', cyck(4, [(0, 0, .6), (0, 0, .66)]))
    rest(0)

# ------------------------------------------------------------ Haetae guardian statue on plinth (static, 'glow' eyes)
def haetae(rt):
    st = M_granite()
    box('plinth', (1.0, 1.6, .6), (0, 0, .3), st, rt, bev=.04)
    box('plinth_cap', (1.1, 1.7, .08), (0, 0, .64), st, rt, bev=.02)
    b = node('beast', rt, (0, 0, .68))
    sphere('haunch', .38, (0, .4, .38), st, b, 24, 12, (1, 1.2, 1))
    sphere('chest', .36, (0, -.15, .55), st, b, 24, 12, (1, 1, 1.2))
    for s in (-1, 1):
        stick(f'foreleg{s}', (s * .22, -.3, .5), (s * .22, -.42, .02), .1, st, b, 10)
        sphere(f'paw{s}', .12, (s * .22, -.48, .06), st, b, 12, 8, (1, 1.3, .6))
        sphere(f'rear_paw{s}', .14, (s * .3, .15, .08), st, b, 12, 8, (1, 1.4, .6))
    hd = node('head', b, (0, -.35, 1.0))
    sphere('skull', .32, (0, 0, 0), st, hd, 24, 12, (1.1, 1, 1))
    sphere('snout', .2, (0, -.28, -.08), st, hd, 16, 10, (1.2, 1, .8))
    for s in (-1, 1):
        sphere(f'eye_socket{s}', .08, (s * .13, -.25, .1), st, hd, 12, 8)
        sphere(f'eye{s}', .05, (s * .13, -.31, .1), M_glow('HaetaeEye', 0xffb020, 3), hd, 10, 6)
        sphere(f'ear{s}', .07, (s * .28, .05, .2), st, hd, 10, 6, (.6, 1, 1.2))
    stick('horn', (0, -.05, .28), (0, -.15, .55), .05, st, hd, 8)
    for k in range(9):
        a = -.6 + k * .15
        sphere(f'mane{k}', .11, (math.sin(a) * .3, .2, .05 - abs(a) * .3 + .2), st, hd, 10, 6)
    for k in range(5): sphere(f'tail_curl{k}', .1 - k * .01, (0, .8 + .05 * k, .55 + k * .1), st, b, 10, 6)
    for k in range(6): sphere(f'scale_bump{k}', .05, ((k % 2 - .5) * .2, -.1 + k * .1, .9), st, b, 8, 6)
    clip(hd, 'glow', 'rotation_euler', cyck(4, [(0, 0, 0), (0, 0, .12), (0, 0, 0), (0, 0, -.12)]))
    rest(0)

# ------------------------------------------------------------ temple bell pavilion (beomjong-gak): bronze bell, swinging log striker ('strike')
def bell_pavilion(rt):
    wood = mat('PavilionRed', 0x8e2b21, 0, .6); st = M_granite()
    box('platform', (4.0, 4.0, .5), (0, 0, .25), st, rt, bev=.03)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'pillar{sx}{sy}', .14, 3.0, (sx * 1.6, sy * 1.6, .5), wood, rt, 16)
    for s in (-1, 1):
        box(f'beam_x{s}', (3.6, .25, .3), (0, s * 1.6, 3.5), mat('Dancheong', DAN['green'], 0, .5), rt)
        box(f'beam_y{s}', (.25, 3.6, .3), (s * 1.6, 0, 3.5), mat('Dancheong', DAN['green'], 0, .5), rt)
        for k in range(6): box(f'dan_band{s}{k}', (.1, .26, .32), (-1.5 + k * .6, s * 1.6, 3.5), mat('DanRed', DAN['red'], 0, .5), rt)
    roof = mat('Giwa', 0x3c3f44, 0, .6)
    bm = bmesh.new()
    def rv(x, y):
        m = max(abs(x) / 2.9, abs(y) / 2.9); c = (abs(x) / 2.9) * (abs(y) / 2.9)
        lift = .25 * m ** 4 + .55 * c ** 3
        h = 6.0 - 2.4 * m ** .8
        return bm.verts.new((x, y, h + lift))
    N = 14; G = [[rv(-2.9 + 5.8 * i / N, -2.9 + 5.8 * j / N) for i in range(N + 1)] for j in range(N + 1)]
    for j in range(N):
        for i in range(N): bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
    o = from_bm('roof', bm, roof, rt); shade(o, True, 30)
    o.modifiers.new('sol', 'SOLIDIFY').thickness = .15
    box('ridge', (1.0, .3, .3), (0, 0, 6.05), roof, rt)
    for s in (-1, 1): sphere(f'ridge_end{s}', .2, (s * .55, 0, 6.15), roof, rt, 12, 8, (1, .6, 1.2))
    bl = node('bell', rt, (0, 0, 3.3))
    stick('bell_hanger', (0, 0, .2), (0, 0, 0), .06, M_brass(), bl, 8)
    lathe('bell_body', [(0, 0), (.45, -.05), (.62, -.5), (.68, -1.1), (.78, -1.55), (.74, -1.6), (.6, -1.55), (0, -1.5)], (0, 0, 0), mat('Bronze', 0x5d6b4f, .8, .4), bl, 48)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        for r in range(3):
            for c in range(3): sphere(f'nipple{k}{r}{c}', .03, (math.cos(a + (c - 1) * .12) * .62, math.sin(a + (c - 1) * .12) * .62, -.35 - r * .12), mat('Bronze', 0x5d6b4f, .8, .4), bl, 8, 6)
    torus('bell_band', .7, .025, (0, 0, -1.3), mat('Bronze', 0x5d6b4f, .8, .4), bl, 48, 6)
    clip(bl, 'strike', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.2, (.05, 0, 0)), (1.8, (-.03, 0, 0)), (2.5, (.015, 0, 0)), (4.0, (0, 0, 0))])
    sk = node('striker', rt, (0, -1.4, 3.3))
    for s in (-1, 1): stick(f'striker_rope{s}', (s * .3, 0, 0), (s * .3, 0, -1.2), .015, mat('Rope', 0xcbb38a, 0, .9), sk, 6)
    cyl('striker_log', .18, 1.3, (0, .6, -1.2), mat('Log', 0x8b6b45, 0, .8), sk, 16, rot=(math.pi / 2, 0, 0))
    sk.location = (0, -1.6, 3.3)
    clip(sk, 'strike', 'location', [(0, (0, -1.6, 3.3)), (.6, (0, -2.4, 3.3)), (1.0, (0, -1.6, 3.3)), (1.4, (0, -1.9, 3.3)), (4.0, (0, -1.6, 3.3))])
    rest(0)

# ------------------------------------------------------------ lotus lantern string (Buddha's birthday): rows of glowing lanterns ('sway')
def lotus_lanterns(rt):
    cols = [0xff6fa5, 0xffb347, 0x77dd77, 0x7ec8ff, 0xfff176, 0xff8a80]
    for s in (-1, 1): stick(f'post{s}', (s * 3.5, 0, 0), (s * 3.5, 0, 3.6), .06, M_dark_wood(), rt, 10)
    for row in range(2):
        y = (row - .5) * .9
        pts = [(-3.5 + 7 * i / 30, y, 3.5 - row * .25 - .4 * math.sin(math.pi * i / 30)) for i in range(31)]
        tube(f'wire{row}', pts, .008, mat('Wire', 0x333333, 0, .5), rt, 4)
        for k in range(9):
            i = 2 + k * 3; p = pts[i]
            g = node(f'lantern{row}_{k}', rt, p)
            c = cols[(k + row * 2) % 6]
            stick(f'lan_string{row}{k}', (0, 0, 0), (0, 0, -.12), .004, mat('Wire', 0x333333, 0, .5), g, 4)
            sphere(f'lan_core{row}{k}', .17, (0, 0, -.32), M_glow(f'LanCore{c:x}', c, 2.5), g, 16, 10, (1, 1, .9))
            for j in range(10):
                a = j * 2 * math.pi / 10
                pet = sphere(f'petal{row}{k}{j}', .09, (math.cos(a) * .17, math.sin(a) * .17, -.27), mat(f'Petal{c:x}', c, 0, .6, emit=c, emit_s=.8), g, 10, 6, (.6, 1, 1.3))
                pet.rotation_euler = (0, -.5, a)
            for j in range(5):
                a = j * 2 * math.pi / 5
                leaf = sphere(f'leaf{row}{k}{j}', .06, (math.cos(a) * .12, math.sin(a) * .12, -.48), mat('LanLeaf', 0x3a9d4a, 0, .6), g, 8, 6, (1, .5, 1.6))
                leaf.rotation_euler = (0, .9, a)
            box(f'tag{row}{k}', (.08, .004, .22), (0, 0, -.68), mat('WishTag', 0xfff8e1, 0, .8), g)
            clip(g, 'sway', 'rotation_euler', cyck(3 + (k % 3) * .4, [(0, .05, 0), (0, -.05, 0)]))
    rest(0)

# ------------------------------------------------------------ jangseung guardian posts pair with carved faces (static, 'creak')
def jangseung(rt):
    wood = mat('JangWood', 0x9b7a55, 0, .85)
    for i, (x, txt, hat) in enumerate(((-.6, '天下大將軍', True), (.6, '地下女將軍', False))):
        g = node(f'jangseung{i}', rt, (x, 0, 0))
        cyl(f'trunk{i}', .22, 2.6, (0, 0, 0), wood, g, 16, r2=.2)
        sphere(f'face{i}', .3, (0, -.02, 2.35), wood, g, 20, 12, (.9, .85, 1.15))
        if hat:
            cyl(f'hat{i}', .24, .35, (0, 0, 2.6), mat('HatBlack', 0x222222, 0, .7), g, 16, r2=.18)
            torus(f'hat_brim{i}', .34, .03, (0, 0, 2.62), mat('HatBlack', 0x222222, 0, .7), g, 24, 6)
        for s in (-1, 1):
            sphere(f'eye{i}{s}', .07, (s * .11, -.26, 2.45), mat('EyeWhite', 0xf4f0e8, 0, .6), g, 12, 8, (1, .5, 1))
            sphere(f'pupil{i}{s}', .035, (s * .11, -.29, 2.45), mat('Pupil', 0x111111, 0, .6), g, 8, 6)
            sphere(f'brow{i}{s}', .05, (s * .13, -.25, 2.56), mat('BrowBlack', 0x222222, 0, .7), g, 8, 6, (2, .6, .6))
        sphere(f'nose{i}', .08, (0, -.3, 2.33), wood, g, 12, 8, (.9, 1, 1.4))
        box(f'mouth{i}', (.22, .03, .05), (0, -.27, 2.18), mat('MouthRed', DAN['red'], 0, .6), g, bev=.015)
        for s in (-1, 1): box(f'fang{i}{s}', (.03, .02, .06), (s * .07, -.285, 2.14), mat('EyeWhite', 0xf4f0e8, 0, .6), g)
        ktext(f'inscription{i}', '\n'.join(txt), .14, (0, -.23, 1.85), mat('InkBlack', 0x1a1a1a, 0, .6), g, .003)
        clip(g, 'creak', 'rotation_euler', cyck(5, [(0, 0, 0), (0, .015 * (1 if i else -1), 0)]))
    lathe('mound', [(0, .1), (1.8, 0)], (0, 0, 0), mat('Earth', 0x8a6a48, 0, .95), rt, 32)
    rest(0)

# ------------------------------------------------------------ jangdokdae: stone terrace with onggi jars, lids lift ('peek')
def onggi_terrace(rt):
    st = M_granite(); og = mat('Onggi', 0x4a2c1c, 0, .35, coat=.4)
    box('terrace', (3.2, 2.0, .35), (0, 0, .175), st, rt, bev=.03)
    rnd = random.Random(2)
    for k in range(9):
        x = -1.15 + (k % 4) * .78 + (k // 4) * .3; y = -.5 + (k // 4) * .6
        if k >= 8: x, y = 1.2, .55
        sc = .7 + .3 * rnd.random()
        g = node(f'jar{k}', rt, (x, y, .35))
        lathe(f'jar_body{k}', [(0, 0), (.18 * sc, 0), (.32 * sc, .25 * sc), (.34 * sc, .4 * sc), (.24 * sc, .65 * sc), (.18 * sc, .7 * sc), (0, .7 * sc)], (0, 0, 0), og, g, 32)
        torus(f'jar_rim{k}', .18 * sc, .02, (0, 0, .7 * sc), og, g, 24, 6)
        for j in range(2): sphere(f'handle{k}{j}', .03, ((j * 2 - 1) * .3 * sc, 0, .45 * sc), og, g, 8, 6, (1, 1.8, .6))
        lid = node(f'lid{k}', g, (0, 0, .72 * sc))
        lathe(f'lid_body{k}', [(0, .07 * sc), (.12 * sc, .06 * sc), (.2 * sc, .0), (0, 0)], (0, 0, 0), og, lid, 32)
        if k == 2:
            clip(lid, 'peek', 'location', [(0, (0, 0, .72 * sc)), (.5, (0, 0, .72 * sc)), (1.0, (.15, 0, .72 * sc + .25)), (2.5, (.15, 0, .72 * sc + .25)), (3.0, (0, 0, .72 * sc))])
            clip(lid, 'peek', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.0, (0, .5, 0)), (2.5, (0, .5, 0)), (3.0, (0, 0, 0))])
            lathe('doenjang', [(0, .62 * sc), (.2 * sc, .62 * sc)], (0, 0, 0), mat('Doenjang', 0x7a5a2a, 0, .7), g, 24, close_bot=False)
    for k in range(4): lathe(f'pebble{k}', [(0, .04), (.08, 0)], (-1.4 + k * .9, -.9, .35), st, rt, 10)
    rest(0)

# ------------------------------------------------------------ janggu hourglass drum with sticks ('play')
def janggu(rt):
    red = mat('JangguRed', DAN['red'], 0, .4, coat=.6)
    g = node('drum', rt, (0, 0, .45), (0, math.pi / 2, 0))
    lathe('body', [(0, -.32), (.2, -.32), (.2, -.28), (.12, -.15), (.05, -.04), (.05, .04), (.12, .15), (.2, .28), (.2, .32), (0, .32)], (0, 0, 0), red, g, 40)
    for s in (-1, 1):
        cyl(f'head{s}', .26, .015, (0, 0, s * .325 - (.015 if s > 0 else 0)), mat('Hide', 0xf3e6c8, 0, .7), g, 40)
        torus(f'hoop{s}', .26, .015, (0, 0, s * .325), mat('HoopRed', 0x8e1d1a, 0, .6), g, 40, 6)
    for k in range(12):
        a = k * 2 * math.pi / 12
        stick(f'cord{k}', (math.cos(a) * .25, math.sin(a) * .25, -.31), (math.cos(a + .26) * .25, math.sin(a + .26) * .25, .31), .006, mat('CordRed', 0xd84a3a, 0, .7), g, 4)
    stand = [stick(f'stand{s}', (s * .2, -.15, 0), (s * .12, 0, .3), .02, M_dark_wood(), rt, 6) for s in (-1, 1)]
    for s, nm in ((-1, 'gungchae'), (1, 'yeolchae')):
        k = node(f'stick_{nm}', rt, (s * .38, -.25, .75))
        stick(f'{nm}_shaft', (0, 0, 0), (0, .25, -.2), .008, M_wood(), k, 6)
        if s < 0: sphere(f'{nm}_ball', .025, (0, .26, -.21), M_wood(), k, 10, 6)
        clip(k, 'play', 'rotation_euler', cyck(.6 if s < 0 else .3, [(0, 0, 0), (.5, 0, 0)]))
    rest(0)

# ------------------------------------------------------------ Hahoe mask (yangban): crescent eyes, separate hinged jaw ('laugh')
def hahoe_mask(rt):
    wood = mat('MaskWood', 0xd9b27a, 0, .55, coat=.2)
    g = node('mask', rt, (0, 0, .5))
    bm = bmesh.new(); rows = []
    for j in range(13):
        v = j / 12; z = .1 - .4 * v
        w = .17 * math.sin(math.pi * (.15 + .7 * v)) + .03
        rows.append([bm.verts.new((w * math.sin(a), -.1 * math.cos(a) - .04 * math.sin(math.pi * v), z)) for a in [-math.pi / 2 + math.pi * i / 12 for i in range(13)]])
    for a, b in zip(rows, rows[1:]):
        for i in range(12): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    face = from_bm('face', bm, wood, g); shade(face, True, 50)
    face.modifiers.new('sol', 'SOLIDIFY').thickness = .012
    for s in (-1, 1):
        torus(f'eye_arc{s}', .045, .006, (s * .065, -.147, -.04), mat('MaskInk', 0x1d1410, 0, .7), g, 16, 4, rot=(math.pi / 2, 0, 0), arc=math.pi * .9, a0=math.pi * 1.05)
        sphere(f'brow{s}', .05, (s * .07, -.13, .02), mat('MaskInk', 0x1d1410, 0, .7), g, 10, 6, (1.3, .3, .2))
        sphere(f'cheek{s}', .04, (s * .09, -.14, -.12), mat('Blush', 0xe08a6a, 0, .7, alpha=.6), g, 10, 6, (1, .3, 1))
        for k in range(3): sphere(f'wrinkle{s}{k}', .012, (s * (.1 + k * .012), -.135, -.07 - k * .02), mat('MaskInk', 0x1d1410, 0, .7), g, 6, 4, (2.2, .5, .5))
    sphere('nose', .035, (0, -.16, -.09), wood, g, 12, 8, (.8, 1, 1.5))
    jw = node('jaw', g, (0, -.08, -.2))
    sphere('chin', .09, (0, -.01, -.06), wood, jw, 16, 10, (1.5, .35, .6))
    box('mouth_line', (.1, .01, .008), (0, -.045, -.02), mat('MaskInk', 0x1d1410, 0, .7), jw)
    for s in (-1, 1): tube(f'jaw_cord{s}', [(s * .1, -.02, .02), (s * .1, -.04, -.01)], .004, mat('Cord', 0x6a4a2a, 0, .8), jw, 4)
    clip(jw, 'laugh', 'rotation_euler', cyck(.8, [(0, 0, 0), (.25, 0, 0)]))
    clip(g, 'laugh', 'rotation_euler', cyck(1.6, [(0, 0, 0), (-.08, 0, .06), (0, 0, 0), (-.08, 0, -.06)]))
    cyl('stand_post', .01, .45, (0, .03, 0), M_dark_wood(), rt, 8)
    cyl('stand_base', .1, .02, (0, .03, 0), M_dark_wood(), rt, 20)
    rest(0)

# ------------------------------------------------------------ paengi spinning top on ice + yeon kite (bangpae-yeon) ('spin', 'fly')
def folk_toys(rt):
    lathe('ice', [(0, .02), (1.2, .02), (1.2, 0), (0, 0)], (0, 0, 0), mat('IcePatch', 0xdff3ff, 0, .05, alpha=.8, coat=1), rt, 48)
    tp = node('top', rt, (0, 0, .02))
    lathe('top_body', [(0, 0), (.02, .01), (.08, .1), (.1, .13), (.09, .16), (0, .16)], (0, 0, 0), M_wood(), tp, 32)
    for k in range(3): torus(f'top_band{k}', .095 - k * .02, .005, (0, 0, .135 - k * .02), mat(['BandRed', 'BandBlue', 'BandYellow'][k], [DAN['red'], DAN['blue'], DAN['yellow']][k], 0, .5), tp, 24, 4)
    clip(tp, 'spin', 'rotation_euler', [(0, (.06, 0, 0)), (.5, (.06, 0, 2 * math.pi))], linear=True)
    wh = node('whip', rt, (.5, -.3, .5))
    stick('whip_handle', (0, 0, 0), (-.1, .05, .3), .01, M_wood(), wh, 6)
    tube('whip_cord', [(-.1, .05, .3), (-.3, .1, .25), (-.4, .2, .1)], .004, mat('Cord', 0x6a4a2a, 0, .8), wh, 4)
    kt = node('kite', rt, (-.6, .6, 2.2))
    box('kite_paper', (.6, .005, .75), (0, 0, 0), mat('Hanji', 0xfaf5e8, 0, .8, double=True), kt)
    torus('kite_hole', .1, .008, (0, -.004, .02), mat('KiteRim', 0x333333, 0, .7), kt, 24, 4, rot=(math.pi / 2, 0, 0))
    box('kite_band_top', (.6, .006, .1), (0, 0, .32), mat('KiteRed', DAN['red'], 0, .6), kt)
    box('kite_band_bot', (.6, .006, .12), (0, 0, -.31), mat('KiteBlue', DAN['blue'], 0, .6), kt)
    for s in (-1, 1): stick(f'kite_spar{s}', (-.3, 0, s * .37), (.3, 0, -s * .37), .004, M_wood(), kt, 4)
    tube('kite_line', [(0, 0, -.1), (.4, -.2, -1.0), (1.0, -.6, -2.0)], .002, mat('Line', 0xffffff, 0, .6), kt, 4)
    clip(kt, 'fly', 'location', cyck(4, [(-.6, .6, 2.2), (-.5, .6, 2.35), (-.7, .6, 2.25)]))
    clip(kt, 'fly', 'rotation_euler', cyck(4, [(0, .1, 0), (0, -.1, .1), (0, .05, -.05)]))
    rest(0)

# ------------------------------------------------------------ sotdae: wooden bird poles at a village entrance ('sway')
def sotdae(rt):
    wood = mat('SotdaeWood', 0x8b7355, 0, .85)
    lathe('stone_base', [(0, .25), (.6, .2), (.8, 0)], (0, 0, 0), M_granite(), rt, 24)
    for i, (x, y, H) in enumerate(((0, 0, 4.0), (.5, .3, 3.4), (-.45, .25, 3.0))):
        g = node(f'pole{i}', rt, (x, y, 0))
        cyl(f'pole_shaft{i}', .07, H, (0, 0, 0), wood, g, 12, r2=.05)
        bd = node(f'bird{i}', g, (0, 0, H), (0, 0, i * .8))
        sphere(f'bird_body{i}', .14, (0, 0, .05), wood, bd, 16, 8, (.7, 1.6, .7))
        stick(f'bird_neck{i}', (0, -.15, .08), (0, -.28, .2), .03, wood, bd, 6)
        sphere(f'bird_head{i}', .05, (0, -.3, .22), wood, bd, 10, 6, (1, 1.3, 1))
        box(f'bird_tail{i}', (.12, .14, .02), (0, .25, .1), wood, bd)
        clip(g, 'sway', 'rotation_euler', cyck(4 + i * .7, [(0, .012, 0), (.008, -.012, 0)]))
    for k in range(5): tube(f'straw_rope{k}', [(-.1 + k * .03, .05, 1.0 + k * .05), (.1 + k * .02, -.05, .9 + k * .05)], .015, mat('Straw', 0xcdb17a, 0, .9), rt, 4)
    rest(0)

# ------------------------------------------------------------ taegeuk fan (folding hanji fan) opens / closes ('open')
def taegeuk_fan(rt):
    g = node('fan', rt, (0, 0, .5))
    ribs = []
    n = 15
    for k in range(n):
        r = node(f'rib{k}', g)
        box(f'rib_stick{k}', (.012, .002, .32), (0, 0, .16), M_dark_wood(), r)
        cols = [DAN['red'], DAN['blue'], DAN['yellow']]
        box(f'leaf{k}', (.05, .0015, .22), (.018, .002, .22), mat(f'FanLeaf{k % 3}', cols[(k * 3 // n) % 3], 0, .6, double=True), r)
        ribs.append(r)
    for k, r in enumerate(ribs):
        a_open = -1.2 + 2.4 * k / (n - 1)
        r.rotation_euler = (0, a_open, 0)
        clip(r, 'open', 'rotation_euler', [(0, (0, a_open * .03, 0)), (.8, (0, a_open, 0)), (2.5, (0, a_open, 0)), (3.2, (0, a_open * .03, 0))])
    sphere('rivet', .012, (0, .004, 0), M_brass(), g, 10, 6)
    tube('tassel', [(0, 0, 0), (0, .02, -.1), (.02, .02, -.2)], .006, mat('Tassel', DAN['red'], 0, .8), g, 4)
    cyl('fan_stand', .015, .5, (0, .03, 0), M_dark_wood(), rt, 8)
    cyl('fan_stand_base', .08, .02, (0, .03, 0), M_dark_wood(), rt, 20)
    rest(1.5)

ASSETS = {'ka_cheomseongdae': cheomseongdae, 'ka_turtle_ship': turtle_ship, 'ka_haetae': haetae, 'ka_bell_pavilion': bell_pavilion,
          'ka_lotus_lanterns': lotus_lanterns, 'ka_jangseung': jangseung, 'ka_onggi_terrace': onggi_terrace, 'ka_janggu': janggu,
          'ka_hahoe_mask': hahoe_mask, 'ka_folk_toys': folk_toys, 'ka_sotdae': sotdae, 'ka_taegeuk_fan': taegeuk_fan}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
