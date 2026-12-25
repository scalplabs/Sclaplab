"""Props HD batch 40 (bank branch / 은행 창구): teller window with glass and pass tray (tray slides), queue ticket machine (ticket prints),
number board over the counters (number changes), cash counting tray with banded notes (stack grows), signing pad with chained pen (pen sways),
deposit slip stand, safe deposit box wall (one box slides out), passbook printer (passbook feeds in), queue rope posts,
branch sign with logo (glows), coin sorter (coins drop), security guard podium with monitor (screen blinks).
All brands and currency fictional (KURO BANK, K-won).  run: python3 a_props_hd40.py [name ...]"""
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
NAVY = 0x14326a; GOLD = 0xd8b04a

def M_counter(): return mat('BK_Counter', 0xffffff, 0, .35, tex='marble_white.jpg' if os.path.exists(os.path.join(TEX, 'marble_white.jpg')) else None, coat=.5)
def M_navy(): return mat('BK_Navy', NAVY, 0, .4, coat=.3)
def M_gold(): return mat('BK_Gold', GOLD, 1, .3)
def M_steel(): return mat('BK_Steel', 0xb8bcc0, .95, .3)

def _note(val, col):
    def f(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=col)
        d.rectangle([10, 10, W - 10, H - 10], outline=(255, 255, 255), width=4)
        d.ellipse([W * .62, H * .15, W * .92, H * .85], outline=(255, 255, 255), width=5)
        d.text((W * .3, H * .35), f'{val:,}', font=ImageFont.truetype(FB, int(H * .32)), fill=(255, 255, 255), anchor='mm')
        d.text((W * .3, H * .72), 'KURO BANK', font=ImageFont.truetype(FB, int(H * .15)), fill=(255, 255, 255), anchor='mm')
    return f
def _num_tex(n, color=(255, 70, 40), bg=(10, 10, 10)):
    def f(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=bg)
        d.text((W / 2, H / 2), n, font=ImageFont.truetype(FB, int(H * .7)), fill=color, anchor='mm')
    return f

def note_stack(name, parent, loc, val, col, n=12, rot=0):
    g = node(name, parent, loc, (0, 0, rot))
    m = mat(f'BK_Note{val}', 0xffffff, 0, .7, tex=_tex(f'bk_note{val}.jpg', (520, 240), _note(val, col)))
    box(f'{name}_b', (.15, .07, .0012 * n), (0, 0, .0006 * n), mat(f'BK_NoteEdge{val}', 0xe8e4d6, 0, .8), g)
    plane_uv(f'{name}_top', .15, .07, (0, 0, .0012 * n + .0002), m, g, rot=(-PI / 2, 0, 0))
    box(f'{name}_band', (.025, .072, .0012 * n + .002), (0, 0, .0006 * n), mat('BK_Band', 0xf4f0e0, 0, .7), g)
    return g

# ================================================================ 1. teller window
def teller_window(rt):
    rbox('counter', (1.4, .7, 1.05), (0, 0, .525), M_counter(), rt, .02)
    rbox('counter_top', (1.45, .75, .04), (0, 0, 1.07), mat('BK_Top', 0x3a3a40, 0, .25, coat=.6), rt, .01)
    gl = mat('BK_Glass', 0xffffff, 0, 0, transm=1, ior=1.45, alpha=.3)
    box('glass', (1.4, .012, .75), (0, 0, 1.5), gl, rt)
    for x in (-.7, .7): box(f'post{x}', (.03, .03, .78), (x, 0, 1.48), M_steel(), rt)
    box('glass_top', (1.42, .04, .03), (0, 0, 1.88), M_steel(), rt)
    for k in range(5): cyl(f'hole{k}', .006, .014, (-.03 + k * .015, .0, 1.42), M_blackmatte(), rt, 12, rot=(PI / 2, 0, 0))
    rbox('tray_well', (.36, .5, .02), (0, 0, 1.06), M_steel(), rt, .005)
    tray = node('tray', rt, (0, -.1, 1.075))
    rbox('tray_m', (.32, .22, .01), (0, 0, 0), M_steel(), tray, .004)
    note_stack('tray_notes', tray, (0, 0, .006), 50000, (200, 150, 40), 6, .1)
    rbox('nameplate', (.25, .06, .07), (.45, -.3, 1.12), M_navy(), rt, .005, rot=(-.3, 0, 0))
    text_mesh('np_t', 'TELLER 3', .025, (.45, -.333, 1.12), mat('BK_GoldInk', GOLD, 1, .3), rt, .002, rot=(PI / 2 - .3, 0, 0))
    rbox('monitor', (.42, .03, .27), (-.35, .2, 1.3), M_blackgloss(), rt, .01)
    stick('mon_post', (-.35, .22, 1.09), (-.35, .22, 1.17), .015, M_blackmatte(), rt, 8)
    D = 3.0
    clip(tray, 'pass', 'location', [(0, (0, -.1, 1.075)), (.5, (0, -.1, 1.075)), (1.3, (0, .12, 1.075)), (2.2, (0, .12, 1.075)), (D, (0, -.1, 1.075))])

