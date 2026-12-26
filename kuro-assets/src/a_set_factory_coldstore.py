"""Sets: an abandoned factory hall and an industrial cold-storage room (thriller and action beats).
ka_set_abandoned_factory: 구 KURO 제철 공장 (22 x 14 x 8 m): cracked concrete with puddles, two rows of rusted
  steel columns and roof trusses, a broken skylight roof letting in light shafts, an overhead gantry crane with a
  chain hook, rusted machines, oil drums, pallets, a broken conveyor, high broken windows, graffiti, debris and a lone
  chair under a hanging bulb.  Clips: 'illuminate', 'swing' (the bulb sways), 'crane' (the hook lowers), 'dust'
  (dust motes drift in the light shafts).
ka_set_cold_storage: KURO 냉동창고 (10 x 8 x 4 m): ribbed insulated panels, a heavy sliding freezer door with a
  PVC strip curtain, pallet racking with frosted boxes, hanging frozen fish, evaporator fans on the ceiling, a
  temperature display, floor fog and frost.  Clips: 'illuminate', 'door' (the freezer door slides open), 'fans'
  (fans spin), 'fog' (floor fog drifts).
All names fictional (KURO).  run: python3 a_set_factory_coldstore.py [name ...]"""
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

def rust_fn(im, d):
    W, H_ = im.size; r = random.Random(180); d.rectangle([0, 0, W, H_], fill=(110, 70, 44))
    for _ in range(2500):
        x, y = r.randint(0, W), r.randint(0, H_); c = r.choice(((140, 84, 46), (80, 52, 34), (160, 104, 60), (70, 66, 60)))
        d.ellipse([x, y, x + r.randint(2, 9), y + r.randint(2, 9)], fill=c)

def graffiti_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(120, 118, 112)); r = random.Random(7)
    for _ in range(400): x, y = r.randint(0, W), r.randint(0, H_); d.point((x, y), fill=(90, 88, 84))
    d.text((W * .1, H_ * .2), 'KURO', font=ImageFont.truetype(FK, 160), fill=(200, 40, 60))
    d.text((W * .55, H_ * .55), '출입금지', font=ImageFont.truetype(FK, 90), fill=(240, 220, 40))
    for k in range(5): d.line([(r.randint(0, W), r.randint(0, H_)), (r.randint(0, W), r.randint(0, H_))], fill=(30, 90, 200), width=10)

