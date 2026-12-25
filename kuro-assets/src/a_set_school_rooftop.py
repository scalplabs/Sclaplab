"""Outdoor sets: school sports ground and rooftop bar.
ka_set_schoolyard: Korean school ground: a dirt field with a white running track, a football pitch with two goals with nets,
  a flag pole with a fictional school flag, concrete spectator steps with a stage roof, a four-storey school building with
  rows of classroom windows, a central clock, a school name sign and an entrance, cherry trees along the fence, a basketball
  hoop and a pull-up bar.  Clips: 'wave' (flag flutters, nets sway), 'tick' (clock hands move), 'illuminate'.
ka_set_rooftop_bar: rooftop lounge at night: wooden deck, glass balustrade, a lit bar counter with a back shelf of bottles and
  stools, lounge sofas with cushions and low tables, tall heaters, planter boxes, festoon string lights between posts and a
  night city skyline all around.  Clips: 'illuminate' (string lights and bar on), 'sway' (string lights swing).
All names fictional (KURO).  run: python3 a_set_school_rooftop.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
import a_yd_kit as K
from a_set_river_alley import skyline_png

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))
def M_pole(): return mat('SR2_Pole', 0x4a4e52, .6, .4)
def M_white(): return mat('SR2_White', 0xf2f2ee, 0, .4)

def net_sheet(name, parent, w, h, d, m):
    """goal net: back panel + top, as a thin grid of tubes"""
    g = node(name, parent)
    for i in range(int(w / .25) + 1):
        x = -w / 2 + i * .25
        stick(f'{name}_v{i}', (x, d, 0), (x, d * .4, h), .006, m, g, 4)
    for j in range(int(h / .25) + 1):
        z = j * .25
        stick(f'{name}_h{j}', (-w / 2, d - (d * .6) * z / h, z), (w / 2, d - (d * .6) * z / h, z), .006, m, g, 4)
    return g

def clock_face(im, d):
    W, H = im.size; d.ellipse([4, 4, W - 4, H - 4], fill=(250, 250, 246), outline=(30, 30, 30), width=10)
    for k in range(12):
        a = k * PI / 6; d.line([(W / 2 + math.sin(a) * 200, H / 2 - math.cos(a) * 200), (W / 2 + math.sin(a) * 230, H / 2 - math.cos(a) * 230)], fill=(30, 30, 30), width=10)

def schoolyard(rt):
    K.reset_protos(); K.BLDG = None
    box('lawn', (140, 120, .1), (0, 0, -.06), mat('S2_Lawn', 0xffffff, 0, .9, tex='grass_col.jpg'), rt)
    uv_box(box('field', (90, 60, .06), (0, 0, -.01), mat('S2_Dirt', 0xc8a87a, 0, .95, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.0), rt), 6)
    # running track oval: two straights + two semicircles, as thin white strips
    lm = mat('S2_Line', 0xf4f4f0, 0, .7)
    for lane in range(5):
        R = 14 + lane * 1.2
        for s in (-1, 1): box(f'trk_straight{lane}{s}', (36, .08, .01), (0, s * R, .025), lm, rt)
        for s in (-1, 1):
            pts = [(s * (18 + R * math.sin(PI * i / 24)), R * math.cos(PI * i / 24), .025) for i in range(25)]
            tube(f'trk_curve{lane}{s}', pts, .04, lm, rt, 4)
    # pitch lines
    for s in (-1, 1): box(f'pitch_goalline{s}', (.1, 20, .01), (s * 17, 0, .026), lm, rt)
    box('pitch_half', (.1, 20, .01), (0, 0, .026), lm, rt)
    torus('pitch_circle', 3.0, .05, (0, 0, .026), lm, rt, 48, 4).scale = (1, 1, .2)
    nets = []
    for s in (-1, 1):
        g = node(f'goal{s}', rt, (s * 17, 0, 0), (0, 0, -PI / 2 * s))
        for x in (-3.66, 3.66): stick(f'goal_post{s}{x}', (x, 0, 0), (x, 0, 2.44), .06, M_white(), g, 12)
        stick(f'goal_bar{s}', (-3.66, 0, 2.44), (3.66, 0, 2.44), .06, M_white(), g, 12)
        for x in (-3.66, 3.66): stick(f'goal_back{s}{x}', (x, 0, 2.44), (x, 1.5, 0), .03, M_white(), g, 8)
        nets.append(net_sheet(f'net{s}', g, 7.3, 2.4, 1.5, mat('S2_Net', 0xf4f4f0, 0, .8)))
    # school building at +y
    by = 38.0; BW, BD, BH = 70, 14, 15.6
    bw = mat('S2_SchoolWall', 0xe8e0d0, 0, .8, tex='concrete_col.jpg')
    uv_box(box('school_mass', (BW, BD, BH), (0, by + BD / 2, BH / 2), bw, rt), 4)
    box('school_roof', (BW + .4, BD + .4, .4), (0, by + BD / 2, BH + .2), mat('S2_Roof', 0x6a8a6a, 0, .7), rt)
    box('school_stripe', (BW + .02, .05, .4), (0, by - .02, 3.8), mat('S2_Stripe', 0x4a7ab8, 0, .5), rt)
    r = random.Random(5)
    for f in range(4):
        z = 1.9 + f * 3.9
        for k in range(22):
            x = -BW / 2 + 2.0 + k * 3.1
            if abs(x) < 4.0: continue
            plane_uv(f'sch_win{f}_{k}', 2.4, 1.8, (x, by - .02, z), mat('S2_Glass', 0x8aa8c0, .3, .08, coat=1), rt)
            box(f'sch_mull{f}_{k}', (.06, .04, 1.8), (x, by - .04, z), M_white(), rt)
            box(f'sch_sill{f}_{k}', (2.5, .15, .06), (x, by - .07, z - .93), M_white(), rt)
    box('entrance', (7, 3, 3.6), (0, by - 1.5, 1.8), mat('S2_Entr', 0xd8d4cc, 0, .7, tex='concrete_col.jpg'), rt)
    box('entrance_door', (4, .05, 2.6), (0, by - 3.02, 1.3), mat('S2_Door', 0x8aa8c0, .3, .08, coat=1, alpha=.8), rt)
    plane_uv('school_name', 10, 1.4, (0, by - 3.03, 4.6), mat('S2_Name', 0xffffff, 0, .5, tex=_tex('s2_name.jpg', (1000, 140), sign_tex('KURO 고등학교', (240, 236, 228), (30, 60, 120), (1000, 140), 100))), rt)
    plane_uv('clock_face', 2.4, 2.4, (0, by - .03, 12.4), mat('S2_Clock', 0xffffff, 0, .4, tex=_tex('s2_clock.jpg', (512, 512), clock_face)), rt)
    hands = []
    for k, (L, w) in enumerate(((.7, .08), (1.0, .05))):
        h = node(f'clock_hand{k}', rt, (0, by - .06, 12.4))
        box(f'clock_hand_m{k}', (w, .02, L), (0, 0, L / 2 - .1), M_blackmatte(), h)
        h.rotation_euler = (0, [1.2, -.6][k], 0)
        hands.append(h)
    # spectator steps + stage roof on the -y side
    for k in range(4): box(f'stand{k}', (30, 1.0, .45 * (k + 1)), (0, -31 - k * 1.0, .225 * (k + 1)), mat('S2_Stand', 0xb8b6b0, 0, .8, tex='concrete_col.jpg'), rt)
    stage = node('stage', rt, (-30, 0, 0))
    box('stage_floor', (6, 10, 1.0), (0, 0, .5), mat('S2_Stage', 0xb8b6b0, 0, .8, tex='concrete_col.jpg'), stage)
    for y in (-4.6, 4.6): stick(f'stage_col{y}', (-2.6, y, 1), (-2.6, y, 5.5), .2, M_white(), stage, 12)
    box('stage_roof', (6.4, 10.6, .3), (0, 0, 5.6), mat('S2_StageRoof', 0x4a7ab8, 0, .5), stage, rot=(0, .12, 0))
    stick('podium_mic', (1.5, 0, 1.0), (1.5, 0, 2.2), .02, M_pole(), stage, 6)
    rbox('podium', (.6, .9, 1.1), (1.5, 0, 1.55), mat('S2_Podium', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), stage, .02)
    # flag pole
    stick('flag_pole', (-26, 9, 0), (-26, 9, 11), .06, M_satin(), rt, 12)
    flag = node('flag', rt, (-26, 9, 10.8))
    bm = bmesh.new(); rows = []
    for j in range(5):
        row = []
        for i in range(9): row.append(bm.verts.new((0, -i * .2, -j * .2)))
        rows.append(row)
    for j in range(4):
        for i in range(8): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    fo = from_bm('flag_cloth', bm, mat('S2_Flag', 0xffffff, 0, .7, double=True, tex=_tex('s2_flag.jpg', (320, 200), lambda im, d: (d.rectangle([0, 0, 320, 200], fill=(30, 70, 160)), d.ellipse([110, 50, 210, 150], fill=(255, 255, 255)), d.text((160, 100), 'K', font=ImageFont.truetype(FB, 64), fill=(30, 70, 160), anchor='mm')))), flag)
    uv_box(fo, 1.6)
    # hoop + pull-up bar
    stick('hoop_post', (32, 18, 0), (32, 18, 3.4), .08, M_pole(), rt, 10)
    rbox('hoop_board', (.05, 1.8, 1.05), (31.7, 18, 3.4), M_white(), rt, .02)
    torus('hoop_ring', .23, .015, (31.4, 18, 3.05), mat('S2_Ring', 0xe85a1a, .4, .4), rt, 24, 6)
    for x in (34, 35.5): stick(f'pullup_post{x}', (x, 10, 0), (x, 10, 2.4), .05, M_pole(), rt, 8)
    stick('pullup_bar', (34, 10, 2.3), (35.5, 10, 2.3), .02, M_chrome(), rt, 8)
    for k in range(10): K.tree_real(rt, (-44 + k * 9.5, -37, 0), k * .9, 'cherry', .9)
    for k in range(4): K.tree_real(rt, (46, -20 + k * 12, 0), k * 1.3, 'zelkova', .9)
    for k in range(90):
        x = -45 + k
        stick(f'fence{k}', (x, -40, 0), (x, -40, 1.8), .02, mat('S2_Fence', 0x3a6a3a, .3, .5), rt, 4)
    stick('fence_rail', (-45, -40, 1.75), (45, -40, 1.75), .03, mat('S2_Fence', 0x3a6a3a, .3, .5), rt, 6)
    D_ = 4.0
    clip(flag, 'wave', 'rotation_euler', [(t, (.12 * math.sin(t * 3.0), 0, .35 * math.sin(t * 2.0))) for t in [i * .25 for i in range(17)]])
    for k, n in enumerate(nets):
        clip(n, 'wave', 'location', [(t, (0, .03 * math.sin(t * 2.2 + k), 0)) for t in [i * .5 for i in range(9)]])
    clip(hands[1], 'tick', 'rotation_euler', [(0, (0, -.6, 0)), (D_, (0, -.6 + 2 * PI / 15, 0))], linear=True)
    clip(hands[0], 'tick', 'rotation_euler', [(0, (0, 1.2, 0)), (D_, (0, 1.2 + PI / 90, 0))], linear=True)

# ================================================================ rooftop bar
def rooftop_bar(rt):
    S = 18.0
    uv_box(box('deck', (S, 12, .2), (0, 0, -.1), mat('RB_Deck', 0xffffff, 0, .55, tex='wood_walnut_col.jpg'), rt), 2.0)
    for k in range(36): box(f'deck_gap{k}', (S, .008, .004), (0, -6 + k * .34, .001), mat('RB_Gap', 0x2a1e14, 0, .8), rt)
    gm = mat('RB_Glass', 0xd8e8f0, 0, .03, transm=.9, alpha=.2)
    for s in (-1, 1):
        box(f'bal_x{s}', (S, .03, 1.1), (0, s * 6, .55), gm, rt)
        stick(f'bal_rail_x{s}', (-S / 2, s * 6, 1.12), (S / 2, s * 6, 1.12), .03, M_satin(), rt, 8)
        box(f'bal_y{s}', (.03, 12, 1.1), (s * S / 2, 0, .55), gm, rt)
        stick(f'bal_rail_y{s}', (s * S / 2, -6, 1.12), (s * S / 2, 6, 1.12), .03, M_satin(), rt, 8)
    # bar
    bar = node('bar', rt, (0, 4.8, 0))
    uv_box(rbox('bar_counter', (6, .8, 1.1), (0, 0, .55), mat('RB_BarWood', 0xffffff, 0, .5, tex='wood_dark_col.jpg'), bar, .02), 1.2)
    rbox('bar_top', (6.2, .95, .06), (0, 0, 1.13), mat('RB_Marble', 0x1a1a1c, 0, .1, coat=1), bar, .01)
    box('bar_led', (6.0, .02, .03), (0, -.41, 1.04), glow('RB_BarLED', 0xffb060, 10), bar)
    rbox('back_shelf', (5.6, .35, 1.6), (0, 1.0, 1.3), mat('RB_Shelf', 0x2a1e14, 0, .5), bar, .02)
    for k in range(3): box(f'shelf_led{k}', (5.4, .02, .02), (0, .82, .75 + k * .5), glow('RB_ShelfLED', 0xffd0a0, 8), bar)
    r = random.Random(4)
    for k in range(3):
        for j in range(16):
            h = r.uniform(.22, .32); col = r.choice((0x2a6a3a, 0x8a4a1a, 0xd8d0b8, 0x1a1a3a, 0xa82a2a))
            lathe(f'bottle{k}_{j}', [(0, 0), (.035, 0), (.037, h * .7), (.014, h * .85), (.012, h), (0, h)], (-2.5 + j * .33, .95, .77 + k * .5), mat(f'RB_Bottle{col:06x}', col, 0, .05, transm=.5, alpha=.8, coat=.5), bar, 12)
    for k in range(6):
        st = node(f'stool{k}', rt, (-2.5 + k * 1.0, 3.9, 0))
        cyl(f'stool_seat{k}', .2, .06, (0, 0, .76), mat('RB_Leather', 0x1a1a1c, 0, .4, coat=.3), st, 20)
        stick(f'stool_post{k}', (0, 0, .02), (0, 0, .76), .025, M_chrome(), st, 8)
        cyl(f'stool_base{k}', .2, .02, (0, 0, 0), M_chrome(), st, 20)
        torus(f'stool_ring{k}', .16, .01, (0, 0, .3), M_chrome(), st, 20, 6)
    # lounge sofas
    sm = mat('RB_Sofa', 0xe8e0d0, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.7)
    for k, (x, y, rz) in enumerate(((-5.5, -2.5, 0), (5.0, -2.5, 0), (-5.5, 1.0, 0))):
        g = node(f'lounge{k}', rt, (x, y, 0), (0, 0, rz))
        rbox(f'lg_seat{k}', (2.4, .9, .4), (0, 0, .2), sm, g, .06, 3)
        rbox(f'lg_back{k}', (2.4, .25, .45), (0, -.4, .62), sm, g, .06, 3)
        for s in (-1, 1): rbox(f'lg_arm{k}{s}', (.25, .9, .25), (s * 1.1, 0, .52), sm, g, .06, 3)
        for j in range(3): rbox(f'lg_cush{k}{j}', (.45, .15, .4), (-.7 + j * .7, -.25, .6), mat(f'RB_Cush{j}', [0x3a6a8a, 0xd8a050, 0x8a3a4a][j], 0, .8), g, .06, 3, rot=(-.3, 0, r.uniform(-.2, .2)))
        rbox(f'lg_table{k}', (1.2, .6, .04), (0, 1.0, .42), mat('RB_TableTop', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), g, .01)
        box(f'lg_table_base{k}', (1.0, .4, .4), (0, 1.0, .2), mat('RB_Shelf', 0x2a1e14, 0, .5), g)
        lathe(f'lg_candle{k}', [(0, 0), (.04, 0), (.045, .1), (0, .1)], (.2, 1.0, .44), mat('RB_CandleGlass', 0xffd090, 0, .05, emit=0xffa040, emit_s=4, alpha=.8), g, 16)
        for j in range(2):
            lathe(f'lg_glass{k}{j}', [(0, 0), (.04, 0), (.005, .01), (.005, .1), (.045, .14), (.05, .2), (0, .16)], (-.2 - j * .15, 1.0, .44), mat('RB_WineGlass', 0xf0f4f4, 0, .02, transm=.9, alpha=.3), g, 16)
    # heaters + planters
    for k, (x, y) in enumerate(((-7.8, -5.2), (7.8, -5.2), (0, -5.2))):
        stick(f'heater_post{k}', (x, y, 0), (x, y, 2.2), .05, M_satin(), rt, 10)
        cyl(f'heater_base{k}', .25, .1, (x, y, 0), M_satin(), rt, 20)
        lathe(f'heater_hood{k}', [(0, .2), (.4, 0), (.42, -.02), (0, .18)], (x, y, 2.2), M_satin(), rt, 24)
        cyl(f'heater_glow{k}', .08, .2, (x, y, 2.0), glow('RB_Heat', 0xff5a10, 10), rt, 12)
    for k in range(4):
        x = -7 + k * 4.6
        rbox(f'planter{k}', (1.6, .5, .55), (x, -5.6, .275), mat('RB_Planter', 0x2a2a2c, .2, .5), rt, .02)
        for j in range(5): sculpt(f'planter_bush{k}{j}', [E((x - .6 + j * .3, -5.6, .7), 1, (.18, .18, .22))], rt, mat('RB_Bush', 0x3a6a2a, 0, .8), res=.03)
    # festoon lights
    fest = node('festoon', rt); posts = [(-8.5, -5.8), (-8.5, 5.8), (8.5, 5.8), (8.5, -5.8)]
    for k, (x, y) in enumerate(posts): stick(f'fest_post{k}', (x, y, 0), (x, y, 3.4), .05, M_blackmatte(), rt, 8)
    swing = []
    for k, ((xa, ya), (xb, yb)) in enumerate(((posts[0], posts[2]), (posts[1], posts[3]), (posts[0], posts[3]), (posts[1], posts[2]))):
        g = node(f'fest_line{k}', fest)
        pts = [(xa + (xb - xa) * t, ya + (yb - ya) * t, 3.35 - .6 * math.sin(PI * t)) for t in [i / 30 for i in range(31)]]
        tube(f'fest_wire{k}', pts, .006, M_blackmatte(), g, 4)
        for i in range(1, 30, 2): sphere(f'fest_bulb{k}_{i}', .045, (pts[i][0], pts[i][1], pts[i][2] - .07), glow('RB_Bulb', 0xffd080, 14), g, 10, 6, (1, 1, 1.25))
        swing.append(g)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    skm = mat('RB_Skyline', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.0, double=True)
    for k, (loc, rz) in enumerate((((0, 120, 18), PI), ((-120, 0, 18), -PI / 2), ((120, 0, 18), PI / 2), ((0, -120, 18), 0))):
        plane_uv(f'skyline{k}', 260, 52, loc, skm, rt, rot=(0, 0, rz))
    box('building_below', (S + .6, 12.6, 30), (0, 0, -15.2), mat('RB_Below', 0x3a3a40, 0, .8, tex='concrete_col.jpg'), rt)
    D_ = 4.0
    clip(fest, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, g in enumerate(swing):
        clip(g, 'sway', 'location', [(t, (0, 0, .03 * math.sin(t * 2.0 + k))) for t in [i * .25 for i in range(17)]])

schoolyard.keep_origin = True
rooftop_bar.keep_origin = True
ASSETS = {'ka_set_schoolyard': schoolyard, 'ka_set_rooftop_bar': rooftop_bar}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
