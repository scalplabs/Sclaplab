"""Sets: a Japanese-style ramen counter shop, and a white-water rafting river.
ka_set_ramen_shop: KURO 라멘 (8 x 6 m): an L-shaped wooden counter with ten stools facing an open kitchen, big stock
  pots steaming on burners, a noodle boiler with baskets, bowls with chashu, egg and nori, a ticket vending machine,
  a noren curtain at the door, paper lanterns, a menu board of wooden tags and a water jug at each seat.  Clips:
  'illuminate', 'steam' (the pots steam), 'noren' (the door curtain sways), 'lanterns', 'baskets' (the noodle
  baskets lift and shake).
ka_set_rafting: KURO 래프팅 (40 x 16 m): a rocky gorge with a fast river, white rapids around boulders, two
  inflatable rafts with paddlers' seats and paddles, a pebble beach launch with a guide hut, life-jacket rack and
  pine-covered cliffs.  Clips: 'illuminate', 'rafts' (the rafts ride down the rapids and bob), 'paddles' (the
  paddles stroke), 'water' (the river flows), 'foam' (the rapids churn).
All names fictional.  run: python3 a_set_ramenshop_rafting.py [name ...]"""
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

def tags_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(60, 40, 24))
    f = ImageFont.truetype(FK, 34)
    items = [('돈코츠', '9,500'), ('쇼유', '9,000'), ('미소', '9,500'), ('탄탄멘', '10,500'), ('츠케멘', '11,000'), ('차슈동', '5,000'), ('교자', '4,500'), ('맥주', '5,000')]
    n = len(items); w = W / n
    for i, (a, b) in enumerate(items):
        x0 = i * w + 6
        d.rectangle([x0, 10, x0 + w - 12, H_ - 10], fill=(214, 190, 150), outline=(120, 90, 60), width=3)
        for j, ch in enumerate(a): d.text((x0 + (w - 12) / 2, 50 + j * 40), ch, fill=(30, 20, 14), font=f, anchor='mm')
        d.text((x0 + (w - 12) / 2, H_ - 40), b, fill=(160, 30, 20), font=ImageFont.truetype(FK, 22), anchor='mm')

def ramen_bowl(name, parent, loc, rr):
    g = node(name, parent, loc)
    lathe(f'{name}_b', [(.0, 0), (.05, 0), (.1, .035), (.11, .075)], (0, 0, 0), mat('RMN_Bowl', 0x1a1a1c, .1, .2, coat=.8), g, 20, close_top=False)
    cyl(f'{name}_soup', .1, .005, (0, 0, .062), mat('RMN_Soup', 0xd8b070, 0, .2, coat=1), g, 20)
    for k in range(2): box(f'{name}_cs{k}', (.07, .05, .01), (-.03 + k * .05, .03, .068), mat('RMN_Chashu', 0xb87850, 0, .5), g, rot=(0, 0, k * .4))
    sphere(f'{name}_egg', .022, (.045, -.03, .068), mat('RMN_Egg', 0xf0b040, 0, .3), g, 10, 6, scale=(1, 1.3, .7))
    box(f'{name}_nori', (.06, .005, .07), (-.06, -.05, .09), mat('RMN_Nori', 0x10180e, 0, .6), g, rot=(.3, 0, .3))
    for k in range(5): box(f'{name}_neg{k}', (.012, .012, .003), (rr.uniform(-.04, .04), rr.uniform(-.04, .02), .068), mat('RMN_Negi', 0x5aa83a, 0, .5), g)
    return g

