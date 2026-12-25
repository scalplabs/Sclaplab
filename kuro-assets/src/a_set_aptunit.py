"""Walk-in set: Korean apartment unit (about 34 pyeong / 112 m2), built to walk through with a camera.
Floor-to-ceiling living-room windows with sheer curtains, open kitchen with island and dining table, master bedroom with queen bed and
wardrobe, second room with desk, bed and bookshelf, bathroom with vanity, toilet and glass shower, entrance with shoe cabinet, step-down
and digital door lock.  Oak floor, white walls, recessed downlights and a cove LED strip.
Clips: 'illuminate' (lights come on room by room), 'open' (front door swings open), 'wind' (sheer curtains move).
Faces -y (window wall).  All names fictional (KURO).  run: python3 a_set_aptunit.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_rubber)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E

PI = math.pi
H = 2.4; T = .12
X0, X1, Y0, Y1 = -6.0, 6.0, -4.75, 4.75
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def M_wall(): return mat('AU_Wall', 0xf1efea, 0, .85)
def M_floor(): return mat('AU_Floor', 0xffffff, 0, .45, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_oak_nrm.jpg', nstr=.4, coat=.15)
def M_tile(): return mat('AU_Tile', 0xffffff, 0, .25, tex='tile_white_col.jpg', ntex='tile_white_nrm.jpg', nstr=.5)
def M_ceil(): return mat('AU_Ceiling', 0xf6f6f4, 0, .9)
def M_frame(): return mat('AU_WinFrame', 0xe8e8e4, .2, .4)
def M_glasw(): return mat('AU_WinGlass', 0xdfe8ec, 0, .02, transm=.95, alpha=.12)
def M_cab(): return mat('AU_Cabinet', 0xf4f2ee, 0, .35, coat=.3)
def M_wood(): return mat('AU_WoodDark', 0xffffff, 0, .5, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', nstr=.4)
def M_marble(): return mat('AU_Marble', 0xffffff, 0, .2, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg', coat=.4)
def M_fab(col, name): return mat(name, col, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6)
def M_down(): return mat('AU_Downlight', 0xfff8ec, 0, .2, emit=0xfff2dc, emit_s=12)
def M_led(): return mat('AU_LED', 0xfff2dc, 0, .2, emit=0xffe8c8, emit_s=8)
OFF = (.001, .001, .001)

def wall(name, a, b, rt, openings=(), z0=0.0, z1=H, m=None, t=T):
    """wall from a to b (2D) with openings [(s0, s1, zlo, zhi)] measured along the wall"""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0)); d = b - a; L = d.length; u = d.normalized(); rz = math.atan2(u.y, u.x)
    m = m or M_wall()
    cuts = sorted(openings); s = 0.0; k = 0
    def seg(s0, s1, zl, zh):
        nonlocal k
        if s1 - s0 < 1e-3 or zh - zl < 1e-3: return
        c = a + u * ((s0 + s1) / 2)
        box(f'{name}_{k}', (s1 - s0, t, zh - zl), (c.x, c.y, (zl + zh) / 2), m, rt, rot=(0, 0, rz)); k += 1
    for (o0, o1, zl, zh) in cuts:
        seg(s, o0, z0, z1)
        seg(o0, o1, z0, zl)          # below the opening
        seg(o0, o1, zh, z1)          # lintel
        s = o1
    seg(s, L, z0, z1)

def door_leaf(name, rt, hinge, w, rz, swing, col=0xf4f2ee, h=2.1):
    g = node(name, rt, hinge, (0, 0, rz))
    rbox(f'{name}_leaf', (w, .04, h), (w / 2, 0, h / 2), mat(f'AU_Door{col:06x}', col, 0, .4), g, .004)
    for s in (-1, 1): stick(f'{name}_handle{s}', (w - .08, s * .025, 1.0), (w - .2, s * .05, 1.0), .009, M_satin(), g, 8)
    g.rotation_euler = (0, 0, rz + swing)
    return g

def window_wall(rt, x0, x1, y, zl, zh, n, name):
    fm, gm = M_frame(), M_glasw()
    box(f'{name}_sill', (x1 - x0, .2, .04), ((x0 + x1) / 2, y, zl - .02), fm, rt)
    box(f'{name}_head', (x1 - x0, .16, .08), ((x0 + x1) / 2, y, zh + .04), fm, rt)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        box(f'{name}_mull{i}', (.06, .14, zh - zl), (x, y, (zl + zh) / 2), fm, rt)
    for i in range(n):
        xa = x0 + (x1 - x0) * i / n; xb = x0 + (x1 - x0) * (i + 1) / n
        box(f'{name}_glass{i}', (xb - xa - .06, .01, zh - zl), ((xa + xb) / 2, y + (.02 if i % 2 else -.02), (zl + zh) / 2), gm, rt)
    box(f'{name}_rail', (x1 - x0, .03, .03), ((x0 + x1) / 2, y - .1, zl + .9), M_satin(), rt) if zl < .2 else None

def curtain(name, rt, x0, x1, y, zh, anim=True):
    g = node(name, rt, ((x0 + x1) / 2, y, zh))
    box(f'{name}_track', (x1 - x0, .06, .04), (0, 0, .02), mat('AU_Track', 0xe0e0dc, .3, .4), g)
    W = x1 - x0; n = int(W / .06); bm = bmesh.new(); rows = []
    for j in range(9):
        z = -(zh - .03) * j / 8; row = []
        for i in range(n + 1):
            x = -W / 2 + W * i / n
            row.append(bm.verts.new((x, .045 * math.sin(i * 1.1), z)))
        rows.append(row)
    for j in range(8):
        for i in range(n): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    sh = from_bm(f'{name}_sheer', bm, mat('AU_Sheer', 0xfbfaf6, 0, .9, transm=.6, alpha=.55, double=True), g); shade(sh, True, 80)
    if anim:
        clip(sh, 'wind', 'scale', [(t, (1, 1 + .25 * math.sin(t * 1.7), 1)) for t in (0, .5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)])
        clip(sh, 'wind', 'location', [(t, (0, -.03 * (1 + math.sin(t * 1.3)), 0)) for t in (0, .5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)])
    return g

def downlights(rt, name, pts, lights):
    g = node(name, rt)
    for i, (x, y) in enumerate(pts):
        cyl(f'{name}_ring{i}', .06, .01, (x, y, H - .012), M_satin(), rt, 24)
        cyl(f'{name}_lamp{i}', .05, .006, (x, y, H - .016), M_down(), g, 24)
    lights.append(g)
    return g

def plant(name, rt, loc, s=1.0):
    g = node(name, rt, loc)
    lathe(f'{name}_pot', [(0, 0), (.12 * s, 0), (.16 * s, .32 * s), (.15 * s, .34 * s), (0, .3 * s)], (0, 0, 0), mat('AU_Pot', 0xd8d2c8, 0, .7), g, 24)
    r = random.Random(name)
    for k in range(14):
        a = r.uniform(0, 2 * PI); h = r.uniform(.5, 1.0) * s
        tip = (math.cos(a) * .25 * s, math.sin(a) * .25 * s, .3 * s + h)
        tube(f'{name}_stem{k}', [(0, 0, .3 * s), (tip[0] * .4, tip[1] * .4, .3 * s + h * .6), tip], .006, mat('AU_Stem', 0x3a6a2a, 0, .6), g, 5)
        sculpt(f'{name}_leaf{k}', [E(tip, 1, (.09 * s, .05 * s, .012 * s))], g, mat('AU_Leaf', 0x3a7a32, 0, .5, double=True), res=.01)

def aptunit(rt):
    rnd = random.Random(7)
    lights = []
    # ---------- shell: floors, ceiling, walls
    box('floor_main', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), M_floor(), rt)
    box('floor_bath', (2.5, 3.75, .01), (.75, 2.875, .005), M_tile(), rt)
    box('floor_entry', (1.4, 1.5, .06), (5.3, .25, -.05), mat('AU_EntryTile', 0x8a8682, 0, .5, tex='tile_checker_col.jpg'), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), M_ceil(), rt)
    box('ceil_cove', (5.2, 5.2, .1), (-3.25, -2.0, H - .05), M_ceil(), rt)   # dropped panel with LED cove in the living room
    lights.append(node('cove', rt))
    for (a, b) in (((-5.85, -4.6), (-.65, -4.6)), ((-.65, -4.6), (-.65, .6)), ((-.65, .6), (-5.85, .6)), ((-5.85, .6), (-5.85, -4.6))):
        A, B = Vector(a), Vector(b); c = (A + B) / 2; d = B - A
        box(f'cove_led{len(lights[-1].children)}', (abs(d.x) + .02, abs(d.y) + .02, .01), (c.x, c.y, H - .105), M_led(), lights[-1])
    # outer walls (front is glass)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(1.4, 3.4, .9, 2.1), (8.6, 10.6, .9, 2.1)])
    wall('w_left', (X0, Y0), (X0, Y1), rt)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(4.85, 5.85, 0, 2.1)])          # entrance door
    wall('w_front_pier', (-.6, Y0), (-.4, Y0), rt)
    window_wall(rt, X0 + .06, -.62, Y0, .02, H - .1, 6, 'win_living')
    box('w_bed_low', (6.4, T, .9), (2.8, Y0, .45), M_wall(), rt)
    box('w_bed_top', (6.4, T, .2), (2.8, Y0, H - .1), M_wall(), rt)
    window_wall(rt, -.38, 5.94, Y0, .92, H - .22, 4, 'win_bed')
    for (x0, x1, nm) in ((1.4, 3.4, 'bk1'), (8.6, 10.6, 'bk2')):
        window_wall(rt, X0 + x0, X0 + x1, Y1, .92, 2.08, 2, f'win_{nm}')
    # inner walls
    wall('w_living_bed', (-.5, Y0), (-.5, -.5), rt)                                          # living | master bed
    wall('w_bed_corr', (-.5, -.5), (X1, -.5), rt, [(4.6, 5.5, 0, 2.1)])                      # master bed door from corridor
    wall('w_corr_back', (-.5, 1.0), (X1, 1.0), rt, [(.5, 1.3, 0, 2.1), (3.6, 4.4, 0, 2.1)])  # bath door, room2 door
    wall('w_bath_room2', (2.0, 1.0), (2.0, Y1), rt)
    wall('w_kitchen_bath', (-.5, 1.0), (-.5, Y1), rt)
    # ---------- doors
    door_leaf('door_bed', rt, (4.1, -.5, 0), .88, 0, -1.2)
    door_leaf('door_bath', rt, (0, 1.0, 0), .78, 0, 1.1, 0xe8e6e0)
    door_leaf('door_room2', rt, (3.1, 1.0, 0), .78, 0, 1.25)
    front = node('front_door', rt, (X1, -.25, 0))
    rbox('front_leaf', (.04, .96, 2.1), (0, .48, 1.05), mat('AU_FrontDoor', 0x3a3e44, .5, .35), front, .006)
    rbox('doorlock', (.03, .07, .18), (-.03, .85, 1.05), M_blackgloss(), front, .008)
    plane_uv('doorlock_pad', .05, .13, (-.046, .85, 1.06), mat('AU_LockPad', 0xffffff, 0, .2, tex=_tex('au_lockpad.jpg', (100, 260), lambda im, d: (d.rectangle([0, 0, 100, 260], fill=(14, 16, 20)), [d.text((20 + (i % 3) * 30, 30 + (i // 3) * 50), str((i + 1) % 10), font=ImageFont.truetype(FB, 22), fill=(120, 200, 255)) for i in range(12)])), emit_tex=True, emit=0xffffff, emit_s=2), front, rot=(0, 0, PI / 2))
    stick('front_handle', (-.03, .78, 1.0), (-.03, .62, 1.0), .012, M_satin(), front, 8)
    # ---------- entrance
    rbox('shoe_cab', (.4, 1.4, 1.1), (5.75, 1.55, .55), M_cab(), rt, .006)
    rbox('shoe_cab_top', (.42, 1.42, .03), (5.75, 1.55, 1.115), M_marble(), rt, .004)
    box('mirror_entry', (.01, .8, 1.2), (5.97, 1.5, 1.75), mat('AU_Mirror', 0xe0e4e8, 1, .03), rt)
    box('entry_step', (1.4, .04, .06), (5.3, 1.0, -.02), M_marble(), rt)
    for k, (x, y, c) in enumerate(((5.2, -.1, 0xf4f4f0), (5.45, .15, 0x2a2a2e), (5.0, .3, 0x8a5a3a))):
        sculpt(f'shoe{k}', [E((x, y, .04), 1, (.05, .13, .04)), E((x, y + .07, .07), 1, (.045, .05, .04))], rt, mat(f'AU_Shoe{k}', c, 0, .5), res=.008)
    # ---------- living room
    sofa = node('sofa', rt, (-3.2, -.2, 0))
    gm = M_fab(0x9a948a, 'AU_SofaFab')
    rbox('sofa_base', (2.6, .95, .42), (0, 0, .21), gm, sofa, .05, 3)
    rbox('sofa_back', (2.6, .25, .45), (0, .35, .6), gm, sofa, .08, 3)
    for s in (-1, 1): rbox(f'sofa_arm{s}', (.22, .95, .6), (s * 1.2, 0, .3), gm, sofa, .07, 3)
    for k in range(3): rbox(f'sofa_cush{k}', (.72, .72, .16), (-.75 + k * .75, -.08, .5), gm, sofa, .06, 3)
    for k in range(3): rbox(f'sofa_backc{k}', (.72, .16, .42), (-.75 + k * .75, .2, .78), gm, sofa, .07, 3, rot=(-.15, 0, 0))
    for k, c in enumerate((0xd8c8a8, 0x6a7a8a)): rbox(f'pillow{k}', (.4, .14, .38), (-.9 + k * 1.7, .05, .75), M_fab(c, f'AU_Pillow{k}'), sofa, .06, 3, rot=(-.2, 0, .1 * (1 - 2 * k)))
    rbox('rug', (2.8, 2.0, .015), (-3.2, -1.7, .008), mat('AU_Rug', 0xffffff, 0, .95, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg', nstr=.6), rt, .01)
    rbox('coffee_table', (1.1, .6, .04), (-3.2, -1.7, .38), M_wood(), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'ct_leg{sx}{sy}', (-3.2 + sx * .48, -1.7 + sy * .24, 0), (-3.2 + sx * .48, -1.7 + sy * .24, .36), .015, M_blackmatte(), rt, 8)
    lathe('mug', [(0, 0), (.04, 0), (.042, .09), (0, .09)], (-3.0, -1.6, .4), mat('AU_Mug', 0xf4f4f0, 0, .3), rt, 20, close_top=False)
    rbox('remote', (.05, .17, .02), (-3.4, -1.8, .41), M_blackmatte(), rt, .008)
    # TV wall (marble panel), console, TV
    box('tv_wall', (3.6, .04, H - .02), (-3.2, Y0 + .02 + 0, 0) if False else (-5.82, -2.0, (H - .02) / 2), M_marble(), rt, rot=(0, 0, PI / 2))
    rbox('tv_console', (.45, 2.4, .35), (-5.55, -2.0, .18), M_wood(), rt, .01)
    tv = node('tv', rt, (-5.75, -2.0, 1.25))
    rbox('tv_body', (.04, 1.68, .96), (0, 0, 0), M_blackgloss(), tv, .006)
    plane_uv('tv_screen', 1.64, .92, (.022, 0, 0), mat('AU_TVScreen', 0xffffff, 0, .1, tex=_tex('au_tv.jpg', (960, 540), lambda im, d: ([d.line([(0, y), (960, y)], fill=(int(30 + 60 * y / 540), int(60 + 90 * y / 540), int(110 + 80 * y / 540))) for y in range(540)], d.ellipse([600, 80, 760, 240], fill=(255, 220, 150)), d.polygon([(0, 540), (300, 300), (520, 540)], fill=(30, 60, 50)), d.polygon([(300, 540), (700, 260), (960, 540)], fill=(40, 80, 60)), d.text((60, 470), 'KURO TV', font=ImageFont.truetype(FB, 34), fill=(255, 255, 255)))), emit_tex=True, emit=0xffffff, emit_s=1.2), tv, rot=(0, 0, PI / 2))
    rbox('soundbar', (.08, .9, .07), (-5.6, -2.0, .4), M_blackmatte(), rt, .01)
    plant('plant_living', rt, (-5.4, -4.2, 0), 1.3)
    floor_lamp = node('floor_lamp', rt, (-1.2, .2, 0))
    cyl('fl_base', .16, .02, (0, 0, 0), M_blackmatte(), floor_lamp, 24)
    stick('fl_pole', (0, 0, .02), (0, 0, 1.5), .012, M_blackmatte(), floor_lamp, 8)
    lathe('fl_shade', [(.12, 0), (.2, .3), (.19, .31), (.11, .01)], (0, 0, 1.4), mat('AU_Shade', 0xf4ecd8, 0, .8, emit=0xffd8a0, emit_s=1.5, double=True), floor_lamp, 32, close_top=False, close_bot=False)
    curtain('curtain_living', rt, X0 + .1, -.65, Y0 + .18, H - .02)
    # ---------- kitchen / dining
    k_y = Y1 - .33
    rbox('k_lower', (5.2, .6, .86), (-3.2, k_y, .43), M_cab(), rt, .006)
    rbox('k_top', (5.24, .64, .04), (-3.2, k_y, .88), M_marble(), rt, .004)
    for i in range(8): box(f'k_door_gap{i}', (.004, .005, .8), (-5.8 + i * .65 + .65, k_y - .302, .43), mat('AU_Gap', 0xb8b6b0, 0, .5), rt)
    rbox('k_upper', (5.2, .35, .75), (-3.2, Y1 - .2, 1.85), M_cab(), rt, .006)
    box('k_backsplash', (5.2, .02, .6), (-3.2, Y1 - .07, 1.2), mat('AU_Splash', 0xffffff, 0, .2, tex='tile_white_col.jpg'), rt)
    box('k_undercab_led', (5.0, .02, .01), (-3.2, Y1 - .35, 1.47), M_led(), rt)
    lathe('k_sink', [(0, -.18), (.28, -.18), (.3, 0), (0, 0)], (-4.2, k_y - .02, .9), M_satin(), rt, 4, close_top=False)
    tube('k_faucet', [(-4.2, Y1 - .12, .9), (-4.2, Y1 - .12, 1.25), (-4.2, Y1 - .3, 1.3), (-4.2, Y1 - .36, 1.18)], .014, M_chrome(), rt, 10)
    rbox('k_induction', (.6, .5, .01), (-2.4, k_y, .905), M_blackgloss(), rt, .004)
    for i in range(3): torus(f'k_zone{i}', .09 + (i == 1) * .03, .003, (-2.55 + i * .15, k_y + (.08 if i != 1 else -.08), .912), mat('AU_Zone', 0x6a6a6a, 0, .4), rt, 32, 6)
    rbox('k_hood', (.7, .5, .3), (-2.4, Y1 - .3, 1.65), M_satin(), rt, .01)
    rbox('fridge', (.92, .75, 1.85), (-.98, Y1 - .4, .925), mat('AU_Fridge', 0xd8dcdc, .7, .3, coat=.4), rt, .02)
    box('fridge_split', (.004, .005, 1.8), (-.98, Y1 - .777, .925), M_blackmatte(), rt)
    for s in (-1, 1): stick(f'fridge_h{s}', (-.98 + s * .04, Y1 - .79, .6), (-.98 + s * .04, Y1 - .79, 1.3), .01, M_satin(), rt, 8)
    rbox('rice_cooker', (.28, .28, .24), (-5.2, k_y, 1.02), mat('AU_Cooker', 0xf4f4f0, 0, .3, coat=.5), rt, .08)
    rbox('kettle', (.16, .14, .22), (-3.4, k_y + .05, 1.01), M_satin(), rt, .05)
    # island + dining
    rbox('island', (2.2, .8, .88), (-3.2, 2.3, .44), M_cab(), rt, .006)
    rbox('island_top', (2.3, .9, .04), (-3.2, 2.3, .9), M_marble(), rt, .004)
    for k in range(3):
        st = node(f'stool{k}', rt, (-3.9 + k * .7, 1.65, 0))
        cyl(f'stool_seat{k}', .17, .05, (0, 0, .65), M_fab(0x4a4a4e, 'AU_StoolFab'), st, 24)
        for i in range(4):
            a = i * PI / 2 + PI / 4
            stick(f'stool_leg{k}{i}', (math.cos(a) * .12, math.sin(a) * .12, .65), (math.cos(a) * .17, math.sin(a) * .17, 0), .01, M_blackmatte(), st, 6)
    for k in range(3):
        x = -3.9 + k * .7
        stick(f'pend_wire{k}', (x, 2.3, H), (x, 2.3, 1.7), .002, M_blackmatte(), rt, 4)
        lathe(f'pend_shade{k}', [(0, .2), (.03, .2), (.14, .02), (.15, 0)], (x, 2.3, 1.5), M_blackmatte(), rt, 24, close_bot=False)
    pend = node('pendants', rt)
    for k in range(3): sphere(f'pend_bulb{k}', .04, (-3.9 + k * .7, 2.3, 1.52), mat('AU_Bulb', 0xfff2d8, 0, .2, emit=0xffd8a0, emit_s=10), pend, 16, 10)
    lights.append(pend)
    # ---------- master bedroom
    bed = node('bed', rt, (2.6, -2.8, 0))
    rbox('bed_frame', (1.75, 2.15, .3), (0, 0, .15), M_wood(), bed, .02)
    rbox('headboard', (1.9, .1, 1.05), (0, 1.1, .55), M_fab(0x8a8478, 'AU_Headboard'), bed, .04, 3)
    rbox('mattress', (1.6, 2.0, .25), (0, -.02, .42), mat('AU_Mattress', 0xf4f2ee, 0, .9), bed, .06, 3)
    sculpt('duvet', [E((0, -.35, .56), 1, (.86, .78, .09)), E((0, .2, .55), 1, (.85, .4, .08))], bed, mat('AU_Duvet', 0xe8e4dc, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=.8), res=.025)
    for s in (-1, 1): sculpt(f'bed_pillow{s}', [E((s * .4, .8, .6), 1, (.32, .18, .08))], bed, mat('AU_BedPillow', 0xfafaf8, 0, .9), res=.012)
    rbox('throw', (1.7, .45, .03), (0, -.75, .65), M_fab(0x5a6a7a, 'AU_Throw'), bed, .01)
    for s in (-1, 1):
        rbox(f'nightstand{s}', (.45, .4, .5), (2.6 + s * 1.2, -1.85, .25), M_wood(), rt, .01)
        lathe(f'ns_lamp{s}', [(0, 0), (.06, 0), (.06, .02), (.02, .03), (.02, .25), (0, .25)], (2.6 + s * 1.2, -1.85, .5), M_satin(), rt, 20)
        lathe(f'ns_shade{s}', [(.09, 0), (.12, .18), (.115, .185), (.085, .005)], (2.6 + s * 1.2, -1.85, .7), mat('AU_Shade', 0xf4ecd8, 0, .8, emit=0xffd8a0, emit_s=1.5, double=True), rt, 24, close_top=False, close_bot=False)
    wr = node('wardrobe', rt, (5.65, -2.6, 0))
    rbox('wr_body', (.6, 2.6, 2.3), (0, 0, 1.15), M_cab(), wr, .01)
    for k in range(3): box(f'wr_gap{k}', (.005, .004, 2.2), (-.302, -.87 + k * .87, 1.15), mat('AU_Gap', 0xb8b6b0, 0, .5), wr)
    for k in range(4): stick(f'wr_handle{k}', (-.31, -1.0 + k * .67, .9), (-.31, -1.0 + k * .67, 1.3), .008, M_satin(), wr, 6)
    rbox('bed_rug', (2.2, 1.4, .012), (2.6, -3.3, .006), mat('AU_BedRug', 0xd8ccb8, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=.5), rt, .01)
    curtain('curtain_bed', rt, -.35, 5.9, Y0 + .18, H - .05)
    # ---------- second room
    rbox('desk', (1.2, .6, .03), (3.2, 4.35, .74), M_wood(), rt, .006)
    for s in (-1, 1): rbox(f'desk_leg{s}', (.04, .56, .72), (3.2 + s * .56, 4.35, .36), M_blackmatte(), rt, .004)
    rbox('monitor', (.6, .03, .36), (3.2, 4.55, 1.1), M_blackgloss(), rt, .008)
    plane_uv('monitor_scr', .57, .32, (3.2, 4.533, 1.1), mat('AU_MonScr', 0xffffff, 0, .2, tex=_tex('au_mon.jpg', (640, 360), lambda im, d: (d.rectangle([0, 0, 640, 360], fill=(30, 34, 44)), [d.rectangle([20, 20 + i * 40, 20 + (i * 97) % 500 + 80, 44 + i * 40], fill=(90, 160, 230) if i % 3 else (220, 220, 230)) for i in range(8)])), emit_tex=True, emit=0xffffff, emit_s=1.2), rt)
    stick('monitor_neck', (3.2, 4.58, .76), (3.2, 4.58, .95), .015, M_satin(), rt, 8)
    rbox('keyboard2', (.4, .13, .02), (3.2, 4.2, .765), M_blackmatte(), rt, .005)
    ch = node('desk_chair', rt, (3.2, 3.65, 0))
    rbox('dc_seat', (.48, .46, .08), (0, 0, .48), M_fab(0x2a2a2e, 'AU_ChairFab'), ch, .03)
    rbox('dc_back', (.46, .06, .55), (0, -.25, .85), M_fab(0x2a2a2e, 'AU_ChairFab'), ch, .03, rot=(.1, 0, 0))
    stick('dc_gas', (0, 0, .1), (0, 0, .45), .02, M_chrome(), ch, 8)
    for i in range(5):
        a = i * 2 * PI / 5
        stick(f'dc_leg{i}', (0, 0, .1), (math.cos(a) * .28, math.sin(a) * .28, .04), .014, M_blackmatte(), ch, 6)
    rbox('single_bed', (1.0, 2.0, .45), (5.4, 2.9, .225), M_fab(0xc8d0d8, 'AU_SingleBed'), rt, .05, 3)
    sculpt('single_pillow', [E((5.4, 3.65, .52), 1, (.3, .16, .07))], rt, mat('AU_BedPillow', 0xfafaf8, 0, .9), res=.012)
    rbox('bookshelf', (.3, 1.0, 1.8), (2.25, 3.9, .9), M_wood(), rt, .006)
    for r in range(4):
        z = .2 + r * .42
        for k in range(9):
            col = [0x8a2a24, 0x24466e, 0x3c5a34, 0xd9d2c0, 0x2c2c2c][(r * 3 + k) % 5]
            rbox(f'book{r}_{k}', (.2, .05 + (k % 3) * .01, .26 + (k % 2) * .05), (2.27, 3.5 + k * .09, z + .15), mat(f'AU_Book{col:06x}', col, 0, .6), rt, .004)
    # ---------- bathroom
    box('bath_walltile', (2.4, .02, 2.2), (.75, Y1 - .07, 1.1), M_tile(), rt)
    rbox('vanity', (1.0, .5, .55), (.2, Y1 - .32, .55), M_cab(), rt, .006)
    rbox('vanity_top', (1.02, .52, .04), (.2, Y1 - .32, .84), M_marble(), rt, .004)
    lathe('basin', [(0, -.12), (.2, -.12), (.22, 0), (0, 0)], (.2, Y1 - .34, .86), mat('AU_Porcelain', 0xfafaf8, 0, .15, coat=.6), rt, 32, close_top=False)
    tube('bath_faucet', [(.2, Y1 - .12, .86), (.2, Y1 - .12, 1.05), (.2, Y1 - .25, 1.08)], .01, M_chrome(), rt, 8)
    box('bath_mirror', (.9, .01, .8), (.2, Y1 - .09, 1.5), mat('AU_Mirror', 0xe0e4e8, 1, .03), rt)
    box('mirror_led', (.92, .015, .02), (.2, Y1 - .1, 1.92), M_led(), rt)
    tl = node('toilet', rt, (1.4, Y1 - .45, 0))
    pm = mat('AU_Porcelain', 0xfafaf8, 0, .15, coat=.6)
    sculpt('toilet_bowl', [E((0, -.05, .25), 1, (.19, .27, .17)), E((0, .02, .1), 1, (.14, .18, .12))], tl, pm, res=.012)
    rbox('toilet_tank', (.4, .18, .38), (0, .25, .55), pm, tl, .04)
    sculpt('toilet_seat', [E((0, -.07, .42), 1, (.2, .26, .02))], tl, pm, res=.008)
    for k in range(3): box(f'shower_glass{k}', (.008, .9, 2.0), (1.95 - .002, 1.6 + 0 * k, 1.0), M_glasw(), rt) if k == 0 else None
    box('shower_glass_front', (.9, .008, 2.0), (1.5, 2.05, 1.0), M_glasw(), rt)
    stick('shower_pole', (1.85, 1.15, .9), (1.85, 1.15, 2.0), .012, M_chrome(), rt, 8)
    cyl('shower_head', .1, .02, (1.75, 1.3, 2.05), M_chrome(), rt, 24)
    box('shower_floor', (.9, .9, .03), (1.5, 1.55, .015), mat('AU_ShowerTile', 0x7a7a7c, 0, .4, tex='tile_white_col.jpg'), rt)
    # ---------- lights per room
    downlights(rt, 'dl_living', [(-4.8, -3.8), (-1.6, -3.8), (-4.8, .2), (-1.6, .2)], lights)
    downlights(rt, 'dl_kitchen', [(-5.0, 3.6), (-3.2, 3.6), (-1.4, 3.6), (-1.4, 1.6)], lights)
    downlights(rt, 'dl_bed', [(1.0, -3.6), (4.2, -3.6), (1.0, -1.4), (4.2, -1.4)], lights)
    downlights(rt, 'dl_corr', [(1.0, .25), (3.0, .25), (5.0, .25)], lights)
    downlights(rt, 'dl_room2', [(3.2, 2.4), (4.8, 3.8)], lights)
    downlights(rt, 'dl_bath', [(.4, 2.6), (1.3, 3.8)], lights)
    # ---------- clips
    D = 4.0
    for i, g in enumerate(lights):
        t = .3 + i * .3
        clip(g, 'illuminate', 'scale', [(0, OFF), (t, OFF), (t + .03, (1, 1, 1)), (t + .08, (.3, .3, .3)), (t + .12, (1, 1, 1)), (D, (1, 1, 1))])
    clip(front, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.8, (0, 0, -1.35)), (D, (0, 0, -1.35))])

ASSETS = {'ka_set_aptunit': aptunit}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
