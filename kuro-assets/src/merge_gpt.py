"""Merge the user's GPT-made Yeouido (real OSM positions, roads, terrain, park) with the KURO set's detail.

    python3 merge_gpt.py GPT.blend FACADES.json OUT.blend [night]

Keeps the GPT file as the base (terrain, road network, park, vegetation, bridges, the merged blocks of small
buildings). On top of it:
  - the researched landmark models (63, Parc1 with The Hyundai, IFC with Conrad, FKI, KRX, the National Assembly)
    replace GPT's simple versions, each fitted to GPT's real position and footprint angle
  - every other named building in the GPT file (about 60, from OSM) is rebuilt at its real footprint and height with
    the KURO kit: curtain-wall or stone skins, lobbies, rooftops, podium shops; apartment blocks become proper
    Korean apartment slabs with their dong numbers; Brighten Yeouido gets balconies and terraces
  - Korean signage on all of them: the real company names at the top, name plinths with the real building names,
    lit shop fascias, window lettering and vertical signs on the low blocks
  - night (with 'night'): the nightfx look plus window lights for the GPT blocks
The GPT file is opened with its scripts disabled and is not changed on disk."""
import sys, os, json, math, random, time
T0 = time.time()
def T(msg): print(f'[{time.time() - T0:7.1f}s] {msg}', flush=True)
SRC = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SRC)
import bpy
from mathutils import Vector, Matrix

GPT, FAC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NIGHT = len(sys.argv) > 4 and sys.argv[4] == 'night'
bpy.ops.wm.open_mainfile(filepath=GPT, load_ui=False, use_scripts=False)
import kit
from a_yd_kit import *
import a_yd_kit, a_yd_named, a_yd_signs
GLB = os.path.join(SRC, '..', 'glb')
F = {f['name']: f for f in json.load(open(FAC))}
Z0 = 12.0         # GPT's island ground (terrain and pavements) is at 12 m; its facades start buried at 5 m
ZASM = 15.0       # top of the National Assembly's raised terrace in the GPT file
import numpy as np, bmesh

def hull2d(pts):
    pts = sorted(set((round(p[0], 2), round(p[1], 2)) for p in pts))
    if len(pts) < 3: return pts
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    lo, hi = half(pts), half(pts[::-1])
    return lo[:-1] + hi[:-1]          # counter-clockwise

def grow(poly, d):
    cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
    out = []
    for x, y in poly:
        v = Vector((x - cx, y - cy)); l = v.length or 1
        out.append((x + v.x / l * d, y + v.y / l * d))
    return out

def inside_convex(P, poly):
    """P: (n,2) array; poly counter-clockwise convex -> bool mask"""
    m = np.ones(len(P), bool)
    for i in range(len(poly)):
        ax, ay = poly[i]; bx, by = poly[(i + 1) % len(poly)]
        m &= (bx - ax) * (P[:, 1] - ay) - (by - ay) * (P[:, 0] - ax) >= -1e-6
    return m

root = bpy.data.objects.new('KURO_detail', None); bpy.context.scene.collection.objects.link(root); root.location = (0, 0, Z0)

def kabsch(P, Q):
    """rotation angle and translation that map points P (mine) onto Q (GPT), best fit"""
    pc = Vector((sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)))
    qc = Vector((sum(q[0] for q in Q) / len(Q), sum(q[1] for q in Q) / len(Q)))
    sxx = sxy = 0.0
    for p, q in zip(P, Q):
        a = Vector(p) - pc; b = Vector(q) - qc
        sxx += a.x * b.x + a.y * b.y; sxy += a.x * b.y - a.y * b.x
    ang = math.atan2(sxy, sxx)
    c, s = math.cos(ang), math.sin(ang)
    t = qc - Vector((c * pc.x - s * pc.y, s * pc.x + c * pc.y))
    return ang, t

def place_glb(name, ang, t, z=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, name + '.glb'))
    hold = bpy.data.objects.new('hold_' + name, None); bpy.context.scene.collection.objects.link(hold)
    for o in set(bpy.data.objects) - before - {hold}:
        if o.parent is None: o.parent = hold
    hold.location = (t.x, t.y, Z0 if z is None else z); hold.rotation_euler = (0, 0, ang)
    return hold

