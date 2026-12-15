"""Set H2: chaebol group headquarters top floor 'KURO GROUP' (original design), walk-in, made for drama scenes, at night
high above a city. Two elevators open into a black-marble lobby with a gold KURO GROUP logo wall and a reception desk;
glass doors lead to a corridor between a glass-walled boardroom (a 10 m walnut table with 18 high-backed leather
chairs, a 6 m display, a credenza with water jugs) and the chairman's office (a huge walnut desk with a high-backed
leather chair that turns around, bookcases, a desk globe, an awards shelf, a dark leather sofa group, a whisky cart
with a decanter and glasses, a bonsai, art); floor-to-ceiling glass on three sides looks out over a lit city skyline.
Clips: 'illuminate', 'open' (elevator doors slide, 3 s; glass doors), 'turn' (the chairman's chair swivels round to
face the room, 2 s from 3 s), 'twinkle' (city aircraft lights, 2 s loop), 'flythrough' (40 s: elevator doors open ->
lobby -> corridor -> look into the boardroom -> into the chairman's office -> the chair turns round).
Props also exported alone: ka_boardroom_table (with chairs), ka_chairman_desk, ka_executive_chair ('turn'),
ka_elevator_doors ('open'), ka_whisky_cart, ka_logo_reception, ka_city_night_towers ('twinkle').
run: python3 a_set_hq.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb
from a_set_datacenter import quad
from a_set_mansion import lounge_sofa_set, GLASS, BRASS, WALNUT, DMARBLE, STEEL

U = math.pi / 2
GO = 3.0
HX, HY0, HY1, HH = 18.0, 0.0, 30.0, 4.2
LEATHER_D = lambda: mat('HqLeather', 0x2a1c16, 0, .45, ntex='leather_brown_nrm.jpg', nstr=.6, coat=.2)
GOLDM = lambda: mat('HqGold', 0xd8b04a, 1, .18)
CARPET = lambda: mat('HqCarpet', 0x2b2d33, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=.6)
WALLD = lambda: mat('HqWall', 0x3a3632, 0, .6)

def exec_chair(rt, t0=GO, turn=True, s=1.0):
    """high-backed leather chair; seat faces local -y; 'turn' swivels it from facing +y to -y"""
    base = node('ec_base', rt)
    for k in range(5):
        a = k * 2 * math.pi / 5
        stick(f'ec_leg{k}', (0, 0, .1), (math.cos(a) * .34, math.sin(a) * .34, .06), .025, BRASS(), base, 6)
        sphere(f'ec_wheel{k}', .035, (math.cos(a) * .34, math.sin(a) * .34, .035), mat('HqWheel', 0x111111, 0, .4), base, 8, 6)
    cyl('ec_post', .035, .35, (0, 0, .1), BRASS(), base, 12)
    sw = node('ec_swivel', rt, (0, 0, .45))
    L = LEATHER_D()
    box('ec_seat', (.62, .58, .14), (0, -.02, .05), L, sw, bev=.05, seg=3)
    box('ec_back', (.62, .14, .95), (0, .27, .6), L, sw, bev=.06, seg=3).rotation_euler = (-.12, 0, 0)
    for r in range(4): box(f'ec_tuft{r}', (.5, .02, .03), (0, .2 - r * .002, .3 + r * .2), mat('HqTuft', 0x1a110d, 0, .5), sw).rotation_euler = (-.12, 0, 0)
    box('ec_head', (.5, .16, .22), (0, .33, 1.12), L, sw, bev=.06, seg=3)
    for x in (-1, 1):
        box(f'ec_arm{x}', (.1, .48, .08), (x * .34, -.02, .28), L, sw, bev=.03)
        stick(f'ec_armp{x}', (x * .34, .1, .05), (x * .34, .05, .24), .015, BRASS(), sw, 6)
    if turn:
        clip(sw, 'turn', 'rotation_euler', [(0, (0, 0, math.pi)), (t0, (0, 0, math.pi)), (t0 + 2.0, (0, 0, 0))])
    return sw

def chair_prop(rt): exec_chair(rt, 1.0); rest(0)

def boardroom_table(rt, L=10.0, W=2.0, n=8):
    t = box('bt_top', (W, L, .08), (0, 0, .74), WALNUT(), rt, bev=.02); uv_box(t, 1.2)
    box('bt_inlay', (.12, L - .4, .005), (0, 0, .781), DMARBLE(), rt)
    for s in (-1, 1): box(f'bt_ped{s}', (1.0, .5, .7), (0, s * (L / 2 - 1.2), .35), DMARBLE(), rt)
    box('bt_spine', (.3, L - 3, .5), (0, 0, .35), DMARBLE(), rt)
    for i in range(n):
        y = -L / 2 + .9 + i * (L - 1.8) / (n - 1)
        for s in (-1, 1):
            c = node(f'bt_chair{i}{s}', rt, (s * (W / 2 + .5), y, 0), (0, 0, -s * U))
            exec_chair(c, turn=False)
            box(f'bt_pad{i}{s}', (.32, .23, .01), (s * (W / 2 - .3), y, .785), mat('HqPad', 0x1a1a1a, 0, .7), rt)
            box(f'bt_pen{i}{s}', (.01, .14, .01), (s * (W / 2 - .18), y + .08, .79), GOLDM(), rt)
            lathe(f'bt_glass{i}{s}', [(0, 0), (.035, 0), (.04, .11), (0, .1)], (s * (W / 2 - .3), y - .22, .78), GLASS(), rt, 12)
    for s in (-1, 1):
        c = node(f'bt_head{s}', rt, (0, s * (L / 2 + .55), 0), (0, 0, 0 if s > 0 else math.pi))
        exec_chair(c, turn=False)
    for k in range(3):
        lathe(f'bt_jug{k}', [(0, 0), (.06, 0), (.07, .15), (.05, .24), (.055, .27), (0, .26)], (0, -3 + k * 3, .78), GLASS(), rt, 16)

def table_prop(rt): boardroom_table(rt, 5.0, 1.6, 4); rest(0)

def chairman_desk(rt):
    """desk faces -y (the visitor side); chair side +y"""
    t = box('cd_top', (3.4, 1.3, .08), (0, 0, .76), WALNUT(), rt, bev=.02); uv_box(t, 1.2)
    box('cd_leather', (1.4, .6, .005), (0, .2, .802), LEATHER_D(), rt)
    for s in (-1, 1):
        p = box(f'cd_ped{s}', (.9, 1.2, .72), (s * 1.2, 0, .36), WALNUT(), rt, bev=.01); uv_box(p, 1.2)
        for k in range(3): box(f'cd_drawer{s}{k}', (.3, .02, .02), (s * 1.2, .61, .2 + k * .2), GOLDM(), rt)
    box('cd_modesty', (1.5, .06, .6), (0, -.6, .42), WALNUT(), rt)
    box('cd_nameplate', (.5, .08, .1), (0, -.45, .85), GOLDM(), rt, rot=(-.4, 0, 0))
    text('cd_name', 'CHAIRMAN', .045, (0, -.5, .86), mat('HqBlack', 0x111111, 0, .4), rt, .003, rot=(U - .4, 0, 0))
    box('cd_folder', (.4, .3, .02), (-.5, .1, .81), mat('HqFolder', 0x7a1f2a, 0, .6), rt)
    box('cd_pen', (.15, .015, .015), (-.2, .25, .81), GOLDM(), rt)
    m = node('cd_mon', rt, (.7, .35, .8), (0, 0, math.pi + .2))
    box('cd_monb', (.7, .04, .42), (0, 0, .35), mat('HqMon', 0x111214, .3, .4), m)
    gl = node('cd_glow', m)
    quad('cd_scr', .66, .38, mat('HqScr', 0x000000, 0, .2, emit=0xffffff, emit_s=1.0, tex='market_wall.jpg', emit_tex=True), gl, (0, -.025, .16))
    glow_on(gl, .5)
    lathe('cd_lampbase', [(0, 0), (.1, 0), (.03, .05), (.02, .45), (0, .45)], (-1.3, .35, .8), BRASS(), rt, 16)
    lg = node('cd_lampg', rt)
    cyl('cd_lampshade', .16, .18, (-1.3, .35, 1.2), M_glow('HqShade', 0x2e6a46, 1.5), lg, 24, r2=.12)
    glow_on(lg, .3)

def desk_prop(rt):
    chairman_desk(rt); c = node('dp_chair', rt, (0, 1.1, 0)); exec_chair(c, 1.0); finish(1.0)

def elevator_doors(rt, t0=GO, name='ev'):
    for s in (-1, 1): box(f'{name}_jamb{s}', (.15, .3, 2.6), (s * .925, .15, 1.3), BRASS(), rt)
    box(f'{name}_header', (2.0, .3, .45), (0, .15, 2.825), BRASS(), rt)
    box(f'{name}_shaft', (1.7, .02, 2.5), (0, .01, 1.25), mat('HqShaft', 0x1a1a1a, 0, .6), rt)
    g = node(f'{name}_cablight', rt); box(f'{name}_cabl', (1.5, .02, 2.3), (0, .03, 1.25), M_glow('HqCab', 0xffe6c0, 2), g); glow_on(g, .2)
    for s in (-1, 1):
        d = node(f'{name}_door{s}', rt, (s * .42, .33, 0))
        box(f'{name}_leaf{s}', (.84, .05, 2.5), (0, 0, 1.25), mat('HqSteelDoor', 0x9a9690, 1, .25), d)
        clip(d, 'open', 'location', [(0, (s * .42, .33, 0)), (t0, (s * .42, .33, 0)), (t0 + 1.5, (s * 1.25, .33, 0))])
    box(f'{name}_ind', (.4, .03, .1), (0, .32, 2.82), M_glow('HqInd', 0xffb040, 3), rt)

def elevator_prop(rt): elevator_doors(rt, 1.0); finish(.5)

def whisky_cart(rt):
    for z in (.25, .75):
        box(f'wc_shelf{z}', (.8, .45, .03), (0, 0, z), GLASS(), rt)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'wc_leg{sx}{sy}', (sx * .38, sy * .2, 0), (sx * .38, sy * .2, .85), .012, BRASS(), rt, 6)
    stick('wc_handle', (-.38, -.24, .85), (-.38, .24, .85), .012, BRASS(), rt, 6)
    AMB = mat('HqWhisky', 0xb5651d, 0, .05, transm=.8, alpha=.85, ior=1.4)
    lathe('wc_decanter', [(0, 0), (.08, 0), (.09, .02), (.09, .16), (.05, .2), (.03, .22), (.03, .26), (0, .26)], (-.15, 0, .765), GLASS(), rt, 24)
    lathe('wc_whisky', [(0, 0), (.083, 0), (.083, .12), (0, .12)], (-.15, 0, .77), AMB, rt, 24)
    sphere('wc_stopper', .035, (-.15, 0, 1.05), GLASS(), rt, 12, 8)
    for k in range(3):
        x = .12 + k * .1
        lathe(f'wc_tumbler{k}', [(0, 0), (.035, 0), (.04, .08), (0, .075)], (x, .1, .765), GLASS(), rt, 16)
    lathe('wc_ice', [(0, 0), (.06, 0), (.07, .1), (.07, .12), (0, .12)], (.2, -.12, .765), BRASS(), rt, 16)
    for k, c in enumerate((0x2a5a2a, 0x7a2a1a)):
        lathe(f'wc_bottle{k}', [(0, 0), (.04, 0), (.04, .2), (.015, .26), (.015, .3), (0, .3)], (-.2 + k * .15, 0, .265), mat(f'HqBottle{k}', c, .1, .15, coat=.8), rt, 16)

def cart_prop(rt): whisky_cart(rt); rest(0)

def logo_reception(rt):
    """gold logo on a black marble wall + curved reception desk; faces -y"""
    w = box('lr_wall', (6.0, .3, 3.6), (0, .15, 1.8), DMARBLE(), rt); uv_box(w, 2)
    text('lr_logo', 'KURO GROUP', .55, (0, -.02, 2.4), GOLDM(), rt, .05)
    g = node('lr_glow', rt); box('lr_halo', (5.6, .02, .02), (0, -.01, 3.5), M_glow('HqHalo', 0xffd49a, 6), g); glow_on(g, .3)
    lathe('lr_desk', [(1.4, 0), (1.5, 0), (1.5, 1.1), (1.2, 1.15), (1.2, .75), (1.4, .75)], (0, -1.6, 0), WALNUT(), rt, 48, smooth=False)
    box('lr_cut', (3.2, 1.6, .02), (0, -.6, .01), CARPET(), rt)

def logo_prop(rt): logo_reception(rt); finish(1.0)

def city_towers(rt, n=160, R0=60.0, R1=400.0, base=-150.0, seed=4, exclude=None):
    """night skyline: towers with lit-window texture on all sides, aircraft lights that blink"""
    rnd = random.Random(seed)
    WIN = mat('HqCityWin', 0x0d1018, 0, .5, emit=0xffffff, emit_s=1.4, tex='facade_night_col.jpg', emit_tex=True)
    items, tops = [], []
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = R0 + (R1 - R0) * rnd.random() ** .7
        x, y = r * math.cos(a), r * math.sin(a)
        w, d = rnd.uniform(15, 35), rnd.uniform(15, 35); h = rnd.uniform(140, 260) if rnd.random() < .3 else rnd.uniform(60, 170)
        if exclude and exclude(x, y): continue
        items.append(aabb((w, d, h), (x, y, base + h / 2)))
        if h > 140: tops.append((Vector((x, y, base + h + 1.5)), Vector((.8, 0, 0)), Vector((0, .8, 0)), Vector((0, 0, .8))))
    for k in range(n // 2):  # far ring: low wide blocks that fill the horizon line
        a = rnd.uniform(0, 2 * math.pi); r = R1 * rnd.uniform(1.0, 1.5)
        w, d, h = rnd.uniform(30, 60), rnd.uniform(30, 60), rnd.uniform(110, 190)
        items.append(aabb((w, d, h), (r * math.cos(a), r * math.sin(a), base + h / 2)))
    o = gen_boxes('ct_towers', items, WIN, rt); uv_box(o, 18.0)
    box('ct_ground', (1000, 1000, 1), (0, 0, base - .5), mat('HqGround', 0x1a1c22, 0, .8, emit=0x332a20, emit_s=.3), rt)
    if tops:
        g = node('ct_aircraft', rt)
        gen_boxes('ct_red', tops, M_glow('HqRed', 0xff2a1a, 20), g)
        clip(g, 'twinkle', 'scale', cyck(2, [(1, 1, 1), (1, 1, 1), (.001, .001, .001), (.001, .001, .001)]))

def city_prop(rt): city_towers(rt, 80, 20, 200, 0); finish(1.0)

def hq(rt):
    rnd = random.Random(5)
    # floor slab and ceiling
    box('hq_slab', (2 * HX + 1, HY1 - HY0 + 1, .6), (0, (HY0 + HY1) / 2, -.3), mat('HqSlab', 0x55575c, 0, .6), rt)
    f1 = box('hq_lobby_floor', (12, 8, .02), (0, 4, .01), DMARBLE(), rt); uv_box(f1, 2)
    box('hq_carpet', (2 * HX, HY1 - 8, .02), (0, 19, .01), CARPET(), rt)
    box('hq_ceiling', (2 * HX + 1, HY1 - HY0 + 1, .3), (0, (HY0 + HY1) / 2, HH + .15), mat('HqCeil', 0xe8e6e2, 0, .8), rt)
    lg = node('hq_lines', rt)
    L = []
    for x in (-14, -10, -6):
        L.append(aabb((.06, 18, .02), (x, 19, HH - .01)))
    for x in (6, 10, 14):
        L.append(aabb((.06, 18, .02), (x, 19, HH - .01)))
    L.append(aabb((.06, 20, .02), (0, 19, HH - .01)))
    L += [aabb((8, .06, .02), (0, y, HH - .01)) for y in (2, 4, 6)]
    for x in (-16, -12, -8, -4, 4, 8, 12, 16):
        for y in (11, 15, 19, 23, 27):
            L.append(aabb((.22, .22, .02), (x, y, HH - .01)))
    L += [aabb((.22, .22, .02), (x, y, HH - .01)) for x in (-4.5, 4.5) for y in (2, 6)]
    gen_boxes('hq_linear', L, M_glow('HqLinear', 0xfff1e0, 14), lg); glow_on(lg, .2)
    # exterior glass on three sides (x = +-HX, y = HY1) + mullions; the back (y = 0) is the core wall
    gl, mu = [], []
    for s in (-1, 1):
        gl.append(aabb((.03, HY1 - HY0, HH), (s * HX, (HY0 + HY1) / 2, HH / 2)))
        mu += [aabb((.1, .1, HH), (s * HX, y, HH / 2)) for y in range(0, 31, 3)]
    gl.append(aabb((2 * HX, .03, HH), (0, HY1, HH / 2)))
    mu += [aabb((.1, .1, HH), (x, HY1, HH / 2)) for x in range(-18, 19, 3)]
    gen_boxes('hq_curtainwall', gl, GLASS(), rt)
    gen_boxes('hq_mullions', mu, STEEL(), rt)
    core = [aabb((2 * HX, .5, HH), (0, -.25, HH / 2))]
    # lobby side walls (x = +-6, y 0..8) and the partition at y 8 with a 2.4 m door gap
    core += [aabb((.25, 8, HH), (s * 6, 4, HH / 2)) for s in (-1, 1)]
    core += [aabb((4.8, .25, HH), (s * 3.6, 8, HH / 2)) for s in (-1, 1)]
    core += [aabb((2.4, .25, HH - 2.8), (0, 8, 2.8 + (HH - 2.8) / 2))]
    gen_boxes('hq_core', core, WALLD(), rt)
    # side spaces beside the lobby (x 6..18 and -18..-6, y 0..8): closed rooms, plain walls facing them
    core2 = [aabb((12, .25, HH), (s * 12, 8, HH / 2)) for s in (-1, 1)]
    gen_boxes('hq_core2', core2, WALLD(), rt)
    # elevators
    for k, x in enumerate((-4.0, -1.2)):
        e = node(f'hq_elev{k}', rt, (x, .0, 0)); elevator_doors(e, GO, f'ev{k}')
    # flythrough door keys on elevator 0: reuse the 'open' timing by adding a flythrough clip
    for s in (-1, 1):
        d = bpy.data.objects.get(f'ev0_door{s}')
        if d: clip(d, 'flythrough', 'location', [(0, (s * .42, .33, 0)), (1.0, (s * .42, .33, 0)), (2.5, (s * 1.25, .33, 0)), (40, (s * 1.25, .33, 0))])
    lr = node('hq_reception', rt, (5.6, 4.0, 0), (0, 0, -U)); logo_reception(lr)
    for k, x in enumerate((-5.3, 5.3)):
        from a_museum import potted_palm
        place(potted_palm, rt, f'hq_palm{k}', (x, 1.0, 0), sc=.8)
    # glass doors at y 8
    for s in (-1, 1):
        d = node(f'hq_gdoor{s}', rt, (s * .6, 8.0, 0))
        box(f'hq_gdoor_glass{s}', (1.15, .03, 2.7), (0, 0, 1.4), GLASS(), d)
        box(f'hq_gdoor_pull{s}', (.03, .08, 1.2), (-s * .45, -.06, 1.2), BRASS(), d)
        clip(d, 'open', 'location', [(0, (s * .6, 8, 0)), (GO + 1.5, (s * .6, 8, 0)), (GO + 2.5, (s * 1.7, 8, 0))])
        clip(d, 'flythrough', 'location', [(0, (s * .6, 8, 0)), (6.0, (s * .6, 8, 0)), (7.0, (s * 1.7, 8, 0)), (40, (s * 1.7, 8, 0))])
    # corridor glass walls with a frosted band (boardroom x -2, office x 2)
    gw, band = [], []
    for s in (-1, 1):
        for y0, y1 in ((8.2, 11.0), (12.6, HY1)):
            gw.append(aabb((.03, y1 - y0, HH), (s * 2.0, (y0 + y1) / 2, HH / 2)))
            band.append(aabb((.04, y1 - y0, .08), (s * 2.0, (y0 + y1) / 2, 1.3)))
        gw.append(aabb((.03, 1.6, HH - 2.6), (s * 2.0, 11.8, 2.6 + (HH - 2.6) / 2)))
    gen_boxes('hq_glasswalls', gw, GLASS(), rt)
    gen_boxes('hq_frost', band, mat('HqFrost', 0x8a8f96, .6, .3), rt)
    # boardroom (left)
    bt = node('hq_board', rt, (-10.0, 19.0, 0)); boardroom_table(bt)
    dsp = node('hq_display', rt, (-10.0, 8.2, 0), (0, 0, math.pi))
    box('hq_disp_frame', (6.2, .08, 2.2), (0, 0, 2.0), mat('HqMon', 0x111214, .3, .4), dsp)
    dg = node('hq_disp_glow', dsp)
    quad('hq_disp_scr', 6.0, 2.0, mat('HqDisp', 0x000000, 0, .2, emit=0xffffff, emit_s=1.0, tex='market_wall.jpg', emit_tex=True), dg, (0, -.05, 1.0))
    glow_on(dg, .4)
    box('hq_credenza', (4.0, .5, .8), (-16.5, 19.0, .4), WALNUT(), rt, rot=(0, 0, U))
    # chairman's office (right)
    cd = node('hq_cdesk', rt, (10.0, 25.2, 0)); chairman_desk(cd)
    ch = node('hq_cchair', rt, (10.0, 26.4, 0)); sw = exec_chair(ch, GO)
    if sw: clip(sw, 'flythrough', 'rotation_euler', [(0, (0, 0, math.pi)), (34.0, (0, 0, math.pi)), (36.5, (0, 0, 0)), (40, (0, 0, 0))])
    for k in range(2):
        c = node(f'hq_visitor{k}', rt, (9.2 + k * 1.6, 23.6, 0), (0, 0, math.pi));
        box(f'hq_vseat{k}', (.6, .6, .45), (0, 0, .225), LEATHER_D(), c, bev=.04)
        box(f'hq_vback{k}', (.6, .12, .45), (0, .28, .65), LEATHER_D(), c, bev=.04)
    from a_office import bookshelf
    for k in range(6):
        place(bookshelf, rt, f'hq_books{k}', (2.3, 14.6 + k * 1.3, 0), rz=U, sc=1.4)
    from a_study import globe
    place(globe, rt, 'hq_globe', (11.4, 25.0, .8), sc=1.2)
    aw = []
    for k in range(5):
        aw.append(aabb((.15, .15, .3), (2.3, 22.0 + k * .5, 2.1)))
    gen_boxes('hq_awards', aw, GOLDM(), rt)
    box('hq_award_shelf', (.3, 3.0, .04), (2.3, 23.0, 1.93), WALNUT(), rt)
    so = node('hq_sofa', rt, (11.0, 13.5, 0), (0, 0, math.pi)); lounge_sofa_set(so)
    for o in so.children_recursive:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'MnLeather':
            o.data.materials[0] = LEATHER_D()
    place(whisky_cart, rt, 'hq_cart', (16.5, 22.0, 0), rz=-U)
    bon = node('hq_bonsai', rt, (16.8, 28.5, 0))
    box('hq_bon_stand', (.6, .6, .7), (0, 0, .35), DMARBLE(), bon)
    lathe('hq_bon_pot', [(0, 0), (.25, 0), (.28, .12), (0, .12)], (0, 0, .7), mat('HqPot', 0x3a2a20, 0, .5), bon, 24)
    tube('hq_bon_trunk', [(0, 0, .8), (.1, 0, 1.0), (-.05, .05, 1.2), (.12, 0, 1.35)], .04, mat('HqBark', 0x4a3426, 0, .8), bon, 8)
    for k, p in enumerate(((.15, 0, 1.4), (-.12, .05, 1.25), (.05, -.1, 1.5))):
        sphere(f'hq_bon_leaf{k}', .16, p, mat('HqBonLeaf', 0x2e5a26, 0, .7), bon, 12, 8, (1.3, 1.0, .5))
    from a_museum import framed_painting
    place(framed_painting, rt, 'hq_art', (10.0, 8.15, 1.9), rz=math.pi, W=3.2, H=1.8)
    # city outside
    cn = node('hq_city', rt, (0, 15, 0)); city_towers(cn, 260, 60, 420, -150.0, exclude=lambda x, y: abs(x) < 40 and abs(y) < 40)
    E = 1.65
    flycam(rt, [(0, (-4.0, .1, E), (U, 0, 0)), (2.5, (-4.0, 1.4, E), (U, 0, 0)), (5.0, (-1.5, 4.5, E), (U, 0, -.25)), (7.0, (0, 7.0, E), (U, 0, 0)),
                (11.0, (0, 13.0, E), (U, 0, U * .9)), (15.0, (0, 17.0, E), (U, 0, U * .7)), (19.0, (0, 21.0, E), (U, 0, -U * .5)),
                (24.0, (5.0, 21.5, E), (U, 0, -U * .3)), (29.0, (8.5, 20.5, E), (U - .02, 0, -.15)), (34.0, (10.0, 22.2, E - .1), (U - .05, 0, 0)),
                (40.0, (10.0, 23.0, E - .15), (U - .05, 0, 0))])
    finish(2.0)
hq.keep_origin = True

ASSETS = {'ka_set_hq': hq, 'ka_boardroom_table': table_prop, 'ka_chairman_desk': desk_prop, 'ka_executive_chair': chair_prop,
          'ka_elevator_doors': elevator_prop, 'ka_whisky_cart': cart_prop, 'ka_logo_reception': logo_prop, 'ka_city_night_towers': city_prop}
if __name__ == '__main__': run(ASSETS)
