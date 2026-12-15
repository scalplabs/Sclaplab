"""Set K: VIP hospital floor 'KURO MEDICAL CENTER' (original design), walk-in, made for drama scenes (the waiting family
outside the operating room, the VIP patient who wakes up, the ICU visit). Elevators open onto a bright corridor with a
white curved nurse station (monitors, files, two nurses); off it: a waiting lounge with linked seat rows, a vending
machine and anxious families; a three-bay ICU behind glass (beds, monitors, IV stands, privacy curtains); an operating
theatre behind double doors under a lit IN SURGERY sign (operating table with a covered patient, twin surgical lamps,
monitors, an instrument trolley and surgeons in green) with a row of benches outside; and at the end a VIP suite
behind a sliding door (an electric bed with a sleeping patient, monitor, IV, get-well flowers and fruit basket, a
cream sofa group, a TV, a city view through the glass).
Clips: 'illuminate', 'open' (OR doors swing, VIP door slides, 3 s), 'on' (IN SURGERY sign switches on, then off at 10 s),
'beep' (ECG traces scroll, heart LEDs pulse), 'breathe' (patients' chests rise, 4 s loop), 'raise' (VIP bed back rises),
'twinkle' (city aircraft lights), 'flythrough' (40 s: elevator -> nurse station -> look in the ICU -> the waiting
benches under the sign -> along the corridor -> through the sliding door to the VIP bed).
Props also exported alone: ka_nurse_station, ka_surgery_sign ('on'), ka_operating_table, ka_icu_bay ('beep'),
ka_waiting_seats, ka_lying_patient ('breathe'), ka_get_well_flowers, ka_fruit_basket.
run: python3 a_set_hospital.py [name ...]"""
from lm_common import *
from a_set_orbital import gen_boxes, aabb
from a_set_datacenter import quad
from a_set_mansion import lounge_sofa_set, GLASS, STEEL
from a_set_wedding import bloom_cluster
from a_set_exchange import traders
from a_set_hq import city_towers
import a_medical as med
from a_city2 import vending_machine

U = math.pi / 2
GO = 3.0
HX, HY0, HY1, HH = 15.0, 0.0, 32.0, 3.2
WHITE = lambda: mat('HsWhite', 0xf3f5f6, 0, .35, coat=.3)
FLOORV = lambda: mat('HsVinyl', 0xd8dcd6, 0, .3, coat=.4, ntex='fabric_gray_nrm.jpg', nstr=.15)
WALLW = lambda: mat('HsWall', 0xe9ecea, 0, .6)
MINT = lambda: mat('HsMint', 0x7fc8b8, 0, .5)
WOOD = lambda: mat('HsWood', 0xb88a5a, 0, .5)
SCRUB = lambda: mat('HsScrub', 0x3f8a74, 0, .8)
GOWN = lambda: mat('HsGown', 0x9ab8d8, 0, .8)
SKIN = lambda: mat('HsSkin', 0xd9a47a, 0, .6)

def panel_light(name, w, d, loc, parent, m):
    box(name, (w, d, .03), loc, m, parent)

# ---------------------------------------------------------------- props
def lying_patient(rt, cover=GOWN, sheet=True, z=.57):
    """a patient lying on their back along +y (head at +y), chest rises ('breathe')"""
    box('lp_legs', (.36, 1.0, .16), (0, -.45, z + .08), cover(), rt, bev=.05)
    ch = node('lp_chest', rt, (0, .35, z + .1))
    box('lp_torso', (.44, .62, .2), (0, 0, 0), cover(), ch, bev=.07)
    clip(ch, 'breathe', 'scale', cyck(4, [(1, 1, 1), (1.03, 1, 1.12)]))
    box('lp_head', (.22, .24, .2), (0, .85, z + .1), SKIN(), rt, bev=.07)
    box('lp_hair', (.23, .1, .21), (0, .97, z + .1), mat('HsHair', 0x1a1612, 0, .8), rt, bev=.05)
    for s in (-1, 1): box(f'lp_arm{s}', (.1, .55, .1), (s * .28, .3, z + .06), SKIN(), rt, bev=.03)
    if sheet: box('lp_sheet', (.8, 1.25, .03), (0, -.3, z + .2), mat('HsSheet', 0xf8fafc, 0, .8), rt, bev=.012)