def c(nm): return (F[nm]['cx'], F[nm]['cy'])
def nearest_angle(deg_choices, target):
    return min(deg_choices, key=lambda a: abs((a - target + 180) % 360 - 180))

# ---- global rotation of my set onto GPT, from the island-wide landmarks (my island frame -> GPT)
mine = {'63': (1700, 10), 'parc1': (308, 250), 'ifc': (330, -150), 'fki': (-560, 130), 'assembly': (-1060, 46)}
gpts = {'63': c('63빌딩'), 'parc1': ((F['파크원 타워1']['cx'] + F['NH금융타워(타워2)']['cx']) / 2, (F['파크원 타워1']['cy'] + F['NH금융타워(타워2)']['cy']) / 2),
        'ifc': c('Three IFC'), 'fki': c('전경련회관'), 'assembly': (-3113.5, 1247.5)}
GANG, _ = kabsch([mine[k] for k in mine], [gpts[k] for k in mine])
gdeg = math.degrees(GANG); T('x'); print('GLOBAL ROTATION', round(gdeg, 1))

replaced = set()
def fit_single(glb, fac, body_local, long_x=True):
    f = F[fac]; opts = [f['ang'] + k * 90 for k in range(4)]
    if long_x: opts = [a for a in opts if ((a - f['ang']) % 180 == 0) == (f['L'] >= f['W'])] or opts
    a = math.radians(nearest_angle(opts, gdeg))
    cr, sr = math.cos(a), math.sin(a); bx, by = body_local
    t = Vector((f['cx'] - (cr * bx - sr * by), f['cy'] - (sr * bx + cr * by)))
    place_glb(glb, a, t); replaced.add(fac)

fit_single('ka_yd_63', '63빌딩', (60, 0))
fit_single('ka_yd_fki', '전경련회관', (0, 0))
fit_single('ka_yd_krx', 'KRX한국거래소서울사무소', (0, 4))
# Parc1 and IFC: several towers each, fitted together
a, t = kabsch([(-22.1, 79.8), (79.4, 19.4), (-15.6, -62.5)], [gpts['parc1'], c('페어몬트 앰배서더 서울'), c('더현대 서울')])
place_glb('ka_yd_parc1', a, t); replaced |= {'파크원 타워1', 'NH금융타워(타워2)', '페어몬트 앰배서더 서울', '더현대 서울'}
a, t = kabsch([(-70, 30), (5, 75), (75, 40), (70, -55)], [c('Three IFC'), c('One IFC'), c('Two IFC'), c('Conrad Seoul')])
replaced |= {'하나증권빌딩', '여의도우체국'}      # rebuilt in detail by a_yd_batch1 (TP Tower, Post Tower)
place_glb('ka_yd_ifc', a, t); replaced |= {'Three IFC', 'One IFC', 'Two IFC', 'Conrad Seoul', 'IFC mall (North Gate)', 'IFC mall (South Gate)'}
# the Assembly sits square to the street grid, its front facing down the island (south-east) like GPT's
a = math.radians(38.0); ca, sa = math.cos(a), math.sin(a)
hasm = place_glb('ka_yd_assembly', a, Vector((-3113.5 - (ca * 0 - sa * 45.8), 1247.5 - (sa * 0 + ca * 45.8))), ZASM)
for o in list(hasm.children_recursive):
    if o.name.startswith(('yd_assembly_grounds', 'tree_')): bpy.data.objects.remove(o, do_unlink=True)   # GPT has its own garden
# GPT's own Assembly block, roof and dome inside its terrace object
wd = bpy.data.objects.get('국회 • 월대와 중앙 정원')
if wd:
    bm = bmesh.new(); bm.from_mesh(wd.data); mw = wd.matrix_world
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if max((mw @ v.co).z for v in f.verts) > 24], context='FACES')
    bm.to_mesh(wd.data); bm.free()
# the terrain bulges up to 38 m around the 63 Building; its real site is flat
ter = bpy.data.objects.get('Seoul • terrain')
if ter:
    mw = ter.matrix_world; mi = mw.inverted(); c63 = Vector(c('63빌딩'))
    for v in ter.data.vertices:
        wv = mw @ v.co
        d = (wv.xy - c63).length
        if d < 220 and wv.z > Z0: v.co = mi @ Vector((wv.x, wv.y, Z0 + (wv.z - Z0) * max(0, (d - 160) / 60)))

