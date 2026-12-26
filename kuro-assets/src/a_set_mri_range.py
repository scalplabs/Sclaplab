"""Sets: a hospital MRI suite and a police indoor shooting range.
ka_set_mri_room: KURO 대학병원 MRI실 (8 x 6 m scan room + 3 m control room behind a window): a big ring-bore scanner
  with a sliding patient table and head coil, a warning floor line, a wall-mounted monitor, a sky-panel ceiling, a
  shielded door and a control desk with three screens.  Clips: 'illuminate', 'table' (the patient table slides into
  the bore), 'scan' (the bore light pulses and the control screens change), 'door' (the shielded door swings).
ka_set_shooting_range: KURO 경찰 사격장 (6 lanes, 22 m): shooting booths with partitions and counters, paper target
  carriers on overhead tracks, a baffled ceiling, a rubber bullet trap at the far end, a lane control panel, ear
  muffs and a range officer booth with a window.  Clips: 'illuminate', 'targets' (targets run out and back),
  'flash' (muzzle flashes in turn), 'warn' (the red range lamp flashes).
All names fictional.  run: python3 a_set_mri_range.py [name ...]"""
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
_sign = sign
def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)
OFF = (.001, .001, .001)

def skypanel_fn(im, d):
    W, H_ = im.size
    for y in range(H_):
        t = y / H_; d.line([(0, y), (W, y)], fill=(int(120 + 100 * t), int(170 + 70 * t), 250))
    import random as _r; rr = _r.Random(5)
    for k in range(9):
        x = rr.randint(0, W); y = rr.randint(0, H_ // 2); r = rr.randint(40, 90)
        for j in range(4): d.ellipse([x - r + j * 25, y - r // 3, x + j * 25 + r, y + r // 3], fill=(250, 250, 255))
    d.rectangle([0, 0, W - 1, H_ - 1], outline=(200, 200, 205), width=10)

def mri_room(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.9
    uv_box(box('floor', (8, 9.2, .04), (0, 1.6, -.02), mat('MR_Floor', 0xffffff, 0, .35, tex=_tex('mr_floor.jpg', (512, 512), tile_tex((214, 220, 224), (200, 206, 212), 4)), coat=.5), rt), 1.0)
    box('ceiling', (8, 9.2, .04), (0, 1.6, H + .02), mat('MR_Ceil', 0xe8eaec, 0, .8), rt)
    wm = mat('MR_Wall', 0xdfe6ea, 0, .7)
    wall('w_left', (X0, Y0), (X0, 6.2), rt, [], z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, 6.2), rt, [], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [], z1=H, m=wm, t=.15)
    wall('w_back', (X0, 6.2), (X1, 6.2), rt, [], z1=H, m=wm, t=.15)
    wall('w_window', (X0, Y1), (X1, Y1), rt, [(1.0, 4.6, .9, 2.1), (5.4, 6.8, 0, 2.2)], z1=H, m=mat('MR_Wall2', 0xc8d2d8, 0, .7), t=.25)
    box('window_glass', (3.6, .03, 1.2), (-1.2, Y1, 1.5), mat('MR_Glass', 0xa8c8d8, 0, .05, alpha=.25, transm=.6), rt)
    for k in range(4): box(f'sky{k}', (1.2, 1.2, .02), (-1.4 + (k % 2) * 1.3, -1.2 + (k // 2) * 1.3, H - .01), mat('MR_Sky', 0xffffff, 0, .6, tex=_tex('mr_sky.jpg', (512, 512), skypanel_fn), emit=0xffffff, emit_tex=True, emit_s=1.5), rt)
    # scanner
    sc = node('scanner', rt, (0, -.3, 0))
    body = lathe('sc_body', [(.32, -.9), (1.05, -.9), (1.15, -.75), (1.15, .75), (1.05, .9), (.32, .9)], (0, 0, 1.1), mat('MR_Shell', 0xf4f6f8, 0, .25, coat=.8), sc, 64, close_top=False, close_bot=False)
    body.rotation_euler = (PI / 2, 0, 0)
    tor = torus('sc_lip', .33, .04, (0, -.9, 1.1), mat('MR_Lip', 0xd8dde2, .1, .3), sc, 48, 10, rot=(PI / 2, 0, 0))
    box('sc_base', (2.0, 1.6, .25), (0, 0, .12), mat('MR_Base', 0xd0d6dc, 0, .4), sc)
    for sx in (-1, 1): rbox(f'sc_foot{sx}', (.5, 1.5, .9), (sx * .75, 0, .45), mat('MR_Shell', 0xf4f6f8, 0, .25, coat=.8), sc, .1)
    # cut bore through the rounded block: instead place bore liner in front
    bl = node('bore_light', sc, (0, 0, 1.1))
    torus('bore_ring', .3, .015, (0, -.86, 0), glow('MR_BoreGlow', 0x6ab8ff, 6), bl, 48, 6, rot=(PI / 2, 0, 0))
    lathe('bore_liner', [(.3, -.88), (.3, .88)], (0, 0, 0), mat('MR_Liner', 0xe8ecf0, 0, .4, double=True), bl, 48, close_top=False, close_bot=False).rotation_euler = (PI / 2, 0, 0)
    sign('sc_brand', ['KURO MAGNA 3T'], .9, .14, (0, -.88, 2.0), 0xf4f6f8, 0x3a5a8a, sc, fs=56)
    plane_uv('sc_panel', .4, .25, (.7, -.89, 1.55), mat('MR_Panel', 0x1a2a3a, 0, .2, emit=0x2a6aaa, emit_s=1.5), sc)
    # table
    tbl = node('table', rt, (0, -1.9, 0))
    box('tbl_ped', (.6, 1.4, .7), (0, -.3, .35), mat('MR_Base', 0xd0d6dc, 0, .4), tbl)
    rbox('tbl_top', (.62, 2.2, .1), (0, .25, .76), mat('MR_Shell', 0xf4f6f8, 0, .25, coat=.8), tbl, .04)
    rbox('tbl_pad', (.52, 2.0, .06), (0, .25, .84), mat('MR_Pad', 0x3a4a6a, 0, .8), tbl, .03)
    lathe('head_coil', [(.0, 0), (.16, 0), (.17, .05), (.16, .28), (.0, .3)], (0, 1.15, .82), mat('MR_Coil', 0xe8ecf0, 0, .3), tbl, 20, angle=PI)
    rbox('tbl_pillow', (.3, .25, .06), (0, 1.2, .9), mat('MR_Pillow', 0xf4f4f0, 0, .9), tbl, .03)
    box('blanket', (.5, .9, .03), (0, -.2, .89), mat('MR_Blanket', 0xa8c8e8, 0, .9), tbl)
    # floor warning line
    for k, (w, h, x, y) in enumerate(((5.0, .08, 0, -2.6), (.08, 4.6, -2.5, -.3), (.08, 4.6, 2.5, -.3))):
        box(f'line{k}', (w, h, .005), (x, y, .003), mat('MR_Line', 0xd8a020, 0, .5), rt)
    sign('warn', ['자장 구역', 'MAGNETIC FIELD'], 1.0, .5, (X1 - .09, -1.8, 1.7), 0xf0c020, 0x1a1a1a, rt, rot=(0, 0, PI / 2), fs=60)
    mon = node('wallmon', rt, (X0 + .1, -.5, 1.8)); box('wm_b', (.05, 1.0, .6), (0, 0, 0), M_blackgloss(), mon)
    plane_uv('wm_s', .95, .55, (.03, 0, 0), mat('MR_WMon', 0x0a1a2a, 0, .2, emit=0x2a5a8a, emit_s=1.5), mon, rot=(0, 0, -PI / 2))
    # door
    door = node('door', rt, (X1 - .06, 4.6, 0))
    box('door_leaf', (.1, 1.4, 2.2), (0, -.7, 1.1), mat('MR_Door', 0xc8ced4, .4, .35), door)
    box('door_handle', (.06, .05, .5), (-.08, -1.25, 1.1), M_chrome(), door)
    # control room
    desk = node('desk', rt, (-1.2, 4.0, 0))
    rbox('desk_top', (3.2, .8, .05), (0, 0, .74), mat('MR_Desk', 0xe8e2d8, 0, .4), desk, .01)
    for sx in (-1, 1): box(f'desk_l{sx}', (.05, .7, .72), (sx * 1.5, 0, .36), M_satin(), desk)
    screens = []
    for k in range(3):
        sg = node(f'cscr{k}', desk, (-1.0 + k * 1.0, .2, 1.05), (0, 0, PI))
        box(f'cscr{k}_b', (.6, .04, .38), (0, 0, 0), M_blackgloss(), sg)
        s1 = plane_uv(f'cscr{k}_a', .56, .34, (0, -.025, 0), mat(f'MR_Scr{k}a', 0x0a0a10, 0, .2, emit=(0x8a8a90, 0x2a6aaa, 0x5aaa6a)[k], emit_s=1.2), sg)
        screens.append(sg)
        stick(f'cscr{k}_st', (0, 0, -.2), (0, 0, -.3), .02, M_satin(), sg, 6)
    box('kb', (.45, .15, .02), (0, -.15, .77), M_blackmatte(), desk)
    for k in range(2):
        ch = node(f'chair{k}', rt, (-1.8 + k * 1.2, 4.7, 0), (0, 0, PI))
        rbox(f'ch{k}_s', (.48, .46, .08), (0, 0, .48), mat('MR_Chair', 0x2a3a5a, 0, .7), ch, .03)
        rbox(f'ch{k}_b', (.46, .07, .55), (0, .22, .82), mat('MR_Chair', 0x2a3a5a, 0, .7), ch, .03)
        stick(f'ch{k}_p', (0, 0, .1), (0, 0, .46), .025, M_chrome(), ch, 8)
    lights = node('lights', rt)
    for k in range(2): box(f'clamp{k}', (1.4, .3, .04), (-1.2 + k * 1.4, 4.7, H - .05), glow('MR_CLamp', 0xf4f8ff, 12), lights)
    box('lamp_main', (3.0, .4, .04), (0, 1.6, H - .03), glow('MR_Lamp', 0xf4f8ff, 10), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tbl, 'table', 'location', [(0, (0, -1.9, 0)), (.8, (0, -1.9, 0)), (4.0, (0, -.2, 0)), (D_, (0, -.2, 0))])
    clip(bl, 'scan', 'scale', [(i / 10, (1 + .03 * (1 if (i // 3) % 2 else 0), 1, 1 + .03 * (1 if (i // 3) % 2 else 0))) for i in range(61)])
    for k, sg in enumerate(screens): clip(sg, 'scan', 'rotation_euler', [(0, (0, 0, PI)), (1.5 + k, (0, 0, PI)), (1.6 + k, (0, 0, PI + .0001)), (D_, (0, 0, PI + .0001))])
    clip(door, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (2.0, (0, 0, -1.3)), (4.0, (0, 0, -1.3)), (5.4, (0, 0, 0)), (D_, (0, 0, 0))])
    return rt

def target_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(236, 230, 214))
    cx, cy = W // 2, int(H_ * .42)
    d.ellipse([cx - 60, 40, cx + 60, 170], fill=(30, 30, 30))
    d.polygon([(cx - 150, H_ - 20), (cx - 120, 190), (cx + 120, 190), (cx + 150, H_ - 20)], fill=(30, 30, 30))
    for k, r in enumerate((200, 150, 100, 55, 20)):
        d.ellipse([cx - r, cy - r + 60, cx + r, cy + r + 60], outline=(236, 230, 214), width=6)
    d.text((cx - 8, cy + 40), '10', fill=(236, 230, 214), font=ImageFont.truetype(FK, 40))

def shooting_range(rt):
    X0, X1, Y0, Y1, H = -5, 5, -4, 22, 3.2
    rr = random.Random(2092)
    uv_box(box('floor', (10, 26, .04), (0, 9, -.02), mat('SR_Floor', 0xffffff, 0, .6, tex='concrete_col.jpg'), rt), 3.0)
    box('ceiling', (10, 26, .04), (0, 9, H + .02), mat('SR_Ceil', 0x3a3e44, 0, .9), rt)
    wm = mat('SR_Wall', 0x6a7078, 0, .8)
    for nm, a, b in (('w_l', (X0, Y0), (X0, Y1)), ('w_r', (X1, Y0), (X1, Y1)), ('w_f', (X0, Y0), (X1, Y0)), ('w_b', (X0, Y1), (X1, Y1))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.2)
    for k in range(10): box(f'baffle{k}', (10, .3, .6), (0, 2 + k * 2, H - .4), mat('SR_Baffle', 0x2a2e34, 0, .8), rt, rot=(.7, 0, 0))
    uv_box(box('trap', (10, 1.2, 3.0), (0, Y1 - .7, 1.5), mat('SR_Rubber', 0xffffff, 0, .95, tex=_tex('sr_rubber.jpg', (256, 256), tile_tex((40, 40, 44), (52, 52, 56), 8))), rt), 1.0)
    box('trap_ramp', (10, 2.0, .05), (0, Y1 - 2.0, .5), mat('SR_Steel', 0x4a4e54, .7, .4), rt, rot=(-.4, 0, 0))
    # booths
    N = 6; lw = 1.5; xs = [-(N - 1) * lw / 2 + i * lw for i in range(N)]
    for k in range(N + 1):
        x = -(N) * lw / 2 + k * lw
        box(f'part{k}', (.06, 1.2, 2.0), (x, 0, 1.0), mat('SR_Part', 0x8a7a5a, 0, .7), rt)
        box(f'part{k}_glass', (.03, .6, .8), (x, 0, 1.4), mat('SR_Glass', 0xa8c0c8, 0, .1, alpha=.25), rt)
    rbox('counter', (N * lw, .5, .06), (0, .6, 1.05), mat('SR_Counter', 0x5a4a3a, 0, .5), rt, .01)
    box('counter_front', (N * lw, .04, 1.05), (0, .38, .52), mat('SR_Part', 0x8a7a5a, 0, .7), rt)
    targets = []; flashes = []
    for i, x in enumerate(xs):
        stick(f'track{i}', (x, 0, H - .25), (x, Y1 - 2, H - .25), .025, M_satin(), rt, 6)
        tg = node(f'target{i}', rt, (x, 7 + rr.uniform(-1, 3), 0))
        box(f'tg{i}_car', (.2, .2, .12), (0, 0, H - .32), M_blackmatte(), tg)
        stick(f'tg{i}_rod', (0, 0, H - .38), (0, 0, 1.9), .01, M_satin(), tg, 4)
        box(f'tg{i}_clip', (.5, .02, .04), (0, 0, 1.9), M_satin(), tg)
        plane_uv(f'tg{i}_paper', .45, .62, (0, 0, 1.58), mat('SR_Target', 0xffffff, 0, .8, tex=_tex('sr_target.jpg', (400, 560), target_fn), double=True), tg)
        targets.append(tg)
        box(f'ctl{i}', (.2, .14, .08), (x + .45, .75, 1.12), mat('SR_Ctl', 0x2a2e34, 0, .5), rt)
        box(f'ctl{i}_led', (.12, .005, .03), (x + .45, .679, 1.13), glow('SR_LED', 0x40e060, 4), rt)
        cyl(f'muff{i}_a', .05, .04, (x - .35, .65, 1.08), mat('SR_Muff', 0x1a1a1a, 0, .6), rt, 12, rot=(PI / 2, 0, 0))
        torus(f'muff{i}_band', .07, .01, (x - .35, .67, 1.12), mat('SR_Muff', 0x1a1a1a, 0, .6), rt, 16, 4, rot=(PI / 2, 0, 0), arc=PI)
        box(f'glasses{i}', (.14, .05, .03), (x - .1, .6, 1.09), mat('SR_Glasses', 0xd8c040, 0, .2, alpha=.6), rt)
        fl = node(f'flash{i}', rt, (x, 1.0, 1.35)); sphere(f'flash{i}_s', .06, (0, 0, 0), glow('SR_Flash', 0xffc060, 40), fl, 8, 6, scale=(1, 2.4, 1)); fl.scale = OFF; flashes.append(fl)
    for i, x in enumerate(xs): sign(f'lane_no{i}', [str(i + 1)], .3, .3, (x, .25, 2.4), 0xf0c020, 0x1a1a1a, rt, fs=120)
    # officer booth
    ob = node('officer', rt, (0, -2.6, 0))
    box('ob_wall', (4.0, .1, 1.1), (0, .8, .55), mat('SR_Part', 0x8a7a5a, 0, .7), ob)
    box('ob_glass', (4.0, .03, 1.2), (0, .8, 1.7), mat('SR_Glass', 0xa8c0c8, 0, .1, alpha=.25), ob)
    rbox('ob_desk', (2.4, .7, .05), (0, .3, .75), mat('SR_Counter', 0x5a4a3a, 0, .5), ob, .01)
    box('ob_mon', (.55, .04, .35), (-.5, .45, 1.0), mat('SR_Mon', 0x0a0a10, 0, .2, emit=0x3a6a9a, emit_s=1.2), ob)
    box('ob_mic', (.08, .08, .25), (.3, .4, .88), M_blackmatte(), ob)
    sign('sr_sign', ['KURO 경찰 사격장', '총구는 항상 표적 방향'], 2.6, .5, (0, 1.4, 2.75), 0x1a2a4a, 0xf4f4f0, rt, fs=56)
    warn = node('warn', rt, (3.6, .5, 2.8)); sphere('warn_l', .1, (0, 0, 0), glow('SR_Warn', 0xff2020, 30), warn, 10, 8)
    lights = node('lights', rt)
    for k in range(5): box(f'dl{k}', (8, .2, .04), (0, -2.5 + k * .8, H - .05), glow('SR_Lamp', 0xf0f4ff, 9), lights)
    for k in range(4): box(f'rl{k}', (8, .2, .04), (0, 6 + k * 4, H - .05), glow('SR_Lamp3', 0xfff0d8, 16), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, tg in enumerate(targets):
        x, y0, z = tg.location
        clip(tg, 'targets', 'location', [(0, (x, y0, z)), (.5 + i * .2, (x, y0, z)), (2.5 + i * .2, (x, y0 + 8, z)), (4.0 + i * .2, (x, y0 + 8, z)), (D_, (x, y0, z))])
    for i, fl in enumerate(flashes):
        t0 = .6 + i * .8
        clip(fl, 'flash', 'scale', [(0, OFF), (t0, OFF), (t0 + .04, (1, 1, 1)), (t0 + .1, OFF), (D_, OFF)])
    clip(warn, 'warn', 'scale', [(i / 5, (1, 1, 1) if i % 2 == 0 else OFF) for i in range(31)])
    return rt

for f in (mri_room, shooting_range): f.keep_origin = True
ASSETS = {'ka_set_mri_room': mri_room, 'ka_set_shooting_range': shooting_range}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
