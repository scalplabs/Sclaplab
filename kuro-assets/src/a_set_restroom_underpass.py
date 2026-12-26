"""Sets: a park public restroom and a pedestrian underpass (both moody, good for thriller beats).
ka_set_public_restroom: KURO 근린공원 화장실 (7 x 5 m): tiled walls, a vanity with three sinks and a long mirror, a
  hand dryer and paper towels, four cubicles with doors, three urinals with dividers, a floor drain, a mop bucket, a
  cleaning checklist and a flickering tube.  Clips: 'illuminate', 'flicker' (one tube stutters), 'stall' (the end
  cubicle door swings shut), 'tap' (a tap runs).
ka_set_underpass: KURO 굴다리 (22 m pedestrian tunnel): a vaulted stained-concrete bore with caged wall lamps,
  posters, puddles, a drain line, handrails, stairs up to the street at one end, a leaning bicycle, litter and a
  safety-bell box.  Clips: 'illuminate', 'flicker' (two lamps stutter), 'drip' (drops fall from the ceiling), 'bell'
  (the safety bell light pulses).
All names fictional (KURO).  run: python3 a_set_restroom_underpass.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def check_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 246)); f = ImageFont.truetype(FK, 20)
    d.text((W / 2, 24), '화장실 청소 점검표', font=ImageFont.truetype(FK, 28), fill=(20, 20, 20), anchor='mm')
    for r in range(9):
        y = 60 + r * 34; d.line([(10, y), (W - 10, y)], fill=(120, 120, 120), width=1)
        if r: d.text((20, y + 6), f'{8 + r}:00', font=f, fill=(40, 40, 40)); d.text((W - 60, y + 4), '✓' if r < 6 else '', font=f, fill=(30, 30, 160))

def restroom(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.7
    rr = random.Random(177)
    uv_box(box('floor', (7, 5, .04), (0, 0, -.02), mat('RR_Floor', 0xffffff, 0, .35, tex=_tex('rr_floor.jpg', (512, 512), tile_tex((120, 124, 128), (84, 88, 92), 6)), coat=.5), rt), 1.2)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('RR_Ceil', 0xdcdcd8, 0, .9), rt)
    tile = mat('RR_Tile', 0xffffff, 0, .25, tex=_tex('rr_tile.jpg', (512, 512), tile_tex((208, 218, 214), (160, 170, 166), 8)), coat=.6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(5.6, 6.6, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=tile, t=.14)
    for o in rt.children:
        if o.name.startswith('w_') and o.type == 'MESH': uv_box(o, 1.0)
    # vanity on the front wall (faces +y)
    box('vanity', (2.6, .55, .1), (-1.6, Y0 + .35, .82), mat('RR_Counter', 0x3a3a3e, .2, .3, tex='marble_white_col.jpg', coat=.6), rt)
    box('vanity_skirt', (2.6, .02, .2), (-1.6, Y0 + .62, .72), mat('RR_Counter', 0x3a3a3e, .2, .3), rt)
    stream = None
    for k in range(3):
        x = -2.4 + k * .8
        lathe(f'sink{k}', [(.02, 0), (.16, .02), (.21, .1), (.22, .12)], (x, Y0 + .33, .76), mat('RR_Porc', 0xf4f4f2, 0, .15, coat=.6), rt, 24, close_top=False)
        stick(f'tap{k}', (x, Y0 + .1, .87), (x, Y0 + .22, .97), .015, M_chrome(), rt, 8)
        stick(f'tap{k}_spout', (x, Y0 + .22, .97), (x, Y0 + .3, .95), .012, M_chrome(), rt, 8)
        if k == 1:
            stream = node('water', rt, (x, Y0 + .3, .94))
            cyl('water_s', .006, .14, (0, 0, -.14), mat('RR_Water', 0xd8ecf8, 0, .05, alpha=.5, transm=.6), stream, 8)
    box('mirror', (2.5, .01, .9), (-1.6, Y0 + .075, 1.55), mat('RR_Mirror', 0xe8eef0, 1.0, .02), rt)
    box('mirror_frame', (2.56, .012, .96), (-1.6, Y0 + .072, 1.55), M_satin(), rt)
    rbox('dryer', (.3, .2, .35), (.4, Y0 + .17, 1.3), mat('RR_Dryer', 0xe8e8e4, .4, .3), rt, .04)
    rbox('towels', (.3, .12, .4), (.0, Y0 + .13, 1.3), mat('RR_Towel', 0xf0f0ec, .2, .4), rt, .02)
    rbox('soap', (.1, .08, .2), (-.6, Y0 + .11, 1.1), mat('RR_Soap', 0xf4f4f0, 0, .4), rt, .02)
    # cubicles along the back wall
    part = mat('RR_Part', 0x5a7a8a, .1, .4, coat=.3)
    doors = []
    for k in range(4):
        x = -2.9 + k * 1.0
        for sx in (-1, 1): box(f'stall{k}_wall{sx}', (.03, 1.5, 1.9), (x + sx * .5, Y1 - .75, 1.05), part, rt)
        box(f'stall{k}_top', (1.0, .04, .04), (x, Y1 - 1.5, 2.0), M_satin(), rt)
        dg = node(f'stall{k}_door', rt, (x - .45, Y1 - 1.5, 0))
        box(f'stall{k}_door_p', (.9, .03, 1.75), (.45, 0, 1.0), part, dg)
        box(f'stall{k}_lock', (.04, .02, .06), (.8, -.025, 1.0), mat('RR_Lock', 0x2a9a3a if k != 2 else 0xd82a2a, 0, .4), dg)
        lathe(f'wc{k}', [(.05, 0), (.17, .02), (.2, .3), (.22, .4), (.2, .42)], (x, Y1 - .55, 0), mat('RR_Porc', 0xf4f4f2, 0, .15, coat=.6), rt, 24, close_top=False)
        rbox(f'wc{k}_tank', (.4, .18, .35), (x, Y1 - .25, .55), mat('RR_Porc', 0xf4f4f2, 0, .15, coat=.6), rt, .03)
        cyl(f'wc{k}_roll', .055, .1, (x + .38, Y1 - .7, .65), mat('RR_Paper', 0xf8f8f4, 0, .8), rt, 16, rot=(0, PI / 2, 0))
        doors.append(dg)
    sign('stall_sign', ['고장 · 사용 금지'], .4, .14, (-.9, Y1 - 1.54, 1.5), (250, 220, 40), (30, 30, 30), rt, res=(300, 100), emit=0)
    # urinals on the right wall (face -x)
    for k in range(3):
        y = -1.4 + k * .7
        lathe(f'urinal{k}', [(.02, 0), (.14, .05), (.17, .35), (.15, .6)], (X1 - .2, y, .45), mat('RR_Porc', 0xf4f4f2, 0, .15, coat=.6), rt, 20, close_top=False)
        if k < 2: box(f'udiv{k}', (.5, .03, .9), (X1 - .32, y + .35, 1.0), part, rt)
    # drain, mop bucket, checklist
    cyl('drain', .1, .005, (.2, -.5, .001), M_satin(), rt, 16)
    cyl('bucket', .18, .34, (-3.1, -1.0, 0), mat('RR_Bucket', 0xe8c020, 0, .5), rt, 20)
    stick('mop', (-3.1, -1.0, .1), (-3.25, -.9, 1.4), .015, mat('RR_MopH', 0x3a6ab0, 0, .5), rt, 6)
    plane_uv('checklist', .32, .45, (2.2, Y1 - .075, 1.5), mat('RR_Check', 0xffffff, 0, .6, tex=_tex('rr_check.jpg', (320, 450), check_fn)), rt)
    sign('rr_sign', ['KURO 근린공원 화장실'], 1.4, .22, (2.6, Y0 - .09, 2.35), (40, 70, 110), (255, 255, 255), rt, res=(700, 110), emit=.2)
    lights = node('lights', rt)
    box('tube_a', (1.2, .08, .04), (-1.6, -.9, H - .03), glow('RR_Tube', 0xeef8ff, 16), lights)
    box('tube_b', (1.2, .08, .04), (2.0, .2, H - .03), glow('RR_Tube', 0xeef8ff, 16), lights)
    fl = node('flicker_tube', rt, (-1.4, 1.2, H - .03))
    box('tube_c', (1.2, .08, .04), (0, 0, 0), glow('RR_Tube', 0xeef8ff, 16), fl)
    lights.scale = OFF; fl.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    pat = [1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1]
    clip(fl, 'flicker', 'scale', [(i * .2, (1, 1, 1) if v else OFF) for i, v in enumerate(pat)])
    d3 = doors[3]
    clip(d3, 'stall', 'rotation_euler', [(0, (0, 0, -1.2)), (.8, (0, 0, -1.2)), (2.0, (0, 0, -.05)), (2.2, (0, 0, -.12)), (2.4, (0, 0, 0)), (D_, (0, 0, 0))])
    d3.rotation_euler = (0, 0, -1.2)
    stream.scale = OFF
    clip(stream, 'tap', 'scale', [(0, OFF), (.5, OFF), (.6, (1, 1, 1)), (3.2, (1, 1, 1)), (3.3, OFF), (D_, OFF2)])
    return rt

def poster_fn(k):
    def fn(im, d):
        W, H_ = im.size
        if k == 0:
            d.rectangle([0, 0, W, H_], fill=(240, 220, 60)); d.text((W / 2, H_ * .3), '안심 귀갓길', font=ImageFont.truetype(FK, 54), fill=(20, 20, 20), anchor='mm')
            d.text((W / 2, H_ * .55), '위급할 땐 비상벨', font=ImageFont.truetype(FK, 36), fill=(200, 20, 20), anchor='mm'); d.text((W / 2, H_ * .8), 'KURO 구청', font=ImageFont.truetype(FK, 30), fill=(40, 40, 40), anchor='mm')
        elif k == 1:
            d.rectangle([0, 0, W, H_], fill=(30, 30, 40)); d.text((W / 2, H_ * .4), '사람을 찾습니다', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255), anchor='mm')
            d.rectangle([W * .3, H_ * .5, W * .7, H_ * .85], fill=(120, 120, 130))
        else:
            d.rectangle([0, 0, W, H_], fill=(200, 60, 120)); d.text((W / 2, H_ / 2), 'KURO 밴드 공연', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255), anchor='mm')
        r = random.Random(k)
        for _ in range(60): x, y = r.randint(0, W), r.randint(0, H_); d.line([(x, y), (x + r.randint(-20, 20), y + r.randint(5, 30))], fill=(90, 80, 70), width=1)
    return fn

def underpass(rt):
    L, W_, Hc = 22.0, 5.0, 3.4
    rr = random.Random(1772)
    conc = mat('UP_Conc', 0x8a8884, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.2)
    uv_box(box('floor', (L, W_, .04), (0, 0, -.02), mat('UP_Floor', 0x6a6a66, 0, .6, tex='paving_col.jpg', ntex='paving_nrm.jpg'), rt), 1.5)
    # vault from segments
    N = 14
    for i in range(N):
        a0 = PI * i / N; a1 = PI * (i + 1) / N
        y0, z0 = -W_ / 2 * math.cos(a0), 2.0 + 1.4 * math.sin(a0); y1, z1 = -W_ / 2 * math.cos(a1), 2.0 + 1.4 * math.sin(a1)
        cy, cz = (y0 + y1) / 2, (z0 + z1) / 2; ln = math.hypot(y1 - y0, z1 - z0)
        uv_box(box(f'vault{i}', (L, ln + .02, .25), (0, cy + .12 * -math.cos((a0 + a1) / 2) * -1 * 0, cz), conc, rt, rot=(math.atan2(z1 - z0, y1 - y0), 0, 0)), 2.0)
    for sy in (-1, 1): uv_box(box(f'side{sy}', (L, .25, 2.0), (0, sy * (W_ / 2 + .12), 1.0), conc, rt), 2.0)
    stain = mat('UP_Stain', 0x3a3a30, 0, .9, alpha=.35)
    for q in range(10):
        sy = rr.choice((-1, 1)); x = rr.uniform(-10, 10)
        box(f'stain{q}', (rr.uniform(.4, 1.4), .005, rr.uniform(.6, 1.6)), (x, sy * (W_ / 2 - .01), 1.2), stain, rt)
    box('curb_l', (L, .3, .15), (0, -W_ / 2 + .15, .075), mat('UP_Curb', 0x9a9a94, 0, .8, tex='concrete_col.jpg'), rt)
    box('drain', (L, .18, .01), (0, W_ / 2 - .25, .003), mat('UP_Grate', 0x2a2a2a, .7, .5), rt)
    for q in range(40): box(f'grate{q}', (.03, .18, .012), (-10.8 + q * .55, W_ / 2 - .25, .006), M_blackmatte(), rt)
    puddle = mat('UP_Puddle', 0x1a1c1e, .1, .02, coat=1.0)
    for q in range(5):
        pu = cyl(f'puddle{q}', rr.uniform(.4, .9), .002, (rr.uniform(-9, 9), rr.uniform(-1.2, 1.2), .001), puddle, rt, 24)
        pu.scale = (1.5, 1, 1)
    for sy in (-1, 1):
        stick(f'rail{sy}', (-L / 2 + .5, sy * (W_ / 2 - .08), .95), (L / 2 - .5, sy * (W_ / 2 - .08), .95), .025, M_satin(), rt, 8)
        for q in range(8): stick(f'rail{sy}_b{q}', (-10 + q * 2.86, sy * (W_ / 2 - .02), .95), (-10 + q * 2.86, sy * (W_ / 2 - .08), .95), .02, M_satin(), rt, 6)
    # stairs at +x end
    for q in range(10): box(f'step{q}', (.32, 2.4, .18), (L / 2 - 2.2 + q * .3, .9, .09 + q * .18), mat('UP_Step', 0x9a9a94, 0, .7, tex='concrete_col.jpg'), rt)
    stick('stair_rail', (L / 2 - 2.2, 2.15, 1.0), (L / 2 + .8, 2.15, 2.8), .025, M_satin(), rt, 8)
    # posters, bell box
    for k, (x, sy) in enumerate(((-5, 1), (2, -1), (6.5, 1))):
        plane_uv(f'poster{k}', .7, 1.0, (x, sy * (W_ / 2 - .015), 1.5), mat(f'UP_Poster{k}', 0xffffff, 0, .7, tex=_tex(f'up_poster{k}.jpg', (350, 500), poster_fn(k))), rt, rot=(0, 0, 0 if sy > 0 else PI))
    rbox('bell_box', (.35, .1, .5), (-1.0, W_ / 2 - .05, 1.3), mat('UP_Bell', 0xe8c020, .2, .4), rt, .03)
    sign('bell_txt', ['비상벨'], .3, .1, (-1.0, W_ / 2 - .105, 1.45), (200, 20, 20), (255, 255, 255), rt, res=(300, 100), emit=0)
    bell = node('bell_light', rt, (-1.0, W_ / 2 - .11, 1.25))
    sphere('bell_led', .04, (0, 0, 0), glow('UP_Red', 0xff2020, 25), bell, 10, 6)
    # bicycle, litter
    bk = node('bicycle', rt, (-7.5, -W_ / 2 + .45, 0), (.12, 0, 0))
    for sx in (-1, 1): torus(f'bk_wheel{sx}', .33, .015, (sx * .52, 0, .35), M_blackmatte(), bk, 24, 6, rot=(PI / 2, 0, 0))
    for a, b in (((-.52, 0, .35), (0, 0, .4)), ((0, 0, .4), (.45, 0, .85)), ((-.52, 0, .35), (-.15, 0, .85)), ((-.15, 0, .85), (.45, 0, .85)), ((0, 0, .4), (-.15, 0, .85)), ((.52, 0, .35), (.45, 0, .85)), ((.45, 0, .85), (.4, 0, 1.05))):
        stick(f'bk_{a}{b}', a, b, .015, mat('UP_Bike', 0x2a6a4a, .5, .4), bk, 6)
    stick('bk_bar', (.4, -.25, 1.05), (.4, .25, 1.05), .012, M_blackmatte(), bk, 6)
    rbox('bk_seat', (.22, .1, .05), (-.15, 0, .9), M_blackmatte(), bk, .02)
    for q in range(6):
        x, y = rr.uniform(-10, 8), rr.uniform(-2, 2)
        if q % 2: cyl(f'can{q}', .033, .12, (x, y, .033), mat('UP_Can', 0xc83a2a, .8, .3), rt, 12, rot=(PI / 2, 0, rr.uniform(0, 3)))
        else: sphere(f'paper{q}', .06, (x, y, .03), mat('UP_Paper', 0xe8e4d8, 0, .8), rt, 6, 4, scale=(1.2, 1, .5))
    # lamps
    lights = node('lights', rt); flick = []
    for k in range(8):
        x = -9.5 + k * 2.6; sy = 1 if k % 2 else -1
        lg = node(f'lamp{k}', rt, (x, sy * (W_ / 2 - .05), 1.75))
        box(f'lamp{k}_back', (.4, .06, .2), (0, 0, 0), M_blackmatte(), lg)
        for q in range(4): stick(f'lamp{k}_cage{q}', (-.18 + q * .12, -sy * .02, -.1), (-.18 + q * .12, -sy * .14, .1), .005, M_blackmatte(), lg, 3)
        tgt = lights if k not in (2, 5) else node(f'flick{k}', rt, (x, sy * (W_ / 2 - .12), 1.75))
        box(f'lamp{k}_glow', (.32, .06, .1), (x, sy * (W_ / 2 - .12), 1.75) if tgt is lights else (0, 0, 0), glow('UP_Lamp', 0xffd890, 60), tgt)
        if tgt is not lights: flick.append(tgt)
    drops = []
    for q in range(3):
        dp = node(f'drop{q}', rt, (-3 + q * 3.5, -.5 + q * .4, 3.38))
        sphere(f'drop{q}_s', .012, (0, 0, 0), mat('UP_Drop', 0xd8ecf8, 0, .05, alpha=.6), dp, 8, 6, scale=(1, 1, 1.6))
        dp.scale = OFF; drops.append(dp)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for j, f in enumerate(flick):
        f.scale = OFF
        pat = ([1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 0, 0, 1], [1, 1, 1, 0, 1, 1, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1])[j]
        clip(f, 'flicker', 'scale', [(i * .2, (1, 1, 1) if v else OFF) for i, v in enumerate(pat)])
    for q, dp in enumerate(drops):
        x, y, _ = dp.location; t0 = .4 + q * 1.1
        clip(dp, 'drip', 'scale', [(0, OFF), (t0 - .01, OFF), (t0, (1, 1, 1)), (t0 + .82, (1, 1, 1)), (t0 + .84, OFF2), (D_, OFF2)])
        clip(dp, 'drip', 'location', [(0, (x, y, 3.38)), (t0, (x, y, 3.38)), (t0 + .82, (x, y, .02)), (D_, (x, y, .02))])
    clip(bell, 'bell', 'scale', [(t, (1, 1, 1) if (int(t * 4) % 2 == 0) else (.4, .4, .4)) for t in [i / 4 for i in range(17)]])
    return rt

for f in (restroom, underpass): f.keep_origin = True
ASSETS = {'ka_set_public_restroom': restroom, 'ka_set_underpass': underpass}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
