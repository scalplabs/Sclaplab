"""Set A3: airport gate 'KURO AIR' (original design), walk-in: a 90 m terminal on a 3 m podium with a wave roof and
tree columns, curbside drop-off with taxis, check-in islands with bag belts, a big departure board, a cafe kiosk,
gate seating facing the apron, a gate podium, an L-shaped jet bridge, and a 38 m twin-engine airliner parked nose-in
with a full cabin (27 rows of 3+3 seats, overhead bins, galley), apron markings, a baggage tug with carts and a belt loader.
Clips: 'illuminate' (terminal lights, boards, signs, cabin lights), 'open' (terminal doors), 'board' (plane door),
'spin' (engine fans), 'pushback' (bridge retracts, tug pushes the plane back and turns it, 20 s),
'flythrough' (34 s: curbside -> doors open -> check-in hall under the departure board -> gate seats facing the plane ->
down the jet bridge -> through the plane door -> along the cabin aisle).
Props also exported alone: ka_airliner ('takeoff' 24 s roll -> rotate -> climb with gear up, 'spin', 'board'),
ka_jet_bridge, ka_departure_board, ka_checkin_counter, ka_gate_seats, ka_baggage_tug, ka_luggage_trolley, ka_suitcase_set,
ka_airline_seat_row.
run: python3 a_set_airport.py [name ...]"""
from lm_common import *
from a_set_aquarium import sweep
from a_city2 import taxi
from a_home import monstera

U = math.pi / 2
FUS = lambda: mat('ApFuselage', 0xf6f7f8, .2, .25, coat=.6, double=True)
LIV = lambda: mat('ApLivery', 0x1f4f9e, .1, .3, coat=.6)
LIV2 = lambda: mat('ApLiveryRed', 0xd23a3a, .1, .3, coat=.6)
WING = lambda: mat('ApWing', 0xd9dde2, .4, .3, double=True)
ENG = lambda: mat('ApEngine', 0xe8eaee, .5, .25, coat=.4)
DARKP = lambda: mat('ApDark', 0x1c1f24, .5, .4)
WINDOW = lambda: mat('ApWindow', 0x1a2633, .2, .05, coat=1)
RUBBER = lambda: mat('ApTyre', 0x1b1b1d, 0, .8)
CHROME = lambda: mat('ApChrome', 0xc9ced4, 1, .15)
STEEL = lambda: mat('ApSteel', 0xa9b0b8, .9, .3)
CONC = lambda: mat('ApConcrete', 0xd4d1cb, 0, .7)
ASPH = lambda: mat('ApAsphalt', 0x3c3e42, 0, .85)
TERRA = lambda: mat('ApFloor', 0xcfcac2, .05, .2, coat=.5)
CLEAR = lambda: mat('ApClear', 0xe8f2f6, 0, .02, transm=1.0, ior=1.45)
ROOFW = lambda: mat('ApRoofUnder', 0xe8dfd0, 0, .55, double=True)
ROOFT = lambda: mat('ApRoofTop', 0xbcc2c8, .6, .35, double=True)
WOODP = lambda: mat('ApWood', 0xb07a48, 0, .45, coat=.3)
SEATB = lambda: mat('ApSeatBlue', 0x274a86, 0, .8)
SEATH = lambda: mat('ApHeadrest', 0xe9e4da, 0, .8)
GATEC = lambda: mat('ApGateChair', 0x3a3f48, .3, .45)
YELM = lambda: mat('ApYellowMark', 0xf2c12e, 0, .6)
WHM = lambda: mat('ApWhiteMark', 0xf2f2f0, 0, .6)
LIGHTP = lambda: M_glow('ApLightPanel', 0xfff6e6, 4)
SKYWIN = lambda: M_glow('ApSkyWindow', 0xcfe6ff, 2.5)
BOARD = lambda: mat('ApBoardBlack', 0x0e1014, .2, .4)
AMBER = lambda: M_glow('ApAmberText', 0xffc24a, 5)
WHITEL = lambda: M_glow('ApWhiteText', 0xf2f6ff, 4)
GREENL = lambda: M_glow('ApGreenText', 0x5cff8a, 5)

