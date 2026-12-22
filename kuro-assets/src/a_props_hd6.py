"""Props HD batch 6 (vehicles & mobility): supercar (doors: scissor doors lift, wheels), baby stroller (push), motor yacht (bob),
jet ski (ride), private jet (board: airstair door lowers), golf cart (drive), camper van (camp: awning out), food truck (serve: hatch opens),
tractor (drive), go-kart (drive), ambulance (lights: beacons flash, rear doors open), e-bike (ride).
run: python3 a_props_hd6.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys, _wheel

def M_tint(): return mat('H6_Tint', 0x10161c, .4, .03, coat=1)
def M_tyre(): return mat('H6_Tyre', 0x141414, 0, .8, ntex='asphalt_nrm.jpg', nstr=.3)

def loft(name, secs, m, parent, NV=28, top_pow=.45, bot_pow=1.8, close=True, smooth=True):
    """secs: list of (y, half_w, z_bot, z_top). Cross-section: superellipse-ish shell; ends closed with fans."""
    verts, faces, rows = [], [], []
    for (y, hw, zb, zt) in secs:
        row = []
        zc = (zb + zt) / 2; hh = (zt - zb) / 2
        for j in range(NV):
            a = 2 * math.pi * j / NV
            c, s = math.cos(a), math.sin(a)
            p = top_pow if s > 0 else bot_pow * .35
            x = hw * math.copysign(abs(c) ** p, c)
            z = zc + hh * math.copysign(abs(s) ** (top_pow if s > 0 else .6), s)
            row.append(len(verts)); verts.append((x, y, z))
        rows.append(row)
    for i in range(len(rows) - 1):
        for j in range(NV):
            j2 = (j + 1) % NV
            faces.append((rows[i][j], rows[i][j2], rows[i + 1][j2], rows[i + 1][j]))
    if close:
        for k, r in ((0, rows[0]), (1, rows[-1])):
            c = len(verts); y = secs[0 if k == 0 else -1][0]
            verts.append((0, y, sum(verts[v][2] for v in r) / NV))
            for j in range(NV):
                j2 = (j + 1) % NV
                faces.append((r[j2], r[j], c) if k == 0 else (r[j], r[j2], c))
    o = mesh_obj(name, verts, faces, m, parent, smooth=smooth)
    if smooth: subsurf(o, 1)
    uv_box(o, .5)
    return o

def simple_wheel(name, parent, loc, R, w, rim_m, spokes=5, hub=None, axis='x'):
    wn = node(name, parent, loc)
    rot = node(name + '_rot', wn)
    t = torus(name + '_tyre', R - w * .45, w * .5, (0, 0, 0), M_tyre(), rot, 48, 12, (0, math.pi / 2, 0)); t.scale = (1, 1, 1)
    cyl(name + '_rim', R - w * .9, w * .8, (-w * .4, 0, 0), rim_m, rot, 40, rot=(0, math.pi / 2, 0))
    cyl(name + '_hubcap', R * .25, w * .82, (-w * .41, 0, 0), hub or M_chrome(), rot, 24, rot=(0, math.pi / 2, 0))
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        stick(f'{name}_spoke{k}', (-w * .42, math.cos(a) * R * .22, math.sin(a) * R * .22), (-w * .42, math.cos(a) * (R - w * .9), math.sin(a) * (R - w * .9)), R * .05, hub or M_chrome(), rot, 8)
    return wn, rot

def spoke_wheel(name, parent, loc, R, tyre_r, m_spoke, n=28):
    wn = node(name, parent, loc); rot = node(name + '_rot', wn)
    torus(name + '_tyre', R, tyre_r, (0, 0, 0), M_tyre(), rot, 64, 10, (0, math.pi / 2, 0))
    torus(name + '_rimring', R - tyre_r * 1.2, tyre_r * .45, (0, 0, 0), M_satin(), rot, 64, 6, (0, math.pi / 2, 0))
    cyl(name + '_hub', R * .07, R * .12, (-R * .06, 0, 0), M_satin(), rot, 16, rot=(0, math.pi / 2, 0))
    for k in range(n):
        a = 2 * math.pi * k / n
        stick(f'{name}_sp{k}', ((-1) ** k * R * .05, math.cos(a) * R * .06, math.sin(a) * R * .06), (0, math.cos(a + .2) * (R - tyre_r * 1.3), math.sin(a + .2) * (R - tyre_r * 1.3)), .0012, m_spoke, rot, 4)
    return wn, rot

# ================================================================ 1. supercar
def supercar(rt):
    paint = mat('SC_Paint', 0xe8a00a, .5, .15, coat=1)   # giallo
    carbon = mat('SC_Carbon', 0x121214, .4, .3, coat=.6, ntex='leather_black_nrm.jpg', nstr=.2)
    L, W = 4.5, 1.0
    secs = [(-2.25, .6, .28, .5), (-2.15, .9, .2, .62), (-1.8, .98, .16, .72), (-1.2, 1.0, .15, .8), (-.6, 1.0, .15, .82),
            (.2, 1.0, .15, .86), (1.0, 1.02, .15, .9), (1.7, 1.0, .18, .95), (2.1, .92, .25, .92), (2.25, .8, .32, .85)]
    loft('body', secs, paint, rt, 36, .32)
    cab = [(-.85, .5, .7, .78), (-.6, .62, .74, 1.0), (-.1, .66, .78, 1.13), (.5, .62, .8, 1.12), (1.0, .5, .82, .98), (1.35, .3, .85, .9)]
    loft('greenhouse', cab, M_tint(), rt, 28, .4)
    rbox('roof_panel', (.95, 1.0, .02), (0, .2, 1.13), paint, rt, .05, 3)
    # side intakes, splitter, diffuser, wing
    for sx in (-1, 1):
        sculpt(f'side_intake{sx}', [E((sx * .99, .9, .5), 1, (.05, .4, .14))], rt, carbon, .02, uv=.5)
        for i in range(5): box(f'intake_fin{sx}{i}', (.02, .38, .01), (sx * 1.02, .9, .41 + i * .04), carbon, rt)
        sphere(f'mirror{sx}', .1, (sx * 1.05, -.55, .92), paint, rt, 20, 12, (.5, .9, .45))
        stick(f'mirror_arm{sx}', (sx * .95, -.5, .88), (sx * 1.03, -.55, .92), .02, carbon, rt, 8)
        # headlights + taillights
        sculpt(f'headlight{sx}', [E((sx * .68, -2.05, .55), 1, (.25, .14, .05))], rt, mat('SC_Lamp', 0xf2f6ff, .2, .05, emit=0xe8f2ff, emit_s=2), .012, uv=.5)
        rbox(f'taillight{sx}', (.35, .03, .04), (sx * .6, 2.24, .7), mat('SC_Tail', 0xff1010, 0, .3, emit=0xff1a10, emit_s=4), rt, .015)
    rbox('splitter', (1.9, .25, .03), (0, -2.15, .16), carbon, rt, .01)
    rbox('diffuser', (1.6, .3, .12), (0, 2.15, .25), carbon, rt, .02)
    for i in range(6): box(f'diff_fin{i}', (.015, .3, .12), (-.6 + i * .24, 2.15, .25), carbon, rt)
    rbox('wing', (1.7, .32, .03), (0, 1.95, 1.18), carbon, rt, .012, rot=(.12, 0, 0))
    for sx in (-1, 1): rbox(f'wing_post{sx}', (.03, .12, .28), (sx * .45, 1.95, 1.03), carbon, rt, .01)
    rbox('engine_glass', (.7, .8, .02), (0, 1.55, .96), mat('SC_EngGlass', 0x10161c, .3, .05, transm=.4, coat=1), rt, .02, rot=(-.08, 0, 0))
    for i in range(4): rbox(f'exhaust{i}', (.09, .05, .09), (-.15 + i * .1, 2.25, .38), M_chrome(), rt, .02)
    text_mesh('badge', 'KURO', .1, (0, -2.25, .62), M_chrome(), rt, .004, (math.pi / 2 - .5, 0, 0))
    # interior glimpse: seats + steering wheel
    for sx in (-1, 1):
        sculpt(f'seat{sx}', [E((sx * .35, .1, .55), 1, (.22, .25, .1)), E((sx * .35, .35, .8), 1, (.21, .1, .28))], rt, mat('SC_Alcantara', 0x1a1a1a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.2), .02, uv=.3)
    torus('steering', .16, .025, (-.35, -.25, .82), carbon, rt, 32, 8, (math.pi / 2 - .4, 0, 0))
    # wheels
    wheels = []
    for sx in (-1, 1):
        for y, R in ((-1.35, .36), (1.35, .38)):
            wn, rot = _wheel(f'wheel{sx}{y}', rt, (sx * .86, y, R), R, .3 if y > 0 else .26, mat('SC_Rim', 0x1a1a1c, .8, .25))
            if sx < 0: wn.rotation_euler = (0, 0, math.pi)
            wheels.append(rot)
    # scissor doors (hinge at the A-pillar, lift up/forward)
    doors = []
    for sx in (-1, 1):
        dn = node(f'door{sx}', rt, (sx * .98, -.85, .75))
        sculpt(f'door_panel{sx}', [E((sx * .01, .55, -.12), 1, (.04, .55, .26))], dn, paint, .02, uv=.5)
        loft(f'door_glass{sx}', [(.0, .03, .08, .22), (.55, .03, .1, .36), (1.0, .03, .1, .3)], M_tint(), dn, 12, .5).location = (sx * -.02, 0, 0)
        doors.append((dn, sx))
    D = 3.0
    for r in wheels: clip(r, 'drive', 'rotation_euler', spin_keys(2.0, 0, (0, 0, 0), 2, -1), linear=True)
    for dn, sx in doors:
        clip(dn, 'doors', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.6, (-1.3, sx * .15, 0)), (D, (-1.3, sx * .15, 0))])

# ================================================================ 2. baby stroller
def baby_stroller(rt):
    fab = mat('ST_Fabric', 0x2a3a5a, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    frame = mat('ST_Frame', 0xd8dade, .9, .3)
    leather = M_leather('brown')
    for sx in (-1, 1):
        tube(f'frame_rear{sx}', [Vector((sx * .25, .25, .14)), Vector((sx * .26, .15, .6)), Vector((sx * .26, .08, 1.0))], .013, frame, rt, 10)
        tube(f'frame_front{sx}', [Vector((sx * .2, -.32, .1)), Vector((sx * .24, -.05, .5)), Vector((sx * .25, .1, .62))], .013, frame, rt, 10)
    stick('handlebar', (-.27, .08, 1.0), (.27, .08, 1.0), .018, leather, rt, 14)
    stick('axle_rear', (-.27, .25, .14), (.27, .25, .14), .008, frame, rt, 8)
    # bassinet/seat + canopy
    sculpt('bassinet', [E((0, -.02, .62), 1, (.24, .38, .14)), E((0, -.02, .7), 1, (.2, .34, .14), None, True, 2.0)], rt, fab, .012, uv=.3)
    lathe('bassinet_trim', [(.23, 0), (.235, .004), (.23, .008)], (0, -.02, .7), leather, rt, 48, close_top=False, close_bot=False).scale = (1, 1.6, 1)
    cp = node('canopy', rt, (0, .12, .72))
    for k in range(4):
        a = .2 + k * .35
        torus(f'canopy_rib{k}', .24, .006, (0, 0, 0), frame, cp, 32, 6, (0, math.pi / 2, 0), arc=math.pi, a0=0).rotation_euler = (a, math.pi / 2, 0)
    sculpt('canopy_fabric', [E((0, -.05, .12), 1, (.25, .22, .22)), E((0, -.1, -.02), 1, (.4, .25, .14), None, True, 2.0), E((0, -.25, .1), 1, (.3, .14, .3), None, True, 2.0)], cp, fab, .012, uv=.3)
    rbox('basket', (.36, .4, .12), (0, -.0, .25), mat('ST_Basket', 0x1a1a1a, 0, .9, ntex='fabric_gray_nrm.jpg'), rt, .02)
    wheels = []
    for sx in (-1, 1):
        for y, R in ((-.32, .1), (.25, .14)):
            wn, rot = spoke_wheel(f'wheel{sx}{y}', rt, (sx * (.27 if y > 0 else .21), y, R), R, .018, frame, 16)
            wheels.append(rot)
    D = 2.0
    for r in wheels: clip(r, 'push', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 1, -1), linear=True)
    clip(cp, 'fold', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (1.5, (.9, 0, 0)), (2.0, (.9, 0, 0))])

# ================================================================ 3. motor yacht
def motor_yacht(rt):
    hull = mat('MY_Hull', 0xf4f4f2, .1, .15, coat=1)
    navy = mat('MY_Navy', 0x14234a, .2, .2, coat=1)
    teak = mat('MY_Teak', 0xffffff, 0, .55, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg')
    L = 14
    secs = []
    for i in range(16):
        t = i / 15; y = -L / 2 + L * t
        hw = 2.1 * math.sin(math.pi * min(1, .18 + .9 * t)) ** .45 if t < .98 else 1.7
        zb = .2 + 1.2 * max(0, .25 - t) ** 1.3 * 6 if t < .25 else .2
        zt = 2.2 + .6 * max(0, .3 - t) * 2
        secs.append((y, hw, zb, zt))
    bd = node('boat', rt, (0, 0, 0))
    loft('hull', secs, hull, bd, 36, .3, close=True)
    loft('boot_stripe', [(y, hw * 1.005, zb + .4, zb + .7) for (y, hw, zb, zt) in secs[2:]], navy, bd, 36, .9, close=False, smooth=False)
    rbox('deck', (3.8, 11.5, .08), (0, .6, 2.2), teak, bd, .3)
    # superstructure: two decks with tinted windows
    loft('saloon', [(-2.5, 1.2, 2.2, 2.6), (-1.5, 1.6, 2.2, 3.3), (2.5, 1.7, 2.2, 3.4), (4.0, 1.6, 2.2, 3.3)], hull, bd, 28, .3)
    for sx in (-1, 1): rbox(f'saloon_win{sx}', (.04, 5.2, .55), (sx * 1.68, 1.1, 2.85), M_tint(), bd, .1)
    loft('flybridge', [(-.8, .9, 3.3, 3.5), (0, 1.3, 3.3, 4.0), (2.5, 1.4, 3.3, 4.05), (3.5, 1.3, 3.3, 3.9)], hull, bd, 28, .3)
    rbox('fly_glass', (2.2, .05, .45), (0, -.4, 3.95), M_tint(), bd, .05, rot=(.5, 0, 0))
    rbox('hardtop', (2.8, 3.6, .1), (0, 1.8, 4.9), hull, bd, .1)
    for sx in (-1, 1):
        stick(f'hardtop_post{sx}', (sx * 1.2, .4, 4.0), (sx * 1.25, .6, 4.85), .05, M_chrome(), bd, 10)
        stick(f'hardtop_post_r{sx}', (sx * 1.2, 3.2, 4.0), (sx * 1.25, 3.0, 4.85), .05, M_chrome(), bd, 10)
    # radar arch, rails, swim platform
    stick('radar_mast', (0, 2.6, 4.95), (0, 2.6, 5.4), .04, M_chrome(), bd, 10)
    rbox('radar', (.8, .12, .08), (0, 2.6, 5.45), hull, bd, .03)
    for sx in (-1, 1):
        pts = [Vector((sx * hw * .92, y, zt + .45)) for (y, hw, zb, zt) in secs[1:-1]]
        tube(f'rail{sx}', pts, .02, M_chrome(), bd, 8)
        for (y, hw, zb, zt) in secs[1:-1:2]: stick(f'stanchion{sx}{y}', (sx * hw * .92, y, zt), (sx * hw * .92, y, zt + .45), .015, M_chrome(), bd, 6)
    rbox('swim_platform', (3.6, 1.0, .12), (0, L / 2 + .3, .6), teak, bd, .05)
    text_mesh('name', 'KURO', .4, (0, L / 2 + .002, 1.4), navy, bd, .02, (math.pi / 2, 0, math.pi))
    # sun pads on the bow
    rbox('sunpad', (2.4, 2.0, .15), (0, -3.8, 2.32), mat('MY_Cushion', 0xf2ede0, 0, .8, ntex='fabric_gray_nrm.jpg'), bd, .08)
    # water plane (part of the asset) with slight ripples
    D = 4.0
    clip(bd, 'bob', 'location', [(0, (0, 0, 0)), (1.0, (0, 0, .08)), (2.0, (0, 0, 0)), (3.0, (0, 0, .06)), (D, (0, 0, 0))])
    clip(bd, 'bob', 'rotation_euler', [(0, (0, 0, 0)), (1.0, (.01, .015, 0)), (2.0, (0, 0, 0)), (3.0, (-.01, -.012, 0)), (D, (0, 0, 0))])

# ================================================================ 4. jet ski
def jet_ski(rt):
    body = mat('JS_Body', 0xf2f2f0, .1, .2, coat=1)
    acc = mat('JS_Accent', 0x1aa0c8, .2, .2, coat=1)
    js = node('ski', rt, (0, 0, 0))
    loft('hull', [(-1.6, .1, .3, .35), (-1.4, .35, .12, .5), (-.8, .55, .05, .62), (0, .6, .05, .65), (.8, .58, .08, .6), (1.4, .5, .1, .55), (1.6, .45, .12, .5)], body, js, 28, .35)
    loft('hood', [(-1.2, .3, .55, .6), (-.8, .42, .6, .78), (-.2, .45, .62, .9), (.1, .35, .66, .85)], acc, js, 24, .45)
    loft('seat', [(.0, .22, .62, .75), (.3, .28, .62, .8), (1.1, .26, .6, .78), (1.35, .2, .58, .72)], mat('JS_Seat', 0x1a1a1a, 0, .7, ntex='leather_black_nrm.jpg'), js, 20, .5)
    stick('steer_col', (0, -.3, .85), (0, -.15, 1.0), .03, M_blackgloss(), js, 10)
    st = node('handlebar', js, (0, -.15, 1.0))
    stick('bar', (-.35, 0, 0), (.35, 0, 0), .018, M_blackgloss(), st, 10)
    for sx in (-1, 1): stick(f'grip{sx}', (sx * .25, 0, 0), (sx * .38, 0, 0), .025, M_rubber(), st, 12)
    rbox('dash', (.25, .1, .08), (0, -.08, .05), M_blackgloss(), st, .03)
    for sx in (-1, 1):
        rbox(f'sponson{sx}', (.06, .5, .1), (sx * .6, .9, .2), acc, js, .04)
        rbox(f'footwell{sx}', (.22, 1.0, .02), (sx * .38, .6, .45), mat('JS_Mat', 0x2a2a2a, 0, .9, ntex='carpet_gray_nrm.jpg'), js, .02)
    text_mesh('logo', 'KURO', .22, (.58, -.4, .4), acc, js, .01, (math.pi / 2, 0, math.pi / 2))
    rbox('nozzle', (.18, .15, .15), (0, 1.62, .25), M_blackgloss(), js, .04)
    # spray behind (anim 'ride')
    spray = node('spray', rt, (0, 1.8, .15)); spray.scale = (.01,) * 3
    sm = mat('JS_Spray', 0xffffff, 0, .6, alpha=.4, emit=0xffffff, emit_s=.3)
    for k in range(12):
        sphere(f'spray{k}', .08 + .03 * (k % 3), (random.Random(k).uniform(-.3, .3), k * .1, random.Random(k + 5).uniform(0, .5)), sm, spray, 12, 8)
    D = 2.0
    clip(spray, 'ride', 'scale', [(0, (.01,) * 3), (.3, (1,) * 3), (1.0, (1.1, 1.3, 1.1)), (D, (1,) * 3)])
    clip(js, 'ride', 'rotation_euler', [(0, (0, 0, 0)), (.5, (-.05, .03, 0)), (1.0, (-.02, -.04, 0)), (1.5, (-.06, .02, 0)), (D, (0, 0, 0))])
    clip(st, 'ride', 'rotation_euler', [(0, (0, 0, 0)), (.7, (0, 0, .25)), (1.4, (0, 0, -.2)), (D, (0, 0, 0))])
jet_ski.keep_origin = True

# ================================================================ 5. private jet
def private_jet(rt):
    body = mat('PJ_Body', 0xf6f6f4, .2, .15, coat=1)
    stripe = mat('PJ_Stripe', 0x14234a, .3, .2, coat=1)
    gold = mat('PJ_Gold', 0xc9a24a, 1, .25)
    L = 18
    secs = []
    for i in range(22):
        t = i / 21; y = -L / 2 + L * t
        r = 1.1 * (math.sin(math.pi * min(1, t * 3.2)) ** .5 if t < .3 else (1 if t < .7 else max(.15, 1 - (t - .7) / .3 * .85)))
        secs.append((y, r, 1.6 - r + (t > .7) * (t - .7) * 3, 1.6 + r + (t > .7) * (t - .7) * 1.2))
    loft('fuselage', secs, body, rt, 32, .9, close=True)
    loft('cheatline', [(y, r * 1.004, zb + (zt - zb) * .42, zb + (zt - zb) * .5) for (y, r, zb, zt) in secs[3:-3]], stripe, rt, 32, 1.0, close=False, smooth=False)
    loft('cockpit_glass', [(-7.6, .55, 2.0, 2.3), (-7.0, .8, 2.05, 2.55), (-6.5, .85, 2.1, 2.6)], M_tint(), rt, 20, .5)
    for i in range(7):
        for sx in (-1, 1):
            y = -5 + i * 1.1
            sculpt(f'window{sx}{i}', [E((sx * 1.08, y, 1.85), 1, (.03, .2, .16))], rt, M_tint(), .02, uv=.5)
    # wings (swept) + winglets
    for sx in (-1, 1):
        pts = [(0, 0), (6.5, 2.2), (6.8, 3.2), (0, 3.6)]
        bm = bmesh.new()
        vs = [bm.verts.new((sx * (1.0 + x), -1.0 + y, .9 + x * .08)) for x, y in pts]
        f = bm.faces.new(vs if sx > 0 else vs[::-1])
        r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=Vector((0, 0, .18)), verts=nv); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        wg = from_bm(f'wing{sx}', bm, body, rt); bevel(wg, .06, 3, 60)
        rbox(f'winglet{sx}', (.08, 1.0, 1.3), (sx * 7.8, 1.9, 2.0), body, rt, .05, rot=(-.35, 0, 0))
        # rear engines on pylons
        eng = lathe(f'engine{sx}', [(0, 0), (.45, 0), (.55, .5), (.55, 2.4), (.4, 3.0), (.3, 3.0), (0, 3.0)], (0, 0, 0), body, rt, 36)
        eng.rotation_euler = (-math.pi / 2, 0, 0); eng.location = (sx * 1.9, 3.5, 2.4)
        cyl(f'intake{sx}', .48, .05, (sx * 1.9, 3.48, 2.4), M_blackgloss(), rt, 36, rot=(math.pi / 2, 0, 0))
        rbox(f'pylon{sx}', (.8, 1.2, .2), (sx * 1.4, 4.8, 2.4), body, rt, .08)
    # T-tail
    rbox('fin', (.18, 2.6, 2.8), (0, 7.4, 3.6), body, rt, .08, rot=(-.5, 0, 0))
    rbox('stabilizer', (5.0, 1.4, .14), (0, 8.4, 4.9), body, rt, .06)
    text_mesh('tail_logo', 'K', 1.2, (.1, 7.6, 3.6), gold, rt, .02, (math.pi / 2, 0, math.pi / 2))
    text_mesh('reg', 'HL-KURO', .45, (1.1, 3.0, 2.1), stripe, rt, .01, (math.pi / 2, 0, math.pi / 2))
    # landing gear
    for (x, y, h) in ((0, -6.0, 1.1), (-1.4, .9, .9), (1.4, .9, .9)):
        stick(f'strut{x}{y}', (x, y, h + .4), (x, y, .3), .08, M_satin(), rt, 10)
        for dx in (-.15, .15):
            torus(f'gear_tyre{x}{y}{dx}', .22, .1, (x + dx, y, .32), M_tyre(), rt, 24, 10, (0, math.pi / 2, 0))
    # airstair door (hinges down at the bottom edge, left side)
    dr = node('airstair', rt, (-1.08, -5.6, .85))
    rbox('door_panel', (.08, .9, 1.65), (0, 0, .82), body, dr, .05)
    for k in range(5): rbox(f'step{k}', (.5, .8, .04), (-.25, 0, .15 + k * .32), mat('PJ_Step', 0x2a2a2a, .3, .6), dr, .02)
    for sy in (-1, 1): stick(f'handrail{sy}', (0, sy * .42, .1), (-.4, sy * .42, 1.6), .025, M_chrome(), dr, 8)
    D = 3.0
    clip(dr, 'board', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (2.2, (0, -1.25, 0)), (D, (0, -1.25, 0))])
    rest(3.0)

# ================================================================ 6. golf cart
def golf_cart(rt):
    body = mat('GC_Body', 0xf2f2ee, .1, .25, coat=.8)
    seat = mat('GC_Seat', 0x2a5a3a, 0, .6, ntex='leather_black_nrm.jpg', nstr=.6)
    loft('cowl', [(-1.25, .5, .3, .45), (-1.1, .6, .28, .7), (-.7, .62, .28, .75), (-.5, .62, .3, .6)], body, rt, 24, .4)
    rbox('floor', (1.1, 1.6, .08), (0, .15, .32), mat('GC_Floor', 0x1a1a1a, 0, .9, ntex='carpet_gray_nrm.jpg'), rt, .03)
    rbox('rear_body', (1.15, .7, .45), (0, .75, .55), body, rt, .08)
    rbox('seat_base', (1.0, .5, .12), (0, .55, .82), seat, rt, .05)
    rbox('seat_back', (1.0, .1, .4), (0, .82, 1.05), seat, rt, .05, rot=(-.15, 0, 0))
    for sx in (-1, 1):
        stick(f'roof_post_f{sx}', (sx * .5, -.5, .7), (sx * .5, -.35, 1.95), .025, M_satin(), rt, 8)
        stick(f'roof_post_r{sx}', (sx * .5, .95, .75), (sx * .5, .95, 1.95), .025, M_satin(), rt, 8)
    rbox('roof', (1.25, 1.7, .06), (0, .3, 1.98), body, rt, .05)
    rbox('windshield', (1.05, .02, .9), (0, -.42, 1.45), mat('GC_Glass', 0xffffff, 0, .02, transm=.9), rt, .02, rot=(.18, 0, 0))
    st = node('steer', rt, (-.25, -.35, .95), (.7, 0, 0))
    stick('column', (0, 0, -.25), (0, 0, 0), .02, M_blackgloss(), st, 8)
    sw = node('steering_wheel', st, (0, 0, 0))
    torus('sw_ring', .17, .02, (0, 0, 0), M_blackgloss(), sw, 32, 8)
    for k in range(3): stick(f'sw_spoke{k}', (0, 0, 0), (math.cos(k * 2.09) * .17, math.sin(k * 2.09) * .17, 0), .012, M_blackgloss(), sw, 6)
    # golf bag rack at back
    rbox('bag_rack', (.9, .3, .05), (0, 1.15, .78), M_satin(), rt, .02)
    lathe('golf_bag', [(0, 0), (.13, 0), (.13, .85), (0, .85)], (0, 0, 0), mat('GC_Bag', 0x14234a, 0, .6, ntex='fabric_gray_nrm.jpg'), rt, 24).location = (.25, 1.2, .8)
    bpy.data.objects['golf_bag'].rotation_euler = (.35, 0, 0)
    for sx in (-1, 1): sphere(f'headlight{sx}', .06, (sx * .35, -1.24, .55), mat('GC_Lamp', 0xffffff, 0, .05, emit=0xffffff, emit_s=2), rt, 16, 10, (1, .5, 1))
    wheels = []
    for sx in (-1, 1):
        for y in (-.9, .8):
            wn, rot = simple_wheel(f'wheel{sx}{y}', rt, (sx * .55, y, .25), .25, .2, M_satin(), 6)
            if sx < 0: wn.rotation_euler = (0, 0, math.pi)
            wheels.append(rot)
    D = 2.0
    for r in wheels: clip(r, 'drive', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 1.5, -1), linear=True)
    clip(sw, 'drive', 'rotation_euler', [(0, (0, 0, 0)), (.7, (0, 0, .6)), (1.4, (0, 0, -.5)), (D, (0, 0, 0))])

# ================================================================ 7. camper van
def camper_van(rt):
    body = mat('CV_Body', 0xe8e4d8, .1, .3, coat=.6)
    two = mat('CV_Teal', 0x2a8a8a, .2, .3, coat=.6)
    secs = [(-2.6, .8, .35, 1.0), (-2.45, .95, .3, 1.35), (-2.1, 1.0, .3, 1.75), (-1.5, 1.0, .3, 2.25), (0, 1.0, .3, 2.3), (2.4, 1.0, .3, 2.3), (2.6, .96, .32, 2.25)]
    loft('body', secs, body, rt, 32, .2)
    loft('lower_band', [(y, hw * 1.005, zb, zb + .55) for (y, hw, zb, zt) in secs], two, rt, 32, .9, close=False, smooth=False)
    loft('windshield', [(-2.42, .85, 1.25, 1.4), (-2.1, .93, 1.3, 1.78)], M_tint(), rt, 20, .5)
    for sx in (-1, 1):
        rbox(f'cab_window{sx}', (.03, .7, .5), (sx * 1.0, -1.7, 1.6), M_tint(), rt, .05)
        rbox(f'side_window{sx}', (.03, 1.1, .45), (sx * 1.0, .6, 1.7), M_tint(), rt, .1)
        sculpt(f'headlight{sx}', [E((sx * .6, -2.58, .85), 1, (.14, .05, .1))], rt, mat('CV_Lamp', 0xfff6e0, 0, .05, emit=0xfff2d8, emit_s=2), .012, uv=.5)
    rbox('sliding_door', (.03, 1.1, 1.6), (1.01, -.6, 1.15), body, rt, .03)
    rbox('door_handle', (.03, .15, .04), (1.03, -.1, 1.2), M_satin(), rt, .01)
    rbox('roof_rack', (1.6, 2.8, .05), (0, .4, 2.38), M_satin(), rt, .02)
    for k in range(3): rbox(f'solar{k}', (1.3, .7, .03), (0, -.5 + k * .85, 2.43), mat('CV_Solar', 0xffffff, .5, .2, tex='solar_cells.jpg'), rt, .01)
    rbox('bumper_f', (1.9, .2, .25), (0, -2.62, .45), M_blackmatte(), rt, .05)
    rbox('bumper_r', (1.9, .2, .25), (0, 2.62, .45), M_blackmatte(), rt, .05)
    rbox('spare', (.5, .12, .5), (0, 2.7, 1.0), M_tyre(), rt, .2)
    text_mesh('logo', 'KURO CAMP', .18, (1.01, .6, .9), mat('CV_White', 0xffffff, 0, .4), rt, .005, (math.pi / 2, 0, math.pi / 2))
    wheels = []
    for sx in (-1, 1):
        for y in (-1.7, 1.6):
            wn, rot = simple_wheel(f'wheel{sx}{y}', rt, (sx * .85, y, .36), .36, .24, M_satin(), 6)
            if sx < 0: wn.rotation_euler = (0, 0, math.pi)
            wheels.append(rot)
    # awning that rolls out on the right side
    aw = node('awning', rt, (1.02, .5, 2.15)); aw.scale = (.02, 1, 1)
    rbox('awning_fabric', (1.8, 2.4, .02), (.9, 0, 0), mat('CV_Awning', 0xe86a2a, 0, .8, ntex='fabric_gray_nrm.jpg', double=True), aw, .005)
    for sy in (-1, 1): stick(f'awning_leg{sy}', (1.8, sy * 1.15, 0), (1.8, sy * 1.15, -1.85), .02, M_satin(), aw, 8)
    rbox('awning_case', (.1, 2.5, .1), (1.04, .5, 2.15), M_satin(), rt, .03)
    # camp chairs + table
    D = 2.0
    clip(aw, 'camp', 'scale', [(0, (.02, 1, 1)), (.3, (.02, 1, 1)), (1.6, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 8. food truck
def food_truck(rt):
    body = mat('FT_Body', 0xf2c21a, .2, .3, coat=.6)
    loft('cab', [(-3.0, .95, .45, 1.2), (-2.8, 1.05, .4, 1.9), (-2.3, 1.1, .4, 2.0), (-1.8, 1.1, .4, 2.0)], body, rt, 28, .25)
    loft('cab_glass', [(-2.95, .9, 1.25, 1.35), (-2.7, 1.0, 1.3, 1.85)], M_tint(), rt, 20, .5)
    rbox('box', (2.3, 3.8, 2.3), (0, .15, 1.65), body, rt, .08)
    rbox('chassis', (1.8, 5.8, .3), (0, -.5, .45), M_blackmatte(), rt, .05)
    # serving hatch + counter on right side
    rbox('hatch_frame', (.05, 2.4, 1.0), (1.16, .2, 1.85), M_satin(), rt, .02)
    rbox('interior', (.04, 2.3, .95), (1.0, .2, 1.85), mat('FT_Interior', 0xd8d8d8, .6, .3), rt, .02)
    for k in range(3): rbox(f'shelf{k}', (.3, 2.2, .03), (.95, .2, 1.5 + k * .3), M_satin(), rt, .01)
    hc = node('hatch', rt, (1.16, .2, 2.35))
    rbox('hatch_panel', (.05, 2.4, 1.0), (0, 0, -.5), body, hc, .02)
    text_mesh('hatch_txt', 'KURO TACOS', .2, (.03, 0, -.5), mat('FT_Red', 0xd8282a, 0, .4), hc, .01, (math.pi / 2, 0, math.pi / 2))
    rbox('counter', (.4, 2.4, .05), (1.35, .2, 1.32), M_satin(), rt, .01)
    for k in range(2): stick(f'counter_brace{k}', (1.16, -.6 + k * 1.6, 1.0), (1.5, -.6 + k * 1.6, 1.3), .02, M_satin(), rt, 6)
    rbox('menu_board', (.04, 1.0, .7), (1.17, -1.3, 1.7), mat('FT_Menu', 0x1a1a1a, 0, .8), rt, .02)
    for i in range(5): text_mesh(f'menu_line{i}', ['TACO 3.5', 'BURRITO 6', 'NACHOS 5', 'CHURRO 3', 'COLA 2'][i], .08, (1.2, -1.3, 1.95 - i * .12), mat('FT_Chalk', 0xf6f6f0, 0, .9), rt, .002, (math.pi / 2, 0, math.pi / 2))
    rbox('awning', (.6, 2.6, .04), (1.45, .2, 2.5), mat('FT_Stripe', 0xd8282a, 0, .6, double=True), rt, .01, rot=(0, .35, 0))
    sp = node('sign_top', rt, (0, .2, 2.9))
    rbox('sign_board', (.16, 2.2, .45), (0, 0, 0), mat('FT_Sign', 0xd8282a, .2, .4), sp, .05)
    for sx in (-1, 1): text_mesh(f'sign_txt{sx}', 'KURO TACOS', .24, (sx * .083, 0, -.11), M_glow('FT_Neon', 0xfff2a0, 2.5), sp, .01, (math.pi / 2, 0, sx * math.pi / 2))
    wheels = []
    for sx in (-1, 1):
        for y in (-2.3, 1.2):
            wn, rot = simple_wheel(f'wheel{sx}{y}', rt, (sx * .95, y, .42), .42, .28, M_satin(), 8)
            if sx < 0: wn.rotation_euler = (0, 0, math.pi)
    D = 2.0
    clip(hc, 'serve', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.4, (0, -1.5, 0)), (D, (0, -1.5, 0))])
    rest(2.0)

# ================================================================ 9. tractor
def tractor(rt):
    red = mat('TR_Red', 0xc8161e, .2, .3, coat=.5)
    blk = M_blackmatte()
    rbox('hood', (.8, 1.6, .7), (0, -.8, 1.15), red, rt, .1)
    for i in range(10): box(f'grille{i}', (.7, .02, .02), (0, -1.61, .9 + i * .05), blk, rt)
    rbox('engine_block', (.6, 1.4, .4), (0, -.7, .65), mat('TR_Engine', 0x3a3a3a, .7, .4), rt, .05)
    stick('exhaust', (.25, -1.1, 1.5), (.25, -1.1, 2.3), .05, M_satin(), rt, 12)
    lathe('exhaust_cap', [(.05, 0), (.07, .03), (.065, .06)], (.25, -1.1, 2.3), M_satin(), rt, 12, close_top=False, close_bot=False)
    # cab with roll frame and glass
    rbox('cab_floor', (1.2, 1.2, .1), (0, .5, 1.1), blk, rt, .03)
    for sx in (-1, 1):
        for y in (-.05, 1.05): stick(f'cab_post{sx}{y}', (sx * .58, y, 1.15), (sx * .55, y, 2.6), .035, blk, rt, 8)
    rbox('cab_roof', (1.3, 1.3, .1), (0, .5, 2.65), red, rt, .05)
    for sx in (-1, 1): rbox(f'cab_glass{sx}', (.02, 1.05, 1.35), (sx * .57, .5, 1.9), mat('TR_Glass', 0xffffff, 0, .02, transm=.85), rt, .02)
    rbox('cab_glass_f', (1.1, .02, 1.35), (0, -.05, 1.9), mat('TR_Glass', 0xffffff, 0, .02, transm=.85), rt, .02)
    rbox('seat', (.5, .45, .15), (0, .7, 1.45), mat('TR_Seat', 0x1a1a1a, 0, .7), rt, .05)
    st = node('steer', rt, (0, .15, 1.75), (.9, 0, 0))
    torus('steering', .2, .02, (0, 0, 0), blk, st, 32, 8)
    for sx in (-1, 1): rbox(f'fender{sx}', (.5, 1.3, .1), (sx * .9, .7, 1.75), red, rt, .05, rot=(0, sx * .2, 0))
    text_mesh('brand', 'KURO', .2, (.41, -.8, 1.25), mat('TR_White', 0xffffff, 0, .4), rt, .005, (math.pi / 2, 0, math.pi / 2))
    # big rear lugged tyres + small fronts
    wheels = []
    for sx in (-1, 1):
        for y, R, w in ((-1.1, .45, .3), (.7, .85, .5)):
            wn = node(f'wheel{sx}{y}', rt, (sx * (.65 if y < 0 else .95), y, R)); rot = node(f'wheel_rot{sx}{y}', wn)
            torus(f'tyre{sx}{y}', R - w * .45, w * .48, (0, 0, 0), M_tyre(), rot, 48, 12, (0, math.pi / 2, 0))
            for k in range(24 if y > 0 else 16):
                a = 2 * math.pi * k / (24 if y > 0 else 16)
                lug = box(f'lug{sx}{y}{k}', (w * .45, .1, .06), (((-1) ** k) * w * .2, math.cos(a) * (R + .01), math.sin(a) * (R + .01)), M_tyre(), rot)
                lug.rotation_euler = Euler((a + math.pi / 2, 0, 0)); lug.rotation_euler.rotate_axis('Z', .6 * (-1) ** k)
            cyl(f'rim{sx}{y}', R * .55, w * .7, (-w * .35, 0, 0), mat('TR_Rim', 0xf2c21a, .3, .4), rot, 32, rot=(0, math.pi / 2, 0))
            cyl(f'hub{sx}{y}', R * .2, w * .75, (-w * .37, 0, 0), M_satin(), rot, 16, rot=(0, math.pi / 2, 0))
            wheels.append(rot)
    D = 3.0
    for r in wheels: clip(r, 'drive', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 1, -1), linear=True)

# ================================================================ 10. go-kart
def go_kart(rt):
    frame = mat('GK_Frame', 0xd8282a, .5, .3, coat=.6)
    for sx in (-1, 1): tube(f'rail{sx}', [Vector((sx * .25, -.75, .12)), Vector((sx * .35, -.4, .1)), Vector((sx * .35, .5, .1)), Vector((sx * .28, .7, .12))], .016, frame, rt, 10)
    for y in (-.7, -.2, .3, .65): stick(f'cross{y}', (-.33, y, .1), (.33, y, .1), .014, frame, rt, 8)
    rbox('floor_tray', (.55, .9, .01), (0, -.05, .09), M_satin(), rt, .005)
    loft('nose', [(-.95, .2, .1, .18), (-.85, .4, .08, .25), (-.65, .45, .08, .26)], mat('GK_Nose', 0x1aa0c8, .1, .3, coat=.6), rt, 20, .5)
    for sx in (-1, 1): rbox(f'sidepod{sx}', (.12, .6, .12), (sx * .45, .05, .14), mat('GK_Nose', 0x1aa0c8, .1, .3), rt, .05)
    sculpt('seat', [E((0, .25, .2), 1, (.18, .18, .08)), E((0, .4, .35), 1, (.17, .06, .2))], rt, mat('GK_Seat', 0x1a1a1a, 0, .3, coat=.5), .01, uv=.3)
    stick('steer_col', (0, -.4, .15), (0, -.25, .45), .012, M_satin(), rt, 8)
    sw = node('steering', rt, (0, -.25, .45), (1.0, 0, 0))
    torus('wheel_ring', .13, .015, (0, 0, 0), M_blackmatte(), sw, 32, 8, arc=math.pi * 1.6, a0=-math.pi * .3)
    stick('wheel_bar', (-.13, 0, 0), (.13, 0, 0), .01, M_blackmatte(), sw, 6)
    rbox('engine', (.2, .2, .22), (.2, .55, .25), mat('GK_Engine', 0x5a5a5e, .8, .4), rt, .03)
    stick('exhaust', (.3, .55, .25), (.35, .8, .3), .02, M_satin(), rt, 10)
    rbox('number_plate', (.2, .01, .15), (0, -.95, .25), mat('GK_White', 0xf6f6f6, 0, .4), rt, .02, rot=(.3, 0, 0))
    text_mesh('number', '07', .1, (0, -.957, .22), M_blackgloss(), rt, .003, (math.pi / 2 + .3, 0, 0))
    wheels = []
    for sx in (-1, 1):
        for y, R, w in ((-.6, .13, .13), (.6, .14, .2)):
            wn, rot = simple_wheel(f'wheel{sx}{y}', rt, (sx * .48, y, R), R, w, M_satin(), 5)
            if sx < 0: wn.rotation_euler = (0, 0, math.pi)
            wheels.append(rot)
    D = 1.0
    for r in wheels: clip(r, 'drive', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 2, -1), linear=True)
    clip(sw, 'drive', 'rotation_euler', [(0, (1.0, 0, 0)), (.3, (1.0, 0, .4)), (.7, (1.0, 0, -.4)), (D, (1.0, 0, 0))])

# ================================================================ 11. ambulance
def ambulance(rt):
    wht = mat('AM_White', 0xf6f6f4, .1, .25, coat=.8)
    red = mat('AM_Red', 0xd8282a, .1, .3, coat=.6)
    loft('cab', [(-2.9, .9, .4, 1.05), (-2.75, 1.0, .35, 1.55), (-2.2, 1.05, .35, 2.15), (-1.7, 1.05, .35, 2.2)], wht, rt, 28, .25)
    loft('cab_glass', [(-2.73, .92, 1.4, 1.5), (-2.25, 1.02, 1.5, 2.05)], M_tint(), rt, 20, .5)
    rbox('box', (2.2, 3.6, 2.4), (0, .2, 1.55), wht, rt, .06)
    for sx in (-1, 1):
        rbox(f'stripe{sx}', (.02, 5.0, .2), (sx * 1.105, -.3, 1.0), red, rt, .01)
        text_mesh(f'label{sx}', 'AMBULANCE', .3, (sx * 1.11, .2, 1.4), red, rt, .01, (math.pi / 2, 0, sx * math.pi / 2))
        rbox(f'side_win{sx}', (.02, .8, .5), (sx * 1.1, -.8, 2.1), M_tint(), rt, .05)
    rbox('cross_v', (.25, .02, .8), (0, -1.66, 2.0), red, rt, .01)
    rbox('cross_h', (.8, .02, .25), (0, -1.66, 2.0), red, rt, .01)
    rbox('chassis', (1.8, 5.6, .3), (0, -.4, .45), M_blackmatte(), rt, .05)
    # light bar + flashing beacons (scale pulse)
    rbox('lightbar', (1.5, .25, .12), (0, -2.0, 2.3), M_blackmatte(), rt, .04)
    beacons = []
    for k, (x, c) in enumerate(((-.5, 0xff1a1a), (-.17, 0x1a5aff), (.17, 0xff1a1a), (.5, 0x1a5aff))):
        rbox(f'lens{k}', (.3, .22, .1), (x, -2.0, 2.39), mat(f'AM_Lens{k}', c, 0, .1, transm=.5), rt, .03)
        g = node(f'beacon{k}', rt, (x, -2.0, 2.39)); g.scale = (.01,) * 3
        sphere(f'beacon_glow{k}', .18, (0, 0, 0), M_glow(f'AM_Glow{k}', c, 8), g, 16, 10, (1.2, 1, .6))
        beacons.append((g, k))
    # rear doors
    doors = []
    for sx in (-1, 1):
        dn = node(f'rear_door{sx}', rt, (sx * 1.08, 2.02, 1.6))
        rbox(f'rear_panel{sx}', (1.06, .04, 2.2), (-sx * .53, 0, 0), wht, dn, .03)
        rbox(f'rear_win{sx}', (.6, .02, .5), (-sx * .53, .02, .5), M_tint(), dn, .03)
        doors.append((dn, sx))
    rbox('stretcher', (.6, 1.9, .1), (.3, .6, .95), mat('AM_Mattress', 0x2a6ad8, 0, .6), rt, .04)
    for sx in (-1, 1):
        for y in (-2.0, 1.2):
            wn, rot = simple_wheel(f'wheel{sx}{y}', rt, (sx * .92, y, .4), .4, .26, M_satin(), 8)
            if sx < 0: wn.rotation_euler = (0, 0, math.pi)
    D = 1.0
    for g, k in beacons:
        on, off = (1, 1, 1), (.01, .01, .01)
        a, b = (on, off) if k % 2 == 0 else (off, on)
        clip(g, 'lights', 'scale', [(0, a), (.24, a), (.25, b), (.49, b), (.5, a), (.74, a), (.75, b), (.99, b), (D, a)])
    for dn, sx in doors:
        clip(dn, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.3, (0, 0, -sx * 1.9)), (2.0, (0, 0, -sx * 1.9))])

# ================================================================ 12. e-bike
def e_bike(rt):
    frame = mat('EB_Frame', 0x2a8a6a, .5, .3, coat=.6)
    bk = node('bike', rt, (0, 0, 0))
    R = .34
    fw, fr = spoke_wheel('front_wheel', bk, (0, -.55, R), R, .028, M_satin(), 32)
    rw, rr = spoke_wheel('rear_wheel', bk, (0, .55, R), R, .028, M_satin(), 32)
    BB = Vector((0, .05, .3)); seat = Vector((0, .25, .85)); head = Vector((0, -.42, .9))
    tube('down_tube', [head + Vector((0, 0, -.08)), BB], .03, frame, bk, 14)
    tube('top_tube', [head, seat + Vector((0, -.02, -.08))], .022, frame, bk, 12)
    tube('seat_tube', [BB, seat], .022, frame, bk, 12)
    for sx in (-1, 1):
        tube(f'chainstay{sx}', [BB + Vector((sx * .03, 0, 0)), Vector((sx * .06, .55, R))], .012, frame, bk, 8)
        tube(f'seatstay{sx}', [seat + Vector((sx * .02, 0, -.1)), Vector((sx * .06, .55, R))], .01, frame, bk, 8)
        tube(f'fork{sx}', [head + Vector((sx * .03, 0, -.05)), Vector((sx * .05, -.55, R))], .014, M_blackgloss(), bk, 10)
    rbox('battery', (.08, .32, .08), (0, -.18, .62), M_blackmatte(), bk, .02, rot=(-.6, 0, 0))
    cyl('motor_hub', .07, .08, (-.04, .55, R), M_blackmatte(), bk, 24, rot=(0, math.pi / 2, 0))
    cyl('chainring', .09, .006, (.05, BB.y, BB.z), M_satin(), bk, 40, rot=(0, math.pi / 2, 0))
    cr = node('cranks', bk, tuple(BB))
    for s in (-1, 1):
        stick(f'crank{s}', (s * .07, 0, 0), (s * .07, .0, -s * .17), .01, M_satin(), cr, 8)
        rbox(f'pedal{s}', (.09, .04, .02), (s * .11, 0, -s * .17), M_blackmatte(), cr, .005)
    tube('chain', [Vector((.05, BB.y + .09 * math.cos(a), BB.z + .09 * math.sin(a))) for a in [i * .3 for i in range(11)]] + [Vector((.05, .55, R + .04)), Vector((.05, .55, R - .04))], .004, M_satin(), bk, 4)
    sculpt('saddle', [E((0, .27, .88), 1, (.08, .14, .03)), E((0, .2, .88), 1, (.04, .08, .025))], bk, M_leather('brown'), .006, uv=.1)
    stick('stem', (0, -.42, .9), (0, -.47, 1.02), .015, M_blackgloss(), bk, 8)
    stick('handlebar', (-.3, -.47, 1.02), (.3, -.47, 1.02), .012, M_blackgloss(), bk, 8)
    for sx in (-1, 1): stick(f'grip{sx}', (sx * .22, -.47, 1.02), (sx * .32, -.47, 1.02), .017, M_leather('brown'), bk, 10)
    rbox('display', (.06, .02, .04), (0, -.48, 1.05), M_glow('EB_Disp', 0x3aff8a, .8), bk, .006)
    sphere('lamp', .035, (0, -.52, .95), mat('EB_Lamp', 0xffffff, 0, .05, emit=0xffffff, emit_s=3), bk, 16, 10)
    rbox('rack', (.16, .3, .015), (0, .5, .75), M_satin(), bk, .005)
    rbox('basket', (.3, .25, .2), (0, -.68, .95), mat('EB_Wicker', 0xc9a070, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.5), bk, .03)
    stick('kickstand', (-.04, .2, .28), (-.18, .3, 0), .01, M_satin(), bk, 6)
    D = 2.0
    for r in (fr, rr): clip(r, 'ride', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 2, -1), linear=True)
    clip(cr, 'ride', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 1, -1), linear=True)

for _k in ('supercar', 'baby_stroller', 'motor_yacht', 'private_jet', 'golf_cart', 'camper_van', 'food_truck', 'tractor', 'go_kart', 'ambulance', 'e_bike'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_supercar': supercar, 'ka_baby_stroller': baby_stroller, 'ka_motor_yacht': motor_yacht, 'ka_jet_ski': jet_ski,
          'ka_private_jet': private_jet, 'ka_golf_cart': golf_cart, 'ka_camper_van': camper_van, 'ka_food_truck': food_truck,
          'ka_tractor': tractor, 'ka_go_kart': go_kart, 'ka_ambulance': ambulance, 'ka_e_bike': e_bike}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
