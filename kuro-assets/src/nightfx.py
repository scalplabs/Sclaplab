"""Render-time night look for the KURO Yeouido set (Blender / Cycles). Nothing here touches the GLB files.

    NIGHTFX=1 python3 lm_render.py ka_set_yeouido night out.jpg ...

- windows: every facade's lit-window map is broken into single windows (one cell per bay and floor, read from the
  facade's tile grid); each window is on or off by chance (most offices half dark after hours), warm, neutral or cool
  white, and a little brighter or dimmer, so towers stop glowing like flat panels
- aviation lights: red obstruction lights on the roof corners of everything over 60 m, and a white strobe on the 200 m+
- facade lighting: uplights washing the landmark towers (63, Parc1, LG Twin, IFC, FKI), warm gold or white
- street lights: a light under every street-lamp head and park lamp
- light trails: long-exposure head and tail light streaks in the lanes of every road (white one way, red the other)
- river: smoother, darker water so the whole skyline mirrors in the Han; a deep blue night sky with a warm city glow
Env: TRAILS=0 turns the trails off, WINDOWS_ON=.45 sets the share of lit windows, UPLIGHT=1.0 scales the facade lights."""
import bpy, math, os, random, sys
from mathutils import Vector

def _principled(mat):
    if not mat or not mat.use_nodes: return None
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED': return n
    return None