# ---- GPT objects that the detailed versions replace
gone = [F[n]['obj'] for n in replaced if n in F] + ['국회의사당 • 녹청 돔과 열주']
for nm in gone:
    o = bpy.data.objects.get(nm)
    if o: bpy.data.objects.remove(o, do_unlink=True)

# ---- named buildings rebuilt with the kit at their real footprints
BRAND = {'KB국민은행 본점': 'KB국민은행', 'KB금융타워': 'KB금융그룹', 'KB국민은행여의도전자센터': 'KB국민은행', 'KDB산업은행 본점': 'KDB산업은행',
         'KTB빌딩': 'KTB', 'KT여의도타워': 'kt', 'SK증권빌딩': 'SK증권', 'The-K타워': 'The-K 타워', '교보증권빌딩': '교보증권',
         '금융감독원': '금융감독원', '금융투자교육원': '금융투자교육원', '노총회관': '한국노총', '동양증권빌딩': '동양증권',
         '메리츠화재여의도사옥': '메리츠화재', '신영증권빌딩': '신영증권', '신한금융투자타워': '신한투자증권', '여의도우체국': 'POST TOWER',
         '유화증권빌딩': '유화증권', '하나금용투자빌딩': '하나증권', '하나증권빌딩': '하나증권', '한국수출입은행': '한국수출입은행',
         '한국전력공사 남서울본부': '한국전력', '한화손해보험빌딩': '한화손해보험', '파이내셜뉴스빌딩': '파이낸셜뉴스', '여의도메리어트파크센터': 'Marriott',
         '앙사나 레지던스 여의도 서울': 'ANGSANA', '에스트레뉴 오피스텔': 'S-TRENUE', '오투타워': 'O2 TOWER', '여의도백화점': '여의도백화점',
         '홍우빌딩': '', '대영빌딩': '', '대오빌딩': '', '원창빌딩': '', '일신빌딩': '', '아일렉스': '', '프리베로오피스텔': '', '삼희익스콘벤처타워 오피스텔': '',
         '전경련회관 컨퍼런스센터': ''}
STYLE = {'azure': ['cw_blue', 'cw_silver', 'cw_dark'], 'silver': ['cw_silver', 'cw_blue'], 'ink': ['cw_dark', 'cw_bronze'],
         'grey': ['stone_grey', 'stone_beige'], 'pearl': ['stone_beige'], 'vermillion': ['stone_red'], 'brass': ['cw_gold'], 'roof': ['stone_grey', 'cw_dark']}
a_yd_kit.BLDG = []
made = 0
for nm, f in F.items():
    if nm in replaced or nm.startswith(('101동', '102동', '103동', '앵커원')): continue
    o = bpy.data.objects.get(f['obj'])
    poly = [tuple(p) for p in f['hull']]
    if len(poly) < 3: continue
    rnd = random.Random(nm); h = f['h']
    mat = next((m for m, _ in f['mat'] if m in STYLE and m != 'roof'), f['mat'][0][0] if f['mat'] else 'grey')
    is_apt = nm.endswith('동') and len(nm) <= 3
    if is_apt:
        L, W, ang = f['L'], f['W'], f['ang']
        if W > L: L, W, ang = W, L, ang + 90
        floors = max(5, int(h / 2.8) - 2)
        apartment(root, 'gpt_' + nm, f['cx'], f['cy'], math.radians(ang), L, floors, rnd=rnd, D=max(9.0, min(W, 16.0)),
                  dong=nm[:-1], brand='YEOUIDO', front=rnd.choice(['apt_white', 'apt_cream']), back='apt_corr')
    elif h < 30:
        lowrise(root, 'gpt_' + nm, poly, max(2, int(h / 3.6)), rnd.choice(['stone_beige', 'stone_grey', 'cw_dark']), rnd)
    else:
        style = rnd.choice(STYLE.get(mat, ['stone_beige']))
        floors = max(4, int((h - 8) / 4.0))
        pod = ('cw_dark', 1) if h > 60 and rnd.random() < .5 else None
        office(root, 'gpt_' + nm, poly, floors, style, rnd, podium=pod, crown='frame' if h > 120 and rnd.random() < .4 else None)
    if a_yd_kit.BLDG and a_yd_kit.BLDG[-1]['name'] == 'gpt_' + nm:
        a_yd_kit.BLDG[-1]['brand'] = BRAND.get(nm, nm.replace('빌딩', '').replace('사옥', '').strip() if h > 40 else '')
        a_yd_kit.BLDG[-1]['title'] = nm
    if o: bpy.data.objects.remove(o, do_unlink=True)
    made += 1
