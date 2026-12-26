"""Sets: a secret underground bunker, and an escape-room cafe theme room.
ka_set_bunker: a hidden concrete bunker (9 x 7 m) under a mansion: a round steel blast door with a hand wheel, a wall
  of CCTV monitors, a map table, supply shelves with crates and water, a cot, a generator, a wall safe with gold
  bars, caged work lights and air ducts.  Clips: 'illuminate', 'door' (wheel spins, blast door swings open),
  'alarm' (red beacons rotate and flash), 'safe' (safe door opens).
ka_set_escape_room: KURO 방탈출 'the professor's study' theme room (5 x 4.5 m): bookshelves (one is a hidden door),
  a desk with a padlocked box, an old globe, a wall clock, a painting that swings to show a keypad, a countdown
  screen, a hint phone and a CCTV camera.  Clips: 'illuminate', 'secret' (bookshelf door swings open), 'painting'
  (painting swings, keypad glows), 'timer' (countdown screen blinks red).
All names fictional (KURO).  run: python3 a_set_bunker_escape.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def cctv_tex(seed):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(seed)
        g = r.randint(40, 80)
        for y in range(H_):
            c = g + int(30 * math.sin(y * .05 + seed)); d.line([(0, y), (W, y)], fill=(c, c + 6, c))
        for _ in range(6):
            x0, y0 = r.randint(0, W - 80), r.randint(40, H_ - 60)
            d.rectangle([x0, y0, x0 + r.randint(40, 160), y0 + r.randint(30, 120)], fill=(g + 40, g + 46, g + 40))
        for y in range(0, H_, 4): d.line([(0, y), (W, y)], fill=(0, 0, 0))
        f = ImageFont.truetype(FK, 20)
        d.text((8, 6), f'CAM {seed:02d}  2026-12-26 03:{10 + seed:02d}', font=f, fill=(255, 255, 255))
        d.ellipse([W - 26, 8, W - 12, 22], fill=(255, 40, 40))
    return fn

def bunker(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.0
    conc = mat('BK_Concrete', 0xffffff, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8)
    box('floor', (9, 7, .04), (0, 0, -.02), conc, rt); uv_box(rt.children[-1], 2.0)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), conc, rt); uv_box(rt.children[-1], 2.0)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [], z1=H, m=conc, t=.3)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=conc, t=.3)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=conc, t=.3)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(3.3, 5.7, 0, 2.3)], z1=H, m=conc, t=.3)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 2.0)
    steel = mat('BK_Steel', 0x6a7078, .8, .35, ntex='concrete_nrm.jpg', nstr=.2)
    # blast door: frame + hinged round door at the front opening (centre x=0)
    torus('bd_frame', 1.15, .12, (0, Y0 + .1, 1.15), steel, rt, 40, 10, rot=(PI / 2, 0, 0))
    for side, yy in (('in', Y0 + .16), ('out', Y0 - .2)):
        pl = lathe(f'bd_plate_{side}', [(1.05, 0), (1.75, 0), (1.75, .04), (1.05, .04)], (0, yy, 1.15), conc, rt, n=48, smooth=False)
        pl.rotation_euler = (PI / 2, 0, 0)
    tn = node('tunnel', rt)
    for nm_, sz, lc in (('fl', (2.8, 4.0, .05), (0, Y0 - 2.2, -.02)), ('cl', (2.8, 4.0, .05), (0, Y0 - 2.2, 2.5)), ('l', (.1, 4.0, 2.5), (-1.4, Y0 - 2.2, 1.25)),
                        ('r', (.1, 4.0, 2.5), (1.4, Y0 - 2.2, 1.25)), ('e', (2.8, .1, 2.5), (0, Y0 - 4.2, 1.25))):
        box(f'tn_{nm_}', sz, lc, conc, tn); uv_box(tn.children[-1], 2.0)
    cyl('tn_bulb', .06, .12, (0, Y0 - 2.5, 2.35), glow('BK_TBulb', 0xffd8a0, 6), tn, 12)
    hinge = node('blast_door', rt, (-1.1, Y0 + .18, 0))
    dr = node('bd_leaf', hinge, (1.1, 0, 1.15))
    cyl('bd_disc', 1.08, .22, (0, 0, 0), steel, dr, 40, rot=(PI / 2, 0, 0))
    for q in range(8): box(f'bd_bolt{q}', (.12, .3, .12), (.95 * math.cos(q * PI / 4), 0, .95 * math.sin(q * PI / 4)), M_satin(), dr)
    wheel = node('bd_wheel', dr, (0, .14, 0))
    torus('bd_wheel_rim', .35, .03, (0, 0, 0), mat('BK_Red', 0xb82020, .3, .4), wheel, 28, 8, rot=(PI / 2, 0, 0))
    for q in range(4): stick(f'bd_spoke{q}', (0, 0, 0), (.35 * math.cos(q * PI / 2), 0, .35 * math.sin(q * PI / 2)), .02, M_satin(), wheel, 6)
    cyl('bd_hub', .07, .1, (0, 0, 0), M_satin(), wheel, 12, rot=(PI / 2, 0, 0))
    sign('bk_door_lbl', ['출입 통제구역'], 1.0, .2, (2.5, Y0 + .16, 1.9), (240, 200, 30), (20, 20, 20), rt, rot=(0, 0, PI), res=(500, 100), emit=0)
    # CCTV wall on the left wall (faces +x)
    for i in range(3):
        for j in range(3):
            y, z = -1.4 + i * 1.0, 1.0 + j * .62
            box(f'cctv{i}{j}', (.1, .92, .56), (X0 + .2, y, z), M_blackgloss(), rt)
            plane_uv(f'cctv_scr{i}{j}', .86, .5, (X0 + .26, y, z), mat(f'BK_Cam{i}{j}', 0xffffff, 0, .4, emit_tex=_tex(f'bk_cam{i * 3 + j}.jpg', (480, 270), cctv_tex(i * 3 + j + 1)), emit_s=2, tex=f'bk_cam{i * 3 + j}.jpg'), rt, rot=(0, 0, PI / 2))
    box('console', (.7, 3.0, .8), (X0 + .6, -.4, .4), mat('BK_Console', 0x30343a, .4, .4), rt)
    for q in range(10): box(f'btn{q}', (.04, .06, .02), (X0 + .5 + (q % 2) * .2, -1.6 + q * .25, .81), glow('BK_Btn', (0x40ff60, 0xffc030)[q % 2], 3), rt)
    exec_chair('cctv_chair', rt, (X0 + 1.4, -.4, 0), -PI / 2, 0x1a1410, 1.1)
    # map table in the middle
    box('map_table', (2.0, 1.2, .05), (.6, .6, .85), mat('BK_Table', 0x4a4038, 0, .6), rt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'mt_leg{sx}{sy}', (.06, .06, .83), (.6 + sx * .9, .6 + sy * .5, .415), steel, rt)
    plane_uv('map_sheet', 1.6, .9, (.6, .6, .878), mat('BK_Map', 0xffffff, 0, .8, tex=_tex('bk_map.jpg', (800, 450), lambda im, d: (d.rectangle([0, 0, 800, 450], fill=(214, 200, 160)), [d.line([(random.Random(k).randint(0, 800), 0), (random.Random(k + 50).randint(0, 800), 450)], fill=(120, 140, 170), width=3) for k in range(8)], [d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=(200, 30, 30), width=3) for x, y in ((210, 160), (520, 300), (640, 120))], d.text((20, 410), 'KURO 지역도', font=ImageFont.truetype(FK, 28), fill=(60, 40, 20))))), rt, rot=(-PI / 2, 0, 0))
    cyl('mug', .045, .1, (1.3, .3, .93), mat('BK_Mug', 0x2a4a6a, 0, .4), rt, 12)
    # shelves with crates on the back wall
    for r_ in range(3):
        box(f'sh{r_}', (3.2, .5, .04), (2.0, Y1 - .45, .3 + r_ * .7), steel, rt)
        for q in range(5):
            if (q + r_) % 3 == 2:
                for b in range(3): cyl(f'water{r_}{q}{b}', .05, .3, (.7 + q * .65 + (b - 1) * .12, Y1 - .45, .47 + r_ * .7), mat('BK_Water', 0xb8d8f0, 0, .1, transm=.7), rt, 10)
            else:
                rbox(f'crate{r_}{q}', (.5, .4, .4), (.7 + q * .65, Y1 - .45, .52 + r_ * .7), mat(f'BK_Crate{q % 2}', (0x5a6a3a, 0x8a6a40)[q % 2], 0, .7), rt, .02)
    for sx in (-1, 1): box(f'sh_post{sx}', (.05, .05, 2.2), (2.0 + sx * 1.6, Y1 - .45, 1.1), steel, rt)
    # cot
    box('cot_frame', (1.9, .75, .05), (X1 - 1.0, -2.3, .45), steel, rt)
    rbox('cot_mat', (1.85, .7, .1), (X1 - 1.0, -2.3, .52), mat('BK_Cot', 0x4a5a3a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), rt, .03)
    rbox('cot_blanket', (1.0, .72, .05), (X1 - .7, -2.3, .6), mat('BK_Blanket', 0x6a5a48, 0, .95), rt, .02)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'cot_leg{sx}{sy}', (X1 - 1.0 + sx * .9, -2.3 + sy * .33, 0), (X1 - 1.0 + sx * .9, -2.3 + sy * .33, .45), .015, steel, rt, 4)
    # generator
    gen = node('generator', rt, (X1 - .7, .6, 0))
    rbox('gen_body', (.8, 1.3, .9), (0, 0, .45), mat('BK_Gen', 0xd8a020, .3, .4), gen, .04)
    for q in range(6): box(f'gen_fin{q}', (.82, .02, .5), (0, -.5 + q * .2, .5), M_blackmatte(), gen)
    stick('gen_exhaust', (0, .4, .9), (0, .4, 2.95), .06, steel, gen, 10)
    # wall safe on the right wall (faces -x)
    sf = node('safe', rt, (X1 - .32, 2.2, 1.2))
    box('sf_body', (.5, .7, .7), (0, 0, 0), mat('BK_Safe', 0x3a3e44, .6, .35), sf)
    for q in range(3):
        for b in range(2): box(f'gold{q}{b}', (.22, .09, .05), (0, -.15 + q * .15, -.2 + b * .06), mat('BK_Gold', 0xe8b030, 1, .2), sf, rot=(0, 0, PI / 2))
    sd = node('safe_door', sf, (-.26, -.35, 0))
    box('sfd_slab', (.05, .7, .7), (0, .35, 0), mat('BK_Safe', 0x3a3e44, .6, .35), sd)
    cyl('sfd_dial', .07, .03, (-.04, .35, .05), M_chrome(), sd, 20, rot=(0, PI / 2, 0))
    stick('sfd_handle', (-.05, .55, -.1), (-.05, .55, .1), .015, M_chrome(), sd, 6)
    # ducts
    for q, y in enumerate((-1.5, 1.5)): box(f'duct{q}', (8.4, .4, .3), (0, y, H - .25), mat('BK_Duct', 0x9aa0a8, .7, .4), rt)
    lights = node('lights', rt); cages = []
    for x in (-2.5, 0, 2.5):
        for y in (-1.0, 1.8):
            cyl(f'bulb{x}{y}', .06, .12, (x, y, H - .45), glow('BK_Bulb', 0xffd8a0, 18), lights, 12)
            for a in range(4): stick(f'cage{x}{y}{a}', (x + .09 * math.cos(a * PI / 2), y + .09 * math.sin(a * PI / 2), H - .55), (x + .09 * math.cos(a * PI / 2), y + .09 * math.sin(a * PI / 2), H - .35), .005, M_blackmatte(), rt, 4)
            stick(f'cord{x}{y}', (x, y, H - .35), (x, y, H), .008, M_blackmatte(), rt, 4)
    lights.scale = OFF
    alarm = node('alarm', rt); beacons = []
    for q, (x, y) in enumerate(((X0 + .3, 2.6), (X1 - .3, -1.2))):
        b = node(f'beacon{q}', rt, (x, y, H - .25))
        cyl(f'bc{q}_base', .1, .06, (0, 0, .05), M_blackmatte(), b, 12)
        rot = node(f'bc{q}_rot', b, (0, 0, -.06))
        cyl(f'bc{q}_dome', .08, .12, (0, 0, 0), mat('BK_Dome', 0xff2010, 0, .2, alpha=.6), rot, 14)
        box(f'bc{q}_beam', (.5, .02, .1), (.25, 0, 0), glow('BK_Beam', 0xff2010, 12), rot)
        beacons.append(rot)
    redglow = node('red_glow', rt)
    for q, x in enumerate((-2, 2)): box(f'red_panel{q}', (1.0, .3, .02), (x, 0, H - .03), glow('BK_RedPanel', 0xff1a10, 8), redglow)
    redglow.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (.5, OFF), (.6, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(wheel, 'door', 'rotation_euler', [(0, (0, 0, 0)), (1.4, (0, 4 * PI, 0)), (D_, (0, 4 * PI, 0))])
    clip(hinge, 'door', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (3.5, (0, 0, 1.7)), (D_, (0, 0, 1.7))])
    for b in beacons: clip(b, 'alarm', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 8 * PI))], linear=True)
    clip(redglow, 'alarm', 'scale', [(0, OFF)] + [(t, (1, 1, 1) if int(t * 3) % 2 == 0 else OFF) for t in [i / 6 for i in range(1, 24)]] + [(D_, OFF2)])
    clip(sd, 'safe', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.2, (0, 0, 1.9)), (D_, (0, 0, 1.9))])
    return rt

def study_wall_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(150, 104, 72))
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H_)], fill=(120, 80, 56), width=3)
        for y in range(16, H_, 64): d.ellipse([x + 26, y, x + 38, y + 12], fill=(140, 100, 60))

def books_tex(im, d):
    W, H_ = im.size; r = random.Random(11)
    d.rectangle([0, 0, W, H_], fill=(30, 20, 14))
    for row in range(4):
        y0, y1 = row * H_ // 4 + 6, (row + 1) * H_ // 4 - 4; x = 4
        while x < W - 10:
            w = r.randint(10, 26); h = r.randint(int((y1 - y0) * .7), y1 - y0)
            c = r.choice([(120, 30, 30), (30, 60, 40), (40, 40, 90), (110, 80, 40), (70, 30, 60), (150, 130, 90)])
            d.rectangle([x, y1 - h, x + w, y1], fill=c); d.line([(x + 2, y1 - h + 10), (x + w - 2, y1 - h + 10)], fill=(200, 170, 90), width=2)
            x += w + 1

def timer_tex(txt, col):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(6, 6, 8))
        d.text((W / 2, H_ / 2), txt, font=ImageFont.truetype(FK, int(H_ * .7)), fill=col, anchor='mm')
    return fn

def escape_room(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2.25, 2.25, 2.7
    box('floor', (5, 4.5, .04), (0, 0, -.02), mat('ES_Floor', 0xffffff, 0, .5, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=.4), rt); uv_box(rt.children[-1], 1.5)
    box('ceiling', (5, 4.5, .04), (0, 0, H + .02), mat('ES_Ceil', 0x3a2a20, 0, .8), rt)
    wm = mat('ES_Wall', 0xffffff, 0, .7, tex=_tex('es_wall.jpg', (512, 512), study_wall_tex))
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(2.9, 4.0, 0, 2.2)], z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.4, 1.3, 0, 2.1)], z1=H, m=wm, t=.12)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.2)
    box('hidden_room_glow', (1.1, .05, 2.2), (1.0, Y1 + .4, 1.1), glow('ES_Hidden', 0x40ff90, .8), rt)
    wood = mat('ES_Wood', 0x4a2a1a, 0, .5, tex='wood_walnut_col.jpg')
    btex = mat('ES_Books', 0xffffff, 0, .7, tex=_tex('es_books.jpg', (512, 512), books_tex))
    def shelf(nm, parent, loc, rz=0):
        g = node(nm, parent, loc, (0, 0, rz))
        box(f'{nm}_back', (1.1, .05, 2.2), (0, .15, 1.1), wood, g)
        for sx in (-1, 1): box(f'{nm}_side{sx}', (.05, .35, 2.2), (sx * .53, 0, 1.1), wood, g)
        for r_ in range(5): box(f'{nm}_board{r_}', (1.05, .33, .03), (0, 0, .05 + r_ * .53), wood, g)
        plane_uv(f'{nm}_books', 1.0, 2.0, (0, .1, 1.1), btex, g)
        return g
    shelf('shelf_l', rt, (-1.2, Y1 - .25, 0))
    hinge = node('secret_hinge', rt, (.45, Y1 - .25, 0))
    shelf('shelf_secret', hinge, (.55, 0, 0))
    # desk with padlocked box, globe, lamp
    box('desk_top', (1.6, .8, .05), (-1.0, -.2, .76), wood, rt)
    for sx in (-1, 1): box(f'desk_ped{sx}', (.4, .7, .74), (-1.0 + sx * .55, -.2, .37), wood, rt)
    lb = node('lockbox', rt, (-1.2, -.25, .79))
    rbox('lb_body', (.35, .22, .16), (0, 0, .08), mat('ES_Box', 0x6a3a20, 0, .4), lb, .01)
    torus('lb_shackle', .025, .006, (0, -.12, .13), M_chrome(), lb, 14, 6, rot=(PI / 2, 0, 0), arc=PI)
    rbox('lb_lock', (.05, .02, .045), (0, -.12, .1), mat('ES_Brass', 0xc8a040, 1, .25), lb, .005)
    gl = node('globe', rt, (-.5, -.1, .79))
    cyl('gl_base', .08, .03, (0, 0, .015), wood, gl, 16)
    stick('gl_post', (0, 0, .03), (0, 0, .12), .01, mat('ES_Brass', 0xc8a040, 1, .25), gl, 6)
    sphere('gl_ball', .13, (0, 0, .27), mat('ES_Globe', 0x5a8aa0, 0, .5, tex='bk_map.jpg'), gl, 24, 12)
    torus('gl_ring', .15, .006, (0, 0, .27), mat('ES_Brass', 0xc8a040, 1, .25), gl, 24, 6, rot=(PI / 2, 0, .4))
    stick('lamp_stem', (-1.65, 0, .79), (-1.65, 0, 1.15), .01, mat('ES_Brass', 0xc8a040, 1, .25), rt, 6)
    cyl('lamp_shade', .12, .14, (-1.65, 0, 1.18), mat('ES_Shade', 0x2a6a3a, 0, .4, emit=0x60a060, emit_s=.6), rt, 16, r2=.08)
    exec_chair('desk_chair', rt, (-1.0, .45, 0), PI, 0x5a3a20, 1.1)
    # painting with keypad behind on the right wall (faces -x)
    kp = node('keypad', rt, (X1 - .07, .2, 1.5))
    box('kp_body', (.03, .18, .25), (0, 0, 0), M_blackmatte(), kp)
    kpl = node('kp_lit', kp); box('kp_glow', (.01, .15, .2), (-.02, 0, 0), glow('ES_Keypad', 0x40c0ff, 3), kpl)
    kpl.scale = OFF
    ph = node('painting', rt, (X1 - .1, -.25, 1.85))
    box('pt_frame', (.05, .9, .7), (0, .45, -.35), mat('ES_Gilt', 0xb08a30, 1, .3), ph)
    plane_uv('pt_canvas', .8, .6, (-.03, .45, -.35), mat('ES_Paint', 0xffffff, 0, .8, tex=_tex('es_paint.jpg', (400, 300), lambda im, d: ([d.line([(0, y), (400, y)], fill=(int(60 + y * .4), int(80 + y * .2), 60)) for y in range(300)], d.ellipse([240, 40, 320, 120], fill=(230, 200, 120)), d.polygon([(0, 300), (140, 150), (260, 300)], fill=(50, 60, 40)), d.text((14, 268), 'KURO 1931', font=ImageFont.truetype(FK, 20), fill=(220, 210, 180))))), ph, rot=(0, 0, -PI / 2))
    # wall clock, countdown screen, hint phone, CCTV
    cyl('clock', .2, .04, (X0 + .08, .5, 2.0), mat('ES_ClockFace', 0xf0e8d0, 0, .5), rt, 32, rot=(0, PI / 2, 0))
    for q in range(12): box(f'clock_tick{q}', (.01, .015, .03), (X0 + .105, .5 + .17 * math.cos(q * PI / 6), 2.0 + .17 * math.sin(q * PI / 6)), M_blackmatte(), rt)
    stick('clock_hand1', (X0 + .11, .5, 2.0), (X0 + .11, .55, 2.12), .005, M_blackmatte(), rt, 4)
    stick('clock_hand2', (X0 + .11, .5, 2.0), (X0 + .11, .38, 2.02), .005, M_blackmatte(), rt, 4)
    tm = node('timer', rt, (-.4, Y0 + .08, 2.2))
    box('tm_body', (1.0, .05, .32), (0, 0, 0), M_blackgloss(), tm)
    t1 = node('tm_white', tm); t2 = node('tm_red', tm)
    plane_uv('tm_scr1', .95, .28, (0, .03, 0), mat('ES_Timer1', 0xffffff, 0, .3, emit_tex=_tex('es_timer1.jpg', (500, 150), timer_tex('42:17', (240, 240, 240))), emit_s=3, tex='es_timer1.jpg'), t1, rot=(0, 0, PI))
    plane_uv('tm_scr2', .95, .28, (0, .031, 0), mat('ES_Timer2', 0xffffff, 0, .3, emit_tex=_tex('es_timer2.jpg', (500, 150), timer_tex('00:59', (255, 40, 40))), emit_s=4, tex='es_timer2.jpg'), t2, rot=(0, 0, PI))
    t2.scale = OFF
    sign('es_title', ['KURO 방탈출  ·  교수의 서재'], 1.6, .2, (-.4, Y0 + .08, 2.5), (40, 26, 18), (230, 200, 130), rt, rot=(0, 0, PI), res=(900, 110), emit=1)
    rbox('hint_phone', (.12, .08, .2), (X0 + .12, -1.3, 1.3), mat('ES_Phone', 0x1a1a1a, .2, .3), rt, .02)
    sign('es_hint', ['힌트'], .25, .1, (X0 + .07, -1.3, 1.55), (230, 200, 130), (40, 26, 18), rt, rot=(0, 0, PI / 2), res=(200, 80), emit=0)
    rbox('cctv_cam', (.15, .08, .08), (X1 - .2, Y0 + .2, H - .15), mat('ES_Cam', 0xf0f0f0, 0, .3), rt, .02)
    rbox('rug', (2.2, 1.6, .01), (0, .1, .005), mat('ES_Rug', 0x6a1a1a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), rt, .005)
    lights = node('lights', rt)
    cyl('chandelier', .3, .12, (0, 0, H - .35), glow('ES_Chand', 0xffd090, 22), lights, 16)
    for q, (x, y, rz) in enumerate(((X0 + .1, -.6, 0), (X1 - .1, 1.2, 0), (-1.2, Y0 + .1, 0))):
        sphere(f'sconce{q}', .08, (x, y, 2.0), glow('ES_Sconce', 0xffc070, 16), lights, 12, 8)
    stick('chand_chain', (0, 0, H - .3), (0, 0, H), .008, mat('ES_Brass', 0xc8a040, 1, .25), rt, 4)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(hinge, 'secret', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.6, (0, 0, .05)), (3.0, (0, 0, -1.4)), (D_, (0, 0, -1.4))])
    clip(ph, 'painting', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.8, (0, 0, 1.5)), (D_, (0, 0, 1.5))])
    clip(kpl, 'painting', 'scale', [(0, OFF), (1.8, OFF), (1.85, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(t1, 'timer', 'scale', [(0, (1, 1, 1)), (1.0, (1, 1, 1)), (1.05, OFF), (D_, OFF2)])
    clip(t2, 'timer', 'scale', [(0, OFF)] + [(1.05 + i * .25, (1, 1, 1) if i % 2 == 0 else OFF) for i in range(11)] + [(D_, OFF2)])
    return rt

for f in (bunker, escape_room): f.keep_origin = True
ASSETS = {'ka_set_bunker': bunker, 'ka_set_escape_room': escape_room}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