# ------------------------------------------------------------------ airliner (faces +y, fuselage axis z = ZC)
R = 2.0; ZC = 4.0; FLOOR = 3.0
def airliner(rt, interior=True, clips=True):
    F = FUS()
    def axial(name, prof, y0, m, parent, tilt=0.0, zc=ZC):
        """lathe whose axis runs along +y from y0 (profile z = distance along the axis)"""
        o = lathe(name, prof, (0, y0, zc), m, parent, 48, close_top=False, close_bot=False)
        o.rotation_euler = (-U + tilt, 0, 0); return o
    axial('al_body_rear', [(R, 0), (R, 25.9)], -13.0, F, rt)
    # door section with an opening on the left (-x)
    ds = tapered_shell('al_body_door', rt, R - .06, R, R - .06, R, 0, 1.2, F, math.pi + .5, 3 * math.pi - .5, 48)
    ds.location = (0, 12.9, ZC); ds.rotation_euler = (-U, 0, 0)
    NOSE = [(0, R, 0), (1.2, R * .985, -.02), (2.4, R * .93, -.08), (3.4, R * .82, -.2), (4.2, R * .64, -.36), (4.8, R * .44, -.5), (5.2, R * .24, -.6), (5.42, R * .08, -.64), (5.5, 0, -.65)]
    TAIL = [(0, R, 0), (1.5, R * .97, .06), (3.0, R * .86, .26), (4.5, R * .68, .56), (5.8, R * .48, .88), (6.9, R * .3, 1.18), (7.7, R * .16, 1.38), (8.1, 0, 1.46)]
    def loft(name, secs, y0, sgn):
        N = 48; verts, faces = [], []
        for d, r, dz in secs:
            if r == 0: verts.append((0, y0 + sgn * d, ZC + dz)); continue
            for i in range(N):
                a = 2 * math.pi * i / N
                verts.append((r * math.cos(a), y0 + sgn * d, ZC + dz + r * math.sin(a)))
        for k in range(len(secs) - 1):
            if secs[k + 1][1] == 0:
                tip = len(verts) - 1
                for i in range(N): faces.append((k * N + i, k * N + (i + 1) % N, tip)[::sgn])
            else:
                for i in range(N): faces.append((k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i)[::sgn])
        o = mesh_obj(name, verts, faces, F, rt); shade(o, True, 50); return o
    loft('al_nose', NOSE, 14.1, 1)
    loft('al_tail', TAIL, -13.0, -1)
    def nose_pt(d, ang):
        for (d0, r0, z0), (d1, r1, z1) in zip(NOSE, NOSE[1:]):
            if d0 <= d <= d1:
                f = (d - d0) / (d1 - d0); r, dz = r0 + (r1 - r0) * f, z0 + (z1 - z0) * f
                return Vector((r * math.cos(ang), 14.1 + d, ZC + dz + r * math.sin(ang)))
    def nose_patch(name, d0, d1, a0, a1, m, off=.02, nd=4, na=6):
        verts, faces = [], []
        for i in range(nd + 1):
            for j in range(na + 1):
                d = d0 + (d1 - d0) * i / nd; a = a0 + (a1 - a0) * j / na
                p = nose_pt(d, a); c = nose_pt(d, a); c2 = Vector((0, p.y, 0)); r_ = p - nose_pt(d, U) + Vector((0, 0, 0))
                n = (p - Vector((0, p.y, ZC + [z for (dd, rr, z) in NOSE if dd <= d][-1]))).normalized()
                verts.append(tuple(p + n * off))
        for i in range(nd):
            for j in range(na):
                k = i * (na + 1) + j; faces.append((k, k + 1, k + na + 2, k + na + 1))
        o = mesh_obj(name, verts, faces, m, rt); shade(o, True, 60); return o
    for k, (a0, a1) in enumerate(((U - .02, U - .5), (U - .56, U - 1.0), (U + .02, U + .5), (U + .56, U + 1.0))):
        nose_patch(f'al_windscreen{k}', 3.45, 4.05, a0, a1, WINDOW())
    # belly fairing + livery
    sphere('al_fairing', 1.0, (0, -1.0, ZC - 1.75), F, rt, 24, 12, (1.7, 5.0, .5))
    for s in (-1, 1):
        box(f'al_cheat{s}', (.02, 24.3, .26), (s * (R + .005), .65, ZC - .62), LIV(), rt)
        box(f'al_cheat_r{s}', (.02, 24.3, .08), (s * (R + .005), .65, ZC - .82), LIV2(), rt)
        text(f'al_name{s}', 'KURO AIR', .62, (s * (R + .01), 8.0, ZC + .95), LIV(), rt, .01, rot=(U, 0, s * U))
        for k in range(30):
            y = -11.0 + k * .82
            if 12.6 < y < 14.4: continue
            box(f'al_win{s}_{k}', (.03, .26, .36), (s * (R - .005), y, ZC + .45), WINDOW(), rt, bev=.08)
        # door outlines
        for yd in (13.5, -10.5):
            if s < 0 and yd == 13.5: continue
            ML = mat('ApDoorLine', 0x9aa1aa, .3, .4)
            a_ = (0 if s > 0 else math.pi) - .47
            for dy_ in (-.48, .48): torus(f'al_door_lv{s}{yd}{dy_}', R, .014, (0, yd + dy_, ZC), ML, rt, 12, 6, (U, 0, 0), .94, a_)
            for e in (-.47, .47):
                b_ = box(f'al_door_lh{s}{yd}{e}', (.028, .96, .028), (s * R * math.cos(e), yd, ZC + R * math.sin(e)), ML, rt)
    # front left door (opens outwards along the body)
    dn = node('al_door', rt, (-R + .04, 14.0, ZC))
    box('al_door_panel', (.08, 1.0, 1.9), (-.04, -.5, 0), F, dn, bev=.03)
    box('al_door_win', (.02, .22, .3), (-.09, -.5, .45), WINDOW(), dn)
    if clips:   # swings inwards and forwards, clear of the jet bridge
        clip(dn, 'board', 'rotation_euler', [(0, (0, 0, 0)), (2.0, (0, 0, 1.9))])
    rest_door = dn
    # wings (low, swept, dihedral) with winglets
    for s in (-1, 1):
        root_le, root_te, tip_le, tip_te = 2.2, -4.8, -4.6, -6.5
        rz, tz, span = ZC - 1.35, ZC - 1.35 + 1.45, 17.0
        th0, th1 = .5, .14
        v = [(s * 1.4, root_le, rz), (s * span, tip_le, tz), (s * span, tip_te, tz), (s * 1.4, root_te, rz),
             (s * 1.4, root_le - .8, rz + th0), (s * span, tip_le - .3, tz + th1), (s * span, tip_te + .3, tz + th1 * .5), (s * 1.4, root_te + 1, rz + th0 * .6)]
        f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)]
        o = mesh_obj(f'al_wing{s}', v, f, WING(), rt); o.data.flip_normals() if s < 0 else None
        wl = [(s * span, tip_le, tz), (s * span, tip_te, tz), (s * (span + .25), tip_te - .9, tz + 2.0), (s * (span + .25), tip_te - .2, tz + 2.0)]
        mesh_obj(f'al_winglet{s}', wl, [(0, 1, 2, 3)], LIV(), rt)
        for k in range(3):
            fy = -4.5 - k * .7
            box(f'al_flap_track{s}{k}', (.18, 1.4, .2), (s * (4.5 + k * 3.5), fy - .2 - k * .25, rz + .05 + k * .25), WING(), rt, bev=.05)
        # engine
        ex, ey, ez = s * 6.2, 3.4, ZC - 2.2
        en = node(f'al_engine{s}', rt, (ex, ey, ez))
        lathe(f'al_nacelle{s}', [(1.02, 0), (1.08, .5), (1.05, 2.2), (.86, 3.6), (.6, 4.2)], (0, 0, 0), ENG(), en, 40, close_top=False, close_bot=False).rotation_euler = (U, 0, 0)
        torus(f'al_lip{s}', 1.02, .08, (0, 0, 0), CHROME(), en, 40, 8, rot=(U, 0, 0))
        lathe(f'al_core{s}', [(.55, 3.4), (.45, 4.6), (.2, 5.1), (0, 5.2)], (0, 0, 0), DARKP(), en, 24).rotation_euler = (U, 0, 0)
        fan = node(f'al_fan{s}', en, (0, -.35, 0))
        cyl(f'al_fan_back{s}', .98, .05, (0, -.5, 0), DARKP(), en, 32, rot=(U, 0, 0))
        cyl(f'al_fan_hub{s}', .3, .2, (0, .1, 0), DARKP(), fan, 24, rot=(U, 0, 0))
        lathe(f'al_spinner{s}', [(.32, 0), (.25, .3), (0, .55)], (0, .02, 0), mat('ApSpinner', 0x2a2d33, .8, .3), fan, 24, close_bot=False).rotation_euler = (-U, 0, 0)
        for k in range(18):
            a = 2 * math.pi * k / 18
            b = box(f'al_blade{s}{k}', (.12, .03, .62), (.6 * math.cos(a), -.03, .6 * math.sin(a)), mat('ApBlade', 0x8a9098, .9, .25), fan)
            b.rotation_mode = 'ZYX'; b.rotation_euler = (0, -a + U, .5)
        if clips: clip(fan, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (2.0, (0, 2 * math.pi * 3, 0))], linear=True)
        box(f'al_pylon{s}', (.3, 3.6, .55), (ex, ey - 1.6, ez + 1.05), ENG(), rt, bev=.1)
    # tail: fin + stabilisers
    fin = [(0, -11.8, ZC + 1.6), (0, -18.3, ZC + 8.6), (0, -20.0, ZC + 8.6), (0, -19.2, ZC + 1.2)]
    mesh_obj('al_fin', fin, [(0, 1, 2, 3)], LIV(), rt)
    box('al_fin_thick', (.36, 1.0, 1.0), (0, -14.5, ZC + 2.0), LIV(), rt).scale = (1, 5.5, 1)
    for s in (-1, 1):
        text(f'al_fin_logo{s}', 'K', 2.2, (s * .05, -16.6, ZC + 4.2), mat('ApLogo', 0xf6f7f8, .1, .3), rt, .02, rot=(U, 0, s * U))
        st = [(s * .5, -15.4, ZC + 1.25), (s * 6.4, -18.8, ZC + 1.65), (s * 6.4, -19.8, ZC + 1.65), (s * .5, -18.6, ZC + 1.25)]
        mesh_obj(f'al_stab{s}', st, [(0, 1, 2, 3)], WING(), rt)
    # landing gear
    gear = node('al_gear', rt)
    def wheelset(name, x, y, n=2):
        for k in range(n):
            for s in (-1, 1):
                cyl(f'{name}_tyre{k}{s}', .55, .35, (x + s * .32 - (.35 if s < 0 else 0) + (0 if s < 0 else 0), y + k * 1.25 - (n - 1) * .62, .55), RUBBER(), gear, 24, rot=(0, U, 0))
                cyl(f'{name}_hub{k}{s}', .3, .37, (x + s * .32 - (.36 if s < 0 else 0), y + k * 1.25 - (n - 1) * .62, .55), CHROME(), gear, 16, rot=(0, U, 0))
        stick(f'{name}_strut', (x, y, .55), (x, y, ZC - 1.3), .14, CHROME(), gear, 12)
    wheelset('al_ng', 0, 15.6, 1)
    for s in (-1, 1): wheelset(f'al_mg{s}', s * 3.0, -2.2, 2)
    # cabin interior
    if interior:
        box('al_cabin_floor', (3.4, 25.6, .1), (0, 0.6, FLOOR - .05), mat('ApCabinFloor', 0x5a5f68, 0, .7), rt)
        box('al_aisle', (.55, 24.0, .02), (0, 0.4, FLOOR + .01), mat('ApCarpet', 0x2b3a6a, 0, .95), rt)
        for s in (-1, 1):
            box(f'al_bins{s}', (.7, 24.5, .45), (s * 1.15, .4, ZC + 1.05), mat('ApBins', 0xeeeae2, 0, .6), rt, bev=.12)
            box(f'al_bin_lip{s}', (.03, 24.5, .05), (s * .79, .4, ZC + .84), CHROME(), rt)
            for k in range(30):
                y = -11.0 + k * .82
                if 12.6 < y < 14.4: continue
                box(f'al_iwin{s}_{k}', (.02, .24, .34), (s * (R - .09), y, ZC + .45), SKYWIN(), rt, bev=.08)
            box(f'al_wall_panel{s}', (.04, 24.5, .7), (s * (R - .3), .4, ZC - .4), mat('ApWallPanel', 0xeeeae2, 0, .6), rt)
        cl = node('al_cabin_lights', rt)
        box('al_ceiling', (1.2, 24.5, .05), (0, .4, ZC + 1.72), mat('ApCeilingPanel', 0xf3efe8, 0, .6), rt)
        for s in (-1, 1): box(f'al_cove{s}', (.05, 24.5, .05), (s * .62, .4, ZC + 1.66), LIGHTP(), cl)
        glow_on(cl, .2)
        for r_ in range(27):
            y = 11.8 - r_ * .82
            rn = node(f'al_row{r_}', rt, (0, y, FLOOR))
            seat_row(rn, join_it=True)
        box('al_galley', (3.3, .3, 1.9), (0, 15.2, FLOOR + .95), mat('ApGalley', 0xd9d5cc, .2, .4), rt)
        box('al_galley_door', (.8, .32, 1.8), (0, 15.2, FLOOR + .9), mat('ApCurtain', 0x2b3a6a, 0, .9), rt)
        box('al_rear_bulk', (3.3, .3, 2.0), (0, -11.6, FLOOR + 1.1), mat('ApGalley', 0xd9d5cc, .2, .4), rt)
        box('al_exit_sign', (.6, .05, .18), (0, -11.42, FLOOR + 2.05), M_glow('ApExit', 0x3cff6a, 5), cl)
    return rest_door

