"""Leisure sets: a bowling alley and an indoor ice rink.
ka_set_bowling: KURO 볼링장 (12 x 23 m): six maple lanes with arrows and dots, gutters and cappings, ten pins per lane,
  a neon masking unit over the pin decks, ball returns with balls, overhead score monitors, bucket-seat
  lounges, ball racks, a shoe counter and a neon wall sign.  Clips: 'illuminate', 'strike' (lane 3 ball rolls and
  the pins scatter), 'cosmic' (blacklight strips and neon pulse).
ka_set_ice_rink: KURO 아이스링크 (36 x 24 m hall): a rounded-corner rink with markings, white dasher boards with a
  yellow kick plate and glass, a stand of blue seats, team benches, a skate-rental counter, hanging high-bay lights
  and a resurfacing machine.  Clips: 'illuminate', 'resurface' (machine laps the rink), 'spot' (a spotlight sweeps
  the ice).
All names fictional (KURO).  run: python3 a_set_bowling_rink.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, FK

PI = math.pi
OFF = (.001, .001, .001)
FLOOR = (-PI / 2, 0, 0)

def lane_tex(im, d):
    W, H_ = im.size; r = random.Random(3)
    nb = 39; bw = W / nb
    for i in range(nb):
        c = 196 + r.randint(-14, 10)
        d.rectangle([int(i * bw), 0, int((i + 1) * bw), H_], fill=(c, int(c * .78), int(c * .52)))
        for _ in range(40):
            y = r.randint(0, H_); d.line([(int(i * bw) + 1, y), (int((i + 1) * bw) - 1, y)], fill=(c - 30, int((c - 30) * .78), int((c - 30) * .52)))
    for i in range(1, nb): d.line([(int(i * bw), 0), (int(i * bw), H_)], fill=(120, 88, 56))
    yf = H_ - 1; d.rectangle([0, yf - 6, W, yf], fill=(30, 24, 20))                   # foul line
    for k in range(7):                                                                     # arrows at ~4.6 m
        x = int((5 + k * 5 + .5) * bw); y = int(H_ * (1 - 4.6 / 16)) + abs(k - 3) * 10
        d.polygon([(x, y - 26), (x - 6, y + 4), (x + 6, y + 4)], fill=(30, 26, 22))
    for k in range(10):                                                                    # dots at 2 m
        x = int((3 + k * 3.7) * bw); y = int(H_ * (1 - 2.0 / 16)); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(30, 26, 22))
    d.rectangle([0, 0, W, int(H_ * (1 - 15.0 / 16))], fill=(218, 206, 186))              # pin deck lighter

def score_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 20, 70))
    f = ImageFont.truetype(FK, 34); fs = ImageFont.truetype(FK, 26)
    d.text((20, 12), 'KURO BOWL  LANE 3', font=f, fill=(255, 210, 60))
    names = ['도윤', '하린', '지후', '소이']; rr = random.Random(5)
    for p, n in enumerate(names):
        y = 70 + p * 70; d.rectangle([10, y, W - 10, y + 62], outline=(120, 160, 255), width=2)
        d.text((22, y + 14), n, font=f, fill=(255, 255, 255))
        tot = 0
        for fr in range(10):
            x = 150 + fr * 82; d.line([(x, y), (x, y + 62)], fill=(120, 160, 255), width=2)
            if fr < 6:
                s = rr.choice(['X', '9 /', '8 1', '7 2', 'X', '9 -']); tot += rr.randint(8, 20)
                d.text((x + 8, y + 4), s, font=fs, fill=(255, 230, 120) if s == 'X' else (230, 230, 255))
                d.text((x + 18, y + 32), str(tot), font=fs, fill=(255, 255, 255))
    d.text((W - 300, H_ - 50), 'STRIKE!', font=ImageFont.truetype(FK, 44), fill=(255, 80, 200))

PIN_PROF = [(0, 0), (.026, 0), (.042, .035), (.06, .11), (.058, .16), (.04, .22), (.03, .26), (.034, .3), (.034, .34), (.022, .37), (0, .382)]

def pin(name, parent, loc):
    g = node(name, parent, loc)
    lathe(f'{name}_b', PIN_PROF, (0, 0, 0), mat('BW_Pin', 0xf6f4f0, 0, .15, coat=1), g, n=14, angle=60)
    cyl(f'{name}_s', .033, .02, (0, 0, .29), mat('BW_PinRed', 0xc81e24, 0, .2, coat=1), g, 14)
    return g

def bowling(rt):
    X0, X1, Y0, Y1, H = -6, 6, -6, 17, 3.6
    LW, GW, CW = 1.05, .24, .13; PITCH = LW + 2 * GW + CW; NL = 6
    box('floor', (12, 23, .04), (0, 5.5, -.02), mat('BW_Carpet', 0x2a1a48, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), rt)
    box('ceiling', (12, 23, .04), (0, 5.5, H + .02), mat('BW_Ceil', 0x141420, 0, .8), rt)
    wm = mat('BW_Wall', 0x1e1a34, 0, .8)
    for nm, a, b in (('w_back', (X0, Y0), (X1, Y0)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_end', (X0, Y1), (X1, Y1))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.15)
    ltex = mat('BW_Lane', 0xffffff, 0, .12, tex=_tex('bw_lane.jpg', (512, 4096), lane_tex), coat=1)
    gut = mat('BW_Gutter', 0x30323a, .6, .3); cap = mat('BW_Cap', 0x1a1a22, .2, .4)
    box('approach', (NL * PITCH + .4, 4.6, .06), (0, -2.3 + 0.0, .0), mat('BW_Approach', 0xd2b088, 0, .2, coat=1, tex='bw_lane.jpg'), rt)
    strike_pins = []; ball3 = None
    for k in range(NL):
        x = -(NL - 1) * PITCH / 2 + k * PITCH
        plane_uv(f'lane{k}', LW, 16, (x, 8, .031), ltex, rt, rot=FLOOR)
        for sx in (-1, 1): box(f'gutter{k}{sx}', (GW, 16, .02), (x + sx * (LW + GW) / 2, 8, -.01), gut, rt)
        box(f'capping{k}', (CW, 16, .07), (x + (LW + PITCH) / 2 - CW / 2 + .0, 8, .035), cap, rt) if k < NL - 1 else None
        PY = 15.2
        for row in range(4):
            for i in range(row + 1):
                p = pin(f'pin{k}_{row}{i}', rt, (x + (i - row / 2) * .305, PY + row * .264, .03))
                if k == 2: strike_pins.append(p)
        box(f'pit{k}', (LW + .4, .8, .3), (x, 16.6, -.1), M_blackmatte(), rt)
        num = sign(f'lane_no{k}', [str(k + 1)], .35, .25, (x, 14.45, 2.35), (20, 10, 40), (255, 220, 80), rt, rot=(0, 0, 0), res=(160, 110))
    # masking unit
    box('masking', (12, .3, 1.3), (0, 14.6, 2.0), mat('BW_Mask', 0x10102a, 0, .6), rt)
    for q in range(12):
        sphere(f'mask_star{q}', .07, (-5.4 + q * .98, 14.44, 1.7 + .3 * (q % 3)), glow('BW_Star', 0xffd040, 8), rt, 10, 6)
    stick('mask_neon1', (-5.9, 14.44, 1.45), (5.9, 14.44, 1.45), .02, glow('BW_NeonPink', 0xff3cb4, 10), rt, 6)
    stick('mask_neon2', (-5.9, 14.44, 2.6), (5.9, 14.44, 2.6), .02, glow('BW_NeonBlue', 0x3cb4ff, 10), rt, 6)
    # ball returns between lane pairs
    bcols = (0xd81e48, 0x1e7ad8, 0x2ab04a, 0xf0b020, 0x8a2ad8, 0x101010, 0xf06020)
    for q, k in enumerate((0, 2, 4)):
        x = -(NL - 1) * PITCH / 2 + (k + .5) * PITCH
        br = node(f'ballret{q}', rt, (x, -.9, 0))
        rbox(f'br{q}_base', (.5, 1.4, .45), (0, 0, .225), mat('BW_Ret', 0x3a3a48, .3, .4), br, .05)
        rbox(f'br{q}_hood', (.55, .55, .45), (0, .5, .62), mat('BW_Hood', 0xd81e48, .2, .3, coat=1), br, .1)
        for b in range(4): sphere(f'br{q}_ball{b}', .109, (0, -.55 + b * .24, .56), mat(f'BW_Ball{b + q}', bcols[(b + q) % 7], 0, .1, coat=1), br, 20, 10)
    # score monitors
    stex = _tex('bw_score.jpg', (1000, 380), score_tex)
    for q in range(3):
        x = -(NL - 1) * PITCH / 2 + (2 * q + .5) * PITCH
        m = node(f'score{q}', rt, (x, -.2, 2.7))
        box(f'sc{q}_body', (1.3, .08, .55), (0, 0, 0), M_blackgloss(), m)
        plane_uv(f'sc{q}_scr', 1.24, .5, (0, -.042, 0), mat('BW_Score', 0xffffff, 0, .3, emit_tex=stex, emit_s=2.2, tex=stex), m)
        stick(f'sc{q}_rod', (0, 0, .27), (0, 0, .9), .02, M_satin(), m, 6)
    # lounges
    seat_cols = (0xf08020, 0x20b0c0, 0xf08020)
    for q in range(3):
        x = -(NL - 1) * PITCH / 2 + (2 * q + .5) * PITCH
        lg = node(f'lounge{q}', rt, (x, -3.0, 0))
        for s in range(4):
            a = PI * (.15 + .7 * s / 3)
            sx, sy = 1.1 * math.cos(a), -.5 + .5 * math.sin(a) - .6
            ch = node(f'lg{q}_seat{s}', lg, (sx, sy, 0), (0, 0, a - PI / 2))
            rbox(f'lg{q}_pan{s}', (.5, .45, .1), (0, 0, .45), mat(f'BW_Seat{q}', seat_cols[q], 0, .35, coat=.6), ch, .04)
            rbox(f'lg{q}_back{s}', (.5, .1, .45), (0, .22, .72), mat(f'BW_Seat{q}', seat_cols[q], 0, .35, coat=.6), ch, .04, rot=(.2, 0, 0))
            cyl(f'lg{q}_post{s}', .03, .4, (0, 0, 0), M_chrome(), ch, 8)
        cyl(f'lg{q}_table', .35, .03, (0, -.4, .72), mat('BW_Table', 0x202028, 0, .3, coat=.6), lg, 24)
        cyl(f'lg{q}_tpost', .04, .7, (0, -.4, .01), M_chrome(), lg, 8)
    # ball racks on the left wall
    for r_ in range(3):
        stick(f'rack_rail{r_}', (X0 + .25, 1.0, .5 + r_ * .4), (X0 + .25, 6.0, .5 + r_ * .4), .03, M_chrome(), rt, 8)
        for b in range(16): sphere(f'rack_ball{r_}_{b}', .109, (X0 + .25, 1.2 + b * .3, .62 + r_ * .4), mat(f'BW_Ball{(b + r_) % 7}', bcols[(b + r_) % 7], 0, .1, coat=1), rt, 16, 8)
    # shoe counter at the back-right
    sc = node('shoe_counter', rt, (3.5, -5.2, 0))
    box('shc_desk', (3.0, .7, 1.05), (0, 0, .525), mat('BW_Desk', 0x2a2a3a, .2, .4), sc)
    box('shc_top', (3.1, .8, .04), (0, 0, 1.07), mat('BW_DeskTop', 0xd81e48, 0, .3, coat=.6), sc)
    for q in range(5):
        for r_ in range(4): rbox(f'shoe{q}{r_}', (.12, .3, .1), (-1.0 + q * .5, .55, 1.3 + r_ * .25), mat('BW_Shoe', 0xd84030 if (q + r_) % 2 else 0x2a5ad8, 0, .5), sc, .03)
    box('shc_shelf', (3.0, .35, 1.2), (0, .6, 1.7), mat('BW_Shelf', 0x1a1a24, 0, .6), sc)
    sign('bw_name', ['KURO BOWL'], 3.6, .8, (-2.5, Y0 + .09, 2.5), (20, 10, 40), (255, 60, 190), rt, rot=(0, 0, PI), res=(900, 200), emit=6)
    lights = node('lights', rt)
    for y in (-3.0, -1.0):
        for x in (-4, 0, 4): box(f'appr_light{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('BW_Panel', 0xfff4e4, 10), lights)
    for y in (3, 7, 11):
        stick(f'lane_light{y}', (-5.5, y, H - .1), (5.5, y, H - .1), .05, glow('BW_LaneL', 0xfff8ee, 12), lights, 6)
    stick('deck_light', (-5.5, 14.3, 1.35), (5.5, 14.3, 1.35), .04, glow('BW_DeckL', 0xffffff, 18), lights, 6)
    lights.scale = OFF
    cosmic = node('cosmic', rt)
    for k in range(NL + 1):
        x = -NL * PITCH / 2 + k * PITCH
        stick(f'uv_strip{k}', (x, 0, .08), (x, 14.4, .08), .015, glow('BW_UV', 0x8a3cff, 10), cosmic, 6)
    cosmic.scale = OFF
    # the strike ball on lane 3
    x3 = -(NL - 1) * PITCH / 2 + 2 * PITCH
    ball3 = node('strike_ball', rt, (x3, -.3, .14))
    sphere('sb_ball', .109, (0, 0, 0), mat('BW_Strike', 0x1e7ad8, 0, .08, coat=1), ball3, 24, 12)
    for q, (a, b) in enumerate(((.04, .06), (-.03, .07), (0, .095))): cyl(f'sb_hole{q}', .012, .02, (a, -.1 + q * 0, b), M_blackmatte(), ball3, 8, rot=(PI / 2, 0, 0))
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(cosmic, 'illuminate', 'scale', [(0, OFF), (D_, (.0012, .0012, .0012))])
    clip(cosmic, 'cosmic', 'scale', [(0, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lights, 'cosmic', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (.55, OFF), (D_, OFF)])
    p0 = tuple(ball3.location)
    clip(ball3, 'strike', 'location', [(0, p0), (.3, p0), (2.0, (x3 + .05, 15.3, .14)), (2.6, (x3 + .1, 16.4, -.05)), (D_, (x3 + .1, 16.4, -.05))])
    clip(ball3, 'strike', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (2.0, (-140, 0, 0)), (2.6, (-180, 0, 0)), (D_, (-180, 0, 0))], linear=True)
    rr = random.Random(9)
    for p in strike_pins:
        q = tuple(p.location); dx = (q[0] - x3) * 2.5 + rr.uniform(-.25, .25); dy = rr.uniform(.2, .9)
        t0 = 2.0 + (q[1] - 15.2) * .3
        rx, ry = rr.uniform(-1.6, -1.2), rr.uniform(-1.4, 1.4)
        clip(p, 'strike', 'location', [(0, q), (t0, q), (t0 + .35, (q[0] + dx, q[1] + dy, .06)), (D_, (q[0] + dx, q[1] + dy, .06))])
        clip(p, 'strike', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .35, (rx, ry, rr.uniform(-2, 2))), (D_, (rx, ry, 0))])
    return rt

def rink_tex(im, d):
    W, H_ = im.size; s = W / 26.0
    d.rectangle([0, 0, W, H_], fill=(40, 42, 50))
    d.rounded_rectangle([0, 0, W - 1, H_ - 1], radius=int(4 * s), fill=(236, 242, 248))
    X = lambda x: int(W / 2 + x * s); Y = lambda y: int(H_ / 2 - y * s)
    d.rectangle([X(-.15), 0, X(.15), H_], fill=(200, 40, 50))
    for sx in (-1, 1):
        d.rectangle([X(sx * 4 - .15), 0, X(sx * 4 + .15), H_], fill=(40, 80, 200))
        d.rectangle([X(sx * 11.5 - .03), Y(5.6), X(sx * 11.5 + .03), Y(-5.6)], fill=(200, 40, 50))
        for sy in (-1, 1):
            cx, cy = sx * 8.8, sy * 2.6; r = 2.0
            d.ellipse([X(cx - r), Y(cy + r), X(cx + r), Y(cy - r)], outline=(200, 40, 50), width=4)
            d.ellipse([X(cx - .15), Y(cy + .15), X(cx + .15), Y(cy - .15)], fill=(200, 40, 50))
        d.pieslice([X(sx * 11.5 - 1.0), Y(1.0), X(sx * 11.5 + 1.0), Y(-1.0)], 90 if sx > 0 else 270, 270 if sx > 0 else 90, fill=(150, 190, 240))
    d.ellipse([X(-2.3), Y(2.3), X(2.3), Y(-2.3)], outline=(40, 80, 200), width=4)
    d.ellipse([X(-.2), Y(.2), X(.2), Y(-.2)], fill=(40, 80, 200))
    rr = random.Random(2)
    for _ in range(900):
        x, y = rr.randint(0, W), rr.randint(0, H_); l = rr.randint(10, 60); a = rr.uniform(0, PI)
        c = d.im.getpixel((min(x, W - 1), min(y, H_ - 1))) if False else None
        d.line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], fill=(214, 222, 232), width=1)

def ice_rink(rt):
    X0, X1, Y0, Y1, H = -18, 18, -12, 12, 9.0
    A, B, R = 13, 6.5, 4.0
    box('floor', (36, 24, .04), (0, 0, -.02), mat('IR_Rubber', 0x2a2c34, 0, .9, ntex='concrete_nrm.jpg', nstr=.4), rt)
    box('ceiling', (36, 24, .04), (0, 0, H + .02), mat('IR_Ceil', 0x30343c, .3, .7), rt)
    wm = mat('IR_Wall', 0x5a6a7a, .1, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(3, 6, 0, 3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    plane_uv('ice', 2 * A, 2 * B, (0, 0, .03), mat('IR_Ice', 0xffffff, 0, .06, tex=_tex('ir_ice.jpg', (2048, 1024), rink_tex), coat=1), rt, rot=FLOOR)
    board = mat('IR_Board', 0xf4f6f8, 0, .35, coat=.4); kick = mat('IR_Kick', 0xf0c020, 0, .4); cap_ = mat('IR_Cap', 0xe02a2a, 0, .4)
    glass = mat('IR_Glass', 0xf4f8ff, 0, .03, transm=.9, alpha=.25, double=True)
    def seg(nm, a, b, gl):
        (x0, y0), (x1, y1) = a, b; L = math.hypot(x1 - x0, y1 - y0); rz = math.atan2(y1 - y0, x1 - x0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        box(f'{nm}_b', (L + .02, .1, .9), (cx, cy, .65), board, rt, rot=(0, 0, rz))
        box(f'{nm}_k', (L + .02, .11, .2), (cx, cy, .1), kick, rt, rot=(0, 0, rz))
        box(f'{nm}_c', (L + .02, .14, .05), (cx, cy, 1.12), cap_, rt, rot=(0, 0, rz))
        if gl: box(f'{nm}_g', (L, .02, 1.4), (cx, cy, 1.85), glass, rt, rot=(0, 0, rz))
    pts = []
    for q, (cx, cy, a0) in enumerate(((A - R, B - R, 0), (-(A - R), B - R, PI / 2), (-(A - R), -(B - R), PI), (A - R, -(B - R), 3 * PI / 2))):
        for i in range(9): a = a0 + i * PI / 2 / 8; pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        gl = not (abs(a[1] - b[1]) < .01 and a[1] > 0)                     # no glass on the stand side
        seg(f'board{i}', a, b, gl)
    # stand on +y side
    st = node('stand', rt)
    for k in range(6):
        y = B + 1.5 + k * .8; z = .5 + k * .45
        box(f'step{k}', (22, .8, z), (0, y, z / 2), mat('IR_Step', 0x7a8290, 0, .7), st)
        for s in range(22):
            x = -10.5 + s * 1.0
            box(f'seat{k}_{s}', (.45, .4, .06), (x, y - .05, z + .38), mat('IR_Seat', 0x1e5ac8, 0, .4, coat=.4), st)
            box(f'sback{k}_{s}', (.45, .06, .38), (x, y + .17, z + .6), mat('IR_Seat', 0x1e5ac8, 0, .4, coat=.4), st)
            box(f'sleg{k}_{s}', (.06, .3, .34), (x, y, z + .17), M_satin(), st)
    # team benches on -y side
    for q, x in enumerate((-5, 5)):
        bn = node(f'bench{q}', rt, (x, -B - .9, 0))
        box(f'bn{q}_floor', (6, 1.4, .12), (0, 0, .06), mat('IR_BenchFl', 0x30343c, 0, .8), bn)
        box(f'bn{q}_seat', (5.6, .4, .08), (0, -.4, .48), mat('IR_Bench', 0xe02a2a, 0, .4), bn)
        box(f'bn{q}_back', (6, .1, 1.1), (0, -.7, .55), board, bn)
        sign(f'bn{q}_label', ['KURO ' + ('WOLVES' if q == 0 else 'COMETS')], 2.2, .3, (0, -.64, .85), (20, 30, 60), (255, 255, 255), bn, rot=(0, 0, PI), res=(700, 100), emit=0)
    # rental counter by the entrance
    rc = node('rental', rt, (4.5, Y0 + 1.2, 0))
    box('rc_desk', (4.5, .8, 1.1), (0, 0, .55), mat('IR_Desk', 0x2a5ad8, .1, .4), rc)
    for q in range(10):
        for r_ in range(3): rbox(f'skate{q}{r_}', (.12, .3, .2), (-2 + q * .45, -.6, 1.25 + r_ * .38), mat('IR_Skate', 0x101014 if (q + r_) % 3 else 0xf0f0f0, 0, .4), rc, .03)
    box('rc_shelf', (4.6, .3, 1.3), (0, -.75, 1.6), mat('IR_Shelf', 0x8a8a90, .4, .4), rc)
    sign('rc_sign', ['스케이트 대여  KURO ICE'], 3.6, .4, (0, -.95, 2.6), (20, 40, 120), (255, 255, 255), rc, rot=(0, 0, 0), res=(1000, 110), emit=3)
    sign('ir_banner', ['KURO 아이스링크'], 8, 1.2, (0, Y1 - .12, 6.5), (20, 40, 120), (255, 255, 255), rt, rot=(0, 0, 0), res=(1200, 180), emit=3)
    # scoreboard cube
    sb = node('scoreboard', rt, (0, 0, 6.8))
    for q, rz in enumerate((0, PI / 2, PI, -PI / 2)):
        box(f'sb_face{q}', (2.0, .1, 1.2), (math.sin(rz) * 1.0, -math.cos(rz) * 1.0, 0), M_blackgloss(), sb, rot=(0, 0, rz))
        sign(f'sb_txt{q}', ['WOLVES  3', 'COMETS  2'], 1.8, .7, (math.sin(rz) * 1.06, -math.cos(rz) * 1.06, 0), (8, 8, 12), (255, 70, 50), sb, rot=(0, 0, rz), res=(800, 220), emit=4)
    for sx in (-1, 1): stick(f'sb_cable{sx}', (sx * .8, 0, .6), (sx * .8, 0, 2.2), .01, M_satin(), sb, 4)
    # roof trusses
    for q in range(7):
        x = -15 + q * 5
        stick(f'truss{q}', (x, Y0, H - .3), (x, Y1, H - .3), .08, mat('IR_Truss', 0x8a9098, .6, .4), rt, 6)
    # resurfacer
    zm = node('resurfacer', rt, (0, -3.5, .03))
    rbox('zm_body', (2.6, 1.6, 1.0), (0, 0, .7), mat('IR_ZBody', 0xf4f4f4, .1, .3, coat=.6), zm, .1)
    rbox('zm_tank', (1.6, 1.5, .5), (-.4, 0, 1.45), mat('IR_ZTank', 0x1e5ac8, .1, .3, coat=.6), zm, .1)
    rbox('zm_cab', (.8, 1.0, .9), (.7, 0, 1.6), mat('IR_ZCab', 0x1a1a1c, .1, .3, alpha=.6), zm, .05)
    box('zm_cond', (.4, 1.8, .25), (-1.45, 0, .2), M_satin(), zm)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'zm_wheel{sx}{sy}', .3, .25, (sx * .8, sy * .8, .3), M_blackmatte(), zm, 16, rot=(PI / 2, 0, 0))
    for q, rz in enumerate((-PI / 2, PI / 2)):
        sign(f'zm_logo{q}', ['KURO'], .9, .3, (0, (.81 if q else -.81), .75), (244, 244, 244), (30, 80, 200), zm, rot=(0, 0, 0 if q == 0 else PI), res=(400, 120), emit=0)
    lights = node('lights', rt)
    for x in range(-15, 16, 5):
        for y in (-7, 0, 7):
            cyl(f'hb_shade{x}{y}', .35, .35, (x, y, H - 1.075), mat('IR_Shade', 0x4a4e56, .6, .4), lights, 16, r2=.15)
            cyl(f'hb_lamp{x}{y}', .3, .02, (x, y, H - 1.08), glow('IR_Lamp', 0xf4f8ff, 40), lights, 16)
    lights.scale = OFF
    spot = node('spot', rt, (-8, 0, .05))
    cyl('spot_disc', 1.6, .005, (0, 0, 0), mat('IR_SpotDisc', 0xffffff, 0, .3, emit=0xfff0c0, emit_s=3, alpha=.55), spot, 32)
    spot.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    ks_l, ks_r = [], []
    for i in range(33):
        t = i / 8; a = -PI / 2 + t / D_ * 2 * PI
        ks_l.append((t, (9.0 * math.cos(a), 3.5 * math.sin(a), .03)))
        ks_r.append((t, (0, 0, a + PI / 2)))
    clip(zm, 'resurface', 'location', ks_l); clip(zm, 'resurface', 'rotation_euler', ks_r)
    clip(spot, 'illuminate', 'scale', [(0, OFF), (D_, (.0012, .0012, .0012))])
    clip(spot, 'spot', 'scale', [(0, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(spot, 'spot', 'location', [(t, (-8 + 16 * t / D_, 2.5 * math.sin(t * 2.2), .05)) for t in [i / 8 for i in range(33)]])
    clip(lights, 'spot', 'scale', [(0, OFF), (D_, OFF)])
    return rt

for f in (bowling, ice_rink): f.keep_origin = True
ASSETS = {'ka_set_bowling': bowling, 'ka_set_ice_rink': ice_rink}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
