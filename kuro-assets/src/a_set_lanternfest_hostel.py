"""Sets: a temple approach street during the lotus lantern festival at night, and a backpacker hostel bunk room.
ka_set_lantern_street: KURO사 연등길 (30 x 12 m): a stone-paved approach lane lined with a temple wall and a one-pillar
  gate, hundreds of lotus lanterns hung on lines overhead in many colours with name tags, a big dragon lantern, a
  wish-tag board, stalls, stone lanterns and a mountain behind.  Clips: 'illuminate', 'sway' (the lantern lines
  sway), 'dragon' (the dragon lantern bobs and its head turns), 'flicker' (the lantern glow flickers).
ka_set_hostel_room: KURO 게스트하우스 도미토리 (6 x 4.5 m): three bunk beds with curtains and reading lamps, lockers,
  a world map wall, backpacks and a suitcase, a window with city lights, a small desk with a kettle and a ceiling
  fan.  Clips: 'illuminate', 'fan' (the ceiling fan spins), 'curtains' (a bunk curtain slides), 'lamps' (the
  reading lamps switch on one by one).
All names fictional.  run: python3 a_set_lanternfest_hostel.py [name ...]"""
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

def paving_fn(im, d):
    W, H_ = im.size; rr = random.Random(225); d.rectangle([0, 0, W, H_], fill=(90, 88, 84))
    for r in range(8):
        for c in range(8):
            v = rr.randint(120, 150); d.rectangle([c * 64 + 3, r * 64 + 3, c * 64 + 61, r * 64 + 61], fill=(v, v - 4, v - 10))

def lotus(name, parent, loc, col, s=.22):
    g = node(name, parent, loc)
    m = glow(f'LNF_Lotus{col:06x}', col, 4)
    for k in range(8):
        a = k * 2 * PI / 8
        sphere(f'{name}_p{k}', s * .45, (s * .45 * math.cos(a), s * .45 * math.sin(a), 0), m, g, 6, 4, scale=(.6, .6, 1.3))
    sphere(f'{name}_core', s * .5, (0, 0, 0), m, g, 8, 6)
    box(f'{name}_tag', (.04, .005, .18), (0, 0, -s * .9), mat('LNF_Tag', 0xf4f0e0, 0, .7), g)
    return g

