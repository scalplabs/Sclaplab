"""Walk-in sets: two small Korean drama rooms.
ka_set_goshiwon: a 2 x 3 m study-room cell (고시원) with a narrow bed, built-in desk and shelf, tiny fridge, wall-mounted TV,
  small window, hooks with clothes, instant noodles and books, door to a narrow corridor with numbered doors.  Clips: 'illuminate'
  (desk lamp and ceiling light on), 'open' (door opens).
ka_set_rooftop: rooftop room (옥탑방) on a villa roof: a small block room with a door, window and interior (floor mattress, low
  table, wardrobe), the rooftop around it with a wooden platform (평상), plastic chairs, blue water tank, satellite dish, potted
  chilli plants, laundry line with clothes, safety rail and a city skyline at dusk.  Clips: 'illuminate' (bulb and room light on),
  'wind' (laundry and plants move), 'open' (door opens).
All names fictional (KURO).  run: python3 a_set_small_rooms.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, M_glasw, plant

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def M_lino(): return mat('SR_Lino', 0xffffff, 0, .45, tex='wood_pine_col.jpg', coat=.3)
def M_paper(): return mat('SR_Wallpaper', 0xece4d4, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.3)
def M_white(): return mat('SR_White', 0xf2f0ea, 0, .45)
def M_bulb(): return mat('SR_Bulb', 0xfff0d0, 0, .2, emit=0xffd8a0, emit_s=12)

def cloth(name, parent, loc, w, h, col, rot=(0, 0, 0)):
    bm = bmesh.new(); n = 6; rows = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x = -w / 2 + w * i / n; z = -h * j / n
            row.append(bm.verts.new((x, .02 * math.sin(i * 1.7 + j), z - .03 * math.sin(PI * i / n) * (j / n))))
        rows.append(row)
    for j in range(n):
        for i in range(n): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    o = from_bm(name, bm, mat(f'SR_Cloth{col:06x}', col, 0, .9, double=True), parent); o.location = loc; o.rotation_euler = rot; shade(o, True, 60); return o

# ================================================================ goshiwon
def goshiwon(rt):
    W, D, H = 2.0, 3.0, 2.3
    box('floor', (W + 1.6, D + 2.0, .04), (0, .5, -.02), M_lino(), rt)
    box('ceiling', (W + 1.6, D + 2.0, .04), (0, .5, H + .02), mat('SR_Ceil', 0xf4f2ee, 0, .9), rt)
    wall('w_left', (-W / 2, -D / 2), (-W / 2, D / 2), rt, z1=H, m=M_paper(), t=.08)
    wall('w_right', (W / 2, -D / 2), (W / 2, D / 2), rt, z1=H, m=M_paper(), t=.08)
    wall('w_back', (-W / 2, -D / 2), (W / 2, -D / 2), rt, [(.7, 1.3, 1.2, 1.7)], z1=H, m=M_paper(), t=.08)
    window_wall(rt, -.3, .3, -D / 2, 1.2, 1.7, 1, 'win')
    plane_uv('outside', 3, 2, (0, -D / 2 - 1.2, 1.4), mat('SR_OutWall', 0xffffff, 0, 1, tex='concrete_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.6), rt)
    wall('w_front', (-W / 2, D / 2), (W / 2, D / 2), rt, [(1.15, 1.85, 0, 2.0)], z1=H, m=M_paper(), t=.08)
    # corridor beyond the door
    cy = D / 2 + 1.0
    wall('c_left', (-W / 2 - .8, D / 2), (-W / 2 - .8, D / 2 + 2.0), rt, z1=H, m=M_paper(), t=.08)
    wall('c_right', (W / 2 + .8, D / 2), (W / 2 + .8, D / 2 + 2.0), rt, z1=H, m=M_paper(), t=.08)
    wall('c_stub_l', (-W / 2 - .8, D / 2), (-W / 2, D / 2), rt, z1=H, m=M_paper(), t=.08)
    wall('c_stub_r', (W / 2, D / 2), (W / 2 + .8, D / 2), rt, z1=H, m=M_paper(), t=.08)
    wall('c_far', (-W / 2 - .8, D / 2 + 2.0), (W / 2 + .8, D / 2 + 2.0), rt, [(.5, 1.2, 0, 2.0), (2.0, 2.7, 0, 2.0)], z1=H, m=M_paper(), t=.08)
    for k, x in enumerate((-W / 2 - .8 + .85, -W / 2 - .8 + 2.35)):
        rbox(f'c_door{k}', (.7, .04, 2.0), (x, D / 2 + 1.98, 1.0), mat('SR_Door', 0xd8c8a8, 0, .5), rt, .004)
        plane_uv(f'c_no{k}', .14, .08, (x, D / 2 + 1.955, 1.65), mat(f'SR_No{k}', 0xffffff, 0, .4, tex=_tex(f'sr_no{k}.jpg', (140, 80), lambda im, d, k=k: (d.rectangle([0, 0, 140, 80], fill=(250, 250, 246)), d.text((70, 40), f'{204 + k * 2}', font=ImageFont.truetype(FB, 44), fill=(30, 30, 30), anchor='mm')))), rt, rot=(0, 0, PI))
    door = node('door', rt, (W / 2 - .15, D / 2, 0))
    rbox('door_leaf', (.68, .04, 1.98), (-.34, 0, .99), mat('SR_Door', 0xd8c8a8, 0, .5), door, .004)
    stick('door_knob', (-.6, -.04, 1.0), (-.6, -.06, 1.0), .025, M_satin(), door, 10)
    # bed along left wall
    rbox('bed_frame', (.82, 1.95, .35), (-W / 2 + .45, -.45, .175), mat('SR_BedFrame', 0xc8b090, 0, .5, tex='wood_pine_col.jpg'), rt, .01)
    rbox('mattress', (.78, 1.9, .14), (-W / 2 + .45, -.45, .42), mat('SR_Mattress', 0xd8dce4, 0, .9), rt, .04)
    sculpt('blanket', [E((-W / 2 + .45, -.7, .52), 1, (.4, .6, .07))], rt, mat('SR_Blanket', 0xc85a6a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), res=.02)
    sculpt('pillow', [E((-W / 2 + .45, -1.25, .53), 1, (.28, .15, .06))], rt, mat('SR_Pillow', 0xf4f4f0, 0, .9), res=.01)
    # desk + shelf along right wall
    rbox('desk', (.55, 1.1, .03), (W / 2 - .3, .3, .72), M_white(), rt, .005)
    rbox('desk_side', (.55, .03, .72), (W / 2 - .3, .84, .36), M_white(), rt, .004)
    rbox('shelf', (.3, 1.1, .02), (W / 2 - .17, .3, 1.35), M_white(), rt, .004)
    for k in range(9):
        col = [0x8a2a24, 0x24466e, 0x3c5a34, 0xd9d2c0, 0x2c2c2c][k % 5]
        rbox(f'book{k}', (.2, .04, .24), (W / 2 - .17, -.15 + k * .055, 1.48), mat(f'SR_Book{col:06x}', col, 0, .6), rt, .003)
    rbox('laptop', (.32, .22, .015), (W / 2 - .3, .25, .742), mat('SR_Laptop', 0x2a2a2e, .5, .3), rt, .004)
    rbox('laptop_lid', (.32, .012, .21), (W / 2 - .3, .36, .85), mat('SR_Laptop', 0x2a2a2e, .5, .3), rt, .004, rot=(-.25, 0, 0))
    lamp = node('desk_lamp', rt, (W / 2 - .15, .7, .735))
    cyl('lamp_base', .06, .015, (0, 0, 0), M_blackmatte(), lamp, 16)
    tube('lamp_arm', [(0, 0, .01), (0, 0, .3), (-.1, -.05, .4)], .008, M_blackmatte(), lamp, 6)
    lit = node('lamp_lit', rt)
    sphere('lamp_head', .04, (W / 2 - .25, .65, 1.13), M_bulb(), lit, 12, 8)
    stool = node('chair', rt, (W / 2 - .7, .3, 0), (0, 0, PI / 2))
    rbox('chair_seat', (.4, .4, .04), (0, 0, .44), mat('SR_Chair', 0x3a3a3e, 0, .5), stool, .01)
    rbox('chair_back', (.38, .03, .3), (0, .19, .7), mat('SR_Chair', 0x3a3a3e, 0, .5), stool, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'chair_l{sx}{sy}', (sx * .17, sy * .17, 0), (sx * .17, sy * .17, .43), .01, M_satin(), stool, 6)
    rbox('fridge', (.45, .45, .5), (W / 2 - .27, 1.2, .25), M_white(), rt, .02)
    rbox('microwave', (.4, .3, .22), (W / 2 - .27, 1.2, .61), mat('SR_Micro', 0x2a2a2e, .3, .4), rt, .02)
    for k in range(4): lathe(f'cupnoodle{k}', [(0, 0), (.04, 0), (.05, .1), (0, .1)], (W / 2 - .35 + (k % 2) * .11, 1.15 + (k // 2) * .11, .72), mat(f'SR_CupN{k % 2}', [0xe83a2a, 0xf0c020][k % 2], 0, .4), rt, 16)
    rbox('tv', (.04, .55, .34), (-W / 2 + .07, .9, 1.6), M_blackgloss(), rt, .006)
    plane_uv('tv_scr', .52, .3, (-W / 2 + .093, .9, 1.6), mat('SR_Tv', 0xffffff, 0, .2, tex=_tex('sr_tv.jpg', (520, 300), lambda im, d: (d.rectangle([0, 0, 520, 300], fill=(30, 50, 90)), d.text((260, 150), 'KURO NEWS', font=ImageFont.truetype(FB, 44), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.2), rt, rot=(0, 0, PI / 2))
    for k in range(3): stick(f'hook{k}', (-W / 2 + .05, .6 + k * .2, 1.85), (-W / 2 + .1, .6 + k * .2, 1.85), .006, M_satin(), rt, 6)
    cloth('jacket', rt, (-W / 2 + .1, .6, 1.85), .35, .6, 0x2a3a5a, rot=(0, 0, PI / 2))
    cloth('shirt', rt, (-W / 2 + .1, 1.0, 1.85), .32, .5, 0xe8e4dc, rot=(0, 0, PI / 2))
    ceil = node('ceil_light', rt)
    cyl('ceil_lamp', .18, .04, (0, 0, H - .04), mat('SR_CeilLamp', 0xf8faff, 0, .2, emit=0xf4f8ff, emit_s=6), ceil, 32)
    cyl('c_lamp', .15, .04, (0, D / 2 + 1.0, H - .04), mat('SR_CeilLamp', 0xf8faff, 0, .2, emit=0xf4f8ff, emit_s=6), rt, 32)
    D_ = 4.0
    clip(ceil, 'illuminate', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (.62, OFF), (.7, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lit, 'illuminate', 'scale', [(0, OFF), (1.4, OFF), (1.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, 0, -1.3)), (D_, (0, 0, -1.3))])

# ================================================================ rooftop room
def skyline_tex(im, d):
    W, Hh = im.size
    for y in range(Hh):
        t = y / Hh; d.line([(0, y), (W, y)], fill=(int(70 + 180 * t), int(80 + 110 * t), int(150 - 20 * t)))
    r = random.Random(6)
    for layer, (base, col) in enumerate(((.55, (60, 60, 90)), (.68, (40, 40, 60)))):
        for i in range(80):
            w = r.randint(30, 90); h = r.randint(int(Hh * .1), int(Hh * (.45 if layer == 0 else .3))); x = r.randint(-50, W)
            d.rectangle([x, Hh - h - int(Hh * (1 - base) * .3), x + w, Hh], fill=col)
            for yy in range(Hh - h, Hh - 10, 14):
                for xx in range(x + 5, x + w - 5, 11):
                    if r.random() < .35: d.rectangle([xx, yy, xx + 5, yy + 6], fill=(255, 220, 140))
    d.rectangle([W * .62, Hh * .18, W * .625, Hh * .6], fill=(50, 50, 70)); d.ellipse([W * .61, Hh * .2, W * .635, Hh * .24], fill=(255, 120, 120))

def rooftop(rt):
    S = 12.0
    box('roof_slab', (S, S, .2), (0, 0, -.1), mat('SR_RoofSlab', 0x5a8a6a, 0, .6, ntex='concrete_nrm.jpg', nstr=.6), rt)   # green waterproof paint
    for s in (-1, 1):
        box(f'parapet_x{s}', (S, .2, .9), (0, s * S / 2, .45), mat('SR_Parapet', 0xd8d0c0, 0, .8, tex='concrete_col.jpg'), rt)
        box(f'parapet_y{s}', (.2, S, .9), (s * S / 2, 0, .45), mat('SR_Parapet', 0xd8d0c0, 0, .8, tex='concrete_col.jpg'), rt)
        stick(f'rail_x{s}', (-S / 2, s * S / 2, 1.2), (S / 2, s * S / 2, 1.2), .02, M_satin(), rt, 6)
        stick(f'rail_y{s}', (s * S / 2, -S / 2, 1.2), (s * S / 2, S / 2, 1.2), .02, M_satin(), rt, 6)
    for k in range(13):
        for s in (-1, 1):
            stick(f'rail_post_x{k}{s}', (-S / 2 + k, s * S / 2, .9), (-S / 2 + k, s * S / 2, 1.2), .015, M_satin(), rt, 6)
            stick(f'rail_post_y{k}{s}', (s * S / 2, -S / 2 + k, .9), (s * S / 2, -S / 2 + k, 1.2), .015, M_satin(), rt, 6)
    # the room: 4 x 3.5 m block at the back
    rx0, rx1, ry0, ry1, RH = -4.5, -.5, 1.5, 5.0, 2.4
    pm = mat('SR_RoomPaint', 0xe8e0cc, 0, .8, tex='concrete_col.jpg')
    wall('r_front', (rx0, ry0), (rx1, ry0), rt, [(.5, 1.4, 0, 1.95), (2.1, 3.5, .9, 1.9)], z1=RH, m=pm, t=.15)
    window_wall(rt, rx0 + 2.1, rx0 + 3.5, ry0, .9, 1.9, 2, 'r_win')
    wall('r_back', (rx0, ry1), (rx1, ry1), rt, z1=RH, m=pm, t=.15)
    wall('r_left', (rx0, ry0), (rx0, ry1), rt, z1=RH, m=pm, t=.15)
    wall('r_right', (rx1, ry0), (rx1, ry1), rt, z1=RH, m=pm, t=.15)
    box('r_roof', (rx1 - rx0 + .5, ry1 - ry0 + .6, .12), ((rx0 + rx1) / 2, (ry0 + ry1) / 2 - .1, RH + .06), mat('SR_RoofSheet', 0x3a6a9a, .4, .5), rt, rot=(.04, 0, 0))
    box('r_floor', (rx1 - rx0, ry1 - ry0, .1), ((rx0 + rx1) / 2, (ry0 + ry1) / 2, .05), mat('SR_Jangpan', 0xe8c890, 0, .4, coat=.4), rt)
    door = node('r_door', rt, (rx0 + .5, ry0 - .02, 0))
    rbox('r_door_leaf', (.9, .05, 1.94), (.45, 0, .97), mat('SR_SteelDoor', 0x6a7a8a, .6, .4), door, .006)
    stick('r_door_knob', (.8, -.05, 1.0), (.8, -.08, 1.0), .025, M_satin(), door, 10)
    # interior
    rbox('yo', (1.0, 2.0, .1), (rx0 + .7, (ry0 + ry1) / 2 + .3, .15), mat('SR_Yo', 0xd8a0a8, 0, .9), rt, .04)
    sculpt('ibul', [E((rx0 + .7, (ry0 + ry1) / 2 + .2, .24), 1, (.48, .7, .06))], rt, mat('SR_Ibul', 0xe8c0c8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), res=.02)
    rbox('low_table', (.8, .55, .03), (rx0 + 2.2, 3.4, .32), mat('SR_LowTable', 0xffffff, 0, .4, tex='wood_pine_col.jpg'), rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'lt_leg{sx}{sy}', (rx0 + 2.2 + sx * .35, 3.4 + sy * .22, .1), (rx0 + 2.2 + sx * .35, 3.4 + sy * .22, .31), .015, mat('SR_LowTable', 0xffffff, 0, .4, tex='wood_pine_col.jpg'), rt, 6)
    rbox('wardrobe', (1.0, .55, 1.9), (rx1 - .65, ry1 - .4, 1.05), mat('SR_Wardrobe', 0xf2eee4, 0, .4), rt, .01)
    room_l = node('room_light', rt)
    box('r_fl', (1.0, .1, .04), ((rx0 + rx1) / 2, (ry0 + ry1) / 2, RH - .05), mat('SR_Fluor', 0xf6faff, 0, .2, emit=0xf0f6ff, emit_s=8), room_l)
    # platform (평상), chairs, tank, dish, plants, laundry
    pl = node('pyeongsang', rt, (2.5, 2.8, 0))
    rbox('pl_top', (2.2, 1.6, .06), (0, 0, .45), mat('SR_Platform', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), pl, .01)
    for k in range(10): box(f'pl_gap{k}', (.005, 1.6, .005), (-1.0 + k * .22, 0, .482), mat('SR_Gap', 0x6a5a3a, 0, .6), pl)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'pl_leg{sx}{sy}', (.08, .08, .42), (sx * 1.0, sy * .7, .21), mat('SR_Platform', 0xffffff, 0, .5, tex='wood_pine_col.jpg'), pl)
    rbox('pl_mat', (1.4, 1.0, .02), (0, 0, .49), mat('SR_Mat', 0x3a7a5a, 0, .8), pl, .01)
    for k in range(2):
        lathe(f'beer{k}', [(0, 0), (.033, 0), (.033, .12), (.028, .13), (0, .13)], (-.2 + k * .2, .1, .5), mat('SR_Can', 0x2a6ad8 if k else 0xd8c030, .8, .25), pl, 16)
    sculpt('chips', [E((.25, -.1, .53), 1, (.12, .06, .03))], pl, mat('SR_Chips', 0xe8a020, 0, .4), res=.008)
    for k in range(2):
        g = node(f'pchair{k}', rt, (4.2, .9 + k * 1.1, 0), (0, 0, PI / 2 + .3 * k))
        cm = mat('SR_PlasticChair', 0xf2f2ee, 0, .4)
        rbox(f'pc_seat{k}', (.44, .42, .03), (0, 0, .42), cm, g, .015)
        rbox(f'pc_back{k}', (.42, .03, .36), (0, .21, .62), cm, g, .015, rot=(-.15, 0, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): stick(f'pc_l{k}{sx}{sy}', (sx * .18, sy * .18, .41), (sx * .21, sy * .21, 0), .015, cm, g, 6)
    tk = node('tank', rt, (-4.6, -3.8, 0))
    box('tank_stand', (1.4, 1.4, .3), (0, 0, .15), mat('SR_Conc', 0xb8b6b0, 0, .8, tex='concrete_col.jpg'), tk)
    lathe('tank_body', [(0, .3), (.62, .3), (.65, .4), (.65, 1.7), (.55, 1.85), (0, 1.88)], (0, 0, 0), mat('SR_Tank', 0x2a6ac8, 0, .4, coat=.3), tk, 40)
    for z in (.7, 1.2): torus(f'tank_rib{z}', .655, .02, (0, 0, z), mat('SR_Tank', 0x2a6ac8, 0, .4, coat=.3), tk, 40, 6)
    dish = node('dish', rt, (-.2, 4.4, RH + .12))
    stick('dish_post', (0, 0, 0), (0, 0, .5), .025, M_satin(), dish, 8)
    lathe('dish_m', [(0, 0), (.25, .05), (.32, .1), (.3, .11), (0, .02)], (0, -.1, .55), mat('SR_Dish', 0xe8e8e4, .3, .4), dish, 32).rotation_euler = (1.0, 0, .5)
    plants = node('plants', rt)
    for k in range(5):
        x = 1.0 + k * .7
        lathe(f'pot{k}', [(0, 0), (.16, 0), (.2, .3), (0, .3)], (x, -5.4, 0), mat('SR_Pot', 0xc86a3a, 0, .7), rt, 20)
        for j in range(6):
            a = j * 1.05; tip = (x + math.cos(a) * .15, -5.4 + math.sin(a) * .15, .65)
            tube(f'pstem{k}{j}', [(x, -5.4, .3), tip], .006, mat('SR_Stem', 0x3a6a2a, 0, .6), plants, 5)
            sculpt(f'pleaf{k}{j}', [E(tip, 1, (.07, .04, .01))], plants, mat('SR_Leaf', 0x4a8a3a, 0, .5, double=True), res=.01)
            if j % 2: sculpt(f'chilli{k}{j}', [E((tip[0], tip[1], tip[2] - .05), 1, (.012, .012, .04))], plants, mat('SR_Chilli', 0xd82a1a, 0, .3), res=.004)
    stick('line_post_l', (0, -2.0, 0), (0, -2.0, 1.9), .025, M_satin(), rt, 8)
    stick('line_post_r', (4.5, -2.0, 0), (4.5, -2.0, 1.9), .025, M_satin(), rt, 8)
    pts = [(0 + 4.5 * t, -2.0, 1.85 - .15 * math.sin(PI * t)) for t in [i / 12 for i in range(13)]]
    tube('laundry_line', pts, .004, mat('SR_Line', 0xf4f4f0, 0, .5), rt, 6)
    laundry = []
    for k, (t, w, h, c) in enumerate(((.15, .5, .7, 0xe84a5a), (.3, .4, .5, 0xf4f4f0), (.45, .6, .4, 0x4a7ac8), (.62, .35, .6, 0xf0d040), (.8, .5, .8, 0x6a6a6e))):
        x = 4.5 * t; z = 1.85 - .15 * math.sin(PI * t)
        g = node(f'laundry{k}', rt, (x, -2.0, z))
        cloth(f'cloth{k}', g, (0, 0, 0), w, h, c)
        for s in (-1, 1): box(f'peg{k}{s}', (.012, .02, .05), (s * w * .4, 0, -.01), mat('SR_Peg', 0x2ab84a, 0, .4), g)
        laundry.append(g)
    sky_png = os.path.join(TEX, 'sr_skyline.png')
    if not os.path.exists(sky_png):
        im = Image.new('RGBA', (2400, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(6)
        for layer, col in enumerate(((70, 72, 96, 255), (46, 46, 64, 255))):
            for i in range(90):
                w = r.randint(30, 90); h = r.randint(80, 420 if layer == 0 else 260); x = r.randint(-50, 2400)
                d.rectangle([x, 600 - h, x + w, 600], fill=col)
                for yy in range(600 - h + 8, 590, 14):
                    for xx in range(x + 5, x + w - 5, 11):
                        if r.random() < .35: d.rectangle([xx, yy, xx + 5, yy + 6], fill=(255, 220, 140, 255))
        d.rectangle([1490, 120, 1500, 600], fill=(50, 50, 70, 255)); d.ellipse([1478, 100, 1512, 134], fill=(255, 120, 120, 255))
        im.save(sky_png)
    skm = mat('SR_SkylineA', 0xffffff, 0, 1, tex='sr_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.0, double=True)
    for k, (loc, rz) in enumerate((((0, -70, 10), PI), ((-70, 0, 10), -PI / 2), ((70, 0, 10), PI / 2), ((0, 70, 10), 0))):
        plane_uv(f'skyline{k}', 150, 37.5, loc, skm, rt, rot=(0, 0, rz))
    bulb_g = node('bulb', rt)
    stick('bulb_wire', (rx1 + .1, ry0 - .1, RH), (rx1 + .1, ry0 - .1, RH - .3), .004, M_blackmatte(), rt, 4)
    sphere('bulb_m', .05, (rx1 + .1, ry0 - .1, RH - .36), M_bulb(), bulb_g, 16, 10, (1, 1, 1.2))
    D_ = 4.0
    clip(bulb_g, 'illuminate', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (.7, OFF), (.8, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(room_l, 'illuminate', 'scale', [(0, OFF), (1.2, OFF), (1.25, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, g in enumerate(laundry):
        clip(g, 'wind', 'rotation_euler', [(t, (.25 * math.sin(t * 2.2 + k), 0, .05 * math.sin(t * 1.3 + k))) for t in [i * .25 for i in range(17)]])
    clip(plants, 'wind', 'rotation_euler', [(t, (.004 * math.sin(t * 3), .004 * math.cos(t * 2.5), 0)) for t in [i * .5 for i in range(9)]])
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, 0, 1.3)), (D_, (0, 0, 1.3))])

goshiwon.keep_origin = True
rooftop.keep_origin = True
ASSETS = {'ka_set_goshiwon': goshiwon, 'ka_set_rooftop': rooftop}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
