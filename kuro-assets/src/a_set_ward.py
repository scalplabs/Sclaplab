"""Walk-in set: Korean hospital six-bed ward with the nurse station outside (ward about 8 x 7 m, corridor 2.6 m).
Six electric beds with rails, blankets and pillows, ceiling-track privacy curtains, IV poles with drip bags, patient monitors with
moving heart traces on two beds, bedside cabinets with water bottles and fruit, guest stools, window wall with blinds, wash basin,
name cards by the door, corridor with nurse station counter, chart rack, medicine cart, wall rail and ceiling lights.
Clips: 'illuminate' (lights on), 'open' (curtain round bed 1 draws back, door slides), 'beat' (monitor traces scroll, drip falls).
Faces -y (window wall).  All names fictional (KURO).  run: python3 a_set_ward.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont
from a_props_hd1 import (node, stick, rbox, text_mesh, M_chrome, M_satin, M_blackgloss, M_blackmatte)
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_props_hd2 import sculpt, E
from a_set_aptunit import wall, window_wall, M_glasw, M_frame, plant

PI = math.pi
H = 2.7
X0, X1, Y0, Y1 = -4.0, 4.0, -3.5, 3.5
CY1 = 6.1
FK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OFF = (.001, .001, .001)

def M_wall(): return mat('WD_Wall', 0xeef2f0, 0, .8)
def M_floor(): return mat('WD_Floor', 0xd8dcd4, 0, .3, ntex='tile_white_nrm.jpg', nstr=.3, coat=.3)
def M_white(): return mat('WD_White', 0xf4f4f2, 0, .35)
def M_steel(): return mat('WD_Steel', 0xc8ccd0, .9, .25)
def M_sheet(): return mat('WD_Sheet', 0xf6f8f8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6)
def M_blanket(): return mat('WD_Blanket', 0x8ab8d8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8)
def M_curtain(): return mat('WD_Curtain', 0xb8d8d0, 0, .9, double=True)

def trace_tex(im, d):
    W, Hh = im.size; d.rectangle([0, 0, W, Hh], fill=(4, 8, 10))
    for row, (col, amp) in enumerate((((60, 255, 90), 1.0), ((80, 200, 255), .5), ((255, 220, 60), .35))):
        y0 = 40 + row * 70; pts = []
        for x in range(0, W, 3):
            ph = (x % 170) / 170
            v = (-30 if .1 < ph < .13 else 18 if .13 < ph < .16 else 0) if row == 0 else math.sin(x / 18) * 12
            pts.append((x, y0 + v * amp))
        d.line(pts, fill=col, width=3)
    d.text((W - 90, 30), '78', font=ImageFont.truetype(FB, 34), fill=(60, 255, 90)); d.text((W - 90, 100), '98', font=ImageFont.truetype(FB, 30), fill=(80, 200, 255))

def curtain_sheet(name, parent, pts, h, n_per_m=14):
    """curtain hanging from a ceiling track polyline pts (x,y) with folds"""
    bm = bmesh.new(); rows = []
    path = []
    for a, b in zip(pts[:-1], pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1]); k = max(2, int(seg * n_per_m))
        for i in range(k): t = i / k; path.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    path.append(pts[-1])
    for j in range(7):
        z = -h * j / 6; row = []
        for i, (x, y) in enumerate(path):
            f = .035 * math.sin(i * 1.4)
            row.append(bm.verts.new((x + f * .5, y + f * .5, z)))
        rows.append(row)
    for j in range(6):
        for i in range(len(path) - 1): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    o = from_bm(name, bm, M_curtain(), parent); shade(o, True, 80); return o

def bed(name, rt, loc, rz, r, monitor=False, drip=None):
    g = node(name, rt, loc, (0, 0, rz))
    rbox(f'{name}_base', (.95, 2.05, .25), (0, 0, .32), M_white(), g, .02)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'{name}_caster{sx}{sy}', .05, .05, (sx * .4, sy * .92, .0), M_blackmatte(), g, 12, rot=(0, PI / 2, 0))
    rbox(f'{name}_head', (.98, .06, .8), (0, .99, .7), mat('WD_HeadBoard', 0xd8e4ec, 0, .4), g, .03)
    rbox(f'{name}_foot', (.98, .06, .55), (0, -1.0, .6), mat('WD_HeadBoard', 0xd8e4ec, 0, .4), g, .03)
    plane_uv(f'{name}_tag', .2, .1, (0, -1.034, .75), mat('WD_BedTag', 0xffffff, 0, .5, tex=_tex('wd_bedtag.jpg', (200, 100), lambda im, d: (d.rectangle([0, 0, 200, 100], fill=(255, 255, 255)), d.text((100, 50), 'KURO', font=ImageFont.truetype(FB, 32), fill=(26, 90, 140), anchor='mm')))), g)
    rbox(f'{name}_mattress', (.88, 1.9, .16), (0, -.02, .53), M_sheet(), g, .05)
    back = node(f'{name}_backrest', g, (0, .2, .61))
    rbox(f'{name}_mat_top', (.88, .75, .1), (0, .37, 0), M_sheet(), back, .04)
    sculpt(f'{name}_pillow', [E((0, .62, .1), 1, (.32, .16, .07))], back, mat('WD_Pillow', 0xfafafa, 0, .9), res=.012)
    back.rotation_euler = (r.uniform(.25, .55), 0, 0)
    sculpt(f'{name}_blanket', [E((0, -.45, .66), 1, (.47, .62, .07)), E((0, .0, .64), 1, (.46, .45, .06))], g, M_blanket(), res=.03)
    for s in (-1, 1):
        rail = node(f'{name}_rail{s}', g, (s * .47, .25, .72))
        for k in range(2): stick(f'{name}_railbar{s}{k}', (0, -.4, k * .12), (0, .4, k * .12), .012, M_steel(), rail, 8)
        for y in (-.4, .4): stick(f'{name}_railpost{s}{y}', (0, y, -.05), (0, y, .14), .012, M_steel(), rail, 8)
    # bedside cabinet + things
    cab = node(f'{name}_cab', g, (.85, .7, 0))
    rbox(f'{name}_cab_m', (.45, .45, .8), (0, 0, .4), M_white(), cab, .02)
    box(f'{name}_cab_drw', (.4, .005, .18), (0, -.226, .65), mat('WD_Gap', 0xb8bcc0, 0, .5), cab)
    lathe(f'{name}_bottle', [(0, 0), (.033, 0), (.035, .17), (.014, .21), (0, .21)], (.1, .05, .8), mat('WD_Water', 0xd8eef8, 0, .05, transm=.8, alpha=.55), cab, 16)
    for k in range(r.randint(1, 3)): sphere(f'{name}_fruit{k}', .04, (-.1 + k * .07, -.05, .84), mat(f'WD_Fruit{k}', [0xd82a2a, 0xf0a020, 0x8ac83a][k], 0, .4), cab, 14, 10)
    rbox(f'{name}_tissue', (.2, .1, .08), (-.08, .12, .84), mat('WD_Tissue', 0xf4f0e8, 0, .6), cab, .01)
    # stool
    st = node(f'{name}_stool', g, (1.0, -.2, 0))
    cyl(f'{name}_stool_seat', .17, .05, (0, 0, .45), mat('WD_Stool', 0x5a7a8a, 0, .5), st, 24)
    stick(f'{name}_stool_post', (0, 0, .03), (0, 0, .45), .02, M_steel(), st, 8)
    cyl(f'{name}_stool_base', .2, .03, (0, 0, 0), M_steel(), st, 24)
    # IV pole
    iv = node(f'{name}_iv', g, (-.6, .8, 0))
    stick(f'{name}_iv_pole', (0, 0, .05), (0, 0, 1.95), .012, M_steel(), iv, 8)
    for i in range(5):
        a = i * 2 * PI / 5; stick(f'{name}_iv_leg{i}', (0, 0, .06), (math.cos(a) * .25, math.sin(a) * .25, .03), .01, M_steel(), iv, 6)
    stick(f'{name}_iv_hook', (-.08, 0, 1.95), (.08, 0, 1.95), .006, M_steel(), iv, 6)
    sculpt(f'{name}_iv_bag', [E((.07, 0, 1.78), 1, (.05, .015, .1))], iv, mat('WD_IVBag', 0xf0f8ff, 0, .05, transm=.8, alpha=.6), res=.004)
    cham = node(f'{name}_drip', iv, (.07, 0, 1.62))
    lathe(f'{name}_chamber', [(0, 0), (.008, 0), (.01, .05), (0, .05)], (0, 0, 0), mat('WD_Chamber', 0xf4f8ff, 0, .05, transm=.9, alpha=.4), cham, 12)
    tube(f'{name}_line', [(.07, 0, 1.62), (.05, -.1, 1.2), (.25, -.3, .85), (.45, -.45, .72)], .0025, mat('WD_Line', 0xf0f4f8, 0, .1, alpha=.7), iv, 6)
    drop = sphere(f'{name}_drop', .004, (0, 0, .045), mat('WD_Drop', 0xe8f4ff, 0, .05, transm=.9, alpha=.5), cham, 8, 6)
    if drip is not None: drip.append(drop)
    if monitor:
        mn = node(f'{name}_mon', g, (-.75, .95, 1.4))
        rbox(f'{name}_mon_body', (.32, .06, .26), (0, 0, 0), mat('WD_MonBody', 0xe8ecee, 0, .4), mn, .02, rot=(0, 0, -.4))
        tr = plane_uv(f'{name}_mon_scr', .28, .2, (0, -.032, 0), mat('WD_Trace', 0xffffff, 0, .2, tex=_tex('wd_trace.jpg', (600, 260), trace_tex), emit_tex=True, emit=0xffffff, emit_s=2), mn, rot=(0, 0, -.4))
        stick(f'{name}_mon_arm', (.05, .04, -.13), (.1, .06, -.5), .012, M_satin(), mn, 8)
    return g

def ward(rt):
    box('floor', (X1 - X0, CY1 - Y0, .04), (0, (Y0 + CY1) / 2, -.02), M_floor(), rt)
    box('ceiling', (X1 - X0, CY1 - Y0, .04), (0, (Y0 + CY1) / 2, H + .02), mat('WD_Ceil', 0xf4f6f4, 0, .9), rt)
    wall('w_left', (X0, Y0), (X0, CY1), rt, z1=H, m=M_wall())
    wall('w_right', (X1, Y0), (X1, CY1), rt, z1=H, m=M_wall())
    wall('w_corr', (X0, Y1), (X1, Y1), rt, [(2.9, 4.4, 0, 2.2)], z1=H, m=M_wall())
    wall('w_back', (X0, CY1), (X1, CY1), rt, z1=H, m=M_wall())
    box('w_front_low', (X1 - X0, .12, .8), (0, Y0, .4), M_wall(), rt)
    box('w_front_top', (X1 - X0, .12, .3), (0, Y0, H - .15), M_wall(), rt)
    window_wall(rt, X0 + .06, X1 - .06, Y0, .82, H - .32, 4, 'win')
    plane_uv('outside', 24, 8, (0, Y0 - 8, 3), mat('WD_Outside', 0xffffff, 0, 1, tex=_tex('wd_out.jpg', (1500, 500), lambda im, d: ([d.line([(0, y), (1500, y)], fill=(int(170 + 50 * y / 500), int(205 + 30 * y / 500), int(235 + 10 * y / 500))) for y in range(500)], [d.rectangle([x, 500 - h, x + 90, 500], fill=(150, 160, 170)) for x, h in zip(range(0, 1500, 110), [180, 260, 220, 300, 160, 240, 280, 200, 320, 190, 250, 230, 210, 270])])), emit_tex=True, emit=0xffffff, emit_s=1.0), rt)
    box('wall_rail', (.04, Y1 - Y0 - .2, .12), (X0 + .08, 0, .9), M_steel(), rt)
    for k, (x, y) in enumerate(((-2.6, -1.5), (-2.6, 1.2), (0, -1.5), (0, 1.2), (2.6, -1.5), (2.6, 1.2))):
        pass
    # beds: three per side along x walls, heads to the side walls
    r = random.Random(5); drips = []
    beds_xy = [(-2.75, -2.0), (-2.75, .1), (-2.75, 2.2), (2.75, -2.0), (2.75, .1), (2.75, 2.2)]
    bg = []
    for k, (x, y) in enumerate(beds_xy):
        rz = PI / 2 if x < 0 else -PI / 2
        bg.append(bed(f'bed{k}', rt, (x, y, 0), rz, r, monitor=(k in (0, 4)), drip=drips))
        # ceiling track per bed (U shape) + curtain
        side = -1 if x < 0 else 1
        xa, xb = x - side * 1.15, x + side * .95
        trk = [(xb, y - .95), (xa, y - .95), (xa, y + .95), (xb, y + .95)]
        for a, b in zip(trk[:-1], trk[1:]): stick(f'track{k}{a[0]:.1f}{a[1]:.1f}', (a[0], a[1], H - .05), (b[0], b[1], H - .05), .015, M_satin(), rt, 6)
        cg = node(f'curtain{k}', rt, (0, 0, H - .08))
        if k == 1:
            curtain_sheet(f'curtain_m{k}', cg, trk, 2.0)
        else:
            curtain_sheet(f'curtain_m{k}', cg, [(xb, y + .95), (xb - side * .5, y + .95)] if k % 2 else [(xb, y - .95), (xb - side * .45, y - .95)], 2.0)
        plane_uv(f'namecard{k}', .25, .08, (x + side * 1.0 - side * 2.0 if False else (x - side * .1), Y1 - .066, 1.5), mat('WD_Namecard', 0xffffff, 0, .5), rt, rot=(0, 0, PI)) if False else None
        lamp = node(f'reading_lamp{k}', rt, (x + side * 1.3, y, 1.6))
        rbox(f'rl_m{k}', (.06, .3, .06), (0, 0, 0), M_white(), lamp, .01)
    # wash basin + door side
    rbox('basin_cab', (.6, .45, .8), (X0 + 1.8, Y1 - .3, .4), M_white(), rt, .01)
    lathe('basin', [(0, -.1), (.2, -.1), (.22, 0), (0, 0)], (X0 + 1.8, Y1 - .32, .82), mat('WD_Porc', 0xfafafa, 0, .15, coat=.5), rt, 24, close_top=False)
    box('mirror', (.5, .01, .6), (X0 + 1.8, Y1 - .07, 1.4), mat('WD_Mirror', 0xe0e4e8, 1, .03), rt)
    rbox('sanitizer', (.08, .06, .18), (X0 + 2.3, Y1 - .09, 1.3), M_white(), rt, .01)
    plane_uv('ward_sign', .6, .25, (X1 - .35, Y1 + .066, 2.4), mat('WD_WardSign', 0xffffff, 0, .4, tex=_tex('wd_sign.jpg', (600, 250), lambda im, d: (d.rectangle([0, 0, 600, 250], fill=(26, 110, 140)), d.text((300, 80), '702호', font=ImageFont.truetype(FK, 80), fill=(255, 255, 255), anchor='mm'), d.text((300, 190), '김○○  이○○  박○○', font=ImageFont.truetype(FK, 40), fill=(255, 255, 255), anchor='mm')))), rt, rot=(0, 0, PI))
    door = node('door', rt, (X0 + 3.65, Y1 + .09, 0))
    rbox('door_leaf', (1.5, .04, 2.18), (0, 0, 1.09), mat('WD_Door', 0xd8e4ec, 0, .4), door, .006)
    box('door_win', (.3, .045, .8), (.45, 0, 1.4), M_glasw(), door)
    stick('door_handle', (-.6, -.04, .8), (-.6, -.04, 1.2), .012, M_satin(), door, 8)
    # corridor: nurse station
    ns = node('nurse_station', rt, (-1.0, 5.2, 0))
    rbox('ns_counter', (3.2, .5, 1.1), (0, -.1, .55), M_white(), ns, .01)
    rbox('ns_top', (3.3, .58, .04), (0, -.1, 1.12), mat('WD_NsTop', 0x9ab8c8, 0, .3, coat=.3), ns, .006)
    rbox('ns_desk', (3.2, .7, .03), (0, .5, .75), M_white(), ns, .006)
    for k in range(2):
        rbox(f'ns_mon{k}', (.55, .03, .33), (-.8 + k * 1.6, .35, 1.1), M_blackgloss(), ns, .008)
        plane_uv(f'ns_scr{k}', .52, .3, (-.8 + k * 1.6, .367, 1.1), mat('WD_NsScr', 0xffffff, 0, .2, tex=_tex('wd_ns.jpg', (640, 360), lambda im, d: (d.rectangle([0, 0, 640, 360], fill=(236, 244, 246)), d.rectangle([0, 0, 640, 40], fill=(26, 110, 140)), d.text((20, 20), 'KURO HOSPITAL  WARD 7', font=ImageFont.truetype(FB, 20), fill=(255, 255, 255), anchor='lm'), [d.rectangle([20, 60 + i * 34, 620, 86 + i * 34], fill=(255, 255, 255), outline=(200, 210, 215)) for i in range(8)])), emit_tex=True, emit=0xffffff, emit_s=1.2), ns, rot=(0, 0, PI))
    plane_uv('ns_sign', 1.2, .25, (0, -.37, 1.35), mat('WD_NsSign', 0xffffff, 0, .4, tex=_tex('wd_nssign.jpg', (600, 125), lambda im, d: (d.rectangle([0, 0, 600, 125], fill=(26, 110, 140)), d.text((300, 62), '간호사실  NURSE', font=ImageFont.truetype(FK, 56), fill=(255, 255, 255), anchor='mm')))), ns)
    for k in range(6): rbox(f'chart{k}', (.04, .26, .34), (1.4, .3 + k * .0, .95 + k * .0) if False else (1.75, .2 + k * .06, 1.3), mat(f'WD_Chart{k % 3}', [0x2a5ac8, 0xc82a2a, 0x3a8a4a][k % 3], 0, .5), ns, .004)
    cart = node('med_cart', rt, (2.6, 5.0, 0))
    rbox('cart_body', (.6, .45, .85), (0, 0, .5), mat('WD_Cart', 0xf2f2ee, 0, .4), cart, .02)
    for k in range(4): box(f'cart_drw{k}', (.56, .005, .16), (0, -.226, .25 + k * .18), mat(f'WD_CartDrw{k}', [0x2a8ad8, 0x3ab84a, 0xf0c020, 0xd84a4a][k], 0, .4), cart)
    rbox('cart_top', (.62, .47, .03), (0, 0, .94), M_steel(), cart, .004)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'cart_c{sx}{sy}', .04, .04, (sx * .25, sy * .18, .04), M_blackmatte(), cart, 12, rot=(0, PI / 2, 0))
    box('corr_rail', (X1 - X0 - .2, .04, .12), (0, CY1 - .08, .9), M_steel(), rt)
    # lights
    lights = node('lights', rt)
    lm = mat('WD_Panel', 0xf6faff, 0, .2, emit=0xf0f6ff, emit_s=6)
    for k, (x, y) in enumerate(((-2.0, -2.3), (2.0, -2.3), (-2.0, .1), (2.0, .1), (-2.0, 2.4), (2.0, 2.4), (-2.6, 4.8), (0, 4.8), (2.6, 4.8))):
        rbox(f'pf{k}', (.62, .62, .03), (x if abs(x) != 2.0 else x * .5, y, H - .02), M_satin(), rt, .004)
        box(f'pl{k}', (.58, .58, .01), (x if abs(x) != 2.0 else x * .5, y, H - .04), lm, lights)
    D = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D, (1, 1, 1))])
    cg = bpy.data.objects['curtain1']
    clip(cg, 'open', 'scale', [(0, (1, 1, 1)), (.5, (1, 1, 1)), (1.6, (1, .25, 1)), (D, (1, .25, 1))])
    clip(cg, 'open', 'location', [(0, (0, 0, H - .08)), (.5, (0, 0, H - .08)), (1.6, (0, -.65 * 1.0 + .1 * 0 + 0.0 + .0 + (-.0), H - .08)), (D, (0, -.65, H - .08))])
    clip(door, 'open', 'location', [(0, (X0 + 3.65, Y1 + .09, 0)), (.6, (X0 + 3.65, Y1 + .09, 0)), (1.6, (X0 + 5.05, Y1 + .12, 0)), (D, (X0 + 5.05, Y1 + .12, 0))])
    for k, dp in enumerate(drips):
        t0 = (k * .3) % 1.0
        clip(dp, 'beat', 'location', [(0, (0, 0, .045)), (t0, (0, 0, .045)), (t0 + .35, (0, 0, .005)), (t0 + .36, (0, 0, .045)), (D, (0, 0, .045))])
    for k in (0, 4):
        o = bpy.data.objects[f'bed{k}_mon']
        clip(o, 'beat', 'scale', [(t, (1, 1, 1 + .01 * (1 if (t * 1.3) % 1 < .1 else 0))) for t in [i * .1 for i in range(41)]])

ward.keep_origin = True
ASSETS = {'ka_set_ward': ward}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
