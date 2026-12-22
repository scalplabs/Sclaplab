"""Props HD batch 10 (Korean culture & street food): gayageum (pluck: strings vibrate), calligraphy set (write: brush strokes),
bungeoppang stall (bake: mould flips), bojagi gift bundle, hanbok on a display stand, tteok mortar (pound: mallet strikes),
gimjang set, soban meal tray, hotteok griddle (press), jangseung guardian posts, buk drum (beat), bokjumeoni lucky pouches.
run: python3 a_props_hd10.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix
from a_props_hd1 import (node, stick, rbox, knurl, taper_box, text_mesh, _grounded, M_chrome, M_satin, M_gold, M_brass,
                         M_blackgloss, M_blackmatte, M_rubber, M_glass, M_crystal, M_leather, M_paper, M_glow, M_walnut)
from a_props_hd2 import sculpt, E, spin_keys
from a_props_hd5 import puffs
from a_props_hd3 import _tex

def M_pine(): return mat('H10_Pine', 0xffffff, 0, .55, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg', nstr=.6)
def M_silk(name, c): return mat(f'H10_Silk_{name}', c, 0, .42, coat=.12, ntex='fabric_gray_nrm.jpg', nstr=.5, double=True)
def M_brassware(): return mat('H10_Yugi', 0xd8a84a, 1, .25, rtex='rough_metal.jpg')

CJK_FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def cjk(name, s, size, loc, m, parent, depth=.0004, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name + '_crv', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = 'CENTER'
    cu.font = bpy.data.fonts.load(CJK_FONT, check_existing=True)
    t = bpy.data.objects.new(name + '_crv', cu); bpy.context.scene.collection.objects.link(t)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t, do_unlink=True)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc; o.rotation_euler = rot
    me.materials.clear(); me.materials.append(m)
    return o

# ================================================================ 1. gayageum
def gayageum(rt):
    wd = mat('GY_Paulownia', 0xb07a4a, 0, .4, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', coat=.5)
    L = 1.6
    # gently arched soundboard
    verts, faces = [], []
    NU, NV = 40, 8
    for i in range(NU + 1):
        u = i / NU; y = -L / 2 + L * u
        for j in range(NV + 1):
            v = j / NV; x = (v - .5) * .3
            z = .09 + .02 * math.cos(math.pi * (v - .5))
            verts.append((x, y, z))
    for i in range(NU):
        for j in range(NV):
            a = i * (NV + 1) + j; faces.append((a, a + NV + 1, a + NV + 2, a + 1))
    top = mesh_obj('soundboard', verts, faces, wd, rt, smooth=True); solidify(top, .015, -1); uv_box(top, .5)
    for sx in (-1, 1): rbox(f'side{sx}', (.015, L, .09), (sx * .15, 0, .045), wd, rt, .004)
    rbox('bottom', (.3, L, .01), (0, 0, .005), wd, rt, .004)
    for sy in (-1, 1): rbox(f'endboard{sy}', (.315, .02, .1), (0, sy * (L / 2 - .01), .05), wd, rt, .005)
    for k in range(3): rbox(f'soundhole{k}', (.05, .01, .004), (0, L / 2 - .4 - k * .06, .002), M_blackmatte(), rt, .002)
    rbox('head_cap', (.32, .06, .03), (0, -L / 2 + .03, .115), mat('GY_Dark', 0x2a1408, 0, .4, coat=.6), rt, .006)
    rbox('tail_bridge', (.3, .04, .03), (0, L / 2 - .12, .12), mat('GY_Dark', 0x2a1408, 0, .4, coat=.6), rt, .005)
    # 12 strings with movable bridges (anjok)
    sm = mat('GY_Silk', 0xf2e6c8, 0, .5)
    strings = []
    for k in range(12):
        x = -.12 + k * .022
        bridge_y = -.2 + .25 * math.sin(k * .5)
        a, b = Vector((x, -L / 2 + .06, .125)), Vector((x, L / 2 - .12, .13))
        mid = Vector((x, bridge_y, .165))
        sn = node(f'string{k}', rt, (0, 0, 0))
        tube(f'string_a{k}', [a, mid], .0011, sm, sn, 5); tube(f'string_b{k}', [mid, b], .0011, sm, sn, 5)
        pts = [(x - .01, 0), (x + .01, 0), (x + .003, .055), (x - .003, .055)]
        an = extrude_shape(f'anjok{k}', [(px - x, pz) for px, pz in pts], .012, mat('GY_Bridge', 0xe8dcc0, 0, .4), rt); an.location = (x, bridge_y, .11)
        strings.append(sn)
        # tied tails beyond the tail bridge
        tube(f'string_tail{k}', [b, Vector((x * .5, L / 2 - .02, .1)), Vector((x * .3, L / 2 + .05, .03))], .0015, sm, rt, 4)
    rbox('rest_pad', (.12, .08, .02), (-.05, L / 2 - .3, .1), mat('GY_Pad', 0x8a1a2a, 0, .8, ntex='fabric_red_nrm.jpg'), rt, .008)
    D = 2.0
    for k, sn in enumerate(strings):
        t0 = .2 + (k % 6) * .2
        clip(sn, 'pluck', 'location', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .04, (.0015, 0, 0)), (t0 + .08, (-.0012, 0, 0)), (t0 + .12, (.0008, 0, 0)), (t0 + .2, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 2. calligraphy set
def calligraphy_set(rt):
    rbox('felt_mat', (.6, .4, .004), (0, 0, .002), mat('CG_Felt', 0x1a1a1a, 0, .95, ntex='carpet_gray_nrm.jpg', nstr=1.5), rt, .01)
    rbox('hanji', (.34, .24, .001), (-.05, 0, .0045), mat('CG_Hanji', 0xf6f0e0, 0, .95, ntex='paper_old_col.jpg', nstr=.3), rt, .0005)
    for sy in (-1, 1): rbox(f'paperweight{sy}', (.34, .02, .012), (-.05, sy * .115, .011), M_walnut(), rt, .003)
    # ink strokes appearing (scale reveal)
    ink = mat('CG_Ink', 0x080808, 0, .3, coat=.3)
    strokes = []
    for k, (p0, p1, w) in enumerate((((-.15, .07), (-.03, .07), .012), ((-.09, .09), (-.09, -.07), .011), ((.02, .08), (.08, -.06), .012), ((.04, .0), (.12, .02), .01))):
        sn = node(f'stroke{k}', rt, (p0[0], p0[1], .0052)); sn.scale = (.01, .01, 1)
        d = Vector((p1[0] - p0[0], p1[1] - p0[1], 0))
        pts = [Vector((0, 0, 0)), d * .5 + Vector((0, 0, 0)), d]
        tube(f'stroke_mesh{k}', pts, w * 1.1, ink, sn, 8).scale = (1, 1, .08)
        strokes.append(sn)
    # inkstone (byeoru), ink stick, water dropper, brush rest + brushes
    bs = node('inkstone', rt, (.2, .08, .004))
    rbox('stone', (.12, .18, .025), (0, 0, .0125), mat('CG_Stone', 0x2a2a2e, 0, .45, ntex='stone_gray_nrm.jpg', nstr=.6), bs, .006)
    rbox('well', (.09, .06, .003), (0, .05, .024), mat('CG_InkPool', 0x050505, 0, .02, coat=1), bs, .002)
    rbox('ink_stick', (.02, .09, .012), (.0, -.04, .031), mat('CG_InkStick', 0x101010, 0, .3), bs, .003)
    text_mesh('ink_stick_gold', 'K', .008, (0, -.04, .0375), M_gold(), bs, .0002, (0, 0, math.pi / 2))
    lathe('dropper', [(0, 0), (.025, 0), (.03, .02), (.02, .035), (.005, .04), (.004, .05), (0, .05)], (.2, -.1, .004), mat('CG_Celadon', 0x8ab8a0, 0, .15, coat=.8), rt, 32)
    rbox('brush_rest', (.03, .16, .02), (.14, -.05, .014), mat('CG_Rest', 0x3a2414, 0, .5), rt, .006)
    br = node('brush', rt, (-.15, .07, .05), (.2, 0, 0))
    stick('brush_handle', (0, 0, 0), (0, 0, .22), .0055, mat('CG_Bamboo', 0xc8a05a, 0, .4, ntex='wood_pine_nrm.jpg'), br, 10)
    sculpt('brush_hair', [E((0, 0, -.02), 1, (.007, .007, .025))], br, mat('CG_Hair', 0x101010, 0, .7), .0015, uv=.02)
    for k in range(4): torus(f'node_ring{k}', .0056, .0007, (0, 0, .05 + k * .05), mat('CG_BambooNode', 0x8a6a3a, 0, .5), br, 12, 4)
    for k in range(2):
        stick(f'rest_brush{k}', (.12, -.12 + k * .03, .028), (.3, -.12 + k * .03, .028), .005, mat('CG_Bamboo', 0xc8a05a, 0, .4), rt, 10)
    rbox('seal', (.025, .025, .03), (-.25, -.12, .019), mat('CG_Jade', 0x5a9a7a, 0, .2, coat=.6, transm=.2), rt, .004)
    rbox('seal_ink', (.06, .06, .015), (-.25, -.16, .0115), mat('CG_Red', 0xc8161e, 0, .6), rt, .004)
    D = 4.0
    times = [(.2, .9), (1.0, 1.7), (1.8, 2.6), (2.7, 3.3)]
    for sn, (a, b) in zip(strokes, times):
        clip(sn, 'write', 'scale', [(0, (.01, .01, 1)), (a, (.01, .01, 1)), (b, (1, 1, 1)), (D, (1, 1, 1))])
    path = [(0, (-.15, .07)), (.9, (-.03, .07)), (1.0, (-.09, .09)), (1.7, (-.09, -.07)), (1.8, (.02, .08)), (2.6, (.08, -.06)), (2.7, (.04, .0)), (3.3, (.12, .02)), (D, (.12, .02))]
    clip(br, 'write', 'location', [(t, (x, y, .05)) for t, (x, y) in path])
    rest(4.0)

# ================================================================ 3. bungeoppang stall
def bungeoppang_stall(rt):
    cast = mat('BU_Cast', 0x1a1a1c, .6, .5)
    bread = mat('BU_Bread', 0xc8803a, 0, .5, coat=.3, ntex='bread_nrm.jpg', nstr=.8)
    rbox('cart', (1.2, .7, .8), (0, 0, .4), mat('BU_Cart', 0xd8d8d0, .7, .3), rt, .02)
    rbox('counter', (1.25, .75, .04), (0, 0, .82), M_satin(), rt, .01)
    for sx in (-1, 1): simple = cyl(f'cart_wheel{sx}', .12, .05, (sx * .5, -.36, .12), M_rubber(), rt, 24, rot=(math.pi / 2, 0, 0))
    # rotating rack of fish moulds
    rack = node('rack', rt, (0, .05, .95))
    cyl('rack_axle', .02, 1.0, (-.5, 0, 0), M_satin(), rack, 16, rot=(0, math.pi / 2, 0))
    moulds = []
    for k in range(6):
        m = node(f'mould{k}', rack, (-.4 + k * .16, 0, 0))
        rbox(f'mould_plate{k}', (.13, .2, .03), (0, 0, 0), cast, m, .01)
        sculpt(f'mould_fish{k}', [E((0, .02, .016), 1, (.03, .055, .008)), E((0, -.045, .015), 1, (.026, .02, .006))], m, bread, .0025, uv=.05)
        stick(f'mould_handle{k}', (0, -.1, 0), (0, -.25, -.02), .008, cast, m, 8)
        cyl(f'mould_grip{k}', .014, .06, (0, -.27, -.02), M_walnut(), m, 12, rot=(math.pi / 2, 0, 0))
        moulds.append(m)
    # finished fish-bread on the display grate
    def fish(name, loc, rz):
        f = node(name, rt, loc, (0, 0, rz))
        sculpt(name + '_body', [E((0, 0, .015), 1, (.055, .03, .016)), E((-.06, 0, .014), 1, (.022, .028, .01))], f, bread, .0025, uv=.05)
        for k in range(5): torus(f'{name}_scale{k}', .008, .0016, (.02 - k * .012, 0, .029), bread, f, 12, 4, (0, 0, 0), arc=math.pi, a0=0)
        sphere(name + '_eye', .005, (.04, -.012, .026), bread, f, 8, 6)
        return f
    rnd = random.Random(2)
    for k in range(7): fish(f'fish{k}', (-.45 + (k % 4) * .13, -.22 + (k // 4) * .08, .84), rnd.uniform(-.2, .2))
    rbox('grate', (.6, .25, .01), (-.25, -.2, .845), M_satin(), rt, .002)
    rbox('price_sign', (.3, .02, .15), (.4, -.36, 1.0), mat('BU_Sign', 0xf6f2e0, 0, .6), rt, .004)
    text_mesh('sign_txt', '3 = 2000', .04, (.4, -.372, .99), mat('BU_SignTxt', 0xc8161e, 0, .5), rt, .001)
    # canopy
    for sx in (-1, 1): stick(f'pole{sx}', (sx * .58, .3, .84), (sx * .58, .3, 1.75), .015, M_satin(), rt, 8)
    rbox('canopy', (1.4, .9, .03), (0, -.05, 1.78), mat('BU_Canopy', 0xd8282a, 0, .6, ntex='fabric_red_nrm.jpg', double=True), rt, .01, rot=(-.12, 0, 0))
    sphere('lamp', .05, (0, -.1, 1.65), M_glow('BU_Lamp', 0xffd890, 6), rt, 16, 10)
    puffs(rt, (0, .05, 1.0), 6, 2.0, .3, .04, 'steam_', spread=.3)
    D = 2.0
    for k, m in enumerate(moulds):
        t0 = .2 + k * .2
        clip(m, 'bake', 'rotation_euler', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + .3, (math.pi, 0, 0)), (D, (math.pi, 0, 0))])

# ================================================================ 4. bojagi gift bundle
def bojagi_gift(rt):
    def _jogak(im, d):
        rnd = random.Random(11); W, H = im.size
        pal = [(200, 48, 96), (232, 178, 60), (40, 130, 110), (40, 74, 160), (240, 230, 214), (150, 40, 60), (110, 170, 90), (220, 120, 150)]
        def split(x0, y0, x1, y1, dep):
            if dep > 3 or (x1 - x0) < 90 or (y1 - y0) < 90:
                d.rectangle([x0, y0, x1, y1], fill=rnd.choice(pal)); d.rectangle([x0, y0, x1, y1], outline=(250, 244, 230), width=3); return
            if (x1 - x0) > (y1 - y0): c = rnd.randint(int(x0 + (x1 - x0) * .3), int(x0 + (x1 - x0) * .7)); split(x0, y0, c, y1, dep + 1); split(c, y0, x1, y1, dep + 1)
            else: c = rnd.randint(int(y0 + (y1 - y0) * .3), int(y0 + (y1 - y0) * .7)); split(x0, y0, x1, c, dep + 1); split(x0, c, x1, y1, dep + 1)
        split(0, 0, W, H, 0)
    jt = _tex('hd_jogakbo.jpg', (1024, 1024), _jogak)
    silk = mat('BJ_Jogakbo', 0xffffff, 0, .45, coat=.15, tex=jt, ntex='fabric_gray_nrm.jpg', nstr=.6, double=True)
    box_m = mat('BJ_Box', 0x2a1408, 0, .3, coat=.6)
    rbox('box', (.24, .24, .14), (0, 0, .07), box_m, rt, .01)
    # cloth draped over the box: a subdivided sheet pulled to the corners
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=60, size=.25)
    for v in bm.verts:
        x, y = v.co.x, v.co.y; m_ = max(abs(x), abs(y))
        w = .004 * math.sin(x * 90 + y * 40) + .003 * math.sin(y * 70)
        if m_ < .122: v.co.z = .143 + w * .3
        else:
            d = m_ - .122; k = .126 / m_
            if d < .14:   # fold down the side, hugging the box
                v.co.x *= k; v.co.y *= k; v.co.z = .143 - d; v.co.x += math.copysign(w, x) if abs(x) >= abs(y) else 0; v.co.y += math.copysign(w, y) if abs(y) > abs(x) else 0
            else:         # spill onto the ground as a skirt
                e = d - .14; f = (.126 + e * .9) / m_
                v.co.x = x * f; v.co.y = y * f; v.co.z = .003 + .01 * max(0, .04 - e) * 25 + w
    o = from_bm('cloth', bm, silk, rt); solidify(o, .002); subsurf(o, 1); shade(o, True, 0)
    me = o.data; uvl = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (co.x * 2.2 + .5, co.y * 2.2 + .5)
    # knot with two ears on top
    sculpt('knot', [E((0, 0, .158), 1, (.03, .026, .02))], rt, silk, .003, uv=.05)
    for s in (-1, 1):
        ear = sculpt(f'ear{s}', [E((s * .055, .0, .17), 1, (.05, .012, .028), (0, s * -.5, 0)), E((s * .095, .0, .195), 1, (.022, .01, .02), (0, s * -.7, 0))], rt, silk, .002, uv=.05)
        tube(f'tail{s}', [Vector((s * .02, -.01, .16)), Vector((s * .05, -.08, .15)), Vector((s * .07, -.12, .13))], .012, silk, rt, 8).scale = (1, 1, .4)
    # colourful patchwork band
    cjk('tag', '福', .03, (.12, -.12, .03), M_gold(), rt, .001)

# ================================================================ 5. hanbok display
def hanbok_display(rt):
    pink = M_silk('Jeogori', 0xf2b8c8); red = M_silk('Chima', 0xc8162a); gold = M_gold()
    lathe('base', [(0, 0), (.22, 0), (.23, .03), (.05, .04), (0, .04)], (0, 0, 0), M_walnut(), rt, 48)
    stick('pole', (0, 0, .04), (0, 0, 1.3), .015, M_walnut(), rt, 12)
    # chima (skirt): wide bell with pleats from the chest down
    prof = [(.12, 1.18), (.18, 1.05), (.28, .8), (.36, .5), (.42, .2), (.44, .08)]
    verts, faces, n = [], [], 64
    for (r, z) in prof:
        for i in range(n):
            a = 2 * math.pi * i / n; rr = r * (1 + .03 * math.cos(a * 16))
            verts.append((math.cos(a) * rr, math.sin(a) * rr * .85, z))
    for k in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n; faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    ch = mesh_obj('chima', verts, faces, red, rt, smooth=True); solidify(ch, .004); uv_box(ch, .3)
    torus('chima_hem', .44, .006, (0, 0, .08), mat('H10_Hem', 0xd8b25a, 1, .3), rt, 64, 6).scale = (1, .85, 1)
    for i in range(4):
        tube(f'gold_print{i}', [Vector((math.cos(a) * .4, math.sin(a) * .34, .25 + i * .0)) for a in [j * .2 + i * 1.6 for j in range(8)]], .004, gold, rt, 5)
    # jeogori (jacket): short top with sleeves and collar
    rbox('jeogori', (.26, .2, .17), (0, 0, 1.215), pink, rt, .06, 4)
    lathe('shoulders', [(0, 1.3), (.13, 1.29), (.15, 1.25), (.14, 1.22)], (0, 0, 0), pink, rt, 32, close_bot=False).scale = (1, .72, 1)
    stripes = (0xd8282a, 0xf2c21a, 0x2a8a5a, 0x1a4aa8, 0xf6f2e6)
    for s in (-1, 1):
        sl = node(f'sleeve{s}', rt, (s * .12, 0, 1.25), (0, s * (math.pi / 2 + .45), 0))
        cyl(f'sleeve_tube{s}', .07, .3, (0, 0, 0), pink, sl, 32, r2=.058)
        for j, c in enumerate(stripes): cyl(f'saekdong{s}{j}', .0595 - j * .0002 + .001, .022, (0, 0, .2 + j * .02), M_silk(f'Saek{j}', c), sl, 32)
        cyl(f'cuff{s}', .057, .012, (0, 0, .3), mat('H10_White', 0xffffff, 0, .4), sl, 32)
        # the curved under-sleeve (baerae)
        sculpt(f'baerae{s}', [E((s * .23, 0, 1.13), 1, (.1, .05, .05))], rt, pink, .006, uv=.2)
    tube('collar', [Vector((-.06, -.1, 1.28)), Vector((0, -.11, 1.22)), Vector((.07, -.1, 1.14))], .012, M_silk('Collar', 0x3a2a6a), rt, 8)
    tube('dongjeong', [Vector((-.05, -.11, 1.285)), Vector((0, -.118, 1.23)), Vector((.06, -.112, 1.15))], .004, mat('H10_White', 0xffffff, 0, .4), rt, 6)
    # otgoreum ribbons
    for s, l in ((1, .35), (-1, .28)):
        verts, faces = [], []
        for i in range(12):
            t = i / 11; x = .04 + s * .01 * t; z = 1.16 - l * t
            verts += [(x - .015, -.12 - .01 * math.sin(t * 3), z), (x + .015, -.12 - .01 * math.sin(t * 3), z)]
            if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        mesh_obj(f'otgoreum{s}', verts, faces, M_silk('Ribbon', 0x8a1a3a), rt, smooth=True)
    # norigae tassel
    tube('norigae_cord', [Vector((.1, -.08, 1.08)), Vector((.12, -.1, .95))], .003, M_silk('Norigae', 0xd8282a), rt, 6)
    sphere('norigae_jade', .018, (.12, -.1, .93), mat('H10_Jade', 0x4a9a7a, 0, .15, coat=.8), rt, 16, 10, (1, .5, 1.2))
    for k in range(10): stick(f'tassel{k}', (.12, -.1, .91), (.12 + (k - 5) * .002, -.1, .82), .0015, M_silk('Norigae', 0xd8282a), rt, 4)

# ================================================================ 6. tteok mortar
def tteok_mortar(rt):
    wd = M_pine()
    rbox('trough', (.9, .45, .25), (0, 0, .125), wd, rt, .04)
    rbox('trough_hollow', (.72, .32, .012), (0, 0, .246), mat('TM_Hollow', 0xb89870, 0, .7, tex='wood_pine_col.jpg', ntex='wood_pine_nrm.jpg'), rt, .005)
    dough = sculpt('dough', [E((0, 0, .27), 1, (.22, .13, .05)), E((.12, .02, .27), 1, (.1, .1, .045))], rt, mat('TM_Dough', 0xf6f0e6, 0, .4, ntex='concrete_nrm.jpg', nstr=.2), .006, uv=.1)
    for k in range(30):
        sphere(f'flour{k}', .006, (random.Random(k).uniform(-.3, .3), random.Random(k + 1).uniform(-.15, .15), .25), mat('TM_Flour', 0xf8f6f0, 0, .95), rt, 6, 4, (1, 1, .3))
    # mallet (tteokme): pivots at the handle end, strikes the dough
    ml = node('mallet', rt, (.75, .0, .6), (0, -.32, 0))
    stick('mallet_handle', (0, 0, 0), (-.65, 0, -.05), .02, wd, ml, 10)
    cyl('mallet_head', .08, .3, (-.65, -.15, -.05), mat('TM_Head', 0x8a6034, 0, .6, ntex='wood_pine_nrm.jpg'), ml, 24, rot=(-math.pi / 2, 0, 0))
    # finished tteok pieces on a tray
    rbox('tray', (.4, .25, .02), (.75, .35, .01), M_walnut(), rt, .006)
    for k in range(9):
        sphere(f'injeolmi{k}', .025, (.62 + (k % 3) * .07, .28 + (k // 3) * .07, .045), mat('TM_Kong', 0xd8b878, 0, .95, ntex='sand_nrm.jpg', nstr=1.2), rt, 16, 8, (1.3, 1, .7))
    D = 1.4
    up, hit = (0, .5, 0), (0, -.32, 0)
    clip(ml, 'pound', 'rotation_euler', [(0, hit), (.5, up), (.7, hit), (.75, (0, -.29, 0)), (.8, hit), (D, hit)])
    clip(dough, 'pound', 'scale', [(0, (1, 1, 1)), (.68, (1, 1, 1)), (.72, (1.06, 1.06, .85)), (.95, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 7. gimjang set
def gimjang_set(rt):
    basin = mat('GJ_Basin', 0xd8282a, 0, .35, coat=.4)
    lathe('basin', [(0, 0), (.3, 0), (.42, .16), (.44, .18), (.42, .18), (.4, .16), (.29, .01), (0, .01)], (0, 0, 0), basin, rt, 64)
    leaf = mat('GJ_Leaf', 0xb8d86a, 0, .45, ntex='grass_nrm.jpg', nstr=.6, coat=.2)
    white = mat('GJ_Stem', 0xf2f2dc, 0, .4, ntex='concrete_nrm.jpg', nstr=.2)
    red = mat('GJ_Paste', 0xb8201a, 0, .35, coat=.4, ntex='kimchi_nrm.jpg', nstr=.6)
    rnd = random.Random(4)
    def cabbage(name, loc, rz, coated):
        c = node(name, rt, loc, (0, 0, rz))
        if coated: c.scale = (1.5, 1.5, 1.5)
        if coated:   # salted quarter, rubbed with red paste: stem end narrow, leafy end wide & ruffled
            sculpt(name + '_body', [E((-.06, 0, .0), 1, (.07, .035, .03)), E((.04, 0, .005), 1, (.08, .05, .035)), E((.1, .02, .01), 1, (.04, .045, .03))], c, red, .004, uv=.08)
            for j in range(5): sphere(f'{name}_frill{j}', .02, (.1 + .015 * math.cos(j), -.04 + j * .02, .03), red, c, 10, 6, (1.4, .8, .35))
            for j in range(3): stick(f'{name}_stem{j}', (-.12, -.015 + j * .015, .005), (-.02, -.02 + j * .02, .018), .006, white, c, 6)
        else:        # whole napa cabbage: pale stem body, green ruffled crown
            sculpt(name + '_body', [E((-.03, 0, .07), 1, (.13, .075, .07))], c, white, .005, uv=.08)
            sculpt(name + '_crown', [E((.1, 0, .075), 1, (.07, .085, .078)), E((.14, 0, .08), 1, (.04, .08, .07))], c, leaf, .005, uv=.08)
            for j in range(6):
                a = j * 1.05; torus(f'{name}_rib{j}', .07, .004, (-.04, 0, .07), white, c, 24, 4, (0, math.pi / 2, 0), arc=.5, a0=a)
        return c
    for k in range(6):
        a = 2 * math.pi * k / 6
        cabbage(f'kimchi{k}', (math.cos(a) * .17, math.sin(a) * .17, .07 + (k % 2) * .02), a + math.pi, True)
    cabbage('kimchi_top', (0, 0, .14), 1.0, True)
    for k in range(3): cabbage(f'raw{k}', (.6 + k * .05, -.25 + k * .16, 0), rnd.uniform(-.4, .4) + math.pi / 2, False)
    # gochugaru paste bowl, radish, rubber gloves, onggi jar
    lathe('paste_bowl', [(0, 0), (.08, 0), (.12, .08), (.115, .08), (.078, .006), (0, .006)], (-.6, .1, 0), M_satin(), rt, 48)
    cyl('paste', .11, .02, (-.6, .1, .05), red, rt, 48)
    for k in range(2):
        sculpt(f'radish{k}', [E((-.45, -.32 + k * .11, .05), 1, (.17, .05, .05)), E((-.27, -.32 + k * .11, .055), 1, (.04, .035, .035))], rt, mat('GJ_Radish', 0xf6f6ee, 0, .4, ntex='concrete_nrm.jpg', nstr=.15), .005, uv=.1)
        for j in range(5): stick(f'radish_leaf{k}{j}', (-.6, -.32 + k * .11, .06), (-.78, -.32 + k * .11 + (j - 2) * .025, .08 + .02 * (j % 2)), .006, leaf, rt, 6)
    for s in (-1, 1):
        sculpt(f'glove{s}', [E((-.75 + s * .06, -.1, .02), 1, (.04, .1, .015)), E((-.75 + s * .06, -.2, .02), 1, (.03, .03, .012))], rt, mat('GJ_Glove', 0xf28ab0, 0, .3, coat=.6), .004, uv=.1)
    lathe('onggi', [(0, 0), (.12, 0), (.2, .15), (.22, .3), (.17, .42), (.12, .45), (0, .45)], (.6, .3, 0), mat('GJ_Onggi', 0x5a3a24, 0, .35, coat=.5, ntex='concrete_nrm.jpg', nstr=.5), rt, 48)
    lathe('onggi_lid', [(0, .45), (.14, .45), (.13, .48), (0, .5)], (.6, .3, 0), mat('GJ_Onggi', 0x5a3a24, 0, .35), rt, 48)

# ================================================================ 8. soban meal
def soban_meal(rt):
    wd = mat('SM_Lacquer', 0x5a2a14, 0, .25, coat=.8, tex='wood_walnut_col.jpg')
    rbox('top', (.5, .38, .03), (0, 0, .25), wd, rt, .01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            stick(f'leg{sx}{sy}', (sx * .2, sy * .145, .23), (sx * .225, sy * .165, .0), .013, wd, rt, 8)
            sphere(f'foot{sx}{sy}', .016, (sx * .225, sy * .165, .01), wd, rt, 12, 8, (1, 1, .6))
        rbox(f'stretch_x{sx}', (.43, .016, .016), (0, sx * .158, .05), wd, rt, .004)
        rbox(f'stretch_y{sx}', (.016, .3, .016), (sx * .216, 0, .05), wd, rt, .004)
    for sx in (-1, 1):
        for k in range(3): torus(f'carve{sx}{k}', .02, .003, (-.12 + k * .12, sx * .171, .215), wd, rt, 16, 4, (math.pi / 2, 0, 0), arc=math.pi, a0=math.pi)
    rbox('apron', (.46, .34, .04), (0, 0, .215), wd, rt, .006)
    yu = M_brassware()
    # rice bowl with lid, soup, banchan dishes, spoon & chopsticks
    lathe('rice_bowl', [(0, 0), (.03, 0), (.045, .02), (.053, .05), (.054, .07), (.051, .07), (.05, .05), (.042, .022), (.028, .005), (0, .005)], (-.12, -.06, .265), yu, rt, 40)
    sculpt('rice', [E((-.12, -.06, .332), 1, (.05, .05, .022))], rt, mat('SM_Rice', 0xffffff, 0, .7, tex='rice_col.jpg', ntex='rice_nrm.jpg'), .003, uv=.03)
    lathe('soup_bowl', [(0, 0), (.035, 0), (.05, .02), (.058, .05), (.058, .06), (.055, .06), (.054, .05), (.047, .022), (.033, .005), (0, .005)], (.0, -.07, .265), yu, rt, 40)
    cyl('soup', .05, .002, (.0, -.07, .315), mat('SM_Soup', 0xc8862a, 0, .05, coat=1), rt, 40)
    for k in range(4): rbox(f'tofu{k}', (.012, .012, .008), (.0 + (k - 1.5) * .018, -.07, .318), mat('SM_Tofu', 0xf6f0e0, 0, .5), rt, .002)
    dishes = [(0xb8201a, 'kimchi'), (0x5a8a3a, 'namul'), (0x8a5a2a, 'jorim'), (0xf2c21a, 'egg')]
    for k, (c, n) in enumerate(dishes):
        x = -.15 + k * .1; y = .085
        lathe(f'dish{k}', [(0, 0), (.03, 0), (.045, .022), (.043, .022), (.029, .003), (0, .003)], (x, y, .265), yu, rt, 32)
        sculpt(f'banchan{k}', [E((x, y, .282), 1, (.036, .036, .014))], rt, mat(f'SM_{n}', c, 0, .4, coat=.3, ntex='kimchi_nrm.jpg' if n == 'kimchi' else 'sponge_nrm.jpg', nstr=.5), .003, uv=.03)
    stick('spoon', (.12, -.14, .267), (.22, .02, .267), .004, yu, rt, 8)
    sphere('spoon_bowl', .018, (.12, -.14, .267), yu, rt, 16, 8, (1, 1.3, .2))
    for k in range(2): stick(f'chopstick{k}', (.16 + k * .01, -.15, .268), (.22 + k * .01, .05, .268), .0025, yu, rt, 6)

# ================================================================ 9. hotteok griddle
def hotteok_griddle(rt):
    rbox('griddle_base', (.7, .45, .1), (0, 0, .05), mat('HT_Base', 0xc8ccd2, .8, .35), rt, .01)
    rbox('griddle_plate', (.66, .41, .015), (0, 0, .107), mat('HT_Plate', 0x1a1a1c, .6, .4), rt, .004)
    dough_m = mat('HT_Dough', 0xd89a4a, 0, .45, coat=.3, ntex='bread_nrm.jpg', nstr=.8)
    raw_m = mat('HT_Raw', 0xf2e8d0, 0, .6, ntex='concrete_nrm.jpg', nstr=.2)
    for k in range(5):
        x = -.24 + k * .12
        lathe(f'hotteok{k}', [(0, 0), (.045, 0), (.05, .006), (.04, .014), (0, .016)], (x, .1, .115), dough_m, rt, 32)
    # one ball being pressed flat
    ball = node('ball', rt, (0, -.08, .115))
    sculpt('ball_mesh', [E((0, 0, .025), 1, (.04, .04, .028))], ball, raw_m, .003, uv=.05)
    pr = node('presser', rt, (0, -.08, .3))
    cyl('press_disc', .06, .006, (0, 0, 0), M_satin(), pr, 32)
    stick('press_stem', (0, 0, .006), (0, 0, .08), .006, M_satin(), pr, 8)
    rbox('press_handle', (.03, .1, .02), (0, 0, .09), M_walnut(), pr, .006)
    lathe('syrup_cup', [(0, 0), (.04, 0), (.045, .05), (0, .05)], (.28, -.12, .115), M_satin(), rt, 24, close_top=False)
    cyl('syrup', .043, .002, (.28, -.12, .155), mat('HT_Syrup', 0x6a2a0a, 0, .05, coat=1), rt, 24)
    rbox('paper_cups', (.05, .05, .08), (-.28, -.13, .155), mat('HT_Cup', 0xf2f2ee, 0, .6), rt, .02)
    puffs(rt, (-.1, .1, .15), 5, 2.0, .2, .03, 'steam_', spread=.15)
    D = 2.0
    clip(pr, 'press', 'location', [(0, (0, -.08, .3)), (.4, (0, -.08, .3)), (.9, (0, -.08, .127)), (1.4, (0, -.08, .127)), (1.8, (0, -.08, .3)), (D, (0, -.08, .3))])
    clip(ball, 'press', 'scale', [(0, (1, 1, 1)), (.75, (1, 1, 1)), (.9, (1.25, 1.25, .25)), (D, (1.25, 1.25, .25))])

# ================================================================ 10. jangseung pair
def jangseung(rt):
    wood = mat('JS_Wood', 0xb8aa96, 0, .85, tex='wood_oak_col.jpg', rtex='wood_oak_rgh.jpg', ntex='wood_dark_nrm.jpg', nstr=2.0)
    for k, (x, name, hat) in enumerate(((-.35, '天下大將軍', True), (.35, '地下女將軍', False))):
        p = node(f'post{k}', rt, (x, 0, 0), (0, 0, random.Random(k).uniform(-.08, .08)))
        tr = lathe(f'trunk{k}', [(0, 0), (.17, 0), (.15, .3), (.13, .8), (.125, 1.25), (.155, 1.42), (.165, 1.62), (.15, 1.8), (.12, 1.9), (0, 1.94)], (0, 0, 0), wood, p, 40)
        for v in tr.data.vertices:
            a = math.atan2(v.co.y, v.co.x); f = 1 + .04 * math.sin(a * 3 + k) + .025 * math.sin(a * 7 + v.co.z * 4)
            v.co.x *= f; v.co.y *= f
        uv_box(tr, .4)
        # face carving: bulging eyes, big nose, toothy grin, eyebrows
        for s in (-1, 1):
            sphere(f'eye{k}{s}', .045, (s * .06, -.135, 1.62), mat('JS_Eye', 0xf2e8d8, 0, .5), p, 16, 10, (1, .6, 1))
            sphere(f'pupil{k}{s}', .02, (s * .06, -.16, 1.62), M_blackmatte(), p, 12, 8)
            tube(f'brow{k}{s}', [Vector((s * .02, -.14, 1.7)), Vector((s * .08, -.14, 1.72)), Vector((s * .11, -.12, 1.68))], .015, mat('JS_Black', 0x1a1a1a, 0, .7), p, 6)
        sculpt(f'nose{k}', [E((0, -.15, 1.52), 1, (.04, .05, .07))], p, wood, .008, uv=.2)
        rbox(f'mouth{k}', (.14, .03, .05), (0, -.145, 1.4), M_blackmatte(), p, .015)
        for t in range(6): rbox(f'tooth{k}{t}', (.018, .02, .025), (-.05 + t * .02, -.158, 1.41 + (.006 if t % 2 else -.006)), mat('JS_Tooth', 0xf6f2e6, 0, .4), p, .004)
        if hat:
            lathe(f'hat{k}', [(0, 1.88), (.2, 1.88), (.2, 1.9), (.11, 1.92), (.1, 2.1), (0, 2.12)], (0, 0, 0), mat('JS_Hat', 0x1a1a1a, 0, .6), p, 32)
        else:
            sculpt(f'hair{k}', [E((0, .02, 1.92), 1, (.15, .14, .08))], p, mat('JS_Black', 0x1a1a1a, 0, .7), .01, uv=.2)
        for j, ch in enumerate(name):
            cjk(f'char{k}{j}', ch, .085, (0, -.146 + .005 * j, 1.2 - j * .1), mat('JS_Ink', 0x1a1a1a, 0, .7), p, .004)
        # red paint stripes
        for z in (.4, .9): torus(f'band{k}{z}', .155, .01, (0, 0, z), mat('JS_Red', 0xb8201a, 0, .6), p, 32, 6)
    for k in range(9): crumple(f'stone{k}', random.Random(k).uniform(.04, .09), (random.Random(k).uniform(-.8, .8), random.Random(k + 3).uniform(-.3, .3), .02), mat('JS_Stone', 0xffffff, 0, .8, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg'), rt, k, 3, .3).scale = (1, 1, .6)

# ================================================================ 11. buk drum
def buk_drum(rt):
    red = mat('BK_Shell', 0xa8201a, 0, .4, coat=.6, ntex='wood_pine_nrm.jpg', nstr=.3)
    hide = mat('BK_Hide', 0xe8dcc0, 0, .7, ntex='leather_black_nrm.jpg', nstr=.2)
    st = node('stand', rt, (0, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'leg{sx}{sy}', (sx * .22, sy * .36, 0), (sx * .2, sy * .25, .5), .025, M_walnut(), st, 10)
        stick(f'bar{sx}', (sx * .21, -.3, .25), (sx * .21, .3, .25), .018, M_walnut(), st, 8)
    dr = node('drum', rt, (0, 0, .7), (0, math.pi / 2, 0))
    lathe('shell', [(.28, -.25), (.32, -.12), (.33, 0), (.32, .12), (.28, .25)], (0, 0, 0), red, dr, 48, close_top=False, close_bot=False)
    for z in (-.25, .25):
        cyl(f'head{z}', .29, .01, (0, 0, z - .005), hide, dr, 48)
        torus(f'rim{z}', .29, .012, (0, 0, z), hide, dr, 48, 6)
        for k in range(24):
            a = 2 * math.pi * k / 24
            sphere(f'tack{z}{k}', .007, (math.cos(a) * .3, math.sin(a) * .3, z * .88), M_brass(), dr, 8, 6)
    # taegeuk symbol painted on the head facing the player
    cyl('taegeuk_red', .12, .002, (0, 0, -.257), mat('BK_TRed', 0xc8161e, 0, .5), dr, 48)
    torus('taegeuk_ring', .12, .004, (0, 0, -.257), mat('BK_TBlue', 0x1a4aa8, 0, .5), dr, 48, 4, arc=math.pi, a0=math.pi)
    for k, a in enumerate((0, 2.1, 4.2)):
        sphere(f'samtaegeuk{k}', .05, (math.cos(a) * .05, math.sin(a) * .05, -.259), mat(f'BK_S{k}', [0xc8161e, 0x1a4aa8, 0xf2c21a][k], 0, .5), dr, 16, 8, (1, 1, .05))
    # drumstick (bukchae) strikes
    sk = node('stick', rt, (-.55, -.1, .75), (0, -.6, 0))
    stick('stick_mesh', (0, 0, 0), (.32, 0, 0), .012, M_walnut(), sk, 10)
    sphere('stick_tip', .02, (.32, 0, 0), M_walnut(), sk, 12, 8)
    D = 1.0
    clip(sk, 'beat', 'rotation_euler', [(0, (0, -.6, 0)), (.3, (0, -1.2, .1)), (.45, (0, -.05, 0)), (.55, (0, -.25, 0)), (D, (0, -.6, 0))])
    clip(dr, 'beat', 'scale', [(0, (1, 1, 1)), (.44, (1, 1, 1)), (.48, (1.02, 1.02, 1)), (.6, (1, 1, 1)), (D, (1, 1, 1))])

# ================================================================ 12. bokjumeoni lucky pouches
def lucky_pouches(rt):
    cols = [0xc8162a, 0x1a6aa8, 0xf2c21a, 0x2a8a5a, 0xd84a8a]
    rbox('tray', (.5, .3, .02), (0, 0, .01), mat('LP_Lacquer', 0x1a0806, 0, .2, coat=.9), rt, .008)
    rnd = random.Random(6)
    for k in range(5):
        x = -.18 + k * .09; y = rnd.uniform(-.06, .06)
        p = node(f'pouch{k}', rt, (x, y, .02), (0, 0, rnd.uniform(-.3, .3)))
        silk = M_silk(f'Pouch{k}', cols[k])
        sculpt(f'pouch_body{k}', [E((0, 0, .04), 1, (.04, .03, .04)), E((0, 0, .075), 1, (.025, .02, .012))], p, silk, .003, uv=.05)
        lathe(f'pouch_ruffle{k}', [(.012, .085), (.025, .1), (.02, .11), (.008, .1)], (0, 0, 0), silk, p, 24)
        torus(f'cord{k}', .014, .0025, (0, 0, .083), M_silk('Cord', 0xf2c21a if k != 2 else 0xc8162a), p, 24, 6)
        for s in (-1, 1): tube(f'cord_tail{k}{s}', [Vector((s * .014, -.005, .083)), Vector((s * .02, -.02, .06)), Vector((s * .022, -.025, .045))], .002, M_silk('Cord', 0xf2c21a), p, 4)
        cjk(f'bok{k}', '福', .022, (0, -.03, .04), M_gold(), p, .0006)
    # sebae money envelopes fanned out
    for k in range(4):
        e = node(f'envelope{k}', rt, (-.15 + k * .025, .12, .021 + k * .001), (0, 0, -.3 + k * .15))
        rbox(f'env_body{k}', (.08, .16, .001), (0, 0, 0), mat('LP_Env', 0xf6f2e6, 0, .6, ntex='paper_old_col.jpg', nstr=.1), e, .0004, 1)
        cjk(f'env_txt{k}', '福', .03, (0, .02, .0008), mat('LP_EnvRed', 0xc8161e, 0, .5), e, .0002, (0, 0, 0))

for _k in ('gayageum', 'calligraphy_set', 'bungeoppang_stall', 'bojagi_gift', 'hanbok_display', 'tteok_mortar', 'gimjang_set', 'soban_meal', 'hotteok_griddle', 'jangseung', 'buk_drum', 'lucky_pouches'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_gayageum': gayageum, 'ka_calligraphy_set': calligraphy_set, 'ka_bungeoppang_stall': bungeoppang_stall, 'ka_bojagi_gift': bojagi_gift,
          'ka_hanbok_display': hanbok_display, 'ka_tteok_mortar': tteok_mortar, 'ka_gimjang_set': gimjang_set, 'ka_soban_meal': soban_meal,
          'ka_hotteok_griddle': hotteok_griddle, 'ka_jangseung': jangseung, 'ka_buk_drum': buk_drum, 'ka_lucky_pouches': lucky_pouches}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
