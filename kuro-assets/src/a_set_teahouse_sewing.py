"""Walk-in sets: a traditional tea house (전통찻집) and a garment sewing workshop (봉제공장).
ka_set_teahouse: KURO 찻집 (about 7 x 6 m): a hanok-style room with timber posts and beams, hanji lattice windows and
  sliding doors, a raised maru floor with low tables and floor cushions, tea sets (pot, cups, saucer of yakgwa), a
  wooden tea counter with jars and a kettle on a brazier, a stone garden view through an open door with a small pond
  and a pine, hanging paper lanterns and a calligraphy scroll.  Clips: 'illuminate', 'doors' (sliding doors open),
  'steam' (kettle steam).
ka_set_sewing_factory: KURO 봉제 workshop (about 10 x 7 m): two rows of industrial sewing machines on tables with lamps,
  thread cones and fabric pieces, a cutting table with rolls of cloth, a rack of finished garments, a steam press, bolts of
  fabric on shelves, a pattern board, fluorescent tubes on chains, fans, and a wall clock.
  Clips: 'illuminate', 'sew' (needle bars move, fabric slides), 'fan'.
All names fictional (KURO).  run: python3 a_set_teahouse_sewing.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair
from a_set_beach_summit import pine

PI = math.pi
OFF = (.001, .001, .001)

def lattice_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(240, 232, 212))
    for x in range(0, W + 1, W // 8): d.rectangle([x - 4, 0, x + 4, H_], fill=(110, 72, 44))
    for y in range(0, H_ + 1, H_ // 12): d.rectangle([0, y - 4, W, y + 4], fill=(110, 72, 44))

def scroll_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(236, 226, 200))
    f = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 120)
    for i, ch in enumerate('茶香滿室'): d.text((W / 2, 120 + i * 150), ch, font=f, fill=(30, 26, 22), anchor='mm')
    d.rectangle([W / 2 - 30, H_ - 120, W / 2 + 30, H_ - 60], fill=(190, 40, 30))

def teahouse(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -3, 3, 2.8
    wood = mat('TH_Wood', 0xffffff, 0, .55, tex='wood_pine_col.jpg')
    dark = mat('TH_Beam', 0x5a3a24, 0, .6)
    box('floor', (7, 6, .04), (0, 0, -.02), mat('TH_Stone', 0x8a8478, 0, .8, ntex='sand_nrm.jpg', nstr=.8), rt)
    box('maru', (5.6, 4.4, .35), (-.4, .6, .175), mat('TH_Maru', 0xffffff, 0, .4, tex='wood_oak_col.jpg', coat=.4), rt)
    for k in range(12): box(f'maru_line{k}', (.01, 4.4, .002), (-3.1 + k * .5, .6, .351), dark, rt)
    box('ceiling', (7, 6, .04), (0, 0, H + .02), mat('TH_Ceil', 0xe8dcc0, 0, .8), rt)
    for k in range(8): box(f'rafter{k}', (.12, 6, .14), (-3.2 + k * .9, 0, H - .07), dark, rt)
    wm = mat('TH_Hanji', 0xf0e6d0, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(1.6, 4.4, 0, 2.3)], z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.12)
    for (x, y) in ((X0 + .1, Y0 + .1), (X0 + .1, Y1 - .1), (X1 - .1, Y0 + .1), (X1 - .1, Y1 - .1), (0, Y1 - .1), (0, Y0 + .1), (X1 - .1, -1.4), (X1 - .1, 1.4)):
        box(f'post{x}{y}', (.18, .18, H), (x, y, H / 2), dark, rt)
    lt = mat('TH_Lattice', 0xffffff, 0, .8, tex=_tex('th_lattice.jpg', (512, 768), lattice_tex), transm=.3)
    for k, x in enumerate((-2.2, -.6, 1.6)):
        plane_uv(f'win{k}', 1.2, 1.1, (x, Y1 - .065, 1.55), mat('TH_LatticeGlow', 0xffffff, 0, .8, tex='th_lattice.jpg', emit_tex=True, emit_s=1.4), rt)
    doors = []
    for k in range(2):
        dg = node(f'door{k}', rt, (X1 - .05, -.7 + k * 1.4, 0))
        plane_uv(f'door{k}_panel', 1.4, 2.2, (0, 0, 1.2), lt, dg, rot=(0, 0, -PI / 2))
        box(f'door{k}_frame', (.06, 1.42, .08), (0, 0, 2.3), dark, dg)
        doors.append(dg)
    # garden outside
    box('garden', (8, 8, .04), (X1 + 4, 0, -.04), mat('TH_Gravel', 0xc8c4b8, 0, .9, ntex='sand_nrm.jpg', nstr=1.5), rt)
    cyl('pond', 1.2, .04, (X1 + 2.5, .5, .012), mat('TH_Pond', 0x2a4a4a, 0, .05, coat=1), rt, 24)
    for q in range(8): sphere(f'pond_stone{q}', .2, (X1 + 2.5 + 1.25 * math.cos(q * PI / 4), .5 + 1.25 * math.sin(q * PI / 4), .05), mat('TH_PStone', 0x6a6660, 0, .8), rt, 8, 6, scale=(1.3, 1, .6))
    pine('garden_pine', rt, (X1 + 3.5, -1.5, 0), 4.0, .15)
    box('garden_wall', (.3, 8, 1.6), (X1 + 6, 0, .8), mat('TH_Wall2', 0xd8ccb0, 0, .9), rt)
    box('garden_wall_tile', (.6, 8, .12), (X1 + 6, 0, 1.66), mat('TH_Giwa', 0x3a3a40, 0, .6), rt)
    # low tables + cushions + tea sets
    for k, (x, y) in enumerate(((-2.0, -.3), (.3, -.3), (-2.0, 1.9), (.3, 1.9))):
        tb = node(f'table{k}', rt, (x, y, .35))
        rbox(f'tb{k}_top', (1.0, .7, .05), (0, 0, .33), wood, tb, .02)
        for sx in (-1, 1):
            for sy in (-1, 1): box(f'tb{k}_leg{sx}{sy}', (.06, .06, .3), (sx * .42, sy * .27, .15), wood, tb)
        for s in (-1, 1): rbox(f'tb{k}_cushion{s}', (.55, .55, .08), (0, s * .65, .04), mat(f'TH_Cushion{(k + s) % 3}', (0x8a2a2a, 0x2a4a6a, 0x5a6a3a)[(k + s) % 3], 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1), tb, .03)
        lathe(f'tb{k}_pot', [(0, 0), (.06, 0), (.075, .05), (.07, .09), (.03, .1), (.035, .12), (0, .12)], (-.15, 0, .355), mat('TH_Celadon', 0x8ab8a0, 0, .2, coat=.6), tb, 18)
        stick(f'tb{k}_spout', (-.08, 0, .41), (.0, 0, .45), .01, mat('TH_Celadon', 0x8ab8a0, 0, .2, coat=.6), tb, 6)
        for s in (-1, 1): lathe(f'tb{k}_cup{s}', [(0, 0), (.025, 0), (.035, .045), (.032, .045), (.022, .004), (0, .004)], (.15, s * .15, .355), mat('TH_Celadon', 0x8ab8a0, 0, .2, coat=.6), tb, 14)
        lathe(f'tb{k}_dish', [(0, 0), (.08, 0), (.1, .015), (0, .012)], (.2, 0, .355), mat('TH_Dish', 0xf4f0e8, 0, .3), tb, 16)
        for q in range(3): rbox(f'tb{k}_yakgwa{q}', (.04, .04, .02), (.18 + q * .03, (q - 1) * .03, .375), mat('TH_Yakgwa', 0x9a5a1a, 0, .4, coat=.5), tb, .01)
    # tea counter at back-left
    ct = node('counter', rt, (-2.4, 2.4, .35))
    box('ct_body', (2.0, .5, .5), (0, 0, .25), wood, ct)
    for q in range(5): lathe(f'jar{q}', [(0, 0), (.07, 0), (.09, .12), (.05, .2), (.055, .22), (0, .22)], (-.8 + q * .4, 0, .5), mat(f'TH_Jar{q % 2}', (0x4a2a1a, 0xc8b898)[q % 2], 0, .3, coat=.4), ct, 16)
    br = node('brazier', rt, (1.6, 2.4, .35))
    lathe('br_body', [(0, 0), (.2, 0), (.25, .25), (.22, .25), (0, .2)], (0, 0, 0), mat('TH_Iron', 0x2a2620, .5, .6), br, 20)
    for q in range(5): sphere(f'br_coal{q}', .05, (.08 * math.cos(q * 1.26), .08 * math.sin(q * 1.26), .22), glow('TH_Coal', 0xff4a10, 6), br, 6, 4)
    lathe('kettle', [(0, 0), (.12, 0), (.14, .1), (.08, .18), (.03, .2), (0, .2)], (0, 0, .26), mat('TH_Kettle', 0x2a2620, .6, .5), br, 18)
    steam = node('steam', br)
    for q in range(5): sphere(f'steam{q}', .06 + q * .02, (.02 * q, 0, .55 + q * .12), mat('TH_Steam', 0xffffff, 0, 1, alpha=.12), steam, 8, 6)
    plane_uv('scroll', .5, 1.4, (X0 + .08, .6, 1.6), mat('TH_Scroll', 0xffffff, 0, .8, tex=_tex('th_scroll.jpg', (300, 800), scroll_tex)), rt, rot=(0, 0, PI / 2))
    sign('th_name', ['KURO 찻집'], 1.4, .3, (0, Y0 + .07, 2.4), (90, 58, 36), (240, 220, 170), rt, rot=(0, 0, PI), res=(800, 170), emit=0)
    lights = node('lights', rt)
    for k, (x, y) in enumerate(((-2.0, -.3), (.3, -.3), (-2.0, 1.9), (.3, 1.9))):
        stick(f'lan_cord{k}', (x, y, H), (x, y, 2.0), .004, M_blackmatte(), rt, 4)
        lathe(f'lantern{k}', [(0, 0), (.12, .05), (.16, .2), (.12, .35), (0, .4)], (x, y, 1.6), mat('TH_PaperLan', 0xf4e8d0, 0, .7, transm=.6, double=True), rt, 16)
        sphere(f'lan_bulb{k}', .06, (x, y, 1.8), glow('TH_LanGlow', 0xffc890, 30), lights, 8, 6)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, dg in enumerate(doors):
        p0 = tuple(dg.location); s = -1 if k == 0 else 1
        clip(dg, 'doors', 'location', [(0, p0), (.3, p0), (1.6, (p0[0] - .02, p0[1] + s * 1.3, 0)), (D_, (p0[0] - .02, p0[1] + s * 1.3, 0))])
    clip(steam, 'steam', 'location', [(0, (0, 0, 0)), (2, (0, 0, .25)), (2.01, (0, 0, 0)), (D_, (0, 0, .25))], linear=True)
    return rt

def sewing_machine(name, parent, loc, rz, fabrics, needles):
    g = node(name, parent, loc, (0, 0, rz))
    box(f'{name}_top', (1.2, .6, .04), (0, 0, .76), mat('SF_TableTop', 0xe8e0d0, 0, .5), g)
    for sx in (-1, 1): box(f'{name}_leg{sx}', (.04, .55, .74), (sx * .56, 0, .37), M_satin(), g)
    box(f'{name}_motor', (.25, .2, .2), (.3, .1, .55), M_blackmatte(), g)
    bm = mat('SF_Machine', 0xe8ecec, .3, .35, coat=.4)
    rbox(f'{name}_bed', (.5, .18, .05), (0, 0, .805), bm, g, .01)
    rbox(f'{name}_col', (.08, .14, .26), (.2, 0, .95), bm, g, .02)
    rbox(f'{name}_arm', (.46, .12, .1), (0, 0, 1.1), bm, g, .03)
    rbox(f'{name}_head', (.08, .12, .16), (-.21, 0, 1.0), bm, g, .02)
    cyl(f'{name}_wheel', .06, .03, (.26, 0, 1.08), M_chrome(), g, 16, rot=(0, PI / 2, 0))
    nd = node(f'{name}_needle', g, (-.21, -.02, .92))
    stick(f'{name}_nbar', (0, 0, 0), (0, 0, -.08), .004, M_chrome(), nd, 4)
    needles.append(nd)
    for q in range(3): lathe(f'{name}_cone{q}', [(0, 0), (.035, 0), (.012, .12), (0, .12)], (.15 + q * .08, .2, .78), mat(f'SF_Thread{q}', (0xd82a2a, 0x2a4ad8, 0xf4f4f0)[q], 0, .7), g, 10)
    stick(f'{name}_lampneck', (.35, -.15, .78), (.1, -.15, 1.15), .01, M_satin(), g, 6)
    lathe(f'{name}_lamp', [(0, .05), (.03, .05), (.06, 0), (0, 0)], (.1, -.15, 1.13), M_blackmatte(), g, 12)
    fb = node(f'{name}_fabric', g)
    box(f'{name}_cloth', (.5, .4, .004), (-.25, -.05, .81), mat(f'SF_Cloth{hash(name) % 4}', (0x3a5a8a, 0xd8c8b0, 0x8a2a3a, 0x2a2a2e)[hash(name) % 4], 0, .9), fb, rot=(0, 0, .1))
    fabrics.append(fb)
    return g

def sewing_factory(rt):
    X0, X1, Y0, Y1, H = -5, 5, -3.5, 3.5, 3.0
    box('floor', (10, 7, .04), (0, 0, -.02), mat('SF_Floor', 0x5a6a62, 0, .4, coat=.4, ntex='concrete_nrm.jpg' if os.path.exists(os.path.join(TEX, 'concrete_nrm.jpg')) else None, nstr=.4), rt)
    box('ceiling', (10, 7, .04), (0, 0, H + .02), mat('SF_Ceil', 0xd8d8d4, 0, .8), rt)
    wm = mat('SF_Wall', 0xd8d4c4, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(1.5, 3.5, 1.2, 2.4), (6.5, 8.5, 1.2, 2.4)], z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(8.6, 9.6, 0, 2.2)], z1=H, m=wm, t=.12)
    for x in (-2.5, 2.5): box(f'win{x}', (2.0, .02, 1.2), (x, Y1, 1.8), mat('SF_Win', 0xd8e8f4, 0, .1, emit=0xd8e8f4, emit_s=1.0), rt)
    fabrics, needles = [], []
    for r in range(2):
        for k in range(5):
            sewing_machine(f'sm{r}{k}', rt, (-3.6 + k * 1.4, -.2 + r * 1.6, 0), 0 if r == 0 else PI, fabrics, needles)
            c = node(f'stool{r}{k}', rt, (-3.6 + k * 1.4, -.75 + r * 2.7, 0))
            cyl(f'stool{r}{k}_seat', .17, .05, (0, 0, .48), mat('SF_Stool', 0x2a4a6a, 0, .5), c, 16)
            for q in range(4): stick(f'stool{r}{k}_leg{q}', (0, 0, .46), (.15 * math.cos(q * PI / 2 + .7), .15 * math.sin(q * PI / 2 + .7), 0), .012, M_satin(), c, 6)
    # cutting table + fabric rolls
    cut = node('cutting', rt, (2.8, -2.4, 0))
    box('cut_top', (3.0, 1.2, .05), (0, 0, .9), mat('SF_CutTop', 0xd8dcd0, 0, .5), cut)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'cut_leg{sx}{sy}', (.06, .06, .88), (sx * 1.4, sy * .55, .44), M_satin(), cut)
    for q in range(4): cyl(f'roll{q}', .1, 1.0, (-1.0 + q * .6, .2, 1.03), mat(f'SF_Roll{q}', (0x3a5a8a, 0xd8c8b0, 0x8a2a3a, 0x5a6a3a)[q], 0, .9), cut, 16, rot=(PI / 2, 0, 0))
    box('pattern_paper', (1.2, .8, .003), (.6, -.1, .93), mat('SF_Pattern', 0xf4f0e4, 0, .8), cut)
    stick('scissors_a', (.2, -.35, .935), (.45, -.25, .935), .006, M_chrome(), cut, 6)
    # garment rack + press + shelves
    gr = node('garment_rack', rt, (X1 - .5, 1.2, 0), (0, 0, PI / 2))
    for sx in (-1, 1): stick(f'gr_post{sx}', (sx * .9, 0, 0), (sx * .9, 0, 1.7), .02, M_chrome(), gr, 6)
    stick('gr_bar', (-.9, 0, 1.7), (.9, 0, 1.7), .02, M_chrome(), gr, 6)
    for q in range(10): rbox(f'gr_coat{q}', (.06, .45, .9), (-.8 + q * .18, 0, 1.2), mat(f'SF_Garment{q % 3}', (0x3a5a8a, 0x2a2a2e, 0xd8c8b0)[q % 3], 0, .9), gr, .03)
    pr = node('press', rt, (X1 - .6, -1.2, 0))
    box('pr_board', (1.2, .4, .05), (0, 0, .9), mat('SF_Board', 0xd8d8d0, 0, .6), pr)
    box('pr_legs', (.1, .3, .88), (0, 0, .44), M_satin(), pr)
    rbox('pr_iron', (.22, .12, .1), (.2, 0, .98), mat('SF_Iron', 0xe8e8e4, .3, .4), pr, .03)
    rbox('pr_boiler', (.4, .4, .5), (.7, .3, .25), mat('SF_Boiler', 0xe8e8e4, .3, .4), pr, .04)
    sh = node('shelf', rt, (X0 + .3, 0, 0), (0, 0, -PI / 2))
    for z in (.4, 1.0, 1.6, 2.2):
        box(f'sh_board{z}', (3.0, .5, .03), (0, 0, z), M_satin(), sh)
        for q in range(7): cyl(f'sh_bolt{z}{q}', .1, .45, (-1.3 + q * .43, 0, z + .12), mat(f'SF_Bolt{(q + int(z * 3)) % 5}', (0x3a5a8a, 0xd8c8b0, 0x8a2a3a, 0x5a6a3a, 0xf0c0a0)[(q + int(z * 3)) % 5], 0, .9), sh, 14, rot=(PI / 2, 0, 0))
    sign('sf_board', ['오늘 납품 300장', '마감 18:00'], 1.2, .6, (0, Y1 - .07, 2.3), (250, 250, 244), (30, 30, 30), rt, res=(600, 300), emit=0)
    sign('sf_clock', ['16:20'], .5, .2, (X0 + .07, -2.5, 2.4), (20, 20, 24), (255, 60, 60), rt, rot=(0, 0, PI / 2), res=(500, 200))
    # fluorescent tubes on chains + fans
    lights = node('lights', rt)
    for x in (-3.6, -.8, 2.0):
        for y in (-.2, 1.4):
            for s in (-.35, .35): stick(f'chain{x}{y}{s}', (x + s, y, H), (x + s, y, 2.4), .004, M_satin(), rt, 4)
            box(f'tube_fix{x}{y}', (1.3, .15, .05), (x, y, 2.4), mat('SF_Fixture', 0xe8e8e4, .2, .4), rt)
            box(f'tube{x}{y}', (1.25, .08, .02), (x, y, 2.37), glow('SF_Tube', 0xf4fbff, 18), lights)
    lights.scale = OFF
    fans = []
    for k, x in enumerate((-1.5, 2.5)):
        f = node(f'fan{k}', rt, (x, .6, H - .3))
        stick(f'fan{k}_rod', (0, 0, 0), (0, 0, .3), .015, M_satin(), f, 6)
        bl = node(f'fan{k}_blades', f)
        for q in range(3): box(f'fan{k}_blade{q}', (.55, .1, .01), (.3 * math.cos(q * 2.1), .3 * math.sin(q * 2.1), 0), mat('SF_Blade', 0xe8e8e4, 0, .5), bl, rot=(0, .1, q * 2.1))
        fans.append(bl)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for nd in needles:
        p = tuple(nd.location); clip(nd, 'sew', 'location', [(t, (p[0], p[1], p[2] + (.02 if int(t * 12) % 2 else 0))) for t in [i / 12 for i in range(49)]])
    for fb in fabrics: clip(fb, 'sew', 'location', [(0, (0, 0, 0)), (D_, (0, -.3, 0))], linear=True)
    for bl in fans: clip(bl, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 6 * PI))], linear=True)
    return rt

for f in (teahouse, sewing_factory): f.keep_origin = True
ASSETS = {'ka_set_teahouse': teahouse, 'ka_set_sewing_factory': sewing_factory}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
