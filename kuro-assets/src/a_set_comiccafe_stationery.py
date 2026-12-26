"""Sets: a comic-book cafe and a neighbourhood stationery shop.
ka_set_comic_cafe: KURO 만화카페 (9 x 7 m): wall-to-wall comic shelves, a two-storey block of wooden reading pods with
  round openings, curtains, cushions and reading lamps, low tables with floor cushions and bean bags, a counter with
  a hot-water dispenser and cup ramyeon, a snack shelf, a price board and a slipper rack.
  Clips: 'illuminate', 'curtain' (a pod curtain slides shut), 'book' (a volume slides off the shelf), 'steam' (cup
  ramyeon steams).
ka_set_stationery: KURO 문구 corner stationery shop (6 x 5 m): notebook and pen shelves, a pegboard of hanging toys and
  stickers, crayons and slime, a counter with an old till and candy jars, a rack of cheap snacks, and two capsule
  machines by the glass door.  Clips: 'illuminate', 'gacha' (the knob turns, a capsule drops into the tray),
  'door' (door opens, the bell swings).
All names fictional (KURO).  run: python3 a_set_comiccafe_stationery.py [name ...]"""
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

def spines_fn(seed, rows=5):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(seed); d.rectangle([0, 0, W, H_], fill=(120, 90, 60))
        rh = H_ // rows; f = ImageFont.truetype(FK, 14)
        for row in range(rows):
            y0 = row * rh + 8; y1 = (row + 1) * rh - 10; x = 4
            while x < W - 4:
                w = r.randint(14, 22); c = r.choice(((200, 40, 40), (40, 80, 160), (240, 200, 40), (30, 30, 30), (240, 240, 236), (60, 140, 80), (220, 110, 40), (120, 60, 140)))
                run = r.randint(4, 14)
                for k in range(run):
                    if x + w > W - 4: break
                    top = y0 + r.randint(0, 10)
                    d.rectangle([x, top, x + w - 1, y1], fill=c); d.rectangle([x, top, x + w - 1, top + 3], fill=tuple(max(0, v - 50) for v in c))
                    d.text((x + w / 2, y1 - 14), str(k + 1), font=f, fill=(255, 255, 255) if sum(c) < 400 else (20, 20, 20), anchor='mm')
                    x += w
                x += r.randint(0, 6)
            d.rectangle([0, y1, W, y1 + 10], fill=(150, 116, 80))
    return fn

def shelf_wall(name, rt, loc, rz, w, h, seed):
    g = node(name, rt, loc, (0, 0, rz))
    box(f'{name}_carcass', (w, .32, h), (0, .16, h / 2), mat('CC_Shelf', 0xffffff, 0, .6, tex='wood_oak_col.jpg'), g)
    plane_uv(f'{name}_spines', w - .06, h - .06, (0, -.005, h / 2), mat(f'CC_Spines{seed}', 0xffffff, 0, .7, tex=_tex(f'cc_spines{seed}.jpg', (1024, 1024), spines_fn(seed, max(3, int(h / .4))))), g, uv=(0, 0, max(1, round(w / 1.0)), 1))
    return g

