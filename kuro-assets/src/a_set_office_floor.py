"""Walk-in set: open-plan office floor of a Korean company (about 18 x 12 m), built to walk through with a camera.
Window wall with a city backdrop, four clusters of six desks with low partitions, monitors, chairs, files and mugs, team-leader desk
facing the team by the window, glass meeting room with table, chairs and wall TV, pantry with coffee machine, water purifier,
fridge and snack shelf, copier, whiteboard, plants, carpet tiles and grid ceiling with panel lights.
Clips: 'illuminate' (rows of lights come on), 'open' (meeting-room glass door slides).  Faces -y (window wall).
All names fictional (KURO).  run: python3 a_set_office_floor.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, M_glasw, M_frame, plant

PI = math.pi
H = 2.8
X0, X1, Y0, Y1 = -9.0, 9.0, -6.0, 6.0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
OFF = (.001, .001, .001)

def M_wall(): return mat('OF_Wall', 0xeeeeea, 0, .8)
def M_carpet(): return mat('OF_Carpet', 0xffffff, 0, .95, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg', nstr=.6)
def M_desk(): return mat('OF_Desk', 0xf2f0ea, 0, .35)
def M_part(): return mat('OF_Partition', 0x8a929a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6)
def M_leg(): return mat('OF_Leg', 0x3a3c40, .6, .4)
def M_panel(): return mat('OF_Panel', 0xf6f8ff, 0, .2, emit=0xf0f4ff, emit_s=7)

def screen_tex(seed):
    def f(im, d):
        W, Hh = im.size; r = random.Random(seed); kind = seed % 3
        d.rectangle([0, 0, W, Hh], fill=(244, 246, 250))
        if kind == 0:     # spreadsheet
            for i in range(14): d.line([(0, 30 + i * 24), (W, 30 + i * 24)], fill=(210, 214, 222), width=1)
            for j in range(8): d.line([(j * 80, 30), (j * 80, Hh)], fill=(210, 214, 222), width=1)
            d.rectangle([0, 0, W, 28], fill=(30, 120, 70))
        elif kind == 1:   # slides
            d.rectangle([0, 0, W, 28], fill=(200, 80, 40)); d.rectangle([60, 60, W - 60, Hh - 40], fill=(255, 255, 255), outline=(200, 200, 200))
            for i in range(5): d.rectangle([100 + i * 90, Hh - 80 - r.randint(30, 180), 150 + i * 90, Hh - 80], fill=(60, 110, 200))
        else:             # mail
            d.rectangle([0, 0, 160, Hh], fill=(230, 234, 242)); d.rectangle([0, 0, W, 28], fill=(40, 90, 190))
            for i in range(10): d.rectangle([170, 40 + i * 30, W - 20, 62 + i * 30], fill=(255, 255, 255) if i else (220, 232, 250))
    return f

def city_tex(im, d):
    W, Hh = im.size
    for y in range(Hh): d.line([(0, y), (W, y)], fill=(int(150 + 60 * y / Hh), int(185 + 40 * y / Hh), int(225 + 20 * y / Hh)))
    r = random.Random(8)
    for i in range(70):
        w = r.randint(40, 140); h = r.randint(int(Hh * .2), int(Hh * .85)); x = r.randint(-50, W)
        c = r.choice([(120, 130, 145), (150, 160, 170), (95, 110, 130), (170, 175, 180)])
        d.rectangle([x, Hh - h, x + w, Hh], fill=c)
        for yy in range(Hh - h + 8, Hh - 4, 14):
            for xx in range(x + 6, x + w - 6, 12): d.rectangle([xx, yy, xx + 6, yy + 7], fill=tuple(min(255, v + 40) for v in c))

def desk(name, rt, loc, rz, seed):
    g = node(name, rt, loc, (0, 0, rz)); r = random.Random(seed)
    rbox(f'{name}_top', (1.4, .75, .025), (0, 0, .73), M_desk(), g, .005)
    for sx in (-1, 1): box(f'{name}_leg{sx}', (.04, .65, .71), (sx * .66, 0, .355), M_leg(), g)
    rbox(f'{name}_part', (1.4, .03, .45), (0, .39, .97), M_part(), g, .008)
    box(f'{name}_part_cap', (1.4, .035, .015), (0, .39, 1.2), M_leg(), g)
    rbox(f'{name}_mon', (.58, .03, .34), (0, .22, 1.08), M_blackgloss(), g, .008)
    plane_uv(f'{name}_scr', .55, .31, (0, .203, 1.08), mat(f'OF_Scr{seed % 6}', 0xffffff, 0, .2, tex=_tex(f'of_scr{seed % 6}.jpg', (640, 360), screen_tex(seed % 6)), emit_tex=True, emit=0xffffff, emit_s=1.1), g)
    stick(f'{name}_neck', (0, .25, .745), (0, .25, .92), .015, M_satin(), g, 8)
    rbox(f'{name}_kb', (.42, .13, .02), (0, -.1, .752), M_blackmatte(), g, .005)
    sculpt(f'{name}_mouse', [E((.32, -.1, .755), 1, (.03, .05, .015))], g, M_blackmatte(), res=.004)
    if r.random() < .7: lathe(f'{name}_mug', [(0, 0), (.04, 0), (.042, .09), (0, .09)], (-.52, -.05, .743), mat(f'OF_Mug{seed % 4}', [0xf4f4f0, 0x2a5ac8, 0xc82a2a, 0x3a3a3a][seed % 4], 0, .3), g, 16, close_top=False)
    for k in range(r.randint(1, 4)):
        col = r.choice([0x2a5ac8, 0xc82a2a, 0xe8c030, 0x3a8a4a, 0xf4f4f0])
        rbox(f'{name}_file{k}', (.22, .3, .025), (-.45 + r.uniform(-.05, .05), .15, .755 + k * .026), mat(f'OF_File{col:06x}', col, 0, .6), g, .004, rot=(0, 0, r.uniform(-.15, .15)))
    if r.random() < .4: sculpt(f'{name}_plant', [E((.55, .2, .8), 1, (.05, .05, .07))], g, mat('OF_Succ', 0x5a8a3a, 0, .5), res=.006)
    ch = node(f'{name}_chair', g, (0, -.6, 0), (0, 0, r.uniform(-.3, .3)))
    cm = mat('OF_ChairMesh', 0x1e1e22, 0, .7)
    rbox(f'{name}_seat', (.5, .48, .08), (0, 0, .47), cm, ch, .03)
    rbox(f'{name}_back', (.48, .05, .62), (0, -.27, .88), cm, ch, .03, rot=(.12, 0, 0))
    for s in (-1, 1): rbox(f'{name}_arm{s}', (.05, .3, .03), (s * .26, -.02, .66), M_leg(), ch, .01)
    stick(f'{name}_gas', (0, 0, .1), (0, 0, .44), .02, M_chrome(), ch, 8)
    for i in range(5):
        a = i * 2 * PI / 5; stick(f'{name}_cl{i}', (0, 0, .1), (math.cos(a) * .28, math.sin(a) * .28, .04), .013, M_blackmatte(), ch, 6)
    return g

def office_floor(rt):
    box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), M_carpet(), rt)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('OF_Ceil', 0xf2f2f0, 0, .9), rt)
    for i in range(int((Y1 - Y0) / .6) + 1): box(f'grid_x{i}', (X1 - X0, .02, .01), (0, Y0 + i * .6, H - .005), mat('OF_Grid', 0xd8d8d4, .4, .4), rt)
    for i in range(int((X1 - X0) / 1.2) + 1): box(f'grid_y{i}', (.02, Y1 - Y0, .01), (X0 + i * 1.2, 0, H - .005), mat('OF_Grid', 0xd8d8d4, .4, .4), rt)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(8.0, 9.6, 0, 2.2)], z1=H, m=M_wall())
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=M_wall())
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=M_wall())
    window_wall(rt, X0 + .06, X1 - .06, Y0, .02, H - .1, 12, 'win')
    plane_uv('city', 40, 14, (0, Y0 - 12, 5), mat('OF_City', 0xffffff, 0, 1, tex=_tex('of_city.jpg', (2400, 840), city_tex), emit_tex=True, emit=0xffffff, emit_s=1.0), rt)
    for k in range(6): stick(f'column{k}', (-6 + k * 2.4 if False else X0 + 3 + k * 2.4, Y0 + .3, 0), (X0 + 3 + k * 2.4, Y0 + .3, H), .001, M_wall(), rt, 4)
    for k in range(2): box(f'pillar{k}', (.6, .6, H), (-3 + k * 6, 0, H / 2), M_wall(), rt)
    # desk clusters (2 rows x 3 per side, facing each other)
    seed = 0
    for cx in (-5.2, -1.0, 3.2):
        for cy in (-2.6, 1.2):
            for i in range(3):
                for side in (-1, 1):
                    desk(f'd{seed}', rt, (cx + (i - 1) * 1.42, cy + side * .4, 0), 0 if side < 0 else PI, seed); seed += 1
    # team leader desk near the windows, facing the team
    tl = node('leader', rt, (6.6, -4.6, 0), (0, 0, PI))
    rbox('ld_top', (1.8, .85, .03), (0, 0, .74), mat('OF_LeaderDesk', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), tl, .006)
    rbox('ld_modesty', (1.7, .03, .6), (0, -.4, .4), mat('OF_LeaderDesk', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), tl, .006)
    for sx in (-1, 1): rbox(f'ld_ped{sx}', (.45, .75, .72), (sx * .62, 0, .36), mat('OF_LeaderDesk', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), tl, .006)
    for k in (-1, 1): rbox(f'ld_mon{k}', (.6, .03, .35), (k * .32, .25, 1.1), M_blackgloss(), tl, .008, rot=(0, 0, -k * .12))
    for k in (-1, 1): plane_uv(f'ld_scr{k}', .57, .32, (k * .32 - k * .002, .233, 1.1), mat('OF_Scr1', 0xffffff, 0, .2, tex=_tex('of_scr1.jpg', (640, 360), screen_tex(1)), emit_tex=True, emit=0xffffff, emit_s=1.1), tl, rot=(0, 0, -k * .12))
    rbox('ld_nameplate', (.3, .06, .08), (0, -.3, .79), mat('OF_Nameplate', 0x2a2a2e, .3, .3), tl, .006, rot=(.3, 0, 0))
    text_mesh('ld_name', 'TEAM LEAD', .03, (0, -.335, .79), M_chrome(), tl, .001, rot=(PI / 2 + .3, 0, 0))
    lc = node('ld_chair', tl, (0, .6, 0), (0, 0, PI))
    rbox('lc_seat', (.6, .55, .1), (0, 0, .48), mat('OF_Leather', 0x1a1a1a, 0, .5, ntex='leather_black_nrm.jpg', nstr=.5), lc, .04)
    rbox('lc_back', (.58, .1, .85), (0, -.28, .98), mat('OF_Leather', 0x1a1a1a, 0, .5, ntex='leather_black_nrm.jpg', nstr=.5), lc, .05, rot=(.12, 0, 0))
    stick('lc_gas', (0, 0, .1), (0, 0, .44), .025, M_chrome(), lc, 8)
    for i in range(5):
        a = i * 2 * PI / 5; stick(f'lc_l{i}', (0, 0, .1), (math.cos(a) * .3, math.sin(a) * .3, .04), .015, M_chrome(), lc, 6)
    # meeting room (glass) in the back-left corner
    mx0, mx1, my0 = X0 + .06, -3.6, 3.2
    gm = mat('OF_MeetGlass', 0xe6eef0, 0, .02, transm=.92, alpha=.15)
    box('mr_glass_f', (mx1 - mx0 - 1.2, .02, H - .05), ((mx0 + mx1) / 2 - .6, my0, (H - .05) / 2), gm, rt)
    box('mr_glass_s', (.02, Y1 - my0, H - .05), (mx1, (my0 + Y1) / 2, (H - .05) / 2), gm, rt)
    box('mr_frost', (mx1 - mx0 - 1.2, .022, .12), ((mx0 + mx1) / 2 - .6, my0, 1.1), mat('OF_Frost', 0xffffff, 0, .6, alpha=.7), rt)
    for k, x in enumerate((mx0, mx1)): box(f'mr_mull{k}', (.05, .06, H), (x, my0, H / 2), M_frame(), rt)
    mdoor = node('mr_door', rt, (mx1 - .6, my0 - .03, 0))
    box('mr_door_glass', (1.15, .02, 2.3), (0, 0, 1.15), gm, mdoor)
    stick('mr_door_bar', (-.4, -.04, 1.0), (-.4, -.04, 1.3), .012, M_satin(), mdoor, 8)
    rbox('mr_table', (3.0, 1.2, .04), ((mx0 + mx1) / 2, 4.6, .74), mat('OF_MeetTable', 0xffffff, 0, .4, tex='wood_oak_col.jpg'), rt, .02)
    for s in (-1, 1): box(f'mr_leg{s}', (.08, .9, .72), ((mx0 + mx1) / 2 + s * 1.2, 4.6, .36), M_leg(), rt)
    for k in range(8):
        x = (mx0 + mx1) / 2 - 1.05 + (k % 4) * .7; y = 4.6 + (-.85 if k < 4 else .85)
        c = node(f'mr_chair{k}', rt, (x, y, 0), (0, 0, 0 if k < 4 else PI))
        rbox(f'mc_seat{k}', (.46, .44, .07), (0, 0, .46), mat('OF_MeetChair', 0xe8e8e4, 0, .5), c, .03)
        rbox(f'mc_back{k}', (.44, .05, .45), (0, -.23, .78), mat('OF_MeetChair', 0xe8e8e4, 0, .5), c, .03, rot=(.1, 0, 0))
        stick(f'mc_post{k}', (0, 0, .05), (0, 0, .43), .02, M_chrome(), c, 8)
        cyl(f'mc_base{k}', .25, .02, (0, 0, 0), M_chrome(), c, 24)
    rbox('mr_tv', (1.8, .05, 1.0), ((mx0 + mx1) / 2, Y1 - .1, 1.45), M_blackgloss(), rt, .01)
    plane_uv('mr_tv_scr', 1.76, .96, ((mx0 + mx1) / 2, Y1 - .128, 1.45), mat('OF_TvScr', 0xffffff, 0, .2, tex=_tex('of_tv.jpg', (960, 540), lambda im, d: (d.rectangle([0, 0, 960, 540], fill=(250, 250, 250)), d.rectangle([0, 0, 960, 70], fill=(26, 58, 122)), d.text((480, 35), 'KURO  Q1 REVIEW', font=ImageFont.truetype(FB, 40), fill=(255, 255, 255), anchor='mm'), [d.rectangle([120 + i * 150, 480 - (i * 61) % 300 - 80, 200 + i * 150, 480], fill=(60, 110, 200)) for i in range(5)])), emit_tex=True, emit=0xffffff, emit_s=1.2), rt, rot=(0, 0, PI))
    text_mesh('mr_sign', 'MEETING 1', .1, ((mx0 + mx1) / 2 - .6, my0 - .015, 2.2), mat('OF_SignInk', 0x2a2a2e, 0, .4), rt, .002)
    # pantry (back-right)
    px = 6.5
    rbox('pantry_counter', (3.2, .6, .9), (px, Y1 - .35, .45), M_desk(), rt, .008)
    rbox('pantry_top', (3.24, .64, .03), (px, Y1 - .35, .915), mat('OF_PantryTop', 0x4a4a4e, .2, .3, coat=.3), rt, .005)
    rbox('pantry_upper', (3.2, .35, .7), (px, Y1 - .2, 1.9), M_desk(), rt, .008)
    rbox('coffee_m', (.38, .42, .5), (px - 1.0, Y1 - .4, 1.18), mat('OF_CoffeeM', 0x1a1a1c, .4, .3, coat=.4), rt, .03)
    box('coffee_disp', (.15, .005, .08), (px - 1.0, Y1 - .612, 1.3), mat('OF_CoffeeDisp', 0x40a0ff, 0, .2, emit=0x40a0ff, emit_s=3), rt)
    rbox('purifier', (.26, .4, .48), (px - .4, Y1 - .4, 1.17), mat('OF_Purifier', 0xf2f2ee, 0, .3, coat=.4), rt, .03)
    rbox('fridge', (.7, .65, 1.8), (px + 2.0, Y1 - .4, .9), mat('OF_Fridge', 0xd8dcdc, .7, .3, coat=.4), rt, .02)
    for k in range(3):
        rbox(f'snack_shelf{k}', (1.0, .3, .02), (px + .5, Y1 - .2, 1.6 + k * .28), M_desk(), rt, .004) if False else None
    for k in range(10):
        col = [0xd82a2a, 0xf0c020, 0x2a8ad8, 0x3ab84a][k % 4]
        rbox(f'snack{k}', (.12, .08, .18), (px + .1 + (k % 5) * .15, Y1 - .4, 1.02 + (k // 5) * .0), mat(f'OF_Snack{k % 4}', col, 0, .5), rt, .01) if k < 5 else lathe(f'cup{k}', [(0, 0), (.03, 0), (.04, .1), (0, .1)], (px + .1 + (k % 5) * .1, Y1 - .25, .93), mat('OF_PaperCup', 0xf8f8f4, 0, .5), rt, 16)
    # copier + whiteboard + plants
    cp = node('copier', rt, (X1 - .6, 2.4, 0))
    rbox('cp_body', (.6, .7, 1.0), (0, 0, .5), mat('OF_Copier', 0xe8e8e4, 0, .4), cp, .02)
    rbox('cp_scanner', (.6, .7, .12), (0, 0, 1.06), mat('OF_Copier', 0xe8e8e4, 0, .4), cp, .02)
    rbox('cp_panel', (.04, .3, .12), (-.32, 0, 1.0), M_blackgloss(), cp, .01, rot=(0, -.6, 0))
    for k in range(3): box(f'cp_tray{k}', (.02, .55, .2), (-.31, 0, .2 + k * .24), mat('OF_Gap', 0xb8b6b0, 0, .5), cp)
    rbox('wb', (2.2, .04, 1.2), (1.2, Y1 - .08, 1.5), mat('OF_WB', 0xffffff, 0, .25), rt, .01)
    for k in range(6):
        col = [0xffe060, 0x80d0ff, 0xff9aa0][k % 3]
        box(f'postit{k}', (.08, .005, .08), (.5 + k * .25, Y1 - .105, 1.75 - (k % 2) * .2), mat(f'OF_Postit{k % 3}', col, 0, .6), rt)
    for k, (x, y) in enumerate(((X0 + .5, Y0 + .6), (X1 - .5, Y0 + .6), (X1 - .5, 0), (-3.0, -.6))):
        plant(f'plant{k}', rt, (x, y, 0), 1.2)
    # lights: three rows that switch on in turn
    rows = []
    for r_, y in enumerate((-4.2, -1.8, .6, 3.0, 5.0)):
        g = node(f'lights_row{r_}', rt); rows.append(g)
        for i in range(6):
            x = X0 + 2.0 + i * 2.8
            rbox(f'lf{r_}_{i}', (1.2, .6, .03), (x, y, H - .02), M_satin(), rt, .004)
            box(f'lp{r_}_{i}', (1.16, .56, .01), (x, y, H - .04), M_panel(), g)
    D = 4.0
    for i, g in enumerate(rows):
        t = .3 + i * .35
        clip(g, 'illuminate', 'scale', [(0, OFF), (t, OFF), (t + .04, (1, 1, 1)), (t + .1, OFF), (t + .16, (1, 1, 1)), (D, (1, 1, 1))])
    clip(mdoor, 'open', 'location', [(0, (mx1 - .6, my0 - .03, 0)), (.5, (mx1 - .6, my0 - .03, 0)), (1.6, (mx1 - 1.75, my0 - .06, 0)), (D, (mx1 - 1.75, my0 - .06, 0))])

office_floor.keep_origin = True
ASSETS = {'ka_set_office_floor': office_floor}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
