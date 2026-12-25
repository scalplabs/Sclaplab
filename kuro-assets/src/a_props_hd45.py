"""Props HD batch 45 (pojangmacha / 포장마차 night street-tent bar): orange tarp tent on a steel frame with clear roll-down flaps (flaps sway),
cooking counter with tteokbokki pan, fish-cake broth and fried snacks (steam, burner glows), round steel table set with stools and a
night spread of green bottles, shot glasses and side dishes (glass pours), hanging handwritten-style menu board (swings), patio gas
heater (flame flickers), red ice box with bottles (lid opens), chicken-skewer charcoal grill (smoke, coals glow), and the full tent set
with everything inside and a string of bulbs.  All brands fictional (KURO).  run: python3 a_props_hd45.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_rubber)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd5 import puffs
from a_props_hd2 import sculpt, E
from a_props_hd42 import cyl_uv, M_glowc

FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
PI = math.pi

def M_tarp(): return mat('PO_Tarp', 0xe8601a, 0, .7, transm=.15, double=True)
def M_frame(): return mat('PO_Frame', 0x8a8e92, .8, .4)
def M_flap(): return mat('PO_Flap', 0xd8e8ec, 0, .05, transm=.7, alpha=.38, double=True)
def M_steel(): return mat('PO_Steel', 0xc8ccd0, .95, .25)
def M_stoolR(): return mat('PO_StoolRed', 0xc82a2a, 0, .45)
def M_stoolB(): return mat('PO_StoolBlue', 0x2a5ac8, 0, .45)
def M_bottle(): return mat('PO_GreenBottle', 0x1a8a3a, 0, .05, transm=.6, alpha=.8, coat=.5)

def flap_sheet(name, parent, w, h, loc, rot, n=10):
    bm = bmesh.new(); vs = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x = -w / 2 + w * i / n; z = -h * j / n
            row.append(bm.verts.new((x, .012 * math.sin(i * 1.3 + j * .4), z)))
        vs.append(row)
    for j in range(n):
        for i in range(n): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    o = from_bm(name, bm, M_flap(), parent); o.location = loc; o.rotation_euler = rot; shade(o, True, 60); return o

# ================================================================ 1. tent
def _tent(rt, W=4.2, L=3.2, H=2.3, peak=.5, anim=True):
    fm = M_frame()
    for sx in (-1, 1):
        for sy in (-1, 1):
            stick(f'post{sx}{sy}', (sx * W / 2, sy * L / 2, 0), (sx * W / 2, sy * L / 2, H), .025, fm, rt, 10)
            cyl(f'foot{sx}{sy}', .06, .04, (sx * W / 2, sy * L / 2, 0), mat('PO_Foot', 0x2a2a2a, 0, .7), rt, 16)
    for sy in (-1, 1):
        stick(f'eave_x{sy}', (-W / 2, sy * L / 2, H), (W / 2, sy * L / 2, H), .02, fm, rt, 8)
        stick(f'rafter_l{sy}', (-W / 2, sy * L / 2, H), (0, sy * L / 2, H + peak), .02, fm, rt, 8)
        stick(f'rafter_r{sy}', (W / 2, sy * L / 2, H), (0, sy * L / 2, H + peak), .02, fm, rt, 8)
    for sx in (-1, 1): stick(f'eave_y{sx}', (sx * W / 2, -L / 2, H), (sx * W / 2, L / 2, H), .02, fm, rt, 8)
    stick('ridge', (0, -L / 2, H + peak), (0, L / 2, H + peak), .02, fm, rt, 8)
    # tarp roof (two slopes with slight sag) + valance
    bm = bmesh.new(); n = 12; ov = .12
    for side in (-1, 1):
        rows = []
        for j in range(n + 1):
            t = j / n; x = side * (W / 2 + ov) * t; z = H + peak - (peak + ov * peak / (W / 2)) * t
            row = []
            for i in range(n + 1):
                y = -(L / 2 + ov) + (L + 2 * ov) * i / n
                sag = .04 * math.sin(PI * t) * math.sin(PI * i / n)
                row.append(bm.verts.new((x, y, z - sag + .01)))
            rows.append(row)
        for j in range(n):
            for i in range(n):
                f = (rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])
                bm.faces.new(f if side > 0 else f[::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    roof = from_bm('tarp_roof', bm, M_tarp(), rt); shade(roof, True, 50)
    for sy in (-1, 1):
        bm = bmesh.new()
        tri = [bm.verts.new((-W / 2, sy * L / 2, H)), bm.verts.new((W / 2, sy * L / 2, H)), bm.verts.new((0, sy * L / 2, H + peak))]
        bm.faces.new(tri); from_bm(f'gable{sy}', bm, M_tarp(), rt)
    vm = mat('PO_Valance', 0xd8501a, 0, .7, double=True)
    for sy in (-1, 1): box(f'valance{sy}', (W + .24, .01, .2), (0, sy * (L / 2 + .12), H - .1), vm, rt)
    for sx in (-1, 1): box(f'valance_s{sx}', (.01, L + .24, .2), (sx * (W / 2 + .12), 0, H - .1), vm, rt)
    text_mesh('tent_t', 'KURO POCHA', .16, (0, -L / 2 - .13, H - .17), mat('PO_TentInk', 0xfff2d0, 0, .5), rt, .004)
    flaps = []
    for k, (loc, rot, w) in enumerate((((-W / 4, -L / 2 - .02, H), (0, 0, 0), W / 2 - .05), ((W / 4 + .02, -L / 2 - .02, H), (0, 0, 0), W / 2 - .05),
                                       ((-W / 2 - .02, 0, H), (0, 0, PI / 2), L - .05), ((W / 2 + .02, 0, H), (0, 0, PI / 2), L - .05), ((0, L / 2 + .02, H), (0, 0, 0), W - .05))):
        if k == 0: continue
        g = node(f'flap{k}', rt, loc, rot)
        flap_sheet(f'flap_m{k}', g, w, H - .05, (0, 0, 0), (0, 0, 0))
        stick(f'flap_roll{k}', (-w / 2, 0, -.02), (w / 2, 0, -.02), .025, M_flap(), g, 10)
        flaps.append(g)
    if anim:
        D = 4.0
        for k, g in enumerate(flaps):
            ph = k * .7
            clip(g, 'wind', 'rotation_euler', [(t, (.06 * math.sin(t * 1.6 + ph), 0, g.rotation_euler[2])) for t in (0, .5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)])
    return roof

def pocha_tent(rt): _tent(rt)

# ================================================================ 2. cooking counter
def _counter(rt, loc=(0, 0, 0)):
    g = node('counter', rt, loc)
    rbox('ct_body', (1.6, .7, .82), (0, 0, .41), M_steel(), g, .01)
    rbox('ct_top', (1.66, .74, .03), (0, 0, .835), M_steel(), g, .004)
    for k in range(3): box(f'ct_panel{k}', (.5, .004, .6), (-.53 + k * .53, -.352, .42), mat('PO_Panel', 0xb8bcc0, .9, .35), g)
    # tteokbokki pan
    pan = node('pan', g, (-.4, 0, .86))
    lathe('pan_m', [(0, 0), (.32, 0), (.34, .05), (.345, .055), (.338, .056)], (0, 0, 0), M_steel(), pan, 48, close_top=False)
    cyl('sauce', .335, .02, (0, 0, .02), mat('PO_Sauce', 0xb8140c, 0, .35, coat=.2), pan, 48)
    r = random.Random(2)
    rc = mat('PO_RiceCake', 0xf0e0d0, 0, .35, coat=.2)
    for i in range(34):
        a = r.uniform(0, 2 * PI); rr = r.uniform(0, .28)
        o = cyl(f'tteok{i}', .012, .07, (math.cos(a) * rr, math.sin(a) * rr, .045), rc, pan, 10, rot=(PI / 2, 0, r.uniform(0, PI)))
    for i in range(5):
        a = i * 1.3 + .4
        sphere(f'egg{i}', .028, (math.cos(a) * .18, math.sin(a) * .18, .055), mat('PO_EggRed', 0xd86a40, 0, .3), pan, 16, 10, (1, 1, .8))
    for i in range(6):
        a = i * 1.05
        sculpt(f'odeng{i}', [E((math.cos(a) * .09, math.sin(a) * .09, .05), 1, (.05, .02, .012))], pan, mat('PO_FishCakeRed', 0xc86a3a, 0, .4), res=.005)
    cyl('burner_ring', .2, .02, (-.4, 0, .84), M_blackmatte(), g, 32)
    glow = torus('burner_glow', .18, .008, (-.4, 0, .845), M_glowc('PO_Flame', 0x2a8aff, 6), g, 32, 6)
    # fish cake broth trough
    tr = node('trough', g, (.25, .05, .86))
    rbox('tr_m', (.5, .3, .12), (0, 0, .06), M_steel(), tr, .01)
    box('tr_broth', (.46, .26, .004), (0, 0, .105), mat('PO_Broth', 0xc8944a, 0, .1, coat=.5), tr)
    for i in range(12):
        x = -.2 + (i % 6) * .08; y = -.07 + (i // 6) * .14
        stick(f'skewer{i}', (x, y, .05), (x + .01, y + .03, .3), .003, mat('PO_Skewer', 0xdcc08a, 0, .6), tr, 6)
        sculpt(f'fc{i}', [E((x + .005, y + .015, .17), 1, (.03, .01, .06))], tr, mat('PO_FishCake', 0xd8a868, 0, .5), res=.005)
    ladle = node('ladle', tr, (.2, .1, .1))
    stick('ladle_h', (0, 0, 0), (.05, .1, .25), .006, M_steel(), ladle, 8)
    lathe('ladle_cup', [(0, -.03), (.03, -.025), (.035, 0), (0, 0)], (0, 0, 0), M_steel(), ladle, 16, close_top=False)
    # fried snacks tray
    rbox('fry_tray', (.4, .25, .03), (.5, -.2, .865), M_steel(), g, .006)
    for i in range(8):
        sculpt(f'twigim{i}', [E((.36 + (i % 4) * .09, -.24 + (i // 4) * .08, .89), 1, (.035, .02, .015))], g, mat('PO_Fried', 0xc8882a, 0, .6), res=.005)
    # sauce bottles + cups
    for i, c in enumerate((0xc81e14, 0xf0c020)):
        lathe(f'squeeze{i}', [(0, 0), (.03, 0), (.032, .14), (.012, .18), (.004, .2), (0, .2)], (.72, .18 + i * .08, .85), mat(f'PO_Squeeze{i}', c, 0, .3), g, 16)
    for i in range(5): lathe(f'pcup{i}', [(0, 0), (.025, 0), (.034, .08), (0, .08)], (.45 + i * .04, .25, .85 + i * .0), mat('PO_PaperCupW', 0xf4f4f0, 0, .5), g, 16)
    D = 3.0
    clip(glow, 'cook', 'scale', [(t, (1 + .04 * math.sin(t * 13), 1 + .04 * math.sin(t * 13), 1)) for t in (0, .3, .6, .9, 1.2, 1.5, 1.8, 2.1, 2.4, 2.7, 3.0)])
    clip(ladle, 'cook', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 1.5)), (2.0, (0, 0, -.5)), (D, (0, 0, 0))])
    puffs(g, (-.4, 0, .95), 6, D, .4, .04, 'steam_a')
    puffs(g, (.25, .05, .98), 5, D, .35, .035, 'steam_b', t0=.3)
    return g

def pocha_counter(rt): _counter(rt)

# ================================================================ 3. table set with spread
def _table(rt, loc=(0, 0, 0), tag='', anim=True):
    g = node(f'table{tag}', rt, loc)
    cyl(f'top{tag}', .38, .02, (0, 0, .58), M_steel(), g, 40)
    torus(f'rim{tag}', .38, .01, (0, 0, .59), M_steel(), g, 40, 8)
    cyl(f'grill_hole{tag}', .13, .005, (0, 0, .6), M_blackmatte(), g, 32)
    for i in range(4):
        a = i * PI / 2 + PI / 4
        stick(f'leg{tag}{i}', (math.cos(a) * .25, math.sin(a) * .25, .58), (math.cos(a) * .3, math.sin(a) * .3, 0), .014, M_steel(), g, 8)
    stick(f'ring{tag}', (0, 0, .2), (0, 0, .2), .001, M_steel(), g, 4)
    for i in range(4):
        a = i * PI / 2
        sg = node(f'stool{tag}{i}', g, (math.cos(a) * .6, math.sin(a) * .6, 0))
        m = M_stoolR() if (i + len(tag)) % 2 == 0 else M_stoolB()
        lathe(f'stool_m{tag}{i}', [(.13, 0), (.15, .0), (.12, .4), (.15, .41), (.15, .43), (0, .43)], (0, 0, 0), m, sg, 32, close_bot=False)
        cyl(f'stool_hole{tag}{i}', .025, .004, (0, 0, .43), mat('PO_Hole', 0x101010, 0, .5), sg, 16)
    # spread
    bt = []
    for i in range(3):
        a = i * 2.1 + .3
        b = node(f'bottle{tag}{i}', g, (math.cos(a) * .22, math.sin(a) * .22, .6))
        lathe(f'bottle_m{tag}{i}', [(0, 0), (.033, 0), (.035, .14), (.03, .17), (.015, .2), (.013, .23), (0, .23)], (0, 0, 0), M_bottle(), b, 24)
        cyl_uv(lathe(f'label{tag}{i}', [(.0355, .05), (.0355, .11)], (0, 0, 0), mat('PO_Label', 0xffffff, 0, .4, tex=_tex('po_label.jpg', (400, 120), lambda im, d: (d.rectangle([0, 0, 400, 120], fill=(250, 250, 246)), d.text((200, 60), 'KURO 소주', font=ImageFont.truetype(FK, 54), fill=(26, 110, 60), anchor='mm')))), b, 24, close_top=False, close_bot=False), .05, .11)
        cyl(f'cap{tag}{i}', .014, .015, (0, 0, .23), mat('PO_Cap', 0x2a8a4a, .7, .3), b, 12)
        bt.append(b)
    gl = mat('PO_ShotGlass', 0xf4f8f8, 0, .02, transm=.95, alpha=.25)
    shots = []
    for i in range(4):
        a = i * PI / 2 + .7
        s = node(f'shot{tag}{i}', g, (math.cos(a) * .3, math.sin(a) * .3, .6))
        lathe(f'shot_m{tag}{i}', [(0, 0), (.018, 0), (.022, .055), (0, .055)], (0, 0, 0), gl, s, 20, close_top=False)
        cyl(f'shot_liq{tag}{i}', .018, .03, (0, 0, .004), mat('PO_Soju', 0xf0f8f4, 0, .02, transm=.95, alpha=.3), s, 16)
        shots.append(s)
    dish_cols = [(0xc84a2a, 'kimchi'), (0xe8d070, 'radish'), (0x4a8a3a, 'greens'), (0xc8a060, 'egg')]
    for i, (c, n) in enumerate(dish_cols):
        a = i * PI / 2 + 1.5
        cyl(f'dish{tag}{i}', .06, .015, (math.cos(a) * .15, math.sin(a) * .15, .6), M_steel(), g, 24)
        sculpt(f'side{tag}{i}', [E((math.cos(a) * .15, math.sin(a) * .15, .62), 1, (.045, .045, .015))], g, mat(f'PO_Side{n}', c, 0, .5), res=.005)
    for i in range(2):
        stick(f'chop{tag}{i}', (-.05 + i * .02, -.3, .605), (-.02 + i * .02, -.08, .605), .003, M_steel(), g, 6)
    if anim:
        D = 3.0
        b = bt[0]; p0 = tuple(b.location)
        clip(b, 'pour', 'location', [(0, p0), (.5, p0), (1.0, (p0[0], p0[1], .72)), (2.0, (p0[0], p0[1], .72)), (2.5, p0), (D, p0)])
        clip(b, 'pour', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.0, (0, 1.9, 0)), (2.0, (0, 1.9, 0)), (2.5, (0, 0, 0)), (D, (0, 0, 0))])
    return g

def pocha_table_set(rt): _table(rt)

# ================================================================ 4. menu board
def menu_tex(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 240, 200)); d.rectangle([10, 10, W - 11, H - 11], outline=(150, 40, 20), width=8)
    d.text((W / 2, 70), '메 뉴', font=ImageFont.truetype(FK, 72), fill=(180, 30, 20), anchor='mm')
    items = [('떡볶이', '4,000'), ('어묵', '1,000'), ('순대', '4,000'), ('튀김', '3,000'), ('닭꼬치', '3,500'), ('소주', '5,000')]
    for i, (a, b) in enumerate(items):
        y = 160 + i * 70
        d.text((60, y), a, font=ImageFont.truetype(FK, 50), fill=(30, 30, 30), anchor='lm'); d.text((W - 60, y), b, font=ImageFont.truetype(FK, 46), fill=(30, 30, 30), anchor='rm')
        d.line([(60, y + 30), (W - 60, y + 30)], fill=(200, 180, 140), width=3)

def pocha_menu_board(rt):
    hg = node('hang', rt, (0, 0, 2.0))
    stick('hook_l', (-.25, 0, 0), (-.25, 0, -.15), .003, M_satin(), hg, 6)
    stick('hook_r', (.25, 0, 0), (.25, 0, -.15), .003, M_satin(), hg, 6)
    rbox('board', (.6, .02, .82), (0, 0, -.57), mat('PO_BoardWood', 0x8a5a2a, 0, .6), hg, .01)
    plane_uv('menu', .55, .76, (0, -.0115, -.57), mat('PO_Menu', 0xffffff, 0, .6, tex=_tex('po_menu.jpg', (600, 600 * 76 // 55), menu_tex)), hg)
    stick('bar', (-.35, 0, 0), (.35, 0, 0), .012, M_frame(), rt, 8)
    for s in (-1, 1): stick(f'stand{s}', (s * .35, 0, 0), (s * .35, 0, 2.0), .012, M_frame(), rt, 8)
    for s in (-1, 1): stick(f'foot{s}', (s * .35, -.2, 0), (s * .35, .2, 0), .015, M_frame(), rt, 8)
    D = 3.0
    clip(hg, 'swing', 'rotation_euler', [(t, (.05 * math.sin(t * 2.1), 0, 0)) for t in (0, .5, 1.0, 1.5, 2.0, 2.5, 3.0)])

# ================================================================ 5. patio heater
def pocha_heater(rt):
    cyl('base', .25, .08, (0, 0, 0), M_blackmatte(), rt, 32)
    rbox('tank', (.36, .36, .6), (0, 0, .38), mat('PO_HeaterGreen', 0x2a4a3a, .4, .4), rt, .04)
    stick('pole', (0, 0, .68), (0, 0, 1.9), .03, M_satin(), rt, 16)
    lathe('burner', [(0, 0), (.08, 0), (.1, .25), (0, .25)], (0, 0, 1.9), mat('PO_Burner', 0x2a2a2c, .7, .4), rt, 24)
    fl = node('flame', rt, (0, 0, 1.9))
    lathe('glass_tube', [(.09, 0), (.09, .5), (0, .5)], (0, 0, 0), mat('PO_HeatGlass', 0xffa040, 0, .1, emit=0xff6a1a, emit_s=4, alpha=.7), fl, 24, close_bot=False)
    lathe('reflector', [(.0, 0), (.4, -.05), (.42, -.07), (0, -.02)], (0, 0, 2.45), M_satin(), rt, 48)
    D = 3.0
    clip(fl, 'flicker', 'scale', [(t, (1, 1, 1 + .04 * math.sin(t * 17) + .03 * math.sin(t * 7))) for t in [i * .25 for i in range(13)]])

# ================================================================ 6. ice box
def pocha_icebox(rt):
    rbox('box', (.6, .38, .4), (0, 0, .2), mat('PO_IceboxRed', 0xc82a2a, 0, .4, coat=.3), rt, .04)
    box('inner', (.54, .32, .01), (0, 0, .39), mat('PO_IceboxIn', 0xf4f4f0, 0, .5), rt)
    for i in range(8):
        x = -.22 + (i % 4) * .145; y = -.08 + (i // 4) * .16
        lathe(f'b{i}', [(0, 0), (.032, 0), (.034, .14), (.028, .17), (.014, .2), (.012, .23), (0, .23)], (x, y, .2), M_bottle(), rt, 16)
    for i in range(12):
        r = random.Random(i)
        rbox(f'ice{i}', (.04, .04, .03), (r.uniform(-.25, .25), r.uniform(-.14, .14), .39), mat('PO_Ice', 0xe8f4ff, 0, .05, transm=.8, alpha=.5), rt, .008, rot=(r.uniform(0, 1), r.uniform(0, 1), 0))
    lid = node('lid', rt, (0, .19, .4))
    rbox('lid_m', (.62, .4, .06), (0, -.19, .03), mat('PO_IceboxLid', 0xf4f4f0, 0, .4), lid, .03)
    text_mesh('lid_t', 'KURO', .07, (0, -.19, .061), mat('PO_LidInk', 0xc82a2a, 0, .4), lid, .002, rot=(0, 0, 0))
    for s in (-1, 1): rbox(f'handle{s}', (.03, .12, .04), (s * .31, 0, .34), M_blackmatte(), rt, .01)
    D = 3.0
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.2, (-1.6, 0, 0)), (2.3, (-1.6, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 7. skewer grill
def pocha_skewer_grill(rt):
    rbox('stand', (.9, .4, .8), (0, 0, .4), M_steel(), rt, .01)
    rbox('trough', (.86, .3, .14), (0, 0, .87), mat('PO_Trough', 0x3a3a3c, .7, .4), rt, .01)
    coals = node('coals', rt)
    r = random.Random(7)
    for i in range(40):
        sphere(f'coal{i}', .025, (r.uniform(-.38, .38), r.uniform(-.11, .11), .93), mat('PO_Coal', 0xff4a10, 0, .6, emit=0xff3a08, emit_s=2.5), coals, 8, 6, (1, 1, .6))
    for k in range(10): stick(f'grate{k}', (-.42, -.13 + k * .029, .97), (.42, -.13 + k * .029, .97), .003, M_steel(), rt, 6)
    sk = []
    for i in range(7):
        x = -.33 + i * .11
        g = node(f'skewer{i}', rt, (x, 0, .99))
        stick(f'stick{i}', (0, -.2, 0), (0, .2, 0), .003, mat('PO_Skewer', 0xdcc08a, 0, .6), g, 6)
        for j in range(4):
            sculpt(f'meat{i}_{j}', [E((0, -.1 + j * .055, 0), 1, (.02, .022, .018))], g, mat('PO_Chicken', 0xa8501a, 0, .35, coat=.5), res=.005)
        if i % 2: sculpt(f'leek{i}', [E((0, .13, 0), 1, (.015, .015, .015))], g, mat('PO_Leek', 0x6aa83a, 0, .4), res=.004)
        sk.append(g)
    D = 3.0
    for i, g in enumerate(sk):
        t = .3 + i * .3
        clip(g, 'grill', 'rotation_euler', [(0, (0, 0, 0)), (t, (0, 0, 0)), (t + .3, (0, PI, 0)), (D, (0, PI, 0))])
    clip(coals, 'grill', 'scale', [(t, (1, 1, 1 + .1 * math.sin(t * 9))) for t in [i * .25 for i in range(13)]])
    puffs(rt, (0, 0, 1.05), 7, D, .5, .05, 'smoke', spread=.2)

# ================================================================ 8. full set
def pocha_set(rt):
    _tent(rt)
    _counter(rt, (-1.0, .9, 0))
    _table(rt, (.9, -.3, 0), '_a', anim=True)
    _table(rt, (-.6, -.7, 0), '_b', anim=False)
    lm = mat('PO_Bulb', 0xfff2c8, 0, .2, emit=0xffd890, emit_s=8)
    pts = []
    for i in range(15):
        t = i / 14; x = -1.9 + 3.8 * t; z = 2.2 - .15 * math.sin(PI * t)
        pts.append((x, -1.4, z))
    tube('bulb_wire', pts, .003, M_blackmatte(), rt, 6)
    bulbs = []
    for i, p in enumerate(pts[1:-1]):
        stick(f'socket{i}', p, (p[0], p[1], p[2] - .04), .008, M_blackmatte(), rt, 8)
        bulbs.append(sphere(f'bulb{i}', .022, (p[0], p[1], p[2] - .065), lm, rt, 12, 8, (1, 1, 1.25)))
    bx = node('icebox_n', rt, (1.6, 1.2, 0))
    rbox('ib', (.6, .38, .4), (0, 0, .2), mat('PO_IceboxRed', 0xc82a2a, 0, .4, coat=.3), bx, .04)
    rbox('ib_lid', (.62, .4, .06), (0, 0, .43), mat('PO_IceboxLid', 0xf4f4f0, 0, .4), bx, .03)
    rbox('floor', (4.4, 3.4, .02), (0, 0, .01), mat('PO_Ground', 0x3a3a3c, 0, .85), rt, .004)
    D = 4.0
    for i, b in enumerate(bulbs):
        if i % 4 == 1:
            clip(b, 'wind', 'scale', [(0, (1, 1, 1)), (1.3 + i * .1, (1, 1, 1)), (1.35 + i * .1, (.001,) * 3), (1.45 + i * .1, (1, 1, 1)), (D, (1, 1, 1))])

_NAMES = ('pocha_tent', 'pocha_counter', 'pocha_table_set', 'pocha_menu_board', 'pocha_heater', 'pocha_icebox', 'pocha_skewer_grill', 'pocha_set')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
