"""Sets: a surgery waiting area and a driving-licence test course.
ka_set_surgery_wait: KURO 대학병원 수술실 앞 (10 x 6 m): double doors to the theatre with a red '수술중' light, a
  surgery status board listing patients by masked name, rows of linked waiting chairs, a water cooler, a vending
  machine, a TV, a guardian call display, a hand-sanitiser stand, a nurse window and wall rails.  Clips:
  'illuminate', 'status' (the board updates a row), 'doors' (the theatre doors swing open), 'sign' (the red light
  turns off).
ka_set_driving_test: KURO 운전면허시험장 course (40 x 30 m outdoor): a looped test track with lane lines, a T-turn
  bay and parallel-parking box outlined by poles, a slope with a stop line, a traffic-light junction, cones, a
  control tower booth with loudspeakers, a scoreboard, the start line and white test cars' waiting lane.
  Clips: 'illuminate', 'signal' (the course light cycles), 'board' (the score board flips PASS), 'flag'
  (the start flag waves).
All names fictional; patient names masked (KURO).  run: python3 a_set_surgerywait_drivingtest.py [name ...]"""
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

def status_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 22, 40)); f = ImageFont.truetype(FK, 30)
        d.rectangle([0, 0, W, 64], fill=(30, 70, 140)); d.text((W / 2, 32), '수술 진행 현황', font=ImageFont.truetype(FK, 40), fill=(255, 255, 255), anchor='mm')
        for j, h in enumerate(('환자명', '수술실', '상태')): d.text((60 + j * 300, 90), h, font=f, fill=(160, 190, 230))
        rows = [('김*수', '3번', '수술중', (255, 90, 80)), ('이*영', '5번', '회복중', (120, 220, 255)), ('박*진', '2번', '준비중', (250, 210, 90)), ('최*민', '7번', '수술중', (255, 90, 80)), ('정*희', '1번', '완료', (120, 240, 140))]
        if k == 1: rows[0] = ('김*수', '3번', '회복중', (120, 220, 255))
        for i, (n, r, s, c) in enumerate(rows):
            y = 140 + i * 58; d.line([(30, y - 8), (W - 30, y - 8)], fill=(40, 60, 90), width=2)
            d.text((60, y), n, font=f, fill=(240, 240, 240)); d.text((360, y), r, font=f, fill=(240, 240, 240)); d.text((660, y), s, font=f, fill=c)
    return fn

