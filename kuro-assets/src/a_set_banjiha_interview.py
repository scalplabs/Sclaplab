"""Sets: a semi-basement flat and a job-interview room.
ka_set_banjiha: a cramped 반지하 studio (6 x 4.5 m): a barred high window at street level with the pavement and passing
  feet outside, a folded-out mattress on the floor, a low table with a ramyeon pot, a tiny kitchen with a two-burner
  stove, rice cooker and mini fridge, a laundry rack, a raised toilet behind a half-open door, mould on the corners,
  a dehumidifier, an electric fan, a drip bucket and a bare fluorescent tube.
  Clips: 'illuminate', 'rain' (rain outside the window, a drip into the bucket), 'fan' (fan blades spin and the head
  pans), 'passerby' (a pair of legs walks past the window).
ka_set_interview: KURO 그룹 final interview room (8 x 6 m): a long panel table for three interviewers with name plates,
  laptops, papers and water, a lone candidate chair, a wall screen with the recruitment title, a glass wall with a
  door, blinds, a wall clock and a plant.  Clips: 'illuminate', 'clock' (second hand), 'door' (glass door opens),
  'papers' (an interviewer's page turns).
All names fictional (KURO).  run: python3 a_set_banjiha_interview.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def wallpaper_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(222, 214, 196)); r = random.Random(5)
    for x in range(0, W, 64):
        for y in range(0, H_, 64): d.ellipse([x + 26, y + 26, x + 38, y + 38], outline=(196, 186, 160), width=2)
    for _ in range(10):  # faint damp tide marks near the floor and the corners
        cx, cy = r.choice((r.randint(0, 60), r.randint(W - 60, W), r.randint(0, W))), r.randint(int(H_ * .8), H_)
        for k in range(12, 0, -1):
            t = k / 12; c = (int(222 - 30 * (1 - t)), int(214 - 30 * (1 - t)), int(196 - 40 * (1 - t)))
            d.ellipse([cx - k * 5, cy - k * 2, cx + k * 5, cy + k * 2], fill=c)
    for _ in range(2500):  # mould specks in the bottom corners
        x = r.choice((r.randint(0, 70), r.randint(W - 70, W))) if r.random() < .7 else r.randint(0, W); y = H_ - int(abs(r.gauss(0, H_ * .12)))
        d.point((x, min(H_ - 1, y)), fill=(70, 76, 58))

def yo_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(120, 160, 210)); r = random.Random(2)
    for _ in range(60):
        x, y = r.randint(0, W), r.randint(0, H_); s = r.randint(10, 22)
        for a in range(5): d.ellipse([x + math.cos(a * 1.26) * s - 7, y + math.sin(a * 1.26) * s - 7, x + math.cos(a * 1.26) * s + 7, y + math.sin(a * 1.26) * s + 7], fill=(236, 200, 210))
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(250, 220, 120))

def street_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(150, 156, 160)); r = random.Random(7)
    d.rectangle([0, H_ * .72, W, H_], fill=(118, 118, 120))  # pavement band
    for x in range(0, W, 80): d.line([(x, H_ * .72), (x, H_)], fill=(98, 98, 100), width=2)
    for k in range(6):  # building fronts across the alley
        x0 = k * W // 6; c = r.choice(((180, 150, 120), (200, 196, 186), (150, 120, 100), (176, 180, 170)))
        d.rectangle([x0, 0, x0 + W // 6 - 6, H_ * .72], fill=c)
        for q in range(3): d.rectangle([x0 + 20 + q * 55, 40, x0 + 60 + q * 55, 120], fill=(70, 80, 92))
        d.rectangle([x0 + 30, H_ * .45, x0 + W // 6 - 40, H_ * .72], fill=(60, 64, 70))
    d.rectangle([W * .4, H_ * .55, W * .62, H_ * .74], fill=(40, 60, 110))  # parked car
    for cx in (W * .44, W * .58): d.ellipse([cx - 22, H_ * .68, cx + 22, H_ * .76], fill=(20, 20, 22))

def banjiha(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.25, 2.25, 2.4
    ST = 1.85  # street level outside
    box('floor', (6, 4.5, .04), (0, 0, -.02), mat('BJ_Floor', 0xffffff, 0, .45, tex=_tex('bj_floor.jpg', (512, 512), tile_tex((196, 160, 110), (170, 136, 92), 4)), coat=.25), rt); uv_box(rt.children[-1], 1.0)
    box('ceiling', (6, 4.5, .04), (0, 0, H + .02), mat('BJ_Ceil', 0xd8d2c4, 0, .9), rt)
    wm = mat('BJ_Wall', 0xffffff, 0, .9, tex=_tex('bj_wallpaper.jpg', (1024, 512), wallpaper_tex))
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.6, 1.45, 0, 2.0)]),
                         ('w_front', (X0, Y0), (X1, Y0), [(1.3, 3.5, 1.7, 2.25)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 2.4)
    # window: grimy glass, bars, and the street outside at window height
    box('win_glass', (2.2, .02, .55), (-.6, Y0 - .02, 1.975), mat('BJ_Glass', 0xd8e0d8, 0, .25, transm=.9, alpha=.28, double=True), rt)
    for q in range(12): stick(f'win_bar{q}', (-1.65 + q * .19, Y0 - .1, 1.7), (-1.65 + q * .19, Y0 - .1, 2.25), .009, mat('BJ_Bars', 0x4a4a46, .7, .5), rt, 6)
    stick('win_rail', (-1.7, Y0 - .1, 2.1), (.5, Y0 - .1, 2.1), .01, mat('BJ_Bars', 0x4a4a46, .7, .5), rt, 6)
    box('win_sill', (2.3, .2, .04), (-.6, Y0 + .03, 1.69), mat('BJ_Sill', 0x8a8478, 0, .7), rt)
    box('street', (9, 6, .1), (0, Y0 - 3.1, ST - .05), mat('BJ_Pave', 0xffffff, 0, .8, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8), rt); uv_box(rt.children[-1], 1.5)
    box('curb', (9, .2, .15), (0, Y0 - .22, ST + .02), mat('BJ_Curb', 0x8a8a86, 0, .8), rt)
    plane_uv('street_back', 12, 4.0, (0, Y0 - 5.5, ST + 1.9), mat('BJ_StreetBack', 0xffffff, 0, .8, tex=_tex('bj_street.jpg', (1536, 512), street_tex), emit=0xffffff, emit_s=.15), rt)
    sphere('tire', .3, (1.4, Y0 - 1.6, ST + .3), mat('BJ_Tire', 0x1a1a1a, 0, .7), rt, 20, 12, scale=(1, .5, 1))
    for q in range(3): cyl(f'pot_plant{q}', .14, .25, (-2.6 + q * .35, Y0 - .55, ST), mat('BJ_Pot', 0x9a5a3a, 0, .8), rt, 14)
    # mattress, blanket, pillows
    yo = mat('BJ_Yo', 0xffffff, 0, .9, tex=_tex('bj_yo.jpg', (512, 512), yo_tex), ntex='fabric_gray_nrm.jpg', nstr=.5)
    rbox('yo', (1.1, 2.0, .09), (-1.8, .9, .045), yo, rt, .04); uv_box(rt.children[-1], 1.0)
    rbox('blanket', (1.05, 1.2, .06), (-1.75, .6, .12), mat('BJ_Blanket', 0xc85a6a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), rt, .03, rot=(0, 0, .06))
    rbox('pillow', (.55, .32, .12), (-1.8, 1.7, .15), mat('BJ_Pillow', 0xf0ece0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.5), rt, .05)
    # low folding table with ramyeon
    lt = node('low_table', rt, (-.4, .4, 0))
    rbox('lt_top', (.8, .55, .03), (0, 0, .33), mat('BJ_Table', 0x8a6a40, 0, .5, tex='wood_pine_col.jpg'), lt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'lt_leg{sx}{sy}', (sx * .34, sy * .22, 0), (sx * .34, sy * .22, .32), .012, M_satin(), lt, 6)
    cyl('ramyeon_pot', .1, .08, (.1, 0, .345), mat('BJ_Nickel', 0xd8b048, .9, .3), lt, 20)
    cyl('ramyeon_soup', .095, .01, (.1, 0, .41), mat('BJ_Soup', 0xc8481a, 0, .2, coat=.6), lt, 20)
    torus('pot_handle', .03, .006, (.22, 0, .41), mat('BJ_Nickel', 0xd8b048, .9, .3), lt, 12, 6, rot=(PI / 2, 0, 0))
    rbox('pot_lid', (.2, .2, .012), (-.2, .1, .352), mat('BJ_Nickel', 0xd8b048, .9, .3), lt, .006)
    rbox('kimchi_box', (.14, .1, .07), (-.15, -.14, .38), mat('BJ_Box', 0xeaf0ee, 0, .3, transm=.4, alpha=.8), lt, .01)
    box('kimchi', (.12, .08, .05), (-.15, -.14, .37), mat('BJ_Kimchi', 0xc8381a, 0, .5), lt)
    for q in range(2): stick(f'chopstick{q}', (.0 + q * .015, -.18, .35), (.2 + q * .015, -.1, .35), .003, M_satin(), lt, 4)
    rbox('phone', (.07, .15, .01), (.28, -.18, .35), M_blackgloss(), lt, .005)
    # kitchen along the left wall
    kc = mat('BJ_Cab', 0xe8e2d4, 0, .5)
    box('k_cab', (.6, 1.6, .82), (X0 + .3, -1.2, .41), kc, rt)
    box('k_top', (.62, 1.62, .03), (X0 + .31, -1.2, .835), mat('BJ_Steel', 0xc8ccd0, .8, .35), rt)
    box('k_sink', (.4, .45, .12), (X0 + .3, -1.55, .79), mat('BJ_SinkIn', 0x9aa0a6, .8, .3), rt)
    stick('k_tap', (X0 + .1, -1.55, .85), (X0 + .1, -1.55, 1.05), .012, M_chrome(), rt, 8); stick('k_spout', (X0 + .1, -1.55, 1.05), (X0 + .25, -1.55, 1.0), .01, M_chrome(), rt, 8)
    box('k_stove', (.45, .55, .08), (X0 + .3, -.75, .89), mat('BJ_Stove', 0x2a2a2a, .3, .4), rt)
    for q in (-1, 1): torus(f'k_burner{q}', .07, .01, (X0 + .3, -.75 + q * .13, .935), M_blackmatte(), rt, 16, 6)
    cyl('k_kettle', .09, .16, (X0 + .3, -.62, .93), mat('BJ_Kettle', 0xd8d8d8, .9, .25), rt, 16)
    cyl('rice_cooker', .14, .22, (X0 + .3, -1.9, .85), mat('BJ_Cooker', 0xf0ece6, 0, .3, coat=.6), rt, 24)
    sphere('rice_cooker_lid', .14, (X0 + .3, -1.9, 1.07), mat('BJ_Cooker', 0xf0ece6, 0, .3, coat=.6), rt, 24, 8, scale=(1, 1, .35))
    for q in range(3): rbox(f'dish{q}', (.2, .02, .2), (X0 + .2, -1.2 + q * .05, .95), mat(f'BJ_Dish{q}', (0xf4f4f0, 0x9ac8e8, 0xf4f4f0)[q], 0, .25, coat=.5), rt, .01)
    box('mini_fridge', (.5, .5, .85), (X0 + .3, -.05, .425), mat('BJ_Fridge', 0xe8e8e4, .1, .3), rt)
    stick('fridge_handle', (X0 + .56, .1, .55), (X0 + .56, .1, .78), .01, M_satin(), rt, 6)
    for q in range(3): cyl(f'water{q}', .07, .3, (X0 + .2 + q * .16, .4, .85), mat('BJ_Water', 0xd8ecf8, 0, .05, transm=.6, alpha=.5), rt, 14)
    for q in range(2): rbox(f'ramyeon_box{q}', (.5, .35, .3), (X0 + .35, .7 + q * .02, .15 + q * .3), mat(f'BJ_Carton{q}', 0xc89a5a, 0, .8), rt, .01)
    sign('bj_ramyeon', ['KURO 라면 40입'], .4, .12, (X0 + .6, .7, .2), (210, 40, 30), (255, 255, 255), rt, rot=(0, 0, -PI / 2), res=(400, 120), emit=0)
    # laundry rack
    lr = node('laundry_rack', rt, (1.0, 1.4, 0))
    for sx in (-1, 1):
        stick(f'lr_a{sx}', (sx * .6, -.3, 0), (sx * .6, 0, 1.0), .01, M_satin(), lr, 6); stick(f'lr_b{sx}', (sx * .6, .3, 0), (sx * .6, 0, 1.0), .01, M_satin(), lr, 6)
    for q in range(4): stick(f'lr_rod{q}', (-.6, -.24 + q * .16, .85), (.6, -.24 + q * .16, .85), .006, M_satin(), lr, 6)
    for q, (c, w, h) in enumerate(((0xf4f4f0, .4, .5), (0x3a4a6a, .35, .6), (0xd86a4a, .3, .4), (0x8ab0d8, .45, .45), (0x2a2a2a, .25, .55))):
        box(f'cloth{q}', (w, .01, h), (-.4 + (q % 3) * .4, -.24 + (q % 4) * .16, .85 - h / 2), mat(f'BJ_Cloth{q}', c, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.5), lr)
    # bathroom box in the back-right corner, raised toilet behind a half-open door
    bm = mat('BJ_Tile', 0xffffff, 0, .3, tex=_tex('bj_tile.jpg', (512, 512), tile_tex((226, 232, 236), (180, 186, 190), 6)), coat=.3)
    box('bath_wall_a', (1.6, .08, H), (X1 - .8, Y1 - 1.4, H / 2), wm, rt)
    box('bath_wall_b_top', (.08, .5, H), (X1 - 1.6, Y1 - .25, H / 2), wm, rt)
    box('bath_wall_b_low', (.08, .2, H), (X1 - 1.6, Y1 - 1.3, H / 2), wm, rt)
    box('bath_wall_b_head', (.08, .7, .4), (X1 - 1.6, Y1 - .85, H - .2), wm, rt)
    box('bath_floor', (1.5, 1.3, .03), (X1 - .8, Y1 - .7, .015), bm, rt); uv_box(rt.children[-1], .6)
    bd = node('bath_door', rt, (X1 - 1.6, Y1 - 1.2, 0), (0, 0, 1.0))
    box('bath_door_panel', (.04, .68, 1.95), (0, .34, .975), mat('BJ_Door', 0xc8b896, 0, .6, tex='wood_pine_col.jpg'), bd)
    sphere('bath_knob', .025, (-.03, .6, 1.0), M_satin(), bd, 10, 8)
    for q in range(2): box(f'toilet_step{q}', (.7, .5 - q * .2, .18), (X1 - .45, Y1 - .55 + q * .1, .09 + q * .18), mat('BJ_Step', 0xb8b4ac, 0, .6, ntex='concrete_nrm.jpg', nstr=.6), rt)
    tg = node('toilet', rt, (X1 - .45, Y1 - .35, .36))
    lathe('toilet_bowl', [(0, 0), (.13, 0), (.15, .2), (.2, .38), (.18, .4), (0, .38)], (0, -.12, 0), mat('BJ_Porcelain', 0xf6f6f2, 0, .15, coat=.8), tg, 24)
    box('toilet_tank', (.4, .18, .35), (0, .12, .58), mat('BJ_Porcelain', 0xf6f6f2, 0, .15, coat=.8), tg)
    box('bath_vent', (.3, .02, .2), (X1 - .45, Y1 - .07, 2.0), mat('BJ_Vent', 0x8a8a86, .4, .5), rt)
    # appliances and clutter
    fan = node('fan', rt, (.9, -.6, 0))
    cyl('fan_base', .18, .04, (0, 0, 0), mat('BJ_Plastic', 0xf0f0f0, 0, .4), fan, 20)
    cyl('fan_pole', .02, .85, (0, 0, .04), mat('BJ_Plastic', 0xf0f0f0, 0, .4), fan, 10)
    head = node('fan_head', fan, (0, 0, .92), (0, 0, .5))
    cyl('fan_motor', .07, .14, (0, .02, 0), mat('BJ_Plastic', 0xf0f0f0, 0, .4), head, 16, rot=(PI / 2, 0, 0))
    torus('fan_guard', .19, .006, (0, -.12, 0), mat('BJ_Guard', 0xd8d8d8, .5, .4), head, 32, 6, rot=(PI / 2, 0, 0))
    blades = node('fan_blades', head, (0, -.1, 0))
    for q in range(3): rbox(f'blade{q}', (.07, .008, .16), (math.sin(q * 2.094) * .09, 0, math.cos(q * 2.094) * .09), mat('BJ_Blade', 0x8ac8e8, 0, .3, transm=.3, alpha=.8), blades, .01, rot=(0, -q * 2.094, 0))
    rbox('dehumidifier', (.3, .22, .5), (2.4, -1.85, .25), mat('BJ_Dehum', 0xf4f4f0, 0, .35, coat=.4), rt, .03)
    box('dehum_light', (.05, .01, .02), (2.4, -1.96, .42), glow('BJ_Green', 0x40ff60, 6), rt)
    for q in range(3): rbox(f'box{q}', (.45 - q * .05, .35, .3), (2.5, -1.2 + q * .02, .15 + q * .3), mat(f'BJ_Carton{q % 2}', 0xc89a5a, 0, .8), rt, .01)
    cyl('drip_bucket', .15, .25, (-.2, -1.4, 0), mat('BJ_Bucket', 0x3a6ac8, 0, .5), rt, 18)
    cyl('bucket_water', .14, .01, (-.2, -1.4, .12), mat('BJ_WaterIn', 0x6a8aa0, 0, .05, coat=1), rt, 18)
    sphere('ceiling_stain', .2, (-.2, -1.4, H - .003), mat('BJ_Stain', 0xb0a080, 0, .9), rt, 16, 8, scale=(1.3, 1, .01))
    sign('bj_calendar', ['2027', '1월', '월세 25일'], .4, .55, (X0 + .08, 1.6, 1.5), (250, 250, 246), (30, 30, 30), rt, rot=(0, 0, PI / 2), res=(400, 550), emit=0)
    # fluorescent tube with a pull cord
    lights = node('lights', rt)
    box('tube_fix', (1.25, .08, .04), (-.3, .2, H - .02), mat('BJ_Fix', 0xe8e8e4, 0, .4), rt)
    cyl('tube', .015, 1.2, (-.9, .2, H - .06), glow('BJ_Tube', 0xf0fff8, 18), lights, 10, rot=(0, PI / 2, 0))
    stick('pull_cord', (-.4, .25, H - .05), (-.4, .25, H - .6), .002, mat('BJ_Cord', 0xf0ece0, 0, .8), rt, 4)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.34, (1, 1, 1)), (.4, OFF), (.5, (1, 1, 1)), (D_, (1, 1, 1))])
    # rain streaks outside + drip
    rain = node('rain', rt); rr = random.Random(9); drops = []
    for q in range(24):
        d_ = node(f'rain{q}', rain, (rr.uniform(-2.4, 1.6), Y0 - rr.uniform(.4, 2.6), 0)); stick(f'rain{q}_s', (0, 0, 0), (0, 0, .18), .003, mat('BJ_Rain', 0xd0dce8, 0, .1, alpha=.5), d_, 4); drops.append(d_)
    for d_ in drops:
        t0 = rr.uniform(0, .5); keys = [(0, (d_.location.x, d_.location.y, ST + 2.2))]
        t = t0
        while t < D_ - .5:
            keys += [(t, (d_.location.x, d_.location.y, ST + 2.2)), (t + .45, (d_.location.x, d_.location.y, ST - .05))]; t += .5
        keys.append((D_, (d_.location.x, d_.location.y, ST + 2.2)))
        d_.location.z = ST - .05
        clip(d_, 'rain', 'location', keys, linear=True)
    rain.scale = OFF
    clip(rain, 'rain', 'scale', [(0, OFF), (.05, (1, 1, 1)), (D_, (1, 1, 1.0001))])
    clip(rain, 'illuminate', 'scale', [(0, OFF), (D_, OFF2)])
    drip = node('drip', rt, (-.2, -1.4, H - .02))
    sphere('drip_drop', .012, (0, 0, 0), mat('BJ_Drop', 0xd8ecf8, 0, .05, coat=1), drip, 8, 6, scale=(1, 1, 1.5))
    drip.scale = OFF
    dk = []; dsk = []
    for k in range(4):
        t = k * 1.0
        dk += [(t, (-.2, -1.4, H - .02)), (t + .55, (-.2, -1.4, H - .02)), (t + .95, (-.2, -1.4, .14))]
        dsk += [(t, OFF), (t + .05, (1, 1, 1)), (t + .95, (1, 1, 1)), (t + .97, OFF)]
    clip(drip, 'rain', 'location', dk); clip(drip, 'rain', 'scale', dsk)
    clip(drip, 'illuminate', 'scale', [(0, OFF), (D_, OFF2)])
    clip(blades, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 14 * PI * 2, 0))], linear=True)
    clip(head, 'fan', 'rotation_euler', [(0, (0, 0, .5)), (2.0, (0, 0, -.5)), (D_, (0, 0, .5))])
    # passer-by legs outside the window
    pb = node('passerby', rt, (-3.0, Y0 - .6, ST))
    legs = []
    for sx in (-1, 1):
        lg = node(f'leg{sx}', pb, (0, sx * .1, .85))
        cyl(f'leg{sx}_pant', .065, .78, (0, 0, -.8), mat('BJ_Jeans', 0x2a3a5a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8), lg, 12)
        rbox(f'leg{sx}_shoe', (.26, .1, .08), (.06, 0, -.81), mat('BJ_Shoe', 0xf0f0f0, 0, .5), lg, .03)
        legs.append((lg, sx))
    pb.scale = OFF
    clip(pb, 'passerby', 'location', [(0, (-3.6, Y0 - .6, ST)), (D_, (2.4, Y0 - .6, ST))], linear=True)
    clip(pb, 'passerby', 'scale', [(0, OFF), (.05, (1, 1, 1)), (D_ - .05, (1, 1, 1)), (D_, OFF2)])
    for lg, sx in legs:
        clip(lg, 'passerby', 'rotation_euler', [(t, (0, sx * .45 * math.sin(t * 6.5), 0)) for t in [i / 10 for i in range(41)]])
    return rt

def interview(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.8
    box('floor', (8, 6, .04), (0, 0, -.02), mat('IV_Carpet', 0xffffff, 0, .9, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg', nstr=.6), rt); uv_box(rt.children[-1], 1.5)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('IV_Ceil', 0xf2f2ee, 0, .9), rt)
    wm = mat('IV_Wall', 0xe8e4dc, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.6, 5.4, .9, 2.4)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('wall_panel', (8, .03, 1.0), (0, Y1 - .075, .5), mat('IV_Panel', 0x6a5a48, 0, .5, tex='wood_walnut_col.jpg'), rt)
    # glass wall with a door on the left
    gm = mat('IV_GlassW', 0xeef4f8, 0, .03, transm=.95, alpha=.18, double=True)
    fm = mat('IV_Frame', 0x2a2a2a, .6, .4)
    box('gw_a', (.02, 3.8, H), (X0, -.9, H / 2), gm, rt)
    box('gw_b', (.02, 1.1, H), (X0, 2.45, H / 2), gm, rt)
    box('gw_frost', (.025, 3.8, .35), (X0, -.9, 1.3), mat('IV_Frost', 0xf4f6f8, 0, .6, alpha=.8), rt)
    for y in (Y0, 1.0, 1.9, Y1): box(f'gw_mull{y}', (.06, .05, H), (X0, y, H / 2), fm, rt)
    box('gw_head', (.06, 6, .06), (X0, 0, H - .03), fm, rt)
    dr = node('door', rt, (X0, 1.02, 0))
    box('door_glass', (.025, .86, 2.2), (0, .43, 1.1), gm, dr)
    box('door_frost', (.03, .86, .3), (0, .43, 1.3), mat('IV_Frost', 0xf4f6f8, 0, .6, alpha=.8), dr)
    stick('door_handle', (.05, .78, .8), (.05, .78, 1.3), .012, M_chrome(), dr, 8)
    box('door_top', (.02, .9, .55), (X0, 1.46, 2.5), gm, rt)
    # blinds on the right windows
    box('win_glass', (.02, 4.8, 1.5), (X1, 0, 1.65), mat('IV_Win', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
    bl = mat('IV_Blind', 0xf0eee8, 0, .6)
    for q in range(22): box(f'blind{q}', (.04, 4.8, .012), (X1 - .08, 0, 2.38 - q * .066), bl, rt, rot=(0, .7, 0))
    # interviewer table
    tm = mat('IV_Table', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', coat=.3)
    box('tbl_top', (3.4, .85, .04), (0, 1.5, .74), tm, rt)
    box('tbl_modesty', (3.3, .03, .6), (0, 1.1, .42), tm, rt)
    for sx in (-1, 1): box(f'tbl_leg{sx}', (.04, .8, .72), (sx * 1.65, 1.5, .36), tm, rt)
    names = ('면접관 김도윤', '면접관 박서진', '면접관 이한결')
    pages = None
    for k, x in enumerate((-1.1, 0, 1.1)):
        exec_chair(f'iv_chair{k}', rt, (x, 2.15, 0), 0)
        sign(f'iv_plate{k}', [names[k]], .5, .1, (x, 1.08, .82), (30, 34, 44), (240, 240, 240), rt, res=(500, 100), emit=0)
        box(f'iv_plate{k}_stand', (.5, .08, .02), (x, 1.12, .77), M_blackgloss(), rt)
        lp = node(f'laptop{k}', rt, (x + .35, 1.55, .76), (0, 0, .25))
        rbox(f'lp{k}_base', (.32, .22, .015), (0, 0, .0075), mat('IV_Alu', 0xc0c4c8, .9, .3), lp, .006)
        lid = node(f'lp{k}_lid', lp, (0, -.11, .015), (.27, 0, 0))
        rbox(f'lp{k}_lidp', (.32, .008, .22), (0, 0, .11), mat('IV_Alu', 0xc0c4c8, .9, .3), lid, .006)
        box(f'lp{k}_scr', (.29, .002, .19), (0, .006, .11), glow('IV_Scr', 0xbcd0f0, 1.2), lid)
        for q in range(3): box(f'paper{k}{q}', (.21, .297, .002), (x - .2 + q * .004, 1.45 - q * .003, .762 + q * .002), mat('IV_Paper', 0xfafaf6, 0, .7), rt, rot=(0, 0, .05 * q))
        if k == 1:
            pages = node('turn_page', rt, (x - .305, 1.45, .77))
            box('page_sheet', (.21, .297, .002), (.105, 0, 0), mat('IV_Paper', 0xfafaf6, 0, .7), pages)
        cyl(f'water{k}', .033, .2, (x - .45, 1.3, .76), mat('IV_Bottle', 0xd8ecf8, 0, .05, transm=.6, alpha=.45), rt, 14)
        cyl(f'water{k}_cap', .016, .025, (x - .45, 1.3, .96), mat('IV_Cap', 0x2a6ae8, 0, .4), rt, 10)
        stick(f'pen{k}', (x - .05, 1.3, .765), (x + .1, 1.25, .765), .005, M_blackgloss(), rt, 6)
    # candidate chair facing the panel
    cc = node('candidate_chair', rt, (0, -.4, 0), (0, 0, PI))
    rbox('cc_seat', (.46, .44, .05), (0, 0, .46), mat('IV_ChairF', 0x3a3e46, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6), cc, .02)
    rbox('cc_back', (.44, .04, .42), (0, .21, .72), mat('IV_ChairF', 0x3a3e46, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6), cc, .02, rot=(-.08, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'cc_leg{sx}{sy}', (sx * .2, sy * .18, 0), (sx * .2, sy * .18, .44), .01, M_chrome(), cc, 6)
    # screen and title on the back wall
    box('screen_bezel', (2.6, .05, 1.5), (0, Y1 - .09, 1.75), M_blackgloss(), rt)
    sign('iv_screen', ['KURO 그룹', '2027 상반기 신입사원 공개채용', '최종 면접'], 2.5, 1.4, (0, Y1 - .12, 1.75), (18, 40, 90), (255, 255, 255), rt, res=(1250, 700), fs=80, emit=1.2)
    sign('iv_room', ['면접실 2'], .4, .12, (X0 + .03, -2.2, 2.1), (40, 44, 54), (255, 255, 255), rt, rot=(0, 0, PI / 2), res=(400, 120), emit=0)
    # wall clock on the front wall (faces +y)
    ck = node('clock', rt, (1.5, Y0 + .08, 2.1), (PI / 2, 0, PI))
    cyl('clock_body', .2, .04, (0, 0, -.02), mat('IV_ClockBody', 0x2a2a2a, .4, .4), ck, 32)
    cyl('clock_face', .185, .002, (0, 0, .02), mat('IV_ClockFace', 0xfafaf6, 0, .5), ck, 32)
    for q in range(12): box(f'clock_tick{q}', (.008, .03, .002), (math.sin(q * PI / 6) * .16, math.cos(q * PI / 6) * .16, .023), M_blackmatte(), ck, rot=(0, 0, -q * PI / 6))
    hh = node('clock_hour', ck, (0, 0, .025), (0, 0, -1.2)); box('clock_hour_h', (.012, .09, .002), (0, .04, 0), M_blackmatte(), hh)
    mh = node('clock_min', ck, (0, 0, .027), (0, 0, -3.6)); box('clock_min_h', (.008, .13, .002), (0, .06, 0), M_blackmatte(), mh)
    sh = node('clock_sec', ck, (0, 0, .029)); box('clock_sec_h', (.004, .15, .002), (0, .06, 0), mat('IV_Red', 0xd82a2a, 0, .4), sh)
    plant('iv_plant', rt, (3.4, 2.5, 0), 1.2)
    # waiting corridor behind the glass wall
    box('cor_floor', (2.6, 6, .04), (X0 - 1.3, 0, -.02), mat('IV_CorFloor', 0xffffff, 0, .35, tex=_tex('iv_corfloor.jpg', (512, 512), tile_tex((206, 202, 194), (180, 176, 168), 4)), coat=.4), rt); uv_box(rt.children[-1], 1.2)
    box('cor_ceil', (2.6, 6, .04), (X0 - 1.3, 0, H + .02), mat('IV_Ceil', 0xf2f2ee, 0, .9), rt)
    wall('cor_wall', (X0 - 2.6, Y1), (X0 - 2.6, Y0), rt, [], z1=H, m=mat('IV_CorWall', 0xdcd8d0, 0, .7), t=.12)
    for q in range(4):
        wc = node(f'wait_chair{q}', rt, (X0 - 2.2, -2.0 + q * .6, 0), (0, 0, PI / 2))
        rbox(f'wc{q}_seat', (.46, .44, .05), (0, 0, .45), mat('IV_ChairF', 0x3a3e46, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6), wc, .02)
        rbox(f'wc{q}_back', (.44, .04, .4), (0, .21, .7), mat('IV_ChairF', 0x3a3e46, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6), wc, .02)
        for sx in (-1, 1): box(f'wc{q}_leg{sx}', (.03, .4, .44), (sx * .2, 0, .22), M_chrome(), wc)
    sign('iv_wait', ['면접 대기 · 순서대로 호명합니다'], 1.6, .3, (X0 - 2.53, -1.1, 1.7), (255, 255, 255), (20, 40, 90), rt, rot=(0, 0, PI / 2), res=(1000, 190), emit=0)
    box('cor_light', (1.0, .5, .03), (X0 - 1.3, -.5, H - .03), glow('IV_CeilPanel', 0xfffaf2, 8), rt)
    box('credenza', (1.6, .45, .7), (-2.6, Y1 - .3, .35), tm, rt)
    for q in range(4): rbox(f'binder{q}', (.06, .28, .32), (-3.1 + q * .08, Y1 - .3, .86), mat(f'IV_Binder{q}', (0x1a3a7a, 0x2a2a2a, 0x1a3a7a, 0x8a1a1a)[q], 0, .5), rt, .005)
    lights = node('lights', rt)
    for x in (-2.4, 0, 2.4):
        for y in (-1.4, 1.4): box(f'cl{x}{y}', (1.2, .6, .03), (x, y, H - .03), glow('IV_CeilPanel', 0xfffaf2, 8), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(sh, 'clock', 'rotation_euler', [(k, (0, 0, -k * PI / 30)) for k in range(5)])
    clip(dr, 'door', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.8, (0, 0, 1.4)), (3.0, (0, 0, 1.4)), (D_, (0, 0, 0))])
    clip(pages, 'papers', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.4, (0, -1.6, 0)), (1.8, (0, -3.1, 0)), (D_, (0, -3.1, 0))])
    return rt

for f in (banjiha, interview): f.keep_origin = True
ASSETS = {'ka_set_banjiha': banjiha, 'ka_set_interview': interview}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
