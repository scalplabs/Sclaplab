"""Sets: an old hardware store and an optician.
ka_set_hardware: KURO 철물 (7 x 5 m) with a rolling shutter: floor-to-ceiling shelves of tool boxes, a pegboard of
  hanging hand tools, paint cans, rope and hose coils, stacked buckets, a key-cutting machine on the counter, and a
  pavement display of brooms, mops and rubber gloves.  Clips: 'illuminate', 'shutter' (the rolling shutter goes up),
  'cutter' (the key-cutting wheel spins and the key slides), 'sway' (hanging brooms sway).
ka_set_optician: KURO 안경 (7 x 5 m): wall displays lined with spectacle frames, a frame table with mirrors, an eye
  chart on a light box, a refraction unit on its arm with a stool, an auto-refractor desk, a lens drawer cabinet and
  a counter.  Clips: 'illuminate', 'chart' (the chart lights and the pointer moves), 'phoropter' (lens dials turn and
  the unit swings in).
All names fictional (KURO).  run: python3 a_set_hardware_optician.py [name ...]"""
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

def shutter_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(176, 180, 182))
    for y in range(0, H_, 24): d.rectangle([0, y, W, y + 6], fill=(140, 144, 146)); d.line([(0, y + 12), (W, y + 12)], fill=(200, 204, 206), width=2)

