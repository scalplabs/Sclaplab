"""Props HD batch 23 (crime & investigation): crime-scene tape (tape flutters), evidence markers (camera flash pops), evidence bags,
polygraph (styluses scribble, paper scrolls), fingerprint kit (brush dusts), judge gavel (strikes), ransom note collage,
HD binoculars (focus wheel turns), walkie-talkie (LED blinks), UV forensic lamp (sweeps, prints glow), police badge wallet (flips open),
stakeout kit (donut box opens).  All names/logos fictional (KURO).  run: python3 a_props_hd23.py [name ...]"""
import sys, os, math, random, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut, M_leather)
from a_props_hd2 import sculpt, E
from a_props_hd3 import _tex

DJ = '/usr/share/fonts/truetype/dejavu/'
FB = DJ + 'DejaVuSans-Bold.ttf'

def ribbon(name, pts, width, m, parent, rep=1.0, twist=None):
    """flat strip through pts (vertical width), UV u = length / rep, v = 0..1"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    L = [0.0]
    for i in range(1, len(pts)): L.append(L[-1] + (Vector(pts[i]) - Vector(pts[i - 1])).length)
    top, bot = [], []
    for i, p in enumerate(pts):
        up = Vector((0, 0, width / 2))
        if twist: up = Vector((0, math.sin(twist[i]) * width / 2, math.cos(twist[i]) * width / 2))
        top.append(bm.verts.new(Vector(p) + up)); bot.append(bm.verts.new(Vector(p) - up))
    for i in range(len(pts) - 1):
        f = bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
        for l, (u, v) in zip(f.loops, ((L[i], 0), (L[i + 1], 0), (L[i + 1], 1), (L[i], 1))): l[uv].uv = (u / rep, v)
    o = from_bm(name, bm, m, parent); shade(o, True, 0); return o

def flat_uv(name, w, h, loc, m, parent, rot=(0, 0, 0)):
    """w x h plane in local xz (facing -y) with full 0..1 UVs"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    vs = [bm.verts.new((x, 0, z)) for x, z in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    f = bm.faces.new(vs)
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
    o = from_bm(name, bm, m, parent); o.location = loc; o.rotation_euler = rot; return o

# ---------------------------------------------------------------- textures
def _tape(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(246, 206, 20))
    f = ImageFont.truetype(FB, int(H * .62))
    for k in range(2):
        x = 30 + k * W // 2; d.text((x, H * .16), 'KURO POLICE LINE', font=f, fill=(20, 20, 20))
    for y in (0, H - 5): d.rectangle([0, y, W, y + 4], fill=(20, 20, 20))

def _poly(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(246, 244, 236))
    for x in range(0, W, 16): d.line([x, 0, x, H], fill=(214, 226, 214) if x % 80 else (170, 200, 170), width=1)
    for y in range(0, H, 16): d.line([0, y, W, y], fill=(214, 226, 214) if y % 80 else (170, 200, 170), width=1)
    rnd = random.Random(3)
    for ch, (y0, amp, fr, col) in enumerate(((60, 18, .05, (30, 30, 160)), (150, 30, .021, (160, 30, 30)), (240, 12, .09, (30, 120, 30)), (330, 40, .012, (30, 30, 30)))):
        pts = []
        for x in range(0, W, 3):
            spike = 2.8 if 520 < x < 600 else 1.0
            pts.append((x, y0 + spike * amp * math.sin(x * fr * (1 + .3 * spike)) + rnd.uniform(-2, 2) * spike))
        d.line(pts, fill=col, width=2)

def _print(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 250, 248))
    f = ImageFont.truetype(FB, 22); d.text((20, 14), 'KURO FORENSIC  CASE 23-0417', font=f, fill=(30, 30, 30))
    for k in range(4):
        cx, cy = 80 + k * 120, 170
        d.rectangle([cx - 52, cy - 70, cx + 52, cy + 70], outline=(120, 120, 120), width=2)
        for r in range(4, 48, 5):
            d.ellipse([cx - r * .75, cy - r, cx + r * .75, cy + r * 1.15], outline=(30, 30, 30), width=2)
        d.text((cx - 12, cy + 76), 'LRMI'[k], font=f, fill=(60, 60, 60))

def _ransom(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(244, 240, 228))
    fonts = [DJ + n for n in ('DejaVuSans-Bold.ttf', 'DejaVuSerif-Bold.ttf', 'DejaVuSansMono-Bold.ttf', 'DejaVuSerif.ttf', 'DejaVuSans.ttf')]
    fonts += [p for p in glob.glob('/usr/share/fonts/truetype/liberation/*.ttf')][:6]
    rnd = random.Random(11)
    lines = ['WE HAVE', 'THE CAT.', '100,000 KURO', 'BY FRIDAY.', 'NO POLICE!']
    y = 60
    for ln in lines:
        x = 50
        for ch in ln:
            if ch == ' ': x += 34; continue
            sz = rnd.randint(54, 92); f = ImageFont.truetype(rnd.choice(fonts), sz)
            bg = rnd.choice([(255, 255, 255), (250, 230, 120), (200, 220, 250), (30, 30, 30), (240, 160, 160), (180, 230, 180), (250, 250, 250)])
            fg = (240, 240, 240) if bg == (30, 30, 30) else rnd.choice([(20, 20, 20), (180, 20, 20), (20, 40, 150), (20, 20, 20)])
            bw = int(sz * .78); bh = int(sz * 1.12); yy = y + rnd.randint(-8, 8)
            d.rectangle([x, yy, x + bw, yy + bh], fill=bg, outline=(200, 196, 186))
            d.text((x + 6, yy + 2), ch, font=f, fill=fg)
            x += bw + rnd.randint(2, 8)
        y += 150

