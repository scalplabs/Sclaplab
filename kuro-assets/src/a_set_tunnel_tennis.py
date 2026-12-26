"""Sets: a road tunnel and an outdoor tennis court.
ka_set_tunnel: KURO터널 (60 m two-lane road tunnel): an arched tiled vault, sodium light rows, jet fans, emergency
  phone and fire extinguisher niches, green exit signs with distances, lane lines, side walkways with curbs and
  passing cars.  Clips: 'illuminate', 'traffic' (cars pass with their lights), 'fans' (the jet fans spin),
  'flicker' (one light row flickers).
ka_set_tennis_court: KURO 테니스장 (hard court 36 x 18 m with run-off): the blue court with white lines, the net with
  posts, chain-link fences with windscreen, an umpire chair, player benches with towels and bottles, a ball
  machine, a ball cart and light towers.  Clips: 'illuminate', 'rally' (a ball flies back and forth over the net),
  'machine' (the ball machine fires), 'score' (the scoreboard updates).
All names fictional.  run: python3 a_set_tunnel_tennis.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def tunnel(rt):
    L = 60.0; R = 6.0
    rr = random.Random(192)
    uv_box(box('road', (L, 8.0, .2), (0, 0, -.1), mat('TN_Road', 0xffffff, 0, .7, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg'), rt), 4.0)
    white = mat('TN_White', 0xf0f0ec, 0, .6)
    for q in range(20): box(f'lane{q}', (3.0, .14, .004), (-28.5 + q * 3.0 * 1.0 + (q % 2) * 0, 0, .002), white if q % 2 == 0 else mat('TN_Gap', 0x2a2a2a, 0, .8), rt)
    for sy in (-1, 1): box(f'edge{sy}', (L, .15, .004), (0, sy * 3.8, .002), white, rt)
    for sy in (-1, 1):
        box(f'walk{sy}', (L, 1.0, .3), (0, sy * 4.5, .15), mat('TN_Walk', 0x9a9a96, 0, .7), rt)
        box(f'curb{sy}', (L, .12, .32), (0, sy * 4.0, .16), mat('TN_Curb', 0xe8d040, 0, .5), rt)
    tile = mat('TN_Tile', 0xffffff, 0, .25, tex=_tex('tn_tile.jpg', (512, 512), tile_tex((226, 228, 226), (170, 174, 174), 8)), coat=.5)
    conc = mat('TN_Conc', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg')
    N = 20
    for i in range(N):
        a0 = PI * i / N; a1 = PI * (i + 1) / N; am = (a0 + a1) / 2
        y = R * math.cos(am); z = 1.0 + R * math.sin(am)
        seg = 2 * R * math.sin(PI / N / 2) + .02
        ob = box(f'vault{i}', (L, .25, seg), (0, y * 1.0, z), tile if (math.sin(am) < .55) else conc, rt, rot=(am, 0, 0))
        uv_box(ob, 1.0)
    for sy in (-1, 1): uv_box(box(f'wall{sy}', (L, .25, 1.1), (0, sy * (R + .12), .55), tile, rt), 1.0)
    # light rows
    lights = node('lights', rt); flick = node('flick_row', lights)
    for sy in (-1, 1):
        a = PI / 2 - sy * .55; y = (R - .2) * math.cos(a); z = 1.0 + (R - .2) * math.sin(a)
        for q in range(15):
            x = -28 + q * 4
            box(f'lh{sy}{q}', (1.3, .22, .12), (x, y, z), mat('TN_LH', 0x5a5e62, .5, .4), rt, rot=(sy * .55, 0, 0))
            box(f'lg{sy}{q}', (1.2, .16, .02), (x, y - sy * .02, z - .07), glow('TN_Sodium2', 0xffb060, 70), flick if (sy > 0 and 4 <= q < 8) else lights, rot=(sy * .55, 0, 0))
    # jet fans
    fans = []
    for q, x in enumerate((-15, 15)):
        for sy in (-1.3, 1.3):
            fg = node(f'fan{q}{sy}', rt, (x, sy, 1.0 + R - 1.0))
            cyl(f'fan{q}{sy}_body', .55, 3.0, (-1.5, 0, 0), mat('TN_Fan', 0xb8bcc0, .6, .35), fg, 24, rot=(0, PI / 2, 0))
            torus(f'fan{q}{sy}_lip', .55, .04, (1.5, 0, 0), M_satin(), fg, 24, 6, rot=(0, PI / 2, 0))
            stick(f'fan{q}{sy}_hang', (0, 0, .5), (0, 0, 1.0), .04, M_satin(), fg, 6)
            rot = node(f'fan{q}{sy}_rotor', fg, (1.45, 0, 0))
            for b in range(5): box(f'fan{q}{sy}_bl{b}', (.02, .1, .48), (0, 0, 0), mat('TN_Blade', 0x3a3e42, .4, .5), rot, rot=(b * 2 * PI / 5, 0, 0))
            fans.append(rot)
    # niches
    for q, x in enumerate((-20, 0, 20)):
        sy = -1 if q % 2 == 0 else 1; yw = sy * (R - .45)
        box(f'niche{q}', (1.4, .9, 1.8), (x, yw + sy * .4, 1.4), mat('TN_Niche', 0x2a8a3a, 0, .5), rt)
        sign(f'niche{q}_t', ['비상전화', 'SOS'], 1.1, .4, (x, yw - sy * .06, 2.0), (40, 140, 60), (255, 255, 255), rt, rot=(0, 0, PI if sy < 0 else 0), res=(440, 160), emit=1.5)
        box(f'ext{q}', (.6, .9, .9), (x + 1.4, yw + sy * .4, 1.0), mat('TN_Ext', 0xd82a1a, 0, .4), rt)
        sign(f'ext{q}_t', ['소화기'], .5, .18, (x + 1.4, yw - sy * .06, 1.3), (216, 42, 26), (255, 255, 255), rt, rot=(0, 0, PI if sy < 0 else 0), res=(250, 90), emit=0)
    for q, x in enumerate((-25, 5, 25)):
        y = -(R - .6)
        sign(f'exit{q}', ['비상구 ←', f'{(q + 1) * 150}m'], 1.2, .5, (x, y + .3, 3.2), (20, 140, 60), (255, 255, 255), rt, res=(480, 200), emit=2, rot=(0, 0, -PI / 2))
        sign(f'exit{q}b', ['비상구 ←', f'{(q + 1) * 150}m'], 1.2, .5, (x + .02, y + .3, 3.2), (20, 140, 60), (255, 255, 255), rt, res=(480, 200), emit=2, rot=(0, 0, PI / 2))
    sign('tn_name', ['KURO터널  L=1,240m'], 4.0, .6, (-29.8, 0, 5.4), (30, 60, 130), (255, 255, 255), rt, res=(1600, 240), emit=1, rot=(0, 0, PI / 2))
    # traffic
    traffic = []
    for k in range(4):
        lane = (-1.9, 1.9, -1.9, 1.9)[k]; dirn = 1 if lane < 0 else -1
        tg = node(f'car{k}', rt, ((-40 - k * 12) * dirn, lane, 0), (0, 0, 0 if dirn > 0 else PI))
        rbox(f'car{k}_body', (4.4, 1.85, .85), (0, 0, .6), mat(f'TN_Car{k % 3}', (0x18181c, 0xe0e0e4, 0x1a2a4a)[k % 3], .5, .25, coat=1), tg, .2)
        rbox(f'car{k}_cab', (2.3, 1.65, .55), (-.2, 0, 1.25), mat('TN_CarGlass', 0x10161e, .3, .05, coat=1), tg, .15)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(f'car{k}_w{sx}{sy}', .33, .22, (sx * 1.4, sy * .82, .33), M_blackmatte(), tg, 16, rot=(PI / 2, 0, 0))
        for sy in (-.62, .62):
            box(f'car{k}_hl{sy}', (.05, .32, .12), (2.21, sy, .72), glow('TN_HL', 0xf8f8ff, 30), tg)
            box(f'car{k}_tl{sy}', (.05, .32, .12), (-2.21, sy, .78), glow('TN_TL', 0xff2010, 15), tg)
        traffic.append((tg, dirn))
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    ks = [(0, (1, 1, 1))]; t = .6; on = True
    while t < D_ - .1:
        ks += [(t, (1, 1, 1) if on else OFF), (t + .01, OFF if on else (1, 1, 1))]; on = not on; t += rr.choice((.08, .15, .4, .9))
    ks.append((D_, (1, 1, 1) if on else OFF2))
    clip(flick, 'flicker', 'scale', ks)
    for tg, dirn in traffic:
        x0 = tg.location.x
        clip(tg, 'traffic', 'location', [(0, (x0, tg.location.y, 0)), (D_, (x0 + dirn * 110, tg.location.y, 0))], linear=True)
    for r_ in fans: clip(r_, 'fans', 'rotation_euler', [(0, (0, 0, 0)), (D_, (D_ * 18, 0, 0))], linear=True)
    return rt

def score_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 40, 30)); f = ImageFont.truetype(FK, 56)
        for i, (n, s) in enumerate((('KIM', ('6  3  4', '6  3  5')[k]), ('LEE', '4  6  4'))):
            d.text((40, 60 + i * 110), n, font=f, fill=(255, 255, 255)); d.text((W - 40, 60 + i * 110), s, font=f, fill=(255, 220, 80), anchor='ra')
    return fn

def tennis_court(rt):
    rr = random.Random(1922)
    uv_box(box('surround', (40, 22, .04), (0, 0, -.02), mat('TC_Out', 0x2a6a4a, 0, .7), rt), 2)
    box('court', (23.77 + 6, 10.97 + 4, .01), (0, 0, .003), mat('TC_Court', 0x2a5a9a, 0, .65), rt)
    lm = mat('TC_Line', 0xf4f4f0, 0, .6)
    hw, hs, hl = 10.97 / 2, 8.23 / 2, 23.77 / 2
    for y in (-hw, -hs, hs, hw): box(f'side{y}', (23.77, .05, .004), (0, y, .01), lm, rt)
    for x in (-hl, hl): box(f'base{x}', (.1, 10.97, .004), (x, 0, .01), lm, rt)
    for x in (-6.4, 6.4): box(f'svc{x}', (.05, 8.23, .004), (x, 0, .01), lm, rt)
    box('ctr', (12.8, .05, .004), (0, 0, .01), lm, rt)
    for x in (-hl, hl): box(f'mark{x}', (.2, .05, .004), (x - math.copysign(.1, x), 0, .01), lm, rt)
    # net
    for sy in (-1, 1): stick(f'post{sy}', (0, sy * (hw + .9), 0), (0, sy * (hw + .9), 1.07), .04, mat('TC_Post', 0x1a3a2a, .5, .4), rt, 10)
    box('net', (.01, 2 * (hw + .9), .95), (0, 0, .5), mat('TC_Net', 0x1a1a1a, 0, .8, alpha=.5, double=True), rt)
    box('net_tape', (.03, 2 * (hw + .9), .06), (0, 0, .95), mat('TC_Tape', 0xf8f8f4, 0, .6), rt)
    box('net_strap', (.03, .05, .95), (0, 0, .48), mat('TC_Tape', 0xf8f8f4, 0, .6), rt)
    # fences
    fm = mat('TC_Fence', 0x1a3a2a, .4, .5, alpha=.35, double=True)
    ws = mat('TC_Wind', 0x1a4a3a, 0, .8)
    for sx in (-1, 1):
        box(f'fence_e{sx}', (.02, 22, 3.6), (sx * 20, 0, 1.8), fm, rt)
        box(f'wind_e{sx}', (.03, 22, 1.8), (sx * 19.98, 0, .9), ws, rt)
        sign(f'wind_txt{sx}', ['KURO 테니스장'], 6, .6, (sx * 19.95, 0, 1.3), (26, 74, 58), (255, 255, 255), rt, res=(1200, 120), emit=0, rot=(0, 0, -sx * PI / 2))
    for sy in (-1, 1):
        box(f'fence_s{sy}', (40, .02, 3.6), (0, sy * 11, 1.8), fm, rt)
    for q in range(11):
        for sy in (-1, 1): stick(f'fp{q}{sy}', (-20 + q * 4, sy * 11, 0), (-20 + q * 4, sy * 11, 3.6), .04, mat('TC_Post', 0x1a3a2a, .5, .4), rt, 6)
    # umpire chair
    uc = node('umpire', rt, (0, -hw - 1.6, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'uc_leg{sx}{sy}', (sx * .35, sy * .35, 0), (sx * .25, sy * .25, 1.6), .03, mat('TC_Chair', 0x2a4a3a, .3, .5), uc, 6)
    box('uc_seat', (.6, .6, .06), (0, 0, 1.65), mat('TC_Chair', 0x2a4a3a, .3, .5), uc)
    box('uc_back', (.6, .05, .5), (0, -.3, 1.9), mat('TC_Chair', 0x2a4a3a, .3, .5), uc)
    for q in range(4): box(f'uc_step{q}', (.5, .2, .03), (0, .45, .35 + q * .35), mat('TC_Chair', 0x2a4a3a, .3, .5), uc)
    # benches
    for sx in (-1, 1):
        x = sx * 2.2; y = -hw - 1.8
        box(f'bench{sx}', (1.8, .45, .05), (x, y, .45), M_walnut(), rt)
        for e in (-1, 1): box(f'bench{sx}_l{e}', (.05, .45, .45), (x + e * .8, y, .225), M_satin(), rt)
        rbox(f'towel{sx}', (.4, .3, .05), (x - .4, y, .5), mat(f'TC_Towel{sx}', (0xf4f4f0, 0xe85a6a)[sx > 0], 0, .9), rt, .02)
        cyl(f'bottle{sx}', .04, .25, (x + .3, y, .475), mat('TC_Bottle', 0x6ac0f0, 0, .1, alpha=.6), rt, 12)
        rbox(f'bag{sx}', (.8, .3, .3), (x + .5, y - .1, .15), mat(f'TC_Bag{sx}', (0x1a1a1a, 0xf0f0ee)[sx > 0], 0, .5), rt, .1)
        stick(f'racket{sx}', (x - .1, y + .2, .48), (x - .1, y - .2, .48), .015, M_blackgloss(), rt, 6)
    # ball machine + cart
    bm = node('machine', rt, (-hl - 2.5, 0, 0), (0, 0, -PI / 2))
    rbox('bm_body', (.6, .5, .5), (0, 0, .35), mat('TC_BM', 0xd8d8d4, .2, .4), bm, .05)
    lathe('bm_hopper', [(.18, 0), (.35, .4)], (0, 0, .6), mat('TC_Hopper', 0x2a2a2a, 0, .5, alpha=.7), bm, 24, close_top=False)
    for q in range(18): sphere(f'bm_ball{q}', .033, (rr.uniform(-.2, .2), rr.uniform(-.2, .2), .7 + rr.uniform(0, .2)), mat('TC_Ball', 0xd8f040, 0, .8), bm, 8, 6)
    cyl('bm_barrel', .05, .25, (0, -.25, .45), M_blackmatte(), bm, 12, rot=(PI / 2, 0, 0))
    for sx in (-1, 1): cyl(f'bm_wheel{sx}', .1, .05, (sx * .3, .15, .1), M_blackmatte(), bm, 16, rot=(0, PI / 2, 0))
    shot = node('shot', bm, (0, -.4, .45)); sphere('shot_ball', .033, (0, 0, 0), mat('TC_Ball', 0xd8f040, 0, .8), shot, 10, 8)
    cart = node('cart', rt, (-hl - 1.5, 3.5, 0))
    for sx in (-1, 1): stick(f'cart_l{sx}', (sx * .2, 0, 0), (sx * .2, 0, .8), .015, M_satin(), cart, 6)
    lathe('cart_bask', [(.22, 0), (.25, .3)], (0, 0, .7), mat('TC_Bask', 0x3a3a3a, .5, .4, alpha=.6), cart, 16, close_top=False)
    for q in range(30): sphere(f'cart_b{q}', .033, (rr.uniform(-.17, .17), rr.uniform(-.17, .17), .73 + rr.uniform(0, .22)), mat('TC_Ball', 0xd8f040, 0, .8), cart, 8, 6)
    for q in range(14): sphere(f'floor_ball{q}', .033, (rr.uniform(-hl - 2, -6), rr.uniform(-5, 5), .033), mat('TC_Ball', 0xd8f040, 0, .8), rt, 8, 6)
    # rally ball
    ball = node('rally_ball', rt, (-hl + 1, 1.5, 1.0)); sphere('rally_b', .033, (0, 0, 0), mat('TC_Ball', 0xd8f040, 0, .8), ball, 10, 8)
    # scoreboard
    sb = node('scoreboard', rt, (0, hw + 2.5, 0), (0, 0, 0))
    for sx in (-1, 1): stick(f'sb_p{sx}', (sx * .9, 0, 0), (sx * .9, 0, 2.6), .05, M_satin(), sb, 8)
    box('sb_box', (2.2, .15, 1.2), (0, 0, 2.2), M_blackmatte(), sb)
    boards = [plane_uv(f'sb_f{k}', 2.0, 1.0, (0, -.08, 2.2), mat(f'TC_SB{k}', 0xffffff, 0, .3, tex=_tex(f'tc_sb{k}.jpg', (640, 320), score_fn(k)), emit=0xffffff, emit_s=1.3, emit_tex=True), sb) for k in range(2)]
    # light towers
    lights = node('lights', rt)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 14, sy * 11.6
            stick(f'lt{sx}{sy}', (x, y, 0), (x, y, 9), .1, mat('TC_LT', 0x8a8e92, .6, .4), rt, 8)
            box(f'lt{sx}{sy}_head', (1.6, .3, .6), (x, y - sy * .2, 9), mat('TC_LH', 0x3a3e42, .5, .4), rt)
            box(f'lt{sx}{sy}_g', (1.5, .02, .5), (x, y - sy * .36, 9), glow('TC_Flood2', 0xf4f8ff, 400), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    kb = []
    for i in range(41):
        t = i / 10; ph = (t % 2.0) / 2.0; leg = int(t // 2.0) % 2
        u = ph if leg == 0 else 1 - ph
        x = -hl + 1 + u * (2 * hl - 2); y = 1.5 - 3 * u if leg == 0 else -1.5 + 3 * (1 - u)
        z = .3 + 1.6 * math.sin(PI * min(1, ph * 1.25)) if ph < .8 else .3 + .6 * math.sin(PI * (ph - .8) / .2)
        kb.append((t, (x, y, max(.04, z))))
    clip(ball, 'rally', 'location', kb, linear=True)
    shot.scale = OFF
    clip(shot, 'machine', 'scale', [(0, OFF), (1.0, OFF), (1.02, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(shot, 'machine', 'location', [(0, (0, -.4, .45)), (1.0, (0, -.4, .45)), (2.2, (0, -11, 1.8)), (3.0, (0, -16, .05)), (D_, (0, -17, .05))])
    clip(boards[0], 'score', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    boards[1].scale = OFF
    clip(boards[1], 'score', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (tunnel, tennis_court): f.keep_origin = True
ASSETS = {'ka_set_tunnel': tunnel, 'ka_set_tennis_court': tennis_court}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
