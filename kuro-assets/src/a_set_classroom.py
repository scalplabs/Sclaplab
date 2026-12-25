"""Walk-in set: Korean high-school classroom with its corridor (classroom about 9 x 7.5 m), built to walk through with a camera.
Green chalkboard with chalk writing and a wall TV, teacher's platform and lectern, 30 student desks and chairs with bags and books,
window wall with blinds onto the schoolyard, back-wall lockers and a notice board, class sign at the door, corridor with windows
and a water fountain, fluorescent lights, wall clock and speaker.
Clips: 'illuminate' (lights flicker on), 'open' (front sliding door opens), 'wind' (blinds sway).  Faces -y (window wall).
All names fictional (KURO).  run: python3 a_set_classroom.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, M_glasw, M_frame, plant

PI = math.pi
H = 3.0
X0, X1, Y0, Y1 = -4.5, 4.5, -3.75, 3.75     # classroom; corridor y 3.75 .. 6.25
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def M_wall(): return mat('CL_Wall', 0xf0ede4, 0, .8)
def M_wains(): return mat('CL_Wainscot', 0xffffff, 0, .5, tex='wood_pine_col.jpg')
def M_floor(): return mat('CL_Floor', 0xffffff, 0, .4, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4, coat=.2)
def M_desk(): return mat('CL_DeskTop', 0xffffff, 0, .45, tex='wood_pine_col.jpg')
def M_steel(): return mat('CL_Steel', 0x8a8e92, .6, .4)
def M_tube(): return mat('CL_Tube', 0xf4f8ff, 0, .2, emit=0xf0f6ff, emit_s=9)

def board_tex(im, d):
    W, Hh = im.size; d.rectangle([0, 0, W, Hh], fill=(34, 78, 58)); r = random.Random(4)
    for i in range(400):
        x, y = r.randint(0, W), r.randint(0, Hh); d.point((x, y), fill=(60, 100, 80))
    d.text((80, 70), '수학 II  —  미분', font=ImageFont.truetype(FK, 64), fill=(245, 245, 235))
    d.text((80, 190), "f(x) = x³ − 3x² + 2", font=ImageFont.truetype(FB, 56), fill=(245, 245, 235))
    d.text((80, 290), "f'(x) = 3x² − 6x", font=ImageFont.truetype(FB, 56), fill=(245, 245, 235))
    d.text((80, 390), "f'(x) = 0  →  x = 0, 2", font=ImageFont.truetype(FB, 56), fill=(255, 230, 120))
    pts = [(1500 + i * 8, 520 - ((i - 40) ** 3 - 3 * 12 * (i - 40) ** 2) / 900) for i in range(0, 90)]
    d.line([(1300, 520), (2200, 520)], fill=(220, 220, 210), width=4); d.line([(1700, 150), (1700, 800)], fill=(220, 220, 210), width=4)
    d.line([p for p in pts if 120 < p[1] < 820], fill=(255, 160, 160), width=6)
    d.text((W - 320, Hh - 90), '12월 26일 (금)', font=ImageFont.truetype(FK, 44), fill=(245, 245, 235))
    d.text((W - 320, Hh - 150), '주번: 김민수', font=ImageFont.truetype(FK, 40), fill=(245, 245, 235))

def notice_tex(im, d):
    W, Hh = im.size; d.rectangle([0, 0, W, Hh], fill=(196, 160, 110)); r = random.Random(9)
    for i in range(9):
        x, y = 30 + (i % 3) * 300, 30 + (i // 3) * 250; c = r.choice([(255, 255, 250), (255, 240, 200), (220, 240, 255), (255, 220, 220)])
        d.rectangle([x, y, x + 260, y + 210], fill=c)
        d.text((x + 130, y + 30), ['급식표', '시간표', '공지', '동아리', '수행평가', '진로', '방과후', '청소당번', '학급규칙'][i], font=ImageFont.truetype(FK, 34), fill=(40, 40, 40), anchor='mm')
        for k in range(5): d.line([(x + 20, y + 70 + k * 26), (x + 240 - r.randint(0, 80), y + 70 + k * 26)], fill=(120, 120, 120), width=4)
        d.ellipse([x + 120, y - 6, x + 140, y + 14], fill=(220, 40, 40))

def student_desk(name, rt, loc, r):
    g = node(name, rt, loc, (0, 0, r.uniform(-.04, .04)))
    rbox(f'{name}_top', (.65, .48, .025), (0, 0, .72), M_desk(), g, .006)
    box(f'{name}_shelf', (.6, .38, .015), (0, .02, .6), M_steel(), g)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_leg{sx}{sy}', (sx * .29, sy * .2, 0), (sx * .29, sy * .2, .71), .012, M_steel(), g, 6)
    ch = node(f'{name}_chair', g, (r.uniform(-.05, .05), -.5 + r.uniform(-.06, .06), 0), (0, 0, r.uniform(-.15, .15)))
    rbox(f'{name}_seat', (.4, .38, .02), (0, 0, .43), M_desk(), ch, .006)
    rbox(f'{name}_back', (.38, .02, .22), (0, -.19, .72), M_desk(), ch, .006, rot=(.1, 0, 0))
    for sx in (-1, 1):
        stick(f'{name}_cl{sx}a', (sx * .18, .17, 0), (sx * .18, .17, .42), .01, M_steel(), ch, 6)
        stick(f'{name}_cl{sx}b', (sx * .18, -.17, 0), (sx * .18, -.19, .82), .01, M_steel(), ch, 6)
    if r.random() < .6:
        col = r.choice([0x2a2a2e, 0x2a4a8a, 0x8a2a3a, 0x3a5a3a, 0xd8d0c0])
        sculpt(f'{name}_bag', [E((.34, -.05, .5), 1, (.05, .16, .2))], g, mat(f'CL_Bag{col:06x}', col, 0, .7), res=.012)
    for k in range(r.randint(0, 3)):
        col = r.choice([0x2a5ac8, 0xc82a2a, 0xe8c030, 0x3a8a4a, 0xf4f4f0])
        rbox(f'{name}_book{k}', (.19, .26, .015 + k * .003), (r.uniform(-.15, .15), r.uniform(-.05, .08), .735 + k * .02), mat(f'CL_Book{col:06x}', col, 0, .6), g, .003, rot=(0, 0, r.uniform(-.4, .4)))
    if r.random() < .3: stick(f'{name}_pen', (-.1, -.1, .736), (.04, -.12, .736), .004, M_blackmatte(), g, 6)
    return g

def classroom(rt):
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), M_floor(), rt)
    box('floor_corr', (X1 - X0, 2.5, .04), (0, 5.0, -.02), mat('CL_CorrFloor', 0xffffff, 0, .3, tex='tile_checker_col.jpg', coat=.3), rt)
    box('ceiling', (X1 - X0, 10.0, .04), (0, 1.25, H + .02), mat('CL_Ceil', 0xf4f4f0, 0, .9, tex='concrete_col.jpg'), rt)
    # walls
    wall('w_left', (X0, Y0), (X0, 6.25), rt, z1=H, m=M_wall())         # front (blackboard) wall continues along the corridor
    wall('w_right', (X1, Y0), (X1, 6.25), rt, z1=H, m=M_wall())
    wall('w_corr', (X0, Y1), (X1, Y1), rt, [(.4, 1.4, 0, 2.15), (2.6, 6.4, 1.5, 2.6), (7.6, 8.6, 0, 2.15)], z1=H, m=M_wall())
    window_wall(rt, X0 + 2.6, X0 + 6.4, Y1, 1.5, 2.6, 4, 'corr_inner_win')
    wall('w_corr_out', (X0, 6.25), (X1, 6.25), rt, [(.8, 8.2, 1.0, 2.5)], z1=H, m=M_wall())
    window_wall(rt, X0 + .8, X0 + 8.2, 6.25, 1.0, 2.5, 6, 'corr_win')
    box('w_front_low', (X1 - X0, .12, .9), (0, Y0, .45), M_wall(), rt)
    box('w_front_top', (X1 - X0, .12, .3), (0, Y0, H - .15), M_wall(), rt)
    window_wall(rt, X0 + .06, X1 - .06, Y0, .92, H - .32, 6, 'win')
    for side, x in ((-1, X0 + .065), (1, X1 - .065)): box(f'wainscot{side}', (.02, Y1 - Y0, 1.0), (x, 0, .5), M_wains(), rt)
    box('wainscot_back', (X1 - X0, .02, 1.0), (0, Y1 - .065, .5), M_wains(), rt)
    # schoolyard backdrop
    plane_uv('yard', 30, 10, (0, Y0 - 9, 4.0), mat('CL_Yard', 0xffffff, 0, 1, tex=_tex('cl_yard.jpg', (1800, 600), lambda im, d: ([d.line([(0, y), (1800, y)], fill=(int(160 + 50 * y / 600), int(200 + 30 * y / 600), int(235 + 10 * y / 600))) for y in range(330)], d.rectangle([0, 330, 1800, 600], fill=(196, 160, 110)), [d.ellipse([x - 60, 200, x + 60, 340], fill=(70, 130, 60)) for x in range(40, 1800, 160)], d.rectangle([700, 380, 1100, 420], fill=(240, 240, 240)))), emit_tex=True, emit=0xffffff, emit_s=1.0), rt)
    # blinds on the windows
    blinds = node('blinds', rt, (0, Y0 + .12, H - .34))
    bm_ = mat('CL_Blind', 0xece6d8, 0, .7, double=True)
    for k in range(6):
        x = X0 + .06 + (k + .5) * (X1 - X0 - .12) / 6
        for j in range(10): box(f'slat{k}_{j}', ((X1 - X0) / 6 - .1, .05, .006), (x, 0, -j * .055), bm_, blinds, rot=(.5, 0, 0))
    # chalkboard wall (left = front of class, x = X0)
    box('board_frame', (.04, 4.2, 1.3), (X0 + .08, 0, 1.55), mat('CL_BoardFrame', 0x8a8e92, .6, .4), rt)
    plane_uv('board', 4.1, 1.22, (X0 + .102, 0, 1.55), mat('CL_Chalkboard', 0xffffff, 0, .85, tex=_tex('cl_board.jpg', (2460, 732), board_tex)), rt, rot=(0, 0, -PI / 2))
    box('chalk_tray', (.08, 4.2, .03), (X0 + .13, 0, .9), mat('CL_BoardFrame', 0x8a8e92, .6, .4), rt)
    for k, c in enumerate((0xf8f8f4, 0xf8e060, 0xf8a0a0)): stick(f'chalk{k}', (X0 + .13, -1.5 + k * .1, .92), (X0 + .13, -1.42 + k * .1, .92), .006, mat(f'CL_Chalk{k}', c, 0, .9), rt, 6)
    rbox('eraser', (.06, .14, .04), (X0 + .13, -1.0, .935), mat('CL_Eraser', 0x2a3a6a, 0, .8), rt, .008)
    tv = node('tv', rt, (X0 + .1, 2.9, 2.1))
    rbox('tv_body', (.05, 1.2, .7), (0, 0, 0), M_blackgloss(), tv, .008)
    plane_uv('tv_scr', 1.16, .66, (.027, 0, 0), mat('CL_TvScr', 0xffffff, 0, .2, tex=_tex('cl_tv.jpg', (640, 360), lambda im, d: (d.rectangle([0, 0, 640, 360], fill=(20, 60, 120)), d.text((320, 180), 'KURO 고등학교', font=ImageFont.truetype(FK, 56), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.2), tv, rot=(0, 0, -PI / 2))
    cyl('clock', .17, .03, (X0 + .07, -2.7, 2.5), mat('CL_Clock', 0xffffff, 0, .4), rt, 32, rot=(0, PI / 2, 0))
    rbox('speaker', (.1, .3, .22), (X0 + .1, 2.9, 2.7), mat('CL_Speaker', 0xe8e4dc, 0, .5), rt, .02)
    # teacher's platform + lectern + desk
    box('platform', (1.2, 6.0, .15), (X0 + .7, 0, .075), M_wains(), rt)
    lec = node('lectern', rt, (X0 + 1.0, 0, .15))
    rbox('lec_body', (.5, .7, 1.0), (0, 0, .5), M_wains(), lec, .01)
    rbox('lec_top', (.56, .76, .04), (0, 0, 1.02), M_desk(), lec, .006, rot=(0, -.12, 0))
    rbox('attendance', (.22, .3, .02), (.02, .1, 1.05), mat('CL_Attendance', 0x2a5ac8, 0, .6), lec, .004, rot=(0, -.12, 0))
    rbox('t_desk', (.7, 1.3, .03), (X0 + 1.0, 2.4, .9), M_desk(), rt, .006)
    rbox('t_desk_body', (.65, 1.25, .73), (X0 + 1.0, 2.4, .515), M_steel(), rt, .006)
    rbox('t_laptop', (.25, .35, .015), (X0 + 1.0, 2.4, .925), mat('CL_Laptop', 0xb8bcc0, .8, .3), rt, .004)
    # student desks: 5 rows x 6 columns, rows along x
    r = random.Random(12)
    for i in range(5):
        for j in range(6):
            student_desk(f'sd{i}{j}', rt, (X0 + 2.5 + i * 1.15, -2.65 + j * .92 + (.15 if j >= 3 else 0), 0), r) if False else None
    for i in range(5):
        for j in range(6):
            n_ = f'sd{i}{j}'
            g = student_desk(n_, rt, (X0 + 2.5 + i * 1.15, -2.65 + j * .92 + (.15 if j >= 3 else 0), 0), r)
            g.rotation_euler = (0, 0, -PI / 2 + r.uniform(-.04, .04))
    # back wall: lockers + notice board
    for k in range(10):
        y = -2.9 + k * .62
        rbox(f'locker{k}', (.45, .6, 1.2), (X1 - .3, y, .6), mat('CL_Locker', 0x9ab8d8, .3, .45), rt, .006)
        rbox(f'locker_d{k}', (.02, .55, .55), (X1 - .53, y, .32), mat('CL_LockerDoor', 0x8aa8c8, .3, .45), rt, .004)
        rbox(f'locker_d2{k}', (.02, .55, .55), (X1 - .53, y, .9), mat('CL_LockerDoor', 0x8aa8c8, .3, .45), rt, .004)
        for z in (.4, .98): stick(f'locker_h{k}{z}', (X1 - .55, y + .2, z), (X1 - .55, y + .2, z + .06), .006, M_satin(), rt, 6)
    plane_uv('notice', 3.2, 1.0, (X1 - .07, 0, 1.95), mat('CL_Notice', 0xffffff, 0, .7, tex=_tex('cl_notice.jpg', (960, 780), notice_tex)), rt, rot=(0, 0, PI / 2))
    plant('plant_back', rt, (X1 - .4, 3.3, 0), .9)
    # door: front sliding door with class sign
    door = node('door', rt, (X0 + 1.4 - .5, Y1 + .09, 0))
    rbox('door_leaf', (1.0, .04, 2.12), (0, 0, 1.06), mat('CL_Door', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), door, .006)
    box('door_win', (.5, .045, .6), (0, 0, 1.55), M_glasw(), door)
    rbox('door_back', (1.0, .04, 2.12), (X0 + 8.1, Y1 + .09, 1.06), mat('CL_Door', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), rt, .006)
    rbox('class_sign', (.6, .04, .2), (X0 + .9, Y1 + .14, 2.45), mat('CL_SignBoard', 0xffffff, 0, .4), rt, .006, rot=(0, 0, 0))
    plane_uv('class_sign_t', .56, .16, (X0 + .9, Y1 + .162, 2.45), mat('CL_Sign', 0xffffff, 0, .4, tex=_tex('cl_sign.jpg', (560, 160), lambda im, d: (d.rectangle([0, 0, 560, 160], fill=(26, 58, 122)), d.text((280, 80), '2학년 3반', font=ImageFont.truetype(FK, 80), fill=(255, 255, 255), anchor='mm')))), rt, rot=(0, 0, PI))
    # corridor: fountain, shoe-change mats, posters
    rbox('fountain', (.5, .45, .9), (X1 - 1.0, 6.0, .45), M_satin(), rt, .02)
    lathe('fountain_bowl', [(0, 0), (.16, .02), (.18, .06), (0, .04)], (X1 - 1.0, 5.95, .9), M_satin(), rt, 24)
    for k in range(3):
        col = [(220, 60, 60), (40, 110, 200), (60, 160, 80)][k]
        plane_uv(f'poster{k}', .6, .85, (X0 + [1.95, 4.5, 7.0][k], Y1 + .066, 1.0), mat(f'CL_Poster{k}', 0xffffff, 0, .6, tex=_tex(f'cl_poster{k}.jpg', (300, 420), lambda im, d, col=col, k=k: (d.rectangle([0, 0, 300, 420], fill=(250, 250, 246)), d.rectangle([0, 0, 300, 120], fill=col), d.text((150, 60), ['학교폭력 NO', '독서 주간', '진로 박람회'][k], font=ImageFont.truetype(FK, 34), fill=(255, 255, 255), anchor='mm')))), rt, rot=(0, 0, PI))
    # lights
    lights = node('lights', rt); corr_l = node('corr_lights', rt)
    for i in range(3):
        for j in range(3):
            x, y = X0 + 1.8 + i * 2.6, -2.4 + j * 2.3
            rbox(f'lf{i}{j}', (1.3, .2, .06), (x, y, H - .06), M_satin(), rt, .01)
            for t in (-1, 1): stick(f'lt{i}{j}{t}', (x - .6, y + t * .05, H - .1), (x + .6, y + t * .05, H - .1), .014, M_tube(), lights, 8)
    for i in range(3):
        x = X0 + 1.8 + i * 2.6
        rbox(f'clf{i}', (1.3, .2, .06), (x, 5.0, H - .06), M_satin(), rt, .01)
        stick(f'clt{i}', (x - .6, 5.0, H - .1), (x + .6, 5.0, H - .1), .014, M_tube(), corr_l, 8)
    D = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.53, (1, 1, 1)), (.62, OFF), (.7, (1, 1, 1)), (.76, OFF), (.86, (1, 1, 1)), (D, (1, 1, 1))])
    clip(corr_l, 'illuminate', 'scale', [(0, (1, 1, 1)), (D, (1, 1, 1))])
    clip(door, 'open', 'location', [(0, (X0 + .9, Y1 + .09, 0)), (.5, (X0 + .9, Y1 + .09, 0)), (1.5, (X0 + 1.85, Y1 + .09, 0)), (D, (X0 + 1.85, Y1 + .09, 0))])
    clip(blinds, 'wind', 'rotation_euler', [(t, (.04 * math.sin(t * 1.9), 0, 0)) for t in (0, .5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)])

classroom.keep_origin = True
ASSETS = {'ka_set_classroom': classroom}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