def _idcard(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(236, 240, 246))
    d.rectangle([0, 0, W, 60], fill=(20, 40, 100))
    f = ImageFont.truetype(FB, 34); f2 = ImageFont.truetype(FB, 24)
    d.text((20, 12), 'KURO METROPOLITAN POLICE', font=f, fill=(255, 255, 255))
    d.rectangle([24, 90, 184, 290], fill=(150, 160, 175)); d.ellipse([64, 120, 144, 200], fill=(90, 96, 110)); d.ellipse([44, 200, 164, 320], fill=(90, 96, 110))
    for k, t in enumerate(('DETECTIVE', 'K. MINSU', 'NO. 0417-23')): d.text((210, 110 + k * 50), t, font=f2, fill=(20, 30, 60))

def _donut_box(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 240, 232))
    for x in range(0, W, 64): d.rectangle([x, 0, x + 31, H], fill=(240, 120, 160))
    f = ImageFont.truetype(FB, 90); d.rectangle([W * .18, H * .36, W * .82, H * .64], fill=(255, 255, 255)); d.text((W * .23, H * .39), 'KURO DONUT', font=f, fill=(200, 40, 100))

def tex(name, size, fn): return _tex(name, size, fn)

# ================================================================ 1. crime-scene tape
def crime_tape(rt):
    tm = mat('CT_Tape', 0xffffff, 0, .35, tex=tex('hd_police_tape.jpg', (1536, 96), _tape), double=True)
    posts = [(-1.4, 0), (0, -.35), (1.4, 0)]
    for k, (x, y) in enumerate(posts):
        cyl(f'base{k}', .16, .05, (x, y, 0), M_blackgloss(), rt, 32, r2=.14)
        cyl(f'post{k}', .025, .95, (x, y, .05), M_chrome(), rt, 20)
        cyl(f'cap{k}', .04, .06, (x, y, 1.0), M_blackgloss(), rt, 24)
    for k in range(2):
        (x0, y0), (x1, y1) = posts[k], posts[k + 1]
        pv = node(f'span{k}', rt, (x0, y0, .96))
        pts, tw = [], []
        for i in range(25):
            t = i / 24
            pts.append((t * (x1 - x0), t * (y1 - y0), -.09 * math.sin(math.pi * t)))
            tw.append(.25 * math.sin(math.pi * t) * math.sin(t * 9 + k))
        ribbon(f'tape{k}', pts, .075, tm, pv, 1.6, tw)
        D = 2.0
        clip(pv, 'flutter', 'rotation_euler', [(i * .25, (.06 * math.sin(i * 1.7 + k), 0, 0)) for i in range(9)])
    # loose tail fluttering off the last post
    tl = node('tail', rt, (1.4, 0, .9))
    pts = [(.0, i * .04, -i * .06) for i in range(9)]
    ribbon('tape_tail', pts, .075, tm, tl, 1.6, [i * .25 for i in range(9)])
    clip(tl, 'flutter', 'rotation_euler', [(i * .25, (.2 * math.sin(i * 2.1), 0, .25 * math.sin(i * 1.3))) for i in range(9)])

# ================================================================ 2. evidence markers
def evidence_markers(rt):
    ym = mat('EM_Yellow', 0xf6c81a, 0, .35, coat=.4); bm_ = mat('EM_Black', 0x141414, 0, .4)
    rnd = random.Random(4)
    spots = [(-.6, -.2), (-.2, .3), (.25, -.35), (.55, .15), (.1, .7), (-.7, .55)]
    for k, (x, y) in enumerate(spots):
        mk = node(f'marker{k}', rt, (x, y, 0), (0, 0, rnd.uniform(-.5, .5)))
        p = extrude_shape(f'tent{k}', [(-.07, 0), (.07, 0), (.03, .13), (-.03, .13)], .1, ym, mk); bevel(p, .004, 2)
        text_mesh(f'num{k}', str(k + 1), .07, (0, -.0505, .055), bm_, mk, .0006)
        text_mesh(f'numb{k}', str(k + 1), .07, (0, .0505, .055), bm_, mk, .0006, (math.pi / 2, 0, math.pi))
    # items marked
    rbox('phone', (.075, .15, .008), (-.6, -.05, .004), M_blackgloss(), rt, .006, 2, (0, 0, .4))
    rbox('phone_crack', (.07, .145, .0005), (-.6, -.05, .0085), mat('EM_Crack', 0x2a3a4a, 0, .05, coat=1), rt, .004, 1, (0, 0, .4))
    lathe('cup', [(0, 0), (.04, 0), (.05, .12), (0, .12)], (-.2, .48, .05), mat('EM_Cup', 0xf6f2ea, 0, .5), rt, 24, close_top=False).rotation_euler = (math.pi / 2, 0, .8)
    blob_pts = [(math.cos(a) * (.16 + .05 * math.sin(a * 5)), math.sin(a) * (.1 + .04 * math.cos(a * 3))) for a in [i * .26 for i in range(24)]]
    sp = mesh_obj('spill', [(x - .05, y + .55, .001) for x, y in blob_pts], [tuple(range(24))], mat('EM_Coffee', 0x3a2414, 0, .05, coat=1), rt)
    for k in range(5):
        fp = sculpt(f'footprint{k}', [E((.2 + k * .12, -.2 + (k % 2) * .1 - k * .02, 0), 1, (.045, .11, .003)), E((.2 + k * .12, -.2 + (k % 2) * .1 - k * .02 + .1, 0), 1, (.035, .04, .003))],
                    rt, mat('EM_Mud', 0x4a3a2a, 0, .9), .005, uv=.05)
    sculpt('glove', [E((.55, .32, .015), 1, (.06, .09, .015)), E((.56, .43, .015), 1, (.03, .05, .012), (0, 0, .2))], rt, mat('EM_Glove', 0x2a6ad8, 0, .5), .005, uv=.05)
    rbox('key', (.02, .06, .004), (.1, .55, .002), M_brass(), rt, .002)
    # photographer flash: glow pops
    fl = node('flash', rt, (0, -1.2, .9))
    sphere('flash_glow', .12, (0, 0, 0), M_glow('EM_Flash', 0xffffff, 40), fl, 16, 8)
    clip(fl, 'flash', 'scale', [(0, (.001, .001, .001)), (.5, (.001, .001, .001)), (.53, (1, 1, 1)), (.6, (.001, .001, .001)), (1.5, (.001, .001, .001)), (1.53, (1, 1, 1)), (1.6, (.001, .001, .001)), (2.0, (.001, .001, .001))], linear=True)
    rest(0)

