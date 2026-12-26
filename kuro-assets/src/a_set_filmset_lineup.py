"""Sets: a drama shooting set seen from behind the scenes, and a police lineup room.
ka_set_film_set: KURO 드라마 촬영장 (18 x 14 m sound stage): a three-wall living-room set built on flats with braces
  behind, a dolly track with a camera dolly and cine camera, a boom pole, two big softboxes and a fresnel on stands,
  a director's video village with monitors and folding chairs, cable runs, a sandbag pile and a clapperboard on a
  apple box.  Clips: 'illuminate', 'dolly' (the dolly tracks along the rail), 'boom' (the boom pole swings),
  'tally' (the camera tally lamp and the monitors blink as the take rolls).
ka_set_police_lineup: KURO 경찰서 대면 확인실 (lineup room 6 x 4 m + viewing room 3 m): a height-chart wall with
  number plates, lineup lamps, a one-way mirror, a viewing room with a witness chair, a desk, an intercom and a
  case file.  Clips: 'illuminate', 'lamps' (the lineup lamps switch on in a sweep), 'numbers' (the number plates
  light), 'blinds' (the viewing room blind lifts).
All names fictional.  run: python3 a_set_filmset_lineup.py [name ...]"""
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

def stand(name, parent, loc, h, m):
    g = node(name, parent, loc)
    for k in range(3):
        a = k * 2 * PI / 3
        stick(f'{name}_leg{k}', (0, 0, .7), (.45 * math.cos(a), .45 * math.sin(a), 0), .015, m, g, 6)
    stick(f'{name}_mast', (0, 0, .7), (0, 0, h), .022, m, g, 8)
    return g

