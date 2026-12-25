"""Props HD batch 41 (apartment complex / 아파트 단지): security guard booth (window slides, lamp on), parcel lockers (a door opens, box slides),
recycling shed with sorted bins (a bag drops in), lobby entrance with keypad (glass doors slide), notice board (a notice flutters),
bike rack with bicycles (a wheel spins), building number sign (lights up), pergola pavilion with benches, outdoor exercise twister (turns),
complex lamp post with banner (banner waves, lamp glows), apartment facade slice with balconies (window lights switch), food waste bin (lid lifts).
All names fictional (KURO).  run: python3 a_props_hd41.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PI = math.pi

def M_cream(): return mat('AP_Cream', 0xe8e0d0, 0, .7)
def M_brick(): return mat('AP_Brick', 0xffffff, 0, .8, tex='brick_col.jpg' if os.path.exists(os.path.join(TEX, 'brick_col.jpg')) else None)
def M_steel(): return mat('AP_Steel', 0xa8acb0, .9, .35)
def M_green(): return mat('AP_Green', 0x2a6a4a, 0, .5)
def M_wood(): return mat('AP_Wood', 0xffffff, 0, .6, tex='wood_pine_col.jpg')
def M_win(): return mat('AP_Window', 0x9ab8c8, .2, .05, transm=.5, alpha=.6)
def M_lit(): return mat('AP_Lit', 0xffe0a8, 0, .3, emit=0xffd890, emit_s=4)

def notice_tex(seed):
    def f(im, d):
        W, H = im.size; r = random.Random(seed); c = [(252, 252, 246), (255, 246, 200), (230, 244, 255)][seed % 3]
        d.rectangle([0, 0, W, H], fill=c)
        d.text((W / 2, 40), ['NOTICE', 'WATER OUTAGE', 'RECYCLING DAY', 'ELEVATOR CHECK', 'RESIDENTS MEETING'][seed % 5], font=ImageFont.truetype(FB, 34), fill=(200, 30, 30), anchor='mm')
        for i in range(8): d.line([(30, 100 + i * 34), (W - 30 - r.randint(0, 120), 100 + i * 34)], fill=(90, 90, 90), width=6)
        d.text((W / 2, H - 30), 'KURO APT. MANAGEMENT OFFICE', font=ImageFont.truetype(FR, 18), fill=(60, 60, 60), anchor='mm')
    return f

# ================================================================ 1. guard booth
def guard_booth(rt):
    rbox('base', (1.7, 1.5, .1), (0, 0, .05), mat('AP_Conc', 0xb8b4ac, 0, .9), rt, .01)
    rbox('walls', (1.6, 1.4, 2.3), (0, 0, 1.25), M_cream(), rt, .02)
    rbox('roof', (1.9, 1.7, .12), (0, 0, 2.46), mat('AP_RoofGreen', 0x3a5a4a, 0, .6), rt, .02)
    rbox('door', (.75, .03, 1.95), (.35, -.71, 1.07), mat('AP_DoorBrown', 0x6a4a2a, 0, .5), rt, .01)
    stick('door_handle', (.08, -.735, 1.05), (.08, -.735, 1.15), .01, M_steel(), rt, 8)
    box('win_frame', (.62, .04, .7), (-.42, -.7, 1.4), M_steel(), rt)
    box('win_glass_fixed', (.28, .02, .62), (-.57, -.715, 1.4), M_win(), rt)
    sl = node('slider', rt, (-.27, -.73, 1.4))
    box('win_glass', (.3, .02, .62), (0, 0, 0), M_win(), sl)
    box('win_bar', (.02, .03, .62), (.15, 0, 0), M_steel(), sl)
    rbox('sill', (.7, .25, .04), (-.42, -.8, 1.04), M_steel(), rt, .005)
    rbox('sign', (.9, .03, .2), (0, -.72, 2.2), M_green(), rt, .005)
    text_mesh('sign_t', 'SECURITY  101-104', .07, (0, -.737, 2.17), mat('AP_SignW', 0xffffff, 0, .4), rt, .003)
    lamp = sphere('lamp', .06, (.35, -.78, 2.2), mat('AP_LampOff', 0xfff4d8, 0, .2, emit=0xffe2a0, emit_s=0.0), rt, 16, 10, (1, .6, 1))
    lamp_on = sphere('lamp_on', .062, (.35, -.78, 2.2), M_lit(), rt, 16, 10, (1, .6, 1))
    # inside: desk + monitor + radio
    rbox('desk', (1.2, .5, .05), (0, -.35, .8), M_wood(), rt, .005)
    rbox('monitor', (.35, .03, .22), (-.3, -.2, .97), M_blackgloss(), rt, .01)
    rbox('kettle', (.12, .1, .16), (.3, -.3, .91), mat('AP_Kettle', 0xd8d8d8, .6, .3), rt, .02)
    D = 4.0
    clip(sl, 'open', 'location', [(0, (-.27, -.73, 1.4)), (.6, (-.27, -.73, 1.4)), (1.4, (-.56, -.75, 1.4)), (3.0, (-.56, -.75, 1.4)), (D, (-.27, -.73, 1.4))])
    clip(lamp_on, 'open', 'scale', [(0, (.001, .001, .001)), (1.0, (.001, .001, .001)), (1.05, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 2. parcel lockers
def parcel_lockers(rt):
    rbox('cab', (1.6, .5, 1.9), (0, .25, .95), mat('AP_LockerBody', 0xd8dadc, .3, .4), rt, .01)
    cols = [mat('AP_LockerDoor', 0x2a7ac0, .2, .35, coat=.3), mat('AP_LockerDoor2', 0x3a8ad0, .2, .35, coat=.3)]
    doors = []
    for i in range(5):
        for j in range(6):
            if i == 2 and j in (2, 3): continue
            x = -.64 + i * .32; z = .2 + j * .29
            g = node(f'd{i}{j}', rt, (x - .15, 0, z))
            rbox(f'door{i}{j}', (.3, .02, .27), (.15, -.01, 0), cols[(i + j) % 2], g, .006)
            rbox(f'lk{i}{j}', (.02, .01, .05), (.27, -.025, 0), M_blackmatte(), g, .003)
            text_mesh(f'n{i}{j}', f'{i * 6 + j + 1:02d}', .03, (.08, -.0215, .09), mat('AP_LockerNo', 0xffffff, 0, .4), g, .001)
            doors.append(g)
    # touch screen panel in the middle column
    rbox('panel', (.3, .02, .56), (0, -.01, .2 + 2.5 * .29), M_blackgloss(), rt, .01)
    def _scr(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(230, 242, 255)); d.text((W / 2, 50), 'KURO PARCEL', font=ImageFont.truetype(FB, 34), fill=(20, 80, 160), anchor='mm')
        for i in range(3): d.rounded_rectangle([40, 120 + i * 110, W - 40, 200 + i * 110], 14, fill=[(40, 120, 220), (40, 170, 110), (230, 140, 40)][i])
        for i, t in enumerate(('PICK UP', 'DROP OFF', 'HELP')): d.text((W / 2, 160 + i * 110), t, font=ImageFont.truetype(FB, 30), fill=(255, 255, 255), anchor='mm')
    plane_uv('screen', .26, .4, (0, -.0215, .2 + 2.6 * .29), mat('AP_Scr', 0xffffff, 0, .2, tex=_tex('ap_parcel.jpg', (360, 560), _scr), emit_tex=True, emit=0xffffff, emit_s=1.2), rt)
    op = doors[7]
    box_ = rbox('parcel', (.22, .3, .16), (.15, .2, -.03), mat('AP_Cardboard', 0xffffff, 0, .8, tex='cardboard.jpg' if os.path.exists(os.path.join(TEX, 'cardboard.jpg')) else None), op, .004)
    D = 3.0
    clip(op, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.1, (0, 0, -1.8)), (2.4, (0, 0, -1.8)), (D, (0, 0, 0))])

# ================================================================ 3. recycling shed
def recycle_shed(rt):
    for x in (-1.3, 1.3):
        for y in (-.5, .5): stick(f'post{x}{y}', (x, y, 0), (x, y, 2.1), .04, M_steel(), rt, 10)
    rbox('roof', (2.8, 1.3, .06), (0, 0, 2.15), mat('AP_RoofPoly', 0x9ac0d8, 0, .2, transm=.4, alpha=.7), rt, .01, rot=(.05, 0, 0))
    rbox('back', (2.7, .03, 1.5), (0, .5, .9), mat('AP_Mesh', 0x6a7a7a, .6, .5, alpha=.8), rt, .004)
    bins = ((0x2a6ac0, 'PAPER'), (0xe8c01a, 'PLASTIC'), (0x3aa04a, 'GLASS'), (0xc83a2a, 'CANS'), (0x8a8a8a, 'VINYL'))
    tops = []
    for k, (c, lab) in enumerate(bins):
        x = -1.04 + k * .52
        rbox(f'bin{k}', (.46, .6, .9), (x, .1, .45), mat(f'AP_Bin{k}', c, 0, .5, coat=.2), rt, .03)
        rbox(f'bin_lip{k}', (.48, .62, .04), (x, .1, .92), mat(f'AP_BinLip{k}', c, 0, .45), rt, .01)
        rbox(f'label{k}', (.3, .01, .1), (x, -.205, .72), mat('AP_LabelW', 0xffffff, 0, .5), rt, .003)
        text_mesh(f'lab_t{k}', lab, .045, (x, -.212, .7), mat('AP_LabelInk', 0x202020, 0, .5), rt, .002)
        tops.append(x)
    # boxes flattened + bag dropping into vinyl bin
    for k in range(4): rbox(f'flat{k}', (.4, .5, .01), (-1.04, .1, .95 + k * .012), mat('AP_FlatBox', 0xc0a070, 0, .8), rt, .002, rot=(0, 0, .1 * k))
    bag = node('bag', rt, (1.04, -.1, 1.6))
    from a_props_hd2 import sculpt, E
    sculpt('bag_m', [E((0, 0, 0), 1, (.13, .12, .16)), E((0, 0, .17), 1, (.04, .04, .06))], bag, mat('AP_BagBlue', 0x3a6ab0, 0, .3, alpha=.85), .006, uv=.2)
    D = 2.5
    clip(bag, 'drop', 'location', [(0, (1.04, -.1, 1.6)), (.6, (1.04, -.1, 1.6)), (1.0, (1.04, .1, .95)), (D, (1.04, .1, .95))])

# ================================================================ 4. lobby entrance with keypad
def lobby_entrance(rt):
    rbox('frame_l', (.6, .4, 2.6), (-1.1, 0, 1.3), mat('AP_Granite', 0x6a6466, 0, .35, coat=.3, ntex='stone_gray_nrm.jpg', nstr=.4), rt, .01)
    rbox('frame_r', (.6, .4, 2.6), (1.1, 0, 1.3), mat('AP_Granite', 0x6a6466, 0, .35, coat=.3, ntex='stone_gray_nrm.jpg', nstr=.4), rt, .01)
    rbox('lintel', (2.8, .4, .4), (0, 0, 2.8), mat('AP_Granite', 0x6a6466, 0, .35, coat=.3), rt, .01)
    text_mesh('dong', 'KURO 101', .16, (0, -.205, 2.75), mat('AP_Gold', 0xd8b04a, 1, .3), rt, .02)
    box('track', (1.6, .1, .04), (0, 0, 2.58), M_steel(), rt)
    gl = mat('AP_DoorGlass', 0xd8ecf4, 0, .02, transm=.95, alpha=.35)
    doors = []
    for s in (-1, 1):
        g = node(f'door{s}', rt, (s * .4, 0, 0))
        box(f'dg{s}', (.78, .02, 2.5), (0, 0, 1.27), gl, g)
        box(f'df_v{s}', (.03, .04, 2.5), (-s * .38, 0, 1.27), M_steel(), g)
        box(f'df_b{s}', (.78, .04, .1), (0, 0, .07), M_steel(), g)
        stick(f'dh{s}', (-s * .33, -.04, .9), (-s * .33, -.04, 1.3), .012, M_steel(), g, 8)
        doors.append((g, s))
    # keypad pillar
    kp = node('keypad', rt, (-1.1, -.21, 1.25))
    rbox('kp_body', (.18, .02, .32), (0, 0, 0), M_blackgloss(), kp, .01)
    for i in range(4):
        for j in range(3): rbox(f'key{i}{j}', (.035, .006, .03), (-.05 + j * .05, -.012, .06 - i * .045), mat('AP_Key', 0xc8ccd0, .6, .3), kp, .003)
    rbox('kp_scr', (.14, .006, .05), (0, -.012, .12), mat('AP_KPScr', 0x40a0ff, 0, .2, emit=0x40a0ff, emit_s=2), kp, .003)
    rbox('mat', (1.6, 1.0, .015), (0, -.8, .0075), mat('AP_Mat', 0x3a3a3a, 0, .9, ntex='fabric_red_nrm.jpg', nstr=1.5), rt, .005)
    D = 4.0
    for g, s in doors:
        clip(g, 'open', 'location', [(0, (s * .4, 0, 0)), (.8, (s * .4, 0, 0)), (1.6, (s * 1.1, .02, 0)), (3.0, (s * 1.1, .02, 0)), (D, (s * .4, 0, 0))])

# ================================================================ 5. notice board
def notice_board(rt):
    for x in (-.65, .65): stick(f'leg{x}', (x, 0, 0), (x, 0, 1.9), .03, M_steel(), rt, 10)
    rbox('board', (1.4, .05, 1.0), (0, 0, 1.35), M_green(), rt, .01)
    rbox('cork', (1.3, .02, .9), (0, -.025, 1.35), mat('AP_Cork', 0xb88a5a, 0, .9, ntex='stone_gray_nrm.jpg', nstr=.5), rt, .005)
    box('glass', (1.3, .01, .9), (0, -.06, 1.35), mat('AP_BoardGlass', 0xffffff, 0, 0, transm=1, alpha=.2), rt)
    rbox('roof', (1.6, .3, .05), (0, -.05, 1.9), M_green(), rt, .01, rot=(.2, 0, 0))
    flap = None
    for k in range(6):
        x = -.45 + (k % 3) * .45; z = 1.58 - (k // 3) * .45
        g = node(f'note{k}', rt, (x, -.038, z + .17), (0, (k - 2.5) * .03, 0))
        plane_uv(f'paper{k}', .32, .36, (0, 0, -.18), mat(f'AP_Note{k}', 0xffffff, 0, .8, tex=_tex(f'ap_notice{k}.jpg', (360, 420), notice_tex(k))), g)
        sphere(f'pin{k}', .008, (0, -.006, -.015), mat('AP_Pin', [0xd83a3a, 0x3a6ad8, 0xe8c01a][k % 3], 0, .3), g, 10, 6)
        if k == 4: flap = g
    D = 2.0
    clip(flap, 'flutter', 'rotation_euler', [(i * D / 8, (.15 * math.sin(i * PI / 4) - .1, 0, 0)) for i in range(9)])

# ================================================================ 6. bike rack with bikes
def _bike(name, parent, loc, col):
    g = node(name, parent, loc)
    fm = mat(f'AP_Frame_{name}', col, .5, .35, coat=.4)
    wheels = []
    for k, y in enumerate((-.52, .52)):
        w = node(f'{name}_w{k}', g, (0, y, .34))
        torus(f'{name}_tire{k}', .32, .018, (0, 0, 0), M_rubber(), w, 40, 8, (0, PI / 2, 0))
        torus(f'{name}_rim{k}', .3, .008, (0, 0, 0), M_steel(), w, 40, 6, (0, PI / 2, 0))
        for j in range(12):
            a = 2 * PI * j / 12; stick(f'{name}_sp{k}{j}', (0, 0, 0), (0, math.cos(a) * .3, math.sin(a) * .3), .0015, M_steel(), w, 4)
        cyl(f'{name}_hub{k}', .025, .06, (-.03, 0, 0), M_steel(), w, 12, rot=(0, PI / 2, 0))
        wheels.append(w)
    pts = {'bb': (0, 0, .34), 'seat': (0, .2, .82), 'head': (0, -.38, .85), 'rear': (0, .52, .34), 'front': (0, -.52, .34)}
    for a, b in (('bb', 'seat'), ('bb', 'head'), ('seat', 'head'), ('bb', 'rear'), ('seat', 'rear'), ('head', 'front')):
        stick(f'{name}_{a}{b}', pts[a], pts[b], .016, fm, g, 10)
    rbox(f'{name}_saddle', (.1, .24, .05), (0, .22, .87), M_blackmatte(), g, .02)
    stick(f'{name}_bar', (-.25, -.38, .95), (.25, -.38, .95), .012, M_steel(), g, 8)
    stick(f'{name}_stem', (0, -.38, .85), (0, -.38, .95), .014, M_steel(), g, 8)
    lathe(f'{name}_basket', [(0, 0), (.16, 0), (.18, .2), (0, .2)], (0, -.66, .7), mat('AP_Basket', 0x2a2a2a, .5, .5, alpha=.7), g, 16, close_top=False) if col == 0xe8e2d4 else None
    return g, wheels

def bike_rack(rt):
    for k in range(5): torus(f'rack{k}', .3, .02, (-1.0 + k * .5, 0, .3), M_steel(), rt, 32, 8, (0, PI / 2, 0), arc=PI)
    box('rack_rail', (2.3, .04, .04), (0, 0, .02), M_steel(), rt)
    spin = None
    for k, (x, col) in enumerate(((-1.0, 0xc83a2a), (-.5, 0x2a6ac0), (.5, 0xe8e2d4), (1.0, 0x2a2a2a))):
        g, wheels = _bike(f'bike{k}', rt, (x + .06, -.1, 0), col)
        if k == 1: spin = wheels[0]
    D = 2.0
    clip(spin, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (2 * PI, 0, 0))], linear=True)

# ================================================================ 7. building number sign
def dong_sign(rt):
    rbox('panel', (1.4, .12, 1.6), (0, 0, .8), mat('AP_SignPanel', 0xf4f0e8, 0, .5), rt, .02)
    rbox('band', (1.4, .125, .4), (0, 0, 1.4), mat('AP_SignBand', 0x14326a, 0, .4), rt, .02)
    text_mesh('brand', 'KURO HILLS', .15, (0, -.065, 1.33), mat('AP_SignGold', 0xd8b04a, 1, .3), rt, .015)
    lit = mat('AP_SignLit', 0x2a2a2a, 0, .4, emit=0xffffff, emit_s=0)
    num = text_mesh('num', '101', .5, (0, -.065, .55), mat('AP_SignNum', 0x14326a, 0, .4), rt, .03)
    num_glow = text_mesh('num_glow', '101', .5, (0, -.069, .55), mat('AP_SignNumLit', 0xfff4d8, 0, .3, emit=0xfff2d0, emit_s=6), rt, .025)
    D = 3.0
    clip(num_glow, 'light', 'scale', [(0, (.001, .001, .001)), (1.0, (.001, .001, .001)), (1.1, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 8. pergola pavilion
def pergola(rt):
    rbox('deck', (3.0, 2.4, .12), (0, 0, .06), M_wood(), rt, .01)
    for x in (-1.35, 1.35):
        for y in (-1.05, 1.05): rbox(f'col{x}{y}', (.14, .14, 2.3), (x, y, 1.27), M_wood(), rt, .01)
    for y in (-1.05, 1.05): rbox(f'beam{y}', (3.0, .14, .18), (0, y, 2.45), M_wood(), rt, .01)
    for k in range(11): rbox(f'rafter{k}', (.08, 2.6, .12), (-1.4 + k * .28, 0, 2.6), M_wood(), rt, .008)
    for s in (-1, 1):
        rbox(f'bench{s}', (2.4, .4, .06), (0, s * .75, .5), M_wood(), rt, .01)
        for x in (-1.0, 0, 1.0): rbox(f'bleg{s}{x}', (.08, .35, .44), (x, s * .75, .28), M_wood(), rt, .005)
    leaves = mat('AP_Vine', 0x3a7a3a, 0, .6)
    r = random.Random(3)
    for k in range(80):
        sphere(f'leaf{k}', r.uniform(.06, .12), (r.uniform(-1.4, 1.4), r.uniform(-1.2, 1.2), 2.7 + r.uniform(0, .08)), leaves, rt, 8, 6, (1, 1, .5))

# ================================================================ 9. outdoor exercise twister
def exercise_twister(rt):
    yel = mat('AP_ExYellow', 0xe8c01a, .3, .4, coat=.4); blu = mat('AP_ExBlue', 0x2a6ac0, .3, .4, coat=.4)
    cyl('base', .5, .05, (0, 0, 0), mat('AP_RubberMat', 0x3a6a4a, 0, .9), rt, 48)
    stick('post', (0, 0, 0), (0, 0, 1.3), .05, blu, rt, 16)
    stick('bar', (-.4, 0, 1.2), (.4, 0, 1.2), .025, yel, rt, 12)
    for s in (-1, 1): stick(f'bar_d{s}', (s * .4, 0, 1.2), (s * .4, -.15, 1.05), .025, yel, rt, 12)
    top = node('disc', rt, (0, -.4, .12))
    cyl('disc_m', .22, .04, (0, 0, 0), yel, top, 32)
    for k in range(8):
        a = 2 * PI * k / 8; rbox(f'grip{k}', (.04, .1, .01), (math.cos(a) * .14, math.sin(a) * .14, .045), M_blackmatte(), top, .003, rot=(0, 0, a))
    stick('disc_post', (0, -.4, 0), (0, -.4, .12), .03, blu, rt, 12)
    rbox('sign', (.3, .02, .2), (0, .06, 1.0), mat('AP_ExSign', 0xffffff, 0, .5), rt, .005)
    text_mesh('sign_t', 'WAIST TWISTER', .025, (0, .049, 1.0), mat('AP_ExInk', 0x202020, 0, .5), rt, .001)
    D = 2.0
    clip(top, 'twist', 'rotation_euler', [(0, (0, 0, -.8)), (D / 2, (0, 0, .8)), (D, (0, 0, -.8))])

# ================================================================ 10. complex lamp post with banner
def complex_lamp(rt):
    blk = mat('AP_LampBlack', 0x222428, .6, .4)
    cyl('base', .15, .4, (0, 0, 0), blk, rt, 24, r2=.08)
    stick('pole', (0, 0, .4), (0, 0, 3.6), .045, blk, rt, 16)
    lathe('head', [(0, 0), (.06, 0), (.25, -.08), (.27, -.12), (.0, -.12)], (0, 0, 3.75), blk, rt, 32, close_bot=False)
    stick('neck', (0, 0, 3.6), (0, 0, 3.75), .03, blk, rt, 10)
    glow = sphere('glow', .2, (0, 0, 3.64), mat('AP_LampGlow', 0xfff0d0, 0, .2, emit=0xffe8c0, emit_s=8), rt, 24, 12, (1, 1, .3))
    ban = node('banner', rt, (.05, 0, 3.0))
    stick('ban_arm1', (0, 0, 0), (.5, 0, 0), .012, blk, ban, 8); stick('ban_arm2', (0, 0, -1.0), (.5, 0, -1.0), .012, blk, ban, 8)
    def _ban(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(20, 50, 106)); d.text((W / 2, H * .2), 'KURO', font=ImageFont.truetype(FB, 70), fill=(216, 176, 74), anchor='mm')
        d.text((W / 2, H * .35), 'HILLS', font=ImageFont.truetype(FB, 60), fill=(255, 255, 255), anchor='mm')
        d.ellipse([W * .2, H * .5, W * .8, H * .5 + W * .6], outline=(216, 176, 74), width=8); d.text((W / 2, H * .9), 'HAPPY HOME', font=ImageFont.truetype(FR, 36), fill=(255, 255, 255), anchor='mm')
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); cols, rows = 10, 16
    for j in range(rows + 1):
        for i in range(cols + 1): bm.verts.new((.02 + .46 * i / cols, 0, -.02 - .96 * j / rows))
    bm.verts.ensure_lookup_table()
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i; f = bm.faces.new((bm.verts[a], bm.verts[a + 1], bm.verts[a + cols + 2], bm.verts[a + cols + 1]))
            for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uvl].uv = (u / cols, 1 - v / rows)
    bo = from_bm('banner_m', bm, mat('AP_Banner', 0xffffff, 0, .7, tex=_tex('ap_banner.jpg', (400, 800), _ban), double=True), ban); shade(bo, True, 40)
    D = 3.0
    clip(ban, 'wave', 'rotation_euler', [(i * D / 8, (0, 0, .18 * math.sin(i * PI / 4))) for i in range(9)])

# ================================================================ 11. apartment facade slice
def apt_facade(rt):
    floors = 6; W = 6.0; H = 2.8
    wall = M_cream()
    rbox('slab_base', (W + .4, 1.4, .3), (0, .3, .15), mat('AP_Conc', 0xb8b4ac, 0, .9), rt, .01)
    rbox('wall', (W, .3, floors * H), (0, .45, .3 + floors * H / 2), wall, rt, .01)
    rbox('roof', (W + .3, 1.6, .25), (0, .2, .3 + floors * H + .12), mat('AP_RoofTrim', 0x9a948a, 0, .7), rt, .01)
    text_mesh('roof_name', 'KURO HILLS  101', .5, (0, -.61, .3 + floors * H - .2), mat('AP_RoofName', 0x14326a, 0, .4), rt, .05)
    lights = []
    r = random.Random(5)
    for f in range(floors):
        z = .3 + f * H
        rbox(f'slab{f}', (W, 1.2, .2), (0, -.3, z + .1), wall, rt, .01)
        rbox(f'rail{f}', (W, .04, .9), (0, -.88, z + .65), mat('AP_RailGlass', 0xa8c8d8, 0, .05, transm=.6, alpha=.5), rt, .005)
        box(f'rail_top{f}', (W, .06, .05), (0, -.88, z + 1.12), M_steel(), rt)
        for u in range(3):
            x = -2.0 + u * 2.0
            box(f'win{f}{u}', (1.7, .04, 1.9), (x, .29, z + 1.25), M_win(), rt)
            box(f'mull{f}{u}', (.05, .06, 1.9), (x, .28, z + 1.25), M_steel(), rt)
            on = r.random() < .5
            lw = box(f'lit{f}{u}', (1.66, .02, 1.86), (x, .32, z + 1.25), M_lit(), rt)
            if f > 0 and r.random() < .5:
                for j in range(3): box(f'plant{f}{u}{j}', (.2, .2, .3), (x - .5 + j * .5, -.7, z + .35), mat('AP_Pot', 0x6a4a2a, 0, .7), rt)
            lights.append((lw, on, f * 3 + u))
        for s in (-1, 1): box(f'ac{f}{s}', (.8, .5, .6), (s * 2.6, -.6, z + .5), mat('AP_AC', 0xe8e8e4, 0, .5), rt)
    D = 6.0
    for lw, on, k in lights:
        t = .4 + (k * 0.37) % 5
        a, b = ((.001, .001, .001), (1, 1, 1)) if not on else ((1, 1, 1), (.001, .001, .001))
        clip(lw, 'evening', 'scale', [(0, a), (t - .001, a), (t, b), (D, b)])

# ================================================================ 12. food waste bin
def food_waste_bin(rt):
    rbox('body', (.6, .55, .9), (0, 0, .45), mat('AP_FoodBin', 0x8a8a3a, 0, .5, coat=.2), rt, .03)
    rbox('card_reader', (.14, .02, .12), (.18, -.285, .75), M_blackgloss(), rt, .01)
    sphere('reader_led', .006, (.18, -.296, .79), mat('AP_LED', 0x40ff60, 0, .2, emit=0x40ff60, emit_s=6), rt, 8, 6)
    rbox('weigh_scr', (.1, .01, .05), (.18, -.29, .68), mat('AP_Weigh', 0x40a0ff, 0, .2, emit=0x40a0ff, emit_s=2), rt, .003)
    rbox('sticker', (.3, .01, .2), (-.12, -.281, .55), mat('AP_StickerW', 0xffffff, 0, .5), rt, .004)
    text_mesh('st_t', 'FOOD WASTE', .035, (-.12, -.288, .58), mat('AP_StickerInk', 0x3a7a3a, 0, .5), rt, .001)
    text_mesh('st_t2', 'RFID  KURO', .025, (-.12, -.288, .52), mat('AP_StickerInk', 0x3a7a3a, 0, .5), rt, .001)
    lid = node('lid', rt, (0, .27, .9))
    rbox('lid_m', (.62, .57, .05), (0, -.27, .025), mat('AP_FoodBinLid', 0x6a6a2a, 0, .45), lid, .02)
    rbox('lid_handle', (.2, .04, .03), (0, -.5, .06), M_blackmatte(), lid, .01)
    D = 3.0
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.1, (-1.2, 0, 0)), (2.2, (-1.2, 0, 0)), (D, (0, 0, 0))])

_NAMES = ('guard_booth', 'parcel_lockers', 'recycle_shed', 'lobby_entrance', 'notice_board', 'bike_rack', 'dong_sign', 'pergola', 'exercise_twister',
          'complex_lamp', 'apt_facade', 'food_waste_bin')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
