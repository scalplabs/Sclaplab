"""Render-time photoreal pass for the KURO sets (Blender / Cycles), usable from any scene:

    import photoreal; photoreal.apply(bpy.context.scene, focus=Vector((x, y, z)), fstop=5.6)

- weathering on the set's own materials (names starting 'Yd' or 'Kit'): soot and rain streaks that run down the walls,
  dirt that collects in corners and creases (AO), grime rising from the ground, worn bright edges (bevel), and a large
  scale tone drift so no two walls read the same; roughness follows the dirt
- glass: real IOR, a little coat, thin roughness drift so reflections break up the way real panes do
- camera: full-frame 36 mm sensor, depth of field on the focus point, a little lens dispersion, soft bloom on lit signs,
  lamps and the sun's glints, a faint vignette
- HDRI=/path/to.exr (env) lights the world from an HDRI instead of the physical sky, if one is given
Nothing here touches the GLB files: it changes the loaded scene only."""
import bpy, math, os

SKIP = ('glass', 'leaf', 'blossom', 'water', 'sign', 'lamp', 'headl', 'taill', 'pendant', 'flag', 'emit', 'air',
        'hedge', 'grass', 'awning', 'van', 'car', 'tyre', 'bronze', 'lobbyceiling', 'shopback', 'mast')

def _principled(mat):
    if not mat or not mat.use_nodes: return None
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED': return n
    return None

def _emissive(p):
    """a solid glowing material (sign, lamp); facades whose lit windows come from an emission map still weather"""
    s = p.inputs.get('Emission Strength')
    return s is not None and s.default_value > 0.05 and not p.inputs['Emission Color'].is_linked and \
        sum(p.inputs['Emission Color'].default_value[:3]) > 0.05

