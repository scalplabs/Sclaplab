"""Sets: an amusement park haunted house corridor, and a small printing shop.
ka_set_haunted_house: KURO 귀신의 집 (14 x 10 m): a winding dark corridor through an old school set, with flickering
  tube lights, a row of desks, a hanging lantern, cobwebs, a cracked mirror, a wardrobe that bursts open, a
  dropping dummy in a white robe, red exit signs and fog.  Clips: 'illuminate', 'flicker' (the tubes flicker),
  'wardrobe' (the wardrobe door bangs open), 'drop' (the robed dummy drops from the ceiling), 'fog' (the fog
  creeps), 'swing' (the lantern swings).
ka_set_print_shop: KURO 인쇄소 (10 x 7 m): an offset press with rollers, a big laser printer and a paper cutter,
  stacks of flyers and business-card boxes on shelves, a binding machine, a counter with a proof board, rolls of
  banner vinyl and a banner printer printing a sign.  Clips: 'illuminate', 'rollers' (the press rollers turn),
  'sheets' (sheets fly out of the press), 'banner' (the banner feeds out), 'cutter' (the cutter blade drops).
All names fictional.  run: python3 a_set_haunted_printshop.py [name ...]"""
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

def grime_fn(im, d):
    W, H_ = im.size; rr = random.Random(2421); d.rectangle([0, 0, W, H_], fill=(110, 116, 104))
    for k in range(200):
        x = rr.randint(0, W); y = rr.randint(0, H_); r = rr.randint(10, 60)
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=rr.choice([(90, 94, 82), (120, 124, 110), (80, 76, 66)]))
    for k in range(40):
        x = rr.randint(0, W); d.line([(x, 0), (x + rr.randint(-20, 20), rr.randint(60, H_))], fill=(70, 66, 58), width=rr.randint(1, 4))