def patient_prop(rt): place(med.hospital_bed, rt, 'pp_bed', (0, 0, 0)); lying_patient(rt); rest(0)

def nurse_station(rt, W=6.0):
    """curved white counter, front faces -y; staff side +y"""
    n = 20; R = W
    for k in range(n):
        a0 = -.5 + k / n; a = a0 * .5
        x, y = R * math.sin(a), R * (1 - math.cos(a)) - .2
        box(f'ns_front{k}', (W / n * 1.02, .4, 1.1), (x, y, .55), WHITE(), rt, rot=(0, 0, a))
        box(f'ns_top{k}', (W / n * 1.02, .55, .04), (x, y + .05, 1.12), mat('HsCounterTop', 0xc9d6d2, 0, .25, coat=.5), rt, rot=(0, 0, a))
    g = node('ns_glow', rt)
    box('ns_strip', (W * .96, .02, .04), (0, -.42, .9), M_glow('HsStrip', 0x8fe6d8, 6), g)
    glow_on(g, .4)
    box('ns_desk', (W * .9, .7, .75), (0, .7, .375), WHITE(), rt)
    for k in range(4):
        x = -W * .35 + k * W * .23
        m = node(f'ns_mon{k}', rt, (x, .65, .76))
        box(f'ns_mon_stand{k}', (.06, .06, .3), (0, .05, .15), STEEL(), m)
        box(f'ns_mon_body{k}', (.55, .04, .34), (0, 0, .45), mat('HsMon', 0x15171a, .2, .4), m)
        sg = node(f'ns_scr{k}', m)
        quad(f'ns_scr_q{k}', .5, .3, mat('HsChart', 0x000000, 0, .2, emit=0xffffff, emit_s=1.2, tex='noc_wall.jpg', emit_tex=True), sg, (0, -.025, .45))
        glow_on(sg, .5 + k * .1)
    for k in range(6):
        box(f'ns_file{k}', (.04, .26, .32), (-2.4 + k * .06, .9, .91), mat(f'HsFile{k % 3}', (0x3a70b8, 0xd8a030, 0xc84a4a)[k % 3], 0, .6), rt)
    box('ns_fascia', (W * .7, .06, .34), (0, 1.15, 2.05), mat('HsFascia', 0xe0ece8, 0, .4), rt)
    text('ns_sign', 'NURSE STATION  VIP 21F', .13, (0, 1.11, 1.98), mat('HsSignTeal', 0x1d7c6c, 0, .4), rt, .01, 'CENTER')
    traders(rt, [(-1.0, 1.4, 0.0), (1.6, 1.3, .15)], seed=21, name='ns_nurse')
    for o in rt.children_recursive:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('ExJacket'):
            o.data.materials[0] = mat('HsNurse', 0xf4f8fa, 0, .7)
        if o.type == 'MESH' and o.name.startswith('ns_nurse_badge'): o.data.materials[0] = mat('HsBadge', 0x2aa0d0, 0, .5)

def station_prop(rt): nurse_station(rt); finish(1.0)

def surgery_sign(rt, t_on=GO, t_off=10.0):
    box('ss_box', (1.4, .14, .36), (0, 0, 0), mat('HsSignBox', 0x22252a, .3, .4), rt, bev=.02)
    dim = mat('HsSignDim', 0x3a1010, 0, .4)
    box('ss_face_off', (1.3, .02, .28), (0, -.075, 0), dim, rt)
    on = node('ss_on', rt, (0, -.088, 0)); on.scale = OFF
    box('ss_face_on', (1.3, .01, .28), (0, 0, 0), M_glow('HsSignRed', 0xff2020, 10), on)
    text('ss_text', 'IN SURGERY', .15, (0, -.01, -.05), mat('HsSignText', 0xffffff, 0, .3, emit=0xffffff, emit_s=4), on, .004, 'CENTER')
    clip(on, 'on', 'scale', [(0, OFF), (t_on, OFF), (t_on + .05, (1, 1, 1)), (t_off, (1, 1, 1)), (t_off + .05, OFF), (t_off + 1, OFF)])

