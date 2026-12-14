"""Landmark 7: observation tower 'KURO SKY' (real scale: 46 m round entrance hall, shaft to a two-level pod at 145-162 m,
antenna to ~236 m), with a walk-in entrance hall, a glass elevator that rides up the outside of the shaft, an observation
deck with a glass skywalk floor and a revolving restaurant.
Clips: 'illuminate' (hall, shaft LED lines, pod rings, deck and restaurant lights), 'open' (entrance doors, elevator doors),
'ride' (glass elevator up and down, 40 s), 'rotate' (restaurant ring, 1 turn per 60 s), 'look' (binoculars pan),
'blink' (aviation lights), 'flythrough' (28 s: plaza -> doors -> hall -> into the glass elevator -> ride up the shaft looking
over the city -> step out on the deck and turn along the windows).
Props also exported alone: ka_obs_binocular ('look'), ka_glass_elevator ('open'), ka_skyview_table, ka_tower_model,
ka_aviation_light ('blink').
run: python3 a_lm_obstower.py [name ...]"""
from lm_common import *
from a_museum import potted_palm
from a_lm_operahouse import solid

U = math.pi / 2
CONC = lambda: mat('ObConcrete', 0xcfccc6, 0, .72)
PANEL = lambda: mat('ObPanel', 0xe6e9ec, .55, .3)
STEELO = lambda: mat('ObSteel', 0xaeb3ba, 1, .28)
DARKO = lambda: mat('ObDark', 0x24272c, .7, .4)
FLOORO = lambda: mat('ObFloor', 0xb7b2aa, 0, .35, coat=.3)
CARPET = lambda: mat('ObCarpet', 0x3a3f52, 0, .95)
WOODO = lambda: mat('ObWood', 0x7a5232, 0, .45, coat=.2)
LINEN = lambda: mat('ObLinen', 0xf3efe6, 0, .8)
CLEAR = lambda: mat('ObClearGlass', 0xeef5f8, 0, .02, transm=1.0, ior=1.45)
PLAZA = lambda: mat('ObPlaza', 0xb9b4aa, 0, .7)
LEDO = lambda: M_glow('ObLed', 0xbfe0ff, 6)
WARMO = lambda: M_glow('ObWarm', 0xffd9a0, 5)
REDO = lambda: M_glow('ObRed', 0xff2a2a, 14)
SIGN = lambda: M_glow('ObSign', 0xfff0d0, 4)
ZD = 145.0          # deck floor
CAB_Y = -7.1        # glass elevator centre (on the -y side of the shaft)
GAP = .27           # half-angle of the elevator slot through floors / bowl
A_SLOT = -U         # slot direction
A_SKY = (math.radians(65), math.radians(115))   # glass skywalk sector (+y side)

# ------------------------------------------------------------------ props
def binocular(rt):
    cyl('bn_base', .28, .05, (0, 0, 0), DARKO(), rt, 24)
    cyl('bn_post', .07, 1.05, (0, 0, .05), STEELO(), rt, 16)
    hd = node('bn_head', rt, (0, 0, 1.18))
    box('bn_yoke', (.5, .08, .12), (0, 0, -.06), STEELO(), hd)
    pt = node('bn_tilt', hd)
    box('bn_body', (.42, .32, .26), (0, 0, .08), mat('ObBinoYellow', 0xe8b923, .3, .35, coat=.6), pt, bev=.05)
    for s in (-1, 1):
        cyl(f'bn_barrel{s}', .085, .3, (s * .11, .14, .08), DARKO(), pt, 20, rot=(-U, 0, 0))
        cyl(f'bn_lens{s}', .07, .01, (s * .11, .445, .08), mat('ObLens', 0x203040, 1, .05), pt, 20, rot=(-U, 0, 0))
        cyl(f'bn_eye{s}', .04, .1, (s * .07, -.15, .12), DARKO(), pt, 16, rot=(U, 0, 0))
    box('bn_coin', (.12, .02, .08), (0, -.165, -.0), STEELO(), pt)
    for s in (-1, 1): stick(f'bn_handle{s}', (s * .21, 0, .05), (s * .34, -.12, .0), .02, DARKO(), pt, 8)
    clip(hd, 'look', 'rotation_euler', cyck(8, [(0, 0, 0), (0, 0, .55), (0, 0, .2), (0, 0, -.5)]))
    clip(pt, 'look', 'rotation_euler', cyck(8, [(0, 0, 0), (-.12, 0, 0), (.1, 0, 0), (-.05, 0, 0)]))
    rest(0)
binocular.keep_origin = True