# ================================================================ 2. queue ticket machine
def ticket_machine(rt):
    rbox('body', (.4, .3, 1.15), (0, 0, .575), M_navy(), rt, .03)
    rbox('screen_bezel', (.32, .02, .22), (0, -.145, .95), M_blackgloss(), rt)
    plane_uv('screen', .3, .2, (0, -.1552, .95), mat('BK_TkScr', 0xffffff, 0, .2, tex=_tex('bk_tk_scr.jpg', (600, 400), lambda im, d: (d.rectangle([0, 0, 600, 400], fill=(240, 246, 255)), d.text((300, 60), 'KURO BANK', font=ImageFont.truetype(FB, 54), fill=(20, 50, 106), anchor='mm'), [d.rounded_rectangle([60, 120 + i * 90, 540, 190 + i * 90], 14, fill=[(40, 120, 220), (40, 170, 110), (230, 140, 40)][i]) or d.text((300, 155 + i * 90), ['DEPOSIT / WITHDRAW', 'LOANS', 'FOREIGN EXCHANGE'][i], font=ImageFont.truetype(FB, 32), fill=(255, 255, 255), anchor='mm') for i in range(3)])), emit_tex=True, emit=0xffffff, emit_s=1.2), rt)
    rbox('slot', (.12, .02, .015), (0, -.151, .72), M_blackmatte(), rt, .003)
    text_mesh('logo', 'KURO BANK', .045, (0, -.152, 1.08), mat('BK_GoldInk', GOLD, 1, .3), rt, .002)
    tk = node('ticket', rt, (0, -.155, .72))
    t = plane_uv('ticket_m', .08, .1, (0, 0, -.05), mat('BK_Ticket', 0xffffff, 0, .7, tex=_tex('bk_ticket.jpg', (300, 380), lambda im, d: (d.rectangle([0, 0, 300, 380], fill=(252, 252, 248)), d.text((150, 50), 'KURO BANK', font=ImageFont.truetype(FB, 30), fill=(20, 50, 106), anchor='mm'), d.text((150, 170), '127', font=ImageFont.truetype(FB, 120), fill=(20, 20, 20), anchor='mm'), d.text((150, 290), 'WAITING  6', font=ImageFont.truetype(FR, 28), fill=(80, 80, 80), anchor='mm')))), tk, rot=(.25, 0, 0))
    D = 2.5
    clip(tk, 'print', 'scale', [(0, (1, 1, .01)), (.4, (1, 1, .01)), (1.2, (1, 1, 1)), (2.0, (1, 1, 1)), (2.1, (1, 1, .01)), (D, (1, 1, .01))])

