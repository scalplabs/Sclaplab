"""Sets: a fried-chicken and beer pub, and a taekwondo gym.
ka_set_chicken_pub: KURO 치킨 호프 (9 x 6 m): tables with baskets of fried chicken, pitchers and 500 cc mugs, pickled
  radish and cola, a fryer kitchen behind the counter, a wall TV showing a baseball game, a menu board, a beer fridge
  and pendant lights.  Clips: 'illuminate', 'fryer' (basket lifts, oil bubbles), 'tv' (score changes), 'cheers'
  (two mugs clink).
ka_set_taekwondo: KURO 태권도 dojang (12 x 8 m): blue and red puzzle mats, a mirror wall, a belt rack with coloured
  belts, kick targets, a heavy bag, breaking boards, a master's desk with trophies, a banner and a shoe rack.
  Clips: 'illuminate', 'kick' (target paddle swings back), 'bag' (heavy bag sways), 'break' (a board splits).
All names fictional (KURO).  run: python3 a_set_chicken_taekwondo.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def chicken_pieces(name, parent, loc, n, rr):
    cm = mat('CP_Chicken', 0xb8742a, 0, .7, ntex='concrete_nrm.jpg', nstr=2.0)
    sm = mat('CP_Yangnyeom', 0xa82a14, 0, .35, coat=.8, ntex='concrete_nrm.jpg', nstr=1.2)
    for q in range(n * 2):
        x, y = loc[0] + rr.uniform(-.11, .11), loc[1] + rr.uniform(-.09, .09); z = loc[2] + rr.uniform(.0, .06); m_ = cm if q % 3 else sm
        sphere(f'{name}_pc{q}', .026, (x, y, z), m_, parent, 9, 5, scale=(1.4, .9, .75))
        sphere(f'{name}_pk{q}', .018, (x + .025, y + .01, z + .008), m_, parent, 7, 4, scale=(1.2, 1, .9))

def baseball_tex(score):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_ * .45], fill=(70, 74, 84))
        r = random.Random(1)
        for _ in range(500): x, y = r.randint(0, W), r.randint(55, int(H_ * .45)); d.point((x, y), fill=(r.randint(120, 255), r.randint(100, 220), r.randint(100, 220)))
        d.rectangle([0, H_ * .45, W, H_], fill=(46, 130, 60))
        for k in range(0, W, 60): d.rectangle([k, H_ * .45, k + 30, H_], fill=(52, 140, 66))
        d.ellipse([W * .42, H_ * .6, W * .58, H_ * .75], fill=(176, 136, 90))
        d.rectangle([W * .49, H_ * .62, W * .51, H_ * .72], fill=(240, 240, 240))
        d.line([(W * .05, H_), (W * .45, H_ * .5)], fill=(250, 250, 250), width=3); d.line([(W * .95, H_), (W * .55, H_ * .5)], fill=(250, 250, 250), width=3)
        d.rectangle([0, 0, W, 50], fill=(10, 20, 60))
        d.text((20, 10), f'KURO 베어스 {score[0]} : {score[1]} KURO 이글스   9회말', font=ImageFont.truetype(FK, 28), fill=(255, 255, 255))
    return fn

def chicken_pub(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3, 3, 2.8
    box('floor', (9, 6, .04), (0, 0, -.02), mat('CP_Floor', 0xffffff, 0, .4, tex=_tex('cp_floor.jpg', (512, 512), tile_tex((130, 100, 76), (100, 76, 58), 4)), coat=.3), rt); uv_box(rt.children[-1], 1.2)
    box('ceiling', (9, 6, .04), (0, 0, H + .02), mat('CP_Ceil', 0x2a241e, 0, .8), rt)
    wm = mat('CP_Wall', 0xffffff, 0, .9, tex='brick_red_col.jpg', ntex='brick_red_nrm.jpg', nstr=.8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.4, 4.4, .8, 2.3), (5.0, 6.2, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.0)
    box('front_glass', (4.0, .02, 1.5), (-2.1, Y0, 1.55), mat('CP_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    # kitchen + counter at the back
    box('counter', (4.5, .6, 1.05), (1.5, 1.9, .525), mat('CP_Counter', 0x6a4a2a, 0, .5), rt)
    box('counter_top', (4.6, .7, .04), (1.5, 1.9, 1.07), mat('CP_Steel', 0xc8ccd0, .8, .3), rt)
    steel = mat('CP_Steel', 0xc8ccd0, .8, .3)
    box('fryer', (.9, .6, .9), (.6, 2.65, .45), steel, rt)
    oil = node('oil', rt, (.6, 2.65, .91)); box('oil_surface', (.8, .5, .01), (0, 0, 0), mat('CP_Oil', 0xc8902a, .2, .05, coat=1, emit=0x5a3a10, emit_s=.3), oil)
    bubbles = []
    rr = random.Random(5)
    for q in range(12):
        b = sphere(f'oil_bub{q}', .015, (.6 + rr.uniform(-.35, .35), 2.65 + rr.uniform(-.2, .2), .915), mat('CP_Bub', 0xe8c070, 0, .1), rt, 6, 4); bubbles.append(b)
    bk = node('fry_basket', rt, (.6, 2.65, .85))
    box('basket_mesh', (.35, .3, .18), (0, 0, 0), mat('CP_Mesh', 0x8a8a8a, .8, .4, alpha=.6), bk)
    stick('basket_handle', (0, -.15, .05), (0, -.45, .25), .012, M_blackmatte(), bk, 6)
    chicken_pieces('basket', bk, (0, 0, -.02), 6, rr)
    box('hood', (1.1, .7, .45), (.6, 2.6, 2.4), steel, rt)
    box('fridge', (.8, .7, 1.9), (3.8, 2.5, .95), mat('CP_Fridge', 0x2a2a30, .2, .3), rt)
    box('fridge_glass', (.7, .02, 1.6), (3.8, 2.14, 1.0), mat('CP_FrGlass', 0xeef4f8, 0, .03, transm=.9, alpha=.3), rt)
    for r_ in range(4):
        for q in range(4): cyl(f'beer_btl{r_}{q}', .035, .24, (3.55 + q * .16, 2.45, .18 + r_ * .42), mat('CP_BeerBtl', 0x6a3a10, 0, .1, transm=.5), rt, 10)
    box('fridge_light', (.7, .02, .02), (3.8, 2.16, 1.85), glow('CP_FrLamp', 0xeaf4ff, 5), rt)
    sign('cp_menu', ['후라이드 18,000   양념 19,000', '반반 19,000   간장 19,000', '생맥주 500cc 4,000'], 2.6, .8, (2.5, Y1 - .07, 2.15), (30, 22, 16), (255, 220, 140), rt, res=(1100, 320), emit=1.5)
    # tables
    tm = mat('CP_Table', 0x8a5a30, 0, .4, coat=.4); stool = mat('CP_Stool', 0xc83a2a, 0, .4)
    beer = mat('CP_Beer', 0xe8a020, 0, .05, transm=.4, coat=1); foam = mat('CP_Foam', 0xfaf6ec, 0, .8)
    glass = mat('CP_MugGlass', 0xf0f8ff, 0, .05, alpha=.28)
    mugs_cheer = []
    for i in range(3):
        for j in range(2):
            x, y = -3.2 + i * 2.0, -1.8 + j * 1.8
            g = node(f'table{i}{j}', rt, (x, y, 0))
            box(f'tb{i}{j}_top', (1.2, .7, .05), (0, 0, .74), tm, g)
            cyl(f'tb{i}{j}_post', .05, .72, (0, 0, 0), M_blackmatte(), g, 8)
            cyl(f'tb{i}{j}_basket', .17, .06, (0, 0, .8), mat('CP_Basket', 0x8a6a3a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5), g, 16, r2=.14)
            rbox(f'tb{i}{j}_paper', (.25, .25, .005), (0, 0, .825), mat('CP_Paper', 0xf4ece0, 0, .9), g, .002)
            chicken_pieces(f'tb{i}{j}', g, (0, 0, .85), 9, rr)
            cyl(f'tb{i}{j}_radish', .06, .04, (.35, .18, .79), mat('CP_Bowl', 0xf4f4f2, 0, .3), g, 14)
            for q in range(5): box(f'tb{i}{j}_rad{q}', (.025, .025, .025), (.35 + (q % 3 - 1) * .03, .18 + (q // 3 - .5) * .03, .82), mat('CP_Radish', 0xf4f4e8, 0, .4, coat=.5), g)
            cyl(f'tb{i}{j}_pitcher', .07, .25, (-.4, .15, .765), glass, g, 14); cyl(f'tb{i}{j}_pbeer', .065, .2, (-.4, .15, .77), beer, g, 14)
            for q in range(2):
                mg = node(f'tb{i}{j}_mug{q}', g, (-.25 + q * .5, -.22, .765))
                cyl(f'tb{i}{j}_mg{q}', .045, .14, (0, 0, .07), glass, mg, 14); cyl(f'tb{i}{j}_mb{q}', .042, .11, (0, 0, .06), beer, mg, 14); cyl(f'tb{i}{j}_mf{q}', .043, .02, (0, 0, .125), foam, mg, 14)
                torus(f'tb{i}{j}_mh{q}', .03, .008, (.055, 0, .07), glass, mg, 12, 4, rot=(PI / 2, 0, 0))
                if i == 1 and j == 0: mugs_cheer.append(mg)
            for sx in (-1, 1):
                for q in range(2): cyl(f'tb{i}{j}_stool{sx}{q}', .17, .45, (-.3 + q * .6, sx * .6, 0), stool, g, 14)
    # TV
    tv = node('tv', rt, (X0 + .1, 0, 2.0), (0, 0, PI / 2))
    box('tv_body', (1.3, .06, .75), (0, 0, 0), M_blackgloss(), tv)
    t1 = node('tv_a', tv); t2 = node('tv_b', tv)
    plane_uv('tv_scr1', 1.24, .7, (0, -.031, 0), mat('CP_TV1', 0xffffff, 0, .3, emit_tex=_tex('cp_tv1.jpg', (640, 360), baseball_tex((3, 4))), emit_s=1.8, tex='cp_tv1.jpg'), t1)
    plane_uv('tv_scr2', 1.24, .7, (0, -.032, 0), mat('CP_TV2', 0xffffff, 0, .3, emit_tex=_tex('cp_tv2.jpg', (640, 360), baseball_tex((5, 4))), emit_s=1.8, tex='cp_tv2.jpg'), t2)
    t2.scale = OFF
    sign('cp_name', ['KURO 치킨 호프'], 3.0, .55, (-2.1, Y0 - .07, 2.55), (200, 30, 30), (255, 240, 200), rt, res=(900, 160), emit=3)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(2):
            x, y = -3.2 + i * 2.0, -1.8 + j * 1.8
            stick(f'pend_cord{i}{j}', (x, y, H), (x, y, 1.7), .004, M_blackmatte(), rt, 4)
            cyl(f'pend_shade{i}{j}', .2, .15, (x, y, 1.575), mat('CP_Shade', 0x2a2a2a, .5, .4), rt, 16, r2=.08)
            cyl(f'pend_bulb{i}{j}', .14, .02, (x, y, 1.57), glow('CP_Bulb', 0xffc880, 14), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bk, 'fryer', 'location', [(0, (.6, 2.65, .85)), (1.5, (.6, 2.65, .85)), (2.5, (.6, 2.55, 1.25)), (D_, (.6, 2.55, 1.25))])
    for k, b in enumerate(bubbles):
        p = tuple(b.location); ph = k * .3
        clip(b, 'fryer', 'scale', [(t, tuple([.4 + 1.2 * abs(math.sin(t * 5 + ph))] * 3)) for t in [i / 8 for i in range(33)]])
    clip(t1, 'tv', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    clip(t2, 'tv', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, mg in enumerate(mugs_cheer):
        l0 = tuple(mg.location); sx = 1 if q == 0 else -1
        up = (sx * .2 + l0[0] * 0 + (0 if q == 0 else 0), l0[1] + .05, l0[2] + .35)
        clip(mg, 'cheers', 'location', [(0, l0), (.6, l0), (1.4, (l0[0] + sx * .2, l0[1] + .05, l0[2] + .35)), (1.6, (l0[0] + sx * .22, l0[1] + .05, l0[2] + .36)), (2.6, (l0[0] + sx * .2, l0[1] + .05, l0[2] + .35)), (3.4, l0), (D_, l0)])
        clip(mg, 'cheers', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.4, (0, -sx * .25, 0)), (2.6, (0, -sx * .25, 0)), (3.4, (0, 0, 0)), (D_, (0, 0, 0))])
    return rt

def mat_tex(im, d):
    W, H_ = im.size; n = 8; s = W // n
    for i in range(n):
        for j in range(n):
            c = (30, 70, 170) if (i + j) % 2 else (190, 30, 40)
            d.rectangle([i * s, j * s, (i + 1) * s - 1, (j + 1) * s - 1], fill=c)
            for k in range(0, s, 16): d.rectangle([i * s + k, j * s, i * s + k + 6, j * s + 3], fill=tuple(max(0, v - 30) for v in c))

def taekwondo(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4, 4, 3.2
    box('floor', (12, 8, .04), (0, 0, -.02), mat('TK_Wood', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), rt); uv_box(rt.children[-1], 1.6)
    box('mats', (10, 6.4, .03), (.5, 0, .015), mat('TK_Mats', 0xffffff, 0, .7, tex=_tex('tk_mats.jpg', (512, 512), mat_tex), ntex='fabric_gray_nrm.jpg', nstr=.6), rt); uv_box(rt.children[-1], 8.0)
    box('ceiling', (12, 8, .04), (0, 0, H + .02), mat('TK_Ceil', 0xf4f2ee, 0, .8), rt)
    wm = mat('TK_Wall', 0xf2eee6, 0, .85)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 1.6, 0, 2.2), (3.0, 11.0, .9, 2.5)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('front_glass', (8.0, .02, 1.6), (1.0, Y0, 1.7), mat('TK_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    box('mirror', (10, .02, 2.2), (.5, Y1 - .07, 1.4), mat('TK_Mirror', 0xffffff, 1, .02), rt)
    sign('tk_banner', ['KURO 태권도', '예의 · 인내 · 극기 · 백절불굴'], 4.0, .7, (.5, Y1 - .085, 2.85), (250, 246, 236), (20, 40, 120), rt, res=(1200, 210), emit=0)
    # belt rack on the left wall
    belts = (0xffffff, 0xf0d020, 0xf08020, 0x30a040, 0x2a5ad8, 0x8a3ab0, 0xc82a2a, 0x8a5a30, 0x101010)
    stick('belt_rod', (X0 + .1, -2.5, 1.8), (X0 + .1, .5, 1.8), .015, M_walnut(), rt, 6)
    for q, c in enumerate(belts):
        y = -2.4 + q * .33
        box(f'belt{q}', (.02, .05, .9), (X0 + .12, y, 1.35), mat(f'TK_Belt{q}', c, 0, .7), rt)
    sign('tk_belts', ['급 · 품 · 단'], 1.0, .2, (X0 + .07, -1.0, 2.15), (250, 246, 236), (20, 40, 120), rt, rot=(0, 0, PI / 2), res=(500, 100), emit=0)
    # kick target, heavy bag, boards
    kt = node('kick_target', rt, (1.5, .8, 1.2))
    stick('kt_handle', (0, 0, -.25), (0, 0, -.05), .02, M_blackmatte(), kt, 6)
    paddle = node('kt_paddle', kt)
    rbox('kt_pad', (.22, .06, .42), (0, 0, .2), mat('TK_Pad', 0xc82a2a, 0, .5), paddle, .03)
    box('kt_strap', (.24, .065, .04), (0, 0, .05), M_blackmatte(), paddle)
    hb = node('heavy_bag', rt, (4.6, 2.6, H))
    stick('hb_chain', (0, 0, 0), (0, 0, -.6), .01, M_satin(), hb, 4)
    cyl('hb_bag', .2, 1.1, (0, 0, -1.7), mat('TK_Bag', 0x1a1a1e, 0, .4, coat=.4), hb, 20)
    cyl('hb_band', .205, .1, (0, 0, -1.0), mat('TK_BagBand', 0xc82a2a, 0, .4), hb, 20)
    bh = node('board_holder', rt, (-1.5, .3, 0))
    for sx in (-1, 1): stick(f'bh_post{sx}', (sx * .2, 0, 0), (sx * .2, 0, .95), .025, M_satin(), bh, 6)
    halves = []
    for sx in (-1, 1):
        hv = node(f'board_half{sx}', bh, (sx * .0, 0, .95))
        box(f'board{sx}', (.15, .02, .3), (sx * .075, 0, 0), mat('TK_Board', 0xe8d0a8, 0, .6, tex='wood_pine_col.jpg'), hv)
        halves.append((hv, sx))
    for q in range(4): box(f'board_stack{q}', (.3, .3, .02), (-2.4, 3.3, .04 + q * .022), mat('TK_Board', 0xe8d0a8, 0, .6, tex='wood_pine_col.jpg'), rt)
    for q in range(3): rbox(f'pad_stack{q}', (.5, .3, .1), (4.8, -2.8, .06 + q * .11), mat(f'TK_Pads{q}', (0x2a5ad8, 0xc82a2a, 0x2a2a2a)[q], 0, .5), rt, .03)
    # master desk with trophies
    box('desk', (1.6, .7, .75), (-4.6, -3.0, .375), mat('TK_Desk', 0x6a4a2a, 0, .5), rt)
    for q in range(4):
        x = -5.2 + q * .35; h = .25 + q * .05
        cyl(f'tr_base{q}', .05, .05, (x, -3.1, .78), M_blackgloss(), rt, 12)
        lathe(f'trophy{q}', [(0, 0), (.02, 0), (.02, h * .6), (.06, h * .8), (.06, h), (0, h)], (x, -3.1, .8), mat('TK_Gold', 0xe8c050, 1, .2), rt, n=16)
    for q in range(8): rbox(f'shoe{q}', (.12, .28, .08), (X0 + .4 + (q % 4) * .28, Y0 + .3 + (q // 4) * .35, .04), mat(f'TK_Shoe{q % 3}', (0xf0f0f0, 0x3a3a3a, 0xd84a4a)[q % 3], 0, .5), rt, .03)
    lights = node('lights', rt)
    for x in (-4, 0, 4):
        for y in (-2, 2): box(f'cl{x}{y}', (1.4, .3, .03), (x, y, H - .03), glow('TK_Panel', 0xfff8f0, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(paddle, 'kick', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.08, (-1.1, 0, .2)), (1.6, (.2, 0, 0)), (2.0, (0, 0, 0)), (3.0, (0, 0, 0)), (3.08, (-1.1, 0, -.2)), (3.6, (.2, 0, 0)), (D_, (0, 0, 0))])
    clip(hb, 'bag', 'rotation_euler', [(t, (.18 * math.sin(t * 2.6) * math.exp(-t * .3), .08 * math.sin(t * 1.9), 0)) for t in [i / 8 for i in range(33)]])
    for hv, sx in halves:
        clip(hv, 'break', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.3, (0, sx * .9, sx * .3)), (D_, (0, sx * 1.3, sx * .4))])
        clip(hv, 'break', 'location', [(0, (0, 0, .95)), (1.0, (0, 0, .95)), (1.6, (sx * .25, .3, .3)), (2.0, (sx * .35, .35, .02)), (D_, (sx * .35, .35, .02))])
    return rt

for f in (chicken_pub, taekwondo): f.keep_origin = True
ASSETS = {'ka_set_chicken_pub': chicken_pub, 'ka_set_taekwondo': taekwondo}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