def glass_elevator(rt, W=2.6, Dp=2.0, H=2.7):
    """cab on its own floor (z=0); door on the -y face. Returns (door leaves list, light node)."""
    box('ge_floor', (W, Dp, .12), (0, 0, .06), DARKO(), rt)
    box('ge_floor_top', (W - .1, Dp - .1, .01), (0, 0, .125), FLOORO(), rt)
    box('ge_roof', (W, Dp, .18), (0, 0, H + .09), STEELO(), rt)
    for s in (-1, 1):
        box(f'ge_side{s}', (.03, Dp - .1, H), (s * (W / 2 - .02), 0, H / 2 + .1), CLEAR(), rt)
        for y in (-1, 1): box(f'ge_post{s}{y}', (.08, .08, H + .1), (s * (W / 2 - .04), y * (Dp / 2 - .04), H / 2 + .1), STEELO(), rt)
        stick(f'ge_rail{s}', (s * (W / 2 - .1), -Dp / 2 + .2, 1.0), (s * (W / 2 - .1), Dp / 2 - .2, 1.0), .025, STEELO(), rt, 8)
    box('ge_back', (W - .1, .03, H), (0, Dp / 2 - .02, H / 2 + .1), CLEAR(), rt)
    box('ge_back_rail', (W - .3, .05, .05), (0, Dp / 2 - .1, 1.0), STEELO(), rt)
    box('ge_door_head', (W, .1, .18), (0, -Dp / 2 + .05, H), STEELO(), rt)
    lt = glow_on(node('ge_light', rt, (0, 0, H + .0)), .5)
    torus('ge_light_ring', .7, .03, (0, 0, 0), LEDO(), lt, 48, 6)
    pn = node('ge_panel', rt, (W / 2 - .06, -.5, 1.25), (0, 0, U))
    box('ge_panel_s', (.25, .02, .5), (0, 0, 0), STEELO(), pn)
    box('ge_display', (.18, .015, .06), (0, -.012, .18), M_glow('ObDisplay', 0x7ad0ff, 5), pn)
    for k in range(4): sphere(f'ge_btn{k}', .02, (0, -.012, -.15 + k * .08), LEDO() if k == 3 else STEELO(), pn, 8, 6, (1, .4, 1))
    leaves = []
    for s in (-1, 1):
        lf = node(f'ge_leaf{s}', rt, (s * .6, -Dp / 2 - .02, 0))
        box(f'ge_leaf_g{s}', (1.18, .03, H - .1), (0, 0, H / 2 + .05), CLEAR(), lf)
        box(f'ge_leaf_fr{s}', (.05, .05, H - .1), (-s * .57, 0, H / 2 + .05), STEELO(), lf)
        leaves.append(lf)
    return leaves
glass_elevator.keep_origin = True

def glass_elevator_prop(rt):
    leaves = glass_elevator(rt)
    for s, lf in zip((-1, 1), leaves):
        clip(lf, 'open', 'location', [(0, (s * .6, -1.02, 0)), (.5, (s * .6, -1.02, 0)), (1.5, (s * 1.65, -1.02, 0)),
                                       (4, (s * 1.65, -1.02, 0)), (5, (s * .6, -1.02, 0))])
    finish(3.0)
glass_elevator_prop.keep_origin = True

def skyview_table(rt, chairs=2):
    lathe('sv_base', [(.3, 0), (.28, .03), (.05, .06), (0, .06)], (0, 0, 0), DARKO(), rt, 24)
    cyl('sv_stem', .04, .68, (0, 0, .05), DARKO(), rt, 12)
    cyl('sv_top', .45, .04, (0, 0, .73), LINEN(), rt, 32)
    cyl('sv_cloth', .47, .2, (0, 0, .57), LINEN(), rt, 32, r2=.455, cap=False)
    for k, a in enumerate((-.6, .6)):
        cyl(f'sv_glass{k}', .03, .12, (.2 * math.cos(a), .2 * math.sin(a), .77), CLEAR(), rt, 12)
    cyl('sv_candle_cup', .035, .06, (0, 0, .77), CLEAR(), rt, 12)
    g = glow_on(node('sv_candle', rt, (0, 0, .82)), .9)
    sphere('sv_flame', .015, (0, 0, 0), WARMO(), g, 8, 6, (1, 1, 1.8))
    for c in range(chairs):
        a = math.pi / 2 + c * 2 * math.pi / chairs
        ch = node(f'sv_chair{c}', rt, (.75 * math.cos(a), .75 * math.sin(a), 0), (0, 0, a + U))
        box(f'sv_seat{c}', (.46, .46, .08), (0, 0, .46), mat('ObVelvet', 0x6e2a35, 0, .8), ch, bev=.03)
        box(f'sv_back{c}', (.44, .06, .45), (0, -.22, .75), mat('ObVelvet', 0x6e2a35, 0, .8), ch, bev=.03)
        for x in (-.19, .19):
            for y in (-.19, .19): cyl(f'sv_leg{c}{x}{y}', .018, .42, (x, y, 0), DARKO(), ch, 8)
    rest(0)
