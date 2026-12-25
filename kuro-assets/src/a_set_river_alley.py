"""Outdoor sets: Han-river park and residential alley.
ka_set_hangang: riverside park at dusk: grass bank with picnic mats, a delivery-chicken box, beer cans and a portable speaker, a
  blue bike path with markings and a bike, benches, river steps, a wide river with soft ripples, a long girder bridge with lit
  arches across the river, a far-bank skyline with lit windows, park lamps and a convenience kiosk.  Clips: 'ripple' (water
  moves), 'illuminate' (lamps and bridge lights on), 'ride' (bike moves along the path).
ka_set_alley: a narrow Korean residential alley: four-storey red-brick villas on both sides with balconies, gas pipes, AC units
  and window grilles, a concrete lane with a drain, utility poles with sagging wires and a transformer, a parked scooter and a
  small car, recycling bags, potted plants, a convex mirror, a convenience-store corner with plastic tables and parasols, a
  street lamp and lit windows.  Clips: 'illuminate' (lamp and windows on), 'wind' (parasols and wires sway).
All names fictional (KURO).  run: python3 a_set_river_alley.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
import a_yd_kit as K
import a_props_hd43 as V

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def sign_tex(text, bg, fg, size=(900, 200), fs=100, font=FK):
    return lambda im, d: (d.rectangle([0, 0, size[0], size[1]], fill=bg), d.text((size[0] / 2, size[1] / 2), text, font=ImageFont.truetype(font, fs), fill=fg, anchor='mm'))
def M_pole(): return mat('RA_Pole', 0x4a4e52, .6, .4)

def water_grid(name, parent, w, d, n, m):
    bm = bmesh.new(); rows = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            row.append(bm.verts.new((-w / 2 + w * i / n, -d / 2 + d * j / n, 0)))
        rows.append(row)
    for j in range(n):
        for i in range(n): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    o = from_bm(name, bm, m, parent); shade(o, True, 80); return o

def skyline_png(path, seed=11):
    if os.path.exists(path): return
    im = Image.new('RGBA', (3000, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for layer, col in enumerate(((66, 70, 96, 255), (40, 42, 60, 255))):
        for i in range(110):
            w = r.randint(30, 100); h = r.randint(90, 520 if layer == 0 else 300); x = r.randint(-50, 3000)
            d.rectangle([x, 600 - h, x + w, 600], fill=col)
            for yy in range(600 - h + 8, 590, 14):
                for xx in range(x + 5, x + w - 5, 11):
                    if r.random() < .4: d.rectangle([xx, yy, xx + 5, yy + 6], fill=(255, 222, 150, 255))
    d.rectangle([2100, 60, 2116, 600], fill=(50, 52, 72, 255)); d.ellipse([2086, 30, 2130, 74], fill=(255, 130, 130, 255))
    im.save(path)

def hangang(rt):
    # land at y < 0, river y 6..300
    box('bank', (220, 40, .3), (0, -20, -.15), mat('RA_Grass', 0xffffff, 0, .9, tex='grass_col.jpg'), rt)
    box('bike_path', (220, 3.0, .02), (0, -6, .01), mat('RA_BikePath', 0x3a6ab8, 0, .7, ntex='asphalt_nrm.jpg', nstr=.6), rt)
    for k in range(70): box(f'bp_dash{k}', (1.5, .1, .004), (-105 + k * 3, -6, .022), mat('RA_Paint', 0xf4f4f0, 0, .6), rt)
    box('walk_path', (220, 2.0, .02), (0, -9, .01), mat('RA_Walk', 0xb8a88a, 0, .85, tex='concrete_col.jpg'), rt)
    for k in range(5): box(f'steps{k}', (40, .6, .3), (0, -.5 + k * .6, -.1 - k * .3), mat('RA_Steps', 0xb8b6b0, 0, .8, tex='concrete_col.jpg'), rt)
    water = water_grid('river', rt, 400, 300, 60, 0)
    water.location = (0, 152, -1.2)
    water.data.materials.clear(); uv_box(water, 6.0); water.data.materials.append(mat('RA_Water', 0x0c2430, 0, .04, coat=1, ntex='water_nrm.jpg', nstr=.5))
    # bridge across at y=+40..+200 ... a long girder bridge running along x at y = 120
    br = node('bridge', rt)
    box('br_deck', (400, 22, 2.0), (0, 120, 14), mat('RA_Bridge', 0x8a8e94, .3, .5, tex='concrete_col.jpg'), br)
    for k in range(13):
        x = -180 + k * 30
        box(f'br_pier{k}', (4, 14, 15), (x, 120, 6.5), mat('RA_Pier', 0x9a968e, 0, .8, tex='concrete_col.jpg'), br)
    lights = node('lights', rt)
    for k in range(12):
        x = -165 + k * 30
        arch = []
        for i in range(17):
            t = i / 16; arch.append((x - 13 + 26 * t, 109, 13 - 6 * math.sin(PI * t)))
        tube(f'br_arch{k}', arch, .25, glow('RA_ArchLED', 0x60b0ff, 6), lights, 6)
    for k in range(40): sphere(f'br_lamp{k}', .4, (-195 + k * 10, 109, 15.6), glow('RA_DeckLamp', 0xffd090, 12), lights, 10, 6)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    plane_uv('skyline', 600, 120, (0, 300, 50), mat('RA_Skyline', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.0, double=True), rt, rot=(0, 0, PI))
    # picnic
    pic = node('picnic', rt, (2.0, -3.0, 0))
    rbox('mat', (2.0, 1.6, .01), (0, 0, .005), mat('RA_Mat', 0xffffff, 0, .8, tex=_tex('ra_mat.jpg', (256, 256), lambda im, d: [d.rectangle([x, y, x + 32, y + 32], fill=(230, 80, 80) if (x // 32 + y // 32) % 2 else (250, 250, 246)) for x in range(0, 256, 32) for y in range(0, 256, 32)] and None)), pic, .004)
    rbox('chicken_box', (.4, .4, .12), (.2, .1, .07), mat('RA_ChickenBox', 0xffffff, 0, .6, tex=_tex('ra_chicken.jpg', (256, 256), lambda im, d: (d.rectangle([0, 0, 256, 256], fill=(240, 200, 60)), d.text((128, 128), 'KURO\n치킨', font=ImageFont.truetype(FK, 54), fill=(180, 40, 30), anchor='mm', align='center')))), pic, .01)
    for k in range(8): sculpt(f'chicken{k}', [E((.1 + (k % 4) * .07, .02 + (k // 4) * .08, .16), 1, (.035, .03, .025))], pic, mat('RA_Fried', 0xb86a20, 0, .5, coat=.2), res=.006)
    for k in range(3):
        lathe(f'can{k}', [(0, 0), (.033, 0), (.033, .12), (.028, .13), (0, .13)], (-.5 + k * .12, .3, .01), mat(f'RA_Can{k}', [0x2a6ad8, 0xd8c030, 0xd82a2a][k], .8, .25), pic, 16)
    rbox('speaker', (.22, .1, .1), (-.6, -.3, .06), mat('RA_Speaker', 0x3a3a3e, 0, .5), pic, .03)
    sculpt('blanket', [E((.6, -.4, .05), 1, (.35, .25, .05))], pic, mat('RA_Blanket', 0x8ab8d8, 0, .9), res=.02)
    # bike
    bike = node('bike', rt, (-20, -6.5, 0))
    for s in (-1, 1): torus(f'bike_wheel{s}', .33, .02, (s * .52, 0, .35), M_blackmatte(), bike, 32, 6).rotation_euler = (PI / 2, 0, 0)
    for a, b in (((-.52, 0, .35), (0, 0, .4)), ((0, 0, .4), (.45, 0, .85)), ((-.52, 0, .35), (-.15, 0, .85)), ((-.15, 0, .85), (.45, 0, .85)), ((0, 0, .4), (-.15, 0, .85)), ((.52, 0, .35), (.42, 0, 1.0))):
        stick(f'bike_tube{a}{b}', a, b, .02, mat('RA_BikeFrame', 0x2ab8a8, .5, .3), bike, 8)
    rbox('bike_seat', (.24, .1, .05), (-.17, 0, .9), M_blackmatte(), bike, .02)
    stick('bike_bar', (.42, -.25, 1.02), (.42, .25, 1.02), .015, M_blackmatte(), bike, 6)
    # benches + lamps + kiosk
    lamps = []
    for k in range(6):
        x = -25 + k * 10
        g = node(f'bench{k}', rt, (x, -11, 0), (0, 0, PI))
        for j in range(4): rbox(f'bench_slat{k}{j}', (1.6, .1, .04), (0, -.15 + j * .11, .45), mat('RA_BenchWood', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), g, .01)
        for sx in (-1, 1): box(f'bench_leg{k}{sx}', (.06, .5, .45), (sx * .7, .05, .22), M_pole(), g)
        stick(f'plamp{k}', (x + 5, -10.3, 0), (x + 5, -10.3, 4.0), .06, M_pole(), rt, 10)
        lit = node(f'plamp_lit{k}', rt); sphere(f'plamp_globe{k}', .22, (x + 5, -10.3, 4.15), glow('RA_Globe', 0xfff0d0, 14), lit, 16, 10); lamps.append(lit)
    ks = node('kiosk', rt, (12, -15, 0))
    rbox('ks_body', (4, 3, 2.8), (0, 0, 1.4), mat('RA_Kiosk', 0xf2f0ea, 0, .4), ks, .03)
    box('ks_glass', (3.6, .02, 1.8), (0, -1.51, 1.3), mat('RA_KGlass', 0xffe8c0, 0, .05, emit=0xfff0d8, emit_s=2.5), ks)
    plane_uv('ks_sign', 3.6, .5, (0, -1.52, 2.5), mat('RA_KSign', 0xffffff, 0, .4, tex=_tex('ra_ksign.jpg', (900, 125), sign_tex('KURO 24 편의점', (40, 160, 120), (255, 255, 255), (900, 125), 70)), emit_tex=True, emit=0xffffff, emit_s=1.5), ks)
    for k in range(3): K.tree_real(rt, (-12 + k * 14, -14, 0), k * 1.2, 'zelkova', .9)
    D_ = 4.0
    clip(water, 'ripple', 'location', [(0, (0, 152, -1.2)), (D_, (0, 150.5, -1.2))], linear=True)
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for n in lamps: clip(n, 'illuminate', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bike, 'ride', 'location', [(0, (-20, -6.5, 0)), (D_, (15, -6.5, 0))], linear=True)

# ================================================================ alley
def villa(name, parent, x0, x1, yface, side, floors, r):
    """red-brick villa block whose street face is at y = yface, extending away from the lane (side = +1 or -1)"""
    D = 12.0; FH = 2.8
    g = node(name, parent)
    bm_ = mat('RA_Brick', 0xffffff, 0, .85, tex='brick_red_col.jpg' if os.path.exists(os.path.join(TEX, 'brick_red_col.jpg')) else 'concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8)
    W = x1 - x0; cx = (x0 + x1) / 2
    uv_box(box(f'{name}_mass', (W, D, floors * FH + .6), (cx, yface + side * D / 2, (floors * FH + .6) / 2), bm_, g), 1.6)
    box(f'{name}_parapet', (W + .1, D + .1, .3), (cx, yface + side * D / 2, floors * FH + .75), mat('RA_Parapet', 0xd8d4cc, 0, .7), g)
    rot = 0 if side > 0 else PI
    wins = []
    for f in range(1, floors):
        z = f * FH + .9
        for k in range(int(W // 3.2)):
            x = x0 + 1.6 + k * 3.2
            fy = yface - side * .02
            lit = r.random() < .45
            plane_uv(f'{name}_win{f}_{k}', 1.4, 1.2, (x, fy, z), mat('RA_WinLit' if lit else 'RA_WinDark', 0xfff0d0 if lit else 0x2a3036, 0, .1, emit=0xffd8a0 if lit else None, emit_s=2.5 if lit else 0), g, rot=(0, 0, rot))
            for j in range(5): box(f'{name}_grille{f}_{k}_{j}', (.015, .04, 1.25), (x - .6 + j * .3, fy - side * .06, z), M_pole(), g)
            if r.random() < .5:
                rbox(f'{name}_ac{f}_{k}', (.8, .3, .55), (x + 1.2, fy - side * .2, z - .9), mat('RA_AC', 0xe8e8e4, 0, .4), g, .02)
                cyl(f'{name}_acfan{f}_{k}', .2, .01, (x + 1.2, fy - side * .36, z - .9), M_blackmatte(), g, 20, rot=(PI / 2, 0, 0))
            if f % 2 == 0 and k % 2 == 0:
                rbox(f'{name}_balc{f}_{k}', (2.4, .9, .08), (x, fy - side * .45, z - 1.1), mat('RA_Balc', 0xd8d4cc, 0, .7), g, .01)
                for j in range(9): stick(f'{name}_balc_bar{f}_{k}_{j}', (x - 1.15 + j * .29, fy - side * .88, z - 1.06), (x - 1.15 + j * .29, fy - side * .88, z - .2), .012, M_pole(), g, 6)
                stick(f'{name}_balc_rail{f}_{k}', (x - 1.2, fy - side * .88, z - .2), (x + 1.2, fy - side * .88, z - .2), .02, M_pole(), g, 6)
    stick(f'{name}_gas', (x0 + .3, yface - side * .08, .1), (x0 + .3, yface - side * .08, floors * FH), .025, mat('RA_Gas', 0xf0c020, .4, .4), g, 8)
    for f in range(1, floors): stick(f'{name}_gas_h{f}', (x0 + .3, yface - side * .08, f * FH + .3), (x0 + 2.5, yface - side * .08, f * FH + .3), .02, mat('RA_Gas', 0xf0c020, .4, .4), g, 8)
    box(f'{name}_door', (1.2, .05, 2.2), (cx, yface - side * .02, 1.1), mat('RA_Door', 0x6a5a4a, .3, .5), g)
    plane_uv(f'{name}_name', .9, .3, (cx, yface - side * .03, 2.5), mat(f'RA_Name{name}', 0xffffff, 0, .5, tex=_tex(f'ra_{name}.jpg', (450, 150), sign_tex(f'KURO빌라 {r.randint(1, 9)}동', (250, 248, 240), (40, 40, 40), (450, 150), 54))), g, rot=(0, 0, rot))
    return g

def alley(rt):
    r = random.Random(21)
    L = 40.0; W = 4.0
    uv_box(box('lane', (L, W, .1), (0, 0, -.05), mat('RA_Lane', 0xa8a6a0, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8), rt), 2.0)
    box('drain', (L, .25, .02), (0, -1.6, .005), mat('RA_Drain', 0x3a3a3c, .5, .5), rt)
    for k in range(int(L / .4)): box(f'drain_bar{k}', (.03, .25, .025), (-L / 2 + k * .4, -1.6, .01), M_pole(), rt)
    box('lane_paint', (3.0, .8, .004), (6, .6, .002), mat('RA_SlowPaint', 0xe8e4dc, 0, .6), rt)
    plane_uv('lane_text', 2.6, .7, (6, .6, .004), mat('RA_LaneText', 0xffffff, 0, .6, tex=_tex('ra_lanetext.png', (520, 140), lambda im, d: (d.rectangle([0, 0, 520, 140], fill=(200, 60, 50)), d.text((260, 70), '천천히', font=ImageFont.truetype(FK, 90), fill=(255, 255, 255), anchor='mm')))), rt, rot=(-PI / 2, 0, PI / 2))
    for k, (x0, x1, fl) in enumerate(((-20, -9, 4), (-8.6, 2, 4), (2.4, 12, 5), (12.4, 20, 4))):
        villa(f'villaN{k}', rt, x0, x1, W / 2, 1, fl, r)
    for k, (x0, x1, fl) in enumerate(((-20, -12, 4), (-11.6, -1, 5), (2.5, 11, 4), (11.4, 20, 4))):
        villa(f'villaS{k}', rt, x0, x1, -W / 2, -1, fl, r)
    # convenience corner in the gap on the south side
    cs = node('cvs', rt, (.75, -W / 2, 0))
    box('cvs_front', (3.4, .1, 3.0), (0, -.05, 1.5), mat('RA_CvsWall', 0xf4f2ee, 0, .5), cs)
    box('cvs_glass', (2.8, .02, 2.0), (0, .01, 1.2), mat('RA_CvsGlass', 0xfff8e8, 0, .05, emit=0xfff4e0, emit_s=3), cs)
    plane_uv('cvs_sign', 3.2, .5, (0, .02, 2.6), mat('RA_CvsSign', 0xffffff, 0, .4, tex=_tex('ra_cvs.jpg', (900, 140), sign_tex('KURO 24', (40, 160, 120), (255, 255, 255), (900, 140), 90, FB)), emit_tex=True, emit=0xffffff, emit_s=1.6), cs, rot=(0, 0, PI))
    paras = []
    for k in range(2):
        t = node(f'ptable{k}', rt, (-.2 + k * 1.9, -.9, 0))
        cyl(f'pt_top{k}', .4, .03, (0, 0, .72), mat('RA_PTable', 0xf2f2ee, 0, .4), t, 24)
        stick(f'pt_leg{k}', (0, 0, 0), (0, 0, .72), .025, mat('RA_PTable', 0xf2f2ee, 0, .4), t, 8)
        for j in range(2):
            c = node(f'pchair{k}{j}', t, ((-1) ** j * .55, 0, 0), (0, 0, PI / 2 * (1 if j else -1)))
            rbox(f'pc_seat{k}{j}', (.42, .4, .03), (0, 0, .42), mat('RA_PChair', 0x2a8a3a, 0, .4), c, .015)
            rbox(f'pc_back{k}{j}', (.4, .03, .32), (0, .19, .62), mat('RA_PChair', 0x2a8a3a, 0, .4), c, .015)
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'pc_l{k}{j}{sx}{sy}', (sx * .17, sy * .17, 0), (sx * .17, sy * .17, .41), .012, mat('RA_PChair', 0x2a8a3a, 0, .4), c, 6)
        p = node(f'parasol{k}', t, (0, 0, .72))
        stick(f'para_pole{k}', (0, 0, 0), (0, 0, 1.5), .02, M_satin(), p, 8)
        lathe(f'para_cover{k}', [(0, 1.75), (1.0, 1.4), (1.02, 1.36), (0, 1.7)], (0, 0, 0), mat(f'RA_Para{k}', [0xd82a2a, 0x2a6ad8][k], 0, .6, double=True), p, 8)
        paras.append(p)
        for j in range(2): lathe(f'pt_can{k}{j}', [(0, 0), (.033, 0), (.033, .12), (0, .12)], (-.1 + j * .2, .05, .735), mat('RA_Can', 0x2a6ad8, .8, .25), t, 12)
    # utility poles + wires
    wires_g = node('wires', rt)
    poles = [(-14, -1.75), (0, 1.75), (14, -1.75)]
    for k, (x, y) in enumerate(poles):
        stick(f'upole{k}', (x, y, 0), (x, y, 10), .14, mat('RA_UPole', 0xa8a6a0, 0, .8, tex='concrete_col.jpg'), rt, 12)
        box(f'upole_cross{k}', (.12, 1.6, .12), (x, y, 9.4), M_pole(), rt)
        if k == 1:
            lathe('transformer', [(0, 0), (.3, 0), (.3, .9), (.25, 1.0), (0, 1.0)], (x + .4, y, 7.6), mat('RA_Trans', 0x8a8e92, .5, .4), rt, 20)
        for j in range(3): box(f'upole_tag{k}{j}', (.02, .2, .3), (x - .15, y, 2.2 + j * .35), mat(f'RA_Tag{j}', [0xf0d040, 0xf4f4f0, 0x3a8ad8][j], 0, .6), rt)
    for (xa, ya), (xb, yb) in zip(poles[:-1], poles[1:]):
        for j, dz in enumerate((0, -.25, -.5, -.75, -1.0)):
            for s in (-1, 1):
                if j > 2 and s > 0: continue
                pts = []
                for i in range(13):
                    t = i / 12; sag = .6 + .2 * j
                    pts.append((xa + (xb - xa) * t, ya + (yb - ya) * t + s * .7, 9.4 + dz - sag * math.sin(PI * t)))
                tube(f'wire{xa}_{j}_{s}', pts, .012, M_blackmatte(), wires_g, 4)
    for k in range(5):
        x = -12 + k * 6; yb = W / 2 - .1 if k % 2 else -W / 2 + .1
        tube(f'drop_wire{k}', [(x, 0, 9.0)] + [(x + .3, yb * .5, 8.0), (x + .5, yb, 7.0)], .01, M_blackmatte(), wires_g, 4)
    # lamp + mirror
    stick('lamp_arm', (-6, 1.9, 5.0), (-6, .9, 5.4), .04, M_pole(), rt, 8)
    lamp = node('lamp_lit', rt)
    rbox('lamp_head', (.25, .45, .12), (-6, .8, 5.35), glow('RA_LampHead', 0xfff0c8, 14), lamp, .03)
    stick('mirror_post', (9, -1.85, 0), (9, -1.85, 2.6), .04, mat('RA_Orange', 0xe8701a, .3, .4), rt, 8)
    sphere('mirror', .35, (9, -1.7, 2.8), mat('RA_Mirror', 0xe8eef2, 1, .03), rt, 24, 12, (1, .25, 1))
    torus('mirror_rim', .35, .04, (9, -1.72, 2.8), mat('RA_Orange', 0xe8701a, .3, .4), rt, 32, 8).rotation_euler = (PI / 2, 0, 0)
    # parked vehicles + clutter
    sc = node('scooter', rt, (-3, 1.3, 0), (0, 0, PI / 2))
    V.hd_delivery_scooter(sc)
    car = node('car', rt, (-14, -.6, 0), (0, 0, PI / 2))
    V.hd_compact_car(car)
    for k in range(5):
        sculpt(f'recycle_bag{k}', [E((15 + k * .4, -1.65 + (k % 2) * .2, .3), 1, (.25, .2, .3))], rt, mat(f'RA_Bag{k % 2}', [0xe8eef4, 0x2a6ad8][k % 2], 0, .3, transm=.3, alpha=.85), res=.02)
    for k in range(4):
        x = -9 + k * .5
        lathe(f'pot{k}', [(0, 0), (.16, 0), (.2, .35), (0, .35)], (x, 1.75, 0), mat('RA_Pot', 0xc86a3a, 0, .7), rt, 16)
        sculpt(f'pot_plant{k}', [E((x, 1.75, .55), 1, (.2, .2, .25))], rt, mat('RA_Leaf', 0x3a7a2a, 0, .7), res=.02)
    D_ = 4.0
    clip(lamp, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (.62, OFF), (.72, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, p in enumerate(paras):
        clip(p, 'wind', 'rotation_euler', [(t, (.03 * math.sin(t * 2.4 + k), .03 * math.cos(t * 1.9 + k), 0)) for t in [i * .25 for i in range(17)]])
    clip(wires_g, 'wind', 'location', [(t, (0, .03 * math.sin(t * 1.5), 0)) for t in [i * .5 for i in range(9)]])

hangang.keep_origin = True
alley.keep_origin = True
ASSETS = {'ka_set_hangang': hangang, 'ka_set_alley': alley}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
