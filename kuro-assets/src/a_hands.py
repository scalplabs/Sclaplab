"""Batch 40: rigged hands & hand-held close-ups. One procedural 5-finger hand (forearm, hand, thumb1-3, index1-3, middle1-3,
ring1-3, pinky1-3 bones). The rest pose is built straight into the skeleton, so a hand made to hold a phone *is* holding it in the GLB.
Gesture clips on the free hands: fist, point, peace, thumbs_up, ok, grab, wave, count (1..5).  run: python3 a_hands.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from rig import armature, Skin, bone_clip, cyc
from mathutils import Vector, Matrix
from a_buildings import M_steel
from a_meta2 import M_glow, M_paper, M_brass

TEAL, MAG = 0x15aba4, 0xdb078f
FING = {  # base x, base z, segment lengths, radius, splay
    'index': (-.027, .092, (.044, .026, .021), .0092, -.07),
    'middle': (-.009, .095, (.049, .029, .023), .0096, -.02),
    'ring': (.010, .093, (.046, .027, .021), .0091, .03),
    'pinky': (.028, .086, (.036, .021, .018), .0080, .09),
}
THUMB = ((-.033, -.008, .022), (-.62, -.2, .74), (.040, .031, .026), .0108)

def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o

def hand(rt, name, side=1, curl=None, thumb=(.15, .1, .1), thumb_swing=0.0, skin=0xf1c3a0, glove=False, sleeve=None,
         loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, cuff=None):
    """side=1 right hand, -1 left. Palm faces -y, fingers point +z (armature space). curl: {finger: (a1, a2, a3)} rest curl."""
    curl = curl or {}
    S = lambda v: Vector((-side * v[0] * scale, v[1] * scale, v[2] * scale))
    bones = [('forearm', S((0, .004, -.24)), S((0, .004, 0)), None), ('hand', S((0, 0, 0)), S((0, 0, .085)), 'forearm')]
    chains = {}
    for f, (bx, bz, segs, r, splay) in FING.items():
        c = curl.get(f, (.08, .1, .06))
        p = Vector((bx, 0, bz)); d = Vector((math.sin(splay), 0, math.cos(splay))); ang = 0; pts = [p.copy()]
        for k, L in enumerate(segs):
            ang += c[k]
            dk = Matrix.Rotation(ang, 3, 'X') @ d
            p = p + dk * L; pts.append(p.copy())
        chains[f] = (pts, r)
        for k in range(3): bones.append((f'{f}{k + 1}', S(pts[k]), S(pts[k + 1]), 'hand' if k == 0 else f'{f}{k}'))
    tb, td, tsegs, tr = THUMB
    p = Vector(tb); d = Vector(td).normalized()
    if thumb_swing: d = (Matrix.Rotation(thumb_swing, 3, 'Z') @ d).normalized()
    ax = d.cross(Vector((.7, -.7, 0))).normalized(); ang = 0; pts = [p.copy()]
    for k, L in enumerate(tsegs):
        ang += thumb[k]
        p = p + (Matrix.Rotation(ang, 3, ax) @ d) * L; pts.append(p.copy())
    chains['thumb'] = (pts, tr)
    for k in range(3): bones.append((f'thumb{k + 1}', S(pts[k]), S(pts[k + 1]), 'hand' if k == 0 else f'thumb{k}'))
    arm = armature(f'{name}_rig', rt, bones)
    sk = Skin()
    col = 0xf7f7f2 if glove else skin
    m_skin = mat(f'Skin_{name}' if not glove else 'GloveWhite', col, 0, .55 if not glove else .7)
    m_nail = mat('Nail', 0xf7d9cf, 0, .25, coat=.5)
    m_sleeve = mat(f'Sleeve_{name}', sleeve if sleeve is not None else 0x2c3e50, 0, .8)
    mats = [m_skin, m_nail, m_sleeve]
    # palm: two overlapping flattened spheres + heel
    sk.sphere(S((0, 0, .052)), .046 * scale, 'hand', 0, (1.0, .38, 1.05), 28, 16)
    sk.sphere(S((.002, .003, .014)), .034 * scale, 'hand', 0, (1.08, .42, .7), 24, 12, blend=('forearm', lambda co: max(0, min(1, (-co.z / scale + .015) / .03))))
    sk.sphere(S((-.02, -.004, .03)), .019 * scale, 'hand', 0, (1, .62, 1.35), 18, 10)  # thenar pad
    sk.capsule(S((0, .004, -.2)), S((0, .002, -.005)), .026 * scale, .027 * scale, 'forearm', 0, 20, 10)
    for f, (pts, r) in chains.items():
        for k in range(3):
            rr = r * scale * (1 - .08 * k) * (1.25 if glove else 1)
            sk.capsule(S(pts[k]), S(pts[k + 1]), rr, rr * .94, f'{f}{k + 1}', 0, 14, 8)
        if not glove:
            a, b = pts[2], pts[3]; dn = (b - a).normalized(); c = a + (b - a) * .62
            # nail on the back (+y side of the finger)
            up = Vector((0, 1, 0)); up = (up - dn * up.dot(dn)).normalized()
            sk.sphere(S(c + up * r * .72), r * scale * .62, f'{f}3', 1, (1, .32, 1.15), 12, 6)
    if glove:
        for k in range(3):  # stitch lines on the back
            x = -.016 + k * .016
            sk.capsule(S((x, .019, .03)), S((x, .019, .075)), .0014 * scale, .0014 * scale, 'hand', 2, 6, 4)
        sk.lathe([(.034 * scale, 0), (.042 * scale, .005 * scale), (.045 * scale, .03 * scale), (.034 * scale, .036 * scale)], S((0, .003, -.05)), 'forearm', 0, 32, scale=(1, .9))
    if sleeve is not None:
        sk.lathe([(.04 * scale, 0), (.044 * scale, .01 * scale), (.045 * scale, .16 * scale), (.03 * scale, .17 * scale)], S((0, .004, -.25)), 'forearm', 2, 32, scale=(1, .92))
        if cuff is not None:
            sk.lathe([(.045 * scale, 0), (.047 * scale, .004 * scale), (.047 * scale, .03 * scale), (.044 * scale, .034 * scale)], S((0, .004, -.1)), 'forearm', 2, 32, scale=(1, .92))
    sk.done(f'{name}_mesh', mats, arm)
    arm.location = loc
    if isinstance(rot, Matrix): arm.rotation_euler = rot.to_euler()
    else: arm.rotation_euler = rot
    return arm

def bone_w(arm, b, tail=True):
    bpy.context.view_layer.update(); bb = arm.data.bones[b]
    return arm.matrix_world @ (bb.tail_local if tail else bb.head_local)

def min_z(rt):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = 1e9
    for o in rt.children_recursive:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); me = e.to_mesh()
        for v in me.vertices: m = min(m, (e.matrix_world @ v.co).z)
        e.to_mesh_clear()
    return m

def Rx(a): return Matrix.Rotation(a, 3, 'X')
def Ry(a): return Matrix.Rotation(a, 3, 'Y')
def Rz(a): return Matrix.Rotation(a, 3, 'Z')

def attach(ob, arm, bone):
    """parent an object to a bone keeping its current world transform"""
    bpy.context.view_layer.update(); mw = ob.matrix_world.copy()
    ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
    bpy.context.view_layer.update(); ob.matrix_world = mw

POSES = {  # finger -> curl (x rotation per joint); thumb -> (x1, x2, x3, z-swing)
    'open':   dict(index=(0, 0, 0), middle=(0, 0, 0), ring=(0, 0, 0), pinky=(0, 0, 0), thumb=(0, 0, 0, 0)),
    'fist':   dict(index=(1.45, 1.6, 1.0), middle=(1.5, 1.6, 1.0), ring=(1.5, 1.6, 1.0), pinky=(1.5, 1.6, 1.0), thumb=(.7, .5, .3, .5)),
    'point':  dict(index=(0, 0, 0), middle=(1.5, 1.6, 1.0), ring=(1.5, 1.6, 1.0), pinky=(1.5, 1.6, 1.0), thumb=(.7, .5, .3, .5)),
    'peace':  dict(index=(0, 0, 0), middle=(0, 0, 0), ring=(1.5, 1.6, 1.0), pinky=(1.5, 1.6, 1.0), thumb=(.8, .5, .3, .6)),
    'thumbs_up': dict(index=(1.45, 1.6, 1.0), middle=(1.5, 1.6, 1.0), ring=(1.5, 1.6, 1.0), pinky=(1.5, 1.6, 1.0), thumb=(-.2, -.1, 0, -.3)),
    'ok':     dict(index=(.75, .95, .55), middle=(.15, .1, .05), ring=(.25, .15, .1), pinky=(.35, .2, .1), thumb=(.55, .35, .2, .45)),
    'grab':   dict(index=(.8, .9, .5), middle=(.85, .9, .5), ring=(.85, .9, .5), pinky=(.85, .9, .5), thumb=(.4, .3, .2, .3)),
}
SPLAY = {'peace': {'index': -.18, 'middle': .18}}

def gesture_clips(arm, side, rest):
    """rest: the curl dict the skeleton was built with; clips key deltas from it"""
    def keyset(pose_name):
        p = POSES[pose_name]; out = {}
        for f in ('index', 'middle', 'ring', 'pinky'):
            r = rest.get(f, (.08, .1, .06))
            for k in range(3):
                z = SPLAY.get(pose_name, {}).get(f, 0) * side if k == 0 else 0
                out[f'{f}{k + 1}'] = (p[f][k] - r[k], 0, z)
        t = p['thumb']
        for k in range(3): out[f'thumb{k + 1}'] = (t[k], 0, (t[3] * side if k == 0 else 0))
        return out
    for g in ('fist', 'point', 'peace', 'thumbs_up', 'ok', 'grab'):
        ks = keyset(g); rot = {}
        for b, v in ks.items(): rot[b] = [(0, (0, 0, 0)), (.3, v), (1.2, v)]
        if g == 'thumbs_up': rot['hand'] = [(0, (0, 0, 0)), (.3, (0, 0, side * 1.45)), (1.2, (0, 0, side * 1.45))]
        bone_clip(arm, g, rot=rot, dur=1.2, cyclic=False)
    bone_clip(arm, 'wave', rot={'hand': cyc(1.0, [(0, 0, .35), (0, 0, -.35)]), 'forearm': cyc(1.0, [(0, 0, -.08), (0, 0, .08)])}, dur=1.0)
    # count: start from a fist, raise index, middle, ring, pinky, thumb one per half second
    fist = keyset('fist'); rot = {}
    order = ['index', 'middle', 'ring', 'pinky', 'thumb']
    for i, f in enumerate(order):
        t0 = .4 + i * .5
        for k in range(3):
            b = f'{f}{k + 1}'; v = fist[b]
            openv = (0, 0, 0) if f == 'thumb' else (-rest.get(f, (.08, .1, .06))[k], 0, 0)
            if f == 'thumb' and k == 0: openv = (-.2, 0, side * .35)
            rot[b] = [(0, v), (t0, v), (t0 + .2, openv), (3.0, openv)]
    bone_clip(arm, 'count', rot=rot, dur=3.0, cyclic=False)

RELAX = dict(index=(.12, .15, .08), middle=(.15, .18, .1), ring=(.2, .22, .12), pinky=(.25, .25, .14))

# ------------------------------------------------------------ free hands
def hand_r(rt):
    a = hand(rt, 'hand_r', 1, RELAX, sleeve=0x2c3e50, cuff=True, loc=(0, 0, .24)); gesture_clips(a, 1, RELAX)
def hand_l(rt):
    a = hand(rt, 'hand_l', -1, RELAX, sleeve=0x2c3e50, cuff=True, loc=(0, 0, .24)); gesture_clips(a, -1, RELAX)
def glove_r(rt):
    a = hand(rt, 'glove_r', 1, RELAX, glove=True, loc=(0, 0, .24), scale=1.15); gesture_clips(a, 1, RELAX)
def pointer_sleeve(rt):
    """a big pointing hand in a suit sleeve that pokes in from the side of frame ('poke')"""
    c = dict(index=(0, 0, 0), middle=(1.5, 1.6, 1.0), ring=(1.5, 1.6, 1.0), pinky=(1.5, 1.6, 1.0))
    a = hand(rt, 'pointer', 1, c, thumb=(.7, .5, .3), thumb_swing=.5, sleeve=0x22262e, cuff=True, scale=4.0, loc=(1.0, 0, .55), rot=(0, -math.pi / 2, 0))
    clip(a, 'poke', 'location', [(0, (1.6, 0, .55)), (.35, (.9, 0, .55)), (.5, (1.0, 0, .55)), (.65, (.92, 0, .55)), (1.2, (1.0, 0, .55))])
    bone_clip(a, 'wag', rot={'hand': cyc(.6, [(0, 0, .25), (0, 0, -.25)])}, dur=.6)
    rest(1.2)
pointer_sleeve.keep_origin = True

# ------------------------------------------------------------ hand holding a phone, thumb scrolling ('scroll')
def hand_phone(rt):
    c = dict(index=(1.05, .9, .5), middle=(1.15, .9, .5), ring=(1.2, .9, .5), pinky=(1.25, .9, .5))
    a = hand(rt, 'phone_hand', 1, c, thumb=(.25, .15, .2), thumb_swing=.15, sleeve=0xd8d2c6, loc=(0, 0, .25))
    ph = node('phone', rt, (-.008, -.04, .345))
    box('phone_body', (.072, .008, .152), (0, 0, 0), mat('PhoneBody', 0x1b1d21, .6, .3), ph, bev=.008, seg=3)
    box('phone_screen', (.066, .002, .144), (0, -.0045, 0), mat('PhoneScreen', 0x0d0f12, 0, .1), ph, bev=.006, seg=2)
    box('status_bar', (.06, .0008, .006), (0, -.0058, .066), M_glow('StatusBar', 0xffffff, .8), ph)
    # feed: 4 cards that travel up through the screen and wrap (scaled to 0 off-screen)
    span = .13; n = 4; dur = 2.0
    for k in range(n):
        g = node(f'post{k}', ph, (0, -.0058, 0))
        box(f'post_card{k}', (.058, .0006, .028), (0, 0, 0), M_glow(f'Post{k}', (0xffffff, 0xf3d7e6, 0xd2ecea, 0xfff2c9)[k], 1.6), g)
        box(f'post_img{k}', (.02, .0008, .02), (-.016, -.0004, 0), M_glow(f'PostImg{k % 3}', (MAG, TEAL, 0xffb400)[k % 3], 1.5), g)
        for l in range(2): box(f'post_line{k}{l}', (.028, .0008, .003), (.011, -.0004, .005 - l * .008), mat('PostInk', 0x555555, 0, .5), g)
        keys_l, keys_s = [], []
        ph0 = k / n
        for i in range(21):
            t = dur * i / 20; u = (ph0 + t / dur) % 1.0
            z = -span / 2 + u * span
            keys_l.append((t, (0, -.0058, z)))
            sc = 1.0 if .08 < u < .92 else 0.0
            keys_s.append((t, (1, 1, sc)))
        clip(g, 'scroll', 'location', keys_l, linear=True)
        clip(g, 'scroll', 'scale', keys_s, linear=True)
        g.location = keys_l[0][1]; g.scale = keys_s[0][1]
    ph.rotation_euler = (0, .12, 0)
    attach(ph, a, 'hand')
    bone_clip(a, 'scroll', rot={'thumb3': [(0, (0, 0, 0)), (.25, (.5, 0, 0)), (.5, (0, 0, 0)), (1.25, (.5, 0, 0)), (1.5, (0, 0, 0)), (2.0, (0, 0, 0))],
                                'thumb2': [(0, (0, 0, 0)), (.25, (.3, 0, 0)), (.5, (0, 0, 0)), (1.25, (.3, 0, 0)), (1.5, (0, 0, 0)), (2.0, (0, 0, 0))]}, dur=2.0)

# ------------------------------------------------------------ hand writing with a pen on paper ('write')
def hand_pen(rt):
    box('desk', (.6, .45, .03), (0, .05, .015), mat('DeskWood', 0xc7a27a, 0, .5), rt)
    box('paper', (.21, .297, .002), (-.02, .0, .031), M_paper(), rt).rotation_euler = (0, 0, -.12)
    ink = mat('Ink', 0x22262b, 0, .6)
    for k in range(6): box(f'written{k}', (.12 if k < 5 else .06, .0015, .0012), (-.03, .1 - k * .022, .0325), ink, rt).rotation_euler = (0, 0, -.12)
    c = dict(index=(.55, .55, .3), middle=(.95, .9, .5), ring=(1.25, 1.1, .6), pinky=(1.35, 1.1, .6))
    R = Rz(.35) @ Ry(-.9) @ Rx(math.pi / 2)
    a = hand(rt, 'pen_hand', 1, c, thumb=(.35, .3, .15), thumb_swing=.2, sleeve=0xf2f0ea, loc=(.02, .17, .1), rot=R)
    a.location.z += .034 - min_z_obj(a)
    pinch = (bone_w(a, 'index3') + bone_w(a, 'thumb3')) / 2
    tip = Vector((pinch.x - .012, pinch.y - .03, .033))
    d = (pinch - tip).normalized()
    pen = node('pen', rt)
    cyl('pen_body', .0045, .14, (0, 0, .012), mat('PenBlue', 0x1d4f91, 0, .4), pen, 12)
    cyl('pen_tip', .0045, .012, (0, 0, 0), M_steel(), pen, 12, r2=.0008)
    cyl('pen_clip', .001, .04, (.005, 0, .1), M_steel(), pen, 6)
    pen.location = tip; pen.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    pen.rotation_euler = (Vector((0, 0, 1)).rotation_difference(d)).to_euler()
    attach(pen, a, 'index3')
    p0 = a.location.copy()
    clip(a, 'write', 'location', cyc(1.2, [tuple(p0), (p0.x - .015, p0.y + .002, p0.z), (p0.x - .03, p0.y - .002, p0.z), (p0.x - .045, p0.y + .002, p0.z)]))
    bone_clip(a, 'write', rot={'hand': cyc(.3, [(.05, 0, .04), (-.03, 0, -.04)])}, dur=.6)
hand_pen.keep_origin = True

def min_z_obj(arm):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = 1e9
    for o in arm.children:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); me = e.to_mesh()
        for v in me.vertices: m = min(m, (e.matrix_world @ v.co).z)
        e.to_mesh_clear()
    return m

# ------------------------------------------------------------ coin flip ('flip'): thumb flicks, coin spins up and lands back
def hand_coin(rt):
    c = dict(index=(1.15, 1.2, .7), middle=(1.4, 1.5, .9), ring=(1.45, 1.5, .9), pinky=(1.5, 1.5, .9))
    R = Matrix(((0, 0, 1), (0, -1, 0), (1, 0, 0)))  # fingers +x, palm +y, thumb up
    a = hand(rt, 'coin_hand', 1, c, thumb=(.35, .25, .1), thumb_swing=.3, sleeve=0x7a8a99, loc=(0, 0, .1), rot=R)
    a.location.z += -min_z_obj(a)
    t = bone_w(a, 'thumb3'); t2 = bone_w(a, 'thumb2')
    p = t + Vector((0, 0, .006)); p0 = tuple(p)
    coin = node('coin', rt, p0)
    cyl('coin_disc', .012, .002, (0, 0, -.001), M_brass(), coin, 32, bev=.0004)
    text('coin_face', 'W', .012, (0, 0, .0012), mat('CoinFace', 0xa47d2c, 1, .35), coin, .0005, rot=(0, 0, 0))
    up = lambda h: (p.x, p.y, p.z + h)
    clip(coin, 'flip', 'location', [(0, p0), (.1, up(.01)), (.55, up(.3)), (1.0, up(.01)), (1.4, p0)])
    clip(coin, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (.1, (0, 0, 0)), (1.0, (0, 12 * math.pi, 0)), (1.4, (0, 12 * math.pi, 0))], linear=True)
    bone_clip(a, 'flip', rot={'thumb1': [(0, (0, 0, 0)), (.08, (-.35, 0, 0)), (.3, (-.35, 0, 0)), (.6, (0, 0, 0)), (1.4, (0, 0, 0))],
                              'thumb2': [(0, (0, 0, 0)), (.08, (-.3, 0, 0)), (.3, (-.3, 0, 0)), (.6, (0, 0, 0)), (1.4, (0, 0, 0))]}, dur=1.4, cyclic=False)
hand_coin.keep_origin = True

# ------------------------------------------------------------ applause ('clap'): palms meet in front of the chest
def hands_clap(rt):
    c = dict(index=(.05, .05, .03), middle=(.05, .05, .03), ring=(.07, .06, .04), pinky=(.1, .08, .05))
    Rr = lambda tilt: Ry(tilt) @ Rz(math.pi / 2)     # right hand (on the viewer's left): palm faces +x, thumb toward the clapper
    Rl = lambda tilt: Ry(-tilt) @ Rz(-math.pi / 2)   # left hand (viewer's right): palm faces -x
    r = hand(rt, 'clap_r', 1, c, sleeve=0x2c3e50, loc=(-.08, 0, .2), rot=Rr(.22))
    l = hand(rt, 'clap_l', -1, c, sleeve=0x2c3e50, loc=(.08, 0, .2), rot=Rl(.22))
    for o, sx, R in ((r, -1, Rr), (l, 1, Rl)):
        e_open = tuple(R(.22).to_euler()); e_shut = tuple(R(.08).to_euler())
        clip(o, 'clap', 'location', cyc(.42, [(sx * .08, 0, .2), (sx * .024, 0, .2)]))
        clip(o, 'clap', 'rotation_euler', cyc(.42, [e_open, e_shut]))
    rest(0)
hands_clap.keep_origin = True

# ------------------------------------------------------------ handshake between two people ('shake')
def handshake(rt):
    c = dict(index=(.85, .75, .45), middle=(.9, .8, .45), ring=(.95, .8, .45), pinky=(1.0, .8, .45))
    RA = Matrix(((0, 0, 1), (0, -1, 0), (1, 0, 0)))    # fingers +x, palm +y, thumb up
    RB = Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0)))    # fingers -x, palm -y, thumb up
    a = hand(rt, 'shake_a', 1, c, thumb=(.2, .2, .1), thumb_swing=-.1, sleeve=0x22262e, cuff=True, loc=(-.065, -.019, .2), rot=RA)
    b = hand(rt, 'shake_b', 1, c, thumb=(.2, .2, .1), thumb_swing=-.1, sleeve=0x8a9bb0, cuff=True, loc=(.065, .019, .2), rot=RB)
    for o in (a, b):
        x, y, z0 = o.location
        clip(o, 'shake', 'location', cyc(.5, [(x, y, z0), (x, y, z0 + .025)]))
    rest(0)
handshake.keep_origin = True

# ------------------------------------------------------------ hand on a mouse ('click', 'move')
def hand_mouse(rt):
    box('mousepad', (.26, .22, .003), (0, 0, .0015), mat('Mousepad', 0x1f2328, 0, .9), rt, bev=.002)
    ms = node('mouse', rt, (0, 0, .003))
    lathe('mouse_shell', [(0, 0), (.03, 0), (.032, .012), (.026, .03), (.012, .038), (0, .039)], (0, 0, 0), mat('MouseShell', 0xe9e9ea, 0, .35), ms, 32).scale = (1.05, 1.85, 1)
    box('mouse_split', (.0012, .05, .002), (0, -.03, .036), mat('MouseGap', 0x777777, 0, .5), ms)
    cyl('mouse_wheel', .006, .005, (-.0025, -.03, .035), mat('Wheel', 0x333333, 0, .5), ms, 16, rot=(0, math.pi / 2, 0))
    c = dict(index=(.5, .35, .15), middle=(.55, .35, .15), ring=(.7, .45, .2), pinky=(.85, .5, .25))
    a = hand(rt, 'mouse_hand', 1, c, thumb=(.35, .15, .1), thumb_swing=.25, sleeve=0xd8d2c6, loc=(0, .075, .062), rot=Rx(math.pi / 2) @ Rx(-.12))
    p0 = tuple(a.location)
    clip(ms, 'move', 'location', cyc(2.0, [(0, 0, .003), (.04, .02, .003), (.02, -.03, .003), (-.03, .01, .003)]))
    clip(a, 'move', 'location', cyc(2.0, [p0, (p0[0] + .04, p0[1] + .02, p0[2]), (p0[0] + .02, p0[1] - .03, p0[2]), (p0[0] - .03, p0[1] + .01, p0[2])]))
    bone_clip(a, 'click', rot={'index2': [(0, (0, 0, 0)), (.1, (.18, 0, 0)), (.2, (0, 0, 0)), (.6, (0, 0, 0))],
                               'index3': [(0, (0, 0, 0)), (.1, (.12, 0, 0)), (.2, (0, 0, 0)), (.6, (0, 0, 0))]}, dur=.6)
    rest(0)
hand_mouse.keep_origin = True

ASSETS = {'ka_hand_r': hand_r, 'ka_hand_l': hand_l, 'ka_glove_r': glove_r, 'ka_hand_pointer_sleeve': pointer_sleeve, 'ka_hand_phone': hand_phone,
          'ka_hand_pen': hand_pen, 'ka_hand_coin': hand_coin, 'ka_hands_clap': hands_clap, 'ka_handshake': handshake, 'ka_hand_mouse': hand_mouse}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