def surgery_wait(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3, 3, 2.9
    rr = random.Random(190)
    uv_box(box('floor', (10, 6, .04), (0, 0, -.02), mat('SW_Floor', 0xffffff, 0, .2, tex=_tex('sw_floor.jpg', (512, 512), tile_tex((206, 212, 214), (180, 186, 190), 4)), coat=.8), rt), 1.2)
    box('ceiling', (10, 6, .04), (0, 0, H + .02), mat('SW_Ceil', 0xf4f6f6, 0, .9), rt)
    wm = mat('SW_Wall', 0xe8eef0, 0, .6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(3.8, 6.2, 0, 2.3)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.4, 2.0, 0, 2.3)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.14)
    box('wain', (10, .02, .9), (0, Y0 + .075, .45), mat('SW_Wain', 0x8ab0c8, 0, .5), rt)
    for y in (Y0 + .09, ): stick('rail_f', (X0 + .2, y, .9), (X1 - .2, y, .9), .025, M_satin(), rt, 8)
    # theatre doors
    doors = []
    for sx in (-1, 1):
        dg = node(f'or_door{sx}', rt, (sx * 1.2, Y1 - .05, 0))
        box(f'ord{sx}_p', (1.18, .06, 2.28), (-sx * .59, 0, 1.14), mat('SW_Door', 0x9ab8c8, .3, .4), dg)
        box(f'ord{sx}_win', (.3, .065, .4), (-sx * .59, 0, 1.55), mat('SW_DoorWin', 0xdcecf4, 0, .03, alpha=.3), dg)
        box(f'ord{sx}_kick', (1.1, .07, .3), (-sx * .59, 0, .2), M_satin(), dg)
        doors.append((dg, sx))
    box('or_beyond', (2.4, .02, 2.3), (0, Y1 + 1.5, 1.15), mat('SW_Beyond', 0x6a8a9a, 0, .6), rt)
    box('or_beyond_l', (2.4, 1.4, .02), (0, Y1 + .8, 2.3), glow('SW_ORLight', 0xe8f8ff, 6), rt)
    sign('or_label', ['수술실', '관계자 외 출입금지'], 2.0, .45, (0, Y1 - .085, 2.6), (240, 246, 250), (30, 60, 110), rt, res=(800, 180), emit=0)
    lit = node('op_light', rt, (2.0, Y1 - .09, 2.55))
    sign('op_off', ['수술중'], .8, .25, (0, 0, 0), (60, 20, 20), (110, 80, 80), lit, res=(320, 100), emit=0)
    lit_on = node('op_on', lit, (0, -.003, 0)); sign('op_lit', ['수술중'], .8, .25, (0, 0, 0), (220, 20, 20), (255, 255, 255), lit_on, res=(320, 100), emit=4)
    # status board
    box('sb_frame', (2.2, .08, 1.3), (-3.3, Y1 - .11, 1.75), M_blackgloss(), rt)
    boards = [plane_uv(f'sb{k}', 2.1, 1.2, (-3.3, Y1 - .155, 1.75), mat(f'SW_SB{k}', 0xffffff, 0, .3, tex=_tex(f'sw_sb{k}.jpg', (960, 460), status_fn(k)), emit=0xffffff, emit_s=1.3, emit_tex=True), rt) for k in range(2)]
    # chairs
    seat = mat('SW_Seat', 0x3a6aa0, 0, .5, coat=.3)
    for r_ in range(3):
        y = -1.9 + r_ * 1.1
        stick(f'beam{r_}', (-3.6, y, .3), (1.2, y, .3), .03, M_satin(), rt, 6)
        for sx in (-1, 1): box(f'beam{r_}_leg{sx}', (.06, .5, .3), ((-3.4, 1.0)[(sx + 1) // 2], y, .15), M_satin(), rt)
        for q in range(8):
            x = -3.3 + q * .6
            rbox(f'seat{r_}{q}', (.5, .45, .06), (x, y, .45), seat, rt, .02)
            rbox(f'back{r_}{q}', (.5, .06, .45), (x, y + .23, .72), seat, rt, .02, rot=(-.12, 0, 0))
            if rr.random() < .15: rbox(f'bag{r_}{q}', (.3, .15, .25), (x, y, .6), mat(f'SW_Bag{q % 3}', (0x3a2a22, 0xd8c8b0, 0x5a3a5a)[q % 3], 0, .6), rt, .03)
            if rr.random() < .12: cyl(f'cup{r_}{q}', .035, .1, (x + .15, y - .1, .48), mat('SW_Cup', 0xf4f0e8, 0, .5), rt, 12)
    # vending, cooler, TV, guardian display, sanitiser, nurse window
    vm = node('vending', rt, (X1 - .45, -2.2, 0), (0, 0, PI / 2))
    box('vm_body', (.9, .75, 1.85), (0, 0, .925), mat('SW_VM', 0xd8282a, .2, .4), vm)
    box('vm_glass', (.6, .01, 1.0), (-.1, -.38, 1.2), mat('SW_VMGlass', 0xfff4e0, 0, .1, emit=0xfff0d8, emit_s=1.0), vm)
    for lv in range(4):
        for q in range(5): cyl(f'vm_can{lv}{q}', .03, .11, (-.35 + q * .12, -.32, .75 + lv * .25), mat(f'SW_Can{q % 3}', (0x3a8ad8, 0xe8c030, 0x3ab05a)[q % 3], .6, .3), vm, 10)
    rbox('cooler', (.32, .32, 1.05), (X1 - .3, -.9, .525), mat('SW_Cooler', 0xf0f0ee, 0, .3), rt, .03)
    cyl('cooler_bottle', .13, .35, (X1 - .3, -.9, 1.05), mat('SW_Bottle', 0x9ad0f0, 0, .05, alpha=.5), rt, 16)
    box('tv_bez', (1.2, .06, .7), (X0 + .1, 0, 2.0), M_blackgloss(), rt, rot=(0, 0, PI / 2))
    box('tv_scr', (1.12, .005, .62), (X0 + .135, 0, 2.0), glow('SW_TV', 0x6a9ad8, 1.2), rt, rot=(0, 0, PI / 2))
    sign('guardian', ['보호자 호출', '김*수 님 보호자'], 1.2, .4, (X0 + .08, -1.6, 2.1), (20, 30, 50), (255, 220, 100), rt, rot=(0, 0, PI / 2), res=(600, 200), emit=1.5)
    stick('sanit_pole', (X1 - .5, 1.6, 0), (X1 - .5, 1.6, 1.0), .025, M_satin(), rt, 6)
    rbox('sanit', (.12, .12, .2), (X1 - .5, 1.6, 1.1), mat('SW_Sanit', 0xf4f4f0, 0, .3), rt, .02)
    box('nurse_win', (.02, 1.4, .8), (X0 + .075, 1.8, 1.4), mat('SW_DoorWin', 0xdcecf4, 0, .03, alpha=.3), rt)
    box('nurse_ledge', (.3, 1.4, .04), (X0 + .2, 1.8, 1.0), M_walnut(), rt)
    sign('nurse_sign', ['수술 접수'], .7, .18, (X0 + .085, 1.8, 2.0), (30, 60, 110), (255, 255, 255), rt, rot=(0, 0, PI / 2), res=(350, 90), emit=0)
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-1.6, 1.0): box(f'cl{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('SW_Panel', 0xf6fbff, 11), lights)
    lights.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(boards[0], 'status', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    boards[1].scale = OFF
    clip(boards[1], 'status', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for dg, sx in doors:
        clip(dg, 'doors', 'rotation_euler', [(0, (0, 0, 0)), (2.5, (0, 0, 0)), (3.4, (0, 0, sx * 1.3)), (D_, (0, 0, sx * 1.3))])
    clip(lit_on, 'sign', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    return rt

def score_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 10, 12))
        d.text((W / 2, 50), '응시번호 0217', font=ImageFont.truetype(FK, 44), fill=(255, 210, 80), anchor='mm')
        d.text((W / 2, 150), ('점수 85', '합격 PASS')[k], font=ImageFont.truetype(FK, 90), fill=((255, 255, 255), (80, 255, 120))[k], anchor='mm')
    return fn

def driving_test(rt):
    rr = random.Random(1902)
    uv_box(box('grass', (52, 36, .04), (0, 0, -.03), mat('DT_Grass', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg'), rt), 4.0)
    asph = mat('DT_Asph', 0xffffff, 0, .8, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg')
    white = mat('DT_White', 0xf4f4f0, 0, .6); yellow = mat('DT_Yellow', 0xf0c020, 0, .6)
    W_ = 7.0
    for sy in (-1, 1):
        uv_box(box(f'straight{sy}', (20, W_, .03), (0, sy * 10, 0), asph, rt), 4.0)
        for q in range(7): box(f'cl{sy}{q}', (1.6, .12, .004), (-9 + q * 3.0, sy * 10, .017), yellow, rt)
        for e in (-1, 1): box(f'edge{sy}{e}', (20, .12, .004), (0, sy * 10 + e * (W_ / 2 - .2), .017), white, rt)
    for sx in (-1, 1):
        cv = torus(f'curve{sx}', 10.0, 3.5, (sx * 10, 0, 0), asph, rt, 48, 4, arc=PI, a0=-PI / 2 if sx > 0 else PI / 2)
        cv.scale = (1, 1, .004)
        for e, R_ in ((0, 6.7), (1, 13.3)):
            ln = torus(f'curve{sx}_edge{e}', R_, .06, (sx * 10, 0, .016), white, rt, 48, 4, arc=PI, a0=-PI / 2 if sx > 0 else PI / 2)
            ln.scale = (1, 1, .05)
    uv_box(box('infield', (20, 12.6, .03), (0, 0, 0), asph, rt), 4.0)
    # T-turn bay
    for q, (x, y, sx_, sy_) in enumerate(((-8, 0, 5, .12), (-8, 2.5, .12, 5), (-5.5, 2.5, 5, .12), (-10.5, -2.5, .12, 5), (-5.5, -2.5, .12, 5))):
        box(f'tline{q}', (sx_, sy_, .005), (x, y, .018), yellow, rt)
    # parallel parking box with poles
    for q, (x, y, sx_, sy_) in enumerate(((3, -3.5, 7, .12), (3, -1.0, 7, .12), (-.5, -2.25, .12, 2.5), (6.5, -2.25, .12, 2.5))): box(f'pline{q}', (sx_, sy_, .005), (x, y, .018), white, rt)
    for q, (x, y) in enumerate(((-.5, -3.5), (-.5, -1.0), (6.5, -3.5), (6.5, -1.0), (3, -3.5))):
        stick(f'pole{q}', (x, y, 0), (x, y, 1.4), .03, mat('DT_Pole', 0xf0f0ec, 0, .4), rt, 8)
        for z in (.4, .9): cyl(f'pole{q}_band{z}', .033, .15, (x, y, z), mat('DT_Red', 0xd82a1a, 0, .4), rt, 8)
    # slope
    box('slope_up', (6, W_, .6), (8, 10, -.2), asph, rt, rot=(0, -.12, 0))
    box('slope_top', (3, W_, .5), (11.6, 10, .1), asph, rt)
    box('slope_stop', (.35, W_ - .6, .005), (11.0, 10, .36), white, rt)
    sign('slope_sign', ['경사로 정지'], 1.2, .3, (12.5, 13.8, 1.3), (250, 250, 250), (200, 30, 30), rt, res=(480, 120), emit=0)
    stick('slope_sign_p', (12.5, 13.82, 0), (12.5, 13.82, 1.15), .04, M_satin(), rt, 6)
    # junction light
    stick('tl_pole', (-3.5, 13.8, 0), (-3.5, 13.8, 4.0), .08, mat('DT_Pole2', 0x5a5e62, .5, .4), rt, 8)
    tl = node('tlight', rt, (-3.5, 13.6, 3.8))
    box('tl_box', (1.0, .3, .35), (0, 0, 0), M_blackmatte(), tl)
    lamps = []
    for j, col in enumerate((0xff2a1a, 0xffb020, 0x2aff6a)):
        l = node(f'tl_l{j}', tl, (-.32 + j * .32, -.16, 0)); cyl(f'tl_l{j}_s', .11, .02, (0, 0, 0), glow(f'DT_Lamp{j}', col, 25), l, 16, rot=(PI / 2, 0, 0)); lamps.append(l)
    for q in range(16): cyl(f'cone{q}', .15, .6, (rr.uniform(-9, 9), rr.choice((-6.2, 6.2)) + rr.uniform(-.3, .3), 0), mat('DT_Cone', 0xf05a14, 0, .5), rt, 14, r2=.03)
    # control tower
    tw = node('tower', rt, (-16, -15.5, 0), (0, 0, .5))
    uv_box(box('tw_base', (3.0, 3.0, 3.0), (0, 0, 1.5), mat('DT_Tower', 0xe8e4dc, 0, .6, tex='stucco_white_col.jpg'), tw), 1.5)
    box('tw_cab', (3.6, 3.6, 2.0), (0, 0, 4.0), mat('DT_Cab', 0x9ab8d0, .1, .1, alpha=.6, transm=.6), tw)
    box('tw_roof', (4.0, 4.0, .25), (0, 0, 5.1), mat('DT_Roof', 0x2a5a8a, .2, .5), tw)
    sign('tw_sign', ['KURO 운전면허시험장'], 3.4, .45, (0, -1.82, 2.6), (42, 90, 138), (255, 255, 255), tw, res=(1360, 180), emit=.2)
    for sx in (-1, 1): lathe(f'speaker{sx}', [(.05, 0), (.25, .35)], (sx * 1.2, -1.9, 5.3), mat('DT_Horn', 0xd8d8d4, .4, .4), tw, 16, close_top=False)
    sb = node('scoreboard', rt, (-8.0, -4.8, 0), (0, 0, .2))
    for sx in (-1, 1): stick(f'sb_post{sx}', (sx * 1.4, 0, 0), (sx * 1.4, 0, 3.0), .06, M_satin(), sb, 8)
    box('sb_box', (3.2, .25, 1.4), (0, 0, 2.6), M_blackmatte(), sb)
    boards = [plane_uv(f'sb_face{k}', 3.0, 1.2, (0, -.13, 2.6), mat(f'DT_Score{k}', 0xffffff, 0, .3, tex=_tex(f'dt_score{k}.jpg', (720, 240), score_fn(k)), emit=0xffffff, emit_s=1.5, emit_tex=True), sb) for k in range(2)]
    box('start_line', (.5, W_ - .4, .005), (-6, -10, .018), white, rt)
    sign('start_txt', ['출발'], 1.2, .4, (-6, -13.8, 1.5), (250, 250, 250), (30, 30, 30), rt, res=(400, 130), emit=0)
    stick('flag_pole', (-6.8, -13.8, 0), (-6.8, -13.8, 3.0), .03, M_satin(), rt, 6)
    flag = node('flag', rt, (-6.8, -13.8, 2.9))
    plane_uv('flag_s', .8, .5, (.4, 0, -.25), mat('DT_Flag', 0x2a8a3a, 0, .6, double=True), flag)
    # waiting lane with simple test cars
    for k in range(3):
        cg = node(f'test_car{k}', rt, (-1 + k * 5.0, -10, 0), (0, 0, 0))
        rbox(f'car{k}_body', (4.2, 1.75, .7), (0, 0, .55), mat('DT_Car', 0xf4f4f2, .4, .25, coat=1), cg, .15)
        rbox(f'car{k}_cab', (2.2, 1.6, .55), (-.2, 0, 1.15), mat('DT_CarGlass', 0x2a3a4a, .2, .05, coat=1), cg, .15)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(f'car{k}_w{sx}{sy}', .32, .22, (sx * 1.35, sy * .78, .32), M_blackmatte(), cg, 16, rot=(PI / 2, 0, 0))
        rbox(f'car{k}_topsign', (.6, .3, .2), (-.2, 0, 1.52), mat('DT_TopSign', 0xf0c020, 0, .4), cg, .03)
        sign(f'car{k}_no', [f'시험 {k + 1}'], 1.0, .25, (0, -.89, .6), (244, 244, 242), (30, 60, 120), cg, res=(400, 100), emit=0)
    lights = node('lights', rt)
    for q, (x, y) in enumerate(((-12, 14), (0, 14), (12, 14), (-12, -14), (0, -14), (12, -14))):
        stick(f'lp{q}', (x, y, 0), (x, y, 7), .07, mat('DT_Pole2', 0x5a5e62, .5, .4), rt, 8)
        box(f'lph{q}', (.6, .3, .1), (x, y - (.4 if y > 0 else -.4), 7), glow('DT_Street', 0xffe0b0, 30), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for j, l in enumerate(lamps):
        on = ((0, 2.5), (2.5, 3.2), (3.2, 6.0))[(j + 2) % 3]
        ks = [(0, (1, 1, 1) if on[0] == 0 else OFF)]
        if on[0] > 0: ks += [(on[0] - .01, OFF), (on[0], (1, 1, 1))]; l.scale = OFF
        ks += [(on[1], (1, 1, 1)), (on[1] + .01, OFF), (D_, OFF2)] if on[1] < D_ else [(D_, (1, 1, 1))]
        clip(l, 'signal', 'scale', ks)
    clip(boards[0], 'board', 'scale', [(0, (1, 1, 1)), (2.5, (1, 1, 1)), (2.55, OFF), (D_, OFF2)])
    boards[1].scale = OFF
    clip(boards[1], 'board', 'scale', [(0, OFF), (2.5, OFF), (2.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(flag, 'flag', 'rotation_euler', [(t, (0, 0, .35 * math.sin(t * 5))) for t in [i / 10 for i in range(61)]])
    return rt

for f in (surgery_wait, driving_test): f.keep_origin = True
ASSETS = {'ka_set_surgery_wait': surgery_wait, 'ka_set_driving_test': driving_test}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
