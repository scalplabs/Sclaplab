"""Landmark 8: Korean palace throne hall 'KURO-jeon' (original design in the Joseon style; real scale: two-tier stone terrace
46 x 34 m, two-storey hall 31.5 x 18 m between columns, double hip-and-gable (paljak) roof with ridge at ~21 m).
Outside: walled courtyard entered through a stone palace gate, raised three-lane royal path, two rows of rank stones,
two-tier granite terrace with balustrades, stairs with a carved phoenix slab, bronze cauldrons, dancheong-painted columns,
beams and bracket sets, lattice doors with hanji paper, tiled roofs with white ridges, rafter ends and ridge figurines.
Inside: one tall open hall: red columns, painted coffered ceiling, tiled floor, silk lanterns, and the throne on a stepped
dais under a gilt canopy in front of a five-peaks sun-and-moon screen.
Clips: 'illuminate' (paper doors glow, lanterns, canopy), 'open' (front lattice doors), 'sway' (lanterns),
'flythrough' (26 s: over the gate -> along the royal path -> up the terrace -> through the doors -> up at the ceiling ->
toward the throne).
Props also exported alone: ka_cheongsa_lantern ('sway'), ka_eojwa_throne, ka_sun_moon_screen, ka_bronze_cauldron,
ka_lattice_door ('open'), ka_rank_stone.
run: python3 a_lm_palace.py [name ...]"""
from lm_common import *
import bmesh
from a_landmarks import palace_gate

U = math.pi / 2
GRAN = lambda: mat('PalGranite', 0xc4bdb0, 0, .8)
GRAN2 = lambda: mat('PalGraniteDark', 0x9d968a, 0, .85)
COURT = lambda: mat('PalCourt', 0xb3ab9c, 0, .9)
RED = lambda: mat('PalColumnRed', 0x8e2a22, 0, .55)
GRN = lambda: mat('PalDanGreen', 0x2e8b6e, 0, .55)
BLU = lambda: mat('PalDanBlue', 0x2f5d9a, 0, .55)
YEL = lambda: mat('PalDanYellow', 0xe3b23c, 0, .5)
WHT = lambda: mat('PalDanWhite', 0xf0ece2, 0, .7)
ORG = lambda: mat('PalDanOrange', 0xd8662a, 0, .55)
WOODP = lambda: mat('PalWood', 0x6b3a22, 0, .55)
GIWA = lambda: mat('PalGiwa', 0xffffff, 0, .55, tex='giwa_col.jpg', ntex='giwa_nrm.jpg', nstr=1.0)
RIDGE = lambda: mat('PalRidgeDark', 0x34373c, 0, .6)
PLASTER = lambda: mat('PalRidgeWhite', 0xe9e5dc, 0, .75)
HANJI = lambda: mat('PalHanji', 0xf2e9d4, 0, .85)
PAPERG = lambda: mat('PalPaperGlow', 0xf5e3bd, 0, .8, emit=0xffcf8a, emit_s=1.6)
FLOORT = lambda: mat('PalFloorTile', 0x5c5a52, 0, .6)
GOLDP = lambda: mat('PalGold', 0xd7ad4a, 1, .25)
BRONZEP = lambda: mat('PalBronze', 0x4f5a45, .85, .4)
LANT = lambda: M_glow('PalLanternGlow', 0xffc77a, 5)

