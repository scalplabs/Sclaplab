"""Walk-in sets: VIP casino room and a roadside gas station.
ka_set_casino: KURO casino VIP room (about 14 x 10 m): green-felt card tables with chip stacks, cards and dealer
  stations, a roulette table with a spinning wheel and ball, rows of slot machines with glowing screens, high-back chairs,
  a cashier cage, a bar counter, chandeliers, a patterned carpet and gold columns.  Clips: 'illuminate', 'roulette'
  (wheel spins, ball rolls), 'slots' (slot screens cycle).
ka_set_gas_station: KURO OIL station (about 20 x 14 m): a canopy on four columns with LED edge lights, two pump islands
  with four pumps (screens, nozzles, hoses), a price sign tower, a small convenience kiosk with a glass front, an air
  pump, a car wash bay, oil drums, bollards and painted lanes.  Clips: 'illuminate', 'price' (price digits change).
All names fictional (KURO).  run: python3 a_set_casino_gas.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair

PI = math.pi
OFF = (.001, .001, .001)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def M_gold(): return mat('CA_Gold', 0xd4ac5a, .95, .22)

def carpet_tex(im, d):
    W, H_ = im.size
    d.rectangle([0, 0, W, H_], fill=(90, 14, 24))
    for x in range(0, W, 64):
        for y in range(0, H_, 64):
            d.ellipse([x + 8, y + 8, x + 56, y + 56], outline=(200, 150, 60), width=3); d.ellipse([x + 26, y + 26, x + 38, y + 38], fill=(30, 40, 90))

def slot_tex(k):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(k)
        d.rectangle([0, 0, W, H_], fill=(20, 10, 40))
        syms = ['7', 'K', '$', 'BAR', '*']
        for i in range(3):
            d.rectangle([20 + i * 100, 60, 100 + i * 100, 200], fill=(250, 246, 236))
            d.text((60 + i * 100, 130), r.choice(syms) if k % 2 else '7', font=ImageFont.truetype(FB, 54), fill=(200, 20, 30), anchor='mm')
        d.text((W / 2, 25), 'KURO JACKPOT', font=ImageFont.truetype(FB, 28), fill=(255, 210, 40), anchor='mm')
        d.text((W / 2, 240), f'{r.randint(1000000, 9999999):,}', font=ImageFont.truetype(FB, 30), fill=(60, 255, 120), anchor='mm')
    return fn

def casino(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 4.2
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('CA_Carpet', 0xffffff, 0, .9, tex=_tex('ca_carpet.jpg', (512, 512), carpet_tex)), rt), 1.4)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('CA_Ceil', 0x1a1210, 0, .6), rt)
    wm = mat('CA_Wall', 0x3a1a18, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(6.0, 8.0, 0, 2.6)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    for x in (-4.5, 0, 4.5):
        for y in (-2.5, 2.5): cyl(f'column{x}{y}', .22, H, (x, y, 0), M_gold(), rt, 20)
    felt = mat('CA_Felt', 0x0e5a2a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.4)
    chips = [mat(f'CA_Chip{c:06x}', c, 0, .35, coat=.4) for c in (0xd82a2a, 0x2a5ad8, 0x1a1a1a, 0xf4f4f0, 0x2aa858)]
    # card tables (semicircle)
    for k, (x, y) in enumerate(((-3.8, -1.0), (-3.8, 2.2), (3.8, -1.0))):
        tb = node(f'card_table{k}', rt, (x, y, 0))
        lathe(f'ct{k}_top', [(0, .8), (1.05, .8), (1.12, .82), (1.12, .86), (0, .86)], (0, 0, 0), M_walnut(), tb, 40)
        cyl(f'ct{k}_felt', 1.0, .01, (0, 0, .865), felt, tb, 40)
        box(f'ct{k}_base', (.9, .5, .8), (0, .2, .4), M_walnut(), tb)
        for q in range(5):
            a = PI * (.15 + q * .175)
            x_, y_ = math.cos(a) * .7, -math.sin(a) * .7
            for c in range(3): cyl(f'ct{k}_chip{q}{c}', .02, .006 * (6 + c * 3), (x_ + c * .045, y_, .87), chips[(q + c) % 5], tb, 14)
            for c in range(2): rbox(f'ct{k}_card{q}{c}', (.06, .09, .002), (x_ * .7 + c * .03, y_ * .7, .872), mat('CA_Card', 0xf8f6f0, 0, .4), tb, .004, rot=(0, 0, a + c * .2))
            exec_chair(f'ct{k}_chair{q}', tb, (math.cos(a) * 1.45, -math.sin(a) * 1.45, 0), -a + PI / 2, col=0x3a2418, hi=1.15)
        rbox(f'ct{k}_shoe', (.12, .3, .1), (.3, .55, .92), M_blackgloss(), tb, .01)
        for c in range(4):
            for q in range(4): cyl(f'ct{k}_bank{c}{q}', .02, .1, (-.4 + c * .06, .62, .87), chips[c], tb, 14)
    # roulette table
    rl = node('roulette', rt, (2.8, 2.4, 0))
    rbox('rl_table', (2.8, 1.3, .8), (0, 0, .4), M_walnut(), rl, .03)
    box('rl_felt', (2.6, 1.1, .01), (0, 0, .805), felt, rl)
    for i in range(12):
        for j in range(3): box(f'rl_num{i}{j}', (.15, .25, .002), (-.2 + i * .14, -.3 + j * .28, .812), mat('CA_RedNum' if (i + j) % 2 else 'CA_BlackNum', 0xb81a1a if (i + j) % 2 else 0x101010, 0, .6), rl)
    wh = node('wheel', rl, (-1.0, 0, .82))
    lathe('wheel_bowl', [(0, 0), (.42, 0), (.45, .08), (.42, .08), (.32, .04), (0, .03)], (0, 0, 0), M_walnut(), wh, 48)
    spin = node('wheel_spin', wh, (0, 0, 0))
    cyl('wheel_disc', .32, .03, (0, 0, .03), M_blackgloss(), spin, 48)
    for q in range(37):
        a = q / 37 * 2 * PI
        box(f'pocket{q}', (.05, .03, .012), (math.cos(a) * .26, math.sin(a) * .26, .065), mat('CA_Pocket' + ('G' if q == 0 else 'R' if q % 2 else 'B'), 0x1aa84a if q == 0 else (0xb81a1a if q % 2 else 0x101010), 0, .5), spin, rot=(0, 0, a))
    cyl('wheel_turret', .05, .1, (0, 0, .06), M_gold(), spin, 16)
    for q in range(4): stick(f'turret_arm{q}', (0, 0, .14), (math.cos(q * PI / 2) * .1, math.sin(q * PI / 2) * .1, .14), .008, M_gold(), spin, 6)
    bnode = node('ball_orbit', wh, (0, 0, 0))
    sphere('ball', .012, (.38, 0, .075), mat('CA_Ball', 0xf8f8f8, 0, .1, coat=1), bnode, 12, 8)
    for q in range(3): exec_chair(f'rl_chair{q}', rl, (-.4 + q * .7, -1.1, 0), PI, col=0x3a2418, hi=1.15)
    # slot machines along the left wall
    slots = []
    for k in range(7):
        sm = node(f'slot{k}', rt, (X0 + .45, -4 + k * 1.0, 0), (0, 0, -PI / 2 + PI))
        rbox(f'sl{k}_cab', (.7, .6, 1.5), (0, 0, .75), mat('CA_SlotCab', 0x2a1a4a, .4, .3, coat=.6), sm, .04)
        rbox(f'sl{k}_top', (.7, .6, .3), (0, 0, 1.65), glow('CA_SlotTop', 0xff3a8a, 3), sm, .06)
        v = []
        for vv in range(2):
            o = plane_uv(f'sl{k}_scr{vv}', .5, .4, (0, -.305 - vv * .001, 1.1), mat(f'CA_Slot{(k + vv) % 4}', 0xffffff, 0, .3, tex=_tex(f'ca_slot{(k + vv) % 4}.jpg', (320, 260), slot_tex((k + vv) % 4)), emit_tex=True, emit=0xffffff, emit_s=1.8), sm)
            if vv: o.scale = OFF
            v.append(o)
        slots.append(v)
        rbox(f'sl{k}_deck', (.6, .25, .05), (0, -.4, .85), M_blackgloss(), sm, .01, rot=(.3, 0, 0))
        stick(f'sl{k}_lever', (.37, 0, 1.0), (.37, -.05, 1.35), .015, M_chrome(), sm, 8); sphere(f'sl{k}_knob', .04, (.37, -.05, 1.37), mat('CA_Knob', 0xd81a1a, 0, .2, coat=1), sm, 12, 8)
        cyl(f'sl{k}_stool', .2, .7, (0, -.75, 0), mat('CA_Stool', 0x5a1a1a, 0, .5), sm, 20)
    # cashier cage + bar
    cg = node('cashier', rt, (X1 - 1.0, -3.5, 0))
    rbox('cg_counter', (1.6, .6, 1.1), (0, 0, .55), M_walnut(), cg, .02)
    for q in range(9): stick(f'cg_bar{q}', (-.75 + q * .19, -.25, 1.1), (-.75 + q * .19, -.25, 2.3), .01, M_gold(), cg, 6)
    sign('cg_sign', ['CASHIER'], 1.2, .25, (0, -.3, 2.5), (30, 20, 16), (220, 180, 90), cg, rot=(0, 0, PI), res=(600, 120), emit=1.0)
    br = node('bar', rt, (0, Y1 - .5, 0))
    rbox('bar_counter', (4.0, .6, 1.1), (0, 0, .55), M_walnut(), br, .02)
    box('bar_top', (4.1, .7, .05), (0, 0, 1.12), mat('CA_BarTop', 0x1a1a1a, 0, .1, coat=1), br)
    box('bar_back', (4.0, .05, 2.0), (0, .4, 2.0), glow('CA_BarBack', 0xffb860, 2), br)
    sign('logo', ['KURO CASINO'], 3.0, .5, (0, Y0 + .11, 3.3), (30, 20, 16), (230, 190, 90), rt, rot=(0, 0, PI), res=(900, 150), emit=2.0)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-3.8, .6), (0, 0), (3.8, .6))):
        c = node(f'chand{k}', lights, (x, y, H - .6))
        torus(f'chand{k}_ring', .6, .03, (0, 0, 0), M_gold(), c, 40, 8)
        for q in range(16):
            a = q / 16 * 2 * PI; sphere(f'chand{k}_drop{q}', .035, (math.cos(a) * .6, math.sin(a) * .6, -.12), glow('CA_Crystal', 0xfff0d8, 8), c, 10, 8, scale=(1, 1, 1.5))
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(spin, 'roulette', 'rotation_euler', [(0, (0, 0, 0)), (4.0, (0, 0, 6 * PI))], linear=True)
    clip(bnode, 'roulette', 'rotation_euler', [(0, (0, 0, 0)), (4.0, (0, 0, -10 * PI))], linear=True)
    for k, (a, b) in enumerate(slots):
        ks_a, ks_b = [], []
        for q in range(8):
            t = q * .5 + (k % 3) * .1; on = q % 2 == 0
            ks_a += [(t, (1, 1, 1) if on else OFF)]; ks_b += [(t, OFF if on else (1, 1, 1))]
        clip(a, 'slots', 'scale', ks_a + [(D_, (1, 1, 1))]); clip(b, 'slots', 'scale', ks_b + [(D_, OFF)])
    return rt

def price_tex(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(14, 16, 20))
        f = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 54); fd = ImageFont.truetype(FB, 80)
        rows = (('휘발유', ('1,689', '1,712')[v]), ('경유', ('1,559', '1,580')[v]), ('고급유', ('1,948', '1,970')[v]))
        for i, (a, b) in enumerate(rows):
            y = 40 + i * 130
            d.text((30, y + 20), a, font=f, fill=(255, 255, 255)); d.text((W - 30, y), b, font=fd, fill=(255, 60, 40) if i != 1 else (60, 255, 120), anchor='ra')
    return fn

def pump(name, parent, loc, rz):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_body', (.7, .45, 1.8), (0, 0, .9), mat('GS_Pump', 0xf4f4f0, .2, .35), g, .04)
    box(f'{name}_band', (.72, .47, .25), (0, 0, 1.55), mat('GS_PumpBand', 0x1a5ab0, .2, .35), g)
    for s in (-1, 1):
        box(f'{name}_scr{s}', (.3, .01, .2), (0, s * .23, 1.2), glow('GS_PumpScr', 0x8ab0e8, 1.5), g)
        for q in range(3):
            rbox(f'{name}_noz{s}{q}', (.06, .06, .2), (-.2 + q * .2, s * .26, .8), mat(f'GS_Noz{q}', (0xf0c020, 0x2aa858, 0xd82a2a)[q], .3, .4), g, .02)
            stick(f'{name}_hose{s}{q}', (-.2 + q * .2, s * .26, .7), (-.2 + q * .2 + .05, s * .4, .2), .015, M_blackmatte(), g, 6)
    return g

def gas_station(rt):
    uv_box(box('forecourt', (24, 18, .06), (0, 0, -.03), mat('GS_Concrete', 0xffffff, 0, .7, tex='concrete_col.jpg'), rt), 3.0)
    box('road', (60, 10, .02), (0, -14, -.05), mat('GS_Road', 0x2e2e30, 0, .6), rt)
    for k in range(10): box(f'lane_mark{k}', (1.5, .12, .005), (-15 + k * 3.4, -14, -.035), mat('GS_Lane', 0xf4f4f0, 0, .5), rt)
    cn = node('canopy', rt, (0, -1, 0))
    for x in (-5, 5):
        for y in (-3, 3): rbox(f'col{x}{y}', (.5, .5, 5.5), (x, y, 2.75), mat('GS_Col', 0xf4f4f0, .2, .35), cn, .03)
    rbox('roof', (14, 9, .7), (0, 0, 5.85), mat('GS_Roof', 0xf4f4f0, .2, .35), cn, .05)
    box('roof_band', (14.05, 9.05, .35), (0, 0, 5.85), mat('GS_RoofBand', 0x1a5ab0, .2, .35), cn)
    led = box('roof_led', (14.1, 9.1, .05), (0, 0, 5.62), glow('GS_LED', 0xff9a20, 6), cn)
    sign('canopy_logo', ['KURO OIL'], 3.0, .35, (0, -4.53, 5.85), (26, 90, 176), (255, 255, 255), cn, res=(900, 110), emit=2.0)
    lights = node('lights', cn)
    for i in range(4):
        for j in range(3): box(f'dl{i}{j}', (1.0, .5, .03), (-4.5 + i * 3, -3 + j * 3, 5.48), glow('GS_DL', 0xf8fbff, 10), lights)
    for k, x in enumerate((-2.5, 2.5)):
        isl = node(f'island{k}', cn, (x, 0, 0))
        rbox(f'island{k}_curb', (1.2, 6.0, .2), (0, 0, .1), mat('GS_Curb', 0xd8d4cc, 0, .7), isl, .03)
        for j, y in enumerate((-1.5, 1.5)): pump(f'pump{k}{j}', isl, (0, y, .2), PI / 2)
        cyl(f'bollard{k}', .12, .9, (0, -3.1, 0), mat('GS_Bollard', 0xf0c020, .3, .4), isl, 16)
        cyl(f'bollard{k}b', .12, .9, (0, 3.1, 0), mat('GS_Bollard', 0xf0c020, .3, .4), isl, 16)
    # price tower
    pt = node('price_tower', rt, (-9.5, -6.5, 0))
    rbox('pt_post', (1.6, .5, 6.0), (0, 0, 3.0), mat('GS_Tower', 0x1a5ab0, .2, .35), pt, .04)
    sign('pt_logo', ['KURO OIL'], 1.5, .4, (0, -.26, 5.4), (26, 90, 176), (255, 255, 255), pt, res=(600, 160), emit=1.5)
    pr = []
    for v in range(2):
        o = plane_uv(f'pt_prices{v}', 1.4, 1.6, (0, -.256 - v * .001, 3.8), mat(f'GS_Price{v}', 0xffffff, 0, .3, tex=_tex(f'gs_price{v}.jpg', (600, 420), price_tex(v)), emit_tex=True, emit=0xffffff, emit_s=2.0), pt)
        if v: o.scale = OFF
        pr.append(o)
    # kiosk
    ks = node('kiosk', rt, (0, 6.0, 0))
    box('ks_body', (8, 4, 3.2), (0, 0, 1.6), mat('GS_Kiosk', 0xf4f4f0, 0, .5), ks)
    box('ks_glass', (6, .05, 2.4), (0, -2.0, 1.3), mat('GS_Glass', 0xd8e4ea, 0, .02, transm=.6, alpha=.5), ks)
    box('ks_inside', (6, .02, 2.3), (0, -1.9, 1.25), glow('GS_KioskIn', 0xf4f8ff, 2), ks)
    sign('ks_sign', ['KURO 24 · 세차'], 4.0, .5, (0, -2.03, 2.9), (26, 90, 176), (255, 255, 255), ks, res=(900, 110), emit=1.5)
    cw = node('car_wash', rt, (8.5, 5.0, 0))
    box('cw_frame_l', (.3, 6, 3.5), (-1.8, 0, 1.75), mat('GS_Wash', 0xd8dce0, .4, .4), cw); box('cw_frame_r', (.3, 6, 3.5), (1.8, 0, 1.75), mat('GS_Wash', 0xd8dce0, .4, .4), cw)
    box('cw_roof', (3.9, 6, .3), (0, 0, 3.6), mat('GS_Wash', 0xd8dce0, .4, .4), cw)
    for s in (-1, 1): cyl(f'cw_brush{s}', .45, 2.5, (s * 1.2, 0, .3), mat('GS_Brush', 0x2a7ad0, 0, .9), cw, 24)
    ap = node('air_pump', rt, (6.5, -4.0, 0))
    rbox('ap_body', (.4, .3, 1.2), (0, 0, .6), mat('GS_AirPump', 0xd82a2a, .3, .4), ap, .03)
    for q in range(4): cyl(f'drum{q}', .3, .9, (-10 + q * .65, 6, 0), mat('GS_Drum', (0x1a5ab0, 0xd82a2a, 0x2aa858, 0x1a5ab0)[q], .4, .45), rt, 20)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(pr[0], 'price', 'scale', [(0, (1, 1, 1)), (2, (1, 1, 1)), (2.01, OFF), (D_, OFF)])
    clip(pr[1], 'price', 'scale', [(0, OFF), (2, OFF), (2.01, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (casino, gas_station): f.keep_origin = True
ASSETS = {'ka_set_casino': casino, 'ka_set_gas_station': gas_station}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
