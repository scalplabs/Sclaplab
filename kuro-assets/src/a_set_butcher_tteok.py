"""Walk-in shop sets: a neighbourhood butcher, and a rice-cake mill.
ka_set_butcher: KURO 정육점 (about 6 x 5 m): a long refrigerated display case with trays of marbled beef and pork cuts
  under red-tinted lamps, a price board, a butcher block with a cleaver, a digital scale, a wall of hanging sausages on
  hooks, a walk-in cooler door, wrapping paper roll and plastic bags.  Clips: 'illuminate', 'chop' (the cleaver
  chops), 'cooler' (the cooler door opens with a cold glow).
ka_set_tteok_mill: KURO 떡방앗간 (about 7 x 5 m): two steel steamers with puffing steam, a garae-tteok extruder pushing
  out a long white rice-cake rope onto a cutting table, trays of colourful rice cakes (songpyeon, injeolmi, layered
  cakes), sacks of rice and flour, a roller mill, wooden shelves and a menu board.  Clips: 'illuminate', 'extrude'
  (the rice-cake rope grows), 'steam' (steam puffs rise).
All names fictional (KURO).  run: python3 a_set_butcher_tteok.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont, ImageFilter
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def marble_tex(kind):
    def fn(im, d):
        from PIL import Image, ImageDraw
        W, H_ = im.size; r = random.Random(kind)
        base = (150, 24, 30) if kind == 0 else (196, 92, 96)
        lay = Image.new('RGB', (W, H_), base); dl = ImageDraw.Draw(lay)
        for q in range(140 if kind == 0 else 40):
            x, y = r.uniform(0, W), r.uniform(0, H_)
            pts = [(x, y)]
            for k in range(6): x += r.uniform(-14, 14); y += r.uniform(-14, 14); pts.append((x, y))
            dl.line(pts, fill=(246, 232, 222), width=int(r.uniform(2, 6)))
        if kind == 1: dl.rectangle([0, 0, W, H_ * .25], fill=(244, 232, 220))
        lay = lay.filter(ImageFilter.GaussianBlur(1.5)); im.paste(lay)
    return fn

def price_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(20, 20, 22))
    f = ImageFont.truetype(FK, 44)
    d.text((W / 2, 50), '오늘의 가격 (100g)', font=ImageFont.truetype(FK, 48), fill=(255, 220, 120), anchor='mm')
    rows = [('한우 1++ 등심', '15,900원'), ('한우 채끝', '13,500원'), ('국내산 삼겹살', '3,280원'), ('국내산 목살', '2,980원'), ('양념 불고기', '2,600원')]
    for i, (a, b) in enumerate(rows):
        d.text((40, 130 + i * 70), a, font=f, fill=(255, 255, 255), anchor='lm'); d.text((W - 40, 130 + i * 70), b, font=f, fill=(255, 120, 100), anchor='rm')

def butcher(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.7
    box('floor', (6, 5, .04), (0, 0, -.02), mat('BU_Floor', 0xffffff, 0, .35, tex=_tex('bu_tile.jpg', (512, 512), tile_tex((180, 176, 170), (120, 116, 110), 6)), coat=.5), rt)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('BU_Ceil', 0xf0f0ec, 0, .8), rt)
    tile = mat('BU_Tile', 0xffffff, 0, .25, tex=_tex('bu_walltile.jpg', (512, 512), tile_tex((236, 240, 238), (190, 196, 194), 10)), coat=.5)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(3.6, 4.6, 0, 2.1)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.4, 1.4, 0, 2.1), (2.0, 5.6, .9, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=tile, t=.12)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.0)
    # display case along y=-.6, facing customers at -y
    dc = node('case', rt, (.6, -.7, 0))
    steel = mat('BU_Steel', 0xd0d4d8, .9, .28)
    box('dc_body', (4.0, .9, .85), (0, 0, .425), steel, dc)
    box('dc_bed', (3.9, .8, .02), (0, .02, .86), mat('BU_Bed', 0xe8eef0, .3, .3), dc)
    box('dc_glass', (3.9, .02, .5), (0, -.42, 1.05), mat('BU_Glass', 0xffffff, 0, .02, transm=1, alpha=.15), dc, rot=(-.35, 0, 0))
    box('dc_top', (3.9, .4, .02), (0, .1, 1.32), mat('BU_Glass', 0xffffff, 0, .02, transm=1, alpha=.15), dc)
    for q in range(8):
        x = -1.7 + q * .48
        box(f'tray{q}', (.42, .36, .03), (x, .05, .885), mat('BU_Tray', 0x2a2a2c, 0, .5), dc)
        kind = 0 if q < 4 else 1
        for k in range(3):
            rbox(f'meat{q}_{k}', (.12, .22, .035), (x - .12 + k * .12, .05, .915), mat(f'BU_Meat{kind}', 0xffffff, 0, .45, tex=_tex(f'bu_meat{kind}.jpg', (256, 256), marble_tex(kind)), coat=.4), dc, .01, rot=(0, 0, .15 * (k - 1)))
            plane_uv(f'meat_top{q}_{k}', .11, .21, (x - .12 + k * .12, .05, .9335), mat(f'BU_MeatTop{kind}', 0xffffff, 0, .4, tex=_tex(f'bu_meat{kind}.jpg', (256, 256), marble_tex(kind)), coat=.5), dc, uv=(k * .3, 0, k * .3 + .4, .8), rot=(-PI / 2, 0, .15 * (k - 1)))
        box(f'tag{q}', (.1, .01, .05), (x, -.13, .92), mat('BU_Tag', 0xf8f4e8, 0, .6), dc, rot=(-.6, 0, 0))
    plane_uv('price_board', 1.4, 1.0, (-1.0, Y1 - .065, 1.8), mat('BU_Price', 0xffffff, 0, .5, emit_tex=_tex('bu_price.jpg', (700, 500), price_tex), emit_s=1.5, tex='bu_price.jpg'), rt)
    # back work area
    blk = node('block', rt, (2.2, 1.0, 0))
    box('blk_base', (.8, .6, .75), (0, 0, .375), M_walnut(), blk)
    cyl('blk_top', .38, .15, (0, 0, .82), mat('BU_Block', 0xc8a070, 0, .7, ntex='concrete_nrm.jpg', nstr=.6), blk, 24)
    rbox('blk_meat', (.3, .2, .08), (-.08, 0, .93), mat('BU_Meat0', 0xffffff, 0, .45, tex='bu_meat0.jpg', coat=.4), blk, .02)
    clv = node('cleaver', blk, (.15, 0, 1.15))
    box('clv_blade', (.2, .01, .12), (0, 0, 0), M_chrome(), clv)
    stick('clv_handle', (.1, 0, .03), (.24, 0, .06), .015, M_walnut(), clv, 6)
    sc = node('scale', rt, (2.2, -.7, .86))
    rbox('sc_body', (.3, .28, .1), (0, 0, .05), mat('BU_White', 0xf4f4f2, 0, .4), sc, .02)
    box('sc_plate', (.26, .24, .01), (0, .02, .105), steel, sc)
    box('sc_disp', (.18, .01, .05), (0, -.145, .06), glow('BU_Disp', 0x40ff60, 3), sc)
    stick('hook_rail', (X0 + .3, -.2, 2.2), (X0 + .3, 2.0, 2.2), .02, M_satin(), rt, 6)
    for q in range(8):
        y = 0 + q * .26
        stick(f'hook{q}', (X0 + .3, y, 2.2), (X0 + .3, y, 2.0), .005, M_satin(), rt, 4)
        for k in range(4): cyl(f'sausage{q}_{k}', .025, .16, (X0 + .3, y, 1.9 - k * .17), mat('BU_Sausage', 0x9a3a20, 0, .4, coat=.5), rt, 10)
    cd = node('cooler_door', rt, (.6, Y1 - .07, 0))
    box('cooler_slab', (1.0, .1, 2.08), (.5, 0, 1.04), mat('BU_CoolDoor', 0xe8ecef, .6, .3), cd)
    box('cooler_handle', (.05, .1, .4), (.88, -.08, 1.1), M_satin(), cd)
    cold = node('cold', rt)
    box('cold_glow', (.95, .02, 2.0), (1.1, Y1 + .05, 1.04), glow('BU_Cold', 0xb8e0ff, 6), cold)
    cold.scale = OFF
    cyl('paper_roll', .08, .6, (-.6, 1.6, .95), mat('BU_Paper', 0xf0e8d8, 0, .8), rt, 16, rot=(0, PI / 2, 0))
    sign('bu_name', ['KURO 정육점  한우 · 한돈'], 2.6, .35, (1.0, Y0 - .07, 2.35), (150, 20, 30), (255, 240, 220), rt, rot=(0, 0, 0), res=(1100, 148), emit=2)
    lights = node('lights', rt)
    for x in (-1.2, .0, 1.2, 2.4): box(f'redlamp{x}', (.4, .12, .04), (x, -.6, 1.6), glow('BU_Red', 0xff6050, 18), lights)
    for x in (-1.5, 1.5): box(f'pan{x}', (1.1, .3, .03), (x, .8, H - .03), glow('BU_Panel', 0xf8f8ff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    p = tuple(clv.location)
    keys = []
    for k in range(4):
        t0 = .4 + k * .8
        keys += [(t0, (p[0], p[1], p[2])), (t0 + .3, (p[0] - .05, p[1], p[2] - .18)), (t0 + .4, (p[0] - .05, p[1], p[2] - .18))]
    clip(clv, 'chop', 'location', [(0, p)] + keys + [(D_, p)])
    clv.location = p
    clip(cd, 'cooler', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.0, (0, 0, 1.6)), (D_, (0, 0, 1.6))])
    clip(cold, 'cooler', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def tteok_mill(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.7
    box('floor', (7, 5, .04), (0, 0, -.02), mat('TM_Floor', 0x9a9890, 0, .6, ntex='concrete_nrm.jpg', nstr=.8), rt)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('TM_Ceil', 0xece8e0, 0, .8), rt)
    wm = mat('TM_Wall', 0xf0e8d8, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 1.5, 0, 2.1), (2.0, 6.5, .9, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    steel = mat('TM_Steel', 0xc8ccd0, .9, .3)
    puffs = []
    for k, x in enumerate((-2.4, -1.3)):
        st = node(f'steamer{k}', rt, (x, 1.6, 0))
        cyl(f'st{k}_base', .42, .5, (0, 0, .25), M_blackmatte(), st, 24)
        cyl(f'st{k}_pot', .45, .4, (0, 0, .7), steel, st, 24)
        for q in range(3): cyl(f'st{k}_tier{q}', .44, .18, (0, 0, .98 + q * .19), mat('TM_Bamboo', 0xc8a060, 0, .7), st, 24)
        cyl(f'st{k}_lid', .45, .05, (0, 0, 1.55), mat('TM_Bamboo', 0xc8a060, 0, .7), st, 24)
        for q in range(5):
            pf = sphere(f'steam{k}_{q}', .12 + q * .03, (0, 0, 1.7 + q * .15), mat('TM_Steam', 0xffffff, 0, .9, transm=.3, alpha=.25), rt, 10, 8)
            pf.location = (x + .02 * q, 1.6, 1.7 + q * .15); puffs.append(pf)
    ex = node('extruder', rt, (.8, 1.6, 0))
    box('ex_body', (.7, .7, 1.0), (0, 0, .5), mat('TM_Machine', 0x4a7aa0, .4, .4), ex)
    lathe('ex_hopper', [(.1, 0), (.35, .4), (.33, .42), (.08, .02)], (0, 0, 1.0), steel, ex, 20)
    cyl('ex_nozzle', .06, .2, (0, -.4, .75), steel, ex, 14, rot=(PI / 2, 0, 0))
    tb = node('cut_table', rt, (.8, .1, 0))
    box('tb_top', (.8, 2.2, .05), (0, -.2, .78), steel, tb)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'tb_leg{sx}{sy}', (sx * .35, -.2 + sy * 1.0, 0), (sx * .35, -.2 + sy * 1.0, .76), .02, M_satin(), tb, 6)
    rope = node('rope', rt, (.8, 1.1, .84))
    cyl('rope_body', .045, 1.0, (0, -.5, 0), mat('TM_Tteok', 0xf6f2e8, 0, .35, coat=.3), rope, 16, rot=(PI / 2, 0, 0))
    for q in range(6): cyl(f'cut_piece{q}', .045, .25, (.8 + (q % 2) * .12 - .06, -.6 - (q // 2) * .3, .84), mat('TM_Tteok', 0xf6f2e8, 0, .35, coat=.3), rt, 14, rot=(PI / 2, 0, 0))
    # display trays near front
    dt = node('display', rt, (-1.4, -1.6, 0))
    box('dt_table', (2.6, .8, .8), (0, 0, .4), M_walnut(), dt)
    r = random.Random(8)
    cols = [(0xf4f0e4, 'song'), (0x9ad08a, 'song'), (0xf0a0b0, 'song'), (0xd8b070, 'injeol'), (0x7a5a40, 'injeol'), (0xf8f8f0, 'layer')]
    for k, (c, kind) in enumerate(cols):
        x = -1.05 + k * .42
        box(f'dt_tray{k}', (.38, .5, .02), (x, 0, .81), mat('TM_Tray', 0xe0e0dc, .3, .4), dt)
        for q in range(9):
            px, py = x - .12 + (q % 3) * .12, -.15 + (q // 3) * .15
            if kind == 'song': sphere(f'tk{k}_{q}', .035, (px, py, .845), mat(f'TM_Song{k}', c, 0, .4, coat=.4), dt, 10, 6, scale=(1.4, .9, .7))
            elif kind == 'injeol': rbox(f'tk{k}_{q}', (.07, .07, .04), (px, py, .84), mat(f'TM_Inj{k}', c, 0, .9, ntex='concrete_nrm.jpg', nstr=1), dt, .01)
            else:
                for L in range(3): box(f'tk{k}_{q}_{L}', (.08, .08, .015), (px, py, .83 + L * .016), mat(f'TM_Layer{L}', (0xf8f8f0, 0x9ad08a, 0xf0a0b0)[L], 0, .5), dt)
    for q in range(5): rbox(f'sack{q}', (.45, .3, .6), (X1 - .4, -1.8 + q * .55, .3), mat('TM_Sack', 0xe0d4b4, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.5), rt, .08)
    ml = node('roller_mill', rt, (2.2, 1.7, 0))
    box('ml_body', (.8, .6, .9), (0, 0, .45), mat('TM_Mill', 0xa83a2a, .3, .5), ml)
    lathe('ml_hopper', [(.08, 0), (.3, .35), (.28, .37), (.06, .02)], (0, 0, .9), steel, ml, 16)
    for z in (1.4, 1.9): box(f'shelf{z}', (2.4, .35, .03), (-1.8, Y1 - .2, z), M_walnut(), rt)
    for q in range(6): lathe(f'jar{q}', [(0, 0), (.07, 0), (.09, .1), (.06, .2), (.07, .22), (0, .22)], (-2.8 + q * .4, Y1 - .2, 1.415), mat('TM_Jar', 0x6a3a20, 0, .4, coat=.6), rt, 14)
    sign('tm_menu', ['가래떡  1kg 8,000원', '송편  1kg 14,000원', '인절미  1팩 5,000원', '떡 맞춤 주문 받습니다'], 1.6, 1.0, (1.8, Y1 - .065, 2.0), (40, 30, 24), (255, 240, 210), rt, res=(640, 400), emit=0)
    sign('tm_name', ['KURO 떡방앗간'], 2.6, .4, (1.2, Y0 - .07, 2.35), (40, 90, 60), (255, 240, 200), rt, rot=(0, 0, 0), res=(1100, 170), emit=2)
    lights = node('lights', rt)
    for x in (-2, 0, 2): box(f'pan{x}', (1.1, .3, .03), (x, 0, H - .03), glow('TM_Panel', 0xfff6e8, 12), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(rope, 'extrude', 'scale', [(0, (1, .05, 1)), (4.0, (1, 1.4, 1))], linear=True)
    for q, pf in enumerate(puffs):
        x0, y0, z0 = pf.location
        clip(pf, 'steam', 'location', [(t, (x0 + .05 * math.sin(t * 2 + q), y0, z0 + ((t * .35 + q * .15) % .75))) for t in [i * .25 for i in range(17)]])
        clip(pf, 'steam', 'scale', [(t, (1 + ((t * .35 + q * .15) % .75), ) * 3) for t in [i * .25 for i in range(17)]])
        pf.location = (x0, y0, z0)
    return rt

for f in (butcher, tteok_mill): f.keep_origin = True
ASSETS = {'ka_set_butcher': butcher, 'ka_set_tteok_mill': tteok_mill}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