def comic_cafe(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 2.7
    uv_box(box('floor', (9, 7, .04), (0, 0, -.02), mat('CC_Floor', 0xffffff, 0, .55, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4), rt), 1.4)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('CC_Ceil', 0x2a2420, 0, .9), rt)
    wm = mat('CC_Wall', 0xece2d0, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 1.6, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    # shelves
    shelf_wall('sh_back', rt, (-1.2, Y1 - .38, 0), 0, 6.4, 2.4, 1)
    shelf_wall('sh_left', rt, (X0 + .38, -.2, 0), PI / 2, 5.2, 2.4, 2)
    shelf_wall('sh_island', rt, (-1.6, .6, 0), 0, 3.0, 1.4, 3)
    shelf_wall('sh_island_b', rt, (-1.6, .6, 0), PI, 3.0, 1.4, 4)
    sign('cc_genre', ['순정 · 액션 · 무협 · 스포츠 · 신간'], 3.0, .22, (-1.2, Y1 - .4, 2.52), (40, 30, 24), (240, 210, 150), rt, res=(1200, 90), emit=.3)
    # sliding volume on the island shelf
    bk = node('book_out', rt, (-2.2, .6 - .02, .9))
    rbox('book_vol', (.13, .19, .02), (0, 0, 0), mat('CC_Vol', 0xc82a2a, 0, .5), bk, .004, rot=(PI / 2, 0, PI / 2))
    # two-storey reading pods on the right
    pm = mat('CC_Pod', 0xffffff, 0, .6, tex='wood_pine_col.jpg')
    pods = node('pods', rt, (X1 - .9, .3, 0))
    for lvl in range(2):
        z0 = lvl * 1.15
        uv_box(box(f'pod_floor{lvl}', (1.6, 4.2, .06), (0, 0, z0 + .03), pm, pods), 1.0)
        for q in range(4): box(f'pod_div{lvl}{q}', (1.6, .05, 1.1), (0, -2.1 + q * 1.4, z0 + .6), pm, pods)
        for q in range(3):
            y = -1.4 + q * 1.4
            # front panel with a round opening, made from a frame of boxes around the hole
            box(f'pod_fr{lvl}{q}_l', (.04, .3, 1.1), (-.8, y - .55, z0 + .6), pm, pods); box(f'pod_fr{lvl}{q}_r', (.04, .3, 1.1), (-.8, y + .55, z0 + .6), pm, pods)
            box(f'pod_fr{lvl}{q}_t', (.04, .8, .2), (-.8, y, z0 + 1.05), pm, pods); box(f'pod_fr{lvl}{q}_b', (.04, .8, .15), (-.8, y, z0 + .13), pm, pods)
            torus(f'pod_ring{lvl}{q}', .4, .03, (-.8, y, z0 + .6), pm, pods, 32, 8, rot=(0, PI / 2, 0))
            rbox(f'pod_mat{lvl}{q}', (1.4, 1.25, .08), (.05, y, z0 + .1), mat(f'CC_Mat{q}', (0x3a6ab0, 0xd8a040, 0x5a9a5a)[q], 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.5), pods, .03)
            rbox(f'pod_pillow{lvl}{q}', (.35, .5, .14), (.55, y, z0 + .2), mat('CC_Pillow', 0xf4f0e8, 0, .85), pods, .05)
            box(f'pod_lamp{lvl}{q}', (.08, .08, .08), (.6, y + .5, z0 + 1.0), mat('CC_LampB', 0x2a2a2a, .3, .5), pods)
        box(f'pod_roof{lvl}', (1.6, 4.2, .06), (0, 0, z0 + 1.15), pm, pods)
    lad = node('ladder', pods, (-.95, 2.3, 0))
    for sx in (-1, 1): stick(f'lad_rail{sx}', (0, sx * .2, 0), (0, sx * .2, 1.25), .02, pm, lad, 6)
    for q in range(4): stick(f'lad_rung{q}', (0, -.2, .25 + q * .28), (0, .2, .25 + q * .28), .015, pm, lad, 6)
    cur = node('pod_curtain', pods, (-.82, -1.4, 1.15 + .6))
    box('curtain_p', (.01, .85, .95), (0, 0, 0), mat('CC_Curtain', 0x7a2a3a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), cur)
    stick('curtain_rod', (-.83, -1.9, 1.15 + 1.1), (-.83, -.9, 1.15 + 1.1), .008, M_satin(), pods, 6)
    # floor seating
    rr = random.Random(6)
    for k, (x, y) in enumerate(((.6, -1.6), (1.4, -.2), (.4, 1.6))):
        rbox(f'lowtable{k}', (.8, .6, .04), (x, y, .36), mat('CC_Table', 0x8a6a40, 0, .5, tex='wood_pine_col.jpg'), rt, .01)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'lt{k}_leg{sx}{sy}', (x + sx * .34, y + sy * .24, 0), (x + sx * .34, y + sy * .24, .34), .015, M_walnut(), rt, 6)
        for q, (dx, dy) in enumerate(((-.7, 0), (.7, 0))):
            rbox(f'zabuton{k}{q}', (.5, .5, .08), (x + dx, y + dy, .04), mat(f'CC_Zab{q}', (0xc84a3a, 0x3a5a9a)[q], 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.6), rt, .03)
        for q in range(3): rbox(f'lt{k}_book{q}', (.13, .19, .02), (x - .2 + q * .05, y + rr.uniform(-.1, .1), .39 + q * .021), mat(f'CC_Book{q}', (0x2a5aa0, 0xf0d040, 0xc82a2a)[q], 0, .5), rt, .004, rot=(0, 0, rr.uniform(-.4, .4)))
    for k, (x, y, c) in enumerate(((2.0, 2.3, 0xe8a040), (2.2, -1.9, 0x4a8ad8), (-.6, -2.6, 0x8ac060))):
        sphere(f'beanbag{k}', .45, (x, y, .3), mat(f'CC_Bean{k}', c, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.7), rt, 18, 12, scale=(1, 1, .7))
    # counter
    box('counter', (2.0, .6, 1.0), (2.8, -3.0, .5), mat('CC_Counter', 0x6a4a30, 0, .5, tex='wood_walnut_col.jpg'), rt)
    box('counter_top', (2.1, .7, .04), (2.8, -3.0, 1.02), mat('CC_Top', 0xf0ece4, 0, .3, coat=.4), rt)
    box('dispenser', (.3, .3, .45), (3.5, -3.0, 1.265), mat('CC_Disp', 0xf4f4f0, .1, .3, coat=.5), rt)
    box('disp_light', (.04, .01, .02), (3.45, -3.155, 1.4), glow('CC_Red', 0xff4030, 8), rt)
    cups = []
    for q in range(5): cups.append(cyl(f'cupramen{q}', .05, .1, (2.2 + q * .12, -3.0, 1.04), mat(f'CC_Cup{q % 2}', (0xd83020, 0xf0f0f0)[q % 2], 0, .4), rt, 14))
    for q in range(3):
        box(f'snack_shelf{q}', (1.2, .3, .02), (X1 - .2 - .6, Y0 + .2, .5 + q * .45), M_walnut(), rt)
        for p in range(5): rbox(f'snack{q}{p}', (.18, .08, .26), (X1 - 1.3 + p * .22, Y0 + .2, .64 + q * .45), mat(f'CC_Snack{(q + p) % 4}', (0xe84a2a, 0xf0c020, 0x2a7ad8, 0x40a050)[(q + p) % 4], 0, .4, coat=.4), rt, .02)
    sign('cc_price', ['KURO 만화카페', '1시간 3,000 · 3시간 8,000 · 종일 15,000', '라면 · 음료 주문은 카운터에서'], 2.4, .8, (2.4, Y0 + .07, 1.85), (36, 30, 26), (250, 220, 150), rt, rot=(0, 0, PI), res=(1200, 400), fs=48, emit=.5)
    for q in range(10): rbox(f'slipper{q}', (.1, .26, .04), (-3.8 + (q % 5) * .14, Y0 + .3 + (q // 5) * .35, .02), mat(f'CC_Slip{q % 2}', (0x2a6ad0, 0xf0f0f0)[q % 2], 0, .5), rt, .02)
    stm = node('steam', rt, (2.44, -3.0, 1.15)); puffs = []
    for q in range(8):
        p_ = node(f'steam{q}', stm, (rr.uniform(-.05, .05), rr.uniform(-.05, .05), 0)); sphere(f'steam{q}_s', .03, (0, 0, 0), mat('CC_Steam', 0xf4f8fa, 0, 1, alpha=.15), p_, 8, 6); puffs.append(p_)
    lights = node('lights', rt)
    for x in (-2.4, 0, 2.4):
        for y in (-1.6, 1.4):
            cyl(f'pend{x}{y}', .22, .14, (x, y, H - .6), mat('CC_Shade', 0x1a1a1a, .3, .5), rt, 20)
            stick(f'pend{x}{y}_c', (x, y, H - .46), (x, y, H), .004, M_blackmatte(), rt, 4)
            cyl(f'pend{x}{y}_b', .18, .02, (x, y, H - .61), glow('CC_Warm', 0xffd8a0, 14), lights, 18)
    for lvl in range(2):
        for q in range(3): sphere(f'pod_bulb{lvl}{q}', .035, (X1 - .9 + .6, .3 - 1.4 + q * 1.4 + .5, lvl * 1.15 + .95), glow('CC_PodLamp', 0xffe0a0, 20), lights, 10, 8)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    cur.scale = (1, .15, 1); cur.location.y = -1.4 - .38
    clip(cur, 'curtain', 'scale', [(0, (1, .15, 1)), (.6, (1, .15, 1)), (1.8, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(cur, 'curtain', 'location', [(0, (-.82, -1.78, 1.75)), (.6, (-.82, -1.78, 1.75)), (1.8, (-.82, -1.4, 1.75)), (D_, (-.82, -1.4, 1.75))])
    clip(bk, 'book', 'location', [(0, (-2.2, .58, .9)), (.6, (-2.2, .58, .9)), (1.4, (-2.2, .3, .9)), (2.0, (-2.2, .1, 1.1)), (D_, (-2.2, .1, 1.1))])
    clip(bk, 'book', 'rotation_euler', [(0, (0, 0, 0)), (1.4, (0, 0, 0)), (2.0, (-.4, 0, .3)), (D_, (-.4, 0, .3))])
    for p_ in puffs:
        t0 = rr.uniform(0, 2.0)
        clip(p_, 'steam', 'scale', [(0, OFF), (t0, OFF), (t0 + .1, (1, 1, 1)), (t0 + 1.6, (2.5, 2.5, 3)), (t0 + 1.7, OFF), (D_, OFF2)])
        clip(p_, 'steam', 'location', [(0, tuple(p_.location)), (t0, tuple(p_.location)), (t0 + 1.7, (p_.location.x + .05, p_.location.y, .45)), (D_, (p_.location.x + .05, p_.location.y, .45))])
        p_.scale = OFF
    return rt

def pegboard_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(214, 190, 150))
    for x in range(10, W, 24):
        for y in range(10, H_, 24): d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(150, 126, 90))

def stationery(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.6
    uv_box(box('floor', (6, 5, .04), (0, 0, -.02), mat('ST_Floor', 0xffffff, 0, .4, tex=_tex('st_floor.jpg', (512, 512), tile_tex((206, 200, 186), (176, 168, 152), 6)), coat=.3), rt), 1.0)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('ST_Ceil', 0xf0f0ec, 0, .9), rt)
    wm = mat('ST_Wall', 0xf4f0e0, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.4, 3.4, .7, 2.2), (3.9, 4.9, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('front_glass', (3.0, .02, 1.5), (-1.1, Y0, 1.45), mat('ST_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    sign('st_sign', ['KURO 문구', '학용품 · 완구 · 팬시'], 3.6, .4, (-.6, Y0 - .07, 2.4), (220, 50, 40), (255, 240, 120), rt, res=(1300, 150), emit=.6)
    # pegboard with hanging toy packs on the back wall
    plane_uv('pegboard', 4.0, 1.6, (-.6, Y1 - .065, 1.5), mat('ST_Peg', 0xffffff, 0, .7, tex=_tex('st_peg.jpg', (800, 320), pegboard_fn)), rt)
    rr = random.Random(12)
    for i in range(6):
        for j in range(3):
            x = -2.3 + i * .65; z = 2.05 - j * .5
            stick(f'peg{i}{j}', (x, Y1 - .07, z + .12), (x, Y1 - .22, z + .14), .004, M_satin(), rt, 4)
            for q in range(2):
                c = rr.choice((0xe8402a, 0x2a8ad8, 0xf0c020, 0x40b060, 0xd060c0, 0xf08030))
                rbox(f'pack{i}{j}{q}', (.22, .03, .32), (x, Y1 - .13 - q * .04, z - .05), mat(f'ST_Pack{c:06x}', c, 0, .35, coat=.6), rt, .01)
    # left wall shelves: notebooks, crayons, slime
    for q in range(4): box(f'shelf{q}', (.4, 3.6, .02), (X0 + .26, .2, .3 + q * .45), M_walnut(), rt)
    box('shelf_side', (.4, .02, 1.7), (X0 + .26, -1.6, .85), M_walnut(), rt); box('shelf_side2', (.4, .02, 1.7), (X0 + .26, 2.0, .85), M_walnut(), rt)
    for q in range(4):
        for p in range(10):
            c = rr.choice((0xf4ecd8, 0x8ac0e8, 0xf0a0b0, 0xa8d890, 0xf0d860, 0x404858))
            n_ = rr.randint(2, 5)
            for s in range(n_): rbox(f'nb{q}{p}{s}', (.2, .28, .012), (X0 + .26, -1.45 + p * .34, .32 + q * .45 + s * .013), mat(f'ST_NB{c:06x}', c, 0, .6), rt, .002)
    for p in range(6):
        cyl(f'pencup{p}', .04, .1, (-1.7 + p * .2, -1.25, .99), mat(f'ST_Cup{p % 3}', (0x3a3a3a, 0xd83a3a, 0x3a6ad8)[p % 3], 0, .4), rt, 12)
        for s in range(5): stick(f'pen{p}{s}', (-1.7 + p * .2 + rr.uniform(-.02, .02), -1.25 + rr.uniform(-.02, .02), 1.0), (-1.7 + p * .2 + rr.uniform(-.04, .04), -1.25 + rr.uniform(-.04, .04), 1.17), .005, mat(f'ST_Pen{s}', (0x1a1a1a, 0x2a4ad8, 0xd82a2a, 0x2aa04a, 0xf0c020)[s], 0, .4), rt, 5)
    # centre display table: crayons, slime, ball net
    box('display', (1.6, .8, .85), (.2, .4, .425), mat('ST_Display', 0xf0e8d8, 0, .6), rt)
    for q in range(8): rbox(f'crayon_box{q}', (.25, .15, .03), (-.4 + (q % 4) * .32, .2 + (q // 4) * .4, .865), mat(f'ST_Cray{q % 4}', (0xf0c020, 0x2a8ad8, 0xe8402a, 0x40b060)[q % 4], 0, .4, coat=.3), rt, .01)
    for q in range(6): cyl(f'slime{q}', .05, .07, (.7 + (q % 2) * .12, .2 + (q // 2) * .2, .85), mat(f'ST_Slime{q % 3}', (0x80e0f0, 0xf080d0, 0xb0f060)[q % 3], 0, .1, coat=1, transm=.4, alpha=.8), rt, 14)
    for q in range(5): sphere(f'ball{q}', .1, (-.4 + q * .22, .6, .95), mat(f'ST_Ball{q}', (0xe8402a, 0xf0c020, 0x2a8ad8, 0x40b060, 0xd060c0)[q], 0, .3, coat=.6), rt, 16, 10)
    # counter with old till and candy jars
    box('counter', (2.2, .6, .95), (-1.0, -1.05, .475), mat('ST_Counter', 0xd8c8a8, 0, .5), rt)
    box('counter_top', (2.3, .7, .04), (-1.0, -1.05, .97), mat('ST_Glass2', 0xeef4f8, 0, .05, transm=.8, alpha=.5), rt)
    till = node('till', rt, (-.4, -1.05, .99))
    rbox('till_body', (.4, .35, .2), (0, 0, .1), mat('ST_Till', 0x8a8a80, .3, .5), till, .03)
    rbox('till_keys', (.3, .15, .05), (0, -.1, .22), mat('ST_Keys', 0x2a2a2a, .2, .5), till, .01, rot=(-.4, 0, 0))
    box('till_disp', (.2, .02, .08), (0, .08, .3), glow('ST_Disp', 0x40ff80, 4), till)
    for q in range(3):
        x = -1.8 + q * .35
        cyl(f'jar{q}', .12, .25, (x, -.9, .99), mat('ST_Jar', 0xeef4f8, 0, .05, transm=.7, alpha=.35), rt, 18)
        cyl(f'jar{q}_lid', .125, .04, (x, -.9, 1.24), mat(f'ST_Lid{q}', (0xd82a2a, 0xf0c020, 0x2a7ad8)[q], 0, .4), rt, 18)
        for s in range(10): sphere(f'candy{q}{s}', .025, (x + rr.uniform(-.07, .07), -.9 + rr.uniform(-.07, .07), 1.02 + rr.uniform(0, .14)), mat(f'ST_Candy{s % 4}', (0xff4a6a, 0xffd040, 0x60c0ff, 0x80e070)[s % 4], 0, .2, coat=.8), rt, 8, 6)
    # snack rack by the right wall
    for q in range(4):
        box(f'sn_rack{q}', (.35, 1.4, .02), (X1 - .25, 1.0, .35 + q * .38), M_satin(), rt)
        for p in range(6):
            c = rr.choice((0xe8402a, 0xf0c020, 0x2a8ad8, 0x40b060, 0xf08030))
            rbox(f'snk{q}{p}', (.12, .18, .22), (X1 - .25, .45 + p * .22, .47 + q * .38), mat(f'ST_Snk{c:06x}', c, 0, .3, coat=.5), rt, .015)
    sign('st_snack', ['추억의 간식 100 · 200 · 500'], 1.4, .22, (X1 - .07, 1.0, 1.95), (250, 240, 200), (200, 40, 30), rt, rot=(0, 0, -PI / 2), res=(700, 110), emit=0)
    # capsule machines by the door (inside)
    gm = []
    for k, x in enumerate((2.25, 2.72)):
        g = node(f'gacha{k}', rt, (x, Y0 + .35, 0), (0, 0, PI))
        box(f'g{k}_base', (.45, .4, .7), (0, 0, .35), mat(f'ST_Gacha{k}', (0xd82a2a, 0x2a6ad8)[k], 0, .35, coat=.5), g)
        box(f'g{k}_dome', (.42, .38, .45), (0, 0, .95), mat('ST_Dome', 0xeef4f8, 0, .03, transm=.8, alpha=.3), g)
        for s in range(14): sphere(f'g{k}_cap{s}', .045, (rr.uniform(-.15, .15), rr.uniform(-.14, .14), .76 + rr.uniform(0, .3)), mat(f'ST_Cap{s % 4}', (0xff4a6a, 0xffd040, 0x60c0ff, 0x80e070)[s % 4], 0, .25, coat=.6), g, 10, 8)
        box(f'g{k}_top', (.45, .4, .05), (0, 0, 1.2), mat(f'ST_Gacha{k}', (0xd82a2a, 0x2a6ad8)[k], 0, .35, coat=.5), g)
        kb = node(f'g{k}_knob', g, (0, -.21, .5))
        cyl(f'g{k}_knob_d', .07, .03, (0, 0, 0), M_chrome(), kb, 16, rot=(PI / 2, 0, 0))
        box(f'g{k}_knob_bar', (.12, .045, .025), (0, -.035, 0), M_chrome(), kb)
        box(f'g{k}_tray', (.16, .06, .08), (0, -.22, .2), M_blackmatte(), g)
        sign(f'g{k}_label', [('KURO 뽑기 500', 'KURO 캡슐 1000')[k]], .4, .1, (0, -.205, .62), (255, 255, 255), (30, 30, 30), g, res=(400, 100), emit=0)
        gm.append((g, kb))
    cap = node('capsule_out', gm[0][0], (0, 0, .76))
    sphere('capsule_out_s', .045, (0, 0, 0), mat('ST_Cap0', 0xff4a6a, 0, .25, coat=.6), cap, 10, 8)
    dr = node('door', rt, (X0 + 3.9, Y0, 0))
    box('door_glass', (.98, .02, 2.15), (.49, 0, 1.075), mat('ST_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), dr)
    box('door_frame', (1.0, .04, .06), (.5, 0, 2.17), M_satin(), dr)
    stick('door_handle', (.85, .05, .8), (.85, .05, 1.2), .012, M_chrome(), dr, 6)
    bell = node('door_bell', rt, (X0 + 4.6, Y0 + .1, 2.15))
    stick('bell_cord', (0, 0, 0), (0, 0, -.1), .003, M_satin(), bell, 4)
    lathe('bell_cup', [(0, 0), (.04, -.005), (.035, .04), (0, .045)], (0, 0, -.16), mat('ST_Bell', 0xd8b048, .9, .25), bell, 16)
    lights = node('lights', rt)
    for x in (-1.6, 1.0):
        for y in (-1.0, 1.2): box(f'cl{x}{y}', (1.2, .2, .03), (x, y, H - .03), glow('ST_Tube', 0xf8fcff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    kb = gm[0][1]
    clip(kb, 'gacha', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.4, (0, 2 * PI, 0)), (D_, (0, 2 * PI, 0))])
    clip(cap, 'gacha', 'location', [(0, (0, 0, .76)), (1.4, (0, 0, .76)), (1.7, (0, -.1, .45)), (1.9, (0, -.22, .25)), (2.1, (0, -.22, .24)), (D_, (0, -.22, .24))])
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, 0, -1.3)), (2.8, (0, 0, -1.3)), (D_, (0, 0, 0))])
    clip(bell, 'door', 'rotation_euler', [(t, ((.5 * math.sin((t - 1.0) * 9) * math.exp(-(t - 1.0) * 1.2)) if t > 1.0 else 0, 0, 0)) for t in [i / 10 for i in range(41)]])
    return rt

for f in (comic_cafe, stationery): f.keep_origin = True
ASSETS = {'ka_set_comic_cafe': comic_cafe, 'ka_set_stationery': stationery}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
