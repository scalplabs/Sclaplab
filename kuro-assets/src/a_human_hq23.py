"""HQ person, realism pass: bike mechanic for the hero bike shop (ka_set_bike_shop).
Young East Asian man, 1.76 m, short dark hair (2.4x the usual hair cards), heather-grey cotton tee, dark work trousers,
a waxed-canvas shop apron, dark sneakers.  On top of the v3 pipeline (MakeHuman CC0 base, KURO skeleton, 29 clips) the
garments get woven fabric maps (cotton jersey, twill, canvas: albedo x vertex colour, roughness, weave normal) and the
skin gets a subtle pore/roughness map.  set_render.py adds subsurface scattering to HQ_Skin at render time.
run: python3 a_human_hq23.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copy
import bpy
import a_human_hq3 as H3
import human_parts2 as P2
import mhbase
import pbrgen
import hq_realism as HR
import numpy as np
from kit import build, TEX

BASE = copy.deepcopy(H3.CFG)
MY = dict(mhbase.MIX, **{'macrodetails_asian-male-young': .85, 'macrodetails_caucasian-male-young': .15,
                         'face_head_head-oval': .35, 'face_nose_nose-scale-horiz-incr': .1, 'face_chin_chin-prominent-incr': .12,
                         'macrodetails_universal-male-young-averagemuscle-minweight': .15,
                         'macrodetails_universal-male-young-maxmuscle-averageweight': .0,
                         'face_mouth_mouth-lowerlip-volume-incr': .12})
VARIANTS = {
    'ka_human_hq_bike_mechanic': dict(mix=MY, height=1.76, laces=True, neck_r=.1, neck_dip=.022, hair_col=0x2a1e16, cap_col=0x140e0a, brows=50, skin=.92,
                                      apron=None,
                                      col={'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04), 'HQ_Sweat': (.32, .32, .33), 'HQ_Chino': (.035, .04, .05),
                                           'HQ_Sneaker': (.04, .04, .045), 'HQ_Sole': (.5, .48, .45)}),
}

FABRIC = {   # material -> (kind, weave repeats over the UV atlas, normal strength)
    'HQ_Sweat': ('fabric_canvas', 5.0, 1.4), 'HQ_Chino': ('fabric_twill', 5.0, 1.4), 'HQ_Apron': ('fabric_canvas', 4.0, 1.6),
    'HQ_Sock': ('fabric_canvas', 10.0, .6), 'HQ_Skirt': ('fabric_twill', 8.0, .9)}

def _neutral(kind):
    """the fabric set with a near-white albedo so the garment colour stays in the vertex colours"""
    fn = f'hq23_{kind}_col.jpg'
    if not os.path.exists(os.path.join(TEX, fn)):
        pbrgen.make('hq23', kind, 1024, 31, (228, 228, 228))
    return fn, f'hq23_{kind}_rgh.jpg', f'hq23_{kind}_nrm.jpg'

def _img(nt, fn, noncolor):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
    if noncolor: n.image.colorspace_settings.name = 'Non-Color'
    return n

def fabric_pass():
    for m in bpy.data.materials:
        key = m.name.split('.')[0]
        if key not in FABRIC or not m.use_nodes: continue
        kind, rep, ns = FABRIC[key]; col, rgh, nrm = _neutral(kind)
        nt = m.node_tree; b = nt.nodes['Principled BSDF']
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep, rep, 1)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
        ci = _img(nt, col, False); ri = _img(nt, rgh, True); ni = _img(nt, nrm, True)
        for n in (ci, ri, ni): nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
        if src is not None: nt.links.new(src, mix.inputs['A'])
        else: mix.inputs['A'].default_value = b.inputs['Base Color'].default_value
        nt.links.new(ci.outputs['Color'], mix.inputs['B']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
        sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(ri.outputs['Color'], sep.inputs['Color']); nt.links.new(sep.outputs['Green'], b.inputs['Roughness'])
        for l in list(b.inputs['Normal'].links): nt.links.remove(l)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = ns
        nt.links.new(ni.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        b.inputs['Sheen Weight'].default_value = .35; b.inputs['Sheen Roughness'].default_value = .5

def skin_pass():
    m = bpy.data.materials.get('HQ_Skin')
    if not m: return
    fn = 'hq23_skin_pores_rgh.jpg'
    if not os.path.exists(os.path.join(TEX, fn)):
        import numpy as np
        from PIL import Image
        rng = np.random.default_rng(41); n = 1024
        pores = pbrgen.blur((rng.random((n, n)) > .965).astype(float), .8); fine = pbrgen.fbm(n, rng, 60, 3, .5)
        h = fine * .5 - pores * 1.2
        Image.fromarray((np.clip(.45 + .15 * fine + .2 * pores, 0, 1) * 255).astype(np.uint8)).convert('RGB').save(os.path.join(TEX, fn), quality=92)
        nrm = pbrgen.normal_from(h, 1.5); Image.fromarray((np.clip(nrm, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, 'hq23_skin_pores_nrm.jpg'), quality=92)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14, 14, 1)
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    ri = _img(nt, fn, True); ni = _img(nt, 'hq23_skin_pores_nrm.jpg', True)
    for n in (ri, ni): nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(ri.outputs['Color'], sep.inputs['Color']); nt.links.new(sep.outputs['Green'], b.inputs['Roughness'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .55
    nt.links.new(ni.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])

_orig_cards = P2.hair_cards
def denser_cards(rt, m, cap, n=1700, seed=5):
    st = HAIR_OPTS.get('style', 'side')
    if st == 'side': return _orig_cards(rt, m, cap, n=int(n * 2.4), seed=seed)
    return HR.styled_cards(rt, m, cap, n=int(n * 2.4), seed=seed, style=st, recede=HAIR_OPTS.get('recede', 0.0), length=HAIR_OPTS.get('length', 1.0))

SAVED = {}
_orig_keep, _orig_solid, _orig_tone = H3.keep_faces, H3.solidify, P2.skin_colors_head
def keep_hook(ob, keep):
    """keep an untrimmed copy of the body (the cloth fitting needs the skin under the clothes)"""
    if 'full' not in SAVED and ob.name.startswith('mh_body') and len(keep) == len(ob.data.polygons):
        c = ob.copy(); c.data = ob.data.copy(); c.modifiers.clear(); c.name = 'hq23_fullbody'
        bpy.context.scene.collection.objects.link(c); c.parent = ob.parent; SAVED['full'] = c
    return _orig_keep(ob, keep)
def solid_hook(ob, t=.002, off=-1):
    if ob.name == 'sweatshirt': H3.subdivide(ob, 1); HR.refit_shirt(ob, SAVED['full'], suit=H3.CFG.get('outfit') == 'suit'); SAVED['shirt'] = ob
    elif ob.name == 'chinos': HR.refit_pants(ob, SAVED['full']); SAVED['pants'] = ob
    return _orig_solid(ob, t, off)
def flat_tone(P):
    return np.tile(P2.lin(np.array([200, 146, 112]) / 255.), (len(P), 1))

# eyebrow / moustache strands are made just before the expressions are built, with a material whose base name is
# HQ_Brow, so human_expr gives them the same shape keys as the skin under them (they move with angry / sad / smile)
HAIR_OPTS = {}
import human_expr
_orig_expr, _orig_brows = human_expr.add_expressions, P2.brow_cards
def dummy_brows(rt, m, head, n=52, w=.0032):
    import bmesh
    from kit import from_bm
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((0, 0, 0), (.001, 0, 0), (0, 0, .001))]; bm.faces.new(vs)
    return from_bm('brows', bm, m, rt)
def expr_hook(rt, mix):
    for o in [o for o in bpy.data.objects if o.name.startswith('brows')]: bpy.data.objects.remove(o)
    body = body_of(); arm = HR.find_arm()
    HR.brow_strands(rt, body, arm, mat_name='HQ_Brow.hairs', **HAIR_OPTS.get('brow', {}))
    if HAIR_OPTS.get('moustache'): HR.mustache(rt, body, arm, mat_name='HQ_Brow.moustache')
    return _orig_expr(rt, mix)
def hooks_on():
    P2.hair_cards = denser_cards; H3.keep_faces = keep_hook; H3.solidify = solid_hook; P2.skin_colors_head = flat_tone
    P2.brow_cards = dummy_brows; human_expr.add_expressions = expr_hook
def hooks_off():
    P2.hair_cards = _orig_cards; H3.keep_faces = _orig_keep; H3.solidify = _orig_solid; P2.skin_colors_head = _orig_tone
    P2.brow_cards = _orig_brows; human_expr.add_expressions = _orig_expr

def body_of():
    c = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('HQ_Skin')
         and o.name != 'hq23_fullbody']
    return max(c, key=lambda o: len(o.data.vertices))

def make(name):
    def fn(rt):
        H3.CFG.clear(); H3.CFG.update(copy.deepcopy(BASE)); H3.CFG.update(copy.deepcopy(VARIANTS[name]))
        SAVED.clear(); HAIR_OPTS.clear()
        hooks_on()
        try: H3.human_hq3(rt)
        finally: hooks_off()
        body = body_of(); arm = HR.find_arm()
        HR.face_sculpt(body, lip_back=.002, lip_thin=.24, mouth_w=-.01, jaw=.004, chin=.002, nose_bridge=.0012, cheek_hollow=.002)
        L, rough = HR.face_tone(body, skin=H3.CFG['skin'])
        objs = HR.bib_apron(rt, SAVED['shirt'], SAVED.get('pants'), SAVED['full'])
        HR.skin_from(objs, [o for o in (SAVED['shirt'], SAVED.get('pants')) if o], soften_below=(1.0, .45))
        fabric_pass(); skin_pass()
        HR.skin_maps(body, rough, 'hq23')
        for a in list(body.data.color_attributes): body.data.color_attributes.remove(a)
        bpy.data.objects.remove(SAVED['full'])
        print('HQ23 lips z', round(float(L['zc']), 4), 'eyes z', round(float(L['EL'][2]), 4), 'nose', np.round(L['nose'], 4))
    fn.keep_origin = False
    return fn

ASSETS = {n: make(n) for n in VARIANTS}
if __name__ == '__main__':
    import traceback
    for n in ASSETS:
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
