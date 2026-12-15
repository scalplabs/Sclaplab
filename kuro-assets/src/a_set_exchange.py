"""Set E2: stock exchange 'KURO EXCHANGE' (original design), walk-in. A neoclassical building on a stepped plaza
(six-column portico, pediment, bronze doors, flags) opens into a 40 x 50 m marble trading hall 18 m high: a coffered
ceiling with a long skylight, pilasters and tall arched windows, wall-long ticker bands, six round trading posts
with screen crowns and turning ticker drums, rows of trading desks with triple monitors, ~170 traders in coloured
jackets around the posts (some with hands up), paper slips on the floor, hanging lamps, and at the far end a
balcony with the opening-bell podium under a 24 m market wall (index chart and quote board).
Clips: 'illuminate', 'open' (front doors), 'scroll' (post ticker drums turn, 20 s loop), 'trade' (traders bob and
wave, 2 s loop), 'bell' (bell hammer rings, 3 s from 3 s), 'confetti' (paper falls over the floor from 3 s),
'flythrough' (40 s: plaza -> up the steps -> through the doors -> down the hall between the posts -> up to the
balcony -> turn to look down over the floor).
Props also exported alone: ka_trading_post ('scroll'), ka_trader_crowd ('trade'), ka_trading_desk, ka_opening_bell
('bell'), ka_market_wall, ka_exchange_facade ('open').
Run `python3 src/textures10.py` once first.
run: python3 a_set_exchange.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb
from a_set_datacenter import noc_desk, quad
from a_set_concert import confetti
from a_hero_arch import column, MARBLE, STONE, GOLD, BRONZE

U = math.pi / 2
GO = 3.0
FZ = 1.8                       # hall floor level (top of the steps)
HX, HY0, HY1, HH = 20.0, -8.0, 42.0, 18.0
FLOORM = lambda: mat('ExFloor', 0xffffff, 0, .25, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.3)
WALLM = lambda: mat('ExWall', 0xffffff, 0, .7, tex='stone_sand_col.jpg', ntex='stone_sand_nrm.jpg', nstr=.4)
CEIL = lambda: mat('ExCeiling', 0xf3ead8, 0, .6)
DGREEN = lambda: mat('ExPostGreen', 0x1f3a32, .3, .35, coat=.4)
TICK = lambda: mat('ExTicker', 0x000000, 0, .3, emit=0xffffff, emit_s=1.8, tex='ticker_tape.jpg', emit_tex=True)
MWALL = lambda: mat('ExMarketWall', 0x000000, 0, .3, emit=0xffffff, emit_s=1.6, tex='market_wall.jpg', emit_tex=True)
GLASS = lambda: mat('ExSkyGlass', 0xdfefff, 0, .03, transm=1, alpha=.2, ior=1.45, double=True)

def prism_xz(name, pts, y0, y1, m, parent):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area > 0: pts = pts[::-1]
    n = len(pts); verts = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj(name, verts, faces, m, parent); o.data.validate(); return o

def band(name, R, h, z, m, parent, urep=4.0, n=64):
    """open cylinder band (outward-facing) with u around"""
    verts, faces = [], []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        verts += [(R * math.cos(a), R * math.sin(a), z), (R * math.cos(a), R * math.sin(a), z + h)]
    for i in range(n): faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    o = mesh_obj(name, verts, faces, m, parent)
    uv = o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi = o.data.loops[li].vertex_index; i, top = vi // 2, vi % 2
            uv.data[li].uv = (-urep * i / n, top)
    return o

def trading_post(rt, R=2.4, t_scroll=20.0, phase=0.0):
    lathe('tp_counter', [(0, 0), (R, 0), (R, .95), (R + .12, 1.0), (R + .12, 1.1), (R - .5, 1.1), (R - .5, .95), (0, .95)], (0, 0, 0), DGREEN(), rt, 64)
    torus('tp_brass', R + .06, .03, (0, 0, .7), GOLD(), rt, 64, 6)
    cyl('tp_column', .55, 3.2, (0, 0, 1.0), DGREEN(), rt, 32)
    lathe('tp_cap', [(.55, 0), (1.9, .6), (1.9, .7), (.4, .75)], (0, 0, 4.0), DGREEN(), rt, 48)
    gl = node('tp_glow', rt)
    for k in range(8):
        a = k * math.pi / 4
        s = node(f'tp_scr{k}', gl, (math.cos(a) * 1.6, math.sin(a) * 1.6, 3.0), (0, 0, a + U))
        box(f'tp_bez{k}', (1.15, .06, .72), (0, .03, .36), mat('ExBezel', 0x101214, .3, .4), s)
        q = quad(f'tp_q{k}', 1.06, .62, MWALL(), s, (0, -.005, .05), 0, .5, 1)
        uvl = q.data.uv_layers[0]
        off = (k % 2) * .5
        for li, u in zip(range(4), ((off, 0), (off + .5, 0), (off + .5, 1), (off, 1))): uvl.data[li].uv = u
    dr = node('tp_drum', gl, (0, 0, 4.85))
    band('tp_ticker', 1.95, .55, 0, TICK(), dr, 3.0)
    torus('tp_drum_top', 1.95, .04, (0, 0, .57), GOLD(), dr, 64, 6)
    torus('tp_drum_bot', 1.95, .04, (0, 0, -.02), GOLD(), dr, 64, 6)
    clip(dr, 'scroll', 'rotation_euler', [(0, (0, 0, phase)), (t_scroll, (0, 0, phase + 2 * math.pi))], linear=True)
    for k in range(6):
        a = k * math.pi / 3 + .3
        place(lambda r: [box('tp_ph', (.2, .1, .02), (0, 0, 0), mat('ExPhone', 0x111214, .2, .5), r)], rt, f'tp_phone{k}', (math.cos(a) * (R - .2), math.sin(a) * (R - .2), 1.11), rz=a)
    glow_on(gl, .4)

def trading_post_prop(rt): trading_post(rt); finish(1.0)

JACKETS = [0x2a4f9e, 0xc8283a, 0xf0c02a, 0x2e8b57, 0x1d1f26, 0x6a3d9a, 0xe06a1a, 0x2a4f9e]
def traders(rt, spots, seed=3, name='tr'):
    """spots: list of (x, y, yaw). Box-built people in trading jackets, faces along yaw (0 = -y). 3 bob groups."""
    rnd = random.Random(seed); G = 3
    L = {g: {} for g in range(G)}
    def add(g, key, it): L[g].setdefault(key, []).append(it)
    for (px, py, yaw) in spots:
        g = rnd.randrange(G); h = rnd.uniform(1.62, 1.9); s = h / 1.75
        f = Vector((-math.sin(yaw), -math.cos(yaw), 0)); r = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = Vector((0, 0, 1))
        c = Vector((px, py, 0)); jk = rnd.choice(JACKETS)
        def bx(w, d, hh, off, key):
            add(g, key, (c + r * off[0] + f * off[1] + up * off[2], r * (w / 2), f * (d / 2), up * (hh / 2)))
        bx(.34 * s, .2 * s, .85 * s, (0, 0, .425 * s), 'pants')
        bx(.46 * s, .26 * s, .64 * s, (0, 0, 1.17 * s), f'j{jk:06x}')
        bx(.14 * s, .03 * s, .3 * s, (0, .135 * s, 1.28 * s), 'shirt')
        bx(.2 * s, .22 * s, .25 * s, (0, 0, 1.6 * s), 'skin')
        bx(.21 * s, .2 * s, .07 * s, (0, .02, 1.74 * s), 'hair')
        bx(.08 * s, .02 * s, .1 * s, (.12 * s, .14 * s, 1.36 * s), 'badge')
        q = rnd.random()
        if q < .3:
            bx(.1 * s, .1 * s, .6 * s, (.27 * s, .05, 1.74 * s), f'j{jk:06x}')
            bx(.08 * s, .02, .11 * s, (.27 * s, .06, 2.1 * s), 'paper')
            bx(.1 * s, .1 * s, .6 * s, (-.27 * s, 0, 1.15 * s), f'j{jk:06x}')
        elif q < .5:
            bx(.1 * s, .1 * s, .55 * s, (.27 * s, .12, 1.25 * s), f'j{jk:06x}')
            bx(.06 * s, .03 * s, .14 * s, (.15 * s, .14, 1.6 * s), 'phone')
            bx(.1 * s, .1 * s, .6 * s, (-.27 * s, 0, 1.15 * s), f'j{jk:06x}')
        else:
            for sx in (-1, 1): bx(.1 * s, .1 * s, .6 * s, (sx * .27 * s, 0, 1.15 * s), f'j{jk:06x}')
    MAT = {'pants': lambda: mat('ExPants', 0x22252b, 0, .8), 'shirt': lambda: mat('ExShirt', 0xf2f2f2, 0, .7), 'skin': lambda: mat('ExSkin', 0xd9a47a, 0, .6),
           'hair': lambda: mat('ExHair', 0x1a1612, 0, .8), 'badge': lambda: mat('ExBadge', 0xf8f8f0, 0, .5), 'paper': lambda: mat('ExPaper', 0xfafaf4, 0, .8),
           'phone': lambda: mat('ExPhone', 0x111214, .2, .5)}
    for g in range(G):
        gn = node(f'{name}_g{g}', rt)
        for key, it in L[g].items():
            m = MAT[key]() if key in MAT else mat(f'ExJacket{key[1:]}', int(key[1:], 16), 0, .7)
            gen_boxes(f'{name}_{key}{g}', it, m, gn)
        clip(gn, 'trade', 'location', [(k * .25, (0, 0, .05 * (.5 + .5 * math.sin(k * U + g * 2.1)))) for k in range(9)])
    return len(spots)

def face_center(x, y, cx, cy):
    """yaw so a person at (x,y) faces (cx,cy); yaw 0 faces -y"""
    dx, dy = cx - x, cy - y
    return math.atan2(-dx, -dy)

def crowd_prop(rt):
    rnd = random.Random(2); sp = []
    for k in range(16):
        a = 2 * math.pi * k / 16; x, y = math.cos(a) * 3.2, math.sin(a) * 3.2; sp.append((x, y, face_center(x, y, 0, 0)))
    traders(rt, sp); finish(1.0)

def trading_desk(rt): noc_desk(rt)
def trading_desk_prop(rt): trading_desk(rt); finish(1.0)

def opening_bell(rt, t0=GO):
    box('ob_plinth', (.9, .6, 1.05), (0, 0, .525), mat('ExWood', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), rt, bev=.03)
    stick('ob_post', (0, .1, 1.05), (0, .1, 1.7), .03, BRONZE(), rt, 8)
    stick('ob_arm', (0, .1, 1.7), (0, -.15, 1.7), .025, BRONZE(), rt, 8)
    lathe('ob_bell', [(0, .0), (.05, 0), (.08, -.04), (.11, -.16), (.17, -.28), (.19, -.31), (0, -.31)], (0, -.15, 1.7), GOLD(), rt, 40)
    hm = node('ob_hammer', rt, (.25, -.15, 1.55))
    stick('ob_handle', (0, 0, 0), (-.1, 0, -.02), .012, BRONZE(), hm, 6)
    sphere('ob_head', .03, (-.1, 0, -.02), BRONZE(), hm, 12, 6)
    k = [(0, (0, 0, 0)), (t0, (0, 0, 0))]
    for i in range(6): k += [(t0 + .25 * i + .1, (0, -.5, 0)), (t0 + .25 * i + .2, (0, 0, 0))]
    clip(hm, 'bell', 'rotation_euler', k + [(t0 + 3, (0, 0, 0))])
    text('ob_plaque', 'KURO', .09, (0, -.31, .8), GOLD(), rt, .01)

def bell_prop(rt): opening_bell(rt, 1.0); rest(0)

def market_wall(rt, W=24.0, H=9.0):
    box('mw_frame', (W + .6, .4, H + .6), (0, .2, H / 2), mat('ExBezel', 0x101214, .3, .4), rt)
    g = node('mw_glow', rt); quad('mw_screen', W, H, MWALL(), g, (0, -.01, 0)); glow_on(g, .3)

def market_wall_prop(rt): market_wall(rt); finish(1.0)

def facade(rt, w=34.0, H=14.0, doors_fly=None):
    """portico facing -y; front of the steps at y -6 local, building face at y 0, floor at FZ"""
    for k in range(6):
        box(f'fc_step{k}', (w + 4 - k * .4, 1.0, .3 * (k + 1)), (0, -10.0 + k * .8, .15 * (k + 1)), STONE(), rt)
    box('fc_podium', (w + 2, 6.2, FZ), (0, -3.1, FZ / 2), STONE(), rt)
    for k in range(6):
        x = -12.5 + k * 5
        column(f'fc_col{k}', (x, -4.0, FZ), H, .75, rt)
    box('fc_architrave', (w, 4.6, 1.2), (0, -2.1, FZ + H + .6), STONE(), rt, bev=.03)
    box('fc_frieze', (w, 4.4, 1.2), (0, -2.0, FZ + H + 1.8), STONE(), rt)
    box('fc_cornice', (w + 1.2, 5.2, .5), (0, -2.0, FZ + H + 2.65), MARBLE(), rt, bev=.05)
    gl = node('fc_glow', rt)
    text('fc_name', 'KURO EXCHANGE', 1.05, (0, -4.25, FZ + H + 1.45), GOLD(), rt, .08)
    prism_xz('fc_pediment', [(-w / 2 - .3, FZ + H + 2.9), (w / 2 + .3, FZ + H + 2.9), (0, FZ + H + 7.6)], -4.4, 0.0, STONE(), rt)
    rl = math.hypot(w / 2 + .3, 4.7)
    for sx in (-1, 1):
        box(f'fc_rake{sx}', (rl + .6, .5, .45), (sx * (w / 4 + .15), -4.45, FZ + H + 2.9 + 2.35), MARBLE(), rt, rot=(0, sx * math.atan2(4.7, w / 2 + .3), 0))
    box('fc_ped_base', (w + 1.2, .5, .4), (0, -4.45, FZ + H + 2.95), MARBLE(), rt)
    sphere('fc_medallion', 1.1, (0, -4.5, FZ + H + 4.6), GOLD(), rt, 32, 16, (1, .25, 1))
    # facade wall with 3 door openings, doors
    wall = []
    for x0, x1 in ((-w / 2, -7.5), (-4.5, -1.5), (1.5, 4.5), (7.5, w / 2)):
        wall.append(aabb((x1 - x0, .6, H), ((x0 + x1) / 2, .3, FZ + H / 2)))
    for x in (-6, 0, 6): wall.append(aabb((3.0, .6, H - 5.0), (x, .3, FZ + 5.0 + (H - 5.0) / 2)))
    gen_boxes('fc_wall', wall, WALLM(), rt)
    doors = []
    for k, x in enumerate((-6, 0, 6)):
        for s in (-1, 1):
            hn = node(f'fc_door{k}{s}', rt, (x + s * 1.5, .1, FZ), (0, 0, 0))
            box(f'fc_leaf{k}{s}', (1.45, .12, 4.9), (-s * .74, 0, 2.45), BRONZE(), hn, bev=.02)
            for j in range(3): box(f'fc_panel{k}{s}{j}', (1.1, .03, 1.2), (-s * .74, -.07, 1.0 + j * 1.5), GOLD(), hn)
            clip(hn, 'open', 'rotation_euler', [(0, (0, 0, 0)), (GO, (0, 0, 0)), (GO + 1.5, (0, 0, s * 1.6)), (GO + 6, (0, 0, s * 1.6))])
            if doors_fly: clip(hn, 'flythrough', 'rotation_euler', [(0, (0, 0, 0)), (doors_fly[0], (0, 0, 0)), (doors_fly[1], (0, 0, s * 1.6)), (40, (0, 0, s * 1.6))])
        lamp = node(f'fc_lamp{k}', gl, (x, -.3, FZ + 5.4)); sphere(f'fc_lampb{k}', .25, (0, 0, 0), M_glow('ExWarm', 0xffc47a, 6), lamp, 16, 8)
    for s in (-1, 1):
        for j in range(3):
            fx = s * (w / 2 + 3.5 + j * 2.6)
            stick(f'fc_pole{s}{j}', (fx, -12.0, 0), (fx, -12.0, 12), .06, mat('ExPole', 0xc9ccd0, .9, .3), rt, 8)
            fl = mesh_obj(f'fc_flag{s}{j}', [(0, 0, 0), (2.2, 0, 0), (2.2, 0, -1.4), (0, 0, -1.4)], [(0, 1, 2, 3)], mat(f'ExFlag{j}', (0x2a4f9e, 0xf2f2f2, 0x1f3a32)[j], 0, .7, double=True), rt)
            fl.location = (fx, -12.0, 11.8); fl.rotation_euler = (0, 0, .3 * s)
    glow_on(gl, .3)

def facade_prop(rt): facade(rt); finish(2.0)
facade_prop.keep_origin = True

POSTS = [(-9.0, 6.0), (9.0, 6.0), (-9.0, 18.0), (9.0, 18.0), (-9.0, 30.0), (9.0, 30.0)]
def exchange(rt):
    random.seed(6); rnd = random.Random(6)
    # plaza + facade (building face at y HY0)
    box('ex_plaza', (90, 50, .1), (0, HY0 - 22, -.05), mat('ExPlaza', 0xffffff, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.5), rt)
    fn = node('ex_facade', rt, (0, HY0 - .6, 0)); facade(fn, doors_fly=(9.5, 11.0))
    # hall shell
    box('ex_floor', (2 * HX, HY1 - HY0, FZ), (0, (HY0 + HY1) / 2, FZ / 2), FLOORM(), rt)
    inlay = [aabb((.12, HY1 - HY0 - 2, .01), (x, (HY0 + HY1) / 2, FZ + .005)) for x in (-15, -3, 3, 15)]
    inlay += [aabb((2 * HX - 2, .12, .01), (0, y, FZ + .005)) for y in range(-6, 42, 6)]
    gen_boxes('ex_inlay', inlay, mat('ExInlay', 0x2f4a40, .2, .3, coat=.4), rt)
    W = [aabb((.8, HY1 - HY0 + 1.6, HH), (s * (HX + .4), (HY0 + HY1) / 2, FZ + HH / 2)) for s in (-1, 1)]
    W.append(aabb((2 * HX + 1.6, .8, HH), (0, HY1 + .4, FZ + HH / 2)))
    W += [aabb((3.9, .8, HH + .6), (s * 18.95, HY0 - .3, FZ + (HH + .6) / 2)) for s in (-1, 1)]
    gen_boxes('ex_walls', W, mat('ExHallWall', 0xeadfc8, 0, .6, ntex='stone_sand_nrm.jpg', nstr=.15), rt)
    # pilasters, arched windows, cornice, ticker bands
    pil = []
    for s in (-1, 1):
        for k in range(6):
            y = HY0 + 3 + k * 8.4
            pil.append(aabb((.6, 1.2, HH - 2), (s * (HX - .3), y, FZ + (HH - 2) / 2)))
            if k < 5: arched_win(rt, f'ex_win{s}{k}', (s * (HX - .02), y + 4.2, FZ + 11.5), '+x' if s < 0 else '-x')
    gen_boxes('ex_pilasters', pil, MARBLE(), rt)
    cor = [aabb((.9, HY1 - HY0, .7), (s * (HX - .45), (HY0 + HY1) / 2, FZ + HH - 1.6)) for s in (-1, 1)]
    cor += [aabb((2 * HX, .9, .7), (0, HY1 - .45, FZ + HH - 1.6)), aabb((2 * HX, .9, .7), (0, HY0 + .45, FZ + HH - 1.6))]
    gen_boxes('ex_cornice', cor, MARBLE(), rt)
    tk = node('ex_tickers', rt)
    for s in (-1, 1):
        box(f'ex_tickbox{s}', (.3, HY1 - HY0 - 2, .9), (s * (HX - .25), (HY0 + HY1) / 2, FZ + 6.5), mat('ExBezel', 0x101214, .3, .4), rt)
        q = quad(f'ex_tick{s}', HY1 - HY0 - 2.4, .7, TICK(), tk, (s * (HX - .41), (HY0 + HY1) / 2, FZ + 6.15), -s * U, 4.0)
    q = quad('ex_tick_front', 2 * HX - 4, .7, TICK(), tk, (0, HY0 + .2, FZ + 7.3), math.pi, 3.0)
    glow_on(tk, .4)
    # ceiling: coffers + skylight
    cz = FZ + HH + .2
    gen_boxes('ex_ceiling', [aabb((16, HY1 - HY0, .4), (-12, (HY0 + HY1) / 2, cz)), aabb((16, HY1 - HY0, .4), (12, (HY0 + HY1) / 2, cz)),
                             aabb((8, 7, .4), (0, HY0 + 3.5, cz)), aabb((8, 7, .4), (0, HY1 - 3.5, cz))], CEIL(), rt)
    cof = []
    for x in range(-18, 19, 4):
        cof.append(aabb((.4, HY1 - HY0, .9), (x, (HY0 + HY1) / 2, FZ + HH - .45)))
    for y in range(-8, 43, 4):
        cof.append(aabb((2 * HX, .4, .9), (0, y, FZ + HH - .45)))
    gen_boxes('ex_coffers', cof, mat('ExCoffer', 0xe9dcc0, 0, .55), rt)
    gold = [aabb((.08, HY1 - HY0, .08), (x, (HY0 + HY1) / 2, FZ + HH - .92)) for x in range(-18, 19, 4)]
    gen_boxes('ex_coffer_gold', gold, GOLD(), rt)
    sk = node('ex_skylight', rt)
    box('ex_sky_glass', (8, 36, .05), (0, 17, FZ + HH + .1), GLASS(), sk)
    box('ex_sky_glow', (7.8, 35.8, .02), (0, 17, FZ + HH + .3), M_glow('ExSky', 0xeaf2ff, 1.5), sk)
    glow_on(sk, .1)
    # hanging lamps
    lp = node('ex_lamps', rt)
    for x in (-9, 9):
        for y in (0, 12, 24, 36):
            stick(f'ex_lampcord{x}{y}', (x, y, FZ + HH - .9), (x, y, FZ + 9.0), .02, BRONZE(), rt, 4)
            lathe(f'ex_lampshade{x}{y}', [(.0, 0), (.9, -.05), (1.1, -.45), (1.0, -.5), (.0, -.12)], (x, y, FZ + 9.0), BRONZE(), rt, 32)
            sphere(f'ex_lampbulb{x}{y}', .35, (x, y, FZ + 8.55), M_glow('ExWarm', 0xffc47a, 6), lp, 16, 8)
    glow_on(lp, .3)
    # trading posts + traders
    spots = []
    for k, (x, y) in enumerate(POSTS):
        place(trading_post, rt, f'ex_post{k}', (x, y, FZ), phase=k * .9)
        for j in range(2):
            R = 3.0 + j * .8; m = 14 + j * 4
            for i in range(m):
                a = 2 * math.pi * i / m + j * .2 + rnd.uniform(-.08, .08)
                if rnd.random() < .22: continue
                px, py = x + math.cos(a) * (R + rnd.uniform(-.12, .12)), y + math.sin(a) * (R + rnd.uniform(-.12, .12))
                if abs(px) < 1.8: continue
                spots.append((px, py, face_center(px, py, x, y)))
    for k in range(26):
        px, py = rnd.uniform(-16, 16), rnd.uniform(0, 36)
        if abs(px) < 2.0: continue
        spots.append((px, py, rnd.uniform(-math.pi, math.pi)))
    tn = node('ex_traders', rt, (0, 0, FZ)); traders(tn, spots)
    # desks along the side aisles (operators face the walls' tickers)
    for s in (-1, 1):
        for k in range(5):
            place(trading_desk, rt, f'ex_desk{s}{k}', (s * 16.5, 2 + k * 7, FZ), rz=-s * U)
    # paper slips
    ps = []
    for k in range(500):
        x, y = rnd.uniform(-18, 18), rnd.uniform(-6, 36)
        a = rnd.uniform(0, math.pi)
        ps.append((Vector((x, y, FZ + .006)), Vector((math.cos(a), math.sin(a), 0)) * .07, Vector((-math.sin(a), math.cos(a), 0)) * .1, Vector((0, 0, .002))))
    gen_boxes('ex_paper', ps, mat('ExPaper', 0xfafaf4, 0, .8), rt)
    # far end: balcony + podium + bell + market wall
    box('ex_balcony', (2 * HX, 4.5, .6), (0, HY1 - 2.25, FZ + 7.7), MARBLE(), rt, bev=.04)
    bal = [aabb((.12, .12, 1.0), (x, HY1 - 4.45, FZ + 8.5)) for x in [i * .5 - 19.5 for i in range(79)]]
    bal.append(aabb((2 * HX, .3, .14), (0, HY1 - 4.45, FZ + 9.05)))
    gen_boxes('ex_balustrade', bal, MARBLE(), rt)
    for x in (-12, -4, 4, 12): column(f'ex_balcol{x}', (x, HY1 - 4.0, FZ), 7.4, .4, rt)
    box('ex_podium_flag', (5.0, .05, 1.0), (0, HY1 - 4.55, FZ + 8.4), mat('ExFlag0', 0x2a4f9e, 0, .7, double=True), rt)
    text('ex_podium_txt', 'KURO EXCHANGE', .32, (0, HY1 - 4.6, FZ + 8.3), GOLD(), rt, .01)
    place(opening_bell, rt, 'ex_bell', (2.4, HY1 - 2.8, FZ + 8.0))
    mw = node('ex_marketwall', rt, (0, HY1 - .25, FZ + 9.2), (0, 0, 0)); market_wall(mw, 19.0, 6.8)
    for o in list(rt.children_recursive):
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(('ExWall', 'ExHallWall', 'ExFloor', 'ExPlaza', 'HeroStone', 'HeroMarble')):
            uv_box(o, 3.0)
    confetti(rt, cols=(0xfafaf4, 0xf0f0e6, 0x9fd8b0, 0xffd24a), area=(34, 36), y0=0.0, z0=FZ + 15.0, n=260)
    E = FZ + 1.65
    flycam(rt, [(0, (0, -52, 3.5), (U - .02, 0, 0)), (5.0, (0, -26, 3.2), (U + .08, 0, 0)), (8.5, (0, -15.5, E + .2), (U + .02, 0, 0)),
                (11.5, (0, -8.0, E), (U, 0, 0)), (15.0, (0, 2.0, E), (U, 0, 0)), (19.0, (-3.5, 12.0, E), (U, 0, U * .3)),
                (23.0, (2.5, 24.0, E), (U, 0, -U * .3)), (27.0, (0, 31, E + 2.0), (U + .05, 0, 0)), (31.0, (0, HY1 - 6.0, FZ + 9.4), (U, 0, 0)),
                (34.5, (0, HY1 - 4.0, FZ + 9.7), (U - .1, 0, math.pi * .5)), (40.0, (0, HY1 - 5.0, FZ + 10.0), (U - .35, 0, math.pi))])
    finish(2.0)
exchange.keep_origin = True

def arched_win(rt, name, loc, face):
    from a_hero_arch import arched_window
    arched_window(name, rt, loc, 3.0, 7.0, face)

ASSETS = {'ka_set_exchange': exchange, 'ka_trading_post': trading_post_prop, 'ka_trader_crowd': crowd_prop, 'ka_trading_desk': trading_desk_prop,
          'ka_opening_bell': bell_prop, 'ka_market_wall': market_wall_prop, 'ka_exchange_facade': facade_prop}
if __name__ == '__main__': run(ASSETS)
