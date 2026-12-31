"""Cloth simulation of a garment while the body moves from pose A to pose B (Blender cloth, seams and hems from the garment's own mesh)."""
import bpy, numpy as np
from blmesh import *
def tris(sizes, fv):
    return sizes
def drape(garm, W, body, bodyW, path, pin, sub=1, settle=25, step=1, quality=8, mass=.3, tens=25, bend=.6, shrink=0., gap=.003, extra=(), log=False, fric=6.):
    """garm: dict P,sizes,fv,fuv,uv (metres, y up) - body: same with keep - path: list of (P_garment, P_body, [P_extra]) key poses
    pin: per-vertex 0..1. Returns simulated vertices (after `sub` subdivisions), in the last pose."""
    reset(); S = bpy.context.scene; n = len(path); seg = 24 // max(n - 1, 1) + 1; end = 1 + (n - 1) * seg + settle; S.frame_start, S.frame_end = 1, end
    def keyed(name, P, sizes, fv, fuv, uv, keep=None):
        o = mesh_obj(name, Y2Z(P[0]), sizes, fv, fuv, uv, keep, []); src = np.zeros(len(o.data.vertices), 'i4'); o.data.attributes['src'].data.foreach_get('value', src)
        o.shape_key_add(name='b')
        for k, Q in enumerate(P[1:], 1):
            s = o.shape_key_add(name=str(k)); s.data.foreach_set('co', Y2Z(Q)[src].astype('f4').ravel())
            for f, v in ((1 + (k - 1) * seg, 0.), (1 + k * seg, 1.)) + (((1 + (k + 1) * seg, 0.),) if k < n - 1 else ()): s.value = v; s.keyframe_insert('value', frame=f)
        return o, src
    for i, (m, idx) in enumerate([(body, 1)] + [(e, 2 + j) for j, e in enumerate(extra)]):
        c, _ = keyed(f'col{i}', [p[idx] for p in path], m['sizes'], m['fv'], m['fuv'], m['uv'], m.get('keep')); c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = gap; c.collision.cloth_friction = fric; c.collision.use_culling = False
    g, src = keyed('g', [p[0] for p in path], garm['sizes'], garm['fv'], garm['fuv'], garm['uv'])
    vg = g.vertex_groups.new(name='pin')
    for i, w in enumerate(pin[src]):
        if w > 0: vg.add([i], float(w), 'REPLACE')
    if sub: subdiv(g, sub)
    m = g.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = quality; s.mass = mass; s.tension_stiffness = s.compression_stiffness = tens; s.shear_stiffness = tens * .5; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = 8; s.shear_damping = 5; s.bending_damping = .5; s.air_damping = 1.5
    s.vertex_group_mass = 'pin'; s.pin_stiffness = 2.; s.shrink_min = shrink; m.collision_settings.distance_min = gap; m.collision_settings.collision_quality = 4; m.collision_settings.use_self_collision = False
    m.point_cache.frame_start, m.point_cache.frame_end = 1, end
    for f in range(1, end + 1): S.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); e = g.evaluated_get(dg).to_mesh(); P = np.zeros(len(e.vertices) * 3, 'f4'); e.vertices.foreach_get('co', P)
    # topology after subdivision
    mm = bpy.data.meshes.new_from_object(g.evaluated_get(dg)); out = mm
    return Z2Y(P.reshape(-1, 3)), mm, g
