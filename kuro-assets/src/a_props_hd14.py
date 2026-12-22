"""Props HD batch 14 (instruments & stage gear): electric guitar + amp (strum, amp glow), cello (bow strokes), trumpet (valves press),
accordion (bellows breathe), synthesizer (keys + LEDs), mixing console (faders slide, VU meters), cassette walkman (reels turn),
ukulele (strum), conga pair (skins pulse), tambourine (jingles shake), music stand (page turns), moving-head stage light (pan/tilt beam).
run: python3 a_props_hd14.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

def outline_body(name, pts, depth, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), bev=.006):
    o = extrude_shape(name, pts, depth, m, parent)
    o.location = loc; o.rotation_euler = rot
    bevel(o, bev, 3); subsurf(o, 1); uv_box(o, .3)
    return o

def figure8(w1, w2, h, waist, n=64):
    """violin-family outline (x, z): lower bout half-width w1, upper bout w2, height h, waist half-width"""
    def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
    def w(f):
        base = math.sin(math.pi * f) ** .45 * (w1 + (w2 - w1) * ss(.42, .62, f))
        dip = 1 - (1 - waist / ((w1 + w2) / 2)) * math.exp(-((f - .52) / .075) ** 2)
        return base * dip
    right = [(w(i / n), h * i / n) for i in range(n + 1)]
    left = [(-x, z) for x, z in reversed(right[1:-1])]
    return right + left

def strings_on(parent, n, x0, dx, y, z0, z1, r=.0006, m=None, name='str'):
    out = []
    for k in range(n):
        s = node(f'{name}{k}', parent, (0, 0, 0))
        tube(f'{name}_m{k}', [Vector((x0 + dx * k, y, z0)), Vector((x0 + dx * k * .55, y, z1))], r * (1.6 - k * .1), m or M_chrome(), s, 5)
        out.append(s)
    return out

def vibrate(objs, t0, D, amp=.0012, clipname='play'):
    for k, s in enumerate(objs):
        a = t0 + k * .03
        clip(s, clipname, 'location', [(0, (0, 0, 0)), (a, (0, 0, 0)), (a + .03, (amp, 0, 0)), (a + .06, (-amp * .7, 0, 0)), (a + .1, (amp * .4, 0, 0)), (a + .18, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 1. electric guitar + amp
def electric_guitar_amp(rt):
    # amp
    tolex = mat('EG_Tolex', 0x1a1a1a, 0, .7, ntex='leather_black_nrm.jpg', nstr=1.5)
    rbox('amp', (.6, .28, .48), (.35, .1, .24), tolex, rt, .02)
    rbox('amp_grille', (.54, .01, .3), (.35, -.04, .19), mat('EG_Grille', 0x8a7a5a, 0, .85, ntex='carpet_gray_nrm.jpg', nstr=2.5), rt, .01)
    rbox('amp_panel', (.54, .01, .1), (.35, -.04, .41), M_satin(), rt, .006)
    for k in range(8): cyl(f'knob{k}', .012, .015, (.14 + k * .055, -.05, .41), M_blackgloss(), rt, 20, rot=(math.pi / 2, 0, 0))
    led = node('amp_led', rt, (.6, -.046, .43))
    sphere('amp_led_m', .006, (0, 0, 0), M_glow('EG_LED', 0xff2a1a, 12), led, 10, 6)
    text_mesh('amp_logo', 'KURO', .04, (.35, -.047, .3), mat('EG_Logo', 0xf2e8c8, 0, .3), rt, .001)
    rbox('amp_handle', (.18, .03, .02), (.35, .1, .49), tolex, rt, .008)
    # guitar on a stand
    st = node('stand', rt, (-.25, 0, 0))
    for s in (-1, 1): stick(f'stand_leg{s}', (s * .15, -.12, 0), (0, .02, .35), .008, M_blackmatte(), st, 8)
    stick('stand_back', (0, .2, 0), (0, .02, .35), .008, M_blackmatte(), st, 8)
    stick('stand_neck', (0, .02, .35), (0, .08, .9), .008, M_blackmatte(), st, 8)
    for s in (-1, 1): stick(f'cradle{s}', (s * .06, -.04, .26), (s * .06, -.07, .3), .01, M_rubber(), st, 8)
    g = node('guitar', st, (0, -.04, .26), (-.12, 0, 0))
    body_pts = [(-.17, .02), (-.18, .1), (-.15, .2), (-.12, .26), (-.14, .33), (-.12, .4), (-.06, .43), (-.03, .38), (0, .36), (.04, .37), (.11, .46), (.15, .44), (.13, .36), (.16, .27), (.18, .17), (.17, .07), (.1, 0), (0, -.01), (-.1, .0)]
    red = mat('EG_Red', 0xb8101a, .2, .15, coat=1)
    outline_body('body', [(x * 1.25, z) for x, z in body_pts], .045, red, g, (0, 0, 0))
    rbox('pickguard', (.16, .003, .2), (.02, -.024, .2), mat('EG_Guard', 0xf6f2ea, 0, .3, coat=.6), g, .03)
    for k in range(3): rbox(f'pickup{k}', (.075, .006, .02), (0, -.028, .14 + k * .07), mat('EG_Pickup', 0xf6f2ea, 0, .3), g, .006)
    rbox('bridge', (.08, .01, .025), (0, -.03, .08), M_chrome(), g, .004)
    for k in range(4): cyl(f'gknob{k}', .012, .015, (.09 + (k % 2) * .03, -.03, .07 + (k // 2) * .05), M_chrome(), g, 16, rot=(math.pi / 2, 0, 0))
    rbox('neck', (.05, .025, .44), (0, -.005, .58), M_walnut(), g, .008)
    rbox('fretboard', (.05, .006, .44), (0, -.02, .58), mat('EG_Rosewood', 0x2a1408, 0, .5), g, .002)
    for k in range(18): rbox(f'fret{k}', (.05, .003, .002), (0, -.024, .38 + k * .023 * (1 - k * .015)), M_chrome(), g, .0008)
    rbox('headstock', (.07, .02, .16), (.01, -.005, .87), red, g, .015, 3, (0, .1, 0))
    for k in range(6): cyl(f'tuner{k}', .005, .02, (-.035, -.01, .81 + k * .022), M_chrome(), g, 12, rot=(0, -math.pi / 2, 0))
    strs = strings_on(g, 6, -.014, .0056, -.026, .08, .8, .0006, M_chrome(), 'gstr')
    tube('cable', [Vector((.1, -.02, .05)), Vector((.2, -.2, .02)), Vector((.45, -.25, .01)), Vector((.55, -.06, .3))], .004, M_blackmatte(), rt, 6)
    D = 1.5
    vibrate(strs, .2, D)
    clip(led, 'play', 'scale', [(0, (1, 1, 1)), (.2, (1, 1, 1)), (.25, (1.8, 1.8, 1.8)), (.6, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 2. cello
def cello(rt):
    var = mat('CE_Varnish', 0x8a3a14, 0, .25, coat=.9, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', nstr=.3)
    c = node('cello', rt, (0, 0, .12), (-.15, 0, 0))
    pts = figure8(.22, .17, .76, .12)
    outline_body('body', pts, .12, var, c, (0, 0, 0), bev=.02)
    for s in (-1, 1):
        tube(f'fhole{s}', [Vector((s * .06, -.062, .28)), Vector((s * .07, -.062, .34)), Vector((s * .055, -.062, .4)), Vector((s * .065, -.062, .45))], .004, M_blackmatte(), c, 5)
    rbox('fingerboard', (.05, .015, .55), (0, -.07, .78), mat('CE_Ebony', 0x0a0a0a, 0, .3, coat=.5), c, .006)
    rbox('neck', (.045, .04, .25), (0, -.045, .86), var, c, .01)
    rbox('pegbox', (.04, .05, .14), (0, -.045, 1.04), var, c, .01)
    torus('scroll', .025, .012, (0, -.045, 1.13), var, c, 24, 10, (0, math.pi / 2, 0))
    for k in range(4): stick(f'peg{k}', (-.04, -.045, 1.0 + k * .03), (.04, -.045, 1.0 + k * .03), .005, mat('CE_Ebony', 0x0a0a0a, 0, .3), c, 6)
    rbox('bridge', (.09, .01, .06), (0, -.07, .3), mat('CE_Maple', 0xe8d0a0, 0, .6), c, .003)
    rbox('tailpiece', (.06, .01, .18), (0, -.068, .16), mat('CE_Ebony', 0x0a0a0a, 0, .3), c, .02)
    strs = []
    for k in range(4):
        s = node(f'cstr{k}', c, (0, 0, 0))
        tube(f'cstr_m{k}', [Vector((-.022 + k * .015, -.074, .2)), Vector((-.022 + k * .015, -.078, .33)), Vector((-.012 + k * .008, -.08, 1.04))], .0012 - k * .0001, M_chrome(), s, 5)
        strs.append(s)
    stick('endpin', (0, 0, .02), (0, .05, -.12), .005, M_chrome(), c, 8)
    # chair
    ch = node('chair', rt, (0, .45, 0))
    rbox('seat', (.42, .42, .05), (0, 0, .46), M_blackmatte(), ch, .015)
    rbox('back', (.4, .04, .4), (0, .2, .75), M_blackmatte(), ch, .015)
    for k in range(4): stick(f'chair_leg{k}', ((k % 2 - .5) * .36, (k // 2 - .5) * .36, 0), ((k % 2 - .5) * .36, (k // 2 - .5) * .36, .44), .012, M_satin(), ch, 6)
    # bow moving across strings
    bw = node('bow', rt, (.1, -.18, .45), (0, 0, 0))
    stick('bow_stick', (-.35, 0, 0), (.35, 0, .015), .005, mat('CE_Pernambuco', 0x5a2a14, 0, .4), bw, 8)
    stick('bow_hair', (-.33, 0, -.012), (.33, 0, -.012), .0025, mat('CE_Hair', 0xf2ecd8, 0, .8), bw, 6)
    rbox('frog', (.04, .015, .03), (-.33, 0, -.005), mat('CE_Ebony', 0x0a0a0a, 0, .3), bw, .004)
    D = 2.0
    clip(bw, 'bow', 'location', [(0, (.1, -.18, .45)), (.5, (-.15, -.18, .44)), (1.0, (.15, -.18, .45)), (1.5, (-.15, -.18, .44)), (D, (.1, -.18, .45))])
    vibrate(strs, .0, D, .0008, 'bow')

# ================================================================ 3. trumpet
def trumpet(rt):
    br = mat('TR_Lacquer', 0xe8b84a, 1, .14, coat=.6)
    t = node('trumpet', rt, (0, 0, .12))
    lathe('bell', [(.0, 0), (.004, 0), (.009, .1), (.016, .2), (.03, .28), (.06, .32), (.064, .325), (.0, .325)], (0, 0, 0), br, t, 48, close_top=False).rotation_euler = (0, math.pi / 2, 0)
    tube('leadpipe', [Vector((0, 0, .0)), Vector((-.2, 0, .0)), Vector((-.28, 0, .02))], .0055, br, t, 10)
    tube('main_loop', [Vector((0, 0, .0)), Vector((-.02, 0, -.0)), Vector((-.06, 0, -.035)), Vector((.0, 0, -.06)), Vector((.12, 0, -.06)), Vector((.18, 0, -.03)), Vector((.16, 0, .0))], .0055, br, t, 10)
    tube('tuning_slide', [Vector((-.08, 0, -.06)), Vector((-.15, 0, -.06)), Vector((-.17, 0, -.03)), Vector((-.15, 0, -.0)), Vector((-.1, 0, -.0))], .0055, br, t, 10)
    lathe('mouthpiece', [(0, 0), (.006, 0), (.006, .05), (.013, .07), (.01, .075), (0, .07)], (-.28, 0, .02), M_chrome(), t, 24).rotation_euler = (0, -math.pi / 2, 0)
    valves = []
    for k in range(3):
        x = -.02 - k * .03
        cyl(f'casing{k}', .011, .1, (x, 0, -.08), br, t, 24)
        v = node(f'valve{k}', t, (x, 0, .03))
        stick(f'valve_stem{k}', (0, 0, 0), (0, 0, .035), .003, br, v, 8)
        cyl(f'valve_cap{k}', .009, .006, (0, 0, .035), mat('TR_Pearl', 0xf6f0e8, 0, .15, coat=1), v, 24)
        valves.append(v)
        tube(f'valve_slide{k}', [Vector((x, 0, -.08)), Vector((x, 0, -.11 - k * .01)), Vector((x - .02, 0, -.12 - k * .01)), Vector((x - .02, 0, -.08))], .0045, br, t, 8)
    torus('finger_hook', .01, .002, (-.12, .01, .0), br, t, 16, 4, (math.pi / 2, 0, 0), arc=math.pi)
    lathe('mute', [(0, 0), (.02, 0), (.05, .1), (.045, .11), (0, .11)], (.25, .1, 0), mat('TR_Mute', 0x8a8a8a, .8, .35), rt, 32)
    rbox('case', (.6, .25, .06), (0, .05, .03), mat('TR_CaseVel', 0x1a1a4a, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, .02)
    D = 1.6
    for k, v in enumerate(valves):
        a = .2 + k * .3
        clip(v, 'play', 'location', [(0, v.location[:]), (a, v.location[:]), (a + .06, (v.location.x, 0, .015)), (a + .25, (v.location.x, 0, .015)), (a + .3, v.location[:]), (D, v.location[:])])

# ================================================================ 4. accordion
def accordion(rt):
    red = mat('AC_Red', 0xb8101a, 0, .2, coat=.9)
    pearl = mat('AC_Pearl', 0xf6f2ea, 0, .2, coat=.8)
    rbox('right_case', (.12, .2, .4), (-.2, 0, .3), red, rt, .015)
    rbox('keyboard_strip', (.03, .21, .38), (-.265, 0, .3), pearl, rt, .006)
    for k in range(20): rbox(f'key{k}', (.035, .055, .016), (-.27, -.07, .13 + k * .018), pearl, rt, .003)
    for k in range(9): rbox(f'blackkey{k}', (.03, .035, .01), (-.27, -.088, .145 + k * .038), M_blackgloss(), rt, .002)
    lc = node('left_case', rt, (.1, 0, .3))
    rbox('left_m', (.12, .2, .4), (0, 0, 0), red, lc, .015)
    for r in range(6):
        for k in range(8): cyl(f'bass{r}{k}', .007, .01, (.06, -.07 + r * .028, -.15 + k * .04), pearl, lc, 12, rot=(0, math.pi / 2, 0))
    text_mesh('grille_logo', 'KURO', .045, (-.2, -.101, .42), M_chrome(), rt, .001)
    rbox('grille', (.1, .005, .1), (-.2, -.101, .4), M_chrome(), rt, .003)
    # bellows: pleats as a node whose x-scale breathes
    bl = node('bellows', rt, (-.14, 0, .3))
    for k in range(12):
        x = .02 + k * .01
        rbox(f'pleat{k}', (.008, .2, .4), (x, 0, 0), mat('AC_Bellow', 0x1a1a1a if k % 2 else 0xf2f2ea, 0, .5), bl, .002)
    for k in range(4): torus(f'corner{k}', .012, .002, (.08, (k % 2 - .5) * .2, (k // 2 - .5) * .4), M_chrome(), bl, 12, 4)
    for s in (-1, 1): rbox(f'strap{s}', (.03, .01, .45), (-.2, .105, .3 + s * .0), mat('AC_Strap', 0x3a2414, 0, .6, ntex='leather_brown_nrm.jpg'), rt, .004)
    D = 2.0
    clip(bl, 'play', 'scale', [(0, (1, 1, 1)), (.5, (1.9, 1, 1)), (1.0, (1, 1, 1)), (1.5, (1.9, 1, 1)), (D, (1, 1, 1))])
    clip(lc, 'play', 'location', [(0, (.1, 0, .3)), (.5, (.21, 0, .3)), (1.0, (.1, 0, .3)), (1.5, (.21, 0, .3)), (D, (.1, 0, .3))])

# ================================================================ 5. synthesizer
def synthesizer(rt):
    rbox('chassis', (1.0, .32, .08), (0, 0, .04), M_blackgloss(), rt, .015)
    rbox('panel', (1.0, .12, .03), (0, .1, .1), mat('SY_Panel', 0x2a2a2e, .6, .35, rtex='brushed_rgh.jpg'), rt, .006, 3, (.25, 0, 0))
    for s in (-1, 1): rbox(f'cheek{s}', (.03, .32, .1), (s * .515, 0, .05), M_walnut(), rt, .008)
    wk = mat('SY_White', 0xf6f6f2, 0, .25, coat=.4)
    keys = []
    for i in range(29):
        x = -.44 + i * .031
        k = node(f'key{i}', rt, (x, .02, .081))
        rbox(f'wk{i}', (.029, .16, .018), (0, -.08, 0), wk, k, .002)
        keys.append(k)
        if i % 7 not in (2, 6) and i < 28: rbox(f'bk{i}', (.017, .1, .02), (x + .0155, -.03, .095), M_blackgloss(), rt, .002)
    leds = []
    for k in range(16):
        l = node(f'led{k}', rt, (-.42 + k * .055, .135, .12)); l.scale = (.4, .4, .4)
        sphere(f'led_m{k}', .005, (0, 0, 0), M_glow(f'SY_LED{k % 4}', [0xff2a5a, 0x2affa8, 0x2a8aff, 0xffc82a][k % 4], 10), l, 8, 6)
        leds.append(l)
    for k in range(10): cyl(f'knob{k}', .012, .018, (-.4 + k * .07, .09, .125), M_blackmatte(), rt, 20, rot=(-.25, 0, 0))
    for k in range(2):
        rbox(f'wheel_slot{k}', (.02, .06, .01), (-.48 + k * .03, -.08, .085), M_blackmatte(), rt, .003)
        cyl(f'wheel{k}', .02, .012, (-.486 + k * .03, -.08, .085), M_rubber(), rt, 20, rot=(0, math.pi / 2, 0))
    rbox('screen', (.12, .01, .05), (.35, .1, .13), mat('SY_Screen', 0x0a0a1a, 0, .2, emit=0x3aa8ff, emit_s=1.5), rt, .004, 2, (.25, 0, 0))
    text_mesh('brand', 'KURO SYNTH', .022, (-.1, .065, .127), M_chrome(), rt, .0004, (math.pi / 2 - .25, 0, 0))
    # X stand
    for s in (-1, 1):
        stick(f'x_a{s}', (s * .35 - .15, -.1, -.0), (s * .35 + .15, .1, -.0), .015, M_blackmatte(), rt, 8)
    for s in (-1, 1):
        stick(f'xleg_a{s}', (s * .35, -.25, -.75), (s * .35, .2, -.0), .015, M_blackmatte(), rt, 8)
        stick(f'xleg_b{s}', (s * .35, .25, -.75), (s * .35, -.2, -.0), .015, M_blackmatte(), rt, 8)
    D = 2.0
    chord = [7, 9, 11, 14, 16]
    for j, i in enumerate(chord):
        a = .2 + j * .25
        clip(keys[i], 'play', 'rotation_euler', [(0, (0, 0, 0)), (a, (0, 0, 0)), (a + .04, (-.06, 0, 0)), (a + .5, (-.06, 0, 0)), (a + .55, (0, 0, 0)), (D, (0, 0, 0))])
    for k, l in enumerate(leds):
        clip(l, 'play', 'scale', [(i * .1, (1, 1, 1) if (i + k) % 5 < 2 else (.4, .4, .4)) for i in range(21)])

# ================================================================ 6. mixing console
def mixing_console(rt):
    rbox('body', (1.2, .6, .08), (0, 0, .04), mat('MX_Body', 0x2a2a2e, .5, .35, rtex='brushed_rgh.jpg'), rt, .015, 3, (.12, 0, 0))
    rbox('meter_bridge', (1.2, .1, .1), (0, .3, .1), M_blackgloss(), rt, .01)
    faders = []
    for ch in range(16):
        x = -.53 + ch * .07
        rbox(f'slot{ch}', (.006, .16, .004), (x, -.17, .065), M_blackmatte(), rt, .002, 1, (.12, 0, 0))
        f = node(f'fader{ch}', rt, (x, -.17, .072))
        rbox(f'fader_cap{ch}', (.03, .018, .018), (0, 0, 0), mat(f'MX_Cap{ch % 3}', [0xf2f2f2, 0xd81a1a, 0x1a6ad8][0 if ch < 12 else (1 if ch < 14 else 2)], 0, .4), f, .003)
        faders.append(f)
        for r in range(5): cyl(f'eq{ch}{r}', .01, .012, (x, .02 + r * .05, .08 + r * .006), M_blackmatte(), rt, 16, rot=(.12, 0, 0))
        cyl(f'pan{ch}', .01, .012, (x, -.02, .075), mat('MX_Pan', 0xd8a81a, 0, .3), rt, 16, rot=(.12, 0, 0))
        rbox(f'mute{ch}', (.022, .016, .008), (x, -.065, .072), mat('MX_Mute', 0xf2c21a, 0, .4, emit=0xf2a81a, emit_s=.4), rt, .002, 2, (.12, 0, 0))
    meters = []
    for ch in range(16):
        m = node(f'vu{ch}', rt, (-.53 + ch * .07, .25, .07)); m.scale = (1, 1, .3)
        for seg in range(10):
            c = 0x2aff6a if seg < 6 else (0xffd82a if seg < 9 else 0xff2a2a)
            rbox(f'vu_seg{ch}_{seg}', (.02, .004, .006), (0, 0, seg * .008), M_glow(f'MX_VU{min(2, seg // 4)}', c, 6), m, .001)
        meters.append(m)
    rbox('screen', (.25, .01, .14), (.45, .32, .22), mat('MX_Screen', 0x0a1a2a, 0, .2, emit=0x2a8aff, emit_s=1.2), rt, .006, 2, (-.3, 0, 0))
    text_mesh('brand', 'KURO MIX-16', .025, (-.35, .249, .13), M_chrome(), rt, .0004)
    D = 2.4
    rnd = random.Random(5)
    for k, f in enumerate(faders):
        y0 = -.17 + rnd.uniform(-.04, .04)
        clip(f, 'mix', 'location', [(i * .3, (f.location.x, y0 + .05 * math.sin(i * .9 + k), .072)) for i in range(9)])
    for k, m in enumerate(meters):
        clip(m, 'mix', 'scale', [(i * .1, (1, 1, .2 + .8 * abs(math.sin(i * .7 + k * 1.3)))) for i in range(25)])

# ================================================================ 7. cassette walkman
def cassette_walkman(rt):
    body = mat('CW_Body', 0x2a5aa8, .3, .3, coat=.5)
    rbox('player', (.12, .03, .09), (0, 0, .045), body, rt, .008)
    rbox('window', (.09, .003, .055), (0, -.0155, .05), mat('CW_Window', 0x1a1a1a, 0, .05, transm=.5), rt, .004)
    rbox('cassette', (.1, .008, .064), (0, -.005, .05), mat('CW_Shell', 0xf2f2ea, 0, .3), rt, .003)
    rbox('label', (.085, .002, .025), (0, -.01, .065), mat('CW_Label', 0xf2a81a, 0, .5), rt, .001)
    text_mesh('label_txt', 'MIX 1997', .008, (0, -.0115, .066), M_blackmatte(), rt, .0002)
    reels = []
    for s in (-1, 1):
        r = node(f'reel{s}', rt, (s * .025, -.011, .042), (math.pi / 2, 0, 0))
        cyl(f'reel_hub{s}', .008, .003, (0, 0, 0), mat('CW_Hub', 0xf2f2f2, 0, .3), r, 6)
        cyl(f'tape{s}', .016 if s < 0 else .011, .002, (0, 0, -.001), mat('CW_Tape', 0x3a2414, 0, .3), r, 32)
        reels.append(r)
    for k, l in enumerate(('PLAY', 'STOP', 'REW', 'FF')):
        rbox(f'btn{k}', (.02, .012, .006), (-.03 + k * .021, 0, .093), M_satin(), rt, .002)
    play = node('play_btn', rt, (-.03, 0, .093))
    rbox('play_cap', (.02, .012, .004), (0, 0, .003), mat('CW_Orange', 0xf28a1a, 0, .4), play, .002)
    rbox('clip_back', (.03, .006, .06), (0, .018, .05), M_satin(), rt, .002)
    # headphones
    hp = node('headphones', rt, (.12, .05, 0))
    torus('band', .07, .004, (0, 0, .07), M_satin(), hp, 32, 6, (math.pi / 2, 0, 0), arc=math.pi)
    for s in (-1, 1):
        cyl(f'cup{s}', .025, .012, (s * .07, 0, .06), mat('CW_Foam', 0xf28a1a, 0, .9, ntex='sponge_nrm.jpg', nstr=2), hp, 24, rot=(0, math.pi / 2, 0))
    hp.rotation_euler = (math.pi / 2 - .2, 0, .4)
    tube('cord', [Vector((0, .0, .05)), Vector((.05, -.05, .005)), Vector((.12, -.02, .005)), Vector((.12, .05, .02))], .0015, M_blackmatte(), rt, 5)
    D = 2.0
    for s, r in zip((-1, 1), reels):
        clip(r, 'play', 'rotation_euler', [(0, (math.pi / 2, 0, 0)), (D, (math.pi / 2, 0, -math.pi * 2 * 3))], linear=True)
    clip(play, 'play', 'location', [(0, (-.03, 0, .093)), (.1, (-.03, 0, .089)), (D, (-.03, 0, .089))])

# ================================================================ 8. ukulele
def ukulele(rt):
    wood = mat('UK_Koa', 0xffffff, 0, .3, coat=.7, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4)
    u = node('uke', rt, (0, 0, .03), (-(math.pi / 2 - .05), 0, .3))
    pts = figure8(.12, .09, .34, .07)
    outline_body('body', pts, .06, wood, u, (0, 0, 0), bev=.012)
    cyl('soundhole', .028, .002, (0, -.031, .22), M_blackmatte(), u, 32, rot=(math.pi / 2, 0, 0))
    torus('rosette', .031, .002, (0, -.031, .22), mat('UK_Abalone', 0x5ac8b8, .5, .2), u, 32, 4, (math.pi / 2, 0, 0))
    rbox('neck', (.035, .02, .2), (0, -.005, .44), M_walnut(), u, .006)
    rbox('fretboard', (.035, .004, .2), (0, -.021, .44), mat('UK_Rosewood', 0x2a1408, 0, .5), u, .002)
    for k in range(12): rbox(f'fret{k}', (.035, .002, .0015), (0, -.023, .35 + k * .016), M_chrome(), u, .0006)
    rbox('head', (.05, .015, .07), (0, -.005, .575), M_walnut(), u, .008)
    for k in range(4): cyl(f'peg{k}', .004, .018, ((k % 2 - .5) * .06, -.005, .555 + (k // 2) * .03), M_chrome(), u, 10, rot=(0, math.pi / 2, 0))
    rbox('bridge', (.05, .008, .012), (0, -.033, .1), M_walnut(), u, .002)
    strs = strings_on(u, 4, -.01, .0067, -.026, .1, .57, .0007, mat('UK_Nylon', 0xf6f2e0, 0, .3), 'ustr')
    rbox('songbook', (.2, .27, .01), (.25, .1, .005), mat('UK_Book', 0xf2c21a, 0, .5), rt, .003, 2, (0, 0, -.2))
    D = 1.2
    vibrate(strs, .2, D, .0008, 'strum')

# ================================================================ 9. conga pair
def conga_pair(rt):
    drums = []
    for k, (x, h, r) in enumerate(((-.2, .75, .13), (.18, .72, .14))):
        d = node(f'conga{k}', rt, (x, 0, 0))
        wood = mat(f'CG_Wood{k}', 0xffffff, 0, .3, coat=.8, tex='wood_walnut_col.jpg' if k == 0 else 'wood_oak_col.jpg', ntex='wood_oak_nrm.jpg')
        lathe(f'shell{k}', [(0, .02), (r * .85, .02), (r * 1.05, h * .45), (r * 1.0, h * .8), (r * .95, h), (0, h)], (0, 0, 0), wood, d, 48)
        for z in (h * .3, h * .62): torus(f'band{k}{z}', r * 1.04, .004, (0, 0, z), M_chrome(), d, 48, 6)
        torus(f'rim{k}', r * .97, .012, (0, 0, h), M_chrome(), d, 48, 8)
        for j in range(6):
            a = 2 * math.pi * j / 6
            stick(f'lug{k}{j}', (math.cos(a) * r * 1.02, math.sin(a) * r * 1.02, h - .01), (math.cos(a) * r * 1.05, math.sin(a) * r * 1.05, h - .12), .005, M_chrome(), d, 6)
        sk = node(f'skin{k}', d, (0, 0, h + .002))
        cyl(f'skin_m{k}', r * .95, .004, (0, 0, 0), mat('CG_Skin', 0xe8dcc0, 0, .6, ntex='leather_brown_nrm.jpg', nstr=.3), sk, 48)
        lathe(f'stand{k}', [(0, 0), (r * 1.1, 0), (r * 1.1, .02), (r * .9, .04), (0, .04)], (0, 0, -.0), M_chrome(), d, 6)
        drums.append(sk)
    D = 1.2
    for k, s in enumerate(drums):
        hits = [.1 + k * .15, .5 + k * .15, .9]
        keys = [(0, (1, 1, 1))]
        for t in hits: keys += [(t, (1, 1, 1)), (t + .03, (1.01, 1.01, .4)), (t + .12, (1, 1, 1))]
        keys.append((D, (1, 1, 1)))
        clip(s, 'beat', 'scale', sorted(dict(keys).items()))

# ================================================================ 10. tambourine
def tambourine(rt):
    t = node('tambourine', rt, (0, 0, .06), (.3, 0, 0))
    lathe('frame', [(.1, 0), (.105, 0), (.105, .045), (.1, .045)], (0, 0, 0), mat('TB_Frame', 0xd81a1a, 0, .3, coat=.7), t, 48, close_top=False, close_bot=False)
    cyl('head', .1, .002, (0, 0, .043), mat('TB_Head', 0xf2ecd8, 0, .6, ntex='leather_brown_nrm.jpg', nstr=.2), t, 48)
    jingles = []
    for k in range(5):
        a = 2 * math.pi * k / 5
        for j in (-1, 1):
            jn = node(f'jingle{k}{j}', t, (math.cos(a) * .104, math.sin(a) * .104, .022 + j * .006), (0, 0, a))
            cyl(f'jingle_m{k}{j}', .014, .002, (0, 0, 0), M_brass(), jn, 20, rot=(0, math.pi / 2, 0))
            jingles.append(jn)
        stick(f'pin{k}', (math.cos(a) * .104, math.sin(a) * .104, .01), (math.cos(a) * .104, math.sin(a) * .104, .035), .0015, M_chrome(), t, 4)
    rbox('ribbon', (.02, .002, .15), (.1, 0, -.06), mat('TB_Ribbon', 0xf2c21a, 0, .5), t, .001)
    D = 1.0
    clip(t, 'shake', 'rotation_euler', [(i * .1, (.3 + .25 * math.sin(i * 2.3), .15 * math.sin(i * 3.1), 0)) for i in range(11)])
    for k, j in enumerate(jingles):
        clip(j, 'shake', 'location', [(i * .1, (j.location.x, j.location.y, j.location.z + .004 * math.sin(i * 2.7 + k))) for i in range(11)])

# ================================================================ 11. music stand
def music_stand(rt):
    for k in range(3):
        a = 2 * math.pi * k / 3; stick(f'leg{k}', (math.cos(a) * .25, math.sin(a) * .25, 0), (0, 0, .25), .008, M_blackmatte(), rt, 6)
    stick('shaft', (0, 0, .25), (0, 0, 1.15), .011, M_blackmatte(), rt, 8)
    stick('shaft_inner', (0, 0, 1.15), (0, 0, 1.25), .008, M_chrome(), rt, 8)
    desk = node('desk', rt, (0, 0, 1.25), (-.35, 0, 0))
    rbox('desk_m', (.5, .01, .34), (0, .0, .1), M_blackmatte(), desk, .004)
    rbox('desk_lip', (.5, .05, .012), (0, -.025, -.06), M_blackmatte(), desk, .003)
    for k in range(6): rbox(f'slot{k}', (.06, .012, .015), (-.19 + k * .076, .0, .2), M_blackmatte(), desk, .003)
    def page(name, parent, x):
        p = rbox(name, (.21, .002, .29), (x, -.008, .1), M_paper(), parent, .0005)
        for s in range(6):
            for l in range(5): rbox(f'{name}_staff{s}{l}', (.19, .0005, .0006), (x, -.0095, .2 - s * .042 + l * .0035), M_blackmatte(), parent, .0002)
            for n_ in range(8): sphere(f'{name}_note{s}{n_}', .0025, (x - .08 + n_ * .022, -.0098, .2 - s * .042 + ((n_ * 3 + s) % 5) * .0035), M_blackmatte(), parent, 6, 4, (1.2, .3, 1))
        return p
    page('page_l', desk, -.11); page('page_r', desk, .11)
    pv = node('page_turn', desk, (0, -.01, 0))
    page('page_flip', pv, .11)
    rbox('clip_light', (.03, .02, .05), (.2, -.03, .27), M_satin(), desk, .006)
    sphere('light_head', .015, (.2, -.06, .29), M_glow('MS_Lamp', 0xfff2d8, 8), desk, 12, 8)
    lathe('pencil_cup', [(0, 0), (.02, 0), (.02, .05), (0, .05)], (.15, -.05, -.06), M_satin(), desk, 16)
    D = 1.6
    clip(pv, 'turn', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (0, 0, math.pi * .98)), (D, (0, 0, math.pi * .98))])
    rest(.75)

# ================================================================ 12. moving-head light
def moving_head(rt):
    blk = M_blackmatte()
    rbox('base', (.3, .3, .14), (0, 0, .07), blk, rt, .02)
    rbox('display', (.08, .005, .03), (0, -.151, .09), mat('MH_LCD', 0x0a1a2a, 0, .2, emit=0x2a8aff, emit_s=1.5), rt, .004)
    pan = node('pan', rt, (0, 0, .14))
    cyl('turntable', .12, .02, (0, 0, 0), blk, pan, 32)
    for s in (-1, 1): rbox(f'yoke{s}', (.04, .1, .28), (s * .13, 0, .16), blk, pan, .015)
    tl = node('tilt', pan, (0, 0, .26))
    cyl('head', .1, .28, (0, -.0, -.14), blk, tl, 32, r2=.08, rot=(0, 0, 0))
    for s in (-1, 1): cyl(f'trunnion{s}', .03, .02, (s * .1, 0, 0), M_satin(), tl, 16, rot=(0, math.pi / 2, 0))
    cyl('lens', .075, .01, (0, 0, .14), mat('MH_Lens', 0xffffff, 0, .0, transm=.6, emit=0xd8e8ff, emit_s=6), tl, 32)
    beam = node('beam', tl, (0, 0, .15))
    cyl('beam_cone', .07, 3.0, (0, 0, 0), mat('MH_Beam', 0xc8d8ff, 0, .9, alpha=.12, emit=0xc8d8ff, emit_s=3, double=True), beam, 32, r2=.45, cap=False)
    for k in range(10):
        a = 2 * math.pi * k / 10; rbox(f'fin{k}', (.004, .03, .2), (math.cos(a) * .095, math.sin(a) * .095, -.12), M_satin(), tl, .002, 1, (0, 0, a))
    rbox('clamp', (.06, .06, .04), (0, 0, -.02), M_satin(), rt, .006)
    D = 4.0
    clip(pan, 'sweep', 'rotation_euler', [(0, (0, 0, -.8)), (1.0, (0, 0, .8)), (2.0, (0, 0, -.4)), (3.0, (0, 0, .9)), (D, (0, 0, -.8))])
    clip(tl, 'sweep', 'rotation_euler', [(0, (-.6, 0, 0)), (1.0, (-1.1, 0, 0)), (2.0, (-.4, 0, 0)), (3.0, (-.9, 0, 0)), (D, (-.6, 0, 0))])
    clip(beam, 'sweep', 'scale', [(0, (1, 1, 1)), (1.9, (1, 1, 1)), (2.0, (.001, .001, .001)), (2.1, (1, 1, 1)), (D, (1, 1, 1))])

for _k in ('electric_guitar_amp', 'cello', 'trumpet', 'accordion', 'synthesizer', 'mixing_console', 'cassette_walkman', 'ukulele',
           'conga_pair', 'tambourine', 'music_stand', 'moving_head'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_electric_guitar_amp': electric_guitar_amp, 'ka_cello': cello, 'ka_trumpet': trumpet, 'ka_accordion': accordion,
          'ka_synthesizer': synthesizer, 'ka_mixing_console': mixing_console, 'ka_cassette_walkman': cassette_walkman, 'ka_ukulele': ukulele,
          'ka_conga_pair': conga_pair, 'ka_tambourine': tambourine, 'ka_music_stand': music_stand, 'ka_moving_head': moving_head}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