skyview_table.keep_origin = True

def skyview_table_prop(rt):
    skyview_table(rt); finish(2.0)
skyview_table_prop.keep_origin = True

def aviation_light(rt, ph=0.0):
    cyl('av_base', .12, .12, (0, 0, 0), DARKO(), rt, 16)
    b = node('av_bulb', rt, (0, 0, .2))
    sphere('av_glow', .14, (0, 0, 0), REDO(), b, 16, 10)
    sphere('av_dome', .17, (0, 0, 0), mat('ObRedGlass', 0xff6060, 0, .1, transm=.8, alpha=.5), rt, 16, 10).location = (0, 0, .2)
    clip(b, 'blink', 'scale', [(0, OFF), (ph, OFF), (ph + .05, (1, 1, 1)), (ph + .6, (1, 1, 1)), (ph + .65, OFF), (2.0, OFF)])
    rest(.3 + ph)
aviation_light.keep_origin = True

def tower_profile(scale=1.0):
    return [(5.5 * scale, 0), (5.5 * scale, 128 * scale)]

def tower_model(rt):
    """1:200 scale model on a plinth under a glass case (stands ~2 m tall)"""
    box('tm_plinth', (1.2, 1.2, .9), (0, 0, .45), WOODO(), rt, bev=.02)
    box('tm_plinth_top', (1.24, 1.24, .04), (0, 0, .92), DARKO(), rt)
    box('tm_case', (1.0, 1.0, 1.25), (0, 0, .94 + .625), CLEAR(), rt)
    s = 1 / 200.0; z0 = .94; m = node('tm_model', rt, (0, 0, z0))
    cyl('tm_ground', .3, .01, (0, 0, 0), PLAZA(), m, 32)
    cyl('tm_hall', 23 * s, 9 * s, (0, 0, 0), CLEAR(), m, 32)
    cyl('tm_shaft', 5.5 * s, 128 * s, (0, 0, 0), CONC(), m, 24)
    lathe('tm_pod', [(5.5 * s, 128 * s), (16.5 * s, 145 * s), (18 * s, 151 * s), (17.6 * s, 156.5 * s), (6 * s, 162 * s), (0, 162 * s)], (0, 0, 0), PANEL(), m, 32)
    cyl('tm_ant', 1.2 * s, 74 * s, (0, 0, 162 * s), STEELO(), m, 12, r2=.2 * s)
    text('tm_label', 'KURO SKY 1:200', .06, (0, -.61, .6), mat('ObBrass', 0xc9a24a, 1, .3), rt, .005)
    rest(0)
tower_model.keep_origin = True

# ------------------------------------------------------------------ helpers
def slot(a):
    """True if angle a falls inside the elevator slot"""
    d = (a - A_SLOT + math.pi) % (2 * math.pi) - math.pi
    return abs(d) < GAP

def ring_slab(name, parent, r0, r1, z0, z1, m, gap=GAP, n=96):
    """annular slab with the elevator slot left open"""
    return arc_slab(name, 0, 0, r0, r1, A_SLOT + gap, A_SLOT + 2 * math.pi - gap, z0, z1, m, parent, n)

def mullions(name, parent, r0, z0, r1, z1, step_deg, m, rad=.06, skip=None):
    obs = []
    for k in range(int(360 / step_deg)):
        a = math.radians(k * step_deg)
        if skip and skip(a): continue
        c, s_ = math.cos(a), math.sin(a)
        obs.append(stick(f'{name}{k}', (r0 * c, r0 * s_, z0), (r1 * c, r1 * s_, z1), rad, m, parent, 6))
    return join(name, obs, parent)

