"""Props HD batch 27 (retro nostalgia & folk play): pager (vibrates, LCD glows), VCR with tape (tape slides in), floppy disks,
virtual-pet egg toy (bounces, screen blinks), ddakji tiles (one flips over), gonggi stones (toss arc), marbles (roll), jegi (kicked up),
spinning top with whip (spins & wobbles), yo-yo (drops & returns), yeontan briquette stove with kettle (embers glow, steam),
cassette tape & pencil rewind (pencil turns reels).  run: python3 a_props_hd27.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from PIL import ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E
from a_props_hd3 import _tex
from a_props_hd5 import puffs

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def flat_uv(name, w, h, loc, m, parent, rot=(0, 0, 0)):
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    vs = [bm.verts.new((x, 0, z)) for x, z in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    f = bm.faces.new(vs)
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
    o = from_bm(name, bm, m, parent); o.location = loc; o.rotation_euler = rot; return o

def _cass_label(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(246, 240, 224))
    for k, c in enumerate(((220, 60, 60), (240, 160, 40), (60, 120, 200))): d.rectangle([0, 40 + k * 14, W, 50 + k * 14], fill=c)
    f = ImageFont.truetype(FB, 28); d.text((20, 90), 'KURO MIX  1997', font=f, fill=(40, 40, 60))
    d.rounded_rectangle([W * .2, H * .55, W * .8, H * .9], 30, fill=(60, 50, 40))

def _floppy_label(im, d):
    W, H = im.size; d.rectangle([0, 0, W, H], fill=(250, 250, 246))
    d.rectangle([0, 0, W, 26], fill=(40, 110, 200))
    f = ImageFont.truetype(FB, 30)
    d.text((14, 40), 'KURO  HOMEWORK', font=f, fill=(30, 30, 30)); d.text((14, 84), 'DO NOT ERASE!!', font=f, fill=(200, 30, 30))

# ================================================================ 1. pager
def pager(rt):
    pg = node('pager', rt, (0, 0, .012))
    rbox('body', (.065, .045, .02), (0, 0, 0), mat('PG_Body', 0x1a1a1e, 0, .4, coat=.4), pg, .008, 3)
    rbox('lcd', (.042, .028, .002), (-.006, 0, .0105), mat('PG_LCD', 0x9ab87a, 0, .3, emit=0xb8e88a, emit_s=.5), pg, .002)
    text_mesh('digits', '8282', .011, (-.006, -.004, .0118), mat('PG_Digits', 0x1a2a14, 0, .5), pg, .0003, (0, 0, 0))
    for k in range(3): rbox(f'btn{k}', (.008, .006, .003), (.022, -.012 + k * .012, .011), mat('PG_Btn', [0xd81a1a, 0x5a5a5e, 0x5a5a5e][k], 0, .4), pg, .002, 1)
    rbox('clip', (.03, .004, .016), (0, .024, -.003), M_satin(), pg, .002)
    text_mesh('brand', 'KURO', .006, (-.006, -.017, .011), mat('PG_Brand', 0xc8c8c8, .6, .3), pg, .0002, (0, 0, 0))
    rbox('table', (.16, .12, .01), (0, 0, -.005), M_walnut(), rt, .004)
    D = 1.0
    clip(pg, 'buzz', 'location', [(i * .05, (.0015 * ((-1) ** i) if 4 < i < 16 else 0, 0, .015)) for i in range(21)], linear=True)
    clip(pg, 'buzz', 'rotation_euler', [(i * .05, (0, 0, .03 * ((-1) ** i) if 4 < i < 16 else 0)) for i in range(21)], linear=True)

# ================================================================ 2. VCR & tape
def vcr(rt):
    rbox('vcr_body', (.43, .3, .09), (0, 0, .045), mat('VC_Body', 0x2a2a2e, .4, .4), rt, .008)
    rbox('front', (.43, .01, .08), (0, -.15, .045), mat('VC_Front', 0x1a1a1e, 0, .3, coat=.4), rt, .004)
    rbox('slot', (.2, .012, .02), (-.08, -.152, .06), M_blackmatte(), rt, .002)
    rbox('display', (.08, .012, .022), (.12, -.153, .06), mat('VC_Disp', 0x0a1a0a, 0, .2, emit=0x3aff6a, emit_s=2), rt, .002)
    text_mesh('clock', '12:00', .014, (.12, -.16, .054), M_glow('VC_Digits', 0x5aff7a, 6), rt, .0003)
    for k in range(5): rbox(f'vbtn{k}', (.02, .012, .008), (-.05 + k * .03, -.153, .028), mat('VC_Btn', 0x5a5a5e, .4, .3), rt, .002, 1)
    text_mesh('logo', 'KURO VIDEO', .012, (-.15, -.156, .028), mat('VC_Logo', 0xc8c8c8, .6, .3), rt, .0003)
    tp = node('tape', rt, (-.08, -.32, .06))
    rbox('tape_m', (.187, .1, .025), (0, 0, 0), M_blackmatte(), tp, .003)
    for s in (-1, 1): cyl(f'reel_win{s}', .018, .002, (s * .05, 0, .0126), mat('VC_Win', 0x5a5a5e, 0, .05, transm=.5), tp, 24)
    rbox('tape_label', (.12, .03, .001), (0, .03, .013), M_paper(), tp, .0005, 1)
    D = 2.0
    clip(tp, 'insert', 'location', [(0, (-.08, -.32, .06)), (.4, (-.08, -.32, .06)), (1.2, (-.08, -.12, .06)), (1.4, (-.08, -.05, .06)), (D, (-.08, -.05, .06))])
    rest(.2)

# ================================================================ 3. floppy disks
def floppy_disks(rt):
    lab = mat('FD_Label', 0xffffff, 0, .6, tex=_tex('hd_floppy_label.jpg', (420, 140), _floppy_label))
    cols = [0x2a2a2e, 0x1a6ad8, 0xd81a3a, 0xf2c21a, 0x2ac86a]
    rnd = random.Random(2)
    for k, c in enumerate(cols):
        d = node(f'disk{k}', rt, (rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), .0035 + k * .0034), (0, 0, rnd.uniform(-.3, .3)))
        rbox(f'shell{k}', (.09, .094, .0033), (0, 0, 0), mat(f'FD_Shell{k}', c, 0, .35, coat=.3), d, .002, 2)
        rbox(f'shutter{k}', (.05, .03, .0035), (.005, .03, 0), M_satin(), d, .0006, 1)
        if k == len(cols) - 1: flat_uv(f'label{k}', .07, .045, (0, -.02, .0018), lab, d, (-math.pi / 2, 0, 0))
        else: rbox(f'label{k}', (.07, .045, .0003), (0, -.02, .0017), M_paper(), d, .0002, 1)
    for k in range(2):
        b = node(f'big{k}', rt, (.16 + k * .02, .05, .0012 + k * .0022), (0, 0, .4 + k * .2))
        rbox(f'big_shell{k}', (.133, .133, .002), (0, 0, 0), M_blackmatte(), b, .001, 1)
        cyl(f'big_hub{k}', .018, .0022, (0, 0, -.0001), mat('FD_Hub', 0x6a5a4a, .3, .5), b, 24)
        rbox(f'big_slot{k}', (.012, .035, .0022), (0, -.035, 0), mat('FD_Media', 0x5a4a3a, .2, .5), b, .001, 1)
    rbox('drive', (.15, .2, .045), (-.17, .02, .0225), mat('FD_Drive', 0xd8d0c0, 0, .5), rt, .006)
    rbox('drive_slot', (.1, .005, .006), (-.17, -.08, .025), M_blackmatte(), rt, .001)
    cyl('drive_led', .003, .003, (-.12, -.081, .012), M_glow('FD_LED', 0x3aff3a, 8), rt, 8, rot=(math.pi / 2, 0, 0))

# ================================================================ 4. virtual-pet egg toy
def pet_egg(rt):
    eg = node('toy', rt, (0, 0, .045))
    sculpt('shell', [E((0, 0, 0), 1, (.033, .014, .042))], eg, mat('PE_Shell', 0xf28ac8, 0, .25, coat=.7), .002, uv=.03)
    rbox('screen_bezel', (.032, .004, .032), (0, -.012, .006), mat('PE_Bezel', 0xf6f0f6, 0, .3), eg, .004)
    scr = rbox('screen', (.024, .004, .022), (0, -.0135, .006), mat('PE_LCD', 0xb8c89a, 0, .3, emit=0xc8e0a0, emit_s=.4), eg, .002)
    pet = node('pet', eg, (0, -.0158, .004))
    for (x, z) in ((0, 0), (-.003, .003), (.003, .003), (-.003, -.003), (.003, -.003), (0, .005), (-.005, 0), (.005, 0)):
        rbox(f'px{x}{z}', (.0026, .0005, .0026), (x, 0, z), mat('PE_Pixel', 0x1a2a14, 0, .5), pet, .0002, 1)
    for k in range(3): cyl(f'egg_btn{k}', .0035, .003, (-.009 + k * .009, -.012, -.022), mat('PE_Btn', 0xf2c21a, 0, .3), eg, 12, rot=(math.pi / 2, 0, 0))
    torus('chain_ring', .006, .0012, (0, 0, .045), M_satin(), eg, 16, 4, (0, math.pi / 2, 0))
    D = 1.6
    clip(eg, 'bounce', 'location', [(0, (0, 0, .045)), (.2, (0, 0, .08)), (.4, (0, 0, .045)), (.6, (0, 0, .07)), (.8, (0, 0, .045)), (D, (0, 0, .045))])
    clip(eg, 'bounce', 'rotation_euler', [(0, (0, 0, 0)), (.2, (0, .2, 0)), (.4, (0, 0, 0)), (.6, (0, -.15, 0)), (.8, (0, 0, 0)), (D, (0, 0, 0))])
    clip(pet, 'bounce', 'location', [(i * .2, ((.004 if i % 2 else -.004), -.0158, .004 + (.002 if i % 4 == 1 else 0))) for i in range(9)], linear=True)

# ================================================================ 5. ddakji
def ddakji(rt):
    def tile(name, col1, col2, loc, rot, parent):
        t = node(name, parent, loc, rot)
        rbox(name + '_base', (.1, .1, .008), (0, 0, 0), mat(f'DJ_{col1:x}', col1, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.6), t, .002, 1)
        for k in range(4):
            a = k * math.pi / 2
            v = [(0, 0, .0045), (math.cos(a) * .05 + math.cos(a + math.pi / 2) * .05, math.sin(a) * .05 + math.sin(a + math.pi / 2) * .05, .0045), (math.cos(a + math.pi / 2) * .05 + math.cos(a + math.pi) * .05, math.sin(a + math.pi / 2) * .05 + math.sin(a + math.pi) * .05, .0045)]
            mesh_obj(name + f'_flap{k}', v, [(0, 1, 2)], mat(f'DJ_{col2:x}', col2, 0, .6, double=True), t)
        for k in range(2): rbox(name + f'_crease{k}', (.14, .0015, .001), (0, 0, .005), mat('DJ_Crease', 0x1a1a1a, 0, .7, alpha=.4), t, .0003, 1, (0, 0, math.pi / 4 + k * math.pi / 2))
        return t
    tile('target', 0x1a6ad8, 0x2a8ae8, (0, 0, .004), (0, 0, .2), rt)
    th = tile('thrown', 0xd81a3a, 0xe83a4a, (0, 0, .4), (0, 0, -.3), rt)
    tile('spare', 0x2ac86a, 0x3ad87a, (.25, .15, .004), (0, 0, .7), rt)
    tile('spare2', 0xf2c21a, 0xf6d23a, (.26, .17, .013), (0, 0, .9), rt)
    tg = rt.children[0] if rt.children else None
    D = 1.6
    clip(th, 'slam', 'location', [(0, (.05, -.2, .45)), (.35, (.01, -.02, .015)), (D, (.01, -.02, .015))])
    clip(th, 'slam', 'rotation_euler', [(0, (.6, 0, -.3)), (.35, (0, 0, -.25)), (D, (0, 0, -.25))])
    tgt = [o for o in rt.children if o.name.startswith('target')][0]
    clip(tgt, 'slam', 'location', [(0, (0, 0, .004)), (.36, (0, 0, .004)), (.6, (.12, .1, .12)), (.9, (.2, .15, .004)), (D, (.2, .15, .004))])
    clip(tgt, 'slam', 'rotation_euler', [(0, (0, 0, .2)), (.36, (0, 0, .2)), (.9, (math.pi, 0, .5)), (D, (math.pi, 0, .5))])
    rest(1.2)

# ================================================================ 6. gonggi stones
def gonggi(rt):
    cols = [0xd81a3a, 0x1a6ad8, 0xf2c21a, 0x2ac86a, 0xc83ad8]
    rnd = random.Random(3)
    st = []
    for k, c in enumerate(cols):
        g = node(f'gonggi{k}', rt, (rnd.uniform(-.08, .08), rnd.uniform(-.06, .06), .0))
        sculpt(f'stone{k}', [E((0, 0, .009), 1, (.012, .01, .009)), E((.006, .003, .012), 1, (.007, .007, .006))], g, mat(f'GG_{k}', c, 0, .3, coat=.6), .0018, uv=.03)
        st.append(g)
    rbox('floor_mat', (.4, .3, .006), (0, 0, -.003), mat('GG_Mat', 0xd8b878, 0, .8, ntex='carpet_gray_nrm.jpg', nstr=2), rt, .002)
    D = 1.0
    x0, y0 = st[0].location.x, st[0].location.y
    clip(st[0], 'toss', 'location', [(0, (x0, y0, 0)), (.5, (x0, y0, .35)), (D, (x0, y0, 0))])
    clip(st[0], 'toss', 'rotation_euler', [(0, (0, 0, 0)), (D, (6, 4, 0))], linear=True)
    x1, y1 = st[1].location.x, st[1].location.y
    clip(st[1], 'toss', 'location', [(0, (x1, y1, 0)), (.4, (x1, y1, 0)), (.6, (x0 * .5, y0 * .5, .05)), (.9, (x0, y0, .02)), (D, (x0, y0, .02))])

# ================================================================ 7. marbles
def marbles(rt):
    from a_props_hd1 import M_glass
    rnd = random.Random(7)
    cols = [0x1a6ad8, 0xd81a3a, 0x2ac86a, 0xf2c21a, 0xc83ad8, 0x1ac8c8, 0xf28a1a]
    torus('chalk_ring', .3, .004, (0, 0, .0005), mat('MB_Chalk', 0xf6f6f6, 0, .95), rt, 64, 4)
    sculpt('dirt', [E((0, 0, -.01), 1, (.55, .5, .012))], rt, mat('MB_Dirt', 0xa8885a, 0, .95, ntex='sand_nrm.jpg', nstr=2), .03, uv=.2)
    mbs = []
    for k in range(9):
        m = node(f'marble{k}', rt, (rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), .008))
        sphere(f'glass{k}', .008, (0, 0, 0), mat('MB_Glass', 0xffffff, 0, .02, transm=1, ior=1.5), m, 20, 12)
        c = cols[k % len(cols)]
        for j in range(2):
            sculpt(f'swirl{k}{j}', [E((math.cos(j * 3.1) * .002, math.sin(j * 3.1) * .002, 0), 1, (.0055, .0015, .003), (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))], m, mat(f'MB_Swirl{k % len(cols)}', c, 0, .3, emit=c, emit_s=.15), .0008, uv=.02)
        mbs.append(m)
    sh = node('shooter', rt, (-.45, -.1, .011))
    sphere('shooter_glass', .011, (0, 0, 0), mat('MB_Glass', 0xffffff, 0, .02, transm=1, ior=1.5), sh, 20, 12)
    sculpt('shooter_core', [E((0, 0, 0), 1, (.006, .006, .006))], sh, mat('MB_Core', 0xffffff, 0, .4), .001, uv=.02)
    D = 1.6
    t = mbs[0]; tx, ty = t.location.x, t.location.y
    clip(sh, 'shoot', 'location', [(0, (-.45, -.1, .011)), (.5, (tx - .015, ty - .005, .011)), (.8, (tx - .03, ty, .011)), (D, (tx - .03, ty, .011))])
    clip(sh, 'shoot', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 20, 0)), (D, (0, 22, 0))])
    clip(t, 'shoot', 'location', [(0, (tx, ty, .008)), (.5, (tx, ty, .008)), (1.2, (tx + .3, ty + .1, .008)), (D, (tx + .32, ty + .105, .008))])
    clip(t, 'shoot', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (D, (-10, 30, 0))])
    rest(.4)

# ================================================================ 8. jegi
def jegi(rt):
    jg = node('jegi', rt, (0, 0, .03))
    cyl('coin', .015, .004, (0, 0, 0), mat('JG_Coin', 0xc8a050, 1, .35), jg, 24)
    cyl('coin_hole', .004, .0045, (0, 0, 0), M_blackmatte(), jg, 4)
    rnd = random.Random(5)
    for k in range(18):
        a = k * .35; L = rnd.uniform(.08, .12)
        stick(f'strand{k}', (math.cos(a) * .004, math.sin(a) * .004, .003), (math.cos(a) * .035, math.sin(a) * .035, L), .0035, mat(f'JG_Paper{k % 3}', [0xd81a3a, 0x1a6ad8, 0xf2c21a][k % 3], 0, .7, double=True), jg, 3)
    sh = None
    D = 1.2
    clip(jg, 'kick', 'location', [(0, (0, 0, .07)), (.6, (0, 0, .7)), (1.2, (0, 0, .07))])
    clip(jg, 'kick', 'rotation_euler', [(0, (0, 0, 0)), (.6, (.15, .1, 3)), (1.2, (0, 0, 6.28))])

# ================================================================ 9. spinning top & whip
def spinning_top(rt):
    tp = node('top', rt, (0, 0, 0))
    sp = node('spin', tp, (0, 0, 0))
    lathe('top_m', [(0, 0), (.004, .002), (.03, .035), (.038, .05), (.036, .056), (0, .058)], (0, 0, 0), M_walnut(), sp, 32)
    for k, c in enumerate((0xd81a3a, 0x1a6ad8, 0xf2c21a)): torus(f'band{k}', .031 + k * .002, .0025, (0, 0, .036 + k * .007), mat(f'TP_Band{k}', c, 0, .4), sp, 32, 6)
    cyl('top_cap', .036, .002, (0, 0, .056), mat('TP_Cap', 0xd81a3a, 0, .4), sp, 32)
    for k in range(4): rbox(f'cap_stripe{k}', (.07, .004, .0005), (0, 0, .0582), mat('TP_Stripe', 0xffffff, 0, .4), sp, .0002, 1, (0, 0, k * math.pi / 4))
    cyl('spike', .002, .006, (0, 0, -.004), M_satin(), sp, 8)
    wh = node('whip', rt, (.15, -.12, .01), (0, 1.5, .4))
    stick('whip_stick', (0, 0, 0), (.0, 0, .35), .008, M_walnut(), wh, 8)
    tube('whip_cord', [Vector((0, 0, .35)), Vector((0, .05, .45)), Vector((0, .02, .55)), Vector((0, -.05, .62)), Vector((0, -.08, .7))], .003, mat('TP_Cord', 0xd8c088, 0, .8), wh, 4)
    sculpt('ice', [E((0, 0, -.006), 1, (.4, .35, .006))], rt, mat('TP_Ice', 0xd8ecf6, 0, .05, coat=1), .02, uv=.2)
    D = 1.0
    clip(sp, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 6 * math.pi))], linear=True)
    clip(tp, 'spin', 'rotation_euler', [(i * .125, (.08 * math.sin(i * math.pi / 2), .08 * math.cos(i * math.pi / 2), 0)) for i in range(9)])
    clip(tp, 'spin', 'location', [(i * .125, (.01 * math.sin(i * math.pi / 4), .01 * math.cos(i * math.pi / 4), 0)) for i in range(9)])

# ================================================================ 10. yo-yo
def yoyo(rt):
    hand = node('hand_pt', rt, (0, 0, .9))
    sculpt('finger', [E((0, 0, 0), 1, (.012, .012, .03))], hand, mat('YY_Skin', 0xf0c8a8, 0, .5), .003, uv=.03)
    yy = node('yoyo', rt, (0, 0, .85))
    sp = node('spin', yy, (0, 0, 0))
    for s in (-1, 1):
        lathe(f'half{s}', [(0, 0), (.028, 0), (.03, .012), (.024, .016), (0, .016)], (s * .003, 0, 0), mat('YY_Red', 0xd81a3a, 0, .25, coat=.8), sp, 32).rotation_euler = (0, s * math.pi / 2, 0)
        cyl(f'cap{s}', .015, .002, (s * .019, 0, 0), mat('YY_Cap', 0xf6f6f6, .6, .3), sp, 24, rot=(0, math.pi / 2, 0))
    cyl('axle', .004, .006, (-.003, 0, 0), M_satin(), sp, 12, rot=(0, math.pi / 2, 0))
    st = node('string', rt, (0, 0, .9))
    stick('string_m', (0, 0, 0), (0, 0, -1), .0008, mat('YY_String', 0xf6f6f2, 0, .6), st, 4)
    D = 1.6
    clip(yy, 'drop', 'location', [(0, (0, 0, .85)), (.6, (0, 0, .25)), (.8, (0, 0, .24)), (1.4, (0, 0, .85)), (D, (0, 0, .85))])
    clip(st, 'drop', 'scale', [(0, (1, 1, .05)), (.6, (1, 1, .65)), (.8, (1, 1, .66)), (1.4, (1, 1, .05)), (D, (1, 1, .05))])
    clip(sp, 'drop', 'rotation_euler', [(0, (0, 0, 0)), (D, (30, 0, 0))], linear=True)
    rest(.7)

# ================================================================ 11. yeontan briquette stove
def yeontan_stove(rt):
    lathe('stove_body', [(0, 0), (.16, 0), (.16, .42), (.15, .43), (.12, .43), (.12, .41), (0, .41)], (0, 0, 0), mat('YT_Body', 0xb8b8b0, .4, .5, ntex='rough_metal.jpg', nstr=.5), rt, 40)
    cyl('vent', .03, .04, (0, -.155, .06), mat('YT_Vent', 0x3a3a3a, .5, .5), rt, 16, rot=(math.pi / 2, 0, 0))
    br = node('briquette', rt, (0, 0, .33))
    cyl('briq', .075, .08, (0, 0, 0), mat('YT_Coal', 0x2a2a2a, 0, .9, ntex='concrete_nrm.jpg', nstr=2), br, 32)
    for k in range(22):
        a = (k % 7) * .9 + (k // 7) * .3; r = (k // 7 + 1) * .018 if k < 21 else 0
        cyl(f'hole{k}', .006, .002, (math.cos(a) * r, math.sin(a) * r, .0805), M_glow('YT_Ember', 0xff4a0a, 6), br, 10)
    gl = node('glow', rt, (0, 0, .4))
    cyl('glow_m', .07, .002, (0, 0, 0), M_glow('YT_Glow', 0xff6a1a, 2.5), gl, 32)
    kt = node('kettle', rt, (0, 0, .43))
    lathe('kettle_m', [(0, 0), (.1, 0), (.11, .05), (.1, .1), (.05, .12), (.03, .13), (0, .13)], (0, 0, 0), mat('YT_Kettle', 0xc8a050, .9, .3), kt, 32)
    tube('spout', [Vector((.09, 0, .03)), Vector((.14, 0, .08)), Vector((.17, 0, .12))], .012, mat('YT_Kettle', 0xc8a050, .9, .3), kt, 8)
    tube('k_handle', [Vector((-.06, 0, .11)), Vector((-.03, 0, .19)), Vector((.03, 0, .19)), Vector((.06, 0, .11))], .006, M_blackmatte(), kt, 6)
    puffs(rt, (.17, 0, .56), 6, 2.0, .4, .025, 'steam', 0, .05)
    for k in range(3): cyl(f'used{k}', .075, .08, (.3 + (k % 2) * .02, .15, .04 + k * .08), mat('YT_Ash', 0xd8c8b8, 0, 1, ntex='concrete_nrm.jpg', nstr=2), rt, 32)
    rbox('tongs_a', (.006, .3, .006), (-.25, .1, .006), M_satin(), rt, .002, 1, (0, 0, .1))
    D = 2.0
    clip(gl, 'glow', 'scale', [(i * .25, ((1 + .2 * math.sin(i * 2.3),) * 2 + (1,))) for i in range(9)])
    clip(kt, 'glow', 'rotation_euler', [(i * .25, (.01 * math.sin(i * 3.1), .01 * math.cos(i * 2.7), 0)) for i in range(9)])

# ================================================================ 12. cassette & pencil rewind
def cassette_pencil(rt):
    cs = node('cassette', rt, (0, 0, .006), (0, 0, .15))
    rbox('shell', (.1, .064, .012), (0, 0, 0), mat('CP_Shell', 0xffffff, 0, .05, transm=.75, alpha=.75, coat=.6), cs, .003)
    lab = mat('CP_Label', 0xffffff, 0, .6, tex=_tex('hd_cassette_label.jpg', (500, 300), _cass_label))
    flat_uv('label', .088, .052, (0, 0, .0062), lab, cs, (-math.pi / 2, 0, 0))
    reels = []
    for s in (-1, 1):
        r = node(f'reel{s}', cs, (s * .021, .003, 0))
        cyl(f'hub{s}', .008, .013, (0, 0, -.0065), mat('CP_Hub', 0xffffff, 0, .4), r, 6)
        for k in range(6): rbox(f'tooth{s}{k}', (.002, .003, .013), (math.cos(k * 1.047) * .0075, math.sin(k * 1.047) * .0075, 0), mat('CP_Hub', 0xffffff, 0, .4), r, .0005, 1, (0, 0, k * 1.047))
        cyl(f'tape_pack{s}', .018 if s < 0 else .012, .006, (0, 0, -.003), mat('CP_Tape', 0x3a2a1a, .3, .4), r, 32)
        reels.append(r)
    pc = node('pencil', rt, (-.021 * math.cos(.15), .003, .02))
    pn = node('pencil_spin', pc, (0, 0, 0))
    cyl('pencil_body', .0045, .17, (0, 0, -.003), mat('CP_Pencil', 0xf2c21a, 0, .4), pn, 6)
    cyl('pencil_tip_wood', .0045, .02, (0, 0, -.023), mat('CP_Wood', 0xe8c898, 0, .6), pn, 6, r2=.001)
    cyl('ferrule', .0048, .012, (0, 0, .167), M_satin(), pn, 12)
    cyl('eraser', .0046, .012, (0, 0, .179), mat('CP_Eraser', 0xf28aa8, 0, .6), pn, 12)
    pc.rotation_euler = (0, 0, 0)
    tube('tape_loose', [Vector((.04, -.03, .004)), Vector((.08, -.06, .003)), Vector((.12, -.03, .002)), Vector((.1, .01, .002)), Vector((.06, -.01, .003))], .0015, mat('CP_Tape', 0x3a2a1a, .3, .4), rt, 3)
    D = 2.0
    clip(pc, 'rewind', 'rotation_euler', [(i * .25, (.15 * math.sin(i * math.pi / 2), .15 * math.cos(i * math.pi / 2), 0)) for i in range(9)], linear=True)
    for r in reels: clip(r, 'rewind', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 4 * math.pi))], linear=True)
    clip(pn, 'rewind', 'rotation_euler', [(0, (0, 0, 0)), (D, (0, 0, 4 * math.pi))], linear=True)

for _k in ('pager', 'vcr', 'floppy_disks', 'pet_egg', 'ddakji', 'gonggi', 'marbles', 'jegi', 'spinning_top', 'yoyo', 'yeontan_stove', 'cassette_pencil'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('pager', 'vcr', 'floppy_disks', 'pet_egg', 'ddakji', 'gonggi', 'marbles', 'jegi', 'spinning_top', 'yoyo',
                                            'yeontan_stove', 'cassette_pencil')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
