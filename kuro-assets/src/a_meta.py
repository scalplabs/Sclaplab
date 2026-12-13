"""Batch 9: philosophy metaphor props.  run: python3 a_meta.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from mathutils import noise as nz

TEAL, MAG = 0x15aba4, 0xdb078f
def M_gold(): return mat('Gold', 0xd4a73c, 1, .25)
def M_brass(): return mat('Brass', 0xc8a050, 1, .3)
def M_marble(): return mat('MarbleWhite', 0xffffff, 0, .45, tex='marble_white_col.jpg')
def M_dark(): return mat('DarkHole', 0x070707, 0, .9)

def displace(ob, fn):
    for v in ob.data.vertices: v.co = fn(v.co)
    ob.data.update()

# ------------------------------------------------------------ balance scale (clips tilt_left / tilt_right / balance)
def balance_scale(rt):
    B = M_brass(); W = M_walnut()
    box('base', (.36, .22, .05), (0, 0, .025), W, rt, bev=.01)
    lathe('foot', [(0, 0), (.09, 0), (.07, .03), (.03, .06), (0, .06)], (0, 0, .05), B, rt, 48)
    cyl('pillar', .016, .55, (0, 0, .1), B, rt, 24)
    sphere('finial', .025, (0, 0, .67), B, rt, 24, 12)
    beam = bpy.data.objects.new('beam', None); link(beam, rt); beam.location = (0, 0, .62)
    box('beam_bar', (.56, .018, .018), (0, 0, 0), B, beam, bev=.004)
    lathe('pointer', [(0, 0), (.008, 0), (0, -.09)], (0, -.012, 0), B, beam, 12)
    pans = []
    for s in (-1, 1):
        hp = bpy.data.objects.new(f'pan_{"lr"[s > 0]}', None); link(hp, beam); hp.location = (s * .27, 0, 0)
        sphere(f'hook{s}', .012, (0, 0, 0), B, hp, 12, 6)
        for k in range(3):
            a = k * 2 * math.pi / 3
            tube(f'chain{s}{k}', [Vector((0, 0, 0)), Vector((math.cos(a) * .085, math.sin(a) * .085, -.3))], .0025, B, hp, 6)
        lathe(f'pan{s}', [(0, 0), (.06, 0), (.1, .025), (.095, .025), (.055, .004), (0, .004)], (0, 0, -.32), B, hp, 48)
        pans.append(hp)
    def tilt(name, a, dur=1.2):
        clip(beam, name, 'rotation_euler', [(0, (0, 0, 0)), (dur, (0, a, 0))])
        for p in pans: clip(p, name, 'rotation_euler', [(0, (0, 0, 0)), (dur, (0, -a, 0))])
    tilt('tilt_left', .28); tilt('tilt_right', -.28)
    clip(beam, 'balance', 'rotation_euler', [(0, (0, .25, 0)), (.8, (0, -.12, 0)), (1.6, (0, .06, 0)), (2.4, (0, 0, 0))])
    for p in pans: clip(p, 'balance', 'rotation_euler', [(0, (0, -.25, 0)), (.8, (0, .12, 0)), (1.6, (0, -.06, 0)), (2.4, (0, 0, 0))])

# ------------------------------------------------------------ 1-2-3 podium
def step_blocks(rt):
    cols = {1: 0xd4a73c, 2: 0xb8bcc2, 3: 0xb87333}
    for rank, x, h in ((2, -.62, .7), (1, 0, 1.0), (3, .62, .5)):
        box(f'block{rank}', (.6, .6, h), (x, 0, h / 2), mat(f'Podium{rank}', 0xf3f3f1, 0, .4), rt, bev=.01)
        t = text(f'num{rank}', str(rank), .36, (x, -.302, h / 2 - .14), mat(f'Rank{rank}', cols[rank], 1, .3), rt, depth=.01)
        box(f'stripe{rank}', (.602, .602, .04), (x, 0, h - .06), mat(f'Rank{rank}', cols[rank], 1, .3), rt)

# ------------------------------------------------------------ chess
def piece(kind, loc, m, parent, s=1.0):
    P = {'pawn': [(0, 0), (.16, 0), (.16, .04), (.12, .07), (.06, .12), (.045, .3), (.09, .33), (.05, .36), (.09, .42), (.08, .48), (.03, .52), (0, .53)],
         'rook': [(0, 0), (.18, 0), (.18, .05), (.13, .09), (.1, .45), (.14, .5), (.14, .62), (0, .62)],
         'bishop': [(0, 0), (.17, 0), (.17, .05), (.12, .09), (.06, .4), (.11, .44), (.06, .48), (.09, .6), (.06, .7), (.02, .74), (.03, .77), (0, .78)],
         'queen': [(0, 0), (.19, 0), (.19, .05), (.13, .1), (.07, .55), (.13, .6), (.08, .64), (.13, .82), (.09, .86), (.03, .88), (.035, .92), (0, .93)],
         'king': [(0, 0), (.2, 0), (.2, .05), (.14, .1), (.08, .6), (.14, .65), (.09, .69), (.12, .9), (.05, .93), (0, .93)],
         'knight': [(0, 0), (.18, 0), (.18, .05), (.13, .09), (.11, .2), (0, .2)]}
    ob = lathe(f'{kind}', [(r * s, z * s) for r, z in P[kind]], loc, m, parent, 48)
    if kind == 'rook':
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            box(f'merlon{k}', (.06 * s, .1 * s, .08 * s), (math.cos(a) * .11 * s, math.sin(a) * .11 * s, .62 * s + .04 * s), m, ob, rot=(0, 0, a))
    if kind == 'king':
        box('cross_v', (.04 * s, .04 * s, .2 * s), (0, 0, 1.0 * s), m, ob); box('cross_h', (.14 * s, .04 * s, .04 * s), (0, 0, 1.03 * s), m, ob)
    if kind == 'queen':
        for k in range(8):
            a = k * math.pi / 4
            sphere(f'crown{k}', .02 * s, (math.cos(a) * .1 * s, math.sin(a) * .1 * s, .86 * s), m, ob, 12, 6)
    if kind == 'knight':
        h = extrude_shape('head', [(p[0] * s, p[1] * s) for p in [(-.12, .18), (.1, .18), (.12, .38), (.1, .55), (.02, .7), (-.04, .72), (-.1, .66), (-.2, .56), (-.22, .48), (-.14, .45), (-.04, .48), (-.1, .3)]], .12 * s, m, ob, bev=.01 * s)
        h.location = (0, 0, 0); h.rotation_euler = (0, 0, 0)
    return ob

def chess_set(rt):
    sq = .07; B = M_walnut()
    box('board', (8 * sq + .06, 8 * sq + .06, .03), (0, 0, .015), B, rt, bev=.004)
    mb = MB()
    for i in range(8):
        for j in range(8): mb.box((sq, sq, .004), (-3.5 * sq + i * sq, -3.5 * sq + j * sq, .032), (i + j) % 2)
    mb.done('squares', [mat('SqDark', 0x5a3b26, 0, .35, coat=.4), mat('SqLight', 0xe9d8b4, 0, .35, coat=.4)], rt, uv=0)
    W = mat('PieceWhite', 0xf1ece0, 0, .3, coat=.6); K = mat('PieceBlack', 0x1c1a19, 0, .3, coat=.6)
    order = ['rook', 'knight', 'bishop', 'queen', 'king', 'bishop', 'knight', 'rook']
    s = .095
    for side, m, yb, yp in ((0, W, -3.5, -2.5), (1, K, 3.5, 2.5)):
        for i, kind in enumerate(order):
            p = piece(kind, (-3.5 * sq + i * sq, yb * sq, .034), m, rt, s); p.name = f'{"wb"[side]}_{kind}{i}'
            if kind == 'knight' and side == 1: p.rotation_euler = (0, 0, math.pi)
        for i in range(8):
            p = piece('pawn', (-3.5 * sq + i * sq, yp * sq, .034), m, rt, s); p.name = f'{"wb"[side]}_pawn{i}'
    # one pawn has a 'move' clip (two squares forward)
    pw = bpy.data.objects.get('w_pawn4')
    clip(pw, 'move', 'location', [(0, tuple(pw.location)), (.4, (pw.location.x, pw.location.y + sq, .1)), (.8, (pw.location.x, pw.location.y + 2 * sq, pw.location.z))])

def chess_king(rt):
    piece('king', (0, 0, 0), mat('PieceBlack', 0x1c1a19, 0, .3, coat=.6), rt, 1.0)

def dice(rt):
    W_ = mat('DiceWhite', 0xf6f4ef, 0, .25, coat=.6); D_ = mat('DicePip', 0x111111, 0, .5)
    pipmap = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
              5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    faces = {1: ((0, 0, 1), 0), 6: ((0, 0, -1), 0), 2: ((0, -1, 0), 0), 5: ((0, 1, 0), 0), 3: ((1, 0, 0), 0), 4: ((-1, 0, 0), 0)}
    for i, (x, rot) in enumerate(((-.03, (0, 0, .3)), (.035, (0, 0, -.5)))):
        d = bpy.data.objects.new(f'die{i}', None); link(d, rt); d.location = (x, -.01 * i, .0)
        sz = .05; c = box(f'die{i}_body', (sz, sz, sz), (0, 0, sz / 2), W_, d, bev=.008, seg=4)
        for n, (nrm, _) in faces.items():
            nv = Vector(nrm)
            u = Vector((1, 0, 0)) if abs(nv.x) < .5 else Vector((0, 1, 0)); v = nv.cross(u)
            for (a, b) in pipmap[n]:
                p = nv * (sz / 2 + .0005) + u * a * .013 + v * b * .013 + Vector((0, 0, sz / 2))
                sphere(f'die{i}_pip{n}{a}{b}', .0055, p, D_, d, 12, 6, tuple(.22 if abs(c) > .5 else 1 for c in nv))
        d.rotation_euler = rot
        k = [(0, (0, 0, rot[2]))]
        for t in range(1, 7): k.append((t * .15, (t * 1.3 * (1 + i * .2), t * .9, rot[2] + t * .4)))
        k.append((1.2, (math.pi * 2 * (2 + i), math.pi * 2, rot[2] + 2.0)))
        clip(d, 'roll', 'rotation_euler', k)
        rest(1.2)
        clip(d, 'roll', 'location', [(0, (x - .3, 0, .2)), (.3, (x - .2, 0, 0)), (.5, (x - .12, 0, .06)), (.8, (x - .03, 0, 0)), (1.2, (x, -.01 * i, 0))])

def puzzle_piece(rt):
    L, T_, rk = 1.0, .15, .17
    m = mat('PuzzleTeal', TEAL, 0, .4)
    p = box('piece', (L, L, T_), (0, 0, T_ / 2), m, rt)
    adds = [cyl('k1', rk, T_, (L / 2 + rk * .75, 0, 0), m, rt, 48), cyl('k2', rk, T_, (0, L / 2 + rk * .75, 0), m, rt, 48)]
    subs = [cyl('h1', rk + .005, T_ + .1, (-L / 2 + rk * .75, 0, -.05), m, rt, 48), cyl('h2', rk + .005, T_ + .1, (0, -L / 2 + rk * .75, -.05), m, rt, 48)]
    for c in adds: c.scale = (1, 1, 1)
    boolean(p, adds, 'UNION'); boolean(p, subs, 'DIFFERENCE')
    bevel(p, .012, 2); shade(p, True, 40)
    p.rotation_euler = (math.radians(-60), 0, .3)

def maze(rt):
    N = 9; c = .2
    rnd = random.Random(11)
    walls = {(x, y, d): True for x in range(N) for y in range(N) for d in 'ES'}
    seen = set(); st = [(0, 0)]; seen.add((0, 0))
    while st:
        x, y = st[-1]
        nb = [(x + dx, y + dy, dx, dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < N and 0 <= y + dy < N and (x + dx, y + dy) not in seen]
        if not nb: st.pop(); continue
        nx_, ny_, dx, dy = rnd.choice(nb)
        if dx == 1: walls[(x, y, 'E')] = False
        if dx == -1: walls[(nx_, ny_, 'E')] = False
        if dy == 1: walls[(x, y, 'S')] = False
        if dy == -1: walls[(nx_, ny_, 'S')] = False
        seen.add((nx_, ny_)); st.append((nx_, ny_))
    mb = MB(); h = .14; t = .03
    o = -N * c / 2
    mb.box((N * c + .1, N * c + .1, .04), (0, 0, .02), 1)
    for x in range(N):
        for y in range(N):
            if walls[(x, y, 'E')] and x < N - 1: mb.box((t, c + t, h), (o + (x + 1) * c, o + (y + .5) * c, .04 + h / 2), 0)
            if walls[(x, y, 'S')] and y < N - 1: mb.box((c + t, t, h), (o + (x + .5) * c, o + (y + 1) * c, .04 + h / 2), 0)
    for k in range(N):
        if k != 0: mb.box((c + t, t, h), (o + (k + .5) * c, o, .04 + h / 2), 0)
        if k != N - 1: mb.box((c + t, t, h), (o + (k + .5) * c, -o, .04 + h / 2), 0)
        mb.box((t, c + t, h), (o, o + (k + .5) * c, .04 + h / 2), 0); mb.box((t, c + t, h), (-o, o + (k + .5) * c, .04 + h / 2), 0)
    mb.done('maze', [mat('Hedge', 0x3f7a3a, 0, .8), mat('MazeFloor', 0xd8c9a3, 0, .9)], rt, uv=.4)
    sphere('goal', .05, (-o - c / 2, -o - c / 2, .1), mat('GoalMag', MAG, 0, .3, emit=MAG, emit_s=1), rt, 24, 12)
    sphere('start', .04, (o + c / 2, o + c / 2, .08), mat('StartTeal', TEAL, 0, .3), rt, 24, 12)

def mask(name, loc, m, parent, smile=1, rz=0.0):
    pv = bpy.data.objects.new(name, None); link(pv, parent); pv.location = loc; pv.rotation_euler = (0, 0, rz)
    f = sphere(name + '_face', .1, (0, 0, 0), m, pv, 48, 24, (1, .45, 1.25))
    displace(f, lambda co: Vector((co.x, min(co.y, -.005) + (.0 if co.y < 0 else 0), co.z)) if co.y > -.005 else co)
    for s in (-1, 1):
        e = sphere(f'{name}_eye{s}', .026, (s * .042, -.04, .04 - (.006 if smile < 0 else 0)), M_dark(), pv, 24, 12, (1, .3, .6 if smile > 0 else .7))
        e.rotation_euler = (0, s * smile * .3, 0)
        tube(f'{name}_brow{s}', [Vector((s * .02, -.045, .08 + (0 if smile > 0 else -.01))), Vector((s * .06, -.04, .08 + (.012 if smile > 0 else .022) * (1 if smile > 0 else -1) * -1))], .005, m, pv, 8)
    pts = [Vector((x, -.045, -.055 - smile * .03 * (1 - (x / .05) ** 2))) for x in [i / 10 * .1 - .05 for i in range(11)]]
    tube(f'{name}_mouth', pts, .009, M_dark(), pv, 8)
    lathe(f'{name}_nose', [(0, 0), (.012, 0), (0, .04)], (0, -.045, -.01), m, pv, 16)
    return pv

def theater_masks(rt):
    mask('comedy', (-.06, 0, .15), M_gold(), rt, 1, .25)
    mask('tragedy', (.08, .04, .14), mat('Silver', 0xc9cdd2, 1, .25), rt, -1, -.3).rotation_euler = (0, -.25, -.3)
    tube('ribbon', bezier_pts([Vector((-.13, .02, .17)), Vector((-.05, .15, .3)), Vector((.1, .2, .05)), Vector((.16, .06, .2))], 24), .006, mat('RibbonRed', 0xb3122a, 0, .6), rt, 8)

def crown(rt):
    G = M_gold()
    bm = bmesh.new(); n = 64; R = .12; vs_b = []; vs_t = []
    for k in range(n):
        a = k / n * 2 * math.pi
        zt = .09 + .07 * max(0, math.cos(a * 8)) ** 3
        vs_b.append(bm.verts.new((math.cos(a) * R, math.sin(a) * R, 0)))
        vs_t.append(bm.verts.new((math.cos(a) * R * 1.05, math.sin(a) * R * 1.05, zt)))
    for k in range(n):
        j = (k + 1) % n; bm.faces.new([vs_b[k], vs_b[j], vs_t[j], vs_t[k]])
    c = from_bm('band', bm, G, rt); solidify(c, .008, -1); shade(c, True, 50)
    torus('rim', R + .004, .01, (0, 0, .01), G, rt, 64, 12)
    gems = [mat('Ruby', 0xc0102a, 0, .05, coat=1), mat('Sapphire', 0x1840b0, 0, .05, coat=1), mat('Emerald', 0x109050, 0, .05, coat=1)]
    for k in range(8):
        a = k * math.pi / 4
        sphere(f'gem{k}', .013, (math.cos(a) * (R + .007), math.sin(a) * (R + .007), .05), gems[k % 3], rt, 16, 8, (1, 1, 1.2))
        sphere(f'tip{k}', .011, (math.cos(a) * R * 1.05, math.sin(a) * R * 1.05, .165), G, rt, 12, 6)
    sphere('velvet', .11, (0, 0, .04), mat('CrownVelvet', 0x7a1028, 0, .8), rt, 32, 16, (1, 1, .9))

def chain(rt):
    S = mat('ChainSteel', 0x8c9196, 1, .35)
    n = 7
    for k in range(n):
        x = (k - n // 2) * .085
        if k == n // 2:
            for s in (-1, 1):
                half = bpy.data.objects.new(f'broken_half{s}', None); link(half, rt); half.location = (x, 0, .05)
                torus(f'broken{s}', .045, .011, (0, 0, 0), S, half, 32, 10, rot=(0, 0, 0), arc=math.pi * .8, a0=(0 if s > 0 else math.pi) + math.pi * .1)
                half.scale = (1.0, .6, 1)
                clip(half, 'break', 'location', [(0, (x, 0, .05)), (.15, (x, 0, .05)), (.6, (x + s * .06, 0, .05 + .03))])
                clip(half, 'break', 'rotation_euler', [(0, (0, 0, 0)), (.15, (0, 0, 0)), (.6, (0, s * .6, s * .3))])
        else:
            l = torus(f'link{k}', .045, .011, (x, 0, .05), S, rt, 32, 10, rot=(math.pi / 2 if k % 2 else 0, 0, 0))
            l.scale = (1.0, .6 if k % 2 == 0 else 1, .6 if k % 2 else 1)

def key_lock(rt):
    B = M_brass(); S = mat('ChainSteel', 0x8c9196, 1, .35)
    box('lock_body', (.12, .05, .11), (0, 0, .055), B, rt, bev=.012, seg=3)
    cyl('keyhole_round', .009, .004, (0, -.026, .065), M_dark(), rt, 16, rot=(math.pi / 2, 0, 0))
    box('keyhole_slot', (.006, .004, .025), (0, -.026, .048), M_dark(), rt)
    sh = bpy.data.objects.new('shackle', None); link(sh, rt); sh.location = (.035, 0, .11)
    pts = [Vector((0, 0, -.01)), Vector((0, 0, .05))] + [Vector((-.035 + math.cos(a) * .035, 0, .05 + math.sin(a) * .035)) for a in [i / 12 * math.pi for i in range(1, 12)]] + [Vector((-.07, 0, .05)), Vector((-.07, 0, .0))]
    tube('shackle_bar', pts, .009, S, sh, 12)
    clip(sh, 'unlock', 'location', [(0, (.035, 0, .11)), (.4, (.035, 0, .135))])
    clip(sh, 'unlock', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (.9, (0, 0, -math.pi / 2))])
    k = bpy.data.objects.new('key', None); link(k, rt); k.location = (.16, -.02, .005)
    torus('key_bow', .022, .006, (0, 0, 0), B, k, 32, 8, rot=(math.pi / 2, 0, 0))
    cyl('key_shaft', .005, .08, (.022, 0, 0), B, k, 12, rot=(0, math.pi / 2, 0))
    for i, h in enumerate((.012, .008, .014)): box(f'key_bit{i}', (.007, .004, h), (.07 + i * .009, 0, -h / 2), B, k)
    k.rotation_euler = (math.pi / 2, 0, .4)

def compass(rt):
    B = M_brass()
    cyl('case', .07, .02, (0, 0, 0), B, rt, 64, bev=.004)
    torus('bezel', .07, .006, (0, 0, .02), B, rt, 64, 10)
    cyl('dial', .064, .002, (0, 0, .016), mat('DialPaper', 0xf1e6cc, 0, .6, tex='paper_old_col.jpg'), rt, 64)
    for k in range(16):
        a = k * math.pi / 8
        box(f'tick{k}', (.002, .01 if k % 4 else .016, .0005), (math.cos(a) * .055, math.sin(a) * .055, .0185), M_dark(), rt, rot=(0, 0, a + math.pi / 2))
    for i, (ch, a) in enumerate((('N', 90), ('E', 0), ('S', 270), ('W', 180))):
        t = text(f'letter_{ch}', ch, .012, (math.cos(math.radians(a)) * .042, math.sin(math.radians(a)) * .042, .019), M_dark(), rt, depth=.0005, rot=(0, 0, math.radians(a - 90)))
    nd = bpy.data.objects.new('needle', None); link(nd, rt); nd.location = (0, 0, .021)
    extrude_shape('needle_n', [(-.006, 0), (.006, 0), (0, .05)], .002, mat('NeedleRed', 0xc0202a, .3, .3), nd).rotation_euler = (math.pi / 2, 0, 0)
    extrude_shape('needle_s', [(-.006, 0), (0, -.05), (.006, 0)], .002, mat('NeedleWhite', 0xeeeeee, .3, .3), nd).rotation_euler = (math.pi / 2, 0, 0)
    cyl('needle_pin', .004, .006, (0, 0, .0), B, nd, 16)
    cyl('glass', .066, .001, (0, 0, .026), mat('CompassGlass', 0xffffff, 0, .02, transm=1, ior=1.5), rt, 64)
    torus('ring', .012, .003, (0, .08, .01), B, rt, 24, 8, rot=(math.pi / 2, 0, 0))
    clip(nd, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 4)), (.9, (0, 0, 5.8)), (1.3, (0, 0, 6.6)), (1.7, (0, 0, 6.1)), (2.2, (0, 0, 2 * math.pi))])

def scroll(rt):
    P = mat('Parchment', 0xffffff, 0, .8, tex='paper_old_col.jpg', double=True); W = M_walnut()
    for nm, z in (('roller_top', .5), ('roller_bottom', .0)):
        r = bpy.data.objects.new(nm, None); link(r, rt); r.location = (0, 0, z + .02)
        cyl(nm + '_rod', .012, .38, (-.19, 0, 0), W, r, 24, rot=(0, math.pi / 2, 0))
        for s in (-1, 1): sphere(f'{nm}_knob{s}', .018, (s * .2, 0, 0), W, r, 16, 8)
        cyl(nm + '_paper', .02, .3, (-.15, 0, 0), P, r, 24, rot=(0, math.pi / 2, 0))
    sh = bpy.data.objects.new('sheet', None); link(sh, rt); sh.location = (0, 0, .52)
    s = mesh_obj('sheet_mesh', [(-.15, 0, 0), (.15, 0, 0), (.15, 0, -.5), (-.15, 0, -.5)], [(0, 1, 2, 3)], mat('ScrollPage', 0xffffff, 0, .8, tex='page_text_col.jpg', double=True), sh)
    uv_plane(s, 'y')
    rb = bpy.data.objects['roller_bottom']
    clip(sh, 'unroll', 'scale', [(0, (1, 1, .02)), (1.5, (1, 1, 1))])
    clip(rb, 'unroll', 'location', [(0, (0, 0, .51)), (1.5, (0, 0, .02))])
    clip(rb, 'unroll', 'rotation_euler', [(0, (0, 0, 0)), (1.5, (-12, 0, 0))])
    rest(1.5)

def bird_cage(rt):
    B = M_brass()
    cyl('base', .2, .04, (0, 0, 0), M_walnut(), rt, 48, bev=.005)
    torus('ring_bottom', .18, .006, (0, 0, .06), B, rt, 48, 8)
    torus('ring_mid', .18, .005, (0, 0, .3), B, rt, 48, 8)
    n = 24
    for k in range(n):
        a = k / n * 2 * math.pi
        if 0 < (a - math.pi * 1.5) % (2 * math.pi) < .5 or (a - math.pi * 1.5) % (2 * math.pi) > 2 * math.pi - .05: continue
        pts = [Vector((math.cos(a) * .18, math.sin(a) * .18, .04))] + [Vector((math.cos(a) * .18 * math.cos(t), math.sin(a) * .18 * math.cos(t), .45 + .18 * math.sin(t))) for t in [i / 8 * math.pi / 2 for i in range(9)]]
        tube(f'bar{k}', pts, .003, B, rt, 6)
    torus('hook', .03, .005, (0, 0, .66), B, rt, 24, 8, rot=(math.pi / 2, 0, 0))
    cyl('perch', .005, .3, (-.15, 0, .2), M_walnut(), rt, 12, rot=(0, math.pi / 2, 0))
    d = bpy.data.objects.new('door', None); link(d, rt); d.location = (-.06, -.18, .06)
    for i in range(5): cyl(f'door_bar{i}', .003, .2, (i * .03, 0, 0), B, d, 6)
    for z in (0, .2): cyl(f'door_rail{z}', .003, .12, (0, 0, z), B, d, 6, rot=(0, math.pi / 2, 0))
    clip(d, 'open', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (0, 0, -math.radians(110)))])

def skull(rt):
    bone = mat('Bone', 0xe9e1cc, 0, .6)
    cr = sphere('skull', .076, (0, .025, .125), bone, rt, 64, 32, (.82, 1.0, .9))
    parts = [sphere('face', .062, (0, -.025, .085), bone, rt, 48, 24, (.92, .9, .9))]
    for s in (-1, 1): parts.append(sphere(f'cheek{s}', .024, (s * .046, -.05, .066), bone, rt, 24, 12, (.85, 1, .7)))
    boolean(cr, parts, 'UNION')
    cuts = [sphere(f'socket{s}', .023, (s * .029, -.088, .09), bone, rt, 24, 12, (1, .9, .9)) for s in (-1, 1)]
    nose = extrude_shape('nose_cut', [(-.011, 0), (.011, 0), (0, .028)], .06, bone, rt); nose.location = (0, -.07, .05)
    cuts.append(nose)
    for s in (-1, 1): cuts.append(sphere(f'tempcut{s}', .03, (s * .078, -.02, .09), bone, rt, 24, 12, (.6, 1, .8)))
    boolean(cr, cuts, 'DIFFERENCE'); shade(cr, True, 60)
    for s in (-1, 1): sphere(f'socket_dark{s}', .018, (s * .029, -.058, .09), M_dark(), rt, 16, 8)
    j = bpy.data.objects.new('jaw', None); link(j, rt); j.location = (0, -.01, .045)
    sphere('jaw_bone', .048, (0, -.032, -.012), bone, j, 32, 16, (.95, .95, .45))
    for k in range(8):
        box(f'tooth_u{k}', (.007, .006, .011), (-.0245 + k * .007, -.083, .036), bone, rt, bev=.0015)
        box(f'tooth_l{k}', (.007, .006, .01), (-.0245 + k * .007, -.072, .0), bone, j, bev=.0015)
    clip(j, 'talk', 'rotation_euler', [(0, (0, 0, 0)), (.15, (.25, 0, 0)), (.3, (0, 0, 0)), (.45, (.18, 0, 0)), (.6, (0, 0, 0))])

def bust_classical(rt):
    Mm = M_marble()
    box('plinth', (.3, .3, .2), (0, 0, .1), Mm, rt, bev=.01)
    lathe('socle', [(0, 0), (.1, 0), (.08, .03), (.05, .06), (.06, .08), (0, .08)], (0, 0, .2), Mm, rt, 48)
    sphere('chest', .16, (0, .0, .37), Mm, rt, 64, 32, (1.25, .55, .62))
    cyl('neck', .05, .12, (0, 0, .42), Mm, rt, 32, r2=.045)
    h = sphere('head', .09, (0, -.01, .6), Mm, rt, 48, 24, (.85, 1.0, 1.15))
    sphere('jaw', .06, (0, -.045, .54), Mm, rt, 32, 16, (1, 1, 1.1))
    lathe('nose', [(0, 0), (.015, 0), (0, .04)], (0, -.095, .6), Mm, rt, 16).rotation_euler = (math.radians(-80), 0, 0)
    for s in (-1, 1):
        sphere(f'eye{s}', .012, (s * .03, -.085, .63), Mm, rt, 12, 6, (1, .6, .7))
        sphere(f'ear{s}', .02, (s * .078, 0, .6), Mm, rt, 12, 8, (.4, .8, 1.2))
    rnd = random.Random(8)
    for k in range(40):
        a = rnd.uniform(0, 2 * math.pi); e = rnd.uniform(.0, 1.2)
        x = math.cos(a) * math.cos(e) * .08; y = math.sin(a) * math.cos(e) * .09 + .005; z = .63 + math.sin(e) * .1
        if y < -.06 and z < .7: continue
        sphere(f'curl{k}', .022, (x, y, z), Mm, rt, 12, 8)
    for k in range(14):
        a = k / 14 * math.pi * 1.2 - .1
        sphere(f'beard{k}', .018, (math.cos(a + math.pi) * .05, -.06 - math.sin(a) * .02, .52 + (k % 3) * .012), Mm, rt, 12, 8)

def laurel_wreath(rt):
    G = mat('LaurelGreen', 0x4f7a32, 0, .5, coat=.2, double=True)
    R = .14
    arc = [Vector((math.cos(a) * R, math.sin(a) * R, 0)) for a in [math.pi * (.62 + k / 40 * 1.76) for k in range(41)]]
    tube('stem', arc, .004, mat('LaurelStem', 0x6b5a2a, 0, .6), rt, 6)
    for k, p in enumerate(arc[1:-1]):
        a = math.atan2(p.y, p.x)
        for s in (-1, 1):
            l = sphere(f'leaf{k}{s}', .02, (p.x + math.cos(a) * s * .012, p.y + math.sin(a) * s * .012, .003), G, rt, 12, 6, (1, .4, .12))
            l.rotation_euler = (0, s * .4, a + math.pi / 2 + s * .7)
    for s in (-1, 1):
        sphere(f'berry{s}', .008, (s * .03, -R, .005), mat('Berry', 0x2c1a3a, 0, .3), rt, 12, 6)

def diogenes_barrel(rt):
    W = mat('BarrelWood', 0xffffff, 0, .7, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.6)
    I = mat('BarrelIron', 0x2e2b28, .7, .5)
    pv = bpy.data.objects.new('barrel', None); link(pv, rt); pv.location = (0, 0, .5); pv.rotation_euler = (0, math.pi / 2, 0)
    prof = [(.42 + .08 * math.sin(math.pi * t), t * 1.2 - .6) for t in [k / 16 for k in range(17)]]
    b = lathe('body', [(0, -.6)] + prof + [(0, .6)], (0, 0, 0), W, pv, 32, smooth=False)
    displace(b, lambda co: co)
    b2 = lathe('open_end', [(.4, .59), (.0, .59)], (0, 0, 0), M_dark(), pv, 32)
    for z in (-.5, -.2, .2, .5):
        r = .42 + .08 * math.sin(math.pi * (z + .6) / 1.2) + .005
        cyl(f'hoop{z}', r, .04, (0, 0, z - .02), I, pv, 48, cap=False)
    straw = MB(); rnd = random.Random(2)
    for k in range(30): straw.box((.004, .25, .004), (rnd.uniform(-.3, .3), rnd.uniform(-.6, -.3), rnd.uniform(.02, .1)), 0, rz=rnd.uniform(-.8, .8))
    straw.done('straw', [mat('Straw', 0xd7b55c, 0, .8)], rt, uv=0)

def amphora(rt):
    T_ = mat('AmphoraClay', 0xc4693a, 0, .7); K = mat('AmphoraBlack', 0x1b1612, 0, .5)
    prof = [(0, 0), (.06, 0), (.05, .04), (.09, .1), (.16, .25), (.19, .4), (.18, .52), (.12, .62), (.06, .68), (.05, .78), (.075, .8), (.075, .82), (.04, .82)]
    lathe('body', prof, (0, 0, 0), T_, rt, 64, close_top=False)
    lathe('band', [(.192, .38), (.19, .5)], (0, 0, 0), K, rt, 64, close_top=False, close_bot=False)
    lathe('band2', [(.1, .14), (.13, .19)], (0, 0, 0), K, rt, 64, close_top=False, close_bot=False)
    for s in (-1, 1):
        tube(f'handle{s}', bezier_pts([Vector((s * .06, 0, .76)), Vector((s * .17, 0, .8)), Vector((s * .2, 0, .7)), Vector((s * .15, 0, .58))], 16), .014, T_, rt, 10)

def light_bulb(rt):
    G = mat('BulbGlass', 0xfffbe8, 0, .05, alpha=.35, emit=0xffe6a0, emit_s=1.5)
    lathe('glass', [(0, .0), (.03, 0), (.035, .03), (.06, .07), (.065, .11), (.05, .15), (0, .165)], (0, 0, .07), G, rt, 48)
    lathe('screw', [(0, 0), (.022, 0), (.026, .01)] + [(.03 if k % 2 else .027, .01 + k * .008) for k in range(8)] + [(0, .074)], (0, 0, 0), mat('BulbBase', 0xb8bcc2, 1, .3), rt, 48)
    tube('filament', [Vector((-.012, 0, .1)), Vector((-.012, 0, .14)), Vector((-.004, 0, .15)), Vector((.004, 0, .14)), Vector((.012, 0, .15)), Vector((.012, 0, .1))], .0015, mat('Filament', 0xffd27a, 0, .3, emit=0xffb040, emit_s=12), rt, 6)
    halo = sphere('halo', .1, (0, 0, .16), mat('Halo', 0xffe9a8, 0, .5, alpha=.18, emit=0xffe9a8, emit_s=1), rt, 32, 16)
    clip(halo, 'glow', 'scale', [(0, (.6, .6, .6)), (.5, (1.15, 1.15, 1.15)), (1.0, (.9, .9, .9))])
    for k in range(8):
        a = k * math.pi / 4
        r = box(f'ray{k}', (.006, .006, .05), (math.cos(a) * .17, 0, .16 + math.sin(a) * .17), mat('Ray', 0xffd84a, 0, .4, emit=0xffd84a, emit_s=2), rt, rot=(0, -a + math.pi / 2, 0))
        clip(r, 'glow', 'scale', [(0, (0, 0, 0)), (.5, (1, 1, 1.3)), (1.0, (1, 1, 1))])
    rest(1.0)

def brain(rt):
    P = mat('BrainPink', 0xe8a0a8, 0, .45, coat=.4)
    for s in (-1, 1):
        h = sphere(f'hemi{s}', .1, (s * .052, 0, .1), P, rt, 96, 48, (.5, 1.0, .75))
        def f(co, s=s):
            n = nz.noise(co * 32 + Vector((s * 3, 0, 0)))
            g = abs(math.sin(co.y * 90 + 6 * nz.noise(co * 12)))
            return co * (1 + .06 * g + .03 * n)
        displace(h, f); shade(h, True, 80)
    sphere('cerebellum', .045, (0, .07, .045), P, rt, 32, 16, (1.5, .9, .6))
    cyl('stem', .02, .06, (0, .04, -.0), P, rt, 16)

def cave_plato(rt):
    R = mat('CaveRock', 0x8a7a68, 0, .95, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=1.5, double=True)
    bm = bmesh.new()
    nu, nv = 40, 16
    vs = []
    for i in range(nu + 1):
        a = math.pi * (i / nu)        # 0..pi: back half dome open toward -y
        row = []
        for j in range(nv + 1):
            e = (j / nv) * math.pi / 2
            p = Vector((math.cos(a) * math.cos(e) * 5, math.sin(a) * math.cos(e) * 4, math.sin(e) * 3.2))
            p += p.normalized() * .35 * nz.noise(p * .6)
            row.append(bm.verts.new(p))
        vs.append(row)
    for i in range(nu):
        for j in range(nv): bm.faces.new([vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]])
    c = from_bm('cave', bm, R, rt); shade(c, True, 60); solidify(c, .3, 1); uv_box(c, 2)
    fl = box('cave_floor', (10.4, 8.4, .2), (0, 1.8, -.1), mat('CaveFloor', 0x6a5f52, 0, .95, tex='sand_col.jpg'), rt); uv_box(fl, 2)
    box('parapet', (5.0, .3, .9), (0, -.4, .45), R, rt, bev=.06)
    fire = bpy.data.objects.new('fire', None); link(fire, rt); fire.location = (0, -1.6, 0)
    L = M_walnut()
    for k in range(5): cyl(f'log{k}', .06, .7, (0, 0, .06), L, fire, 12, rot=(math.pi / 2, 0, k * math.pi / 5))
    for k, (s, x) in enumerate(((1.0, 0), (.7, .12), (.6, -.12))):
        fl_ = lathe(f'flame{k}', [(0, 0), (.15 * s, .05), (.12 * s, .35 * s), (0, .75 * s)], (x, 0, .08), mat('Flame', 0xff8a2a, 0, .5, emit=0xff7a1a, emit_s=8, alpha=.85), fire, 24)
        clip(fl_, 'flicker', 'scale', [(0, (1, 1, 1)), (.2 + k * .05, (.9, .9, 1.2)), (.45, (1.1, 1.1, .85)), (.7, (1, 1, 1.1)), (.9, (1, 1, 1))])
    # the shadow figures painted on the back wall
    for k, x in enumerate((-1.5, -.5, .6, 1.5)):
        sh = mesh_obj(f'shadow{k}', [(-.35, 0, 0), (.35, 0, 0), (.25, 0, 1.0), (0, 0, 1.25), (-.25, 0, 1.0)], [(0, 1, 2, 3, 4)], mat('CaveShadow', 0x15110e, 0, 1, alpha=.7), rt)
        sh.location = (x, 3.6, 1.0)

ASSETS = {'ka_balance_scale': balance_scale, 'ka_step_blocks': step_blocks, 'ka_chess_set': chess_set, 'ka_chess_king': chess_king,
          'ka_dice': dice, 'ka_puzzle_piece': puzzle_piece, 'ka_maze': maze, 'ka_theater_masks': theater_masks, 'ka_crown': crown,
          'ka_chain': chain, 'ka_key_lock': key_lock, 'ka_compass': compass, 'ka_scroll': scroll, 'ka_bird_cage': bird_cage,
          'ka_skull': skull, 'ka_bust_classical': bust_classical, 'ka_laurel_wreath': laurel_wreath, 'ka_diogenes_barrel': diogenes_barrel,
          'ka_amphora': amphora, 'ka_light_bulb': light_bulb, 'ka_brain': brain, 'ka_cave_plato': cave_plato}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
