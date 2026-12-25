"""Props HD batch 42 (PC bang / PC방): gaming station with curved monitor, RGB keyboard, mouse, headset and glass-side tower (mouse moves,
fans glow), racing-style gaming chair (swivels and reclines), front counter with POS and snack shelf (bell dings), instant-ramen cooker
(steams), cup ramen tray (lid peels back), self-order kiosk (receipt prints), two-door drink fridge (door opens), vertical neon sign
(flickers on), glass smoking booth (door slides), hero RGB headset (mic flips down), hero mechanical keyboard (keys press),
and a row of three stations with partitions.
All names fictional (KURO).  run: python3 a_props_hd42.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd5 import puffs
from a_props_hd2 import sculpt, E

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PI = math.pi

def M_desk(): return mat('PC_Desk', 0x2a2a2e, 0, .55)
def M_part(): return mat('PC_Partition', 0x1c1c22, 0, .45)
def M_alu(): return mat('PC_Alu', 0xb4b8bc, .9, .3)
def M_red(): return mat('PC_Red', 0xc81e2a, 0, .4)
def M_leather(): return mat('PC_Leather', 0x161618, 0, .5, coat=.15)
def M_glowc(name, col, s=6): return mat(name, col, 0, .3, emit=col, emit_s=s)
def M_white(): return mat('PC_White', 0xeeeeea, 0, .45)

def cyl_uv(ob, z0, z1):
    me = ob.data
    if not me.uv_layers: me.uv_layers.new()
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        us = []
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            us.append(((math.atan2(co.y, co.x) / (2 * PI)) % 1.0, (co.z - z0) / (z1 - z0)))
        m = max(u for u, v in us)
        for li, (u, v) in zip(poly.loop_indices, us):
            uv[li].uv = (u + 1 if m - u > .5 else u, v)
    return ob

RGB = [0xff2a5a, 0xff8a1a, 0xffe02a, 0x3aff6a, 0x2ac8ff, 0x6a5aff, 0xd84aff]

def screen_game(im, d):
    W, H = im.size
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(40 + 120 * t), int(70 + 90 * t), int(150 + 40 * t)) if y < H * .55 else (int(60 + 40 * t), int(90 + 30 * t), 50))
    r = random.Random(3)
    for i in range(7):
        x = r.randint(0, W); h = r.randint(80, 220)
        d.polygon([(x - 140, H * .58), (x, H * .58 - h), (x + 160, H * .58)], fill=(70, 90, 110))
    for i in range(14):
        x = r.randint(0, W); y = r.randint(int(H * .6), H - 40); d.ellipse([x - 26, y - 60, x + 26, y], fill=(30, 80, 40))
        d.rectangle([x - 4, y, x + 4, y + 20], fill=(70, 50, 30))
    d.polygon([(W * .5, H * .62), (W * .47, H * .82), (W * .53, H * .82)], fill=(220, 210, 190))
    d.ellipse([W * .48, H * .57, W * .52, H * .63], fill=(240, 200, 170))
    d.rounded_rectangle([24, 22, 360, 52], 8, fill=(30, 30, 30)); d.rounded_rectangle([28, 26, 280, 48], 6, fill=(220, 40, 50))
    d.rounded_rectangle([24, 58, 360, 80], 8, fill=(30, 30, 30)); d.rounded_rectangle([28, 62, 200, 76], 6, fill=(50, 120, 240))
    d.ellipse([W - 190, 20, W - 24, 186], fill=(20, 30, 30), outline=(200, 200, 200), width=4)
    d.ellipse([W - 112, 98, W - 102, 108], fill=(255, 220, 60))
    for i in range(6): d.rounded_rectangle([W / 2 - 210 + i * 72, H - 84, W / 2 - 150 + i * 72, H - 24], 8, fill=(20, 20, 26), outline=(180, 160, 90), width=3)
    d.text((W / 2, 40), 'KURO QUEST', font=ImageFont.truetype(FB, 34), fill=(255, 240, 200), anchor='mm')

def kb_glow(im, d):
    W, H = im.size
    cols = [(255, 42, 90), (255, 138, 26), (255, 224, 42), (58, 255, 106), (42, 200, 255), (106, 90, 255), (216, 74, 255)]
    for x in range(W):
        t = x / W * (len(cols) - 1); i = int(t); f = t - i; a, b = cols[i], cols[min(i + 1, len(cols) - 1)]
        d.line([(x, 0), (x, H)], fill=tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3)))

def keyboard(name, parent, loc, w=.44, hero=False):
    g = node(name, parent, loc)
    rbox(f'{name}_case', (w, .145, .022), (0, 0, .011), M_blackmatte(), g, .006)
    plane_uv(f'{name}_glow', w - .02, .125, (0, 0, .0222), mat('PC_KbGlow', 0xffffff, 0, .3, tex=_tex('pc_kb_glow.jpg', (512, 32), kb_glow), emit_tex=True, emit=0xffffff, emit_s=3), g, rot=(-PI / 2, 0, 0))
    km = mat('PC_Keycap', 0x18181c, 0, .5)
    rows = [(15, 0), (14, .5), (13, .75), (12, 1.25)]
    ks = (w - .03) / 15.5; keys = []
    for r, (n, off) in enumerate(rows):
        for c in range(n):
            wid = ks * (1.5 if (c == 0 and r > 0) else 1) * .86
            x = -w / 2 + .015 + (c + off) * ks + ks / 2 + (ks * .25 if (c == 0 and r > 0) else 0)
            y = .045 - r * ks
            k = rbox(f'{name}_k{r}_{c}', (wid, ks * .86, .011 if hero else .009), (x, y, .029), km, g, .0015, 2)
            keys.append(k)
    rbox(f'{name}_space', (ks * 6, ks * .86, .009), (-.01, .045 - 4 * ks, .029), km, g, .0015, 2)
    return g, keys

def mouse(name, parent, loc):
    g = node(name, parent, loc)
    sculpt(f'{name}_shell', [E((0, 0, .016), 1, (.031, .062, .02)), E((0, .02, .012), 1, (.028, .03, .016))], g, M_blackgloss(), res=.002)
    box(f'{name}_split', (.0012, .04, .02), (0, -.035, .02), mat('PC_Gap', 0x050505, 0, .8), g)
    cyl(f'{name}_wheel', .006, .006, (-.003, -.03, .03), mat('PC_Wheel', 0x40ff80, 0, .3, emit=0x40ff80, emit_s=4), g, 16, rot=(0, PI / 2, 0))
    torus(f'{name}_logo', .006, .0012, (0, .025, .034), M_glowc('PC_MouseLogo', 0x2ac8ff, 5), g, 24, 6)
    return g

def headset(name, parent, loc, rot=(0, 0, 0), hero=False):
    g = node(name, parent, loc, rot)
    torus(f'{name}_band', .085, .009, (0, 0, .0), M_blackmatte(), g, 40, 10, rot=(PI / 2, 0, PI / 2), arc=PI * 1.08, a0=-PI * .04)
    torus(f'{name}_pad', .078, .007, (0, 0, .0), mat('PC_Pad', 0x2a2a2e, 0, .8), g, 40, 8, rot=(PI / 2, 0, PI / 2), arc=PI * .6, a0=PI * .2)
    for s in (-1, 1):
        cup = node(f'{name}_cup{s}', g, (s * .085, 0, -.02))
        cyl(f'{name}_shell{s}', .048, .03, (0, 0, 0), M_blackgloss(), cup, 40, rot=(0, s * PI / 2, 0))
        torus(f'{name}_cush{s}', .04, .013, (-s * .004, 0, 0), mat('PC_Cushion', 0x141416, 0, .9), cup, 40, 12, rot=(0, PI / 2, 0))
        torus(f'{name}_rgb{s}', .036, .0035, (s * .031, 0, 0), M_glowc('PC_HsRGB', 0xff2a5a, 7), cup, 40, 8, rot=(0, PI / 2, 0))
        text_mesh(f'{name}_logo{s}', 'K', .03, (s * .0315, 0, -.01), M_red(), cup, .001, rot=(PI / 2, 0, s * PI / 2))
    mic = node(f'{name}_mic', g, (-.11, 0, -.03))
    tube(f'{name}_boom', [(0, 0, 0), (0, -.04, -.02), (0, -.085, -.035), (.02, -.12, -.045)], .003, M_blackmatte(), mic, 8)
    sphere(f'{name}_capsule', .008, (.024, -.124, -.046), mat('PC_Foam', 0x222226, 0, .95), mic, 12, 8)
    if hero:
        tube(f'{name}_cable', [(-.088, .01, -.05), (-.09, .03, -.12), (-.07, .06, -.2), (-.03, .07, -.26)], .0022, M_rubber(), g, 8)
    return g, mic

def tower(name, parent, loc):
    g = node(name, parent, loc)
    rbox(f'{name}_case', (.21, .44, .46), (0, 0, .23), M_blackgloss(), g, .008)
    box(f'{name}_glass', (.004, .38, .4), (-.106, 0, .24), mat('PC_TowerGlass', 0x202428, .2, .05, transm=.4, alpha=.45), g)
    for i, z in enumerate((.12, .24, .36)):
        torus(f'{name}_fan{i}', .05, .006, (-.09, .17, z), M_glowc(f'PC_Fan{i}', RGB[(i * 2) % 7], 6), g, 32, 8, rot=(0, PI / 2, 0))
        cyl(f'{name}_hub{i}', .014, .006, (-.09, .17, z), M_blackmatte(), g, 16, rot=(0, PI / 2, 0))
    rbox(f'{name}_gpu', (.16, .3, .05), (-.02, -.02, .2), mat('PC_GPU', 0x303034, .6, .35), g, .004)
    box(f'{name}_gpu_led', (.002, .24, .006), (-.1, -.02, .222), M_glowc('PC_GpuLED', 0x2ac8ff, 6), g)
    rbox(f'{name}_cooler', (.1, .1, .06), (-.04, -.08, .36), M_alu(), g, .01)
    torus(f'{name}_cooler_rgb', .03, .003, (-.091, -.08, .36), M_glowc('PC_CoolRGB', 0xd84aff, 6), g, 32, 6, rot=(0, PI / 2, 0))
    cyl(f'{name}_power', .008, .004, (.06, -.221, .44), M_glowc('PC_Pwr', 0x2ac8ff, 5), g, 16, rot=(PI / 2, 0, 0))
    return g

def monitor(name, parent, loc, w=.64, h=.36):
    g = node(name, parent, loc)
    n = 12; bm = bmesh.new(); L = bm.loops.layers.uv.verify(); R = 1.4
    vs = []
    for i in range(n + 1):
        a = (i / n - .5) * (w / R); x = math.sin(a) * R; y = R - math.cos(a) * R
        vs.append((bm.verts.new((x, y - .001, -h / 2)), bm.verts.new((x, y - .001, h / 2)), i / n))
    for i in range(n):
        f = bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
        for l, c in zip(f.loops, ((vs[i][2], 0), (vs[i + 1][2], 0), (vs[i + 1][2], 1), (vs[i][2], 1))): l[L].uv = c
    bm.normal_update()
    from_bm(f'{name}_screen', bm, mat('PC_Screen', 0xffffff, 0, .15, tex=_tex('pc_game_scr.jpg', (1280, 720), screen_game), emit_tex=True, emit=0xffffff, emit_s=1.4), g)
    bm = bmesh.new(); vb = []
    for i in range(n + 1):
        a = (i / n - .5) * ((w + .02) / R); x = math.sin(a) * R; y = R - math.cos(a) * R
        vb.append((bm.verts.new((x, y + .0, -h / 2 - .012)), bm.verts.new((x, y + .0, h / 2 + .008)), bm.verts.new((x, y + .025, h / 2 + .006)), bm.verts.new((x, y + .025, -h / 2 - .01))))
    for i in range(n):
        for k in range(4):
            bm.faces.new((vb[i][k], vb[i + 1][k], vb[i + 1][(k + 1) % 4], vb[i][(k + 1) % 4]))
    bm.faces.new([vb[0][k] for k in range(4)]); bm.faces.new([vb[n][k] for k in range(4)][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); from_bm(f'{name}_shell', bm, M_blackgloss(), g)
    box(f'{name}_chin_led', (w * .6, .002, .003), (0, -.002, -h / 2 - .011), M_glowc('PC_MonLED', 0xff2a5a, 4), g)
    stick(f'{name}_neck', (0, .08, -h / 2 - .3), (0, .06, -.02), .018, M_alu(), g, 16)
    rbox(f'{name}_foot', (.3, .2, .012), (0, .06, -h / 2 - .3), M_alu(), g, .01)
    return g

# ================================================================ 1. PC bang station
def _station(rt, x0=0.0, tag='', anim=True):
    g = node(f'st{tag}', rt, (x0, 0, 0))
    rbox(f'desk{tag}', (1.0, .7, .03), (0, 0, .74), M_desk(), g, .004)
    box(f'desk_edge{tag}', (1.0, .004, .006), (0, -.352, .742), M_glowc('PC_DeskLED', 0x2ac8ff, 3), g)
    for s in (-1, 1):
        rbox(f'leg{tag}{s}', (.03, .64, .72), (s * .47, 0, .36), M_desk(), g, .004)
        rbox(f'part{tag}{s}', (.02, .62, .5), (s * .51, .02, 1.0), M_part(), g, .004)
        box(f'part_led{tag}{s}', (.022, .58, .004), (s * .51, .02, 1.248), M_glowc('PC_PartLED', 0x6a5aff, 4), g)
    rbox(f'back{tag}', (1.04, .02, .62), (0, .35, 1.06), M_part(), g, .004)
    text_mesh(f'seatno{tag}', f'{12 + int(x0 * 1.04 + .5):02d}', .06, (0, .338, 1.28), M_glowc('PC_SeatNo', 0xffe02a, 4), g, .002)
    monitor(f'mon{tag}', g, (0, .12, 1.12))
    kb, keys = keyboard(f'kb{tag}', g, (-.06, -.18, .755))
    rbox(f'pad{tag}', (.34, .28, .003), (.3, -.16, .7565), mat('PC_MousePad', 0x101012, 0, .9), g, .01)
    ms = mouse(f'mouse{tag}', g, (.3, -.17, .758))
    hk = node(f'hook{tag}', g, (.505, -.1, 1.12))
    stick(f'hook_arm{tag}', (0, 0, 0), (-.06, 0, 0), .006, M_alu(), hk, 8)
    headset(f'hs{tag}', hk, (-.05, 0, -.075), rot=(0, 0, PI / 2))
    tower(f'tw{tag}', g, (.34, .1, 0))
    lathe(f'cup{tag}', [(0, 0), (.035, 0), (.04, .12), (0, .12)], (-.4, -.05, .755), mat('PC_Cup', 0xd84a2a, 0, .35), g, 24)
    if anim:
        D = 4.0
        clip(ms, 'play', 'location', [(0, (.3, -.17, .758)), (.5, (.33, -.16, .758)), (1.0, (.27, -.19, .758)), (1.6, (.31, -.13, .758)), (2.4, (.26, -.17, .758)), (3.2, (.34, -.18, .758)), (D, (.3, -.17, .758))])
        for i, k in enumerate(keys[16:20] + keys[30:33]):
            z0 = k.location[2]; t = .25 + i * .45
            clip(k, 'play', 'location', [(0, tuple(k.location)), (t, tuple(k.location)), (t + .05, (k.location[0], k.location[1], z0 - .004)), (t + .12, tuple(k.location)), (D, tuple(k.location))])
    return g

def pcbang_station(rt):
    _station(rt)

# ================================================================ 2. gaming chair
def gaming_chair(rt):
    for i in range(5):
        a = i * 2 * PI / 5
        stick(f'leg{i}', (0, 0, .1), (math.cos(a) * .33, math.sin(a) * .33, .06), .022, M_blackgloss(), rt, 10)
        sphere(f'caster{i}', .028, (math.cos(a) * .34, math.sin(a) * .34, .028), M_blackmatte(), rt, 16, 10, (1, .6, 1))
    cyl('hub', .05, .05, (0, 0, .07), M_blackgloss(), rt, 24)
    cyl('gas', .022, .28, (0, 0, .1), M_chrome(), rt, 20)
    top = node('top', rt, (0, 0, .4))
    rbox('mech', (.25, .25, .04), (0, 0, .0), M_blackmatte(), top, .005)
    rbox('seat', (.5, .5, .09), (0, 0, .07), M_leather(), top, .04, 4)
    for s in (-1, 1):
        sculpt(f'bolster{s}', [E((s * .22, 0, .12), 1, (.05, .24, .05))], top, M_leather(), res=.008)
        box(f'seat_strip{s}', (.03, .44, .005), (s * .12, 0, .117), M_red(), top)
        arm = node(f'arm{s}', top, (s * .29, .02, 0))
        stick(f'arm_post{s}', (0, 0, .02), (0, 0, .24), .016, M_blackmatte(), arm, 10)
        rbox(f'arm_pad{s}', (.08, .26, .03), (0, 0, .26), M_blackmatte(), arm, .012)
    back = node('back', top, (0, .23, .1))
    rbox('backrest', (.5, .09, .82), (0, .02, .43), M_leather(), back, .04, 4)
    for s in (-1, 1):
        sculpt(f'wing{s}', [E((s * .24, -.02, .38), 1, (.05, .06, .36)), E((s * .26, -.03, .62), 1, (.045, .05, .14))], back, M_leather(), res=.008)
        box(f'back_strip{s}', (.035, .006, .7), (s * .12, -.025, .42), M_red(), back)
    box('cutout_l', (.06, .006, .1), (-.1, -.026, .74), M_blackmatte(), back)
    box('cutout_r', (.06, .006, .1), (.1, -.026, .74), M_blackmatte(), back)
    rbox('head_pillow', (.28, .07, .13), (0, -.06, .72), M_leather(), back, .035, 3)
    rbox('lumbar', (.32, .07, .16), (0, -.06, .22), M_leather(), back, .035, 3)
    text_mesh('logo', 'KURO', .045, (0, -.064, .72), M_red(), back, .001)
    D = 4.0
    clip(top, 'swivel', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, .7)), (2.0, (0, 0, -.5)), (3.0, (0, 0, .2)), (D, (0, 0, 0))])
    clip(back, 'swivel', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.6, (-.35, 0, 0)), (3.0, (-.35, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 3. counter
def _snack(im, d, col, name):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=col)
    d.ellipse([W * .15, H * .35, W * .85, H * .75], fill=(250, 220, 120))
    d.text((W / 2, H * .18), name, font=ImageFont.truetype(FB, 30), fill=(255, 255, 255), anchor='mm')

def pcbang_counter(rt):
    rbox('base', (1.8, .6, 1.0), (0, 0, .5), M_white(), rt, .01)
    rbox('front_panel', (1.7, .02, .7), (0, -.305, .5), mat('PC_Front', 0x1c1c22, 0, .4), rt, .01)
    text_mesh('front_logo', 'KURO PC', .16, (0, -.318, .52), M_glowc('PC_Logo', 0x2ac8ff, 5), rt, .006)
    box('front_led', (1.7, .004, .01), (0, -.316, .16), M_glowc('PC_FrontLED', 0xd84aff, 4), rt)
    rbox('top', (1.9, .7, .04), (0, 0, 1.02), mat('PC_Top', 0x3a3a40, .2, .35, coat=.3), rt, .006)
    pos = node('pos', rt, (-.45, .05, 1.04))
    stick('pos_neck', (0, .04, 0), (0, .02, .2), .02, M_satin(), pos, 12)
    rbox('pos_mon', (.36, .03, .24), (0, 0, .28), M_blackgloss(), pos, .008, rot=(-.15, 0, 0))
    plane_uv('pos_scr', .33, .21, (0, -.017, .28), mat('PC_PosScr', 0xffffff, 0, .2, tex=_tex('pc_pos.jpg', (660, 420), lambda im, d: (d.rectangle([0, 0, 660, 420], fill=(16, 20, 32)), [d.rounded_rectangle([20 + (i % 6) * 106, 60 + (i // 6) * 86, 112 + (i % 6) * 106, 130 + (i // 6) * 86], 8, fill=[(40, 170, 90), (60, 60, 70), (200, 60, 60)][(i * 7) % 3]) or d.text((66 + (i % 6) * 106, 95 + (i // 6) * 86), f'{i + 1:02d}', font=ImageFont.truetype(FB, 28), fill=(255, 255, 255), anchor='mm') for i in range(24)], d.text((330, 28), 'KURO PC  SEATS', font=ImageFont.truetype(FB, 26), fill=(220, 230, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.2), pos, rot=(-.15, 0, 0))
    rbox('card_reader', (.09, .12, .03), (-.12, -.2, 1.055), M_blackgloss(), rt, .008)
    sphere('reader_led', .005, (-.12, -.26, 1.07), M_glowc('PC_ReaderLED', 0x3aff6a, 6), rt, 8, 6)
    rbox('scanner', (.08, .1, .14), (.1, -.15, 1.11), M_blackmatte(), rt, .015, rot=(.3, 0, 0))
    bell = node('bell', rt, (.45, -.2, 1.04))
    lathe('bell_base', [(0, 0), (.04, 0), (.04, .008), (0, .008)], (0, 0, 0), M_blackgloss(), bell, 24)
    dome = node('bell_dome', bell, (0, 0, .008))
    lathe('bell_d', [(.036, 0), (.034, .014), (.024, .03), (.008, .038), (0, .039)], (0, 0, 0), M_chrome(), dome, 32)
    stick('bell_pin', (0, 0, .038), (0, 0, .05), .003, M_chrome(), dome, 8)
    rbox('card_stack', (.09, .055, .02), (.7, -.15, 1.05), mat('PC_Card', 0x2a6ad8, 0, .4), rt, .004)
    # snack shelf behind
    sh = node('shelf', rt, (0, .65, 0))
    rbox('shelf_back', (1.6, .04, 1.9), (0, .18, .95), M_white(), sh, .006)
    cols = [(220, 40, 40), (240, 160, 30), (40, 110, 220), (40, 160, 80), (140, 60, 180), (230, 90, 140)]
    for r in range(4):
        z = .5 + r * .38
        rbox(f'board{r}', (1.6, .34, .02), (0, 0, z), M_white(), sh, .004)
        for c in range(9):
            x = -.7 + c * .175
            if r % 2 == 0:
                k = (r * 9 + c) % 6
                m = mat(f'PC_Snack{k}', 0xffffff, 0, .45, tex=_tex(f'pc_snack{k}.jpg', (200, 260), lambda im, d, k=k: _snack(im, d, cols[k], ['CRUNCH', 'KURO', 'HONEY', 'NORI', 'SPICY', 'CORN'][k])))
                sculpt(f'bag{r}_{c}', [E((x, -.02, z + .14), 1, (.07, .03, .12))], sh, m, res=.006, uv=.12)
            else:
                for j in range(2):
                    lathe(f'noodle{r}_{c}_{j}', [(0, 0), (.04, 0), (.05, .1), (0, .1)], (x + (j - .5) * .075, -.04, z + .01), mat(f'PC_NoodleCup{c % 3}', [0xe83a2a, 0xf0c020, 0x2a2a2a][c % 3], 0, .4), sh, 24)
    D = 2.5
    clip(dome, 'ding', 'location', [(0, (0, 0, .008)), (.5, (0, 0, .008)), (.55, (0, 0, .002)), (.65, (0, 0, .008)), (D, (0, 0, .008))])
    clip(dome, 'ding', 'rotation_euler', [(0, (0, 0, 0)), (.55, (0, 0, 0)), (.7, (.06, 0, 0)), (.85, (-.04, 0, 0)), (1.0, (.02, 0, 0)), (1.2, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 4. ramen cooker
def ramen_cooker(rt):
    bm_ = mat('PC_CookerBody', 0xe8e8e4, 0, .35, coat=.3); rc = mat('PC_Recess', 0x2a2a2c, .4, .35)
    rbox('body_bot', (.34, .38, .05), (0, 0, .025), bm_, rt, .015)
    rbox('body_top', (.34, .38, .21), (0, 0, .395), bm_, rt, .02)
    for sx in (-1, 1): rbox(f'body_side{sx}', (.03, .38, .3), (sx * .155, 0, .17), bm_, rt, .01)
    rbox('body_back', (.34, .12, .3), (0, .13, .17), bm_, rt, .01)
    box('recess_ceiling', (.28, .26, .005), (0, -.06, .288), rc, rt)
    box('recess_back', (.28, .005, .24), (0, .068, .17), rc, rt)
    cyl('plate', .1, .012, (0, -.08, .05), mat('PC_Induction', 0x101012, 0, .15, coat=.6), rt, 40)
    torus('plate_ring', .085, .002, (0, -.08, .063), M_glowc('PC_IndRing', 0xff4a2a, 3), rt, 40, 6)
    rbox('panel', (.34, .1, .08), (0, -.16, .43), mat('PC_Panel', 0x1a1a1c, 0, .3), rt, .01, rot=(.35, 0, 0))
    plane_uv('disp', .1, .036, (-.07, -.215, .44), mat('PC_CookDisp', 0xffffff, 0, .2, tex=_tex('pc_cook_disp.jpg', (300, 110), lambda im, d: (d.rectangle([0, 0, 300, 110], fill=(10, 14, 10)), d.text((150, 55), '03:00', font=ImageFont.truetype(FB, 72), fill=(255, 90, 50), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=2), rt, rot=(.35, 0, 0))
    for i, c in enumerate((0x3aff6a, 0xffe02a, 0xff2a2a)):
        cyl(f'btn{i}', .013, .008, (.04 + i * .04, -.214, .44), mat(f'PC_CookBtn{i}', c, 0, .3, emit=c, emit_s=1.5), rt, 20, rot=(PI / 2 + .35, 0, 0))
    stick('spout', (.0, -.02, .29), (.0, -.08, .265), .008, M_chrome(), rt, 12)
    text_mesh('brand', 'KURO RAMEN', .03, (0, -.191, .34), mat('PC_CookInk', 0xc81e2a, 0, .4), rt, .001)
    bowl = node('bowl', rt, (0, -.08, .062))
    lathe('bowl_m', [(0, 0), (.06, 0), (.085, .09), (.087, .095), (0, .095)], (0, 0, 0), mat('PC_PaperBowl', 0xf4f0e6, 0, .7), bowl, 40, close_top=False)
    cyl('broth', .081, .002, (0, 0, .08), mat('PC_Broth', 0xc84a1a, 0, .15, coat=.6), bowl, 40)
    for i in range(16):
        a = i * 2.4; r = .02 + (i % 4) * .013
        torus(f'noodle{i}', .012, .0022, (math.cos(a) * r, math.sin(a) * r, .082), mat('PC_Noodle', 0xf0d890, 0, .4), bowl, 16, 6, rot=(random.Random(i).uniform(-.4, .4), random.Random(i + 9).uniform(-.4, .4), a))
    sphere('egg', .02, (.03, .02, .084), mat('PC_Egg', 0xfff8e8, 0, .3), bowl, 16, 10, (1, 1, .5))
    sphere('yolk', .009, (.03, .02, .092), mat('PC_Yolk', 0xf0a020, 0, .2), bowl, 12, 8, (1, 1, .6))
    D = 3.0
    puffs(rt, (0, -.08, .16), 6, D, .22, .025, 'steam')

# ================================================================ 5. cup ramen tray
def cup_ramen_tray(rt):
    rbox('tray', (.36, .26, .015), (0, 0, .0075), mat('PC_Tray', 0x3a6ad8, 0, .4), rt, .006)
    cyl_uv(lathe('cup', [(0, 0), (.042, 0), (.058, .1), (.06, .104), (0, .104)], (-.05, 0, .015), mat('PC_CupNoodle', 0xffffff, 0, .45, tex=_tex('pc_cupn.jpg', (600, 200), lambda im, d: (d.rectangle([0, 0, 600, 200], fill=(220, 40, 30)), d.rectangle([0, 150, 600, 200], fill=(250, 250, 250)), d.text((300, 80), 'KURO  SPICY  RAMEN', font=ImageFont.truetype(FB, 44), fill=(255, 240, 120), anchor='mm')))), rt, 48, close_top=False), .0, .104)
    cyl('broth', .056, .002, (-.05, 0, .108), mat('PC_Broth2', 0xc84a1a, 0, .15, coat=.6), rt, 40)
    for i in range(14):
        a = i * 2.4; r = .012 + (i % 4) * .01
        torus(f'nd{i}', .01, .002, (-.05 + math.cos(a) * r, math.sin(a) * r, .11), mat('PC_Noodle2', 0xf0d890, 0, .4), rt, 16, 6, rot=(.3, -.2, a))
    lid = node('lid', rt, (-.05, .06, .119))
    cyl('lid_m', .061, .0015, (0, -.06, 0), mat('PC_Lid', 0xd8d8dc, .5, .35), lid, 40)
    text_mesh('lid_t', 'KURO', .022, (0, -.06, .0018), mat('PC_LidInk', 0xc81e2a, 0, .4), lid, .0004, rot=(0, 0, 0))
    g = node('chop', rt, (.0, .02, .12))
    stick('chop1', (-.12, -.01, 0), (.06, .0, 0), .003, mat('PC_Chop', 0xdcc08a, 0, .6), g, 8)
    stick('chop2', (-.12, .005, 0), (.06, .012, 0), .003, mat('PC_Chop', 0xdcc08a, 0, .6), g, 8)
    rbox('kimchi', (.08, .06, .012), (.1, .06, .021), mat('PC_Kimchi', 0xd83a2a, 0, .4, transm=.2, alpha=.85), rt, .004)
    rbox('danmuji', (.07, .05, .012), (.1, -.03, .021), mat('PC_Danmuji', 0xf0d040, 0, .4, transm=.2, alpha=.85), rt, .004)
    cyl('can', .033, .12, (.13, -.09, .015), mat('PC_Can', 0x2a8ad8, .8, .25), rt, 32)
    torus('can_rim', .03, .003, (.13, -.09, .135), M_alu(), rt, 32, 6)
    D = 3.0
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.4, (1.9, 0, 0)), (2.4, (1.9, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 6. self-order kiosk
def _menu(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 250, 250))
    d.rectangle([0, 0, W, 110], fill=(20, 30, 60)); d.text((W / 2, 55), 'KURO PC  ORDER', font=ImageFont.truetype(FB, 46), fill=(255, 255, 255), anchor='mm')
    items = [('RAMEN', (220, 60, 40)), ('FRIES', (240, 180, 40)), ('TTEOKBOKKI', (200, 40, 60)), ('COLA', (40, 40, 40)), ('HOT DOG', (200, 120, 50)), ('ICE TEA', (120, 80, 40)), ('NACHOS', (240, 200, 80)), ('RICE BOWL', (90, 150, 70))]
    for i, (n, c) in enumerate(items):
        x = 30 + (i % 2) * (W // 2 - 15); y = 140 + (i // 2) * 210
        d.rounded_rectangle([x, y, x + W // 2 - 45, y + 190], 16, fill=(240, 240, 244))
        d.ellipse([x + 60, y + 16, x + W // 2 - 105, y + 130], fill=c)
        d.text((x + (W // 2 - 45) / 2, y + 160), n, font=ImageFont.truetype(FB, 26), fill=(30, 30, 30), anchor='mm')
    d.rounded_rectangle([30, H - 110, W - 30, H - 30], 18, fill=(230, 60, 60)); d.text((W / 2, H - 70), 'PAY  4,500 KR', font=ImageFont.truetype(FB, 40), fill=(255, 255, 255), anchor='mm')

def order_kiosk(rt):
    rbox('foot', (.5, .42, .04), (0, 0, .02), M_blackgloss(), rt, .01)
    rbox('body', (.4, .2, 1.1), (0, .02, .59), M_white(), rt, .02)
    rbox('head', (.46, .08, .78), (0, -.04, 1.42), M_blackgloss(), rt, .02, rot=(.12, 0, 0))
    plane_uv('screen', .4, .7, (0, -.082, 1.42), mat('PC_Menu', 0xffffff, 0, .15, tex=_tex('pc_menu.jpg', (560, 980), _menu), emit_tex=True, emit=0xffffff, emit_s=1.3), rt, rot=(.12, 0, 0))
    rbox('pay_shelf', (.36, .12, .03), (0, -.12, .95), M_blackgloss(), rt, .008, rot=(-.2, 0, 0))
    rbox('card_slot', (.12, .05, .06), (-.08, -.12, .99), M_blackmatte(), rt, .006)
    box('slot_led', (.07, .002, .004), (-.08, -.146, 1.0), M_glowc('PC_SlotLED', 0x3aff6a, 5), rt)
    rbox('nfc', (.1, .08, .005), (.09, -.13, .968), mat('PC_NFC', 0x2a2a2e, 0, .3), rt, .006, rot=(-.2, 0, 0))
    torus('nfc_ring', .022, .0015, (.09, -.13, .972), M_glowc('PC_NFCring', 0x2ac8ff, 4), rt, 32, 6, rot=(-.2, 0, 0))
    box('printer_slot', (.12, .006, .006), (0, -.081, .82), M_blackmatte(), rt)
    rec = node('receipt', rt, (0, -.083, .82))
    plane_uv('receipt_m', .08, .14, (0, 0, 0), mat('PC_Receipt', 0xffffff, 0, .7, tex=_tex('pc_receipt.jpg', (240, 420), lambda im, d: (d.rectangle([0, 0, 240, 420], fill=(250, 250, 246)), d.text((120, 30), 'KURO PC', font=ImageFont.truetype(FB, 26), fill=(20, 20, 20), anchor='mm'), [d.line([(20, 70 + i * 28), (220 - (i * 37) % 70, 70 + i * 28)], fill=(90, 90, 90), width=4) for i in range(9)], d.text((120, 360), 'NO. 27', font=ImageFont.truetype(FB, 40), fill=(20, 20, 20), anchor='mm')))), rec, top=True)
    D = 3.0
    clip(rec, 'print', 'scale', [(0, (1, 1, .01)), (.4, (1, 1, .01)), (1.6, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 7. drink fridge
def drink_fridge(rt):
    W, Dp, H = 1.2, .6, 1.95
    fm = mat('PC_Fridge', 0x202024, .3, .35)
    rbox('cab_back', (W, .04, H), (0, Dp / 2 - .02, H / 2), fm, rt, .01)
    for sx in (-1, 1): rbox(f'cab_side{sx}', (.04, Dp, H), (sx * (W / 2 - .02), 0, H / 2), fm, rt, .01)
    rbox('cab_top', (W, Dp, .06), (0, 0, H - .03), fm, rt, .01)
    rbox('cab_bot', (W, Dp, .12), (0, 0, .06), fm, rt, .01)
    box('vent_grille', (W - .1, .005, .06), (0, -Dp / 2 - .002, .06), mat('PC_Grille', 0x0a0a0a, 0, .8), rt)
    box('inner', (W - .1, .02, H - .3), (0, .26, H / 2 + .02), mat('PC_FridgeIn', 0xf4f4f4, 0, .4), rt)
    rbox('header', (W, .04, .18), (0, -.31, H - .09), M_blackgloss(), rt, .006)
    text_mesh('header_t', 'KURO COLD DRINKS', .07, (0, -.332, H - .12), M_glowc('PC_FridgeLogo', 0x2ac8ff, 5), rt, .002)
    box('light', (W - .14, .02, .01), (0, -.2, H - .2), M_glowc('PC_FridgeLight', 0xf4f8ff, 6), rt)
    cols = [0xd82a2a, 0x2a8ad8, 0x3ab84a, 0xf0c020, 0x8a2ad8, 0xf06a2a]
    for r in range(5):
        z = .22 + r * .32
        box(f'shelf{r}', (W - .12, .48, .01), (0, 0, z), M_glass(), rt)
        for c in range(12):
            x = -W / 2 + .1 + c * .085; k = (r * 3 + c // 2) % 6
            if r % 2:
                cyl(f'can{r}_{c}', .032, .12, (x, -.12, z + .005), mat(f'PC_FCan{k}', cols[k], .8, .25), rt, 20)
            else:
                lathe(f'bottle{r}_{c}', [(0, 0), (.03, 0), (.032, .14), (.014, .2), (.012, .23), (0, .23)], (x, -.12, z + .005), mat(f'PC_Bottle{k}', cols[k], 0, .1, transm=.5, alpha=.75), rt, 16)
    doors = []
    for s in (-1, 1):
        dn = node(f'door{s}', rt, (s * W / 2, -Dp / 2 - .012, H / 2))
        for k, (sz, lc) in enumerate((((W / 2, .03, .06), (-s * W / 4, 0, H / 2 - .05)), ((W / 2, .03, .06), (-s * W / 4, 0, -H / 2 + .05)), ((.05, .03, H - .04), (-s * .025, 0, 0)), ((.05, .03, H - .04), (-s * (W / 2 - .025), 0, 0)))):
            rbox(f'door_frame{s}_{k}', sz, lc, M_blackgloss(), dn, .006)
        box(f'door_glass{s}', (W / 2 - .07, .034, H - .14), (-s * W / 4, 0, 0), mat('PC_DoorGlass', 0xdce6ec, 0, .03, transm=.95, alpha=.12), dn)
        stick(f'door_handle{s}', (-s * (W / 2 - .05), -.03, -.3), (-s * (W / 2 - .05), -.03, .3), .012, M_alu(), dn, 12)
        doors.append(dn)
    D = 3.0
    clip(doors[1], 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.2, (0, 0, -1.6)), (2.2, (0, 0, -1.6)), (D, (0, 0, 0))])

# ================================================================ 8. vertical neon sign
def pcbang_sign(rt):
    rbox('board', (.55, .16, 2.4), (0, 0, 1.2), mat('PC_SignBoard', 0x101018, .3, .4), rt, .02)
    border = []
    for i, (a, b) in enumerate((((-.25, -.085, .05), (.25, -.085, .05)), ((.25, -.085, .05), (.25, -.085, 2.35)), ((.25, -.085, 2.35), (-.25, -.085, 2.35)), ((-.25, -.085, 2.35), (-.25, -.085, .05)))):
        border.append(stick(f'neon{i}', a, b, .012, M_glowc('PC_Neon', 0xff2a8a, 8), rt, 10))
    letters = []
    for i, ch in enumerate('KUROPC'):
        z = 2.05 - i * .34 - (.08 if i >= 4 else 0)
        letters.append(text_mesh(f'l{i}', ch, .3, (0, -.09, z), M_glowc('PC_Letter', 0x2ac8ff if i < 4 else 0xffe02a, 7), rt, .02))
    text_mesh('hrs', '24H', .09, (0, -.09, .14), mat('PC_Hrs', 0xffffff, 0, .3, emit=0xffffff, emit_s=4), rt, .006)
    for k, z in enumerate((.6, 1.8)):
        stick(f'bracket{k}', (0, .08, z), (0, .3, z), .02, M_alu(), rt, 10)
        rbox(f'wallplate{k}', (.2, .02, .2), (0, .3, z), M_alu(), rt, .004)
    D = 3.0
    for i, o in enumerate(letters + border):
        t = .2 + (i % 6) * .12
        clip(o, 'on', 'scale', [(0, (.001,) * 3), (t, (.001,) * 3), (t + .03, (1, 1, 1)), (t + .08, (.001,) * 3), (t + .12, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 9. smoking booth
def smoking_booth(rt):
    W, Dp, H = 1.6, 1.2, 2.3
    rbox('floor', (W, Dp, .05), (0, 0, .025), mat('PC_BoothFloor', 0x3a3a3e, 0, .8), rt, .006)
    rbox('ceiling', (W, Dp, .14), (0, 0, H - .07), M_alu(), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f'post{sx}{sy}', (.05, .05, H - .2), (sx * (W / 2 - .025), sy * (Dp / 2 - .025), H / 2 - .05), M_alu(), rt)
    gm = mat('PC_BoothGlass', 0xb8c8c4, .1, .04, transm=.8, alpha=.3)
    box('glass_back', (W - .1, .012, H - .25), (0, Dp / 2 - .02, H / 2 - .07), gm, rt)
    for s in (-1, 1): box(f'glass_side{s}', (.012, Dp - .1, H - .25), (s * (W / 2 - .02), 0, H / 2 - .07), gm, rt)
    box('glass_front_fixed', (W / 2 - .05, .012, H - .25), (-W / 4, -Dp / 2 + .02, H / 2 - .07), gm, rt)
    door = node('door', rt, (W / 4 - .02, -Dp / 2 - .01, H / 2 - .07))
    box('door_glass', (W / 2 - .05, .012, H - .25), (0, 0, 0), gm, door)
    stick('door_handle', (-W / 4 + .1, -.02, -.25), (-W / 4 + .1, -.02, .25), .012, M_alu(), door, 10)
    box('track', (W - .05, .04, .03), (0, -Dp / 2 - .01, H - .155), M_alu(), rt)
    for k in range(3):
        box(f'band{k}', (W - .12, .002, .05), (0, -Dp / 2 + .012, .9 + k * .08), mat('PC_Frost', 0xffffff, 0, .5, alpha=.6), rt)
    cyl('vent', .2, .04, (0, 0, H - .18), mat('PC_Vent', 0x2a2a2e, .5, .4), rt, 40)
    for i in range(12):
        a = i * 2 * PI / 12
        box(f'vane{i}', (.17, .008, .03), (math.cos(a) * .1, math.sin(a) * .1, H - .2), M_alu(), rt, rot=(0, .4, a))
    text_mesh('sign', 'SMOKING ZONE', .07, (0, -Dp / 2 - .002, 2.0), mat('PC_SmokeSign', 0xff3a2a, 0, .4, emit=0xff3a2a, emit_s=2), rt, .002)
    ash = node('ashtray', rt, (.3, .2, 0))
    cyl('ash_post', .05, .9, (0, 0, .05), M_satin(), ash, 24)
    lathe('ash_top', [(0, 0), (.13, 0), (.14, .03), (.12, .035), (0, .02)], (0, 0, .95), M_satin(), ash, 40)
    D = 3.5
    clip(door, 'open', 'location', [(0, (W / 4 - .02, -Dp / 2 - .01, H / 2 - .07)), (.4, (W / 4 - .02, -Dp / 2 - .01, H / 2 - .07)), (1.4, (-W / 4 + .05, -Dp / 2 - .03, H / 2 - .07)), (2.4, (-W / 4 + .05, -Dp / 2 - .03, H / 2 - .07)), (D, (W / 4 - .02, -Dp / 2 - .01, H / 2 - .07))])

# ================================================================ 10. hero headset
def headset_rgb(rt):
    st = node('stand', rt)
    lathe('stand_base', [(0, 0), (.07, 0), (.07, .012), (.02, .02), (0, .02)], (0, 0, 0), M_blackgloss(), st, 40)
    stick('stand_post', (0, 0, .02), (0, 0, .25), .01, M_alu(), st, 16)
    sculpt('stand_saddle', [E((0, 0, .26), 1, (.012, .05, .012))], st, M_blackmatte(), res=.003)
    g, mic = headset('hs', rt, (0, 0, .175), rot=(0, 0, PI / 2), hero=True)
    D = 3.0
    clip(mic, 'mic', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.2, (1.1, 0, 0)), (2.2, (1.1, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 11. hero keyboard
def rgb_keyboard(rt):
    kb, keys = keyboard('kb', rt, (0, 0, 0), w=.44, hero=True)
    rbox('wrist', (.44, .07, .018), (0, -.115, .009), mat('PC_Wrist', 0x18181c, 0, .9), rt, .008)
    tube('cable', [(0, .075, .012), (0, .12, .01), (.04, .2, .006), (.12, .24, .005)], .0028, mat('PC_Braid', 0x2a2a2e, 0, .7), rt, 8)
    for i in range(3):
        cyl(f'ind{i}', .002, .001, (.17 + i * .012, .066, .022), M_glowc('PC_KbInd', 0x3aff6a, 5), rt, 8)
    D = 3.0
    for i, k in enumerate(keys[16:22] + keys[30:34] + keys[44:47]):
        z0 = k.location[2]; t = .2 + i * .2
        clip(k, 'type', 'location', [(0, tuple(k.location)), (t, tuple(k.location)), (t + .04, (k.location[0], k.location[1], z0 - .004)), (t + .1, tuple(k.location)), (D, tuple(k.location))])

# ================================================================ 12. row of three stations
def pcbang_row(rt):
    for i in range(3):
        _station(rt, (i - 1) * 1.04, f'_{i}', anim=(i == 1))
    rbox('floor', (3.2, 1.6, .02), (0, -.2, .01), mat('PC_Carpet', 0x24242c, 0, .95), rt, .004)
    for i in range(3):
        box(f'ceil_lamp{i}', (.6, .08, .03), ((i - 1) * 1.04, -.1, 2.3), M_glowc('PC_CeilLamp', 0xd8e0ff, 3), rt)
        stick(f'lamp_wire{i}', ((i - 1) * 1.04, -.1, 2.315), ((i - 1) * 1.04, -.1, 2.6), .002, M_blackmatte(), rt, 6)

_NAMES = ('pcbang_station', 'gaming_chair', 'pcbang_counter', 'ramen_cooker', 'cup_ramen_tray', 'order_kiosk', 'drink_fridge', 'pcbang_sign',
          'smoking_booth', 'headset_rgb', 'rgb_keyboard', 'pcbang_row')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