def seat_row(rt, join_it=False):
    """3 + 3 economy seats, aisle .55 m, facing +y"""
    obs = []
    for s in (-1, 1):
        for k in range(3):
            x = s * (.5 + k * .48)
            obs.append(box(f'sr_base{s}{k}', (.44, .46, .1), (x, 0, .42), SEATB(), rt, bev=.04))
            obs.append(box(f'sr_back{s}{k}', (.44, .1, .7), (x, -.22, .82), SEATB(), rt, bev=.04, rot=(-.12, 0, 0)))
            obs.append(box(f'sr_head{s}{k}', (.38, .02, .22), (x, -.165, 1.07), SEATH(), rt, rot=(-.12, 0, 0)))
            obs.append(box(f'sr_tray{s}{k}', (.38, .02, .3), (x, -.28, .78), mat('ApTray', 0x9aa0a8, 0, .5), rt, rot=(-.12, 0, 0)))
        for k in range(4):
            x = s * (.26 + k * .48)
            obs.append(box(f'sr_arm{s}{k}', (.05, .42, .05), (x, 0, .62), DARKP(), rt))
        obs.append(box(f'sr_frame{s}', (1.4, .06, .3), (s * .98, 0, .2), STEEL(), rt))
    if join_it:
        bpy.context.view_layer.update(); join(rt.name + '_m', obs, rt)

