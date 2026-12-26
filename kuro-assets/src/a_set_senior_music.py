"""Sets: a neighbourhood senior centre (gyeongnodang), and a school music room.
ka_set_senior_center: KURO 경로당 (7 x 5 m) heated-floor room: yellow vinyl floor, low tables with a hwatu game on a
  blanket, floor cushions, a CRT-style TV on a cabinet, a massage chair, a fan heater, framed group photos, a wall
  clock and calendar, a tea corner with kettle and rice cooker, and a shoe rack at the door.  Clips: 'illuminate',
  'hwatu' (cards slap down), 'massage' (massage-chair rollers move), 'tv' (picture changes).
ka_set_music_room: KURO 고등학교 음악실 (9 x 7 m): a grand piano with opening lid, tiered rows of chairs and music
  stands, a staff-lined chalkboard, a xylophone, a drum, a score shelf, a metronome and window blinds.
  Clips: 'illuminate', 'piano' (lid opens, keys press), 'metronome' (arm swings).
All names fictional (KURO).  run: python3 a_set_senior_music.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def jangpan_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(214, 172, 96)); r = random.Random(2)
    for _ in range(600):
        x, y = r.randint(0, W), r.randint(0, H_); c = r.randint(-18, 12)
        d.line([(x, y), (x + r.randint(8, 30), y)], fill=(214 + c, 172 + c, 96 + c // 2))
    for x in range(0, W, W // 2): d.line([(x, 0), (x, H_)], fill=(190, 150, 80), width=2)

def hwatu_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(200, 30, 30)); r = random.Random(4)
    d.rectangle([6, 6, W - 7, H_ - 7], fill=(250, 246, 236))
    c = r.choice([(30, 30, 30), (200, 40, 40), (40, 120, 60)])
    d.ellipse([W * .25, H_ * .2, W * .75, H_ * .5], fill=c); d.rectangle([W * .1, H_ * .65, W * .9, H_ * .8], fill=(40, 60, 140))

def tv_tex(kind):
    def fn(im, d):
        W, H_ = im.size
        if kind == 0:
            for y in range(H_): d.line([(0, y), (W, y)], fill=(60 + y // 4, 120, 180 - y // 4))
            d.ellipse([W * .35, H_ * .2, W * .65, H_ * .7], fill=(240, 210, 180)); d.rectangle([0, H_ * .78, W, H_], fill=(20, 40, 120))
            d.text((W / 2, H_ * .89), 'KURO TV 아침 마당', font=ImageFont.truetype(FK, int(H_ * .1)), fill=(255, 255, 255), anchor='mm')
        else:
            d.rectangle([0, 0, W, H_], fill=(30, 110, 60)); d.rectangle([W * .1, H_ * .3, W * .9, H_ * .7], fill=(250, 250, 240))
            d.text((W / 2, H_ * .5), '트로트 경연  KURO 가요제', font=ImageFont.truetype(FK, int(H_ * .1)), fill=(200, 30, 60), anchor='mm')
    return fn

def senior_center(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.5
    box('floor', (7, 5, .04), (0, 0, -.02), mat('SC_Jangpan', 0xffffff, 0, .35, tex=_tex('sc_jangpan.jpg', (512, 512), jangpan_tex), coat=.5), rt); uv_box(rt.children[-1], 1.8)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('SC_Ceil', 0xf2ece0, 0, .8), rt)
    wm = mat('SC_Wall', 0xf0e6d2, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.3)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(4.6, 6.6, .9, 2.1)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.3, 1.2, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('window', (2.0, .02, 1.2), (2.1, Y1, 1.5), mat('SC_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.25, double=True), rt)
    box('curtain', (1.0, .03, 1.4), (1.3, Y1 - .1, 1.5), mat('SC_Curtain', 0xe8c8a0, 0, .9, double=True), rt)
    # low tables + hwatu
    tbm = mat('SC_Table', 0x8a5a30, 0, .4, coat=.4)
    box('lt_top', (1.2, .8, .04), (-.8, -.3, .34), tbm, rt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'lt_leg{sx}{sy}', (.05, .05, .32), (-.8 + sx * .55, -.3 + sy * .35, .16), tbm, rt)
    rbox('blanket', (1.0, .7, .01), (-.8, -.3, .365), mat('SC_Blanket', 0x2a7a3a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), rt, .003)
    hm = mat('SC_Hwatu', 0xffffff, 0, .4, tex=_tex('sc_hwatu.jpg', (120, 190), hwatu_tex))
    rr = random.Random(6); slap = []
    for q in range(14):
        x, y = -.8 + rr.uniform(-.4, .4), -.3 + rr.uniform(-.25, .25)
        plane_uv(f'card{q}', .04, .065, (x, y, .372), hm, rt, rot=(-PI / 2, 0, rr.uniform(0, 3)))
    for q in range(3):
        c = node(f'slap_card{q}', rt, (-.6 + q * .15, -.15, .372))
        plane_uv(f'sc{q}', .04, .065, (0, 0, 0), hm, c, rot=(-PI / 2, 0, q)); slap.append(c)
    cush = [mat(f'SC_Cush{i}', c, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1) for i, c in enumerate((0xb83a3a, 0x3a5a9a, 0x8a6a3a, 0x5a8a4a))]
    for q, (x, y) in enumerate(((-1.7, -.3), (.1, -.3), (-.8, -1.0), (-.8, .4))): rbox(f'cushion{q}', (.5, .5, .08), (x, y, .04), cush[q], rt, .03)
    box('lt2_top', (1.2, .8, .04), (1.6, -.9, .34), tbm, rt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'lt2_leg{sx}{sy}', (.05, .05, .32), (1.6 + sx * .55, -.9 + sy * .35, .16), tbm, rt)
    for q in range(4): cyl(f'cup{q}', .035, .07, (1.3 + q * .2, -.85, .395), mat('SC_Cup', 0xf4f0e8, 0, .3), rt, 12)
    rbox('fruit_plate', (.3, .3, .02), (1.8, -1.0, .37), mat('SC_Plate', 0xffffff, 0, .3), rt, .01)
    for q in range(4): sphere(f'tangerine{q}', .035, (1.75 + (q % 2) * .08, -1.05 + (q // 2) * .08, .41), mat('SC_Tang', 0xf08a20, 0, .5, coat=.3), rt, 10, 6)
    # TV cabinet
    cab = node('tv_cab', rt, (-2.7, 1.9, 0), (0, 0, -.6))
    box('cab_body', (1.2, .45, .55), (0, 0, .275), mat('SC_Cab', 0x6a4a2a, 0, .5, coat=.4), cab)
    rbox('tv_body', (.8, .5, .6), (0, 0, .85), mat('SC_TVBody', 0x2a2a2c, 0, .4), cab, .04)
    t1 = node('tv_a', cab); t2 = node('tv_b', cab)
    plane_uv('tv_scr1', .62, .46, (0, -.255, .87), mat('SC_TV1', 0xffffff, 0, .3, emit_tex=_tex('sc_tv1.jpg', (400, 300), tv_tex(0)), emit_s=1.8, tex='sc_tv1.jpg'), t1)
    plane_uv('tv_scr2', .62, .46, (0, -.256, .87), mat('SC_TV2', 0xffffff, 0, .3, emit_tex=_tex('sc_tv2.jpg', (400, 300), tv_tex(1)), emit_s=1.8, tex='sc_tv2.jpg'), t2)
    t2.scale = OFF
    # massage chair
    mc = node('massage_chair', rt, (2.7, 1.6, 0), (0, 0, -.5))
    lm = mat('SC_Leather', 0x7a4a2a, 0, .4, coat=.3)
    rbox('mc_base', (.8, 1.0, .45), (0, 0, .25), lm, mc, .1)
    rbox('mc_back', (.75, .3, 1.0), (0, .45, .85), lm, mc, .12, rot=(-.35, 0, 0))
    for sx in (-1, 1): rbox(f'mc_arm{sx}', (.2, .8, .5), (sx * .45, 0, .55), lm, mc, .08)
    rbox('mc_leg', (.55, .4, .3), (0, -.6, .2), lm, mc, .08, rot=(.6, 0, 0))
    rollers = node('mc_rollers', mc, (0, .38, .7))
    for sx in (-1, 1): sphere(f'mc_roll{sx}', .06, (sx * .08, -.05, 0), mat('SC_Roller', 0x3a3a3a, 0, .5), rollers, 10, 6)
    # heater, photos, clock, calendar, tea corner, shoe rack
    hz = node('heater', rt, (-.2, 2.1, 0))
    rbox('hz_body', (.45, .3, .55), (0, 0, .3), mat('SC_Heater', 0xf0ece4, 0, .4), hz, .04)
    box('hz_grill', (.35, .01, .25), (0, -.155, .35), glow('SC_HeaterGlow', 0xff6a20, 3), hz)
    for q in range(3):
        box(f'photo{q}', (.5, .03, .36), (X0 + .07, -1.2 + q * .7, 1.75), mat('SC_Frame', 0x3a2a1a, 0, .5), rt, rot=(0, 0, PI / 2))
        plane_uv(f'photo_img{q}', .44, .3, (X0 + .09, -1.2 + q * .7, 1.75), mat('SC_PhotoImg', 0xffffff, 0, .6, tex=_tex('sc_photo.jpg', (300, 200), lambda im, d: ([d.line([(0, y), (300, y)], fill=(170 + y // 6, 160 + y // 8, 130)) for y in range(200)], [d.ellipse([20 + k * 45, 60, 50 + k * 45, 95], fill=(230, 200, 170)) for k in range(6)], [d.rectangle([16 + k * 45, 95, 54 + k * 45, 170], fill=(60 + k * 20, 60, 90)) for k in range(6)]))), rt, rot=(0, 0, PI / 2))
    cyl('clock', .17, .04, (0, Y0 + .08, 2.0), mat('SC_Clock', 0xf4f0e8, 0, .4), rt, 28, rot=(PI / 2, 0, 0))
    for q in range(2): stick(f'clock_hand{q}', (0, Y0 + .11, 2.0), (.09 * (q * 2 - 1) * .7, Y0 + .11, 2.0 + .1 * (1 - q)), .004, M_blackmatte(), rt, 4)
    sign('sc_calendar', ['2026 · 12월', 'KURO 노인복지관'], .45, .6, (1.2, Y0 + .08, 1.7), (250, 248, 244), (180, 30, 40), rt, rot=(0, 0, PI), res=(300, 400), emit=0)
    box('tea_counter', (1.2, .5, .8), (X1 - .35, -1.5, .4), mat('SC_Counter', 0xf4f0e8, 0, .4), rt, rot=(0, 0, PI / 2))
    cyl('kettle', .1, .2, (X1 - .35, -1.8, .9), M_chrome(), rt, 16, r2=.07)
    rbox('rice_cooker', (.3, .3, .25), (X1 - .35, -1.3, .93), mat('SC_Cooker', 0xf4f4f2, 0, .3), rt, .08)
    for q in range(6): rbox(f'shoe{q}', (.12, .28, .08), (-2.8 + (q % 3) * .25, Y0 + .3 + (q // 3) * .35, .04), mat(f'SC_Shoe{q % 3}', (0x3a3a3a, 0x8a6a4a, 0xf0f0f0)[q % 3], 0, .5), rt, .03)
    sign('sc_name', ['KURO 경로당'], 1.6, .35, (-2.0, Y1 - .08, 2.15), (60, 40, 20), (255, 240, 210), rt, res=(700, 150), emit=0)
    lights = node('lights', rt)
    box('fluor', (1.4, .25, .04), (0, 0, H - .03), glow('SC_Fluor', 0xfff4e4, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, c in enumerate(slap):
        l0 = tuple(c.location); t0 = .6 + q * .9
        clip(c, 'hwatu', 'location', [(0, (l0[0], l0[1] - .35, .6)), (t0, (l0[0], l0[1] - .35, .6)), (t0 + .15, l0), (D_, l0)])
        clip(c, 'hwatu', 'rotation_euler', [(0, (0, PI, 0)), (t0, (0, PI, 0)), (t0 + .15, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(rollers, 'massage', 'location', [(t, (0, .38, .7 + .25 * math.sin(t * 2.4))) for t in [i / 8 for i in range(33)]])
    clip(t1, 'tv', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    clip(t2, 'tv', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def staff_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(30, 56, 44))
    for s in range(3):
        y0 = 60 + s * 150
        for k in range(5): d.line([(30, y0 + k * 16), (W - 30, y0 + k * 16)], fill=(220, 226, 220), width=2)
        for n in range(10):
            x = 90 + n * 85; y = y0 + random.Random(s * 10 + n).randint(0, 4) * 8 + 4
            d.ellipse([x, y - 7, x + 16, y + 7], fill=(236, 240, 236)); d.line([(x + 15, y), (x + 15, y - 44)], fill=(236, 240, 236), width=2)
    d.text((40, H_ - 60), '오늘의 노래: KURO 교가 2절', font=ImageFont.truetype(FK, 34), fill=(250, 240, 180))

def music_room(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.0
    box('floor', (9, 7, .04), (0, 0, -.02), mat('MR_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.3), rt); uv_box(rt.children[-1], 1.4)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('MR_Ceil', 0xf4f2ec, 0, .8), rt)
    wm = mat('MR_Wall', 0xece6da, 0, .85)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(1.0, 6.0, .9, 2.4)]), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.4, 1.4, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('window_glass', (.02, 5.0, 1.5), (X0, -1.0, 1.65), mat('MR_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    for q in range(10): box(f'blind{q}', (.03, 5.0, .06), (X0 + .08, -1.0, 2.35 - q * .07), mat('MR_Blind', 0xf0ece4, 0, .6), rt)
    plane_uv('chalkboard', 4.0, 1.3, (0, Y1 - .08, 1.6), mat('MR_Board', 0xffffff, 0, .8, tex=_tex('mr_staff.jpg', (1000, 520), staff_tex)), rt)
    box('board_frame', (4.1, .02, 1.4), (0, Y1 - .065, 1.6), M_walnut(), rt)
    # grand piano
    gp = node('grand_piano', rt, (2.6, 1.8, 0), (0, 0, -.5))
    black = mat('MR_Piano', 0x0a0a0c, 0, .1, coat=1)
    pts = [(-.75, -.75), (.75, -.75), (.75, .2), (.4, .9), (-.1, 1.2), (-.75, 1.0)]
    rbox('gp_body', (1.5, 1.9, .35), (0, .22, .85), black, gp, .05)
    rbox('gp_keybed', (1.4, .3, .12), (0, -.85, .75), black, gp, .02)
    box('gp_keys', (1.3, .16, .02), (0, -.86, .815), mat('MR_Keys', 0xf6f4ee, 0, .3), gp)
    keys = []
    for q in range(8):
        k = node(f'gp_key{q}', gp, (-.3 + q * .07, -.87, .8265))
        box(f'gp_kd{q}', (.032, .15, .004), (0, 0, 0), mat('MR_Keys2', 0xfaf8f2, 0, .3), k); keys.append(k)
    for q in range(37): box(f'gp_gap{q}', (.002, .155, .004), (-.648 + q * .036, -.86, .8255), mat('MR_KeyGap', 0x3a3a3a, 0, .5), gp)
    for q in range(36): box(f'gp_black{q}', (.018, .09, .014), (-.63 + q * .036, -.82, .833), black, gp) if q % 7 not in (2, 6) else None
    for sx, sy in ((-.6, -.6), (.6, -.6), (0, 1.0)): cyl(f'gp_leg{sx}{sy}', .05, .68, (sx, sy, .34), black, gp, 12)
    lid = node('gp_lid', gp, (.75, .22, 1.03))
    box('gp_lidslab', (1.5, 1.9, .03), (-.75, 0, 0), black, lid)
    stick('gp_prop', (0, -.2, 1.03), (0, -.2, 1.03), .01, black, gp, 4)
    box('gp_bench', (.8, .35, .05), (0, -1.45, .5), black, gp); [box(f'gp_bl{sx}', (.05, .3, .48), (sx * .35, -1.45, .24), black, gp) for sx in (-1, 1)]
    mt = node('metronome', rt, (2.1, 1.3, 1.06))
    lathe('mt_body', [(0, 0), (.07, 0), (.02, .22), (0, .22)], (0, 0, 0), mat('MR_Metro', 0x6a3a20, 0, .4, coat=.5), mt, n=4)
    arm = node('mt_arm', mt, (0, -.03, .04)); stick('mt_rod', (0, 0, 0), (0, 0, .2), .003, M_chrome(), arm, 4); box('mt_weight', (.02, .01, .02), (0, 0, .14), M_chrome(), arm)
    # chairs with stands (tiered)
    for r_ in range(3):
        y = -.3 - r_ * 1.0; z = r_ * .15
        box(f'riser{r_}', (6.5, 1.0, z + .02), (-.8, y, (z + .02) / 2), mat('MR_Riser', 0xb89870, 0, .5), rt) if r_ else None
        for c in range(6):
            x = -3.6 + c * 1.1; cz = z + .02
            box(f'ch{r_}{c}_seat', (.4, .4, .04), (x, y, cz + .44), mat('MR_Chair', 0x2a5aa0, 0, .5), rt)
            box(f'ch{r_}{c}_back', (.4, .04, .35), (x, y - .2, cz + .66), mat('MR_Chair', 0x2a5aa0, 0, .5), rt)
            for lx in (-1, 1):
                for ly in (-1, 1): stick(f'ch{r_}{c}_l{lx}{ly}', (x + lx * .17, y + ly * .17, cz), (x + lx * .17, y + ly * .17, cz + .43), .01, M_satin(), rt, 4)
            if c % 2 == 0:
                stick(f'ms{r_}{c}_post', (x + .4, y + .55, cz), (x + .4, y + .55, cz + 1.1), .01, M_blackmatte(), rt, 4)
                box(f'ms{r_}{c}_desk', (.45, .02, .3), (x + .4, y + .55, cz + 1.2), M_blackmatte(), rt, rot=(.3, 0, 0))
    # xylophone, drum, shelf
    xy = node('xylophone', rt, (-3.0, 2.4, 0))
    for sx in (-1, 1): stick(f'xy_leg{sx}', (sx * .5, 0, 0), (sx * .5, 0, .75), .02, M_walnut(), xy, 6)
    for q in range(12): box(f'xy_bar{q}', (.06, .35 - q * .015, .025), (-.45 + q * .082, 0, .8), mat(f'MR_Xy{q % 6}', (0xd84a4a, 0xf0a040, 0xf0d040, 0x5ab05a, 0x4a8ad8, 0x8a5ad8)[q % 6], 0, .3, coat=.6), xy)
    cyl('drum', .3, .35, (-1.8, 2.6, .2), mat('MR_Drum', 0xc83a2a, .3, .3, coat=.8), rt, 24)
    cyl('drum_head', .29, .01, (-1.8, 2.6, .38), mat('MR_Head', 0xf0ece4, 0, .6), rt, 24)
    for r_ in range(4):
        box(f'shelf{r_}', (.35, 2.4, .02), (X1 - .2, -1.5, .4 + r_ * .45), M_walnut(), rt)
        for q in range(14): box(f'score{r_}_{q}', (.25, .03, .3), (X1 - .2, -2.6 + q * .16, .56 + r_ * .45), mat(f'MR_Score{q % 4}', (0xf0e8d0, 0x3a5a8a, 0x8a3a3a, 0x3a7a5a)[q % 4], 0, .7), rt, rot=(0, 0, PI / 2))
    sign('mr_name', ['KURO 고등학교 음악실'], 2.0, .3, (-2.5, Y0 + .07, 2.5), (250, 246, 236), (40, 60, 120), rt, rot=(0, 0, PI), res=(800, 120), emit=0)
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-1.5, 1.5): box(f'cl{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('MR_Panel', 0xfff6ec, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lid, 'piano', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.5, (0, .75, 0)), (D_, (0, .75, 0))])
    for q, k in enumerate(keys):
        l0 = tuple(k.location); ks = [(0, l0)]
        for i in range(1, 33):
            t = i / 8; on = int(t * 4 + q * 1.7) % 5 == 0 and t > 1.5
            ks.append((t, (l0[0], l0[1], l0[2] - (.01 if on else 0))))
        clip(k, 'piano', 'location', ks)
    clip(arm, 'metronome', 'rotation_euler', [(t, (0, .5 * math.sin(t * PI * 2), 0)) for t in [i / 16 for i in range(65)]])
    return rt

for f in (senior_center, music_room): f.keep_origin = True
ASSETS = {'ka_set_senior_center': senior_center, 'ka_set_music_room': music_room}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