def hardware(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.7
    rr = random.Random(61)
    uv_box(box('floor', (7, 5, .04), (0, 0, -.02), mat('HW_Floor', 0xffffff, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.0), rt), 1.5)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('HW_Ceil', 0xd8d4c8, 0, .9), rt)
    wm = mat('HW_Wall', 0xd8d2c0, 0, .85, ntex='concrete_nrm.jpg', nstr=.5)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 6.5, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    sign('hw_sign', ['KURO 철물 · 열쇠', '공구 · 페인트 · 철물 · 생활용품'], 6.0, .3, (0, Y0 - .09, 2.55), (250, 220, 40), (30, 30, 30), rt, res=(1800, 90), emit=.4)
    # rolling shutter (rolled up at rest in the drum, comes down... animated going up)
    box('shutter_drum', (6.1, .35, .3), (0, Y0 - .2, 2.4), mat('HW_Drum', 0x8a8e90, .6, .4), rt)
    sh = node('shutter', rt, (0, Y0 - .1, 2.4))
    plane_uv('shutter_curtain', 6.0, 2.4, (0, 0, 0), mat('HW_Shutter', 0xffffff, .6, .45, tex=_tex('hw_shutter.jpg', (512, 512), shutter_fn), double=True), sh, uv=(0, 0, 6, 5), top=True)
    # shelves on the left and back walls with boxes
    for side, (loc, rz, w) in enumerate((((X0 + .3, 0, 0), PI / 2, 4.6), ((-.2, Y1 - .3, 0), 0, 5.0))):
        g = node(f'rack{side}', rt, loc, (0, 0, rz))
        for sx in (-1, 1): box(f'rack{side}_up{sx}', (.04, .5, 2.5), (sx * w / 2, 0, 1.25), mat('HW_Rack', 0x3a5a8a, .5, .5), g)
        for q in range(5):
            box(f'rack{side}_sh{q}', (w, .5, .03), (0, 0, .2 + q * .5), mat('HW_RackSh', 0x9aa0a4, .5, .5), g)
            x = -w / 2 + .1
            while x < w / 2 - .25:
                bw = rr.uniform(.18, .45); bh = rr.uniform(.12, .4)
                c = rr.choice((0xc8a060, 0xd8c8a0, 0x3a6ac8, 0xe8402a, 0xf0c020, 0x40a050, 0xe8e8e8))
                rbox(f'rack{side}_b{q}_{int(x * 100)}', (bw - .02, .4, bh), (x + bw / 2, rr.uniform(-.04, .04), .215 + q * .5 + bh / 2), mat(f'HW_Box{c:06x}', c, 0, .6), g, .01)
                x += bw + rr.uniform(0, .05)
    # pegboard with hand tools on the right wall
    plane_uv('pegboard', 3.6, 1.5, (X1 - .08, .3, 1.5), mat('HW_Peg', 0xc8a878, 0, .7), rt, rot=(0, 0, -PI / 2))
    tools = []
    for i in range(8):
        for j in range(3):
            y = -1.2 + i * .42; z = 2.0 - j * .48; kind = (i + j) % 4
            stick(f'tp{i}{j}', (X1 - .08, y, z + .1), (X1 - .2, y, z + .12), .004, M_satin(), rt, 4)
            if kind == 0:   # hammer
                stick(f'tool{i}{j}_h', (X1 - .14, y, z + .08), (X1 - .14, y, z - .22), .012, mat('HW_Handle', 0x9a6a3a, 0, .6), rt, 6)
                box(f'tool{i}{j}_head', (.03, .12, .04), (X1 - .14, y, z - .22), mat('HW_Steel', 0x5a5e62, .8, .4), rt)
            elif kind == 1:  # pliers
                stick(f'tool{i}{j}_a', (X1 - .14, y - .02, z + .05), (X1 - .14, y + .02, z - .18), .007, mat('HW_Red', 0xc82a2a, 0, .5), rt, 5)
                stick(f'tool{i}{j}_b', (X1 - .14, y + .02, z + .05), (X1 - .14, y - .02, z - .18), .007, mat('HW_Red', 0xc82a2a, 0, .5), rt, 5)
            elif kind == 2:  # screwdriver
                stick(f'tool{i}{j}_g', (X1 - .14, y, z + .08), (X1 - .14, y, z - .03), .014, mat('HW_Yellow', 0xf0c020, 0, .4), rt, 8)
                stick(f'tool{i}{j}_s', (X1 - .14, y, z - .03), (X1 - .14, y, z - .2), .004, M_chrome(), rt, 5)
            else:            # wrench
                stick(f'tool{i}{j}_w', (X1 - .14, y, z + .06), (X1 - .14, y, z - .2), .01, M_chrome(), rt, 6)
                torus(f'tool{i}{j}_r', .025, .008, (X1 - .14, y, z - .22), M_chrome(), rt, 12, 4, rot=(0, PI / 2, 0))
    # floor stock: paint cans, rope and hose coils, buckets
    for q in range(9):
        c = rr.choice((0xf4f4f0, 0x3a6ac8, 0xc82a2a, 0x40a050))
        cyl(f'paint{q}', .12, .2, (-1.6 + (q % 3) * .27, -1.4 + (q // 3) * .27, (q // 9) * .2), mat(f'HW_Can{c:06x}', 0xc8ccd0, .8, .35), rt, 18)
        cyl(f'paint{q}_lab', .122, .12, (-1.6 + (q % 3) * .27, -1.4 + (q // 3) * .27, .04), mat(f'HW_Lab{c:06x}', c, 0, .4), rt, 18)
    for q in range(3):
        torus(f'rope{q}', .22, .05, (-.4, -1.8 + q * .0, .05 + q * .1), mat('HW_Rope', 0xd8c090, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.5), rt, 24, 8)
    for q in range(2): torus(f'hose{q}', .3, .035, (.5, -1.6, .04 + q * .07), mat('HW_Hose', 0x40a050, 0, .4, coat=.4), rt, 24, 8)
    for q in range(5): cyl(f'bucket{q}', .17, .3, (1.4, -1.6, q * .06), mat('HW_Bucket', 0x2a5ad8, 0, .45), rt, 20, r2=.14)
    # counter with key-cutting machine
    box('counter', (1.8, .6, .95), (1.6, .8, .475), mat('HW_Counter', 0x6a4a30, 0, .6, tex='wood_dark_col.jpg'), rt)
    box('counter_top', (1.9, .7, .04), (1.6, .8, .97), mat('HW_Glass', 0xeef4f8, 0, .05, transm=.7, alpha=.5), rt)
    km = node('key_machine', rt, (1.2, .8, .99))
    rbox('km_base', (.35, .25, .12), (0, 0, .06), mat('HW_KM', 0x2a5a3a, .3, .5), km, .02)
    rbox('km_col', (.08, .1, .2), (.12, .05, .22), mat('HW_KM', 0x2a5a3a, .3, .5), km, .02)
    wheel = node('km_wheel', km, (.0, .05, .26))
    cyl('km_wheel_d', .05, .012, (0, 0, -.006), mat('HW_Steel', 0x5a5e62, .8, .4), wheel, 24, rot=(PI / 2, 0, 0))
    for q in range(8): box(f'km_tooth{q}', (.012, .014, .006), (math.cos(q * PI / 4) * .05, 0, math.sin(q * PI / 4) * .05), mat('HW_Steel', 0x5a5e62, .8, .4), wheel, rot=(0, -q * PI / 4, 0))
    key = node('km_key', km, (-.1, -.02, .18))
    rbox('key_blade', (.07, .01, .018), (0, 0, 0), mat('HW_Brass', 0xd8b048, .9, .25), key, .003)
    torus('key_bow', .014, .005, (-.045, 0, 0), mat('HW_Brass', 0xd8b048, .9, .25), key, 12, 4, rot=(PI / 2, 0, 0))
    for q in range(12): rbox(f'blank_key{q}', (.05, .005, .015), (1.7 + (q % 6) * .08, .65 + (q // 6) * .1, .995), mat('HW_Brass', 0xd8b048, .9, .25), rt, .002)
    sign('hw_key', ['열쇠 복사 · 출장 수리'], .8, .2, (1.6, .45 - .005, .8), (30, 30, 30), (250, 220, 40), rt, res=(600, 150), emit=0)
    # pavement display outside: brooms, mops, gloves
    hang = []
    stick('display_rail', (-2.8, Y0 - .5, 2.1), (-1.0, Y0 - .5, 2.1), .015, M_satin(), rt, 6)
    for q in range(6):
        hg = node(f'broom{q}', rt, (-2.6 + q * .32, Y0 - .5, 2.08))
        stick(f'broom{q}_h', (0, 0, 0), (0, 0, -1.2), .014, mat(f'HW_BH{q % 3}', (0xd82a2a, 0x2a6ad8, 0xf0c020)[q % 3], 0, .4), hg, 6)
        if q % 2: rbox(f'broom{q}_head', (.3, .05, .2), (0, 0, -1.3), mat('HW_Bristle', 0xd8c890, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5), hg, .02)
        else: sphere(f'broom{q}_mop', .12, (0, 0, -1.32), mat('HW_Mop', 0xeae6dc, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2), hg, 12, 8, scale=(1, 1, 1.5))
        hang.append(hg)
    for q in range(5): rbox(f'glove{q}', (.1, .02, .2), (-.6 + q * .14, Y0 - .5, 1.7), mat('HW_Glove', 0xf07aa0 if q % 2 else 0xf0c020, 0, .4, coat=.4), rt, .03)
    stick('glove_rail', (-.7, Y0 - .5, 1.82), (.1, Y0 - .5, 1.82), .01, M_satin(), rt, 6)
    for q in range(4): cyl(f'out_bucket{q}', .17, .3, (2.2, Y0 - .6, q * .06), mat('HW_RBucket', 0xd82a2a, 0, .45), rt, 20, r2=.14)
    uv_box(box('pavement', (9, 2.5, .06), (0, Y0 - 1.3, -.03), mat('HW_Pave', 0xffffff, 0, .85, tex=_tex('hw_pave.jpg', (512, 512), tile_tex((176, 170, 160), (140, 134, 124), 4)), ntex='concrete_nrm.jpg', nstr=.8), rt), 1.2)
    lights = node('lights', rt)
    for x in (-1.8, 1.2):
        for y in (-.8, 1.2): box(f'cl{x}{y}', (1.2, .15, .03), (x, y, H - .03), glow('HW_Tube', 0xf8fcff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(sh, 'shutter', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (3.4, (1, 1, .03)), (D_, (1, 1, .03))])
    sh.scale = (1, 1, .03)
    clip(wheel, 'cutter', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 30 * PI, 0))], linear=True)
    clip(key, 'cutter', 'location', [(0, (-.1, -.02, .18)), (.5, (-.1, -.02, .18)), (2.0, (.0, -.02, .2)), (3.5, (-.1, -.02, .2)), (D_, (-.1, -.02, .18))])
    for k, hg in enumerate(hang):
        ph = k * .7
        clip(hg, 'sway', 'rotation_euler', [(t, (.06 * math.sin(t * 3 + ph), .04 * math.sin(t * 2.3 + ph), 0)) for t in [i / 8 for i in range(33)]])
    return rt

def chart_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 248))
    rows = (('E', 1), ('F P', 2), ('T O Z', 3), ('L P E D', 4), ('P E C F D', 5), ('E D F C Z P', 6), ('F E L O P Z D', 7), ('D E F P O T E C', 8))
    y = 30
    for k, (t, n) in enumerate(rows):
        fs = int(150 / (1 + k * .55)); d.text((W / 2, y + fs / 2), t, font=ImageFont.truetype(FK, fs), fill=(10, 10, 10), anchor='mm')
        d.text((40, y + fs / 2), f'{.1 * (k + 1):.1f}', font=ImageFont.truetype(FK, 18), fill=(120, 120, 120), anchor='lm'); y += fs + 18

def spectacles(name, parent, loc, rz, col, rr, scale=1.0):
    g = node(name, parent, loc, (0, 0, rz))
    fm_ = mat(f'OP_Frame{col:06x}', col, .3 if col in (0xc8a050, 0xc8ccd0) else 0, .3, coat=.6)
    kind = rr.randint(0, 2)
    for sx in (-1, 1):
        if kind == 0: torus(f'{name}_rim{sx}', .024 * scale, .0045 * scale, (sx * .032 * scale, 0, 0), fm_, g, 16, 4, rot=(PI / 2, 0, 0))
        else:
            o = torus(f'{name}_rim{sx}', .025 * scale, .005 * scale, (sx * .032 * scale, 0, 0), fm_, g, 16, 4, rot=(PI / 2, 0, 0)); o.scale = (1.15, 1, .78) if kind == 1 else (1.05, 1, .9)
        stick(f'{name}_temple{sx}', (sx * .06 * scale, 0, .005), (sx * .06 * scale, .12 * scale, .0), .003 * scale, fm_, g, 4)
    stick(f'{name}_bridge', (-.008 * scale, 0, .006), (.008 * scale, 0, .006), .003 * scale, fm_, g, 4)
    return g

def optician(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 2.8
    rr = random.Random(63)
    uv_box(box('floor', (7, 5, .04), (0, 0, -.02), mat('OP_Floor', 0xffffff, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4, coat=.3), rt), 1.4)
    box('ceiling', (7, 5, .04), (0, 0, H + .02), mat('OP_Ceil', 0xf6f6f4, 0, .9), rt)
    wm = mat('OP_Wall', 0xf2f0ec, 0, .6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.3, 4.6, .3, 2.5), (5.1, 6.3, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('front_glass', (4.3, .02, 2.2), (-1.05, Y0, 1.4), mat('OP_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.15, double=True), rt)
    sign('op_sign', ['KURO 안경', '정밀 시력검사 · 누진 다초점 · 콘택트렌즈'], 5.0, .3, (0, Y0 - .07, 2.66), (20, 30, 50), (255, 255, 255), rt, res=(1800, 108), emit=.6)
    # frame walls: left and back, lit shelves
    shelf_m = mat('OP_Shelf', 0xf8f8f6, 0, .25, coat=.6)
    cols = (0x1a1a1a, 0x5a3a24, 0xc8a050, 0xc8ccd0, 0x2a3a6a, 0x8a2a3a, 0xd8b090)
    frames = 0
    for side, (loc, rz, w) in enumerate((((X0 + .15, -.1, 0), PI / 2, 3.2), ((-1.4, Y1 - .15, 0), 0, 3.8))):
        g = node(f'fwall{side}', rt, loc, (0, 0, rz))
        box(f'fw{side}_panel', (w, .05, 2.0), (0, .05, 1.3), mat('OP_Panel', 0xffffff, 0, .5, tex='wood_walnut_col.jpg', coat=.3), g)
        for q in range(6):
            z = .55 + q * .32
            box(f'fw{side}_sh{q}', (w - .1, .16, .012), (0, -.06, z), shelf_m, g)
            box(f'fw{side}_led{q}', (w - .1, .01, .008), (0, -.135, z + .02), glow('OP_ShelfLED', 0xfffaf0, 4), g)
            n = int((w - .2) / .22)
            for p in range(n):
                spectacles(f'sp{side}{q}{p}', g, (-w / 2 + .2 + p * .22, -.09, z + .05), 0, rr.choice(cols), rr, 1.25); frames += 1
    # frame table with mirrors in the middle
    box('ftable', (1.6, .8, .85), (.4, -.3, .425), mat('OP_FTable', 0xffffff, 0, .3, coat=.6), rt)
    box('ftable_glass', (1.5, .7, .02), (.4, -.3, .86), mat('OP_TGlass', 0xeef4f8, 0, .03, transm=.9, alpha=.25), rt)
    for q in range(10): spectacles(f'tsp{q}', rt, (-.2 + (q % 5) * .3, -.45 + (q // 5) * .3, .79), rr.uniform(-.3, .3), rr.choice(cols), rr)
    for sx in (-1, 1):
        mg = node(f'tmirror{sx}', rt, (.4 + sx * .6, -.3, .87), (0, 0, sx * .3))
        box(f'tm{sx}_base', (.14, .1, .02), (0, 0, .01), M_satin(), mg)
        box(f'tm{sx}_glass', (.22, .01, .32), (0, 0, .2), mat('OP_Mirror', 0xffffff, 1, .02), mg, rot=(-.15, 0, 0))
    # eye test corner on the right: chart on a light box, refraction unit, stool
    box('chart_box', (.06, .7, .9), (X1 - .08, 1.4, 1.5), mat('OP_ChartBox', 0xe8e8e8, .2, .4), rt)
    chart = plane_uv('chart_face', .62, .84, (X1 - .115, 1.4, 1.5), mat('OP_Chart', 0xffffff, 0, .4, tex=_tex('op_chart.jpg', (520, 720), chart_fn), emit=0xffffff, emit_s=.15, emit_tex=True), rt, rot=(0, 0, -PI / 2))
    chart_lit = plane_uv('chart_lit', .62, .84, (X1 - .12, 1.4, 1.5), mat('OP_ChartLit', 0xffffff, 0, .4, tex='op_chart.jpg', emit=0xffffff, emit_s=1.4, emit_tex=True), rt, rot=(0, 0, -PI / 2))
    ptr = node('chart_pointer', rt, (X1 - .13, 1.15, 1.75))
    sphere('pointer_dot', .015, (0, 0, 0), glow('OP_Red', 0xff2020, 20), ptr, 8, 6)
    rbox('exam_stool', (.4, .4, .08), (.9, 1.4, .5), mat('OP_Stool', 0x2a3a6a, 0, .5), rt, .03)
    cyl('exam_stool_post', .03, .46, (.9, 1.4, 0), M_chrome(), rt, 10); cyl('exam_stool_foot', .22, .03, (.9, 1.4, 0), M_chrome(), rt, 20)
    stick('ph_column', (.4, 2.1, 0), (.4, 2.1, 1.7), .05, mat('OP_Unit', 0xe8eaec, .2, .4), rt, 12)
    arm = node('ph_arm', rt, (.4, 2.1, 1.6), (0, 0, -.6))
    stick('ph_arm_s', (0, 0, 0), (.0, -1.0, 0), .03, mat('OP_Unit', 0xe8eaec, .2, .4), arm, 10)
    ph = node('phoropter', arm, (0, -1.05, -.15), (0, 0, -2.39))
    rbox('ph_body', (.36, .1, .2), (0, 0, 0), mat('OP_Phor', 0x2a2a2c, .4, .4), ph, .04)
    dials = []
    for sx in (-1, 1):
        dl = node(f'ph_dial{sx}', ph, (sx * .1, -.055, 0))
        cyl(f'ph_dial{sx}_d', .075, .02, (0, 0, 0), mat('OP_Dial', 0xd8dadc, .7, .3), dl, 24, rot=(PI / 2, 0, 0))
        torus(f'ph_lens{sx}', .02, .004, (0, -.022, 0), M_chrome(), dl, 16, 4, rot=(PI / 2, 0, 0))
        for q in range(8): box(f'ph_dial{sx}_n{q}', (.008, .004, .012), (math.cos(q * PI / 4) * .06, -.021, math.sin(q * PI / 4) * .06), M_blackmatte(), dl)
        dials.append(dl)
    # auto-refractor desk and lens cabinet
    box('ar_desk', (1.0, .6, .75), (2.6, -1.2, .375), mat('OP_Desk', 0xffffff, 0, .3, coat=.5), rt)
    rbox('ar_base', (.4, .5, .12), (2.6, -1.2, .81), mat('OP_Unit', 0xe8eaec, .2, .4), rt, .03)
    rbox('ar_head', (.3, .35, .3), (2.6, -1.15, 1.02), mat('OP_Unit', 0xe8eaec, .2, .4), rt, .05)
    box('ar_screen', (.22, .02, .15), (2.6, -.97, 1.08), glow('OP_ARScr', 0x80b0ff, 2), rt)
    rbox('ar_chin', (.2, .05, .2), (2.6, -1.42, 1.0), M_blackmatte(), rt, .02)
    box('lens_cab', (.9, .5, 1.1), (X0 + .5, Y0 + .5, .55), mat('OP_LensCab', 0xf0f0ee, 0, .4), rt)
    for q in range(5):
        for p in range(3): box(f'lens_dr{q}{p}', (.26, .02, .16), (X0 + .22 + p * .29, Y0 + .76, .15 + q * .2), mat('OP_Drawer', 0xe0e0de, 0, .4), rt); stick(f'lens_pull{q}{p}', (X0 + .17 + p * .29, Y0 + .78, .15 + q * .2), (X0 + .27 + p * .29, Y0 + .78, .15 + q * .2), .004, M_satin(), rt, 4)
    box('op_counter', (1.4, .55, .95), (1.4, -1.9, .475), mat('OP_Counter', 0xffffff, 0, .3, tex='wood_walnut_col.jpg', coat=.4), rt)
    for q in range(3): rbox(f'case{q}', (.16, .06, .05), (1.0 + q * .25, -1.9, .975), mat(f'OP_Case{q}', (0x1a1a1a, 0x8a2a3a, 0x2a3a6a)[q], 0, .4, coat=.5), rt, .02)
    plant('op_plant', rt, (X1 - .4, -2.0, 0), 1.0)
    lights = node('lights', rt)
    for x in (-2.0, .4, 2.4):
        for y in (-1.2, 1.2): cyl(f'dl{x}{y}', .1, .02, (x, y, H - .02), glow('OP_Down', 0xfffaf2, 16), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    chart_lit.scale = OFF
    clip(chart_lit, 'chart', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(ptr, 'chart', 'location', [(0, (X1 - .13, 1.15, 1.75)), (.6, (X1 - .13, 1.15, 1.75)), (1.4, (X1 - .13, 1.3, 1.5)), (2.2, (X1 - .13, 1.5, 1.4)), (3.0, (X1 - .13, 1.35, 1.3)), (D_, (X1 - .13, 1.35, 1.3))])
    clip(arm, 'phoropter', 'rotation_euler', [(0, (0, 0, -.6)), (.3, (0, 0, -.6)), (1.4, (0, 0, .82)), (D_, (0, 0, .82))])
    for k, dl in enumerate(dials):
        clip(dl, 'phoropter', 'rotation_euler', [(0, (0, 0, 0)), (1.4, (0, 0, 0)), (1.8, (0, PI / 4 * (1 if k else -1), 0)), (2.4, (0, PI / 4 * (1 if k else -1), 0)), (2.8, (0, PI / 2 * (1 if k else -1), 0)), (D_, (0, PI / 2 * (1 if k else -1), 0))])
    print('frames', frames)
    return rt

for f in (hardware, optician): f.keep_origin = True
ASSETS = {'ka_set_hardware': hardware, 'ka_set_optician': optician}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
