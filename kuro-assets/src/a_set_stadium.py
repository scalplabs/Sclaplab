"""Set A4: football stadium 'KURO ARENA' (original design), walk-in: a 216 x 180 m bowl around a full-size striped pitch
with all markings, goals with nets, dugouts, corner flags, LED advertising ring, a lower tier (22 rows) and an upper tier
(24 rows) packed with a seated crowd (texture), concourse, a cantilevered roof ring with floodlight strips along its inner
edge and trusses above, a glass-and-fin facade, two hanging video screens and the players' tunnel from outside to the pitch.
Clips: 'illuminate' (floodlights, LED ring, screens), 'goal' (ball shot into the east net, net bulges, screens flash
GOAL!, fireworks over the roof; 9 s, the kick at 3.4 s), 'sway' (corner flags), 'flythrough' (36 s: plaza -> tunnel -> out onto the pitch
-> rising over the centre circle -> high view of the bowl).
Props also exported alone: ka_stadium_goal ('goal'), ka_stadium_screen ('goal'), ka_dugout, ka_corner_flag ('sway'),
ka_floodlight_mast ('illuminate'), ka_firework_burst ('goal'), ka_stand_block (8-row slice of seats with crowd).
run: python3 textures7.py; python3 a_set_stadium.py [name ...]"""
from lm_common import *
from a_sports import net_grid, soccer_ball

U = math.pi / 2
GRASS1 = lambda: mat('StGrass1', 0x3f8f3a, 0, .85)
GRASS2 = lambda: mat('StGrass2', 0x4fa346, 0, .85)
LINE = lambda: mat('StLine', 0xf6f6f2, 0, .6)
CROWD = lambda: mat('StCrowd', 0xffffff, 0, .8, tex='crowd_col.jpg')
EMPTY = lambda: mat('StSeatsEmpty', 0xffffff, 0, .7, tex='crowd_empty_col.jpg')
CONC = lambda: mat('StConcrete', 0xc9c5bd, 0, .75, double=True)
ROOFM = lambda: mat('StRoof', 0xeceff2, .3, .4, double=True)
STEEL = lambda: mat('StSteel', 0xd8dce1, .9, .3)
GLASSF = lambda: mat('StFacadeGlass', 0x6f8fa8, .2, .08, coat=1, double=True)
FIN = lambda: mat('StFin', 0xf0f1f2, .2, .35)
FLOOD = lambda: M_glow('StFlood', 0xf4f8ff, 90)
LED = lambda: M_glow('StLED', 0x1b3fa6, 3)
LEDT = lambda: M_glow('StLEDText', 0xffffff, 6)
SCREEN = lambda: M_glow('StScreen', 0x0d1c3a, 1.5)
POST = lambda: mat('StPost', 0xf8f8f8, .1, .3, coat=.5)
GO = 3.0      # the 'goal' clip starts after the lights are up, so the rest pose is before the goal
GT = GO + 6.0

# ------------------------------------------------------------------ bowl geometry: rounded rectangle offset outward
A_, B_, RC = 40.0, 22.0, 18.0          # straight half-lengths of the inner rectangle; D = RC + d is the radius at the corners
def path_points():
    """(corner centre C, outward normal N) around the bowl, counter-clockwise from the south centre; south side
    has vertices at x = +-3.6 for the players' tunnel"""
    P = []
    xs = sorted(set([round(-A_ + 2 * A_ * k / 20, 3) for k in range(21)] + [-3.6, 3.6]))
    south = [x for x in xs if x >= 0] + []
    def straight(c0, c1, nrm, n):
        for k in range(n): f = k / n; P.append((Vector(c0).lerp(Vector(c1), f), Vector(nrm)))
    def corner(c, a0, a1, n):
        for k in range(n): a = a0 + (a1 - a0) * k / n; P.append((Vector(c), Vector((math.cos(a), math.sin(a), 0))))
    # south side from x = 0 to A_ (with the tunnel vertex), corner SE, east, NE, north, NW, west, SW, south back to 0
    for x in [x for x in xs if 0 <= x < A_]: P.append((Vector((x, -B_, 0)), Vector((0, -1, 0))))
    corner((A_, -B_, 0), -U, 0, 14)
    straight((A_, -B_, 0), (A_, B_, 0), (1, 0, 0), 12)
    corner((A_, B_, 0), 0, U, 14)
    straight((A_, B_, 0), (-A_, B_, 0), (0, 1, 0), 20)
    corner((-A_, B_, 0), U, math.pi, 14)
    straight((-A_, B_, 0), (-A_, -B_, 0), (-1, 0, 0), 12)
    corner((-A_, -B_, 0), math.pi, 1.5 * math.pi, 14)
    for x in [x for x in xs if -A_ <= x < 0]: P.append((Vector((x, -B_, 0)), Vector((0, -1, 0))))
    return P