# ================================================================ 3. evidence bags
def evidence_bags(rt):
    rbox('table', (1.2, .7, .04), (0, 0, .74), mat('EB_Steel', 0xb8bcc2, .9, .35, rtex='brushed_rgh.jpg'), rt, .01)
    for k in range(4): stick(f'tleg{k}', ((k % 2 - .5) * 1.1, (k // 2 - .5) * .6, 0), ((k % 2 - .5) * 1.1, (k // 2 - .5) * .6, .72), .02, M_satin(), rt, 8)
    bagm = mat('EB_Bag', 0xf4f6f8, 0, .15, transm=.85, alpha=.55, double=True)
    redm = mat('EB_Seal', 0xc81a1a, 0, .4)
    items = [('phone', (-.38, -.12)), ('ring', (0, -.15)), ('key', (.36, -.1)), ('letter', (-.2, .18)), ('pill', (.2, .17))]
    for k, (it, (x, y)) in enumerate(items):
        b = node(f'bag{k}', rt, (x, y, .76), (0, 0, random.Random(k).uniform(-.25, .25)))
        rbox(f'bag_m{k}', (.24, .3, .012), (0, 0, .006), bagm, b, .006, 2)
        rbox(f'bag_strip{k}', (.24, .05, .0125), (0, .12, .0063), redm, b, .003, 1)
        text_mesh(f'bag_txt{k}', 'EVIDENCE', .028, (0, .12, .0127), mat('EB_White', 0xffffff, 0, .4), b, .0003, (0, 0, 0))
        rbox(f'bag_label{k}', (.16, .06, .0005), (0, -.1, .0123), M_paper(), b, .002, 1)
        for j in range(3): rbox(f'bag_line{k}{j}', (.12, .003, .0002), (0, -.085 - j * .014, .0128), M_blackmatte(), b, .0005, 1)
        if it == 'phone': rbox(f'it{k}', (.07, .14, .008), (0, .0, .006), M_blackgloss(), b, .006, 2)
        elif it == 'ring': torus(f'it{k}', .012, .0025, (0, 0, .004), M_gold(), b, 24, 8); sphere(f'gem{k}', .005, (0, .013, .006), mat('EB_Gem', 0xe8f6ff, 0, .02, transm=1, ior=2.4), b, 12, 6)
        elif it == 'key': rbox(f'it{k}', (.025, .07, .004), (0, 0, .004), M_brass(), b, .002, 1)
        elif it == 'letter': rbox(f'it{k}', (.15, .1, .002), (0, 0, .003), M_paper(), b, .0005, 1, (0, 0, .2))
        else:
            for j in range(4): sculpt(f'pill{k}{j}', [E((-.03 + j * .02, 0, .006), 1, (.008, .004, .004))], b, mat('EB_Pill', 0xf2f2f2, 0, .4), .0015, uv=.02)
    rbox('clipboard', (.22, .3, .01), (.4, .2, .765), M_walnut(), rt, .004, 2, (0, 0, -.3))
    rbox('form', (.2, .26, .002), (.4, .19, .771), M_paper(), rt, .001, 1, (0, 0, -.3))
    cyl('pen', .005, .14, (.55, .05, .77), mat('EB_Pen', 0x1a3a8a, 0, .3), rt, 12, rot=(0, math.pi / 2, .4))
    lathe('lamp_shade', [(0, .1), (.12, 0), (.11, -.005), (0, .09)], (-.45, .2, 1.25), M_blackmatte(), rt, 32)
    tube('lamp_arm', [Vector((-.55, .3, .76)), Vector((-.6, .3, 1.1)), Vector((-.45, .2, 1.35))], .012, M_blackmatte(), rt, 8)
    sphere('lamp_bulb', .03, (-.45, .2, 1.27), M_glow('EB_Bulb', 0xfff2d8, 8), rt, 16, 8)

# ================================================================ 4. polygraph
def polygraph(rt):
    case = mat('PG_Case', 0x5a4a3a, 0, .4, ntex='leather_brown_nrm.jpg')
    rbox('case_base', (.62, .42, .1), (0, 0, .05), case, rt, .015)
    rbox('panel', (.58, .38, .01), (0, 0, .1), mat('PG_Panel', 0x2a2e34, .5, .4), rt, .004)
    lid = node('lid', rt, (0, .21, .1), (-1.9, 0, 0))
    rbox('lid_m', (.62, .42, .05), (0, -.21, .025), case, lid, .015)
    papm = mat('PG_Paper', 0xffffff, 0, .6, tex=tex('hd_polygraph.jpg', (900, 400), _poly))
    sc = node('paper_scroll', rt, (0, -.02, .108))
    pp = flat_uv('paper', .62, .28, (0, 0, 0), papm, sc, (-math.pi / 2, 0, 0))
    cyl('roll_in', .03, .3, (.29, -.02, .1), M_paper(), rt, 24, rot=(math.pi / 2, 0, 0)).location = (.29, .13, .13)
    rbox('mask_l', (.2, .32, .006), (-.25, -.02, .111), mat('PG_Panel', 0x2a2e34, .5, .4), rt, .003)
    styl = []
    for k in range(4):
        s = node(f'stylus{k}', rt, (.12, .13, .125 - 0 * k))
        s.location = (.12, -.13 + k * .065 + .0, .125)
        stick(f'arm{k}', (0, 0, 0), (-.16, -.0, 0), .002, M_satin(), s, 4)
        cyl(f'pen{k}', .003, .012, (-.16, 0, -.012), mat(f'PG_Ink{k}', [0x1e1ea0, 0xa01e1e, 0x1e781e, 0x1e1e1e][k], 0, .4), s, 8)
        cyl(f'pivot{k}', .008, .012, (0, 0, -.006), M_chrome(), s, 12)
        styl.append(s)
    for k in range(4): cyl(f'knob{k}', .012, .015, (-.2 + k * .06, -.17, .105), M_blackgloss(), rt, 16)
    # sensors
    tube('cable1', [Vector((.31, -.1, .06)), Vector((.5, -.2, .03)), Vector((.6, -.4, .02))], .004, M_blackmatte(), rt, 6)
    torus('chest_tube', .08, .012, (.65, -.45, .012), mat('PG_Tube', 0x4a4a4e, 0, .6), rt, 32, 8)
    rbox('bp_cuff', (.2, .09, .025), (.4, -.5, .013), mat('PG_Cuff', 0x1a3a6a, 0, .7, ntex='fabric_gray_nrm.jpg'), rt, .01)
    sphere('bulb', .03, (.5, -.62, .03), mat('PG_Bulb', 0x1a1a1a, 0, .5), rt, 16, 10, (1, 1.4, 1))
    tube('cable2', [Vector((.31, -.05, .06)), Vector((.45, -.3, .02)), Vector((.4, -.5, .02))], .003, M_blackmatte(), rt, 6)
    for j in range(2): cyl(f'finger_clip{j}', .012, .03, (.2 + j * .05, -.4, .012), mat('PG_Clip', 0xd8d8d8, .6, .3), rt, 12, rot=(0, math.pi / 2, 0))
    D = 2.0
    clip(sc, 'record', 'location', [(0, (0, -.02, .108)), (D, (-.12, -.02, .108))], linear=True)
    for k, s in enumerate(styl):
        clip(s, 'record', 'rotation_euler', [(i * .1, (0, 0, .12 * math.sin(i * (1.3 + k * .7)) * (2.5 if 10 < i < 14 else 1))) for i in range(21)], linear=True)

# ================================================================ 5. fingerprint kit
def fingerprint_kit(rt):
    case = mat('FK_Case', 0x1a1a1e, .3, .4)
    rbox('case_bot', (.5, .32, .07), (0, 0, .035), case, rt, .012)
    rbox('foam', (.47, .29, .01), (0, 0, .07), mat('FK_Foam', 0x2a2a2e, 0, .95, ntex='sand_nrm.jpg', nstr=2), rt, .004)
    lid = node('lid', rt, (0, .16, .07), (-1.75, 0, 0))
    rbox('lid_m', (.5, .32, .04), (0, -.16, .02), case, lid, .012)
    for s in (-1, 1): rbox(f'latch{s}', (.04, .01, .02), (s * .15, -.165, .05), M_chrome(), rt, .003)
    lathe('jar_black', [(0, 0), (.035, 0), (.035, .07), (.03, .075), (0, .075)], (-.15, .05, .075), mat('FK_JarB', 0x0e0e10, 0, .3, coat=.6), rt, 24)
    lathe('jar_white', [(0, 0), (.035, 0), (.035, .07), (.03, .075), (0, .075)], (-.06, .05, .075), mat('FK_JarW', 0xf0f0f0, 0, .3, coat=.6), rt, 24)
    for k, c in enumerate((0x0e0e10, 0xd8d8d8)): text_mesh(f'jar_lbl{k}', 'POWDER', .012, (-.15 + k * .09, .014, .11), mat('FK_LblTxt', 0xd81a1a, 0, .4), rt, .0003)
    card = mat('FK_Card', 0xffffff, 0, .6, tex=tex('hd_fingerprint_card.jpg', (520, 300), _print))
    flat_uv('print_card', .22, .127, (.13, .06, .0755), card, rt, (-math.pi / 2, 0, 0))
    flat_uv('print_card2', .22, .127, (.14, .0, .0765), card, rt, (-math.pi / 2, 0, .15))
    for k in range(3): rbox(f'lift_tape{k}', (.06, .025, .002), (.15 + k * .065, -.1, .076), mat('FK_Tape', 0xf6f6f6, 0, .1, transm=.6, alpha=.6), rt, .001, 1)
    # brush
    br = node('brush', rt, (-.1, -.08, .1), (0, 1.0, .3))
    cyl('handle', .007, .16, (0, 0, 0), M_walnut(), br, 12)
    cyl('ferrule', .008, .02, (0, 0, -.02), M_brass(), br, 12)
    rnd = random.Random(2)
    for j in range(40):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0, .006)
        stick(f'bristle{j}', (math.cos(a) * rr, math.sin(a) * rr, -.02), (math.cos(a) * (rr * 3.5 + .006), math.sin(a) * (rr * 3.5 + .006), -.07), .0007, mat('FK_Bristle', 0x3a2a1a, 0, .8), br, 3)
    mg = node('magnifier', rt, (.0, -.4, .02))
    torus('mg_rim', .05, .005, (0, 0, .0), M_blackgloss(), mg, 40, 8)
    cyl('mg_lens', .05, .004, (0, 0, -.002), M_glass(), mg, 40)
    stick('mg_handle', (0, -.055, 0), (0, -.17, 0), .009, M_blackgloss(), mg, 12)
    # a glass with dusted print
    lathe('glass', [(0, 0), (.035, 0), (.042, .12), (.04, .12), (.033, .004), (0, .004)], (.35, -.35, 0), mat('FK_Glass', 0xffffff, 0, .02, transm=1, double=True), rt, 32)
    sculpt('dusted_print', [E((.35, -.393, .07), 1, (.012, .002, .016))], rt, mat('FK_Dust', 0x6a6a6e, 0, .9, alpha=.8), .0015, uv=.02)
    clip(br, 'dust', 'rotation_euler', [(i * .15, (0, 1.0 + .15 * math.sin(i * 1.6), .3 + .5 * math.sin(i * .9))) for i in range(14)])

# ================================================================ 6. judge gavel
def judge_gavel(rt):
    wm = M_walnut()
    lathe('block', [(0, 0), (.09, 0), (.095, .01), (.095, .035), (.08, .045), (0, .045)], (0, 0, 0), wm, rt, 48)
    gv = node('gavel', rt, (.2, 0, .083))
    hd = node('head', gv, (-.2, 0, 0))
    lathe('head_m', [(0, -.07), (.03, -.07), (.035, -.06), (.03, -.045), (.037, -.03), (.037, .03), (.03, .045), (.035, .06), (.03, .07), (0, .07)], (0, 0, 0), wm, hd, 32).rotation_euler = (math.pi / 2, 0, 0)
    for s in (-1, 1): torus(f'band{s}', .036, .003, (0, s * .05, 0), M_brass(), hd, 32, 6, (math.pi / 2, 0, 0))
    lathe('handle', [(0, 0), (.011, 0), (.013, .05), (.011, .15), (.014, .2), (0, .2)], (0, 0, 0), wm, gv, 24).rotation_euler = (0, -math.pi / 2, 0)
    rbox('nameplate', (.32, .05, .07), (0, -.25, .035), wm, rt, .008, 3, (-.3, 0, 0))
    text_mesh('np_txt', 'JUDGE  KURO', .028, (0, -.2754, .0429), M_gold(), rt, .0006, (math.pi / 2 - .3, 0, 0))
    rbox('book', (.25, .34, .06), (-.35, .2, .03), mat('JG_Book', 0x5a1a1a, 0, .5, ntex='leather_brown_nrm.jpg'), rt, .006, 2, (0, 0, .2))
    rbox('book_pages', (.235, .33, .05), (-.345, .2, .03), M_paper(), rt, .003, 1, (0, 0, .2))
    D = 1.6
    up = (0, .55, 0); hit = (0, 0, 0)
    clip(gv, 'strike', 'rotation_euler', [(0, up), (.25, hit), (.35, (0, .1, 0)), (.55, hit), (.75, up), (D, up)])
    rest(.25)

# ================================================================ 7. ransom note
def ransom_note(rt):
    rbox('desk', (1.0, .7, .03), (0, 0, .015), M_walnut(), rt, .006)
    note = mat('RN_Note', 0xffffff, 0, .8, tex=tex('hd_ransom.jpg', (1024, 820), _ransom))
    flat_uv('note', .3, .24, (0, -.02, .031), note, rt, (-math.pi / 2, 0, .08))
    rnd = random.Random(7)
    for k in range(4):
        rbox(f'mag{k}', (.22, .29, .008), (.3, .1, .035 + k * .009), mat(f'RN_Mag{k}', [0xd81a5a, 0x1a6ad8, 0xf2c21a, 0x2ac86a][k], 0, .3, coat=.6), rt, .002, 1, (0, 0, rnd.uniform(-.2, .2)))
    rbox('mag_cut', (.22, .29, .008), (.3, .1, .072), mat('RN_MagTop', 0xf6f2ea, 0, .4), rt, .002, 1, (0, 0, .1))
    for k in range(10):
        rbox(f'scrap{k}', (rnd.uniform(.02, .04), rnd.uniform(.025, .045), .0005), (rnd.uniform(-.4, .45), rnd.uniform(-.3, .3), .031), mat(f'RN_Scrap{k % 4}', [0xffffff, 0xf2e078, 0xc8dcf8, 0xf0a0a0][k % 4], 0, .5), rt, .0002, 1, (0, 0, rnd.uniform(0, 3)))
    sc = node('scissors', rt, (-.3, .15, .035), (0, 0, .6))
    for s in (-1, 1):
        b = node(f'sc_blade{s}', sc, (0, 0, s * .002), (0, 0, s * .12))
        extrude_shape(f'sc_bl{s}', [(0, -.005), (.13, 0), (0, .005)], .002, M_chrome(), b).rotation_euler = (math.pi / 2, 0, 0)
        torus(f'sc_ring{s}', .022, .005, (-.035, s * .02, 0), mat('RN_Handle', 0xd81a1a, 0, .4), b, 24, 6)
    cyl('glue', .014, .09, (-.1, .25, .03), mat('RN_Glue', 0xf6f6f6, 0, .4), rt, 16, rot=(0, math.pi / 2, .3))
    cyl('glue_cap', .015, .025, (-.05, .265, .03), mat('RN_GlueCap', 0x8a3ac8, 0, .4), rt, 16, rot=(0, math.pi / 2, .3))
    sculpt('glove', [E((.15, -.22, .045), 1, (.06, .09, .014)), E((.2, -.14, .045), 1, (.025, .05, .012), (0, 0, -.4))], rt, mat('RN_Glove', 0xf2f2f6, 0, .5), .005, uv=.05)
    rbox('envelope', (.24, .14, .004), (-.25, -.2, .033), mat('RN_Env', 0xd8c8a0, 0, .6), rt, .001, 1, (0, 0, -.15))

# ================================================================ 8. HD binoculars
def hd_binoculars(rt):
    body = mat('BN_Armor', 0x2a2e2a, 0, .7, ntex='leather_black_nrm.jpg', nstr=1.5)
    bn = node('bino', rt, (0, 0, .05))
    for s in (-1, 1):
        lathe(f'barrel{s}', [(0, 0), (.03, 0), (.032, .02), (.036, .06), (.04, .09), (.042, .14), (0, .14)], (s * .05, -.07, 0), body, bn, 40).rotation_euler = (-math.pi / 2, 0, 0)
        cyl(f'obj_rim{s}', .044, .012, (s * .05, .07, 0), M_blackgloss(), bn, 40, rot=(-math.pi / 2, 0, 0))
        cyl(f'obj_lens{s}', .038, .003, (s * .05, .081, 0), mat('BN_Coat', 0x3a6a8a, .2, .02, coat=1), bn, 40, rot=(-math.pi / 2, 0, 0))
        lathe(f'eyecup{s}', [(.018, 0), (.024, 0), (.026, .03), (.02, .03)], (s * .042, -.07, 0), M_rubber(), bn, 32, close_top=False, close_bot=False).rotation_euler = (math.pi / 2, 0, 0)
        cyl(f'eye_lens{s}', .017, .002, (s * .042, -.098, 0), mat('BN_Eye', 0x1a2a3a, .2, .02, coat=1), bn, 32, rot=(math.pi / 2, 0, 0))
    rbox('bridge', (.06, .07, .02), (0, -.03, .02), mat('BN_Metal', 0x3a3a3e, .7, .35), bn, .006)
    stick('hinge', (0, -.08, .02), (0, .03, .02), .01, mat('BN_Metal', 0x3a3a3e, .7, .35), bn, 16)
    fw = node('focus', bn, (0, -.04, .038))
    cyl('focus_m', .016, .03, (-.015, 0, 0), M_rubber(), fw, 24, rot=(0, math.pi / 2, 0))
    for k in range(12): rbox(f'knurl{k}', (.03, .003, .002), (0, math.cos(k * .524) * .016, math.sin(k * .524) * .016), M_rubber(), fw, .0006, 1, (k * .524, 0, 0))
    text_mesh('brand', 'KURO 10x42', .01, (.05, .0, .043), mat('BN_Txt', 0xd8d8d8, 0, .4), bn, .0003, (0, 0, 0))
    tube('strap', [Vector((-.09, -.04, .07)), Vector((-.13, -.1, .012)), Vector((-.17, -.22, .006)), Vector((-.05, -.3, .006)), Vector((.12, -.26, .006)), Vector((.15, -.12, .01)), Vector((.09, -.04, .07))], .006, mat('BN_Strap', 0x1a1a1a, 0, .7), rt, 6)
    D = 2.0
    clip(fw, 'focus', 'rotation_euler', [(0, (0, 0, 0)), (1, (2.2, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 9. walkie-talkie
def hd_walkie_talkie(rt):
    bm_ = mat('WT_Body', 0x1a1c1e, 0, .45, ntex='leather_black_nrm.jpg', nstr=.4)
    wt = node('radio', rt, (0, 0, 0), (-.08, 0, .3))
    rbox('body', (.065, .04, .16), (0, 0, .08), bm_, wt, .012, 3)
    rbox('battery', (.06, .025, .14), (0, .025, .075), mat('WT_Batt', 0x2a2c2e, 0, .5), wt, .008)
    stick('antenna', (.018, 0, .16), (.018, 0, .29), .006, M_rubber(), wt, 10)
    sphere('ant_tip', .008, (.018, 0, .29), M_rubber(), wt, 12, 6)
    cyl('knob_vol', .009, .02, (-.015, 0, .16), mat('WT_Knob', 0xf28a1a, 0, .4), wt, 16)
    for k in range(10): rbox(f'kn_rib{k}', (.002, .002, .018), (-.015 + math.cos(k * .628) * .009, math.sin(k * .628) * .009, .17), mat('WT_Knob', 0xf28a1a, 0, .4), wt, .0005, 1)
    for i in range(5):
        for j in range(3): cyl(f'grille{i}{j}', .003, .004, (-.016 + j * .016, -.0205, .05 + i * .011), M_blackmatte(), wt, 8, rot=(math.pi / 2, 0, 0))
    rbox('lcd', (.045, .003, .025), (0, -.0205, .125), mat('WT_LCD', 0x2a4a2a, 0, .2, emit=0x8ae88a, emit_s=.6), wt, .002)
    text_mesh('lcd_txt', 'CH 07', .009, (0, -.0225, .122), mat('WT_LCDTxt', 0x0e1a0e, 0, .5), wt, .0002)
    rbox('ptt', (.006, .03, .05), (-.035, 0, .1), mat('WT_PTT', 0x3a3a3e, 0, .5), wt, .003)
    text_mesh('logo', 'KURO', .01, (0, -.0207, .025), mat('WT_Logo', 0xc8c8c8, .6, .3), wt, .0002)
    led = node('led', wt, (.005, -.005, .162))
    sphere('led_off', .004, (0, 0, 0), mat('WT_LedOff', 0x3a0a0a, 0, .3), wt, 10, 6).location = (.005, -.005, .162)
    sphere('led_on', .0045, (0, 0, 0), M_glow('WT_Led', 0xff2a1a, 25), led, 10, 6)
    clip(led, 'blink', 'scale', [(0, (1, 1, 1)), (.25, (1, 1, 1)), (.27, (.01, .01, .01)), (.5, (.01, .01, .01)), (.52, (1, 1, 1)), (1.0, (1, 1, 1))], linear=True)
    tube('clip', [Vector((-.02, .04, .14)), Vector((0, .045, .145)), Vector((.02, .04, .14))], .003, M_satin(), wt, 6)

# ================================================================ 10. UV forensic lamp
def uv_lamp(rt):
    lp = node('lamp', rt, (0, -.5, .9), (-2.4, 0, 0))
    cyl('body', .025, .2, (0, 0, -.2), mat('UL_Body', 0x1a1a1e, .5, .4, rtex='brushed_rgh.jpg'), lp, 24)
    cyl('head', .04, .06, (0, 0, 0), mat('UL_Head', 0x2a2a2e, .6, .35), lp, 32, r2=.03)
    cyl('lens', .036, .004, (0, 0, .06), M_glow('UL_Lens', 0x9a4aff, 12), lp, 32)
    for k in range(8): rbox(f'grip{k}', (.052, .052, .004), (0, 0, -.18 + k * .016), M_rubber(), lp, .002, 1)
    cyl('beam', .04, .95, (0, 0, .06), mat('UL_Beam', 0x8a3aff, 0, .5, emit=0x8a3aff, emit_s=1.5, alpha=.08, double=True), lp, 32, r2=.25, cap=False)
    pm = M_glow('UL_Print', 0x7aff6a, 3)
    def disc(n, x, y, rx, ry, rot=0):
        c = cyl(n, 1, .002, (x, y, .011), pm, rt, 24); c.scale = (rx, ry, 1); c.rotation_euler = (0, 0, rot)
    for k in range(4):
        x = -.35 + k * .22; y = .15 + (k % 2) * .12
        disc(f'shoe{k}', x, y, .04, .1); disc(f'heel{k}', x, y + .13, .032, .035)
    disc('palm', .45, .45, .06, .07)
    for f in range(4): disc(f'finger{f}', .45 + (f - 1.5) * .028, .55 + (0 if f in (0, 3) else .012), .011, .04)
    disc('thumb', .38, .44, .012, .035, .7)
    rbox('floor_tile', (1.6, 1.4, .01), (0, .2, .005), mat('UL_Floor', 0x2a2a30, 0, .7, ntex='concrete_nrm.jpg'), rt, .003)
    D = 3.0
    clip(lp, 'sweep', 'rotation_euler', [(0, (-2.4, 0, .45)), (1.5, (-2.4, 0, -.45)), (D, (-2.4, 0, .45))])

# ================================================================ 11. police badge wallet
def police_badge(rt):
    lm = mat('PB_Leather', 0x1a1410, 0, .5, ntex='leather_black_nrm.jpg')
    bot = node('wallet_bottom', rt, (0, 0, .006))
    rbox('wb', (.11, .085, .008), (0, -.0425, 0), lm, bot, .004)
    top = node('wallet_top', rt, (0, 0, .006))
    rbox('wt', (.11, .085, .008), (0, .0425, 0), lm, top, .004)
    card = mat('PB_ID', 0xffffff, 0, .5, tex=tex('hd_police_id.jpg', (640, 400), _idcard))
    flat_uv('id_card', .095, .06, (0, .044, .0045), card, top, (-math.pi / 2, 0, 0))
    rbox('window', (.098, .064, .001), (0, .044, .0048), mat('PB_Window', 0xffffff, 0, .05, transm=.9, alpha=.2), top, .001, 1)
    gm = mat('PB_Gold', 0xd8a838, 1, .25, coat=.4)
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = .04 if i % 2 == 0 else .019
        pts.append((math.cos(a) * r, math.sin(a) * r))
    st = extrude_shape('star', pts, .004, gm, bot); st.location = (0, -.044, .006); bevel(st, .0012, 2); st.rotation_euler = (math.pi / 2, 0, 0)
    cyl('star_center', .017, .003, (0, -.044, .007), mat('PB_Blue', 0x1a3a8a, .4, .3, coat=.6), bot, 32)
    text_mesh('star_txt', 'KURO', .008, (0, -.044, .0102), gm, bot, .0004, (0, 0, 0))
    for k in range(5): sphere(f'star_ball{k}', .0035, (math.cos(math.pi / 2 + k * 1.2566) * .041, -.044 + math.sin(math.pi / 2 + k * 1.2566) * .041, .008), gm, bot, 10, 6)
    clip(top, 'flip', 'rotation_euler', [(0, (math.pi - .03, 0, 0)), (.3, (math.pi - .03, 0, 0)), (.9, (1.2, 0, 0)), (2.0, (1.2, 0, 0))])
    rest(2.0)

# ================================================================ 12. stakeout kit
def stakeout_kit(rt):
    rbox('seat', (.6, .5, .08), (0, 0, .04), mat('SO_Seat', 0x2a2a2e, 0, .8, ntex='fabric_gray_nrm.jpg'), rt, .03)
    bx = node('donut_box', rt, (-.08, .0, .08))
    box_m = mat('SO_Box', 0xffffff, 0, .7, tex=tex('hd_donut_box.jpg', (768, 512), _donut_box))
    rbox('box_bot', (.3, .3, .06), (0, 0, .03), mat('SO_BoxIn', 0xf6eee6, 0, .8), bx, .003, 1)
    lid = node('lid', bx, (0, .15, .06))
    rbox('lid_m', (.3, .3, .006), (0, -.15, .003), mat('SO_BoxIn', 0xf6eee6, 0, .8), lid, .002, 1)
    flat_uv('lid_print', .29, .29, (0, -.15, .0065), box_m, lid, (-math.pi / 2, 0, 0))
    glaze = [0xf27aa8, 0x5a3014, 0xffffff, 0xf2c21a]
    for k in range(4):
        x, y = (k % 2 - .5) * .14, (k // 2 - .5) * .14
        torus(f'donut{k}', .042, .022, (x, y, .085), mat('SO_Dough', 0xd8a060, 0, .6), bx, 32, 16)
        torus(f'glaze{k}', .042, .0225, (x, y, .1), mat(f'SO_Glaze{k}', glaze[k], 0, .25, coat=.6), bx, 32, 16).scale = (1, 1, .5)
        rnd = random.Random(k)
        if k != 1:
            for j in range(10):
                a = rnd.uniform(0, 6.28); rr = .042 + rnd.uniform(-.012, .012)
                rbox(f'spr{k}{j}', (.008, .002, .002), (x + math.cos(a) * rr, y + math.sin(a) * rr, .111), mat(f'SO_Spr{j % 3}', [0x2a8aff, 0xffe21a, 0x3ac86a][j % 3], 0, .4), bx, .0008, 1, (0, 0, rnd.uniform(0, 3)))
    lathe('thermos', [(0, 0), (.04, 0), (.042, .02), (.042, .24), (.036, .26), (.032, .28), (0, .28)], (.2, .12, .08), mat('SO_Thermos', 0x2a5a3a, .7, .3, coat=.4), rt, 32)
    cyl('thermos_cup', .038, .06, (.2, .12, .36), M_satin(), rt, 32)
    cam = node('camera', rt, (.15, -.12, .08), (0, 0, -.4))
    rbox('cam_body', (.14, .08, .1), (0, 0, .05), M_blackmatte(), cam, .012)
    rbox('cam_grip', (.04, .09, .1), (.065, -.005, .05), M_rubber(), cam, .012)
    lathe('telelens', [(0, 0), (.035, 0), (.035, .12), (.045, .14), (.05, .28), (.055, .3), (0, .3)], (0, -.04, .055), mat('SO_Lens', 0xe8e8e2, .2, .35), cam, 40).rotation_euler = (math.pi / 2, 0, 0)
    torus('lens_ring', .046, .003, (0, -.2, .055), mat('SO_Red', 0xc81a1a, 0, .4), cam, 32, 6, (math.pi / 2, 0, 0))
    cyl('lens_glass', .05, .003, (0, -.341, .055), mat('SO_LensG', 0x1a3a5a, .3, .02, coat=1), cam, 40, rot=(math.pi / 2, 0, 0))
    rbox('notebook', (.12, .17, .012), (-.18, -.17, .086), mat('SO_Note', 0x2a3a6a, 0, .6), rt, .003, 1, (0, 0, .3))
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.0, (-1.9, 0, 0)), (2.0, (-1.9, 0, 0))])
    rest(2.0)

for _k in ('crime_tape', 'evidence_markers', 'evidence_bags', 'polygraph', 'fingerprint_kit', 'judge_gavel', 'ransom_note', 'hd_binoculars',
           'hd_walkie_talkie', 'uv_lamp', 'police_badge', 'stakeout_kit'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('crime_tape', 'evidence_markers', 'evidence_bags', 'polygraph', 'fingerprint_kit', 'judge_gavel', 'ransom_note',
                                            'hd_binoculars', 'hd_walkie_talkie', 'uv_lamp', 'police_badge', 'stakeout_kit')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