T('x'); print('REBUILT', made)

# ---- Brighten Yeouido at its real tower positions
for nm, fl, fh, homes in (('101동', 49, 3.3, True), ('102동', 49, 3.3, True), ('103동', 46, 3.2, True), ('앵커원', 32, 4.85, False)):
    f = F[nm]; rnd = random.Random(nm)
    L, W = min(f['L'], 44), min(f['W'], 36)
    poly = chamfer(f['cx'], f['cy'], L, W, 4.0, math.radians(f['ang']))
    ob, ztop = office(root, 'gpt_brighten_' + nm, poly, fl, 'cw_silver' if homes else 'cw_blue', rnd, fh=fh, lobby_h=8.0, crown=None if homes else 'frame')
    b = B()
    if homes: a_yd_named.balconies(b, poly, 8.0 + fh, fl - 1, fh, 1.6, rnd, jag_floors=7)
    b.prism(inset(poly, -.3), ztop - 1.2, ztop - .4, (a_yd_named.CROWNL(), (8, 1)))
    b.done('gpt_brighten_' + nm + '_detail', root)
    if a_yd_kit.BLDG:
        for rec in a_yd_kit.BLDG:
            if rec['name'] == 'gpt_brighten_' + nm: rec['brand'] = 'ANCHOR ONE' if nm == '앵커원' else 'BRIGHTEN'; rec['title'] = '브라이튼 여의도 ' + nm
    o = bpy.data.objects.get(f['obj'])
    if o: bpy.data.objects.remove(o, do_unlink=True)

# ---- West Yeouido (서여의도): every GPT footprint there rebuilt, the Assembly campus, KBS, the church, Yunjung-ro
import a_yd_west
west_feet = a_yd_west.west(root)
bpy.context.view_layer.update()
a_yd_west.yunjung(root, bpy.context.scene, bpy.context.evaluated_depsgraph_get())
T('x'); print('WEST', len(west_feet))
import a_yd_batch1
west_feet += a_yd_batch1.build(root, F)
import a_yd_batch2
west_feet += a_yd_batch2.build(root)

# ---- signage on everything rebuilt
recs = a_yd_kit.BLDG; a_yd_kit.BLDG = None
signs_root = bpy.data.objects.new('KURO_signs', None); bpy.context.scene.collection.objects.link(signs_root); signs_root.location = (0, 0, Z0)
T('signs start'); a_yd_signs.signs(signs_root, recs)
T('x'); print('SIGNED', len(recs))

# ---- GPT's island-wide detail meshes (stone and metal fins, cladding, rooftop plant, the merged small blocks) still
# hold parts of every building replaced above; cut what stands inside those footprints so no ghost cages remain
T('strip start'); removed_names = [nm for nm in F if bpy.data.objects.get(F[nm]['obj']) is None]
foot = []
for nm in removed_names:
    if nm in F and len(F[nm]['hull']) >= 3: foot.append(grow(hull2d(F[nm]['hull']), 2.5))
for h in [o for o in bpy.data.objects if o.name.startswith('hold_')]:
    for o in h.children_recursive:
        if o.type != 'MESH' or o.name.startswith(('tree_', 'yd_assembly_grounds')): continue
        ws = [o.matrix_world @ v.co for v in o.data.vertices]
        if not ws or max(w.z for w in ws) - min(w.z for w in ws) < 6: continue
        foot.append(grow(hull2d([(w.x, w.y) for w in ws if w.z > Z0 + 1.5]), 1.5))