def sign_prop(rt): surgery_sign(rt, 1.0, 6.0); rest(3.0)

def operating_table(rt, surgeons=True):
    box('ot_base', (.5, .8, .5), (0, 0, .25), STEEL(), rt, bev=.03)
    box('ot_col', (.25, .3, .4), (0, 0, .65), STEEL(), rt)
    box('ot_top', (.6, 2.0, .1), (0, 0, .9), mat('HsOrPad', 0x2a2c30, 0, .5), rt, bev=.03)
    box('ot_drape', (.95, 1.6, .02), (0, -.15, 1.08), mat('HsDrape', 0x3a8a9a, 0, .85), rt, bev=.01)
    for s in (-1, 1): box(f'ot_drape_side{s}', (.02, 1.6, .4), (s * .475, -.15, .89), mat('HsDrape', 0x3a8a9a, 0, .85), rt)
    lp = node('ot_patient', rt, (0, 0, .38)); lying_patient(lp, sheet=False)
    lp.scale = (1, 1, .9)
    # instrument trolley
    tr = node('ot_trolley', rt, (1.2, -.6, 0))
    box('ot_tr_top', (.9, .5, .03), (0, 0, .9), STEEL(), tr)
    box('ot_tr_shelf', (.9, .5, .03), (0, 0, .3), STEEL(), tr)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'ot_tr_leg{sx}{sy}', (sx * .42, sy * .22, 0), (sx * .42, sy * .22, .9), .012, STEEL(), tr, 6)
    box('ot_tr_cloth', (.8, .42, .01), (0, 0, .92), mat('HsDrape', 0x3a8a9a, 0, .85), tr)
    ins = [aabb((.01, .14, .005), (-.3 + k * .06, 0, .93)) for k in range(10)]
    gen_boxes('ot_instruments', ins, mat('MedSteel', 0xd0d5da, 1, .25), tr)
    if surgeons:
        traders(rt, [(-.85, .3, -U), (.85, .1, U), (-.7, -.8, -U * .8)], seed=31, name='ot_surg')
        for o in rt.children_recursive:
            if o.type == 'MESH' and o.data.materials and o.data.materials[0]:
                nm = o.data.materials[0].name
                if nm.startswith('ExJacket') or nm == 'ExPants': o.data.materials[0] = SCRUB()
                elif nm in ('ExHair',): o.data.materials[0] = mat('HsCap', 0x4a9a8a, 0, .8)
                elif nm in ('ExShirt', 'ExBadge', 'ExPaper', 'ExPhone'): o.data.materials[0] = mat('HsMask', 0x9ad0e8, 0, .8)

def ot_prop(rt): operating_table(rt); rest(0)