def lantern_street(rt):
    rr = random.Random(2251)
    uv_box(box('lane', (30, 6, .1), (0, 0, -.05), mat('LNF_Pave', 0xffffff, 0, .55, tex=_tex('lnf_pave.jpg', (512, 512), paving_fn), coat=.2), rt), 1.0)
    box('ground', (60, 40, .04), (0, 0, -.12), mat('LNF_Ground', 0x3a3428, 0, .9), rt)
    for sy in (-1, 1):
        for k in range(15):
            uv_box(box(f'wall{sy}_{k}', (2.0, .5, 1.8), (-14 + k * 2.0, sy * 3.6, .9), mat('LNF_Stone', 0xffffff, 0, .9, tex='concrete_col.jpg'), rt), 1.0)
            box(f'wall{sy}_{k}_roof', (2.1, .9, .15), (-14 + k * 2.0, sy * 3.6, 1.9), mat('LNF_Tile', 0x2a2e34, .2, .6), rt, rot=(sy * .25, 0, 0))
    gate = node('gate', rt, (12, 0, 0))
    for sy in (-1, 1): stick(f'gt_pillar{sy}', (0, sy * 2.2, 0), (0, sy * 2.2, 4.0), .22, mat('LNF_Red', 0x8a1a1a, 0, .5), gate, 12)
    box('gt_beam', (.5, 5.6, .5), (0, 0, 4.0), mat('LNF_Dan', 0x2a6a5a, 0, .5), gate)
    for sx in (-1, 1): box(f'gt_roof{sx}', (1.6, 6.6, .2), (sx * .6, 0, 4.5), mat('LNF_Tile', 0x2a2e34, .2, .6), gate, rot=(0, sx * .5, 0))
    sign('gt_plate', ['KURO寺'], .1 if False else 1.4, .5, (-.27, 0, 3.6), (40, 30, 20), (230, 200, 120), gate, rot=(0, 0, -PI / 2), fs=120, emit=.8, res=(400, 140))
    plane_uv('mountain', 120, 30, (60, 0, 0), mat('LNF_Mtn', 0x0e1418, 0, .9, emit=0x141a24, emit_s=.5), rt, rot=(0, 0, -PI / 2))
    cols = (0xff4a6a, 0xff9a30, 0xf0e040, 0x6ae070, 0x4ab0ff, 0xc07aff, 0xffc0d0, 0xf8f8f0)
    lines = []
    for L in range(7):
        y = -2.4 + L * .8
        ln = node(f'line{L}', rt, (0, y, 3.6))
        stick(f'ln{L}_wire', (-14, 0, 0), (14, 0, 0), .005, M_blackmatte(), ln, 3)
        for k in range(36):
            x = -13.6 + k * .78; z = -.45 - .25 * math.sin(PI * (k / 35)) * 0 - rr.uniform(0, .12)
            stick(f'ln{L}_s{k}', (x, 0, 0), (x, 0, z + .2), .002, M_blackmatte(), ln, 3)
            lotus(f'lt{L}_{k}', ln, (x, 0, z), cols[(L * 3 + k) % 8])
        lines.append(ln)
    dr = node('dragon', rt, (-3, 0, 2.2))
    segs = []
    for k in range(10):
        sg = node(f'dr_seg{k}', dr, (k * .6 - 2.7, 0, .25 * math.sin(k * .8)))
        sphere(f'dr_b{k}', .32 - k * .015, (0, 0, 0), glow('LNF_Dragon', 0x6ae0a0, 3), sg, 10, 8, scale=(1.3, 1, 1))
        for j in range(2): lathe(f'dr_sp{k}{j}', [(.0, 0), (.06, 0), (.0, .2)], (0, 0, .28), glow('LNF_DrSpine', 0xf0d040, 4), sg, 6)
        segs.append(sg)
    head = segs[0]
    sphere('dr_head', .45, (-.45, 0, .1), glow('LNF_DrHead', 0x6ae0a0, 3.5), head, 12, 10, scale=(1.4, 1, .9))
    for sy in (-1, 1):
        sphere(f'dr_eye{sy}', .07, (-.75, sy * .2, .3), glow('LNF_DrEye', 0xff3030, 10), head, 8, 6)
        lathe(f'dr_horn{sy}', [(.0, 0), (.05, 0), (.0, .35)], (-.35, sy * .18, .45), glow('LNF_DrSpine', 0xf0d040, 4), head, 6)
    for k in range(10): stick(f'dr_pole{k}', (k * .6 - 2.7 - 3, 0, 0), (k * .6 - 2.7 - 3, 0, 2.0 + .25 * math.sin(k * .8)), .02, M_walnut(), rt, 4)
    wb = node('wishboard', rt, (6, -2.6, 0))
    for sx in (-1, 1): stick(f'wb_post{sx}', (sx * 1.2, 0, 0), (sx * 1.2, 0, 2.0), .05, M_walnut(), wb, 6)
    for r in range(4):
        stick(f'wb_line{r}', (-1.2, 0, .8 + r * .3), (1.2, 0, .8 + r * .3), .005, mat('LNF_Rope', 0xc8a060, 0, .7), wb, 3)
        for k in range(14): box(f'wb_tag{r}{k}', (.06, .005, .16), (-1.1 + k * .17, 0, .7 + r * .3), mat(f'LNF_WTag{(r + k) % 4}', (0xff9ab0, 0xf0e080, 0xa0e0ff, 0xf8f8f0)[(r + k) % 4], 0, .7), wb, rot=(0, rr.uniform(-.2, .2), 0))
    for k in range(3):
        st = node(f'stall{k}', rt, (-10 + k * 4, 2.6, 0))
        box(f'st{k}_table', (1.6, .7, .8), (0, 0, .4), mat('LNF_Cloth', 0x8a1a2a, 0, .7), st)
        for j in range(4): lotus(f'st{k}_l{j}', st, (-.6 + j * .4, 0, .95), cols[(k + j) % 8], s=.15)
    for k in range(6):
        sl = node(f'stonelamp{k}', rt, (-12 + k * 4.4, (-1) ** k * 2.8, 0))
        box(f'sl{k}_b', (.4, .4, .3), (0, 0, .15), mat('LNF_Stone2', 0x8a8680, 0, .8), sl)
        stick(f'sl{k}_p', (0, 0, .3), (0, 0, .9), .08, mat('LNF_Stone2', 0x8a8680, 0, .8), sl, 8)
        box(f'sl{k}_box', (.4, .4, .35), (0, 0, 1.05), mat('LNF_Stone2', 0x8a8680, 0, .8), sl)
        sphere(f'sl{k}_g', .1, (0, 0, 1.05), glow('LNF_SLamp', 0xffb060, 20), sl, 8, 6)
    lights = node('lights', rt)
    for k in range(8): sphere(f'amb{k}', .15, (-13 + k * 3.7, 0, 5.5), glow('LNF_Amb', 0xffd8b0, 6), lights, 8, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, ln in enumerate(lines): clip(ln, 'sway', 'rotation_euler', [(t / 10, (.05 * math.sin(t / 10 * 1.3 + i), 0, 0)) for t in range(61)])
    for i, sg in enumerate(segs):
        x, y, z = sg.location
        clip(sg, 'dragon', 'location', [(t / 10, (x, .3 * math.sin(t / 10 * 1.5 - i * .5), z + .2 * math.sin(t / 10 * 2 - i * .6))) for t in range(61)])
    clip(head, 'dragon', 'rotation_euler', [(t / 10, (0, 0, .35 * math.sin(t / 10 * 1.2))) for t in range(61)])
    for i, ln in enumerate(lines): clip(ln, 'flicker', 'scale', [(t / 10, (1, 1, 1 + .004 * math.sin(t * 3 + i))) for t in range(61)])
    return rt

def worldmap_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(230, 220, 196))
    rr = random.Random(2252)
    for cx, cy, rx, ry in ((.2, .35, .1, .15), (.25, .7, .06, .14), (.48, .3, .08, .1), (.52, .62, .08, .16), (.7, .35, .16, .14), (.82, .72, .07, .06)):
        pts = []
        for k in range(24):
            a = k * 2 * PI / 24; r = rr.uniform(.75, 1.15)
            pts.append(((cx + rx * r * math.cos(a)) * W, (cy + ry * r * math.sin(a)) * H_))
        d.polygon(pts, fill=(160, 180, 130), outline=(110, 120, 90))
    for k in range(30):
        x = rr.uniform(.1, .9) * W; y = rr.uniform(.2, .8) * H_
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(220, 40, 40))
    f = ImageFont.truetype(FK, 40); d.text((20, 16), 'KURO HOSTEL · 여행자 지도', fill=(80, 60, 40), font=f)

