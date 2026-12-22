"""Batch 3 of the 2026-12-22 push, for merge_gpt.py: the streets come alive.

  - traffic: cars in the lanes of every road on the island, found from GPT's own lane markings. Each dashed lane line
    gives a lane on both sides; the car faces the way traffic runs there (right-hand traffic, judged from the nearest
    yellow centre line). Spots near crosswalks are left clear so junctions read. The mix follows Seoul streets:
    mostly white, black, grey and silver sedans, with the Sketchfab cars (Tesla, BMW, Porsche, Mercedes G, Rolls,
    Lamborghini; licences in kuro-assets/sketchfab/yeouido/credits.txt) among them. Headlights and tail lights are lit.
  - pedestrians on the pavements of the business districts: the KURO people (office workers, students, a delivery
    rider, joggers, older people) frozen mid-step from their walk cycles, standing, or looking at a phone.
Everything is instanced: one mesh per model, shared by every copy.
"""
import os, math, random
import bpy
from mathutils import Vector, kdtree
from a_yd_kit import *
import a_yd_kit

GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'glb')
KR_COLORS = [(0xeeeeec, 34), (0x16171a, 20), (0x6b6e72, 18), (0xb8bcc0, 15), (0x1f3a5f, 5), (0x7a1418, 4), (0x2c4a3a, 2), (0xc9b89a, 2)]
PEOPLE = ['man', 'businesswoman', 'woman', 'student', 'jogger', 'delivery', 'elder', 'schoolgirl', 'winter']
POSES = [('walk', 5), ('walk', 17), ('idle', 30), ('stand_phone', 30), ('walk', 11)]   # must match a_yd_peds_bake.py

def _weighted(rnd, items):
    t = sum(w for _, w in items); r = rnd.random() * t
    for k, w in items:
        r -= w
        if r <= 0: return k
    return items[-1][0]

PEDS = os.path.join(GLB, 'ka_yd_peds_posed.blend')
def _posed_person(kind, action, frame):
    """a KURO person frozen in one frame of an action; baked by a_yd_peds_bake.py, appended once and shared"""
    key = f'ped_{kind}_{action}_{frame}'
    me = bpy.data.meshes.get(key)
    if me: return me
    with bpy.data.libraries.load(PEDS, link=False) as (src, dst):
        dst.meshes = [key] if key in src.meshes else []
    return bpy.data.meshes.get(key)

def _segments(ob):
    """GPT's road paint is triangulated strips: each triangle's longest edge is a stretch of the painted line,
    and twice its area over that edge is the line's width"""
    me = ob.data; mw = ob.matrix_world; out = []
    V = [mw @ v.co for v in me.vertices]
    for p in me.polygons:
        if len(p.vertices) != 3: continue
        a, b, c = (V[i] for i in p.vertices)
        best = max(((a, b), (b, c), (c, a)), key=lambda e: (e[1] - e[0]).length)
        L = (best[1] - best[0]).length
        if L < 1e-3: continue
        w = 2 * p.area / L
        out.append((best[0], best[1], L, w))
    return out

def _kd_add(tree, pts):
    t = kdtree.KDTree(len(pts))
    for i, q in enumerate(pts): t.insert(Vector((q.x, q.y, 0)), i)
    t.balance(); return t

