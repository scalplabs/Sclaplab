"""Walk-in sets for family-meeting and legal scenes.
ka_set_hanjeongsik: private room of a Korean fine restaurant (상견례 room, about 6 x 4.5 m): a long low lacquered table
  laid for eight with silk floor cushions, rows of banchan dishes, rice and soup bowls, brass spoons and chopsticks, a
  grilled fish, a jeongol hot pot on a burner, sliding hanji doors with lattice, a garden view through a window, a folding
  screen painting, hanji floor lamps and a wood ceiling.  Clips: 'illuminate', 'doors' (sliding doors open), 'steam'.
ka_set_lawfirm: partner's office at a law firm (about 8 x 6 m): a large walnut desk with a leather chair, a name plate,
  monitors and case files, walls of law-book shelves, a glass meeting table with chairs and document piles, a sofa corner, a city window with blinds and a glass wall to the corridor with the firm name.
  Clips: 'illuminate', 'blinds' (blinds rise).
All names fictional (KURO).  run: python3 a_set_hanjeong_law.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def lattice_door(name, parent, loc, w=.9, h=2.0):
    g = node(name, parent, loc)
    fr = mat('HJ_DoorWood', 0x6a4a2a, 0, .5)
    for s in (-1, 1): box(f'{name}_stile{s}', (.05, .05, h), (s * (w / 2 - .025), 0, h / 2), fr, g)
    for z in (.03, h - .03): box(f'{name}_rail{z}', (w, .05, .06), (0, 0, z), fr, g)
    box(f'{name}_paper', (w - .08, .01, h - .12), (0, .01, h / 2), mat('HJ_Hanji', 0xf6efe0, 0, .9, transm=.4, double=True), g)
    for q in range(1, 6): box(f'{name}_lv{q}', (.012, .03, h - .12), (-w / 2 + .04 + q * (w - .08) / 6, -.005, h / 2), fr, g)
    for q in range(1, 12): box(f'{name}_lh{q}', (w - .08, .03, .012), (0, -.005, .06 + q * (h - .12) / 12), fr, g)
    return g

def hanjeongsik(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.25, 2.25, 2.7
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('HJ_Floor', 0xffffff, 0, .4, tex='wood_oak_col.jpg', coat=.4), rt), 1.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('HJ_Ceil', 0xffffff, 0, .6, tex='wood_pine_col.jpg'), rt)
    for k in range(7): box(f'beam{k}', (.1, Y1 - Y0, .1), (X0 + .5 + k * .83, 0, H - .05), mat('HJ_Beam', 0x5a3a20, 0, .5), rt)
    wm = mat('HJ_Wall', 0xf2ead8, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(2.0, 4.0, .8, 2.0)], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_front_l', (X0, Y0), (-1.0, Y0), rt, z1=H, m=wm, t=.15)
    wall('w_front_r', (1.0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.15)
    wall('w_front_top', (-1.0, Y0), (1.0, Y0), rt, z0=2.05, z1=H, m=wm, t=.15)
    doors = [lattice_door('door_l', rt, (-.5, Y0, 0), 1.0, 2.05), lattice_door('door_r', rt, (.5, Y0 + .04, 0), 1.0, 2.05)]
    # window to garden (back wall)
    box('win_frame', (2.0, .06, 1.2), (0, Y1, 1.4), mat('HJ_DoorWood', 0x6a4a2a, 0, .5), rt).scale = (1, 1, 1)
    bpy.data.objects.remove(bpy.data.objects['win_frame'])
    for q in range(5): box(f'win_bar{q}', (.03, .05, 1.2), (-1 + q * .5, Y1, 1.4), mat('HJ_DoorWood', 0x6a4a2a, 0, .5), rt)
    for z in (.8, 2.0): box(f'win_rail{z}', (2.0, .06, .05), (0, Y1, z), mat('HJ_DoorWood', 0x6a4a2a, 0, .5), rt)
    gd = node('garden', rt, (0, Y1 + 2.5, 0))
    box('garden_ground', (8, 5, .02), (0, 0, .3), mat('HJ_Moss', 0x4a6a3a, 0, .9), gd)
    for q in range(5): sphere(f'rock{q}', .3 + q * .05, (-2 + q * 1.0, (q % 2) * .8, .35), mat('HJ_Rock', 0x7a7670, 0, .8), gd, 12, 8, scale=(1.4, 1, .6))
    for q in range(3): plant(f'pine{q}', gd, (-1.5 + q * 1.5, 1.0, .3), 2.2)
    plane_uv('garden_wall', 8, 3, (0, 2.3, 1.5), mat('HJ_GardenWall', 0xd8cfc0, 0, .9), gd)
    # long low table + cushions
    tb = node('table', rt, (0, .2, 0))
    rbox('table_top', (3.0, 1.0, .06), (0, 0, .36), mat('HJ_Lacquer', 0x2a1208, 0, .15, coat=1), tb, .02)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'table_leg{sx}{sy}', (.08, .08, .33), (sx * 1.38, sy * .4, .165), mat('HJ_Lacquer', 0x2a1208, 0, .15, coat=1), tb)
    cush = mat('HJ_Cushion', 0x7a1a2a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8)
    for k in range(4):
        for s in (-1, 1): rbox(f'cushion{k}{s}', (.55, .55, .08), (-1.1 + k * .73, s * .85, .04), cush, tb, .03)
    brass = mat('HJ_Brass', 0xc8a050, .9, .25)
    dish = mat('HJ_Celadon', 0xb8ccb8, 0, .15, coat=1)
    white = mat('HJ_Porcelain', 0xf4f2ec, 0, .1, coat=1)
    foods = [0xd84a2a, 0x3a8a3a, 0xf0c860, 0x8a5a2a, 0xe8e0d0, 0xb02a18, 0x5aa84a, 0xf4f0e0]
    r_ = random.Random(8)
    for k in range(4):
        for s in (-1, 1):
            x, y = -1.1 + k * .73, s * .36
            lathe(f'rice{k}{s}', [(0, 0), (.035, 0), (.06, .065), (.054, .065), (.03, .008), (0, .008)], (x - .1, y, .39), brass, tb, 20)
            sphere(f'rice_in{k}{s}', .05, (x - .1, y, .445), mat('HJ_Rice', 0xf8f6ee, 0, .7), tb, 12, 8, scale=(1, 1, .4))
            lathe(f'soup{k}{s}', [(0, 0), (.04, 0), (.066, .06), (.06, .06), (.035, .008), (0, .008)], (x + .1, y, .39), brass, tb, 20)
            cyl(f'soup_in{k}{s}', .055, .005, (x + .1, y, .43), mat('HJ_Soup', 0xc8803a, 0, .1, coat=1), tb, 16)
            stick(f'spoon{k}{s}', (x + .22, y - s * .03, .395), (x + .22, y - s * .2, .395), .006, brass, tb, 6)
            for q in (-.01, .01): stick(f'chop{k}{s}{q}', (x + .26 + q, y - s * .02, .395), (x + .26 + q, y - s * .22, .395), .003, brass, tb, 4)
    for k in range(14):
        x = -1.25 + (k % 7) * .42; y = -.1 + (k // 7) * .2
        lathe(f'banchan{k}', [(0, 0), (.04, 0), (.065, .025), (.06, .025), (0, .006)], (x, y, .39), dish if k % 2 else white, tb, 16)
        sphere(f'banchan_food{k}', .04, (x, y, .405), mat(f'HJ_Food{k % 8}', foods[k % 8], 0, .5, coat=.3), tb, 10, 6, scale=(1, 1, .35))
    fish = node('fish', tb, (.9, 0, .39))
    rbox('fish_plate', (.34, .14, .01), (0, 0, .005), white, fish, .005)
    sphere('fish_body', .05, (0, 0, .035), mat('HJ_GrilledFish', 0x9a6a3a, 0, .4, coat=.6), fish, 14, 8, scale=(2.8, .9, .6))
    pot = node('jeongol', tb, (-.9, 0, .39))
    cyl('burner', .14, .06, (0, 0, 0), M_blackmatte(), pot, 20)
    lathe('pot', [(0, .06), (.16, .06), (.17, .14), (.16, .14), (0, .08)], (0, 0, 0), brass, pot, 24)
    cyl('pot_broth', .155, .005, (0, 0, .13), mat('HJ_Broth', 0xc8441a, 0, .1, coat=1), pot, 24)
    for q in range(6): sphere(f'pot_ing{q}', .03, (math.cos(q) * .09, math.sin(q) * .09, .135), mat(f'HJ_Ing{q % 3}', (0xf4f0e0, 0x3a8a3a, 0x8a5a3a)[q % 3], 0, .5), pot, 8, 6, scale=(1, 1, .5))
    steam = node('steam', pot, (0, 0, .18))
    sm = mat('HJ_Steam', 0xffffff, 0, .9, alpha=.15, double=True)
    for q in range(5): plane_uv(f'steam{q}', .15, .3, (-.04 + q * .02, 0, .15), sm, steam, rot=(0, 0, q * .6))
    # folding screen (byeongpung) on the left wall
    bp = node('folding_screen', rt, (X0 + .25, 0, 0), (0, 0, PI / 2))
    tx = _tex('hj_byeong.jpg', (1200, 500), lambda im, d: ([d.line([(0, y), (1200, y)], fill=(236, 228, 206)) for y in range(500)], [d.ellipse([x, 260 - (x % 7) * 10, x + 140, 330], fill=(110, 120, 110)) for x in range(0, 1200, 170)], [d.line([(x + 60, 330), (x + 50, 140)], fill=(80, 60, 40), width=5) for x in range(40, 1200, 300)], [d.ellipse([x + 20, 110, x + 100, 170], fill=(220, 140, 160)) for x in range(40, 1200, 300)], [d.rectangle([q * 200, 0, q * 200 + 4, 500], fill=(90, 60, 30)) for q in range(7)]))
    for q in range(6):
        p = node(f'panel{q}', bp, (-1.25 + q * .5, (q % 2) * .06, 0), (0, 0, .25 if q % 2 else -.25))
        plane_uv(f'bp_paint{q}', .48, 1.2, (0, 0, .75), mat(f'HJ_Byeong{q}', 0xffffff, 0, .8, tex=tx), p).data.uv_layers[0]
        box(f'bp_frame{q}', (.5, .03, 1.24), (0, .016, .75), mat('HJ_BpFrame', 0x3a2410, 0, .5), p)
    for q, (x, y) in enumerate(((X1 - .35, Y1 - .35), (X1 - .35, Y0 + .35))):
        lp = node(f'hanji_lamp{q}', rt, (x, y, 0))
        box(f'lamp{q}_base', (.3, .3, .04), (0, 0, .02), mat('HJ_DoorWood', 0x6a4a2a, 0, .5), lp)
        box(f'lamp{q}_shade', (.28, .28, .7), (0, 0, .42), glow('HJ_LampShade', 0xffe0b0, 3), lp)
        for sx in (-1, 1):
            for sy in (-1, 1): box(f'lamp{q}_post{sx}{sy}', (.025, .025, .74), (sx * .14, sy * .14, .41), mat('HJ_DoorWood', 0x6a4a2a, 0, .5), lp)
    sign('room_name', ['매화실'], .5, .2, (1.4, Y0 - .085, 2.3), (60, 40, 24), (255, 240, 210), rt, rot=(0, 0, PI), res=(400, 160), emit=.4)
    lights = node('lights', rt)
    for k in range(3): box(f'ceil_lamp{k}', (.5, .5, .08), (-1.6 + k * 1.6, .2, H - .15), glow('HJ_CeilLamp', 0xffe8c8, 4), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for d_, s in zip(doors, (-1, 1)):
        p0 = tuple(d_.location)
        clip(d_, 'doors', 'location', [(0, p0), (.5, p0), (1.6, (p0[0] + s * .9, p0[1], 0)), (4.0, (p0[0] + s * .9, p0[1], 0))])
    clip(steam, 'steam', 'scale', [(0, (1, .2, .2)), (2, (1, 1, 1.3)), (4, (1, .2, .2))])
    return rt

def lawfirm(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.9
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('LF_Carpet', 0x4a4a52, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.2), rt), 1.0)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('LF_Ceil', 0xf4f4f2, 0, .9), rt)
    wm = mat('LF_Wall', 0xe4e0d8, 0, .7)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right_lo', (X1, Y0), (X1, Y1), rt, z1=.5, m=wm, t=.15)
    wall('w_right_hi', (X1, Y0), (X1, Y1), rt, z0=2.6, z1=H, m=wm, t=.15)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.15)
    box('glass_wall', (X1 - X0, .03, H), (0, Y0, H / 2), mat('LF_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.15), rt)
    box('frost_band', (X1 - X0, .032, .3), (0, Y0, 1.3), mat('LF_Frost', 0xf0f4f4, 0, .4, alpha=.6), rt)
    sign('firm_name', ['법무법인 KURO'], 2.2, .35, (-1.5, Y0 - .03, 1.9), (250, 250, 248), (30, 40, 60), rt, rot=(0, 0, PI), res=(900, 140), emit=0)
    box('win_glass', (.03, 5.9, 2.1), (X1, 0, 1.55), mat('LF_WinGlass', 0xdfe8ec, 0, .02, transm=.95, alpha=.12), rt)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    plane_uv('city', 60, 12, (X1 + 25, 0, -2), mat('LF_City', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.0, double=True), rt, rot=(0, 0, -PI / 2))
    plane_uv('sky', 80, 40, (X1 + 30, 0, 10), mat('LF_Sky', 0x9ab8d8, 0, 1, emit=0xa8c4e0, emit_s=1.4), rt, rot=(0, 0, -PI / 2))
    bl = node('blinds', rt, (X1 - .1, 0, 2.55))
    bm = mat('LF_Blind', 0xf0eee8, 0, .5, double=True)
    for q in range(20): box(f'slat{q}', (.06, 5.8, .004), (0, 0, -q * .1), bm, bl, rot=(0, .6, 0))
    # book walls (back + left)
    bk = MB(); r_ = random.Random(12)
    cols = [0x6a1a1a, 0x1a2a4a, 0x2a4a2a, 0x3a2a1a, 0xe8dcc0, 0x1a1a1a]
    for wall_k, (ox, oy, rz, L) in enumerate(((0, Y1 - .2, 0, 7.6), (X0 + .2, .3, PI / 2, 4.6))):
        for z in (.1, .5, .9, 1.3, 1.7, 2.1):
            x = -L / 2 + .02
            while x < L / 2 - .05:
                w = r_.uniform(.03, .06); h = r_.uniform(.28, .34)
                ci = r_.randrange(len(cols))
                cx, cy = (ox + (x + w / 2) * math.cos(rz), oy + (x + w / 2) * math.sin(rz))
                bk.box((w, .22, h) if rz == 0 else (.22, w, h), (cx, cy, z + .02 + h / 2), ci)
                x += w + .002
    bk.done('law_books', [mat(f'LF_Book{c:06x}', c, 0, .55) for c in cols], rt, uv=.1)
    shf = M_walnut()
    for z in (.1, .5, .9, 1.3, 1.7, 2.1, 2.5): box(f'shelf_b{z}', (7.6, .3, .025), (0, Y1 - .2, z), shf, rt); box(f'shelf_l{z}', (.3, 4.6, .025), (X0 + .2, .3, z), shf, rt)
    for k in range(9): box(f'upright_b{k}', (.03, .3, 2.45), (-3.8 + k * .95, Y1 - .2, 1.3), shf, rt)
    # desk
    dk = node('desk', rt, (1.4, 1.2, 0))
    rbox('desk_top', (2.2, .95, .06), (0, 0, .75), M_walnut(), dk, .01)
    rbox('desk_body', (2.0, .85, .7), (0, .03, .36), M_walnut(), dk, .01)
    sign('name_plate', ['대표변호사 강도윤'], .4, .08, (0, -.42, .82), (40, 30, 20), (230, 200, 140), dk, res=(600, 120), emit=0)
    for s in (-1, 1):
        mo = node(f'mon{s}', dk, (s * .32, .1, .78), (0, 0, PI - s * .25))
        rbox(f'mon{s}_body', (.55, .03, .33), (0, 0, .33), M_blackgloss(), mo, .01); stick(f'mon{s}_post', (0, .03, 0), (0, .03, .2), .015, M_satin(), mo, 8)
        box(f'mon{s}_scr', (.52, .005, .3), (0, -.017, .33), glow('LF_Screen', 0xe8eef8, 1.2), mo)
    for q in range(4): rbox(f'file{q}', (.24, .32, .03), (-.7, -.05, .79 + q * .032), mat(f'LF_File{q}', (0x2a4a8a, 0x8a2a2a, 0xe8e4d8, 0x2a6a4a)[q], 0, .6), dk, .003)
    rbox('pen_holder', (.07, .07, .1), (.8, -.2, .83), M_satin(), dk, .01)
    exec_chair('desk_chair', dk, (0, .85, 0), 0, col=0x1a1410, hi=1.35)
    for s in (-1, 1): exec_chair(f'guest_chair{s}', dk, (s * .5, -1.0, 0), PI, col=0x3a2418, hi=1.05)
    # meeting table
    mt = node('meeting', rt, (-1.6, -.6, 0))
    rbox('mt_top', (2.4, 1.1, .03), (0, 0, .74), mat('LF_MtGlass', 0xe8f2f4, 0, .02, transm=.9, alpha=.3, coat=1), mt, .01)
    for s in (-1, 1): box(f'mt_leg{s}', (.06, .9, .72), (s * 1.0, 0, .36), M_satin(), mt)
    for k in range(3):
        for s in (-1, 1): exec_chair(f'mt_chair{k}{s}', mt, (-.75 + k * .75, s * .85, 0), 0 if s > 0 else PI, hi=1.05)
    for q in range(5): rbox(f'doc_pile{q}', (.21, .3, .02 + q * .01), (-.8 + q * .4, 0, .76 + q * .005), mat('LF_Paper', 0xf4f4f0, 0, .8), mt, .002)
    plant('plant0', rt, (X1 - .5, Y0 + .6, 0), 1.6)
    sofa = node('sofa', rt, (2.6, -1.9, 0))
    lm = mat('LF_Leather', 0xffffff, 0, .4, tex='leather_black_col.jpg', coat=.3)
    rbox('sofa_seat', (1.8, .8, .4), (0, 0, .25), lm, sofa, .06); rbox('sofa_back', (1.8, .2, .45), (0, -.32, .62), lm, sofa, .06)
    lights = node('lights', rt)
    for i in range(3):
        for j in range(2): cyl(f'dl{i}{j}', .08, .01, (-2.5 + i * 2.5, -1.2 + j * 2.4, H - .01), glow('LF_DL', 0xfff2e0, 12), lights, 16)
    lathe('desk_lamp_shade', [(0, .5), (.12, .5), (.14, .36), (0, .36)], (2.3, 1.0, .78), glow('LF_LampShade', 0xfff0d0, 3), rt, 20)
    stick('desk_lamp_post', (2.3, 1.0, .78), (2.3, 1.0, 1.14), .01, M_satin(), rt, 8)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bl, 'blinds', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (2.5, (1, 1, .15)), (4.0, (1, 1, .15))])
    return rt

for f in (hanjeongsik, lawfirm): f.keep_origin = True
ASSETS = {'ka_set_hanjeongsik': hanjeongsik, 'ka_set_lawfirm': lawfirm}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
