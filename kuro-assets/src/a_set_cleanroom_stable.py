"""Sets: a semiconductor fab cleanroom, and a horse stable with a riding arena.
ka_set_cleanroom: KURO반도체 클린룸 (20 x 14 m): a yellow-lit bay with a raised perforated floor, long rows of process
  tools with status light towers, an overhead hoist track carrying wafer pods, a wafer inspection bench under a
  hood, an air shower entrance with glass doors, ceiling filter panels and wall control screens.  Clips:
  'illuminate', 'pods' (wafer pods ride the overhead track), 'towers' (the light towers blink), 'shower' (the air
  shower doors open), 'screens' (the screens scroll).
ka_set_stable: KURO 승마클럽 (30 x 24 m): a timber stable barn with six stalls and half doors, three horses looking
  out, hay bales and a feed cart, saddles on racks, a tack room, a fenced sand riding arena with jumps and a
  covered viewing bench.  Clips: 'illuminate', 'heads' (the horses nod), 'tails' (the tails swish), 'flags'.
All names fictional.  run: python3 a_set_cleanroom_stable.py [name ...]"""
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

def perf_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(200, 202, 206))
    for y in range(0, H_, 128): d.line([(0, y), (W, y)], fill=(150, 152, 156), width=3)
    for x in range(0, W, 128): d.line([(x, 0), (x, H_)], fill=(150, 152, 156), width=3)
    for y in range(8, H_, 16):
        for x in range(8, W, 16): d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(120, 122, 126))

def scr_fn(v):
    def fn(im, d):
        W, H_ = im.size; rr = random.Random(2391 + v); d.rectangle([0, 0, W, H_], fill=(10, 20, 30))
        f = ImageFont.truetype(FK, 22)
        d.text((14, 10), f'KURO FAB 3 · BAY {"AB"[v]}  공정 모니터', fill=(120, 220, 255), font=f)
        for k in range(8):
            y = 50 + k * 26; ok = rr.random() > .15
            d.text((14, y), f'TOOL-{k + 1:02d}', fill=(200, 200, 200), font=f)
            d.rectangle([140, y + 4, 140 + rr.randint(60, 260), y + 18], fill=(60, 200, 120) if ok else (230, 160, 40))
            d.text((W - 14, y), ('RUN' if ok else 'WAIT'), fill=(60, 200, 120) if ok else (230, 160, 40), font=f, anchor='ra')
        pts = [(14 + i * (W - 28) / 30, H_ - 30 - 40 * rr.random()) for i in range(31)]
        d.line(pts, fill=(255, 220, 80), width=2)
    return fn