def factory(rt):
    X0, X1, Y0, Y1, H = -11, 11, -7, 7, 8.0
    rr = random.Random(180)
    uv_box(box('floor', (22, 14, .04), (0, 0, -.02), mat('AF_Floor', 0x8a8884, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.5), rt), 3.0)
    for q in range(12):
        x, y = rr.uniform(-10, 10), rr.uniform(-6, 6)
        box(f'crack{q}', (rr.uniform(1, 3), .03, .004), (x, y, .002), mat('AF_Crack', 0x2a2826, 0, .9), rt, rot=(0, 0, rr.uniform(0, PI)))
    for q in range(6):
        pu = cyl(f'puddle{q}', rr.uniform(.5, 1.4), .002, (rr.uniform(-9, 9), rr.uniform(-5, 5), .002), mat('AF_Puddle', 0x1a1c1e, .1, .02, coat=1.0), rt, 24); pu.scale = (1.6, 1, 1)
    wm = mat('AF_Wall', 0x9a968c, 0, .9, tex='brick_white_col.jpg', ntex='brick_white_nrm.jpg', nstr=1.2)
    opens = [(2 + q * 4.0, 4.5 + q * 4.0, 4.6, 6.6) for q in range(5)]
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), opens), ('w_left', (X0, Y0), (X0, Y1), [(5, 9, 0, 4.5)]), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), opens)):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.3)
    for o in list(rt.children):
        if o.name.startswith('w_') and o.type == 'MESH': uv_box(o, 2.0)
    # broken window frames with a few panes
    for sy in (-1, 1):
        for q in range(5):
            x = X0 + 3.25 + q * 4.0
            for c in range(4): stick(f'wf{sy}{q}{c}', (x - 1.25 + c * .83, sy * Y1, 4.6), (x - 1.25 + c * .83, sy * Y1, 6.6), .03, mat('AF_Rust', 0xffffff, .5, .7, tex=_tex('af_rust.jpg', (512, 512), rust_fn)), rt, 4)
            if rr.random() < .6: box(f'pane{sy}{q}', (.8, .01, .9), (x + rr.uniform(-.8, .8), sy * (Y1 - .02), 5.3), mat('AF_Pane', 0xb8c8c8, 0, .1, alpha=.35), rt)
    rust = mat('AF_Rust', 0xffffff, .5, .7, tex=_tex('af_rust.jpg', (512, 512), rust_fn))
    # columns, trusses
    for sy in (-1, 1):
        for q in range(6):
            x = -8.75 + q * 3.5
            box(f'col{sy}{q}_w', (.35, .04, H - .5), (x, sy * 3.5, (H - .5) / 2), rust, rt)
            for f in (-1, 1): box(f'col{sy}{q}_f{f}', (.04, .35, H - .5), (x + f * .17, sy * 3.5, (H - .5) / 2), rust, rt)
    for q in range(6):
        x = -8.75 + q * 3.5
        box(f'truss{q}', (.25, 14, .5), (x, 0, H - .55), rust, rt)
        for k in range(8): stick(f'truss{q}_d{k}', (x, -6.5 + k * 1.7, H - .8), (x, -5.65 + k * 1.7, H - 1.6), .05, rust, rt, 4)
        box(f'truss{q}_b', (.15, 14, .15), (x, 0, H - 1.6), rust, rt)
    # roof panels with holes
    for q in range(11):
        for sy in (-1, 1):
            if (q, sy) in ((3, -1), (4, -1), (7, 1), (8, 1), (5, 1)): continue
            box(f'roof{q}{sy}', (2.0, 7.0, .05), (-10 + q * 2.0, sy * 3.5, H - .1), mat('AF_Roof', 0x5a5a56, .4, .7, tex='concrete_col.jpg'), rt)
    for q in range(4): box(f'roof_shard{q}', (rr.uniform(.4, 1.0), rr.uniform(.4, 1.6), .03), (rr.uniform(-5, 6), rr.uniform(-5, 5), .03), mat('AF_Roof', 0x5a5a56, .4, .7), rt, rot=(0, rr.uniform(-.2, .2), rr.uniform(0, 3)))
    # gantry crane
    for sy in (-1, 1): box(f'rail{sy}', (22, .3, .4), (0, sy * 3.35, 6.2), mat('AF_Yellow', 0xc89a20, .4, .6, ntex='concrete_nrm.jpg', nstr=.5), rt)
    box('bridge', (.6, 6.9, .6), (2.0, 0, 6.0), mat('AF_Yellow', 0xc89a20, .4, .6, ntex='concrete_nrm.jpg', nstr=.5), rt)
    box('trolley', (.9, .9, .5), (2.0, .6, 5.5), mat('AF_Yellow', 0xc89a20, .4, .6), rt)
    hook = node('hook', rt, (2.0, .6, 3.0))
    for q in range(14): torus(f'chain{q}', .05, .012, (0, 0, .2 + q * .17), M_satin(), hook, 10, 4, rot=(0, (q % 2) * PI / 2, 0))
    torus('hook_c', .14, .03, (0, .07, -.05), mat('AF_Hook', 0xd8a020, .5, .5), hook, 16, 6, rot=(PI / 2, 0, 0), arc=PI * 1.4)
    box('hook_block', (.18, .12, .25), (0, 0, .1), mat('AF_Yellow', 0xc89a20, .4, .6), hook)
    # machines, drums, pallets, conveyor
    for k, (x, y) in enumerate(((-7, -5.2), (-3.5, -5.3), (6.5, 5.0), (8.5, -5.0))):
        g = node(f'machine{k}', rt, (x, y, 0), (0, 0, rr.uniform(-.1, .1)))
        uv_box(box(f'm{k}_base', (2.4, 1.2, .9), (0, 0, .45), rust, g), 1.0)
        uv_box(box(f'm{k}_head', (.9, 1.0, 1.4), (-.7, 0, 1.6), rust, g), 1.0)
        cyl(f'm{k}_wheel', .4, .15, (.5, -.62, 1.2), rust, g, 20, rot=(PI / 2, 0, 0))
        stick(f'm{k}_arm', (-.7, -.2, 2.3), (.6, -.2, 2.0), .05, rust, g, 6)
    drum = mat('AF_Drum', 0x2a5a8a, .5, .6, ntex='concrete_nrm.jpg', nstr=.8)
    for q in range(9):
        x, y = 9.0 + (q % 3) * .65, 2.0 + (q // 3) * .65
        if q == 7: cyl(f'drum{q}', .29, .88, (x + .8, y + 1.2, .29), drum, rt, 20, rot=(PI / 2, 0, .5))
        else: cyl(f'drum{q}', .29, .88, (x, y, 0), drum if q % 2 else rust, rt, 20)
    for q in range(4): box(f'pallet{q}', (1.2, 1.0, .14), (-9.5, -1 + q * .2, .07 + q * .14), mat('AF_Pallet', 0x7a5a3a, 0, .9, tex='wood_pine_col.jpg'), rt, rot=(0, 0, rr.uniform(-.2, .2)))
    box('conv_frame', (6, .8, .1), (-1, 5.5, .8), rust, rt, rot=(0, .03, 0))
    for q in range(7): stick(f'conv_leg{q}', (-3.8 + q * .95, 5.2, 0), (-3.8 + q * .95, 5.2, .78), .04, rust, rt, 4)
    for q in range(20): cyl(f'roller{q}', .05, .75, (-3.8 + q * .3, 5.15, .9), M_satin() if q % 3 else rust, rt, 8, rot=(-PI / 2, 0, 0)) if q not in (6, 7, 13) else None
    plane_uv('graffiti', 5.0, 2.4, (X1 - .16, 0, 1.6), mat('AF_Graf', 0xffffff, 0, .9, tex=_tex('af_graffiti.jpg', (1000, 480), graffiti_fn)), rt, rot=(0, 0, -PI / 2))
    for q in range(14): sphere(f'debris{q}', rr.uniform(.08, .25), (rr.uniform(-10, 10), rr.uniform(-6, 6), .05), mat('AF_Debris', 0x7a7670, 0, .9, tex='concrete_col.jpg'), rt, 6, 4, scale=(1.3, 1, .6))
    # chair under bulb
    ch = node('lone_chair', rt, (0, 0, 0), (0, 0, .3))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'chl{sx}{sy}', (sx * .2, sy * .2, 0), (sx * .2, sy * .2, .45), .015, M_satin(), ch, 6)
    box('ch_seat', (.45, .45, .03), (0, 0, .46), M_walnut(), ch)
    box('ch_back', (.45, .03, .45), (0, .21, .72), M_walnut(), ch)
    sw = node('bulb_swing', rt, (0, 0, H - .6))
    stick('cord', (0, 0, 0), (0, 0, -4.8), .006, M_blackmatte(), sw, 4)
    lathe('shade', [(.02, 0), (.25, -.15), (.3, -.2)], (0, 0, -4.8), mat('AF_Shade', 0x3a4a3a, .5, .5), sw, 20, close_top=False, close_bot=False)
    bulb = node('bulb', sw, (0, 0, -4.95)); sphere('bulb_s', .06, (0, 0, 0), glow('AF_Bulb', 0xffd8a0, 400), bulb, 10, 6)
    # light shafts (soft beams) + dust motes
    beams = node('beams', rt)
    shaft = mat('AF_Shaft', 0xfff4dc, 0, .5, alpha=.05, emit=0xfff4dc, emit_s=.6)
    for k, (x, y) in enumerate(((-4, -3.5), (-2, -3.5), (5, 3.5), (6.5, 3.5))):
        box(f'shaft{k}', (1.6, 6.0, .1), (x + 1.0, y, H / 2 - .1), shaft, beams, rot=(0, .25, 0)) if False else None
    motes = []
    for q in range(30):
        m = node(f'mote{q}', rt, (rr.uniform(-5, 7), rr.uniform(-5, 5), rr.uniform(1, 6)))
        sphere(f'mote{q}_s', .01, (0, 0, 0), glow('AF_Mote', 0xfff0d0, 3), m, 4, 3); motes.append(m)
    lights = node('lights', rt)
    for k, x in enumerate((-7, 0, 7)):
        box(f'wl{k}', (.6, .2, .1), (x, -Y1 + .25, 4.2), glow('AF_Work', 0xe8f0ff, 25), lights)
    lights.scale = OFF; bulb.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bulb, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (.65, OFF), (.75, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(sw, 'swing', 'rotation_euler', [(t, (.06 * math.sin(t * 2 * PI / 2.0), .03 * math.sin(t * 2 * PI / 2.0 + 1), 0)) for t in [i / 10 for i in range(41)]])
    clip(hook, 'crane', 'location', [(0, (2.0, .6, 3.0)), (.5, (2.0, .6, 3.0)), (3.0, (2.0, .6, 1.2)), (D_, (2.0, .6, 1.25))])
    for q, m in enumerate(motes):
        x, y, z = m.location; dx, dz = rr.uniform(-.4, .4), rr.uniform(-.3, .3)
        clip(m, 'dust', 'location', [(0, (x, y, z)), (D_, (x + dx, y + rr.uniform(-.2, .2), z + dz))], linear=True)
    return rt

def panel_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(236, 240, 242))
    for q in range(0, W, 32): d.rectangle([q, 0, q + 3, H_], fill=(208, 214, 218)); d.rectangle([q + 14, 0, q + 16, H_], fill=(220, 226, 230))

