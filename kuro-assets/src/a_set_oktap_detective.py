"""Walk-in sets: a rooftop room (옥탑방) with its terrace, and a private detective's office.
ka_set_oktap: a small rooftop room on an old villa (room about 4 x 3.5 m plus a 9 x 7 m roof terrace): a one-room
  interior with a floor mattress, folding table with instant noodles, a small TV, a wardrobe, a sink corner and a
  window; outside, a green-painted roof floor, a blue water tank on a stand, a laundry line with clothes, plastic chairs
  and a table under a string of bulbs, styrofoam planters with lettuce and chilies, a parapet and the city skyline.
  Clips: 'illuminate' (bulbs and room light on), 'wind' (laundry sways), 'door'.
ka_set_detective_office: KURO 흥신소 (about 6 x 5 m): a heavy desk with a green banker's lamp, an old phone, files and an
  ashtray, a leather chair, an evidence board with photos, a map and red string, filing cabinets, a coat stand with a
  trench coat and hat, a sofa for clients, venetian blinds throwing striped light, a ceiling fan, a frosted-glass door
  with the agency name, and a neon sign outside the window.  Clips: 'illuminate', 'fan' (fan turns), 'neon' (sign
  flickers).
All names fictional (KURO).  run: python3 a_set_oktap_detective.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)

def plastic_chair(name, parent, loc, rz, col=0xf0f0ea):
    g = node(name, parent, loc, (0, 0, rz)); m = mat(f'OT_Plastic{col:06x}', col, 0, .4, coat=.3)
    rbox(f'{name}_seat', (.44, .42, .04), (0, 0, .43), m, g, .03)
    rbox(f'{name}_back', (.44, .04, .4), (0, .21, .68), m, g, .03, rot=(-.15, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_leg{sx}{sy}', (sx * .19, sy * .18, .42), (sx * .22, sy * .22, 0), .018, m, g, 6)
    return g

def oktap(rt):
    # roof floor
    box('roof', (9, 7, .1), (0, 0, -.05), mat('OT_Roof', 0x4a8a5a, 0, .6, ntex='concrete_nrm.jpg' if os.path.exists(os.path.join(TEX, 'concrete_nrm.jpg')) else None, nstr=.6), rt)
    pm = mat('OT_Parapet', 0xd8d0c0, 0, .85)
    for (x, y, sx, sy) in ((0, 3.45, 9, .15), (0, -3.45, 9, .15), (4.45, 0, .15, 7), (-4.45, 0, .15, 7)): box(f'parapet{x}{y}', (sx, sy, 1.0), (x, y, .5), pm, rt)
    # room in back-left corner
    X0, X1, Y0, Y1, H = -4.3, -.3, -.2, 3.3, 2.3
    wm = mat('OT_RoomWall', 0xe8e2d0, 0, .8)
    wo = mat('OT_Panel', 0xc8ccd0, .5, .45, ntex='concrete_nrm.jpg' if os.path.exists(os.path.join(TEX, 'concrete_nrm.jpg')) else None, nstr=.3)
    wall('r_front', (X0, Y0), (X1, Y0), rt, [(2.6, 3.4, 0, 2.0), (.6, 1.8, .9, 1.8)], z1=H, m=wo, t=.1)
    wall('r_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wo, t=.1)
    box('r_roof', (4.4, 3.9, .08), ((X0 + X1) / 2, (Y0 + Y1) / 2, H + .04), mat('OT_RoofSheet', 0x2a5a9a, .3, .5), rt, rot=(-.04, 0, 0))
    box('r_floor', (4.0, 3.5, .04), ((X0 + X1) / 2, (Y0 + Y1) / 2, .02), mat('OT_Jangpan', 0xd8b878, 0, .4, coat=.4), rt)
    box('r_inwall', (.02, 3.5, H), (X0 + .2, (Y0 + Y1) / 2, H / 2), wm, rt)
    box('r_inback', (4.0, .02, H), ((X0 + X1) / 2, Y1 - .1, H / 2), wm, rt)
    box('r_glass', (1.2, .02, .9), (X0 + 1.2, Y0, 1.35), mat('OT_Glass', 0xdfe8ec, 0, .05, transm=.9, alpha=.2), rt)
    dr = node('door', rt, (X0 + 2.6, Y0, 0))
    box('door_slab', (.8, .05, 2.0), (.4, 0, 1.0), mat('OT_Door', 0x8a9aa8, .4, .5), dr)
    stick('door_knob', (.7, -.05, .95), (.7, -.1, .95), .02, M_satin(), dr, 8)
    # interior
    rbox('mattress', (1.1, 2.0, .12), (X0 + .9, 2.0, .1), mat('OT_Mattress', 0xe8e0d0, 0, .9), rt, .04)
    rbox('ibul', (1.0, 1.4, .06), (X0 + .9, 1.75, .19), mat('OT_Ibul', 0xd87a8a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1), rt, .03)
    rbox('beopi', (.5, .3, .1), (X0 + .9, 2.8, .22), mat('OT_Pillow', 0xf4f0e8, 0, .9), rt, .04)
    tb = node('foldtable', rt, (X0 + 2.4, 1.6, 0))
    box('ft_top', (.8, .55, .03), (0, 0, .33), mat('OT_Table', 0xb88a5a, 0, .5), tb)
    for sx in (-1, 1): box(f'ft_leg{sx}', (.03, .45, .3), (sx * .35, 0, .16), M_satin(), tb)
    for q in range(2):
        lathe(f'ramen_pot{q}', [(0, 0), (.09, 0), (.1, .08), (.095, .08), (.085, .005), (0, .005)], (-.18 + q * .36, 0, .345), mat('OT_Pot', 0xd8a040, 1, .35), tb, 18)
        cyl(f'ramen_soup{q}', .085, .01, (-.18 + q * .36, 0, .41), mat('OT_Soup', 0xc83a1a, 0, .2), tb, 16)
    rbox('kimchi', (.12, .1, .04), (0, .18, .35), mat('OT_Kimchi', 0xd84a2a, 0, .5), tb, .02)
    rbox('tv', (.7, .3, .45), (X1 - .5, 2.8, .55), M_blackgloss(), rt, .03)
    box('tv_stand', (.8, .4, .3), (X1 - .5, 2.8, .15), mat('OT_Table', 0xb88a5a, 0, .5), rt)
    box('wardrobe', (.6, 1.0, 1.8), (X1 - .45, 1.2, .9), mat('OT_Wardrobe', 0xe8e0d0, 0, .6), rt)
    box('sink', (.6, .5, .85), (X0 + 3.5, .3, .425), mat('OT_Sink', 0xd8dcdc, .4, .4), rt)
    rlight = node('room_light', rt); box('fl_tube', (1.0, .1, .03), ((X0 + X1) / 2, 1.6, H - .05), glow('OT_Tube', 0xf4fbff, 14), rlight); rlight.scale = OFF
    # water tank
    wt = node('water_tank', rt, (2.8, 2.2, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'wt_leg{sx}{sy}', (sx * .5, sy * .5, 0), (sx * .5, sy * .5, 1.0), .03, mat('OT_Rust', 0x8a5a3a, .6, .7), wt, 4)
    box('wt_deck', (1.2, 1.2, .05), (0, 0, 1.0), mat('OT_Rust', 0x8a5a3a, .6, .7), wt)
    cyl('wt_tank', .55, 1.1, (0, 0, 1.6), mat('OT_Tank', 0x2a6ad0, 0, .4, coat=.4), wt, 28)
    for z in (1.3, 1.9): torus(f'wt_band{z}', .555, .015, (0, 0, z), mat('OT_Tank', 0x2a6ad0, 0, .4, coat=.4), wt, 28, 6)
    cyl('wt_lid', .2, .05, (0, 0, 2.17), mat('OT_Tank', 0x2a6ad0, 0, .4, coat=.4), wt, 16)
    stick('wt_pipe', (.4, 0, 1.1), (.4, -.8, 0), .03, mat('OT_Pipe', 0x8a8a8a, .6, .5), wt, 8)
    # laundry line
    stick('ll_pole1', (.5, -2.6, 0), (.5, -2.6, 1.9), .025, M_satin(), rt, 8)
    stick('ll_pole2', (4.0, -2.6, 0), (4.0, -2.6, 1.9), .025, M_satin(), rt, 8)
    stick('ll_line', (.5, -2.6, 1.85), (4.0, -2.6, 1.85), .004, mat('OT_Line', 0xe8e8e8, 0, .6), rt, 4)
    cloths = []
    for q, (w, h, c) in enumerate(((.5, .6, 0xf4f4f0), (.45, .7, 0x2a4a8a), (.35, .4, 0xd84a5a), (.6, .5, 0xf0c020), (.45, .65, 0x3a3a3a), (.3, .35, 0xf4f4f0))):
        cg = node(f'cloth{q}', rt, (.9 + q * .55, -2.6, 1.85))
        plane_uv(f'cloth{q}_p', w, h, (0, 0, -h / 2), mat(f'OT_Cloth{c:06x}', c, 0, .9, double=True), cg)
        cloths.append(cg)
    # plastic table set + bulbs
    tbl = node('ptable', rt, (2.0, -.6, 0))
    rbox('pt_top', (.8, .8, .04), (0, 0, .7), mat('OT_PlasticT', 0xf0f0ea, 0, .4), tbl, .03)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'pt_leg{sx}{sy}', (sx * .33, sy * .33, .68), (sx * .36, sy * .36, 0), .02, mat('OT_PlasticT', 0xf0f0ea, 0, .4), tbl, 6)
    for q in range(2): lathe(f'beer{q}', [(0, 0), (.033, 0), (.033, .12), (.0, .12)], (-.15 + q * .3, .1, .72), mat('OT_Can', 0xd8d8d0, 1, .3), tbl, 14)
    rbox('chicken_box', (.3, .3, .1), (0, -.15, .77), mat('OT_ChBox', 0xf0a020, 0, .6), tbl, .01)
    for k, (dx, dy, rz) in enumerate(((-.7, 0, PI / 2), (.7, 0, -PI / 2), (0, .7, 0))): plastic_chair(f'pchair{k}', rt, (2.0 + dx, -.6 + dy, 0), rz, (0xf0f0ea, 0x2a6ad0, 0xd83a2a)[k])
    lights = node('bulbs', rt)
    stick('bulb_wire', (-.3, -.1, 2.25), (4.3, -1.6, 2.0), .003, M_blackmatte(), rt, 4)
    for q in range(12):
        t = (q + .5) / 12; x = -.3 + t * 4.6; y = -.1 - t * 1.5; z = 2.25 - t * .25 - .25 * math.sin(t * PI)
        sphere(f'bulb{q}', .03, (x, y, z), glow('OT_Bulb', 0xffc880, 30), lights, 8, 6)
    lights.scale = OFF
    # styrofoam planters
    for k in range(4):
        x = -3.8 + k * .8
        box(f'planter{k}', (.6, .4, .3), (x, -3.05, .15), mat('OT_Styro', 0xf4f4f0, 0, .9), rt)
        for q in range(4): sphere(f'lettuce{k}{q}', .07, (x - .2 + q * .13, -3.05, .33), mat('OT_Lettuce', (0x6ab04a, 0x8a3a5a)[k % 2], 0, .7), rt, 8, 6, scale=(1, 1, .7))
    # city skyline beyond
    sky = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky)
    for k, (loc, rot) in enumerate((((0, -40, 8), (0, 0, PI)), ((40, 0, 8), (0, 0, -PI / 2)), ((0, 40, 8), (0, 0, 0)), ((-40, 0, 8), (0, 0, PI / 2)))):
        plane_uv(f'city{k}', 90, 22, (loc[0], loc[1], loc[2] - 8 + 11 - 6), mat('OT_City', 0xffffff, 0, .9, tex='ra_skyline.png', emit_tex=True, emit_s=1.2, tex_alpha=True, double=True), rt, rot=rot)
    for k in range(10):
        r_ = random.Random(k); a = k * PI / 5; d = r_.uniform(14, 22)
        box(f'nb_roof{k}', (r_.uniform(5, 9), r_.uniform(5, 9), r_.uniform(2, 9)), (d * math.cos(a), d * math.sin(a), -3 + r_.uniform(-2, 2)), mat(f'OT_Nb{k % 3}', (0xc8b8a0, 0xa8a8a0, 0xd8c8b0)[k % 3], 0, .85), rt)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(rlight, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, cg in enumerate(cloths): clip(cg, 'wind', 'rotation_euler', [(t, (.25 * math.sin(t * 2.6 + q), 0, 0)) for t in [i * .25 for i in range(17)]])
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (0, 0, -1.4)), (2.6, (0, 0, -1.4)), (D_, (0, 0, 0))])
    return rt

def board_png(p):
    W, H_ = 1200, 800; im = Image.new('RGB', (W, H_), (150, 110, 70)); d = ImageDraw.Draw(im); r = random.Random(5)
    for k in range(4000): x, y = r.randint(0, W), r.randint(0, H_); d.point((x, y), fill=(130 + r.randint(-20, 20), 95, 60))
    d.rectangle([700, 380, 1150, 760], fill=(226, 222, 200))
    for k in range(12): d.line([(700, 400 + k * 30), (1150, 380 + k * 32)], fill=(170, 170, 160), width=2)
    for k in range(6): d.line([(720 + k * 70, 380), (700 + k * 80, 760)], fill=(170, 170, 160), width=2)
    pins = []
    for k, (x, y) in enumerate(((80, 60), (380, 80), (660, 60), (120, 400), (420, 360), (960, 120))):
        d.rectangle([x, y, x + 200, y + 250], fill=(240, 236, 226)); d.rectangle([x + 14, y + 14, x + 186, y + 190], fill=(60 + k * 15, 70, 80 + k * 10))
        d.ellipse([x + 60, y + 40, x + 140, y + 120], fill=(200, 170, 150)); d.rectangle([x + 50, y + 120, x + 150, y + 190], fill=(40, 40, 50))
        d.text((x + 20, y + 205), ('용의자 A', '용의자 B', '목격자', '피해자', '운전기사', 'KURO 그룹')[k], font=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 30), fill=(20, 20, 20))
        pins.append((x + 100, y + 10))
    for a, b in ((0, 1), (1, 2), (1, 4), (3, 4), (2, 5), (4, 5)): d.line([pins[a], pins[b]], fill=(200, 20, 20), width=5)
    for x, y in pins: d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(220, 30, 30))
    for k in range(5): d.rectangle([850 + k * 60 - 20, 300, 850 + k * 60 + 30, 360], fill=(250, 230, 90))
    im.save(p, quality=90)

def detective_office(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.8
    box('floor', (6, 5, .04), (0, 0, -.02), mat('DO_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', coat=.2), rt)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('DO_Ceil', 0xd8d0c0, 0, .8), rt)
    wm = mat('DO_Wall', 0x9a8670, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(1.6, 4.4, .8, 2.3)], z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(3.8, 4.8, 0, 2.2)], z1=H, m=wm, t=.12)
    box('wainscot', (6, .02, 1.0), (0, Y1 - .07, .5), mat('DO_Wain', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), rt)
    # window + blinds + neon outside
    box('win_glass', (2.8, .02, 1.5), (0, Y1, 1.55), mat('DO_Glass', 0xdfe8ec, 0, .05, transm=.9, alpha=.15), rt)
    for k in range(28): box(f'blind{k}', (2.8, .05, .004), (0, Y1 - .1, 2.28 - k * .053), mat('DO_Blind', 0xd8ccb0, 0, .6), rt, rot=(.7, 0, 0))
    neon = node('neon', rt, (.9, Y1 + 1.2, 1.9))
    sign('do_neon', ['HOTEL'], 1.6, .5, (0, 0, 0), (10, 4, 12), (255, 40, 120), neon, res=(800, 250), emit=12)
    box('street_glow', (8, .1, 6), (0, Y1 + 6, 2), mat('DO_Street', 0x1a1428, 0, 1, emit=0x2a1838, emit_s=1.2), rt)
    # desk
    dk = node('desk', rt, (0, 1.0, 0))
    wal = mat('DO_Walnut', 0xffffff, 0, .4, tex='wood_oak_col.jpg', coat=.3)
    box('desk_top', (1.8, .9, .05), (0, 0, .77), wal, dk)
    for sx in (-1, 1): box(f'desk_ped{sx}', (.45, .85, .75), (sx * .65, 0, .375), wal, dk)
    box('desk_front', (.9, .03, .5), (0, -.43, .5), wal, dk)
    lamp = node('banker_lamp', dk, (-.55, .15, .795))
    cyl('bl_base', .08, .03, (0, 0, .015), mat('DO_Brass', 0xc8a050, 1, .3), lamp, 16)
    stick('bl_stem', (0, 0, .03), (0, 0, .3), .01, mat('DO_Brass', 0xc8a050, 1, .3), lamp, 8)
    sphere('bl_shade', .12, (0, -.05, .33), mat('DO_GreenGlass', 0x1a6a3a, 0, .1, coat=1, double=True), lamp, 16, 8, scale=(1.4, .55, .45))
    bll = node('bl_light', lamp); sphere('bl_bulb', .04, (0, -.05, .3), glow('DO_LampBulb', 0xffd090, 60), bll, 8, 6)
    rbox('phone', (.22, .2, .08), (.55, .15, .835), M_blackgloss(), dk, .02)
    sphere('phone_handset', .03, (.55, .15, .89), M_blackgloss(), dk, 8, 6, scale=(3.5, .9, .8))
    for q in range(4): box(f'file{q}', (.24, .32, .02), (.1 + q * .03, -.1 + q * .01, .8 + q * .02), mat(f'DO_File{q % 2}', (0xc8a870, 0xe8dcc0)[q % 2], 0, .7), dk, rot=(0, 0, .1 * q))
    lathe('ashtray', [(0, 0), (.06, 0), (.065, .025), (.055, .025), (.05, .008), (0, .008)], (-.15, .25, .795), mat('DO_Glass2', 0xd8e8e8, 0, .05, transm=.8, alpha=.4), dk, 16)
    lathe('whisky', [(0, 0), (.04, 0), (.04, .09), (.0, .09)], (.3, .3, .795), mat('DO_Glass2', 0xd8e8e8, 0, .05, transm=.8, alpha=.4), dk, 14)
    cyl('whisky_in', .036, .04, (.3, .3, .815), mat('DO_Whisky', 0xb86a20, 0, .1, alpha=.8), dk, 14)
    ch = node('chair', rt, (0, 1.75, 0), (0, 0, PI))
    rbox('ch_seat', (.6, .55, .12), (0, 0, .5), mat('DO_Leather', 0x4a2a1a, 0, .45, coat=.3), ch, .04)
    rbox('ch_back', (.6, .12, .7), (0, .27, .95), mat('DO_Leather', 0x4a2a1a, 0, .45, coat=.3), ch, .05)
    stick('ch_col', (0, 0, .1), (0, 0, .45), .025, M_satin(), ch, 8)
    for q in range(5): stick(f'ch_leg{q}', (0, 0, .08), (.3 * math.cos(q * 1.257), .3 * math.sin(q * 1.257), .04), .018, M_blackmatte(), ch, 6)
    # evidence board on left wall
    bp = os.path.join(TEX, 'do_board.jpg')
    if not os.path.exists(bp): board_png(bp)
    plane_uv('evidence', 2.4, 1.6, (X0 + .095, .3, 1.6), mat('DO_Board', 0xffffff, 0, .8, tex='do_board.jpg'), rt, rot=(0, 0, PI / 2))
    box('board_frame', (.03, 2.5, 1.7), (X0 + .075, .3, 1.6), M_walnut(), rt)
    # filing cabinets + coat stand + sofa
    for k in range(2):
        fc = node(f'cabinet{k}', rt, (X1 - .35, 1.5 - k * .55, 0), (0, 0, -PI / 2))
        rbox(f'fc{k}_body', (.5, .6, 1.3), (0, 0, .65), mat('DO_Cabinet', 0x5a6a5a, .4, .5), fc, .01)
        for q in range(4):
            box(f'fc{k}_drawer{q}', (.46, .02, .28), (0, -.3, .2 + q * .31), mat('DO_Cabinet2', 0x6a7a6a, .4, .45), fc)
            box(f'fc{k}_pull{q}', (.12, .03, .02), (0, -.32, .28 + q * .31), M_satin(), fc)
    cs = node('coatstand', rt, (X1 - .5, -1.8, 0))
    stick('cs_pole', (0, 0, 0), (0, 0, 1.8), .02, M_walnut(), cs, 8)
    for q in range(3): stick(f'cs_foot{q}', (0, 0, .1), (.3 * math.cos(q * 2.1), .3 * math.sin(q * 2.1), 0), .015, M_walnut(), cs, 6)
    rbox('trench', (.45, .25, 1.0), (0, .05, 1.2), mat('DO_Trench', 0x9a8460, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1), cs, .1)
    lathe('fedora', [(0, .12), (.08, .12), (.1, .05), (.17, .02), (.17, .0), (0, .03)], (0, 0, 1.78), mat('DO_Hat', 0x3a3028, 0, .7), cs, 20)
    sf = node('sofa', rt, (-1.6, -1.6, 0))
    lm_ = mat('DO_Leather2', 0x3a2418, 0, .45, coat=.3)
    rbox('sf_seat', (1.8, .8, .4), (0, 0, .25), lm_, sf, .06); rbox('sf_back', (1.8, .25, .5), (0, -.35, .65), lm_, sf, .06)
    for sx in (-1, 1): rbox(f'sf_arm{sx}', (.22, .8, .55), (sx * .9, 0, .32), lm_, sf, .06)
    box('coffee_t', (.9, .5, .04), (-1.6, -.75, .42), wal, rt)
    for sx in (-1, 1): box(f'coffee_leg{sx}', (.04, .45, .4), (-1.6 + sx * .4, -.75, .2), wal, rt)
    # door glass with agency name
    dr = node('door', rt, (.8, Y0, 0))
    box('door_bot', (1.0, .05, .9), (.5, 0, .45), wal, dr)
    box('door_top', (1.0, .05, .12), (.5, 0, 2.14), wal, dr)
    for sx in (0, 1): box(f'door_side{sx}', (.1, .05, 1.2), (.05 + sx * .9, 0, 1.5), wal, dr)
    box('door_frost', (.8, .03, 1.2), (.5, 0, 1.5), mat('DO_Frost', 0xe8eee8, 0, .3, transm=.6, alpha=.7), dr)
    sign('do_door_name', ['KURO 흥신소', '사설탐정'], .6, .3, (.5, -.02, 1.7), (232, 238, 232), (30, 30, 30), dr, rot=(0, 0, 0), res=(600, 300), emit=0)
    # ceiling fan
    fan = node('fan', rt, (0, -.3, H - .35))
    stick('fan_rod', (0, 0, 0), (0, 0, .35), .015, mat('DO_Brass', 0xc8a050, 1, .3), fan, 8)
    cyl('fan_hub', .1, .1, (0, 0, 0), mat('DO_Brass', 0xc8a050, 1, .3), fan, 16)
    blades = node('fan_blades', fan)
    for q in range(4): box(f'fan_blade{q}', (.6, .12, .01), (.35 * math.cos(q * PI / 2), .35 * math.sin(q * PI / 2), -.02), wal, blades, rot=(0, .08, q * PI / 2))
    lights = node('lights', rt)
    sphere('fan_light', .1, (0, -.3, H - .45), glow('DO_FanLight', 0xffd8a0, 25), lights, 10, 8)
    box('board_light', (.05, 2.2, .04), (X0 + .2, .3, 2.5), glow('DO_PicLight', 0xffe0b0, 25), lights)
    box('pic_hood', (.12, 2.3, .04), (X0 + .2, .3, 2.53), mat('DO_Brass', 0xc8a050, 1, .3), rt)
    for x in (-2.0, 2.0): cyl(f'sconce{x}', .08, .02, (x, Y0 + .09, 1.9), glow('DO_Sconce', 0xffc890, 12), lights, 12, rot=(PI / 2, 0, 0))
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(blades, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 4 * PI))], linear=True)
    clip(neon, 'neon', 'scale', [(t, (1, 1, 1) if random.Random(int(t * 10)).random() > .25 else OFF) for t in [i * .1 for i in range(41)]])
    return rt

for f in (oktap, detective_office): f.keep_origin = True
ASSETS = {'ka_set_oktap': oktap, 'ka_set_detective_office': detective_office}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