# ================================================================ 3. number board
def number_board(rt):
    rbox('board', (1.6, .08, .4), (0, 0, .2), mat('BK_BoardBlk', 0x141418, 0, .3, coat=.5), rt, .01)
    numbers = []
    for k, win in enumerate((1, 2, 3)):
        x = -.53 + k * .53
        plane_uv(f'win{win}', .18, .08, (x - .14, -.041, .28), mat(f'BK_Win{win}', 0xffffff, 0, .4, tex=_tex(f'bk_win{win}.jpg', (360, 160), _num_tex(f'#{win}', (120, 200, 255))), emit_tex=True, emit=0xffffff, emit_s=1.2), rt)
        for j, n in enumerate((124 + k, 127 + k)):
            p = plane_uv(f'n{win}_{j}', .28, .15, (x + .06, -.041 - j * .001, .19), mat(f'BK_N{n}', 0xffffff, 0, .4, tex=_tex(f'bk_n{n}.jpg', (380, 200), _num_tex(f'{n:04d}')), emit_tex=True, emit=0xffffff, emit_s=1.6), rt)
            numbers.append((p, k, j))
    D = 4.0
    for p, k, j in numbers:
        t = 1.0 + k * .8
        if j == 0: keys = [(0, (1, 1, 1)), (t - .001, (1, 1, 1)), (t, (.001, .001, .001)), (D, (.001, .001, .001))]
        else: keys = [(0, (.001, .001, .001)), (t - .001, (.001, .001, .001)), (t, (1, 1, 1)), (D, (1, 1, 1))]
        clip(p, 'call', 'scale', keys)

# ================================================================ 4. cash counting tray
def cash_tray(rt):
    rbox('mat', (.5, .35, .006), (0, 0, .003), mat('BK_MatGreen', 0x1e4a32, 0, .8), rt, .003)
    rbox('tray', (.42, .24, .03), (0, .02, .021), mat('BK_TrayBlk', 0x222222, 0, .4), rt, .006)
    vals = ((50000, (200, 150, 40)), (10000, (60, 140, 90)), (5000, (200, 100, 60)), (1000, (70, 110, 200)))
    stacks = []
    for k, (v, c) in enumerate(vals):
        stacks.append(note_stack(f'stack{k}', rt, (-.15 + k * .1, .02, .036), v, c, 20, PI / 2))
    for k in range(4): note_stack(f'side{k}', rt, (.0 + k * .02, -.15, .006 + k * .025), 50000, (200, 150, 40), 20, .1 * k)
    D = 3.0
    g = stacks[0]
    clip(g, 'count', 'scale', [(0, (1, 1, .3)), (D * .8, (1, 1, 1.6)), (D, (1, 1, 1.6))])