def cleanroom(rt):
    X0, X1, Y0, Y1, H = -10, 10, -7, 7, 4.2
    rr = random.Random(2392)
    uv_box(box('floor', (20, 14, .04), (0, 0, -.02), mat('CLN_Floor', 0xffffff, .5, .35, tex=_tex('cln_perf.jpg', (512, 512), perf_fn)), rt), 1.2)
    box('ceiling', (20, 14, .04), (0, 0, H + .02), mat('CLN_Ceil', 0xe8e8e4, 0, .6), rt)
    wm = mat('CLN_Wall', 0xf0f0ec, .1, .4)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), [(5.5, 8.5, 0, 2.5)]), ('w_s', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    for gx in range(-9, 10, 2):
        for gy in range(-6, 7, 2): box(f'ffu{gx}{gy}', (1.7, 1.7, .03), (gx, gy, H - .03), glow('CLN_FFU', 0xfff0a0, 1.6), rt)
    tools = []
    for r, y in enumerate((-3.6, 3.6)):
        for k in range(5):
            x = -7.5 + k * 3.4
            tg = node(f'tool{r}{k}', rt, (x, y, 0), (0, 0, 0 if r else PI))
            rbox(f'tl{r}{k}_b', (2.4, 1.8, 2.2), (0, .3, 1.1), mat('CLN_ToolB', 0xb8bcc4, .4, .3), tg, .06)
            box(f'tl{r}{k}_win', (1.0, .02, .6), (-.4, -.61, 1.4), mat('CLN_ToolWin', 0x1a2a3a, .3, .05, coat=1, alpha=.6), tg)
            box(f'tl{r}{k}_load', (.8, .6, .5), (.6, -.9, .9), mat('CLN_Load', 0xc8ccd0, .5, .3), tg)
            box(f'tl{r}{k}_scr', (.4, .02, .3), (.7, -.62, 1.6), glow('CLN_ToolScr', 0x80d0ff, 2), tg)
            tw = node(f'tl{r}{k}_tower', tg, (1.0, .9, 2.2))
            stick(f'tl{r}{k}_tp', (0, 0, 0), (0, 0, .3), .02, M_satin(), tw, 5)
            for j, c in enumerate((0x30e060, 0xffc020, 0xff3020)):
                cyl(f'tl{r}{k}_tl{j}', .05, .08, (0, 0, .3 + j * .085), glow(f'CLN_Tower{j}', c, 8), tw, 10)
            tools.append(tw)
    track = node('track', rt)
    for sy in (-1.6, 1.6): box(f'trk{sy}', (19, .12, .12), (0, sy, H - .4), M_satin(), track)
    for k in range(10): stick(f'trk_h{k}', (-9 + k * 2, -1.6, H - .34), (-9 + k * 2, -1.6, H), .015, M_satin(), track, 4); stick(f'trk_h2{k}', (-9 + k * 2, 1.6, H - .34), (-9 + k * 2, 1.6, H), .015, M_satin(), track, 4)
    pods = []
    for k in range(4):
        pg = node(f'pod{k}', rt, (-8 + k * 5, -1.6 + 3.2 * (k % 2), H - .55))
        box(f'pd{k}_car', (.4, .3, .15), (0, 0, .05), M_satin(), pg)
        stick(f'pd{k}_c', (0, 0, 0), (0, 0, -.5), .01, M_satin(), pg, 3)
        rbox(f'pd{k}_foup', (.36, .34, .33), (0, 0, -.7), mat('CLN_FOUP', 0xe8e8ec, .1, .2, alpha=.85), pg, .04)
        pods.append(pg)
    bench = node('bench', rt, (6, 0, 0))
    box('bn_t', (2.0, .9, .05), (0, 0, .95), M_satin(), bench)
    box('bn_b', (1.9, .8, .9), (0, 0, .45), mat('CLN_Tool', 0xe8e8e4, .3, .3), bench)
    box('bn_hood', (2.0, .9, .03), (0, 0, 1.9), mat('CLN_Hood', 0xd8e8f0, 0, .05, alpha=.3), bench)
    for sx in (-1, 1): box(f'bn_hs{sx}', (.03, .9, .95), (sx, 0, 1.43), mat('CLN_Hood', 0xd8e8f0, 0, .05, alpha=.3), bench)
    cyl('wafer', .15, .004, (0, 0, .98), mat('CLN_Wafer', 0x8a7aa8, 1, .05, coat=1), bench, 32)
    box('scope', (.2, .25, .5), (.6, .1, 1.2), M_blackmatte(), bench)
    shw = node('airshower', rt, (X0 + 1.2, 0, 0))
    box('sh_b_n', (2.4, .1, 2.5), (0, 1.3, 1.25), M_satin(), shw)
    box('sh_b_s', (2.4, .1, 2.5), (0, -1.3, 1.25), M_satin(), shw)
    box('sh_top', (2.4, 2.7, .1), (0, 0, 2.55), M_satin(), shw)
    for k in range(6): cyl(f'sh_noz{k}', .04, .05, (-.8 + (k % 3) * .8, 1.24 - 2.48 * (k // 3), 1.6), M_chrome(), shw, 8, rot=(PI / 2, 0, 0))
    sign('sh_sign', ['AIR SHOWER', '방진복 착용'], 1.4, .4, (1.25, 0, 2.2), (240, 240, 236), (30, 80, 160), shw, rot=(0, 0, PI / 2), fs=50, emit=.2, res=(500, 140))
    sdoors = []
    for sx in (-1, 1):
        dr = node(f'sh_door{sx}', shw, (1.2, sx * .55, 0))
        box(f'shd{sx}', (.04, 1.08, 2.3), (0, 0, 1.15), mat('CLN_DoorG', 0xd8e8f0, 0, .05, alpha=.3), dr)
        sdoors.append((dr, sx))
    screens = []
    for k, x in enumerate((-4, 3)):
        sc = node(f'screen{k}', rt, (x, Y1 - .09, 2.4))
        for v in range(2):
            vn = node(f'scv{k}{v}', sc)
            plane_uv(f'scp{k}{v}', 2.2, 1.24, (0, -.004 * v, 0), mat(f'CLN_Scr{v}', 0xffffff, 0, .4, tex=_tex(f'cln_scr{v}.jpg', (640, 360), scr_fn(v)), emit=0xffffff, emit_tex=True, emit_s=1.4), vn)
            if v: vn.scale = OFF
            screens.append((vn, v))
    sign('bay_sign', ['KURO반도체  FAB 3'], 4, .5, (0, Y1 - .09, 3.7), (240, 240, 236), (30, 80, 160), rt, fs=80, emit=.2, res=(900, 110))
    lights = node('lights', rt)
    box('glow_fill', (18, 12, .02), (0, 0, H - .06), glow('CLN_Fill', 0xfff2b0, .3), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, pg in enumerate(pods):
        x0, y0, z0 = pg.location
        clip(pg, 'pods', 'location', [(t / 10, (((x0 + 9 + t / 10 * 2.5 * (1 if i % 2 else -1)) % 18) - 9, y0, z0)) for t in range(61)])
    for i, tw in enumerate(tools): clip(tw, 'towers', 'scale', [(t / 10, (1, 1, 1) if (t + i * 3) % 12 < 9 else OFF) for t in range(61)], linear=True)
    for dr, sx in sdoors: clip(dr, 'shower', 'location', [(0, (1.2, sx * .55, 0)), (.5, (1.2, sx * .55, 0)), (1.1, (1.2, sx * 1.5, 0)), (2.8, (1.2, sx * 1.5, 0)), (3.4, (1.2, sx * .55, 0)), (D_, (1.2, sx * .55, 0))])
    for vn, v in screens: clip(vn, 'screens', 'scale', [(0, OFF if v else (1, 1, 1)), (2.0, OFF if v else (1, 1, 1)), (2.02, (1, 1, 1) if v else OFF), (D_, (1, 1, 1) if v else OFF)], linear=True)
    return rt

def sand_fn(im, d):
    W, H_ = im.size; rr = random.Random(2393); d.rectangle([0, 0, W, H_], fill=(196, 170, 128))
    for k in range(4000):
        x = rr.randint(0, W); y = rr.randint(0, H_); v = rr.randint(160, 220); d.point((x, y), fill=(v, int(v * .88), int(v * .66)))
    for y in range(0, H_, 12): d.line([(0, y + rr.randint(-2, 2)), (W, y + rr.randint(-2, 2))], fill=(180, 156, 116), width=1)

def boards_fn(im, d):
    W, H_ = im.size; rr = random.Random(2394); d.rectangle([0, 0, W, H_], fill=(130, 90, 56))
    for x in range(0, W, 40):
        v = rr.randint(110, 150); d.rectangle([x + 1, 0, x + 38, H_], fill=(v, int(v * .68), int(v * .42)))
        for j in range(6): y = rr.randint(0, H_); d.ellipse([x + 15, y, x + 22, y + 10], fill=(v - 30, int((v - 30) * .68), int((v - 30) * .42)))

def stable(rt):
    rr = random.Random(2395)
    uv_box(box('ground', (60, 50, .1), (0, 0, -.05), mat('STB_Grass', 0x5a8a3a, 0, .9), rt), 4.0)
    bm = mat('STB_Boards', 0xffffff, 0, .8, tex=_tex('stb_boards.jpg', (512, 512), boards_fn))
    barn = node('barn', rt, (0, 8, 0))
    for nm, sz, loc in (('bk', (18, .2, 4), (0, 3, 2)), ('sl', (.2, 6, 4), (-9, 0, 2)), ('sr', (.2, 6, 4), (9, 0, 2))):
        uv_box(box(f'barn_{nm}', sz, loc, bm, barn), 1.5)
    for sy in (-1, 1): box(f'barn_roof{sy}', (19, 4.0, .15), (0, sy * 1.7, 4.9), mat('STB_Roof', 0x6a2a22, .2, .5), barn, rot=(-sy * .45, 0, 0))
    box('barn_ridge', (19, .3, .3), (0, 0, 5.7), mat('STB_Roof', 0x6a2a22, .2, .5), barn)
    for sx in (-1, 1): box(f'barn_gable{sx}', (.2, 6, 1.8), (sx * 9, 0, 4.7), bm, barn)
    sign('barn_sign', ['KURO 승마클럽'], 4, .6, (0, -3.0, 4.4), (240, 232, 210), (110, 40, 30), barn, fs=90, emit=0, res=(800, 120))
    horses = []; tails = []
    for k in range(6):
        x = -7.5 + k * 3
        stick(f'stall_post{k}', (x - 1.5, -3, 0), (x - 1.5, -3, 4), .1, M_walnut(), barn, 6)
        box(f'stall_div{k}', (.1, 5.6, 2.2), (x - 1.5, 0, 1.1), bm, barn)
        hd = node(f'halfdoor{k}', barn, (x - 1.3, -3, 0))
        uv_box(box(f'hd{k}', (2.6, .1, 1.3), (1.3, 0, .65), bm, hd), 1.5)
        for j in range(2): box(f'hd{k}_x{j}', (2.9, .06, .12), (1.3, -.06, .65), M_walnut(), hd, rot=(0, (-1) ** j * .45, 0))
        box(f'stall_plate{k}', (.5, .02, .18), (x, -3.06, 1.6), mat('STB_Brass', 0xc8a050, .8, .3), barn)
        if k in (1, 2, 4):
            col = (0x5a3a22, 0x2a1a10, 0x8a6a4a)[(k // 2) % 3]
            bmh = mat(f'STB_Coat{col:06x}', col, 0, .45, coat=.3)
            hg = node(f'horse{k}', barn, (x, -2.2, 0))
            sphere(f'hs{k}_body', .55, (0, 1.2, 1.35), bmh, hg, 14, 10, scale=(.55, 1.6, .7))
            neck = node(f'hs{k}_neck', hg, (0, -.1, 1.55), (.6, 0, 0))
            sphere(f'hs{k}_nk', .24, (0, 0, .4), bmh, neck, 10, 8, scale=(.8, 1, 1.8))
            sphere(f'hs{k}_head', .18, (0, -.25, .82), bmh, neck, 10, 8, scale=(.72, 1.9, .78))
            for sx in (-1, 1): lathe(f'hs{k}_ear{sx}', [(.0, 0), (.035, 0), (.0, .1)], (sx * .06, -.05, .95), bmh, neck, 5)
            stick(f'hs{k}_mane', (0, .12, .1), (0, .03, .8), .045, mat('STB_Mane', 0x1a120c, 0, .8), neck, 5)
            sphere(f'hs{k}_blaze', .05, (0, -.5, .9), mat('STB_White', 0xf4f0e8, 0, .5), neck, 6, 4, scale=(.6, 1.6, .6)) if k == 2 else None
            tl = node(f'hs{k}_tailn', hg, (0, 2.1, 1.5))
            stick(f'hs{k}_tail', (0, 0, 0), (0, .3, -.6), .06, mat('STB_Mane', 0x1a120c, 0, .8), tl, 5)
            horses.append(neck); tails.append(tl)
    tack = node('tack', rt, (11, 8, 0))
    uv_box(box('tk_b', (4, 5, 3), (0, 0, 1.5), bm, tack), 1.5)
    lathe('tk_roof', [(3.4, 0), (.1, 1.3)], (0, 0, 3.0), mat('STB_Roof', 0x6a2a22, .2, .5), tack, 4).rotation_euler = (0, 0, PI / 4)
    for k in range(3):
        sr = node(f'saddle{k}', rt, (9.5 + k * 1.0, 5.2, 0))
        stick(f'sr{k}_p', (0, 0, 0), (0, 0, .9), .04, M_walnut(), sr, 6)
        rbox(f'sr{k}_s', (.4, .6, .2), (0, 0, 1.0), mat('STB_Leather', 0x5a2a16, 0, .4, coat=.5), sr, .08)
        box(f'sr{k}_pad', (.5, .7, .02), (0, 0, .9), mat(f'STB_Pad{k}', (0x1a2a5a, 0x8a1a2a, 0x2a5a3a)[k], 0, .8), sr)
    for k in range(6): rbox(f'hay{k}', (1.1, .6, .5), (-11 + (k % 3) * 1.15, 3.6 + (k // 3) * .65, .25 + (k // 3) * 0), mat('STB_Hay', 0xd8b860, 0, .9), rt, .05)
    rbox('hay_top', (1.1, .6, .5), (-9.85, 3.9, .76), mat('STB_Hay', 0xd8b860, 0, .9), rt, .05)
    fc = node('feedcart', rt, (-4, 3.8, 0))
    box('fc_b', (1.0, .6, .45), (0, 0, .45), mat('STB_Green', 0x2a5a3a, .2, .5), fc)
    for sx in (-1, 1): torus(f'fc_w{sx}', .2, .05, (sx * .55, 0, .2), M_blackmatte(), fc, 12, 4, rot=(0, PI / 2, 0))
    # arena in front
    uv_box(box('arena', (24, 14, .05), (0, -8, .01), mat('STB_Sand', 0xffffff, 0, .95, tex=_tex('stb_sand.jpg', (512, 512), sand_fn)), rt), 3.0)
    fm = mat('STB_Fence', 0xf4f4f0, 0, .5)
    for k in range(13):
        for sy in (-1, 1): stick(f'af_p{k}{sy}', (-12 + k * 2, -8 + sy * 7, 0), (-12 + k * 2, -8 + sy * 7, 1.3), .06, fm, rt, 6)
    for k in range(8):
        for sx in (-1, 1): stick(f'af_q{k}{sx}', (sx * 12, -15 + k * 2, 0), (sx * 12, -15 + k * 2, 1.3), .06, fm, rt, 6)
    for z in (.6, 1.2):
        for sy in (-1, 1): stick(f'af_r{z}{sy}', (-12, -8 + sy * 7, z), (12, -8 + sy * 7, z), .04, fm, rt, 5)
        for sx in (-1, 1): stick(f'af_s{z}{sx}', (sx * 12, -15, z), (sx * 12, -1, z), .04, fm, rt, 5)
    for k, (x, y, rz) in enumerate(((-5, -9, 0), (2, -6, .4), (7, -11, -.3))):
        jp = node(f'jump{k}', rt, (x, y, 0), (0, 0, rz))
        for sx in (-1, 1): box(f'jp{k}_w{sx}', (.15, .5, 1.3), (sx * 1.6, 0, .65), mat('STB_Jump', 0xf4f4f0, 0, .5), jp)
        for j in range(2): stick(f'jp{k}_bar{j}', (-1.5, 0, .6 + j * .45), (1.5, 0, .6 + j * .45), .05, mat(f'STB_Bar{(j + k) % 2}', (0xd82a2a, 0x2a6ae8)[(j + k) % 2], 0, .5), jp, 8)
    vb = node('viewbench', rt, (-15, -8, 0), (0, 0, -PI / 2))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'vb_p{sx}{sy}', (sx * 2, sy * .8, 0), (sx * 2, sy * .8, 2.5), .06, M_walnut(), vb, 6)
    box('vb_roof', (4.6, 2.0, .1), (0, 0, 2.55), mat('STB_Roof', 0x6a2a22, .2, .5), vb, rot=(.1, 0, 0))
    box('vb_seat', (4.0, .4, .06), (0, .2, .45), M_walnut(), vb)
    flags = []
    for k in range(4):
        fg = node(f'flag{k}', rt, (-12 + k * 8, -15.2, 0))
        stick(f'fp{k}', (0, 0, 0), (0, 0, 4), .04, M_satin(), fg, 6)
        fl = node(f'fl{k}', fg, (0, 0, 3.7))
        box(f'flc{k}', (.9, .01, .5), (.45, 0, 0), mat(f'STB_Flag{k % 2}', (0x1a2a5a, 0xc8a050)[k % 2], 0, .7), fl)
        flags.append(fl)
    for k in range(10):
        x = rr.choice((-1, 1)) * rr.uniform(18, 26); y = rr.uniform(-18, 18)
        tr = node(f'tree{k}', rt, (x, y, 0))
        stick(f'tr{k}_t', (0, 0, 0), (0, 0, 3), .2, mat('STB_Bark', 0x4a3424, 0, .9), tr, 8)
        for j in range(6): sphere(f'tr{k}_c{j}', rr.uniform(1.2, 1.8), (rr.uniform(-1, 1), rr.uniform(-1, 1), 3.8 + rr.uniform(0, 1.6)), mat('STB_Tree', 0x3a6a2a, 0, .8), tr, 10, 6)
    lights = node('lights', rt)
    for k in range(6): sphere(f'barnlamp{k}', .12, (-7.5 + k * 3, 4.7, 3.4), glow('STB_Lamp', 0xffd8a0, 12), lights, 8, 6)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for i, nk in enumerate(horses): clip(nk, 'heads', 'rotation_euler', [(t / 10, (.6 + .15 * math.sin(t / 10 * 1.8 + i * 2), 0, .2 * math.sin(t / 10 * .7 + i))) for t in range(61)])
    for i, tl in enumerate(tails): clip(tl, 'tails', 'rotation_euler', [(t / 10, (0, .4 * math.sin(t / 10 * 3 + i), 0)) for t in range(61)])
    for i, fl in enumerate(flags): clip(fl, 'flags', 'rotation_euler', [(t / 10, (0, 0, .35 * math.sin(t / 10 * 3 + i))) for t in range(61)])
    return rt

for f in (cleanroom, stable): f.keep_origin = True
ASSETS = {'ka_set_cleanroom': cleanroom, 'ka_set_stable': stable}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