def weather_material(mat, amount=1.0):
    """wrap the material's base colour and roughness in a grime network"""
    p = _principled(mat)
    if p is None or mat.get('_weathered'): return False
    if p.inputs['Alpha'].is_linked or p.inputs['Alpha'].default_value < .99: return False
    if p.inputs.get('Transmission Weight') and p.inputs['Transmission Weight'].default_value > .1: return False
    nt = mat.node_tree; N = nt.nodes.new; L = nt.links.new
    geo = N('ShaderNodeNewGeometry'); pos = geo.outputs['Position']

    def noise(scale_vec, scale, detail, rough=.6):
        sv = N('ShaderNodeVectorMath'); sv.operation = 'MULTIPLY'; sv.inputs[1].default_value = scale_vec
        L(pos, sv.inputs[0]); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
        nz.inputs['Detail'].default_value = detail; nz.inputs['Roughness'].default_value = rough
        L(sv.outputs['Vector'], nz.inputs['Vector']); return nz.outputs['Fac']

    def rng(sock, a, b, lo=0.0, hi=1.0):
        m = N('ShaderNodeMapRange'); m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b
        m.inputs['To Min'].default_value = lo; m.inputs['To Max'].default_value = hi; m.clamp = True
        L(sock, m.inputs['Value']); return m.outputs['Result']

    def math_(op, a, b=None, val=None):
        m = N('ShaderNodeMath'); m.operation = op; m.use_clamp = op in ('ADD', 'MULTIPLY')
        L(a, m.inputs[0]) if not isinstance(a, float) else m.inputs[0].__setattr__('default_value', a)
        if b is not None: L(b, m.inputs[1])
        elif val is not None: m.inputs[1].default_value = val
        return m.outputs[0]

    # rain / soot streaks: noise squashed hard along z so it runs down the facade, broken up by a second noise
    streak = rng(noise((1.6, 1.6, .035), 1.0, 8, .65), .42, .72)
    breakup = rng(noise((.08, .08, .08), 1.0, 3), .3, .65, .25, 1.0)
    streak = math_('MULTIPLY', streak, breakup)
    # dirt climbing from the ground: strongest at street level, gone by ~4 m, ragged top edge
    sz = N('ShaderNodeSeparateXYZ'); L(pos, sz.inputs[0])
    zr = N('ShaderNodeMapRange'); zr.inputs['From Min'].default_value = 0.0; zr.inputs['From Max'].default_value = 4.0
    zr.inputs['To Min'].default_value = 1.0; zr.inputs['To Max'].default_value = 0.0; zr.clamp = True
    L(sz.outputs['Z'], zr.inputs['Value'])
    ground = math_('MULTIPLY', zr.outputs['Result'], rng(noise((.9, .9, .9), 1.0, 6), .3, .7, .4, 1.0))
    # dirt in corners and creases
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .8; ao.samples = 8
    cavity = rng(ao.outputs['AO'], .35, .95, 1.0, 0.0)
    # worn bright edges: where the bevelled normal leans away from the true normal
    bev = N('ShaderNodeBevel'); bev.inputs['Radius'].default_value = .025; bev.samples = 6
    dp = N('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; L(bev.outputs['Normal'], dp.inputs[0]); L(geo.outputs['Normal'], dp.inputs[1])
    edge = math_('MULTIPLY', rng(dp.outputs['Value'], .995, .9), rng(noise((3, 3, 3), 1.0, 4), .45, .65))
    # total grime
    g = math_('ADD', math_('MULTIPLY', streak, val=.75 * amount), math_('MULTIPLY', ground, val=.6 * amount))
    g = math_('ADD', g, math_('MULTIPLY', cavity, val=.7 * amount))
    # colour: the original, times a large-scale tone drift, darkened toward a sooty brown, lifted on worn edges
    src = p.inputs['Base Color']
    if src.is_linked: base = src.links[0].from_socket
    else:
        rgb = N('ShaderNodeRGB'); rgb.outputs[0].default_value = src.default_value; base = rgb.outputs[0]
    drift = rng(noise((.03, .03, .03), 1.0, 2), .3, .7, .9, 1.08)
    tone = N('ShaderNodeMix'); tone.data_type = 'RGBA'; tone.blend_type = 'MULTIPLY'; tone.inputs['Factor'].default_value = 1.0
    L(base, tone.inputs['A']); cd = N('ShaderNodeCombineXYZ'); [L(drift, cd.inputs[i]) for i in range(3)]
    L(cd.outputs[0], tone.inputs['B'])
    dirt = N('ShaderNodeMix'); dirt.data_type = 'RGBA'; dirt.blend_type = 'MULTIPLY'
    L(g, dirt.inputs['Factor']); L(tone.outputs['Result'], dirt.inputs['A']); dirt.inputs['B'].default_value = (.3, .27, .23, 1)
    wear = N('ShaderNodeMix'); wear.data_type = 'RGBA'; wear.blend_type = 'SCREEN'
    L(math_('MULTIPLY', edge, val=.35 * amount), wear.inputs['Factor']); L(dirt.outputs['Result'], wear.inputs['A'])
    wear.inputs['B'].default_value = (.55, .53, .5, 1)
    L(wear.outputs['Result'], src)
    # roughness: dirt is matte
    rs = p.inputs['Roughness']
    if rs.is_linked: r0 = rs.links[0].from_socket
    else:
        v = N('ShaderNodeValue'); v.outputs[0].default_value = rs.default_value; r0 = v.outputs[0]
    # glossy parts (window panes in the facade maps) keep their gloss, so the windows still mirror the sky
    keep = rng(r0, .12, .4, 0.0, 1.0)
    L(math_('ADD', r0, math_('MULTIPLY', math_('MULTIPLY', g, keep), val=.25)), rs)
    mat['_weathered'] = 1
    return True

def glass_material(mat):
    p = _principled(mat)
    if p is None: return False
    p.inputs['IOR'].default_value = 1.52
    if 'Coat Weight' in p.inputs: p.inputs['Coat Weight'].default_value = max(p.inputs['Coat Weight'].default_value, .3)
    nt = mat.node_tree
    if not p.inputs['Roughness'].is_linked:
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .6
        m = nt.nodes.new('ShaderNodeMapRange'); m.inputs['To Min'].default_value = .0; m.inputs['To Max'].default_value = .06
        nt.links.new(nz.outputs['Fac'], m.inputs['Value']); nt.links.new(m.outputs['Result'], p.inputs['Roughness'])
    return True

def weather_all(amount=1.0):
    n = ng = 0
    for mat in bpy.data.materials:
        nm = mat.name.lower(); p = _principled(mat)
        if p is None: continue
        if 'glass' in nm:
            ng += glass_material(mat); continue
        if not (mat.name.startswith('Yd') or mat.name.startswith('Kit') or mat.name.startswith('yd_')): continue
        if any(k in nm for k in SKIP) or _emissive(p): continue
        n += weather_material(mat, amount)
    print('PHOTOREAL weathered', n, 'glass', ng)

def hdri_world(scene, path, strength=1.0, rot_deg=0.0):
    w = scene.world; nt = w.node_tree
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(path)
    mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value[2] = math.radians(rot_deg)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]
    nt.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength

