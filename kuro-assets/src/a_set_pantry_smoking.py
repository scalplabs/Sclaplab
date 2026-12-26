"""Sets: an office pantry and an outdoor smoking booth.
ka_set_pantry: KURO 그룹 office pantry (6 x 4.5 m): a counter run with upper cabinets, a sink, an espresso machine with a
  capsule rack, a water purifier, a microwave, a fridge with sticky notes, snack baskets, paper cups, tea boxes,
  recycling bins, a high table with stools, a window with blinds and a notice board.
  Clips: 'illuminate', 'coffee' (coffee pours into a cup), 'microwave' (plate turns, light on, door opens),
  'water' (purifier pours).
ka_set_smoking_booth: an outdoor smoking booth behind KURO 타워 (10 x 7 m): a framed glass booth with a roof vent fan,
  standing ashtrays, a sliding door, the tower's lower facade with a fire exit, a can-coffee vending machine, a
  bench, planters and a bike rack.  Clips: 'illuminate', 'smoke' (smoke rises and drifts to the vent), 'vent' (fan
  spins), 'door' (sliding door opens).
All names fictional (KURO).  run: python3 a_set_pantry_smoking.py [name ...]"""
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

def pantry(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.25, 2.25, 2.7
    rr = random.Random(41)
    uv_box(box('floor', (6, 4.5, .04), (0, 0, -.02), mat('PT_Floor', 0xffffff, 0, .4, tex=_tex('pt_floor.jpg', (512, 512), tile_tex((196, 196, 192), (168, 168, 164), 3)), coat=.4), rt), 1.2)
    box('ceiling', (6, 4.5, .04), (0, 0, H + .02), mat('PT_Ceil', 0xf2f2ee, 0, .9), rt)
    wm = mat('PT_Wall', 0xe6e8e4, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(.8, 3.6, .9, 2.3)]), ('w_right', (X1, Y0), (X1, Y1), [(.4, 1.4, 0, 2.2)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('win', (.02, 2.8, 1.4), (X0, -.05, 1.6), mat('PT_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    for q in range(20): box(f'blind{q}', (.04, 2.8, .012), (X0 + .08, -.05, 2.26 - q * .068), mat('PT_Blind', 0xf0eee8, 0, .6), rt, rot=(0, .7, 0))
    # counter run along the back wall
    cab = mat('PT_Cab', 0xf4f4f0, 0, .4, coat=.3); top = mat('PT_Top', 0x3a3a3c, .1, .3, tex='concrete_col.jpg', coat=.6)
    box('lower_cab', (4.2, .6, .86), (-.6, Y1 - .36, .43), cab, rt)
    box('worktop', (4.3, .64, .04), (-.6, Y1 - .38, .88), top, rt)
    for q in range(6): stick(f'cab_pull{q}', (-2.5 + q * .7, Y1 - .67, .78), (-2.3 + q * .7, Y1 - .67, .78), .006, M_satin(), rt, 6)
    box('upper_cab', (4.2, .35, .7), (-.6, Y1 - .24, 1.95), cab, rt)
    box('sink', (.55, .4, .15), (-2.0, Y1 - .38, .82), mat('PT_SinkIn', 0xb8bcc0, .8, .3), rt)
    stick('tap', (-2.0, Y1 - .12, .9), (-2.0, Y1 - .12, 1.15), .014, M_chrome(), rt, 8); stick('spout', (-2.0, Y1 - .12, 1.15), (-2.0, Y1 - .32, 1.1), .012, M_chrome(), rt, 8)
    rbox('soap', (.06, .06, .16), (-1.65, Y1 - .15, .98), mat('PT_Soap', 0x3ab0e0, 0, .2, coat=.6), rt, .02)
    # espresso machine with cup and pour
    em = node('espresso', rt, (-.4, Y1 - .4, .9))
    rbox('em_body', (.36, .42, .42), (0, 0, .21), mat('PT_EM', 0x2a2a2c, .4, .3, coat=.5), em, .03)
    rbox('em_front', (.3, .02, .14), (0, -.21, .32), M_chrome(), em, .01)
    box('em_led', (.06, .01, .02), (.1, -.225, .36), glow('PT_LED', 0x40c0ff, 6), em)
    box('em_tray', (.2, .14, .02), (0, -.28, .01), M_chrome(), em)
    box('em_spout', (.08, .1, .05), (0, -.26, .24), M_chrome(), em)
    cyl('em_cup', .04, .08, (0, -.28, .02), mat('PT_Cup', 0xfafaf6, 0, .2, coat=.7), em, 16)
    pour = node('em_pour', em, (0, -.28, .215))
    cyl('em_pour_s', .006, .115, (0, 0, -.115), mat('PT_Coffee', 0x3a1e10, 0, .2, coat=.8), pour, 6)
    fill = node('em_fill', em, (0, -.28, .025))
    cyl('em_fill_c', .037, .06, (0, 0, 0), mat('PT_Coffee', 0x3a1e10, 0, .2, coat=.8), fill, 16)
    for q in range(12):
        c = rr.choice((0x1a1a1a, 0xc8a040, 0x8a1a1a, 0x2a4a9a, 0xd8d8d8))
        cyl(f'capsule{q}', .018, .03, (.1 + (q % 6) * .05, Y1 - .55 + (q // 6) * .05, .9), mat(f'PT_Cap{c:06x}', c, .7, .3), rt, 10)
    # paper cups, tea box, snack baskets
    cyl('cup_stack', .04, .28, (.35, Y1 - .3, .9), mat('PT_PaperCup', 0xf4f0e8, 0, .6), rt, 16)
    rbox('tea_box', (.3, .18, .12), (.75, Y1 - .3, .96), mat('PT_Tea', 0x5a8a4a, 0, .5), rt, .01)
    sign('pt_tea', ['KURO 녹차 · 보리차'], .28, .08, (.75, Y1 - .395, .96), (90, 138, 74), (255, 255, 255), rt, res=(280, 80), emit=0)
    for k in range(2):
        x = 1.15 + k * .4
        rbox(f'basket{k}', (.34, .26, .14), (x, Y1 - .35, .97), mat('PT_Basket', 0xc8a070, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt, .03)
        for s in range(6): rbox(f'snk{k}{s}', (.08, .05, .12), (x - .12 + (s % 3) * .12, Y1 - .4 + (s // 3) * .1, 1.04), mat(f'PT_Snk{s % 4}', (0xe84a2a, 0xf0c020, 0x2a7ad8, 0x40a050)[s % 4], 0, .35, coat=.4), rt, .01, rot=(.3, 0, 0))
    # microwave on the upper end
    mw = node('microwave', rt, (-1.2, Y1 - .35, .9))
    rbox('mw_body', (.5, .38, .3), (0, 0, .15), mat('PT_MW', 0xe8e8e4, .2, .35), mw, .02)
    box('mw_panel', (.12, .01, .24), (.17, -.19, .15), M_blackgloss(), mw)
    mdoor = node('mw_door', mw, (-.25, -.19, 0))
    box('mw_door_g', (.36, .015, .24), (.18, 0, .15), mat('PT_MWGlass', 0x1a1a1a, .2, .1, alpha=.85), mdoor)
    plate = node('mw_plate', mw, (-.05, 0, .02))
    cyl('mw_plate_d', .14, .01, (0, 0, 0), mat('PT_Plate', 0xeef4f4, 0, .05, alpha=.8), plate, 20)
    rbox('mw_lunch', (.16, .12, .05), (0, 0, .01), mat('PT_Lunch', 0xd84a2a, 0, .4), plate, .01)
    mwl = node('mw_light', mw)
    box('mw_light_b', (.34, .3, .02), (-.05, 0, .28), glow('PT_MWLight', 0xffe8a0, 6), mwl)
    # fridge with sticky notes and water purifier
    rbox('fridge', (.7, .7, 1.85), (2.2, Y1 - .4, .925), mat('PT_Fridge', 0xd8dcde, .5, .3), rt, .02)
    stick('fridge_h', (1.88, Y1 - .76, .9), (1.88, Y1 - .76, 1.5), .012, M_satin(), rt, 6)
    for q, txt in enumerate(('우유 제 거예요', '이름 쓰기!', '금요일 비움')):
        sign(f'note{q}', [txt], .12, .12, (2.15 + (q % 2) * .2, Y1 - .757, 1.5 - q * .2), (250, 236, 120), (40, 40, 40), rt, res=(160, 160), fs=18, emit=0)
    wp = node('purifier', rt, (X1 - .35, .3, 0))
    rbox('wp_body', (.35, .4, 1.2), (0, 0, .6), mat('PT_WP', 0xf4f4f2, 0, .3, coat=.5), wp, .04)
    box('wp_nozzle', (.08, .06, .04), (-.18, 0, .92), M_chrome(), wp)
    box('wp_tray', (.12, .2, .02), (-.2, 0, .55), M_satin(), wp)
    stream = node('wp_stream', wp, (-.2, 0, .9))
    cyl('wp_stream_s', .006, .32, (0, 0, -.32), mat('PT_Water', 0xd8ecf8, 0, .05, alpha=.6, coat=1), stream, 6)
    cyl('wp_cup', .035, .09, (-.2, 0, .56), mat('PT_PaperCup', 0xf4f0e8, 0, .6), wp, 14)
    for k, (c, lb) in enumerate(((0x2a7ad8, '플라스틱'), (0x40a050, '캔 · 유리'), (0x8a8a8a, '일반'))):
        rbox(f'bin{k}', (.32, .32, .6), (X1 - .3, -1.0 - k * .38, .3), mat(f'PT_Bin{k}', c, 0, .4), rt, .03)
        sign(f'bin{k}_l', [lb], .26, .07, (X1 - .475, -1.0 - k * .38, .5), (255, 255, 255), (30, 30, 30), rt, rot=(0, 0, -PI / 2), res=(260, 70), emit=0)
    # high table, stools and notice board
    cyl('ht_top', .38, .04, (-.3, -.8, 1.05), mat('PT_HT', 0xffffff, 0, .4, tex='wood_oak_col.jpg', coat=.3), rt, 32)
    cyl('ht_post', .04, 1.05, (-.3, -.8, 0), M_satin(), rt, 12); cyl('ht_foot', .25, .02, (-.3, -.8, 0), M_satin(), rt, 24)
    for k, a in enumerate((.4, 2.6)):
        x, y = -.3 + math.cos(a) * .6, -.8 + math.sin(a) * .6
        cyl(f'stool{k}_seat', .17, .05, (x, y, .72), mat('PT_Stool', 0x2a2a2c, 0, .5), rt, 20)
        cyl(f'stool{k}_post', .025, .72, (x, y, 0), M_chrome(), rt, 10); torus(f'stool{k}_ring', .14, .01, (x, y, .3), M_chrome(), rt, 20, 6)
    for q in range(2): cyl(f'tbl_cup{q}', .04, .1, (-.4 + q * .25, -.8 + q * .1, 1.07), mat('PT_PaperCup', 0xf4f0e8, 0, .6), rt, 14)
    sign('pt_notice', ['탕비실 이용 수칙', '1. 쓴 컵은 바로 씻어 주세요', '2. 냉장고 음식에 이름 쓰기', '3. 금요일 오후 냉장고 비움', '- 총무팀'], .9, 1.1, (1.0, Y0 + .07, 1.5), (250, 250, 246), (30, 40, 70), rt, rot=(0, 0, PI), res=(540, 660), fs=36, emit=0)
    plant('pt_plant', rt, (X0 + .35, -1.85, 0), .9)
    lights = node('lights', rt)
    for x in (-1.5, 1.5):
        for y in (-1.0, 1.0): box(f'cl{x}{y}', (1.2, .6, .03), (x, y, H - .03), glow('PT_Panel', 0xfffaf2, 8), lights)
    box('undercab', (4.0, .05, .02), (-.6, Y1 - .4, 1.59), glow('PT_Under', 0xfff0d8, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    pour.scale = OFF; fill.scale = OFF
    clip(pour, 'coffee', 'scale', [(0, OFF), (.4, OFF), (.5, (1, 1, 1)), (2.6, (1, 1, 1)), (2.7, OFF), (D_, OFF2)])
    clip(fill, 'coffee', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, .05)), (2.6, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(plate, 'microwave', 'rotation_euler', [(0, (0, 0, 0)), (2.8, (0, 0, 2 * PI)), (D_, (0, 0, 2 * PI))], linear=True)
    mwl.scale = OFF
    clip(mwl, 'microwave', 'scale', [(0, OFF), (.05, (1, 1, 1)), (2.8, (1, 1, 1)), (2.85, OFF), (D_, OFF2)])
    clip(mdoor, 'microwave', 'rotation_euler', [(0, (0, 0, 0)), (3.0, (0, 0, 0)), (3.5, (0, 0, -1.4)), (D_, (0, 0, -1.4))])
    stream.scale = OFF
    clip(stream, 'water', 'scale', [(0, OFF), (.4, OFF), (.5, (1, 1, 1)), (2.4, (1, 1, 1)), (2.5, OFF), (D_, OFF2)])
    return rt

def facade_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(150, 156, 162))
    for y in range(0, H_, 128):
        d.rectangle([0, y, W, y + 18], fill=(196, 200, 204))
        for x in range(0, W, 128): d.rectangle([x + 10, y + 26, x + 118, y + 120], fill=(70, 92, 112)); d.line([(x + 64, y + 26), (x + 64, y + 120)], fill=(150, 156, 162), width=3)

def smoking_booth(rt):
    rr = random.Random(43)
    uv_box(box('ground', (10, 7, .1), (0, 0, -.05), mat('SB_Pave', 0xffffff, 0, .85, tex=_tex('sb_pave.jpg', (512, 512), tile_tex((176, 170, 160), (140, 134, 124), 4)), ntex='concrete_nrm.jpg', nstr=.8), rt), 1.2)
    # tower facade behind
    fm = mat('SB_Facade', 0xffffff, 0, .5, tex=_tex('sb_facade.jpg', (512, 512), facade_fn), coat=.4)
    uv_box(box('facade', (10, .4, 9), (0, 3.7, 4.5), fm, rt), 3.0)
    box('facade_base', (10, .42, 1.0), (0, 3.7, .5), mat('SB_Stone', 0x5a5a5c, 0, .6, tex='concrete_col.jpg', coat=.3), rt)
    box('exit_door', (1.2, .05, 2.2), (-3.2, 3.48, 1.1), mat('SB_ExitDoor', 0x6a7078, .5, .4), rt)
    stick('exit_bar', (-3.7, 3.43, 1.0), (-2.7, 3.43, 1.0), .02, M_satin(), rt, 6)
    box('exit_sign', (.4, .02, .15), (-3.2, 3.46, 2.4), glow('SB_Exit', 0x30e060, 6), rt)
    sign('sb_tower', ['KURO 타워 · 후문'], 1.6, .3, (-3.2, 3.47, 2.8), (40, 44, 54), (255, 255, 255), rt, res=(800, 150), emit=0)
    # glass booth
    bx, by = 1.0, .8
    fr = mat('SB_Frame', 0x2a2a2c, .6, .4); gl = mat('SB_Glass', 0xd8e4ea, 0, .05, transm=.9, alpha=.22, double=True)
    booth = node('booth', rt, (bx, by, 0))
    W_, D2, HH = 3.2, 2.2, 2.5
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'bt_post{sx}{sy}', (.08, .08, HH), (sx * W_ / 2, sy * D2 / 2, HH / 2), fr, booth)
    box('bt_glass_b', (W_, .02, HH - .2), (0, D2 / 2, HH / 2), gl, booth)
    box('bt_glass_l', (.02, D2, HH - .2), (-W_ / 2, 0, HH / 2), gl, booth)
    box('bt_glass_r', (.02, D2, HH - .2), (W_ / 2, 0, HH / 2), gl, booth)
    box('bt_glass_f', (W_ - 1.2, .02, HH - .2), (.6, -D2 / 2, HH / 2), gl, booth)
    box('bt_rail_t', (W_ + .1, D2 + .1, .1), (0, 0, HH), fr, booth)
    box('bt_roof', (W_ + .3, D2 + .3, .08), (0, 0, HH + .09), mat('SB_Roof', 0x8a9096, .5, .4), booth)
    box('bt_floor', (W_, D2, .06), (0, 0, .03), mat('SB_BFloor', 0x4a4a4c, 0, .7), booth)
    sign('bt_label', ['흡연부스 SMOKING AREA', '부스 밖 흡연 금지 · 꽁초는 재떨이에'], 2.0, .35, (.6, -D2 / 2 - .015, 2.15), (30, 30, 34), (255, 210, 60), booth, res=(1100, 190), emit=.3)
    dr = node('bt_door', booth, (-W_ / 2 + .6, -D2 / 2 - .03, 0))
    box('bt_door_g', (1.15, .02, HH - .2), (0, 0, HH / 2), gl, dr)
    box('bt_door_f', (1.15, .04, .06), (0, 0, HH - .12), fr, dr)
    stick('bt_door_h', (.45, -.03, .9), (.45, -.03, 1.3), .012, M_satin(), dr, 6)
    vent = node('bt_vent', booth, (0, 0, HH + .14))
    cyl('vent_hood', .35, .18, (0, 0, HH + .13), mat('SB_Vent', 0xb8bcc0, .7, .4), booth, 20)
    vent.location.z = HH + .33
    for q in range(4): rbox(f'vent_blade{q}', (.28, .08, .01), (math.cos(q * PI / 2) * .15, math.sin(q * PI / 2) * .15, 0), M_satin(), vent, .005, rot=(.4, 0, q * PI / 2))
    cyl('vent_cap', .38, .03, (0, 0, HH + .37), mat('SB_Vent', 0xb8bcc0, .7, .4), booth, 20)
    for k, x in enumerate((-.8, .7)):
        a = node(f'ashtray{k}', booth, (x, .3, 0))
        cyl(f'at{k}_base', .2, .03, (0, 0, .06), M_blackmatte(), a, 20)
        cyl(f'at{k}_pole', .07, .8, (0, 0, .09), mat('SB_Steel', 0xc8ccd0, .8, .3), a, 16)
        cyl(f'at{k}_bowl', .14, .08, (0, 0, .89), mat('SB_Steel', 0xc8ccd0, .8, .3), a, 20)
        cyl(f'at{k}_sand', .13, .01, (0, 0, .965), mat('SB_Sand', 0xd8c8a0, 0, .9), a, 20)
        for s in range(7): stick(f'at{k}_butt{s}', (rr.uniform(-.08, .08), rr.uniform(-.08, .08), .975), (rr.uniform(-.08, .08), rr.uniform(-.08, .08), .99), .004, mat('SB_Butt', 0xe8d8b0, 0, .8), a, 4)
    smoke = node('smoke', booth, (-.8, .3, 1.0)); puffs = []
    for q in range(14):
        p_ = node(f'smoke{q}', smoke, (rr.uniform(-.05, .05), rr.uniform(-.05, .05), 0))
        sphere(f'smoke{q}_s', .05, (0, 0, 0), mat('SB_Smoke', 0xd0d4d8, 0, 1, alpha=.18), p_, 10, 6); puffs.append(p_)
    # vending machine, bench, planters, bike rack
    vm = node('vending', rt, (-3.2, 1.6, 0), (0, 0, 0))
    rbox('vm_body', (1.0, .75, 1.85), (0, 0, .925), mat('SB_VM', 0xc82a2a, .2, .4, coat=.5), vm, .03)
    box('vm_window', (.85, .02, .8), (0, -.38, 1.3), mat('SB_VMWin', 0xeef4f8, 0, .05, alpha=.4), vm)
    for i in range(6):
        for j in range(3): cyl(f'vm_can{i}{j}', .03, .1, (-.33 + i * .13, -.34, 1.0 + j * .27), mat(f'SB_Can{(i + j) % 3}', (0x6a3a20, 0x2a2a2a, 0xd8b048)[(i + j) % 3], .7, .3), vm, 12)
    box('vm_slot', (.4, .05, .12), (0, -.38, .35), M_blackmatte(), vm)
    sign('vm_label', ['KURO 캔커피'], .8, .14, (0, -.385, 1.8), (200, 42, 42), (255, 255, 255), vm, res=(600, 105), emit=0)
    vml = node('vm_light', vm)
    box('vm_glow', (.84, .01, .78), (0, -.36, 1.3), glow('SB_VMGlow', 0xfff8f0, 4), vml)
    bn = node('bench', rt, (3.6, -1.6, 0), (0, 0, PI / 2))
    for q in range(4): box(f'bench_slat{q}', (1.6, .08, .04), (0, -.15 + q * .1, .45), mat('SB_Slat', 0x9a7046, 0, .6, tex='wood_pine_col.jpg'), bn)
    for sx in (-1, 1): box(f'bench_leg{sx}', (.06, .4, .45), (sx * .7, 0, .225), fr, bn)
    for k, x in enumerate((-1.6, 3.6)):
        box(f'planter{k}', (1.2, .5, .5), (x, 2.9, .25), mat('SB_Planter', 0x4a4a4c, .2, .5), rt)
        for s in range(5): sphere(f'shrub{k}{s}', .22, (x - .4 + s * .2, 2.9, .6), mat('SB_Shrub', 0x3a6a2a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5), rt, 10, 8)
    for q in range(4): torus(f'bike_rack{q}', .3, .025, (-4.2 + q * .0, -1.5 + q * .55, .3), mat('SB_Steel', 0xc8ccd0, .8, .3), rt, 20, 6, rot=(PI / 2, 0, PI / 2), arc=PI)
    lights = node('lights', rt)
    box('bt_light', (1.2, .3, .02), (bx, by, 2.47), glow('SB_BLight', 0xf8fcff, 10), lights)
    box('wall_lamp', (.4, .15, .08), (-3.2, 3.46, 2.6), glow('SB_WLamp', 0xffd8a0, 14), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    vml.scale = OFF
    clip(vml, 'illuminate', 'scale', [(0, OFF), (.2, OFF), (.25, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(vent, 'vent', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 8 * 2 * PI))], linear=True)
    clip(dr, 'door', 'location', [(0, (-W_ / 2 + .6, -D2 / 2 - .03, 0)), (.5, (-W_ / 2 + .6, -D2 / 2 - .03, 0)), (1.5, (-W_ / 2 + 1.7, -D2 / 2 - .06, 0)), (2.8, (-W_ / 2 + 1.7, -D2 / 2 - .06, 0)), (D_, (-W_ / 2 + .6, -D2 / 2 - .03, 0))])
    for p_ in puffs:
        t0 = rr.uniform(0, 2.2)
        clip(p_, 'smoke', 'scale', [(0, OFF), (t0, OFF), (t0 + .1, (1, 1, 1)), (t0 + 1.7, (4, 4, 3)), (t0 + 1.8, OFF), (D_, OFF2)])
        clip(p_, 'smoke', 'location', [(0, tuple(p_.location)), (t0, tuple(p_.location)), (t0 + 1.8, (p_.location.x + .5 + rr.uniform(0, .3), p_.location.y - .2, 1.5)), (D_, (.6, -.2, 1.5))])
        p_.scale = OFF
    return rt

for f in (pantry, smoking_booth): f.keep_origin = True
ASSETS = {'ka_set_pantry': pantry, 'ka_set_smoking_booth': smoking_booth}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
