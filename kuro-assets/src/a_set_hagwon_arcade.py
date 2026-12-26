"""Walk-in sets: a cram-school (학원) classroom and a claw-machine arcade (인형뽑기방).
ka_set_hagwon: KURO 학원 classroom (about 8 x 6 m): a wide whiteboard with math written on it, a teacher's podium with a
  laptop, a projector screen rolled up, 6 rows of narrow two-seat desks with chairs, textbooks, pencil cases and
  energy drinks, a wall timetable and a 'D-100' banner, a wall clock, air-conditioner, fluorescent lights and a corridor
  window.  Clips: 'illuminate', 'screen' (projector screen rolls down).
ka_set_claw_arcade: KURO 인형뽑기 arcade (about 6 x 6 m): eight claw machines along the walls with glass cases of plush
  toys, glowing tops and joystick panels, a change machine, a coin-op photo sticker booth, a dance-style rhythm game,
  neon signs, a checker floor and LED ceiling strips.  Clips: 'illuminate', 'claw' (a claw drops, grabs and rises),
  'neon' (neon pulses).
All names fictional (KURO).  run: python3 a_set_hagwon_arcade.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def board_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(246, 248, 248))
    f = ImageFont.truetype(FK, 56); fs = ImageFont.truetype(FK, 40)
    d.text((60, 40), '수학 II  —  미분 단원 총정리', font=f, fill=(30, 60, 160))
    lines = ["f(x) = x³ - 3x² + 2", "f'(x) = 3x² - 6x = 3x(x - 2)", "f'(x) = 0  →  x = 0, 2", "극대 f(0) = 2,  극소 f(2) = -2", "★ 시험에 꼭 나옴!!"]
    for i, t in enumerate(lines): d.text((80, 150 + i * 90), t, font=fs, fill=(200, 30, 30) if '★' in t else (30, 30, 30))
    pts = [(1300 + x, 520 - ((x - 120) / 60) ** 3 * 4 + ((x - 120) / 60) ** 2 * 12) for x in range(0, 360, 6)]
    d.line([(1260, 350), (1700, 350)], fill=(60, 60, 60), width=3); d.line([(1420, 120), (1420, 600)], fill=(60, 60, 60), width=3)
    d.line([(px, min(600, max(120, py - 170))) for px, py in pts], fill=(30, 120, 60), width=5)

def hagwon(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.7
    box('floor', (8, 6, .04), (0, 0, -.02), mat('HG_Floor', 0xffffff, 0, .4, tex=_tex('hg_floor.jpg', (512, 512), tile_tex((200, 196, 186), (170, 166, 158), 4)), coat=.3), rt)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('HG_Ceil', 0xf4f4f0, 0, .8), rt)
    wm = mat('HG_Wall', 0xeceae2, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [(3.6, 4.6, 0, 2.1), (.6, 3.0, 1.2, 2.1)], z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.12)
    box('corr_glass', (.02, 2.4, .9), (X0, -1.2, 1.65), mat('HG_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.15), rt)
    box('corr_wall', (.1, 6, H), (X0 - 2.0, 0, H / 2), mat('HG_Corr', 0xd8dcd8, 0, .7), rt)
    box('corr_floor', (2, 6, .04), (X0 - 1.0, 0, -.02), mat('HG_Floor2', 0xb8b4aa, 0, .4, coat=.3), rt)
    # whiteboard on back wall (+y side facing -y)
    box('wb_frame', (4.6, .04, 1.3), (0, Y1 - .08, 1.5), M_satin(), rt)
    plane_uv('wb_face', 4.5, 1.2, (0, Y1 - .105, 1.5), mat('HG_Board', 0xffffff, 0, .25, tex=_tex('hg_board.jpg', (1800, 480), board_tex), coat=.5), rt)
    box('wb_tray', (4.5, .08, .03), (0, Y1 - .14, .86), M_satin(), rt)
    for q, c in enumerate((0x1a1a1a, 0xd82a2a, 0x2a4ad8)): cyl(f'marker{q}', .01, .12, (-1.8 + q * .15, Y1 - .14, .885), mat(f'HG_Marker{c:06x}', c, 0, .4), rt, 8, rot=(0, PI / 2, 0))
    scr = node('screen', rt, (0, Y1 - .2, 2.6))
    cyl('scr_case', .05, 2.6, (0, 0, 0), M_satin(), rt, 12, rot=(0, PI / 2, 0)).location = (0, Y1 - .2, 2.6)
    plane_uv('scr_cloth', 2.5, 1.6, (0, 0, 0), mat('HG_Screen', 0xf8f8f8, 0, .6, double=True), scr, top=True)
    scr.scale = (1, 1, .02)
    # podium
    pd = node('podium', rt, (2.4, Y1 - .9, 0), (0, 0, PI))
    rbox('pd_body', (.7, .5, 1.05), (0, 0, .525), mat('HG_Podium', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), pd, .02)
    box('pd_top', (.8, .55, .03), (0, 0, 1.07), mat('HG_Podium', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), pd, rot=(-.15, 0, 0))
    rbox('pd_laptop', (.32, .22, .015), (0, .05, 1.1), M_satin(), pd, .005)
    # desks
    for r in range(6):
        for c in range(3):
            x = -2.6 + c * 2.0; y = 1.4 - r * .78
            dk = node(f'desk{r}{c}', rt, (x, y, 0))
            box(f'd{r}{c}_top', (1.4, .42, .03), (0, 0, .74), mat('HG_Desk', 0xe8e0d0, 0, .4), dk)
            for sx in (-1, 1): box(f'd{r}{c}_side{sx}', (.03, .4, .72), (sx * .68, 0, .37), M_satin(), dk)
            box(f'd{r}{c}_modesty', (1.36, .02, .3), (0, .2, .55), mat('HG_DeskFront', 0xc8c0b0, 0, .5), dk)
            r_ = random.Random(r * 10 + c)
            for s in (-1, 1):
                ch = node(f'd{r}{c}_chair{s}', dk, (s * .36, -.4, 0))
                rbox(f'd{r}{c}c{s}_seat', (.4, .4, .03), (0, 0, .45), mat('HG_Chair', 0x2a4a8a, 0, .4), ch, .01)
                rbox(f'd{r}{c}c{s}_back', (.4, .03, .3), (0, -.2, .72), mat('HG_Chair', 0x2a4a8a, 0, .4), ch, .01)
                for qx in (-1, 1):
                    for qy in (-1, 1): stick(f'd{r}{c}c{s}_leg{qx}{qy}', (qx * .17, qy * .17, 0), (qx * .17, qy * .17, .44), .012, M_satin(), ch, 6)
                if r_.random() < .8:
                    bc = (0xd82a2a, 0x2a8a4a, 0xf0a020, 0x2a6ad8)[r_.randrange(4)]
                    box(f'd{r}{c}_book{s}', (.26, .19, .02), (s * .36, -.03, .765), mat(f'HG_Book{bc:06x}', bc, 0, .6), dk, rot=(0, 0, r_.uniform(-.2, .2)))
                    box(f'd{r}{c}_note{s}', (.25, .18, .008), (s * .36 + .05, -.08, .785), mat('HG_Note', 0xf8f8f0, 0, .7), dk, rot=(0, 0, r_.uniform(-.3, .3)))
                if r_.random() < .5: rbox(f'd{r}{c}_pencil{s}', (.18, .05, .04), (s * .36 + .15, .12, .775), mat('HG_Pencil', (0xf0a0c0, 0x3a3a3a)[s > 0], 0, .6), dk, .015)
                if r_.random() < .35: cyl(f'd{r}{c}_can{s}', .028, .12, (s * .36 - .17, .1, .815), mat('HG_Can', (0x1a1a1a, 0x2a8ad0)[s > 0], .8, .3), dk, 12)
    sign('hg_timetable', ['시간표', '18:00 수학', '19:30 영어', '21:00 국어', '22:30 자습'], 1.0, 1.1, (X1 - .07, 1.0, 1.6), (250, 250, 244), (30, 30, 30), rt, rot=(0, 0, -PI / 2), res=(500, 550), emit=0)
    sign('hg_banner', ['수능 D-100  끝까지 KURO 학원과 함께!'], 3.6, .35, (0, Y0 + .07, 2.3), (200, 30, 40), (255, 255, 255), rt, rot=(0, 0, PI), res=(1400, 136), emit=0)
    sign('hg_clock', ['21:47'], .5, .2, (X1 - .07, -1.5, 2.3), (20, 20, 24), (255, 60, 60), rt, rot=(0, 0, -PI / 2), res=(500, 200))
    rbox('aircon', (1.0, .25, .3), (X1 - .2, -.2, 2.35), mat('HG_AC', 0xf4f4f0, 0, .4), rt, .04, rot=(0, 0, PI / 2))
    lights = node('lights', rt)
    for x in (-2.6, 0, 2.6):
        for y in (-1.4, .6, 2.2):
            box(f'fl_fix{x}{y}', (1.25, .2, .05), (x, y, H - .03), mat('HG_Fixture', 0xe8e8e4, .2, .4), rt)
            box(f'fl_tube{x}{y}', (1.2, .12, .02), (x, y, H - .06), glow('HG_Tube', 0xf4fbff, 16), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(scr, 'screen', 'scale', [(0, (1, 1, .02)), (.3, (1, 1, .02)), (2.2, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

PLUSH = (0xf4c8d8, 0xf0e070, 0x8ad0f0, 0xd8a070, 0xf4f4f0, 0xa8e0a0, 0xd0a0e0)

def plush(name, parent, loc, col, r_):
    g = node(name, parent, loc, (0, r_.uniform(-.3, .3), r_.uniform(0, 2 * PI)))
    m = mat(f'CA_Plush{col:06x}', col, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2)
    sphere(f'{name}_b', .07, (0, 0, .06), m, g, 10, 8, scale=(1, .9, 1.1))
    sphere(f'{name}_h', .06, (0, 0, .16), m, g, 10, 8)
    for s in (-1, 1): sphere(f'{name}_e{s}', .022, (s * .04, 0, .21), m, g, 6, 4)
    return g

def claw_machine(name, parent, loc, rz, col, claws):
    g = node(name, parent, loc, (0, 0, rz))
    bm = mat(f'CA_Body{col:06x}', col, .2, .35, coat=.6)
    rbox(f'{name}_base', (.8, .8, .9), (0, 0, .45), bm, g, .03)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'{name}_post{sx}{sy}', (.05, .05, 1.0), (sx * .38, sy * .38, 1.4), bm, g)
    for nm_, sz, lc in (('f', (.72, .01, .98), (0, -.39, 1.4)), ('b', (.72, .01, .98), (0, .39, 1.4)), ('l', (.01, .72, .98), (-.39, 0, 1.4)), ('r', (.01, .72, .98), (.39, 0, 1.4))):
        box(f'{name}_glass{nm_}', sz, lc, mat('CA_Glass', 0xe8f4ff, 0, .02, transm=.95, alpha=.1), g)
    rbox(f'{name}_top', (.82, .82, .28), (0, 0, 2.04), bm, g, .03)
    box(f'{name}_inlight', (.6, .6, .01), (0, 0, 1.89), glow('CA_InLight', 0xfff4ff, 8), g)
    sign(f'ca_top_{name}', ['KURO PICK'], .7, .18, (0, -.415, 2.04), (20, 10, 30), (255, 220, 60), g, res=(600, 150), emit=4)
    box(f'{name}_panel', (.78, .25, .05), (0, -.45, .92), M_blackgloss(), g, rot=(.3, 0, 0))
    stick(f'{name}_stick', (-.15, -.5, .95), (-.15, -.5, 1.06), .008, M_satin(), g, 6)
    sphere(f'{name}_ball', .025, (-.15, -.5, 1.07), mat('CA_Red', 0xe82a2a, 0, .3, coat=.6), g, 10, 8)
    cyl(f'{name}_btn', .03, .02, (.12, -.5, .97), mat('CA_Btn', 0x2ad84a, 0, .3, emit=0x2ad84a, emit_s=2), g, 12, rot=(.3, 0, 0))
    box(f'{name}_chute', (.2, .2, .2), (.25, -.3, .95), mat('CA_Chute', 0x1a1a1a, 0, .5), g)
    r_ = random.Random(hash(name) % 1000)
    for q in range(22):
        x, y = r_.uniform(-.3, .3), r_.uniform(-.3, .3)
        if x > .1 and y < -.1: continue
        plush(f'{name}_p{q}', g, (x, y, .9 + (q % 3) * .07), PLUSH[r_.randrange(len(PLUSH))], r_)
    rail = node(f'{name}_gantry', g, (-.05, .05, 1.82))
    stick(f'{name}_rail', (-.36, 0, .05), (.36, 0, .05), .01, M_satin(), rail, 6)
    cl = node(f'{name}_claw', rail, (0, 0, 0))
    stick(f'{name}_cord', (0, 0, .05), (0, 0, -.1), .003, M_satin(), cl, 4)
    cyl(f'{name}_claw_hub', .03, .04, (0, 0, -.12), M_chrome(), cl, 10)
    for q in range(3):
        a = q * 2 * PI / 3; stick(f'{name}_prong{q}', (0, 0, -.14), (.05 * math.cos(a), .05 * math.sin(a), -.22), .005, M_chrome(), cl, 4)
    claws.append(cl)
    return g

def claw_arcade(rt):
    X0, X1, Y0, Y1, H = -3, 3, -3, 3, 2.8
    box('floor', (6, 6, .04), (0, 0, -.02), mat('CA_Floor', 0xffffff, 0, .3, tex='tile_checker_col.jpg', coat=.5), rt)
    uv_box(rt.children[-1], .6)
    box('ceiling', (6, 6, .04), (0, 0, H + .02), mat('CA_Ceil', 0x14101c, 0, .8), rt)
    wm = mat('CA_Wall', 0x2a1a3a, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(2.4, 3.6, 0, 2.3)], z1=H, m=wm, t=.12)
    claws = []
    cols = (0xe84a8a, 0x4a8ae8, 0xf0c020, 0x3ac87a, 0xa04ae8, 0xf07a2a, 0x2ad0d0, 0xe82a4a)
    for k in range(4): claw_machine(f'cm_b{k}', rt, (-2.1 + k * .95, Y1 - .55, 0), 0, cols[k], claws)
    for k in range(4): claw_machine(f'cm_l{k}', rt, (X0 + .55, 1.3 - k * .95, 0), PI / 2, cols[k + 4], claws)
    # change machine + sticker booth + rhythm game
    rbox('change_m', (.6, .5, 1.6), (X1 - .4, 1.8, .8), mat('CA_Change', 0xd8d8dc, .4, .4), rt, .03)
    sign('ca_change', ['동전 교환'], .45, .14, (X1 - .66, 1.8, 1.4), (30, 30, 30), (255, 220, 60), rt, rot=(0, 0, -PI / 2), res=(450, 140), emit=2)
    bo = node('sticker_booth', rt, (X1 - .8, .1, 0), (0, 0, -PI / 2))
    rbox('bo_body', (1.3, 1.2, 2.2), (0, 0, 1.1), mat('CA_Booth', 0xf4f4f8, 0, .3, coat=.6), bo, .05)
    box('bo_curtain', (.8, .02, 1.5), (0, -.61, .95), mat('CA_Curtain', 0xe84a8a, 0, .9), bo)
    sign('ca_booth', ['KURO SNAP'], 1.0, .25, (0, -.61, 1.95), (232, 74, 138), (255, 255, 255), bo, res=(800, 200), emit=3)
    rg = node('rhythm', rt, (X1 - 1.0, -1.7, 0), (0, 0, -PI / 2))
    box('rg_pad', (1.0, 1.0, .1), (0, -.6, .05), M_blackgloss(), rg)
    for q, (x, y, c) in enumerate(((0, -.3, 0xe82a2a), (0, -.9, 0xe82a2a), (-.3, -.6, 0x2a6ae8), (.3, -.6, 0x2a6ae8))):
        box(f'rg_arrow{q}', (.25, .25, .01), (x, y, .105), glow(f'CA_Arrow{c:06x}', c, 6), rg)
    rbox('rg_cab', (1.0, .5, 2.0), (0, .2, 1.0), mat('CA_Cab', 0x1a1a2e, .3, .4, coat=.6), rg, .04)
    box('rg_screen', (.8, .02, .6), (0, -.06, 1.5), mat('CA_RgScreen', 0x3a1a6a, 0, .2, emit=0x6a2ad8, emit_s=3), rg)
    neon = node('neon', rt)
    sign('ca_neon1', ['인형뽑기'], 1.6, .4, (0, Y0 + .08, 2.25), (14, 6, 20), (255, 60, 180), neon, rot=(0, 0, PI), res=(800, 200), emit=10)
    sign('ca_neon2', ['GAME ZONE'], 1.4, .3, (X1 - .07, -.5, 2.4), (14, 6, 20), (60, 220, 255), neon, rot=(0, 0, -PI / 2), res=(800, 170), emit=10)
    lights = node('lights', rt)
    for x in (-2, 0, 2): box(f'led_strip{x}', (.04, 5.6, .02), (x, 0, H - .02), glow('CA_LED', 0xc8a0ff, 10), lights)
    for y in (-2, 0, 2): box(f'led_strip_y{y}', (5.6, .04, .02), (0, y, H - .02), glow('CA_LED2', 0xff80d0, 8), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    c0 = claws[0]
    clip(c0, 'claw', 'location', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, 0, -.62)), (2.0, (0, 0, -.62)), (3.0, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(c0, 'claw', 'scale', [(0, (1.3, 1.3, 1)), (1.5, (1.3, 1.3, 1)), (1.9, (.7, .7, 1)), (D_, (.7, .7, 1))])
    clip(neon, 'neon', 'scale', [(t, (1, 1, 1) if (t * 3) % 1 < .7 else (1, 1, .97)) for t in [i * .1 for i in range(41)]])
    return rt

for f in (hagwon, claw_arcade): f.keep_origin = True
ASSETS = {'ka_set_hagwon': hagwon, 'ka_set_claw_arcade': claw_arcade}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
