"""Bake posed KURO people (one frame of walk, idle or phone) into static meshes for the Yeouido pavements:
    python3 a_yd_peds_bake.py   ->  kuro-assets/glb/ka_yd_peds_posed.blend (read by a_yd_batch3)"""
import bpy, bmesh, os
bpy.ops.wm.read_factory_settings(use_empty=True)
GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'glb')
PEOPLE = ['man', 'businesswoman', 'woman', 'student', 'jogger', 'delivery', 'elder', 'schoolgirl', 'winter']
POSES = [('walk', 5), ('walk', 17), ('walk', 11), ('idle', 30), ('stand_phone', 30)]
keep = []
for kind in PEOPLE:
    for act_name, fr in POSES:
        before = set(bpy.data.objects); acts_before = set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, f'ka_person_{kind}.glb'))
        new = [o for o in bpy.data.objects if o not in before]
        rig = next((o for o in new if o.type == 'ARMATURE'), None)
        act = next((a for a in bpy.data.actions if a not in acts_before and a.name.split('.')[0] == act_name), None) or bpy.data.actions.get(act_name)
        if rig and act:
            rig.animation_data_create(); rig.animation_data.action = act
            try: rig.animation_data.action_slot = act.slots[0]
            except Exception: pass
        sc = bpy.context.scene; sc.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        bm = bmesh.new(); mats = []
        for o in new:
            if o.type != 'MESH' or o.name.startswith('Icosphere'): continue
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            me.transform(o.matrix_world)
            off = len(mats); mats += list(me.materials)
            for p in me.polygons: p.material_index += off
            bm.from_mesh(me); bpy.data.meshes.remove(me)
        key = f'ped_{kind}_{act_name}_{fr}'
        out = bpy.data.meshes.new(key); bm.to_mesh(out); bm.free()
        for m in mats: out.materials.append(m)
        out.use_fake_user = True; keep.append(key)
        for o in new: bpy.data.objects.remove(o, do_unlink=True)
        for a in [a for a in bpy.data.actions if a not in acts_before]: a.use_fake_user = False
print('BAKED', len(keep), sum(len(bpy.data.meshes[k].polygons) for k in keep))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GLB, 'ka_yd_peds_posed.blend'))
