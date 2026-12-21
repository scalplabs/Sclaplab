"""Yeouido kit: a fast mesh builder (one object per building, many materials), facade materials from textures15.py with
night emission, and generators for office towers, Korean apartment slabs, low-rise commercial blocks, trees, street lights
and cars that are shared as linked duplicates so a whole district stays light."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_hero_arch import node
import bpy, bmesh
from mathutils import Vector

# ------------------------------------------------------------------ materials
TILE = {   # style: (tile width m, tile height m) as painted in textures15.py
    'cw_blue': (24, 48), 'cw_green': (25.6, 48), 'cw_silver': (22.4, 48), 'cw_dark': (24, 48), 'cw_gold': (20, 46.8), 'cw_bronze': (24, 48),
    'stone_beige': (21.6, 45.6), 'stone_grey': (19.2, 43.2), 'stone_red': (24, 42),
    'apt_white': (36.4, 28), 'apt_cream': (36.4, 28), 'apt_grey': (36.4, 28), 'apt_side_w': (14, 28), 'apt_side_c': (14, 28),
    'apt_corr': (36.4, 27), 'apt_corr2': (36.4, 27), 'shop': (32, 8.4), 'shop2': (32, 8.4), 'roof': (20, 20)}
GLASSY = {'cw_blue', 'cw_green', 'cw_silver', 'cw_dark', 'cw_gold', 'cw_bronze'}

EMIT_BY = {'cw': .42, 'stone': .5, 'apt': .75, 'shop': .3}

# real facade depth laid over the painted tiles: (bays per tile, floors per tile, frame colour, kind)
SKIN = {
    'cw_blue': (16, 12, 0x969ca2, 'cw'), 'cw_green': (16, 12, 0x788080, 'cw'), 'cw_silver': (16, 12, 0xc4c8cc, 'cw'),
    'cw_dark': (16, 12, 0x34383c, 'fin'), 'cw_gold': (16, 12, 0xd2a652, 'cw'), 'cw_bronze': (16, 12, 0x6a5444, 'fin'),
    'stone_beige': (12, 12, 0xc4b8a2, 'stone'), 'stone_grey': (12, 12, 0x989a98, 'stone'), 'stone_red': (12, 12, 0x966050, 'stone'),
    'stone_amber': (12, 12, 0xb8946a, 'stone')}
ALIAS = {'stone_amber': 'stone_beige'}   # styles that reuse another style's painted textures with their own tint
TILE['stone_amber'] = TILE['stone_beige']
SKIN_ON = [True]          # set SKIN_ON[0] = False to build the flat (texture-only) version
SKIN_FAR = [1e9]          # skip skins on walls taller than nothing / used by far filler if needed

def skin_mat(style):
    bays, floors, col, kind = SKIN[style]
    if kind == 'stone': return M('Pier_' + style, col, 0, .62)
    return M('Mull_' + style, col, 1.0 if style == 'cw_gold' else .85, .22 if style == 'cw_gold' else .3)
def fmat(style, emit_s=None):
    """facade material: colour, normal, roughness (G), emission texture (night windows)"""
    name = f'Yd_{style}'
    if name in kit_mats(): return kit_mats()[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def img(fn, nc):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
        if nc: n.image.colorspace_settings.name = 'Non-Color'
        return n
    src = ALIAS.get(style, style)
    c = img(f'yd_{src}_col.jpg', False)
    tint = {'cw_gold': (0xf2c464, .93), 'stone_amber': (0xa39a7e, .62), 'cw_bronze': (0x9a7a58, .3), 'stone_grey': (0x6e706e, .35), 'stone_beige': (0x9a8c74, .3)}.get(style)
    if tint:   # push metal-coated glass toward its real reflective tint so it reads as gold / bronze, not brown
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = tint[1]
        h = tint[0]; mx.inputs['B'].default_value = tuple(((v / 255) ** 2.2) for v in ((h >> 16) & 255, (h >> 8) & 255, h & 255)) + (1,)
        nt.links.new(c.outputs['Color'], mx.inputs['A']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    else: nt.links.new(c.outputs['Color'], b.inputs['Base Color'])
    r = img(f'yd_{src}_rgh.jpg', True); sp = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(r.outputs['Color'], sp.inputs['Color']); nt.links.new(sp.outputs['Green'], b.inputs['Roughness'])
    n = img(f'yd_{src}_nrm.jpg', True); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .8
    nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    if style != 'roof':
        e = img(f'yd_{src}_emi.jpg', False); nt.links.new(e.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit_s if emit_s is not None else (.14 if style == 'cw_gold' else EMIT_BY.get(style.split('_')[0].rstrip('2'), .5))
    b.inputs['Metallic'].default_value = (.9 if style == 'cw_gold' else .78) if style in GLASSY else 0.0
    if style in GLASSY: b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .02
    if style in ('cw_gold', 'cw_bronze'):   # sharper reflections on the coated glass
        mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = .3 if style == 'cw_gold' else .45
        nt.links.new(sp.outputs['Green'], mr.inputs[0]); nt.links.new(mr.outputs['Value'], b.inputs['Roughness'])
        b.inputs['Metallic'].default_value = .78 if style == 'cw_gold' else .95
    kit_mats()[name] = m
    return m

def kit_mats():
    import kit as _k; return _k._MATS

def M(name, color, metal=0.0, rough=.5, **kw): return mat('Yd' + name, color, metal, rough, **kw)
CONC = lambda: M('Concrete', 0xffffff, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.5)
PAINTW = lambda: M('PaintWhite', 0xe6e3da, 0, .7)
STEEL = lambda: M('Steel', 0x9aa0a6, .8, .35)
DARKM = lambda: M('DarkMetal', 0x2a2d31, .7, .4)
CLEAR = lambda: M('ClearGlass', 0x9fb4bd, 0, .02, alpha=.28, double=True)
LOBBY = lambda: M('LobbyWall', 0x6f6a62, 0, .5, emit=0xffe6c4, emit_s=.35)
LOBBYC = lambda: M('LobbyCeiling', 0xf4efe6, 0, .5, emit=0xfff0d6, emit_s=1.6)
RED = lambda: M('AviationRed', 0xff2a1a, 0, .4, emit=0xff2a1a, emit_s=8)
SIGNW = lambda: M('SignWhite', 0xffffff, 0, .4, emit=0xffffff, emit_s=3.5)

# ------------------------------------------------------------------ builder
class B:
    """collects quads / triangles with UVs and material slots, makes one mesh object"""
    def __init__(s): s.V = []; s.F = []; s.UV = []; s.MI = []; s.mats = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def face(s, pts, uvs, m):
        i0 = len(s.V); s.V += [tuple(p) for p in pts]; s.F.append(tuple(range(i0, i0 + len(pts)))); s.UV.append(uvs); s.MI.append(s.mi(m))
    def quad_uvm(s, pts, m, sc=1.0):
        """planar UV in metres / sc, from the dominant axis"""
        a, b_, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[2]); n = (b_ - a).cross(c - a)
        ax = max(range(3), key=lambda i: abs(n[i]))
        k = [(1, 2), (0, 2), (0, 1)][ax]
        s.face(pts, [(p[k[0]] / sc, p[k[1]] / sc) for p in pts], m)
    def box(s, c, size, m, rz=0.0, sc=1.0, top=True, bottom=False, mtop=None):
        cx, cy, cz = c; sx, sy, sz = (v / 2 for v in size); cr, sr = math.cos(rz), math.sin(rz)
        P = lambda x, y, z: (cx + x * cr - y * sr, cy + x * sr + y * cr, cz + z)
        v = [P(x, y, z) for z in (-sz, sz) for y in (-sy, sy) for x in (-sx, sx)]
        quads = [(0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]
        if top: quads.append((4, 5, 7, 6))
        if bottom: quads.append((0, 2, 3, 1))
        for q in quads: s.quad_uvm([v[i] for i in q], (mtop or m) if q == (4, 5, 7, 6) else m, sc)
    def cyl(s, c, r, h, m, n=16, top=True, r2=None):
        cx, cy, cz = c; r2 = r if r2 is None else r2
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p = [(cx + r * math.cos(a0), cy + r * math.sin(a0), cz), (cx + r * math.cos(a1), cy + r * math.sin(a1), cz),
                 (cx + r2 * math.cos(a1), cy + r2 * math.sin(a1), cz + h), (cx + r2 * math.cos(a0), cy + r2 * math.sin(a0), cz + h)]
            s.face(p, [(i / n * 2 * math.pi * r, 0), ((i + 1) / n * 2 * math.pi * r, 0), ((i + 1) / n * 2 * math.pi * r, h), (i / n * 2 * math.pi * r, h)], m)
        if top:
            pts = [(cx + r2 * math.cos(2 * math.pi * i / n), cy + r2 * math.sin(2 * math.pi * i / n), cz + h) for i in range(n)]
            s.face(pts, [(p[0], p[1]) for p in pts], m)
    def prism(s, poly, z0, z1, styles, zref=0.0, uoff=0.0, cap=None, capsc=20.0):
        """walls of a 2D polygon (CCW) from z0 to z1. styles: one (material, (tile_w, tile_h)) or a list per edge.
        UV u runs along the perimeter in tile widths (so windows wrap the corners), v = (z - zref) / tile_h"""
        n = len(poly); per = 0.0
        for i in range(n):
            a, b_ = poly[i], poly[(i + 1) % n]; L = math.dist(a, b_)
            m, (tw, th) = styles[i] if isinstance(styles, list) else styles
            u0, u1 = (per + uoff) / tw, (per + L + uoff) / tw
            s.face([(a[0], a[1], z0), (b_[0], b_[1], z0), (b_[0], b_[1], z1), (a[0], a[1], z1)],
                   [(u0, (z0 - zref) / th), (u1, (z0 - zref) / th), (u1, (z1 - zref) / th), (u0, (z1 - zref) / th)], m)
            s.skin(a, b_, a, b_, z0, z1, m, per + uoff, zref)
            per += L
        if cap is not None:
            s.face([(x, y, z1) for x, y in poly], [(x / capsc, y / capsc) for x, y in poly], cap)
    def beam(s, p, q, nrm, w, d, m):
        """thin bar from p to q standing proud of a wall whose outward normal is nrm (w across, d out)"""
        p, q, nrm = Vector(p), Vector(q), Vector(nrm).normalized(); e = q - p
        if e.length < 1e-3: return
        sd = nrm.cross(e).normalized() * (w / 2); o = nrm * d
        c = [p - sd, p + sd, p + sd + o, p - sd + o]; t = [q - sd, q + sd, q + sd + o, q - sd + o]
        for i in range(4):
            j = (i + 1) % 4
            if i == 0: continue         # back face sits on the wall
            s.quad_uvm([c[i], c[j], t[j], t[i]], m, 1.0)
    def skin(s, A0, C0, A1, C1, z0, z1, mat_, u0, zref=0.0, ztop=None):
        """mullions, transoms, fins or stone piers on one wall. A0-C0 is the bottom edge (2D) at z0, A1-C1 the top edge
        at z1 (equal for a straight wall); u0 is the texture u (in metres) at A0 so the bars sit on the painted grid"""
        style = mat_.name[3:] if mat_.name.startswith('Yd_') else None
        if not SKIN_ON[0] or style not in SKIN or z1 - z0 < 2.0: return
        tw, th = TILE[style]; bays, floors, col, kind = SKIN[style]; bay, fh = tw / bays, th / floors
        A0, C0, A1, C1 = (Vector((p[0], p[1])) for p in (A0, C0, A1, C1))
        e = C0 - A0; L = e.length
        if L < 2 * bay: return
        eh = e / L; nrm = Vector((eh.y, -eh.x, 0)); m = skin_mat(style)
        e1 = C1 - A1; L1 = e1.length
        P3 = lambda v, z: (v.x, v.y, z)
        # vertical bars on the bay lines
        k0 = math.ceil((u0 + .4) / bay); ul = u0 + L - .4
        w, d = {'cw': (.09, .2), 'fin': (.12, .5), 'stone': (.46, .45)}[kind]
        step = 1 if kind != 'stone' else 1
        k = k0
        while k * bay < ul:
            t = k * bay - u0; pb = A0 + eh * t
            tt = (pb - A1).dot(eh)
            if .3 < tt < L1 - .3:
                pt = A1 + eh * tt; zt = ztop(pt.x, pt.y) if ztop else z1
                s.beam(P3(pb, z0 + .02), P3(pt, zt - .05), nrm, w, d, m)
            k += step
        # horizontal bars per floor
        fl = math.ceil((z0 - zref) / fh + 1e-6)
        zl = (z0, (z1 if ztop is None else min(ztop(A1.x, A1.y), ztop(C1.x, C1.y))))
        zmax = z1 if ztop is None else min(ztop(A1.x, A1.y), ztop(C1.x, C1.y))
        while zref + fl * fh < zmax - .3:
            zf = zref + fl * fh; f = (zf - z0) / (z1 - z0)
            a = A0.lerp(A1, f) + eh * .15; c = C0.lerp(C1, f) - eh * .15
            if kind == 'stone':
                s.hbar(a, c, zf + .78, .12, .34, nrm, m, zl); s.hbar(a, c, zf + fh - .5, .1, .22, nrm, m, zl)
            else:
                s.hbar(a, c, zf + .02, .16, .16 if kind == 'cw' else .22, nrm, m, zl); s.hbar(a, c, zf + .9, .07, .1, nrm, m, zl)
            fl += 1
    def hbar(s, a, c, z, h, d, nrm, m, zlim=None):
        """horizontal bar of height h centred on z along a-c, d out from the wall"""
        if zlim is not None and not (zlim[0] + h < z < zlim[1] - h): return
        up = Vector((0, 0, h / 2)); o = Vector(nrm) * d
        p = Vector((a.x, a.y, z)); q = Vector((c.x, c.y, z))
        c4 = [p - up, p + up, p + up + o, p - up + o]; t4 = [q - up, q + up, q + up + o, q - up + o]
        for i in (1, 2, 3):
            j = (i + 1) % 4; s.quad_uvm([c4[i], c4[j], t4[j], t4[i]], m, 1.0)
    def done(s, name, parent=None, smooth=False):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F)
        uvl = me.uv_layers.new(name='UVMap')
        k = 0
        for f, uv in zip(me.polygons, s.UV):
            for li, t in zip(f.loop_indices, uv): uvl.data[li].uv = t
        for m in s.mats: me.materials.append(m)
        for f, i in zip(me.polygons, s.MI): f.material_index = i
        me.validate(); me.update()
        ob = bpy.data.objects.new(name, me); link(ob, parent)
        return ob

def rect(cx, cy, w, d, rz=0.0):
    cr, sr = math.cos(rz), math.sin(rz)
    return [(cx + x * cr - y * sr, cy + x * sr + y * cr) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]

def chamfer(cx, cy, w, d, c, rz=0.0, round_n=0):
    """rectangle with cut (or rounded) corners"""
    pts = []
    for (sx, sy, a0) in ((1, -1, -math.pi / 2), (1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi)):
        ccx, ccy = sx * (w / 2 - c), sy * (d / 2 - c)
        if round_n:
            for k in range(round_n + 1):
                a = a0 + (math.pi / 2) * k / round_n; pts.append((ccx + c * math.cos(a), ccy + c * math.sin(a)))
        else:
            pts += [(ccx + c * math.cos(a0), ccy + c * math.sin(a0)), (ccx + c * math.cos(a0 + math.pi / 2), ccy + c * math.sin(a0 + math.pi / 2))]
    cr, sr = math.cos(rz), math.sin(rz)
    return [(cx + x * cr - y * sr, cy + x * sr + y * cr) for x, y in pts]

def inset(poly, d):
    """move every edge of a convex CCW polygon inwards by d"""
    n = len(poly); out = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e0 = (p1 - p0).normalized(); e1 = (p2 - p1).normalized()
        n0 = Vector((-e0.y, e0.x)); n1 = Vector((-e1.y, e1.x)); nb = (n0 + n1).normalized()
        out.append(tuple(p1 + nb * (d / max(.2, nb.dot(n0)))))
    return out

# ------------------------------------------------------------------ rooftops
def rooftop(b, poly, z, rnd, tall=False, crown=None):
    """parapet, plant room, HVAC boxes, cooling towers, antennas, window-washing rails, aviation lights"""
    pin = inset(poly, .35)
    b.prism(pin, z, z + 1.1, (CONC(), (8, 8)))      # parapet inner face (outward-facing walls of the inset ring read as the inside)
    b.face([(x, y, z + .02) for x, y in pin], [(x / 6, y / 6) for x, y in pin], fmat('roof'))
    # everything on the roof is laid out square to the building's longest wall, so turned buildings keep their plant
    # inside the parapet
    ei = max(range(len(pin)), key=lambda i: (Vector(pin[(i + 1) % len(pin)]) - Vector(pin[i])).length)
    ev = Vector(pin[(ei + 1) % len(pin)]) - Vector(pin[ei]); ang = math.atan2(ev.y, ev.x); ca, sa = math.cos(ang), math.sin(ang)
    mx, my = sum(p[0] for p in pin) / len(pin), sum(p[1] for p in pin) / len(pin)
    us = [(x - mx) * ca + (y - my) * sa for x, y in pin]; vs = [-(x - mx) * sa + (y - my) * ca for x, y in pin]
    uc, vc = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    w, d = (max(us) - min(us)), (max(vs) - min(vs))
    if len(pin) > 4: w, d = w * .8, d * .8                 # chamfered or many-sided plans: keep clear of the cut corners
    def Wp(u, v): return (mx + (uc + u) * ca - (vc + v) * sa, my + (uc + u) * sa + (vc + v) * ca)
    cx, cy = Wp(0, 0)
    # plant room in the middle
    pw, pd = w * rnd.uniform(.35, .55), d * rnd.uniform(.35, .55); ph = rnd.uniform(4, 7) if tall else rnd.uniform(3, 4.5)
    b.box((cx, cy, z + ph / 2), (pw, pd, ph), CONC(), sc=4, mtop=fmat('roof'), rz=ang)
    px_, py_ = Wp(pw * .25, 0); b.box((px_, py_, z + ph + .25), (pw * .3, pd * .5, .5), DARKM(), rz=ang)
    for k in range(rnd.randint(2, 6)):   # HVAC units with fan grilles
        hu = rnd.uniform(-w * .4, w * .4); hv = rnd.uniform(-d * .4, d * .4)
        if abs(hu) < pw / 2 + 1.5 and abs(hv) < pd / 2 + 1.5: continue
        hx, hy = Wp(hu, hv)
        b.box((hx, hy, z + .7), (rnd.uniform(1.8, 3.2), rnd.uniform(1.2, 2.0), 1.4), STEEL(), sc=2, rz=ang)
        b.cyl((hx, hy, z + 1.4), .45, .08, DARKM(), 10)
    if tall:
        for k in range(rnd.randint(1, 3)):
            ax_, ay_ = Wp(rnd.uniform(-w * .3, w * .3), rnd.uniform(-d * .3, d * .3))
            b.cyl((ax_, ay_, z + ph), .12, rnd.uniform(6, 16), STEEL(), 6, top=False)
        for (x, y) in poly:   # red aviation lights on the corners
            b.box((x * .98 + cx * .02, y * .98 + cy * .02, z + 1.25), (.3, .3, .3), RED())
        # window-cleaning gantry rail round the roof edge, and the building maintenance unit (BMU) crane parked on it
        b.prism(inset(poly, 1.2), z + 1.1, z + 1.35, (STEEL(), (4, 4)))
        bx_, by_ = pin[0][0] * .8 + cx * .2, pin[0][1] * .8 + cy * .2
        BMU = M('BMUYellow', 0xd8d4c8, .3, .45)
        b.box((bx_, by_, z + 1.8), (3.2, 2.4, 2.2), BMU, sc=2); b.box((bx_, by_, z + 3.6), (1.0, 1.0, 1.6), BMU)
        bang = math.atan2(cy - by_, cx - bx_) + math.pi
        b.beam((bx_, by_, z + 4.3), (bx_ + math.cos(bang) * 9, by_ + math.sin(bang) * 9, z + 4.9), (0, 0, 1), .45, .55, BMU)
        # louvre screen round the plant room
        LOUV = M('Louvre', 0x7b8085, .7, .4)
        for kz in range(int(ph / .35)):
            zz = z + .4 + kz * .35
            for (su, sv, ww, dd) in ((0, -1, pw + 1.6, .18), (0, 1, pw + 1.6, .18), (-1, 0, .18, pd + 1.6), (1, 0, .18, pd + 1.6)):
                lx, ly = Wp(su * (pw / 2 + .8), sv * (pd / 2 + .8))
                b.box((lx, ly, zz), (ww, dd, .12), LOUV, top=kz == int(ph / .35) - 1, rz=ang)
        # cooling tower pair
        for sx in (-1, 1):
            tu, tv = sx * (pw / 2 + 4.5), -pd / 2 + 2
            if abs(tu) < w / 2 - 2:
                tx_, ty_ = Wp(tu, tv)
                b.box((tx_, ty_, z + 1.5), (3.4, 3.4, 3.0), M('CoolingTower', 0xa9adb0, .3, .55), sc=2, rz=ang)
                b.cyl((tx_, ty_, z + 3.0), 1.3, .9, DARKM(), 12)
    if crown == 'frame':
        b.prism(poly, z + 1.1, z + 6.5, (M('CrownFin', 0xcfd3d6, .7, .3, double=True), (6, 6)))

# ------------------------------------------------------------------ building types
def _edges(poly):
    n = len(poly)
    for i in range(n):
        a, c = Vector(poly[i]), Vector(poly[(i + 1) % n]); e = c - a; L = e.length
        if L < 1e-3: continue
        eh = e / L; yield a, c, eh, Vector((eh.y, -eh.x)), L

def lobby(b, poly, z0, h, rnd, sign=None):
    """recessed double-height ground floor: stone plinth, clear glass on a 1.5 m mullion grid with a transom, a bright
    ceiling, a column on the old face line every ~8.4 m, and on the longest side the main entrance: cantilevered steel
    canopy, revolving door between two swing doors, a stone sign monolith and bollards"""
    pg = inset(poly, 1.4); pin = inset(poly, 7.5)        # glass line, then a real 6 m deep lobby behind it
    b.prism(pin, z0, z0 + h, (LOBBY(), (6, 6)))
    b.prism(pg, z0 + .45, z0 + h, (CLEAR(), (6, 6)))
    b.face([(x, y, z0 + .03) for x, y in pg], [(x / 2, y / 2) for x, y in pg], M('LobbyFloor', 0xb8b2a6, 0, .18))
    b.face([(x, y, z0 + h - .05) for x, y in reversed(pg)], [(x / 4, y / 4) for x, y in reversed(pg)], LOBBYC())
    for a, c, eh, nrm, L in _edges(pin):                # reception desks and planters inside
        if L > 14:
            o = (a + c) / 2 + nrm * 1.6; b.box((o.x, o.y, z0 + .55), (min(8, L * .3), .9, 1.1), M('DeskStone', 0xe8e2d6, 0, .3), rz=math.atan2(eh.y, eh.x))
            for sx in (-1, 1):
                o2 = o + eh * sx * min(L * .35, 9); b.cyl((o2.x, o2.y, z0), .6, .7, M('PlanterDark', 0x2c2c2c, 0, .5), 10)
                b.cyl((o2.x, o2.y, z0 + .7), .5, 1.3, M('LobbyTree', 0x46663a, 0, .8), 8, r2=.15)
    b.prism(inset(poly, 1.3), z0, z0 + .45, (M('PlinthGranite', 0x3a3a3c, 0, .28), (4, 4)))
    MUL = M('LobbyMullion', 0x8e959b, .85, .3); COL = M('ColumnStone', 0x8c8a86, 0, .5, tex='concrete_col.jpg')
    cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
    for a, c, eh, nrm, L in _edges(pg):
        n = max(1, int(L / 1.5))
        for k in range(1, n):
            p = a + eh * (L * k / n); b.box((p.x + nrm.x * .05, p.y + nrm.y * .05, z0 + (h + .45) / 2), (.08, .16, h - .45), MUL, rz=math.atan2(eh.y, eh.x))
        m = (a + c) / 2; b.box((m.x + nrm.x * .05, m.y + nrm.y * .05, z0 + h * .62), (L, .14, .1), MUL, rz=math.atan2(eh.y, eh.x))
    ea, ec, _, _, eL = max(_edges(poly), key=lambda t: t[4] * (1.0 - .15 * t[3].y)); em = (ea + ec) / 2; eW = min(14.0, eL * .4)
    for a, c, eh, nrm, L in _edges(poly):
        n = max(1, int(round(L / 8.4)))
        for k in range(n + 1):
            p = a + eh * (L * k / n) - nrm * .55 - eh * (.55 if k == n else -.55 if k == 0 else 0)
            if (p - em).length < eW / 2 + 1.0: continue      # keep the main entrance clear
            b.box((p.x, p.y, z0 + h / 2), (1.0, 1.0, h), COL, rz=math.atan2(eh.y, eh.x), sc=2)
    # soffit band where the tower face starts
    b.prism(poly, z0 + h - .6, z0 + h, (M('SoffitBand', 0x5b5f63, .6, .35), (6, 6)))
    # main entrance on the longest edge
    a, c, eh, nrm, L = max(_edges(poly), key=lambda t: t[4] * (1.0 - .15 * t[3].y))   # longest side, street (-y) side on a tie
    m = (a + c) / 2; rz = math.atan2(eh.y, eh.x); W = min(14.0, L * .4)
    STEELC = M('CanopySteel', 0xb8bcc0, .85, .28)
    cz = z0 + min(5.2, h - 1.2)
    o = m + nrm * 2.2; b.box((o.x, o.y, cz), (W, 5.6, .35), STEELC, rz=rz, sc=2)
    o = m + nrm * 2.2; b.box((o.x, o.y, cz - .2), (W - .6, 5.2, .05), LOBBYC(), rz=rz)        # lit soffit
    for sx in (-1, 1):                                                                       # tension rods up to the facade
        p = m + eh * sx * (W / 2 - .6) + nrm * 4.8; q = m + eh * sx * (W / 2 - .6) - nrm * .3
        b.beam((p.x, p.y, cz + .15), (q.x, q.y, cz + 3.4), (eh.x * -sx, eh.y * -sx, 0) if False else (eh.x, eh.y, 0), .06, .06, STEELC)
    o = m - nrm * 1.3; b.cyl((o.x, o.y, z0), 1.5, 2.6, CLEAR(), 16, top=False)                  # revolving door drum
    b.cyl((o.x, o.y, z0 + 2.6), 1.6, .35, STEELC, 16)
    for t in range(4):
        aa = t * math.pi / 2 + .3
        b.box((o.x + math.cos(aa) * .7, o.y + math.sin(aa) * .7, z0 + 1.25), (1.4, .05, 2.4), M('DoorGlassFrame', 0x9aa0a6, .8, .2, alpha=.5, double=True), rz=aa)
    for sx in (-1, 1):
        o2 = m + eh * sx * 3.0 - nrm * 1.35; b.box((o2.x, o2.y, z0 + 1.3), (1.8, .12, 2.6), DARKM(), rz=rz)
    o = m + nrm * 6.5 + eh * (W / 2 + 3.5); b.box((o.x, o.y, z0 + 1.4), (2.4, .7, 2.8), M('SignStone', 0x2d2f31, 0, .35), rz=rz)
    for k in range(-3, 4):                                                                   # bollards
        o = m + nrm * 6.2 + eh * k * 2.2; b.cyl((o.x, o.y, z0), .14, .9, STEEL(), 8)

def office(parent, name, poly, floors, style, rnd, fh=4.0, podium=None, setbacks=(), crown=None, lobby_h=8.0, sign=None, podium_base='shops_lite'):
    """glass or stone office tower; setbacks: list of (floor index, inset m)"""
    b = B(); fm = (fmat(style), TILE[style])
    z = 0.0
    if podium:
        pst, pfl = podium      # podium style and floors, footprint grown by 6 m
        pp = inset(poly, -6)
        if podium_base == 'lobby': lobby(b, pp, 0, 6.0, rnd)        # glazed office lobby round the podium
        elif podium_base == 'shops':                                  # real shop fronts under the textured sign band
            b.prism(pp, 3.3, 6.0, (fmat('shop'), TILE['shop']), zref=0); storefront(b, pp, 3.3, random.Random(name))
        elif podium_base == 'shops_lite':                             # lighter shop fronts (the island default)
            b.prism(pp, 3.3, 6.0, (fmat('shop'), TILE['shop']), zref=0); storefront(b, pp, 3.3, random.Random(name), lite=True)
        else: b.prism(pp, 0, 6.0, (fmat('shop'), TILE['shop']), zref=0)   # painted shop band only
        b.prism(pp, 6.0, 6.0 + pfl * 4.5, (fmat(pst), TILE[pst]), zref=6.0, cap=fmat('roof'))
        rooftop_small(b, pp, 6.0 + pfl * 4.5, rnd)
    else:
        lobby(b, poly, 0, lobby_h, rnd)
        z = lobby_h
    cur = poly; zf = z; sb = dict(setbacks)
    top = z + (floors - (lobby_h / fh if not podium else 0)) * fh if False else z + floors * fh
    f = 0
    while f < floors:
        nxt = min([k for k in sb if k > f] + [floors])
        z1 = z + (nxt - f) * fh
        b.prism(cur, z if f else z, z1, fm, zref=0.0, uoff=rnd.uniform(0, 40))
        if nxt in sb:
            new = inset(cur, sb[nxt])
            b.face([(x, y, z1) for x, y in cur] , [(x / 6, y / 6) for x, y in cur], fmat('roof'))
            cur = new
        z = z1; f = nxt
    rooftop(b, cur, z, rnd, tall=z > 90, crown=crown)
    ob = b.done(name, parent)
    if BLDG is not None and not name.startswith('yd_'):
        BLDG.append({'k': 'office', 'name': name, 'poly': [list(p) for p in poly], 'top': [list(p) for p in cur], 'z': z,
                     'podium': [list(p) for p in inset(poly, -6)] if podium else None, 'pz': 6.0 + podium[1] * 4.5 if podium else 0, 'sign': sign, 'style': style})
    if sign:
        t = text(name + '_sign', sign, 2.2, (poly[0][0] * .5 + poly[1][0] * .5, poly[0][1] * .5 + poly[1][1] * .5 - .3, z - 4), SIGNW(), parent, .2)
        e = Vector(poly[1]) - Vector(poly[0]); t.rotation_euler = (math.pi / 2, 0, math.atan2(e.y, e.x))
    return ob, z

def rooftop_small(b, poly, z, rnd):
    pin = inset(poly, .3)
    b.prism(pin, z, z + .9, (CONC(), (8, 8)))
    b.face([(x, y, z + .02) for x, y in pin], [(x / 6, y / 6) for x, y in pin], fmat('roof'))
    ei = max(range(len(pin)), key=lambda i: (Vector(pin[(i + 1) % len(pin)]) - Vector(pin[i])).length)
    ev = Vector(pin[(ei + 1) % len(pin)]) - Vector(pin[ei]); ang = math.atan2(ev.y, ev.x); ca, sa = math.cos(ang), math.sin(ang)
    mx, my = sum(p[0] for p in pin) / len(pin), sum(p[1] for p in pin) / len(pin)
    us = [(x - mx) * ca + (y - my) * sa for x, y in pin]; vs = [-(x - mx) * sa + (y - my) * ca for x, y in pin]
    shrink = .8 if len(pin) > 4 else 1.0
    u0, u1, v0, v1 = min(us) * shrink, max(us) * shrink, min(vs) * shrink, max(vs) * shrink
    def Wp(u, v): return (mx + u * ca - v * sa, my + u * sa + v * ca)
    for k in range(rnd.randint(2, 5)):
        if u1 - u0 < 7 or v1 - v0 < 7: break
        hx, hy = Wp(rnd.uniform(u0 + 3, u1 - 3), rnd.uniform(v0 + 3, v1 - 3))
        b.box((hx, hy, z + .7), (rnd.uniform(2, 4), rnd.uniform(1.4, 2.4), 1.4), STEEL(), sc=2, rz=ang)
    # roof garden patch
    if rnd.random() < .5:
        cx, cy = Wp((u0 + u1) / 2, (v0 + v1) / 2)
        b.box((cx, cy, z + .25), ((u1 - u0) * .4, (v1 - v0) * .3, .5), M('RoofLawn', 0xffffff, 0, .9, tex='grass_col.jpg'), sc=3, rz=ang)

def apartment(parent, name, cx, cy, rz, L, floors, front='apt_white', back='apt_corr', side='apt_side_w', rnd=None,
              D=12.5, fh=2.8, dong=None, brand='KURO', piloti=True, crown=True, detail=True):
    """Korean apartment slab (panseok-hyeong): balcony front (-y local) with real slab lips and unit walls, corridor or
    rear windows behind, painted end walls with the big dong number, rooftop machine rooms and water tank, piloti"""
    rnd = rnd or random.Random(1)
    b = B(); cr, sr = math.cos(rz), math.sin(rz)
    W = lambda x, y: (cx + x * cr - y * sr, cy + x * sr + y * cr)
    poly = [W(-L / 2, -D / 2), W(L / 2, -D / 2), W(L / 2, D / 2), W(-L / 2, D / 2)]
    z0 = fh if piloti else 0.0; H = z0 + floors * fh
    styles = [(fmat(front), TILE[front]), (fmat(side), TILE[side]), (fmat(back), TILE[back]), (fmat(side), TILE[side])]
    b.prism(poly, z0, H, styles, zref=z0, uoff=rnd.uniform(0, 30))
    # piloti: columns and a recessed lobby band
    if piloti:
        pin = [W(-L / 2 + 1.2, -D / 2 + 1.5), W(L / 2 - 1.2, -D / 2 + 1.5), W(L / 2 - 1.2, D / 2 - 1.5), W(-L / 2 + 1.2, D / 2 - 1.5)]
        b.prism(pin, 0, z0, [(M('PilotiWall', 0xb9b4aa, 0, .7), (6, 6))] * 4)
        b.face(list(reversed([(x, y, z0) for x, y in pin])), [(0, 0), (1, 0), (1, 1), (0, 1)], PAINTW())
        nx = int(L // 7.8)
        for i in range(nx + 1):
            for yy in (-D / 2 + .5, D / 2 - .5):
                x, y = W(-L / 2 + .5 + i * (L - 1) / nx, yy); b.box((x, y, z0 / 2), (.9, .9, z0), PAINTW(), rz=rz, sc=2)
        for i in range(max(1, int(L // 26))):        # lit entrance halls at the back
            ex = -L / 2 + (i + .5) * L / max(1, int(L // 26))
            x, y = W(ex, D / 2 - 1.6); b.box((x, y, z0 / 2), (4.5, .2, z0 - .2), LOBBY(), rz=rz)
            x, y = W(ex, D / 2 + 1.0); b.box((x, y, z0 - .1), (5.5, 3.0, .2), PAINTW(), rz=rz)
    # balcony slab lips and unit party walls on the front: the real depth that sells it close up
    u = 5.2
    nU = max(1, int(round(L / u)))
    for f in range(floors + 1):
        z = z0 + f * fh
        x, y = W(0, -D / 2 - .18); b.box((x, y, z + .1), (L + .3, .36, .2), PAINTW(), rz=rz, sc=3)
    for i in range(nU + 1):
        x, y = W(-L / 2 + i * L / nU, -D / 2 - .2); b.box((x, y, (z0 + H) / 2), (.28, .42, H - z0), PAINTW(), rz=rz, sc=3)
    RAIL = M('BalconyRail', 0xcfd2d0, .6, .35); ACU = M('ACUnit', 0xe9e8e2, 0, .5); GRILL = M('ACGrill', 0x2c2e30, .3, .6)
    for f in range(floors if detail else 0):   # railing bar and sill on every balcony, outdoor AC units on some
        z = z0 + f * fh
        x, y = W(0, -D / 2 - .3); b.box((x, y, z + 1.05), (L, .06, .07), RAIL, rz=rz)
        x, y = W(0, -D / 2 - .26); b.box((x, y, z + .55), (L, .04, .5), M('BalconyPanel', 0xd9dbd8, 0, .4, alpha=.55, double=True), rz=rz)
        for i in range(nU):
            if rnd.random() < .22:
                ux = -L / 2 + (i + rnd.choice((.25, .75))) * L / nU
                x, y = W(ux, -D / 2 - .55); b.box((x, y, z + .45), (.85, .32, .6), ACU, rz=rz)
                x, y = W(ux, -D / 2 - .72); b.box((x, y, z + .45), (.5, .02, .45), GRILL, rz=rz)
            if rnd.random() < .12:   # planters / laundry on the rail
                ux = -L / 2 + (i + .5) * L / nU
                x, y = W(ux, -D / 2 - .4); b.box((x, y, z + 1.2), (rnd.uniform(.8, 1.8), .25, .3), M('Planter', 0x5f7d45, 0, .9) if rnd.random() < .6 else M('Laundry', 0xd8d2c8, 0, .9), rz=rz)
    HEDGE = M('Hedge', 0xffffff, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=1.5)
    for side in ((-1, 1) if detail else ()):
        x, y = W(0, side * (D / 2 + (3.6 if side > 0 else 1.6))); b.box((x, y, .45), (L - 4, 1.0, .9), HEDGE, rz=rz, sc=1.5)
    # back: stair/lift cores standing proud with vertical windows
    for i in range(max(1, int(L // 26))):
        ex = -L / 2 + (i + .5) * L / max(1, int(L // 26))
        x, y = W(ex, D / 2 + 1.4); b.box((x, y, (z0 + H + 3) / 2), (6.0, 2.8, H + 3 - z0), M('CoreWall', 0xd9d6cc, 0, .7, tex='concrete_col.jpg'), rz=rz, sc=4, mtop=fmat('roof'))
        x, y = W(ex, D / 2 + 2.82); b.box((x, y, (z0 + H) / 2 + 1), (1.0, .05, H - z0 - 2), M('StairGlass', 0x3a4448, 0, .08, emit=0xffe7c0, emit_s=.6), rz=rz)
    # roof: parapet, machine rooms, water tank, crown frame
    b.prism([W(-L / 2, -D / 2), W(L / 2, -D / 2), W(L / 2, D / 2), W(-L / 2, D / 2)], H, H + 1.2, styles if False else (PAINTW(), (4, 4)), cap=fmat('roof'))
    for i in range(max(1, int(L // 26))):
        ex = -L / 2 + (i + .5) * L / max(1, int(L // 26))
        x, y = W(ex, 1.5); b.box((x, y, H + 2.4), (7.0, 5.0, 4.8), PAINTW(), rz=rz, sc=3, mtop=fmat('roof'))
    x, y = W(L * .25, 0); b.box((x, y, H + 3.2), (4.0, 4.0, 3.2), M('WaterTank', 0x5d86a6, 0, .5), rz=rz)
    if crown:
        for sx in (-1, 1):
            x, y = W(sx * (L / 2 - .2), -D / 2 + .2); b.box((x, y, H + 4), (.6, .6, 8.0), PAINTW(), rz=rz)
        x, y = W(0, -D / 2 + .2); b.box((x, y, H + 7.6), (L, .6, .8), PAINTW(), rz=rz)
    ob = b.done(name, parent)
    if BLDG is not None: BLDG.append({'k': 'apt', 'name': name, 'cx': cx, 'cy': cy, 'rz': rz, 'L': L, 'D': D, 'H': H, 'brand': brand, 'dong': dong})
    # big dong number and brand on the end walls
    if dong:
        for sx in (-1, 1):
            x, y = W(sx * (L / 2 + .06), -1.0)
            t = text(f'{name}_dong{sx}', str(dong), 4.2, (x, y, H - 7.5), M('DongNumber', 0x2f5f86, 0, .6), parent, .12)
            t.rotation_euler = (math.pi / 2, 0, rz + (math.pi / 2 if sx > 0 else -math.pi / 2))
            x, y = W(sx * (L / 2 + .06), -1.0)
            t2 = text(f'{name}_brand{sx}', brand, 2.0, (x, y, H - 11), M('BrandGrey', 0x6d7175, 0, .5), parent, .1)
            t2.rotation_euler = (math.pi / 2, 0, rz + (math.pi / 2 if sx > 0 else -math.pi / 2))
    return ob, H

def storefront(b, poly, h, rnd, lite=False):
    """real street-level shop fronts under a textured upper band: granite riser, clear glass on a ~1.6 m mullion grid
    set 0.5 m back, stone piers between shop bays, one glass door per bay, a lit 4 m deep shop interior with a bright
    ceiling, counters and shelves, and pendant lights"""
    pg = inset(poly, .5); pin = inset(poly, 4.5)
    b.prism(pin, 0, h, (M('ShopBack', 0x8a8070, 0, .6, emit=0xffe2b8, emit_s=.45), (4, 4)))
    b.prism(pg, .3, h, (CLEAR(), (6, 6)))
    b.face([(x, y, .02) for x, y in pg], [(x / 2, y / 2) for x, y in pg], M('ShopFloor', 0xcfc8ba, 0, .25))
    b.face([(x, y, h - .02) for x, y in reversed(pg)], [(x / 4, y / 4) for x, y in reversed(pg)], LOBBYC())
    b.prism(inset(poly, .45), 0, .3, (M('ShopRiser', 0x2e2f31, 0, .3), (4, 4)))
    MUL = M('ShopMullion', 0x34383c, .7, .35); PIER = M('ShopPier', 0x9a958c, 0, .55, tex='concrete_col.jpg')
    DOOR = M('ShopDoorFrame', 0x1e2022, .6, .3); SHELF = M('ShopShelf', 0xe9e4da, 0, .4)
    GOODS = [M(f'ShopGoods{c:06x}', c, 0, .6) for c in (0xc44b3c, 0x3a6fb2, 0xe0b84a, 0x4c8a52, 0xf0ece2)]
    for a, c, eh, nrm, L in _edges(pg):
        rz = math.atan2(eh.y, eh.x); nb = max(1, int(round(L / 7.5))); bw = L / nb
        for k in range(nb + 1):                       # piers on the shop boundaries
            p = a + eh * (bw * k) + nrm * .25
            b.box((p.x, p.y, h / 2), (.55, .7, h), PIER, rz=rz)
        for k in range(nb):
            s0 = a + eh * (bw * k); nm = max(2, int(round(bw / (2.4 if lite else 1.6))))
            for j in range(1, nm):                    # mullions
                p = s0 + eh * (bw * j / nm) + nrm * .03
                b.box((p.x, p.y, (h + .3) / 2), (.06, .12, h - .3), MUL, rz=rz)
            p = s0 + eh * (bw * .5) + nrm * .03; b.box((p.x, p.y, h - .55), (bw - .6, .12, .06), MUL, rz=rz)   # transom
            dj = rnd.choice([.25, .5, .75]); p = s0 + eh * (bw * dj) + nrm * .05             # glass door
            for sx in (-1, 0, 1):                                                              # frameless pair: stiles, rails, pull bars
                q = p + eh * (sx * .95); b.box((q.x, q.y, 1.2), (.07 if sx else .04, .12, 2.4), DOOR, rz=rz)
            b.box((p.x, p.y, 2.42), (1.98, .14, .1), DOOR, rz=rz); b.box((p.x, p.y, .1), (1.98, .12, .2), DOOR, rz=rz)
            if lite:                                                                            # podiums: counter only
                q = s0 + eh * (bw * .5) - nrm * 2.2; b.box((q.x, q.y, .5), (bw * .45, 1.0, 1.0), SHELF, rz=rz)
                continue
            for sx in (-1, 1):
                q = p + eh * (sx * .2) + nrm * .1; b.box((q.x, q.y, 1.15), (.035, .035, 1.1), STEEL(), rz=rz)
            q = s0 + eh * (bw * .5) - nrm * 2.2                                                # counter / display table
            b.box((q.x, q.y, .5), (bw * .45, 1.0, 1.0), SHELF, rz=rz)
            for t in range(3):
                g = q + eh * (bw * .45 * (t - 1) / 3); b.box((g.x, g.y, 1.12), (.5, .4, .25), rnd.choice(GOODS), rz=rz)
            q = s0 + eh * (bw * .5) - nrm * 3.9                                                # wall shelving
            b.box((q.x, q.y, 1.1), (bw * .7, .5, 2.2), SHELF, rz=rz)
            for t in range(4):
                g = q + eh * (bw * .7 * (t - 1.5) / 4) + nrm * .27; b.box((g.x, g.y, .6 + .55 * (t % 3)), (bw * .14, .1, .35), rnd.choice(GOODS), rz=rz)
            for t in (-1, 1):                                                                   # pendants
                g = s0 + eh * (bw * (.5 + t * .22)) - nrm * 1.6
                b.box((g.x, g.y, h - .5), (.03, .03, .9), DARKM())
                b.cyl((g.x, g.y, h - 1.15), .22, .2, M('Pendant', 0xfff4e0, 0, .3, emit=0xffd9a0, emit_s=8), 10)

def lowrise(parent, name, poly, floors, upper, rnd, fh=3.6):
    """2-4 floor commercial strip: real glazed shop fronts, textured shop band and offices above, roof clutter"""
    b = B()
    SH = 3.3
    b.prism(poly, SH, 8.4, (fmat(rnd.choice(['shop', 'shop2'])), TILE['shop']), zref=0, uoff=rnd.uniform(0, 30))
    top = 8.4 + max(0, floors - 2) * fh
    if floors > 2: b.prism(poly, 8.4, top, (fmat(upper), TILE[upper]), zref=8.4)
    b.face([(x, y, top) for x, y in poly], [(x / 6, y / 6) for x, y in poly], fmat('roof'))
    rooftop_small(b, poly, top, rnd)
    # street level: a lit sign box over every shop bay, fabric awnings on some, a slab ledge between shops and offices
    SIGNC = [0xd23c32, 0x2a5fb0, 0x1f8a5a, 0xe2a020, 0x2c2c2c, 0xf2f2ee]
    rnd = random.Random(name)      # own stream: the island layout after this building stays the same
    storefront(b, poly, SH, rnd)
    for a, c, eh, nrm, L in _edges(poly):
        rz = math.atan2(eh.y, eh.x); nb = max(1, int(round(L / 7.5))); bw = L / nb
        m = (a + c) / 2 + nrm * .3; b.box((m.x, m.y, 8.4), (L, .6, .3), PAINTW(), rz=rz)       # ledge under the offices
        m = (a + c) / 2 + nrm * .12; b.box((m.x, m.y, SH), (L, .3, .14), DARKM(), rz=rz)        # head of the shop fronts
        for k in range(nb):
            p = a + eh * (bw * (k + .5))
            if rnd.random() < .4:                    # fabric awning just under the sign band
                acol = rnd.choice([0x8a2a24, 0x24466e, 0x3c5a34, 0xd9d2c0, 0x2c2c2c])
                w = bw * .42
                b.face([(p.x - eh.x * w, p.y - eh.y * w, SH - .05), (p.x + eh.x * w, p.y + eh.y * w, SH - .05),
                        (p.x + eh.x * w + nrm.x * 1.5, p.y + eh.y * w + nrm.y * 1.5, SH - .7), (p.x - eh.x * w + nrm.x * 1.5, p.y - eh.y * w + nrm.y * 1.5, SH - .7)],
                       [(0, 0), (1, 0), (1, 1), (0, 1)], M(f'Awning{acol:06x}', acol, 0, .8, double=True))
                for sx in (-1, 1):
                    q = p + eh * sx * w + nrm * 1.5; b.beam((q.x, q.y, SH - .7), ((p + eh * sx * w).x, (p + eh * sx * w).y, SH - .05), (0, 0, 1), .03, .03, DARKM())
        for k in range(nb):                           # lit blade signs sticking out over the pavement
            if rnd.random() < .45: continue
            p = a + eh * (bw * k + .6) + nrm * .75; col = rnd.choice(SIGNC)
            b.box((p.x, p.y, 5.6), (.22, 1.0, 2.4), M(f'ShopSign{col:06x}', col, 0, .4, emit=col, emit_s=1.2), rz=rz)
            q = p - nrm * .45; b.box((q.x, q.y, 6.9), (.08, .9, .08), STEEL(), rz=rz)
    if BLDG is not None: BLDG.append({'k': 'low', 'name': name, 'poly': [list(p) for p in poly], 'z': top, 'floors': floors})
    return b.done(name, parent), top

# ------------------------------------------------------------------ shared props (one mesh, many linked copies)
BLDG = None      # when a list, office/lowrise/apartment record themselves here (signage pass, a_yd_signs.py)
_PROTO = {}
def reset_protos(): _PROTO.clear()
def proto(key, fn):
    if key not in _PROTO:
        b = B(); fn(b); o = b.done('proto_' + key, None)
        bpy.context.scene.collection.objects.unlink(o); _PROTO[key] = o
    return _PROTO[key].data

def inst(key, fn, parent, loc, rz=0.0, sc=1.0, name=None):
    me = proto(key, fn)
    o = bpy.data.objects.new(name or f'{key}_{len(parent.children)}', me); link(o, parent)
    o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (sc,) * 3
    return o

def _blob(b, c, r, m, rnd, n=10, rings=6, sq=.8):
    cx, cy, cz = c; rows = []
    for i in range(rings + 1):
        th = math.pi * i / rings; row = []
        for j in range(n):
            ph = 2 * math.pi * j / n; k = 1 + rnd.uniform(-.18, .18)
            row.append((cx + r * k * math.sin(th) * math.cos(ph), cy + r * k * math.sin(th) * math.sin(ph), cz + r * sq * k * math.cos(th)))
        rows.append(row)
    for i in range(rings):
        for j in range(n):
            p = [rows[i][j], rows[i + 1][j], rows[i + 1][(j + 1) % n], rows[i][(j + 1) % n]]
            b.face(p, [(j / n * 3, i / rings * 3), (j / n * 3, (i + 1) / rings * 3), ((j + 1) / n * 3, (i + 1) / rings * 3), ((j + 1) / n * 3, i / rings * 3)], m)

LEAF = lambda: M('Leaf', 0x7f9c58, 0, .8, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=1.2)
LEAF2 = lambda: M('LeafDark', 0x5f7a44, 0, .8, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=1.2)
BLOSSOM = lambda: M('Blossom', 0xf2c6d2, 0, .75, ntex='grass_nrm.jpg', nstr=1.0)
BARK = lambda: M('Bark', 0x4a3c30, 0, .9)

def tree_fn(kind, seed):
    def f(b):
        rnd = random.Random(seed)
        h = {'street': 6.5, 'park': 9.0, 'cherry': 5.5, 'pine': 8.0}[kind]
        b.cyl((0, 0, 0), .2 if kind != 'park' else .28, h * .55, BARK(), 7, top=False, r2=.14)
        lm = BLOSSOM() if kind == 'cherry' else (LEAF2() if kind in ('park', 'pine') else LEAF())
        if kind == 'pine':
            for k in range(4):
                b.cyl((0, 0, h * .35 + k * h * .16), 2.6 - k * .55, h * .2, lm, 9, r2=1.2 - k * .25)
            return
        R = {'street': 2.4, 'park': 3.6, 'cherry': 3.0}[kind]
        _blob(b, (0, 0, h * .7), R, lm, rnd, sq=.75)
        for k in range(5):
            a = rnd.uniform(0, 6.28); d = R * .55
            _blob(b, (math.cos(a) * d, math.sin(a) * d, h * .62 + rnd.uniform(-.5, .9)), R * rnd.uniform(.5, .7), lm, rnd, 8, 5)
    return f

def lamp_fn(b):
    b.cyl((0, 0, 0), .11, 9.0, M('LampPole', 0x5b6066, .7, .4), 8, top=False, r2=.08)
    b.box((1.1, 0, 9.0), (2.4, .12, .12), M('LampPole', 0x5b6066, .7, .4))
    b.box((2.2, 0, 8.88), (.9, .32, .16), DARKM())
    b.box((2.2, 0, 8.79), (.8, .26, .03), M('LampHead', 0xfff1d6, 0, .3, emit=0xffe2b0, emit_s=14))

def car_fn(color, seed):
    def f(b):
        P = M(f'Car{color:06x}', color, .55, .25, coat=1.0); G = M('CarGlass', 0x151a1f, 0, .05, coat=1)
        T = M('Tyre', 0x18181a, 0, .8)
        b.box((0, 0, .55), (4.5, 1.82, .62), P, sc=2)
        b.box((-.2, 0, 1.12), (2.4, 1.6, .52), G, sc=2)
        b.box((-.2, 0, 1.4), (2.2, 1.5, .05), P, sc=2)
        for sx in (-1.45, 1.4):
            for sy in (-.86, .86): b.cyl((sx, sy, .34), .34, .1, T, 10) if False else b.box((sx, sy, .34), (.66, .24, .66), T)
        b.box((2.26, 0, .62), (.04, 1.5, .12), M('HeadL', 0xffffff, 0, .3, emit=0xfff4e0, emit_s=6))
        b.box((-2.26, 0, .66), (.04, 1.5, .1), M('TailL', 0xff2222, 0, .3, emit=0xff1a1a, emit_s=4))
    return f
CAR_COLORS = [0xf2f2f0, 0x111214, 0x8e9499, 0x2b3b52, 0xd7d8d6, 0x5a1d22, 0x1b1c1e, 0xc8ccd0, 0x3c4a3a, 0xb8a888]

# ------------------------------------------------------------------ protos built from the older object-based builders
def proto_obj(key, builder, recolor=None):
    """run an object-based builder into a temp root at the origin, join every mesh into one shared mesh.
    recolor: (material name, new material) swaps a material (car paint colours)."""
    if key in _PROTO: return _PROTO[key].data
    import kit as _k
    snap = dict(_k._CLIPS)
    tmp = bpy.data.objects.new('tmp_' + key, None); link(tmp)
    builder(tmp)
    bpy.context.view_layer.update()
    for o in tmp.children_recursive:
        if o.animation_data: o.animation_data_clear()
    bpy.context.view_layer.update()
    obs = [o for o in tmp.children_recursive if o.type == 'MESH']
    j = join('proto_' + key, obs)
    for o in list(tmp.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.objects.remove(tmp, do_unlink=True)
    _k._CLIPS.clear(); _k._CLIPS.update(snap)
    for i, m in enumerate(j.data.materials):
        if recolor and m and m.name.startswith(recolor[0]): j.data.materials[i] = recolor[1]
        elif m and m.name.startswith('Headlight'): j.data.materials[i] = M('HeadlightOn', 0xffffff, 0, .05, emit=0xfff2dd, emit_s=25)
        elif m and m.name.startswith('Taillight'): j.data.materials[i] = M('TaillightOn', 0x9a0c12, 0, .2, emit=0xff1a1a, emit_s=8)
    bpy.context.scene.collection.objects.unlink(j); _PROTO[key] = j
    return j.data

def inst_obj(key, builder, parent, loc, rz=0.0, sc=1.0, recolor=None):
    me = proto_obj(key, builder, recolor)
    o = bpy.data.objects.new(f'{key}_{len(parent.children)}', me); link(o, parent)
    o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (sc,) * 3
    return o

# Sketchfab cars; names, creators, licences and links in kuro-assets/sketchfab/yeouido/credits.txt
# (Model S and Cybertruck are CC BY 4.0; the rest are CC BY-NC / CC BY-NC-SA 4.0: non-commercial videos only)
SKCARS = {'model_s': ('tesla_model_s_90d.glb', 4.97), 'cybertruck': ('tesla_cybertruck.glb', 5.68), 'model_y': ('lux_modely.glb', 4.75),
          'm4': ('lux_m4.glb', 4.79), 'm3': ('lux_m3.glb', 4.80), 'gt3': ('lux_porsche.glb', 4.57), 'aventador': ('lux_lambo.glb', 4.80),
          'g63': ('lux_g63.glb', 4.87), 'dawn': ('lux_rolls.glb', 5.29)}
SKCAR_FLIP = {'cybertruck': True, 'aventador': True}      # checked in a test render: these noses point +y after the length is laid along y
CAR_WEIGHTS = [('model_s', 12), ('model_y', 12), ('m4', 11), ('m3', 10), ('g63', 12), ('gt3', 9), ('aventador', 7), ('dawn', 8), ('cybertruck', 6)]
def _skcar_builder(key):
    fn, length = SKCARS[key]
    def build(rt):
        from mathutils import Matrix, Vector
        path = os.path.join(os.path.dirname(TEX), 'sketchfab', 'yeouido', 'cars', fn)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        ms = [o for o in new if o.type == 'MESH']
        import numpy as np      # real vertices: some imported bound boxes are stale and lift the car off the road
        P = []
        for o in ms:
            a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3)
            W = np.array(o.matrix_world); P.append(a @ W[:3, :3].T + W[:3, 3])
        P = np.vstack(P); lo = Vector(P.min(0).tolist()); hi = Vector(P.max(0).tolist())
        c = (lo + hi) / 2; ext = hi - lo
        L0 = max(ext.x, ext.y); sc = length / L0
        rz = (math.pi / 2 if ext.x > ext.y else 0.0) + (math.pi if SKCAR_FLIP.get(key) else 0.0)
        fix = Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(sc, 4) @ Matrix.Translation(Vector((-c.x, -c.y, -lo.z)))
        for o in ms:
            o.matrix_world = fix @ o.matrix_world
            o.parent = None
        for o in ms:
            mw = o.matrix_world.copy(); o.parent = rt; o.matrix_world = mw
        for o in new:
            if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
    return build

def car_sk(parent, loc, rz, key):
    return inst_obj('sk_' + key, _skcar_builder(key), parent, loc, rz)

CARRND = random.Random(777)   # own stream, so the rest of the layout stays the same
CAR_SPOTS = None      # when a list, street cars are only recorded here (they go into their own GLB)
def car_mix(parent, loc, rz, color=None, rnd=None):
    """street car: one of the Sketchfab cars, picked by CAR_WEIGHTS from its own random stream"""
    tot = sum(w for _, w in CAR_WEIGHTS); r = CARRND.random() * tot
    for key, w in CAR_WEIGHTS:
        r -= w
        if r <= 0: break
    if CAR_SPOTS is not None:
        CAR_SPOTS.append((key, round(loc[0], 3), round(loc[1], 3), round(loc[2], 3), round(rz, 4))); return None
    return car_sk(parent, loc, rz, key)

def car_real(parent, loc, rz, color):
    """the detailed sedan from a_outdoor (faces -y) in a paint colour; heading rz=0 drives toward -y"""
    from a_outdoor import car
    P = M(f'Paint{color:06x}', color, .55, .22, coat=1.0)
    return inst_obj(f'sedan{color:06x}', car, parent, loc, rz, recolor=('CarPaint', P))

def tree_real(parent, loc, rz, kind='zelkova', sc=1.0):
    """branching tree with alpha leaf cards (a_nature2)"""
    from a_nature2 import grow_tree, bark_mesh, card_cloud, M_card, M_bark, root_flare
    P = {'zelkova': (11, 8.0, 'leaf_green.png', 'YdLeafCards', 7, .9, .7, 4, .26, .3, .75),
         'ginkgo': (23, 9.0, 'ginkgo.png', 'YdGinkgoCards', 6, .8, .5, 4, .22, .55, .45),
         'cherry': (31, 5.5, 'blossom.png', 'YdBlossomCards', 8, .75, .6, 4, .2, .2, .9),
         'park': (47, 11.0, 'leaf_green.png', 'YdLeafCards', 7, 1.1, .8, 4, .34, .3, .7)}[kind]
    seed, H, tex, mn, per, size, spread, depth, r0, up, sp = P
    def build_tree(rt):
        rnd = random.Random(seed)
        tubes, tips = grow_tree(rnd, H, depth, r0, sp, up)
        bark_mesh('branches', tubes, M_bark(), rt)
        card_cloud('foliage', [t for t in tips if t[2] >= depth - 1], M_card(mn, tex), rt, rnd, per, size, spread)
    return inst_obj('tree_' + kind, build_tree, parent, loc, rz, sc)

def prism_top(b, poly, z0, ztop, styles, zref=0.0, cap=None, capsc=20.0):
    """walls from z0 up to a per-vertex top height (ztop: function (x, y) -> z, linear for a flat sloped roof)"""
    n = len(poly); per = 0.0
    for i in range(n):
        a, c = poly[i], poly[(i + 1) % n]; L = math.dist(a, c)
        m, (tw, th) = styles[i] if isinstance(styles, list) else styles
        za, zc = ztop(*a), ztop(*c)
        b.face([(a[0], a[1], z0), (c[0], c[1], z0), (c[0], c[1], zc), (a[0], a[1], za)],
               [(per / tw, (z0 - zref) / th), ((per + L) / tw, (z0 - zref) / th), ((per + L) / tw, (zc - zref) / th), (per / tw, (za - zref) / th)], m)
        b.skin(a, c, a, c, z0, max(za, zc), m, per, zref, ztop=ztop)
        per += L
    if cap is not None:
        b.face([(x, y, ztop(x, y)) for x, y in poly], [(x / capsc, y / capsc) for x, y in poly], cap)

def poly_xf(poly, cx, cy, rz):
    cr, sr = math.cos(rz), math.sin(rz)
    return [(cx + x * cr - y * sr, cy + x * sr + y * cr) for x, y in poly]
