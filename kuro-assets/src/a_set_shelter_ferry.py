"""Sets: a mountain shelter hut and a passenger-ferry cabin.
ka_set_mountain_shelter: KURO 산 대피소 (7 x 5 m, timber): two-tier sleeping platforms with sleeping bags and
  backpacks, a cast-iron wood stove with a flue and a kettle, a drying line with socks and gloves, a table with
  benches, cup noodles and a gas burner, hanging lantern, a frosted window, a trail map, a fire extinguisher and
  boots by the door.  Clips: 'illuminate', 'fire' (stove fire flickers), 'kettle' (kettle steams), 'lantern'
  (lantern sways).
ka_set_ferry_cabin: KURO 해운 여객선 객실 (12 x 6 m): rows of blue seats, a heated-floor rest area with mats,
  overhead life-jacket lockers, portholes with sea, a TV, a snack counter, safety signs and handrails.  Clips:
  'illuminate', 'roll' (the cabin rolls with the swell), 'tv' (the TV changes), 'sea' (the sea outside moves).
All names fictional (KURO).  run: python3 a_set_shelter_ferry.py [name ...]"""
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

def map_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(236, 230, 206)); r = random.Random(9)
    for k in range(9):
        cx, cy = W * r.uniform(.2, .8), H_ * r.uniform(.25, .8)
        for q in range(6): d.ellipse([cx - 30 - q * 22, cy - 20 - q * 15, cx + 30 + q * 22, cy + 20 + q * 15], outline=(160, 130, 90), width=2)
    pts = [(W * .1, H_ * .9), (W * .3, H_ * .7), (W * .45, H_ * .55), (W * .6, H_ * .45), (W * .78, H_ * .3)]
    d.line(pts, fill=(220, 40, 40), width=6)
    for p, t in zip(pts, ('입구', '1쉼터', 'KURO 대피소', '능선', '정상')): d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=(220, 40, 40)); d.text((p[0] + 12, p[1] - 14), t, font=ImageFont.truetype(FK, 22), fill=(40, 30, 20))
    d.text((W / 2, 30), 'KURO산 등산로 안내도', font=ImageFont.truetype(FK, 34), fill=(40, 30, 20), anchor='mm')