# ================================================================ 5. signing pad + chained pen
def sign_pad(rt):
    rbox('pad', (.3, .22, .03), (0, 0, .015), M_blackgloss(), rt, .01, rot=(.12, 0, 0))
    plane_uv('pad_scr', .26, .17, (0, -.002, .033), mat('BK_PadScr', 0xffffff, 0, .2, tex=_tex('bk_pad.jpg', (520, 340), lambda im, d: (d.rectangle([0, 0, 520, 340], fill=(250, 250, 255)), d.line([(40, 260), (480, 260)], fill=(150, 150, 160), width=3), d.text((260, 50), 'PLEASE SIGN BELOW', font=ImageFont.truetype(FB, 30), fill=(20, 50, 106), anchor='mm'), d.line([(80 + i * 12, 220 + 25 * math.sin(i * .7)) for i in range(30)], fill=(20, 20, 30), width=5))), emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(-PI / 2 + .12, 0, 0))
    pn = node('pen', rt, (.2, .0, .2))
    stick('pen_m', (0, 0, 0), (0, 0, -.13), .005, M_navy(), pn, 10)
    cyl('pen_tip', .004, .012, (0, 0, -.142), M_chrome(), pn, 10, r2=.001)
    rt_ch = node('chain', rt, (.2, 0, .2))
    pts = [Vector((-a * .17, 0, -.18 * math.sin(a * PI) * .9 - .015)) for a in [i / 12 for i in range(13)]]
    tube('chain_m', pts, .0018, M_steel(), rt_ch, 6)
    stick('pen_holder', (.2, 0, 0), (.2, 0, .2), .006, M_steel(), rt, 8)
    D = 3.0
    clip(pn, 'sway', 'rotation_euler', [(0, (.25, 0, 0)), (D / 2, (-.25, 0, .1)), (D, (.25, 0, 0))])

# ================================================================ 6. deposit slip stand
def slip_stand(rt):
    rbox('desk', (.9, .5, .04), (0, 0, 1.0), M_counter(), rt, .01)
    stick('stem', (0, 0, 0), (0, 0, .98), .03, M_steel(), rt, 16)
    cyl('foot', .25, .02, (0, 0, 0), M_steel(), rt, 32)
    rbox('divider', (.02, .45, .25), (0, 0, 1.145), M_navy(), rt, .005)
    for k, (col, lab) in enumerate(((0xf4f0ff, 'DEPOSIT'), (0xfff4e8, 'WITHDRAW'), (0xeefaf0, 'TRANSFER'))):
        def _slip(im, d, col=col, lab=lab):
            W, H = im.size; c = tuple(int(col >> s & 255) for s in (16, 8, 0)); d.rectangle([0, 0, W, H], fill=c)
            d.text((20, 24), f'KURO BANK  {lab}', font=ImageFont.truetype(FB, 28), fill=(20, 50, 106))
            for i in range(6): d.rectangle([20, 80 + i * 44, W - 20, 112 + i * 44], outline=(120, 130, 160), width=2)
        for j in range(8):
            rbox(f'slip{k}_{j}', (.15, .21, .001), (-.32 + k * .2, -.08, 1.021 + j * .0011), mat(f'BK_SlipE{k}', col, 0, .8), rt, .0003)
        plane_uv(f'slip_top{k}', .15, .21, (-.32 + k * .2, -.08, 1.0302), mat(f'BK_Slip{k}', 0xffffff, 0, .8, tex=_tex(f'bk_slip{k}.jpg', (360, 500), _slip)), rt, rot=(-PI / 2, 0, 0))
    for k in range(3): stick(f'pen{k}', (.28, .1 + k * .03, 1.03), (.4, .14 + k * .03, 1.03), .004, M_navy(), rt, 8)

# ================================================================ 7. safe deposit box wall
def deposit_boxes(rt):
    rbox('frame', (1.2, .5, 1.6), (0, .25, .8), mat('BK_VaultSteel', 0xa8aab0, .9, .35), rt, .01)
    boxes = []
    for i in range(6):
        for j in range(8):
            x = -.5 + i * .2; z = .15 + j * .19
            g = node(f'box{i}{j}', rt, (x, 0, z))
            rbox(f'door{i}{j}', (.18, .02, .17), (0, -.01, 0), mat('BK_BoxDoor', 0xc8b490, .85, .3), g, .006)
            cyl(f'lock{i}{j}', .012, .012, (-.05, -.025, 0), M_brass(), g, 16, rot=(PI / 2, 0, 0))
            cyl(f'lock2{i}{j}', .012, .012, (.05, -.025, 0), M_chrome(), g, 16, rot=(PI / 2, 0, 0))
            text_mesh(f'no{i}{j}', f'{100 + i * 8 + j}', .02, (0, -.0215, .06), mat('BK_NoInk', 0x2a2a2a, 0, .5), g, .0008)
            boxes.append(g)
    pull = boxes[17]
    rbox('drawer', (.17, .45, .16), (0, .23, 0), mat('BK_Drawer', 0x8a8c90, .8, .4), pull, .005)
    D = 3.0
    z0 = pull.location[:]
    clip(pull, 'pull', 'location', [(0, z0), (.5, z0), (1.5, (z0[0], z0[1] - .4, z0[2])), (2.4, (z0[0], z0[1] - .4, z0[2])), (D, z0)])

# ================================================================ 8. passbook printer
def passbook_printer(rt):
    rbox('body', (.4, .32, .16), (0, 0, .08), mat('BK_PrinterGrey', 0xd8dade, 0, .4), rt, .02)
    rbox('slot', (.22, .02, .02), (0, -.16, .11), M_blackmatte(), rt, .004)
    rbox('led_panel', (.08, .01, .02), (.13, -.161, .13), M_blackgloss(), rt, .003)
    sphere('led', .004, (.11, -.166, .13), mat('BK_LED', 0x40ff60, 0, .2, emit=0x40ff60, emit_s=6), rt, 8, 6)
    pb = node('passbook', rt, (0, -.26, .11))
    def _pb(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(20, 50, 106)); d.text((W / 2, H * .3), 'KURO BANK', font=ImageFont.truetype(FB, 48), fill=(216, 176, 74), anchor='mm'); d.text((W / 2, H * .55), 'PASSBOOK', font=ImageFont.truetype(FB, 36), fill=(255, 255, 255), anchor='mm')
    rbox('pb_body', (.09, .14, .008), (0, 0, 0), mat('BK_PBEdge', 0xf4f2ea, 0, .7), pb, .002, rot=(.15, 0, 0))
    plane_uv('pb_cover', .09, .14, (0, 0, .0045), mat('BK_PB', 0xffffff, 0, .5, tex=_tex('bk_passbook.jpg', (300, 460), _pb)), pb, rot=(-PI / 2 + .15, 0, 0))
    D = 3.0
    clip(pb, 'feed', 'location', [(0, (0, -.26, .11)), (.4, (0, -.26, .11)), (1.2, (0, -.1, .11)), (1.8, (0, -.1, .11)), (2.6, (0, -.26, .11)), (D, (0, -.26, .11))])

# ================================================================ 9. queue rope posts
def queue_posts(rt):
    posts = []
    for k in range(4):
        x = -1.2 + k * .8
        cyl(f'base{k}', .16, .03, (x, 0, 0), M_gold(), rt, 32)
        stick(f'post{k}', (x, 0, .03), (x, 0, .95), .025, M_gold(), rt, 16)
        sphere(f'cap{k}', .035, (x, 0, .97), M_gold(), rt, 16, 10)
        posts.append(x)
    rope = mat('BK_Rope', 0x8a1a2a, 0, .7, ntex='fabric_red_nrm.jpg', nstr=.8)
    ropes = []
    for k in range(3):
        a, b = posts[k] + .03, posts[k + 1] - .03
        g = node(f'rope{k}', rt, ((a + b) / 2, 0, .9))
        pts = [Vector(((a - b) / 2 * (1 - 2 * t), 0, -.22 * math.sin(PI * t))) for t in [i / 16 for i in range(17)]]
        tube(f'rope_m{k}', pts, .014, rope, g, 10)
        ropes.append(g)
    D = 3.0
    for k, g in enumerate(ropes): clip(g, 'sway', 'rotation_euler', [(0, (.12, 0, 0)), (D / 2, (-.12, 0, 0)), (D, (.12, 0, 0))])

# ================================================================ 10. branch sign
def bank_sign(rt):
    rbox('panel', (2.2, .1, .6), (0, 0, .3), M_navy(), rt, .01)
    lg = node('logo', rt, (-.75, -.055, .3))
    torus('ring', .18, .025, (0, 0, 0), M_gold(), lg, 48, 12, (PI / 2, 0, 0))
    for k in range(3):
        a = PI / 2 + 2 * PI * k / 3
        stick(f'spoke{k}', (0, 0, 0), (math.cos(a) * .16, 0, math.sin(a) * .16), .02, M_gold(), lg, 10)
    sign_m = mat('BK_SignInk', 0xffffff, 0, .3, emit=0xfff8e8, emit_s=3)
    text_mesh('name', 'KURO BANK', .2, (.3, -.056, .27), sign_m, rt, .03)
    text_mesh('sub', 'YEOUIDO BRANCH', .06, (.3, -.056, .12), mat('BK_SignSub', GOLD, .6, .3), rt, .01)
    D = 4.0
    clip(lg, 'glow', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 2 * PI, 0))], linear=True)