def hostel_room(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.25, 2.25, 2.8
    rr = random.Random(2253)
    uv_box(box('floor', (6, 4.5, .04), (0, 0, -.02), mat('HSL_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', coat=.2), rt), 1.0)
    box('ceiling', (6, 4.5, .04), (0, 0, H + .02), mat('HSL_Ceil', 0xf0ece4, 0, .9), rt)
    wm = mat('HSL_Wall', 0xe8dcc4, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), [(1.2, 3.2, .9, 2.2)]), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(4.4, 5.4, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('city', (.03, 2.0, 1.3), (X1 + .5, -.05, 1.55), mat('HSL_City', 0x1a2240, 0, .5, emit=0x4a5a8a, emit_s=1.2), rt)
    box('win_frame', (.06, 2.05, .06), (X1, -.05, 2.2), M_satin(), rt)
    plane_uv('worldmap', 2.6, 1.4, (X0 + .07, 0, 1.6), mat('HSL_Map', 0xffffff, 0, .7, tex=_tex('hsl_map.jpg', (1040, 560), worldmap_fn)), rt, rot=(0, 0, PI / 2))
    curtains = []; lamps = []
    for k in range(3):
        bb = node(f'bunk{k}', rt, (-1.9 + k * 1.75, Y1 - .55, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): box(f'bk{k}_post{sx}{sy}', (.06, .06, 2.1), (sx * .48, sy * 1.0, 1.05), M_walnut(), bb)
        for z in (.35, 1.5):
            box(f'bk{k}_frame{z}', (1.0, 2.05, .12), (0, 0, z), M_walnut(), bb)
            rbox(f'bk{k}_mat{z}', (.9, 1.95, .14), (0, 0, z + .13), mat('HSL_Mattress', 0xf4f4f0, 0, .9), bb, .04)
            rbox(f'bk{k}_pillow{z}', (.6, .3, .1), (0, .75, z + .25), mat('HSL_Pillow', 0xe8e8f4, 0, .9), bb, .04)
            box(f'bk{k}_blanket{z}', (.92, 1.1, .05), (0, -.4, z + .22), mat(f'HSL_Blanket{k}', (0x3a6a9a, 0x8a3a4a, 0x4a7a4a)[k], 0, .9), bb)
            stick(f'bk{k}_rod{z}', (-.5, -1.02, z + .9 if z > 1 else z + 1.0), (.5, -1.02, z + .9 if z > 1 else z + 1.0), .01, M_satin(), bb, 4)
            cg = node(f'bk{k}_cur{z}', bb, (-.45, -1.03, z + .5 if z > 1 else z + .55))
            for j in range(5): box(f'bk{k}_c{z}_{j}', (.2, .02, .75 if z > 1 else .9), (j * .18, .015 * (j % 2), 0), mat('HSL_Curtain', 0x2a3a5a, 0, .85), cg, rot=(0, 0, .3 * (1 if j % 2 else -1)))
            curtains.append(cg)
            lg = node(f'bk{k}_lamp{z}', bb, (.35, .95, z + .55)); sphere(f'bk{k}_lb{z}', .04, (0, 0, 0), glow('HSL_RLamp', 0xffd8a0, 20), lg, 8, 6); lg.scale = OFF; lamps.append(lg)
        for j in range(5): stick(f'bk{k}_ladder{j}', (.5, -.6, .3 + j * .3), (.5, -.3, .3 + j * .3), .015, M_walnut(), bb, 4)
        stick(f'bk{k}_lrail', (.5, -.6, 0), (.5, -.6, 1.6), .02, M_walnut(), bb, 4)
    lk = node('lockers', rt, (X0 + .35, -1.4, 0))
    for k in range(6):
        box(f'lk{k}', (.5, .45, .9), (0, -.5 + (k % 3) * .46, .45 + (k // 3) * .92), mat('HSL_Locker', 0x6a8aa8, .4, .4), lk)
        box(f'lk{k}_h', (.02, .08, .02), (.26, -.5 + (k % 3) * .46, .6 + (k // 3) * .92), M_chrome(), lk)
        sign(f'lk{k}_n', [str(k + 1)], .1, .1, (.26, -.5 + (k % 3) * .46, .75 + (k // 3) * .92), (250, 250, 250), (20, 20, 20), lk, rot=(0, 0, PI / 2), fs=90, emit=.2, res=(80, 80))
    for k in range(3):
        bp = node(f'pack{k}', rt, (-1.5 + k * 1.6, -.4 - (k % 2) * .3, 0), (0, 0, rr.uniform(-.5, .5)))
        rbox(f'bp{k}_b', (.35, .25, .6), (0, 0, .3), mat(f'HSL_Pack{k}', (0xd85a2a, 0x2a8a6a, 0x3a3a3a)[k], 0, .7), bp, .08)
        rbox(f'bp{k}_pocket', (.28, .06, .25), (0, -.14, .25), mat(f'HSL_Pack{k}', (0xd85a2a, 0x2a8a6a, 0x3a3a3a)[k], 0, .7), bp, .04)
        cyl(f'bp{k}_roll', .07, .35, (-.17, 0, .64), mat('HSL_Roll', 0x5a6a3a, 0, .8), bp, 10, rot=(0, PI / 2, 0))
    sc = node('suitcase', rt, (1.8, -1.6, 0), (0, 0, .4))
    rbox('sc_b', (.45, .25, .65), (0, 0, .36), mat('HSL_Case', 0xd8d0c0, .2, .3, coat=.6), sc, .05)
    for sx in (-1, 1): cyl(f'sc_wh{sx}', .03, .02, (sx * .18, .1, .03), M_blackmatte(), sc, 8, rot=(0, PI / 2, 0))
    stick('sc_handle', (0, .1, .7), (0, .1, .95), .01, M_satin(), sc, 4)
    dk = node('desk', rt, (X1 - .4, 1.4, 0))
    box('dk_top', (.6, 1.0, .04), (0, 0, .74), M_walnut(), dk)
    for sy in (-1, 1): box(f'dk_leg{sy}', (.5, .04, .72), (0, sy * .45, .36), M_walnut(), dk)
    lathe('kettle', [(.0, 0), (.08, 0), (.09, .15), (.04, .22)], (0, -.2, .76), mat('HSL_Kettle', 0xf4f4f0, .2, .3), dk, 14)
    for k in range(2): lathe(f'mug{k}', [(.0, 0), (.04, 0), (.04, .09)], (0, .1 + k * .12, .76), mat(f'HSL_Mug{k}', (0xd84a3a, 0x3a6ad8)[k], 0, .3), dk, 12, close_top=False)
    fan = node('fan', rt, (0, 0, H - .25))
    stick('fan_rod', (0, 0, .25), (0, 0, 0), .02, M_satin(), fan, 6)
    cyl('fan_hub', .1, .1, (0, 0, -.08), M_walnut(), fan, 14)
    blades = node('blades', fan, (0, 0, -.05))
    for k in range(4): box(f'fan_bl{k}', (.55, .12, .01), (.33 * math.cos(k * PI / 2), .33 * math.sin(k * PI / 2), 0), M_walnut(), blades, rot=(0, .1, k * PI / 2))
    lights = node('lights', rt)
    sphere('ceil_bulb', .1, (0, 0, H - .42), glow('HSL_Bulb2', 0xffe8c8, 30), lights, 8, 6)
    box('wall_lamp', (.3, .1, .15), (0, -2.1, 2.2), glow('HSL_WLamp', 0xffd8a8, 20), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(blades, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 30))], linear=True)
    cg = curtains[2]; x, y, z = cg.location
    clip(cg, 'curtains', 'scale', [(0, (1, 1, 1)), (.6, (1, 1, 1)), (2.0, (.25, 1, 1)), (D_, (.25, 1, 1))])
    for i, lg in enumerate(lamps): clip(lg, 'lamps', 'scale', [(0, OFF), (.2 + i * .12, OFF), (.25 + i * .12, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (lantern_street, hostel_room): f.keep_origin = True
ASSETS = {'ka_set_lantern_street': lantern_street, 'ka_set_hostel_room': hostel_room}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