def seat_row_prop(rt): seat_row(rt)

def airliner_prop(rt0):
    rt = node('al_body', rt0)
    d = airliner(rt)
    # 'takeoff': roll 0-12 s accelerating, rotate 12-14 s, climb, gear up at 16-18 s
    keys, rk = [], []
    for k in range(49):
        t = k * .5
        if t <= 14: y = .5 * 1.35 * t * t; z = 0.0; p = 0.0 if t < 12 else .16 * (t - 12) / 2
        else:
            y = .5 * 1.35 * 14 * 14 + 19 * (t - 14); z = 3.2 * (t - 14) ** 1.25; p = .16
        keys.append((t, (0, y, z))); rk.append((t, (p, 0, 0)))
    clip(rt, 'takeoff', 'location', keys)
    clip(rt, 'takeoff', 'rotation_euler', rk)
    g = [o for o in rt.children if o.name.startswith('al_gear')][0]
    clip(g, 'takeoff', 'scale', [(0, (1, 1, 1)), (16, (1, 1, 1)), (18, (.001, .001, .001)), (24, (.001, .001, .001))])
    finish(1.0)
airliner_prop.keep_origin = True

# ------------------------------------------------------------------ terminal pieces
def departure_board(rt, W=9.0, H=4.0, two_sided=True):
    box('db_case', (W, .4, H), (0, 0, 0), BOARD(), rt, bev=.06)
    box('db_head', (W, .45, .6), (0, 0, H / 2 - .3), mat('ApBoardHead', 0x1f4f9e, .2, .4), rt)
    gl = node('db_glow', rt)
    rows = [('KR 101', 'SEOUL', '09:40', '3', 'BOARDING', GREENL), ('KR 707', 'PARIS', '10:05', '7', 'GATE OPEN', GREENL),
            ('KR 220', 'TOKYO', '10:20', '12', 'ON TIME', WHITEL), ('KR 314', 'NEW YORK', '10:45', '5', 'ON TIME', WHITEL),
            ('KR 088', 'SYDNEY', '11:10', '9', 'DELAYED', AMBER), ('KR 552', 'LONDON', '11:30', '7', 'ON TIME', WHITEL),
            ('KR 609', 'BANGKOK', '11:55', '14', 'ON TIME', WHITEL), ('KR 930', 'ROME', '12:15', '2', 'CHECK-IN', AMBER)]
    for face in ((-1,) if not two_sided else (-1, 1)):
        y = face * .21; rot = (U, 0, 0 if face < 0 else math.pi)
        sgn = 1 if face < 0 else -1
        text(f'db_title{face}', 'DEPARTURES', .36, (sgn * -W / 2 + sgn * .3, face * .24, H / 2 - .45), WHITEL(), gl, .01, 'LEFT', rot)
        cols = [-W / 2 + .3, -W / 2 + 1.9, -W / 2 + 4.1, -W / 2 + 5.4, -W / 2 + 6.4]
        heads = ['FLIGHT', 'DESTINATION', 'TIME', 'GATE', 'STATUS']
        for c, h in zip(cols, heads): text(f'db_h{face}{h}', h, .18, (sgn * c, y, H / 2 - .9), AMBER(), gl, .005, 'LEFT', rot)
        for i, row in enumerate(rows):
            z = H / 2 - 1.3 - i * .36
            for j, c in enumerate(cols):
                text(f'db_r{face}{i}{j}', row[j], .2, (sgn * c, y, z), row[5]() if j == 4 else (AMBER() if j < 1 else WHITEL()), gl, .005, 'LEFT', rot)
            box(f'db_sep{face}{i}', (W - .4, .01, .01), (0, y, z - .1), mat('ApBoardLine', 0x2a2f38, 0, .5), rt)
    glow_on(gl, .4)

def departure_board_prop(rt):
    n = node('dbp', rt, (0, 0, 3.0)); departure_board(n)
    for x in (-3, 3): stick(f'dbp_cable{x}', (x, 0, 5.0), (x, 0, 9.0), .015, STEEL(), rt, 6)
    finish(1.0)

def suitcase(rt, w=.45, h=.68, d=.26, col=0x2a6fb0):
    m = mat(f'ApCase{col:06x}', col, .1, .35, coat=.5)
    box('sc_shell', (w, d, h), (0, 0, h / 2 + .06), m, rt, bev=.05)
    for k in range(4): box(f'sc_rib{k}', (.02, d + .01, h - .1), (-w / 2 + .08 + k * (w - .16) / 3, 0, h / 2 + .06), m, rt)
    box('sc_handle', (.18, .04, .04), (0, 0, h + .1), DARKP(), rt)
    for x in (-w / 2 + .05, w / 2 - .05):
        for y in (-d / 2 + .04, d / 2 - .04): cyl(f'sc_wheel{x}{y}', .03, .03, (x, y, .03), RUBBER(), rt, 10, rot=(0, U, 0))
    for x in (-.08, .08): stick(f'sc_tele{x}', (x, d / 2 - .03, h + .06), (x, d / 2 - .03, h + .5), .012, CHROME(), rt, 6)
    box('sc_tele_grip', (.22, .03, .04), (0, d / 2 - .03, h + .51), DARKP(), rt)

def suitcase_set(rt):
    for k, (col, sc, x) in enumerate([(0x2a6fb0, 1.0, 0), (0xd23a3a, .8, .6), (0xf2c12e, .65, 1.1), (0x2b2b2f, 1.1, -.65)]):
        place(suitcase, rt, f'ss_case{k}', (x, 0, 0), rz=.1 * k, sc=sc, col=col)

