"""Props HD batch 37 (army barracks life): dog tags on a peg (sway), barracks bunk with squared blanket + open locker (blanket folds),
field radio pack (antenna sways, LED blinks), combat boots with polish kit (brush buffs), canteen with cup (cap unscrews),
duffel bag (drops, squashes), bugle (raised, sound rings), guard post with searchlight (beam sweeps),
barbed-wire fence with warning sign (sign swings), field ration pouch (steam rises), combat helmet on stand (turns),
snow pusher shovel (pushes a snow pile).  All names/units fictional (KURO).  run: python3 a_props_hd37.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd3 import _tex
from a_props_hd5 import puffs
from a_props_hd36 import plane_uv, M_neon

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PI = math.pi

def _camo(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(112, 118, 78))
    for layer, col in enumerate(((84, 92, 54), (60, 52, 38), (30, 30, 26))):
        for k in range(36 - layer * 8):
            r = random.Random(k * 7 + layer); x, y = r.uniform(0, W), r.uniform(0, H)
            pts = []
            for i in range(9):
                a = 2 * PI * i / 9; rr = r.uniform(22, 60) * (1.2 - layer * .2)
                pts.append((x + math.cos(a) * rr * 1.6, y + math.sin(a) * rr))
            d.polygon(pts, fill=col)
def _ration(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(150, 140, 104))
    d.rectangle([0, 0, W, 70], fill=(96, 90, 60))
    f = ImageFont.truetype(FB, 44); f2 = ImageFont.truetype(FB, 64); f3 = ImageFont.truetype(FR, 28)
    d.text((W / 2, 36), 'KURO FIELD MEAL', font=f, fill=(240, 232, 200), anchor='mm')
    d.text((W / 2, H * .38), 'BIBIMBAP', font=f2, fill=(50, 44, 30), anchor='mm')
    d.text((W / 2, H * .5), 'MENU No. 7   |   1 SERVING', font=f3, fill=(60, 54, 36), anchor='mm')
    d.rectangle([60, H * .6, W - 60, H * .88], outline=(60, 54, 36), width=3)
    for i, t in enumerate(('1. TEAR OPEN AT NOTCH', '2. ADD WATER TO LINE', '3. WAIT 10 MIN')): d.text((80, H * .63 + i * 40), t, font=f3, fill=(60, 54, 36))
def _warn(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 248, 240)); d.rectangle([0, 0, W, H * .34], fill=(200, 30, 30))
    f = ImageFont.truetype(FB, 70); f2 = ImageFont.truetype(FB, 54); f3 = ImageFont.truetype(FR, 34)
    d.text((W / 2, H * .17), 'WARNING', font=f, fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, H * .5), 'RESTRICTED AREA', font=f2, fill=(20, 20, 20), anchor='mm')
    d.text((W / 2, H * .68), 'KURO BASE  -  NO ENTRY', font=f3, fill=(40, 40, 40), anchor='mm')
    d.text((W / 2, H * .82), 'AUTHORIZED PERSONNEL ONLY', font=f3, fill=(200, 30, 30), anchor='mm')
    d.rectangle([8, 8, W - 8, H - 8], outline=(20, 20, 20), width=6)
def _blanket(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(84, 96, 62))
    for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=(78, 90, 58))
    for x in range(0, W, 5): d.line([(x, 0), (x, H)], fill=(90, 102, 66))
    for k in (.12, .16): d.rectangle([0, H * k, W, H * k + 10], fill=(220, 200, 120))

M_CAMO = lambda: mat('AR_Camo', 0xffffff, 0, .85, tex=_tex('hd_camo.jpg', (1024, 1024), _camo), ntex='fabric_red_nrm.jpg', nstr=.6)
def M_olive(r=.7): return mat(f'AR_Olive{int(r * 100)}', 0x4c5434, 0, r)
def M_canvas(): return mat('AR_Canvas', 0x6a6a44, 0, .9, ntex='fabric_red_nrm.jpg', nstr=1.2)
def M_steel(): return mat('AR_Steel', 0x8a8c90, .9, .4)
def M_galv(): return mat('AR_Galv', 0xa8acb0, .85, .35)

# ================================================================ 1. dog tags
def dog_tags(rt):
    rbox('board', (.12, .02, .22), (0, .02, .2), M_walnut(), rt, .004)
    stick('peg', (0, .01, .3), (0, -.03, .3), .005, M_brass(), rt, 10)
    t = node('tags', rt, (0, -.02, .3))
    pts = []
    for i in range(90):
        a = 2 * PI * i / 90
        pts.append((math.sin(a) * .03 * (1 - .5 * math.cos(a)) * 1.3, -.002 - .001 * math.sin(a), -(1 - math.cos(a)) * .055))
    ch = mat('AR_Chain', 0xb8bcc2, 1, .25)
    for i, p in enumerate(pts): sphere(f'bead{i}', .0017, p, ch, t, 8, 6)
    tag_pts = []
    for i in range(40):
        a = 2 * PI * i / 40; c, s = math.cos(a), math.sin(a)
        x = .0255 * (abs(c) ** .25) * (1 if c >= 0 else -1); z = .0145 * (abs(s) ** .25) * (1 if s >= 0 else -1)
        tag_pts.append((x, z))
    steel = mat('AR_TagSteel', 0xd0d4d8, 1, .22)
    for k, (dx, dz, ry) in enumerate(((-.004, -.13, 1.45), (.006, -.138, 1.75))):
        g = node(f'tag{k}', t, (dx, -.004 - k * .003, dz), (0, ry, 0))
        extrude_shape(f'tag_m{k}', tag_pts, .0012, steel, g)
        torus(f'tag_hole{k}', .0022, .0007, (-.021, 0, 0), M_chrome(), g, 12, 6, (PI / 2, 0, 0))
        for j, line in enumerate(('KURO K.', '27-1048213', 'TYPE A POS')):
            text_mesh(f'tag_t{k}{j}', line, .0042, (.002, -.0008, .0075 - j * .0068), mat('AR_TagInk', 0x9ca0a6, 1, .4), g, .0002)
    D = 3.0
    clip(t, 'sway', 'rotation_euler', [(0, (0, .22, 0)), (D / 2, (0, -.22, 0)), (D, (0, .22, 0))])

# ================================================================ 2. barracks bunk + locker
def barracks_bed(rt):
    wood = mat('AR_Floor', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.3)
    box('platform', (1.0, 2.0, .06), (0, 0, .42), wood, rt)
    box('skirt', (1.0, .03, .42), (0, -1.0, .21), wood, rt)
    for x in (-.45, .45):
        for y in (-.95, 0, .95): box(f'leg{x}{y}', (.06, .06, .39), (x, y, .195), M_olive(), rt)
    rbox('mattress', (.82, 1.85, .06), (0, .02, .48), mat('AR_Mattress', 0x6a7050, 0, .9, ntex='fabric_red_nrm.jpg', nstr=.8), rt, .02)
    bl = mat('AR_Blanket', 0xffffff, 0, .95, tex=_tex('hd_army_blanket.jpg', (512, 512), _blanket), ntex='fabric_red_nrm.jpg', nstr=.6)
    st = node('stack', rt, (0, .72, .51))
    for k in range(4):
        b = rbox(f'blanket{k}', (.48, .34, .045), (0, 0, .0225 + k * .046), bl, st, .004); uv_box(b, .5, (0, k * .2))
    rbox('pillow', (.4, .2, .08), (0, .0, .2215), mat('AR_Pillow', 0xe8e6da, 0, .8, ntex='fabric_red_nrm.jpg', nstr=.4), st, .03)
    f = node('fold', rt, (0, -.3, .53))
    rbox('fold_half', (.4, .7, .02), (-.2, 0, -.01), bl, f, .006)
    rbox('flat_half', (.4, .7, .02), (.2, -.3, .52), bl, rt, .006)
    # open locker shelf (gwanmuldae) at the head
    lk = node('locker', rt, (0, 1.12, .45))
    for x in (-.5, .5): box(f'lk_side{x}', (.03, .28, 1.4), (x, 0, .7), M_olive(.5), lk)
    box('lk_back', (1.03, .02, 1.4), (0, .13, .7), M_olive(.5), lk)
    for z in (0, .45, .9, 1.4): box(f'lk_shelf{z}', (1.0, .28, .025), (0, 0, z), M_olive(.5), lk)
    box('lk_div', (.02, .28, .45), (0, 0, .225), M_olive(.5), lk)
    shirt = mat('AR_Shirt', 0xffffff, 0, .85, tex=_tex('hd_camo.jpg', (1024, 1024), _camo))
    for k in range(3): rbox(f'shirt{k}', (.3, .22, .035), (-.25, 0, .48 + k * .037), shirt, lk, .01)
    for k in range(4): rbox(f'tee{k}', (.25, .2, .03), (.25, 0, .48 + k * .032), mat('AR_Tee', 0x4a5034, 0, .9), lk, .01)
    rbox('kit_box', (.35, .2, .15), (-.25, 0, .1), M_olive(.4), lk, .01)
    for k in range(5): rbox(f'book{k}', (.04, .18, .25 - k * .015), (.12 + k * .045, 0, .9 + (.25 - k * .015) / 2), mat(f'AR_Book{k}', [0x2a3a5a, 0x5a2a2a, 0x2a4a3a, 0x6a6a5a, 0x3a3a3a][k], 0, .6), lk, .004)
    lathe('hd_cap', [(0, 0), (.09, 0), (.095, .05), (.07, .09), (0, .095)], (-.25, -.02, .91), M_CAMO(), lk, 32)
    text_mesh('name_tag', 'KURO K.', .03, (0, -.141, 1.3), mat('AR_NameTag', 0xf0f0e8, 0, .5), lk)
    D = 3.0
    clip(f, 'fold', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.6, (0, PI, 0)), (2.4, (0, PI, 0)), (D, (0, 0, 0))])

# ================================================================ 3. field radio pack
def field_radio(rt):
    fr = node('pack', rt, (0, 0, 0))
    for s in (-1, 1): tube(f'frame{s}', [Vector((s * .16, .1, 0)), Vector((s * .16, .1, .55)), Vector((s * .1, .1, .6))], .01, M_olive(.5), fr, 8)
    stick('frame_top', (-.1, .1, .6), (.1, .1, .6), .01, M_olive(.5), fr, 8)
    rbox('radio', (.32, .16, .42), (0, 0, .25), mat('AR_RadioBody', 0x3c4230, .3, .55, ntex='metal_scratch_nrm.jpg' if os.path.exists(os.path.join(TEX, 'metal_scratch_nrm.jpg')) else None), fr, .015)
    rbox('panel', (.28, .02, .2), (0, -.08, .36), M_blackmatte(), fr, .006)
    rbox('lcd', (.1, .006, .04), (-.06, -.091, .42), M_glow('AR_LCD', 0x90e080, 1.5), fr, .003)
    for k in range(3):
        kb = node(f'knob{k}', fr, (-.08 + k * .08, -.092, .33), (PI / 2, 0, 0))
        cyl(f'knob_m{k}', .022 if k != 1 else .03, .025, (0, 0, 0), M_blackgloss(), kb, 24)
        box(f'knob_mark{k}', (.003, .002, .015), (0, .012, -.026), mat('AR_White', 0xf0f0f0, 0, .4), kb)
    led = node('led', fr, (.1, -.092, .43))
    sphere('led_m', .007, (0, 0, 0), M_neon(0xff3030, 8), led, 10, 6)
    for k in range(4): stick(f'strap{k}', (-.12 + k * .08, -.081, .05), (-.12 + k * .08, -.081, .14), .006, M_canvas(), fr, 6)
    rbox('battery', (.3, .14, .1), (0, 0, .03), M_olive(.6), fr, .01)
    text_mesh('model', 'KR-77 KURO', .018, (.06, -.091, .2), mat('AR_White', 0xf0f0f0, 0, .4), fr)
    # whip antenna
    an = node('antenna', fr, (.12, 0, .46))
    cyl('ant_base', .012, .04, (0, 0, 0), M_blackmatte(), an, 12)
    seg = [an]; prev = an
    for i in range(5):
        n = node(f'ant{i}', prev, (0, 0, .04 if i == 0 else .16))
        cyl(f'ant_seg{i}', .004 - i * .0005, .16, (0, 0, 0), M_blackmatte(), n, 8)
        seg.append(n); prev = n
    sphere('ant_tip', .006, (0, 0, .16), M_blackmatte(), prev, 8, 6)
    # handset with coiled cord
    hs = node('handset', rt, (-.32, -.1, .02), (0, 0, .4))
    rbox('hs_body', (.05, .2, .04), (0, 0, .02), M_blackmatte(), hs, .015)
    for e in (-1, 1): cyl(f'hs_cup{e}', .03, .03, (0, e * .085, .0), M_blackmatte(), hs, 20)
    rbox('ptt', (.02, .04, .012), (.027, 0, .025), M_rubber(), hs, .004)
    coil = [Vector((-.24 + .1 * i / 80 * 1.0 + .012 * math.cos(i * .8), -.05 + .1 * i / 80 + .012 * math.sin(i * .8), .03 + .1 * math.sin(PI * i / 80))) for i in range(81)]
    tube('cord', coil, .0025, M_blackmatte(), rt, 6)
    D = 2.0
    for i, n in enumerate(seg[1:]):
        a = .05 + i * .015
        clip(n, 'transmit', 'rotation_euler', [(0, (a, 0, 0)), (D / 2, (-a, 0, 0)), (D, (a, 0, 0))])
    clip(led, 'transmit', 'scale', [(t * .25, (1, 1, 1) if t % 2 == 0 else (.2, .2, .2)) for t in range(9)])

# ================================================================ 4. combat boots + polish kit
def _boot(name, parent, loc, rot=0):
    b = node(name, parent, loc, (0, 0, rot))
    leather = mat('AR_BootLeather', 0x161616, .05, .38, coat=.35, ntex='fabric_red_nrm.jpg', nstr=.25)
    rbox(name + '_sole', (.1, .29, .028), (0, 0, .014), mat('AR_Sole', 0x1a1a1a, 0, .9), b, .012)
    for k in range(7): box(f'{name}_lug{k}', (.1, .012, .006), (0, -.13 + k * .042, .002), M_rubber(), b)
    sculpt(name + '_upper', [E((0, -.05, .052), 1, (.046, .11, .04), (.12, 0, 0)), E((0, .06, .075), 1, (.046, .05, .06))], b, leather, .005, uv=.05)
    lathe(name + '_shaft', [(.046, 0), (.046, .1), (.05, .2), (.053, .26)], (0, .065, .05), leather, b, 32, close_top=False)
    torus(name + '_collar', .053, .006, (0, .07, .31), mat('AR_Padding', 0x202020, 0, .8), b, 32, 8)
    for k in range(7):
        z = .12 + k * .028; y = .03 - (.02 if k < 2 else 0)
        for s in (-1, 1): torus(f'{name}_eye{k}{s}', .004, .0012, (s * .022, y - .022, z), M_chrome(), b, 10, 4, (PI / 2, 0, 0))
        stick(f'{name}_lace{k}', (-.022, y - .026, z), (.022, y - .026, z + .028), .0018, mat('AR_Lace', 0x2a2a20, 0, .9), b, 4)
    return b
def combat_boots(rt):
    _boot('bootL', rt, (-.08, 0, 0), .05)
    _boot('bootR', rt, (.08, .02, 0), -.08)
    lathe('tin', [(0, 0), (.04, 0), (.041, .018), (0, .018)], (.25, -.12, 0), M_satin(), rt, 32)
    lathe('tin_lid', [(0, 0), (.042, 0), (.042, .008), (0, .008)], (.28, -.04, 0), mat('AR_TinLid', 0x2a2a2a, .8, .35), rt, 32)
    text_mesh('tin_t', 'KURO', .012, (.28, -.04, .0085), M_gold(), rt, rot=(0, 0, 0))
    cyl('wax', .036, .002, (.25, -.12, .018), mat('AR_Wax', 0x101010, 0, .2, coat=1), rt, 24)
    br = node('brush', rt, (.08, -.07, .23))
    rbox('brush_back', (.05, .14, .025), (0, 0, .02), M_walnut(), br, .008)
    for i in range(4):
        for j in range(10): stick(f'bristle{i}{j}', (-.018 + i * .012, -.06 + j * .0133, .008), (-.018 + i * .012, -.06 + j * .0133, -.012), .0025, mat('AR_Bristle', 0x1a1410, 0, .9), br, 4)
    D = 1.6
    p0 = br.location[:]
    clip(br, 'buff', 'location', [(0, p0), (D / 4, (p0[0], p0[1] - .08, p0[2])), (D / 2, p0), (D * .75, (p0[0], p0[1] - .08, p0[2])), (D, p0)])

# ================================================================ 5. canteen with cup
def canteen(rt):
    cup = mat('AR_Cup', 0x7a7e70, .7, .45)
    sculpt('cup', [E((0, 0, .04), 1, (.088, .046, .042))], rt, cup, .005, uv=.1)
    sculpt('bottle', [E((0, 0, .17), 1, (.085, .042, .11)), E((0, 0, .24), 1, (.06, .035, .05))], rt, mat('AR_Bottle', 0x3a4428, 0, .55, coat=.3), .005, uv=.1)
    stick('cup_handle_l', (-.085, 0, .1), (-.13, 0, .1), .006, cup, rt, 6)
    lathe('neck', [(.018, 0), (.02, .015), (.02, .03)], (0, 0, .27), mat('AR_Bottle', 0x3a4428, 0, .55, coat=.3), rt, 24, close_top=False)
    cap = node('cap', rt, (0, 0, .3))
    lathe('cap_m', [(0, 0), (.025, 0), (.026, .028), (.022, .032), (0, .032)], (0, 0, 0), M_blackmatte(), cap, 32)
    for k in range(16): box(f'grip{k}', (.003, .002, .02), (math.cos(k * PI / 8) * .026, math.sin(k * PI / 8) * .026, .014), M_blackmatte(), cap, rot=(0, 0, k * PI / 8))
    tube('cap_chain', [Vector((.024, 0, .315)), Vector((.05, -.01, .29)), Vector((.06, -.012, .25)), Vector((.05, 0, .24))], .0018, M_steel(), rt, 6)
    # camo cover pouch on the back half
    pc = M_CAMO()
    sculpt('pouch', [E((0, .012, .16), 1, (.092, .04, .14))], rt, pc, .006, uv=.12)
    rbox('belt_clip', (.06, .015, .04), (0, .052, .27), M_steel(), rt, .004)
    text_mesh('stencil', 'KURO', .018, (0, -.043, .16), mat('AR_Stencil', 0xe8e0c0, 0, .8), rt)
    D = 2.0
    clip(cap, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.2, (0, 0, 4 * PI)), (D, (0, 0, 4 * PI))])
    clip(cap, 'open', 'location', [(0, (0, 0, .3)), (1.2, (0, 0, .315)), (1.5, (.04, -.02, .33)), (D, (.04, -.02, .33))])

# ================================================================ 6. duffel bag
def duffel_bag(rt):
    b = node('bag', rt, (0, 0, 0))
    cv = M_canvas()
    bd = lathe('body', [(0, 0), (.15, 0), (.185, .02), (.195, .08), (.19, .35), (.185, .55), (.17, .62), (.12, .68), (.09, .7), (0, .705)], (0, 0, 0), cv, b, 48)
    uv_cyl(bd, .4); bd.scale = (1, .9, 1)
    for k in range(5): torus(f'wrinkle{k}', .19 - (k % 2) * .004, .004, (0, 0, .15 + k * .1), cv, b, 48, 6).scale = (1, .9, 1)
    for k in range(12):
        a = 2 * PI * k / 12
        torus(f'grommet{k}', .01, .003, (math.cos(a) * .1, math.sin(a) * .1, .7), M_brass(), b, 12, 6)
    tube('drawcord', [Vector((math.cos(2 * PI * i / 24) * .1, math.sin(2 * PI * i / 24) * .1, .705)) for i in range(25)], .004, mat('AR_Cord', 0x2a2a1a, 0, .9), b, 6)
    tube('strap', [Vector((.19, 0, .1)), Vector((.24, -.03, .4)), Vector((.15, 0, .68))], .018, mat('AR_Webbing', 0x3c4028, 0, .8), b, 8)
    torus('d_ring', .025, .005, (.15, 0, .68), M_steel(), b, 16, 6, (PI / 2, 0, 0))
    text_mesh('stencil', 'KURO  27-1048213', .03, (0, -.176, .32), mat('AR_Stencil', 0x101010, 0, .8), b)
    text_mesh('stencil2', 'K. KURO', .05, (0, -.176, .24), mat('AR_Stencil', 0x101010, 0, .8), b)
    D = 2.0
    clip(b, 'drop', 'location', [(0, (0, 0, .6)), (.45, (0, 0, 0)), (D, (0, 0, 0))])
    clip(b, 'drop', 'scale', [(0, (1, 1, 1)), (.45, (1, 1, 1)), (.55, (1.12, 1.12, .82)), (.75, (.96, .96, 1.05)), (.95, (1, 1, 1)), (D, (1, 1, 1))])
    clip(b, 'drop', 'rotation_euler', [(0, (0, 0, .3)), (.45, (0, 0, 0)), (D, (0, 0, 0))])
    rest(1.5)

# ================================================================ 7. bugle
def bugle(rt):
    br = mat('AR_BugleBrass', 0xe0b050, 1, .18, coat=.4)
    g = node('bugle', rt, (0, 0, .4), (0, -.25, 0))
    bl = lathe('bell', [(.012, 0), (.014, .08), (.02, .14), (.035, .19), (.06, .22), (.075, .23), (.07, .232), (.011, .02)], (0, 0, 0), br, g, 48, close_top=False, close_bot=False)
    bl.rotation_euler = (0, PI / 2, 0)
    path = [Vector((0, 0, 0)), Vector((-.2, 0, 0))] + arc_pts((-.2, 0, -.05), .05, PI / 2, 3 * PI / 2, 16)[1:] + [Vector((.06, 0, -.1))] \
        + arc_pts((.06, 0, -.07), .03, -PI / 2, PI / 2, 12)[1:] + [Vector((-.24, 0, -.04))]
    tube('pipe', path, .0085, br, g, 12)
    mp = lathe('mouthpiece', [(.008, 0), (.007, .02), (.009, .035), (.013, .04), (.009, .043)], (-.235, 0, -.04), br, g, 24, close_top=False, close_bot=False)
    mp.rotation_euler = (0, -PI / 2, 0)
    for x in (-.1, .0): torus(f'ferrule{x}', .011, .003, (x, 0, -.1), br, g, 16, 6, (0, PI / 2, 0))
    tube('cord', [Vector((-.15, 0, 0)), Vector((-.1, -.02, -.12)), Vector((-.04, -.02, -.15)), Vector((.02, -.02, -.12)), Vector((.05, 0, -.1))], .004, mat('AR_Cord', 0xc8a020, 0, .7), g, 6)
    for k in range(6): stick(f'tassel{k}', (-.04, -.02, -.15), (-.04 + (k - 2.5) * .006, -.02, -.22), .0025, mat('AR_Cord', 0xc8a020, 0, .7), g, 4)
    stick('stand', (-.04, .02, 0), (-.04, .02, .25), .008, M_blackmatte(), rt, 8)
    cyl('stand_base', .09, .012, (-.04, .02, 0), M_blackmatte(), rt, 32)
    rings = []
    for k in range(3):
        r = node(f'wave{k}', rt, (.2, 0, .47)); r.scale = (.01,) * 3
        torus(f'wave_m{k}', .08, .004, (0, 0, 0), mat('AR_Wave', 0xfff0c0, 0, .5, emit=0xfff0c0, emit_s=2, alpha=.6), r, 40, 6, (0, PI / 2, 0))
        rings.append(r)
    D = 2.0
    clip(g, 'play', 'rotation_euler', [(0, (0, -.25, 0)), (.4, (0, -.05, 0)), (D - .3, (0, -.05, 0)), (D, (0, -.25, 0))])
    for k, r in enumerate(rings):
        t0 = .5 + k * .3
        clip(r, 'play', 'scale', [(0, (.01,) * 3), (t0, (.01,) * 3), (t0 + .5, (1.6,) * 3), (t0 + .55, (.01,) * 3), (D, (.01,) * 3)])
        clip(r, 'play', 'location', [(0, (.2, 0, .47)), (t0, (.2, 0, .47)), (t0 + .5, (.45, 0, .47)), (D, (.45, 0, .47))])

# ================================================================ 8. guard post with searchlight
def guard_post(rt):
    conc = mat('AR_Concrete', 0xb8b4aa, 0, .9, ntex='concrete_nrm.jpg' if os.path.exists(os.path.join(TEX, 'concrete_nrm.jpg')) else None)
    box('base', (1.6, 1.6, .25), (0, 0, .125), conc, rt)
    wall = mat('AR_PostWall', 0x6a7250, 0, .7)
    H = 2.0
    for s in (-1, 1):
        box(f'side_low{s}', (.08, 1.4, 1.0), (s * .66, 0, .25 + .5), wall, rt)
        box(f'side_col_f{s}', (.08, .12, H), (s * .66, -.64, .25 + H / 2), wall, rt)
        box(f'side_col_b{s}', (.08, .12, H), (s * .66, .64, .25 + H / 2), wall, rt)
    box('back_low', (1.4, .08, 1.0), (0, .66, .75), wall, rt)
    box('front_low', (1.4, .08, 1.0), (0, -.66, .75), wall, rt)
    for s in (-1, 1): box(f'win{s}', (.02, 1.2, .8), (s * .66, 0, 1.25 + .4), mat('AR_PostGlass', 0xa8c0c8, 0, .05, transm=.9, alpha=.3), rt)
    box('win_f', (1.2, .02, .8), (0, -.66, 1.65), mat('AR_PostGlass', 0xa8c0c8, 0, .05, transm=.9, alpha=.3), rt)
    box('win_b', (1.2, .02, .8), (0, .66, 1.65), mat('AR_PostGlass', 0xa8c0c8, 0, .05, transm=.9, alpha=.3), rt)
    box('roof', (1.8, 1.8, .1), (0, 0, .25 + H + .05), wall, rt)
    box('roof_lip', (1.9, 1.9, .03), (0, 0, .25 + H), M_olive(.6), rt)
    text_mesh('sign', 'POST 3', .12, (0, -.705, 1.05), mat('AR_SignWhite', 0xf0f0e8, 0, .5), rt)
    rbox('sign_plate', (.6, .01, .18), (0, -.7, 1.08), mat('AR_SignRed', 0xa02020, 0, .5), rt, .01)
    # sandbags in front
    sb = mat('AR_Sandbag', 0xa89a6c, 0, .95, ntex='fabric_red_nrm.jpg', nstr=1.5)
    for row in range(4):
        for i in range(5 - (row % 2)):
            x = -.72 + (i + (row % 2) * .5) * .36
            sculpt(f'sandbag{row}{i}', [E((x, -.98, .09 + row * .15), 1, (.18, .13, .08))], rt, sb, .014, uv=.12)
    # searchlight on roof
    sl = node('searchlight', rt, (0, 0, .25 + H + .1))
    cyl('sl_base', .1, .08, (0, 0, 0), M_olive(.5), sl, 24)
    head = node('sl_head', sl, (0, 0, .2))
    for s in (-1, 1): box(f'sl_yoke{s}', (.02, .04, .2), (s * .14, 0, -.06), M_olive(.5), head)
    lamp = node('sl_lamp', head, (0, 0, 0), (-.15, 0, 0))
    cyl('sl_drum', .12, .26, (0, .1, 0), M_olive(.5), lamp, 32, rot=(PI / 2, 0, 0))
    cyl('sl_glass', .11, .01, (0, -.165, 0), M_neon(0xfff4d0, 12), lamp, 32, rot=(PI / 2, 0, 0))
    cyl('sl_beam', .11, 3.5, (0, -.17, 0), mat('AR_Beam', 0xfff4d0, 0, .5, emit=0xfff4d0, emit_s=.25, alpha=.025, double=True), lamp, 32, .32, rot=(PI / 2, 0, 0), cap=False)
    for k in range(6): box(f'sl_fin{k}', (.25, .005, .02), (0, .2, -.1 + k * .04), M_olive(.5), lamp)
    D = 6.0
    clip(head, 'sweep', 'rotation_euler', [(0, (0, 0, -.9)), (D / 2, (0, 0, .9)), (D, (0, 0, -.9))])

# ================================================================ 9. barbed-wire fence + warning sign
def barbed_fence(rt):
    xs = [-1.2, 0, 1.2]
    for x in xs:
        box(f'post{x}', (.05, .05, 1.4), (x, 0, .7), M_galv(), rt)
        box(f'post_arm{x}', (.04, .04, .35), (x, -.1, 1.5), M_galv(), rt, rot=(-.5, 0, 0))
        cyl(f'post_foot{x}', .1, .08, (x, 0, 0), mat('AR_Concrete', 0xb8b4aa, 0, .9), rt, 16)
    wire = mat('AR_Wire', 0x8a8c8a, .9, .45)
    for z in (.3, .6, .9, 1.2, 1.45, 1.6):
        y = 0 if z < 1.4 else -.1 - (z - 1.4) * .6
        pts = [Vector((-1.2 + 2.4 * i / 48, y, z + .015 * math.sin(i * 1.3))) for i in range(49)]
        tube(f'wire{z}', pts, .0025, wire, rt, 6)
        for i in range(0, 48, 3):
            p = pts[i]
            stick(f'barb{z}{i}a', (p.x - .012, p.y - .012, p.z - .012), (p.x + .012, p.y + .012, p.z + .012), .0015, wire, rt, 4)
            stick(f'barb{z}{i}b', (p.x - .012, p.y + .012, p.z + .012), (p.x + .012, p.y - .012, p.z - .012), .0015, wire, rt, 4)
    # concertina coil on top
    coil = [Vector((-1.2 + 2.4 * i / 400, -.12 + .14 * math.cos(i * .5), 1.62 + .14 * math.sin(i * .5))) for i in range(401)]
    tube('concertina', coil, .0022, M_galv(), rt, 5)
    sg = node('sign', rt, (.6, -.03, .95))
    stick('sign_hang', (-.15, 0, .05), (.15, 0, .05), .002, wire, sg, 4)
    s = node('sign_plate', sg, (0, 0, 0))
    rbox('sign_back', (.44, .006, .3), (0, 0, -.14), M_galv(), s, .006)
    plane_uv('sign_face', .42, .28, (0, -.0035, -.14), mat('AR_Warn', 0xffffff, 0, .5, tex=_tex('hd_warning_sign.jpg', (800, 540), _warn)), s)
    D = 3.0
    clip(s, 'swing', 'rotation_euler', [(0, (.18, 0, 0)), (D / 2, (-.12, 0, 0)), (D, (.18, 0, 0))])
    clip(s, 'swing', 'location', [(0, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 10. field ration pouch
def mre_pouch(rt):
    rtex = _tex('hd_ration.jpg', (800, 1000), _ration)
    rbox('box', (.2, .05, .26), (-.18, .05, .13), mat('AR_RationBox', 0x968c68, 0, .8), rt, .004, rot=(0, 0, .15))
    plane_uv('box_face', .19, .245, (-.18 + .0037, .05 - .026, .13), mat('AR_RationTex', 0xffffff, 0, .7, tex=rtex), rt, rot=(0, 0, .15))
    # open pouch standing with rice + bibimbap toppings
    pch = mat('AR_Pouch', 0x8c8460, .2, .55)
    rbox('pouch', (.15, .045, .17), (.05, 0, .09), pch, rt, .02)
    rbox('pouch_base', (.14, .06, .03), (.05, 0, .015), pch, rt, .012)
    rbox('pouch_rim', (.15, .05, .01), (.05, 0, .18), pch, rt, .004)
    sculpt('rice', [E((.05, 0, .175), 1, (.065, .028, .02))], rt, mat('AR_Rice', 0xf6f2e6, 0, .7), .003, uv=.03)
    for k, (col, dx) in enumerate(((0xd8401a, -.03), (0x3a8a2a, .0), (0xe8c030, .03), (0x6a3a20, .045))):
        sculpt(f'top{k}', [E((.05 + dx, -.005 + (k % 2) * .01, .192), 1, (.016, .012, .008))], rt, mat(f'AR_Top{k}', col, 0, .6), .002, uv=.02)
    sp = node('spoon', rt, (.12, -.02, .17), (0, .9, .3))
    stick('spoon_h', (0, 0, 0), (0, 0, .16), .004, mat('AR_SpoonPl', 0x5a5a40, 0, .5), sp, 8)
    sphere('spoon_b', .014, (0, 0, -.01), mat('AR_SpoonPl', 0x5a5a40, 0, .5), sp, 12, 8, (1, .4, 1.4))
    rbox('heater', (.09, .02, .18), (.2, .04, .09), mat('AR_Heater', 0xd0d0c8, .6, .4), rt, .004, rot=(0, -.15, -.2))
    D = 3.0
    puffs(rt, (.05, 0, .2), 6, D, .35, .03, 'steam', 0, .03)

# ================================================================ 11. combat helmet on stand
def combat_helmet(rt):
    cyl('stand_base', .1, .015, (0, 0, 0), M_blackmatte(), rt, 32)
    stick('stand_post', (0, 0, .015), (0, 0, .2), .012, M_blackmatte(), rt, 10)
    h = node('helmet', rt, (0, 0, .2))
    prof = [(0, .2), (.06, .195), (.1, .175), (.13, .14), (.145, .09), (.15, .04), (.155, .01), (.165, 0), (.168, -.004)]
    sh = lathe('shell', prof, (0, 0, 0), M_CAMO(), h, 64, close_bot=False)
    uv_cyl(sh, .25); sh.scale = (1, 1.15, 1)
    si = lathe('shell_in', [(.155, -.003), (.142, .03), (.11, .15), (0, .18)], (0, 0, 0), M_olive(.8), h, 48, close_bot=False)
    si.scale = (1, 1.15, 1)
    for k in range(9):
        a = 2 * PI * k / 9
        stick(f'band{k}', (math.cos(a) * .148, math.sin(a) * .148 * 1.15, .06), (math.cos(a + .35) * .148, math.sin(a + .35) * .148 * 1.15, .065), .006, mat('AR_Band', 0x2a2a1c, 0, .9), h, 6)
    for k in range(10):
        a = PI * (k / 9)
        stick(f'net_v{k}', (math.cos(a) * .14, math.sin(a) * .16, .11), (math.cos(a) * .05, math.sin(a) * .06, .19), .0015, mat('AR_Net', 0x3a3a26, 0, .9), h, 4)
    for s in (-1, 1):
        tube(f'chin{s}', [Vector((s * .15, 0, .02)), Vector((s * .12, -.02, -.08)), Vector((0, -.06, -.13))], .006, mat('AR_Webbing', 0x3c4028, 0, .8), h, 6)
    rbox('buckle', (.03, .01, .02), (0, -.06, -.13), M_steel(), h, .003)
    rbox('rank', (.03, .004, .03), (0, -.17, .07), mat('AR_Rank', 0x101010, 0, .7), h, .004)
    D = 6.0
    clip(h, 'turn', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 2 * PI))], linear=True)

# ================================================================ 12. snow pusher (neokgarae) + snow pile
def snow_pusher(rt):
    snow = mat('AR_Snow', 0xf4f8ff, 0, .55, coat=.2, ntex='snow_nrm.jpg' if os.path.exists(os.path.join(TEX, 'snow_nrm.jpg')) else None, nstr=.5)
    box('ground_snow', (2.2, 1.6, .02), (0, .2, .01), snow, rt)
    for k in range(10):
        r = random.Random(k); sphere(f'flake{k}', .012, (r.uniform(-1, 1), r.uniform(-.5, .9), .02), snow, rt, 8, 6, (1, 1, .4))
    p = node('pusher', rt, (0, .3, 0))
    pts = [(-.4, .0), (.4, .0), (.4, .35), (-.4, .35)]
    blade = node('blade', p, (0, 0, 0), (-.25, 0, 0))
    bm = bmesh.new()
    cols = 16
    for i in range(cols + 1):
        for j in range(9):
            x = -.4 + .8 * i / cols; t = j / 8
            bm.verts.new((x, -.06 * math.sin(PI * t), .35 * t))
    bm.verts.ensure_lookup_table()
    for i in range(cols):
        for j in range(8):
            a = i * 9 + j; bm.faces.new((bm.verts[a], bm.verts[a + 9], bm.verts[a + 10], bm.verts[a + 1]))
    bl = from_bm('blade_m', bm, mat('AR_BladeBlue', 0x2a5ab0, 0, .4, coat=.3, double=True), blade); solidify(bl, .008); shade(bl, True, 40)
    box('blade_edge', (.82, .02, .02), (0, 0, .005), M_galv(), blade)
    box('blade_rib', (.04, .03, .34), (0, .015, .17), M_walnut(), blade)
    stick('handle', (0, .03, .25), (0, .9, 1.05), .018, M_walnut(), p, 12)
    stick('cross', (-.25, .9, 1.05), (.25, .9, 1.05), .015, M_walnut(), p, 12)
    for s in (-1, 1): stick(f'brace{s}', (s * .3, .02, .12), (0, .3, .5), .01, M_galv(), p, 8)
    pile = node('pile', rt, (0, -.12, 0))
    sculpt('pile_m', [E((0, 0, .06), 1, (.38, .14, .1)), E((-.15, -.05, .1), 1, (.15, .1, .08)), E((.12, -.03, .11), 1, (.14, .09, .09)), E((0, -.12, .04), 1, (.3, .08, .05))], pile, snow, .01, uv=.2)
    D = 3.0
    clip(p, 'push', 'location', [(0, (0, .3, 0)), (1.8, (0, -.35, 0)), (2.2, (0, -.35, 0)), (D, (0, .3, 0))])
    clip(pile, 'push', 'location', [(0, (0, -.12, 0)), (.4, (0, -.12, 0)), (1.8, (0, -.77, 0)), (D, (0, -.77, 0))])
    clip(pile, 'push', 'scale', [(0, (1, 1, 1)), (.4, (1, 1, 1)), (1.8, (1.25, 1.3, 1.35)), (D, (1.25, 1.3, 1.35))])

_NAMES = ('dog_tags', 'barracks_bed', 'field_radio', 'combat_boots', 'canteen', 'duffel_bag', 'bugle', 'guard_post', 'barbed_fence', 'mre_pouch',
          'combat_helmet', 'snow_pusher')
for _k in _NAMES:
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in _NAMES}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
