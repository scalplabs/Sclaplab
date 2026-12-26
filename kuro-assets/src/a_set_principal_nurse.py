"""Walk-in sets: a school principal's office, and a school nurse's office.
ka_set_principal: KURO 고등학교 교장실 (about 7 x 6 m): a heavy desk with a nameplate and a flag stand with the school
  banner, a leather sofa set around a tea table with a tea set, a trophy cabinet with cups and plaques, a framed school
  motto, bookshelves, a window with venetian blinds and daylight, plants.
  Clips: 'illuminate', 'blinds' (blinds tilt open), 'tea' (tea cup lifts off its saucer).
ka_set_nurse_office: KURO 고등학교 보건실 (about 7 x 5.5 m): two beds with sliding curtains, a glass-front medicine
  cabinet, a nurse's desk with a monitor, a height scale, an eye chart, a first-aid kit, a small fridge, a sink and
  posters.  Clips: 'illuminate', 'curtain' (bed curtain opens), 'cabinet' (medicine cabinet door opens).
All names fictional (KURO).  run: python3 a_set_principal_nurse.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)

def hollow(name, size, loc, m, parent, t=.025):
    """open-front carcass (front at -y): back, sides, top, bottom"""
    w, d, h = size; x, y, z = loc
    box(f'{name}_back', (w, t, h), (x, y + d / 2 - t / 2, z), m, parent)
    for sx in (-1, 1): box(f'{name}_side{sx}', (t, d, h), (x + sx * (w / 2 - t / 2), y, z), m, parent)
    for sz in (-1, 1): box(f'{name}_tb{sz}', (w, d, t), (x, y, z + sz * (h / 2 - t / 2)), m, parent)

def principal(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -3, 3, 2.8
    box('floor', (7, 6, .04), (0, 0, -.02), mat('PR_Floor', 0xffffff, 0, .45, tex='wood_dark_col.jpg', coat=.3), rt)
    box('carpet', (3.4, 2.4, .01), (-1.2, -.9, .005), mat('PR_Carpet', 0x6a2a2a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), rt)
    box('ceiling', (7, 6, .04), (0, 0, H + .02), mat('PR_Ceil', 0xf2f0ea, 0, .8), rt)
    wm = mat('PR_Wall', 0xece4d4, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(3.9, 6.5, .9, 2.4)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 1.5, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('wainscot_l', (.02, 6, 1.0), (X0 + .085, 0, .5), M_walnut(), rt)
    plane_uv('outside', 14, 6, (1.7, Y1 + 4, 2.0), mat('PR_Out', 0xd8ecf8, 0, 1, emit=0xd8ecf8, emit_s=3), rt, rot=(0, 0, PI))
    blinds = []
    for q in range(26):
        b = box(f'blind{q}', (2.6, .02, .055), (1.7, Y1 - .03, .95 + q * .056), mat('PR_Blind', 0xe8e0cc, .2, .5), rt, rot=(1.35, 0, 0)); blinds.append(b)
    dk = node('desk', rt, (1.6, 1.6, 0))
    box('dk_top', (2.0, .95, .07), (0, 0, .76), M_walnut(), dk)
    box('dk_front', (2.0, .05, .7), (0, -.45, .38), M_walnut(), dk)
    for sx in (-1, 1): box(f'dk_ped{sx}', (.5, .85, .72), (sx * .72, 0, .37), M_walnut(), dk)
    box('dk_glass', (1.9, .85, .01), (0, 0, .8), mat('PR_DGlass', 0xffffff, 0, .02, transm=1, alpha=.25), dk)
    box('dk_np', (.45, .07, .1), (0, -.33, .85), mat('PR_Brass', 0xc8a050, 1, .25), dk)
    sign('pr_np', ['교장 박정호'], .42, .07, (0, -.37, .85), (200, 160, 80), (30, 20, 10), dk, res=(420, 70), emit=0)
    box('dk_papers', (.21, .3, .02), (-.5, 0, .81), mat('PR_Paper', 0xf4f2ec, 0, .8), dk)
    cyl('dk_pencup', .04, .1, (.6, .1, .85), M_blackgloss(), dk, 12)
    exec_chair('pr_chair', rt, (1.6, 2.4, 0), 0, 0x1a1410, 1.35)
    fl = node('flag', rt, (3.0, 2.6, 0))
    cyl('fl_base', .2, .05, (0, 0, .025), M_satin(), fl, 16)
    stick('fl_pole', (0, 0, 0), (0, 0, 2.3), .015, mat('PR_Gold', 0xc8a050, 1, .25), fl, 8)
    sphere('fl_top', .04, (0, 0, 2.33), mat('PR_Gold', 0xc8a050, 1, .25), fl, 10, 8)
    sign('pr_banner', ['KURO', '고등학교'], .7, 1.0, (-.37, 0, 1.75), (20, 50, 120), (255, 230, 120), fl, rot=(0, 0, -PI / 2 + .3), fs=70, res=(350, 500), emit=0)
    # sofa set
    sofa_m = mat('PB_Leather1a1410', 0xffffff, 0, .35, tex='leather_black_col.jpg', ntex='leather_black_nrm.jpg', nstr=.5, coat=.3)
    for k, (loc, rz, w) in enumerate((((-1.2, .2, 0), PI, 2.0), ((-1.2, -2.0, 0), 0, 2.0), ((-2.7, -.9, 0), -PI / 2, 1.0))):
        so = node(f'sofa{k}', rt, loc, (0, 0, rz))
        rbox(f'so{k}_seat', (w, .8, .42), (0, 0, .21), sofa_m, so, .06)
        rbox(f'so{k}_back', (w, .22, .5), (0, -.32, .62), sofa_m, so, .06)
        for sx in (-1, 1): rbox(f'so{k}_arm{sx}', (.2, .8, .58), (sx * w / 2, 0, .3), sofa_m, so, .06)
    tb = node('teatable', rt, (-1.2, -.9, 0))
    box('tb_top', (1.4, .7, .05), (0, 0, .42), M_walnut(), tb); box('tb_base', (1.2, .5, .4), (0, 0, .2), M_walnut(), tb)
    cup = None
    for q, x in enumerate((-.3, .3)):
        cyl(f'saucer{q}', .07, .01, (x, 0, .45), mat('PR_China', 0xf8f6f0, 0, .2, coat=.8), tb, 16)
        c_ = node(f'cup{q}', tb, (x, 0, .455))
        lathe(f'cup{q}_body', [(0, 0), (.035, 0), (.045, .06), (.043, .062), (.03, .005), (0, .005)], (0, 0, 0), mat('PR_China', 0xf8f6f0, 0, .2, coat=.8), c_, 16)
        cyl(f'cup{q}_tea', .04, .005, (0, 0, .05), mat('PR_Tea', 0x8a5a20, 0, .1, coat=.8), c_, 14)
        if q == 0: cup = c_
    lathe('teapot', [(0, 0), (.06, 0), (.09, .06), (.07, .12), (.03, .14), (.02, .16), (0, .16)], (0, .15, .445), mat('PR_China', 0xf8f6f0, 0, .2, coat=.8), tb, 18)
    # trophy cabinet on left wall facing +x
    tc = node('trophies', rt, (X0 + .3, 1.6, 0), (0, 0, PI / 2))
    hollow('tc_body', (1.8, .4, 2.0), (0, .05, 1.0), M_walnut(), tc)
    for z in (.7, 1.2, 1.7): box(f'tc_shelf{z}', (1.7, .35, .02), (0, .05, z), mat('PR_GlassShelf', 0xffffff, 0, .02, transm=1, alpha=.3), tc)
    box('tc_glass', (1.7, .01, 1.5), (0, -.16, 1.25), mat('PR_DGlass', 0xffffff, 0, .02, transm=1, alpha=.2), tc)
    for z in (.71, 1.21, 1.71):
        for q in range(4):
            x = -.6 + q * .4
            if (q + int(z * 10)) % 2:
                lathe(f'cup_{z}_{q}', [(0, 0), (.05, 0), (.05, .02), (.012, .04), (.012, .12), (.06, .16), (.07, .26), (0, .24)], (x, .05, z + .01), mat('PR_Trophy', 0xd8b040, 1, .2), tc, 16)
            else:
                box(f'plaque_{z}_{q}', (.2, .03, .26), (x, .1, z + .14), M_walnut(), tc, rot=(.15, 0, 0))
                box(f'plaque_p_{z}_{q}', (.15, .005, .18), (x, .083, z + .14), mat('PR_Gold', 0xc8a050, 1, .25), tc, rot=(.15, 0, 0))
    sign('pr_motto', ['성실  정직  창의'], 1.8, .5, (-1.2, Y0 + .085, 1.9), (250, 246, 236), (20, 20, 20), rt, rot=(0, 0, PI), res=(900, 250), emit=0)
    box('pr_motto_frame', (1.9, .03, .6), (-1.2, Y0 + .075, 1.9), mat('PR_Gold', 0xc8a050, 1, .25), rt)
    bs = node('bookshelf', rt, (X1 - .25, -1.2, 0), (0, 0, -PI / 2))
    hollow('bs_body', (2.0, .35, 2.2), (0, .05, 1.1), M_walnut(), bs)
    for z in (.78, 1.28, 1.78): box(f'bs_shelf{z}', (1.95, .33, .02), (0, .05, z), M_walnut(), bs)
    r = random.Random(3)
    for z in (.3, .8, 1.3, 1.8):
        x = -.9
        while x < .85:
            w = r.uniform(.03, .07); h = r.uniform(.25, .38)
            box(f'book{z}_{x:.2f}', (w, .25, h), (x, -.02, z + h / 2), mat(f'PR_Book{r.randrange(5)}', (0x6a1a1a, 0x1a3a6a, 0x2a5a2a, 0x8a7a5a, 0x3a3a3a)[r.randrange(5)], 0, .7), bs); x += w + .005
    plant('pr_plant_a', rt, (X0 + .4, Y1 - .4, 0)); plant('pr_plant_b', rt, (X1 - .4, -2.6, 0))
    lights = node('lights', rt)
    for x in (-1.5, 1.5):
        for y in (-1.5, 1.2): box(f'pan{x}{y}', (1.2, .3, .03), (x, y, H - .03), glow('PR_Panel', 0xfff6e8, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for b in blinds:
        clip(b, 'blinds', 'rotation_euler', [(0, (1.35, 0, 0)), (.3, (1.35, 0, 0)), (1.8, (.2, 0, 0)), (D_, (.2, 0, 0))])
        b.rotation_euler = (1.35, 0, 0)
    p = tuple(cup.location)
    clip(cup, 'tea', 'location', [(0, p), (.5, p), (1.6, (p[0], p[1] - .1, p[2] + .35)), (D_, (p[0], p[1] - .1, p[2] + .35))])
    cup.location = p
    return rt

def eye_chart(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(250, 250, 248))
    d.text((W / 2, 40), '시력표', font=ImageFont.truetype(FK, 40), fill=(20, 20, 20), anchor='mm')
    rows = ['4', '7 2', '5 9 3', '8 6 2 4', '3 7 5 9 6', '2 8 4 6 3 7']
    for i, rw in enumerate(rows):
        sz = int(110 - i * 16); d.text((W / 2, 130 + sum(110 - j * 16 for j in range(i)) * .95), rw, font=ImageFont.truetype(FK, sz), fill=(10, 10, 10), anchor='mm')

def nurse_office(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.75, 2.75, 2.7
    box('floor', (7, 5.5, .04), (0, 0, -.02), mat('NO_Floor', 0xd8dcd4, 0, .35, coat=.5), rt)
    box('ceiling', (7, 5.5, .04), (0, 0, H + .02), mat('NO_Ceil', 0xf4f4f2, 0, .8), rt)
    wm = mat('NO_Wall', 0xeaf2ee, 0, .8)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), [(1.4, 4.0, .9, 2.3)]), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(5.6, 6.6, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    plane_uv('outside', 12, 6, (X0 - 4, 0, 2.0), mat('NO_Out', 0xd8ecf8, 0, 1, emit=0xd8ecf8, emit_s=3), rt, rot=(0, 0, -PI / 2))
    box('win_glass', (.02, 2.6, 1.4), (X0, Y0 + 2.7, 1.6), mat('NO_Glass', 0xffffff, 0, .02, transm=1, alpha=.15), rt)
    curtains = []
    for k, x in enumerate((-2.2, -.4)):
        bd = node(f'bed{k}', rt, (x, 1.6, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'bd{k}_leg{sx}{sy}', (sx * .42, sy * .95, 0), (sx * .42, sy * .95, .5), .02, M_satin(), bd, 6)
        box(f'bd{k}_frame', (.9, 2.0, .06), (0, 0, .5), mat('NO_BedFrame', 0xf0f0ee, .3, .4), bd)
        rbox(f'bd{k}_mat', (.86, 1.95, .14), (0, 0, .6), mat('NO_Sheet', 0xf6f8f8, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6), bd, .04)
        rbox(f'bd{k}_pillow', (.5, .3, .1), (0, .78, .72), mat('NO_Pillow', 0xffffff, 0, .8), bd, .04)
        rbox(f'bd{k}_blanket', (.86, 1.0, .05), (0, -.4, .69), mat('NO_Blanket', 0x8ab8d8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), bd, .02)
        box(f'bd{k}_head', (.9, .04, .4), (0, 1.0, .75), mat('NO_BedFrame', 0xf0f0ee, .3, .4), bd)
        stick(f'rail{k}', (x - .6, .45, 2.4), (x + .6, .45, 2.4), .012, M_satin(), rt, 6)
        cn = node(f'curtain{k}', rt, (x, .45, 0))
        for q in range(8): box(f'ct{k}_{q}', (.18, .03, 1.95), (-.63 + q * .18, .012 * (q % 2), 1.42), mat('NO_Curtain', 0xd8e8f4, 0, .9, double=True), cn, rot=(0, 0, .3 * (1 if q % 2 else -1)))
        curtains.append(cn)
    # medicine cabinet on right wall facing -x
    mc = node('medcab', rt, (X1 - .25, 1.4, 0), (0, 0, -PI / 2))
    box('mc_base', (1.4, .4, .9), (0, .05, .45), mat('NO_Cab', 0xf4f4f2, 0, .5), mc)
    hollow('mc_upper', (1.4, .35, 1.0), (0, .07, 1.6), mat('NO_Cab', 0xf4f4f2, 0, .5), mc)
    for z in (1.35, 1.7): box(f'mc_shelf{z}', (1.3, .3, .02), (0, .07, z), mat('NO_Shelf', 0xe0e4e8, .3, .5), mc)
    r = random.Random(9)
    for z in (1.36, 1.71):
        for q in range(9):
            c = r.choice((0xf4f4f0, 0xd84030, 0x3a7ad8, 0xf0c040, 0x60b060))
            if q % 3 == 0: rbox(f'med_box{z}{q}', (.12, .08, .16), (-.55 + q * .13, .05, z + .09), mat(f'NO_Med{c:06x}', c, 0, .6), mc, .005)
            else: lathe(f'med_bottle{z}{q}', [(0, 0), (.03, 0), (.03, .1), (.015, .12), (.015, .14), (0, .14)], (-.55 + q * .13, .05, z + .01), mat(f'NO_MedB{c:06x}', c, 0, .3, coat=.5, transm=.2), mc, 10)
    door = node('mc_door', mc, (-.7, -.11, 1.6))
    box('mc_door_glass', (.69, .015, .95), (.345, 0, 0), mat('NO_DGlass', 0xffffff, 0, .02, transm=1, alpha=.25), door)
    box('mc_door_frame', (.69, .02, .03), (.345, 0, .47), M_satin(), door)
    box('mc_door_frame2', (.03, .02, .95), (.68, 0, 0), M_satin(), door)
    box('mc_door_r', (.69, .015, .95), (.35, -.11, 1.6), mat('NO_DGlass', 0xffffff, 0, .02, transm=1, alpha=.25), mc)
    sign('no_cross', ['+'], .2, .2, (0, -.13, 2.2), (255, 255, 255), (220, 30, 30), mc, res=(150, 150), emit=0)
    # desk
    dk = node('desk', rt, (1.6, -1.6, 0), (0, 0, PI))
    box('dk_top', (1.4, .7, .04), (0, 0, .74), mat('NO_Desk', 0xe8e0d0, 0, .5), dk)
    for sx in (-1, 1): box(f'dk_leg{sx}', (.04, .65, .72), (sx * .66, 0, .36), M_satin(), dk)
    box('dk_mon', (.5, .03, .32), (0, .2, 1.0), M_blackgloss(), dk)
    box('dk_scr', (.47, .005, .29), (0, .184, 1.0), glow('NO_Scr', 0x6ab0ff, 2), dk)
    box('dk_log', (.21, .3, .01), (-.4, -.05, .76), mat('NO_Log', 0x3a6a9a, 0, .6), dk)
    exec_chair('nurse_chair', rt, (1.6, -2.2, 0), PI, 0xffffff if False else 0x1a1410, 1.0)
    rbox('first_aid', (.35, .15, .25), (2.9, -2.55, 1.4), mat('NO_Kit', 0xd83a2a, 0, .4, coat=.4), rt, .03)
    sign('no_kit', ['+'], .12, .12, (2.9, -2.475, 1.4), (216, 58, 42), (255, 255, 255), rt, rot=(0, 0, PI), res=(120, 120), emit=0)
    hs = node('height_scale', rt, (X0 + .3, -1.6, 0), (0, 0, PI / 2))
    box('hs_base', (.45, .45, .06), (0, 0, .03), mat('NO_Cab', 0xf4f4f2, 0, .5), hs)
    box('hs_pole', (.06, .04, 2.0), (0, .2, 1.0), M_satin(), hs)
    box('hs_arm', (.25, .03, .02), (0, .08, 1.7), M_satin(), hs)
    plane_uv('eye_chart', .55, .9, (X0 + .085, -.4, 1.5), mat('NO_Eye', 0xffffff, 0, .7, tex=_tex('no_eye.jpg', (440, 720), eye_chart)), rt, rot=(0, 0, PI / 2))
    fr = node('fridge', rt, (X1 - .4, -.6, 0), (0, 0, -PI / 2))
    rbox('fr_body', (.55, .55, .85), (0, 0, .425), mat('NO_Cab', 0xf4f4f2, 0, .5), fr, .03)
    box('fr_handle', (.03, .03, .3), (-.22, -.29, .6), M_satin(), fr)
    sk = node('sink', rt, (-1.4, Y0 + .4, 0), (0, 0, PI))
    box('sk_body', (.9, .55, .85), (0, 0, .425), mat('NO_Cab', 0xf4f4f2, 0, .5), sk)
    box('sk_basin', (.6, .4, .02), (0, 0, .86), mat('NO_Steel', 0xc8ccd0, .9, .3), sk)
    stick('sk_tap', (0, .22, .86), (0, .1, 1.15), .012, M_chrome(), sk, 8)
    sign('no_name', ['KURO 고등학교 보건실'], 2.4, .3, (-.2, Y1 - .085, 2.35), (234, 242, 238), (30, 110, 80), rt, res=(1000, 125), emit=0)
    sign('no_poster', ['손 씻기', '30초 이상'], .6, .8, (.9, Y1 - .085, 1.5), (250, 250, 240), (30, 90, 180), rt, res=(300, 400), emit=0)
    lights = node('lights', rt)
    for x in (-2, 0, 2):
        for y in (-1.3, 1.3): box(f'pan{x}{y}', (1.1, .3, .03), (x, y, H - .03), glow('NO_Panel', 0xf8fcff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    cn = curtains[1]; p = tuple(cn.location)
    clip(cn, 'curtain', 'location', [(0, p), (.3, p), (2.0, (p[0] + 1.2, p[1], p[2])), (D_, (p[0] + 1.2, p[1], p[2]))])
    clip(cn, 'curtain', 'scale', [(0, (1, 1, 1)), (.3, (1, 1, 1)), (2.0, (.35, 1, 1)), (D_, (.35, 1, 1))])
    cn.location = p
    clip(door, 'cabinet', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.8, (0, 0, -1.7)), (D_, (0, 0, -1.7))])
    return rt

for f in (principal, nurse_office): f.keep_origin = True
ASSETS = {'ka_set_principal': principal, 'ka_set_nurse_office': nurse_office}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
