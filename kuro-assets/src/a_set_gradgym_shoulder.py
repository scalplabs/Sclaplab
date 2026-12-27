"""Sets: a school gymnasium set up for a graduation ceremony, and an expressway shoulder at night with a broken-down car.
ka_set_graduation_gym: KURO고등학교 졸업식 강당 (24 x 16 m): a wooden sports floor with court lines, a raised stage with a
  lectern, a big banner, flower stands and a school flag, rows of folding chairs for graduates and parents, basketball
  hoops folded up, high windows, a balcony rail and confetti.  Clips: 'illuminate', 'confetti' (confetti falls),
  'flags' (the banner and flags sway), 'spot' (a stage spotlight sweeps).
ka_set_highway_shoulder: KURO고속도로 갓길 (40 x 14 m): a three-lane expressway at night with lane marks, a steel
  guardrail, a sound wall, a broken-down hatchback on the shoulder with its bonnet up and hazards blinking, a red
  warning triangle, cones, a kilometre post, a distance sign, tall road lamps, and passing traffic light streaks.
  Clips: 'illuminate', 'hazard' (the hazard lamps blink), 'traffic' (cars pass in the lanes), 'bonnet' (the bonnet
  lifts).
All names fictional.  run: python3 a_set_gradgym_shoulder.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def court_fn(im, d):
    W, H_ = im.size; rr = random.Random(214); d.rectangle([0, 0, W, H_], fill=(206, 160, 100))
    for k in range(0, W, 24): d.line([(k, 0), (k, H_)], fill=(186, 140, 84), width=2)
    for k in range(400):
        x = rr.randint(0, W); y = rr.randint(0, H_); d.line([(x, y), (x, y + rr.randint(20, 80))], fill=(196, 150, 92), width=1)
    d.rectangle([60, 60, W - 60, H_ - 60], outline=(240, 240, 240), width=8)
    d.line([(W / 2, 60), (W / 2, H_ - 60)], fill=(240, 240, 240), width=8)
    d.ellipse([W / 2 - 110, H_ / 2 - 110, W / 2 + 110, H_ / 2 + 110], outline=(240, 240, 240), width=8)
    for x in (60, W - 60): d.arc([x - 330, H_ / 2 - 330, x + 330, H_ / 2 + 330], -90 if x == 60 else 90, 90 if x == 60 else 270, fill=(240, 240, 240), width=8)

def graduation_gym(rt):
    X0, X1, Y0, Y1, H = -12, 12, -8, 8, 9.0
    rr = random.Random(2141)
    ob = box('floor', (24, 16, .04), (0, 0, -.02), mat('GG_Court', 0xffffff, 0, .35, tex=_tex('gg_court.jpg', (1536, 1024), court_fn), coat=.6), rt)
    uv_box(ob, 1.0)
    me = ob.data
    if me.uv_layers:
        for i, l in enumerate(me.loops):
            v = me.vertices[l.vertex_index].co
            me.uv_layers[0].data[i].uv = ((v.x + 12) / 24, (v.y + 8) / 16)
    box('ceiling', (24, 16, .04), (0, 0, H + .02), mat('GG_Ceil', 0xd8d8d4, 0, .9), rt)
    for k in range(7): box(f'truss{k}', (24, .2, .6), (0, -7 + k * 2.4, H - .4), mat('GG_Truss', 0x8a9098, .6, .4), rt)
    wm = mat('GG_Wall', 0xe8e0d0, 0, .8)
    wall('w_n', (X0, Y1), (X1, Y1), rt, [], z1=H, m=mat('GG_Wall', 0xe8e0d0, 0, .8), t=.25)
    for nm, a, b in (('w_l', (X0, Y0), (X0, Y1)), ('w_r', (X1, Y0), (X1, Y1)), ('w_s', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [(2 + k * 4, 4 + k * 4, 5.5, 8.0) for k in range(4 if nm == 'w_s' else 3)], z1=H, m=wm, t=.25)
    for nm, (x, y, rz, n) in (('wl', (X0 + .05, Y0, PI / 2, 3)), ('wr', (X1 - .05, Y0, PI / 2, 3)), ('ws', (X0, Y0 + .05, 0, 4))):
        for k in range(n):
            s = 3 + k * 4
            p = (x, Y0 + s, 6.75) if nm != 'ws' else (X0 + s, y, 6.75)
            box(f'{nm}_glass{k}', (2.0 if nm == 'ws' else .04, .04 if nm == 'ws' else 2.0, 2.5), p, mat('GG_Glass', 0xd8e8f0, 0, .05, emit=0xe8f0ff, emit_s=1.6), rt)
    box('wainscot', (24, .1, 1.2), (0, Y0 + .14, .6), mat('GG_Pad', 0x2a4a8a, 0, .7), rt)
    for sx in (-1, 1): box(f'wains_{sx}', (.1, 16, 1.2), (sx * (X1 - .14), 0, .6), mat('GG_Pad', 0x2a4a8a, 0, .7), rt)
    # stage
    stg = node('stage', rt, (0, 6.0, 0))
    uv_box(box('stg_floor', (14, 4.0, 1.1), (0, 0, .55), mat('GG_Stage', 0xffffff, 0, .4, tex='wood_oak_col.jpg', coat=.3), stg), 1.0)
    box('stg_front', (14, .05, 1.1), (0, -2.02, .55), mat('GG_StgF', 0x6a1a2a, 0, .8), stg)
    for k in range(5): box(f'stg_step{k}', (2.0, .3, .22 * (k + 1)), (0, -2.15 - (4 - k) * .3, .11 * (k + 1)), mat('GG_Step', 0x6a1a2a, 0, .8), stg)
    box('stg_back', (14, .2, 7.5), (0, 1.62, 3.75), mat('GG_Curtain', 0x6a1a2a, 0, .85), stg)
    for k in range(20): box(f'pleat{k}', (.25, .06, 7.4), (-6.7 + k * .7, 1.49, 3.75), mat('GG_Curtain2', 0x5a1422, 0, .85), stg)
    ban = node('banner', stg, (0, 1.42, 6.2))
    sign('ban_p', ['제38회 KURO고등학교 졸업식', '졸업을 축하합니다'], 9.0, 1.4, (0, -.05, 0), (250, 248, 240), (150, 20, 40), ban, fs=80, emit=.6, res=(1800, 280))
    lec = node('lectern', stg, (1.8, -.8, 1.1))
    box('lec_body', (.8, .55, 1.15), (0, 0, .57), M_walnut(), lec)
    box('lec_top', (.85, .6, .05), (0, -.03, 1.17), M_walnut(), lec, rot=(.25, 0, 0))
    sign('lec_emb', ['KURO'], .5, .2, (0, -.29, .8), (130, 90, 40), (250, 230, 160), lec, fs=100, emit=.3, res=(300, 120))
    stick('lec_mic', (0, -.1, 1.2), (0, -.3, 1.45), .008, M_blackmatte(), lec, 4)
    for sx in (-1, 1):
        fl = node(f'flowers{sx}', stg, (sx * 5.5, -1.0, 1.1))
        stick(f'fl{sx}_stand', (0, 0, 0), (0, 0, 1.2), .03, mat('GG_Gold', 0xc8a040, .8, .3), fl, 8)
        for j in range(28):
            a = j * 2.4; r = .1 + j * .012
            sphere(f'fl{sx}_{j}', .07, (r * math.cos(a), r * math.sin(a) * .4, 1.3 + j * .02), mat(f'GG_Flower{j % 3}', (0xf4f0e8, 0xe85a7a, 0xf0c040)[j % 3], 0, .6), fl, 8, 6)
        box(f'fl{sx}_ribbon', (.12, .01, .9), (.15, -.25, .8), mat('GG_Ribbon', 0xf4f0e8, 0, .6), fl)
    flagg = node('flag', stg, (-3.5, 1.2, 1.1))
    stick('flag_pole', (0, 0, 0), (0, 0, 3.0), .025, mat('GG_Gold', 0xc8a040, .8, .3), flagg, 8)
    flp = node('flag_cloth', flagg, (0, 0, 2.9))
    sign('flag_p', ['KURO'], 1.2, .8, (.62, 0, -.4), (30, 60, 140), (250, 250, 250), flp, fs=120, emit=.3, res=(300, 200))
    # chairs
    rows = []
    for r in range(8):
        for c in range(14):
            x = -6.5 + c * 1.0 + (1.0 if c >= 7 else 0) - .5; y = 2.0 - r * 1.1
            ch = node(f'ch{r}_{c}', rt, (x, y, 0), (0, 0, PI))
            col = 0x2a2a30 if r < 4 else 0x8a8a90
            box(f'ch{r}_{c}_s', (.44, .42, .03), (0, 0, .45), mat(f'GG_Chair{r < 4}', col, .2, .5), ch)
            box(f'ch{r}_{c}_b', (.44, .03, .32), (0, .2, .7), mat(f'GG_Chair{r < 4}', col, .2, .5), ch)
            for sx in (-1, 1): stick(f'ch{r}_{c}_l{sx}', (sx * .2, -.2, 0), (sx * .2, .2, .86), .01, M_satin(), ch, 4)
    for sx in (-1, 1):
        hp = node(f'hoop{sx}', rt, (sx * 11.6, 0, 6.5))
        box(f'hoop{sx}_board', (.05, 1.8, 1.05), (0, 0, 0), mat('GG_Board', 0xf4f4f4, 0, .3, alpha=.8), hp)
        torus(f'hoop{sx}_rim', .23, .015, (-sx * .3, 0, -.4), mat('GG_Rim', 0xe86a20, .5, .4), hp, 20, 4)
        stick(f'hoop{sx}_arm', (0, 0, .5), (sx * .3, 0, 2.4), .05, M_satin(), hp, 8)
    box('balcony', (24, 1.5, .2), (0, -7.25, 4.0), mat('GG_Wall', 0xe8e0d0, 0, .8), rt)
    for k in range(40): stick(f'bal_r{k}', (-12 + k * .62, -6.55, 4.1), (-12 + k * .62, -6.55, 5.0), .015, M_satin(), rt, 4)
    stick('bal_top', (-12, -6.55, 5.0), (12, -6.55, 5.0), .03, M_satin(), rt, 6)
    conf = node('confetti', rt)
    for k in range(300):
        x = rr.uniform(-7, 7); y = rr.uniform(-7, 3); z = rr.uniform(3, 9)
        box(f'cf{k}', (.05, .05, .002), (x, y, z), mat(f'GG_Cf{k % 5}', (0xe83a5a, 0xf0c020, 0x3a8ae8, 0x4ac86a, 0xf4f4f4)[k % 5], 0, .5), conf, rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))
    conf.scale = OFF
    lights = node('lights', rt)
    for k in range(4):
        for j in range(3): sphere(f'hl{k}{j}', .3, (-9 + k * 6, -5 + j * 5, H - .5), glow('GG_HL', 0xfff4e0, 12), lights, 10, 8, scale=(1, 1, .4))
    spot = node('spot', rt, (0, -7.0, 5.2))
    cyl('spot_body', .2, .5, (0, 0, 0), M_blackmatte(), spot, 16, rot=(-1.3, 0, 0))
    cyl('spot_lens', .17, .01, (0, .49, .13), glow('GG_Spot', 0xfff0d0, 40), spot, 16, rot=(-1.3, 0, 0))
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(conf, 'confetti', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(conf, 'confetti', 'location', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (D_, (0, 0, -3.2))], linear=True)
    clip(conf, 'confetti', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, .2))], linear=True)
    clip(ban, 'flags', 'rotation_euler', [(i / 10, (.03 * math.sin(i / 10 * 1.6), 0, 0)) for i in range(61)])
    clip(flp, 'flags', 'rotation_euler', [(i / 10, (0, 0, .2 * math.sin(i / 10 * 2.1))) for i in range(61)])
    clip(spot, 'spot', 'rotation_euler', [(i / 10, (0, 0, .25 * math.sin(i / 10 * .9))) for i in range(61)])
    return rt

def soundwall_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(110, 130, 120))
    for x in range(0, W, 64): d.rectangle([x, 0, x + 6, H_], fill=(80, 96, 88))
    for y in range(0, H_, 128): d.rectangle([0, y, W, y + 6], fill=(80, 96, 88))

def car_model(name, parent, loc, rz, col, bonnet=False):
    g = node(name, parent, loc, (0, 0, rz))
    m = mat(f'HS_{name}', col, .5, .25, coat=1)
    rbox(f'{name}_body', (1.75, 4.0, .75), (0, 0, .6), m, g, .22)
    rbox(f'{name}_cab', (1.6, 2.1, .6), (0, .35, 1.2), mat('HS_CarGlass', 0x1a2430, .3, .05, coat=1), g, .2)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_wh{sx}{sy}', .32, .22, (sx * .8, sy * 1.3, .32), M_blackmatte(), g, 18, rot=(0, PI / 2, 0))
    hl = []
    for sx in (-1, 1):
        box(f'{name}_hl{sx}', (.35, .04, .1), (sx * .58, -2.0, .72), glow('HS_HL', 0xf4f8ff, 8), g)
        t = node(f'{name}_tl{sx}', g, (sx * .62, 2.0, .78)); box(f'{name}_tlb{sx}', (.4, .04, .1), (0, 0, 0), glow('HS_TL', 0xff2010, 6), t); hl.append(t)
    bn = None
    if bonnet:
        bn = node(f'{name}_bonnet', g, (0, -.9, .98))
        box(f'{name}_bn', (1.6, 1.1, .04), (0, -.55, 0), m, bn)
    return g, hl, bn

def highway_shoulder(rt):
    rr = random.Random(2142)
    asph = mat('HS_Asph', 0x1e2024, 0, .6)
    uv_box(box('road', (60, 12, .04), (0, 0, -.02), asph, rt), 4.0)
    for ln in (-1.75, 1.75):
        for k in range(16): box(f'dash{ln}_{k}', (3.0, .15, .005), (-28 + k * 4, ln, .003), mat('HS_Lane', 0xe8e8e8, 0, .4, emit=0xffffff, emit_s=.15), rt)
    for y in (-5.25, 5.25): box(f'edge{y}', (60, .2, .005), (0, y, .003), mat('HS_Edge', 0xf0c020 if y > 0 else 0xe8e8e8, 0, .4, emit=0xffffff, emit_s=.15), rt)
    box('shoulder', (60, 3.0, .04), (0, -7.0, -.01), mat('HS_Shoulder', 0x2a2c30, 0, .7), rt)
    for k in range(40):
        x = -29 + k * 1.5
        box(f'gr_post{k}', (.12, .12, .8), (x, -8.6, .4), mat('HS_Steel', 0x9aa0a8, .7, .35), rt)
    for z in (.55, .7): box(f'gr_beam{z}', (60, .06, .12), (0, -8.52, z), mat('HS_Steel', 0x9aa0a8, .7, .35), rt)
    for k in range(20): box(f'refl{k}', (.06, .02, .08), (-28.5 + k * 3, -8.48, .75), glow('HS_Refl', 0xffa020, 3), rt)
    uv_box(box('soundwall', (60, .3, 4.5), (0, -10.0, 2.25), mat('HS_SWall', 0xffffff, .2, .6, tex=_tex('hs_swall.jpg', (512, 512), soundwall_fn)), rt), 2.0)
    box('median', (60, .6, .8), (0, 6.2, .4), mat('HS_Median', 0x8a8a86, 0, .6), rt)
    car, tls, bon = car_model('brokecar', rt, (-1.5, -6.9, 0), PI / 2 + .05, 0xd8d8d4, bonnet=True)
    tri = node('triangle', rt, (-8.5, -6.4, 0))
    for k in range(3):
        a0 = k * 2 * PI / 3 + PI / 2; a1 = (k + 1) * 2 * PI / 3 + PI / 2
        stick(f'tri{k}', (.3 * math.cos(a0), 0, .3 + .3 * math.sin(a0)), (.3 * math.cos(a1), 0, .3 + .3 * math.sin(a1)), .03, glow('HS_Tri', 0xff2a1a, 4), tri, 4)
    for k in range(3): lathe(f'cone{k}', [(.0, 0), (.18, 0), (.18, .03), (.04, .7), (.0, .72)], (-5.5 + k * 1.2, -5.8, 0), mat('HS_Cone', 0xf05a10, 0, .5), rt, 14)
    box('kmpost', (.12, .12, 1.2), (6, -8.2, .6), mat('HS_Post', 0xf4f4f0, 0, .5), rt)
    sign('kmpost_s', ['132.4'], .3, .2, (6, -8.27, 1.0), (40, 120, 60), (250, 250, 250), rt, fs=80, emit=.8, res=(200, 120))
    gan = node('dsign', rt, (14, 0, 0))
    for y in (-8.8, 6.6): stick(f'ds_post{y}', (0, y, 0), (0, y, 6.4), .15, mat('HS_Steel', 0x9aa0a8, .7, .35), gan, 10)
    box('ds_beam', (.3, 15.6, .4), (0, -1.1, 6.4), mat('HS_Steel', 0x9aa0a8, .7, .35), gan)
    sign('ds_board', ['KURO JC  2 km', '쿠로 분기점'], 6.0, 1.6, (-.2, -3.0, 5.3), (20, 100, 60), (250, 250, 250), gan, rot=(0, 0, -PI / 2), fs=90, emit=1.2, res=(1200, 320))
    lights = node('lights', rt)
    for k in range(5):
        x = -24 + k * 12
        stick(f'lp{k}', (x, -9.2, 0), (x, -9.2, 10), .12, mat('HS_Steel', 0x9aa0a8, .7, .35), rt, 10)
        stick(f'lp{k}_arm', (x, -9.2, 10), (x, -6.0, 10.4), .08, mat('HS_Steel', 0x9aa0a8, .7, .35), rt, 8)
        box(f'lp{k}_h', (.5, .9, .2), (x, -5.8, 10.35), mat('HS_Steel', 0x9aa0a8, .7, .35), rt)
        box(f'lp{k}_l', (.4, .8, .04), (x, -5.8, 10.24), glow('HS_LampG', 0xffb860, 26), lights)
    lights.scale = OFF
    traffic = []
    for k, (ln, d, col) in enumerate(((-3.5, 1, 0x2a2a30), (0, 1, 0x8a1a1a), (3.5, -1, 0xd8d8d8), (0, 1, 0x1a3a6a))):
        x0 = -30 if d > 0 else 30
        g, _, _ = car_model(f'tcar{k}', rt, (x0, ln, 0), (PI / 2 if d > 0 else -PI / 2), col)
        traffic.append((g, x0, d, k * 1.5))
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for t in tls: clip(t, 'hazard', 'scale', [(i / 4, (1, 1, 1) if i % 2 == 0 else OFF) for i in range(25)])
    for g, x0, d, t0 in traffic:
        y = g.location.y
        clip(g, 'traffic', 'location', [(0, (x0, y, 0)), (t0, (x0, y, 0)), (t0 + 2.2, (-x0, y, 0)), (D_, (-x0, y, 0))])
    clip(bon, 'bonnet', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (2.0, (-1.1, 0, 0)), (D_, (-1.1, 0, 0))])
    return rt

for f in (graduation_gym, highway_shoulder): f.keep_origin = True
ASSETS = {'ka_set_graduation_gym': graduation_gym, 'ka_set_highway_shoulder': highway_shoulder}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
