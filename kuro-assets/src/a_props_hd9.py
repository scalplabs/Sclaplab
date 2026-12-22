"""Props HD batch 9 (retro & business): retro computer (boot: screen fills), flip phone (open), jukebox (play: record spins, lights cycle),
pinball machine (play: flippers flick, ball rolls), cash register (sale: drawer pops), newspaper stack, whiskey decanter (pour),
receipt printer (print: paper feeds out), handheld game console (play), vintage studio mic, executive nameplate + award plaque,
luxury shopping bags.
run: python3 a_props_hd9.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys
from a_props_hd3 import _tex, _uvfit, FONT, FONTR, MONO
from PIL import ImageFont

def M_beige(): return mat('H9_Beige', 0xe6dcc4, 0, .5, ntex='concrete_nrm.jpg', nstr=.15)

def _crt(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(6, 18, 8))
    f = ImageFont.truetype(MONO, 30)
    lines = ['KURO-DOS v2.7', '(C) KURO SYSTEMS', '', 'C:\\> dir', ' EPISODE  .KUR   2,027', ' SECRETS  .TXT     404', ' MONEY    .XLS  99,999', '', 'C:\\> run kuro.exe', 'LOADING ........ OK', 'C:\\> _']
    for i, l in enumerate(lines): d.text((30, 24 + i * 40), l, font=f, fill=(90, 255, 120))
    for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=(4, 12, 6))

def _handheld(im, d):
    W, H = im.size
    for y in range(H): d.line([(0, y), (W, y)], fill=(150 - y // 6, 190 - y // 8, 120))
    for k in range(10): d.rectangle([k * W / 10, H * .75, (k + 1) * W / 10 - 3, H], fill=(70, 110, 60) if k % 2 else (60, 100, 50))
    d.rectangle([W * .2, H * .55, W * .28, H * .75], fill=(40, 40, 40)); d.ellipse([W * .19, H * .45, W * .29, H * .57], fill=(230, 80, 60))
    for k in range(3): d.ellipse([W * (.5 + k * .1), H * .3, W * (.55 + k * .1), H * .36], fill=(240, 200, 60))
    d.text((10, 6), 'SCORE 02700', font=ImageFont.truetype(MONO, 22), fill=(20, 40, 20))

def _flipscreen(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(20, 40, 90))
    f = ImageFont.truetype(FONT, 60); f2 = ImageFont.truetype(FONTR, 26)
    d.text((W / 2, H * .35), '12:47', font=f, fill=(255, 255, 255), anchor='mm'); d.text((W / 2, H * .55), '1 NEW MESSAGE', font=f2, fill=(255, 220, 80), anchor='mm')

def _newspaper(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(236, 232, 220))
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 70); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 44); fr = ImageFont.truetype(FONTR, 14)
    d.text((W / 2, 50), 'THE KURO TIMES', font=f, fill=(20, 20, 20), anchor='mm'); d.line([(20, 95), (W - 20, 95)], fill=(20, 20, 20), width=3)
    d.text((30, 110), 'MARKET HITS RECORD HIGH', font=f2, fill=(20, 20, 20))
    d.rectangle([30, 170, W * .55, 420], fill=(150, 150, 150))
    rnd = random.Random(1)
    for col in range(2):
        x0 = W * .58 + col * W * .2
        for y in range(170, H - 20, 18): d.rectangle([x0, y, x0 + W * .18 * (.7 + .3 * rnd.random()), y + 8], fill=(90, 90, 90))
    for y in range(440, H - 20, 18): d.rectangle([30, y, W * .55 * (.7 + .3 * rnd.random()), y + 8], fill=(90, 90, 90))

# ================================================================ 1. retro computer
def retro_computer(rt):
    bg = M_beige()
    rbox('case', (.42, .4, .14), (0, 0, .07), bg, rt, .01)
    rbox('floppy_slot', (.12, .005, .012), (.1, -.2, .08), M_blackmatte(), rt, .002)
    rbox('power_led', (.008, .004, .004), (-.17, -.201, .04), M_glow('RC_Led', 0x3aff3a, 3), rt, .001)
    mon = node('monitor', rt, (0, .02, .14))
    cb = taper_box('crt_back', .38, .33, .2, .2, .3, (0, 0, 0), bg, mon, .02)
    cb.rotation_euler = (-math.pi / 2, 0, 0); cb.location = (0, -.08, .17)
    rbox('crt_front', (.4, .06, .34), (0, -.1, .17), bg, mon, .02)
    rbox('bezel', (.34, .01, .27), (0, -.13, .18), mat('RC_Bezel', 0x2a2a2a, 0, .5), mon, .02)
    scr = sculpt('screen_glass', [E((0, -.13, .18), 1, (.15, .012, .12))], mon, mat('RC_Off', 0x0a140c, .2, .05, coat=1), .004, uv=.2)
    on = node('screen_on', mon, (0, -.142, .18)); on.scale = (1, 1, .01)
    s = box('screen_img', (.29, .001, .22), (0, 0, 0), mat('RC_Screen', 0xffffff, 0, .2, tex=_tex('hd_crt_dos.jpg', (800, 600), _crt), emit_tex=True, emit=0xffffff, emit_s=1.2), on); _uvfit(s, 'y')
    for k in range(2): knurl(f'knob{k}', .008, .01, (.13 + k * .025, -.135, .025), M_blackmatte(), mon, 20, .0008, (math.pi / 2, 0, 0))
    text_mesh('brand', 'KURO PC', .018, (-.12, -.136, .025), mat('RC_Logo', 0x6a5a4a, 0, .5), mon, .0006)
    # keyboard + mouse
    kb = node('keyboard', rt, (0, -.34, .0))
    taper_box('kb_case', .44, .17, .44, .15, .03, (0, 0, 0), bg, kb, .006)
    for r in range(5):
        for c in range(15 - (r == 4) * 10):
            w = .024 if r < 4 else .16
            x = -.19 + c * .027 + r * .004 if r < 4 else -.02
            rbox(f'key{r}_{c}', (w, .022, .012), (x, .055 - r * .027, .033 + r * .001), mat('RC_Key', 0xd8ccb0 if (c + r) % 6 else 0x8a7a6a, 0, .5), kb, .002, 1)
    sculpt('mouse', [E((.3, -.34, .018), 1, (.03, .05, .018))], rt, bg, .003, uv=.05)
    tube('mouse_cord', bezier_pts([(.3, -.29, .01), (.3, -.2, .0), (.25, -.15, .0), (.2, -.2, .03)], 12), .002, mat('RC_Cord', 0xd8ccb0, 0, .6), rt, 6)
    for k in range(3): rbox(f'floppy{k}', (.09, .09, .003), (-.32, -.1 + k * .003, .0015 + k * .003), mat(f'RC_Floppy{k}', [0x2a2a2a, 0x1a5ad8, 0xd8282a][k], 0, .4), rt, .002).rotation_euler = (0, 0, .1 * k)
    D = 2.0
    clip(on, 'boot', 'scale', [(0, (1, 1, .01)), (.4, (1, 1, .01)), (.55, (1, 1, .04)), (1.0, (1, 1, 1)), (D, (1, 1, 1))])
    rest(2.0)

# ================================================================ 2. flip phone
def flip_phone(rt):
    body = mat('FP_Body', 0x8a9aa8, .9, .25, rtex='brushed_rgh.jpg')
    ph = node('phone', rt, (0, 0, .009))
    rbox('base', (.05, .09, .016), (0, -.045, 0), body, ph, .006, 3)
    for r in range(4):
        for c in range(3): rbox(f'key{r}{c}', (.012, .008, .003), (-.015 + c * .015, -.07 + r * .011, .009), mat('FP_Key', 0x2a2a2e, .3, .3), ph, .002, 1)
    rbox('nav', (.03, .014, .003), (0, -.02, .009), M_chrome(), ph, .004)
    cyl('hinge', .007, .05, (-.025, 0, .003), body, ph, 24, rot=(0, math.pi / 2, 0))
    lid = node('lid', ph, (0, 0, .004))
    rbox('lid_shell', (.05, .09, .012), (0, .045, .0), body, lid, .006, 3)
    rbox('ext_screen', (.024, .02, .001), (0, .06, -.0063), mat('FP_Ext', 0x0a1a3a, .2, .1, emit=0x2a8aff, emit_s=1.2), lid, .002)
    sc = box('int_screen', (.04, .055, .0008), (0, .05, .0063), mat('FP_Scr', 0xffffff, 0, .1, tex=_tex('hd_flip_screen.jpg', (320, 440), _flipscreen), emit_tex=True, emit=0xffffff, emit_s=1.0), lid); _uvfit(sc, 'z')
    rbox('speaker', (.012, .002, .001), (0, .084, .0063), M_blackmatte(), lid, .0005)
    text_mesh('logo', 'KURO', .006, (0, .025, .0065), M_chrome(), lid, .0002, (0, 0, math.pi))
    stick('strap', (-.02, -.09, 0), (-.02, -.14, -.005), .002, mat('FP_Strap', 0xd8282a, 0, .6), ph, 6)
    D = 1.6
    clip(lid, 'open', 'rotation_euler', [(0, (math.pi, 0, 0)), (.3, (math.pi, 0, 0)), (.8, (.25, 0, 0)), (D, (.25, 0, 0))])
    lid.rotation_euler = (math.pi, 0, 0)
    rest(1.6)

# ================================================================ 3. jukebox
def jukebox(rt):
    wd = M_walnut()
    W, Dp = .85, .6
    arch = [(-W / 2, 0), (W / 2, 0), (W / 2, 1.1)]
    for i in range(25):
        a = math.pi * i / 24; arch.append((W / 2 * math.cos(a), 1.1 + .35 * math.sin(a)))
    arch.append((-W / 2, 1.1))
    cab = extrude_shape('cabinet', arch, Dp, wd, rt, bev=.02); uv_box(cab, .4)
    # bubble-tube arches that cycle colours (scale pulses of coloured glows)
    tubes = []
    cols = [0xff3a5a, 0xffb020, 0x3ad8ff, 0x8aff3a]
    for k, inset in enumerate((.04, .1)):
        pts = []
        for i in range(31):
            a = math.pi * i / 30
            pts.append(Vector(((W / 2 - inset) * math.cos(a), -Dp / 2 - .02, 1.1 + (.35 - inset * .5) * math.sin(a))))
        pts = [Vector((-(W / 2 - inset), -Dp / 2 - .02, .35))] + pts[::-1] + [Vector(((W / 2 - inset), -Dp / 2 - .02, .35))]
        tube(f'neon_tube{k}', pts, .018, mat(f'JB_Tube{k}', [0xffb050, 0xff3a8a][k], 0, .2, emit=[0xffb050, 0xff3a8a][k], emit_s=3), rt, 10)
    rbox('dome_window', (.5, .02, .4), (0, -Dp / 2 - .005, 1.05), mat('JB_Window', 0x2a1a0a, .2, .05, transm=.4, coat=1), rt, .1)
    # record + tonearm visible behind window
    rec = node('record', rt, (0, -Dp / 2 + .1, 1.0), (math.pi / 2 - .3, 0, 0))
    cyl('vinyl', .15, .004, (0, 0, 0), mat('JB_Vinyl', 0x0a0a0a, .3, .2, coat=.8), rec, 64)
    cyl('label', .045, .0045, (0, 0, 0), mat('JB_Label', 0xd8282a, 0, .4), rec, 32)
    rbox('speaker_grille', (.6, .01, .35), (0, -Dp / 2 - .002, .48), mat('JB_Grille', 0xc9a24a, 1, .35), rt, .02)
    for k in range(9): stick(f'grille_bar{k}', (-.28 + k * .07, -Dp / 2 - .012, .32), (-.28 + k * .07, -Dp / 2 - .012, .64), .006, M_chrome(), rt, 6)
    rbox('selector_panel', (.55, .08, .12), (0, -Dp / 2 - .03, .78), M_chrome(), rt, .02, rot=(-.4, 0, 0))
    for r in range(2):
        for c in range(10): rbox(f'sel_btn{r}{c}', (.03, .02, .02), (-.22 + c * .05, -Dp / 2 - .07, .8 + r * .035), mat('JB_Btn', 0xf6f2e6, 0, .3), rt, .005)
    rbox('coin_slot', (.06, .02, .04), (.2, -Dp / 2 - .02, .2), M_chrome(), rt, .008)
    lights = []
    for k in range(8):
        g = node(f'light{k}', rt, (-.3 + k * .085, -Dp / 2 - .03, .1)); g.scale = (.01,) * 3
        sphere(f'light_glow{k}', .03, (0, 0, 0), M_glow(f'JB_Glow{k % 4}', cols[k % 4], 8), g, 12, 8)
        lights.append((g, k))
    D = 2.0
    clip(rec, 'play', 'rotation_euler', spin_keys(D, 2, (math.pi / 2 - .3, 0, 0), 1.5, -1), linear=True)
    for g, k in lights:
        keys = []
        for i in range(9):
            on = (i + k) % 4 < 2
            keys.append((D * i / 8, (1, 1, 1) if on else (.01, .01, .01)))
        clip(g, 'play', 'scale', keys)

# ================================================================ 4. pinball machine
def pinball(rt):
    body = mat('PB_Body', 0x1a1a3a, .2, .3, coat=.6)
    tbl = node('table', rt, (0, 0, .8), (math.radians(6.5), 0, 0))
    rbox('cabinet', (.7, 1.35, .25), (0, 0, -.05), body, tbl, .02)
    rbox('playfield', (.62, 1.25, .01), (0, 0, .08), mat('PB_Field', 0x2a5ab8, 0, .3, coat=.5), tbl, .005)
    rbox('glass', (.66, 1.3, .006), (0, 0, .2), mat('PB_Glass', 0xffffff, 0, .02, transm=1, ior=1.5, alpha=.4), tbl, .002)
    for sx in (-1, 1): rbox(f'side_rail{sx}', (.03, 1.32, .14), (sx * .34, 0, .12), M_chrome(), tbl, .01)
    # bumpers with glowing caps, targets, ramp
    for k, (x, y) in enumerate(((-.12, .3), (.12, .3), (0, .45))):
        cyl(f'bumper_base{k}', .05, .04, (x, y, .085), M_chrome(), tbl, 32)
        cyl(f'bumper_cap{k}', .045, .015, (x, y, .125), M_glow(f'PB_Cap{k}', [0xff3a5a, 0xffd21a, 0x3ad8ff][k], 3), tbl, 32)
    for k in range(4): rbox(f'drop_target{k}', (.04, .01, .04), (-.2 + k * .05, .1, .105), mat('PB_Target', 0xffd21a, 0, .3), tbl, .004)
    tube('ramp', bezier_pts([(.2, -.2, .09), (.25, .2, .2), (.05, .5, .22), (-.15, .3, .15)], 20), .03, mat('PB_Ramp', 0xffffff, 0, .05, transm=.7), tbl, 10).scale = (1, 1, .4)
    for k in range(3): rbox(f'slingshot{k}', (.08, .2, .04), ((-1) ** k * .18, -.35, .105), mat('PB_Sling', 0xf6f6f6, 0, .4), tbl, .01, rot=(0, 0, (-1) ** k * .4))
    flippers = []
    for sx in (-1, 1):
        f = node(f'flipper{sx}', tbl, (sx * .1, -.52, .1), (0, 0, sx * .45))
        rbox(f'flipper_mesh{sx}', (.09, .022, .03), (-sx * .045, 0, 0), mat('PB_Flipper', 0xf6f6f6, 0, .3), f, .01)
        flippers.append((f, sx))
    ball = node('ball', tbl, (.05, -.3, .105))
    sphere('ball_mesh', .0135, (0, 0, 0), M_chrome(), ball, 24, 12)
    # backbox with lit display
    bb = node('backbox', rt, (0, .7, 1.0))
    rbox('backbox_case', (.72, .2, .65), (0, 0, .33), body, bb, .02)
    rbox('backglass', (.64, .01, .45), (0, -.101, .4), mat('PB_Art', 0xff6a1a, .1, .3, emit=0xff5a1a, emit_s=1.2), bb, .01)
    text_mesh('title', 'KURO', .16, (0, -.108, .45), M_glow('PB_Title', 0xffe060, 4), bb, .006)
    rbox('dmd', (.3, .01, .07), (0, -.108, .15), M_glow('PB_DMD', 0xff8a1a, 2.5), bb, .005)
    for sx in (-1, 1):
        for y in (-.6, .6): stick(f'leg{sx}{y}', (sx * .3, y, .7), (sx * .32, y + (.03 if y > 0 else -.03), 0), .025, M_chrome(), rt, 8)
        rbox(f'flipper_btn{sx}', (.01, .03, .03), (sx * .355, -.62, .8), mat('PB_Btn', 0xd8282a, 0, .3), rt, .008)
    rbox('plunger', (.03, .1, .03), (.3, -.72, .72), M_chrome(), rt, .01)
    D = 2.0
    for f, sx in flippers:
        r0 = (0, 0, sx * .45); r1 = (0, 0, -sx * .35)
        clip(f, 'play', 'rotation_euler', [(0, r0), (.6, r0), (.65, r1), (.8, r0), (1.4, r0), (1.45, r1), (1.6, r0), (D, r0)])
    clip(ball, 'play', 'location', [(0, (.05, -.3, .105)), (.6, (-.05, -.48, .105)), (.65, (-.05, -.48, .105)), (1.0, (.1, .3, .105)), (1.4, (.08, -.46, .105)), (1.45, (.08, -.46, .105)), (D, (.05, -.3, .105))])

# ================================================================ 5. cash register
def cash_register(rt):
    body = mat('CR_Body', 0xc8b088, .9, .3, rtex='rough_metal.jpg')   # antique brass-gold
    rbox('base', (.42, .4, .12), (0, 0, .06), body, rt, .01)
    dr = node('drawer', rt, (0, -.02, .06))
    rbox('drawer_front', (.4, .02, .1), (0, -.19, 0), body, dr, .006)
    rbox('drawer_box', (.38, .36, .08), (0, 0, 0), mat('CR_Wood', 0x6a4a2a, 0, .6, ntex='wood_dark_nrm.jpg'), dr, .005)
    for k in range(5): rbox(f'till{k}', (.06, .12, .06), (-.14 + k * .07, -.08, .01), mat('CR_Tray', 0x2a2a2a, 0, .7), dr, .003)
    for k in range(5): rbox(f'notes{k}', (.055, .1, .01 + k * .002), (-.14 + k * .07, -.08, .02), mat('CR_Note', 0xb0d0a0, 0, .8, tex='bill_col.jpg'), dr, .001)
    for k in range(8): cyl(f'coin{k}', .011, .002, (-.15 + (k % 4) * .1, .08 + (k // 4) * .03, .042), M_gold(), dr, 16)
    # ornate body with key banks
    taper_box('key_bank', .42, .32, .4, .18, .14, (0, .02, .12), body, rt, .01)
    for r in range(4):
        for c in range(6):
            x = -.15 + c * .06; y = -.1 + r * .045; z = .19 + r * .035
            stick(f'key_stem{r}{c}', (x, y, z - .02), (x, y, z), .003, M_chrome(), rt, 6)
            cyl(f'key_cap{r}{c}', .013, .006, (x, y, z), mat('CR_Key', 0xf6f2e6, 0, .3), rt, 16)
            torus(f'key_ring{r}{c}', .013, .0015, (x, y, z + .003), M_chrome(), rt, 16, 4)
    # display tower with number flags
    rbox('display', (.36, .12, .12), (0, .1, .35), body, rt, .02)
    rbox('display_window', (.3, .01, .06), (0, .04, .36), mat('CR_Win', 0x111111, 0, .1, coat=1), rt, .005)
    flags = node('flags', rt, (0, .03, .33)); flags.scale = (1, 1, .01)
    rbox('flag_card', (.28, .004, .05), (0, 0, .025), mat('CR_Flag', 0xf6f2e6, 0, .4), flags, .002)
    text_mesh('flag_txt', '$ 27.00', .035, (0, -.003, .012), mat('CR_FlagTxt', 0xd8282a, 0, .4), flags, .0005)
    for k in range(6): sphere(f'ornament{k}', .012, (-.15 + k * .06, .04, .42), body, rt, 10, 6)
    cr = node('crank', rt, (.22, 0, .15))
    stick('crank_arm', (0, 0, 0), (.04, 0, -.06), .006, M_chrome(), cr, 6)
    cyl('crank_knob', .012, .03, (.04, 0, -.06), mat('CR_KnobWood', 0x3a2414, 0, .5), cr, 16, rot=(0, math.pi / 2, 0))
    D = 2.0
    clip(dr, 'sale', 'location', [(0, (0, -.02, .06)), (.5, (0, -.02, .06)), (.65, (0, -.2, .06)), (.75, (0, -.18, .06)), (D, (0, -.18, .06))])
    clip(flags, 'sale', 'scale', [(0, (1, 1, .01)), (.4, (1, 1, .01)), (.55, (1, 1, 1.1)), (.65, (1, 1, 1)), (D, (1, 1, 1))])
    clip(cr, 'sale', 'rotation_euler', [(0, (0, 0, 0)), (.4, (-2.5, 0, 0)), (.6, (0, 0, 0)), (D, (0, 0, 0))])
    rest(1.0)

# ================================================================ 6. newspaper stack
def newspaper_stack(rt):
    tex = _tex('hd_newspaper.jpg', (900, 1200), _newspaper)
    front = mat('NP_Front', 0xffffff, 0, .9, tex=tex)
    edge = mat('NP_Edge', 0xe6e0d0, 0, .95, ntex='paper_old_col.jpg', nstr=.2)
    rnd = random.Random(2)
    for k in range(8):
        n = node(f'paper{k}', rt, (rnd.uniform(-.01, .01), rnd.uniform(-.01, .01), k * .008), (0, 0, rnd.uniform(-.06, .06)))
        rbox(f'paper_body{k}', (.3, .4, .0075), (0, 0, .00375), edge, n, .002, 1)
        if k == 7:
            t = box('front_page', (.3, .4, .0004), (0, 0, .0077), front, n); _uvfit(t, 'z')
    # twine tied around the stack
    for ax in (0, 1):
        pts = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            w = (.155 if ax == 0 else .205); h = .034
            x, z = math.cos(a) * w, math.sin(a) * h + .032
            pts.append(Vector((x, 0, z)) if ax == 0 else Vector((0, x, z)))
        t = tube(f'twine{ax}', pts, .0025, mat('NP_Twine', 0xc8a878, 0, .9), rt, 6, closed=True)
        t.scale = (1, 1, 1)
    # one rolled paper with rubber band, one folded on the side
    rl = node('rolled', rt, (.28, .05, .04), (0, math.pi / 2, .3))
    lathe('roll', [(0, -.15), (.04, -.15), (.04, .15), (0, .15)], (0, 0, 0), edge, rl, 32)
    tube('roll_spiral', [Vector((math.cos(a) * (.01 + a * .0018), math.sin(a) * (.01 + a * .0018), -.1505)) for a in [i * .3 for i in range(55)]], .0012, edge, rl, 4)
    torus('band', .041, .003, (0, 0, .03), mat('NP_Band', 0xd8282a, 0, .6), rl, 32, 6)
    fd = node('folded', rt, (-.28, -.05, .0), (0, 0, -.25))
    rbox('folded_body', (.3, .2, .012), (0, 0, .006), edge, fd, .004)
    t2 = box('folded_front', (.3, .2, .0004), (0, 0, .0123), mat('NP_Front2', 0xffffff, 0, .9, tex=tex), fd); _uvfit(t2, 'z')

# ================================================================ 7. whiskey decanter
def whiskey_decanter(rt):
    whisky = mat('WD_Whisky', 0xb8661a, 0, .02, transm=.8, ior=1.36)
    dc = node('decanter', rt, (-.08, 0, 0))
    lathe('dec_glass', [(0, 0), (.06, 0), (.065, .01), (.065, .16), (.05, .18), (.022, .2), (.02, .23), (.026, .235), (0, .235)], (0, 0, 0), M_crystal(), dc, 8, smooth=False)
    lathe('dec_whisky', [(0, .006), (.059, .006), (.06, .11), (0, .11)], (0, 0, 0), whisky, dc, 8, smooth=False)
    st = node('stopper', rt, (-.08, 0, .235))
    lathe('stopper_mesh', [(0, -.03), (.016, -.03), (.018, 0), (.04, .03), (.035, .06), (0, .07)], (0, 0, 0), M_crystal(), st, 8, smooth=False)
    # rocks glass with sphere ice
    gl = node('glass', rt, (.08, -.02, 0))
    lathe('rocks', [(0, 0), (.042, 0), (.044, .09), (.041, .09), (.039, .012), (0, .012)], (0, 0, 0), M_crystal(), gl, 12, smooth=False)
    lq = node('glass_whisky', gl, (0, 0, .012)); lq.scale = (1, 1, .05)
    lathe('glass_whisky_mesh', [(0, 0), (.038, 0), (.038, .04), (0, .04)], (0, 0, 0), whisky, lq, 32)
    sphere('ice_sphere', .028, (0, 0, .042), mat('WD_Ice', 0xffffff, 0, .05, transm=1, ior=1.31), gl, 32, 16)
    rbox('tray', (.36, .2, .015), (0, 0, -.0075), mat('WD_Tray', 0x1a1412, 0, .2, coat=.8), rt, .006)
    rbox('coaster', (.1, .1, .004), (.08, -.02, .002), M_leather('brown'), rt, .003)
    # decanter tilts to pour
    D = 3.0
    clip(dc, 'pour', 'location', [(0, (-.08, 0, 0)), (.5, (.0, -.02, .12)), (2.2, (.0, -.02, .12)), (2.7, (-.08, 0, 0)), (D, (-.08, 0, 0))])
    clip(dc, 'pour', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 1.3, 0)), (2.2, (0, 1.3, 0)), (2.7, (0, 0, 0)), (D, (0, 0, 0))])
    clip(st, 'pour', 'location', [(0, (-.08, 0, .235)), (.3, (-.18, .05, .02)), (D, (-.18, .05, .02))])
    clip(lq, 'pour', 'scale', [(0, (1, 1, .05)), (.7, (1, 1, .05)), (2.1, (1, 1, 1)), (D, (1, 1, 1))])
    rest(0)

# ================================================================ 8. receipt printer
def receipt_printer(rt):
    body = mat('RP_Body', 0x2a2b2e, .2, .4, coat=.3)
    rbox('body', (.14, .2, .12), (0, 0, .06), body, rt, .02, 3)
    rbox('lid', (.13, .12, .02), (0, .03, .125), mat('RP_Lid', 0x3a3b3e, .2, .3), rt, .01)
    rbox('led', (.01, .004, .004), (.05, -.1, .1), M_glow('RP_Led', 0x3aff6a, 3), rt, .001)
    rbox('slot', (.09, .01, .004), (0, -.04, .132), M_blackmatte(), rt, .001)
    pp = node('paper', rt, (0, -.04, .132)); pp.scale = (1, 1, .05)
    verts, faces = [], []
    for i in range(21):
        t = i / 20; z = t * .25; y = -.03 * t * t
        verts += [(-.04, y, z), (.04, y, z)]
        if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    o = mesh_obj('receipt', verts, faces, mat('RP_Paper', 0xffffff, 0, .9, tex=_tex('hd_receipt.jpg', (300, 900), lambda im, d: [d.rectangle([0, 0, 300, 900], fill=(250, 250, 248))] + [d.text((150, 40), 'KURO MART', font=ImageFont.truetype(FONT, 30), fill=(0, 0, 0), anchor='mm')] + [d.text((20, 100 + i * 50), ['COFFEE', 'KIMBAP', 'RAMEN', 'SOJU', 'CHIPS', 'GUM', 'TOTAL'][i], font=ImageFont.truetype(MONO, 24), fill=(0, 0, 0)) for i in range(7)] + [d.text((280, 100 + i * 50), ['4.50', '3.00', '1.20', '1.80', '2.00', '0.90', '13.40'][i], font=ImageFont.truetype(MONO, 24), fill=(0, 0, 0), anchor='ra') for i in range(7)]), double=True), pp, smooth=True)
    solidify(o, .0003); _uvfit(o, 'y'); o.data.uv_layers.active
    tube('cable', bezier_pts([(0, .1, .02), (0, .2, .0), (.1, .25, .0), (.2, .25, .0)], 12), .004, M_blackmatte(), rt, 6)
    D = 2.0
    clip(pp, 'print', 'scale', [(0, (1, 1, .05)), (.2, (1, 1, .05)), (1.6, (1, 1, 1)), (D, (1, 1, 1))])
    rest(2.0)

# ================================================================ 9. handheld console
def handheld(rt):
    shell = mat('HH_Shell', 0xd8d4cc, 0, .45, ntex='concrete_nrm.jpg', nstr=.15)
    hh = node('console', rt, (0, 0, .015), (math.radians(70), 0, 0))
    rbox('body', (.09, .15, .03), (0, 0, 0), shell, hh, .01, 4)
    rbox('screen_bezel', (.075, .065, .002), (0, .032, .0155), mat('HH_Bezel', 0x4a4a5a, 0, .4), hh, .006)
    sc = box('screen', (.05, .045, .0006), (0, .034, .0168), mat('HH_Screen', 0xffffff, 0, .2, tex=_tex('hd_handheld.jpg', (320, 288), _handheld), emit_tex=True, emit=0xffffff, emit_s=.9), hh); _uvfit(sc, 'z')
    text_mesh('brand', 'KURO BOY', .007, (0, -.008, .016), mat('HH_Brand', 0x2a2a6a, 0, .4), hh, .0002, (0, 0, 0))
    dp = node('dpad', hh, (-.025, -.035, .016))
    rbox('dpad_h', (.024, .008, .004), (0, 0, 0), M_blackmatte(), dp, .001); rbox('dpad_v', (.008, .024, .004), (0, 0, 0), M_blackmatte(), dp, .001)
    btns = []
    for k, (x, y) in enumerate(((.022, -.03), (.034, -.022))):
        b = node(f'btn{k}', hh, (x, y, .016)); cyl(f'btn_cap{k}', .0055, .004, (0, 0, -.002), mat('HH_Btn', 0x8a1a4a, 0, .3, coat=.4), b, 24); btns.append(b)
    for k in range(2): rbox(f'start{k}', (.012, .003, .002), (-.008 + k * .016, -.058, .0155), mat('HH_Start', 0x6a6a72, 0, .5), hh, .0012, rot=(0, 0, -.4))
    for k in range(6): stick(f'speaker{k}', (.02 + k * .004, -.07, .0152), (.03 + k * .004, -.06, .0152), .0007, M_blackmatte(), hh, 4)
    # cartridge sticking out the top
    rbox('cartridge', (.055, .012, .06), (0, .08, 0), mat('HH_Cart', 0x6a6a72, 0, .5), hh, .003)
    D = 1.0
    for k, b in enumerate(btns):
        p = b.location[:]
        clip(b, 'play', 'location', [(0, p), (.2 + k * .3, p), (.25 + k * .3, (p[0], p[1], p[2] - .0015)), (.35 + k * .3, p), (D, p)])
    clip(dp, 'play', 'rotation_euler', [(0, (0, 0, 0)), (.4, (.08, 0, 0)), (.6, (0, 0, 0)), (.8, (0, -.08, 0)), (D, (0, 0, 0))])

# ================================================================ 10. vintage studio mic
def vintage_mic(rt):
    ch = M_chrome()
    lathe('base', [(0, 0), (.13, 0), (.13, .015), (.03, .03), (0, .03)], (0, 0, 0), mat('VM_Base', 0x1a1a1a, .6, .3), rt, 48)
    stick('pole', (0, 0, .03), (0, 0, 1.45), .012, ch, rt, 12)
    rbox('clamp', (.03, .03, .04), (0, 0, 1.0), ch, rt, .008)
    # yoke + capsule (ribbon-style pill shape with grille bars)
    stick('mic_stem', (0, 0, 1.45), (0, 0, 1.52), .009, ch, rt, 10)
    yk = node('yoke', rt, (0, 0, 1.55))
    torus('yoke_ring', .07, .008, (0, 0, 0), ch, yk, 32, 8, (0, math.pi / 2, 0), arc=math.pi, a0=math.pi)
    caps = node('capsule', yk, (0, 0, .0), (0, 0, 0))
    sculpt('capsule_body', [E((0, 0, .03), 1, (.055, .04, .085))], caps, ch, .004, uv=.1)
    for k in range(16): torus(f'grille{k}', .052 * math.sin(math.pi * (k + 1) / 17) ** .5, .0016, (0, 0, -.05 + k * .0105), ch, caps, 32, 4).scale = (1, .75, 1)
    rbox('badge', (.05, .004, .02), (0, -.042, .03), mat('VM_Badge', 0xd8282a, 0, .4), caps, .003)
    text_mesh('badge_txt', 'ON AIR', .008, (0, -.045, .026), M_glow('VM_OnAir', 0xffffff, 1.5), caps, .0003)
    tube('cable', bezier_pts([(0, .01, 1.5), (0, .05, 1.1), (0, .05, .4), (.2, .3, .0)], 24), .004, mat('VM_Cable', 0x1a1a1a, 0, .6), rt, 6)
    D = 2.0
    clip(caps, 'tilt', 'rotation_euler', [(0, (0, 0, 0)), (.6, (-.35, 0, 0)), (1.4, (-.35, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 11. executive nameplate + award plaque
def exec_desk_set(rt):
    rbox('desk_pad', (.6, .4, .004), (0, 0, .002), M_leather('black'), rt, .01)
    np = node('nameplate', rt, (0, -.12, .004))
    taper_box('np_block', .3, .06, .3, .02, .06, (0, 0, 0), M_walnut(), np, .003)
    rbox('np_plate', (.27, .002, .04), (0, -.021, .03), M_gold(), np, .0005, rot=(.33, 0, 0))
    text_mesh('np_name', 'KURO', .022, (0, -.0235, .026), M_blackgloss(), np, .0005, (math.pi / 2 + .33, 0, 0))
    text_mesh('np_title', 'CHIEF EXECUTIVE OFFICER', .006, (0, -.025, .018), M_blackgloss(), np, .0003, (math.pi / 2 + .33, 0, 0))
    pq = node('plaque', rt, (.18, .1, .004), (0, 0, -.25))
    rbox('pq_board', (.18, .025, .24), (0, 0, .12), M_walnut(), pq, .004, rot=(-.2, 0, 0))
    rbox('pq_metal', (.15, .004, .2), (0, -.014, .12), M_gold(), pq, .002, rot=(-.2, 0, 0))
    text_mesh('pq_t1', 'EXCELLENCE', .016, (0, -.018, .19), M_blackgloss(), pq, .0004, (math.pi / 2 - .2, 0, 0))
    text_mesh('pq_t2', 'AWARD 2027', .012, (0, -.02, .16), M_blackgloss(), pq, .0004, (math.pi / 2 - .2, 0, 0))
    torus('pq_laurel', .03, .003, (0, -.022, .09), M_blackgloss(), pq, 24, 4, (math.pi / 2 - .2, 0, 0), arc=math.pi * 1.6, a0=-math.pi * 1.3)
    stick('pq_easel', (0, .01, .2), (0, .1, 0), .004, M_satin(), pq, 6)
    # fountain pen stand + business cards + crystal paperweight
    pst = node('pen_stand', rt, (-.18, .08, .004))
    rbox('ps_base', (.1, .07, .02), (0, 0, .01), M_walnut(), pst, .004)
    stick('ps_pen', (0, 0, .02), (0, .04, .14), .005, M_blackgloss(), pst, 12)
    lathe('ps_cup', [(0, .02), (.008, .02), (.01, .035), (0, .035)], (0, 0, 0), M_gold(), pst, 16)
    for k in range(6): rbox(f'card{k}', (.09, .052, .0008), (.05, .1 + k * .0003, .005 + k * .0009), mat('ED_Card', 0xf6f4ee, 0, .5), rt, .0004).rotation_euler = (0, 0, .05 * k)
    text_mesh('card_txt', 'KURO HOLDINGS', .006, (.05, .1, .0105), M_gold(), rt, .0002, (0, 0, .25))
    lathe('paperweight', [(0, 0), (.035, 0), (.04, .02), (.03, .045), (0, .05)], (-.05, .1, .004), mat('ED_Crystal', 0xfff8f0, 0, 0, transm=1, ior=1.7), rt, 12, smooth=False)

# ================================================================ 12. luxury shopping bags
def shopping_bags(rt):
    specs = [(0xf2a6c2, 'KURO PARIS', (.0, 0, 0), .0, (.26, .1, .32)), (0x111111, 'KURO', (.24, .06, 0), -.35, (.22, .09, .28)), (0xd8a05a, 'MAISON KURO', (-.2, .08, 0), .3, (.2, .08, .24))]
    for k, (col, txt, loc, rz, (W, Dp, H)) in enumerate(specs):
        b = node(f'bag{k}', rt, loc, (0, 0, rz))
        pm = mat(f'SB_Paper{k}', col, 0, .4, coat=.4, ntex='paper_old_col.jpg', nstr=.05)
        m = MB(); m.box((W, Dp, .003), (0, 0, .0015), 0)
        for sx in (-1, 1): m.box((.003, Dp, H), (sx * W / 2, 0, H / 2), 0)
        for sy in (-1, 1): m.box((W, .003, H), (0, sy * Dp / 2, H / 2), 0)
        m.done(f'bag_walls{k}', [pm], b, uv=.3)
        text_mesh(f'bag_logo{k}', txt, min(.04, W * .75 / (len(txt) * .62)), (0, -Dp / 2 - .002, H * .55), M_gold() if col != 0xd8a05a else M_blackgloss(), b, .0005)
        for sy in (-1, 1):
            tube(f'handle{k}{sy}', bezier_pts([(-W * .2, sy * Dp / 2, H - .01), (-W * .2, sy * Dp / 2, H + .12), (W * .2, sy * Dp / 2, H + .12), (W * .2, sy * Dp / 2, H - .01)], 16), .004, mat(f'SB_Rope{k}', [0xffffff, 0xd8b25a, 0x111111][k], 0, .7), b, 6)
        # tissue paper poking out
        for j in range(3):
            t = crumple(f'tissue{k}{j}', .06, ((j - 1) * W * .25, 0, H + .02), mat(f'SB_Tissue{k}', [0xffffff, 0xd8b25a, 0xf2e8d8][k], 0, .7, transm=.2), b, k * 3 + j, 3, .5)
            t.scale = (1, .5, 1.1)
        if k == 0:
            rbox('ribbon_box', (.12, .08, .06), (0, 0, H + .01), mat('SB_Box', 0x1aa0a0, 0, .3), b, .004)
            rbox('ribbon_band', (.125, .012, .062), (0, 0, H + .01), mat('SB_Ribbon', 0xffffff, 0, .4), b, .002)

for _k in ('retro_computer', 'flip_phone', 'jukebox', 'pinball', 'cash_register', 'newspaper_stack', 'receipt_printer', 'handheld', 'vintage_mic', 'exec_desk_set', 'shopping_bags'):
    globals()[_k] = _grounded(globals()[_k])
whiskey_decanter.keep_origin = True

ASSETS = {'ka_retro_computer': retro_computer, 'ka_flip_phone': flip_phone, 'ka_jukebox': jukebox, 'ka_pinball': pinball,
          'ka_cash_register': cash_register, 'ka_newspaper_stack': newspaper_stack, 'ka_whiskey_decanter': whiskey_decanter, 'ka_receipt_printer': receipt_printer,
          'ka_handheld_console': handheld, 'ka_vintage_mic': vintage_mic, 'ka_exec_desk_set': exec_desk_set, 'ka_shopping_bags': shopping_bags}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
