"""Camera-attached transitions (pack part 5). Unlike the prop transitions in a_transitions.py, these are screen effects:
add the GLB as a child of your camera (three.js: camera.add(obj)); the cards sit 1 m in front of the lens and cover a
16:9 frame up to about a 24 mm lens. Use renderOrder high and depthTest false on their materials so the set never cuts
through them. Rest pose is clear of the frame; play once.
ka_tr_light_leak ('leak', 1.6 s: warm film light leaks sweep across and bloom over the frame at 0.8 s; cut there),
ka_tr_push_wipe ('push', 1.0 s: a black panel with a soft leading edge slides in from the right, covers the frame
0.4-0.6 s, leaves to the left; cut at 0.5 s), ka_tr_slide_wipe ('wipe', 1.2 s: five slanted colour bands in KURO colours
sweep across, the last one fills the frame at 0.6 s; cut there), ka_tr_flash_white ('flash', 0.5 s: white flash peaking
at 0.15 s for hits, photos and time cuts)."""
from lm_common import *

U = math.pi / 2
D = 1.0               # distance in front of the lens (Blender +y = three.js -z when parented to a camera)
FW, FH = 2.4, 1.36    # frame size covered at D

def card(name, w, h, m, parent, x=0.0, z=0.0, y=D, skew=0.0, uv=True):
    vs = [(x - w / 2 - skew, y, z - h / 2), (x + w / 2 - skew, y, z - h / 2), (x + w / 2 + skew, y, z + h / 2), (x - w / 2 + skew, y, z + h / 2)]
    o = mesh_obj(name, vs, [(0, 1, 2, 3)], m, parent)   # wound to face the lens (-y)
    if uv:
        l = o.data.uv_layers.new(name='UVMap')
        for li, u in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): l.data[li].uv = u
    return o

def light_leak(rt, T=1.6):
    leak = mat('LeakWarm', 0xffffff, 0, 1, emit=0xffffff, emit_s=1.0, tex='leak_warm.png', tex_alpha=True, emit_tex=True, double=True)
    rnd = random.Random(3)
    for k in range(3):
        g = node(f'leak{k}', rt)
        card(f'leak_card{k}', FW * .8, FH * 1.6, leak, g, 0, rnd.uniform(-.3, .3), D - .01 * k)
        g.rotation_euler = (0, rnd.uniform(-.4, .4), 0)
        x0 = 4.2 + k * .8; x1 = -4.2 - k * .5; t0 = .1 * k
        clip(g, 'leak', 'location', [(0, (x0, 0, 0)), (t0, (x0, 0, 0)), (t0 + .75, (.2 - .3 * k, 0, 0)), (T, (x1, 0, 0))])
    bloom = node('leak_bloom', rt)
    card('leak_bloom_card', FW * 1.3, FH * 1.3, mat('LeakBloom', 0xfff0d8, 0, 1, emit=0xffe2b8, emit_s=1.4, alpha=.7, double=True), bloom, 0, 0, D - .05, uv=False)
    clip(bloom, 'leak', 'scale', [(0, OFF), (.7, OFF), (.8, (1, 1, 1)), (.92, OFF), (T, OFF)])
    rest(0)

def push_wipe(rt, T=1.0):
    blk = mat('PushBlack', 0x000000, 0, 1, emit=0x000000, emit_s=0, double=True)
    g = node('push_panel', rt)
    card('push_body', FW * 1.2, FH * 1.3, blk, g, 0, 0, D, uv=False)
    # soft edges: graded strips on both sides so the moving edge reads as motion-blurred
    for side in (-1, 1):
        for i in range(6):
            m = mat(f'PushEdge{i}', 0x000000, 0, 1, emit=0x000000, emit_s=0, alpha=1 - (i + 1) / 7, double=True)
            card(f'push_edge{side}_{i}', .05, FH * 1.3, m, g, side * (FW * .6 + .025 + .05 * i), 0, D - .001, uv=False)
    W = FW * 1.2 + .7
    clip(g, 'push', 'location', [(0, (W, 0, 0)), (.4, (0, 0, 0)), (.6, (0, 0, 0)), (T, (-W, 0, 0))])
    rest(0)

def slide_wipe(rt, T=1.2):
    cols = [0x1f2a44, 0x2a9d8f, 0xe9c46a, 0xf4a261, 0x101318]
    for k, c in enumerate(cols):
        g = node(f'band{k}', rt)
        w = FW * (.35 if k < 4 else 1.5)
        card(f'band_card{k}', w, FH * 1.4, mat(f'Band{k}', c, 0, 1, emit=c, emit_s=1.0, double=True), g, 0, 0, D - .004 * k, skew=.35, uv=False)
        xs = FW + w; t0 = .08 * k; tend = .6 if k == 4 else .45 + .08 * k
        keys = [(0, (xs, 0, 0)), (t0, (xs, 0, 0)), (tend, (0 if k == 4 else -FW * .2 + k * .1, 0, 0))]
        keys.append((T, (-xs - .5, 0, 0)) if k < 4 else (T, (0, 0, 0)))
        clip(g, 'wipe', 'location', keys)
    rest(0)

def flash_white(rt, T=.5):
    g = node('flash', rt)
    card('flash_card', FW * 1.3, FH * 1.3, mat('FlashWhite', 0xffffff, 0, 1, emit=0xffffff, emit_s=6, double=True), g, 0, 0, D, uv=False)
    clip(g, 'flash', 'scale', [(0, OFF), (.05, (1, 1, 1)), (.25, (1, 1, 1)), (.26, OFF), (T, OFF)])
    rest(0)

ASSETS = {'ka_tr_light_leak': light_leak, 'ka_tr_push_wipe': push_wipe, 'ka_tr_slide_wipe': slide_wipe, 'ka_tr_flash_white': flash_white}
for _f in ASSETS.values(): _f.keep_origin = True
if __name__ == '__main__': run(ASSETS)
