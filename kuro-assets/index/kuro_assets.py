"""KURO asset library helper for Blender (kuro2 renders).
    import sys; sys.path.insert(0, 'kuro-assets/index'); import kuro_assets as ka
    ka.categories(); ka.list('animals'); ka.find('pot')
    root = ka.load('ka_human_hq', loc=(0, 0, 0), rot_z=0.0)   # imports the GLB, returns an empty that parents it
    ka.play(root, 'walk')                                      # makes that clip the active action on its armature/objects
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
_DATA = None
def data():
    global _DATA
    if _DATA is None: _DATA = json.load(open(os.path.join(HERE, 'assets.json'), encoding='utf-8'))
    return _DATA
def categories(): return [(c['id'], c['ko'], c['en'], c['count']) for c in data()['categories']]
def list(cat=None): return [a['name'] for a in data()['assets'] if cat is None or a['category'] == cat]
def find(text): t = text.lower(); return [a['name'] for a in data()['assets'] if t in a['name'] or t in (a.get('group') or '').lower()]
def info(name): return next(a for a in data()['assets'] if a['name'] == name)
def path(name): return os.path.join(ROOT, info(name)['glb'])

def load(name, loc=(0, 0, 0), rot_z=0.0, scale=1.0):
    import bpy
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path(name))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rot_z); root.scale = (scale,) * 3
    root['kuro_actions'] = sorted({a.name for a in bpy.data.actions if any(o.animation_data and (o.animation_data.action == a or any(s.action == a for t in o.animation_data.nla_tracks for s in t.strips)) for o in new)})
    return root

def play(root, clip):
    """make `clip` the active action on every animated object under root (NLA tracks muted)"""
    import bpy
    for o in [root] + list_children(root):
        ad = o.animation_data
        if not ad: continue
        acts = [s.action for t in ad.nla_tracks for s in t.strips if s.action and (s.action.name == clip or s.action.name.startswith(clip + '_'))]
        if not acts: continue
        for t in ad.nla_tracks: t.mute = True
        ad.action = acts[0]
def list_children(ob):
    out = []
    for c in ob.children: out += [c] + list_children(c)
    return out