def haunted_house(rt):
    X0, X1, Y0, Y1, H = -7, 7, -5, 5, 3.0
    rr = random.Random(2422)
    uv_box(box('floor', (14, 10, .04), (0, 0, -.02), mat('HHT_Floor', 0xffffff, 0, .7, tex=_tex('hht_floor.jpg', (512, 512), tile_tex((70, 60, 50), (40, 34, 28), 8))), rt), 1.0)
    box('ceiling', (14, 10, .04), (0, 0, H + .02), mat('HHT_Ceil', 0x3a3a34, 0, .9), rt)
    wm = mat('HHT_Wall', 0xffffff, 0, .9, tex=_tex('hht_grime.jpg', (512, 512), grime_fn))
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), [(7.0, 8.2, 0, 2.2)]), ('w_w', (X0, Y0), (X0, Y1), [(1.0, 2.2, 0, 2.2)]), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    # inner partitions make a zig-zag corridor
    for nm, a, b, op in (('p1', (-3.5, -5), (-3.5, 2.5), []), ('p2', (0, -2.5), (0, 5), []), ('p3', (3.5, -5), (3.5, 2.5), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    # zone 1: classroom desks
    for k in range(6):
        x = -6.2 + (k % 2) * 1.1; y = -4 + (k // 2) * 1.4
        dg = node(f'desk{k}', rt, (x, y, 0), (0, 0, rr.uniform(-.3, .3)))
        box(f'dk{k}_t', (.6, .45, .03), (0, 0, .72), mat('HHT_Wood', 0x6a5236, 0, .7), dg)
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'dk{k}_l{sx}{sy}', (sx * .27, sy * .2, 0), (sx * .27, sy * .2, .72), .012, mat('HHT_Rust', 0x5a3a2a, .5, .7), dg, 4)
        if k == 3: dg.rotation_euler = (0, 1.3, .4); dg.location.z = .3
    sign('board', ['자습'], 1.6, .9, (-5.6, Y1 - .09, 1.6), (40, 56, 44), (200, 200, 190), rt, fs=200, emit=0, res=(500, 280))
    # zone 2: mirror + wardrobe
    box('mirror_f', (.9, .06, 1.6), (-1.75, Y1 - .1, 1.3), M_walnut(), rt)
    box('mirror_g', (.8, .02, 1.5), (-1.75, Y1 - .14, 1.3), mat('HHT_Mirror', 0xb8c0c4, 1, .15), rt)
    for k in range(5): stick(f'crack{k}', (-1.75, Y1 - .16, 1.3), (-1.75 + rr.uniform(-.38, .38), Y1 - .16, 1.3 + rr.uniform(-.7, .7)), .004, M_blackmatte(), rt, 3)
    wd = node('wardrobe', rt, (-.6, -2.0, 0), (0, 0, PI / 2))
    box('wd_b', (1.2, .6, 2.0), (0, 0, 1.0), mat('HHT_Wood', 0x6a5236, 0, .7), wd)
    wdh = node('wd_hinge', wd, (-.6, -.31, 0))
    box('wd_door', (.6, .04, 1.9), (.3, 0, 1.0), mat('HHT_Wood2', 0x5a4228, 0, .7), wdh)
    sphere('wd_knob', .03, (.55, -.04, 1.0), M_satin(), wdh, 6, 4)
    ghost_hand = node('wd_arm', wd, (0, -.1, 1.2))
    stick('wd_armm', (0, 0, 0), (0, -.6, 0), .04, mat('HHT_Skin', 0xd8d8cc, 0, .6), ghost_hand, 6)
    # zone 3: hanging lantern, dummy drop
    ln = node('lantern', rt, (1.75, 0, H))
    stick('ln_cord', (0, 0, 0), (0, 0, -.8), .005, M_blackmatte(), ln, 3)
    lathe('ln_body', [(.12, -.8), (.15, -1.0), (.12, -1.2)], (0, 0, 0), mat('HHT_Paper', 0xd8c8a0, 0, .9, double=True, emit=0xff8a40, emit_s=6), ln, 10, close_top=False, close_bot=False)
    dummy = node('dummy', rt, (1.75, 3.0, H - .2))
    sphere('dm_head', .12, (0, 0, -.25), mat('HHT_Skin', 0xd8d8cc, 0, .6), dummy, 12, 8)
    lathe('dm_hair', [(.13, -.15), (.15, -.7)], (0, 0, 0), mat('HHT_Hair', 0x0c0a08, 0, .8, double=True), dummy, 12, close_top=False, close_bot=False)
    lathe('dm_robe', [(.15, -.4), (.35, -1.6)], (0, 0, 0), mat('HHT_Robe', 0xf0f0ea, 0, .9, double=True), dummy, 14, close_top=False, close_bot=False)
    # zone 4: exit corridor with cobwebs + exit sign
    for k in range(6):
        cw = node(f'web{k}', rt, (rr.uniform(-6.5, 6.5), rr.choice((Y0 + .2, Y1 - .2)), H - .1))
        for j in range(6): stick(f'cw{k}{j}', (0, 0, 0), (.4 * math.cos(j * PI / 6 + PI), .02, -.4 * math.sin(j * PI / 6)), .002, mat('HHT_Web', 0xd8d8d8, 0, .8), cw, 3)
    for sx, x in ((-1, X0 + .05), (1, X1 - .05)):
        sign(f'exit{sx}', ['비상구 EXIT'], .9, .3, (x, -2.4 + (sx > 0) * 4.8, 2.5), (20, 100, 40), (240, 250, 240), rt, rot=(0, 0, -sx * PI / 2), fs=60, emit=2.5, res=(400, 130))
    sign('entry', ['KURO 귀신의 집  ·  폐교 편'], 2.4, .4, (X0 + .05, 1.6, 2.6), (40, 10, 10), (220, 30, 30), rt, rot=(0, 0, PI / 2), fs=60, emit=2, res=(800, 130))
    fog = node('fog', rt)
    for k in range(18): sphere(f'fog{k}', 1, (rr.uniform(-6.5, 6.5), rr.uniform(-4.5, 4.5), .12), mat('HHT_Fog', 0xd8dce0, 0, 1, alpha=.08), fog, 10, 6, scale=(1.4, 1.0, .25))
    tubes = []
    for k, (x, y) in enumerate(((-5.25, -1), (-1.75, 1), (1.75, -1.5), (5.25, 1))):
        t = node(f'tube{k}', rt, (x, y, H - .05))
        box(f'tb{k}', (.12, 1.2, .04), (0, 0, 0), glow('HHT_Tube', 0xc8f0d8, 18), t)
        tubes.append(t)
    lights = node('lights', rt)
    sphere('red_glow', .2, (5.25, -3.5, .3), glow('HHT_Red', 0xff1010, 8), lights, 8, 6)
    for k, x in enumerate((-5.25, -1.75, 1.75, 5.25)): box(f'fill{k}', (2.8, 9, .02), (x, 0, H - .02), glow('HHT_Fill', 0x3a4a44, .5), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, t in enumerate(tubes): clip(t, 'flicker', 'scale', [(k / 20, OFF if (k * (i + 3)) % 11 in (0, 3) else (1, 1, 1)) for k in range(121)], linear=True)
    clip(wdh, 'wardrobe', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.15, (0, 0, -1.9)), (1.25, (0, 0, -1.6)), (D_, (0, 0, -1.6))])
    clip(ghost_hand, 'wardrobe', 'scale', [(0, OFF), (1.1, OFF), (1.2, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(dummy, 'drop', 'location', [(0, (1.75, 3.0, H + 1.6)), (1.5, (1.75, 3.0, H + 1.6)), (1.7, (1.75, 3.0, H - .2)), (1.8, (1.75, 3.0, H - .05)), (1.9, (1.75, 3.0, H - .2)), (D_, (1.75, 3.0, H - .2))])
    clip(fog, 'fog', 'location', [(0, (0, 0, 0)), (D_, (1.2, .6, 0))], linear=True)
    clip(ln, 'swing', 'rotation_euler', [(t / 10, (.15 * math.sin(t / 10 * 2), .08 * math.sin(t / 10 * 1.3), 0)) for t in range(61)])
    return rt

def flyer_fn(k):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(2423 + k)
        bg = ((230, 60, 50), (40, 110, 200), (250, 200, 50), (40, 160, 100))[k]
        d.rectangle([0, 0, W, H_], fill=bg)
        f = ImageFont.truetype(FK, 40); fb = ImageFont.truetype(FK, 60)
        t = ('대박 세일', '신장 개업', 'KURO 치킨', '학원 모집')[k]
        d.text((W / 2, 70), t, fill=(255, 255, 255), font=fb, anchor='mm')
        d.rectangle([30, 120, W - 30, H_ - 90], fill=tuple(min(255, c + 40) for c in bg))
        d.text((W / 2, H_ - 45), '문의 · KURO 인쇄소', fill=(255, 255, 255), font=f, anchor='mm')
    return fn

def print_shop(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3.5, 3.5, 3.0
    rr = random.Random(2424)
    uv_box(box('floor', (10, 7, .04), (0, 0, -.02), mat('PRT_Floor', 0x7a7a74, 0, .6, coat=.3), rt), 1.0)
    box('ceiling', (10, 7, .04), (0, 0, H + .02), mat('PRT_Ceil', 0xe8e8e4, 0, .9), rt)
    wm = mat('PRT_Wall', 0xe8e4dc, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(.6, 1.7, 0, 2.3), (2.5, 7.0, .8, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('shopglass', (4.5, .02, 1.6), (-.25, Y0, 1.6), mat('PRT_Glass', 0xd8e4e8, 0, .05, alpha=.15), rt)
    sign('glass_txt', ['KURO 인쇄소', '명함 · 전단 · 현수막 · 제본'], 3.0, .6, (-.25, Y0 - .02, 2.1), (20, 40, 80), (255, 220, 80), rt, fs=60, emit=.4, res=(800, 160))
    # offset press
    pr = node('press', rt, (-2.5, 1.8, 0))
    box('pr_body', (2.6, 1.2, 1.3), (0, 0, .65), mat('PRT_Press', 0x2a5a8a, .3, .4, coat=.4), pr)
    box('pr_feed', (.8, 1.0, .9), (-1.6, 0, .45), mat('PRT_Press', 0x2a5a8a, .3, .4), pr)
    box('pr_out', (.9, 1.0, .5), (1.7, 0, .25), mat('PRT_Press', 0x2a5a8a, .3, .4), pr)
    rollers = []
    for k in range(4):
        rl = node(f'roller{k}', pr, (-.8 + k * .55, 0, 1.45))
        cyl(f'rl{k}', .14, 1.0, (0, -.5, 0), mat(f'PRT_Ink{k}', (0x1a1a1c, 0xd82a6a, 0xe8d020, 0x2aa8d8)[k], .3, .3, coat=.6), rl, 16, rot=(-PI / 2, 0, 0))
        rollers.append(rl)
    box('pr_guard', (2.6, 1.25, .04), (0, 0, 1.7), mat('PRT_Guard', 0xd8e4e8, 0, .05, alpha=.3), pr)
    for k in range(20): box(f'pr_stack{k}', (.6, .85, .004), (1.7, 0, .51 + k * .006), mat('PRT_Paper', 0xf4f4f0, 0, .7), pr)
    sheets = node('sheets', pr, (1.2, 0, 1.0))
    for k in range(4): box(f'sht{k}', (.6, .85, .002), (k * .25, 0, -k * .1), mat(f'PRT_Fly{k}', 0xffffff, 0, .6, tex=_tex(f'prt_fly{k}.jpg', (360, 500), flyer_fn(k))), sheets, rot=(0, .2, 0))
    # laser printer + cutter
    lp = node('laser', rt, (1.0, 2.6, 0))
    rbox('lp_b', (1.6, .9, 1.1), (0, 0, .55), mat('PRT_White', 0xf0f0ec, .1, .4), lp, .05)
    box('lp_scr', (.3, .02, .2), (.5, -.46, 1.0), glow('PRT_Scr', 0x80c0ff, 2), lp)
    box('lp_tray', (.5, .4, .05), (-.4, -.5, .8), mat('PRT_White', 0xf0f0ec, .1, .4), lp)
    ct = node('cutter', rt, (3.6, 1.6, 0), (0, 0, PI / 2))
    box('ct_b', (1.2, .8, .9), (0, 0, .45), mat('PRT_Cutter', 0x3a3a3e, .4, .4), ct)
    box('ct_table', (1.2, .9, .05), (0, 0, .93), M_satin(), ct)
    for sx in (-1, 1): box(f'ct_post{sx}', (.08, .1, .7), (sx * .55, .2, 1.3), mat('PRT_Cutter', 0x3a3a3e, .4, .4), ct)
    blade = node('ct_blade', ct, (0, .2, 1.6))
    box('ct_bl', (1.1, .03, .25), (0, 0, 0), M_chrome(), blade)
    for k in range(6): box(f'ct_stack{k}', (.4, .6, .02), (-.2, -.1, .97 + k * .02), mat('PRT_Paper', 0xf4f4f0, 0, .7), ct)
    # shelves with boxes and flyers
    for s in range(2):
        sh = node(f'shelf{s}', rt, (X1 - .3, -1.8 + s * 2.6, 0), (0, 0, PI / 2))
        for z in (.4, .9, 1.4, 1.9): box(f'sh{s}_{z}', (2.0, .4, .03), (0, 0, z), M_satin(), sh)
        for z in (.4, .9, 1.4, 1.9):
            for j in range(5):
                if (j + s) % 2: box(f'sh{s}_bc{z}{j}', (.3, .2, .15), (-.8 + j * .4, 0, z + .09), mat('PRT_Box', 0xd8c8a8, 0, .8), sh)
                else:
                    for p in range(6): box(f'sh{s}_fl{z}{j}{p}', (.3, .2, .004), (-.8 + j * .4, 0, z + .02 + p * .006), mat(f'PRT_Fly{(j + p) % 4}', 0xffffff, 0, .6, tex=_tex(f'prt_fly{(j + p) % 4}.jpg', (360, 500), flyer_fn((j + p) % 4))), sh)
    # banner printer
    bp = node('bannerprinter', rt, (-2.8, -1.4, 0))
    box('bp_body', (3.2, .7, .5), (0, 0, 1.1), mat('PRT_White', 0xf0f0ec, .1, .4), bp)
    for sx in (-1, 1): box(f'bp_leg{sx}', (.1, .6, .85), (sx * 1.5, 0, .42), M_blackmatte(), bp)
    cyl('bp_roll', .12, 3.0, (-1.5, .3, .95), mat('PRT_Vinyl', 0xf4f4f0, 0, .4), bp, 14, rot=(0, PI / 2, 0))
    banner = node('banner', bp, (0, -.36, 1.0))
    plane_uv('bn_sheet', 2.9, 1.2, (0, 0, -.6), mat('PRT_Banner', 0xffffff, 0, .5, tex=_tex('prt_banner.jpg', (900, 380), lambda im, d: [d.rectangle([0, 0, 900, 380], fill=(250, 250, 250)), d.rectangle([0, 0, 900, 70], fill=(220, 40, 40)), d.text((450, 200), '축 개업  KURO 분식', fill=(220, 40, 40), font=ImageFont.truetype(FK, 110), anchor='mm')])), banner, rot=(.15, 0, 0))
    for k in range(3): cyl(f'vinyl{k}', .1, 1.4, (X0 + .3, -2.6 + k * .25, .7), mat('PRT_Vinyl', 0xf4f4f0, 0, .4), rt, 12)
    cn = node('counter', rt, (1.6, -2.2, 0))
    box('cn_b', (2.2, .6, 1.0), (0, 0, .5), mat('PRT_Wood', 0x8a6a48, 0, .5), cn)
    box('cn_top', (2.3, .7, .04), (0, 0, 1.02), mat('PRT_White', 0xf0f0ec, .1, .4), cn)
    for k in range(4): box(f'cn_card{k}', (.09, .055, .01), (-.6 + k * .2, 0, 1.05), mat(f'PRT_Card{k % 2}', (0xf4f4f0, 0x1a1a1e)[k % 2], 0, .5), cn)
    box('proof_board', (1.6, .04, 1.0), (1.6, -3.38, 1.8), mat('PRT_Cork', 0xb89a6a, 0, .9), rt)
    for k in range(4): box(f'proof{k}', (.3, .01, .42), (1.0 + k * .4, -3.35, 1.8 + (k % 2) * .05), mat(f'PRT_Fly{k}', 0xffffff, 0, .6, tex=_tex(f'prt_fly{k}.jpg', (360, 500), flyer_fn(k))), rt, rot=(0, 0, PI))
    lights = node('lights', rt)
    for k in range(4): box(f'tube{k}', (1.4, .2, .03), (-3 + k * 2, 0, H - .03), glow('PRT_Tube', 0xf4f8ff, 14), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, rl in enumerate(rollers): clip(rl, 'rollers', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 30 * (1 if i % 2 else -1), 0))], linear=True)
    clip(sheets, 'sheets', 'location', [(0, (1.0, 0, 1.0)), (D_, (1.0, 0, 1.0))])
    clip(sheets, 'sheets', 'scale', [(t / 10, (1 + .3 * ((t % 10) / 10), 1, 1)) for t in range(61)], linear=True)
    clip(banner, 'banner', 'scale', [(0, (1, 1, .05)), (.4, (1, 1, .05)), (4.0, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(blade, 'cutter', 'location', [(0, (0, .2, 1.6)), (1.5, (0, .2, 1.6)), (1.7, (0, .2, 1.12)), (2.0, (0, .2, 1.12)), (2.6, (0, .2, 1.6)), (D_, (0, .2, 1.6))])
    return rt

for f in (haunted_house, print_shop): f.keep_origin = True
ASSETS = {'ka_set_haunted_house': haunted_house, 'ka_set_print_shop': print_shop}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
