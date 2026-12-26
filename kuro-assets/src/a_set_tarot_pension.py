"""Sets: a tarot and saju cafe, and a pension barbecue terrace.
ka_set_tarot_cafe: KURO 타로 · 사주 cafe (7 x 5 m): three velvet-curtained booths with round cloth tables, tarot spreads,
  a crystal ball and candles, starry wallpaper, hanging pierced lanterns, a menu board, a waiting sofa and a neon
  sign.  Clips: 'illuminate', 'candles' (flames flicker), 'cards' (a card turns face up), 'crystal' (the ball glows).
ka_set_pension_bbq: KURO 펜션 barbecue terrace at night (16 x 12 m): a timber cabin front with a lit sliding door, a deck
  with a picnic table and benches, a drum grill with glowing charcoal and meat, an outdoor sink, zigzag string lights,
  a cooler, a firewood stack, plastic chairs, a picket fence and a mountain ridge.  Clips: 'illuminate', 'grill'
  (coals pulse, meat is turned, smoke rises), 'twinkle' (bulbs shimmer), 'door' (the sliding door opens).
All names fictional (KURO).  run: python3 a_set_tarot_pension.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def stars_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(46, 30, 70)); r = random.Random(7)
    for _ in range(120):
        x, y = r.randint(0, W), r.randint(0, H_); s = r.choice((2, 3, 4, 6))
        d.polygon([(x, y - s * 2), (x + s * .5, y - s * .5), (x + s * 2, y), (x + s * .5, y + s * .5), (x, y + s * 2), (x - s * .5, y + s * .5), (x - s * 2, y), (x - s * .5, y - s * .5)], fill=(214, 180, 100))
    for _ in range(20):
        x, y = r.randint(0, W), r.randint(0, H_); d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(214, 180, 100)); d.ellipse([x - 8, y - 16, x + 18, y + 10], fill=(46, 30, 70))

def card_back_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(40, 20, 70)); d.rectangle([8, 8, W - 8, H_ - 8], outline=(214, 180, 100), width=4)
    cx, cy = W / 2, H_ / 2; s = 40
    d.polygon([(cx, cy - s), (cx + s * .3, cy - s * .3), (cx + s, cy), (cx + s * .3, cy + s * .3), (cx, cy + s), (cx - s * .3, cy + s * .3), (cx - s, cy), (cx - s * .3, cy - s * .3)], fill=(214, 180, 100))

def card_face_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(246, 236, 210)); d.rectangle([8, 8, W - 8, H_ - 8], outline=(150, 100, 40), width=4)
    d.ellipse([W * .25, H_ * .2, W * .75, H_ * .55], fill=(240, 200, 80)); d.text((W / 2, H_ * .8), '운명', font=ImageFont.truetype(FK, 40), fill=(80, 40, 20), anchor='mm')

def tarot_cafe(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.7
    rr = random.Random(71)
    uv_box(box('floor', (7, 5, .04), (0, 0, -.02), mat('TC_Floor', 0xffffff, 0, .5, tex='wood_dark_col.jpg', coat=.3), rt), 1.2)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('TC_Ceil', 0x1a1024, 0, .9), rt)
    wm = mat('TC_Wall', 0xffffff, 0, .8, tex=_tex('tc_stars.jpg', (512, 512), stars_fn))
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 1.5, 0, 2.2), (2.0, 5.5, .8, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.2)
    box('front_glass', (3.5, .02, 1.4), (.25, Y0, 1.5), mat('TC_Glass', 0x8a7aa0, 0, .05, transm=.8, alpha=.35, double=True), rt)
    vel = mat('TC_Velvet', 0x5a1a3a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.2)
    cloth = mat('TC_Cloth', 0x3a1a5a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8)
    back_m = mat('TC_CardBack', 0xffffff, 0, .4, tex=_tex('tc_back.jpg', (200, 340), card_back_fn))
    face_m = mat('TC_CardFace', 0xffffff, 0, .4, tex=_tex('tc_face.jpg', (200, 340), card_face_fn))
    flames = []; flip = None; ball_glow = None
    for k, x in enumerate((-2.2, 0, 2.2)):
        yb = Y1 - 1.0
        for sx in (-1, 1): box(f'booth{k}_div{sx}', (.08, 1.8, 2.2), (x + sx * 1.05, Y1 - .9, 1.1), mat('TC_Div', 0x2a1a30, 0, .6, tex='wood_dark_col.jpg'), rt)
        stick(f'booth{k}_rod', (x - 1.0, Y1 - 1.85, 2.25), (x + 1.0, Y1 - 1.85, 2.25), .012, mat('TC_Brass', 0xc8a050, .9, .3), rt, 6)
        for sx in (-1, 1):
            if k == 1 and sx > 0: continue
            rbox(f'booth{k}_cur{sx}', (.35, .06, 2.2), (x + sx * .8, Y1 - 1.85, 1.12), vel, rt, .03)
        cyl(f'booth{k}_table', .45, .03, (x, yb, .72), cloth, rt, 32)
        cyl(f'booth{k}_skirt', .46, .7, (x, yb, .02), cloth, rt, 32)
        for sy in (-1, 1):
            cg = node(f'booth{k}_chair{sy}', rt, (x, yb + sy * .6, 0), (0, 0, 0 if sy > 0 else PI))
            rbox(f'b{k}c{sy}_seat', (.44, .42, .07), (0, 0, .46), vel, cg, .03)
            rbox(f'b{k}c{sy}_back', (.44, .06, .5), (0, .2, .76), vel, cg, .03)
            for lx in (-1, 1):
                for ly in (-1, 1): stick(f'b{k}c{sy}_leg{lx}{ly}', (lx * .18, ly * .17, 0), (lx * .18, ly * .17, .43), .012, mat('TC_Brass', 0xc8a050, .9, .3), cg, 6)
        # tarot spread
        for q in range(5):
            a = (q - 2) * .22
            box(f'b{k}_card{q}', (.07, .12, .003), (x + math.sin(a) * .25, yb + .05 - math.cos(a) * .25 + .2, .737), back_m, rt, rot=(0, 0, a))
        if k == 1:
            flip = node('flip_card', rt, (x, yb - .15, .737))
            box('flip_back', (.07, .12, .002), (0, 0, 0), back_m, flip); box('flip_face', (.07, .12, .002), (0, 0, .0021), face_m, flip)
            flip.rotation_euler = (0, PI, 0)
        # crystal ball and candles
        if k != 2:
            cyl(f'b{k}_ball_stand', .06, .05, (x - .25, yb + .2, .735), mat('TC_Brass', 0xc8a050, .9, .3), rt, 16)
            sphere(f'b{k}_ball', .09, (x - .25, yb + .2, .87), mat('TC_Crystal', 0xd8e8ff, 0, .02, transm=.9, alpha=.35, coat=1), rt, 24, 16)
            if k == 1:
                ball_glow = node('ball_glow', rt, (x - .25, yb + .2, .87))
                sphere('ball_inner', .05, (0, 0, 0), glow('TC_Ball', 0x9ab0ff, 8), ball_glow, 12, 8)
        for q in range(2):
            cx = x + .28 - q * .08
            cyl(f'b{k}_candle{q}', .025, .1 + q * .04, (cx, yb + .22, .735), mat('TC_Wax', 0xf4ecd8, 0, .5), rt, 12)
            f_ = node(f'b{k}_flame{q}', rt, (cx, yb + .22, .735 + .1 + q * .04 + .02))
            sphere(f'b{k}_flame{q}_s', .012, (0, 0, 0), glow('TC_Flame', 0xffb050, 40), f_, 8, 6, scale=(1, 1, 1.8)); flames.append(f_)
        rbox(f'b{k}_incense', (.12, .03, .02), (x - .3, yb - .25, .74), M_walnut(), rt, .005)
        stick(f'b{k}_stick', (x - .3, yb - .25, .75), (x - .27, yb - .25, .95), .002, mat('TC_Incense', 0x8a3a2a, 0, .6), rt, 3)
    # waiting area: sofa, menu board, counter
    rbox('sofa', (1.8, .7, .42), (-1.8, Y0 + .7, .21), vel, rt, .08); rbox('sofa_back', (1.8, .2, .5), (-1.8, Y0 + .35, .6), vel, rt, .08)
    for q in range(3): rbox(f'cushion{q}', (.4, .15, .35), (-2.4 + q * .6, Y0 + .5, .55), mat(f'TC_Cush{q}', (0xc8a050, 0x3a1a5a, 0x8a2a5a)[q], 0, .7), rt, .06, rot=(-.2, 0, 0))
    sign('tc_menu', ['상담 안내', '타로 3장 15,000', '타로 심화 25,000', '사주 · 궁합 30,000', '음료 1잔 포함'], .9, 1.1, (X1 - .07, -1.3, 1.5), (30, 16, 40), (230, 200, 130), rt, rot=(0, 0, -PI / 2), res=(540, 660), fs=40, emit=.4)
    box('counter', (1.4, .5, .95), (2.2, Y0 + .6, .475), mat('TC_Counter', 0x2a1a30, 0, .5, tex='wood_dark_col.jpg', coat=.3), rt)
    for q in range(3): cyl(f'tea{q}', .035, .08, (1.8 + q * .2, Y0 + .6, .95), mat('TC_Tea', 0xf4ecd8, 0, .3, coat=.5), rt, 12)
    sign('tc_neon', ['KURO 타로 · 사주'], 1.8, .35, (.25, Y0 + .07, 2.4), (20, 8, 30), (255, 120, 220), rt, rot=(0, 0, PI), res=(900, 175), emit=2.5)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-2.2, Y1 - 1.0), (0, Y1 - 1.0), (2.2, Y1 - 1.0), (-1.8, -1.3), (1.2, -1.0))):
        stick(f'lan{k}_cord', (x, y, H), (x, y, 1.75 if k < 3 else 2.05), .004, M_blackmatte(), rt, 4)
        zt = 1.75 if k < 3 else 2.05
        cyl(f'lan{k}_body', .15, .3, (x, y, zt - .3), mat('TC_Lantern', 0xb88a40, .8, .35), rt, 12)
        for q in range(10): sphere(f'lan{k}_hole{q}', .018, (x + math.cos(q * .63) * .152, y + math.sin(q * .63) * .152, zt - .15 + (q % 3 - 1) * .07), glow('TC_LanHole', 0xffb060, 30), lights, 6, 4)
        sphere(f'lan{k}_bulb', .06, (x, y, zt - .15), glow('TC_LanBulb', 0xffa040, 10), lights, 10, 8)
        cyl(f'lan{k}_spot', .14, .02, (x + .3, y, H - .02), glow('TC_Spot', 0xffd8a8, 20), lights, 14)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, f_ in enumerate(flames):
        clip(f_, 'candles', 'scale', [(t, (1 + .15 * math.sin(t * 17 + k), 1 + .15 * math.sin(t * 13 + k * 2), 1 + .3 * math.sin(t * 11 + k * 3))) for t in [i / 10 for i in range(41)]])
    clip(flip, 'cards', 'rotation_euler', [(0, (0, PI, 0)), (.8, (0, PI, 0)), (1.6, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(flip, 'cards', 'location', [(0, tuple(flip.location)), (.8, tuple(flip.location)), (1.2, (flip.location.x, flip.location.y, flip.location.z + .06)), (1.6, tuple(flip.location)), (D_, tuple(flip.location))])
    ball_glow.scale = (.4, .4, .4)
    clip(ball_glow, 'crystal', 'scale', [(t, (.4 + .5 * (1 - math.cos(t * 2)) / 2,) * 3) for t in [i / 10 for i in range(41)]])
    return rt

def siding_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(150, 104, 66))
    for y in range(0, H_, 32): d.rectangle([0, y, W, y + 4], fill=(96, 64, 40)); d.line([(0, y + 28), (W, y + 28)], fill=(176, 128, 84), width=2)

def ridge_fn(im, d):
    W, H_ = im.size; r = random.Random(5)
    for y in range(H_): d.line([(0, y), (W, y)], fill=(int(10 + 20 * y / H_), int(14 + 24 * y / H_), int(34 + 30 * y / H_)))
    for _ in range(300): x, y = r.randint(0, W), r.randint(0, int(H_ * .6)); d.point((x, y), fill=(230, 230, 255))
    pts = [(0, H_)] + [(x, H_ * .55 - 120 * math.sin(x / W * 5.1) - 60 * math.sin(x / W * 13.0 + 1)) for x in range(0, W + 1, 16)] + [(W, H_)]
    d.polygon(pts, fill=(14, 20, 24))

def pension_bbq(rt):
    rr = random.Random(73)
    uv_box(box('grass', (16, 12, .1), (0, 0, -.05), mat('PB_Grass', 0xffffff, 0, .95, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.6), rt), 1.0)
    uv_box(box('gravel', (16, 2.2, .02), (0, -3.6, .01), mat('PB_Gravel', 0x9a968c, 0, .9, ntex='concrete_nrm.jpg', nstr=2.0), rt), 1.0)
    plane_uv('ridge', 90, 26, (0, 32, 9.0), mat('PB_Ridge', 0xffffff, 0, .9, tex=_tex('pb_ridge.jpg', (2048, 614), ridge_fn), emit=0xffffff, emit_s=.4, emit_tex=True), rt)
    # cabin front
    sm = mat('PB_Siding', 0xffffff, 0, .7, tex=_tex('pb_siding.jpg', (512, 512), siding_fn))
    cab = node('cabin', rt, (0, 4.0, 0))
    wall('cab_front', (-4, 0), (4, 0), cab, [(1.0, 3.2, .8, 2.0), (4.4, 6.4, 0, 2.3)], z1=3.2, m=sm, t=.2)
    for o in list(cab.children): uv_box(o, 2.0)
    box('cab_dark', (7.6, 3.4, 3.1), (0, 2.0, 1.6), mat('PB_Interior', 0x2a2018, 0, .9), cab)
    box('cab_roof', (8.8, 4.6, .15), (0, 1.8, 3.35), mat('PB_Roof', 0x3a3a3e, .3, .5), cab, rot=(.12, 0, 0))
    box('cab_win', (2.2, .02, 1.2), (-1.9, -.02, 1.4), mat('PB_WinGlass', 0x8aa0b0, 0, .05, alpha=.5), cab)
    inside = node('inside_light', cab)
    box('in_glow_w', (2.1, .02, 1.1), (-1.9, .15, 1.4), glow('PB_Inside', 0xffc880, 3), inside)
    box('in_glow_d', (1.9, .02, 2.2), (1.4, .15, 1.15), glow('PB_Inside', 0xffc880, 3), inside)
    sd = node('slide_door', cab, (1.0, -.05, 0))
    box('sd_glass', (1.0, .03, 2.25), (0, 0, 1.125), mat('PB_DoorGlass', 0xb8c8d0, 0, .05, alpha=.35), sd)
    box('sd_frame', (1.04, .05, .05), (0, 0, 2.25), M_satin(), sd)
    sign('pb_sign', ['KURO 펜션 · 별빛동'], 2.4, .4, (0, -.12, 2.8), (60, 40, 24), (255, 230, 170), cab, res=(1000, 166), emit=.6)
    # deck
    wd = mat('PB_Deck', 0xffffff, 0, .7, tex='wood_pine_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.6)
    uv_box(box('deck', (8, 4.5, .25), (0, 1.6, .125), wd, rt), 1.0)
    for q in range(3): box(f'deck_step{q}', (1.6, .35, .08), (2.6, -.8 - q * .35, .2 - q * .08), wd, rt)
    for x in (-4, -2, 0, 2, 4):
        if x != 2: box(f'rail_post{x}', (.08, .08, .9), (x, -.62, .7), wd, rt)
    stick('rail_top', (-4, -.62, 1.15), (1.6, -.62, 1.15), .04, wd, rt, 6)
    # picnic table
    pt = node('picnic', rt, (-1.2, 1.6, .25))
    box('pt_top', (2.0, .8, .06), (0, 0, .74), wd, pt)
    for sy in (-1, 1):
        box(f'pt_bench{sy}', (2.0, .3, .05), (0, sy * .65, .44), wd, pt)
        for sx in (-1, 1): stick(f'pt_leg{sx}{sy}', (sx * .8, sy * .7, 0), (sx * .8, sy * .1, .72), .03, wd, pt, 6)
    for q in range(4): cyl(f'soju{q}', .03, .2, (-.6 + q * .12, -.1, .77), mat('PB_Soju', 0x2aa060, 0, .05, transm=.6, alpha=.7), pt, 12)
    for q in range(6): cyl(f'pcup{q}', .03, .07, (-.2 + q * .15, .2 - (q % 2) * .3, .77), mat('PB_PaperCup', 0xf4f0e8, 0, .6), pt, 12)
    rbox('ssam_basket', (.3, .2, .08), (.6, .1, .81), mat('PB_Lettuce', 0x60a040, 0, .6), pt, .03)
    rbox('pt_plate', (.35, .25, .02), (.2, -.15, .78), mat('PB_Plate', 0xf4f4f0, 0, .3), pt, .01)
    # drum grill
    gr = node('grill', rt, (2.4, 2.4, .25))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'gr_leg{sx}{sy}', (sx * .35, sy * .2, 0), (sx * .3, sy * .15, .65), .02, M_blackmatte(), gr, 6)
    dm = mat('PB_Drum', 0x1a1a1a, .5, .5)
    box('gr_bottom', (.9, .5, .03), (0, 0, .62), dm, gr)
    for sy in (-1, 1): box(f'gr_side{sy}', (.9, .03, .3), (0, sy * .25, .76), dm, gr)
    for sx in (-1, 1): box(f'gr_end{sx}', (.03, .5, .3), (sx * .45, 0, .76), dm, gr)
    box('gr_ash', (.86, .46, .02), (0, 0, .64), mat('PB_Coal', 0x2a1a10, 0, .9), gr)
    lid = node('gr_lid', gr, (0, .25, .91), (-1.9, 0, 0))
    torus('gr_lid_s', .25, .012, (0, -.0, .0), dm, lid, 24, 4, rot=(0, PI / 2, 0), arc=PI)
    box('gr_lid_p', (.9, .5, .02), (0, -.25, 0), dm, lid)
    coals = node('coals', gr, (0, 0, .67))
    for q in range(26): sphere(f'coal{q}', .04, (rr.uniform(-.38, .38), rr.uniform(-.2, .2), rr.uniform(0, .05)), glow('PB_Ember', 0xff5a10, 6), coals, 8, 6, scale=(1, 1, .6))
    for q in range(10): stick(f'gr_bar{q}', (-.42, -.22 + q * .049, .9), (.42, -.22 + q * .049, .9), .004, M_satin(), gr, 4)
    meats = []
    for q in range(4):
        mn = node(f'meat{q}', gr, (-.27 + q * .18, 0, .915))
        rbox(f'meat{q}_s', (.14, .24, .025), (0, 0, 0), mat('PB_Pork', 0xb8604a, 0, .45, coat=.4, ntex='concrete_nrm.jpg', nstr=.6), mn, .008)
        meats.append(mn)
    stick('tongs', (.5, .1, .92), (.75, .2, .92), .008, M_chrome(), gr, 6)
    smoke = node('smoke', gr, (0, 0, 1.0)); puffs = []
    for q in range(12):
        p_ = node(f'smoke{q}', smoke, (rr.uniform(-.3, .3), rr.uniform(-.15, .15), 0)); sphere(f'smoke{q}_s', .04, (0, 0, 0), mat('PB_Smoke', 0x8a8e92, 0, 1, alpha=.12), p_, 10, 6); puffs.append(p_)
    # outdoor sink, cooler, firewood, chairs
    box('sink_stand', (.9, .5, .85), (3.4, 3.4, .25 + .425), mat('PB_SinkStand', 0xc8ccd0, .7, .35), rt)
    stick('sink_tap', (3.4, 3.6, 1.1), (3.4, 3.45, 1.3), .012, M_chrome(), rt, 6)
    rbox('cooler', (.6, .4, .4), (-3.4, 2.6, .45), mat('PB_Cooler', 0x2a6ad0, 0, .4, coat=.5), rt, .04)
    rbox('cooler_lid', (.62, .42, .06), (-3.4, 2.6, .68), mat('PB_CoolerLid', 0xf0f0f0, 0, .4), rt, .03)
    for i in range(4):
        for j in range(4 - i): cyl(f'log{i}{j}', .08, .6, (-4.8 + j * .17 + i * .085, 3.2, .3 + i * .14), mat('PB_Log', 0x8a6a48, 0, .8, ntex='concrete_nrm.jpg', nstr=1.2), rt, 10, rot=(PI / 2, 0, 0))
    for k, (x, y, rz) in enumerate(((.6, .8, .4), (1.0, 2.6, 2.8))):
        cg = node(f'pchair{k}', rt, (x, y, .25), (0, 0, rz))
        rbox(f'pc{k}_seat', (.44, .42, .04), (0, 0, .42), mat('PB_PChair', 0xf0f0f0, 0, .35, coat=.4), cg, .02)
        rbox(f'pc{k}_back', (.44, .04, .38), (0, .21, .66), mat('PB_PChair', 0xf0f0f0, 0, .35, coat=.4), cg, .02, rot=(-.15, 0, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'pc{k}_leg{sx}{sy}', (sx * .2, sy * .19, .42), (sx * .23, sy * .23, 0), .015, mat('PB_PChair', 0xf0f0f0, 0, .35), cg, 6)
    # picket fence along the front edge
    for q in range(40): box(f'picket{q}', (.08, .03, .8), (-7.8 + q * .4, -5.6, .4), mat('PB_Picket', 0xf0ece4, 0, .6), rt)
    stick('fence_rail', (-7.9, -5.62, .55), (7.9, -5.62, .55), .02, mat('PB_Picket', 0xf0ece4, 0, .6), rt, 4)
    # string lights zigzag over the deck
    lights = node('lights', rt)
    poles = [(-4, -.6), (4, -.6), (-4, 3.8), (4, 3.8)]
    for k, (x, y) in enumerate(poles[:2]): stick(f'sl_pole{k}', (x, y, .25), (x, y, 2.9), .04, M_blackmatte(), rt, 6)
    bulbs = []
    runs = [((-4, -.6, 2.85), (4, 3.7, 2.9)), ((4, -.6, 2.85), (-4, 3.7, 2.9)), ((-4, -.6, 2.85), (4, -.6, 2.85))]
    for ri, (a, b) in enumerate(runs):
        n = 16
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - .45 * math.sin(t * PI)) for t in [i / n for i in range(n + 1)]]
        for i in range(n):
            stick(f'sl_wire{ri}_{i}', pts[i], pts[i + 1], .004, M_blackmatte(), rt, 4)
            bn = node(f'bulb{ri}_{i}', lights, (pts[i][0], pts[i][1], pts[i][2] - .06))
            sphere(f'bulb{ri}_{i}_s', .035, (0, 0, 0), glow('PB_Bulb', 0xffd890, 25), bn, 8, 6, scale=(1, 1, 1.3)); bulbs.append(bn)
    lamp = node('lamp', lights)
    box('porch_lamp', (.2, .1, .25), (2.6, 3.88, 2.4), glow('PB_Porch', 0xffd8a0, 10), lamp)
    lights.scale = OFF; inside.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(inside, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, bn in enumerate(bulbs):
        ph = rr.uniform(0, 6)
        clip(bn, 'twinkle', 'scale', [(t, ((.75 + .25 * math.sin(t * 4 + ph)),) * 3) for t in [i / 5 for i in range(21)]])
    clip(coals, 'grill', 'scale', [(t, (1, 1, .8 + .4 * abs(math.sin(t * 3)))) for t in [i / 8 for i in range(33)]])
    for k, mn in enumerate(meats):
        t0 = .6 + k * .5
        clip(mn, 'grill', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .2, (0, PI / 2, 0)), (t0 + .4, (0, PI, 0)), (D_, (0, PI, 0))])
        clip(mn, 'grill', 'location', [(0, tuple(mn.location)), (t0, tuple(mn.location)), (t0 + .2, (mn.location.x, mn.location.y, mn.location.z + .08)), (t0 + .4, tuple(mn.location)), (D_, tuple(mn.location))])
    for p_ in puffs:
        t0 = rr.uniform(0, 2.2); p0 = tuple(p_.location)
        clip(p_, 'grill', 'scale', [(0, OFF), (t0, OFF), (t0 + .1, (1, 1, 1)), (t0 + 1.7, (2.6, 2.6, 2.2)), (t0 + 1.8, OFF), (D_, OFF2)])
        clip(p_, 'grill', 'location', [(0, p0), (t0, p0), (t0 + 1.8, (p0[0] + .3, p0[1] - .2, 1.6)), (D_, (p0[0] + .3, p0[1] - .2, 1.6))])
        p_.scale = OFF
    clip(sd, 'door', 'location', [(0, (1.0, -.05, 0)), (.5, (1.0, -.05, 0)), (1.6, (2.0, -.1, 0)), (2.8, (2.0, -.1, 0)), (D_, (1.0, -.05, 0))])
    return rt

for f in (tarot_cafe, pension_bbq): f.keep_origin = True
ASSETS = {'ka_set_tarot_cafe': tarot_cafe, 'ka_set_pension_bbq': pension_bbq}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