def traffic(rt, scene, dg, density=.24, seed=22):
    rnd = random.Random(seed)
    W = bpy.data.objects['white']; Y = bpy.data.objects['yellow']
    dashes, cross = [], []
    for a, b, L, w in _segments(W):
        d = Vector(((b - a).x, (b - a).y)).normalized()
        if w < .3 and L > 2.0:
            k = max(1, int(L / 10.0))
            for j in range(k): dashes.append((a + (b - a) * ((j + .5) / k), d))
        elif .35 < w < .9 and 2.5 < L < 8.5: cross.append((a + b) / 2)
    ylw = []
    for a, b, L, w in _segments(Y):
        if L > 1.5:
            k = max(1, int(L / 10.0)); d = Vector(((b - a).x, (b - a).y)).normalized()
            for j in range(k): ylw.append((a + (b - a) * ((j + .5) / k), d))
    kc = kdtree.KDTree(max(1, len(cross)))
    for i, c in enumerate(cross): kc.insert(c, i)
    kc.balance()
    ky = kdtree.KDTree(max(1, len(ylw)))
    for i, (c, d) in enumerate(ylw): ky.insert(c, i)
    ky.balance()
    placed = kdtree.KDTree(len(dashes) * 2 + 1); n_pl = 0; pts = []
    rnd.shuffle(dashes)
    n = {'sedan': 0, 'sk': 0}
    for c, d in dashes:
        nrm = Vector((-d.y, d.x))
        for side in (1, -1):
            if rnd.random() > density: continue
            p = Vector((c.x, c.y)) + nrm * (1.75 * side)
            if cross and kc.find(Vector((p.x, p.y, c.z)))[2] < 14: continue
            if n_pl and placed.find(Vector((p.x, p.y, 0)))[2] < 8.5: continue
            ok, loc, _, _, ob, _ = scene.ray_cast(dg, Vector((p.x, p.y, c.z + 30)), Vector((0, 0, -1)))
            if not ok or not (ob.name.startswith('asphalt') or '주행면' in ob.name) or abs(loc.z - c.z) > 1.0: continue
            u = d
            if ylw:
                yc, yi, yd = ky.find(Vector((p.x, p.y, c.z)))
                if yd < 45:
                    yu = ylw[yi][1]; u = d if d.dot(yu) >= 0 else -d
                    s = yu.x * (p.y - yc.y) - yu.y * (p.x - yc.x)        # > 0: p is left of the yellow line's direction
                    if s > 0: u = -u
                else: u = d if rnd.random() < .5 else -d
            rz = math.atan2(u.y, u.x) + math.pi / 2
            z = loc.z - rt.location.z + .02
            if rnd.random() < .7:
                col = _weighted(rnd, KR_COLORS); car_real(rt, (p.x, p.y, z), rz, col); n['sedan'] += 1
            else:
                key = _weighted(rnd, CAR_WEIGHTS); car_sk(rt, (p.x, p.y, z), rz, key); n['sk'] += 1
            pts.append(p); placed = _kd_add(placed, pts); n_pl += 1
    print('TRAFFIC', n, 'dashes', len(dashes), 'crosswalk stripes', len(cross))

def pedestrians(rt, scene, dg, boxes, count=700, seed=23):
    """boxes: (x0, x1, y0, y1) areas to people; a spot counts if the first thing under it is a pavement"""
    rnd = random.Random(seed); made = 0; tries = 0; pts = []
    while made < count and tries < count * 40:
        tries += 1
        x0, x1, y0, y1 = rnd.choice(boxes)
        p = Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1)))
        ok, loc, _, _, ob, _ = scene.ray_cast(dg, Vector((p.x, p.y, 400)), Vector((0, 0, -1)))
        if not ok or not ob.name.startswith(('walk', 'plaza')) or not 11.5 < loc.z < 13.5: continue
        if any((p - q).length < 1.2 for q in pts[-300:]): continue
        kind = rnd.choice(PEOPLE); act, fr = rnd.choice(POSES)
        me = _posed_person(kind, act, fr)
        o = bpy.data.objects.new(f'ped_{kind}', me); link(o, rt)
        o.location = (p.x, p.y, loc.z - rt.location.z); o.rotation_euler = (0, 0, rnd.uniform(0, 6.283))
        s = rnd.uniform(.94, 1.04); o.scale = (s, s, s)
        pts.append(p); made += 1
        if made % 3 == 0 and rnd.random() < .5:      # walk in twos now and then
            q = p + Vector((rnd.uniform(-.9, .9), rnd.uniform(.6, 1.0)))
            o2 = bpy.data.objects.new(f'ped_{kind}', _posed_person(rnd.choice(PEOPLE), 'walk', rnd.choice([5, 17]))); link(o2, rt)
            o2.location = (q.x, q.y, loc.z - rt.location.z); o2.rotation_euler = o.rotation_euler; made += 1; pts.append(q)
    print('PEDESTRIANS', made)

# business districts and the park edges, in GPT metres
PED_BOXES = [(-2500, -1750, -150, 700), (-2350, -1950, 100, 450), (-3050, -2450, 650, 1250), (-2950, -2700, 350, 650),
             (-2150, -1850, 450, 800), (-1800, -1300, -300, 300)]

PED_BUSY = [(-2120, -1800, 80, 560), (-2260, -1840, 440, 820), (-2000, -1700, 380, 700), (-2500, -2150, 250, 650)]

def build(rt):
    a_yd_kit.reset_protos()
    bpy.context.view_layer.update()
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    traffic(rt, sc, dg)
    pedestrians(rt, sc, dg, PED_BOXES)
    pedestrians(rt, sc, dg, PED_BUSY, count=1800, seed=24)      # the crowds round Yeouido Station, IFC and Parc1
