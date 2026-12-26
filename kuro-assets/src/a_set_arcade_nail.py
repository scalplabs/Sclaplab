"""Sets: an underground shopping arcade, and a nail salon.
ka_set_underground_mall: KURO 지하상가 (30 x 7 m corridor): sixteen small shops behind glass fronts on both sides
  (clothes, phone cases, accessories, shoes, cosmetics, a snack stand), lit shop signs, glossy floor tiles, round
  columns with benches, hanging exit signs and a stair up to the street at the far end.  Clips: 'illuminate',
  'shutter' (one shop's rolling shutter goes up), 'ticker' (LED notice board changes text).
ka_set_nail_salon: KURO 네일 (6 x 4.5 m): three manicure tables with lamps and UV dryers, a wall rack of polish
  bottles, two pedicure chairs with foot basins, a nail-tip sample board, a waiting sofa and a reception counter.
  Clips: 'illuminate', 'uv' (UV dryers glow), 'polish' (a brush paints a nail).
All names fictional (KURO).  run: python3 a_set_arcade_nail.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def ticker_tex(txt):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(6, 6, 8))
        for x in range(0, W, 6):
            for y in range(0, H_, 6): d.point((x, y), fill=(26, 16, 10))
        d.text((W / 2, H_ / 2), txt, font=ImageFont.truetype(FK, int(H_ * .55)), fill=(255, 150, 40), anchor='mm')
    return fn

def underground_mall(rt):
    L, W, H = 30, 7, 3.0
    X0, X1, Y0, Y1 = -L / 2, L / 2, -W / 2, W / 2
    box('floor', (L, W, .04), (0, 0, -.02), mat('UM_Floor', 0xffffff, 0, .15, tex=_tex('um_floor.jpg', (512, 512), tile_tex((210, 200, 186), (170, 160, 150), 2)), coat=1), rt); uv_box(rt.children[-1], 1.2)
    box('ceiling', (L, W, .04), (0, 0, H + .02), mat('UM_Ceil', 0xe8e8e4, 0, .8), rt)
    box('corridor_ceil_strip', (L, 2.0, .05), (0, 0, H - .05), mat('UM_CeilStrip', 0xd0d0cc, .3, .4), rt)
    wall('w_end_l', (X0, Y0), (X0, Y1), rt, [], z1=H, m=mat('UM_Wall', 0xd8d0c4, 0, .7), t=.2)
    wall('w_end_r', (X1, Y0), (X1, Y1), rt, [(2.5, 4.5, 0, 2.6)], z1=H, m=mat('UM_Wall', 0xd8d0c4, 0, .7), t=.2)
    glass = mat('UM_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True)
    goods = [mat(f'UM_Good{i}', c, 0, .5) for i, c in enumerate((0xd84a4a, 0x4a7ad8, 0xf0c040, 0x2a2a2a, 0xf0f0f0, 0xd890b0, 0x6ab06a, 0x8a6a4a))]
    shops = ['옷가게 KURO룩', '폰케이스', '액세서리', '신발', '화장품', '분식', '안경', '꽃집', '옷가게 데일리', '양말·잡화', '가방', '모자', '휴대폰 수리', '향수', '키즈', '카페']
    shutter = None
    for k in range(16):
        side = -1 if k < 8 else 1; i = k % 8
        x = X0 + 1.9 + i * 3.6; yb = side * (W / 2)
        sh = node(f'shop{k}', rt, (x, yb, 0), (0, 0, 0 if side > 0 else PI))
        box(f'sh{k}_back', (3.5, .1, H), (0, 2.4, H / 2), mat('UM_ShopWall', 0xf4f0ea, 0, .7), sh)
        for sx in (-1, 1): box(f'sh{k}_side{sx}', (.1, 2.5, H), (sx * 1.75, 1.2, H / 2), mat('UM_Pier', 0x8a8a90, .4, .4), sh)
        box(f'sh{k}_floor', (3.5, 2.4, .02), (0, 1.2, .005), mat('UM_ShopFloor', 0xe8e4dc, 0, .4), sh)
        box(f'sh{k}_glass', (2.2, .02, 2.3), (-.6, 0, 1.15), glass, sh)
        box(f'sh{k}_fascia', (3.5, .1, .5), (0, -.02, 2.6), mat('UM_Fascia', 0x2a2a30, .2, .4), sh)
        sign(f'um_sign{k}', [shops[k]], 2.6, .36, (0, -.075, 2.6), ((170, 30, 50), (30, 60, 150), (40, 40, 46), (30, 110, 60))[k % 4], (255, 255, 255), sh, res=(800, 110), emit=1.5)
        box(f'sh{k}_light', (2.4, .5, .03), (0, 1.3, H - .04), glow('UM_ShopLight', 0xfff4e6, 7), sh)
        if k % 8 in (0, 3, 6):
            stick(f'sh{k}_rail', (-1.2, 1.0, 1.7), (1.2, 1.0, 1.7), .012, M_chrome(), sh, 6)
            for q in range(9): box(f'sh{k}_cloth{q}', (.06, .45, .75), (-1.1 + q * .27, 1.0, 1.3), goods[(q + k) % 8], sh)
        elif k % 8 in (1, 4, 7):
            for r_ in range(4):
                box(f'sh{k}_shelf{r_}', (3.0, .35, .02), (0, 2.15, .5 + r_ * .45), M_satin(), sh)
                for q in range(10): rbox(f'sh{k}_item{r_}{q}', (.12, .08, .18), (-1.35 + q * .3, 2.15, .6 + r_ * .45), goods[(q + r_ + k) % 8], sh, .01)
        else:
            box(f'sh{k}_counter', (2.0, .6, .9), (0, 1.4, .45), mat('UM_Counter', 0xf4f4f2, 0, .4), sh)
            for q in range(6): rbox(f'sh{k}_disp{q}', (.18, .18, .12), (-.8 + q * .32, 1.4, .96), goods[(q + k) % 8], sh, .02)
        if k == 10:
            shutter = node('shutter', sh, (0, -.05, 2.35))
            for q in range(12): box(f'shutter_slat{q}', (3.4, .03, .2), (0, 0, -q * .195 - .1), mat('UM_Shutter', 0xa8acb0, .7, .4), shutter)
    for k in range(5):
        x = X0 + 4 + k * 5.5
        cyl(f'column{k}', .3, H, (x, 0, H / 2), mat('UM_Column', 0xf0ece4, 0, .3, coat=.6), rt, 24)
        torus(f'bench{k}', .55, .12, (x, 0, .42), mat('UM_Bench', 0x8a6a48, 0, .5), rt, 24, 8)
        for a in range(4): stick(f'bench{k}_leg{a}', (x + .55 * math.cos(a * PI / 2), .55 * math.sin(a * PI / 2), 0), (x + .55 * math.cos(a * PI / 2), .55 * math.sin(a * PI / 2), .38), .02, M_satin(), rt, 4)
    for q, x in enumerate((-8, 3, 12)):
        sg = node(f'exit_sign{q}', rt, (x, 0, H - .35))
        box(f'es{q}_box', (1.6, .1, .35), (0, 0, 0), mat('UM_Sign', 0x1e5a3a, 0, .4), sg)
        sign(f'um_exit{q}', ['출구 3 · 4  →'], 1.5, .3, (0, -.055, 0), (30, 90, 60), (255, 255, 255), sg, res=(600, 120), emit=3)
        sign(f'um_exitb{q}', ['←  출구 1 · 2'], 1.5, .3, (0, .055, 0), (30, 90, 60), (255, 255, 255), sg, rot=(0, 0, PI), res=(600, 120), emit=3)
        for sx in (-1, 1): stick(f'es{q}_rod{sx}', (sx * .6, 0, .17), (sx * .6, 0, .35), .006, M_satin(), sg, 4)
    # stair at the far end
    for q in range(12): box(f'stair{q}', (2.0, .3, .17), (X1 + .6 + q * .3, 0, .085 + q * .17), mat('UM_Stair', 0xb8b0a4, 0, .6), rt)
    box('stair_wall_l', (4, .1, 3), (X1 + 2.2, -1.05, 1.5), mat('UM_Wall', 0xd8d0c4, 0, .7), rt)
    box('stair_wall_r', (4, .1, 3), (X1 + 2.2, 1.05, 1.5), mat('UM_Wall', 0xd8d0c4, 0, .7), rt)
    tk = node('ticker', rt, (X0 + .12, 0, 2.2), (0, 0, PI / 2))
    box('tk_frame', (3.2, .08, .45), (0, 0, 0), M_blackmatte(), tk)
    t1 = node('tk_a', tk); t2 = node('tk_b', tk)
    plane_uv('tk_scr1', 3.1, .38, (0, -.042, 0), mat('UM_Tick1', 0xffffff, 0, .3, emit_tex=_tex('um_tick1.jpg', (1200, 150), ticker_tex('KURO 지하상가 영업시간 10:00 - 22:00')), emit_s=3, tex='um_tick1.jpg'), t1)
    plane_uv('tk_scr2', 3.1, .38, (0, -.043, 0), mat('UM_Tick2', 0xffffff, 0, .3, emit_tex=_tex('um_tick2.jpg', (1200, 150), ticker_tex('연말 특가 세일  최대 70%')), emit_s=3, tex='um_tick2.jpg'), t2)
    t2.scale = OFF
    lights = node('lights', rt)
    for k in range(14):
        x = X0 + 1.2 + k * 2.1
        box(f'cl{k}', (1.4, .25, .03), (x, 0, H - .09), glow('UM_Panel', 0xfff6ea, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(shutter, 'shutter', 'location', [(0, (0, -.05, 2.35)), (.3, (0, -.05, 2.35)), (3.0, (0, -.05, 4.6)), (D_, (0, -.05, 4.6))])
    clip(shutter, 'shutter', 'scale', [(0, (1, 1, 1)), (3.0, (1, 1, .1)), (D_, (1, 1, .1))])
    clip(t1, 'ticker', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    clip(t2, 'ticker', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def tips_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 244, 240)); r = random.Random(41)
    for i in range(8):
        for j in range(5):
            x, y = 30 + i * (W - 60) // 8, 40 + j * (H_ - 80) // 5
            c = (r.randint(120, 255), r.randint(60, 200), r.randint(100, 230))
            d.rounded_rectangle([x, y, x + 34, y + 56], radius=16, fill=c)
            if r.random() > .5: d.ellipse([x + 10, y + 14, x + 24, y + 28], fill=(255, 255, 255))
    d.text((W / 2, H_ - 20), 'KURO 네일 디자인', font=ImageFont.truetype(FK, 26), fill=(160, 90, 120), anchor='mm')

def nail_salon(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.25, 2.25, 2.7
    box('floor', (6, 4.5, .04), (0, 0, -.02), mat('NS_Floor', 0xffffff, 0, .2, tex=_tex('ns_floor.jpg', (512, 512), tile_tex((240, 236, 232), (220, 214, 210), 2)), coat=.8), rt); uv_box(rt.children[-1], 1.2)
    box('ceiling', (6, 4.5, .04), (0, 0, H + .02), mat('NS_Ceil', 0xfaf8f6, 0, .8), rt)
    wm = mat('NS_Wall', 0xf6e6e4, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.4, 2.4, 0, 2.4), (3.5, 5.6, .8, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    glass = mat('NS_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True)
    box('front_glass', (2.1, .02, 1.5), (1.55, Y0, 1.55), glass, rt)
    # polish rack on the back wall
    pr = node('polish_rack', rt, (0, Y1 - .1, 0))
    box('pr_back', (3.6, .04, 1.6), (0, .02, 1.6), mat('NS_RackBack', 0xffffff, 0, .4), pr)
    rr = random.Random(9)
    for r_ in range(7):
        box(f'pr_shelf{r_}', (3.6, .1, .015), (0, -.04, .85 + r_ * .23), mat('NS_Acryl', 0xf4f8ff, 0, .05, transm=.8), pr)
        for q in range(22):
            h = rr.random(); c = (int(255 * (.5 + .5 * math.sin(h * 6.28))), int(255 * (.5 + .5 * math.sin(h * 6.28 + 2.1))), int(255 * (.5 + .5 * math.sin(h * 6.28 + 4.2))))
            col = (c[0] << 16) | (c[1] << 8) | c[2]
            cyl(f'pb{r_}_{q}', .018, .07, (-1.7 + q * .16, -.04, .895 + r_ * .23), mat(f'NS_Pol{(r_ * 22 + q) % 24}', col, 0, .05, coat=1, transm=.2), pr, 8)
            cyl(f'pc{r_}_{q}', .008, .04, (-1.7 + q * .16, -.04, .95 + r_ * .23), M_blackgloss(), pr, 6)
    sign('ns_rack_lbl', ['KURO 네일  컬러 220'], 1.6, .2, (0, -.03, 2.55), (255, 255, 255), (200, 90, 130), pr, res=(700, 90), emit=0)
    # manicure tables
    uvs = []; brush = None
    for k in range(3):
        x = -1.9 + k * 1.6
        tb = node(f'mani{k}', rt, (x, .4, 0))
        box(f'mn{k}_top', (1.1, .5, .04), (0, 0, .75), mat('NS_Table', 0xffffff, 0, .3, coat=.6), tb)
        box(f'mn{k}_body', (1.0, .45, .72), (0, 0, .36), mat('NS_TableBody', 0xf0e0e0, 0, .4), tb)
        rbox(f'mn{k}_rest', (.2, .12, .05), (0, 0, .79), mat('NS_Rest', 0xf4c8d0, 0, .8), tb, .02)
        stick(f'mn{k}_lamp_arm', (.45, .15, .77), (.25, 0, 1.2), .01, M_satin(), tb, 6)
        cyl(f'mn{k}_lamp', .08, .06, (.2, 0, 1.18), glow('NS_Lamp', 0xfff8f0, 6), tb, 16)
        uv = node(f'mn{k}_uvn', tb, (-.35, 0, .78))
        rbox(f'mn{k}_uv', (.24, .2, .1), (0, 0, .05), mat('NS_UVBody', 0xffffff, 0, .3), uv, .04)
        ul = node(f'mn{k}_uvlit', uv); box(f'mn{k}_uvglow', (.18, .14, .01), (0, 0, .02), glow('NS_UV', 0x9a40ff, 10), ul); ul.scale = OFF; uvs.append(ul)
        for q in range(5): cyl(f'mn{k}_btl{q}', .015, .06, (.1 + q * .05, .18, .8), mat(f'NS_Pol{(k * 5 + q) % 24}', 0xd84a6a, 0, .05, coat=1), tb, 8)
        exec_chair(f'mn{k}_client', tb, (0, -.6, 0), PI, 0xf0e0d0, 1.0)
        box(f'mn{k}_stool', (.4, .4, .05), (0, .6, .5), mat('NS_Stool', 0xf4c8d0, 0, .5), tb); stick(f'mn{k}_stp', (0, .6, 0), (0, .6, .48), .02, M_chrome(), tb, 6)
        if k == 1:
            brush = node('nail_brush', tb, (0, .05, .85))
            stick('nb_handle', (0, 0, 0), (.04, .12, .1), .004, M_blackgloss(), brush, 6)
            cyl('nb_tip', .003, .015, (0, 0, -.005), mat('NS_Pol3', 0xd84a6a, 0, .05, coat=1), brush, 6)
    # pedicure chairs on the left wall
    for q in range(2):
        pc = node(f'pedi{q}', rt, (X0 + .6, -.9 + q * 1.3, 0), (0, 0, PI / 2))
        rbox(f'pd{q}_base', (.75, .8, .55), (0, 0, .28), mat('NS_PediBase', 0xffffff, 0, .3), pc, .05)
        rbox(f'pd{q}_seat', (.7, .7, .15), (0, 0, .62), mat('NS_Leather', 0xd8c0b0, 0, .4, coat=.3), pc, .05)
        rbox(f'pd{q}_back', (.7, .15, .8), (0, .35, 1.0), mat('NS_Leather', 0xd8c0b0, 0, .4, coat=.3), pc, .05, rot=(-.25, 0, 0))
        for sx in (-1, 1): rbox(f'pd{q}_arm{sx}', (.1, .6, .12), (sx * .38, 0, .78), mat('NS_Leather', 0xd8c0b0, 0, .4, coat=.3), pc, .03)
        cyl(f'pd{q}_basin', .25, .15, (0, -.7, .08), mat('NS_Basin', 0xf4f4f6, .6, .2), pc, 20, r2=.22)
        cyl(f'pd{q}_water', .23, .01, (0, -.7, .14), mat('NS_Water', 0x9ad0e0, 0, .05, transm=.7, coat=1), pc, 20)
    plane_uv('tips_board', 1.0, .7, (X1 - .07, .6, 1.5), mat('NS_Tips', 0xffffff, 0, .5, tex=_tex('ns_tips.jpg', (600, 420), tips_tex)), rt, rot=(0, 0, -PI / 2))
    sofa = node('sofa', rt, (X1 - .5, -1.4, 0), (0, 0, -PI / 2))
    sm = mat('NS_Sofa', 0xf0d8d8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1)
    rbox('sf_seat', (1.4, .7, .4), (0, 0, .25), sm, sofa, .08); rbox('sf_back', (1.4, .2, .5), (0, .28, .6), sm, sofa, .08)
    box('reception', (1.2, .5, 1.0), (-2.2, -1.75, .5), mat('NS_Recep', 0xffffff, 0, .3, coat=.6), rt)
    sign('ns_name', ['KURO 네일'], 1.6, .45, (1.55, Y0 - .07, 2.5), (255, 240, 244), (200, 80, 120), rt, res=(700, 200), emit=2)
    plant('plant0', rt, (X1 - .4, -2.0, 0), .9)
    lights = node('lights', rt)
    for x in (-1.6, 0, 1.6): cyl(f'cl{x}', .22, .03, (x, 0, H - .02), glow('NS_Ceil', 0xfff6f0, 10), lights, 20)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, ul in enumerate(uvs): clip(ul, 'uv', 'scale', [(0, OFF), (.3 + k * .2, OFF), (.35 + k * .2, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(brush, 'polish', 'location', [(t, (.02 * math.sin(t * 4), .05 + .015 * math.sin(t * 9), .85 - .02 * abs(math.sin(t * 2)))) for t in [i / 8 for i in range(33)]])
    return rt

for f in (underground_mall, nail_salon): f.keep_origin = True
ASSETS = {'ka_set_underground_mall': underground_mall, 'ka_set_nail_salon': nail_salon}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
