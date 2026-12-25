"""Walk-in sets: courtroom and elevator.
ka_set_courtroom: Korean-style courtroom (about 12 x 10 m): raised judges' bench with three high-back chairs and a fictional
  emblem, clerk's desk, prosecution and defence tables with chairs, microphones and files, a witness stand, a wooden bar rail and
  gallery benches, wood-panelled walls, ceiling lights.  Clips: 'gavel' (gavel strikes), 'illuminate'.
ka_set_elevator: apartment/office elevator car with landing (about 1.8 x 1.6 m car): brushed steel walls, a mirror back wall,
  handrail, button panel with lit floor buttons, floor display, CCTV dome, ceiling light panel, centre-opening car and landing
  doors, landing call button and floor sign.  Clips: 'open' (doors slide open), 'ride' (car moves up and display changes).
All names fictional (KURO).  run: python3 a_set_court_elev.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, plant
from a_props_hd19 import M_steel

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def M_oak(): return mat('CE_Oak', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', coat=.3)
def M_lightwood(): return mat('CE_LightWood', 0xffffff, 0, .45, tex='wood_pine_col.jpg', coat=.2)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))

def emblem_tex(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(70, 40, 24))
    d.ellipse([60, 60, W - 60, H - 60], outline=(220, 180, 90), width=14)
    for k in range(12):
        a = k * PI / 6; d.line([(W / 2, H / 2), (W / 2 + math.cos(a) * 140, H / 2 + math.sin(a) * 140)], fill=(220, 180, 90), width=6)
    d.ellipse([W / 2 - 60, H / 2 - 60, W / 2 + 60, H / 2 + 60], fill=(220, 180, 90))
    d.text((W / 2, H - 100), 'KURO', font=ImageFont.truetype(FB, 40), fill=(220, 180, 90), anchor='mm')

def office_chair(name, parent, loc, rz, col=0x1a1a1c, high=False):
    g = node(name, parent, loc, (0, 0, rz))
    cm = mat(f'CE_Chair{col:06x}', col, 0, .4, coat=.3)
    rbox(f'{name}_seat', (.5, .5, .1), (0, 0, .48), cm, g, .04, 3)
    rbox(f'{name}_back', (.5, .1, 1.0 if high else .6), (0, .25, 1.05 if high else .85), cm, g, .05, 3, rot=(-.08, 0, 0))
    cyl(f'{name}_post', .03, .4, (0, 0, .06), M_chrome(), g, 12)
    for k in range(5):
        a = k * 2 * PI / 5; stick(f'{name}_leg{k}', (0, 0, .07), (math.cos(a) * .3, math.sin(a) * .3, .04), .015, M_chrome(), g, 6)
    return g

def mic(name, parent, loc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_base', (.1, .14, .03), (0, 0, .015), M_blackmatte(), g, .01)
    tube(f'{name}_neck', [(0, .03, .03), (0, 0, .2), (0, -.1, .3)], .005, M_blackmatte(), g, 6)
    sphere(f'{name}_head', .015, (0, -.12, .31), glow('CE_MicRed', 0xff3020, 3), g, 8, 6)

def courtroom(rt):
    X0, X1, Y0, Y1, H = -6, 6, -5, 5, 4.2
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('CE_Carpet', 0x3a4a5a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('CE_Ceil', 0xf0ece4, 0, .9), rt)
    wm = mat('CE_Wall', 0xe8dcc4, 0, .8)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1))):
        wall(nm, a, b, rt, z1=H, m=wm, t=.15)
    for s in (-1, 1):
        box(f'panel_side{s}', (.03, Y1 - Y0 - .3, 1.3), (s * (X1 - .09), 0, .65), M_oak(), rt)
    box('panel_back', (X1 - X0 - .3, .03, 3.2), (0, Y1 - .09, 1.6), M_oak(), rt)
    for k in range(9): box(f'panel_rib{k}', (.04, .04, 3.2), (-4.8 + k * 1.2, Y1 - .11, 1.6), M_oak(), rt)
    # judges' bench at back (+y), facing -y
    box('dais', (6.5, 2.2, .45), (0, Y1 - 1.25, .225), M_oak(), rt)
    rbox('bench_front', (6.3, .12, 1.0), (0, Y1 - 2.2, .95), M_oak(), rt, .01)
    rbox('bench_top', (6.4, .7, .05), (0, Y1 - 1.95, 1.47), M_oak(), rt, .01)
    for k in range(3):
        office_chair(f'judge_chair{k}', rt, (-2.0 + k * 2.0, Y1 - 1.2, .45), PI, 0x1a1a1c, True)
        mic(f'judge_mic{k}', rt, (-2.0 + k * 2.0, Y1 - 2.0, 1.495), PI)
        rbox(f'judge_file{k}', (.3, .4, .04), (-2.0 + k * 2.0 + .4, Y1 - 1.9, 1.515), mat('CE_File', 0x3a5a8a, 0, .6), rt, .004)
        plane_uv(f'judge_plate{k}', .5, .12, (-2.0 + k * 2.0, Y1 - 2.27, 1.3), mat(f'CE_JPlate{k}', 0xffffff, 0, .4, tex=_tex(f'ce_jplate{k}.jpg', (500, 120), sign_tex(['판사', '재판장', '판사'][k], (240, 232, 210), (40, 30, 20), (500, 120), 70))), rt)
    plane_uv('emblem', 1.2, 1.2, (0, Y1 - .115, 2.9), mat('CE_Emblem', 0xffffff, 0, .4, tex=_tex('ce_emblem.jpg', (512, 512), emblem_tex)), rt)
    gav = node('gavel', rt, (-.3 + 0, Y1 - 1.85, 1.495))
    cyl('gavel_block', .06, .025, (0, 0, 0), M_oak(), rt, 20).location = (-.6, Y1 - 1.85, 1.495)
    g2 = node('gavel_pivot', gav, (0, .12, .02))
    cyl('gavel_head', .03, .12, (-.06, -.12, .02), M_oak(), g2, 16, rot=(0, PI / 2, 0))
    stick('gavel_handle', (0, -.12, .03), (0, .08, .05), .008, M_oak(), g2, 8)
    gav.location = (-.6, Y1 - 1.85 + .0, 1.52)
    # clerk desk, lower
    rbox('clerk_desk', (2.4, .6, .8), (0, Y1 - 3.0, .4), M_oak(), rt, .01)
    rbox('clerk_top', (2.5, .65, .04), (0, Y1 - 3.0, .82), M_oak(), rt, .01)
    office_chair('clerk_chair', rt, (0, Y1 - 2.6, 0), PI)
    rbox('clerk_monitor', (.5, .04, .32), (.5, Y1 - 3.05, 1.05), M_blackgloss(), rt, .01)
    # counsel tables facing the bench
    for s, label in ((-1, '검사'), (1, '변호인')):
        x = s * 3.0
        rbox(f'ct_top{s}', (2.2, .8, .05), (x, -.2, .76), M_oak(), rt, .01)
        rbox(f'ct_front{s}', (2.2, .04, .65), (x, -.58, .4), M_oak(), rt, .005)
        for sx in (-1, 1): box(f'ct_leg{s}{sx}', (.06, .7, .74), (x + sx * 1.0, -.2, .37), M_oak(), rt)
        for k in range(2):
            office_chair(f'ct_chair{s}{k}', rt, (x - .5 + k * 1.0, -1.0, 0), 0)
            mic(f'ct_mic{s}{k}', rt, (x - .5 + k * 1.0, -.25, .785), 0)
        for k in range(3): rbox(f'ct_file{s}{k}', (.3, .4, .03), (x + .7, -.1, .8 + k * .03), mat(f'CE_File{k}', [0x3a5a8a, 0xd8d0b8, 0x8a2a2a][k], 0, .6), rt, .004, rot=(0, 0, k * .1))
        plane_uv(f'ct_plate{s}', .5, .14, (x, -.605, .65), mat(f'CE_CPlate{s}', 0xffffff, 0, .4, tex=_tex(f'ce_cplate{s}.jpg', (500, 140), sign_tex(label, (240, 232, 210), (40, 30, 20), (500, 140), 76))), rt, rot=(0, 0, PI))
    # witness stand
    ws = node('witness', rt, (0, 1.2, 0))
    rbox('ws_box', (1.0, .7, .95), (0, 0, .475), M_oak(), ws, .01)
    rbox('ws_top', (1.05, .75, .04), (0, 0, .97), M_oak(), ws, .01)
    mic('ws_mic', ws, (0, -.2, .99), 0)
    office_chair('ws_chair', ws, (0, .7, 0), PI)
    # bar rail + gallery
    for k in range(25): stick(f'bar_baluster{k}', (-6 + k * .5, -2.6, 0), (-6 + k * .5, -2.6, .9), .02, M_oak(), rt, 8) if abs(-6 + k * .5) > .5 else None
    for s in (-1, 1): rbox(f'bar_rail{s}', (5.4, .1, .06), (s * 3.25, -2.6, .92), M_oak(), rt, .01)
    for row in range(3):
        for s in (-1, 1):
            y = -3.4 - row * .8
            rbox(f'gal_seat{row}{s}', (4.6, .45, .06), (s * 3.2, y, .45), M_lightwood(), rt, .01)
            rbox(f'gal_back{row}{s}', (4.6, .05, .5), (s * 3.2, y - .22, .75), M_lightwood(), rt, .01, rot=(.1, 0, 0))
            for sx in (-1, 0, 1): box(f'gal_leg{row}{s}{sx}', (.05, .4, .45), (s * 3.2 + sx * 2.2, y, .225), M_oak(), rt)
    plant('plant', rt, (X0 + .5, Y1 - .5, 0), 1.0)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(3): box(f'panel{i}{j}', (1.2, 1.2, .04), (-4 + i * 4, -3 + j * 3, H - .03), glow('CE_Panel', 0xfff8ec, 4), lights)
    D_ = 4.0
    clip(g2, 'gavel', 'rotation_euler', [(0, (0, 0, 0)), (.4, (-.7, 0, 0)), (.55, (.05, 0, 0)), (.9, (-.7, 0, 0)), (1.05, (.05, 0, 0)), (1.5, (-.7, 0, 0)), (1.65, (.05, 0, 0)), (D_, (0, 0, 0))])
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])

# ================================================================ elevator
def elevator(rt):
    CW, CD, CH = 1.8, 1.6, 2.4
    st = mat('CE_Brushed', 0xd0d4d8, 1, .32, rtex='brushed_rgh.jpg')
    car = node('car', rt)
    box('car_floor', (CW, CD, .05), (0, 0, -.025), mat('CE_CarFloor', 0x3a3a3e, 0, .5, ntex='concrete_nrm.jpg', nstr=.5), car)
    box('car_ceil', (CW, CD, .05), (0, 0, CH + .025), mat('CE_CarCeil', 0xe8e8e4, .3, .4), car)
    box('car_light', (CW - .4, CD - .4, .02), (0, 0, CH - .005), glow('CE_CarLight', 0xf4f8ff, 18), car)
    for s in (-1, 1): box(f'car_side{s}', (.04, CD, CH), (s * CW / 2, 0, CH / 2), st, car)
    box('car_back', (CW, .04, CH), (0, CD / 2, CH / 2), st, car)
    plane_uv('car_mirror', CW - .3, 1.3, (0, CD / 2 - .025, 1.35), mat('CE_Mirror', 0xe8eef2, 1, .02), car)
    for s in (-1, 1):
        stick(f'rail_side{s}', (s * (CW / 2 - .06), -.5, .9), (s * (CW / 2 - .06), .65, .9), .018, M_chrome(), car, 10)
    stick('rail_back', (-.75, CD / 2 - .06, .9), (.75, CD / 2 - .06, .9), .018, M_chrome(), car, 10)
    # front wall with door opening
    for s in (-1, 1): box(f'car_front{s}', (.45, .06, CH), (s * (CW / 2 - .225), -CD / 2, CH / 2), st, car)
    box('car_front_top', (CW, .06, .3), (0, -CD / 2, CH - .15), st, car)
    # button panel on the right front post (inside, facing -x... inner side faces +y)
    rbox('cop', (.25, .02, .7), (.67, -CD / 2 + .04, 1.2), mat('CE_Cop', 0x2a2a2e, .5, .3), car, .005)
    for i in range(6):
        for j in range(2):
            n = i * 2 + j + 1
            lit = n == 15 or n == 7
            cyl(f'btn{n}', .022, .01, (.61 + j * .12, -CD / 2 + .053, .95 + i * .085), glow('CE_BtnLit', 0xff8a30, 6) if lit else mat('CE_Btn', 0xd8dcdf, .9, .2), car, 16, rot=(PI / 2, 0, 0))
    plane_uv('cop_display', .2, .1, (.67, -CD / 2 + .052, 1.65), mat('CE_Disp', 0xffffff, 0, .2, tex=_tex('ce_disp.jpg', (200, 100), sign_tex('▲ 7', (10, 10, 10), (255, 80, 40), (200, 100), 60, FB)), emit_tex=True, emit=0xffffff, emit_s=2), car, rot=(0, 0, PI))
    sphere('cctv', .06, (-.75, CD / 2 - .1, CH - .05), mat('CE_Cctv', 0x1a1a1e, .2, .1, coat=1), car, 16, 8, (1, 1, .6))
    plane_uv('notice', .25, .32, (-CW / 2 + .025, .2, 1.5), mat('CE_Notice', 0xffffff, 0, .5, tex=_tex('ce_notice.jpg', (250, 320), lambda im, d: (d.rectangle([0, 0, 250, 320], fill=(250, 250, 246)), d.text((125, 40), '정원 15명', font=ImageFont.truetype(FK, 30), fill=(20, 20, 20), anchor='mm'), d.text((125, 90), '1000kg', font=ImageFont.truetype(FB, 30), fill=(20, 20, 20), anchor='mm'), d.text((125, 200), 'KURO', font=ImageFont.truetype(FB, 40), fill=(40, 70, 140), anchor='mm'), d.text((125, 260), 'ELEVATOR', font=ImageFont.truetype(FB, 24), fill=(40, 70, 140), anchor='mm')))), car, rot=(0, 0, PI / 2))
    # car doors (centre opening), at y = -CD/2 - .03
    dl = node('car_door_l', car, (0, -CD / 2 - .04, 0)); dr = node('car_door_r', car, (0, -CD / 2 - .04, 0))
    box('car_door_lm', (.45, .03, 2.1), (-.225, 0, 1.05), st, dl)
    box('car_door_rm', (.45, .03, 2.1), (.225, 0, 1.05), st, dr)
    # landing (stays put)
    box('land_floor', (4, 2.5, .05), (0, -CD / 2 - 1.3, -.025), mat('CE_LandFloor', 0xffffff, 0, .25, tex='tile_white_col.jpg', coat=.5), rt)
    lw = mat('CE_LandWall', 0xd8d4cc, 0, .7, tex='concrete_col.jpg')
    for s in (-1, 1): box(f'land_wall{s}', (1.55, .15, 2.8), (s * 1.225, -CD / 2 - .15, 1.4), lw, rt)
    box('land_wall_top', (.9, .15, .7), (0, -CD / 2 - .15, 2.45), lw, rt)
    for s in (-1, 1): box(f'land_jamb{s}', (.06, .2, 2.12), (s * .48, -CD / 2 - .22, 1.06), st, rt)
    box('land_head', (1.02, .2, .06), (0, -CD / 2 - .22, 2.13), st, rt)
    ll = node('land_door_l', rt, (0, -CD / 2 - .1, 0)); lr = node('land_door_r', rt, (0, -CD / 2 - .1, 0))
    box('land_door_lm', (.45, .03, 2.1), (-.225, 0, 1.05), st, ll)
    box('land_door_rm', (.45, .03, 2.1), (.225, 0, 1.05), st, lr)
    rbox('call_panel', (.1, .02, .24), (.7, -CD / 2 - .235, 1.15), mat('CE_Cop', 0x2a2a2e, .5, .3), rt, .005)
    for k, lit in enumerate((False, True)): cyl(f'call_btn{k}', .02, .01, (.7, -CD / 2 - .245, 1.1 + k * .1), glow('CE_BtnLit', 0xff8a30, 6) if lit else mat('CE_Btn', 0xd8dcdf, .9, .2), rt, 16, rot=(PI / 2, 0, 0))
    plane_uv('floor_sign', .5, .28, (0, -CD / 2 - .235, 2.5), mat('CE_FloorSign', 0xffffff, 0, .4, tex=_tex('ce_floor.jpg', (500, 280), sign_tex('7F', (40, 44, 50), (255, 255, 255), (500, 280), 160, FB))), rt)
    LY = -CD / 2 - .22
    box('land_back', (4, .12, 2.8), (0, LY - 2.4, 1.4), lw, rt)
    for s in (-1, 1): box(f'land_side{s}', (.12, 2.4, 2.8), (s * 2.0, LY - 1.2, 1.4), lw, rt)
    box('land_ceil', (4, 2.5, .05), (0, LY - 1.2, 2.82), mat('CE_LandCeil', 0xf0eee8, 0, .9), rt)
    box('land_lamp', (1.4, .4, .03), (0, LY - 1.2, 2.79), glow('CE_LandLamp', 0xfff4e4, 25), rt)
    plant('land_plant', rt, (1.6, -CD / 2 - 1.8, 0), .9)
    D_ = 4.0
    for g, sx in ((dl, -1), (dr, 1), (ll, -1), (lr, 1)):
        clip(g, 'open', 'location', [(0, (0, g.location[1], 0)), (.5, (0, g.location[1], 0)), (1.6, (sx * .44, g.location[1], 0)), (D_, (sx * .44, g.location[1], 0))])
    clip(car, 'ride', 'location', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (3.5, (0, 0, 4.0)), (D_, (0, 0, 4.0))])

courtroom.keep_origin = True
elevator.keep_origin = True
ASSETS = {'ka_set_courtroom': courtroom, 'ka_set_elevator': elevator}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