# ================================================================ 11. coin sorter
def coin_sorter(rt):
    rbox('body', (.36, .3, .22), (0, 0, .11), mat('BK_SorterGrey', 0x5a5e66, 0, .35), rt, .02)
    lathe('hopper', [(0, 0), (.06, 0), (.12, .06), (.11, .065), (.055, .006), (0, .006)], (0, .02, .22), M_steel(), rt, 32)
    rbox('display', (.12, .01, .05), (.08, -.151, .17), M_blackgloss(), rt, .004)
    for k in range(4):
        cyl(f'tube{k}', .016, .1, (-.12 + k * .08, -.18, .0), mat('BK_Tube', 0xffffff, 0, .05, transm=.9, alpha=.4), rt, 16)
        for j in range(10 - k * 2): cyl(f'cn{k}{j}', .0135 - k * .0015, .002, (-.12 + k * .08, -.18, .002 + j * .0022), [M_brass(), M_chrome(), M_brass(), M_chrome()][k], rt, 20)
    coins = []
    for k in range(6):
        c = cyl(f'fall{k}', .012, .002, (-.12 + (k % 4) * .08, -.18, .1), M_brass() if k % 2 else M_chrome(), rt, 20)
        coins.append(c)
    D = 2.0
    for k, c in enumerate(coins):
        t0 = k * D / 6; x, y = c.location.x, c.location.y
        clip(c, 'sort', 'location', [(0, (x, y, .1 - ((0 - t0) % D) / D * .1)), (max(.01, D - t0 - .01), (x, y, .0)), (max(.02, D - t0), (x, y, .1)), (D, (x, y, .1 - (1 - t0 / D) * .1 if t0 > 0 else .1))], linear=True)

