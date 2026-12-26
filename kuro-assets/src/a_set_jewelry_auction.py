"""Walk-in sets: a high-end jewellery boutique, and an art auction hall.
ka_set_jewelry: KURO JEWELRY flagship (about 9 x 7 m): marble floor, glass display counters with velvet trays of rings,
  necklaces and pendants with clear gems, a back wall of lit niches, a crystal chandelier, a consultation table with
  a loupe and ring sizer, mirrors and a gold logo.  Clips: 'illuminate', 'case' (a counter's glass lid lifts),
  'sparkle' (the gems glint).
ka_set_auction: KURO 옥션 hall (about 14 x 10 m): rows of chairs with numbered paddles, an auctioneer's rostrum with a
  gavel, a painting on an easel under a spot, a screen with the lot and bid in won, a phone-bidding desk with staff
  phones, carpet and wall sconces.  Clips: 'illuminate', 'gavel' (the gavel strikes), 'price' (the bid on screen
  goes up).
All names fictional (KURO).  run: python3 a_set_jewelry_auction.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def M_gold(): return mat('JW_Gold', 0xe8c060, 1, .15)
def M_plat(): return mat('JW_Plat', 0xe8eaee, 1, .12)
def M_gem(): return mat('JW_Gem', 0xffffff, 0, 0, transm=1, coat=1)

def jewel_tray(name, parent, loc, seed):
    g = node(name, parent, loc); r = random.Random(seed)
    box(f'{name}_velvet', (.5, .32, .03), (0, 0, .015), mat('JW_Velvet', 0x1a1430, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=.8), g)
    gems = []
    for q in range(6):
        x, y = -.18 + (q % 3) * .18, -.07 + (q // 3) * .14
        kind = r.randrange(3)
        if kind == 0:
            torus(f'{name}_ring{q}', .018, .0035, (x, y, .05), M_gold() if r.random() < .5 else M_plat(), g, 20, 6, rot=(PI / 2, 0, 0))
            gems.append(sphere(f'{name}_gem{q}', .007, (x, y, .072), M_gem(), g, 10, 6))
        elif kind == 1:
            for i in range(14):
                a = i / 13 * PI
                sphere(f'{name}_neck{q}_{i}', .003, (x + .06 * math.cos(a), y - .05 + .05 * math.sin(a), .032), M_gold(), g, 6, 4)
            gems.append(sphere(f'{name}_pend{q}', .01, (x, y - .055, .034), M_gem(), g, 10, 6))
        else:
            rbox(f'{name}_box{q}', (.06, .06, .04), (x, y, .05), mat('JW_Box', 0x0a0a0c, 0, .5), g, .008)
            torus(f'{name}_bring{q}', .012, .003, (x, y, .085), M_plat(), g, 16, 6, rot=(PI / 2, 0, 0))
            gems.append(sphere(f'{name}_bgem{q}', .009, (x, y, .1), M_gem(), g, 10, 6))
    return g, gems

def jewelry(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.4
    box('floor', (9, 7, .04), (0, 0, -.02), mat('JW_Marble', 0xf2efe8, 0, .1, coat=1, ntex='concrete_nrm.jpg', nstr=.2), rt)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('JW_Ceil', 0xf4f2ec, 0, .7), rt)
    wm = mat('JW_Wall', 0x2a2420, 0, .5)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(3.8, 5.2, 0, 2.6)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    # counters (U shape)
    all_gems = []; lid = None
    for k, (loc, rz) in enumerate((((-2.6, .5, 0), PI / 2), ((0, 1.6, 0), 0), ((2.6, .5, 0), -PI / 2))):
        ct = node(f'counter{k}', rt, loc, (0, 0, rz))
        box(f'ct{k}_base', (2.4, .6, .85), (0, 0, .425), mat('JW_Base', 0x1a1614, 0, .3, coat=.8), ct)
        box(f'ct{k}_trim', (2.42, .62, .03), (0, 0, .85), M_gold(), ct)
        box(f'ct{k}_floor', (2.3, .5, .02), (0, 0, .87), mat('JW_Velvet', 0x1a1430, 0, .95), ct)
        for q in range(4):
            g, gems = jewel_tray(f'tray{k}_{q}', ct, (-.85 + q * .57, 0, .88), k * 10 + q); all_gems += gems
        for sx in (-1, 1): box(f'ct{k}_gside{sx}', (.01, .5, .28), (sx * 1.15, 0, 1.02), mat('JW_Glass', 0xffffff, 0, .01, transm=1, alpha=.15), ct)
        box(f'ct{k}_gfront', (2.3, .01, .28), (0, -.25, 1.02), mat('JW_Glass', 0xffffff, 0, .01, transm=1, alpha=.15), ct)
        lp = node(f'ct{k}_lid', ct, (0, .25, 1.16))
        box(f'ct{k}_gtop', (2.3, .5, .01), (0, -.25, 0), mat('JW_Glass', 0xffffff, 0, .01, transm=1, alpha=.15), lp)
        if k == 1: lid = lp
        box(f'ct{k}_led', (2.3, .02, .01), (0, .2, 1.15), glow('JW_LED', 0xfff8ee, 12), ct)
    # back wall niches
    for q in range(5):
        x = -3.0 + q * 1.5
        box(f'niche{q}', (.8, .05, .8), (x, Y1 - .1, 1.9), mat('JW_NicheBack', 0x3a302a, 0, .6), rt)
        box(f'niche_glow{q}', (.7, .02, .02), (x, Y1 - .15, 2.27), glow('JW_NicheLED', 0xfff0d8, 14), rt)
        bust = node(f'bust{q}', rt, (x, Y1 - .3, 1.5))
        lathe(f'bust{q}_neck', [(0, 0), (.1, 0), (.08, .08), (.05, .3), (.12, .36), (0, .38)], (0, 0, 0), mat('JW_Bust', 0x1a1a1c, 0, .3, coat=.5), bust, 18)
        for i in range(18):
            a = i / 17 * PI
            sphere(f'bust{q}_n{i}', .006, (.09 * math.cos(a), -.04 - .05 * math.sin(a), .3 - .06 * math.sin(a)), M_gold() if q % 2 else M_plat(), bust, 6, 4)
        all_gems.append(sphere(f'bust{q}_gem', .016, (0, -.1, .23), M_gem(), bust, 12, 8))
    sign('jw_logo', ['KURO JEWELRY'], 3.0, .5, (0, Y1 - .1, 2.9), (42, 36, 32), (232, 196, 110), rt, res=(1200, 200), emit=2)
    # consultation table
    tb = node('consult', rt, (0, -1.6, 0))
    cyl('tb_top', .55, .04, (0, 0, .74), mat('JW_Marble', 0xf2efe8, 0, .1, coat=1), tb, 32)
    stick('tb_leg', (0, 0, 0), (0, 0, .72), .05, M_gold(), tb, 12)
    box('tb_tray', (.3, .2, .02), (0, .1, .77), mat('JW_Velvet', 0x1a1430, 0, .95), tb)
    torus('tb_ring', .02, .004, (0, .1, .795), M_plat(), tb, 20, 6, rot=(PI / 2, 0, 0))
    all_gems.append(sphere('tb_gem', .01, (0, .1, .82), M_gem(), tb, 12, 8))
    cyl('tb_loupe', .015, .025, (.15, -.1, .775), M_blackmatte(), tb, 12)
    for k, a in enumerate((PI / 2 + .5, -PI / 2 - .5)):
        exec_chair(f'jw_chair{k}', tb, (.8 * math.cos(a + PI / 2), .8 * math.sin(a + PI / 2), 0), a, 0x6a4020, 1.0)
    box('mirror', (.6, .02, 1.6), (X0 + .09, -1.8, 1.3), mat('JW_Mirror', 0xffffff, 1, .03), rt, rot=(0, 0, PI / 2))
    # chandelier
    ch = node('chandelier', rt, (0, -.2, H - .6))
    stick('ch_rod', (0, -.2, H), (0, -.2, H - .4), .01, M_gold(), rt, 6)
    torus('ch_ring', .5, .015, (0, 0, 0), M_gold(), ch, 32, 6)
    torus('ch_ring2', .3, .012, (0, 0, -.2), M_gold(), ch, 24, 6)
    lights = node('lights', rt)
    for q in range(24):
        a = q / 24 * 2 * PI; rr = .5 if q % 2 else .3; zz = 0 if q % 2 else -.2
        for j in range(3): sphere(f'ch_crys{q}_{j}', .015, (rr * math.cos(a), rr * math.sin(a), zz - .05 - j * .05), M_gem(), ch, 6, 4)
        if q % 3 == 0: sphere(f'ch_bulb{q}', .025, (rr * math.cos(a), rr * math.sin(a), zz + .03), glow('JW_Bulb', 0xfff0d0, 40), lights, 8, 6)
    for x in (-3, -1.5, 1.5, 3):
        for y in (-2, .5, 2): cyl(f'dl{x}{y}', .06, .02, (x, y, H - .01), glow('JW_Down', 0xfff4e4, 120), lights, 12)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lid, 'case', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.0, (-1.2, 0, 0)), (D_, (-1.2, 0, 0))])
    for q, gm in enumerate(all_gems):
        s0 = tuple(gm.scale)
        clip(gm, 'sparkle', 'scale', [(t, tuple(v * (1 + .35 * max(0, math.sin(t * 6 + q * 1.7)) ** 8) for v in s0)) for t in [i / 8 for i in range(33)]])
    return rt

def art_tex(im, d):
    W, H_ = im.size; r = random.Random(42)
    d.rectangle([0, 0, W, H_], fill=(232, 222, 200))
    for q in range(26):
        c = r.choice([(200, 40, 40), (30, 60, 140), (240, 190, 40), (20, 20, 20), (60, 130, 90), (230, 230, 220)])
        if q % 3 == 0:
            xa, xb = sorted((r.uniform(0, W), r.uniform(0, W))); ya, yb = sorted((r.uniform(0, H_), r.uniform(0, H_))); d.rectangle([xa, ya, xb, yb], fill=c)
        elif q % 3 == 1: x, y, s = r.uniform(0, W), r.uniform(0, H_), r.uniform(30, 160); d.ellipse([x - s, y - s, x + s, y + s], fill=c)
        else: d.line([(r.uniform(0, W), r.uniform(0, H_)), (r.uniform(0, W), r.uniform(0, H_))], fill=c, width=int(r.uniform(6, 26)))

def lot_tex(bid):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 14, 18))
        d.text((40, 40), 'LOT 27', font=ImageFont.truetype(FB, 54), fill=(232, 196, 110))
        d.text((40, 120), '무제 (Untitled), 1998', font=ImageFont.truetype(FK, 44), fill=(230, 230, 230))
        d.text((40, 200), '현재 호가', font=ImageFont.truetype(FK, 40), fill=(170, 170, 170))
        d.text((W - 40, 320), bid, font=ImageFont.truetype(FK, 96), fill=(255, 255, 255), anchor='rm')
    return fn

def auction(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 4.2
    box('floor', (14, 10, .04), (0, 0, -.02), mat('AU_Carpet', 0x3a1a20, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('AU_Ceil', 0x1e1c1a, 0, .8), rt)
    wm = mat('AU_Wall', 0x2e3a36, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(6.2, 7.8, 0, 2.6)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('stage', (8, 3.0, .3), (0, Y1 - 1.6, .15), mat('AU_Stage', 0x2a1e18, 0, .4, coat=.5), rt)
    rs = node('rostrum', rt, (2.2, Y1 - 1.4, .3))
    rbox('rs_body', (1.0, .6, 1.15), (0, 0, .575), M_walnut(), rs, .03)
    box('rs_top', (1.1, .7, .04), (0, 0, 1.17), M_walnut(), rs, rot=(.25, 0, 0))
    sign('au_rostrum', ['KURO 옥션'], .8, .2, (0, -.31, .85), (60, 40, 24), (232, 196, 110), rs, res=(500, 125), emit=0)
    gv = node('gavel', rs, (.3, -.05, 1.22))
    stick('gv_handle', (0, 0, 0), (.2, -.05, .03), .008, M_walnut(), gv, 6)
    cyl('gv_head', .025, .1, (0, 0, .0), M_walnut(), gv, 12, rot=(PI / 2, 0, 0))
    cyl('rs_block', .05, .02, (.05, -.1, 1.2), M_walnut(), rs, 16)
    stick('rs_mic', (-.3, 0, 1.2), (-.35, -.25, 1.45), .006, M_blackmatte(), rs, 6)
    ez = node('easel', rt, (-1.8, Y1 - 1.6, .3))
    for sx in (-1, 1): stick(f'ez_leg{sx}', (sx * .5, -.2, 0), (sx * .1, 0, 2.2), .025, M_walnut(), ez, 6)
    stick('ez_back', (0, .5, 0), (0, 0, 2.0), .025, M_walnut(), ez, 6)
    box('ez_ledge', (1.4, .1, .04), (0, -.08, .8), M_walnut(), ez)
    box('ez_frame', (1.5, .06, 1.15), (0, -.1, 1.42), M_gold(), ez)
    plane_uv('ez_art', 1.36, 1.0, (0, -.135, 1.42), mat('AU_Art', 0xffffff, 0, .8, tex=_tex('au_art.jpg', (680, 500), art_tex)), ez)
    scr = node('screen', rt, (-4.8, Y1 - .12, 0))
    box('scr_frame', (3.2, .06, 1.9), (0, 0, 2.6), M_blackmatte(), scr)
    pa = node('price_a', scr); pb = node('price_b', scr)
    plane_uv('scr_a', 3.0, 1.7, (0, -.035, 2.6), mat('AU_ScrA', 0xffffff, 0, .4, emit_tex=_tex('au_lot_a.jpg', (900, 510), lot_tex('8억 5천만 원')), emit_s=2.5, tex='au_lot_a.jpg'), pa)
    plane_uv('scr_b', 3.0, 1.7, (0, -.036, 2.6), mat('AU_ScrB', 0xffffff, 0, .4, emit_tex=_tex('au_lot_b.jpg', (900, 510), lot_tex('9억 원')), emit_s=2.5, tex='au_lot_b.jpg'), pb)
    pb.scale = OFF
    # chairs with paddles
    for row in range(5):
        for q in range(10):
            x = -4.9 + q * 1.0 + (.6 if q >= 5 else 0) - .3
            y = -.2 - row * .95
            c = node(f'chair{row}_{q}', rt, (x, y, 0))
            rbox(f'c{row}_{q}_seat', (.46, .44, .06), (0, 0, .46), mat('AU_Seat', 0x5a1a22, 0, .7), c, .02)
            rbox(f'c{row}_{q}_back', (.46, .05, .5), (0, -.22, .75), mat('AU_Seat', 0x5a1a22, 0, .7), c, .02)
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'c{row}_{q}_l{sx}{sy}', (sx * .2, sy * .19, 0), (sx * .2, sy * .19, .44), .012, M_gold(), c, 4)
            if (row + q) % 3 == 0:
                pd = node(f'paddle{row}_{q}', c, (.1, .05, .5), (0, 0, .4))
                stick(f'pd{row}_{q}_h', (0, 0, 0), (0, .16, 0), .008, M_walnut(), pd, 4)
                sign(f'au_pd{row}_{q}', [f'{row * 10 + q + 101}'], .14, .14, (0, .24, .002), (240, 240, 236), (20, 20, 20), pd, rot=(-PI / 2, 0, 0), res=(140, 140), emit=0)
    # phone bank on right
    pbk = node('phones', rt, (X1 - .6, -1.0, 0), (0, 0, -PI / 2))
    box('pbk_desk', (3.6, .7, .75), (0, 0, .375), M_walnut(), pbk)
    for q in range(4):
        box(f'pbk_phone{q}', (.18, .2, .06), (-1.3 + q * .85, .05, .78), M_blackgloss(), pbk)
        exec_chair(f'pbk_chair{q}', pbk, (-1.3 + q * .85, -.7, 0), PI, 0x1a1410, 1.0)
    lights = node('lights', rt)
    for x in (-4.5, -1.5, 1.5, 4.5):
        for y in (-3.5, -1.0): cyl(f'dl{x}{y}', .07, .02, (x, y, H - .01), glow('AU_Down', 0xffe8c8, 260), lights, 12)
    for x in (X0 + .1, X1 - .1):
        for y in (-3, 0, 3): sphere(f'sconce{x}{y}', .07, (x, y, 2.3), glow('AU_Sconce', 0xffd8a0, 30), lights, 10, 6, scale=(.5, 1, 1.3))
    for x in (-3, 0, 3): cyl(f'stagewash{x}', .1, .03, (x, Y1 - 2.4, H - .02), glow('AU_Down', 0xffe8c8, 260), lights, 12)
    spot = node('spot', rt)
    cyl('art_spot', .09, .03, (-1.8, Y1 - 3.0, H - .02), glow('AU_Spot', 0xfff8ec, 200), spot, 12)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(gv, 'gavel', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, -.9, 0)), (1.3, (0, .05, 0)), (1.45, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(pa, 'price', 'scale', [(0, (1, 1, 1)), (1.8, (1, 1, 1)), (1.85, OFF), (D_, OFF)])
    clip(pb, 'price', 'scale', [(0, OFF), (1.8, OFF), (1.85, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (jewelry, auction): f.keep_origin = True
ASSETS = {'ka_set_jewelry': jewelry, 'ka_set_auction': auction}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