def luggage_trolley(rt, loaded=True):
    box('lt_bed', (.6, 1.0, .05), (0, 0, .25), STEEL(), rt)
    for x in (-.28, .28): stick(f'lt_frame{x}', (x, -.5, .25), (x, -.6, 1.1), .02, STEEL(), rt, 8)
    stick('lt_handle', (-.32, -.62, 1.1), (.32, -.62, 1.1), .025, mat('ApHandleRed', 0xd23a3a, 0, .5), rt, 10)
    box('lt_back', (.6, .04, .5), (0, -.52, .55), STEEL(), rt)
    for x in (-.26, .26):
        for y in (-.4, .4): cyl(f'lt_wheel{x}{y}', .09, .04, (x, y, .09), RUBBER(), rt, 14, rot=(0, U, 0))
    if loaded:
        place(suitcase, rt, 'lt_case1', (0, .05, .28), rz=U, col=0x2a6fb0)
        place(suitcase, rt, 'lt_case2', (0, -.1, .28 + .3), rz=U, sc=.8, col=0xd23a3a).rotation_euler = (U, 0, U)

def checkin_counter(rt, n=6, sign='CHECK-IN'):
    W = 2.2
    for k in range(n):
        x = (k - (n - 1) / 2) * W
        box(f'cc_desk{k}', (1.7, .8, 1.05), (x, 0, .525), mat('ApDesk', 0xf3f1ec, .1, .35, coat=.4), rt, bev=.05)
        box(f'cc_desk_top{k}', (1.75, .85, .05), (x, 0, 1.07), WOODP(), rt, bev=.02)
        box(f'cc_scale{k}', (.8, .8, .3), (x + 1.0, -.1, .15), STEEL(), rt, bev=.03)
        box(f'cc_screen{k}', (.4, .04, .3), (x - .3, .2, 1.3), DARKP(), rt)
        box(f'cc_num_sign{k}', (.5, .06, .3), (x, .35, 2.4), mat('ApSignBlue', 0x1f4f9e, .2, .4), rt)
        text(f'cc_num{k}', f'{k + 1:02d}', .18, (x, .31, 2.33), WHITEL(), rt, .01)
    box('cc_belt', (n * W, .7, .1), (0, 1.0, .55), DARKP(), rt)
    for k in range(int(n * W / .3)): box(f'cc_roller{k}', (.04, .68, .02), (-n * W / 2 + k * .3 + .15, 1.0, .61), CHROME(), rt)
    box('cc_back_wall', (n * W + .6, .3, 3.2), (0, 1.6, 1.6), mat('ApSignBlue', 0x1f4f9e, .2, .4), rt)
    box('cc_back_hole', (n * W - .4, .32, .7), (0, 1.6, .75), DARKP(), rt)
    gl = node('cc_glow', rt)
    text('cc_title', 'KURO AIR  ' + sign, .5, (0, 1.44, 2.55), WHITEL(), gl, .02)
    glow_on(gl, .5)
    for k in range(n + 1):
        x = (k - n / 2) * W
        cyl(f'cc_qpost{k}', .04, 1.0, (x, -2.4, 0), CHROME(), rt, 10)
        if k < n: box(f'cc_qbelt{k}', (W - .1, .01, .06), (x + W / 2, -2.4, .92), mat('ApQueueBelt', 0x1f4f9e, 0, .6), rt)

def checkin_prop(rt): checkin_counter(rt, 4); finish(1.0)

def gate_seats(rt, n=8):
    obs = []
    stick('gs_beam', (-(n * .6) / 2, 0, .38), ((n * .6) / 2, 0, .38), .04, STEEL(), rt, 10)
    for x in (-(n * .6) / 2 + .3, (n * .6) / 2 - .3):
        box(f'gs_leg{x}', (.06, .5, .38), (x, 0, .19), STEEL(), rt)
    for k in range(n):
        x = (k - (n - 1) / 2) * .6
        box(f'gs_seat{k}', (.52, .5, .06), (x, .02, .45), GATEC(), rt, bev=.02)
        box(f'gs_back{k}', (.52, .05, .55), (x, -.24, .75), GATEC(), rt, bev=.02, rot=(-.15, 0, 0))
        if k: box(f'gs_arm{k}', (.04, .42, .04), (x - .3, 0, .64), CHROME(), rt)

def gate_seats_prop(rt): gate_seats(rt)

def baggage_tug(rt):
    box('bt_body', (1.6, 2.6, .7), (0, 0, .65), mat('ApTugYellow', 0xf2c12e, .1, .4, coat=.3), rt, bev=.08)
    box('bt_cab', (1.4, 1.0, 1.0), (0, -.5, 1.5), mat('ApTugYellow', 0xf2c12e, .1, .4, coat=.3), rt, bev=.06)
    box('bt_cab_glass', (1.42, .9, .6), (0, -.5, 1.6), CLEAR(), rt)
    for x in (-.8, .8):
        for y in (-.85, .85): cyl(f'bt_wheel{x}{y}', .32, .25, (x - (.12 if x < 0 else -.12) - .0, y, .32), RUBBER(), rt, 20, rot=(0, U, 0))
    sphere('bt_beacon', .08, (0, -.5, 2.08), M_glow('ApBeacon', 0xff9a2a, 6), rt, 10, 8)
    stick('bt_tow', (0, 1.3, .45), (0, 2.1, .45), .05, DARKP(), rt)

def bag_cart(rt, col=0x2a6fb0):
    box('bk_bed', (1.4, 2.4, .08), (0, 0, .5), STEEL(), rt)
    for x in (-.7, .7):
        for y in (-1.15, 1.15): stick(f'bk_post{x}{y}', (x, y, .5), (x, y, 1.8), .03, STEEL(), rt, 8)
    box('bk_roof', (1.5, 2.5, .05), (0, 0, 1.82), mat('ApCartRoof', 0x8a9098, .5, .4), rt)
    for x in (-.5, .5):
        for y in (-.9, .9): cyl(f'bk_wheel{x}{y}', .22, .14, (x, y, .22), RUBBER(), rt, 16, rot=(0, U, 0))
    random.seed(int(col) % 31)
    for k in range(7):
        place(suitcase, rt, f'bk_case{k}', (random.uniform(-.4, .4), -.8 + k * .26, .54), rz=random.uniform(-.2, .2), sc=random.uniform(.7, 1.0),
              col=random.choice([0x2a6fb0, 0xd23a3a, 0xf2c12e, 0x2b2b2f, 0x3a8a5a]))

def baggage_tug_prop(rt):
    baggage_tug(rt)
    for k in range(2): place(bag_cart, rt, f'btp_cart{k}', (0, 3.6 + k * 3.0, 0))

