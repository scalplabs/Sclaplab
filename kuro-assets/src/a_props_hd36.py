"""Props HD batch 36 (noraebang & fandom night): karaoke box with lyric screen (lyric wipe, speakers pulse), coin karaoke booth (door swings, neon),
mirror disco ball with pin spots (spins), maracas (shake), fan light stick (waves, core pulses), photocard binder (page flips),
acrylic character stand on turntable (spins), slogan towel banner (ripples), bubble machine (wand wheel turns, bubbles fly),
fog machine (fog rolls out), karaoke remote + song book (buttons press), cheer fans (wave).
All names/logos fictional (KURO).  run: python3 a_props_hd36.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd3 import _tex
from a_props_hd23 import flat_uv

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PI = math.pi

def M_plas(c, r=.35): return mat(f'NB_Plas{c:x}', c, 0, r, coat=.3)
def M_acryl(): return mat('NB_Acrylic', 0xf4f8ff, 0, .03, transm=.9, ior=1.49, alpha=.35, double=True)
def M_neon(c, s=6): return M_glow(f'NB_Neon{c:x}', c, s)
def M_texe(name, fn, s=1.6): return mat(name, 0xffffff, 0, .25, tex=fn, emit=0xffffff, emit_s=s, emit_tex=True)
def M_tex(name, fn, r=.45, double=False): return mat(name, 0xffffff, 0, r, tex=fn, double=double)

def plane_uv(name, w, h, loc, m, parent, uv=(0, 0, 1, 1), rot=(0, 0, 0), top=False):
    """w x h plane in local xz facing -y, UV sub-rect; top=True -> hinged at its top edge (z from -h..0)"""
    bm = bmesh.new(); L = bm.loops.layers.uv.verify()
    z0, z1 = (-h, 0) if top else (-h / 2, h / 2)
    vs = [bm.verts.new((x, 0, z)) for x, z in ((-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1))]
    f = bm.faces.new(vs); u0, v0, u1, v1 = uv
    for l, c in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))): l[L].uv = c
    o = from_bm(name, bm, m, parent); o.location = loc; o.rotation_euler = rot; return o

def disc_uv(name, pts, loc, m, parent, depth=.003, rot=(0, 0, 0)):
    """flat polygon (x, z) facing -y with planar UVs (front face) and a thin back+rim"""
    xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
    mx, Mx, mz, Mz = min(xs), max(xs), min(zs), max(zs)
    bm = bmesh.new(); L = bm.loops.layers.uv.verify()
    fr = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]
    bk = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    f = bm.faces.new(fr[::-1])
    for l in f.loops: l[L].uv = ((l.vert.co.x - mx) / (Mx - mx), (l.vert.co.z - mz) / (Mz - mz))
    g = bm.faces.new(bk)
    for l in g.loops: l[L].uv = (1 - (l.vert.co.x - mx) / (Mx - mx), (l.vert.co.z - mz) / (Mz - mz))
    n = len(pts)
    for i in range(n): bm.faces.new((fr[i], fr[(i + 1) % n], bk[(i + 1) % n], bk[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); o.location = loc; o.rotation_euler = rot; return o

# ---------------------------------------------------------------- textures (all fictional)
def _screen(im, d):
    W, H = im.size
    for y in range(H): d.line([(0, y), (W, y)], fill=(int(20 + 40 * y / H), int(30 + 30 * y / H), int(110 + 90 * y / H)))
    for k in range(40):
        r = random.Random(k); x, y, s = r.uniform(0, W), r.uniform(0, H * .55), r.uniform(1, 4)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(230, 230, 255))
    d.polygon([(0, H * .62), (W * .25, H * .45), (W * .5, H * .6), (W * .78, H * .4), (W, H * .58), (W, H), (0, H)], fill=(18, 30, 70))
    f = ImageFont.truetype(FB, 58); f2 = ImageFont.truetype(FB, 30); f3 = ImageFont.truetype(FR, 26)
    d.rounded_rectangle([20, 18, 330, 70], 12, fill=(240, 60, 120)); d.text((36, 24), 'KURO SING', font=f2, fill=(255, 255, 255))
    d.text((W - 260, 24), 'No. 48213', font=f2, fill=(255, 240, 120))
    d.text((60, H * .66), 'Under the neon rain', font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 60))
    d.text((60, H * .66 + 80), 'we sing until the morning', font=f, fill=(140, 220, 255), stroke_width=3, stroke_fill=(20, 20, 60))
    d.text((60, H - 60), 'Song: Midnight Kuro  /  Lyrics: K. Lab', font=f3, fill=(200, 210, 255))
    for k in range(4): d.ellipse([W - 220 + k * 50, H * .58, W - 190 + k * 50, H * .58 + 30], fill=(255, 220, 60) if k < 2 else (90, 90, 120))

def _cards(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 248, 252))
    cols = [(255, 170, 200), (170, 210, 255), (255, 230, 150), (180, 240, 200), (220, 190, 255), (255, 200, 160), (160, 230, 240), (250, 180, 230), (200, 220, 170)]
    f = ImageFont.truetype(FB, 26); cw, ch = W / 3, H / 3
    for i in range(9):
        cx, cy = (i % 3) * cw, (i // 3) * ch
        x0, y0, x1, y1 = cx + 14, cy + 14, cx + cw - 14, cy + ch - 14
        c = cols[i]
        for y in range(int(y0), int(y1)):
            t = (y - y0) / (y1 - y0); d.line([(x0, y), (x1, y)], fill=tuple(int(cc * (1 - .35 * t)) for cc in c))
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 10
        d.ellipse([mx - 60, my - 55, mx + 60, my + 55], fill=(30, 30, 36))
        d.polygon([(mx - 55, my - 25), (mx - 45, my - 85), (mx - 15, my - 50)], fill=(30, 30, 36))
        d.polygon([(mx + 55, my - 25), (mx + 45, my - 85), (mx + 15, my - 50)], fill=(30, 30, 36))
        for s in (-1, 1): d.ellipse([mx + s * 25 - 12, my - 12, mx + s * 25 + 12, my + 12], fill=(255, 220, 60))
        d.text((x0 + 12, y1 - 40), f'KURO {i + 1:02d}', font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(60, 40, 80))
        d.rectangle([x0, y0, x1, y1], outline=(255, 255, 255), width=5)

def _cat(im, d):
    W, H = im.size
    for y in range(H): d.line([(0, y), (W, y)], fill=(int(255 - 50 * y / H), int(190 + 30 * y / H), int(220)))
    cx, cy = W / 2, H * .45
    d.ellipse([cx - 170, cy + 60, cx + 170, cy + 420], fill=(34, 32, 40))
    d.ellipse([cx - 190, cy - 160, cx + 190, cy + 170], fill=(34, 32, 40))
    for s in (-1, 1):
        d.polygon([(cx + s * 170, cy - 40), (cx + s * 150, cy - 260), (cx + s * 40, cy - 140)], fill=(34, 32, 40))
        d.polygon([(cx + s * 150, cy - 70), (cx + s * 140, cy - 210), (cx + s * 70, cy - 130)], fill=(255, 150, 180))
        d.ellipse([cx + s * 80 - 42, cy - 40, cx + s * 80 + 42, cy + 50], fill=(255, 215, 60))
        d.ellipse([cx + s * 80 - 12, cy - 30, cx + s * 80 + 12, cy + 40], fill=(20, 20, 20))
        d.ellipse([cx + s * 80 - 22, cy - 20, cx + s * 80 - 8, cy - 6], fill=(255, 255, 255))
        d.ellipse([cx + s * 130 - 30, cy + 70, cx + s * 130 + 30, cy + 100], fill=(255, 140, 170))
    d.polygon([(cx - 14, cy + 70), (cx + 14, cy + 70), (cx, cy + 86)], fill=(255, 140, 170))
    d.rectangle([cx - 120, cy + 180, cx + 120, cy + 230], fill=(240, 60, 120))
    f = ImageFont.truetype(FB, 64); d.text((cx, H - 70), 'KURO', font=f, fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(240, 60, 120))
    for k in range(18):
        r = random.Random(k + 7); x, y = r.uniform(30, W - 30), r.uniform(30, H * .3); s = r.uniform(6, 14)
        d.polygon([(x, y - s), (x + s * .3, y - s * .3), (x + s, y), (x + s * .3, y + s * .3), (x, y + s), (x - s * .3, y + s * .3), (x - s, y), (x - s * .3, y - s * .3)], fill=(255, 255, 255))

def _towel(im, d):
    W, H = im.size
    d.rectangle([0, 0, W, H], fill=(28, 24, 44)); d.rectangle([0, 0, W, 26], fill=(240, 60, 120)); d.rectangle([0, H - 26, W, H], fill=(240, 60, 120))
    f = ImageFont.truetype(FB, int(H * .44)); f2 = ImageFont.truetype(FB, int(H * .14))
    d.text((W / 2, H * .45), 'KURO', font=f, fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(240, 60, 120))
    d.text((W / 2, H * .82), 'FOREVER  WITH  YOU', font=f2, fill=(255, 210, 80), anchor='mm')
    for s in (-1, 1):
        x = W / 2 + s * W * .38; y = H * .45
        d.polygon([(x, y + 40), (x - 50, y - 10), (x - 30, y - 45), (x, y - 25), (x + 30, y - 45), (x + 50, y - 10)], fill=(240, 60, 120))

def _fan(im, d):
    W, H = im.size
    for y in range(H): d.line([(0, y), (W, y)], fill=(255, int(150 + 80 * y / H), int(200 - 40 * y / H)))
    f = ImageFont.truetype(FB, 150); f2 = ImageFont.truetype(FB, 64)
    d.text((W / 2, H * .38), 'KURO', font=f, fill=(255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(220, 40, 110))
    d.text((W / 2, H * .62), 'LOOK AT ME!', font=f2, fill=(220, 40, 110), anchor='mm', stroke_width=4, stroke_fill=(255, 255, 255))
    for k in range(12):
        a = k * PI / 6; x, y = W / 2 + math.cos(a) * W * .42, H / 2 + math.sin(a) * H * .42
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(255, 255, 255))

def _book_edge(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(246, 242, 232))
    for y in range(0, H, 3): d.line([(0, y), (W, y)], fill=(222, 216, 204))
    for k in range(9): d.rectangle([0, k * H / 9, W, k * H / 9 + 8], fill=[(240, 80, 120), (80, 160, 240), (250, 200, 60)][k % 3])

def _book_cover(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(200, 30, 60))
    d.rectangle([30, 30, W - 30, H - 30], outline=(255, 210, 80), width=8)
    f = ImageFont.truetype(FB, 90); f2 = ImageFont.truetype(FB, 40)
    d.text((W / 2, H * .38), 'KURO', font=f, fill=(255, 220, 90), anchor='mm'); d.text((W / 2, H * .55), 'SONG BOOK', font=f2, fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, H * .7), '2027  vol.12', font=f2, fill=(255, 220, 90), anchor='mm')

# ================================================================ 1. karaoke box (TV cabinet)
def karaoke_box(rt):
    cab = mat('NB_Cabinet', 0x2a2a34, .2, .3, coat=.5)
    rbox('cabinet', (1.1, .5, .55), (0, 0, .275), cab, rt, .02)
    rbox('shelf_gap', (.5, .02, .12), (0, -.25, .38), M_blackmatte(), rt, .005)
    rbox('player', (.44, .3, .07), (0, -.12, .37), mat('NB_Player', 0x18181c, .5, .3), rt, .008)
    for k in range(5): sphere(f'led{k}', .005, (-.17 + k * .02, -.272, .38), M_neon([0xff3060, 0x30ff90, 0x30a0ff, 0xffd030, 0xff3060][k], 8), rt, 8, 6)
    cones = []
    for s in (-1, 1):
        rbox(f'grill{s}', (.26, .01, .42), (s * .4, -.252, .27), M_blackmatte(), rt, .006)
        for j, (z, r) in enumerate(((.4, .07), (.17, .095))):
            c = node(f'cone{s}{j}', rt, (s * .4, -.255, z), (PI / 2, 0, 0))
            lathe(f'cone_m{s}{j}', [(0, -.03), (r * .25, -.025), (r * .9, 0), (r, .004)], (0, 0, 0), M_rubber(), c, 32)
            sphere(f'cap{s}{j}', r * .22, (0, -.022, 0), M_satin(), c, 16, 8, (1, .5, 1))
            torus(f'surround{s}{j}', r, .006, (0, 0, 0), M_chrome(), c, 32, 8)
            cones.append(c)
    for s in (-1, 1): torus(f'ring_led{s}', .12, .004, (s * .4, -.257, .17), M_neon(0x30c0ff, 5), rt, 40, 6, (PI / 2, 0, 0))
    # TV
    tv = node('tv', rt, (0, -.02, .58))
    rbox('stand_neck', (.08, .06, .1), (0, .02, .05), M_blackgloss(), tv, .01)
    rbox('bezel', (1.06, .05, .62), (0, 0, .42), M_blackgloss(), tv, .012)
    plane_uv('screen', 1.0, .56, (0, -.026, .42), M_texe('NB_ScreenT', _tex('hd_karaoke_screen.jpg', (1280, 720), _screen)), tv)
    wipe = node('wipe', tv, (-.42, -.028, .42 + .56 * (.5 - .66 - .045)))
    box('wipe_bar', (.012, .002, .05), (0, 0, 0), M_neon(0xff5090, 8), wipe)
    text_mesh('tv_logo', 'KURO', .022, (0, -.026, .125), mat('NB_Silver', 0xc8c8d0, 1, .25), tv)
    # mics on cabinet
    for s, col in ((-1, 0xd02040), (1, 0x2050d0)):
        m = node(f'mic{s}', rt, (s * .2, -.1, .555), (0, PI / 2 - .2, 0.3 * s))
        cyl(f'mic_body{s}', .018, .16, (0, 0, -.08), M_plas(col, .25), m, 20, .014)
        sphere(f'mic_head{s}', .028, (0, 0, .1), mat('NB_Mesh', 0x9a9aa4, .9, .45, ntex='metal_mesh_nrm.jpg' if os.path.exists(os.path.join(TEX, 'metal_mesh_nrm.jpg')) else None), m, 20, 12)
        torus(f'mic_ring{s}', .021, .004, (0, 0, .078), M_chrome(), m, 24, 8)
    D = 4.0
    clip(wipe, 'sing', 'location', [(0, wipe.location[:]), (D, (.42, wipe.location[1], wipe.location[2]))], linear=True)
    for i, c in enumerate(cones):
        ks = [(t * .25, (1, 1, 1.0 + (.35 if (t + i) % 2 == 0 else 0))) for t in range(int(D / .25) + 1)]
        clip(c, 'sing', 'scale', ks)

# ================================================================ 2. coin karaoke booth
def coin_booth(rt):
    W, Dp, H = 1.3, 1.2, 2.2
    wall = mat('NB_BoothWall', 0x1c1a28, .1, .4, coat=.3)
    foam = mat('NB_Foam', 0x2a2440, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=3)
    box('floor', (W, Dp, .05), (0, 0, .025), mat('NB_Floor', 0x3a3446, 0, .6, ntex='carpet_gray_nrm.jpg', nstr=2), rt)
    box('back', (W, .05, H), (0, Dp / 2 - .025, H / 2), wall, rt)
    for s in (-1, 1): box(f'side{s}', (.05, Dp, H), (s * (W / 2 - .025), 0, H / 2), wall, rt)
    box('roof', (W, Dp, .06), (0, 0, H - .03), wall, rt)
    for i in range(4):
        for j in range(5): rbox(f'foam{i}{j}', (.28, .04, .36), (-.45 + i * .3, Dp / 2 - .07, .35 + j * .38), foam, rt, .02)
    # front frame + glass door
    box('front_top', (W, .06, .28), (0, -Dp / 2 + .03, H - .14), wall, rt)
    box('front_r', (.36, .06, H - .28), (W / 2 - .18, -Dp / 2 + .03, (H - .28) / 2), wall, rt)
    text_mesh('booth_no', 'ROOM 07', .07, (W / 2 - .18, -Dp / 2 - .002, 1.6), M_neon(0xffd040, 4), rt)
    for k, col in enumerate((0xff3090, 0x30c8ff)):
        box(f'neon_v{k}', (.015, .015, H - .1), (-W / 2 + .01 + k * (W - .02), -Dp / 2 - .005, H / 2), M_neon(col), rt)
    box('neon_top', (W, .015, .015), (0, -Dp / 2 - .005, H - .02), M_neon(0xff3090), rt)
    text_mesh('sign', 'KURO COIN SING', .1, (0, -Dp / 2 - .004, H - .14), M_neon(0x30e8ff, 5), rt)
    dw = W - .36
    door = node('door', rt, (-W / 2, -Dp / 2 + .03, 0))
    for nm, sz, lc in (('d_l', (.04, .04, H - .3), (.02, 0, (H - .3) / 2)), ('d_r', (.04, .04, H - .3), (dw - .02, 0, (H - .3) / 2)),
                       ('d_t', (dw, .04, .04), (dw / 2, 0, H - .32)), ('d_b', (dw, .04, .06), (dw / 2, 0, .03))):
        box(nm, sz, lc, M_satin(), door)
    box('d_glass', (dw - .06, .01, H - .38), (dw / 2, 0, (H - .3) / 2 + .02), mat('NB_BoothGlass', 0xc8e0ff, 0, .02, transm=.95, alpha=.25, double=True), door)
    stick('d_handle', (dw - .08, -.04, .9), (dw - .08, -.04, 1.2), .012, M_chrome(), door)
    # inside
    box('bench', (W - .2, .4, .08), (0, Dp / 2 - .3, .45), mat('NB_Vinyl', 0xb02040, 0, .35, coat=.4), rt)
    for s in (-1, 1): box(f'bench_leg{s}', (.05, .35, .42), (s * .5, Dp / 2 - .3, .21), M_blackmatte(), rt)
    rbox('in_tv', (.7, .04, .42), (0, Dp / 2 - .075, 1.55), M_blackgloss(), rt, .01)
    plane_uv('in_screen', .66, .37, (0, Dp / 2 - .096, 1.55), M_texe('NB_ScreenT', 'hd_karaoke_screen.jpg'), rt)
    rbox('coin_box', (.18, .1, .3), (W / 2 - .12, -.1, 1.15), mat('NB_CoinBox', 0xd8d8e0, .7, .3), rt, .01)
    box('coin_slot', (.04, .005, .006), (W / 2 - .12, -.152, 1.25), M_blackmatte(), rt)
    rbox('coin_lcd', (.1, .004, .04), (W / 2 - .12, -.151, 1.18), M_neon(0x40ff80, 3), rt, .002)
    for k in range(2):
        m = node(f'in_mic{k}', rt, (-.25 + k * .5, Dp / 2 - .3, .5), (0, PI / 2, 0))
        cyl(f'in_mic_b{k}', .018, .18, (0, 0, -.09), M_plas(0x202024, .3), m, 16, .014)
        sphere(f'in_mic_h{k}', .028, (0, 0, .1), M_satin(), m, 16, 10)
    for k in range(6):
        sphere(f'spot{k}', .025, (-.5 + k * .2, 0, H - .07), M_neon([0xff3090, 0x30c8ff, 0xffd040][k % 3], 5), rt, 12, 8, (1, 1, .5))
    D = 4.0
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.8, (0, 0, -1.6)), (3.0, (0, 0, -1.6)), (D, (0, 0, 0))])
    rest(0)

# ================================================================ 3. disco ball
def disco_ball(rt):
    R, Z = .25, 1.55
    stick('rod', (0, 0, 2.2), (0, 0, Z + R + .1), .008, M_chrome(), rt, 8)
    rbox('motor', (.09, .09, .07), (0, 0, 2.2), M_blackmatte(), rt, .01)
    b = node('ball', rt, (0, 0, Z))
    sphere('ball_core', R * .97, (0, 0, 0), M_blackmatte(), b, 32, 16)
    bm = bmesh.new(); seg, ring = 40, 20
    for i in range(1, ring - 1):
        ph0, ph1 = PI * i / ring, PI * (i + 1) / ring
        n = max(6, int(seg * math.sin((ph0 + ph1) / 2)))
        for j in range(n):
            th0, th1 = 2 * PI * j / n, 2 * PI * (j + 1) / n
            g = .1
            a0, a1 = ph0 + (ph1 - ph0) * g / 2, ph1 - (ph1 - ph0) * g / 2
            b0, b1 = th0 + (th1 - th0) * g / 2, th1 - (th1 - th0) * g / 2
            q = [Vector((math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), math.cos(a))) * R for a, t in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))]
            nrm = sum(q, Vector()).normalized()
            vs = [bm.verts.new(p + nrm * .002) for p in q]
            bm.faces.new(vs[::-1])
    tiles = from_bm('tiles', bm, mat('NB_Mirror', 0xf0f0f4, 1, .04), b); shade(tiles, False, 0)
    sphere('cap_top', .03, (0, 0, R), M_chrome(), b, 16, 8)
    torus('hook', .02, .004, (0, 0, R + .035), M_chrome(), b, 20, 6, (PI / 2, 0, 0))
    # pin spots on floor stands aiming at the ball
    for k, (x, col) in enumerate(((-.85, 0xff3090), (.85, 0x30c8ff))):
        stick(f'stand{k}', (x, 0, 0), (x, 0, .5), .012, M_blackmatte(), rt, 8)
        for a in range(3): stick(f'leg{k}{a}', (x, 0, .1), (x + math.cos(a * 2.1) * .18, math.sin(a * 2.1) * .18, 0), .008, M_blackmatte(), rt, 6)
        aim = Vector((0, 0, Z)) - Vector((x, 0, .55)); rot = Vector((0, 0, 1)).rotation_difference(aim).to_euler()
        h = node(f'pin{k}', rt, (x, 0, .55), tuple(rot))
        cyl(f'pin_can{k}', .05, .16, (0, 0, -.04), M_blackgloss(), h, 24)
        cyl(f'pin_lens{k}', .042, .004, (0, 0, .12), M_neon(col, 10), h, 24)
        cyl(f'pin_beam{k}', .04, aim.length - .2, (0, 0, .125), mat(f'NB_Beam{col:x}', col, 0, .5, emit=col, emit_s=1.2, alpha=.12, double=True), h, 24, .12, cap=False)
    # reflected light dots on the floor
    for k in range(26):
        r = random.Random(k); a, d = r.uniform(0, 2 * PI), r.uniform(.4, 1.4)
        cyl(f'dot{k}', r.uniform(.015, .03), .002, (math.cos(a) * d, math.sin(a) * d, .001), M_neon([0xffffff, 0xff70b0, 0x70d0ff][k % 3], 3), rt, 12)
    D = 6.0
    clip(b, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * PI))], linear=True)

# ================================================================ 4. maracas
def maracas(rt):
    cols = [(0xe83a3a, 0xf6c83a), (0x3a8ae8, 0x5ad87a)]
    ms = []
    for k, (c1, c2) in enumerate(cols):
        m = node(f'maraca{k}', rt, (-.07 + k * .14, 0, .02), (0, (-1 if k == 0 else 1) * .25, 0))
        lathe(f'handle{k}', [(0, 0), (.012, 0), (.014, .02), (.01, .1), (.012, .13), (0, .13)], (0, 0, 0), M_walnut(), m, 20)
        z0 = .13
        prof = [(.012, 0), (.03, .015), (.045, .04), (.05, .07), (.045, .1), (.028, .125), (0, .135)]
        lathe(f'gourd{k}', prof, (0, 0, z0), M_plas(c1, .3), m, 40)
        for j, (z, r) in enumerate(((.04, .046), (.07, .051), (.1, .046))):
            torus(f'band{k}{j}', r, .0035, (0, 0, z0 + z), M_plas(c2 if j != 1 else 0xffffff, .3), m, 40, 8)
        for j in range(6):
            a = j * PI / 3
            sphere(f'dot{k}{j}', .007, (math.cos(a) * .05, math.sin(a) * .05, z0 + .055), M_plas(0xffffff, .3), m, 10, 6, (.5, .5, 1))
        ms.append(m)
    D = 1.0
    for k, m in enumerate(ms):
        r0 = m.rotation_euler[:]
        sg = -1 if k == 0 else 1
        clip(m, 'shake', 'rotation_euler', [(0, r0), (.12 + k * .25, (r0[0] - .35, r0[1] + sg * .15, 0)), (.25 + k * .25, r0), (.5 + k * .25 % .5, (r0[0] + .3, r0[1], 0)), (D, r0)])

# ================================================================ 5. fan light stick
def lightstick(rt):
    s = node('stick', rt, (0, 0, 0))
    lathe('grip', [(0, 0), (.02, 0), (.022, .01), (.019, .05), (.021, .15), (.024, .2), (.03, .215), (0, .215)], (0, 0, 0), M_plas(0x202028, .4), s, 32)
    for k in range(8): torus(f'grip_rib{k}', .0205, .0018, (0, 0, .06 + k * .011), M_rubber(), s, 32, 6)
    rbox('button', (.012, .008, .025), (0, -.021, .17), M_plas(0xf03070), s, .003)
    torus('strap_loop', .01, .002, (0, 0, -.004), M_satin(), s, 16, 6, (PI / 2, 0, 0))
    tube('strap', [Vector((0, 0, -.01)), Vector((.02, -.01, -.06)), Vector((0, 0, -.11)), Vector((-.02, .01, -.06)), Vector((0, 0, -.01))], .003, mat('NB_Strap', 0xf03070, 0, .7), s, 6)
    lathe('collar', [(.03, 0), (.04, .006), (.043, .02), (.036, .03)], (0, 0, .21), mat('NB_Silver', 0xc8c8d0, 1, .25), s, 40)
    sphere('globe', .085, (0, 0, .32), mat('NB_Globe', 0xffffff, 0, .05, transm=.9, ior=1.45, alpha=.3, double=True), s, 40, 24)
    core = node('core', s, (0, 0, .32))
    # heart-shaped glowing core
    hp = []
    for i in range(48):
        t = 2 * PI * i / 48
        hp.append((16 * math.sin(t) ** 3 * .0028, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * .0028 + .006))
    h = extrude_shape('heart', hp, .025, M_neon(0xff4a9a, 6), core); bevel(h, .005, 3)
    for k in range(10):
        a = k * 2 * PI / 10
        sphere(f'spark{k}', .006, (math.cos(a) * .065, math.sin(a) * .065 * .3, math.sin(a) * .065), M_neon(0xffffff, 6), core, 8, 6)
    text_mesh('logo', 'KURO', .018, (0, -.042, .24), M_plas(0xffffff), s)
    D = 2.0
    clip(s, 'cheer', 'rotation_euler', [(0, (0, -.35, 0)), (D / 2, (0, .35, 0)), (D, (0, -.35, 0))])
    clip(core, 'cheer', 'scale', [(0, (1, 1, 1)), (.25, (1.18,) * 3), (.5, (1, 1, 1)), (.75, (1.18,) * 3), (1.0, (1, 1, 1)), (1.25, (1.18,) * 3), (1.5, (1, 1, 1)), (1.75, (1.18,) * 3), (D, (1, 1, 1))])
    clip(core, 'cheer', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * PI))], linear=True)

# ================================================================ 6. photocard binder
def photocard_binder(rt):
    cv = mat('NB_BinderCover', 0xf0a8c8, 0, .45, coat=.5, ntex='leather_nrm.jpg' if os.path.exists(os.path.join(TEX, 'leather_nrm.jpg')) else None, nstr=.5)
    PW, PD = .24, .31
    for s in (-1, 1): rbox(f'cover{s}', (PW + .02, PD + .02, .008), (s * (PW / 2 + .03), 0, .004), cv, rt, .003)
    rbox('spine', (.05, PD + .02, .006), (0, 0, .003), cv, rt, .002)
    for k in range(4):
        torus(f'ring{k}', .022, .003, (0, -.11 + k * .073, .03), M_chrome(), rt, 32, 8, (PI / 2, 0, 0))
    rbox('mech', (.03, .27, .008), (0, 0, .012), M_chrome(), rt, .003)
    cards = M_tex('NB_Cards', _tex('hd_photocards.jpg', (900, 1260), _cards), .35, True)
    sleeve = mat('NB_Sleeve', 0xffffff, 0, .03, alpha=.18, coat=1, double=True)
    def page(name, parent, x_off, z):
        p = node(name, parent, (0, 0, z))
        plane_uv(name + '_c', PW - .01, PD - .01, (x_off + PW / 2 + .03, 0, .0006), cards, p, rot=(-PI / 2, 0, 0))
        plane_uv(name + '_s', PW, PD, (x_off + PW / 2 + .03, 0, .0014), sleeve, p, rot=(-PI / 2, 0, 0))
        for i in (1, 2):
            box(f'{name}_seam_v{i}', (.002, PD - .01, .0004), (x_off + .03 + .005 + (PW - .01) * i / 3, 0, .0016), mat('NB_Seam', 0xe8e8f0, 0, .4, alpha=.5), p)
            box(f'{name}_seam_h{i}', (PW - .01, .002, .0004), (x_off + PW / 2 + .03, -PD / 2 + .005 + (PD - .01) * i / 3, .0016), mat('NB_Seam', 0xe8e8f0, 0, .4, alpha=.5), p)
        return p
    for k in range(3):
        page(f'left{k}', rt, -(PW + .06), .01 + k * .002)
        page(f'right{k}', rt, 0, .01 + k * .002)
    fl = page('flip', rt, 0, .018)
    for k in range(3):
        c = rbox(f'loose{k}', (.055, .085, .001), (.32 + k * .02, -.08 + k * .05, .001 + k * .0012), M_tex('NB_Cards', 'hd_photocards.jpg'), rt, .002, rot=(0, 0, .3 * k - .2))
        uv_box(c, .17, (k * .33, .66))
    D = 3.0
    clip(fl, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.7, (0, -PI + .02, 0)), (D, (0, -PI + .02, 0))])
    rest(0)

# ================================================================ 7. acrylic character stand
def acrylic_stand(rt):
    lathe('turntable', [(0, 0), (.09, 0), (.095, .008), (.09, .022), (0, .022)], (0, 0, 0), M_blackgloss(), rt, 48)
    torus('tt_led', .091, .003, (0, 0, .014), M_neon(0xff60b0, 4), rt, 48, 6)
    st = node('stand', rt, (0, 0, .022))
    rbox('base', (.12, .07, .008), (0, 0, .004), M_acryl(), st, .004)
    plane_uv('base_print', .1, .05, (0, 0, .0085), M_tex('NB_CatT', _tex('hd_kuro_cat.jpg', (720, 1000), _cat)), st, uv=(0, 0, 1, .08), rot=(-PI / 2, 0, 0))
    rbox('slot', (.06, .006, .004), (0, 0, .01), M_acryl(), st, .001)
    pw, ph = .11, .16
    rbox('panel', (pw + .01, .004, ph + .01), (0, 0, .013 + ph / 2), M_acryl(), st, .004)
    plane_uv('art_f', pw, ph, (0, -.0021, .013 + ph / 2), M_tex('NB_CatT', 'hd_kuro_cat.jpg', .3), st)
    plane_uv('art_b', pw, ph, (0, .0021, .013 + ph / 2), M_tex('NB_CatT', 'hd_kuro_cat.jpg', .3), st, uv=(1, 0, 0, 1), rot=(0, 0, PI))
    D = 6.0
    clip(st, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * PI))], linear=True)

# ================================================================ 8. slogan towel banner
def slogan_towel(rt):
    for s in (-1, 1):
        stick(f'post{s}', (s * .6, 0, 0), (s * .6, 0, 1.25), .012, M_chrome(), rt, 12)
        rbox(f'foot{s}', (.18, .25, .02), (s * .6, 0, .01), M_blackmatte(), rt, .006)
    stick('bar', (-.63, 0, 1.22), (.63, 0, 1.22), .01, M_chrome(), rt, 12)
    for s in (-1, 1): sphere(f'knob{s}', .016, (s * .64, 0, 1.22), M_chrome(), rt, 12, 8)
    tw = M_tex('NB_Towel', _tex('hd_slogan_towel.jpg', (1600, 400), _towel), .9, True)
    tw.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .6
    N, Wd, Ht = 14, 1.0, .25
    strips = []
    for i in range(N):
        sx = -Wd / 2 + (i + .5) * Wd / N
        sn = node(f'strip{i}', rt, (sx, -.012, 1.2))
        plane_uv(f'strip_m{i}', Wd / N + .001, Ht, (0, 0, 0), tw, sn, uv=(i / N, 0, (i + 1) / N, 1), top=True)
        for j in range(3): stick(f'fringe{i}{j}', (-Wd / N / 2 + (j + .5) * Wd / N / 3, 0, -Ht), (-Wd / N / 2 + (j + .5) * Wd / N / 3, 0, -Ht - .025), .0015, mat('NB_Fringe', 0xf03c78, 0, .9), sn, 4)
        strips.append(sn)
    for i in range(1, N, 3): torus(f'clip{i}', .014, .003, (-Wd / 2 + (i + .5) * Wd / N, -.004, 1.214), M_chrome(), rt, 16, 6, (0, PI / 2, 0))
    D = 2.0
    for i, sn in enumerate(strips):
        ph = i / N * 2 * PI
        ks = [(t * D / 8, (.22 * math.sin(2 * PI * t / 8 + ph), 0, .03 * math.sin(2 * PI * t / 8 + ph + 1))) for t in range(9)]
        clip(sn, 'wave', 'rotation_euler', ks)

# ================================================================ 9. bubble machine
def M_bubble(): return mat('NB_Bubble', 0xe8f4ff, .2, .02, alpha=.22, coat=1, ior=1.33, emit=0x9ad0ff, emit_s=.15, double=True)
def bubble_machine(rt):
    body = M_plas(0x30a8e8, .3)
    rbox('body', (.32, .26, .2), (0, 0, .1), body, rt, .03)
    rbox('top_lid', (.3, .24, .02), (0, 0, .205), M_plas(0xf6f6fa), rt, .01)
    stick('handle', (-.1, 0, .215), (-.1, 0, .26), .008, M_plas(0xf6f6fa), rt, 8)
    stick('handle2', (.1, 0, .215), (.1, 0, .26), .008, M_plas(0xf6f6fa), rt, 8)
    stick('handle_bar', (-.1, 0, .26), (.1, 0, .26), .01, M_plas(0xf6f6fa), rt, 8)
    for i in range(6): stick(f'vent{i}', (-.13, .131, .06 + i * .022), (.13, .131, .06 + i * .022), .003, M_blackmatte(), rt, 6)
    rbox('tray', (.26, .08, .03), (0, -.15, .035), mat('NB_Liquid', 0xbfe8ff, 0, .05, alpha=.6, coat=1), rt, .01)
    w = node('wheel', rt, (0, -.15, .12), (PI / 2, 0, 0))
    cyl('hub', .025, .03, (0, 0, -.015), M_plas(0xf8d030), w, 20)
    for k in range(8):
        a = k * PI / 4
        stick(f'spoke{k}', (0, 0, 0), (math.cos(a) * .08, math.sin(a) * .08, 0), .003, M_plas(0xf8d030), w, 6)
        torus(f'wand{k}', .02, .0025, (math.cos(a) * .1, math.sin(a) * .1, 0), M_plas([0xff4a8a, 0x4ad08a, 0xffa030, 0x8a6aff][k % 4]), w, 20, 6)
        cyl(f'film{k}', .019, .0004, (math.cos(a) * .1, math.sin(a) * .1, -.0002), M_bubble(), w, 20)
    sphere('power_led', .006, (.12, -.131, .17), M_neon(0x40ff80, 6), rt, 8, 6)
    D = 3.0
    clip(w, 'blow', 'rotation_euler', [(0, (PI / 2, 0, 0)), (D, (PI / 2, -2 * PI, 0))], linear=True)
    for k in range(14):
        r = random.Random(k); t0 = k * D / 14
        p = node(f'bub{k}', rt, (0, -.15, .2)); p.scale = (.01,) * 3
        sphere(f'bub_m{k}', r.uniform(.015, .035), (0, 0, 0), M_bubble(), p, 20, 12)
        st = (r.uniform(-.08, .08), -.2, .2)
        end = (st[0] + r.uniform(-.4, .4), -.9 - r.uniform(0, .5), .5 + r.uniform(0, .5))
        mid = ((st[0] + end[0]) / 2, (st[1] + end[1]) / 2, end[2] + .1)
        t1 = min(t0 + D * .9, D)
        keys_l = [(0, st), (t0, st), ((t0 + t1) / 2, mid), (t1, end)] + ([(D, end)] if t1 < D else [])
        keys_s = [(0, (.01,) * 3), (t0, (.01,) * 3), (t0 + .1, (1,) * 3), (t1 - .1, (1,) * 3), (t1, (.01,) * 3)] + ([(D, (.01,) * 3)] if t1 < D else [])
        clip(p, 'blow', 'location', keys_l); clip(p, 'blow', 'scale', keys_s)

# ================================================================ 10. fog machine
def M_fog(): return mat('NB_Fog', 0xf0f0f6, 0, 1, alpha=.1, emit=0xe8e8ff, emit_s=.25, double=True)
def fog_machine(rt):
    rbox('body', (.42, .22, .18), (0, 0, .11), mat('NB_FogBody', 0x1c1c22, .6, .35), rt, .015)
    for i in range(9): stick(f'vent{i}', (-.17 + i * .04, -.111, .06), (-.17 + i * .04, -.111, .16), .004, M_blackmatte(), rt, 6)
    tube('handle', [Vector((-.15, 0, .2)), Vector((-.15, 0, .26)), Vector((.15, 0, .26)), Vector((.15, 0, .2))], .01, M_satin(), rt, 10)
    for s in (-1, 1):
        for t in (-1, 1): cyl(f'foot{s}{t}', .015, .02, (s * .18, t * .08, 0), M_rubber(), rt, 12)
    n = node('nozzle', rt, (0, -.11, .12), (PI / 2, 0, 0))
    lathe('nozzle_m', [(.03, 0), (.028, .04), (.018, .07), (.016, .09)], (0, 0, 0), M_chrome(), n, 24, close_top=False, close_bot=False)
    rbox('tank', (.1, .09, .12), (.16, .14, .07), mat('NB_FogTank', 0xc8d8f0, 0, .05, alpha=.55, coat=1), rt, .01)
    rbox('label', (.2, .002, .04), (-.05, -.112, .19), mat('NB_FogLabel', 0xf0d030, 0, .5), rt, .002)
    text_mesh('label_t', 'KURO FOG 900', .018, (-.05, -.114, .185), M_blackmatte(), rt)
    sphere('ready', .006, (.15, -.112, .19), M_neon(0xff3030, 8), rt, 8, 6)
    rbox('remote', (.06, .1, .025), (.33, -.1, .012), M_plas(0x2a2a30), rt, .008)
    rbox('rem_btn', (.03, .03, .006), (.33, -.11, .027), M_plas(0xe83030), rt, .004)
    tube('cable', [Vector((.21, .02, .05)), Vector((.27, .0, .01)), Vector((.33, -.05, .005))], .004, M_rubber(), rt, 6)
    D = 4.0
    for k in range(22):
        r = random.Random(k); t0 = (k / 22) * D * .85
        p = node(f'fog{k}', rt, (0, -.2, .12)); p.scale = (.01,) * 3
        for j in range(5):
            o = (r.uniform(-.04, .04), r.uniform(-.04, .04), r.uniform(-.02, .03))
            sphere(f'fog_m{k}_{j}', r.uniform(.035, .06), o, M_fog(), p, 14, 8, (1, 1, .8))
        end = (r.uniform(-.35, .35), -1.4 - r.uniform(0, .4), .12 + r.uniform(-.05, .18))
        t1 = min(t0 + D * .7, D)
        kl = [(0, (0, -.2, .12)), (t0, (0, -.2, .12)), (t1, end)] + ([(D, end)] if t1 < D else [])
        ks = [(0, (.01,) * 3), (t0, (.01,) * 3), (t0 + .15, (1, 1, .7)), (t1 - .2, (3.2, 3, 1.6)), (t1, (.01,) * 3)] + ([(D, (.01,) * 3)] if t1 < D else [])
        clip(p, 'fog', 'location', kl); clip(p, 'fog', 'scale', ks)

# ================================================================ 11. karaoke remote + song book
def karaoke_remote(rt):
    r = node('remote', rt, (-.08, 0, 0), (0, 0, .15))
    rbox('body', (.13, .32, .03), (0, 0, .015), mat('NB_Remote', 0xf4f4f8, 0, .3, coat=.5), r, .012)
    rbox('face', (.115, .3, .004), (0, 0, .031), mat('NB_RemoteFace', 0x1e2840, 0, .3), r, .006)
    rbox('lcd', (.09, .045, .002), (0, .115, .034), M_glow('NB_LCD', 0x60e0a0, 2), r, .003)
    text_mesh('lcd_t', '48213', .02, (0, .114, .0355), M_blackmatte(), r, rot=(0, 0, 0))
    btn = []
    for i in range(4):
        for j in range(3):
            n = i * 3 + j + 1
            lbl = str(n % 11) if n <= 10 else ('*' if n == 11 else '#')
            b = node(f'btn{n}', r, (-.035 + j * .035, .055 - i * .032, .033))
            rbox(f'btn_m{n}', (.028, .022, .006), (0, 0, .003), M_plas(0xe8e8f0, .3), b, .004)
            text_mesh(f'btn_t{n}', lbl, .012, (0, 0, .0062), M_blackmatte(), b, rot=(0, 0, 0))
            btn.append(b)
    for k, (col, lb) in enumerate(((0xe83050, 'START'), (0x3070e8, 'STOP'), (0xf0b020, 'KEY'))):
        b = node(f'fn{k}', r, (-.038 + k * .038, -.09, .033))
        rbox(f'fn_m{k}', (.032, .018, .006), (0, 0, .003), M_plas(col, .3), b, .006)
        text_mesh(f'fn_t{k}', lb, .006, (0, 0, .0062), M_plas(0xffffff), b, rot=(0, 0, 0))
        btn.append(b)
    for k in range(2): rbox(f'vol{k}', (.05, .016, .006), (-.03 + k * .06, -.125, .036), M_plas(0x60606a), r, .006)
    # song book
    bk = node('book', rt, (.13, 0, 0), (0, 0, -.12))
    cov = M_tex('NB_BookCover', _tex('hd_songbook_cover.jpg', (600, 840), _book_cover), .5)
    rbox('cover', (.21, .29, .006), (0, 0, .067), mat('NB_BookBack', 0xc8203c, 0, .5), bk, .003)
    plane_uv('cover_art', .2, .28, (0, 0, .0702), cov, bk, rot=(-PI / 2, 0, 0))
    rbox('back', (.21, .29, .006), (0, 0, .003), mat('NB_BookBack', 0xc8203c, 0, .5), bk, .003)
    pg = rbox('pages', (.2, .28, .058), (.003, 0, .035), M_tex('NB_BookEdge', _tex('hd_songbook_edge.jpg', (512, 128), _book_edge), .8), bk, .002); uv_box(pg, .06)
    rbox('spine', (.012, .29, .068), (-.105, 0, .035), mat('NB_BookBack', 0xc8203c, 0, .5), bk, .005)
    for k in range(3): box(f'tab{k}', (.012, .02, .004), (.106, .08 - k * .06, .045 - k * .012), M_plas([0xf03c78, 0x3c90f0, 0xf0c030][k]), bk)
    D = 3.0
    seq = [4, 7, 1, 2, 12]
    for idx, bi in enumerate(seq):
        b = btn[bi]; z = b.location[2]; t = .3 + idx * .5
        clip(b, 'press', 'location', [(0, b.location[:]), (t, b.location[:]), (t + .08, (b.location[0], b.location[1], z - .004)), (t + .2, b.location[:]), (D, b.location[:])])

# ================================================================ 12. cheer fans
def cheer_fan(rt):
    face = M_tex('NB_FanFace', _tex('hd_cheer_fan.jpg', (800, 800), _fan), .5, True)
    fans = []
    for k in range(2):
        f = node(f'fan{k}', rt, (-.2 + k * .4, 0, .02), (0, 0, (-1 if k == 0 else 1) * .15))
        stick(f'handle{k}', (0, 0, 0), (0, 0, .16), .009, M_plas(0xf6f6fa, .3), f, 12)
        pts = [(math.cos(2 * PI * i / 48) * .15, .3 + math.sin(2 * PI * i / 48) * .14) for i in range(48)]
        disc_uv(f'face{k}', pts, (0, 0, 0), face, f, .003)
        torus(f'rim{k}', .15, .004, (0, 0, .3), M_plas(0xf03c78, .3), f, 48, 8, (PI / 2, 0, 0)).scale = (1, .934, 1)
        for j in range(9):
            a = PI * (.15 + .7 * j / 8)
            stick(f'rib{k}{j}', (0, .002, .17), (math.cos(a) * .145, .002, .17 + math.sin(a) * .26), .0012, M_plas(0xf6f6fa), f, 4)
        fans.append(f)
    for k, f in enumerate(fans):
        r0 = f.rotation_euler[:]; sg = 1 if k == 0 else -1
        D = 1.2
        clip(f, 'wave', 'rotation_euler', [(0, r0), (D * .25, (r0[0], sg * .45, r0[2])), (D * .5, r0), (D * .75, (r0[0], -sg * .45, r0[2])), (D, r0)])

_NAMES = ('karaoke_box', 'coin_booth', 'disco_ball', 'maracas', 'lightstick', 'photocard_binder', 'acrylic_stand', 'slogan_towel', 'bubble_machine',
          'fog_machine', 'karaoke_remote', 'cheer_fan')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
