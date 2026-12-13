"""Batch 36: historic set pieces for idea-history beats: Greek stoa, medieval scriptorium, fireplace study, Joseon seowon maru,
scroll library rack, ancient market stall, throne on a dais, Gutenberg printing press, sundial.  run: python3 a_historic.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_buildings import T, hanok_roof
from a_meta2 import M_paper, M_brass, M_wood, M_dark_wood, M_glow

def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
MARBLE = lambda: mat('Marble', 0xffffff, 0, .35, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg')
def column(name, x, y, z0, H, r, m, parent, n=24):
    lathe(f'{name}_shaft', [(r * 1.0, 0), (r * 1.0, .02), (r * .96, H * .5), (r * .86, H - .02), (r * .86, H)], (x, y, z0), m, parent, n)
    for k in range(n // 2):   # flutes as thin dark-ish strips
        a = 2 * math.pi * k / (n // 2)
        box(f'{name}_flute{k}', (.012, .006, H * .9), (x + math.cos(a) * r * .93, y + math.sin(a) * r * .93, z0 + H * .48), mat('Flute', 0xd8d4cc, 0, .5), parent, rot=(0, 0, a + math.pi / 2))
    lathe(f'{name}_echinus', [(r * .86, 0), (r * 1.25, .08), (r * 1.25, .1)], (x, y, z0 + H), m, parent, n)
    box(f'{name}_abacus', (r * 2.7, r * 2.7, .07), (x, y, z0 + H + .135), m, parent, bev=.008)
    lathe(f'{name}_base', [(r * 1.25, 0), (r * 1.25, .06), (r * 1.05, .1)], (x, y, z0 - .1), m, parent, n)

# ------------------------------------------------------------ Greek stoa (colonnade walkway)
def stoa(rt):
    m = MARBLE(); W = 7.0
    for k in range(3): box(f'step{k}', (W + .6 - k * .3, 3.2 - k * .3, .15), (0, 0, .075 + k * .15), m, rt, bev=.01)
    z0 = .55; H = 3.0
    for k in range(7): column(f'col{k}', -W / 2 + .4 + k * (W - .8) / 6, -1.1, z0, H, .2, m, rt)
    box('back_wall', (W, .3, H + .2), (0, 1.2, z0 + (H + .2) / 2), T('stucco_sand'), rt)
    box('mural', (W * .8, .02, 1.2), (0, 1.04, z0 + 1.6), mat('Mural', 0xb0503a, 0, .8), rt)
    for k in range(5): box(f'mural_band{k}', (W * .78, .022, .04), (0, 1.035, z0 + 1.1 + k * .25), mat('MuralBand', 0x2a3a5a, 0, .8), rt)
    zt = z0 + H + .17
    box('architrave', (W + .4, 2.9, .35), (0, .1, zt + .175), m, rt, bev=.01)
    for k in range(18): box(f'triglyph{k}', (.12, .03, .3), (-W / 2 + .2 + k * W / 17, -1.36, zt + .55), mat('Triglyph', 0x4a5a7a, 0, .6), rt)
    box('frieze', (W + .4, 2.9, .4), (0, .1, zt + .55), m, rt)
    box('cornice', (W + .7, 3.2, .1), (0, .1, zt + .8), m, rt, bev=.01)
    pts = [(-(W + .7) / 2, 0), ((W + .7) / 2, 0), (0, .6)]
    roof = extrude_shape('roof_pediment', [(-1.6, 0), (1.6, 0), (0, .55)], W + .7, T('giwa', 0xb85a3a), rt)
    roof.location = (0, .1, zt + .85); roof.rotation_euler = (0, 0, math.pi / 2)

# ------------------------------------------------------------ medieval scriptorium desk ('write': quill moves, candle flickers)
def scriptorium(rt):
    w = M_dark_wood()
    box('desk_base', (.9, .6, .7), (0, .05, .35), w, rt, bev=.01)
    slope = node('slope', rt, (0, -.1, .72), (.35, 0, 0))
    box('slope_board', (.95, .62, .03), (0, 0, 0), w, slope, bev=.006)
    box('ledge', (.95, .03, .04), (0, -.31, .03), w, slope)
    page = box('manuscript', (.6, .42, .004), (0, .02, .017), mat('Vellum', 0xe9dcb8, 0, .85), slope)
    for k in range(9): box(f'line{k}', (.24 if k != 3 else .16, .006, .0015), (-.15 if k < 9 else .15, .15 - k * .03, .02), mat('Ink', 0x221a14, 0, .6), slope)
    for k in range(9): box(f'line_r{k}', (.24, .006, .0015), (.15, .15 - k * .03, .02), mat('Ink', 0x221a14, 0, .6), slope)
    box('initial', (.05, .05, .002), (-.25, .16, .021), mat('Illumination', 0xc82a2a, 0, .4), slope)
    box('initial_gold', (.03, .03, .002), (-.25, .16, .023), M_brass(), slope)
    q = node('quill', slope, (.1, -.02, .04), (0, 0, .5))
    tube('quill_shaft', [Vector((0, 0, 0)), Vector((0, .1, .06)), Vector((0, .25, .18))], .003, mat('QuillShaft', 0xf0ead8, 0, .5), q, 6)
    sphere('quill_vane', .07, (0, .19, .13), mat('Feather', 0xf4f0e6, 0, .7), q, 16, 8, (.12, 1.0, .25))
    clip(q, 'write', 'location', cyck(1.2, [(.1, -.02, .04), (.05, -.02, .04), (0, -.04, .045), (-.05, -.04, .04)]))
    lathe('inkpot', [(.03, 0), (.035, .04), (.015, .05), (.015, .06), (.0, .06)], (.38, .22, .73), mat('InkPot', 0x1a1a22, 0, .2, coat=1), rt, 20)
    lathe('candle_holder', [(.05, 0), (.05, .01), (.012, .02), (.012, .05), (.025, .055), (.025, .06)], (-.38, .25, .7), M_brass(), rt, 20)
    cyl('candle', .018, .16, (-.38, .25, .76), mat('Wax', 0xf2ead2, 0, .6), rt, 16)
    fl = sphere('flame', .012, (-.38, .25, .94), M_glow('Flame', 0xffb040, 8), rt, 12, 8, (1, 1, 2.2))
    clip(fl, 'write', 'scale', cyck(.4, [(1, 1, 2.2), (.85, .85, 2.6), (1.1, 1.1, 2.0)]))
    sphere('glow', .12, (-.38, .25, .94), mat('Glow', 0xffa040, 0, 1, emit=0xffa040, emit_s=.6, alpha=.12), rt, 16, 8)
    box('stool_top', (.38, .3, .04), (0, -.6, .43), w, rt, bev=.008)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'stool_leg{sx}{sy}', (.04, .04, .41), (sx * .15, -.6 + sy * .11, .205), w, rt, rot=(sy * .06, -sx * .06, 0))
    for k in range(3): box(f'book{k}', (.22, .3, .06), (.33, .22, .73 + k * .062), mat(f'BookLeather{k}', (0x5a2a1a, 0x2a3a2a, 0x4a1a1a)[k], 0, .7), rt, bev=.005, rot=(0, 0, .1 * k))

# ------------------------------------------------------------ fireplace study corner ('burn': flames flicker)
def fireplace(rt):
    st = mat('FireStone', 0x8a857c, 0, .85); w = M_dark_wood()
    box('wall', (3.0, .2, 2.6), (0, .5, 1.3), mat('Wallpaper', 0x3a4a3a, 0, .8), rt)
    for sx in (-1, 1): box(f'surround{sx}', (.35, .35, 1.2), (sx * .625, .3, .6), st, rt, bev=.01)
    box('lintel', (1.6, .35, .45), (0, .3, .975), st, rt, bev=.01)
    box('firebox_back', (.9, .05, .75), (0, .45, .375), mat('Soot', 0x151212, 0, .95), rt)
    for sx in (-1, 1): box(f'firebox_side{sx}', (.03, .35, .75), (sx * .44, .3, .375), mat('Soot', 0x151212, 0, .95), rt)
    box('grate', (.6, .25, .02), (0, .25, .08), mat('Iron', 0x2a2a2a, .8, .5), rt)
    box('mantel', (1.9, .45, .1), (0, .25, 1.25), w, rt, bev=.01)
    box('hearth', (1.9, .6, .06), (0, -.05, .03), st, rt, bev=.01)
    for k in range(3): cyl(f'log{k}', .06, .55, (-.25 + k * .05, .22 + k * .04, .1 + (k == 2) * .08), mat('Log', 0x4a3020, 0, .9), rt, 12, rot=(0, math.pi / 2, .3 - k * .3))
    for k in range(5):
        f = node(f'flame{k}', rt, (-.2 + k * .1, .25, .14))
        cyl(f'flame_cone{k}', .06, .3 + .1 * (k % 2), (0, 0, 0), M_glow('Fire', (0xff8a20, 0xffc040)[k % 2], 6), f, 12, r2=0)
        clip(f, 'burn', 'scale', cyck(.5 + k * .07, [(1, 1, 1), (.8, .8, 1.3), (1.1, 1.1, .8)]))
    
    lathe('clock_body', [(.08, 0), (.08, .2), (.0, .3)], (0, .3, 1.3), M_brass(), rt, 20)
    cyl('clock_face', .06, .01, (0, .22, 1.42), mat('ClockFace', 0xf2ead8, 0, .5), rt, 24, rot=(math.pi / 2, 0, 0))
    for sx in (-1, 1): lathe(f'candlestick{sx}', [(.04, 0), (.015, .03), (.012, .2), (.025, .22)], (sx * .7, .3, 1.3), M_brass(), rt, 16)
    box('portrait_frame', (.8, .05, 1.0), (0, .38, 1.95), M_brass(), rt, bev=.01)
    box('portrait', (.68, .01, .88), (0, .35, 1.95), mat('PortraitDark', 0x3a2a1a, 0, .7), rt)
    sphere('portrait_head', .12, (0, .34, 2.05), mat('PortraitFace', 0xc89a72, 0, .7), rt, 16, 8, (1, .1, 1.2))
    box('rug', (1.8, 1.1, .01), (0, -.8, .005), mat('Rug', 0x7a1a1a, 0, .95), rt)
    g = node('armchair', rt, (.9, -.9, 0), (0, 0, .6))
    leather = T('leather_black', 0x5a2a1a)
    box('ac_seat', (.7, .65, .2), (0, 0, .35), leather, g, bev=.06)
    box('ac_back', (.7, .2, .55), (0, .27, .7), leather, g, bev=.06)
    for sx in (-1, 1): box(f'ac_arm{sx}', (.15, .65, .3), (sx * .35, 0, .55), leather, g, bev=.06)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'ac_leg{sx}{sy}', .025, .25, (sx * .3, sy * .27, 0), w, g, 8)

# ------------------------------------------------------------ Joseon seowon lecture hall (maru)
def seowon_maru(rt):
    w = M_dark_wood(); W, D = 4.4, 2.6
    box('foundation', (W + .3, D + .3, .45), (0, 0, .225), T('stone_gray'), rt, bev=.02)
    box('maru_floor', (W, D, .08), (0, 0, .49), T('wood_oak'), rt)
    for k in range(12): box(f'plank{k}', (.01, D, .002), (-W / 2 + (k + 1) * W / 13, 0, .531), mat('PlankGap', 0x3a2a1a, 0, .8), rt)
    for x in (-W / 2 + .1, -W / 6, W / 6, W / 2 - .1):
        for y in (-D / 2 + .1, D / 2 - .1):
            cyl(f'pillar{x:.1f}{y:.1f}', .1, 2.0, (x, y, .53), w, rt, 16)
            cyl(f'chochu{x:.1f}{y:.1f}', .16, .08, (x, y, .45), T('stone_gray'), rt, 12)
    box('back_wall', (W - .2, .08, 1.9), (0, D / 2 - .1, 1.5), mat('Hanji', 0xf2ead4, 0, .9), rt)
    for k in range(4): box(f'lattice_v{k}', (.03, .1, 1.9), (-W / 2 + .1 + (k + 1) * (W - .2) / 5, D / 2 - .1, 1.5), w, rt)
    box('beam_front', (W + .2, .2, .25), (0, -D / 2 + .1, 2.6), w, rt)
    box('beam_back', (W + .2, .2, .25), (0, D / 2 - .1, 2.6), w, rt)
    box('dancheong', (W + .2, .21, .08), (0, -D / 2 + .1, 2.5), mat('Dancheong', 0x2f8a6a, 0, .6), rt)
    hanok_roof('roof', W + 1.6, D + 1.6, 2.72, 1.2, .5, T('giwa'), rt)
    box('hyeonpan', (1.2, .05, .35), (0, -D / 2 + .06, 2.32), mat('Signboard', 0x2a1a12, 0, .6), rt, bev=.01)
    for k in range(3): box(f'sign_char{k}', (.18, .01, .2), (-.35 + k * .35, -D / 2 + .03, 2.32), mat('SignGold', 0xd8b050, .6, .4), rt)
    for k, x in enumerate((-1.0, 0, 1.0)):
        box(f'seoan{k}', (.6, .35, .05), (x, -.2, .78), w, rt, bev=.01)
        for sx in (-1, 1): box(f'seoan_leg{k}{sx}', (.04, .3, .22), (x + sx * .26, -.2, .64), w, rt)
        box(f'book_open{k}', (.3, .2, .01), (x, -.2, .81), M_paper(), rt)
        box(f'cushion{k}', (.5, .5, .06), (x, -.65, .56), mat('Bangseok', 0x2a4a8a, 0, .9), rt, bev=.02)
    for k in range(4): box(f'stair{k}', (.9, .3, .12), (0, -D / 2 - .3 - k * .0, .06 + k * .0), T('stone_gray'), rt) if k == 0 else None

# ------------------------------------------------------------ scroll library rack (Alexandria)
def scroll_rack(rt):
    w = M_wood(); rnd = random.Random(12)
    W, H, D = 2.0, 2.1, .45
    for sx in (-1, 1): box(f'side{sx}', (.05, D, H), (sx * W / 2, 0, H / 2), w, rt)
    box('back', (W, .03, H), (0, D / 2, H / 2), w, rt)
    cols = [0xe8d8a8, 0xdcc890, 0xf0e2b8, 0xd0b880]
    for r in range(5):
        z = .05 + r * .42; box(f'shelf{r}', (W, D, .03), (0, 0, z), w, rt)
        for c in range(4): box(f'cubby{r}{c}', (.02, D, .4), (-W / 2 + (c + 1) * W / 5, 0, z + .2), w, rt) if r < 4 else None
        if r == 4: continue
        for c in range(5):
            cx = -W / 2 + (c + .5) * W / 5
            for i in range(rnd.randint(5, 9)):
                row = i // 3; col = i % 3
                x = cx - .12 + col * .12 + rnd.uniform(-.015, .015); zz = z + .06 + row * .1
                if zz > z + .36: continue
                cyl(f'scroll{r}{c}{i}', .045, D * .85, (x, -D * .45, zz), mat(f'Scroll{i % 4}', cols[i % 4], 0, .85), rt, 14, rot=(-math.pi / 2, 0, 0))
                cyl(f'scroll_end{r}{c}{i}', .02, .02, (x, -D * .47, zz), mat('ScrollRod', 0x5a3a1a, 0, .6), rt, 10, rot=(math.pi / 2, 0, 0))
                if rnd.random() < .3: box(f'tag{r}{c}{i}', (.03, .002, .05), (x, -D * .45 - .002, zz - .05), mat('Tag', 0xc84a3a, 0, .7), rt)
    g = node('loose_scroll', rt, (.3, -.7, 0))
    cyl('ls_roll_a', .045, .4, (-.25, 0, .045), mat('Scroll0', cols[0], 0, .85), g, 14, rot=(-math.pi / 2, 0, 0))
    box('ls_sheet', (.5, .4, .003), (0, 0, .0015), mat('Papyrus', 0xe8d8a8, 0, .9), g)
    cyl('ls_roll_b', .045, .4, (.25, 0, .045), mat('Scroll0', cols[0], 0, .85), g, 14, rot=(-math.pi / 2, 0, 0))

# ------------------------------------------------------------ ancient market stall (agora)
def market_stall(rt):
    w = M_wood(); rnd = random.Random(21)
    box('counter', (1.8, .7, .8), (0, 0, .4), w, rt, bev=.01)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'pole{sx}{sy}', .035, 2.2, (sx * .95, sy * .45, 0), w, rt, 10)
    aw = node('awning', rt, (0, -.1, 2.2))
    for k in range(6):
        box(f'awning_strip{k}', (1.95 / 6, 1.3, .015), (-1.95 / 2 + (k + .5) * 1.95 / 6, 0, 0), mat(f'Awning{k % 2}', (0xc84a2a, 0xf0e2c0)[k % 2], 0, .8), aw, rot=(.2, 0, 0))
    clip(aw, 'breeze', 'rotation_euler', cyck(3, [(0, 0, 0), (.04, 0, 0)]))
    for k in range(3):
        x = -.6 + k * .6
        lathe(f'basket{k}', [(.18, 0), (.22, .12), (.21, .12), (.17, .01)], (x, -.1, .8), mat('Wicker', 0xb08850, 0, .9), rt, 20, close_top=False)
        fc = (0xe84a2a, 0x7a2a6a, 0xe8b820)[k]
        for i in range(9):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .13)
            sphere(f'fruit{k}{i}', .045 if k != 1 else .02, (x + math.cos(a) * r, -.1 + math.sin(a) * r, .9 + rnd.uniform(0, .04)), mat(f'Fruit{k}', fc, 0, .4, coat=.4), rt, 12, 8)
    for k in range(3):
        x = -.8 + k * .35
        lathe(f'amphora{k}', [(.03, 0), (.12, .15), (.14, .3), (.1, .45), (.05, .5), (.05, .58), (.07, .6)], (x, .6, 0), mat('Terracotta', 0xc0603a, 0, .8), rt, 20, close_top=False)
        for sx in (-1, 1): torus(f'amph_handle{k}{sx}', .06, .012, (x + sx * .08, .6, .5), mat('Terracotta', 0xc0603a, 0, .8), rt, 12, 6, rot=(math.pi / 2, 0, 0), arc=math.pi)
    lathe('scale_post', [(.03, 0), (.015, .02), (.01, .35)], (.7, -.15, .8), M_brass(), rt, 12)
    box('scale_beam', (.4, .01, .01), (.7, -.15, 1.15), M_brass(), rt)
    for sx in (-1, 1): lathe(f'scale_pan{sx}', [(.0, 0), (.07, .015), (.075, .02)], (.7 + sx * .19, -.15, 1.0), M_brass(), rt, 16)
    for k in range(4): cyl(f'coin{k}', .015, .003, (.45 + k * .03, -.3, .8 + k * .003), M_brass(), rt, 16)

# ------------------------------------------------------------ throne on a dais ('crown': light beam pulses)
def throne(rt):
    red = mat('Velvet', 0x8a1a2a, 0, .8); gold = M_brass()
    for k in range(3): box(f'dais{k}', (2.4 - k * .5, 1.8 - k * .4, .15), (0, 0, .075 + k * .15), MARBLE(), rt, bev=.01)
    box('carpet', (.8, 1.6, .005), (0, -.85, .0025), red, rt)
    box('carpet_step', (.8, .3, .46), (0, -.75, .0), red, rt) if False else None
    g = node('throne', rt, (0, .2, .45))
    box('seat', (.8, .65, .15), (0, 0, .4), red, g, bev=.03)
    box('seat_base', (.85, .7, .35), (0, 0, .17), gold, g, bev=.02)
    box('back', (.8, .12, 1.3), (0, .3, 1.1), red, g, bev=.03)
    box('back_frame', (.92, .1, 1.42), (0, .34, 1.1), gold, g, bev=.02)
    extrude_shape('crest', [(-.46, 0), (.46, 0), (.3, .25), (0, .4), (-.3, .25)], .1, gold, g, bev=.01).location = (0, .34, 1.8)
    sphere('crest_gem', .06, (0, .28, 2.0), mat('Ruby', 0xc81a3a, 0, .05, transm=.5, coat=1), g, 16, 10)
    for sx in (-1, 1):
        box(f'arm{sx}', (.12, .6, .1), (sx * .46, -.02, .72), gold, g, bev=.02)
        cyl(f'arm_post{sx}', .04, .3, (sx * .46, -.28, .45), gold, g, 12)
        sphere(f'arm_knob{sx}', .06, (sx * .46, -.32, .78), gold, g, 16, 10)
        for sy in (-1, 1): lathe(f'foot{sx}{sy}', [(.06, 0), (.04, .05), (.05, .1)], (sx * .38, sy * .3, -.1), gold, g, 12)
    beam = cyl('crown_beam', .6, 3.0, (0, .2, .45), mat('Beam', 0xfff0c0, 0, 1, emit=0xfff0c0, emit_s=1.5, alpha=.08), rt, 32, r2=.3)
    clip(beam, 'crown', 'scale', cyck(3, [(1, 1, 1), (1.15, 1.15, 1)]))
    for sx in (-1, 1):
        cyl(f'banner_pole{sx}', .02, 3.0, (sx * 1.4, .6, 0), gold, rt, 10)
        box(f'banner{sx}', (.5, .02, 1.4), (sx * 1.4, .6, 2.1), red, rt)
        sphere(f'banner_emblem{sx}', .12, (sx * 1.4, .585, 2.2), gold, rt, 16, 8, (1, .1, 1))

# ------------------------------------------------------------ Gutenberg printing press ('press': screw turns, platen drops, sheet slides out)
def printing_press(rt):
    w = M_dark_wood(); ir = mat('Iron', 0x3a3a3c, .8, .45)
    for sx in (-1, 1):
        box(f'upright{sx}', (.15, .15, 2.1), (sx * .45, 0, 1.05), w, rt, bev=.01)
        for sy in (-1, 1): box(f'brace{sx}{sy}', (.1, .5, .1), (sx * .45, sy * .3, .05), w, rt)
    box('head_beam', (1.1, .25, .25), (0, 0, 2.0), w, rt, bev=.01)
    box('mid_beam', (1.05, .2, .15), (0, 0, 1.45), w, rt)
    box('bed_rails', (.8, 1.6, .08), (0, -.3, .85), w, rt)
    box('bed', (.7, .6, .06), (0, 0, .92), ir, rt)
    box('type_forme', (.5, .4, .03), (0, 0, .965), mat('Type', 0x2a2a2a, .7, .4), rt)
    for k in range(12): box(f'type_row{k}', (.46, .012, .004), (0, -.18 + k * .033, .982), mat('TypeShine', 0x6a6a6a, .9, .3), rt)
    sc = node('screw', rt, (0, 0, 1.35))
    cyl('screw_shaft', .05, .55, (0, 0, 0), ir, sc, 16)
    for k in range(8): torus(f'thread{k}', .052, .008, (0, 0, .05 + k * .06), ir, sc, 16, 6)
    bar = node('bar', sc, (0, 0, .12))
    cyl('bar_rod', .02, .9, (0, 0, 0), ir, bar, 10, rot=(0, math.pi / 2, 0)); bar.location = (-.45, 0, .12)
    sphere('bar_knob', .04, (.92, 0, 0), w, bar, 12, 8)
    pl = node('platen', rt, (0, 0, 1.25))
    box('platen_board', (.55, .45, .08), (0, 0, 0), w, pl, bev=.01)
    box('platen_iron', (.5, .4, .02), (0, 0, -.05), ir, pl)
    sh = node('sheet', rt, (0, 0, .985))
    box('sheet_paper', (.5, .4, .002), (0, 0, .001), M_paper(), sh)
    for k in range(10): box(f'printed{k}', (.42, .008, .0006), (0, -.16 + k * .035, .0025), mat('PrintInk', 0x111111, 0, .6), sh)
    clip(sc, 'press', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 1.6)), (1.6, (0, 0, 1.6)), (2.4, (0, 0, 0))])
    clip(pl, 'press', 'location', [(0, (0, 0, 1.25)), (1.0, (0, 0, 1.04)), (1.6, (0, 0, 1.04)), (2.4, (0, 0, 1.25))])
    clip(sh, 'press', 'location', [(0, (0, 0, .985)), (2.4, (0, 0, .985)), (3.2, (0, -.9, .985))])
    for k in range(4): box(f'drying{k}', (.5, .002, .4), (-.6 + k * .4, .7, 1.7), M_paper(), rt)
    tube('drying_line', [Vector((-1.0, .7, 1.92)), Vector((1.0, .7, 1.92))], .004, mat('Rope', 0xc8a868, 0, .9), rt, 6)
    for k in range(2): lathe(f'ink_ball{k}', [(.0, 0), (.08, .02), (.08, .06), (.02, .08), (.02, .25), (.03, .26)], (.7 + k * .12, -.6, .85), mat('InkBall', 0x3a2a1a, 0, .8), rt, 16)

# ------------------------------------------------------------ sundial ('day': gnomon shadow sweeps)
def sundial(rt):
    st = T('stone_gray')
    lathe('pedestal', [(.3, 0), (.3, .1), (.15, .15), (.12, .9), (.25, .95), (.25, 1.0)], (0, 0, 0), st, rt, 32)
    cyl('dial', .38, .04, (0, 0, 1.0), M_brass(), rt, 48)
    for k in range(12):
        a = math.pi * k / 11
        box(f'hour{k}', (.006, .07, .002), (math.cos(a) * .3, math.sin(a) * .3 - .0, 1.041), mat('Engrave', 0x3a2a10, 0, .5), rt, rot=(0, 0, a + math.pi / 2))
    torus('ring', .36, .006, (0, 0, 1.04), mat('Engrave', 0x3a2a10, 0, .5), rt, 48, 4)
    gn = extrude_shape('gnomon_plate', [(-.15, 0), (.15, 0), (-.15, .22)], .012, M_brass(), rt)
    gn.location = (0, 0, 1.04); gn.rotation_euler = (0, 0, math.pi / 2)
    sh = node('shadow', rt, (0, 0, 1.0415))
    extrude_shape('shadow_mesh', [(-.006, 0), (.006, 0), (.002, .33), (-.002, .33)], .001, mat('Shadow', 0x111111, 0, 1, alpha=.55), sh).rotation_euler = (-math.pi / 2, 0, 0)
    clip(sh, 'day', 'rotation_euler', [(0, (0, 0, 1.4)), (6, (0, 0, -1.4))])
    sh.rotation_euler = (0, 0, .4)

ASSETS = {'ka_stoa': stoa, 'ka_scriptorium': scriptorium, 'ka_fireplace': fireplace, 'ka_seowon_maru': seowon_maru, 'ka_scroll_rack': scroll_rack,
          'ka_market_stall': market_stall, 'ka_throne': throne, 'ka_printing_press': printing_press, 'ka_sundial': sundial}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
