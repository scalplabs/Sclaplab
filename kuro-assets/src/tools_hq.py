"""Workshop tools and fittings modelled from real shapes: combination wrenches, hex-key sets, screwdrivers, pliers,
tyre levers, cone wrenches, chain whip, mallet, torque wrench, bench vise, repair stand, truing stand, floor pump,
helmets with real vents, folded tyres, tube boxes, wall hooks.  All sizes in metres from catalogue dimensions."""
import math, random
import bpy, bmesh
from mathutils import Vector
from kit import mat, box, cyl, sphere, lathe, tube, bezier_pts, extrude_shape, shade, bevel, join, uv_box, boolean, solidify
from a_props_hd1 import node, stick, rbox
import pbrgen
from bike_hq import T, torus_uv, M_rubber, M_rubber_s, M_chrome, M_black_alu, M_alu, M_steel, M_plastic

PI = math.pi

def M_tool_chrome(): return pbrgen.pbr_mat('TL_Chrome', 'tl', 'chrome_worn', 0xffffff, 1, .12, nstr=.3, seed=7)
def M_grip(col, name): return mat(name, col, 0, .55)

def plate(name, pts, t, m, parent, loc, rot=(0, 0, 0), bev=.0008):
    """2D outline (x, y) laid flat in the x-y plane, thickness t along z"""
    o = extrude_shape(name, pts, t, m, parent)
    if bev: bevel(o, bev, 2, 50)
    o.rotation_euler = (PI / 2, 0, 0)
    w = node(name + '_n', parent, loc, rot); o.parent = w; o.location = (0, 0, 0)
    uv_box(o, .05)
    return w

def circle_pts(c, r, a0, a1, n):
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def comb_wrench(name, parent, size_mm, loc, rot=(0, 0, 0)):
    """combination spanner: open jaw at +y, 12-point ring at -y; length about 13x the size"""
    s = size_mm / 1000.0; L = s * 13 + .05; w = s * .9
    g = node(name, parent, loc, rot)
    # handle (I-beam taper)
    pts = [(-w * .35, -L / 2 + s * 1.1), (w * .35, -L / 2 + s * 1.1), (w * .28, L / 2 - s * 1.2), (-w * .28, L / 2 - s * 1.2)]
    plate(f'{name}_h', pts, s * .35, M_tool_chrome(), g, (0, 0, 0))
    # open end: a C shape angled 15 degrees
    jaw = circle_pts((0, 0), s * 1.25, -PI / 2 + .45, PI * 1.5 - .45, 22) + list(reversed(circle_pts((0, 0), s * .62, -PI / 2 + .9, PI * 1.5 - .9, 14)))
    plate(f'{name}_j', [(x, y + s * .5) for x, y in jaw], s * .36, M_tool_chrome(), g, (0, L / 2 - s * 1.0, 0), (0, 0, .26))
    # ring end
    torus_ring = bpy.data.objects.get(f'{name}_r')
    o = cyl(f'{name}_r', s * 1.05, s * .42, (0, -L / 2 + s * .35, -s * .21), M_tool_chrome(), g, 24)
    c = cyl(f'{name}_rc', s * .56, s, (0, -L / 2 + s * .35, -s * .5), None, g, 12)
    bpy.context.view_layer.update(); boolean(o, c)
    return g

def hex_l(name, parent, size, loc, rot=(0, 0, 0), m=None):
    L1, L2 = size * 17 + .03, size * 5 + .012
    g = node(name, parent, loc, rot)
    r = size / 2 * 1.08
    pts = [Vector((0, 0, 0)), Vector((0, L1 - r * 2, 0)), Vector((0, L1 - r * .6, 0)), Vector((0, L1, -r * 1.2)), Vector((0, L1, -L2))]
    tube(f'{name}_t', pts, r, m or mat('TL_BlackOx', 0x1c1c1e, .8, .38), g, 6)
    sphere(f'{name}_ball', r * 1.05, (0, 0, 0), m or mat('TL_BlackOx', 0x1c1c1e, .8, .38), g, 8, 6)
    return g

