"""Walk-in sets: Korean convenience store and a night tent bar (pojangmacha), both made for drama scenes.
ka_set_cvs: KURO 24 편의점 (about 8 x 6 m): glass shop front with an auto door and a KURO 24 fascia, three gondolas of
  snacks and cup noodles, a glass-door drink fridge wall lit from inside, a counter with POS screen, card reader and a
  cigarette wall behind it, a hot-bar and steamed-bun case, a hot-water station for ramen, a window eat-in bar with
  stools, and outside a plastic table with a parasol and chairs.  Clips: 'illuminate', 'door' (auto door slides open),
  'pos' (screen changes).
ka_set_pocha: night pojangmacha (about 6 x 4 m): an orange translucent tent with zip-up window panels and a hand-painted
  menu, a cooking cart with a fish-cake pot, griddle and gas burner, three plastic tables with red and blue stools,
  green soju bottles and glasses, small dishes, hanging bulbs, a gas canister and a street outside.
  Clips: 'illuminate' (bulbs on), 'steam' (steam rises from the pot), 'sway' (bulbs swing).
All names fictional (KURO).  run: python3 a_set_cvs_pocha.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from mathutils import Matrix
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_mart_pharmacy import gondola, stock, prod_mats
from a_set_platform_board import sign, glow

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def plastic_chair(name, parent, loc, rz, col):
    g = node(name, parent, loc, (0, 0, rz)); m = mat(f'CV_Plastic{col:06x}', col, 0, .35, coat=.4)
    rbox(f'{name}_seat', (.42, .42, .03), (0, 0, .44), m, g, .01)
    rbox(f'{name}_back', (.42, .03, .4), (0, .2, .68), m, g, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_leg{sx}{sy}', (sx * .18, sy * .18, .43), (sx * .2, sy * .2, 0), .014, m, g, 8)
    return g

def stool(name, parent, loc, col):
    g = node(name, parent, loc); m = mat(f'PO_Stool{col:06x}', col, 0, .35, coat=.4)
    lathe(f'{name}_body', [(0, .42), (.15, .42), (.155, .4), (.17, 0), (.15, 0), (.135, .38), (0, .38)], (0, 0, 0), m, g, 20)
    return g

def cvs(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.9
    rnd = random.Random(24)
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('CV_Floor', 0xffffff, 0, .25, tex='tile_white_col.jpg', ntex='tile_white_nrm.jpg', nstr=.4, coat=.4), rt), .9)
    uv_box(box('sidewalk', (12, 5, .1), (0, Y0 - 2.6, -.05), mat('CV_Sidewalk', 0xffffff, 0, .7, tex='concrete_col.jpg'), rt), 2.0)
    box('road', (30, 10, .02), (0, Y0 - 10, -.09), mat('CV_Road', 0x3a3a3c, 0, .6), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('CV_Ceil', 0xf4f4f2, 0, .9), rt)
    wm = mat('CV_Wall', 0xf2f2ee, 0, .7)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1))):
        wall(nm, a, b, rt, z1=H, m=wm, t=.12)
    # glass shop front with fascia
    gm = mat('CV_Glass', 0xe4eef2, 0, .02, transm=.95, alpha=.15)
    fr = mat('CV_Frame', 0x3a3e44, .5, .35)
    box('front_glass_l', (2.9, .03, 2.4), (-2.55, Y0, 1.2), gm, rt)
    box('front_glass_r', (2.6, .03, 2.4), (2.7, Y0, 1.2), gm, rt)
    for x in (-4, -1.1, 1.4, 4): box(f'front_mull{x}', (.06, .08, 2.4), (x, Y0, 1.2), fr, rt)
    box('front_head', (8.1, .1, .1), (0, Y0, 2.42), fr, rt)
    box('fascia', (8.4, .3, .5), (0, Y0 - .05, 2.7), mat('CV_Fascia', 0x1a5ab0, 0, .4), rt)
    box('fascia_stripe', (8.4, .31, .08), (0, Y0 - .05, 2.48), mat('CV_Stripe', 0xf0a020, 0, .4), rt)
    sign('cvs_name', ['KURO 24'], 2.6, .4, (-1.6, Y0 - .21, 2.72), (26, 90, 176), (255, 255, 255), rt, res=(900, 140), emit=2.0)
    sign('cvs_open', ['24시간 영업'], 1.0, .28, (2.6, Y0 - .21, 2.72), (26, 90, 176), (255, 230, 120), rt, res=(600, 170), emit=1.4)
    door = node('auto_door', rt, (.15, Y0 + .04, 0))
    dl = box('door_leaf', (1.24, .03, 2.38), (0, 0, 1.19), gm, door)
    box('door_bar', (1.24, .035, .05), (0, 0, 1.0), fr, door)
    plane_uv('door_sticker', .5, .12, (0, -.02, 1.45), mat('CV_DoorSticker', 0xffffff, 0, .5, tex=_tex('cv_sticker.jpg', (500, 120), lambda im, d: (d.rectangle([0, 0, 500, 120], fill=(26, 90, 176)), d.text((250, 60), '자동문 AUTO', font=ImageFont.truetype(FK, 56), fill=(255, 255, 255), anchor='mm')))), door)
    # gondolas
    for k, x in enumerate((-2.3, -.6, 1.1)):
        g = gondola(f'gond{k}', rt, (x, .4, 0), 2.6, 4, rnd, ['bag', 'box', 'cup', 'mix'], H=1.45, Dp=.75)
    # drink fridges along the back wall
    fz = node('fridges', rt, (-.4, Y1 - .4, 0))
    fb = mat('CV_FridgeBody', 0x2a2e34, .3, .4)
    box('fridge_back', (6.4, .05, 2.2), (0, .33, 1.1), fb, fz)
    box('fridge_top', (6.4, .7, .12), (0, 0, 2.14), fb, fz)
    box('fridge_bot', (6.4, .7, .14), (0, 0, .07), fb, fz)
    for sx in (-1, 1): box(f'fridge_end{sx}', (.05, .7, 2.2), (sx * 3.18, 0, 1.1), fb, fz)
    box('fridge_inner', (6.2, .02, 1.95), (0, .25, 1.1), glow('CV_FridgeLight', 0xf4f8ff, 2.8), fz)
    pm = MB()
    for k in range(7):
        x0 = -3.1 + k * .9
        for t in range(5): stock(pm, rnd, x0, x0 + .85, .05, .22 + t * .38, .45, rnd.choice(('bottle', 'can', 'bottle', 'can', 'box')), 1)
    pm.done('fridge_stock', prod_mats(), fz, uv=.2)
    for k in range(7):
        x0 = -3.1 + k * .9 + .425
        box(f'fridge_door{k}', (.86, .03, 1.95), (x0, -.37, 1.1), gm, fz)
        box(f'fridge_frame{k}', (.04, .05, 1.95), (x0 - .43, -.37, 1.1), fb, fz)
        box(f'fridge_handle{k}', (.02, .04, .6), (x0 + .34, -.41, 1.15), M_chrome(), fz)
    # counter at right with cigarette wall
    ct = node('counter', rt, (X1 - 1.1, -1.0, 0))
    rbox('ct_body', (.7, 2.4, 1.0), (0, 0, .5), mat('CV_Counter', 0xf2f2f0, 0, .4), ct, .01)
    box('ct_top', (.74, 2.44, .04), (0, 0, 1.02), mat('CV_CtTop', 0x3a3e44, 0, .3), ct)
    box('ct_band', (.01, 2.4, .12), (-.355, 0, .8), mat('CV_Band', 0x1a5ab0, 0, .4), ct)
    pos = node('pos', ct, (.05, .5, 1.04), (0, 0, PI / 2))
    rbox('pos_base', (.3, .22, .08), (0, 0, .04), M_blackmatte(), pos, .01)
    stick('pos_post', (0, .05, .08), (0, .05, .26), .015, M_blackmatte(), pos, 8)
    box('pos_frame', (.34, .03, .24), (0, .04, .38), M_blackgloss(), pos, rot=(.2, 0, 0))
    scr = []
    for v, (bg, txt) in enumerate((((240, 244, 250), '합계  4,500원'), ((220, 240, 225), '결제 완료'))):
        tx = _tex(f'cv_pos{v}.jpg', (480, 320), lambda im, d, bg=bg, txt=txt: (d.rectangle([0, 0, 480, 320], fill=bg), d.rectangle([0, 0, 480, 50], fill=(26, 90, 176)), d.text((20, 10), 'KURO 24 POS', font=ImageFont.truetype(FK, 28), fill=(255, 255, 255)), d.text((240, 190), txt, font=ImageFont.truetype(FK, 44), fill=(30, 30, 30), anchor='mm')))
        o = plane_uv(f'pos_scr{v}', .3, .2, (0, .02 - v * .001, .38), mat(f'CV_Pos{v}', 0xffffff, 0, .3, tex=tx, emit_tex=True, emit=0xffffff, emit_s=1.4), pos, rot=(.2, 0, 0))
        if v: o.scale = OFF
        scr.append(o)
    rbox('card_reader', (.08, .14, .04), (-.15, -.1, 1.06), M_blackmatte(), ct, .01)
    hb = node('hotbar', ct, (0, -.75, 1.04))
    rbox('hb_case', (.5, .5, .4), (0, 0, .2), M_satin(), hb, .01)
    box('hb_glass', (.02, .46, .34), (-.25, 0, .2), gm, hb)
    box('hb_glow', (.46, .46, .01), (0, 0, .38), glow('CV_HotGlow', 0xffb060, 5), hb)
    for q in range(4): sphere(f'bun{q}', .05, (-.08 + (q % 2) * .14, -.1 + (q // 2) * .18, .08), mat('CV_Bun', 0xf4ead8, 0, .7), hb, 12, 8, scale=(1, 1, .7))
    for q in range(3): stick(f'hotdog{q}', (.1, -.18 + q * .1, .26), (-.1, -.18 + q * .1, .26), .016, mat('CV_Sausage', 0xa84a2a, 0, .4, coat=.6), hb, 8)
    cig = node('cig_wall', rt, (X1 - .2, -1.0, 0))
    box('cig_cab', (.35, 2.4, 1.2), (0, 0, 1.7), mat('CV_CigCab', 0x24262a, .2, .4), cig)
    cm = MB()
    for row in range(6):
        for c in range(14): cm.box((.02, .14, .15), (-.18, -1.1 + c * .165, 1.2 + row * .18), (row * 3 + c) % 12)
    cm.done('cig_packs', prod_mats(), cig, uv=.1)
    box('cig_light', (.01, 2.3, 1.1), (-.17, 0, 1.7), glow('CV_CigLight', 0xfff4e4, .8), cig)
    # hot water station + eat-in bar
    hw = node('hotwater', rt, (X0 + .35, -1.6, 0), (0, 0, -PI / 2))
    rbox('hw_cab', (.9, .5, .9), (0, 0, .45), mat('CV_HwCab', 0xe8e8e8, 0, .4), hw, .01)
    rbox('hw_dispenser', (.3, .3, .45), (-.2, .05, 1.13), M_satin(), hw, .02)
    box('hw_sign', (.3, .01, .1), (-.2, -.1, 1.3), glow('CV_HwRed', 0xff3a2a, 2), hw)
    for q in range(3): lathe(f'ramen_cup{q}', [(0, 0), (.045, 0), (.06, .11), (0, .11)], (.12 + q * .12, 0, .9), mat('CV_Ramen', [0xd8342c, 0xf0a020, 0x20242c][q], 0, .4), hw, 16)
    bar = node('eatin', rt, (-2.3, Y0 + .3, 0))
    box('bar_top', (3.0, .4, .04), (0, 0, 1.05), mat('CV_BarTop', 0xffffff, 0, .4, tex='wood_oak_col.jpg'), bar)
    for s in (-1.4, 1.4): box(f'bar_leg{s}', (.04, .35, 1.03), (s, .05, .52), M_satin(), bar)
    for q in range(4):
        st = node(f'bar_stool{q}', bar, (-1.1 + q * .73, .45, 0))
        cyl(f'bs{q}_seat', .17, .05, (0, 0, .72), mat('CV_StoolSeat', 0x1a5ab0, 0, .4), st, 20); cyl(f'bs{q}_post', .02, .7, (0, 0, .02), M_satin(), st, 8); cyl(f'bs{q}_foot', .18, .02, (0, 0, 0), M_satin(), st, 20)
    lathe('eatin_ramen', [(0, 0), (.045, 0), (.06, .11), (0, .11)], (-.4, 0, 1.07), mat('CV_Ramen0', 0xd8342c, 0, .4), bar, 16)
    lathe('eatin_banana_milk', [(0, 0), (.035, 0), (.04, .07), (.03, .1), (.012, .12), (0, .12)], (-.2, 0, 1.07), mat('CV_BMilk', 0xf4d23a, 0, .3, coat=.6), bar, 16)
    # outside table + parasol
    ot = node('outside_set', rt, (2.4, Y0 - 1.6, 0))
    rbox('ot_table', (.8, .8, .03), (0, 0, .7), mat('CV_OtTable', 0x2aa858, 0, .35, coat=.3), ot, .02)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'ot_leg{sx}{sy}', (sx * .33, sy * .33, .69), (sx * .36, sy * .36, 0), .016, mat('CV_OtTable', 0x2aa858, 0, .35), ot, 8)
    stick('parasol_pole', (0, 0, 0), (0, 0, 2.3), .02, M_satin(), ot, 10)
    lathe('parasol', [(0, 2.35), (1.1, 2.0), (1.1, 1.98), (0, 2.32)], (0, 0, 0), mat('CV_Parasol', 0x1a5ab0, 0, .6, double=True), ot, 8)
    for k, (x, y, r) in enumerate(((-.6, 0, -PI / 2), (.6, 0, PI / 2), (0, .65, PI))): plastic_chair(f'ot_chair{k}', ot, (x, y, 0), r, 0x2aa858)
    plant('plant0', rt, (X0 + .35, Y1 - 1.2, 0), 1.0)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(3): box(f'panel{i}{j}', (1.2, .3, .03), (-2.6 + i * 2.6, -1.8 + j * 1.9, H - .02), glow('CV_Panel', 0xf8faff, 7), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(door, 'door', 'location', [(0, (.15, Y0 + .04, 0)), (.6, (.15, Y0 + .04, 0)), (1.4, (1.3, Y0 + .08, 0)), (3.0, (1.3, Y0 + .08, 0)), (3.8, (.15, Y0 + .04, 0)), (4.0, (.15, Y0 + .04, 0))])
    clip(scr[0], 'pos', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.51, OFF), (4.0, OFF)])
    clip(scr[1], 'pos', 'scale', [(0, OFF), (1.5, OFF), (1.51, (1, 1, 1)), (4.0, (1, 1, 1))])
    return rt

def menu_tex(im, d):
    W, H_ = im.size
    d.rectangle([0, 0, W, H_], fill=(250, 244, 226))
    f1 = ImageFont.truetype(FK, 70); f2 = ImageFont.truetype(FK, 46)
    d.text((W / 2, 60), '포장마차', font=f1, fill=(200, 30, 30), anchor='mm')
    items = [('닭발', '18,000'), ('오뎅탕', '15,000'), ('계란말이', '12,000'), ('똥집볶음', '15,000'), ('소주', '5,000'), ('맥주', '5,000')]
    for i, (a, b) in enumerate(items):
        y = 150 + i * 62
        d.text((60, y), a, font=f2, fill=(30, 30, 30)); d.text((W - 60, y), b, font=f2, fill=(30, 30, 30), anchor='ra')

def pocha(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2, 2, 2.4
    uv_box(box('street', (20, 14, .04), (0, 0, -.02), mat('PO_Asphalt', 0xffffff, 0, .55, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.6), rt), 4.0)
    tm = mat('PO_Tent', 0xf07a1a, 0, .55, transm=.35, alpha=.88, double=True)
    tw = mat('PO_TentWin', 0xf8d8b0, 0, .1, transm=.8, alpha=.35, double=True)
    fr = mat('PO_TentFrame', 0x8a8e92, .7, .4)
    # frame
    for x in (X0, 0, X1):
        for y in (Y0, Y1): stick(f'post{x}{y}', (x, y, 0), (x, y, H), .02, fr, rt, 8)
    for y in (Y0, Y1): stick(f'eave{y}', (X0, y, H), (X1, y, H), .018, fr, rt, 8)
    for x in (X0, 0, X1): stick(f'rafter{x}', (x, Y0, H), (x, 0, H + .6), .018, fr, rt, 8); stick(f'rafterb{x}', (x, Y1, H), (x, 0, H + .6), .018, fr, rt, 8)
    # roof: two sloped planes
    L = math.hypot(2, .6)
    for s in (-1, 1):
        r = plane_uv(f'roof{s}', 6.2, L, (0, s * 1.0, H + .3), tm, rt, rot=(PI / 2 - s * math.atan2(.6, 2) * (-1), 0, 0))
        r.rotation_euler = (s * math.atan2(2, .6), 0, 0)
    # walls: back solid tent, sides with window strip, front open-ish with one rolled panel
    plane_uv('wall_back', 6, H, (0, Y1, H / 2), tm, rt)
    for s, x in ((-1, X0), (1, X1)):
        plane_uv(f'wall_side{s}_lo', 4, .9, (x, 0, .45), tm, rt, rot=(0, 0, -s * PI / 2))
        plane_uv(f'wall_side{s}_win', 4, 1.1, (x, 0, 1.45), tw, rt, rot=(0, 0, -s * PI / 2))
        plane_uv(f'wall_side{s}_hi', 4, .4, (x, 0, 2.2), tm, rt, rot=(0, 0, -s * PI / 2))
    plane_uv('wall_front_l', 2.2, H, (-1.9, Y0, H / 2), tm, rt, rot=(0, 0, PI))
    plane_uv('wall_front_win', 2.2, 1.1, (1.9, Y0, 1.45), tw, rt, rot=(0, 0, PI))
    plane_uv('wall_front_lo', 2.2, .9, (1.9, Y0, .45), tm, rt, rot=(0, 0, PI))
    cyl('rolled_flap', .08, 1.6, (-.0, Y0, 2.3), tm, rt, 16, rot=(0, PI / 2, 0)) if False else stick('rolled_flap', (-.8, Y0 - .02, 2.28), (.8, Y0 - .02, 2.28), .07, tm, rt, 16)
    tx = _tex('po_menu_set.jpg', (600, 560), menu_tex)
    plane_uv('menu_board', 1.1, 1.0, (-1.2, Y1 - .02, 1.5), mat('PO_Menu', 0xffffff, 0, .6, tex=tx), rt)
    plane_uv('menu_board_out', 1.4, .5, (-1.9, Y0 - .02, 1.9), mat('PO_MenuOut', 0xffffff, 0, .6, tex=_tex('po_out.jpg', (700, 250), lambda im, d: (d.rectangle([0, 0, 700, 250], fill=(240, 122, 26)), d.text((350, 125), '닭발 · 오뎅 · 소주', font=ImageFont.truetype(FK, 80), fill=(255, 255, 255), anchor='mm')))), rt)
    # cooking cart along back right
    cc = node('cart', rt, (1.6, Y1 - .5, 0))
    rbox('cart_body', (2.2, .7, .85), (0, 0, .43), M_satin(), cc, .01)
    box('cart_top', (2.25, .75, .03), (0, 0, .87), M_chrome(), cc)
    pot = node('odeng_pot', cc, (-.5, 0, .88))
    box('pot_body', (.7, .45, .18), (0, 0, .09), M_satin(), pot)
    box('pot_broth', (.66, .41, .01), (0, 0, .16), mat('PO_Broth', 0xc8a060, 0, .1, coat=1), pot)
    for q in range(10): stick(f'skewer{q}', (-.28 + (q % 5) * .14, -.1 + (q // 5) * .2, .12), (-.28 + (q % 5) * .14, -.1 + (q // 5) * .2 + .05, .42), .004, mat('PO_Skewer', 0xd8c090, 0, .6), pot, 4); rbox(f'odeng{q}', (.07, .015, .12), (-.28 + (q % 5) * .14, -.1 + (q // 5) * .2 + .02, .2), mat('PO_Odeng', 0xd8a868, 0, .6), pot, .005)
    box('griddle', (.7, .45, .03), (.4, 0, .9), M_blackmatte(), cc)
    for q in range(5): rbox(f'egg_roll{q}', (.18, .06, .05), (.25 + (q % 3) * .13, -.12 + (q // 3) * .14, .935), mat('PO_EggRoll', 0xf0c030, 0, .5), cc, .02)
    cyl('burner', .12, .06, (.9, 0, .88), M_blackmatte(), cc, 18)
    cyl('gas_can', .12, .45, (1.25, .1, 0), mat('PO_GasCan', 0xd8342c, .3, .4), cc, 16)
    steam = node('steam', pot, (0, 0, .2))
    sm = mat('PO_Steam', 0xffffff, 0, .9, transm=.2, alpha=.18, double=True)
    for q in range(6): o = plane_uv(f'steam{q}', .25, .4, (-.2 + q * .08, (q % 2) * .1, .25 + (q % 3) * .1), sm, steam, rot=(0, 0, q * .5))
    steam.scale = OFF
    # tables
    for k, (x, y) in enumerate(((-1.8, -.6), (-.2, -.6), (-1.8, .9))):
        g = node(f'table{k}', rt, (x, y, 0))
        rbox(f't{k}_top', (.9, .6, .03), (0, 0, .7), mat('PO_Table', 0xd82a2a, 0, .35, coat=.4), g, .01)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f't{k}_leg{sx}{sy}', (sx * .38, sy * .24, .69), (sx * .4, sy * .26, 0), .014, M_satin(), g, 8)
        for q, (sx, sy) in enumerate(((-.3, -.55), (.3, -.55), (-.3, .55), (.3, .55))): stool(f't{k}_stool{q}', g, (sx, sy, 0), (0xd82a2a, 0x2a6ad8)[(q + k) % 2])
        gb = mat('PO_Soju', 0x2a9a4a, 0, .05, transm=.7, alpha=.75, coat=1)
        for q in range(2): lathe(f't{k}_soju{q}', [(0, 0), (.033, 0), (.035, .13), (.012, .2), (.012, .23), (0, .23)], (-.12 + q * .07, .12, .715), gb, g, 16)
        for q in range(3): lathe(f't{k}_shot{q}', [(0, 0), (.018, 0), (.024, .055), (.02, .055), (.015, .005), (0, .005)], (.05 + q * .08, -.1, .715), mat('PO_ShotGlass', 0xeef4f4, 0, .02, transm=.95, alpha=.3), g, 14)
        lathe(f't{k}_dish', [(0, 0), (.08, 0), (.12, .03), (.11, .03), (0, .008)], (-.18, -.08, .715), mat('PO_Dish', 0xf4f2ec, 0, .2, coat=.8), g, 20)
        sphere(f't{k}_food', .07, (-.18, -.08, .73), mat('PO_Dakbal', 0xb02a18, 0, .3, coat=.8), g, 12, 8, scale=(1.1, 1, .35))
    # hanging bulbs
    bulbs = node('bulbs', rt)
    lam = []
    for k, (x, y) in enumerate(((-1.8, -.6), (-.2, -.6), (-1.8, .9), (1.5, 1.2))):
        sw = node(f'bulb{k}', bulbs, (x, y, H + .25))
        stick(f'bulb{k}_cord', (0, 0, 0), (0, 0, -.55), .003, M_blackmatte(), sw, 4)
        g = sphere(f'bulb{k}_glass', .045, (0, 0, -.6), glow('PO_Bulb', 0xffc070, 30), sw, 14, 10); g.scale = OFF; lam.append(g)
        clip(sw, 'sway', 'rotation_euler', [(0, (0, 0, 0)), (1, (.06, .04, 0)), (2, (0, 0, 0)), (3, (-.06, -.04, 0)), (4, (0, 0, 0))])
    # outside: street light pole + parked scooter-ish box
    stick('street_pole', (4.5, -3.0, 0), (4.5, -3.0, 5), .06, M_satin(), rt, 12)
    box('street_lamp', (.5, .2, .1), (4.3, -3.0, 5), glow('PO_StreetLamp', 0xffd8a0, 10), rt)
    D_ = 4.0
    for g in lam: clip(g, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(steam, 'steam', 'scale', [(0, (1, .1, .1)), (2, (1, 1, 1.2)), (4, (1, .1, .1))])
    return rt

for f in (cvs, pocha): f.keep_origin = True
ASSETS = {'ka_set_cvs': cvs, 'ka_set_pocha': pocha}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
