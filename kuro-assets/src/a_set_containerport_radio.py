"""Sets: a container port terminal at night, and a radio DJ booth.
ka_set_container_port: KURO 컨테이너 터미널 (80 x 50 m): a quay edge with a moored container ship, two big gantry cranes
  with trolleys and spreaders, stacks of coloured containers in rows, a straddle carrier, a truck with a chassis,
  floodlight masts, bollards and a gatehouse.  Clips: 'illuminate', 'crane' (the trolley runs out and the spreader
  lowers and lifts a box), 'straddle' (the straddle carrier drives along a row), 'beacons' (the warning beacons
  flash), 'water' (the harbour water ripples).
ka_set_radio_booth: KURO FM 라디오 부스 (6 x 5 m): a DJ desk with a mixing console, two boom microphones with pop
  filters and ON AIR light, headphones, a guest seat, a monitor screen with listener messages, acoustic foam walls,
  a glass window to the control room with an engineer's console, a record shelf and a clock.  Clips: 'illuminate',
  'onair' (the ON AIR sign lights), 'faders' (the faders slide), 'meters' (the level meters bounce), 'clock'.
All names fictional.  run: python3 a_set_containerport_radio.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK
from PIL import ImageFont

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def cont_fn(col, txt):
    def fn(im, d):
        W, H_ = im.size; r, g, b = (col >> 16) & 255, (col >> 8) & 255, col & 255
        d.rectangle([0, 0, W, H_], fill=(r, g, b))
        for x in range(0, W, 12): d.line([(x, 0), (x, H_)], fill=(max(0, r - 30), max(0, g - 30), max(0, b - 30)), width=4)
        d.text((W * .08, H_ * .12), txt, fill=(240, 240, 236), font=ImageFont.truetype(FK, 40))
        d.text((W * .08, H_ * .7), 'KRBU 204871 2', fill=(240, 240, 236), font=ImageFont.truetype(FK, 20))
    return fn

CONT = ((0xc83a2a, 'KURO LINE'), (0x2a5aa8, 'BLUWAVE'), (0x3a8a4a, 'VERDE'), (0xe8a020, 'SUNHAUL'), (0x8a8a90, 'KURO LINE'), (0x6a2a6a, 'MAGNA'))

def container(name, parent, loc, rz, k):
    col, txt = CONT[k % len(CONT)]
    m = mat(f'CPT_Cont{k % len(CONT)}', 0xffffff, .4, .45, tex=_tex(f'cpt_cont{k % len(CONT)}.jpg', (512, 128), cont_fn(col, txt)))
    b = box(name, (12.2, 2.44, 2.6), loc, m, parent, rot=(0, 0, rz))
    uv_box(b, 12.2)
    return b

def container_port(rt):
    rr = random.Random(2401)
    uv_box(box('yard', (120, 60, .2), (0, 5, -.1), mat('CPT_Concrete', 0x8a8a86, 0, .8), rt), 6.0)
    for k in range(20): box(f'lane{k}', (.2, 50, .005), (-50 + k * 5.5, 5, .005), mat('CPT_Line', 0xe8d040, 0, .6), rt)
    water = node('water', rt)
    plane_uv('harbour', 300, 120, (0, -82, -1.5), mat('CPT_Water', 0x14242e, .3, .08, coat=1), water, rot=(-PI / 2, 0, 0))
    box('quay_edge', (120, 1.0, 1.6), (0, -25, -.7), mat('CPT_Concrete', 0x8a8a86, 0, .8), rt)
    for k in range(12): cyl(f'bollard{k}', .3, .6, (-50 + k * 9, -24, 0), mat('CPT_Bollard', 0x2a2a2c, .5, .4), rt, 12)
    # ship alongside
    sh = node('ship', rt, (0, -33, -1.5))
    rbox('sh_hull', (110, 14, 10), (0, 0, 3), mat('CPT_Hull', 0x2a3a5a, .3, .5), sh, .8)
    box('sh_red', (110.2, 14.2, 2.2), (0, 0, -.9), mat('CPT_Bottom', 0x8a2a22, .2, .6), sh)
    box('sh_bridge', (10, 12, 14), (42, 0, 15), mat('CPT_White', 0xf0f0ec, .1, .5), sh)
    for k in range(20): box(f'sh_win{k}', (.02, 1.0, .6), (36.98, -5 + k * .5, 20.5), glow('CPT_Win', 0xffe8b0, 3), sh)
    sign('sh_name', ['KURO PIONEER'], 18, 2.5, (-20, -7.02, 5), (42, 58, 90), (240, 240, 236), sh, fs=180, emit=0, res=(1200, 170))
    n = 0
    for c in range(10):
        for r in range(5):
            for t in range(rr.randint(2, 4)):
                container(f'sh_c{c}{r}{t}', sh, (-38 + c * 7.2 if False else -36 + c * 7.6, -5 + r * 2.5, 9.3 + t * 2.6), PI / 2, n); n += 1
    # gantry cranes on the quay
    cranes = []
    for k, x in enumerate((-18, 14)):
        cg = node(f'crane{k}', rt, (x, -20, 0))
        cm = mat('CPT_Crane', 0xd84a2a if k == 0 else 0x2a7ad8, .3, .4)
        for sx in (-1, 1):
            for sy in (-1, 1): box(f'cr{k}_leg{sx}{sy}', (1.0, 1.0, 34), (sx * 9, sy * 8, 17), cm, cg)
            box(f'cr{k}_sill{sx}', (1.2, 18, 1.2), (sx * 9, 0, 2), cm, cg)
            box(f'cr{k}_bogie{sx}', (2.4, 18, .8), (sx * 9, 0, .4), M_blackmatte(), cg)
        box('cr%d_beam' % k, (20, 2.0, 2.2), (0, -14, 35), cm, cg)
        box(f'cr{k}_boom', (3.0, 66, 2.4), (0, -20, 36), cm, cg)
        for sx in (-1, 1): stick(f'cr{k}_stay{sx}', (sx * 1.4, -50, 37), (sx * 1.4, -2, 52), .12, cm, cg, 6)
        box(f'cr{k}_apex', (3, 3, 18), (0, -2, 44), cm, cg)
        box(f'cr{k}_mach', (8, 8, 4), (0, 6, 38), mat('CPT_White', 0xf0f0ec, .1, .5), cg)
        tr = node(f'cr{k}_trolley', cg, (0, 0, 34.6))
        box(f'cr{k}_tbody', (3.4, 3.4, 1.6), (0, 0, 0), mat('CPT_White', 0xf0f0ec, .1, .5), tr)
        box(f'cr{k}_cab', (2.0, 2.0, 1.8), (0, 2, -1.6), mat('CPT_Cab', 0x2a2a2e, .3, .3), tr)
        sp = node(f'cr{k}_spreader', tr, (0, 0, -18))
        for sx in (-1, 1): stick(f'cr{k}_rope{sx}', (sx * .8, 0, 0), (sx * .8, 0, 17.5), .03, M_satin(), sp, 4)
        box(f'cr{k}_spr', (2.5, 12.4, .6), (0, 0, -.3), mat('CPT_Yellow', 0xe8c020, .3, .4), sp, rot=(0, 0, 0))
        box(f'cr{k}_load', (2.44, 12.2, 2.6), (0, 0, -1.9), mat('CPT_Cont0', 0xffffff, .4, .45, tex=_tex('cpt_cont0.jpg', (512, 128), cont_fn(*CONT[0]))), sp) if k == 0 else None
        cranes.append((tr, sp))
    # container stacks in the yard
    for r in range(6):
        for c in range(4):
            for t in range(rr.randint(1, 4)):
                container(f'yd{r}{c}{t}', rt, (-40 + c * 14, -6 + r * 4.0, 1.3 + t * 2.6), 0, r * 7 + c * 3 + t)
    sc = node('straddle', rt, (20, -4, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'sc_leg{sx}{sy}', (.5, .5, 13), (sx * 1.8, sy * 4, 6.5), mat('CPT_Yellow', 0xe8c020, .3, .4), sc)
        box(f'sc_beam{sx}', (.6, 9, .8), (sx * 1.8, 0, 13), mat('CPT_Yellow', 0xe8c020, .3, .4), sc)
        for sy in (-1, 1): torus(f'sc_w{sx}{sy}', .6, .25, (sx * 1.8, sy * 4, .7), M_blackmatte(), sc, 14, 6, rot=(0, PI / 2, 0))
    box('sc_cab', (1.6, 1.6, 1.6), (0, 4, 13.6), mat('CPT_Cab', 0x2a2a2e, .3, .3), sc)
    tk = node('truck', rt, (-8, 16, 0), (0, 0, PI / 2))
    rbox('tk_cab', (2.4, 2.4, 2.8), (0, -5, 1.8), mat('CPT_Truck', 0xf0f0ec, .3, .3, coat=.6), tk, .2)
    box('tk_chassis', (2.4, 12.5, .4), (0, 2.0, 1.1), M_blackmatte(), tk)
    container('tk_box', tk, (0, 2.0, 2.6), PI / 2, 3)
    for sy in (-5, 0, 4, 7):
        for sx in (-1, 1): torus(f'tk_w{sy}{sx}', .5, .2, (sx * 1.1, sy, .5), M_blackmatte(), tk, 14, 6, rot=(0, PI / 2, 0))
    gh = node('gatehouse', rt, (-48, 24, 0))
    box('gh_b', (5, 4, 3), (0, 0, 1.5), mat('CPT_White', 0xf0f0ec, .1, .5), gh)
    box('gh_win', (4, .05, 1.2), (0, -2.02, 1.8), glow('CPT_Win', 0xffe8b0, 3), gh)
    sign('gh_sign', ['KURO 컨테이너 터미널  GATE 2'], 6, .7, (0, -2.05, 3.4), (30, 60, 110), (255, 255, 255), gh, fs=80, emit=.4, res=(1000, 110))
    beacons = []
    for k, (x, y, z) in enumerate(((-18, -20, 38.5), (14, -20, 38.5), (20, -4, 14.6), (-18, -54, 37.5), (14, -54, 37.5))):
        b = node(f'beacon{k}', rt, (x, y, z))
        sphere(f'bc{k}', .3, (0, 0, 0), glow('CPT_Beacon', 0xff6010 if k < 3 else 0xff1010, 40), b, 8, 6)
        beacons.append(b)
    lights = node('lights', rt)
    for k in range(5):
        x = -44 + k * 22
        stick(f'mast{k}', (x, 25, 0), (x, 25, 30), .5, M_satin(), rt, 8)
        for j in range(3): box(f'flood{k}{j}', (1.4, .4, .8), (x - 1.6 + j * 1.6, 24.6, 30.4), glow('CPT_Flood', 0xffe2b0, 16), lights)
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    tr, sp = cranes[0]
    clip(tr, 'crane', 'location', [(0, (0, 0, 34.6)), (.5, (0, 0, 34.6)), (2.5, (0, -14, 34.6)), (5.5, (0, -14, 34.6)), (7.5, (0, 0, 34.6)), (D_, (0, 0, 34.6))])
    clip(sp, 'crane', 'location', [(0, (0, 0, -18)), (2.5, (0, 0, -18)), (3.5, (0, 0, -23)), (4.5, (0, 0, -23)), (5.5, (0, 0, -16)), (D_, (0, 0, -16))])
    clip(sc, 'straddle', 'location', [(0, (20, -4, 0)), (.5, (20, -4, 0)), (6.0, (20, 18, 0)), (D_, (20, 18, 0))])
    for i, b in enumerate(beacons): clip(b, 'beacons', 'scale', [k for t in range(8) for k in ((t + i * .15, (1, 1, 1)), (t + i * .15 + .3, (1, 1, 1)), (t + i * .15 + .32, OFF), (t + i * .15 + .98, OFF))], linear=True)
    clip(water, 'water', 'location', [(t / 10, (0, .2 * math.sin(t / 10), .05 * math.sin(t / 10 * 2))) for t in range(81)])
    return rt

def foam_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(40, 40, 46))
    for y in range(0, H_, 64):
        for x in range(0, W, 64):
            flip = ((x + y) // 64) % 2
            for k in range(6):
                if flip: d.line([(x + k * 11, y), (x + k * 11, y + 62)], fill=(58, 58, 66), width=5)
                else: d.line([(x, y + k * 11), (x + 62, y + k * 11)], fill=(58, 58, 66), width=5)

def msg_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(16, 20, 32))
    f = ImageFont.truetype(FK, 24); fb = ImageFont.truetype(FK, 30)
    d.text((16, 12), 'KURO FM 89.7  밤의 라디오 · 실시간 문자', fill=(255, 200, 90), font=fb)
    msgs = ['#3412  퇴근길에 듣고 있어요. 오늘 노래 너무 좋네요', '#7720  신청곡 하나만 틀어 주세요!', '#1058  야근 중인데 덕분에 힘나요',
            '#5591  사연 보냅니다. 내일 면접 잘 보게 응원해 주세요', '#0806  비 오는 날엔 이 프로가 최고예요']
    for i, m in enumerate(msgs): d.text((16, 66 + i * 44), m, fill=(220, 230, 240), font=f)

def radio_booth(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.7
    rr = random.Random(2402)
    uv_box(box('floor', (6, 5, .04), (0, 0, -.02), mat('RDO_Carpet', 0x2a2a34, 0, .95), rt), 1.0)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('RDO_Ceil', 0x4a4a54, 0, .9), rt)
    fm = mat('RDO_Foam', 0xffffff, 0, .95, tex=_tex('rdo_foam.jpg', (512, 512), foam_fn))
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), [(1.0, 5.0, .9, 2.3)]), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), [(.6, 1.6, 0, 2.2)]), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=mat('RDO_Wall', 0x5a5a66, 0, .9), t=.15)
    for nm, (x, y, rz, w) in (('fm_s', (0, Y0 + .09, PI, 5.6)), ('fm_e', (X1 - .09, 0, -PI / 2, 4.6))):
        plane_uv(nm, w, 2.4, (x, y, 1.3), fm, rt, rot=(0, 0, rz))
    box('window', (4.0, .03, 1.4), (0, Y1, 1.6), mat('RDO_Glass', 0xb8c8d8, 0, .03, alpha=.15), rt)
    cr = node('control', rt, (0, Y1 + 1.6, 0))
    box('cr_floor', (6, 3, .02), (0, .5, .0), mat('RDO_Carpet', 0x2a2a34, 0, .95), cr)
    box('cr_back', (6, .1, 2.7), (0, 2, 1.35), mat('RDO_Wall', 0x3a3a44, 0, .9), cr)
    box('cr_desk', (4, 1.0, .8), (0, .2, .4), M_blackmatte(), cr)
    box('cr_console', (3.4, .7, .1), (0, .1, .85), M_blackgloss(), cr, rot=(-.2, 0, 0))
    for k in range(3): box(f'cr_mon{k}', (.7, .04, .42), (-1.0 + k * 1.0, .6, 1.25), glow('RDO_Mon', 0x6aa8e8, 1.5), cr)
    box('cr_light', (2, .3, .03), (0, .5, 2.65), glow('RDO_CRL', 0xf0f0ff, 4), cr)
    # DJ desk
    dk = node('desk', rt, (0, .6, 0))
    rbox('dk_top', (3.2, 1.4, .06), (0, 0, .76), M_walnut(), dk, .03)
    box('dk_b', (3.0, .4, .72), (0, .45, .36), M_blackmatte(), dk)
    box('console', (1.2, .5, .08), (0, .25, .82), M_blackgloss(), dk, rot=(-.15, 0, 0))
    faders = []
    for k in range(8):
        box(f'slot{k}', (.012, .2, .004), (-.45 + k * .13, .25, .868), M_blackmatte(), dk, rot=(-.15, 0, 0))
        fd = node(f'fader{k}', dk, (-.45 + k * .13, .25, .872))
        box(f'fd{k}', (.035, .025, .02), (0, 0, 0), mat('RDO_Fader', (0xf0f0f0, 0xe83030)[k == 0], 0, .4), fd)
        faders.append(fd)
    meters = []
    for k in range(4):
        mg = node(f'meter{k}', dk, (-.55 + k * .05, .5, .87))
        box(f'mt{k}', (.025, .015, .15), (0, 0, .075), glow('RDO_Meter', 0x40e060, 6), mg)
        meters.append(mg)
    for sx in (-1, 1):
        mic = node(f'mic{sx}', dk, (sx * .8, .1, .8))
        stick(f'mic{sx}_post', (0, .5, 0), (0, .5, .4), .015, M_blackmatte(), mic, 6)
        stick(f'mic{sx}_arm', (0, .5, .4), (0, -.1, .55), .012, M_blackmatte(), mic, 6)
        rbox(f'mic{sx}_body', (.07, .14, .07), (0, -.18, .53), M_satin(), mic, .03)
        torus(f'mic{sx}_pop', .07, .005, (0, -.3, .53), M_blackmatte(), mic, 16, 4, rot=(PI / 2, 0, 0))
        cyl(f'mic{sx}_popm', .07, .002, (0, -.3, .53), mat('RDO_Pop', 0x1a1a1e, 0, .9, alpha=.5), mic, 16, rot=(PI / 2, 0, 0))
        hp = node(f'hp{sx}', dk, (sx * .8, -.35, .79))
        torus(f'hp{sx}_band', .09, .01, (0, 0, .09), M_blackmatte(), hp, 16, 4, arc=PI, rot=(PI / 2, 0, 0))
        for s in (-1, 1): cyl(f'hp{sx}_cup{s}', .045, .03, (s * .09, 0, .0), M_blackmatte(), hp, 14, rot=(0, PI / 2, 0))
        ch = node(f'chair{sx}', rt, (sx * .8, -.4, 0))
        rbox(f'ch{sx}_s', (.5, .5, .1), (0, 0, .5), M_blackmatte(), ch, .04)
        rbox(f'ch{sx}_b', (.48, .08, .55), (0, -.27, .85), M_blackmatte(), ch, .04)
        stick(f'ch{sx}_p', (0, 0, .1), (0, 0, .5), .025, M_satin(), ch, 6)
        for j in range(5): stick(f'ch{sx}_l{j}', (0, 0, .08), (.28 * math.cos(j * 1.256), .28 * math.sin(j * 1.256), .03), .015, M_satin(), ch, 4)
    box('laptop', (.34, .24, .015), (.25, .1, .79), M_satin(), dk)
    plane_uv('msgscreen', 1.4, .8, (-1.9, Y1 - .12, 1.2), mat('RDO_Msg', 0xffffff, 0, .4, tex=_tex('rdo_msg.jpg', (700, 400), msg_fn), emit=0xffffff, emit_tex=True, emit_s=1.0), rt) if False else None
    ms = node('msgmon', rt, (-1.9, -.1, .79), (0, 0, .5))
    stick('ms_stand', (0, 0, 0), (0, 0, .25), .02, M_blackmatte(), ms, 5)
    box('ms_frame', (.62, .03, .38), (0, 0, .45), M_blackmatte(), ms)
    plane_uv('ms_screen', .58, .34, (0, -.02, .45), mat('RDO_Msg', 0xffffff, 0, .4, tex=_tex('rdo_msg.jpg', (700, 400), msg_fn), emit=0xffffff, emit_tex=True, emit_s=1.0), ms)
    oa = node('onair', rt, (1.6, Y0 + .1, 2.3))
    box('oa_box', (.9, .1, .3), (0, 0, 0), M_blackmatte(), oa)
    oal = node('oa_light', oa)
    sign('oa_sign', ['ON AIR'], .82, .24, (0, -.06, 0), (200, 20, 20), (255, 240, 240), oal, rot=(0, 0, PI), fs=100, emit=4, res=(400, 120))
    oal.scale = OFF
    sign('station', ['KURO FM 89.7'], 1.6, .4, (-1.2, Y0 + .1, 2.3), (30, 30, 36), (255, 200, 90), rt, rot=(0, 0, PI), fs=80, emit=.8, res=(600, 150))
    shf = node('records', rt, (X0 + .3, -1.2, 0), (0, 0, PI / 2))
    for z in (.3, .7, 1.1, 1.5): box(f'rs_{z}', (1.6, .35, .03), (0, 0, z), M_walnut(), shf)
    for z in (.3, .7, 1.1, 1.5):
        for j in range(30): box(f'rec{z}{j}', (.01, .31, .31), (-.75 + j * .05, 0, z + .17), mat(f'RDO_Rec{j % 5}', (0x1a1a1c, 0xd84a2a, 0x2a8ad8, 0xf0d040, 0x3ac86a)[j % 5], 0, .6), shf)
    clk = node('clock', rt, (X1 - .1, 1.0, 2.1), (0, 0, -PI / 2))
    cyl('clk_face', .18, .03, (0, 0, 0), mat('RDO_Clock', 0x101014, 0, .4), clk, 24, rot=(PI / 2, 0, 0))
    for k in range(12): box(f'clk_m{k}', (.01, .005, .02), (.15 * math.sin(k * PI / 6), -.03, .15 * math.cos(k * PI / 6)), glow('RDO_ClkM', 0xff3020, 5), clk, rot=(0, k * PI / 6, 0))
    hand = node('clk_hand', clk, (0, -.035, 0))
    box('clk_sec', (.006, .004, .15), (0, 0, .07), glow('RDO_ClkM', 0xff3020, 5), hand)
    lights = node('lights', rt)
    for k in range(3): box(f'spot{k}', (.25, .25, .03), (-1 + k, .2, H - .03), glow('RDO_Spot', 0xffe8c8, 40), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(oal, 'onair', 'scale', [(0, OFF), (.6, OFF), (.62, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, fd in enumerate(faders):
        x0, y0, z0 = fd.location
        clip(fd, 'faders', 'location', [(0, (x0, y0 + .08, z0)), (.6 + i * .1, (x0, y0 + .08, z0)), (1.2 + i * .1, (x0, y0 - .04 + .03 * (i % 3), z0)), (D_, (x0, y0 - .04 + .03 * (i % 3), z0))])
    for i, mg in enumerate(meters): clip(mg, 'meters', 'scale', [(t / 20, (1, 1, .2 + .8 * abs(math.sin(t / 20 * 7 + i * 1.3)))) for t in range(121)])
    clip(hand, 'clock', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, D_ / 60 * 2 * PI, 0))], linear=True)
    return rt

for f in (container_port, radio_booth): f.keep_origin = True
ASSETS = {'ka_set_container_port': container_port, 'ka_set_radio_booth': radio_booth}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
