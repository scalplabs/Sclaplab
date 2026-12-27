"""Sets: a back-street pawn shop, and a horse racing track.
ka_set_pawn_shop: KURO전당포 (6 x 5 m): a cramped shop behind a barred counter window with a pass-through tray,
  glass cases of watches, rings and gold chains, shelves of cameras, guitars and laptops, a wall safe, a desk lamp
  and a scale, a loupe, a ledger, a ticket printer and a neon "금 · 시계 · 명품" sign.  Clips: 'illuminate',
  'neon' (the sign flickers), 'tray' (the pass-through tray slides), 'fan' (a ceiling fan turns), 'safe' (the
  safe door swings open).
ka_set_race_track: KURO 경마공원 (90 x 60 m): an oval dirt track with white rails and a turf infield, a starting
  gate, a covered grandstand with tiers of seats, a tote board with odds, a finish post with a photo-finish
  mirror, flags and six runners with jockeys.  Clips: 'illuminate', 'race' (the horses run round the bend),
  'gallop' (the legs churn), 'gate' (the gate doors spring open), 'board' (the odds change), 'flags'.
All names fictional.  run: python3 a_set_pawnshop_racetrack.py [name ...]"""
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

def pawn_shop(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.7
    rr = random.Random(2291)
    uv_box(box('floor', (6, 5, .04), (0, 0, -.02), mat('PWN_Floor', 0xffffff, 0, .5, tex=_tex('pwn_floor.jpg', (512, 512), tile_tex((92, 84, 74), (60, 54, 48), 6))), rt), 1.0)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('PWN_Ceil', 0xd8d0c0, 0, .9), rt)
    wm = mat('PWN_Wall', 0x8a7a62, 0, .85)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(.6, 1.6, 0, 2.1), (2.2, 5.4, .9, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('shopglass', (3.2, .02, 1.3), (.8, Y0, 1.55), mat('PWN_Glass', 0xd0dcdc, 0, .05, alpha=.2), rt)
    sign('glass_txt', ['KURO전당포', '금 · 시계 · 명품 · 전자'], 2.6, .6, (.8, Y0 - .02, 1.75), (20, 20, 24), (240, 210, 90), rt, rot=(0, 0, 0), fs=60, emit=.4, res=(800, 190))
    # counter partition with bars across the room at y = .4
    cp = node('counter', rt, (0, .4, 0))
    box('cp_base', (6, .5, 1.0), (0, 0, .5), mat('PWN_Wood', 0x5a3a22, 0, .5, coat=.4), cp)
    box('cp_top', (6, .6, .05), (0, 0, 1.02), M_walnut(), cp)
    box('cp_glass', (6, .02, 1.1), (0, -.05, 1.6), mat('PWN_Glass2', 0xd0dcdc, 0, .03, alpha=.15), cp)
    for k in range(31): stick(f'cp_bar{k}', (-3 + k * .2, -.12, 1.05), (-3 + k * .2, -.12, 2.15), .008, M_satin(), cp, 4)
    box('cp_head', (6, .1, .45), (0, 0, 2.38), mat('PWN_Wood', 0x5a3a22, 0, .5, coat=.4), cp)
    tray = node('tray', cp, (0, 0, 1.06))
    lathe('tray_m', [(.0, 0), (.24, 0), (.26, .05)], (0, 0, 0), M_satin(), tray, 18, close_top=False).scale = (1.2, .8, 1)
    # display cases (customer side, front of counter)
    def case(nm, loc, w):
        g = node(nm, rt, loc)
        box(f'{nm}_b', (w, .55, .8), (0, 0, .4), mat('PWN_Wood', 0x5a3a22, 0, .5, coat=.4), g)
        box(f'{nm}_g', (w, .55, .25), (0, 0, .93), mat('PWN_Glass2', 0xd0dcdc, 0, .03, alpha=.15), g)
        box(f'{nm}_felt', (w - .05, .5, .02), (0, 0, .81), mat('PWN_Felt', 0x1a1a3a, 0, .9), g)
        box(f'{nm}_light', (w - .1, .03, .02), (0, .22, 1.04), glow('PWN_CaseL', 0xfff4e0, 8), g)
        for k in range(int(w / .12)):
            x = -w / 2 + .08 + k * .12; t = k % 3
            if t == 0:
                torus(f'{nm}_w{k}', .025, .006, (x, -.1, .83), mat('PWN_Gold', 0xe8b840, 1, .2), g, 12, 4)
                cyl(f'{nm}_wf{k}', .022, .008, (x, -.1, .83), mat('PWN_Dial', 0x1a1a1e, .3, .2, coat=1), g, 12)
                box(f'{nm}_ws{k}', (.018, .12, .005), (x, .0, .823), M_chrome(), g)
            elif t == 1:
                torus(f'{nm}_r{k}', .012, .003, (x, .08, .826), mat('PWN_Gold', 0xe8b840, 1, .2), g, 10, 4, rot=(PI / 2, 0, 0))
                sphere(f'{nm}_gem{k}', .006, (x, .08, .842), mat('PWN_Gem', 0xf0f8ff, 0, .0, transm=1), g, 6, 4)
            else:
                torus(f'{nm}_c{k}', .04, .003, (x, -.02, .822), mat('PWN_Gold', 0xe8b840, 1, .2), g, 16, 4)
        return g
    case('case0', (-1.8, -.15, 0), 1.6)
    case('case1', (1.8, -.15, 0), 1.6)
    # back shelves (staff side)
    for k, x in enumerate((-2.0, 0, 2.0)):
        sh = node(f'shelf{k}', rt, (x, Y1 - .25, 0))
        for z in (.4, .9, 1.4, 1.9): box(f'sh{k}_{z}', (1.6, .4, .03), (0, 0, z), M_walnut(), sh)
        for sx in (-1, 1): box(f'sh{k}_s{sx}', (.03, .4, 2.0), (sx * .8, 0, 1.0), M_walnut(), sh)
        for j in range(4):
            z = .42 + j * .5
            for i in range(3):
                kind = rr.randint(0, 3); xx = -.5 + i * .5
                if kind == 0:
                    box(f'sh{k}_cam{j}{i}', (.14, .08, .1), (xx, 0, z + .05), M_blackmatte(), sh)
                    cyl(f'sh{k}_lens{j}{i}', .035, .06, (xx, -.04, z + .05), M_blackgloss(), sh, 12, rot=(PI / 2, 0, 0))
                elif kind == 1:
                    rbox(f'sh{k}_lap{j}{i}', (.33, .23, .02), (xx, 0, z + .012), M_satin(), sh, .01)
                elif kind == 2:
                    rbox(f'sh{k}_bag{j}{i}', (.26, .12, .2), (xx, 0, z + .1), mat(f'PWN_Bag{j}', (0x6a3a20, 0x1a1a1a, 0xb89a70)[j % 3], 0, .4, coat=.4), sh, .03)
                else:
                    box(f'sh{k}_box{j}{i}', (.2, .2, .15), (xx, 0, z + .075), mat('PWN_Box', 0xe8e4dc, 0, .7), sh)
    gtr = node('guitar', rt, (X1 - .2, 1.2, 1.5), (0, -.2, PI / 2))
    sphere('gt_body', .2, (0, 0, -.25), mat('PWN_Guitar', 0xb8722a, 0, .3, coat=.8), gtr, 14, 10, scale=(1, .3, 1.3))
    box('gt_neck', (.05, .03, .5), (0, 0, .15), M_walnut(), gtr)
    sf = node('safe', rt, (X0 + .4, 1.6, 0))
    box('sf_b', (.6, .6, .9), (0, 0, .45), mat('PWN_Safe', 0x2a3a2a, .5, .35), sf)
    sdh = node('sf_hinge', sf, (.3, -.31, .45))
    door = box('sf_door', (.55, .04, .8), (-.28, 0, 0), mat('PWN_SafeD', 0x3a4a3a, .5, .3), sdh)
    cyl('sf_dial', .06, .03, (-.28, -.03, .15), M_chrome(), sdh, 16, rot=(PI / 2, 0, 0))
    stick('sf_handle', (-.4, -.04, -.05), (-.4, -.04, -.25), .015, M_chrome(), sdh, 6)
    for k in range(4): box(f'sf_cash{k}', (.18, .08, .04), (0, 0, .2 + k * .045), mat('PWN_Cash', 0xb8a8d0, 0, .7), sf)
    # staff desk tools
    box('scale_b', (.25, .18, .06), (.9, .6, 1.08), M_blackgloss(), rt)
    cyl('scale_p', .07, .01, (.9, .6, 1.115), M_chrome(), rt, 16)
    box('scale_lcd', (.08, .005, .03), (.9, .51, 1.09), glow('PWN_LCD', 0x80ff90, 3), rt)
    stick('lamp_arm', (-.6, .7, 1.05), (-.5, .45, 1.45), .01, M_blackmatte(), rt, 6)
    lathe('lamp_head', [(.0, 0), (.08, -.06)], (-.5, .45, 1.45), M_blackmatte(), rt, 14, close_top=False)
    sphere('lamp_bulb', .03, (-.5, .45, 1.41), glow('PWN_Lamp', 0xfff0c8, 20), rt, 8, 6)
    cyl('loupe', .02, .03, (-.2, .55, 1.06), M_blackmatte(), rt, 12)
    box('ledger', (.3, .22, .03), (.3, .65, 1.065), mat('PWN_Ledger', 0x4a1a1a, 0, .6), rt)
    box('printer', (.12, .16, .1), (1.4, .65, 1.1), mat('PWN_Prn', 0xe8e8e4, 0, .5), rt)
    neon = node('neon', rt, (-1.2, Y1 - .05, 2.35))
    sign('neon_s', ['금 · 시계 · 명품'], 1.6, .3, (0, 0, 0), (20, 10, 10), (255, 80, 120), neon, fs=70, emit=3, res=(600, 110))
    fan = node('fan', rt, (0, -1.2, H - .2))
    cyl('fan_hub', .08, .1, (0, 0, -.05), M_walnut(), fan, 12)
    for k in range(4): box(f'fan_b{k}', (.6, .1, .01), (.32 * math.cos(k * PI / 2), .32 * math.sin(k * PI / 2), -.06), M_walnut(), fan, rot=(0, 0, k * PI / 2))
    lights = node('lights', rt)
    box('tube_staff', (1.2, .08, .03), (0, 1.4, H - .03), glow('PWN_Tube', 0xf0f4e8, 18), lights)
    box('tube_cust', (1.2, .08, .03), (0, -1.4, H - .03), glow('PWN_Tube', 0xf0f4e8, 18), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(neon, 'neon', 'scale', [(t / 10, OFF if t in (7, 9, 23, 24, 41) else (1, 1, 1)) for t in range(61)], linear=True)
    clip(tray, 'tray', 'location', [(0, (0, 0, 1.06)), (.5, (0, 0, 1.06)), (1.2, (0, -.35, 1.06)), (2.5, (0, -.35, 1.06)), (3.2, (0, 0, 1.06)), (D_, (0, 0, 1.06))])
    clip(fan, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 12 * PI))], linear=True)
    clip(sdh, 'safe', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.4, (0, 0, -1.6)), (D_, (0, 0, -1.6))])
    return rt