PATH = path_points()
def at(i, D, z=0.0):
    C, N = PATH[i % len(PATH)]; return C + N * D + Vector((0, 0, z))

def ring_sweep(name, prof, m, parent, uv_rows=None, skip=None, closed_prof=False):
    """sweep the (D, z) profile around the closed bowl path; uv_rows: list giving, per profile point, (v) for the
    crowd texture; u follows the arc length / 6 m (12 seats)"""
    N, M = len(PATH), len(prof)
    verts, faces, uvs = [], [], []
    for i in range(N):
        for (D, z) in prof: verts.append(tuple(at(i, D, z)))
    for i in range(N):
        for j in range(M - (0 if closed_prof else 1)):
            j2 = (j + 1) % M
            if skip and skip(i, j): continue
            faces.append((i * M + j, ((i + 1) % N) * M + j, ((i + 1) % N) * M + j2, i * M + j2))
    o = mesh_obj(name, verts, faces, m, parent)
    if uv_rows:
        me = o.data; uvl = me.uv_layers.new(name='UVMap')
        # arc length along each profile line
        L = [[0.0] * (N + 1) for _ in range(M)]
        for j in range(M):
            for i in range(N):
                L[j][i + 1] = L[j][i] + (Vector(verts[((i + 1) % N) * M + j]) - Vector(verts[i * M + j])).length
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index; i, j = divmod(vi, M)
                # wrap-around face: use N instead of 0 for the closing column
                ii = i
                if i == 0 and any(me.loops[l2].vertex_index // M == N - 1 for l2 in poly.loop_indices): ii = N
                uvl.data[li].uv = (L[j][ii] / 6.0, uv_rows[j])
    return o

def row_profile(D0, z0, rows, tread, rise, curve):
    """front wall, then per row: tread (texture v 0..0.45, laps) and the riser behind it (v 0.45..1, torsos and heads);
    each row starts on a duplicated point so the texture restarts"""
    prof, v = [(D0, 0.0), (D0, z0)], [0.0, 0.0]
    D, z = D0, z0
    for i in range(rows):
        z2 = z + rise + curve * i
        prof += [(D, z), (D + tread, z), (D + tread, z2)]; v += [0.0, .45, 1.0]
        D, z = D + tread, z2
    return prof, v, D, z

# ------------------------------------------------------------------ small parts
def flat_ring(name, r, w, a0, a1, loc, m, parent, n=64):
    verts, faces = [], []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        for rr in (r - w / 2, r + w / 2): verts.append((loc[0] + rr * math.cos(a), loc[1] + rr * math.sin(a), loc[2]))
    for k in range(n): faces.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    return mesh_obj(name, verts, faces, m, parent)

def pitch(rt, L=105.0, W=68.0):
    z = .02
    for k in range(14):
        box(f'pt_stripe{k}', (L / 14 + .001, W + 8, .02), (-L / 2 + (k + .5) * L / 14, 0, .01), GRASS1() if k % 2 else GRASS2(), rt)
    box('pt_runoff', (L + 26, W + 30, .02), (0, 0, -.005), GRASS1(), rt)
    lw = .12; LM = LINE(); zl = z + .003
    for s in (-1, 1):
        box(f'pt_touch{s}', (L, lw, .004), (0, s * W / 2, zl), LM, rt)
        box(f'pt_goalline{s}', (lw, W, .004), (s * L / 2, 0, zl), LM, rt)
        # penalty area 16.5 x 40.3, goal area 5.5 x 18.3
        for (dx, wy, nm) in ((16.5, 40.3, 'pa'), (5.5, 18.3, 'ga')):
            box(f'pt_{nm}_front{s}', (lw, wy, .004), (s * (L / 2 - dx), 0, zl), LM, rt)
            for t in (-1, 1): box(f'pt_{nm}_side{s}{t}', (dx, lw, .004), (s * (L / 2 - dx / 2), t * wy / 2, zl), LM, rt)
        cyl(f'pt_pspot{s}', .12, .004, (s * (L / 2 - 11), 0, zl - .002), LM, rt, 16)
        a = math.acos(5.5 / 9.15)
        flat_ring(f'pt_arc{s}', 9.15, lw, (math.pi if s > 0 else 0) - a, (math.pi if s > 0 else 0) + a, (s * (L / 2 - 11), 0, zl), LM, rt, 24)
        for t in (-1, 1):
            a0 = math.atan2(-t, -s) if False else 0
            cx, cy = s * L / 2, t * W / 2
            st = math.atan2(-cy, -cx); flat_ring(f'pt_corner{s}{t}', 1.0, lw, st - U / 2 - .0, st + U / 2, (cx, cy, zl), LM, rt, 12)
    box('pt_half', (lw, W, .004), (0, 0, zl), LM, rt)
    flat_ring('pt_circle', 9.15, lw, 0, 2 * math.pi, (0, 0, zl), LM, rt, 96)
    cyl('pt_cspot', .15, .004, (0, 0, zl - .002), LM, rt, 16)

def stadium_goal(rt, shot=True):
    P = POST()
    for s in (-1, 1):
        cyl(f'sg_post{s}', .06, 2.44, (0, s * 3.66, 0), P, rt, 16)
        stick(f'sg_stay{s}', (0, s * 3.66, 2.44), (2.0, s * 3.66, 0), .03, P, rt, 8)
        stick(f'sg_base{s}', (0, s * 3.66, .02), (2.0, s * 3.66, .02), .03, P, rt, 8)
    stick('sg_bar', (0, -3.66, 2.44), (0, 3.66, 2.44), .06, P, rt, 16)
    stick('sg_back', (2.0, -3.66, .02), (2.0, 3.66, .02), .03, P, rt, 8)
    nb = node('sg_net_back', rt, (2.0, 0, 0))
    tilt = node('sg_net_tilt', nb, (0, 0, 0), (0, -.686, 0))
    net_grid('sg_back_net', 7.3, 3.15, 32, 13, (0, 0, 0), tilt, (0, 0, U))
    for s in (-1, 1): net_grid(f'sg_side_net{s}', 2.0, 2.44, 9, 11, (1.0, s * 3.66, 0), rt, (0, 0, 0))
    if shot:
        clip(nb, 'goal', 'location', [(0, (2.0, 0, 0)), (GO + 1.0, (2.0, 0, 0)), (GO + 1.15, (2.5, 0, 0)), (GO + 1.5, (1.95, 0, 0)), (GO + 1.8, (2.05, 0, 0)), (GT, (2.0, 0, 0))])
        b = soccer_ball('sg_ball', .11, rt, (-11, 2.0, .11))
        clip(b, 'goal', 'location', [(0, (-11, 2.0, .11)), (GO + .4, (-11, 2.0, .11)), (GO + 1.0, (1.4, -2.4, 1.9)), (GO + 1.3, (1.6, -2.2, .5)), (GO + 1.7, (1.3, -2.0, .11)), (GT, (1.3, -2.0, .11))])
        clip(b, 'goal', 'rotation_euler', [(0, (0, 0, 0)), (GO + .4, (0, 0, 0)), (GO + 1.7, (3, 12, 0)), (GT, (3, 13, 0))])

def goal_prop(rt): stadium_goal(rt); rest(0)

def corner_flag(rt):
    cyl('cf_pole', .025, 1.5, (0, 0, 0), mat('StFlagPole', 0xf2c12e, 0, .4), rt, 10)
    f = node('cf_flag', rt, (0, 0, 1.5))
    verts = [(0, 0, 0), (.45, 0, -.04), (.45, 0, -.34), (0, 0, -.3)]
    mesh_obj('cf_cloth', verts, [(0, 1, 2, 3)], mat('StFlagRed', 0xd23a3a, 0, .7, double=True), f)
    clip(f, 'sway', 'rotation_euler', cyck(2.4, [(0, 0, 0), (0, 0, .35), (0, 0, -.1), (0, 0, .25)]))

def dugout(rt, n=10):
    W = n * .6 + .8
    box('dg_floor', (W, 2.2, .15), (0, 0, .075), CONC(), rt)
    box('dg_back', (W, .15, 2.1), (0, -1.05, 1.05), mat('StDugoutBack', 0x1f2c4c, .2, .5), rt)
    for s in (-1, 1): box(f'dg_side{s}', (.08, 2.2, 2.1), (s * W / 2, 0, 1.05), mat('StDugoutGlass', 0xdcecf4, 0, .05, transm=1.0, ior=1.45), rt)
    r_ = box('dg_roof', (W + .2, 2.6, .06), (0, .1, 2.15), mat('StDugoutGlass', 0xdcecf4, 0, .05, transm=1.0, ior=1.45), rt); r_.rotation_euler = (-.12, 0, 0)
    for s in (-1, 1): stick(f'dg_beam{s}', (s * W / 2, -1.1, 2.1), (s * W / 2, 1.4, 2.25), .04, STEEL(), rt, 8)
    for k in range(n):
        x = (k - (n - 1) / 2) * .6
        box(f'dg_seat{k}', (.5, .5, .1), (x, -.6, .55), mat('StBucket', 0xd23a3a, 0, .5, coat=.4), rt, bev=.04)
        box(f'dg_seatback{k}', (.5, .1, .8), (x, -.85, .95), mat('StBucket', 0xd23a3a, 0, .5, coat=.4), rt, bev=.04)
        cyl(f'dg_leg{k}', .04, .45, (x, -.6, .15), STEEL(), rt, 8)

def screen(rt, W=24.0, H=13.5, goal=True):
    box('sc_frame', (W + .8, 1.2, H + .8), (0, 0, 0), mat('StScreenFrame', 0x1a1c20, .5, .4), rt, bev=.1)
    gl = node('sc_glow', rt)
    box('sc_panel', (W, .05, H), (0, -.61, 0), SCREEN(), gl)
    text('sc_title', 'KURO  ARENA', H * .1, (0, -.66, H * .36), LEDT(), gl, .02)
    text('sc_home', 'KURO', H * .1, (-W * .27, -.66, H * .08), LEDT(), gl, .02)
    text('sc_away', 'STARS', H * .1, (W * .27, -.66, H * .08), LEDT(), gl, .02)
    sc = node('sc_score', gl, (0, -.66, -H * .22))
    t1 = node('sc_score_a', sc); text('sc_score_a_t', '1 : 1', H * .2, (0, 0, 0), M_glow('StScoreAmber', 0xffb020, 8), t1, .02)
    t2 = node('sc_score_b', sc); text('sc_score_b_t', '2 : 1', H * .2, (0, 0, 0), M_glow('StScoreAmber', 0xffb020, 8), t2, .02)
    t2.scale = OFF
    fl = node('sc_flash', gl, (0, -.7, 0)); fl.scale = OFF
    box('sc_flash_bg', (W, .02, H), (0, 0, 0), M_glow('StFlashRed', 0xd21e3c, 6), fl)
    text('sc_flash_t', 'GOAL!', H * .38, (0, -.05, -H * .15), M_glow('StFlashText', 0xffffff, 10), fl, .03)
    if goal:
        clip(t1, 'goal', 'scale', [(0, (1, 1, 1)), (GO + 1.2, (1, 1, 1)), (GO + 1.21, OFF), (GT, OFF)])
        clip(t2, 'goal', 'scale', [(0, OFF), (GO + 4.2, OFF), (GO + 4.21, (1, 1, 1)), (GT, (1, 1, 1))])
        k_ = [(0, OFF), (GO + 1.2, OFF), (GO + 1.3, (1, 1, 1))]
        for q in range(5): k_ += [(GO + 1.5 + q * .5, (1, 1, 1)), (GO + 1.75 + q * .5, (1.06, 1, 1.06))]
        k_ += [(GO + 4.1, (1, 1, 1)), (GO + 4.2, OFF), (GT, OFF)]
        clip(fl, 'goal', 'scale', k_)
    glow_on(gl, .9)

def screen_prop(rt):
    n = node('scp', rt, (0, 0, 8)); screen(n)
    for x in (-8, 8): stick(f'scp_cable{x}', (x, 0, 8 + 7.15), (x, 0, 24), .05, STEEL(), rt, 6)
    finish(1.5)

def firework(rt, col=0xffc24a, t0=1.6, n=28, R=9.0, seed=1):
    random.seed(seed)
    b = node('fw_burst', rt); b.scale = OFF
    m = M_glow(f'StFirework{col:06x}', col, 12)
    for k in range(n):
        u, v = random.uniform(-1, 1), random.uniform(0, 2 * math.pi)
        d = Vector((math.sqrt(1 - u * u) * math.cos(v), math.sqrt(1 - u * u) * math.sin(v), u))
        stick(f'fw_streak{k}', tuple(d * R * .55), tuple(d * R), .07, m, b, 4)
        sphere(f'fw_spark{k}', .25, tuple(d * R), m, b, 6, 4)
    clip(b, 'goal', 'scale', [(0, OFF), (GO + t0, OFF), (GO + t0 + .5, (1, 1, 1)), (GO + t0 + 1.5, (1.15, 1.15, 1.15)), (GO + t0 + 1.9, OFF), (GT, OFF)])

def firework_prop(rt):
    n = node('fwp', rt, (0, 0, 20)); firework(n)
    for k, col in enumerate((0x6ad8ff, 0xff5a8a)):
        q = node(f'fwp{k}', rt, (12 * (k * 2 - 1), 4, 16)); firework(q, col, 2.2 + k * .5, seed=k + 3)
    rest(0)

def floodlight_mast(rt):
    stick('fm_pole', (0, 0, 0), (0, 0, 30), .45, STEEL(), rt, 16)
    for k in range(6): stick(f'fm_rung{k}', (.45, 0, k * 5 + 1), (.45, 0, k * 5 + 4), .03, STEEL(), rt, 6)
    hd = node('fm_head', rt, (0, -.6, 31), (.35, 0, 0))
    box('fm_frame', (6.4, .5, 4.2), (0, 0, 0), STEEL(), hd)
    gl = node('fm_glow', hd)
    for r in range(4):
        for c in range(6):
            x, z = -2.6 + c * 1.04, -1.55 + r * 1.03
            cyl(f'fm_lamp{r}{c}', .42, .3, (x, -.25, z), mat('StLampHousing', 0x2a2d33, .6, .4), hd, 16, rot=(U, 0, 0))
            cyl(f'fm_lens{r}{c}', .36, .02, (x, -.56, z), FLOOD(), gl, 16, rot=(U, 0, 0))
    glow_on(gl, .3)
    finish(1.5)

def stand_block(rt):
    prof, v, D, z = row_profile(0, .6, 8, .85, .42, 0)
    verts, faces, uvs = [], [], []
    W = 18.0
    for x in (-W / 2, W / 2):
        for (d, zz) in prof: verts.append((x, -d, zz))
    M = len(prof)
    for j in range(M - 1): faces.append((j, j + 1, M + j + 1, M + j))
    o = mesh_obj('sb_rows', verts, faces, CROWD(), rt)
    me = o.data; uvl = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index; side, j = divmod(vi, M)
            uvl.data[li].uv = (side * W / 6.0, v[j])
    for s in (-1, 1): box(f'sb_end{s}', (.3, D, z + .2), (s * (W / 2 + .15), -D / 2, (z + .2) / 2), CONC(), rt)
    box('sb_rail', (W, .05, .05), (0, .1, 1.6), STEEL(), rt)
    for k in range(7): cyl(f'sb_rail_post{k}', .025, 1.0, (-W / 2 + k * 3, .1, .6), STEEL(), rt, 8)

# ------------------------------------------------------------------ the set
L1 = dict(D0=21.5, z0=1.2, rows=22, tread=.85, rise=.40, curve=.006)
TUN = 3.6
def stadium(rt):
    random.seed(7)
    box('st_ground', (320, 300, .02), (0, 0, -.02), mat('StPlaza', 0xbab5ab, 0, .8), rt)
    for k in range(-12, 13): box(f'st_plaza_line{k}', (.15, 300, .006), (k * 12, 0, -.008), mat('StPlazaLine', 0x9a958c, 0, .8), rt)
    pitch(rt)
    # ---- lower tier with the tunnel notch
    prof, v, D1, z1 = row_profile(L1['D0'], L1['z0'], L1['rows'], L1['tread'], L1['rise'], L1['curve'])
    south_tunnel = [i for i, (C, N) in enumerate(PATH) if N.y < -.99 and -TUN - .01 <= C.x < TUN - .01]
    def skip_lower(i, j):
        return i in south_tunnel and max(prof[j][1], prof[j + 1][1]) <= 4.3 + 1e-6 and prof[j][0] < 30
    ring_sweep('st_lower_tier', prof, CROWD(), rt, v, skip_lower)
    # ---- concourse ring + upper tier
    CON0, CON1, ZC_ = D1, D1 + 3.0, z1
    ring_sweep('st_concourse', [(CON0, ZC_), (CON1, ZC_), (CON1, ZC_ + 2.6)], CONC(), rt)
    prof2, v2, D2, z2 = row_profile(CON1, ZC_ + 2.6, 24, .85, .55, .008)
    ring_sweep('st_upper_tier', prof2[1:], CROWD(), rt, v2[1:])
    ring_sweep('st_upper_back', [(D2, z2), (D2, z2 + 2.4), (D2 + .4, z2 + 2.4), (D2 + .4, 0)], CONC(), rt)
    ring_sweep('st_lower_under', [(L1['D0'], 0), (D1, 0)], CONC(), rt, skip=lambda i, j: i in south_tunnel)
    # railings at the tier fronts
    ring_sweep('st_rail_lower', [(L1['D0'] - .05, L1['z0']), (L1['D0'] - .05, L1['z0'] + 1.0)], mat('StRailGlass', 0xdcecf4, 0, .05, transm=1.0, ior=1.45, double=True), rt,
               skip=lambda i, j: i in south_tunnel)
    ring_sweep('st_rail_upper', [(CON1 - .05, ZC_ + 2.6), (CON1 - .05, ZC_ + 3.7)], mat('StRailGlass', 0xdcecf4, 0, .05, transm=1.0, ior=1.45, double=True), rt)
    # ---- LED ad ring in front of the lower tier
    led = node('st_led', rt)
    ring_sweep('st_led_band', [(20.3, .05), (20.3, .95)], LED(), led, skip=lambda i, j: i in south_tunnel)
    ring_sweep('st_led_back', [(20.45, .95), (20.45, .05)], mat('StLEDBack', 0x15171c, .4, .5), rt, skip=lambda i, j: i in south_tunnel)
    ads = ['KURO', 'KURO AIR', 'KURO LAND', 'KURO AQUA', 'KURO CAFE']
    for k in range(13):
        x = -38 + k * 76 / 12
        if abs(x) < TUN + 3: continue
        for s in (-1, 1):
            y = s * (B_ + 20.25)
            text(f'st_ad{s}_{k}', ads[k % len(ads)], .5, (x, y, .3), LEDT(), led, .01, rot=(U, 0, 0 if s > 0 else math.pi))
    for k in range(6):
        y = -15 + k * 6
        for s in (-1, 1):
            text(f'st_ad_end{s}_{k}', ads[(k + 2) % len(ads)], .5, (s * (A_ + 20.25), y, .3), LEDT(), led, .01, rot=(U, 0, s * U + math.pi))
    glow_on(led, .5)
    # ---- roof ring, floodlight strip, trusses, facade
    R0, R1, ZR0, ZR1 = 42.0, 70.0, 40.0, 43.0
    ring_sweep('st_roof', [(R0, ZR0), (R1, ZR1), (R1, ZR1 + .9), (R0, ZR0 + .7)], ROOFM(), rt, closed_prof=True)
    fl = node('st_flood', rt)
    ring_sweep('st_flood_strip', [(R0 + .3, ZR0 - .25), (R0 + 2.2, ZR0 - .05)], FLOOD(), fl)
    ring_sweep('st_catwalk', [(R0 + 3, ZR0 - .6), (R0 + 4, ZR0 - .55)], STEEL(), rt)
    glow_on(fl, .1)
    tr = []
    for i in range(0, len(PATH), 4):
        a, b, c = at(i, R1, ZR1 + .9), at(i, R0 + 1, ZR0 + .7), at(i, R1 - 4, ZR1 + 9)
        tr += [stick(f'st_truss_a{i}', tuple(c), tuple(b), .25, STEEL(), rt, 8), stick(f'st_truss_b{i}', tuple(a), tuple(c), .3, STEEL(), rt, 8)]
        tr.append(stick(f'st_truss_c{i}', tuple(at(i, R1 - 14, ZR1 - .1 + .4)), tuple(at(i, R1 - 9, ZR1 + 6.5)), .15, STEEL(), rt, 6))
    bpy.context.view_layer.update(); join('st_trusses', tr, rt)
    ring_sweep('st_tension_ring', [(R1 - 4, ZR1 + 8.7), (R1 - 4, ZR1 + 9.3)], STEEL(), rt)
    FD = R1 + .3
    fac_skip = lambda i, j: i in south_tunnel and j == 0
    ring_sweep('st_facade_glass', [(FD, 0), (FD, 5.0), (FD, ZR1)], GLASSF(), rt, skip=fac_skip)
    ring_sweep('st_facade_band', [(FD + .1, ZR1 - 1.2), (FD + .1, ZR1 + .9)], FIN(), rt)
    fins = []
    for i in range(len(PATH)):
        if i in south_tunnel: continue
        C, N = PATH[i]; p = at(i, FD + .8, 0)
        f = box(f'st_fin{i}', (1.6, .35, ZR1), (p.x, p.y, ZR1 / 2), FIN(), rt)
        f.rotation_euler = (0, 0, math.atan2(N.y, N.x))
        fins.append(f)
    bpy.context.view_layer.update(); join('st_fins', fins, rt)
    sg = node('st_signs', rt)
    text('st_name', 'KURO  ARENA', 4.0, (0, -(B_ + FD + 2.1), 30), LEDT(), sg, .3)
    glow_on(sg, .6)
    # ---- players' tunnel (south, from the facade to the pitch)
    ty0, ty1 = -(B_ + FD + 6), -(B_ + L1['D0'] - .2)
    TL = ty1 - ty0; tc = (ty0 + ty1) / 2
    box('st_tunnel_floor', (2 * TUN, TL, .1), (0, tc, .05), mat('StTunnelFloor', 0x3a4352, 0, .9), rt)
    box('st_tunnel_roof', (2 * TUN + .6, TL, .4), (0, tc, 4.5), CONC(), rt)
    for s in (-1, 1): box(f'st_tunnel_wall{s}', (.3, TL, 4.3), (s * (TUN + .15), tc, 2.15), mat('StTunnelWall', 0x1f2c4c, .2, .5), rt)
    tl = node('st_tunnel_lights', rt)
    for k in range(int(TL / 4)): box(f'st_tunnel_light{k}', (2.0, .8, .04), (0, ty0 + 2 + k * 4, 4.28), M_glow('StTunnelLight', 0xfff4e0, 5), tl)
    for k, s in enumerate((-1, 1)):
        for j in range(6): text(f'st_tunnel_word{s}{j}', 'THIS IS KURO', .5, (s * (TUN - .02), ty0 + 6 + j * 8, 2.6), LEDT(), tl, .01, rot=(U, 0, -s * U))
    glow_on(tl, .2)
    box('st_tunnel_canopy', (2 * TUN + 1.2, 5, .2), (0, ty1 + 1.8, 2.9), mat('StDugoutGlass', 0xdcecf4, 0, .05, transm=1.0, ior=1.45), rt).rotation_euler = (.12, 0, 0)
    # ---- dugouts, goals, flags, ball, screens, fireworks
    for s in (-1, 1): place(dugout, rt, f'st_dugout{s}', (s * 12, -(B_ + 20.2) + 2.5, 0))
    g1 = node('st_goal_e', rt, (52.5, 0, .02)); stadium_goal(g1, True)
    g2 = node('st_goal_w', rt, (-52.5, 0, .02), (0, 0, math.pi)); stadium_goal(g2, False)
    for s in (-1, 1):
        for t in (-1, 1): place(corner_flag, rt, f'st_flag{s}{t}', (s * 52.5, t * 34, 0))
    for s in (-1, 1):
        n = node(f'st_screen{s}', rt, (s * (A_ + R0 + 2.5), 0, ZR0 - 9.0), (0, 0, -s * U))
        screen(n)
        for y in (-8, 8): stick(f'st_screen_cable{s}{y}', (s * (A_ + R0 + 2.5), y, ZR0 - 2.2), (s * (A_ + R0 + 2.5), y, ZR0 + .2), .06, STEEL(), rt, 6)
    for k, (x, y, col) in enumerate([(-60, -50, 0xffc24a), (0, 70, 0x6ad8ff), (60, -50, 0xff5a8a), (90, 40, 0xffffff), (-90, 40, 0x7cff8a), (0, -75, 0xffc24a)]):
        fw = node(f'st_fw{k}', rt, (x, y, 62 + 6 * (k % 2))); firework(fw, col, 1.5 + k * .35, seed=k + 9)
    # ---- fly-through (36 s)
    E = 1.7
    flycam(rt, [(0, (0, -175, 45), (U - .22, 0, 0)), (6.0, (0, ty0 - 4, E + .4), (U, 0, 0)), (12.5, (0, ty1 - 1.0, E), (U + .03, 0, 0)),
                (16.0, (0, -32, E + .3), (U + .22, 0, 0)), (21.0, (14, -10, 6), (U + .05, 0, -.3)), (27.0, (10, 8, 24), (U - .45, 0, -1.2)),
                (31.5, (-10, 30, 36), (U - .55, 0, -2.6)), (36.0, (-50, 10, 44), (U - .42, 0, -1.75))])
    finish(2.5)
stadium.keep_origin = True

ASSETS = {'ka_set_stadium': stadium, 'ka_stadium_goal': goal_prop, 'ka_stadium_screen': screen_prop, 'ka_dugout': dugout,
          'ka_corner_flag': corner_flag, 'ka_floodlight_mast': floodlight_mast, 'ka_firework_burst': firework_prop,
          'ka_stand_block': stand_block}
if __name__ == '__main__': run(ASSETS)