def screwdriver(name, parent, loc, rot=(0, 0, 0), col=0xd8302a, L=.1, phillips=True):
    g = node(name, parent, loc, rot)
    prof = [(.0, 0), (.011, .002), (.0135, .015), (.0125, .06), (.0145, .085), (.0105, .1), (.0055, .108), (.0, .11)]
    h = lathe(f'{name}_h', prof, (0, 0, 0), M_grip(col, f'TL_Grip{col:06x}'), g, 12)
    for k in range(6):
        a = k * PI / 3
        box(f'{name}_rib{k}', (.003, .003, .05), (.0133 * math.cos(a), .0133 * math.sin(a), .04), mat('TL_GripB', 0x161616, 0, .6), g, rot=(0, 0, a))
    stick(f'{name}_s', (0, 0, .1), (0, 0, .1 + L), .0028, M_tool_chrome(), g, 8)
    cyl(f'{name}_tip', .0028, .008, (0, 0, .1 + L), M_tool_chrome(), g, 8, r2=.0006 if phillips else .0028)
    return g

def pliers(name, parent, loc, rot=(0, 0, 0), col=0xd8302a):
    g = node(name, parent, loc, rot)
    for sx in (-1, 1):
        hd = [(sx * .004, .02), (sx * .006, .05), (sx * .002, .07), (sx * .0, .07), (sx * .0, .02)]
        plate(f'{name}_jaw{sx}', [(x, y) for x, y in hd], .007, M_tool_chrome(), g, (0, 0, .004 * sx))
        hn = bezier_pts([Vector((sx * .004, .018, 0)), Vector((sx * .012, -.02, 0)), Vector((sx * .016, -.07, 0)), Vector((sx * .02, -.12, 0))], 10)
        tube(f'{name}_hd{sx}', hn, .0055, M_grip(col, f'TL_Grip{col:06x}'), g, 8)
    cyl(f'{name}_pivot', .006, .014, (0, .018, -.007), M_tool_chrome(), g, 14)
    return g

def tyre_lever(name, parent, loc, rot=(0, 0, 0), col=0x2a6ad8):
    g = node(name, parent, loc, rot)
    pts = [(-.008, -.055), (.008, -.055), (.01, .03), (.006, .05), (-.002, .056), (-.01, .045), (-.01, .0)]
    plate(f'{name}_b', pts, .004, mat(f'TL_Lever{col:06x}', col, 0, .4), g, (0, 0, 0), bev=.001)
    return g

def cone_wrench(name, parent, loc, rot=(0, 0, 0), size=15):
    g = node(name, parent, loc, rot)
    pts = [(-.008, -.09), (.008, -.09), (.008, .07), (.013, .075), (.013, .095), (.003, .1), (.003, .088), (-.003, .088), (-.003, .1), (-.013, .095), (-.013, .075), (-.008, .07)]
    plate(f'{name}_b', pts, .002, M_tool_chrome(), g, (0, 0, 0))
    box(f'{name}_tag', (.012, .03, .0022), (0, -.06, .0), mat('TL_Tag', 0x2a6ad8, 0, .4), g)
    return g

def chain_whip(name, parent, loc, rot=(0, 0, 0)):
    g = node(name, parent, loc, rot)
    stick(f'{name}_h', (0, -.2, 0), (0, .08, 0), .009, M_rubber_s(), g, 10)
    stick(f'{name}_bar', (0, .08, 0), (0, .14, 0), .006, M_steel(), g, 6)
    pts = [Vector((0, .14, 0))] + [Vector((.03 * math.sin(t), .14 + .05 * (1 - math.cos(t)), 0)) for t in [i / 10 * PI for i in range(1, 11)]] + [Vector((.0, .24, 0)) + Vector((0, 0, -.01 * k)) for k in range(1, 6)]
    tube(f'{name}_ch', pts, .003, mat('BK2_Chain', 0x6a6a6e, 1, .42), g, 6)
    return g

