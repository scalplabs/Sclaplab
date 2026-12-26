"""Sets: a high-schooler's bedroom and a dog-grooming salon.
ka_set_teen_room: a student's bedroom (4 x 3.6 m): a single bed with a duvet, pillows and a plush toy, a desk with
  a study lamp, a laptop, textbook stacks and a pencil cup, a cork board with photos and a timetable, idol posters,
  a wardrobe with a school uniform hanging out, a backpack, a window with curtains, an LED strip and a phone on
  charge.  Clips: 'illuminate', 'phone' (the phone lights and buzzes), 'curtain' (curtains sway), 'lamp' (the desk
  lamp switches on).
ka_set_pet_salon: KURO 펫살롱 (6.5 x 4.5 m): a grooming table with a restraint arm, a grooming tub with a shower
  hose, a stand dryer, kennels with three dogs, product shelves, towels, a tool tray, a reception counter and a
  glass front.  Clips: 'illuminate', 'dryer' (the dryer head swivels), 'wag' (dog tails wag), 'water' (the shower
  runs).
All names fictional (KURO).  run: python3 a_set_teenroom_petsalon.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def idol_fn(k):
    def fn(im, d):
        W, H_ = im.size; bg = ((240, 120, 160), (90, 120, 220))[k]; d.rectangle([0, 0, W, H_], fill=bg)
        for q in range(4):
            cx = W * (.2 + q * .2); d.ellipse([cx - 40, H_ * .25, cx + 40, H_ * .25 + 90], fill=(240, 210, 190)); d.rectangle([cx - 55, H_ * .25 + 90, cx + 55, H_ * .8], fill=((30, 30, 40), (240, 240, 240))[q % 2])
            d.ellipse([cx - 44, H_ * .22, cx + 44, H_ * .25 + 30], fill=((30, 20, 20), (200, 170, 90), (120, 60, 160), (20, 20, 20))[q])
        d.text((W / 2, H_ * .9), ('KURO 보이즈', 'KURO 걸즈 1st TOUR')[k], font=ImageFont.truetype(FK, 46), fill=(255, 255, 255), anchor='mm')
    return fn

def cork_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(190, 150, 104)); r = random.Random(3)
    for _ in range(1200): d.point((r.randint(0, W), r.randint(0, H_)), fill=(160, 120, 80))
    d.rectangle([20, 20, 300, 230], fill=(250, 250, 246)); f = ImageFont.truetype(FK, 16)
    d.text((30, 26), '시간표', font=ImageFont.truetype(FK, 22), fill=(20, 20, 20))
    for i in range(6):
        for j in range(5): d.rectangle([30 + j * 52, 60 + i * 27, 78 + j * 52, 84 + i * 27], fill=r.choice(((250, 220, 220), (220, 240, 250), (230, 250, 220), (250, 245, 210))))
    for k in range(5):
        x, y = 330 + (k % 3) * 120, 30 + (k // 3) * 140; d.rectangle([x, y, x + 100, y + 120], fill=(250, 250, 250)); d.rectangle([x + 6, y + 6, x + 94, y + 90], fill=r.choice(((120, 160, 200), (200, 140, 120), (140, 190, 140))))
        d.ellipse([x + 44, y - 6, x + 56, y + 6], fill=(220, 30, 30))
    d.rectangle([40, 260, 290, 340], fill=(250, 240, 120)); d.text((50, 270), 'D-100 수능!', font=ImageFont.truetype(FK, 30), fill=(200, 30, 30))

def teen_room(rt):
    X0, X1, Y0, Y1, H = -2, 2, -1.8, 1.8, 2.4
    rr = random.Random(181)
    uv_box(box('floor', (4, 3.6, .04), (0, 0, -.02), mat('TR_Floor', 0xb08860, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', coat=.2), rt), 1.0)
    box('ceiling', (4, 3.6, .04), (0, 0, H + .02), mat('TR_Ceil', 0xf4f2ee, 0, .9), rt)
    wm = mat('TR_Wall', 0xe8ecf4, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.2)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(1.5, 3.0, .9, 2.1)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.2, 1.1, 0, 2.05)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('win', (1.5, .02, 1.2), (.25, Y1, 1.5), mat('TR_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    curts = []
    for sx in (-1, 1):
        cg = node(f'curtain{sx}', rt, (.25 + sx * .85, Y1 - .12, 2.2))
        for q in range(4): box(f'curt{sx}_{q}', (.13, .03, 1.5), (q * .1 * -sx, (q % 2) * .04, -.75), mat('TR_Curt', 0xa8c8e8, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.5), cg, rot=(0, 0, .3 if q % 2 else -.3))
        curts.append(cg)
    stick('curt_rod', (-.9, Y1 - .12, 2.22), (1.4, Y1 - .12, 2.22), .01, M_satin(), rt, 6)
    # bed along the left wall
    bed = node('bed', rt, (-1.45, .55, 0))
    box('bed_frame', (1.0, 2.05, .3), (0, 0, .15), mat('TR_BedFrame', 0xe8e0d0, 0, .5, tex='wood_pine_col.jpg'), bed)
    rbox('mattress', (.95, 2.0, .2), (0, 0, .4), mat('TR_Matt', 0xf4f4f0, 0, .8), bed, .05)
    rbox('duvet', (1.0, 1.4, .1), (0, -.3, .54), mat('TR_Duvet', 0xf0c8d0, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.5), bed, .05, rot=(.02, 0, .03))
    for q in range(2): rbox(f'pillow{q}', (.55, .35, .14), (rr.uniform(-.1, .1), .75 - q * .05, .56 + q * .08), mat(f'TR_Pillow{q}', (0xffffff, 0xd8e8f8)[q], 0, .8, ntex='fabric_gray_nrm.jpg'), bed, .06)
    box('headboard', (1.0, .06, .8), (0, 1.02, .55), mat('TR_BedFrame', 0xe8e0d0, 0, .5, tex='wood_pine_col.jpg'), bed)
    bear = node('plush', bed, (.25, .55, .6))
    sphere('pl_body', .1, (0, 0, .08), mat('TR_Plush', 0xc89a6a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=2), bear, 12, 8)
    sphere('pl_head', .075, (0, -.02, .22), mat('TR_Plush', 0xc89a6a, 0, .9), bear, 12, 8)
    for sx in (-1, 1): sphere(f'pl_ear{sx}', .03, (sx * .05, -.01, .29), mat('TR_Plush', 0xc89a6a, 0, .9), bear, 8, 6)
    # desk under the window
    box('desk_top', (1.4, .6, .03), (.4, Y1 - .4, .75), mat('TR_Desk', 0xf4f0e8, 0, .4), rt)
    for sx in (-1, 1): box(f'desk_leg{sx}', (.03, .55, .74), (.4 + sx * .68, Y1 - .4, .37), mat('TR_Desk', 0xf4f0e8, 0, .4), rt)
    box('desk_shelf', (1.4, .25, .02), (.4, Y1 - .2, 1.1), mat('TR_Desk', 0xf4f0e8, 0, .4), rt)
    for q in range(10): rbox(f'book{q}', (.04, .2, .26 + .03 * (q % 3)), (-.2 + q * .05, Y1 - .2, 1.24 + .015 * (q % 3)), mat(f'TR_Book{q % 5}', (0x3a6ab0, 0xd84a4a, 0xe8c040, 0x4aa86a, 0x8a5ab0)[q % 5], 0, .6), rt, .004)
    for q in range(5): rbox(f'tbook{q}', (.26, .19, .025), (-.05, Y1 - .45, .78 + q * .026), mat(f'TR_Book{q % 5}', (0x3a6ab0, 0xd84a4a, 0xe8c040, 0x4aa86a, 0x8a5ab0)[q % 5], 0, .6), rt, .004, rot=(0, 0, rr.uniform(-.15, .15)))
    rbox('laptop_base', (.33, .23, .015), (.55, Y1 - .45, .773), mat('TR_Laptop', 0xc8ccd0, .7, .3), rt, .005)
    lid = node('laptop_lid', rt, (.55, Y1 - .335, .78), (-.3, 0, 0))
    rbox('lid_p', (.33, .012, .22), (0, 0, .11), mat('TR_Laptop', 0xc8ccd0, .7, .3), lid, .005)
    box('lid_scr', (.3, .002, .19), (0, -.008, .11), glow('TR_Scr', 0xc8daf0, 1.6), lid)
    cyl('pencil_cup', .04, .1, (.95, Y1 - .3, .765), mat('TR_Cup', 0x6ab0d8, 0, .4), rt, 14)
    for q in range(5): stick(f'pencil{q}', (.95 + rr.uniform(-.02, .02), Y1 - .3 + rr.uniform(-.02, .02), .78), (.95 + rr.uniform(-.05, .05), Y1 - .3 + rr.uniform(-.05, .05), .93), .004, mat(f'TR_Pen{q % 3}', (0xf0c020, 0x2a2a2a, 0xd84a4a)[q % 3], 0, .5), rt, 4)
    lg = node('desk_lamp', rt, (1.0, Y1 - .55, .765))
    cyl('dl_base', .07, .02, (0, 0, 0), mat('TR_Lamp', 0xf4f4f0, 0, .4), lg, 16)
    stick('dl_arm1', (0, 0, .02), (0, .05, .35), .008, mat('TR_Lamp', 0xf4f4f0, 0, .4), lg, 6)
    stick('dl_arm2', (0, .05, .35), (-.15, -.05, .42), .008, mat('TR_Lamp', 0xf4f4f0, 0, .4), lg, 6)
    lathe('dl_head', [(.01, 0), (.05, -.04), (.06, -.07)], (-.17, -.06, .43), mat('TR_Lamp', 0xf4f4f0, 0, .4), lg, 16, close_top=False, close_bot=False)
    lamp_on = node('lamp_on', lg, (-.17, -.06, .37))
    cyl('dl_bulb', .045, .005, (0, 0, 0), glow('TR_LampLED', 0xfff4e0, 30), lamp_on, 16)
    exec_chair('desk_chair', rt, (.4, Y1 - 1.0, 0), PI, 0x4a6aa0, 1.0)
    # cork board and posters
    plane_uv('cork', 1.0, .75, (X1 - .065, .5, 1.5), mat('TR_Cork', 0xffffff, 0, .8, tex=_tex('tr_cork.jpg', (680, 380), cork_fn)), rt, rot=(0, 0, -PI / 2))
    for k, (loc, rot) in enumerate((((X0 + .065, .4, 1.65), (0, 0, PI / 2)), ((-.9, Y0 + .065, 1.55), (0, 0, PI)))):
        plane_uv(f'poster{k}', .6, .85, loc, mat(f'TR_Poster{k}', 0xffffff, 0, .5, tex=_tex(f'tr_poster{k}.jpg', (420, 600), idol_fn(k))), rt, rot=rot)
    # wardrobe with uniform
    box('wardrobe', (1.1, .6, 2.1), (.9, Y0 + .32, 1.05), mat('TR_Ward', 0xf0ebe0, 0, .5), rt)
    box('ward_split', (.01, .01, 2.0), (.9, Y0 + .621, 1.05), M_blackmatte(), rt)
    for sx in (-1, 1): stick(f'ward_h{sx}', (.9 + sx * .05, Y0 + .64, .9), (.9 + sx * .05, Y0 + .64, 1.2), .008, M_satin(), rt, 4)
    stick('hook', (-.2, Y0 + .065, 1.8), (-.2, Y0 + .12, 1.8), .01, M_satin(), rt, 4)
    stick('hanger', (-.4, Y0 + .14, 1.72), (.0, Y0 + .14, 1.72), .006, M_satin(), rt, 4)
    rbox('blazer', (.45, .08, .6), (-.2, Y0 + .15, 1.4), mat('TR_Blazer', 0x2a3a5a, 0, .7, ntex='fabric_gray_nrm.jpg'), rt, .04)
    box('shirt_v', (.12, .01, .2), (-.2, Y0 + .105, 1.6), mat('TR_Shirt', 0xf4f4f4, 0, .7), rt)
    box('tie', (.04, .01, .22), (-.2, Y0 + .1, 1.55), mat('TR_Tie', 0xa82a2a, 0, .5), rt)
    rbox('skirt', (.4, .08, .4), (-.2, Y0 + .15, .9), mat('TR_Skirt', 0x3a4a6a, 0, .7, ntex='fabric_gray_nrm.jpg'), rt, .04)
    bp = node('backpack', rt, (-.6, -1.4, 0), (0, 0, .4))
    rbox('bp_body', (.32, .18, .42), (0, 0, .22), mat('TR_BP', 0x2a2a3a, 0, .6, ntex='fabric_gray_nrm.jpg'), bp, .06)
    rbox('bp_pocket', (.24, .06, .18), (0, -.11, .15), mat('TR_BP', 0x2a2a3a, 0, .6), bp, .04)
    box('bp_tag', (.05, .01, .07), (.1, -.14, .2), mat('TR_Tag', 0xf0c8d8, 0, .5), bp)
    rbox('rug', (1.4, 1.0, .01), (-.2, -.6, .005), mat('TR_Rug', 0xd8e0c8, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=2), rt, .1)
    box('nightstand', (.4, .38, .45), (-1.75, -.65, .225), mat('TR_Desk', 0xf4f0e8, 0, .4), rt)
    ph = node('phone', rt, (-1.75, -.65, .455))
    rbox('ph_body', (.075, .155, .009), (0, 0, 0), M_blackgloss(), ph, .008)
    ph_scr = node('ph_scr', ph, (0, 0, .0047))
    box('ph_scr_b', (.068, .145, .001), (0, 0, 0), glow('TR_Phone', 0xc8e0ff, 4), ph_scr)
    stick('ph_cable', (-1.75, -.575, .455), (-1.85, -.4, .45), .002, mat('TR_Cable', 0xf4f4f4, 0, .5), rt, 3)
    lights = node('lights', rt)
    cyl('ceil_lamp', .3, .04, (0, 0, H - .04), glow('TR_Ceil', 0xfff8f0, 9), lights, 28)
    box('led_strip', (3.8, .02, .02), (0, Y1 - .09, H - .08), glow('TR_LED2', 0xc8a0ff, 4), lights)
    lights.scale = OFF; lamp_on.scale = OFF; ph_scr.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lamp_on, 'lamp', 'scale', [(0, OFF), (1.0, OFF), (1.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(ph_scr, 'phone', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (3.5, (1, 1, 1)), (3.55, OFF), (D_, OFF2)])
    clip(ph, 'phone', 'rotation_euler', [(t, (0, 0, .05 * math.sin(t * 70) if .5 < t < 1.4 or 2.0 < t < 2.9 else 0)) for t in [i / 20 for i in range(81)]])
    for k, cg in enumerate(curts):
        clip(cg, 'curtain', 'rotation_euler', [(t, (.05 * math.sin(t * 1.6 + k), 0, .03 * math.sin(t * 1.1 + k))) for t in [i / 8 for i in range(33)]])
    return rt

def dog(name, parent, loc, rz, col, scale=1.0):
    g = node(name, parent, loc, (0, 0, rz)); g.scale = (scale, scale, scale)
    fur = mat(f'PS_Fur{col:06x}', col, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=3.0)
    sphere(f'{name}_body', .16, (0, 0, .22), fur, g, 14, 10, scale=(.85, 1.35, .85))
    sphere(f'{name}_chest', .12, (0, -.17, .27), fur, g, 12, 8)
    head = node(f'{name}_headn', g, (0, -.28, .4))
    sphere(f'{name}_head', .1, (0, 0, 0), fur, head, 14, 10)
    sphere(f'{name}_snout', .05, (0, -.08, -.03), fur, head, 10, 8, scale=(1, 1.2, .8))
    sphere(f'{name}_nose', .018, (0, -.135, -.02), M_blackgloss(), head, 8, 6)
    for sx in (-1, 1):
        sphere(f'{name}_eye{sx}', .014, (sx * .04, -.085, .03), M_blackgloss(), head, 8, 6)
        sphere(f'{name}_ear{sx}', .05, (sx * .08, .0, .02), fur, head, 10, 8, scale=(.5, .8, 1.4))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_leg{sx}{sy}', (sx * .07, sy * .13, .2), (sx * .07, sy * .13, .02), .03, fur, g, 8)
    tail = node(f'{name}_tail', g, (0, .2, .3))
    stick(f'{name}_tail_s', (0, 0, 0), (0, .08, .12), .02, fur, tail, 6)
    return g, tail

def pet_salon(rt):
    X0, X1, Y0, Y1, H = -3.25, 3.25, -2.25, 2.25, 2.7
    rr = random.Random(1812)
    uv_box(box('floor', (6.5, 4.5, .04), (0, 0, -.02), mat('PS_Floor', 0xffffff, 0, .35, tex=_tex('ps_floor.jpg', (512, 512), tile_tex((230, 236, 232), (196, 206, 200), 6)), coat=.4), rt), 1.2)
    box('ceiling', (6.5, 4.5, .04), (0, 0, H + .02), mat('PS_Ceil', 0xf4f4f2, 0, .9), rt)
    wm = mat('PS_Wall', 0xe8f4ec, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.3, 6.2, 0, 2.3)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('wain', (6.5, .02, 1.0), (0, Y1 - .07, .5), mat('PS_Wain', 0x8ad0b0, 0, .5), rt)
    gl = mat('PS_Glass', 0xeef6f8, 0, .03, transm=.95, alpha=.15, double=True)
    box('front_glass', (5.9, .02, 2.3), (0, Y0, 1.15), gl, rt)
    sign('shop_sign', ['KURO 펫살롱', '미용 · 목욕 · 호텔'], 5.8, .45, (0, Y0 - .08, 2.5), (60, 150, 120), (255, 255, 255), rt, res=(1740, 135), emit=.4)
    # grooming table
    gt = node('groom_table', rt, (-1.2, .3, 0))
    box('gt_top', (.9, .55, .04), (0, 0, .85), mat('PS_Mat', 0x3a3a40, 0, .8, ntex='fabric_gray_nrm.jpg'), gt)
    stick('gt_post', (0, 0, 0), (0, 0, .83), .04, M_satin(), gt, 8)
    box('gt_foot', (.6, .45, .04), (0, 0, .02), M_satin(), gt)
    stick('gt_arm_v', (-.4, .25, .87), (-.4, .25, 1.6), .015, M_satin(), gt, 6)
    stick('gt_arm_h', (-.4, .25, 1.6), (-.05, .1, 1.6), .015, M_satin(), gt, 6)
    stick('gt_loop', (-.05, .1, 1.6), (-.05, .1, 1.25), .005, mat('PS_Loop', 0xd84a6a, 0, .5), gt, 4)
    d0, t0_ = dog('dog_table', gt, (0, .0, .87), 0, 0xf4ecd8, 1.0)
    rbox('tool_tray', (.4, .25, .03), (.7, Y1 - .5, .9), M_satin(), rt, .01)
    box('tray_stand', (.4, .25, .9), (.7, Y1 - .5, .45), mat('PS_Cab', 0xf4f4f2, 0, .4), rt)
    for q in range(3): stick(f'scissor{q}', (.6 + q * .08, Y1 - .55, .93), (.62 + q * .08, Y1 - .42, .93), .005, M_chrome(), rt, 4)
    rbox('clipper', (.05, .16, .04), (.85, Y1 - .5, .935), mat('PS_Clip', 0x2a8ad8, .2, .4), rt, .015)
    # dryer
    dr = node('dryer', rt, (-.3, .9, 0))
    cyl('dr_base', .2, .04, (0, 0, 0), M_blackmatte(), dr, 16)
    stick('dr_pole', (0, 0, .04), (0, 0, 1.3), .02, M_satin(), dr, 6)
    dh = node('dr_head', dr, (0, 0, 1.3))
    rbox('dr_body', (.2, .3, .2), (0, 0, 0), mat('PS_Dryer', 0x3ab08a, .2, .4), dh, .05)
    cyl('dr_nozzle', .06, .4, (0, -.15, 0), mat('PS_Hose', 0x2a2a2a, 0, .6), dh, 12, rot=(PI / 2 + .5, 0, 0))
    # grooming tub
    tb = node('tub', rt, (2.0, Y1 - .55, 0))
    box('tb_body', (1.3, .75, .9), (0, 0, .45), mat('PS_TubB', 0xe8e8e4, .7, .3), tb)
    box('tb_basin', (1.2, .65, .05), (0, 0, .86), mat('PS_TubIn', 0xd8dcde, .9, .2), tb)
    stick('tb_hose', (.45, .3, .9), (.45, .3, 1.5), .015, M_chrome(), tb, 6)
    stick('tb_head_arm', (.45, .3, 1.5), (.3, .1, 1.45), .012, M_chrome(), tb, 6)
    cyl('tb_head', .04, .06, (.3, .1, 1.42), M_chrome(), tb, 12)
    water = node('water', tb, (.3, .1, 1.39))
    cyl('water_s', .025, .5, (0, 0, -.5), mat('PS_Water', 0xd8ecf8, 0, .05, alpha=.4, transm=.6), water, 10)
    d1, t1_ = dog('dog_tub', tb, (-.2, 0, .89), .4, 0x8a5a3a, .9)
    for q in range(4): rbox(f'tb_towel{q}', (.3, .25, .06), (-.5, -.5 + q * .0, .93 + q * .065), mat(f'PS_Towel{q % 2}', (0xf0d8e0, 0xd8ecf4)[q % 2], 0, .85, ntex='fabric_gray_nrm.jpg'), tb, .02)
    # kennels on the left wall
    tails = [t0_, t1_]
    for k in range(4):
        y = -1.3 + k * .85
        kg = node(f'kennel{k}', rt, (X0 + .45, y, (k % 2) * 0 + .0))
        box(f'k{k}_box', (.75, .75, .7), (0, 0, .35 + (0 if k < 4 else 0)), mat('PS_Kennel', 0xf4f4f2, .2, .4), kg)
        for q in range(7): stick(f'k{k}_bar{q}', (.38, -.33 + q * .11, .05), (.38, -.33 + q * .11, .65), .006, M_satin(), kg, 4)
        if k in (1, 3):
            d, t = dog(f'dog_k{k}', kg, (0, 0, .03), PI / 2, (0x2a2a2a, 0xe8d0a0)[k // 2], .7); tails.append(t)
    box('kennel_top', (.8, 3.5, .04), (X0 + .45, -.0, .73), M_walnut(), rt)
    for q in range(5): rbox(f'prod{q}', (.1, .1, .2), (X0 + .3, -1.4 + q * .25, .85), mat(f'PS_Prod{q % 3}', (0x6ad0b0, 0xf0a0c0, 0xf0d060)[q % 3], 0, .3, coat=.4), rt, .03)
    # shelves, reception
    for lv in range(3):
        box(f'shelf{lv}', (1.4, .3, .02), (.5, Y1 - .18, 1.4 + lv * .35), M_walnut(), rt)
        for q in range(6): rbox(f'sp{lv}{q}', (.1, .12, .22 - lv * .03), (-.05 + q * .22, Y1 - .18, 1.52 + lv * .35), mat(f'PS_Prod{(q + lv) % 3}', (0x6ad0b0, 0xf0a0c0, 0xf0d060)[(q + lv) % 3], 0, .3, coat=.4), rt, .03)
    box('reception', (1.2, .5, 1.0), (2.3, -1.4, .5), M_walnut(), rt)
    rbox('rec_pad', (.3, .22, .01), (2.3, -1.4, 1.01), M_blackgloss(), rt, .01)
    lights = node('lights', rt)
    for x in (-1.6, 0, 1.6):
        for y in (-.8, .9): cyl(f'dl{x}{y}', .12, .02, (x, y, H - .02), glow('PS_Down', 0xfffaf0, 14), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(dh, 'dryer', 'rotation_euler', [(0, (0, 0, -.4)), (2.0, (0, 0, .4)), (D_, (0, 0, -.39))])
    for k, t in enumerate(tails):
        clip(t, 'wag', 'rotation_euler', [(i / 12, (0, .5 * math.sin(i / 12 * 2 * PI * 3 + k), 0)) for i in range(49)])
    water.scale = OFF
    clip(water, 'water', 'scale', [(0, OFF), (.4, OFF), (.5, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (teen_room, pet_salon): f.keep_origin = True
ASSETS = {'ka_set_teen_room': teen_room, 'ka_set_pet_salon': pet_salon}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
