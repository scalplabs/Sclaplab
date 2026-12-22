"""Props HD batch 17 (hand-held character props): takeout coffee carrier (steam), bubble tea (pearls bob), flashlight (beam on),
selfie stick (extends), flip lighter (lid flips, flame), key ring (keys jingle), dosirak lunchbox (lid opens), clipboard (pen ticks),
ID lanyard (badge swings), paper airplane (glides), sport bottle (cap flips), sparkler (sparks burst).
run: python3 a_props_hd17.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from PIL import ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd3 import _tex
from a_props_hd5 import puffs
from a_props_hd8 import blob

CJKF = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def cup(name, parent, loc, h, r0, r1, m, lid_m, sleeve_m=None):
    c = node(name, parent, loc)
    lathe(name + '_body', [(0, 0), (r0, 0), (r1, h), (r1 * .97, h), (r0 * .97, .003), (0, .003)], (0, 0, 0), m, c, 40)
    lathe(name + '_lid', [(0, 0), (r1 * 1.04, 0), (r1 * 1.04, .008), (r1 * .9, .012), (r1 * .85, .022), (r1 * .3, .024), (0, .024)], (0, 0, h - .004), lid_m, c, 40)
    if sleeve_m:
        lathe(name + '_sleeve', [(r0 + (r1 - r0) * .3 + .002, h * .3), (r0 + (r1 - r0) * .7 + .002, h * .7)], (0, 0, 0), sleeve_m, c, 40, close_top=False, close_bot=False)
    return c

# ================================================================ 1. takeout coffee carrier
def takeout_coffee(rt):
    tray = mat('TC_Pulp', 0xc8b490, 0, .95, ntex='paper_old_col.jpg', nstr=.4)
    rbox('carrier_base', (.22, .22, .02), (0, 0, .01), tray, rt, .02)
    for k in range(4):
        x, y = (k % 2 - .5) * .11, (k // 2 - .5) * .11
        lathe(f'pocket{k}', [(.03, .0), (.045, .055), (.042, .055), (.028, .005)], (x, y, .0), tray, rt, 32, close_top=False, close_bot=False)
    rbox('handle', (.012, .22, .1), (0, 0, .07), tray, rt, .006)
    cols = [0xffffff, 0x2a2a2a, 0xffffff, 0x1a6a4a]
    sleeve = mat('TC_Sleeve', 0x8a5a2a, 0, .85, ntex='carpet_gray_nrm.jpg', nstr=.8)
    for k in range(4):
        x, y = (k % 2 - .5) * .11, (k // 2 - .5) * .11
        c = cup(f'cup{k}', rt, (x, y, .01), .13 if k != 3 else .16, .03, .045, mat(f'TC_Cup{k}', cols[k], 0, .5), mat('TC_Lid', 0x1a1a1a if k != 3 else 0xffffff, 0, .4, alpha=1 if k != 3 else .6, transm=0 if k != 3 else .5), sleeve if k != 3 else None)
        text_mesh(f'logo{k}', 'K', .025, (0, -.042, .08), mat('TC_Logo', 0x1a6a4a if k != 1 else 0xffffff, 0, .4), c, .0004)
        if k == 3:
            cyl('iced_latte', .042, .14, (0, 0, .005), mat('TC_Latte', 0xc89a6a, 0, .1, transm=.3), c, 32, r2=.043)
            for j in range(6): rbox(f'ice{j}', (.02, .02, .02), (random.Random(j).uniform(-.02, .02), random.Random(j + 4).uniform(-.02, .02), .1 + j * .01), mat('TC_Ice', 0xffffff, 0, .05, transm=1, ior=1.31), c, .004, 2, (j, j * .5, 0))
            stick('straw', (0, 0, .05), (.01, .01, .22), .004, mat('TC_Straw', 0x1a6a4a, 0, .4), c, 10)
    puffs(rt, (-.055, -.055, .16), 4, 2.0, .15, .015, 'steam_a', spread=.01)
    puffs(rt, (.055, .055, .16), 4, 2.0, .15, .015, 'steam_b', t0=.5, spread=.01)
    rbox('receipt', (.06, .12, .0005), (.18, -.05, .0003), M_paper(), rt, .0002, 1, (0, 0, .4))

# ================================================================ 2. bubble tea
def bubble_tea(rt):
    tea = mat('BT_MilkTea', 0xd8a87a, 0, .1, transm=.75, ior=1.33, coat=.4)
    pearl = mat('BT_Pearl', 0x1a0e08, 0, .1, coat=1, transm=.2)
    lathe('cup', [(0, 0), (.035, 0), (.045, .16), (.043, .16), (.033, .003), (0, .003)], (0, 0, 0), mat('BT_Cup', 0xffffff, 0, .03, transm=1, ior=1.45), rt, 48)
    lathe('tea', [(0, .004), (.033, .004), (.041, .135), (0, .135)], (0, 0, 0), tea, rt, 48)
    cyl('seal', .044, .002, (0, 0, .16), mat('BT_Seal', 0xf6f2ea, 0, .4, alpha=.9), rt, 48)
    pearls = []
    rnd = random.Random(1)
    for k in range(28):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(.012, .03); z = .012 + rnd.uniform(0, .035)
        p = node(f'pearl{k}', rt, (math.cos(a) * r, math.sin(a) * r, z))
        sphere(f'pearl_m{k}', .0068, (0, 0, 0), pearl, p, 10, 6)
        pearls.append(p)
    stick('straw', (.005, .005, .01), (.012, .01, .24), .006, mat('BT_Straw', 0xf28ab0, 0, .3, alpha=.85, transm=.3), rt, 16)
    rbox('sticker', (.03, .001, .03), (0, -.04, .09), mat('BT_Sticker', 0xf2c21a, 0, .5), rt, .004, 2, (0, 0, 0))
    text_mesh('sticker_txt', '50%', .009, (0, -.0415, .087), M_blackmatte(), rt, .0002)
    D = 2.0
    for k, p in enumerate(pearls):
        x, y, z = p.location
        clip(p, 'stir', 'location', [(i * .2, (x + .006 * math.sin(i + k), y + .006 * math.cos(i * 1.3 + k), z + .02 * max(0, math.sin(i * .9 + k * .4)))) for i in range(11)])

# ================================================================ 3. flashlight
def flashlight(rt):
    al = mat('FL_Alu', 0x2a2a2e, .9, .3, rtex='rough_metal.jpg')
    f = node('torch', rt, (0, 0, .025), (0, math.pi / 2, .2))
    lathe('body', [(0, 0), (.018, 0), (.018, .1), (.022, .11), (.027, .14), (.027, .16), (0, .16)], (0, 0, 0), al, f, 32)
    for k in range(12): torus(f'knurl{k}', .0185, .0012, (0, 0, .015 + k * .006), al, f, 24, 4)
    cyl('tailcap', .016, .012, (0, 0, -.01), M_rubber(), f, 24)
    lens = cyl('lens', .024, .003, (0, 0, .16), mat('FL_LensOff', 0xd8e8ff, 0, .02, transm=.8), f, 32)
    on = node('on', f, (0, 0, .162)); on.scale = (.001, .001, .001)
    cyl('led_glow', .024, .002, (0, 0, 0), M_glow('FL_LED', 0xf2f8ff, 30), on, 32)
    cyl('beam', .025, 1.2, (0, 0, .002), mat('FL_Beam', 0xe8f0ff, 0, .9, alpha=.1, emit=0xe8f0ff, emit_s=4, double=True), on, 32, r2=.3, cap=False)
    sw = node('switch', f, (0, -.019, .06))
    rbox('switch_m', (.008, .004, .014), (0, 0, 0), M_rubber(), sw, .002)
    stick('lanyard', (0, 0, -.016), (.0, -.03, -.06), .002, M_blackmatte(), f, 4)
    D = 1.5
    clip(sw, 'click', 'location', [(0, (0, -.019, .06)), (.3, (0, -.019, .06)), (.35, (0, -.017, .06)), (.45, (0, -.019, .06)), (D, (0, -.019, .06))])
    clip(on, 'click', 'scale', [(0, (.001,) * 3), (.35, (.001,) * 3), (.37, (1, 1, 1)), (D, (1, 1, 1))])
    rest(1.0)

# ================================================================ 4. selfie stick
def selfie_stick(rt):
    st = node('stick', rt, (0, 0, .02), (math.pi / 2 - .35, 0, 0))
    cyl('grip', .014, .14, (0, 0, 0), M_rubber(), st, 24)
    rbox('shutter', (.01, .006, .01), (0, -.014, .11), mat('SS_Button', 0x1a6ad8, 0, .3), st, .002)
    segs = []
    par = st
    for k in range(5):
        s = node(f'seg{k}', par, (0, 0, .13 if k == 0 else .12))
        cyl(f'seg_m{k}', .011 - k * .0012, .13, (0, 0, -.12), M_chrome(), s, 20)
        segs.append(s); par = s
    head = node('phone_clamp', par, (0, 0, .01), (-.2, 0, 0))
    rbox('clamp', (.04, .015, .02), (0, 0, .01), M_blackmatte(), head, .004)
    ph = node('phone', head, (0, 0, .07))
    rbox('phone_m', (.075, .009, .155), (0, 0, 0), M_blackgloss(), ph, .01)
    rbox('screen', (.07, .001, .148), (0, -.005, 0), mat('SS_Screen', 0x1a1a2a, 0, .1, emit=0x8ab8ff, emit_s=1), ph, .008)
    for k in range(2): cyl(f'lens{k}', .006, .003, (.02, .005, .05 - k * .015), M_blackgloss(), ph, 16, rot=(-math.pi / 2, 0, 0))
    D = 1.5
    for k, s in enumerate(segs[1:]):
        clip(s, 'extend', 'location', [(0, (0, 0, .015)), (.2 + k * .15, (0, 0, .015)), (.4 + k * .15, (0, 0, .12)), (D, (0, 0, .12))])
    clip(segs[0], 'extend', 'location', [(0, (0, 0, .03)), (.2, (0, 0, .03)), (.4, (0, 0, .13)), (D, (0, 0, .13))])
    rest(1.5)

# ================================================================ 5. flip lighter
def flip_lighter(rt):
    ch = mat('ZL_Chrome', 0xd8dce2, 1, .18, rtex='brushed_rgh.jpg')
    rbox('case', (.038, .013, .04), (0, 0, .02), ch, rt, .004)
    rbox('insert', (.034, .011, .015), (0, 0, .047), ch, rt, .002)
    rbox('chimney', (.02, .011, .014), (.004, 0, .061), ch, rt, .002)
    for k in range(4):
        for j in range(2): cyl(f'hole{k}{j}', .0018, .0004, (.004 + (k - 1.5) * .0045, -.0057 + j * .0114, .057 + (k % 2) * .004), M_blackmatte(), rt, 8, rot=(math.pi / 2, 0, 0))
    wh = node('wheel', rt, (-.011, 0, .062))
    cyl('wheel_m', .0045, .008, (0, 0, -.004), mat('ZL_Steel', 0x8a8a8a, 1, .5, ntex='rough_metal.jpg'), wh, 16, rot=(math.pi / 2, 0, 0))
    lid = node('lid', rt, (.019, 0, .04))
    rbox('lid_m', (.038, .013, .022), (-.019, 0, .011), ch, lid, .004)
    text_mesh('engrave', 'K', .012, (-.019, -.0068, .011), mat('ZL_Engrave', 0x5a5a5e, 1, .4), lid, .0002)
    fl = node('flame', rt, (.003, 0, .069)); fl.scale = (.001,) * 3
    sphere('flame_outer', .006, (0, 0, .012), M_glow('ZL_Flame', 0xffa83a, 14), fl, 12, 8, (1, .8, 2.6))
    sphere('flame_core', .003, (0, 0, .006), M_glow('ZL_Core', 0x8ac8ff, 10), fl, 8, 6, (1, 1, 1.6))
    D = 2.0
    clip(lid, 'light', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, 0, 0)), (.4, (0, -2.4, 0)), (D, (0, -2.4, 0))])
    clip(wh, 'light', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.65, (0, -3, 0)), (D, (0, -3, 0))])
    clip(fl, 'light', 'scale', [(0, (.001,) * 3), (.62, (.001,) * 3), (.7, (1.2, 1.2, 1.4))] + [(.8 + i * .1, (1 + .08 * math.sin(i * 2.1), 1, 1 + .15 * math.sin(i * 3.3))) for i in range(12)])
    rest(1.0)

# ================================================================ 6. key ring
def key_ring(rt):
    rg = node('ring', rt, (0, 0, .2))
    torus('ring_m', .018, .0018, (0, 0, 0), M_chrome(), rg, 32, 6, (math.pi / 2, 0, 0))
    keys = []
    shapes = [(M_brass(), 'house'), (M_chrome(), 'house'), (M_satin(), 'car'), (mat('KR_Fob', 0x1a1a1a, 0, .3), 'tag')]
    for k, (m, kind) in enumerate(shapes):
        a = -.6 + k * .4
        kn = node(f'key{k}', rg, (math.sin(a) * .018, 0, -math.cos(a) * .018), (0, a, 0))
        if kind == 'house':
            cyl(f'bow{k}', .013, .002, (0, 0, -.015), m, kn, 24, rot=(math.pi / 2, 0, 0))
            cyl(f'bowhole{k}', .003, .0025, (0, 0, -.006), M_blackmatte(), kn, 12, rot=(math.pi / 2, 0, 0))
            rbox(f'blade{k}', (.008, .002, .04), (0, 0, -.045), m, kn, .0008)
            for j in range(4): rbox(f'bit{k}{j}', (.004, .002, .004), (.005, 0, -.035 - j * .008), m, kn, .0006, 1, (0, .4 * (j % 2), 0))
        elif kind == 'car':
            rbox(f'car_head{k}', (.022, .01, .03), (0, 0, -.022), M_blackgloss(), kn, .006)
            rbox(f'car_blade{k}', (.008, .002, .04), (0, 0, -.057), m, kn, .0008)
            for j in range(2): cyl(f'car_btn{k}{j}', .004, .002, (0, -.005, -.016 - j * .01), mat('KR_Btn', 0x5a5a5a, 0, .4), kn, 12, rot=(math.pi / 2, 0, 0))
        else:
            sculpt(f'charm{k}', [E((0, 0, -.025), 1, (.014, .006, .016)), E((0, 0, -.012), 1, (.008, .005, .008))], kn, mat('KR_Charm', 0xf2c8d8, 0, .5, coat=.5), .0015, uv=.02)
            for s in (-1, 1): sphere(f'charm_eye{s}', .0018, (s * .005, -.006, -.024), M_blackgloss(), kn, 8, 6)
        keys.append(kn)
    stick('hook', (0, 0, .218), (0, 0, .25), .002, M_chrome(), rt, 6)
    rbox('wall_plate', (.08, .01, .05), (0, .01, .255), M_walnut(), rt, .006)
    D = 1.5
    clip(rg, 'jingle', 'rotation_euler', [(i * .1, (0, .35 * math.exp(-i * .12) * math.sin(i * 1.8), 0)) for i in range(16)])
    for k, kn in enumerate(keys):
        b = kn.rotation_euler.y
        clip(kn, 'jingle', 'rotation_euler', [(i * .1, (0, b + .3 * math.exp(-i * .1) * math.sin(i * 2.3 + k), 0)) for i in range(16)])

# ================================================================ 7. dosirak
def dosirak(rt):
    st = mat('DS_Steel', 0xc8ccd2, 1, .25, rtex='brushed_rgh.jpg')
    rbox('box', (.22, .14, .05), (0, 0, .025), st, rt, .02)
    rbox('box_inner', (.2, .12, .003), (0, 0, .046), mat('DS_Inner', 0xb8bcc2, 1, .3), rt, .015)
    rbox('divider', (.003, .12, .04), (.02, 0, .03), st, rt, .001)
    sculpt('rice', [E((-.045, 0, .05), 1, (.055, .05, .012))], rt, mat('DS_Rice', 0xffffff, 0, .7, tex='rice_col.jpg', ntex='rice_nrm.jpg'), .002, uv=.03)
    sphere('egg', .018, (-.06, .0, .057), mat('DS_Egg', 0xf2c21a, 0, .3, coat=.4), rt, 16, 10, (1, 1, .35))
    sphere('egg_white', .028, (-.06, .0, .054), mat('DS_White', 0xffffff, 0, .4), rt, 16, 10, (1, 1, .15))
    for k in range(5): rbox(f'sausage{k}', (.022, .012, .012), (.05 + (k % 2) * .025, -.04 + k * .02, .05), mat('DS_Sausage', 0xd84a2a, 0, .4, coat=.4), rt, .005)
    kim = mat('DS_Kimchi', 0xffffff, 0, .4, tex='kimchi_col.jpg', ntex='kimchi_nrm.jpg', coat=.3)
    for k in range(4): blob(f'kimchi{k}', .01, (.08 + random.Random(k).uniform(-.01, .01), .03 + random.Random(k + 3).uniform(-.02, .01), .05), kim, rt, k, .4, 2, (1.3, 1, .5))
    for k in range(6): rbox(f'laver{k}', (.03, .002, .025), (.085, -.035 + k * .003, .055), mat('DS_Laver', 0x1a2a1a, 0, .3, coat=.6), rt, .001, 1, (.2, 0, 0))
    lid = node('lid', rt, (0, .07, .05))
    rbox('lid_m', (.224, .144, .012), (0, -.072, .006), st, lid, .02)
    rbox('lid_cartoon', (.06, .001, .04), (.06, -.07, .0125), mat('DS_Sticker', 0xf28ab0, 0, .5), lid, .004, 2, (math.pi / 2, 0, 0))
    for k in range(2): stick(f'chopstick{k}', (-.12, -.1 + k * .008, .002), (.12, -.1 + k * .008, .002), .0025, st, rt, 8)
    rbox('cloth', (.32, .32, .003), (0, 0, -.0015), mat('DS_Cloth', 0x2a6ac8, 0, .8, ntex='fabric_gray_nrm.jpg'), rt, .004)
    D = 1.5
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.0, (-2.0, 0, 0)), (D, (-2.0, 0, 0))])
    rest(1.5)

# ================================================================ 8. clipboard
def clipboard(rt):
    rbox('board', (.23, .32, .004), (0, 0, .002), mat('CB_Masonite', 0x8a5a2a, 0, .5, ntex='wood_oak_nrm.jpg', nstr=.4), rt, .008)
    rbox('clip_base', (.1, .03, .008), (0, .145, .007), M_chrome(), rt, .003)
    rbox('clip_lever', (.08, .025, .004), (0, .135, .014), M_chrome(), rt, .003, 2, (.2, 0, 0))
    def _form(im, d):
        W, H = im.size; f = ImageFont.truetype(CJKF, 30)
        d.rectangle([0, 0, W, H], fill=(250, 250, 246))
        d.text((40, 30), 'CHECKLIST', font=ImageFont.truetype(CJKF, 50), fill=(30, 30, 30))
        for k in range(10):
            y = 130 + k * 85
            d.rectangle([40, y, 85, y + 45], outline=(40, 40, 40), width=3)
            if k < 6: d.line([(48, y + 22), (60, y + 38), (82, y + 5)], fill=(30, 110, 220), width=6)
            d.line([(110, y + 38), (W - 50 - (k * 37) % 160, y + 38)], fill=(120, 120, 120), width=3)
    plane = rbox('paper', (.21, .28, .0008), (0, -.01, .0045), mat('CB_Form', 0xffffff, 0, .85, tex=_tex('hd_checklist.jpg', (620, 1000), _form)), rt, .0003)
    me = plane.data; uvl = me.uv_layers[0] if me.uv_layers else me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (co.x / .21 + .5, co.y / .28 + .5)
    pen = node('pen', rt, (-.06, -.03, .02), (0, .5, .3))
    cyl('pen_body', .0045, .13, (0, 0, 0), mat('CB_Pen', 0x1a4aa8, 0, .3, coat=.6), pen, 16)
    cyl('pen_tip', .0045, .015, (0, 0, -.015), M_chrome(), pen, 16, r2=.0006)
    rbox('pen_clip', (.002, .004, .03), (.005, 0, .1), M_chrome(), pen, .001)
    tick = node('tick', rt, (-.072, -.083, .0052)); tick.scale = (.001, .001, 1)
    tube('tick_m', [Vector((0, 0, 0)), Vector((.004, -.005, 0)), Vector((.012, .007, 0))], .0012, mat('CB_Ink', 0x1e6edc, 0, .4), tick, 4)
    D = 1.6
    clip(pen, 'tick', 'location', [(0, (-.06, -.03, .02)), (.3, (-.072, -.083, .012)), (.45, (-.068, -.088, .011)), (.6, (-.06, -.076, .012)), (.9, (-.04, -.06, .03)), (D, (-.04, -.06, .03))])
    clip(tick, 'tick', 'scale', [(0, (.001, .001, 1)), (.3, (.001, .001, 1)), (.6, (1, 1, 1)), (D, (1, 1, 1))])
    rest(1.6)

# ================================================================ 9. ID lanyard
def id_lanyard(rt):
    pv = node('lanyard', rt, (0, 0, .5))
    strap = mat('ID_Strap', 0x1a4aa8, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=1.2)
    pts = [Vector((-.06, 0, 0)), Vector((-.055, 0, -.2)), Vector((-.02, 0, -.33)), Vector((0, 0, -.36)), Vector((.02, 0, -.33)), Vector((.055, 0, -.2)), Vector((.06, 0, 0))]
    tube('strap', pts, .007, strap, pv, 6).scale = (1, .3, 1)
    cyl('clip_ring', .006, .015, (0, 0, -.375), M_chrome(), pv, 12)
    bd = node('badge', pv, (0, 0, -.38))
    rbox('holder', (.06, .004, .09), (0, 0, -.05), mat('ID_Holder', 0xffffff, 0, .02, transm=.9), bd, .006)
    rbox('card', (.054, .001, .085), (0, -.0005, -.052), mat('ID_Card', 0xf6f6f2, 0, .4), bd, .004)
    rbox('photo', (.02, .0008, .026), (-.012, -.0015, -.035), mat('ID_Photo', 0x8a9aa8, 0, .4), bd, .002)
    rbox('band', (.054, .0008, .014), (0, -.0015, -.012), mat('ID_Band', 0x1a4aa8, 0, .4), bd, .001)
    text_mesh('company', 'KURO', .009, (0, -.0022, -.016), mat('ID_White', 0xffffff, 0, .4), bd, .0002)
    text_mesh('name', 'KIM KURO', .006, (.012, -.0022, -.04), M_blackmatte(), bd, .0002)
    rbox('chip', (.008, .0008, .006), (.015, -.0015, -.075), M_gold(), bd, .001)
    stick('hook', (0, 0, .5), (0, .05, .52), .004, M_satin(), rt, 6)
    D = 2.0
    clip(pv, 'swing', 'rotation_euler', [(i * .1, (.25 * math.exp(-i * .08) * math.sin(i * 1.3), 0, .1 * math.sin(i * .7))) for i in range(21)])
    clip(bd, 'swing', 'rotation_euler', [(i * .1, (0, 0, .6 * math.sin(i * .9))) for i in range(21)])

# ================================================================ 10. paper airplane
def paper_airplane(rt):
    pl = node('plane', rt, (0, 0, .02))
    paper = mat('PA_Paper', 0xf6f6f0, 0, .8, double=True)
    v = [(0, -.13, 0), (-.06, .06, .0), (0, .06, -.025), (.06, .06, .0), (-.012, .06, .0), (.012, .06, .0)]
    mesh_obj('wing_l', [v[0], v[1], v[4]], [(0, 1, 2)], paper, pl)
    mesh_obj('wing_r', [v[0], v[5], v[3]], [(0, 1, 2)], paper, pl)
    mesh_obj('keel_l', [v[0], v[4], v[2]], [(0, 1, 2)], paper, pl)
    mesh_obj('keel_r', [v[0], v[2], v[5]], [(0, 1, 2)], paper, pl)
    for k in range(3): rbox(f'line{k}', (.002, .1 - k * .02, .0002), (-.025 + k * .012, .0, .0003), mat('PA_Ink', 0x5a7ab8, 0, .5), pl, .0001, 1, (0, 0, .3))
    D = 3.0
    pts = [(0, (0, 0, .02), (0, 0, 0))]
    for i in range(1, 16):
        t = i / 15
        pts.append((D * t, (.3 * math.sin(t * math.pi * 1.2), -2.4 * t, .02 + 1.2 * math.sin(t * math.pi) * (1 - t * .3)), (-.25 * math.cos(t * math.pi) + .05, .35 * math.cos(t * math.pi * 1.2), -.3 * math.cos(t * math.pi * 1.2))))
    clip(pl, 'fly', 'location', [(t, p) for t, p, r in pts])
    clip(pl, 'fly', 'rotation_euler', [(t, r) for t, p, r in pts])
    rest(0)

# ================================================================ 11. sport bottle
def sport_bottle(rt):
    lathe('bottle', [(0, 0), (.035, 0), (.037, .01), (.037, .18), (.033, .2), (.025, .21), (.025, .22), (0, .22)], (0, 0, 0), mat('SB_Tritan', 0x8ad8f2, 0, .05, transm=.8, ior=1.5), rt, 48)
    cyl('water', .034, .15, (0, 0, .004), mat('SB_Water', 0xd8f0ff, 0, .02, transm=1, ior=1.33), rt, 40)
    for k in range(8): torus(f'mark{k}', .0372, .0006, (0, 0, .03 + k * .02), mat('SB_Mark', 0x2a4a6a, 0, .5), rt, 40, 3, arc=.6, a0=-math.pi / 2 - .3)
    lathe('cap_base', [(0, 0), (.028, 0), (.028, .025), (0, .025)], (0, 0, .215), mat('SB_Cap', 0x1a1a1a, 0, .4), rt, 40)
    lid = node('flip', rt, (0, .022, .24))
    rbox('flip_m', (.035, .045, .012), (0, -.022, .006), mat('SB_Flip', 0x2a8ad8, 0, .35, coat=.5), lid, .008)
    torus('carry_loop', .016, .004, (0, .03, .25), mat('SB_Cap', 0x1a1a1a, 0, .4), rt, 20, 6, (0, math.pi / 2, 0))
    stick('spout', (0, -.01, .24), (0, -.012, .255), .006, mat('SB_Cap', 0x1a1a1a, 0, .4), rt, 12)
    D = 1.0
    clip(lid, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, 0, 0)), (.45, (-2.3, 0, 0)), (.55, (-2.1, 0, 0)), (D, (-2.2, 0, 0))])
    rest(1.0)

# ================================================================ 12. sparkler
def sparkler(rt):
    hold = node('sparkler', rt, (0, 0, .02), (math.pi / 2 - .5, 0, 0))
    stick('wire', (0, 0, 0), (0, 0, .3), .0012, mat('SP_Wire', 0x6a6a6a, 1, .5), hold, 6)
    cyl('fuel', .004, .17, (0, 0, .12), mat('SP_Fuel', 0x4a4a48, 0, .9, ntex='sand_nrm.jpg', nstr=2), hold, 10)
    tip = node('burn', hold, (0, 0, .29))
    sphere('ember', .006, (0, 0, 0), M_glow('SP_Ember', 0xffd890, 40), tip, 10, 8)
    sparks = []
    rnd = random.Random(2)
    for k in range(40):
        s = node(f'spark{k}', tip, (0, 0, 0)); s.scale = (.001,) * 3
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        L = rnd.uniform(.03, .09)
        tube(f'spark_m{k}', [Vector((0, 0, 0)), d * L * .6, d * L + Vector((0, 0, -.01))], .0008, M_glow('SP_Spark', 0xffe8a8, 30), s, 3)
        sparks.append((s, rnd.uniform(0, .5)))
    D = 1.0
    for s, t0 in sparks:
        keys = []
        for c in range(3):
            a = (t0 + c * .45) % D
            keys += [(a, (.001,) * 3), (min(D, a + .04), (1, 1, 1)), (min(D, a + .15), (.001,) * 3)]
        keys = sorted(dict([(0, (.001,) * 3)] + keys + [(D, (.001,) * 3)]).items())
        clip(s, 'sparkle', 'scale', keys)
    clip(tip, 'sparkle', 'scale', [(i * .1, (1 + .2 * math.sin(i * 3.1),) * 3) for i in range(11)])
    rest(.5)

for _k in ('takeout_coffee', 'bubble_tea', 'flashlight', 'selfie_stick', 'flip_lighter', 'key_ring', 'dosirak', 'clipboard', 'id_lanyard',
           'paper_airplane', 'sport_bottle', 'sparkler'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {(f'ka_hd_{k}' if k in ('bubble_tea', 'dosirak') else f'ka_{k}'): globals()[k] for k in ('takeout_coffee', 'bubble_tea', 'flashlight', 'selfie_stick', 'flip_lighter', 'key_ring', 'dosirak',
                                            'clipboard', 'id_lanyard', 'paper_airplane', 'sport_bottle', 'sparkler')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