def mallet(name, parent, loc, rot=(0, 0, 0)):
    g = node(name, parent, loc, rot)
    stick(f'{name}_h', (0, 0, 0), (0, 0, .25), .0115, mat('TL_Wood', 0xb88a54, 0, .55), g, 10)
    cyl(f'{name}_head', .025, .1, (-.05, 0, .25), M_rubber_s(), g, 18, rot=(0, PI / 2, 0))
    return g

def torque_wrench(name, parent, loc, rot=(0, 0, 0)):
    g = node(name, parent, loc, rot)
    stick(f'{name}_b', (0, 0, 0), (0, 0, .3), .011, M_tool_chrome(), g, 14)
    stick(f'{name}_g', (0, 0, .2), (0, 0, .34), .014, M_rubber_s(), g, 14)
    cyl(f'{name}_hd', .018, .02, (-.01, 0, -.01), M_tool_chrome(), g, 18, rot=(0, PI / 2, 0))
    box(f'{name}_scale', (.006, .022, .08), (.0115, 0, .12), mat('TL_Scale', 0xe8e4d8, 0, .4), g)
    return g

def peg_hook(name, parent, loc, L=.06):
    g = node(name, parent, loc)
    pts = [Vector((0, 0, .012)), Vector((0, -.006, .012)), Vector((0, -.006, 0)), Vector((0, -L, 0)), Vector((0, -L - .006, .01))]
    tube(f'{name}_w', pts, .0022, M_steel(), g, 6)
    return g

# ------------------------------------------------------------ bench vise
def vise(name, parent, loc, rot=(0, 0, 0), col=0x2a4a8a):
    g = node(name, parent, loc, rot)
    vm = pbrgen.pbr_mat(f'TL_Vise{col:06x}', 'tlv', 'powder_coat', 0xffffff, .2, .45, nstr=.6, seed=3, base=((col >> 16) & 255, (col >> 8) & 255, col & 255))
    rbox(f'{name}_base', (.14, .16, .03), (0, 0, .015), vm, g, .006)
    cyl(f'{name}_swivel', .065, .02, (0, 0, .03), vm, g, 28)
    rbox(f'{name}_body', (.1, .16, .07), (0, .02, .085), vm, g, .01)
    rbox(f'{name}_fixjaw', (.13, .03, .055), (0, -.065, .145), vm, g, .008)
    rbox(f'{name}_movjaw', (.13, .03, .055), (0, -.12, .145), vm, g, .008)
    for y in (-.081, -.104): box(f'{name}_plate{y}', (.125, .004, .04), (0, y, .15), M_steel(), g)
    rbox(f'{name}_slide', (.05, .1, .04), (0, -.16, .1), vm, g, .006)
    stick(f'{name}_screw', (0, -.13, .1), (0, -.24, .1), .007, M_steel(), g, 10)
    stick(f'{name}_handle', (-.08, -.245, .1), (.08, -.245, .1), .006, M_chrome(), g, 10)
    for sx in (-1, 1): sphere(f'{name}_knob{sx}', .011, (sx * .085, -.245, .1), M_chrome(), g, 12, 8)
    box(f'{name}_anvil', (.07, .05, .02), (0, .08, .13), vm, g)
    return g