def temp_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 14, 20))
    d.text((W - 20, H_ / 2 - 6), '-23.5℃', font=ImageFont.truetype(FK, 72), fill=(255, 60, 60), anchor='rm')
    d.text((20, H_ - 22), 'SET -25.0', font=ImageFont.truetype(FK, 22), fill=(120, 255, 140), anchor='lm')

def cold_storage(rt):
    X0, X1, Y0, Y1, H = -5, 5, -4, 4, 4.0
    rr = random.Random(1801)
    uv_box(box('floor', (10, 8, .04), (0, 0, -.02), mat('CS_Floor', 0x8a9298, .1, .3, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', coat=.8), rt), 2.0)
    pm = mat('CS_Panel', 0xffffff, .1, .45, tex=_tex('cs_panel.jpg', (512, 512), panel_fn))
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(3.5, 6.5, 0, 3.0)])):
        wall(nm, a, b, rt, op, z1=H, m=pm, t=.2)
    for o in list(rt.children):
        if o.name.startswith('w_') and o.type == 'MESH': uv_box(o, 2.0)
    uv_box(box('ceiling', (10, 8, .1), (0, 0, H + .05), pm, rt), 2.0)
    for q in range(4): box(f'kick{q}', (10 if q < 2 else .02, .02 if q < 2 else 8, .35), ((0, 0, X0 + .11, X1 - .11)[q], (Y0 + .11, Y1 - .11, 0, 0)[q], .175), M_satin(), rt)
    # sliding door + strip curtain
    dr = node('freezer_door', rt, (0, Y0 - .2, 0))
    rbox('door_slab', (3.2, .18, 3.1), (0, 0, 1.55), mat('CS_Door', 0xe8ecee, .2, .4), dr, .03)
    stick('door_handle', (1.3, -.12, 1.0), (1.3, -.12, 1.6), .025, M_satin(), dr, 8)
    box('door_track', (7.0, .15, .15), (1.5, Y0 - .25, 3.2), M_satin(), rt)
    sign('door_sign', ['냉동실 · -25℃', '장시간 작업 금지'], 1.4, .45, (0, -.1, 2.2), (30, 80, 160), (255, 255, 255), dr, res=(700, 225), emit=0)
    strips = mat('CS_Strip', 0xd8ecf0, 0, .1, alpha=.4, double=True)
    for q in range(12): box(f'strip{q}', (.24, .01, 2.95), (-1.38 + q * .25, Y0 + .12, 1.5), strips, rt, rot=(0, 0, rr.uniform(-.05, .05)))
    # racks with frosted boxes
    frame = mat('CS_Rack', 0x2a5aa8, .5, .4); beam = mat('CS_Beam', 0xe86a1a, .4, .4)
    frost = mat('CS_Frost', 0xe8f4f8, 0, .7, ntex='concrete_nrm.jpg', nstr=.6)
    for r_, y in enumerate((Y1 - .6, -.4)):
        for q in range(4):
            x = -4.0 + q * 1.8
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'rk{r_}{q}{sx}{sy}', (x + sx * .85, y + sy * .45, 0), (x + sx * .85, y + sy * .45, 3.4), .035, frame, rt, 4)
            for lv in range(3):
                z = .1 + lv * 1.15
                for sy in (-1, 1): box(f'bm{r_}{q}{lv}{sy}', (1.7, .06, .1), (x, y + sy * .45, z), beam, rt)
                for b in range(rr.randint(2, 4)):
                    bh = rr.uniform(.3, .6)
                    rbox(f'bx{r_}{q}{lv}{b}', (.5, .7, bh), (x - .55 + b * .55, y, z + .06 + bh / 2), mat(f'CS_Box{b % 2}', (0xb89a6a, 0xe8e8e4)[b % 2], 0, .7), rt, .01)
                    box(f'bxf{r_}{q}{lv}{b}', (.52, .72, .02), (x - .55 + b * .55, y, z + .06 + bh + .01), frost, rt)
    # hanging fish on a rail
    stick('fish_rail', (-4.5, -2.6, 3.3), (2.0, -2.6, 3.3), .03, M_satin(), rt, 6)
    fish = mat('CS_Fish', 0x8a9aa8, .6, .3, coat=.6)
    for q in range(9):
        x = -4.2 + q * .7
        stick(f'fhook{q}', (x, -2.6, 3.3), (x, -2.6, 2.9), .006, M_satin(), rt, 4)
        sphere(f'fish{q}', .12, (x, -2.6, 2.45), fish, rt, 14, 10, scale=(.42, .16, 3.0))
        for sx in (-1, 1): box(f'fish{q}_tail{sx}', (.03, .012, .16), (x + sx * .04, -2.6, 2.04), fish, rt, rot=(0, sx * .5, 0))
        sphere(f'fish{q}_eye', .012, (x, -2.66, 2.76), M_blackmatte(), rt, 6, 4)
        box(f'fish{q}_frost', (.08, .002, .5), (x, -2.62, 2.45), frost, rt)
    # evaporators + fans
    fans = []
    for k, x in enumerate((-2.5, 2.5)):
        uv_box(box(f'evap{k}', (2.0, .8, .6), (x, Y1 - .6, H - .45), mat('CS_Evap', 0xd8dcdc, .4, .4), rt), 1.0)
        box(f'evap{k}_frost', (2.02, .82, .04), (x, Y1 - .6, H - .77), frost, rt)
        for q in range(2):
            fg = node(f'fan{k}{q}', rt, (x - .5 + q, Y1 - 1.01, H - .45), (PI / 2, 0, 0))
            for b in range(4): box(f'fan{k}{q}_b{b}', (.32, .1, .01), (0, 0, 0), M_satin(), fg, rot=(0, .3, b * PI / 2))
            torus(f'fan{k}{q}_ring', .22, .015, (x - .5 + q, Y1 - 1.0, H - .45), M_satin(), rt, 20, 4, rot=(PI / 2, 0, 0))
            fans.append(fg)
    plane_uv('temp', .5, .22, (X0 + .11, -2.5, 1.6), mat('CS_Temp', 0xffffff, 0, .3, tex=_tex('cs_temp.jpg', (400, 176), temp_fn), emit=0xffffff, emit_s=1.4, emit_tex=True), rt, rot=(0, 0, PI / 2))
    sign('cs_sign', ['KURO 냉동창고 2호'], 1.8, .3, (0, Y1 - .11, 3.3), (30, 80, 160), (255, 255, 255), rt, res=(900, 150), emit=0)
    rbox('pallet_jack', (.6, 1.1, .1), (3.6, -2.6, .05), mat('CS_Jack', 0xe8c020, .3, .5), rt, .01)
    stick('pj_handle', (3.6, -2.0, .1), (3.6, -1.7, 1.1), .02, M_blackmatte(), rt, 6)
    # floor fog
    fogs = []
    fogm = mat('CS_Fog2', 0xeef6fa, 0, .9, alpha=.03)
    for q in range(10):
        f = node(f'fog{q}', rt, (rr.uniform(-4, 4), rr.uniform(-3.5, 3), .1))
        sphere(f'fog{q}_s', .7, (0, 0, 0), fogm, f, 16, 8, scale=(1.4, 1, .15)); fogs.append(f)
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-2, 1.5): box(f'cl{x}{y}', (1.2, .15, .06), (x, y, H - .04), glow('CS_Tube', 0xe8f4ff, 16), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(dr, 'door', 'location', [(0, (0, Y0 - .2, 0)), (.5, (0, Y0 - .2, 0)), (2.5, (3.3, Y0 - .2, 0)), (D_, (3.3, Y0 - .2, 0))])
    for k, fg in enumerate(fans):
        clip(fg, 'fans', 'rotation_euler', [(0, (PI / 2, 0, 0)), (D_, (PI / 2, 2 * PI * 6 * (1 if k % 2 else -1), 0))], linear=True)
    for q, f in enumerate(fogs):
        x, y, z = f.location
        clip(f, 'fog', 'location', [(0, (x, y, z)), (D_, (x + rr.uniform(.3, .8), y + rr.uniform(-.3, .3), z))], linear=True)
    return rt

for f in (factory, cold_storage): f.keep_origin = True
ASSETS = {'ka_set_abandoned_factory': factory, 'ka_set_cold_storage': cold_storage}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
