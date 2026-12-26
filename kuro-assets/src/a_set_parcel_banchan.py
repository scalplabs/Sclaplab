"""Sets: a parcel sorting hub and a neighbourhood side-dish shop.
ka_set_parcel_hub: KURO 택배 sorting hub (16 x 10 x 6 m): a long belt conveyor with parcels, a scanner arch with a
  red scan line, sloped roller chutes to wire roll cages, pallet stacks, a dock door with a roll-up shutter and a box
  truck backed in, a pallet jack, a packing desk with a label printer, hanging lane signs and high-bay lamps.
  Clips: 'illuminate', 'conveyor' (parcels ride the belt), 'shutter' (dock shutter rolls up), 'scanner' (scan line
  blinks).
ka_set_banchan_shop: KURO 반찬 side-dish shop (6 x 5 m): a chilled glass display case with 12 trays of banchan,
  wall shelves of lidded tubs, a counter with a scale and register, a kitchen pass with a stock pot, a price board,
  kimchi tubs and a glass storefront with its sign.  Clips: 'illuminate', 'steam' (pot steam rises), 'lid' (pot lid
  lifts), 'scale' (a tub is set on the scale and its readout changes).
All names fictional (KURO).  run: python3 a_set_parcel_banchan.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def carton_fn(k):
    def fn(im, d):
        W, H_ = im.size; base = ((196, 154, 104), (186, 146, 98), (206, 166, 116))[k]
        d.rectangle([0, 0, W, H_], fill=base); r = random.Random(k)
        for _ in range(900): x, y = r.randint(0, W), r.randint(0, H_); d.point((x, y), fill=tuple(c - 18 for c in base))
        d.rectangle([W * .44, 0, W * .56, H_], fill=(214, 182, 132))
        d.rectangle([W * .1, H_ * .55, W * .4, H_ * .85], fill=(250, 250, 248))
        for q in range(9): d.rectangle([W * .12 + q * 9, H_ * .58, W * .12 + q * 9 + (3 if q % 2 else 5), H_ * .7], fill=(20, 20, 20))
        d.text((W * .12, H_ * .73), 'KURO 택배', font=ImageFont.truetype(FK, 18), fill=(200, 30, 30))
        d.text((W * .7, H_ * .2), '↑', font=ImageFont.truetype(FK, 50), fill=(60, 40, 20))
    return fn

def carton(name, w, d_, h_, loc, parent, k, rz=0):
    b = box(name, (w, d_, h_), loc, mat(f'PH_Carton{k}', 0xffffff, 0, .85, tex=_tex(f'ph_carton{k}.jpg', (256, 256), carton_fn(k))), parent, rot=(0, 0, rz))
    return b

def parcel_hub(rt):
    X0, X1, Y0, Y1, H = -8, 8, -5, 5, 6.0
    rr = random.Random(174)
    uv_box(box('floor', (16, 10, .04), (0, 0, -.02), mat('PH_Floor', 0x9a9a96, 0, .7, tex='concrete_col.jpg', ntex='concrete_nrm.jpg'), rt), 3.0)
    for q in range(2): box(f'lane{q}', (14, .1, .005), (0, -2.2 + q * 2.4, .003), mat('PH_Yellow', 0xf0c020, 0, .5), rt)
    box('ceiling', (16, 10, .04), (0, 0, H + .02), mat('PH_Ceil', 0x5a5e62, .4, .6), rt)
    wm = mat('PH_Wall', 0xc8ccc8, .1, .7, ntex='concrete_nrm.jpg', nstr=.4)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(9, 12, 0, 3.2)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.25)
    for q in range(5): box(f'truss{q}', (.2, 10, .4), (-6 + q * 3, 0, H - .3), mat('PH_Truss', 0x3a5a8a, .6, .4), rt)
    # conveyor
    cv = node('conveyor_line', rt, (0, -1, 0))
    frame = mat('PH_Frame', 0x7a8288, .7, .4)
    box('cv_belt', (13, .8, .06), (0, 0, .8), mat('PH_Belt', 0x1e1e20, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=1.0), cv)
    for sy in (-1, 1): box(f'cv_side{sy}', (13, .05, .2), (0, sy * .43, .86), frame, cv)
    for q in range(9):
        for sy in (-1, 1): stick(f'cv_leg{q}{sy}', (-6 + q * 1.5, sy * .35, 0), (-6 + q * 1.5, sy * .35, .78), .03, frame, cv, 6)
    # scanner arch
    for sx in (-1, 1): box(f'scan_post{sx}', (.15, .15, 1.9), (-1.5 + sx * .1, sx * .55 - 1, .95), M_blackmatte(), rt)
    box('scan_top', (.4, 1.3, .35), (-1.5, -1, 1.9), M_blackmatte(), rt)
    sign('scan_label', ['자동 스캔'], .38, .14, (-1.5, -1.66, 1.9), (30, 30, 30), (255, 210, 60), rt, res=(300, 110), emit=.6)
    scan = node('scan_line', rt, (-1.5, -1, .87))
    box('scan_line_b', (.012, .8, .002), (0, 0, 0), glow('PH_Red', 0xff2020, 30), scan)
    # parcels on the belt
    SP = 1.0; parcels = []
    for q in range(13):
        x = -6.2 + q * SP + rr.uniform(-.15, .15)
        w, d_, h_ = rr.choice(((.5, .4, .3), (.35, .3, .25), (.6, .45, .4), (.3, .22, .18), (.45, .45, .45)))
        pg = node(f'parcel{q}', cv, (x, rr.uniform(-.1, .1), .83))
        carton(f'parcel{q}_b', w, d_, h_, (0, 0, h_ / 2), pg, q % 3, rr.uniform(-.3, .3))
        parcels.append((pg, x))
    # chutes and cages
    cages = []
    for k in range(4):
        x = -4.5 + k * 3.0
        ch = box(f'chute{k}', (.7, 1.6, .05), (x, -2.3, .55), mat('PH_Roller', 0x9aa0a6, .8, .3), rt, rot=(-.3, 0, 0))
        for q in range(8): stick(f'chute{k}_r{q}', (x - .33, -1.6 - q * .19, .78 - q * .057), (x + .33, -1.6 - q * .19, .78 - q * .057), .022, M_satin(), rt, 6)
        cg = node(f'cage{k}', rt, (x, -3.9, 0))
        wire = mat('PH_Wire', 0xb8bcc0, .85, .35)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'cg{k}_post{sx}{sy}', (sx * .4, sy * .35, .1), (sx * .4, sy * .35, 1.7), .015, wire, cg, 4)
        for z in (.1, .6, 1.1, 1.7):
            for sy in (-1, 1): stick(f'cg{k}_h{z}{sy}', (-.4, sy * .35, z), (.4, sy * .35, z), .008, wire, cg, 3)
            stick(f'cg{k}_hs{z}', (-.4, .35, z), (-.4, -.35, z), .008, wire, cg, 3)
        for q in range(6): stick(f'cg{k}_v{q}', (-.4 + q * .16, -.35, .1), (-.4 + q * .16, -.35, 1.7), .006, wire, cg, 3)
        box(f'cg{k}_base', (.82, .72, .04), (0, 0, .1), wire, cg)
        for sx in (-1, 1): sphere(f'cg{k}_wh{sx}', .05, (sx * .35, 0, .05), M_blackmatte(), cg, 8, 6)
        z = .12
        for q in range(rr.randint(3, 6)):
            h_ = rr.uniform(.18, .35); carton(f'cg{k}_p{q}', rr.uniform(.3, .55), rr.uniform(.25, .5), h_, (rr.uniform(-.1, .1), rr.uniform(-.06, .06), z + h_ / 2), cg, q % 3, rr.uniform(-.3, .3)); z += h_
        sign(f'lane_sign{k}', [f'{k + 1}번 라인', ('동구', '서구', '남구', '북구')[k]], 1.0, .5, (x, -2.6, 3.6), (240, 180, 20), (20, 20, 20), rt, res=(400, 200), emit=.2)
        stick(f'lane_rod{k}', (x, -2.6, 3.85), (x, -2.6, H - .5), .012, M_satin(), rt, 4)
    # pallets
    pal = mat('PH_Pallet', 0xb08a58, 0, .8, tex='wood_pine_col.jpg')
    for k, (x, y) in enumerate(((-6, 3), (-4.6, 3), (5.8, 1.5))):
        box(f'pallet{k}', (1.2, 1.0, .14), (x, y, .07), pal, rt)
        z = .14
        for lv in range(3):
            for a in range(2):
                for b in range(2):
                    carton(f'pal{k}_{lv}{a}{b}', .55, .45, .4, (x - .28 + a * .56, y - .23 + b * .46, z + .2), rt, (lv + a + b) % 3)
            z += .41
    sign('pal_wrap', ['출고 대기'], .6, .2, (-6, 2.49, 1.0), (250, 250, 250), (200, 30, 30), rt, res=(300, 100), emit=0)
    # pallet jack
    pj = node('pallet_jack', rt, (-2.5, 3.2, 0), (0, 0, .4))
    for sx in (-1, 1): box(f'pj_fork{sx}', (.16, 1.15, .06), (sx * .28, 0, .05), mat('PH_Jack', 0xe0a020, .3, .5), pj)
    box('pj_body', (.7, .2, .3), (0, .65, .2), mat('PH_Jack', 0xe0a020, .3, .5), pj)
    stick('pj_handle', (0, .7, .3), (0, 1.0, 1.15), .025, M_blackmatte(), pj, 6)
    torus('pj_grip', .1, .02, (0, 1.02, 1.2), M_blackmatte(), pj, 16, 6, rot=(PI / 2, 0, 0))
    # packing desk
    box('pack_desk', (1.8, .8, .85), (5.4, -1, .425), mat('PH_Desk', 0x7a8a9a, .4, .5), rt)
    rbox('label_printer', (.25, .3, .18), (5.0, -1, .94), mat('PH_Printer', 0xe8e8e4, 0, .4), rt, .02)
    rbox('scan_gun', (.06, .16, .05), (5.6, -1.2, .88), mat('PH_Gun', 0xf0c020, .1, .4), rt, .01)
    cyl('tape_roll', .06, .05, (5.9, -.9, .85), mat('PH_Tape', 0xd8b880, 0, .4), rt, 16)
    # dock: shutter and truck
    sh = node('shutter', rt, (2.5, Y1 - .15, 3.2))
    for q in range(20): box(f'sh_slat{q}', (3.0, .04, .155), (0, 0, -.08 - q * .16), mat('PH_Shutter', 0xa8acb0, .7, .4), sh)
    box('sh_box', (3.2, .35, .35), (2.5, Y1 - .2, 3.38), mat('PH_ShBox', 0x7a7e82, .6, .4), rt)
    tg = node('truck', rt, (2.5, Y1 + 3.0, 0))
    uv_box(box('tk_body', (2.3, 4.4, 2.3), (0, .3, 2.05), mat('PH_Truck', 0xf4f4f2, .2, .4), tg), 1.0)
    box('tk_floor', (2.3, .1, .1), (0, -1.95, .92), M_blackmatte(), tg)
    for sx in (-1, 1): box(f'tk_door{sx}', (1.15, .05, 2.2), (sx * 1.7, -2.4, 2.05), mat('PH_TruckDoor', 0xe8e8e4, .3, .4), tg, rot=(0, 0, sx * -1.4))
    sign('tk_logo', ['KURO 택배'], 2.0, .5, (1.161, .3, 2.6), (244, 244, 242), (200, 30, 30), tg, rot=(0, 0, PI / 2), res=(800, 200), emit=0)
    for k in range(4): carton(f'tk_p{k}', .5, .45, .4, (-.6 + k * .4, -1.6 + (k % 2) * .5, 1.17), tg, k % 3)
    box('dock_plate', (2.2, .9, .06), (2.5, Y1 + .4, .5), mat('PH_Plate', 0x6a6e72, .8, .4, ntex='concrete_nrm.jpg'), rt, rot=(.45, 0, 0))
    lights = node('lights', rt)
    for x in (-6, -2, 2, 6):
        for y in (-2.5, 1.5):
            cyl(f'hb{x}{y}', .3, .25, (x, y, H - 1.4), mat('PH_Reflector', 0x9aa0a6, .8, .3), lights, 24, r2=.12)
            cyl(f'hbl{x}{y}', .27, .02, (x, y, H - 1.42), glow('PH_HB', 0xfff6e8, 40), lights, 24)
            stick(f'hbr{x}{y}', (x, y, H - 1.15), (x, y, H - .5), .01, M_satin(), lights, 4)
    for q in range(5): box(f'strip{q}', (.15, 9.0, .03), (-6 + q * 3, 0, H - .52), glow('PH_Strip', 0xf4f8ff, 18), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for pg, x in parcels:
        y0 = pg.location.y
        clip(pg, 'conveyor', 'location', [(0, (x, y0, .83)), (D_, (x + SP, y0, .83))], linear=True)
    clip(sh, 'shutter', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (2.6, (1, 1, .06)), (D_, (1, 1, .06))])
    clip(scan, 'scanner', 'scale', [(i * .2, (1, 1, 1) if i % 3 else OFF) for i in range(21)])
    return rt

BAN = (('배추김치', 0xc83a22), ('시금치나물', 0x3a7a2a), ('멸치볶음', 0x8a6a3a), ('계란말이', 0xf0c850), ('콩자반', 0x2a1a14), ('무생채', 0xe86a3a),
       ('장조림', 0x6a3a22), ('숙주나물', 0xe8e4c8), ('어묵볶음', 0xc89a5a), ('깻잎절임', 0x2a4a1a), ('오이소박이', 0x6a9a3a), ('진미채', 0xd86a3a))

def board_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(30, 40, 34)); f = ImageFont.truetype(FK, 30)
    d.text((W / 2, 40), '오늘의 반찬', font=ImageFont.truetype(FK, 46), fill=(250, 220, 120), anchor='mm')
    for i, (n, _) in enumerate(BAN):
        x = 40 + (i // 6) * (W / 2); y = 100 + (i % 6) * 54
        d.text((x, y), n, font=f, fill=(240, 240, 230)); d.text((x + W / 2 - 90, y), f'{(i * 7 % 5 + 3)},000', font=f, fill=(250, 200, 120), anchor='ra')
    d.text((W / 2, H_ - 34), '3팩 10,000 · 매일 아침 만들어요', font=ImageFont.truetype(FK, 28), fill=(140, 220, 160), anchor='mm')

def scale_fn(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(20, 40, 24)); d.text((W - 12, H_ / 2), v, font=ImageFont.truetype(FK, 64), fill=(120, 255, 140), anchor='rm')
    return fn

def banchan_shop(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.8
    rr = random.Random(1741)
    uv_box(box('floor', (6, 5, .04), (0, 0, -.02), mat('BC_Floor', 0xffffff, 0, .4, tex=_tex('bc_floor2.jpg', (512, 512), tile_tex((176, 168, 156), (140, 132, 120), 6)), coat=.3), rt), 1.2)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('BC_Ceil', 0xf2f0ea, 0, .9), rt)
    wm = mat('BC_Wall', 0xf2ece0, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(3.4, 5.2, .9, 2.1)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.3, 5.7, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.14)
    tile = mat('BC_Tile', 0xffffff, 0, .25, tex=_tex('bc_tile.jpg', (512, 512), tile_tex((248, 248, 244), (210, 210, 204), 8)), coat=.5)
    uv_box(box('back_tile', (6, .02, .9), (0, Y1 - .08, .45), tile, rt), 1.0)
    # storefront glass + door
    gl = mat('BC_Glass', 0xeef6f8, 0, .03, transm=.95, alpha=.15, double=True)
    box('front_glass', (3.6, .02, 2.4), (-.9, Y0, 1.2), gl, rt); box('front_door', (1.0, .03, 2.3), (1.7, Y0 - .02, 1.15), gl, rt)
    for x in (-2.7, .9, 2.2, 1.2): box(f'mull{x}', (.05, .06, 2.4), (x, Y0, 1.2), M_satin(), rt)
    stick('door_handle', (1.3, Y0 - .06, .9), (1.3, Y0 - .06, 1.3), .012, M_chrome(), rt, 6)
    sign('shop_sign', ['KURO 반찬', '매일 만드는 집반찬'], 5.6, .55, (0, Y0 - .09, 2.68), (240, 236, 222), (40, 90, 40), rt, res=(1680, 165), emit=.4)
    sign('door_sign', ['영업중'], .35, .14, (1.7, Y0 - .045, 1.5), (40, 120, 60), (255, 255, 255), rt, res=(260, 100), emit=0)
    # display case
    case = node('case', rt, (-.6, .1, 0))
    box('case_base', (3.4, .9, .75), (0, 0, .375), mat('BC_CaseBase2', 0x5a6a72, .3, .4), case)
    box('case_deck', (3.3, .82, .03), (0, 0, .76), M_satin(), case)
    box('case_glass', (3.36, .02, .5), (0, -.36, 1.0), gl, case, rot=(.45, 0, 0))
    box('case_top', (3.4, .3, .03), (0, .3, 1.27), gl, case)
    box('case_light', (3.2, .03, .02), (0, .3, 1.25), glow('BC_CaseLed', 0xfff8ea, 10), case)
    sign('case_front', ['KURO 반찬 · 당일 생산'], 2.0, .16, (0, -.452, .55), (40, 90, 40), (255, 255, 255), case, res=(1000, 80), emit=0)
    steel = mat('BC_Tray', 0xd8dcde, .85, .3)
    for i, (nm, col) in enumerate(BAN):
        cx = -1.38 + (i % 6) * .55; cy = -.18 + (i // 6) * .38
        tg = node(f'tray{i}', case, (cx, cy, .78))
        box(f'tray{i}_pan', (.5, .34, .05), (0, 0, .025), steel, tg)
        fm = mat('BC_Kimchi', 0xffffff, 0, .35, tex='kimchi_col.jpg', ntex='kimchi_nrm.jpg', coat=.6) if i == 0 else mat(f'BC_Food{i}', col, 0, .45, coat=.5, ntex='fabric_gray_nrm.jpg', nstr=2.0)
        for q in range(26):
            sphere(f'tray{i}_f{q}', rr.uniform(.025, .045), (rr.uniform(-.21, .21), rr.uniform(-.14, .14), .05 + rr.uniform(0, .025)), fm, tg, 6, 4, scale=(rr.uniform(1, 1.8), rr.uniform(.6, 1), rr.uniform(.4, .7)))
        sign(f'tray{i}_tag', [nm], .26, .06, (0, -.18, .06), (255, 255, 255), (30, 30, 30), tg, rot=(-.6, 0, 0), res=(260, 60), emit=0)
    # shelves of tubs on the left wall
    for lv in range(4):
        z = .5 + lv * .45
        box(f'shelf{lv}', (.42, 2.8, .025), (X0 + .28, .3, z), M_satin(), rt)
        for q in range(9):
            i = (lv * 9 + q) % 12
            tg = node(f'tub{lv}_{q}', rt, (X0 + .28, -.9 + q * .3, z + .013), (0, 0, PI / 2))
            box(f'tub{lv}_{q}_fill', (.18, .13, .06), (0, 0, .035), mat(f'BC_Food{i}', BAN[i][1], 0, .45, coat=.5, ntex='fabric_gray_nrm.jpg', nstr=2.0), tg)
            box(f'tub{lv}_{q}_box', (.2, .15, .08), (0, 0, .04), mat('BC_Tub', 0xf4f8f8, 0, .1, alpha=.35, transm=.5), tg)
            box(f'tub{lv}_{q}_lid', (.21, .16, .012), (0, 0, .086), mat('BC_Lid', 0xeaf2f0, 0, .2, alpha=.6), tg)
    # counter with scale and register
    box('counter', (1.2, .7, .95), (2.2, .4, .475), mat('BC_Counter', 0x8a6a48, 0, .5, tex='wood_dark_col.jpg'), rt)
    box('counter_top', (1.24, .74, .03), (2.2, .4, .965), mat('BC_CTop', 0xe8e4dc, 0, .3, coat=.6), rt)
    rbox('scale_base', (.32, .3, .07), (2.0, .3, 1.015), mat('BC_Scale', 0xe8e8e4, 0, .4), rt, .02)
    box('scale_plate', (.28, .26, .01), (2.0, .3, 1.055), M_satin(), rt)
    disp = []
    for k, v in enumerate(('0.000', '0.412')):
        p_ = plane_uv(f'scale_disp{k}', .16, .05, (2.0, .144, 1.03), mat(f'BC_Disp{k}', 0xffffff, 0, .3, tex=_tex(f'bc_disp{k}.jpg', (320, 100), scale_fn(v)), emit=0xffffff, emit_s=1.5, emit_tex=True), rt, rot=(-.3, 0, 0))
        disp.append(p_)
    rbox('register', (.34, .3, .14), (2.5, .5, 1.05), M_blackgloss(), rt, .02)
    rbox('reg_screen', (.26, .02, .18), (2.5, .42, 1.2), M_blackgloss(), rt, .01, rot=(-.3, 0, 0))
    box('bag_roll', (.25, .25, .25), (2.6, .2, 1.1), mat('BC_Bag', 0xf4f4f0, 0, .6, alpha=.7), rt)
    sold = node('sold_tub', rt, (1.85, .62, .98))
    box('sold_fill', (.18, .13, .06), (0, 0, .035), mat('BC_Food0', BAN[0][1], 0, .45, coat=.5, ntex='fabric_gray_nrm.jpg', nstr=2.0), sold)
    box('sold_box', (.2, .15, .08), (0, 0, .04), mat('BC_Tub', 0xf4f8f8, 0, .1, alpha=.35, transm=.5), sold)
    box('sold_lid', (.21, .16, .012), (0, 0, .086), mat('BC_Lid', 0xeaf2f0, 0, .2, alpha=.6), sold)
    # kitchen pass with stock pot
    box('k_counter', (1.8, .5, .9), (1.4, Y1 + .5, .45), M_satin(), rt)
    cyl('burner', .22, .08, (1.2, Y1 + .5, .9), M_blackmatte(), rt, 20)
    cyl('pot', .24, .34, (1.2, Y1 + .5, .98), mat('BC_Pot', 0xc8ccd0, .9, .25), rt, 28)
    lid = node('pot_lid', rt, (1.2, Y1 + .5, 1.33))
    cyl('lid_disc', .25, .02, (0, 0, 0), mat('BC_Pot', 0xc8ccd0, .9, .25), lid, 28)
    sphere('lid_knob', .03, (0, 0, .03), M_blackmatte(), lid, 10, 6)
    box('k_back', (2.2, .05, 2.0), (1.4, Y1 + .8, 1.0), tile, rt)
    puffs = []
    for q in range(5):
        p = sphere(f'steam{q}', .08, (1.2, Y1 + .5, 1.4), mat('BC_Steam', 0xffffff, 0, .9, alpha=.15), rt, 10, 6)
        p.scale = OFF; puffs.append((p, q))
    # price board, tubs on floor
    plane_uv('price_board', 1.4, .9, (-1.2, Y1 - .08, 1.75), mat('BC_Board', 0xffffff, 0, .5, tex=_tex('bc_board.jpg', (700, 450), board_fn)), rt)
    for k in range(3):
        cyl(f'kimchi_tub{k}', .22, .4, (-2.5 + k * .48, Y1 - .4, 0), mat('BC_RedTub', 0xc82a2a, 0, .4), rt, 20)
        cyl(f'kimchi_lid{k}', .23, .03, (-2.5 + k * .48, Y1 - .4, .4), mat('BC_RedLid', 0xa82222, 0, .4), rt, 20)
    lights = node('lights', rt)
    for x in (-1.8, 0, 1.8):
        for y in (-.9, 1.2): cyl(f'dl{x}{y}', .12, .02, (x, y, H - .02), glow('BC_Down', 0xfff4e4, 14), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for p, q in puffs:
        t0 = q * .7
        ks = [(0, OFF)] + ([(t0 - .01, OFF)] if t0 > 0 else []) + [(t0, (1, 1, 1)), (t0 + 1.6, (2.4, 2.4, 2.4)), (min(t0 + 1.62, D_), OFF2)]
        if ks[-1][0] < D_: ks.append((D_, OFF2))
        clip(p, 'steam', 'scale', ks)
        clip(p, 'steam', 'location', [(0, (1.2, Y1 + .5, 1.4)), (t0, (1.2, Y1 + .5, 1.4)), (t0 + 1.6, (1.2 + .1 * (q % 2), Y1 + .45, 2.1)), (D_, (1.2, Y1 + .45, 2.1))])
    clip(lid, 'lid', 'location', [(0, (1.2, Y1 + .5, 1.33)), (.5, (1.2, Y1 + .5, 1.33)), (1.2, (1.05, Y1 + .4, 1.55)), (2.8, (1.05, Y1 + .4, 1.55)), (3.5, (1.2, Y1 + .5, 1.33)), (D_, (1.2, Y1 + .5, 1.33))])
    clip(lid, 'lid', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.2, (-.9, 0, 0)), (2.8, (-.9, 0, 0)), (3.5, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(sold, 'scale', 'location', [(0, (1.85, .62, .98)), (.6, (1.85, .62, .98)), (1.0, (1.95, .45, 1.15)), (1.4, (2.0, .3, 1.06)), (D_, (2.0, .3, 1.06))])
    clip(disp[0], 'scale', 'scale', [(0, (1, 1, 1)), (1.4, (1, 1, 1)), (1.45, OFF), (D_, OFF2)])
    disp[1].scale = OFF
    clip(disp[1], 'scale', 'scale', [(0, OFF), (1.4, OFF), (1.45, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (parcel_hub, banchan_shop): f.keep_origin = True
ASSETS = {'ka_set_parcel_hub': parcel_hub, 'ka_set_banchan_shop': banchan_shop}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