def film_set(rt):
    rr = random.Random(2111)
    uv_box(box('floor', (18, 14, .04), (0, 0, -.02), mat('FS_Floor', 0xffffff, 0, .6, tex='concrete_col.jpg'), rt), 3.0)
    box('stage_back', (18, .3, 8), (0, 7, 4), mat('FS_Stage', 0x1a1a1e, 0, .9), rt)
    box('stage_l', (.3, 14, 8), (-9, 0, 4), mat('FS_Stage', 0x1a1a1e, 0, .9), rt)
    box('stage_r', (.3, 14, 8), (9, 0, 4), mat('FS_Stage', 0x1a1a1e, 0, .9), rt)
    box('stage_roof', (18, 14, .3), (0, 0, 8.1), mat('FS_Stage', 0x1a1a1e, 0, .9), rt)
    for k in range(6): stick(f'truss{k}', (-9, -6 + k * 2.4, 7.2), (9, -6 + k * 2.4, 7.2), .08, mat('FS_Truss', 0x5a5e64, .7, .4), rt, 6)
    # living room set (three walls of flats, open to -y)
    st = node('livingset', rt, (0, 3, 0))
    uv_box(box('st_floor', (7.2, 4.8, .2), (0, 0, .1), mat('FS_Oak', 0xffffff, 0, .45, tex='wood_oak_col.jpg', coat=.2), st), 1.0)
    wm = mat('FS_Flat', 0xe8dcc8, 0, .85)
    box('flat_back', (7.2, .1, 2.8), (0, 2.4, 1.6), wm, st)
    box('flat_l', (.1, 4.8, 2.8), (-3.6, 0, 1.6), wm, st)
    box('flat_r', (.1, 4.8, 2.8), (3.6, 0, 1.6), wm, st)
    for k in range(5): box(f'brace{k}', (.05, .9, .05), (-3.0 + k * 1.5, 2.9, 1.4), mat('FS_Pine', 0xc8a878, 0, .7), st, rot=(-.9, 0, 0))
    box('wainscot', (7.2, .12, .9), (0, 2.34, .65), mat('FS_Wain', 0x8a6a4a, 0, .6), st)
    box('win_back', (1.8, .05, 1.3), (1.6, 2.33, 1.8), mat('FS_TransL', 0x9ac0e8, 0, .5, emit=0xc8e0ff, emit_s=2.0), st)
    sofa = node('sofa', st, (-.6, 1.4, .2))
    rbox('sf_base', (2.4, .9, .45), (0, 0, .25), mat('FS_Sofa', 0x6a4a3a, 0, .85), sofa, .08)
    rbox('sf_back', (2.4, .25, .6), (0, .35, .65), mat('FS_Sofa', 0x6a4a3a, 0, .85), sofa, .08)
    for sx in (-1, 1): rbox(f'sf_arm{sx}', (.25, .9, .55), (sx * 1.1, 0, .45), mat('FS_Sofa', 0x6a4a3a, 0, .85), sofa, .08)
    rbox('coffee', (1.1, .6, .06), (-.6, .3, .62), M_walnut(), st, .02)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'coffee_l{sx}{sy}', (.04, .04, .4), (-.6 + sx * .5, .3 + sy * .25, .4), M_walnut(), st)
    lathe('vase', [(.0, 0), (.06, 0), (.09, .1), (.04, .25), (.05, .28)], (-.3, .3, .65), mat('FS_Vase', 0x2a5a8a, .1, .2, coat=1), st, 16, close_top=False)
    box('frame_art', (1.0, .03, .7), (-.6, 2.33, 1.9), mat('FS_Art', 0xd8a85a, 0, .5), st)
    rbox('sideboard', (1.4, .45, .8), (2.4, 2.1, .6), M_walnut(), st, .02)
    lathe('lampshade', [(.18, 0), (.12, .25)], (2.4, 2.1, 1.25), mat('FS_Shade', 0xf4ecd8, 0, .8, emit=0xffe0b0, emit_s=1.0, double=True), st, 20, close_top=False, close_bot=False)
    # dolly track + camera
    for sx in (-1, 1): stick(f'rail{sx}', (-4, -3.0 + sx * .3, .05), (4, -3.0 + sx * .3, .05), .025, M_satin(), rt, 8)
    for k in range(9): box(f'tie{k}', (.08, .8, .05), (-4 + k, -3.0, .025), mat('FS_Pine', 0xc8a878, 0, .7), rt)
    dolly = node('dolly', rt, (-2.5, -3.0, 0))
    box('do_deck', (.9, .8, .12), (0, 0, .2), mat('FS_Dolly', 0x3a3e44, .5, .4), dolly)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'do_wh{sx}{sy}', .06, .05, (sx * .35, sy * .3, .1), M_blackmatte(), dolly, 12, rot=(PI / 2, 0, 0))
    stick('do_col', (0, 0, .26), (0, 0, 1.25), .06, M_satin(), dolly, 10)
    cam = node('cam', dolly, (0, 0, 1.35), (0, 0, 0))
    rbox('cam_body', (.22, .4, .24), (0, 0, 0), M_blackmatte(), cam, .02)
    cyl('cam_lens', .07, .25, (0, .2, 0), M_blackgloss(), cam, 16, rot=(-PI / 2, 0, 0))
    box('cam_matte', (.26, .05, .2), (0, .46, 0), M_blackmatte(), cam)
    box('cam_mon', (.18, .02, .12), (.17, -.1, .1), mat('FS_CMon', 0x0a0a10, 0, .2, emit=0x6a8aa8, emit_s=1.5), cam, rot=(0, 0, .6))
    tally = node('tally', cam, (0, .1, .14)); sphere('tally_l', .015, (0, 0, 0), glow('FS_Tally', 0xff2020, 30), tally, 8, 6)
    cam.rotation_euler = (0, 0, 0)
    # boom
    boom = node('boom', rt, (2.8, -1.6, 0))
    stand('boom_st', boom, (0, 0, 0), 1.9, M_satin())
    bp = node('boom_pole', boom, (0, 0, 1.95), (0, 0, .3))
    stick('bp_rod', (0, -.6, 0), (0, 3.4, .5), .02, M_satin(), bp, 8)
    cyl('bp_mic', .035, .3, (0, 3.4, .45), mat('FS_Mic', 0x6a6a6a, 0, .9), bp, 12, rot=(PI / 2, 0, 0))
    # lights on stands
    lights = node('lights', rt)
    for k, (x, y, rz) in enumerate(((-5.0, -.8, -.9), (4.8, -.4, .9))):
        g = stand(f'soft{k}', rt, (x, y, 0), 2.8, M_satin())
        sb = node(f'soft{k}_box', g, (0, 0, 2.9), (0, 0, rz))
        box(f'soft{k}_frame', (1.4, .3, 1.4), (0, 0, 0), M_blackmatte(), sb)
    for k, (x, y, rz) in enumerate(((-5.0, -.8, -.9), (4.8, -.4, .9))):
        dx = math.sin(rz); dy = -math.cos(rz)
        box(f'softL{k}', (1.3, .02, 1.3), (x - .16 * dx, y - .16 * dy, 2.9), glow('FS_Diff', 0xfff4e8, 8), lights, rot=(0, 0, rz + PI))
    g = stand('fresnel', rt, (-3.2, 5.6, 0), 3.6, M_satin())
    fr = node('fr_head', g, (0, 0, 3.7), (-.5, 0, 0))
    cyl('fr_body', .2, .4, (0, 0, 0), M_blackmatte(), fr, 16, rot=(PI / 2, 0, 0))
    for sx in (-1, 1): box(f'fr_barn{sx}', (.01, .2, .38), (sx * .24, -.3, 0), M_blackmatte(), fr, rot=(0, 0, sx * .5))
    cyl('fr_lens', .17, .01, (0, -.02, 0), glow('FS_Fres', 0xffd8a0, 20), fr, 16, rot=(PI / 2, 0, 0))
    for k in range(4): box(f'work{k}', (.8, .3, .05), (-6 + k * 4, -4, 7.0), glow('FS_Work', 0xf0f0ff, 6), lights)
    lights.scale = OFF
    # video village
    vv = node('village', rt, (-1.5, -5.4, 0), (0, 0, 0))
    box('vv_table', (2.2, .7, .05), (0, 0, .75), mat('FS_Table', 0x2a2a2e, .2, .5), vv)
    for sx in (-1, 1): box(f'vv_leg{sx}', (.05, .6, .72), (sx * 1.0, 0, .36), M_satin(), vv)
    mons = []
    for k in range(2):
        mg = node(f'vmon{k}', vv, (-.5 + k * 1.0, .1, 1.05), (0, 0, PI))
        box(f'vmon{k}_b', (.8, .05, .5), (0, 0, 0), M_blackgloss(), mg)
        plane_uv(f'vmon{k}_s', .74, .44, (0, -.03, 0), mat(f'FS_VMon{k}', 0x0a0a10, 0, .2, emit=(0xc8a878, 0x8aa8c8)[k], emit_s=1.4), mg)
        mons.append(mg)
    for k in range(3):
        ch = node(f'dchair{k}', rt, (-2.5 + k * 1.0, -6.3, 0), (0, 0, PI))
        for sx in (-1, 1):
            stick(f'dc{k}_x{sx}a', (sx * .25, -.2, 0), (sx * .25, .2, .5), .015, M_walnut(), ch, 6)
            stick(f'dc{k}_x{sx}b', (sx * .25, .2, 0), (sx * .25, -.2, .5), .015, M_walnut(), ch, 6)
            stick(f'dc{k}_p{sx}', (sx * .25, .2, .5), (sx * .25, .2, 1.0), .015, M_walnut(), ch, 6)
        box(f'dc{k}_seat', (.5, .4, .02), (0, 0, .52), mat('FS_Canvas', 0x1a1a1a, 0, .8), ch)
        sign(f'dc{k}_back', [('감독', 'KURO', '조감독')[k]], .5, .2, (0, .21, .85), 0x1a1a1a, 0xf4f4f0, ch, rot=(0, 0, PI), fs=80, emit=.6, res=(400, 160))
    # cables and bits
    for k in range(6):
        pts = [(rr.uniform(-6, 6), rr.uniform(-6, 0), .02) for _ in range(2)]
        stick(f'cable{k}', pts[0], pts[1], .015, M_blackmatte(), rt, 4)
    for k in range(5): rbox(f'sandbag{k}', (.4, .25, .14), (5.5 + (k % 3) * .42, -5.5, .07 + (k // 3) * .14), mat('FS_Sand', 0x6a5a3a, 0, .9), rt, .06)
    box('applebox', (.5, .3, .2), (.8, -4.6, .1), mat('FS_Pine', 0xc8a878, 0, .7), rt)
    box('clap', (.28, .02, .22), (.8, -4.6, .32), M_blackmatte(), rt, rot=(-.4, 0, .3))
    sign('stage_sign', ['KURO STUDIO B', '촬영 중 정숙'], 3.0, .7, (6, 6.8, 4.5), 0x8a1a1a, 0xffffff, rt, fs=70, emit=1.5)
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(dolly, 'dolly', 'location', [(0, (-2.5, -3.0, 0)), (.6, (-2.5, -3.0, 0)), (5.0, (2.5, -3.0, 0)), (D_, (2.5, -3.0, 0))])
    clip(cam, 'dolly', 'rotation_euler', [(0, (0, 0, -.35)), (.6, (0, 0, -.35)), (5.0, (0, 0, .35)), (D_, (0, 0, .35))])
    clip(bp, 'boom', 'rotation_euler', [(i / 10, (0, 0, .3 + .25 * math.sin(i / 10 * 1.1))) for i in range(61)])
    clip(tally, 'tally', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for mg in mons: clip(mg, 'tally', 'scale', [(0, (1, 1, 1)), (.9, (1, 1, 1)), (.95, (1, .001, 1)), (1.05, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def height_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(214, 214, 208))
    f1 = ImageFont.truetype(FK, 28)
    for cm in range(0, 241, 5):
        y = H_ - cm * H_ / 240
        lw = 6 if cm % 10 == 0 else 3; ln = W if cm % 50 == 0 else (W * .8 if cm % 10 == 0 else W * .4)
        d.line([(0, y), (ln, y)], fill=(40, 40, 44), width=lw)
        if cm % 10 == 0 and cm > 0: d.text((W - 80, y - 32), str(cm), fill=(40, 40, 44), font=f1)

def police_lineup(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2, 2, 2.9
    uv_box(box('floor', (6, 7.2, .04), (0, -1.6, -.02), mat('PL2_Floor', 0xffffff, 0, .5, tex=_tex('pl2_floor.jpg', (512, 512), tile_tex((100, 102, 106), (80, 82, 86), 4))), rt), 1.0)
    box('ceiling', (6, 7.2, .04), (0, -1.6, H + .02), mat('PL2_Ceil', 0xd8d8d4, 0, .9), rt)
    wm = mat('PL2_Wall', 0xb8bcc0, 0, .8)
    for nm, a, b in (('w_l', (X0, -5.2), (X0, Y1)), ('w_r', (X1, -5.2), (X1, Y1)), ('w_front', (X0, -5.2), (X1, -5.2))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.15)
    # height chart back wall
    for k in range(6):
        plane_uv(f'chart{k}', 1.0, 2.4, (-2.5 + k * 1.0, Y1 - .09, 1.2), mat('PL2_Chart', 0xffffff, 0, .7, tex=_tex('pl2_height.jpg', (256, 1024), height_fn)), rt)
    box('back_wall', (6, .15, H), (0, Y1, H / 2), mat('PL2_Wall', 0xb8bcc0, 0, .8), rt)
    nums = node('numbers', rt)
    for k in range(5):
        sign(f'num{k}', [str(k + 1)], .35, .35, (-2 + k * 1.0, Y1 - .1, 2.55), 0x1a1a1a, 0xf4f4f0, nums, fs=150, emit=2.0, res=(256, 256))
    nums.scale = (1, 1, 1)
    numlit = node('numlit', rt)
    for k in range(5): box(f'nl{k}', (.4, .02, .4), (-2 + k * 1.0, Y1 - .095, 2.55), glow('PL2_NumL', 0xfff0c8, 2), numlit)
    numlit.scale = OFF
    for k in range(5): box(f'mark{k}', (.4, .05, .005), (-2 + k * 1.0, .6, .003), mat('PL2_Mark', 0xf0c020, 0, .5), rt)
    lamps = []
    for k in range(5):
        lg = node(f'llamp{k}', rt, (-2 + k * 1.0, .2, H - .05)); box(f'll{k}', (.5, .5, .04), (0, 0, 0), glow('PL2_LLamp', 0xf4f8ff, 14), lg); lg.scale = OFF; lamps.append(lg)
    # one-way mirror wall at y=-2.0
    wall('mirror_wall', (X0, Y0), (X1, Y0), rt, [(1.0, 5.0, .9, 2.4)], z1=H, m=wm, t=.2)
    box('mirror', (4.0, .03, 1.5), (0, Y0, 1.65), mat('PL2_Mirror2', 0x8a9098, 1.0, .04, alpha=.3), rt)
    # viewing room
    vr = node('viewing', rt, (0, -3.6, 0))
    rbox('vr_desk', (2.6, .6, .05), (0, .95, .74), mat('PL2_Desk', 0x5a4a3a, 0, .5), vr, .01)
    for sx in (-1, 1): box(f'vr_leg{sx}', (.05, .55, .72), (sx * 1.2, .95, .36), M_satin(), vr)
    box('intercom', (.18, .12, .08), (.8, 1.0, .8), mat('PL2_Icom', 0x2a2a2e, .3, .4), vr)
    box('intercom_btn', (.04, .02, .04), (.8, .935, .82), glow('PL2_Btn', 0x40e060, 3), vr)
    box('casefile', (.32, .24, .03), (-.4, .95, .78), mat('PL2_File', 0xd8b878, 0, .7), vr, rot=(0, 0, .2))
    box('photo', (.12, .16, .005), (-.1, .9, .77), mat('PL2_Photo', 0x8a8a90, 0, .4), vr, rot=(0, 0, -.3))
    for k in range(2):
        ch = node(f'vchair{k}', vr, (-.6 + k * 1.2, .1, 0))
        rbox(f'vc{k}_s', (.46, .44, .07), (0, 0, .47), mat('PL2_Chair', 0x2a2a2e, 0, .6), ch, .02)
        rbox(f'vc{k}_b', (.44, .06, .45), (0, -.22, .78), mat('PL2_Chair', 0x2a2a2e, 0, .6), ch, .02)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'vc{k}_l{sx}{sy}', (sx * .19, sy * .19, 0), (sx * .19, sy * .19, .45), .012, M_satin(), ch, 6)
    blind = node('blind', rt, (0, Y0 - .12, 2.4))
    for k in range(14): box(f'slat{k}', (4.0, .04, .008), (0, 0, -k * .105), mat('PL2_Slat', 0xd8d8d0, .2, .5), blind, rot=(.3, 0, 0))
    lights = node('lights', rt)
    box('vr_lamp', (.8, .8, .04), (0, -4.0, H - .04), glow('PL2_VLamp2', 0xffe8c8, 12), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, lg in enumerate(lamps): clip(lg, 'lamps', 'scale', [(0, OFF), (.5 + k * .3, OFF), (.55 + k * .3, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(numlit, 'numbers', 'scale', [(0, OFF), (2.5, OFF), (2.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(blind, 'blinds', 'scale', [(0, (1, 1, 1)), (.6, (1, 1, 1)), (2.4, (1, 1, .08)), (D_, (1, 1, .08))])
    return rt

for f in (film_set, police_lineup): f.keep_origin = True
ASSETS = {'ka_set_film_set': film_set, 'ka_set_police_lineup': police_lineup}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