def belt_loader(rt):
    box('bl_chassis', (1.8, 5.0, .6), (0, 0, .6), mat('ApTugYellow', 0xf2c12e, .1, .4, coat=.3), rt, bev=.06)
    bl = box('bl_belt', (1.0, 7.0, .15), (0, .6, 2.0), DARKP(), rt); bl.rotation_euler = (.38, 0, 0)
    for s in (-1, 1):
        r_ = box(f'bl_rail{s}', (.05, 7.0, .3), (s * .55, .6, 2.2), STEEL(), rt); r_.rotation_euler = (.38, 0, 0)
    for x in (-.8, .8):
        for y in (-1.8, 1.8): cyl(f'bl_wheel{x}{y}', .3, .22, (x, y, .3), RUBBER(), rt, 16, rot=(0, U, 0))

def jet_bridge(rt, L=11.2, cab=7.0, Z=3.0, glow=True):
    """from (0,0) along +y for L, then the cab along -x for `cab`; floor at Z; interior 2.4 x 2.6"""
    W, H = 2.6, 2.7
    M = mat('ApBridge', 0xc4c9cf, .5, .35)
    def tunnel(name, cx, cy, lx, ly):
        box(f'{name}_floor', (lx, ly, .2), (cx, cy, Z - .1), M, rt)
        box(f'{name}_carpet', (lx - .2 if lx > ly else lx - .4, ly - .4 if lx > ly else ly - .2, .02), (cx, cy, Z + .01), mat('ApBridgeCarpet', 0x3a4352, 0, .95), rt)
        box(f'{name}_roof', (lx, ly, .2), (cx, cy, Z + H + .1), M, rt)
        if lx < ly:
            for s in (-1, 1):
                box(f'{name}_wall_low{s}', (.1, ly, 1.0), (cx + s * W / 2, cy, Z + .5), M, rt)
                box(f'{name}_glass{s}', (.06, ly, 1.3), (cx + s * W / 2, cy, Z + 1.65), CLEAR(), rt)
                box(f'{name}_wall_top{s}', (.1, ly, .4), (cx + s * W / 2, cy, Z + 2.5), M, rt)
        else:
            for s in (-1, 1):
                box(f'{name}_wall{s}', (lx, .1, H), (cx, cy + s * W / 2, Z + H / 2), M, rt)
    tunnel('jb_a', 0, L / 2, W, L)
    tunnel('jb_b', -cab / 2 + W / 2, L + W / 2, cab, W)
    box('jb_corner_wall', (W, .1, H), (0, L + W, Z + H / 2), M, rt)
    box('jb_corner_wall2', (.1, W, H), (W / 2, L + W / 2, Z + H / 2), M, rt)
    MB_ = mat('ApBellows', 0x26282c, 0, .8); bx = -cab + W / 2 - .25
    for s_ in (-1, 1): box(f'jb_bellows_side{s_}', (.6, .35, H + .3), (bx, L + W / 2 + s_ * (W / 2 - .02), Z + H / 2), MB_, rt)
    box('jb_bellows_top', (.6, W + .3, .35), (bx, L + W / 2, Z + H + .05), MB_, rt)
    box('jb_bellows_bot', (.6, W + .3, .25), (bx, L + W / 2, Z - .15), MB_, rt)
    gl = node('jb_lights', rt)
    for k in range(5): box(f'jb_light{k}', (.6, 1.0, .04), (0, 1.5 + k * 2.2, Z + H - .02), LIGHTP(), gl)
    for k in range(3): box(f'jb_lightb{k}', (1.0, .6, .04), (-1.2 - k * 2.0, L + W / 2, Z + H - .02), LIGHTP(), gl)
    if glow: glow_on(gl, .6)
    # drive leg with wheels under the cab
    stick('jb_leg', (-1.5, L + W / 2, 0.6), (-1.5, L + W / 2, Z - .2), .22, STEEL(), rt, 12)
    box('jb_bogie', (2.4, 1.0, .5), (-1.5, L + W / 2, .55), DARKP(), rt, bev=.05)
    for x in (-.9, .9): cyl(f'jb_wheel{x}', .42, .4, (-1.5 + x - .2, L + W / 2, .42), RUBBER(), rt, 20, rot=(0, U, 0))
    text('jb_gate_no', '7', 1.0, (W / 2 + .06, L - 1, Z + 1.5), WHITEL(), rt, .02, rot=(U, 0, U))

def jet_bridge_prop(rt): jet_bridge(rt); finish(1.0)

# ------------------------------------------------------------------ the set
TX0, TX1, TY0, TY1, ZF = -45.0, 45.0, -15.0, 15.0, 3.0
PLANE_Y = 41.0          # plane origin (faces -y after rz = pi), door at world (R, PLANE_Y - 14)
BRX = 8.0               # jet bridge leg x