def icu_bay(rt, W=3.6, D=4.0, curtain=True):
    """glass-fronted bay, front at y=0 facing -y; bed head against the back wall"""
    gw = [aabb((W, .03, 2.2), (0, 0, 1.1))]
    gw = [aabb((W * .3, .03, 2.2), (-W * .35, 0, 1.1)), aabb((W * .3, .03, 2.2), (W * .35, 0, 1.1))]
    gen_boxes('ib_glass', gw, GLASS(), rt)
    fr = [aabb((.05, .05, 2.2), (x, 0, 1.1)) for x in (-W / 2, -W * .2, W * .2, W / 2)] + [aabb((W, .05, .05), (0, 0, 2.2))]
    gen_boxes('ib_frame', fr, mat('HsFrame', 0xb8c0c4, .6, .3), rt)
    d = node('ib_door', rt, (0, -.04, 0))
    box('ib_door_glass', (W * .4, .02, 2.15), (0, 0, 1.08), GLASS(), d)
    box('ib_door_bar', (.03, .05, .8), (W * .18, -.03, 1.0), STEEL(), d)
    box('ib_wall_l', (.12, D, 2.6), (-W / 2, D / 2, 1.3), WALLW(), rt)
    box('ib_back', (W, .12, 2.6), (0, D, 1.3), WALLW(), rt)
    b = node('ib_bed', rt, (0, D - 1.25, 0)); med.hospital_bed(b)
    pn = node('ib_pat', b); lying_patient(pn, cover=lambda: mat('BlanketBlue', 0x9ac0e0, 0, .9))
    place(med.patient_monitor, rt, 'ib_mon', (-.9, D - .6, 0), rz=-.6)
    place(med.iv_drip, rt, 'ib_iv', (.8, D - .7, 0))
    box('ib_gasrail', (W - .4, .08, .25), (0, D - .1, 1.4), mat('HsRail', 0xdce4e6, .3, .4), rt)
    for k in range(4): cyl(f'ib_outlet{k}', .03, .04, (-.8 + k * .5, D - .16, 1.4), mat(f'HsGas{k % 2}', (0x2a8a4a, 0x3a6ac8)[k % 2], 0, .4), rt, 12, rot=(U, 0, 0))
    if curtain:
        import furn
        furn.curtain('ib_curtain', 1.2, 2.3, mat('HsCurtain', 0xa8d4cc, 0, .85, double=True), rt, (W / 2 - 1.3, .4, 0), 7, .07)
    g = node('ib_light', rt); panel_light('ib_panel', 1.2, .6, (0, D / 2, 2.58), g, M_glow('HsPanel', 0xf4fbff, 5)); glow_on(g, .4)

def icu_prop(rt): icu_bay(rt); finish(1.0)

def waiting_seats(rt, n=5, rows=1, people=0.0, seed=1):
    rnd = random.Random(seed); spots = []
    for r in range(rows):
        y = r * 1.4
        box(f'ws_beam{r}', (n * .6 + .1, .08, .06), (0, y + .05, .36), STEEL(), rt)
        for s in (-1, 1): box(f'ws_leg{r}{s}', (.06, .5, .36), (s * (n * .3 - .1), y + .05, .18), STEEL(), rt)
        for k in range(n):
            x = -n * .3 + .3 + k * .6
            box(f'ws_seat{r}_{k}', (.52, .48, .06), (x, y, .45), MINT(), rt, bev=.02)
            box(f'ws_back{r}_{k}', (.52, .06, .45), (x, y + .24, .72), MINT(), rt, bev=.02, rot=(-.12, 0, 0))
            if rnd.random() < people: spots.append((x, y, 0.0))
    if spots:
        from a_set_wedding import seated_person
        for k, (x, y, yaw) in enumerate(spots):
            p = seated_person(rt, f'ws_p{k}', Vector((x, y + .05, -.04)), yaw, rnd)

def seats_prop(rt): waiting_seats(rt, 5, 2, .5); rest(0)

def get_well_flowers(rt, seed=5):
    rnd = random.Random(seed)
    lathe('gf_basket', [(0, 0), (.16, 0), (.24, .2), (.25, .22), (0, .22)], (0, 0, 0), mat('HsWicker', 0xb08a50, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.8), rt, 24)
    torus('gf_handle', .22, .012, (0, 0, .22), mat('HsWicker', 0xb08a50, 0, .8), rt, 32, 6, (U, 0, 0), arc=math.pi)
    bloom_cluster('gf_bloom', (0, 0, .32), .22, 26, rt, rnd)
    box('gf_ribbon', (.3, .01, .5), (.12, -.2, .1), mat('HsRibbon', 0xf0e0f0, 0, .5), rt, rot=(0, -.2, 0))
    box('gf_card', (.1, .005, .07), (-.08, -.2, .26), mat('HsCard', 0xfffdf6, 0, .6), rt, rot=(.3, 0, 0))

def flowers_prop(rt): get_well_flowers(rt); rest(0)

