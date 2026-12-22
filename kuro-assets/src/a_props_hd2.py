"""Props HD batch 2: sport motorcycle (ride: wheels spin, steer), motorcycle helmet (visor), sunglasses (fold),
diamond necklace on a velvet bust (sway), teddy bear (wave), sushi platter, tulip vase, lounge chair + ottoman,
rotary phone (dial: rotor turns, handset lifts), boombox (play: reels spin, cones pump), instant camera (eject: photo slides out),
champagne (pop: cork flies, foam rises).
run: python3 a_props_hd2.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_hero2 import sculpt as _sculpt, E, B, C

def sculpt(name, elems, parent, m, *a, **kw):
    ob = _sculpt(name, elems, parent, None, *a, **kw)
    ob.data.materials.clear()
    for f in ob.data.polygons: f.material_index = 0
    if m: ob.data.materials.append(m)
    return ob

def spin_keys(D, axis_i, base, turns=1.0, sign=1):
    out = []
    for k in range(9):
        v = list(base); v[axis_i] = base[axis_i] + sign * turns * 2 * math.pi * k / 8; out.append((D * k / 8, tuple(v)))
    return out

# ================================================================ 1. sport motorcycle
def _wheel(name, parent, loc, R, tire_w, m_rim, rear=False):
    wn = node(name, parent, loc)
    rot = node(name + '_rot', wn)             # spins about local x
    # tire: lathe profile around x axis (build around z, then rotate)
    tw = tire_w
    prof = [(R - .055, -tw * .42), (R - .03, -tw * .5), (R - .008, -tw * .44), (R, -tw * .25), (R + .002, 0), (R, tw * .25), (R - .008, tw * .44), (R - .03, tw * .5), (R - .055, tw * .42)]
    t = lathe(name + '_tire', prof, (0, 0, 0), mat('MC_Tire', 0x141414, 0, .75, ntex='asphalt_nrm.jpg', nstr=.3), rot, 96, close_top=False, close_bot=False)
    t.rotation_euler = (0, math.pi / 2, 0)
    # tread grooves
    # rim barrel + 5 split spokes + hub
    lathe(name + '_rim', [(R - .058, -tw * .4), (R - .05, -tw * .42), (R - .05, tw * .42), (R - .058, tw * .4), (R - .062, 0)], (0, 0, 0), m_rim, rot, 96, close_top=False, close_bot=False).rotation_euler = (0, math.pi / 2, 0)
    cyl(name + '_hub', .045, tw * .5, (-tw * .25, 0, 0), m_rim, rot, 40, rot=(0, math.pi / 2, 0))
    for k in range(5):
        a = 2 * math.pi * k / 5
        for d in (-.12, .12):
            p0 = Vector((0, math.cos(a + d * .4) * .04, math.sin(a + d * .4) * .04))
            p1 = Vector((0, math.cos(a + d) * (R - .055), math.sin(a + d) * (R - .055)))
            s = stick(f'{name}_spoke{k}{d}', tuple(p0), tuple(p1), .009, m_rim, rot, 10); s.scale = (1, 1.0, 1)
    # brake disc(s) with holes (as dark dots) — fixed to the wheel
    for side in ((-1, 1) if not rear else (1,)):
        dz = side * tw * .3
        d = lathe(f'{name}_disc{side}', [(.07, -.0025), (R * .55, -.0025), (R * .55, .0025), (.07, .0025)], (0, 0, 0), M_satin(), rot, 64)
        d.rotation_euler = (0, math.pi / 2, 0); d.location = (dz, 0, 0)
        for i in range(24):
            a = 2 * math.pi * i / 24; rr = R * .44 + (i % 2) * .012
            cyl(f'{name}_hole{side}_{i}', .0035, .006, (dz - .003, math.cos(a) * rr, math.sin(a) * rr), mat('MC_Hole', 0x101010, 0, .6), rot, 8, rot=(0, math.pi / 2, 0))
        # caliper (doesn't spin)
        rbox(f'{name}_caliper{side}', (.03, .05, .08), (dz + side * .012, -R * .3, R * .38), mat('MC_Caliper', 0xd4202a, .3, .3), wn, .008)
    return wn, rot

def sport_motorcycle(rt):
    paint = mat('MC_Paint', 0x0d3fa8, .4, .18, coat=1)        # racing blue
    white = mat('MC_White', 0xf2f2f2, .1, .2, coat=1)
    frame_m = mat('MC_Frame', 0x2a2b2e, .8, .35)
    rim_m = mat('MC_Rim', 0x202022, .6, .3)
    R = .31; WB = 1.42
    fw, fr = _wheel('front_wheel', rt, (0, -WB / 2, R), R, .12, rim_m)
    rw, rr = _wheel('rear_wheel', rt, (0, WB / 2, R), R, .19, rim_m, True)
    # steering assembly (fork + bars + headlight cowl) pivots at the steering head
    head = Vector((0, -WB / 2 + .25, .82))
    st = node('steer', rt, tuple(head), (-.42, 0, 0))
    for sx in (-1, 1):
        stick(f'fork_up{sx}', (sx * .09, 0, .06), (sx * .09, 0, -.3), .028, mat('MC_ForkGold', 0xc9a24a, 1, .2), st, 24)
        stick(f'fork_lo{sx}', (sx * .09, 0, -.3), (sx * .09, 0, -.62), .033, M_blackgloss(), st, 24)
        stick(f'clipon{sx}', (sx * .09, 0, .05), (sx * .3, .06, .04), .012, M_satin(), st, 12)
        rbox(f'grip{sx}', (.11, .034, .034), (sx * .33, .065, .04), M_rubber(), st, .01).rotation_euler = (0, 0, sx * .2)
        stick(f'lever{sx}', (sx * .27, .03, .05), (sx * .38, -.02, .05), .005, M_satin(), st, 8)
    rbox('triple_clamp', (.24, .07, .03), (0, 0, .06), M_satin(), st, .01)
    cyl('dash', .06, .02, (0, .03, .1), M_blackgloss(), st, 32, rot=(-.6, 0, 0))
    cyl('dash_screen', .05, .003, (0, .021, .113), mat('MC_Screen', 0x0a1420, .2, .1, emit=0x2aa8ff, emit_s=.8), st, 32, rot=(-.6, 0, 0))
    # round headlight in a small cowl (naked streetfighter style)
    hl = lathe('headlight_bucket', [(0, -.07), (.075, -.05), (.085, 0), (.08, .01), (0, .01)], (0, -.12, -.06), M_blackgloss(), st, 48)
    hl.rotation_euler = (math.pi / 2, 0, 0)
    lathe('headlight_lens', [(0, 0), (.075, 0), (.06, .02), (0, .028)], (0, -.12, -.06), mat('MC_Headlamp', 0xffffff, 0, .05, emit=0xe8f2ff, emit_s=3), st, 48).rotation_euler = (math.pi / 2, 0, 0)
    torus('headlight_ring', .079, .006, (0, -.131, -.06), M_chrome(), st, 48, 8, (math.pi / 2, 0, 0))
    for sx in (-1, 1):
        stick(f'mirror_arm{sx}', (sx * .2, .05, .06), (sx * .26, .05, .2), .006, M_blackgloss(), st, 8)
        sphere(f'mirror{sx}', .045, (sx * .27, .05, .21), M_blackgloss(), st, 24, 12, (1.0, .35, .6))
        sphere(f'indicator{sx}', .014, (sx * .11, -.09, -.02), mat('MC_Amber', 0xffa010, 0, .2, emit=0xff9010, emit_s=1), st, 12, 8, (1.6, 1, 1))
    rbox('flyscreen', (.16, .012, .1), (0, -.09, .05), mat('MC_Screen2', 0x2a3440, .2, .05, coat=1), st, .02, rot=(-.5, 0, 0))
    stick('front_fender', (0, -.13, -.62), (0, .1, -.6), .05, paint, st, 16).scale = (1.3, 1, .35)
    fw.parent = st; fw.location = (0, -(head.y - (-WB / 2)) * 0 + 0, 0)
    # place front wheel at fork bottom in steer space
    fw.location = (0, 0, -.64); fw.rotation_euler = (.42, 0, 0)
    # frame (twin spar) + swingarm
    pivot = Vector((0, .2, .42))
    for sx in (-1, 1):
        pts = bezier_pts([(sx * .12, head.y + .05, head.z - .05), (sx * .2, -.1, .72), (sx * .18, .1, .55), (sx * .12, pivot.y, pivot.z)], 18)
        tube(f'spar{sx}', pts, .035, frame_m, rt, 12).scale = (1, 1, 1)
        stick(f'swingarm{sx}', (sx * .11, pivot.y, pivot.z), (sx * .11, WB / 2, R), .03, frame_m, rt, 14).scale = (1, 1.6, 1)
    cyl('pivot_bolt', .03, .3, (-.15, pivot.y, pivot.z), M_satin(), rt, 24, rot=(0, math.pi / 2, 0))
    # engine block: cylinders, crankcase, cooling fins
    eng = mat('MC_Engine', 0x2c2d30, .7, .4)
    rbox('crankcase', (.3, .38, .22), (0, -.05, .36), eng, rt, .03)
    rbox('cyl_block', (.32, .18, .22), (0, -.2, .55), eng, rt, .02, rot=(-.4, 0, 0))
    for i in range(6):
        rbox(f'fin{i}', (.34, .19, .006), (0, -.2 - i * .006, .47 + i * .028), eng, rt, .002, 1, (-.4, 0, 0))
    rbox('cam_cover', (.3, .14, .05), (0, -.27, .69), M_satin(), rt, .015, rot=(-.4, 0, 0))
    cyl('clutch_cover', .1, .03, (.15, -.02, .36), M_satin(), rt, 48, rot=(0, math.pi / 2, 0), bev=.006)
    rbox('radiator', (.36, .05, .26), (0, -.36, .5), mat('MC_Rad', 0x18191b, .6, .5, ntex='rack_front.jpg'), rt, .01, rot=(-.3, 0, 0))
    # exhaust headers + underslung can + side muffler
    for k, x in enumerate((-.09, -.03, .03, .09)):
        tube(f'header{k}', bezier_pts([(x, -.3, .55), (x, -.42, .35), (x * .6, -.3, .16), (x * .3, -.05, .14)], 16), .02, mat('MC_Header', 0x6a4a3a, 1, .3), rt, 12)
    tube('link_pipe', bezier_pts([(0, -.05, .14), (.05, .1, .14), (.15, .25, .3), (.17, .45, .45)], 16), .035, M_satin(), rt, 16)
    m = lathe('muffler', [(0, 0), (.05, 0), (.065, .03), (.065, .32), (.055, .36), (0, .36)], (0, 0, 0), mat('MC_Ti', 0x8a8e96, 1, .25, rtex='brushed_rgh.jpg'), rt, 40)
    m.location = (.18, .4, .43); m.rotation_euler = (-math.pi / 2 + .35, 0, 0)
    cyl('muffler_tip', .04, .03, (.18, .74, .55), mat('MC_Carbon', 0x111111, .4, .3), rt, 32, rot=(-math.pi / 2 + .35, 0, 0))
    # fuel tank, side fairings, tail, seat (sculpted)
    tank = sculpt('tank', [E((0, -.15, .86), .2, (.85, 1.2, .5)), E((0, .02, .82), .17, (.95, .9, .45))], rt, paint, .008, uv=.3)
    rbox('belly_pan', (.24, .36, .06), (0, -.12, .2), white, rt, .025, rot=(.1, 0, 0))
    tail = sculpt('tail', [E((0, .5, .82), .16, (.7, 1.6, .45)), E((0, .7, .88), .07, (.9, 1.8, .55))], rt, paint, .008, uv=.3)
    seat = sculpt('seat', [E((0, .25, .86), .14, (.95, 1.6, .28))], rt, mat('MC_Seat', 0x151515, 0, .7, ntex='leather_black_nrm.jpg', nstr=.6), .007, uv=.2)
    rbox('tail_light', (.1, .02, .03), (0, .89, .86), mat('MC_TailLED', 0xff1010, 0, .3, emit=0xff1a10, emit_s=3), rt, .008, rot=(.4, 0, 0))
    for sx in (-1, 1):
        stick(f'footpeg{sx}', (sx * .14, .25, .4), (sx * .24, .25, .4), .012, M_satin(), rt, 10)
        rbox(f'heelguard{sx}', (.01, .12, .08), (sx * .16, .27, .45), M_satin(), rt, .006)
    # race number decal
    for sx in (-1, 1):
        text_mesh(f'number{sx}', '27', .07, (sx * (.15 + .04), -.3, .7), mat('MC_Decal', 0xffcc00, 0, .3), rt, .001, (math.pi / 2, 0, sx * math.pi / 2))
    stick('kickstand', (-.13, .12, .32), (-.3, .02, .005), .012, M_satin(), rt, 10)
    # clip 'ride': both wheels spin, steering wiggle
    D = 2.0
    clip(fr, 'ride', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 3, -1), linear=True)
    clip(rr, 'ride', 'rotation_euler', spin_keys(D, 0, (0, 0, 0), 3, -1), linear=True)
    clip(st, 'ride', 'rotation_euler', [(0, (-.42, 0, 0)), (.5, (-.42, 0, .15)), (1.5, (-.42, 0, -.15)), (D, (-.42, 0, 0))])

# ================================================================ 2. motorcycle helmet
def moto_helmet(rt):
    shell = mat('HL_Shell', 0xf0f0ee, .1, .15, coat=1)
    stripe = mat('HL_Stripe', 0xd61a1f, .2, .2, coat=1)
    C0 = Vector((0, .01, .14)); RX, RY, RZ = .122, .15, .14
    sculpt('shell', [E(tuple(C0), 1, (RX, RY, RZ)), E((0, -.06, .06), 1, (.108, .1, .085)),
                     E((0, .0, -.04), 1, (.16, .2, .07), None, True, 2.0),
                     E((0, .0, .02), 1, (.075, .095, .07), None, True, 2.0),
                     E((0, -.16, .115), 1, (.095, .06, .038), None, True, 2.0)], rt, shell, .004, uv=.2, smooth_it=10)
    def on_shell(az, el, off=.0, sx=1.0):
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        return C0 + Vector((d.x * (RX + off), d.y * (RY + off), d.z * (RZ + off)))
    # twin racing stripes over the crown (front to back)
    for az in (-.16, .16):
        pts = [on_shell(az * (1 - .3 * abs(math.sin(e))), e, .003) for e in [math.radians(34 + 130 * i / 30) for i in range(31)]]
        tube(f'stripe{az}', pts, .009, stripe, rt, 10).scale = (1, 1, 1)
    # visor: shell patch over the eye port, hinged at the side pivots
    piv = C0 + Vector((0, 0, -.01))
    vz = node('visor', rt, tuple(piv))
    NU, NV = 28, 12; verts, faces = [], []
    for i in range(NU + 1):
        az = math.radians(-78 + 156 * i / NU)
        for j in range(NV + 1):
            el = math.radians(-14 + 42 * j / NV)
            p = on_shell(az, el, .007) - piv; verts.append(tuple(p))
    for i in range(NU):
        for j in range(NV):
            a = i * (NV + 1) + j; faces.append((a, a + NV + 1, a + NV + 2, a + 1))
    v = mesh_obj('visor_shell', verts, faces, mat('HL_Visor', 0x1a2430, .7, .02, coat=1), vz, smooth=True); solidify(v, .003, 1)
    for sx in (-1, 1):
        p = on_shell(sx * math.radians(88), math.radians(5), .008) - piv
        cyl(f'visor_pivot{sx}', .02, .008, tuple(p - Vector((.004 if sx > 0 else -.004, 0, 0)) - Vector((0, 0, 0))), M_blackgloss(), vz, 32, rot=(0, math.pi / 2, 0))
    rbox('visor_tab', (.03, .01, .008), tuple(on_shell(math.radians(-35), math.radians(-14), .012) - piv), M_blackgloss(), vz, .003)
    # chin vent, rear spoiler, exhaust vents, neck roll
    cv = on_shell(0, math.radians(-38), .0)
    rbox('chin_vent', (.06, .02, .03), tuple(cv + Vector((0, -.012, .02))), M_blackmatte(), rt, .006, rot=(.5, 0, 0))
    sp = on_shell(math.pi, math.radians(30), .0)
    rbox('spoiler', (.11, .045, .018), tuple(sp + Vector((0, .01, .0))), M_blackmatte(), rt, .008, rot=(-.6, 0, 0))
    tv = on_shell(0, math.radians(65), .002)
    rbox('top_vent', (.05, .04, .012), tuple(tv), M_blackmatte(), rt, .005, rot=(.45, 0, 0))
    lathe('neck_roll', [(.09, 0), (.1, .008), (.098, .022), (.085, .02)], (0, .015, -.005), mat('HL_Pad', 0x202020, 0, .9, ntex='fabric_gray_nrm.jpg'), rt, 48).scale = (1.1, 1.3, 1)
    text_mesh('brand', 'KURO', .02, tuple(on_shell(math.radians(90), math.radians(10), .002) + Vector((.001, .02, 0))), mat('HL_Logo', 0x111111, 0, .4), rt, .0005, (math.pi / 2, 0, math.pi / 2))
    D = 1.6
    clip(vz, 'visor', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.9, (.75, 0, 0)), (D, (.75, 0, 0))])

# ================================================================ 3. sunglasses (aviator)
def sunglasses(rt):
    g = M_gold(); lens = mat('SG_Lens', 0x2a3a24, .5, .02, transm=.4, coat=1)
    def lens_pts(n=36):
        out = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x = math.cos(a) * .029; z = math.sin(a) * .024
            if z < 0: z *= 1.15; x *= 1 - .12 * (-z / .028)
            out.append((x + (.004 if z < 0 else 0), z))
        return out
    P = lens_pts()
    for sx in (-1, 1):
        lp = [(sx * .034 + sx * x, z) for x, z in P]
        if sx < 0: lp = lp[::-1]
        l = extrude_shape(f'lens{sx}', lp, .002, lens, rt); l.location = (0, 0, .03)
        ring = [Vector((sx * .034 + sx * x * 1.04, 0, .03 + z * 1.04)) for x, z in P]
        tube(f'rim{sx}', ring, .0012, g, rt, 8, closed=True)
        stick(f'pad_arm{sx}', (sx * .008, 0, .03), (sx * .012, .01, .018), .0006, g, rt, 6)
        sphere(f'nose_pad{sx}', .005, (sx * .012, .012, .016), mat('SG_Pad', 0xffffff, 0, .2, transm=.6), rt, 16, 8, (.4, 1, 1.4))
    tube('bridge_top', bezier_pts([(-.03, 0, .053), (-.01, 0, .057), (.01, 0, .057), (.03, 0, .053)], 14), .0012, g, rt, 8)
    tube('bridge_lo', bezier_pts([(-.007, 0, .043), (-.004, 0, .048), (.004, 0, .048), (.007, 0, .043)], 10), .0011, g, rt, 8)
    temples = []
    for sx in (-1, 1):
        hinge = node(f'hinge{sx}', rt, (sx * .066, 0, .046))
        cyl(f'hinge_barrel{sx}', .0018, .006, (0, 0, -.003), g, hinge, 12)
        tp = [Vector((0, 0, 0)), Vector((sx * .002, .03, 0)), Vector((sx * .003, .1, -.002)), Vector((sx * .0, .125, -.018)), Vector((-sx * .004, .138, -.035))]
        tube(f'temple{sx}', tp, .0011, g, hinge, 8)
        tube(f'tip{sx}', tp[2:], .0022, mat('SG_Tip', 0x1a1410, 0, .4), hinge, 10)
        temples.append((hinge, sx))
    D = 1.6
    for h, sx in temples:
        clip(h, 'fold', 'rotation_euler', [(0, (0, 0, 0)), (.3 + (sx > 0) * .25, (0, 0, 0)), (.8 + (sx > 0) * .25, (0, 0, sx * 1.52)), (D, (0, 0, sx * 1.52))])

# ================================================================ 4. diamond necklace on a velvet bust
def diamond_necklace(rt):
    velvet = mat('DN_Velvet', 0x15151c, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=.7)
    from mathutils.bvhtree import BVHTree
    bust = sculpt('bust', [E((0, 0, .1), 1, (.13, .06, .1)), E((0, 0, .19), 1, (.042, .04, .075)),
                           E((0, 0, .29), 1, (.2, .2, .03), None, True, 2.0), E((0, 0, -.03), 1, (.2, .2, .04), None, True, 2.0)], rt, velvet, .003, uv=.2)
    lathe('base', [(0, 0), (.1, 0), (.105, .01), (.09, .02), (0, .02)], (0, -.0, -.0), M_walnut(), rt, 64)
    bust.location.z += .02
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = bust.evaluated_get(dg).to_mesh()
    bvh = BVHTree.FromPolygons([tuple(bust.matrix_world @ v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    bust.evaluated_get(dg).to_mesh_clear()
    plat = mat('DN_Platinum', 0xe6e8ec, 1, .1)
    dia = mat('DN_Diamond', 0xffffff, 0, 0, transm=1, ior=2.42)
    pts, nrm = [], []
    for i in range(41):
        a = math.radians(-115 + 230 * i / 40)
        z = .205 - .06 * math.cos(a) ** 2
        d = Vector((math.sin(a), -math.cos(a), 0))
        o = Vector((0, 0, z)) + d * .3
        h = bvh.ray_cast(o, -d)
        if h[0] is None: continue
        pts.append(h[0] + h[1] * .003); nrm.append(h[1])
    for i, (p, n) in enumerate(zip(pts, nrm)):
        s = .0042 if i % 2 == 0 else .0032
        st = node(f'stone{i}', rt, tuple(p)); st.rotation_euler = Vector((0, 0, 1)).rotation_difference(n).to_euler()
        cyl(f'setting{i}', s * 1.15, .002, (0, 0, -.002), plat, st, 12)
        lathe(f'gem{i}', [(0, -s * .9), (s, 0), (s * .62, s * .32), (0, s * .32)], (0, 0, 0), dia, st, 8, smooth=False)
    mid = len(pts) // 2
    # pendant: pear-shaped drop on a bail, sways
    pd = node('pendant', rt, tuple(pts[mid] + nrm[mid] * .004 + Vector((0, 0, -.004))))
    torus('bail', .004, .001, (0, 0, -.004), plat, pd, 16, 6, (0, math.pi / 2, 0))
    gem = lathe('pear', [(0, -.035), (.007, -.03), (.0125, -.02), (.012, -.011), (.008, -.006), (0, -.004)], (0, 0, 0), dia, pd, 10, smooth=False)
    lathe('pear_bezel', [(.0127, -.021), (.0132, -.021), (.0132, -.019), (.0127, -.019)], (0, 0, 0), plat, pd, 32)
    gem.location = (0, -.002, 0)
    # earrings beside the bust
    for sx in (-1, 1):
        e = node(f'earring{sx}', rt, (sx * .065, -.06, .021))
        lathe(f'stud{sx}', [(0, 0), (.006, .004), (.004, .007), (0, .007)], (0, 0, 0), dia, e, 8, smooth=False)
        cyl(f'stud_set{sx}', .0062, .002, (0, 0, -.0005), plat, e, 16)
    D = 2.4
    clip(pd, 'sway', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, .18, 0)), (1.2, (0, 0, 0)), (1.8, (0, -.18, 0)), (D, (0, 0, 0))])

# ================================================================ 5. teddy bear
def teddy_bear(rt):
    fur = mat('TB_Fur', 0xb07a45, 0, .95, tex='fabric_red_col.jpg', ntex='fabric_red_nrm.jpg', nstr=1.4)
    fur = mat('TB_Fur2', 0xc08a52, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.6)
    pad = mat('TB_Pad', 0xead2ae, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8)
    body = sculpt('body', [E((0, 0, .13), .1, (.95, .82, 1.15)), E((0, -.01, .08), .1, (1.05, .9, .8))], rt, fur, .004, uv=.15)
    for sx in (-1, 1):
        sculpt(f'leg{sx}', [E((sx * .055, -.05, .045), .045, (.95, 1.6, .9)), E((sx * .06, -.11, .05), .045, (1.0, .7, 1.15))], rt, fur, .004, uv=.15)
        sphere(f'foot_pad{sx}', .032, (sx * .06, -.143, .05), pad, rt, 24, 12, (1, .2, 1.2))
    head = node('head', rt, (0, -.01, .26))
    sculpt('head_ball', [E((0, 0, .06), .085, (1.0, .92, .95)), E((0, -.07, .035), .045, (1.0, .9, .75))], head, fur, .004, uv=.15)
    sphere('muzzle', .036, (0, -.088, .032), pad, head, 24, 12, (1.05, .8, .75))
    sphere('nose', .012, (0, -.115, .045), mat('TB_Nose', 0x1d120c, 0, .3, coat=.8), head, 20, 10, (1.3, .8, .9))
    tube('mouth', bezier_pts([(-.012, -.115, .02), (-.005, -.119, .014), (.005, -.119, .014), (.012, -.115, .02)], 10), .0015, mat('TB_Thread', 0x1d120c, 0, .7), head, 6)
    stick('mouth_line', (0, -.117, .036), (0, -.118, .018), .0014, mat('TB_Thread', 0x1d120c, 0, .7), head, 6)
    for sx in (-1, 1):
        sphere(f'eye{sx}', .011, (sx * .033, -.075, .075), mat('TB_Eye', 0x0a0606, 0, .05, coat=1), head, 20, 10)
        sphere(f'eye_hl{sx}', .0025, (sx * .03, -.085, .08), M_glow('TB_EyeHL', 0xffffff, 1.5), head, 8, 6)
        sphere(f'ear{sx}', .035, (sx * .065, .0, .13), fur, head, 24, 12, (1, .5, 1))
        sphere(f'ear_in{sx}', .023, (sx * .065, -.014, .128), pad, head, 20, 10, (1, .3, 1))
    # bow tie
    bw = node('bow', rt, (0, -.075, .225))
    for sx in (-1, 1): sphere(f'bow_wing{sx}', .03, (sx * .028, 0, 0), mat('TB_Bow', 0xb3121f, 0, .4, coat=.4), bw, 20, 10, (1, .4, .65))
    sphere('bow_knot', .013, (0, -.004, 0), mat('TB_Bow', 0xb3121f, 0, .4, coat=.4), bw, 16, 8)
    arms = []
    for sx in (-1, 1):
        sh = node(f'arm{sx}', rt, (sx * .085, -.01, .19))
        sculpt(f'arm_mesh{sx}', [E((sx * .03, -.02, -.04), .04, (.85, .85, 1.7)), E((sx * .04, -.035, -.09), .035, (.95, .95, .95))], sh, fur, .004, uv=.15)
        sphere(f'paw_pad{sx}', .02, (sx * .046, -.06, -.095), pad, sh, 16, 8, (1, .3, 1))
        arms.append(sh)
    # stitched seam down the tummy
    for i in range(10): box(f'stitch{i}', (.006, .002, .0012), (0, -.088 + 0 * i, .08 + i * .015), mat('TB_Thread', 0x1d120c, 0, .7), rt, rot=(0, 0, .6 * (-1) ** i))
    D = 2.0
    a = arms[1]
    clip(a, 'wave', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, -2.3, 0)), (.6, (0, -2.0, .3)), (.9, (0, -2.3, -.2)), (1.2, (0, -2.0, .3)), (1.5, (0, -2.3, 0)), (D, (0, 0, 0))])
    clip(head, 'wave', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, .22, 0)), (1.4, (0, .22, 0)), (D, (0, 0, 0))])

# ================================================================ 6. sushi platter
def sushi_platter(rt):
    rice = mat('SU_Rice', 0xffffff, 0, .7, tex='rice_col.jpg', ntex='rice_nrm.jpg', nstr=1.0)
    salmon = mat('SU_Salmon', 0xf27a45, 0, .35, coat=.4, ntex='porkbelly_nrm.jpg', nstr=.5)
    tuna = mat('SU_Tuna', 0xb3182a, 0, .3, coat=.5, ntex='porkbelly_nrm.jpg', nstr=.4)
    egg = mat('SU_Tamago', 0xf2c632, 0, .55, ntex='bread_nrm.jpg', nstr=.3)
    shrimp = mat('SU_Ebi', 0xf6a68a, 0, .35, coat=.4)
    nori = mat('SU_Nori', 0x10180e, 0, .6, tex='seaweed_col.jpg', ntex='seaweed_nrm.jpg')
    # wooden geta board
    rbox('board', (.42, .2, .025), (0, 0, .035), M_walnut(), rt, .004)
    for sx in (-1, 1): rbox(f'board_leg{sx}', (.03, .2, .025), (sx * .16, 0, .0125), M_walnut(), rt, .003)
    rnd = random.Random(3)
    def nigiri(name, x, y, rz, top_m, stripe=False):
        nd = node(name, rt, (x, y, .0475), (0, 0, rz))
        sculpt(name + '_rice', [E((0, 0, .012), .024, (.75, 1.45, .55)), E((0, .0, .02), .02, (.7, 1.3, .4))], nd, rice, .0025, uv=.03)
        bm = bmesh.new()
        nu, nv = 14, 6
        for i in range(nu + 1):
            for j in range(nv + 1):
                y = -.042 + .084 * i / nu; xx = -.018 + .036 * j / nv
                z = .028 + .006 * math.cos(math.pi * xx / .036) - .004 * (abs(y) / .042) ** 3
                bm.verts.new((xx, y, z))
        bm.verts.ensure_lookup_table()
        for i in range(nu):
            for j in range(nv):
                a = i * (nv + 1) + j
                bm.faces.new((bm.verts[a], bm.verts[a + nv + 1], bm.verts[a + nv + 2], bm.verts[a + 1]))
        sl = from_bm(name + '_topping', bm, top_m, nd); solidify(sl, .006, -1); subsurf(sl, 1); shade(sl, True, 0)
        if stripe:
            for k in range(5):
                box(f'{name}_fat{k}', (.034, .0018, .0008), (0, -.03 + k * .015, .0355), mat('SU_Fat', 0xffe2cc, 0, .3), nd, rot=(0, 0, .5))
    nigiri('salmon1', -.15, -.04, .1, salmon, True); nigiri('salmon2', -.1, -.045, .05, salmon, True)
    nigiri('tuna1', -.05, -.045, -.05, tuna); nigiri('tuna2', .0, -.04, .08, tuna)
    nigiri('tamago', .05, -.045, .0, egg)
    band = node('tamago_band', rt, (.05, -.045, .0475))
    rbox('tamago_nori', (.05, .012, .001), (0, 0, .0355), nori, band, .0004)
    # maki rolls (cut), 6 pieces
    for k in range(6):
        x = -.15 + k * .034; y = .05
        mk = node(f'maki{k}', rt, (x, y, .0475))
        cyl(f'maki_nori{k}', .016, .028, (0, 0, 0), nori, mk, 32)
        cyl(f'maki_rice{k}', .0145, .0283, (0, 0, 0), rice, mk, 32)
        cyl(f'maki_fill{k}', .006, .0286, (.002 * (-1) ** k, 0, 0), [salmon, tuna][k % 2], mk, 16)
        cyl(f'maki_cuc{k}', .003, .0287, (-.005, .004, 0), mat('SU_Cucumber', 0x3f8a2a, 0, .4), mk, 12)
    # wasabi + pickled ginger + soy dish
    sculpt('wasabi', [E((.16, -.04, .055), .013, (1, 1, .8)), E((.165, -.035, .062), .008, (1, 1, 1))], rt, mat('SU_Wasabi', 0x8cb33a, 0, .7, ntex='concrete_nrm.jpg', nstr=.5), .002, uv=.03)
    for k in range(6):
        p = sphere(f'ginger{k}', .014, (.16 + rnd.uniform(-.012, .012), .03 + rnd.uniform(-.012, .012), .049 + k * .002), mat('SU_Ginger', 0xf4c2b8, 0, .3, transm=.3), rt, 20, 10, (1, .9, .12))
        p.rotation_euler = (rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 0)
    sd = node('soy_dish', rt, (.27, .02, 0))
    lathe('soy_bowl', [(0, 0), (.03, 0), (.045, .015), (.043, .016), (.028, .004), (0, .004)], (0, 0, 0), mat('SU_Porcelain', 0xf5f3ee, 0, .15, coat=.6), sd, 48)
    lathe('soy', [(0, .006), (.034, .006), (0, .0062)], (0, 0, 0), mat('SU_Soy', 0x1a0a05, 0, .05, coat=1), sd, 48)
    # chopsticks on a rest
    for k, dx in enumerate((-.006, .006)):
        stick(f'chopstick{k}', (.2 + dx, -.08, .012), (.2 + dx * 2.2, .13, .01), .0032, mat('SU_Lacquer', 0x2a0a0a, 0, .2, coat=1), rt, 8)
    rbox('chop_rest', (.03, .012, .01), (.2, -.06, .005), mat('SU_Ceramic', 0x3a5a7a, 0, .3, coat=.5), rt, .004)

# ================================================================ 7. tulip vase
def tulip_vase(rt):
    gl = mat('TV_Glass', 0xffffff, 0, .02, transm=1, ior=1.47)
    water = mat('TV_Water', 0xe6f2f0, 0, .01, transm=1, ior=1.33)
    lathe('vase', [(0, 0), (.055, 0), (.06, .01), (.05, .08), (.035, .15), (.033, .2), (.04, .23), (.037, .23), (.03, .2), (.032, .15), (.047, .08), (.052, .012), (0, .01)], (0, 0, 0), gl, rt, 64)
    lathe('water', [(0, .011), (.051, .012), (.046, .08), (.033, .13), (0, .13)], (0, 0, 0), water, rt, 48)
    rnd = random.Random(5)
    stem_m = mat('TV_Stem', 0x4c7a2e, 0, .45, coat=.2)
    leaf_m = mat('TV_Leaf', 0x5a8a38, 0, .5, coat=.2, double=True)
    cols = [0xe8264a, 0xf2a6c2, 0xffd23a, 0xe8264a, 0xf6f2ea, 0xf2a6c2, 0xe8264a]
    heads = []
    for k in range(7):
        a = 2 * math.pi * k / 7 + rnd.uniform(-.2, .2); lean = rnd.uniform(.12, .32)
        base = Vector((math.cos(a) * .012, math.sin(a) * .012, .02))
        top = Vector((math.cos(a) * (.04 + lean * .3), math.sin(a) * (.04 + lean * .3), .38 + rnd.uniform(-.05, .04)))
        mid = base.lerp(top, .5) + Vector((math.cos(a) * .02, math.sin(a) * .02, 0))
        tube(f'stem{k}', bezier_pts([tuple(base), tuple(base.lerp(mid, .7)), tuple(mid), tuple(top)], 20), .0035, stem_m, rt, 8)
        hd = node(f'tulip{k}', rt, tuple(top))
        d = (top - mid).normalized(); hd.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
        pm = mat(f'TV_Petal{k}', cols[k], 0, .45, coat=.15, double=True)
        for i in range(6):
            pa = 2 * math.pi * i / 6 + (i >= 3) * math.pi / 3
            r_in = .011 if i < 3 else .015
            p = sphere(f'petal{k}_{i}', 1, (0, 0, 0), pm, hd, 20, 12, (.014, .006, .03))
            p.location = (math.cos(pa) * r_in * .55, math.sin(pa) * r_in * .55, .028)
            p.rotation_euler = Euler((0, 0, pa + math.pi / 2)); p.rotation_euler.rotate_axis('X', .16 if i < 3 else .3)
        heads.append(hd)
        # long leaf
        lp = [base + Vector((0, 0, .1)), base + Vector((math.cos(a + .5) * .05, math.sin(a + .5) * .05, .2)), base + Vector((math.cos(a + .6) * .09, math.sin(a + .6) * .09, .24))]
        if k % 2 == 0:
            verts, faces = [], []
            cp = bezier_pts([tuple(lp[0]), tuple(lp[1]), tuple(lp[1]), tuple(lp[2])], 12)
            side = Vector((-math.sin(a + .5), math.cos(a + .5), 0))
            for i, c in enumerate(cp):
                w = .016 * math.sin(math.pi * min(1, i / 12 + .08))
                verts += [tuple(c - side * w), tuple(c + side * w + Vector((0, 0, .004)))]
                if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
            mesh_obj(f'leaf{k}', verts, faces, leaf_m, rt, smooth=True)
    D = 3.0
    for k, h in enumerate(heads):
        r0 = h.rotation_euler[:]
        clip(h, 'sway', 'rotation_euler', [(0, r0), (D / 4 + k * .05, (r0[0] + .06, r0[1], r0[2])), (D * .75, (r0[0] - .06, r0[1], r0[2])), (D, r0)])

# ================================================================ 8. lounge chair + ottoman (mid-century)
def lounge_chair(rt):
    ply = mat('LC_Rosewood', 0xffffff, 0, .25, tex='wood_walnut_col.jpg', rtex='wood_walnut_rgh.jpg', ntex='wood_walnut_nrm.jpg', coat=.8)
    lea = M_leather('black')
    alu = mat('LC_Alu', 0x1a1a1a, .8, .35)
    def shell(name, w, h, d, loc, tilt, parent, cush_z=.05):
        nd = node(name, parent, loc, (tilt, 0, 0))
        verts, faces = [], []
        NU, NV = 16, 10
        for i in range(NU + 1):
            u = i / NU
            for j in range(NV + 1):
                v = j / NV
                x = (v - .5) * w; y = -d * (1 - math.cos(math.pi * (v - .5))) * .5 * 1.6
                z = u * h
                verts.append((x * (1 - .08 * (u - .5) ** 2), y + .02 * math.sin(math.pi * u), z))
        for i in range(NU):
            for j in range(NV):
                a = i * (NV + 1) + j
                faces.append((a, a + 1, a + NV + 2, a + NV + 1))
        s = mesh_obj(name + '_ply', verts, faces, ply, nd, smooth=True); solidify(s, .012, 1); bevel(s, .003, 2); uv_box(s, .4)
        c = rbox(name + '_cushion', (w * .86, .07, h * .9), (0, -.05, h * .5), lea, nd, .03, 4)
        # tufting buttons and pleats
        for r in range(3):
            for q in (-1, 1):
                sphere(f'{name}_tuft{r}{q}', .008, (q * w * .2, -.087, h * (.25 + r * .25)), lea, nd, 12, 8, (1, .5, 1))
            box(f'{name}_pleat{r}', (w * .82, .004, .006), (0, -.086, h * (.12 + r * .25 + .125)), mat('LC_Pleat', 0x050505, 0, .8), nd)
        return nd
    # base: 5-star swivel aluminium base
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 2
        stick(f'star{k}', (0, 0, .12), (math.cos(a) * .32, math.sin(a) * .32, .03), .018, alu, rt, 10).scale = (1, 1, 1)
        cyl(f'glide{k}', .015, .012, (math.cos(a) * .32, math.sin(a) * .32, 0), M_satin(), rt, 16)
    cyl('column', .03, .14, (0, 0, .1), alu, rt, 24)
    # seat, back, headrest
    seat = shell('seat', .62, .5, .1, (0, -.27, .33), -math.pi / 2 + .12, rt)
    back = shell('back', .66, .5, .14, (0, .24, .36), -.3, rt)
    head = shell('headrest', .6, .24, .12, (0, .39, .86), -.12, rt)
    # armrests
    for sx in (-1, 1):
        tube(f'arm_frame{sx}', [Vector((sx * .31, .22, .42)), Vector((sx * .34, .1, .52)), Vector((sx * .34, -.12, .53)), Vector((sx * .31, -.18, .36))], .012, alu, rt, 10)
        rbox(f'arm_pad{sx}', (.08, .3, .05), (sx * .34, -.02, .54), lea, rt, .02, 3)
    # ottoman
    ot = node('ottoman', rt, (0, -.75, 0))
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        stick(f'ot_star{k}', (0, 0, .1), (math.cos(a) * .26, math.sin(a) * .26, .02), .016, alu, ot, 10)
        cyl(f'ot_glide{k}', .013, .01, (math.cos(a) * .26, math.sin(a) * .26, 0), M_satin(), ot, 16)
    cyl('ot_column', .025, .1, (0, 0, .08), alu, ot, 20)
    o = shell('ot_shell', .58, .45, .06, (0, -.225, .19), -math.pi / 2 + .05, ot)

# ================================================================ 9. rotary phone
def rotary_phone(rt):
    body_m = mat('RP_Bakelite', 0x5a0d12, 0, .18, coat=1)     # oxblood bakelite
    taper_box('body', .2, .24, .16, .1, .1, (0, 0, 0), body_m, rt, .02)
    rbox('base_plate', (.205, .245, .008), (0, 0, .004), M_blackmatte(), rt, .004)
    # sloped dial face
    df = node('dial_face', rt, (0, -.0905, .055), (.96, 0, 0)); df.scale = (.8, .8, .8)
    cyl('dial_plate', .065, .006, (0, 0, -.004), mat('RP_Plate', 0xf0ead8, 0, .4), df, 64)
    for i in range(10):
        a = math.radians(60 + 30 * i)
        text_mesh(f'digit{i}', str((i + 1) % 10), .011, (math.cos(a) * .05, math.sin(a) * .05, .0025), M_blackmatte(), df, .0003, (0, 0, 0))
    rotor = node('rotor', df, (0, 0, .004))
    disc = cyl('finger_wheel', .064, .004, (0, 0, 0), mat('RP_Wheel', 0xe8e4dc, 0, .05, transm=.85, ior=1.45), rotor, 64)
    for i in range(10):
        a = math.radians(60 + 30 * i)
        cyl(f'hole{i}', .0095, .006, (math.cos(a) * .05, math.sin(a) * .05, -.001), mat('RP_HoleRim', 0xc8c8c8, 1, .3), rotor, 24)
    cyl('hub', .02, .008, (0, 0, .0), M_chrome(), rotor, 40, bev=.002)
    stick('finger_stop', (.045, -.045, .004), (.06, -.06, .004), .002, M_chrome(), df, 8)
    # cradle prongs and handset
    for sx in (-1, 1):
        sculpt(f'cradle{sx}', [E((sx * .07, .03, .11), .02, (.9, 1.6, 1.2))], rt, body_m, .003, uv=.05)
    hs = node('handset', rt, (0, .03, .135))
    sculpt('handset_body', [C((0, 0, 0), .016, .19, (0, 0, 0)), E((-.105, 0, -.018), .028, (1.0, 1.15, .8)), E((.105, 0, -.018), .028, (1.0, 1.15, .8))], hs, body_m, .003, uv=.08)
    for sx in (-1, 1):
        cyl(f'earcap{sx}', .025, .006, (sx * .105, 0, -.04), body_m, hs, 40, bev=.002)
        for i in range(7):
            a = 2 * math.pi * i / 7
            cyl(f'grille{sx}{i}', .0022, .004, (sx * .105 + math.cos(a) * .011, math.sin(a) * .011, -.042), mat('RP_Hole', 0x100505, 0, .8), hs, 8)
    # coiled cord from handset end to body side
    pts = []
    a0 = Vector((-.13, 0, .12)); a1 = Vector((-.11, .06, .03))
    for i in range(160):
        t = i / 159; c = a0.lerp(a1, t) + Vector((-.06 * math.sin(math.pi * t), 0, -.04 * math.sin(math.pi * t)))
        pts.append(c + Vector((0, math.cos(t * 2 * math.pi * 26) * .006, math.sin(t * 2 * math.pi * 26) * .006)))
    tube('cord', pts, .0022, body_m, rt, 6)
    D = 3.0
    clip(rotor, 'dial', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.8, (0, 0, -2.6)), (1.4, (0, 0, 0)), (1.6, (0, 0, 0)), (2.0, (0, 0, -1.6)), (2.4, (0, 0, 0)), (D, (0, 0, 0))])
    clip(hs, 'lift', 'location', [(0, (0, .03, .135)), (.3, (0, .03, .135)), (.8, (.02, -.05, .3)), (1.6, (.02, -.05, .3)), (D, (.02, -.05, .3))])
    clip(hs, 'lift', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.8, (.3, -.4, .2)), (D, (.3, -.4, .2))])

# ================================================================ 10. boombox
def boombox(rt):
    shell = mat('BB_Shell', 0x2b2d31, .3, .35)
    silver = mat('BB_Silver', 0xc7cbd1, .9, .28, rtex='brushed_rgh.jpg')
    W, Dp, H = .6, .14, .3
    rbox('case', (W, Dp, H), (0, 0, H / 2), shell, rt, .02, 4)
    rbox('face', (W - .02, .01, H - .03), (0, -Dp / 2 - .002, H / 2), silver, rt, .006, 2)
    cones = []
    for sx in (-1, 1):
        cx = sx * .19
        cyl(f'spk_ring{sx}', .095, .012, (cx, -Dp / 2 - .004, .135), M_chrome(), rt, 64, rot=(math.pi / 2, 0, 0), bev=.002)
        # grille: concentric rings
        for k in range(6): torus(f'grille{sx}{k}', .02 + k * .013, .0016, (cx, -Dp / 2 - .016, .135), M_chrome(), rt, 48, 6, (math.pi / 2, 0, 0))
        stick(f'grille_bar{sx}', (cx - .09, -Dp / 2 - .016, .135), (cx + .09, -Dp / 2 - .016, .135), .0018, M_chrome(), rt, 6)
        cn = node(f'cone{sx}', rt, (cx, -Dp / 2 - .004, .135))
        lathe(f'cone_mesh{sx}', [(0, .02), (.018, .015), (.03, .006), (.085, -.004), (.088, 0)], (0, 0, 0), mat('BB_Cone', 0x111111, 0, .7, ntex='fabric_gray_nrm.jpg'), cn, 48).rotation_euler = (math.pi / 2, 0, 0)
        cones.append(cn)
        sphere(f'tweeter{sx}', .016, (sx * .19, -Dp / 2 - .012, .255), M_chrome(), rt, 20, 10, (1, .5, 1))
    # cassette deck window with spinning reels
    rbox('deck', (.16, .012, .1), (0, -Dp / 2 - .006, .12), M_blackgloss(), rt, .004)
    rbox('deck_window', (.12, .004, .045), (0, -Dp / 2 - .013, .13), mat('BB_Win', 0x223040, .3, .02, transm=.6), rt, .002)
    rbox('cassette', (.11, .002, .065), (0, -Dp / 2 - .01, .13), mat('BB_Tape', 0xe8e2d0, 0, .5), rt, .001)
    reels = []
    for sx in (-1, 1):
        r = node(f'reel{sx}', rt, (sx * .03, -Dp / 2 - .012, .132), (math.pi / 2, 0, 0))
        cyl(f'reel_hub{sx}', .009, .002, (0, 0, 0), M_blackmatte(), r, 6)
        cyl(f'tape_pack{sx}', .016 if sx < 0 else .011, .0015, (0, 0, -.0008), mat('BB_TapeBrown', 0x3a2414, 0, .5), r, 32)
        reels.append(r)
    for i in range(6): rbox(f'key{i}', (.022, .02, .012), (-.055 + i * .022, -Dp / 2 + .01, H + .004), [M_chrome(), M_blackgloss()][i % 2], rt, .003)
    # VU meters, tuning strip, knobs
    for sx in (-1, 1):
        rbox(f'vu{sx}', (.05, .004, .025), (sx * .045, -Dp / 2 - .013, .245), mat('BB_VU', 0xf2d79a, 0, .4, emit=0xffb04a, emit_s=.8), rt, .002)
    rbox('tuner', (.15, .004, .018), (0, -Dp / 2 - .013, .21), mat('BB_Tuner', 0x0c1a10, .2, .1, emit=0x3aff6a, emit_s=.4), rt, .002)
    for i, x in enumerate((-.26, -.23, .23, .26)):
        knurl(f'knob{i}', .011, .012, (x, -Dp / 2 - .004, .26), M_chrome(), rt, 32, .0006, (math.pi / 2, 0, 0))
    # carry handle
    for sx in (-1, 1): rbox(f'handle_post{sx}', (.025, .03, .05), (sx * .22, 0, H + .02), shell, rt, .008)
    stick('handle', (-.23, 0, H + .045), (.23, 0, H + .045), .014, M_chrome(), rt, 20)
    stick('antenna', (.26, .04, H), (.22, .06, H + .35), .003, M_chrome(), rt, 8)
    sphere('antenna_tip', .005, (.22, .06, H + .35), M_chrome(), rt, 12, 6)
    D = 2.0
    for r in reels: clip(r, 'play', 'rotation_euler', spin_keys(D, 2, (math.pi / 2, 0, 0), 2, -1), linear=True)
    beat = [(i * D / 8, (1, 1 + (.6 if i % 2 == 0 else 0), 1)) for i in range(8)] + [(D, (1, 1.6, 1))]
    for c in cones: clip(c, 'play', 'scale', [(t, (1, 1, 1 + (s[1] - 1) * .5)) for t, s in beat])

# ================================================================ 11. instant camera
def instant_camera(rt):
    body = mat('IC_Body', 0xf2efe6, 0, .45, coat=.3)
    blk = M_blackmatte()
    W, Dp, H = .15, .11, .125
    rbox('body', (W, Dp, H), (0, 0, H / 2), body, rt, .018, 4)
    rbox('front_panel', (W - .01, .01, H * .52), (0, -Dp / 2 - .002, H * .3), blk, rt, .006, 2)
    # rainbow stripe
    for i, c in enumerate((0xe63b2e, 0xf28a1d, 0xf7c51e, 0x45b649, 0x2a7fd4)):
        rbox(f'stripe{i}', (.012, .002, H * .5), (-.03 + i * .012, -Dp / 2 - .008, H * .3), mat(f'IC_Stripe{i}', c, 0, .4), rt, .001, 1)
    # lens barrel
    ln = node('lens', rt, (0, -Dp / 2, H * .6), (math.pi / 2, 0, 0))
    cyl('lens_barrel', .042, .03, (0, 0, 0), blk, ln, 64, bev=.003)
    knurl('lens_ring', .043, .008, (0, 0, .02), blk, ln, 72, .0008)
    lathe('lens_glass', [(0, .028), (.03, .029), (.03, .031), (0, .036)], (0, 0, 0), mat('IC_LensCoat', 0x1d2b3a, .2, .02, coat=1), ln, 48)
    for (x, z, r) in ((-.05, .105, .012), (.045, .105, .014)):
        cyl(f'win{x}', r, .004, (x, -Dp / 2 - .001, z), mat('IC_Window', 0x2a3a4a, .2, .02, coat=1), rt, 32, rot=(math.pi / 2, 0, 0))
    rbox('flash', (.04, .006, .018), (.045, -Dp / 2 - .002, .105), mat('IC_Flash', 0xf6f6f6, 0, .1, emit=0xffffff, emit_s=0.3), rt, .003)
    cyl('shutter_btn', .009, .006, (-.06, -Dp / 2 + .006, H * .82), mat('IC_Red', 0xd8282a, 0, .3, coat=.5), rt, 24, rot=(math.pi / 2, 0, 0))
    rbox('ejection_slot', (.1, .008, .004), (0, -Dp / 2 - .003, .012), M_blackgloss(), rt, .001)
    rbox('viewfinder', (.03, .03, .02), (-.05, Dp / 2 - .01, H - .005), blk, rt, .006)
    # photo ejects from the slot
    ph = node('photo', rt, (0, -Dp / 2 + .02, .012))
    rbox('photo_frame', (.088, .001, .107), (0, 0, -.0535), mat('IC_PhotoFrame', 0xf8f8f4, 0, .7), ph, .0004, 1)
    rbox('photo_image', (.079, .0012, .079), (0, -.0003, -.045), mat('IC_Develop', 0x2a2f36, 0, .5), ph, .0003, 1)
    ph.rotation_euler = (math.pi / 2, 0, 0)
    D = 2.4
    clip(ph, 'eject', 'location', [(0, (0, -Dp / 2 + .02, .012)), (.4, (0, -Dp / 2 + .02, .012)), (1.6, (0, -Dp / 2 - .085, .012)), (D, (0, -Dp / 2 - .085, .012))])

# ================================================================ 12. champagne pop
def champagne_pop(rt):
    gl = mat('CH_Glass', 0x14281a, 0, .03, transm=.9, ior=1.5)
    wine = mat('CH_Wine', 0xf6e29a, 0, .02, transm=.85, ior=1.34)
    foil = mat('CH_Foil', 0xd6b25a, 1, .25, rtex='rough_metal.jpg')
    bt = node('bottle', rt, (0, 0, 0))
    lathe('bottle_glass', [(0, .01), (.015, .004), (.043, 0), (.044, .006), (.044, .2), (.04, .23), (.022, .27), (.016, .3), (.0165, .315), (0, .315)], (0, 0, 0), gl, bt, 64)
    lathe('bottle_wine', [(0, .014), (.04, .008), (.04, .22), (0, .22)], (0, 0, 0), wine, bt, 48)
    lathe('foil_neck', [(.0225, .26), (.0168, .29), (.017, .316), (0, .317)], (0, 0, 0), foil, bt, 48, close_bot=False)
    verts, faces = [], []; n = 40
    for i in range(n + 1):
        a = -2.0 + 4.0 * i / n - math.pi / 2
        for z in (.08, .17): verts.append((math.cos(a) * .0445, math.sin(a) * .0445, z))
        if i: faces.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    mesh_obj('label', verts, faces, mat('CH_Label', 0x101010, .2, .4), bt, smooth=True)
    text_mesh('label_a', 'KURO', .02, (0, -.0452, .13), foil, bt, .0003)
    text_mesh('label_b', 'BRUT', .008, (0, -.0452, .105), foil, bt, .0002)
    # cork with wire cage — flies off
    ck = node('cork', rt, (0, 0, .315))
    lathe('cork_body', [(0, 0), (.0135, 0), (.0145, .015), (.012, .026), (0, .028)], (0, 0, 0), mat('CH_Cork', 0xc9a070, 0, .85, ntex='sponge_nrm.jpg', nstr=.4), ck, 32)
    cyl('cage_cap', .0125, .002, (0, 0, .026), foil, ck, 32)
    for i in range(4):
        a = math.pi / 2 * i
        tube(f'cage_wire{i}', [Vector((0, 0, .028)), Vector((math.cos(a) * .013, math.sin(a) * .013, .02)), Vector((math.cos(a) * .015, math.sin(a) * .015, -.004))], .0007, M_satin(), ck, 6)
    torus('cage_ring', .0172, .0008, (0, 0, -.004), M_satin(), ck, 32, 6)
    # foam burst + glasses (coupes)
    foam = mat('CH_Foam', 0xfffdf4, 0, .6, transm=.2, emit=0xffffff, emit_s=.1)
    fm = node('foam', rt, (0, 0, .315)); fm.scale = (.01, .01, .01)
    sculpt('foam_mesh', [E((0, 0, .02), .025, (1, 1, 1.2)), E((.012, 0, .05), .02, (1, 1, 1)), E((-.01, .005, .07), .018, (1, 1, 1)), E((0, -.008, .09), .014, (1, 1, 1))], fm, foam, .0025, uv=.05)
    for k, (x, y) in enumerate(((.12, -.03), (.17, .05))):
        g = node(f'coupe{k}', rt, (x, y, 0))
        lathe(f'coupe_glass{k}', [(0, 0), (.035, 0), (.036, .002), (.004, .006), (.0035, .1), (.01, .105), (.05, .12), (.055, .135), (.053, .135), (.048, .122), (.01, .107), (0, .1065)], (0, 0, 0), M_glass(), g, 64)
        lathe(f'coupe_wine{k}', [(0, .107), (.009, .1075), (.045, .121), (0, .121)], (0, 0, 0), wine, g, 48)
        for b in range(6):
            sphere(f'bubble{k}_{b}', .0009, (random.Random(b + k * 9).uniform(-.02, .02), random.Random(b * 3 + k).uniform(-.02, .02), .114 + b * .001), mat('CH_Bubble', 0xffffff, 0, 0, transm=1), g, 8, 6)
    D = 2.0
    clip(ck, 'pop', 'location', [(0, (0, 0, .315)), (.35, (0, 0, .315)), (.4, (0, 0, .33)), (1.2, (-.25, .1, .9)), (D, (-.45, .2, 1.1))])
    clip(ck, 'pop', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (D, (6.0, 3.0, 0))])
    clip(fm, 'pop', 'scale', [(0, (.01,) * 3), (.38, (.01,) * 3), (.7, (1,) * 3), (1.4, (1.2, 1.2, 1.4)), (D, (1.1, 1.1, 1.2))])
    rest(0)
champagne_pop.keep_origin = True

for _k in ('sport_motorcycle', 'moto_helmet', 'sunglasses', 'diamond_necklace', 'teddy_bear', 'sushi_platter', 'tulip_vase', 'lounge_chair', 'rotary_phone', 'boombox', 'instant_camera'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_sport_motorcycle': sport_motorcycle, 'ka_moto_helmet': moto_helmet, 'ka_sunglasses': sunglasses, 'ka_diamond_necklace': diamond_necklace,
          'ka_teddy_bear': teddy_bear, 'ka_sushi_platter': sushi_platter, 'ka_tulip_vase': tulip_vase, 'ka_lounge_chair': lounge_chair,
          'ka_rotary_phone': rotary_phone, 'ka_boombox': boombox, 'ka_instant_camera': instant_camera, 'ka_champagne_pop': champagne_pop}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
