"""Yeouido landmarks, modelled at their real sizes (approximate, from public knowledge; no map data):
63 Building, Parc1 (two towers, the hotel and The Hyundai Seoul), IFC Seoul (three office towers, Conrad, mall pavilions),
the National Assembly, KBS, LG Twin Towers, FKI Tower, Full Gospel Church, KRX. Each one is a function
f(parent, x, y, rz) that builds around its own centre, so the island set can place it and it also exports on its own."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_yd_kit import *
from a_hero_arch import node
from lm_common import run

def _node(parent, name, x, y, rz):
    n = node(name, parent, (x, y, 0), (0, 0, rz)); return n

def taper_block(b, w0, w1, d0, d1, z0, z1, style, cx=0.0):
    """box whose width/depth change linearly with height; windows keep vertical columns (u from world x/y)"""
    m = fmat(style); tw, th = TILE[style]
    P = [(-w0 / 2, -d0 / 2), (w0 / 2, -d0 / 2), (w0 / 2, d0 / 2), (-w0 / 2, d0 / 2)]
    Q = [(-w1 / 2, -d1 / 2), (w1 / 2, -d1 / 2), (w1 / 2, d1 / 2), (-w1 / 2, d1 / 2)]
    for i in range(4):
        a0, c0, a1, c1 = P[i], P[(i + 1) % 4], Q[i], Q[(i + 1) % 4]
        k = 0 if i % 2 == 0 else 1     # front/back use x, ends use y
        b.face([(a0[0] + cx, a0[1], z0), (c0[0] + cx, c0[1], z0), (c1[0] + cx, c1[1], z1), (a1[0] + cx, a1[1], z1)],
               [(a0[k] / tw, z0 / th), (c0[k] / tw, z0 / th), (c1[k] / tw, z1 / th), (a1[k] / tw, z1 / th)], m)
        sh = lambda p: (p[0] + cx, p[1])
        b.skin(sh(a0), sh(c0), sh(a1), sh(c1), z0, z1, m, a0[k] if i < 2 else -a0[k])
    return Q

# ------------------------------------------------------------------ 63 Building
def b63(parent, x=0, y=0, rz=0):
    """249 m gold-glass tower: floor plates shrink toward the top, ends cut on the diagonal; 63 Square podium"""
    n = _node(parent, 'yd_63', x, y, rz); rnd = random.Random(63)
    b = B(); GOLDF = M('GoldFin', 0xc69a44, 1, .25)
    # podium: 3 floors of dark glass with the aquarium/mall entrances
    pod = chamfer(0, 6, 110, 52, 8)
    b.prism(pod, 0, 6, (fmat('shop2'), TILE['shop2']), zref=0)
    b.prism(pod, 6, 17, (fmat('cw_bronze'), TILE['cw_bronze']), zref=6, cap=fmat('roof'))
    rooftop_small(b, pod, 17, rnd)
    # main shaft, in 6 stacked tapers so the side profile steps like the real one
    W0, W1, D = 56.0, 26.0, 28.0; H = 249.0
    segs = [(17, 60), (60, 105), (105, 150), (150, 195), (195, 232), (232, 249)]
    for z0, z1 in segs:
        f0 = (z0 - 17) / (H - 17); f1 = (z1 - 17) / (H - 17)
        w0 = W0 + (W1 - W0) * f0 ** 1.25; w1 = W0 + (W1 - W0) * f1 ** 1.25
        taper_block(b, w0, w1, D, D * (1 - .12 * f1), z0, z1, 'cw_gold')
        b.box((0, -D / 2 - .2, z1 - .3), (w1 + .4, .5, .6), GOLDF)        # gold ledge at each step
        b.box((0, D / 2 + .2, z1 - .3), (w1 + .4, .5, .6), GOLDF)
    # vertical gold mullion fins on the long faces every 3 m
    for i in range(-9, 10):
        xx = i * 3.0
        if abs(xx) < W1 / 2: b.box((xx, -D / 2 - .25, (17 + 232) / 2), (.18, .5, 232 - 17), GOLDF)
    # crown: the 63 ART deck and the sloped top with the antenna
    b.box((0, 0, 249.5), (W1 - 2, D * .85 - 2, 1.0), fmat('roof'))
    b.box((0, 0, 253), (10, 10, 6), CONC(), sc=4)
    b.cyl((0, 0, 256), .6, 22, STEEL(), 8)
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * (W1 / 2 - 1), sy * (D * .42), 250.4), (.4, .4, .4), RED())
    b.box((0, 0, 278.3), (.5, .5, .5), RED())
    b.done('yd_63_body', n)
    t = text('yd_63_sign', '63', 9, (W0 / 2 - 14, -D / 2 - .6, 30), SIGNW(), n, .3)
    return n

# ------------------------------------------------------------------ Parc1 + The Hyundai Seoul
def red_frame_tower(b, cx, cy, w, d, H, style, rnd, crown=26):
    """Parc1 tower: glass box held by red mega columns at the corners that rise past the roof, red belt trusses"""
    REDF = M('Parc1Red', 0xd3402a, 0, .45, coat=.3)
    poly = rect(cx, cy, w, d)
    lobby(b, poly, 0, 12, rnd)
    b.prism(poly, 12, H, (fmat(style), TILE[style]), zref=0, uoff=rnd.uniform(0, 30))
    b.face([(x, y, H) for x, y in poly], [(x / 6, y / 6) for x, y in poly], fmat('roof'))
    rooftop(b, inset(poly, 4), H, rnd, tall=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((cx + sx * (w / 2 + 1.2), cy + sy * (d / 2 + 1.2), (H + crown) / 2), (4.2, 4.2, H + crown), REDF, sc=6)
    for zb in (H * .3, H * .62, H * .95):     # outrigger belts
        for sy in (-1, 1): b.box((cx, cy + sy * (d / 2 + .7), zb), (w + 4.8, 1.4, 6.0), REDF, sc=6)
        for sx in (-1, 1): b.box((cx + sx * (w / 2 + .7), cy, zb), (1.4, d + 4.8, 6.0), REDF, sc=6)
    b.box((cx, cy, H + crown - 1.5), (w + 4.8, d + 4.8, 3.0), REDF, sc=6, top=True)

def bparc1(parent, x=0, y=0, rz=0):
    n = _node(parent, 'yd_parc1', x, y, rz); rnd = random.Random(1)
    b = B()
    red_frame_tower(b, -60, 40, 56, 40, 333, 'cw_silver', rnd)
    red_frame_tower(b, 30, 60, 50, 36, 256, 'cw_silver', rnd, 20)
    office(n, 'yd_parc1_hotel', chamfer(85, -10, 44, 30, 5), 48, 'cw_dark', rnd, crown='frame')
    b.done('yd_parc1_towers', n)
    hyundai(n, -10, -95, 0)
    return n

def hyundai(parent, x, y, rz):
    """The Hyundai Seoul: 8-floor department store wrapped in white horizontal louvre bands, glass roof over the atrium,
    the roof garden"""
    n = _node(parent, 'yd_thehyundai', x, y, rz); rnd = random.Random(5)
    b = B(); WH = M('HyundaiBand', 0xf1efe9, 0, .45); GL = M('HyundaiGlass', 0x3d4c55, .2, .08, emit=0xffe6c2, emit_s=.5)
    poly = chamfer(0, 0, 170, 100, 20, round_n=5)
    b.prism(poly, 0, 7, (fmat('shop'), TILE['shop']))
    b.prism(inset(poly, .6), 7, 42, (GL, (8, 8)))
    for k in range(8):   # wavy white bands, each floor shifted a little in/out
        z = 7 + k * 4.4
        ring = inset(poly, -.8 - .6 * math.sin(k * .9))
        b.prism(ring, z + 2.6, z + 4.4, (WH, (6, 6)))
        b.face([(xx, yy, z + 4.4) for xx, yy in ring], [(xx / 9, yy / 9) for xx, yy in ring], WH)
    b.face([(xx, yy, 42) for xx, yy in poly], [(xx / 6, yy / 6) for xx, yy in poly], fmat('roof'))
    b.box((0, 0, 43.5), (70, 32, 3), M('AtriumRoof', 0xbcd0d6, .3, .05, alpha=.5, double=True))
    b.box((55, 0, 42.5), (40, 60, 1.0), M('RoofLawn', 0xffffff, 0, .9, tex='grass_col.jpg'), sc=3)
    b.done('yd_thehyundai_body', n)
    for i in range(10): tree_real(n, (45 + (i % 5) * 7, -20 + (i // 5) * 40, 43), i * 1.3, 'zelkova', .7)
    t = text('yd_thehyundai_sign', 'THE HYUNDAI', 4, (0, -51.5, 30), M('HyundaiSign', 0x2f2f2f, 0, .4, emit=0xffffff, emit_s=1.5), n, .2)
    return n

# ------------------------------------------------------------------ IFC Seoul
def slant_tower(b, poly, H, slope, style, rnd, dirx=1.0, lobby_h=10):
    """glass tower whose roof is cut on a slant (IFC style); slope = metres of drop across the plan"""
    xs = [p[0] for p in poly]; x0, x1 = min(xs), max(xs)
    ztop = lambda x, y: H - slope * ((x - x0) / (x1 - x0) if dirx > 0 else (x1 - x) / (x1 - x0))
    lobby(b, poly, 0, lobby_h, rnd)
    prism_top(b, poly, lobby_h, ztop, (fmat(style), TILE[style]), cap=M('SlantGlass', 0x6f8796, .6, .1))
    # a frame along the slanted edge
    b.prism(poly, H - slope - 2, H - slope - 1.4, (M('IFCFrame', 0xd5d9dc, .8, .3), (6, 6)))

def bifc(parent, x=0, y=0, rz=0):
    n = _node(parent, 'yd_ifc', x, y, rz); rnd = random.Random(2)
    b = B()
    slant_tower(b, chamfer(-70, 30, 58, 44, 6), 284, 22, 'cw_blue', rnd)          # Three IFC
    slant_tower(b, chamfer(5, 75, 50, 38, 5), 155, 14, 'cw_blue', rnd, -1)       # One IFC
    slant_tower(b, chamfer(75, 40, 48, 36, 5), 140, 14, 'cw_blue', rnd)          # Two IFC
    slant_tower(b, chamfer(70, -55, 44, 30, 5), 199, 16, 'cw_silver', rnd, -1)   # Conrad
    mall = rect(0, -10, 150, 70)
    b.prism(mall, 0, 8, (fmat('shop2'), TILE['shop2']))
    b.face([(xx, yy, 8) for xx, yy in mall], [(xx / 8, yy / 8) for xx, yy in mall], M('MallRoofDeck', 0x8f9293, 0, .7, tex='paving_col.jpg'))
    PG = M('PavilionGlass', 0xa5c0c8, .1, .03, alpha=.35, double=True); PF = M('PavilionFrame', 0xe3e5e6, .8, .3)
    for (px, py, s) in ((-40, -15, 26), (5, -25, 30), (45, -8, 24)):   # the three glass cubes over the mall
        b.box((px, py, 8 + s / 2), (s, s, s), PG, top=True)
        for k in range(1, 4):
            b.box((px, py - s / 2, 8 + k * s / 4), (s + .1, .25, .25), PF); b.box((px - s / 2, py, 8 + k * s / 4), (.25, s + .1, .25), PF)
            b.box((px + s / 2, py, 8 + k * s / 4), (.25, s + .1, .25), PF); b.box((px, py + s / 2, 8 + k * s / 4), (s + .1, .25, .25), PF)
    b.done('yd_ifc_towers', n)
    text('yd_ifc_sign', 'IFC', 6, (-70, -1, 250), SIGNW(), n, .3)
    return n

# ------------------------------------------------------------------ National Assembly
def bassembly(parent, x=0, y=0, rz=0):
    """122 m square granite hall on a stepped plinth, 24 square columns, broad cornice, green dome, front lawn and fountain"""
    n = _node(parent, 'yd_assembly', x, y, rz); rnd = random.Random(3)
    ST = M('Granite', 0xd8d3c8, 0, .55, ntex='concrete_nrm.jpg', nstr=.4); STD = M('GraniteDark', 0x9d978c, 0, .6)
    b = B()
    for k, (w, h) in enumerate(((150, 1.5), (140, 3.0), (130, 4.5))):     # stepped plinth
        b.box((0, 0, h - .75), (w, w, 1.5), ST, sc=3)
    b.box((0, -80, 1.5), (60, 30, 3.0), ST, sc=2)       # grand stair block
    for k in range(10): b.box((0, -95 + k * 1.5, .15 + k * .3), (60, 1.5, .3), ST, sc=2)
    core = rect(0, 0, 100, 100)
    b.prism(core, 4.5, 34, (fmat('stone_grey'), TILE['stone_grey']), zref=4.5)
    for s in range(4):   # 6 columns per face plus the corners: 24 in all
        for i in range(7):
            t = -57 + i * 19
            px, py = [(t, -61), (61, t), (-t, 61), (-61, -t)][s]
            if i == 6: continue
            b.box((px, py, 19.5), (3.0, 3.0, 30), ST, sc=4)
    b.box((0, 0, 36), (128, 128, 4), ST, sc=4, mtop=fmat('roof'))       # cornice slab
    b.box((0, 0, 38.6), (124, 124, 1.2), STD, sc=4, mtop=fmat('roof'))
    b.cyl((0, 0, 39.2), 33, 6, ST, 48)                                 # drum
    b.done('yd_assembly_hall', n)
    dome = lathe('yd_assembly_dome', [(32.5, 0), (31, 5), (27, 10), (20, 14.5), (11, 17.2), (0, 18)], (0, 0, 45.2),
                 M('DomeCopper', 0x5f8f7a, .55, .45), n, 64, angle=40, close_bot=False)
    lan = cyl('yd_assembly_lantern', 2.2, 3, (0, 0, 63), ST, n, 16)
    # lawn, fountain and the paths out to the gate
    g = B(); GR = M('Grass', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8); PV = M('Paving', 0xa9a7a2, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.6)
    g.quad_uvm([(-200, -260, .03), (200, -260, .03), (200, 160, .03), (-200, 160, .03)], GR, 6)
    g.quad_uvm([(-12, -260, .06), (12, -260, .06), (12, -95, .06), (-12, -95, .06)], PV, 3)
    g.cyl((0, -170, 0), 22, .8, ST, 40, top=False); g.cyl((0, -170, .05), 21, .6, M('FountainWater', 0x5a7a86, 0, .05, coat=1), 40)
    g.cyl((0, -170, .6), 2.5, 2.0, ST, 16)
    g.done('yd_assembly_grounds', n)
    for i in range(36):
        a = i / 36 * 2 * math.pi
        tree_real(n, (math.cos(a) * 175 + rnd.uniform(-5, 5), math.sin(a) * 175 * .9 - 40, 0), rnd.uniform(0, 6), 'pine' if False else 'park', rnd.uniform(.9, 1.2))
    return n

# ------------------------------------------------------------------ KBS
def bkbs(parent, x=0, y=0, rz=0):
    n = _node(parent, 'yd_kbs', x, y, rz); rnd = random.Random(4)
    _, zm = office(n, 'yd_kbs_main', rect(0, 0, 90, 34), 12, 'stone_beige', rnd, podium=('cw_dark', 2))
    office(n, 'yd_kbs_annex', rect(80, 60, 56, 30), 16, 'cw_silver', rnd)
    b = B()
    b.box((-30, 0, zm + 9), (14, 14, 18), CONC(), sc=4)              # antenna base on the main roof
    for k in range(4): b.cyl((-30, 0, zm + 18 + k * 14), 2.4 - k * .5, 14, M('MastRedWhite' + str(k % 2), [0xd8d8d6, 0xd3402a][k % 2], .3, .5), 8)
    for k in range(6): b.box((-30, 0, zm + 18 + k * 9), (.4, .4, .4), RED())
    b.done('yd_kbs_mast', n)
    for i, (dx, dy) in enumerate(((20, -5), (30, 6))):
        d = lathe(f'yd_kbs_dish{i}', [(0, 0), (3, .6), (5.5, 2.2), (5.6, 2.3)], (dx, dy, zm + 5), PAINTW(), n, 32, close_top=False)
        d.rotation_euler = (math.radians(-35), 0, math.radians(30 + i * 40))
    text('yd_kbs_sign', 'KBS', 7, (35, -17.6, zm - 8), M('KBSSign', 0x16408f, 0, .4, emit=0x3f7fff, emit_s=2), n, .3)
    return n

# ------------------------------------------------------------------ LG Twin Towers
def blgtwin(parent, x=0, y=0, rz=0):
    n = _node(parent, 'yd_lgtwin', x, y, rz); rnd = random.Random(6)
    for i, sx in enumerate((-45, 45)):
        office(n, f'yd_lgtwin_{"ew"[i]}', chamfer(sx, 0, 58, 28, 9), 34, 'cw_bronze', rnd, crown='frame')
    lowrise(n, 'yd_lgtwin_podium', rect(0, 0, 60, 30), 3, 'cw_bronze', rnd)
    for sx in (-45, 45):
        text(f'yd_lgtwin_sign{sx}', 'LG', 6, (sx, -14.6, 128), M('LGRed', 0xa50034, 0, .4, emit=0xff2060, emit_s=2), n, .3)
    return n

# ------------------------------------------------------------------ FKI Tower
def bfki(parent, x=0, y=0, rz=0):
    n = _node(parent, 'yd_fki', x, y, rz); rnd = random.Random(8)
    b = B()
    # facade bulges out on two faces and leans back near the top
    zs = [0, 40, 80, 120, 160, 200, 245]
    for k in range(len(zs) - 1):
        z0, z1 = zs[k], zs[k + 1]
        w0 = 54 + 6 * math.sin(math.pi * z0 / 245); w1 = 54 + 6 * math.sin(math.pi * z1 / 245)
        taper_block(b, w0, w1 - (8 if k == len(zs) - 2 else 0), 40, 40 - (10 if k == len(zs) - 2 else 0), z0, z1, 'cw_dark')
    FIN = M('FKIFin', 0xe9ecee, .6, .3)
    for i in range(-7, 8):      # white vertical fins on the long faces, bowing with the facade
        for sy in (-1, 1):
            for k in range(len(zs) - 2):
                z0, z1 = zs[k], zs[k + 1]; xx = i * 3.6
                b.box((xx, sy * 20.3, (z0 + z1) / 2), (.35, .6, z1 - z0), FIN)
    b.box((0, 0, 245.5), (44, 28, 1.0), fmat('roof'))
    b.cyl((0, 0, 246), .5, 12, STEEL(), 8); b.box((0, 0, 258.3), (.5, .5, .5), RED())
    b.done('yd_fki_body', n)
    text('yd_fki_sign', 'FKI', 5, (0, -20.8, 225), SIGNW(), n, .3)
    return n

# ------------------------------------------------------------------ Full Gospel Church
def bgospel(parent, x=0, y=0, rz=0):
    n = _node(parent, 'yd_gospel', x, y, rz); rnd = random.Random(9)
    WH = M('ChurchWhite', 0xece9e1, 0, .55)
    b = B()
    b.cyl((0, 0, 0), 46, 22, WH, 48, top=False)
    for i in range(24):     # buttress ribs round the sanctuary
        a = i / 24 * 2 * math.pi; b.box((46.5 * math.cos(a), 46.5 * math.sin(a), 11), (1.6, 1.6, 22), WH, rz=a)
    b.done('yd_gospel_drum', n)
    lathe('yd_gospel_roof', [(47, 0), (44, 4), (36, 9), (24, 12.5), (10, 14), (0, 14.3)], (0, 0, 22), M('ChurchRoof', 0x8d9497, .4, .45), n, 64, close_bot=False)
    c = B()
    c.box((60, -30, 25), (8, 8, 50), WH, sc=4, mtop=fmat('roof'))
    c.box((60, -34.1, 44), (1.2, .3, 10), M('CrossRed', 0xe02020, 0, .4, emit=0xff2020, emit_s=4))
    c.box((60, -34.1, 46), (5, .3, 1.2), M('CrossRed', 0xe02020, 0, .4, emit=0xff2020, emit_s=4))
    c.done('yd_gospel_tower', n)
    office(n, 'yd_gospel_hall', rect(-75, 40, 60, 30), 9, 'stone_beige', rnd)
    return n

# ------------------------------------------------------------------ KRX (Korea Exchange)
def bkrx(parent, x=0, y=0, rz=0):
    n = _node(parent, 'yd_krx', x, y, rz); rnd = random.Random(10)
    office(n, 'yd_krx_main', rect(0, 0, 64, 36), 22, 'stone_grey', rnd, podium=('stone_red', 1))
    text('yd_krx_sign', 'KRX', 4, (0, -24.2, 12), SIGNW(), n, .2)
    return n

LANDMARKS = {'ka_yd_63': b63, 'ka_yd_parc1': bparc1, 'ka_yd_ifc': bifc, 'ka_yd_assembly': bassembly, 'ka_yd_kbs': bkbs,
             'ka_yd_lgtwin': blgtwin, 'ka_yd_fki': bfki, 'ka_yd_gospel': bgospel, 'ka_yd_krx': bkrx}

def _solo(f):
    def g(rt):
        reset_protos(); f(rt, 0, 0, 0); rest(0)
    return g
ASSETS = {k: _solo(f) for k, f in LANDMARKS.items()}
if __name__ == '__main__': run(ASSETS)
