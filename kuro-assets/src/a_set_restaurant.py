"""Set J: rooftop fine-dining restaurant 'KURO 72' (original design), walk-in, made for drama scenes, at night on the
72nd floor above a lit city. Double doors and a maitre d' stand open onto a dark-walnut dining room with brass globe
pendants and white-cloth tables (candles, roses, wine glasses, seated diners); an open kitchen at the back with a
stainless pass under heat lamps, a range whose pans flare up (flambe), hanging copper pans and chefs in whites; a
backlit onyx bar with a bottle wall and stools; a VIP private room behind sliding walnut doors with a round table for
eight, a lazy susan and a crystal chandelier; floor-to-ceiling glass on both sides, and a terrace with string lights.
For the classic drama beats there is a glass of water that gets thrown (splash), a silver cloche that lifts, and a
ring box that opens.
Clips: 'illuminate', 'open' (entrance doors and VIP sliding doors, 3 s), 'flicker' (candles, 1 s loop), 'flambe'
(pan flare-ups at 2 s and 6 s), 'spin' (lazy susan, 8 s loop), 'twinkle' (string lights and aircraft lights, 2 s),
'splash' (water thrown from a glass, 1.4 s from 1 s), 'reveal' (cloche lifts off, 1.5 s from 1 s), 'flythrough' (40 s:
entrance -> dining room -> kitchen pass -> bar -> into the VIP room).
Props also exported alone: ka_fine_dining_table ('flicker'), ka_water_splash ('splash'), ka_cloche_reveal ('reveal'),
ka_ring_box_open ('open'), ka_open_kitchen ('flambe'), ka_onyx_bar, ka_vip_round_table ('spin'),
ka_terrace_string_lights ('twinkle'), ka_maitre_d_stand.
run: python3 a_set_restaurant.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb
from a_set_mansion import cascade_chandelier, GLASS, BRASS, WALNUT, STEEL
from a_set_wedding import seated_person, bloom_cluster
from a_set_hq import city_towers

U = math.pi / 2
GO = 3.0
HX, HY0, HY1, HH = 16.0, 0.0, 26.0, 4.0
CLOTH = lambda: mat('RsCloth', 0xfbfaf6, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=.4)
SILVER = lambda: mat('RsSilver', 0xdfe2e6, 1, .12)
COPPER = lambda: mat('RsCopper', 0xc46f3e, 1, .25)
FLOOR = lambda: mat('RsFloor', 0x3b2a1e, 0, .45, coat=.4)
WALL = lambda: mat('RsWall', 0x2a2420, 0, .7)
VELVET = lambda: mat('RsVelvet', 0x2c3a34, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.5)
ROSE = lambda: mat('RsRose', 0xa3142a, 0, .55)
WATER = lambda: mat('RsWater', 0xdff1ff, 0, .02, transm=1.0, ior=1.33)
PLATE = lambda: mat('RsPlate', 0xffffff, 0, .2, coat=.6)

# ---------------------------------------------------------------- small pieces
def candle(rt, name, loc, h=.12, phase=0.0):
    cyl(f'{name}_holder', .045, .07, loc, GLASS(), rt, 16)
    cyl(f'{name}_wax', .03, h * .6, loc, mat('RsWax', 0xfff6e4, 0, .4), rt, 12)
    g = node(f'{name}_flame', rt, (loc[0], loc[1], loc[2] + h * .6 + .025))
    sphere(f'{name}_fl', .014, (0, 0, 0), M_glow('RsFlame', 0xffb34a, 12), g, 8, 6, (1, 1, 1.9))
    clip(g, 'flicker', 'scale', [(0, (1, 1, 1)), (.23 + phase * .1, (.85, .85, 1.15)), (.5, (1.05, 1.05, .9)), (.77 - phase * .1, (.9, .9, 1.1)), (1.0, (1, 1, 1))])
    glow_on(g, .5)

def place_setting(rt, name, p, f, wine=True):
    """plate, cutlery and glasses at p (table-top height), f = unit vector pointing at the diner"""
    r = Vector((f.y, -f.x, 0)); up = Vector((0, 0, 1))
    cyl(f'{name}_charger', .16, .01, tuple(p), SILVER(), rt, 32)
    lathe(f'{name}_plate', [(0, .012), (.12, .012), (.135, .03), (0, .03)], tuple(p), PLATE(), rt, 32)
    cut = [(p + r * s * .2 + up * .005, r * .012, f * .1, up * .003) for s in (-1, -1.12, 1, 1.12)]
    gen_boxes(f'{name}_cutlery', cut, SILVER(), rt)
    if wine:
        gp = p - f * .2 + r * .16
        lathe(f'{name}_wine', [(0, 0), (.035, 0), (.036, .004), (.006, .01), (.004, .09), (.03, .11), (.045, .17), (.038, .24), (.036, .24), (.043, .17), (.028, .115), (0, .1)],
              tuple(gp), GLASS(), rt, 20)
        cyl(f'{name}_redwine', .032, .03, tuple(gp + up * .112), mat('RsRedWine', 0x4a0712, 0, .05, coat=1.0), rt, 16)
        wp = p - f * .22 + r * .05
        lathe(f'{name}_water', [(0, 0), (.032, 0), (.04, .14), (.038, .14), (.03, .005), (0, .005)], tuple(wp), GLASS(), rt, 20)

def roses(rt, name, loc, n=5, seed=1):
    rnd = random.Random(seed)
    lathe(f'{name}_vase', [(0, 0), (.04, 0), (.045, .05), (.025, .16), (.03, .2), (0, .2)], loc, GLASS(), rt, 16)
    for k in range(n):
        a = k * 2.4; d = .03 + .02 * rnd.random()
        p = Vector(loc) + Vector((math.cos(a) * d, math.sin(a) * d, .26 + .04 * rnd.random()))
        stick(f'{name}_st{k}', Vector(loc) + Vector((0, 0, .1)), p, .004, mat('RsStem', 0x2c5a24, 0, .7), rt, 5)
        sphere(f'{name}_bud{k}', .028, tuple(p), ROSE(), rt, 10, 8, (1, 1, .85))

def bistro_chair(rt, name, loc, yaw):
    c = node(name, rt, loc, (0, 0, yaw))
    box(f'{name}_seat', (.48, .48, .1), (0, 0, .46), VELVET(), c, bev=.03)
    box(f'{name}_back', (.46, .08, .5), (0, .24, .78), VELVET(), c, bev=.03)
    lg = [aabb((.04, .04, .42), (sx * .2, sy * .2, .21)) for sx in (-1, 1) for sy in (-1, 1)]
    gen_boxes(f'{name}_legs', lg, WALNUT(), c)
    return c

# ---------------------------------------------------------------- props
def fine_table(rt, W=.9, D=.9, seats=2, diners=0.0, seed=1):
    """square white-cloth table; seats 2 (facing along y) or 4"""
    rnd = random.Random(seed); h = .76
    box('ft_top', (W + .1, D + .1, .02), (0, 0, h - .01), CLOTH(), rt, bev=.005)
    for s in (-1, 1):
        box(f'ft_dropx{s}', (W + .1, .01, .3), (0, s * (D / 2 + .055), h - .16), CLOTH(), rt)
        box(f'ft_dropy{s}', (.01, D + .1, .3), (s * (W / 2 + .055), 0, h - .16), CLOTH(), rt)
    cyl('ft_ped', .05, h - .3, (0, 0, 0), BRASS(), rt, 12)
    cyl('ft_foot', .3, .03, (0, 0, 0), BRASS(), rt, 24)
    roses(rt, 'ft_roses', (.12, .05, h), 5, seed)
    candle(rt, 'ft_c', (-.12, -.05, h), .12, rnd.random())
    sides = [(0, -1), (0, 1)] if seats == 2 else [(0, -1), (0, 1), (-1, 0), (1, 0)]
    for k, (sx, sy) in enumerate(sides):
        f = Vector((sx, sy, 0)); p = Vector((sx * (W / 2 - .2), sy * (D / 2 - .2), h + .005))
        place_setting(rt, f'ft_ps{k}', p, f)
        yaw = math.atan2(sx, -sy)  # faces the table: local -y towards the centre
        loc = (sx * (W / 2 + .38), sy * (D / 2 + .38), 0)
        bistro_chair(rt, f'ft_ch{k}', loc, yaw)
        if rnd.random() < diners: seated_person(rt, f'ft_d{k}', Vector(loc) * 1.0, yaw, rnd)

def fine_table_prop(rt): fine_table(rt, diners=1.0); finish(1.0)

def water_splash(rt, t0=1.0, n=70, seed=3):
    """a tumbler held at shoulder height flicks forward (+y local -y is towards the victim): water arcs out ~1.6 m"""
    rnd = random.Random(seed)
    hand = node('ws_hand', rt, (0, 0, 1.3))
    gl = node('ws_glass', hand)
    lathe('ws_tumbler', [(0, 0), (.04, 0), (.045, .13), (.042, .13), (.036, .006), (0, .006)], (0, 0, 0), GLASS(), gl, 24)
    wl = node('ws_level', gl); cyl('ws_water_in', .038, .09, (0, 0, .006), WATER(), wl, 20)
    box('ws_fingers', (.1, .03, .08), (0, .05, .05), mat('RsSkin', 0xd9a47a, 0, .6), gl, bev=.012)
    clip(gl, 'splash', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .25, (1.9, 0, 0)), (t0 + .9, (1.6, 0, 0)), (t0 + 1.4, (.2, 0, 0))])
    clip(gl, 'splash', 'location', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .25, (0, -.25, .05)), (t0 + 1.4, (0, -.05, 0))])
    clip(wl, 'splash', 'scale', [(0, (1, 1, 1)), (t0 + .12, (1, 1, 1)), (t0 + .3, OFF), (t0 + 1.4, OFF)])
    W = WATER(); g = node('ws_drops', rt, (0, 0, 1.3))
    for k in range(n):
        v = Vector((rnd.gauss(0, .35), -rnd.uniform(2.6, 3.6), rnd.uniform(.6, 1.8)))
        td = t0 + .2 + rnd.uniform(0, .12); r = rnd.uniform(.008, .025)
        d = sphere(f'ws_d{k}', r, (0, -.12, .12), W, g, 8, 6, (1, 1.6, 1))
        keys = [(0, (0, -.12, .12))]; sk = [(0, OFF), (td - .01, OFF), (td, (1, 1, 1))]
        for i in range(1, 7):
            t = .09 * i; p = Vector((0, -.12, .12)) + v * t + Vector((0, 0, -4.9 * t * t))
            keys.append((td + t, tuple(p)))
        keys.insert(1, (td, (0, -.12, .12)))
        sk += [(td + .5, (1, 1, 1)), (td + .56, OFF)]
        clip(d, 'splash', 'location', keys); clip(d, 'splash', 'scale', sk)
    # a sheet of water that stretches out with the drops
    sh = node('ws_sheet', rt, (0, -.12, 1.42))
    sphere('ws_sheet_m', .1, (0, 0, 0), W, sh, 16, 10, (1.6, 1, .25))
    clip(sh, 'splash', 'scale', [(0, OFF), (t0 + .2, OFF), (t0 + .3, (1, 1, 1)), (t0 + .55, (2.2, 3.2, 1.2)), (t0 + .7, OFF)])
    clip(sh, 'splash', 'location', [(0, (0, -.12, 1.42)), (t0 + .2, (0, -.12, 1.42)), (t0 + .55, (0, -.9, 1.55)), (t0 + .7, (0, -1.2, 1.45))])

def splash_prop(rt): water_splash(rt); rest(0)
splash_prop.keep_origin = True

def cloche(rt, t0=GO):
    cyl('cl_tray', .3, .015, (0, 0, 0), SILVER(), rt, 40)
    lathe('cl_plate', [(0, .015), (.2, .015), (.23, .035), (0, .035)], (0, 0, 0), PLATE(), rt, 40)
    box('cl_steak', (.14, .09, .035), (.02, 0, .05), mat('RsSteak', 0x5a2a18, 0, .6), rt, bev=.015)
    for k in range(5): sphere(f'cl_veg{k}', .015, (-.07 + k * .03, .06, .045), mat('RsVeg', 0x3f7a2a, 0, .6), rt, 8, 6)
    sphere('cl_sauce', .05, (-.06, -.04, .036), mat('RsSauce', 0x7a1a14, 0, .2, coat=1), rt, 16, 8, (1.4, 1, .08))
    d = node('cl_dome', rt)
    lathe('cl_dome_m', [(0, .26), (.05, .255), (.15, .2), (.2, .12), (.215, .04), (.22, .02), (.205, .02), (.2, .04), (.185, .12), (0, .22)],
          (0, 0, .015), SILVER(), d, 48)
    sphere('cl_knob', .025, (0, 0, .29), SILVER(), d, 16, 10)
    clip(d, 'reveal', 'location', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .5, (0, 0, .25)), (t0 + 1.5, (.35, .2, .45))])
    clip(d, 'reveal', 'rotation_euler', [(0, (0, 0, 0)), (t0 + .5, (0, 0, 0)), (t0 + 1.5, (0, -.9, 0))])

def cloche_prop(rt): cloche(rt, 1.0); rest(0)

def ring_box(rt, t0=GO):
    V = mat('RsBoxVelvet', 0x7a0f1e, 0, .9)
    box('rb_base', (.07, .07, .035), (0, 0, .0175), V, rt, bev=.008)
    box('rb_cush', (.055, .055, .01), (0, 0, .036), mat('RsCushion', 0xf4ede0, 0, .8), rt, bev=.004)
    lid = node('rb_lid', rt, (0, .035, .035))
    box('rb_lid_m', (.07, .07, .025), (0, -.035, .0125), V, lid, bev=.008)
    torus('rb_ring', .011, .0022, (0, 0, .05), mat('RsPlat', 0xeeeeee, 1, .08), rt, 32, 8, (U, 0, 0))
    g = node('rb_gem', rt, (0, 0, .062))
    sphere('rb_diamond', .0065, (0, 0, 0), mat('RsDiamond', 0xffffff, 0, 0, transm=1.0, ior=2.4), g, 8, 6, (1, 1, .8))
    sp = node('rb_sparkle', rt, (0, 0, .062)); sp.scale = OFF
    for k in range(4):
        box(f'rb_spk{k}', (.002, .002, .03), (0, 0, 0), M_glow('RsSpark', 0xffffff, 30), sp, rot=(0, k * U / 2, 0))
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .6, (-1.9, 0, 0))])
    clip(sp, 'open', 'scale', [(0, OFF), (t0 + .5, OFF), (t0 + .8, (1.3, 1.3, 1.3)), (t0 + 1.1, (.6, .6, .6)), (t0 + 1.5, (1, 1, 1))])
    clip(sp, 'open', 'rotation_euler', [(0, (0, 0, 0)), (t0 + 3, (0, 0, U))])

def ring_prop(rt): ring_box(rt, 1.0); rest(0)

def chef(rt, name, loc, yaw, seed):
    rnd = random.Random(seed); g = node(name, rt, loc, (0, 0, yaw))
    W = mat('RsChefWhite', 0xf6f6f2, 0, .7); S = mat('RsSkin', 0xd9a47a, 0, .6)
    box(f'{name}_legs', (.34, .22, .85), (0, 0, .425), mat('RsChefPants', 0x1e1f22, 0, .8), g)
    box(f'{name}_apron', (.36, .02, .6), (0, -.13, .75), mat('RsApron', 0x2a2a2c, 0, .8), g)
    box(f'{name}_coat', (.46, .26, .66), (0, 0, 1.18), W, g, bev=.04)
    for s in (-1, 1): box(f'{name}_arm{s}', (.1, .36, .1), (s * .27, -.16, 1.1), W, g)
    box(f'{name}_head', (.2, .22, .25), (0, 0, 1.63), S, g, bev=.05)
    cyl(f'{name}_toque', .12, .22, (0, 0, 1.75), W, g, 16, r2=.14)
    clip(g, 'flambe', 'location', [(k * .5, (loc[0], loc[1], .03 * ((k + seed) % 2))) for k in range(17)])

def kitchen(rt, W=14.0, t_fl=(2.0, 6.0)):
    """open kitchen: back line (range + flames), stainless pass counter at y=0 facing -y, heat lamps, copper pans"""
    box('ok_floor', (W, 4.0, .02), (0, 2.0, .01), mat('RsTile', 0x50545a, 0, .4, coat=.3), rt)
    box('ok_pass', (W - 2, .7, .95), (0, .35, .475), STEEL(), rt, bev=.01)
    box('ok_pass_top', (W - 2, .9, .04), (0, .35, .97), mat('RsMarbleW', 0xeeece8, 0, .2, coat=.5), rt)
    hl = node('ok_heat', rt)
    for k in range(int(W - 3)):
        x = -(W - 4) / 2 + k
        stick(f'ok_hl_rod{k}', (x, .35, HH), (x, .35, 1.75), .006, STEEL(), rt, 6)
        lathe(f'ok_hl_shade{k}', [(0, .0), (.12, 0), (.07, .14), (0, .16)], (x, .35, 1.6), COPPER(), rt, 20, angle=0)
        cyl(f'ok_hl_bulb{k}', .05, .02, (x, .35, 1.59), M_glow('RsHeat', 0xff7a2a, 8), hl, 12)
    glow_on(hl, .6)
    # plates waiting on the pass
    for k in range(5):
        x = -4 + k * 2.0
        lathe(f'ok_pp{k}', [(0, 0), (.13, 0), (.14, .02), (0, .02)], (x, .35, .99), PLATE(), rt, 24)
        box(f'ok_food{k}', (.08, .06, .03), (x, .35, 1.02), mat('RsFood', 0x8a4a24, 0, .6), rt, bev=.01)
    # back line
    box('ok_range', (W - 2, .9, .9), (0, 3.4, .45), STEEL(), rt, bev=.01)
    box('ok_hood', (W - 1, 1.2, .8), (0, 3.4, HH - .5), STEEL(), rt, bev=.02)
    box('ok_backsplash', (W, .05, HH), (0, 3.95, HH / 2), mat('RsSubway', 0xf2f0ea, 0, .25, coat=.5), rt)
    burners = [];
    for k in range(6):
        x = -5 + k * 2.0; burners.append((x, 3.3))
        cyl(f'ok_pan{k}', .16, .06, (x, 3.3, .92), COPPER(), rt, 24)
        stick(f'ok_pan_h{k}', (x, 3.14, .96), (x, 2.8, .99), .012, STEEL(), rt, 6)
        fl = node(f'ok_fire{k}', rt, (x, 3.3, .98)); fl.scale = OFF
        lathe(f'ok_fire_m{k}', [(0, 0), (.14, .08), (.2, .3), (.12, .6), (0, .8)], (0, 0, 0), M_glow('RsFire', 0xff8a1a, 16), fl, 14)
        lathe(f'ok_fire_c{k}', [(0, 0), (.08, .06), (.1, .25), (0, .45)], (0, 0, 0), M_glow('RsFireCore', 0xfff0a0, 26), fl, 10)
        if k in (1, 4):
            kk = [(0, OFF)]
            for t in t_fl: kk += [(t + k * .2, OFF), (t + k * .2 + .1, (1.3, 1.3, 1.6)), (t + k * .2 + .5, (1, 1, 1)), (t + k * .2 + .9, OFF)]
            kk.append((8.0, OFF)); clip(fl, 'flambe', 'scale', kk)
        else:
            clip(fl, 'flambe', 'scale', [(0, (.35, .35, .3)), (.4 + k * .1, (.4, .4, .38)), (8.0, (.35, .35, .3))])
    # hanging copper pans on a rail
    stick('ok_rail', (-W / 2 + 1, 2.0, 2.6), (W / 2 - 1, 2.0, 2.6), .02, STEEL(), rt, 8)
    for k in range(10):
        x = -W / 2 + 1.6 + k * (W - 3.2) / 9; r = .1 + .04 * (k % 3)
        stick(f'ok_hook{k}', (x, 2.0, 2.6), (x, 2.0, 2.4), .005, STEEL(), rt, 4)
        cyl(f'ok_hpan{k}', r, .05, (x, 2.02, 2.4 - 2 * r), COPPER(), rt, 20, rot=(U, 0, 0))
    for k, (x, y, yaw) in enumerate(((-4, 2.6, math.pi), (0, 2.6, math.pi), (4, 2.6, math.pi), (-1.5, .95, 0), (2.5, .95, 0))):
        chef(rt, f'ok_chef{k}', (x, y, 0), yaw, k)

def kitchen_prop(rt): kitchen(rt, 10.0, (1.0, 4.0)); finish(1.0)

def onyx_bar(rt, L=8.0):
    """bar counter along x, customer side -y; backlit onyx front, bottle wall behind at y=+2"""
    ON = mat('RsOnyx', 0x2a1a0a, 0, .3, emit=0xffffff, emit_s=1.6, tex='onyx_backlit.jpg', emit_tex=True)
    g = node('ob_glow', rt)
    f = box('ob_front', (L, .06, 1.05), (0, -.32, .525), ON, g); uv_box(f, 1.2)
    glow_on(g, .3)
    box('ob_body', (L, .6, 1.05), (0, 0, .525), WALNUT(), rt)
    box('ob_top', (L + .2, .8, .06), (0, -.05, 1.08), mat('RsBarTop', 0x14100c, 0, .15, coat=.8), rt, bev=.01)
    stick('ob_rail', (-L / 2, -.42, .18), (L / 2, -.42, .18), .02, BRASS(), rt, 8)
    for k in range(int(L / .8)):
        x = -L / 2 + .4 + k * .8
        st = node(f'ob_stool{k}', rt, (x, -.85, 0))
        cyl(f'ob_st_seat{k}', .2, .08, (0, 0, .76), mat('RsStoolLeather', 0x3a2416, 0, .5), st, 24, bev=.02)
        stick(f'ob_st_pole{k}', (0, 0, 0), (0, 0, .76), .025, BRASS(), st, 8)
        cyl(f'ob_st_base{k}', .2, .02, (0, 0, 0), BRASS(), st, 24)
        torus(f'ob_st_ring{k}', .17, .01, (0, 0, .3), BRASS(), st, 24, 6)
    # back bar
    box('ob_back_counter', (L, .5, .9), (0, 1.9, .45), WALNUT(), rt)
    bw = node('ob_bottlewall', rt)
    box('ob_mirror', (L, .03, 2.2), (0, 2.15, 2.0), mat('RsBronzeMirror', 0x8a6a48, 1, .08), rt)
    shelves = [aabb((L, .3, .03), (0, 2.0, 1.25 + k * .55)) for k in range(4)]
    gen_boxes('ob_shelves', shelves, mat('RsShelfGlass', 0xdfe8e4, 0, .05, alpha=.5), rt)
    lights = [aabb((L, .02, .02), (0, 2.12, 1.28 + k * .55)) for k in range(4)]
    gen_boxes('ob_shelf_led', lights, M_glow('RsShelfLED', 0xffb060, 8), bw); glow_on(bw, .5)
    rnd = random.Random(8); cols = [0x6a3a12, 0x2a5a2a, 0xd8d0b0, 0x3a1a0e, 0x8a6020, 0x1a2a3a]
    for row in range(4):
        x = -L / 2 + .15
        while x < L / 2 - .15:
            c = rnd.choice(cols); h = rnd.uniform(.22, .34)
            lathe(f'ob_b{row}_{x:.2f}', [(0, 0), (.035, 0), (.035, h * .65), (.012, h * .8), (.012, h), (0, h)], (x, 2.0, 1.27 + row * .55),
                  mat(f'RsBottle{c:06x}', c, 0, .05, transm=.6, coat=1), rt, 12)
            x += rnd.uniform(.09, .14)
    # bartender
    chef(rt, 'ob_bartender', (.5, .8, 0), math.pi, 7)
    for o in bpy.data.objects:
        if o.name.startswith('ob_bartender_coat') and o.data.materials: o.data.materials[0] = mat('RsVest', 0x15161a, 0, .6)
        if o.name.startswith('ob_bartender_toque'): o.scale = OFF

def bar_prop(rt): onyx_bar(rt, 5.6); finish(1.0)

def vip_table(rt, seats=8, R=1.05, seed=4, diners=1.0):
    rnd = random.Random(seed); h = .76
    lathe('vt_cloth', [(0, 0), (R + .15, 0), (R + .17, .02), (R + .1, h - .02), (R, h), (0, h)], (0, 0, 0), CLOTH(), rt, 64)
    ls = node('vt_susan', rt, (0, 0, h))
    cyl('vt_glass', .55, .02, (0, 0, 0), GLASS(), ls, 48)
    dishes = [(0x8a3a1a, .12), (0x3f7a2a, .1), (0xe0b060, .11), (0xa02a1a, .09), (0xf0e6d0, .1)]
    for k, (c, r) in enumerate(dishes):
        a = k * 2 * math.pi / len(dishes)
        p = (math.cos(a) * .35, math.sin(a) * .35, .02)
        lathe(f'vt_bowl{k}', [(0, 0), (r * .6, 0), (r, r * .5), (r * .95, r * .5), (0, r * .1)], p, PLATE(), ls, 24)
        cyl(f'vt_food{k}', r * .85, r * .2, (p[0], p[1], p[2] + r * .25), mat(f'RsDish{c:06x}', c, 0, .5), ls, 20)
    clip(ls, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (8.0, (0, 0, 2 * math.pi))], linear=True)
    roses(rt, 'vt_roses', (0, 0, h + .02), 9, seed)
    for k in range(seats):
        a = 2 * math.pi * k / seats; d = Vector((math.cos(a), math.sin(a), 0))
        place_setting(rt, f'vt_ps{k}', d * (R - .25) + Vector((0, 0, h + .005)), d)
        c = bistro_chair(rt, f'vt_ch{k}', tuple(d * (R + .4)), a - U)
        c.scale = (1.1, 1.1, 1.25)
        if rnd.random() < diners: seated_person(rt, f'vt_d{k}', d * (R + .4), a - U, rnd)

def vip_prop(rt): vip_table(rt); finish(1.0)

def string_lights(rt, L=10.0, rows=4, span=6.0, h=3.2, sag=.5):
    g = node('sl_bulbs', rt); bulbs = []
    W = mat('RsWire', 0x111111, 0, .6)
    for r in range(rows):
        y = -span / 2 + r * span / max(rows - 1, 1)
        pts = [(-L / 2 + L * i / 20, y, h - sag * math.sin(math.pi * i / 20)) for i in range(21)]
        tube(f'sl_wire{r}', pts, .006, W, rt, 4)
        for i in range(1, 20):
            p = Vector(pts[i]) + Vector((0, 0, -.06))
            bulbs.append((p, Vector((.03, 0, 0)), Vector((0, .03, 0)), Vector((0, 0, .04))))
    half = [b for k, b in enumerate(bulbs) if k % 2 == 0], [b for k, b in enumerate(bulbs) if k % 2 == 1]
    for k, hb in enumerate(half):
        sg = node(f'sl_set{k}', g)
        gen_boxes(f'sl_b{k}', hb, M_glow('RsBulb', 0xffc878, 12), sg)
        clip(sg, 'twinkle', 'scale', cyck(2, [(1, 1, 1), (.75, .75, .75)] if k else [(.75, .75, .75), (1, 1, 1)]))
    glow_on(g, .4)
    for s in (-1, 1): stick(f'sl_post{s}', (s * L / 2, -span / 2, 0), (s * L / 2, -span / 2, h + .1), .04, mat('RsPost', 0x1a1a1a, .5, .5), rt, 8)

def lights_prop(rt): string_lights(rt); finish(1.0)

def maitre_stand(rt):
    box('md_body', (.7, .45, 1.1), (0, 0, .55), WALNUT(), rt, bev=.02)
    box('md_top', (.8, .55, .04), (0, -.03, 1.12), mat('RsBarTop', 0x14100c, 0, .15, coat=.8), rt, bev=.01, rot=(-.12, 0, 0))
    box('md_book', (.36, .26, .025), (0, -.03, 1.16), mat('RsBook', 0x2a1210, 0, .6), rt, rot=(-.12, 0, 0))
    g = node('md_glow', rt)
    stick('md_lamp_arm', (.28, .1, 1.12), (.28, -.05, 1.4), .008, BRASS(), rt, 6)
    lathe('md_lamp', [(0, 0), (.05, 0), (.03, .06), (0, .07)], (.28, -.05, 1.33), BRASS(), rt, 16)
    cyl('md_bulb', .03, .01, (.28, -.05, 1.325), M_glow('RsLamp', 0xffd090, 8), g, 12)
    glow_on(g, .3)
    t = text('md_logo', 'KURO 72', .09, (0, -.23, .8), mat('RsGoldLogo', 0xd6b25a, 1, .2), rt, .006, 'CENTER')

def maitre_prop(rt): maitre_stand(rt); finish(1.0)

def pendant(rt, name, loc, drop=1.3):
    stick(f'{name}_cord', (loc[0], loc[1], HH), (loc[0], loc[1], HH - drop), .004, mat('RsCord', 0x111111, 0, .6), rt, 4)
    sphere(f'{name}_globe', .16, (loc[0], loc[1], HH - drop - .14), mat('RsOpal', 0xfff2dc, 0, .3, emit=0xffd8a0, emit_s=14), rt, 20, 12)
    cyl(f'{name}_cap', .05, .06, (loc[0], loc[1], HH - drop - .02), BRASS(), rt, 12)

# ---------------------------------------------------------------- the set
def restaurant(rt):
    rnd = random.Random(7)
    box('rs_slab', (2 * HX + 14, HY1 + 1, .6), (-6, HY1 / 2, -.3), mat('RsSlab', 0x4a4c50, 0, .6), rt)
    f = box('rs_floor', (2 * HX, HY1 - 4, .02), (0, (HY1 - 4) / 2, .01), FLOOR(), rt); uv_box(f, 3)
    box('rs_ceiling', (2 * HX + .4, HY1 + .4, .3), (0, HY1 / 2, HH + .15), mat('RsCeil', 0x1c1814, 0, .7), rt)
    # coffered wood slats on the ceiling
    sl = [aabb((.08, HY1 - 4, .15), (x, (HY1 - 4) / 2, HH - .075)) for x in range(-15, 16, 1)]
    gen_boxes('rs_slats', sl, WALNUT(), rt)
    # walls: front wall (y=0) with entrance, back wall behind the kitchen, VIP partition
    walls = [aabb((HX - 1.2, .3, HH), (s * (HX + 1.2) / 2, -.15, HH / 2)) for s in (-1, 1)]
    walls.append(aabb((2.4, .3, HH - 2.8), (0, -.15, 2.8 + (HH - 2.8) / 2)))
    walls.append(aabb((2 * HX, .3, HH), (0, HY1 + .15, HH / 2)))
    walls += [aabb((.25, 8.0, HH), (6.0, 18.0, HH / 2)), aabb((10.0, .25, HH), (11.0, 14.0, HH / 2))]
    walls[-1] = aabb((3.6, .25, HH), (7.8, 14.0, HH / 2)); walls.append(aabb((4.2, .25, HH), (13.9, 14.0, HH / 2)))
    walls.append(aabb((2.2, .25, HH - 2.7), (10.7, 14.0, 2.7 + (HH - 2.7) / 2)))
    gen_boxes('rs_walls', walls, WALL(), rt)
    # wall panelling strips on the front wall (inside face)
    pan = [aabb((.04, .03, HH - .4), (x, .02, HH / 2)) for x in [-15 + k * 1.2 for k in range(12)] + [2 + k * 1.2 for k in range(12)]]
    gen_boxes('rs_panel', pan, BRASS(), rt)
    # warm cove light along the ceiling edges and wall washers, so the room reads at night
    cv = node('rs_cove', rt)
    cove = [aabb((2 * HX - .4, .08, .04), (0, .25, HH - .35)), aabb((2 * HX - .4, .08, .04), (0, HY1 - .25, HH - .35))]
    cove += [aabb((.08, HY1 - .5, .04), (s * (HX - .25), HY1 / 2, HH - .35)) for s in (-1, 1)]
    cove += [aabb((.3, .04, .5), (x, .1, 2.2)) for x in (-14.4, -12, -9.6, -7.2, -4.8, 4.8, 7.2, 9.6, 12, 14.4)]
    gen_boxes('rs_cove_led', cove, M_glow('RsCove', 0xffb870, 10), cv); glow_on(cv, .3)
    # entrance doors (y=0) + maitre d'
    for s in (-1, 1):
        d = node(f'rs_door{s}', rt, (s * 1.2, 0, 0))
        box(f'rs_door_m{s}', (1.18, .08, 2.78), (-s * .59, 0, 1.39), WALNUT(), d, bev=.01)
        stick(f'rs_door_pull{s}', (-s * 1.0, -.08, .9), (-s * 1.0, -.08, 1.7), .015, BRASS(), d, 8)
        clip(d, 'open', 'rotation_euler', [(0, (0, 0, 0)), (GO, (0, 0, 0)), (GO + 1.2, (0, 0, -s * 1.6))])
        clip(d, 'flythrough', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.0, (0, 0, -s * 1.6)), (40, (0, 0, -s * 1.6))])
    place(maitre_stand, rt, 'rs_maitre', (2.6, 1.6, 0), rz=-.5)
    # glass walls both sides (x = -HX to the terrace, x = +HX VIP/bar view)
    gl, mu = [], []
    for s in (-1, 1):
        gl.append(aabb((.03, HY1, HH), (s * HX, HY1 / 2, HH / 2)))
        mu += [aabb((.1, .1, HH), (s * HX, y, HH / 2)) for y in range(0, 27, 2)]
    gen_boxes('rs_glass', gl, GLASS(), rt); gen_boxes('rs_mull', mu, mat('RsMull', 0x1a1a1a, .6, .4), rt)
    # pendants over the dining room
    for ix, x in enumerate((-13, -10, -7, -4, -1, 2)):
        for iy, y in enumerate((5, 9, 13, 17)):
            pendant(rt, f'rs_pd{ix}_{iy}', (x, y), 1.4 + .2 * ((ix + iy) % 2))
    # dining tables: a grid of two- and four-tops, some with diners
    k = 0
    for ix, x in enumerate((-13, -10, -7, -4, -1, 2)):
        for iy, y in enumerate((5, 9, 13, 17)):
            if (x, y) in ((2, 5),): continue
            four = (ix + iy) % 3 == 0
            place(fine_table, rt, f'rs_t{k}', (x, y, 0), rz=0, W=1.1 if four else .8, D=1.1 if four else .8,
                  seats=4 if four else 2, diners=.6 if (ix + iy) % 2 else .25, seed=k)
            k += 1
    # banquette along the front wall
    box('rs_banq_seat', (8, .7, .45), (-11, .7, .225), VELVET(), rt, bev=.04)
    box('rs_banq_back', (8, .25, .7), (-11, .2, .8), VELVET(), rt, bev=.05)
    # open kitchen at the back (y 20..26)
    kn = node('rs_kitchen', rt, (-4.0, 21.6, 0)); kitchen(kn, 18.0)
    kl = node('rs_kitchen_light', rt)
    gen_boxes('rs_kitchen_panels', [aabb((1.6, .5, .03), (x, y, HH - .03)) for x in (-11, -7, -3, 1, 4) for y in (22.6, 24.4)], M_glow('RsKitchenPanel', 0xf6fbff, 9), kl)
    glow_on(kl, .4)
    # bar on the right front (x 7..15, y 4..10)
    bn = node('rs_bar', rt, (11.0, 7.0, 0)); onyx_bar(bn, 7.2)
    # VIP room (x 6..16, y 14..26): sliding doors at y 14, x 9.6..11.8
    for s in (-1, 1):
        d = node(f'rs_vip_door{s}', rt, (10.7 + s * .55, 14.0, 0))
        box(f'rs_vip_door_m{s}', (1.1, .06, 2.65), (0, -.15, 1.33), WALNUT(), d, bev=.01)
        clip(d, 'open', 'location', [(0, (10.7 + s * .55, 14, 0)), (GO, (10.7 + s * .55, 14, 0)), (GO + 1.5, (10.7 + s * 1.65, 14, 0))])
        clip(d, 'flythrough', 'location', [(0, (10.7 + s * .55, 14, 0)), (29.0, (10.7 + s * .55, 14, 0)), (30.5, (10.7 + s * 1.65, 14, 0)), (40, (10.7 + s * 1.65, 14, 0))])
    vf = box('rs_vip_floor', (9.8, 12, .02), (11, 20, .015), mat('RsVipCarpet', 0x3a1a1a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.5), rt)
    place(vip_table, rt, 'rs_vip_table', (11.0, 20.0, 0))
    cn = node('rs_vip_chand', rt, (11.0, 20.0, HH - .05)); cascade_chandelier(cn, .8, 1.3, 70, 5)
    vl = node('rs_vip_light', rt)
    gen_boxes('rs_vip_cove', [aabb((9.4, .06, .04), (11, 14.3, HH - .3)), aabb((9.4, .06, .04), (11, 25.7, HH - .3)), aabb((.06, 11.2, .04), (6.3, 20, HH - .3))]
              + [aabb((.25, .04, .4), (x, 25.75, 2.1)) for x in (8, 11, 14)], M_glow('RsCove', 0xffb870, 10), vl)
    glow_on(vl, .5)
    from a_museum import framed_painting
    place(framed_painting, rt, 'rs_vip_art', (6.15, 20.0, 1.8), rz=-U, W=2.4, H=1.4)
    box('rs_vip_side', (2.0, .5, .85), (14.5, 25.4, .425), WALNUT(), rt)
    # terrace (x -24..-16) with string lights, planters, tables
    box('rs_terrace', (8, HY1, .1), (-20, HY1 / 2, -.05), mat('RsDeck', 0x6a5040, 0, .7), rt)
    gb = [aabb((.03, HY1, 1.1), (-24, HY1 / 2, .55)), aabb((8, .03, 1.1), (-20, 0, .55)), aabb((8, .03, 1.1), (-20, HY1, .55))]
    gen_boxes('rs_balustrade', gb, GLASS(), rt)
    sn = node('rs_strings', rt, (-20, 13, 0), (0, 0, U)); string_lights(sn, 24.0, 4, 7.0, 3.4)
    for k in range(4):
        place(fine_table, rt, f'rs_tt{k}', (-20, 4 + k * 6, 0), W=.8, D=.8, seats=2, diners=.5 if k % 2 else 0, seed=40 + k)
    for k in range(6):
        p = node(f'rs_planter{k}', rt, (-23.4, 2 + k * 4.4, 0))
        box(f'rs_pl_box{k}', (.8, 1.6, .7), (0, 0, .35), mat('RsPlanter', 0x2a2a2a, 0, .6), p)
        for j in range(5):
            sphere(f'rs_pl_bush{k}_{j}', .3 + .1 * (j % 2), (rnd.uniform(-.2, .2), -.6 + j * .3, .85), mat('RsBush', 0x2a5226, 0, .8), p, 12, 8)
    # terrace door gap: leave glass as is (sliding) — a door frame for the eye
    box('rs_terr_frame', (.12, 2.4, .12), (-HX, 10, 2.7), mat('RsMull', 0x1a1a1a, .6, .4), rt)
    # props on tables for the drama beats: splash, cloche, ring box
    sp = node('rs_splash', rt, (-7.0, 13.4, 0)); water_splash(sp, 30.0)
    cl = node('rs_cloche', rt, (-4.0, 9.0, .77)); cloche(cl, GO)
    rb = node('rs_ring', rt, (-10.0, 9.0, .775)); ring_box(rb, GO)
    # city far below
    cc = node('rs_city', rt, (0, 13, 0)); city_towers(cc, 260, 60, 420, -230.0, seed=9, exclude=lambda x, y: abs(x) < 40 and abs(y) < 30)
    E = 1.65
    flycam(rt, [(0, (0, -3.0, E), (U, 0, 0)), (2.5, (0, .8, E), (U, 0, 0)), (6.0, (-2.5, 4.0, E), (U, 0, .35)), (10.0, (-5.5, 10.5, E), (U, 0, .1)),
                (14.0, (-5.5, 16.0, E), (U - .05, 0, 0)), (18.0, (-3.0, 19.0, E), (U - .08, 0, -.4)), (22.0, (3.0, 12.0, E), (U, 0, -1.9)),
                (26.0, (8.5, 9.5, E), (U, 0, -.8)), (29.0, (10.7, 12.0, E), (U, 0, 0)), (32.0, (10.7, 14.6, E), (U, 0, 0)),
                (36.0, (10.9, 16.4, E + .2), (U - .12, 0, 0)), (40.0, (11.0, 17.0, E + .2), (U - .15, 0, .2))])
    finish(2.0)
restaurant.keep_origin = True

ASSETS = {'ka_set_restaurant': restaurant, 'ka_fine_dining_table': fine_table_prop, 'ka_water_splash': splash_prop, 'ka_cloche_reveal': cloche_prop,
          'ka_ring_box_open': ring_prop, 'ka_open_kitchen': kitchen_prop, 'ka_onyx_bar': bar_prop, 'ka_vip_round_table': vip_prop,
          'ka_terrace_string_lights': lights_prop, 'ka_maitre_d_stand': maitre_prop}
if __name__ == '__main__': run(ASSETS)