def fruit_basket(rt, seed=6):
    rnd = random.Random(seed)
    lathe('fb_basket', [(0, 0), (.18, 0), (.22, .12), (.23, .13), (0, .13)], (0, 0, 0), mat('HsWicker', 0xb08a50, 0, .8), rt, 24)
    fruit = [(0xe8302a, .045), (0xf0a020, .05), (0x7ab83a, .04), (0x5a1a4a, .018), (0xf4d040, .055)]
    for k in range(18):
        c, r = rnd.choice(fruit); a = rnd.uniform(0, 6.3); d = rnd.uniform(0, .15)
        sphere(f'fb_f{k}', r, (math.cos(a) * d, math.sin(a) * d, .14 + r + .05 * (d < .07)), mat(f'HsFruit{c:06x}', c, 0, .35, coat=.4), rt, 12, 8)
    box('fb_wrap', (.5, .5, .01), (0, 0, .005), mat('HsCello', 0xf4f8ff, 0, .05, alpha=.3), rt)
    cyl('fb_bow', .05, .03, (0, -.2, .15), mat('HsRibbonR', 0xd02030, 0, .4), rt, 12, rot=(U, 0, 0))

def fruit_prop(rt): fruit_basket(rt); rest(0)

# ---------------------------------------------------------------- the set
def hospital(rt):
    rnd = random.Random(9)
    box('hs_slab', (2 * HX + 1, HY1 + 1, .6), (0, HY1 / 2, -.3), mat('HsSlab', 0x55575c, 0, .6), rt)
    f = box('hs_floor', (2 * HX, HY1, .02), (0, HY1 / 2, .01), FLOORV(), rt); uv_box(f, 2)
    box('hs_ceiling', (2 * HX + .4, HY1 + .4, .3), (0, HY1 / 2, HH + .15), mat('HsCeil', 0xf2f3f2, 0, .8), rt)
    # corridor floor accent
    box('hs_corr_line', (.15, HY1 - 2, .021), (0, HY1 / 2 + 1, .012), MINT(), rt)
    # ceiling panel lights
    lg = node('hs_lights', rt); L = []
    for y in range(2, 31, 3): L.append(aabb((1.2, .6, .03), (0, y, HH - .02)))
    for x in (-11, -4.5, 5, 11):
        for y in (3, 8, 13, 19, 25, 29): L.append(aabb((1.2, .6, .03), (x, y, HH - .02)))
    gen_boxes('hs_panels', L, M_glow('HsPanel', 0xf4fbff, 5), lg); glow_on(lg, .2)
    # walls: corridor x = +-1.8 with openings; zone partitions
    W = []
    # left side x = -1.8: openings for the nurse station (y 4..10), ICU (y 12..16 is glass), OR doors (y 22..24)
    for y0, y1 in ((0, 4), (10.5, 11), (17.8, 22), (24, HY1)):
        W.append(aabb((.15, y1 - y0, HH), (-1.8, (y0 + y1) / 2, HH / 2)))
    # right side x = +1.8: waiting lounge open y 2..10, VIP door y 24.5..26
    for y0, y1 in ((0, 2), (10, 24.5), (26.1, HY1)):
        W.append(aabb((.15, y1 - y0, HH), (1.8, (y0 + y1) / 2, HH / 2)))
    W.append(aabb((.15, 1.6, HH - 2.4), (1.8, 25.3, 2.4 + (HH - 2.4) / 2)))
    W.append(aabb((.15, 2.0, HH - 2.4), (-1.8, 23.0, 2.4 + (HH - 2.4) / 2)))
    # zone partitions
    W += [aabb((HX - 1.8, .15, HH), (-(HX + 1.8) / 2, 10.5, HH / 2)), aabb((HX - 1.8, .15, HH), (-(HX + 1.8) / 2, 18.0, HH / 2)),
          aabb((HX - 1.8, .15, HH), ((HX + 1.8) / 2, 10.0, HH / 2)), aabb((HX - 1.8, .15, HH), ((HX + 1.8) / 2, 18.0, HH / 2))]
    W += [aabb((2 * HX, .2, HH), (0, -.1, HH / 2)), aabb((2 * HX, .2, HH), (0, HY1 + .1, HH / 2)), aabb((.2, HY1, HH), (-HX - .1, HY1 / 2, HH / 2))]
    gen_boxes('hs_walls', W, WALLW(), rt)
    # handrails along the corridor
    hr = [aabb((.06, y1 - y0, .06), (s * 1.68, (y0 + y1) / 2, .9)) for s in (-1, 1) for (y0, y1) in ((.4, 3.8), (10.7, 21.3), (26.3, 31.6))]
    gen_boxes('hs_handrail', hr, WOOD(), rt)
    # elevators at y=0 in the corridor end
    for k, x in enumerate((-.6, .6)):
        box(f'hs_elev{k}', (1.0, .05, 2.2), (x, .03, 1.1), mat('HsElev', 0xc8ccd0, 1, .2), rt)
    box('hs_elev_frame', (2.6, .08, 2.5), (0, .02, 1.25), mat('HsFrame', 0xb8c0c4, .6, .3), rt)
    text('hs_floor_no', '21F  VIP WARD', .2, (0, .1, 2.75), mat('HsSignTeal', 0x1d7c6c, 0, .4), rt, .01, 'CENTER', rot=(U, 0, math.pi))
    # nurse station (left, y 4..10) facing the corridor (+x): station front faces -y locally, rotate so it faces +x
    ns = node('hs_ns', rt, (-2.6, 7.2, 0), (0, 0, U)); nurse_station(ns, 5.0)
    # waiting lounge (right, y 0..10)
    for k, (x, y) in enumerate(((6.0, 3.0), (6.0, 6.8), (11.0, 3.0), (11.0, 6.8))):
        place(waiting_seats, rt, f'hs_wait{k}', (x, y, 0), n=5, rows=1, people=.55, seed=k)
    place(vending_machine, rt, 'hs_vend', (14.3, 8.6, 0), rz=U)
    box('hs_tv', (1.6, .06, .9), (14.85, 5.0, 2.0), mat('HsMon', 0x15171a, .2, .4), rt, rot=(0, 0, U))
    tg = node('hs_tv_glow', rt, (14.8, 5.0, 2.0), (0, 0, U))
    quad('hs_tv_scr', 1.5, .82, mat('HsTvScr', 0x000000, 0, .2, emit=0xffffff, emit_s=1.0, tex='market_wall.jpg', emit_tex=True), tg, (0, -.04, 0))
    glow_on(tg, .5)
    # ICU (left, y 10.5..18): three bays facing the corridor
    for k in range(3):
        ib = node(f'hs_icu{k}', rt, (-3.9 - k * 3.7, 13.9, 0)); icu_bay(ib, 3.6, 3.95, curtain=k != 1)
    box('hs_icu_corr', (.15, 6.8, HH), (-1.8, 14.4, HH / 2), GLASS(), rt)
    text('hs_icu_sign', 'ICU', .25, (-1.7, 14.4, 2.7), mat('HsSignTeal', 0x1d7c6c, 0, .4), rt, .01, 'CENTER', rot=(U, 0, U))
    # operating theatre (left, y 18..32) behind double doors at x -1.8, y 22..24
    for s in (-1, 1):
        d = node(f'hs_ordoor{s}', rt, (-1.8, 23.0 + s * 1.0, 0))
        box(f'hs_ordoor_m{s}', (.08, .98, 2.35), (0, -s * .49, 1.18), mat('HsOrDoor', 0xd8dde0, .4, .35), d)
        box(f'hs_ordoor_win{s}', (.09, .3, .4), (0, -s * .49, 1.6), GLASS(), d)
        clip(d, 'open', 'rotation_euler', [(0, (0, 0, 0)), (GO, (0, 0, 0)), (GO + 1.0, (0, 0, -s * 1.4))])
    sg = node('hs_sign', rt, (-1.6, 23.0, 2.62), (0, 0, -U)); surgery_sign(sg, GO, 10.0)
    sg.rotation_euler = (0, 0, U)
    orn = node('hs_or', rt, (-8.5, 25.0, 0), (0, 0, U)); operating_table(orn)
    for k, x in enumerate((-9.5, -7.5)):
        place(med.surgical_lamp, rt, f'hs_slamp{k}', (x, 25.0, HH - 2.6), rz=k * math.pi)
    place(med.patient_monitor, rt, 'hs_or_mon', (-7.0, 26.6, 0), rz=2.6)
    place(med.gurney, rt, 'hs_gurney', (-12.5, 20.0, 0), rz=U)
    # OR equipment: steel wall cabinets, an anaesthesia cart, x-ray viewer, wall screens
    cab = [aabb((1.2, .45, 2.1), (-14.5 + k * 1.25, 31.6, 1.05)) for k in range(4)]
    gen_boxes('hs_or_cabs', cab, mat('MedSteel', 0xd0d5da, 1, .25), rt)
    gen_boxes('hs_or_cab_glass', [aabb((1.0, .02, .9), (-14.5 + k * 1.25, 31.37, 1.5)) for k in range(4)], GLASS(), rt)
    an = node('hs_anaes', rt, (-10.6, 26.2, 0))
    box('hs_an_body', (.7, .6, 1.1), (0, 0, .55), mat('HsAnaes', 0xe4e8ea, .2, .4), an, bev=.03)
    box('hs_an_screen', (.5, .04, .36), (0, -.2, 1.35), mat('HsMon', 0x15171a, .2, .4), an, rot=(.3, 0, 0))
    ag = node('hs_an_glow', an); quad('hs_an_scr', .44, .3, mat('HsChart', 0x000000, 0, .2, emit=0xffffff, emit_s=1.2, tex='noc_wall.jpg', emit_tex=True), ag, (0, -.235, 1.35)); glow_on(ag, .6)
    for k in range(3): cyl(f'hs_an_gas{k}', .06, .6, (-.25 + k * .25, .22, 1.1), mat(f'HsGas{k % 2}', (0x2a8a4a, 0x3a6ac8)[k % 2], 0, .4), an, 12)
    place(med.xray_lightbox, rt, 'hs_xray', (-6.0, 31.75, .2), rz=math.pi)
    for k, y in enumerate((20.5, 29.5)):
        box(f'hs_or_wallmon{k}', (.06, 1.6, .9), (-14.85, y, 1.9), mat('HsMon', 0x15171a, .2, .4), rt)
        wg = node(f'hs_or_wm_glow{k}', rt, (-14.8, y, 1.9), (0, 0, -U))
        quad(f'hs_or_wm{k}', 1.5, .82, mat('HsChart', 0x000000, 0, .2, emit=0xffffff, emit_s=1.2, tex='noc_wall.jpg', emit_tex=True), wg, (0, -.01, 0)); glow_on(wg, .5)
    box('hs_or_floor', (HX - 1.8, 14, .02), (-(HX + 1.8) / 2, 25.0, .013), mat('HsOrFloor', 0x9cc0b8, 0, .3, coat=.5), rt)
    og = node('hs_or_light', rt); gen_boxes('hs_or_panels', [aabb((1.4, 1.4, .03), (x, y, HH - .02)) for x in (-12, -5) for y in (21, 29)], M_glow('HsPanelOr', 0xf0fff8, 7), og); glow_on(og, .5)
    # benches outside the OR, in the corridor, with the waiting family
    place(waiting_seats, rt, 'hs_or_bench', (1.2, 21.0, 0), rz=-U, n=4, rows=1, people=.75, seed=44)
    # VIP suite (right, y 18..32): sliding door at x 1.8, y 24.5..26
    d = node('hs_vipdoor', rt, (1.85, 25.3, 0))
    box('hs_vipdoor_m', (.06, 1.55, 2.38), (0, 0, 1.19), WOOD(), d)
    clip(d, 'open', 'location', [(0, (1.85, 25.3, 0)), (GO, (1.85, 25.3, 0)), (GO + 1.5, (1.85, 23.6, 0))])
    clip(d, 'flythrough', 'location', [(0, (1.85, 25.3, 0)), (31.0, (1.85, 25.3, 0)), (32.5, (1.85, 23.6, 0)), (40, (1.85, 23.6, 0))])
    text('hs_vip_plate', 'VIP 2101', .1, (1.75, 26.6, 1.7), mat('HsGold', 0xc8a050, 1, .25), rt, .006, 'CENTER', rot=(U, 0, -U))
    vf = box('hs_vip_floor', (HX - 1.9, 14, .02), ((HX + 1.8) / 2, 25.0, .014), mat('HsVipFloor', 0x9a7a58, 0, .4, coat=.4), rt); uv_box(vf, 3)
    bd = node('hs_vipbed', rt, (11.5, 25.0, 0), (0, 0, -U)); med.hospital_bed(bd)
    pt = node('hs_vippat', bd); lying_patient(pt, cover=lambda: mat('HsVipBlanket', 0xf2ece2, 0, .85))
    place(med.patient_monitor, rt, 'hs_vip_mon', (13.6, 26.4, 0), rz=-2.4)
    place(med.iv_drip, rt, 'hs_vip_iv', (13.2, 23.6, 0))
    place(get_well_flowers, rt, 'hs_vip_flowers', (13.0, 29.0, .75), sc=1.2)
    box('hs_vip_cab', (1.2, .5, .75), (13.0, 29.2, .375), WOOD(), rt)
    place(fruit_basket, rt, 'hs_vip_fruit', (12.6, 21.8, .75))
    box('hs_vip_side', (.6, .5, .75), (12.6, 21.8, .375), WOOD(), rt)
    so = node('hs_vip_sofa', rt, (6.2, 25.0, 0), (0, 0, U)); so.scale = (.62, .62, .62); lounge_sofa_set(so)
    box('hs_vip_tv', (.06, 2.0, 1.1), (2.0, 25.0, 1.7), mat('HsMon', 0x15171a, .2, .4), rt)
    for k, y in enumerate((20.0, 30.0)):
        place(get_well_flowers, rt, f'hs_vip_fl{k}', (3.0, y, 0), sc=1.6, seed=k + 8)
    # VIP glass wall on the outside face x = +HX, city view
    gen_boxes('hs_vip_glass', [aabb((.03, 13.8, HH), (HX, 25.0, HH / 2))], GLASS(), rt)
    gen_boxes('hs_vip_mull', [aabb((.1, .1, HH), (HX, y, HH / 2)) for y in range(18, 33, 2)], mat('HsFrame', 0xb8c0c4, .6, .3), rt)
    box('hs_wall_right_lo', (.2, 18, HH), (HX + .1, 9.0, HH / 2), WALLW(), rt)
    import furn
    furn.curtain('hs_vip_curtain', 2.6, HH - .2, mat('HsVipCurtain', 0xe8dcc8, 0, .85, double=True), rt, (HX - .25, 18.4, 0), 10, .1, rot=U)
    cc = node('hs_city', rt, (0, 16, 0)); city_towers(cc, 220, 60, 380, -80.0, seed=12, exclude=lambda x, y: abs(x) < 35 and abs(y) < 35)
    E = 1.65
    flycam(rt, [(0, (0, .6, E), (U, 0, 0)), (3.0, (0, 4.0, E), (U, 0, .5)), (7.0, (-.4, 8.0, E), (U, 0, .9)), (11.0, (0, 13.0, E), (U, 0, U * .9)),
                (15.0, (0, 17.0, E), (U, 0, .2)), (19.0, (.4, 20.5, E), (U - .05, 0, U * .9)), (23.0, (.2, 22.8, E), (U - .02, 0, U * .6)),
                (27.0, (0, 24.8, E), (U, 0, -U * .6)), (31.0, (.6, 25.3, E), (U, 0, -U)), (35.0, (3.5, 25.3, E), (U - .05, 0, -U)),
                (40.0, (7.5, 25.0, E + .1), (U - .12, 0, -U))])
    finish(2.0)
hospital.keep_origin = True

ASSETS = {'ka_set_hospital': hospital, 'ka_nurse_station': station_prop, 'ka_surgery_sign': sign_prop, 'ka_operating_table': ot_prop,
          'ka_icu_bay': icu_prop, 'ka_waiting_seats': seats_prop, 'ka_lying_patient': patient_prop, 'ka_get_well_flowers': flowers_prop,
          'ka_fruit_basket': fruit_prop}
if __name__ == '__main__': run(ASSETS)