for f in west_feet: foot.append(grow(hull2d(f), 2.0))
foot = [f for f in foot if len(f) >= 3]
fb = [(min(p[0] for p in f), max(p[0] for p in f), min(p[1] for p in f), max(p[1] for p in f)) for f in foot]
cut = 0
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.data.users > 1: continue
    r = o
    while r.parent: r = r.parent
    if r.name.startswith(('hold_', 'KURO')) or o.name in ('Seoul • terrain', '한강', '한강 연무'): continue
    me = o.data; n = len(me.polygons)
    if n == 0: continue
    ctr = np.empty(n * 3); me.polygons.foreach_get('center', ctr); ctr = ctr.reshape(n, 3)
    M = np.array(o.matrix_world); W = ctr @ M[:3, :3].T + M[:3, 3]
    x0, x1, y0, y1 = W[:, 0].min(), W[:, 0].max(), W[:, 1].min(), W[:, 1].max()
    kill = np.zeros(n, bool)
    for f, (a0, a1, b0, b1) in zip(foot, fb):
        if a1 < x0 or a0 > x1 or b1 < y0 or b0 > y1: continue
        sel = (W[:, 0] > a0) & (W[:, 0] < a1) & (W[:, 1] > b0) & (W[:, 1] < b1) & (W[:, 2] > Z0 + 1.5)
        if sel.any():
            idx = np.nonzero(sel)[0]; kill[idx[inside_convex(W[idx, :2], f)]] = True
    if kill.any():
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(kill)[0]], context='FACES')
        bm.to_mesh(me); bm.free(); cut += int(kill.sum())
T('x'); print('GHOST FACES CUT', cut, 'footprints', len(foot))

# ---- night
if NIGHT:
    import nightfx
    bpy.context.view_layer.update()      # the landmark holds were moved: world matrices must be current for the light placement
    nightfx.windows(.45)
    nightfx.aviation(); nightfx.uplights(1.0); nightfx.gold63()
    # GPT's own blocks: a per-window light pattern on their facade materials
    for m in bpy.data.materials:
        if m.name not in ('glass', 'gold', 'grey', 'light', 'stone', 'silver', 'azure', 'ink', 'pearl') and not m.name.startswith('Tile '): continue
        p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes else None
        if p is None: continue
        nt = m.node_tree; N = nt.nodes.new; Lk = nt.links.new
        geo = N('ShaderNodeNewGeometry'); sc_ = N('ShaderNodeVectorMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = (1 / 3.4, 1 / 3.4, 1 / 3.6)
        Lk(geo.outputs['Position'], sc_.inputs[0]); fl = N('ShaderNodeVectorMath'); fl.operation = 'FLOOR'; Lk(sc_.outputs['Vector'], fl.inputs[0])
        wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; Lk(fl.outputs['Vector'], wn.inputs['Vector'])
        on = N('ShaderNodeMath'); on.operation = 'LESS_THAN'; on.inputs[1].default_value = .22; Lk(wn.outputs['Value'], on.inputs[0])
        sepn = N('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Normal'], sepn.inputs[0])
        side = N('ShaderNodeMath'); side.operation = 'ABSOLUTE'; Lk(sepn.outputs['Z'], side.inputs[0])
        wall = N('ShaderNodeMath'); wall.operation = 'LESS_THAN'; wall.inputs[1].default_value = .3; Lk(side.outputs[0], wall.inputs[0])
        sz = N('ShaderNodeMath'); sz.operation = 'GREATER_THAN'; sz.inputs[1].default_value = Z0 + 3.0
        sepp = N('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'], sepp.inputs[0]); Lk(sepp.outputs['Z'], sz.inputs[0])
        m1 = N('ShaderNodeMath'); m1.operation = 'MULTIPLY'; Lk(on.outputs[0], m1.inputs[0]); Lk(wall.outputs[0], m1.inputs[1])
        m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; Lk(m1.outputs[0], m2.inputs[0]); Lk(sz.outputs[0], m2.inputs[1])
        m3 = N('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = .4; Lk(m2.outputs[0], m3.inputs[0])
        p.inputs['Emission Color'].default_value = (1.0, .7, .4, 1); Lk(m3.outputs[0], p.inputs['Emission Strength'])
    # night sky and the river
    sc = bpy.context.scene; w = bpy.data.worlds.new('KURO_night'); sc.world = w; w.use_nodes = True
    nightfx.river_and_sky(sc)
    # GPT's island is lit almost only by the sky: keep that ambient low so the city lights carry the picture
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value = .15
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = .05
    for m in bpy.data.materials:
        if m.name == 'river':
            p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if p: p.inputs['Roughness'].default_value = .03
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .8

T('packing'); bpy.ops.file.pack_all(); T('saving')
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
T('x'); print('MERGED SAVED', OUT)