def mountain_shelter(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.6
    rr = random.Random(183)
    wood = mat('MS_Wood', 0x9a6a3e, 0, .7, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg')
    dark = mat('MS_Dark', 0x6a4a2c, 0, .7, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg')
    uv_box(box('floor', (7, 5, .04), (0, 0, -.02), dark, rt), 1.0)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(2.0, 3.2, .9, 1.9)]), ('w_front', (X0, Y0), (X1, Y0), [(5.6, 6.5, 0, 2.0)])):
        wall(nm, a, b, rt, op, z1=H, m=wood, t=.16)
    for o in list(rt.children):
        if o.name.startswith('w_') and o.type == 'MESH': uv_box(o, 1.0)
    uv_box(box('ceiling', (7, 5, .04), (0, 0, H + .02), wood, rt), 1.0)
    for q in range(4): box(f'beam{q}', (.15, 5, .2), (-2.6 + q * 1.75, 0, H - .1), dark, rt)
    box('win', (.02, 1.2, 1.0), (X1, .1, 1.4), mat('MS_Frost', 0xe8f0f4, 0, .2, alpha=.7, transm=.4), rt)
    for q in range(5): sphere(f'snow{q}', .12, (X1 + .2, -.4 + q * .25, .92), mat('MS_Snow', 0xf8fbff, 0, .7), rt, 8, 6, scale=(1, 1.5, .5))
    # two-tier sleeping platforms along the back wall
    for lv, z in enumerate((.45, 1.45)):
        uv_box(box(f'plat{lv}', (6.8, 1.8, .08), (0, Y1 - .9, z), wood, rt), 1.0)
        box(f'plat{lv}_edge', (6.8, .06, .2), (0, Y1 - 1.8, z - .06), dark, rt)
        for q in range(5):
            x = -2.8 + q * 1.4
            col = rr.choice((0x2a5ab0, 0xd84a2a, 0x3a8a4a, 0xe8a020, 0x6a3a8a))
            rbox(f'bag{lv}{q}', (.7, 1.6, .14), (x + rr.uniform(-.1, .1), Y1 - .95, z + .11), mat(f'MS_Bag{col:06x}', col, 0, .55, ntex='fabric_gray_nrm.jpg', nstr=2.0, coat=.2), rt, .06, rot=(0, 0, rr.uniform(-.06, .06)))
            if rr.random() < .7:
                rbox(f'pack{lv}{q}', (.35, .25, .55), (x + .3, Y1 - .2, z + .32), mat(f'MS_Pack{q % 3}', (0x3a3a3e, 0xb83a2a, 0x2a6a8a)[q % 3], 0, .6, ntex='fabric_gray_nrm.jpg'), rt, .07)
    for q in range(4): stick(f'post{q}', (-3.3 + q * 2.2, Y1 - 1.8, 0), (-3.3 + q * 2.2, Y1 - 1.8, 1.5), .05, dark, rt, 6)
    stick('ladder_l', (2.9, Y1 - 1.9, 0), (2.9, Y1 - 1.85, 1.45), .03, dark, rt, 6); stick('ladder_r', (3.3, Y1 - 1.9, 0), (3.3, Y1 - 1.85, 1.45), .03, dark, rt, 6)
    for q in range(5): stick(f'rung{q}', (2.9, Y1 - 1.9, .25 + q * .25), (3.3, Y1 - 1.9, .25 + q * .25), .02, dark, rt, 4)
    # stove
    st = node('stove', rt, (-2.6, -1.2, 0))
    iron = mat('MS_Iron', 0x2a2a2c, .6, .45, ntex='concrete_nrm.jpg', nstr=.6)
    box('stv_plate', (1.0, 1.0, .03), (0, 0, .015), mat('MS_Brick', 0xffffff, 0, .8, tex='brick_red_col.jpg'), st)
    uv_box(box('stv_body', (.55, .45, .55), (0, 0, .4), iron, st), 1.0)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'stv_leg{sx}{sy}', (sx * .23, sy * .18, .03), (sx * .23, sy * .18, .13), .02, iron, st, 4)
    box('stv_door', (.3, .02, .25), (0, -.235, .38), iron, st)
    fire = node('fire', st, (0, -.2, .3))
    for q in range(4): sphere(f'flame{q}', .05 + q * .01, (-.08 + q * .05, -.01, .06), glow('MS_Fire', (0xff8020, 0xffa030, 0xff6010, 0xffc050)[q], 30), fire, 8, 6, scale=(.6, .3, 1.6))
    box('stv_window', (.22, .01, .14), (0, -.245, .4), mat('MS_StvGlass', 0xff8030, 0, .1, emit=0xff7020, emit_s=4), st)
    stick('flue', (0, .1, .67), (0, .1, H), .07, iron, st, 12)
    cyl('kettle', .11, .16, (.1, 0, .675), mat('MS_Kettle', 0xb8bcc0, .85, .3), st, 18)
    stick('kettle_spout', (.2, 0, .72), (.28, -.05, .8), .015, mat('MS_Kettle', 0xb8bcc0, .85, .3), st, 6)
    torus('kettle_handle', .08, .01, (.1, 0, .86), M_blackmatte(), st, 16, 4, rot=(PI / 2, 0, 0), arc=PI)
    puffs = []
    for q in range(4):
        p = sphere(f'kst{q}', .04, (-2.32, -1.25, 1.42 - .6), mat('MS_Steam', 0xffffff, 0, .9, alpha=.06), rt, 8, 6); p.scale = OFF; puffs.append((p, q))
    box('firewood', (.8, .35, .3), (-2.6, -2.1, .15), mat('MS_Logs', 0x7a5a3a, 0, .9, tex='wood_dark_col.jpg'), rt)
    for q in range(6): cyl(f'log{q}', .06, .7, (-2.95, -2.2 + (q % 3) * .12, .36 + (q // 3) * .12), mat('MS_Bark', 0x5a4030, 0, .9, ntex='concrete_nrm.jpg'), rt, 10, rot=(0, PI / 2, 0))
    # drying line
    stick('dry_line', (-3.4, -.4, 2.1), (.5, -.4, 2.1), .004, mat('MS_Line', 0xd8d0c0, 0, .6), rt, 3)
    for q in range(7):
        x = -3.1 + q * .5
        box(f'sock{q}', (.08, .01, .25), (x, -.4, 1.95), mat(f'MS_Sock{q % 3}', (0x3a3a3a, 0xd8d0c0, 0xa83a2a)[q % 3], 0, .9, ntex='fabric_gray_nrm.jpg'), rt, rot=(0, 0, rr.uniform(-.1, .1)))
    # table and benches
    box('table', (1.8, .8, .04), (.6, -1.2, .74), wood, rt)
    for sx in (-1, 1): box(f'table_leg{sx}', (.06, .7, .72), (.6 + sx * .8, -1.2, .36), dark, rt)
    for sy in (-1, 1): box(f'bench{sy}', (1.8, .3, .04), (.6, -1.2 + sy * .62, .45), wood, rt); box(f'bench{sy}_leg', (1.6, .06, .43), (.6, -1.2 + sy * .62, .215), dark, rt)
    for q in range(3):
        cyl(f'ramen{q}', .055, .1, (.1 + q * .45, -1.1, .76), mat('MS_Cup', 0xf4ecd8, 0, .5), rt, 16)
        cyl(f'ramen{q}_lid', .057, .005, (.1 + q * .45, -1.1, .86), mat('MS_CupLid', 0xd83a2a, 0, .4), rt, 16)
    cyl('burner', .1, .08, (1.2, -1.3, .76), mat('MS_Burner', 0xd8d8d4, .6, .3), rt, 16)
    cyl('gas_can', .04, .14, (1.4, -1.0, .76), mat('MS_Gas', 0xe8c020, .4, .4), rt, 12)
    for q in range(2): rbox(f'headlamp{q}', (.07, .05, .04), (.3 + q * .3, -1.45, .78), mat('MS_HL', 0x2a2a2a, 0, .5), rt, .01)
    plane_uv('trail_map', 1.2, .85, (.3, Y0 + .085, 1.6), mat('MS_Map', 0xffffff, 0, .7, tex=_tex('ms_map.jpg', (720, 510), map_fn)), rt, rot=(0, 0, PI))
    sign('hut_sign', ['KURO 산 대피소', '해발 1,450m'], 1.1, .32, (-1.6, Y0 + .085, 2.1), (60, 40, 24), (240, 220, 170), rt, rot=(0, 0, PI), res=(660, 192), emit=0)
    cyl('extinguisher', .07, .45, (X1 - .2, -2.1, 0), mat('MS_Ext', 0xd82a1a, .2, .4), rt, 14)
    for q in range(3):
        for sx in (-1, 1): rbox(f'boot{q}{sx}', (.12, .28, .16), (2.4 + q * .3 + sx * .07, -2.1, .08), mat('MS_Boot', 0x5a3a22, 0, .6, ntex='leather_brown_nrm.jpg'), rt, .04)
    lan = node('lantern', rt, (.6, -1.2, H - .2))
    stick('lan_chain', (0, 0, 0), (0, 0, -.4), .004, M_satin(), lan, 3)
    cyl('lan_top', .08, .04, (0, 0, -.44), M_blackmatte(), lan, 12)
    cyl('lan_glass', .06, .16, (0, 0, -.6), mat('MS_LanGlass', 0xfff0d0, 0, .05, alpha=.4), lan, 12)
    sphere('lan_flame', .025, (0, 0, -.52), glow('MS_LanFlame', 0xffc060, 60), lan, 8, 6, scale=(1, 1, 1.5))
    cyl('lan_base', .07, .03, (0, 0, -.63), M_blackmatte(), lan, 12)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-1.8, .3), (.6, .3), (2.4, -.6))): box(f'ceil_lamp{k}', (.6, .15, .04), (x, y, H - .25), glow('MS_Ceil2', 0xffe0b0, 30), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(fire, 'fire', 'scale', [(t, (1 + .15 * math.sin(t * 13), 1, 1 + .35 * math.sin(t * 9 + 1))) for t in [i / 10 for i in range(41)]])
    for p, q in puffs:
        t0 = q * .9
        ks = [(0, OFF)] + ([(t0 - .01, OFF)] if t0 > 0 else []) + [(t0, (1, 1, 1)), (t0 + 1.2, (2.5, 2.5, 2.5)), (t0 + 1.22, OFF2)]
        if t0 + 1.22 < D_: ks.append((D_, OFF2))
        clip(p, 'kettle', 'scale', ks)
        clip(p, 'kettle', 'location', [(0, (-2.32, -1.25, .82)), (t0, (-2.32, -1.25, .82)), (t0 + 1.2, (-2.2, -1.3, 1.4)), (D_, (-2.2, -1.3, 1.4))])
    clip(lan, 'lantern', 'rotation_euler', [(t, (.06 * math.sin(t * 2 * PI / 2.0), .03 * math.sin(t * 2 * PI / 2.0 + 1.2), 0)) for t in [i / 10 for i in range(41)]])
    return rt

def sea_fn(im, d):
    W, H_ = im.size
    for y in range(H_):
        if y < H_ * .45: c = (150 + y // 6, 190 + y // 8, 230)
        else: c = (30, 80 - (y - H_ // 2) // 10, 120 - (y - H_ // 2) // 8)
        d.line([(0, y), (W, y)], fill=c)
    r = random.Random(2)
    for _ in range(200): x, y = r.randint(0, W), r.randint(int(H_ * .48), H_); d.line([(x, y), (x + r.randint(8, 30), y)], fill=(200, 220, 240), width=2)

def ftv_fn(k):
    def fn(im, d):
        W, H_ = im.size
        if k == 0: d.rectangle([0, 0, W, H_], fill=(20, 70, 140)); d.text((W / 2, H_ * .4), '구명조끼 착용 방법', font=ImageFont.truetype(FK, 48), fill=(255, 255, 255), anchor='mm'); d.rectangle([W * .4, H_ * .55, W * .6, H_ * .9], fill=(250, 140, 20))
        else: d.rectangle([0, 0, W, H_], fill=(30, 30, 40)); d.text((W / 2, H_ * .4), '도착 예정 14:30', font=ImageFont.truetype(FK, 54), fill=(255, 220, 100), anchor='mm'); d.text((W / 2, H_ * .65), 'KURO항 → KURO섬', font=ImageFont.truetype(FK, 40), fill=(220, 220, 240), anchor='mm')
    return fn

def ferry_cabin(rt):
    X0, X1, Y0, Y1, H = -6, 6, -3, 3, 2.5
    rr = random.Random(1832)
    cab = node('cabin', rt)
    uv_box(box('floor', (12, 6, .04), (0, 0, -.02), mat('FC_Floor', 0x8a8478, 0, .6, tex='carpet_blue_col.jpg', ntex='carpet_blue_nrm.jpg'), cab), 1.5)
    box('ceiling', (12, 6, .04), (0, 0, H + .02), mat('FC_Ceil', 0xeeeee8, 0, .8), cab)
    wm = mat('FC_Wall', 0xe8e4d8, .1, .5)
    holes = [(1.0 + q * 2.0, 1.6 + q * 2.0, 1.0, 1.6) for q in range(5)]
    for nm, a, b, op in (('w_port', (X0, Y0), (X1, Y0), holes), ('w_star', (X0, Y1), (X1, Y1), holes), ('w_fwd', (X1, Y0), (X1, Y1), [(2.5, 3.5, 0, 2.0)]), ('w_aft', (X0, Y0), (X0, Y1), [])):
        wall(nm, a, b, cab, op, z1=H, m=wm, t=.15)
    sea_m = mat('FC_Sea', 0xffffff, 0, .4, tex=_tex('fc_sea.jpg', (1024, 256), sea_fn), emit=0xffffff, emit_s=.8, emit_tex=True)
    seas = []
    for sy, rot in ((-1, (0, 0, PI)), (1, (0, 0, 0))):
        sg = node(f'sea{sy}', rt, (0, sy * 6.0, 1.3))
        plane_uv(f'sea_p{sy}', 30, 6, (0, 0, 0), sea_m, sg, rot=rot)
        seas.append(sg)
        for q in range(5):
            x = X0 + 1.3 + q * 2.0
            torus(f'port{sy}{q}', .3, .04, (x, sy * (Y1 + .08), 1.3), M_satin(), cab, 24, 6, rot=(PI / 2, 0, 0))
            box(f'porthole{sy}{q}', (.6, .01, .6), (x, sy * Y1, 1.3), mat('FC_PortGlass', 0xdcecf4, 0, .02, alpha=.15, transm=.9), cab)
    # seats rows (aft half)
    seat = mat('FC_Seat', 0x2a5aa8, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=1.2)
    for r_ in range(4):
        for q in range(8):
            x = -5.2 + r_ * .95; y = -2.2 + q * .55 + (.6 if q >= 4 else 0)
            g = node(f'seat{r_}{q}', cab, (x, y, 0), (0, 0, PI / 2))
            rbox(f'st{r_}{q}_s', (.48, .48, .12), (0, 0, .45), seat, g, .04)
            rbox(f'st{r_}{q}_b', (.48, .1, .6), (0, .25, .8), seat, g, .04, rot=(-.15, 0, 0))
            box(f'st{r_}{q}_head', (.3, .02, .18), (0, .19, 1.0), mat('FC_Cover', 0xf4f4f0, 0, .7), g, rot=(-.15, 0, 0))
            box(f'st{r_}{q}_leg', (.4, .4, .38), (0, 0, .2), M_satin(), g)
    # heated-floor rest area (fwd half)
    box('ondol', (4.6, 5.0, .25), (2.9, 0, .125), mat('FC_Ondol', 0xd8b880, 0, .45, coat=.5, tex='wood_oak_col.jpg'), cab)
    for q in range(6): rbox(f'mat{q}', (.8, 1.7, .03), (1.3 + (q % 3) * 1.1, -1.4 + (q // 3) * 2.7, .265), mat(f'FC_Mat{q % 2}', (0xd84a5a, 0x4a8ad8)[q % 2], 0, .8, ntex='fabric_gray_nrm.jpg'), cab, .02)
    for q in range(4): rbox(f'pillow{q}', (.4, .25, .1), (1.3 + q * 1.1 * .75, -.5 + (q % 2) * 1.0, .32), mat('FC_Pillow', 0xf0e8d0, 0, .8), cab, .04)
    sign('ondol_sign', ['신발을 벗고 올라오세요'], 1.5, .22, (.55, 0, .45), (240, 240, 230), (40, 40, 40), cab, rot=(0, 0, -PI / 2), res=(750, 110), emit=0)
    # lifejacket lockers overhead along both walls
    for sy in (-1, 1):
        for q in range(6):
            box(f'lj{sy}{q}', (1.6, .5, .4), (-5.0 + q * 2.0, sy * (Y1 - .35), H - .25), mat('FC_LJ', 0xf08020, .1, .5), cab)
            sign(f'lj{sy}{q}_t', ['구명조끼'], .6, .14, (-5.0 + q * 2.0, sy * (Y1 - .61), H - .25), (240, 128, 32), (255, 255, 255), cab, rot=(0, 0, 0 if sy > 0 else PI), res=(300, 70), emit=0)
    stick('rail_a', (X0 + .3, -.05, .95), (-1.3, -.05, .95), .02, M_satin(), cab, 6) if False else None
    for sy in (-1, 1): stick(f'handrail{sy}', (X0 + .2, sy * (Y1 - .12), .95), (X1 - .2, sy * (Y1 - .12), .95), .02, M_satin(), cab, 6)
    # TV, snack counter, signs
    box('tv_bez', (1.2, .06, .7), (X1 - .1, -1.2, 1.9), M_blackgloss(), cab, rot=(0, 0, PI / 2))
    tvs = [plane_uv(f'ftv{k}', 1.12, .63, (X1 - .135, -1.2, 1.9), mat(f'FC_TV{k}', 0xffffff, 0, .3, tex=_tex(f'fc_tv{k}.jpg', (640, 360), ftv_fn(k)), emit=0xffffff, emit_s=1.3, emit_tex=True), cab, rot=(0, 0, -PI / 2)) for k in range(2)]
    box('snack_counter', (.6, 1.6, 1.0), (X1 - .5, 1.9, .5), M_walnut(), cab)
    for q in range(6): rbox(f'snack{q}', (.12, .08, .18), (X1 - .55, 1.4 + q * .2, 1.09), mat(f'FC_Snack{q % 3}', (0xd83a2a, 0xe8c020, 0x3a8ad8)[q % 3], 0, .4), cab, .01)
    sign('exit_sign', ['비상구 EXIT'], .7, .2, (X1 - .09, 0, 2.2), (30, 140, 60), (255, 255, 255), cab, rot=(0, 0, -PI / 2), res=(350, 100), emit=1.5)
    sign('cabin_sign', ['KURO 해운 · 2층 일반실'], 1.8, .3, (X0 + .09, 0, 2.1), (20, 60, 120), (255, 255, 255), cab, rot=(0, 0, PI / 2), res=(900, 150), emit=0)
    lights = node('lights', cab)
    for x in (-4, 0, 4):
        for y in (-1.2, 1.2): box(f'cl{x}{y}', (1.4, .25, .03), (x, y, H - .03), glow('FC_Panel', 0xf8faff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(cab, 'roll', 'rotation_euler', [(t, (.025 * math.sin(t * 2 * PI / 4.0), .008 * math.sin(t * 2 * PI / 2.0), 0)) for t in [i / 8 for i in range(33)]])
    clip(tvs[0], 'tv', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    tvs[1].scale = OFF
    clip(tvs[1], 'tv', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, sg in enumerate(seas):
        clip(sg, 'sea', 'location', [(0, (0, (-1, 1)[k] * 6.0, 1.3)), (D_, ((-3, 3)[k], (-1, 1)[k] * 6.0, 1.3))], linear=True)
    return rt

for f in (mountain_shelter, ferry_cabin): f.keep_origin = True
ASSETS = {'ka_set_mountain_shelter': mountain_shelter, 'ka_set_ferry_cabin': ferry_cabin}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
