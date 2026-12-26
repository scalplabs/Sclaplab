"""Walk-in sets: a 분식집 (snack restaurant) interior and a photo studio.
ka_set_bunsik_hall: KURO 분식 (about 6 x 5 m): a front cooking counter with a big flat pan of tteokbokki and fish-cake
  skewers in broth, a fryer with twigim (fried snacks) on a rack, a gimbap rolling station with rolls, a wall menu with
  prices, steel tables with red stools, a water dispenser with steel cups, napkin boxes, a TV in the corner, a sliding
  glass front and fluorescent lights.  Clips: 'illuminate', 'steam' (steam rises from the pan and broth).
ka_set_photo_studio: KURO 스튜디오 (about 8 x 6 m): a white seamless paper backdrop on a stand, a cyclorama corner, two
  large softboxes and a beauty dish on stands, a reflector, a camera on a tripod tethered to a laptop on a cart, a
  posing stool, a rack of outfits, a makeup mirror with bulbs, a sofa and props, a C-stand, cables and sandbags.
  Clips: 'illuminate', 'flash' (strobes fire), 'shutter' (camera shutter blinks with the flash).
All names fictional (KURO).  run: python3 a_set_bunsik_photo.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex

PI = math.pi
OFF = (.001, .001, .001)

def steel_table(name, parent, loc):
    g = node(name, parent, loc)
    box(f'{name}_top', (1.1, .65, .03), (0, 0, .72), mat('BS_Steel', 0xc8ccd0, .85, .3), g)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'{name}_leg{sx}{sy}', (sx * .5, sy * .28, 0), (sx * .5, sy * .28, .71), .015, M_satin(), g, 6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            s = node(f'{name}_stool{sx}{sy}', g, (sx * .3, sy * .55, 0))
            cyl(f'{name}_st{sx}{sy}_seat', .16, .04, (0, 0, .43), mat('BS_RedStool', 0xd82a2a, 0, .4, coat=.3), s, 18)
            for q in range(3): stick(f'{name}_st{sx}{sy}_leg{q}', (0, 0, .42), (.13 * math.cos(q * 2.1), .13 * math.sin(q * 2.1), 0), .012, mat('BS_RedStool', 0xd82a2a, 0, .4, coat=.3), s, 6)
    box(f'{name}_napkin', (.12, .1, .1), (.4, 0, .785), mat('BS_Napkin', 0xf4f4f0, 0, .6), g)
    for q in range(2): lathe(f'{name}_cup{q}', [(0, 0), (.035, 0), (.04, .1), (.037, .1), (.032, .005), (0, .005)], (-.3 + q * .1, -.15, .735), mat('BS_Cup', 0xd8dcdf, .9, .2), g, 14)
    return g

def bunsik_hall(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.7
    box('floor', (6, 5, .04), (0, 0, -.02), mat('BS_Floor', 0xffffff, 0, .4, tex=_tex('bs_floor.jpg', (512, 512), tile_tex((176, 160, 140), (130, 120, 110), 6)), coat=.3), rt)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('BS_Ceil', 0xf2f0ea, 0, .8), rt)
    wm = mat('BS_Wall', 0xf2e8d0, 0, .7)
    tl = mat('BS_WallTile', 0xffffff, 0, .3, tex=_tex('bs_walltile.jpg', (512, 512), tile_tex((240, 240, 236), (200, 200, 196), 10)), coat=.3)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=tl, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    for o in rt.children:
        if o.name.startswith('w_back') and o.type == 'MESH': uv_box(o, 1.0)
    # sliding glass front
    fr = mat('BS_Frame', 0xb8bcc0, .8, .3)
    box('front_lo', (6, .1, .3), (0, Y0, .15), fr, rt); box('front_hi', (6, .1, .5), (0, Y0, H - .25), fr, rt)
    for x in (-3, -1.5, 0, 1.5, 3): box(f'front_mull{x}', (.05, .1, H), (x, Y0, H / 2), fr, rt)
    for x in (-2.25, -.75, .75, 2.25): box(f'front_glass{x}', (1.45, .02, H - .8), (x, Y0, .3 + (H - .8) / 2), mat('BS_Glass', 0xdfe8ec, 0, .02, transm=.95, alpha=.1), rt)
    sign('bs_window_txt', ['떡볶이 · 순대 · 튀김 · 김밥'], 2.6, .25, (-1.5, Y0 - .015, 1.75), (255, 255, 255), (216, 42, 42), rt, res=(1100, 106), emit=0)
    sign('bs_outer_sign', ['KURO 분식'], 3.0, .45, (0, Y0 - .06, H - .25), (216, 42, 42), (255, 240, 120), rt, res=(1000, 150), emit=1.5)
    # cooking counter along back-left
    ct = node('counter', rt, (-1.2, Y1 - .55, 0))
    box('ct_body', (3.4, .8, .9), (0, 0, .45), mat('BS_Steel', 0xc8ccd0, .85, .3), ct)
    box('ct_top', (3.5, .85, .03), (0, 0, .915), mat('BS_Steel2', 0xd8dcdf, .9, .2), ct)
    # tteokbokki pan
    pan = node('pan', ct, (-1.0, 0, .93))
    box('pan_burner', (.9, .6, .05), (0, 0, .025), M_blackmatte(), pan)
    box('pan_tray', (.85, .55, .05), (0, 0, .075), M_satin(), pan)
    box('pan_sauce', (.8, .5, .02), (0, 0, .102), mat('BS_Sauce', 0xc81a0a, 0, .15, coat=.8), pan)
    r = random.Random(4)
    for q in range(48):
        x, y = r.uniform(-.36, .36), r.uniform(-.22, .22)
        cyl(f'tteok{q}', .012, .07, (x, y, .118), mat('BS_Tteok', 0xe84a2a, 0, .3, coat=.6), pan, 8, rot=(PI / 2, 0, r.uniform(0, PI)))
    for q in range(8): box(f'eomuk{q}', (.09, .05, .01), (r.uniform(-.3, .3), r.uniform(-.18, .18), .122), mat('BS_EomukSauce', 0xd85a2a, 0, .3, coat=.5), pan, rot=(0, 0, r.uniform(0, PI)))
    for q in range(5): sphere(f'egg{q}', .025, (-.3 + q * .15, .17, .13), mat('BS_EggSauce', 0xc85a2a, 0, .3, coat=.6), pan, 10, 8, scale=(1, 1, 1.3))
    # eomuk broth with skewers
    br = node('broth', ct, (-.1, 0, .93))
    box('br_pot', (.6, .4, .18), (0, 0, .09), M_satin(), br)
    box('br_soup', (.56, .36, .01), (0, 0, .17), mat('BS_Broth', 0xc8a060, 0, .1, alpha=.85), br)
    for q in range(10):
        x = -.24 + q * .053
        stick(f'skewer{q}', (x, -.1, .12), (x + .02, -.22, .45), .004, mat('BS_Skewer', 0xd8c090, 0, .7), br, 4)
        box(f'eomuk_sk{q}', (.04, .015, .14), (x + .005, -.13, .2), mat('BS_Eomuk', 0xd8a060, 0, .5), br, rot=(.4, 0, 0))
    # fryer + twigim rack
    fy = node('fryer', ct, (.65, 0, .93))
    box('fy_body', (.5, .45, .2), (0, 0, .1), M_satin(), fy)
    box('fy_oil', (.44, .38, .01), (0, 0, .19), mat('BS_Oil', 0xc8902a, 0, .1, coat=1), fy)
    box('rack', (.7, .45, .02), (.0, -.05, .32), mat('BS_Rack', 0xd8dcdf, .9, .3), fy)
    for q in range(14): rbox(f'twigim{q}', (.09, .05, .04), (-.3 + (q % 7) * .1, -.15 + (q // 7) * .15, .35), mat('BS_Twigim', 0xd8a040, 0, .7), fy, .02)
    # gimbap station
    gb = node('gimbap', ct, (1.35, 0, .93))
    box('gb_board', (.5, .35, .02), (0, 0, .01), mat('BS_Board', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), gb)
    for q in range(3):
        cyl(f'gb_roll{q}', .03, .24, (0, -.1 + q * .08, .05), mat('BS_Gim', 0x1a2414, 0, .5), gb, 16, rot=(0, PI / 2, 0))
    for q in range(6):
        cyl(f'gb_slice{q}', .03, .015, (.18, -.12 + q * .05, .028), mat('BS_GimSlice', 0x1a2414, 0, .5), gb, 16)
        cyl(f'gb_fill{q}', .024, .016, (.18, -.12 + q * .05, .028), mat('BS_Rice', 0xf4f0e4, 0, .8), gb, 12)
        cyl(f'gb_core{q}', .007, .017, (.18, -.12 + q * .05, .028), mat('BS_Danmuji', 0xf0c020, 0, .5), gb, 6)
    # steam
    steam = node('steam', ct)
    for q in range(10):
        sphere(f'steam{q}', .12 + (q % 3) * .05, (-1.0 + (q % 5) * .2 + (q // 5) * .9, 0, 1.25 + (q % 4) * .12), mat('BS_Steam', 0xf4f4f4, 0, 1, alpha=.12), steam, 8, 6)
    # menu board above counter
    sign('bs_menu', ['떡볶이 4,000   순대 5,000', '튀김 1,000   김밥 3,500', '라면 4,500   어묵 1,000'], 3.4, .6, (-1.2, Y1 - .065, 2.15), (250, 230, 60), (30, 30, 30), rt, res=(1200, 212), emit=.6)
    # tables
    for k, (x, y) in enumerate(((-1.6, -1.1), (.2, -1.1), (2.0, -1.1), (2.0, .7))): steel_table(f'table{k}', rt, (x, y, 0))
    # water dispenser + TV
    wd = node('water', rt, (X1 - .35, 1.9, 0))
    box('wd_body', (.4, .4, 1.0), (0, 0, .5), mat('BS_WD', 0xe8eaec, .2, .4), wd)
    cyl('wd_bottle', .13, .45, (0, 0, 1.23), mat('BS_WBottle', 0x8ac8e8, 0, .05, transm=.8, alpha=.5), wd, 16)
    rbox('tv', (.8, .08, .48), (X0 + .2, 1.8, 2.15), M_blackgloss(), rt, .02, rot=(0, 0, PI / 2))
    lights = node('lights', rt)
    for x in (-1.6, .2, 2.0):
        for y in (-1.1, .9):
            box(f'fl_fix{x}{y}', (1.25, .2, .05), (x, y, H - .03), mat('BS_Fixture', 0xe8e8e4, .2, .4), rt)
            box(f'fl_tube{x}{y}', (1.2, .12, .02), (x, y, H - .06), glow('BS_Tube', 0xf4fbff, 16), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(steam, 'steam', 'location', [(0, (0, 0, 0)), (2.0, (0, 0, .35)), (2.01, (0, 0, 0)), (D_, (0, 0, .35))], linear=True)
    return rt

def light_stand(name, parent, loc, rz, kind, flashes):
    g = node(name, parent, loc, (0, 0, rz))
    for q in range(3): stick(f'{name}_leg{q}', (0, 0, .6), (.45 * math.cos(q * 2.1), .45 * math.sin(q * 2.1), 0), .012, M_blackmatte(), g, 6)
    stick(f'{name}_pole', (0, 0, .55), (0, 0, 1.9), .02, M_blackmatte(), g, 8)
    hd = node(f'{name}_head', g, (0, 0, 1.95), (-.2, 0, 0))
    if kind == 'softbox':
        lathe(f'{name}_box', [(0, -.35), (.12, -.35), (.55, .05), (.54, .06), (.0, .06)], (0, 0, 0), mat('SS_Softbox', 0x1a1a1c, 0, .8), hd, 8).rotation_euler = (PI / 2, 0, PI / 8)
        f = node(f'{name}_flash', hd)
        cyl(f'{name}_diff', .5, .01, (0, -.06, 0), glow('SS_Diffuser', 0xffffff, 6), hd, 8, rot=(PI / 2, 0, PI / 8))
        cyl(f'{name}_burst', .52, .01, (0, -.07, 0), glow('SS_Burst', 0xffffff, 60), f, 8, rot=(PI / 2, 0, PI / 8))
    else:
        lathe(f'{name}_dish', [(0, -.12), (.06, -.12), (.28, .02), (.27, .03), (0, .03)], (0, 0, 0), M_satin(), hd, 28).rotation_euler = (PI / 2, 0, 0)
        cyl(f'{name}_plate', .06, .01, (0, -.06, 0), M_chrome(), hd, 16, rot=(PI / 2, 0, 0))
        f = node(f'{name}_flash', hd)
        cyl(f'{name}_burst', .26, .01, (0, -.04, 0), glow('SS_Burst', 0xffffff, 60), f, 24, rot=(PI / 2, 0, 0))
    f.scale = OFF; flashes.append(f)
    rbox(f'{name}_strobe', (.16, .3, .16), (0, .38, 0), M_blackmatte(), hd, .02)
    rbox(f'{name}_sandbag', (.35, .2, .12), (.3, 0, .06), mat('SS_Sandbag', 0x2a2a2a, 0, .9), g, .05)
    return g

def photo_studio(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.5
    box('floor', (8, 6, .04), (0, 0, -.02), mat('SS_Floor', 0x3a3a3c, 0, .5, coat=.2), rt)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('SS_Ceil', 0x1a1a1c, 0, .8), rt)
    wm = mat('SS_Wall', 0x2a2a2c, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(6.6, 7.6, 0, 2.2)], z1=H, m=wm, t=.12)
    for k in range(6): stick(f'truss{k}', (X0, -2.5 + k, H - .2), (X1, -2.5 + k, H - .2), .03, M_blackmatte(), rt, 6)
    # seamless backdrop
    bd = node('backdrop', rt, (-.6, 2.2, 0))
    for sx in (-1, 1): stick(f'bd_stand{sx}', (sx * 1.5, 0, 0), (sx * 1.5, 0, 2.9), .02, M_blackmatte(), bd, 8)
    stick('bd_bar', (-1.55, 0, 2.85), (1.55, 0, 2.85), .03, M_blackmatte(), bd, 8)
    cyl('bd_roll', .07, 2.8, (0, 0, 2.78), mat('SS_PaperRoll', 0xf4f4f2, 0, .8), bd, 18, rot=(0, PI / 2, 0))
    pm = mat('SS_Paper', 0xf4f4f2, 0, .85, double=True)
    verts = []; faces = []
    for i in range(20):
        t = i / 19
        if t < .6: y, z = 0.0, 2.78 - t / .6 * 2.38
        else:
            a = (t - .6) / .4 * PI / 2; y, z = -(.4 - .4 * math.cos(a)) - (0 if t < 1 else 0), .4 - .4 * math.sin(a)
        verts += [(-1.4, y, z + .006), (1.4, y, z + .006)]
    for k in (1.0, 1.6, 2.2): verts += [(-1.4, -.4 - k + .4, .006), (1.4, -.4 - k + .4, .006)]
    for i in range(len(verts) // 2 - 1): faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new('bd_paper'); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('bd_paper', me); bpy.context.collection.objects.link(o); o.parent = bd; o.data.materials.append(pm)
    # posing stool
    st = node('pose_stool', rt, (-.6, 1.0, 0))
    cyl('ps_seat', .2, .05, (0, 0, .65), mat('SS_StoolWood', 0xffffff, 0, .5, tex='wood_oak_col.jpg'), st, 20)
    for q in range(4): stick(f'ps_leg{q}', (0, 0, .63), (.2 * math.cos(q * PI / 2), .2 * math.sin(q * PI / 2), 0), .015, M_blackmatte(), st, 6)
    # lights
    flashes = []
    light_stand('key', rt, (-2.6, .4, 0), 1.86, 'softbox', flashes)
    light_stand('fill', rt, (1.4, .2, 0), -1.95, 'softbox', flashes)
    light_stand('beauty', rt, (-.6, -.3, 0), PI, 'dish', flashes)
    rf = node('reflector', rt, (.6, 1.4, 0))
    stick('rf_pole', (0, 0, 0), (0, 0, .9), .015, M_blackmatte(), rf, 6)
    cyl('rf_disc', .5, .01, (0, 0, 1.2), mat('SS_Reflector', 0xd8c890, 1, .3), rf, 24, rot=(PI / 2 - .2, 0, .8))
    # camera on tripod + laptop cart
    cm = node('camera_rig', rt, (-.6, -1.9, 0))
    for q in range(3): stick(f'tp_leg{q}', (0, 0, 1.2), (.35 * math.cos(q * 2.1 + .5), .35 * math.sin(q * 2.1 + .5), 0), .014, M_blackmatte(), cm, 6)
    stick('tp_col', (0, 0, 1.2), (0, 0, 1.4), .02, M_blackmatte(), cm, 8)
    rbox('cam_body', (.14, .09, .1), (0, 0, 1.47), M_blackmatte(), cm, .015)
    cyl('cam_lens', .04, .12, (0, .1, 1.46), M_blackmatte(), cm, 16, rot=(PI / 2, 0, 0))
    cyl('cam_glass', .032, .005, (0, .16, 1.46), mat('SS_Lens', 0x1a2a3a, .3, .05, coat=1), cm, 16, rot=(PI / 2, 0, 0))
    sh = node('shutter', cm); sphere('cam_led', .006, (.05, .02, 1.53), glow('SS_Led', 0xff3030, 40), sh, 6, 4); sh.scale = OFF
    cart = node('cart', rt, (.6, -2.1, 0))
    box('cart_top', (.6, .45, .03), (0, 0, .95), M_satin(), cart)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'cart_leg{sx}{sy}', (sx * .27, sy * .2, .05), (sx * .27, sy * .2, .95), .012, M_satin(), cart, 6)
    rbox('laptop_base', (.32, .22, .015), (0, 0, .97), M_satin(), cart, .005)
    box('laptop_lid', (.32, .01, .22), (0, .11, 1.08), M_satin(), cart, rot=(-.25, 0, 0))
    box('laptop_screen', (.3, .003, .2), (0, .104, 1.08), mat('SS_Screen', 0xd8d8d4, 0, .2, emit=0xd8d8d4, emit_s=2), cart, rot=(-.25, 0, 0))
    stick('tether', (0, -.05, 1.47 - 1.47 + .97), (-1.2, .2, 1.4), .005, mat('SS_Cable', 0xf07a20, 0, .5), cart, 4)
    # clothing rack + makeup mirror + sofa
    cr = node('rack', rt, (X1 - .6, 1.5, 0), (0, 0, PI / 2))
    for sx in (-1, 1): stick(f'cr_post{sx}', (sx * .7, 0, 0), (sx * .7, 0, 1.6), .015, M_chrome(), cr, 6)
    stick('cr_bar', (-.7, 0, 1.6), (.7, 0, 1.6), .015, M_chrome(), cr, 6)
    for q in range(8): rbox(f'cr_cloth{q}', (.05, .45, .8), (-.6 + q * .17, 0, 1.15), mat(f'SS_Outfit{q % 4}', (0xf4f4f0, 0x1a1a1c, 0xc82a3a, 0x6a8ad0)[q % 4], 0, .9), cr, .03)
    mm = node('mirror', rt, (X1 - .1, -1.0, 0), (0, 0, -PI / 2))
    box('mm_table', (1.2, .45, .04), (0, -.25, .75), mat('SS_Table', 0xf4f4f0, 0, .4), mm)
    box('mm_glass', (1.0, .02, .8), (0, -.02, 1.4), mat('SS_Mirror', 0xffffff, 1, .02), mm)
    bulbs = node('mm_bulbs', mm)
    for q in range(12):
        t = q / 11; x = -.55 + t * 1.1 if q < 6 else (-.55 if q < 9 else .55); z = 1.84 if q < 6 else .98 + (q % 3) * .3
        sphere(f'mm_bulb{q}', .035, (x if q < 6 else x, -.03, z), glow('SS_MirrorBulb', 0xffe0b0, 25), bulbs, 8, 6)
    sf = node('sofa', rt, (-3.2, -2.0, 0), (0, 0, PI / 2 - .3))
    lm_ = mat('SS_Sofa', 0x6a4a3a, 0, .5, coat=.2)
    rbox('sf_seat', (1.6, .7, .4), (0, 0, .25), lm_, sf, .06); rbox('sf_back', (1.6, .22, .45), (0, .3, .6), lm_, sf, .06)
    lights = node('lights', rt)
    for x in (-2.5, 0, 2.5): box(f'work_light{x}', (.8, .3, .02), (x, -2.0, H - .25), glow('SS_Work', 0xfff4e4, 16), lights)
    for x in (-2.5, 2.5): box(f'model_light{x}', (.6, .6, .02), (x, 1.0, H - .25), glow('SS_Model', 0xfff4e4, 10), lights)
    lights.scale = OFF
    sign('ss_logo', ['KURO STUDIO'], 1.6, .3, (2.0, Y1 - .065, 2.6), (30, 30, 32), (240, 240, 240), rt, res=(900, 170), emit=.8)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(bulbs, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    fk = []
    for t0 in (.8, 2.0, 3.2): fk += [(t0 - .01, OFF), (t0, (1, 1, 1)), (t0 + .08, (1, 1, 1)), (t0 + .09, OFF)]
    for f in flashes: clip(f, 'flash', 'scale', [(0, OFF)] + fk + [(D_, OFF)])
    clip(sh, 'shutter', 'scale', [(0, OFF)] + fk + [(D_, OFF)])
    return rt

for f in (bunsik_hall, photo_studio): f.keep_origin = True
ASSETS = {'ka_set_bunsik_hall': bunsik_hall, 'ka_set_photo_studio': photo_studio}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