# ------------------------------------------------------------ repair stand (tripod, telescopic tube, clamp head)
def repair_stand(name, parent, loc, rot=(0, 0, 0), col=0x2a6ad8, h=1.25):
    g = node(name, parent, loc, rot)
    pm = pbrgen.pbr_mat(f'TL_Stand{col:06x}', 'tls', 'powder_coat', 0xffffff, .2, .4, nstr=.6, seed=5, base=((col >> 16) & 255, (col >> 8) & 255, col & 255))
    for k in range(3):
        a = k * 2 * PI / 3 + PI / 2
        T(f'{name}_leg{k}', (0, 0, .42), (.52 * math.cos(a), .52 * math.sin(a), .012), .014, pm, g, 12)
        cyl(f'{name}_foot{k}', .02, .025, (.52 * math.cos(a), .52 * math.sin(a), 0), M_rubber_s(), g, 14)
        T(f'{name}_brace{k}', (0, 0, .22), (.22 * math.cos(a), .22 * math.sin(a), .25), .007, pm, g, 8)
    T(f'{name}_tube', (0, 0, .2), (0, 0, .95), .022, pm, g, 18)
    T(f'{name}_upper', (0, 0, .9), (0, 0, h - .03), .018, M_alu(), g, 18)
    rbox(f'{name}_collar', (.06, .06, .05), (0, 0, .95), M_black_alu(), g, .008)
    stick(f'{name}_qr', (0, .03, .95), (0, .09, .97), .005, M_black_alu(), g, 6)
    hd = node(f'{name}_head', g, (0, 0, h))
    rbox(f'{name}_hb', (.07, .09, .09), (0, -.02, 0), M_black_alu(), hd, .012)
    for sx in (-1, 1): rbox(f'{name}_jaw{sx}', (.06, .03, .07), (sx * .03, -.08, .02), mat('TL_JawPad', 0x101010, 0, .7), hd, .01)
    stick(f'{name}_hscrew', (0, .02, 0), (0, .11, 0), .008, M_steel(), hd, 10)
    rbox(f'{name}_hknob', (.05, .025, .025), (0, .12, 0), mat('TL_Knob', 0xd82a2a, 0, .4), hd, .008)
    tr = node(f'{name}_tray', g, (0, 0, .72))
    lathe(f'{name}_trayb', [(.0, 0), (.16, 0), (.17, .03), (.165, .032), (.155, .006), (0, .006)], (0, 0, 0), mat('TL_Tray', 0x1c1c1e, 0, .5), tr, 32)
    return g, hd

def truing_stand(name, parent, loc, rot=(0, 0, 0)):
    g = node(name, parent, loc, rot)
    pm = mat('TL_TrueBlue', 0x1f4fa8, .3, .4)
    rbox(f'{name}_base', (.12, .3, .02), (0, 0, .01), pm, g, .006)
    for sy in (-1, 1):
        T(f'{name}_arm{sy}', (0, sy * .1, .02), (0, sy * .14, .42), .012, pm, g, 10)
        rbox(f'{name}_drop{sy}', (.02, .03, .03), (0, sy * .14, .42), M_black_alu(), g, .004)
    rbox(f'{name}_cal', (.02, .04, .08), (0, -.1, .1), M_black_alu(), g, .004)
    for sx in (-1, 1): stick(f'{name}_pin{sx}', (sx * .02, -.1, .14), (sx * .012, -.1, .14), .003, M_steel(), g, 6)
    return g

def floor_pump(name, parent, loc, rot=(0, 0, 0), col=0xd8302a):
    g = node(name, parent, loc, rot)
    bm_ = mat(f'TL_Pump{col:06x}', col, .2, .35, coat=.5)
    base = [(-.12, -.04), (.12, -.04), (.13, -.02), (.04, .03), (-.04, .03), (-.13, -.02)]
    o = extrude_shape(f'{name}_base', base, .05, M_black_alu(), g); o.rotation_euler = (PI / 2, 0, 0); o.location = (0, 0, .02); bevel(o, .004, 2, 50)
    lathe(f'{name}_barrel', [(.0, 0), (.026, 0), (.026, .58), (.02, .6), (0, .6)], (0, 0, .03), bm_, g, 24)
    stick(f'{name}_rod', (0, 0, .63), (0, 0, .7), .005, M_chrome(), g, 8)
    stick(f'{name}_th', (-.11, 0, .7), (.11, 0, .7), .014, M_rubber_s(), g, 12)
    gg = node(f'{name}_gauge', g, (0, -.035, .1), (-.4, 0, 0))
    cyl(f'{name}_gb', .035, .02, (0, 0, 0), M_chrome(), gg, 28, rot=(PI / 2, 0, 0))
    from a_set_platform_board import sign as _sign
    _sign(f'{name}_face', ['160 psi'], .06, .06, (0, -.021, 0), (240, 240, 236), (30, 30, 30), gg, fs=30, emit=0, res=(120, 120))
    hp = bezier_pts([Vector((.02, -.01, .55)), Vector((.15, -.05, .4)), Vector((.12, -.12, .05)), Vector((.05, -.2, .02))], 18)
    tube(f'{name}_hose', hp, .0045, M_plastic(), g, 8)
    rbox(f'{name}_head', (.03, .05, .025), tuple(hp[-1]), M_black_alu(), g, .006)
    return g

