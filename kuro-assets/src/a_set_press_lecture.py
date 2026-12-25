"""Walk-in sets (HD upgrades of the early press-conference and lecture-hall props).
ka_set_press: press conference hall (about 14 x 10 m): a step-and-repeat backdrop with a fictional group logo, a raised
  stage with a head table, name cards, water bottles and a podium bristling with broadcast microphones, rows of reporter
  chairs with laptops and notebooks, TV cameras on tripods on a riser, photographers' flash units, stage lights on a truss
  and side screens.  Clips: 'flash' (camera flashes pop), 'illuminate' (stage lights on), 'bow' (the podium mics sway as if
  someone leans in).
ka_set_lecture: university tiered lecture hall (about 14 x 12 m): seven curved rows of continuous desks with flip seats,
  a lectern with a laptop and gooseneck mic, sliding whiteboards with writing, a projector screen with a slide, a ceiling
  projector, wall clock, side windows with blinds, exit doors and aisle steps.  Clips: 'illuminate', 'slide' (projector
  screen changes slide), 'seats' (flip seats fold up).
All names fictional (KURO).  run: python3 a_set_press_lecture.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, plant

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))

def backdrop_tex(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(18, 32, 70))
    fb = ImageFont.truetype(FB, 54); fs = ImageFont.truetype(FB, 22)
    for j in range(5):
        for i in range(7):
            x = 90 + i * 200 + (100 if j % 2 else 0); y = 70 + j * 130
            d.text((x, y), 'KURO', font=fb, fill=(230, 196, 110), anchor='mm'); d.text((x, y + 40), 'GROUP', font=fs, fill=(210, 210, 220), anchor='mm')

def broadcast_mic(name, parent, base, tip, col, label):
    stick(f'{name}_rod', base, tip, .008, M_blackmatte(), parent, 6)
    sphere(f'{name}_head', .025, tip, mat('PL_MicHead', 0x2a2a2c, .3, .5), parent, 10, 6, (1, 1, 1.4))
    d = [tip[i] - base[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in d))
    mid = tuple(tip[i] - d[i] / L * .07 for i in range(3))
    rbox(f'{name}_flag', (.07, .07, .07), mid, mat(f'PL_Flag{label}', 0xffffff, 0, .4, tex=_tex(f'pl_flag{label}.jpg', (128, 128), sign_tex(label, col, (255, 255, 255), (128, 128), 46, FB))), parent, .006)

def chair(name, parent, loc, rz, col=0x2a2a2e):
    g = node(name, parent, loc, (0, 0, rz))
    cm = mat(f'PL_Chair{col:06x}', col, 0, .5)
    rbox(f'{name}_seat', (.46, .44, .06), (0, 0, .46), cm, g, .02)
    rbox(f'{name}_back', (.44, .04, .45), (0, .21, .74), cm, g, .02, rot=(-.12, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_l{sx}{sy}', (sx * .19, sy * .19, 0), (sx * .19, sy * .19, .45), .012, M_satin(), g, 6)
    return g

def press(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 4.5
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('PL_Carpet', 0x2a2e3a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt), 2)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('PL_Ceil', 0x1a1a1e, 0, .9), rt)
    wm = mat('PL_Wall', 0x3a3e48, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1))):
        wall(nm, a, b, rt, z1=H, m=wm, t=.15)
    box('stage', (9, 2.6, .4), (0, Y1 - 1.4, .2), mat('PL_Stage', 0x1a1a1e, 0, .6, coat=.4), rt)
    box('stage_skirt', (9, .02, .4), (0, Y1 - 2.71, .2), mat('PL_Skirt', 0x18204a, 0, .7), rt)
    rbox('backdrop_frame', (8.2, .12, 3.1), (0, Y1 - .3, 2.0), M_blackmatte(), rt, .01)
    plane_uv('backdrop', 8.0, 2.9, (0, Y1 - .365, 2.0), mat('PL_Backdrop', 0xffffff, 0, .5, tex=_tex('pl_backdrop.jpg', (1500, 680), backdrop_tex)), rt)
    plane_uv('banner', 6.0, .45, (0, Y1 - .37, 3.3), mat('PL_Banner', 0xffffff, 0, .4, tex=_tex('pl_banner.jpg', (1200, 90), sign_tex('KURO그룹 공식 기자회견', (230, 196, 110), (18, 32, 70), (1200, 90), 58))), rt)
    # head table
    rbox('head_table', (4.0, .7, .05), (-1.5, Y1 - 1.6, 1.15), mat('PL_Table', 0xf4f4f0, 0, .4), rt, .01)
    box('head_skirt', (4.0, .02, .7), (-1.5, Y1 - 1.95, .77), mat('PL_Skirt2', 0xf4f4f0, 0, .7), rt)
    for k in range(3):
        x = -2.8 + k * 1.3
        chair(f'head_chair{k}', rt, (x, Y1 - 1.0, .4), PI, 0x1a1a1c)
        plane_uv(f'name_card{k}', .4, .12, (x, Y1 - 1.9, 1.24), mat(f'PL_Card{k}', 0xffffff, 0, .4, tex=_tex(f'pl_card{k}.jpg', (400, 120), sign_tex(['사장', '회장', '전무'][k], (250, 250, 246), (20, 20, 20), (400, 120), 64))), rt, rot=(-.3, 0, 0))
        lathe(f'water{k}', [(0, 0), (.03, 0), (.032, .16), (.012, .2), (0, .2)], (x + .3, Y1 - 1.6, 1.175), mat('PL_Water', 0xd8eef8, 0, .05, transm=.8, alpha=.55), rt, 12)
        tube(f'table_mic{k}', [(x - .1, Y1 - 1.6, 1.18), (x - .1, Y1 - 1.75, 1.35)], .006, M_blackmatte(), rt, 6)
    # podium with mic cluster
    pod = node('podium', rt, (2.4, Y1 - 1.8, .4))
    rbox('pod_body', (.7, .5, 1.1), (0, 0, .55), mat('PL_Podium', 0x18204a, 0, .4, coat=.4), pod, .02)
    rbox('pod_top', (.8, .6, .05), (0, 0, 1.12), mat('PL_Podium', 0x18204a, 0, .4, coat=.4), pod, .01, rot=(-.15, 0, 0))
    plane_uv('pod_logo', .5, .2, (0, -.255, .8), mat('PL_PodLogo', 0xffffff, 0, .4, tex=_tex('pl_podlogo.jpg', (500, 200), sign_tex('KURO', (24, 32, 74), (230, 196, 110), (500, 200), 120, FB))), pod)
    mics = node('mics', pod, (0, -.2, 1.15))
    r = random.Random(3)
    labels = [('KBC', (30, 80, 180)), ('MNC', (200, 40, 40)), ('SNT', (40, 140, 80)), ('JKN', (60, 60, 60)), ('YNA', (230, 140, 20)), ('TVK', (120, 40, 160)), ('NEW', (20, 120, 160)), ('BIZ', (160, 30, 90))]
    for k, (lab, col) in enumerate(labels):
        a = -1.0 + k * .28
        broadcast_mic(f'bmic{k}', mics, (math.sin(a) * .08, 0, 0), (math.sin(a) * .2, -.3 - r.uniform(0, .05), .25 + r.uniform(-.04, .06)), col, lab)
    # reporter rows
    for row in range(4):
        for i in range(10):
            x = -4.6 + i * 1.02 + (.5 if i >= 5 else 0) - .25
            y = -.6 - row * 1.0
            chair(f'rep_chair{row}_{i}', rt, (x, y, 0), 0)
            if (row + i) % 3 == 0:
                rbox(f'laptop{row}_{i}', (.32, .22, .015), (x, y - .05, .5), mat('PL_Laptop', 0xb8bcc0, .8, .3), rt, .004)
                rbox(f'laptop_lid{row}_{i}', (.32, .012, .21), (x, y + .06, .6), mat('PL_Laptop', 0xb8bcc0, .8, .3), rt, .004, rot=(-.3, 0, 0))
            elif (row + i) % 3 == 1:
                rbox(f'notebook{row}_{i}', (.15, .2, .01), (x, y - .05, .5), mat('PL_Notebook', 0xf4f0e0, 0, .7), rt, .003)
    # camera riser
    box('riser', (10, 1.6, .5), (0, Y0 + 1.0, .25), mat('PL_Stage', 0x1a1a1e, 0, .6, coat=.4), rt)
    for k in range(5):
        x = -4 + k * 2
        g = node(f'tvcam{k}', rt, (x, Y0 + 1.0, .5), (0, 0, r.uniform(-.12, .12)))
        for j in range(3):
            a = j * 2 * PI / 3; stick(f'tripod{k}{j}', (0, 0, 1.25), (math.cos(a) * .4, math.sin(a) * .4, 0), .015, M_blackmatte(), g, 6)
        rbox(f'cam_body{k}', (.22, .5, .26), (0, .05, 1.42), mat('PL_Cam', 0x2a2a2c, .3, .4), g, .03)
        cyl(f'cam_lens{k}', .07, .2, (0, -.2, 1.42), M_blackmatte(), g, 16, rot=(PI / 2, 0, 0))
        rbox(f'cam_vf{k}', (.1, .12, .08), (.14, .2, 1.52), M_blackmatte(), g, .01)
        plane_uv(f'cam_brand{k}', .2, .06, (.112, .05, 1.42), mat(f'PL_CamTag{k}', 0xffffff, 0, .4, tex=_tex(f'pl_camtag{k}.jpg', (200, 60), sign_tex(labels[k][0], labels[k][1], (255, 255, 255), (200, 60), 40, FB))), g, rot=(0, 0, PI / 2))
    flashes = []
    for k in range(6):
        x = -5.5 + k * 2.2; y = -3.0 + (k % 2) * 1.2
        fl = node(f'flash{k}', rt, (x, y, 1.6 + (k % 3) * .15))
        rbox(f'flash_head{k}', (.08, .05, .06), (0, 0, 0), M_blackmatte(), fl, .01)
        lit = node(f'flash_lit{k}', fl)
        box(f'flash_tube{k}', (.07, .005, .04), (0, -.028, 0), glow('PL_Flash', 0xffffff, 80), lit)
        flashes.append(lit)
    # stage truss + lights + side screens
    stick('truss_bar', (-5, Y1 - 3.5, H - .4), (5, Y1 - 3.5, H - .4), .06, M_satin(), rt, 8)
    stage_lights = node('stage_lights', rt)
    for k in range(6):
        x = -3.75 + k * 1.5
        g = node(f'par{k}', rt, (x, Y1 - 3.5, H - .55), (.6, 0, 0))
        cyl(f'par_body{k}', .1, .25, (0, 0, -.25), M_blackmatte(), g, 16)
        sphere(f'par_lens{k}', .085, (x, Y1 - 3.5 + .14, H - .75), glow('PL_Par', 0xfff4e0, 25), stage_lights, 12, 6, (1, 1, .3))
    for s in (-1, 1):
        rbox(f'side_screen{s}', (.08, 2.4, 1.4), (s * (X1 - .3), 1.0, 2.6), M_blackgloss(), rt, .01)
        plane_uv(f'side_scr_img{s}', 2.3, 1.3, (s * (X1 - .35), 1.0, 2.6), mat('PL_SideScr', 0xffffff, 0, .2, tex=_tex('pl_side.jpg', (920, 520), lambda im, d: (d.rectangle([0, 0, 920, 520], fill=(18, 32, 70)), d.text((460, 220), 'KURO GROUP', font=ImageFont.truetype(FB, 90), fill=(230, 196, 110), anchor='mm'), d.text((460, 340), '공식 입장 발표', font=ImageFont.truetype(FK, 64), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.4), rt, rot=(0, 0, -s * PI / 2))
    D_ = 4.0
    for k, f in enumerate(flashes):
        t0 = .3 + k * .55
        keys = [(0, OFF), (t0, OFF), (t0 + .02, (1, 1, 1)), (t0 + .08, OFF)]
        t1 = (t0 + 1.7) % D_
        if t1 > t0 + .1: keys += [(t1, OFF), (t1 + .02, (1, 1, 1)), (t1 + .08, OFF)]
        keys.append((D_, OFF))
        clip(f, 'flash', 'scale', sorted(keys))
    clip(stage_lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(mics, 'bow', 'rotation_euler', [(t, (.04 * math.sin(t * 2.6), 0, .02 * math.sin(t * 1.7))) for t in [i * .25 for i in range(17)]])

# ================================================================ lecture hall
def slide_tex(n):
    def f(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 250, 248)); d.rectangle([0, 0, W, 90], fill=(30, 60, 120))
        d.text((40, 45), ['1. 전자기 유도', '2. 패러데이 법칙', '3. 변압기 원리'][n], font=ImageFont.truetype(FK, 54), fill=(255, 255, 255), anchor='lm')
        if n == 1: d.text((W / 2, H / 2 + 30), 'ε = −dΦ/dt', font=ImageFont.truetype(FB, 110), fill=(30, 30, 30), anchor='mm')
        else:
            for k in range(4): d.text((80, 170 + k * 90), f'•  KURO 강의 {n + 1}-{k + 1}', font=ImageFont.truetype(FK, 44), fill=(40, 40, 40))
        d.text((W - 40, H - 30), f'KURO University  {n + 1}/3', font=ImageFont.truetype(FB, 26), fill=(120, 120, 120), anchor='rm')
    return f

def lecture(rt):
    X0, X1, Y0, Y1, H = -7, 7, -6, 6, 5.0
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('LH_Floor', 0x6a5a4a, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=1), rt), 2)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('LH_Ceil', 0xece8e0, 0, .9), rt)
    wm = mat('LH_Wall', 0xe8e2d6, 0, .8)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.15)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(.6, 1.6, 2.1, 4.1), (12.4, 13.4, 2.1, 4.1)], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [(3.0, 5.0, 1.2, 3.8), (6.0, 8.0, 1.2, 3.8), (9.0, 11.0, 1.2, 3.8)], z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(1.0, 2.0, 0, 2.1)], z1=H, m=wm, t=.15)
    for k, y0 in enumerate((-3.0, 0.0, 3.0)):
        for j in range(12): box(f'blind{k}_{j}', (.02, 2.0, .18), (X0 + .1, y0 + 1.0, 3.7 - j * .21), mat('LH_Blind', 0xf2f0ea, 0, .5), rt, rot=(0, .4, 0))
    plane_uv('outside_l', 14, 5, (X0 - 3, 0, 2.5), mat('LH_Out', 0xffffff, 0, 1, tex='concrete_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(0, 0, PI / 2))
    # front area: whiteboards + screen + lectern
    for k in range(3):
        x = -4.5 + k * 3.0
        rbox(f'wb{k}', (2.8, .05, 1.3), (x, Y0 + .1, 1.6), mat('LH_WB', 0xf8f8f6, 0, .15, coat=.5), rt, .01)
        plane_uv(f'wb_writing{k}', 2.6, 1.1, (x, Y0 + .127, 1.6), mat(f'LH_WBText{k}', 0xffffff, 0, .2, tex=_tex(f'lh_wb{k}.png', (780, 330), lambda im, d, k=k: (d.rectangle([0, 0, 780, 330], fill=(248, 248, 246)), d.text((30, 30), ['V = IR', 'P = VI = I²R', 'N₁/N₂ = V₁/V₂'][k], font=ImageFont.truetype(FB, 64), fill=(30, 60, 160)), d.line([(30, 140), (700, 140)], fill=(200, 40, 40), width=4), d.text((30, 180), ['옴의 법칙', '전력', '변압비'][k], font=ImageFont.truetype(FK, 54), fill=(40, 40, 40))))), rt, rot=(0, 0, PI))
        box(f'wb_tray{k}', (2.8, .1, .03), (x, Y0 + .16, .94), M_satin(), rt)
    rbox('screen_box', (5.0, .2, .2), (0, Y0 + .4, 4.6), mat('LH_White', 0xf2f2ee, 0, .4), rt, .02)
    slides = []
    for n in range(3):
        s_ = node(f'slide{n}', rt)
        plane_uv(f'screen{n}', 4.6, 2.6, (0, Y0 + .45 + n * .002, 3.15), mat(f'LH_Slide{n}', 0xffffff, 0, .3, tex=_tex(f'lh_slide{n}.jpg', (1280, 720), slide_tex(n)), emit_tex=True, emit=0xffffff, emit_s=1.3), s_, rot=(0, 0, PI))
        slides.append(s_)
    proj = node('projector', rt, (0, 1.0, H - .35))
    stick('proj_mount', (0, 0, .35), (0, 0, .1), .03, M_satin(), proj, 8)
    rbox('proj_body', (.45, .4, .15), (0, 0, 0), mat('LH_White', 0xf2f2ee, 0, .4), proj, .02)
    cyl('proj_lens', .05, .04, (0, -.22, 0), glow('LH_ProjLens', 0xe8f0ff, 15), proj, 16, rot=(PI / 2, 0, 0))
    box('lect_platform', (6, 2.4, .2), (0, Y0 + 1.6, .1), mat('LH_Platform', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), rt)
    lec = node('lectern', rt, (3.0, Y0 + 2.0, .2), (0, 0, PI + .3))
    rbox('lec_body', (.8, .55, 1.0), (0, 0, .5), mat('LH_Lectern', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), lec, .02)
    rbox('lec_top', (.9, .6, .04), (0, 0, 1.03), mat('LH_Lectern', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), lec, .01, rot=(-.15, 0, 0))
    rbox('lec_laptop', (.32, .22, .015), (0, .05, 1.07), mat('LH_Laptop', 0xb8bcc0, .8, .3), lec, .004)
    rbox('lec_laptop_lid', (.32, .012, .21), (0, .16, 1.18), mat('LH_Laptop', 0xb8bcc0, .8, .3), lec, .004, rot=(-.25, 0, 0))
    tube('lec_mic', [(-.3, -.2, 1.06), (-.3, -.25, 1.3), (-.3, -.35, 1.38)], .006, M_blackmatte(), lec, 6)
    # tiered rows (curved)
    seats = []
    for row in range(7):
        y = Y0 + 3.6 + row * 1.0; z = row * .32
        if row: box(f'tier{row}', (X1 - X0 - .3, 1.0, z), (0, y, z / 2), mat('LH_Floor', 0x6a5a4a, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=1), rt)
        n = 12
        for i in range(n):
            x = -5.6 + i * (11.2 / (n - 1))
            if abs(x) < .7: continue
            cv = .015 * x * x
            g = node(f'seat{row}_{i}', rt, (x, y + cv, z), (0, 0, -x * .03))
            rbox(f'desk{row}_{i}', (.82, .4, .03), (0, -.35, .74), mat('LH_Desk', 0xffffff, 0, .45, tex='wood_pine_col.jpg'), g, .01)
            box(f'desk_front{row}_{i}', (.82, .03, .7), (0, -.55, .37), mat('LH_DeskFront', 0xd8d2c4, 0, .6), g)
            flip = node(f'flip{row}_{i}', g, (0, .05, .45))
            rbox(f'fseat{row}_{i}', (.44, .42, .05), (0, -.18, 0), mat('LH_Seat', 0x2a4a7a, 0, .6), flip, .02)
            rbox(f'fback{row}_{i}', (.44, .05, .45), (0, .2, .3), mat('LH_Seat', 0x2a4a7a, 0, .6), g, .02, rot=(-.15, 0, 0))
            seats.append(flip)
    plane_uv('clock', .45, .45, (X1 - .08, -3.5, 3.6), mat('LH_Clock', 0xffffff, 0, .4, tex=_tex('lh_clock.jpg', (256, 256), lambda im, d: (d.ellipse([4, 4, 252, 252], fill=(250, 250, 246), outline=(30, 30, 30), width=8), d.line([(128, 128), (128, 50)], fill=(20, 20, 20), width=8), d.line([(128, 128), (190, 140)], fill=(20, 20, 20), width=10)))), rt, rot=(0, 0, -PI / 2))
    for k, y in enumerate((Y1 - .1,)):
        plane_uv(f'exit{k}', .6, .22, (-5.9, Y1 - .085, 4.35), mat('LH_Exit', 0xffffff, 0, .3, tex=_tex('lh_exit.jpg', (300, 110), sign_tex('EXIT 비상구', (20, 160, 60), (255, 255, 255), (300, 110), 40)), emit_tex=True, emit=0xffffff, emit_s=3), rt)
    lights = node('lights', rt)
    for i in range(4):
        for j in range(3): box(f'panel{i}{j}', (1.2, 1.2, .04), (-4.5 + i * 3, -3 + j * 3.5, H - .03), glow('LH_Panel', 0xf8f8f4, 5), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for n, s_ in enumerate(slides):
        on0, on1 = n * 1.33, (n + 1) * 1.33
        keys = [(0, (1, 1, 1) if n == 0 else OFF)]
        if n: keys += [(on0 - .01, OFF), (on0, (1, 1, 1))]
        if n < 2: keys += [(on1 - .01, (1, 1, 1)), (on1, OFF)]
        keys.append((D_, (1, 1, 1) if n == 2 else OFF))
        clip(s_, 'slide', 'scale', keys)
    for k, f in enumerate(seats):
        t0 = (k % 10) * .12
        clip(f, 'seats', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .5, (1.35, 0, 0)), (D_, (1.35, 0, 0))])

press.keep_origin = True
lecture.keep_origin = True
ASSETS = {'ka_set_press': press, 'ka_set_lecture': lecture}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