# ================================================================ 12. security podium
def guard_podium(rt):
    rbox('podium', (.7, .45, 1.1), (0, 0, .55), M_navy(), rt, .02)
    rbox('top', (.75, .5, .03), (0, 0, 1.115), mat('BK_Top', 0x3a3a40, 0, .25, coat=.6), rt, .01)
    text_mesh('sec', 'SECURITY', .06, (0, -.226, .85), mat('BK_GoldInk', GOLD, 1, .3), rt, .003)
    rbox('monitor', (.36, .03, .24), (0, .12, 1.3), M_blackgloss(), rt, .01, rot=(.1, 0, 0))
    def _cctv(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(12, 14, 16))
        for i in range(2):
            for j in range(2):
                x0, y0 = i * W / 2 + 4, j * H / 2 + 4; d.rectangle([x0, y0, x0 + W / 2 - 8, y0 + H / 2 - 8], fill=(40 + 20 * i, 48 + 10 * j, 52))
                d.text((x0 + 10, y0 + 8), f'CAM {i * 2 + j + 1}', font=ImageFont.truetype(FR, 20), fill=(230, 230, 230))
                d.rectangle([x0 + 40, y0 + 60, x0 + 120, y0 + 130], fill=(90, 96, 100))
    scr = plane_uv('cctv', .33, .2, (0, .102, 1.3), mat('BK_CCTV', 0xffffff, 0, .2, tex=_tex('bk_cctv.jpg', (640, 400), _cctv), emit_tex=True, emit=0xffffff, emit_s=1.2), rt, rot=(.1, 0, 0))
    stick('mon_post', (0, .14, 1.13), (0, .14, 1.18), .015, M_blackmatte(), rt, 8)
    lathe('cap', [(0, 0), (.1, 0), (.11, .02), (.08, .06), (0, .07)], (.25, -.1, 1.13), M_navy(), rt, 32)
    rbox('cap_visor', (.12, .06, .008), (.25, -.18, 1.135), M_blackgloss(), rt, .003)
    D = 2.0
    clip(scr, 'watch', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (1.05, (.001, .001, .001)), (1.15, (1, 1, 1)), (D, (1, 1, 1))])

_NAMES = ('teller_window', 'ticket_machine', 'number_board', 'cash_tray', 'sign_pad', 'slip_stand', 'deposit_boxes', 'passbook_printer',
          'queue_posts', 'bank_sign', 'coin_sorter', 'guard_podium')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
