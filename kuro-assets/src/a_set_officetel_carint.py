"""Walk-in sets: officetel studio and car interior (for in-car dialogue scenes).
ka_set_officetel: one-room officetel (about 6 x 4 m): a loft-style bed by a large window with a night view, a built-in
  kitchenette with induction hob, a mini fridge, a range hood and a sink, a washing machine under the counter, a desk with a
  monitor and gaming chair, a clothes rail, a full-length mirror, a wall-mounted air conditioner, a shoe cabinet by the door
  with a digital lock, and LED strip light.  Clips: 'illuminate', 'open' (front door), 'blink' (digital lock and AC LEDs).
ka_set_car_interior: sedan cabin cut away for filming: front and rear seats with headrests and belts, a dashboard with a
  wide screen and gauges, a steering wheel, gear selector, centre console with cup holders, doors with windows, a rear-view
  mirror with an air freshener, roof lining and dome light, and a city-light backdrop outside on rollers.  Clips: 'drive'
  (outside lights slide past, wheel and freshener sway), 'illuminate' (dash and dome light on).
All names fictional (KURO).  run: python3 a_set_officetel_carint.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, plant
from a_set_river_alley import skyline_png

PI = math.pi
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def glow(name, col, s=8): return mat(name, col, 0, .2, emit=col, emit_s=s)
def M_white(): return mat('OC_White', 0xf2f2ee, 0, .35)

def officetel(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2, 2, 2.6
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('OC_Floor', 0xffffff, 0, .4, tex='wood_pine_col.jpg', coat=.3), rt), 1.2)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('OC_Ceil', 0xf4f4f0, 0, .9), rt)
    wm = mat('OC_Wall', 0xf0ede6, 0, .8)
    wall('w_left', (X0, Y0), (X0, Y1), rt, [(.4, 1.3, 0, 2.1)], z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.12)
    window_wall(rt, X0 + .06, X1 - .06, Y1, .45, H - .05, 3, 'window')
    box('win_sill', (X1 - X0, .1, .45), (0, Y1 - .05, .225), wm, rt)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    plane_uv('view_sky', 60, 30, (0, 40, 8), mat('OC_ViewSky', 0xffffff, 0, 1, tex=_tex('oc_sky.jpg', (512, 256), lambda im, d: [d.line([(0, y), (512, y)], fill=(int(20 + 50 * y / 256), int(24 + 50 * y / 256), int(60 + 70 * y / 256))) for y in range(256)] and None), emit_tex=True, emit=0xffffff, emit_s=.8), rt, rot=(0, 0, PI))
    plane_uv('view_city', 60, 12, (0, 38, -2), mat('OC_ViewCity', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.4, double=True), rt, rot=(0, 0, PI))
    # bed by the window
    rbox('bed_frame', (1.5, 2.0, .35), (X1 - .85, Y1 - 1.15, .175), mat('OC_BedFrame', 0xffffff, 0, .5, tex='wood_walnut_col.jpg'), rt, .01)
    rbox('mattress', (1.44, 1.94, .2), (X1 - .85, Y1 - 1.15, .45), mat('OC_Mattress', 0xf4f4f0, 0, .9), rt, .05)
    sculpt('duvet', [E((X1 - .85, Y1 - 1.45, .58), 1, (.72, .65, .08)), E((X1 - .85, Y1 - .9, .56), 1, (.7, .35, .06))], rt, mat('OC_Duvet', 0xd8dde4, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), res=.025)
    for s in (-1, 1): sculpt(f'pillow{s}', [E((X1 - .85 + s * .35, Y1 - .35, .6), 1, (.3, .15, .07))], rt, mat('OC_Pillow', 0xfafaf8, 0, .9), res=.012)
    rbox('nightstand', (.4, .4, .5), (X1 - .2 - 1.55, Y1 - .35, .25), M_white(), rt, .01)
    lathe('lamp', [(0, 0), (.08, 0), (.02, .03), (.015, .3), (.12, .32), (.1, .45), (0, .45)], (X1 - 1.75, Y1 - .35, .5), mat('OC_Lamp', 0xf4ecd8, 0, .4, emit=0xffd8a0, emit_s=.8), rt, 20)
    # kitchenette on the front wall
    kx = -.8
    rbox('k_base', (2.2, .6, .86), (kx, Y0 + .32, .43), M_white(), rt, .01)
    rbox('k_top', (2.24, .64, .04), (kx, Y0 + .33, .88), mat('OC_Top', 0x2a2a2c, 0, .2, coat=.6), rt, .01)
    for k in range(3): box(f'k_door{k}', (.7, .005, .78), (kx - .73 + k * .73, Y0 + .625, .42), mat('OC_Gap', 0xd0d0cc, 0, .5), rt)
    rbox('hob', (.55, .5, .01), (kx + .6, Y0 + .33, .905), M_blackgloss(), rt, .005)
    for k in range(2): torus(f'hob_ring{k}', .1, .004, (kx + .45 + k * .3, Y0 + .33, .912), glow('OC_HobRing', 0xff3a1a, 2), rt, 24, 4)
    box('sink', (.5, .4, .14), (kx - .5, Y0 + .33, .84), mat('OC_Sink', 0xc8ccd0, .9, .25), rt)
    tube('tap', [(kx - .5, Y0 + .12, .9), (kx - .5, Y0 + .12, 1.15), (kx - .5, Y0 + .3, 1.15)], .012, M_chrome(), rt, 8)
    rbox('upper_cab', (2.2, .35, .7), (kx, Y0 + .19, 1.95), M_white(), rt, .01)
    rbox('hood', (.6, .4, .12), (kx + .6, Y0 + .2, 1.55), mat('OC_Hood', 0xc8ccd0, .9, .25), rt, .01)
    rbox('mini_fridge', (.55, .6, .85), (kx - 1.45, Y0 + .32, .425), mat('OC_Fridge', 0xd8dcdf, .3, .3), rt, .02)
    rbox('microwave', (.45, .35, .26), (kx - 1.45, Y0 + .3, 1.0), M_blackgloss(), rt, .02)
    cyl('washer_door', .18, .02, (kx - .73, Y0 + .63, .42), mat('OC_WDoor', 0xc8d8e0, .2, .05, transm=.6, alpha=.6), rt, 24, rot=(PI / 2, 0, 0))
    # desk zone on the right wall
    rbox('desk', (.6, 1.3, .04), (X1 - .35, -.7, .74), mat('OC_Desk', 0xffffff, 0, .4, tex='wood_walnut_col.jpg'), rt, .01)
    for sy in (-1, 1): box(f'desk_leg{sy}', (.55, .04, .72), (X1 - .35, -.7 + sy * .6, .36), M_blackmatte(), rt)
    rbox('monitor', (.05, .65, .38), (X1 - .2, -.7, 1.08), M_blackgloss(), rt, .01)
    plane_uv('monitor_scr', .6, .34, (X1 - .228, -.7, 1.08), mat('OC_MonScr', 0xffffff, 0, .2, tex=_tex('oc_mon.jpg', (600, 340), lambda im, d: (d.rectangle([0, 0, 600, 340], fill=(20, 24, 40)), d.text((300, 170), 'KURO', font=ImageFont.truetype(FB, 80), fill=(120, 160, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.5), rt, rot=(0, 0, -PI / 2))
    rbox('keyboard', (.15, .42, .02), (X1 - .45, -.7, .77), M_blackmatte(), rt, .005)
    gc = node('gaming_chair', rt, (X1 - 1.0, -.7, 0), (0, 0, -PI / 2))
    gm = mat('OC_GChair', 0x1a1a1c, 0, .4, coat=.3)
    rbox('gc_seat', (.52, .5, .12), (0, 0, .5), gm, gc, .04, 3)
    rbox('gc_back', (.52, .12, .85), (0, .26, 1.0), gm, gc, .05, 3, rot=(-.12, 0, 0))
    for s in (-1, 1): box(f'gc_stripe{s}', (.06, .125, .8), (s * .18, .262, 1.0), mat('OC_GStripe', 0xd82a3a, 0, .4), gc, rot=(-.12, 0, 0))
    cyl('gc_post', .03, .4, (0, 0, .06), M_chrome(), gc, 10)
    for k in range(5):
        a = k * 2 * PI / 5; stick(f'gc_leg{k}', (0, 0, .07), (math.cos(a) * .3, math.sin(a) * .3, .04), .015, M_blackmatte(), gc, 6)
    # clothes rail + mirror + AC + shoe cabinet + door
    rail = node('rail', rt, (X0 + .35, .9, 0))
    for sy in (-1, 1): stick(f'rail_post{sy}', (0, sy * .5, 0), (0, sy * .5, 1.6), .015, M_satin(), rail, 8)
    stick('rail_bar', (0, -.5, 1.6), (0, .5, 1.6), .015, M_satin(), rail, 8)
    for k in range(6):
        col = [0x2a2a2e, 0xe8e4dc, 0x4a6a9a, 0x8a3a3a, 0xc8b890, 0x3a5a3a][k]
        sculpt(f'garment{k}', [E((0, -.4 + k * .16, 1.2), 1, (.2, .05, .36))], rail, mat(f'OC_Garment{k}', col, 0, .85), res=.015)
    rbox('mirror_frame', (.04, .5, 1.6), (X0 + .08, -1.4, .9), M_blackmatte(), rt, .01)
    plane_uv('mirror', .44, 1.52, (X0 + .104, -1.4, .9), mat('OC_Mirror', 0xe8eef2, 1, .02), rt, rot=(0, 0, PI / 2))
    rbox('ac_unit', (.22, .9, .3), (X1 - .17, .9, 2.3), M_white(), rt, .04)
    blink = node('blink', rt)
    sphere('ac_led', .008, (X1 - .28, .6, 2.2), glow('OC_AcLED', 0x40e0ff, 8), blink, 8, 6)
    rbox('shoe_cabinet', (.35, .8, 1.0), (X0 + .22, -.3, .5), M_white(), rt, .01)
    door = node('door', rt, (X0, Y0 + .4, 0))
    rbox('door_leaf', (.05, .9, 2.08), (0, .45, 1.04), mat('OC_Door', 0x5a5e62, .4, .4), door, .01)
    rbox('door_lock', (.04, .08, .22), (.04, .8, 1.05), M_blackgloss(), door, .01)
    sphere('lock_led', .006, (.065, .8, 1.12), glow('OC_LockLED', 0x40ff80, 8), blink, 8, 6)
    strip = node('led_strip', rt)
    box('strip', (X1 - X0 - .2, .02, .01), (0, Y0 + .02, 1.59), glow('OC_Strip', 0xffc890, 8), strip)
    lights = node('lights', rt)
    cyl('ceil_light', .25, .04, (0, 0, H - .03), glow('OC_Ceil', 0xfff4e4, 6), lights, 32)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(strip, 'illuminate', 'scale', [(0, OFF), (.8, OFF), (.85, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(door, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (0, 0, 1.3)), (D_, (0, 0, 1.3))])
    clip(blink, 'blink', 'scale', [(t, (1, 1, 1) if int(t * 2) % 2 == 0 else OFF) for t in [i * .25 for i in range(17)]])

# ================================================================ car interior
def seat(name, parent, loc, w=.55):
    g = node(name, parent, loc)
    sm = mat('CA_Seat', 0x2a2420, 0, .45, coat=.2, ntex='fabric_gray_nrm.jpg', nstr=.5)
    rbox(f'{name}_cush', (w, .55, .14), (0, 0, .3), sm, g, .05, 3, rot=(.08, 0, 0))
    rbox(f'{name}_back', (w, .14, .7), (0, .3, .72), sm, g, .06, 3, rot=(-.22, 0, 0))
    rbox(f'{name}_head', (w * .5, .1, .2), (0, .42, 1.18), sm, g, .04, 3, rot=(-.15, 0, 0))
    for s in (-1, 1): stick(f'{name}_hpost{s}', (s * .08, .4, 1.05), (s * .08, .41, 1.1), .008, M_chrome(), g, 6)
    for s in (-1, 1): rbox(f'{name}_bolster{s}', (.08, .5, .5), (s * (w / 2 - .02), .26, .7), sm, g, .04, 3, rot=(-.22, 0, 0))
    return g

def car_interior(rt):
    # cabin axis: y forward(-y = front), x lateral; floor z=0.3 (car body) -- the cabin is cut away on the right side (+x)
    body = mat('CA_Body', 0x1a1a1c, .3, .4)
    trim = mat('CA_Trim', 0x2a2a2c, 0, .6)
    lining = mat('CA_Lining', 0xd8d4cc, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8)
    box('cabin_floor', (1.6, 3.0, .05), (0, 0, .3), mat('CA_Carpet', 0x1e1e20, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), rt)
    box('roof', (1.5, 2.1, .04), (0, .2, 1.55), lining, rt)
    dome = node('dome', rt)
    rbox('dome_light', (.25, .12, .02), (0, -.3, 1.53), glow('CA_Dome', 0xfff0d8, 10), dome, .01)
    # left side wall with windows (camera usually on the right/outside)
    box('door_l_lower', (.08, 2.6, .55), (-.78, .05, .6), trim, rt)
    for k, (y0, y1) in enumerate(((-1.0, .1), (.2, 1.1))):
        box(f'win_l{k}', (.02, y1 - y0, .5), (-.8, (y0 + y1) / 2, 1.15), mat('CA_Win', 0x40505a, .1, .03, transm=.6, alpha=.35), rt)
    for y in (-1.05, .15, 1.15): box(f'pillar_l{y}', (.08, .1, .6), (-.78, y, 1.2), body, rt)
    box('door_l_rail', (.08, 2.3, .05), (-.78, .05, .9), trim, rt)
    rbox('armrest_l', (.1, .5, .06), (-.72, -.4, .78), trim, rt, .02)
    rbox('armrest_l2', (.1, .5, .06), (-.72, .7, .78), trim, rt, .02)
    # windshield + rear glass + roof pillars
    box('windshield', (1.5, .02, .7), (0, -1.15, 1.18), mat('CA_Wind', 0x40505a, .1, .03, transm=.7, alpha=.25), rt, rot=(-.95, 0, 0))
    box('rear_glass', (1.4, .02, .6), (0, 1.35, 1.2), mat('CA_Wind', 0x40505a, .1, .03, transm=.7, alpha=.25), rt, rot=(.9, 0, 0))
    # dashboard
    uv_box(rbox('dash', (1.55, .6, .35), (0, -1.0, .85), trim, rt, .08, 3), 1)
    rbox('dash_top', (1.55, .4, .06), (0, -1.05, 1.04), mat('CA_DashTop', 0x1a1a1c, 0, .7), rt, .03)
    dash_lit = node('dash_lit', rt)
    rbox('dash_screen', (.6, .03, .2), (0, -.73, 1.0), M_blackgloss(), rt, .01, rot=(-.3, 0, 0))
    plane_uv('dash_scr_img', .56, .17, (0, -.71, 1.0), mat('CA_DashScr', 0xffffff, 0, .2, tex=_tex('ca_dash.jpg', (560, 170), lambda im, d: (d.rectangle([0, 0, 560, 170], fill=(10, 14, 24)), d.rectangle([10, 10, 330, 160], fill=(30, 50, 80)), d.line([(20, 140), (120, 90), (220, 100), (320, 30)], fill=(80, 200, 255), width=6), d.text((450, 60), '11:42', font=ImageFont.truetype(FB, 42), fill=(255, 255, 255), anchor='mm'), d.text((450, 120), 'KURO FM', font=ImageFont.truetype(FB, 26), fill=(150, 200, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.5), dash_lit, rot=(-.3, 0, PI))
    plane_uv('gauge', .32, .12, (-.42, -.72, .98), mat('CA_Gauge', 0xffffff, 0, .2, tex=_tex('ca_gauge.jpg', (320, 120), lambda im, d: (d.rectangle([0, 0, 320, 120], fill=(8, 8, 12)), d.ellipse([20, 10, 120, 110], outline=(200, 220, 255), width=4), d.ellipse([200, 10, 300, 110], outline=(200, 220, 255), width=4), d.text((70, 60), '60', font=ImageFont.truetype(FB, 30), fill=(255, 255, 255), anchor='mm'), d.text((250, 60), 'D', font=ImageFont.truetype(FB, 30), fill=(255, 255, 255), anchor='mm'))), emit_tex=True, emit=0xffffff, emit_s=1.5), dash_lit, rot=(-.2, 0, PI))
    for s in (-1, 1): rbox(f'vent{s}', (.12, .02, .05), (s * .55, -.72, .92), M_satin(), rt, .01)
    wheel = node('steer', rt, (-.4, -.65, .95), (-1.15, 0, 0))
    torus('wheel_rim', .18, .02, (0, 0, 0), mat('CA_Wheel', 0x1a1a1c, 0, .5), wheel, 40, 8)
    for k in range(3):
        a = PI / 2 + k * 2 * PI / 3 + (PI if k == 0 else 0) * 0
        stick(f'wheel_spoke{k}', (0, 0, 0), (math.cos(a + PI / 6) * .17, math.sin(a + PI / 6) * .17, 0), .02, trim, wheel, 6)
    cyl('wheel_hub', .06, .05, (0, 0, -.02), trim, wheel, 20)
    stick('steer_col', (-.4, -.75, .85), (-.4, -.9, .75), .035, trim, rt, 10)
    # console
    rbox('console', (.28, .9, .3), (0, -.3, .5), trim, rt, .04)
    rbox('gear', (.05, .05, .12), (0, -.45, .7), M_satin(), rt, .02)
    for k in range(2): cyl(f'cup{k}', .04, .06, (-.06 + k * .12, -.15, .62), M_blackmatte(), rt, 16)
    lathe('coffee_cup', [(0, 0), (.035, 0), (.042, .13), (0, .13)], (.06, -.15, .6), mat('CA_Cup', 0xf4f0e8, 0, .5), rt, 16)
    seat('seat_fl', rt, (-.4, -.15, .3))
    seat('seat_fr', rt, (.4, -.15, .3))
    seat('seat_rear', rt, (0, .9, .3), 1.35)
    for k, x in enumerate((-.6, .6)):
        tube(f'belt{k}', [(x - .15 * (1 if x < 0 else -1), .15, 1.35), (x, -.05, .9), (x + .2 * (1 if x < 0 else -1), -.1, .45)], .012, mat('CA_Belt', 0x2a2a2c, 0, .7), rt, 4)
    mirror = node('rv_mirror', rt, (0, -.95, 1.45))
    stick('rv_stem', (0, 0, .08), (0, 0, 0), .01, trim, mirror, 6)
    rbox('rv_body', (.26, .04, .07), (0, 0, -.02), trim, mirror, .02)
    plane_uv('rv_glass', .24, .055, (0, .022, -.02), mat('CA_Mirror', 0xe8eef2, 1, .02), mirror, rot=(0, 0, PI))
    fresh = node('freshener', mirror, (0, 0, -.06))
    stick('fresh_string', (0, 0, 0), (0, 0, -.1), .002, mat('CA_String', 0xf4f4f0, 0, .7), fresh, 4)
    sculpt('fresh_tree', [E((0, 0, -.16), 1, (.035, .004, .055))], fresh, mat('CA_Fresh', 0x3ab84a, 0, .5), res=.004)
    # outside: moving light strip backdrop
    city = node('outside', rt)
    sky_png = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky_png)
    for k in range(3):
        plane_uv(f'out_l{k}', 30, 8, (-6, -30 + k * 30, 2.5), mat('CA_Out', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.4, double=True), city, rot=(0, 0, PI / 2))
        plane_uv(f'out_f{k}', 30, 8, (-30 + k * 30, -12, 2.5), mat('CA_Out', 0xffffff, 0, 1, tex='ra_skyline.png', tex_alpha=True, emit_tex=True, emit=0xffffff, emit_s=1.4, double=True), city, rot=(0, 0, PI))
    lamps = node('street_lamps', rt)
    for k in range(10): sphere(f'slamp{k}', .15, (-3.5, -20 + k * 5, 4.5), glow('CA_SLamp', 0xffc070, 30), lamps, 10, 6)
    box('road', (8, 60, .02), (-3, 0, 0), mat('CA_Road', 0x1a1a1c, 0, .7, tex='asphalt_col.jpg'), rt)
    D_ = 4.0
    clip(lamps, 'drive', 'location', [(0, (0, 0, 0)), (D_, (0, 20, 0))], linear=True)
    clip(city, 'drive', 'location', [(0, (0, 0, 0)), (D_, (0, 4, 0))], linear=True)
    clip(wheel, 'drive', 'rotation_euler', [(t, (-1.15, 0, .08 * math.sin(t * 1.5))) for t in [i * .5 for i in range(9)]])
    clip(fresh, 'drive', 'rotation_euler', [(t, (.25 * math.sin(t * 3.0), .15 * math.cos(t * 2.3), 0)) for t in [i * .125 for i in range(33)]])
    clip(dome, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(dash_lit, 'illuminate', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])

officetel.keep_origin = True
car_interior.keep_origin = True
ASSETS = {'ka_set_officetel': officetel, 'ka_set_car_interior': car_interior}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
