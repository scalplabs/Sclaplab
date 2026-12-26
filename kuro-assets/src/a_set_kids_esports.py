"""Sets: a kids' play cafe, and an esports arena stage.
ka_set_kids_cafe: KURO 키즈카페 (14 x 10 m): a padded two-level play frame with a tube slide and a wave slide, a ball
  pit full of balls, a trampoline with a net, a toddler zone with soft blocks, parents' tables, a snack counter,
  a shoe cubby by the entrance and a colourful mural.  Clips: 'illuminate', 'slide' (a ball rides the wave slide),
  'bounce' (trampoline bed bounces), 'balls' (ball-pit balls jiggle).
ka_set_esports: KURO 리그 esports arena (24 x 18 m): a stage with two glass team booths of five PCs each, a giant LED
  wall with the game feed and scoreboard, a caster desk, a trophy on a pedestal, lighting truss with moving heads,
  LED stage edges and tiered audience seating.  Clips: 'illuminate', 'lightshow' (moving heads sweep, strips pulse),
  'win' (screen switches to VICTORY and confetti falls).
All names fictional (KURO).  run: python3 a_set_kids_esports.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)
FLOOR = (-PI / 2, 0, 0)

def mural_tex(im, d):
    W, H_ = im.size
    for y in range(H_): d.line([(0, y), (W, y)], fill=(150 + y * 60 // H_, 210, 245))
    r = random.Random(4)
    d.ellipse([W - 260, 30, W - 120, 170], fill=(255, 220, 80))
    for k in range(5):
        x = r.randint(0, W - 200); y = r.randint(30, 160)
        for q in range(3): d.ellipse([x + q * 50, y, x + q * 50 + 90, y + 60], fill=(255, 255, 255))
    for k in range(6):
        cx = k * W // 5; d.ellipse([cx - 220, H_ - 160, cx + 220, H_ + 160], fill=(110 + k * 12, 200, 110))
    cols = [(240, 80, 80), (250, 160, 60), (250, 220, 70), (90, 190, 110), (70, 140, 230), (150, 100, 220)]
    for i, c in enumerate(cols): d.arc([W // 2 - 420 + i * 30, 120 + i * 30, W // 2 + 420 - i * 30, 900 - i * 30], 180, 360, fill=c, width=30)
    d.text((40, H_ - 90), 'KURO 키즈카페', font=ImageFont.truetype(FK, 64), fill=(255, 255, 255))

def kids_cafe(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 4.2
    box('floor', (14, 10, .04), (0, 0, -.02), mat('KC_Floor', 0xffffff, 0, .5, tex=_tex('kc_floor.jpg', (512, 512), tile_tex((120, 200, 120), (100, 180, 100), 4))), rt); uv_box(rt.children[-1], 2.0)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('KC_Ceil', 0xf4f8fc, 0, .8), rt)
    wm = mat('KC_Wall', 0xfff4dc, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(11, 13, 0, 2.3)], z1=H, m=wm, t=.15)
    plane_uv('mural', 10, 3.0, (-1.0, Y1 - .085, 2.2), mat('KC_Mural', 0xffffff, 0, .8, tex=_tex('kc_mural.jpg', (1600, 480), mural_tex)), rt)
    pad = [mat(f'KC_Pad{i}', c, 0, .5, coat=.3) for i, c in enumerate((0xf04848, 0xf8a838, 0xf8d840, 0x50c068, 0x4890e8, 0x9a68d8))]
    net = mat('KC_Net', 0x2a2a2a, 0, .7, alpha=.2, double=True)
    # play frame: 4 x 3 m, two decks
    pf = node('play_frame', rt, (-3.5, 2.5, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'pf_post{sx}{sy}', .1, 3.2, (sx * 2, sy * 1.5, 1.6), pad[(sx + sy + 2) % 6], pf, 16)
    for q, z in enumerate((1.0, 2.1)):
        rbox(f'pf_deck{q}', (4.0, 3.0, .15), (0, 0, z), pad[4 - q], pf, .06)
        for sy in (-1, 1): box(f'pf_net{q}{sy}', (4.0, .02, .9), (0, sy * 1.5, z + .5), net, pf)
        box(f'pf_netb{q}', (.02, 3.0, .9), (-2.0, 0, z + .5), net, pf)
    for q in range(5): rbox(f'pf_step{q}', (.6, .5, .2), (2.3, -1.2 + q * .02, .1 + q * .2), pad[q % 6], pf, .05)
    rbox('pf_roof', (4.2, 3.2, .1), (0, 0, 3.2), pad[1], pf, .05)
    # tube slide from top deck down to the right
    for q in range(10):
        t = q / 9; x = 2.0 + t * 2.2; z = 2.1 - t * 1.9
        torus(f'tube{q}', .35, .05, (x, 1.0, z + .3), pad[q % 2 * 2], pf, 20, 6, rot=(0, PI / 2 - .7, 0))
    stick('tube_shell', (2.0, 1.0, 2.4), (4.2, 1.0, .5), .33, mat('KC_Tube', 0xf8a838, 0, .3, alpha=.55, double=True), pf, 24)
    # wave slide from lower deck toward -y
    ws = node('wave_slide', pf, (0, -1.5, 1.0))
    for q in range(20):
        t = q / 19; y = -t * 2.6; z = -t * .95 + .08 * math.sin(t * PI * 3)
        box(f'ws_seg{q}', (.8, .2, .04), (0, y, z), pad[2], ws, rot=(.36 - .3 * math.cos(t * PI * 3), 0, 0))
        for sx in (-1, 1): box(f'ws_rail{q}{sx}', (.05, .2, .2), (sx * .42, y, z + .1), pad[0], ws, rot=(.36 - .3 * math.cos(t * PI * 3), 0, 0))
    rider = node('slide_ball', ws, (0, 0, .2))
    sphere('rider_ball', .15, (0, 0, 0), pad[5], rider, 16, 8)
    # ball pit
    bp = node('ball_pit', rt, (2.5, 2.8, 0))
    for nm_, sz, lc in (('f', (3.4, .2, .7), (0, -1.3, .35)), ('b', (3.4, .2, .7), (0, 1.3, .35)), ('l', (.2, 2.8, .7), (-1.6, 0, .35)), ('r', (.2, 2.8, .7), (1.6, 0, .35))):
        rbox(f'bp_wall{nm_}', sz, lc, pad[4], bp, .06)
    box('bp_floor', (3.0, 2.4, .2), (0, 0, .1), pad[3], bp)
    rr = random.Random(8); balls = node('pit_balls', bp)
    bm = [mat(f'KC_Ball{i}', c, 0, .25, coat=.8) for i, c in enumerate((0xf04848, 0xf8d840, 0x4890e8, 0x50c068, 0xf890c0))]
    for q in range(260):
        sphere(f'pball{q}', .075, (rr.uniform(-1.4, 1.4), rr.uniform(-1.1, 1.1), .25 + rr.uniform(0, .35)), bm[q % 5], balls, 8, 5)
    # trampoline
    tp = node('trampoline', rt, (4.5, -2.0, 0))
    torus('tp_frame', 1.3, .08, (0, 0, .6), pad[4], tp, 32, 8)
    bed = node('tp_bed', tp, (0, 0, .6)); cyl('tp_mat', 1.2, .02, (0, 0, 0), M_blackmatte(), bed, 32)
    for q in range(8):
        a = q * PI / 4; stick(f'tp_leg{q}', (1.3 * math.cos(a), 1.3 * math.sin(a), 0), (1.3 * math.cos(a), 1.3 * math.sin(a), .6), .03, M_satin(), tp, 6)
        stick(f'tp_pole{q}', (1.3 * math.cos(a), 1.3 * math.sin(a), .6), (1.3 * math.cos(a), 1.3 * math.sin(a), 2.2), .025, pad[0], tp, 6)
    cyl('tp_net', 1.3, 1.6, (0, 0, 1.4), net, tp, 32, cap=False)
    # toddler zone mats and soft blocks
    for i in range(3):
        for j in range(2): box(f'mat{i}{j}', (1.0, 1.0, .04), (-5.5 + i * 1.0, -3.4 + j * 1.0, .02), pad[(i + j) % 6], rt)
    for q in range(7): rbox(f'block{q}', (.3, .3, .3), (-5.8 + q * .4, -3.3 + (q % 2) * .5, .19 + (q % 3 == 0) * .3), pad[q % 6], rt, .05)
    # parents' tables near the front
    for q in range(4):
        x = -4.5 + q * 2.4
        cyl(f'pt_top{q}', .45, .04, (x, -1.0, .74), mat('KC_Table', 0xffffff, 0, .4), rt, 24)
        cyl(f'pt_post{q}', .04, .72, (x, -1.0, .36), M_satin(), rt, 8)
        for s in range(3):
            a = s * 2 * PI / 3; cx, cy = x + .65 * math.cos(a), -1.0 + .65 * math.sin(a)
            cyl(f'pc{q}{s}', .2, .04, (cx, cy, .45), pad[(q + s) % 6], rt, 16)
            cyl(f'pcp{q}{s}', .03, .43, (cx, cy, .22), M_satin(), rt, 6)
    # snack counter and cubby
    box('counter', (3.0, .7, 1.0), (4.5, Y0 + .9, .5), mat('KC_Counter', 0xf8d840, 0, .4), rt)
    box('counter_top', (3.1, .8, .04), (4.5, Y0 + .9, 1.02), mat('KC_Top', 0xffffff, 0, .3), rt)
    sign('kc_menu', ['간식 · 음료', '아이스크림 2,000  주스 3,000  커피 4,000'], 2.8, .6, (4.5, Y0 + .09, 2.4), (255, 255, 255), (60, 120, 200), rt, rot=(0, 0, PI), res=(900, 200), emit=0)
    for i in range(6):
        for j in range(3): box(f'cubby{i}{j}', (.3, .3, .3), (X0 + .2, -4.0 + i * .32, .2 + j * .32), pad[(i + j) % 6], rt)
    sign('kc_shoes', ['신발은 여기에!'], 1.4, .25, (X0 + .08, -3.2, 1.4), (255, 255, 255), (240, 80, 80), rt, rot=(0, 0, PI / 2), res=(600, 110), emit=0)
    lights = node('lights', rt)
    for x in (-5, -1.5, 2, 5.5):
        for y in (-2.5, 2): cyl(f'cl{x}{y}', .35, .03, (x, y, H - .02), glow('KC_Lamp', 0xfff8ee, 10), lights, 20)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    ks = []
    for i in range(17):
        t = i / 4; u = min(1, max(0, (t - .3) / 2.6))
        ks.append((t, (0, -u * 2.6, -u * .95 + .08 * math.sin(u * PI * 3) + .2)))
    clip(rider, 'slide', 'location', ks)
    clip(bed, 'bounce', 'location', [(t, (0, 0, .6 - .12 * abs(math.sin(t * PI * 1.25)))) for t in [i / 8 for i in range(33)]])
    for k, b in enumerate(list(balls.children)[:60]):
        p = tuple(b.location); ph = k * .37
        clip(b, 'balls', 'location', [(t, (p[0], p[1], p[2] + .04 * math.sin(t * 6 + ph))) for t in [i / 4 for i in range(17)]])
    return rt

def game_tex(victory):
    def fn(im, d):
        W, H_ = im.size
        if victory:
            for y in range(H_): d.line([(0, y), (W, y)], fill=(30 + y * 40 // H_, 10, 60 + y * 60 // H_))
            d.text((W / 2, H_ * .45), 'VICTORY', font=ImageFont.truetype(FK, int(H_ * .3)), fill=(255, 215, 80), anchor='mm')
            d.text((W / 2, H_ * .75), 'KURO BLUE  3 : 1  KURO RED', font=ImageFont.truetype(FK, int(H_ * .08)), fill=(255, 255, 255), anchor='mm')
            return
        for y in range(H_): d.line([(0, y), (W, y)], fill=(20, 40 + y * 60 // H_, 30))
        r = random.Random(6)
        for _ in range(40):
            x, y = r.randint(0, W), r.randint(80, H_); s = r.randint(20, 70)
            d.ellipse([x - s, y - s // 2, x + s, y + s // 2], fill=(30, 70 + r.randint(0, 40), 40))
        d.line([(0, H_ * .7), (W * .3, H_ * .5), (W * .7, H_ * .55), (W, H_ * .3)], fill=(160, 140, 100), width=40)
        for k in range(5):
            d.ellipse([W * .3 + k * 30, H_ * .5 - 20, W * .3 + k * 30 + 22, H_ * .5 + 2], fill=(60, 140, 255))
            d.ellipse([W * .62 + k * 28, H_ * .52 - 20, W * .62 + k * 28 + 22, H_ * .52 + 2], fill=(255, 70, 70))
        d.rectangle([0, 0, W, 70], fill=(10, 10, 16))
        f = ImageFont.truetype(FK, 44)
        d.text((W * .25, 35), 'KURO BLUE  2', font=f, fill=(90, 160, 255), anchor='mm'); d.text((W * .75, 35), '1  KURO RED', font=f, fill=(255, 90, 90), anchor='mm')
        d.text((W / 2, 35), '24:13', font=f, fill=(255, 255, 255), anchor='mm')
    return fn

def esports(rt):
    X0, X1, Y0, Y1, H = -12, 12, -9, 9, 10
    box('floor', (24, 18, .04), (0, 0, -.02), mat('ES_ArenaFloor', 0x18181e, 0, .6), rt)
    box('ceiling', (24, 18, .04), (0, 0, H + .02), mat('ES_ArenaCeil', 0x0c0c10, 0, .8), rt)
    wm = mat('ES_ArenaWall', 0x14141c, 0, .8)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.2)
    # stage
    box('stage', (18, 6, 1.0), (0, 5.0, .5), mat('ES_Stage', 0x202028, .2, .4, coat=.5), rt)
    for q, y in enumerate((2.0,)): stick(f'stage_edge{q}', (-9, y, 1.0), (9, y, 1.0), .03, glow('ES_EdgeLED', 0x30a0ff, 10), rt, 6)
    stick('stage_edge_lo', (-9, 2.0, .05), (9, 2.0, .05), .03, glow('ES_EdgeLED2', 0xb040ff, 8), rt, 6)
    for q in range(6): box(f'stair{q}', (2.0, .3, .17), (0, 1.85 - q * .3, .17 * (5 - q) + .085), mat('ES_Stair', 0x2a2a34, .2, .5), rt)
    # LED wall
    sc = node('ledwall', rt, (0, Y1 - .3, 5.6))
    box('lw_frame', (12.4, .3, 6.4), (0, 0, 0), M_blackmatte(), sc)
    g1 = node('lw_game', sc); g2 = node('lw_win', sc)
    plane_uv('lw_scr1', 12, 6, (0, -.16, 0), mat('ES_Game', 0xffffff, 0, .3, emit_tex=_tex('ea_game.jpg', (1600, 800), game_tex(False)), emit_s=2.5, tex='ea_game.jpg'), g1)
    plane_uv('lw_scr2', 12, 6, (0, -.161, 0), mat('ES_Win', 0xffffff, 0, .3, emit_tex=_tex('ea_win.jpg', (1600, 800), game_tex(True)), emit_s=3, tex='ea_win.jpg'), g2)
    g2.scale = OFF
    sign('ea_league', ['KURO 리그  2026 결승'], 6, .7, (0, Y1 - .3 - .16, 9.25), (10, 10, 18), (255, 255, 255), rt, res=(1200, 140), emit=4)
    # team booths
    glass = mat('ES_Glass', 0xeef4ff, 0, .03, transm=.9, alpha=.2, double=True)
    for t, (sx, col) in enumerate(((-1, 0x3080ff), (1, 0xff3a3a))):
        bx = node(f'booth{t}', rt, (sx * 5.5, 5.0, 1.0))
        box(f'bo{t}_glass_f', (6.0, .03, 2.2), (0, -1.5, 1.1), glass, bx)
        for s2 in (-1, 1): box(f'bo{t}_glass_s{s2}', (.03, 3.0, 2.2), (s2 * 3.0, 0, 1.1), glass, bx)
        box(f'bo{t}_roof', (6.1, 3.1, .1), (0, 0, 2.25), mat(f'ES_Roof{t}', 0x18181e, .3, .4), bx)
        stick(f'bo{t}_led', (-3, -1.5, 2.2), (3, -1.5, 2.2), .03, glow(f'ES_Team{t}', col, 10), bx, 6)
        box(f'bo{t}_desk', (5.6, .8, .05), (0, .3, .75), M_blackgloss(), bx)
        sign(f'ea_team{t}', ['KURO BLUE' if t == 0 else 'KURO RED'], 2.4, .35, (0, -1.52, 2.0), (10, 10, 16), (90, 160, 255) if t == 0 else (255, 90, 90), bx, res=(700, 100), emit=4)
        for p in range(5):
            x = -2.2 + p * 1.1
            box(f'bo{t}_mon{p}', (.62, .04, .38), (x, .6, 1.05), M_blackgloss(), bx)
            box(f'bo{t}_scr{p}', (.58, .005, .34), (x, .578, 1.05), glow(f'ES_PCScr{t}', 0x80b0ff if t == 0 else 0xffa0a0, 1.5), bx)
            rbox(f'bo{t}_kb{p}', (.4, .13, .02), (x, .15, .785), M_blackmatte(), bx, .005)
            ch = exec_chair(f'bo{t}_chair{p}', bx, (x, -.45, 0), PI, 0x1a1410, 1.35)
            box(f'bo{t}_chs{p}', (.5, .06, .3), (x, -.18, 1.2), mat(f'ES_ChairCol{t}', col, 0, .4), bx)
    # caster desk and trophy
    cd = node('caster_desk', rt, (-8.5, 0.5, 0))
    box('cd_desk', (2.6, .7, 1.05), (0, 0, .525), mat('ES_Caster', 0x202028, .2, .3, coat=.5), cd)
    sign('ea_caster', ['KURO 리그 중계석'], 2.4, .35, (0, -.36, .7), (14, 14, 22), (255, 255, 255), cd, res=(700, 100), emit=2)
    for q in range(2): cyl(f'cd_mic{q}', .02, .2, (-.5 + q, 0, 1.15), M_blackmatte(), cd, 8)
    tr = node('trophy', rt, (0, 1.4, 1.0))
    cyl('tr_ped', .35, 1.0, (0, 0, -.5 + 0.0), mat('ES_Ped', 0x101014, .3, .3, coat=.6), tr, 24)
    lathe('tr_cup', [(0, 0), (.15, 0), (.15, .05), (.05, .08), (.04, .3), (.2, .45), (.22, .62), (0, .62)], (0, 0, 0), mat('ES_TrophyGold', 0xe8c050, 1, .15), tr, n=32)
    for sx in (-1, 1): torus(f'tr_handle{sx}', .08, .015, (sx * .22, 0, .5), mat('ES_TrophyGold', 0xe8c050, 1, .15), tr, 16, 6, rot=(PI / 2, 0, 0))
    # audience seating
    for k in range(7):
        y = -1.5 - k * .9; z = k * .35
        box(f'tier{k}', (20, .9, z + .05), (0, y, (z + .05) / 2), mat('ES_Tier', 0x22222a, 0, .7), rt)
        for s in range(24):
            x = -9.6 + s * .84
            box(f'aseat{k}_{s}', (.5, .45, .08), (x, y + .05, z + .45), mat('ES_Seat', 0x2a2a3a, 0, .5), rt)
            box(f'aback{k}_{s}', (.5, .06, .45), (x, y - .2, z + .7), mat('ES_Seat', 0x2a2a3a, 0, .5), rt)
    # truss with moving heads
    stick('truss_front', (-10, 1.5, 8.5), (10, 1.5, 8.5), .15, mat('ES_Truss', 0x8a8e96, .7, .3), rt, 8)
    heads = []
    for q in range(8):
        x = -8.75 + q * 2.5
        mh = node(f'movehead{q}', rt, (x, 1.5, 8.25))
        box(f'mh{q}_yoke', (.3, .3, .2), (0, 0, 0), M_blackmatte(), mh)
        cyl(f'mh{q}_beam', .14, 6.0, (0, 0, -3.1), mat(f'ES_Beam{q % 3}', (0x60a0ff, 0xff60c0, 0xffffff)[q % 3], 0, .3, emit=(0x60a0ff, 0xff60c0, 0xffffff)[q % 3], emit_s=1.2, alpha=.3, double=True), mh, 20, r2=.02)
        heads.append(mh)
    # confetti
    conf = node('confetti', rt); cm = [mat(f'ES_Conf{i}', c, .6, .3, double=True) for i, c in enumerate((0xffd040, 0x40a0ff, 0xff4060, 0xffffff))]
    rr = random.Random(12); pieces = []
    for q in range(140):
        p = box(f'conf{q}', (.06, .1, .002), (rr.uniform(-8, 8), rr.uniform(0, 7), rr.uniform(7.5, 9.5)), cm[q % 4], conf, rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))
        pieces.append(p)
    conf.scale = OFF
    lights = node('lights', rt)
    for x in (-6, 0, 6): box(f'house{x}', (2.0, 2.0, .03), (x, -5, H - .03), glow('ES_House', 0xfff2e0, 3), lights)
    for x in (-6, 0, 6): box(f'stagewash{x}', (1.6, .4, .05), (x, 2.5, 8.4), glow('ES_Wash', 0xffffff, 14), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, mh in enumerate(heads):
        ph = q * .7
        clip(mh, 'lightshow', 'rotation_euler', [(t, (.5 * math.sin(t * 1.8 + ph), .45 * math.cos(t * 1.3 + ph), 0)) for t in [i / 4 for i in range(17)]])
    clip(g1, 'win', 'scale', [(0, (1, 1, 1)), (.6, (1, 1, 1)), (.65, OFF), (D_, OFF2)])
    clip(g2, 'win', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(conf, 'win', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, p in enumerate(pieces):
        l0 = tuple(p.location); r0 = tuple(p.rotation_euler); fall = rr.uniform(4, 7.5)
        clip(p, 'win', 'location', [(0, l0), (.65, l0), (D_, (l0[0] + rr.uniform(-.8, .8), l0[1] + rr.uniform(-.5, .5), max(.05, l0[2] - fall)))])
        clip(p, 'win', 'rotation_euler', [(0, r0), (.65, r0), (D_, (r0[0] + rr.uniform(4, 10), r0[1] + rr.uniform(4, 10), 0))])
    return rt

for f in (kids_cafe, esports): f.keep_origin = True
ASSETS = {'ka_set_kids_cafe': kids_cafe, 'ka_set_esports': esports}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