def airport(rt):
    random.seed(4)
    # ground: apron, podium, curb road
    box('ap_apron', (180, 110, .02), (0, 60, .01), ASPH(), rt)
    box('ap_land', (180, 40, .02), (0, -40, .01), mat('ApLawn', 0x6b9a4a, 0, .9), rt)
    box('ap_podium', (TX1 - TX0 + 4, 46, ZF), (0, -8, ZF / 2), CONC(), rt)
    box('ap_curb_road', (TX1 - TX0 + 4, 9, .04), (0, -26.5, ZF + .02), ASPH(), rt)
    box('ap_curb_walk', (TX1 - TX0 + 4, 6.0, .06), (0, -18.0, ZF + .03), mat('ApSidewalk', 0xbdb8ae, 0, .75), rt)
    for k in range(18): box(f'ap_lane{k}', (2.5, .15, .006), (-42 + k * 5, -26.5, ZF + .045), WHM(), rt)
    box('ap_canopy', (60, 9, .4), (0, -20.5, ZF + 6.5), ROOFT(), rt, bev=.1)
    for x in (-27, -9, 9, 27): cyl(f'ap_canopy_col{x}', .3, 6.5, (x, -23.5, ZF), STEEL(), rt, 16)
    place(taxi, rt, 'ap_taxi1', (-12, -26.0, ZF + .04), rz=U)
    place(taxi, rt, 'ap_taxi2', (16, -27.2, ZF + .04), rz=U)
    # apron markings
    for k in range(30): box(f'ap_lead{k}', (.25, 1.6, .006), (0, PLANE_Y - 20 + k * 2.0, .025), YELM(), rt)
    box('ap_stop', (6, .4, .006), (0, PLANE_Y - 20.2, .025), YELM(), rt)
    for s in (-1, 1): box(f'ap_wingline{s}', (.2, 60, .006), (s * 22, PLANE_Y + 10, .025), mat('ApRedMark', 0xd23a3a, 0, .6), rt)
    for k in range(8): box(f'ap_taxiway{k}', (4, .3, .006), (-70 + k * 20, 95, .025), YELM(), rt)
    # terminal floor, facades, end walls
    box('ap_hall_floor', (TX1 - TX0, TY1 - TY0, .06), (0, 0, ZF + .03), TERRA(), rt)
    for k in range(-11, 12): box(f'ap_floor_jx{k}', (.03, TY1 - TY0, .006), (k * 4.0, 0, ZF + .063), mat('ApFloorJoint', 0xa8a39a, 0, .6), rt)
    def roof_z(y): return 13.0 + 3.2 * math.cos(math.pi * y / 36.0) - 3.2 * math.cos(math.pi * 17 / 36.0)
    P = [Vector((TX0 - 3 + (TX1 - TX0 + 6) * k / 40, 0, 0)) for k in range(41)]
    prof = [(y, roof_z(y)) for y in [-19 + 38 * j / 24 for j in range(25)]]
    sweep('ap_roof_under', P, prof, ROOFW(), rt)
    sweep('ap_roof_top', P, [(y, z + .6) for (y, z) in prof], ROOFT(), rt)
    sweep('ap_roof_edge_l', P, [(-19, roof_z(-19)), (-19, roof_z(-19) + .6)], ROOFT(), rt)
    sweep('ap_roof_edge_r', P, [(19, roof_z(19) + .6), (19, roof_z(19))], ROOFT(), rt)
    for k in range(12): box(f'ap_roof_slat{k}', (TX1 - TX0 + 6, .25, .25), (0, -16 + k * 2.9, roof_z(-16 + k * 2.9) - .2), WOODP(), rt)
    DOORS = []
    for face, y in ((-1, TY0), (1, TY1)):
        zt = roof_z(y)
        gap = (-3.0, 3.0) if face < 0 else (BRX - 1.4, BRX + 1.4)
        segs = [(TX0, gap[0]), (gap[1], TX1)]
        for a, b in segs:
            box(f'ap_facade{face}{a}', (b - a, .1, zt - ZF), ((a + b) / 2, y, ZF + (zt - ZF) / 2), CLEAR(), rt)
        box(f'ap_facade_top{face}', (gap[1] - gap[0], .1, zt - ZF - 3.0), ((gap[0] + gap[1]) / 2, y, ZF + 3.0 + (zt - ZF - 3.0) / 2), CLEAR(), rt)
        for k in range(31):
            x = TX0 + k * 3.0
            box(f'ap_mull{face}{k}', (.14, .25, zt - ZF), (x, y, ZF + (zt - ZF) / 2), STEEL(), rt)
        for z in (ZF + 3.0, ZF + 6.5): box(f'ap_transom{face}{z}', (TX1 - TX0, .2, .12), (0, y, z), STEEL(), rt)
    for s in (-1, 1):
        d = node(f'ap_door{s}', rt, (s * 1.5, TY0, ZF))
        box(f'ap_door_glass{s}', (2.9, .06, 2.95), (0, 0, 1.5), CLEAR(), d)
        box(f'ap_door_frame{s}', (3.0, .08, .08), (0, 0, 2.96), STEEL(), d)
        closed, opened = (s * 1.5, TY0, ZF), (s * 4.4, TY0, ZF)
        clip(d, 'open', 'location', [(0, closed), (1.2, opened)]); DOORS.append((d, 'location', closed, opened))
    for x in (TX0, TX1): box(f'ap_endwall{x}', (.4, TY1 - TY0, 11), (x, 0, ZF + 5.5), CONC(), rt)
    sg = node('ap_signs', rt)
    text('ap_title', 'KURO AIR  INTERNATIONAL', 1.2, (0, TY0 - .25, 11.2), mat('ApTitle', 0x1f4f9e, .2, .4), rt, .1)
    text('ap_dep', 'DEPARTURES', .6, (0, TY0 - .1, ZF + 3.4), WHITEL(), sg, .03)
    # tree columns
    for x in (-30, -10, 10, 30):
        cyl(f'ap_trunk{x}', .45, 6.0, (x, 0, ZF), WHITEM := mat('ApWhiteSteel', 0xf2f2ef, .3, .35), rt, 20)
        for k in range(4):
            a = math.pi / 4 + k * U
            stick(f'ap_branch{x}{k}', (x, 0, ZF + 6.0), (x + 5 * math.cos(a), 5 * math.sin(a), roof_z(5 * math.sin(a)) - .3), .22, WHITEM, rt, 12)
    # lights in the roof
    lg = node('ap_lights', rt)
    for i in range(10):
        for j in range(3):
            y = -9 + j * 9
            box(f'ap_roof_light{i}{j}', (2.4, .5, .05), (-40 + i * 8.9, y, roof_z(y) - .35), LIGHTP(), lg)
    glow_on(lg, .2)
    # check-in islands, board, cafe, seating, podium
    for s in (-1, 1): place(checkin_counter, rt, f'ap_checkin{s}', (s * 22, -8.5, ZF + .06), n=6)
    db = node('ap_board', rt, (0, -6.0, ZF + 7.0)); departure_board(db, 10.0, 4.2)
    for x in (-4, 4): stick(f'ap_board_cable{x}', (x, -6.0, ZF + 9.1), (x, -6.0, roof_z(-6) - .3), .02, STEEL(), rt, 6)
    cf = node('ap_cafe', rt, (-34, 6.0, ZF + .06))
    box('apc_counter', (6, 1.2, 1.1), (0, 0, .55), WOODP(), cf, bev=.05)
    box('apc_top', (6.2, 1.4, .06), (0, 0, 1.13), mat('ApStone', 0x3a3a3c, .1, .25, coat=.5), cf)
    box('apc_back', (6.4, .3, 3.2), (0, 2.0, 1.6), mat('ApCafeGreen', 0x2f5d4a, 0, .6), cf)
    text('apc_sign', 'KURO CAFE', .55, (0, 1.84, 2.6), M_glow('ApCafeSign', 0xffe2a8, 5), cf, .03)
    box('apc_machine', (.9, .6, .7), (-1.6, .2, 1.51), CHROME(), cf, bev=.05)
    for k in range(6): cyl(f'apc_cup{k}', .05, .12, (1.0 + k * .16, .2, 1.16), mat('ApCup', 0xf6f2ea, 0, .4), cf, 12, r2=.06)
    for k in range(4):
        t = node(f'apc_table{k}', cf, (-4 + k * 2.7, -4.0, 0))
        cyl('apc_tbase', .3, .05, (0, 0, 0), DARKP(), t, 16); cyl('apc_tpole', .04, .7, (0, 0, 0), DARKP(), t, 8); cyl('apc_ttop', .45, .04, (0, 0, .72), WOODP(), t, 24)
        for s in (-1, 1): box(f'apc_chair{s}', (.45, .45, .45), (s * .75, 0, .23), mat('ApCafeChair', 0x2f5d4a, 0, .6), t, bev=.05)
    for k in range(4):
        for g in (-1, 1):
            place(gate_seats, rt, f'ap_gs{g}{k}', (g * 12, 2.0 + k * 2.2, ZF + .06), n=8)
    pd = node('ap_podium_desk', rt, (BRX + 3.4, 12.6, ZF + .06))
    box('app_desk', (2.2, .8, 1.1), (0, 0, .55), mat('ApDesk', 0xf3f1ec, .1, .35, coat=.4), pd, bev=.05)
    box('app_screen', (2.4, .12, 1.0), (0, .3, 2.6), BOARD(), pd)
    text('app_gate', 'GATE 7', .34, (0, .23, 2.85), AMBER(), sg, .01).location = (BRX + 3.4, 12.83, ZF + 2.91)
    text('app_flight', 'KR 707  PARIS  BOARDING', .17, (0, .23, 2.45), GREENL(), sg, .005).location = (BRX + 3.4, 12.83, ZF + 2.51)
    for k, (x, y) in enumerate([(-40, -12), (-40, 12), (40, -12), (40, 12), (-14, -12), (14, -12), (-26, 12), (26, 12)]):
        place(monstera, rt, f'ap_plant{k}', (x, y, ZF + .06), sc=1.6)
    for k in range(5):
        place(luggage_trolley, rt, f'ap_trolley{k}', (-18 + k * 8.5 + random.uniform(-1, 1), -12.0 + random.uniform(-1, 1), ZF + .06), rz=random.uniform(-.6, .6))
    for k in range(6):
        place(suitcase_set if k % 3 == 0 else suitcase, rt, f'ap_bags{k}', (-7 + k * 4, -2.5 + random.uniform(0, 1.5), ZF + .06), rz=random.uniform(0, 6))
    glow_on(sg, .3)
    # jet bridge + plane + ground equipment
    jb = node('ap_bridge', rt, (BRX, TY1, 0))
    jet_bridge(jb, L=PLANE_Y - 13.5 - 1.3 - TY1, cab=BRX - R - .05 + 1.3, Z=ZF)
    pl = node('ap_plane', rt, (0, PLANE_Y, 0), (0, 0, math.pi))
    door = airliner(pl)
    tug = node('ap_pushtug', pl, (0, 18.0, 0), (0, 0, math.pi)); baggage_tug(tug)
    for k in range(3): place(bag_cart, rt, f'ap_cart{k}', (9.0, PLANE_Y + 2 + k * 3.0, .02), col=0x2a6fb0 + k)
    bt = node('ap_bagtug', rt, (9.0, PLANE_Y - 1.5, .02)); baggage_tug(bt)
    place(belt_loader, rt, 'ap_loader', (4.6, PLANE_Y + 9.0, .02), rz=-.25)
    for k in range(6): cyl(f'ap_cone{k}', .2, .7, ((-6.5, 6.5, -17, 17, -3, 3)[k], PLANE_Y + (2, 2, -5, -5, -19, -19)[k], .02), mat('ApCone', 0xff6a1a, 0, .6), rt, 12, r2=.03)
    # pushback: bridge cab swings away, tug pushes the plane back 25 m and turns it 90 deg
    clip(jb, 'pushback', 'location', [(0, (BRX, TY1, 0)), (2.5, (BRX + 2.2, TY1, 0)), (20, (BRX + 2.2, TY1, 0))])
    PK, RK = [], []
    for k in range(41):
        t = k * .5
        if t < 3: x, y, a = 0, PLANE_Y, math.pi
        elif t < 13: f = (t - 3) / 10; f = f * f * (3 - 2 * f); x, y, a = 0, PLANE_Y + 16 * f, math.pi
        else: f = (t - 13) / 7; f = f * f * (3 - 2 * f); x, y, a = -6 * f, PLANE_Y + 16 + 9 * f, math.pi + U * f
        PK.append((t, (x, y, 0))); RK.append((t, (0, 0, a)))
    clip(pl, 'pushback', 'location', PK); clip(pl, 'pushback', 'rotation_euler', RK)
    # fly-through (34 s): world door position
    DX, DY = R, PLANE_Y - 13.5
    E = ZF + 1.65
    flycam(rt, [(0, (0, -45, ZF + 5), (U - .05, 0, 0)), (5.0, (0, -24, E + .3), (U + .02, 0, 0)), (7.5, (0, TY0 - 1.5, E), (U + .12, 0, 0)),
                (11.0, (0, -13.0, E), (U + .55, 0, 0)), (14.0, (-12, -2.0, E + .6), (U + .02, 0, -.6)), (17.0, (0, 3.0, E + .4), (U + .02, 0, -.15)),
                (20.0, (BRX, 10.0, E), (U + .03, 0, 0)), (22.0, (BRX, TY1 + 1.0, E), (U, 0, 0)), (25.0, (BRX, DY - 1.0, E), (U, 0, 0)),
                (26.5, (BRX - .3, DY, E), (U, 0, U)), (28.5, (DX + 1.0, DY, E), (U, 0, U)), (30.0, (.2, DY + .3, E), (U, 0, .35)),
                (34.0, (0, DY + 12.0, E - .05), (U - .02, 0, 0))], DOORS + [(door, 'rotation_euler', (0, 0, 0), (0, 0, 1.9))], (6.2, 7.4))
    finish(3.0)
airport.keep_origin = True

ASSETS = {'ka_set_airport': airport, 'ka_airliner': airliner_prop, 'ka_jet_bridge': jet_bridge_prop, 'ka_departure_board': departure_board_prop,
          'ka_checkin_counter': checkin_prop, 'ka_gate_seats': gate_seats_prop, 'ka_baggage_tug': baggage_tug_prop,
          'ka_luggage_trolley': luggage_trolley, 'ka_suitcase_set': suitcase_set, 'ka_airline_seat_row': seat_row_prop}
if __name__ == '__main__': run(ASSETS)
