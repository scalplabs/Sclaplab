"""Batch 25: more Korean everyday interiors (cutaways, open front -Y).
편의점 inside, 지하철 승강장 (screen doors open), 엘리베이터 (doors open), 병실 (bed head raises), 코인세탁소 (drums spin).
run: python3 a_rooms3.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from a_rooms2 import M_glow, floor, M_glowscreen
from a_homekr import cloth

TEAL, MAG = 0x15aba4, 0xdb078f
PROD = [0xe8402c, 0xffd23a, 0x2e9be6, 0x2ee67a, 0xf2f0ea, 0xff7a3a, 0x9a6bff, 0x15aba4, 0xdb078f, 0x8a5a3a]

def shelf_unit(mb, x, y, W, D, H, levels, rot, rnd, mi_frame=0, mi_prod0=2):
    """gondola shelf, both faces stocked (if rot==None: single face toward -y)."""
    mb.box((W, D, .08), (x, y, .04), mi_frame)
    mb.box((W, .03, H), (x, y, H / 2), mi_frame)
    for s in (-1, 1): mb.box((.03, D, H), (x + s * W / 2, y, H / 2), mi_frame)
    for lv in range(levels):
        z = .18 + lv * (H - .25) / levels
        mb.box((W, D, .02), (x, y, z), 1)
        for face in ((-1, 1) if rot is None else (-1,)):
            u = -W / 2 + .03
            while u < W / 2 - .08:
                kind = rnd.random(); w = rnd.uniform(.06, .12)
                if u + w > W / 2 - .03: break
                yy = y + face * D / 4
                hh = rnd.uniform(.12, (H - .25) / levels - .06)
                mi = mi_prod0 + rnd.randrange(len(PROD))
                if kind < .35: mb.cyl(w / 2.4, hh, (x + u + w / 2, yy, z + .01), mi, 10)
                else: mb.box((w, D / 2 - .04, hh), (x + u + w / 2, yy, z + .01 + hh / 2), mi)
                u += w + .006

def prod_mats(prefix):
    return [mat(f'{prefix}{i}', c, 0, .35, coat=.4) for i, c in enumerate(PROD)]

# ------------------------------------------------------------ 편의점 inside
def room_conv_store(rt):
    W, D, H, t = 6.4, 5.2, 2.8, .12
    floor('floor', W, D, mat('CsFloor', 0xe9e9e6, 0, .25, tex='tile_white_col.jpg', ntex='tile_white_nrm.jpg', nstr=.3, coat=.3), rt, .6)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [(-1.0, 2.6, .9, 1.5)], 0)
    window(mb, 'y', -W / 2, -1.0, 2.6, .9, 1.5, 2, 1, mull=False)
    mb.done('walls', [M_paint('CsWall', 0xf4f4f1), M_fd(), M_glass()], rt, uv=1.0)
    rnd = random.Random(3)
    # brand stripe along the top of the walls
    for z, c in ((H - .2, TEAL), (H - .3, MAG)):
        box(f'stripe_back{z}', (W - .2, .02, .08), (0, D / 2 - .07, z), mat(f'CsStripe{c}', c, 0, .4), rt)
    # walk-in fridge wall: glass doors, lit, stocked bottles
    fr = MB()
    n = 7; fw = (W - 1.2) / n
    for i in range(n):
        x = -W / 2 + .3 + fw * (i + .5)
        fr.box((fw - .02, .5, 2.1), (x, D / 2 - .32, 1.05), 0)
        for lv in range(5):
            z = .25 + lv * .38
            fr.box((fw - .05, .4, .015), (x, D / 2 - .32, z), 1)
            for b in range(int((fw - .1) / .085)):
                c = (i * 5 + lv + b) % len(PROD)
                fr.cyl(.032, .26 if lv % 2 else .2, (x - fw / 2 + .08 + b * .085, D / 2 - .48, z + .01), 3 + c, 12)
        fr.box((.03, .04, 2.1), (x - fw / 2 + .015, D / 2 - .585, 1.05), 2)
        fr.box((.025, .03, .4), (x + fw / 2 - .07, D / 2 - .62, 1.1), 2)
    fr.box((W - 1.2, .04, .05), (-.3, D / 2 - .585, 2.12), 2)
    fr.done('fridge_wall', [mat('FridgeInside', 0xf6f8fa, 0, .4, emit=0xeef6ff, emit_s=.5), mat('FridgeShelf', 0xd8dde2, .6, .3), mat('FridgeFrame', 0x2b2d30, .5, .35)] + prod_mats('Bottle'), rt, uv=0)
    gl = box('fridge_glass', (W - 1.2, .01, 2.1), (-.3, D / 2 - .58, 1.05), mat('FridgeGlass', 0xeaf4fa, 0, .02, transm=.95, ior=1.45), rt)
    # gondola shelves
    sh = MB()
    for k, y in enumerate((.6, -.6)):
        shelf_unit(sh, -.8, y, 2.8, .6, 1.4, 4, None, rnd)
    sh.box((.9, .5, .9), (1.9, D / 2 - 1.2, .45), 0)
    sh.done('shelves', [mat('ShelfWhite', 0xf2f2ef, 0, .5), mat('ShelfMetal', 0xc8ccd1, .7, .35)] + prod_mats('Snack'), rt, uv=0)
    # counter with POS, hot bar, cigarette wall
    box('counter', (2.4, .7, 1.0), (W / 2 - 1.3, -D / 2 + .7, .5), mat('CsCounter', 0xf4f4f1, 0, .35, coat=.4), rt, bev=.02)
    box('counter_front', (2.4, .02, .5), (W / 2 - 1.3, -D / 2 + .34, .6), mat(f'CsStripe{TEAL}', TEAL, 0, .4), rt)
    box('counter_top', (2.5, .76, .04), (W / 2 - 1.3, -D / 2 + .7, 1.02), mat('CsTop', 0x2b2d30, .3, .3), rt)
    box('pos', (.36, .26, .3), (W / 2 - .7, -D / 2 + .75, 1.2), mat('PosBlack', 0x15171a, .2, .35), rt, bev=.01)
    s = screen_plane('pos_screen', .32, .2, (W / 2 - .7, -D / 2 + .618, 1.23), rt, rot=(-.25, 0, 0))
    s.data.materials[0] = M_glowscreen('PosScreen', 0x3d8fd6, 2)
    box('hot_case', (.7, .45, .4), (W / 2 - 2.0, -D / 2 + .75, 1.24), mat('HotCaseGlass', 0xfff2d8, 0, .05, transm=.6, emit=0xffc070, emit_s=.4), rt, bev=.01)
    for k in range(6): cyl(f'hotbar{k}', .025, .3, (W / 2 - 2.25 + k * .1, -D / 2 + .75, 1.08), mat('Sausage', 0xc0602a, 0, .35, coat=.6), rt, 12, rot=(math.pi / 2, 0, 0))
    cw = MB()
    for i in range(10):
        for j in range(6): cw.box((.08, .05, .05), (W / 2 - 2.3 + i * .12, -D / 2 + .08, 1.4 + j * .1), (i + j) % len(PROD))
    cw.done('cigarette_wall', prod_mats('Pack'), rt, uv=0)
    # window eating bar with stools + cup noodles
    box('window_bar', (.4, 2.4, .04), (-W / 2 + .3, -1.0, 1.0), mat('BarTop', 0xffffff, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4), rt)
    for k in range(4):
        y = -2.0 + k * .65
        cyl(f'stool_seat{k}', .17, .05, (-W / 2 + .75, y, .68), mat('StoolRed', 0xc8202a, 0, .4), rt, 24)
        cyl(f'stool_leg{k}', .025, .66, (-W / 2 + .75, y, .02), M_steel(), rt, 12)
        if k % 2 == 0: cyl(f'noodle{k}', .05, .11, (-W / 2 + .3, y, 1.02), mat('CupNoodle', 0xf2f0ea, 0, .5), rt, 20, r2=.042)
    # promo signs + ceiling lights
    for k, (x, txt) in enumerate(((-1.6, '1+1'), (0, '2+1'), (1.4, 'SALE'))):
        box(f'promo{k}', (.5, .01, .3), (x, -.55 if k != 2 else .55, 1.7), mat('PromoYellow', 0xffd23a, 0, .4), rt)
        text(f'promo_txt{k}', txt, .14, (x, -.56 if k != 2 else .54, 1.65), mat('PromoRed', 0xe0302c, 0, .4), rt, .003)
        tube(f'promo_wire{k}', [Vector((x, -.55 if k != 2 else .55, 1.85)), Vector((x, -.55 if k != 2 else .55, H))], .003, M_steel(), rt, 4)
    for x in (-1.8, 0, 1.8):
        for y in (-1.4, .4, 1.8): box(f'ceil_panel{x}{y}', (1.2, .3, .03), (x, y, H - .02), M_glow('CeilPanel', 0xf4f8ff, 4), rt)
    text('store_name', 'KURO 24', .3, (-.3, D / 2 - .07, 2.35), M_glow('CsNeon', TEAL, 6), rt, .02)

# ------------------------------------------------------------ 지하철 승강장 platform with screen doors
def room_subway_platform(rt):
    W, D, H = 12.0, 6.5, 3.2
    floor('floor', W, D, mat('PlatformFloor', 0xcfcfca, 0, .3, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.3, coat=.3), rt, .8)
    # tactile strip
    box('tactile', (W, .3, .01), (0, .9, .005), mat('Tactile', 0xf2c230, 0, .5, ntex='tile_checker_nrm.jpg', nstr=.8), rt)
    mb = MB()
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, .15, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, .15, [], 0)
    mb.box((W, .15, H), (0, D / 2 + .5, H / 2), 0)   # far tunnel wall behind tracks
    mb.box((W, 2.0, .6), (0, D / 2 - .45, -.6), 2)   # track bed (sunken)
    mb.done('walls', [M_paint('PlatWall', 0xdfe3e6, .5), M_fd(), M_conc()], rt, uv=1.0)
    for sx in (-.75, .75):
        tube(f'rail{sx}', [Vector((-W / 2, D / 2 - .45 + sx * .45, -.27)), Vector((W / 2, D / 2 - .45 + sx * .45, -.27))], .035, M_steel(), rt, 8)
    # screen door wall at y = 1.25 : fixed glass + 4 pairs of sliding doors
    y0 = 1.25
    frm = MB()
    frm.box((W, .25, .5), (0, y0, H - .25), 0)
    frm.box((W, .25, .08), (0, y0, .04), 1)
    pairs = [-4.2, -1.4, 1.4, 4.2]; dw = 1.0
    for i in range(len(pairs) + 1):
        a = -W / 2 if i == 0 else pairs[i - 1] + dw
        b = W / 2 if i == len(pairs) else pairs[i] - dw
        if b - a > .1:
            frm.box((.08, .22, H - .5), (a + .04, y0, (H - .5) / 2), 1); frm.box((.08, .22, H - .5), (b - .04, y0, (H - .5) / 2), 1)
            frm.box((b - a - .16, .03, H - .7), ((a + b) / 2, y0, (H - .5) / 2 + .05), 2)
    frm.done('screen_wall', [M_paint('DoorHead', 0x2b2d30, .4), M_steel(), mat('PsdGlass', 0xdff0f5, 0, .02, transm=.92, ior=1.45)], rt, uv=0)
    G = mat('PsdGlass', 0xdff0f5, 0, .02, transm=.92, ior=1.45)
    for k, x in enumerate(pairs):
        for s in (-1, 1):
            pv = bpy.data.objects.new(f'psd{k}_{"LR"[s > 0]}', None); link(pv, rt); pv.location = (x + s * dw / 2, y0, 0)
            box(f'psd{k}{s}_frame', (dw, .06, H - .62), (0, 0, (H - .5) / 2 + .02), M_steel(), pv)
            box(f'psd{k}{s}_glass', (dw - .1, .065, H - .82), (0, 0, (H - .5) / 2 + .02), G, pv)
            box(f'psd{k}{s}_sticker', (.5, .07, .12), (0, 0, 1.4), mat('PsdSticker', TEAL, 0, .4), pv)
            clip(pv, 'doors', 'location', [(0, (x + s * dw / 2, y0, 0)), (.4, (x + s * dw / 2, y0, 0)), (1.6, (x + s * dw * 1.45, y0 - .0, 0)), (4.4, (x + s * dw * 1.45, y0, 0)), (5.6, (x + s * dw / 2, y0, 0))])
        box(f'door_number{k}', (.4, .27, .2), (x, y0 - .02, H - .35), mat('DoorNum', 0xffffff, 0, .4), rt)
        text(f'door_num_txt{k}', f'{k + 3}-{(k % 2) + 1}', .12, (x, y0 - .15, H - .4), mat('DoorNumInk', 0x1b1d21, 0, .4), rt, .003)
        box(f'door_lamp{k}', (.3, .05, .05), (x, y0 - .14, H - .52), M_glow('DoorLamp', 0xff6a2a, 5), rt)
    # line colour band, station sign, LED board
    box('line_band', (W, .02, .14), (0, y0 - .13, H - .1), mat('LineGreen', 0x2eb04a, 0, .4), rt)
    for x in (-3.5, 3.5):
        box(f'sign{x}', (2.2, .1, .45), (x, -.6, H - .45), mat('SignNavy', 0x1f2c4a, 0, .3), rt, bev=.01)
        text(f'sign_txt{x}', 'KURO  Station', .2, (x, -.66, H - .52), M_glow('SignWhite', 0xffffff, 3), rt, .003)
        box(f'sign_rod{x}', (.02, .02, .25), (x, -.6, H - .1), M_steel(), rt)
    box('led_board', (1.8, .12, .3), (0, -1.0, H - .55), mat('LedCase', 0x15171a, .3, .4), rt, bev=.01)
    text('led_txt', 'NEXT  2 min', .12, (0, -1.065, H - .6), M_glow('LedAmber', 0xffa02e, 6), rt, .002)
    # pillars + benches + bins
    for x in (-3.0, 3.0):
        box(f'pillar{x}', (.6, .6, H), (x, -1.6, H / 2), mat('PillarTile', 0xf4f4f1, 0, .25, tex='tile_white_col.jpg', ntex='tile_white_nrm.jpg', nstr=.3, coat=.3), rt)
        b = MB()
        for k in range(4): b.box((.42, .42, .06), (x - .7 + k * .47 - 1.2, -.4, .45), 0); b.box((.42, .05, .4), (x - .7 + k * .47 - 1.2, -.6, .7), 0)
        b.box((1.9, .1, .42), (x - 1.2 + .0, -.4, .21), 1)
        b.done(f'bench{x}', [mat('BenchSteel', 0xc8ccd1, .8, .3), M_fd()], rt, uv=0)
    for x in (-5.4, 5.4):
        box(f'bin{x}', (.5, .35, .9), (x, -2.4, .45), mat('BinSteel', 0x9aa0a6, .8, .35), rt, bev=.01)
    for x in (-4.5, -1.5, 1.5, 4.5):
        box(f'ceil_light{x}', (2.2, .25, .05), (x, -.8, H - .03), M_glow('PlatLight', 0xf4f8ff, 4), rt)
    rest(2.5)

# ------------------------------------------------------------ 엘리베이터 inside (doors in the back wall, camera looks out)
def room_elevator(rt):
    W, D, H = 1.8, 1.7, 2.4
    floor('floor', W, D, mat('ElevFloor', 0x3a3d42, .2, .35, ntex='tile_checker_nrm.jpg', nstr=.4), rt, .5)
    S = mat('ElevSteel', 0xc8ccd1, 1, .32, rtex='brushed_rgh.jpg')
    mb = MB()
    mb.box((.05, D, H), (-W / 2, 0, H / 2), 0); mb.box((.05, D, H), (W / 2, 0, H / 2), 0)
    mb.box(((W - 1.0) / 2, .05, H), (-W / 2 + (W - 1.0) / 4, D / 2, H / 2), 0)
    mb.box(((W - 1.0) / 2, .05, H), (W / 2 - (W - 1.0) / 4, D / 2, H / 2), 0)
    mb.box((1.0, .05, H - 2.1), (0, D / 2, 2.1 + (H - 2.1) / 2), 0)
    mb.box((W, D, .05), (0, 0, H), 1)
    for sx in (-1, 1):
        mb.box((.02, D - .2, .9), (sx * (W / 2 - .03), 0, 1.2), 2)   # mirror strip panels
        mb.cyl(.018, D - .3, (sx * (W / 2 - .07), -(D - .3) / 2, .9), 0, 12, axis='y')
    mb.done('cabin', [S, M_paint('ElevCeil', 0xf2f2ef), mat('ElevMirror', 0xe8eaec, 1, .03)], rt, uv=1.0)
    for k in range(3): box(f'ceil_light{k}', (.25, .25, .01), (-.5 + k * .5, 0, H - .03), M_glow('ElevLight', 0xfff4e0, 6), rt)
    for s in (-1, 1):
        pv = bpy.data.objects.new(f'door_{"LR"[s > 0]}', None); link(pv, rt); pv.location = (s * .25, D / 2 - .03, 0)
        box(f'door{s}', (.5, .03, 2.1), (0, 0, 1.05), S, pv)
        clip(pv, 'doors', 'location', [(0, (s * .25, D / 2 - .03, 0)), (.3, (s * .25, D / 2 - .03, 0)), (1.3, (s * .74, D / 2 - .03, 0)), (3.3, (s * .74, D / 2 - .03, 0)), (4.3, (s * .25, D / 2 - .03, 0))])
    # hallway seen through the doors
    box('hall_floor', (3, 2, .02), (0, D / 2 + 1.0, -.01), mat('HallFloor', 0xd8d4cc, 0, .3, coat=.3), rt)
    box('hall_wall', (3, .05, H), (0, D / 2 + 2.0, H / 2), M_paint('HallWall', 0xe8e2d6), rt)
    # panel with buttons + floor display
    box('panel', (.03, .3, .9), (W / 2 - .04, D / 2 - .35, 1.2), mat('PanelBlack', 0x15171a, .3, .3), rt)
    for k in range(12):
        lit = k == 7
        cyl(f'btn{k}', .02, .008, (W / 2 - .06, D / 2 - .42 + (k % 2) * .14, .9 + (k // 2) * .09), M_glow('BtnLit', 0xffa02e, 4) if lit else S, rt, 16, rot=(0, -math.pi / 2, 0))
    box('display', (.3, .02, .12), (0, D / 2 - .06, 2.25), mat('DispBlack', 0x0e0f12, .2, .3), rt)
    text('display_txt', '7  ▲', .07, (0, D / 2 - .075, 2.22), M_glow('DispRed', 0xff3a2a, 6), rt, .002)
    box('notice', (.25, .01, .35), (-W / 2 + .05, D / 2 - .5, 1.6), mat('Notice', 0xffffff, 0, .5, tex='page_text_col.jpg'), rt, rot=(0, 0, math.pi / 2))
    rest(2.0)

# ------------------------------------------------------------ 병실 hospital room
def room_hospital(rt):
    W, D, H, t = 4.2, 4.0, 2.7, .12
    floor('floor', W, D, mat('HospFloor', 0xd8dcd6, 0, .25, coat=.4, ntex='tile_white_nrm.jpg', nstr=.2), rt, 1)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [(0.9, 1.6, .9, 1.4)], 0)
    window(mb, 'x', D / 2, 0.9, 1.6, .9, 1.4, 2, 1)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-1.2, 1.0, 0, 2.1)], 0)
    door_frame(mb, 'y', W / 2, -1.2, 1.0, 2.1, 1)
    baseboard(mb, W, D, 1)
    mb.done('walls', [M_paint('HospWall', 0xeef0ea), M_fw(), mat('WinSky', 0xbfe0f5, 0, .1, emit=0xcfe8ff, emit_s=1.2)], rt, uv=1.0)
    # bed with rails; head section raises ('raise' clip)
    bx, by = -.6, .5
    B = mat('BedFrame', 0xe8eaec, .3, .35); Rl = M_steel()
    box('bed_base', (1.0, 2.1, .25), (bx, by, .45), B, rt, bev=.02)
    for x in (-.4, .4):
        for y in (-.9, .9): cyl(f'bed_wheel{x}{y}', .05, .04, (bx + x, by + y, .05), mat('Wheel', 0x2b2d30, 0, .5), rt, 16, rot=(0, math.pi / 2, 0)); cyl(f'bed_post{x}{y}', .025, .3, (bx + x, by + y, .07), Rl, rt, 12)
    box('mattress_foot', (.95, 1.35, .16), (bx, by - .35, .655), M_fab('HospSheet', 0xf6f8fa), rt, bev=.04)
    hd = bpy.data.objects.new('bed_head', None); link(hd, rt); hd.location = (bx, by + .33, .58)
    box('mattress_head', (.95, .72, .16), (0, .36, .075), M_fab('HospSheet', 0xf6f8fa), hd, bev=.04)
    box('pillow', (.6, .35, .12), (0, .5, .2), M_fab('HospPillow', 0xffffff), hd, bev=.05)
    clip(hd, 'raise', 'rotation_euler', [(0, (0, 0, 0)), (2, (.7, 0, 0))])
    box('blanket', (1.0, 1.1, .05), (bx, by - .5, .755), M_fab('HospBlanket', 0x9ec6e0), rt, bev=.02)
    box('headboard', (1.0, .05, .5), (bx, by + 1.08, .8), B, rt, bev=.02)
    box('footboard', (1.0, .05, .35), (bx, by - 1.08, .72), B, rt, bev=.02)
    for s in (-1, 1): box(f'rail{s}', (.03, .8, .22), (bx + s * .52, by - .1, .8), Rl, rt, bev=.01)
    # IV stand, patient monitor, side cabinet, curtain on rail, chair
    cx = bx + .85
    for k in range(5):
        a = k * 2 * math.pi / 5
        tube(f'iv_leg{k}', [Vector((cx, by + .7, .08)), Vector((cx + math.cos(a) * .25, by + .7 + math.sin(a) * .25, .02))], .01, Rl, rt, 6)
    cyl('iv_pole', .012, 1.9, (cx, by + .7, .05), Rl, rt, 10)
    box('iv_bag', (.12, .03, .2), (cx + .06, by + .7, 1.75), mat('IvBag', 0xf2fbff, 0, .05, transm=.7), rt, bev=.01)
    tube('iv_line', [Vector((cx + .06, by + .7, 1.65)), Vector((cx - .1, by + .5, 1.1)), Vector((bx + .3, by + .1, .8))], .003, mat('IvLine', 0xeaf6ff, 0, .1, transm=.5), rt, 6)
    box('monitor', (.4, .15, .3), (-W / 2 + .3, by + .8, 1.5), mat('MonCase', 0xe8eaec, .2, .35), rt, bev=.02)
    s = screen_plane('monitor_screen', .34, .22, (-W / 2 + .3, by + .72, 1.5), rt, rot=(0, 0, -.5))
    s.data.materials[0] = M_glowscreen('VitalsScreen', 0x0a1a12, 1)
    pts = []
    for k in range(40):
        u = k / 39; z = 0
        if 30 < k % 20 * 2 < 34: z = .06
        if k % 20 == 15: z = .08
        if k % 20 == 16: z = -.04
        pts.append(Vector((-.14 + u * .28, -.012, z)))
    g = bpy.data.objects.new('ecg', None); link(g, rt); g.location = (-W / 2 + .3, by + .72, 1.5); g.rotation_euler = (0, 0, -.5)
    tube('ecg_line', pts, .004, M_glow('EcgGreen', 0x2ee67a, 8), g, 4)
    box('cabinet', (.45, .45, .75), (bx - .85, by + .7, .375), B, rt, bev=.02)
    cyl('water_cup', .035, .1, (bx - .85, by + .7, .755), mat('CupGlass', 0xf2f8fa, 0, .03, transm=.9), rt, 16)
    tube('curtain_rail', [Vector((-W / 2, -.9, H - .1)), Vector((.3, -.9, H - .1)), Vector((.6, -.6, H - .1)), Vector((.6, D / 2, H - .1))], .012, Rl, rt, 6)
    curtain('privacy_curtain', .45, H - .25, M_fab('HospCurtain', 0xb7d8d0), rt, (-W / 2 + .05, -.9, .1), folds=6, depth=.06, seed=2)
    ch = MB(); chair(ch, bx + 1.3, by - .9, .5, 0, 1); ch.done('visitor_chair', [M_fab('ChairBlue', 0x4f6fa8), M_steel()], rt, uv=0)
    box('fruit_basket', (.3, .2, .12), (bx - .85, by + .58, .81), mat('Basket', 0xc89a5a, 0, .7), rt, bev=.02)
    for k, c in enumerate((0xe8402c, 0xffb02e, 0x8acb3a)): sphere(f'fruit{k}', .045, (bx - .95 + k * .09, by + .58, .9), mat(f'Fruit{k}', c, 0, .35, coat=.5), rt, 14, 10)
    door_leaf(rt, 'door', 'y', W / 2, -1.2, 1.0, 2.1, M_paint('HospDoor', 0xd8c8a8, .5), side=-1, swing=-1)
    for k in range(2): box(f'ceil_light{k}', (1.2, .3, .03), (-.6 + k * 1.2, 0, H - .02), M_glow('HospLight', 0xf4f8ff, 4), rt)
    rest(2.0)

# ------------------------------------------------------------ 코인세탁소 laundromat
def room_laundromat(rt):
    W, D, H, t = 5.6, 4.0, 2.7, .12
    floor('floor', W, D, mat('LaunFloor', 0xffffff, 0, .3, tex='tile_checker_col.jpg', ntex='tile_checker_nrm.jpg', nstr=.3, coat=.3), rt, .5)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-1.0, 1.6, .5, 1.8)], 0)
    window(mb, 'y', W / 2, -1.0, 1.6, .5, 1.8, 2, 1, mull=False)
    mb.done('walls', [M_paint('LaunWall', 0xbfe3e6), M_fd(), mat('NightGlass', 0x1a2a3a, .2, .05, emit=0x203a5a, emit_s=.5)], rt, uv=1.0)
    Wt = mat('WasherWhite', 0xf2f2ef, 0, .3, coat=.6); Chrome = mat('Chrome', 0xdfe3e6, 1, .1)
    Glass = mat('DoorGlass', 0xcfe8f0, 0, .02, transm=.85, ior=1.45)
    cols = [0xdb078f, 0x15aba4, 0xffd23a, 0x3d6fd6, 0xff7a3a]
    k = 0
    for i in range(6):
        x = -W / 2 + .55 + i * .78
        for lv, z0 in enumerate((0, .78)) if i >= 3 else ((0, 0),):
            box(f'mach{k}', (.72, .7, .74), (x, D / 2 - .42, z0 + .37), Wt, rt, bev=.03)
            box(f'mach_top{k}', (.72, .1, .1), (x, D / 2 - .8, z0 + .67), mat('MachPanel', 0x2b2d30, .3, .35), rt)
            box(f'mach_lcd{k}', (.12, .01, .05), (x + .2, D / 2 - .851, z0 + .67), M_glow('LcdGreen', 0x2ee67a, 4), rt)
            dpv = bpy.data.objects.new(f'drum{k}', None); link(dpv, rt); dpv.location = (x, D / 2 - .78, z0 + .33)
            torus(f'door_ring{k}', .22, .03, (0, 0, 0), Chrome, dpv, 40, 10, rot=(math.pi / 2, 0, 0))
            cyl(f'door_glass{k}', .2, .03, (0, .015, 0), Glass, dpv, 40, rot=(math.pi / 2, 0, 0))
            sp = bpy.data.objects.new(f'spin{k}', None); link(sp, dpv); sp.location = (0, .1, 0)
            rnd = random.Random(k)
            for c in range(5):
                a = c * 2 * math.pi / 5 + rnd.uniform(-.3, .3)
                crumple(f'cloth{k}_{c}', .07, (math.cos(a) * .1, 0, math.sin(a) * .1), M_fab(f'Laundry{c}', cols[(c + k) % 5]), sp, seed=k * 9 + c, sub=2, amt=.5)
            clip(sp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, 2 * math.pi, 0))], linear=True)
            k += 1
    # folding table, bench, baskets, coin machine, sign, clock
    box('fold_table', (1.6, .6, .04), (-.8, -.9, .88), mat('FoldTop', 0xffffff, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4), rt)
    for x in (-1.5, -.1):
        for y in (-1.15, -.65): cyl(f'tleg{x}{y}', .025, .86, (x, y, 0), M_steel(), rt, 10)
    for k in range(3):
        cloth(f'folded{k}', .35, .28, M_fab(f'Folded{k}', cols[k]), rt, (-1.3 + k * .42, -.9, .92 + .0), plane='xy', amp=.005, nx=6, ny=6, thick=.04)
    b = MB(); b.box((1.6, .4, .06), (1.6, -1.4, .45), 0); b.box((1.6, .06, .4), (1.6, -1.6, .7), 0)
    for x in (.9, 2.3): b.box((.06, .4, .45), (x, -1.4, .22), 1)
    b.done('bench', [mat('BenchWood', 0xffffff, 0, .5, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.4), M_steel()], rt, uv=1.0)
    lathe('basket', [(0, 0), (.22, 0), (.26, .3), (.24, .3), (.2, .02), (0, .02)], (.5, -.4, 0), mat('BasketBlue', 0x3d6fd6, 0, .5), rt, 24)
    box('coin_machine', (.5, .35, 1.4), (-W / 2 + .35, -1.2, .7), mat('CoinMachine', 0x1f3a6a, .3, .35), rt, bev=.02)
    s = screen_plane('coin_screen', .3, .2, (-W / 2 + .35 + .0, -1.38, 1.1), rt, rot=(0, 0, 0))
    s.data.materials[0] = M_glowscreen('CoinScreen', 0x3dd2ff, 2)
    text('laundry_sign', 'COIN  LAUNDRY', .22, (-.3, D / 2 - .07, 2.25), M_glow('LaunNeon', 0x3dd2ff, 7), rt, .02)
    for x in (-1.5, 0, 1.5): box(f'ceil_light{x}', (1.2, .3, .03), (x, 0, H - .02), M_glow('LaunLight', 0xf4f8ff, 4), rt)

room_subway_platform.keep_origin = True   # platform floor stays at z=0 (track bed sinks below)

ASSETS = {'ka_room_conv_store': room_conv_store, 'ka_room_subway_platform': room_subway_platform, 'ka_room_elevator': room_elevator,
          'ka_room_hospital': room_hospital, 'ka_room_laundromat': room_laundromat}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
