"""Props HD batch 39 (dental clinic / 치과): dental chair with light arm (reclines, lamp swings), instrument tray (mirror + probe lift),
giant tooth model (opens to show roots), dental X-ray viewer (light flickers on), suction + water unit (spits a jet),
braces model jaw (opens), toothbrush stand with brushing motion, reception desk with number display (ticks up),
waiting room bench with magazine rack, sterilizer cabinet (door opens, glow), dentist stool (spins), tooth fairy box (lid pops).
All names fictional (KURO).  run: python3 a_props_hd39.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PI = math.pi

def M_vinyl(c=0x2aa8b8): return mat(f'DC_Vinyl{c:x}', c, 0, .35, coat=.4, ntex='leather_black_nrm.jpg', nstr=.3)
def M_white(): return mat('DC_White', 0xf4f6f6, 0, .3, coat=.3)
def M_enamel(): return mat('DC_Enamel', 0xf6f2e6, 0, .15, coat=.8, transm=.05)
def M_gum(): return mat('DC_Gum', 0xd86a78, 0, .3, coat=.6)
def M_steel(): return mat('DC_Steel', 0xc4c8cc, .95, .25)

def tooth(name, parent, loc, s=1.0, molar=False, rot=(0, 0, 0)):
    """a tooth: crown + two roots (molar) or one tapered root"""
    t = node(name, parent, loc, rot)
    if molar:
        sculpt(f'{name}_crown', [E((0, 0, 0), 1, (.5 * s, .45 * s, .38 * s)), E((.2 * s, .18 * s, .3 * s), 1, (.18 * s, .16 * s, .14 * s)), E((-.2 * s, .18 * s, .3 * s), 1, (.18 * s, .16 * s, .14 * s)),
                                    E((.2 * s, -.18 * s, .3 * s), 1, (.18 * s, .16 * s, .14 * s)), E((-.2 * s, -.18 * s, .3 * s), 1, (.18 * s, .16 * s, .14 * s))], t, M_enamel(), max(.0012, .012 * s), uv=s)
        for x in (-.2, .2): sculpt(f'{name}_root{x}', [E((x * s, 0, -.35 * s), 1, (.16 * s, .2 * s, .32 * s)), E((x * 1.3 * s, 0, -.65 * s), 1, (.08 * s, .1 * s, .16 * s))], t, mat('DC_Root', 0xe8dcc2, 0, .35), max(.0012, .012 * s), uv=s)
    else:
        sculpt(f'{name}_crown', [E((0, 0, .1 * s), 1, (.32 * s, .15 * s, .42 * s))], t, M_enamel(), max(.0012, .01 * s), uv=s)
        sculpt(f'{name}_root', [E((0, 0, -.35 * s), 1, (.16 * s, .12 * s, .45 * s))], t, mat('DC_Root', 0xe8dcc2, 0, .35), max(.0012, .01 * s), uv=s)
    return t

# ================================================================ 1. dental chair
def dental_chair(rt):
    w = M_white(); v = M_vinyl()
    lathe('base', [(0, 0), (.3, 0), (.32, .03), (.2, .06), (0, .06)], (0, 0, 0), w, rt, 48)
    stick('column', (0, 0, .05), (0, 0, .42), .09, w, rt, 24)
    seat = node('seat', rt, (0, 0, .45))
    rbox('seat_pan', (.55, .55, .1), (0, 0, .05), v, seat, .04)
    back = node('back', seat, (0, .26, .08))
    rbox('back_pad', (.52, .08, .7), (0, .0, .35), v, back, .04, rot=(-.18, 0, 0))
    rbox('head_rest', (.28, .1, .2), (0, -.04, .78), v, back, .05, rot=(-.3, 0, 0))
    legr = node('leg_rest', seat, (0, -.27, .05))
    rbox('leg_pad', (.48, .6, .08), (0, -.28, -.05), v, legr, .04, rot=(.45, 0, 0))
    for s in (-1, 1): rbox(f'arm{s}', (.07, .4, .05), (s * .3, .02, .22), v, seat, .02)
    # light arm
    stick('pole', (.42, .25, 0), (.42, .25, 1.75), .03, w, rt, 16)
    lam = node('lamp_arm', rt, (.42, .25, 1.75))
    stick('arm_a', (0, 0, 0), (-.35, -.45, .05), .025, w, lam, 12)
    lh = node('lamp_head', lam, (-.35, -.45, .05))
    rbox('lamp_body', (.36, .12, .1), (0, 0, -.05), w, lh, .04)
    rbox('lamp_lens', (.3, .08, .01), (0, 0, -.1), mat('DC_LampLens', 0xfff4dc, 0, .1, emit=0xfff2d8, emit_s=8), lh, .02)
    # side unit with tray holder and spittoon
    stick('unit_post', (-.38, -.05, .45), (-.38, -.05, .8), .025, w, rt, 12)
    lathe('spittoon', [(0, 0), (.07, 0), (.11, .07), (.1, .075), (.06, .01), (0, .01)], (-.4, -.05, .8), mat('DC_Bowl', 0x7ad0e0, 0, .1, coat=.8), rt, 32)
    stick('cup_fill', (-.32, -.07, .9), (-.36, -.06, .88), .006, M_steel(), rt, 8)
    lathe('cup', [(0, 0), (.025, 0), (.03, .07), (0, .07)], (-.33, -.12, .8), mat('DC_Cup', 0xa8e4f0, 0, .2, alpha=.8), rt, 24, close_top=False)
    D = 4.0
    clip(back, 'recline', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (-1.0, 0, 0)), (2.8, (-1.0, 0, 0)), (D, (0, 0, 0))])
    clip(legr, 'recline', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (-.4, 0, 0)), (2.8, (-.4, 0, 0)), (D, (0, 0, 0))])
    clip(seat, 'recline', 'location', [(0, (0, 0, .45)), (1.5, (0, 0, .55)), (2.8, (0, 0, .55)), (D, (0, 0, .45))])
    clip(lam, 'recline', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (0, 0, -.25)), (2.8, (0, 0, -.25)), (D, (0, 0, 0))])

# ================================================================ 2. instrument tray
def instrument_tray(rt):
    rbox('tray', (.32, .22, .015), (0, 0, .0075), M_steel(), rt, .004)
    tools = []
    names = ('mirror', 'probe', 'tweezers', 'excavator', 'scaler')
    for k, nm in enumerate(names):
        g = node(nm, rt, (-.1 + k * .05, 0, .022), (0, 0, .05 * (k - 2)))
        knurled = mat('DC_Knurl', 0xb8bcc0, .95, .45, ntex='metal_knurl_nrm.jpg' if os.path.exists(os.path.join(TEX, 'metal_knurl_nrm.jpg')) else None)
        stick(f'{nm}_h', (0, -.07, 0), (0, .07, 0), .0045, knurled, g, 10)
        if nm == 'mirror':
            stick('mir_neck', (0, -.07, 0), (0, -.095, .004), .0015, M_steel(), g, 6)
            cyl('mir_disc', .011, .002, (0, -.105, .005), M_chrome(), g, 24, rot=(.2, 0, 0))
        elif nm == 'tweezers':
            for s in (-1, 1): stick(f'tw{s}', (s * .002, -.07, 0), (s * .0005, -.11, .002), .0012, M_steel(), g, 4)
        else:
            tube(f'{nm}_tip', [Vector((0, -.07, 0)), Vector((0, -.09, .002)), Vector((0, -.1, .009)), Vector((.003, -.103, .012))], .0011, M_steel(), g, 6)
        tools.append(g)
    rbox('bib', (.12, .16, .002), (0, .2, .001), mat('DC_Bib', 0x7ac8e8, 0, .8), rt, .001)
    for k in range(4): cyl(f'cotton{k}', .005, .03, (.12 + k * .012, .2, .005), mat('DC_Cotton', 0xfafafa, 0, .95), rt, 10, rot=(PI / 2, 0, 0))
    D = 2.5
    for k in (0, 1):
        g = tools[k]; z0 = g.location[:]
        clip(g, 'pick', 'location', [(0, z0), (.4 + k * .6, z0), (.8 + k * .6, (z0[0], z0[1] - .04, .12)), (1.3 + k * .4, (z0[0], z0[1] - .04, .12)), (min(D, 1.7 + k * .4), z0), (D, z0)])

# ================================================================ 3. giant tooth model (opens)
def tooth_model(rt):
    rbox('stand', (.3, .3, .03), (0, 0, .015), mat('DC_StandBlue', 0x2a6ab0, 0, .35, coat=.4), rt, .01)
    stick('stand_post', (0, 0, .03), (0, 0, .12), .012, M_steel(), rt, 12)
    g = node('model', rt, (0, 0, .35))
    s = .25
    halves = []
    for side in (-1, 1):
        h = node(f'half{side}', g, (0, 0, 0))
        sculpt(f'crown{side}', [E((side * .12 * s, 0, 0), 1, (.25 * s, .45 * s, .38 * s)), E((side * .2 * s, .18 * s, .3 * s), 1, (.18 * s, .16 * s, .14 * s)), E((side * .2 * s, -.18 * s, .3 * s), 1, (.18 * s, .16 * s, .14 * s))], h, M_enamel(), .006, uv=.2)
        sculpt(f'root{side}', [E((side * .2 * s, 0, -.38 * s), 1, (.14 * s, .2 * s, .34 * s)), E((side * .26 * s, 0, -.68 * s), 1, (.07 * s, .1 * s, .16 * s))], h, mat('DC_Root', 0xe8dcc2, 0, .35), .006, uv=.2)
        # cut faces: dentin + pulp
        box(f'dentin{side}', (.004, .19, .2), (side * .002, 0, -.0), mat('DC_Dentin', 0xf0d8a0, 0, .5), h)
        sculpt(f'pulp{side}', [E((side * .006, 0, .0), 1, (.006, .05, .06)), E((side * .03, 0, -.12), 1, (.006, .015, .07))], h, mat('DC_Pulp', 0xd03a4a, 0, .4, coat=.5), .002, uv=.1)
        halves.append(h)
    D = 4.0
    for k, h in enumerate(halves):
        sd = -1 if k == 0 else 1
        clip(h, 'open', 'location', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.6, (sd * .06, 0, 0)), (3.0, (sd * .06, 0, 0)), (D, (0, 0, 0))])
        clip(h, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.6, (0, sd * .3, 0)), (3.0, (0, sd * .3, 0)), (D, (0, 0, 0))])

# ================================================================ 4. X-ray viewer
def xray_viewer(rt):
    rbox('frame', (.62, .05, .42), (0, 0, .21), M_white(), rt, .01)
    def _xr(im, d):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(14, 16, 20))
        for k in range(14):
            x = 70 + k * (W - 140) / 13; up = k % 2 == 0
            for row, y0 in ((0, H * .32), (1, H * .62)):
                w = 40 + 14 * (abs(k - 6.5) < 3)
                d.rounded_rectangle([x - w / 2, y0 - 46, x + w / 2, y0 + 40], 16, fill=(200, 204, 210))
                d.line([(x, y0 + (40 if row == 0 else -46)), (x, y0 + (140 if row == 0 else -140))], fill=(150, 154, 160), width=16)
        d.ellipse([W * .25, H * .05, W * .75, H * .2], outline=(90, 94, 100), width=6)
        d.text((24, H - 50), 'KURO DENTAL  R', font=ImageFont.truetype(FB, 30), fill=(230, 230, 230))
    tex = _tex('dc_xray.jpg', (1024, 640), _xr)
    scr = plane_uv('film', .58, .37, (0, -.026, .21), mat('DC_Film', 0xffffff, 0, .3, tex=tex, emit_tex=True, emit=0xffffff, emit_s=.2), rt)
    glow = plane_uv('backlight', .58, .37, (0, -.024, .21), mat('DC_Backlight', 0xf4f8ff, 0, .3, emit=0xeef4ff, emit_s=3), rt)
    rbox('switch', (.03, .01, .02), (.27, -.03, .03), M_blackmatte(), rt, .003)
    D = 2.5
    clip(glow, 'flicker', 'scale', [(0, (.01, .01, .01)), (.3, (.01, .01, .01)), (.35, (1, 1, 1)), (.45, (.01, .01, .01)), (.55, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 5. suction + water unit
def suction_unit(rt):
    w = M_white()
    rbox('cab', (.35, .3, .7), (0, 0, .35), w, rt, .02)
    rbox('top', (.4, .34, .03), (0, 0, .715), mat('DC_TopGrey', 0x9aa4aa, 0, .4), rt, .01)
    hoses = []
    for k, (col, x) in enumerate(((0x3a8ad0, -.12), (0xe8e8e8, -.04), (0x8a8a8a, .04), (0x3aa04a, .12))):
        g = node(f'hose{k}', rt, (x, -.15, .7))
        tube(f'h{k}', [Vector((0, 0, 0)), Vector((0, -.06, -.1)), Vector((0, -.08, -.3)), Vector((0, -.04, -.45)), Vector((0, -.02, -.35))], .007, mat(f'DC_Hose{k}', col, 0, .4), g, 8)
        stick(f'hp{k}', (0, -.02, -.35), (0, -.02, -.22), .009, M_steel(), g, 10)
        hoses.append(g)
    sp = node('sprayer', rt, (0, -.25, .78))
    stick('spr_body', (0, 0, 0), (0, -.12, .02), .009, M_steel(), sp, 10)
    jet = node('jet', sp, (0, -.13, .02))
    stick('jet_m', (0, 0, 0), (0, -.25, -.05), .004, mat('DC_Jet', 0xd8f0ff, 0, .05, transm=.8, alpha=.7), jet, 6)
    D = 2.0
    clip(jet, 'spray', 'scale', [(0, (1, .01, 1)), (.4, (1, .01, 1)), (.6, (1, 1, 1)), (1.4, (1, 1, 1)), (1.6, (1, .01, 1)), (D, (1, .01, 1))])
    clip(hoses[0], 'spray', 'rotation_euler', [(i * D / 8, (.05 * math.sin(i), 0, 0)) for i in range(9)])

# ================================================================ 6. braces jaw model
def braces_jaw(rt):
    rbox('base', (.24, .2, .02), (0, 0, .01), mat('DC_BaseBlk', 0x2a2a2a, 0, .4), rt, .006)
    def arch(prefix, parent, z, up):
        for k in range(12):
            a = PI * (k + .5) / 12; x = math.cos(a) * .08; y = -math.sin(a) * .07 + .03
            molar = k < 3 or k > 8
            tooth(f'{prefix}{k}', parent, (x, y, z + (.006 if up else -.006)), .03 if molar else .026, molar, (0 if up else PI, 0, PI / 2 - a))
            if not molar or True:
                rbox(f'{prefix}br{k}', (.006, .003, .006), (x * 1.08, y * 1.08 - .002 + .0025, z + (.002 if up else -.002)), M_steel(), parent, .001, rot=(0, 0, PI / 2 - a))
        pts = [Vector((math.cos(PI * (k + .5) / 12) * .087, -math.sin(PI * (k + .5) / 12) * .076 + .03, z)) for k in range(12)]
        tube(f'{prefix}wire', pts, .0011, M_steel(), parent, 6)
    lo = node('lower', rt, (0, 0, .03))
    sculpt('gum_lo', [E((math.cos(PI * (k + .5) / 12) * .08, -math.sin(PI * (k + .5) / 12) * .07 + .03, .006), 1, (.022, .022, .014)) for k in range(12)], lo, M_gum(), .0025, uv=.1)
    arch('lt', lo, .022, True)
    up = node('upper', rt, (0, .09, .08))
    up2 = node('upper_g', up, (0, -.09, 0))
    sculpt('gum_up', [E((math.cos(PI * (k + .5) / 12) * .08, -math.sin(PI * (k + .5) / 12) * .07 + .03, .016), 1, (.022, .022, .014)) for k in range(12)], up2, M_gum(), .0025, uv=.1)
    arch('ut', up2, .0, False)
    stick('hinge', (-.1, .09, .06), (.1, .09, .06), .006, M_steel(), rt, 10)
    D = 2.5
    clip(up, 'chomp', 'rotation_euler', [(0, (0, 0, 0)), (.6, (.6, 0, 0)), (1.2, (0, 0, 0)), (1.6, (.5, 0, 0)), (2.0, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 7. toothbrush stand (brushing)
def toothbrush_stand(rt):
    lathe('cup', [(0, 0), (.035, 0), (.04, .1), (.038, .1), (.033, .005), (0, .005)], (0, 0, 0), mat('DC_CupMint', 0x9ae0d0, 0, .2, coat=.6), rt, 32, close_top=False)
    brushes = []
    for k, col in enumerate((0x2a8ad0, 0xe84a6a)):
        g = node(f'brush{k}', rt, (.0 + k * .012, 0, .02), (0, .12 - k * .24, 0))
        stick(f'handle{k}', (0, 0, 0), (0, 0, .17), .006, mat(f'DC_BrushH{k}', col, 0, .3, coat=.5), g, 10)
        rbox(f'head{k}', (.012, .008, .03), (0, 0, .19), mat(f'DC_BrushH{k}', col, 0, .3, coat=.5), g, .003)
        for j in range(12): stick(f'brist{k}{j}', (((j % 3) - 1) * .003, -.003, .178 + (j // 3) * .007), (((j % 3) - 1) * .003, -.014, .178 + (j // 3) * .007), .0013, mat('DC_Bristle', 0xf4f4f4 if j % 2 else 0x6ad0f0, 0, .5), g, 4)
        brushes.append(g)
    sculpt('paste', [E((.1, 0, .016), 1, (.02, .06, .016))], rt, mat('DC_Paste', 0xf2f2ee, 0, .35, coat=.4), .002, uv=.05)
    cyl('paste_cap', .009, .015, (.1, -.065, .016), mat('DC_PasteCap', 0x2a6ab0, 0, .3), rt, 16, rot=(PI / 2, 0, 0))
    # a free brush that brushes the air (for hand-held shots)
    fb = node('free_brush', rt, (-.32, 0, .1), (0, PI / 2, 0))
    stick('fb_h', (0, 0, 0), (0, 0, .17), .006, mat('DC_BrushG', 0x3aa04a, 0, .3, coat=.5), fb, 10)
    rbox('fb_head', (.012, .008, .03), (0, 0, .19), mat('DC_BrushG', 0x3aa04a, 0, .3, coat=.5), fb, .003)
    D = 1.0
    clip(fb, 'brush', 'location', [(i * D / 8, (-.32 + .015 * math.sin(i * PI / 2), 0, .1)) for i in range(9)])

# ================================================================ 8. reception desk + number display
def dental_reception(rt):
    w = M_white()
    rbox('desk', (1.6, .6, 1.05), (0, 0, .525), mat('DC_DeskWood', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.3), rt, .02)
    rbox('desk_top', (1.7, .66, .04), (0, 0, 1.07), w, rt, .01)
    rbox('logo_band', (1.2, .005, .2), (0, -.302, .8), mat('DC_Mint', 0x3ac0b0, 0, .3), rt, .003)
    text_mesh('logo', 'KURO SMILE DENTAL', .07, (0, -.307, .78), mat('DC_LogoW', 0xffffff, 0, .4), rt, .003)
    rbox('monitor', (.4, .03, .26), (.4, .1, 1.3), M_blackgloss(), rt, .01)
    stick('mon_post', (.4, .12, 1.09), (.4, .12, 1.17), .015, M_blackmatte(), rt, 8)
    # number display (ticks up)
    disp = node('display', rt, (-.5, 0, 1.5))
    rbox('disp_box', (.4, .08, .2), (0, 0, 0), M_blackgloss(), disp, .01)
    digits = []
    def _num(n):
        def f(im, d):
            W, H = im.size; d.rectangle([0, 0, W, H], fill=(10, 10, 10))
            d.text((W / 2, H / 2), f'{n:03d}', font=ImageFont.truetype(FB, int(H * .8)), fill=(255, 70, 40), anchor='mm')
        return f
    for k, n in enumerate((41, 42, 43)):
        p = plane_uv(f'num{n}', .34, .15, (0, -.041, 0), mat(f'DC_Num{n}', 0xffffff, 0, .3, tex=_tex(f'dc_num{n}.jpg', (360, 160), _num(n)), emit_tex=True, emit=0xffffff, emit_s=1.5), disp)
        digits.append(p)
    stick('disp_post', (-.5, .0, 1.09), (-.5, 0, 1.4), .015, M_steel(), rt, 8)
    lathe('bell', [(0, 0), (.035, 0), (.035, .01), (.03, .03), (0, .045)], (-.15, -.15, 1.09), M_chrome(), rt, 32)
    for k in range(3): rbox(f'form{k}', (.21, .3, .002), (.05 + k * .01, -.12, 1.092 + k * .002), M_paper(), rt, .001, rot=(0, 0, .1 * k))
    D = 4.5
    for k, p in enumerate(digits):
        a, b = k * 1.5, (k + 1) * 1.5
        keys = [(0, (.001, .001, .001))]
        if a > 0: keys.append((a - .001, (.001, .001, .001)))
        keys += [(a, (1, 1, 1)), (b - .001 if b < D else D, (1, 1, 1))]
        if b < D: keys += [(b, (.001, .001, .001)), (D, (.001, .001, .001))]
        clip(p, 'call', 'scale', keys)

# ================================================================ 9. waiting bench + magazine rack
def waiting_bench(rt):
    v = M_vinyl(0x5ab0c0)
    for k in range(3):
        x = -.6 + k * .6
        rbox(f'seat{k}', (.52, .48, .08), (x, 0, .44), v, rt, .03)
        rbox(f'back{k}', (.52, .08, .42), (x, .23, .7), v, rt, .03, rot=(-.12, 0, 0))
    box('rail', (1.8, .06, .04), (0, 0, .38), M_steel(), rt)
    for x in (-.85, .85):
        stick(f'legf{x}', (x, -.2, 0), (x, -.2, .38), .018, M_steel(), rt, 10); stick(f'legb{x}', (x, .2, 0), (x, .2, .38), .018, M_steel(), rt, 10)
    rk = node('rack', rt, (1.25, 0, 0))
    rbox('rack_body', (.4, .25, 1.0), (0, 0, .5), mat('DC_RackWood', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), rk, .01)
    for k in range(3):
        rbox(f'pocket{k}', (.38, .05, .02), (0, -.13, .25 + k * .3), M_glass(), rk, .004)
        def _mag(n):
            def f(im, d):
                W, H = im.size; c = [(220, 60, 80), (40, 120, 200), (240, 190, 40)][n]
                d.rectangle([0, 0, W, H], fill=c); d.text((W / 2, H * .14), ['KURO STYLE', 'HEALTH+', 'SMILE'][n], font=ImageFont.truetype(FB, 60), fill=(255, 255, 255), anchor='mm')
                d.ellipse([W * .2, H * .3, W * .8, H * .8], fill=(250, 230, 210)); d.text((W / 2, H * .9), 'NO. 12  2027', font=ImageFont.truetype(FR, 34), fill=(255, 255, 255), anchor='mm')
            return f
        rbox(f'mag{k}', (.22, .01, .3), (0, -.12, .38 + k * .3), mat(f'DC_MagEdge{k}', 0xf0f0f0, 0, .5), rk, .002, rot=(-.15, 0, 0))
        mcov = plane_uv(f'mag_cov{k}', .21, .29, (0, -.127, .38 + k * .3), mat(f'DC_Mag{k}', 0xffffff, 0, .4, tex=_tex(f'dc_mag{k}.jpg', (420, 580), _mag(k))), rk, rot=(-.15, 0, 0))
    D = 3.0
    m = mcov
    clip(m, 'browse', 'rotation_euler', [(0, (-.15, 0, 0)), (1.0, (-.15, 0, 0)), (1.6, (-.6, 0, 0)), (2.4, (-.6, 0, 0)), (D, (-.15, 0, 0))])

# ================================================================ 10. sterilizer cabinet
def sterilizer(rt):
    w = M_white()
    rbox('cab', (.5, .45, .6), (0, 0, .3), w, rt, .02)
    rbox('inside', (.44, .4, .54), (0, .01, .3), mat('DC_UVInside', 0x6a3aff, 0, .3, emit=0x6a3aff, emit_s=4), rt, .01)
    for k in range(2): box(f'shelf{k}', (.42, .38, .01), (0, .01, .2 + k * .2), M_steel(), rt)
    for k in range(6): stick(f'tool{k}', (-.15 + k * .06, -.1, .21), (-.15 + k * .06, .1, .21), .004, M_steel(), rt, 8)
    door = node('door', rt, (-.25, -.226, .3))
    rbox('door_frame', (.5, .02, .6), (.25, 0, 0), w, door, .02)
    box('door_glass', (.42, .005, .5), (.25, -.006, 0), mat('DC_DoorGlass', 0x9a8ac8, 0, .05, transm=.85, alpha=.5), door)
    stick('door_handle', (.46, -.03, -.1), (.46, -.03, .1), .008, M_steel(), door, 8)
    rbox('panel', (.15, .01, .05), (.13, -.227, .56), M_blackgloss(), rt, .004)
    D = 3.0
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.4, (0, 0, -1.6)), (2.4, (0, 0, -1.6)), (D, (0, 0, 0))])

# ================================================================ 11. dentist stool
def dentist_stool(rt):
    for k in range(5):
        a = 2 * PI * k / 5
        stick(f'leg{k}', (0, 0, .08), (math.cos(a) * .28, math.sin(a) * .28, .05), .016, M_blackmatte(), rt, 10)
        sphere(f'caster{k}', .03, (math.cos(a) * .28, math.sin(a) * .28, .03), M_rubber(), rt, 12, 8)
    top = node('top', rt, (0, 0, 0))
    stick('gas', (0, 0, .08), (0, 0, .48), .022, M_chrome(), top, 16)
    lathe('seat', [(0, 0), (.2, 0), (.21, .03), (.2, .07), (0, .08)], (0, 0, .48), M_vinyl(), top, 48)
    torus('foot_ring', .2, .012, (0, 0, .28), M_chrome(), top, 48, 10)
    D = 3.0
    clip(top, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * PI))], linear=True)

# ================================================================ 12. tooth fairy box
def tooth_box(rt):
    lathe('box', [(0, 0), (.045, 0), (.045, .05), (0, .05)], (0, 0, 0), mat('DC_BoxPink', 0xf2a0c8, 0, .3, coat=.5), rt, 32)
    lid = node('lid', rt, (0, .045, .05))
    lathe('lid_m', [(0, 0), (.048, 0), (.048, .015), (0, .022)], (0, -.045, 0), mat('DC_BoxPink', 0xf2a0c8, 0, .3, coat=.5), lid, 32)
    sculpt('star', [E((0, -.045, .03), 1, (.014, .004, .014))], lid, mat('DC_Star', 0xf8d84a, .6, .3, emit=0xf8d84a, emit_s=1), .0015, uv=.02)
    t = tooth('baby_tooth', rt, (0, 0, .055), .025, False)
    D = 2.5
    clip(lid, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.8, (-2.0, 0, 0)), (1.9, (-2.0, 0, 0)), (D, (0, 0, 0))])
    clip(t, 'pop', 'location', [(0, (0, 0, .03)), (.6, (0, 0, .03)), (1.0, (0, 0, .07)), (1.9, (0, 0, .07)), (D, (0, 0, .03))])

_NAMES = ('dental_chair', 'instrument_tray', 'tooth_model', 'xray_viewer', 'suction_unit', 'braces_jaw', 'toothbrush_stand', 'dental_reception',
          'waiting_bench', 'sterilizer', 'dentist_stool', 'tooth_box')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
