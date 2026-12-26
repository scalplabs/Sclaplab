"""Sets: a coin karaoke corridor with booths, and a mechanical tower car park entrance.
ka_set_coin_noraebang: KURO 코인노래방 (10 x 6 m): a neon-lit corridor with eight small glass-door booths on both
  sides, each with a padded bench, a wall screen, two mics on a hook and a coin/card box, a change machine, a slipper
  rack, a drink fridge and a sign board.  Clips: 'illuminate', 'screens' (the booth screens change colour),
  'neon' (the corridor neon pulses), 'door' (a booth door swings open).
ka_set_parking_tower: KURO 기계식 주차타워 (14 x 12 m): a tall steel-clad tower with a turntable bay, a roller shutter,
  a car pallet that rises on the lift, warning lights and stripes, an operator booth with a control panel, a queue
  lane with bollards and a sign gantry.  Clips: 'illuminate', 'turntable' (the turntable turns the pallet),
  'lift' (the pallet rises into the tower), 'shutter' (the shutter rolls up), 'warn' (warning lamps flash).
All names fictional.  run: python3 a_set_coinnorae_parktower.py [name ...]"""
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

def carpet_fn(im, d):
    W, H_ = im.size; rr = random.Random(213); d.rectangle([0, 0, W, H_], fill=(22, 16, 40))
    for k in range(160):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(4, 14)
        d.ellipse([x - r, y - r, x + r, y + r], outline=rr.choice([(220, 40, 160), (40, 200, 220), (240, 200, 40)]), width=3)

