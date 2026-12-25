"""Walk-in sets: self-service laundromat and cinema hall.
ka_set_laundromat: coin laundry (about 7 x 4.5 m): a row of six front-load washers and a stacked dryer wall with round glass doors
  and spinning drums, a folding table with baskets and folded towels, plastic chairs, a detergent vending machine, a payment kiosk,
  a TV, notice board and a window to the street.  Clips: 'spin' (drums turn), 'illuminate' (lights flicker on).
ka_set_cinema: cinema hall (about 14 x 12 m): stepped stadium seating with eight rows of red seats with cup holders, aisle step
  lights, a big screen with masking, curtains on the side walls, exit signs and a projector booth window.  Clips: 'show' (house
  lights dim, screen and projector beam brighten), 'illuminate'.
All names fictional (KURO).  run: python3 a_set_laundry_cinema.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, plant
from a_props_hd19 import M_steel

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))

# ================================================================ laundromat
def washer(name, parent, loc, rz=0, r=random.Random(1), col=0xf2f2ee, dryer=False):
    g = node(name, parent, loc, (0, 0, rz))
    body = mat(f'LC_Body{col:06x}', col, .1 if dryer else 0, .35, coat=.3)
    rbox(f'{name}_body', (.68, .7, .85), (0, 0, .425), body, g, .02)
    rbox(f'{name}_panel', (.66, .04, .14), (0, -.355, .78), mat('LC_Panel', 0x2a2a2e, .3, .35), g, .01)
    box(f'{name}_display', (.14, .005, .05), (.15, -.377, .78), glow('LC_Display', 0x40e080, 4), g)
    for k in range(3): cyl(f'{name}_btn{k}', .015, .01, (-.2 + k * .06, -.375, .78), mat('LC_Btn', 0xd8d8d8, .5, .3), g, 10, rot=(PI / 2, 0, 0))
    torus(f'{name}_door_ring', .2, .03, (0, -.36, .4), M_chrome(), g, 40, 10).rotation_euler = (PI / 2, 0, 0)
    sphere(f'{name}_glass', .19, (0, -.33, .4), mat('LC_DoorGlass', 0xd8e4ec, 0, .03, transm=.85, alpha=.35), g, 24, 10, (1, .25, 1)).rotation_euler = (0, 0, 0)
    cyl(f'{name}_drum_back', .2, .02, (0, -.05, .4), M_steel(), g, 32, rot=(PI / 2, 0, 0))
    drum = node(f'{name}_drum', g, (0, -.2, .4), (PI / 2, 0, 0))
    for k in range(3):
        a = k * 2 * PI / 3
        rbox(f'{name}_paddle{k}', (.05, .03, .26), (math.cos(a) * .16, math.sin(a) * .16, 0), M_steel(), drum, .01, rot=(0, 0, a))
    cols = [0x2a4a8a, 0xe8e4dc, 0xc83a4a, 0x3a8a5a, 0xe8c040]
    for k in range(5):
        a = r.uniform(0, 2 * PI); rr = r.uniform(.03, .12)
        sculpt(f'{name}_clothes{k}', [E((math.cos(a) * rr, math.sin(a) * rr, r.uniform(-.08, .08)), 1, (.08, .06, .05))], drum, mat(f'LC_Cl{k}', cols[(k + int(loc[0] * 3)) % 5], 0, .9), res=.012)
    return drum

def laundromat(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.25, 2.25, 2.7
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('LC_Floor', 0xffffff, 0, .3, tex='tile_white_col.jpg', coat=.4), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('LC_Ceil', 0xf4f4f0, 0, .9), rt)
    wm = mat('LC_Wall', 0xdcebf0, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(3.0, 3.9, 0, 2.1)], z1=H, m=wm)
    box('w_front_low', (X1 - X0, .12, .5), (0, Y0, .25), wm, rt)
    window_wall(rt, X0 + .06, X1 - .06, Y0, .52, H - .1, 4, 'win')
    plane_uv('outside', 12, 4, (0, Y0 - 3, 1.8), mat('LC_Out', 0xffffff, 0, 1, tex='concrete_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(0, 0, PI))
    r = random.Random(4); drums = []
    for k in range(6):
        drums.append(washer(f'washer{k}', rt, (-2.6 + k * .75, Y1 - .45, 0), 0, r))
    # dryer stack on the left wall
    for k in range(2):
        for j in range(2):
            d = washer(f'dryer{k}{j}', rt, (X0 + .45, -.9 + k * .75, j * .87), PI / 2, r, 0x8a8e94, True); drums.append(d)
    rbox('fold_table', (2.0, .8, .05), (.4, -.2, .85), mat('LC_Table', 0xf4f4f0, 0, .3), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'ft_leg{sx}{sy}', (.4 + sx * .95, -.2 + sy * .35, 0), (.4 + sx * .95, -.2 + sy * .35, .83), .02, M_satin(), rt, 8)
    for k in range(2):
        b = node(f'basket{k}', rt, (-.1 + k * 1.0, -.2, .875))
        lathe(f'basket_body{k}', [(0, 0), (.2, 0), (.25, .25), (.24, .26), (0, .01)], (0, 0, 0), mat(f'LC_Basket{k}', [0x3a8ad8, 0xe86a8a][k], 0, .5), b, 24, close_top=False)
        sculpt(f'basket_clothes{k}', [E((0, 0, .2), 1, (.2, .2, .08))], b, mat(f'LC_Cl{k + 2}', [0xc83a4a, 0x3a8a5a][k], 0, .9), res=.015)
    for k in range(4): rbox(f'towel{k}', (.32, .24, .04), (.6 + (k % 2) * .34, -.15, .895 + (k // 2) * .04), mat(f'LC_Towel{k % 2}', [0xf4f4f0, 0x8ad0e8][k % 2], 0, .9), rt, .015)
    for k in range(3):
        g = node(f'lchair{k}', rt, (X1 - 1.2 + k * .5 - .5, Y0 + .7, 0), (0, 0, PI))
        cm = mat('LC_Chair', 0xe85a2a, 0, .4)
        rbox(f'lc_seat{k}', (.42, .4, .03), (0, 0, .44), cm, g, .015)
        rbox(f'lc_back{k}', (.4, .03, .34), (0, .19, .64), cm, g, .015)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'lc_l{k}{sx}{sy}', (sx * .17, sy * .17, 0), (sx * .17, sy * .17, .43), .01, M_satin(), g, 6)
    vm = node('vending', rt, (X1 - .4, .6, 0))
    rbox('vm_body', (.6, .7, 1.75), (0, 0, .875), mat('LC_Vend', 0x2a6ad8, .2, .4), vm, .02)
    box('vm_glass', (.02, .5, 1.0), (-.31, 0, 1.15), mat('LC_VGlass', 0xd8e8f0, 0, .05, transm=.7, alpha=.4), vm)
    for i in range(4):
        for j in range(4): rbox(f'vm_item{i}{j}', (.1, .08, .14), (-.22, -.18 + j * .12, .75 + i * .24), mat(f'LC_Det{(i + j) % 3}', [0xf0a020, 0x40c0e0, 0xe84a6a][(i + j) % 3], 0, .3), vm, .01)
    plane_uv('vm_label', .5, .14, (-.306, 0, 1.6), mat('LC_VLabel', 0xffffff, 0, .4, tex=_tex('lc_vlabel.jpg', (500, 140), sign_tex('세제 · 섬유유연제', (255, 255, 255), (30, 60, 140), (500, 140), 52))), vm, rot=(0, 0, -PI / 2))
    ko = node('kiosk', rt, (X1 - .35, -.6, 0))
    rbox('ko_body', (.4, .45, 1.3), (0, 0, .65), mat('LC_White', 0xf2f2ee, 0, .4), ko, .02)
    plane_uv('ko_screen', .3, .4, (-.205, 0, 1.0), mat('LC_KoScr', 0xffffff, 0, .2, tex=_tex('lc_ko.jpg', (300, 400), lambda im, d: (d.rectangle([0, 0, 300, 400], fill=(20, 60, 130)), d.text((150, 80), 'KURO', font=ImageFont.truetype(FB, 54), fill=(255, 255, 255), anchor='mm'), d.text((150, 200), '세탁 4,000', font=ImageFont.truetype(FK, 34), fill=(255, 255, 255), anchor='mm'), d.text((150, 260), '건조 3,000', font=ImageFont.truetype(FK, 34), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.4), ko, rot=(0, 0, -PI / 2))
    rbox('tv', (.9, .05, .52), (1.6, Y1 - .09, 2.15), M_blackgloss(), rt, .01)
    plane_uv('tv_scr', .86, .48, (1.6, Y1 - .118, 2.15), mat('LC_Tv', 0xffffff, 0, .2, tex=_tex('lc_tv.jpg', (860, 480), sign_tex('KURO TV  9시 뉴스', (30, 40, 70), (255, 255, 255), (860, 480), 64)), emit_tex=True, emit=0xffffff, emit_s=1.2), rt)
    rbox('notice', (.7, .02, .5), (-1.2, Y1 - .07, 1.8), mat('LC_Cork', 0xb8905a, 0, .9), rt, .005)
    for k in range(4): plane_uv(f'note{k}', .16, .2, (-1.45 + k * .17, Y1 - .085, 1.8 + (k % 2) * .08), mat(f'LC_Note{k}', [0xfff4a0, 0xffffff, 0xa0e8ff, 0xffc0d0][k], 0, .8), rt)
    plane_uv('shop_sign', 2.4, .45, (0, Y0 + .07, H - .3), mat('LC_Sign', 0xffffff, 0, .4, tex=_tex('lc_sign.jpg', (960, 180), sign_tex('KURO 코인빨래방 24H', (30, 110, 200), (255, 255, 255), (960, 180), 90)), emit_tex=True, emit=0xffffff, emit_s=1.2), rt, rot=(0, 0, PI))
    lights = node('lights', rt)
    for i in range(3): box(f'panel{i}', (1.2, .3, .04), (-2.3 + i * 2.3, 0, H - .03), glow('LC_Panel', 0xf4f8ff, 7), lights)
    D_ = 4.0
    for k, d in enumerate(drums):
        sp = (2 if k % 3 else -3) * PI
        clip(d, 'spin', 'rotation_euler', [(0, (PI / 2, 0, 0)), (D_, (PI / 2, 0, sp))], linear=True)
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (.52, OFF), (.6, (1, 1, 1)), (D_, (1, 1, 1))])

# ================================================================ cinema
def seat(name, parent, loc, sm):
    g = node(name, parent, loc)
    rbox(f'{name}_cush', (.5, .5, .14), (0, -.02, .45), sm, g, .05, 3)
    rbox(f'{name}_back', (.5, .12, .62), (0, .25, .8), sm, g, .05, 3, rot=(-.18, 0, 0))
    for s in (-1, 1):
        rbox(f'{name}_arm{s}', (.07, .55, .1), (s * .29, 0, .62), M_blackmatte(), g, .02)
    cyl(f'{name}_cup', .04, .05, (.29, -.22, .63), M_blackmatte(), g, 12)
    rbox(f'{name}_base', (.5, .1, .4), (0, .2, .2), M_blackmatte(), g, .01)
    return g

def cinema(rt):
    X0, X1, Y0, Y1, H = -7, 7, -6, 6, 7.0
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('CN_Carpet', 0x2a1a24, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('CN_Ceil', 0x0e0e12, 0, .9), rt)
    wm = mat('CN_Wall', 0x2a2228, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1))):
        wall(nm, a, b, rt, z1=H, m=wm, t=.15)
    # screen on the front wall (y = Y0), facing +y
    box('screen_mask', (12.4, .05, 5.6), (0, Y0 + .1, 3.9), M_blackmatte(), rt)
    scr = node('screen', rt)
    plane_uv('screen_img', 11.6, 4.9, (0, Y0 + .13, 3.9), mat('CN_Screen', 0xffffff, 0, .4, tex=_tex('cn_screen.jpg', (1600, 676), lambda im, d: (d.rectangle([0, 0, 1600, 676], fill=(20, 30, 50)), [d.line([(0, y), (1600, y)], fill=(int(30 + 120 * y / 676), int(40 + 80 * y / 676), int(90 - 40 * y / 676))) for y in range(676)] and None, d.ellipse([1100, 380, 1300, 580], fill=(255, 200, 120)), d.polygon([(0, 676), (300, 450), (600, 560), (900, 400), (1300, 600), (1600, 480), (1600, 676)], fill=(20, 20, 30)), d.text((800, 160), 'KURO PICTURES', font=ImageFont.truetype(FB, 90), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.5), scr, rot=(0, 0, PI))
    # stage + curtains
    box('stage', (13, 1.2, .5), (0, Y0 + .6, .25), mat('CN_Stage', 0x1a1416, 0, .8), rt)
    for s in (-1, 1):
        for k in range(14):
            sculpt(f'curtain{s}{k}', [E((s * (X1 - .25), Y0 + 1.5 + k * .62, 3.2), 1, (.12, .32, 3.0))], rt, mat('CN_Curtain', 0x6a1020, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.6), res=.06)
    # stepped seating: 8 rows
    sm = mat('CN_Seat', 0xa81828, 0, .55, ntex='fabric_gray_nrm.jpg', nstr=.8)
    steps = node('step_lights', rt)
    for row in range(8):
        y = Y0 + 3.0 + row * 1.0; z = row * .3
        box(f'tier{row}', (X1 - X0, 1.0, .3), (0, y, z + .15 - .3), mat('CN_Carpet', 0x2a1a24, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), rt) if row else None
        if row: box(f'tier_nose{row}', (X1 - X0, .03, .3), (0, y - .5, z - .15), mat('CN_Nose', 0x1a1a1a, 0, .6), rt)
        for i in range(-6, 7):
            if i == 0: continue
            x = i * .58 + (-.29 if i > 0 else .29) * 1.0 * 0 + (.35 if i > 0 else -.35)
            seat(f'seat{row}_{i}', rt, (x, y, z), sm)
        for s in (-1, 1):
            box(f'step_led{row}{s}', (.12, .02, .015), (s * .35 * 0 + 0, y - .49, z + .01), glow('CN_StepLED', 0xffb060, 5), steps)
    # back wall booth window + exit signs
    box('booth_win', (1.2, .05, .5), (0, Y1 - .06, 4.5), mat('CN_BoothWin', 0x8aa0c0, 0, .05, emit=0xc0d0ff, emit_s=3), rt)
    beam = node('beam', rt)
    lathe('beam_cone', [(0, 0), (.25, 0), (3.2, 11.4), (0, 11.4)], (0, Y1 - .1, 4.5), mat('CN_Beam', 0xc8d8ff, 0, .5, emit=0xc8d8ff, emit_s=.15, alpha=.02, double=True), beam, 32, close_top=False).rotation_euler = (PI / 2 + .1, 0, 0)
    for k, (x, y) in enumerate(((X0 + .1, Y0 + 2.0), (X1 - .1, Y0 + 2.0), (X0 + .1, Y1 - 1.0))):
        rz = PI / 2 if x < 0 else -PI / 2
        plane_uv(f'exit{k}', .6, .22, (x + (.02 if x < 0 else -.02), y, 2.6), mat('CN_Exit', 0xffffff, 0, .3, tex=_tex('cn_exit.jpg', (300, 110), sign_tex('EXIT 비상구', (20, 160, 60), (255, 255, 255), (300, 110), 40)), emit_tex=True, emit=0xffffff, emit_s=3), rt, rot=(0, 0, rz))
    house = node('house_lights', rt)
    for i in range(4):
        for j in range(3): cyl(f'house{i}{j}', .12, .03, (-5 + i * 3.3, -2 + j * 3.5, H - .03), glow('CN_House', 0xffe8c0, 10), house, 20)
    for s in (-1, 1):
        for k in range(5): box(f'sconce{s}{k}', (.05, .2, .3), (s * (X1 - .1), Y0 + 2 + k * 2, 3.2), glow('CN_Sconce', 0xffc880, 4), house)
    D_ = 4.0
    clip(house, 'show', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (2.5, OFF), (D_, OFF)])
    clip(beam, 'show', 'scale', [(0, OFF), (2.0, OFF), (2.6, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(house, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.5, (1, 1, 1)), (D_, (1, 1, 1))])

laundromat.keep_origin = True
cinema.keep_origin = True
ASSETS = {'ka_set_laundromat': laundromat, 'ka_set_cinema': cinema}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
