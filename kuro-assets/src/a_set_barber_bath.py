"""Nostalgic walk-in sets: an old-fashioned barber shop, and a neighbourhood public bathhouse.
ka_set_barber: KURO 이발관 (about 6 x 4.5 m): two heavy reclining barber chairs on chrome pedestals, a long mirror with
  a shelf of tonics and combs, a hair-wash basin with a shower hose, a towel steamer, a UV tool steriliser, a razor
  strop, a waiting sofa with newspapers, an old CRT television, a wall calendar and a spinning barber pole by the door.
  Clips: 'illuminate', 'pole' (barber pole spins), 'recline' (chair 1 tips back).
ka_set_bathhouse: KURO 목욕탕 bathing hall (about 10 x 8 m): a tiled hot pool and cold pool, a mountain-and-sea tile
  mural, a row of seated shower stations with low stools, basins and mirrors, temperature signs ('열탕 42℃', '냉탕'),
  a back-scrub table, steam and dripping taps.  Clips: 'illuminate', 'steam' (steam drifts over the hot pool),
  'tap' (a tap runs).
All names fictional (KURO).  run: python3 a_set_barber_bath.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont, ImageFilter
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def pole_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 248))
    for q in range(-6, 12):
        for k, c in enumerate(((220, 30, 40), (30, 70, 190))):
            y0 = q * 90 + k * 45
            d.polygon([(0, y0), (W, y0 + 120), (W, y0 + 150), (0, y0 + 30)], fill=c)

def barber_chair(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    cyl(f'{name}_base', .3, .06, (0, 0, .03), M_chrome(), g, 24)
    stick(f'{name}_ped', (0, 0, .06), (0, 0, .45), .09, M_chrome(), g, 16)
    seat = node(f'{name}_seat', g, (0, 0, .5))
    leather = mat('BB_Leather', 0x6a1a1a, 0, .35, coat=.5, ntex='leather_black_nrm.jpg', nstr=.6)
    rbox(f'{name}_cushion', (.55, .55, .14), (0, 0, .05), leather, seat, .05)
    rbox(f'{name}_back', (.55, .12, .75), (0, .3, .45), leather, seat, .05, rot=(-.1, 0, 0))
    rbox(f'{name}_head', (.28, .1, .16), (0, .36, .92), leather, seat, .04)
    for sx in (-1, 1):
        rbox(f'{name}_arm{sx}', (.1, .5, .08), (sx * .32, 0, .25), M_chrome(), seat, .03)
        stick(f'{name}_armpost{sx}', (sx * .32, -.15, .05), (sx * .32, -.15, .22), .015, M_chrome(), seat, 6)
    box(f'{name}_foot', (.45, .2, .03), (0, -.55, -.2), M_chrome(), seat, rot=(.3, 0, 0))
    stick(f'{name}_footbar', (0, -.3, -.05), (0, -.55, -.2), .02, M_chrome(), seat, 6)
    return g, seat

def barber(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.25, 2.25, 2.6
    box('floor', (6, 4.5, .04), (0, 0, -.02), mat('BB_Floor', 0xffffff, 0, .4, tex=_tex('bb_check.jpg', (512, 512), lambda im, d: [d.rectangle([i * 64, j * 64, i * 64 + 63, j * 64 + 63], fill=(240, 236, 226) if (i + j) % 2 else (40, 40, 44)) for i in range(8) for j in range(8)]), coat=.4), rt)
    uv_box(rt.children[-1], 1.2)
    box('ceiling', (6, 4.5, .04), (0, 0, H + .02), mat('BB_Ceil', 0xece6d8, 0, .8), rt)
    wm = mat('BB_Wall', 0xa8c8b8, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.4, 1.4, 0, 2.1), (2.0, 5.6, .9, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('wainscot', (6, .02, 1.0), (0, Y1 - .07, .5), M_walnut(), rt)
    # mirror wall at back with shelf
    box('mirror', (4.0, .02, 1.1), (.6, Y1 - .075, 1.6), mat('BB_Mirror', 0xffffff, 1, .03), rt)
    box('mirror_frame', (4.1, .03, 1.2), (.6, Y1 - .065, 1.6), M_walnut(), rt)
    box('shelf', (4.0, .25, .03), (.6, Y1 - .2, 1.02), mat('BB_Marble', 0xf0ece4, 0, .2, coat=.8), rt)
    r = random.Random(3)
    for q in range(12):
        c = r.choice((0x2a8a5a, 0xd8a030, 0x6a2a1a, 0x3a5ab0, 0xe8e8e8))
        lathe(f'tonic{q}', [(0, 0), (.025, 0), (.03, .1), (.012, .13), (.012, .16), (0, .16)], (-1.1 + q * .32, Y1 - .2, 1.035), mat(f'BB_Tonic{c:06x}', c, 0, .2, coat=.6, transm=.3), rt, 12)
    for q in range(4): box(f'comb{q}', (.14, .01, .03), (1.2 + q * .2, Y1 - .25, 1.04), M_blackmatte(), rt)
    c1, seat1 = barber_chair('chair1', rt, (-.3, 1.0, 0), PI)
    barber_chair('chair2', rt, (1.6, 1.0, 0), PI)
    # wash basin + steamer + sterilizer on right wall
    ws = node('wash', rt, (X1 - .45, -.2, 0), (0, 0, -PI / 2))
    box('ws_cab', (.8, .5, .8), (0, 0, .4), mat('BB_Cab', 0xf0ece4, 0, .5), ws)
    lathe('ws_basin', [(0, .0), (.28, .02), (.3, .16), (.28, .16), (.26, .04), (0, .03)], (0, -.02, .8), mat('BB_Porcelain', 0xf8f8f6, 0, .15, coat=1), ws, 24)
    stick('ws_tap', (0, .2, .82), (0, .05, 1.1), .015, M_chrome(), ws, 8)
    pts = [(.15, .2, .85), (.25, .15, .75), (.3, 0, .9), (.25, -.1, 1.05)]
    for i in range(3): stick(f'ws_hose{i}', pts[i], pts[i + 1], .01, mat('BB_Hose', 0xd8d8d4, .3, .4), ws, 6)
    st = node('steamer', rt, (X1 - .4, -1.4, 0), (0, 0, -PI / 2))
    rbox('st_body', (.4, .35, .45), (0, 0, 1.15), mat('BB_Steamer', 0xd8d8d4, .7, .3), st, .03)
    box('st_door', (.3, .02, .3), (0, -.18, 1.15), mat('BB_Glass', 0xffffff, 0, .02, transm=1, alpha=.3), st)
    box('st_stand', (.4, .35, .9), (0, 0, .45), M_walnut(), st)
    for q in range(4): rbox(f'towel{q}', (.28, .25, .05), (0, 0, 1.0 + q * .06), mat('BB_Towel', 0xf8f8f4, 0, .9), st, .02)
    uvb = node('uv_box', rt, (X0 + .3, 1.6, 1.4), (0, 0, PI / 2))
    rbox('uv_body', (.5, .25, .3), (0, 0, 0), mat('BB_White', 0xf4f4f2, 0, .4), uvb, .02)
    box('uv_glass', (.4, .01, .2), (0, -.13, 0), glow('BB_UV', 0x9a6aff, 3), uvb)
    box('strop', (.06, .01, .6), (-.8, Y1 - .1, 1.75), mat('BB_Strop', 0x6a3a1a, 0, .6), rt)
    # waiting area near front-left
    sf = node('sofa', rt, (X0 + .45, -.8, 0), (0, 0, PI / 2))
    lm = mat('BB_SofaLeather', 0x3a2a1a, 0, .4, coat=.4)
    rbox('sf_seat', (1.6, .6, .4), (0, 0, .2), lm, sf, .05); rbox('sf_back', (1.6, .15, .45), (0, .25, .6), lm, sf, .05)
    box('newspaper', (.3, .4, .01), (X0 + .45, -.4, .41), mat('BB_News', 0xe8e4d8, 0, .8), rt, rot=(0, 0, .3))
    tv = node('crt', rt, (X0 + .35, 1.0, 1.6), (0, 0, PI / 2 - .4))
    rbox('crt_body', (.5, .45, .42), (0, .08, 0), mat('BB_CRT', 0x2a2a28, 0, .5), tv, .04)
    box('crt_scr', (.38, .01, .3), (0, -.15, .02), glow('BB_CRTScr', 0x9ab8d8, 2), tv)
    box('crt_shelf', (.6, .5, .03), (0, .05, -.22), M_walnut(), tv)
    sign('bb_cal', ['1988', '12월'], .4, .55, (X1 - .065, 1.2, 1.7), (250, 248, 240), (200, 30, 30), rt, rot=(0, 0, -PI / 2), res=(200, 280), emit=0)
    sign('bb_name', ['KURO 이발관'], 2.0, .35, (1.4, Y0 - .065, 2.35), (240, 236, 226), (30, 60, 140), rt, rot=(0, 0, 0), res=(800, 140), emit=1.2)
    pole = node('pole', rt, (-.8, Y0 - .3, 1.6))
    cyl('pole_cap_t', .1, .08, (-.8, Y0 - .3, 2.1), M_chrome(), rt, 16)
    cyl('pole_cap_b', .1, .08, (-.8, Y0 - .3, 1.1), M_chrome(), rt, 16)
    cyl('pole_glass', .08, .9, (0, 0, 0), mat('BB_Pole', 0xffffff, 0, .2, tex=_tex('bb_pole.jpg', (256, 512), pole_tex), coat=1), pole, 24)
    lights = node('lights', rt)
    for x in (-1.5, 1.0): box(f'pan{x}', (1.1, .3, .03), (x, .3, H - .03), glow('BB_Panel', 0xfff4e0, 12), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(pole, 'pole', 'rotation_euler', [(0, (0, 0, 0)), (4.0, (0, 0, 2 * PI * 2))], linear=True)
    clip(seat1, 'recline', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.2, (-.75, 0, 0)), (D_, (-.75, 0, 0))])
    return rt

def mural_tex(im, d):
    from PIL import Image, ImageDraw
    W, H_ = im.size
    for y in range(H_):
        t = y / H_; d.line([(0, y), (W, y)], fill=(int(150 + 80 * t), int(200 + 40 * t), 245))
    d.polygon([(0, H_ * .7), (W * .2, H_ * .3), (W * .38, H_ * .62), (W * .55, H_ * .25), (W * .78, H_ * .58), (W, H_ * .4), (W, H_ * .75), (0, H_ * .75)], fill=(70, 120, 90))
    d.polygon([(W * .55, H_ * .25), (W * .6, H_ * .33), (W * .5, H_ * .33)], fill=(250, 250, 250))
    d.rectangle([0, H_ * .75, W, H_], fill=(40, 110, 180))
    for q in range(12): d.arc([q * W / 12, H_ * .8, q * W / 12 + W / 12, H_ * .86], 0, 180, fill=(220, 240, 250), width=4)
    d.ellipse([W * .82, H_ * .08, W * .92, H_ * .2], fill=(255, 230, 120))
    for x in range(0, W, 32): d.line([(x, 0), (x, H_)], fill=(255, 255, 255), width=2)
    for y in range(0, H_, 32): d.line([(0, y), (W, y)], fill=(255, 255, 255), width=2)

def bathhouse(rt):
    X0, X1, Y0, Y1, H = -5, 5, -4, 4, 3.2
    floor_t = mat('BH_FloorTile', 0xffffff, 0, .3, tex=_tex('bh_floor.jpg', (512, 512), tile_tex((176, 186, 190), (130, 140, 146), 10)), coat=.8)
    box('floor', (10, 8, .04), (0, 0, -.02), floor_t, rt); uv_box(rt.children[-1], 1.0)
    box('ceiling', (10, 8, .04), (0, 0, H + .02), mat('BH_Ceil', 0xdce4e6, 0, .7), rt)
    wt = mat('BH_WallTile', 0xffffff, 0, .25, tex=_tex('bh_wall.jpg', (512, 512), tile_tex((232, 240, 242), (190, 200, 204), 8)), coat=.7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.8, 2.0, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wt, t=.15)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.0)
    plane_uv('mural', 6.0, 2.0, (1.0, Y1 - .08, 1.9), mat('BH_Mural', 0xffffff, 0, .3, tex=_tex('bh_mural.jpg', (1200, 400), mural_tex), coat=.7), rt)
    # pools along the back wall
    pt = mat('BH_PoolTile', 0xffffff, 0, .25, tex=_tex('bh_pool.jpg', (512, 512), tile_tex((90, 150, 170), (60, 110, 130), 10)), coat=.8)
    for k, (x0, w, hot) in enumerate(((-1.4, 3.6, True), (2.9, 2.0, False))):
        yc = Y1 - 1.5; ww, dd, hh, t = w + .3, 2.4, .5, .15
        for nm_, sz, lc in (('f', (ww, t, hh), (x0, yc - dd / 2 + t / 2, hh / 2)), ('b', (ww, t, hh), (x0, yc + dd / 2 - t / 2, hh / 2)),
                            ('l', (t, dd, hh), (x0 - ww / 2 + t / 2, yc, hh / 2)), ('r', (t, dd, hh), (x0 + ww / 2 - t / 2, yc, hh / 2))):
            box(f'pool{k}_rim{nm_}', sz, lc, pt, rt)
        box(f'pool{k}_bottom', (ww - .2, dd - .2, .05), (x0, yc, -.4), pt, rt)
        for nm_, sz, lc in (('f', (ww - .3, .02, .45), (x0, yc - dd / 2 + t, -.2)), ('b', (ww - .3, .02, .45), (x0, yc + dd / 2 - t, -.2)),
                            ('l', (.02, dd - .3, .45), (x0 - ww / 2 + t, yc, -.2)), ('r', (.02, dd - .3, .45), (x0 + ww / 2 - t, yc, -.2))):
            box(f'pool{k}_in{nm_}', sz, lc, pt, rt)
        box(f'pool{k}_water', (ww - .3, dd - .3, .02), (x0, yc, .38), mat(f'BH_Water{k}', 0x9ad0e0 if hot else 0x80c0e8, .1, .02, transm=.85, alpha=.7, coat=1), rt)
        box(f'pool{k}_step', (.8, .35, .2), (x0 - ww / 2 + .6, yc - dd / 2 + .3, .1), pt, rt)
        sign(f'bh_pool{k}', ['열탕 42℃' if hot else '냉탕 18℃'], .8, .25, (x0, Y1 - .085, 3.05), (255, 255, 255), (200, 40, 30) if hot else (30, 80, 200), rt, res=(400, 125), emit=0)
    steam = node('steam', rt)
    r = random.Random(2)
    puffs = []
    for q in range(14):
        pf = sphere(f'steam{q}', r.uniform(.25, .45), (r.uniform(-3, .2), Y1 - 1.5 + r.uniform(-.8, .8), .7 + r.uniform(0, .6)), mat('BH_Steam', 0xffffff, 0, .9, transm=.3, alpha=.12), steam, 10, 8)
        puffs.append(pf)
    # shower stations on left wall
    tap_stream = None
    for q in range(6):
        y = -3.0 + q * 1.0
        sn = node(f'shower{q}', rt, (X0 + .12, y, 0), (0, 0, PI / 2))
        box(f'sh{q}_mirror', (.4, .01, .5), (0, -.01, 1.3), mat('BH_Mirror', 0xffffff, 1, .05), sn)
        stick(f'sh{q}_pipe', (.25, -.02, .6), (.25, -.02, 1.9), .015, M_chrome(), sn, 6)
        cyl(f'sh{q}_head', .05, .03, (.25, -.08, 1.85), M_chrome(), sn, 12, rot=(1.2, 0, 0))
        box(f'sh{q}_shelf', (.5, .12, .02), (0, -.08, .95), M_chrome(), sn)
        for k in range(2): cyl(f'sh{q}_tap{k}', .02, .06, (-.12 + k * .24, -.04, .6), mat('BH_Tap', 0xd82a2a if k == 0 else 0x2a5ad8, 0, .4), sn, 10, rot=(PI / 2, 0, 0))
        stick(f'sh{q}_spout', (0, -.02, .55), (0, -.12, .52), .012, M_chrome(), sn, 6)
        cyl(f'stool{q}', .15, .03, (X0 + .55, y, .25), mat('BH_Stool', 0xf0c020 if q % 2 else 0xd84a4a, 0, .4), rt, 16)
        for a in range(3): stick(f'stool{q}_leg{a}', (X0 + .55 + .1 * math.cos(a * 2.1), y + .1 * math.sin(a * 2.1), 0), (X0 + .55 + .08 * math.cos(a * 2.1), y + .08 * math.sin(a * 2.1), .24), .015, mat('BH_Stool', 0xf0c020 if q % 2 else 0xd84a4a, 0, .4), rt, 4)
        lathe(f'basin{q}', [(0, 0), (.14, 0), (.17, .1), (.16, .1), (.13, .01), (0, .01)], (X0 + .4, y + .35, 0), mat('BH_Basin', 0xf0c020 if q % 2 == 0 else 0x3aa0d8, 0, .4), rt, 18)
        if q == 2:
            tap_stream = node('tap_stream', rt)
            stick('stream', (X0 + .24, y, .52), (X0 + .24, y, .1), .006, mat('BH_Stream', 0xe0f4ff, 0, .05, transm=.6, alpha=.6), tap_stream, 4)
    tap_stream.scale = OFF
    tb = node('scrub_table', rt, (2.8, -2.0, 0))
    box('tb_top', (.8, 1.9, .06), (0, 0, .7), mat('BH_Vinyl', 0x3a8aa8, 0, .4, coat=.5), tb)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'tb_leg{sx}{sy}', (sx * .35, sy * .85, 0), (sx * .35, sy * .85, .68), .025, M_chrome(), tb, 6)
    box('tb_towel', (.5, .3, .03), (0, .7, .74), mat('BH_Towel', 0xf8e8d0, 0, .9), tb)
    sign('bh_name', ['KURO 목욕탕  남탕'], 2.0, .3, (1.4, Y0 + .085, 2.8), (240, 246, 248), (30, 80, 140), rt, rot=(0, 0, PI), res=(900, 135), emit=0)
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-2, 1.5): cyl(f'dome{x}{y}', .2, .06, (x, y, H - .04), glow('BH_Dome', 0xfff6e4, 14), lights, 20)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, pf in enumerate(puffs):
        x0, y0, z0 = pf.location
        clip(pf, 'steam', 'location', [(t, (x0 + .25 * math.sin(t * .8 + q), y0, z0 + ((t * .15 + q * .1) % .6))) for t in [i * .5 for i in range(9)]])
        pf.location = (x0, y0, z0)
    clip(tap_stream, 'tap', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (barber, bathhouse): f.keep_origin = True
ASSETS = {'ka_set_barber': barber, 'ka_set_bathhouse': bathhouse}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