# ------------------------------------------------------------------ the tower
def obstower(rt):
    random.seed(7)
    cyl('ob_plaza', 70, .2, (0, 0, -.2), PLAZA(), rt, 96)
    for k in range(1, 7): torus(f'ob_plaza_ring{k}', 23 + k * 6.5, .06, (0, 0, .0), mat('ObPaveJoint', 0x938e85, 0, .8), rt, 128, 4)
    for k in range(16):
        a = k * 2 * math.pi / 16
        if abs(((a + U + math.pi) % (2 * math.pi)) - math.pi) < .3: continue
        x, y = 34 * math.cos(a), 34 * math.sin(a)
        p = node(f'ob_lamp{k}', rt, (x, y, 0))
        cyl(f'ob_lamp_pole{k}', .08, 4.2, (0, 0, 0), DARKO(), p, 12)
        lg = glow_on(node(f'ob_lamp_l{k}', p, (0, 0, 4.3)), .4)
        sphere(f'ob_lamp_globe{k}', .28, (0, 0, 0), WARMO(), lg, 16, 10)
    for k, a in enumerate((math.radians(225), math.radians(315), math.radians(135), math.radians(45))):
        place(potted_palm, rt, f'ob_palm{k}', (27 * math.cos(a), 27 * math.sin(a), 0), a)
    # ================= entrance hall (z 0-9) =================
    RH = 23.0; HH = 9.0
    cyl('ob_hall_floor', RH, .1, (0, 0, -.08), FLOORO(), rt, 96)
    for r in (8, 12, 16, 20): torus(f'ob_floor_ring{r}', r, .05, (0, 0, .0), mat('ObInlay', 0x6d665c, .4, .3), rt, 96, 4)
    DG = .15   # door gap half angle
    tapered_shell('ob_hall_glass', rt, RH - .05, RH, RH - .05, RH, 0, HH, CLEAR(), A_SLOT + DG, A_SLOT + 2 * math.pi - DG, 96)
    mullions('ob_hall_mull', rt, RH + .05, 0, RH + .05, HH, 7.5, STEELO(), .07, skip=lambda a: abs(((a - A_SLOT + math.pi) % (2 * math.pi)) - math.pi) < DG - .02)
    for z in (3.2, 6.2): torus(f'ob_hall_transom{z}', RH + .05, .06, (0, 0, z), STEELO(), rt, 128, 6)
    xs = RH * math.sin(DG)
    box('ob_door_head', (2 * xs + .4, .5, 5.8), (0, -RH * math.cos(DG), 3.2 + 2.9), STEELO(), rt)
    box('ob_door_glass_top', (2 * xs, .05, 2.8), (0, -RH * math.cos(DG) + .1, 4.6), CLEAR(), rt)
    DOORS = []
    yd = -RH * math.cos(DG) + .05
    for s in (-1, 1):
        lf = node(f'ob_door{s}', rt, (s * xs / 2, yd, 0))
        box(f'ob_door_g{s}', (xs - .05, .05, 3.15), (0, 0, 1.6), CLEAR(), lf)
        box(f'ob_door_fr{s}', (xs - .05, .08, .12), (0, 0, .06), STEELO(), lf)
        stick(f'ob_door_bar{s}', (-s * (xs / 2 - .4), -.08, .8), (-s * (xs / 2 - .4), -.08, 2.2), .025, STEELO(), lf, 8)
        clip(lf, 'open', 'location', [(0, (s * xs / 2, yd, 0)), (.5, (s * xs / 2, yd, 0)), (1.5, (s * xs * 1.45, yd, 0))])
        DOORS.append((lf, 'location', (s * xs / 2, yd, 0), (s * xs * 1.45, yd, 0)))
    # canopy
    box('ob_canopy', (10, 5, .35), (0, -RH - 2.2, 4.6), PANEL(), rt)
    cl = glow_on(node('ob_canopy_l', rt, (0, -RH - 2.2, 4.4)), .5)
    for k in range(5): cyl(f'ob_canopy_dl{k}', .14, .02, (-4 + k * 2, 0, 0), WARMO(), cl, 16)
    text('ob_canopy_txt', 'KURO SKY', .9, (0, -RH - 4.72, 4.25), mat('ObLetters', 0x1c1e22, .8, .3), rt, .08)
    # roof (with slot for the elevator), fascia LED, skylight ring
    ring_slab('ob_hall_roof_in', rt, 5.5, 8.8, HH, HH + .8, DARKO(), .3)
    annulus('ob_hall_roof', rt, 8.8, RH + .6, HH, HH + .8, PANEL())
    hg = glow_on(node('ob_hall_fascia', rt), .3)
    torus('ob_hall_fascia_led', RH + .62, .05, (0, 0, HH + .4), LEDO(), hg, 128, 6)
    dl = glow_on(node('ob_hall_downlights', rt, (0, 0, HH - .02)), .6)
    for r, n in ((11, 12), (15, 16), (19, 20)):
        for k in range(n):
            a = (k + .5) * 2 * math.pi / n
            cyl(f'ob_hdl{r}_{k}', .13, .02, (r * math.cos(a), r * math.sin(a), 0), WARMO(), dl, 12)
    annulus('ob_hall_ceiling', rt, 8.8, RH - .1, HH - .25, HH, mat('ObCeiling', 0xf1f0ec, 0, .7))
    for k in range(12):
        a = (k + .5) * 2 * math.pi / 12
        if slot(a) or abs(((a + U + math.pi) % (2 * math.pi)) - math.pi) < .4: continue
        cyl(f'ob_hcol{k}', .35, HH - .25, (17 * math.cos(a), 17 * math.sin(a), 0), STEELO(), rt, 24)
    # hall furnishing: ticket counter (+x), tower model (-x), queue line, wall graphics on the core
    tk = node('ob_ticket', rt, (13.0, 0, 0))
    arc_slab('ob_ticket_desk', -13.0, 0, 11.0, 12.0, -.32, .32, 0, 1.1, WOODO(), tk, 24)
    arc_slab('ob_ticket_top', -13.0, 0, 10.9, 12.15, -.33, .33, 1.1, 1.15, mat('ObStoneTop', 0xe6e2da, 0, .25, coat=.5), tk, 24)
    tg = glow_on(node('ob_ticket_led', tk), .7)
    arc_slab('ob_ticket_strip', -13.0, 0, 12.02, 12.06, -.31, .31, .1, .16, LEDO(), tg, 24)
    for k, y in enumerate((-1.6, 0, 1.6)):
        mn = node(f'ob_tk_mon{k}', tk, (-1.2, y, 1.15), (0, 0, U))
        box(f'ob_tk_scr{k}', (.5, .03, .32), (0, 0, .3), DARKO(), mn)
        box(f'ob_tk_scr_l{k}', (.46, .01, .28), (0, -.02, .3), M_glow('ObScreen', 0x8ab4ff, 2), mn)
    sg = glow_on(node('ob_ticket_sign', tk, (2.6, 0, 4.2)), .8)
    box('ob_ticket_sign_s', (.1, 5.0, 1.1), (0, 0, 0), SIGN(), sg)
    text('ob_ticket_sign_t', 'TICKETS  145 m DECK', .45, (-.06, 0, -.15), mat('ObLetters', 0x1c1e22, .8, .3), tk, .03, rot=(U, 0, -U)).location = (2.54, 0, 4.0)
    place(tower_model, rt, 'ob_model', (-12.5, 3.0, 0), U)
    for k in range(6):
        x = 4.5 + k * 1.1
        for s in (-1, 1):
            cyl(f'ob_q_post{k}{s}', .04, .95, (x, -4.0 + s * .7, 0), STEELO(), rt, 12)
            cyl(f'ob_q_base{k}{s}', .17, .03, (x, -4.0 + s * .7, 0), STEELO(), rt, 20)
        if k < 5:
            for s in (-1, 1): tube(f'ob_q_rope{k}{s}', [(x, -4 + s * .7, .9), (x + .55, -4 + s * .7, .78), (x + 1.1, -4 + s * .7, .9)], .025, mat('ObRope', 0x8a1f2a, 0, .6), rt, 6)
    # elevator rail + hoist housing on the shaft
    for s in (-1, 1): box(f'ob_rail{s}', (.18, .3, ZD + 2), (s * 1.0, -5.65, (ZD + 2) / 2), STEELO(), rt)
    box('ob_rail_back', (2.6, .12, ZD + 2), (0, -5.52, (ZD + 2) / 2), DARKO(), rt)
    rg = glow_on(node('ob_rail_led', rt), 1.0)
    for s in (-1, 1): box(f'ob_rail_led{s}', (.05, .05, ZD - 9), (s * 1.22, -5.8, 9 + (ZD - 9) / 2), LEDO(), rg)
    box('ob_hall_lift_pit', (3.2, 2.6, .05), (0, CAB_Y, .005), DARKO(), rt)
    # ================= shaft =================
    lathe('ob_shaft', [(5.5, 0), (5.5, 132.0), (5.3, 132.0)], (0, 0, 0), CONC(), rt, 72, close_top=False, close_bot=False)
    for k, a in enumerate((U, U + 2 * math.pi / 3, U + 4 * math.pi / 3)):
        fin = node(f'ob_fin{k}', rt, (0, 0, 0), (0, 0, a - U))
        # wedge buttress (local +y outward): from the hall roof to z 70
        v = [(-.6, 5.3, HH + .8), (.6, 5.3, HH + .8), (.6, 15.5, HH + .8), (-.6, 15.5, HH + .8), (-.4, 5.3, 70), (.4, 5.3, 70)]
        f = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 5), (3, 0, 4), (2, 3, 4, 5)]
        o = solid(f'ob_fin_s{k}', v, f, CONC(), fin)
        fg = glow_on(node(f'ob_fin_led{k}', fin), .8)
        L = math.hypot(15.5 - 5.3, 70 - HH - .8)
        box(f'ob_fin_led_s{k}', (.08, .06, L), ((0, 10.4, (70 + HH + .8) / 2)), LEDO(), fg, rot=(math.atan2(15.5 - 5.3, 70 - HH - .8), 0, 0)).location = (0, 10.45, (70 + HH + .8) / 2 + .05)
    for k in range(6):
        z = 30 + k * 18
        torus(f'ob_shaft_band{k}', 5.52, .12, (0, 0, z), PANEL(), rt, 72, 6)
    sl = glow_on(node('ob_shaft_lines', rt), 1.2)
    for k, a in enumerate((math.radians(30), math.radians(150))):
        box(f'ob_shaft_line{k}', (.12, .06, ZD - 12), (5.53 * math.cos(a), 5.53 * math.sin(a), 10 + (ZD - 12) / 2), LEDO(), sl, rot=(0, 0, a + U))
    # ================= pod =================
    # bowl under the deck: inner part slotted for the elevator, outer part open under the skywalk
    ZB = 128.0
    def rb(z): return 5.5 + (z - ZB) * (16.5 - 5.5) / (ZD - ZB)
    zc = ZB + (8.8 - 5.5) * (ZD - ZB) / (16.5 - 5.5)
    tapered_shell('ob_bowl_in', rt, 5.3, 5.9, 8.6, 9.2, ZB, zc, PANEL(), A_SLOT + GAP, A_SLOT + 2 * math.pi - GAP, 64)
    tapered_shell('ob_bowl_out', rt, 8.6, 9.2, 16.3, 16.9, zc, ZD, PANEL(), A_SKY[1], A_SKY[0] + 2 * math.pi, 96)
    tapered_shell('ob_bowl_sky_in', rt, 8.6, 9.2, 11.6, 12.2, zc, zc + (12 - 8.8) * (ZD - ZB) / (16.5 - 5.5), PANEL(), A_SKY[0], A_SKY[1], 16)
    for k in range(24):
        a = (k + .5) * 2 * math.pi / 24
        if slot(a): continue
        stick(f'ob_bowl_rib{k}', (5.9 * math.cos(a), 5.9 * math.sin(a), ZB + .3), (16.9 * math.cos(a), 16.9 * math.sin(a), ZD - .1), .12, STEELO(), rt, 6)
    # elevator glass enclosure through the bowl
    for s in (-1, 1): box(f'ob_encl_side{s}', (.04, 2.6, ZD - ZB + 3), (s * 1.55, CAB_Y - .15, (ZB - 3 + ZD) / 2), CLEAR(), rt)
    box('ob_encl_front', (3.1, .04, ZD - ZB + 3), (0, CAB_Y - 1.45, (ZB - 3 + ZD) / 2), CLEAR(), rt)
    # deck floor: slotted inner ring, opaque outer ring, glass skywalk sector
    ring_slab('ob_deck_floor_in', rt, 5.5, 8.8, ZD - .4, ZD, FLOORO())
    arc_slab('ob_deck_floor', 0, 0, 8.8, 16.6, A_SKY[1], A_SKY[0] + 2 * math.pi, ZD - .4, ZD, FLOORO(), rt, 96)
    arc_slab('ob_skywalk', 0, 0, 12.0, 16.6, A_SKY[0], A_SKY[1], ZD - .12, ZD, mat('ObFloorGlass', 0xdfeef5, 0, .03, transm=.92, alpha=.25, ior=1.5), rt, 16)
    arc_slab('ob_skywalk_in', 0, 0, 8.8, 12.0, A_SKY[0], A_SKY[1], ZD - .4, ZD, FLOORO(), rt, 16)
    for k in range(5):
        a = A_SKY[0] + k * (A_SKY[1] - A_SKY[0]) / 4
        stick(f'ob_sky_beam{k}', (12 * math.cos(a), 12 * math.sin(a), ZD - .18), (16.6 * math.cos(a), 16.6 * math.sin(a), ZD - .18), .06, STEELO(), rt, 6)
    skg = glow_on(node('ob_skywalk_led', rt), 1.6)
    arc_slab('ob_skywalk_edge', 0, 0, 11.95, 12.05, A_SKY[0], A_SKY[1], ZD, ZD + .02, LEDO(), skg, 16)
    text('ob_skywalk_txt', 'SKYWALK  145 m', .35, (0, 11.6, ZD + .005), mat('ObLetters', 0x1c1e22, .8, .3), rt, .003, rot=(0, 0, math.pi))
    # deck windows (lean outward), mullions, sill
    Z1 = ZD + 5.5
    tapered_shell('ob_deck_glass', rt, 16.55, 16.6, 18.05, 18.1, ZD, Z1, CLEAR(), 0, 2 * math.pi, 96)
    mullions('ob_deck_mull', rt, 16.62, ZD, 18.12, Z1, 10, PANEL(), .08)
    torus('ob_deck_sill', 16.45, .12, (0, 0, ZD + .9), STEELO(), rt, 96, 8)
    # restaurant level
    Z2 = Z1 + .8; Z3 = Z2 + 5.2
    annulus('ob_ceiling_slab', rt, 5.5, 18.3, Z1, Z2, PANEL())
    annulus('ob_deck_ceiling', rt, 5.5, 18.0, Z1 - .05, Z1, mat('ObCeiling', 0xf1f0ec, 0, .7))
    dg = glow_on(node('ob_deck_lights', rt, (0, 0, Z1 - .07)), 1.9)
    for r, n in ((8.5, 12), (12, 18), (15.2, 24)):
        for k in range(n):
            a = (k + .5) * 2 * math.pi / n
            cyl(f'ob_ddl{r}_{k}', .12, .02, (r * math.cos(a), r * math.sin(a), 0), WARMO(), dg, 12)
    tapered_shell('ob_rest_glass', rt, 18.15, 18.2, 17.55, 17.6, Z2, Z3, CLEAR(), 0, 2 * math.pi, 96)
    mullions('ob_rest_mull', rt, 18.22, Z2, 17.62, Z3, 7.5, PANEL(), .07)
    annulus('ob_rest_floor_fixed', rt, 5.5, 9.0, Z2, Z2 + .3, CARPET())
    torus('ob_rest_rail', 17.3, .04, (0, 0, Z2 + 1.0), STEELO(), rt, 96, 6)
    rot = node('ob_rest_ring', rt, (0, 0, Z2))
    annulus('ob_rest_floor', rot, 9.0, 17.95, 0, .32, CARPET())
    torus('ob_rest_floor_edge', 9.0, .05, (0, 0, .32), mat('ObBrass', 0xc9a24a, 1, .3), rot, 96, 6)
    for k in range(18):
        a = (k + .5) * 2 * math.pi / 18
        place(skyview_table, rot, f'ob_table{k}', (14.6 * math.cos(a), 14.6 * math.sin(a), .32), a + U)
    clip(rot, 'rotate', 'rotation_euler', [(0, (0, 0, 0)), (60, (0, 0, 2 * math.pi))], linear=True)
    annulus('ob_rest_ceiling', rt, 5.5, 17.7, Z3 - .05, Z3, mat('ObCeilingDark', 0x2a2420, 0, .6))
    rg2 = glow_on(node('ob_rest_lights', rt, (0, 0, Z3 - .07)), 2.1)
    for k in range(36):
        a = (k + .5) * 2 * math.pi / 36
        cyl(f'ob_rdl{k}', .09, .02, (14.6 * math.cos(a), 14.6 * math.sin(a), 0), WARMO(), rg2, 10)
    torus('ob_rest_cove', 10.0, .06, (0, 0, -.02), WARMO(), rg2, 96, 6)
    # roof cap + LED rings + antenna with aviation lights
    lathe('ob_roof', [(17.75, Z3), (17.4, Z3 + 1.2), (14, Z3 + 3.4), (8, Z3 + 5.2), (3, Z3 + 5.8), (0, Z3 + 5.8)], (0, 0, 0), PANEL(), rt, 96, close_bot=False)
    pg = glow_on(node('ob_pod_rings', rt), 2.4)
    torus('ob_ring_low', 16.95, .08, (0, 0, ZD - .25), LEDO(), pg, 128, 6)
    torus('ob_ring_mid', 18.35, .08, (0, 0, Z1 + .4), LEDO(), pg, 128, 6)
    torus('ob_ring_top', 17.8, .08, (0, 0, Z3 + .1), LEDO(), pg, 128, 6)
    ZA = Z3 + 5.8
    lathe('ob_antenna', [(2.0, ZA), (1.6, ZA + 8), (1.0, ZA + 30), (.55, ZA + 55), (.18, ZA + 74), (0, ZA + 74.5)], (0, 0, 0), STEELO(), rt, 24)
    for k, z in enumerate((ZA + 10, ZA + 22, ZA + 34, ZA + 46)):
        r = 1.55 - k * .25
        torus(f'ob_ant_ring{k}', r + .4, .08, (0, 0, z), STEELO(), rt, 24, 6)
        for j in range(6):
            a = j * math.pi / 3
            stick(f'ob_ant_spoke{k}{j}', (0, 0, z), ((r + .4) * math.cos(a), (r + .4) * math.sin(a), z), .04, STEELO(), rt, 4)
    for k, (z, ph) in enumerate(((ZA + 20, 0), (ZA + 45, .15), (ZA + 74.6, .3))):
        place(aviation_light, rt, f'ob_avl{k}', (0, 0, z), 0, 1.6 if k == 2 else 1.0, ph=ph)
    for k in range(4):
        a = k * U + math.pi / 4
        place(aviation_light, rt, f'ob_avl_roof{k}', (16.5 * math.cos(a), 16.5 * math.sin(a), Z3 + 1.4), 0, 1.0, ph=.1 * k)
    # deck furnishing: binoculars, benches, core cladding with sign, info lecterns
    for k in range(16):
        a = (k + .5) * 2 * math.pi / 16
        if slot(a) or A_SKY[0] - .1 < a < A_SKY[1] + .1: continue
        place(binocular, rt, f'ob_bino{k}', (15.6 * math.cos(a), 15.6 * math.sin(a), ZD), a - U)
    for k in range(8):
        a = (k + .5) * 2 * math.pi / 8
        if slot(a) or A_SKY[0] < a < A_SKY[1]: continue
        b = node(f'ob_bench{k}', rt, (10.8 * math.cos(a), 10.8 * math.sin(a), ZD), (0, 0, a + U))
        box(f'ob_bench_s{k}', (2.6, .55, .42), (0, 0, .21), WOODO(), b, bev=.03)
        box(f'ob_bench_b{k}', (2.8, .65, .06), (0, 0, .45), WOODO(), b, bev=.02)
    tapered_shell('ob_core_clad', rt, 5.5, 5.65, 5.5, 5.65, ZD, Z1, WOODO(), A_SLOT + GAP + .05, A_SLOT + 2 * math.pi - GAP - .05, 64)
    cg = glow_on(node('ob_core_sign', rt, (0, 5.7, ZD + 2.6)), 1.7)
    box('ob_core_sign_s', (3.2, .04, .9), (0, 0, 0), SIGN(), cg)
    text('ob_core_sign_t', 'KURO SKY  145 m', .42, (0, 5.75, ZD + 2.46), mat('ObLetters', 0x1c1e22, .8, .3), rt, .02, rot=(U, 0, math.pi))
    # the elevator: glass cab rides the rail from the hall floor to the deck
    cab = node('ob_cab', rt, (0, CAB_Y, 0))
    leaves = glass_elevator(cab)
    lift_keys = [(0, (0, CAB_Y, 0)), (4, (0, CAB_Y, 0)), (18, (0, CAB_Y, ZD)), (24, (0, CAB_Y, ZD)), (38, (0, CAB_Y, 0)), (40, (0, CAB_Y, 0))]
    clip(cab, 'ride', 'location', lift_keys)
    for s, lf in zip((-1, 1), leaves):
        c_, o_ = (s * .6, -1.02, 0), (s * 1.65, -1.02, 0)
        clip(lf, 'open', 'location', [(0, c_), (.5, c_), (1.5, o_)])
        clip(lf, 'flythrough', 'location', [(0, c_), (7.4, c_), (8.4, o_), (9.8, o_), (10.6, c_), (21.0, c_), (22.0, o_), (28, o_)])
    # ================= fly-through (28 s) =================
    ER = 1.7
    T0, T1 = 11.5, 20.5
    clip(cab, 'flythrough', 'location', [(0, (0, CAB_Y, 0)), (T0, (0, CAB_Y, 0)), (T1, (0, CAB_Y, ZD)), (28, (0, CAB_Y, ZD))])
    look = -.12
    flycam(rt, [(0, (46, -165, 62), (U + .08, 0, .27)), (4.0, (0, -42, 4.0), (U + .02, 0, 0)), (6.0, (0, -24.5, 1.8), (U, 0, 0)),
                (8.4, (0, -11.0, 1.7), (U, 0, 0)), (9.8, (0, CAB_Y + .2, ER), (U, 0, 0)), (11.0, (0, CAB_Y + .2, ER), (U + look, 0, math.pi)),
                (T0, (0, CAB_Y + .2, ER), (U + look, 0, math.pi)), (T1, (0, CAB_Y + .2, ZD + ER), (U + look, 0, math.pi)),
                (22.0, (0, CAB_Y + .2, ZD + ER), (U - .05, 0, math.pi)), (24.0, (0, -11.6, ZD + ER), (U - .05, 0, math.pi)),
                (26.0, (-2.5, -13.4, ZD + ER), (U - .02, 0, 1.5 * math.pi)), (28.0, (3.0, -13.6, ZD + ER), (U - .15, 0, 1.5 * math.pi - .9))],
           DOORS, (4.2, 5.6))
    finish(3.0)
obstower.keep_origin = True

ASSETS = {'ka_lm_obstower': obstower, 'ka_obs_binocular': binocular, 'ka_glass_elevator': glass_elevator_prop,
          'ka_skyview_table': skyview_table_prop, 'ka_tower_model': tower_model, 'ka_aviation_light': aviation_light}
if __name__ == '__main__': run(ASSETS)