def camera(cam, focus=None, fstop=None):
    cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36.0
    if focus is not None and fstop:
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (focus - cam.location).length
        cam.data.dof.aperture_fstop = fstop; cam.data.dof.aperture_blades = 7; cam.data.dof.aperture_rotation = math.radians(10)

def compositor(scene, bloom=.25, dispersion=.005, vignette=.22):
    ng = bpy.data.node_groups.new('photoreal_comp', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N = ng.nodes.new; L = ng.links.new
    rl = N('CompositorNodeRLayers'); out = N('NodeGroupOutput'); img = rl.outputs['Image']
    if bloom:
        gl = N('CompositorNodeGlare'); gl.inputs['Type'].default_value = 'Bloom'
        gl.inputs['Threshold'].default_value = 3.0   # only lamps, signs and sun glints, not the daylit sky; gl.inputs['Strength'].default_value = bloom; gl.inputs['Size'].default_value = .6
        L(img, gl.inputs['Image']); img = gl.outputs['Image']
    if dispersion:
        ld = N('CompositorNodeLensdist'); ld.inputs['Dispersion'].default_value = dispersion; ld.inputs['Distortion'].default_value = 0.0   # straight lines stay straight on buildings
        ld.inputs['Fit'].default_value = True; L(img, ld.inputs['Image']); img = ld.outputs['Image']
    if vignette:
        em = N('CompositorNodeEllipseMask')
        for k, v in (('Size', (1.25, 1.25)),):
            if k in em.inputs: em.inputs[k].default_value = v
        bl = N('CompositorNodeBlur');
        if 'Size' in bl.inputs:
            try: bl.inputs['Size'].default_value = (400, 400)
            except Exception: pass
        L(em.outputs[0], bl.inputs['Image'])
        mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - vignette; mr.inputs['To Max'].default_value = 1.0
        L(bl.outputs[0], mr.inputs['Value'])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        L(img, mx.inputs['A']); cmb = N('ShaderNodeCombineXYZ'); [L(mr.outputs['Result'], cmb.inputs[i]) for i in range(3)]
        L(cmb.outputs[0], mx.inputs['B']); img = mx.outputs['Result']
    L(img, out.inputs[0])
    scene.render.compositor_device = 'CPU'      # the GPU compositor needs a display this machine lacks
    scene.compositing_node_group = ng

def apply(scene, focus=None, fstop=None, weather=1.0, bloom=.25):
    weather_all(weather) if weather else None
    camera(scene.camera, focus, fstop)
    if os.environ.get('HDRI'): hdri_world(scene, os.environ['HDRI'], float(os.environ.get('HDRI_S', 1.0)), float(os.environ.get('HDRI_ROT', 0)))
    try: compositor(scene, bloom, dispersion=float(os.environ.get('DISP', .0015)))
    except Exception as ex: print('PHOTOREAL comp skipped:', ex)
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, 'denoiser'): scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.max_bounces = max(scene.cycles.max_bounces, 12); scene.cycles.glossy_bounces = max(scene.cycles.glossy_bounces, 6)
    scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'