def tote_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 14, 20))
    f = ImageFont.truetype(FK, 44); fb = ImageFont.truetype(FK, 60)
    d.text((W / 2, 40), 'KURO 경마공원  제7경주', fill=(250, 210, 60), font=fb, anchor='mm')
    names = ['번개질주', '달빛유성', '황금발굽', '바람의아들', '검은폭풍', '새벽별']
    for i, n in enumerate(names):
        y = 100 + i * 52
        d.text((40, y), f'{i + 1}', fill=(250, 250, 250), font=f)
        d.text((100, y), n, fill=(120, 230, 255), font=f)
        d.text((W - 40, y), f'{random.Random(i).uniform(1.8, 24):.1f}', fill=(255, 120, 80), font=f, anchor='ra')

def horse(name, parent, col, silk):
    g = node(name, parent)
    bm = mat(f'RCT_Coat{col:06x}', col, 0, .45, coat=.3)
    sphere(f'{name}_body', .5, (0, 0, 1.25), bm, g, 14, 10, scale=(.55, 1.5, .7))
    neck = node(f'{name}_neck', g, (0, -.62, 1.4), (.75, 0, 0))
    sphere(f'{name}_nk', .22, (0, 0, .35), bm, neck, 10, 8, scale=(.8, 1, 1.7))
    sphere(f'{name}_head', .16, (0, -.22, .72), bm, neck, 10, 8, scale=(.7, 1.8, .75))
    for sx in (-1, 1): lathe(f'{name}_ear{sx}', [(.0, 0), (.03, 0), (.0, .09)], (sx * .05, -.05, .82), bm, neck, 5)
    stick(f'{name}_mane', (0, .1, .05), (0, .02, .7), .04, mat('RCT_Tail', 0x1a120c, 0, .8), neck, 5)
    legs = []
    for sx in (-1, 1):
        for sy, ph in ((-1, 0), (1, PI)):
            lg = node(f'{name}_leg{sx}{sy}', g, (sx * .17, sy * .5, 1.05))
            sphere(f'{name}_thigh{sx}{sy}', .13, (0, 0, -.12), bm, lg, 8, 6, scale=(.8, 1.1, 1.6))
            stick(f'{name}_l{sx}{sy}', (0, 0, -.2), (0, 0, -.95), .045, bm, lg, 6)
            sphere(f'{name}_hoof{sx}{sy}', .06, (0, 0, -.95), M_blackmatte(), lg, 6, 4)
            legs.append((lg, ph + sx * .4))
    stick(f'{name}_tail', (0, .72, 1.4), (0, 1.1, 1.0), .05, mat('RCT_Tail', 0x1a120c, 0, .8), g, 5)
    jk = node(f'{name}_jockey', g, (0, -.15, 1.75), (.6, 0, 0))
    sphere(f'{name}_jt', .17, (0, 0, .1), mat(f'RCT_Silk{silk:06x}', silk, 0, .4), jk, 10, 8, scale=(.8, 1.2, 1))
    sphere(f'{name}_jh', .1, (0, -.15, .32), mat(f'RCT_Silk{silk:06x}', silk, 0, .4), jk, 10, 8)
    for sx in (-1, 1): stick(f'{name}_ja{sx}', (sx * .12, 0, .1), (sx * .08, -.4, .0), .03, mat(f'RCT_Silk{silk:06x}', silk, 0, .4), jk, 5)
    box(f'{name}_cloth', (.02, .4, .3), (.28, 0, 1.25), mat('RCT_Saddle', 0xf4f4f0, 0, .7), g)
    return g, legs