def ramen_shop(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.8
    rr = random.Random(2351)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('RMN_Floor', 0xffffff, 0, .5, tex=_tex('rmn_floor.jpg', (512, 512), tile_tex((70, 64, 58), (40, 36, 32), 8))), rt), 1.0)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), M_walnut(), rt)
    wm = mat('RMN_Wall', 0xe8dcc4, 0, .85)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(.5, 1.6, 0, 2.2), (2.2, 5.0, .9, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('shoji', (2.8, .03, 1.3), (-.4, Y0, 1.55), mat('RMN_Shoji', 0xf4ecd8, 0, .9, alpha=.85), rt)
    for k in range(7): box(f'shoji_v{k}', (.03, .05, 1.3), (-1.8 + k * .466, Y0, 1.55), M_walnut(), rt)
    for k in range(4): box(f'shoji_h{k}', (2.8, .05, .03), (-.4, Y0, .9 + k * .43), M_walnut(), rt)
    noren = node('noren', rt, (-2.95, Y0 - .02, 2.2))
    for k in range(3):
        box(f'nr{k}', (.34, .01, .7), (-.36 + k * .36, 0, -.35), mat('RMN_Noren', 0x1a2a4a, 0, .9), noren)
    sign('noren_txt', ['KURO 라멘'], 1.0, .3, (0, -.01, -.2), (26, 42, 74), (250, 250, 250), noren, fs=80, emit=0, res=(400, 120))
    # kitchen along north, counter in front at y = .6 running x -3..2.6, then turning south along x = 2.6
    kt = node('kitchen', rt, (0, 2.2, 0))
    box('kt_line', (7, .9, .9), (-.4, 0, .45), mat('RMN_Steel', 0xc8ccd0, .8, .25), kt)
    box('kt_hood', (7, 1.0, .5), (-.4, .2, 2.4), mat('RMN_Steel', 0xc8ccd0, .8, .25), kt)
    steams = []
    for k in range(3):
        x = -3 + k * 1.1
        cyl(f'burner{k}', .22, .05, (x, 0, .9), M_blackmatte(), kt, 16)
        lathe(f'pot{k}', [(.0, 0), (.25, 0), (.25, .55), (.27, .57)], (x, 0, .95), mat('RMN_Pot', 0xb8bcc0, .9, .3), kt, 20, close_top=False)
        cyl(f'stock{k}', .24, .005, (x, 0, 1.45), mat('RMN_Stock', 0xc89a5a, 0, .2, coat=1), kt, 20)
        sm = node(f'steam{k}', kt, (x, 0, 1.55))
        for j in range(8): sphere(f'st{k}_{j}', .07 + j * .03, (rr.uniform(-.1, .1), rr.uniform(-.1, .1), j * .12), mat('RMN_Steam', 0xf0f0f0, 0, .9, alpha=.15), sm, 6, 4)
        steams.append(sm)
    box('boiler', (1.0, .7, .2), (.9, 0, .95), mat('RMN_Steel', 0xc8ccd0, .8, .25), kt)
    baskets = []
    for k in range(4):
        bk = node(f'basket{k}', kt, (.6 + (k % 2) * .4, -.15 + (k // 2) * .3, 1.08))
        lathe(f'bk{k}_m', [(.0, -.15), (.07, -.15), (.07, 0)], (0, 0, 0), mat('RMN_Mesh', 0x9a9a9a, .8, .4, alpha=.7), bk, 12, close_top=False)
        stick(f'bk{k}_h', (0, -.07, 0), (0, -.35, .25), .01, M_walnut(), bk, 5)
        baskets.append(bk)
    for k in range(8): ramen_bowl(f'pass{k}', kt, (1.7 + (k % 4) * .25, -.2 + (k // 4) * .3, .9), rr)
    plane_uv('tags', 5.6, 1.0, (-.4, Y1 - .09, 2.0), mat('RMN_Tags', 0xffffff, 0, .6, tex=_tex('rmn_tags.jpg', (960, 300), tags_fn)), rt)
    # counter
    cm = mat('RMN_Hinoki', 0xd8b888, 0, .4, coat=.4)
    box('ct_top', (5.8, .55, .06), (-.3, .9, 1.05), cm, rt)
    box('ct_front', (5.8, .06, 1.02), (-.3, .62, .51), M_walnut(), rt)
    box('ct_side_top', (.55, 2.4, .06), (2.85, -.3, 1.05), cm, rt)
    box('ct_side_front', (.06, 2.4, 1.02), (2.57, -.3, .51), M_walnut(), rt)
    seats = [(-3.0 + k * .62, .25, 0) for k in range(9)] + [(2.2, -.6, -PI / 2)]
    for k, (x, y, rz) in enumerate(seats):
        sg = node(f'seat{k}', rt, (x, y, 0), (0, 0, rz))
        cyl(f'stool{k}_s', .16, .06, (0, 0, .68), mat('RMN_Red', 0xa82a22, 0, .5, coat=.4), sg, 16)
        stick(f'stool{k}_p', (0, 0, 0), (0, 0, .68), .03, M_satin(), sg, 6)
        cyl(f'stool{k}_b', .18, .02, (0, 0, 0), M_satin(), sg, 16)
        if k % 2 == 0: ramen_bowl(f'bowl{k}', sg, (0, .6, 1.08), rr)
        lathe(f'cup{k}', [(.0, 0), (.03, 0), (.035, .08)], (.15, .7, 1.08), mat('RMN_Cup', 0xd8e4e8, 0, .05, alpha=.5), sg, 10, close_top=False)
        for c in (-1, 1): stick(f'chop{k}{c}', (-.18 + c * .006, .45, 1.09), (-.18 + c * .006, .7, 1.09), .003, M_walnut(), sg, 3)
    tv = node('ticketvend', rt, (X0 + .35, -1.8, 0), (0, 0, PI / 2))
    rbox('tv_b', (.7, .5, 1.7), (0, 0, .85), mat('RMN_Vend', 0xe8e4dc, .2, .4), tv, .04)
    for k in range(12): box(f'tv_btn{k}', (.12, .02, .07), (-.24 + (k % 4) * .16, -.26, 1.1 + (k // 4) * .12), glow('RMN_Btn', (0xfff0c0, 0xffc0a0)[k % 2], 2), tv)
    lanterns = []
    for k in range(5):
        lg = node(f'lantern{k}', rt, (-3 + k * 1.4, -.6, H))
        stick(f'ln{k}_c', (0, 0, 0), (0, 0, -.35), .004, M_blackmatte(), lg, 3)
        sphere(f'ln{k}_b', .18, (0, 0, -.6), glow('RMN_Lantern', 0xffc890, 6), lg, 14, 10, scale=(1, 1, 1.3))
        for z in (-.36, -.84): cyl(f'ln{k}_r{z}', .08, .03, (0, 0, z - .015), M_blackmatte(), lg, 10)
        lanterns.append(lg)
    lights = node('lights', rt)
    for k in range(4): box(f'kl{k}', (1.2, .2, .03), (-3 + k * 1.8, 2.2, 2.14), glow('RMN_KL', 0xfff4e0, 14), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, sm in enumerate(steams): clip(sm, 'steam', 'scale', [(t / 10, (1 + .2 * math.sin(t / 10 * 2 + i), 1 + .2 * math.cos(t / 10 * 1.7 + i), 1 + .25 * math.sin(t / 10 * 1.3 + i))) for t in range(61)])
    clip(noren, 'noren', 'rotation_euler', [(t / 10, (.08 * math.sin(t / 10 * 1.6), 0, 0)) for t in range(61)])
    for i, lg in enumerate(lanterns): clip(lg, 'lanterns', 'rotation_euler', [(t / 10, (.04 * math.sin(t / 10 * 1.2 + i), .03 * math.sin(t / 10 * 1.7 + i), 0)) for t in range(61)])
    for i, bk in enumerate(baskets):
        x0, y0, z0 = bk.location
        clip(bk, 'baskets', 'location', [(0, (x0, y0, z0)), (1.0 + i * .2, (x0, y0, z0)), (1.3 + i * .2, (x0, y0, z0 + .25)), (1.4 + i * .2, (x0, y0, z0 + .15)), (1.5 + i * .2, (x0, y0, z0 + .25)), (1.6 + i * .2, (x0, y0, z0 + .15)), (1.7 + i * .2, (x0, y0, z0 + .25)), (D_, (x0, y0, z0 + .25))])
    return rt

def river_fn(im, d):
    W, H_ = im.size; rr = random.Random(2352); d.rectangle([0, 0, W, H_], fill=(46, 110, 104))
    for k in range(1500):
        x = rr.randint(0, W); y = rr.randint(0, H_); l = rr.randint(10, 60)
        d.line([(x, y), (x, y + l)], fill=rr.choice([(70, 140, 130), (34, 90, 86), (200, 230, 226), (120, 180, 170)]), width=rr.randint(1, 3))

def raft(name, parent, col):
    g = node(name, parent)
    rm = mat(f'RFT_Raft{col:06x}', col, 0, .35, coat=.5)
    for sx in (-1, 1): stick(f'{name}_tube{sx}', (sx * .75, -1.6, .3), (sx * .75, 1.6, .3), .3, rm, g, 14)
    for sy in (-1, 1): torus(f'{name}_end{sy}', .75, .3, (0, sy * 1.6, .3), rm, g, 20, 10, rot=(0, 0, 0), arc=PI, a0=0 if sy > 0 else PI)
    box(f'{name}_floor', (1.4, 3.2, .1), (0, 0, .1), mat('RFT_Floor', 0x2a2a30, 0, .6), g)
    for k in range(3): stick(f'{name}_thwart{k}', (-.6, -1.0 + k * 1.0, .35), (.6, -1.0 + k * 1.0, .35), .17, rm, g, 10)
    paddles = []
    for k in range(4):
        sx = (-1, 1)[k % 2]; y = -1.2 + (k // 2) * 1.4
        pd = node(f'{name}_pad{k}', g, (sx * .85, y, .9))
        stick(f'{name}_shaft{k}', (0, 0, .5), (sx * .3, 0, -.9), .02, mat('RFT_Shaft', 0x1a1a1c, .3, .5), pd, 6)
        box(f'{name}_blade{k}', (.05, .18, .45), (sx * .32, 0, -1.05), mat('RFT_Blade', 0xf0d020, 0, .5), pd, rot=(0, -sx * .32, 0))
        sphere(f'{name}_pax{k}', .17, (-sx * .1, 0, .15), mat('RFT_Vest', 0xf07a10, 0, .5), pd, 10, 8, scale=(1, .8, 1.4))
        sphere(f'{name}_helm{k}', .12, (-sx * .1, 0, .55), mat('RFT_Helm', (0xe82a2a, 0x2a6ae8)[k % 2], 0, .3, coat=.8), pd, 10, 8)
        paddles.append((pd, sx))
    return g, paddles

def rafting(rt):
    rr = random.Random(2353)
    uv_box(box('bed', (90, 40, .1), (0, 0, -1.25), mat('RFT_Bed', 0x3a3a30, 0, .9), rt), 4.0)
    water = node('water', rt)
    plane_uv('river', 14, 120, (0, 0, -.2), mat('RFT_Water', 0xffffff, 0, .22, tex=_tex('rft_river.jpg', (256, 1024), river_fn), coat=.3), water, rot=(-PI / 2, 0, PI / 2))
    for sy in (-1, 1):
        for k in range(18):
            x = -42 + k * 5 + rr.uniform(-1, 1)
            rbox(f'cliff{sy}{k}', (rr.uniform(6, 9), rr.uniform(5, 8), rr.uniform(8, 18)), (x, sy * (11 + rr.uniform(0, 2)), 0), mat('RFT_Rock', 0x4a463e, 0, .9), rt, 1.2)
            for j in range(3):
                h = rr.uniform(4, 7)
                lathe(f'pine{sy}{k}{j}', [(1.0, 0), (.6, h * .5), (0, h)], (x + rr.uniform(-2.5, 2.5), sy * (12 + rr.uniform(-1, 2)), rr.uniform(8, 17)), mat('RFT_Pine', 0x2a4a2a, 0, .85), rt, 8)
    for sy in (-1, 1):
        for k in range(30): sphere(f'bank{sy}{k}', rr.uniform(.6, 1.4), (-44 + k * 3, sy * rr.uniform(7, 8.5), -.3), mat('RFT_Bank', 0x6a665c, 0, .85), rt, 10, 6, scale=(1.3, 1, .6))
    foams = []
    for k in range(12):
        x = -30 + k * 5 + rr.uniform(-1, 1); y = rr.uniform(-4.5, 4.5)
        sphere(f'boulder{k}', rr.uniform(.7, 1.3), (x, y, -.4), mat('RFT_Boulder', 0x5a5650, 0, .7, coat=.5), rt, 12, 8, scale=(1.3, 1, .7))
        fm = node(f'foam{k}', rt, (x - 1.0, y, -.15))
        for j in range(7): sphere(f'fm{k}{j}', rr.uniform(.2, .5), (rr.uniform(-1.2, .3), rr.uniform(-.8, .8), 0), mat('RFT_Foam', 0xf4f8f8, 0, .6, alpha=.85), fm, 8, 4, scale=(1.5, 1, .35))
        foams.append(fm)
    # launch beach on the south bank at x = -32
    box('beach', (10, 4, .3), (-34, -6.5, -.1), mat('RFT_Pebble', 0xb8b0a0, 0, .9), rt)
    hut = node('hut', rt, (-36, -8.5, 0))
    box('hut_b', (4, 2.6, 2.6), (0, 0, 1.3), mat('RFT_Hut', 0x8a6a42, 0, .8), hut)
    lathe('hut_r', [(3.0, 0), (.1, 1.2)], (0, 0, 2.6), mat('RFT_HutRoof', 0x2a5a8a, 0, .6), hut, 4).rotation_euler = (0, 0, PI / 4)
    sign('hut_sign', ['KURO 래프팅', '안전장비 필수'], 2.6, .6, (0, 1.32, 2.2), (240, 240, 230), (30, 80, 150), hut, rot=(0, 0, PI), fs=60, emit=.1, res=(700, 160))
    jr = node('jacketrack', rt, (-31, -7.2, 0))
    stick('jr_bar', (-1.2, 0, 1.6), (1.2, 0, 1.6), .03, M_satin(), jr, 6)
    for sx in (-1, 1): stick(f'jr_post{sx}', (sx * 1.2, 0, 0), (sx * 1.2, 0, 1.6), .04, M_satin(), jr, 6)
    for k in range(8): rbox(f'jacket{k}', (.25, .1, .5), (-1.0 + k * .28, 0, 1.3), mat('RFT_Vest', 0xf07a10, 0, .5), jr, .04)
    for k in range(4): box(f'beached_pad{k}', (.06, 1.5, .04), (-33 + k * .3, -5.8, .1), mat('RFT_Blade', 0xf0d020, 0, .5), rt, rot=(0, 0, .2))
    rafts = []; strokes = []
    for k, col in enumerate((0xe8302a, 0x2a6ae8)):
        g, pads = raft(f'raft{k}', rt, col)
        rafts.append((g, k)); strokes += pads
    lights = node('lights', rt)
    sphere('sun', 3, (20, 60, 40), glow('RFT_Sun', 0xfff0d8, 3), lights, 10, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for g, k in rafts:
        keys = []; rots = []
        for t in range(61):
            tt = t / 10; x = -26 + k * -6 + tt * 4.0; y = (1.5 - k * 3) + 1.4 * math.sin(tt * .9 + k)
            keys.append((tt, (x, y, -.05 + .12 * math.sin(tt * 4 + k))))
            rots.append((tt, (.06 * math.sin(tt * 3.3 + k), .08 * math.sin(tt * 2.7 + k), PI / 2 + .25 * math.cos(tt * .9 + k))))
        clip(g, 'rafts', 'location', keys); clip(g, 'rafts', 'rotation_euler', rots)
        g.location = keys[0][1]; g.rotation_euler = rots[0][1]
    for pd, sx in strokes: clip(pd, 'paddles', 'rotation_euler', [(t / 20, (.7 * math.sin(t / 20 * 5), 0, 0)) for t in range(121)])
    clip(water, 'water', 'location', [(0, (0, 0, 0)), (D_, (12, 0, 0))], linear=True)
    for i, fm in enumerate(foams): clip(fm, 'foam', 'scale', [(t / 10, (1 + .15 * math.sin(t / 10 * 7 + i), 1 + .1 * math.cos(t / 10 * 6 + i), 1 + .4 * math.sin(t / 10 * 9 + i))) for t in range(61)])
    return rt

for f in (ramen_shop, rafting): f.keep_origin = True
ASSETS = {'ka_set_ramen_shop': ramen_shop, 'ka_set_rafting': rafting}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
