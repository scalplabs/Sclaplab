"""Props HD batch 28 (traditional & folk instruments): haegeum (bow saws), daegeum flute on stand, kkwaenggwari small gong (mallet strikes),
jing big gong on frame (struck, shivers), sogo hand drum with ribbons (twirls), taepyeongso shawm, harmonica (slides along),
ocarina, banjo (strings shiver), bagpipe (bag breathes), marimba (two mallets strike), kalimba (thumbs pluck tines).
run: python3 a_props_hd28.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_props_hd1 import (node, stick, rbox, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass, M_blackgloss, M_blackmatte, M_rubber, M_glass, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E

def M_bamboo(): return mat('IN_Bamboo', 0xd8b878, 0, .45, coat=.5)
def M_hide(): return mat('IN_Hide', 0xf2e6c8, 0, .7, ntex='leather_brown_nrm.jpg', nstr=.4)
def M_red(): return mat('IN_RedLacquer', 0xb81a1a, 0, .3, coat=.7)
def M_str(): return mat('IN_String', 0xf2ead8, 0, .5)

def stand_tray(rt, w=.5, d=.3):
    rbox('stand_top', (w, d, .02), (0, 0, .01), M_walnut(), rt, .005)

# ================================================================ 1. haegeum
def haegeum(rt):
    hg = node('haegeum', rt, (0, 0, 0))
    lathe('stand', [(0, 0), (.09, 0), (.08, .015), (.03, .02), (0, .02)], (0, 0, 0), M_walnut(), hg, 32)
    cyl('resonator', .05, .1, (0, .05, .075), M_bamboo(), hg, 32, rot=(math.pi / 2, 0, 0))
    for k in range(3): torus(f'res_ring{k}', .051, .002, (0, .04 - k * .04, .075), mat('IN_BambooD', 0xa8884a, 0, .5), hg, 32, 4, (math.pi / 2, 0, 0))
    cyl('skin', .047, .002, (0, -.051, .075), M_hide(), hg, 32, rot=(math.pi / 2, 0, 0))
    stick('neck', (0, 0, .12), (0, .0, .78), .009, M_bamboo(), hg, 12)
    for k in range(2): cyl(f'peg{k}', .007, .1, (-.05, 0, .66 + k * .06), M_walnut(), hg, 8, rot=(0, math.pi / 2, 0))
    rbox('bridge', (.02, .006, .014), (0, -.055, .08), M_walnut(), hg, .002)
    for k in range(2): stick(f'string{k}', (-.004 + k * .008, -.058, .05), (-.004 + k * .008, -.012, .66 + k * .06), .0006, M_str(), hg, 3)
    tube('sangwon', [Vector((-.01, -.012, .45)), Vector((0, -.02, .455)), Vector((.01, -.012, .45))], .003, mat('IN_Silk', 0xd81a3a, 0, .6), hg, 6)
    bw = node('bow', rt, (0, -.035, .25))
    tube('bow_stick', [Vector((-.35, 0, 0)), Vector((-.1, 0, .03)), Vector((.2, 0, .02)), Vector((.35, 0, -.02))], .005, M_walnut(), bw, 8)
    stick('bow_hair', (-.34, 0, -.008), (.34, 0, -.025), .003, mat('IN_Horsehair', 0xf6f2e6, 0, .6), bw, 4)
    D = 2.0
    clip(bw, 'play', 'location', [(0, (-.12, -.035, .25)), (1.0, (.12, -.035, .24)), (D, (-.12, -.035, .25))])

# ================================================================ 2. daegeum on stand
def daegeum(rt):
    stand_tray(rt, .9, .25)
    for s in (-1, 1): rbox(f'cradle{s}', (.04, .1, .08), (s * .3, 0, .06), M_walnut(), rt, .01)
    fl = node('flute', rt, (0, 0, .12))
    stick('body', (-.42, 0, 0), (.42, 0, 0), .014, M_bamboo(), fl, 24)
    for k in range(9): torus(f'node{k}', .0145, .0025, (-.38 + k * .095, 0, 0), mat('IN_BambooD', 0xa8884a, 0, .5), fl, 24, 6, (0, math.pi / 2, 0))
    for k in range(6): cyl(f'hole{k}', .004, .003, (.1 + k * .04, 0, .0125), M_blackmatte(), fl, 10)
    cyl('embouchure', .005, .003, (-.32, 0, .0125), M_blackmatte(), fl, 10)
    rbox('membrane_cover', (.02, .02, .004), (-.25, 0, .013), mat('IN_Membrane', 0xf6f2e6, 0, .3, transm=.4), fl, .002)
    for k in range(3): torus(f'bind{k}', .0148, .0015, (-.4 + k * .005, 0, 0), M_red(), fl, 24, 4, (0, math.pi / 2, 0))
    tube('tassel_cord', [Vector((.42, 0, 0)), Vector((.46, 0, -.04)), Vector((.47, 0, -.1))], .002, M_red(), fl, 4)
    for k in range(10): stick(f'tassel{k}', (.47, 0, -.1), (.47 + (k - 4.5) * .002, (k % 3 - 1) * .003, -.17), .0012, M_red(), fl, 3)

# ================================================================ 3. kkwaenggwari
def kkwaenggwari(rt):
    gg = node('gong', rt, (0, 0, .2), (math.pi / 2 - .2, 0, 0))
    lathe('gong_m', [(0, 0), (.1, 0), (.105, .004), (.1, .03), (.096, .03), (.096, .006), (0, .006)], (0, 0, 0), mat('IN_Bronze', 0xc8a050, 1, .3, ntex='rough_metal.jpg', nstr=.3), gg, 48)
    tube('cord', [Vector((.09, 0, .03)), Vector((.12, 0, .06)), Vector((.14, 0, .1))], .003, M_red(), gg, 4)
    ml = node('mallet', rt, (.05, -.12, .25), (0, 0, .4))
    stick('mallet_stick', (0, 0, 0), (0, .22, .0), .006, M_bamboo(), ml, 8)
    sphere('mallet_head', .018, (0, 0, 0), M_walnut(), ml, 16, 10, (1, 1, 1.3))
    D = 1.0
    clip(ml, 'strike', 'rotation_euler', [(0, (.6, 0, .4)), (.2, (-.15, 0, .4)), (.35, (.2, 0, .4)), (.5, (-.15, 0, .4)), (D, (.6, 0, .4))])
    clip(gg, 'strike', 'rotation_euler', [(i * .05, (math.pi / 2 - .2 + (.04 * math.sin(i * 3) * math.exp(-i * .15) if i >= 4 else 0), 0, 0)) for i in range(21)], linear=True)

# ================================================================ 4. jing gong on frame
def jing(rt):
    wm = M_walnut()
    for s in (-1, 1):
        stick(f'leg{s}', (s * .45, .15, 0), (s * .35, 0, 1.0), .025, wm, rt, 10)
        stick(f'leg_b{s}', (s * .45, -.15, 0), (s * .35, 0, 1.0), .025, wm, rt, 10)
    stick('top_bar', (-.4, 0, 1.0), (.4, 0, 1.0), .025, wm, rt, 10)
    for s in (-1, 1): sphere(f'finial{s}', .04, (s * .42, 0, 1.03), M_red(), rt, 16, 10)
    gg = node('jing', rt, (0, 0, .97))
    tube('hang_cord', [Vector((0, 0, .03)), Vector((-.05, 0, -.03)), Vector((0, 0, -.08)), Vector((.05, 0, -.03)), Vector((0, 0, .03))], .006, M_red(), gg, 6)
    gm = node('disc', gg, (0, 0, -.38))
    lathe('jing_m', [(0, 0), (.29, 0), (.3, .006), (.28, .07), (.27, .07), (.27, .01), (0, .012)], (0, 0, 0), mat('IN_Bronze', 0xc8a050, 1, .32, ntex='rough_metal.jpg', nstr=.3), gm, 64).rotation_euler = (math.pi / 2, 0, 0)
    cyl('boss_mark', .05, .002, (0, -.0125, 0), mat('IN_BronzeD', 0x8a6a30, 1, .4), gm, 32, rot=(math.pi / 2, 0, 0))
    ml = node('mallet', rt, (.2, -.4, .55))
    stick('ml_stick', (0, 0, 0), (.25, -.05, -.1), .01, wm, ml, 8)
    sphere('ml_head', .055, (0, 0, 0), mat('IN_Wrap', 0xf6f2e6, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=2), ml, 20, 12)
    D = 2.0
    clip(ml, 'strike', 'location', [(0, (.25, -.5, .6)), (.3, (.05, -.06, .6)), (.4, (.15, -.3, .6)), (D, (.25, -.5, .6))])
    clip(gg, 'strike', 'rotation_euler', [(i * .1, ((.05 * math.sin(i * 1.8) * math.exp(-(i - 3) * .12)) if i >= 3 else 0, 0, 0)) for i in range(21)])
    clip(gm, 'strike', 'scale', [(i * .05, ((1 + (.012 * math.sin(i * 4) * math.exp(-(i - 6) * .1) if i >= 6 else 0),) * 3)) for i in range(41)], linear=True)

# ================================================================ 5. sogo
def sogo(rt):
    sg = node('sogo', rt, (0, 0, .4))
    dr = node('drum', sg, (0, 0, 0))
    cyl('shell', .1, .05, (0, -.025, 0), M_red(), dr, 40, rot=(math.pi / 2, 0, 0))
    for s in (-1, 1):
        cyl(f'head{s}', .102, .004, (0, s * .027, 0), M_hide(), dr, 40, rot=(math.pi / 2, 0, 0))
        cyl(f'taegeuk{s}', .04, .001, (0, s * .0295, 0), mat('IN_Blue', 0x1a3a9a, 0, .5), dr, 32, rot=(math.pi / 2, 0, 0))
        cyl(f'taegeuk_r{s}', .04, .0012, (0, s * .0296, 0), M_red(), dr, 32, rot=(math.pi / 2, 0, 0)).scale = (1, 1, .5)
    stick('handle', (0, 0, -.1), (0, 0, -.26), .012, M_walnut(), sg, 10)
    rnd = random.Random(4)
    for k, c in enumerate((0xd81a3a, 0xf2c21a, 0x1a6ad8, 0x2ac86a, 0xf6f6f6)):
        tube(f'ribbon{k}', [Vector((0, 0, -.26)), Vector((rnd.uniform(-.04, .04), rnd.uniform(-.02, .02), -.36)), Vector((rnd.uniform(-.06, .06), rnd.uniform(-.03, .03), -.46))], .004, mat(f'IN_Rib{k}', c, 0, .5), sg, 4).scale = (1, .3, 1)
    stk = node('stick', rt, (.15, -.05, .45), (0, .6, 0))
    stick('stick_m', (0, 0, 0), (0, 0, .25), .006, M_walnut(), stk, 8)
    D = 1.6
    clip(sg, 'twirl', 'rotation_euler', [(i * .2, (.12 * math.sin(i * 1.4), 0, .5 * math.sin(i * .8))) for i in range(9)])
    clip(stk, 'twirl', 'rotation_euler', [(0, (0, .6, 0)), (.3, (0, 1.2, 0)), (.4, (0, .9, 0)), (.8, (0, .6, 0)), (1.1, (0, 1.2, 0)), (1.2, (0, .9, 0)), (D, (0, .6, 0))])

# ================================================================ 6. taepyeongso
def taepyeongso(rt):
    stand_tray(rt, .5, .2)
    tp = node('shawm', rt, (0, 0, .04), (0, math.pi / 2, 0))
    lathe('body', [(0, 0), (.012, 0), (.014, .1), (.016, .22), (.018, .3), (0, .3)], (0, 0, .02), mat('IN_Jujube', 0x6a2a14, 0, .35, coat=.6), tp, 24)
    lathe('bell', [(.016, 0), (.03, .03), (.06, .07), (.075, .085), (.07, .088), (.05, .07), (.015, .005)], (0, 0, .3), mat('IN_Bronze', 0xc8a050, 1, .3), tp, 40, close_top=False, close_bot=False)
    lathe('mouthpiece', [(0, 0), (.006, 0), (.008, .03), (.012, .04), (0, .04)], (0, 0, -.02), M_brass(), tp, 16)
    rbox('reed', (.01, .003, .025), (0, 0, -.035), mat('IN_Reed', 0xd8c088, 0, .5), tp, .001)
    for k in range(8): cyl(f'hole{k}', .0035, .004, (-.0145, 0, .08 + k * .025), M_blackmatte(), tp, 8, rot=(0, math.pi / 2, 0))
    for k in range(3): torus(f'ring{k}', .0155, .002, (0, 0, .06 + k * .1), M_brass(), tp, 24, 4)

# ================================================================ 7. harmonica
def harmonica(rt):
    hm = node('harmonica', rt, (0, 0, .015))
    rbox('comb', (.1, .026, .014), (0, 0, 0), mat('IN_Comb', 0x1a1a1e, 0, .4), hm, .002)
    for s in (-1, 1): rbox(f'cover{s}', (.102, .03, .004), (0, .0, s * .009), M_chrome(), hm, .002, 2)
    for k in range(10): rbox(f'hole{k}', (.006, .004, .007), (-.0405 + k * .009, -.0135, 0), M_blackmatte(), hm, .001, 1)
    text_mesh('brand', 'KURO BLUES', .007, (0, 0, .0112), mat('IN_Engrave', 0x5a5a5e, .8, .4), hm, .0002, (0, 0, 0))
    for k in range(10): text_mesh(f'num{k}', str(k + 1), .004, (-.0405 + k * .009, -.006, .0112), mat('IN_Engrave', 0x5a5a5e, .8, .4), hm, .0002, (0, 0, 0))
    rbox('case', (.12, .045, .03), (.12, .05, .015), mat('IN_Case', 0x1a3a6a, 0, .5, ntex='leather_black_nrm.jpg'), rt, .006)
    D = 2.0
    clip(hm, 'slide', 'location', [(0, (-.04, 0, .015)), (1.0, (.04, 0, .015)), (D, (-.04, 0, .015))])
    clip(hm, 'slide', 'rotation_euler', [(i * .25, (.05 * math.sin(i * 1.6), 0, 0)) for i in range(9)])

# ================================================================ 8. ocarina
def ocarina(rt):
    oc = node('ocarina', rt, (0, 0, 0))
    om = mat('IN_Ceramic', 0x3a6a9a, 0, .3, coat=.7)
    sculpt('body', [E((0, 0, .04), 1, (.08, .05, .04)), E((-.08, 0, .04), 1, (.03, .025, .022)), E((.06, .02, .045), 1, (.035, .03, .03))], oc, om, .003, uv=.05)
    rbox('mouth', (.035, .014, .012), (-.12, 0, .045), om, oc, .004)
    cyl('windway', .002, .005, (-.137, 0, .045), M_blackmatte(), oc, 8, rot=(0, math.pi / 2, 0))
    rbox('labium', (.01, .012, .003), (-.08, 0, .081), M_blackmatte(), oc, .001)
    for k, (x, y) in enumerate(((-.03, -.02), (-.01, -.025), (.01, -.025), (.03, -.02), (-.03, .02), (-.01, .025), (.01, .025), (.03, .02))):
        cyl(f'hole{k}', .0045 + (k % 3) * .0005, .003, (x, y, .079 - abs(y) * .4), M_blackmatte(), oc, 12)
    for k in range(2): cyl(f'thumb{k}', .004, .003, (-.01 + k * .03, 0, .0005), M_blackmatte(), oc, 12)
    torus('lanyard_ring', .006, .0015, (.1, .02, .06), M_satin(), oc, 16, 4, (math.pi / 2, 0, 0))
    tube('lanyard', [Vector((.1, .02, .06)), Vector((.14, .06, .01)), Vector((.08, .12, .003)), Vector((-.02, .1, .003))], .0015, M_red(), rt, 4)

# ================================================================ 9. banjo
def banjo(rt):
    bj = node('banjo', rt, (0, 0, .12), (0, -1.3, 0))
    cyl('rim', .14, .06, (0, -.03, 0), M_walnut(), bj, 48, rot=(math.pi / 2, 0, 0))
    cyl('head', .135, .004, (0, -.032, 0), mat('IN_Head', 0xf6f2e6, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.3), bj, 48, rot=(math.pi / 2, 0, 0))
    torus('tension_hoop', .138, .006, (0, -.033, 0), M_chrome(), bj, 48, 8, (math.pi / 2, 0, 0))
    for k in range(20):
        a = k * math.pi / 10
        rbox(f'bracket{k}', (.008, .03, .008), (math.cos(a) * .145, -.02, math.sin(a) * .145), M_chrome(), bj, .002, 1)
    rbox('neck', (.04, .025, .55), (0, -.02, .38), M_walnut(), bj, .006)
    rbox('fretboard', (.038, .005, .55), (0, -.035, .38), mat('IN_Ebony', 0x1a1410, 0, .4), bj, .002)
    for k in range(18): rbox(f'fret{k}', (.039, .002, .002), (0, -.038, .14 + k * .028), M_satin(), bj, .0006, 1)
    rbox('headstock', (.06, .025, .13), (0, -.02, .72), M_walnut(), bj, .01)
    for k in range(4): cyl(f'tuner{k}', .006, .03, (.03 + .0, .0, .67 + k * .03), M_chrome(), bj, 10, rot=(0, math.pi / 2, 0))
    rbox('bridge', (.05, .008, .008), (0, -.038, -.04), M_walnut(), bj, .002)
    sg = node('strings', bj, (0, -.04, 0))
    for k in range(5): stick(f'string{k}', (-.012 + k * .006, 0, -.12), (-.012 + k * .006, 0, .68), .0005, M_satin(), sg, 3)
    rbox('tailpiece', (.04, .006, .04), (0, -.036, -.12), M_chrome(), bj, .003)
    D = .5
    clip(sg, 'strum', 'scale', [(i * .05, ((1.6 if i % 2 else .6) if i < 6 else 1, 1, 1)) for i in range(11)], linear=True)

# ================================================================ 10. bagpipe
def bagpipe(rt):
    lathe('disp_base', [(0, 0), (.18, 0), (.17, .02), (.03, .03), (0, .03)], (0, .1, 0), M_walnut(), rt, 32)
    stick('disp_pole', (0, .1, .03), (0, .1, .5), .012, M_satin(), rt, 10)
    tube('disp_arm', [Vector((0, .1, .5)), Vector((0, .1, .58)), Vector((0, .03, .6))], .01, M_satin(), rt, 8)
    bp = node('bagpipe', rt, (0, 0, .58))
    bag = node('bag', bp, (0, 0, 0))
    sculpt('bag_m', [E((0, 0, 0), 1, (.2, .12, .14))], bag, mat('IN_Tartan', 0x2a5a3a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=2.5), .008, uv=.1)
    for k, (x, h) in enumerate(((-.06, .55), (0, .45), (.06, .4))):
        lathe(f'drone{k}', [(0, 0), (.012, 0), (.012, h * .45), (.015, h * .48), (.012, h * .5), (.012, h * .9), (.025, h), (0, h)], (x, .02, .1), mat('IN_Drone', 0x1a1410, 0, .3, coat=.5), bp, 16).rotation_euler = (-.35, 0, 0)
    stick('blowpipe', (.1, -.05, .05), (.25, -.12, .2), .01, mat('IN_Drone', 0x1a1410, 0, .3), bp, 10)
    lathe('chanter', [(0, 0), (.015, 0), (.012, .05), (.012, .3), (.02, .33), (0, .33)], (.05, -.05, -.05), mat('IN_Drone', 0x1a1410, 0, .3), bp, 16).rotation_euler = (math.pi - .3, 0, 0)
    for k in range(3): tube(f'cord{k}', [Vector((-.06 + k * .06, .02, .3)), Vector((-.03 + k * .03, .05, .25)), Vector((-.05 + k * .05, .1, .18))], .003, M_red(), bp, 4)
    D = 2.0
    clip(bag, 'breathe', 'scale', [(0, (1, 1, 1)), (1.0, (1.1, 1.15, 1.08)), (D, (1, 1, 1))])

# ================================================================ 11. marimba
def marimba(rt):
    wm = M_walnut()
    for s in (-1, 1):
        rbox(f'end{s}', (.04, .4, .8), (s * .62, 0, .4), wm, rt, .01)
        rbox(f'foot{s}', (.06, .5, .04), (s * .62, 0, .02), wm, rt, .01)
    for s in (-1, 1): rbox(f'rail{s}', (1.24, .03, .03), (0, s * .14, .82), wm, rt, .006)
    bm = mat('IN_Rosewood', 0x8a3a24, 0, .35, coat=.5)
    bars = []
    for k in range(18):
        x = -.56 + k * .066; L = .32 - k * .009
        b = rbox(f'bar{k}', (.058, L, .02), (x, 0, .85), bm, rt, .004)
        lathe(f'resonator{k}', [(0, 0), (.022, 0), (.022, .5 - k * .015), (0, .5 - k * .015)], (x, 0, .82 - (.5 - k * .015)), M_chrome(), rt, 16)
        bars.append(b)
    mallets = []
    for k, x in enumerate((-.2, .2)):
        m = node(f'mallet{k}', rt, (x, -.35, .95))
        stick(f'm_shaft{k}', (0, 0, 0), (0, -.3, .1), .005, M_bamboo(), m, 8)
        sphere(f'm_head{k}', .025, (0, 0, 0), mat('IN_Yarn', 0x1a6ad8, 0, .9, ntex='carpet_gray_nrm.jpg', nstr=2), m, 16, 10)
        mallets.append(m)
    D = 1.0
    for k, m in enumerate(mallets):
        x0 = (-.2, .2)[k]
        clip(m, 'play', 'location', [(i * .125, (x0 + .1 * math.sin(i * .9 + k), -.02, .95 - (.08 if (i + k) % 2 else 0))) for i in range(9)])

# ================================================================ 12. kalimba
def kalimba(rt):
    kb = node('kalimba', rt, (0, 0, .025))
    rbox('box', (.18, .13, .045), (0, 0, 0), mat('IN_Koa', 0xa8683a, 0, .35, coat=.6, tex='wood_pine_col.jpg'), kb, .01)
    cyl('sound_hole', .02, .002, (0, .03, .0225), M_blackmatte(), kb, 32)
    rbox('bar_a', (.17, .008, .008), (0, -.03, .026), M_chrome(), kb, .002)
    rbox('bar_b', (.17, .01, .006), (0, -.01, .025), M_satin(), kb, .002)
    tines = []
    for k in range(17):
        x = -.072 + k * .009
        L = .06 + .04 * (1 - abs(k - 8) / 8)
        t = node(f'tine{k}', kb, (x, -.02, .028))
        rbox(f'tine_m{k}', (.005, L, .0015), (0, -L / 2 + .015, 0), M_chrome(), t, .0006, 1)
        tines.append(t)
    for k in range(17): text_mesh(f'note{k}', 'CDEFGAB'[k % 7], .004, (-.072 + k * .009, -.035, .0228), mat('IN_NoteTxt', 0xf6f2e6, 0, .4), kb, .0002, (0, 0, 0)) if k % 2 == 0 else None
    D = 1.0
    for k in (6, 8, 10):
        clip(tines[k], 'pluck', 'rotation_euler', [(i * .05, ((.06 * math.sin(i * 2.5) * math.exp(-(i - 2 - k % 3) * .3)) if i >= 2 + k % 3 else 0, 0, 0)) for i in range(21)], linear=True)

for _k in ('haegeum', 'daegeum', 'kkwaenggwari', 'jing', 'sogo', 'taepyeongso', 'harmonica', 'ocarina', 'banjo', 'bagpipe', 'marimba', 'kalimba'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {f'ka_{k}': globals()[k] for k in ('haegeum', 'daegeum', 'kkwaenggwari', 'jing', 'sogo', 'taepyeongso', 'harmonica', 'ocarina', 'banjo', 'bagpipe',
                                            'marimba', 'kalimba')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