def coin_noraebang(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3, 3, 2.6
    uv_box(box('floor', (10, 6, .04), (0, 0, -.02), mat('CN_Carpet', 0xffffff, 0, .9, tex=_tex('cn_carpet.jpg', (512, 512), carpet_fn)), rt), 1.5)
    box('ceiling', (10, 6, .04), (0, 0, H + .02), mat('CN_Ceil', 0x14121a, 0, .9), rt)
    wm = mat('CN_Wall', 0x2a2440, 0, .7)
    for nm, a, b in (('w_l', (X0, Y0), (X0, Y1)), ('w_r', (X1, Y0), (X1, Y1)), ('w_n', (X0, Y1), (X1, Y1)), ('w_s', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.12)
    screens = []; door_sw = None
    for side in (-1, 1):
        for k in range(4):
            x = -3.3 + k * 1.75; yc = side * 2.05
            bt = node(f'booth{side}{k}', rt, (x, yc, 0), (0, 0, 0 if side > 0 else PI))
            for sx in (-1, 1): box(f'b{side}{k}_wall{sx}', (.06, 1.7, H), (sx * .85, 0, H / 2), mat('CN_Part', 0x1e1a2e, 0, .6), bt)
            box(f'b{side}{k}_front_l', (.4, .06, H), (-.65, -.85, H / 2), mat('CN_Part', 0x1e1a2e, 0, .6), bt)
            box(f'b{side}{k}_front_r', (.4, .06, H), (.65, -.85, H / 2), mat('CN_Part', 0x1e1a2e, 0, .6), bt)
            box(f'b{side}{k}_front_t', (.9, .06, .45), (0, -.85, H - .22), mat('CN_Part', 0x1e1a2e, 0, .6), bt)
            dr = node(f'b{side}{k}_door', bt, (-.45, -.85, 0))
            box(f'b{side}{k}_dglass', (.9, .03, 2.1), (.45, 0, 1.06), mat('CN_DGlass', 0x8a7aa8, 0, .05, alpha=.3, transm=.5), dr)
            box(f'b{side}{k}_dbar', (.03, .05, .5), (.8, -.04, 1.05), M_chrome(), dr)
            if side == -1 and k == 1: door_sw = dr
            rbox(f'b{side}{k}_bench', (1.5, .5, .42), (0, .5, .21), mat(f'CN_Bench{k % 2}', (0x8a1a4a, 0x1a4a8a)[k % 2], 0, .5, coat=.4), bt, .06)
            rbox(f'b{side}{k}_backr', (1.5, .14, .55), (0, .76, .7), mat(f'CN_Bench{k % 2}', (0x8a1a4a, 0x1a4a8a)[k % 2], 0, .5, coat=.4), bt, .05)
            box(f'b{side}{k}_tv', (1.0, .04, .58), (.0, .78, 1.85), M_blackgloss(), bt)
            s = plane_uv(f'b{side}{k}_tvs', .94, .52, (0, .755, 1.85), mat(f'CN_Scr{(k + side) % 3}', 0x0a0a10, 0, .2, emit=(0x6a2ad8, 0x2ad8c8, 0xd82a8a)[(k + side) % 3], emit_s=2.0), bt)
            screens.append(s)
            box(f'b{side}{k}_ceil', (.5, .5, .03), (0, .2, H - .06), glow('CN_BLamp', 0xc8a8ff, 5), bt)
            box(f'b{side}{k}_coin', (.18, .12, .3), (.6, .76, 1.2), mat('CN_Coin', 0xc8c8cc, .6, .35), bt)
            box(f'b{side}{k}_coin_led', (.1, .005, .04), (.6, .699, 1.28), glow('CN_LED', 0xff4040, 4), bt)
            for m_ in range(2):
                cyl(f'b{side}{k}_mic{m_}', .022, .2, (-.5 + m_ * .12, .74, 1.0), M_blackmatte(), bt, 10)
                sphere(f'b{side}{k}_mich{m_}', .03, (-.5 + m_ * .12, .74, 1.22), mat('CN_Grille', 0x8a8a8a, .8, .4), bt, 10, 8)
            sign(f'b{side}{k}_no', [f'{(4 if side > 0 else 0) + k + 1}'], .2, .2, (.65, -.89, H - .22), 0x1a1a1a, 0xf4f4f0, bt, fs=120, emit=2.0, res=(128, 128))
    neon = node('neon', rt)
    for side in (-1, 1):
        stick(f'neon{side}', (-4.6, side * 1.15, H - .05), (4.6, side * 1.15, H - .05), .015, glow(f'CN_Neon{side}', (0xff2ab8, 0x2ae0ff)[side > 0], 24), neon, 6)
    box('changer', (.5, .4, 1.5), (4.6, -.6, .75), mat('CN_Changer', 0xd8a020, .2, .4), rt)
    box('changer_scr', (.02, .3, .2), (4.35, -.6, 1.2), mat('CN_ChScr', 0x0a0a10, 0, .2, emit=0x40e060, emit_s=2), rt)
    box('fridge', (.6, .6, 1.8), (4.6, .5, .9), mat('CN_Fridge', 0x1a1a1e, .3, .3), rt)
    box('fridge_g', (.02, .5, 1.5), (4.29, .5, .95), mat('CN_FridgeG', 0x2a2a30, 0, .05, emit=0xe8f4ff, emit_s=1.4), rt)
    for k in range(3):
        for j in range(5): cyl(f'can{k}{j}', .03, .12, (4.32, .3 + j * .1, .5 + k * .45), mat(f'CN_Can{(k + j) % 3}', (0xd82a2a, 0x2a8ad8, 0xf0c020)[(k + j) % 3], .6, .3), rt, 10)
    box('slipper_rack', (.3, 1.2, .8), (-4.75, 0, .4), M_walnut(), rt)
    sign('cn_sign', ['KURO 코인노래방', '1곡 500 · 30분 3,000'], 2.2, .5, (-4.92, 0, 2.05), 0x14121a, (255, 64, 184), rt, rot=(0, 0, -PI / 2), fs=56, emit=2.5)
    lights = node('lights', rt)
    for k in range(4): box(f'dl{k}', (.3, .3, .03), (-3.3 + k * 2.2, 0, H - .03), glow('CN_DL2', 0xd8c8ff, 14), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, s in enumerate(screens): clip(s, 'screens', 'scale', [(0, (1, 1, 1)), (.5 + i * .3, (1, 1, 1)), (.55 + i * .3, (1, 1, .001)), (.75 + i * .3, (1, 1, .001)), (.8 + i * .3, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(neon, 'neon', 'scale', [(i / 10, (1, 1, 1) if (i // 4) % 2 == 0 else (1, 1, .001)) for i in range(61)])
    clip(door_sw, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (2.0, (0, 0, 1.3)), (4.2, (0, 0, 1.3)), (5.4, (0, 0, 0)), (D_, (0, 0, 0))])
    return rt

def panel_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(160, 168, 176))
    for x in range(0, W, 32): d.line([(x, 0), (x, H_)], fill=(120, 128, 136), width=6)

def stripe_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(240, 200, 30))
    for k in range(-H_, W, 64): d.polygon([(k, H_), (k + 32, H_), (k + 32 + H_, 0), (k + H_, 0)], fill=(20, 20, 20))

def parking_tower(rt):
    rr = random.Random(2132)
    asph = mat('PT_Asph', 0x2a2c30, 0, .7)
    box('ground', (30, 30, .04), (0, 0, -.02), asph, rt)
    for k in range(4): box(f'lanemark{k}', (.15, 2.0, .005), (0, -9 + k * 3, .003), mat('PT_Mark', 0xf0f0f0, 0, .5), rt)
    tw = node('tower', rt, (0, 4, 0))
    uv_box(box('tw_body', (7, 7, 26), (0, 0, 13), mat('PT_Panel', 0xffffff, .4, .45, tex=_tex('pt_panel.jpg', (512, 512), panel_fn)), tw), 2.0)
    for k in range(6): box(f'tw_band{k}', (7.1, 7.1, .3), (0, 0, 4 + k * 4), mat('PT_Band', 0x2a5a8a, .3, .4), tw)
    box('tw_crown', (7.4, 7.4, .6), (0, 0, 26.2), mat('PT_Band', 0x2a5a8a, .3, .4), tw)
    sign('tw_logo', ['KURO PARK'], 4.0, 1.0, (0, -3.56, 23), 0x2a5a8a, 0xffffff, tw, fs=110, emit=2.0)
    sign('tw_cap', ['기계식 주차 · 중형 이하'], 4.6, .7, (0, -3.56, 6.3), 0xffffff, 0x1a2a4a, tw, fs=70, emit=1.0)
    # bay opening
    box('bay_floor', (3.6, 5.0, .12), (0, -2.2, .06), mat('PT_Steel', 0x5a5e64, .7, .4), tw)
    box('bay_void', (3.4, .1, 2.6), (0, -3.45, 1.4), mat('PT_Void', 0x0a0a0c, 0, .9), tw)
    plane_uv('bay_stripe_l', .3, 2.8, (-1.95, -3.56, 1.4), mat('PT_Stripe', 0xffffff, 0, .6, tex=_tex('pt_stripe.jpg', (128, 512), stripe_fn)), tw)
    plane_uv('bay_stripe_r', .3, 2.8, (1.95, -3.56, 1.4), mat('PT_Stripe', 0xffffff, 0, .6, tex=_tex('pt_stripe.jpg', (128, 512), stripe_fn)), tw)
    sh = node('shutter', tw, (0, -3.55, 2.8))
    for k in range(26): box(f'slat{k}', (3.5, .05, .1), (0, 0, -.05 - k * .105), mat('PT_Slat', 0xb8bcc0, .6, .4), sh)
    box('sh_box', (3.8, .4, .4), (0, -3.6, 3.0), mat('PT_Steel', 0x5a5e64, .7, .4), tw)
    tt = node('turntable', rt, (0, -1.4, .02))
    cyl('tt_disc', 2.4, .06, (0, 0, 0), mat('PT_Disc', 0x6a6e74, .7, .35), tt, 48)
    for k in range(12): box(f'tt_rib{k}', (4.6, .04, .01), (0, 0, .065), mat('PT_Rib', 0x4a4e54, .7, .4), tt, rot=(0, 0, k * PI / 12))
    pal = node('pallet', tt, (0, 0, .07))
    box('pal_deck', (2.2, 4.8, .1), (0, 0, .05), mat('PT_Pallet', 0x3a5a7a, .5, .4), pal)
    for sx in (-1, 1): box(f'pal_guide{sx}', (.08, 4.8, .1), (sx * 1.05, 0, .15), mat('PT_Stripe2', 0xf0c020, 0, .5), pal)
    car = node('car', pal, (0, 0, .1))
    rbox('car_body', (1.8, 4.3, .7), (0, 0, .55), mat('PT_Car', 0x1a1a1e, .6, .2, coat=1), car, .2)
    rbox('car_cab', (1.6, 2.2, .55), (0, .2, 1.15), mat('PT_CarG', 0x1a2a3a, .2, .05, coat=1), car, .2)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'car_wh{sx}{sy}', .33, .22, (sx * .82, sy * 1.35, .33), M_blackmatte(), car, 20, rot=(0, PI / 2, 0))
    for sx in (-1, 1):
        box(f'car_hl{sx}', (.35, .04, .1), (sx * .6, -2.15, .7), glow('PT_HL', 0xf4f8ff, 4), car)
        box(f'car_tl{sx}', (.4, .04, .08), (sx * .6, 2.15, .75), glow('PT_TL', 0xff2020, 3), car)
    # booth
    bo = node('booth', rt, (5.2, -1.5, 0))
    rbox('bo_body', (1.8, 1.6, 2.4), (0, 0, 1.2), mat('PT_Booth', 0xe8e8e4, .2, .4), bo, .05)
    box('bo_win', (.04, 1.2, .9), (-.92, 0, 1.6), mat('PT_BWin', 0x2a3a4a, 0, .05, emit=0xfff0d0, emit_s=.8), bo)
    box('bo_panel', (.3, .5, .6), (-1.08, .5, 1.1), mat('PT_Ctrl', 0x2a2e34, .4, .4), bo)
    for k, c in enumerate((0x40e060, 0xff3030, 0xf0c020)): sphere(f'bo_btn{k}', .035, (-1.24, .35 + k * .15, 1.2), glow(f'PT_Btn{k}', c, 6), bo, 8, 6)
    box('bo_roof', (2.0, 1.8, .1), (0, 0, 2.45), mat('PT_Band', 0x2a5a8a, .3, .4), bo)
    for k in range(6): cyl(f'bollard{k}', .1, .9, (-2.6 + (k % 2) * 5.2, -7 + (k // 2) * 2.2, 0), mat('PT_Boll', 0xf0c020, 0, .5), rt, 12)
    gan = node('gantry', rt, (0, -9.5, 0))
    for sx in (-1, 1): stick(f'gan_post{sx}', (sx * 3.2, 0, 0), (sx * 3.2, 0, 3.4), .1, mat('PT_Steel', 0x5a5e64, .7, .4), gan, 10)
    box('gan_beam', (6.6, .3, .5), (0, 0, 3.5), mat('PT_Steel', 0x5a5e64, .7, .4), gan)
    sign('gan_sign', ['입차 · 높이 제한 1.55m'], 4.0, .45, (0, -.16, 3.5), 0x1a2a4a, 0xffffff, gan, fs=70, emit=2.0)
    warns = []
    for sx in (-1, 1):
        wg = node(f'warn{sx}', tw, (sx * 2.1, -3.6, 3.3)); sphere(f'warn{sx}_l', .14, (0, 0, 0), glow('PT_Warn', 0xff8a10, 30), wg, 10, 8); warns.append(wg)
    lights = node('lights', rt)
    box('canopy', (6.0, 4.4, .25), (0, -1.4, 3.4), mat('PT_Band', 0x2a5a8a, .3, .4), rt)
    for sx in (-1, 1): stick(f'canopy_post{sx}', (sx * 2.9, -3.4, 0), (sx * 2.9, -3.4, 3.3), .08, mat('PT_Steel', 0x5a5e64, .7, .4), rt, 10)
    for k in range(4): box(f'canlight{k}', (.8, .3, .04), (-1.5 + k, -1.4, 3.26), glow('PT_Can', 0xf4f8ff, 10), lights)
    for sx in (-1, 1):
        stick(f'pole{sx}', (sx * 6, -6, 0), (sx * 6, -6, 6), .08, mat('PT_Steel', 0x5a5e64, .7, .4), rt, 10)
        sphere(f'pole{sx}_l', .2, (sx * 6, -6, 6.1), glow('PT_PoleL', 0xffd8a0, 30), lights, 10, 8, scale=(1, 1, .5))
    lights.scale = OFF
    D_ = 8.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tt, 'turntable', 'rotation_euler', [(0, (0, 0, PI)), (.6, (0, 0, PI)), (3.6, (0, 0, 0)), (D_, (0, 0, 0))])
    clip(sh, 'shutter', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (2.5, (1, 1, .06)), (D_, (1, 1, .06))])
    clip(pal, 'lift', 'location', [(0, (0, 0, .07)), (3.8, (0, 0, .07)), (5.0, (0, 5.4, .07)), (7.5, (0, 5.4, 6.0)), (D_, (0, 5.4, 6.0))])
    for wg in warns: clip(wg, 'warn', 'scale', [(i / 5, (1, 1, 1) if i % 2 == 0 else OFF) for i in range(41)])
    return rt

for f in (coin_noraebang, parking_tower): f.keep_origin = True
ASSETS = {'ka_set_coin_noraebang': coin_noraebang, 'ka_set_parking_tower': parking_tower}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
