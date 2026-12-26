"""Walk-in sets: Buddhist temple main hall and a fortune teller's shrine room.
ka_set_temple_hall: mountain temple main hall (about 12 x 9 m): red pillars and painted dancheong beams, a coffered
  ceiling, a raised altar with a gilded seated Buddha figure (simplified, original), offering table with fruit, candles
  and an incense burner, rows of lotus lanterns hung from the ceiling, prayer cushions on wooden floor, a wooden
  moktak and a bell, lattice doors open to the courtyard and mountains.  Clips: 'illuminate' (soft lights),
  'doors' (front doors open), 'smoke' (incense smoke rises).
ka_set_shaman: fortune teller's shrine room (점집, about 5 x 4 m): an altar wall with painted deity scrolls (abstract,
  original), stepped altar with fruit, rice cakes, candles, brass bells, fans and five-colour flags, a low reading table
  with a cloth, rice grains and coins, floor cushions, paper talismans on the walls, a red light and a curtain door.
  Clips: 'illuminate', 'flicker' (candles flicker), 'flags' (flags wave).
All names fictional (KURO).  run: python3 a_set_temple_shaman.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow
from a_hero2 import sculpt, E, B, C

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def dancheong_tex(im, d):
    W, H_ = im.size
    d.rectangle([0, 0, W, H_], fill=(46, 120, 96))
    for x in range(0, W, 160):
        d.rectangle([x, 0, x + 70, H_], fill=(30, 60, 120)); d.ellipse([x + 80, H_ * .15, x + 150, H_ * .85], fill=(200, 50, 40))
        d.ellipse([x + 92, H_ * .28, x + 138, H_ * .72], fill=(240, 200, 60)); d.ellipse([x + 104, H_ * .4, x + 126, H_ * .6], fill=(240, 240, 230))
        d.line([(x + 70, 0), (x + 70, H_)], fill=(240, 240, 230), width=4)
    d.rectangle([0, 0, W, 10], fill=(240, 240, 230)); d.rectangle([0, H_ - 10, W, H_], fill=(240, 240, 230))

def candle(name, parent, loc, flames):
    cyl(f'{name}_wax', .025, .2, loc, mat('TS_Wax', 0xf4efe0, 0, .5), parent, 12)
    f = sphere(f'{name}_flame', .012, (loc[0], loc[1], loc[2] + .22), glow('TS_Flame', 0xffb040, 40), parent, 8, 6, scale=(1, 1, 2.2))
    flames.append(f)

def buddha(name, parent, loc, s=1.0):
    g = node(name, parent, loc)
    gold = mat('TS_Gilt', 0xd8a840, .9, .3)
    sculpt(f'{name}_body', [E((0, -.05 * s, .55 * s), .38 * s, (1.55, 1.0, .55)),          # crossed legs
                            E((0, 0, .95 * s), .27 * s, (1.3, .75, 1.3)),          # torso
                            C((0, 0, 1.2 * s), .11 * s, .58 * s),  # shoulders
                            C((0, 0, 1.32 * s), .07 * s, .12 * s, (0, PI / 2, 0)),                 # neck
                            E((0, 0, 1.5 * s), .14 * s, (.9, .95, 1.15)),          # head
                            B((0, 0, 1.66 * s), .065 * s),                         # ushnisha
                            C((-.36 * s, -.04 * s, .98 * s), .07 * s, .42 * s, (0, PI / 2 + .15, 0)), C((.36 * s, -.04 * s, .98 * s), .07 * s, .42 * s, (0, PI / 2 - .15, 0)),
                            E((0, -.24 * s, .68 * s), .13 * s, (1.4, .8, .45))],   # hands in lap
           g, gold, res=.012 * s)
    lathe(f'{name}_lotus', [(0, 0), (.5 * s, 0), (.6 * s, .1 * s), (.55 * s, .22 * s), (.4 * s, .26 * s), (0, .26 * s)], (0, 0, .1 * s), gold, g, 32)
    torus(f'{name}_halo', .55 * s, .03 * s, (0, .25 * s, 1.35 * s), gold, g, 40, 8, rot=(PI / 2, 0, 0))
    return g

def temple_hall(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 5.0
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .1), (0, 0, .05), mat('TS_Floor', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.3), rt), 1.0)
    uv_box(box('courtyard', (30, 14, .04), (0, Y0 - 7, -.02), mat('TS_Yard', 0xd8cfbc, 0, .9), rt), 3.0)
    wm = mat('TS_Wall', 0xece2cc, 0, .8)
    red = mat('TS_Red', 0xa82a1a, 0, .45)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.2)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.2)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.2)
    for x in (-6, -3.6, -1.2, 1.2, 3.6, 6):
        for y in (Y0, Y1, -1.5, 1.5) if abs(x) < 6 and abs(x) > 1.3 else (Y0, Y1):
            cyl(f'pillar{x}{y}', .2, H, (x, y, .1), red, rt, 20)
    dt = _tex('ts_dancheong.jpg', (1600, 160), dancheong_tex)
    dm = mat('TS_Dancheong', 0xffffff, 0, .6, tex=dt)
    for y in (Y0, Y1, -1.5, 1.5): plane_uv(f'beam_y{y}', 12, .5, (0, y - .21, H - .4), dm, rt); plane_uv(f'beam_yb{y}', 12, .5, (0, y + .21, H - .4), dm, rt, rot=(0, 0, PI))
    for y in (Y0, Y1, -1.5, 1.5): box(f'beam_core{y}', (12, .4, .5), (0, y, H - .4), mat('TS_Green', 0x2e7860, 0, .6), rt)
    # coffered ceiling
    box('ceiling', (X1 - X0, Y1 - Y0, .05), (0, 0, H + .1), mat('TS_Ceil', 0x2e7860, 0, .6), rt)
    for i in range(12):
        for j in range(9):
            box(f'coffer{i}{j}', (.8, .8, .02), (-5.5 + i * 1.0, -4 + j * 1.0, H + .07), mat('TS_Coffer', 0xffffff, 0, .6, tex=dt), rt)
    # altar + buddha
    al = node('altar', rt, (0, Y1 - 1.4, .1))
    box('altar_base', (4.2, 1.6, 1.0), (0, 0, .5), red, al)
    box('altar_top', (4.4, 1.7, .08), (0, 0, 1.04), mat('TS_Gold', 0xc89a3a, .8, .35), al)
    buddha('buddha', al, (0, .1, 1.08), 1.15)
    ot = node('offering', rt, (0, Y1 - 2.7, .1))
    rbox('ot_table', (2.2, .7, .06), (0, 0, .8), mat('TS_Lacquer', 0x5a1a10, 0, .2, coat=1), ot, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'ot_leg{sx}{sy}', (.06, .06, .78), (sx * 1.0, sy * .3, .39), mat('TS_Lacquer', 0x5a1a10, 0, .2, coat=1), ot)
    flames = []
    for s in (-1, 1): lathe(f'candle_stand{s}', [(0, 0), (.07, 0), (.03, .05), (.025, .18), (.06, .2), (0, .2)], (s * .8, 0, .83), mat('TS_Brass', 0xc8a050, .9, .25), ot, 16); candle(f'candle{s}', ot, (s * .8, 0, 1.03), flames)
    lathe('incense_burner', [(0, 0), (.1, 0), (.14, .08), (.13, .14), (0, .14)], (0, 0, .83), mat('TS_Brass', 0xc8a050, .9, .25), ot, 20)
    for q in range(3): stick(f'incense{q}', (-.03 + q * .03, 0, .95), (-.03 + q * .03, 0, 1.2), .002, mat('TS_Incense', 0x8a3a2a, 0, .6), ot, 4)
    smoke = node('smoke', ot, (0, 0, 1.2))
    for q in range(5): plane_uv(f'smoke{q}', .1, .4, ((q - 2) * .02, 0, .2 + q * .05), mat('TS_Smoke', 0xdddddd, 0, .9, alpha=.12, double=True), smoke, rot=(0, 0, q * .7))
    for q, (x, c) in enumerate(((-.5, 0xd8342c), (-.25, 0xf0a020), (.25, 0xc8d84a), (.5, 0xd8342c))):
        lathe(f'fruit_plate{q}', [(0, 0), (.1, 0), (.12, .03), (0, .02)], (x, .15, .83), mat('TS_Brass', 0xc8a050, .9, .25), ot, 16)
        for k in range(5): sphere(f'fruit{q}{k}', .04, (x + math.cos(k) * .04, .15 + math.sin(k) * .04, .9 + (k % 2) * .05), mat(f'TS_Fruit{q}', c, 0, .3, coat=.5), ot, 10, 8)
    # lotus lanterns
    lan = node('lanterns', rt)
    lcols = [0xf05a8a, 0xf4d23a, 0x6ac8f0, 0xf07a2a, 0x8ad860]
    lglow = []
    for i in range(10):
        for j in range(5):
            x, y = -4.8 + i * 1.07, -3.6 + j * 1.1
            if abs(x) < 2.2 and y > 1.5: continue
            stick(f'lan_cord{i}{j}', (x, y, H), (x, y, 3.4), .003, mat('TS_Cord', 0xd8d0c0, 0, .6), lan, 4)
            g = sphere(f'lantern{i}{j}', .16, (x, y, 3.25), glow(f'TS_Lantern{(i + j) % 5}', lcols[(i + j) % 5], 2.5), lan, 14, 10, scale=(1, 1, .8))
            lglow.append(g)
            for p in range(8): sphere(f'lan_petal{i}{j}{p}', .07, (x + math.cos(p * .785) * .14, y + math.sin(p * .785) * .14, 3.33), glow(f'TS_Lantern{(i + j) % 5}', lcols[(i + j) % 5], 2.5), lan, 6, 4, scale=(1, .6, 1.4))
    # prayer cushions
    for i in range(5):
        for j in range(4): rbox(f'cushion{i}{j}', (.6, .6, .07), (-2.4 + i * 1.2, -2.8 + j * 1.0, .135), mat('TS_Cushion', 0xa83a2a if (i + j) % 2 else 0x6a4a2a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8), rt, .03)
    mk = node('moktak', rt, (2.6, Y1 - 2.4, .1))
    rbox('mk_cushion', (.4, .4, .06), (0, 0, .03), mat('TS_Cushion', 0xa83a2a, 0, .8), mk, .02)
    sphere('moktak_body', .13, (0, 0, .16), mat('TS_Moktak', 0x9a5a2a, 0, .4, coat=.8), mk, 16, 12, scale=(1.1, .9, .85))
    stick('moktak_stick', (.15, 0, .07), (.35, .05, .1), .012, mat('TS_Moktak', 0x9a5a2a, 0, .4), mk, 8)
    bl = node('bell', rt, (-2.8, Y1 - 2.2, .1))
    lathe('bell_body', [(0, .7), (.18, .7), (.22, .3), (.26, .05), (.24, 0), (0, .02)], (0, 0, 0), mat('TS_Bronze', 0x6a4a2a, .9, .35), bl, 28)
    stick('bell_frame_l', (-.35, 0, 0), (-.35, 0, 1.0), .03, M_walnut(), bl, 8); stick('bell_frame_r', (.35, 0, 0), (.35, 0, 1.0), .03, M_walnut(), bl, 8); stick('bell_frame_t', (-.35, 0, 1.0), (.35, 0, 1.0), .03, M_walnut(), bl, 8)
    # front lattice doors
    doors = []
    fr = mat('TS_DoorWood', 0x8a3a20, 0, .5)
    for k in range(4):
        x = -4.8 + k * 3.2 if k < 2 else -4.8 + k * 3.2
        for side in (0, 1):
            hx = x - .6 + side * 1.2
            d = node(f'door{k}{side}', rt, (hx, Y0 + .05, .1))
            w = .6; dl = node(f'door{k}{side}_leaf', d, (0, 0, 0))
            off = .3 if side == 0 else -.3
            box(f'd{k}{side}_frame', (w, .06, 2.6), (off, 0, 1.3), fr, dl)
            box(f'd{k}{side}_paper', (w - .1, .065, 2.2), (off, 0, 1.4), mat('TS_Hanji', 0xf6efe0, 0, .9, transm=.4), dl)
            for q in range(1, 8): box(f'd{k}{side}_lat{q}', (w - .1, .07, .02), (off, 0, .3 + q * .28), fr, dl)
            doors.append((dl, 1 if side == 0 else -1))
    wall('w_front_top', (X0, Y0), (X1, Y0), rt, z0=2.8, z1=H, m=wm, t=.2)
    # giwa roof (hipped, with eaves)
    rf = node('roof', rt, (0, 0, H + .15))
    tile = mat('TS_Giwa', 0x3a3c42, .1, .6)
    OH = 1.6; RX, RY = (X1 - X0) / 2 + OH, (Y1 - Y0) / 2 + OH; RH = 2.6
    verts = [(-RX, -RY, 0), (RX, -RY, 0), (RX, RY, 0), (-RX, RY, 0), (-RX * .55, 0, RH), (RX * .55, 0, RH)]
    faces = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]
    me = bpy.data.meshes.new('roof_mesh'); me.from_pydata(verts, [], faces); me.update()
    ro = bpy.data.objects.new('roof_tiles', me); bpy.context.collection.objects.link(ro); ro.parent = rf; ro.data.materials.append(tile)
    for k in range(60):
        x = -RX + .1 + k * (2 * RX - .2) / 59
        for sy in (-1, 1):
            t0 = abs(x) / RX
            stick(f'giwa_row{k}{sy}', (x, sy * RY, .02), (x * (1 - .45 * 1), sy * .05, RH - .02) if abs(x) <= RX * .55 else (x * .98, sy * .05 + sy * RY * (abs(x) - RX * .55) / (RX * .45), .02 + RH * (1 - (abs(x) - RX * .55) / (RX * .45))), .045, tile, rf, 6)
    stick('ridge', (-RX * .55, 0, RH + .08), (RX * .55, 0, RH + .08), .12, tile, rf, 10)
    for s_ in (-1, 1): sphere(f'ridge_end{s_}', .2, (s_ * RX * .55, 0, RH + .2), tile, rf, 10, 8, scale=(1, .6, 1.4))
    box('eave_board', (2 * RX, .12, .25), (0, -RY, -.1), mat('TS_Green', 0x2e7860, 0, .6), rf)
    box('eave_board_b', (2 * RX, .12, .25), (0, RY, -.1), mat('TS_Green', 0x2e7860, 0, .6), rf)
    sign('hall_board', ['大雄殿'], 1.8, .6, (0, Y0 - .3, H - .55), (40, 40, 44), (240, 200, 80), rt, res=(600, 200), emit=0)
    for q in range(3): sphere(f'mountain{q}', 30 + q * 10, (-40 + q * 40, Y0 - 90, -14), mat('TS_Mountain', 0x4a6a4a, 0, .9), rt, 20, 12, scale=(1.6, 1, .7))
    for q, (x, y, h) in enumerate(((-8, Y0 - 5, 6), (8, Y0 - 6, 7), (-12, Y0 - 9, 8), (13, Y0 - 10, 6.5))):
        stick(f'pine{q}_trunk', (x, y, 0), (x, y, h * .45), .18, mat('TS_Bark', 0x5a4030, 0, .9), rt, 10)
        for k in range(4):
            lathe(f'pine{q}_tier{k}', [(0, 0), (h * (.32 - k * .06), 0), (0, h * .32)], (x, y, h * (.3 + k * .16)), mat('TS_Pine', 0x2e5a34, 0, .85), rt, 14)
    lights = node('lights', rt)
    for q in range(4): box(f'soft{q}', (2.0, .5, .03), (-4.5 + q * 3, 0, H - .5), glow('TS_Soft', 0xffe8c8, 2), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, f in enumerate(flames): clip(f, 'smoke', 'scale', [(0, (1, 1, 1)), (1, (1.2, 1.2, .8)), (2, (1, 1, 1.1)), (3, (.9, .9, 1)), (4, (1, 1, 1))])
    clip(smoke, 'smoke', 'scale', [(0, (1, 1, .3)), (2, (1.3, 1.3, 1.2)), (4, (1, 1, .3))])
    for dl, s in doors: clip(dl, 'doors', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.8, (0, 0, s * 1.5)), (4.0, (0, 0, s * 1.5))])
    return rt

def scroll_tex(k):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(40 + k)
        bg = [(236, 224, 196), (220, 200, 160), (240, 228, 200)][k % 3]
        d.rectangle([0, 0, W, H_], fill=bg)
        d.rectangle([10, 10, W - 10, H_ - 10], outline=(150, 40, 30), width=8)
        cx = W / 2
        d.ellipse([cx - 70, 80, cx + 70, 230], fill=(230, 200, 170))                         # face
        d.ellipse([cx - 90, 60, cx + 90, 150], fill=[(40, 40, 40), (150, 40, 30), (40, 70, 140)][k % 3])   # headgear
        d.polygon([(cx - 120, 240), (cx + 120, 240), (cx + 170, H_ - 60), (cx - 170, H_ - 60)], fill=[(180, 40, 40), (40, 90, 160), (220, 160, 40)][k % 3])
        d.ellipse([cx - 60, 0 + 20, cx - 40, 40], fill=(240, 200, 60)); d.ellipse([cx + 40, 20, cx + 60, 40], fill=(240, 200, 60))
    return fn

def shaman(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2, 2, 2.5
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('SH_Floor', 0xc8a060, 0, .5, coat=.5), rt), 1.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('SH_Ceil', 0xe8dcc8, 0, .9), rt)
    wm = mat('SH_Wall', 0xe8dcc0, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(1.8, 2.7, 0, 2.0)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    # scrolls
    for k in range(5):
        tx = _tex(f'sh_scroll{k}.jpg', (400, 700), scroll_tex(k))
        plane_uv(f'scroll{k}', .6, 1.05, (-1.6 + k * .8, Y1 - .07, 1.6), mat(f'SH_Scroll{k}', 0xffffff, 0, .8, tex=tx), rt)
        stick(f'scroll_rod{k}', (-1.9 + k * .8, Y1 - .08, 2.14), (-1.3 + k * .8, Y1 - .08, 2.14), .012, M_walnut(), rt, 8)
    # stepped altar
    al = node('altar', rt, (0, Y1 - .5, 0))
    cloth = mat('SH_RedCloth', 0xb81a1a, 0, .7)
    for q, (w, d_, z) in enumerate(((4.2, .8, .4), (3.6, .55, .75), (3.0, .35, 1.0))):
        box(f'step{q}', (w, d_, z), (0, .2 - q * .0 + (q * .12), z / 2), cloth, al)
    flames = []
    for q in range(6): lathe(f'cstand{q}', [(0, 0), (.05, 0), (.02, .04), (.02, .14), (.04, .15), (0, .15)], (-1.3 + q * .52, .3, 1.0), mat('SH_Brass', 0xc8a050, .9, .25), al, 12); candle(f'candle{q}', al, (-1.3 + q * .52, .3, 1.15), flames)
    for q in range(5):
        lathe(f'fplate{q}', [(0, 0), (.12, 0), (.14, .03), (0, .02)], (-1.4 + q * .7, -.05, .75), mat('SH_Brass', 0xc8a050, .9, .25), al, 16)
        for k in range(6): sphere(f'apple{q}{k}', .045, (-1.4 + q * .7 + math.cos(k) * .06, -.05 + math.sin(k) * .06, .82 + (k % 2) * .06), mat(f'SH_Fruit{q % 3}', (0xd8342c, 0xf0a020, 0xc8d84a)[q % 3], 0, .3, coat=.5), al, 10, 8)
    for q in range(3): box(f'tteok{q}', (.3, .3, .12), (-1.2 + q * 1.2, -.3, .46), mat('SH_Tteok', 0xf4ecd8 if q % 2 else 0xe8b0b8, 0, .7), al)
    for s in (-1, 1):
        bl = node(f'bells{s}', al, (s * 1.85, .2, 1.0))
        stick(f'bell_handle{s}', (0, 0, 0), (0, 0, .2), .01, mat('SH_Brass', 0xc8a050, .9, .25), bl, 8)
        for k in range(7): sphere(f'bell{s}{k}', .025, (math.cos(k) * .05, math.sin(k) * .05, .22 + (k % 3) * .03), mat('SH_Brass', 0xc8a050, .9, .25), bl, 8, 6)
    fan = node('fan', al, (1.4, -.3, .76))
    for q in range(9): plane_uv(f'fan_rib{q}', .05, .35, (math.sin((q - 4) * .15) * .18, 0, .18 * math.cos((q - 4) * .15)), mat(f'SH_Fan{q % 3}', (0xd82a2a, 0xf0c020, 0x2a6ac8)[q % 3], 0, .6, double=True), fan, rot=(PI / 2, (q - 4) * .15, 0))
    # five-colour flags on a stand
    fl = node('flags', rt, (X0 + .5, Y1 - .6, 0))
    fcols = (0xf4f4f4, 0x2a5ac8, 0xd82a2a, 0xf0c020, 0x2a8a3a)
    flag_objs = []
    for q in range(5):
        stick(f'flagpole{q}', (q * .08, 0, 0), (q * .08, 0, 1.4), .008, M_walnut(), fl, 6)
        f = node(f'flag{q}', fl, (q * .08, 0, 1.4))
        plane_uv(f'flag{q}_cloth', .35, .25, (.18, 0, -.15), mat(f'SH_Flag{q}', fcols[q], 0, .8, double=True), f, rot=(0, 0, PI / 2))
        flag_objs.append(f)
    # reading table
    rt_ = node('reading_table', rt, (.2, -.6, 0))
    rbox('rt_top', (1.1, .7, .04), (0, 0, .38), mat('SH_TableWood', 0x5a2a10, 0, .3, coat=.8), rt_, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'rt_leg{sx}{sy}', (.05, .05, .36), (sx * .5, sy * .3, .18), mat('SH_TableWood', 0x5a2a10, 0, .3), rt_)
    box('rt_cloth', (.6, .5, .005), (0, 0, .403), mat('SH_TableCloth', 0xf0d040, 0, .8), rt_)
    mb = MB(); r_ = random.Random(3)
    for q in range(120): mb.box((.006, .004, .003), (r_.uniform(-.2, .2), r_.uniform(-.15, .15), .41), 0, rz=r_.uniform(0, PI))
    mb.done('rice_grains', [mat('SH_Rice', 0xf8f6ee, 0, .6)], rt_)
    for q in range(5): cyl(f'coin{q}', .013, .002, (-.15 + q * .07, .18, .407), mat('SH_Coin', 0xc8a050, .9, .3), rt_, 16)
    for s, yy in ((1, .55), (-1, -.55)): rbox(f'cushion{s}', (.55, .55, .07), (0, yy, .035), mat('SH_Cushion', 0x8a2a4a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8), rt_, .03)
    for q in range(6):
        x = (-2.0, -1.4, 1.4, 2.0, -2.43, 2.43)[q]; y = (Y0 + .07, Y0 + .07, Y0 + .07, Y0 + .07, -.5, .5)[q]
        rot = (0, 0, PI) if q < 4 else ((0, 0, PI / 2) if q == 4 else (0, 0, -PI / 2))
        plane_uv(f'talisman{q}', .12, .3, (x, y, 1.8), mat('SH_Talisman', 0xffffff, 0, .7, tex=_tex('sh_talisman.jpg', (120, 300), lambda im, d: (d.rectangle([0, 0, 120, 300], fill=(240, 210, 60)), d.text((60, 70), '符', font=ImageFont.truetype(FK, 70), fill=(190, 20, 20), anchor='mm'), [d.line([(20, 120 + i * 30), (100, 140 + i * 30)], fill=(190, 20, 20), width=5) for i in range(5)]))), rt, rot=rot)
    for q in range(8): plane_uv(f'curtain{q}', .12, 1.9, (1.9 + q * .1, Y0 + .02, 1.0), mat(f'SH_Curtain{q % 5}', fcols[q % 5], 0, .8, double=True), rt, rot=(0, 0, PI))
    red_light = cyl('red_light', .1, .03, (0, 0, H - .03), glow('SH_RedLight', 0xff3a2a, 6), rt, 20)
    lights = node('lights', rt)
    cyl('ceil_lamp', .25, .05, (0, -.6, H - .05), glow('SH_Lamp', 0xffd8a0, 3), lights, 24)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, f in enumerate(flames):
        ph = k * .37
        clip(f, 'flicker', 'scale', [(t, (1 + .15 * math.sin(t * 9 + ph), 1 + .15 * math.sin(t * 9 + ph), 1 + .3 * math.sin(t * 13 + ph))) for t in [i * .25 for i in range(17)]])
    for k, f in enumerate(flag_objs):
        clip(f, 'flags', 'rotation_euler', [(t, (0, 0, .4 * math.sin(t * 2.5 + k))) for t in [i * .5 for i in range(9)]])
    return rt

for f in (temple_hall, shaman): f.keep_origin = True
ASSETS = {'ka_set_temple_hall': temple_hall, 'ka_set_shaman': shaman}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
