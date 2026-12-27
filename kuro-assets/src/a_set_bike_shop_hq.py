"""Set (hero quality): KURO 자전거, a neighbourhood bicycle shop with a repair corner (9 x 6 m, 3 m ceiling).
Rebuilt for close-ups: every bike is a real-geometry model (bike_hq), the workshop wall has a pegboard of real tool
shapes, a butcher-block bench with a vise and truing stand, a tripod repair stand holding a road bike, a floor pump,
a tyre rack, a slatwall of helmets, tube boxes and lights, a counter with a till, a T-bar ceiling with LED panels,
sprinklers and a cassette AC unit, conduit, sockets, a fuse box, posters, a clock, a glazed shop front with a door
and a rolled-up shutter, and the pavement and street outside.  Materials are tileable PBR sets (albedo/roughness/
normal).  LIGHTS lists the real light sources for hero_render.py.
Clips: 'illuminate', 'wheel' (the wheel in the stand spins), 'shutter' (the shutter box rolls), 'neon' (the window
sign blinks), 'fan' (the desk fan turns).  run: python3 a_set_bike_shop_hq.py"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_platform_board import sign as _sign, glow, FK
from PIL import Image, ImageDraw, ImageFont
import pbrgen, bike_hq, tools_hq
from bike_hq import T, M_chrome, M_black_alu, M_alu, M_steel, M_plastic, M_rubber_s

PI = math.pi
OFF = (.001, .001, .001)
X0, X1, Y0, Y1, H = -4.5, 4.5, -3.0, 3.0, 3.0

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

# real light sources for the renderer: (kind, location, rotation, size, watts, colour)
LIGHTS = []
def light(kind, loc, rot, size, watts, col=(1, .96, .9)):
    LIGHTS.append(dict(kind=kind, loc=tuple(loc), rot=tuple(rot), size=size, watts=watts, col=col))

def P(name, kind, color=0xffffff, metal=0, rough=.5, nstr=1.0, seed=1, base=None, **kw):
    return pbrgen.pbr_mat(name, 'bks2', kind, color, metal, rough, nstr=nstr, seed=seed, base=base, **kw)

def poster_fn(kind):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(hash(kind) & 0xffff)
        if kind == 'race':
            for y in range(H_):
                t = y / H_; d.line([(0, y), (W, y)], fill=(int(250 - 120 * t), int(120 + 40 * t), int(40 + 120 * t)))
            for k in range(6):
                x = rr.randint(0, W); d.polygon([(x, H_ * .55), (x + 120, H_ * .3), (x + 260, H_ * .55)], fill=(40, 30, 60))
            d.rectangle([0, H_ * .55, W, H_], fill=(30, 24, 40))
            d.ellipse([W * .3, H_ * .62, W * .44, H_ * .76], outline=(250, 250, 250), width=6); d.ellipse([W * .56, H_ * .62, W * .7, H_ * .76], outline=(250, 250, 250), width=6)
            d.line([(W * .37, H_ * .69), (W * .5, H_ * .62), (W * .63, H_ * .69)], fill=(250, 250, 250), width=6)
            f = ImageFont.truetype(FK, 64); d.text((40, 40), 'KURO 그란폰도', fill=(255, 255, 255), font=f)
            f2 = ImageFont.truetype(FK, 34); d.text((40, 120), '4월 둘째 주 일요일 · 120km', fill=(255, 240, 220), font=f2)
        elif kind == 'service':
            d.rectangle([0, 0, W, H_], fill=(246, 244, 236))
            d.rectangle([0, 0, W, 110], fill=(30, 70, 150))
            f = ImageFont.truetype(FK, 54); d.text((30, 26), '정비 요금표', fill=(255, 255, 255), font=f)
            f2 = ImageFont.truetype(FK, 34)
            rows = [('기본 점검', '15,000'), ('브레이크 조정', '10,000'), ('변속기 조정', '12,000'), ('튜브 교체', '8,000'), ('타이어 교체', '15,000'), ('체인 교체', '12,000'), ('휠 정렬', '20,000'), ('오버홀', '90,000')]
            for i, (a, b) in enumerate(rows):
                y = 140 + i * 58; d.text((36, y), a, fill=(30, 30, 30), font=f2); d.text((W - 190, y), b, fill=(30, 30, 30), font=f2)
                d.line([(30, y + 50), (W - 30, y + 50)], fill=(200, 198, 190), width=2)
        elif kind == 'calendar':
            d.rectangle([0, 0, W, H_], fill=(250, 250, 248)); f = ImageFont.truetype(FK, 40); d.text((30, 20), '12월', fill=(200, 40, 40), font=f)
            f2 = ImageFont.truetype(FK, 22)
            for i in range(35):
                x = 20 + (i % 7) * ((W - 40) / 7); y = 90 + (i // 7) * 60; d.rectangle([x, y, x + (W - 40) / 7 - 4, y + 56], outline=(200, 200, 200))
                if 0 < i - 1 <= 31: d.text((x + 6, y + 4), str(i - 1), fill=(200, 40, 40) if i % 7 == 0 else (40, 40, 40), font=f2)
        elif kind == 'decal':
            d.rectangle([0, 0, W, H_], fill=(0, 0, 0, 0))
            f = ImageFont.truetype(FK, 120); d.text((20, 10), 'KURO 자전거', fill=(250, 250, 250, 255), font=f)
            f2 = ImageFont.truetype(FK, 46); d.text((26, 160), '판매 · 수리 · 대여   10:00 – 20:00', fill=(250, 250, 250, 255), font=f2)
    return fn

def screen_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(236, 240, 246)); d.rectangle([0, 0, W, 40], fill=(30, 70, 150))
    f = ImageFont.truetype(FK, 22); d.text((12, 8), 'KURO 자전거 · 판매', fill=(255, 255, 255), font=f)
    items = [('튜브 700x25', '6,000'), ('타이어 레버', '3,000'), ('체인 오일', '9,000')]
    for i, (a, b) in enumerate(items): d.text((16, 60 + i * 34), a, fill=(30, 30, 30), font=f); d.text((W - 110, 60 + i * 34), b, fill=(30, 30, 30), font=f)
    d.rectangle([12, H_ - 60, W - 12, H_ - 14], fill=(40, 160, 90)); d.text((W / 2 - 40, H_ - 52), '결제', fill=(255, 255, 255), font=f)

def clock_fn(im, d):
    W, H_ = im.size; d.ellipse([4, 4, W - 4, H_ - 4], fill=(250, 250, 248), outline=(30, 30, 30), width=10)
    cx, cy = W / 2, H_ / 2
    for k in range(12):
        a = k * PI / 6; d.line([(cx + .38 * W * math.sin(a), cy - .38 * H_ * math.cos(a)), (cx + .44 * W * math.sin(a), cy - .44 * H_ * math.cos(a))], fill=(30, 30, 30), width=8)
    d.line([(cx, cy), (cx + .22 * W * math.sin(4.2), cy - .22 * H_ * math.cos(4.2))], fill=(20, 20, 20), width=10)
    d.line([(cx, cy), (cx + .34 * W * math.sin(1.1), cy - .34 * H_ * math.cos(1.1))], fill=(20, 20, 20), width=6)

def counter_devices(ctr):
    """card terminal on its swivel stand and a thermal receipt printer with a paper tail"""
    from a_set_platform_board import sign as _sign
    blk = mat('BKS2_TermBody', 0x1a1a1c, 0, .35, coat=.25); grey = mat('BKS2_TermGrey', 0x3a3a3e, 0, .5)
    t = node('card_terminal', ctr, (.05, .08, 1.04), (0, 0, PI + .25))
    cyl('ct_stand', .055, .012, (0, 0, 0), blk, t, 32); bevel(t.children[-1], .003, 2)
    T('ct_neck', (0, 0, .012), (0, .01, .045), .012, grey, t, 12)
    tb = node('ct_tilt', t, (0, .012, .05), (-.55, 0, 0))
    body = rbox('ct_body', (.078, .165, .028), (0, 0, .014), blk, tb, .009)
    rbox('ct_screen_bez', (.064, .062, .002), (0, -.042, .0285), mat('BKS2_Bezel', 0x050505, 0, .2, coat=.8), tb, .003)
    plane_uv('ct_screen', .056, .05, (0, -.042, .0297), mat('BKS2_TermScr', 0xffffff, 0, .25, tex=_tex('bks2_term.jpg', (220, 200), term_fn), emit=0xffffff, emit_tex=True, emit_s=.7), tb, rot=(-PI / 2, 0, PI))
    for r_ in range(4):
        for c_ in range(3):
            k = r_ * 3 + c_
            col = 0xc83228 if (r_ == 3 and c_ == 0) else (0xe0b020 if (r_ == 3 and c_ == 1) else (0x2a9a4a if (r_ == 3 and c_ == 2) else 0x2c2c30))
            rbox(f'ct_key{k}', (.017, .011, .003), (.021 - .021 * c_, .006 + .014 * r_, .0295), mat(f'BKS2_Key{col:06x}', col, 0, .45), tb, .0015)
    rbox('ct_slot', (.06, .006, .004), (0, .083, .0175), mat('BKS2_Hole', 0x050505, 0, .8), tb, .001)
    # receipt printer: rounded body, clamshell lid seam, paper exit, feed button with LED, paper tail curling out
    pr = node('receipt_printer', ctr, (.27, .1, 1.04), (0, 0, PI - .1))
    wht = mat('BKS2_Printer', 0xe8e6e0, 0, .45); dk = mat('BKS2_PrinterDk', 0x2a2a2c, 0, .5)
    rbox('rp_body', (.145, .19, .11), (0, 0, .055), wht, pr, .016)
    rbox('rp_lid', (.137, .11, .012), (0, .035, .108), wht, pr, .008)
    rbox('rp_seam', (.139, .002, .006), (0, -.021, .104), dk, pr, .001)
    rbox('rp_mouth', (.1, .008, .004), (0, -.025, .113), dk, pr, .001)
    rbox('rp_front', (.12, .004, .05), (0, -.095, .045), dk, pr, .004)
    cyl('rp_btn', .007, .004, (.045, -.098, .085), wht, pr, 16, rot=(PI / 2, 0, 0))
    sphere('rp_led', .002, (.03, -.097, .085), mat('BKS2_LedG', 0x30ff60, 0, .3, emit=0x30ff60, emit_s=4), pr, 8, 6)
    pts = [(0, -.024 - .02 * math.sin(a) * .6, .113 + .05 * math.sin(a * .9) - .02 * a) for a in np.linspace(0, 2.2, 14)]
    bm = bmesh.new(); rows = []
    for p in pts:
        rows.append((bm.verts.new((-.04, p[1], p[2])), bm.verts.new((.04, p[1], p[2]))))
    for i in range(len(rows) - 1): bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
    from kit import from_bm
    tail = from_bm('rp_paper', bm, mat('BKS2_Receipt', 0xf6f6f2, 0, .7, double=True), pr); shade(tail, True, 0)
    _sign('rp_logo', ['KURO'], .04, .01, (0, -.0975, .025), (90, 90, 90), (232, 230, 224), pr, fs=40, emit=0, res=(160, 40))

def term_fn(im, d):
    W, H = im.size; f = ImageFont.truetype(FK, 20); f2 = ImageFont.truetype(FK, 34); f3 = ImageFont.truetype(FK, 16)
    d.rectangle([0, 0, W, H], fill=(18, 40, 72)); d.rectangle([0, 0, W, 34], fill=(30, 90, 170))
    d.text((10, 6), 'KURO PAY', fill=(255, 255, 255), font=f); d.text((14, 58), '결제 금액', fill=(180, 200, 230), font=f3)
    d.text((14, 84), '15,000원', fill=(255, 255, 255), font=f2); d.text((14, 160), '카드를 대거나 꽂아 주세요', fill=(150, 190, 240), font=f3)

def bike_shop_hq(rt):
    rr = random.Random(2471)
    LIGHTS.clear()
    from kit import solidify
    # ---------------- shell
    floor_m = P('BKS2_Floor', 'epoxy_floor', 0xffffff, 0, .5, 1.0, seed=11, base=(126, 130, 134))
    uv_box(box('floor', (9, 6, .04), (0, 0, -.02), floor_m, rt), 2.0)
    wall_m = P('BKS2_Wall', 'plaster', 0xffffff, 0, .8, .6, seed=12, base=(222, 220, 214))
    for nm, sz, loc in (('w_n', (9.3, .15, H), (0, Y1 + .075, H / 2)), ('w_e', (.15, 6.3, H), (X1 + .075, 0, H / 2)), ('w_w', (.15, 6.3, H), (X0 - .075, 0, H / 2))):
        uv_box(box(nm, sz, loc, wall_m, rt), 1.6)
    # front wall pieces around the glazing
    for nm, sz, loc in (('w_s_l', (.7, .15, H), (X0 + .35, Y0 - .075, H / 2)), ('w_s_r', (.7, .15, H), (X1 - .35, Y0 - .075, H / 2)), ('w_s_t', (9.3, .15, .4), (0, Y0 - .075, H - .2))):
        uv_box(box(nm, sz, loc, wall_m, rt), 1.6)
    cove = mat('BKS2_Cove', 0x2a2a2c, 0, .6)
    for nm, sz, loc in (('cove_n', (9, .012, .1), (0, Y1 - .006, .05)), ('cove_e', (.012, 6, .1), (X1 - .006, 0, .05)), ('cove_w', (.012, 6, .1), (X0 + .006, 0, .05))):
        box(nm, sz, loc, cove, rt)
    # T-bar ceiling 600 mm grid, tiles, LED panels
    tile_m = P('BKS2_Tile', 'ceiling_tile', 0xffffff, 0, .9, .7, seed=13)
    grid_m = mat('BKS2_Grid', 0xf2f2f0, .3, .45)
    panels = {(-2.4, 1.2), (0, 1.2), (2.4, 1.2), (-2.4, -1.2), (0, -1.2), (2.4, -1.2)}
    led_m = mat('BKS2_LED', 0xffffff, 0, .4, emit=0xfff8f0, emit_s=6.0)
    xs = [X0 + .3 + .6 * i for i in range(15)]; ys = [Y0 + .3 + .6 * j for j in range(10)]
    tiles = []
    for x in xs:
        for y in ys:
            hit = any(abs(x - px) < .31 and abs(y - py) < .61 for px, py in panels)
            if hit: continue
            tiles.append(box(f'tile{x:.1f}{y:.1f}', (.585, .585, .015), (x, y, H - .0075), tile_m, rt))
    for o in tiles: uv_box(o, .6, (rr.random(), rr.random()))
    bpy.context.view_layer.update(); join('ceiling_tiles', tiles, rt)
    gl = []
    # real T-bar: a 24 mm flange 1 mm thick at the tile face with a thin web above it (tiles sit on the flange)
    for i in range(16):
        gl.append(box(f'tbx{i}', (.024, 6, .0012), (X0 + .6 * i, 0, H - .0156), grid_m, rt))
        gl.append(box(f'tbxw{i}', (.004, 6, .03), (X0 + .6 * i, 0, H + .0), grid_m, rt))
    for j in range(11):
        gl.append(box(f'tby{j}', (9, .024, .0012), (0, Y0 + .6 * j, H - .0156), grid_m, rt))
        gl.append(box(f'tbyw{j}', (9, .004, .03), (0, Y0 + .6 * j, H + .0), grid_m, rt))
    bpy.context.view_layer.update(); join('ceiling_grid', gl, rt)
    for (px, py) in panels:
        pn = node(f'led{px}{py}', rt, (px, py, H - .02))
        box(f'led{px}{py}_f', (.6, 1.2, .02), (0, 0, 0), mat('BKS2_LEDFrame', 0xe8e8e6, .3, .4), pn)
        box(f'led{px}{py}_d', (.56, 1.16, .004), (0, 0, -.011), led_m, pn)
        light('AREA', (px, py, H - .04), (0, 0, 0), (.56, 1.16), 55)
    # sprinklers, smoke detector, cassette AC, exit sign
    for k, (x, y) in enumerate(((-3.3, 0), (-.9, 0), (1.5, 0), (3.9, 0), (-1.5, 2.4), (1.5, -2.4))):
        s = node(f'spr{k}', rt, (x, y, H - .015))
        cyl(f'spr{k}_e', .03, .006, (0, 0, -.006), M_chrome(), s, 16); cyl(f'spr{k}_b', .008, .04, (0, 0, -.045), mat('BKS2_Brass', 0xc8a050, 1, .3), s, 10)
        cyl(f'spr{k}_d', .016, .003, (0, 0, -.05), mat('BKS2_Brass', 0xc8a050, 1, .3), s, 14); sphere(f'spr{k}_bulb', .0035, (0, 0, -.03), mat('BKS2_Bulb', 0xd82a1a, 0, .1, alpha=.7), s, 8, 6)
    sd = node('smoke', rt, (.3, .3, H - .015)); cyl('smoke_b', .055, .035, (0, 0, -.035), mat('BKS2_Plast', 0xf0f0ee, 0, .4), sd, 28)
    ac = node('ac', rt, (-1.35, 0, H - .015))
    rbox('ac_b', (.84, .84, .05), (0, 0, -.025), mat('BKS2_AC', 0xf2f2f0, 0, .4), ac, .01)
    for k in range(4):
        a = k * PI / 2
        box(f'ac_vent{k}', (.6, .07, .01), (.32 * math.cos(a), .32 * math.sin(a), -.051), mat('BKS2_Vent', 0x3a3a3c, 0, .5), ac, rot=(0, 0, a + PI / 2))
    box('ac_grille', (.44, .44, .008), (0, 0, -.052), mat('BKS2_Grille', 0xd8d8d6, 0, .6), ac)
    ex = node('exit', rt, (0, Y0 + .02, H - .55))
    rbox('exit_b', (.36, .06, .14), (0, 0, 0), mat('BKS2_Plast', 0xf0f0ee, 0, .4), ex, .006)
    sign('exit_f', ['비상구 →'], .32, .1, (0, .031, 0), (40, 170, 90), (255, 255, 255), ex, fs=40, emit=1.2, res=(320, 100))
    ex.rotation_euler = (0, 0, PI)
    # electrical: conduit along the east wall, sockets, switches, fuse box
    con = mat('BKS2_Conduit', 0xe8e8e4, 0, .5)
    T('conduit_e', (X1 - .025, -2.6, 2.75), (X1 - .025, 2.6, 2.75), .011, con, rt, 10)
    for y in (-1.6, -.4, .8):
        T(f'drop{y}', (X1 - .025, y, 2.75), (X1 - .025, y, 1.12), .011, con, rt, 10)
        sb = node(f'sock{y}', rt, (X1 - .01, y, 1.05), (0, 0, -PI / 2))
        rbox(f'sock{y}_b', (.15, .04, .08), (0, 0, 0), mat('BKS2_Plast', 0xf0f0ee, 0, .4), sb, .006)
        for sx in (-1, 1):
            cyl(f'sock{y}_h{sx}', .018, .002, (sx * .035, -.02, 0), mat('BKS2_SockIn', 0xe0e0dc, 0, .5), sb, 18, rot=(PI / 2, 0, 0))
    fb = node('fusebox', rt, (X1 - .06, -2.5, 1.7), (0, 0, -PI / 2))
    rbox('fb_b', (.38, .1, .5), (0, 0, 0), P('BKS2_FuseP', 'paint_metal', 0xffffff, .2, .5, .6, seed=14, base=(200, 198, 190)), fb, .006)
    sign('fb_lbl', ['분전반 220V'], .2, .05, (0, -.051, .19), (250, 220, 40), (20, 20, 20), fb, fs=26, emit=0, res=(200, 50))
    for x in (X0 + .02,):
        sw = node('switch', rt, (x, -2.4, 1.25), (0, 0, PI / 2))
        rbox('sw_b', (.08, .012, .12), (0, 0, 0), mat('BKS2_Plast', 0xf0f0ee, 0, .4), sw, .004)
        for k in range(2): rbox(f'sw_k{k}', (.03, .01, .09), (-.018 + k * .036, -.008, 0), mat('BKS2_Plast', 0xf0f0ee, 0, .4), sw, .003)
    fx = node('extinguisher', rt, (X1 - .12, -2.1, 0))
    lathe('fx_body', [(.0, 0), (.075, .0), (.08, .02), (.08, .42), (.05, .5), (.02, .52), (0, .52)], (0, 0, .02), mat('BKS2_FX', 0xd01a1a, .2, .3, coat=.8), fx, 28)
    rbox('fx_head', (.04, .08, .05), (0, 0, .57), M_black_alu(), fx, .008)
    tube('fx_hose', bezier_pts([Vector((.0, -.04, .56)), Vector((0, -.12, .5)), Vector((.03, -.1, .25)), Vector((.05, -.07, .2))], 12), .008, M_plastic(), fx, 8)
    # ---------------- shop front: aluminium mullions, glass, door, shutter box
    alu = P('BKS2_Mullion', 'steel_brushed', 0xffffff, 1, .35, .4, seed=15, base=(150, 152, 156))
    glass = mat('BKS2_Glass', 0xffffff, 0, .02, transm=1.0, ior=1.5, rtex=None)
    sx_ = [-3.8, -2.0, -.55, .55, 2.0, 3.8]
    for k, x in enumerate(sx_): box(f'mull{k}', (.06, .1, 2.6), (x, Y0 - .02, 1.3), alu, rt)
    box('mull_top', (7.66, .1, .08), (0, Y0 - .02, 2.6), alu, rt); box('mull_bot', (7.66, .1, .12), (0, Y0 - .02, .06), alu, rt)
    for k in range(len(sx_) - 1):
        a, b = sx_[k], sx_[k + 1]
        if k == 2: continue   # the door
        box(f'glass{k}', (b - a - .06, .012, 2.42), ((a + b) / 2, Y0 - .02, 1.33), glass, rt)
    dr = node('door', rt, (-.55, Y0 - .02, 0))
    box('door_l', (.05, .06, 2.5), (.025, 0, 1.25), alu, dr); box('door_r', (.05, .06, 2.5), (1.075, 0, 1.25), alu, dr)
    box('door_t', (1.1, .06, .08), (.55, 0, 2.46), alu, dr); box('door_b', (1.1, .06, .16), (.55, 0, .08), alu, dr)
    box('door_g', (1.0, .012, 2.26), (.55, 0, 1.29), glass, dr)
    stick('door_push', (.12, .06, 1.0), (.98, .06, 1.0), .016, alu, dr, 12)
    for x in (.12, .98): stick(f'door_post{x}', (x, 0, 1.0), (x, .06, 1.0), .012, alu, dr, 10)
    dec = mat('BKS2_Decal', 0xffffff, 0, .5, tex=_tex('bks2_decal.png', (1000, 240), poster_fn('decal')), tex_alpha=True, double=True)
    plane_uv('decal_l', 1.6, .38, (-2.9, Y0 - .033, 1.7), dec, rt)
    sign('hours', ['영업시간', '평일 10:00–20:00', '일요일 휴무'], .28, .2, (.55 + .6, Y0 - .033, 1.45), (255, 255, 255), (30, 30, 30), rt, fs=22, emit=0, res=(280, 200))
    shutter = node('shutter', rt, (0, Y0 - .3, 2.78))
    rbox('sh_box', (8.0, .36, .36), (0, 0, 0), P('BKS2_ShBox', 'paint_metal', 0xffffff, .4, .45, .6, seed=16, base=(170, 172, 176)), shutter, .02)
    for k in range(3): box(f'sh_rail{k}', (.06, .06, 2.6), ((-3.95, 3.95, 0)[k], Y0 - .14, 1.3), alu, rt) if k < 2 else None
    neon = node('neon', rt)
    sign('neon_sign', ['OPEN'], .7, .25, (2.9, Y0 + .04, 2.1), (10, 10, 12), (255, 80, 120), neon, fs=120, emit=2.5, res=(500, 180))
    # outside: pavement, kerb, road, buildings across the street
    paving = P('BKS2_Paving', 'brick_paint', 0xffffff, 0, .8, .8, seed=17, base=(150, 146, 140))
    uv_box(box('pavement', (14, 4, .12), (0, Y0 - 2.15, -.06), paving, rt), 1.2)
    box('kerb', (14, .2, .18), (0, Y0 - 4.2, -.03), mat('BKS2_Kerb', 0xa8a49c, 0, .8), rt)
    road = mat('BKS2_Road', 0xffffff, 0, .85, tex='ph/asphalt_02/asphalt_02_diff_1k.jpg', ntex='ph/asphalt_02/asphalt_02_nor_gl_1k.jpg', rtex='ph/asphalt_02/asphalt_02_rough_1k.jpg')
    uv_box(box('road', (14, 8, .05), (0, Y0 - 8.3, -.13), road, rt), 4.0)
    for k in range(4): box(f'lane{k}', (1.6, .12, .002), (-5 + k * 3.4, Y0 - 8.3, -.104), mat('BKS2_Lane', 0xf0f0e8, 0, .6), rt)
    bm_ = P('BKS2_Opp', 'brick_paint', 0xffffff, 0, .8, .8, seed=18, base=(176, 150, 128))
    uv_box(box('opposite', (16, 1, 9), (0, Y0 - 13.0, 4.5), bm_, rt), 2.0)
    for k in range(5):
        box(f'opp_win{k}', (1.8, .05, 1.6), (-6 + k * 3, Y0 - 12.48, 1.4), mat('BKS2_OppGlass', 0x2a3440, .2, .05, coat=1, emit=0xffe8c8, emit_s=.25), rt)
        sign(f'opp_sign{k}', [('KURO 분식', 'KURO 세탁', 'KURO 약국', 'KURO 부동산', 'KURO 꽃집')[k]], 2.2, .45, (-6 + k * 3, Y0 - 12.47, 2.6), (250, 248, 240), (30, 70, 150), rt, fs=70, emit=.2, res=(560, 110))
    lp = node('lamppost', rt, (2.6, Y0 - 3.8, 0))
    T('lp_pole', (0, 0, 0), (0, 0, 5), .07, mat('BKS2_Pole', 0x4a4e52, .6, .4), lp, 12)
    # ---------------- workshop wall (east): bench, pegboard, tools, vise, truing stand
    bench = node('bench', rt, (X1 - .38, -.6, 0), (0, 0, -PI / 2))
    frame_m = P('BKS2_BenchF', 'powder_coat', 0xffffff, .2, .45, .6, seed=19, base=(60, 64, 72))
    top_m = P('BKS2_BenchTop', 'butcher_block', 0xffffff, 0, .55, .7, seed=20)
    tp = box('bn_top', (2.4, .7, .045), (0, 0, .9 - .0225), top_m, bench); uv_box(tp, 1.2); bevel(tp, .003, 2)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'bn_leg{sx}{sy}', (.05, .05, .855), (sx * 1.15, sy * .3, .4275), frame_m, bench, bev=.004)
        box(f'bn_rail{sx}', (2.3, .04, .04), (0, sx * .3, .15), frame_m, bench, bev=.003)
    shelf = box('bn_shelf', (2.3, .62, .02), (0, 0, .17), P('BKS2_Ply', 'plywood', 0xffffff, 0, .6, .6, seed=21), bench); uv_box(shelf, 1.0)
    for k in range(5):   # stackable open-front parts bins on the lower shelf
        bc = (0x2a6ad8, 0xd8302a, 0xe8c020, 0x2aa85a, 0x2a6ad8)[k]
        bm_b = mat(f'BKS2_Bin{bc:06x}', bc, 0, .45)
        bn = node(f'bin{k}', bench, (-.95 + k * .42, -.02, .18))
        box(f'bin{k}_bot', (.28, .4, .004), (0, 0, .002), bm_b, bn)
        box(f'bin{k}_back', (.28, .004, .2), (0, .2, .1), bm_b, bn)
        box(f'bin{k}_front', (.28, .004, .09), (0, -.2, .045), bm_b, bn)
        for sx in (-1, 1):
            o = extrude_shape(f'bin{k}_side{sx}', [(-.2, 0), (.2, 0), (.2, .2), (-.2, .09)], .004, bm_b, bn)
            o.rotation_euler = (0, 0, PI / 2); o.location = (sx * .138, 0, 0)
        sign(f'bin{k}_lbl', [('볼트 M5', '케이블 끝', '브레이크 패드', '체인 링크', '튜브 패치')[k]], .12, .04, (0, -.203, .05), (250, 250, 250), (30, 30, 30), bn, fs=22, emit=0, res=(240, 80))
        for j in range(14):
            sphere(f'bin{k}_p{j}', .008, (rr.uniform(-.1, .1), rr.uniform(-.15, .12), .01), M_steel() if k % 2 == 0 else M_black_alu(), bn, 6, 4, scale=(1, 1.6, .6))
    dw = node('drawers', bench, (.75, -.05, .46))
    rbox('dw_b', (.6, .6, .4), (0, 0, 0), frame_m, dw, .006)
    for k in range(4):
        rbox(f'dw_f{k}', (.56, .01, .085), (0, -.302, .15 - k * .1), frame_m, dw, .003)
        T(f'dw_h{k}', (-.12, -.315, .15 - k * .1), (.12, -.315, .15 - k * .1), .006, M_chrome(), dw, 8)
    tools_hq.vise('vise', bench, (-.95, -.2, .9), (0, 0, 0))
    tools_hq.truing_stand('truing', bench, (.2, .05, .9), (0, 0, PI / 2))
    rbox('bn_mat', (.9, .45, .004), (-.3, -.05, .902), mat('BKS2_BenchMat', 0x1f4f3a, 0, .6), bench, .002)
    for k, (dx, dy) in enumerate(((-.5, -.12), (-.4, 0), (-.2, -.15))):
        cyl(f'bn_bolt{k}', .004, .012, (dx, dy, .904), M_steel(), bench, 8)
    lathe('bn_mug', [(.0, 0), (.04, 0), (.042, .1), (.038, .1), (.036, .006), (0, .006)], (.6, .2, .9), mat('BKS2_Mug', 0xe8e0d0, 0, .3, coat=.6), bench, 20)
    torus_ = torus('bn_mug_h', .025, .006, (.645, .2, .95), mat('BKS2_Mug', 0xe8e0d0, 0, .3, coat=.6), bench, 16, 6, rot=(PI / 2, 0, 0))
    rbox('bn_rag', (.22, .18, .02), (.3, -.18, .91), mat('BKS2_Rag', 0x8a2a2a, 0, .9), bench, .008, rot=(0, 0, .4))
    lathe('bn_lube', [(.0, 0), (.02, 0), (.02, .1), (.008, .12), (.003, .16), (0, .16)], (-.6, .22, .9), mat('BKS2_Lube', 0x2aa85a, 0, .35), bench, 14)
    lathe('bn_degreaser', [(.0, 0), (.035, 0), (.035, .2), (.012, .24), (.01, .27), (0, .27)], (-.7, .25, .9), mat('BKS2_Degr', 0xe8c020, 0, .35), bench, 18)
    # pegboard + tools
    pg = node('pegboard', rt, (X1 - .02, -.6, 1.6), (0, 0, -PI / 2))
    pb = plane_uv('pb_board', 2.4, 1.0, (0, -.002, 0), P('BKS2_Peg', 'pegboard', 0xffffff, 0, .7, .8, seed=22), pg)
    uv_box(pb, .5)
    box('pb_frame_t', (2.44, .025, .03), (0, -.01, .5), mat('BKS2_PegFrame', 0x8a6a46, 0, .6), pg); box('pb_frame_b', (2.44, .025, .03), (0, -.01, -.5), mat('BKS2_PegFrame', 0x8a6a46, 0, .6), pg)
    for k, sz in enumerate((8, 10, 12, 13, 14, 15, 17)):
        x = -1.0 + k * .055
        tools_hq.peg_hook(f'hkw{k}', pg, (x, -.004, .35), .03)
        tools_hq.comb_wrench(f'wr{k}', pg, sz, (x, -.012, .35 - (sz * 13 + 50) / 2000.0 - .01), (PI / 2, 0, 0))
    for k, (col, ph) in enumerate(((0xd8302a, True), (0xd8302a, False), (0xe8c020, True), (0xe8c020, False), (0x2a6ad8, True))):
        x = -.5 + k * .06
        tools_hq.peg_hook(f'hks{k}', pg, (x, -.004, .3), .035)
        tools_hq.screwdriver(f'sd{k}', pg, (x, -.03, .32), (PI, 0, 0), col, .08 + .03 * (k % 2), ph)
    for k, col in enumerate((0xd8302a, 0x2a6ad8)):
        tools_hq.peg_hook(f'hkp{k}', pg, (-.1 + k * .1, -.004, .32), .03)
        tools_hq.pliers(f'pl{k}', pg, (-.1 + k * .1, -.02, .3), (PI / 2, 0, 0), col)
    hexset = node('hexset', pg, (.2, -.02, .25))
    rbox('hex_holder', (.16, .02, .03), (0, 0, 0), mat('BKS2_HexHold', 0x1a1a1a, 0, .5), hexset, .005)
    for k, sz in enumerate((.002, .0025, .003, .004, .005, .006, .008)):
        tools_hq.hex_l(f'hex{k}', hexset, sz, (-.065 + k * .021, -.002, .012), (PI / 2 + PI / 2, 0, 0))
    for k in range(4): tools_hq.cone_wrench(f'cw{k}', pg, (.45 + k * .04, -.01, .25), (PI / 2, 0, 0), 13 + k)
    for k, col in enumerate((0x2a6ad8, 0xe8c020, 0xd8302a)): tools_hq.tyre_lever(f'tl{k}', pg, (.68 + k * .025, -.01, .3), (PI / 2, 0, .1 * k), col)
    tools_hq.peg_hook('hkcw', pg, (.85, -.004, .4), .05); tools_hq.chain_whip('cwhip', pg, (.85, -.03, .4), (PI / 2, 0, 0))
    tools_hq.peg_hook('hkm', pg, (1.0, -.004, .2), .05); tools_hq.mallet('mallet', pg, (1.0, -.035, .15), (PI, 0, 0))
    tools_hq.peg_hook('hktq', pg, (-.8, -.004, -.1), .04); tools_hq.torque_wrench('tq', pg, (-.8, -.03, -.12), (PI, 0, 0))
    for k in range(6):   # spare cables and housing loops
        torus(f'cable{k}', .07, .002, (-.25 + k * .05, -.012, -.15), M_plastic() if k % 2 else M_steel(), pg, 32, 5, rot=(PI / 2, 0, 0))
    light('SPOT', (X1 - .5, -.6, 2.7), (math.radians(20), 0, math.radians(90)), 1.0, 120, (1, .94, .84))
    # wall shelf over the pegboard with tube boxes
    wsh = node('wallshelf', rt, (X1 - .15, -.6, 2.3), (0, 0, -PI / 2))
    sh_ = box('ws_board', (2.4, .28, .025), (0, 0, 0), P('BKS2_Ply', 'plywood', 0xffffff, 0, .6, .6, seed=21), wsh); uv_box(sh_, 1.0)
    for k in range(3): tools_hq.peg_hook(f'wsbr{k}', wsh, (-1 + k, .12, -.12), .0)
    for k in range(12):
        tools_hq.tube_box(f'tb{k}', wsh, (-1.1 + k * .19 + (k // 4) * .02, 0, .0125), (0, 0, rr.uniform(-.05, .05)), ('700x25-32', '700x35-45', '26x1.9-2.3', '16x1.75')[k % 4], ((30, 80, 170), (200, 40, 40), (40, 140, 80), (220, 150, 30))[k % 4])
    # tyre rack
    tr = node('tyrerack', rt, (X1 - .1, 1.75, 1.8), (0, 0, -PI / 2))
    for k in range(2): T(f'tr_arm{k}', (-.3 + .6 * k, 0, 0), (-.3 + .6 * k, -.25, .04), .008, M_steel(), tr, 8)
    # each folded tyre hangs over its arm: the inside top of the bundle rests on the steel rod
    for k in range(6):
        yy = -.06 - .045 * (k // 2); zarm = .04 * (-yy / .25)
        tools_hq.folded_tyre(f'ftyre{k}', tr, (-.3 + .6 * (k % 2) + .01 * (k // 2), yy, zarm - (.15 - .012 - .006)), (PI / 2, 0, .04 * (k - 2.5)), R=.15)
    # repair stand with a road bike
    stand, head = tools_hq.repair_stand('stand', rt, (2.8, -1.6, 0), (0, 0, PI / 2 + .3), 0x2a6ad8, 1.28)
    sb, sb_wf, sb_wr = bike_hq.road_bike('stbike', head, 0xf0f0f0, 0x1a1a1a)
    sb.location = (0, -.06, -.78); sb.rotation_euler = (0, 0, PI / 2 * 0)
    tools_hq.floor_pump('pump', rt, (3.4, -2.3, 0), (0, 0, .6), 0xd8302a)
    rbox('antifatigue', (1.4, .9, .012), (3.6, -1.0, .006), mat('BKS2_Mat', 0x161616, 0, .8, ntex='bks2_rubber_smooth_nrm.jpg' if os.path.exists(os.path.join(TEX, 'bks2_rubber_smooth_nrm.jpg')) else None), rt, .004)
    # compressor under the bench end
    cp = node('compressor', rt, (X1 - .4, 1.0, 0))
    cyl('cp_tank', .2, .55, (-.275, 0, .26), mat('BKS2_Comp', 0xd02a1a, .3, .35, coat=.6), cp, 28, rot=(0, PI / 2, 0))
    rbox('cp_motor', (.3, .2, .18), (0, 0, .55), M_black_alu(), cp, .02)
    for k in range(2): cyl(f'cp_wh{k}', .06, .03, (-.2 + .4 * k, .2, .06), M_rubber_s(), cp, 18, rot=(PI / 2, 0, 0))
    tube('cp_hose', [Vector((.0, -.45, .006)) + Vector((.18 * math.cos(t) * (1 - .015 * t), .18 * math.sin(t) * (1 - .015 * t), .0)) for t in [i * .25 for i in range(76)]] + [Vector((-.1, -.3, .1)), Vector((-.15, -.1, .45)), Vector((-.1, 0, .55))], .005, mat('BKS2_Hose', 0xe8c020, 0, .5), cp, 6)
    # ---------------- slatwall (west) with helmets, lights, bottles
    sw_ = node('slatwall', rt, (X0 + .02, .2, 1.45), (0, 0, PI / 2))
    sp = plane_uv('slat_p', 4.0, 2.1, (0, -.002, 0), P('BKS2_Slat', 'slatwall', 0xffffff, 0, .5, 1.0, seed=23), sw_)
    uv_box(sp, .6)
    helm_cols = (0xd82a2a, 0xf0f0f0, 0x1a1a1a, 0x2a6ad8, 0xe8c020, 0x2aa85a)
    for k in range(6):
        x = -1.6 + (k % 3) * .55; z = .55 - (k // 3) * .45
        box(f'hshelf{k}', (.3, .22, .012), (x, -.11, z - .02), mat('BKS2_Acr', 0xf0f0f0, 0, .1, alpha=.6), sw_)
        tools_hq.helmet(f'helm{k}', sw_, (x, -.13, z + .07), (0, 0, PI + rr.uniform(-.3, .3)), helm_cols[k], k)
        sign(f'hprice{k}', [f'{59 + k * 10},000'], .08, .03, (x, -.222, z - .02), (250, 230, 60), (20, 20, 20), sw_, fs=26, emit=0, res=(160, 60))
    for k in range(10):
        x = .1 + (k % 5) * .3; z = .6 - (k // 5) * .5
        tools_hq.peg_hook(f'swh{k}', sw_, (x, -.004, z), .12)
        if k < 5:
            lathe(f'bottle{k}', [(.0, 0), (.036, .0), (.037, .15), (.03, .19), (.012, .2), (.012, .22), (0, .22)], (x, -.08, z - .25), mat(f'BKS2_Btl{k}', (0x2a6ad8, 0xd8302a, 0x2aa85a, 0x1a1a1a, 0xf0f0f0)[k], 0, .35, alpha=.85), sw_, 20)
        else:
            lt = node(f'lightpk{k}', sw_, (x, -.03, z - .1))
            rbox(f'lpk{k}_card', (.12, .006, .18), (0, 0, 0), mat('BKS2_LightCard', 0x1a2a4a, 0, .5), lt, .003)
            rbox(f'lpk{k}_blister', (.07, .03, .09), (0, -.018, -.02), mat('BKS2_Blister', 0xffffff, 0, .05, alpha=.25), lt, .01)
            rbox(f'lpk{k}_light', (.03, .025, .06), (0, -.02, -.02), M_black_alu(), lt, .008)
    # tyres hanging on the slatwall
    for k in range(3): tools_hq.folded_tyre(f'swtyre{k}', sw_, (1.75, -.06 - k * .03, .3 - k * .03), (PI / 2, 0, 0))
    # counter with till
    ctr = node('counter', rt, (X0 + 1.3, -1.9, 0), (0, 0, PI / 2))
    cf = box('ct_front', (1.8, .6, 1.0), (0, 0, .5), P('BKS2_CtrF', 'plywood', 0xffffff, 0, .6, .6, seed=24, base=(90, 66, 44)), ctr); uv_box(cf, 1.0); bevel(cf, .004, 2)
    ctop = box('ct_top', (1.9, .7, .04), (0, 0, 1.02), P('BKS2_CtrTop', 'butcher_block', 0xffffff, 0, .45, .6, seed=25, base=(60, 46, 34)), ctr); uv_box(ctop, 1.0); bevel(ctop, .004, 2)
    mon = node('pos', ctr, (-.45, .1, 1.04), (0, 0, PI))
    cyl('pos_base', .08, .01, (0, 0, 0), M_black_alu(), mon, 24); T('pos_neck', (0, 0, .01), (0, .02, .2), .015, M_black_alu(), mon, 10)
    rbox('pos_scr', (.36, .025, .25), (0, .03, .27), M_black_alu(), mon, .006, rot=(-.2, 0, 0))
    plane_uv('pos_disp', .33, .21, (0, .016, .27), mat('BKS2_Screen', 0xffffff, 0, .3, tex=_tex('bks2_screen.jpg', (440, 290), screen_fn), emit=0xffffff, emit_tex=True, emit_s=.9), mon, rot=(-.2, 0, 0))
    counter_devices(ctr)
    rbox('cashdrawer', (.42, .42, .1), (-.45, .05, .9), M_black_alu(), ctr, .006)
    for k in range(5): rbox(f'paper{k}', (.21, .297, .001), (.55 + rr.uniform(-.02, .02), -.05 + rr.uniform(-.02, .02), 1.041 + k * .0012), mat('BKS2_Paper', 0xf4f4f0, 0, .8), ctr, .0005, rot=(0, 0, rr.uniform(-.1, .1)))
    T('pen', (.4, -.15, 1.045), (.52, -.12, 1.045), .004, mat('BKS2_Pen', 0x1a3a8a, 0, .4), ctr, 8)
    fan = node('fan', ctr, (.75, .15, 1.04))
    cyl('fan_base', .08, .02, (0, 0, 0), mat('BKS2_Plast', 0xf0f0ee, 0, .4), fan, 24); T('fan_post', (0, 0, .02), (0, 0, .2), .012, mat('BKS2_Plast', 0xf0f0ee, 0, .4), fan, 10)
    fh = node('fan_head', fan, (0, 0, .25), (0, 0, PI * .8))
    rotor = node('fan_rotor', fh, (0, -.03, 0))
    sphere('fan_motor', .045, (0, .03, 0), mat('BKS2_Plast', 0xf0f0ee, 0, .4), fh, 20, 12, scale=(1, 1.3, 1))
    for k in range(3):
        bl = node(f'fan_bln{k}', rotor, (0, 0, 0), (0, k * 2 * PI / 3, 0))
        sphere(f'fan_bl{k}', .05, (0, 0, .055), mat('BKS2_FanBl', 0x6ab0d8, 0, .3), bl, 14, 8, scale=(.8, .08, 1.0))
    torus('fan_ring_f', .11, .003, (0, -.055, 0), mat('BKS2_Plast', 0xf0f0ee, 0, .4), fh, 40, 6, rot=(PI / 2, 0, 0))
    torus('fan_ring_b', .11, .003, (0, .01, 0), mat('BKS2_Plast', 0xf0f0ee, 0, .4), fh, 40, 6, rot=(PI / 2, 0, 0))
    for k in range(16):
        a_ = k * PI / 8
        tube(f'fan_wire{k}', [Vector((.11 * math.cos(a_), .01, .11 * math.sin(a_))), Vector((.115 * math.cos(a_), -.025, .115 * math.sin(a_))), Vector((.11 * math.cos(a_), -.055, .11 * math.sin(a_))), Vector((.02 * math.cos(a_), -.07, .02 * math.sin(a_)))], .0012, M_chrome(), fh, 4)
    # posters, calendar, clock
    for nm, kind, w, h, loc, rz in (('poster_race', 'race', .6, .85, (X0 + .015, -1.3, 1.9), PI / 2), ('poster_price', 'service', .5, .7, (X1 - .015, -2.05, 1.55), -PI / 2),
                                    ('calendar', 'calendar', .35, .45, (-1.6, Y1 - .015, 1.65), 0)):
        pm = mat(f'BKS2_{nm}', 0xffffff, 0, .5, tex=_tex(f'bks2_{nm}.jpg', (int(w * 1000), int(h * 1000)), poster_fn(kind)))
        p = plane_uv(nm, w, h, loc, pm, rt, rot=(0, 0, rz))
    ck = node('clock', rt, (0, Y1 - .02, 2.45))
    cyl('ck_b', .16, .04, (0, -.0, 0), M_black_alu(), ck, 40, rot=(PI / 2, 0, 0))
    plane_uv('ck_face', .3, .3, (0, -.041, 0), mat('BKS2_Clock', 0xffffff, 0, .3, tex=_tex('bks2_clock.png', (300, 300), clock_fn)), ck)
    # ---------------- bikes: wall hooks (north), floor row, kids bikes
    proto_road, _, _ = bike_hq.road_bike('pr_road', rt, 0xd8d8d4)
    proto_city, _, _ = bike_hq.city_bike('pr_city', rt, 0x2a6a5a)
    proto_kid, _, _ = bike_hq.kids_bike('pr_kid', rt, 0xd82a6a)
    road_cols = (0x1a1a1a, 0xc8202a, 0x1f4fa8, 0xe8e4dc, 0x2a6a4a, 0xf0a028)
    for k in range(5):   # hung by the front wheel from vinyl-coated hooks
        x = -3.4 + k * 1.15
        hk = node(f'whook{k}', rt, (x, Y1 - .02, 2.25))
        tube(f'whook{k}_w', [Vector((0, 0, 0)), Vector((0, -.18, 0)), Vector((0, -.2, -.04)), Vector((0, -.18, -.07))], .006, mat('BKS2_HookVinyl', 0x1a1a1a, 0, .5), hk, 8)
        bike_hq.clone(proto_road, f'wbike{k}', rt, (x, Y1 - .3, 2.18 - .7), (PI / 2 - .12, 0, PI * 0 + (k % 2) * .06), bike_hq.M_frame(road_cols[k]))
        rt.children[-1].location = (x, Y1 - .3 - .34 * 0, 2.2 - .569 - .34)
    floor_spots = [(-3.0, .2, 'road', 0xc8202a), (-2.15, .55, 'city', 0x2a6a5a), (-1.3, .2, 'road', 0x1f4fa8), (-.45, .55, 'city', 0xe8e4dc), (.4, .2, 'road', 0x1a1a1a), (1.25, .55, 'kid', 0x2a8ad8), (1.9, .55, 'kid', 0xd82a6a)]
    for k, (x, y, kind, col) in enumerate(floor_spots):
        src = {'road': proto_road, 'city': proto_city, 'kid': proto_kid}[kind]
        bike_hq.clone(src, f'fbike{k}', rt, (x, y - .1, 0), (0, 0, .04 * (k % 3) - .04), bike_hq.M_frame(col))
        tg = node(f'tag{k}', rt, (x + .05, y + .1, .92 if kind != 'kid' else .55))
        sign(f'tag{k}_c', [f'{(890, 420, 1290, 380, 1590, 220, 240)[k]},000'], .09, .05, (0, 0, 0), (255, 255, 255), (200, 30, 30), tg, fs=30, emit=0, res=(180, 100))
    bpy.context.view_layer.update()
    for o in (proto_road, proto_city, proto_kid):   # the clones keep the shared meshes
        bpy.data.batch_remove([o] + list(o.children_recursive))
    # leaning bike box + trash can + broom
    bb_ = rbox('bikebox', (1.4, .22, .8), (-.2, Y1 - .4, .4), P('BKS2_Card', 'cardboard', 0xffffff, 0, .85, .8, seed=26), rt, .01, rot=(0, -.12, 0)); uv_box(bb_, .8)
    sign('bikebox_lbl', ['KURO BICYCLE', 'ROAD 54 · WHITE'], .5, .18, (-.2, Y1 - .515, .5), (240, 232, 214), (40, 40, 40), rt, fs=36, emit=0, res=(500, 180))
    tc = node('trash', rt, (X1 - .4, -2.65, 0))
    lathe('tc_b', [(.0, 0), (.16, 0), (.19, .55), (.185, .55), (.155, .006), (0, .006)], (0, 0, 0), mat('BKS2_Trash', 0x3a3a3c, 0, .5), tc, 28)
    rbox('tc_rag', (.14, .1, .05), (0, 0, .55), mat('BKS2_Rag2', 0x5a6a8a, 0, .9), tc, .02, rot=(.4, .2, 0))
    br = node('broom', rt, (X0 + .15, 2.7, 0), (0, .15, 0))
    T('br_h', (0, 0, .12), (0, 0, 1.3), .012, mat('BKS2_BroomH', 0x2a6ad8, 0, .4), br, 10)
    rbox('br_head', (.3, .06, .1), (0, 0, .08), mat('BKS2_BroomB', 0xe8c020, 0, .6), br, .01)
    # animation hooks
    lights = node('lights', rt); lights.scale = OFF
    box('lights_tag', (.01, .01, .01), (0, 0, -1), mat('BKS2_Tag', 0x000000, 0, 1), lights)
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(sb_wf, 'wheel', 'rotation_euler', [(0, (0, 0, 0)), (D_, (-14 * PI, 0, 0))], linear=True)
    clip(neon, 'neon', 'scale', [(t / 10, (1, 1, 1) if (t % 9) not in (3, 4) else OFF) for t in range(61)], linear=True)
    clip(rotor, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 60 * PI, 0))], linear=True)
    clip(shutter, 'shutter', 'scale', [(0, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

bike_shop_hq.keep_origin = True
ASSETS = {'ka_set_bike_shop': bike_shop_hq}

if __name__ == '__main__':
    import json, traceback
    for n in ASSETS:
        try:
            build(n, ASSETS[n])
            json.dump(LIGHTS, open(os.path.join(GLB, n + '.lights.json'), 'w'), indent=1)
        except Exception: traceback.print_exc()
