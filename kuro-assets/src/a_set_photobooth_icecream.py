"""Sets: a self photo-booth store, and an unmanned ice-cream discount shop.
ka_set_photobooth: KURO 네컷 self photo studio (6 x 5 m): three booths with curtains, a camera screen, a ring light and
  coloured backdrops inside, a props wall with headbands, glasses and hats, a vanity counter with bulb mirrors and
  hair tools, a print slot, a wall of sample strips and a neon sign.  Clips: 'illuminate', 'flash' (booth 2 camera
  flash fires four times), 'print' (a photo strip slides out), 'curtain' (booth 1 curtain opens).
ka_set_icecream: KURO 아이스 무인 할인점 (5 x 4 m): glass-lid chest freezers full of ice-cream packs, upright freezers
  with glass doors, a self-checkout kiosk, snack shelves, CCTV, discount posters and fluorescent lights.  Clips:
  'illuminate', 'lid' (a freezer lid slides open), 'kiosk' (checkout screen changes to paid), 'flicker' (one tube
  flickers).
All names fictional (KURO).  run: python3 a_set_photobooth_icecream.py [name ...]"""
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

def strips_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 246, 240)); r = random.Random(21)
    sw, sh = W // 10, H_ // 2
    for i in range(10):
        for j in range(2):
            x0, y0 = i * sw + 8, j * sh + 8; fc = r.choice([(30, 30, 34), (255, 255, 255), (250, 200, 210), (200, 220, 250)])
            d.rectangle([x0, y0, x0 + sw - 16, y0 + sh - 16], fill=fc)
            for k in range(4):
                y = y0 + 8 + k * (sh - 50) // 4; c = (r.randint(160, 240), r.randint(150, 230), r.randint(160, 240))
                d.rectangle([x0 + 8, y, x0 + sw - 24, y + (sh - 70) // 4], fill=c)
                cx = x0 + (sw - 16) // 2; cy = y + (sh - 70) // 8
                for q in range(r.randint(1, 3)):
                    ox = (q - 1) * 18; d.ellipse([cx + ox - 9, cy - 12, cx + ox + 9, cy + 6], fill=(240, 210, 190)); d.rectangle([cx + ox - 11, cy + 6, cx + ox + 11, cy + 22], fill=(r.randint(40, 200), r.randint(40, 200), r.randint(40, 200)))
            d.text((x0 + 10, y0 + sh - 38), 'KURO 네컷', font=ImageFont.truetype(FK, 14), fill=(120, 120, 120) if fc != (30, 30, 34) else (200, 200, 200))

def cam_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(240, 236, 230))
    d.rectangle([20, 20, W - 20, H_ - 70], outline=(255, 120, 160), width=6)
    d.text((W / 2, H_ - 36), '3 · 2 · 1  찰칵!', font=ImageFont.truetype(FK, 34), fill=(255, 100, 150), anchor='mm')

def photobooth(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.8
    box('floor', (6, 5, .04), (0, 0, -.02), mat('PH_Floor', 0xffffff, 0, .3, tex=_tex('ph_floor.jpg', (512, 512), tile_tex((236, 232, 226), (210, 206, 200), 4)), coat=.6), rt); uv_box(rt.children[-1], 1.2)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('PH_Ceil', 0xfaf6f2, 0, .8), rt)
    wm = mat('PH_Wall', 0xfbe8ec, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.6, 2.2, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('front_glass', (1.6, .02, 2.4), (-1.6, Y0, 1.2), mat('PH_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.25, double=True), rt)
    backs = (0xffffff, 0xf4c0d0, 0x2a2a30)
    curtain_cols = (0x2a2a30, 0xf06a9a, 0x6a8ad8)
    flash_n = None; strip = None; cur1 = None
    for k in range(3):
        x = -1.9 + k * 1.9
        bt = node(f'booth{k}', rt, (x, Y1 - .75, 0))
        shell = mat(f'PH_Booth{k}', (0xffffff, 0xf8e0e8, 0x1e1e24)[k], 0, .4, coat=.4)
        for sx in (-1, 1): box(f'bt{k}_side{sx}', (.05, 1.4, 2.3), (sx * .8, 0, 1.15), shell, bt)
        box(f'bt{k}_roof', (1.65, 1.45, .08), (0, 0, 2.34), shell, bt)
        box(f'bt{k}_back', (1.6, .04, 2.3), (0, .68, 1.15), mat(f'PH_Back{k}', backs[k], 0, .8), bt)
        rbox(f'bt{k}_cam', (.6, .12, .45), (0, -.55, 1.45), M_blackgloss(), bt, .03)
        plane_uv(f'bt{k}_camscr', .5, .34, (0, -.485, 1.45), mat('PH_CamScr', 0xffffff, 0, .3, emit_tex=_tex('ph_cam.jpg', (500, 340), cam_tex), emit_s=1.5, tex='ph_cam.jpg'), bt, rot=(0, 0, PI))
        torus(f'bt{k}_ring', .3, .02, (0, -.55, 1.45), glow('PH_Ring', 0xfff6ee, 5), bt, 32, 6, rot=(PI / 2, 0, 0))
        box(f'bt{k}_bench', (1.2, .4, .45), (0, .35, .225), mat('PH_Bench', 0xf0f0f0, 0, .5), bt)
        stick(f'bt{k}_rod', (-.8, -.7, 2.25), (.8, -.7, 2.25), .012, M_satin(), bt, 6)
        cn = node(f'bt{k}_curtain', bt, (-.8, -.72, 0))
        for q in range(8): box(f'bt{k}_ct{q}', (.21, .03, 2.15), (.1 + q * .2, .015 * (q % 2), 1.15), mat(f'PH_Curtain{k}', curtain_cols[k], 0, .9, double=True), cn, rot=(0, 0, .25 * (1 if q % 2 else -1)))
        cn.scale = (.35, 1, 1) if k != 1 else (1, 1, 1)
        if k == 1: cur1 = cn
        sign(f'ph_booth_no{k}', [f'BOOTH {k + 1}'], .7, .18, (0, -.73, 2.45), (30, 30, 34), (255, 255, 255), bt, res=(400, 100), emit=2)
        if k == 2:
            flash_n = node('flash', bt, (0, -.4, 1.45)); sphere('flash_bulb', .22, (0, 0, 0), glow('PH_Flash', 0xffffff, 40), flash_n, 16, 8); flash_n.scale = OFF
    # print slot on booth 3's outside wall
    box('pr_pedestal', (.45, .4, .85), (X1 - .28, .6, .425), mat('PH_Booth1', 0xf8e0e8, 0, .4, coat=.4), rt)
    pr = node('printer', rt, (X1 - .28, .6, 1.0), (0, 0, -PI / 2))
    box('pr_box', (.4, .08, .3), (0, 0, 0), mat('PH_Printer', 0x1e1e24, .2, .3), pr)
    strip = node('photo_strip', pr, (0, -.05, .05))
    plane_uv('ps_strip', .1, .3, (0, 0, -.15), mat('PH_Strip', 0xffffff, 0, .6, tex=_tex('ph_strips.jpg', (1000, 600), strips_tex)), strip, uv=(0, .5, .1, 1.0))
    strip.scale = OFF
    sign('ph_print', ['사진 나오는 곳'], .5, .12, (0, -.05, .28), (255, 255, 255), (240, 90, 140), pr, res=(400, 90), emit=0)
    # props wall (left wall, faces +x)
    box('pegboard', (.04, 2.2, 1.4), (X0 + .08, -.4, 1.5), mat('PH_Peg', 0xf2e6d8, 0, .7), rt)
    pc = [0xf06a9a, 0xf8d840, 0x6ab8f0, 0xffffff, 0x8a5ad8, 0xf09040]
    rr = random.Random(5)
    for i in range(5):
        for j in range(3):
            y, z = -1.3 + i * .45, 1.0 + j * .45; kind = (i + j) % 3; c = pc[(i * 3 + j) % 6]
            stick(f'peg{i}{j}', (X0 + .1, y, z + .12), (X0 + .2, y, z + .12), .006, M_satin(), rt, 4)
            if kind == 0: torus(f'band{i}{j}', .09, .012, (X0 + .2, y, z), mat(f'PH_Prop{c:x}', c, 0, .4, coat=.5), rt, 20, 6, rot=(0, PI / 2, 0), arc=PI * 1.2, a0=-PI * .1); sphere(f'ear{i}{j}a', .035, (X0 + .2, y - .06, z + .09), mat(f'PH_Prop{c:x}', c, 0, .4), rt, 10, 6); sphere(f'ear{i}{j}b', .035, (X0 + .2, y + .06, z + .09), mat(f'PH_Prop{c:x}', c, 0, .4), rt, 10, 6)
            elif kind == 1:
                for s in (-1, 1): torus(f'glass{i}{j}{s}', .045, .008, (X0 + .19, y + s * .055, z), mat(f'PH_Prop{c:x}', c, 0, .4), rt, 16, 6, rot=(0, PI / 2, 0))
            else: cyl(f'hat{i}{j}', .1, .1, (X0 + .2, y, z), mat(f'PH_Prop{c:x}', c, 0, .4), rt, 16, r2=.07, rot=(0, PI / 2, 0))
    sign('ph_props', ['소품 자유롭게 사용하세요 ♥'], 1.8, .2, (X0 + .07, -.4, 2.35), (255, 255, 255), (240, 90, 140), rt, rot=(0, 0, PI / 2), res=(900, 100), emit=0)
    # vanity counter (right wall, faces -x)
    box('vanity', (.5, 2.0, .85), (X1 - .3, -1.2, .425), mat('PH_Vanity', 0xffffff, 0, .4), rt)
    for q in range(2):
        y = -1.7 + q * 1.0
        box(f'mirror{q}', (.02, .7, .9), (X1 - .07, y, 1.5), mat('PH_Mirror', 0xffffff, 1, .02), rt)
        for b in range(10):
            a = b / 9; yy = y - .4 + .8 * a if b < 5 else y; zz = 1.95 if b < 5 else 1.05 + (b - 5) * .2
            sphere(f'mb{q}_{b}', .025, (X1 - .08, y - .4 + .8 * (b % 5) / 4, 1.98) if b < 5 else (X1 - .08, y + .4 * (1 if b % 2 else -1), 1.15 + (b - 5) * .17), glow('PH_Bulb', 0xfff0d0, 8), rt, 10, 6)
        cyl(f'iron{q}', .015, .25, (X1 - .35, y + .2, .9), M_blackmatte(), rt, 8, rot=(0, PI / 2, 0))
        cyl(f'comb{q}', .02, .12, (X1 - .35, y - .2, .88), mat('PH_Comb', 0xf06a9a, 0, .4), rt, 8, rot=(PI / 2, 0, 0))
    plane_uv('sample_wall', 2.4, .8, (-0.3, Y0 + .07, 1.9), mat('PH_Samples', 0xffffff, 0, .6, tex='ph_strips.jpg'), rt, rot=(0, 0, PI))
    sign('ph_neon', ['KURO 네컷'], 1.6, .45, (1.6, Y0 + .07, 2.2), (30, 10, 24), (255, 110, 180), rt, rot=(0, 0, PI), res=(800, 220), emit=6)
    lights = node('lights', rt)
    for x in (-1.9, 0, 1.9): cyl(f'cl{x}', .2, .03, (x, -.9, H - .02), glow('PH_Lamp', 0xfff6ee, 10), lights, 20)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    fk = [(0, OFF)]
    for q in range(4): t0 = .6 + q * .8; fk += [(t0, OFF), (t0 + .04, (1, 1, 1)), (t0 + .12, OFF)]
    fk += [(D_, OFF2)]; clip(flash_n, 'flash', 'scale', fk)
    clip(strip, 'print', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(strip, 'print', 'location', [(0, (0, -.05, .05)), (.45, (0, -.05, .05)), (2.5, (0, -.05, -.22)), (D_, (0, -.05, -.22))])
    p = tuple(cur1.location)
    clip(cur1, 'curtain', 'scale', [(0, (1, 1, 1)), (.3, (1, 1, 1)), (2.0, (.3, 1, 1)), (D_, (.3, 1, 1))])
    return rt

def ice_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(240, 246, 252))
    f = ImageFont.truetype(FK, int(H_ * .16)); fb = ImageFont.truetype(FK, int(H_ * .34))
    d.rectangle([0, 0, W, H_ * .3], fill=(230, 40, 60)); d.text((W / 2, H_ * .15), '아이스크림 전품목', font=f, fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, H_ * .58), '50% 할인', font=fb, fill=(230, 40, 60), anchor='mm')
    d.text((W / 2, H_ * .88), 'KURO 아이스 무인 할인점', font=ImageFont.truetype(FK, int(H_ * .1)), fill=(40, 60, 120), anchor='mm')

def kiosk_tex(paid):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 252))
        d.rectangle([0, 0, W, 70], fill=(40, 90, 200)); d.text((W / 2, 35), 'KURO 셀프 계산', font=ImageFont.truetype(FK, 34), fill=(255, 255, 255), anchor='mm')
        if paid:
            d.ellipse([W / 2 - 70, 140, W / 2 + 70, 280], outline=(40, 180, 90), width=12); d.line([(W / 2 - 35, 210), (W / 2 - 5, 240), (W / 2 + 40, 180)], fill=(40, 180, 90), width=12)
            d.text((W / 2, 340), '결제가 완료되었습니다', font=ImageFont.truetype(FK, 32), fill=(30, 30, 40), anchor='mm')
        else:
            for i, (n, p) in enumerate((('바닐라 콘', '800'), ('딸기 바', '600'), ('초코 파이 아이스', '1,200'))):
                d.text((30, 110 + i * 60), n, font=ImageFont.truetype(FK, 28), fill=(30, 30, 40)); d.text((W - 30, 110 + i * 60), p, font=ImageFont.truetype(FK, 28), fill=(30, 30, 40), anchor='ra')
            d.rectangle([30, 330, W - 30, 400], fill=(40, 90, 200)); d.text((W / 2, 365), '결제하기  2,600', font=ImageFont.truetype(FK, 30), fill=(255, 255, 255), anchor='mm')
    return fn

def icecream(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2, 2, 2.7
    box('floor', (5, 4, .04), (0, 0, -.02), mat('IC2_Floor', 0xffffff, 0, .3, tex=_tex('ic2_floor.jpg', (512, 512), tile_tex((214, 218, 222), (180, 184, 190), 4)), coat=.6), rt); uv_box(rt.children[-1], 1.0)
    box('ceiling', (5, 4, .04), (0, 0, H + .02), mat('IC2_Ceil', 0xf4f6f8, 0, .8), rt)
    wm = mat('IC2_Wall', 0xeef2f6, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.3, 1.5, 0, 2.3), (1.8, 4.7, .9, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    glass = mat('IC2_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.25, double=True)
    box('front_glass', (2.9, .02, 1.4), (.75, Y0, 1.6), glass, rt)
    colors = (0xf04848, 0xf8d840, 0x6ab8f0, 0xf890c0, 0x8a5a3a, 0x50c068, 0xffffff, 0xa070e0)
    pm = [mat(f'IC2_Pack{i}', c, 0, .35, coat=.5) for i, c in enumerate(colors)]
    rr = random.Random(13); lid = None
    for q in range(3):
        fz = node(f'chest{q}', rt, (-1.5 + q * 1.5, -.2, 0))
        cm_ = mat('IC2_Chest', 0xf4f4f6, .1, .3)
        for nm_, sz, lc in (('f', (1.3, .05, .82), (0, -.375, .41)), ('b', (1.3, .05, .82), (0, .375, .41)), ('l', (.05, .8, .82), (-.625, 0, .41)), ('r', (.05, .8, .82), (.625, 0, .41))):
            box(f'cf{q}_wall{nm_}', sz, lc, cm_, fz)
        box(f'cf{q}_base', (1.3, .8, .1), (0, 0, .05), M_blackmatte(), fz)
        box(f'cf{q}_inner', (1.2, .7, .02), (0, 0, .6), mat('IC2_Inner', 0xd8e0e8, .3, .3), fz)
        for k in range(30): rbox(f'cf{q}_pack{k}', (.16, .1, .05), (rr.uniform(-.52, .52), rr.uniform(-.28, .28), .64 + rr.uniform(0, .12)), pm[k % 8], fz, .01)
        l1 = node(f'cf{q}_lid', fz)
        box(f'cf{q}_lidglass', (.62, .78, .02), (-.3, 0, .83), glass, l1)
        box(f'cf{q}_lidglass2', (.62, .78, .02), (.3, 0, .845), glass, fz)
        for nm_, sz, lc in (('f', (1.32, .03, .02), (0, -.4, .83)), ('b', (1.32, .03, .02), (0, .4, .83)), ('m', (.03, .82, .02), (0, 0, .85))):
            box(f'cf{q}_trim{nm_}', sz, lc, M_satin(), fz)
        if q == 1: lid = l1
        sign(f'ic2_chest_lbl{q}', [('콘 · 바', '파인트 · 컵', '빙과 · 샤베트')[q]], .9, .14, (0, -.405, .6), (230, 40, 60), (255, 255, 255), fz, res=(500, 80), emit=0)
    for q in range(2):
        uf = node(f'upright{q}', rt, (-1.2 + q * 1.0, Y1 - .4, 0))
        um_ = mat('IC2_Upright', 0x2a2a30, .2, .3)
        for nm_, sz, lc in (('b', (.95, .05, 2.0), (0, .33, 1.0)), ('l', (.05, .7, 2.0), (-.45, 0, 1.0)), ('r', (.05, .7, 2.0), (.45, 0, 1.0)), ('t', (.95, .7, .1), (0, 0, 1.95)), ('d', (.95, .7, .2), (0, 0, .1))):
            box(f'uf{q}_{nm_}', sz, lc, um_, uf)
        box(f'uf{q}_inside', (.85, .02, 1.7), (0, .3, 1.05), mat('IC2_UInner', 0xe8eef4, 0, .4, emit=0xeaf4ff, emit_s=.6), uf)
        box(f'uf{q}_glass', (.85, .02, 1.7), (0, -.36, 1.05), glass, uf)
        for r_ in range(4):
            box(f'uf{q}_shelf{r_}', (.85, .55, .02), (0, 0, .35 + r_ * .42), M_satin(), uf)
            for k in range(5): rbox(f'uf{q}_item{r_}{k}', (.13, .1, .18), (-.32 + k * .16, -.05, .46 + r_ * .42), pm[(k + r_ + q) % 8], uf, .01)
        box(f'uf{q}_light', (.85, .02, .02), (0, -.3, 1.95), glow('IC2_FLight', 0xeaf4ff, 6), uf)
    for r_ in range(4):
        box(f'snack_sh{r_}', (1.0, .4, .02), (1.6, Y1 - .3, .3 + r_ * .45), M_satin(), rt)
        for k in range(6): rbox(f'snack{r_}{k}', (.14, .1, .22), (1.2 + k * .16, Y1 - .3, .42 + r_ * .45), pm[(k * 3 + r_) % 8], rt, .02)
    ks = node('kiosk', rt, (X1 - .35, -1.2, 0), (0, 0, -PI / 2))
    rbox('ks_body', (.5, .4, 1.1), (0, 0, .55), mat('IC2_Kiosk', 0xf4f4f6, .1, .3), ks, .03)
    rbox('ks_head', (.5, .1, .6), (0, -.1, 1.35), mat('IC2_Kiosk', 0xf4f4f6, .1, .3), ks, .03, rot=(.2, 0, 0))
    k1 = node('ks_scr_a', ks); k2 = node('ks_scr_b', ks)
    plane_uv('ks_scr1', .42, .5, (0, -.16, 1.36), mat('IC2_Kio1', 0xffffff, 0, .3, emit_tex=_tex('ic2_kio1.jpg', (420, 500), kiosk_tex(False)), emit_s=2, tex='ic2_kio1.jpg'), k1, rot=(.2, 0, 0))
    plane_uv('ks_scr2', .42, .5, (0, -.161, 1.36), mat('IC2_Kio2', 0xffffff, 0, .3, emit_tex=_tex('ic2_kio2.jpg', (420, 500), kiosk_tex(True)), emit_s=2, tex='ic2_kio2.jpg'), k2, rot=(.2, 0, 0))
    k2.scale = OFF
    rbox('cctv', (.15, .08, .08), (X0 + .2, Y0 + .2, H - .15), mat('IC2_Cam', 0xf0f0f0, 0, .3), rt, .02)
    sign('ic2_cctv', ['CCTV 24시간 녹화 중'], 1.0, .18, (X0 + .07, -1.0, 2.1), (240, 200, 30), (20, 20, 20), rt, rot=(0, 0, PI / 2), res=(600, 100), emit=0)
    plane_uv('poster', 1.2, .8, (X0 + .07, .6, 1.5), mat('IC2_Poster', 0xffffff, 0, .6, tex=_tex('ic2_poster.jpg', (900, 600), ice_tex)), rt, rot=(0, 0, PI / 2))
    sign('ic2_name', ['KURO 아이스 무인 할인점'], 2.6, .4, (.75, Y0 - .07, 2.5), (40, 60, 140), (255, 255, 255), rt, res=(1000, 140), emit=3)
    lights = node('lights', rt); bad = node('bad_tube', rt)
    for q, x in enumerate((-1.5, 0, 1.5)):
        cyl(f'tube{q}', .025, 1.2, (x, .0, H - .05), glow('IC2_Tube', 0xeaf4ff, 16), bad if q == 2 else lights, 10, rot=(PI / 2, 0, 0))
    lights.scale = OFF; bad.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bad, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bad, 'flicker', 'scale', [(0, (1, 1, 1))] + [(t, (1, 1, 1) if random.Random(int(t * 20)).random() > .4 else OFF) for t in [i / 12 for i in range(1, 48)]] + [(D_, (1, 1, 1))])
    clip(lid, 'lid', 'location', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.8, (.6, 0, .03)), (D_, (.6, 0, .03))])
    clip(k1, 'kiosk', 'scale', [(0, (1, 1, 1)), (2.0, (1, 1, 1)), (2.05, OFF), (D_, OFF2)])
    clip(k2, 'kiosk', 'scale', [(0, OFF), (2.0, OFF), (2.05, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (photobooth, icecream): f.keep_origin = True
ASSETS = {'ka_set_photobooth': photobooth, 'ka_set_icecream': icecream}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