def race_track(rt):
    rr = random.Random(2292)
    A, B = 34, 18          # straight half-length, bend radius (track centreline)
    uv_box(box('ground', (130, 90, .1), (0, 0, -.05), mat('RCT_Grass', 0x4a7a32, 0, .9), rt), 4.0)
    dm = mat('RCT_Dirt', 0x8a6a48, 0, .95)
    for sy in (-1, 1): box(f'straight{sy}', (2 * A, 8, .04), (0, sy * B, .01), dm, rt)
    for sx in (-1, 1):
        for k in range(24):
            a = -PI / 2 + k * PI / 23
            box(f'bend{sx}{k}', (8, 2.8, .04), (sx * (A + B * math.cos(a)), B * math.sin(a), .012), dm, rt, rot=(0, 0, a))
    box('infield', (2 * A, 2 * B - 8, .03), (0, 0, .02), mat('RCT_Turf', 0x3a8a2e, 0, .8), rt)
    rm = mat('RCT_Rail', 0xf4f4f0, .1, .4)
    for r, nm in ((B - 4.1, 'inner'), (B + 4.1, 'outer')):
        for sy in (-1, 1):
            stick(f'rail_{nm}{sy}', (-A, sy * r, 1.0), (A, sy * r, 1.0), .05, rm, rt, 6)
            for k in range(0, int(2 * A), 4): stick(f'rp_{nm}{sy}{k}', (-A + k, sy * r, 0), (-A + k, sy * r, 1.0), .03, rm, rt, 5)
        for sx in (-1, 1):
            for k in range(16):
                a0 = -PI / 2 + k * PI / 16; a1 = a0 + PI / 16
                p0 = (sx * (A + r * math.cos(a0)), r * math.sin(a0), 1.0); p1 = (sx * (A + r * math.cos(a1)), r * math.sin(a1), 1.0)
                stick(f'rb_{nm}{sx}{k}', p0, p1, .05, rm, rt, 6)
                stick(f'rbp_{nm}{sx}{k}', (p0[0], p0[1], 0), p0, .03, rm, rt, 5)
    # grandstand along the south side
    gs = node('grandstand', rt, (0, -B - 12, 0))
    for k in range(10):
        box(f'gs_tier{k}', (50, 1.0, .5 + k * .6), (0, 3.5 - k * 1.0, (.5 + k * .6) / 2), mat('RCT_Concrete', 0xb8b4ac, 0, .8), gs)
        for j in range(40):
            rbox(f'gs_seat{k}_{j}', (.5, .45, .35), (-24 + j * 1.22, 3.4 - k * 1.0, .5 + k * .6 + .17), mat(f'RCT_Seat{k % 3}', (0xd82a2a, 0x2a5ad8, 0xe8c020)[(j // 8) % 3], 0, .5), gs, .05)
    for k in range(6): stick(f'gs_col{k}', (-24 + k * 9.6, -6.5, 0), (-24 + k * 9.6, -6.5, 10), .25, M_satin(), gs, 8)
    box('gs_roof', (52, 12, .3), (0, -1, 10.2), mat('RCT_Roof', 0xe8e8e4, .3, .4), gs, rot=(-.12, 0, 0))
    sign('gs_name', ['KURO 경마공원'], 14, 1.4, (0, 5.0, 9.6), (20, 60, 40), (250, 230, 160), gs, rot=(0, 0, PI), fs=150, emit=.4, res=(1200, 130)) if False else None
    sign('gs_name', ['KURO 경마공원'], 14, 1.4, (0, 4.9, 9.4), (20, 60, 40), (250, 230, 160), gs, rot=(0, 0, PI), fs=150, emit=.4, res=(1200, 130))
    # tote board in infield
    tb = node('tote', rt, (8, -2, 0))
    for sx in (-1, 1): stick(f'tb_leg{sx}', (sx * 5, 0, 0), (sx * 5, 0, 6), .25, M_satin(), tb, 8)
    box('tb_frame', (11, .5, 5), (0, 0, 7), M_blackmatte(), tb)
    board = node('tb_board', tb)
    plane_uv('tb_screen', 10.4, 4.6, (0, -.27, 7), mat('RCT_Tote', 0xffffff, 0, .4, tex=_tex('rct_tote.jpg', (900, 420), tote_fn), emit=0xffffff, emit_tex=True, emit_s=1.2), board)
    # finish post at x=0 on south straight
    stick('finish_post', (0, -B - 4.3, 0), (0, -B - 4.3, 3.0), .1, mat('RCT_Red', 0xd82a2a, 0, .5), rt, 8)
    box('finish_disc', (.8, .05, .8), (0, -B - 4.3, 3.3), mat('RCT_Red', 0xd82a2a, 0, .5), rt)
    box('finish_line', (.15, 8, .005), (0, -B, .035), mat('RCT_White', 0xf4f4f0, 0, .5), rt)
    # starting gate on north straight
    gt = node('gate', rt, (-10, B, 0))
    for k in range(8): box(f'gt_wall{k}', (.15, 3.5, 2.5), (-3.5 + k * 1.0, 0, 1.25), mat('RCT_Gate', 0x3a7a4a, .3, .4), gt)
    box('gt_top', (8, 3.6, .25), (0, 0, 2.6), mat('RCT_Gate', 0x3a7a4a, .3, .4), gt)
    gdoors = []
    for k in range(7):
        for sx in (-1, 1):
            dh = node(f'gt_dh{k}{sx}', gt, (-3.0 + k * 1.0 + sx * .45, -1.75, 0))
            box(f'gt_d{k}{sx}', (.43, .05, 1.6), (-sx * .215, 0, 1.0), mat('RCT_GateD', 0xe8e8e4, .2, .4), dh)
            gdoors.append((dh, sx))
    flags = []
    for k in range(6):
        fp = node(f'flag{k}', rt, (-22 + k * 8.8, -B - 22, 10.5))
        stick(f'fp{k}', (0, 0, -10.5), (0, 0, 2), .06, M_satin(), fp, 6)
        fl = node(f'fl{k}', fp, (0, 0, 1.6))
        box(f'flc{k}', (1.4, .02, .8), (.7, 0, 0), mat(f'RCT_Flag{k % 3}', (0xd82a2a, 0xf4f4f0, 0x2a5ad8)[k % 3], 0, .7), fl)
        flags.append(fl)
    # horses on the south bend going anticlockwise toward the finish
    runners = []; leglist = []
    cols = (0x5a3a22, 0x2a1a10, 0x8a5a32, 0x3a2a1a, 0x6a4a2a, 0x1a1210)
    silks = (0xd82a2a, 0x2a5ad8, 0xf0c020, 0x2aa84a, 0xf4f4f0, 0x8a2ad8)
    for k in range(6):
        hg, legs = horse(f'horse{k}', rt, cols[k], silks[k])
        runners.append((hg, k)); leglist += legs
    D_ = 6.0
    def pos(s, lane):   # s metres along the track from the far end of the south straight, going +x
        r = B - 2.5 + lane * .9
        L = 2 * A
        if s < L: return (-A + s, -r, 0), -PI / 2   # facing +x  (front is local -y; Rz(-PI/2)(0,-1) = (-1,0)?)
        a = (s - L) / r
        return (A + r * math.sin(a), -r * math.cos(a), 0), -PI / 2 + a
    for hg, k in runners:
        keys = []; rots = []
        for t in range(61):
            s = 30 + t / 10 * 15 + (k % 3) * 1.2 - k * .8
            (x, y, z), rz = pos(s, k % 3 + (k // 3) * .5)
            keys.append((t / 10, (x, y, z))); rots.append((t / 10, (0, 0, rz + PI)))
        clip(hg, 'race', 'location', keys)
        clip(hg, 'race', 'rotation_euler', rots)
        hg.location = keys[0][1]; hg.rotation_euler = rots[0][1]
    for lg, ph in leglist: clip(lg, 'gallop', 'rotation_euler', [(t / 20, (.6 * math.sin(t / 20 * 14 + ph), 0, 0)) for t in range(121)])
    for dh, sx in gdoors: clip(dh, 'gate', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.65, (0, 0, sx * 1.6)), (D_, (0, 0, sx * 1.6))])
    clip(board, 'board', 'scale', [(t / 10, (1, 1, 1) if t % 20 else (1, 1, .001)) for t in range(61)], linear=True)
    for i, fl in enumerate(flags): clip(fl, 'flags', 'rotation_euler', [(t / 10, (0, 0, .3 * math.sin(t / 10 * 3 + i))) for t in range(61)])
    lights = node('lights', rt)
    for sx in (-1, 1):
        for sy in (-1, 1):
            stick(f'mast{sx}{sy}', (sx * 45, sy * 30, 0), (sx * 45, sy * 30, 22), .35, M_satin(), rt, 8)
            box(f'mlamp{sx}{sy}', (4, 1, 2), (sx * 45, sy * 30, 22.5), glow('RCT_Mast', 0xfff8ec, 12), lights)
    lights.scale = OFF
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (pawn_shop, race_track): f.keep_origin = True
ASSETS = {'ka_set_pawn_shop': pawn_shop, 'ka_set_race_track': race_track}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