# ------------------------------------------------------------------ roofs
def paljak(name, parent, A, B, H, He, tg=.42, sag=1.35, lift=1.1, n=56, m=None):
    """hip-and-gable roof over |x|<=A, |y|<=B (eave line incl. overhang): ridge height H, eave height He.
    Returns (roof object, height function, xr = gable plane, zg = gable base height)."""
    g = 1 - tg; xr = A - B * g
    f = lambda t: He + (H - He) * (1 - min(1.0, t)) ** sag
    def T(x, y):
        ts = abs(y) / B
        if abs(x) <= xr and ts <= tg: return ts, True
        te = tg + (abs(x) - xr) / B
        return (ts, True) if ts >= te else (min(1.0, te), False)
    def z(x, y):
        t, _ = T(x, y); u, v = x / A, y / B
        return f(t) + lift * (abs(u) ** 6) * (abs(v) ** 6) + .22 * (abs(u) ** 8 + abs(v) ** 8) * .5
    xs = sorted(set([-A + 2 * A * i / n for i in range(n + 1)] + [s * (xr + e) for s in (-1, 1) for e in (-.01, .01)]))
    ys = [-B + 2 * B * j / (n // 2) for j in range(n // 2 + 1)]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); G = [[bm.verts.new((x, y, z(x, y))) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            fc = bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            side = T(cx, cy)[1]
            for l in fc.loops:
                co = l.vert.co
                l[uvl].uv = ((co.x if side else co.y) / 2.2, (co.z * 2 + (abs(co.y) if side else abs(co.x))) / 2.2)
    o = from_bm(name, bm, m or GIWA(), parent); shade(o, True, 35)
    o.modifiers.new('solid', 'SOLIDIFY').thickness = .3
    return o, z, xr, f(tg)

def skirt_roof(name, parent, a, b, A, B, Hi, He, sag=1.25, lift=.9, n=60, m=None):
    """lower 'skirt' roof of a two-storey hall: from the inner wall rectangle (a, b) at Hi down to the eaves (A, B) at He"""
    def d(x, y): return max((abs(x) - a) / (A - a), (abs(y) - b) / (B - b))
    def z(x, y):
        u, v = x / A, y / B; t = max(0.0, d(x, y))
        return He + (Hi - He) * (1 - min(1.0, t)) ** sag + lift * (abs(u) ** 6) * (abs(v) ** 6) + .2 * (abs(u) ** 8 + abs(v) ** 8) * .5
    xs = sorted(set([-A + 2 * A * i / n for i in range(n + 1)] + [-a, a]))
    ys = sorted(set([-B + 2 * B * j / (n // 2) for j in range(n // 2 + 1)] + [-b, b]))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); G = [[bm.verts.new((x, y, z(x, y))) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if abs(cx) < a and abs(cy) < b: continue
            fc = bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
            side = (abs(cy) - b) / (B - b) >= (abs(cx) - a) / (A - a)
            for l in fc.loops:
                co = l.vert.co
                l[uvl].uv = ((co.x if side else co.y) / 2.2, (co.z * 2 + (abs(co.y) if side else abs(co.x))) / 2.2)
    o = from_bm(name, bm, m or GIWA(), parent); shade(o, True, 35)
    o.modifiers.new('solid', 'SOLIDIFY').thickness = .3
    return o, z

def eave_details(name, parent, A, B, z, step=.42, inset=.25):
    """round rafter ends and a painted fascia under the eave line"""
    obs = []
    for sx, sy, L, horiz in ((0, -1, A, True), (0, 1, A, True), (-1, 0, B, False), (1, 0, B, False)):
        k = 0; t = -L + .6
        while t < L - .6:
            x, y = (t, sy * (B - inset)) if horiz else (sx * (A - inset), t)
            zz = z(x, y) - .32
            rot = (U, 0, 0) if horiz else (0, U, 0)
            obs.append(cyl(f'{name}_r{sx}{sy}{k}', .1, .9, (x - (0 if horiz else sx * .45), y - (sy * .45 if horiz else 0), zz), GRN(), parent, 8, rot=(-sy * U, 0, 0) if horiz else (0, sx * U, 0)))
            k += 1; t += step
    return join(f'{name}_rafters', obs, parent)

def ridge_line(name, parent, pts, r, m, mw=None):
    o = tube(name, pts, r, m, parent, 8)
    if mw: tube(name + '_w', [(x, y, z - r * .55) for x, y, z in pts], r * 1.08, mw, parent, 8)
    return o

def roof_ridges(name, parent, A, B, H, z, xr, zg, tg, figures=True):
    """yongmaru (top ridge), descending gable ridges and hip ridges with japsang figurines"""
    yg = tg * B
    box(f'{name}_ridge', (2 * xr + .6, .9, .9), (0, 0, H + .3), RIDGE(), parent, bev=.08)
    box(f'{name}_ridge_w', (2 * xr + .5, .95, .45), (0, 0, H + .05), PLASTER(), parent)
    for s in (-1, 1):
        cw = node(f'{name}_chwidu{s}', parent, (s * (xr + .1), 0, H + .75))
        box(f'{name}_chwidu_b{s}', (.7, .7, 1.2), (0, 0, .3), RIDGE(), cw, bev=.12)
        sphere(f'{name}_chwidu_h{s}', .5, (-s * .1, 0, 1.0), RIDGE(), cw, 14, 10, (1.2, .9, 1.1))
        # gable (hapgak) panel
        pts = [(s * (xr + .04), -yg + 2 * yg * i / 20) for i in range(21)]
        verts = [(x, y, z(x if abs(x) <= xr else s * xr, y) - .15) for x, y in pts] + [(s * (xr + .04), yg, zg - .25), (s * (xr + .04), -yg, zg - .25)]
        bmx = bmesh.new(); vv = [bmx.verts.new(v) for v in verts]; bmx.faces.new(vv)
        bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces)
        from_bm(f'{name}_gable{s}', bmx, WOODP(), parent)
        box(f'{name}_gable_band{s}', (.06, 2 * yg - .4, .25), (s * (xr + .07), 0, zg + .35), WHT(), parent)
        for sy in (-1, 1):
            # descending ridge along the gable edge
            pts = [(s * xr, sy * yg * i / 10, z(s * (xr - .02), sy * yg * i / 10) + .25) for i in range(11)]
            ridge_line(f'{name}_naerim{s}{sy}', parent, pts, .26, RIDGE(), PLASTER())
            # hip ridge from the gable foot to the eave corner
            hp = []
            for i in range(13):
                t = i / 12; x = s * (xr + t * (A - .4 - xr)); y = sy * (yg + t * (B - .4 - yg))
                hp.append((x, y, z(x, y) + .3))
            ridge_line(f'{name}_hip{s}{sy}', parent, hp, .28, RIDGE(), PLASTER())
            if figures:
                for k in range(5):
                    x, y, zz = hp[7 + k]
                    fg = node(f'{name}_japsang{s}{sy}{k}', parent, (x, y, zz + .28))
                    sphere(f'{name}_js_b{s}{sy}{k}', .17, (0, 0, .12), RIDGE(), fg, 10, 8, (1, 1, 1.3))
                    sphere(f'{name}_js_h{s}{sy}{k}', .11, (0, 0, .38), RIDGE(), fg, 10, 8)

def bracket_set(name, parent, x, y, z, rz, obs):
    """dancheong-painted gongpo bracket cluster (local -y faces out)"""
    n = node(name, parent, (x, y, z), (0, 0, rz))
    for k, (w, d, c) in enumerate(((.55, .55, GRN), (.9, .5, BLU), (1.4, .45, GRN), (1.9, .4, RED))):
        b = box(f'{name}_{k}', (w, d, .22), (0, 0, k * .24 + .11), c(), n, bev=.03)
        obs.append(b)
        for s in (-1, 1): obs.append(box(f'{name}_c{k}{s}', (.24, d + .02, .2), (s * (w / 2 - .12), 0, k * .24 + .13), YEL() if k % 2 else ORG(), n))
    for k in range(3): obs.append(box(f'{name}_arm{k}', (.2, 1.1 + k * .3, .2), (0, -.3 - k * .12, k * .24 + .3), GRN(), n, bev=.03))
    return n

def beam(name, parent, p0, p1, z, h, w, obs):
    """painted beam between two points with dancheong bands near the ends"""
    a = Vector((p0[0], p0[1], 0)); b = Vector((p1[0], p1[1], 0)); d = b - a; L = d.length; rz = math.atan2(d.y, d.x)
    c = (a + b) / 2
    obs.append(box(f'{name}', (L, w, h), (c.x, c.y, z), GRN(), parent, rot=(0, 0, rz)))
    for k, (t, col) in enumerate(((.06, RED), (.11, BLU), (.16, YEL), (.84, YEL), (.89, BLU), (.94, RED))):
        p = a + d * t
        obs.append(box(f'{name}_band{k}', (.18, w + .03, h + .03), (p.x, p.y, z), col(), parent, rot=(0, 0, rz)))

# ------------------------------------------------------------------ props
def lattice_panel(name, parent, w, h, obs, nx=4, ny=8, frame=.08):
    """frame + diagonal-free grid lattice in the local XZ plane, origin bottom-left"""
    obs.append(box(f'{name}_fl', (frame, .07, h), (frame / 2, 0, h / 2), WOODP(), parent))
    obs.append(box(f'{name}_fr', (frame, .07, h), (w - frame / 2, 0, h / 2), WOODP(), parent))
    obs.append(box(f'{name}_fb', (w, .07, frame * 1.5), (w / 2, 0, frame * .75), WOODP(), parent))
    obs.append(box(f'{name}_ft', (w, .07, frame), (w / 2, 0, h - frame / 2), WOODP(), parent))
    obs.append(box(f'{name}_mid', (w, .07, frame), (w / 2, 0, h * .3), WOODP(), parent))
    obs.append(box(f'{name}_low', (w - 2 * frame, .04, h * .3 - frame * 1.5), (w / 2, .01, frame * 1.5 + (h * .3 - frame * 1.5) / 2), WOODP(), parent))
    for i in range(1, nx):
        x = frame + (w - 2 * frame) * i / nx
        obs.append(box(f'{name}_v{i}', (.03, .05, h * .7 - frame), (x, -.005, h * .3 + (h * .7 - frame) / 2), WOODP(), parent))
    for j in range(1, ny):
        zz = h * .3 + (h * .7 - frame) * j / ny
        obs.append(box(f'{name}_h{j}', (w - 2 * frame, .05, .03), (w / 2, -.005, zz), WOODP(), parent))

def door_leaf(name, parent, w, h, hinge_x, glow=None):
    """one lattice door leaf hinged at local x=0, extends toward +x*sign(w)"""
    lf = node(name, parent, (hinge_x, 0, 0))
    obs = []; sg = 1 if w > 0 else -1; aw = abs(w)
    inner = node(f'{name}_in', lf, (0 if sg > 0 else -aw, 0, 0))
    lattice_panel(f'{name}_lat', inner, aw, h, obs)
    join(f'{name}_frame', obs, inner)
    box(f'{name}_paper', (aw - .14, .015, h * .7 - .1), (aw / 2, .03, h * .3 + (h * .7) / 2), HANJI(), inner)
    if glow is not None:
        box(f'{name}_paperglow', (aw - .16, .01, h * .7 - .12), (aw / 2, .045, h * .3 + (h * .7) / 2), PAPERG(), glow_on(node(f'{name}_g', inner), glow))
    return lf

def lattice_door(rt):
    """a pair of palace lattice doors (2.2 m wide, 3.6 m tall) with frame; 'open' swings them inward"""
    W, H = 2.2, 3.6
    box('ld_sill', (W + .3, .3, .2), (0, 0, .1), WOODP(), rt)
    box('ld_head', (W + .3, .3, .2), (0, 0, H + .3), WOODP(), rt)
    for s in (-1, 1): box(f'ld_post{s}', (.18, .3, H + .4), (s * (W / 2 + .09), 0, (H + .4) / 2), RED(), rt)
    for s in (-1, 1):
        lf = door_leaf(f'ld_leaf{s}', rt, -s * W / 2, H, s * W / 2, .4)
        lf.location.z = .2
        clip(lf, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.6, (0, 0, s * 1.5))])
    finish(2.0)
lattice_door.keep_origin = True

def cheongsa_lantern(rt, ph=0.0):
    """blue-and-red silk lantern on a cord (origin at the hook)"""
    sw = node('cl_swing', rt)
    stick('cl_cord', (0, 0, 0), (0, 0, -1.2), .008, mat('PalCord', 0xb02a2a, 0, .7), sw, 6)
    h = node('cl_body', sw, (0, 0, -1.2))
    lathe('cl_top', [(0, 0), (.12, -.02), (.32, -.12), (.3, -.16), (0, -.16)], (0, 0, 0), mat('PalSilkRed', 0xb3262a, 0, .7, emit=0xff6040, emit_s=.4), h, 24)
    lathe('cl_silk', [(.3, -.16), (.34, -.4), (.33, -.7), (.26, -.9), (0, -.9)], (0, 0, 0), mat('PalSilkBlue', 0x264f9e, 0, .7, emit=0x5a86ff, emit_s=.6), h, 24, close_top=False)
    g = glow_on(node('cl_glow', h, (0, 0, -.5)), .6)
    sphere('cl_light', .2, (0, 0, 0), LANT(), g, 14, 10, (1, 1, 1.3))
    for k in range(8):
        a = k * math.pi / 4
        stick(f'cl_tassel{k}', (.3 * math.cos(a), .3 * math.sin(a), -.9), (.3 * math.cos(a), .3 * math.sin(a), -1.25), .012, mat('PalSilkRed', 0xb3262a, 0, .7, emit=0xff6040, emit_s=.4), h, 4)
    clip(sw, 'sway', 'rotation_euler', cyck(5, [(0, 0, 0), (.05, .02, 0), (0, 0, 0), (-.05, -.02, 0)]))
cheongsa_lantern.keep_origin = True

def cheongsa_lantern_prop(rt):
    cheongsa_lantern(rt); finish(2.0)
cheongsa_lantern_prop.keep_origin = True

def eojwa_throne(rt):
    """royal throne chair (origin at the floor, faces -y)"""
    box('ej_base', (1.6, 1.1, .35), (0, 0, .175), RED(), rt, bev=.04)
    box('ej_base_trim', (1.66, 1.16, .06), (0, 0, .33), GOLDP(), rt)
    box('ej_seat', (1.3, .9, .25), (0, .05, .48), RED(), rt, bev=.05)
    box('ej_cushion', (1.1, .75, .12), (0, .02, .66), mat('PalCushion', 0xc0392b, 0, .8), rt, bev=.05)
    box('ej_back', (1.5, .2, 1.3), (0, .48, 1.2), RED(), rt, bev=.05)
    box('ej_back_panel', (1.1, .05, .9), (0, .37, 1.2), GOLDP(), rt)
    lathe('ej_back_top', [(0, 0), (.4, 0), (.5, .1), (.3, .25), (0, .28)], (0, .48, 1.85), GOLDP(), rt, 24).scale = (1.9, .4, 1)
    for s in (-1, 1):
        box(f'ej_arm{s}', (.16, .85, .55), (s * .7, .05, .85), RED(), rt, bev=.04)
        sphere(f'ej_arm_knob{s}', .1, (s * .7, -.38, 1.15), GOLDP(), rt, 12, 8)
        box(f'ej_foot{s}', (.24, 1.1, .1), (s * .62, 0, .05), GOLDP(), rt)
    sphere('ej_dragon_disc', .2, (0, .34, 1.25), GOLDP(), rt, 16, 10, (1, .25, 1))
    box('ej_footstool', (1.0, .45, .18), (0, -.85, .09), RED(), rt, bev=.03)
    rest(0)
eojwa_throne.keep_origin = True

def sun_moon_screen(rt, W=6.0, H=3.2):
    """five-panel screen of five peaks with sun and moon, waterfalls, pines and waves (faces -y, bottom centre at origin)"""
    np_ = 5; pw = W / np_
    obs = []
    for k in range(np_):
        x = -W / 2 + (k + .5) * pw
        obs.append(box(f'sm_frame{k}', (pw - .04, .14, H), (x, 0, H / 2 + .25), RED(), rt))
        for s in (-1, 1): obs.append(box(f'sm_post{k}{s}', (.1, .18, H + .35), (x + s * (pw / 2 - .05), 0, (H + .35) / 2), RED(), rt))
    join('sm_frames', obs, rt)
    box('sm_sky', (W - .3, .02, H - .3), (0, -.08, H / 2 + .25), mat('PalScreenSky', 0x2c5d7c, 0, .7), rt)
    peaks = [(-2.4, 1.3, 1.6), (-1.2, 1.0, 2.2), (0, 1.3, 2.7), (1.2, 1.0, 2.2), (2.4, 1.3, 1.6)]
    for k, (cx, hw, ph) in enumerate(peaks):
        v = [(cx - hw, -.1, .8), (cx - hw * .4, -.1, .8 + ph * .55), (cx, -.1, .8 + ph), (cx + hw * .4, -.1, .8 + ph * .6), (cx + hw, -.1, .8)]
        bmx = bmesh.new(); vv = [bmx.verts.new(p) for p in v]; bmx.faces.new(vv)
        from_bm(f'sm_peak{k}', bmx, mat('PalPeak', 0x2f6b5a, 0, .7), rt)
        v2 = [(cx - hw * .55, -.11, .9), (cx, -.11, .8 + ph * .95), (cx + hw * .55, -.11, .9)]
        bmx = bmesh.new(); vv = [bmx.verts.new(p) for p in v2]; bmx.faces.new(vv)
        from_bm(f'sm_peak_hi{k}', bmx, mat('PalPeakLight', 0x4f9a7c, 0, .7), rt)
    cyl('sm_sun', .32, .02, (-1.2, -.1, 3.05), mat('PalSun', 0xd23a26, 0, .6, emit=0xff5030, emit_s=.4), rt, 32, rot=(U, 0, 0))
    cyl('sm_moon', .3, .02, (1.2, -.1, 3.05), mat('PalMoon', 0xf2efe6, 0, .6, emit=0xffffff, emit_s=.3), rt, 32, rot=(U, 0, 0))
    for s in (-1, 1):
        box(f'sm_fall{s}', (.12, .02, 1.0), (s * 1.8, -.12, 1.25), WHT(), rt)
        for k in range(2):
            pn = node(f'sm_pine{s}{k}', rt, (s * (2.6 - k * .35), -.13, .75))
            box(f'sm_pine_trunk{s}{k}', (.08, .02, 1.1), (0, 0, .55), mat('PalPineTrunk', 0x9a3a22, 0, .7), pn)
            for j in range(3): sphere(f'sm_pine_leaf{s}{k}{j}', .22 - j * .04, (0, 0, .8 + j * .25), mat('PalPineLeaf', 0x2a5a32, 0, .8), pn, 10, 6, (1.6, .1, .7))
    box('sm_sea', (W - .3, .02, .5), (0, -.11, .55), mat('PalSea', 0x23497a, 0, .6), rt)
    for k in range(18):
        torus(f'sm_wave{k}', .16, .02, (-W / 2 + .3 + k * .32, -.13, .62 + (k % 2) * .12), WHT(), rt, 16, 4, rot=(U, 0, 0), arc=math.pi)
    rest(0)
sun_moon_screen.keep_origin = True

def bronze_cauldron(rt):
    """deumu: bronze water cauldron on a stone stand (fire prevention)"""
    box('bc_stand', (1.4, 1.4, .5), (0, 0, .25), GRAN(), rt, bev=.04)
    lathe('bc_body', [(.0, .5), (.45, .52), (.75, .7), (.85, 1.0), (.82, 1.35), (.86, 1.4), (.8, 1.42), (.0, 1.3)], (0, 0, 0), BRONZEP(), rt, 40)
    for k in range(3):
        a = k * 2 * math.pi / 3
        cyl(f'bc_leg{k}', .1, .3, (.5 * math.cos(a), .5 * math.sin(a), .48), BRONZEP(), rt, 12)
    for s in (-1, 1):
        torus(f'bc_ring{s}', .13, .03, (s * .9, 0, 1.15), BRONZEP(), rt, 16, 6, rot=(U, 0, 0))
        sphere(f'bc_mask{s}', .1, (s * .86, 0, 1.25), BRONZEP(), rt, 10, 8, (.5, 1, 1))
    torus('bc_band', .87, .03, (0, 0, 1.2), BRONZEP(), rt, 48, 6)
    rest(0)
bronze_cauldron.keep_origin = True

def rank_stone(rt, label='1'):
    box('rs_base', (.7, .5, .2), (0, 0, .1), GRAN2(), rt, bev=.03)
    box('rs_stele', (.45, .2, .85), (0, 0, .62), GRAN(), rt, bev=.04)
    lathe('rs_cap', [(0, 0), (.3, 0), (.28, .08), (0, .14)], (0, 0, 1.04), GRAN(), rt, 16).scale = (1, .55, 1)
    text('rs_label', label, .2, (0, -.105, .8), mat('PalInk', 0x3a3a38, 0, .8), rt, .005)
    rest(0)
rank_stone.keep_origin = True

# ------------------------------------------------------------------ the hall
def palace(rt):
    random.seed(8)
    # ---------------- courtyard, walls, gate, royal path, rank stones
    box('pl_court', (96, 100, .1), (0, -25, -.05), COURT(), rt)
    for k in range(-9, 10):
        box(f'pl_court_jx{k}', (.05, 96, .006), (k * 5, -25, .003), GRAN2(), rt)
    for k in range(-9, 11):
        box(f'pl_court_jy{k}', (92, .05, .006), (0, -25 + k * 5, .003), GRAN2(), rt)
    ZW = 3.6
    for x0, x1, y0, y1 in ((-46, -8, -73, -73), (8, 46, -73, -73), (-46, 46, 23, 23), (-46, -46, -73, 23), (46, 46, -73, 23)):
        L = math.hypot(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rz = math.atan2(y1 - y0, x1 - x0)
        w = node(f'pl_wall{x0}{y0}{x1}', rt, (cx, cy, 0), (0, 0, rz))
        box(f'pl_wall_s{x0}{y0}{x1}', (L, .9, ZW), (0, 0, ZW / 2), mat('PalWallRed', 0x9b4a35, 0, .85), w)
        box(f'pl_wall_base{x0}{y0}{x1}', (L, 1.0, .9), (0, 0, .45), GRAN(), w)
        tube(f'pl_wall_cap{x0}{y0}{x1}', [(-L / 2, 0, ZW + .2), (L / 2, 0, ZW + .2)], .45, RIDGE(), w, 8).scale = (1, 1.6, .7)
        box(f'pl_wall_ridge{x0}{y0}{x1}', (L, .3, .2), (0, 0, ZW + .55), PLASTER(), w)
    place(palace_gate, rt, 'pl_gate', (0, -73.0, 0), 0, 1.25)
    box('pl_path', (7.0, 56, .14), (0, -45.5, .07), GRAN(), rt)
    box('pl_path_mid', (2.6, 56, .2), (0, -45.5, .1), mat('PalPathMid', 0xd4cdbf, 0, .7), rt)
    for k in range(12):
        y = -22.5 - k * 3.6
        for s in (-1, 1): place(rank_stone, rt, f'pl_rank{k}{s}', (s * 5.2, y, 0), 0, 1.0, label=str(k // 2 + 1))
    # ---------------- two-tier terrace (woldae) with balustrades and stairs
    T1 = (23.0, 17.0, 1.3); T2 = (20.0, 14.0, 2.6)
    box('pl_terrace1', (46, 34, 1.3), (0, 0, .65), GRAN(), rt, bev=.05)
    box('pl_terrace2', (40, 28, 1.3), (0, 0, 1.95), GRAN(), rt, bev=.05)
    for k, (hx, hy, z) in enumerate((T1, T2)):
        box(f'pl_terr_cap{k}', (2 * hx + .2, 2 * hy + .2, .12), (0, 0, z - .04), GRAN2(), rt)
    def balustrade(name, hx, hy, z, gaps):
        obs = []
        for side, (ax, L) in enumerate((('x', hx), ('x', hx), ('y', hy), ('y', hy))):
            sgn = 1 if side % 2 else -1
            n = int(2 * L / 2.2)
            for i in range(n + 1):
                t = -L + 2 * L * i / n
                x, y = (t, sgn * (hy - .3)) if ax == 'x' else (sgn * (hx - .3), t)
                if ax == 'x' and any(g0 < t < g1 for g0, g1 in gaps) and sgn < 0: continue
                obs.append(box(f'{name}_post{side}{i}', (.25, .25, 1.0), (x, y, z + .5), GRAN(), rt))
                obs.append(sphere(f'{name}_knob{side}{i}', .16, (x, y, z + 1.08), GRAN(), rt, 10, 6, (1, 1, 1.3)))
                if i < n:
                    t2 = t + L / n
                    if ax == 'x' and sgn < 0 and any(g0 < t2 < g1 or g0 < t + 2 * L / n < g1 for g0, g1 in gaps): continue
                    xm, ym = (t2, y) if ax == 'x' else (x, t2)
                    obs.append(box(f'{name}_rail{side}{i}', ((2 * L / n) if ax == 'x' else .14, .14 if ax == 'x' else (2 * L / n), .12), (xm, ym, z + .82), GRAN(), rt))
                    obs.append(box(f'{name}_panel{side}{i}', ((2 * L / n - .3) if ax == 'x' else .1, .1 if ax == 'x' else (2 * L / n - .3), .45), (xm, ym, z + .3), GRAN2(), rt))
        join(name, obs, rt)
    balustrade('pl_bal1', T1[0], T1[1], T1[2], [(-4.6, 4.6)])
    balustrade('pl_bal2', T2[0], T2[1], T2[2], [(-4.6, 4.6)])
    def stair(name, y_front, z0, z1, w=8.0, n=6):
        obs = []; d = .42; h = (z1 - z0) / n
        for i in range(n):
            obs.append(box(f'{name}_st{i}', (w, d * (n - i), h), (0, y_front + d * (n - i) / 2, z0 + h * (i + .5)), GRAN(), rt))
        join(name, obs, rt)
        L = d * n; ang = math.atan2(z1 - z0, L)
        sl = box(f'{name}_phoenix', (2.0, math.hypot(L, z1 - z0) + .2, .16), (0, y_front + L / 2, (z0 + z1) / 2 + .1), GRAN2(), rt, rot=(ang, 0, 0))
        for s in (-1, 1):
            box(f'{name}_cheek{s}', (.5, L + .3, .5), (s * (w / 2 + .25), y_front + L / 2, z1 - .1), GRAN(), rt, rot=(ang * .9, 0, 0))
            box(f'{name}_divider{s}', (.18, math.hypot(L, z1 - z0), .14), (s * 1.1, y_front + L / 2, (z0 + z1) / 2 + .12), GRAN2(), rt, rot=(ang, 0, 0))
        # phoenix relief on the centre slab: two simple wing plates + body
        ph = node(f'{name}_ph', rt, (0, y_front + L / 2, (z0 + z1) / 2 + .2), (ang, 0, 0))
        sphere(f'{name}_ph_body', .35, (0, 0, 0), GRAN(), ph, 12, 8, (.8, 1.6, .3))
        for s in (-1, 1): sphere(f'{name}_ph_wing{s}', .4, (s * .45, .1, 0), GRAN(), ph, 12, 8, (1.4, .7, .2))
    stair('pl_stair1', -17.0 - 6 * .42, 0, 1.3)
    stair('pl_stair2', -14.0 - 6 * .42, 1.3, 2.6)
    for k, (x, y) in enumerate(((-17, -11.5), (17, -11.5), (-17, 11.5), (17, 11.5))):
        place(bronze_cauldron, rt, f'pl_cauldron{k}', (x, y, 2.6), 0, 1.0)
    # ---------------- hall base, floor, columns
    ZF = 3.1
    box('pl_gidan', (35.5, 21.5, .5), (0, 0, 2.85), GRAN(), rt, bev=.04)
    box('pl_floor', (34.5, 20.5, .04), (0, 0, ZF - .01), FLOORT(), rt)
    obs = []
    for k in range(-17, 18): obs.append(box(f'pl_fl_jx{k}', (.03, 20.4, .008), (k * 1.0, 0, ZF + .012), mat('PalFloorJoint', 0x2e2d29, 0, .8), rt))
    for k in range(-10, 11): obs.append(box(f'pl_fl_jy{k}', (34.4, .03, .008), (0, k * 1.0, ZF + .012), mat('PalFloorJoint', 0x2e2d29, 0, .8), rt))
    join('pl_floor_joints', obs, rt)
    XO = [-15.75 + 4.5 * i for i in range(8)]; YO = [-9.0, -4.5, 0, 4.5, 9.0]
    XI = [-11.25 + 4.5 * i for i in range(6)]
    HO, HI = 9.5, 13.2
    outer = [(x, y) for x in XO for y in (-9.0, 9.0)] + [(x, y) for x in (-15.75, 15.75) for y in (-4.5, 0, 4.5)]
    inner = [(x, y) for x in XI for y in (-4.5, 4.5)] + [(x, 0.0) for x in (-11.25, 11.25)]
    for k, (x, y) in enumerate(outer):
        cyl(f'pl_col_o{k}', .34, HO - ZF, (x, y, ZF), RED(), rt, 20, r2=.3)
        cyl(f'pl_col_base_o{k}', .55, .35, (x, y, ZF - .3), GRAN(), rt, 16)
        torus(f'pl_col_cap_o{k}', .33, .05, (x, y, HO - .55), GRN(), rt, 20, 6)
    for k, (x, y) in enumerate(inner):
        cyl(f'pl_col_i{k}', .4, HI - ZF, (x, y, ZF), RED(), rt, 20, r2=.35)
        cyl(f'pl_col_base_i{k}', .62, .35, (x, y, ZF - .3), GRAN(), rt, 16)
        torus(f'pl_col_cap_i{k}', .38, .05, (x, y, HI - .55), GRN(), rt, 20, 6)
    # ---------------- beams + bracket sets (lower and upper storey)
    obs = []
    for z, xs_, ys_, nm in ((HO, XO, (-9.0, 9.0), 'lo'), (HI, XI, (-4.5, 4.5), 'hi')):
        x0, x1 = xs_[0], xs_[-1]
        for y in ys_: beam(f'pl_beam_{nm}{y}', rt, (x0, y), (x1, y), z - .25, .55, .45, obs)
        for x in (x0, x1): beam(f'pl_beam_{nm}x{x}', rt, (x, ys_[0]), (x, ys_[1]), z - .25, .55, .45, obs)
        for x in xs_:
            for y in ys_: bracket_set(f'pl_br_{nm}{x}{y}', rt, x, y, z, 0 if y < 0 else math.pi, obs)
        for i in range(len(xs_) - 1):
            for y in ys_: bracket_set(f'pl_brm_{nm}{i}{y}', rt, (xs_[i] + xs_[i + 1]) / 2, y, z, 0 if y < 0 else math.pi, obs)
        for x in (x0, x1):
            yy = [-9.0, -4.5, 0, 4.5, 9.0] if nm == 'lo' else [-4.5, 0, 4.5]
            for y in yy[1:-1]: bracket_set(f'pl_brs_{nm}{x}{y}', rt, x, y, z, -U if x < 0 else U, obs)
    join('pl_brackets', obs, rt)
    # ---------------- walls: lattice doors between outer columns (front centre bays open), upper clerestory
    DOORS = []; obs = []
    def bay_doors(tag, p0, p1, z0, h, n_leaves, openable, face_out):
        a = Vector(p0); b = Vector(p1); d = b - a; L = d.length; rz = math.atan2(d.y, d.x)
        bn = node(f'pl_bay{tag}', rt, (a.x, a.y, z0), (0, 0, rz + (0 if face_out else math.pi)))
        if not face_out: bn.location = (b.x, b.y, z0)
        w = (L - .7) / n_leaves
        box(f'pl_bay_sill{tag}', (L, .3, .25), (L / 2, 0, .125), WOODP(), bn)
        box(f'pl_bay_head{tag}', (L, .3, .25), (L / 2, 0, h + .375), WOODP(), bn)
        box(f'pl_bay_transom{tag}', (L, .12, HO - .55 - (z0 + h + .5)), (L / 2, .05, h + .5 + (HO - .55 - (z0 + h + .5)) / 2), HANJI(), bn)
        for i in range(n_leaves):
            x0 = .35 + i * w
            if openable:
                s = -1 if i < n_leaves / 2 else 1
                hx = x0 if s < 0 else x0 + w
                lf = door_leaf(f'pl_door{tag}{i}', bn, w if s < 0 else -w, h, hx, .5 + .02 * i)
                lf.location.z = .25
                clip(lf, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (1.6, (0, 0, s * 1.45))])
                DOORS.append((lf, 'rotation_euler', (0, 0, 0), (0, 0, s * 1.45)))
            else:
                lf = door_leaf(f'pl_door{tag}{i}', bn, w, h, x0, .5 + .01 * random.randint(0, 20))
                lf.location.z = .25
        return bn
    for i in range(7):
        x0, x1 = XO[i], XO[i + 1]
        bay_doors(f'f{i}', (x0 + .3, -9.0), (x1 - .3, -9.0), ZF, 4.0, 4, i in (2, 3, 4), True)
        bay_doors(f'b{i}', (x0 + .3, 9.0), (x1 - .3, 9.0), ZF, 4.0, 4, False, False)
    for s in (-1, 1):
        for j in range(4):
            y0, y1 = YO[j], YO[j + 1]
            if s < 0: bay_doors(f's{s}{j}', (s * 15.75, y1 - .3), (s * 15.75, y0 + .3), ZF, 4.0, 3, False, True)
            else: bay_doors(f's{s}{j}', (s * 15.75, y0 + .3), (s * 15.75, y1 - .3), ZF, 4.0, 3, False, True)
    # upper storey walls (between inner columns, above the skirt roof) with small lattice windows
    obs = []
    for y in (-4.5, 4.5):
        obs.append(box(f'pl_up_wall{y}', (22.5, .35, HI - HO - .3), (0, y, HO + (HI - HO - .3) / 2), WHT(), rt))
        for i in range(5):
            xc = (XI[i] + XI[i + 1]) / 2
            obs.append(box(f'pl_up_win{y}{i}', (2.6, .4, 1.2), (xc, y, HI - 1.4), WOODP(), rt))
    for x in (-11.25, 11.25):
        obs.append(box(f'pl_up_wall_x{x}', (.35, 9.0, HI - HO - .3), (x, 0, HO + (HI - HO - .3) / 2), WHT(), rt))
    join('pl_upper_walls', obs, rt)
    gl = glow_on(node('pl_up_win_glow', rt), .9)
    for y in (-4.5, 4.5):
        for i in range(5):
            xc = (XI[i] + XI[i + 1]) / 2
            box(f'pl_up_win_g{y}{i}', (2.3, .42, .95), (xc, y, HI - 1.4), PAPERG(), gl)
    # ---------------- roofs
    skirt, zs = skirt_roof('pl_roof_low', rt, 11.6, 4.85, 19.8, 13.0, HO + 1.9, HO - .55)
    eave_details('pl_eave_low', rt, 19.8, 13.0, zs)
    up, zu, xr, zg = paljak('pl_roof_up', rt, 16.0, 9.6, 21.0, HI + .25)
    eave_details('pl_eave_up', rt, 16.0, 9.6, zu)
    roof_ridges('pl_rr', rt, 16.0, 9.6, 21.0, zu, xr, zg, .42)
    for s in (-1, 1):
        for sy in (-1, 1):
            pts = [(s * (11.8 + t * 7.6), sy * (5.05 + t * 7.6), zs(s * (11.8 + t * 7.6), sy * (5.05 + t * 7.6)) + .28) for t in [i / 8 for i in range(9)]]
            ridge_line(f'pl_rr_low_hip{s}{sy}', rt, pts, .26, RIDGE(), PLASTER())
    # name board under the upper eaves
    nb = node('pl_nameboard', rt, (0, -4.9, HI + .9))
    box('pl_nb_board', (4.2, .15, 1.5), (0, 0, 0), mat('PalBoardBlack', 0x1c2530, 0, .5), nb, bev=.05)
    for s in (-1, 1): box(f'pl_nb_frame{s}', (4.5, .2, .18), (0, -.02, s * .78), GRN(), nb)
    text('pl_nb_txt', 'KURO-JEON', .5, (0, -.09, -.18), GOLDP(), nb, .02)
    # ---------------- interior
    # ceilings: lower ring ceiling at HO, coffered centre at HI
    obs = []
    for x0, x1, y0, y1 in ((-15.75, 15.75, -9.0, -4.5), (-15.75, 15.75, 4.5, 9.0), (-15.75, -11.25, -4.5, 4.5), (11.25, 15.75, -4.5, 4.5)):
        obs.append(box(f'pl_ceil_lo{x0}{y0}', (x1 - x0, y1 - y0, .2), ((x0 + x1) / 2, (y0 + y1) / 2, HO - .45), GRN(), rt))
    join('pl_ceiling_low', obs, rt)
    box('pl_ceil_hi', (22.5, 9.0, .3), (0, 0, HI + .05), GRN(), rt)
    obs = []
    nx, ny = 15, 6
    for i in range(nx + 1):
        obs.append(box(f'pl_cof_x{i}', (.16, 9.0, .28), (-11.25 + 22.5 * i / nx, 0, HI - .2), RED(), rt))
    for j in range(ny + 1):
        obs.append(box(f'pl_cof_y{j}', (22.5, .16, .28), (0, -4.5 + 9.0 * j / ny, HI - .2), RED(), rt))
    for i in range(nx):
        for j in range(ny):
            cx, cy = -11.25 + 22.5 * (i + .5) / nx, -4.5 + 9.0 * (j + .5) / ny
            obs.append(cyl(f'pl_cof_rose{i}{j}', .45, .04, (cx, cy, HI - .12), BLU(), rt, 16))
            obs.append(cyl(f'pl_cof_rose_in{i}{j}', .25, .05, (cx, cy, HI - .13), YEL(), rt, 12))
            obs.append(cyl(f'pl_cof_rose_c{i}{j}', .1, .06, (cx, cy, HI - .14), RED(), rt, 10))
    join('pl_coffers', obs, rt)
    # throne dais, throne, screen, canopy
    dz = ZF
    for k, (w, d) in enumerate(((9.0, 5.6), (7.4, 4.6), (5.8, 3.6))):
        box(f'pl_dais{k}', (w, d, .35), (0, 6.0 + (5.6 - d) / 2 * 0, dz + .175 + k * .35), RED() if k == 2 else WOODP(), rt, bev=.03)
        box(f'pl_dais_trim{k}', (w + .04, d + .04, .05), (0, 6.0, dz + .35 * (k + 1) - .02), GOLDP(), rt)
    for s in (-1, 1):
        for k in range(3):
            box(f'pl_dais_rail{s}{k}', (.08, 2.6, .6), (s * 2.9, 6.3, dz + 1.05 + .3), RED(), rt)
    for k in range(3): box(f'pl_dais_step{k}', (2.0, .4, .35), (0, 6.0 - 2.8 - .2 - (2 - k) * .4 + k * 0, dz + .175 + k * .35), WOODP(), rt)
    place(eojwa_throne, rt, 'pl_throne', (0, 6.3, dz + 1.05), 0)
    place(sun_moon_screen, rt, 'pl_screen', (0, 7.9, dz + 1.05), 0)
    cn = node('pl_canopy', rt, (0, 6.4, HO - .65))
    for k, (w, d) in enumerate(((5.6, 3.6), (5.0, 3.0), (4.4, 2.4))):
        box(f'pl_canopy_tier{k}', (w, d, .3), (0, 0, -k * .3), RED() if k % 2 else GRN(), cn, bev=.03)
        for s in (-1, 1):
            box(f'pl_canopy_gx{k}{s}', (w + .05, .06, .12), (0, s * d / 2, -k * .3), GOLDP(), cn)
            box(f'pl_canopy_gy{k}{s}', (.06, d + .05, .12), (s * w / 2, 0, -k * .3), GOLDP(), cn)
    cg = glow_on(node('pl_canopy_glow', cn, (0, 0, -1.05)), 1.3)
    box('pl_canopy_light', (4.0, 2.0, .04), (0, 0, 0), M_glow('PalCanopyGlow', 0xffd79a, 2.5), cg)
    for s in (-1, 1):
        dr = node(f'pl_dragon{s}', cn, (s * 1.2, 0, -.95))
        pts = [(s * .6 * math.cos(a), .4 * math.sin(a * 1.3), -.1 * a) for a in [i * .45 for i in range(12)]]
        tube(f'pl_dragon_body{s}', pts, .07, GOLDP(), dr, 8)
        sphere(f'pl_dragon_head{s}', .14, pts[0], GOLDP(), dr, 10, 8, (1.4, .8, .8))
        for k in range(4): stick(f'pl_canopy_tassel{s}{k}', (s * 2.8, -1.8 + k * 1.2, -.75), (s * 2.8, -1.8 + k * 1.2, -1.5), .03, mat('PalCord', 0xb02a2a, 0, .7), cn, 6)
    # silk lanterns along the aisle, floor mats, lamp stands
    for k, y in enumerate((-7.0, -3.5, 0.0)):
        for s in (-1, 1):
            place(cheongsa_lantern, rt, f'pl_lantern{k}{s}', (s * 4.0, y, HO - .55), 0, 1.2, ph=.3 * k)
    for s in (-1, 1):
        for k in range(2):
            ls = node(f'pl_lampstand{s}{k}', rt, (s * 4.6, 3.0 + k * 3.2, ZF))
            cyl(f'pl_ls_post{s}{k}', .05, 1.6, (0, 0, 0), GOLDP(), ls, 10)
            cyl(f'pl_ls_base{s}{k}', .3, .08, (0, 0, 0), GOLDP(), ls, 16)
            lg = glow_on(node(f'pl_ls_l{s}{k}', ls, (0, 0, 1.85)), 1.0 + .1 * k)
            cyl(f'pl_ls_shade{s}{k}', .25, .5, (0, 0, -.25), PAPERG(), lg, 8)
    box('pl_aisle_mat', (3.2, 12.0, .02), (0, -3.5, ZF + .02), mat('PalMat', 0x8a2a24, 0, .9), rt)
    # ---------------- fly-through (26 s)
    E = 1.75
    flycam(rt, [(0, (0, -100, 9), (U + .03, 0, 0)), (4, (0, -78, 15.5), (U - .02, 0, 0)), (7, (0, -52, 6.5), (U - .04, 0, 0)),
                (10, (0, -30, 2.4), (U + .1, 0, 0)), (12.5, (0, -19, 3.6), (U + .06, 0, 0)), (14.5, (0, -12.5, ZF + E), (U + .04, 0, 0)),
                (16.5, (0, -8.4, ZF + E), (U + .05, 0, 0)), (19, (0, -3.0, ZF + E), (U + .95, 0, 0)), (22, (0, -.5, ZF + E), (U + .12, 0, 0)),
                (26, (0, 2.0, ZF + E), (U + .08, 0, 0))],
           DOORS, (14.0, 15.6))
    finish(3.0)
palace.keep_origin = True

def lantern_alone(rt): cheongsa_lantern_prop(rt)
ASSETS = {'ka_lm_palace': palace, 'ka_cheongsa_lantern': cheongsa_lantern_prop, 'ka_eojwa_throne': eojwa_throne,
          'ka_sun_moon_screen': sun_moon_screen, 'ka_bronze_cauldron': bronze_cauldron, 'ka_lattice_door': lattice_door,
          'ka_rank_stone': rank_stone}
if __name__ == '__main__': run(ASSETS)
