"""Wear & tear decal pack (pack part 3). Each decal is one transparent card that sits a few millimetres off a surface; lay
them over any set to make it look lived in. Real scale in meters, origin kept.
Wall decals stand in the XZ plane facing -y with the origin at their bottom centre: ka_decal_grime_streaks (2 x 2 m dirt
runs from a sill or roof line), ka_decal_water_stain (1.2 m stain with tide rings; also for ceilings), ka_decal_crack
(1.5 m plaster crack), ka_decal_rust_drip (0.5 x 1 m rust run from a bolt), ka_decal_edge_grime (4 x 1 m dirt along the foot
of a wall), ka_decal_peeling_paint (1.5 m flaking paint), ka_decal_smudge (0.8 m fingerprints and wipe marks for glass,
screens, doors), ka_decal_scratches (1 m fine scratches for metal or wood).
Floor decals lie flat with the origin at their centre: ka_decal_floor_scuffs (2 m heel marks and a worn patch),
ka_decal_oil_stain (2 m oil patch, slightly glossy).
ka_wear_sampler: a 6 m concrete corner (wall, floor, a steel door, a pipe) with every decal applied; decal objects are named
dc_* so they can be hidden for a clean version."""
from lm_common import *

U = math.pi / 2
DECALS = {  # name: (texture, w, h, roughness, floor)
    'grime_streaks': ('decal_grime_streaks.png', 2.0, 2.0, .9, False),
    'water_stain': ('decal_water_stain.png', 1.2, 1.2, .8, False),
    'crack': ('decal_crack.png', 1.5, 1.5, .9, False),
    'rust_drip': ('decal_rust_drip.png', .5, 1.0, .8, False),
    'edge_grime': ('decal_edge_grime.png', 4.0, 1.0, .95, False),
    'peeling_paint': ('decal_peeling_paint.png', 1.5, 1.5, .85, False),
    'smudge': ('decal_smudge.png', .8, .8, .3, False),
    'scratches': ('decal_scratches.png', 1.0, 1.0, .35, False),
    'floor_scuffs': ('decal_floor_scuffs.png', 2.0, 2.0, .7, True),
    'oil_stain': ('decal_oil_stain.png', 2.0, 2.0, .15, True),
}

def decal(key, parent, name=None, loc=(0, 0, 0), rz=0.0, scale=1.0):
    tex, w, h, rough, floor = DECALS[key]
    m = mat(f'Decal_{key}', 0xffffff, 0, rough, tex=tex, tex_alpha=True, coat=.4 if key == 'oil_stain' else 0)
    w, h = w * scale, h * scale
    if floor: vs = [(-w / 2, -h / 2, .002), (w / 2, -h / 2, .002), (w / 2, h / 2, .002), (-w / 2, h / 2, .002)]
    else: vs = [(-w / 2, -.003, 0), (w / 2, -.003, 0), (w / 2, -.003, h), (-w / 2, -.003, h)]
    o = mesh_obj(name or f'dc_{key}', vs, [(0, 1, 2, 3)], m, parent)
    uv = o.data.uv_layers.new(name='UVMap')
    for li, u in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = u
    o.location = loc; o.rotation_euler = (0, 0, rz)
    return o

def single(key):
    def f(rt): decal(key, rt); rest(0)
    f.keep_origin = True; return f

def sampler(rt):
    conc = mat('WearConcrete', 0x8e8a82, 0, .85, ntex='concrete_nrm.jpg', nstr=.8)
    paint = mat('WearPaint', 0x9aa096, 0, .7, ntex='concrete_nrm.jpg', nstr=.4)
    fl = box('floor', (6, 6, .1), (0, -2, -.05), conc, rt); uv_box(fl, 2)
    w1 = box('wall_back', (6, .2, 3.4), (0, 1.1, 1.7), paint, rt); uv_box(w1, 2)
    w2 = box('wall_side', (.2, 6, 3.4), (-3.1, -2, 1.7), paint, rt); uv_box(w2, 2)
    # steel door and frame in the back wall, a pipe along the side wall
    steel = mat('WearSteel', 0x5a6068, .7, .45)
    box('door', (1.0, .06, 2.1), (1.4, .98, 1.05), steel, rt, bev=.01)
    for s in (-1, 1): box(f'door_jamb{s}', (.08, .1, 2.2), (1.4 + s * .54, .97, 1.1), steel, rt)
    box('door_head', (1.16, .1, .08), (1.4, .97, 2.24), steel, rt)
    cyl('door_handle', .012, .14, (1.78, .93, 1.05), mat('WearChrome', 0xd8dadc, 1, .2), rt, 10, rot=(0, U, 0))
    cyl('pipe', .06, 5.6, (-2.92, -4.8, 2.7), mat('WearPipe', 0x7a3a24, .6, .5), rt, 16, rot=(-U, 0, 0))
    for k in range(3): cyl(f'pipe_clamp{k}', .075, .05, (-2.92, -4 + k * 2, 2.7), steel, rt, 16, rot=(-U, 0, 0))
    cyl('bolt', .03, .04, (-.2, .99, 2.6), steel, rt, 10, rot=(-U, 0, 0))
    # decals: back wall faces -y at y=1.0; side wall faces +x at x=-3.0 (rz=U turns a -y facing card to +x)
    decal('grime_streaks', rt, 'dc_grime_back', (-1.4, 1.0, 1.4), 0, 1.0)
    decal('edge_grime', rt, 'dc_edge_back', (-.9, 1.0, 0), 0, 1.0)
    decal('rust_drip', rt, 'dc_rust', (-.2, 1.0, 1.7), 0, 1.0)
    decal('crack', rt, 'dc_crack', (-1.9, 1.0, .2), 0, 1.0)
    decal('smudge', rt, 'dc_smudge', (1.65, .945, .75), 0, .7)
    decal('scratches', rt, 'dc_scratch', (1.4, .945, .3), 0, .9)
    decal('edge_grime', rt, 'dc_edge_side', (-3.0, -2.2, 0), U, 1.2)
    decal('water_stain', rt, 'dc_water', (-3.0, -.9, 1.3), U, 1.3)
    decal('peeling_paint', rt, 'dc_peel', (-3.0, -3.6, .8), U, 1.2)
    decal('grime_streaks', rt, 'dc_grime_side', (-3.0, -4.6, 1.4), U, 1.0)
    decal('floor_scuffs', rt, 'dc_scuffs', (1.3, -.6, 0), .3, 1.2)
    decal('oil_stain', rt, 'dc_oil', (-1.2, -2.4, 0), 1.1, 1.0)
    decal('floor_scuffs', rt, 'dc_scuffs2', (-.6, -.3, 0), 2.0, .9)
    rest(0)
sampler.keep_origin = True

ASSETS = {f'ka_decal_{k}': single(k) for k in DECALS}
ASSETS['ka_wear_sampler'] = sampler
if __name__ == '__main__': run(ASSETS)
