"""Walk-in sets: bride's waiting room and a luxury walk-in dress room.
ka_set_bridal_room: KURO WEDDING bride's room (about 7 x 5 m): a white tufted loveseat on a low dais in front of a wall
  of white and blush flowers, a crystal chandelier, a gold-framed mirror and vanity with a make-up chair, a bouquet, a
  veil on a stand, a guest photo area with a backdrop, a side table with water glasses and an easel welcome sign, and a
  door to the hall.  Clips: 'illuminate', 'sparkle' (fairy-light curtain twinkles), 'door' (door opens).
ka_set_dressroom: luxury walk-in dress room (about 6 x 5 m): back-lit wardrobe walls with hanging dresses, coats and
  shirts, a glass-top island with drawers showing watches and jewellery, shelves of handbags and shoes, a full-length
  mirror, a velvet ottoman, a vanity, a chandelier and a hidden safe behind a mirror panel.  Clips: 'illuminate',
  'safe' (mirror panel swings open to the safe).
All names fictional (KURO).  run: python3 a_set_bridal_closet.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow
from a_set_club_boutique import handbag, mannequin
from a_hero2 import sculpt, E, B, C

PI = math.pi
OFF = (.001, .001, .001)
def M_gold(): return mat('BC_Gold', 0xd4ac5a, .95, .22)

def chandelier(name, parent, loc, R=.5, n=14):
    g = node(name, parent, loc)
    torus(f'{name}_ring', R, .02, (0, 0, 0), M_gold(), g, 40, 8)
    torus(f'{name}_ring2', R * .6, .015, (0, 0, -.2), M_gold(), g, 32, 8)
    stick(f'{name}_rod', (0, 0, 0), (0, 0, .6), .012, M_gold(), g, 8)
    for q in range(n):
        a = q / n * 2 * PI
        for k, rr in enumerate((R, R * .6)):
            x, y = math.cos(a) * rr, math.sin(a) * rr
            stick(f'{name}_str{q}{k}', (x, y, -k * .2), (x, y, -k * .2 - .25), .002, mat('BC_Crystal', 0xffffff, 0, 0, transm=1, coat=1), g, 4)
            sphere(f'{name}_drop{q}{k}', .02, (x, y, -k * .2 - .27), glow('BC_CrystalGlow', 0xfff4e4, 4), g, 8, 6, scale=(1, 1, 1.6))
    return g

def bridal_room(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -2.5, 2.5, 3.2
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('BR_Floor', 0xffffff, 0, .1, tex='marble_white_col.jpg', coat=1), rt), 2.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('BR_Ceil', 0xfbf8f4, 0, .9), rt)
    wm = mat('BR_Wall', 0xf6efe8, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(1.6, 2.8, 0, 2.4)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    # wainscot panels
    for k in range(7): box(f'panel_b{k}', (.8, .02, .9), (-3 + k * 1.0, Y1 - .085, .6), mat('BR_Panel', 0xfaf6f0, 0, .5), rt)
    # flower wall behind the dais
    fw = node('flower_wall', rt, (0, Y1 - .12, 0))
    box('fw_back', (3.4, .06, 2.7), (0, .02, 1.45), mat('BR_Green', 0x5a7a4a, 0, .9), fw)
    r_ = random.Random(14); fm = MB()
    pal = [0xfaf6f2, 0xf4dcd8, 0xf0c4c8, 0xfaf0e0, 0xe8b8c0]
    for q in range(520):
        x = r_.uniform(-1.65, 1.65); z = r_.uniform(.12, 2.75); s = r_.uniform(.05, .09)
        fm.cyl(s, s * .7, (x, -.02 - r_.uniform(0, .04), z), r_.randrange(len(pal)), 8, r2=s * .5, axis='y') if 'axis' in MB.cyl.__code__.co_varnames else fm.box((s * 1.6, s, s * 1.6), (x, -.03, z), r_.randrange(len(pal)))
    fm.done('flowers', [mat(f'BR_Petal{c:06x}', c, 0, .7) for c in pal], fw)
    fl = node('fairy_lights', fw, (0, -.09, 0))
    fairy = []
    for k in range(2):
        g2 = node(f'fairy{k}', fl)
        for q in range(40): sphere(f'fl{k}_{q}', .008, (-1.6 + (q % 20) * .17 + k * .085, 0, .6 + (q // 20) * 1.6 + (q % 3) * .1), glow('BR_Fairy', 0xfff0c0, 25), g2, 6, 4)
        if k: g2.scale = OFF
        fairy.append(g2)
    dais = node('dais', rt, (0, Y1 - 1.0, 0))
    box('dais_step', (3.0, 1.6, .15), (0, 0, .075), mat('BR_Dais', 0xfaf6f0, 0, .3, coat=.5), dais)
    vm = mat('BR_Tufted', 0xfaf8f4, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    rbox('loveseat_seat', (1.7, .7, .3), (0, -.1, .4), vm, dais, .1)
    rbox('loveseat_back', (1.8, .2, .8), (0, .28, .85), vm, dais, .1, rot=(-.1, 0, 0))
    for s in (-1, 1): rbox(f'loveseat_arm{s}', (.2, .7, .5), (s * .95, -.1, .5), vm, dais, .08)
    for q in range(10): sphere(f'tuft{q}', .012, (-.7 + q * .155, .17, .85 + (q % 2) * .2), mat('BR_Button', 0xe8e4dc, 0, .3), dais, 6, 4)
    for s in (-1, 1): box(f'leg{s}', (.05, .05, .2), (s * .8, -.3, .25), M_gold(), dais)
    # bouquet on the seat
    bq = node('bouquet', dais, (.55, -.25, .58))
    for q in range(9): sphere(f'bq_rose{q}', .04, (math.cos(q) * .05, math.sin(q) * .05, .1 + (q % 3) * .02), mat('BR_Rose', 0xf8f2ee, 0, .6), bq, 10, 8)
    stick('bq_stems', (0, 0, -.1), (0, 0, .08), .025, mat('BR_Ribbon', 0xf0e4d8, 0, .5), bq, 12)
    chandelier('chandelier', rt, (0, .2, H - .7), .55, 16)
    # vanity at left wall
    vn = node('vanity', rt, (X0 + .35, -.6, 0), (0, 0, PI / 2))
    rbox('vn_table', (1.4, .5, .05), (0, 0, .76), mat('BR_VanityTop', 0xffffff, 0, .1, tex='marble_white_col.jpg', coat=1), vn, .01)
    for s in (-1, 1): box(f'vn_leg{s}', (.04, .4, .74), (s * .65, 0, .37), M_gold(), vn)
    mr = node('vn_mirror', vn, (0, .22, 1.55))
    box('vn_mirror_glass', (1.0, .02, 1.2), (0, 0, 0), mat('BR_Mirror', 0xffffff, 1, .02), mr)
    for nm_, sz, lc in (('t', (1.08, .04, .04), (0, -.01, .62)), ('b', (1.08, .04, .04), (0, -.01, -.62)), ('l', (.04, .04, 1.28), (-.52, -.01, 0)), ('r', (.04, .04, 1.28), (.52, -.01, 0))):
        box(f'vn_frame_{nm_}', sz, lc, M_gold(), mr)
    for q in range(10): sphere(f'vn_bulb{q}', .025, ((-.5, .5)[q % 2], -.03, -.5 + (q // 2) * .25), glow('BR_Bulb', 0xfff0d8, 10), mr, 10, 8)
    for q in range(5): cyl(f'cosm{q}', .02, .08 + (q % 3) * .03, (-.4 + q * .15, -.1, .79), mat(f'BR_Cosm{q}', (0x1a1a1a, 0xd8a8b0, 0xf4f0e8, 0xc8a050, 0x8a1a2a)[q], .3 if q == 3 else 0, .3), vn, 12)
    ch = node('vn_chair', vn, (0, -.55, 0))
    rbox('vnc_seat', (.45, .45, .1), (0, 0, .46), vm, ch, .04); rbox('vnc_back', (.42, .06, .4), (0, -.2, .75), vm, ch, .04)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'vnc_leg{sx}{sy}', (sx * .18, sy * .18, .42), (sx * .2, sy * .2, 0), .012, M_gold(), ch, 8)
    # veil stand
    vs = node('veil_stand', rt, (X0 + .6, 1.6, 0))
    cyl('vs_base', .2, .03, (0, 0, 0), M_gold(), vs, 20); stick('vs_rod', (0, 0, 0), (0, 0, 1.7), .012, M_gold(), vs, 8)
    sphere('vs_head', .1, (0, 0, 1.75), mat('BR_Mannequin', 0xf4f0ea, 0, .3, coat=.5), vs, 14, 10, scale=(.85, .9, 1.1))
    lathe('veil', [(0, 1.86), (.12, 1.84), (.22, 1.4), (.34, .7), (.36, .68), (0, .9)], (0, 0, 0), mat('BR_Veil', 0xffffff, 0, .9, transm=.5, alpha=.35, double=True), vs, 32, close_bot=False)
    # photo backdrop at front wall
    pb = node('photo_area', rt, (-1.2, Y0 + .12, 0), (0, 0, PI))
    plane_uv('pb_backdrop', 2.4, 2.4, (0, 0, 1.3), mat('BR_Backdrop', 0xffffff, 0, .7, tex=_tex('br_backdrop.jpg', (800, 800), lambda im, d: ([d.line([(0, y), (800, y)], fill=(250, 240 - y // 30, 236 - y // 40)) for y in range(800)], [d.ellipse([x, y, x + 60, y + 60], fill=(244, 216, 214)) for x, y in ((80, 120), (620, 160), (360, 620), (180, 520), (560, 520))]))), pb)
    # welcome easel + side table
    es = node('easel', rt, (2.9, .3, 0), (0, 0, -PI / 2))
    for s in (-1, 1): stick(f'easel_leg{s}', (s * .3, 0, 0), (s * .1, -.05, 1.5), .015, M_gold(), es, 8)
    stick('easel_back', (0, .25, 0), (0, -.02, 1.4), .015, M_gold(), es, 8)
    sign('welcome', ['Welcome', '지훈 ♥ 서연', '2027.01.16'], .6, .8, (0, -.1, 1.05), (250, 246, 240), (140, 100, 70), es, rot=(-.08, 0, 0), res=(600, 800), emit=0)
    stb = node('side_table', rt, (X1 - .5, Y1 - .6, 0))
    cyl('stb_top', .3, .03, (0, 0, .7), mat('BR_GlassTop', 0xeef4f4, 0, .02, transm=.9, alpha=.3, coat=1), stb, 24); cyl('stb_post', .03, .68, (0, 0, 0), M_gold(), stb, 10)
    for q in range(3): lathe(f'water_glass{q}', [(0, 0), (.03, 0), (.035, .12), (.032, .12), (.027, .005), (0, .005)], (-.1 + q * .1, 0, .73), mat('BR_Glass', 0xeef4f4, 0, .02, transm=.95, alpha=.3), stb, 14)
    door = node('door', rt, (X1 - .08, 1.6, 0))
    box('door_leaf', (.06, 1.2, 2.4), (0, .6, 1.2), mat('BR_Door', 0xfaf6f0, 0, .4), door)
    stick('door_handle', (-.06, 1.1, 1.05), (-.06, 1.1, 1.35), .012, M_gold(), door, 8)
    for q in range(2): plant(f'plant{q}', rt, ((-2.0, 2.0)[q], Y1 - .5, 0), 1.4)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(2): cyl(f'dl{i}{j}', .07, .01, (-2.4 + i * 2.4, -1.2 + j * 2.0, H - .01), glow('BR_DL', 0xfff2e0, 14), lights, 16)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, g2 in enumerate(fairy):
        keys = []
        for q in range(9):
            t = q * .5; act = (q % 2) == k
            keys += [(t, (1, 1, 1) if act else OFF), (t + .49, (1, 1, 1) if act else OFF)]
        clip(g2, 'sparkle', 'scale', keys)
    clip(door, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.6, (0, 0, 1.6)), (4.0, (0, 0, 1.6))])
    return rt

def hanging_clothes(mb, x0, x1, y, z_rail, rnd, ncol, depth=1):
    x = x0
    while x < x1 - .05:
        kind = rnd.choice(('shirt', 'dress', 'coat', 'shirt'))
        w = .05 if kind == 'shirt' else .07
        h = {'shirt': .75, 'dress': 1.15, 'coat': 1.05}[kind]
        ci = rnd.randrange(ncol)
        mb.box((w, .5 if kind != 'dress' else .38, h), (x + w / 2, y, z_rail - .06 - h / 2), ci)
        x += w + .015
    return mb

def dressroom(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.9
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('DR_Floor', 0xffffff, 0, .4, tex='wood_oak_col.jpg', coat=.4), rt), 1.2)
    box('rug', (2.4, 1.6, .01), (0, -.2, .005), mat('DR_Rug', 0xe8dccc, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('DR_Ceil', 0xf8f6f2, 0, .9), rt)
    wm = mat('DR_Wall', 0xeee6da, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(2.5, 3.5, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    cab = mat('DR_Cabinet', 0xf4efe6, 0, .35, coat=.3)
    glass = mat('DR_CabGlass', 0xe8f0f2, 0, .02, transm=.92, alpha=.15)
    rnd = random.Random(21)
    ccols = [0x1a1a1a, 0xf4f0e8, 0x2a3a5a, 0x8a1a2a, 0xc8a070, 0x5a5a62, 0xe8c8c8, 0x2a5a4a]
    cmats = [mat(f'DR_Cloth{c:06x}', c, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8) for c in ccols]
    # back + left wardrobe walls
    for wk, (ox, oy, rz, L) in enumerate(((0, Y1 - .32, 0, 5.6), (X0 + .32, .2, PI / 2, 4.2))):
        wd = node(f'wardrobe{wk}', rt, (ox, oy, 0), (0, 0, rz))
        box(f'wd{wk}_back', (L, .04, 2.6), (0, .3, 1.35), cab, wd)
        box(f'wd{wk}_top', (L, .62, .05), (0, 0, 2.62), cab, wd)
        box(f'wd{wk}_glow', (L - .1, .02, 2.4), (0, .27, 1.35), glow('DR_BackGlow', 0xfff0d8, 1.4), wd)
        ns = int(L / 1.0)
        for q in range(ns + 1): box(f'wd{wk}_div{q}', (.03, .62, 2.6), (-L / 2 + q * L / ns, 0, 1.35), cab, wd)
        mb = MB()
        for q in range(ns):
            x0 = -L / 2 + q * L / ns + .05
            if (q + wk) % 3 == 2:
                for z in (.4, .8, 1.2, 1.6, 2.0):
                    box(f'wd{wk}_sh{q}{z}', (L / ns - .06, .5, .02), (x0 + L / ns / 2 - .05, 0, z), cab, wd)
                    for j in range(2): handbag(f'wd{wk}_bag{q}{z}{j}', wd, (x0 + .2 + j * .45, 0, z + .01), ccols[(q + j + int(z * 5)) % 8], .9) if z > 1.0 else None
                    if z <= 1.0:
                        for j in range(4): rbox(f'wd{wk}_shoe{q}{z}{j}', (.08, .24, .07), (x0 + .1 + j * .2, 0, z + .045), mat(f'DR_Shoe{j}', ccols[(j * 3) % 8], 0, .25, coat=.8), wd, .02)
            else:
                stick(f'wd{wk}_rail{q}', (x0, 0, 2.35), (x0 + L / ns - .1, 0, 2.35), .012, M_gold(), wd, 8)
                hanging_clothes(mb, x0, x0 + L / ns - .1, 0, 2.35, rnd, len(ccols))
        mb.done(f'wd{wk}_clothes', cmats, wd, uv=.3)
        for q in range(ns): box(f'wd{wk}_door{q}', (L / ns - .04, .02, 2.55), (-L / 2 + (q + .5) * L / ns, -.32, 1.35), glass, wd)
    # island
    il = node('island', rt, (.2, -.3, 0))
    rbox('il_body', (1.8, .9, .9), (0, 0, .45), cab, il, .01)
    box('il_glass', (1.8, .9, .03), (0, 0, .915), mat('DR_IslandGlass', 0xe8f0f2, 0, .02, transm=.9, alpha=.2, coat=1), il)
    box('il_velvet', (1.7, .8, .01), (0, 0, .86), mat('DR_Velvet', 0x2a1a3a, 0, .8), il)
    for q in range(8):
        x = -.7 + q * .2
        torus(f'il_watch{q}', .028, .007, (x, -.15, .88), M_gold() if q % 2 else M_chrome(), il, 20, 8, rot=(PI / 2, 0, 0))
        torus(f'il_necklace{q}', .06, .003, (x, .18, .87), M_gold(), il, 24, 6)
    for q in range(3):
        for s in (-1, 1): box(f'il_handle{q}{s}', (.2, .015, .015), (s * .45, -.455, .2 + q * .25), M_gold(), il)
    om = node('ottoman', rt, (1.9, -.8, 0))
    cyl('om_body', .4, .42, (0, 0, .02), mat('DR_OttVelvet', 0x8a5a6a, 0, .7, ntex='fabric_gray_nrm.jpg', nstr=.8), om, 32)
    for q in range(4): stick(f'om_leg{q}', (math.cos(q * PI / 2 + .78) * .3, math.sin(q * PI / 2 + .78) * .3, .02), (math.cos(q * PI / 2 + .78) * .32, math.sin(q * PI / 2 + .78) * .32, 0), .015, M_gold(), om, 6)
    # full-length mirror + hidden safe on the right wall
    mr = node('mirror_panel', rt, (X1 - .4, -.4, 0), (0, 0, -PI / 2))
    hinge = node('mirror_hinge', mr, (-.45, 0, 0))
    box('mirror', (.9, .03, 2.0), (.45, 0, 1.1), mat('DR_Mirror', 0xffffff, 1, .02), hinge)
    for nm_, sz, lc in (('t', (.94, .04, .03), (.45, -.01, 2.11)), ('b', (.94, .04, .03), (.45, -.01, .09)), ('l', (.03, .04, 2.04), (-.0, -.01, 1.1)), ('r', (.03, .04, 2.04), (.9, -.01, 1.1))):
        box(f'mirror_frame_{nm_}', sz, lc, M_gold(), hinge)
    sf = node('safe', mr, (.45, .15, 0))
    rbox('safe_body', (.55, .25, .6), (0, .0, 1.1), mat('DR_Safe', 0x2a2c30, .7, .35), sf, .02)
    cyl('safe_dial', .06, .03, (0, -.14, 1.15), M_chrome(), sf, 20, rot=(PI / 2, 0, 0))
    rbox('safe_keypad', (.12, .02, .16), (.16, -.13, 1.15), M_blackmatte(), sf, .005)
    for q in range(3): rbox(f'cash{q}', (.16, .07, .03), (-.12, -.0, .86 + q * .035), mat('DR_Cash', 0xd8c890, 0, .7), sf, .003)
    vt = node('vanity', rt, (X1 - .35, 1.4, 0), (0, 0, -PI / 2))
    rbox('vt_top', (1.2, .45, .04), (0, 0, .76), mat('DR_VanityTop', 0xffffff, 0, .1, tex='marble_white_col.jpg', coat=1), vt, .01)
    box('vt_body', (1.15, .42, .2), (0, 0, .64), cab, vt)
    for q in range(4): cyl(f'perfume{q}', .025, .1 + q * .015, (-.4 + q * .15, .05, .78), mat(f'DR_Perfume{q}', (0xf0c8a0, 0xd8e8f0, 0xf0a8c0, 0xc8a050)[q], 0, .05, transm=.6, alpha=.7, coat=1), vt, 14)
    chandelier('chandelier', rt, (0, -.2, H - .65), .45, 12)
    lights = node('lights', rt)
    for i in range(2):
        for j in range(2): cyl(f'dl{i}{j}', .07, .01, (-1.5 + i * 3, -1.3 + j * 2.2, H - .01), glow('DR_DL', 0xfff2e0, 12), lights, 16)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(hinge, 'safe', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (2.0, (0, 0, -1.9)), (4.0, (0, 0, -1.9))])
    return rt

for f in (bridal_room, dressroom): f.keep_origin = True
ASSETS = {'ka_set_bridal_room': bridal_room, 'ka_set_dressroom': dressroom}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
