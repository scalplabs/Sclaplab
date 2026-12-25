"""Props HD batch 44 (Korean convenience store / 편의점 interior, HD): double-sided gondola shelf stocked with snacks, noodles and bottles,
checkout counter with POS, card reader and cigarette-style display wall (receipt prints), self coffee machine (cup fills), hot bar with
fish-cake pot and bun steamer (steam), chest ice-cream freezer (glass lid slides), open lunch chiller with lunch boxes and triangle
kimbap (lights on), outdoor plastic table set with parasol (parasol opens), hot-water dispenser with cup noodle (water pours),
hero banana-milk jars, hero triangle kimbap (wrapper peels), glass entrance door with chime (door opens, chime swings),
front fascia sign (lights up).  All brands fictional (KURO).  run: python3 a_props_hd44.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_rubber, M_glass)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd5 import puffs
from a_props_hd2 import sculpt, E
from a_props_hd42 import cyl_uv, M_glowc

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
PI = math.pi

def M_white(): return mat('CV_White', 0xf2f2ee, 0, .4)
def M_green(): return mat('CV_Green', 0x1a8a4a, 0, .4, coat=.2)
def M_steel(): return mat('CV_Steel', 0xc8ccd0, .9, .3)
def M_lit(): return mat('CV_Lit', 0xf8fcff, 0, .3, emit=0xf4f8ff, emit_s=5)

PACK_COLS = [(220, 40, 40), (240, 160, 30), (40, 110, 220), (40, 160, 80), (140, 60, 180), (230, 90, 140), (250, 210, 40), (60, 60, 70)]
PACK_NAMES = ['CRUNCH', 'KURO', 'HONEY', 'NORI', 'SPICY', 'CORN', 'CHOCO', 'SALT']

def pack_tex(k):
    def f(im, d):
        W, H = im.size; c = PACK_COLS[k % 8]; d.rectangle([0, 0, W, H], fill=c)
        d.ellipse([W * .15, H * .4, W * .85, H * .82], fill=(250, 226, 140))
        d.rectangle([0, 0, W, H * .08], fill=tuple(min(255, v + 40) for v in c))
        d.text((W / 2, H * .22), PACK_NAMES[k % 8], font=ImageFont.truetype(FB, int(W * .16)), fill=(255, 255, 255), anchor='mm')
    return f

def label_tex(txt, bg, fg=(255, 255, 255)):
    def f(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=bg)
        d.text((W / 2, H / 2), txt, font=ImageFont.truetype(FB, int(H * .4)), fill=fg, anchor='mm')
    return f

def shelf_items(name, parent, x0, x1, y, z, depth=.3, kind=0, seed=0, face=-1):
    """one shelf row of products; kind 0 snack bags, 1 cup noodles, 2 bottles, 3 cans/boxes"""
    r = random.Random(seed); x = x0; i = 0
    while x < x1 - .06:
        k = r.randrange(8)
        if kind == 0:
            m = mat(f'CV_Pack{k}', 0xffffff, 0, .4, tex=_tex(f'cv_pack{k}.jpg', (200, 260), pack_tex(k)))
            w = .12
            for j in range(2):
                sculpt(f'{name}_b{i}_{j}', [E((x + w / 2, y + face * (.04 - j * .09), z + .13), 1, (.055, .028, .12))], parent, m, res=.014, uv=.12)
        elif kind == 1:
            w = .1; col = [0xe83a2a, 0xf0c020, 0x2a2a2a, 0x3a8ad8][k % 4]
            for j in range(2):
                for h in range(2):
                    lathe(f'{name}_n{i}_{j}_{h}', [(0, 0), (.036, 0), (.046, .09), (0, .09)], (x + w / 2, y + face * (.03 - j * .1), z + .001 + h * .092), mat(f'CV_Noodle{k % 4}', col, 0, .4), parent, 20)
        elif kind == 2:
            w = .075; col = [0xd82a2a, 0x2a8ad8, 0x3ab84a, 0xf0c020, 0x8a2ad8, 0xf06a2a, 0xe8e8e8, 0x6a3a1a][k]
            for j in range(3):
                lathe(f'{name}_bt{i}_{j}', [(0, 0), (.03, 0), (.032, .15), (.014, .2), (.012, .23), (0, .23)], (x + w / 2, y + face * (.05 - j * .08), z + .001), mat(f'CV_Bottle{k}', col, 0, .1, transm=.5, alpha=.75), parent, 14)
                cyl(f'{name}_cap{i}_{j}', .013, .02, (x + w / 2, y + face * (.05 - j * .08), z + .23), mat('CV_BottleCap', 0xffffff, 0, .4), parent, 12)
        else:
            w = .14
            m = mat(f'CV_Box{k}', 0xffffff, 0, .45, tex=_tex(f'cv_box{k}.jpg', (240, 200), label_tex(PACK_NAMES[k], PACK_COLS[k])))
            for j in range(2):
                b = rbox(f'{name}_bx{i}_{j}', (.13, .08, .18), (x + w / 2, y + face * (.03 - j * .1), z + .09), m, parent, .004); uv_box(b, .2)
        x += w + .01; i += 1

# ================================================================ 1. gondola shelf
def cvs_gondola(rt):
    L, H = 1.8, 1.55
    rbox('base', (L, .8, .12), (0, 0, .06), M_white(), rt, .006)
    rbox('spine', (L, .05, H), (0, 0, H / 2 + .1), M_white(), rt, .006)
    for s in (-1, 1):
        rbox(f'end{s}', (.03, .8, H), (s * (L / 2 - .015), 0, H / 2 + .1), M_white(), rt, .006)
    kinds = [3, 0, 1, 2, 0]
    for face in (-1, 1):
        for r in range(5):
            z = .14 + r * .3
            rbox(f'shelf{face}{r}', (L - .04, .36, .02), (0, face * .2, z), M_white(), rt, .004)
            box(f'strip{face}{r}', (L - .04, .006, .04), (0, face * .382, z - .01), mat('CV_PriceStrip', 0xf4f4f0, 0, .5), rt)
            for t in range(6):
                plane_uv(f'tag{face}{r}_{t}', .06, .03, (-.75 + t * .3, face * .386, z - .01), mat('CV_Tag', 0xffffff, 0, .5, tex=_tex(f'cv_tag{t % 3}.jpg', (120, 60), label_tex(['1,500', '2,200', '990'][t % 3], (255, 250, 230), (200, 30, 30)))), rt, rot=(0, 0, 0 if face < 0 else PI))
            shelf_items(f'it{face}{r}', rt, -L / 2 + .05, L / 2 - .05, face * .2, z + .01, kind=kinds[r], seed=r * 7 + (face > 0), face=face)
    rbox('header', (L, .05, .22), (0, 0, H + .2), M_green(), rt, .01)
    for face in (-1, 1):
        text_mesh(f'header_t{face}', 'SNACK  RAMEN  DRINK', .07, (0, face * .027, H + .17), mat('CV_HeadInk', 0xffffff, 0, .4), rt, .002, rot=(PI / 2, 0, 0 if face < 0 else PI))

# ================================================================ 2. checkout counter
def cvs_counter(rt):
    rbox('body', (1.6, .6, .95), (0, 0, .475), M_white(), rt, .01)
    rbox('front', (1.5, .02, .6), (0, -.305, .5), M_green(), rt, .01)
    text_mesh('front_t', 'KURO 24', .14, (0, -.318, .48), mat('CV_FrontInk', 0xffffff, 0, .4), rt, .004)
    rbox('top', (1.7, .66, .04), (0, 0, .97), mat('CV_Top', 0xd8d4cc, 0, .35, coat=.3), rt, .006)
    pos = node('pos', rt, (-.4, .1, .99))
    rbox('pos_base', (.3, .25, .08), (0, 0, .04), M_blackgloss(), pos, .01)
    rbox('pos_mon', (.32, .03, .22), (0, .05, .25), M_blackgloss(), pos, .008, rot=(-.25, 0, 0))
    plane_uv('pos_scr', .29, .19, (0, .032, .25), mat('CV_PosScr', 0xffffff, 0, .2, tex=_tex('cv_pos.jpg', (580, 380), lambda im, d: (d.rectangle([0, 0, 580, 380], fill=(240, 244, 250)), d.rectangle([0, 0, 580, 50], fill=(26, 138, 74)), d.text((290, 25), 'KURO 24  POS', font=ImageFont.truetype(FB, 26), fill=(255, 255, 255), anchor='mm'), [d.text((30, 80 + i * 40), ['BANANA MILK   1,700', 'CUP RAMEN     1,300', 'KIMBAP        1,200', 'ICE COFFEE    1,500', 'TOTAL         5,700'][i], font=ImageFont.truetype(FB, 24), fill=(20, 20, 20)) for i in range(5)])), emit_tex=True, emit=0xffffff, emit_s=1.1), pos, rot=(-.25, 0, 0))
    rbox('drawer', (.4, .4, .1), (-.4, .05, .92), M_blackmatte(), rt, .01)
    rbox('reader', (.08, .12, .05), (.05, -.18, 1.0), M_blackgloss(), rt, .008, rot=(.3, 0, 0))
    sphere('reader_led', .005, (.05, -.235, 1.02), M_glowc('CV_ReaderLED', 0x3aff6a, 6), rt, 8, 6)
    rbox('scanner', (.22, .18, .03), (.4, -.1, 1.005), M_blackgloss(), rt, .01)
    box('scan_glass', (.16, .12, .002), (.4, -.1, 1.021), mat('CV_ScanRed', 0xff2a2a, 0, .1, emit=0xff2a2a, emit_s=2), rt)
    box('printer', (.14, .16, .12), (-.1, .15, 1.05), M_blackmatte(), rt)
    rec = node('receipt', rt, (-.1, .07, 1.08))
    plane_uv('receipt_m', .07, .12, (0, 0, 0), mat('CV_Receipt', 0xffffff, 0, .7, tex=_tex('cv_receipt.jpg', (200, 360), lambda im, d: (d.rectangle([0, 0, 200, 360], fill=(250, 250, 246)), d.text((100, 26), 'KURO 24', font=ImageFont.truetype(FB, 24), fill=(20, 20, 20), anchor='mm'), [d.line([(16, 64 + i * 26), (184 - (i * 31) % 60, 64 + i * 26)], fill=(90, 90, 90), width=4) for i in range(10)]))), rec, rot=(-.6, 0, 0), top=False)
    # display wall behind
    wall = node('wall', rt, (0, .75, 0))
    rbox('wall_back', (2.0, .3, 2.1), (0, .1, 1.05), M_white(), wall, .01)
    rbox('wall_head', (2.0, .32, .2), (0, .0, 2.0), M_green(), wall, .01)
    text_mesh('wall_t', 'KURO 24  HOURS', .09, (0, -.163, 1.97), mat('CV_WallInk', 0xffffff, 0, .4), wall, .003)
    box('wall_light', (1.9, .02, .02), (0, -.16, 1.88), M_lit(), wall)
    for r in range(6):
        z = .95 + r * .15
        box(f'slat{r}', (1.9, .2, .01), (0, -.05, z), mat('CV_Slat', 0xd8d8d4, .3, .4), wall)
        for c in range(16):
            k = (r * 5 + c) % 8
            rbox(f'pk{r}_{c}', (.085, .03, .12), (-.86 + c * .115, -.1, z + .065), mat(f'CV_Pk{k}', 0xffffff, 0, .4, tex=_tex(f'cv_pk{k}.jpg', (120, 180), label_tex(['K', 'U', 'R', 'O', 'M', 'S', 'A', 'L'][k], PACK_COLS[k]))), wall, .003)
    for r in range(3):
        z = .15 + r * .26
        box(f'low_shelf{r}', (1.9, .25, .01), (0, -.03, z), M_white(), wall)
        shelf_items(f'low{r}', wall, -.92, .92, -.05, z + .01, kind=[3, 0, 2][r], seed=40 + r)
    D = 3.0
    clip(rec, 'print', 'scale', [(0, (1, 1, .01)), (.3, (1, 1, .01)), (1.4, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 3. self coffee machine
def cvs_coffee_machine(rt):
    rbox('stand', (.6, .5, .9), (0, 0, .45), M_white(), rt, .01)
    rbox('body', (.42, .45, .62), (0, 0, 1.21), mat('CV_CoffeeBody', 0x1a1a1c, .3, .35, coat=.4), rt, .03)
    rbox('bay', (.3, .2, .26), (0, -.15, 1.08), mat('CV_Bay', 0x2a2a2c, .8, .3), rt, .02)
    rbox('panel', (.32, .03, .2), (0, -.224, 1.4), M_blackgloss(), rt, .01)
    plane_uv('menu', .28, .16, (0, -.24, 1.4), mat('CV_CoffeeMenu', 0xffffff, 0, .2, tex=_tex('cv_coffee_menu.jpg', (560, 320), lambda im, d: (d.rectangle([0, 0, 560, 320], fill=(30, 22, 18)), [d.rounded_rectangle([20 + (i % 3) * 180, 30 + (i // 3) * 140, 180 + (i % 3) * 180, 150 + (i // 3) * 140], 14, fill=[(120, 70, 40), (200, 150, 90), (240, 220, 190)][i % 3]) or d.text((100 + (i % 3) * 180, 90 + (i // 3) * 140), ['AMERICANO', 'LATTE', 'MILK'][i % 3] if i < 3 else ['ICE', 'HOT', 'VANILLA'][i % 3], font=ImageFont.truetype(FB, 22), fill=(255, 255, 255), anchor='mm') for i in range(6)])), emit_tex=True, emit=0xffffff, emit_s=1.4), rt)
    text_mesh('brand', 'KURO CAFE', .035, (0, -.227, 1.24), mat('CV_CafeInk', 0xd8b080, 0, .4), rt, .002)
    stick('nozzle', (0, -.15, 1.2), (0, -.15, 1.17), .012, M_chrome(), rt, 10)
    rbox('drip', (.24, .14, .015), (0, -.17, .957), M_steel(), rt, .004)
    cup = node('cup', rt, (0, -.16, .965))
    lathe('cup_m', [(0, 0), (.035, 0), (.045, .11), (.047, .113), (0, .113)], (0, 0, 0), mat('CV_PaperCup', 0xf4f0e6, 0, .6), cup, 32, close_top=False)
    coffee = node('coffee', cup, (0, 0, .004))
    lathe('coffee_m', [(0, 0), (.035, 0), (.044, .1), (0, .1)], (0, 0, 0), mat('CV_Coffee', 0x3a2214, 0, .1, coat=.6), coffee, 32)
    stream = cyl('stream', .004, .19, (0, -.15, .975), mat('CV_Stream', 0x4a2a18, 0, .1), rt, 8)
    stack = node('cup_stack', rt, (.2, -.12, .9))
    for i in range(8): lathe(f'stack{i}', [(0, 0), (.035, 0), (.045, .11), (0, .11)], (0, 0, i * .018), mat('CV_PaperCup', 0xf4f0e6, 0, .6), stack, 24)
    D = 4.0
    clip(coffee, 'brew', 'scale', [(0, (1, 1, .02)), (.6, (1, 1, .02)), (3.0, (1, 1, 1)), (D, (1, 1, 1))])
    clip(stream, 'brew', 'scale', [(0, (.01, .01, .01)), (.5, (.01, .01, .01)), (.6, (1, 1, 1)), (3.0, (1, 1, 1)), (3.1, (.01, .01, .01)), (D, (.01, .01, .01))])
    puffs(rt, (0, -.16, 1.1), 4, D, .18, .02, 'steam', t0=1.5)

# ================================================================ 4. hot bar (fish cake + buns)
def cvs_hotbar(rt):
    rbox('cab', (1.0, .55, .9), (0, 0, .45), M_white(), rt, .01)
    rbox('top', (1.05, .6, .03), (0, 0, .915), M_steel(), rt, .006)
    # oden pot (left)
    pot = node('oden', rt, (-.25, -.02, .93))
    rbox('pot', (.42, .4, .16), (0, 0, .08), M_steel(), pot, .02)
    box('broth', (.38, .36, .005), (0, 0, .145), mat('CV_OdenBroth', 0xb87a3a, 0, .1, coat=.5), pot)
    for i in range(10):
        x = -.15 + (i % 5) * .075; y = -.1 + (i // 5) * .18
        stick(f'skewer{i}', (x, y, .1), (x + .01, y + .02, .32), .003, mat('CV_Skewer', 0xdcc08a, 0, .6), pot, 6)
        if i % 2:
            sculpt(f'fishcake{i}', [E((x + .004, y + .006, .19), 1, (.03, .012, .05)), E((x + .006, y + .01, .24), 1, (.028, .012, .035))], pot, mat('CV_FishCake', 0xd8a868, 0, .5), res=.005)
        else:
            sphere(f'ball{i}', .025, (x + .004, y + .008, .2), mat('CV_FishBall', 0xc89858, 0, .5), pot, 14, 10)
    # bun steamer (right): glass box with shelves
    st = node('buns', rt, (.25, 0, .93))
    rbox('st_base', (.42, .44, .04), (0, 0, .02), M_steel(), st, .008)
    rbox('st_roof', (.42, .44, .04), (0, 0, .48), M_green(), st, .008)
    text_mesh('st_t', 'HOT BUNS', .04, (0, -.222, .47), mat('CV_StInk', 0xffffff, 0, .4), st, .002)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'st_post{sx}{sy}', (.02, .02, .42), (sx * .2, sy * .21, .25), M_steel(), st)
    for s in (-1, 1): box(f'st_side{s}', (.004, .4, .42), (s * .205, 0, .25), mat('CV_StGlass', 0xe8f0f0, .1, .03, transm=.85, alpha=.2), st)
    box('st_back', (.4, .004, .42), (0, .215, .25), mat('CV_StGlass', 0xe8f0f0, .1, .03, transm=.85, alpha=.2), st)
    door = node('st_door', st, (-.2, -.215, .25))
    box('st_door_m', (.4, .004, .42), (.2, 0, 0), mat('CV_StGlass', 0xe8f0f0, .1, .03, transm=.85, alpha=.2), door)
    for r in range(2):
        z = .08 + r * .2
        box(f'st_rack{r}', (.38, .38, .006), (0, 0, z), M_steel(), st)
        for c in range(6):
            col = [0xf4efe6, 0xf0e4d0, 0xe8d8c0][c % 3]
            sphere(f'bun{r}_{c}', .045, (-.12 + (c % 3) * .12, -.08 + (c // 3) * .15, z + .03), mat(f'CV_Bun{c % 3}', col, 0, .55), st, 18, 12, (1, 1, .7))
    box('st_lamp', (.38, .3, .01), (0, 0, .455), M_glowc('CV_StLamp', 0xffd090, 4), st)
    plane_uv('price_card', .2, .08, (-.25, -.282, .8), mat('CV_OdenPrice', 0xffffff, 0, .5, tex=_tex('cv_oden_price.jpg', (300, 120), label_tex('ODEN 800', (255, 240, 200), (200, 40, 30)))), rt)
    D = 3.0
    puffs(rt, (-.25, -.02, 1.1), 6, D, .25, .03, 'steam')
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.4, (0, 0, -1.4)), (2.4, (0, 0, -1.4)), (D, (0, 0, 0))])

# ================================================================ 5. ice cream chest freezer
def cvs_ice_freezer(rt):
    L, W, H = 1.5, .7, .85
    rbox('body_bot', (L - .1, W - .1, .45), (0, 0, .225), M_white(), rt, .03)
    for sy in (-1, 1): rbox(f'body_wall{sy}', (L, .06, H - .05), (0, sy * (W / 2 - .03), (H - .05) / 2), M_white(), rt, .02)
    for sx in (-1, 1): rbox(f'body_end{sx}', (.06, W, H - .05), (sx * (L / 2 - .03), 0, (H - .05) / 2), M_white(), rt, .02)
    for sy in (-1, 1): box(f'rim{sy}', (L, .07, .05), (0, sy * (W / 2 - .035), H - .025), M_steel(), rt)
    for sx in (-1, 1): box(f'rim_e{sx}', (.07, W, .05), (sx * (L / 2 - .035), 0, H - .025), M_steel(), rt)
    rbox('front_panel', (L - .1, .02, .4), (0, -W / 2 - .005, .45), mat('CV_IcePanel', 0x2a8ad8, 0, .4), rt, .01)
    text_mesh('front_t', 'KURO ICE', .12, (0, -W / 2 - .018, .42), mat('CV_IceInk', 0xffffff, 0, .4), rt, .004)
    box('well', (L - .1, W - .1, .005), (0, 0, .455), mat('CV_IceWell', 0xe8f0f4, 0, .5), rt)
    cols = [0xf0d0e0, 0xd8f0ff, 0xfff0b0, 0x8a5a3a, 0x3aa86a, 0xff8a4a]
    r = random.Random(4)
    for i in range(36):
        x = -.62 + (i % 12) * .11; y = -.2 + (i // 12) * .2
        k = r.randrange(6)
        b = rbox(f'ice{i}', (.09, .16, .05), (x, y, .5 + (i % 3) * .06 + r.uniform(0, .04)), mat(f'CV_IceBox{k}', 0xffffff, 0, .4, tex=_tex(f'cv_ice{k}.jpg', (160, 260), label_tex(['BERRY', 'MINT', 'VANILLA', 'CHOCO', 'MELON', 'MANGO'][k], tuple((cols[k] >> s) & 255 for s in (16, 8, 0)), (40, 40, 60)))), rt, .006)
        b.rotation_euler = (r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(-.2, .2)); uv_box(b, .2)
    gm = mat('CV_FrzGlass', 0xdce6ec, 0, .03, transm=.9, alpha=.2)
    box('lid_back', (L / 2, W - .02, .012), (L / 4 - .02, 0, H + .006), gm, rt)
    lid = node('lid', rt, (-L / 4 + .02, 0, H + .02))
    box('lid_front', (L / 2, W - .02, .012), (0, 0, 0), gm, lid)
    box('lid_handle', (.2, .03, .015), (0, -W / 2 + .04, .012), M_steel(), lid)
    D = 3.0
    clip(lid, 'open', 'location', [(0, (-L / 4 + .02, 0, H + .02)), (.5, (-L / 4 + .02, 0, H + .02)), (1.4, (L / 4 - .08, 0, H + .02)), (2.4, (L / 4 - .08, 0, H + .02)), (D, (-L / 4 + .02, 0, H + .02))])

# ================================================================ 6. open lunch chiller
def kimbap_tex(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 250, 250))
    d.rectangle([0, H * .55, W, H], fill=(220, 40, 40)); d.text((W / 2, H * .3), 'KURO', font=ImageFont.truetype(FB, int(H * .22)), fill=(26, 138, 74), anchor='mm')
    d.text((W / 2, H * .78), 'TUNA MAYO', font=ImageFont.truetype(FB, int(H * .14)), fill=(255, 255, 255), anchor='mm')

def triangle(name, parent, loc, m, rot=(0, 0, 0), s=1.0):
    bm = bmesh.new(); L = bm.loops.layers.uv.verify()
    pts = [(-.055, 0), (.055, 0), (0, .09)]
    f0 = [bm.verts.new((x * s, -.018 * s, z * s)) for x, z in pts]
    f1 = [bm.verts.new((x * s, .018 * s, z * s)) for x, z in pts]
    fa = bm.faces.new(f0[::-1]); fb = bm.faces.new(f1)
    for f in (fa, fb):
        for l in f.loops: l[L].uv = (l.vert.co.x / (.11 * s) + .5, l.vert.co.z / (.09 * s))
    for i in range(3): bm.faces.new((f0[i], f0[(i + 1) % 3], f1[(i + 1) % 3], f1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); bevel(o, .006 * s, 2, 60); o.location = loc; o.rotation_euler = rot; shade(o, True, 40); return o

def cvs_lunch_fridge(rt):
    W, D_, H = 1.3, .7, 2.0
    fm = M_white()
    rbox('back', (W, .05, H), (0, D_ / 2 - .025, H / 2), fm, rt, .01)
    for s in (-1, 1): rbox(f'side{s}', (.05, D_, H), (s * (W / 2 - .025), 0, H / 2), fm, rt, .01)
    rbox('canopy', (W, D_ + .05, .25), (0, -.02, H - .125), M_green(), rt, .01)
    text_mesh('canopy_t', 'FRESH  LUNCH', .09, (0, -D_ / 2 - .05, H - .16), mat('CV_CanopyInk', 0xffffff, 0, .4), rt, .003)
    rbox('base', (W, D_, .3), (0, 0, .15), fm, rt, .01)
    lights = []
    lm = mat('CV_FridgeLit', 0xf4f8ff, 0, .3, emit=0xf4f8ff, emit_s=6)
    dm = [mat(f'CV_Dosirak{k}', 0xffffff, 0, .4, tex=_tex(f'cv_dosirak{k}.jpg', (300, 200), lambda im, d, k=k: (d.rectangle([0, 0, 300, 200], fill=(30, 30, 30)), [d.ellipse([20 + j * 90, 40, 100 + j * 90, 120], fill=[(240, 240, 230), (200, 80, 40), (60, 150, 60)][(j + k) % 3]) for j in range(3)], d.rectangle([0, 150, 300, 200], fill=PACK_COLS[k]), d.text((150, 175), ['BULGOGI', 'KIMCHI', 'CUTLET', 'CHICKEN'][k], font=ImageFont.truetype(FB, 26), fill=(255, 255, 255), anchor='mm')))) for k in range(4)]
    km = mat('CV_Kimbap', 0xffffff, 0, .35, tex=_tex('cv_kimbap.jpg', (220, 180), kimbap_tex))
    for r in range(4):
        z = .35 + r * .36; dep = D_ - .15 - r * .05
        rbox(f'deck{r}', (W - .1, dep, .02), (0, -.02 + r * .025, z), M_steel(), rt, .004)
        box(f'edge{r}', (W - .1, .006, .05), (0, -.02 + r * .025 - dep / 2, z + .02), mat('CV_DeckEdge', 0xf8f4e8, 0, .5), rt)
        lights.append(box(f'light{r}', (W - .14, .03, .01), (0, .0 + r * .025, z + .34), lm, rt))
        for c in range(8):
            x = -.55 + c * .155
            if r < 2:
                for j in range(2):
                    b = rbox(f'dos{r}_{c}_{j}', (.14, .2, .05), (x, -.1 + r * .03 + j * .02, z + .035 + j * .055), dm[(r + c + j) % 4], rt, .006); uv_box(b, .3)
            else:
                for j in range(2):
                    triangle(f'tri{r}_{c}_{j}', rt, (x + (j - .5) * .065, -.12 + r * .025 + j * .03, z + .012), km, rot=(.15, 0, 0), s=1.0)
    D = 3.0
    for i, o in enumerate(lights):
        clip(o, 'on', 'scale', [(0, (.001,) * 3), (.3 + i * .15, (.001,) * 3), (.32 + i * .15, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 7. outdoor table set with parasol
def cvs_parasol_set(rt):
    pm = mat('CV_Plastic', 0x2a9a4a, 0, .45)
    cyl('table_top', .42, .03, (0, 0, .7), pm, rt, 40)
    torus('table_rim', .42, .015, (0, 0, .715), pm, rt, 40, 8)
    for i in range(4):
        a = i * PI / 2 + PI / 4
        stick(f'tleg{i}', (math.cos(a) * .3, math.sin(a) * .3, .7), (math.cos(a) * .36, math.sin(a) * .36, 0), .018, pm, rt, 8)
    cm = mat('CV_ChairWhite', 0xf2f2ee, 0, .45)
    for i in range(4):
        a = i * PI / 2
        g = node(f'chair{i}', rt, (math.cos(a) * .72, math.sin(a) * .72, 0), (0, 0, a + PI / 2))
        rbox(f'seat{i}', (.42, .4, .03), (0, 0, .43), cm, g, .015)
        rbox(f'back{i}', (.42, .03, .38), (0, .2, .64), cm, g, .015, rot=(-.15, 0, 0))
        for j in range(4): box(f'slot{i}{j}', (.03, .035, .22), (-.12 + j * .08, .205, .66), mat('CV_ChairGap', 0x404040, 0, .5), g, rot=(-.15, 0, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'cleg{i}{sx}{sy}', (sx * .17, sy * .16, .43), (sx * .2, sy * .2, 0), .014, cm, g, 8)
    stick('pole', (0, 0, 0), (0, 0, 2.35), .02, mat('CV_Pole', 0xe8e8e4, .5, .3), rt, 12)
    cyl('pole_base', .22, .08, (0, 0, 0), mat('CV_Base', 0x2a2a2a, 0, .7), rt, 32)
    can = node('canopy', rt, (0, 0, 2.3))
    n = 8; bm = bmesh.new(); R = 1.2
    c = bm.verts.new((0, 0, .1)); ring = [bm.verts.new((math.cos(i * 2 * PI / n) * R, math.sin(i * 2 * PI / n) * R, -.25)) for i in range(n)]
    for i in range(n): bm.faces.new((c, ring[i], ring[(i + 1) % n]))
    cm2 = mat('CV_Canopy', 0xffffff, 0, .6, tex=_tex('cv_canopy.jpg', (512, 512), lambda im, d: [d.pieslice([0, 0, 512, 512], i * 45, (i + 1) * 45, fill=[(26, 138, 74), (250, 250, 250)][i % 2]) for i in range(8)]), double=True)
    L = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops: l[L].uv = (l.vert.co.x / (2 * R) + .5, l.vert.co.y / (2 * R) + .5)
    from_bm('canopy_m', bm, cm2, can)
    for i in range(n):
        a = i * 2 * PI / n
        stick(f'rib{i}', (0, 0, .08), (math.cos(a) * R * .98, math.sin(a) * R * .98, -.26), .006, mat('CV_Rib', 0xd8d8d4, .6, .3), can, 6)
    for i in range(4):
        a = i * PI / 2 + PI / 8
        text_mesh(f'can_t{i}', 'KURO 24', .1, (math.cos(a) * .95, math.sin(a) * .95, -.17), mat('CV_CanInk', 0xffffff, 0, .4), can, .002, rot=(PI / 2 - .3, 0, a + PI / 2))
    D = 3.0
    clip(can, 'open', 'scale', [(0, (.12, .12, 1.4)), (.4, (.12, .12, 1.4)), (1.6, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 8. hot water dispenser
def cvs_hot_water(rt):
    rbox('stand', (.5, .45, .95), (0, 0, .475), M_white(), rt, .01)
    rbox('body', (.32, .36, .55), (0, .02, 1.23), mat('CV_WaterBody', 0xe8e8e4, .3, .3, coat=.4), rt, .03)
    rbox('bay', (.24, .14, .22), (0, -.11, 1.08), mat('CV_Bay', 0x2a2a2c, .8, .3), rt, .015)
    for i, (c, t) in enumerate(((0xff3a2a, 'HOT'), (0x3a8aff, 'COLD'))):
        cyl(f'btn{i}', .02, .01, (-.05 + i * .1, -.162, 1.38), mat(f'CV_WBtn{i}', c, 0, .3, emit=c, emit_s=2), rt, 20, rot=(PI / 2, 0, 0))
        text_mesh(f'btn_t{i}', t, .022, (-.05 + i * .1, -.163, 1.34), mat('CV_WInk', 0x2a2a2a, 0, .4), rt, .001)
    text_mesh('brand', 'HOT WATER', .04, (0, -.163, 1.44), mat('CV_WInk2', 0xc81e2a, 0, .4), rt, .002)
    stick('tap', (0, -.1, 1.19), (0, -.12, 1.17), .01, M_chrome(), rt, 10)
    rbox('drip', (.2, .12, .015), (0, -.12, .957), M_steel(), rt, .004)
    cup = node('noodle', rt, (0, -.12, .965))
    cyl_uv(lathe('noodle_cup', [(0, 0), (.042, 0), (.058, .1), (.06, .104), (0, .104)], (0, 0, 0), mat('CV_CupN', 0xffffff, 0, .45, tex=_tex('cv_cupn.jpg', (600, 200), lambda im, d: (d.rectangle([0, 0, 600, 200], fill=(240, 180, 30)), d.rectangle([0, 150, 600, 200], fill=(250, 250, 250)), d.text((300, 80), 'KURO  MILD  RAMEN', font=ImageFont.truetype(FB, 44), fill=(160, 30, 20), anchor='mm')))), cup, 40, close_top=False), 0, .104)
    water = node('water', cup, (0, 0, .004))
    cyl('water_m', .055, .09, (0, 0, 0), mat('CV_NoodleWater', 0xd8b070, 0, .05, transm=.5, alpha=.7), water, 32)
    stream = cyl('stream', .004, .2, (0, -.12, .97), mat('CV_WStream', 0xe8f4ff, 0, .05, transm=.9, alpha=.5), rt, 8)
    lid = node('lid', cup, (0, .06, .105))
    cyl('lid_m', .061, .0015, (0, -.06, 0), mat('CV_Lid', 0xd8d8dc, .5, .35), lid, 40)
    D = 4.0
    clip(lid, 'pour', 'rotation_euler', [(0, (1.6, 0, 0)), (D, (1.6, 0, 0))])
    clip(water, 'pour', 'scale', [(0, (1, 1, .02)), (.5, (1, 1, .02)), (2.8, (1, 1, 1)), (D, (1, 1, 1))])
    clip(stream, 'pour', 'scale', [(0, (.01,) * 3), (.4, (.01,) * 3), (.5, (1, 1, 1)), (2.8, (1, 1, 1)), (2.9, (.01,) * 3), (D, (.01,) * 3)])
    puffs(rt, (0, -.12, 1.08), 4, D, .15, .02, 'steam', t0=1.4)

# ================================================================ 9. banana milk jars
def cvs_banana_milk(rt):
    jm = mat('CV_Jar', 0xfff0b0, 0, .15, transm=.3, alpha=.88, coat=.6)
    for i in range(4):
        x = -.075 + (i % 2) * .15; y = -.05 + (i // 2) * .1
        g = node(f'jar{i}', rt, (x, y, 0))
        lathe(f'jar_m{i}', [(0, 0), (.028, 0), (.036, .015), (.042, .05), (.04, .08), (.03, .1), (.02, .115), (.021, .125), (0, .125)], (0, 0, 0), jm, g, 40)
        lathe(f'milk{i}', [(0, .004), (.026, .004), (.034, .015), (.04, .05), (.038, .08), (.028, .098), (0, .098)], (0, 0, 0), mat('CV_BananaMilk', 0xf8e070, 0, .25, coat=.3), g, 32)
        cyl(f'foil{i}', .022, .003, (0, 0, .125), mat('CV_Foil', 0xd8d8dc, 1, .2), g, 24)
        cyl_uv(lathe(f'label{i}', [(.0425, .045), (.0425, .072)], (0, 0, 0), mat('CV_BananaLabel', 0xffffff, 0, .4, tex=_tex('cv_banana_label.jpg', (400, 80), lambda im, d: (d.rectangle([0, 0, 400, 80], fill=(255, 220, 60)), d.text((200, 40), 'KURO BANANA', font=ImageFont.truetype(FB, 36), fill=(40, 90, 180), anchor='mm')))), g, 40, close_top=False, close_bot=False), .045, .072)
    straw = node('straw', rt, (-.075, -.05, .125))
    tube('straw_m', [(0, 0, -.05), (0, 0, .08), (.01, .0, .1), (.04, 0, .11)], .003, mat('CV_Straw', 0xff4a6a, 0, .4), straw, 8)
    D = 3.0
    clip(straw, 'sip', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 1.2)), (1.6, (0, 0, -.6)), (D, (0, 0, 0))])

# ================================================================ 10. hero triangle kimbap
def cvs_triangle_kimbap(rt):
    rice = mat('CV_Rice', 0xf4f2ea, 0, .7)
    nori = mat('CV_Nori', 0x101810, 0, .5)
    triangle('rice', rt, (0, 0, .0), rice, rot=(0, 0, 0), s=1.6)
    nb = node('nori', rt, (0, 0, 0))
    box('nori_m', (.12, .062, .1), (0, 0, .05), nori, nb)
    sculpt('filling', [E((0, -.03, .06), 1, (.03, .005, .02))], rt, mat('CV_Tuna', 0xd8b890, 0, .5), res=.003)
    wr = mat('CV_Wrap', 0xffffff, 0, .2, tex=_tex('cv_kimbap.jpg', (220, 180), kimbap_tex), alpha=.92)
    left = node('wrap_l', rt, (0, 0, 0)); right = node('wrap_r', rt, (0, 0, 0))
    triangle('wrap_lm', left, (-.002, 0, -.002), wr, s=1.66)
    D = 3.0
    clip(left, 'peel', 'location', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (-.25, 0, .02)), (2.4, (-.25, 0, .02)), (D, (0, 0, 0))])
    clip(left, 'peel', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, -.6, .3)), (2.4, (0, -.6, .3)), (D, (0, 0, 0))])
    clip(nb, 'peel', 'scale', [(0, (.001,) * 3), (D, (.001,) * 3)])

# ================================================================ 11. entrance door with chime
def cvs_entrance(rt):
    W, H = 2.0, 2.6
    fm = mat('CV_Frame', 0x8a8e92, .8, .35)
    for s in (-1, 1): box(f'post{s}', (.08, .12, H), (s * (W / 2 - .04), 0, H / 2), fm, rt)
    box('header', (W, .12, .3), (0, 0, H - .15), fm, rt)
    box('sill', (W, .2, .02), (0, 0, .01), fm, rt)
    gm = mat('CV_DoorGlass', 0xdce6ec, 0, .03, transm=.92, alpha=.18)
    box('fixed_glass', (W / 2 - .1, .02, H - .4), (W / 4, 0, (H - .3) / 2 + .02), gm, rt)
    door = node('door', rt, (-W / 2 + .08, 0, 0))
    for k, (sz, lc) in enumerate((((.06, .05, H - .34), (.03, 0, (H - .32) / 2)), ((.06, .05, H - .34), (W / 2 - .17, 0, (H - .32) / 2)), ((W / 2 - .14, .05, .08), (W / 4 - .07, 0, H - .36)), ((W / 2 - .14, .05, .15), (W / 4 - .07, 0, .1)))):
        box(f'door_frame{k}', sz, lc, fm, door)
    box('door_glass', (W / 2 - .2, .015, H - .55), (W / 4 - .07, 0, (H - .32) / 2 + .02), gm, door)
    stick('pull', (W / 2 - .26, -.07, .8), (W / 2 - .26, -.07, 1.3), .015, M_chrome(), door, 10)
    for z in (.82, 1.28): stick(f'pull_mount{z}', (W / 2 - .26, -.07, z), (W / 2 - .26, -.02, z), .01, M_chrome(), door, 8)
    plane_uv('push_sticker', .22, .1, (W / 4 - .07, -.012, 1.05), mat('CV_PushSticker', 0xffffff, 0, .4, tex=_tex('cv_pull.jpg', (220, 100), label_tex('PULL', (26, 138, 74)))), door)
    for i, t in enumerate(('OPEN 24H', 'KURO 24')):
        plane_uv(f'sticker{i}', .5, .14, (W / 4, -.012, 1.5 - i * .5), mat(f'CV_Sticker{i}', 0xffffff, 0, .4, tex=_tex(f'cv_sticker{i}.jpg', (500, 140), label_tex(t, [(26, 138, 74), (200, 40, 40)][i]))), rt)
    chime = node('chime', rt, (-W / 2 + .5, -.07, H - .32))
    stick('chime_arm', (0, 0, 0), (0, 0, -.05), .003, M_satin(), chime, 6)
    bell = node('bell', chime, (0, 0, -.05))
    lathe('bell_m', [(0, -.07), (.03, -.07), (.026, -.03), (.014, -.005), (0, 0)], (0, 0, 0), mat('CV_Brass', 0xc8a040, 1, .25), bell, 24, close_bot=False)
    D = 3.0
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (0, 0, 1.3)), (2.2, (0, 0, 1.3)), (D, (0, 0, 0))])
    clip(bell, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (.8, (.5, 0, 0)), (1.0, (-.4, 0, 0)), (1.2, (.3, 0, 0)), (1.4, (-.15, 0, 0)), (1.7, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 12. front fascia sign
def cvs_sign(rt):
    W = 4.0
    rbox('fascia', (W, .25, .8), (0, 0, .4), M_white(), rt, .02)
    for i, col in enumerate((0x1a8a4a, 0xf0a020, 0xd82a3a)):
        box(f'band{i}', (W, .02, .06), (0, -.13, .14 + i * .07), mat(f'CV_Band{i}', col, 0, .4, emit=col, emit_s=0.0), rt)
    lit = node('lit', rt)
    for i, col in enumerate((0x1a8a4a, 0xf0a020, 0xd82a3a)):
        box(f'band_on{i}', (W, .022, .062), (0, -.131, .14 + i * .07), mat(f'CV_BandOn{i}', col, 0, .3, emit=col, emit_s=5), lit)
    text_mesh('logo', 'KURO 24', .34, (-.4, -.13, .5), mat('CV_Logo', 0x1a8a4a, 0, .3, emit=0x1a8a4a, emit_s=3), rt, .03)
    text_mesh('logo_sub', 'CONVENIENCE', .1, (1.15, -.13, .55), mat('CV_LogoSub', 0x2a2a2a, 0, .4), rt, .01)
    sphere('logo_dot', .07, (1.7, -.13, .62), mat('CV_Dot', 0xd82a3a, 0, .3, emit=0xd82a3a, emit_s=4), rt, 16, 10, (1, .4, 1))
    D = 3.0
    clip(lit, 'on', 'scale', [(0, (.001,) * 3), (.5, (.001,) * 3), (.55, (1, 1, 1)), (.65, (.001,) * 3), (.75, (1, 1, 1)), (D, (1, 1, 1))])

_NAMES = ('cvs_gondola', 'cvs_counter', 'cvs_coffee_machine', 'cvs_hotbar', 'cvs_ice_freezer', 'cvs_lunch_fridge', 'cvs_parasol_set', 'cvs_hot_water',
          'cvs_banana_milk', 'cvs_triangle_kimbap', 'cvs_entrance', 'cvs_sign')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
