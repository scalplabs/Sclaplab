"""Walk-in sets: a penthouse kitchen and a two-person university dorm room.
ka_set_luxury_kitchen: KURO penthouse kitchen (about 8 x 6 m): a long marble island with a waterfall edge, an induction
  hob, a sink with a tall faucet and four bar stools, a wall of handleless tall cabinets with a built-in fridge, double
  ovens, a coffee machine and a backlit glass wine fridge, a marble splashback, open shelves with dishes, a range hood,
  linear pendant lights, a fruit bowl and a wine glass, and a full-height window with the night city.
  Clips: 'illuminate', 'fridge' (fridge door opens and its light comes on), 'hob' (cooking zone glows).
ka_set_dorm_room: KURO 대학교 기숙사 2인실 (about 4 x 5.5 m): two loft-style single beds with desks below, desk lamps,
  laptops, a monitor, books and a mug, two wardrobes, a small fridge, a shoe rack by the door, a window with blinds and
  a campus view, a laundry rack, posters, string lights and a floor rug.  Clips: 'illuminate', 'lamps' (desk lamps on),
  'blinds' (blinds rise).
All names fictional (KURO).  run: python3 a_set_kitchen_dorm.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)

def M_marble(): return mat('LK_Marble', 0xffffff, 0, .12, tex='marble_white_col.jpg' if os.path.exists(os.path.join(TEX, 'marble_white_col.jpg')) else None, coat=.8)

def luxury_kitchen(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.0
    box('floor', (8, 6, .04), (0, 0, -.02), mat('LK_Floor', 0xffffff, 0, .3, tex='wood_oak_col.jpg', coat=.4), rt)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('LK_Ceil', 0xf4f2ee, 0, .8), rt)
    wm = mat('LK_Wall', 0xe8e4dc, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.5, 1.5, 0, 2.3)], z1=H, m=wm, t=.12)
    # window wall +x
    box('win_glass', (.03, 6, H), (X1, 0, H / 2), mat('LK_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.1), rt)
    for y in (-2, 0, 2): box(f'win_mull{y}', (.06, .05, H), (X1, y, H / 2), M_blackmatte(), rt)
    sky = os.path.join(TEX, 'ra_skyline.png'); skyline_png(sky)
    plane_uv('city', 40, 14, (X1 + 12, 0, 4), mat('LK_City', 0xffffff, 0, .9, tex='ra_skyline.png', emit_tex=True, emit_s=1.4, tex_alpha=True, double=True), rt, rot=(0, 0, -PI / 2))
    box('night_sky', (.1, 80, 40), (X1 + 30, 0, 10), mat('LK_Sky', 0x0a1020, 0, 1, emit=0x0a1428, emit_s=1.0), rt)
    cab = mat('LK_Cab', 0x2a2c30, 0, .35, coat=.3)
    # tall cabinet wall along back
    tw = node('tallwall', rt, (-.4, Y1 - .35, 0))
    for k in range(8):
        x = -2.8 + k * .75
        if k in (2, 3): continue
        rbox(f'tall{k}', (.74, .6, 2.6), (x, 0, 1.3), cab, tw, .005)
        box(f'tall_gap{k}', (.005, .61, 2.6), (x + .37, 0, 1.3), M_blackmatte(), tw)
    # fridge (k=2,3 slots) with door
    fr = node('fridge', tw, (-1.65, 0, 0))
    box('fr_inner', (1.48, .5, 2.4), (.0, .03, 1.3), mat('LK_FrInner', 0xf4f6f8, 0, .4), fr)
    for z in (.7, 1.2, 1.7): box(f'fr_shelf{z}', (1.4, .45, .01), (0, .03, z), mat('LK_FrGlass', 0xe8f0f4, 0, .05, alpha=.4), fr)
    for q in range(6): rbox(f'fr_item{q}', (.15, .15, .22), (-.5 + q * .2, .0, .82 + (q % 3) * .5), mat(f'LK_Item{q % 3}', (0xe84a2a, 0x2aa858, 0xf4e8c0)[q % 3], 0, .4), fr, .02)
    frl = node('fr_light', fr); box('fr_led', (1.3, .02, .02), (0, -.1, 2.45), glow('LK_FrLED', 0xf4fbff, 20), frl); frl.scale = OFF
    frd = node('fr_door', fr, (-.74, -.31, 0))
    rbox('fr_door_slab', (1.48, .04, 2.6), (.74, 0, 1.3), cab, frd, .005)
    # ovens + coffee machine in tall unit k=4
    ov = node('ovens', tw, (.2, -.31, 0))
    for q, z in enumerate((1.0, 1.6)):
        rbox(f'oven{q}', (.6, .02, .55), (0, 0, z), M_blackgloss(), ov, .01)
        box(f'oven{q}_bar', (.5, .03, .02), (0, -.02, z + .23), M_satin(), ov)
        sign(f'lk_oven_disp{q}', ['180°'], .12, .04, (0, -.012, z + .2), (8, 8, 10), (255, 160, 60), ov, res=(240, 80), emit=2)
    rbox('coffee', (.55, .02, .4), (.75, 0, 1.3), M_blackgloss(), ov, .01)
    box('coffee_spout', (.1, .1, .05), (.75, -.05, 1.25), M_chrome(), ov)
    # wine fridge k=7 replaced by glass
    wf = node('winefridge', tw, (2.45, -.31, 0))
    box('wf_glass', (.72, .02, 1.8), (0, 0, 1.0), mat('LK_WfGlass', 0x2a3a44, .1, .05, transm=.8, alpha=.35), wf)
    wl = node('wf_light', wf)
    box('wf_back', (.7, .02, 1.75), (0, .5, 1.0), glow('LK_WfGlow', 0xffb070, 1.6), wl)
    for r in range(8):
        for c in range(4): cyl(f'wf_b{r}{c}', .035, .3, (-.25 + c * .17, .2, .25 + r * .22), mat(f'LK_Wine{(r + c) % 3}', (0x3a0a14, 0x1a2a14, 0xd8c890)[(r + c) % 3], 0, .1), wf, 10, rot=(PI / 2, 0, 0))
    # island
    isl = node('island', rt, (-.3, -.3, 0))
    mm = M_marble()
    box('isl_top', (3.6, 1.1, .06), (0, 0, .93), mm, isl)
    for sx in (-1, 1): box(f'isl_fall{sx}', (.06, 1.1, .9), (sx * 1.77, 0, .45), mm, isl)
    box('isl_body', (3.4, .8, .85), (0, .12, .425), cab, isl)
    box('hob', (.75, .5, .005), (.8, .1, .963), M_blackgloss(), isl)
    hob = node('hob_glow', isl)
    for q, (x, y, r) in enumerate(((.62, .2, .1), (.98, .2, .08), (.62, -.02, .08), (.98, -.02, .1))):
        torus(f'hob_ring{q}', r, .004, (x, y, .966), mat('LK_HobRing', 0x6a6a6a, .3, .4), isl, 24, 4)
        cyl(f'hob_heat{q}', r - .01, .001, (x, y, .967), glow('LK_HobHeat', 0xff3a10, 8), hob, 24)
    hob.scale = OFF
    box('sink', (.6, .42, .02), (-.8, .1, .955), M_satin(), isl)
    stick('faucet_col', (-.8, .4, .96), (-.8, .4, 1.35), .016, M_chrome(), isl, 10)
    torus('faucet_arc', .12, .016, (-.8, .28, 1.35), M_chrome(), isl, 14, 8, rot=(0, PI / 2, 0), arc=PI)
    lathe('bowl', [(0, 0), (.06, 0), (.15, .06), (.14, .065), (.05, .008), (0, .008)], (-.05, -.15, .96), mat('LK_Bowl', 0xf4f4f0, 0, .2), isl, 24)
    for q, c in enumerate((0xd82a1a, 0xf0a020, 0x8ac830, 0xd82a1a)): sphere(f'fruit{q}', .04, (-.05 + (q - 1.5) * .06, -.15 + (q % 2) * .04, 1.02), mat(f'LK_Fruit{c:06x}', c, 0, .4, coat=.4), isl, 10, 8)
    lathe('wineglass', [(0, 0), (.035, 0), (.004, .01), (.004, .12), (.04, .16), (.042, .22), (.039, .22), (.035, .17), (0, .135)], (.1, -.35, .96), mat('LK_Crystal', 0xf4f8fa, 0, .02, transm=.95, alpha=.25), isl, 18)
    cyl('wine_in', .03, .03, (.1, -.35, 1.11), mat('LK_WineIn', 0x5a0a18, 0, .1, alpha=.85), isl, 14)
    for k in range(4):
        st = node(f'stool{k}', rt, (-1.6 + k * .85, -1.15, 0))
        rbox(f'stool{k}_seat', (.42, .38, .07), (0, 0, .72), mat('LK_Leather', 0xc8a880, 0, .5, coat=.2), st, .03)
        rbox(f'stool{k}_back', (.42, .05, .22), (0, -.18, .88), mat('LK_Leather', 0xc8a880, 0, .5, coat=.2), st, .02)
        for qx in (-1, 1):
            stick(f'stool{k}_leg{qx}', (qx * .17, -.12, 0), (qx * .17, -.12, .7), .012, mat('LK_Brass', 0xc8a050, 1, .3), st, 6)
            stick(f'stool{k}_legf{qx}', (qx * .17, .12, 0), (qx * .17, .12, .7), .012, mat('LK_Brass', 0xc8a050, 1, .3), st, 6)
        torus(f'stool{k}_foot', .17, .008, (0, 0, .3), mat('LK_Brass', 0xc8a050, 1, .3), st, 16, 6)
    # range hood + pendants
    lights = node('lights', rt)
    rbox('hood', (.9, .5, .4), (.5, -.2, 2.25), M_satin(), rt, .02)
    stick('hood_flue', (.5, -.2, 2.45), (.5, -.2, H), .14, M_satin(), rt, 4)
    box('linear_pend', (2.2, .08, .05), (-.8, -.3, 2.05), mat('LK_Pend', 0x1a1a1a, .6, .3), rt)
    for k in range(2): stick(f'pend_wire{k}', (-1.8 + k * 2, -.3, 2.07), (-1.8 + k * 2, -.3, H), .003, M_blackmatte(), rt, 4)
    box('linear_glow', (2.1, .05, .01), (-.8, -.3, 2.022), glow('LK_PendGlow', 0xffe8c8, 30), lights)
    for x in (-3.2, -1.6, 1.6, 3.2):
        for y in (-2.0, 1.0): cyl(f'down{x}{y}', .06, .01, (x, y, H - .005), glow('LK_Down', 0xfff0dc, 30), lights, 14)
    box('cab_led', (5.4, .03, .01), (-.4, Y1 - .7, 2.58), glow('LK_CabLED', 0xffe8c8, 10), lights)
    lights.scale = OFF
    # open shelves + splashback on left wall
    box('splash', (.03, 3.0, 1.0), (X0 + .07, -.5, 1.4), mm, rt)
    for z in (1.6, 2.0):
        box(f'lshelf{z}', (.3, 2.0, .04), (X0 + .2, -.5, z), mat('LK_Shelf', 0xffffff, 0, .5, tex='wood_walnut_col.jpg' if os.path.exists(os.path.join(TEX, 'wood_walnut_col.jpg')) else 'wood_oak_col.jpg'), rt)
        for q in range(6):
            lathe(f'dish{z}{q}', [(0, 0), (.07, 0), (.11, .04), (.1, .04), (.06, .006), (0, .006)], (X0 + .2, -1.3 + q * .3, z + .02), mat('LK_Dish', 0xf4f2ec, 0, .2), rt, 18)
    box('lower_run', (.6, 3.0, .9), (X0 + .35, -.5, .45), cab, rt)
    box('lower_top', (.62, 3.0, .04), (X0 + .35, -.5, .92), mm, rt)
    plant('plant', rt, (X1 - .5, Y0 + .5, 0))
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(wl, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(frd, 'fridge', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.3, (0, 0, -1.7)), (2.8, (0, 0, -1.7)), (D_, (0, 0, 0))])
    clip(frl, 'fridge', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (2.9, (1, 1, 1)), (2.95, OFF), (D_, OFF)])
    clip(hob, 'hob', 'scale', [(0, OFF), (.3, OFF), (1.5, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def campus_png(p):
    from PIL import Image, ImageDraw
    W, H_ = 1024, 640; im = Image.new('RGB', (W, H_)); d = ImageDraw.Draw(im); r = random.Random(3)
    for y in range(H_): d.line([(0, y), (W, y)], fill=(int(140 + 60 * y / H_), int(180 + 40 * y / H_), 236))
    d.polygon([(0, 420), (300, 330), (600, 380), (1024, 320), (1024, 640), (0, 640)], fill=(96, 130, 96))
    for k in range(5):
        x = 60 + k * 200; h = r.randint(140, 220)
        d.rectangle([x, 460 - h, x + 150, 470], fill=(196, 150, 120))
        for fy in range(460 - h + 12, 460, 26):
            for fx in range(x + 10, x + 140, 24): d.rectangle([fx, fy, fx + 14, fy + 14], fill=(220, 230, 240))
    for k in range(14):
        x = r.randint(0, W); d.ellipse([x - 40, 430, x + 40, 520], fill=(60, 110, 60)); d.rectangle([x - 4, 500, x + 4, 560], fill=(90, 70, 50))
    d.rectangle([0, 540, W, 640], fill=(150, 150, 146))
    im.save(p, quality=90)

def dorm_room(rt):
    X0, X1, Y0, Y1, H = -2, 2, -2.75, 2.75, 2.6
    box('floor', (4, 5.5, .04), (0, 0, -.02), mat('DR_Floor', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.2), rt)
    box('ceiling', (4, 5.5, .04), (0, 0, H + .02), mat('DR_Ceil', 0xf4f4f0, 0, .8), rt)
    wm = mat('DR_Wall', 0xf0ece4, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(1.0, 3.0, .9, 2.2)], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(2.9, 3.8, 0, 2.1)], z1=H, m=wm, t=.15)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.15)
    box('win_glass', (2.0, .02, 1.3), (0, Y1, 1.55), mat('DR_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.1), rt)
    cp = os.path.join(TEX, 'dr_campus.jpg')
    if not os.path.exists(cp): campus_png(cp)
    plane_uv('campus', 8, 5, (0, Y1 + 3, 1.8), mat('DR_Campus', 0xffffff, 0, .9, tex='dr_campus.jpg', emit_tex=True, emit_s=1.3), rt, rot=(0, 0, 0))
    bl = node('blinds', rt, (0, Y1 - .1, 2.25))
    for k in range(26): box(f'slat{k}', (2.0, .04, .004), (0, 0, -k * .05), mat('DR_Slat', 0xf4f4f0, 0, .5), bl, rot=(.5, 0, 0))
    wood = mat('DR_Wood', 0xffffff, 0, .55, tex='wood_oak_col.jpg')
    frame = mat('DR_Frame', 0xf4f4f0, .2, .5)
    lamps = []
    for s in (-1, 1):
        g = node(f'side{s}', rt, (s * (X1 - .5), .3, 0), (0, 0, 0))
        # loft bed
        for qy in (-1, 1):
            for qx in (-1, 1): stick(f'loft{s}_post{qx}{qy}', (qx * .45, qy * .98, 0), (qx * .45, qy * .98, 2.0), .025, frame, g, 6)
        box(f'loft{s}_deck', (.95, 2.0, .05), (0, 0, 1.55), frame, g)
        rbox(f'loft{s}_mat', (.9, 1.95, .14), (0, 0, 1.65), mat(f'DR_Bedding{s}', (0x6a8ad0, 0xd8a8a0)[s > 0], 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), g, .04)
        rbox(f'loft{s}_pillow', (.55, .3, .1), (0, .78, 1.77), mat('DR_Pillow', 0xf4f4f0, 0, .9), g, .04)
        stick(f'loft{s}_rail', (-s * .45, -.98, 1.95), (-s * .45, .4, 1.95), .02, frame, g, 6)
        for q in range(5): stick(f'loft{s}_rung{q}', (-s * .45, -.98, .3 + q * .3), (-s * .45, -.7, .3 + q * .3), .015, frame, g, 6)
        # desk under
        box(f'desk{s}_top', (.7, 1.3, .03), (s * .1, .3, .75), wood, g)
        box(f'desk{s}_side', (.7, .03, .75), (s * .1, -.35, .375), wood, g)
        box(f'desk{s}_drawers', (.6, .4, .7), (s * .1, .7, .35), wood, g)
        rbox(f'laptop{s}_base', (.24, .33, .015), (s * .05, .2, .775), M_satin(), g, .005)
        rbox(f'laptop{s}_lid', (.015, .33, .22), (s * .17, .2, .89), M_satin(), g, .005, rot=(0, s * .25, 0))
        box(f'laptop{s}_screen', (.003, .3, .19), (s * .16, .2, .89), mat('DR_Screen', 0x3a6aa8, 0, .2, emit=0x3a6aa8, emit_s=1.5), g, rot=(0, s * .25, 0))
        for q in range(5): box(f'book{s}{q}', (.16, .03, .22), (s * .3, .7 + q * .035, .875), mat(f'DR_Book{q}', (0xd8342c, 0x2a6ad8, 0x2aa858, 0xf0a020, 0x3a3a3a)[q], 0, .6), g)
        lathe(f'mug{s}', [(0, 0), (.04, 0), (.04, .09), (.037, .09), (.037, .005), (0, .005)], (s * -.1, -.1, .765), mat(f'DR_Mug{s}', (0xf4f4f0, 0xf0c020)[s > 0], 0, .3), g, 14)
        lm = node(f'lamp{s}', g, (s * .3, -.15, .765))
        cyl(f'lamp{s}_base', .06, .02, (0, 0, .01), M_blackmatte(), lm, 14)
        stick(f'lamp{s}_arm', (0, 0, .02), (-s * .1, 0, .4), .008, M_blackmatte(), lm, 6)
        lathe(f'lamp{s}_head', [(0, .05), (.02, .05), (.06, 0), (.055, -.005), (.015, .045), (0, .045)], (-s * .12, 0, .38), M_blackmatte(), lm, 14)
        lg = node(f'lamp{s}_on', lm); sphere(f'lamp{s}_bulb', .025, (-s * .12, 0, .38), glow('DR_LampBulb', 0xffe0b0, 40), lg, 8, 6); lg.scale = OFF; lamps.append(lg)
        # chair
        ch = node(f'chair{s}', g, (-s * .3, .2, 0), (0, 0, -s * PI / 2))
        rbox(f'chair{s}_seat', (.45, .45, .06), (0, 0, .47), mat('DR_Chair', 0x3a3e44, 0, .6), ch, .03)
        rbox(f'chair{s}_back', (.43, .05, .45), (0, .22, .8), mat('DR_Chair', 0x3a3e44, 0, .6), ch, .03)
        stick(f'chair{s}_col', (0, 0, .1), (0, 0, .45), .02, M_satin(), ch, 8)
        for q in range(5): stick(f'chair{s}_leg{q}', (0, 0, .08), (.25 * math.cos(q * 1.257), .25 * math.sin(q * 1.257), .04), .015, M_blackmatte(), ch, 6)
    # wardrobes near door
    for s in (-1, 1):
        box(f'wardrobe{s}', (.6, .8, 2.2), (s * (X1 - .3), Y0 + .9, 1.1), mat('DR_Wardrobe', 0xffffff, 0, .55, tex='wood_oak_col.jpg'), rt)
        stick(f'wardrobe{s}_h', (s * (X1 - .61), Y0 + .9, 1.0), (s * (X1 - .61), Y0 + .9, 1.3), .01, M_satin(), rt, 6)
    rbox('minifridge', (.5, .5, .55), (-.7, Y0 + .4, .275), mat('DR_Fridge', 0xe8e8e8, .2, .4), rt, .03)
    for q in range(5): rbox(f'shoe{q}', (.12, .28, .1), (.2 + q * .16, Y0 + .3, .05), mat(f'DR_Shoe{q % 3}', (0xf4f4f0, 0x2a2a2e, 0xd83a2a)[q % 3], 0, .6), rt, .04)
    box('rug', (1.6, 1.2, .01), (0, -.4, .005), mat('DR_Rug', 0xffffff, 0, .95, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg', nstr=1), rt)
    lr = node('laundry', rt, (0, -1.2, 0))
    for sx in (-1, 1): stick(f'lr_leg{sx}', (sx * .5, 0, 0), (sx * .35, 0, 1.0), .01, M_satin(), lr, 6)
    for z in (.85, 1.0): stick(f'lr_bar{z}', (-.4, 0, z), (.4, 0, z), .008, M_satin(), lr, 6)
    for q in range(4): box(f'lr_cloth{q}', (.25, .01, .35), (-.3 + q * .2, 0, .82), mat(f'DR_Cloth{q}', (0xf4f4f0, 0x6a8ad0, 0x2a2a2e, 0xd8a0b0)[q], 0, .9), lr)
    sign('dr_poster1', ['KURO FILM FEST', '2026'], .6, .85, (X0 + .08, -1.3, 1.6), (20, 30, 60), (250, 210, 80), rt, rot=(0, 0, PI / 2), res=(420, 600), emit=0)
    sign('dr_poster2', ['열공!', 'D-30'], .5, .7, (X1 - .08, -1.3, 1.6), (250, 240, 220), (200, 40, 40), rt, rot=(0, 0, -PI / 2), res=(400, 560), emit=0)
    lights = node('lights', rt)
    box('ceil_panel', (1.2, 1.2, .02), (0, -.2, H - .01), glow('DR_Panel', 0xf4fbff, 12), lights)
    for q in range(20):
        t = q / 19; y = Y0 + 1.6 + t * 3.6
        sphere(f'fairy{q}', .02, (X0 + .1 + .05 * math.sin(t * 9), y, 2.3 - .1 * math.sin(t * PI * 4) ** 2), glow('DR_Fairy', 0xffd8a0, 30), lights, 6, 4)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, lg in enumerate(lamps): clip(lg, 'lamps', 'scale', [(0, OFF), (.4 + k * .5, OFF), (.45 + k * .5, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bl, 'blinds', 'scale', [(0, (1, 1, 1)), (.3, (1, 1, 1)), (1.8, (1, 1, .2)), (D_, (1, 1, .2))])
    return rt

for f in (luxury_kitchen, dorm_room): f.keep_origin = True
ASSETS = {'ka_set_luxury_kitchen': luxury_kitchen, 'ka_set_dorm_room': dorm_room}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