# ------------------------------------------------------------ helmet with vents
def helmet(name, parent, loc, rot=(0, 0, 0), col=0xd82a2a, seed=1):
    g = node(name, parent, loc, rot)
    shell_m = mat(f'TL_Helm{col:06x}', col, .1, .22, coat=1.0)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=.1)
    for v in bm.verts:
        v.co.x *= 1.0; v.co.y *= 1.3; v.co.z *= .82
        if v.co.y < 0: v.co.z -= .02 * (-v.co.y / .13) ** 2   # tail sweeps down at the back
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -.005), plane_no=(0, 0, 1), clear_inner=True)
    from kit import from_bm
    sh = from_bm(f'{name}_shell', bm, shell_m, g)
    md = sh.modifiers.new('sol', 'SOLIDIFY'); md.thickness = .018; md.offset = -1
    sh.data.materials.append(mat('TL_EPS', 0xf0efe8, 0, .9)); md.material_offset = 1; md.material_offset_rim = 1
    bpy.context.view_layer.update()
    for o in sh.modifiers: pass
    for o_ in [sh]:
        bpy.context.view_layer.objects.active = o_
        for ob in bpy.context.view_layer.objects: ob.select_set(False)
        o_.select_set(True); bpy.ops.object.modifier_apply(modifier='sol')
    cut = []
    for k, (y, w) in enumerate(((.09, .018), (.04, .02), (-.01, .02), (-.06, .018))):
        for sx in (-1, 1):
            c = rbox(f'{name}_v{k}{sx}', (w, .035, .2), (sx * (.022 + k * .004), y, .05), None, g, .008)
            cut.append(c)
    c = rbox(f'{name}_vc', (.016, .05, .2), (0, .03, .05), None, g, .007); cut.append(c)
    bpy.context.view_layer.update()
    boolean(sh, cut)
    shade(sh, True, 50)
    for sx in (-1, 1):
        tube(f'{name}_strap{sx}', bezier_pts([Vector((sx * .085, .03, -.005)), Vector((sx * .09, .02, -.07)), Vector((sx * .04, .0, -.12)), Vector((0, .0, -.125))], 10), .004, M_plastic(), g, 5)
    box(f'{name}_visor', (.12, .03, .004), (0, .125, .02), mat('TL_Visor', 0x1a1a1a, 0, .3), g, rot=(.25, 0, 0))
    return g

def folded_tyre(name, parent, loc, rot=(0, 0, 0), R=.2):
    """a folding tyre in its packed figure-of-eight bundle, hanging"""
    g = node(name, parent, loc, rot)
    for k in range(3):   # a folding tyre packs into three stacked loops; the paper band wraps them at the bottom
        torus_uv(f'{name}_t{k}', R * (1 - .035 * k), .011, M_rubber(), g, 72, 10, 22, axis='z', loc=(0, -.0, (k - 1) * .021), sx=1.0)
    box(f'{name}_band', (.05, .03, .075), (0, -R, 0), mat('TL_Band', 0xe8d070, 0, .6), g)
    return g

def tube_box(name, parent, loc, rot=(0, 0, 0), size='700x25-32', col=(30, 80, 170)):
    from a_set_platform_board import sign as _sign
    g = node(name, parent, loc, rot)
    bx = rbox(f'{name}_b', (.11, .045, .145), (0, 0, .0725), mat('TL_Card', 0xe8e4dc, 0, .7), g, .002)
    _sign(f'{name}_lbl', ['KURO TUBE', size, 'Presta 48mm'], .1, .13, (0, -.0228, .075), (250, 250, 248), col, g, fs=26, emit=0, res=(200, 260))
    return g