def windows(on=.45, boost=2.4):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from a_yd_kit import SKIN, ALIAS
    except Exception: SKIN, ALIAS = {}, {}
    n = 0
    for mat in bpy.data.materials:
        if not mat.name.startswith('Yd_'): continue
        p = _principled(mat)
        if p is None or not p.inputs['Emission Color'].is_linked: continue
        style = mat.name[3:].split('.')[0]; style = ALIAS.get(style, style)
        bays, floors = (SKIN[style][0], SKIN[style][1]) if style in SKIN else (4, 4)
        if style.startswith('apt'): bays, floors = max(bays, 6), max(floors, 4)
        nt = mat.node_tree; N = nt.nodes.new; L = nt.links.new
        src = p.inputs['Emission Color'].links[0].from_socket
        uv = N('ShaderNodeUVMap'); sep = N('ShaderNodeSeparateXYZ'); L(uv.outputs['UV'], sep.inputs[0])
        def cell(sock, k):
            m = N('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = k; L(sock, m.inputs[0])
            f = N('ShaderNodeMath'); f.operation = 'FLOOR'; L(m.outputs[0], f.inputs[0]); return f.outputs[0]
        oi = N('ShaderNodeObjectInfo')
        cmb = N('ShaderNodeCombineXYZ'); L(cell(sep.outputs['X'], bays), cmb.inputs['X']); L(cell(sep.outputs['Y'], floors), cmb.inputs['Y'])
        rr = N('ShaderNodeMath'); rr.operation = 'MULTIPLY'; rr.inputs[1].default_value = 1000; L(oi.outputs['Random'], rr.inputs[0]); L(rr.outputs[0], cmb.inputs['Z'])
        wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L(cmb.outputs[0], wn.inputs['Vector'])
        # floors light up in runs (whole office floors on), so mix a per-floor noise with the per-window one
        cmbf = N('ShaderNodeCombineXYZ'); L(cell(sep.outputs['Y'], floors), cmbf.inputs['Y']); L(rr.outputs[0], cmbf.inputs['Z'])
        wf = N('ShaderNodeTexWhiteNoise'); wf.noise_dimensions = '3D'; L(cmbf.outputs[0], wf.inputs['Vector'])
        mixv = N('ShaderNodeMix'); mixv.data_type = 'FLOAT'; mixv.inputs['Factor'].default_value = .55
        L(wn.outputs['Value'], mixv.inputs['A']); L(wf.outputs['Value'], mixv.inputs['B'])
        on_ = N('ShaderNodeMath'); on_.operation = 'LESS_THAN'; on_.inputs[1].default_value = min(.9, on + .2) if style.startswith('apt') else on   # homes are lit more than offices at night
        L(mixv.outputs['Result'], on_.inputs[0])
        lvl = N('ShaderNodeMapRange'); lvl.inputs['To Min'].default_value = .04; lvl.inputs['To Max'].default_value = boost
        L(on_.outputs[0], lvl.inputs['Value'])
        # colour: warm tungsten / neutral / cool LED per window
        ramp = N('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
        cr.elements[0].position = 0.0; cr.elements[0].color = (1.0, .72, .42, 1)
        cr.elements[1].position = .45; cr.elements[1].color = (1.0, .9, .74, 1)
        e3 = cr.elements.new(.8); e3.color = (.78, .88, 1.0, 1)
        sepc = N('ShaderNodeSeparateColor'); L(wn.outputs['Color'], sepc.inputs[0]); L(sepc.outputs[0], ramp.inputs['Fac'])
        m1 = N('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs['Factor'].default_value = 1
        L(src, m1.inputs['A']); L(ramp.outputs['Color'], m1.inputs['B'])
        m2 = N('ShaderNodeVectorMath'); m2.operation = 'SCALE'; L(m1.outputs['Result'], m2.inputs[0]); L(lvl.outputs['Result'], m2.inputs['Scale'])
        L(m2.outputs['Vector'], p.inputs['Emission Color'])
        n += 1
    print('NIGHTFX windows', n)

def _bbox(o):
    ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector((min(v.x for v in ws), min(v.y for v in ws), min(v.z for v in ws))), Vector((max(v.x for v in ws), max(v.y for v in ws), max(v.z for v in ws)))

def _sphere(name, loc, r, mat):
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; me.materials.append(mat)
    return o

def _emat(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = s
    return m

def aviation(minh=90.0):
    red = _emat('nfx_aviation_red', (1, .05, .02), 60); white = _emat('nfx_strobe', (1, 1, 1), 120)
    n = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.name.startswith(('tree', 'nfx', 'air', 'lamp', 'yd_water', 'yd_island', 'yd_ring', 'yd_road', 'yd_block', 'yd_bank', 'yd_far', 'yd_hill', 'yd_namsan', 'yd_mount', 'yd_bridge', 'yd_mapo', 'yd_wonhyo', 'yd_seogang', 'yd_hangang', 'yd_saetgang', 'apt_')): continue
        mn, mx = _bbox(o)
        if mx.z < minh or mx.z > 400 or (mx.x - mn.x) > 160 or (mx.y - mn.y) > 160 or abs(mn.x) > 2100 or abs(mn.y) > 900: continue
        for x, y in ((mn.x, mn.y), (mx.x, mn.y), (mx.x, mx.y), (mn.x, mx.y)):
            _sphere('nfx_av', (x + (1 if x == mn.x else -1), y + (1 if y == mn.y else -1), mx.z + .6), .45, red); n += 1
        if mx.z > 200: _sphere('nfx_strobe', ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z + 2), .7, white)
    print('NIGHTFX aviation', n)

def uplights(scale=1.0):
    """wash the landmark facades from below"""
    looks = {'yd_63': ((1, .78, .45), 1.0), 'yd_parc1': ((1, .35, .25), .8), 'yd_lgtwin': ((1, .8, .5), .8), 'yd_ifc': ((.85, .92, 1), .7),
             'yd_fki': ((.9, .95, 1), .6), 'yd_krx': ((1, .85, .6), .4), 'yd_assembly': ((1, .9, .75), .9), 'yd_kbs': ((1, .9, .8), .4)}
    n = 0
    for o in list(bpy.data.objects):
        key = next((k for k in looks if o.name.startswith(k)), None)
        if key is None or o.type != 'MESH': continue
        mn, mx = _bbox(o); h = mx.z - mn.z
        if h < 25: continue
        col, k = looks[key]; c = (mn + mx) / 2; R = max(mx.x - mn.x, mx.y - mn.y) / 2 + 6
        for i in range(6):
            a = i / 6 * 2 * math.pi; p = Vector((c.x + math.cos(a) * R, c.y + math.sin(a) * R, mn.z + .5))
            L = bpy.data.objects.new('nfx_up', bpy.data.lights.new('nfx_up', 'SPOT')); bpy.context.scene.collection.objects.link(L)
            L.location = p; tgt = Vector((c.x, c.y, mn.z + h * .8))
            L.rotation_euler = (tgt - p).to_track_quat('-Z', 'Y').to_euler()
            L.data.spot_size = math.radians(22); L.data.spot_blend = .6; L.data.color = col; L.data.shadow_soft_size = .5
            L.data.energy = 4.0e6 * k * scale * (h / 200) ** 2; n += 1
    print('NIGHTFX uplights', n)

def streetlights(energy=5000):
    n = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH': continue
        if o.name.startswith('lamp_'): p, e, col = o.matrix_world @ Vector((2.2, 0, 8.6)), energy, (1, .84, .62)
        elif o.name.startswith('parklamp'): p, e, col = o.matrix_world @ Vector((0, 0, 3.9)), energy * .04, (1, .86, .66)
        else: continue
        L = bpy.data.objects.new('nfx_lamp', bpy.data.lights.new('nfx_lamp', 'SPOT' if o.name.startswith('lamp_') else 'POINT'))
        bpy.context.scene.collection.objects.link(L); L.location = p; L.data.energy = e; L.data.color = col; L.data.shadow_soft_size = .25
        if L.data.type == 'SPOT': L.data.spot_size = math.radians(110); L.data.spot_blend = .9
        n += 1
    print('NIGHTFX street lights', n)

def trails(seed=7):
    """long-exposure car light streaks: thin emissive ribbons in the lanes"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import a_set_yeouido as Y
    tmp = bpy.data.objects.new('nfx_tmp', None); bpy.context.scene.collection.objects.link(tmp)
    net = Y.Net(Y.offset(Y.chaikin(Y.SHORE, 3), -35)); Y.build_roads(tmp, net, random.Random(2026))
    for o in list(tmp.children): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.objects.remove(tmp, do_unlink=True)
    rnd = random.Random(seed)
    W = _emat('nfx_head', (1, .86, .62), 14); R = _emat('nfx_tail', (1, .06, .03), 18)
    V = []; F = []; MI = []
    def ribbon(p, q, z, w, mi):
        d = (q - p).normalized(); s = Vector((-d.y, d.x, 0)) * w / 2; i = len(V)
        V.extend([p - s + Vector((0, 0, z)), q - s + Vector((0, 0, z)), q + s + Vector((0, 0, z)), p + s + Vector((0, 0, z))]); F.append((i, i + 1, i + 2, i + 3)); MI.append(mi)
    for (x0, y0, x1, y1, w, kind) in net.segs:
        L_ = math.hypot(x1 - x0, y1 - y0); u = Vector(((x1 - x0) / L_, (y1 - y0) / L_, 0)); nrm = Vector((-u.y, u.x, 0)); h = w / 2
        lanes = min(3, max(1, int(w / 3.4) // 2)); base = Vector((x0, y0, 0))
        for sd in (-1, 1):
            for ln in range(lanes):
                off = (ln + .5) * h / lanes
                for k in range(int(L_ / 60) + 1):
                    if rnd.random() < .35: continue
                    a = rnd.uniform(0, L_ - 10); b = min(L_ - 2, a + rnd.uniform(25, 140))
                    for lat in (-.75, .75):
                        p = base + u * a + nrm * (sd * off + lat); q = base + u * b + nrm * (sd * off + lat)
                        # the lane's traffic heads one way: we see tail lights on one side of the road, head lights on the other
                        mi = 1 if sd < 0 else 0
                        ribbon(p, q, .7 if mi == 0 else .85, .07 + rnd.uniform(0, .05), mi)
    me = bpy.data.meshes.new('nfx_trails'); me.from_pydata(V, [], F); me.materials.append(W); me.materials.append(R)
    for f, m in zip(me.polygons, MI): f.material_index = m
    o = bpy.data.objects.new('nfx_trails', me); bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = False; o.visible_diffuse = True
    print('NIGHTFX trails', len(F))

def river_and_sky(scene):
    for m in bpy.data.materials:
        if m.name.startswith('YdHanRiver') or m.name.startswith('YdPondWater'):
            p = _principled(m)
            if p: p.inputs['Roughness'].default_value = .025; p.inputs['Base Color'].default_value = (.008, .014, .018, 1)
    w = scene.world; nt = w.node_tree; bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]
    tc = nt.nodes.new('ShaderNodeTexCoord'); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sz.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (.024, .016, .018, 1)       # warm city glow at the horizon
    e = cr.elements.new(.1); e.color = (.006, .01, .032, 1)
    cr.elements[1].position = .45; cr.elements[1].color = (.0015, .003, .012, 1)      # deep blue overhead
    nt.links.new(sz.outputs['Z'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0

def gold63(strength=.42):
    """the 63 Building's mirror-gold skin glows warm from the offices behind it at night, floor by floor"""
    for mat in bpy.data.materials:
        if not mat.name.startswith('YdGold63Glass'): continue
        p = _principled(mat); nt = mat.node_tree; N = nt.nodes.new; L = nt.links.new
        p.inputs['Metallic'].default_value = .55
        tc = N('ShaderNodeTexCoord'); wv = N('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
        wv.inputs['Scale'].default_value = 1.0; wv.inputs['Distortion'].default_value = 0.0
        sc = N('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = .0805     # Blender's Z bands repeat every 2*pi/20 units: one band per 3.9 m floor
        L(tc.outputs['Object'], sc.inputs[0]); L(sc.outputs['Vector'], wv.inputs['Vector'])
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .08; L(tc.outputs['Object'], nz.inputs['Vector'])
        mx = N('ShaderNodeMath'); mx.operation = 'MULTIPLY'; L(wv.outputs['Fac'], mx.inputs[0]); L(nz.outputs['Fac'], mx.inputs[1])
        mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .1; mr.inputs['From Max'].default_value = .6
        mr.inputs['To Min'].default_value = .25; mr.inputs['To Max'].default_value = 1.0; L(mx.outputs[0], mr.inputs['Value'])
        p.inputs['Emission Color'].default_value = (1.0, .58, .22, 1); L(mr.outputs['Result'], p.inputs['Emission Strength'])
        sm = N('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = strength; L(mr.outputs['Result'], sm.inputs[0]); L(sm.outputs[0], p.inputs['Emission Strength'])
    print('NIGHTFX 63 glow')

def apply(scene):
    windows(float(os.environ.get('WINDOWS_ON', .45)))
    aviation(); uplights(float(os.environ.get('UPLIGHT', 1.0))); streetlights(); gold63()
    if os.environ.get('TRAILS', '1') != '0': trails()
    river_and_sky(scene)
