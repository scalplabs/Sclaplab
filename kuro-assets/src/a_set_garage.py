"""Set L: underground car park 'KURO TOWER B3' (original design), walk-in, made for drama scenes (the ambush by the
car, the kidnapping, the confrontation in the headlights). A 40 x 40 m concrete level 3 m high: painted bays and
aisle arrows on a sealed concrete floor, a grid of columns with B3 level signs and red-and-white corner guards, beams,
red sprinkler mains and grey ducts on the ceiling, rows of fluorescent tubes (a few of them flicker), about 30 parked
cars in assorted colours, a black hero sedan whose headlights snap on and which drives down the aisle, a ramp up to
B2 with a clearance bar and a barrier arm, a glass lift vestibule, green exit signs, fire hose cabinets, ceiling
dome cameras that pan, oil stains and puddles.
Clips: 'illuminate', 'flicker' (tubes, irregular 3 s loop), 'pan' (dome cameras, 6 s), 'lights' (the sedan's headlights
come on at 3 s), 'drive' (the sedan drives 24 m down the aisle from 4 s), 'open' (lift doors and barrier, 3 s),
'flythrough' (40 s: down the ramp -> along the aisle between the cars -> the flickering corner -> the sedan's headlights
come on -> back towards the lift).
Props also exported alone: ka_parking_column, ka_flicker_tube_light ('flicker'), ka_dome_cctv ('pan'), ka_exit_sign_glow,
ka_hero_sedan ('lights', 'drive'), ka_garage_ramp, ka_lift_vestibule ('open'), ka_fire_hose_cabinet.
run: python3 a_set_garage.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb
from a_set_mansion import GLASS, STEEL
from a_outdoor import car
from a_city2 import parking_gate
from a_wear import decal

U = math.pi / 2
GO = 3.0
HX, HY0, HY1, HH = 20.0, 0.0, 40.0, 3.0
CONC = lambda: mat('GrConcrete', 0x9a9a96, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.6)
FLOOR = lambda: mat('GrFloor', 0x7a7c7a, 0, .45, coat=.25, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.4)
PAINT_W = lambda: mat('GrLineW', 0xf2f2ee, 0, .6)
PAINT_Y = lambda: mat('GrLineY', 0xf2c230, 0, .5)
RED = lambda: mat('GrRed', 0xc0242a, 0, .45)
CAR_COLS = [0xdfe2e5, 0x1a1c20, 0x7a7e84, 0x2a3a5a, 0x8a1a1a, 0xf2f2f0, 0x3a3a3a, 0x5a6a4a, 0xb8b0a0, 0x22262c]

# ---------------------------------------------------------------- props
def column(rt, label='B3', n=0):
    c = box('pc_shaft', (.7, .7, HH), (0, 0, HH / 2), CONC(), rt); uv_box(c, 2)
    # paint band and corner guards
    box('pc_band', (.72, .72, 1.1), (0, 0, .55), mat('GrColPaint', 0xe8e4d8, 0, .6), rt)
    gs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(5):
                gs.append(aabb((.06, .06, .12), (sx * .34, sy * .34, .12 + k * .24)))
    gen_boxes('pc_guard_r', gs, RED(), rt)
    gen_boxes('pc_guard_w', [aabb((.061, .061, .12), (sx * .34, sy * .34, .24 + k * .24)) for sx in (-1, 1) for sy in (-1, 1) for k in range(4)], PAINT_W(), rt)
    for k, (ax, ay, rz) in enumerate(((0, -.361, 0), (.361, 0, U), (0, .361, math.pi), (-.361, 0, -U))):
        box(f'pc_sign{k}', (.5, .01, .5), (ax, ay, 2.0), mat('GrSignBlue', 0x1a4a8a, 0, .5), rt, rot=(0, 0, rz))
        f = Vector((math.sin(rz), -math.cos(rz), 0)) * .008
        text(f'pc_lbl{k}', label, .26, (ax + f.x, ay + f.y, 1.92), PAINT_W(), rt, .004, 'CENTER', rot=(U, 0, rz))
        text(f'pc_no{k}', f'{chr(65 + n % 6)}-{n:02d}', .08, (ax + f.x, ay + f.y, 1.79), PAINT_W(), rt, .003, 'CENTER', rot=(U, 0, rz))

def column_prop(rt): column(rt); rest(0)

def tube_light(rt, name='tl', flick=None, L=1.25):
    box(f'{name}_housing', (.14, L + .05, .06), (0, 0, -.03), mat('GrHousing', 0xe8eaea, .2, .5), rt)
    g = node(f'{name}_glow', rt)
    for s in (-1, 1): cyl(f'{name}_tube{s}', .016, L, (s * .035, -L / 2, -.07), M_glow('GrTube', 0xeef6ff, 9), g, 8, rot=(-U, 0, 0))
    if flick is not None:
        rnd = random.Random(flick); k = [(0, (1, 1, 1))]; t = 0.0
        while t < 2.8:
            t += rnd.uniform(.05, .4); k.append((t, OFF)); t += rnd.uniform(.03, .15); k.append((t, (1, 1, 1)))
        k.append((3.0, (1, 1, 1))); clip(g, 'flicker', 'scale', k)
    return g

def tube_prop(rt): tube_light(rt, flick=3); rest(0)

def dome_cctv(rt, phase=0.0):
    box('dc_mount', (.16, .16, .04), (0, 0, -.02), mat('GrHousing', 0xe8eaea, .2, .5), rt)
    hd = node('dc_head', rt, (0, 0, -.05))
    sphere('dc_dome', .1, (0, 0, 0), mat('GrDome', 0x15181c, .3, .05, coat=1), hd, 20, 10, (1, 1, .8))
    cyl('dc_ring', .105, .03, (0, 0, -.01), mat('GrHousing', 0xe8eaea, .2, .5), hd, 24)
    sphere('dc_led', .008, (.05, -.06, -.04), M_glow('GrRec', 0xff2020, 6), hd, 8, 4)
    clip(hd, 'pan', 'rotation_euler', [(0, (0, 0, -.9 + phase)), (3, (0, 0, .9 + phase)), (6, (0, 0, -.9 + phase))])

def cctv_prop(rt): dome_cctv(rt); rest(0)

def exit_sign(rt):
    box('es_box', (.42, .1, .2), (0, 0, 0), mat('GrHousing', 0xe8eaea, .2, .5), rt, bev=.01)
    g = node('es_glow', rt)
    box('es_face', (.38, .01, .16), (0, -.052, 0), M_glow('GrExit', 0x18c860, 8), g)
    text('es_txt', 'EXIT', .07, (0, -.06, -.025), mat('GrExitTxt', 0xffffff, 0, .4, emit=0xffffff, emit_s=3), g, .002, 'CENTER')
    glow_on(g, .3)

def exit_prop(rt): exit_sign(rt); finish(1.0)

def recolor(o, col):
    m = mat(f'GrCarPaint{col:06x}', col, .5, .25, coat=1.0)
    for c in o.children_recursive:
        if c.type == 'MESH' and c.data.materials and c.data.materials[0] and c.data.materials[0].name.startswith('CarPaint'):
            c.data.materials[0] = m

def hero_sedan(rt, t_on=GO, t_drive=4.0, dist=24.0):
    """black sedan facing -y; headlights snap on, then it drives dist metres towards -y"""
    body = node('hs_body', rt)
    cn = node('hs_car', body); cn.scale = (1.22, 1.3, 1.15); car(cn)
    recolor(cn, 0x0c0d10)
    for c in cn.children_recursive:
        if c.name.startswith('wheel_') and c.animation_data: pass
    hl = node('hs_beams', body, (0, -2.55, .86)); hl.scale = OFF
    for s in (-1, 1):
        sphere(f'hs_lamp{s}', .09, (s * .7, 0, 0), M_glow('GrHeadlight', 0xfff6e8, 30), hl, 16, 8, (1.5, .3, .6))
        cone = lathe(f'hs_cone{s}', [(0, 0), (.12, 0), (1.6, -9.0), (0, -9.0)], (s * .7, 0, 0),
                     mat('GrBeam', 0xfff2dc, 0, .5, emit=0xfff2dc, emit_s=.12, alpha=.025, double=True), hl, 24, close_top=False)
        cone.rotation_euler = (-U + .06, 0, 0)
    clip(hl, 'lights', 'scale', [(0, OFF), (t_on, OFF), (t_on + .05, (1, 1, 1)), (t_on + .12, (.3, .3, .3)), (t_on + .2, (1, 1, 1))])
    tl = node('hs_tail', body, (0, 2.53, .92)); tl.scale = OFF
    for s in (-1, 1): box(f'hs_taill{s}', (.38, .03, .11), (s * .72, 0, 0), M_glow('GrTail', 0xff1a1a, 12), tl)
    clip(tl, 'lights', 'scale', [(0, OFF), (t_on, OFF), (t_on + .05, (1, 1, 1))])
    clip(body, 'drive', 'location', [(0, (0, 0, 0)), (t_drive, (0, 0, 0)), (t_drive + 1.2, (0, -2.0, 0)), (t_drive + 4.0, (0, -dist, 0))])

def sedan_prop(rt): hero_sedan(rt, 1.0, 2.0, 10.0); rest(1.5)

def ramp(rt, W=6.5, L=14.0, rise=HH):
    """ramp rising towards +y from y=0, width along x"""
    n = 1
    v = [(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, L, rise), (-W / 2, L, rise)]
    r = mesh_obj('rp_deck', v, [(0, 1, 2, 3)], mat('GrRamp', 0x6a6c6a, 0, .7, tex='asphalt_col.jpg', ntex='asphalt_nrm.jpg', nstr=.6), rt); uv_box(r, 3)
    for s in (-1, 1):
        wv = [(s * W / 2, 0, 0), (s * W / 2, L, rise), (s * W / 2, L, rise + 1.0), (s * W / 2, 0, 1.0)]
        w = mesh_obj(f'rp_wall{s}', wv, [(0, 1, 2, 3)], CONC(), rt); uv_box(w, 2)
        st = []
        for k in range(14):
            y = k * L / 14; z = rise * y / L
            st.append(aabb((.03, L / 28, .3), (s * (W / 2 - .02), y + L / 56, z + .15)))
        gen_boxes(f'rp_stripe{s}', st, PAINT_Y(), rt)
    # clearance bar at the foot
    cb = node('rp_clear', rt, (0, -.5, 0))
    for s in (-1, 1): stick(f'rp_cb_ch{s}', (s * 2.6, 0, HH), (s * 2.6, 0, 2.35), .006, STEEL(), cb, 4)
    bars = [aabb((.6, .1, .1), (-2.7 + k * .6, 0, 2.3)) for k in range(10)]
    gen_boxes('rp_cb_y', bars[::2], PAINT_Y(), cb); gen_boxes('rp_cb_k', bars[1::2], mat('GrBlack', 0x15161a, 0, .5), cb)
    text('rp_cb_txt', 'MAX 2.3m', .07, (0, -.06, 2.27), mat('GrBlack', 0x15161a, 0, .5), cb, .003, 'CENTER')
    # arrows on the deck
    for k in range(3):
        y = 3 + k * 4; z = rise * y / L
        a = mesh_obj(f'rp_arrow{k}', [(-.3, y - .6, z + .02), (.3, y - .6, z + .02), (.3, y + .1, z + .06), (.6, y + .1, z + .06), (0, y + .8, z + .11), (-.6, y + .1, z + .06), (-.3, y + .1, z + .06)],
                     [(0, 1, 2, 6), (3, 4, 5)], PAINT_W(), rt)

def ramp_prop(rt): ramp(rt); rest(0)

def lift_vestibule(rt, t0=GO):
    """glass box 4 x 3 m, front (glass doors) at y=0 facing -y, lift doors on the back wall"""
    gl = [aabb((1.4, .03, 2.6), (sx * 1.3, 0, 1.3)) for sx in (-1, 1)] + [aabb((.03, 3.0, 2.6), (sx * 2.0, 1.5, 1.3)) for sx in (-1, 1)]
    gen_boxes('lv_glass', gl, GLASS(), rt)
    gen_boxes('lv_frame', [aabb((.06, .06, 2.6), (x, 0, 1.3)) for x in (-2, -.6, .6, 2)] + [aabb((4.0, .06, .1), (0, 0, 2.6)), aabb((4.0, 3.0, .1), (0, 1.5, 2.65))],
              mat('GrFrame', 0x3a3e44, .6, .35), rt)
    box('lv_floor', (4.0, 3.0, .03), (0, 1.5, .015), mat('GrTileL', 0xc8c6c0, 0, .3, coat=.4), rt)
    box('lv_back', (4.0, .2, 2.7), (0, 3.0, 1.35), mat('GrStone', 0x8a8478, 0, .5), rt)
    for k, x in enumerate((-1.0, 1.0)):
        for s in (-1, 1):
            d = node(f'lv_lift{k}{s}', rt, (x + s * .42, 2.88, 0))
            box(f'lv_lift_m{k}{s}', (.84, .04, 2.2), (0, 0, 1.1), mat('GrSteelDoor', 0xc0c4c8, 1, .2), d)
        box(f'lv_lift_fr{k}', (1.9, .05, 2.45), (x, 2.9, 1.22), mat('GrFrame', 0x3a3e44, .6, .35), rt)
        b = node(f'lv_btn{k}', rt); sphere(f'lv_btn_m{k}', .02, (x + 1.05, 2.86, 1.1), M_glow('GrBtn', 0xffb040, 6), b, 8, 6); glow_on(b, .5)
    for s in (-1, 1):
        d = node(f'lv_gdoor{s}', rt, (s * .3, -.02, 0))
        box(f'lv_gdoor_m{s}', (.58, .02, 2.5), (0, 0, 1.25), GLASS(), d)
        clip(d, 'open', 'location', [(0, (s * .3, -.02, 0)), (t0, (s * .3, -.02, 0)), (t0 + 1.0, (s * .9, -.02, 0))])
    # lift doors open a beat later
    for k, x in enumerate((-1.0, 1.0)):
        for s in (-1, 1):
            d = bpy.data.objects.get(f'lv_lift{k}{s}')
            if d and k == 0: clip(d, 'open', 'location', [(0, (x + s * .42, 2.88, 0)), (t0 + 1.5, (x + s * .42, 2.88, 0)), (t0 + 2.5, (x + s * 1.2, 2.88, 0))])
    g = node('lv_light', rt)
    gen_boxes('lv_panel', [aabb((1.2, .6, .02), (0, 1.5, 2.59))], M_glow('GrPanel', 0xfff6ea, 8), g); glow_on(g, .3)
    text('lv_sign', 'ELEVATOR  B3', .12, (0, -.05, 2.75), PAINT_W(), rt, .004, 'CENTER')
    box('lv_sign_bg', (1.6, .03, .26), (0, -.03, 2.78), mat('GrSignBlue', 0x1a4a8a, 0, .5), rt)

def lift_prop(rt): lift_vestibule(rt, 1.0); finish(1.0)

def hose_cabinet(rt):
    box('hc_box', (.75, .25, 1.0), (0, 0, 1.0), RED(), rt, bev=.01)
    box('hc_glass', (.62, .01, .7), (0, -.13, 1.05), GLASS(), rt)
    torus('hc_hose', .2, .035, (0, -.03, 1.05), mat('GrHose', 0xd8d0b0, 0, .7), rt, 32, 8, (U, 0, 0))
    torus('hc_hose2', .16, .035, (0, -.03, 1.05), mat('GrHose', 0xd8d0b0, 0, .7), rt, 32, 8, (U, 0, 0))
    text('hc_txt', 'FIRE HOSE', .06, (0, -.14, 1.42), PAINT_W(), rt, .002, 'CENTER')
    cyl('hc_ext', .08, .5, (.55, -.05, 0), RED(), rt, 16)
    lathe('hc_ext_top', [(0, 0), (.08, 0), (.05, .06), (0, .08)], (.55, -.05, .5), RED(), rt, 16)
    box('hc_ext_handle', (.1, .02, .03), (.55, -.05, .6), mat('GrBlack', 0x15161a, 0, .5), rt)

def hose_prop(rt): hose_cabinet(rt); rest(0)

# ---------------------------------------------------------------- the set
def garage(rt):
    rnd = random.Random(13)
    f = box('gr_floor', (2 * HX, HY1, .04), (0, HY1 / 2, -.02), FLOOR(), rt); uv_box(f, 4)
    # ceiling with a hole over the ramp (x 15..20, y 5..15)
    cl = [aabb((2 * HX - 5, HY1, .35), (-2.5, HY1 / 2, HH + .175)), aabb((5, HY1 - 15, .35), (17.5, (HY1 + 15) / 2, HH + .175)), aabb((5, 5, .35), (17.5, 2.5, HH + .175))]
    c = gen_boxes('gr_ceiling', cl, CONC(), rt); uv_box(c, 4)
    walls = [aabb((2 * HX, .3, HH), (0, -.15, HH / 2)), aabb((2 * HX, .3, HH), (0, HY1 + .15, HH / 2)),
             aabb((.3, HY1, HH), (-HX - .15, HY1 / 2, HH / 2)), aabb((.3, HY1, HH), (HX + .15, HY1 / 2, HH / 2))]
    w = gen_boxes('gr_walls', walls, CONC(), rt); uv_box(w, 3)
    box('gr_wall_band', (2 * HX - .1, .02, .9), (0, .02, .45), mat('GrWallBand', 0x2a6a4a, 0, .5), rt)
    COLX, COLY = (-15, -5, 5, 15), (8, 16, 24, 32)
    bm = [aabb((2 * HX if y != 8 else 2 * HX - 5.5, .5, .55), (0 if y != 8 else -2.75, y, HH - .275)) for y in COLY]
    bm += [aabb((.5, HY1 if x != 15 else HY1 - 15.5, .55), (x, HY1 / 2 if x != 15 else (HY1 + 15.5) / 2, HH - .275)) for x in COLX]
    b = gen_boxes('gr_beams', bm, CONC(), rt); uv_box(b, 2)
    for k, x in enumerate((-10.5, 0, 10.5)):
        stick(f'gr_spk{k}', (x, .3, HH - .7), (x, HY1 - .3, HH - .7), .06, RED(), rt, 12)
    for k, y in enumerate((4, 20, 36)):
        box(f'gr_duct{k}', (2 * HX - 6.6 if y == 4 else 2 * HX - .6, .7, .4), (-3.0 if y == 4 else 0, y, HH - .9), mat('GrDuct', 0xa8acb0, .7, .45), rt)
    k = 0
    for x in COLX:
        for y in COLY:
            if x == 15 and y == 8: continue
            place(column, rt, f'gr_col{k}', (x, y, 0), n=k); k += 1
    # bays: wall rows (x -20..-15, 15..20), a middle double row (x -5..5); aisles centred x -10 and x 10
    lines, spots = [], []
    for bx0, bx1 in ((-HX, -15), (-5, 5), (15, HX)):
        for i in range(17):
            y = 2.5 * i
            if bx0 == 15 and y < 15: continue
            if bx0 == -5 and y > 34: continue
            lines.append(aabb((bx1 - bx0 - .2, .12, .005), ((bx0 + bx1) / 2, y + .3, .003)))
        for i in range(16):
            yc = 2.5 * i + 1.55
            if bx0 == -5:
                if yc > 34: continue
                spots += [(-2.5, yc, U if rnd.random() < .5 else -U), (2.5, yc, -U if rnd.random() < .5 else U)]
            elif bx0 == 15:
                if yc > 15: spots.append((17.5, yc, U))
            else:
                spots.append((-17.5, yc, -U))
    gen_boxes('gr_bay_lines', lines, PAINT_W(), rt)
    gen_boxes('gr_aisle_lines', [aabb((.12, HY1 - 1, .005), (x, HY1 / 2, .003)) for x in (-14.9, -5.1, 5.1)] + [aabb((.12, HY1 - 15.5, .005), (14.9, (HY1 + 15.5) / 2, .003))], PAINT_Y(), rt)
    for k, (x, y) in enumerate(((-10, 6), (-10, 18), (-10, 30), (10, 10), (10, 22), (10, 34))):
        d = -1 if x < 0 else 1
        mesh_obj(f'gr_arrow{k}', [(x - .3, y - .9 * d, .006), (x + .3, y - .9 * d, .006), (x + .3, y, .006), (x + .6, y, .006), (x, y + .9 * d, .006), (x - .6, y, .006), (x - .3, y, .006)],
                 [(0, 1, 2, 6), (3, 4, 5)] if d > 0 else [(6, 2, 1, 0), (5, 4, 3)], PAINT_W(), rt)
    n = 0
    for (x, y, yaw) in spots:
        if rnd.random() > .62: continue
        cn = node(f'gr_car{n}', rt, (x, y, 0), (0, 0, yaw)); cn.scale = (1.0, 1.15, 1.0)
        car(cn); recolor(cn, rnd.choice(CAR_COLS)); n += 1
    hn = node('gr_hero', rt, (-10.0, 30.0, 0)); hero_sedan(hn, GO, 4.0, 22.0)
    hb = bpy.data.objects.get('hs_beams'); ht = bpy.data.objects.get('hs_tail')
    for o in (hb, ht):
        if o: clip(o, 'flythrough', 'scale', [(0, OFF), (27.5, OFF), (27.55, (1, 1, 1)), (27.65, (.3, .3, .3)), (27.75, (1, 1, 1)), (40, (1, 1, 1))])
    rn = node('gr_ramp', rt, (17.5, 1.0, 0)); ramp(rn, 4.9, 14.0, HH)
    place(parking_gate, rt, 'gr_gate', (13.6, .7, 0), rz=0)
    lv = node('gr_lift', rt, (0, HY1 - 3.2, 0)); lift_vestibule(lv, GO)
    tl = node('gr_tubes', rt); fl = 0
    for x in (-17.5, -12.5, -7.5, -2.5, 2.5, 7.5, 12.5, 17.5):
        for y in (2, 6, 10, 14, 18, 22, 26, 30, 34, 38):
            if x == 17.5 and y < 16: continue
            flick = None
            if (x, y) in ((-7.5, 22), (-12.5, 30), (12.5, 10), (7.5, 34)): flick = fl; fl += 1
            t = node(f'gr_tl{fl}_{int(x * 10)}_{y}', tl, (x, y, HH - .02)); tube_light(t, f'gr_t{int(x * 10)}_{y}'.replace('-', 'm'), flick)
    glow_on(tl, .2)
    for k, (x, y, rz) in enumerate(((-19.8, 12, -U), (-19.8, 28, -U), (-6, .2, 0), (8, .2, 0), (-10, 39.8, math.pi))):
        place(exit_sign, rt, f'gr_exit{k}', (x, y, 2.55), rz=rz)
    for k, (x, y, rz) in enumerate(((-19.8, 20, -U), (19.8, 30, U), (-8, .15, 0))):
        place(hose_cabinet, rt, f'gr_hose{k}', (x, y, 0), rz=rz)
    for k, (x, y) in enumerate(((-10, 12), (10, 20), (-10, 26), (10, 36), (0, 35))):
        place(dome_cctv, rt, f'gr_cam{k}', (x, y, HH - .55 if y % 8 else HH), phase=k * .4)
    box('gr_stair_door', (1.0, .08, 2.1), (-19.85, 36.0, 1.05), mat('GrSteelDoorG', 0x6a8a7a, .5, .4), rt, rot=(0, 0, U))
    # wear from the quality pack: oil under the bays, tyre scuffs in the aisles, a few wet patches, grime along the walls
    for k in range(10):
        x = rnd.choice((-10, 10)) + rnd.uniform(-2.5, 2.5); y = rnd.uniform(3, 37)
        cyl(f'gr_puddle{k}', rnd.uniform(.25, .6), .002, (x, y, .001), mat('GrPuddle', 0x5c5e61, 0, .22, coat=.25), rt, 24)
    for k in range(22):
        p = rnd.choice(spots)
        decal('oil_stain', rt, f'gr_dc_oil{k}', (p[0], p[1] + rnd.uniform(-.5, .5), .001), rnd.uniform(0, 3), rnd.uniform(.5, .8))
    for k in range(14):
        decal('floor_scuffs', rt, f'gr_dc_scuff{k}', (rnd.choice((-10, 10)) + rnd.uniform(-1.5, 1.5), rnd.uniform(3, 37), .001), rnd.uniform(0, 3), rnd.uniform(1.0, 1.6))
    for k, x in enumerate((-16, -8, 0, 8)):
        decal('edge_grime', rt, f'gr_dc_edge_s{k}', (x, .001, 0), math.pi, 2.0)
        decal('edge_grime', rt, f'gr_dc_edge_n{k}', (x, HY1 - .001, 0), 0, 2.0)
    for k, y in enumerate((5, 15, 25, 35)):
        decal('edge_grime', rt, f'gr_dc_edge_w{k}', (-HX + .001, y, 0), U, 2.5)
        decal('grime_streaks', rt, f'gr_dc_streak_w{k}', (-HX + .001, y + 3, 1.0), U, 1.0)
    E = 1.65
    flycam(rt, [(0, (17.5, 14.0, HH + 1.2), (U - .25, 0, math.pi)), (4.0, (17.5, 3.5, E + .3), (U - .05, 0, math.pi)), (7.0, (12.0, 2.0, E), (U, 0, U * .6)),
                (11.0, (10.0, 9.0, E), (U, 0, 0)), (16.0, (10.0, 22.0, E), (U, 0, 0)), (20.0, (8.0, 35.0, E), (U, 0, U * .5)),
                (24.0, (-6.0, 35.5, E), (U, 0, U * 1.2)), (28.0, (-10.0, 20.5, E), (U, 0, 0)), (31.0, (-10.0, 23.0, E - .2), (U, 0, 0)),
                (35.0, (-7.0, 33.5, E), (U, 0, -U * .6)), (40.0, (-2.5, 33.5, E), (U, 0, -.65))])
    finish(2.0)
garage.keep_origin = True

ASSETS = {'ka_set_garage': garage, 'ka_parking_column': column_prop, 'ka_flicker_tube_light': tube_prop, 'ka_dome_cctv': cctv_prop,
          'ka_exit_sign_glow': exit_prop, 'ka_hero_sedan': sedan_prop, 'ka_garage_ramp': ramp_prop, 'ka_lift_vestibule': lift_prop,
          'ka_fire_hose_cabinet': hose_prop}
if __name__ == '__main__': run(ASSETS)
