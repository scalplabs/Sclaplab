"""Sets: a cat cafe, and a painting atelier.
ka_set_catcafe: KURO 고양이 카페 (9 x 7 m): six cats (sitting, loaf and lying poses, several coat colours), a tall
  cat tower with sisal posts and a cubby, wall shelves and a wall bridge, floor cushions and a sofa, low tables,
  a counter with drinks menu, toys and a rules sign.  Clips: 'illuminate', 'tail' (every tail sways), 'jump' (the
  orange cat leaps from the floor to a wall shelf), 'nap' (the lying cat breathes and flicks an ear).
ka_set_atelier: KURO 아틀리에 painting studio (8 x 6 m): a tall north window, three easels with canvases, a plaster
  bust on a stand, a still-life table (vase, fruit, drape), a paint cart with palette, tubes and brush jars, stacked
  canvases, stools and a drop cloth.  Clips: 'illuminate', 'paint' (a brush strokes and the canvas fills in),
  'blind' (the window blind lowers).
All names fictional (KURO).  run: python3 a_set_catcafe_atelier.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont, ImageFilter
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

def cat(name, parent, loc, rz, col, pose='sit', stripe=None):
    """pose: sit, loaf, lie.  Origin on the floor under the chest; faces -y."""
    g = node(name, parent, loc, (0, 0, rz))
    fur = mat(f'CC_Fur{col:06x}', col, 0, .85)
    eye = mat('CC_Eye', 0xc8b030, 0, .1, coat=1); nose = mat('CC_Nose', 0xd88a90, 0, .4)
    if pose == 'sit':
        sphere(f'{name}_body', .13, (0, .05, .14), fur, g, 20, 12, scale=(1, 1.1, 1.25))
        sphere(f'{name}_haunch', .12, (0, .12, .09), fur, g, 16, 10, scale=(1.15, 1, .8))
        hz, hy = .34, -.04
        for sx in (-1, 1): cyl(f'{name}_leg{sx}', .025, .14, (sx * .05, -.06, .07), fur, g, 8)
    elif pose == 'loaf':
        sphere(f'{name}_body', .14, (0, .05, .1), fur, g, 20, 12, scale=(1, 1.5, .75)); hz, hy = .2, -.15
    else:
        sphere(f'{name}_body', .14, (0, .05, .08), fur, g, 20, 12, scale=(1.6, 1.0, .6)); hz, hy = .12, -.05
    head = node(f'{name}_headn', g, (0 if pose != 'lie' else -.25, hy, hz))
    sphere(f'{name}_head', .085, (0, 0, 0), fur, head, 18, 12, scale=(1.1, 1, .95))
    sphere(f'{name}_muzzle', .04, (0, -.07, -.02), fur, head, 12, 8, scale=(1.2, .8, .8))
    ears = []
    for sx in (-1, 1):
        e = node(f'{name}_earn{sx}', head, (sx * .05, .0, .07))
        cyl(f'{name}_ear{sx}', .03, .06, (0, 0, .02), fur, e, 6, r2=.002); ears.append(e)
        sphere(f'{name}_eye{sx}', .014, (sx * .032, -.075, .015), eye, head, 10, 6)
    sphere(f'{name}_nose', .008, (0, -.105, -.01), nose, head, 8, 6)
    tail = node(f'{name}_tail', g, (0, .2 if pose != 'lie' else .05, .05), (0, 0, 0))
    pts = [(0, 0, 0)]; 
    for k in range(1, 7):
        t = k / 6
        pts.append((.18 * math.sin(t * 1.4), .05 + .22 * t if pose != 'lie' else .2 * t + .1 * t, .02 * math.sin(t * 3)) if pose != 'lie' else (.3 * t, .15 * t, 0))
    for k in range(6): stick(f'{name}_t{k}', pts[k], pts[k + 1], .022 - k * .002, fur, tail, 8)
    if stripe is not None:
        sm = mat(f'CC_Stripe{stripe:06x}', stripe, 0, .85)
        for k in range(3): torus(f'{name}_str{k}', .1, .012, (0, -.02 + k * .06, .2 if pose == 'sit' else .12), sm, g, 16, 4, rot=(PI / 2, 0, 0), arc=PI, a0=0)
    return g, tail, head, ears

def tower(name, parent, loc):
    g = node(name, parent, loc)
    sisal = mat('CC_Sisal', 0xc8a870, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.5)
    plush = mat('CC_Plush', 0xe8dcc8, 0, .95)
    for k, (x, y, h) in enumerate(((-.3, -.2, 1.0), (.3, .2, 1.7), (-.2, .3, 2.2), (.35, -.25, .6))):
        cyl(f'{name}_post{k}', .06, h, (x, y, h / 2), sisal, g, 12)
    for k, (x, y, z, w) in enumerate(((0, 0, .02, .9), (-.3, -.2, 1.0, .55), (.3, .2, 1.7, .5), (-.2, .3, 2.2, .45), (.35, -.25, .6, .4))):
        rbox(f'{name}_plat{k}', (w, w, .05), (x, y, z + .025), plush, g, .02)
    rbox(f'{name}_cubby', (.45, .45, .4), (.15, .1, .25), plush, g, .05)
    torus(f'{name}_hole', .12, .015, (.15, -.126, .25), mat('CC_Plush2', 0xb89a78, 0, .95), g, 16, 6, rot=(PI / 2, 0, 0))
    return g

def catcafe(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 2.9
    box('floor', (9, 7, .04), (0, 0, -.02), mat('CC_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4), rt); uv_box(rt.children[-1], 1.6)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('CC_Ceil', 0xfaf6f0, 0, .8), rt)
    wm = mat('CC_Wall', 0xf4ece0, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(2.5, 5.0, .9, 2.4)]), ('w_front', (X0, Y0), (X1, Y0), [(7.0, 8.4, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('window_glass', (.02, 2.5, 1.5), (X1, -.25, 1.65), mat('CC_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.25, double=True), rt)
    tower('tower', rt, (-3.6, 2.6, 0))
    shelf_m = mat('CC_Shelf', 0xd8b890, 0, .5)
    shelves = [(-1.5, 1.4), (-.6, 1.8), (.3, 2.2), (1.2, 1.8), (2.1, 1.4)]
    for k, (x, z) in enumerate(shelves):
        rbox(f'wshelf{k}', (.6, .3, .04), (x, Y1 - .2, z), shelf_m, rt, .01)
        for sx in (-1, 1): box(f'wshelf{k}_br{sx}', (.03, .25, .1), (x + sx * .25, Y1 - .2, z - .07), shelf_m, rt)
    for q in range(8): box(f'bridge{q}', (.1, .3, .03), (2.55 + q * .12, Y1 - .2, 1.35 - .02 * math.sin(q / 7 * PI)), shelf_m, rt)
    # sofa, cushions, low tables
    sofa = node('sofa', rt, (1.5, -2.6, 0))
    sm = mat('CC_Sofa', 0x9ab0a0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1)
    rbox('sofa_seat', (2.2, .8, .4), (0, 0, .25), sm, sofa, .08); rbox('sofa_back', (2.2, .2, .55), (0, -.32, .6), sm, sofa, .08)
    for sx in (-1, 1): rbox(f'sofa_arm{sx}', (.2, .8, .55), (sx * 1.0, 0, .35), sm, sofa, .08)
    cush = [0xf0c0a0, 0xa0c0e0, 0xf0e0a0, 0xc0a0d0]
    for q, (x, y) in enumerate(((-2.0, -1.4), (-1.0, -.4), (0, -1.2), (2.6, .2))):
        rbox(f'cushion{q}', (.6, .6, .12), (x, y, .06), mat(f'CC_Cush{q}', cush[q], 0, .9), rt, .05)
    for q, (x, y) in enumerate(((-1.5, -.9), (1.5, -1.4), (2.8, -.6))):
        cyl(f'ltable{q}', .4, .04, (x, y, .4), mat('CC_Table', 0xf0e6d8, 0, .4), rt, 24); cyl(f'ltable{q}_p', .04, .38, (x, y, .19), M_walnut(), rt, 8)
        cyl(f'cup{q}', .04, .09, (x + .1, y, .47), mat('CC_Cup', 0xffffff, 0, .3), rt, 12)
    # counter and signs
    box('counter', (2.0, .6, 1.0), (-3.0, -2.9, .5), mat('CC_Counter', 0xd8b890, 0, .5), rt)
    box('counter_top', (2.1, .7, .04), (-3.0, -2.9, 1.02), mat('CC_CTop', 0xffffff, 0, .3), rt)
    sign('cc_menu', ['음료 1잔 포함 입장', '아메리카노 · 라떼 · 에이드  9,000'], 2.0, .5, (-3.0, Y0 + .07, 2.1), (255, 250, 240), (120, 80, 50), rt, rot=(0, 0, PI), res=(900, 220), emit=0)
    sign('cc_rules', ['고양이 약속', '안아 올리지 않기 · 자는 고양이 깨우지 않기 · 간식 금지'], 2.6, .5, (X0 + .07, -.6, 1.7), (255, 250, 240), (120, 80, 50), rt, rot=(0, 0, PI / 2), res=(1100, 200), emit=0)
    sign('cc_name', ['KURO 고양이 카페'], 2.4, .45, (0, Y1 - .07, 2.55), (120, 80, 50), (255, 250, 240), rt, res=(900, 160), emit=1)
    # toys
    stick('wand', (-.5, -1.6, .02), (.1, -1.2, .4), .006, M_walnut(), rt, 4)
    stick('wand_str', (.1, -1.2, .4), (.25, -1.3, .1), .002, M_blackmatte(), rt, 4)
    sphere('feather', .03, (.25, -1.3, .08), mat('CC_Feather', 0xf06a9a, 0, .9), rt, 8, 6, scale=(1, 2.5, 1))
    for q in range(3): sphere(f'toy_ball{q}', .03, (-.8 + q * .5, .4 + q * .2, .03), mat(f'CC_Toy{q}', (0xf04848, 0x4890e8, 0xf8d840)[q], 0, .4), rt, 10, 6)
    # cats
    cats = [('cat_orange', (-.8, .6, 0), .4, 0xd88a40, 'sit', 0xb86a28), ('cat_white', (-3.6 - .3, 2.6 - .2, 1.05), .6, 0xf4f2ee, 'loaf', None),
            ('cat_black', (.3, Y1 - .2, 2.24), 0, 0x1c1c20, 'loaf', None), ('cat_gray', (1.6, -2.6, .47), -.3, 0x8a8e94, 'lie', None),
            ('cat_tabby', (2.6, .2, .12), 2.4, 0xa08868, 'sit', 0x6a5440), ('cat_calico', (-1.0, -.4, .12), -.6, 0xf0e8dc, 'lie', 0xd88a40)]
    tails = []; nap = None; jumper = None
    for nm, loc, rz, col, pose, st in cats:
        g, tl, hd, ears = cat(nm, rt, loc, rz, col, pose, None)
        if st is not None:
            sphere(f'{nm}_patch', .07, (.03, .06, .2 if pose == 'sit' else .12), mat(f'CC_Patch{st:06x}', st, 0, .85), g, 12, 8, scale=(1.2, 1.4, .6))
        tails.append(tl)
        if nm == 'cat_gray': nap = (g, ears[0])
        if nm == 'cat_orange': jumper = g
    lights = node('lights', rt)
    for x in (-2.5, 0, 2.5):
        for y in (-1.5, 1.5):
            stick(f'pend_cord{x}{y}', (x, y, H), (x, y, H - .6), .004, M_blackmatte(), rt, 4)
            cyl(f'pendant{x}{y}', .16, .14, (x, y, H - .65), glow('CC_Pend', 0xffd8a8, 9), lights, 16, r2=.06)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, tl in enumerate(tails):
        ph = k * .9
        clip(tl, 'tail', 'rotation_euler', [(t, (0, .15 * math.sin(t * 2 + ph), .35 * math.sin(t * 2.6 + ph))) for t in [i / 4 for i in range(17)]])
    p0 = tuple(jumper.location); p1 = (-1.5, Y1 - .2, 1.42)
    ks = []
    for i in range(17):
        t = i / 4; u = min(1, max(0, (t - .6) / 1.0)); s_ = u * u * (3 - 2 * u)
        ks.append((t, (p0[0] + (p1[0] - p0[0]) * s_, p0[1] + (p1[1] - p0[1]) * s_, p0[2] + (p1[2] - p0[2]) * s_ + 1.0 * math.sin(PI * u))))
    clip(jumper, 'jump', 'location', ks)
    clip(jumper, 'jump', 'rotation_euler', [(0, (0, 0, .4)), (.6, (0, 0, .4)), (1.0, (-.4, 0, .4 + 2.4)), (1.6, (0, 0, .4 + 3.0)), (D_, (0, 0, .4 + 3.0))])
    g, ear = nap
    clip(g, 'nap', 'scale', [(t, (1, 1, 1 + .03 * math.sin(t * 3))) for t in [i / 4 for i in range(17)]])
    clip(ear, 'nap', 'rotation_euler', [(0, (0, 0, 0)), (1.8, (0, 0, 0)), (1.9, (.4, 0, 0)), (2.1, (0, 0, 0)), (D_, (0, 0, 0))])
    return rt

def painting_tex(seed, done):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(seed)
        d.rectangle([0, 0, W, H_], fill=(244, 240, 230))
        if seed == 0 and not done:
            for k in range(6): d.line([(r.randint(0, W), r.randint(0, H_)), (r.randint(0, W), r.randint(0, H_))], fill=(140, 130, 120), width=2)
            d.rectangle([0, H_ * .55, W * .45, H_], fill=(120, 150, 190)); return
        for y in range(int(H_ * .55)): d.line([(0, y), (W, y)], fill=(120 + y * 80 // H_, 150 + y * 50 // H_, 200))
        d.rectangle([0, H_ * .55, W, H_], fill=(70, 110, 80))
        for k in range(5):
            x = r.randint(0, W - 160); y = r.randint(int(H_ * .08), int(H_ * .35)); d.ellipse([x, y, x + r.randint(80, 160), y + r.randint(30, 60)], fill=(250, 250, 245))
        if seed == 1:
            d.rectangle([0, 0, W, H_], fill=(30, 26, 40)); [d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=c) for x, y, c in ((120, 140, (240, 200, 60)), (300, 300, (220, 80, 70)), (200, 420, (80, 160, 220)))]
        if seed == 2:
            d.rectangle([0, 0, W, H_], fill=(236, 226, 206)); d.ellipse([W * .3, H_ * .2, W * .7, H_ * .62], fill=(226, 196, 170)); d.rectangle([W * .35, H_ * .6, W * .65, H_], fill=(90, 70, 110))
        im2 = im.filter(ImageFilter.GaussianBlur(2)); im.paste(im2)
    return fn

def easel(name, parent, loc, rz, tex_file, mat_name, seed, done=True):
    g = node(name, parent, loc, (0, 0, rz))
    wood = mat('AT_Easel', 0xa07850, 0, .6)
    stick(f'{name}_l', (-.35, -.2, 0), (-.05, 0, 1.8), .02, wood, g, 6); stick(f'{name}_r', (.35, -.2, 0), (.05, 0, 1.8), .02, wood, g, 6)
    stick(f'{name}_b', (0, .6, 0), (0, .05, 1.6), .02, wood, g, 6)
    box(f'{name}_ledge', (.8, .08, .03), (0, -.12, .85), wood, g)
    cv = node(f'{name}_canvas', g, (0, -.1, 1.25), (-.12, 0, 0))
    box(f'{name}_frame', (.72, .03, .82), (0, .02, 0), mat('AT_Stretch', 0xd8c8a8, 0, .7), cv)
    plane_uv(f'{name}_paint', .7, .8, (0, 0, 0), mat(mat_name, 0xffffff, 0, .7, tex=_tex(tex_file, (512, 600), painting_tex(seed, done))), cv)
    return g, cv

def atelier(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.6
    box('floor', (8, 6, .04), (0, 0, -.02), mat('AT_Floor', 0xffffff, 0, .7, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.4), rt); uv_box(rt.children[-1], 1.6)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('AT_Ceil', 0xf2f0ec, 0, .8), rt)
    wm = mat('AT_Wall', 0xece8e0, 0, .9, ntex='concrete_nrm.jpg', nstr=.3)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(1.5, 6.5, .8, 3.3)], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(6.3, 7.5, 0, 2.3)], z1=H, m=wm, t=.15)
    for q in range(5): box(f'mull_v{q}', (.06, .12, 2.5), (-2.5 + q * 1.25, Y1, 2.05), M_blackmatte(), rt)
    for q in range(3): box(f'mull_h{q}', (5.0, .12, .06), (0, Y1, .8 + q * 1.25), M_blackmatte(), rt)
    box('glass', (5.0, .02, 2.5), (0, Y1, 2.05), mat('AT_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    bl = node('blind', rt, (0, Y1 - .12, 3.3))
    box('blind_roll', (5.1, .08, .08), (0, 0, 0), mat('AT_Roll', 0xe8e0d0, 0, .6), bl)
    shade = node('blind_shade', bl); box('blind_sheet', (5.0, .01, 2.5), (0, 0, -1.25), mat('AT_Shade', 0xf0e8d8, 0, .9, alpha=.85, double=True), shade)
    shade.scale = (1, 1, .02)
    easels = []
    for k, (x, y, rz) in enumerate(((-1.8, .2, .3), (0, .8, 0), (1.8, .2, -.3))):
        g, cv = easel(f'easel{k}', rt, (x, y, 0), rz, f'at_paint{k}.jpg', f'AT_Paint{k}', k)
        easels.append((g, cv))
    g0, cv0 = easels[0]
    wip = node('wip', cv0); plane_uv('wip_paint', .7, .8, (0, -.002, 0), mat('AT_PaintWip', 0xffffff, 0, .7, tex=_tex('at_paint0_wip.jpg', (512, 600), painting_tex(0, False))), wip)
    brush = node('brush', cv0, (0, -.06, 0))
    stick('br_handle', (0, -.02, 0), (.05, -.25, .15), .006, mat('AT_Brush', 0xb83a2a, 0, .4), brush, 6)
    cyl('br_tip', .008, .03, (0, -.01, 0), mat('AT_Bristle', 0x2a4a8a, 0, .7), brush, 6, rot=(PI / 2, 0, 0))
    # plaster bust
    bs = node('bust', rt, (-.6, -1.4, 0))
    box('bs_stand', (.4, .4, 1.0), (0, 0, .5), mat('AT_Stand', 0x3a3a40, 0, .6), bs)
    plaster = mat('AT_Plaster', 0xf2efe8, 0, .6)
    lathe('bs_chest', [(0, 0), (.2, 0), (.2, .04), (.17, .12), (.1, .22), (.06, .28), (0, .28)], (0, 0, 1.0), plaster, bs, n=24)
    sphere('bs_head', .1, (0, -.01, 1.4), plaster, bs, 20, 12, scale=(.85, 1, 1.15))
    sphere('bs_nose', .02, (0, -.1, 1.39), plaster, bs, 8, 6, scale=(1, 1.2, 1.4))
    sphere('bs_hair', .1, (0, .02, 1.46), plaster, bs, 18, 10, scale=(.9, 1, .7))
    # still life table
    sl = node('still_life', rt, (1.0, -1.6, 0))
    box('sl_table', (1.0, .7, .7), (0, 0, .35), mat('AT_Drape', 0x6a4a7a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), sl)
    lathe('sl_vase', [(0, 0), (.08, 0), (.1, .08), (.06, .22), (.04, .28), (.05, .32), (0, .32)], (-.2, .1, .7), mat('AT_Vase', 0x3a6a8a, 0, .2, coat=.8), sl, n=24)
    for q, (c, p) in enumerate(((0xd83a2a, (.1, -.1)), (0xe8c040, (.25, .05)), (0x6ab040, (.05, .12)))): sphere(f'fruit{q}', .055, (p[0], p[1], .75), mat(f'AT_Fruit{q}', c, 0, .4, coat=.4), sl, 14, 8)
    # paint cart
    pc = node('paint_cart', rt, (-2.8, -.6, 0))
    for r_ in range(3): box(f'pc_tray{r_}', (.6, .45, .02), (0, 0, .25 + r_ * .3), M_satin(), pc)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'pc_leg{sx}{sy}', (sx * .28, sy * .2, 0), (sx * .28, sy * .2, .85), .01, M_satin(), pc, 4)
    rr = random.Random(30); tcols = (0xd83a2a, 0xe8c040, 0x2a5ad8, 0x2aa060, 0xf0f0f0, 0x1a1a1a, 0x8a3aa0)
    for q in range(10): cyl(f'tube{q}', .015, .12, (-.22 + q * .05, rr.uniform(-.1, .1), .87), mat(f'AT_TubeC{q % 7}', tcols[q % 7], .3, .4), pc, 8, rot=(PI / 2, 0, rr.uniform(-.3, .3)))
    for q in range(2):
        cyl(f'jar{q}', .05, .14, (-.15 + q * .3, .1, .62), mat('AT_Jar', 0xe8f0f4, 0, .1, transm=.7), pc, 12)
        for b in range(4): stick(f'jbrush{q}{b}', (-.15 + q * .3 + (b - 1.5) * .015, .1, .6), (-.15 + q * .3 + (b - 1.5) * .04, .1 + (b % 2) * .02, .86), .004, M_walnut(), pc, 4)
    pal = node('palette', rt, (-2.8, -.6, .58))
    cyl('pal_board', .18, .01, (0, -.05, .0), mat('AT_Palette', 0xc89a60, 0, .5), pal, 24)
    for q in range(6): sphere(f'blob{q}', .015, (.13 * math.cos(q * .9), -.05 + .13 * math.sin(q * .9), .01), mat(f'AT_TubeC{q % 7}', tcols[q % 7], .3, .4), pal, 8, 4, scale=(1, 1, .4))
    # stacked canvases, stools, drop cloth
    for q in range(5): box(f'stack{q}', (.04, .7 + q * .08, .5 + q * .1), (X1 - .2 - q * .05, -1.0, .25 + q * .05), mat('AT_Back', 0xd8c8a8, 0, .7), rt)
    for q, (x, y) in enumerate(((-1.8, -.4), (0, .1), (1.8, -.4))):
        cyl(f'stool{q}', .18, .04, (x, y, .6), M_walnut(), rt, 16)
        for a in range(3): stick(f'stool{q}_l{a}', (x, y, .58), (x + .2 * math.cos(a * 2.1), y + .2 * math.sin(a * 2.1), 0), .012, M_walnut(), rt, 4)
    rbox('drop_cloth', (3.0, 2.2, .01), (0, .4, .005), mat('AT_Cloth', 0xe0d8c8, 0, .95), rt, .005)
    for q in range(25): cyl(f'splat{q}', rr.uniform(.02, .06), .002, (rr.uniform(-1.4, 1.4), rr.uniform(-.6, 1.4), .012), mat(f'AT_TubeC{q % 7}', tcols[q % 7], .3, .4), rt, 10)
    sign('at_name', ['KURO 아틀리에'], 1.8, .35, (X0 + .08, 0, 2.6), (40, 36, 32), (240, 232, 220), rt, rot=(0, 0, PI / 2), res=(800, 150), emit=0)
    lights = node('lights', rt)
    for x in (-2.0, 0, 2.0): box(f'track{x}', (.3, .3, .03), (x, -.5, H - .03), glow('AT_Panel', 0xfff6ec, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(wip, 'paint', 'scale', [(0, (1, 1, 1)), (3.0, (1, 1, 1)), (3.05, OFF), (D_, OFF2)])
    clip(brush, 'paint', 'location', [(t, (.25 * math.sin(t * 3.1), -.06, .25 * math.cos(t * 1.7) - .1)) for t in [i / 8 for i in range(33)]])
    clip(shade, 'blind', 'scale', [(0, (1, 1, .02)), (.3, (1, 1, .02)), (3.0, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (catcafe, atelier): f.keep_origin = True
ASSETS = {'ka_set_catcafe': catcafe, 'ka_set_atelier': atelier}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
